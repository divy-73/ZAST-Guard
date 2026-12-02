# POSTER_REPORT_A3_v4: every point restored, A3 print

## What changed from poster_A3_v3

All points of the full poster (v11) are back on the A3 page, in the same 13-card structure:

| # | Card | Restored |
|---|---|---|
| 1 | Abstract | the whole card |
| 2 | Introduction | Context and Impact bullets; full threat model ("does not know the defense"); full Contributions; full Figure 1 caption |
| 3 | Objectives | Goal; full wording of RQ1-RQ3 (each with what the pilot answered); pilot-scope note |
| 4 | Literature study | "Focus" column for all 7 rows; takeaway |
| 5 | Research gap | its own card again, with the gap names (contextual mismatch, trade-offs, aggregated metrics, detection vs mitigation, no standard benchmark, adaptive attackers) |
| 6 | System architecture | your flowchart, plus the "Algorithm (Figure 2)" line again |
| 7 | Pilot study setup | laptop GPU (RTX 3050, 4 GB); full conditions line; Metrics; Results guide |
| 8 | Results | full captions for Figure 3 and Tables 2-4 |
| 9 | Classifier stress test | full note; "0/5 in body text" |
| 10 | SWOT | full v11 bullets |
| 11 | Conclusion | full v11 paragraph |
| 12 | Limitations and future work | its own card again, with all three bullets |
| 13 | Team and contact | as before, with the corrected QR |

Restored text keeps the fact-check corrections:
- the OWASP wording: "RAG and fine-tuning do not fully mitigate it";
- [1] cited only for RAG;
- "C3 C2 answer + action check";
- "execute (simulated)";
- the stress-set result next to "0/30 false alarms";
- "no legitimate tool requests were tested".

## Your choice: no top band, bigger text

To fit every point at readable size, the top strip (Problem/Idea/Result lines and the 5 number tiles) was removed. Every one of those points and numbers also appears in the Abstract, Results, Stress test or Conclusion, so nothing is lost.

Text sizes on the printed A3 sheet:

| Element | Size |
|---|---|
| Title | 22.7 pt |
| Card headings | 13.8 pt |
| Body text | **8.6 pt** |
| Tables, captions, diagram labels | **7.6 pt** (smallest anywhere) |

For comparison, shrinking the big poster onto A3 gives 7.8 pt body and 6.5 pt labels.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Banned words | none |
| Figures 1-3 and Tables 1-4 referenced in the text | yes |
| Alt text | on every visual |
| Word count | about 1,210 (v11: about 1,150) |
| PDF page | exactly 420 × 297 mm |
| QR code | 3.8 cm; decodes from the print file |

## Files

- **Print:** `poster_A3_v4.pdf` (print at 100% / Actual size on A3)
- **Edit:** `poster_A3_v4.pptx`
- **Previews:** `poster_A3_v4_preview_1.png` (plus quadrants 2-5), `poster_A3_v4_print_150dpi.png`
- **Scripts:** `poster_assets/build_poster_A3_v4.py`, `render_poster_A3_v4.ps1`, `verify_poster_A3_v4.py`

Earlier versions are unchanged.

## Still to do by hand

1. Make the GitHub repository public; the link currently returns 404.
2. Test-print one A3 copy and scan the QR code.
