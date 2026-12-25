"""
Builds the report on all studies: python docs/report/build.py

The chapters come from the reports of the studies, the numbers from their results, the statements of the proofs from their designs and Lean files.
Only the texts in docs/report/text are written for this document. Needs markdown-it-py, pypdf, matplotlib and node with Playwright.
"""

import html
import json
import os
import re
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Set

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "src")]

from markdown_it import MarkdownIt  # noqa: E402
from pypdf import PdfReader  # noqa: E402

import charts  # noqa: E402
from data import AREAS, ROOT, Study, studies  # noqa: E402
from paperlab.report import number, percent, with_t  # noqa: E402

BUILD, OUTPUT = ROOT / "data" / "report", HERE / "AlphaOnTrial.pdf"
SITE = "https://github.com/SamoraDC/AlphaOnTrial/blob/main/"
MARKDOWN = MarkdownIt("commonmark", {"html": True}).enable("table")
GOOD, BAD = {"reproduced", "holds", "present", "still positive", "yes"}, {"not reproduced", "absent", "reversed", "mostly gone", "no"}
PLAIN = {"not a strategy", "not testable", "nothing to follow", "too few data"}
STUDIES = studies()
SLUGS = {s.slug for s in STUDIES}


# -------------------------------------------------------------------- text


def address(folder: Path, href: str) -> str:
    """Links between studies stay inside the document, links to files go to the repository."""
    if re.match(r"[a-z]+:|#", href):
        return href
    path, _, anchor = href.partition("#")
    file = Path(os.path.normpath(folder / path)).relative_to(ROOT)
    parts = file.parts
    if parts and parts[0] == "papers" and len(parts) <= 3 and len(parts) > 1 and parts[1] in SLUGS and parts[-1] in (parts[1], "README.md"):
        return f"#{parts[1]}"
    return SITE + file.as_posix() + (f"#{anchor}" if anchor else "")


