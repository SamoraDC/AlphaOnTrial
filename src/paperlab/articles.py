"""
Where an article can be read legally, from its DOI.

Crossref confirms the reference and OpenAlex lists the open copies it knows: author versions in
university archives, NBER, RePEc, arXiv, open journals. SSRN refuses programs, so a paper that
is only there is reported as something for a person to open in a browser.
"""

import time
from typing import Any, Dict, List, NamedTuple, Optional

import requests

from paperlab.sources import AGENT

CROSSREF = "https://api.crossref.org/works/{doi}"
OPENALEX = "https://api.openalex.org/works/doi:{doi}?select=title,locations"
# Journals of Wiley, including those it prints for the Econometric Society; not every DOI below is Wiley's.
WILEY = ("10.1111/", "10.1002/", "10.3982/")


class Copy(NamedTuple):
    url: str
    host: str
    version: str  # publishedVersion, acceptedVersion or submittedVersion (a working paper)
    licence: str


def reference(doi: str) -> Optional[str]:
    """The reference as Crossref has it, None when it does not know the DOI."""
    answer = _json(CROSSREF.format(doi=doi))
    if answer is None:
        return None
    work = answer["message"]
    names = [a.get("family", a.get("name", "")) for a in work.get("author", [])]
    when = work.get("published-print") or work.get("published") or {}
    date = "-".join(f"{part:02d}" for part in when.get("date-parts", [[]])[0])
    place = " ".join(str(work[k]) for k in ("volume", "issue", "page") if work.get(k))
    return f"{', '.join(names)} ({date}). {(work.get('title') or [''])[0]}. {(work.get('container-title') or [''])[0]} {place}".strip()


def copies(doi: str) -> List[Copy]:
    """Open copies outside SSRN, published versions first."""
    order = ["publishedVersion", "acceptedVersion", "submittedVersion"]
    found = [c for c in _locations(doi) if "ssrn" not in (c.url + c.host).lower()]
    return sorted(dict.fromkeys(found), key=lambda c: order.index(c.version) if c.version in order else len(order))


def only_at_ssrn(doi: str) -> bool:
    found = _locations(doi, open_only=False)
    return not copies(doi) and any("ssrn" in (c.url + c.host).lower() for c in found)


def describe(doi: str) -> str:
    """What a person needs to know to read the article."""
    lines = [f"{doi}: {reference(doi) or 'Crossref does not know this DOI'}"]
    known = copies(doi)
    lines += [f"  open copy: {c.url} ({c.host or 'unknown host'}, {c.version or 'version unknown'}, "
              f"{c.licence or 'licence not stated'})" for c in known]
    if doi.lower().startswith(WILEY):
        lines.append("  Wiley: from about 1999 on, passages and tables through the Scholar Gateway connector")
    if not known:
        lines.append("  only at SSRN, which refuses programs: open it in a browser" if only_at_ssrn(doi)
                     else "  no open copy known: try the authors' pages or a library")
    return "\n".join(lines)


def _locations(doi: str, open_only: bool = True) -> List[Copy]:
    answer = _json(OPENALEX.format(doi=doi)) or {}
    out = []
    for place in answer.get("locations") or []:
        if place.get("is_oa") or not open_only:
            out.append(Copy(place.get("pdf_url") or place.get("landing_page_url") or "",
                            (place.get("source") or {}).get("display_name") or "", place.get("version") or "",
                            place.get("license") or ""))
    return out


_answers: Dict[str, Optional[Dict[str, Any]]] = {}


def _json(url: str) -> Optional[Dict[str, Any]]:
    """The answer of an open service, None when it does not know the DOI. Asks again when it is busy."""
    if url not in _answers:
        for attempt in range(5):
            response = requests.get(url, headers={"User-Agent": AGENT}, timeout=60)
            if response.status_code == 404:
                _answers[url] = None
                break
            if response.ok and response.text.strip().startswith("{"):
                _answers[url] = response.json()
                break
            time.sleep(2.0**attempt)
        else:
            raise RuntimeError(f"no answer from {url}")
    return _answers[url]
