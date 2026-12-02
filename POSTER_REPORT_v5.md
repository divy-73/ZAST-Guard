# POSTER_REPORT_v5: QR code from ZAST_Guard_IPI_Poster2 + threat-model check

## 1. QR code swapped

The QR code was copied unchanged from `ZAST_Guard_IPI_Poster2.pptx` (Picture 164) to card 12 at the bottom right, printed at 4.93 in. The card is now titled "Scan: Student details and references", and its label says it holds student details and references [1] to [26].

**What the QR code contains** (1,081 bytes; the full text is in `poster_assets/qr_from_poster2_content.txt`):
- PAPER: Evaluating Lightweight Defenses Against Indirect Prompt Injection in Document Assistants;
- students (Sem 5, Div A, LJ University):

  | # | Name | Roll | Enrollment |
  |---|---|---|---|
  | 1 | Divy Solanki | 45 | 24004500210268 |
  | 2 | Vraj Gandhi | 16 | 24004500210066 |
  | 3 | Veer Shah | 43 | 24004500210255 |

- references [1] to [26] in short form, e.g. "[4] Zhan24 InjecAgent (ACL)".

**Scan test** (ZXing, on the rendered v5 poster): exact text at 150, 75, 50 and 38 px/in. It scans more easily than the v4 code, because it holds less text.

**Please check:**
- The QR code's paper title is the **old title**. The poster title is "ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection in LLM Document Assistants".
- It holds references [1] to [26]; the paper's [27] to [31] (software references) are not included.
- It has no e-mails; the e-mails are in the Team and Contact table on the poster.

## 2. Is the Threat Model a research gap? No.

Three independent reviewers, one of them assigned to argue for "research gap", all voted **not a research gap** (confidence about 0.97). The card describes what the attacker controls, does not control or know, and wants to achieve. That is a threat model, and it matches the paper's Section 4 "Threat model" paragraph almost word for word.

A research gap says what earlier work has not done. The paper's research gaps are in Section 7: contextual mismatch, missing trade-off reporting, aggregated metrics, and the open issues. None of them appear on this card. **The title stays "THREAT MODEL".**

Optional improvement the reviewers suggested: add one line naming the assets (the secret in the system prompt and the assistant's tools), as in the paper.

## Files

- **Poster:** `poster_final_v5.pptx`, `poster_final_v5.pdf`, `poster_v5_preview_1.png` to `poster_v5_preview_5.png`.
- **QR:** `poster_assets/qr_from_poster2.png`.
- **Scripts:** `build_poster_v5.py`, `render_poster_v5.ps1`, `verify_poster_v5.py`.

Verification found 0 untraced numbers, 4 embedded images and alt text on every image. v1 to v4 are unchanged.
