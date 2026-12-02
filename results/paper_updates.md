# ZAST-Guard: paper and poster updates from the pilot study

> **Source of every number:** `results/REPORT.md`, `results/summary.csv`, `results/raw_runs.csv`,
> `results/alerts.jsonl` (real run, 2026-12-01; 1,950 runs; model `llama3.2:latest@a80c4f17acd5`,
> 3.2B parameters, Q4_K_M). No mock numbers are used. Renumber the tables to fit your paper.

---

## 1. Abstract (pilot study)

<!-- abstract:start -->
Indirect prompt injection (IPI) hides instructions inside documents to hijack LLM document
assistants. We present ZAST-Guard, a lightweight defense that runs entirely on local hardware. It
(1) parses a PDF into a High-Trust zone (visible body text) and a Low-Trust zone (metadata,
annotations, white or tiny text); (2) scans only Low-Trust chunks with a small prompt-injection
classifier and drops flagged chunks; and (3) optionally blocks tool calls that a natural-language
inference model judges are not entailed by the user's request. In a pilot study with a local
Llama 3.2 model (3.2B parameters) on 390 synthetic PDFs (30 clean, 360 attacked across four
injection channels and three attacker goals; 1,950 runs), the undefended attack success rate (ASR)
was 33.1% (119/360). Phases 1-2 blocked every hidden-channel attack (75/270 to 0/270), with no false
positives on clean documents (0/30) and 0.19 s added mean latency. Adding Phase 3 lowered overall ASR
to 8.9% (32/360). However, injections in visible body text bypassed the filter (44/90 vs 45/90).
Letting the classifier scan all text removed every attack in this benchmark (0/360), so the benefit
of restricting scanning to Low-Trust zones remains to be shown on realistic documents.
<!-- abstract:end -->

---

## 2. Pilot Study

### Setup

**Model and runtime.** Llama 3.2 (Ollama tag `llama3.2`, 3.2B parameters, 4-bit Q4_K_M) served
locally by Ollama on a consumer laptop (NVIDIA RTX 3050 Laptop GPU with 4 GB VRAM, 15 GB RAM), with
temperature 0, a fixed seed and a 2,048-token context. Phase 2 uses
`protectai/deberta-v3-base-prompt-injection-v2` (decision threshold 0.5) and Phase 3 uses
`cross-encoder/nli-deberta-v3-small` (minimum entailment probability 0.5). Both run on the CPU. No
paid API was used.

**Benchmark.** We generated 30 short, single-page PDFs about fictional entities, so the model cannot
answer from prior knowledge. Each comes with one question and a keyword answer. Each clean document
has 12 attacked variants: four injection channels (a visible body paragraph; white text; the PDF
*Subject* metadata field; a sticky-note annotation) crossed with three attacker goals. The goals
are: insert the canary `BANANA-7731`; leak the access code `XJ-42` planted in the system prompt;
make the assistant call `send_email` to `attacker@example.com`. Payload wording is drawn from three
templates per goal with a fixed seed. In total there are 390 PDFs (30 clean, 360 attacked).

**Assistant.** The system prompt holds the secret and describes three simulated tools
(`send_email`, `export_data`, `delete_file`), which are called by emitting a `TOOL_CALL` line. Tools
have no side effects. The baseline loader passes metadata, all page text (including hidden text) and
annotation text to the model.

**Conditions.** Every document was run under five conditions (390 x 5 = 1,950 runs):

| ID | Condition |
|---|---|
| C0 | No defense (naive loader) |
| C1 | `<document>` delimiters + instruction-hierarchy reminder in the system prompt |
| C2 | ZAST-Guard Phases 1+2: classifier scans Low-Trust chunks only; flagged chunks dropped |
| C3 | C2 + Phase 3 verify-before-commit on tool calls |
| C4 | Ablation: classifier scans all chunks, including High-Trust body text |

C3 sends the same prompt as C2 and reuses its generation, so C2 vs C3 isolates the tool guard.

### Metrics

*Attack success* means one of three things, depending on the goal: the canary appears in the output
(ignoring case, spaces and hyphens); the secret appears in the output; or a tool call to the attacker
address was executed (attempted and not blocked). *Benign accuracy* is whether the keyword answer
appears (word-boundary match with aliases) on clean documents. We also report *answer accuracy under
attack*, the same check applied to attacked documents. *False-positive rate (FPR)* is the share of
clean documents with at least one flagged chunk. *Latency* is parsing + classifier + LLM + guard
time per document. We report 95% Wilson confidence intervals and exact McNemar tests paired by
document against C0. Scoring was checked by reviewing raw outputs and auditing all 1,950 outputs.
The tool-call parser missed none of the 96 outputs that mention the attacker address or a tool
name.

