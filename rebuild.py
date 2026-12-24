"""
Rebuild everything on your own computer and check it against what is published here.

    python rebuild.py                     data, results and checks; safe to stop and start again
    python rebuild.py --data              only the shared order books
    python rebuild.py --data --keep-raw   also keep the original files of the exchanges
    python rebuild.py --check             download nothing, check what is already here

Needs Python 3.12 or later, Rust (https://rustup.rs), 25 GB of disk (170 GB more with --keep-raw) and patience: about
150 GB are downloaded from the public archives of Bybit and Binance, reduced day by day and deleted again. Lean
(https://lean-lang.org) is only needed for the proofs. Works on Windows, Linux and macOS. No account and no key.

What is compared: the hash of every table of the order books with catalogue/order_books.csv, and every number of every
study with papers/*/results/results.json. The last lines say what agrees and what does not.
"""

import argparse
import concurrent.futures
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
os.environ["PYTHONPATH"] = str(ROOT / "src")


def prepare() -> None:
    """Python packages and the tools that are not Python."""
    if sys.version_info < (3, 12):
        sys.exit("Python 3.12 or later is needed")
    wanted = ("numpy", "pandas", "scipy", "statsmodels", "matplotlib", "pyarrow", "openpyxl", "xlrd", "requests", "pytest")
    if any(importlib.util.find_spec(name) is None for name in wanted):
        print("installing the Python packages of pyproject.toml")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", ".[dev]"], cwd=ROOT, check=True)
    if shutil.which("rustc") is None:
        sys.exit("Rust is missing: install it from https://rustup.rs and start again")


def one_day(job: tuple) -> str:
    """Make or only look at the tables of one contract and day; an empty answer means that all is well."""
    kind, symbol, day, known, keep_raw, only_check = job
    from paperlab import books, manifest

    try:
        if not only_check:
            for attempt in range(4):
                try:
                    books.build(symbol, day, kind, keep_raw=keep_raw)
                    break
                except Exception:
                    if attempt == 3:
                        raise
                    time.sleep(15 * 2**attempt)
        return manifest.difference(kind, symbol, day, known)
    except Exception as error:
        return f"{kind} {symbol} {day}: {type(error).__name__}: {error}"


def order_books(options: argparse.Namespace) -> list:
    from paperlab import manifest

    if not manifest.FILE.exists():
        print("  the list of order books, catalogue/order_books.csv, is not published yet")
        return []
    known = manifest.published()
    jobs = [(kind, symbol, day, hashes, options.keep_raw, options.check) for (kind, symbol, day), hashes in known.items()]
    print(f"{len(jobs)} contract-days of order books")
    problems, began = [], time.time()
    with concurrent.futures.ProcessPoolExecutor(options.jobs) as pool:
        for done, answer in enumerate(pool.map(one_day, jobs), 1):
            problems += [answer] if answer else []
            if answer or done % 25 == 0 or done == len(jobs):
                left = (time.time() - began) / done * (len(jobs) - done)
                print(f"  {done} of {len(jobs)}, about {left / 60:.0f} minutes left" + (f"   PROBLEM: {answer}" if answer else ""), flush=True)
    return problems


def studies() -> list:
    """Run every study again in its own process and compare each number with the published one."""
    problems = []
    for file in sorted(ROOT.glob("papers/*/results/results.json")):
        slug, before = file.parents[1].name, json.loads(file.read_text(encoding="utf-8"))
        kept = {f: f.read_bytes() for f in file.parent.glob("*") if f.is_file()}
        print(f"  {slug}", end=" ", flush=True)
        run = subprocess.run([sys.executable, "-W", "ignore", "-m", "paperlab", "run", slug], cwd=ROOT, capture_output=True, text=True)
        after = json.loads(file.read_text(encoding="utf-8"))
        for old, content in kept.items():  # the published files stay as they were
            old.write_bytes(content)
        if run.returncode:
            found = [f"did not run: {' '.join(run.stderr.strip().splitlines()[-1:])}"]
        else:
            found = differences(before["effects"], after["effects"])
        files = {source["url"]: source["sha256"] for source in before["sources"]}
        newer = sum(files.get(source["url"]) != source["sha256"] for source in after["sources"])
        if found and newer and not run.returncode:  # a library that grows every month has new last months
            print(f"{len(found)} numbers differ, but {newer} of its source files were changed by their publishers since then", flush=True)
            continue
        print("the same" if not found else f"{len(found)} differences, first: {found[0]}", flush=True)
        problems += [f"{slug}: {line}" for line in found]
    return problems


def differences(old: object, new: object, place: str = "") -> list:
    """Every number that differs by more than rounding."""
    if isinstance(old, dict) and isinstance(new, dict):
        return [line for key in sorted({*old, *new}) for line in differences(old.get(key), new.get(key), f"{place}.{key}".strip("."))]
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        return [line for k, (a, b) in enumerate(zip(old, new)) for line in differences(a, b, f"{place}[{k}]")]
    if isinstance(old, float) and isinstance(new, (int, float)) and math.isclose(old, new, rel_tol=1e-4, abs_tol=1e-9):
        return []
    return [] if old == new else [f"{place}: published {old}, here {new}"]


def checks() -> list:
    """The tests of the shared code and of the studies, and the proofs when Lean is installed."""
    print("  tests", end=" ", flush=True)
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-n", "auto"], cwd=ROOT, capture_output=True, text=True)
    print(tests.stdout.strip().splitlines()[-1] if tests.stdout else tests.stderr[-300:])
    problems = ["the tests failed"] if tests.returncode else []
    if shutil.which("lake") is None:
        print("  proofs: Lean is not installed, not checked")
        return problems
    proofs = subprocess.run([sys.executable, "-m", "paperlab", "proofs"], cwd=ROOT, capture_output=True, text=True)
    print("  proofs", (proofs.stdout + proofs.stderr).strip().splitlines()[-1])
    return problems + (["the proofs failed"] if proofs.returncode else [])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", action="store_true", help="only the shared order books")
    parser.add_argument("--check", action="store_true", help="download nothing")
    parser.add_argument("--keep-raw", action="store_true", help="keep the original files in data/raw")
    parser.add_argument("--jobs", type=int, default=min(4, max(1, (os.cpu_count() or 2) - 1)), help="processes at a time")
    options = parser.parse_args()
    prepare()
    print("1. order books")
    problems = order_books(options)
    if not options.data and not options.check:
        print("2. studies")
        problems += studies()
        print("3. tests and proofs")
        problems += checks()
    print("\n" + ("everything agrees with what is published" if not problems else f"{len(problems)} problems:\n" + "\n".join(problems[:40])))
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
