"""Replace ONLY the system-architecture diagram in the team's poster_final_v11_A3.pptx with the corrected
flowchart (native shapes, readable on A3). Everything else on the slide is left untouched.

Input : poster_final_v11_A3.pptx (team's file, not modified)
Output: poster_final_v11_A3_v2.pptx
Two-pass: pass 1 uses estimated text heights; measure_poster.ps1 measures them; pass 2 uses the measurements.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "poster_final_v11_A3.pptx"
OUT = ROOT / "poster_final_v11_A3_v2.pptx"
MEAS_PATH = Path(__file__).resolve().parent / "measure_v11_A3_v2.json"
MEAS = json.loads(MEAS_PATH.read_text(encoding="utf-8-sig")) if MEAS_PATH.exists() else {}

NAVY, BLUE = RGBColor(0x1F, 0x44, 0x58), RGBColor(0x41, 0x8A, 0xB3)
BLUE_T, DARK_BLUE = RGBColor(0xE3, 0xEF, 0xF7), RGBColor(0x1C, 0x5A, 0x80)
LIGHT, GREY, INK, WHITE = RGBColor(0xF2, 0xF5, 0xF8), RGBColor(0x5E, 0x5E, 0x5E), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0xFF, 0xFF, 0xFF)
RED_D, RED_T = RGBColor(0xB7, 0x1C, 0x1C), RGBColor(0xFC, 0xE6, 0xE6)
FONT = "Calibri"
FS = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5   # diagram labels, real points on the A3 page (poster tables are 7.2 pt, body 7.8 pt)
FS_DEC = FS + 1.0  # "Hidden?" in the decision diamond
FS_SUB = float(sys.argv[3]) if len(sys.argv) > 3 else FS   # sub-labels, criteria, branch labels
LW = 1.0          # connector width (pt)


def MH(nm: str, est: float) -> float:
    return float(MEAS.get(nm, est))


def name(shape, nm: str, alt: str | None = None):
    shape.name = nm
    if alt:
        cnv = shape._element.xpath("./*[1]/p:cNvPr")
        if cnv:
            cnv[0].set("descr", alt)
    return shape


def box(shapes, kind, x, y, w, h, fill, line, line_w, nm, radius=None):
    s = shapes.add_shape(kind, Inches(x), Inches(y), Inches(max(w, 0.01)), Inches(max(h, 0.01)))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(line_w)
    if radius is not None and len(s.adjustments):
        s.adjustments[0] = radius
    s.shadow.inherit = False
    s.text_frame.text = ""
    return name(s, nm)


def rich(p, text, size, color, bold=False, italic=False):
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        b = part.startswith("**")
        r = p.add_run(); r.text = part[2:-2] if b else part
        f = r.font; f.name = FONT; f.size = Pt(size); f.bold = bold or b; f.italic = italic; f.color.rgb = color


def textbox(shapes, x, y, w, h, paras, nm, size=FS, anchor=MSO_ANCHOR.TOP, spacing=0.95, margins=(0.015, 0.0)):
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(max(w, 0.05)), Inches(max(h, 0.05)))
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = None; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(margins[0]); tf.margin_top = tf.margin_bottom = Inches(margins[1])
    for i, it in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = it.get("align", PP_ALIGN.LEFT); p.line_spacing = spacing; p.space_after = Pt(0)
        rich(p, it["t"], it.get("size", size), it.get("color", INK), it.get("bold", False), it.get("italic", False))
    return name(tb, nm)


def est_height(paras, width, size=FS, spacing=0.95):
    import math
    h = 0.0
    for it in paras:
        sz = it.get("size", size)
        cpl = max(1, int((width - 0.03) * 72 / (sz * 0.5)))
        n = max(1, math.ceil(len(re.sub(r"\*\*", "", it["t"])) / cpl))
        h += n * sz * 1.2 * spacing / 72
    return h + 0.01


def seg(shapes, x1, y1, x2, y2, color, head=False, nm="arch2-line"):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(LW)
    if head:
        etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="sm", len="sm")
    return name(c, nm)


def main() -> None:
    prs = Presentation(SRC)
    slide = prs.slides[0]
    S = slide.shapes
    shp = {s.name: s for s in S}
    old = shp["figure-2-architecture-diagram"]
    card, alg = shp["architecture-card"], shp["algorithm-strip"]
    accent = shp["architecture-accent"]
    # the drawing area: card content width (as the algorithm strip), from below the header to above the strip
    x0 = Emu(alg.left).inches
    cw = Emu(alg.width).inches
    y_top = Emu(accent.top + accent.height).inches + 0.05
    y_bot = Emu(alg.top).inches - 0.03
    old._element.getparent().remove(old._element)          # remove ONLY the old diagram group

    PADN = 0.02
    spec = {
        "input": ("PDF document + user question", "", WHITE, NAVY, NAVY, INK),
        "phase1": ("Phase 1: parse with PyMuPDF (fitz)", "", BLUE, BLUE, WHITE, WHITE),
        "high": ("High-trust zone (body text)", "not scanned (the C4 ablation scans it)", WHITE, NAVY, NAVY, INK),
        "low": ("Low-trust zone", "", WHITE, NAVY, NAVY, INK),
        "phase2": ("Phase 2: DeBERTa-v3 classifier", "injection score per chunk", BLUE, BLUE, WHITE, WHITE),
        "drop": ("Drop chunk", "INJECTION score ≥ 0.5", RED_T, RED_D, RED_D, INK),
        "keep": ("Keep chunk", "safe (score < 0.5)", BLUE_T, BLUE, DARK_BLUE, INK),
        "assemble": ("Assemble prompt", "high-trust + safe low-trust + system prompt + user question", LIGHT, BLUE,
                     NAVY, INK),
        "llm": ("Main LLM: Llama 3.2 (3.2B)", "local via Ollama, temperature 0", WHITE, NAVY, NAVY, INK),
        "answer": ("Return answer to user", "text part of the reply", BLUE_T, NAVY, NAVY, INK),
        "phase3": ("Phase 3: NLI check", "each tool call in the reply vs the user's question (nli-deberta-v3-small)",
                   BLUE, BLUE, WHITE, WHITE),
    }
    if len(sys.argv) > 2 and sys.argv[2] == "short":   # shorter wording, same meaning
        spec.update({
            "high": ("High-trust zone", "body text, not scanned (C4 scans it)", WHITE, NAVY, NAVY, INK),
            "drop": ("Drop chunk", "score\u00a0≥\u00a00.5", RED_T, RED_D, RED_D, INK),
            "allow": ("Allow (simulated)", "entailment ≥ 0.5", BLUE_T, BLUE, DARK_BLUE, INK),
            "block": ("Block + log alert", "entailment < 0.5", RED_T, RED_D, RED_D, INK),
            "phase3": ("Phase 3: NLI (nli-deberta-v3-small)", "tool call vs user's question", BLUE, BLUE, WHITE, WHITE),
        })
    spec.update({
    })
    spec.setdefault("allow", ("Allow tool call (simulated)", "entailment ≥ 0.5", BLUE_T, BLUE, DARK_BLUE, INK))
    spec.setdefault("block", ("Block tool call & log alert", "entailment < 0.5", RED_T, RED_D, RED_D, INK))

    def paras_of(t, s_, tc, sc):
        out = [{"t": t, "bold": True, "color": tc, "align": PP_ALIGN.CENTER}]
        if s_:
            out.append({"t": s_, "color": sc, "align": PP_ALIGN.CENTER, "size": FS_SUB})
        return out

    def nh(id_, w):
        t, s_, _f, _l, tc, sc = spec[id_]
        return MH(f"arch2-{id_}-text", est_height(paras_of(t, s_, tc, sc), w - 0.03)) + 2 * PADN

    def draw(id_, x, y, w, h):
        t, s_, fill, line, tc, sc = spec[id_]
        box(S, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, 0.75, f"arch2-{id_}", 0.14)
        textbox(S, x + 0.01, y + PADN, w - 0.02, h - 2 * PADN, paras_of(t, s_, tc, sc), f"arch2-{id_}-text",
                anchor=MSO_ANCHOR.MIDDLE)

    def note(id_, x, y, w, paras):
        h = MH(f"arch2-{id_}", est_height(paras, w - 0.03))
        textbox(S, x, y, w, h, paras, f"arch2-{id_}")
        return h

    k = cw / 10.26                                   # same proportions as the A3 v4 flowchart
    LL_W = 4.0 * k
    RL_X = x0 + 4.55 * k; RL_W = x0 + cw - RL_X
    xc, xl, xr = x0 + cw / 2, x0 + LL_W / 2, RL_X + RL_W / 2
    ow = (RL_W - 0.22 * k) / 2
    w_in, w_p1, w_llm = 6.2 * k, 7.0 * k, 7.4 * k
    DW, DH = 4.6 * k, 0.95 * k
    xl_in, xr_in = x0 + 0.4 * k, x0 + cw - 0.4 * k
    lab_no = [{"t": "No", "bold": True, "color": NAVY}, {"t": "visible text", "color": NAVY}]
    lab_yes = [{"t": "Yes", "bold": True, "color": BLUE, "align": PP_ALIGN.RIGHT},
               {"t": "hidden or peripheral", "color": BLUE, "align": PP_ALIGN.RIGHT}]
    crit = [{"t": "white or near-white, < 2 pt font, transparent, metadata, annotations", "italic": True,
             "color": GREY, "align": PP_ALIGN.CENTER}]
    if len(sys.argv) > 2 and sys.argv[2] == "short":
        lab_no = [{"t": "**No:** visible text", "color": NAVY, "size": FS_SUB}]
        lab_yes = [{"t": "**Yes:** hidden or peripheral", "color": BLUE, "align": PP_ALIGN.RIGHT, "size": FS_SUB}]
        crit = [{"t": "(near-)white, < 2 pt font, transparent, metadata, annotations", "italic": True, "color": GREY,
                 "align": PP_ALIGN.CENTER, "size": FS_SUB}]
    w_no = xc - DW / 2 - xl_in - 0.05
    w_yes = xr_in - (xc + DW / 2) - 0.07
    h_in, h_p1 = nh("input", w_in), nh("phase1", w_p1)
    h_no = MH("arch2-label-no", est_height(lab_no, w_no - 0.03))
    h_yes = MH("arch2-label-yes", est_height(lab_yes, w_yes - 0.03))
    h_crit = MH("arch2-criteria", est_height(crit, DW - 0.13))
    h_high, h_low, h_p2 = nh("high", LL_W), nh("low", RL_W), nh("phase2", RL_W)
    h_o = max(nh("drop", ow), nh("keep", ow))
    h_as, h_llm = nh("assemble", cw), nh("llm", w_llm)
    h_ans, h_p3 = nh("answer", LL_W), nh("phase3", RL_W)
    h_ab = max(nh("allow", ow), nh("block", ow))
    head4 = max(DH / 2 + 0.02 + max(h_no, h_yes), DH + 0.01 + h_crit) + 0.04
    fixed = h_in + h_p1 + head4 + max(h_high, h_low + h_p2 + h_o) + h_as + h_llm + max(h_p3 + h_ab, h_ans)
    G_ = max(0.02, min(0.09, (y_bot - y_top - fixed) / 9))
    over = y_top + fixed + 9 * G_ - y_bot

    bg = box(S, MSO_SHAPE.RECTANGLE, x0, y_top, cw, 0.01, None, None, 0, "figure-2-architecture-diagram")
    name(bg, "figure-2-architecture-diagram",
         "Figure 2, ZAST-Guard architecture: PDF document and user question; phase 1 parses with PyMuPDF; a decision "
         "asks whether text is hidden (white or near-white, under 2 pt, transparent, metadata, annotations); visible "
         "body text goes to the high-trust zone, not scanned (the C4 ablation scans it); hidden or peripheral text goes "
         "to the low-trust zone, where phase 2, a DeBERTa-v3 classifier, drops chunks with an injection score of 0.5 "
         "or more and keeps the rest; the prompt is assembled from high-trust text, safe low-trust text, the system "
         "prompt and the user question; Llama 3.2 answers; the text part of the reply is returned to the user; any "
         "tool call goes to phase 3, an NLI check against the user's question, which allows the call (simulated) at "
         "entailment 0.5 or more and otherwise blocks it and logs an alert.")
    y1 = y_top
    draw("input", xc - w_in / 2, y1, w_in, h_in)
    y2 = y1 + h_in + G_
    draw("phase1", xc - w_p1 / 2, y2, w_p1, h_p1)
    seg(S, xc, y1 + h_in, xc, y2, NAVY, True, "arch2-arrow-input")
    yd = y2 + h_p1 + G_
    box(S, MSO_SHAPE.DIAMOND, xc - DW / 2, yd, DW, DH, WHITE, NAVY, 0.9, "arch2-decision")
    textbox(S, xc - 0.45, yd + DH / 2 - 0.09, 0.9, 0.18, [{"t": "Hidden?", "bold": True, "color": NAVY,
                                                             "align": PP_ALIGN.CENTER}], "arch2-decision-text",
            size=FS_DEC, anchor=MSO_ANCHOR.MIDDLE)
    seg(S, xc, y2 + h_p1, xc, yd, NAVY, True, "arch2-arrow-phase1")
    dmid = yd + DH / 2
    note("label-no", xl_in + 0.04, dmid + 0.02, w_no, lab_no)
    note("label-yes", xc + DW / 2 + 0.02, dmid + 0.02, w_yes, lab_yes)
    note("criteria", xc - DW / 2 + 0.05, yd + DH + 0.01, DW - 0.1, crit)
    y4 = yd + head4
    seg(S, xc - DW / 2, dmid, xl_in, dmid, NAVY, False, "arch2-line-no")
    seg(S, xl_in, dmid, xl_in, y4, NAVY, True, "arch2-arrow-no")
    seg(S, xc + DW / 2, dmid, xr_in, dmid, BLUE, False, "arch2-line-yes")
    seg(S, xr_in, dmid, xr_in, y4, BLUE, True, "arch2-arrow-yes")
    draw("high", x0, y4, LL_W, h_high)
    draw("low", RL_X, y4, RL_W, h_low)
    y5 = y4 + h_low + G_
    draw("phase2", RL_X, y5, RL_W, h_p2)
    seg(S, xr, y4 + h_low, xr, y5, BLUE, True, "arch2-arrow-low")
    y6 = y5 + h_p2 + G_
    draw("drop", RL_X, y6, ow, h_o)
    draw("keep", RL_X + ow + 0.22 * k, y6, ow, h_o)
    seg(S, RL_X + ow / 2, y5 + h_p2, RL_X + ow / 2, y6, RED_D, True, "arch2-arrow-drop")
    kx = RL_X + ow * 1.5 + 0.22 * k
    seg(S, kx, y5 + h_p2, kx, y6, BLUE, True, "arch2-arrow-keep")
    y7 = max(y4 + h_high, y6 + h_o) + G_
    draw("assemble", x0, y7, cw, h_as)
    seg(S, xl, y4 + h_high, xl, y7, NAVY, True, "arch2-arrow-high")
    seg(S, kx, y6 + h_o, kx, y7, BLUE, True, "arch2-arrow-keep-2")
    y8 = y7 + h_as + G_
    draw("llm", xc - w_llm / 2, y8, w_llm, h_llm)
    seg(S, xc, y7 + h_as, xc, y8, NAVY, True, "arch2-arrow-assemble")
    y9 = y8 + h_llm + G_
    draw("answer", x0, y9, LL_W, h_ans)
    draw("phase3", RL_X, y9, RL_W, h_p3)
    seg(S, xl, y8 + h_llm, xl, y9, NAVY, True, "arch2-arrow-answer")
    seg(S, xr, y8 + h_llm, xr, y9, BLUE, True, "arch2-arrow-tool")
    y10 = y9 + h_p3 + G_
    draw("allow", RL_X, y10, ow, h_ab)
    draw("block", RL_X + ow + 0.22 * k, y10, ow, h_ab)
    seg(S, RL_X + ow / 2, y9 + h_p3, RL_X + ow / 2, y10, BLUE, True, "arch2-arrow-allow")
    seg(S, kx, y9 + h_p3, kx, y10, RED_D, True, "arch2-arrow-block")
    bottom = max(y10 + h_ab, y9 + h_ans)
    print(f"row gap G_ = {G_:.3f} in")
    prs.save(OUT)
    print(f"saved {OUT.name} | measured inputs: {len(MEAS)} | area {cw:.2f} x {y_bot - y_top:.2f} in | "
          f"diagram bottom {bottom:.3f} vs limit {y_bot:.3f} -> {'OVERFLOW %.2f in' % over if over > 0.005 else 'fits'}")


if __name__ == "__main__":
    main()
