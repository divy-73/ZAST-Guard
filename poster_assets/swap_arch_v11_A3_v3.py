"""Rebuild ONLY the architecture diagram of the team's poster_final_v11_A3.pptx with clear arrows and the arrow
labels from the team's flowchart image. Everything else on the slide is left untouched.

Input : poster_final_v11_A3.pptx (team's file, not modified)
Output: poster_final_v11_A3_v3.pptx
Two-pass: pass 1 estimates text heights, measure_poster.ps1 measures them, pass 2 uses the measurements.
"""

from __future__ import annotations

import json
import math
import re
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
OUT = ROOT / "poster_final_v11_A3_v3.pptx"
MEAS_PATH = Path(__file__).resolve().parent / "measure_v11_A3_v3.json"
MEAS = json.loads(MEAS_PATH.read_text(encoding="utf-8-sig")) if MEAS_PATH.exists() else {}

NAVY, BLUE = RGBColor(0x1F, 0x44, 0x58), RGBColor(0x41, 0x8A, 0xB3)
BLUE_T, DARK_BLUE = RGBColor(0xE3, 0xEF, 0xF7), RGBColor(0x1C, 0x5A, 0x80)
LIGHT, GREY, INK, WHITE = RGBColor(0xF2, 0xF5, 0xF8), RGBColor(0x5E, 0x5E, 0x5E), RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0xFF, 0xFF, 0xFF)
RED_D, RED_T = RGBColor(0xB7, 0x1C, 0x1C), RGBColor(0xFC, 0xE6, 0xE6)
TEAL = RGBColor(0x2A, 0x7F, 0x8E)
FONT = "Calibri"
FS_BOX = 6.5     # box text (bold titles), printed points on A3
FS_LAB = 6.0     # arrow labels and the criteria inside the diamond
FS_DEC = 7.5     # "Hidden?"
LINE_W = 1.0     # arrow line width (pt)


def MH(nm, est):
    return float(MEAS.get(nm, est))


def name(shape, nm, alt=None):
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


def textbox(shapes, x, y, w, h, paras, nm, size, anchor=MSO_ANCHOR.TOP):
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(max(w, 0.05)), Inches(max(h, 0.05)))
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = None; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.012); tf.margin_top = tf.margin_bottom = Inches(0.0)
    for i, it in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = it.get("align", PP_ALIGN.LEFT); p.line_spacing = 0.92; p.space_after = Pt(0)
        rich(p, it["t"], it.get("size", size), it.get("color", INK), it.get("bold", False), it.get("italic", False))
    return name(tb, nm)


def est_h(paras, width, size):
    h = 0.0
    for it in paras:
        sz = it.get("size", size)
        cpl = max(1, int((width - 0.03) * 72 / (sz * 0.5)))
        h += max(1, math.ceil(len(re.sub(r"\*\*", "", it["t"])) / cpl)) * sz * 1.2 * 0.92 / 72
    return h + 0.01


