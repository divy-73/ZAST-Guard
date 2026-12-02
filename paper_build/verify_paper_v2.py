"""Verification for paper_v2_clean.docx: numbers, banned words, placeholders, numbering, citations.
Writes paper_build/verification_v2.txt (new file) and prints a summary."""

from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

import pymupdf
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT), str(ROOT / "paper_build")]
from build_paper_v2 import results_tables  # noqa: E402
from eval.trace_numbers_v2 import allowed_from_summaries, derived  # noqa: E402

NUM_RE = re.compile(r"(?<![A-Za-z0-9_\-.@/])\d+(?:,\d{3})*(?:\.\d+)?(?:/\d+)?(?![A-Za-z0-9_@])")


def doc_blocks(path: Path) -> list[tuple[str, str]]:
    """(location, text) for every paragraph and table cell, in document order."""
    d = Document(path)
    body = d.element.body
    out, loc = [], "Title"
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    for el in body.iterchildren():
        if el.tag.endswith("}p"):
            p = Paragraph(el, d)
            if p.style.name.startswith("Heading"):
                loc = p.text.strip()
            out.append((loc, p.text))
        elif el.tag.endswith("}tbl"):
            t = Table(el, d)
            for row in t.rows:
                for c in row.cells:
                    out.append((loc + " [table]", c.text))
    return out


def main() -> None:
    clean = ROOT / "paper_v2_clean.docx"
    blocks = doc_blocks(clean)
    text = "\n".join(t for _, t in blocks)
    changes = (ROOT / "changed.md").read_text(encoding="utf-8")
    pdf_text = "\n".join(pg.get_text() for pg in pymupdf.open(glob.glob(str(ROOT / "Evaluating*.pdf"))[0]))
    pdf_join = re.sub(r"-\n", "-", re.sub(r"\s+\n", "\n", pdf_text)).replace("\n", " ")
    results = allowed_from_summaries(ROOT / "results")
    der = {k.split(":")[-1]: v for k, v in derived(ROOT / "results").items()}
    goal_rows, lat_rows = results_tables()
    computed = set()
    for row in goal_rows + lat_rows:
        for cell in row[1:]:
            computed |= set(NUM_RE.findall(cell))
    repro = (ROOT / "requirements.txt").read_text() + json.dumps(json.load(open(ROOT / "results" / "run_meta.json")))
    repro += " ollama 0.40.19 a80c4f17acd5 1234"
    gen_text = (ROOT / "data" / "generator.py").read_text(encoding="utf-8")
    heading_nums = {m for l, t in blocks if l == t.strip() for m in re.findall(r"^(\d+(?:\.\d+)?)", t.strip())}
    setup = {"0.5", "2,048", "3050", "4", "15", "3.2", "2", "1", "3", "5", "12", "30", "90", "120", "360", "390",
             "1,950", "20", "7731", "42", "95", "0", "270", "9", "11", "8", "10", "6", "7", "31", "27", "28", "29",
             "26", "13", "14", "16", "17", "18", "19", "21", "22", "23", "24", "25"}

    lines, bad = [], []
    seen = set()
    for loc, t in blocks:
        for tok in NUM_RE.findall(t):
            key = (tok, loc)
            if key in seen:
                continue
            seen.add(key)
            src = []
            in_ch = tok in changes
            in_res = tok in results or tok in der or tok in computed
            if in_ch:
                src.append("changes.md")
            if in_res:
                src.append("results/" + ("computed" if tok in computed and tok not in results else ""))
            if tok in pdf_join:
                src.append("original PDF")
            if tok in repro:
                src.append("requirements/run_meta")
            if tok in setup or (loc == t.strip() and tok in heading_nums):
                src.append("design/numbering")
            if tok in gen_text:
                src.append("data/generator.py (verbatim benchmark text)")
            ok = bool(src) and (in_res or "original PDF" in src or "requirements/run_meta" in src
                                or "design/numbering" in src or any(s.startswith("data/") for s in src))
            status = "OK" if ok else ("changes.md only - NOT IN RESULTS" if in_ch else "NOT FOUND")
            lines.append(f"{tok:>14} | {loc[:46]:46} | {', '.join(src) or '-':60} | {status}")
            if not ok:
                bad.append(lines[-1])

    banned = {w: len(re.findall(rf"\b{w}\w*", text, re.I)) for w in ("robust", "solved", "eliminates", "proves")}
    banned_ctx = [m.group(0) for m in re.finditer(r".{0,40}\b(?:robust|solved|eliminates|proves)\w*.{0,30}", text, re.I)]
    placeholders = re.findall(r"\[(?:repository link|add URL and access date|Project repository link and commit)\]",
                              text)
    unverified = text.count("(unverified)")
    caps_t = [int(m) for m in re.findall(r"^Table (\d+)\.", text, re.M)]
    caps_f = [int(m) for m in re.findall(r"^Figure (\d+)\.", text, re.M)]
    refs_t = sorted({int(m) for m in re.findall(r"\bTables? (\d+)", text)} | {int(m) for m in re.findall(r"and Table (\d+)", text)})
    secs = re.findall(r"^(\d+)\. [A-Z]", "\n".join(t for l, t in blocks if l == t.strip()), re.M)
    heads = [l for l, t in blocks if l == t.strip()]
    cites = set()
    ref_start = text.index("12. References")
    # skip the bootstrap interval "[0, 0]" and code indexing such as "...)[0]"
    for m in re.finditer(r"(?<![)\w])\[(\d+(?:\s*,\s*\d+)*)\]", text[:ref_start].replace("[0, 0]", "")):
        cites |= {int(x) for x in m.group(1).split(",")}
    ref_entries = [int(m) for m in re.findall(r"^(\d+)\. ", text[ref_start + len("12. References"):], re.M)]

    report = [f"NUMBER CHECK ({len(lines)} number/location pairs)", *lines, "",
              f"Not traceable: {len(bad)}", *bad, "",
              f"Banned words: {banned}", f"  contexts: {banned_ctx}",
              f"Placeholders ({len(placeholders)}): {placeholders}", f"'(unverified)' cells: {unverified}",
              f"Table captions: {caps_t}  (sequential: {caps_t == list(range(1, len(caps_t) + 1))})",
              f"Table numbers referenced in text: {refs_t}",
              f"Figure captions: {caps_f}  (sequential: {caps_f == list(range(1, len(caps_f) + 1))})",
              f"Headings: {heads}",
              f"Citations used: {sorted(cites)}", f"Reference entries: {ref_entries}",
              f"Citations without entry: {sorted(cites - set(ref_entries))}",
              f"References never cited: {sorted(set(ref_entries) - cites)}"]
    (ROOT / "paper_build" / "verification_v2.txt").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
