# POSTER_REPORT_v4: one QR code with all team details and references

## What changed from v3

The five QR codes are replaced by **one QR code at the bottom right** (card 12, "Scan: team and references"). The team table (card 11) and everything above the bottom row are unchanged.

## What the QR code contains

The code holds plain text and works offline. The exact text is in `poster_assets/qr_v4_content.txt`. In order:
1. the poster title;
2. the team: Divy Solanki, Vraj Gandhi and Veer Shah, each with enrollment number and e-mail;
3. the department;
4. references 1 to 31, each as author, year, short title (when the title has one, e.g. INJECAGENT, AGENTDOJO, PIGUARD) and venue.

## How one code was made scannable

| | v2 (single code, too dense) | v4 (single code) |
|---|---|---|
| Text | 1,962 bytes, mixed case | 1,866 characters; references in CAPITALS |
| QR encoding | byte mode only | **alphanumeric mode** for the capital-letter references (about 1.6× denser), byte mode for the rest |
| QR version | 33 (149 × 149 squares) | **29** (133 × 133 squares) |
| Printed size | 3.9 in (9.9 cm) | **4.93 in (12.5 cm)**: the card's full height, with the header ribbon only over the text |
| Square size | 0.63 mm | **0.89 mm** |
| ZXing still decodes down to | 60 px/in | **40 px/in** (about 1.5× more tolerant) |

For comparison, the five-code version (v3) decoded down to 38 px/in, so the single code is about as easy to scan.

The references are written in capitals, without brackets, parentheses or commas, so that they use the dense alphanumeric mode.

**Scan checks** (ZXing, the decoder in many Android scanner apps):
- the source PNG decodes to the exact text;
- the rendered poster decodes at 150 and 75 px/in;
- a clean simulation of the printed code decodes down to 40 px/in.

## How to scan

- **On paper:** hold the phone 20-40 cm from the code.
- **On a screen:** zoom until the code is at least 6 cm wide.

## Verification (`poster_assets/verification_v4.txt`)

- numbers: 0 not found;
- no trace of the old project;
- 4 embedded images (two logos, Figure 1, the QR code);
- alt text on every image;
- the new cards are at least 24 pt.

## Files

- **Poster:** `poster_final_v4.pptx`, `poster_final_v4.pdf`, and previews `poster_v4_preview_1.png` to `poster_v4_preview_5.png`.
- **QR:** `poster_assets/qr_v4_single.png` and `qr_v4_content.txt`.
- **Scripts:** `build_poster_v4.py`, `render_poster_v4.ps1`, `verify_poster_v4.py`; `qr_content.py` (`make_single_qr`).

v1 to v3 are unchanged.

## Still to do by hand

1. Fill `[repository link]` and `[venue/date]`.
2. Test-scan a printed proof with two phones.
3. **Optional:** if you put the team details and full references on a web page, a single link QR code would be much smaller still (about 25-33 squares across).
