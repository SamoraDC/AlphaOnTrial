/// High-performance technical indicators with SIMD optimization
use wide::f64x4;

/// Simple Moving Average (SMA)
pub struct SMA {
    window: usize,
    buffer: Vec<f64>,
    position: usize,
    sum: f64,
    count: usize,
}

impl SMA {
    pub fn new(window: usize) -> Self {
        Self {
            window,
            buffer: vec![0.0; window],
            position: 0,
            sum: 0.0,
            count: 0,
        }
    }

    /// `None` until `window` values are seen. A non-finite value (or a zero
    /// window) yields `None` and leaves the state untouched.
    #[inline]
    pub fn update(&mut self, value: f64) -> Option<f64> {
        if !value.is_finite() || self.window == 0 {
            return None;
        }
        let old_value = self.buffer[self.position];
        self.buffer[self.position] = value;
        self.position = (self.position + 1) % self.window;

        if self.count < self.window {
            self.count += 1;
        }
        if self.position == 0 {
            // Re-sum once per cycle so rounding errors cannot accumulate.
            self.sum = self.buffer.iter().sum();
        } else {
            self.sum += value - old_value;
        }
        (self.count == self.window).then(|| self.sum / self.window as f64)
    }
}

/// Exponential Moving Average (EMA)
pub struct EMA {
    alpha: f64,
    value: Option<f64>,
}

impl EMA {
    pub fn new(period: usize) -> Self {
        let alpha = 2.0 / (period as f64 + 1.0);
        Self { alpha, value: None }
    }

    /// Seeded with the first value. A non-finite value is ignored and the
    /// previous average returned (NaN if there is none).
    #[inline]
    pub fn update(&mut self, price: f64) -> f64 {
        if !price.is_finite() {
            return self.value.unwrap_or(f64::NAN);
        }
        let value = match self.value {
            Some(prev) => self.alpha * price + (1.0 - self.alpha) * prev,
            None => price,
        };
        self.value = Some(value);
        value
    }
}

/// Wilder's smoothing: seeded with the simple mean of the first `period`
/// values, then `avg = (avg * (period - 1) + value) / period`.
struct Wilder {
    period: usize,
    count: usize,
    average: f64,
}

impl Wilder {
    fn new(period: usize) -> Self {
        Self {
            period,
            count: 0,
            average: 0.0,
        }
    }

    fn update(&mut self, value: f64) -> Option<f64> {
        if self.period == 0 {
            return None;
        }
        if self.count < self.period {
            self.count += 1;
            self.average += (value - self.average) / self.count as f64;
        } else {
            self.average += (value - self.average) / self.period as f64;
        }
        (self.count == self.period).then_some(self.average)
    }
}

/// Relative Strength Index (RSI), Wilder's definition
pub struct RSI {
    gains: Wilder,
    losses: Wilder,
    last_price: Option<f64>,
}

impl RSI {
    pub fn new(period: usize) -> Self {
        Self {
            gains: Wilder::new(period),
            losses: Wilder::new(period),
            last_price: None,
        }
    }

    /// `None` until `period` price changes are seen, or for a non-finite price.
    pub fn update(&mut self, price: f64) -> Option<f64> {
        if !price.is_finite() {
            return None;
        }
        let change = price - self.last_price.replace(price)?;
        let avg_gain = self.gains.update(change.max(0.0));
        let avg_loss = self.losses.update((-change).max(0.0));
        let (gain, loss) = (avg_gain?, avg_loss?);
        Some(if gain + loss > 0.0 {
            100.0 * gain / (gain + loss)
        } else {
            50.0
        })
    }
}

/// MACD (Moving Average Convergence Divergence)
pub struct MACD {
    fast_ema: EMA,
    slow_ema: EMA,
    signal_ema: EMA,
}

impl MACD {
    pub fn new(fast_period: usize, slow_period: usize, signal_period: usize) -> Self {
        Self {
            fast_ema: EMA::new(fast_period),
            slow_ema: EMA::new(slow_period),
            signal_ema: EMA::new(signal_period),
        }
    }

    /// Returns (MACD line, Signal line, Histogram)
    pub fn update(&mut self, price: f64) -> (f64, f64, f64) {
        let fast = self.fast_ema.update(price);
        let slow = self.slow_ema.update(price);
        let macd = fast - slow;
        let signal = self.signal_ema.update(macd);
        let histogram = macd - signal;

        (macd, signal, histogram)
    }
}

/// Bollinger Bands (population standard deviation)
pub struct BollingerBands {
    window: usize,
    num_std: f64,
    buffer: Vec<f64>,
    position: usize,
}

impl BollingerBands {
    /// Bands two standard deviations wide.
    pub fn new(window: usize) -> Self {
        Self::with_std_dev(window, 2.0)
    }

    pub fn with_std_dev(window: usize, num_std: f64) -> Self {
        Self {
            window,
            num_std,
            buffer: Vec::with_capacity(window),
            position: 0,
        }
    }

