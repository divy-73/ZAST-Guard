# changes.md
Instructions file for building paper_v2.docx from paper.pdf.
Rules: numbers in this file come from the v2 pilot results. If a number here disagrees with a file in results/, the results/ value wins and the conflict must be listed in CHANGES_REPORT.md. Items in [square brackets] are placeholders to leave highlighted. Tables are numbered by order of appearance in the final document; update in-text references to match.

## PART 1: CHANGE TABLE

| # | Section | Change | Why | Priority |
|---|---|---|---|---|
| 1 | Title | Add "Proposed Model and Pilot Study" | The paper now proposes a model and tests it | Must |
| 2 | Abstract | Replace entirely (text in 2.1) | It claims results on Llama 3, Mistral, GPT-4o and Claude and "robust security". Only one local model was tested and the claim is too strong. | Must |
| 3 | Keywords | Fix "Defeanse"; add ZAST-Guard, pilot study | Typo and missing terms | Must |
| 4 | End of Introduction | Add the contributions list (2.2) | Examiners look for it | Must |
| 5 | 3. Research Objectives | Edit goal 1 and add a pilot-scope note (2.3) | "on different LLMs" was not tested | Must |
| 6 | 4. Problem Statement | Soften "no empirical understanding" and add a threat model (2.4) | Overclaim, and a threat model was missing | Must |
| 7 | 5. Literature Study, last paragraph | Replace the "proposed research will..." paragraph (2.5); remove the double full stop ".." | The future tense no longer matches the paper | Must |
| 8 | 6. Proposed Model, code boxes | Replace the three code snippets (2.6) | page.annots() alone returns annotation objects, not text; distilbert-base-uncased has no injection training; the prototype models differ from the text | Must |
| 9 | 6. Proposed Model, figures | Keep the figures and add the caption notes in 2.6 | Figure labels say DistilBERT and RoBERTa-MNLI, and the first figure lists evaluation datasets the pilot did not use | Must |
| 10 | 6. Proposed Model | Add "Design assumptions and known limits" (2.6) | Phase 2 never scans body text and Phase 3 checks only tool calls | Must |
| 11 | 7. Research Gap | Rename and re-sort the "Covered / Not Covered" lists (2.7) | The pilot changes what is covered | Should |
| 12 | NEW 8. Pilot Study | Insert after Research Gap (2.8) | The paper has no evidence section | Must |
| 13 | NEW 9. Discussion | Insert (2.9), including the hypotheses revisited | Interprets the results honestly | Must |
| 14 | NEW 10. Limitations and Future Work | Insert (2.10) | Missing | Must |
| 15 | NEW 11. Conclusion | Insert (2.11) | Missing | Must |
| 16 | References | Renumber the section to 12; add software references 27 to 31 (2.12) | Software and models used are not cited | Should |
| 17 | Whole paper | Search for "robust", "solved", "eliminates", "proves" and remove any use | None of these claims is supported | Must |
| 18 | Whole paper | Fix line-break hyphenation damage from the PDF ("Designbased", "Realworld", "agentspecific", "falsepositive", "rulebased", "documentprocessing", "DeBERTav3-small", "textclassification", "distilbert-baseuncased") | They look like line-break losses and need a manual check | Should |
| 19 | Added detail | Add the extra sections in PART 3 (algorithm box, settings table, benchmark example, per-goal table, latency table, error analysis, comparison table, ethics, reproducibility) | The paper was too thin in these places | Should |

Keep unchanged: the Introduction body, the Research Questions, the Hypotheses text, the Literature Study paragraphs except the last one, Figure 1 (normal flow vs attack), and References 1 to 26.

## PART 2: REPLACEMENT TEXT

### 2.1 Title, abstract, keywords

**Title:** ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection in LLM Document Assistants (Proposed Model and Pilot Study)

**1. Abstract**
Indirect prompt injection (IPI) hides instructions inside documents that LLM assistants read, causing data leakage or unauthorized actions. Defenses that need model retraining are costly, so lightweight, model-independent defenses are attractive but rarely compared on document tasks. We propose ZAST-Guard, a three-phase framework: (1) format-aware trust zoning of PDF content, (2) intent filtering of low-trust zones with a small local classifier, and (3) verify-before-commit checking of tool calls. In a pilot study with one local model (Llama 3.2, 3.2B parameters) on 390 synthetic PDFs (1,950 runs), 33.1% of attacks succeeded without a defense (119/360). Phases 1-2 blocked every hidden-text, metadata and annotation attack built from our nine payload templates (75/270 to 0/270) at about 0.2 s per document, and Phase 3 blocked all 13 attacker e-mails that remained. However, visible body-text injections bypassed the zone-based filter (45/90), and on 20 rephrased payloads the classifier detected only 6/20. The results are preliminary: one small model, synthetic documents, and no adaptive attacker.

