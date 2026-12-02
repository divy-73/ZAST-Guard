# POSTER_REPORT_v10: card 9 renamed "Classifier stress test"

## Change from v9

| Where | v9 | v10 |
|---|---|---|
| Card 9 title | FOLLOW-UP (EXPLORATORY) | **CLASSIFIER STRESS TEST** |
| Stat tile 5 label | rephrased payloads detected (follow-up): a limitation | rephrased payloads detected (**stress test**): a limitation |
| Note in card 9 | ... so the follow-up cannot show attack-success reductions. | ... so **this test** cannot show attack-success reductions. |

**Why:**
- The old title said when the test was run, not what it tests.
- The new title covers both halves of the card: reworded attacks (6/20 detected) and honest but injection-like text (false alarms 4/20 under C2 versus 13/20 under C4).
- "Exploratory" was dropped from the title because the note in the card still begins "Exploratory, n = 20 + 20".

**In the paper:** this test is Section 8.5, "Follow-up benchmark (exploratory, n = 20 + 20)". If a reviewer asks, card 9 on the poster is that section.

Everything else is the same as v9. No numbers changed.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Banned words | none |
| Alt text | on every image |

## Also updated

The demo UI (`demo/app.py`) and `DEMO_GUIDE.md` now use the same name, "Classifier stress test".

## Files

- **Poster:** `poster_final_v10.pptx`, `poster_final_v10.pdf`
- **Previews:** `poster_v10_preview_1.png` to `poster_v10_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v10.py`, `render_poster_v10.ps1`, `verify_poster_v10.py`

v1 to v9 are unchanged.
