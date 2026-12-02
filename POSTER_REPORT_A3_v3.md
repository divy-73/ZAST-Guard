# POSTER_REPORT_A3_v3: your flowchart architecture, corrected and readable on A3

## Change from poster_A3_v2

Card 4 (System architecture) now shows the **top-down flowchart you sent**, rebuilt as native PowerPoint shapes so every label prints at 9 pt on A3. The flow is:

1. PDF document + user question
2. Phase 1, parse with PyMuPDF (fitz)
3. The **"Hidden?"** decision:
   - **No** (visible text) → high-trust zone.
   - **Yes** (hidden or peripheral) → low-trust zone.
4. Phase 2, DeBERTa-v3 classifier: drop the chunk if its INJECTION score is ≥ 0.5, otherwise keep it.
5. Assemble prompt
6. Main LLM, Llama 3.2
7. The reply splits:
   - The text answer is returned to the user.
   - Any tool call goes to Phase 3, the NLI check, which allows or blocks it.

## Accuracy fixes applied (checked against the code)

| Your image | Poster | Why |
|---|---|---|
| "Allow & Run Tool Call" | **"Allow tool call (simulated)"** | Tools are simulated; nothing is ever sent, exported or deleted (`guard.py`) |
| "Phase 3: NLI Check" | **"…compares any tool call in the reply (e.g. send_email) with the user's question"** | The NLI premise is the user's question (`user_goal()`) |
| "Assemble Prompt (High-Trust + Safe Low-Trust + User Question)" | **"high-trust + safe low-trust + system prompt + user question"** | The system prompt (instructions, secret, tool list) is part of every prompt (`prompts.py`) |
| "Normal text answer" / "Proposes a tool call" | "Return answer to user: text part of the reply"; Phase 3 checks "any tool call in the reply" | One reply can hold both text and a tool call |
| "High-Trust Zone (Body Text): NOT Scanned" | "…not scanned (the C4 ablation scans it)" | True for ZAST-Guard (C2/C3); C4 scans body text |
| "probability" printed twice at the bottom | Each condition sits inside its outcome box | Layout glitch |

The caption marks this as the full defense (C3) with simulated tools.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Smallest text | 9.0 pt printed |
| Untraced numbers | 0 |
| Figures and tables referenced in the text | all |
| Alt text | on every visual |
| PDF page | exactly 420 × 297 mm |
| QR code | decodes from the print file |

Everything else is unchanged from `poster_A3_v2`.

## Files

- **Print:** `poster_A3_v3.pdf` (print at 100% / Actual size on A3)
- **Edit:** `poster_A3_v3.pptx`
- **Previews:** `poster_A3_v3_preview_1.png` (plus quadrants 2-5), `poster_A3_v3_print_150dpi.png`
- **Scripts:** `poster_assets/build_poster_A3_v3.py`, `render_poster_A3_v3.ps1`, `verify_poster_A3_v3.py`

`poster_A3` and `poster_A3_v2` are unchanged.
