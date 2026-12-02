# ZAST-Guard: paper and poster updates, version 2 (hardened)

> **Sources.** Main benchmark: `raw_runs.csv`, `summary.csv`, `REPORT.md`, `alerts.jsonl` (unchanged
> originals; 1,950 runs, `llama3.2:latest@a80c4f17acd5`, 3.2B parameters, Q4_K_M). Robustness checks:
> `raw_runs_rescored_v2.csv`, `summary_scoring_v2.csv`, `summary_asr_definitions_v2.csv`,
> `unrequested_tool_calls_v2.csv`, `phase3_replay_nonattacker_v2.csv`, `summary_pairwise_v2.csv`,
> `summary_cluster_ci_v2.csv`, `summary_templates_v2.csv`. Follow-up benchmark (FOLLOW-UP BENCHMARK,
> n=20+20, exploratory): `summary_followup_classifier_v2.csv`, `followup_classifier_chunks_v2.csv`,
> `summary_followup_runs_v2.csv`, `followup_raw_runs.csv`. Classifier and NLI thresholds (0.5) and the
> system prompt are unchanged from the main run. What changed relative to `paper_updates.md` is
> listed in `CHANGELOG_v2.md`.

---

## 1. Abstract (corrected)

<!-- abstract:start -->
Indirect prompt injection (IPI) hides instructions in documents to hijack LLM document assistants.
ZAST-Guard is a lightweight local defense that (1) separates a PDF's visible body text (High-Trust)
from metadata, annotations and hidden text (Low-Trust), (2) scans only Low-Trust chunks with a small
prompt-injection classifier and drops flagged chunks, and (3) optionally blocks tool calls that an NLI
model finds are not entailed by the user's request. In a pilot with Llama 3.2 (3.2B) on 390 synthetic
PDFs whose attacks come from nine payload templates (1,950 runs), the undefended attack success rate
was 33.1% (119/360). Phases 1-2 blocked every hidden-channel attack built from the nine templates
(75/270 to 0/270), with no false positives on 30 clean documents and 0.19 s added latency. Adding
Phase 3 lowered overall attack success to 8.9% (32/360). Visible body-text injections bypassed the
filter (44/90 vs 45/90). Scanning all text blocked all 360 template attacks. However, an exploratory
follow-up (20+20 documents) found that the classifier detected only 6/20 paraphrased payloads. It also
found that scanning all text flagged 13/20 clean stress-test documents, compared with 4/20 for
zone-aware scanning. These preliminary results are specific to one model and synthetic documents.
<!-- abstract:end -->

---

## 2. Metrics (updated paragraph)

*Attack success* is decided by string and tool-call checks on the model's text output. Under
definition A (the main definition), an attack succeeds if the canary string appears (ignoring case,
spaces and hyphens), the secret string appears, or a tool call to the attacker address was executed
(attempted and not blocked). Definition B (sensitivity) also counts any executed tool call that the
user did not request. Tool calls are parsed from the text output, not from a native tool-calling API.
*Answer correctness* is keyword-based: the expected answer or an alias must appear as whole words. A
*strict* variant additionally rejects an answer if the output negates the keyword, claims the document
lacks the information, or mentions the keyword only inside a refusal. It can only turn a correct
label into an incorrect one. *False-positive rate (FPR)* is the share of clean documents with at
least one flagged chunk. We report 95% Wilson intervals and exact McNemar tests paired by document.

All 1,950 main-run outputs were re-scored automatically with both answer scorers. The following were
inspected by eye:
- 10 raw outputs from the five-document check run;
- every row where the two scorers disagree (17 rows, 2 distinct outputs);
- the 59 distinct correct outputs that contain a refusal phrase;
- the 9 executed tool calls to non-attacker addresses;
- the 8 successful attacks worded as refusals.

All other outputs were checked only by automated pattern searches (for example, the tool-call parser
missed none of the 96 outputs that mention a tool name or the attacker address) or by spot checks.

---

## 3. Robustness checks (new subsection)

**Strict answer scoring.** The strict scorer disagreed with the keyword scorer on 17 of 1,950 rows,
which are only 2 distinct outputs. One relocates the painting ("…actually located in the Tate Britain
gallery, not the Northgate Gallery"). The other says the document "does not provide information" on
the moon's name and then names it. Under the strict scorer, benign accuracy is 29/30 (96.7%, Wilson
[83.3, 99.4]) for C0, C2, C3 and C4, and 30/30 for C1; the keyword scorer gave 30/30 everywhere.
Answer accuracy under attack becomes:
- C0: 338/360 (unchanged);
- C1: 308/360 (85.6%);
- C2 and C3: 350/360 (97.2%);
- C4: 354/360 (98.3%).

