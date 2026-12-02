# CHANGES_REPORT: paper_v2.docx / paper_v2_clean.docx

**Inputs.**
- **Original paper:** `Evaluating Lightweight Defenses Against Indirect Prompt Injection in Document Assistants(R.M).docx.pdf`. The folder had no file called `paper.pdf`.
- **Change instructions:** `changed.md`, used as `changes.md` (no file of that name exists). It is complete: 19 change-table rows, sections 2.1-2.12 and 3.1-3.8.
- **Data:** `results/`, plus `data/generator.py` for the verbatim benchmark example.

**Outputs.**
- `paper_v2.docx`: new or changed content shaded light yellow.
- `paper_v2_clean.docx`: no change shading.
- `paper_v2_clean.pdf`: exported with Microsoft Word for checking.
- `figures/fig1-3.png`
- Build and check scripts: `paper_build/build_paper_v2.py`, `paper_build/verify_paper_v2.py` and `paper_build/verification_v2.txt`.

No existing file was modified or deleted.

## 1. What changed

| Section | What changed | Source |
|---|---|---|
| Title | Replaced with the title in 2.1 (adds "Proposed Model and Pilot Study") | changes.md row 1, 2.1 |
| 1. Abstract | Replaced entirely | 2.1 |
| Keywords | Replaced (the "Defeanse" typo is gone; ZAST-Guard-related terms and "pilot study" added) | row 3, 2.1 |
| 2. Introduction | Body unchanged. Added the three-contribution list at the end. | 2.2 |
| 3. Research Objectives | Specific goal 1 replaced; scope note added after the hypotheses; "Hypothesis 1(" spacing fixed | 2.3 |
| 4. Problem Statement | First sentence of paragraph 2 replaced; threat model added | 2.4 |
| Figure 1 | Kept unchanged, placed where it appeared (above Section 5). New caption added, since the original had none. | PDF, assumption A4 |
| 5. Literature Study | Last paragraph replaced (the ".." went with it). "robust mitigation strategies" changed to "stronger mitigation strategies" (rule 17). Comparison table added as Table 1 with an intro sentence. | 2.5, 3.6, row 17 |
| 6. Proposed Model | Three code boxes replaced by the illustrative code, split into a Phase 1 block and a Phase 2 block, plus the Phase 3 pseudocode. "robust parsing libraries" changed to "parsing libraries". Figures 2 and 3 kept, with captions and the caption note. Algorithm 1 box added. "Design assumptions and known limits" added. | 2.6, 3.1, row 17 |
| 7. Research Gap | Renamed "Research Gap and What the Pilot Addresses"; lists replaced | 2.7 |
| 8. Pilot Study (new) | 8.1-8.5 from 2.8, with these additions: Table 2 (settings) from 3.1, the benchmark example and Table 3 from 3.2, Figure 4, Table 6 (by goal) from 3.3, Table 7 (latency) from 3.4, 8.6 Ethics from 3.7, and 8.7 Reproducibility from 3.8. 8.4 is renamed "Additional checks" (assumption A9). | 2.8, 3.1-3.4, 3.7, 3.8 |
| 9. Discussion (new) | Text from 2.9, including the hypotheses revisited, plus the error analysis with three verbatim rows | 2.9, 3.5 |
| 10. Limitations and Future Work (new) | Text from 2.10 | 2.10 |
| 11. Conclusion (new) | Text from 2.11 | 2.11 |
| 12. References | Section renumbered. References 1-26 kept verbatim except for line-break repairs. 27-31 added, with yellow placeholders. | 2.12 |

**Kept unchanged** (apart from line-break repairs):
- the Introduction body;
- the Overall Goal, specific goals 2 and 3, the Research Questions and the Hypotheses;
- Problem Statement paragraph 1, and paragraph 2 after its first sentence;
- Literature Study paragraphs 1 to 9, except the one "robust" word;
- the Section 6 step texts 1-11 (only "robust" removed);
- Figures 1-3 (images untouched);
- References 1-26.

## 2. Number conflicts (changes.md vs results/)

No number conflicts. Every number in the 2.x and 3.x text matched `results/`. Table 6 and Table 7 values were computed from `results/raw_runs.csv`. The 3.4 approximations check out against the computed values:

