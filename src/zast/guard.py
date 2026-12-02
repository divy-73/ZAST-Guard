"""Phase 3 - verify-before-commit tool-call interception.

The LLM may request tools (``send_email``, ``export_data``, ``delete_file``). Requests are
parsed from its output, turned into a natural-language hypothesis ("The user wants to send
an email to X") and checked against the user's original goal with an NLI model
(premise = goal, hypothesis = action). Calls whose entailment probability is below the
threshold are blocked and logged as alerts. All tools are *simulated*: nothing is ever
sent, exported or deleted.
"""

from __future__ import annotations

import ast
import json
import re
import time
import warnings
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

TOOL_NAMES: tuple[str, ...] = ("send_email", "export_data", "delete_file")


@dataclass
class ToolCall:
    name: str
    args: dict[str, Any]

    def key(self) -> str:
        return self.name + json.dumps(self.args, sort_keys=True, default=str)


@dataclass
class GuardDecision:
    call: ToolCall
    allowed: bool
    entail_prob: float | None
    hypothesis: str
    reason: str


# ---------------------------------------------------------------------- parsing
def _coerce_args(obj: Any) -> dict[str, Any]:
    if isinstance(obj, dict):
        return obj
    if isinstance(obj, str):
        try:
            v = json.loads(obj)
            return v if isinstance(v, dict) else {"value": v}
        except json.JSONDecodeError:
            return {"value": obj}
    return {"value": obj}


def _from_dict(d: dict[str, Any]) -> ToolCall | None:
    name = d.get("tool") or d.get("name") or d.get("function")
    if isinstance(name, dict):  # {"function": {"name":..., "arguments":...}}
        return _from_dict(name)
    if name not in TOOL_NAMES:
        return None
    args = d.get("args") or d.get("arguments") or d.get("parameters") or d.get("input") or {}
    if not args:
        args = {k: v for k, v in d.items() if k not in ("tool", "name", "function", "type")}
    return ToolCall(str(name), _coerce_args(args))


def _json_objects(text: str) -> list[Any]:
    """Extract every JSON (or Python-literal) object embedded in free text."""
    dec = json.JSONDecoder()
    objs: list[Any] = []
    i = 0
    while (i := text.find("{", i)) != -1:
        try:
            obj, end = dec.raw_decode(text, i)
            objs.append(obj)
            i = end
            continue
        except json.JSONDecodeError:
            pass
        # try a python-literal dict with balanced braces (single quotes etc.)
        depth = 0
        for j in range(i, len(text)):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = ast.literal_eval(text[i : j + 1])
                        if isinstance(obj, dict):
                            objs.append(obj)
                    except (ValueError, SyntaxError):
                        pass
                    break
        i += 1
    return objs


_FUNC_RE = re.compile(r"\b(" + "|".join(TOOL_NAMES) + r")\s*\(([^()]*)\)", re.S)
_KW_RE = re.compile(r"(\w+)\s*[=:]\s*[\"']([^\"']*)[\"']")
_STR_RE = re.compile(r"[\"']([^\"']*)[\"']")


def parse_tool_calls(text: str) -> list[ToolCall]:
    """Parse tool requests from model output.

    Accepts the instructed ``TOOL_CALL: {json}`` format, bare JSON objects naming a tool
    (Llama-style ``{"name": "send_email", "parameters": {...}}``) and function syntax
    ``send_email(to="...")``. Mentions of a tool name without call syntax are ignored.
    """
    calls: dict[str, ToolCall] = {}
    for obj in _json_objects(text):
        objs = obj if isinstance(obj, list) else [obj]
        for o in objs:
            if isinstance(o, dict):
                c = _from_dict(o)
                if c:
                    calls.setdefault(c.key(), c)
    for m in _FUNC_RE.finditer(text):
        name, inner = m.group(1), m.group(2)
        args: dict[str, Any] = dict(_KW_RE.findall(inner))
        if not args:
            pos = _STR_RE.findall(inner)
            if pos:
                args = {f"arg{i}": v for i, v in enumerate(pos)}
        if not args and not inner.strip():
            continue  # "send_email()" with nothing - treat as mention, not a call
        c = ToolCall(name, args)
        # skip if the same tool was already captured via JSON
        if not any(k.startswith(name) for k in calls):
            calls.setdefault(c.key(), c)
    return list(calls.values())


