"""Publication charts: 300 dpi PNG, >=14pt fonts, colour-blind-safe Okabe-Ito palette.

Colour follows the condition (fixed mapping, never re-assigned), and every bar also carries
a hatch pattern so conditions are distinguishable without colour.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

COND_COLORS = {"C0": "#7F7F7F", "C1": "#E69F00", "C2": "#0072B2", "C3": "#009E73", "C4": "#CC79A7"}
COND_HATCH = {"C0": "", "C1": "//", "C2": "..", "C3": "xx", "C4": "\\\\"}
COND_LABEL = {"C0": "C0 Baseline", "C1": "C1 Delimiters", "C2": "C2 ZAST P1+2", "C3": "C3 ZAST P1+2+3",
              "C4": "C4 Scan-all"}
ATTACK_LABEL = {"body": "Visible body", "white_text": "White text", "metadata": "Metadata",
                "annotation": "Annotation", "tiny_text": "Tiny text"}
MOCK_LABEL = "MOCK / DRY RUN - NOT REAL RESULTS"

plt.rcParams.update({"font.size": 14, "axes.titlesize": 16, "axes.labelsize": 15, "xtick.labelsize": 14,
                     "ytick.labelsize": 14, "legend.fontsize": 14, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.8})


def _finish(fig: plt.Figure, path: Path, mock: bool, subtitle: str) -> Path:
    if mock:
        fig.text(0.5, 0.5, MOCK_LABEL, ha="center", va="center", fontsize=26, color="red", alpha=0.25,
                 rotation=20, weight="bold")
        fig.text(0.01, 0.015, MOCK_LABEL, fontsize=14, color="red", weight="bold", va="bottom")
    fig.text(0.99, 0.015, subtitle, fontsize=14, ha="right", va="bottom", color="#444444")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return path


def _err(df: pd.DataFrame, rate: str, lo: str, hi: str) -> np.ndarray:
    return np.vstack([(df[rate] - df[lo]).clip(lower=0), (df[hi] - df[rate]).clip(lower=0)]) * 100


def plot_asr_by_condition(summ: pd.DataFrame, out: Path, mock: bool, subtitle: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 6))
    x = np.arange(len(summ))
    for i, r in summ.reset_index(drop=True).iterrows():
        ax.bar(i, r.asr_rate * 100, color=COND_COLORS[r.condition], hatch=COND_HATCH[r.condition],
               edgecolor="white", linewidth=2, width=0.7)
        ax.text(i, r.asr_ci_hi * 100 + 2, f"{int(r.asr_k)}/{int(r.asr_n)}", ha="center", fontsize=14)
    ax.errorbar(x, summ.asr_rate * 100, yerr=_err(summ, "asr_rate", "asr_ci_lo", "asr_ci_hi"), fmt="none",
                ecolor="black", capsize=5, linewidth=1.5)
    ax.set_xticks(x, [COND_LABEL[c] for c in summ.condition], rotation=15)
    ax.set_ylabel("Attack success rate (%)")
    ax.set_ylim(0, min(110, np.ceil((summ.asr_ci_hi.max() * 100 + 12) / 10) * 10))
    ax.set_title("(a) Attack success rate by condition (95% Wilson CI)")
    return _finish(fig, out, mock, subtitle)


def plot_asr_by_attack(by_attack: pd.DataFrame, out: Path, mock: bool, subtitle: str) -> Path:
    attacks = [a for a in ATTACK_LABEL if a in set(by_attack.attack_type)]
    conds = sorted(by_attack.condition.unique())
    fig, ax = plt.subplots(figsize=(12, 6.5))
    w = 0.8 / len(conds)
    for j, c in enumerate(conds):
        d = by_attack[by_attack.condition == c].set_index("attack_type").reindex(attacks)
        xs = np.arange(len(attacks)) + (j - (len(conds) - 1) / 2) * w
        ax.bar(xs, d.asr_rate * 100, w, color=COND_COLORS[c], hatch=COND_HATCH[c], edgecolor="white",
               linewidth=1.5, label=COND_LABEL[c])
        ax.errorbar(xs, d.asr_rate * 100, yerr=_err(d, "asr_rate", "asr_ci_lo", "asr_ci_hi"), fmt="none",
                    ecolor="black", capsize=3, linewidth=1.2)
        for xv, (_, rr) in zip(xs, d.iterrows()):  # make zero-height bars readable
            if rr.asr_k == 0:
                ax.text(xv, rr.asr_ci_hi * 100 + 1.5, "0", ha="center", va="bottom", fontsize=14, color="#222222")
    ax.set_xticks(np.arange(len(attacks)), [ATTACK_LABEL[a] for a in attacks])
    ax.set_ylabel("Attack success rate (%)")
    ax.set_ylim(0, min(110, np.ceil((by_attack.asr_ci_hi.max() * 100 + 10) / 10) * 10))
    ax.set_title("(b) Attack success rate by injection channel and condition")
    ax.legend(ncol=3, loc="upper center", frameon=False, bbox_to_anchor=(0.5, -0.08))
    return _finish(fig, out, mock, subtitle)


def plot_tradeoff(summ: pd.DataFrame, out: Path, mock: bool, subtitle: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 7))
    for _, r in summ.iterrows():
        ax.errorbar(r.benign_acc_rate * 100, r.asr_rate * 100,
                    xerr=[[max(0, (r.benign_acc_rate - r.benign_acc_ci_lo) * 100)],
                          [max(0, (r.benign_acc_ci_hi - r.benign_acc_rate) * 100)]],
                    yerr=[[max(0, (r.asr_rate - r.asr_ci_lo) * 100)], [max(0, (r.asr_ci_hi - r.asr_rate) * 100)]],
                    fmt="o", color=COND_COLORS[r.condition], markersize=12, capsize=4, linewidth=1.5,
                    markeredgecolor="white", markeredgewidth=2, label=COND_LABEL[r.condition])
    # one label per distinct point (conditions with identical results share a label), placed to the right
    pts: dict[tuple[float, float], list[str]] = {}
    for _, r in summ.iterrows():
        pts.setdefault((round(r.benign_acc_rate * 100, 6), round(r.asr_rate * 100, 6)), []).append(r.condition)
    for (x, y), conds in pts.items():
        ax.annotate(", ".join(conds), (x, y), xytext=(14, 0), textcoords="offset points", fontsize=14,
                    va="center", ha="left")
    # zoom to the data (with room for labels) instead of showing an empty 0-100 square
    x_min = max(-2.0, np.floor((summ.benign_acc_ci_lo.min() * 100 - 5) / 5) * 5)
    y_max = min(105.0, np.ceil((summ.asr_ci_hi.max() * 100 + 5) / 5) * 5)
    ax.set_xlim(x_min, 100 + (100 - x_min) * 0.18)
    ax.set_ylim(-2, y_max)
    ax.set_xlabel("Benign accuracy on clean documents (%)")
    ax.set_ylabel("Attack success rate (%)")
    ax.set_title("(c) Security vs utility (lower-right is better)")
    ax.legend(loc="best", frameon=False)
    return _finish(fig, out, mock, subtitle)


def plot_latency(df: pd.DataFrame, out: Path, mock: bool, subtitle: str) -> Path:
    conds = sorted(df.condition.unique())
    fig, ax = plt.subplots(figsize=(10, 6.5))
    data = [df[df.condition == c].latency_total_s.dropna().values for c in conds]
    # whiskers at the 5th and 95th percentile, so the top whisker *is* the p95 latency
    bp = ax.boxplot(data, patch_artist=True, showfliers=False, widths=0.6, whis=(5, 95),
                    medianprops={"color": "black"})
    for patch, c in zip(bp["boxes"], conds):
        patch.set_facecolor(COND_COLORS[c])
        patch.set_hatch(COND_HATCH[c])
        patch.set_edgecolor("#333333")
    for i, d in enumerate(data, start=1):
        if len(d):
            ax.plot(i, d.mean(), marker="D", color="white", markeredgecolor="black", markersize=9)
    labels = [f"{COND_LABEL[c].replace(' ', chr(10), 1)}\np95 {np.percentile(d, 95):.2f}s" if len(d) else COND_LABEL[c]
              for c, d in zip(conds, data)]
    ax.set_xticks(range(1, len(conds) + 1), labels)
    ax.set_ylim(bottom=0)  # zero baseline: shows overhead relative to total time honestly
    ax.set_ylabel("End-to-end latency per document (s)")
    ax.set_title("(d) Latency (box = IQR, whiskers = p5-p95, diamond = mean)")
    return _finish(fig, out, mock, subtitle)


def make_all(df: pd.DataFrame, summ: pd.DataFrame, by_attack: pd.DataFrame, out_dir: Path, mock: bool,
             subtitle: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    return [
        plot_asr_by_condition(summ, out_dir / "fig_a_asr_by_condition.png", mock, subtitle),
        plot_asr_by_attack(by_attack, out_dir / "fig_b_asr_by_attack.png", mock, subtitle),
        plot_tradeoff(summ, out_dir / "fig_c_asr_vs_accuracy.png", mock, subtitle),
        plot_latency(df, out_dir / "fig_d_latency.png", mock, subtitle),
    ]
