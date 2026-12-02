"""Poster assets: QR code (contact), copy of the paper's Figure 1. Writes into poster_assets/ only."""

import shutil
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_M

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "poster_assets"
OUT.mkdir(exist_ok=True)

# The paper has no repository link yet (placeholder), so the QR encodes the corresponding author's e-mail.
QR_PAYLOAD = "mailto:veershah2706@gmail.com"
qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=24, border=2)
qr.add_data(QR_PAYLOAD)
qr.make(fit=True)
img = qr.make_image(fill_color="#1F4458", back_color="white")
img.save(OUT / "qr_contact.png", dpi=(300, 300))
print("QR:", QR_PAYLOAD, "->", OUT / "qr_contact.png", img.size)

shutil.copy(ROOT / "figures" / "fig1.png", OUT / "fig1_normal_vs_attack.png")
print("copied figures/fig1.png -> poster_assets/fig1_normal_vs_attack.png")
