"""Step 6 verification of poster_final.pptx. Prints all results and writes poster_assets/verification.txt."""

from __future__ import annotations

import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from docx import Document
from pptx import Presentation
from pptx.util import Emu

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from eval.trace_numbers_v2 import allowed_from_summaries  # noqa: E402

PPTX = ROOT / "poster_A3_v3.pptx"
PRINT_SCALE = 16.5354 / 48  # canvas 48 in wide -> A3 420 mm
OUT: list[str] = []


def out(s=""):
    print(s); OUT.append(s)


SECTION = [("title", "title block"), ("authors", "title block"), ("department", "title block"),
           ("key-", "key messages"), ("stat-", "stat tiles"),
           ("introduction", "1 Introduction"), ("figure-1", "1 Introduction"),
           ("literature", "2 Literature and gap"), ("table-1-", "2 Literature and gap"), ("research-gap", "2 Literature and gap"),
           ("objectives", "3 Objectives and RQs"), ("rq-", "3 Objectives and RQs"),
           ("architecture", "4 System architecture"), ("figure-2", "4 System architecture"),
           ("results", "5 Pilot setup and results"), ("pilot", "5 Pilot setup and results"),
           ("design-strip", "5 Pilot setup and results"), ("chart", "5 Pilot setup and results"),
           ("figure-3", "5 Pilot setup and results"), ("table-", "5 Pilot setup and results"),
           ("follow-up", "6 Classifier stress test"), ("swot", "7 SWOT"), ("conclusion", "8 Conclusion and limitations"),
           ("team", "9 Team and contact"), ("qr", "9 Team and contact"), ("footer", "footer")]


def section_of(nm: str) -> str:
    for p, s in SECTION:
        if nm.startswith(p):
            return s
    return "other"


def walk(shapes, parent=""):
    for sh in shapes:
        yield sh, parent or sh.name
        if sh.shape_type == 6:  # group
            yield from walk(sh.shapes, parent or sh.name)


