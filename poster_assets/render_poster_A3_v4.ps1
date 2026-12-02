# A3 poster: two-pass build (measure rendered heights, rebuild), export the canvas PDF with PowerPoint, then
# write poster_A3.pdf on a real A3 page (420 x 297 mm, vector-scaled) plus PNG previews.
$ErrorActionPreference = "Stop"
if (Test-Path poster_A3_v4.pptx) { Remove-Item poster_A3_v4.pptx -Confirm:$false }
python poster_assets/build_poster_A3_v4.py
powershell -NoProfile -ExecutionPolicy Bypass -File poster_assets/measure_poster.ps1 -pptx poster_A3_v4.pptx -out poster_assets/measure_A3_v4.json
Remove-Item poster_A3_v4.pptx -Confirm:$false
python poster_assets/build_poster_A3_v4.py
$src = (Resolve-Path poster_A3_v4.pptx).Path
[string]$pdf = Join-Path (Get-Location).Path "poster_assets\poster_A3_v4_canvas.pdf"
[string]$png = Join-Path (Get-Location).Path "poster_A3_v4_preview_1.png"
$pp = New-Object -ComObject PowerPoint.Application
try {
    $pr = $pp.Presentations.Open($src, -1, 0, 0)
    $pr.SaveAs($pdf, 32)          # ppSaveAsPDF
    $pr.Slides(1).Export($png, "PNG", 7200, 5091)   # 150 px per canvas inch
    $pr.Close()
} finally { $pp.Quit() }
@'
import pymupdf
from PIL import Image
src = pymupdf.open(r"poster_assets/poster_A3_v4_canvas.pdf")
w, h = pymupdf.paper_size("a3-l")
out = pymupdf.open()
page = out.new_page(width=w, height=h)
page.show_pdf_page(page.rect, src, 0)
s = w / src[0].rect.width
for ln in src[0].get_links():           # keep clickable links (repository) on the A3 page
    if ln.get("uri"):
        page.insert_link({"kind": pymupdf.LINK_URI, "from": ln["from"] * s, "uri": ln["uri"]})
out.set_metadata(src.metadata)
out.save(r"poster_A3_v4.pdf", garbage=3, deflate=True)
print(f"poster_A3_v4.pdf: {w / 72 * 25.4:.0f} x {h / 72 * 25.4:.0f} mm, scale {s:.4f}")
pix = out[0].get_pixmap(dpi=150)        # what the A3 print looks like at 150 dpi
pix.save(r"poster_A3_v4_print_150dpi.png")
im = Image.open("poster_A3_v4_preview_1.png"); W, H = im.size
for i, b in enumerate([(0, 0, W // 2, H // 2), (W // 2, 0, W, H // 2), (0, H // 2, W // 2, H), (W // 2, H // 2, W, H)], start=2):
    im.crop(b).save(f"poster_A3_v4_preview_{i}.png")
print("previews", im.size)
'@ | python -
