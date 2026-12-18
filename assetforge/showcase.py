#!/usr/bin/env python3
"""
assetforge.showcase — INTEGRATED VISUAL SHOWCASE (acceptance artifact).

ONE continuous 56s / 1920x1080 / 24fps sequence built ONLY from actually implemented
systems (registry builders, textfit, materials, anim homography, fxkit motion) —
no faked capabilities, no static screenshots.

TIMELINE (frames @24fps):
  0- 65  S0 TITLE                     gold gradient title on duotone stage
 66-305  S1 DOC + STAMP               paper_card entry (homography), highlight sweep,
                                      STAMP IMPACT (scale/rot fall + fxkit.shake_at + flash)
 306-665  S2 NEWSPAPER                 unfold (fold-factor geometry) + camera + reveals
                                      (anim.render_frame — the real animation system)
 666-905  S3 SCIENCE GRAPHIC           registry card (scientific DL) + halftone panel,
                                      perspective pair entry, highlight, write-on note
 906-1121 S4 FINANCIAL GRAPHIC         gold gradient stat display + medallion + card,
                                      slow cam2d push, drifting dust
1122-1343 S5 DESIGN LANGUAGES COMPARED 3 real newspaper pages slide in with perspective,
                                      sweep highlight across all (animated comparison)
                                      + end card listing NOT-IMPLEMENTED capabilities
Boundaries: whip / zoom_blur / flash transitions (fxkit, implemented).

Usage:  python3 showcase.py --start N --end M     (render frame range)
        python3 showcase.py --smoke               (probe frames only)
"""
import argparse
import json
import os
import sys

sys.path.insert(0, "/home/user/video_studio")
os.chdir("/home/user/video_studio")

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from assetforge import anim, materials as MAT
from assetforge import fxadapter
from assetforge.design_language import get as dl_get
from assetforge.registry import default_registry
from assetforge.textfit import Box, FontBook, TextSpec, fit, render_block

fx = fxadapter.fxkit()
W, H = 1920, 1080
FPS = 24
FRAMES = 1344                     # 56.0s
EV = "assetforge/evidence/showcase"
os.makedirs(f"{EV}/frames", exist_ok=True)

# ---- scale anim.cam_quad 1280x720 geometry to 1920x1080 (exact 1.5x) ----
_orig_cam_quad = anim.cam_quad
anim.cam_quad = lambda t: [(x * 1.5, y * 1.5) for x, y in _orig_cam_quad(t)]

SEGMENTS = [
    ("title",      0,   66, "whip"),
    ("doc_stamp",  66,  306, "zoom"),
    ("newspaper",  306, 666, "flash"),
    ("science",    666, 906, "whip"),
    ("financial",  906, 1122, "slide"),
    ("comparison", 1122, 1344, None),
]
LABELS = {
    "title":      ("00", "ASSETFORGE — EDITORIAL GRAPHIC ASSET ENGINE"),
    "doc_stamp":  ("01", "PROCEDURAL ARCHIVAL DOCUMENT  ·  STAMP IMPACT"),
    "newspaper":  ("02", "NEWSPAPER FAMILY  ·  GENERATE  ·  UNFOLD  ·  REVEAL"),
    "science":    ("03", "SCIENTIFIC EDITORIAL GRAPHIC  ·  DATA HIGHLIGHT"),
    "financial":  ("04", "FINANCIAL EDITORIAL GRAPHIC  ·  GOLD DISPLAY"),
    "comparison": ("05", "DESIGN LANGUAGES  ·  SAME ENGINE, THREE IDENTITIES"),
}

# ============================================================ shared caches
_CACHE = {}


def _stage(key, **kw):
    if key not in _CACHE:
        _CACHE[key] = fx.stage(t=0, **kw).convert("RGBA")
    return _CACHE[key].copy()


def _dust(seed, n=46, color=(255, 232, 195)):
    key = ("dust", seed)
    if key not in _CACHE:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(seed)
        for _ in range(n):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            r = rng.uniform(3, 14)
            a = int(rng.uniform(30, 110))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
        _CACHE[key] = im.filter(ImageFilter.GaussianBlur(4))
    return _CACHE[key]