    /// `(lower, middle, upper)` once `window` values are seen.
    pub fn update(&mut self, value: f64) -> Option<(f64, f64, f64)> {
        let valid_width = self.num_std.is_finite() && self.num_std >= 0.0;
        if !value.is_finite() || self.window == 0 || !valid_width {
            return None;
        }
        if self.buffer.len() < self.window {
            self.buffer.push(value);
        } else {
            self.buffer[self.position] = value;
        }
        self.position = (self.position + 1) % self.window;
        if self.buffer.len() < self.window {
            return None;
        }

        let n = self.window as f64;
        let middle = self.buffer.iter().sum::<f64>() / n;
        let variance = self
            .buffer
            .iter()
            .map(|v| (v - middle).powi(2))
            .sum::<f64>()
            / n;
        let width = self.num_std * variance.sqrt();
        Some((middle - width, middle, middle + width))
    }
}

/// SIMD-accelerated price momentum calculation
#[inline]
pub fn calculate_momentum_simd(prices: &[f64], period: usize) -> Vec<f64> {
    if prices.len() < period {
        return vec![];
    }

    let mut momentum = vec![0.0; prices.len() - period];

    // Process 4 elements at a time with SIMD
    let chunks = (prices.len() - period) / 4;
    for i in 0..chunks {
        let idx = i * 4;

        let current = f64x4::new([
            prices[idx + period],
            prices[idx + period + 1],
            prices[idx + period + 2],
            prices[idx + period + 3],
        ]);
        let old = f64x4::new([
            prices[idx],
            prices[idx + 1],
            prices[idx + 2],
            prices[idx + 3],
        ]);

        let diff = current - old;
        let result = (diff / old) * f64x4::splat(100.0);

        let result_array = result.to_array();
        momentum[idx..idx + 4].copy_from_slice(&result_array);
    }

    // Handle remaining elements
    let remainder_start = chunks * 4;
    for i in remainder_start..(prices.len() - period) {
        let current = prices[i + period];
        let old = prices[i];
        momentum[i] = (current - old) / old * 100.0;
    }

    momentum
}

/// SIMD-accelerated returns calculation
#[inline]
pub fn calculate_returns_simd(prices: &[f64]) -> Vec<f64> {
    if prices.len() < 2 {
        return vec![];
    }

    let mut returns = vec![0.0; prices.len() - 1];

    let chunks = (prices.len() - 1) / 4;
    for i in 0..chunks {
        let idx = i * 4;

        let p1 = f64x4::new([
            prices[idx + 1],
            prices[idx + 2],
            prices[idx + 3],
            prices[idx + 4],
        ]);
        let p0 = f64x4::new([
            prices[idx],
            prices[idx + 1],
            prices[idx + 2],
            prices[idx + 3],
        ]);

        let ratio = p1 / p0;
        let log_returns = ratio.ln();

        let result_array = log_returns.to_array();
        returns[idx..idx + 4].copy_from_slice(&result_array);
    }

    let remainder_start = chunks * 4;
    for i in remainder_start..(prices.len() - 1) {
        returns[i] = (prices[i + 1] / prices[i]).ln();
    }

    returns
}

/// Series helpers. Outputs start at the first fully warmed-up input, so they
/// are aligned to the end of the input. Any non-finite or mismatched input
/// yields an empty result rather than a silently shifted series.
fn all_finite(series: &[f64]) -> bool {
    series.iter().all(|v| v.is_finite())
}

pub fn rsi(prices: &[f64], period: usize) -> Vec<f64> {
    if !all_finite(prices) {
        return vec![];
    }
    let mut calc = RSI::new(period);
    prices.iter().filter_map(|&p| calc.update(p)).collect()
}

pub fn macd(prices: &[f64], fast: usize, slow: usize, signal: usize) -> Vec<f64> {
    if !all_finite(prices) {
        return vec![];
    }
    let mut calc = MACD::new(fast, slow, signal);
    prices.iter().map(|&p| calc.update(p).0).collect()
}

pub fn bollinger_bands(
    prices: &[f64],
    period: usize,
    std_dev: f64,
) -> (Vec<f64>, Vec<f64>, Vec<f64>) {
    let (mut lower, mut middle, mut upper) = (Vec::new(), Vec::new(), Vec::new());
    if !all_finite(prices) {
        return (lower, middle, upper);
    }
    let mut bb = BollingerBands::with_std_dev(period, std_dev);
    for (l, m, u) in prices.iter().filter_map(|&p| bb.update(p)) {
        lower.push(l);
        middle.push(m);
        upper.push(u);
    }
    (lower, middle, upper)
}

/// Wilder's Average True Range; the first value is at bar index `period`.
pub fn atr(highs: &[f64], lows: &[f64], closes: &[f64], period: usize) -> Vec<f64> {
    let aligned = highs.len() == closes.len() && lows.len() == closes.len();
    if !aligned || ![highs, lows, closes].iter().all(|s| all_finite(s)) {
        return vec![];
    }
    let mut average = Wilder::new(period);
    (1..closes.len())
        .filter_map(|i| {
            let previous = closes[i - 1];
            let true_range = (highs[i] - lows[i])
                .max((highs[i] - previous).abs())
                .max((lows[i] - previous).abs());
            average.update(true_range)
        })
        .collect()
}
