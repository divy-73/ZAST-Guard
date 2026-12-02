# Two-pass build (measure rendered heights, rebuild), then export PDF + PNG previews with PowerPoint.
$ErrorActionPreference = "Stop"
if (Test-Path poster_final_v10.pptx) { Remove-Item poster_final_v10.pptx -Confirm:$false }
python poster_assets/build_poster_v10.py
powershell -NoProfile -ExecutionPolicy Bypass -File poster_assets/measure_poster.ps1 -pptx poster_final_v10.pptx -out poster_assets/measure_v10.json
Remove-Item poster_final_v10.pptx -Confirm:$false
python poster_assets/build_poster_v10.py
$src = (Resolve-Path poster_final_v10.pptx).Path
[string]$pdf = Join-Path (Get-Location).Path "poster_final_v10.pdf"
[string]$png = Join-Path (Get-Location).Path "poster_v10_preview_1.png"
$pp = New-Object -ComObject PowerPoint.Application
try {
    $pr = $pp.Presentations.Open($src, -1, 0, 0)
    $pr.SaveAs($pdf, 32)          # ppSaveAsPDF
    $pr.Slides(1).Export($png, "PNG", 7200, 5400)   # 150 px per poster inch
    $pr.Close()
} finally { $pp.Quit() }
python -c "from PIL import Image; im=Image.open('poster_v10_preview_1.png'); W,H=im.size; [im.crop(b).save(f'poster_v10_preview_{i}.png') for i,b in enumerate([(0,0,W//2,H//2),(W//2,0,W,H//2),(0,H//2,W//2,H),(W//2,H//2,W,H)], start=2)]; print('previews', im.size)"
