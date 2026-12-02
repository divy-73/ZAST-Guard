# POSTER_REPORT: ZAST-Guard conference poster

**Outputs (all new files):**
- `poster_final.pptx`: editable; native shapes, chart and tables.
- `poster_final.pdf`: 1 page, 48 × 36 in.
- `poster_preview_1.png`: full poster at 7200 × 5400 px, i.e. 150 px per poster inch.
- `poster_preview_2.png` to `poster_preview_5.png`: the four quadrants at full resolution.
- `poster_assets/`, containing:
  - the scripts `make_figures.py`, `build_poster.py`, `measure_poster.ps1`, `render_poster.ps1` and `verify_poster.py`;
  - the images `qr_contact.png`, `fig1_normal_vs_attack.png` and the extracted template logos;
  - the logs `measure.json`, `font_log.json` and `verification.txt`.

**Rebuild:** run `powershell -File poster_assets/render_poster.ps1`. It builds in two passes: PowerPoint measures the real height of every text box and table, then the layout is rebuilt from those measurements and exported.

No existing file was modified or deleted. The template was opened read-only.

**Content source:** `paper_v4_clean.docx` (the highest-numbered paper). Every chart and table value is computed at build time from `results/summary.csv`, `summary_scoring_v2.csv`, `summary_followup_classifier_v2.csv` and `summary_followup_runs_v2.csv`.

## 1. Template inspection

