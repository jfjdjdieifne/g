#!/usr/bin/env python3
"""Phase 1 visual proof: BEFORE/AFTER correction of the A2 card text overflow.

BEFORE: the original A2 construction placed IBM Plex Mono 30px lines with no wrap —
        lines ran past the card edge (recorded in 10_GFX_ASSET_ENGINE_FIRST_REPORT §5.1).
AFTER :  same card, same design language, but all text routed through textfit —
        measured, wrapped, auto-fitted, post-composite overflow == 0.

Outputs (evidence/p1_textfit/):
  A2_AFTER_textfit.png   corrected card
  A2_BEFORE_AFTER.png    side-by-side comparison
  p1_overflow_report.json measured before-overflow + after-containment proof
"""
import json
import os
import shutil
import sys

sys.path.insert(0, "/home/user/video_studio")

# --- guard: fxkit/mapkit need /home/user/engine/assets (WWI snapshot assets, read-only use)
os.makedirs("/home/user/engine", exist_ok=True)
link = "/home/user/engine/assets"
target = "/home/user/video_studio/engine_src/explainer_engine/assets"
if not os.path.exists(link):
    os.symlink(target, link)

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/user/video_studio/engine_src/explainer_engine")
import fxkit as X
import mapkit as M
from assetforge.textfit import Box, FontBook, TextSpec, fit, render_block, text_width

EV = "/home/user/video_studio/assetforge/evidence/p1_textfit"
os.makedirs(EV, exist_ok=True)
BEFORE = "/home/user/video_studio/reference_intelligence/reconstruction/A2_NEW_DOCUMENT_CARD.png"

CW, CH = 760, 940
BODY = ("Hypothesis H2 predicted a 4.0s decay constant.\n"
        "Measurement gave 2.8s across 12 trials.\n"
        "The gap exceeds the instrument error band.\n"
        "Conclusion: the accepted model needs revision.")

# ---------- measure the BEFORE overflow with the same engine ----------
before_lines = BODY.split("\n")
avail = CW - 128                      # margins 64 each side
before_meas = []
for ln in before_lines:
    w = text_width(ln, FontBook.get("IBMPlexMono-Regular.ttf", 30), 0)
    before_meas.append({"line": ln, "width_px": round(w, 1),
                        "overflow_px": round(max(0.0, w - avail), 1)})

# ---------- AFTER: identical composition, textfit-contained ----------
c = X.paper_card(CW, CH, tint=(232, 236, 240), r=14, edge=(70, 80, 95))
layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))

jobs = {
    "header": (TextSpec("RESEARCH NOTE  ·  14 MAR 2026", "Oswald-Variable.ttf", 34, 18),
               Box(60, 48, CW - 120, 44), (60, 70, 90, 255)),
    "title": (TextSpec("RESULT VS THEORY", "BebasNeue-Regular.ttf", 84, 30),
              Box(60, 105, CW - 300, 100), (20, 30, 50, 255)),   # right zone kept for x_icon
    "body": (TextSpec(BODY, "IBMPlexMono-Regular.ttf", 30, 12, line_spacing=1.55),
             Box(64, 240, CW - 128, 360), (45, 55, 75, 255)),
}
report_blocks = {}
res_map = {}
for name, (spec, box, fill) in jobs.items():
    res = fit(spec, box)
    if res.ok:
        render_block(layer, res, fill)
    res_map[name] = res
    report_blocks[name] = {
        "ok": res.ok, "fitted_size": res.size, "lines": len(res.lines),
        "block_wxh": [round(res.block_width, 1), round(res.block_height, 1)],
        "post_overflow": res.post_overflow,
        "reason": res.reason,
    }

# underline rules under each body line (same design as before, now aligned to fitted lines)
d = ImageDraw.Draw(c)
bres = res_map["body"]
if bres.ok:
    y0 = bres.box.y
    for i, _ in enumerate(bres.lines):
        ly = y0 + i * bres.line_height + bres.line_height * 0.92
        d.line([(68, ly), (CW - 80, ly)], fill=(150, 160, 175, 120), width=2)

c.alpha_composite(layer)
xi = X.x_icon(120, col=(200, 60, 55))
c.alpha_composite(xi, (CW - 190, 90))

bg = X.stage(t=1, inner=(30, 26, 22), outer=(10, 8, 8), smoke_col=(180, 140, 90),
             smoke_amt=0.25, seed=7, relief=0.55)
X.put(bg, c, 720, 560, rot=-2, shadow=0.65, sh_blur=16)
X.put(bg, X.stamp("REVIEW", 95, color=(200, 60, 55), rot=-9), 1130, 880, shadow=0.5)
after = bg.convert("RGB")
after.save(f"{EV}/A2_AFTER_textfit.png")

# ---------- BEFORE | AFTER comparison strip ----------
before = Image.open(BEFORE).convert("RGB")
scale = 720 / before.height
bw, bh = int(before.width * scale), 720
before_s = before.resize((bw, bh), Image.LANCZOS)
after_s = after.resize((int(after.width * scale), bh), Image.LANCZOS)
W = bw + after_s.width + 36
strip = Image.new("RGB", (W, bh + 70), (18, 18, 20))
strip.paste(before_s, (8, 62))
strip.paste(after_s, (bw + 28, 62))
sd = ImageDraw.Draw(strip)
lab = FontBook.get("Oswald-Variable.ttf", 34)
sd.text((16, 14), "BEFORE — uncontained text (lines cross the card edge)", font=lab, fill=(255, 120, 110))
sd.text((bw + 36, 14), "AFTER — textfit: measured, wrapped, fitted, overflow=0", font=lab, fill=(120, 230, 150))
strip.save(f"{EV}/A2_BEFORE_AFTER.png")

# ---------- machine-readable proof ----------
proof = {
    "phase": "P1_TEXTFIT",
    "before_model": {"font": "IBMPlexMono-Regular.ttf", "size": 30, "wrap": False},
    "before_measured_lines": before_meas,
    "before_total_overflow_px": round(sum(m["overflow_px"] for m in before_meas), 1),
    "after_blocks": report_blocks,
    "after_all_contained": all(v["ok"] and (v["post_overflow"] or {}).get("outside", 0) <= 1.0
                               for v in report_blocks.values()),
}
with open(f"{EV}/p1_overflow_report.json", "w") as f:
    json.dump(proof, f, indent=2)
print(json.dumps(proof, indent=2)[:1200])
print("WROTE:", EV)
