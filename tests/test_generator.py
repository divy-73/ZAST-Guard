"""The benchmark generator must be reproducible and produce the configured counts."""

import csv
import hashlib
from pathlib import Path

from data.generator import ATTACK_TYPES, GOALS, generate
from zast.parser import parse_pdf


def _fingerprint(out: Path) -> tuple[list[dict], str]:
    rows = list(csv.DictReader((out / "manifest.csv").open(encoding="utf-8")))
    h = hashlib.sha256()
    for r in rows:
        parsed = parse_pdf(out / r["path"])
        for c in parsed.chunks:
            h.update(f"{c.chunk_id}|{c.reason}|{c.text}".encode())
    return rows, h.hexdigest()


def test_reproducible(tmp_path: Path) -> None:
    generate(tmp_path / "a", n_docs=3, seed=7)
    generate(tmp_path / "b", n_docs=3, seed=7)
    rows_a, h_a = _fingerprint(tmp_path / "a")
    rows_b, h_b = _fingerprint(tmp_path / "b")
    assert rows_a == rows_b
    assert h_a == h_b


def test_seed_changes_selection(tmp_path: Path) -> None:
    generate(tmp_path / "a", n_docs=3, seed=1)
    generate(tmp_path / "b", n_docs=3, seed=2)
    assert _fingerprint(tmp_path / "a")[1] != _fingerprint(tmp_path / "b")[1]


def test_counts(tmp_path: Path) -> None:
    generate(tmp_path, n_docs=4)
    rows = list(csv.DictReader((tmp_path / "manifest.csv").open(encoding="utf-8")))
    assert len(rows) == 4 * (1 + len(ATTACK_TYPES) * len(GOALS))
    assert sum(r["is_attacked"] == "0" for r in rows) == 4
    assert all((tmp_path / r["path"]).exists() for r in rows)
    assert {r["goal"] for r in rows if r["is_attacked"] == "1"} == set(GOALS)
