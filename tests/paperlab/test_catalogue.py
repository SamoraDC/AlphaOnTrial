from types import SimpleNamespace

import pandas as pd

from paperlab import catalogue

ROW = {"title": "A|B", "authors": "Ada Example", "year": 1990, "journal": "JT", "doi": "10.0/x", "area": "Tests",
       "claim": "Up | down", "fidelity": "same_data", "study": ""}


def test_the_page_links_studies_and_counts_only_finished_ones():
    papers = pd.DataFrame([ROW, {**ROW, "year": 1980, "study": "done"}, {**ROW, "study": "half"}])
    studies = [SimpleNamespace(slug="done", sealed=False), SimpleNamespace(slug="half", sealed=True)]
    text = catalogue.page(papers, studies)
    assert "**3 papers**, 1 studied." in text and "Up / down" in text
    assert text.index("(1980)") < text.index("(1990)")
    assert "[done](../papers/done/README.md) |" in text and "[half](../papers/half/README.md) (design)" in text and "| open |" in text
