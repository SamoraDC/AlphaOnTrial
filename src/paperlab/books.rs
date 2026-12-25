// From the order-book file of one Bybit contract and day to two tables of fixed size.
//
// Usage: books KIND FOLDER MIDNIGHT [deep] < file      KIND is "linear" (sizes in coins) or "inverse" (in dollars),
// MIDNIGHT the start of the day in milliseconds. The program needs no other library than the standard one.
//
// The file holds a full book now and then and changes in between, about ten a second. Row k of a table with steps of
// S milliseconds covers (k S, (k + 1) S]: its state is the one after the last message up to (k + 1) S, never a later
// one, and its flows are the sums over the messages inside. Before the first message everything is missing (NaN).
// The clock is "ts", when the exchange sent the message. "cts", the time of the matching engine some milliseconds
// before, exists only in the files of later years.
//
// quotes  (one row per message)  time, bid, ask, bid_size, ask_size: to look up the state just before a trade
// tenths  (864,000 rows)  best quotes and sizes, size of 5 levels, distance from the best price to the average price of
//                         an order of 10,000 and of 400,000 dollars, order flow at level 1, 2-5 and 6-10, number of
//                         messages, and of the last one: milliseconds after the start of the step, and between "cts" and "ts"
// deep    (864,000 rows)  on request: distance from the best price and size of ten levels a side
// seconds  (86,400 rows)  for ten levels a side: distance from the best price, size and order flow; from the best 200
//                         levels: how far they reach, dollars offered within some basis points of the mid-price
//                         (missing when the levels end before) and what market orders of some sizes pay
use std::collections::BTreeMap;
use std::fs::File;
use std::io::{self, BufRead, BufWriter, Write};

const DAY: i64 = 86_400_000;
const LEVELS: usize = 10;
const DEPTH: usize = 200; // later files hold no more, so that all years are measured alike
const SCALE: i64 = 10_000_000_000; // prices are whole numbers of 1e-10
const BANDS: [f64; 6] = [1.0, 2.0, 5.0, 10.0, 20.0, 50.0]; // basis points from the mid-price
const ORDERS: [f64; 3] = [1e4, 1e5, 1e6]; // dollars
const SMALL: f64 = 1e4; // dollars, the order of our strategies
const LARGE: f64 = 4e5; // dollars, the order of Albers, Cucuringu, Howison and Shestopaloff (2021, 2025)

type Side = BTreeMap<i64, f64>; // price from the inside out (bids are stored negative), size

#[derive(Clone, Copy)]
struct Top {
    price: [i64; LEVELS], // as stored: smaller is better on both sides
    size: [f64; LEVELS],
    known: usize,
}

fn top(side: &Side) -> Top {
    let mut out = Top { price: [0; LEVELS], size: [0.0; LEVELS], known: 0 };
    for (price, size) in side.iter().take(LEVELS) {
        out.price[out.known] = *price;
        out.size[out.known] = *size;
        out.known += 1;
    }
    out
}

/// Volume added at each level between two states: more volume, or a better price, counts as added.
fn added(old: &Top, new: &Top) -> [f64; LEVELS] {
    let mut out = [0.0; LEVELS];
    for m in 0..old.known.min(new.known) {
        out[m] = if new.price[m] < old.price[m] {
            new.size[m]
        } else if new.price[m] > old.price[m] {
            -old.size[m]
        } else {
            new.size[m] - old.size[m]
        };
    }
    out
}

/// "26176.10" as mantissa and power of ten.
fn decimal(text: &[u8]) -> Result<(u64, i32), String> {
    let (mut mantissa, mut decimals, mut after) = (0u64, 0i32, false);
    if text.is_empty() {
        return Err("an empty number".into());
    }
    for c in text {
        match c {
            b'0'..=b'9' => {
                mantissa = mantissa.checked_mul(10).and_then(|m| m.checked_add((c - b'0') as u64)).ok_or("a number is too long")?;
                decimals += after as i32;
            }
            b'.' if !after => after = true,
            _ => return Err(format!("not a number: {}", String::from_utf8_lossy(text))),
        }
    }
    Ok((mantissa, decimals))
}

fn price(text: &[u8]) -> Result<i64, String> {
    let (mantissa, decimals) = decimal(text)?;
    let factor = 10i64.checked_pow((10 - decimals).try_into().map_err(|_| "a price has too many decimals")?).ok_or("price")?;
    (mantissa as i64).checked_mul(factor).ok_or_else(|| "a price is too large".into())
}

fn size(text: &[u8]) -> Result<f64, String> {
    let (mantissa, decimals) = decimal(text)?;
    Ok(mantissa as f64 / 10f64.powi(decimals)) // correctly rounded, both numbers are exact
}

