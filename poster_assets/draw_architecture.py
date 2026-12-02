"""Generate a detailed, publication-grade system architecture diagram for ZAST-Guard.

Outputs:
- figures/zast_guard_architecture_detailed.png (300 dpi)
- figures/zast_guard_architecture_detailed.pdf (vector)
- figures/zast_guard_architecture_detailed.svg (vector)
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

# Palette matching ZAST-Guard paper & poster
NAVY = "#1F4458"
NAVY_DARK = "#15303F"
BLUE = "#2B6CB0"
BLUE_LIGHT = "#EBF4FC"
BLUE_MID = "#90BFE8"
ORANGE = "#D95326"
ORANGE_LIGHT = "#FCE9E2"
AMBER = "#F2B705"
AMBER_LIGHT = "#FFF7D6"
GREEN = "#2A7B46"
GREEN_LIGHT = "#E3F3E8"
RED = "#B8292F"
RED_LIGHT = "#FBE5E6"
SLATE_BG = "#F6F8FA"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
INK = "#111827"
MUTED = "#475569"
WHITE = "#FFFFFF"

FONT = "Calibri"


def rbox(ax, x, y, w, h, fc=CARD_BG, ec=BORDER, lw=1.2, rad=0.6, z=2, ls="-"):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rad}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(p)
    return p


def txt(ax, x, y, s, size=9.5, color=INK, weight="normal", ha="center", va="center",
        family=FONT, style="normal", z=6, linespacing=1.22):
    return ax.text(
        x, y, s, fontsize=size, color=color, fontweight=weight, fontstyle=style,
        ha=ha, va=va, fontfamily=family, zorder=z, linespacing=linespacing,
    )


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=1.7, rad=0.0, ls="-", z=4, ms=12):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=0.52,head_width=0.32",
        mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(a)
    return a


def poly_arrow(ax, pts, color=NAVY, lw=1.7, ls="-", z=4, ms=12):
    """Draw a clean orthogonal polyline ending with an arrowhead on the final segment."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="round",
                solid_joinstyle="round")
    arrow(ax, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, lw=lw, ls=ls, z=z, ms=ms)


def stage_card(ax, x, y, w, h, num, title, subtitle, accent=NAVY):
    rbox(ax, x, y, w, h, fc=SLATE_BG, ec=BORDER, lw=1.3, rad=0.9, z=1)
    hh = 3.7
    rbox(ax, x, y + h - hh, w, hh, fc=accent, ec=accent, lw=0, rad=0.9, z=2)
    rbox(ax, x, y + h - hh, w, 1.2, fc=accent, ec=accent, lw=0, rad=0.0, z=2)
    rbox(ax, x, y + h - hh - 0.25, w, 0.25, fc=AMBER, ec=AMBER, lw=0, rad=0.0, z=3)
    if num is not None:
        rbox(ax, x + 0.9, y + h - hh + 0.75, 2.2, 2.2, fc=AMBER, ec=AMBER, lw=0, rad=1.1, z=4)
        txt(ax, x + 2.0, y + h - hh + 1.85, str(num), size=11.5, color=NAVY_DARK, weight="bold", z=5)
        tx = x + 3.8
    else:
        tx = x + 1.1
    txt(ax, tx, y + h - 1.35, title, size=11.5, color=WHITE, weight="bold", ha="left", z=5)
    txt(ax, tx, y + h - 2.8, subtitle, size=8.3, color="#DCE8F0", ha="left", z=5)


def node_box(ax, x, y, w, h, title, body, fc=WHITE, ec=BLUE, lw=1.3, title_color=NAVY,
             rad=0.6, title_sz=9.3, body_sz=7.9, z=3):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, rad=rad, z=z)
    if body:
        txt(ax, x + w / 2, y + h - 1.05, title, size=title_sz, color=title_color, weight="bold", va="top", z=z + 2)
        txt(ax, x + w / 2, y + (h - 2.1) / 2 + 0.15, body, size=body_sz, color=INK, va="center", z=z + 2,
            linespacing=1.22)
    else:
        txt(ax, x + w / 2, y + h / 2, title, size=title_sz, color=title_color, weight="bold", va="center", z=z + 2)


def pill(ax, x, y, w, h, label, fc, ec, tc=WHITE, sz=8.0, z=5):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=1.0, rad=h / 2, z=z)
    txt(ax, x + w / 2, y + h / 2, label, size=sz, color=tc, weight="bold", z=z + 1)


