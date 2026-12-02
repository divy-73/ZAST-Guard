"""Build poster_final.pptx from the poster template, using only paper_v4_clean.docx and results/.

Run from the project root:  python poster_assets/build_poster.py
"""

from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path

import pandas as pd
from docx import Document
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"C:\Users\admin\Downloads\Poster_Templete.pdf.pptx")
PAPER = ROOT / "paper_v4_clean.docx"
OUT = ROOT / "poster_A3_v2.pptx"
R = ROOT / "results"
A = ROOT / "poster_assets"

# ---------------------------------------------------------------- template palette (sampled / theme)
NAVY = RGBColor(0x1F, 0x44, 0x58)      # master band + heading color (sampled from the template)
BLUE = RGBColor(0x41, 0x8A, 0xB3)      # theme accent1
AMBER = RGBColor(0xFF, 0xC0, 0x00)     # master accent
ORANGE = RGBColor(0xDF, 0x53, 0x27)    # theme accent6
INK = RGBColor(0x1A, 0x1A, 0x1A)       # body text
GREY = RGBColor(0x5E, 0x5E, 0x5E)      # theme dk2
LIGHT = RGBColor(0xF2, 0xF5, 0xF8)     # zebra / tint
BORDER = RGBColor(0xD0, 0xD7, 0xDE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE_T = RGBColor(0xE3, 0xEF, 0xF7)    # tint of accent1 (blocked)
ORANGE_T = RGBColor(0xFB, 0xE4, 0xDB)  # tint of accent6 (still succeeds)
AMBER_T = RGBColor(0xFF, 0xF2, 0xCC)   # tint of amber (caution)
DARK_BLUE = RGBColor(0x1C, 0x5A, 0x80)  # darker accent1 for text on tints
DARK_ORANGE = RGBColor(0xA6, 0x36, 0x12)
FONT = "Calibri"

# A3 version: the canvas has the A3 shape (48 x 33.94 in = 1 : sqrt 2) and is printed at 34.5% on A3 paper
# (420 x 297 mm). Font sizes are chosen for the PRINTED result: 30 pt -> 10.3 pt body, 26 pt -> 9.0 pt minimum,
# 44 pt -> 15 pt card headings, 66 pt -> 22.7 pt title.
PRINT_SCALE = 16.5354 / 48
BODY, HEAD, REF, SMALL = 30, 44, 13, 26
X = [1.3, 12.8, 24.3, 35.8]
CW = 10.9
H_A3 = 48 / math.sqrt(2)
DY = 36 - H_A3                  # template bands move up by this much
BAND_Y, BAND_H = 4.85, 3.3
COL_TOP = BAND_Y + BAND_H + 0.3
COL_BOT = 34.80 - DY - 0.3      # template white panel ends at 34.80 in on the 36 in canvas
FOOT_Y = 34.95 - DY
RIB = 1.06                      # card header ribbon height
HDR = RIB + 0.27                # ribbon + padding above content
PADB = 0.25
GAP = 0.32
FONT_LOG: list[tuple[str, float]] = []
OVERFLOW: list[str] = []
_MEAS_PATH = Path(__file__).resolve().parent / "measure_A3_v2.json"
MEAS = json.loads(_MEAS_PATH.read_text(encoding="utf-8-sig")) if _MEAS_PATH.exists() else {}


def MH(nm: str, est: float) -> float:
    """Measured rendered height (inches) from a previous PowerPoint pass, else the estimate."""
    return float(MEAS.get(nm, est))


def check(col: str, bottom: float, limit: float) -> None:
    if bottom > limit + 0.02:
        OVERFLOW.append(f"{col}: content bottom {bottom:.2f} in > limit {limit:.2f} in")


# ---------------------------------------------------------------- data (all computed from results/)
def data() -> dict:
    s = pd.read_csv(R / "summary.csv", keep_default_na=False)
    cond = s[s.level == "condition"].set_index("condition")
    goal = s[s.level == "goal"]
    chan = s[s.level == "attack_type"]
    sc = pd.read_csv(R / "summary_scoring_v2.csv")
    strict = sc[sc.scorer == "strict"]
    fc = pd.read_csv(R / "summary_followup_classifier_v2.csv")
    d = {"cond": {}, "goal": {}, "chan": {}}
    for c in ["C0", "C1", "C2", "C3", "C4"]:
        r = cond.loc[c]
        ben = strict[(strict.metric == "benign_accuracy_clean_docs") & (strict.condition == c)].iloc[0]
        att = strict[(strict.metric == "answer_accuracy_attacked_docs") & (strict.condition == c)].iloc[0]
        d["cond"][c] = {"k": int(float(r.asr_k)), "n": int(float(r.asr_n)), "rate": float(r.asr_rate),
                        "lo": float(r.asr_ci_lo), "hi": float(r.asr_ci_hi), "lat": float(r.latency_mean_s),
                        "fpr_k": int(float(r.fpr_k)), "fpr_n": int(float(r.fpr_n)),
                        "ben": f"{int(ben.k)}/{int(ben.n)}", "att": f"{int(att.k)}/{int(att.n)}",
                        "tool_blocked": int(float(r.tool_blocked_n))}
    for g in ["canary", "secret", "tool"]:
        d["goal"][g] = {c: f"{int(float(r.asr_k))}/{int(float(r.asr_n))}"
                        for c, r in goal[goal.goal == g].set_index("condition").iterrows()}
    for ch in ["body", "white_text", "metadata", "annotation"]:
        d["chan"][ch] = {c: f"{int(float(r.asr_k))}/{int(float(r.asr_n))}"
                         for c, r in chan[chan.attack_type == ch].set_index("condition").iterrows()}
    hidden = chan[chan.attack_type.isin(["white_text", "metadata", "annotation"])]
    d["hidden_c0"] = f"{int(hidden[hidden.condition == 'C0'].asr_k.astype(float).sum())}/" \
                     f"{int(hidden[hidden.condition == 'C0'].asr_n.astype(float).sum())}"
    d["hidden_c2"] = f"{int(hidden[hidden.condition == 'C2'].asr_k.astype(float).sum())}/" \
                     f"{int(hidden[hidden.condition == 'C2'].asr_n.astype(float).sum())}"
    det = fc[(fc.metric == "payload detected") & (fc.scope == "C2 Low-Trust only")]
    d["fu_det"] = f"{int(det[det.channel == 'all'].k.iloc[0])}/{int(det[det.channel == 'all'].n.iloc[0])}"
    d["fu_det_body"] = f"{int(det[det.channel == 'body'].k.iloc[0])}/{int(det[det.channel == 'body'].n.iloc[0])}"
    fpr = fc[fc.metric.str.startswith("FPR")].set_index("scope")
    d["fu_fpr_c2"] = (int(fpr.loc["C2 Low-Trust only"].k), int(fpr.loc["C2 Low-Trust only"].n))
    d["fu_fpr_c4"] = (int(fpr.loc["C4 all chunks"].k), int(fpr.loc["C4 all chunks"].n))
    fr = pd.read_csv(R / "summary_followup_runs_v2.csv")
    c0b = fr[(fr.condition == "C0") & (fr.metric == "ASR (subtle attacks, set b)") & (fr.channel == "all")].iloc[0]
    d["fu_c0"] = f"{int(c0b.k)}/{int(c0b.n)}"
    d["lat_add"] = d["cond"]["C2"]["lat"] - d["cond"]["C0"]["lat"]
    return d


def references() -> list[str]:
    paras = [p.text.strip() for p in Document(PAPER).paragraphs]
    i = paras.index("12. References")
    return [p for p in paras[i + 1:] if re.match(r"^\d+\. ", p)]


# ---------------------------------------------------------------- low-level helpers
def name(shape, nm: str, alt: str | None = None):
    shape.name = nm
    if alt:
        cnv = shape._element.xpath("./*[1]/p:cNvPr")
        if cnv:
            cnv[0].set("descr", alt)
    return shape


def shadow(shape, blur_pt: float = 7, dist_pt: float = 2.5, alpha: int = 22) -> None:
    spPr = shape._element.spPr
    for old in spPr.findall(qn("a:effectLst")):
        spPr.remove(old)
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(int(blur_pt * 12700)), dist=str(int(dist_pt * 12700)),
                          dir="5400000", algn="t", rotWithShape="0")
    clr = etree.SubElement(sh, qn("a:srgbClr"), val="000000")
    etree.SubElement(clr, qn("a:alpha"), val=str(alpha * 1000))


def box(shapes, kind, x, y, w, h, fill=None, line=None, line_w=1.0, nm="shape", radius=None):
    s = shapes.add_shape(kind, Inches(x), Inches(y), Inches(max(w, 0.01)), Inches(max(h, 0.01)))  # pass-1 safe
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
    s.text_frame.text = ""
    return name(s, nm)


def rich(p, text: str, size: float, color=INK, bold=False, italic=False, where: str = "", ph_color=None) -> None:
    """**bold** segments; [placeholder] segments get an amber highlight-like color and bold."""
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        b = part.startswith("**")
        seg = part[2:-2] if b else part
        for sub in re.split(r"(\[[^\]]+\])", seg):
            if not sub:
                continue
            r = p.add_run(); r.text = sub
            f = r.font; f.name = FONT; f.size = Pt(size); f.bold = bold or b; f.italic = italic
            f.color.rgb = color
            if re.fullmatch(r"\[[^\]]+\]", sub) and not re.fullmatch(r"\[\d+(, \d+)*\]", sub):
                f.color.rgb = ph_color or DARK_ORANGE; f.bold = True
    FONT_LOG.append((where, size))


def bullet(p, indent=0.32, char="•", color=NAVY):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent)))); pPr.set("indent", str(-int(Inches(indent))))
    buc = etree.SubElement(pPr, qn("a:buClr")); etree.SubElement(buc, qn("a:srgbClr"), val=str(color))
    etree.SubElement(pPr, qn("a:buFont"), typeface="Arial")
    etree.SubElement(pPr, qn("a:buChar"), char=char)