fn find(line: &[u8], key: &[u8]) -> Option<usize> {
    line.windows(key.len()).position(|w| w == key).map(|i| i + key.len())
}

fn whole(line: &[u8], key: &[u8]) -> Option<i64> {
    let rest = &line[find(line, key)?..];
    let end = rest.iter().position(|c| !c.is_ascii_digit()).unwrap_or(rest.len());
    std::str::from_utf8(&rest[..end]).ok()?.parse().ok()
}

/// Applies [["price","size"],...] that starts right after the first bracket; returns what follows the list.
fn apply<'a>(mut rest: &'a [u8], side: &mut Side, sign: i64) -> Result<&'a [u8], String> {
    loop {
        match rest.first() {
            Some(b']') => return Ok(&rest[1..]),
            Some(b',') => rest = &rest[1..],
            Some(b'[') => {
                let quote = |from: usize| rest[from..].iter().position(|c| *c == b'"').map(|i| from + i).ok_or("a list breaks off");
                let (a, b) = (quote(1)? + 1, quote(quote(1)? + 1)?);
                let (c, d) = (quote(b + 1)? + 1, quote(quote(b + 1)? + 1)?);
                let (at, quantity) = (sign * price(&rest[a..b])?, size(&rest[c..d])?);
                if quantity == 0.0 {
                    side.remove(&at);
                } else {
                    side.insert(at, quantity);
                }
                if rest.get(d + 1) != Some(&b']') {
                    return Err("a price level with more than two numbers".into());
                }
                rest = &rest[d + 2..];
            }
            _ => return Err("an unknown list of price levels".into()),
        }
    }
}

struct Table {
    rows: usize,
    step: i64,
    next: usize, // the first row whose state is not written yet
    columns: Vec<Vec<f64>>,
}

impl Table {
    fn new(step: i64, columns: usize, sums: std::ops::Range<usize>) -> Table {
        let rows = (DAY / step) as usize;
        let columns = (0..columns).map(|c| vec![if sums.contains(&c) { 0.0 } else { f64::NAN }; rows]).collect();
        Table { rows, step, next: 0, columns }
    }

    /// The row that a message at this time belongs to; `rows` when it is after the end of the day.
    fn row(&self, time: i64) -> usize {
        (((time + self.step - 1).div_euclid(self.step) - 1).max(0) as usize).min(self.rows)
    }
}

struct Book {
    bids: Side,
    asks: Side,
    tops: Option<(Top, Top)>, // missing until a full book has come
    inverse: bool,
}

impl Book {
    fn dollars(&self, price: f64, size: f64) -> f64 {
        if self.inverse { size } else { price * size }
    }

    fn write_tenth(&self, table: &mut Table, row: usize) {
        let Some((bid, ask)) = &self.tops else { return };
        if bid.known == 0 || ask.known == 0 {
            return;
        }
        let total = |t: &Top, n: usize| t.size[..n].iter().sum::<f64>();
        let values = [-bid.price[0] as f64 / SCALE as f64, ask.price[0] as f64 / SCALE as f64, bid.size[0], ask.size[0],
                      total(bid, 5), total(ask, 5), self.beyond_best(&self.bids, SMALL), self.beyond_best(&self.asks, SMALL),
                      self.beyond_best(&self.bids, LARGE), self.beyond_best(&self.asks, LARGE)];
        for (column, value) in table.columns.iter_mut().zip(values) {
            column[row] = value;
        }
    }

    /// Basis points from the best price to the average price of an order of so many dollars; NaN beyond DEPTH levels.
    fn beyond_best(&self, side: &Side, order: f64) -> f64 {
        let (mut spent, mut bought, mut best) = (0.0, 0.0, f64::NAN);
        for (price, size) in side.iter().take(DEPTH) {
            let at = price.abs() as f64 / SCALE as f64;
            let dollars = self.dollars(at, *size);
            best = if best.is_nan() { at } else { best };
            if spent + dollars >= order {
                if spent == 0.0 {
                    return 0.0; // the best level is enough
                }
                return ((order / (bought + (order - spent) / at)) / best - 1.0).abs() * 1e4;
            }
            spent += dollars;
            bought += dollars / at;
        }
        f64::NAN
    }

    fn write_deep(&self, table: &mut Table, row: usize) {
        let Some((bid, ask)) = &self.tops else { return };
        for (c, side) in [bid, ask].into_iter().enumerate() {
            for m in 0..side.known {
                table.columns[2 * LEVELS * c + m][row] = (side.price[m] - side.price[0]) as f64 / SCALE as f64;
                table.columns[2 * LEVELS * c + LEVELS + m][row] = side.size[m];
            }
        }
    }

