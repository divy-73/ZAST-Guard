# POSTER_REPORT_v9: new logos

## Change from v8

Both header logos are replaced with the images you sent:

| Position | Old (template) | New |
|---|---|---|
| Top left | Lok Jagruti Kendra University | **LJ University + IFERP** (`poster_assets/logo_lj_iferp.png`) |
| Top right | ICMOTARSS, "6-7 March 2026, Ahmedabad" | **ICMOTARSS 2027** (`poster_assets/logo_icmotarss_2027.png`) |

- **Placement:** each logo sits on a white rounded panel in the header corner, 3.16 in tall, a little larger than the old logos. Both stay clear of the title block.
- **LJ image trim:** a 3-pixel dark bar was removed from its top and left edges. Nothing else was changed in either image.
- **Old logo images:** removed from the file, so the PPTX still embeds only 4 images (two logos, Figure 1 and the QR code).

Everything else is the same as v8.

## Image resolution (please check before printing)

| Logo | Pixels | Printed size | Resolution |
|---|---|---|---|
| LJ University + IFERP | 527 × 178 | 9.36 × 3.16 in | about 56 px/in |
| ICMOTARSS 2027 | 780 × 312 | 7.90 × 3.16 in | about 99 px/in |

Print quality is usually about 150-300 px/in. Both logos will look soft up close, the LJ/IFERP one most of all. If you can get the original logo files (PNG or SVG, at least about 2,000 px wide), send them and I will swap them in.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Alt text | on every image, including the new logos |
| Embedded images | 4 |

## Files

- **Poster:** `poster_final_v9.pptx`, `poster_final_v9.pdf`
- **Previews:** `poster_v9_preview_1.png` to `poster_v9_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v9.py`, `render_poster_v9.ps1`, `verify_poster_v9.py`

v1 to v8 are unchanged.

## Still to do by hand

1. Fill `[venue/date]` in the footer. The new logo says 2027, so the "6-7 March 2026" date from the old logo no longer applies.
2. The QR code still shows the old paper title.
3. Test-scan a printed proof.
