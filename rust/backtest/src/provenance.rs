//! Ties every result to the exact code, protocol and data that produced it.

use crate::calendar;
use crate::market::Market;
use anyhow::{bail, ensure, Context, Result};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;

/// Files that define a result. They must be committed before a final run.
const TRACKED: [&str; 4] = [
    "config/research",
    "rust/backtest",
    "src/research",
    "data/research/manifest.json",
];

pub struct Project {
    pub root: PathBuf,
}

fn sha256(path: &Path) -> Result<String> {
    let bytes = std::fs::read(path).with_context(|| format!("cannot read {}", path.display()))?;
    Ok(Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect())
}

impl Project {
    pub fn panels(&self) -> PathBuf {
        self.root.join("data/research/panels")
    }

    pub fn protocol(&self) -> PathBuf {
        self.root.join("config/research/protocol.toml")
    }

    fn git(&self, arguments: &[&str]) -> Result<String> {
        let output = Command::new("git")
            .arg("-C")
            .arg(&self.root)
            .args(arguments)
            .output()
            .context("cannot run git")?;
        ensure!(output.status.success(), "git {arguments:?} failed");
        Ok(String::from_utf8_lossy(&output.stdout).trim().to_string())
    }

    /// Every panel must match the hash recorded when it was built.
    pub fn verify_panels(&self) -> Result<usize> {
        let path = self.root.join("data/research/manifest.json");
        let manifest: Value = serde_json::from_str(&std::fs::read_to_string(path)?)?;
        let panels = manifest["panels"].as_object().context("bad manifest")?;
        for (name, info) in panels {
            let actual = sha256(&self.panels().join(format!("{name}.csv")))?;
            ensure!(
                info["sha256"] == Value::String(actual),
                "panel {name} differs from the manifest; rebuild it or commit the new manifest"
            );
        }
        Ok(panels.len())
    }

    /// Sessions in the data that contradict the rule-based exchange calendar.
    pub fn calendar_exceptions(&self, market: &Market) -> (Vec<String>, Vec<String>) {
        let dates = market.dates();
        let unexpected = dates
            .iter()
            .filter(|&&d| !calendar::is_session(d))
            .map(|d| d.to_string())
            .collect();
        let mut closed = Vec::new();
        for pair in dates.windows(2) {
            let mut day = calendar::next_session(pair[0]);
            while day < pair[1] {
                closed.push(day.to_string());
                day = calendar::next_session(day);
            }
        }
        (unexpected, closed)
    }

    /// Refuse a final run unless everything that defines it is committed.
    pub fn require_committed(&self) -> Result<String> {
        let mut arguments = vec!["status", "--porcelain", "--"];
        arguments.extend(TRACKED);
        let dirty = self.git(&arguments)?;
        if !dirty.is_empty() {
            bail!("commit these files before a final run:\n{dirty}");
        }
        self.git(&["rev-parse", "HEAD"])
    }

    /// Append one line per final run. The file is part of the repository, so a
    /// repeated run cannot be hidden.
    pub fn log(&self, command: &str, commit: &str, summary: Value) -> Result<usize> {
        let path = self.root.join("data/research/ledger.jsonl");
        let previous = std::fs::read_to_string(&path).unwrap_or_default();
        let run = previous.lines().count() + 1;
        let entry = json!({
            "run": run,
            "time": chrono::Utc::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, true),
            "command": command,
            "commit": commit,
            "protocol_sha256": sha256(&self.protocol())?,
            "manifest_sha256": sha256(&self.root.join("data/research/manifest.json"))?,
            "summary": summary,
        });
        let mut file = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(path)?;
        writeln!(file, "{entry}")?;
        Ok(run)
    }

    pub fn save(&self, name: &str, value: &impl serde::Serialize) -> Result<PathBuf> {
        let folder = self.root.join("data/research/results");
        std::fs::create_dir_all(&folder)?;
        let path = folder.join(format!("{name}.json"));
        std::fs::write(&path, serde_json::to_string_pretty(value)? + "\n")?;
        Ok(path)
    }
}
