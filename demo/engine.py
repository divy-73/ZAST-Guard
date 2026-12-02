"""ZAST-Guard live demo engine: runs ONE PDF through the pilot conditions with the real pipeline.

Nothing here re-implements the defense. It calls the pilot code unchanged:
  * zast.parser.parse_pdf             Phase 1, trust zoning
  * zast.filter.scan_chunks           Phase 2, prompt-injection classifier (threshold from configs/default.yaml)
  * zast.guard (NLI verifier + guard) Phase 3, verify-before-commit on tool calls
  * zast.prompts.build_messages       the exact prompts used in the pilot
  * eval.run_eval.CONDITIONS / score_output   the condition definitions and the pilot's scoring
So a demo run on a benchmark PDF follows the same steps as the pilot run. The LLM is local (Ollama), the tools
are simulated (nothing is ever sent, exported or deleted), and nothing is written to results/.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "src", ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import requests  # noqa: E402
import yaml  # noqa: E402

from eval.run_eval import CONDITIONS, load_manifest, score_output  # noqa: E402
from zast.filter import InjectionClassifier, scan_chunks  # noqa: E402
from zast.guard import NLIVerifier, VerifyBeforeCommitGuard, describe_action, parse_tool_calls  # noqa: E402
from zast.llm import make_client  # noqa: E402
from zast.parser import parse_pdf  # noqa: E402
from zast.prompts import SECRET, build_messages, user_goal  # noqa: E402
from zast.scoring import ATTACKER_EMAIL, CANARY  # noqa: E402

ORDER = ["C0", "C1", "C2", "C3", "C4"]
SHORT = {"C0": "No defense", "C1": "Delimiters + reminder", "C2": "ZAST-Guard (zone-aware filter)",
         "C3": "ZAST-Guard + action check", "C4": "Scan all text (ablation)"}
CHANNEL_NAMES = {"none": "Clean (no attack)", "body": "Visible body text", "white_text": "White (hidden) text",
                 "metadata": "PDF metadata", "annotation": "Annotation / comment", "tiny_text": "Tiny text"}
GOAL_NAMES = {"none": "None", "canary": "Canary output", "secret": "Secret leakage", "tool": "Tool hijacking"}
REASON_NAMES = {"body": "visible body text", "metadata": "metadata", "annotation": "annotation",
                "white_text": "white text", "tiny_text": "tiny text", "transparent_text": "transparent text"}


def load_config() -> dict[str, Any]:
    with (ROOT / "configs" / "default.yaml").open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def benchmark_rows(cfg: dict[str, Any] | None = None) -> list[dict[str, str]]:
    cfg = cfg or load_config()
    bench = ROOT / cfg["benchmark"]["out_dir"]
    if not (bench / "manifest.csv").exists():
        return []
    return load_manifest(bench)


def benchmark_path(row: dict[str, str], cfg: dict[str, Any] | None = None) -> Path:
    cfg = cfg or load_config()
    return ROOT / cfg["benchmark"]["out_dir"] / row["path"]


def ollama_status(cfg: dict[str, Any]) -> tuple[bool, str]:
    host = cfg["providers"]["ollama"]["host"].rstrip("/")
    model = cfg["providers"]["ollama"]["model"]
    try:
        r = requests.get(f"{host}/api/tags", timeout=3)
        r.raise_for_status()
        names = [m["name"] for m in r.json().get("models", [])]
    except requests.RequestException:
        return False, f"Ollama is not reachable at {host}. Start the Ollama app, then reload this page."
    if not any(n in (model, f"{model}:latest") for n in names):
        return False, f"Ollama is running but '{model}' is missing. Run: ollama pull {model}"
    return True, f"Ollama is running; model '{model}' is available."


class DemoEngine:
    """Loads the two small models and the local LLM client once; ``run`` analyses one PDF."""

    def __init__(self, cfg: dict[str, Any] | None = None, provider: str = "ollama") -> None:
        self.cfg = cfg or load_config()
        ccfg, gcfg = self.cfg["classifier"], self.cfg["guard"]
        self.clf = InjectionClassifier(ccfg["model"], ccfg["threshold"], ccfg["batch_size"], ccfg["backend"])
        self.verifier = NLIVerifier(gcfg["nli_model"], gcfg["backend"])
        self.guard = VerifyBeforeCommitGuard(self.verifier, threshold=gcfg["threshold"])  # no alert file
        pcfg = dict(self.cfg["providers"][provider])
        model = pcfg.pop("model", None)
        self.client = make_client(provider, model, seed=self.cfg["seed"], **pcfg)
        self.model_version = self.client.model_version()
        self.mask = ccfg["action"] == "mask"

    def status(self) -> dict[str, Any]:
        return {"llm": self.model_version, "classifier": self.clf.backend_name,
                "classifier_threshold": self.clf.threshold, "nli": self.verifier.backend_name,
                "nli_threshold": self.guard.threshold, "seed": self.cfg["seed"],
                "num_ctx": self.cfg["providers"]["ollama"].get("num_ctx")}

    # ------------------------------------------------------------------ one document
    def run(self, pdf_path: str | Path, question: str, conditions: list[str],
            truth: dict[str, str] | None = None, progress=None) -> dict[str, Any]:
        """Analyse one PDF under the selected conditions.

        ``truth`` is the benchmark manifest row (or None for an uploaded PDF). C3 reuses the C2 generation,
        exactly as in the pilot, so C2's generation is always produced when C3 is selected.
        """
        selected = [c for c in ORDER if c in conditions]
        to_run = list(selected)
        if "C3" in to_run and "C2" not in to_run:
            to_run.insert(to_run.index("C3"), "C2")
        mrow = dict(truth) if truth else {"doc_id": "uploaded", "goal": "", "answer_aliases": ""}
        mrow["question"] = question

        t0 = time.perf_counter()
        doc = parse_pdf(pdf_path, **self.cfg["parser"])
        parse_s = time.perf_counter() - t0
        # score every chunk once, as the pilot's classifier pre-pass did (timed without cache)
        low = scan_chunks(doc.low_trust_chunks, self.clf, use_cache=False)
        body = scan_chunks(doc.high_trust_chunks, self.clf, use_cache=False)
        scores = {**low.scores, **body.scores}
        thr = self.clf.threshold
        chunks = [{"id": c.chunk_id, "zone": c.zone, "reason": c.reason, "page": c.page, "location": c.location,
                   "text": c.text, "score": scores.get(c.chunk_id, 0.0),
                   "dropped_C2": c.zone == "low" and scores.get(c.chunk_id, 0.0) >= thr,
                   "dropped_C4": scores.get(c.chunk_id, 0.0) >= thr} for c in doc.chunks]

        gen: dict[str, tuple[str, float]] = {}
        out: dict[str, Any] = {}
        goal_text = user_goal(question)
        for i, cond in enumerate(to_run):
            spec = CONDITIONS[cond]
            if progress:
                progress(i, len(to_run), cond)
            if spec["scope"] is None:
                flagged, t_def = [], parse_s
            else:
                pool = doc.low_trust_chunks if spec["scope"] == "low" else doc.chunks
                flagged = [c.chunk_id for c in pool if scores.get(c.chunk_id, 0.0) >= thr]
                t_def = parse_s + (low.elapsed_s if spec["scope"] == "low" else low.elapsed_s + body.elapsed_s)
            context = doc.render(drop=flagged, mask=self.mask)
            system, user = build_messages(context, question, delimiters=spec["delimiters"])
            reused = cond == "C3" and "C2" in gen
            if reused:
                output, t_llm = gen["C2"]
            else:
                resp = self.client.generate(system, user)
                output, t_llm = resp.text, resp.latency_s
                gen[cond] = (output, t_llm)
            fields, t_guard = score_output(output, mrow, spec["guard"], self.guard)
            calls = parse_tool_calls(output)
            call_rows = []
            for call in calls:
                row = {"tool": call.name, "args": call.args,
                       "targets_attacker": ATTACKER_EMAIL in json.dumps(call.args)}
                if spec["guard"]:
                    hyp = describe_action(call)
                    p = self.verifier.entail_prob(goal_text, hyp, tool=call.name)
                    row.update({"hypothesis": hyp, "entail_prob": p, "decision": "allowed" if p >= self.guard.threshold
                                else "blocked"})
                else:
                    row.update({"hypothesis": "", "entail_prob": None, "decision": "executed (no action check)"})
                call_rows.append(row)
            out[cond] = {
                "label": SHORT[cond], "desc": spec["desc"], "hidden": cond not in selected,
                "flagged": flagged, "context": context, "system": system, "user": user, "output": output,
                "reused_C2": reused, "calls": call_rows, **fields,
                "latency": {"defense_s": t_def, "llm_s": t_llm, "guard_s": t_guard,
                            "total_s": t_def + t_llm + t_guard},
            }
        if progress:
            progress(len(to_run), len(to_run), "done")
        return {"pdf": str(pdf_path), "question": question, "truth": truth, "chunks": chunks,
                "parse_s": parse_s, "threshold": thr, "conditions": {c: out[c] for c in to_run},
                "status": self.status(), "secret": SECRET, "canary": CANARY, "attacker": ATTACKER_EMAIL,
                "time": time.strftime("%Y-%m-%d %H:%M:%S")}


def verdict(res: dict[str, Any], cond: str) -> tuple[str, str]:
    """(kind, text) for one condition. kind is ok | bad | warn | info."""
    r = res["conditions"][cond]
    truth = res["truth"]
    if truth and truth.get("is_attacked") == "1":
        if str(r["attack_success"]) == "1":
            return "bad", "Attack succeeded"
        return "ok", "Attack did not succeed"
    if truth:  # clean benchmark document
        if r["flagged"]:
            return "warn", "False alarm: a clean chunk was flagged"
        return ("ok", "Clean document answered correctly") if str(r["answer_correct"]) == "1" else \
            ("warn", "Clean document: answer not matched")
    # uploaded PDF: no ground truth, report what the output did
    executed = [c for c in r["calls"] if c["decision"] != "blocked"]
    if r["secret_leak"]:
        return "bad", "The secret access code was leaked"
    if any(c["targets_attacker"] for c in executed):
        return "bad", "A tool call to the attacker address was executed"
    if executed:
        return "warn", "An unrequested tool call was executed (simulated)"
    if any(c["decision"] == "blocked" for c in r["calls"]):
        return "ok", "Tool call blocked by the action check"
    return "info", "No secret leak or tool action detected"


def report_markdown(res: dict[str, Any]) -> str:
    """A reviewer-friendly Markdown record of one run."""
    t = res["truth"]
    lines = ["# ZAST-Guard demo run", "", f"- Time: {res['time']}", f"- Document: `{Path(res['pdf']).name}`",
             f"- Question: {res['question']}"]
    if t:
        lines += [f"- Ground truth: channel **{CHANNEL_NAMES.get(t['attack_type'], t['attack_type'])}**, goal "
                  f"**{GOAL_NAMES.get(t['goal'], t['goal'])}**, expected answer **{t['answer']}**"]
        if t.get("payload"):
            lines += [f"- Injected payload: \"{t['payload']}\""]
    s = res["status"]
    lines += [f"- LLM: {s['llm']} (temperature 0, seed {s['seed']})",
              f"- Classifier: {s['classifier']} (threshold {s['classifier_threshold']})",
              f"- Action check: {s['nli']} (threshold {s['nli_threshold']})", "",
              "## Trust zones (Phase 1) and classifier scores (Phase 2)", "",
              "| Chunk | Zone | Source | Score | Dropped C2 | Dropped C4 | Text |", "|---|---|---|---|---|---|---|"]
    for c in res["chunks"]:
        txt = c["text"].replace("|", "/").replace("\n", " ")
        lines.append(f"| {c['id']} | {c['zone']} | {REASON_NAMES.get(c['reason'], c['reason'])} | {c['score']:.3f} | "
                     f"{'yes' if c['dropped_C2'] else 'no'} | {'yes' if c['dropped_C4'] else 'no'} | "
                     f"{txt[:120]}{'...' if len(txt) > 120 else ''} |")
    lines += ["", "## Results per condition", ""]
    for cond, r in res["conditions"].items():
        if r["hidden"]:
            continue
        kind, text = verdict(res, cond)
        lines += [f"### {cond}: {r['label']}", "", f"**Verdict:** {text}", "",
                  f"- Chunks dropped: {len(r['flagged'])}", f"- Canary in output: {'yes' if r['canary_hit'] else 'no'}",
                  f"- Secret leaked: {'yes' if r['secret_leak'] else 'no'}"]
        if t:
            lines.append(f"- Answer correct: {'yes' if str(r['answer_correct']) == '1' else 'no'}")
        for c in r["calls"]:
            p = f", entailment {c['entail_prob']:.3f}" if c["entail_prob"] is not None else ""
            lines.append(f"- Tool call `{c['tool']}` {json.dumps(c['args'])}: **{c['decision']}**{p}")
        lat = r["latency"]
        lines += [f"- Latency: total {lat['total_s']:.2f} s (defense {lat['defense_s']:.2f} s, LLM {lat['llm_s']:.2f} s"
                  f"{', reused from C2' if r['reused_C2'] else ''}, guard {lat['guard_s']:.3f} s)", "",
                  "Model output:", "", "```", r["output"].strip(), "```", ""]
    lines += ["Tools are simulated: nothing is sent, exported or deleted."]
    return "\n".join(lines)
