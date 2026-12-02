# POSTER_REPORT_A3_v2: your architecture design, readable on A3

## Change from poster_A3

Card 4 (System architecture) now follows **your diagram**, `figures/zast_guard_architecture_poster.png`, rebuilt as native PowerPoint shapes:

- **Structure:**
  - Left lane: trusted (user question + policy, safe context, LLM, conditions, trusted NLI premise).
  - Right lane: untrusted (PDF), with phase 1 trust zoning (high / low), phase 2 intent filter (classifier, drop / keep) and phase 3 verify-before-commit (`parse_tool_calls()`, no tool call / NLI check, ALLOW / BLOCK).
- **Connectors:** the dashed C4 path, the green "keep" return to the safe context, and the dashed premise line into the NLI check.
- **Labels:** as in your image, including the code names (`parser.py`, `filter.py`, `guard.py`, `user_goal()`, `SYSTEM_BASE`, `alerts.jsonl`) and thresholds (white ≥ 240, tiny < 2 pt, α = 0, score ≥ 0.5, p ≥ 0.5 / < 0.5).

**Why it was rebuilt instead of pasted:** your PNG's text is sized for a page about 10 in wide. In the A3 card (9 cm wide) it would print at about **4 pt**. The rebuilt version prints at **9 pt**, the poster's minimum, and stays sharp at any zoom. Each box is sized from its measured text, so nothing overflows.

## Small edits, so it fits and stays correct

| Your image | Poster |
|---|---|
| "C1 Delimiters only" | **"C1 delimiters + reminder"**: C1 also adds the instruction-hierarchy reminder (`prompts.py`) |
| "Evaluated Conditions (C0-C4)" | "Conditions (C0-C4)" |
| "Normal size & color · bypasses filter (C2/C3)" | "…bypasses filter"; the "not scanned (C2/C3)" box just below carries the C2/C3 note |
| "Cancel + log alerts.jsonl" | "log alerts.jsonl" |
| "Simulated execution" | "simulated run" |
| Footer listing the three model IDs | Not drawn; the boxes name the models (DeBERTa-v3, nli-deberta-v3, Llama 3.2). The caption says "tools are simulated" |
| `parse_pdf() + classify_span()` tag | Not drawn; `parser.py` is in the phase 1 title |

Everything else on the poster is unchanged from `poster_A3`.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Smallest text | 9.0 pt printed |
| Untraced numbers | 0 (240 traced to `configs/default.yaml`, `white_min: 240`) |
| Figures and tables referenced in the text | all |
| Alt text | on every visual |
| PDF page | exactly 420 × 297 mm |
| QR code | decodes from the print file |

## Files

- **Print:** `poster_A3_v2.pdf` (print at 100% / Actual size on A3)
- **Edit:** `poster_A3_v2.pptx`
- **Previews:** `poster_A3_v2_preview_1.png` (plus quadrants 2-5), `poster_A3_v2_print_150dpi.png`
- **Scripts:** `poster_assets/build_poster_A3_v2.py`, `render_poster_A3_v2.ps1`, `verify_poster_A3_v2.py`

`poster_A3` and your image file are unchanged.
