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


def quant(root: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(BINARY.resolve()), "--root", str(root), *arguments], capture_output=True, text=True)


def ledger(root: Path) -> list:
    path = root / "data" / "research" / "ledger.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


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
    assert all(e["rounds"] == 1 and len(e["fingerprint"]) == 64 for e in entries)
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
    # The same result again is recorded but is not a new round of trials.
    assert quant(root, "papers", "--final").returncode == 0
    assert [e["rounds"] for e in ledger(root)] == [1, 1]

    protocol = root / "config" / "research" / "protocol.toml"
    protocol.write_text(protocol.read_text().replace("cost_pct_month = 0.65", "cost_pct_month = 0.05"))
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "protocol.toml" in refused.stderr
    synthetic.commit(root)
    before = {r["id"]: r["verdict"]["tradable_p"] for r in results(root, "papers")}
    assert quant(root, "papers", "--final").returncode == 0
    assert [e["rounds"] for e in ledger(root)] == [1, 1, 2]
    after = {r["id"]: r["verdict"]["tradable_p"] for r in results(root, "papers")}
    # Trying again makes the unchanged papers harder to believe.
    assert after["value"] > before["value"] > 0

    source = root / "rust" / "backtest" / "src" / "lib.rs"
    source.write_text(source.read_text() + "// changed\n")
    synthetic.commit(root)
    refused = quant(root, "papers", "--final")
    assert refused.returncode != 0 and "built from other sources" in refused.stderr
    assert len(ledger(root)) == 3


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