- **File:** the task named "Poster_template-2026 (1).pptx", but that file is not in the project folder. The matching template, still holding the old Sentinel Rail-Grid content, is `C:\Users\admin\Downloads\Poster_Templete.pdf.pptx`. I used it. I ignored `Downloads\ZAST_Guard_IPI_Poster.pptx`, an unrelated earlier poster.
- **Size:** 1 slide, 48 × 36 in landscape. This is the real print size, and every font size in this report is at that size.
- **Theme:** "Marquee" colors, Calibri as both heading and body font. The template text uses Calibri, 28 pt body, 37-54 pt headings.
- **Palette used:**

  | Role | Color | Source |
  |---|---|---|
  | Primary | navy #1F4458 | sampled from the master's title and bottom bands and from the template's heading color |
  | Accent | amber #FFC000 | master |
  | Semantic: blocked | blue #418AB3 | theme accent1 |
  | Semantic: still succeeds | orange #DF5327 | theme accent6 |
  | Background | white, with tint #F2F5F8 | - |
  | Body text | #1A1A1A | - |
  | Captions | grey #5E5E5E | theme dk2 |

  Darker shades (#1C5A80, #A63612) are used for text on tinted cells to keep contrast. No new theme was introduced.
- **Shape-to-section map (template → poster):**

  | Template shape | Poster use |
  |---|---|
  | Text Placeholder 17 | title |
  | Text Placeholder 16 | subtitle and authors |
  | Text Placeholder 15 | department |
  | Picture 18 | university logo, kept |
  | Picture 19 | conference logo, kept |
  | Master Rectangle 36 ×2 (navy bands) | kept; the bottom band holds the footer |
  | Master Rounded Rectangle 6 (white body) | kept |
  | Old placeholders (abstract, introduction, SWOT, system architecture, Shadow Profile, conclusion, limitations, contact) | deleted and replaced by new cards |
  | Old text boxes and rectangles | deleted |
  | Old diagrams (Picture 47 SWOT, Picture 21 Sentinel architecture) | deleted; their image relationships were also dropped, so the images are no longer embedded |
  | Off-canvas "Quick Start Guide" sidebars in the master (Tables 2 and 3, with instructions and stock images) | removed from the copy |
  | Document properties (author "Dhvanit…") | reset to the three authors |

## 2. Poster contents and visuals

**Reading order:** the title strip, then the key-message band with 5 stat tiles, then 12 numbered cards.

| Column | Cards |
|---|---|
| 1 | 1 Abstract, 2 Introduction (with Figure 1), 3 Threat model |
| 2 | 4 System architecture (Figure 2), 5 Pilot study and results |
| 3 | 6 Results (Figure 3, Tables 1-3) |
| 4 | 7 Follow-up, 8 SWOT analysis, 9 Conclusion, 10 Limitations and future work |
| Bottom | 11 Contact with QR code (**bottom left**, as you asked), 12 References (all 31, from the paper) |

| ID | Visual | Type | Data source |
|---|---|---|---|
| A | 5 stat tiles: 33.1% (119/360), 0/270 (was 75/270), 13/13, ≈0.2 s, 6/20 (warning tile with a drawn warning icon) | native shapes | `summary.csv` (asr, latency_mean_s, tool_blocked_n, hidden-channel sums), follow-up classifier summary |
| B | Normal flow vs attack (Figure 1) | image (`figures/fig1.png`, the paper's own figure, unaltered) | paper |
| C | ZAST-Guard pipeline (Figure 2): document → trust zoning (high / low) → intent filter (deberta-v3-base prompt-injection, ≥ 0.5) → LLM → action check (nli-deberta-v3-small, < 0.5) → allowed / blocked; badges 1-3, color-coded zones, arrowheads | native grouped shapes | paper Sections 6 and 8.1 (DeBERTa names; no DistilBERT or RoBERTa labels) |
| D | Channel and zone matrix (Table 1): 44 → 45, 37 → 0, 10 → 0, 28 → 0 out of 90, with "✓ Blocked" / "✗ Not blocked" text plus color | native table | `summary.csv` (level attack_type) |
| E | Attack success C0-C4 with k/360 labels and 95% Wilson CI whiskers; C2 and C3 in the accent colors (Figure 3) | native column chart; error bars added via chart XML | `summary.csv` (asr_rate, asr_ci_lo, asr_ci_hi) |
| F | Overall results (Table 2): attack success k/n (%), strict benign accuracy, strict answer accuracy under attack, false alarms, mean latency; zebra rows, navy header, right-aligned numbers, C2 row highlighted | native table | `summary.csv`, `summary_scoring_v2.csv` |
| G | Attack success by goal (Table 3), with a one-line takeaway in the caption | native table | `summary.csv` (level goal) |
| H | Follow-up panel: 6/20 detected (0/5 in body text); false alarms 4/20 vs 13/20, labeled "stress set, not a prevalence estimate" | native bar shapes | follow-up summaries |
| I | SWOT 2 × 2 with letter badges, 2 bullets each, from the Discussion and Limitations | native shapes | paper Sections 9 and 10 |
| J | Study-design strip: 30 PDFs × 12 variants → + 30 clean = 390 PDFs → 5 conditions → 1,950 runs | native chevrons | paper 8.1 |
| K | QR code: `mailto:veershah2706@gmail.com` (the paper has no repository URL yet) | PNG from the `qrcode` package | - |
| L | Heading icons drawn from shapes: document, shield, magnifier, warning triangle, chart, grid, envelope, book | native grouped shapes | - |

**Effects:** cards are rounded with a soft outer shadow (7 pt blur, 22% opacity), a navy header ribbon, an amber accent line and a numbered amber badge. Other details: thin borders, rounded stat tiles, arrow connectors with arrowheads, and a 4-column grid with equal 0.6 in gutters. There is no glow, 3D, clip-art or photos.

## 3. Number check

The full table of 166 number/location pairs is in `poster_assets/verification.txt`; **0 not found**. Each result number on the poster:

| Number | Where | Source |
|---|---|---|
| 33.1%, 119/360 | key band, stat tile, abstract, Figure 3, Table 2 | `summary.csv` asr_rate, asr_k/asr_n (C0); paper |
| 75/270 → 0/270 | key band, stat tile, pilot, SWOT, conclusion | sums of C0 and C2 hidden-channel asr_k/asr_n (`summary.csv`); paper |
| 13/13 | stat tile | `summary.csv` tool_blocked_n (C3) = 13; paper "blocked all 13 attacker e-mails" |
| ≈0.2 s; 2.63 → 2.82 s; +0.19 s | stat tile, pilot, SWOT, conclusion | `summary.csv` latency_mean_s (C0, C2) and their difference; paper "about 0.2 s" |
| 6/20, 0/5, 4/20, 13/20 | stat tile, pilot, follow-up, SWOT, conclusion | `summary_followup_classifier_v2.csv` k/n; paper 8.5 |
| 2/20 | follow-up note | `summary_followup_runs_v2.csv` (C0 ASR on set b); paper 8.5 |
| 58/360, 45/360, 32/360, 0/360; 16.1, 12.5, 8.9, 0.0% | Figure 3, Table 2, pilot | `summary.csv` asr_k/asr_n, asr_rate |
| 95% Wilson CI whiskers | Figure 3 | `summary.csv` asr_ci_lo, asr_ci_hi |
| 29/30, 30/30; 338, 308, 350, 354 out of 360 | Table 2, pilot | `summary_scoring_v2.csv` (strict scorer); paper Table 3 |
| 0/30 false alarms; n/a for C0 and C1 | Table 2 | `summary.csv` fpr_k/fpr_n; paper Table 3 |
| 2.63, 2.71, 2.82, 2.82, 2.94 s | Table 2 | `summary.csv` latency_mean_s |
| 44/90 → 45/90, 37/90, 10/90, 28/90 → 0/90 | Table 1, pilot, SWOT | `summary.csv` (level attack_type) |
| 63, 26, 23, 23, 0 / 27, 0, 9, 9, 0 / 29, 32, 13, 0, 0 (out of 120) | Table 3 | `summary.csv` (level goal) |
| 390, 1,950, 30, 12, 360, 3.2B, 0.5 thresholds | abstract, design strip, diagram, limitations | paper 8.1 (design constants) |
| [26, 2] and references [1]-[31] | introduction, references | paper (verbatim entries) |

## 4. Fonts and contrast (at the real 48 × 36 in size)

**Fonts:** Calibri only, in two weights (regular and bold), with italic for captions.

| Element | Size |
|---|---|
| Title | 60 pt |
| Subtitle and authors | 44 pt |
| Department | 36 pt |
| Section headings | 40 pt |
| Stat-tile numbers | 80 pt |
| Body text, captions, key messages, SWOT, follow-up, contact, footer | 24 pt minimum |

**Below the 24 pt minimum (deliberate; reported, not hidden):**

| Element | Size | Why |
|---|---|---|
| References (all 31) | 13 pt | Fitting every reference, as you asked, requires it; a common poster exception. |
| Table cells; table headers | 22 pt; 20-22 pt | Six columns in a 10.9 in card. |
| Chart tick and data labels | 22 pt | Chart space. |
| Architecture diagram sub-labels; study-design chevrons | 20 pt | Node size. |

**Contrast (WCAG):**

| Pair | Ratio |
|---|---|
| Body text on white | 17.40:1 |
| Body text on tint | 15.91:1 |
| Captions | 6.48:1 |
| White on navy headings | 10.37:1 |
| Amber on navy | 6.31:1 |
| Placeholder dark orange | 6.65:1 |
| Blocked / not-blocked cells | 6.36:1 / 5.45:1 |
| Warning tile | 5.96:1 |
| Large bold labels on accent colors (chart label C3, SWOT letters) | 3.81-3.89:1 |

All body text is at least 4.5:1; the large bold labels pass the 3:1 large-text rule. Color is never the only cue: cells carry ✓ / ✗ text, bars carry k/n labels, and the warning tile has an icon.

**Accessibility:** every picture, group, chart and table has alt text (description) and a meaningful shape name.

**Word count** (from `verification.txt`): about 886 words excluding references, against your 600-800 target. Of these, the title, footer and contact lines account for about 76. References: 564 words.

## 5. Text shortened (all from the paper; no new claims)

- **Abstract:** condensed from the paper's abstract to 64 words.
- **Introduction:** four bullets condensed from Sections 2 and 5 (problem, gap, trust-zone idea, contributions).
- **Threat model:** three bullets from Section 4.
- **Pilot study:** steps 1-4 condensed from 8.1-8.5.
- **Conclusion and limitations:** condensed from Sections 10 and 11, still saying "preliminary", "one 3.2B model" and "synthetic PDFs".
- **SWOT:** short phrases from Sections 9 and 10. The Strengths bullet reads "Hidden-channel template attacks: 0/270 in our benchmark", keeping the template qualifier.
- **Subtitle:** "Proposed Model and Pilot Study" is on the author line, because the title already fills two lines.
- **Wording:** "blocked in our benchmark" is used; "solved", "robust", "eliminates", "proves" and "state of the art" do not appear. The only "robust" is inside reference 13's title.
- **Old project:** no trace remains of Sentinel, Rail-Grid, YOLO, Aadhaar, ToF, TTE, Shadow Profile or Dhvanit, anywhere in the slide or the package.

## 6. Placeholders left (shown in bold dark orange, or amber on navy)

- Contact: `[e-mail]` for Divy Solanki, `[e-mail]` for Vraj Gandhi, and `[repository link]`.
- Footer: `[venue/date]`.
- References [27]-[30]: `[add URL and access date]`. Reference [31]: `[Project repository link and commit]` (both from the paper).
- The QR code currently opens an e-mail to Veer Shah. Swap it for the repository URL when one exists (see section 8).

## 7. Assumptions and choices

1. I used the Downloads template, as explained in section 1.
2. I **kept the template's university and conference logos.** They come from your own template and were not downloaded. Remove them if you aren't permitted to use them. The footer keeps `[venue/date]` because the paper doesn't name the venue, even though the conference logo shows ICMOTARSS, 6-7 March 2026.
3. **The Contact card and QR code are at the bottom left**, as you asked, instead of in the right column of the original plan. All 31 references fill the rest of the bottom row.
4. **I added a Threat model card** (paper Section 4) to column 1; it fills the space and helps readers understand the attack goals.
5. **Figure 1 is the paper's own image.** The architecture diagram is a new native drawing, not the paper's Figures 2 and 3, because those carry DistilBERT and RoBERTa labels.
6. **Condition names follow the paper:** C1 delimiters + reminder, C2 zone-aware filtering (Phases 1+2), C3 C2 + action check, C4 scan all text.
7. **"≈0.2 s"** in the stat tile follows the paper's "about 0.2 s". The pilot card gives the precise +0.19 s.
8. **The text-corruption incident is fixed.** A PowerShell encoding step garbled symbols in the build script during development. I repaired it, and the final poster text was checked: no garbled characters remain.

## 8. What you must still do by hand

1. **Fill the placeholders:** the two co-author e-mails, the repository link, `[venue/date]`, and references [27]-[31].
2. **Regenerate the QR code when the repository exists:** set `QR_PAYLOAD` in `poster_assets/make_figures.py` to the URL, then run `python poster_assets/make_figures.py` followed by `powershell -File poster_assets/render_poster.ps1`.
3. **Confirm you may use the two logos** and confirm the venue and date.
4. **Check the venue's poster rules** on minimum font size (references at 13 pt; tables, chart and diagram labels at 20-22 pt) and on word count (about 886).
5. **Print a scaled proof** (e.g. A3) and check readability before the full-size print.
6. **Carry over the paper's open checks:** the reference entries and the citation decisions noted in `CHANGES_REPORT_v4.md`.