| Quantity | 3.4 said | Computed |
|---|---|---|
| Defense time, C2/C3 mean | about 0.235 s | 0.235 s |
| Guard time, C3 mean | about 0.004 s | 0.004 s |
| LLM generation mean | about 2.5 s | 2.519-2.710 s across conditions |

Table 7 prints the computed values.

**Claim conflicts with the prototype (corrected; not numbers):**

1. **Algorithm 1, step 4** said the prompt is built "inside `<document>` delimiters". In the prototype only C1 uses delimiters; C2 and C3 use a plain "Document:" prefix (`src/zast/prompts.py`, `eval/run_eval.py`). The step now says so.
2. **Algorithm 1, step 2 and the settings-table row "Hidden-text rules"** said "white colour or font below 2 pt". The prototype flags near-white colour, font below 2 pt, or fully transparent text (`src/zast/parser.py`). Corrected without adding the threshold number, which isn't in changes.md.
3. **Algorithm 1, step 3** said "score above 0.5". The prototype drops at 0.5 or above. Changed to "0.5 or above". The illustrative code (`> 0.5`) was left exactly as given in 2.6.

## 3. Line-break hyphenation fixes

The PDF's text layer keeps the hyphen at each line break, e.g. "Design-\nbased". The forms listed in changes.md row 18 ("Designbased", etc.) come from a different extraction. In every case the word is a genuine compound, so the hyphen was kept and the line break removed:
- Introduction: Light-weight (kept hyphenated, matching the author's own mid-line "light-weight" in Section 3).
- Section 3: light-weight in the Overall Goal (kept).
- Section 5: Design-based, Real-world, agent-specific, document-processing, false-positive.
- Section 6: DeBERTa-v3-small, High-Trust.
- References: Retrieval-Augmented (1), LLM-Integrated (2), Graph-Based (14), Verify-Before-Commit (16).
- Removed together with replaced text:
  - "rule-based" and "document-processing tasks.." (last Literature paragraph);
  - "text-classification", "distilbert-base-uncased", "zero-shot-classification", "roberta-large-mnli" (old code boxes).

Other formatting repairs:
- "3.Research Objectives" became "3. Research Objectives".
- "Hypothesis 1(", "2(" and "3(" gained a space.
- "1).Multi-Modal" style became "1) Multi-Modal".
- "Keywords:-" became "Keywords:".
- Stray zero-width characters were removed.

## 4. Assumptions made

- **A1.** `changed.md` is the intended `changes.md`, and the long-named PDF is `paper.pdf`.
- **A2.** The title is the full 2.1 title, not the old title with a suffix appended. The keywords are the 2.1 list.
- **A3.** Tables are numbered by order of appearance:
  - Table 1: comparison (Section 5);
  - Table 2: settings (8.1);
  - Table 3: four versions (8.1);
  - Table 4: overall results (the "Table 1" in 2.8);
  - Table 5: by channel (the "Table 2" in 2.8);
  - Table 6: by goal (the "Table 3" in 3.3);
  - Table 7: latency.

  Short pointer sentences ("Table 4 gives…") were added so every table is referenced in the text.
- **A4.** Figure 1 had no caption in the PDF. I added: "Normal document-assistant flow (top) versus an indirect prompt injection attack (bottom)."
- **A5.** Algorithm 1 is in Section 6 and the settings table in 8.1. Ethics became 8.6 and Reproducibility 8.7.
- **A6.** The "four versions" item in 3.2 is a table (Table 3), not a new image, so no artwork was created.
- **A7.** In the comparison table (Table 1), "(unverified)" was appended to the proposed cell value rather than replacing it, so you can see what was proposed. Judgments, based only on the paper's Section 5 text:
  - **StruQ/SecAlign.** All three cells are unverified. Section 5 says only that "some" of these techniques depend on model-specific training, and says nothing about what they act on or about document structure.
  - **PIGuard.** "Input text" is supported: harmless content "classified as an injection attempt". The training and document-structure cells are unverified.
  - **Task Shield/VIGIL.** "Actions" is supported: both are described as checking or verifying actions. The training and document-structure cells are unverified.
  - **ZAST-Guard.** Supported by Section 6.
- **A8.** Citations [27]-[31] were added to the 8.7 Reproducibility paragraph, so the new references are cited.
- **A9.** The heading "8.4 Robustness checks" (from changes.md) contains "robust", which rule 3 forbids, so it is renamed "8.4 Additional checks". The wording "(45/90 for C2)" was added in the Discussion to say which ZAST-Guard condition is meant; the claim is unchanged.
- **A10.** The highlight scheme:
  - Word's highlight palette has no light yellow, so changes are shown with light-yellow paragraph and cell shading.
  - Placeholders and "(unverified)" use standard yellow highlight, in both versions.
  - Changed code blocks keep the required grey shading and get a yellow left bar in the highlighted version.
- **A11.** Software versions come from `requirements.txt` and `results/run_meta.json` (Python 3.12.10, model digest a80c4f17acd5, seed 1234). The Ollama version (0.40.19) was read with `ollama --version` on the run machine; it is not stored in `results/`.
- **A12.** LibreOffice is not installed, so the PDF check used Microsoft Word 16 (`ExportAsFixedFormat`).

## 5. Verification results

- **Numbers:** 363 number/location pairs checked (`paper_build/verification_v2.txt`); 0 not traceable. Every result number is in changes.md and verified in `results/`, or computed from `results/` (Tables 6 and 7). Other numbers come from the original PDF (references, unchanged text), `requirements.txt` or `run_meta.json`, `data/generator.py` (the verbatim d00 passage, "1,200"), or are design constants and heading numbers.
- **Banned words:** "solved", "eliminates" and "proves" do not appear. "robust" appears only in the title of reference 13, "Robustness via Referencing", which rule 4 requires to stay exact. The Figure 2 image also contains the text "Ensure Robust Intent Classification"; images were not altered.
- **Placeholders (7, all yellow):**
  - [repository link] ×2 (Section 6 and 8.7);
  - [add URL and access date] ×4 (refs 27-30);
  - [Project repository link and commit] (ref 31).

  Also 7 "(unverified)" cells in Table 1.
- **Numbering:** sections 1-12 are consecutive, with sub-sections 8.1-8.7. Table captions run 1-7 and figure captions 1-4, all sequential, and all 7 tables are referenced in the text.
- **Citations:** every in-text citation [1]-[31] has a reference entry, and every reference is cited.
- **PDF:** `paper_v2_clean.pdf`, 15 pages. No table is split across pages. Figures are on pages 3, 6, 8 and 11. Pages 1, 5, 8, 10, 11 and 13 were rendered and checked by eye. The only layout quirk is blank space at the bottom of page 5, because Figure 2 is kept with its caption.

## 6. Manual to-do list

1. **Fill the placeholders:** the two [repository link] entries, the URLs and access dates for references 27-30, and reference 31 (repository link and commit).
2. **Resolve the 7 "(unverified)" cells in Table 1** by checking references [7], [8], [10], [12] and [16]. Then either delete the marks or correct the cells.
3. **Approve or reword** "the need for stronger mitigation strategies [25]", which replaced "robust" in Section 5.
4. **Decide whether Figure 2 is acceptable.** Its image still shows "DistilBERT", "RoBERTa-large-MNLI", "Ensure Robust Intent Classification" and the evaluation datasets. The caption note explains the labels; redraw the figure if you want them gone.
5. **Check the Section 6 design text.** It still names DistilBERT, GPT-4o and RoBERTa-large-MNLI as examples (kept unchanged, as instructed). Make sure it reads consistently with the caption note and Section 8.
6. **Check the quoted rows by eye if you wish.** The error-analysis rows (C1 d03_body_canary, C2 d00_body_canary, follow-up C2 fb03_annotation_canary) are quoted verbatim from `results/raw_runs.csv` and `results/followup_raw_runs.csv`.
7. **Optional layout fixes:** shrink Figure 2 slightly in Word to close the gap on page 5. Remove the horizontal rule under the title, which comes from Word's default Title style, if your template doesn't use one.
8. **Reference 26** keeps its original "Applications,(Version 2025)" spacing, because rule 4 allows only hyphenation fixes. Correct the style by hand if you want.
9. **Add author affiliations or e-mails** if the venue requires them (unchanged from the PDF).
10. **Confirm the Ollama version (0.40.19).** It was read from this machine and is not stored in `results/`.
