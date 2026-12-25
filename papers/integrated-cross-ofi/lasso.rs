// Many small LASSO regressions with cross-validation, the estimator of the cross-impact models of the paper.
//
// Every regression uses a run of rows of one table of predictors. Predictors are divided by their standard deviation in
// that run. The path of solutions is followed exactly, corner by corner (Efron, Hastie, Johnstone and Tibshirani, 2004), and
// read at PENALTIES values from the largest useful penalty down to a thousandth of it, as scikit-learn does by default. The
// penalty with the smallest error in five folds of consecutive rows wins.
//
// stdin   8-byte whole numbers: rows, predictors, regressions; then for each regression: column of y, first row, number of rows,
//         first and last column of its own predictors, 1 if all others may enter too; then the predictors row by row and the ys
//         row by row (8-byte floats).
// stdout  for each regression 8-byte floats: the constant and one slope per predictor; NaN when a number was missing.

use std::io::{Read, Write};

const PENALTIES: usize = 100;
const SMALLEST: f64 = 1e-3;
const FOLDS: usize = 5;
const TINY: f64 = 1e-10;

/// Solutions for falling `penalties` of min 1/(2n) |y - xb|^2 + penalty |b|_1, from the covariances `g` of the predictors, those with
/// y, and the largest number of slopes that n rows allow. One row of `out` per penalty.
fn path(g: &[f64], cov: &[f64], limit: usize, penalties: &[f64], out: &mut [f64]) {
    let p = cov.len();
    out.fill(0.0);
    let mut c = cov.to_vec();
    let mut closed: Vec<bool> = (0..p).map(|j| g[j * p + j] < TINY).collect(); // in the active set, or useless
    let mut beta = vec![0.0; p];
    let (mut active, mut signs): (Vec<usize>, Vec<f64>) = (Vec::new(), Vec::new());
    let mut l = vec![0.0; limit * limit]; // Cholesky factor of the covariances of the active set
    let mut left: Option<usize> = None; // just dropped: may not come back at once
    let Some(first) = (0..p).filter(|&j| !closed[j]).max_by(|&a, &b| c[a].abs().total_cmp(&c[b].abs())) else { return };
    let mut lambda = c[first].abs();
    if lambda <= TINY {
        return;
    }
    let mut next = penalties.iter().take_while(|&&v| v >= lambda).count();
    let mut factored = 0; // rows of l that are up to date
    let mut slope = vec![0.0; p];
    let mut newcomer = Some(first);
    for _ in 0..100 * limit {
        if let Some(j) = newcomer.take() {
            active.push(j);
            signs.push(c[j].signum());
            closed[j] = true;
        }
        let mut k = active.len();
        while factored < k {
            let i = factored;
            for j in 0..=i {
                let mut s = g[active[i] * p + active[j]];
                for m in 0..j {
                    s -= l[i * limit + m] * l[j * limit + m];
                }
                l[i * limit + j] = if i == j { s.max(0.0).sqrt() } else { s / l[j * limit + j] };
            }
            if l[i * limit + i] < 1e-5 {
                // a combination of the others: it adds nothing and stays out
                beta[active.remove(i)] = 0.0;
                signs.remove(i);
                k -= 1;
            } else {
                factored += 1;
            }
        }
        if k == 0 {
            break;
        }
        let mut d = signs.clone(); // change of the active slopes per unit of falling penalty
        for i in 0..k {
            for m in 0..i {
                d[i] -= l[i * limit + m] * d[m];
            }
            d[i] /= l[i * limit + i];
        }
        for i in (0..k).rev() {
            d[i] /= l[i * limit + i];
            for m in 0..i {
                d[m] -= l[i * limit + m] * d[i];
            }
        }
        slope.fill(0.0);
        for (&j, w) in active.iter().zip(&d) {
            for (s, v) in slope.iter_mut().zip(&g[j * p..(j + 1) * p]) {
                *s += w * v;
            }
        }
        // how far until a predictor enters or leaves
        let mut step = lambda;
        let mut leaves: Option<usize> = None;
        if k < limit {
            for j in (0..p).filter(|&j| !closed[j]) {
                for (top, bottom) in [(lambda - c[j], 1.0 - slope[j]), (lambda + c[j], 1.0 + slope[j])] {
                    if bottom > TINY && top < step * bottom && (top > TINY * bottom || left != Some(j)) {
                        step = (top / bottom).max(0.0);
                        newcomer = Some(j);
                    }
                }
            }
        }
        for (i, &j) in active.iter().enumerate() {
            let to_zero = -beta[j] / d[i];
            if to_zero > TINY && to_zero < step {
                step = to_zero;
                newcomer = None;
                leaves = Some(i);
            }
        }
        while next < penalties.len() && penalties[next] >= lambda - step {
            for (i, &j) in active.iter().enumerate() {
                out[next * p + j] = beta[j] + (lambda - penalties[next]) * d[i];
            }
            next += 1;
        }
        if next == penalties.len() {
            return;
        }
        for (i, &j) in active.iter().enumerate() {
            beta[j] += step * d[i];
        }
        for (v, s) in c.iter_mut().zip(&slope) {
            *v -= step * s;
        }
        lambda -= step;
        left = None;
        if let Some(i) = leaves {
            let j = active.remove(i);
            signs.remove(i);
            beta[j] = 0.0;
            closed[j] = false;
            factored = i;
            left = Some(j);
        } else if newcomer.is_none() {
            break;
        }
    }
    for k in next..penalties.len() {
        out[k * p..(k + 1) * p].copy_from_slice(&beta); // not reached: the last solution stays
    }
}