    fn write_second(&self, table: &mut Table, row: usize) {
        let Some((bid, ask)) = &self.tops else { return };
        if bid.known == 0 || ask.known == 0 {
            return;
        }
        let mid = (ask.price[0] - bid.price[0]) as f64 / 2.0 / SCALE as f64;
        let mut c = 0;
        for side in [bid, ask] {
            for m in 0..LEVELS {
                if m < side.known {
                    table.columns[c + m][row] = (side.price[m] - side.price[0]) as f64 / SCALE as f64;
                    table.columns[c + LEVELS + m][row] = side.size[m];
                }
            }
            c += 2 * LEVELS;
        }
        for side in [&self.bids, &self.asks] {
            let mut within = [0.0; BANDS.len()];
            let (mut spent, mut bought, mut reach) = (0.0, 0.0, 0.0);
            let mut paid = [f64::NAN; ORDERS.len()];
            for (price, size) in side.iter().take(DEPTH) {
                let at = price.abs() as f64 / SCALE as f64;
                let (distance, dollars) = ((at / mid - 1.0).abs() * 1e4, self.dollars(at, *size));
                for (sum, band) in within.iter_mut().zip(BANDS) {
                    if distance <= band + 1e-9 {
                        *sum += dollars;
                    }
                }
                for (cost, order) in paid.iter_mut().zip(ORDERS) {
                    if spent < order && spent + dollars >= order {
                        let coins = bought + (order - spent) / at; // coins for the dollars, at the prices on the way
                        *cost = ((order / coins) / mid - 1.0).abs() * 1e4;
                    }
                }
                spent += dollars;
                bought += dollars / at;
                reach = distance;
            }
            for (sum, band) in within.iter_mut().zip(BANDS) {
                if side.len() >= DEPTH && reach < band {
                    *sum = f64::NAN; // there is more to come than the levels show
                }
            }
            for (k, value) in std::iter::once(reach).chain(within).chain(paid).enumerate() {
                table.columns[c + k][row] = value;
            }
            c += 1 + BANDS.len() + ORDERS.len();
        }
    }
}