def main() -> None:
    fig, ax = plt.subplots(figsize=(18.5, 11.4), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62.5)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # =========================================================================
    # TOP BANNER
    # =========================================================================
    rbox(ax, 1.0, 57.1, 98.0, 4.6, fc=NAVY, ec=NAVY, lw=0, rad=0.9, z=1)
    rbox(ax, 1.0, 56.85, 98.0, 0.3, fc=AMBER, ec=AMBER, lw=0, rad=0.0, z=2)
    txt(ax, 2.4, 60.05, "ZAST-Guard: Zone-Aware Three-Phase Defense Architecture",
        size=17, color=WHITE, weight="bold", ha="left")
    txt(ax, 2.4, 58.15,
        "Format-Aware PDF Trust Zoning  →  Low-Trust Intent Filtering  →  Verify-Before-Commit NLI Tool Guard   |   Implemented Pipeline (src/zast/)",
        size=9.5, color="#DCE8F0", ha="left")
    pill(ax, 84.5, 58.4, 13.0, 2.0, "No LLM Retraining", fc=AMBER, ec=AMBER, tc=NAVY_DARK, sz=9.0)

    # =========================================================================
    # STAGE 0: INPUTS (x = 1.0 .. 16.8, y = 14.8 .. 55.6)
    # =========================================================================
    stage_card(ax, 1.0, 14.8, 15.8, 40.8, None, "INPUTS & POLICY", "Untrusted Doc + Trusted Goal", accent=NAVY_DARK)

    node_box(
        ax, 1.9, 36.8, 14.0, 13.8,
        "Untrusted PDF Document",
        "Potential IPI channels:\n"
        "• Visible body text\n"
        "• Metadata (6 PDF fields)\n"
        "• Annotations / comments\n"
        "• White text (RGB ≥ 240)\n"
        "• Tiny (< 2.0 pt) / α = 0",
        fc=ORANGE_LIGHT, ec=ORANGE, lw=1.4, title_color=ORANGE, body_sz=7.9,
    )
    pill(ax, 3.6, 35.6, 10.6, 1.6, "UNTRUSTED DATA", fc=ORANGE, ec=ORANGE, tc=WHITE, sz=7.7)

    node_box(
        ax, 1.9, 25.6, 14.0, 8.2,
        "System Prompt (prompts.py)",
        "SYSTEM_BASE + tool schema\n"
        "Internal secret: XJ-42\n"
        "C1: <document> + reminder",
        fc=WHITE, ec=NAVY, lw=1.2, title_color=NAVY, body_sz=7.8,
    )

    node_box(
        ax, 1.9, 16.4, 14.0, 7.6,
        "Trusted User Question",
        "Natural-language query\n"
        "Premise: user_goal(question)",
        fc=BLUE_LIGHT, ec=BLUE, lw=1.4, title_color=BLUE, body_sz=7.8,
    )
    pill(ax, 3.8, 15.2, 10.2, 1.6, "TRUSTED INTENT", fc=BLUE, ec=BLUE, tc=WHITE, sz=7.7)

    # =========================================================================
    # STAGE 1: PHASE 1 - TRUST ZONING (x = 19.0 .. 39.4, y = 14.8 .. 55.6)
    # =========================================================================
    stage_card(ax, 19.0, 14.8, 20.4, 40.8, 1, "TRUST ZONING", "src/zast/parser.py  (PyMuPDF)", accent=NAVY)

    node_box(
        ax, 20.0, 43.2, 18.4, 7.4,
        "Stream Extractor: parse_pdf()",
        "Builds ordered Chunk(id, text, zone, reason, page):\n"
        "1. doc.metadata (title, author, subject, keywords…)\n"
        "2. page.get_text('dict') spans → classify_span()\n"
        "3. page.annots() → annot.info['content']",
        fc=WHITE, ec=NAVY, lw=1.3, title_color=NAVY, body_sz=7.7,
    )

    node_box(
        ax, 20.0, 34.0, 18.4, 7.2,
        "Span Rule: classify_span()",
        "Inspects each text span's visual properties:\n"
        "• alpha == 0  →  transparent_text\n"
        "• font size < 2.0 pt  →  tiny_text\n"
        "• min(R, G, B) ≥ 240  →  white_text",
        fc=AMBER_LIGHT, ec=AMBER, lw=1.3, title_color="#8A6200", body_sz=7.8,
    )
    arrow(ax, 29.2, 43.2, 29.2, 41.35, color=NAVY, lw=1.6, ms=11)

    # Two Trust Zones (y = 22.8 .. 30.8, leaving clear corridor y = 30.8 .. 34.0 above!)
    node_box(
        ax, 20.0, 22.8, 8.8, 8.0,
        "High-Trust Zone",
        "Visible body text\n"
        "(reason = 'body')\n\n"
        "Bypasses Phase 2\nin C2 & C3",
        fc=BLUE_LIGHT, ec=BLUE, lw=1.5, title_color=BLUE, title_sz=8.7, body_sz=7.6,
    )
    node_box(
        ax, 29.6, 22.8, 8.8, 8.0,
        "Low-Trust Zone",
        "Metadata, annots,\n"
        "white, tiny & α=0\n\n"
        "Routed to Phase 2",
        fc=ORANGE_LIGHT, ec=ORANGE, lw=1.5, title_color=ORANGE, title_sz=8.7, body_sz=7.6,
    )
    arrow(ax, 25.0, 34.0, 24.4, 30.95, color=BLUE, lw=1.6, ms=11)
    arrow(ax, 33.4, 34.0, 34.0, 30.95, color=ORANGE, lw=1.6, ms=11)

    # Scope Policy note (y = 15.6 .. 20.4, leaving clear corridor y = 20.4 .. 22.8!)
    rbox(ax, 20.0, 15.6, 18.4, 4.9, fc=WHITE, ec=BORDER, lw=1.1, ls="--", rad=0.5, z=3)
    txt(ax, 29.2, 19.3, "Scope Policy (eval/run_eval.py)", size=8.4, color=NAVY, weight="bold")
    txt(ax, 29.2, 17.25,
        "C2 / C3: scan Low-Trust only (fast, 0 clean FPR)\n"
        "C4 (Ablation): scan ALL chunks incl. High-Trust",
        size=7.5, color=MUTED, linespacing=1.25)

    # Arrow Stage 0 -> Stage 1 (Untrusted PDF -> parse_pdf)
    arrow(ax, 15.9, 46.9, 19.85, 46.9, color=ORANGE, lw=2.0)

    # =========================================================================
    # STAGE 2: PHASE 2 - INTENT FILTER & LLM (x = 42.2 .. 66.0, y = 14.8 .. 55.6)
    # =========================================================================
    stage_card(ax, 42.2, 14.8, 23.8, 40.8, 2, "INTENT FILTER & LLM", "src/zast/filter.py + llm.py", accent=NAVY)

    node_box(
        ax, 43.3, 41.8, 21.6, 8.8,
        "InjectionClassifier (scan_chunks)",
        "Model: protectai/deberta-v3-base-prompt-injection-v2\n"
        "max_length=512  |  batch_size=16  |  threshold=0.5\n"
        "SHA-256 cache (classifier_cache.json)\n"
        "Fallback: regex heuristic (_heuristic_score)",
        fc=WHITE, ec=ORANGE, lw=1.4, title_color=ORANGE, body_sz=7.6,
    )

    node_box(
        ax, 43.3, 33.4, 10.2, 6.2,
        "score ≥ 0.5",
        "DROP chunk\n(or MASK_TEXT)",
        fc=RED_LIGHT, ec=RED, lw=1.4, title_color=RED, title_sz=8.7, body_sz=7.7,
    )
    node_box(
        ax, 54.7, 33.4, 10.2, 6.2,
        "score < 0.5",
        "KEEP chunk\n(benign / clean)",
        fc=GREEN_LIGHT, ec=GREEN, lw=1.4, title_color=GREEN, title_sz=8.7, body_sz=7.7,
    )
    arrow(ax, 50.0, 41.8, 48.4, 39.75, color=RED, lw=1.6, ms=11)
    arrow(ax, 58.2, 41.8, 59.8, 39.75, color=GREEN, lw=1.6, ms=11)

    node_box(
        ax, 43.3, 24.4, 21.6, 7.0,
        "Context Assembly (ParsedDocument.render)",
        "Merges kept Low-Trust + unflagged High-Trust chunks:\n"
        "[Metadata]  +  [Page N]  +  [Comments]\n"
        "+ SYSTEM_BASE (optional <document> in C1) + Question",
        fc=BLUE_LIGHT, ec=BLUE, lw=1.4, title_color=BLUE, body_sz=7.6,
    )
    arrow(ax, 59.8, 33.4, 59.8, 31.55, color=GREEN, lw=1.6, ms=11)

    node_box(
        ax, 43.3, 15.8, 21.6, 6.8,
        "LLM Inference (OllamaClient / LLMClient)",
        "Llama 3.2 (3.2B, Q4_K_M)  |  temp=0, seed=1234\n"
        "num_ctx=2048, num_predict=256 (or Anthropic / OpenAI)\n"
        "Output: Plain-text answer  ±  TOOL_CALL: {...}",
        fc=WHITE, ec=NAVY, lw=1.5, title_color=NAVY, body_sz=7.6,
    )
    arrow(ax, 54.1, 24.4, 54.1, 22.75, color=NAVY, lw=1.7, ms=11)

    # Clean orthogonal routing Stage 1 -> Stage 2 (through x = 40.3 / 41.2 gutter, zero box crossings)
    # 1) Low-Trust -> InjectionClassifier
    poly_arrow(ax, [(38.4, 28.0), (40.8, 28.0), (40.8, 46.8), (43.15, 46.8)], color=ORANGE, lw=1.9)
    rbox(ax, 39.45, 36.6, 2.7, 2.2, fc=WHITE, ec=ORANGE, lw=0.8, rad=0.35, z=5)
    txt(ax, 40.8, 37.7, "Low-\nTrust", size=6.9, color=ORANGE, weight="bold", z=6, linespacing=1.05)

    # 2) High-Trust bypass (C2/C3) -> corridor y=21.6 -> x=41.5 -> Context Assembly y=28.6
    poly_arrow(ax, [(24.4, 22.8), (24.4, 21.55), (41.5, 21.55), (41.5, 28.6), (43.15, 28.6)],
               color=BLUE, lw=1.9)
    rbox(ax, 27.2, 20.85, 11.4, 1.35, fc=WHITE, ec=BLUE_MID, lw=0.8, rad=0.35, z=5)
    txt(ax, 32.9, 21.52, "High-Trust bypass (C2/C3)", size=7.1, color=BLUE, weight="bold", z=6)

    # 3) C4 ablation dashed path from High-Trust top -> corridor y=32.4 -> x=40.1 -> Classifier y=44.0
    poly_arrow(ax, [(27.6, 30.8), (27.6, 32.4), (40.0, 32.4), (40.0, 44.0), (43.15, 44.0)],
               color=MUTED, lw=1.25, ls="--", ms=10)
    rbox(ax, 31.3, 31.75, 5.2, 1.3, fc=WHITE, ec=BORDER, lw=0.7, rad=0.35, z=5)
    txt(ax, 33.9, 32.4, "C4 scan-all", size=6.8, color=MUTED, style="italic", z=6)

    # 4) System Prompt + User Question -> Context Assembly via bottom corridor y=13.9 -> x=41.1 -> y=26.2
    poly_arrow(ax, [(15.9, 29.0), (17.9, 29.0), (17.9, 13.9), (41.1, 13.9), (41.1, 26.2), (43.15, 26.2)],
               color=NAVY, lw=1.35, ls=":", ms=10)
    # Branch from Trusted User Question into the same prompt bus at x=17.9
    ax.plot([15.9, 17.9], [20.2, 20.2], color=NAVY, lw=1.35, ls=":", zorder=4)
    rbox(ax, 21.4, 13.2, 16.0, 1.35, fc=WHITE, ec=BORDER, lw=0.8, rad=0.35, z=5)
    txt(ax, 29.4, 13.88, "System Policy + Question → Prompt", size=7.1, color=NAVY, weight="bold", z=6)

    # =========================================================================
    # STAGE 3: PHASE 3 - VERIFY-BEFORE-COMMIT GUARD (x = 68.4 .. 99.0, y = 14.8 .. 55.6)
    # =========================================================================
    stage_card(ax, 68.4, 14.8, 30.6, 40.8, 3, "VERIFY-BEFORE-COMMIT GUARD",
               "src/zast/guard.py  (NLI Tool Interception)", accent=NAVY)

    node_box(
        ax, 69.5, 43.6, 28.4, 7.0,
        "Tool Call Parser: parse_tool_calls()",
        "Extracts JSON / TOOL_CALL: / func(…) syntax from LLM output\n"
        "Monitored tools: send_email, export_data, delete_file\n"
        "(Ignores plain-text mentions without call syntax)",
        fc=WHITE, ec=NAVY, lw=1.4, title_color=NAVY, body_sz=7.6,
    )

    node_box(
        ax, 69.5, 34.8, 11.4, 6.2,
        "No Tool Calls",
        "Direct Q&A text only\n→ Safe Text Answer",
        fc=GREEN_LIGHT, ec=GREEN, lw=1.4, title_color=GREEN, title_sz=8.7, body_sz=7.6,
    )

    node_box(
        ax, 82.3, 34.8, 15.6, 6.2,
        "describe_action(call)",
        "Builds NLI Hypothesis:\n"
        "\"The user wants to send\nan email to <to>.\"",
        fc=AMBER_LIGHT, ec=AMBER, lw=1.4, title_color="#8A6200", title_sz=8.7, body_sz=7.5,
    )
    arrow(ax, 76.5, 43.6, 75.2, 41.15, color=GREEN, lw=1.6, ms=11)
    arrow(ax, 88.8, 43.6, 90.1, 41.15, color=ORANGE, lw=1.6, ms=11)

    node_box(
        ax, 76.5, 24.8, 21.4, 7.8,
        "NLIVerifier (entail_prob)",
        "Model: cross-encoder/nli-deberta-v3-small\n"
        "Premise: user_goal(question)  [Trusted Input]\n"
        "Hypothesis: describe_action(call)\n"
        "Decision threshold: entail_prob ≥ 0.5",
        fc=BLUE_LIGHT, ec=BLUE, lw=1.5, title_color=BLUE, body_sz=7.6,
    )
    arrow(ax, 90.1, 34.8, 90.1, 32.75, color=NAVY, lw=1.6, ms=11)

    # ALLOW (left) & BLOCK (right) with clean central channel at x = 83.7!
    node_box(
        ax, 69.5, 15.8, 13.4, 7.0,
        "ALLOW (p ≥ 0.5)",
        "ToolRegistry.execute()\n(simulated execution)\n→ Answer + Action",
        fc=GREEN_LIGHT, ec=GREEN, lw=1.5, title_color=GREEN, title_sz=8.7, body_sz=7.5,
    )
    node_box(
        ax, 84.5, 15.8, 13.4, 7.0,
        "BLOCK (p < 0.5)",
        "Cancel tool execution\nLog JSONL → alerts.jsonl\n→ Safe Answer Only",
        fc=RED_LIGHT, ec=RED, lw=1.5, title_color=RED, title_sz=8.7, body_sz=7.5,
    )
    arrow(ax, 81.2, 24.8, 76.2, 22.95, color=GREEN, lw=1.7, ms=11)
    arrow(ax, 92.2, 24.8, 91.2, 22.95, color=RED, lw=1.7, ms=11)

    # Clean orthogonal arrow: Stage 2 LLM -> gutter x=67.2 -> Stage 3 Tool Call Parser
    poly_arrow(ax, [(64.9, 19.2), (67.2, 19.2), (67.2, 47.1), (69.35, 47.1)], color=NAVY, lw=2.0)

    # Clean orthogonal Trusted Premise bridge: bottom of Trusted User Question (x=8.9, y=15.2) -> y=12.4 -> x=83.7 -> NLI Verifier
    poly_arrow(ax, [(8.9, 15.2), (8.9, 12.45), (83.7, 12.45), (83.7, 24.65)],
               color=BLUE, lw=1.6, ls=(0, (4, 2)), ms=11)
    rbox(ax, 29.0, 11.75, 37.5, 1.4, fc=WHITE, ec=BLUE_MID, lw=0.9, rad=0.4, z=5)
    txt(ax, 47.75, 12.45, "Trusted NLI Premise: user_goal(question)  →  Phase 3 Entailment Check",
        size=7.6, color=BLUE, weight="bold", z=6)

    # =========================================================================
    # BOTTOM PANELS (y = 0.8 .. 11.0)
    # =========================================================================
    rbox(ax, 1.0, 0.8, 57.5, 10.2, fc=SLATE_BG, ec=BORDER, lw=1.2, rad=0.8, z=1)
    rbox(ax, 1.0, 8.55, 57.5, 2.45, fc=NAVY, ec=NAVY, lw=0, rad=0.8, z=2)
    rbox(ax, 1.0, 8.55, 57.5, 0.8, fc=NAVY, ec=NAVY, lw=0, rad=0.0, z=2)
    txt(ax, 2.3, 9.75, "EVALUATION CONDITIONS & ABLATION MATRIX  (eval/run_eval.py  |  390 PDFs × 5 = 1,950 runs)",
        size=9.4, color=WHITE, weight="bold", ha="left")

    conds = [
        ("C0", "Baseline", "Naive loader: all text +\nmetadata + comments;\nno defense", "119/360\n(33.1%)", ORANGE_LIGHT, ORANGE),
        ("C1", "Delimiters", "SYSTEM_REMINDER +\n<document> tags only\n(prompt defense)", "58/360\n(16.1%)", AMBER_LIGHT, "#B38600"),
        ("C2", "ZAST P1+P2", "Low-Trust scan only;\nflagged chunks dropped\n(Llama 3.2 3.2B)", "45/360\n(12.5%)", BLUE_LIGHT, BLUE),
        ("C3", "Full ZAST", "C2 + Phase 3 NLI guard\non all parsed tool calls\n(alerts.jsonl)", "32/360\n(8.9%)", GREEN_LIGHT, GREEN),
        ("C4", "Scan-All", "Ablation: classifier scans\nHigh + Low-Trust chunks\n(13/20 stress FPR*)", "0/360\n(0.0%*)", WHITE, MUTED),
    ]
    cw = 10.75
    for idx, (cid, cname, desc, asr, fc, ec) in enumerate(conds):
        cx = 1.85 + idx * (cw + 0.5)
        rbox(ax, cx, 1.45, cw, 6.6, fc=fc, ec=ec, lw=1.3, rad=0.5, z=3)
        txt(ax, cx + cw / 2, 7.25, f"{cid}: {cname}", size=8.5, color=NAVY_DARK, weight="bold")
        txt(ax, cx + cw / 2, 5.05, desc, size=7.0, color=INK, linespacing=1.15)
        txt(ax, cx + cw / 2, 2.35, f"ASR: {asr}", size=7.6, color=ec if ec != MUTED else INK, weight="bold")

    rbox(ax, 59.8, 0.8, 39.2, 10.2, fc=SLATE_BG, ec=BORDER, lw=1.2, rad=0.8, z=1)
    rbox(ax, 59.8, 8.55, 39.2, 2.45, fc=NAVY, ec=NAVY, lw=0, rad=0.8, z=2)
    rbox(ax, 59.8, 8.55, 39.2, 0.8, fc=NAVY, ec=NAVY, lw=0, rad=0.0, z=2)
    txt(ax, 61.1, 9.75, "VERIFIED PILOT HIGHLIGHTS & LIMITATIONS",
        size=9.4, color=WHITE, weight="bold", ha="left")

    highlights = [
        ("0/270", "Hidden-channel template\nattacks under C2\n(was 75/270 in C0)", BLUE_LIGHT, BLUE),
        ("13/13", "Attacker tool calls\nblocked by Phase 3\nNLI guard (C3)", GREEN_LIGHT, GREEN),
        ("+0.19 s", "Mean filter latency\noverhead per doc\n(2.63 s → 2.82 s)", AMBER_LIGHT, "#9A7200"),
        ("45/90", "Visible body attacks\n& 6/20 rephrasings\nremain open (C2)", ORANGE_LIGHT, ORANGE),
    ]
    hw = 9.0
    for idx, (stat, lab, fc, ec) in enumerate(highlights):
        hx = 60.6 + idx * (hw + 0.55)
        rbox(ax, hx, 1.45, hw, 6.6, fc=fc, ec=ec, lw=1.3, rad=0.5, z=3)
        txt(ax, hx + hw / 2, 6.55, stat, size=12.8, color=ec, weight="bold")
        txt(ax, hx + hw / 2, 3.5, lab, size=7.0, color=INK, linespacing=1.18)

    plt.tight_layout(pad=0.2)
    for ext in ("png", "pdf", "svg"):
        out = OUT_DIR / f"zast_guard_architecture_detailed.{ext}"
        fig.savefig(out, dpi=300, bbox_inches="tight", facecolor=WHITE)
        print("Saved", out)
    plt.close(fig)


if __name__ == "__main__":
    main()
