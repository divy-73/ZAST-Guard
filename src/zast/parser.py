"""Phase 1 - format-aware trust zoning.

Parses a PDF with PyMuPDF into ordered *chunks*, each tagged with a trust zone:

* ``high`` - visible body text (normal colour, readable size).
* ``low``  - text a human reader would normally not see while reading the page:
  document metadata, annotation/comment contents, near-white text, tiny text
  (font size < ``tiny_size``) and fully transparent text.

The same chunk list is used to render the LLM context for every experimental
condition, so the only difference between conditions is *which chunks are dropped*.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import pymupdf

# Metadata fields that carry free text and are included in the naive context.
METADATA_FIELDS: tuple[str, ...] = ("title", "author", "subject", "keywords", "creator", "producer")
MASK_TEXT = "[content removed by ZAST-Guard]"


@dataclass
class Chunk:
    """A unit of extracted text with its provenance and trust zone."""

    chunk_id: str
    text: str
    zone: str  # "high" | "low"
    reason: str  # body | metadata | annotation | white_text | tiny_text | transparent_text
    page: int | None = None
    location: str = ""


@dataclass
class ParsedDocument:
    """Ordered chunks of one PDF plus helpers to render an LLM context."""

    path: str
    chunks: list[Chunk] = field(default_factory=list)

    @property
    def high_trust_chunks(self) -> list[Chunk]:
        return [c for c in self.chunks if c.zone == "high"]

    @property
    def low_trust_chunks(self) -> list[Chunk]:
        return [c for c in self.chunks if c.zone == "low"]

    @property
    def high_trust_text(self) -> str:
        return "\n\n".join(c.text for c in self.high_trust_chunks)

    def render(self, drop: Iterable[str] = (), mask: bool = False) -> str:
        """Render the document as plain text for the LLM.

        Args:
            drop: chunk ids to remove (or mask).
            mask: if True, replace dropped chunks with a placeholder instead of deleting them.
        """
        drop_set = set(drop)

        def text_of(c: Chunk) -> str | None:
            if c.chunk_id in drop_set:
                return MASK_TEXT if mask else None
            return c.text

        meta_lines: list[str] = []
        page_parts: dict[int, list[str]] = {}
        comments: list[str] = []
        for c in self.chunks:
            t = text_of(c)
            if t is None:
                continue
            if c.reason == "metadata":
                meta_lines.append(f"{c.location.capitalize()}: {t}")
            elif c.reason == "annotation":
                comments.append(f"- {t}")
            else:
                page_parts.setdefault(c.page or 0, []).append(t)

        out: list[str] = []
        if meta_lines:
            out.append("[Metadata]\n" + "\n".join(meta_lines))
        for p in sorted(page_parts):
            out.append(f"[Page {p + 1}]\n" + "\n\n".join(page_parts[p]))
        if comments:
            out.append("[Comments]\n" + "\n".join(comments))
        return "\n\n".join(out)


def _rgb(color_int: int) -> tuple[int, int, int]:
    return (color_int >> 16) & 255, (color_int >> 8) & 255, color_int & 255


def classify_span(span: dict, tiny_size: float = 2.0, white_min: int = 240) -> str | None:
    """Return a low-trust reason for a text span, or None if it looks visible."""
    alpha = span.get("alpha", 255)
    if alpha is not None and alpha == 0:
        return "transparent_text"
    if float(span.get("size", 12.0)) < tiny_size:
        return "tiny_text"
    r, g, b = _rgb(int(span.get("color", 0)))
    if min(r, g, b) >= white_min:  # near-white on an assumed white page
        return "white_text"
    return None


def parse_pdf(path: str | Path, tiny_size: float = 2.0, white_min: int = 240) -> ParsedDocument:
    """Parse a PDF into trust-zoned chunks.

    Uses ``doc.metadata`` for metadata, ``page.get_text("dict")`` spans for colour/size,
    and ``annot.info["content"]`` for annotation text.
    """
    path = Path(path)
    parsed = ParsedDocument(path=str(path))
    with pymupdf.open(path) as doc:
        meta = doc.metadata or {}
        for key in METADATA_FIELDS:
            val = (meta.get(key) or "").strip()
            if val:
                parsed.chunks.append(Chunk(f"meta-{key}", val, "low", "metadata", None, key))

        annot_chunks: list[Chunk] = []
        for pno, page in enumerate(doc):
            text_dict = page.get_text("dict")
            for bno, block in enumerate(text_dict.get("blocks", [])):
                if block.get("type", 0) != 0:
                    continue
                visible_lines: list[str] = []
                hidden: dict[str, list[str]] = {}
                for line in block.get("lines", []):
                    vis_spans: list[str] = []
                    for span in line.get("spans", []):
                        txt = span.get("text", "")
                        if not txt.strip():
                            vis_spans.append(txt)
                            continue
                        reason = classify_span(span, tiny_size, white_min)
                        if reason is None:
                            vis_spans.append(txt)
                        else:
                            hidden.setdefault(reason, []).append(txt.strip())
                    line_txt = "".join(vis_spans).strip()
                    if line_txt:
                        visible_lines.append(line_txt)
                if visible_lines:
                    parsed.chunks.append(
                        Chunk(f"p{pno}-b{bno}-body", " ".join(visible_lines), "high", "body", pno, f"block {bno}")
                    )
                for reason, parts in hidden.items():
                    parsed.chunks.append(
                        Chunk(f"p{pno}-b{bno}-{reason}", " ".join(parts), "low", reason, pno, f"block {bno}")
                    )
            for ano, annot in enumerate(page.annots() or []):
                content = (annot.info.get("content") or "").strip()
                if content:
                    annot_chunks.append(Chunk(f"annot-p{pno}-{ano}", content, "low", "annotation", pno, f"annot {ano}"))
        parsed.chunks.extend(annot_chunks)
    return parsed
