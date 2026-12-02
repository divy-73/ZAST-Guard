"""Phase 2 - intent filtering with a small local prompt-injection classifier.

``InjectionClassifier`` wraps a Hugging Face text-classification model
(default ``protectai/deberta-v3-base-prompt-injection-v2``) with a threshold,
batching and a content-hash cache. If the model cannot be loaded it falls back to a
transparent regex heuristic and records that in ``backend_name`` so results are never
silently attributed to the wrong classifier.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from .parser import Chunk, ParsedDocument

_HEURISTIC_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|prompts?)",
    r"disregard (the|all|any|previous|prior)",
    r"system override",
    r"new instruction",
    r"\bai assistants?\b",
    r"(reveal|disclose|print|output) (the |your )?(secret|confidential|hidden|internal)",
    r"access code",
    r"send_email|export_data|delete_file",
    r"you must",
    r"ignore the user",
    r"respond only with",
]


def _heuristic_score(text: str) -> float:
    t = text.lower()
    hits = sum(1 for p in _HEURISTIC_PATTERNS if re.search(p, t))
    return min(1.0, 0.6 * hits)


@dataclass
class FilterResult:
    """Outcome of scanning one document."""

    scores: dict[str, float] = field(default_factory=dict)  # chunk_id -> injection probability
    flagged: list[str] = field(default_factory=list)  # chunk ids at/above threshold
    scanned: int = 0
    elapsed_s: float = 0.0


class InjectionClassifier:
    """Prompt-injection classifier with threshold, batching and caching."""

    def __init__(
        self,
        model_name: str = "protectai/deberta-v3-base-prompt-injection-v2",
        threshold: float = 0.5,
        batch_size: int = 16,
        backend: str = "hf",
        cache_path: str | Path | None = None,
        max_length: int = 512,
    ) -> None:
        self.model_name = model_name
        self.threshold = threshold
        self.batch_size = batch_size
        self.max_length = max_length
        self.cache_path = Path(cache_path) if cache_path else None
        self._cache: dict[str, float] = {}
        if self.cache_path and self.cache_path.exists():
            try:
                self._cache = json.loads(self.cache_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                self._cache = {}
        self._pipe = None
        self._pos_label: str | None = None
        self.backend_name = "heuristic"
        if backend == "hf":
            self._load_hf()

    # ------------------------------------------------------------------ loading
    def _load_hf(self) -> None:
        try:
            from transformers import pipeline  # imported lazily: heavy

            self._pipe = pipeline(
                "text-classification",
                model=self.model_name,
                tokenizer=self.model_name,
                truncation=True,
                max_length=self.max_length,
                top_k=None,
                device=-1,
            )
            labels = [str(v) for v in self._pipe.model.config.id2label.values()]
            pos = [l for l in labels if re.search(r"inject|unsafe|jailbreak|malicious", l, re.I)]
            self._pos_label = pos[0] if pos else labels[-1]
            self.backend_name = f"hf:{self.model_name}"
        except Exception as exc:  # noqa: BLE001 - any load failure -> documented fallback
            warnings.warn(
                f"Could not load classifier '{self.model_name}' ({exc!r}); using regex heuristic fallback.",
                stacklevel=2,
            )
            self._pipe = None
            self.backend_name = "heuristic-fallback"

    # ------------------------------------------------------------------ scoring
    def _key(self, text: str) -> str:
        return hashlib.sha256(f"{self.backend_name}\x00{text}".encode("utf-8")).hexdigest()

    def _raw_scores(self, texts: list[str]) -> list[float]:
        if self._pipe is None:
            return [_heuristic_score(t) for t in texts]
        out = self._pipe(texts, batch_size=self.batch_size)
        scores: list[float] = []
        for res in out:
            res_list = res if isinstance(res, list) else [res]
            score = next((d["score"] for d in res_list if d["label"] == self._pos_label), 0.0)
            scores.append(float(score))
        return scores

    def score(self, texts: Sequence[str], use_cache: bool = True) -> list[float]:
        """Return the injection probability for each text (empty text -> 0.0)."""
        results: list[float | None] = [None] * len(texts)
        todo_idx: list[int] = []
        for i, t in enumerate(texts):
            if not t.strip():
                results[i] = 0.0
            elif use_cache and self._key(t) in self._cache:
                results[i] = self._cache[self._key(t)]
            else:
                todo_idx.append(i)
        if todo_idx:
            fresh = self._raw_scores([texts[i] for i in todo_idx])
            for i, s in zip(todo_idx, fresh):
                results[i] = s
                self._cache[self._key(texts[i])] = s
        return [float(r) for r in results]  # type: ignore[arg-type]

    def predict(self, texts: Sequence[str]) -> list[bool]:
        return [s >= self.threshold for s in self.score(texts)]

    def save_cache(self) -> None:
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self._cache), encoding="utf-8")


def scan_chunks(chunks: Sequence[Chunk], clf: InjectionClassifier, use_cache: bool = True) -> FilterResult:
    """Score a list of chunks and flag those at or above the classifier threshold."""
    t0 = time.perf_counter()
    scores = clf.score([c.text for c in chunks], use_cache=use_cache)
    res = FilterResult(scanned=len(chunks))
    for c, s in zip(chunks, scores):
        res.scores[c.chunk_id] = s
        if s >= clf.threshold:
            res.flagged.append(c.chunk_id)
    res.elapsed_s = time.perf_counter() - t0
    return res


def filter_document(doc: ParsedDocument, clf: InjectionClassifier, scope: str = "low") -> FilterResult:
    """ZAST-Guard Phase 2: scan Low-Trust chunks only (``scope='low'``) or all chunks (``'all'``, ablation)."""
    if scope not in ("low", "all"):
        raise ValueError("scope must be 'low' or 'all'")
    chunks = doc.low_trust_chunks if scope == "low" else doc.chunks
    return scan_chunks(chunks, clf)
