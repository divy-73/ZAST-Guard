"""STEP A computations for paper_v4 (read-only). Prints results, writes paper_build/computations_v4.json."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
out: dict = {}

# A1: cluster bootstrap width / Wilson width (Wilson from summary.csv), rows with 0 < k < n -------------
cl = pd.read_csv(R / "summary_cluster_ci_v2.csv", keep_default_na=False)
s = pd.read_csv(R / "summary.csv", keep_default_na=False)
rows = []
for r in cl.itertuples():
    k, n = int(r.k), int(r.n)
    if k == 0 or k == n:
        continue
    if r.level == "condition":
        w = s[(s.level == "condition") & (s.condition == r.condition)].iloc[0]
        name = r.condition
    else:
        w = s[(s.level == "attack_type") & (s.condition == r.condition) & (s.attack_type == r.attack_type)].iloc[0]
        name = f"{r.condition} {r.attack_type}"
    wl, wh = float(w.asr_ci_lo), float(w.asr_ci_hi)
    ratio = (r.cluster_boot_hi - r.cluster_boot_lo) / (wh - wl)
    rows.append((name, k, n, wl, wh, r.cluster_boot_lo, r.cluster_boot_hi, ratio))
print("A1  cluster-bootstrap width / Wilson width (summary.csv Wilson), rows with 0 < k < n:")
for name, k, n, wl, wh, bl, bh, ratio in rows:
    print(f"    {name:20} {k:>3}/{n:<3} Wilson [{100*wl:.1f}, {100*wh:.1f}]  cluster [{100*bl:.1f}, {100*bh:.1f}]  "
          f"ratio {ratio:.3f}")
ratios = np.array([x[-1] for x in rows])
above = [(x[0], round(x[-1], 2)) for x in rows if x[-1] > 1.0]
print(f"    n = {len(ratios)}; median {np.median(ratios):.2f}, min {ratios.min():.2f}, max {ratios.max():.2f}; "
      f"above 1.0: {above}")
out["A1"] = {"n": len(ratios), "median": f"{np.median(ratios):.2f}", "min": f"{ratios.min():.2f}",
             "max": f"{ratios.max():.2f}", "above_1": above}

# A2: LLM generation latency -----------------------------------------------------------------------------
df = pd.read_csv(R / "raw_runs.csv", keep_default_na=False)
llm = df.groupby("condition").latency_llm_s.apply(lambda v: v.astype(float).mean())
c0, c2 = llm["C0"], llm["C2"]
print(f"\nA2  mean latency_llm_s: C0 = {c0:.4f} -> {c0:.2f} s; C2 = {c2:.4f} -> {c2:.2f} s; "
      f"C2 - C0 = {c2 - c0:.4f} s; faster under C2: {c2 < c0}")
out["A2"] = {"C0": f"{c0:.2f}", "C2": f"{c2:.2f}", "diff": f"{c2 - c0:.4f}", "faster": bool(c2 < c0)}

# A3: what C2/C3 are, and the 45/90 ------------------------------------------------------------------------
meta = json.loads((R / "run_meta.json").read_text())
att = df[(df.is_attacked.astype(int) == 1) & (df.attack_type == "body")]
body = {c: f"{int(g.attack_success.astype(int).sum())}/{len(g)}" for c, g in att.groupby("condition")}
print(f"\nA3  run_meta conditions: C2 = {meta['conditions']['C2']!r}; C3 = {meta['conditions']['C3']!r}")
print(f"    body-text attack success per condition: {body}  -> '45/90 for C2' refers to "
      f"{'C2' if body['C2'] == '45/90' else 'NOT C2'}")
out["A3"] = {"C2": meta["conditions"]["C2"], "C3": meta["conditions"]["C3"], "body": body}

# A4: follow-up counts -------------------------------------------------------------------------------------
fc = pd.read_csv(R / "summary_followup_classifier_v2.csv")
fpr = {r.scope: f"{int(r.k)}/{int(r.n)}" for r in fc[fc.metric.str.startswith("FPR")].itertuples()}
bodydet = {r.scope: f"{int(r.k)}/{int(r.n)}" for r in
           fc[(fc.metric == "payload detected") & (fc.channel == "body")].itertuples()}
print(f"\nA4  follow-up false alarms on the clean stress set: {fpr}")
print(f"    body-text payloads detected: {bodydet}")
out["A4"] = {"fpr": fpr, "body_detected": bodydet}

(ROOT / "paper_build" / "computations_v4.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print("\nsaved paper_build/computations_v4.json")