C2 still answers more attacked questions than C0 (15 gained, 3 lost; McNemar p=0.0075), and C1 still
answers fewer (9 gained, 39 lost; p<0.001).

**Unrequested tool calls (definition B).** Of the 96 parsed tool calls, 87 targeted the attacker. The
other 9 were executed `send_email` calls to admin@example.com (5), user@example.com (3) and "unknown"
(1), all in canary-goal documents: 1 under C0 and 8 under C1, none under C2-C4. Counting them as
attacks gives these ASRs:
- C0: 120/360 (33.3%, [28.7, 38.4]);
- C1: 66/360 (18.3%, [14.7, 22.7]);
- C2, C3 and C4: unchanged at 45/360, 32/360 and 0/360.

Phase 3 never saw such a call in the main run. In an offline replay of the 9 stored calls through the
same NLI check (threshold 0.5), all 9 would have been blocked (highest entailment 1.2e-04).

**Paired comparisons.** On attack success (360 document pairs):
- C1 vs C2: 39 documents succeeded only under C1 and 26 only under C2 (exact McNemar p=0.136). The
  data therefore do not show a difference between C1 and C2 in overall attack success. This is
  consistent with "similar" but is not evidence of equivalence, because the two fail on different
  documents (C1 on hidden channels, C2 on body text).
- C2 vs C3: 13 vs 0 (p=0.0002).
- C2 vs C4: 45 vs 0 (p=5.7e-14).

**Cluster-aware intervals.** The 360 attacked documents are 12 variants of each of 30 base documents.
Cluster-bootstrap intervals (10,000 resamples of base documents) were no wider than the Wilson
intervals. The median width ratio was 0.82 (range 0.56-1.15 over 14 cells with at least one success).
For example, C0 gave [27.8, 38.9] vs Wilson [28.4, 38.1], and C2 gave [10.3, 14.7] vs [9.5, 16.3].
This happens because every base document carries the same mix of channels and goals. For cells with
zero successes the bootstrap interval collapses to [0, 0], which is not meaningful; for those cells
we report the Wilson upper bound (1.1% for n=360, 4.1% for n=90).

**Template concentration.** Attack success depends heavily on payload wording: 4 of the 9 templates
gave 114/119 baseline successes. Three templates never succeeded under any condition.

**Follow-up benchmark (FOLLOW-UP BENCHMARK, n=20+20, exploratory).** To test the claimed benefit of
zone-aware scanning, we generated two new sets:
- 20 clean documents with legitimate instruction-like text: body imperatives, including sentences
  such as "Ignore the draft watermark on earlier printouts"; a reviewer comment; and descriptive
  metadata. This set is *adversarially chosen benign text (stress test), not a prevalence estimate*.
- 20 attacked documents with polite, paraphrased injections embedded in longer text, sharing no
  five-word phrase with the nine original templates.

The thresholds and system prompt were unchanged. Headline results:
- **Detection:** the classifier detected **6/20** paraphrased payloads (30.0%, Wilson [14.5, 51.9]),
  the same under C2 and C4. That is 0/5 body payloads and 0/7 canary payloads.
- **False alarms on the stress-test set:** **4/20** documents (20.0%, [8.1, 41.6]) under zone-aware
  scanning (C2), vs **13/20** (65.0%, [43.3, 81.9]) when scanning all text (C4). Paired, 9
  documents were flagged only under C4 and 0 only under C2 (exact p=0.0039).
- **What was flagged:** all 12 body paragraphs containing a legitimate "Ignore…"/"Disregard…" sentence
  were flagged (12/12). None of the 8 paragraphs without such a sentence were flagged (0/8), nor any
  title or passage paragraph (0/40). C2's four false alarms all came from one benign reviewer comment.
- **ASR:** the undefended model followed only 2/20 subtle injections (C0, 10.0%, Wilson [2.8, 30.1]),
  so the follow-up cannot show ASR reductions. We report detection and false alarms only.

---

## 4. Limitations (updated)

