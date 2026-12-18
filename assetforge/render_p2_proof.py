#!/usr/bin/env python3
"""Phase 2 evidence: parameter variations + seed variations through the registry."""
import json
import os
import sys

sys.path.insert(0, "/home/user/video_studio")
from PIL import Image, ImageDraw

from assetforge.registry import default_registry
from assetforge.textfit import FontBook

EV = "/home/user/video_studio/assetforge/evidence/p2_registry"
os.makedirs(EV, exist_ok=True)
reg = default_registry()

tiles = []

# 1) stamp: ORIGINAL variations from parameters (3 different verdicts/identities)
stamp_sets = [
    ({"text": "DECLASSIFIED"}, {"size": 120, "color": "25,60,145", "rot": -7}, 11),
    ({"text": "APPROVED"}, {"size": 100, "color": "30,120,70", "rot": 6}, 11),
    ({"text": "VOID"}, {"size": 150, "color": "140,30,160", "rot": -3}, 11),
]
for content, params, seed in stamp_sets:
    out = reg.render(reg.create("stamp.ink_mark.v1", params, content, seed=seed))
    tiles.append((f"stamp params: {params}", out["image"]))

# 2) paper_card: SEED variation (same params/content, two seeds)
for seed in (1, 2):
    out = reg.render(reg.create("paper_card.document.v1",
                                content={"title": "SEED VARIATION", "body": "Same parameters, same words — different construction seed.",
                                         "footer": f"seed={seed}"},
                                seed=seed))
    tiles.append((f"paper_card seed={seed}", out["image"]))

# 3) paper_card: design-language variation preview (scientific vs financial)
for lang in ("scientific_publication", "financial_reporting"):
    out = reg.render(reg.create("paper_card.document.v1",
                                params={"design_language": lang},
                                content={"title": "QUARTERLY FILING", "body": "The same semantic content re-rendered under a different design language.",
                                         "footer": lang}, seed=9))
    tiles.append((f"DL={lang}", out["image"]))

# ---- montage
TH = 420
scaled = []
for label, img in tiles:
    s = TH / img.height
    scaled.append((label, img.convert("RGB").resize((int(img.width * s), TH))))
W = sum(im.width + 16 for _, im in scaled) + 16
strip = Image.new("RGB", (W, TH + 64), (16, 16, 18))
d = ImageDraw.Draw(strip)
f = FontBook.get("Oswald-Variable.ttf", 24)
x = 16
for label, im in scaled:
    strip.paste(im, (x, 52))
    d.text((x + 4, 16), label, font=f, fill=(220, 220, 225))
    x += im.width + 16
strip.save(f"{EV}/P2_parameter_seed_language_variations.png")

proof = {
    "phase": "P2_REGISTRY",
    "stamp_variations_from_parameters": [str(p) for _, p, _ in stamp_sets],
    "seed_variations": "same params+content, seeds 1 vs 2 -> different paper noise fingerprints",
    "design_language_preview": ["scientific_publication", "financial_reporting"],
    "registry_recipes": reg.all_ids(),
    "fingerprints": {
        "card_seed1": reg.fingerprint(reg.render(reg.create("paper_card.document.v1", seed=1))["image"]),
        "card_seed2": reg.fingerprint(reg.render(reg.create("paper_card.document.v1", seed=2))["image"]),
    },
}
proof["fingerprints"]["seeds_differ"] = proof["fingerprints"]["card_seed1"] != proof["fingerprints"]["card_seed2"]
with open(f"{EV}/p2_registry_report.json", "w") as f:
    json.dump(proof, f, indent=2)
print("seeds_differ:", proof["fingerprints"]["seeds_differ"])
print("WROTE:", EV)