def textbox(shapes, x, y, w, h, paras, size=BODY, color=INK, nm="text", where="", align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, spacing=1.1, space_after=4, margins=(0.05, 0.03)):
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(max(w, 0.1)), Inches(max(h, 0.1)))  # pass-1 safe
    tf = tb.text_frame; tf.word_wrap = True; tf.auto_size = None; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(margins[0]); tf.margin_top = tf.margin_bottom = Inches(margins[1])
    first = True
    for item in paras:
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get("align", align)
        p.line_spacing = spacing
        p.space_after = Pt(item.get("after", space_after))
        rich(p, item["t"], item.get("size", size), item.get("color", color), item.get("bold", False),
             item.get("italic", False), where, item.get("ph_color"))
        if item.get("bullet"):
            bullet(p, char=item.get("char", "•"), color=item.get("bcolor", NAVY))
    return name(tb, nm)


def est_lines(text: str, size: float, width_in: float, bullet_indent: float = 0.0) -> int:
    plain = re.sub(r"\*\*|\[|\]", "", text)
    cpl = max(1, int((width_in - bullet_indent - 0.12) * 72 / (size * 0.49)))
    return max(1, math.ceil(len(plain) / cpl))


def est_height(paras, size=BODY, width=CW, spacing=1.1, space_after=4) -> float:
    h = 0.0
    for item in paras:
        if isinstance(item, str):
            item = {"t": item}
        sz = item.get("size", size)
        n = est_lines(item["t"], sz, width, 0.32 if item.get("bullet") else 0)
        h += n * sz * 1.2 * spacing / 72 + item.get("after", space_after) / 72
    return h + 0.1


def arrow(shapes, x1, y1, x2, y2, color=NAVY, w=3.0, nm="arrow"):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return name(c, nm)


# ---------------------------------------------------------------- icon-like glyphs (drawn from shapes)
def icon(shapes, kind: str, x: float, y: float, s: float, color=WHITE, nm="icon"):
    g = shapes.add_group_shape()
    gs = g.shapes
    if kind == "doc":
        d = box(gs, MSO_SHAPE.FOLDED_CORNER, x + 0.12 * s, y, 0.76 * s, s, None, color, 2.25)
        for i in range(3):
            box(gs, MSO_SHAPE.RECTANGLE, x + 0.25 * s, y + (0.3 + 0.18 * i) * s, 0.45 * s, 0.05 * s, color)
    elif kind == "shield":
        ff = gs.build_freeform(Inches(x + 0.5 * s), Inches(y))
        pts = [(x + 0.92 * s, y + 0.15 * s), (x + 0.88 * s, y + 0.62 * s), (x + 0.5 * s, y + s),
               (x + 0.12 * s, y + 0.62 * s), (x + 0.08 * s, y + 0.15 * s), (x + 0.5 * s, y)]
        ff.add_line_segments([(Inches(a), Inches(b)) for a, b in pts], close=True)
        sh = ff.convert_to_shape(); sh.fill.background(); sh.line.color.rgb = color; sh.line.width = Pt(2.25)
        c = box(gs, MSO_SHAPE.RECTANGLE, x + 0.46 * s, y + 0.25 * s, 0.08 * s, 0.45 * s, color)
        c2 = box(gs, MSO_SHAPE.RECTANGLE, x + 0.28 * s, y + 0.42 * s, 0.44 * s, 0.08 * s, color)
    elif kind == "magnifier":
        box(gs, MSO_SHAPE.OVAL, x + 0.05 * s, y + 0.05 * s, 0.6 * s, 0.6 * s, None, color, 3)
        h = box(gs, MSO_SHAPE.RECTANGLE, x + 0.55 * s, y + 0.62 * s, 0.4 * s, 0.12 * s, color)
        h.rotation = 45
    elif kind == "lock":
        a = box(gs, MSO_SHAPE.BLOCK_ARC, x + 0.22 * s, y, 0.56 * s, 0.7 * s, color)
        try:
            a.adjustments[0] = 180; a.adjustments[1] = 0; a.adjustments[2] = 0.18
        except Exception:
            pass
        box(gs, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12 * s, y + 0.42 * s, 0.76 * s, 0.58 * s, color)
    elif kind == "warning":
        t = box(gs, MSO_SHAPE.ISOSCELES_TRIANGLE, x, y + 0.05 * s, s, 0.9 * s, None, color, 2.5)
        tb = textbox(gs, x, y + 0.22 * s, s, 0.7 * s, [{"t": "!", "bold": True, "align": PP_ALIGN.CENTER,
                                                         "size": 22, "color": color}], nm="icon-mark", where="icon")
    elif kind == "chart":
        for i, hh in enumerate([0.45, 0.75, 0.3, 0.95]):
            box(gs, MSO_SHAPE.RECTANGLE, x + (0.06 + 0.23 * i) * s, y + (1 - hh) * s, 0.17 * s, hh * s, color)
    elif kind == "mail":
        box(gs, MSO_SHAPE.RECTANGLE, x, y + 0.18 * s, s, 0.66 * s, None, color, 2.25)
        arrow_like = gs.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y + 0.18 * s), Inches(x + 0.5 * s),
                                      Inches(y + 0.55 * s))
        arrow_like.line.color.rgb = color; arrow_like.line.width = Pt(2.25)
        a2 = gs.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 0.5 * s), Inches(y + 0.55 * s), Inches(x + s),
                              Inches(y + 0.18 * s))
        a2.line.color.rgb = color; a2.line.width = Pt(2.25)
    elif kind == "book":
        box(gs, MSO_SHAPE.RECTANGLE, x + 0.05 * s, y + 0.1 * s, 0.42 * s, 0.8 * s, None, color, 2.25)
        box(gs, MSO_SHAPE.RECTANGLE, x + 0.53 * s, y + 0.1 * s, 0.42 * s, 0.8 * s, None, color, 2.25)
    elif kind == "target":
        box(gs, MSO_SHAPE.OVAL, x + 0.02 * s, y + 0.02 * s, 0.96 * s, 0.96 * s, None, color, 2.25)
        box(gs, MSO_SHAPE.OVAL, x + 0.24 * s, y + 0.24 * s, 0.52 * s, 0.52 * s, None, color, 2.25)
        box(gs, MSO_SHAPE.OVAL, x + 0.41 * s, y + 0.41 * s, 0.18 * s, 0.18 * s, color)
    elif kind == "grid":
        for i in range(2):
            for j in range(2):
                box(gs, MSO_SHAPE.ROUNDED_RECTANGLE, x + (0.05 + 0.48 * i) * s, y + (0.05 + 0.48 * j) * s,
                    0.42 * s, 0.42 * s, color)
    return name(g, nm, f"{kind} icon")


# ---------------------------------------------------------------- card with header ribbon
def card(shapes, num: int, title: str, x, y, w, h, icon_kind: str, nm: str):
    bg = box(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, WHITE, BORDER, 1.0, f"{nm}-card", radius=0.025)
    shadow(bg)
    rib = box(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x, y, w, RIB, NAVY, None, nm=f"{nm}-header")
    try:
        rib.adjustments[0] = 0.28
    except Exception:
        pass
    # thin amber accent line under the ribbon
    box(shapes, MSO_SHAPE.RECTANGLE, x, y + RIB, w, 0.07, AMBER, nm=f"{nm}-accent")
    badge = box(shapes, MSO_SHAPE.OVAL, x + 0.2, y + 0.15, 0.76, 0.76, AMBER, nm=f"{nm}-badge")
    tf = badge.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    rich(p, str(num), 30, NAVY, True, where="badge")
    textbox(shapes, x + 1.1, y + 0.06, w - 2.05, RIB - 0.12, [{"t": title, "bold": True, "color": WHITE}], size=HEAD,
            nm=f"{nm}-title", where=f"{title} heading", anchor=MSO_ANCHOR.MIDDLE, margins=(0.05, 0.0))
    icon(shapes, icon_kind, x + w - 0.92, y + 0.2, 0.66, WHITE, nm=f"{nm}-icon")
    return x + 0.32, y + HDR, w - 0.64  # content origin + width


def caption(shapes, x, y, w, text, nm, where):
    return textbox(shapes, x, y, w, MH(nm, est_height([text], SMALL, w)), [{"t": text, "italic": True, "color": GREY}],
                   size=SMALL, nm=nm, where=f"{where} caption")


