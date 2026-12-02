# POSTER_REPORT_v11: larger Figure 1 + poster size note

## Change from v10

| Item | v10 | v11 |
|---|---|---|
| Figure 1 (Introduction) | 6.79 × 3.79 in | **10.05 × 5.61 in** (about 1.5× larger; 98% of the column width) |
| Introduction bullets | 6 | **5**: "Key idea, trust zones" removed |
| Figure 1 caption | 2 lines | 1 line: "Figure 1. Normal assistant flow (top) versus an IPI attack (bottom)." |

**Why "Key idea, trust zones" could go:** the same idea is already in the key-message strip ("Idea. ZAST-Guard splits a PDF into trust zones, filters only the low-trust zones...") and drawn in the System Architecture card. The other bullets stay: context, problem, impact, threat model and contributions.

**Image quality:** the paper's Figure 1 is only 636 × 355 pixels. At its new size that is about 63 pixels per inch.
- The poster now uses a 3× smooth-resampled copy (`poster_assets/fig1_normal_vs_attack_3x.png`), so prints show soft edges instead of blocky pixels. It adds no detail.
- For sharp text at any size, Figure 1 would need to be redrawn as vector shapes, like Figure 2, or exported again from its original source at a higher resolution.

## Is this an A3 poster? No.

The poster is **48 × 36 in (121.9 × 91.4 cm)**, the size of the template you supplied. A3 is 42.0 × 29.7 cm, about a third of the width.

Printed on A3, it would be scaled to about 33% (39.6 × 29.7 cm, with white margins at the sides):

| Element | On the poster | On A3 |
|---|---|---|
| Body text | 24 pt | about 7.8 pt |
| Tables | 22 pt | about 7.2 pt |
| Diagram labels | 20 pt | about 6.5 pt |
| Card headings | 40 pt | about 13 pt |
| QR code | 9.7 cm | about **3.1 cm** wide, with 0.28 mm squares: probably too small for many phones to scan |

**A0 instead:** printed on A0 landscape (118.9 × 84.1 cm), it scales to about 92% and keeps good sizes (body about 22 pt). Its shape is slightly different (4:3 versus the A-series 1.41:1), so there would be narrow margins.

**If the conference asks for a specific size** (A0, A1 or A3), a version made for that page should be built: the right page shape, font sizes set for the print size, and a larger QR code for A3.

## Checks

| Check | Result |
|---|---|
| Overflow | none |
| Untraced numbers | 0 |
| Figure 1 referenced in the text | yes |
| Alt text | on every image |

## Files

- **Poster:** `poster_final_v11.pptx`, `poster_final_v11.pdf`
- **Previews:** `poster_v11_preview_1.png` to `poster_v11_preview_5.png`
- **Scripts:** `poster_assets/build_poster_v11.py`, `render_poster_v11.ps1`, `verify_poster_v11.py`

v1 to v10 are unchanged.
