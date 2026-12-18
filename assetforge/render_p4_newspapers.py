#!/usr/bin/env python3
"""Phase 4 evidence: THREE visually distinct newspapers + Phase 5 design-language strip."""
import json
import os
import sys

sys.path.insert(0, "/home/user/video_studio")
from PIL import Image, ImageDraw

from assetforge.registry import default_registry
from assetforge.textfit import FontBook

EV4 = "/home/user/video_studio/assetforge/evidence/p4_newspaper"
EV5 = "/home/user/video_studio/assetforge/evidence/p5_design_languages"
os.makedirs(EV4, exist_ok=True)
os.makedirs(EV5, exist_ok=True)
reg = default_registry()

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
    "editorial_marks": [
        {"type": "circle", "target": "headline"},
        {"type": "highlight", "target": "body_line", "index": 0},
        {"type": "margin_note", "text": "hold for late copy!", "target": "photo"}],
}

CRASH = {
    "publication": "THE MARKETS GAZETTE",
    "tagline": "COMMERCE · FINANCE · PUBLIC RECORD  ·  MORNING EDITION",
    "dateline": "THURSDAY, OCTOBER 24, 1929", "price": "FIVE CENTS",
    "volume": "VOL. XLI — NO. 30,208", "kicker": "LATE BULLETIN",
    "headline": "MARKETS CRASH IN UNRECEDENTED SELLING",
    "deck": "Billions erased as the exchange halts trading twice before noon",
    "byline": "BY THE GAZETTE FINANCIAL STAFF  ·  FROM THE FLOOR OF THE EXCHANGE",
    "body": (
        "The ticker fell behind the avalanche of orders within minutes of the opening bell, "
        "and by mid-morning the tape ran nearly three hours late.\n"
        "Clerks at the great banks worked through the noon hour without pause. Messengers "
        "carried margin calls by hand to offices that had already closed their doors.\n"
        "The staid houses of the Street, whose names were spoken with reverence a week ago, "
        "now declined to quote a price at all.\n"
        "At the close, the damage was reckoned in the thousands of millions. Officials of "
        "the exchange offered no statement beyond the printed record of the day's trades.\n"
        "Abroad, the bourses of London and Paris followed the collapse within the hour."),
    "photo": {"caption": "THE FLOOR OF THE EXCHANGE AT THE CLOSING BELL", "subject": "industrial"},
    "secondary": [
        {"kicker": "BANKS", "headline": "CALL MONEY RATES DOUBLE",
         "body": "Overnight money touched twelve per cent at the afternoon fixing."},
        {"kicker": "WASHINGTON", "headline": "PRESIDENT SUMMONS ADVISERS",
         "body": "A cabinet consultation was called for eight o'clock."}],
    "pullquote": "“The tape ran nearly three hours late before the first halt.”",
    "editorial_marks": [
        {"type": "underline", "target": "body_line", "index": 1},
        {"type": "highlight", "target": "body_line", "index": 3}],
}

SCIENCE = {
    "publication": "THE SCIENCE REGISTER",
    "tagline": "PEER-REVIEWED BULLETIN OF THE PHYSICAL SCIENCES  ·  VOL. 12",
    "dateline": "WEDNESDAY, MARCH 14, 2026", "price": "OPEN ACCESS",
    "volume": "ISSN 2977-0114", "kicker": "BREAKING RESULT",
    "headline": "NEW PARTICLE SIGNAL CONFIRMED AT 5.1 SIGMA",
    "deck": "Two independent detector teams report matching excess at 126.8 GeV",
    "byline": "BY THE REGISTER STAFF  ·  WITH REPORTS FROM CERN AND THE NATIONAL LABORATORY",
    "body": (
        "The collaboration announced this morning that the excess first hinted at in "
        "December has cleared the five-sigma threshold for discovery in both detectors.\n"
        "The measured mass, 126.8 gigaelectronvolts, agrees across channels to within "
        "the quoted systematic uncertainty of 0.3.\n"
        "Independent teams reduced the data separately, using distinct background models, "
        "and obtained consistent signal strengths of 1.06 and 1.12 times the standard-model "
        "expectation.\n"
        "The result immediately constrains several proposed extensions of the standard "
        "model. Three widely cited supersymmetric variants now sit outside their own "
        "predicted mass windows.\n"
        "The collaboration has released the full likelihood scans and both analysis "
        "chains for public inspection."),
    "photo": {"caption": "FIG. 1 — EVENT DISPLAY, INDEPENDENT DETECTOR B", "subject": "map"},
    "secondary": [
        {"kicker": "THEORY", "headline": "THREE MODELS EXCLUDED BY THE MEASUREMENT",
         "body": "Supersymmetric mass windows shift above the observed band."},
        {"kicker": "METHOD", "headline": "BLIND ANALYSIS PROTOCOL PRESERVED",
         "body": "Signal regions were opened only after background fits froze."}],
    "pullquote": "“Two teams, two models, one mass: 126.8 GeV.”",
    "editorial_marks": [
        {"type": "highlight", "target": "body_line", "index": 2},
        {"type": "margin_note", "text": "check Fig. 2 scale!", "target": "photo"}],
}