def main() -> None:
    prs = Presentation(SRC)
    S = prs.slides[0].shapes
    shp = {s.name: s for s in S}
    old, alg, accent = shp["figure-2-architecture-diagram"], shp["algorithm-strip"], shp["architecture-accent"]
    X0 = Emu(alg.left).inches
    W = Emu(alg.width).inches
    Y0 = Emu(accent.top + accent.height).inches + 0.05
    H = Emu(alg.top).inches - 0.03 - Y0
    old._element.getparent().remove(old._element)          # remove ONLY the old diagram group

    def seg(x1, y1, x2, y2, color, head=False, nm="arch3-line"):
        c = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(X0 + x1), Inches(Y0 + y1), Inches(X0 + x2), Inches(Y0 + y2))
        c.line.color.rgb = color; c.line.width = Pt(LINE_W)
        if head:
            etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="med", len="med")
        return name(c, nm)

    PAD = 0.022

    def box_paras(title, sub, tc, sc):
        out = [{"t": title, "bold": True, "color": tc, "align": PP_ALIGN.CENTER}]
        if sub:
            out.append({"t": sub, "color": sc, "align": PP_ALIGN.CENTER})
        return out

    B = {   # id: (title, sub, fill, line, title colour, sub colour)
        "input": ("PDF document + user question", "", WHITE, NAVY, NAVY, INK),
        "phase1": ("Phase 1: parse with PyMuPDF (fitz)", "", BLUE, BLUE, WHITE, WHITE),
        "high": ("High-trust zone (body text)", "NOT scanned (C4 scans it)", WHITE, NAVY, NAVY, INK),
        "low": ("Low-trust zone", "", WHITE, NAVY, NAVY, INK),
        "phase2": ("Phase 2: DeBERTa-v3 prompt-injection classifier", "", BLUE, BLUE, WHITE, WHITE),
        "drop": ("Drop / remove chunk", "", RED_T, RED_D, RED_D, INK),
        "keep": ("Keep safe low-trust chunk", "", BLUE_T, BLUE, DARK_BLUE, INK),
        "assemble": ("Assemble prompt", "high-trust + safe low-trust + system prompt + user question", LIGHT, BLUE,
                     NAVY, INK),
        "llm": ("Main LLM: Llama 3.2 (3.2B)", "", WHITE, NAVY, NAVY, INK),
        "answer": ("Return answer to user", "", BLUE_T, NAVY, NAVY, INK),
        "phase3": ("Phase 3: NLI check (nli-deberta-v3-small)", "tool call vs the user's question", BLUE, BLUE, WHITE,
                   WHITE),
        "allow": ("Allow tool call (simulated)", "", BLUE_T, BLUE, DARK_BLUE, INK),
        "block": ("Block tool call & log alert", "", RED_T, RED_D, RED_D, INK),
    }

    def bh(id_, w):
        t, s_, _f, _l, tc, sc = B[id_]
        return MH(f"arch3-{id_}-text", est_h(box_paras(t, s_, tc, sc), w - 0.03, FS_BOX)) + 2 * PAD

    def draw(id_, x, y, w, h):
        t, s_, fill, line, tc, sc = B[id_]
        box(S, MSO_SHAPE.ROUNDED_RECTANGLE, X0 + x, Y0 + y, w, h, fill, line, 0.75, f"arch3-{id_}", 0.16)
        textbox(S, X0 + x + 0.01, Y0 + y + PAD, w - 0.02, h - 2 * PAD, box_paras(t, s_, tc, sc), f"arch3-{id_}-text",
                FS_BOX, anchor=MSO_ANCHOR.MIDDLE)

    def lab_h(id_, paras, w):
        return MH(f"arch3-lab-{id_}", est_h(paras, w, FS_LAB))

    def label(id_, x, y, w, paras):
        h = lab_h(id_, paras, w)
        textbox(S, X0 + x, Y0 + y, w, h, paras, f"arch3-lab-{id_}", FS_LAB)
        return h

    R = PP_ALIGN.RIGHT
    L_NO = [{"t": "**No**", "color": NAVY}, {"t": "(Normal visible text)", "color": NAVY}]
    L_YES = [{"t": "**Yes**", "color": TEAL, "align": R}, {"t": "(Hidden or peripheral)", "color": TEAL, "align": R}]
    L_DROP = [{"t": "Label = INJECTION and score ≥ 0.5", "color": RED_D, "align": R}]
    L_SAFE = [{"t": "Safe chunk", "color": TEAL}]
    L_TEXT = [{"t": "Normal text answer", "color": NAVY, "align": R}]
    L_TOOL = [{"t": "Proposes a tool call (e.g., send_email)", "color": TEAL, "align": R}]
    L_GE = [{"t": "Entailment probability ≥ 0.5", "color": DARK_BLUE, "align": R}]
    L_LT = [{"t": "Entailment probability < 0.5", "color": RED_D, "align": R}]

    # ---------- geometry (inches, relative to the drawing area)
    LL = 1.3                       # left lane width (high-trust / answer)
    RX = 1.5; RW = W - RX          # right lane (low-trust / tool path)
    xc = W / 2
    IN_W = 1.45; P1X = IN_W + 0.17
    DW, DH = 3.0, 0.52
    ow = (RW - 0.1) / 2            # drop/keep widths
    x_drop, x_keep = RX + ow / 2, RX + ow + 0.1 + ow / 2
    LLM_W = 1.9
    x_ans, x_p3 = 0.9, 2.6
    AL_X, AL_W = 0.55, 1.4         # allow box
    BL_X = 2.05; BL_W = W - BL_X   # block box
    x_al, x_bl = 1.75, BL_X + BL_W * 0.75
    # measured / estimated heights
    h1 = max(bh("input", IN_W), bh("phase1", W - P1X))
    h_high, h_low, h_p2 = bh("high", LL), bh("low", RW), bh("phase2", RW)
    h_dk = max(bh("drop", ow), bh("keep", ow))
    h_as, h_llm = bh("assemble", W), bh("llm", LLM_W)
    h_ans, h_p3 = bh("answer", LL), bh("phase3", RW)
    h_ab = max(bh("allow", AL_W), bh("block", BL_W))
    lh_drop = max(lab_h("drop", L_DROP, x_drop - 0.44), lab_h("safe", L_SAFE, W - x_keep - 0.04))
    lh_llm = max(lab_h("text", L_TEXT, x_ans - 0.04), lab_h("tool", L_TOOL, x_p3 - x_ans - 0.09))
    lh_nli = max(lab_h("ge", L_GE, x_al - 0.04), lab_h("lt", L_LT, x_bl - x_al - 0.09))
    lh_no = lab_h("no", L_NO, 0.82)
    # vertical budget: fixed parts + gaps; slack is shared by the gaps (keeps arrows visible)
    gl = 0.04                      # extra space around a label in a labelled gap

    def bottom_for(g_):
        yd_ = h1 + g_
        y4_ = max(yd_ + DH, yd_ + DH / 2 + 0.1 + lh_no) + g_
        y6_ = y4_ + h_low + g_ + h_p2 + lh_drop + gl
        y8_ = max(y4_ + h_high, y6_ + h_dk) + g_ + h_as + g_
        return y8_ + h_llm + lh_llm + gl + h_p3 + lh_nli + gl + h_ab
    g = max(0.05, min(0.12, (H - bottom_for(0.0)) / 5))

    bg = box(S, MSO_SHAPE.RECTANGLE, X0, Y0, W, 0.01, None, None, 0, "figure-2-architecture-diagram")
    name(bg, "figure-2-architecture-diagram",
         "Figure 2, ZAST-Guard architecture: PDF document and user question go to phase 1, parsing with PyMuPDF. The "
         "decision 'Hidden?' (white or near-white, under 2 pt, transparent, metadata, annotations): No (normal visible "
         "text) goes to the high-trust zone (body text), not scanned (C4 scans it); Yes (hidden or peripheral) goes to "
         "the low-trust zone and phase 2, a DeBERTa-v3 prompt-injection classifier: label INJECTION and score of 0.5 or "
         "more drops the chunk, a safe chunk is kept. The prompt is assembled from high-trust text, safe low-trust "
         "text, the system prompt and the user question for the main LLM, Llama 3.2. A normal text answer is returned "
         "to the user; a proposed tool call (e.g. send_email) goes to phase 3, an NLI check (nli-deberta-v3-small) of "
         "the call against the user's question: entailment probability of 0.5 or more allows the tool call "
         "(simulated), below 0.5 blocks it and logs an alert.")
    # row 1: input -> phase 1 (side by side)
    y = 0.0
    draw("input", 0, y, IN_W, h1)
    draw("phase1", P1X, y, W - P1X, h1)
    seg(IN_W + 0.01, y + h1 / 2, P1X - 0.01, y + h1 / 2, NAVY, True, "arch3-arrow-input")
    # phase 1 -> diamond (elbow)
    yd = y + h1 + g
    seg(xc, y + h1, xc, yd, NAVY, True, "arch3-arrow-p1")
    box(S, MSO_SHAPE.DIAMOND, X0 + xc - DW / 2, Y0 + yd, DW, DH, WHITE, NAVY, 0.9, "arch3-decision")
    dparas = [{"t": "Hidden?", "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER, "size": FS_DEC},
              {"t": "(white / near-white, < 2 pt font, transparent,", "italic": True, "color": GREY,
               "align": PP_ALIGN.CENTER},
              {"t": "metadata, annotations)", "italic": True, "color": GREY, "align": PP_ALIGN.CENTER}]
    hdt = MH("arch3-decision-text", est_h(dparas, 2.2, FS_LAB))
    textbox(S, X0 + xc - 1.1, Y0 + yd + DH / 2 - hdt / 2 - 0.01, 2.2, hdt, dparas, "arch3-decision-text", FS_LAB)
    dmid = yd + DH / 2
    xl_b, xr_b = 0.12, W - 0.12
    label("no", 0.16, dmid + 0.1, 0.82, L_NO)
    label("yes", W - 0.98, dmid + 0.1, 0.82, L_YES)
    y4 = max(yd + DH, dmid + 0.1 + lh_no) + g
    seg(xc - DW / 2, dmid, xl_b, dmid, NAVY, False, "arch3-line-no")
    seg(xl_b, dmid, xl_b, y4, NAVY, True, "arch3-arrow-no")
    seg(xc + DW / 2, dmid, xr_b, dmid, TEAL, False, "arch3-line-yes")
    seg(xr_b, dmid, xr_b, y4, TEAL, True, "arch3-arrow-yes")
    # row 3: zones; right lane: low -> phase 2 -> drop / keep
    draw("high", 0, y4, LL, h_high)
    draw("low", RX, y4, RW, h_low)
    y5 = y4 + h_low + g
    draw("phase2", RX, y5, RW, h_p2)
    seg(RX + RW / 2, y4 + h_low, RX + RW / 2, y5, TEAL, True, "arch3-arrow-low")
    y6 = y5 + h_p2 + lh_drop + gl
    draw("drop", RX, y6, ow, h_dk)
    draw("keep", RX + ow + 0.1, y6, ow, h_dk)
    seg(x_drop, y5 + h_p2, x_drop, y6, RED_D, True, "arch3-arrow-drop")
    seg(x_keep, y5 + h_p2, x_keep, y6, TEAL, True, "arch3-arrow-keep")
    label("drop", 0.4, y5 + h_p2 + gl / 2, x_drop - 0.44, L_DROP)
    label("safe", x_keep + 0.04, y5 + h_p2 + gl / 2, W - x_keep - 0.04, L_SAFE)
    # row 4: assemble prompt
    y7 = max(y4 + h_high, y6 + h_dk) + g
    draw("assemble", 0, y7, W, h_as)
    seg(0.3, y4 + h_high, 0.3, y7, NAVY, True, "arch3-arrow-high")
    seg(x_keep, y6 + h_dk, x_keep, y7, TEAL, True, "arch3-arrow-keep-2")
    # row 5: LLM
    y8 = y7 + h_as + g
    draw("llm", xc - LLM_W / 2, y8, LLM_W, h_llm)
    seg(xc, y7 + h_as, xc, y8, NAVY, True, "arch3-arrow-assemble")
    # row 6: answer (left) and phase 3 (right)
    y9 = y8 + h_llm + lh_llm + gl
    draw("answer", 0, y9, LL, h_ans)
    draw("phase3", RX, y9, RW, h_p3)
    seg(x_ans, y8 + h_llm, x_ans, y9, NAVY, True, "arch3-arrow-answer")
    seg(x_p3, y8 + h_llm, x_p3, y9, TEAL, True, "arch3-arrow-tool")
    label("text", 0.0, y8 + h_llm + gl / 2, x_ans - 0.04, L_TEXT)
    label("tool", x_ans + 0.05, y8 + h_llm + gl / 2, x_p3 - x_ans - 0.09, L_TOOL)
    # row 7: allow / block
    y10 = y9 + h_p3 + lh_nli + gl
    draw("allow", AL_X, y10, AL_W, h_ab)
    draw("block", BL_X, y10, BL_W, h_ab)
    seg(x_al, y9 + h_p3, x_al, y10, DARK_BLUE, True, "arch3-arrow-allow")
    seg(x_bl, y9 + h_p3, x_bl, y10, RED_D, True, "arch3-arrow-block")
    label("ge", 0.0, y9 + h_p3 + gl / 2, x_al - 0.04, L_GE)
    label("lt", x_al + 0.05, y9 + h_p3 + gl / 2, x_bl - x_al - 0.09, L_LT)
    bottom = y10 + h_ab
    prs.save(OUT)
    print(f"saved {OUT.name} | measured: {len(MEAS)} | area {W:.2f} x {H:.2f} in | plain gap {g:.3f} in | "
          f"bottom {bottom:.3f} vs {H:.3f} -> {'OVERFLOW %.3f in' % (bottom - H) if bottom > H + 0.005 else 'fits'}")


if __name__ == "__main__":
    main()