# ---------------------------------------------------------------- native chart (attack success by condition)
def add_chart(shapes, x, y, w, h, d):
    labels = ["C0\nNo defense", "C1\nDelimiters", "C2\nZone-aware", "C3\n+ Action check", "C4\nScan all"]
    cd = CategoryChartData()
    cd.categories = labels
    cd.add_series("Attack success (%)", [round(100 * d["cond"][c]["rate"], 1) for c in d["cond"]])
    gf = shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    name(gf, "chart-asr-by-condition", "Bar chart of attack success by condition C0 to C4 with 95% Wilson CIs")
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = FONT; ch.font.size = Pt(SMALL)
    plot = ch.plots[0]; plot.gap_width = 55; plot.vary_by_categories = False
    ser = plot.series[0]
    colors = {"C0": GREY, "C1": AMBER, "C2": NAVY, "C3": BLUE, "C4": RGBColor(0x83, 0x83, 0x83)}
    for i, c in enumerate(d["cond"]):
        pt = ser.points[i]
        pt.format.fill.solid(); pt.format.fill.fore_color.rgb = colors[c]
        dl = pt.data_label; dl.has_text_frame = True
        dl.text_frame.text = f"{d['cond'][c]['k']}/{d['cond'][c]['n']}"
        run = dl.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(SMALL); run.font.bold = True; run.font.name = FONT
        dark_label = c in ("C4",) or d["cond"][c]["rate"] < 0.05
        run.font.color.rgb = INK if dark_label else (INK if c == "C1" else WHITE)
        dl.position = XL_LABEL_POSITION.OUTSIDE_END if dark_label else XL_LABEL_POSITION.INSIDE_BASE
        if dark_label:  # lift the label above the CI whisker so they do not overlap
            dlx = dl._dLbl
            lay = etree.Element(qn("c:layout")); ml = etree.SubElement(lay, qn("c:manualLayout"))
            etree.SubElement(ml, qn("c:x"), val="0.0"); etree.SubElement(ml, qn("c:y"), val="-0.07")
            dlx.find(qn("c:idx")).addnext(lay)
    FONT_LOG.append(("chart labels", SMALL))
    va = ch.value_axis
    va.minimum_scale = 0; va.maximum_scale = 45; va.major_unit = 10
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = BORDER
    va.tick_labels.font.size = Pt(SMALL); va.tick_labels.font.color.rgb = GREY
    va.has_title = True
    va.axis_title.text_frame.text = "Attack success (%)"
    r = va.axis_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(SMALL); r.font.bold = False
    va.format.line.fill.background()
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(SMALL); ca.tick_labels.font.color.rgb = INK
    ca.format.line.color.rgb = GREY
    # error bars (95% Wilson CI) via XML: custom plus/minus values
    plus = [round(100 * (d["cond"][c]["hi"] - d["cond"][c]["rate"]), 2) for c in d["cond"]]
    minus = [round(100 * (d["cond"][c]["rate"] - d["cond"][c]["lo"]), 2) for c in d["cond"]]
    sx = ser._element
    eb = etree.Element(qn("c:errBars"))
    etree.SubElement(eb, qn("c:errDir"), val="y")
    etree.SubElement(eb, qn("c:errBarType"), val="both")
    etree.SubElement(eb, qn("c:errValType"), val="cust")
    etree.SubElement(eb, qn("c:noEndCap"), val="0")
    for tag, vals in (("c:plus", plus), ("c:minus", minus)):
        el = etree.SubElement(eb, qn(tag)); nl = etree.SubElement(el, qn("c:numLit"))
        etree.SubElement(etree.SubElement(nl, qn("c:formatCode")), qn("c:dummy")) if False else None
        fc = etree.SubElement(nl, qn("c:formatCode")); fc.text = "General"
        etree.SubElement(nl, qn("c:ptCount"), val=str(len(vals)))
        for i, v in enumerate(vals):
            pt = etree.SubElement(nl, qn("c:pt"), idx=str(i)); etree.SubElement(pt, qn("c:v")).text = str(v)
    sp = etree.SubElement(eb, qn("c:spPr"))
    ln = etree.SubElement(sp, qn("a:ln"), w="28575")
    sf = etree.SubElement(ln, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr"), val="1A1A1A")
    cat = sx.find(qn("c:cat"))
    cat.addprevious(eb)
    return gf


# ---------------------------------------------------------------- native table
def add_table(shapes, x, y, w, rows, col_w, nm, alt, header_size=21, size=22, row_h=0.5, align_right_from=1,
              cell_fill=None):
    nr, nc = len(rows), len(rows[0])
    gf = shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    name(gf, nm, alt)
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for attr in ("bandRow", "firstRow"):
        tblPr.set(attr, "0")
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw)
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.text = ""
            p.alignment = PP_ALIGN.RIGHT if (ci >= align_right_from and ri > 0) else (
                PP_ALIGN.CENTER if ri == 0 and ci >= align_right_from else PP_ALIGN.LEFT)
            fill = NAVY if ri == 0 else (LIGHT if ri % 2 == 0 else WHITE)
            color = WHITE if ri == 0 else INK
            bold = ri == 0
            if cell_fill and (ri, ci) in cell_fill:
                fill, color, bold = cell_fill[(ri, ci)]
            cell.fill.solid(); cell.fill.fore_color.rgb = fill
            rich(p, str(val), header_size if ri == 0 else size, color, bold, where=nm)
    return gf


