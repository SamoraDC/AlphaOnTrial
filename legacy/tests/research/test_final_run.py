"""
The final commands on invented data: what they refuse, record and reveal.

Needs the compiled binary: ``cargo build -p backtest --profile research`` and, if
it is not in rust/target, QUANT_BIN pointing at it.
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

from tests.research import synthetic

BINARY = Path(os.environ.get("QUANT_BIN", synthetic.ROOT / "rust" / "target" / "research" / "quant"))
pytestmark = pytest.mark.skipif(not BINARY.exists(), reason=f"{BINARY} is not built")


STATE = {"source_sha256", "protocol_sha256", "manifest_sha256"}


def quant(root: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(BINARY.resolve()), "--root", str(root), *arguments], capture_output=True, text=True)


def ledger(root: Path) -> list:
    path = root / "data" / "research" / "ledger.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def change(root: Path, old: str, new: str, commit: bool = True) -> None:
    """Edit the protocol of an invented project."""
    file = root / "config" / "research" / "protocol.toml"
    assert old in file.read_text()
    file.write_text(file.read_text().replace(old, new))
    if commit:
        synthetic.commit(root)


def results(root: Path, name: str) -> list:
    return json.loads((root / "data" / "research" / "results" / f"{name}.json").read_text())


@pytest.fixture(scope="module")
def project(tmp_path_factory) -> Path:
    root = synthetic.create(tmp_path_factory.mktemp("project"))
    for command in ("papers", "strategies"):
        run = quant(root, command, "--final")
        assert run.returncode == 0, run.stderr
        synthetic.commit(root)
    return root


def test_every_final_run_is_recorded(project):
    entries = ledger(project)
    assert [e["command"] for e in entries] == ["papers --final", "strategies --final"]
    assert [(e["tests"], e["earlier_tests"]) for e in entries] == [(14, 0), (9, 0)]
    assert all(len(e["fingerprint"]) == 64 and set(e["state"]) == STATE for e in entries)
    assert set(entries[0]["summary"]) == {r["id"] for r in results(project, "papers")}
    recorded = {name: entry["verdict"] for name, entry in entries[1]["summary"].items()}
    assert recorded == {r["id"]: r["verdict"] for r in results(project, "strategies")}


def test_both_outcomes_occur(project):
    """Otherwise agreement between the implementations would prove little."""
    papers = [r["verdict"] for r in results(project, "papers")]
    for key in ("effect_persists", "survives_costs"):
        assert {v[key] for v in papers} == {True, False}, key
    assert any(v["effect_persists"] and not v["survives_costs"] for v in papers)
    assert {r["verdict"]["approved"] for r in results(project, "strategies")} == {True, False}


def test_a_final_run_needs_the_previous_record_committed(tmp_path):
    root = synthetic.create(tmp_path / "project")
    assert quant(root, "papers", "--final").returncode == 0
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "ledger.jsonl" in refused.stderr
    synthetic.commit(root)
    # The same result again is recorded but spends no tests.
    assert quant(root, "papers", "--final").returncode == 0
    assert [e["earlier_tests"] for e in ledger(root)] == [0, 0]

    change(root, "cost_pct_month = 0.65", "cost_pct_month = 0.05", commit=False)
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "protocol.toml" in refused.stderr
    synthetic.commit(root)
    before = {r["id"]: r["verdict"]["tradable_p"] for r in results(root, "papers")}
    assert quant(root, "papers", "--final").returncode == 0
    assert [e["earlier_tests"] for e in ledger(root)] == [0, 0, 14]
    after = {r["id"]: r["verdict"]["tradable_p"] for r in results(root, "papers")}
    # Trying again makes the unchanged papers harder to believe.
    assert after["value"] > before["value"] > 0

    source = root / "rust" / "backtest" / "src" / "lib.rs"
    source.write_text(source.read_text() + "// changed\n")
    synthetic.commit(root)
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "built from other sources" in refused.stderr
    assert len(ledger(root)) == 3


def test_failures_cannot_be_dropped_and_the_rule_cannot_be_loosened_for_free(tmp_path):
    root = synthetic.create(tmp_path / "project")
    assert quant(root, "strategies", "--final").returncode == 0
    first = {r["id"]: r["verdict"] for r in results(root, "strategies")}
    synthetic.commit(root)

    # Keep only the best strategy, as if the other eight had never been tried.
    file = root / "config" / "research" / "protocol.toml"
    original = file.read_text()
    head, *blocks = original.split("[[strategy]]")
    last, tail = blocks[-1].split("[[benchmark]]", 1)
    kept = [b for b in blocks[:-1] + [last] if 'id = "sector_momentum"' in b]
    file.write_text("[[strategy]]".join([head, *kept]) + "[[benchmark]]" + tail)
    synthetic.commit(root)
    assert quant(root, "strategies", "--final").returncode == 0
    alone = results(root, "strategies")
    assert [r["id"] for r in alone] == ["sector_momentum"]
    assert alone[0]["verdict"]["deflated_sharpe"] <= first["sector_momentum"]["deflated_sharpe"]
    assert alone[0]["verdict"]["power"] < first["sector_momentum"]["power"]
    synthetic.commit(root)

    file.write_text(original)
    change(root, "deflated_sharpe_minimum = 0.95", "deflated_sharpe_minimum = 0.80")
    assert quant(root, "strategies", "--final").returncode == 0
    assert [e["earlier_tests"] for e in ledger(root)] == [0, 9, 10]


def test_a_missing_ledger_is_not_a_fresh_start(tmp_path):
    root = synthetic.create(tmp_path / "project")
    (root / "data" / "research" / "ledger.jsonl").unlink()
    synthetic.commit(root)
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "ledger.jsonl is missing" in refused.stderr


def test_nearby_parameters_only_after_the_registered_ones_are_on_record(tmp_path):
    root = synthetic.create(tmp_path / "project")
    (root / "data" / "research" / "results").mkdir()
    (root / "data" / "research" / "results" / "strategies.json").write_text("[]")
    refused = quant(root, "robustness")
    assert refused.returncode != 0 and refused.stdout == "" and "strategies --final" in refused.stderr
    assert quant(root, "strategies", "--final").returncode == 0
    synthetic.commit(root)
    assert quant(root, "robustness").returncode == 0
    assert [e["command"] for e in ledger(root)] == ["strategies --final", "robustness"]
    synthetic.commit(root)
    change(root, "lookback_months = 12", "lookback_months = 6")
    refused = quant(root, "robustness")
    assert refused.returncode != 0 and refused.stdout == ""


def test_changed_data_are_refused(tmp_path):
    root = synthetic.create(tmp_path / "project")
    panel = root / "data" / "research" / "panels" / "monthly.csv"
    panel.write_text(panel.read_text().replace("1950-01-31", "1950-01-30"))
    refused = quant(root, "papers")
    assert refused.returncode != 0 and "manifest" in refused.stderr


def names(value) -> set:
    if isinstance(value, dict):
        return set(value) | set().union(*(names(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(names(v) for v in value[:3])) if value else set()
    return set()


def test_nothing_later_is_shown_without_the_final_flag(project, tmp_path):
    shown = quant(project, "papers").stdout
    assert "After each paper's sample" not in shown and "Holm" not in shown
    for result in results(project, "papers_in_sample"):
        assert result["after_sample"] is None and result["verdict"] is None
    assert "Holm" not in quant(project, "strategies").stdout
    first = {s["id"]: s["out_of_sample_from"] for s in synthetic.protocol()["strategy"]}
    for result in results(project, "strategies_in_sample"):
        assert result["to"] < first[result["id"]] and result["verdict"] is None
    assert len(ledger(project)) == 2

    file = tmp_path / "series.json"
    assert quant(project, "series", str(file)).returncode == 0
    estimates = {"estimate", "t", "std_error", "p_one_sided", "sharpe", "holm_p", "verdict", "approved"}
    assert not names(json.loads(file.read_text())) & estimates