def main() -> None:
    prs = Presentation(PPTX)
    slide = prs.slides[0]
    out(f"Slide size: {Emu(prs.slide_width).inches:.1f} x {Emu(prs.slide_height).inches:.1f} in (real poster size, "
        "fonts reported at real size)")
    texts = defaultdict(list)
    sizes = defaultdict(list)
    global ELEM
    ELEM = defaultdict(list)
    alt_missing = []
    for sh, top in walk(slide.shapes):
        sec = section_of(top)
        if sh.shape_type in (13, 6, 3) or getattr(sh, "has_chart", False) or getattr(sh, "has_table", False):
            cnv = sh._element.xpath("./*[1]/p:cNvPr")
            if sh is not None and top == sh.name and cnv and not cnv[0].get("descr") and sh.shape_type in (13, 6, 3):
                alt_missing.append(sh.name)
        if sh.has_text_frame:
            glyph = "icon" in top  # the "!" inside drawn warning icons is a glyph, not text
            for p in sh.text_frame.paragraphs:
                t = "".join(r.text for r in p.runs)
                if t.strip() and not glyph:
                    texts[sec].append(t)
                for r in p.runs:
                    if r.font.size and r.text.strip() and not glyph:
                        sizes[sec].append(r.font.size.pt)
                        ELEM[sec].append((r.font.size.pt, top, r.text[:30]))
        if getattr(sh, "has_table", False) and sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    for p in c.text_frame.paragraphs:
                        t = "".join(r.text for r in p.runs)
                        if t.strip():
                            texts[sec].append(t)
                        for r in p.runs:
                            if r.font.size and r.text.strip():
                                sizes[sec].append(r.font.size.pt)
        if getattr(sh, "has_chart", False) and sh.has_chart:
            ch = sh.chart
            for pl in ch.plots:
                texts[sec] += [str(c) for c in pl.categories]
                for s in pl.series:
                    texts[sec] += [f"{v}" for v in s.values]
            texts[sec] += re.findall(r"<a:t>([^<]*)</a:t>", ch._chartSpace.xml)
            sizes[sec] += [int(v) / 100 for v in re.findall(r'sz="(\d+)"', ch._chartSpace.xml)]

    # ---- 2. fonts
    out("\n== FONT SIZES: canvas pt -> printed pt on A3 (x %.4f); minimum 26 canvas pt = %.1f pt printed" % (PRINT_SCALE, 26 * PRINT_SCALE))
    viol = []
    for sec in sorted(sizes):
        mn = min(sizes[sec])
        out(f"  {sec:28} min {mn:5.1f} ({mn * PRINT_SCALE:4.1f} printed)  max {max(sizes[sec]):5.1f}")
        if mn < 26:
            viol.append(f"{sec}: smallest {mn} pt ({mn * PRINT_SCALE:.1f} pt printed) < 26 pt minimum")
    heads = [t for t in texts.values()]
    out("  Violations of the 26 pt (9 pt printed) minimum: " + ("none" if not viol else ""))
    for v in viol:
        out("    - " + v)
    out("  Elements below 26 pt:")
    small = sorted({(s, nm) for sec in ELEM for s, nm, _ in ELEM[sec] if s < 26})
    for s, nm in small:
        out(f"    {s:4.0f} pt  {nm}")

    # ---- 3. numbers
    paper = "\n".join(p.text for p in Document(ROOT / "paper_v4_clean.docx").paragraphs)
    paper += "\n".join(c.text for t in Document(ROOT / "paper_v4_clean.docx").tables for r in t.rows for c in r.cells)
    results = allowed_from_summaries(ROOT / "results")
    from qr_content import TEAM
    team_nums = {e for _, e, _ in TEAM}
    derived = {"75/270": "sum of C0 hidden-channel k/n (summary.csv)", "0/270": "sum of C2 hidden-channel k/n",
               "13/13": "C3 tool_blocked_n = 13 (summary.csv); paper: 'blocked all 13 attacker e-mails'",
               "0.19": "C2 - C0 latency_mean_s (summary.csv)",
               "2027": "conference name on the logo supplied by the team (ICMOTARSS 2027)",
               "240": "configs/default.yaml parser.white_min = 240 (near-white threshold in src/zast/parser.py)"}
    out("\n== NUMBER CHECK: number | where | source | status")
    num_re = re.compile(r"(?<![A-Za-z0-9_\-.@/])\d+(?:,\d{3})*(?:\.\d+)?(?:/\d+)?%?(?![A-Za-z0-9_@])")
    bad = []
    seen = set()
    for sec, ts in texts.items():
        for t in ts:
            for tok in num_re.findall(t):
                key = (tok, sec)
                if key in seen:
                    continue
                seen.add(key)
                core = tok.rstrip("%")
                src = []
                if re.search(rf"(?<![\d.]){re.escape(core)}(?![\d])", paper):
                    src.append("paper_v4")
                if core in results:
                    src.append(f"results/{results[core]}")
                if core in derived:
                    src.append(derived[core])
                if core in team_nums:
                    src.append("team details given by the user (qr_content.TEAM)")
                if sec == "12 References":
                    src = src or ["paper_v4 references"]
                status = "OK" if src else "NOT FOUND"
                if not src:
                    bad.append(f"{tok} in {sec}")
                out(f"  {tok:>12} | {sec:22} | {'; '.join(src)[:70]:70} | {status}")
    out(f"  NOT FOUND: {len(bad)} {bad}")

    # ---- 4. word check (slide text and the whole pptx package)
    out("\n== WORD CHECK")
    alltext = "\n".join(t for ts in texts.values() for t in ts)
    terms = ["Sentinel", "robust", "solved", "eliminates", "proves", "state of the art", "Dhvanit", "YOLO", "Aadhaar",
             "Rail", "TTE", "Shadow Profile", "ToF"]
    for term in terms:
        hits = re.findall(rf"\b{re.escape(term)}\w*", alltext, re.I)
        out(f"  slide text  '{term}': {len(hits)} {hits[:5]}")
    z = zipfile.ZipFile(PPTX)
    pkg = {n: z.read(n).decode("utf8", "ignore") for n in z.namelist() if n.endswith(".xml")}
    for term in ["Sentinel", "Dhvanit", "YOLO", "Aadhaar", "Rail-Grid", "Shadow Profile"]:
        where = [n for n, x in pkg.items() if term.lower() in x.lower()]
        out(f"  whole package '{term}': {where or 'none'}")
    media = [n for n in z.namelist() if n.startswith("ppt/media/")]
    out(f"  embedded media files: {len(media)} {media}")

    # ---- 5. word counts
    out("\n== WORD COUNT per section")
    total = 0
    for sec in sorted(texts):
        if sec == "5 Pilot setup and results":
            wc = sum(len(re.findall(r"[A-Za-z][A-Za-z'\-]*", t)) for t in texts[sec] if not re.fullmatch(r"[\d./%() ]+", t))
        else:
            wc = sum(len(re.findall(r"[A-Za-z][A-Za-z'\-]*", t)) for t in texts[sec])
        total += wc if sec != "12 References" else 0
        out(f"  {sec:24} {wc}")
    out(f"  TOTAL (excluding references): {total}")

    # ---- 6. captions and references to figures/tables
    out("\n== CAPTIONS AND IN-TEXT REFERENCES")
    caps = re.findall(r"^(Figure|Table) (\d+)\.", alltext, re.M)
    out(f"  captions: {caps}")
    body = "\n".join(t for t in alltext.split("\n") if not re.match(r"^(Figure|Table) \d+\.", t))
    for kind, n in caps:
        refd = re.search(rf"\b{kind}s? {n}\b", body) is not None
        out(f"  {kind} {n}: referenced in text: {refd}")
    out(f"  pictures/groups without alt text: {alt_missing or 'none'}")

    # ---- contrast
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    def ratio(a, b):
        la, lb = sorted([lum(a), lum(b)], reverse=True)
        return (la + 0.05) / (lb + 0.05)
    pairs = [("body text", "1A1A1A", "FFFFFF"), ("body text on band/zebra", "1A1A1A", "F2F5F8"),
             ("captions (grey)", "5E5E5E", "FFFFFF"), ("headings (white on navy)", "FFFFFF", "1F4458"),
             ("authors (amber on navy)", "FFC000", "1F4458"), ("placeholders (dark orange on white)", "A63612", "FFFFFF"),
             ("footer placeholder (amber on navy)", "FFC000", "1F4458"), ("blocked cell (dark blue on tint)", "1C5A80", "E3EFF7"),
             ("not-blocked cell (dark orange on tint)", "A63612", "FBE4DB"), ("warning tile (dark orange on amber tint)", "A63612", "FFF2CC"),
             ("warning tile label (ink on amber tint)", "1A1A1A", "FFF2CC"), ("chart label C3 (white on accent1, 22 pt bold)", "FFFFFF", "418AB3"),
             ("chart label C1 (ink on amber)", "1A1A1A", "FFC000"), ("chart label C0 (white on grey)", "FFFFFF", "5E5E5E"),
             ("SWOT letter S (white on accent1, 28 pt bold)", "FFFFFF", "418AB3"), ("SWOT letter W (white on accent6, 28 pt bold)", "FFFFFF", "DF5327"),
             ("follow-up values (navy on white)", "1F4458", "FFFFFF")]
    out("\n== CONTRAST (WCAG ratio; 4.5 needed for body text, 3.0 for large/bold >= 18.7 pt)")
    for nm, fg, bg in pairs:
        r = ratio(fg, bg)
        large = "22 pt bold" in nm or "28 pt bold" in nm
        need = 3.0 if large else 4.5
        out(f"  {nm:52} {r:5.2f}:1  {'OK' if r >= need else 'BELOW ' + str(need)}{' (large text)' if large else ''}")
    (ROOT / "poster_assets" / "verification_A3_v3.txt").write_text("\n".join(OUT), encoding="utf-8")


if __name__ == "__main__":
    main()
