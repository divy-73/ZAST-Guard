# POSTER_REPORT_v3: dense QR replaced by five simple QR codes

**Problem (v2):** one QR code held everything (1,962 bytes). That forced QR version 33, a grid of 149 × 149 tiny squares (about 0.6 mm each when printed), which many phones could not scan.

**Fix (v3):** the same content is split across **five simple QR codes**, placed at the bottom right in card 12, "Scan: team details and references":

| # | Content | Bytes | QR version | Grid | Square size when printed |
|---|---|---|---|---|---|
| 1 | Team: title, 3 names, enrollment numbers, e-mails, department | 435 | 16 | 81 × 81 | about 0.94 mm |
| 2 | References [1] to [8] | 422 | 16 | 81 × 81 | about 0.94 mm |
| 3 | References [9] to [16] | 401 | 15 | 77 × 77 | about 0.94 mm |
| 4 | References [17] to [24] | 501 | 17 | 85 × 85 | about 0.94 mm |
| 5 | References [25] to [31] | 453 | 17 | 85 × 85 | about 0.94 mm |

Each code is printed 3.4 in (8.7 cm) wide, so every square is roughly 2× the size it had in v2.

- Error correction is level **M** (about 15% damage tolerated) instead of L (about 7%), so smudges or glare don't break the code.
- Each code has the standard 4-module white margin, and is pure black on white for the best camera contrast.
- Each code is plain text and shows on the phone without internet. Code 1 also tells the reader to scan the other four for the references.
- The exact text of all five codes is in `poster_assets/qr_v3_content.txt`.

## Scan test (ZXing, the decoder used by many Android scanner apps)

Each code was cropped at its exact position from the rendered poster and shrunk step by step to simulate a weaker camera or a greater distance:

| Resolution | New codes (v3) | Old code (v2) |
|---|---|---|
| 150 px/in | 5/5 decoded exactly | decoded |
| 75 px/in | 5/5 | decoded |
| 50 px/in | 5/5 | **fails** |
| 38 px/in (about 1.4 px per square) | 5/5 | fails |
| 30 px/in | 0/5 | fails |

The new codes stay readable at about 25% less resolution than the old one. OpenCV's basic decoder is not a useful guide here: it fails even on perfect, computer-generated codes of this size.

## Layout

- **Card 11, Team and contact (columns 1-2):** a table of name, enrollment number and e-mail at 28 pt, plus the department and `Code and data: [repository link]`.
- **Card 12 (columns 3-4, bottom right):** five QR codes with numbered labels "1 Team details", "2 Refs [1] to [8]" and so on.
- **Everything above the bottom row:** unchanged from v2.

**Verification** (`poster_assets/verification_v3.txt`):
- numbers: 0 not found;
- no trace of the old project;
- 8 embedded images (two logos, Figure 1, five QR codes);
- alt text on every image;
- the new cards are at least 24 pt.

## How to test the scan

- **On paper (best):** print at full size, or at least A3, and hold the phone 20-40 cm from one code.
- **On a screen:** zoom the PDF until one QR code is at least 5 cm wide on screen, then scan. At "fit whole poster" zoom each code is only about 3 cm on a typical monitor, which is too small for some phones.

## Files

- **Poster:** `poster_final_v3.pptx`, `poster_final_v3.pdf`, and previews `poster_v3_preview_1.png` to `poster_v3_preview_5.png`.
- **QR codes:** `poster_assets/qr_v3_team.png` and `qr_v3_refs_1.png` to `qr_v3_refs_4.png`.
- **Scripts:** `build_poster_v3.py`, `render_poster_v3.ps1`, `verify_poster_v3.py`.

v1 and v2 are unchanged.

## Optional: one small QR code instead of five

If you put a web page online (for example GitHub Pages or Google Sites) with the team details and the full references, a single QR code holding just the link would be tiny (about 25-33 squares across) and could show the full reference titles. Send me the address and I can switch the poster to one code.

## Still to do by hand

1. Fill the two placeholders: `[repository link]` and `[venue/date]`.
2. Test-scan a printed proof with two different phones.
