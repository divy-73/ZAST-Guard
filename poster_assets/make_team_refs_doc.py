"""Build the 'Team details and references' document that the poster's QR code opens.

Outputs (new files):
  docs/ZAST-Guard_Team_and_References.docx   Word document (team details line by line, numbered references)
  docs/TEAM_AND_REFERENCES.md                same content; GitHub shows it as a readable page on phones (QR target)
  poster_assets/qr_team_refs_link.png        QR code with the link to the GitHub page
The PDF copy (docs/ZAST-Guard_Team_and_References.pdf) is exported from the .docx with Word.
References [1]-[26] are copied from paper_v4_clean.docx; [27]-[31] get their public web pages instead of the
paper's "[add URL ...]" placeholders.
"""

from __future__ import annotations

import re
from pathlib import Path

import qrcode
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REPO = "https://github.com/divy-73/ZAST-Guard"
PAGE_URL = f"{REPO}/blob/main/docs/TEAM_AND_REFERENCES.md"
TITLE = "ZAST-Guard: A Zone-Aware Lightweight Defense Against Indirect Prompt Injection in LLM Document Assistants"
SUB = "Proposed Model and Pilot Study · Poster, ICMOTARSS 2027"
TEAM = [  # name, roll no. (from ZAST_Guard_IPI_Poster2), enrollment no., e-mail (given by the team)
    ("Divy Solanki", "45", "24004500210268", "solankidivy73@gmail.com"),
    ("Vraj Gandhi", "16", "24004500210066", "vrajgandhi06@gmail.com"),
    ("Veer Shah", "43", "24004500210255", "veershah2706@gmail.com"),
]
CLASS_LINE = "Semester 5, Division A"
DEPT = "Department of Computer Applications, LJ University, Ahmedabad, India"
EXTRA = {  # public pages for the software references (the paper still has placeholders here)
    27: "Ollama / Meta Llama 3.2 (model and runtime used in the pilot). https://ollama.com/library/llama3.2",
    28: "PyMuPDF documentation. https://pymupdf.readthedocs.io/",
    29: "ProtectAI, deberta-v3-base-prompt-injection-v2 (Hugging Face model card). "
        "https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2",
    30: "Cross-Encoder, nli-deberta-v3-small (Hugging Face model card). "
        "https://huggingface.co/cross-encoder/nli-deberta-v3-small",
    31: f"Project repository (code, benchmark and results). {REPO}",
}
NAVY = RGBColor(0x1F, 0x44, 0x58)


def references() -> list[tuple[int, str]]:
    ps = [p.text.strip() for p in Document(ROOT / "paper_v4_clean.docx").paragraphs]
    i = ps.index("12. References")
    out = []
    for p in ps[i + 1:]:
        m = re.match(r"^(\d+)\.\s+(.*)$", p)
        if m:
            n = int(m.group(1))
            out.append((n, EXTRA.get(n, m.group(2))))
    assert [n for n, _ in out] == list(range(1, 32)), "expected references 1-31"
    return out


def build_docx(refs) -> Path:
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)

    def para(text, size=11, bold=False, color=None, align=None, after=4):
        p = d.add_paragraph()
        r = p.add_run(text); r.font.size = Pt(size); r.bold = bold
        if color:
            r.font.color.rgb = color
        if align:
            p.alignment = align
        p.paragraph_format.space_after = Pt(after)
        return p

    para(TITLE, 16, True, NAVY, WD_ALIGN_PARAGRAPH.CENTER, 4)
    para(SUB, 11, False, None, WD_ALIGN_PARAGRAPH.CENTER, 14)
    para("Team details", 14, True, NAVY, after=6)
    for i, (nm, roll, enr, mail) in enumerate(TEAM, 1):
        para(f"{i}. {nm}", 12, True, after=1)
        for line in (f"Roll No.: {roll}", f"Enrollment No.: {enr}", f"E-mail: {mail}"):
            p = para(line, 11, after=1); p.paragraph_format.left_indent = Pt(18)
        d.paragraphs[-1].paragraph_format.space_after = Pt(8)
    para(CLASS_LINE, 11, after=1)
    para(DEPT, 11, after=1)
    para(f"Code and data: {REPO}", 11, after=14)
    para("References", 14, True, NAVY, after=6)
    for n, text in refs:
        p = para(f"[{n}] {text}", 10.5, after=3)
        p.paragraph_format.left_indent = Pt(24); p.paragraph_format.first_line_indent = Pt(-24)
    out = DOCS / "ZAST-Guard_Team_and_References.docx"
    d.save(out)
    return out


def build_md(refs) -> Path:
    lines = [f"# {TITLE}", "", f"*{SUB}*", "", "## Team details", ""]
    for i, (nm, roll, enr, mail) in enumerate(TEAM, 1):
        lines += [f"**{i}. {nm}**  ", f"Roll No.: {roll}  ", f"Enrollment No.: {enr}  ", f"E-mail: {mail}", ""]
    lines += [f"{CLASS_LINE}  ", f"{DEPT}  ", f"Code and data: {REPO}", "", "## References", ""]
    lines += [f"[{n}] {text}  " for n, text in refs]
    lines += ["", "---", "Downloads: [Word (.docx)](ZAST-Guard_Team_and_References.docx) · "
                         "[PDF](ZAST-Guard_Team_and_References.pdf)", ""]
    out = DOCS / "TEAM_AND_REFERENCES.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def build_qr() -> tuple[Path, int]:
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=4)
    q.add_data(PAGE_URL)
    q.make(fit=True)
    out = ROOT / "poster_assets" / "qr_team_refs_link.png"
    q.make_image(fill_color="#000000", back_color="white").save(out, dpi=(300, 300))
    return out, q.version


if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True)
    for f in ("ZAST-Guard_Team_and_References.docx", "TEAM_AND_REFERENCES.md"):
        assert not (DOCS / f).exists(), f"{f} already exists"
    assert not (ROOT / "poster_assets" / "qr_team_refs_link.png").exists()
    refs = references()
    print("wrote", build_docx(refs).relative_to(ROOT))
    print("wrote", build_md(refs).relative_to(ROOT))
    qr, v = build_qr()
    print(f"wrote {qr.relative_to(ROOT)} (QR version {v}, {17 + 4 * v} x {17 + 4 * v} squares) -> {PAGE_URL}")
