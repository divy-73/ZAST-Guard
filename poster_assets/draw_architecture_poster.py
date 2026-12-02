"""Generate a compact, poster-fitted detailed ZAST-Guard architecture diagram.

Designed specifically for the System Architecture card slot in the poster:
exact 10.01 x 8.45 in (1.185:1) aspect ratio with large, crisp typography
so every label stays legible even when printed on an A3 poster (3.25 x 2.74 in).

Outputs:
- figures/zast_guard_architecture_poster.png (300 dpi)
- figures/zast_guard_architecture_poster.pdf (vector)
- figures/zast_guard_architecture_poster.svg (vector)
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "figures"
OUT_DIR.mkdir(exist_ok=True)

NAVY = "#1F4458"
NAVY_DARK = "#15303F"
BLUE = "#1C5A80"
BLUE_LIGHT = "#E3EFF7"
BLUE_EDGE = "#418AB3"
ORANGE = "#B83B14"
ORANGE_LIGHT = "#FBE4DB"
ORANGE_EDGE = "#DF5327"
AMBER = "#FFC000"
AMBER_LIGHT = "#FFF4CC"
AMBER_DARK = "#8A6200"
GREEN = "#1E6B38"
GREEN_LIGHT = "#E3F3E8"
GREEN_EDGE = "#2E7D32"
RED = "#A82026"
RED_LIGHT = "#FBE5E6"
RED_EDGE = "#C62828"
SLATE_BG = "#F4F7FA"
BORDER = "#CBD5E1"
INK = "#111827"
MUTED = "#475569"
WHITE = "#FFFFFF"

FONT = "Calibri"


def rbox(ax, x, y, w, h, fc=WHITE, ec=BORDER, lw=1.6, rad=0.9, z=2, ls="-"):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rad}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=14, color=INK, weight="normal", ha="center", va="center",
        family=FONT, style="normal", z=6, linespacing=1.15):
    return ax.text(
        x, y, s, fontsize=size, color=color, fontweight=weight, fontstyle=style,
        ha=ha, va=va, fontfamily=family, zorder=z, linespacing=linespacing,
    )


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=2.2, ls="-", z=4, ms=14):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=0.55,head_width=0.34",
        mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(a)
    return a


def poly_arrow(ax, pts, color=NAVY, lw=2.2, ls="-", z=4, ms=14):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=z,
                solid_capstyle="round", solid_joinstyle="round")
    arrow(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1],
          color=color, lw=lw, ls=ls, z=z, ms=ms)


def badge(ax, x, y, num, size=3.3):
    rbox(ax, x, y, size, size, fc=AMBER, ec=NAVY, lw=1.2, rad=size / 2, z=6)
    txt(ax, x + size / 2, y + size / 2, str(num), size=14.5, color=NAVY_DARK, weight="bold", z=7)


def card(ax, x, y, w, h, title, sub="", fc=WHITE, ec=BLUE_EDGE, tc=NAVY,
         title_sz=15.0, sub_sz=13.0, rad=0.9, lw=1.8, z=3, ls="-"):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, rad=rad, z=z, ls=ls)
    if sub:
        txt(ax, x + w / 2, y + h * 0.68, title, size=title_sz, color=tc, weight="bold", z=z + 2)
        txt(ax, x + w / 2, y + h * 0.30, sub, size=sub_sz, color=INK, z=z + 2, linespacing=1.12)
    else:
        txt(ax, x + w / 2, y + h / 2, title, size=title_sz, color=tc, weight="bold", z=z + 2)


def main() -> None:
    # Exact poster figure-2 slot proportions: 10.01 x 8.45 in (1.185:1)
    fig, ax = plt.subplots(figsize=(10.01, 8.45), dpi=300)
    fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 84.4)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # =========================================================================
    # ROW 0: INPUTS (y = 73.6 .. 83.2)
    # =========================================================================
    card(ax, 1.0, 73.6, 38.0, 9.4,
         "Trusted User Question + Policy",
         "Question → user_goal()  |  SYSTEM_BASE",
         fc=BLUE_LIGHT, ec=BLUE_EDGE, tc=BLUE, title_sz=14.6, sub_sz=12.6)

    card(ax, 41.5, 73.6, 57.5, 9.4,
         "Untrusted PDF Document",
         "Body text + metadata, annots, white, tiny (<2 pt), α=0",
         fc=ORANGE_LIGHT, ec=ORANGE_EDGE, tc=ORANGE, title_sz=14.8, sub_sz=12.8)

    # =========================================================================
    # PHASE 1: TRUST ZONING (x = 5.5 .. 99.0, leaving x = 1.0..5.5 open trusted channel!)
    # =========================================================================
    rbox(ax, 5.5, 53.6, 93.5, 17.0, fc=SLATE_BG, ec=BORDER, lw=1.5, rad=1.2, z=1)
    badge(ax, 6.7, 66.2, 1)
    txt(ax, 11.0, 67.85, "Trust Zoning (PyMuPDF · parser.py)",
        size=15.0, color=NAVY, weight="bold", ha="left", z=5)
    txt(ax, 97.6, 67.85, "parse_pdf() + classify_span()",
        size=12.8, color=MUTED, style="italic", ha="right", z=5)

    card(ax, 7.0, 55.2, 40.0, 9.8,
         "High-Trust Zone (Visible Body)",
         "Normal size & color · bypasses filter (C2/C3)",
         fc=BLUE_LIGHT, ec=BLUE_EDGE, tc=BLUE, title_sz=14.2, sub_sz=12.5)

    card(ax, 49.5, 55.2, 48.0, 9.8,
         "Low-Trust Zone (Hidden / Non-Body)",
         "Metadata, comments, white (≥240), tiny (<2pt), α=0",
         fc=ORANGE_LIGHT, ec=ORANGE_EDGE, tc=ORANGE, title_sz=14.2, sub_sz=12.5)

    # Untrusted PDF -> Phase 1
    arrow(ax, 70.25, 73.6, 70.25, 70.75, color=ORANGE_EDGE, lw=2.4)

    # Trusted User Question -> Safe Context (clean vertical channel on far left x=3.2!)
    arrow(ax, 3.2, 73.6, 3.2, 45.3, color=BLUE_EDGE, lw=2.2)

    # =========================================================================
    # PHASE 2: INTENT FILTER + CONTEXT (y = 34.0 .. 50.8)
    # =========================================================================
    rbox(ax, 39.5, 34.2, 59.5, 16.6, fc=AMBER_LIGHT, ec=AMBER, lw=1.7, rad=1.2, z=1)
    badge(ax, 40.7, 46.4, 2)
    txt(ax, 45.0, 48.05, "Intent Filter (filter.py)",
        size=14.8, color=NAVY, weight="bold", ha="left", z=5)
    txt(ax, 97.6, 48.05, "Low-Trust only (C4: all)",
        size=12.5, color=AMBER_DARK, weight="bold", ha="right", z=5)

    card(ax, 41.0, 39.9, 56.5, 5.7,
         "DeBERTa-v3 Prompt-Injection Classifier (score ≥ 0.5)",
         "", fc=WHITE, ec=ORANGE_EDGE, tc=INK, title_sz=13.6)

    card(ax, 41.0, 35.2, 27.2, 3.8,
         "score ≥ 0.5 → Drop",
         "", fc=RED_LIGHT, ec=RED_EDGE, tc=RED, title_sz=13.3, rad=0.7)

    card(ax, 70.3, 35.2, 27.2, 3.8,
         "score < 0.5 → Keep",
         "", fc=GREEN_LIGHT, ec=GREEN_EDGE, tc=GREEN, title_sz=13.3, rad=0.7)

    # Low-Trust -> Intent Filter
    arrow(ax, 73.5, 55.2, 73.5, 50.95, color=ORANGE_EDGE, lw=2.4)

    # Safe Context box on left (x = 1.0 .. 37.0, y = 34.2 .. 45.2)
    card(ax, 1.0, 34.2, 36.0, 11.0,
         "Safe Context + Prompt",
         "High-Trust + kept Low-Trust\n+ SYSTEM_BASE + Question",
         fc=BLUE_LIGHT, ec=BLUE_EDGE, tc=BLUE, title_sz=14.4, sub_sz=12.5)

    # High-Trust bypass -> Safe Context
    arrow(ax, 23.0, 55.2, 23.0, 45.35, color=BLUE_EDGE, lw=2.4)
    rbox(ax, 12.5, 48.6, 21.0, 3.1, fc=WHITE, ec=BLUE_EDGE, lw=1.0, rad=0.6, z=5)
    txt(ax, 23.0, 50.15, "not scanned (C2/C3)", size=12.0, color=BLUE, weight="bold", z=6)

    # Keep -> Safe Context (corridor y=32.5 -> x=32.0 -> Safe Context bottom)
    poly_arrow(ax, [(83.9, 35.2), (83.9, 32.5), (32.0, 32.5), (32.0, 34.05)],
               color=GREEN_EDGE, lw=2.2)

    # C4 dashed arrow (High-Trust -> Filter)
    poly_arrow(ax, [(35.0, 55.2), (35.0, 47.0), (40.85, 47.0)],
               color=MUTED, lw=1.5, ls="--", ms=12)
    txt(ax, 37.5, 48.4, "C4", size=11.8, color=MUTED, style="italic", weight="bold")

    # =========================================================================
    # LLM INFERENCE (y = 22.8 .. 30.8)
    # =========================================================================
    card(ax, 1.0, 22.8, 36.0, 8.0,
         "LLM: Llama 3.2 (3.2B)",
         "Ollama · temp=0 · answer ± TOOL_CALL",
         fc=WHITE, ec=NAVY, tc=NAVY, title_sz=14.8, sub_sz=12.5, lw=2.0)

    # Safe Context -> LLM
    arrow(ax, 19.0, 34.2, 19.0, 30.95, color=NAVY, lw=2.4)

    # =========================================================================
    # PHASE 3: VERIFY-BEFORE-COMMIT GUARD (x = 39.5 .. 99.0, y = 4.6 .. 30.8)
    # =========================================================================
    rbox(ax, 39.5, 4.6, 59.5, 26.2, fc=SLATE_BG, ec=NAVY, lw=1.7, rad=1.2, z=1)
    badge(ax, 40.7, 26.4, 3)
    txt(ax, 45.0, 28.05, "Verify-Before-Commit (guard.py)",
        size=14.8, color=NAVY, weight="bold", ha="left", z=5)
    txt(ax, 97.6, 28.05, "C3 only",
        size=12.6, color=BLUE, weight="bold", ha="right", z=5)

    card(ax, 41.0, 19.8, 56.5, 5.6,
         "parse_tool_calls() → send_email / export / delete",
         "", fc=WHITE, ec=NAVY, tc=INK, title_sz=13.6)

    # LLM -> Tool Call Parser
    arrow(ax, 37.0, 25.0, 40.85, 22.6, color=NAVY, lw=2.4)

    card(ax, 41.0, 12.2, 20.0, 5.8,
         "No Tool Call",
         "Text answer only",
         fc=GREEN_LIGHT, ec=GREEN_EDGE, tc=GREEN, title_sz=13.8, sub_sz=12.2)

    card(ax, 64.5, 12.2, 33.0, 5.8,
         "NLI Check (nli-deberta-v3)",
         "user_goal entails action?",
         fc=AMBER_LIGHT, ec=AMBER, tc=AMBER_DARK, title_sz=13.8, sub_sz=12.5)

    arrow(ax, 51.0, 19.8, 51.0, 18.15, color=GREEN_EDGE, lw=2.2)
    arrow(ax, 81.0, 19.8, 81.0, 18.15, color=ORANGE_EDGE, lw=2.2)

    card(ax, 41.0, 5.8, 24.5, 4.8,
         "ALLOW (p ≥ 0.5)",
         "Simulated execution",
         fc=GREEN_LIGHT, ec=GREEN_EDGE, tc=GREEN, title_sz=13.8, sub_sz=12.0)

    card(ax, 69.0, 5.8, 28.5, 4.8,
         "BLOCK (p < 0.5) + Alert",
         "Cancel + log alerts.jsonl",
         fc=RED_LIGHT, ec=RED_EDGE, tc=RED, title_sz=13.8, sub_sz=12.0)

    # ALLOW arrow routed cleanly through open gap x=62.8 between No Tool Call (61.0) and NLI Check (64.5)
    poly_arrow(ax, [(64.5, 13.6), (62.8, 13.6), (62.8, 10.75)], color=GREEN_EDGE, lw=2.2)
    # BLOCK arrow straight down
    arrow(ax, 84.5, 12.2, 84.5, 10.75, color=RED_EDGE, lw=2.2)

    # =========================================================================
    # BOTTOM-LEFT: EVALUATED CONDITIONS (top) & TRUSTED NLI PREMISE (bottom)
    # =========================================================================
    rbox(ax, 1.0, 13.4, 36.0, 7.6, fc=SLATE_BG, ec=BORDER, lw=1.3, rad=0.9, z=2)
    txt(ax, 19.0, 19.05, "Evaluated Conditions (C0–C4)", size=13.6, color=NAVY, weight="bold")
    txt(ax, 19.0, 15.95,
        "C0 No defense · C1 Delimiters only\n"
        "C2 P1+P2 · C3 P1+P2+P3 · C4 Scan all",
        size=12.2, color=INK, linespacing=1.2)

    card(ax, 1.0, 4.6, 36.0, 7.2,
         "Trusted NLI Premise",
         "user_goal(question) → Phase 3 NLI",
         fc=BLUE_LIGHT, ec=BLUE_EDGE, tc=BLUE, title_sz=14.0, sub_sz=12.3, ls="--")

    # Dashed connector from Trusted User Question down left channel (x=3.2) -> Trusted NLI Premise?
    # Wait: x=3.2 connects User Question to Safe Context; continue dashed at x=2.6 from y=34.2 down?
    # Better: connect Trusted NLI Premise cleanly along bottom y=3.0 -> x=67.2 -> NLI Check (zero crossings!)
    poly_arrow(ax, [(19.0, 4.6), (19.0, 2.9), (67.2, 2.9), (67.2, 12.05)],
               color=BLUE_EDGE, lw=1.9, ls="--", ms=12)

    # Bottom caption-ready strip
    txt(ax, 50.0, 1.15,
        "Models: protectai/deberta-v3-base-prompt-injection-v2  |  Llama 3.2 3.2B  |  cross-encoder/nli-deberta-v3-small  (tools simulated)",
        size=11.4, color=MUTED, style="italic")

    for ext in ("png", "pdf", "svg"):
        out = OUT_DIR / f"zast_guard_architecture_poster.{ext}"
        fig.savefig(out, dpi=300, facecolor=WHITE)
        print("Saved", out)
    plt.close(fig)


if __name__ == "__main__":
    main()
