"""The finder of legal copies, on made-up answers of the services."""

import pytest

from paperlab import articles

CROSSREF = {"message": {"author": [{"family": "Doe"}, {"name": "A Group"}], "title": ["A Title"], "container-title": ["JT"],
                        "volume": "1", "issue": "2", "page": "3-4", "published-print": {"date-parts": [[1993, 3]]}}}


def place(url, name, version, is_open=True):
    return {"is_oa": is_open, "pdf_url": url, "source": {"display_name": name}, "version": version, "license": None}


@pytest.fixture
def answers(monkeypatch):
    known = {"locations": []}
    monkeypatch.setattr(articles, "_json", lambda url: CROSSREF if "crossref" in url else known)
    return known["locations"]


def test_published_versions_come_first_and_ssrn_is_left_out(answers):
    answers += [place("https://nber.org/w1.pdf", "NBER", "submittedVersion"),
                place("https://papers.ssrn.com/1", "SSRN Electronic Journal", "submittedVersion"),
                place("https://journal.org/a.pdf", "JT", "publishedVersion")]
    assert [c.host for c in articles.copies("10.9/x")] == ["JT", "NBER"]
    text = articles.describe("10.9/x")
    assert "Doe, A Group (1993-03). A Title. JT 1 2 3-4" in text and "ssrn" not in text.lower()


def test_a_paper_that_is_only_at_ssrn_is_left_to_a_person(answers):
    answers.append(place("https://papers.ssrn.com/1", "SSRN Electronic Journal", "submittedVersion", is_open=False))
    assert articles.only_at_ssrn("10.9/x") and "open it in a browser" in articles.describe("10.9/x")


def test_nothing_known(answers):
    assert "no open copy known" in articles.describe("10.9/x")
    assert "Scholar Gateway" in articles.describe("10.1111/jofi.1")
