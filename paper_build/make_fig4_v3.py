"""Regenerate Figure 4 without the '(b)' panel label, using the original plotting function so colours,
hatching, CIs and layout are identical. Data: results/summary.csv. Writes results/fig_b_asr_by_attack_v3.png."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

import matplotlib.axes  # noqa: E402
import pandas as pd  # noqa: E402

from eval import plots  # noqa: E402

s = pd.read_csv(ROOT / "results" / "summary.csv")
by_att = s[s.level == "attack_type"].copy()
for c in ("asr_k", "asr_n"):
    by_att[c] = by_att[c].astype(int)
print(by_att[["condition", "attack_type", "asr_k", "asr_n", "asr_rate", "asr_ci_lo", "asr_ci_hi"]]
      .round(3).to_string(index=False))

_orig = matplotlib.axes.Axes.set_title


def _no_panel_label(self, label, *a, **k):
    return _orig(self, label.replace("(b) ", "", 1), *a, **k)


matplotlib.axes.Axes.set_title = _no_panel_label
try:
    out = plots.plot_asr_by_attack(by_att, ROOT / "results" / "fig_b_asr_by_attack_v3.png", mock=False,
                                   subtitle="llama3.2:latest@a80c4f17acd5 (3.2B, Q4_K_M); n=1950 runs")
finally:
    matplotlib.axes.Axes.set_title = _orig
print("wrote", out)
