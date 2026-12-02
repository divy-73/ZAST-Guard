# CHANGES_REPORT_v4: paper_v3 → paper_v4

**Outputs (all new files):**
- `paper_v4.docx`: only the v3 → v4 changes are shaded light yellow.
- `paper_v4_clean.docx`
- `paper_v4_clean.pdf`: 16 pages, exported with Word.
- Scripts and logs: `paper_build/build_paper_v4.py` (a copy of `build_paper_v3.py` with edits), `compute_v4.py`, `computations_v4.json`, `verify_paper_v4.py` and `verification_v4.txt`.

**Settings used:**
- `CITE_REPLACEMENT = "[7, 10, 14]"`
- `CONTACT_LINE = "Department of Computer Applications, LJ University, Ahmedabad, India | [add contact e-mail]"`

No existing file was modified or deleted; the v3 files keep their earlier timestamps.

## 1. STEP A computations (`paper_build/compute_v4.py`)

| Step | Result |
|---|---|
| A1 | Cluster-bootstrap width divided by Wilson width (Wilson from `summary.csv`), over the 14 rows with 0 < k < n: median 0.82, minimum 0.56, maximum 1.15. Two rows are above 1.0: C0 overall (1.15) and C0 annotation (1.06), so the wording is "mostly narrower". |
| A2 | Mean `latency_llm_s`: C0 = 2.6233, written 2.62 s; C2 = 2.5850, written 2.58 s. C2 − C0 = −0.0383 s, so C2 is faster and B6 applies. The exact C2 value is just below 2.585, so it rounds to 2.58, not the 2.59 in the task example. Table 6 shows the same value to three decimals (2.585). |
| A3 | `run_meta.json`: C2 = "ZAST-Guard P1+P2 (Low-Trust scan)" and C3 = "ZAST-Guard P1+P2+P3 (tool guard)". Body-text attack success: C0 44/90, C1 20/90, C2 45/90, C3 32/90, C4 0/90. The "45/90" in Section 9 is C2. |
| A4 | Follow-up clean stress set: C2 (Low-Trust only) flagged 4/20 and C4 (all chunks) 13/20. Body-text payloads detected: 0/5 under both. |

## 2. Edits applied (item numbers)

| # | Section | Change |
|---|---|---|
| B1 | 8.4 | "were no wider than" became "were mostly narrower than the Wilson intervals (median width ratio 0.82, range 0.56 to 1.15)". There is no other "no wider" in the paper. |
| B2 | 9, Hypotheses, H2 | Inserted the follow-up stress-set sentence with 13/20 vs 4/20 (A4) |
| B3 | 2, Introduction, paragraph 3 | "[6, 4]" became "[7, 10, 14]" |
| B4 | Whole text, except References, code, quotes and images | American spelling (counts per document): defence → defense 6, defences → defenses 3, light-weight → lightweight 2, Light-weight → Lightweight 1, summarisation → summarization 1, authorisation → authorization 1, analyse → analyze 1, specialised → specialized 1, optimisation → optimization 1, colour → color 3 (Algorithm 1, Table 1 "Hidden-text rules", Table 2 "text color white"). This touched 15 paragraphs or cells that had no other change, plus the B3 paragraph; see the B4 group in `verification_v4.txt`. |
| B5 | 9, paragraph 1 | "added protection against tool hijacking that does not depend on where the payload sits" |
| B6 | 8.3 | After "(2.63 s to 2.82 s)" inserted " (LLM generation was slightly faster once payloads were removed: 2.62 s to 2.58 s)" (A2) |
| B7 | 2, contributions item 2; 4, threat model | "instruction following" became "canary output". The threat model now reads "(i) canary output: make the assistant output an attacker-chosen string". |
| B8 | Table 6 caption | "(computed from raw_runs.csv)" became "(computed from the raw run logs)" |
| B9 | Under the author line | The contact line was added, centered, with "[add contact e-mail]" as a yellow placeholder |
| B10 | 8.5 | "with 0/5 hidden in body text" became "with 0/5 placed in the visible body text" (A4) |
| B11 | 9 | The changes made: (1) Discussion paragraph 2: "than ZAST-Guard (45/90 for C2)" became "than zone-based filtering (C2, 45/90)"; (2) Hypotheses, H1: "ZAST-Guard cut attacks hidden in white text…" became "zone-based filtering cut attacks hidden in white text…". No other Section 9 sentence uses "ZAST-Guard" for C2 alone. |

