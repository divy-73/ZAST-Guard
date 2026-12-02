"""Build the text encoded in the poster's QR code: team details + the paper's references (compact form).

The full reference list (4,423 bytes) exceeds the capacity of the largest QR code (2,953 bytes), so each
entry is compacted: "Lewis, P., et al." -> "Lewis et al.", and long venue names -> their standard short form.
Titles and years are kept exactly as in the paper. Writes poster_assets/qr_content.txt.
"""

import re
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]

TEAM = [("Divy Solanki", "24004500210268", "solankidivy73@gmail.com"),
        ("Vraj Gandhi", "24004500210066", "vrajgandhi06@gmail.com"),
        ("Veer Shah", "24004500210255", "veershah2706@gmail.com")]

VENUES = [  # (pattern in the paper's entry, short form)
    (r"Advances in Neural Information Processing Systems \(NeurIPS\)\.?", "NeurIPS."),
    (r"Advances in Neural Information Processing Systems\.?", "NeurIPS."),
    (r"ACM Workshop on Artificial Intelligence and Security\.?", "ACM AISec."),
    (r"\d+(st|nd|rd|th) USENIX Security Symposium\.?", "USENIX Security."),
    (r"\d+(st|nd|rd|th) ACM SIGKDD Conference on Knowledge Discovery and Data Mining\.?", "ACM KDD."),
    (r"ACM SIGSAC Conference on Computer and Communications Security\.?", "ACM CCS."),
    (r"NAACL \d{4}: Human Language Technologies\.?", "NAACL."),
    (r"\d+(st|nd|rd|th) Annual Meeting of the Association for Computational Linguistics\.?", "ACL."),
    (r"Findings of (ACL|EMNLP) \d{4}\.?", r"Findings of \1."),
    (r"EMNLP \d{4}\.?", "EMNLP."),
    (r"IEEE Conference on Secure and Trustworthy Machine Learning\.?", "IEEE SaTML."),
    (r"Transactions of the Association for Computational Linguistics, 12, 157.173\.?", "TACL 12, 157-173."),
]


def compact(ref: str, with_title: bool = True) -> str:
    m = re.match(r"^(\d+)\. (.*)$", ref)
    n, body = m.group(1), m.group(2)
    if body.startswith("OWASP"):
        return f"[{n}] OWASP Top 10 for LLM Applications, Version 2025 (Nov. 2024)."
    if body.startswith(("Ollama", "PyMuPDF", "ProtectAI", "Cross-Encoder")):
        return f"[{n}] " + re.sub(r"\s*\[add URL and access date\]", "", body).strip()
    if body.startswith("[Project repository"):
        return f"[{n}] Project repository (link to be added)."
    am = re.match(r"^([A-Z][\w\-']+), [A-Z]\.(?: [A-Z]\.)?, et al\. \((\d{4})\)\. (.*)$", body)
    if not am:
        return f"[{n}] {body}"
    author, year, rest = am.groups()
    for pat, rep in VENUES:
        rest = re.sub(pat, rep, rest)
    if not with_title:
        title, venue = rest.rsplit(". ", 1) if ". " in rest else ("", rest)
        short = title.split(":")[0] if ":" in title and len(title.split(":")[0]) <= 32 else ""
        return f"[{n}] {author} et al. ({year}). " + (f"{short}. " if short else "") + venue
    return f"[{n}] {author} et al. ({year}). {rest}"


def build_text(with_title: bool = True) -> str:
    paras = [p.text.strip() for p in Document(ROOT / "paper_v4_clean.docx").paragraphs]
    i = paras.index("12. References")
    refs = [p for p in paras[i + 1:] if re.match(r"^\d+\. ", p)]
    lines = ["ZAST-Guard: Zone-Aware Lightweight Defense Against Indirect Prompt Injection",
             "(Proposed Model and Pilot Study)", "", "TEAM"]
    for nm, en, em in TEAM:
        lines.append(f"{nm} | Enrollment No: {en} | {em}")
    lines += ["Dept. of Computer Applications, LJ University, Ahmedabad, India", "", "REFERENCES"]
    lines += [compact(r, with_title) for r in refs]
    text = "\n".join(lines)
    return text.replace("–", "-").replace("’", "'")