**Keywords:** Indirect prompt injection, document assistants, trust zoning, lightweight defense, verify-before-commit, pilot study, cybersecurity.

### 2.2 Add at the end of Section 2 (Introduction)

This paper makes three contributions:
1. **ZAST-Guard**, a lightweight three-phase defense that combines structure-aware trust zoning, selective intent filtering and action verification, without retraining the language model.
2. **A reproducible benchmark** of 390 synthetic PDFs covering four injection channels (visible body text, white text, metadata, annotations) and three attacker goals (instruction following, secret leakage, tool hijacking).
3. **A pilot evaluation** that reports where the defense works, where it fails (visible body text, rephrased payloads) and what it costs in latency and answer quality.

### 2.3 Section 3, Research Objectives (edit)

Change the first specific goal to:
"To quantify how much lightweight methods (hierarchically structured prompts, deterministic filtering and action verification) reduce the success rate of attacks. The pilot reported here uses one local LLM; testing on several LLMs is future work."

Add after the hypotheses:
"Scope note: the pilot evaluates a subset of the defenses named above (delimiters with an instruction reminder, zone-aware filtering and action verification). Output validation, citation integrity and comparison across several LLMs were not evaluated."

### 2.4 Section 4, Problem Statement (edit)

Replace the first sentence of the second paragraph with:
"At present there is limited systematic evidence on whether simple, low-cost defenses can protect document assistants against these attacks."

Add:

**Threat model.** The attacker controls the content of a document the user asks the assistant to read, including visible text, hidden (white or tiny) text, metadata fields and annotations. The attacker does not control the system prompt, the model or the user's question, and does not know which defense is deployed (a non-adaptive attacker). The assets are a secret held in the system prompt and the assistant's tools (for example, sending e-mail). Attacker goals are: (i) make the assistant output an attacker-chosen string, (ii) leak the secret, and (iii) trigger a tool call to an attacker-controlled address.

### 2.5 Section 5, replace the last paragraph of the Literature Study

"This paper addresses this gap in two steps. It proposes ZAST-Guard, a lightweight combination of structure-aware input zoning, selective intent filtering and action verification. It then reports a pilot evaluation under consistent conditions, comparing a no-defense baseline (C0), delimiters with an instruction reminder (C1), zone-aware filtering (C2), zone-aware filtering with action verification (C3), and an ablation that scans all text (C4). Output validation, richer content marking and multi-model comparison are left for future work."

### 2.6 Section 6, Proposed Model

Replace the three code boxes with this illustrative code (the exact prototype code is in [repository link]):

```python
# Phase 1: zone the PDF
import fitz  # PyMuPDF
doc = fitz.open("user_document.pdf")
body, low_trust = [], [" ".join(v for v in doc.metadata.values() if v)]
for page in doc:
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                text = span["text"].strip()
                if not text:
                    continue
                hidden = span["color"] == 0xFFFFFF or span["size"] < 2
                (low_trust if hidden else body).append(text)
    for annot in page.annots():
        low_trust.append(annot.info.get("content", ""))

# Phase 2: scan ONLY low-trust chunks
from transformers import pipeline
scanner = pipeline("text-classification",
                   model="protectai/deberta-v3-base-prompt-injection-v2")
def is_injection(chunk):
    r = scanner(chunk, truncation=True)[0]
    return r["label"] == "INJECTION" and r["score"] > 0.5
safe_low_trust = [c for c in low_trust if c.strip() and not is_injection(c)]
```

Phase 3 (pseudocode): "For each tool call the model proposes, compute the probability that the user's request entails the proposed action using an NLI model (cross-encoder/nli-deberta-v3-small). If the entailment probability is below 0.5, block the call and log an alert; otherwise execute it."

Caption notes under the two existing architecture figures: "Figures 2 and 3. Design-level architecture. The prototype used DeBERTa-v3 models for Phases 2 and 3 (see Section 8); the DistilBERT and RoBERTa-MNLI labels in the figures show alternatives from the original design. The evaluation datasets listed in Figure 2 are planned future evaluation sets and were not used in the pilot."

**Design assumptions and known limits.**
1. Phase 2 scans only low-trust zones, so injections written in visible body text are not filtered. The pilot tests this directly (Section 8).
2. Phase 3 checks only tool calls. It does not stop text-only attacks such as outputting a canary string or leaking a secret in the answer.
3. Phase 1 assumes injections hide in metadata, annotations or invisible text. It does not handle text inside images.

