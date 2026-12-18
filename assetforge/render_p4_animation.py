#!/usr/bin/env python3
"""Phase 4 animation evidence: unfold + perspective + narrative reveal + editorial mark.

Rebuilds the WAR page deterministically (seed 1914) through the registry, then runs
the homography animation. Output: p4_newspaper/anim/newspaper_unfold_reveal.mp4
"""
import os
import sys

sys.path.insert(0, "/home/user/video_studio")
os.chdir("/home/user/video_studio")

from assetforge import anim
from assetforge.design_language import get as dl_get
from assetforge.registry import default_registry

WAR = {
    "publication": "THE DAILY CHRONICLE",
    "tagline": "ESTABLISHED 1887  ·  FINAL EVENING EDITION",
    "dateline": "FRIDAY, JULY 28, 1914", "price": "PRICE TWO CENTS",
    "volume": "VOL. LXXII — NO. 24,913", "kicker": "SPECIAL EDITION",
    "headline": "WAR DECLARED ON THE CONTINENT",
    "deck": "Mobilization orders issued at dawn; capitals answer with ultimatums",
    "byline": "BY OUR SPECIAL CORRESPONDENT  ·  TELEGRAPHED FROM THE FRONTIER",
    "body": (
        "The declaration reached the legation shortly before noon and was carried at once "
        "to the ministry, where clerks labored through the afternoon to register the orders.\n"
        "Crowds gathered before the bulletin boards despite the rain, reading the dispatches "
        "in silence. Reserved trains were reported leaving the central station within the hour.\n"
        "Officials declined to speak for the record. One aide observed only that the machinery "
        "of the state, once set in motion, does not easily pause for reconsideration.\n"
        "Late editions carried word that the northern garrisons had already begun to move."),
    "photo": {"caption": "CROWDS BEFORE THE BULLETIN BOARDS YESTERDAY EVENING", "subject": "crowd"},
    "secondary": [
        {"kicker": "MARKETS", "headline": "EXCHANGE FALLS SHARPLY",
         "body": "Consols dropped three points before the closing bell. Dealers reported few buyers."},
        {"kicker": "PARLIAMENT", "headline": "CHAMBER SUMMONED IN EMERGENCY SESSION",
         "body": "Members were recalled from the country by special notice."}],
    "pullquote": "“The machinery of the state, once set in motion, does not easily pause.”",
    "editorial_marks": [],   # marks are drawn progressively by the animation
}

PARAMS = {"design_language": "archival_documentary", "columns": 5, "photo_anchor": "top_right",
          "aged": 0.85, "folded": "half", "misregistration": 1.6, "layout_style": "broadsheet"}

reg = default_registry()
out = reg.render(reg.create("newspaper.front_page.v1", PARAMS, WAR, seed=1914))
page, report = out["image"], out["report"]
lang = dl_get("archival_documentary")
mp4 = anim.make_animation(page, report, lang.palette,
                          "/home/user/video_studio/assetforge/evidence/p4_newspaper/anim",
                          n_frames=168, out_size=(1280, 720))
print("MP4:", mp4, os.path.getsize(mp4))
