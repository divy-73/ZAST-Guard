# Measure rendered text/table heights of named shapes in poster_final.pptx with PowerPoint (read-only).
# Writes poster_assets/measure.json: { shapeName: heightInInches }
param([string]$pptx = "poster_final.pptx", [string]$out = "poster_assets/measure.json")
$src = (Resolve-Path $pptx).Path
$pp = New-Object -ComObject PowerPoint.Application
$res = @{}
try {
    $pr = $pp.Presentations.Open($src, -1, 0, 0)
    foreach ($sh in $pr.Slides(1).Shapes) {
        if ($sh.HasTable) { $res[$sh.Name] = [math]::Round($sh.Height / 72, 3); continue }
        if ($sh.HasTextFrame -and $sh.Type -eq 17) {
            $tf = $sh.TextFrame2
            $h = $tf.TextRange.BoundHeight + $tf.MarginTop + $tf.MarginBottom
            $res[$sh.Name] = [math]::Round($h / 72, 3)
        }
    }
    $pr.Close()
} finally { $pp.Quit() }
$res | ConvertTo-Json | Set-Content -Path $out -Encoding utf8
"measured $($res.Count) shapes -> $out"