fn run() -> Result<(), String> {
    let arguments: Vec<String> = std::env::args().collect();
    let (want_deep, arguments) = match arguments.split_last() {
        Some((last, rest)) if last == "deep" => (true, rest),
        _ => (false, &arguments[..]),
    };
    let [_, kind, folder, midnight] = arguments else { return Err("usage: books linear|inverse FOLDER MIDNIGHT [deep]".into()) };
    let inverse = match kind.as_str() { "linear" => false, "inverse" => true, _ => return Err("linear or inverse?".into()) };
    let midnight: i64 = midnight.parse().map_err(|_| "midnight must be a whole number")?;

    let states = 4 * LEVELS + 2 * (1 + BANDS.len() + ORDERS.len());
    let mut tenths = Table::new(100, 16, 10..14);
    let mut deep = Table::new(100, if want_deep { 4 * LEVELS } else { 0 }, 0..0);
    let mut seconds = Table::new(1000, states + LEVELS, states..states + LEVELS);
    let mut book = Book { bids: Side::new(), asks: Side::new(), tops: None, inverse };
    let (mut messages, mut full, mut lost, mut crossed, mut held) = (0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut engine, mut late) = (0u64, 0i64);
    let (mut inner, mut differs, mut first_lost, mut first_full) = (0u64, 0u64, -1i64, -1i64);
    let (mut last_update, mut clock) = (0i64, i64::MIN);
    let mut quotes: Vec<Vec<f64>> = vec![Vec::with_capacity(1 << 20); 5];

    let mut input = io::BufReader::with_capacity(1 << 20, io::stdin().lock());
    let mut line = Vec::with_capacity(1 << 16);
    loop {
        line.clear();
        if input.read_until(b'\n', &mut line).map_err(|e| e.to_string())? == 0 {
            break;
        }
        if line.iter().all(|c| c.is_ascii_whitespace()) {
            continue;
        }
        let fail = |what: &str| format!("message {}: {what}", messages + 1);
        let head = &line[..line.len().min(200)];
        let snapshot = match (find(head, b"\"type\":\"snapshot\""), find(head, b"\"type\":\"delta\"")) {
            (Some(_), None) => true,
            (None, Some(_)) => false,
            _ => return Err(fail("neither a full book nor a change")),
        };
        let sent = whole(head, b"\"ts\":").ok_or_else(|| fail("no time"))?;
        let bids = find(&line, b"\"b\":[").ok_or_else(|| fail("no bids"))?;
        let tail = &line[line.len().saturating_sub(120)..];
        let update = whole(tail, b"\"u\":").ok_or_else(|| fail("no number"))?;
        let made = whole(tail, b"\"cts\":");
        if let Some(made) = made {
            engine += 1;
            late += sent - made;
        }
        let time = sent - midnight;
        held += (time < clock) as u64;
        clock = clock.max(time); // the order of the messages counts; a clock that runs back is held

        let (r, s) = (tenths.row(clock), seconds.row(clock));
        while tenths.next < r {
            let row = tenths.next;
            book.write_tenth(&mut tenths, row);
            if want_deep {
                book.write_deep(&mut deep, row);
            }
            tenths.next += 1;
        }
        while seconds.next < s {
            let row = seconds.next;
            book.write_second(&mut seconds, row);
            seconds.next += 1;
        }

        let mut before = None; // the rows that end before this message are written, now the old book may go
        if snapshot {
            before = book.tops.map(|_| (std::mem::take(&mut book.bids), std::mem::take(&mut book.asks)));
            book.bids.clear();
            book.asks.clear();
        }
        if !snapshot && update != last_update + 1 {
            lost += 1;
            first_lost = if first_lost < 0 { clock } else { first_lost };
        }
        last_update = update;
        if snapshot || book.tops.is_some() {
            let rest = apply(&line[bids..], &mut book.bids, -1).map_err(|e| fail(&e))?;
            let asks = find(rest, b"\"a\":[").ok_or_else(|| fail("no asks"))?;
            apply(&rest[asks..], &mut book.asks, 1).map_err(|e| fail(&e))?;
            if let (Some((bids, asks)), true) = (&before, time <= DAY) {
                inner += 1; // a full book inside the day: does it say the same as the replay so far?
                first_full = if first_full < 0 { clock } else { first_full };
                differs += (*bids != book.bids || *asks != book.asks) as u64;
            }
            let (bid, ask) = (top(&book.bids), top(&book.asks));
            crossed += (bid.known > 0 && ask.known > 0 && -bid.price[0] >= ask.price[0]) as u64;
            if let (Some((old_bid, old_ask)), false) = (&book.tops, snapshot) {
                let (demand, supply) = (added(old_bid, &bid), added(old_ask, &ask));
                if r < tenths.rows {
                    for (column, levels) in [(10, 0..1), (11, 1..5), (12, 5..10)] {
                        tenths.columns[column][r] += levels.map(|m| demand[m] - supply[m]).sum::<f64>();
                    }
                }
                if s < seconds.rows {
                    for m in 0..LEVELS {
                        seconds.columns[states + m][s] += demand[m] - supply[m];
                    }
                }
            }
            if r < tenths.rows {
                tenths.columns[13][r] += 1.0;
                tenths.columns[14][r] = (clock - r as i64 * tenths.step) as f64;
                tenths.columns[15][r] = made.map_or(f64::NAN, |made| (sent - made) as f64);
            }
            if bid.known > 0 && ask.known > 0 {
                let state = [clock as f64, -bid.price[0] as f64 / SCALE as f64, ask.price[0] as f64 / SCALE as f64, bid.size[0], ask.size[0]];
                for (column, value) in quotes.iter_mut().zip(state) {
                    column.push(value);
                }
            }
            book.tops = Some((bid, ask));
        }
        messages += 1;
        full += snapshot as u64;
    }
    if messages == 0 {
        return Err("the file is empty".into());
    }
    // after the last message the state stays; rows after a file that ends early are recognised by updates = 0
    for row in tenths.next..tenths.rows {
        book.write_tenth(&mut tenths, row);
        if want_deep {
            book.write_deep(&mut deep, row);
        }
    }
    for row in seconds.next..seconds.rows {
        book.write_second(&mut seconds, row);
    }

    for (name, columns) in [("quotes", &quotes), ("tenths", &tenths.columns), ("seconds", &seconds.columns), ("deep", &deep.columns)] {
        let mut out = BufWriter::with_capacity(1 << 20, File::create(format!("{folder}/{name}")).map_err(|e| e.to_string())?);
        for column in columns {
            for value in column {
                out.write_all(&value.to_le_bytes()).map_err(|e| e.to_string())?;
            }
        }
        out.flush().map_err(|e| e.to_string())?;
    }
    println!("{{\"messages\": {messages}, \"full\": {full}, \"lost\": {lost}, \"first_lost_ms\": {first_lost}, \
              \"full_inside\": {inner}, \"first_full_ms\": {first_full}, \"full_differs\": {differs}, \"crossed\": {crossed}, \"clock_back\": {held}, \
              \"with_engine_time\": {engine}, \"sent_after_ms\": {:.2}, \"last_ms\": {clock}}}",
             if engine > 0 { late as f64 / engine as f64 } else { 0.0 });
    Ok(())
}

fn main() {
    if let Err(problem) = run() {
        eprintln!("{problem}");
        std::process::exit(1);
    }
}