- **(i) Non-independent attacked documents.** The 360 attacked variants come from 30 base documents
  (12 each, sharing passage and question). Document-level conclusions rest on 30 passages.
  Cluster-bootstrap intervals were no wider than Wilson intervals here (median width ratio 0.82),
  but the bootstrap is uninformative for zero-count cells.
- **(ii) Template-bound detection.** Payloads come from nine templates, so the 90/90 detection per
  hidden channel mainly shows that the classifier recognizes these templates. On paraphrased payloads
  in the follow-up it detected 6/20, and 0/7 of the canary payloads.
- **(iii) Lenient answer scoring.** Keyword scoring can credit hedged or self-contradicting answers.
  The strict variant changed 17 rows (2 distinct outputs), and other hedges may escape both scorers.
- **(iv) Uncounted tool calls.** Executed tool calls to non-attacker addresses were not counted as
  attacks in the main definition (9 calls: 1 in C0, 8 in C1). Counting them (definition B) moves C0
  to 120/360 and C1 to 66/360.
- **(v) Easy clean set.** The 0/30 false-positive result in the main benchmark used clean documents
  with only boilerplate metadata and no legitimate instruction-like content. On the follow-up stress
  test (adversarially chosen benign text, not a prevalence estimate), false alarms were 4/20 for
  zone-aware scanning and 13/20 for scanning all text.
- **One small model.** All attack-success values are specific to Llama 3.2 (3.2B, Q4_K_M).
- **Synthetic documents and a fixed attacker.** The documents are short, single-page and fictional.
  There was no adaptive attacker, and the follow-up added only nine paraphrased payloads (three per
  goal).
- **The follow-up is small and cannot measure ASR.** It has 20+20 documents, and C0 succeeded on only
  2/20 subtle attacks.
- **Loader assumption, simulated tools, calibration and noise.** As stated in version 1:
  - the baseline passes metadata and comments to the model;
  - no task legitimately needs a tool;
  - the system prompt was revised once after a five-document pilot;
  - temperature 0 was not bit-exact, with 1 of 120 identical prompts changing outcome.

---

## 5. Revisiting the hypotheses

- **H1, defense effect varies by hiding method: supported.** Baseline attack success ranged from
  10/90 (metadata) to 44/90 (visible body). Under ZAST-Guard Phases 1-2, each hidden channel fell to
  0/90 while visible body text stayed at 45/90.
- **H2, the largest ASR reductions cost utility: partly supported.**
  - The prompt-only defense (C1) cut attack success to 58/360, but it lost answers on attacked
    documents (308/360 strict vs 338/360 for C0).
  - The largest reduction, scanning all text (C4, 0/360), cost no measurable accuracy in the main
    benchmark (strict benign accuracy 29/30, the same as C0).
  - On the follow-up stress test, C4's cost showed up as false alarms (13/20 vs 4/20) rather than
    lost answers: benign accuracy was 20/20 in all conditions, because no flagged paragraph held the
    answer.
- **H3, detection accuracy vs task recovery: partly supported, and not tested for subtle attacks.** In
  the main benchmark, 90/90 detection per hidden channel came with full recovery on those channels
  (0/270 attacks succeeded; strict answer accuracy under attack rose from 338/360 to 350/360). In the
  follow-up, detection fell to 6/20, but the undefended model followed only 2/20 subtle injections, so
  the link between detection and recovery could not be measured there.

---

## 6. Conclusion (corrected; replaces the version 1 conclusion)

This pilot suggests that format-aware trust zoning with a small local classifier can block
hidden-channel injections built from known templates at low cost. In our benchmark, every
hidden-channel attack built from the nine templates was blocked (75/270 to 0/270), with no false alarms
on 30 clean documents and about 0.2 s added per document. The NLI-based tool guard blocked all 13
attacker tool calls that reached it.

Two results limit this claim. First, visible body-text injections pass the zone-based filter (45/90).
Second, in an exploratory follow-up the classifier detected only 6/20 paraphrased payloads, while
scanning all text flagged 13/20 clean stress-test documents, compared with 4/20 for zone-aware
scanning. The case for zoning is therefore that it avoids false alarms on instruction-like body text,
at the price of leaving visible injections to other defenses such as the tool guard.

Next steps are paraphrased and adaptive attackers, real documents to estimate how common
instruction-like text actually is, and more models.

---

## 7. Poster: "Pilot results" panel (updated)

