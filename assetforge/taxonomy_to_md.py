#!/usr/bin/env python3
"""Render the provisional taxonomy (taxonomy.json) as a working MD document."""
import json
import os
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "taxonomy.json")) as f:
    T = json.load(f)

counts = Counter(e["status"] for e in T["families"])
lines = [
    "# PROVISIONAL GRAPHIC-FAMILY TAXONOMY (working document — NOT frozen)",
    f"Version {T['version']} · updated {T['updated']}",
    "",
    T["note"],
    "",
    f"**Total families: {len(T['families'])}** — " +
    " · ".join(f"{k}={v}" for k, v in sorted(counts.items())),
    "",
    "Status rules: EXISTS = verified code + tests in this workspace; EXTEND = a generator exists "
    "and can be upgraded; NEW = no verified generator. A visually similar image is NEVER grounds "
    "for EXISTS.",
    "",
]
for cat, title in T["categories"].items():
    rows = [e for e in T["families"] if e["category"] == cat]
    lines += [f"## {title} ({cat}) — {len(rows)} families", "",
              "| id | family | semantic purpose | status | construction layers | behaviors | notes |",
              "|---|---|---|---|---|---|---|"]
    for e in rows:
        lines.append("| {id} | {family} | {semantic_purpose} | **{status}** | {cl} | {bh} | {notes} |".format(
            cl="; ".join(e["construction_layers"]), bh=", ".join(e["behaviors"]), **e))
    lines.append("")

out = os.path.join(BASE, "docs", "TAXONOMY_PROVISIONAL.md")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f:
    f.write("\n".join(lines))
print("families:", len(T["families"]), dict(counts))
print("WROTE:", out)
