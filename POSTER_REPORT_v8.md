# POSTER_REPORT_v8: repository link added

## Change from v7

In card 13 (Team and contact), the placeholder `Code and data: [repository link]` is replaced by:

> **Code:** github.com/divy-73/ZAST-Guard

- **Short form:** the poster shows the usual short form, without `https://` or `.git`.
- **Clickable link:** clicking the link in the PPTX or the PDF opens `https://github.com/divy-73/ZAST-Guard.git`, the exact URL you gave.
- **Color:** the template draws hyperlinks in amber, which is hard to read on white. The theme's hyperlink color is now the poster's dark blue (#1C5A80, about 7:1 contrast on white). The poster has no other hyperlinks.

Nothing else changed. The layout and the QR code are the same as in v7.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Alt text | on every image |
| Hyperlink in the PDF | present |
| QR scan test | exact text at 150 and 50 px/in |
| Placeholders left | only `[venue/date]` in the footer |

## Files

- **Poster:** `poster_final_v8.pptx`, `poster_final_v8.pdf`
- **Previews:** `poster_v8_preview_1.png` to `poster_v8_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v8.py`, `render_poster_v8.ps1`, `verify_poster_v8.py`
- **Verification log:** `poster_assets/verification_v8.txt`

v1 to v7 are unchanged.

## Still to do by hand

1. Fill `[venue/date]` in the footer.
2. The QR code still shows the old paper title.
3. Test-scan a printed proof.