def make_qr_png(out: Path) -> tuple[str, int]:
    """Short-form references (no titles) so the whole text fits one scannable QR code."""
    import qrcode

    text = build_text(with_title=False)
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=12, border=0)
    q.add_data(text.encode("utf-8"))
    q.make(fit=True)
    q.make_image(fill_color="#1F4458", back_color="white").save(out, dpi=(300, 300))
    (out.parent / "qr_content.txt").write_text(text, encoding="utf-8")
    return text, q.version


def make_qr_set(out_dir: Path, parts: int = 4) -> list[dict]:
    """Split the content into one team QR + `parts` reference QRs so every code stays small (easy to scan).

    Error correction M (about 15%) and a 4-module quiet zone, as the QR standard recommends for print.
    """
    import qrcode

    lines = build_text(with_title=False).split("\n")
    i = lines.index("REFERENCES")
    refs = [l for l in lines[i + 1:] if l.strip()]
    team = "\n".join(lines[:i]).strip() + f"\n\nReferences [1]-[{len(refs)}]: scan the other {parts} QR codes."
    n = -(-len(refs) // parts)
    items = [{"label": "Team details", "file": "qr_v3_team.png", "text": team}]
    for k in range(parts):
        chunk = refs[k * n:(k + 1) * n]
        a, b = k * n + 1, k * n + len(chunk)
        items.append({"label": f"References [{a}] to [{b}]", "file": f"qr_v3_refs_{k + 1}.png",
                      "text": f"ZAST-Guard poster - References [{a}]-[{b}] (part {k + 1} of {parts})\n" + "\n".join(chunk)})
    for it in items:
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=4)
        q.add_data(it["text"].encode("utf-8"))
        q.make(fit=True)
        q.make_image(fill_color="#000000", back_color="white").save(out_dir / it["file"], dpi=(300, 300))
        it["version"], it["bytes"], it["modules"] = q.version, len(it["text"].encode()), 17 + 4 * q.version
    (out_dir / "qr_v3_content.txt").write_text("\n\n==========\n\n".join(it["text"] for it in items),
                                                encoding="utf-8")
    return items


def single_text() -> str:
    """One-QR version: team details as given + references in capitals (QR alphanumeric mode is ~1.6x denser
    than byte mode, which keeps the single code small enough to scan)."""
    lines = build_text(with_title=False).split("\n")
    i = lines.index("REFERENCES")
    refs = [l for l in lines[i + 1:] if l.strip()]

    def up(l: str) -> str:
        l = re.sub(r"^\[(\d+)\] ", r"\1. ", l)
        return l.replace("(", "").replace(")", "").replace(",", "").replace("'", "").upper()
    return "\n".join(lines[:i] + ["REFERENCES"] + [up(r) for r in refs])


def make_single_qr(out: Path) -> dict:
    import qrcode

    text = single_text()
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=16, border=4)
    q.add_data(text, optimize=20)  # segments of capitals/digits use the dense alphanumeric mode
    q.make(fit=True)
    q.make_image(fill_color="#000000", back_color="white").save(out, dpi=(300, 300))
    (out.parent / "qr_v4_content.txt").write_text(text, encoding="utf-8")
    return {"text": text, "version": q.version, "modules": 17 + 4 * q.version + 8, "bytes": len(text.encode())}


if __name__ == "__main__":
    import qrcode

    s = make_single_qr(ROOT / "poster_assets" / "qr_v4_single.png")
    print(f"qr_v4_single.png: {s['bytes']} characters -> version {s['version']} ({s['modules']} modules incl. margin)")
    for it in make_qr_set(ROOT / "poster_assets"):
        print(f"{it['file']:22} {it['label']:26} {it['bytes']:4} bytes -> version {it['version']} "
              f"({it['modules']} x {it['modules']} modules, EC M)")
    for wt in (True, False):
        t = build_text(wt)
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L)
        q.add_data(t.encode("utf-8"))
        try:
            q.make(fit=True)
            v = q.version
        except Exception:
            v = "does not fit"
        print(f"with titles={wt}: {len(t.encode())} bytes -> QR version {v} (L)")
    text, v = make_qr_png(ROOT / "poster_assets" / "qr_details_references.png")
    print(f"saved poster_assets/qr_details_references.png (version {v}, {len(text.encode())} bytes) and qr_content.txt")