def render(text: str, folder: Path = ROOT, deeper: int = 0) -> str:
    """Markdown as HTML; ``deeper`` moves headings down."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    if deeper:
        text = re.sub(r"^(#{1,4}) ", lambda m: "#" * (len(m[1]) + deeper) + " ", text, flags=re.M)
    out = MARKDOWN.render(text)
    out = re.sub(r"<table>.*?</table>", lambda m: m[0].replace("<table>", '<table class="short">', 1) if m[0].count("<tr>") <= 15 else m[0], out, flags=re.S)
    return re.sub(r'(<a href=")([^"]*)"', lambda m: m[1] + html.escape(address(folder, html.unescape(m[2])), quote=True) + '"', out)


def chip(word: str) -> str:
    kind = "good" if word in GOOD else "bad" if word in BAD else "plain" if word in PLAIN else "mixed"
    sign = {"good": "✓ ", "bad": "✕ ", "mixed": "~ ", "plain": ""}[kind]
    return f'<span class="chip {kind}">{sign}{html.escape(word)}</span>'


def code(source: str) -> str:
    """A piece of Lean with a little colour."""
    out = html.escape(source, quote=False)
    out = re.sub(r"(/--.*?-/|--[^\n]*)", r'<span class="c">\1</span>', out, flags=re.S)
    out = re.sub(r"\b(theorem|structure|def|noncomputable|fun|if|then|else)\b", r'<span class="k">\1</span>', out)
    return re.sub(r'(<span class="k">(?:theorem|def|structure)</span>) (\S+)', r'\1 <span class="n">\2</span>', out)


def theorem(file: Path, name: str, whole: bool = False) -> str:
    """A theorem as it stands in its file: the statement, or with ``whole`` the proof too."""
    text = file.read_text(encoding="utf-8")
    start = re.search(rf"^(?:theorem|lemma) {re.escape(name)}(?![\w'])", text, re.M).start()
    rest = text[start:]
    if whole:
        return code(re.split(r"\n\n", rest, maxsplit=1)[0].rstrip())
    return code(rest[:end_of_statement(rest)].rstrip())


def end_of_statement(text: str) -> int:
    """Place of the ':=' that begins the proof: outside all brackets and not part of a 'let'."""
    depth = 0
    for k, sign in enumerate(text):
        depth += (sign in "([{⟨") - (sign in ")]}⟩")
        if depth == 0 and text.startswith(":=", k) and not re.search(r"\blet\b[^;\n]*$", text[:k]):
            return k
    raise ValueError(f"no proof after {text[:60]!r}")


def lean(place: str, whole: bool = False) -> str:
    """For the texts: 'papers/x/Y.lean#name'."""
    file, name = place.split("#")
    return f"<pre>{theorem(ROOT / file, name, whole)}</pre>"


def lesson(title: str) -> str:
    """One lesson of library/README.md, which a test compares with the reports."""
    text = (ROOT / "library" / "README.md").read_text(encoding="utf-8")
    found = re.search(rf"^- \*\*{re.escape(title)}.*?(?=\n- \*\*|\n\n)", text, re.S | re.M)
    if not found:
        raise ValueError(f"no lesson {title!r}")
    body = "\n".join(line[2:] for line in found[0].splitlines())
    return f'<div class="lesson">{render(body, ROOT / "library")}</div>'


def in_short() -> str:
    """The first block of the lessons."""
    text = (ROOT / "library" / "README.md").read_text(encoding="utf-8")
    block = re.search(r"^> \*\*In short\.\*\* (.*?)\n\n", text, re.S | re.M)[1]
    said = re.sub(r"\s*\n> ?", " ", block)
    return "<ul>" + "".join(f"<li>{render(part.strip())[3:-5]}</li>" for part in re.split(r"(?=\*What )", said) if part.strip()) + "</ul>"


def value(place: str) -> str:
    """
    A result for the text, without its sign:

        study effect window field           momentum winners_minus_losers after_sample net.estimate
        study|table|column=value|column     execution-timing|delay|Delay, s=0.1|After regular fees
        final question                      final main
    """
    if "|" in place:
        slug, table, row, column = place.split("|")
        rows = study(slug).table(table)
        key, wanted = row.split("=")
        return number(abs(rows[rows[key].astype(str) == wanted][column].iloc[0]))
    if place.startswith("final "):
        answers = json.loads((ROOT / "library" / "reserve" / "execution-timing.json").read_text(encoding="utf-8"))["answers"]
        return number(abs(next(a["estimate"] for a in answers if a["question"] == place[6:])))
    slug, effect, window, field = place.split()
    found = study(slug).window(window, effect)
    for key in field.split("."):
        found = found[key]
    return number(abs(found))


def study(slug: str) -> Study:
    return next(s for s in STUDIES if s.slug == slug)


def figure(name: str, title: str, caption: str) -> str:
    return f'<figure><h4>{html.escape(title)}</h4><img src="{name}.svg" alt="{html.escape(title)}"><figcaption>{render(caption, HERE)}</figcaption></figure>'


# ------------------------------------------------------------------- numbers


@lru_cache
def counts() -> Dict[str, str]:
    """Numbers for the text, counted from the results."""
    words = {kind: Counter(s.verdict.get(key) for s in STUDIES) for kind, key in (("repeated", "reproduction"), ("later", "after_sample"), ("costs", "tradable"))}
    files = [*ROOT.glob("papers/*/*.lean"), *ROOT.glob("lean/*.lean")]
    source = [f.read_text(encoding="utf-8") for f in files]
    proofs = [re.sub(r"/-.*?-/|--[^\n]*", "", text, flags=re.S) for text in source]  # without the comments
    out = {"studies": len(STUDIES), "journals": len({s.paper["journal"] for s in STUDIES}), "listed": sum(len(p["theorems"]) for s in STUDIES for p in s.proofs),
           "theorems": sum(len(re.findall(r"^\s*(?:@\[[^\]]*\]\s*)?(?:private |protected )?(?:theorem|lemma) ", t, re.M)) for t in proofs), "lines": f"{sum(t.count(chr(10)) for t in source) // 1000 * 1000:,}",
           "tested": len(STUDIES) - words["repeated"]["not testable"], "strategies": sum(n for w, n in words["costs"].items() if w != "not a strategy")}
    openings = [json.loads((s.folder / "results" / "openings.json").read_text(encoding="utf-8")) for s in STUDIES]
    out["opened_once"] = sum(len(o) == 1 and not o[0].get("inherited") for o in openings)
    out["files"] = f"{len({source['url'] for s in STUDIES for source in s.results['sources']}):,}"
    out["made"] = made()
    out["later_clear"] = sum(words["later"][w] for w in ("holds", "present", "still positive", "decayed"))
    for kind, found in words.items():
        out.update({f"{kind}:{word}": n for word, n in found.items()})
    return {key: str(value) for key, value in out.items()}


def made() -> str:
    """Date and commit of the studies that the report shows."""
    said = subprocess.run(["git", "log", "-1", "--format=%cd, from commit %h", "--date=format:%d %B %Y"], cwd=ROOT, capture_output=True, text=True)
    return said.stdout.strip().lstrip("0") or "December 2026"


def scoreboard() -> str:
    head = ["Study and paper", "Unit", "Published", "Ours, same years", "Later data (t)", "Left", "After costs (t)", "Later data", "After costs"]
    widths = [25, 13, 7.5, 7.5, 10, 6, 11, 11, 9]
    rows = []
    for area, (title, _) in enumerate(AREAS):
        rows.append(f'<tr class="area"><td colspan="{len(head)}">{title}</td></tr>')
        for s in (s for s in STUDIES if s.area == area):
            design, inside = s.effects[s.main], s.window("in_sample")
            cells = [f'<a href="#{s.slug}">{html.escape(s.name)}</a><br><span>{html.escape(s.authors)}, {html.escape(s.paper.get("journal_short", s.paper["journal"]))}</span>',
                     html.escape(design["unit"].split(",")[0]), number(design.get("published")), number(inside.get("estimate")) if inside else "other data",
                     with_t(s.window()), percent(s.decay.get("kept")), with_t(s.window(effect=s.traded).get("net")) or "–", chip(s.verdict["after_sample"]), chip(s.verdict["tradable"])]
            rows.append("<tr>" + "".join(f"<td>{cell or '–'}</td>".replace("\\*", "*") for cell in cells) + "</tr>")
    columns = "".join(f'<col style="width:{w}%">' for w in widths)
    return f'<table class="board"><colgroup>{columns}</colgroup><thead><tr>{"".join(f"<th>{h}</th>" for h in head)}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def answers() -> str:
    """The question of every report, what was found, and why."""
    rows = []
    for area, (title, _) in enumerate(AREAS):
        rows.append(f'<tr class="area"><td colspan="3">{title}</td></tr>')
        for s in (s for s in STUDIES if s.area == area):
            rows.append(f'<tr><td><a href="#{s.slug}">{STUDIES.index(s) + 1}. {html.escape(heading(s))}</a></td>'
                        + "".join(f'<td>{render(s.design["summary"][key])[3:-5]}</td>' for key in ("note", "why")) + "</tr>")
    return f'<table class="board"><thead><tr><th style="width:40mm">Question</th><th>What we found</th><th style="width:62mm">Why</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'


def payers() -> str:
    rows = "".join(f'<tr><td><a href="#{s.slug}">{html.escape(s.name)}</a></td><td>{render(s.design["summary"]["who_pays"])[3:-5]}</td></tr>' for s in STUDIES if s.design.get("summary", {}).get("who_pays"))
    return f'<table><thead><tr><th style="width:42mm">Study</th><th>Who pays for the gain, or for the attempt</th></tr></thead><tbody>{rows}</tbody></table>'


def datasets() -> str:
    """What each study read."""
    words = {"same": "the same", "similar": "similar", "transfer": "another market"}
    rows = "".join(f'<tr><td><a href="#{s.slug}">{html.escape(s.name)}</a></td><td>{html.escape("; ".join(s.design["data"]["sources"]))}</td>'
                   f'<td>{words[s.design["data"]["fidelity"]]}</td></tr>' for s in STUDIES)
    return f'<table class="board"><thead><tr><th style="width:42mm">Study</th><th>Data</th><th style="width:24mm">Next to the paper’s</th></tr></thead><tbody>{rows}</tbody></table>'


# ------------------------------------------------------------------ chapters


def heading(s: Study) -> str:
    return re.match(r"# (.*)", (s.folder / "README.md").read_text(encoding="utf-8"))[1]


def proof_box(s: Study) -> str:
    """What is proved, in words and as Lean checks it."""
    out = []
    for part, title in zip(s.proofs, ("The argument of the paper", "What decided the outcome")):
        file = s.folder / f"{part['module']}.lean"
        out.append(f'<h5>{title} (<a href="{SITE}papers/{s.slug}/{file.name}">{file.name}</a>)</h5>')
        for name, said in zip(part["theorems"], part["says"]):
            out.append(f'<div class="fact"><p>{html.escape(said)}</p><pre>{theorem(file, name.split(".")[-1])}</pre></div>')
    return ('<div class="box"><h4>Proved in Lean 4</h4>' + "".join(out) + '<p class="small">Lean accepted every proof without gaps. A proof shows what follows from its '
            "assumptions, not that the market fulfils them. Names that a statement uses are defined in its file.</p></div>")


def chapter(s: Study, count: int, tight: bool = False) -> str:
    text = (s.folder / "README.md").read_text(encoding="utf-8")
    title = re.match(r"# (.*)", text)[1]
    start, end = text.index("<!-- results:"), text.index("<!-- /results -->")
    before, block, after = text[len(title) + 3:start], text[start:end], text[end:]
    source, _, summary = before.partition("> **Summary.**")
    summary, _, extra = summary.partition("\n\n")
    block = re.sub(r"^\| Reproduction \|.*?\n\n", "", re.sub(r"<!--.*?-->\n?", "", block, flags=re.S), flags=re.S)
    picture = re.search(r"!\[(.*?)\]\(results/effect\.svg\)", block)
    numbers, notes = (block[:picture.start()], block[picture.end():]) if picture else (block, "")
    table, _, facts = numbers.partition('\\* the 95% interval')
    drawing = (s.folder / "results" / "effect.svg").read_text(encoding="utf-8").replace("'DejaVu Sans'", "Inter, 'DejaVu Sans'")
    (BUILD / f"{s.slug}.svg").write_text(drawing, encoding="utf-8")
    body, limits = (after.split("## Deviations and limits", 1) + [""])[:2]
    verdict = s.verdict
    return "".join([
        f'<section class="study{" tight" * tight}" id="{s.slug}"><p class="kicker">Study {count} · {html.escape(AREAS[s.area][0])}</p><h2 class="title">{html.escape(title)}</h2>',
        f'<div class="chips"><span>Repeated: {chip(verdict["reproduction"])}</span><span>Later data: {chip(verdict["after_sample"])}</span><span>After costs: {chip(verdict["tradable"])}</span></div>',
        f'<div class="source">{render(source, s.folder)}</div>',
        '<div class="summary">' + render(re.sub(r"^> ?", "", summary.strip(), flags=re.M), s.folder) + "</div>", render(extra, s.folder),
        render(table, s.folder), f'<p class="small">* the 95% interval {render(facts.split(chr(10))[0].strip())[3:-5]}</p>',
        f'<figure><img src="{s.slug}.svg" alt="{html.escape(picture[1])}"></figure>' if picture else "",
        f'<div class="small">{render(chr(10).join(facts.split(chr(10))[1:]) + chr(10) + notes, s.folder)}</div>',
        render(body, s.folder, deeper=1), proof_box(s),
        f'<h3>Deviations and limits</h3><div class="small">{render(limits, s.folder)}</div>' if limits.strip() else "", "</section>"])


# ------------------------------------------------------------------ document


def fill(text: str) -> str:
    known = counts()
    return re.sub(r"\{\{n:(.*?)\}\}", lambda m: known[m[1]], text)


def part(file: Path) -> str:
    """A text of docs/report/text with its charts, numbers and pieces of Lean."""
    text = fill(file.read_text(encoding="utf-8"))
    kept: List[str] = []

    def hold(block: str) -> str:
        kept.append(block)
        return f"\n\nKEPT{len(kept) - 1}KEPT\n\n"

    text = re.sub(r"\{\{v:(.*?)\}\}", lambda m: value(m[1]), text)
    tools = {"chart": lambda a: figure(*a.split("|")), "lean": lean, "proof": lambda a: lean(a, whole=True), "lesson": lesson, "inshort": lambda _: in_short(),
             "scoreboard": lambda _: scoreboard(), "payers": lambda _: payers(), "answers": lambda _: answers(), "datasets": lambda _: datasets()}
    text = re.sub(r"\{\{(chart|lean|proof|lesson|inshort|scoreboard|payers|answers|datasets)(?::(.*?))?\}\}", lambda m: hold(tools[m[1]](m[2])), text, flags=re.S)
    out = render(text, HERE)
    out = re.sub(r"<p>KEPT(\d+)KEPT</p>", lambda m: kept[int(m[1])], out)
    return f'<section class="part" id="{file.stem}">{out}</section>'


def plain(title: str) -> str:
    """Letters only: Chromium loses spaces at line ends in its bookmarks."""
    return re.sub(r"[^\w]", "", title)


def title_of(file: Path) -> str:
    return fill(re.match(r"# (.*)", file.read_text(encoding="utf-8"))[1])


def contents(pages: Dict[str, int]) -> str:
    lines = []
    for file in sorted((HERE / "text").glob("[1-9]*.md")):
        lines.append(f'<a class="p" href="#{file.stem}"><span>{html.escape(title_of(file))}</span><i></i><span>{pages.get(plain(title_of(file)), "")}</span></a>')
        if file.stem.startswith("6"):
            for k, s in enumerate(STUDIES, 1):
                lines.append(f'<a class="s" href="#{s.slug}"><span>{k}. {html.escape(s.name)}</span><i></i><span>{pages.get(plain(heading(s)), "")}</span></a>')
    return f'<section class="front toc"><h1>Contents</h1>{"".join(lines)}</section>'


def running_heads() -> str:
    """The name of the chapter at the top of each page."""
    names = {s.slug: s.name for s in STUDIES}
    names.update({file.stem: title_of(file) for file in (HERE / "text").glob("[1-9]*.md")})
    return "".join(f'@page p-{key} {{ @top-right {{ content: "{name}"; }} }} [id="{key}"] {{ page: p-{key}; }}\n' for key, name in names.items())


def document(pages: Dict[str, int], tight: Set[str] = frozenset()) -> str:
    """The whole report as HTML: ``pages`` for the contents, ``tight`` for chapters that are set closer."""
    out = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>AlphaOnTrial</title><style>{(HERE / "style.css").read_text(encoding="utf-8")}{running_heads()}</style></head><body>']
    for file in sorted((HERE / "text").glob("*.md")):
        if file.stem.startswith("0"):
            out += [fill(file.read_text(encoding="utf-8")), contents(pages)]
            continue
        out.append(part(file))
        if file.stem.startswith("6"):
            out += [chapter(s, k, s.slug in tight) for k, s in enumerate(STUDIES, 1)]
    return "".join(out) + "</body></html>"


def outline(reader: PdfReader) -> Dict[str, int]:
    """Page of every heading, from the bookmarks that Chromium writes."""
    found: Dict[str, int] = {}

    def walk(items) -> None:
        for item in items:
            if isinstance(item, list):
                walk(item)
            else:
                title, page = plain(item.title), reader.get_destination_page_number(item) + 1
                half = title[:len(title) // 2]  # the first heading of a page comes twice
                found.setdefault(half if title == half * 2 else title, page)

    walk(reader.outline)
    return found


def nearly_empty_ends(reader: PdfReader, pages: Dict[str, int]) -> Set[str]:
    """Studies whose last page holds only a few lines."""
    starts = [pages[plain(heading(s))] for s in STUDIES] + [pages[plain(title_of(HERE / "text" / "7-repeat.md"))]]
    out = set()
    for s, first, after in zip(STUDIES, starts, starts[1:]):
        lines = [line for line in reader.pages[after - 2].extract_text().splitlines() if line.strip()]
        if after - 1 > first and len(lines) <= 14:  # three of them are the head and the foot of the page
            out.add(s.slug)
    return out


def smaller(file: Path) -> None:
    """Chromium writes large files; pikepdf, if it is installed, halves them without a visible change."""
    try:
        import pikepdf
    except ImportError:
        return
    with pikepdf.open(file, allow_overwriting_input=True) as pdf:
        pdf.docinfo["/Subject"] = f"What is left of {len(STUDIES)} published results of quantitative finance"
        pdf.docinfo["/Author"] = "github.com/SamoraDC/AlphaOnTrial"
        pdf.save(file, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)


def main() -> None:
    charts.make(STUDIES, BUILD)
    charts.for_the_front_page(STUDIES, HERE)
    pages: Dict[str, int] = {}
    tight: Set[str] = set()
    for turn in range(3):  # first the length of the chapters, then the page numbers, then both
        (BUILD / "report.html").write_text(document(pages, tight), encoding="utf-8")
        subprocess.run(["node", str(HERE / "print.js"), str(BUILD / "report.html"), str(OUTPUT)], check=True)
        reader = PdfReader(OUTPUT)
        pages = outline(reader)
        tight = tight or nearly_empty_ends(reader, pages)
    smaller(OUTPUT)
    print(f"{OUTPUT.relative_to(ROOT)}: {len(reader.pages)} pages, {OUTPUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
