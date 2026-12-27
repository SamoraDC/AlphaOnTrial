"""
python -m paperlab list               all studies, the quickest first: the paper, the size of its data, other tools it needs
python -m paperlab run STUDY...       estimate what the study may see now
python -m paperlab finalize STUDY...  open the later data; the design must be on the remote branch
python -m paperlab report [STUDY...]   rewrite the generated tables of these studies, or of all, the scoreboard and the library;
                                      --check changes nothing and fails if a table or a result is old
python -m paperlab numbers [STUDY...]  where every number in the prose comes from, for a person to check
python -m paperlab article DOI...      the reference and where the article can be read legally
python -m paperlab prove STUDY...      check the Lean proof of these studies alone
python -m paperlab proofs [--write]   build the Lean proofs and list their axioms; --write updates lakefile.toml
"""

import argparse
import difflib
import json
import sys
from typing import Any, Dict, List

from paperlab import articles, numbers, proofs, report
from paperlab.study import PAPERS, ROOT, Study, engine_files

TOOLS = {"Rscript": "R (https://www.r-project.org)", "octave-cli": "Octave (https://octave.org)", "rustc": "Rust (https://rustup.rs)"}


def show(study: Study, results: Dict[str, Any]) -> None:
    print(f"{study.slug}: {'sealed' if results['sealed'] else 'open'}, verdict {results['verdict']}")
    for line in (study.opening or {}).get("moved", []):
        print(f"  MOVED WHEN OPENED: {line}")
    for name, effect in results["effects"].items():
        published = study.effects[name].get("published")
        print(f"  {name} [{study.effects[name]['unit']}] published {report.number(published)}")
        for window, test in effect["windows"].items():
            net = f"   after costs {report.with_t(test['net'])}" if test["net"] else ""
            line = f"    {window:18} {test['from']} to {test['to']}  {report.with_t(test):>17}  n={test['n']}{net}"
            print(line.replace("\\*", "*"))


def named(names: List[str]) -> List[Study]:
    """The studies with these names; a sentence instead of a traceback when there is none."""
    known = sorted(file.parent.name for file in PAPERS.glob("*/study.toml"))
    for name in names:
        if name not in known:
            near = difflib.get_close_matches(name, known, 1)
            sys.exit(f"There is no study {name}. " + (f"Did you mean {near[0]}?" if near else "python -m paperlab list shows all of them."))
    return [Study(name) for name in names]


def needs(study: Study) -> List[str]:
    """The programs besides Python that a study starts: those that its own code names, and Rust where the shared code reads order books."""
    own = "".join(file.read_text(encoding="utf-8") for file in study.code_files() if file.suffix == ".py")
    books = any(file.name == "books.rs" for file in engine_files(study)) and any("/orderbook/" in source["url"] for source in _data(study))
    return [tool for tool in TOOLS if f'"{tool}"' in own or (books and tool == "rustc")]


def _data(study: Study) -> List[Dict[str, Any]]:
    file = study.path / "results" / "results.json"
    return json.loads(file.read_text(encoding="utf-8"))["sources"] if file.exists() else []


def listing() -> str:
    """One line for each study, the one with the least data first."""
    rows = []
    for study in report.studies():
        tools = ", ".join(TOOLS[tool].split(" (")[0] for tool in needs(study))
        rows.append((sum(source["bytes"] for source in _data(study)), study.slug, report.citation(study.design["paper"]), tools))
    return "\n".join(f"{slug:27} {paper:42} {_size(size):>7}  {tools}".rstrip() for size, slug, paper, tools in sorted(rows))


def _size(size: float) -> str:
    return f"{size / 1e9:.0f} GB" if size > 1e9 else f"{size / 1e6:.0f} MB" if size > 1e6 else "< 1 MB"


def main() -> int:
    parser = argparse.ArgumentParser(prog="paperlab", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["list", "run", "finalize", "report", "numbers", "article", "prove", "proofs"])
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
    if options.command == "list":
        print(listing())
        return 0
    if options.command == "article":
        print("\n".join(articles.describe(doi) for doi in options.studies))
        return 0
    chosen = named(options.studies)
    if options.command == "report":
        save = not options.check
        changed = [name for study in chosen for name in report.write_study(study, save)] if chosen else report.write_all(save)
        old = report.stale(chosen or report.studies())
        print("\n".join(changed + old) if changed or old else "every table is current")
        return int(options.check and bool(changed or old))
    if options.command == "numbers":
        print("\n".join(numbers.listing(study) for study in chosen or report.studies()))
        return 0
    if options.command == "proofs":
        found = report.studies()
        if options.write:
            (ROOT / "lakefile.toml").write_text(proofs.lakefile(found))
        wrong = proofs.problems(found)
        count = len({study.slug for study in proofs.proofs(found).values()})
        print("\n".join(wrong) if wrong else f"{count} studies: every theorem is proved")
        return int(bool(wrong))
    if not chosen:
        sys.exit(f"Which study? For example: python -m paperlab {options.command} momentum")
    if options.command == "prove":
        said = {study.slug: proofs.check_one(study) for study in chosen}
        print("\n".join(f"{name}: {text or 'proved'}" for name, text in said.items()))
        return int(any(said.values()))
    for study in chosen:
        try:
            results = study.finalize() if options.command == "finalize" else study.run()
        except FileNotFoundError as error:
            if error.filename not in TOOLS:
                raise
            sys.exit(f"{study.slug} also needs {TOOLS[error.filename]}, which is not installed here")
        from paperlab import figures  # drawing needs matplotlib, the statistics do not

        main_effect = next(e for e in study.last_effects if e.id == study.main)
        figures.draw(study, main_effect, study.path / "results" / "effect.svg")
        show(study, results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
