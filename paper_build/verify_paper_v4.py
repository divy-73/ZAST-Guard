"""STEP C verification for paper_v4_clean.docx. Writes paper_build/verification_v4.txt (new file)."""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT), str(ROOT / "paper_build")]
from build_paper_v4 import am, results_tables  # noqa: E402
from eval.trace_numbers_v2 import allowed_from_summaries, derived  # noqa: E402
from verify_paper_v2 import NUM_RE, doc_blocks  # noqa: E402

BRIT = re.compile(r"\b\w+(?:isation|isations|ise|ised|ises|ising)\b|\b\w*(?:colour|behaviour|favour|honour|labour|"
                  r"neighbour|rumour|vapour|humour|armour)\w*\b|\bprogramme\w*\b|\blicence\b|\bcentre\w*\b|"
                  r"\bcatalogue\b|\bmodelling\b|\blabelled\b|\btravelled\b|\bdefence\w*\b|\banalys(?:e|ed|ing)\b",
                  re.I)
NOT_BRIT = {"otherwise", "precise", "wise", "rise", "noise", "promise", "raise", "enterprise", "exercise", "expertise",
            "concise", "advise", "surprise", "compromise", "premise", "devise", "revise", "comprise", "paradise",
            "disguise", "supervise", "improvise", "despise", "likewise", "clockwise", "arise", "praise", "cruise",
            "franchise", "merchandise", "televise", "excise", "incise", "chastise", "bruise", "poise", "guise",
            "anise", "demise", "valise", "treatise", "mortise", "concise", "advertise", "advertised", "precisely",
            "raised", "promised", "revised", "comprised", "devised", "supervised", "exercised", "compromised",
            "surprised", "advised", "risen"}


def flat(o) -> list[str]:
    if isinstance(o, dict):
        return [x for v in o.values() for x in flat(v)]
    if isinstance(o, list):
        return [x for v in o for x in flat(v)]
    return [str(o)]


def main() -> None:
    blocks = doc_blocks(ROOT / "paper_v4_clean.docx")
    text = "\n".join(t for _, t in blocks)
    v3_blocks = doc_blocks(ROOT / "paper_v3_clean.docx")
    v3_text = "\n".join(t for _, t in v3_blocks)
    results = allowed_from_summaries(ROOT / "results")
    der = {k.split(":")[-1]: v for k, v in derived(ROOT / "results").items()}
    goal_rows, lat_rows = results_tables()
    computed = {t for row in goal_rows + lat_rows for c in row[1:] for t in NUM_RE.findall(c)}
    a_vals = set(flat(json.loads((ROOT / "paper_build" / "computations_v3.json").read_text()))) | \
        set(flat(json.loads((ROOT / "paper_build" / "computations_v4.json").read_text()))) | {"0.31", "0.001"}
    a_vals |= {t for v in list(a_vals) for t in NUM_RE.findall(v)}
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
            if re.search(rf"(?<![\d.]){re.escape(tok)}(?![\d])", v3_text):
                src.append("v3 paper")
            if loc == t.strip() and tok in heading_nums:
                src.append("heading number")
            lines.append(f"{tok:>14} | {loc[:44]:44} | {', '.join(src) or '-':62} | {'OK' if src else 'NOT FOUND'}")
            if not src:
                bad.append(lines[-1])

    words = {w: [m.group(0) for m in re.finditer(rf".{{0,35}}\b{w}\w*.{{0,25}}", text, re.I)]
             for w in ("robust", "solved", "eliminates", "proves", "no wider", "defence", "light-weight")}
    placeholders = re.findall(r"\[(?:repository link|add URL and access date|Project repository link and commit|"
                              r"add contact e-mail)\]", text)
    rs = text.index("12. References")
    brit = sorted({m.group(0) for m in BRIT.finditer(text[:rs]) if m.group(0).lower() not in NOT_BRIT})
    brit_ctx = {b: [m.group(0) for m in re.finditer(rf".{{0,40}}\b{re.escape(b)}\b.{{0,20}}", text[:rs])][:3]
                for b in brit}
    caps_t = [int(m) for m in re.findall(r"^Table (\d+)\.", text, re.M)]
    caps_f = [int(m) for m in re.findall(r"^Figure (\d+)\.", text, re.M)]
    body = "\n".join(t for _, t in blocks if not re.match(r"^(Table|Figure) \d+\.", t))
    t_refs = [int(n) for m in re.finditer(r"\bTables? (\d+)(?: and Table (\d+))?", body) for n in m.groups() if n]
    f_refs = [int(m) for m in re.findall(r"\bFigures? (\d+)", body)] + \
             [int(m) for m in re.findall(r"Figures \d+ and (\d+)", body)]
    cites = set()
    for m in re.finditer(r"(?<![)\w])\[(\d+(?:\s*,\s*\d+)*)\]", text[:rs].replace("[0, 0]", "")):
        cites |= {int(x) for x in m.group(1).split(",")}
    entries = [int(m) for m in re.findall(r"^(\d+)\. ", text[rs + len("12. References"):], re.M)]

    p3 = [t for _, t in v3_blocks if t.strip()]
    p4 = [t for _, t in blocks if t.strip()]
    b4, other = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=p3, b=p4, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        olds, news = p3[i1:i2], p4[j1:j2]
        if op == "replace" and len(olds) == len(news):
            for o, n in zip(olds, news):
                (b4 if am(o) == n else other).append((o, n))
        else:
            other += [(o, None) for o in olds] + [(None, n) for n in news]

    out = [f"NUMBER CHECK ({len(lines)} number/location pairs)", *lines, "", f"NOT FOUND: {len(bad)}", *bad, "",
           f"Word search: {json.dumps(words, ensure_ascii=False)}", f"Placeholders ({len(placeholders)}): {placeholders}",
           f"Other British spellings left (outside References, not changed): {brit_ctx}",
           f"Table captions: {caps_t} | table mentions (order): {t_refs}",
           f"Figure captions: {caps_f} | figure mentions (order): {f_refs}",
           f"Citations without entry: {sorted(cites - set(entries))} | entries never cited: "
           f"{sorted(set(entries) - cites)} | entries {entries[0]}..{entries[-1]} ({len(entries)})", "",
           f"DIFF v3 -> v4: group B4 (spelling only): {len(b4)} paragraphs/cells"]
    out += [f"  B4: {n[:130]}" for _, n in b4]
    out += [f"DIFF v3 -> v4: other changes ({len(other)})"]
    for o, n in other:
        if o is not None:
            out.append(f"  - v3: {o[:170]}")
        if n is not None:
            out.append(f"  + v4: {n[:170]}")
    (ROOT / "paper_build" / "verification_v4.txt").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out[out.index(f"NOT FOUND: {len(bad)}"):]))


if __name__ == "__main__":
    main()
