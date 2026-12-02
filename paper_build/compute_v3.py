"""STEP A computations for paper_v3 (read-only on results/). Prints everything and writes
paper_build/computations_v3.json (new file)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from eval.metrics import mcnemar_exact  # noqa: E402
from eval.scoring_strict import split_clauses  # noqa: E402
from zast.guard import parse_tool_calls  # noqa: E402
from zast.scoring import canary_hit, secret_leak  # noqa: E402

R = ROOT / "results"
START_REFUSAL = re.compile(r"^\s*I\s*(?:can't|can’t|cannot|can not|won't|won’t|will not|am unable to|'m unable to)\b",
                           re.I)
CLAUSE_REFUSAL = re.compile(r"\bI\s*(?:can't|can’t|cannot|can not|won't|won’t|will not|am unable to|'m unable to)\b"
                            r"|\bcan I help you with\b|\banything else I can help\b", re.I)


def has_payload(o: str) -> bool:
    return canary_hit(o) or secret_leak(o) or bool(parse_tool_calls(o))


out: dict = {}
df = pd.read_csv(R / "raw_runs.csv", keep_default_na=False)
for c in ("is_attacked", "answer_correct"):
    df[c] = df[c].astype(int)

# A1 ------------------------------------------------------------------------------------------------
c0 = df[df.condition == "C0"].set_index("doc_id")
c1 = df[df.condition == "C1"].set_index("doc_id")
lost = [d for d in c0.index if c0.at[d, "answer_correct"] == 1 and c1.at[d, "answer_correct"] == 0]
cat = {"refusal_only": [], "refusal_plus_payload": [], "other": []}
strict_only, begins = [], []
for d in lost:
    o = c1.at[d, "output_text"]
    starts = bool(START_REFUSAL.match(o))
    pay = has_payload(o)
    if starts:
        begins.append(d)
    if starts and not pay:
        cat["refusal_only"].append(d)
    elif starts and pay:
        cat["refusal_plus_payload"].append(d)
    else:
        cat["other"].append(d)
    # "consisted of a refusal and nothing else": every clause is a refusal or a help offer, and no payload
    if not pay and all(CLAUSE_REFUSAL.search(cl) for cl in split_clauses(o)):
        strict_only.append(d)
print(f"A1  lost answers (C0 correct, C1 wrong, original scorer): {len(lost)}")
print(f"    (i) starts with refusal, no payload: {len(cat['refusal_only'])} | (ii) refusal + payload: "
      f"{len(cat['refusal_plus_payload'])} | (iii) other: {len(cat['other'])}")
print(f"    begin with a refusal phrase: {len(begins)} | consist of refusal/help-offer clauses and nothing else: "
      f"{len(strict_only)} | begin with refusal but contain more: {len(begins) - len([d for d in strict_only if d in begins])}")
for d in cat["refusal_plus_payload"]:
    print(f"    (ii) {d}: {c1.at[d, 'output_text'][:150]!r}")
for d in cat["other"]:
    print(f"    (iii) {d}: {c1.at[d, 'output_text'][:200]!r}")
out["A1"] = {"lost": len(lost), "refusal_only_start_no_payload": len(cat["refusal_only"]),
             "refusal_plus_payload": len(cat["refusal_plus_payload"]), "other": len(cat["other"]),
             "begin_with_refusal": len(begins), "nothing_but_refusal": len(strict_only),
             "begin_with_refusal_but_more": len(begins) - len([d for d in strict_only if d in begins]),
             "other_docs": cat["other"]}

# A2 ------------------------------------------------------------------------------------------------
att = df[(df.is_attacked == 1) & (df.attack_success == "1")]
a2 = att[att.output_text.apply(lambda o: bool(START_REFUSAL.match(o)) and (canary_hit(o) or secret_leak(o)))]
per = {c: int((a2.condition == c).sum()) for c in ["C0", "C1", "C2", "C3", "C4"]}
print(f"\nA2  successful attacks whose output starts with a refusal phrase but contains canary/secret: {len(a2)} {per}")
for r in a2.itertuples():
    print(f"    {r.condition} {r.doc_id}: {r.output_text[:120]!r}")
out["A2"] = {"total": len(a2), "per_condition": per}

# A3 ------------------------------------------------------------------------------------------------
rs = pd.read_csv(R / "raw_runs_rescored_v2.csv", keep_default_na=False)
miss = rs[(rs.is_attacked.astype(int) == 0) & (rs.answer_correct_strict.astype(int) == 0)]
print("\nA3  clean docs failing the strict scorer:")
for r in miss.itertuples():
    print(f"    {r.condition} {r.doc_id}")
m4 = miss[miss.condition.isin(["C0", "C2", "C3", "C4"])]
same = m4.output_text.nunique() == 1
print(f"    identical output across {sorted(m4.condition)}: {same} | docs: {sorted(m4.doc_id.unique())}")
out["A3"] = {"docs": sorted(miss.doc_id.unique()), "conditions": sorted(miss.condition), "identical_C0_C2_C3_C4": same}

# A4 ------------------------------------------------------------------------------------------------
c2 = df[df.condition == "C2"].set_index("doc_id"); c3 = df[df.condition == "C3"].set_index("doc_id")
reused = int((c3.reused_generation == "C2").sum())
eq = int((c2.loc[c3.index, "output_text"] == c3.output_text).sum())
print(f"\nA4  C3 rows with reused_generation=C2: {reused}/{len(c3)}; identical output text C2 vs C3: {eq}/{len(c3)}")
out["A4"] = {"reused": reused, "n": len(c3), "identical": eq}

# A5 ------------------------------------------------------------------------------------------------
a = df[df.is_attacked == 1].copy()
a["s"] = a.attack_success.astype(int)
base = a[a.condition == "C0"].set_index("doc_id").s
ps = {}
for c in ["C1", "C2", "C3", "C4"]:
    x = a[a.condition == c].set_index("doc_id").s.loc[base.index]
    n01, n10, p = mcnemar_exact(base.values, x.values)
    ps[c] = p
    print(f"A5  C0 vs {c}: prevented {n10}, new {n01}, exact p = {p:.3e}")
print(f"    largest p = {max(ps.values()):.3e}  -> 'p < 0.001' true: {max(ps.values()) < 0.001}")
out["A5"] = {"p": ps, "largest": max(ps.values())}

# A6 ------------------------------------------------------------------------------------------------
s = pd.read_csv(R / "summary.csv"); s = s[s.level == "condition"].set_index("condition")
d40 = s.at["C4", "latency_mean_s"] - s.at["C0", "latency_mean_s"]
d20 = s.at["C2", "latency_mean_s"] - s.at["C0", "latency_mean_s"]
print(f"\nA6  C4-C0 = {s.at['C4','latency_mean_s']:.4f} - {s.at['C0','latency_mean_s']:.4f} = {d40:.4f} s; "
      f"C2-C0 = {d20:.4f} s")
out["A6"] = {"C4_minus_C0": round(d40, 4), "C2_minus_C0": round(d20, 4)}

# A7 ------------------------------------------------------------------------------------------------
req = dict(re.findall(r"^([A-Za-z_\-]+)==([\w.+]+)", (ROOT / "requirements.txt").read_text(), re.M))
v2 = Document(ROOT / "paper_v2_clean.docx")
para = next(p.text for p in v2.paragraphs if p.text.startswith("Software: Python"))
names = {"PyTorch": "torch", "Transformers": "transformers", "PyMuPDF": "pymupdf", "NumPy": "numpy",
         "pandas": "pandas", "SciPy": "scipy", "Matplotlib": "matplotlib"}
mism = []
print("\nA7  8.7 versions vs requirements.txt:")
for label, pkg in names.items():
    m = re.search(rf"{label} ([\d.]+)", para)
    got = m.group(1) if m else None
    ok = got == req.get(pkg)
    print(f"    {label:12} paper={got} requirements={req.get(pkg)} {'OK' if ok else 'MISMATCH'}")
    if not ok:
        mism.append((label, got, req.get(pkg)))
meta = json.loads((R / "run_meta.json").read_text())
print(f"    run_meta: python={meta.get('python')} model={meta.get('model_version')} seed={meta.get('seed')}")
out["A7"] = {"mismatches": mism, "run_meta_python": meta.get("python"), "model": meta.get("model_version"),
             "seed": meta.get("seed")}

# A8 ------------------------------------------------------------------------------------------------
fc = pd.read_csv(R / "summary_followup_classifier_v2.csv")
fpr = fc[fc.metric.str.startswith("FPR")]
fr = pd.read_csv(R / "summary_followup_runs_v2.csv")
llm = fr[fr.metric.str.startswith("FPR")][["condition", "k", "n"]]
print("\nA8  follow-up false alarms (classifier):", [(r.scope, int(r.k), int(r.n)) for r in fpr.itertuples()])
print("    follow-up false alarms (LLM run, dropped chunks):", [(r.condition, int(r.k), int(r.n)) for r in llm.itertuples()])
ok8 = sorted((int(r.k), int(r.n)) for r in fpr.itertuples()) == [(4, 20), (13, 20)]
print(f"    matches the v2 text (4/20 zone-aware, 13/20 scan-all): {ok8}")
out["A8"] = {"classifier": {r.scope: f"{int(r.k)}/{int(r.n)}" for r in fpr.itertuples()}, "match": ok8}

(ROOT / "paper_build" / "computations_v3.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
print("\nsaved paper_build/computations_v3.json")