JOBS = [
    ("NEWSPAPER_1_war_1914_ARCHIVAL.png", WAR,
     {"design_language": "archival_documentary", "columns": 5, "photo_anchor": "top_right",
      "aged": 0.85, "folded": "half", "misregistration": 1.6, "layout_style": "broadsheet"}, 1914),
    ("NEWSPAPER_2_crash_1929_FINANCIAL.png", CRASH,
     {"design_language": "financial_reporting", "columns": 4, "photo_anchor": "banner",
      "aged": 0.35, "folded": "quarter", "misregistration": 1.1, "body_size": 19,
      "photo_height": 330, "layout_style": "tabloid"}, 1929),
    ("NEWSPAPER_3_science_2026_SCIENTIFIC.png", SCIENCE,
     {"design_language": "scientific_publication", "columns": 3, "photo_anchor": "mid_left",
      "aged": 0.06, "folded": "none", "misregistration": 0.35, "body_size": 20,
      "photo_cols": 2, "photo_height": 360, "layout_style": "compact"}, 2026),
]

reports = {}
for fn, content, params, seed in JOBS:
    out = reg.render(reg.create("newspaper.front_page.v1", params, content, seed=seed))
    out["image"].save(os.path.join(EV4, fn))
    reports[fn] = {k: out["report"][k] for k in
                   ("design_language", "flow", "marks_applied", "folds", "misregistration_px",
                    "columns", "overflow_ok", "layout_notes")}
    print(fn, "overflow_ok:", out["report"]["overflow_ok"])

# ---- Phase 5: SAME semantic content under THREE design languages
for lang in ("archival_documentary", "scientific_publication", "financial_reporting"):
    out = reg.render(reg.create("newspaper.front_page.v1",
                                {"design_language": lang, "folded": "none", "aged": 0.5},
                                WAR, seed=42))
    out["image"].save(os.path.join(EV5, f"DLSAME_content_x_{lang}.png"))

# strip of the three language versions
thumbs = []
for lang in ("archival_documentary", "scientific_publication", "financial_reporting"):
    im = Image.open(os.path.join(EV5, f"DLSAME_content_x_{lang}.png")).convert("RGB")
    s = 620 / im.height
    thumbs.append((lang, im.resize((int(im.width * s), 620))))
W = sum(im.width + 14 for _, im in thumbs) + 14
strip = Image.new("RGB", (W, 620 + 58), (14, 14, 16))
d = ImageDraw.Draw(strip)
f = FontBook.get("Oswald-Variable.ttf", 26)
x = 14
for lang, im in thumbs:
    strip.paste(im, (x, 50))
    d.text((x + 4, 12), lang, font=f, fill=(225, 225, 230))
    x += im.width + 14
strip.save(os.path.join(EV5, "P5_same_content_three_languages.png"))

with open(os.path.join(EV4, "p4_render_reports.json"), "w") as fh:
    json.dump(reports, fh, indent=2)
print("WROTE:", EV4, EV5)
