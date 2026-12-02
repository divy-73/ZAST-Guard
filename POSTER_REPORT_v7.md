# POSTER_REPORT_v7: literature study, longer introduction, compact team card

## New layout (13 cards, four columns from the stat tiles down to the footer)

| Column 1 | Column 2 | Column 3 | Column 4 |
|---|---|---|---|
| 1 Abstract | 4 **Literature study** (new) | 7 Pilot study setup | 9 Follow-up |
| 2 Introduction (longer) | 5 Research gap | 8 Results | 10 SWOT |
| 3 **Objectives** (new) | 6 System architecture | | 11 Conclusion |
| | | | 12 Limitations and future work |
| | | | 13 **Team and contact** (compact, with the QR) |

The reading order follows the paper: introduction → objectives → literature → gap → model → pilot → results → discussion → conclusion.

## What changed

1. **Literature study (Table 1), from ZAST_Guard_IPI_Poster2.** Poster2's table covers studies [1] to [25] grouped into seven topics. Each row was checked against the paper's Section 5.
   - Rows show the system name where the work has one, otherwise the first author (for example "Wen [11]").
   - A takeaway line below the table states the paper's gap: few low-cost, model-independent defenses are compared on the same document tasks.
2. **Introduction, longer.** It now has six bullets: context, problem, impact, threat model, key idea and contributions, all from paper Sections 2 and 4. The threat model, removed from card 3 in v6, is back here.
3. **Objectives (new).** The goal, RQ1 to RQ3, and the pilot's scope note, all from paper Section 3.
4. **Team and contact, compact.** The two bottom-row cards (each 22.4 × 5.2 in) are now one card of 10.9 × 5.2 in. It holds three lines per member (name, enrollment number, e-mail), the repository placeholder, and the QR code. The department is already in the title block.
5. **Combined to remove repetition:**
   - The pilot card is now **Pilot study setup**: model, conditions, metrics, and a guide to Figure 3 and Tables 2-4.
   - Its "Headline results" and "Follow-up" bullets repeated the stat tiles, tables and card 9, so they were removed.
   - "Where it fails" is still shown in Table 2 (Not blocked), the key messages, SWOT and the Conclusion.
   - The introduction's "Gap" bullet became the literature takeaway.
6. **Results tables renumbered** to Tables 2-4, because the literature table is Table 1.

## Not taken from Poster2

| Poster2 content | Reason |
|---|---|
| 4-LLM study, 200 documents in PDF, DOCX and HTML | The older paper's plan; not in our paper v4 |
| "Gaps covered / open gaps" | Disagrees with our paper's Section 7, e.g. on aggregated metrics |
| "Secures against encoded and multistage threats", "strong defense" | Not supported by our results |
| Hypotheses H1-H3 | Left out for space; they are in the paper's Section 3 |

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Banned words | none |
| Captions referenced in the text | Figures 1-3 and Tables 1-4 |
| Alt text | on every image |
| Embedded images | 4 |
| Literature table font | 22 pt, like the results tables |
| Word count | about 1,150 (was 933) |
| Figure 1 size | 6.79 × 3.79 in, as in v5 |

## QR code

- **Size:** 3.8 in, with 0.85 mm squares (was 4.93 in).
- **Scan test (ZXing):** the exact text decodes down to 45 px/in (v5: 38 px/in). Phones held 20-30 cm away have far more resolution than that.
- **References:** every reference the poster cites ([1] to [26]) is in the QR. The QR still shows the old paper title.

## Files

- **Poster:** `poster_final_v7.pptx`, `poster_final_v7.pdf`
- **Previews:** `poster_v7_preview_1.png` to `poster_v7_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v7.py`, `render_poster_v7.ps1`, `verify_poster_v7.py`
- **Verification log:** `poster_assets/verification_v7.txt`

v1 to v6 are unchanged.

## Still to do by hand

1. Fill `[repository link]` (Team and contact card) and `[venue/date]` (footer).
2. Test-scan a printed proof.
