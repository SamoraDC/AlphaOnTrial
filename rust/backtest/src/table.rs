//! A dated table of returns read from CSV. Blank cells are missing (NaN).

use anyhow::{bail, ensure, Context, Result};
use chrono::NaiveDate;
use std::path::Path;

#[derive(Debug, Clone)]
pub struct Table {
    pub dates: Vec<NaiveDate>,
    pub columns: Vec<String>,
    values: Vec<Vec<f64>>,
}

impl Table {
    pub fn read(path: &Path) -> Result<Self> {
        let text = std::fs::read_to_string(path).with_context(|| {
            format!(
                "cannot read {}; run `python -m src.research.build --download` first",
                path.display()
            )
        })?;
        Self::parse(&text).with_context(|| format!("invalid table {}", path.display()))
    }

    pub fn parse(text: &str) -> Result<Self> {
        let mut lines = text.lines();
        let header = lines.next().context("empty file")?;
        let columns: Vec<String> = header.split(',').skip(1).map(str::to_string).collect();
        let mut dates = Vec::new();
        let mut values = vec![Vec::new(); columns.len()];
        for line in lines.filter(|line| !line.is_empty()) {
            let mut cells = line.split(',');
            let date = cells.next().unwrap_or_default();
            let date = NaiveDate::parse_from_str(date, "%Y-%m-%d")
                .with_context(|| format!("bad date {date:?}"))?;
            if dates.last().is_some_and(|&last| last >= date) {
                bail!("dates are not strictly increasing at {date}");
            }
            dates.push(date);
            let mut count = 0;
            for (cell, column) in cells.zip(values.iter_mut()) {
                let value = match cell {
                    "" => f64::NAN,
                    text => text
                        .parse()
                        .with_context(|| format!("bad number {text:?} on {date}"))?,
                };
                ensure!(!f64::is_infinite(value), "infinite value on {date}");
                column.push(value);
                count += 1;
            }
            ensure!(count == columns.len(), "wrong number of cells on {date}");
        }
        Ok(Self {
            dates,
            columns,
            values,
        })
    }

    pub fn column(&self, name: &str) -> Result<&[f64]> {
        let index = self
            .columns
            .iter()
            .position(|column| column == name)
            .with_context(|| format!("no column {name:?}"))?;
        Ok(&self.values[index])
    }

    pub fn into_columns(self) -> Vec<Vec<f64>> {
        self.values
    }
}

#[cfg(test)]
mod tests {
    use super::Table;

    #[test]
    fn parses_blanks_and_rejects_bad_input() {
        let table = Table::parse("date,a,b\n2020-01-31,0.1,\n2020-02-29,-0.2,0.3\n").unwrap();
        assert_eq!(table.column("a").unwrap(), [0.1, -0.2]);
        assert!(table.column("b").unwrap()[0].is_nan());
        assert!(table.column("c").is_err());
        assert!(Table::parse("date,a\n2020-02-29,1\n2020-01-31,1\n").is_err());
        assert!(Table::parse("date,a\n2020-02-29,1,2,3\n2020-03-31\n").is_err());
        assert!(Table::parse("date,a\n2020-02-29,x\n").is_err());
    }
}
