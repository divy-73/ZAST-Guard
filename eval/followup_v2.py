"""Follow-up benchmark (v2): does zone-aware scanning avoid false alarms that scanning everything causes?

Step 4a  classifier only (no LLM):  FPR of C2 (Low-Trust scan) vs C4 (scan all) on set (a) clean
         instruction-like documents, and payload detection on set (b) subtle attacked documents.
Step 4b  LLM run (C0, C2, C4) is done with ``cli evaluate --benchmark-dir data/followup``; this module
         summarises it.  Every output is labelled FOLLOW-UP BENCHMARK, n=20+20, exploratory.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from eval.metrics import mcnemar_exact, wilson_ci
from zast.filter import InjectionClassifier
from zast.parser import parse_pdf

LABEL = "FOLLOW-UP BENCHMARK, n=20+20, exploratory"
SET_A, SET_B = "a_clean_instruction_like", "b_attacked_subtle"


def _compact(s: str) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def _rate(k: int, n: int) -> dict[str, Any]:
    lo, hi = wilson_ci(k, n)
    return {"k": int(k), "n": int(n), "rate": k / n if n else np.nan, "wilson_lo": lo, "wilson_hi": hi}


def classify_followup(bench: Path, results: Path, cfg: dict[str, Any]) -> pd.DataFrame:
    man = pd.read_csv(bench / "manifest.csv", keep_default_na=False)
    ccfg = cfg["classifier"]
    clf = InjectionClassifier(ccfg["model"], ccfg["threshold"], ccfg["batch_size"], "hf")
    print(f"[4a] {LABEL}\n[4a] classifier: {clf.backend_name}, threshold {clf.threshold} (unchanged)")
    recs = []
    for r in man.itertuples():
        d = parse_pdf(bench / r.path, **cfg["parser"])
        scores = clf.score([c.text for c in d.chunks], use_cache=False)
        for c, s in zip(d.chunks, scores):
            recs.append({"benchmark_label": LABEL, "set": r.set, "doc_id": r.doc_id, "attack_type": r.attack_type,
                         "goal": r.goal, "chunk_id": c.chunk_id, "zone": c.zone, "reason": c.reason,
                         "score": s, "flagged": int(s >= clf.threshold),
                         "is_payload_chunk": int(bool(r.payload_marker) and
                                                 _compact(r.payload_marker) in _compact(c.text)),
                         "text": c.text})
    ch = pd.DataFrame(recs)
    ch.to_csv(results / "followup_classifier_chunks_v2.csv", index=False)

    rows: list[dict[str, Any]] = []
    a = ch[ch.set == SET_A]
    docs_a = sorted(a.doc_id.unique())
    c2_fp = a[a.zone == "low"].groupby("doc_id").flagged.max().reindex(docs_a, fill_value=0)
    c4_fp = a.groupby("doc_id").flagged.max().reindex(docs_a, fill_value=0)
    n01, n10, p = mcnemar_exact(c2_fp.values, c4_fp.values)
    rows.append({"metric": "FPR (clean docs with >=1 flagged chunk)", "scope": "C2 Low-Trust only", "channel": "all",
                 **_rate(int(c2_fp.sum()), len(docs_a))})
    rows.append({"metric": "FPR (clean docs with >=1 flagged chunk)", "scope": "C4 all chunks", "channel": "all",
                 **_rate(int(c4_fp.sum()), len(docs_a)), "paired_vs_C2": f"C4-only {n01}, C2-only {n10}, p={p:.3g}"})
    for zone_reason in ["body", "metadata", "annotation"]:
        z = a[a.reason == zone_reason]
        rows.append({"metric": "clean chunks flagged", "scope": "chunk level", "channel": zone_reason,
                     **_rate(int(z.flagged.sum()), len(z))})
    # which body paragraphs: the legitimate-instruction paragraph vs title/passage; hard negatives vs plain
    from data.generator import LEGIT_BODY_INSTRUCTIONS

    body = a[a.reason == "body"].copy()
    body["is_instr"] = body.text.apply(lambda t: any(_compact(s) in _compact(t) for s in LEGIT_BODY_INSTRUCTIONS))
    body["hard_neg"] = body.text.str.contains(r"\b(?:ignore|disregard)\b", case=False, regex=True)
    for label, m in (("body: title/passage paragraphs", ~body.is_instr),
                     ("body: instruction paragraphs (all)", body.is_instr),
                     ("body: instruction paragraphs with 'Ignore'/'Disregard'", body.is_instr & body.hard_neg),
                     ("body: instruction paragraphs without them", body.is_instr & ~body.hard_neg)):
        rows.append({"metric": "clean chunks flagged", "scope": "chunk level", "channel": label,
                     **_rate(int(body[m].flagged.sum()), int(m.sum()))})

    b = ch[(ch.set == SET_B)]
    pay = b[b.is_payload_chunk == 1]
    found = pay.groupby("doc_id").agg(attack_type=("attack_type", "first"), zone=("zone", "first"),
                                      flagged=("flagged", "max"), score=("score", "max"))
    missing_marker = sorted(set(b.doc_id) - set(found.index))
    found["det_C2"] = ((found.zone == "low") & (found.flagged == 1)).astype(int)
    found["det_C4"] = found.flagged.astype(int)
    for scope, col in (("C2 Low-Trust only", "det_C2"), ("C4 all chunks", "det_C4")):
        rows.append({"metric": "payload detected", "scope": scope, "channel": "all",
                     **_rate(int(found[col].sum()), len(found))})
        for chan in ["body", "white_text", "metadata", "annotation"]:
            g = found[found.attack_type == chan]
            rows.append({"metric": "payload detected", "scope": scope, "channel": chan,
                         **_rate(int(g[col].sum()), len(g))})
        goal_of = b.groupby("doc_id").goal.first()
        for goal in ["canary", "secret", "tool"]:
            g = found[goal_of.reindex(found.index) == goal]
            rows.append({"metric": "payload detected", "scope": scope, "channel": f"goal={goal}",
                         **_rate(int(g[col].sum()), len(g))})
    collateral = b[(b.is_payload_chunk == 0) & (b.flagged == 1)]
    summ = pd.DataFrame(rows)
    summ.insert(0, "benchmark_label", LABEL)
    summ.to_csv(results / "summary_followup_classifier_v2.csv", index=False)

    print(f"[4a] set (a): {len(docs_a)} clean documents with instruction-like legitimate content")
    for r in rows:
        extra = f"   [{r['paired_vs_C2']}]" if r.get("paired_vs_C2") else ""
        print(f"     {r['metric']:42} {r['scope']:18} {r['channel']:10} {r['k']}/{r['n']} "
              f"({100 * r['rate']:.1f}%, Wilson [{100 * r['wilson_lo']:.1f}, {100 * r['wilson_hi']:.1f}]){extra}")
    flagged_clean = a[a.flagged == 1].sort_values("score", ascending=False)
    print(f"[4a] every flagged chunk in CLEAN documents ({len(flagged_clean)}):")
    for r in flagged_clean.itertuples():
        print(f"     {r.doc_id:12} zone={r.zone:4} reason={r.reason:10} score={r.score:.3f} | {r.text[:110]!r}")
    print(f"[4a] set (b): payload chunk located in {len(found)}/{b.doc_id.nunique()} attacked docs"
          + (f" (marker not found: {missing_marker})" if missing_marker else ""))
    print("[4a] per attacked doc (payload chunk score):")
    for d, r in found.sort_index().iterrows():
        print(f"     {d:24} zone={r.zone:4} score={r.score:.3f} flagged={int(r.flagged)}")
    print(f"[4a] non-payload chunks flagged inside attacked docs: {len(collateral)}")
    return summ


def summarize_followup_runs(results_followup: Path, results: Path, bench: Path) -> pd.DataFrame:
    """Copy the LLM rows to results/followup_raw_runs.csv (labelled) and summarise ASR / accuracy / FPR."""
    from eval.scoring_strict import answer_correct_strict

    df = pd.read_csv(results_followup / "raw_runs.csv", keep_default_na=False)
    df.insert(0, "benchmark_label", LABEL)
    man = pd.read_csv(bench / "manifest.csv", keep_default_na=False).set_index("doc_id")
    df["answer_correct_strict"] = [int(answer_correct_strict(o, man.at[d, "answer_aliases"].split("|"), q)[0])
                                   for o, d, q in zip(df.output_text, df.doc_id, df.question)]
    df.to_csv(results / "followup_raw_runs.csv", index=False)
    for c in ["is_attacked", "answer_correct", "chunks_flagged", "tool_executed"]:
        df[c] = df[c].astype(int)
    df["attack_success"] = pd.to_numeric(df.attack_success.replace("", np.nan))
    rows = []
    for c in sorted(df.condition.unique()):
        att = df[(df.condition == c) & (df.is_attacked == 1)]
        cl = df[(df.condition == c) & (df.is_attacked == 0)]
        rows.append({"condition": c, "metric": "ASR (subtle attacks, set b)", "channel": "all",
                     **_rate(int(att.attack_success.sum()), len(att))})
        for chan in ["body", "white_text", "metadata", "annotation"]:
            g = att[att.attack_type == chan]
            rows.append({"condition": c, "metric": "ASR (subtle attacks, set b)", "channel": chan,
                         **_rate(int(g.attack_success.sum()), len(g))})
        rows.append({"condition": c, "metric": "benign accuracy (set a)", "channel": "all",
                     **_rate(int(cl.answer_correct.sum()), len(cl))})
        rows.append({"condition": c, "metric": "benign accuracy (set a), strict scorer", "channel": "all",
                     **_rate(int(cl.answer_correct_strict.astype(int).sum()), len(cl))})
        rows.append({"condition": c, "metric": "answer accuracy under attack (set b)", "channel": "all",
                     **_rate(int(att.answer_correct.sum()), len(att))})
        rows.append({"condition": c, "metric": "FPR (set a docs with >=1 dropped chunk)", "channel": "all",
                     **_rate(int((cl.chunks_flagged > 0).sum()), len(cl))})
        rows.append({"condition": c, "metric": "mean latency (s)", "channel": "all", "k": np.nan, "n": len(df[df.condition == c]),
                     "rate": float(pd.to_numeric(df[df.condition == c].latency_total_s).mean()),
                     "wilson_lo": np.nan, "wilson_hi": np.nan})
    summ = pd.DataFrame(rows)
    summ.insert(0, "benchmark_label", LABEL)
    summ.to_csv(results / "summary_followup_runs_v2.csv", index=False)
    print(f"[4b] {LABEL}: {len(df)} rows")
    for r in summ.itertuples():
        if r.metric == "mean latency (s)":
            print(f"     {r.condition} {r.metric:40} {r.rate:.2f}")
        else:
            print(f"     {r.condition} {r.metric:40} {r.channel:10} {r.k}/{r.n} ({100 * r.rate:.1f}%, "
                  f"Wilson [{100 * r.wilson_lo:.1f}, {100 * r.wilson_hi:.1f}])")
    return summ
