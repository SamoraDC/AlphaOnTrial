//! Ties every result to the exact code, protocol and data that produced it.

use crate::calendar;
use crate::market::Market;
use crate::protocol::Protocol;
use crate::stats::basic::Test;
use anyhow::{bail, ensure, Context, Result};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;

include!("../source_hash.rs");

const LEDGER: &str = "data/research/ledger.jsonl";

/// Files that define a result, and the record of earlier ones. They must be
/// committed before a final run.
const TRACKED: [&str; 7] = [
    "config/research",
    "rust/backtest",
    "rust/Cargo.toml",
    "rust/Cargo.lock",
    "src/research",
    "data/research/manifest.json",
    LEDGER,
];

pub struct Project {
    pub root: PathBuf,
}

fn hex_sha256(bytes: impl AsRef<[u8]>) -> String {
    let digest = Sha256::digest(bytes);
    digest.iter().map(|b| format!("{b:02x}")).collect()
}

fn sha256(path: &Path) -> Result<String> {
    let bytes = std::fs::read(path).with_context(|| format!("cannot read {}", path.display()))?;
    Ok(hex_sha256(bytes))
}

/// Identifies a set of test results, up to rounding, and the rule that judges them.
pub fn fingerprint<'a>(
    protocol: &Protocol,
    tests: impl Iterator<Item = (&'a str, Test)>,
) -> String {
    let rule = format!(
        "{} {}\n",
        protocol.statistics.significance, protocol.decision.deflated_sharpe_minimum
    );
    let lines = tests.map(|(id, t)| format!("{id} {} {:.6e} {:.6e}\n", t.n, t.estimate, t.t));
    hex_sha256(rule + &lines.collect::<String>())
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

    /// Refuse a final run unless everything that defines it is committed and this
    /// binary was built from it.
    pub fn require_committed(&self) -> Result<String> {
        let mut arguments = vec!["status", "--porcelain", "--"];
        arguments.extend(TRACKED);
        let dirty = self.git(&arguments)?;
        if !dirty.is_empty() {
            bail!("commit these files before a final run:\n{dirty}");
        }
        ensure!(
            source_hash(&self.root.join("rust/backtest"))? == env!("SOURCE_SHA256"),
            "this binary was built from other sources; build it again before a final run"
        );
        self.git(&["rev-parse", "HEAD"])
    }

    /// Earlier runs. The file is committed even when empty: without it nobody could
    /// tell a first run from a repeated one.
    fn ledger(&self) -> Result<Vec<Value>> {
        let text = std::fs::read_to_string(self.root.join(LEDGER))
            .with_context(|| format!("{LEDGER} is missing; restore it from git"))?;
        text.lines()
            .map(|line| serde_json::from_str(line).context("damaged ledger"))
            .collect()
    }

    /// Tests already spent on this command: those of every distinct earlier result.
    /// Repeating a run spends nothing; dropping strategies takes nothing back.
    pub fn earlier_tests(&self, command: &str, fingerprint: &str) -> Result<usize> {
        let mut spent = BTreeMap::new();
        for entry in self.ledger()? {
            if entry["command"] == command && entry["fingerprint"] != fingerprint {
                let result = entry["fingerprint"].as_str().context("damaged ledger")?;
                let tests = entry["tests"].as_u64().context("damaged ledger")?;
                spent.insert(result.to_string(), tests as usize);
            }
        }
        Ok(spent.values().sum())
    }

    /// Hashes that tie a result to protocol, data and code.
    fn state(&self) -> Result<Value> {
        Ok(json!({
            "source_sha256": env!("SOURCE_SHA256"),
            "protocol_sha256": sha256(&self.protocol())?,
            "manifest_sha256": sha256(&self.root.join("data/research/manifest.json"))?,
        }))
    }

    /// Refuse to continue unless this command ran with the present protocol, data
    /// and code.
    pub fn require_logged(&self, command: &str) -> Result<()> {
        let state = self.state()?;
        let done = self
            .ledger()?
            .iter()
            .any(|entry| entry["command"] == command && entry["state"] == state);
        ensure!(
            done,
            "run `quant {command}` with the present protocol first"
        );
        Ok(())
    }

    /// Append one line before a result is shown. The file is part of the repository,
    /// so a repeated run leaves a trace unless someone removes it on purpose.
    pub fn log(
        &self,
        command: &str,
        commit: &str,
        fingerprint: &str,
        tests: usize,
        summary: Value,
    ) -> Result<usize> {
        let run = self.ledger()?.len() + 1;
        let entry = json!({
            "run": run,
            "time": chrono::Utc::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, true),
            "command": command,
            "commit": commit,
            "state": self.state()?,
            "fingerprint": fingerprint,
            "tests": tests,
            "earlier_tests": self.earlier_tests(command, fingerprint)?,
            "summary": summary,
        });
        let mut file = std::fs::OpenOptions::new()
            .append(true)
            .open(self.root.join(LEDGER))?;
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

#[cfg(test)]
mod tests {
    use super::*;

    fn project(name: &str) -> Project {
        let folder = std::env::temp_dir().join(format!("quant-{name}-{}", std::process::id()));
        for part in ["config/research", "data/research"] {
            std::fs::create_dir_all(folder.join(part)).unwrap();
        }
        std::fs::write(folder.join("config/research/protocol.toml"), "").unwrap();
        std::fs::write(folder.join("data/research/manifest.json"), "{}").unwrap();
        std::fs::write(folder.join(LEDGER), "").unwrap();
        Project { root: folder }
    }

    fn protocol() -> Protocol {
        let path =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../../config/research/protocol.toml");
        Protocol::read(&path).unwrap()
    }

    #[test]
    fn earlier_tests_are_never_forgotten() {
        let project = project("ledger");
        let result = |estimate| {
            let test = Test::new(estimate, 1.0, 100);
            fingerprint(&protocol(), [("a", test)].into_iter())
        };
        let (first, second) = (result(1.0), result(2.0));
        assert_eq!(first, result(1.0 + 1e-12), "rounding is not a new result");
        let earlier = |command: &str, print: &str| project.earlier_tests(command, print).unwrap();
        let log = |command: &str, print: &str, tests| {
            project
                .log(command, "c", print, tests, Value::Null)
                .unwrap()
        };
        assert_eq!(earlier("x", &first), 0);
        assert_eq!(log("x", &first, 9), 1);
        assert_eq!(earlier("x", &first), 0, "repeating is free");
        assert_eq!(earlier("x", &second), 9);
        assert_eq!(earlier("y", &second), 0, "another command");
        // Dropping eight of the nine does not take their tests back.
        assert_eq!(log("x", &second, 1), 2);
        assert_eq!(earlier("x", &result(3.0)), 10);
        assert_eq!(log("x", &second, 1), 3);
        assert_eq!(earlier("x", &result(3.0)), 10);
        assert_eq!(earlier("x", &first), 1);

        project.require_logged("x").unwrap();
        assert!(project.require_logged("y").is_err());
        std::fs::write(project.root.join("data/research/manifest.json"), "{ }").unwrap();
        assert!(project.require_logged("x").is_err(), "other data");

        std::fs::remove_file(project.root.join(LEDGER)).unwrap();
        assert!(project.earlier_tests("x", &first).is_err(), "no ledger");
        std::fs::remove_dir_all(&project.root).unwrap();
    }

    #[test]
    fn a_looser_rule_is_another_result() {
        let test = [("a", Test::new(1.0, 1.0, 100))];
        let mut looser = protocol();
        let strict = fingerprint(&looser, test.into_iter());
        looser.decision.deflated_sharpe_minimum = 0.8;
        assert_ne!(strict, fingerprint(&looser, test.into_iter()));
        looser = protocol();
        looser.statistics.significance = 0.1;
        assert_ne!(strict, fingerprint(&looser, test.into_iter()));
    }

    #[test]
    fn this_build_matches_its_own_sources() {
        let folder = Path::new(env!("CARGO_MANIFEST_DIR"));
        assert_eq!(source_hash(folder).unwrap(), env!("SOURCE_SHA256"));
    }
}
