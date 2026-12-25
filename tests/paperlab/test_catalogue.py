from types import SimpleNamespace

import pandas as pd

from paperlab import catalogue

ROW = {"title": "A|B", "authors": "Ada Example", "year": 1990, "journal": "JT", "doi": "10.0/x", "area": "Tests",
       "claim": "Up | down", "fidelity": "same_data", "study": "", "number_seen_in_article": "yes", "open_copy": "", "code": ""}


def test_the_page_is_written_once(tmp_path):
    folder = tmp_path / "catalogue"
    folder.mkdir()
    assert catalogue.write(folder, []) == []
    pd.DataFrame([ROW]).to_csv(folder / "papers.csv", index=False)
    (folder / "README.md").write_text(f"Head\n{catalogue.START}\n{catalogue.END}\nTail\n")
    assert catalogue.write(folder, []) == ["catalogue/README.md"] and catalogue.write(folder, []) == []
    text = (folder / "README.md").read_text()
    assert text.startswith("Head") and text.endswith("Tail\n") and "Ada Example (1990)" in text


def test_the_page_links_studies_and_counts_only_finished_ones():
    papers = pd.DataFrame([{**ROW, "code": "https://x.org/c"}, {**ROW, "year": 1980, "study": "done", "number_seen_in_article": "no"},
                           {**ROW, "study": "half"}])
    studies = [SimpleNamespace(slug="done", sealed=False), SimpleNamespace(slug="half", sealed=True)]
    text = catalogue.page(papers, studies)
    assert "**3 papers**, 1 studied." in text and "Up / down" in text
    assert text.index("(1980)") < text.index("(1990)")
    assert "[done](../papers/done/README.md) |" in text and "[half](../papers/half/README.md) (design)" in text
    assert "| [code](https://x.org/c) |  |" in text and text.count("†") == 1