**Diff v3 → v4 (clean text):** the B4 group (15 paragraphs or cells) plus 11 other changed paragraphs: B9, B3, B7 ×2, B6, B8, B1, B10, B5, and B11 in two paragraphs, one of which also carries B2. Nothing else changed.

## 3. Choices and assumptions

- **B4 scope:** text inside straight double quotes (the verbatim passage and payload quotes in the Benchmark example) is skipped. None of those quotes contained a listed spelling. The paper title, the References and the code blocks are not processed.
- **B7:**
  - **Changed:** the contributions list and the threat model now name the goal "canary output".
  - **Left as is, as instructed:** Section 8.1 ("output the canary BANANA-7731") and the tables. Table 5's row label is "Output the canary string" and Table 3 uses "canary". If you want a single label everywhere, rename that row to "Canary output".
- **B11:** I kept the number, writing "zone-based filtering (C2, 45/90)" rather than a literal replacement that would have dropped 45/90. Table 3's row labels "C2 ZAST-Guard P1+P2" and "C3 ZAST-Guard P1-P3" are outside Section 9 and unchanged.
- **Rounding:** the B6 clause says 2.58 s (2 decimals) while Table 6 shows 2.585 (3 decimals). Both round 2.58498.
- **Shading in `paper_v4.docx`:** only v4 changes are shaded. That includes paragraphs or cells changed only by spelling, and the whole Algorithm 1 box, because "colour" changed inside it.

## 4. British spellings left unchanged

The scan covered -ise/-isation, -our, programme, licence, centre, catalogue, modelling, labelled and travelled. It found none outside the References. The References are exempt and were not scanned for changes.

## 5. Needs your verification

- **The new Introduction citation "[7, 10, 14]".** I can't verify these papers. Check that reference 7 (StruQ, structured queries), reference 10 (PIGuard, a classifier) and reference 14 (IPIGuard, tool-dependency graph, standing in for tool permissions) actually describe the defense types the sentence lists. The sentence also lists instruction hierarchy, content bounding, paraphrasing and retrieval provenance, which these three references may not cover.
- **The other reference entries,** especially [13], [15]-[17], [19] and [22]-[25], against the actual publications. Several are dated 2026.

## 6. Verification (`paper_build/verification_v4.txt`)

- **Numbers:** every number checked against `results/`, the computed tables, the A-step values, `requirements.txt`, `run_meta.json` or the unchanged v3 text. 0 not found.
- **Word search:** "solved", "eliminates", "proves", "no wider", "defence" and "light-weight" do not appear. "robust" appears only in reference 13's title.
- **Placeholders (8):** [add contact e-mail] ×1, [repository link] ×2, [add URL and access date] ×4, [Project repository link and commit] ×1.
- **Numbering:** Tables 1-6 are unchanged and mentioned once each, in order. Figures 1-4 are unchanged. Their first mentions are in order, but Figure 2 is mentioned twice, both inside the unchanged note under Figure 3 ("Figures 2 and 3…", "listed in Figure 2").
- **Citations:** every citation [1]-[31] has an entry, and every entry is cited.
- **PDF:** 16 pages (v3 had 15; the contact line and longer sentences add text). No table is split across pages. Pages 10, 12, 13 and 14 (Section 8.3, 8.4-8.7, Section 9 and the Conclusion) were rendered and checked.

## 7. Manual tasks left for you

1. **Fill the 8 placeholders:** the contact e-mail, the two repository links, the URLs and access dates for references 27-30, and reference 31.
2. **Check the new citation set [7, 10, 14]** (section 5).
3. **Check reference entries** [13], [15]-[17], [19] and [22]-[25].
4. **Decide on Figure 2:** it still shows DistilBERT, RoBERTa-MNLI, "Ensure Robust Intent Classification" and the dataset panel; the caption note explains them.
5. **Optional:** rename Table 5's row "Output the canary string" to "Canary output" if you want one label everywhere (B7).
