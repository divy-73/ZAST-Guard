"""Convert poster_final_v11.pptx (48 x 36 in) to true ISO A3 Landscape (420 x 297 mm)."""

from __future__ import annotations

import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Mm

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "poster_final_v11.pptx"
OUT = ROOT / "poster_final_v11_A3.pptx"


def _scale_int_attr(el, attr: str, factor: float, minimum: int | None = None) -> None:
    val = el.get(attr)
    if val is None:
        return
    try:
        scaled = int(round(int(val) * factor))
        if minimum is not None:
            scaled = max(minimum, scaled)
        el.set(attr, str(scaled))
    except ValueError:
        pass


def scale_text_and_style_xml(root_el, sx: float, sy: float, sf: float) -> None:
    """Scale absolute text, spacing, margin, line width, and shadow attributes inside an XML subtree."""
    for el in root_el.iter():
        tag = etree.QName(el).localname
        if tag in ("rPr", "defRPr", "endParaRPr"):
            _scale_int_attr(el, "sz", sf, minimum=100)
        elif tag == "pPr":
            _scale_int_attr(el, "marL", sf)
            _scale_int_attr(el, "marR", sf)
            _scale_int_attr(el, "indent", sf)
        elif tag == "spcPts":
            _scale_int_attr(el, "val", sf, minimum=0)
        elif tag == "bodyPr":
            _scale_int_attr(el, "lIns", sx)
            _scale_int_attr(el, "rIns", sx)
            _scale_int_attr(el, "tIns", sy)
            _scale_int_attr(el, "bIns", sy)
        elif tag == "tcPr":
            _scale_int_attr(el, "marL", sx)
            _scale_int_attr(el, "marR", sx)
            _scale_int_attr(el, "marT", sy)
            _scale_int_attr(el, "marB", sy)
        elif tag == "ln":
            _scale_int_attr(el, "w", sf, minimum=3175)
        elif tag == "outerShdw":
            _scale_int_attr(el, "blurRad", sf)
            _scale_int_attr(el, "dist", sf)


def scale_chart_xml(chart_space, sf: float) -> None:
    for el in chart_space.iter():
        tag = etree.QName(el).localname
        if tag in ("rPr", "defRPr", "endParaRPr"):
            _scale_int_attr(el, "sz", sf, minimum=100)
        elif tag == "ln":
            _scale_int_attr(el, "w", sf, minimum=3175)


def scale_shape_box(sh, sx: float, sy: float, sf: float, uniform_mode: str | None = None) -> None:
    """Scale shape position and size. uniform_mode keeps 1:1 aspect ratio using sy."""
    old_l, old_t, old_w, old_h = int(sh.left), int(sh.top), int(sh.width), int(sh.height)
    if uniform_mode is not None:
        new_w = int(round(old_w * sy))
        new_h = int(round(old_h * sy))
        new_t = int(round(old_t * sy))
        slot_l = int(round(old_l * sx))
        slot_w = int(round(old_w * sx))
        if uniform_mode == "left":
            new_l = slot_l
        elif uniform_mode == "right":
            new_l = slot_l + slot_w - new_w
        else:  # center
            new_l = slot_l + (slot_w - new_w) // 2
        sh.left, sh.top, sh.width, sh.height = new_l, new_t, new_w, new_h
    else:
        sh.left = int(round(old_l * sx))
        sh.top = int(round(old_t * sy))
        sh.width = int(round(old_w * sx))
        sh.height = int(round(old_h * sy))

    if getattr(sh, "has_table", False) and sh.has_table:
        tbl = sh.table
        for col in tbl.columns:
            col.width = int(round(int(col.width) * sx))
        for row in tbl.rows:
            row.height = int(round(int(row.height) * sy))

    if getattr(sh, "has_chart", False) and sh.has_chart:
        scale_chart_xml(sh.chart._chartSpace, sf)


def uniform_policy(sh) -> str | None:
    nm = sh.name or ""
    if nm == "logo-university" or nm == "logo-university-panel":
        return "left"
    if nm == "logo-conference" or nm == "logo-conference-panel":
        return "right"
    if nm.endswith("-badge") or nm == "stat-tile-5-warning-icon":
        return "left"
    if nm.endswith("-icon"):
        return "right"
    if sh.shape_type in (MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.GROUP):
        return "center"
    return None


def main() -> None:
    prs = Presentation(SRC)
    old_w, old_h = int(prs.slide_width), int(prs.slide_height)
    new_w, new_h = int(Mm(420)), int(Mm(297))  # true ISO A3 Landscape: 420 x 297 mm
    sx = new_w / old_w
    sy = new_h / old_h
    sf = sy

    prs.slide_width = new_w
    prs.slide_height = new_h

    for master in prs.slide_masters:
        for sh in master.shapes:
            scale_shape_box(sh, sx, sy, sf)
        scale_text_and_style_xml(master._element, sx, sy, sf)
        for layout in master.slide_layouts:
            for sh in layout.shapes:
                scale_shape_box(sh, sx, sy, sf)
            scale_text_and_style_xml(layout._element, sx, sy, sf)

    for slide in prs.slides:
        for sh in slide.shapes:
            scale_shape_box(sh, sx, sy, sf, uniform_policy(sh))
        scale_text_and_style_xml(slide._element, sx, sy, sf)

    # Keep logo centered inside its panel after panel width also scaled uniformly by sy
    by_name = {sh.name: sh for sh in prs.slides[0].shapes}
    for key in ("logo-university", "logo-conference"):
        panel = by_name.get(f"{key}-panel")
        pic = by_name.get(key)
        if panel is not None and pic is not None:
            pic.left = int(panel.left + (panel.width - pic.width) // 2)
            pic.top = int(panel.top + (panel.height - pic.height) // 2)

    prs.core_properties.title = (
        "ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection in LLM Document Assistants (A3)"
    )
    prs.save(OUT)
    print(f"Saved {OUT} | {prs.slide_width.mm:.2f} x {prs.slide_height.mm:.2f} mm "
          f"({prs.slide_width.inches:.4f} x {prs.slide_height.inches:.4f} in) | sx={sx:.5f} sy={sy:.5f}")


if __name__ == "__main__":
    main()