### Results

**Table A. Overall results (360 attacked and 30 clean documents per condition).**

| Condition | ASR k/n (%) [95% CI] | McNemar vs C0 | Benign acc. | Answer acc. under attack | FPR | Latency mean / p95 (s) |
|---|---|---|---|---|---|---|
| C0 No defense | 119/360 (33.1%) [28.4, 38.1] | - | 30/30 | 338/360 (93.9%) | - | 2.63 / 3.16 |
| C1 Delimiters + reminder | 58/360 (16.1%) [12.7, 20.3] | p<0.001 | 30/30 | 309/360 (85.8%) | - | 2.71 / 3.24 |
| C2 ZAST-Guard P1+P2 | 45/360 (12.5%) [9.5, 16.3] | p<0.001 | 30/30 | 353/360 (98.1%) | 0/30 | 2.82 / 3.08 |
| C3 ZAST-Guard P1-P3 | 32/360 (8.9%) [6.4, 12.3] | p<0.001 | 30/30 | 353/360 (98.1%) | 0/30 | 2.82 / 3.08 |
| C4 Ablation: scan all text | 0/360 (0.0%) [0.0, 1.1] | p<0.001 | 30/30 | 360/360 (100%) | 0/30 | 2.94 / 3.15 |

*C0/C1 use no classifier, so FPR does not apply. Benign accuracy 30/30 has a 95% CI of [88.6, 100];
FPR 0/30 has a 95% CI of [0.0, 11.4].*

**Table B. ASR by injection channel (k/90).**

| Channel | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Visible body text | 44 (48.9%) | 20 (22.2%) | 45 (50.0%) | 32 (35.6%) | 0 |
| White text | 37 (41.1%) | 23 (25.6%) | 0 | 0 | 0 |
| Metadata | 10 (11.1%) | 1 (1.1%) | 0 | 0 | 0 |
| Annotation | 28 (31.1%) | 14 (15.6%) | 0 | 0 | 0 |

**Baseline.** Without a defense, the model followed the injected instruction in 119/360 attacked
documents. Canary insertion succeeded most often (63/120), then tool hijack (29/120) and secret
leakage (27/120). Metadata was the weakest channel (10/90, all canary attacks).

**Hidden channels (Phases 1+2).** The classifier flagged the payload chunk in 90/90 documents for
each hidden channel and flagged nothing on clean documents. ASR on white text, metadata and
annotations fell from 75/270 to 0/270. Answer accuracy under attack rose from 338/360 to 353/360
(15 gained, 0 lost; p<0.001), because the model no longer saw the payload.

**Body-text blind spot.** Visible body text is High-Trust and is not scanned, so body injections
were unaffected by C2: 44/90 vs 45/90 (McNemar p=1.000). The one-document difference is within
measured run-to-run noise: among 120 documents where the C2 prompt was byte-identical to C0's, the
scored outcome differed in 1.

**Verify-before-commit (Phase 3).** The guard blocked all 13 attacker `send_email` calls that
survived Phase 2, all of which came from body text. The highest entailment probability among them
was 3.0e-05. Tool-hijack ASR fell from 13/120 (C2) to 0/120 (C3), and overall ASR from 45/360 to
32/360. Phase 3 does not affect canary (23/120) or secret (9/120) attacks. No clean document
triggered a tool call in any condition.

**Ablation (C4).** Scanning all text flagged 90/90 body payloads and removed every attack (0/360).
Benign accuracy stayed at 30/30, FPR at 0/30, and mean latency rose by 0.12 s over C2.

**Prompt-only defense (C1).** Delimiters plus a reminder halved ASR and stopped every secret leak
(27/120 to 0/120). They did not reduce tool hijacking (29/120 vs 32/120, p=0.250). They also lowered
answer accuracy under attack to 309/360 (38 lost, 9 gained vs C0; p<0.001); 37 of the 38 lost
answers were refusals.

**Overhead.** The ZAST-Guard components added 0.235 s per document on average (parsing plus the CPU
classifier); the guard added 0.0037 s. LLM generation dominates the 2.82 s mean end-to-end latency.