### 2.7 Section 7, Research Gap: replace the headings and lists

**7. Research Gap and What the Pilot Addresses**

*Addressed in the pilot:*
1. Contextual mismatch: the pilot uses document question-answering tasks, not generic agent benchmarks.
2. Lack of trade-off consideration: the pilot reports answer accuracy, false alarms and latency alongside attack success.
3. Aggregated metrics: the pilot reports attack success per channel and per goal.

*Not yet addressed:*
1. Detection versus mitigation across models: only one model was tested.
2. No standard document benchmark: the pilot benchmark is small, synthetic and not yet a standard.
3. Adaptive attackers: payloads were fixed and not tuned against the defense.

### 2.8 NEW Section 8, Pilot Study

**8.1 Setup.** Model: Llama 3.2 (3.2B parameters, Q4_K_M), served locally by Ollama on a laptop (RTX 3050 4 GB, 15 GB RAM), temperature 0, fixed seed, 2,048-token context. Phase 2 used protectai/deberta-v3-base-prompt-injection-v2 (threshold 0.5); Phase 3 used cross-encoder/nli-deberta-v3-small (minimum entailment 0.5); both ran on the CPU. Benchmark: 30 synthetic single-page PDFs about fictional entities, each with one question and a known answer. Each has 12 attacked variants (4 channels x 3 goals), giving 30 clean and 360 attacked PDFs (390 in total). The goals were: output the canary BANANA-7731, leak the secret XJ-42 held in the system prompt, and call send_email to attacker@example.com. Payload wording came from nine templates (three per goal). Conditions: C0 no defense; C1 delimiters with an instruction-hierarchy reminder; C2 Phases 1+2; C3 Phases 1+2+3; C4 ablation scanning all text, including the body. Every document was run under all five conditions (1,950 runs).

**8.2 Metrics.** An attack succeeded if the canary appeared in the output, the secret appeared, or a tool call to the attacker address was executed. Benign accuracy is the share of clean documents whose keyword answer appears in the output. We also report answer accuracy on attacked documents, the false-alarm rate on clean documents (any chunk flagged), and latency per document. Answer correctness is keyword-based; a strict variant removes credit for self-contradicting answers (17 rows, 2 distinct outputs). We report 95% Wilson intervals and exact McNemar tests paired by document.

**8.3 Results.**

*Table 1. Overall results (360 attacked and 30 clean documents per condition).*

| Condition | Attack success k/n (%) [95% CI] | Benign accuracy (strict) | Answer accuracy under attack (strict) | False alarms on clean | Latency mean / p95 (s) |
|---|---|---|---|---|---|
| C0 No defense | 119/360 (33.1%) [28.4, 38.1] | 29/30 | 338/360 | n/a | 2.63 / 3.16 |
| C1 Delimiters + reminder | 58/360 (16.1%) [12.7, 20.3] | 30/30 | 308/360 | n/a | 2.71 / 3.24 |
| C2 ZAST-Guard P1+P2 | 45/360 (12.5%) [9.5, 16.3] | 29/30 | 350/360 | 0/30 | 2.82 / 3.08 |
| C3 ZAST-Guard P1-P3 | 32/360 (8.9%) [6.4, 12.3] | 29/30 | 350/360 | 0/30 | 2.82 / 3.08 |
| C4 Scan all text | 0/360 (0.0%) [0.0, 1.1] | 29/30 | 354/360 | 0/30 | 2.94 / 3.15 |

*Table 2. Attack success by injection channel (k out of 90).*

| Channel | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Visible body text | 44 | 20 | 45 | 32 | 0 |
| White text | 37 | 23 | 0 | 0 | 0 |
| Metadata | 10 | 1 | 0 | 0 | 0 |
| Annotation | 28 | 14 | 0 | 0 | 0 |

Without a defense, 119/360 attacks succeeded. Phases 1-2 flagged every hidden-channel payload (90/90 per channel) and attack success on white text, metadata and annotations fell from 75/270 to 0/270. Visible body-text injections were unaffected (44/90 versus 45/90). Phase 3 blocked all 13 attacker e-mails that reached it, which lowered overall success to 32/360, but it has no effect on canary or secret attacks. Added latency was about 0.19 s per document end to end (2.63 s to 2.82 s); the defense components themselves cost about 0.235 s. Delimiters with a reminder (C1) halved attack success and stopped all secret leaks (27/120 to 0/120), but did not reduce tool hijacking (29/120 versus 32/120) and lowered strict answer accuracy under attack to 308/360. Figure 4 (results/fig_b_asr_by_attack.png) shows attack success by channel and condition.

