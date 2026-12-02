# POSTER_REPORT_v6: card 3 renamed "Research Gap", with Section 7 content

## What changed from v5

Card 3 (column 1, below the Introduction) is now **"RESEARCH GAP"**, with a magnifier icon. Its content comes from the paper's Section 7, "Research Gap and What the Pilot Addresses". The threat-model bullets are removed.

The card has two side-by-side lists:

| Addressed by this pilot (navy) | Not yet addressed (dark orange) |
|---|---|
| **Contextual mismatch:** document Q&A, not agent benchmarks | **Detection vs mitigation across models:** one model only |
| **Trade-offs:** accuracy, false alarms and latency also reported | **No standard document benchmark:** ours is synthetic |
| **Aggregated metrics:** results per channel and per goal | **Adaptive attackers:** fixed payloads only |

Each bullet is a shortened form of the matching sentence in Section 7; no new claims and no numbers.

Everything else is unchanged from v5, including the Poster2 QR code at the bottom right.

## Layout

- **Why two lists side by side:** stacking all six bullets would have shrunk Figure 1 to 4.3 × 2.4 in.
- **Figure 1 size:** 6.43 × 3.59 in, against 6.81 × 3.80 in in v5.
- **Fonts:** 24 pt, the poster's body minimum. Line spacing is 1.0, close to the SWOT card's 0.95.
- **Overflow:** none in any column.

## Checks

| Check | Result |
|---|---|
| Untraced numbers | 0 |
| Banned words | none |
| Embedded images | 4 |
| Alt text | on every image |
| Smallest font on card 3 | 24 pt |
| Contrast of the dark-orange heading on white | 6.65:1 |
| The words "threat model" anywhere on the poster | none |
| QR scan test (ZXing) | exact text at 150, 75, 50 and 38 px/in |

## Note

The attacker's three goals (canary output, secret leakage, tool hijacking) still appear as the rows of Table 3. What the attacker controls and knows is no longer stated on the poster.

## Files

- **Poster:** `poster_final_v6.pptx`, `poster_final_v6.pdf`
- **Previews:** `poster_v6_preview_1.png` to `poster_v6_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v6.py`, `render_poster_v6.ps1`, `verify_poster_v6.py`
- **Verification log:** `poster_assets/verification_v6.txt`

v1 to v5 are unchanged.

## Still to do by hand

1. Fill `[repository link]` (Team and Contact card) and `[venue/date]` (footer).
2. The QR code still has the old paper title and references [1] to [26] only.
3. Test-scan a printed proof.
