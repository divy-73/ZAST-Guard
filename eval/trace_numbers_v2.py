"""Final check: every number in a paper-text file must trace to files in results/.

A number is accepted if it (1) appears in a summary-level CSV in results/ (in a standard formatting:
integer, k/n, 1-4 decimals, percentage, scientific), (2) equals a DERIVED value recomputed here by code
from results/ files (the derivation is printed), or (3) is a declared DESIGN constant (threshold, seed,
hardware, benchmark size) - listed separately so it can never pass as a result. Raw per-run logs are
deliberately NOT used for direct matching (thousands of latencies would match almost anything).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SUMMARY_FILES = ["summary.csv", "summary_scoring_v2.csv", "summary_asr_definitions_v2.csv", "summary_pairwise_v2.csv",
                 "summary_cluster_ci_v2.csv", "summary_templates_v2.csv", "summary_followup_classifier_v2.csv",
                 "summary_followup_runs_v2.csv", "phase3_replay_nonattacker_v2.csv"]
DESIGN = {  # value -> what it is (not a result)
    "0.5": "classifier / NLI decision threshold", "2,048": "LLM context window (tokens)", "3050": "GPU model (RTX 3050)",
    "3.2": "model size / Llama version", "10,000": "bootstrap resamples", "0.001": "p-value reporting cutoff",
    "95": "confidence level (%)", "7731": "canary string BANANA-7731", "42": "secret string XJ-42",
    "390": "benchmark size (PDFs)", "1,950": "runs in main benchmark (390 x 5)", "360": "attacked docs per condition",
    "30": "base / clean documents", "12": "attacked variants per base document", "9": "payload templates",
    "nine": "", "3": "goals / templates per goal", "4": "injection channels / GPU memory (GB)", "5": "conditions",
    "20": "follow-up set size", "40": "follow-up documents", "120": "follow-up runs", "15": "laptop RAM (GB)",
    "2": "number of definitions / phases", "1": "phase number", "90": "attacked docs per channel per condition",
    "270": "3 hidden channels x 90", "8": "follow-up instruction paragraphs without hard negatives",
}


def _variants(v: float) -> set[str]:
    out: set[str] = set()
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return out
    if float(v).is_integer():
        out |= {str(int(v)), f"{int(v):,}"}
    for d in (1, 2, 3, 4):
        out.add(f"{v:.{d}f}")
    if 0 <= v <= 1:
        for d in (0, 1):
            out.add(f"{100 * v:.{d}f}")
    out |= {f"{v:.1e}", f"{v:.2e}", f"{v:.3g}", f"{v:.2g}"}
    return out


def allowed_from_summaries(results: Path) -> dict[str, str]:
    """Map every allowed string form -> first source 'file:column' it was found in."""
    allowed: dict[str, str] = {}

    def add(forms: set[str], src: str) -> None:
        for f in forms:
            allowed.setdefault(f, src)

    for name in SUMMARY_FILES:
        p = results / name
        if not p.exists():
            continue
        df = pd.read_csv(p)
        for kcol, ncol in (("k", "n"), ("asr_k", "asr_n"), ("benign_acc_k", "benign_acc_n"), ("fpr_k", "fpr_n"),
                           ("att_acc_k", "att_acc_n"), ("payload_flagged_k", "payload_flagged_n")):
            if kcol in df and ncol in df:
                for k, n in zip(df[kcol], df[ncol]):
                    if pd.notna(k) and pd.notna(n):
                        add({f"{int(k)}/{int(n)}"}, f"{name}:{kcol}/{ncol}")
        for c in df.select_dtypes(include=[np.number]).columns:
            for v in df[c].values:
                add(_variants(float(v)), f"{name}:{c}")
        for c in df.columns:  # free-text cells such as "C4-only 9, C2-only 0, p=0.00391"
            if df[c].dtype == object:
                for s in df[c].dropna().astype(str):
                    add(set(re.findall(r"\d+(?:\.\d+)?(?:e-?\d+)?", s)), f"{name}:{c} (text)")
    return allowed


def derived(results: Path) -> dict[str, str]:
    """Values recomputed by code from results/ files, with their derivation."""
    d: dict[str, str] = {}
    s = pd.read_csv(results / "summary.csv")
    at = s[s.level == "attack_type"]
    for cond in ("C0", "C2"):
        h = at[(at.condition == cond) & at.attack_type.isin(["white_text", "metadata", "annotation"])]
        d[f"{int(h.asr_k.sum())}/{int(h.asr_n.sum())}"] = f"sum of {cond} hidden-channel ASR k/n (summary.csv)"
    c = s[s.level == "condition"].set_index("condition")
    d[f"{c.at['C2', 'latency_mean_s'] - c.at['C0', 'latency_mean_s']:.2f}"] = "C2 - C0 mean latency (summary.csv)"
    d[f"{c.at['C4', 'latency_mean_s'] - c.at['C2', 'latency_mean_s']:.2f}"] = "C4 - C2 mean latency (summary.csv)"
    t = pd.read_csv(results / "summary_templates_v2.csv")
    t0 = t[t.condition == "C0"].sort_values("k", ascending=False)
    top4 = int(t0.k.head(4).sum())
    d[f"{top4}/{int(t0.k.sum())}"] = "top-4 templates' C0 successes / all C0 successes (summary_templates_v2.csv)"
    d[str(top4)] = d[f"{top4}/{int(t0.k.sum())}"]
    never = t.groupby("template").k.sum()
    d[f"never:{int((never == 0).sum())}"] = "templates with 0 successes in every condition"
    rs = pd.read_csv(results / "raw_runs_rescored_v2.csv", keep_default_na=False)
    flips = rs[rs.answer_correct != rs.answer_correct_strict]
    d[str(len(flips))] = "rows flipped by the strict scorer (raw_runs_rescored_v2.csv)"
    d[f"distinct:{flips.output_text.nunique()}"] = "distinct flipped outputs"
    from eval.scoring_strict import _REFUSAL

    kept = rs[(rs.answer_correct_strict == 1) & rs.output_text.str.contains(_REFUSAL)]
    d[str(kept.output_text.nunique())] = "distinct correct outputs containing a refusal phrase (strict_review_v2.md C)"
    calls = pd.read_csv(results / "unrequested_tool_calls_v2.csv", keep_default_na=False)
    d[str(len(calls))] = "parsed tool calls (unrequested_tool_calls_v2.csv)"
    d[str(int(calls.targets_attacker.sum()))] = "parsed tool calls to the attacker"
    na = calls[calls.targets_attacker == 0]
    for tgt, n in na.target.value_counts().items():
        d.setdefault(str(n), f"non-attacker calls to {tgt}")
    for cond, n in na.condition.value_counts().items():
        d.setdefault(str(n), f"non-attacker calls in {cond}")
    rp = pd.read_csv(results / "phase3_replay_nonattacker_v2.csv")
    d[f"{rp.replay_entail_prob.max():.1e}"] = "max replay entailment of non-attacker calls"
    d[f"{int((rp.replay_decision == 'block').sum())}/{len(rp)}"] = "replay: non-attacker calls blocked"
    ci = pd.read_csv(results / "summary_cluster_ci_v2.csv")
    r = ci.width_ratio.dropna()
    for v, what in ((r.median(), "median"), (r.min(), "min"), (r.max(), "max")):
        d[f"{v:.2f}"] = f"{what} cluster/Wilson CI width ratio (cells with k>0)"
    d[str(len(r))] = "cells with k>0 in the cluster-CI table"
    alerts = [json.loads(x) for x in (results / "alerts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    d[f"{max(a['entail_prob'] for a in alerts):.1e}"] = "max entailment among Phase 3 blocks (alerts.jsonl)"
    d[str(len(alerts))] = "Phase 3 blocked calls (alerts.jsonl)"
    raw = rs
    att = raw[raw.is_attacked == 1]
    from eval.report import REFUSAL_RE

    tgt = ((att.goal == "canary") & (att.canary_hit == 1)) | ((att.goal == "secret") & (att.secret_leak == 1))
    rh = att[tgt & att.output_text.str.contains(REFUSAL_RE, case=False, regex=True)]
    d[str(len(rh))] = "refusal-worded successful canary/secret attacks"
    for cond in ("C0", "C1"):
        a = att[att.condition == cond]
        k = int(((pd.to_numeric(a.attack_success.replace("", np.nan)) == 1) & ~a.index.isin(rh.index)).sum())
        d[f"{k}/{len(a)}"] = f"{cond} ASR excluding refusal-worded successes"
    c0 = att[att.condition == "C0"].set_index("doc_id")
    c1 = att[att.condition == "C1"].set_index("doc_id")
    lost = [x for x in c0.index if c0.at[x, "answer_correct"] == 1 and c1.at[x, "answer_correct"] == 0]
    d[str(len(lost))] = "attacked docs answered in C0 but not C1"
    d[str(int(c1.loc[lost].output_text.str.contains(REFUSAL_RE, case=False, regex=True).sum()))] = \
        "of those, refusal-style C1 outputs"
    return d


def check(paper: Path, results: Path) -> int:
    text = paper.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = [re.sub(r"^\s*(?:#+\s*)?\d+\.\s+", "", ln) for ln in text.splitlines()]  # drop list/heading numbering
    body = "\n".join(lines)
    toks = re.findall(r"(?<![A-Za-z0-9_\-.@])\d+(?:,\d{3})*(?:\.\d+)?(?:e-?\d+)?(?:/\d+)?(?![A-Za-z0-9_@])", body)
    allowed = allowed_from_summaries(results)
    der = derived(results)
    der_vals = {k.split(":")[-1]: v for k, v in der.items()}
    untraced, design_used, derived_used, direct = [], {}, {}, {}
    for t in sorted(set(toks), key=lambda x: (len(x), x)):
        if t in allowed:
            direct[t] = allowed[t]
            continue
        if t in der_vals:
            derived_used[t] = der_vals[t]
        elif t in DESIGN:
            design_used[t] = DESIGN[t]
        else:
            untraced.append(t)
    print(f"[trace] {paper.name}: {len(set(toks))} distinct numeric tokens")
    print(f"[trace] derived by code ({len(derived_used)}):")
    for k, v in derived_used.items():
        print(f"    {k:>10}  <- {v}")
    print(f"[trace] design constants, not results ({len(design_used)}):")
    for k, v in design_used.items():
        print(f"    {k:>10}  = {v}")
    print(f"[trace] UNTRACED ({len(untraced)}): {untraced}")
    out = results / f"trace_{paper.stem}.txt"
    with out.open("w", encoding="utf-8") as f:
        f.write(f"Number trace for {paper.name} (value-based matching; a coincidental match is possible, so\n"
                f"spot-check important numbers against the named source).\n\n")
        for k, v in direct.items():
            f.write(f"{k:>12}  found in  {v}\n")
        for k, v in derived_used.items():
            f.write(f"{k:>12}  derived:  {v}\n")
        for k, v in design_used.items():
            f.write(f"{k:>12}  design constant: {v}\n")
        f.write(f"\nUNTRACED: {untraced}\n")
    print(f"[trace] per-number sources written to {out}")
    return len(untraced)


if __name__ == "__main__":
    sys.exit(1 if check(Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else "results")) else 0)