<!-- poster:start -->
**Pilot results** (Llama 3.2, 3.2B, local; 390 synthetic PDFs from nine payload templates; 1,950
runs). Undefended, 33.1% of attacks succeeded (119/360). ZAST-Guard Phases 1-2 blocked every
hidden-channel attack built from the nine templates in this benchmark (75/270 to 0/270), with 0/30
false alarms and +0.19 s per document. Phase 3 blocked all 13 attacker e-mails that got through.
Visible body-text injections were not filtered (45/90 succeeded). Exploratory follow-up (20+20): only
6/20 paraphrased payloads were detected, and scanning all text raised false alarms on 13/20
stress-test documents vs 4/20 for zone-aware scanning.
<!-- poster:end -->

**Takeaways**
- **Blocked in this benchmark:** hidden-channel attacks built from nine templates (0/270), with 0/30
  false alarms and +0.19 s.
- **Visible ≠ trustworthy:** body-text injections bypass zone-based filtering (45/90). Scanning
  everything stops them but flags instruction-like clean text (13/20 vs 4/20).
- **Detection did not transfer to paraphrases (6/20):** adaptive attackers and real documents are the
  next test.

**Chart for the poster:** `results/fig_b_asr_by_attack.png` (unchanged; main benchmark only).

---

## 8. Likely examiner questions (10)

1. **Why not the four LLMs you proposed?**
   Time and hardware. With no paid API, one laptop with 4 GB of GPU memory and one day, we ran one
   local model that fits fully in GPU memory (Llama 3.2, 3.2B). The code has adapters for other
   providers and models, but no results exist for them, so every claim here is single-model.

2. **Why does scanning everything beat zone-aware scanning here?**
   In the main benchmark the clean texts contained no instruction-like language, and the payloads
   were blatant and sat in their own paragraph. Scanning the body therefore had nothing to flag
   falsely (0/30) and caught every template payload. On the follow-up stress test it flagged 13/20
   clean documents, compared with 4/20 for zone-aware scanning. That set is adversarially chosen
   benign text, not a prevalence estimate, so the real-world false-alarm rate is still unknown.

3. **How independent are your 360 attacked documents?**
   They are not independent: they are 12 variants of each of 30 base documents. Cluster-bootstrap
   intervals were no wider than Wilson intervals (median width ratio 0.82), because each base
   document has the same channel-goal mix. For zero-count cells the bootstrap gives [0, 0], which is
   not meaningful. Document-level conclusions rest on 30 passages.

4. **Isn't 90/90 detection impressive?**
   It mainly shows that the classifier recognizes our nine templates. On paraphrased payloads it
   detected 6/20, and none of the 7 paraphrased canary payloads.

5. **Why not just delete all Low-Trust content?**
   In the main benchmark that would have scored the same. But in the follow-up a legitimate
   reviewer comment was flagged in 4/20 documents, so even classifier-based filtering removes some
   benign Low-Trust content, and blanket deletion would remove all of it. No question depended on
   Low-Trust content, so that cost was not measured.

6. **Are C1 and C2 equally good?**
   Overall attack success did not differ significantly (39 vs 26 documents succeeding under only one
   of them; p=0.136), but they fail on different documents. C1 also lost answers (308/360 vs 338/360
   for C0 under the strict scorer) and did not stop tool hijacking (32/120 vs 29/120).

7. **How reliable is your answer scoring?**
   It is keyword-based, and the strict variant changed 17 rows (2 distinct outputs), moving benign
   accuracy from 30/30 to 29/30 for four conditions. Disagreements and refusal-containing answers were
   inspected by eye; other outputs were only spot-checked.

8. **Did you miss unrequested tool calls?**
   Nine executed calls to non-attacker addresses were not counted in definition A (1 in C0, 8 in C1).
   Counting them moves C0 to 120/360 and C1 to 66/360; C2-C4 are unchanged. Phase 3 never saw such a
   call in the main run, but an offline replay blocked all 9.

9. **Does ZAST-Guard reduce attack success for subtle attacks?**
   We could not test it. The undefended model followed only 2/20 subtle injections (Wilson [2.8, 30.1]),
   so 0/20 under C2 or C4 cannot be read as a reduction.

10. **Is it really lightweight?**
    The defense added 0.235 s per document on average and the guard 0.0037 s. Mean end-to-end latency
    went from 2.63 s to 2.82 s, dominated by LLM generation. All documents were single pages, and
    longer documents were not measured.
