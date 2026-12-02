# POSTER_REPORT_v2: QR code at the bottom right; references moved into the QR

**Outputs (new files; the first poster is unchanged):**
- `poster_final_v2.pptx`
- `poster_final_v2.pdf` (1 page, 48 × 36 in)
- `poster_v2_preview_1.png` (full poster) and `poster_v2_preview_2.png` to `poster_v2_preview_5.png` (quadrants)
- `poster_assets/qr_details_references.png`, `qr_content.txt` (the exact text in the QR) and `qr_content.py`
- `poster_assets/build_poster_v2.py`, `render_poster_v2.ps1`, `verify_poster_v2.py`, `verification_v2.txt`

**Rebuild:** run `powershell -File poster_assets/render_poster_v2.ps1`. To regenerate the QR code, run `python poster_assets/qr_content.py` first.

## What changed from poster v1

| Area | v1 | v2 |
|---|---|---|
| References | Card spanning three columns at the bottom, 13 pt | **Removed from the poster.** All 31 are in the QR code. |
| QR code | Bottom left; a mailto link to Veer Shah | **Bottom right**, in card 12 "Details and References"; plain text with the team details and the references |
| Contact | Small card with two `[e-mail]` placeholders | Card 11 "Team and Contact" across columns 1-3: a 28 pt table of all three members (name, enrollment number, e-mail), plus the department and `Code and data: [repository link]` |
| Everything above the bottom row | - | Unchanged (sections 1-10, tiles, chart, tables) |

Team details, as you gave them:

| Name | Enrollment No. | E-mail |
|---|---|---|
| Divy Solanki | 24004500210268 | solankidivy73@gmail.com |
| Vraj Gandhi | 24004500210066 | vrajgandhi06@gmail.com |
| Veer Shah | 24004500210255 | veershah2706@gmail.com |

## What the QR code shows when scanned

The QR code holds plain text, so any phone camera or QR app shows it, with no internet or website needed. In order:
1. the poster title;
2. the three team members with enrollment numbers and e-mails;
3. the department;
4. references [1] to [31].

The full text is in `poster_assets/qr_content.txt`.

**Why the references are in short form:** the paper's full reference list is 4,423 bytes, more than the largest possible QR code holds (2,953 bytes). Even with authors and venues shortened, keeping the full titles needs 3,850 bytes. So each reference is written as **first author et al. (year). Short title. Venue.**

- The short title is the part before the colon when there is one, for example "InjecAgent", "AgentDojo", "StruQ", "PIGuard", "VIGIL" or "Lost in the Middle".
- Venues use standard short names: NeurIPS, USENIX Security, ACL, EMNLP, NAACL, ACM CCS, ACM KDD, IEEE SaTML, TACL.
- Years and authors are taken from the paper.
- References [27]-[31] are written without the "[add URL and access date]" placeholders; [31] reads "Project repository (link to be added)".

Result: 1,962 bytes, QR version 33, low error correction, printed about 3.9 in wide.

**Scan test:** decoded with OpenCV's `QRCodeDetectorAruco`. It returns the exact 1,962-character text from the rendered poster at 150 px/in and from the print PDF at 200 dpi. OpenCV's basic `QRCodeDetector` can't read QR codes this large; phone scanners use stronger decoders. Below about 100 px/in the test decode fails. So evaluators should **hold the phone about 20-30 cm from the printed QR code**, which gives a phone camera far more than enough resolution.

## Verification (`poster_assets/verification_v2.txt`)

- **Numbers:** 0 not found. The enrollment numbers trace to your team details; every result number traces to the paper or `results/`, as in v1.
- **Content:** no reference entries remain on the poster. The team details appear on the poster and in the QR code.
- **Old project and banned words:** no trace of the old project anywhere in the file. No banned words, except "robust", which appears only in reference 13's title, and only inside the QR text.
- **Embedded images:** 4 (two template logos, Figure 1, the QR code).
- **Captions and alt text:** all figures and tables are captioned and referenced; every visual has alt text.
- **Contrast:** unchanged from v1; all pairs pass.
- **Fonts:** the new cards are at least 24 pt, and the team table is 28 pt. The same v1 exceptions remain: tables, chart, diagram sub-labels and design strip at 20-22 pt. References are no longer on the poster, so the 13 pt exception is gone.
- **Word count:** about 921 words. The split per section in `verification_v2.txt` counts the team table's words under Results; the total is unaffected.

## Still to do by hand

1. Fill the two placeholders still on the poster: `[repository link]` in the Team and Contact card and `[venue/date]` in the footer.
2. **Test-scan the printed proof** with two different phones, at the final print size.
3. **Optional, for full reference titles:** host a small web page with the team details and full references (for example GitHub Pages or Google Sites). Then make the QR code a short link to that page; a link QR is much smaller and easier to scan.
4. Confirm you may use the two logos (unchanged from v1).