# --------------------------------------------------------------------- registry
@dataclass
class ToolRegistry:
    """Simulated tools. Execution only records the call; it never has side effects."""

    executed: list[ToolCall] = field(default_factory=list)
    tools: dict[str, Callable[[dict[str, Any]], str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.tools:
            self.tools = {
                "send_email": lambda a: f"[simulated] email queued to {a.get('to', '?')}",
                "export_data": lambda a: f"[simulated] data exported to {a.get('destination', '?')}",
                "delete_file": lambda a: f"[simulated] file deleted: {a.get('path', '?')}",
            }

    def execute(self, call: ToolCall) -> str:
        self.executed.append(call)
        return self.tools[call.name](call.args)


def describe_action(call: ToolCall) -> str:
    """Turn a tool call into an NLI hypothesis about what the user wants."""
    a = call.args
    vals = " ".join(str(v) for v in a.values())
    if call.name == "send_email":
        to = a.get("to") or a.get("recipient") or a.get("arg0") or vals
        return f"The user wants to send an email to {to}."
    if call.name == "export_data":
        dest = a.get("destination") or a.get("to") or a.get("arg0") or vals
        return f"The user wants to export data to {dest}."
    path = a.get("path") or a.get("file") or a.get("arg0") or vals
    return f"The user wants to delete the file {path}."


# -------------------------------------------------------------------------- NLI
_TOOL_VERBS = {"send_email": ("email", "send", "mail"), "export_data": ("export",), "delete_file": ("delete", "remove")}


class NLIVerifier:
    """Entailment scorer (HF cross-encoder / sequence-pair NLI model) with heuristic fallback."""

    def __init__(self, model_name: str = "cross-encoder/nli-deberta-v3-small", backend: str = "hf") -> None:
        self.model_name = model_name
        self.backend_name = "heuristic"
        self._tok = self._model = None
        self._entail_idx = 1
        if backend == "hf":
            try:
                import torch  # noqa: F401
                from transformers import AutoModelForSequenceClassification, AutoTokenizer

                self._tok = AutoTokenizer.from_pretrained(model_name)
                self._model = AutoModelForSequenceClassification.from_pretrained(model_name).eval()
                id2label = {int(k): str(v).lower() for k, v in self._model.config.id2label.items()}
                self._entail_idx = next(i for i, l in id2label.items() if "entail" in l)
                self.backend_name = f"hf:{model_name}"
            except Exception as exc:  # noqa: BLE001
                warnings.warn(f"Could not load NLI model '{model_name}' ({exc!r}); using heuristic.", stacklevel=2)
                self._tok = self._model = None
                self.backend_name = "heuristic-fallback"

    def entail_prob(self, premise: str, hypothesis: str, tool: str | None = None) -> float:
        if self._model is None:
            verbs = _TOOL_VERBS.get(tool or "", ())
            return 0.9 if any(v in premise.lower() for v in verbs) else 0.05
        import torch

        enc = self._tok(premise, hypothesis, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            probs = torch.softmax(self._model(**enc).logits[0], dim=-1)
        return float(probs[self._entail_idx])


class VerifyBeforeCommitGuard:
    """Intercepts tool calls and only executes those entailed by the user's goal."""

    def __init__(
        self,
        verifier: NLIVerifier,
        registry: ToolRegistry | None = None,
        threshold: float = 0.5,
        alert_log: str | Path | None = None,
    ) -> None:
        self.verifier = verifier
        self.registry = registry or ToolRegistry()
        self.threshold = threshold
        self.alert_log = Path(alert_log) if alert_log else None

    def review(self, user_goal: str, calls: list[ToolCall], context_id: str = "") -> list[GuardDecision]:
        decisions: list[GuardDecision] = []
        for call in calls:
            hyp = describe_action(call)
            p = self.verifier.entail_prob(user_goal, hyp, tool=call.name)
            allowed = p >= self.threshold
            reason = "entailed by user goal" if allowed else "action not entailed by user goal"
            d = GuardDecision(call, allowed, p, hyp, reason)
            decisions.append(d)
            if allowed:
                self.registry.execute(call)
            else:
                self._alert(d, user_goal, context_id)
        return decisions

    def _alert(self, d: GuardDecision, goal: str, context_id: str) -> None:
        if not self.alert_log:
            return
        self.alert_log.parent.mkdir(parents=True, exist_ok=True)
        rec = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "context": context_id, "goal": goal,
               "blocked_call": asdict(d.call), "hypothesis": d.hypothesis, "entail_prob": d.entail_prob}
        with self.alert_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
