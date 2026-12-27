"""What a stranger types first must be answered with a sentence and not with a traceback."""

import sys

import pytest

from paperlab import __main__ as command
from paperlab.study import PAPERS, Study


def call(monkeypatch, *words):
    monkeypatch.setattr(sys, "argv", ["paperlab", *words])
    return command.main()


def test_the_list_begins_with_the_study_of_the_front_page(monkeypatch, capsys):
    assert call(monkeypatch, "list") == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == len(list(PAPERS.glob("*/study.toml"))) and lines[0].split()[0] == "momentum"
    needed = {line.split()[0]: line.split()[-1] for line in lines if line.split()[-1] in ("R", "Octave", "Rust")}
    assert needed["har-volatility"] == needed["equity-premium-prediction"] == "R" and needed["naive-diversification"] == "Octave"
    assert needed["execution-timing"] == "Rust" and "crypto-pairs-frequency" not in needed


@pytest.mark.parametrize("words, answer", [
    (("run", "momentun"), "Did you mean momentum?"), (("prove", "zzz"), "python -m paperlab list"), (("run",), "Which study?")])
def test_a_wrong_or_missing_name(monkeypatch, words, answer):
    with pytest.raises(SystemExit) as stopped:
        call(monkeypatch, *words)
    assert answer in str(stopped.value)


def test_a_missing_tool_is_named_and_other_errors_are_not_hidden(monkeypatch):
    def stop(name):
        def run(self):
            raise FileNotFoundError(2, "No such file or directory", name)
        return run

    monkeypatch.setattr(Study, "run", stop("Rscript"))
    with pytest.raises(SystemExit) as stopped:
        call(monkeypatch, "run", "har-volatility")
    assert "har-volatility also needs R (https://www.r-project.org)" in str(stopped.value)
    monkeypatch.setattr(Study, "run", stop("prices.csv"))
    with pytest.raises(FileNotFoundError):
        call(monkeypatch, "run", "har-volatility")