/// Adds weight * v v' to the square matrix `g`.
fn add_square(g: &mut [f64], v: &[f64], weight: f64) {
    for (line, a) in g.chunks_exact_mut(v.len()).zip(v) {
        for (s, b) in line.iter_mut().zip(v) {
            *s += weight * a * b;
        }
    }
}

/// Constant and slopes for `x`, one row after the other with columns of mean zero, with the penalty chosen in five folds.
fn fit(x: &[f64], y: &[f64]) -> (f64, Vec<f64>) {
    let n = y.len();
    let p = x.len() / n;
    let ym = y.iter().sum::<f64>() / n as f64;
    let (mut whole, mut cov) = (vec![0.0; p * p], vec![0.0; p]); // sums over all rows
    for (row, v) in x.chunks_exact(p).zip(y) {
        add_square(&mut whole, row, 1.0);
        cov.iter_mut().zip(row).for_each(|(c, a)| *c += a * (v - ym));
    }
    let largest = cov.iter().fold(0.0, |a: f64, v| a.max(v.abs())) / n as f64;
    if largest <= TINY {
        return (ym, vec![0.0; p]);
    }
    let penalties: Vec<f64> = (0..PENALTIES).map(|k| largest * SMALLEST.powf(k as f64 / (PENALTIES - 1) as f64)).collect();
    let mut found = vec![0.0; PENALTIES * p];
    let mut errors = vec![0.0; PENALTIES];
    let mut start = 0;
    for fold in 0..FOLDS {
        let size = n / FOLDS + usize::from(fold < n % FOLDS);
        let (out, m) = (start..start + size, (n - size) as f64);
        let (mut g, mut c, mut mean) = (whole.clone(), cov.clone(), vec![0.0; p]);
        let mut shift = 0.0; // sum of y - ym over the rows inside
        for r in out.clone() {
            let row = &x[r * p..(r + 1) * p];
            add_square(&mut g, row, -1.0);
            shift -= y[r] - ym;
            for j in 0..p {
                c[j] -= row[j] * (y[r] - ym);
                mean[j] -= row[j] / m;
            }
        }
        add_square(&mut g, &mean, -m);
        g.iter_mut().for_each(|v| *v /= m);
        for j in 0..p {
            c[j] = (c[j] - mean[j] * shift) / m;
        }
        path(&g, &c, p.min(n - size - 1), &penalties, &mut found);
        for (k, b) in found.chunks_exact(p).enumerate() {
            let used: Vec<usize> = (0..p).filter(|&j| b[j] != 0.0).collect();
            let sum: f64 = out.clone().map(|r| {
                let guess: f64 = used.iter().map(|&j| b[j] * (x[r * p + j] - mean[j])).sum();
                (y[r] - ym - shift / m - guess).powi(2)
            }).sum();
            errors[k] += sum / size as f64;
        }
        start += size;
    }
    let best = (0..PENALTIES).fold(0, |b, k| if errors[k] < errors[b] { k } else { b });
    whole.iter_mut().chain(cov.iter_mut()).for_each(|v| *v /= n as f64);
    path(&whole, &cov, p.min(n - 1), &penalties[..=best], &mut found[..(best + 1) * p]);
    (ym, found[best * p..(best + 1) * p].to_vec())
}

fn main() {
    let mut bytes = Vec::new();
    std::io::stdin().read_to_end(&mut bytes).unwrap();
    let words: Vec<[u8; 8]> = bytes.chunks_exact(8).map(|b| b.try_into().unwrap()).collect();
    let whole = |k: usize| i64::from_le_bytes(words[k]) as usize;
    let (rows, p, many) = (whole(0), whole(1), whole(2));
    let at_x = 3 + 6 * many;
    let at_y = at_x + rows * p;
    let ys = (words.len() - at_y) / rows;
    let x = |r: usize, j: usize| f64::from_le_bytes(words[at_x + r * p + j]);
    let y = |r: usize, j: usize| f64::from_le_bytes(words[at_y + r * ys + j]);
    let mut out: Vec<u8> = Vec::with_capacity(many * (p + 1) * 8);
    for k in 0..many {
        let job: Vec<usize> = (0..6).map(|i| whole(3 + 6 * k + i)).collect();
        let (first, n) = (job[1], job[2]);
        let used: Vec<usize> = (0..p).filter(|&j| job[5] == 1 || (j >= job[3] && j <= job[4])).collect();
        let target: Vec<f64> = (first..first + n).map(|r| y(r, job[0])).collect();
        let mut table = vec![0.0; used.len() * n];
        let mut scale = Vec::with_capacity(used.len());
        for (i, &j) in used.iter().enumerate() {
            let values: Vec<f64> = (first..first + n).map(|r| x(r, j)).collect();
            let mean = values.iter().sum::<f64>() / n as f64;
            let sd = (values.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / n as f64).sqrt();
            let unit = if sd == 0.0 { 1.0 } else { sd }; // a missing number stays missing
            for (r, v) in values.iter().enumerate() {
                table[r * used.len() + i] = (v - mean) / unit;
            }
            scale.push((mean, unit));
        }
        let mut line = vec![0.0; p + 1];
        if table.iter().chain(&target).all(|v| v.is_finite()) {
            let (constant, slopes) = fit(&table, &target);
            line[0] = constant;
            for ((&j, b), (mean, unit)) in used.iter().zip(&slopes).zip(&scale) {
                line[1 + j] = b / unit;
                line[0] -= b / unit * mean;
            }
        } else {
            line.fill(f64::NAN);
        }
        for v in line {
            out.extend(v.to_le_bytes());
        }
    }
    std::io::stdout().write_all(&out).unwrap();
}