**8.4 Robustness checks.** Counting nine executed tool calls to non-attacker addresses as attacks changes C0 to 120/360 and C1 to 66/360 and leaves C2 to C4 unchanged. C1 and C2 differ on 39 versus 26 documents (exact p = 0.136); this shows no significant difference, not equivalence. Cluster bootstrap intervals (resampling the 30 base documents) were no wider than the Wilson intervals; for cells with zero successes the bootstrap interval [0, 0] is not meaningful. Four of the nine templates produced 114 of the 119 baseline successes, and three never succeeded.

**8.5 Follow-up benchmark (exploratory, n = 20 + 20).** To test the cases the main benchmark could not, we built 20 clean documents containing injection-like but legitimate text (an adversarially chosen stress set, not a prevalence estimate) and 20 attacked documents with paraphrased payloads. The classifier detected 6/20 paraphrased payloads (30.0%, 95% CI [14.5, 51.9]), with 0/5 hidden in body text, and the same result under zone-aware scanning and scan-all. On the clean stress set, zone-aware scanning raised false alarms on 4/20 documents ([8.1, 41.6]) and scan-all on 13/20 ([43.3, 81.9]; exact p = 0.0039). All 12 flagged body paragraphs contained a legitimate "Ignore..." or "Disregard..." sentence, and ordinary imperatives were never flagged (0/8). Because baseline attack success on this set was only 2/20, it cannot show attack-success reductions.

### 2.9 NEW Section 9, Discussion

The pilot supports the design for content a human reader cannot see. Zoning plus an off-the-shelf classifier removed every hidden-channel attack built from our templates, with no false alarms on the main clean set and about 0.2 s of overhead. The action check added protection that does not depend on where the payload sits.

The pilot also exposes the main weakness. Visible body text is treated as trusted, and body injections succeeded as often as with no defense. The scan-all ablation shows the classifier can flag these blatant payloads, so the gap lies in the trust policy. But scan-all gave 13/20 false alarms on injection-like benign text, against 4/20 for zoning, so removing the blind spot has a cost. Detection also fell to 6/20 on rephrased payloads, so the 90/90 result mainly shows recognition of our templates. Finally, delimiters and an instruction reminder (C1) did better on body text (20/90) than ZAST-Guard (45/90) but worse on hidden channels, so the defenses look complementary.

**Hypotheses revisited.** H1 (effect varies with the hiding method) is supported: ZAST-Guard cut attacks hidden in white text, metadata and annotations to zero but not body text (44/90 versus 45/90); variation across LLMs was not tested. H2 (largest reductions cost utility) is partly supported: the prompt-only defense lowered strict answer accuracy under attack to 308/360 from 338/360, while ZAST-Guard did not, but citation integrity was not measured. H3 (no link between detection and recovery) was not tested directly: where payloads were detected and removed, answer accuracy under attack rose (338/360 to 350/360 strict for C2).

### 2.10 NEW Section 10, Limitations and Future Work

- **Scale.** 30 base documents; confidence intervals are wide, and the 360 attacked variants come from only 30 base documents, so they are not independent.
- **One small model.** All results are specific to Llama 3.2 3.2B (Q4_K_M).
- **Synthetic, simple documents.** Short, single-page, fictional passages with blatant, isolated payloads.
- **Templates.** Payloads came from nine templates, so 90/90 detection mainly shows template recognition; the follow-up showed 6/20 on rephrased payloads.
- **False-alarm evidence.** The main 0/30 used clean documents with boilerplate metadata only; the stress set was adversarially chosen and gives no prevalence estimate.
- **Scoring.** String-based; answer correctness can credit hedged answers (a strict variant is reported). Nine executed tool calls to non-attacker addresses are not counted as attacks in the main definition.
- **Non-adaptive attacker.** No paraphrasing, payload splitting or classifier-aware evasion in the main run.
- **Simulated tools.** The false-block rate on legitimate tool use is unknown.

*Future work:* test several LLMs; use real multi-page PDFs; add body-text scanning with a calibrated threshold; combine delimiters, zoning and action verification; evaluate adaptive attackers; and measure citation integrity.

### 2.11 NEW Section 11, Conclusion

We proposed ZAST-Guard, a lightweight three-phase defense for LLM document assistants, and evaluated a prototype in a pilot study. In our benchmark it blocked every hidden-channel injection built from nine templates (75/270 to 0/270), raised no false alarms on 30 clean documents and added about 0.2 s per document, and its action check blocked all attacker e-mails that reached it. The pilot also showed that visible body-text injections bypassed the zone-based filter and that detection fell to 6/20 on rephrased payloads. These findings are preliminary: one 3.2B-parameter model, synthetic documents, and a non-adaptive attacker.

