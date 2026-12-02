"""poster_final_v11_A3_v3.pptx -> poster_final_v11_A3_v4.pptx: change ONLY the QR code image (same position and
size; now a link to the team-details-and-references page) and the footer placeholder. Nothing else is touched."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "poster_final_v11_A3_v3.pptx", ROOT / "poster_final_v11_A3_v4.pptx"
QR = ROOT / "poster_assets" / "qr_team_refs_link.png"

assert not OUT.exists(), OUT
prs = Presentation(SRC)
slide = prs.slides[0]
shp = {s.name: s for s in slide.shapes}

# 1) QR: replace the picture's image data in place (position, size and alt text frame stay the same)
pic = shp["qr-code-single"]
rid = pic._element.xpath(".//a:blip/@r:embed")[0]
img_part = slide.part.related_part(rid)
img_part._blob = QR.read_bytes()
pic._element.xpath("./p:nvPicPr/p:cNvPr")[0].set(
    "descr", "QR code: link to the team details and numbered references page "
             "(github.com/divy-73/ZAST-Guard/blob/main/docs/TEAM_AND_REFERENCES.md)")

# 2) footer: the "[venue/date]" placeholder becomes the conference name from the team's logo
runs = [r for p in shp["footer"].text_frame.paragraphs for r in p.runs]
ph = [r for r in runs if r.text == "[venue/date]"]
assert len(ph) == 1, "footer placeholder not found"
ph[0].text = "ICMOTARSS 2027"
ph[0].font.bold = False
ph[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

prs.save(OUT)
print("saved", OUT.name)
