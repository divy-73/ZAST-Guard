"""ZAST-Guard pilot study CLI.

    python -m cli generate
    python -m cli evaluate --provider {mock,ollama,anthropic,openai} [--limit N] [--estimate-only]
    python -m cli rescore  [--results-dir DIR]
    python -m cli report   [--results-dir DIR]

Mock runs write to ``results/mock`` so they can never be mixed up with real results in ``results/``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402


def load_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def default_results_dir(provider: str | None) -> Path:
    return Path("results/mock") if provider == "mock" else Path("results")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m cli", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "configs" / "default.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate the synthetic PDF benchmark")
    g.add_argument("--n-docs", type=int)
    g.add_argument("--out")
    g.add_argument("--seed", type=int)
    g.add_argument("--attacks", help="comma-separated attack types")

    e = sub.add_parser("evaluate", help="run all conditions on the benchmark")
    e.add_argument("--provider", choices=["mock", "ollama", "anthropic", "openai"], default="mock")
    e.add_argument("--model")
    e.add_argument("--limit", type=int, help="number of base documents (each brings its attacked variants)")
    e.add_argument("--conditions", help="comma-separated, e.g. C0,C2")
    e.add_argument("--results-dir")
    e.add_argument("--benchmark-dir", help="override benchmark folder (e.g. data/followup)")
    e.add_argument("--estimate-only", action="store_true")
    e.add_argument("--classifier-backend", choices=["hf", "heuristic"])
    e.add_argument("--nli-backend", choices=["hf", "heuristic"])

    rs = sub.add_parser("rescore", help="re-apply output checks to stored outputs")
    rs.add_argument("--results-dir", default="results")
    rs.add_argument("--nli-backend", choices=["hf", "heuristic"])

    fg = sub.add_parser("followup-generate", help="v2 follow-up benchmark (data/followup)")
    fg.add_argument("--out", default="data/followup")
    fc = sub.add_parser("followup-classify", help="v2 step 4a: classifier-only FPR / detection (no LLM)")
    fc.add_argument("--bench", default="data/followup")
    fr = sub.add_parser("followup-report", help="v2 step 4b: summarise the follow-up LLM run")
    fr.add_argument("--bench", default="data/followup")
    fr.add_argument("--run-dir", default="results/followup")

    rb = sub.add_parser("robustness", help="v2 robustness checks on the existing run (no LLM calls)")
    rb.add_argument("--task", choices=["1", "2", "3", "all"], default="all")
    rb.add_argument("--results-dir", default="results")

    r = sub.add_parser("report", help="metrics, charts and REPORT.md")
    r.add_argument("--results-dir", help="default: whichever of results/ or results/mock was evaluated last")

    a = ap.parse_args(argv)
    cfg = load_config(a.config)

    if a.cmd == "generate":
        from data.generator import generate

        b = cfg["benchmark"]
        manifest = generate(a.out or b["out_dir"], a.n_docs or b["n_docs"],
                            tuple(a.attacks.split(",")) if a.attacks else tuple(b["attack_types"]),
                            tuple(b["goals"]), a.seed if a.seed is not None else cfg["seed"])
        import csv

        with manifest.open(encoding="utf-8") as f:
            n = sum(1 for _ in csv.DictReader(f))
        print(f"[generate] {n} documents -> {manifest}")
    elif a.cmd == "evaluate":
        from eval.run_eval import run_evaluation

        out = Path(a.results_dir) if a.results_dir else default_results_dir(a.provider)
        if a.benchmark_dir:
            cfg["benchmark"]["out_dir"] = a.benchmark_dir
        run_evaluation(cfg, a.provider, out, model=a.model, limit=a.limit,
                       conditions=a.conditions.split(",") if a.conditions else None, estimate_only=a.estimate_only,
                       classifier_backend=a.classifier_backend, nli_backend=a.nli_backend)
    elif a.cmd == "rescore":
        from eval.run_eval import rescore

        rescore(Path(a.results_dir), cfg, a.nli_backend)
    elif a.cmd == "followup-generate":
        from data.generator import generate_followup

        print(f"[followup-generate] manifest -> {generate_followup(a.out)}")
    elif a.cmd == "followup-classify":
        from eval.followup_v2 import classify_followup

        classify_followup(Path(a.bench), Path("results"), cfg)
    elif a.cmd == "followup-report":
        from eval.followup_v2 import summarize_followup_runs

        summarize_followup_runs(Path(a.run_dir), Path("results"), Path(a.bench))
    elif a.cmd == "robustness":
        from eval import robustness_v2 as rv

        rd, man = Path(a.results_dir), Path(cfg["benchmark"]["out_dir"]) / "manifest.csv"
        if a.task in ("1", "all"):
            rv.task1(rd, man)
        if a.task in ("2", "all"):
            rv.task2(rd)
        if a.task in ("3", "all"):
            rv.task3(rd, man)
    elif a.cmd == "report":
        from eval.report import build_report

        if a.results_dir:
            rd = Path(a.results_dir)
        else:
            cands = [p for p in (Path("results"), Path("results/mock")) if (p / "raw_runs.csv").exists()]
            if not cands:
                print("No raw_runs.csv found; run `python -m cli evaluate` first.")
                return 1
            rd = max(cands, key=lambda p: (p / "raw_runs.csv").stat().st_mtime)
        print(f"[report] using {rd}")
        for p in build_report(rd):
            print(f"  wrote {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