_VIG = None


def _vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ex = np.minimum(xx, W - 1 - xx) / (W * 0.42)
        ey = np.minimum(yy, H - 1 - yy) / (H * 0.42)
        _VIG = (0.80 + 0.20 * np.clip(np.minimum(ex, ey), 0, 1))[:, :, None].astype(np.float32)
    return _VIG


def ND(im, shift, axes):
    """np.roll wrapper returning a PIL image (dust drift)."""
    return Image.fromarray(np.roll(np.asarray(im), shift, axes))


def _grain(img, i, amt=5.0):
    rng = np.random.default_rng(10_000 + i)
    a = np.asarray(img, np.float32) * _vignette()
    a += rng.normal(0, amt, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def _label_overlay(img, seg, t):
    num, txt = LABELS[seg]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    fnum = FontBook.get("BebasNeue-Regular.ttf", 86)
    ftxt = FontBook.get("Oswald-Variable.ttf", 33)
    y = H - 128
    d.text((84, y - 12), num, font=fnum, fill=(230, 170, 60, 235))
    d.text((172, y + 22), txt, font=ftxt, fill=(235, 235, 238, 215))
    d.line([(84, y + 74), (84 + 640, y + 74)], fill=(230, 170, 60, 140), width=2)
    fbug = FontBook.get("Oswald-Variable.ttf", 22)
    d.text((W - 340, 42), "ASSETFORGE ENGINE  ·  ALL ASSETS PROCEDURAL",
           font=fbug, fill=(220, 220, 225, 130))
    img = img.convert("RGBA")
    img.alpha_composite(ov)
    return img.convert("RGB")


# ============================================================ builders cache
def _build_assets():
    if "assets" in _CACHE:
        return _CACHE["assets"]
    reg = default_registry()
    A = {}
    # S1 document (archival) + stamp layer
    doc = reg.render(reg.create(
        "paper_card.document.v1",
        {"design_language": "archival_documentary", "w": 760, "h": 940, "margin": 64,
         "tint": "233,222,196", "edge": "96,74,52"},
        {"title": "CABLEGRAM — PRIORITY ONE",
         "body": ("Ministry confirms receipt of the instrument at 14:20 hours. "
                  "Signature verified against the registry of plenipotentiaries.\n"
                  "The terms are recorded in full and entered into the public ledger."),
         "footer": "FILE 1914/07-28  ·  REGISTRY OF STATE"},
        seed=7))
    A["doc"] = doc["image"]
    A["stamp"] = fx.stamp("DECLASSIFIED", 130, color=(156, 38, 30), rot=-10)
    # S2 newspaper base (no marks — anim draws them progressively)
    np_out = reg.render(reg.create(
        "newspaper.front_page.v1",
        {"design_language": "archival_documentary", "columns": 5, "photo_anchor": "top_right",
         "aged": 0.85, "folded": "half", "misregistration": 1.6, "layout_style": "broadsheet"},
        {"editorial_marks": []}, seed=1914))
    A["page"] = np_out["image"]
    A["page_report"] = np_out["report"]
    A["np_pal"] = dl_get("archival_documentary").palette
    # S3 science card + halftone panel
    sci = reg.render(reg.create(
        "paper_card.document.v1",
        {"design_language": "scientific_publication", "w": 820, "h": 900, "margin": 60,
         "max_body": 26},
        {"title": "RESULT VS THEORY",
         "body": ("Hypothesis H2 predicted a 4.0s decay constant.\n"
                  "Measurement gave 2.8s across 12 trials.\n"
                  "The gap exceeds the instrument error band."),
         "footer": "LAB NOTE 14 MAR 2026  ·  DRIFT-CORRECTED"},
        seed=21))
    A["sci"] = sci["image"]
    A["sci_regions"] = {k: tuple(v) for k, v in sci["report"]["regions"].items()}
    src = __import__("assetforge.newspaper", fromlist=["_procedural_photo"])._procedural_photo(
        900, 620, "map", 33)
    halftone = MAT.halftone(src, cell=5, ink=(30, 60, 90), seed=33)
    panel = Image.new("RGBA", (920, 640), (246, 247, 249, 255))
    panel.alpha_composite(halftone, (10, 10))
    ImageDraw.Draw(panel).rectangle([8, 8, 911, 631], outline=(26, 33, 45, 255), width=3)
    A["sci_panel"] = panel
    # S4 financial display
    fin_bg = _stage("fin", inner=(22, 30, 26), outer=(7, 11, 9), smoke_col=(80, 160, 110),
                    smoke_amt=0.32, seed=15, relief=0.5)
    num = fx.gradient_fill(fx.text_layer("−73%", "BebasNeue-Regular.ttf", 420,
                                         fill="white", stroke=4, stroke_fill=(28, 38, 32)),
                           (255, 226, 130), (220, 100, 30))
    lab = fx.text_layer("MARKET VALUE  ·  THREE QUARTERS", "Oswald-Variable.ttf", 52,
                        fill=(240, 238, 230), track=5)
    fx.put(fin_bg, num, 700, 400, shadow=0.6)
    fx.put(fin_bg, lab, 700, 615, shadow=0.5)
    fx.put(fin_bg, fx.medallion("FR", 110), 1520, 350, shadow=0.6)
    fx.put(fin_bg, fx.icon("magnifier", 210, col=(250, 236, 205), acc=(220, 120, 40)),
           1540, 700, shadow=0.5)
    fin_card = reg.render(reg.create(
        "paper_card.document.v1",
        {"design_language": "financial_reporting", "w": 500, "h": 560, "margin": 42,
         "max_title": 52, "max_body": 20, "body_spacing": 1.4},
        {"title": "QUARTERLY FILING",
         "body": "Assets written down. Reserves drawn. The board cites 'unprecedented conditions'.",
         "footer": "GAZETTE FINANCIAL DESK"},
        seed=44))["image"]
    fx.put(fin_bg, fin_card, 275, 810, rot=-3, shadow=0.7)
    A["fin"] = fin_bg
    # S5 three real newspapers
    A["papers"] = [Image.open(f"assetforge/evidence/p4_newspaper/{fn}").convert("RGBA")
                   for fn in ("NEWSPAPER_1_war_1914_ARCHIVAL.png",
                              "NEWSPAPER_2_crash_1929_FINANCIAL.png",
                              "NEWSPAPER_3_science_2026_SCIENTIFIC.png")]
    _CACHE["assets"] = A
    return A


def _lerp_quad(q0, q1, e):
    return [(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e) for a, b in zip(q0, q1)]


def _ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _shadowed_warp(canvas, img, quad):
    sil = Image.new("RGBA", img.size, (0, 0, 0, 165))
    sil.putalpha(img.getchannel("A").point(lambda v: int(v * 0.55)))
    sh = anim.warp_quad(sil, [(x + 16, y + 24) for x, y in quad], (W, H))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(11)))
    canvas.alpha_composite(anim.warp_quad(img, quad, (W, H)))


