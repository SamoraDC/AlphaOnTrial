"""Everything that the report shows about a study, read from its results and its design. No number is typed by hand."""

import json
import tomllib
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from paperlab.report import surnames, unit

ROOT = Path(__file__).resolve().parents[2]
AREAS = [  # chapters stand in this order; the topics are those of study.toml
    ("Stocks", ["Stock selection", "The effect of publication", "Portfolio choice"]),
    ("Market timing, calendar and volatility", ["Market timing and calendar", "Volatility and risk"]),
    ("Currencies and crypto", ["Bonds, currencies and commodities", "Crypto"]),
    ("Statistical arbitrage and rules in bulk", ["Statistical arbitrage"]),
    ("Order books and high-frequency trading", ["Market microstructure"]),
]


@dataclass
class Study:
    slug: str

    @property
    def folder(self) -> Path:
        return ROOT / "papers" / self.slug

    @cached_property
    def design(self) -> Dict[str, Any]:
        return tomllib.loads((self.folder / "study.toml").read_text(encoding="utf-8"))

    @cached_property
    def results(self) -> Dict[str, Any]:
        return json.loads((self.folder / "results" / "results.json").read_text(encoding="utf-8"))

    @cached_property
    def effects(self) -> Dict[str, Dict[str, Any]]:
        return {effect["id"]: effect for effect in self.design["effect"]}

    @cached_property
    def main(self) -> str:
        return next(id for id, effect in self.effects.items() if effect.get("main"))

    @cached_property
    def traded(self) -> str:
        return next((id for id, effect in self.effects.items() if effect.get("tradable")), self.main)

    def window(self, name: str = "after_sample", effect: Optional[str] = None) -> Dict[str, Any]:
        return self.results["effects"][effect or self.main]["windows"].get(name) or {}

    @property
    def decay(self) -> Dict[str, Any]:
        return self.results["effects"][self.main].get("decay") or {}

    @property
    def verdict(self) -> Dict[str, str]:
        return self.results["verdict"]

    @property
    def paper(self) -> Dict[str, Any]:
        return self.design["paper"]

    @property
    def name(self) -> str:
        return self.paper.get("short", self.paper["title"]).replace("'", "’")

    @property
    def area(self) -> int:
        return next(k for k, (_, topics) in enumerate(AREAS) if self.paper["topic"] in topics)

    @property
    def authors(self) -> str:
        names = surnames(self.paper["authors"])
        who = names[0] if len(names) == 1 else " and ".join(names) if len(names) == 2 else f"{names[0]} et al."
        return f"{who} ({self.paper['year']})"

    @property
    def proofs(self) -> List[Dict[str, Any]]:
        proof = self.design.get("proof", {})
        return [part for part in (proof, proof.get("outcome", {})) if part.get("theorems")]

    @cached_property
    def blind(self) -> bool:
        """The later data were opened once, and nobody had seen a part of them before the design."""
        openings = json.loads((self.folder / "results" / "openings.json").read_text(encoding="utf-8"))
        return len(openings) == 1 and not openings[0].get("inherited")

    def unit(self, effect: str) -> str:
        """The unit as the front page writes it."""
        return unit(self.slug, self.effects[effect])

    def table(self, name: str) -> pd.DataFrame:
        return pd.read_csv(self.folder / "results" / f"{name}.csv")


def studies() -> List[Study]:
    found = [Study(file.parents[1].name) for file in sorted((ROOT / "papers").glob("*/results/results.json"))]
    return sorted(found, key=lambda s: (s.area, s.paper["topic"], s.paper["year"], s.slug))