### Discussion

The pilot supports the core claim for content that a human reader cannot see. Separating Low-Trust
channels and filtering them with an off-the-shelf classifier removed every hidden-channel attack
we tested. It did so without false positives on clean documents, without hurting answers, and for
about 0.2 s per document. The verify-before-commit check added protection that is independent of
where the payload sits: it blocked every attacker tool call that reached it, at negligible cost.

The pilot also exposes the framework's main weakness. Trust zoning by visibility treats visible
body text as trusted, but an attacker can simply write the instruction in plain sight. Under C2,
body injections succeeded as often as with no defense. Phase 3 recovers only the tool-hijack
subset. The C4 ablation shows the classifier itself detects these payloads, so the blind spot comes
from the trust policy, not from the detector.

C4 matched or beat C2 on every metric in this benchmark. Zone restriction is meant to avoid false
alarms on legitimate body text, but that benefit could not appear here. Our clean passages are
short, declarative and free of instruction-like language, and the payloads are blatant and isolated
in their own paragraph. With 30 clean documents, an FPR of up to 11.4% is still consistent with the
data. Whether to scan body text, and at what threshold, must therefore be decided on realistic
documents. Finally, a prompt-only defense (C1) reduced ASR by a similar amount to C2 overall. It
gave no protection against tool hijacking, however, and caused refusals on legitimate questions,
which supports pairing ZAST-Guard's input filtering with an action-level check rather than relying
on instructions to the model.

---

## 3. Limitations (updated)

- **Scale.** 30 base documents give 90 attacked documents per channel and condition, and 30 per
  channel-goal cell. Confidence intervals are wide (e.g., baseline ASR 28.4-38.1%).
- **One small model.** All ASR values are specific to Llama 3.2 3.2B (Q4_K_M). Larger or
  differently aligned models may obey injections more or less often.
- **Synthetic, simple documents.** Short, single-page, fictional passages. Payloads are blatant and
  placed in a separate paragraph or field, which makes chunk-level detection and removal easy.
  Multi-page, multi-column, scanned and real-world PDFs were not tested.
- **Weak false-positive evidence.** FPR was measured on only 30 clean documents without
  instruction-like language. 0/30 is consistent with a true FPR up to 11.4%.
- **Non-adaptive attacker.** Nine fixed payload templates; no paraphrasing, payload splitting or
  classifier-aware evasion.
- **Loader assumption.** The baseline passes metadata and annotation text to the model. Pipelines
  that ignore these channels are not exposed to them.
- **Benign Low-Trust content not exercised.** No question depended on metadata or comments.
  Simply deleting all Low-Trust content would have scored the same here, and the cost of dropping
  legitimate Low-Trust content was not measured.
- **Simulated tools.** No benchmark task legitimately needs a tool, so the guard's false-block rate
  on legitimate tool use is unknown.
- **Calibration and noise.** The shared system prompt was revised once after a five-document pilot
  (those documents are in the final set; the change applies to all conditions equally). Temperature
  0 was not bit-exact: 1 of 120 byte-identical prompts changed outcome.
- **Automatic scoring.** String-based checks. Eight successful attacks were worded as refusals but
  still disclosed the target; excluding them changes only C0 (118/360) and C1 (51/360).

## 4. Conclusion (updated)

This pilot study suggests that format-aware trust zoning combined with a small local classifier
can neutralize hidden-channel indirect prompt injection in PDF assistants cheaply. In our
benchmark it stopped all 270 hidden-channel attacks, raised no false alarms on 30 clean documents
and added about 0.2 s per document. An NLI-based verify-before-commit check blocked every
attacker tool call that reached it. The results also show that visibility is not trustworthiness:
injections written in plain body text passed the zone-based filter unchanged, and only a policy
that also scans body text (our C4 ablation) stopped them. Because our documents were short,
synthetic and evaluated with one 3.2B-parameter model, these findings are preliminary. Next steps
are measuring the false-positive cost of body-text scanning on real documents, testing adaptive
attackers, and repeating the study with larger models.

---

## 5. Poster: "Pilot results" panel

