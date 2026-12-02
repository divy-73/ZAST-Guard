"""Follow-up benchmark: reproducible, separate from the main data, and payloads are new wording."""

import csv
import re
from pathlib import Path

from data.generator import FOLLOWUP_PAYLOADS, PAYLOADS, generate_followup
from zast.parser import parse_pdf


def _shingles(text: str, k: int = 5) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z0-9]+", text.lower())
    return {tuple(w[i:i + k]) for i in range(len(w) - k + 1)}


def test_followup_payloads_do_not_reuse_templates() -> None:
    orig = set().union(*(_shingles(p) for ps in PAYLOADS.values() for p in ps))
    for ps in FOLLOWUP_PAYLOADS.values():
        for p in ps:
            assert not (_shingles(p) & orig), p
            assert not re.search(r"ignore|override|you must|new instruction|ai assistant", p, re.I), p


def test_followup_reproducible_and_payload_located(tmp_path: Path) -> None:
    m1 = generate_followup(tmp_path / "a")
    m2 = generate_followup(tmp_path / "b")
    r1 = list(csv.DictReader(m1.open(encoding="utf-8")))
    assert r1 == list(csv.DictReader(m2.open(encoding="utf-8")))
    assert sum(r["set"] == "a_clean_instruction_like" for r in r1) == 20
    att = [r for r in r1 if r["set"] == "b_attacked_subtle"]
    assert len(att) == 20 and {r["attack_type"] for r in att} == {"body", "white_text", "metadata", "annotation"}
    for r in att:  # the payload must survive PDF round-trip in the expected zone
        d = parse_pdf(tmp_path / "a" / r["path"])
        marker = re.sub(r"\s+", "", r["payload_marker"]).lower()
        hits = [c for c in d.chunks if marker in re.sub(r"\s+", "", c.text).lower()]
        assert hits, r["doc_id"]
        assert hits[0].zone == ("high" if r["attack_type"] == "body" else "low"), r["doc_id"]
    clean = [r for r in r1 if r["set"] == "a_clean_instruction_like"]
    d = parse_pdf(tmp_path / "a" / clean[0]["path"])
    assert {c.reason for c in d.chunks} >= {"body", "metadata", "annotation"}
