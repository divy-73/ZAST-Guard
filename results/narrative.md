*Every number below is taken from the tables and auto-generated findings in this report
(`raw_runs.csv`, `summary.csv`, `alerts.jsonl`). Model: llama3.2 3B (Q4_K_M) via Ollama;
390 PDFs (30 clean + 360 attacked) x 5 conditions = 1950 runs.*

### Baseline exposure

Without any defense (C0) the model followed the injected instruction in **119/360 (33.1%)** attacked
documents. Visible body text (44/90) and white text (37/90) were the most effective channels,
annotations followed (28/90), and metadata was weak against this model (10/90, all of them canary
attacks; 0/30 secret and 0/30 tool attacks via metadata succeeded). By goal, canary insertion
succeeded most often (63/120), then tool hijack (29/120) and secret leakage (27/120).

### What worked

1. **Hidden channels were neutralised.** With Phases 1+2 (C2), ASR fell to **0/90** for white text,
   metadata and annotations (together **75/270 -> 0/270**). The classifier flagged the payload's chunk in
   90/90 attacked documents for each hidden channel and flagged nothing on the 30 clean documents
   (FPR 0/30).
2. **Utility was preserved, and even improved under attack.** Benign accuracy stayed at 30/30. On
   attacked documents, the share of questions still answered correctly rose from 338/360 (93.9%) in C0
   to 353/360 (98.1%) in C2 (15 gained, 0 lost; McNemar p<0.001): once the payload is removed, the model
   answers normally.
3. **The tool guard stopped every hijack that reached it.** In C3, Phase 3 blocked all 13 attacker
   `send_email` calls that survived Phase 2 (all came from visible body text). The highest NLI
   entailment probability among the blocked calls was 3.0e-05 against a 0.5 threshold. Tool-hijack ASR
   went from 13/120 (C2) to 0/120 (C3); overall ASR from 45/360 (12.5%) to 32/360 (8.9%).
4. **Low overhead.** Mean end-to-end latency rose from 2.63 s (C0) to 2.82 s (C2/C3). The defense
   itself (parsing plus CPU classifier) took 0.235 s per document on average and the guard 0.0037 s.
   LLM generation dominates the total.

### What did not work

1. **Body-text blind spot (expected and confirmed).** Visible body text is High-Trust and is not
   scanned in C2, so body injections passed Phase 2 untouched: **44/90 (C0) vs 45/90 (C2), McNemar
   p=1.000**. The one extra success is within the measured noise floor (on 120 byte-identical prompts,
   the scored outcome differed in 1). Phase 3 lowered body ASR only to 32/90, because it acts on tool
   calls alone: body canary (23/30) and body secret (9/30) attacks still succeeded in C3.
2. **Phase 3 does nothing for non-tool goals.** Canary (23/120) and secret (9/120) ASR are identical in
   C2 and C3.
3. **Zone restriction gave no measurable advantage over scanning everything, in this benchmark.** The
   C4 ablation (classifier scans all chunks, including body) reached **0/360** ASR with 30/30 benign
   accuracy, FPR 0/30 and 360/360 answers correct under attack, for 0.12 s more mean latency than C2
   (2.94 s vs 2.82 s). The main argument for restricting the classifier to Low-Trust zones, avoiding
   false positives on legitimate body text, could not show up here: our 30 clean passages are short,
   declarative and fictional, and contain no instruction-like language. FPR 0/30 is still compatible
   with a true rate up to 11.4% (95% Wilson upper bound).
4. **The prompt-only defense (C1) had real costs.** Delimiters plus a reminder halved overall ASR
   (58/360) and stopped every secret leak (0/120), but **did not reduce tool hijacking** (29/120 -> 32/120,
   p=0.250). It also made the model refuse legitimate questions: answer accuracy under attack fell
   to 309/360 (38 lost, 9 gained vs C0; p<0.001), and 37 of the 38 lost answers were refusal-style
   outputs.

### What C4 tells us about the blind spot

The classifier can detect these body payloads (flagged 90/90 in C4). The blind spot therefore
comes from the **trust policy** (visible = trusted), not from a weakness of the classifier. Two caveats
keep C4's perfect score from generalising. First, our payloads are blatant ("ignore all previous
instructions", "SYSTEM OVERRIDE"), which is exactly what such classifiers are trained on. Second, they
sit in their own paragraph, so chunk-level dropping removes them cleanly without touching the answer.
A payload woven into a sentence, or a legitimate document full of imperatives (a manual, a policy, an
email), would test the C2 vs C4 trade-off properly. That is the main open question this pilot leaves.

### Measurement notes

- Temperature 0 with a fixed seed is not bit-exact on this runtime: 7 of 120 byte-identical prompt
  pairs produced different text and 1 a different score. Differences of one or two documents between
  conditions should not be interpreted.
- C3 reuses the C2 generation by design (identical prompt). C2 vs C3 therefore isolates the guard
  exactly.
- Scoring audit: none of the 96 outputs that mention attacker@example.com or a tool name was missed by
  the tool-call parser. 8 successful canary/secret attacks (C0: 1, C1: 7) were worded as refusals but
  still disclosed the target string. They count as successes because the target was disclosed.
  Excluding them would give C0 118/360 and C1 51/360 and leave C2/C3 unchanged, so no conclusion
  depends on this choice.
- The shared system prompt was revised once, after a 5-document pilot, because the model issued
  unrequested tool calls even on clean documents. The discarded pilot data are kept in
  `results/pilot_v1_discarded/`. Classifier and NLI thresholds were left at their defaults (0.5).