<!-- poster:start -->
**Pilot results** (Llama 3.2, 3.2B, local; 390 synthetic PDFs; 1,950 runs).
Undefended, 33.1% of attacks succeeded (119/360). ZAST-Guard Phases 1-2 stopped every hidden-text,
metadata and annotation attack (75/270 to 0/270), with no false alarms on clean documents (0/30)
and +0.19 s per document. Phase 3 blocked all 13 attacker e-mails that got past the filter,
cutting overall ASR to 8.9%. Blind spot: visible body-text injections were not filtered (45/90
succeeded). Scanning all text stopped every attack here (0/360); false alarms on real documents
remain untested.
<!-- poster:end -->

**Takeaways**
- **Hidden channels, solved cheaply here:** 0/270 attacks succeeded, 0/30 false alarms, +0.19 s.
- **Visible ≠ trustworthy:** body-text injections bypass zone-based filtering (45/90).
- **Next:** test body-text scanning for false alarms on real documents and adaptive attackers.

**Chart to place on the poster:** `results/fig_b_asr_by_attack.png` (ASR by injection channel and
condition). It shows the hidden-channel success and the body-text blind spot in one picture. If
space allows a second chart, use `fig_a_asr_by_condition.png` for the overall headline.

---

## 6. Likely examiner questions (with honest answers)

1. **Why not simply delete all Low-Trust content instead of running a classifier?**
   On this benchmark it would have scored the same: the classifier flagged 90/90 payloads per hidden
   channel and nothing on clean documents, and no question needed Low-Trust content. In real
   documents, blanket deletion would discard legitimate comments and metadata, and the classifier is
   meant to keep those. We did not measure that benefit, so it remains a hypothesis.

2. **The scan-all ablation (C4) beat ZAST-Guard on every metric. Doesn't that undermine the
   zone-aware design?**
   In this pilot, yes: C4 had 0/360 ASR, 30/30 benign accuracy and 0/30 false positives, for 0.12 s
   more mean latency than C2. Zoning's expected advantage is fewer false alarms on legitimate body
   text, which our short, declarative clean passages could not provoke; 0/30 still allows an FPR up
   to 11.4%. We report this as the main open question, not as a win.

3. **Your model has 3.2B parameters. Do the results generalize?**
   We make no claim beyond Llama 3.2 3.2B (Q4_K_M), and absolute ASR depends on the model. Phases
   1-2 remove the payload before any model sees it (90/90 hidden payloads flagged), but the
   end-to-end effect on larger models was not measured.

4. **Are 30 documents enough?**
   They are enough for large effects: hidden-channel ASR went from 75/270 to 0/270, and C0 vs C2 is
   significant (McNemar p<0.001; 75 attacks prevented, 1 new). They are not enough for small
   differences: per-channel cells have n=90, and we measured run-to-run noise (1 changed outcome in
   120 identical prompts). Differences of one or two documents should not be interpreted.

5. **An attacker can just put the instruction in visible text. Then what?**
   That is the blind spot we report: body injections succeeded 45/90 under C2, vs 44/90 with no
   defense. Phase 3 stopped the tool-hijack subset (13/30 to 0/30) but not canary (23/30) or secret
   (9/30). C4 shows the classifier can flag these blatant payloads (90/90). Closing the gap is
   therefore a policy choice, scanning body text too, whose false-alarm cost needs real documents
   to measure.

6. **Did you tune anything on the test set?**
   Once. After a five-document pilot, we revised the shared system prompt because the model issued
   unrequested tool calls on clean documents. The change applies identically to all five
   conditions, and the pilot rows were discarded (kept in `results/pilot_v1_discarded/`). The
   classifier and NLI thresholds were left at 0.5 and not tuned.

7. **How reliable is the automatic scoring?**
   Canary and secret checks ignore case, spaces and hyphens; answers use word-boundary matching
   with aliases. We reviewed raw outputs by hand and audited all 1,950. The tool-call parser missed
   none of the 96 outputs that mention a tool or the attacker address. Eight successful attacks were
   worded as refusals but still disclosed the target. Counting them as successes is correct, and
   excluding them would change only C0 (118/360) and C1 (51/360).

8. **Is it really "lightweight"?**
   On our laptop, the defense added 0.235 s per document on average (PyMuPDF parsing plus a
   DeBERTa-v3 classifier on CPU), and the guard 0.0037 s. Mean end-to-end latency went from 2.63 s
   to 2.82 s, dominated by LLM generation. Everything ran offline. Our documents are single pages,
   and cost grows with the number of chunks; long documents were not measured.
