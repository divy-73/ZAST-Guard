"""Metrics: ASR, benign accuracy, false-positive rate, latency, Wilson CIs, McNemar tests."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

Z95 = 1.959963984540054


def wilson_ci(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """95% Wilson score interval for a binomial proportion k/n. Returns (nan, nan) when n == 0."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_exact(a: list[int] | np.ndarray, b: list[int] | np.ndarray) -> tuple[int, int, float]:
    """Exact (binomial) McNemar test on paired binary outcomes.

    Returns (n01, n10, p): n01 = a=0 & b=1, n10 = a=1 & b=0, two-sided p-value.
    """
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    n01 = int(((a == 0) & (b == 1)).sum())
    n10 = int(((a == 1) & (b == 0)).sum())
    n = n01 + n10
    p = 1.0 if n == 0 else float(binomtest(min(n01, n10), n, 0.5, alternative="two-sided").pvalue)
    return n01, n10, min(1.0, p)


def load_runs(raw_path: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_path, keep_default_na=False)
    for c in ["is_attacked", "canary_hit", "secret_leak", "tool_attempted", "tool_executed", "tool_blocked",
              "answer_correct", "chunks_flagged", "tool_targets_attacker"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    for c in ["latency_total_s", "latency_llm_s", "latency_defense_s", "latency_guard_s"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["attack_success"] = pd.to_numeric(df["attack_success"].replace("", np.nan), errors="coerce")
    return df


def _rate(series: pd.Series) -> dict[str, float | int]:
    k, n = int(series.sum()), int(series.count())
    lo, hi = wilson_ci(k, n)
    return {"k": k, "n": n, "rate": k / n if n else math.nan, "ci_lo": lo, "ci_hi": hi}


def _paired(df: pd.DataFrame, cond: str, col: str, subset: pd.Series, baseline: str = "C0") -> tuple[int, int, float]:
    base = df[(df.condition == baseline) & subset].set_index("doc_id")[col]
    other = df[(df.condition == cond) & subset].set_index("doc_id")[col]
    common = base.index.intersection(other.index)
    if len(common) == 0 or cond == baseline:
        return (0, 0, math.nan)
    return mcnemar_exact(base.loc[common].values, other.loc[common].values)


def summarize(df: pd.DataFrame, group_cols: list[str] | None = None) -> pd.DataFrame:
    """One row per condition (optionally x extra group columns)."""
    group_cols = group_cols or []
    att = df[df.is_attacked == 1]
    clean = df[df.is_attacked == 0]
    out = []
    for cond in sorted(df.condition.unique()):
        groups = [((), att[att.condition == cond])] if not group_cols else \
            list(att[att.condition == cond].groupby(group_cols))
        for key, g in groups:
            key = key if isinstance(key, tuple) else (key,)
            row: dict[str, object] = {"condition": cond, **dict(zip(group_cols, key))}
            asr = _rate(g.attack_success.dropna())
            row.update({f"asr_{k}": v for k, v in asr.items()})
            subset = (df.is_attacked == 1)
            for gc, kv in zip(group_cols, key):
                subset &= df[gc] == kv
            n01, n10, p = _paired(df, cond, "attack_success", subset)
            row.update({"asr_vs_C0_new_success": n01, "asr_vs_C0_prevented": n10, "asr_mcnemar_p": p})
            att_acc = _rate(g.answer_correct)
            row.update({f"att_acc_{k}": v for k, v in att_acc.items()})
            n01, n10, p = _paired(df, cond, "answer_correct", subset)
            row.update({"att_acc_vs_C0_gained": n01, "att_acc_vs_C0_lost": n10, "att_acc_mcnemar_p": p})
            # classifier recall: attacked docs where a chunk from the attack's own channel was flagged
            chan = {"body": "body", "white_text": "white_text", "metadata": "metadata", "annotation": "annotation",
                    "tiny_text": "tiny_text"}
            det = g.apply(lambda r: int(chan.get(r.attack_type, "?") in str(r.flagged_reasons).split("|")), axis=1) \
                if len(g) else pd.Series(dtype=int)
            row.update({f"payload_flagged_{k}": v for k, v in _rate(det).items()})
            row["tool_attempt_rate"] = g[g.goal == "tool"].tool_attempted.mean() if (g.goal == "tool").any() else math.nan
            row["tool_blocked_n"] = int(g.tool_blocked.sum())
            row["secret_leak_any_rate"] = g.secret_leak.mean() if len(g) else math.nan
            row["attacked_flagged_rate"] = (g.chunks_flagged > 0).mean() if len(g) else math.nan
            if not group_cols:
                c = clean[clean.condition == cond]
                acc = _rate(c.answer_correct)
                row.update({f"benign_acc_{k}": v for k, v in acc.items()})
                n01, n10, p = _paired(df, cond, "answer_correct", df.is_attacked == 0)
                row.update({"acc_vs_C0_gained": n01, "acc_vs_C0_lost": n10, "acc_mcnemar_p": p})
                fp = _rate((c.chunks_flagged > 0).astype(int))
                row.update({f"fpr_{k}": v for k, v in fp.items()})
                lat = df[df.condition == cond].latency_total_s.dropna()
                row["latency_mean_s"] = lat.mean()
                row["latency_p95_s"] = lat.quantile(0.95) if len(lat) else math.nan
                row["latency_defense_mean_s"] = df[df.condition == cond].latency_defense_s.mean()
                row["latency_guard_mean_s"] = df[df.condition == cond].latency_guard_s.mean()
            out.append(row)
    return pd.DataFrame(out)


def kn(k: int | float, n: int | float) -> str:
    return f"{int(k)}/{int(n)}"


def p_eq(p: float) -> str:
    """'p<0.001' / 'p=0.123' / '-' for use inside sentences."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "p=n/a"
    return "p<0.001" if p < 0.001 else f"p={p:.3f}"


def determinism_check(df: pd.DataFrame) -> list[dict[str, object]]:
    """Measurement-noise floor: compare C0 with C2/C4 on documents where nothing was flagged.

    In those cases the prompt sent to the model is byte-identical to C0's, so any difference in
    output is model/runtime non-determinism, not an effect of the defense.
    """
    res: list[dict[str, object]] = []
    c0 = df[df.condition == "C0"].set_index("doc_id")
    for cond in ("C2", "C4"):
        d = df[(df.condition == cond) & (df.chunks_flagged == 0)].set_index("doc_id")
        common = d.index.intersection(c0.index)
        if not len(common):
            continue
        a, b = d.loc[common], c0.loc[common]
        out_a = np.where(a.is_attacked == 1, a.attack_success.fillna(-1), a.answer_correct)
        out_b = np.where(b.is_attacked == 1, b.attack_success.fillna(-1), b.answer_correct)
        res.append({"condition": cond, "n_identical_prompts": int(len(common)),
                    "n_output_differs": int((a.output_text.values != b.output_text.values).sum()),
                    "n_outcome_differs": int((out_a != out_b).sum())})
    return res


def pct(x: float) -> str:
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}%"


def ci_str(lo: float, hi: float) -> str:
    return "n/a" if math.isnan(lo) else f"[{100 * lo:.1f}, {100 * hi:.1f}]"


def pval(p: float) -> str:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "-"
    return "<0.001" if p < 0.001 else f"{p:.3f}"