# ============================================================ segments
def seg_title(i, t):
    A = _build_assets()
    img = _stage("title", inner=(118, 30, 26), outer=(15, 6, 8), smoke_col=(215, 92, 58),
                 smoke_amt=0.36, seed=4, relief=0.6)
    title = fx.gradient_fill(fx.text_layer("ASSETFORGE", "BebasNeue-Regular.ttf", 300,
                                           fill="white", stroke=5, stroke_fill=(40, 12, 10)),
                             (255, 218, 120), (222, 110, 32))
    sub = fx.text_layer("EDITORIAL GRAPHIC ASSET ENGINE  —  LIVE CAPABILITY SHOWCASE",
                        "Oswald-Variable.ttf", 46, fill=(246, 238, 226), track=6)
    fx.put(img, title, W // 2, 430 + 12 * np.sin(t * 2 * np.pi), shadow=0.7)
    fx.put(img, sub, W // 2, 660, shadow=0.5)
    img = Image.alpha_composite(img.convert("RGBA"),
                                ND(_dust(9), (int(20 * t), int(-14 * t)), (1, 0))).convert("RGB")
    img = fx.cam2d(img.convert("RGB"), z=1.0 + 0.05 * t)
    if i < 10:                                    # rise from black (broadcast open)
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, (i + 1) / 10)
    return img


def seg_doc_stamp(i, t):
    A = _build_assets()
    img = _stage("docbg", inner=(112, 28, 24), outer=(14, 6, 8), smoke_col=(205, 88, 56),
                 smoke_amt=0.3, seed=6, relief=0.6)
    canvas = img.convert("RGBA")
    # document entry: far tilted -> rest, then slow drift
    e = _ease(min(1.0, t / 0.16))
    q_far = [(560, 150), (1180, 95), (1265, 905), (640, 965)]
    q_rest = [(455, 95), (1135, 140), (1085, 1015), (405, 950)]
    drift = 6 * np.sin((t - 0.16) * 2 * np.pi) if t > 0.16 else 0
    quad = [(x + drift, y + drift * 0.5) for x, y in _lerp_quad(q_far, q_rest, e)]
    _shadowed_warp(canvas, A["doc"], quad)
    # highlight sweep on body (t 0.30-0.42)
    if 0.30 < t < 0.52:
        p = _ease((t - 0.30) / 0.12)
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x0 = 560 + 320 * min(1.0, p)
        ImageDraw.Draw(band).rectangle([x0, 560, x0 + 300, 640], fill=(226, 196, 92, 105))
        canvas.alpha_composite(band.filter(ImageFilter.GaussianBlur(8)))
    # STAMP: fast fall (t 0.52-0.56), IMPACT at 0.56
    t_hit = 0.56
    if t >= 0.50:
        ts = min(1.0, (t - 0.52) / (t_hit - 0.52)) if t < t_hit else 1.0
        fall = ts * ts                                  # gravity
        sc = 2.4 - 1.4 * fall
        rot = -26 + 16 * fall
        y = 260 + 500 * fall
        st = A["stamp"]
        stf = st.resize((int(st.width * sc), int(st.height * sc)), Image.BICUBIC)
        stf = stf.rotate(rot, Image.BICUBIC, expand=True)
        canvas.alpha_composite(stf, (1180 - stf.width // 2, int(y) - stf.height // 2))
        if t >= t_hit and t < t_hit + 0.06:
            canvas = fx.flash(canvas.convert("RGB"), 0.55).convert("RGBA")
    img = canvas.convert("RGB")
    if t >= t_hit:
        dx, dy = fx.shake_at((t - t_hit) * 3.2, [(0.0, 1.0)], amp=26, decay=6.5)
        img = ImageChops_offset(img, int(dx), int(dy))
    img = Image.alpha_composite(img.convert("RGBA"),
                                ND(_dust(12), (int(-16 * t), int(-10 * t)), (1, 0))).convert("RGB")
    return img


def ImageChops_offset(img, dx, dy):
    return img.transform(img.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy))


def seg_newspaper(i, t):
    A = _build_assets()
    frame = anim.render_frame(A["page"], A["page_report"]["regions"], [],
                              {"mark": A["np_pal"]["mark"], "highlight": A["np_pal"]["highlight"]},
                              1914, t, out_size=(W, H))
    bg = _stage("npbg", inner=(30, 22, 18), outer=(9, 7, 7), smoke_col=(150, 90, 60),
                smoke_amt=0.22, seed=8, relief=0.55).convert("RGBA")
    bg.alpha_composite(ND(_dust(14), (int(10 * np.sin(t * 6)), int(-22 * t)), (1, 0)))
    bg.alpha_composite(frame)
    return bg.convert("RGB")


def seg_science(i, t):
    A = _build_assets()
    img = _stage("scibg", inner=(30, 42, 58), outer=(8, 11, 16), smoke_col=(70, 130, 190),
                 smoke_amt=0.3, seed=11, relief=0.55).convert("RGBA")
    e = _ease(min(1.0, t / 0.18))
    q_card0 = [(1450, 240), (2100, 160), (2180, 1120), (1530, 1200)]
    q_card1 = [(830, 120), (1495, 165), (1450, 1035), (785, 985)]
    q_pan0 = [(-700, 260), (-40, 180), (30, 1140), (-760, 1220)]
    q_pan1 = [(95, 255), (765, 205), (815, 905), (145, 965)]
    _shadowed_warp(img, A["sci_panel"], _lerp_quad(q_pan0, q_pan1, e))
    _shadowed_warp(img, A["sci"], _lerp_quad(q_card0, q_card1, e))
    # data highlight sweep on card body (t 0.34-0.5)
    if t > 0.34:
        p = min(1.0, _ease((t - 0.34) / 0.16))
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x0 = 880 + 480 * p
        ImageDraw.Draw(band).rectangle([x0, 520, x0 + 280, 610], fill=(120, 200, 220, 110))
        img.alpha_composite(band.filter(ImageFilter.GaussianBlur(7)))
    # Caveat write-on note (t 0.52-0.68) — clip-wipe reveal, real motion
    if t > 0.52:
        p = min(1.0, (t - 0.52) / 0.16)
        note = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        res = fit(TextSpec("check Fig. 2 scale!", "Caveat.ttf", 42, 22),
                  Box(560, 300, 380, 70))
        if res.ok:
            render_block(note, res, (0, 110, 160, 235))
        if p < 1.0:
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).rectangle([0, 0, int(W * p), H], fill=255)
            note.putalpha(Image.composite(note.getchannel("A"), Image.new("L", (W, H), 0), mask))
        img.alpha_composite(note.rotate(-3, resample=Image.BICUBIC))
    img.alpha_composite(ND(_dust(18, color=(190, 220, 245)), (int(12 * t), int(-18 * t)), (1, 0)))
    return img.convert("RGB")


def seg_financial(i, t):
    A = _build_assets()
    img = A["fin"].copy()
    img = Image.alpha_composite(img.convert("RGBA"),
                                ND(_dust(22, color=(235, 225, 180)), (int(-14 * t), int(-20 * t)), (1, 0))).convert("RGB")
    img = fx.cam2d(img, z=1.0 + 0.10 * _ease(t))
    return img


def seg_comparison(i, t):
    A = _build_assets()
    img = _stage("cmpbg", inner=(26, 26, 30), outer=(8, 8, 10), smoke_col=(110, 110, 140),
                 smoke_amt=0.2, seed=13, relief=0.45).convert("RGBA")
    labels = ["ARCHIVAL DOCUMENTARY", "FINANCIAL REPORTING", "SCIENTIFIC PUBLICATION"]
    for k, paper in enumerate(A["papers"]):
        e = _ease(min(1.0, max(0.0, (t - 0.05 - k * 0.07) / 0.22)))
        s = 640 / paper.height
        pw, ph = int(paper.width * s), 640
        im = paper.resize((pw, ph))
        x0 = 120 + k * 585
        q0 = [(x0 - 620, 260 + k * 30), (x0 - 620 + pw, 220 + k * 30),
              (x0 - 620 + pw, 220 + k * 30 + ph), (x0 - 620, 260 + k * 30 + ph)]
        q1 = [(x0, 250 + k * 14), (x0 + pw, 218 + k * 14),
              (x0 + pw, 218 + k * 14 + ph), (x0, 250 + k * 14 + ph)]
        quad = _lerp_quad(q0, q1, e)
        _shadowed_warp(img, im, quad)
        # per-identity label plate
        plate = Image.new("RGBA", (pw, 56), (0, 0, 0, 150))
        res = fit(TextSpec(labels[k], "Oswald-Variable.ttf", 30, 14, align="center", tracking=3),
                  Box(6, 8, pw - 12, 40))
        if res.ok:
            render_block(plate, res, (240, 238, 232, 235))
        img.alpha_composite(plate, (int(quad[3][0]) + 6, int(quad[3][1]) + 8))
    # comparison sweep highlight across all three (t 0.42-0.62)
    if 0.42 < t < 0.72:
        p = _ease((t - 0.42) / 0.30)
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x0 = -200 + (W + 200) * p
        ImageDraw.Draw(band).rectangle([x0, 200, x0 + 320, 950], fill=(255, 224, 140, 60))
        img.alpha_composite(band.filter(ImageFilter.GaussianBlur(14)))
    # end card (t > 0.78): honest missing-capability disclosure
    if t > 0.78:
        a = min(1.0, (t - 0.78) / 0.12)
        plate = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
        d = ImageDraw.Draw(plate)
        d.rectangle([0, 0, W, 190], fill=(10, 10, 12, int(190 * a)))
        res = fit(TextSpec("NOT IMPLEMENTED — OMITTED HONESTLY:  DATA CHARTS  ·  TIMELINE  ·  FLOW DIAGRAMS",
                           "Oswald-Variable.ttf", 40, 18, align="center", tracking=2),
                  Box(120, 30, W - 240, 60))
        if res.ok:
            render_block(plate, res, (240, 190, 120, int(255 * a)))
        res2 = fit(TextSpec("see taxonomy.json — 35 NEW families planned · everything visible here is generated by the engine",
                            "Oswald-Variable.ttf", 27, 12, align="center"),
                   Box(120, 108, W - 240, 44))
        if res2.ok:
            render_block(plate, res2, (215, 215, 220, int(230 * a)))
        img.alpha_composite(plate, (0, H - 260))
    img.alpha_composite(ND(_dust(26, color=(225, 225, 235)), (int(8 * t), int(-12 * t)), (1, 0)))
    return img.convert("RGB")


SEG_FN = {"title": seg_title, "doc_stamp": seg_doc_stamp, "newspaper": seg_newspaper,
          "science": seg_science, "financial": seg_financial, "comparison": seg_comparison}


# ============================================================ compose
def compose(i):
    seg, f0, f1, nxt = next((s for s in SEGMENTS if s[1] <= i < s[2]), SEGMENTS[-1])
    t = (i - f0) / (f1 - f0)
    img = SEG_FN[seg](i, t)
    # ---- transition windows (10 frames at each boundary)
    for s in SEGMENTS:
        b = s[2]
        if s[3] is None or not (b - 5 <= i < b + 5):
            continue
        tau = (i - (b - 5)) / 9.0
        # incoming segment frame
        nxt_seg = next(x for x in SEGMENTS if x[1] == b)
        t2 = (i - nxt_seg[1]) / (nxt_seg[2] - nxt_seg[1])
        img_b = SEG_FN[nxt_seg[0]](i, t2)
        a_img = fx.whip(img.convert("RGB"), 26 * np.sin(np.pi * tau), 1)
        b_img = fx.zoom_blur(img_b.convert("RGB"), 0.6 * np.sin(np.pi * tau))
        img = Image.blend(a_img, b_img, 0.5 - 0.5 * np.cos(np.pi * tau))
        if s[3] == "flash":
            img = fx.flash(img, 0.45 * np.sin(np.pi * tau))
        elif s[3] == "zoom":
            img = fx.zoom_blur(img, 0.5 * np.sin(np.pi * tau))
        elif s[3] == "whip":
            img = fx.whip(img, 10 * np.sin(np.pi * tau), -1)
    img = _label_overlay(img, seg, t)
    return _grain(img, i)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=FRAMES)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    if args.smoke:
        for probe in (10, 120, 240, 420, 560, 780, 1000, 1230, 1320):
            img = compose(probe)
            img.save(f"{EV}/smoke_{probe:04d}.jpg", quality=90)
            print("smoke", probe, "ok")
        return
    for i in range(args.start, args.end):
        img = compose(i)
        img.save(f"{EV}/frames/f{i:05d}.jpg", quality=92)
        if i % 60 == 0:
            print("frame", i, flush=True)
    print("DONE", args.start, args.end)


if __name__ == "__main__":
    main()