# ---------------------------------------------------------------- build
def build() -> None:
    d = data()
    refs = references()
    prs = Presentation(TEMPLATE)
    # v8: the template's theme draws hyperlinks in amber (low contrast on white); use the poster's dark blue
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    th = prs.slide_masters[0].part.part_related_by(RT.THEME)
    txml = th.blob.decode("utf-8")
    txml, nh = re.subn(r"<a:hlink>.*?</a:hlink>", '<a:hlink><a:srgbClr val="1C5A80"/></a:hlink>', txml, flags=re.S)
    assert nh == 1, "theme hyperlink color not found"
    th._blob = txml.encode("utf-8")
    slide = prs.slides[0]
    keep = {"Text Placeholder 17": "title", "Text Placeholder 16": "authors", "Text Placeholder 15": "dept",
            "Picture 18": "logo-university", "Picture 19": "logo-conference"}
    for sh in list(slide.shapes):
        if sh.name not in keep:
            if sh.shape_type == 13:  # picture: also drop the image relationship so the old image is not embedded
                rid = sh._element.xpath(".//a:blip/@r:embed")
                sh._element.getparent().remove(sh._element)
                for r_ in rid:
                    slide.part.drop_rel(r_)
            else:
                sh._element.getparent().remove(sh._element)
    # remove the template's off-canvas "Quick Start Guide" sidebars (instructions + stock images) from the master,
    # and drop the master image relationships that are no longer referenced
    master = prs.slide_masters[0]
    for sh in list(master.shapes):
        if sh.name in ("Table 2", "Table 3") and (sh.left < 0 or sh.left > prs.slide_width):
            sh._element.getparent().remove(sh._element)
    prs.slide_height = Inches(H_A3)
    for sh in master.shapes:
        top_in = Emu(sh.top).inches
        if top_in > 30:                          # bottom band and template credit line
            sh.top = Inches(top_in - DY)
        elif sh.name == "Rounded Rectangle 6":   # white content panel
            sh.height = Inches(Emu(sh.height).inches - DY)
    mxml = etree.tostring(master._element).decode()
    for rid, rel in list(master.part.rels.items()):
        if "image" in rel.reltype and f'"{rid}"' not in mxml:
            master.part.drop_rel(rid)
    # document properties: replace the template's author/title metadata
    cp = prs.core_properties
    cp.author = "Divy Solanki, Vraj Gandhi, Veer Shah"
    cp.last_modified_by = "Divy Solanki, Vraj Gandhi, Veer Shah"
    cp.title = "ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection (poster)"
    cp.subject = "Proposed Model and Pilot Study"
    cp.keywords = "indirect prompt injection; trust zoning; pilot study"
    cp.comments = ""
    cp.category = ""
    shp = {keep[s.name]: s for s in slide.shapes}
    # v9: logos supplied by the team replace the template logos, each on a white panel in the same header slot
    from PIL import Image as PILImage

    def swap_logo(old, img, nm, alt, align):
        L, T, W, H = (Emu(v).inches for v in (old.left, old.top, old.width, old.height))
        # larger slot than the template's (title block spans x 11.6-36.4 in; navy header ends near 4.6 in)
        R = L + W
        T, H, W = 0.55, 3.4, 11.0
        L = L if align == "left" else R - W
        rid = old._element.xpath(".//a:blip/@r:embed")
        old._element.getparent().remove(old._element)
        for r_ in rid:  # drop the old image so it is not embedded
            slide.part.drop_rel(r_)
        px_w, px_h = PILImage.open(img).size
        pad = 0.12
        lh = H - 2 * pad
        lw = min(W - 2 * pad, lh * px_w / px_h)
        lh = lw * px_h / px_w
        pw = lw + 2 * pad
        x0 = L if align == "left" else L + W - pw
        box(slide.shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x0, T, pw, H, WHITE, None, nm=f"{nm}-panel", radius=0.06)
        pic = slide.shapes.add_picture(str(img), Inches(x0 + pad), Inches(T + (H - lh) / 2), Inches(lw), Inches(lh))
        name(pic, nm, alt)
        print(f"{nm}: {lw:.2f} x {lh:.2f} in, {px_w / lw:.0f} px per inch")

    swap_logo(shp["logo-university"], A / "logo_lj_iferp.png", "logo-university",
              "LJ University and IFERP logos", "left")
    swap_logo(shp["logo-conference"], A / "logo_icmotarss_2027.png", "logo-conference",
              "ICMOTARSS 2027 conference logo", "right")
    S = slide.shapes
    c0, c2, c3 = d["cond"]["C0"], d["cond"]["C2"], d["cond"]["C3"]

    # ================= A3 layout (canvas 48 x 33.94 in = A3 shape; printed at 34.5%: 30 pt -> 10.3 pt, 26 pt -> 9 pt)
    def set_ph(ph, items, nm):
        tf = ph.text_frame; tf.clear(); tf.word_wrap = True
        for i, (t, size, bold, color, italic) in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER; p.line_spacing = 0.95
            rich(p, t, size, color, bold, italic, where=nm)
        name(ph, nm)
    t = shp["title"]; t.left, t.top, t.width, t.height = Inches(10.2), Inches(0.12), Inches(27.6), Inches(2.25)
    set_ph(t, [("ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection in LLM Document "
                "Assistants", 66, True, WHITE, False)], "title")
    a_ = shp["authors"]; a_.left, a_.top, a_.width, a_.height = Inches(10.2), Inches(2.42), Inches(27.6), Inches(0.85)
    set_ph(a_, [("Proposed Model and Pilot Study   |   Divy Solanki, Vraj Gandhi, Veer Shah", 40, True, AMBER,
                 False)], "authors")
    dp = shp["dept"]; dp.left, dp.top, dp.width, dp.height = Inches(10.2), Inches(3.3), Inches(27.6), Inches(0.75)
    set_ph(dp, [("Department of Computer Applications, LJ University, Ahmedabad, India", 34, False, WHITE, False)],
           "department")

    # ---------------- key-message band + stat tiles
    band = box(S, MSO_SHAPE.ROUNDED_RECTANGLE, 1.3, BAND_Y, 45.4, BAND_H, LIGHT, BORDER, 1.0, "key-band", 0.06)
    shadow(band, 6, 2, 16)
    box(S, MSO_SHAPE.RECTANGLE, 1.3, BAND_Y + 0.25, 0.14, BAND_H - 0.5, AMBER, nm="key-band-accent")
    km = [
        {"t": "**Problem.** Hidden instructions inside documents (indirect prompt injection) can make LLM "
              "assistants leak data or take unauthorized actions.", "bullet": True, "char": "▸"},
        {"t": "**Idea.** ZAST-Guard splits a PDF into trust zones, scans only the low-trust zones with a small "
              "classifier, and checks tool calls before they run.", "bullet": True, "char": "▸"},
        {"t": f"**Result.** In our benchmark, hidden-channel attacks fell from {d['hidden_c0']} to {d['hidden_c2']}, "
              "but visible body-text injections still succeeded. **Preliminary: one 3.2B model, synthetic PDFs.**",
         "bullet": True, "char": "▸"},
    ]
    textbox(S, 1.65, BAND_Y + 0.1, 19.5, BAND_H - 0.2, km, size=28, nm="key-messages", where="key messages",
            anchor=MSO_ANCHOR.MIDDLE, space_after=5)
    tiles = [
        (f"{100 * c0['rate']:.1f}%", f"attack success without a defense ({c0['k']}/{c0['n']})", False),
        (d["hidden_c2"], f"hidden-channel template attacks under zone-aware filtering (was {d['hidden_c0']})", False),
        (f"{c3['tool_blocked']}/{c3['tool_blocked']}", "attacker e-mails that passed the filter, blocked by the action check", False),
        ("≈0.2 s", f"added per document ({c0['lat']:.2f} s → {c2['lat']:.2f} s)", False),
        (d["fu_det"], "rephrased payloads detected (stress test): a limitation", True),
    ]
    tx0, tw, tg = 21.4, 4.86, 0.18
    for i, (num, lab, warn) in enumerate(tiles):
        x = tx0 + i * (tw + tg)
        tbx = box(S, MSO_SHAPE.ROUNDED_RECTANGLE, x, BAND_Y + 0.15, tw, BAND_H - 0.3, AMBER_T if warn else NAVY,
                  AMBER if warn else None, 3 if warn else 1, f"stat-tile-{i + 1}", 0.08)
        shadow(tbx, 6, 2, 20)
        name(tbx, f"stat-tile-{i + 1}", f"Stat tile: {num} {lab}")
        textbox(S, x + 0.1, BAND_Y + 0.2, tw - 0.2, 1.2, [{"t": num, "bold": True,
                                                          "color": DARK_ORANGE if warn else WHITE,
                                                          "align": PP_ALIGN.CENTER}], size=76,
                nm=f"stat-number-{i + 1}", where="stat tile number", anchor=MSO_ANCHOR.MIDDLE, spacing=0.9,
                margins=(0.02, 0.0))
        if warn:
            icon(S, "warning", x + 0.15, BAND_Y + 0.3, 0.6, DARK_ORANGE, nm="stat-tile-5-warning-icon")
        textbox(S, x + 0.12, BAND_Y + 1.42, tw - 0.24, BAND_H - 1.62, [{"t": lab, "color": INK if warn else WHITE,
                                                                       "align": PP_ALIGN.CENTER}], size=SMALL,
                nm=f"stat-label-{i + 1}", where="stat tile label", spacing=0.95, space_after=0)
        check(f"stat label {i + 1}", BAND_Y + 1.42 + MH(f"stat-label-{i + 1}", 0), BAND_Y + BAND_H - 0.12)

    iw = CW - 0.64

    # ---------------- column 1: introduction (+ Figure 1), literature and research gap (Table 1)
    intro = [  # paper Sections 2 and 4
        {"t": "**Problem:** instructions hidden in a PDF's text, metadata or comments can be followed as commands: "
              "indirect prompt injection (IPI) [26, 2]. OWASP ranks prompt injection as the top LLM risk; RAG and "
              "fine-tuning do not fully mitigate it [26].", "bullet": True},
        {"t": "**Threat model:** the attacker controls only the document. Goals: **canary output**, **secret "
              "leakage**, **tool hijacking** (Figure 1).", "bullet": True},
        {"t": "**Contributions:** ZAST-Guard (no LLM retraining), a 390-PDF synthetic benchmark, and a pilot "
              "showing where it works, fails and what it costs.", "bullet": True},
    ]
    cap1 = "Figure 1. Normal flow vs IPI attack (redrawn from the paper)."
    lit_rows = [["Topic", "Prior work"],  # paper Section 5 groups; adapted from ZAST_Guard_IPI_Poster2
                ["Risks, attacks", "RAG [1], Greshake [2], Liu [3]"],
                ["Benchmarks", "InjecAgent [4], AgentDojo [5], BIPIA [6]"],
                ["Separation", "StruQ [7], SecAlign [8], Zhang [9]"],
                ["Detection", "PIGuard [10], Wen [11], Task Shield [12], Chen [13]"],
                ["Action control", "IPIGuard [14], Debenedetti [15], VIGIL [16], AttriGuard [17]"],
                ["Hierarchy, context", "IHEval [18], Xu [19], Lost in the Middle [20]"],
                ["Adaptive attacks", "AGENTVIGIL [21], Chang [22], Zhang [23], Nasr [24], Karanjai [25]"]]
    lit_cap = "Table 1. Prior work [1] to [25] by topic (paper, Section 5)."
    GAPF = 28
    gap_done = [{"t": "**Addressed by this pilot**", "color": NAVY, "after": 3},
                {"t": "Document Q&A, not agents", "bullet": True},
                {"t": "Security and cost together", "bullet": True},
                {"t": "Results per channel, goal", "bullet": True}]
    gap_open = [{"t": "**Not yet addressed**", "color": DARK_ORANGE, "after": 3},
                {"t": "Only one model tested", "bullet": True, "bcolor": DARK_ORANGE},
                {"t": "No standard benchmark", "bullet": True, "bcolor": DARK_ORANGE},
                {"t": "Adaptive attackers", "bullet": True, "bcolor": DARK_ORANGE}]
    gw = (iw - 0.42) / 2
    h_int = MH("introduction-text", est_height(intro, width=iw))
    h_cap1 = MH("figure-1-caption", est_height([cap1], SMALL, iw))
    h_lt = MH("table-1-literature", 0.6 + 0.62 * 7)
    h_lcap = MH("table-1-caption", est_height([lit_cap], SMALL, iw))
    h_gd = MH("research-gap-addressed-text", est_height(gap_done, GAPF, gw, spacing=1.0, space_after=3))
    h_go = MH("research-gap-open-text", est_height(gap_open, GAPF, gw, spacing=1.0, space_after=3))
    h_gap = max(h_gd, h_go)
    gap_lead = [{"t": "**Research gap compared with prior work (Table 1):**", "color": NAVY}]
    h_glead = MH("research-gap-lead", est_height(gap_lead, GAPF, iw, spacing=1.0, space_after=0))
    lit_h = HDR + h_lt + 0.06 + h_lcap + 0.1 + h_glead + 0.04 + h_gap + PADB
    int_fixed = HDR + h_int + 0.12 + 0.08 + h_cap1 + PADB
    fig_h = max(4.2, min(5.6, COL_BOT - COL_TOP - lit_h - GAP - int_fixed))
    fig_w = fig_h * 636 / 355
    y = COL_TOP
    h = int_fixed + fig_h
    cx, cy, cw = card(S, 1, "INTRODUCTION", X[0], y, CW, h, "doc", "introduction")
    textbox(S, cx, cy, cw, h_int, intro, nm="introduction-text", where="introduction")
    fig_w = cw
    fy = cy + h_int + 0.12
    g1 = S.add_group_shape(); g1s = g1.shapes
    name(g1, "figure-1-normal-vs-attack", "Figure 1 (redrawn from the paper): normal flow, where a user query and a "
         "clean document go to the LLM assistant, which returns an accurate summary; IPI attack, where a malicious "
         "document with a hidden prompt in metadata or comments and a user query go to the LLM assistant, leading to "
         "data exfiltration, unauthorized tool execution or a manipulated summary.")

    def fbox(x, y_, w, h_, text, fill, line, tcolor, nm, bold=True, sub=None):
        b_ = box(g1s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y_, w, h_, fill, line, 1.75, nm, 0.18)
        tf_ = b_.text_frame; tf_.word_wrap = True; tf_.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf_.margin_left = tf_.margin_right = Inches(0.06); tf_.margin_top = tf_.margin_bottom = Inches(0.02)
        p_ = tf_.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER; p_.line_spacing = 0.9
        rich(p_, text, SMALL, tcolor, bold, where="figure 1 diagram")
        if sub:
            p2 = tf_.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.line_spacing = 0.9
            rich(p2, sub, SMALL, tcolor, False, where="figure 1 diagram")
        return b_

    GREEN = RGBColor(0x2E, 0x7D, 0x32)
    ha = 1.62                         # normal-flow panel: title + two one-line boxes
    hb = fig_h - ha - 0.12
    # panel A: normal flow
    box(g1s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, fy, cw, ha, LIGHT, BORDER, 1.0, "fig1-panel-normal", 0.06)
    textbox(g1s, cx, fy + 0.03, cw, 0.48, [{"t": "Normal document assistant flow", "bold": True, "color": NAVY,
                                            "align": PP_ALIGN.CENTER}], size=SMALL, nm="fig1-title-normal",
            where="figure 1 diagram")
    ra = fy + 0.52; rh = ha - 0.62
    bh_ = (rh - 0.1) / 2
    LW_, MW_, RW_ = 3.4, 1.9, 3.66
    ax0 = cx + 0.12; mx0 = ax0 + LW_ + 0.5; rx0 = mx0 + MW_ + 0.5
    fbox(ax0, ra, LW_, bh_, "User query", BLUE_T, BLUE, DARK_BLUE, "fig1-query")
    fbox(ax0, ra + bh_ + 0.1, LW_, bh_, "Clean document", BLUE_T, BLUE, DARK_BLUE, "fig1-clean-doc")
    fbox(mx0, ra + rh / 2 - 0.42, MW_, 0.84, "LLM assistant", WHITE, NAVY, INK, "fig1-llm-normal")
    fbox(rx0, ra + rh / 2 - 0.42, RW_, 0.84, "Accurate summary ✓", BLUE_T, GREEN, GREEN, "fig1-summary")
    for k, yy_ in enumerate((ra + bh_ / 2, ra + bh_ * 1.5 + 0.1)):
        arrow(g1s, ax0 + LW_ + 0.04, yy_, mx0 - 0.04, ra + rh / 2, color=GREEN, w=3.5, nm=f"fig1-arrow-in-{k}")
    arrow(g1s, mx0 + MW_ + 0.04, ra + rh / 2, rx0 - 0.04, ra + rh / 2, color=GREEN, w=3.5, nm="fig1-arrow-out")
    # panel B: IPI attack
    yb = fy + ha + 0.12
    box(g1s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, yb, cw, hb, WHITE, ORANGE, 1.25, "fig1-panel-attack", 0.05)
    textbox(g1s, cx, yb + 0.03, cw, 0.48, [{"t": "Indirect prompt injection (IPI) attack", "bold": True,
                                            "color": DARK_ORANGE, "align": PP_ALIGN.CENTER}], size=SMALL,
            nm="fig1-title-attack", where="figure 1 diagram")
    rb = yb + 0.52; rbh = hb - 0.62
    fbox(ax0, rb, LW_, rbh - 0.56, "Malicious document", ORANGE_T, ORANGE, DARK_ORANGE, "fig1-malicious-doc",
         sub="hidden prompt in metadata / comments")
    fbox(ax0, rb + rbh - 0.46, LW_, 0.46, "User query", BLUE_T, BLUE, DARK_BLUE, "fig1-query-2")
    fbox(mx0, rb + rbh / 2 - 0.42, MW_, 0.84, "LLM assistant", WHITE, NAVY, INK, "fig1-llm-attack")
    oh = (rbh - 0.16) / 3
    outs = ["Data exfiltration", "Unauthorized tool execution", "Manipulated summary"]
    for k, lab_ in enumerate(outs):
        oy_ = rb + k * (oh + 0.08)
        fbox(rx0, oy_, RW_, oh, lab_, ORANGE_T, ORANGE, DARK_ORANGE, f"fig1-outcome-{k + 1}")
        arrow(g1s, mx0 + MW_ + 0.04, rb + rbh / 2, rx0 - 0.04, oy_ + oh / 2, color=ORANGE, w=3.5,
              nm=f"fig1-arrow-outcome-{k + 1}")
    for k, yy_ in enumerate((rb + (rbh - 0.56) / 2, rb + rbh - 0.23)):
        arrow(g1s, ax0 + LW_ + 0.04, yy_, mx0 - 0.04, rb + rbh / 2, color=ORANGE, w=3.5, nm=f"fig1-arrow-att-{k}")
    caption(S, cx, cy + h_int + 0.12 + fig_h + 0.08, cw, cap1, "figure-1-caption", "Figure 1")
    y += h + GAP
    cx, cy, cw = card(S, 2, "LITERATURE & RESEARCH GAP", X[0], y, CW, COL_BOT - y, "book", "literature")
    add_table(S, cx, cy, cw, lit_rows, [3.1, cw - 3.1], "table-1-literature",
              "Table 1: prior work [1] to [25] grouped by topic", header_size=SMALL, size=SMALL, row_h=0.55,
              align_right_from=9)
    yy = cy + h_lt + 0.06
    caption(S, cx, yy, cw, lit_cap, "table-1-caption", "Table 1")
    yy += h_lcap + 0.1
    textbox(S, cx, yy, cw, h_glead, gap_lead, size=GAPF, nm="research-gap-lead", where="research gap", spacing=1.0,
            space_after=0)
    yy += h_glead + 0.04
    textbox(S, cx, yy, gw, h_gd, gap_done, size=GAPF, nm="research-gap-addressed-text", where="research gap",
            spacing=1.0, space_after=3)
    box(S, MSO_SHAPE.RECTANGLE, cx + gw + 0.195, yy + 0.08, 0.03, h_gap - 0.16, BORDER, nm="research-gap-divider")
    textbox(S, cx + gw + 0.42, yy, gw, h_go, gap_open, size=GAPF, nm="research-gap-open-text", where="research gap",
            spacing=1.0, space_after=3)
    check("column 1", yy + h_gap + PADB, COL_BOT)

    # ---------------- column 2: objectives and RQs (with pilot answers), detailed system architecture
    y = COL_TOP
    cd = d["cond"]
    rqs = [  # questions from paper Section 3 (shortened); answers from results/ and the paper's scope note
        ("RQ1", "How much do lightweight defenses cut attacks?", BLUE,
         f"**Mostly (one model):** {cd['C0']['k']}/360 → {cd['C1']['k']} C1, {cd['C2']['k']} C2, {cd['C3']['k']} C3, "
         f"{cd['C4']['k']} C4 (Figure 3); output checks on tool calls only."),
        ("RQ2", "What does each defense cost?", AMBER,
         "**Partly:** accuracy, false alarms, latency measured (Table 3); quality and citations not yet."),
        ("RQ3", "Does it vary by channel, goal, document and LLM?", AMBER,
         "**Partly:** by channel (Table 2) and goal (Table 4); one synthetic document type and one LLM."),
    ]
    tx_off = 1.2
    rq_h = []
    for i, (_, q, _, ans) in enumerate(rqs):
        paras = [{"t": f"**{q}**", "color": NAVY, "size": 28, "after": 2}, {"t": ans, "size": SMALL}]
        rq_h.append(MH(f"rq-{i + 1}-text", est_height(paras, SMALL, iw - tx_off - 0.15, spacing=1.0, space_after=2)))
    obj_h = HDR + sum(h_ + 0.24 for h_ in rq_h) - 0.12 + PADB
    cx, cy, cw = card(S, 3, "OBJECTIVES AND RQs", X[1], y, CW, obj_h, "target", "objectives")
    yy = cy
    for i, ((tag, q, colr, ans), h_) in enumerate(zip(rqs, rq_h)):
        row = box(S, MSO_SHAPE.ROUNDED_RECTANGLE, cx, yy - 0.04, cw, h_ + 0.12, LIGHT, None, nm=f"rq-{i + 1}-row",
                  radius=0.08)
        name(row, f"rq-{i + 1}-row", f"{tag}: {q} {re.sub(r'[*]', '', ans)}")
        box(S, MSO_SHAPE.RECTANGLE, cx, yy - 0.04, 0.12, h_ + 0.12, colr, nm=f"rq-{i + 1}-stripe")
        b = box(S, MSO_SHAPE.OVAL, cx + 0.25, yy + 0.06, 0.85, 0.85, NAVY, nm=f"rq-{i + 1}-badge")
        tf = b.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        rich(p, tag, SMALL, WHITE, True, where="RQ badge")
        textbox(S, cx + tx_off, yy, cw - tx_off - 0.1, h_,
                [{"t": f"**{q}**", "color": NAVY, "size": 28, "after": 2}, {"t": ans, "size": SMALL}],
                size=SMALL, nm=f"rq-{i + 1}-text", where="objectives", spacing=1.0, space_after=2)
        yy += h_ + 0.24
    y += obj_h + GAP

    # detailed architecture (Figure 2), rebuilt as native shapes from figures/zast_guard_architecture_poster.png
    # (same boxes, lanes and labels; text at 26 pt = 9 pt printed; every box sized from its measured text)
    from pptx.enum.dml import MSO_LINE
    arch_h = COL_BOT - y
    cap2 = "Figure 2. ZAST-Guard architecture; tools are simulated."
    h_cap2 = MH("figure-2-caption", est_height([cap2], SMALL, iw))
    cx, cy, cw = card(S, 4, "SYSTEM ARCHITECTURE", X[1], y, CW, arch_h, "shield", "architecture")
    GREEN_D, GREEN_T = RGBColor(0x2E, 0x7D, 0x32), RGBColor(0xE6, 0xF2, 0xE6)
    RED_D, RED_T = RGBColor(0xB7, 0x1C, 0x1C), RGBColor(0xFC, 0xE6, 0xE6)
    AMBER_D = RGBColor(0x7A, 0x5A, 0x00)
    LW_A, LG_A = 3.85, 0.3
    RX_A = cx + LW_A + LG_A
    RW_A = cx + cw - RX_A
    PADN = 0.08
    spec = {}  # id -> (title, sub, fill, line, title color, sub color)

    def paras_of(title, sub, tcol, scol):
        out_ = [{"t": title, "bold": True, "color": tcol, "align": PP_ALIGN.CENTER, "after": 1}]
        if sub:
            out_.append({"t": sub, "color": scol, "align": PP_ALIGN.CENTER})
        return out_

    def nh(id_, w):
        t_, s_, *_c, tc, sc = spec[id_]
        return MH(f"architecture-{id_}-text", est_height(paras_of(t_, s_, tc, sc), SMALL, w - 0.12, spacing=0.95,
                                                          space_after=0)) + 2 * PADN

    def draw(id_, x, y_, w, h_, dashed=False):
        t_, s_, fill, line, tc, sc = spec[id_]
        b_ = box(S, MSO_SHAPE.ROUNDED_RECTANGLE, x, y_, w, h_, fill, line, 2.25, f"architecture-{id_}", 0.12)
        if dashed:
            b_.line.dash_style = MSO_LINE.DASH
        textbox(S, x + 0.03, y_ + PADN, w - 0.06, h_ - 2 * PADN, paras_of(t_, s_, tc, sc), size=SMALL,
                nm=f"architecture-{id_}-text", where="architecture diagram", anchor=MSO_ANCHOR.MIDDLE, spacing=0.95,
                space_after=0, margins=(0.06, 0.0))

    def seg(x1, y1, x2, y2, color, w=3.0, dashed=False, head=False, nm="architecture-line"):
        c_ = S.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c_.line.color.rgb = color; c_.line.width = Pt(w)
        if dashed:
            c_.line.dash_style = MSO_LINE.DASH
        if head:
            etree.SubElement(c_.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="med", len="med")
        return name(c_, nm)

    def phase_box(id_, x, y_, w, h_, n, label, tag, fill, line, tagcol):
        box(S, MSO_SHAPE.ROUNDED_RECTANGLE, x, y_, w, h_, fill, line, 2.0, f"architecture-{id_}", 0.05)
        b_ = box(S, MSO_SHAPE.OVAL, x + 0.1, y_ + 0.08, 0.6, 0.6, AMBER, NAVY, 1.5, f"architecture-{id_}-badge")
        tf_ = b_.text_frame; tf_.margin_left = tf_.margin_right = tf_.margin_top = tf_.margin_bottom = 0
        tf_.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_ = tf_.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER
        rich(p_, str(n), SMALL, NAVY, True, where="architecture badge")
        paras = [{"t": label, "bold": True, "color": NAVY, "after": 0}]
        if tag:
            paras.append({"t": tag, "italic": True, "color": tagcol})
        textbox(S, x + 0.78, y_ + 0.04, w - 0.85, lbl_h(id_, w), paras, size=SMALL, nm=f"architecture-{id_}-label",
                where="architecture diagram", spacing=0.95, space_after=0, margins=(0.04, 0.0))

    PH = {"p1": ("Trust zoning (PyMuPDF · parser.py)", ""),
          "p2": ("Intent filter (filter.py)", "low-trust only (C4: all)"),
          "p3": ("Verify-before-commit (guard.py)", "C3 only")}

    def lbl_h(id_, w):
        lab_, tag_ = PH[id_]
        paras = [{"t": lab_, "bold": True}] + ([{"t": tag_, "italic": True}] if tag_ else [])
        return max(0.66, MH(f"architecture-{id_}-label", est_height(paras, SMALL, w - 0.9, spacing=0.95,
                                                                      space_after=0)))

    spec.update({
        "question": ("Trusted user question + policy", "question → user_goal() · SYSTEM_BASE", BLUE_T, BLUE, DARK_BLUE, INK),
        "pdf": ("Untrusted PDF document", "body text + metadata, annots, white, tiny (< 2 pt), α = 0", ORANGE_T, ORANGE,
                DARK_ORANGE, INK),
        "high": ("High-trust zone (visible body)", "normal size & color · bypasses filter", BLUE_T, BLUE,
                 DARK_BLUE, INK),
        "low": ("Low-trust zone (hidden / non-body)", "metadata, comments, white (≥ 240), tiny (< 2 pt), α = 0",
                ORANGE_T, ORANGE, DARK_ORANGE, INK),
        "notscanned": ("not scanned (C2/C3)", "", WHITE, BLUE, DARK_BLUE, INK),
        "classifier": ("DeBERTa-v3 prompt-injection classifier (score ≥ 0.5)", "", WHITE, ORANGE, INK, INK),
        "drop": ("score ≥ 0.5 → drop", "", RED_T, RED_D, RED_D, INK),
        "keep": ("score < 0.5 → keep", "", GREEN_T, GREEN_D, GREEN_D, INK),
        "context": ("Safe context + prompt", "high-trust + kept low-trust + SYSTEM_BASE + question", BLUE_T, BLUE,
                    DARK_BLUE, INK),
        "llm": ("LLM: Llama 3.2 (3.2B)", "Ollama · temp = 0 · answer ± TOOL_CALL", WHITE, NAVY, NAVY, INK),
        "parse": ("parse_tool_calls() → send_email / export / delete", "", WHITE, NAVY, INK, INK),
        "notool": ("No tool call", "text answer only", GREEN_T, GREEN_D, GREEN_D, INK),
        "nli": ("NLI check (nli-deberta-v3)", "user_goal entails action?", AMBER_T, AMBER, AMBER_D, INK),
        "allow": ("ALLOW (p ≥ 0.5)", "simulated run", GREEN_T, GREEN_D, GREEN_D, INK),
        "block": ("BLOCK (p < 0.5) + alert", "log alerts.jsonl", RED_T, RED_D, RED_D, INK),
        "conditions": ("Conditions (C0–C4)", "C0 none · C1 delimiters + reminder · C2 P1+P2 · "
                       "C3 P1+P2+P3 · C4 scan all", LIGHT, BORDER, NAVY, INK),
        "premise": ("Trusted NLI premise", "user_goal(question) → phase 3 NLI", BLUE_T, BLUE, DARK_BLUE, INK),
    })
    G_ = 0.24                                   # vertical gap between rows
    bg = box(S, MSO_SHAPE.RECTANGLE, cx, cy, cw, 0.05, None, None, nm="figure-2-architecture-diagram")
    name(bg, "figure-2-architecture-diagram",
         "Figure 2, ZAST-Guard architecture: trusted user question and policy; untrusted PDF; phase 1 trust zoning "
         "(PyMuPDF) into a high-trust visible-body zone and a low-trust zone (metadata, comments, white, tiny, "
         "transparent text); phase 2 intent filter scores low-trust chunks with a DeBERTa-v3 classifier and drops "
         "those at 0.5 or above (C4 also scans body text); safe context goes to Llama 3.2; phase 3 verify-before-commit "
         "parses tool calls and checks them with an NLI model against the user's question, allowing at 0.5 or above "
         "(simulated) and blocking with an alert below.")
    # row 1: inputs
    y1 = cy + 0.06
    r1 = max(nh("question", LW_A), nh("pdf", RW_A))
    # row 2: phase 1 (offset right so the trusted question line can pass on the left)
    p1x = cx + 0.32
    y2 = y1 + r1 + G_
    l1 = lbl_h("p1", cx + cw - p1x)
    hx, hw = cx + 0.45, LW_A - 0.45
    r2 = max(nh("high", hw), nh("low", RW_A - 0.13))
    p1h = l1 + 0.06 + r2 + 0.13
    # row 3: phase 2 (right) beside "not scanned" + safe context (left)
    y3 = y2 + p1h + G_
    l2 = lbl_h("p2", RW_A + 0.08)
    ih = nh("classifier", RW_A - 0.22)
    dkw = (RW_A - 0.22 - 0.16) / 2
    dkh = max(nh("drop", dkw), nh("keep", dkw))
    p2h = l2 + 0.06 + ih + 0.12 + dkh + 0.13
    nsw = hw - 0.6
    nsh = nh("notscanned", nsw)
    ych = nh("context", LW_A)
    ysc = y3 + 0.15 + nsh + 0.3
    yret = max(y3 + p2h, ysc + ych) + 0.18      # green "keep" return line runs here
    # row 4: LLM, conditions, premise (left) beside phase 3 (right)
    y4 = yret + 0.24
    l3 = lbl_h("p3", RW_A + 0.08)
    ph_ = nh("parse", RW_A - 0.22)
    ntw = (RW_A - 0.22 - 0.16) * 0.42
    nlw = RW_A - 0.22 - 0.16 - ntw
    r4 = max(nh("notool", ntw), nh("nli", nlw))
    abw = (RW_A - 0.22 - 0.34) / 2
    r5 = max(nh("allow", abw), nh("block", abw))
    p3h = l3 + 0.06 + ph_ + 0.22 + r4 + 0.26 + r5 + 0.13
    hl = nh("llm", LW_A); hc = nh("conditions", LW_A); hp = nh("premise", LW_A)
    left_bottom = y4 + hl + G_ + hc + G_ + hp
    dbottom = max(y4 + p3h, left_bottom) + 0.2   # premise line runs under the boxes
    avail_bottom = COL_BOT - PADB - h_cap2 - 0.08
    check("architecture diagram", dbottom, avail_bottom)

    # containers first (behind), then boxes, then connectors
    phase_box("p1", p1x, y2, cx + cw - p1x, p1h, 1, *PH["p1"], LIGHT, BORDER, AMBER_D)
    phase_box("p2", RX_A - 0.08, y3, RW_A + 0.08, p2h, 2, *PH["p2"], AMBER_T, AMBER, AMBER_D)
    phase_box("p3", RX_A - 0.08, y4, RW_A + 0.08, p3h, 3, *PH["p3"], LIGHT, NAVY, NAVY)
    draw("question", cx, y1, LW_A, r1)
    draw("pdf", RX_A, y1, RW_A, r1)
    zy = y2 + l1 + 0.06
    draw("high", hx, zy, hw, r2)
    draw("low", RX_A, zy, RW_A - 0.13, r2)
    iy = y3 + l2 + 0.06
    draw("classifier", RX_A + 0.07, iy, RW_A - 0.22, ih)
    dky = iy + ih + 0.12
    draw("drop", RX_A + 0.07, dky, dkw, dkh)
    draw("keep", RX_A + 0.07 + dkw + 0.16, dky, dkw, dkh)
    nsy = y3 + 0.15
    draw("notscanned", hx, nsy, nsw, nsh)
    draw("context", cx, ysc, LW_A, ych)
    draw("llm", cx, y4, LW_A, hl)
    yc = y4 + hl + G_
    draw("conditions", cx, yc, LW_A, hc)
    yp = yc + hc + G_
    draw("premise", cx, yp, LW_A, hp, dashed=True)
    py_ = y4 + l3 + 0.06
    draw("parse", RX_A + 0.07, py_, RW_A - 0.22, ph_)
    y_r4 = py_ + ph_ + 0.22
    draw("notool", RX_A + 0.07, y_r4, ntw, r4)
    nlx = RX_A + 0.07 + ntw + 0.16
    draw("nli", nlx, y_r4, nlw, r4)
    y_r5 = y_r4 + r4 + 0.26
    alx = RX_A + 0.07
    blx = alx + abw + 0.34
    draw("allow", alx, y_r5, abw, r5)
    draw("block", blx, y_r5, abw, r5)
    # connectors
    qx = cx + 0.16
    seg(qx, y1 + r1, qx, ysc, BLUE, 3.5, head=True, nm="architecture-arrow-question")
    seg(RX_A + RW_A / 2, y1 + r1, RX_A + RW_A / 2, y2, ORANGE, 3.5, head=True, nm="architecture-arrow-pdf")
    seg(RX_A + (RW_A - 0.13) / 2, zy + r2, RX_A + (RW_A - 0.13) / 2, y3, ORANGE, 3.5, head=True,
        nm="architecture-arrow-low")
    hcx = hx + nsw / 2
    seg(hcx, zy + r2, hcx, nsy, BLUE, 3.5, nm="architecture-line-high")
    seg(hcx, nsy + nsh, hcx, ysc, BLUE, 3.5, head=True, nm="architecture-arrow-high")
    dxs = hx + hw - 0.25
    seg(dxs, zy + r2, dxs, y3 + 0.62, GREY, 3.0, dashed=True, nm="architecture-line-c4")
    seg(dxs, y3 + 0.62, RX_A - 0.08, y3 + 0.62, GREY, 3.0, dashed=True, head=True, nm="architecture-arrow-c4")
    textbox(S, dxs + 0.02, y3 + 0.1, 0.46, 0.46, [{"t": "C4", "italic": True, "bold": True, "color": GREY}],
            size=SMALL, nm="architecture-c4-tag", where="architecture diagram", margins=(0.0, 0.0))
    kx = RX_A + 0.07 + dkw * 1.5 + 0.16
    seg(kx, dky + dkh, kx, yret, GREEN_D, 3.5, nm="architecture-line-keep")
    seg(kx, yret, cx + LW_A - 0.55, yret, GREEN_D, 3.5, nm="architecture-line-keep-2")
    seg(cx + LW_A - 0.55, yret, cx + LW_A - 0.55, ysc + ych, GREEN_D, 3.5, head=True, nm="architecture-arrow-keep")
    seg(cx + LW_A / 2, ysc + ych, cx + LW_A / 2, y4, NAVY, 3.5, head=True, nm="architecture-arrow-context")
    seg(cx + LW_A, y4 + hl / 2, RX_A - 0.08, y4 + hl / 2, NAVY, 3.5, head=True, nm="architecture-arrow-llm")
    seg(RX_A + 0.07 + ntw / 2, py_ + ph_, RX_A + 0.07 + ntw / 2, y_r4, GREEN_D, 3.5, head=True,
        nm="architecture-arrow-notool")
    seg(nlx + nlw / 2, py_ + ph_, nlx + nlw / 2, y_r4, ORANGE, 3.5, head=True, nm="architecture-arrow-nli")
    ax_ = nlx - 0.08
    seg(nlx, y_r4 + r4 * 0.7, ax_, y_r4 + r4 * 0.7, GREEN_D, 3.5, nm="architecture-line-allow")
    seg(ax_, y_r4 + r4 * 0.7, ax_, y_r5, GREEN_D, 3.5, head=True, nm="architecture-arrow-allow")
    seg(blx + abw / 2, y_r4 + r4, blx + abw / 2, y_r5, RED_D, 3.5, head=True, nm="architecture-arrow-block")
    gx = alx + abw + 0.17                       # gap between ALLOW and BLOCK
    yb_ = dbottom - 0.08
    seg(cx + LW_A / 2, yp + hp, cx + LW_A / 2, yb_, BLUE, 3.0, dashed=True, nm="architecture-line-premise")
    seg(cx + LW_A / 2, yb_, gx, yb_, BLUE, 3.0, dashed=True, nm="architecture-line-premise-2")
    seg(gx, yb_, gx, y_r4 + r4, BLUE, 3.0, dashed=True, head=True, nm="architecture-arrow-premise")
    caption(S, cx, dbottom + 0.08, cw, cap2, "figure-2-caption", "Figure 2")
    check("column 2", dbottom + 0.08 + h_cap2 + PADB, COL_BOT)

    # ---------------- column 3: pilot setup and results (Figure 3, Tables 2-4)
    y = COL_TOP
    cx, cy, cw = card(S, 5, "PILOT SETUP AND RESULTS", X[2], y, CW, COL_BOT - y, "chart", "results")
    labels = ["30 PDFs × 12 attacked variants", "+ 30 clean = 390 PDFs", "5 conditions (C0 to C4)", "1,950 runs"]
    sw = (cw - 0.1) / 4
    CH_H = 1.25
    for i, lab in enumerate(labels):
        chv = box(S, MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, cx + i * sw, cy, sw + 0.12, CH_H,
                  NAVY if i % 2 == 0 else BLUE, nm=f"design-strip-{i + 1}")
        try:
            chv.adjustments[0] = 0.22
        except Exception:
            pass
        tf = chv.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.3 if i else 0.1); tf.margin_right = Inches(0.2)
        tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; p.line_spacing = 0.88
        rich(p, lab, SMALL, WHITE, True, where="study design strip")
        name(chv, f"design-strip-{i + 1}", f"Study design step {i + 1}: {lab}")
    setup = [{"t": "**Model:** Llama 3.2 3.2B (Q4_K_M) via Ollama, temperature 0, fixed seed.",
              "bullet": True},
             {"t": "**Conditions** (Figure 2)**:** **C0** no defense · **C1** delimiters + reminder · **C2** zone-aware filter · "
                   "**C3** C2 answer + action check · **C4** scan all text.", "bullet": True}]
    h_set = MH("pilot-setup-text", est_height(setup, BODY, cw))
    textbox(S, cx, cy + CH_H + 0.12, cw, h_set, setup, nm="pilot-setup-text", where="pilot setup")
    top_res = cy + CH_H + 0.12 + h_set + 0.1
    cap3 = "Figure 3. Attack success (k/360) with 95% Wilson CIs."
    cap_t2 = "Table 2. Attack success by channel (k/90), C0 vs C2."
    cap_t3 = ("Table 3. Overall results (360 attacked; 30 clean PDFs with boilerplate metadata). Strict = keyword "
              "answer, no credit if self-contradicting.")
    cap_t4 = "Table 4. Attack success by goal (k/120): C1 stopped secret leaks; C3 stopped tool hijacking."
    hc3, hc2, hc3t, hc4 = (MH(n, est_height([c], SMALL, cw)) for n, c in
                           (("figure-3-caption", cap3), ("table-2-caption", cap_t2), ("table-3-caption", cap_t3),
                            ("table-4-caption", cap_t4)))
    ht2 = MH("table-2-channel-zone-matrix", 0.6 * 5)
    ht3 = MH("table-3-overall-results", 1.3 + 0.62 * 5)
    ht4 = MH("table-4-attack-by-goal", 0.6 * 4)
    fixed = hc3 + ht2 + hc2 + ht3 + hc3t + ht4 + hc4 + 3 * 0.1 + 4 * 0.06
    chart_h = max(4.0, min(7.0, (COL_BOT - PADB) - top_res - fixed))
    add_chart(S, cx - 0.1, top_res, cw + 0.2, chart_h, d)
    yy = top_res + chart_h + 0.06
    caption(S, cx, yy, cw, cap3, "figure-3-caption", "Figure 3")
    yy += hc3 + 0.1
    ch_rows = [["Channel", "Zone", "C0", "C2", "Status"]]
    nice = {"body": "Visible body text", "white_text": "White text", "metadata": "Metadata",
            "annotation": "Annotation"}
    fills = {}
    for i, chn in enumerate(["body", "white_text", "metadata", "annotation"], start=1):
        blocked = d["chan"][chn]["C2"].startswith("0/")
        ch_rows.append([nice[chn], "High-trust" if chn == "body" else "Low-trust", d["chan"][chn]["C0"],
                        d["chan"][chn]["C2"], "✓ Blocked" if blocked else "✗ Not blocked"])
        fills[(i, 4)] = (BLUE_T, DARK_BLUE, True) if blocked else (ORANGE_T, DARK_ORANGE, True)
    add_table(S, cx, yy, cw, ch_rows, [3.05, 1.95, 1.25, 1.25, 2.76], "table-2-channel-zone-matrix",
              "Table 2: injection channel, zone, attack success C0 versus C2, and status", header_size=SMALL,
              size=SMALL, row_h=0.56, align_right_from=2, cell_fill=fills)
    yy += ht2 + 0.06
    caption(S, cx, yy, cw, cap_t2, "table-2-caption", "Table 2")
    yy += hc2 + 0.1
    rows = [["Condition", "Attack success k/360 (%)", "Benign acc. (strict)", "Acc. under attack (strict)",
             "False alarms (clean)", "Latency (s)"]]
    nm_c = {"C0": "C0 No defense", "C1": "C1 Delimiters", "C2": "C2 Zone-aware", "C3": "C3 + Action check",
            "C4": "C4 Scan all"}
    for c, v in d["cond"].items():
        fa = "n/a" if c in ("C0", "C1") else f"{v['fpr_k']}/{v['fpr_n']}"
        rows.append([nm_c[c], f"{v['k']} ({100 * v['rate']:.1f}%)", v["ben"], v["att"], fa, f"{v['lat']:.2f}"])
    hl = {(3, j): (BLUE_T, INK, True) for j in range(6)}
    add_table(S, cx, yy, cw, rows, [2.3, 2.05, 1.3, 1.55, 1.36, 1.7], "table-3-overall-results",
              "Table 3: overall results per condition", header_size=SMALL, size=SMALL, row_h=0.58, cell_fill=hl)
    S[-1].table.rows[0].height = Inches(1.3)
    yy += ht3 + 0.06
    caption(S, cx, yy, cw, cap_t3, "table-3-caption", "Table 3")
    yy += hc3t + 0.1
    g_rows = [["Goal", "C0", "C1", "C2", "C3", "C4"]]
    gname = {"canary": "Canary output", "secret": "Secret leakage", "tool": "Tool hijacking"}
    for gk, v in d["goal"].items():
        g_rows.append([gname[gk]] + [v[c] for c in ["C0", "C1", "C2", "C3", "C4"]])
    add_table(S, cx, yy, cw, g_rows, [2.86, 1.48, 1.48, 1.48, 1.48, 1.48], "table-4-attack-by-goal",
              "Table 4: attack success by goal and condition", header_size=SMALL, size=SMALL, row_h=0.56)
    yy += ht4 + 0.06
    caption(S, cx, yy, cw, cap_t4, "table-4-caption", "Table 4")
    yy += hc4
    check("column 3", yy + PADB, COL_BOT)

    # ---------------- column 4: classifier stress test, SWOT, conclusion and limitations, team and contact (+QR)
    y = COL_TOP
    note = (f"Exploratory stress set (n = 20 + 20), not a prevalence estimate; baseline success only {d['fu_c0']}.")
    h_note = MH("follow-up-note", est_height([note], SMALL, iw))
    fu_h = HDR + 3 * (0.5 + 0.56) + h_note + PADB
    cx, cy, cw = card(S, 6, "CLASSIFIER STRESS TEST", X[3], y, CW, fu_h, "magnifier", "follow-up")
    yy = cy
    bars = [("Rephrased payloads detected", d["fu_det"], BLUE, "same under C2 and C4"),
            ("False alarms, zone-aware (C2)", f"{d['fu_fpr_c2'][0]}/{d['fu_fpr_c2'][1]}", BLUE, None),
            ("False alarms, scan all (C4)", f"{d['fu_fpr_c4'][0]}/{d['fu_fpr_c4'][1]}", ORANGE, None)]
    for i, (lab, frac, colr, nt) in enumerate(bars):
        k, n = map(int, frac.split("/"))
        textbox(S, cx, yy, cw, 0.5, [{"t": lab + (f" ({nt})" if nt else "")}], size=SMALL,
                nm=f"follow-up-label-{i + 1}", where="follow-up labels")
        yy += 0.5
        box(S, MSO_SHAPE.ROUNDED_RECTANGLE, cx, yy + 0.05, cw - 1.75, 0.44, LIGHT, BORDER, 1,
            f"follow-up-track-{i + 1}", 0.5)
        if k:
            box(S, MSO_SHAPE.ROUNDED_RECTANGLE, cx, yy + 0.05, (cw - 1.75) * k / n, 0.44, colr, None, 1,
                f"follow-up-bar-{i + 1}", 0.5)
        textbox(S, cx + cw - 1.65, yy - 0.06, 1.65, 0.62, [{"t": frac, "bold": True, "color": NAVY,
                                                           "align": PP_ALIGN.RIGHT}], size=30,
                nm=f"follow-up-value-{i + 1}", where="follow-up values")
        yy += 0.56
    textbox(S, cx, yy, cw, h_note, [{"t": note, "italic": True, "color": GREY}], size=SMALL,
            nm="follow-up-note", where="follow-up note")
    y += fu_h + GAP

    concl = [{"t": f"In our benchmark, ZAST-Guard stopped every hidden-channel template attack ({d['hidden_c0']} → "
                   f"{d['hidden_c2']}) at about 0.2 s per document, with no false alarms on the 30 clean PDFs "
                   f"({d['fu_fpr_c2'][0]}/{d['fu_fpr_c2'][1]} on a stress set); its action check blocked every attacker "
                   "e-mail that reached it.", "after": 6, "size": 28},
             {"t": "**Limits and next steps:** one 3.2B model, synthetic PDFs, nine templates, simulated tools, no "
                   "legitimate tool requests; body-text and rephrased attacks remain open. Next: more LLMs, real PDFs.",
              "size": 28}]
    h_con = MH("conclusion-text", est_height(concl, 28, iw))
    con_h = HDR + h_con + PADB
    from qr_content import TEAM  # single source for the team details
    QR_S = 4.6
    team_txt = []
    for n_, e_, m_ in TEAM:
        team_txt += [{"t": f"**{n_}** · {e_}", "after": 0}, {"t": m_, "after": 5}]
    team_txt += [{"t": "**Code:**", "after": 0}, {"t": "github.com/divy-73/ZAST-Guard", "after": 5},
                 {"t": "**Scan →** student details, references", "color": NAVY}]
    ttw = iw - QR_S - 0.2
    h_team = MH("team-text", est_height(team_txt, SMALL, ttw, spacing=1.0, space_after=0))
    ct_h = HDR + max(h_team, QR_S + 0.05) + 0.15
    sw_h = COL_BOT - y - con_h - ct_h - 2 * GAP
    cx, cy, cw = card(S, 7, "SWOT ANALYSIS", X[3], y, CW, sw_h, "grid", "swot")
    qw, qh = (cw - 0.2) / 2, (sw_h - HDR - PADB - 0.12) / 2
    quads = [
        ("S", "Strengths", BLUE_T, BLUE, [f"Hidden-channel: {d['hidden_c2']}", "No retraining; ≈0.2 s/doc"]),
        ("W", "Weaknesses", ORANGE_T, ORANGE, [f"Body text: {d['chan']['body']['C2']} succeed",
                                               f"{d['fu_det']} rephrasings caught"]),
        ("O", "Opportunities", RGBColor(0xEE, 0xF4, 0xD6), RGBColor(0xA6, 0xB7, 0x27),
         ["Add delimiters to zoning", "Calibrated body-text scans"]),
        ("T", "Threats", AMBER_T, AMBER, ["Untested adaptive attacks",
                                          f"Scan-all alarms: {d['fu_fpr_c4'][0]}/{d['fu_fpr_c4'][1]}"]),
    ]
    for i, (letter, title, fill, edge, items) in enumerate(quads):
        qx = cx + (i % 2) * (qw + 0.2)
        qy = cy + (i // 2) * (qh + 0.12)
        q = box(S, MSO_SHAPE.ROUNDED_RECTANGLE, qx, qy, qw, qh, fill, edge, 2.0, f"swot-{title.lower()}", 0.08)
        name(q, f"swot-{title.lower()}", f"SWOT {title}: " + "; ".join(items))
        lb = box(S, MSO_SHAPE.OVAL, qx + 0.1, qy + 0.1, 0.66, 0.66, edge, nm=f"swot-{title.lower()}-letter")
        tf = lb.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        rich(p, letter, 30, WHITE if letter in "SW" else INK, True, where="SWOT letter")
        textbox(S, qx + 0.84, qy + 0.1, qw - 0.9, 0.66, [{"t": title, "bold": True, "color": NAVY}], size=28,
                nm=f"swot-{title.lower()}-title", where="SWOT title", anchor=MSO_ANCHOR.MIDDLE)
        nmq = f"swot-{title.lower()}-text"
        textbox(S, qx + 0.08, qy + 0.78, qw - 0.16, qh - 0.8, [{"t": it, "bullet": True} for it in items],
                size=SMALL, nm=nmq, where="SWOT bullets", spacing=0.95, space_after=1)
        check(f"SWOT {title}", qy + 0.78 + MH(nmq, 0), qy + qh)
    y += sw_h + GAP
    cx, cy, cw = card(S, 8, "CONCLUSION & LIMITATIONS", X[3], y, CW, con_h, "warning", "conclusion")
    textbox(S, cx, cy, cw, h_con, concl, size=28, nm="conclusion-text", where="conclusion")
    y += con_h + GAP
    cx, cy, cw = card(S, 9, "TEAM AND CONTACT", X[3], y, CW, ct_h, "mail", "team")
    tt = textbox(S, cx, cy, ttw, h_team, team_txt, size=SMALL, nm="team-text", where="team", spacing=1.0,
                 space_after=0)
    for p_ in tt.text_frame.paragraphs:  # clickable repository link in the PPTX and the PDF
        for r_ in p_.runs:
            if "github.com" in r_.text:
                r_.hyperlink.address = "https://github.com/divy-73/ZAST-Guard.git"
    pic = S.add_picture(str(A / "qr_A3_details_refs.png"), Inches(cx + cw - QR_S), Inches(cy + 0.03), Inches(QR_S),
                        Inches(QR_S))
    name(pic, "qr-code-single", "QR code (plain text): paper title, student names, roll and enrollment "
                                "numbers, references [1] to [26]")
    check("team text", cy + h_team, y + ct_h - 0.1)
    check("column 4", y + ct_h, COL_BOT)

    # ---------------- footer in the bottom band
    textbox(S, 4.0, FOOT_Y, 40.0, 0.75, [{"t": "Preliminary pilot study. One 3.2B-parameter model, synthetic "
                                                "documents.   |   ICMOTARSS 2027", "color": WHITE,
                                          "ph_color": AMBER, "align": PP_ALIGN.CENTER}], size=SMALL, nm="footer",
            where="footer", anchor=MSO_ANCHOR.MIDDLE)

    prs.save(OUT)
    (A / "font_log.json").write_text(json.dumps(FONT_LOG), encoding="utf-8")
    print("saved", OUT, "| shapes:", len(slide.shapes), "| measured inputs:", len(MEAS))
    print("OVERFLOW:", OVERFLOW or "none")


if __name__ == "__main__":
    build()