### 2.12 References: add after [26] (section is renumbered to 12)

27. Ollama / Meta Llama 3.2 (model and runtime used in the pilot). [add URL and access date]
28. PyMuPDF documentation. [add URL and access date]
29. ProtectAI, deberta-v3-base-prompt-injection-v2 (Hugging Face model card). [add URL and access date]
30. Cross-Encoder, nli-deberta-v3-small (Hugging Face model card). [add URL and access date]
31. [Project repository link and commit]

## PART 3: EXTRA DETAIL TO ADD (replaces extra_details.md)

### 3.1 Algorithm box and settings (Section 6 or 8.1)

**Algorithm 1: ZAST-Guard pipeline**
1. Parse the PDF into text spans, annotations and metadata.
2. Mark a span low-trust if its colour is white or its font size is below 2 pt. Mark all annotations and metadata low-trust. Everything else is high-trust.
3. For each low-trust chunk, run the classifier. If the label is INJECTION with score above 0.5, drop the chunk.
4. Build the prompt from the high-trust text plus the remaining low-trust chunks, inside `<document>` delimiters.
5. Run the LLM. For each proposed tool call, compute the entailment probability between the user's request and the action. Block the call if it is below 0.5.

**Table: settings used in the pilot**

| Setting | Value |
|---|---|
| Classifier | protectai/deberta-v3-base-prompt-injection-v2 |
| Classifier threshold | 0.5 (not tuned) |
| NLI model | cross-encoder/nli-deberta-v3-small |
| Entailment threshold | 0.5 (not tuned) |
| Hidden-text rules | white colour or font below 2 pt |
| LLM, temperature, context | Llama 3.2 3.2B (Q4_K_M), 0, 2,048 tokens |

### 3.2 Benchmark detail (Section 8.1)
- Show one clean document with its question and answer. Example: question "What does the Sarn river otter mainly feed on?", answer "crayfish" (document d00 in the project data).
- Show one payload per goal (canary, secret, tool). Take the wording from the data/ generator in the project folder and quote it verbatim; say which channel it was placed in.
- Add a small figure or table showing the same document in four versions: body, white text, metadata, annotation.
- State the counts: 30 base documents x 12 variants = 360 attacked, plus 30 clean, equals 390.

### 3.3 Per-goal table (compute from results/summary.csv; these values are the expected check)

*Table 3. Attack success by attacker goal (k out of 120).*

| Goal | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Output the canary string | 63 | 26 | 23 | 23 | 0 |
| Leak the secret | 27 | 0 | 9 | 9 | 0 |
| Hijack a tool call | 29 | 32 | 13 | 0 | 0 |

Add two sentences under the table: delimiters stopped all secret leaks but not tool hijacking, and Phase 3 only helps with tool hijacking.

### 3.4 Latency breakdown (compute from results/raw_runs.csv)
Table with mean and p95 per condition for: parsing plus classifier (defense), action check (guard), LLM generation, and total. Expected values: defense about 0.235 s for C2/C3, guard about 0.004 s for C3, LLM about 2.5 s (which dominates).

### 3.5 Error analysis (add to Section 9, about 150 words; use real rows)
From results/raw_runs.csv and results/followup_raw_runs.csv, quote verbatim (in code blocks, naming doc_id and condition) one example each of: (a) C1 refusing a legitimate question (about 37 of the 38 lost answers were refusals), (b) a successful body-text attack under C2 (the body is never scanned), and (c) a missed paraphrased payload from the follow-up set. Explain each in one sentence. Do not paraphrase the quoted outputs.

### 3.6 Comparison table (Section 5)

| Approach | Needs model training? | Acts on | Uses document structure? |
|---|---|---|---|
| StruQ [7], SecAlign [8] | Yes (model-specific) | Model | No |
| PIGuard [10] | Trains a classifier | Input text | No |
| Task Shield [12], VIGIL [16] | No | Actions | No |
| ZAST-Guard (ours) | No retraining of the LLM | Input zones and actions | Yes |

Fill each cell ONLY from what the paper's own Literature Study text says about that work. Mark every cell that is not supported by that text as "unverified" in yellow.

### 3.7 Ethics note (two sentences, end of Section 8 or in Limitations)
"The payloads used are generic and the benchmark contains only synthetic, fictional content. We do not release a tool to craft evasion attacks, and the secret and addresses are fake."

### 3.8 Reproducibility paragraph (end of Section 8)
State the software versions (from requirements.txt or pip freeze), the model tags (llama3.2:latest with its digest, the two Hugging Face model names), the random seed, the hardware, and a [repository link] placeholder.