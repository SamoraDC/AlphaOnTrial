//! Scheduled sessions of the New York Stock Exchange.
//!
//! The exchange publishes its holidays years ahead, so a strategy may know that
//! today is the last session of the month. Deriving that from the next row of
//! the data would be a peek at the future, so it is derived from the rules.
//! Unscheduled closures (2001-09-11, hurricane Sandy, state funerals) are not in
//! the rules, exactly as nobody knew them in advance.

use chrono::{Datelike, Days, NaiveDate, Weekday};

/// True if the exchange had scheduled a session on this date (1990 onwards).
pub fn is_session(date: NaiveDate) -> bool {
    !matches!(date.weekday(), Weekday::Sat | Weekday::Sun) && !is_holiday(date)
}

pub fn next_session(date: NaiveDate) -> NaiveDate {
    let mut day = date + Days::new(1);
    while !is_session(day) {
        day = day + Days::new(1);
    }
    day
}

pub fn is_last_session_of_month(date: NaiveDate) -> bool {
    next_session(date).month() != date.month()
}

/// 1 for the first scheduled session of the month, 2 for the second, and so on.
pub fn session_of_month(date: NaiveDate) -> u32 {
    (1..=date.day())
        .filter_map(|day| date.with_day(day))
        .filter(|&day| is_session(day))
        .count() as u32
}

fn is_holiday(date: NaiveDate) -> bool {
    let (year, month, day) = (date.year(), date.month(), date.day());
    let monday = date.weekday() == Weekday::Mon;
    let nth = (day - 1) / 7 + 1;
    match month {
        1 => {
            // A Saturday New Year is not observed on the Friday before.
            day == 1 || (day == 2 && monday) || (year >= 1998 && monday && nth == 3)
        }
        2 => monday && nth == 3,
        3 | 4 => date + Days::new(2) == easter(year),
        5 => monday && day > 24,
        6 => year >= 2022 && observed(date, 6, 19),
        7 => observed(date, 7, 4),
        9 => monday && nth == 1,
        11 => date.weekday() == Weekday::Thu && nth == 4,
        12 => observed(date, 12, 25),
        _ => false,
    }
}

/// Fixed holidays move to Friday from Saturday and to Monday from Sunday.
fn observed(date: NaiveDate, month: u32, day: u32) -> bool {
    let Some(holiday) = NaiveDate::from_ymd_opt(date.year(), month, day) else {
        return false;
    };
    date == match holiday.weekday() {
        Weekday::Sat => holiday - Days::new(1),
        Weekday::Sun => holiday + Days::new(1),
        _ => holiday,
    }
}

/// Easter Sunday, anonymous Gregorian algorithm.
fn easter(year: i32) -> NaiveDate {
    let a = year % 19;
    let (b, c) = (year / 100, year % 100);
    let (d, e) = (b / 4, b % 4);
    let g = (b - (b + 8) / 25 + 1) / 3;
    let h = (19 * a + b - d - g + 15) % 30;
    let (i, k) = (c / 4, c % 4);
    let l = (32 + 2 * e + 2 * i - h - k) % 7;
    let m = (a + 11 * h + 22 * l) / 451;
    let n = h + l - 7 * m + 114;
    NaiveDate::from_ymd_opt(year, (n / 31) as u32, (n % 31 + 1) as u32).unwrap_or(NaiveDate::MIN)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn d(y: i32, m: u32, day: u32) -> NaiveDate {
        NaiveDate::from_ymd_opt(y, m, day).unwrap()
    }

    #[test]
    fn known_holidays_and_sessions() {
        for closed in [
            d(2024, 1, 1),
            d(2024, 1, 15),
            d(2024, 3, 29), // Good Friday
            d(2024, 5, 27),
            d(2024, 6, 19),
            d(2024, 7, 4),
            d(2024, 9, 2),
            d(2024, 11, 28),
            d(2024, 12, 25),
            d(2021, 12, 24), // Christmas on a Saturday
            d(2023, 1, 2),   // New Year on a Sunday
        ] {
            assert!(!is_session(closed), "{closed} should be closed");
        }
        // New Year 2022 fell on a Saturday: the Friday before was a session.
        for open in [
            d(2021, 12, 31),
            d(1997, 1, 20),
            d(2021, 6, 18),
            d(2024, 11, 29),
        ] {
            assert!(is_session(open), "{open} should be open");
        }
    }

    #[test]
    fn month_boundaries() {
        assert!(is_last_session_of_month(d(2024, 3, 28))); // the 29th was Good Friday
        assert!(!is_last_session_of_month(d(2024, 5, 30)));
        assert!(is_last_session_of_month(d(2021, 5, 28))); // the 31st was Memorial Day
        assert_eq!(session_of_month(d(2024, 1, 2)), 1);
        assert_eq!(session_of_month(d(2024, 1, 4)), 3);
    }
}
