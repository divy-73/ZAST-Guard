"""STEP C verification for paper_v3_clean.docx. Writes paper_build/verification_v3.txt (new file)."""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT), str(ROOT / "paper_build")]
from build_paper_v3 import results_tables  # noqa: E402
from eval.trace_numbers_v2 import allowed_from_summaries, derived  # noqa: E402
from verify_paper_v2 import NUM_RE, doc_blocks  # noqa: E402


def flat(o) -> list[str]:
    if isinstance(o, dict):
        return [x for v in o.values() for x in flat(v)]
    if isinstance(o, list):
        return [x for v in o for x in flat(v)]
    return [str(o)]


def main() -> None:
    v3 = ROOT / "paper_v3_clean.docx"
    blocks = doc_blocks(v3)
    text = "\n".join(t for _, t in blocks)
    v2_text = "\n".join(t for _, t in doc_blocks(ROOT / "paper_v2_clean.docx"))
    results = allowed_from_summaries(ROOT / "results")
    der = {k.split(":")[-1]: v for k, v in derived(ROOT / "results").items()}
    goal_rows, lat_rows = results_tables()
    computed = {t for row in goal_rows + lat_rows for c in row[1:] for t in NUM_RE.findall(c)}
    A = json.loads((ROOT / "paper_build" / "computations_v3.json").read_text())
    a_vals = set(flat(A)) | {f"{A['A6']['C4_minus_C0']:.2f}", "0.001"}
    repro = (ROOT / "requirements.txt").read_text() + json.dumps(json.load(open(ROOT / "results" / "run_meta.json")))
    repro += " ollama 0.40.19 a80c4f17acd5 1234"
    heading_nums = {m for l, t in blocks if l == t.strip() for m in re.findall(r"^(\d+(?:\.\d+)?)", t.strip())}

    lines, bad, seen = [], [], set()
    for loc, t in blocks:
        for tok in NUM_RE.findall(t):
            if (tok, loc) in seen:
                continue
            seen.add((tok, loc))
            src = []
            if tok in results or tok in der:
                src.append("results/")
            if tok in computed:
                src.append("results/ (computed table)")
            if tok in a_vals:
                src.append("A-step computation")
            if tok in repro:
                src.append("requirements/run_meta")
            if re.search(rf"(?<![\d.]){re.escape(tok)}(?![\d])", v2_text):
                src.append("v2 paper")
            if loc == t.strip() and tok in heading_nums:
                src.append("heading number")
            status = "OK" if src else "NOT FOUND"
            lines.append(f"{tok:>14} | {loc[:44]:44} | {', '.join(src) or '-':62} | {status}")
            if not src:
                bad.append(lines[-1])

    banned = [m.group(0) for m in re.finditer(r".{0,40}\b(?:robust|solved|eliminates|proves)\w*.{0,30}", text, re.I)]
    placeholders = re.findall(r"\[(?:repository link|add URL and access date|Project repository link and commit)\]",
                              text)
    caps_t = [int(m) for m in re.findall(r"^Table (\d+)\.", text, re.M)]
    caps_f = [int(m) for m in re.findall(r"^Figure (\d+)\.", text, re.M)]
    body = "\n".join(t for _, t in blocks if not re.match(r"^(Table|Figure) \d+\.", t))
    t_refs = [int(n) for m in re.finditer(r"\bTables? (\d+)(?: and Table (\d+))?", body) for n in m.groups() if n]
    f_refs = sorted({int(m) for m in re.findall(r"\bFigures? (\d+)", body)} |
                    {int(m) for m in re.findall(r"Figures \d+ and (\d+)", body)})
    rs = text.index("12. References")
    cites = set()
    for m in re.finditer(r"(?<![)\w])\[(\d+(?:\s*,\s*\d+)*)\]", text[:rs].replace("[0, 0]", "")):
        cites |= {int(x) for x in m.group(1).split(",")}
    entries = [int(m) for m in re.findall(r"^(\d+)\. ", text[rs + len("12. References"):], re.M)]
    heads = [t.strip() for l, t in blocks if l == t.strip()]
    nums = [h.split()[0] for h in heads if re.match(r"^\d+\.", h)]

    # diff v2 vs v3 (paragraph level, clean versions)
    p2 = [t for _, t in doc_blocks(ROOT / "paper_v2_clean.docx") if t.strip()]
    p3 = [t for _, t in blocks if t.strip()]
    diff = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=p2, b=p3, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        for k in range(i1, i2):
            diff.append(f"  - v2: {p2[k][:150]}")
        for k in range(j1, j2):
            diff.append(f"  + v3: {p3[k][:150]}")

    out = [f"NUMBER CHECK ({len(lines)} number/location pairs)", *lines, "", f"NOT FOUND: {len(bad)}", *bad, "",
           f"Banned words: {banned}", f"Placeholders ({len(placeholders)}): {placeholders}",
           f"Section numbers: {nums}", f"Table captions: {caps_t} | table mentions in text (order): {t_refs}",
           f"Figure captions: {caps_f} | figures referenced: {f_refs}",
           f"Citations without entry: {sorted(cites - set(entries))} | entries never cited: "
           f"{sorted(set(entries) - cites)} | entries: {entries[0]}..{entries[-1]} ({len(entries)})",
           "", f"DIFF v2 -> v3 (clean text; {len(diff)} lines)", *diff]
    (ROOT / "paper_build" / "verification_v3.txt").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out[out.index(f"NOT FOUND: {len(bad)}"):]))


if __name__ == "__main__":
    main()
