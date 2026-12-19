"""WWI explainer intro v2 — remake of the other agent's v1 under EXPLAINER_VISUAL_SYSTEM.md.
Same narration (voice_take_v1.mp3, 48.98s) and script. Every narrated verb -> a visual action.
usage: python3 ww1_intro_v2.py preview 1.0 5.2 ...   (writes stills)
       python3 ww1_intro_v2.py render                 (frames -> mp4, resumable)
"""
import sys, os, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import mapkit as M
from mapkit import W, H, P, Cam, lerp_cam
import fxkit as X
from fxkit import clamp, prog, ease_out, ease_io, ease_back, put, text_layer, font

FPS = 30
OFF = 0.5                      # narration starts at 0.5s
def V(x): return x + OFF       # narration time -> video time
DUR = 51.0
BUILD = "/home/user/build/ww1v2"; os.makedirs(BUILD, exist_ok=True)

DE, AH, RS, RU, FR, UK, BE = ("German Empire", "Austro-Hungarian Empire", "Serbia", "Russian Empire", "France",
                              "United Kingdom of Great Britain and Ireland", "Belgium")
COL = {DE: (204, 36, 50), AH: (238, 122, 36), RS: (74, 160, 236), RU: (34, 162, 110), FR: (50, 94, 216), UK: (132, 80, 204), BE: (248, 200, 46)}
CITY = {"VIENNA": (16.37, 48.21), "BELGRADE": (20.46, 44.82), "SARAJEVO": (18.41, 43.86), "BERLIN": (13.40, 52.52),
        "ST PETERSBURG": (30.31, 59.94), "PARIS": (2.35, 48.86), "LONDON": (-0.13, 51.51), "BRUSSELS": (4.35, 50.85), "LIÈGE": (5.57, 50.63)}
LBL = {DE: ("GERMANY", 10.6, 51.2), AH: ("AUSTRIA-HUNGARY", 20.6, 47.7), RS: ("SERBIA", 21.0, 43.5), RU: ("RUSSIA", 33.0, 55.5),
       FR: ("FRANCE", 2.6, 46.9), UK: ("BRITAIN", -1.6, 52.7), BE: ("BELGIUM", 4.5, 50.75)}
FLAG = {DE: "DE", AH: "AH", RS: "RS", RU: "RU", FR: "FR", UK: "UK", BE: "BE"}
def wpt(name): return P(*CITY[name])
def cam_at(lon, lat, z, tilt=28, rot=0.0):
    x, y = P(lon, lat); return Cam(x, y, z, rot, tilt)

def keys_cam(t, keys):
    """keys: [(time, Cam, ease)] piecewise"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, c0, _), (t1, c1, e) in zip(keys, keys[1:]):
        if t <= t1: return lerp_cam(c0, c1, e(prog(t, t0, t1)))
    return keys[-1][1]

# ------------------------------------------------------------------ shared overlay widgets
def map_label(ov, cam, nm, alpha=1.0, size=None, sub=None, lift=0, flag=True):
    if alpha <= 0: return
    txt, lo, la = LBL[nm]; x, y = cam.fwd(*P(lo, la)); y -= lift
    sz = size or int(clamp(46*math.sqrt(cam.z/0.6), 40, 80))
    M.label(ov, txt, (x, y), size=sz, alpha=alpha, sub=sub)
    if flag:
        f = X.flag(FLAG[nm], int(sz*1.05), int(sz*0.7))
        tw = ImageDraw.Draw(Image.new("L", (4, 4))).textlength(txt, font=font("BebasNeue-Regular.ttf", sz))
        put(ov, f, x - tw/2 - sz*0.75, y, alpha=alpha, shadow=0.5, sh_off=(3, 5), sh_blur=5)

def city(ov, cam, name, alpha=1.0, color=(255, 236, 170), pulse=0.0, size=40, side="r", sub=None):
    if alpha <= 0: return
    x, y = cam.fwd(*wpt(name))
    lay = Image.new("RGBA", ov.size, (0, 0, 0, 0)); M.pin(lay, (x, y), color, r=9, pulse=pulse)
    off = 22 if side == "r" else -22
    M.label(lay, name, (x + off, y), size=size, anchor="lm" if side == "r" else "rm", stroke=4, color=(255, 250, 238), sub=None)
    if sub: M.label(lay, sub, (x + off, y + size*0.8), size=int(size*0.62), anchor="lm" if side == "r" else "rm", stroke=3, color=(255, 214, 120), fnt="Oswald-Variable.ttf")
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*alpha)))
    ov.alpha_composite(lay)

def headline(ov, t, t_in, date, text, t_out=None, y=86, accent=(214, 40, 40)):
    """contextual headline bar: gold date + full sentence (never a lone abstract word)"""
    p = ease_out(prog(t, t_in, t_in + 0.35))
    if t_out is not None: p *= 1 - ease_io(prog(t, t_out - 0.25, t_out))
    if p <= 0: return
    dl = text_layer(date, "BebasNeue-Regular.ttf", 50, fill=(255, 206, 96)) if date else None
    tl = text_layer(text, "BebasNeue-Regular.ttf", 66, fill=(255, 255, 255))
    w = tl.width + (dl.width + 30 if dl else 0) + 60; h = 96
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
    d.rounded_rectangle([0, 0, w-1, h-1], 14, fill=(14, 10, 12, 215)); d.rectangle([0, 0, 12, h], fill=(*accent, 255))
    x = 36
    if dl: bar.alpha_composite(dl, (x, (h - dl.height)//2 + 2)); x += dl.width + 18; d.line([(x - 8, 22), (x - 8, h - 22)], fill=(255, 206, 96, 180), width=3); x += 10
    bar.alpha_composite(tl, (x, (h - tl.height)//2))
    put(ov, bar, W/2, y - (1 - p)*140, alpha=p, shadow=0.6)

def world_circle(cam, c, r, n=90):
    a = np.linspace(0, 2*np.pi, n); xs = c[0] + r*np.cos(a); ys = c[1] + r*np.sin(a)
    sx, sy = cam.fwd(xs, ys); return list(zip(sx, sy))

def stamp_at(ov, img, x, y, t, t0, dur=0.14):
    if t < t0: return
    p = prog(t, t0, t0 + dur); sc = 2.3 - 1.3*ease_out(p)
    put(ov, img, x, y, alpha=min(1, p*2.5), scale=sc, shadow=0.5)

def map_frame(cam, fills, lifts, night=0.0):
    img, _ = M.render_map(cam, fills, lifts, night=night)
    return img.convert("RGBA")

# ------------------------------------------------------------------ S1 ULTIMATUM (0 - 4.6)
DEMANDS = ["Suppress anti-Austrian publications", "Dissolve the Narodna Odbrana society", "Purge anti-Austrian teaching from schools",
           "Dismiss officers & officials named by Vienna", "Accept Austrian help suppressing subversion",
           "Austrian officials join the inquiry on Serbian soil", "Arrest two named suspects",
           "Stop arms smuggling across the border", "Explain hostile statements by officials", "Report every measure without delay"]
CW, CH = 320, 250
def _card(i):
    c = X.paper_card(CW, CH); d = ImageDraw.Draw(c)
    d.text((22, 12), f"{i+1:02d}", font=font("BebasNeue-Regular.ttf", 64), fill=(170, 30, 30))
    for k, ln in enumerate(X.wrap(DEMANDS[i], "Oswald-Variable.ttf", 29, CW - 44)):
        d.text((22, 96 + k*36), ln, font=font("Oswald-Variable.ttf", 29), fill=(40, 28, 20))
    return c
CARDS = [_card(i) for i in range(10)]
CARD_XY = [(960 + (i % 5 - 2)*350, 440 + (i//5)*290) for i in range(10)]
TICK_ORDER = [0, 1, 2, 3, 4, 6, 7, 8, 9]
TICK_T = [V(0.45) + 2.85*(k/8)**0.85 for k in range(9)]
CHK, XI = X.check_icon(96), X.x_icon(110)

def s1(t):
    img = X.stage(t, inner=(150, 30, 26), outer=(22, 5, 6), smoke_col=(240, 110, 60), smoke_amt=0.4)
    hp = ease_out(prog(t, 0.05, 0.5))
    put(img, text_layer("AUSTRIA-HUNGARY'S ULTIMATUM TO SERBIA", "BebasNeue-Regular.ttf", 84, fill=(255, 244, 222)), W/2, 120 - (1-hp)*60, alpha=hp)
    put(img, text_layer("23 JULY 1914  ·  10 DEMANDS  ·  48 HOURS TO ANSWER", "Oswald-Variable.ttf", 36, fill=(255, 206, 96)), W/2, 196, alpha=prog(t, 0.3, 0.7), shadow=0.4)
    n_acc = 0
    for i in range(10):
        ti = 0.12 + i*0.06; p = prog(t, ti, ti + 0.45)
        if p <= 0: continue
        x, y = CARD_XY[i]; e = ease_back(p)
        rot = (1 - e)*(8 if i % 2 else -8) + (0.8 if i % 3 == 0 else -0.6)
        put(img, CARDS[i], x, y + (1 - e)*260, alpha=min(1, p*2), rot=rot, shadow=0.55)
        if i == 5 and t > V(3.35):
            pulse = 0.5 + 0.5*math.sin((t - V(3.35))*14)
            fr = Image.new("RGBA", (CW + 24, CH + 24), (0, 0, 0, 0))
            ImageDraw.Draw(fr).rounded_rectangle([2, 2, CW + 21, CH + 21], 22, outline=(255, 50, 40, int(160 + 95*pulse)), width=8)
            put(img, fr, x, y, shadow=0)
            put(img, text_layer("?", "BebasNeue-Regular.ttf", 120, fill=(230, 40, 36)), x + CW/2 - 40, y - CH/2 + 50, shadow=0.4)
    for k, i in enumerate(TICK_ORDER):
        if t >= TICK_T[k]:
            n_acc += 1; p = prog(t, TICK_T[k], TICK_T[k] + 0.18); x, y = CARD_XY[i]
            put(img, CHK, x + CW/2 - 44, y - CH/2 + 44, scale=0.2 + 0.8*ease_back(p), shadow=0.5)
    # counter
    if t > V(0.3):
        pn = Image.new("RGBA", (700, 120), (0, 0, 0, 0)); dp = ImageDraw.Draw(pn)
        dp.rounded_rectangle([0, 0, 699, 119], 20, fill=(10, 24, 14, 210), outline=(90, 220, 130, 255), width=3)
        dp.text((40, 60), "SERBIA ACCEPTED", font=font("BebasNeue-Regular.ttf", 64), fill=(220, 245, 226), anchor="lm")
        dp.text((660, 60), f"{n_acc}/10", font=font("BebasNeue-Regular.ttf", 100), fill=(90, 230, 130), anchor="rm")
        put(img, pn, W/2, 920, alpha=prog(t, V(0.3), V(0.6)), shadow=0.5)
        if n_acc == 9: put(img, text_layer("several of them with reservations", "Oswald-Variable.ttf", 30, fill=(255, 230, 200)), W/2, 1012, alpha=prog(t, TICK_T[-1], TICK_T[-1] + .3), shadow=.4)
    X.dust(img, t)
    # camera: slow push, then rush into card 6
    z = 1.0 + 0.05*ease_io(prog(t, 0, 3.9)); cx, cy = 0.5, 0.5
    q = prog(t, 3.95, 4.6)
    if q > 0:
        e = q**2.2; z = z*(1 - e) + 3.2*e; cx = 0.5 + (CARD_XY[5][0]/W - 0.5)*ease_io(q*1.4); cy = 0.5 + (CARD_XY[5][1]/H - 0.5)*ease_io(q*1.4)
    out = X.cam2d(img, z=z, cx=cx, cy=cy, rot=0.6 - 1.0*prog(t, 0, 4.6))
    if q > 0.4: out = X.zoom_blur(out.convert("RGB"), (q - 0.4)*1.6).convert("RGBA")
    return out

# ------------------------------------------------------------------ S2 REFUSAL (4.6 - 9.9)
DOC_W, DOC_H = 1300, 640
DOC = X.paper_card(DOC_W, DOC_H, tint=(240, 230, 204))
ImageDraw.Draw(DOC).text((60, 34), "DEMAND No. 6", font=font("BebasNeue-Regular.ttf", 96), fill=(170, 30, 30))
ImageDraw.Draw(DOC).line([(60, 150), (740, 150)], fill=(170, 30, 30), width=4)
_srb = M._polys(M.GEOM[RS]); SRB_SIL = X.silhouette([list(zip(*p.exterior.xy)) for p in _srb], 330, fill=COL[RS])
DOC_WORDS = [("Austro-Hungarian", 6.08), ("officials", 6.2), ("take", 6.36), ("part", 6.88), ("in", 7.2), ("the", 7.38),
             ("investigation", 7.46), ("on", 8.06), ("Serbian", 8.32), ("soil.", 8.58)]
DOC_LINES = [[0, 1], [2, 3, 4, 5, 6], [7, 8, 9]]
REFUSED = X.stamp("REFUSED", 150, rot=-11)
MAG = X.icon("magnifier", 200, col=(40, 30, 24))
S2_HITS = [(V(4.32), 1.0)]

def s2(t):
    img = X.stage(t, inner=(128, 22, 30), outer=(22, 4, 8), smoke_col=(200, 90, 70), smoke_amt=0.3, seed=6)
    doc = DOC.copy(); d = ImageDraw.Draw(doc)
    f = font("Oswald-Variable.ttf", 60)
    for li, idxs in enumerate(DOC_LINES):
        x = 60
        for wi in idxs:
            w_, tw = DOC_WORDS[wi]; p = prog(t, V(tw), V(tw) + 0.22)
            col = tuple(int(a_ + (b_ - a_)*ease_out(p)) for a_, b_ in zip((196, 184, 160), (34, 24, 18)))
            d.text((x, 190 + li*112 - ease_out(p)*4*(1 - p)), w_, font=f, fill=col)
            x += d.textlength(w_ + " ", font=f)
    # Serbia silhouette in a medallion + magnifier sweeping (investigation)
    sil_c = (1010, 400)
    doc.alpha_composite(SRB_SIL, (sil_c[0] - 165, sil_c[1] - 165))
    if t > V(7.3):
        p = ease_io(prog(t, V(7.3), V(8.6)))
        mx = sil_c[0] - 40 + math.sin(p*3.0)*60; my = sil_c[1] - 30 + p*40
        doc.alpha_composite(MAG, (int(mx - 70), int(my - 70)))
    if t > V(8.32):
        ImageDraw.Draw(doc).text((sil_c[0], 600), "SERBIAN SOIL", font=font("BebasNeue-Regular.ttf", 44), fill=(30, 70, 140), anchor="mm")
    put(img, doc, W/2, 560, shadow=0.6, sh_blur=18)
    put(img, text_layer("SERBIA'S REPLY  ·  25 JULY 1914", "Oswald-Variable.ttf", 36, fill=(255, 230, 196)), W/2, 940, alpha=prog(t, 4.8, 5.2), shadow=.5)
    stamp_at(img, REFUSED, 1480, 300, t, V(4.32))
    X.dust(img, t, seed=12)
    z = 1.25 - 0.25*ease_out(prog(t, 4.6, 5.0)) + 0.06*ease_io(prog(t, 5.0, 9.3)); cx, cy = 0.5, 0.5
    q = prog(t, V(8.85), 9.9)
    if q > 0:
        sx, sy = (W/2 - DOC_W/2 + sil_c[0])/W, (560 - DOC_H/2 + sil_c[1])/H
        e = q**2.4; z = z*(1 - e) + 7.0*e; cx = 0.5 + (sx - 0.5)*ease_io(q*1.3); cy = 0.5 + (sy - 0.5)*ease_io(q*1.3)
    out = X.cam2d(img, z=z, cx=cx, cy=cy, rot=-0.5 + 0.8*prog(t, 4.6, 9.9), shake=X.shake_at(t, S2_HITS, 26))
    out = X.flash(out, 0.45*(1 - prog(t, V(4.32), V(4.32) + 0.25)) if t >= V(4.32) else 0, col=(255, 60, 40))
    if q > 0.35: out = X.zoom_blur(out.convert("RGB"), (q - 0.35)*1.4).convert("RGBA")
    return out

# ------------------------------------------------------------------ S3 MAP: VIENNA DECLARES WAR (9.9 - 12.1)
WAR = X.stamp("WAR", 120, rot=-8)
S3_HITS = [(V(10.55), 1.0)]
def s3(t):
    cam = keys_cam(t, [(9.9, cam_at(20.8, 44.0, 2.6, 36, -4), ease_out), (11.0, cam_at(18.6, 46.0, 1.3, 30, 0), ease_out), (12.1, cam_at(18.4, 46.1, 1.38, 31, 0.5), ease_io)])
    fills = {AH: (COL[AH], 1), RS: (COL[RS], 1)}
    lifts = {AH: 8, RS: 6 + 8*ease_back(prog(t, V(10.55), V(10.8)))}
    img = map_frame(cam, fills, lifts)
    map_label(img, cam, AH, alpha=prog(t, 10.0, 10.3), lift=8); map_label(img, cam, RS, alpha=prog(t, 10.1, 10.4), lift=lifts[RS])
    city(img, cam, "VIENNA", alpha=prog(t, V(9.72), V(9.72) + .2), side="l")
    city(img, cam, "BELGRADE", alpha=prog(t, 10.2, 10.5))
    p = prog(t, V(9.94), V(10.55))
    if p > 0: M.draw_arrow(img, M.arc_points(cam, wpt("VIENNA"), wpt("BELGRADE"), 0.35, t1=ease_io(p)), color=(255, 64, 52), width=18, head=40)
    if t > V(10.55):
        bx, by = cam.fwd(*wpt("BELGRADE")); q = prog(t, V(10.55), V(10.55) + 0.9)
        for k in range(3): M.ring(img, (bx, by), 20 + (q*1.3 - k*0.18)*300, (255, 90, 60), width=8, alpha=(1 - q)*(1 if q*1.3 - k*0.18 > 0 else 0))
        stamp_at(img, WAR, bx + 260, by + 60, t, V(10.55))
    headline(img, t, V(10.6), None, "AUSTRIA-HUNGARY DECLARES WAR ON SERBIA", y=980, accent=COL[AH])
    out = X.cam2d(img, shake=X.shake_at(t, S3_HITS, 22))
    if t > V(10.55): out = X.flash(out, 0.5*(1 - prog(t, V(10.55), V(10.55) + 0.3)), (255, 230, 200))
    return out

# ------------------------------------------------------------------ S4 CALENDAR (12.1 - 15.9)
import datetime as dt
def cal_page(d):
    pg = X.paper_card(560, 660, tint=(246, 240, 228), r=16); dr = ImageDraw.Draw(pg)
    dr.rounded_rectangle([0, 0, 559, 150], 16, fill=(196, 30, 36)); dr.rectangle([0, 120, 559, 150], fill=(196, 30, 36))
    dr.text((280, 76), d.strftime("%B %Y").upper(), font=font("BebasNeue-Regular.ttf", 92), fill="white", anchor="mm")
    dr.text((280, 380), str(d.day), font=font("BebasNeue-Regular.ttf", 400), fill=(30, 22, 18), anchor="mm")
    dr.text((280, 600), d.strftime("%A").upper(), font=font("Oswald-Variable.ttf", 50), fill=(120, 30, 30), anchor="mm")
    for x in (120, 440): dr.ellipse([x - 16, -10, x + 16, 22], fill=(60, 50, 44))
    return pg
D_JUL, D_JUN = dt.date(1914, 7, 28), dt.date(1914, 6, 28)
_pages = {}
def page(d):
    if d not in _pages: _pages[d] = cal_page(d)
    return _pages[d]
S4_HITS = [(12.42, 0.5)]
def s4(t):
    img = X.stage(t, inner=(14, 104, 122), outer=(2, 16, 24), smoke_col=(90, 200, 210), smoke_amt=0.3, cx=0.45, seed=8)
    p_drop = prog(t, 12.1, 12.42); y = -500 + (560 + 500)*ease_back(p_drop, 1.2) if p_drop < 1 else 560
    fp = prog(t, V(14.14), V(15.1))
    if fp <= 0:
        put(img, page(D_JUL), 820, y, shadow=0.6, sh_blur=20, rot=-2)
    else:
        n = 30; k = min(n, int(fp*n)); frac = fp*n - k
        cur = D_JUL - dt.timedelta(days=k); nxt = D_JUL - dt.timedelta(days=min(n, k + 1))
        put(img, page(nxt if k < n else cur), 820, 560, shadow=0.6, sh_blur=20, rot=-2)
        if k < n:  # current page tearing upward
            pg = page(cur); sh = max(10, int(pg.height*(1 - frac)))
            fl = pg.resize((pg.width, sh)); fl = Image.fromarray((np.asarray(fl).astype(np.float32)*np.array([1 - .45*frac]*3 + [1])).astype(np.uint8))
            put(img, fl, 820, 560 - pg.height/2 + sh/2, rot=-2, shadow=0.5)
    # right-side context
    if t > V(12.92) and fp < 0.05:
        put(img, text_layer("THE FIRST DECLARATION OF WAR", "BebasNeue-Regular.ttf", 64, fill=(255, 214, 120)), 1460, 430, alpha=prog(t, V(12.92), V(13.2)), shadow=.5)
        put(img, text_layer("Austria-Hungary declares war on Serbia", "Oswald-Variable.ttf", 44, fill=(240, 240, 236)), 1460, 510, alpha=prog(t, V(13.0), V(13.3)), shadow=.5)
    if fp > 0:
        put(img, text_layer("EXACTLY ONE MONTH EARLIER", "BebasNeue-Regular.ttf", 70, fill=(255, 214, 120)), 1470, 450, alpha=prog(t, V(14.3), V(14.6)), shadow=.5)
        days = int(min(30, fp*30))
        put(img, text_layer(f"−{days} DAYS", "BebasNeue-Regular.ttf", 140, fill=(255, 255, 255), stroke=3, stroke_fill=(20, 10, 10)), 1470, 590, shadow=.5)
    X.dust(img, t, seed=14, color=(220, 240, 255))
    z = 1.0 + 0.08*ease_io(prog(t, 12.1, 15.9))
    return X.cam2d(img, z=z, cx=0.48, rot=1.2 - 2.0*prog(t, 12.1, 15.9), shake=X.shake_at(t, S4_HITS, 16))

# ------------------------------------------------------------------ S5 ARCHDUKE (15.9 - 18.6)
CROWN = X.icon("crown", 230, col=(236, 196, 96), acc=(200, 30, 40))
ASSASS = X.stamp("ASSASSINATED", 120, rot=-7)
S5_HITS = [(V(17.6), 1.2)]
def s5(t):
    shot = t >= V(17.6)
    img = X.stage(t, inner=(140, 24, 38) if not shot else (160, 14, 14), outer=(16, 4, 10), smoke_col=(230, 150, 90), smoke_amt=0.3, seed=10)
    put(img, CROWN, W/2, 250, alpha=prog(t, 15.95, 16.3), scale=0.9 + 0.1*ease_out(prog(t, 15.95, 16.4)), shadow=.6)
    nm = text_layer("ARCHDUKE FRANZ FERDINAND", "PlayfairDisplay-Variable.ttf", 92, fill=(250, 238, 214))
    put(img, X.gradient_fill(nm, (255, 240, 210), (226, 184, 110)), W/2, 470, alpha=prog(t, V(15.36), V(15.7)), shadow=.6)
    put(img, text_layer("HEIR TO THE AUSTRO-HUNGARIAN THRONE", "Oswald-Variable.ttf", 38, fill=(255, 206, 96)), W/2, 560, alpha=prog(t, V(15.9), V(16.2)), shadow=.5)
    put(img, text_layer("& SOPHIE, DUCHESS OF HOHENBERG", "PlayfairDisplay-Variable.ttf", 64, fill=(240, 226, 204)), W/2, 680, alpha=prog(t, V(17.0), V(17.25)), shadow=.6)
    if shot:
        # bullet crack on the 'glass' + stamp
        cr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cr); cx_, cy_ = 1240, 330
        rng = np.random.default_rng(3)
        for k in range(14):
            a = rng.random()*6.28; L = 120 + rng.random()*380; pts = [(cx_, cy_)]
            for s in range(5):
                pts.append((pts[-1][0] + math.cos(a + rng.normal(0, .25))*L/5, pts[-1][1] + math.sin(a + rng.normal(0, .25))*L/5))
            d.line(pts, fill=(255, 255, 255, 200), width=3)
        d.ellipse([cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18], fill=(10, 6, 6, 255), outline=(255, 255, 255, 220), width=4)
        img.alpha_composite(cr)
        stamp_at(img, ASSASS, W/2, 870, t, V(17.62))
    X.dust(img, t, seed=16)
    z = 1.0 + 0.07*ease_io(prog(t, 15.9, 18.6))
    out = X.cam2d(img, z=z, rot=-0.8 + 1.4*prog(t, 15.9, 18.6), shake=X.shake_at(t, S5_HITS, 30))
    if shot: out = X.flash(out, 0.9*(1 - prog(t, V(17.6), V(17.6) + 0.18)))
    return out

# ------------------------------------------------------------------ S6-S10 one continuous map shot (18.6 - 35.5)
CAMK = [
    (18.6, cam_at(17.0, 45.8, 0.95, 24, -2), ease_out),
    (19.7, cam_at(18.4, 44.3, 2.2, 36, 0), ease_out),        # Sarajevo
    (20.2, cam_at(18.3, 44.4, 2.25, 36, 0.5), ease_io),
    (21.3, cam_at(13.0, 50.5, 0.74, 29, 0), ease_io),        # pull out, Germany
    (22.4, cam_at(22.5, 53.5, 0.62, 28, 1.5), ease_io),      # pan east to Russia
    (23.05, cam_at(23.5, 53.6, 0.63, 28, 1.6), ease_io),
    (23.55, cam_at(6.5, 49.2, 0.78, 28, -1.0), ease_io),     # whip west to France
    (24.3, cam_at(6.3, 49.4, 0.82, 29, -1.0), ease_io),
    (24.95, cam_at(5.4, 50.75, 2.6, 38, 2.0), ease_io),      # dive to Belgium
    (27.3, cam_at(5.3, 50.8, 2.75, 38, 1.0), ease_io),
    (28.2, cam_at(1.2, 51.7, 1.15, 30, 0), ease_io),         # rise over the Channel (night)
    (30.3, cam_at(2.8, 51.5, 1.05, 30, 0), ease_io),
    (31.6, cam_at(15.5, 50.3, 0.50, 24, 0), ease_io),        # wide Europe
    (35.5, cam_at(16.0, 50.0, 0.47, 23, 0), ease_io),
]
GER_T, RU_T, FR_T = V(21.0), V(22.22), V(22.98)
BE_T, UK_T = 24.3, V(26.9)
MAP_HITS = [(V(22.22), .6), (V(22.98), .6), (V(26.2), .9), (V(28.62), .7)]
NEUTRAL = text_layer("NEUTRAL", "BebasNeue-Regular.ttf", 64, fill=(20, 20, 24))
def neutral_badge():
    w, h = NEUTRAL.width + 40, NEUTRAL.height + 10
    b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle([0, 0, w-1, h-1], 12, fill=(250, 248, 240, 245), outline=(20, 20, 24, 255), width=4)
    b.alpha_composite(NEUTRAL, (20, 5)); return b
NB = neutral_badge()
SCHLIEFFEN = [((6.9, 51.3), (3.3, 50.75), 0.10), ((6.6, 50.55), (3.6, 49.85), 0.12), ((6.4, 49.85), (4.3, 49.25), 0.10)]
COUNTER_PANEL = None

def fills_at(t):
    f = {AH: (COL[AH], 1), RS: (COL[RS], 1)}
    if t > GER_T: f[DE] = (COL[DE], ease_io(prog(t, GER_T, GER_T + .3)))
    if t > RU_T: f[RU] = (COL[RU], ease_io(prog(t, RU_T, RU_T + .3)))
    if t > FR_T: f[FR] = (COL[FR], ease_io(prog(t, FR_T, FR_T + .3)))
    if t > BE_T: f[BE] = (COL[BE], ease_io(prog(t, BE_T, BE_T + .3)))
    if t > UK_T: f[UK] = (COL[UK], ease_io(prog(t, UK_T, UK_T + .4)))
    if V(26.2) < t < V(26.2) + 0.35: f[BE] = ((255, 246, 210), 1)   # Belgium hit (flash)
    return f

def smap(t):
    cam = keys_cam(t, CAMK)
    fills = fills_at(t)
    night = 0.72*ease_io(prog(t, 27.2, 27.9))*(1 - ease_io(prog(t, 30.3, 31.1)))
    lifts = {}
    lifts[AH] = 6 if t < 21 else 4
    if t > GER_T: lifts[DE] = 4 + 10*ease_back(prog(t, GER_T, GER_T + .45))
    if t > BE_T: lifts[BE] = 8*ease_out(prog(t, BE_T, BE_T + .4))
    if t > UK_T: lifts[UK] = 12*ease_back(prog(t, UK_T, UK_T + .5))
    # ring wave lifts (37 days section)
    ring_r = None
    if t > V(32.08):
        ring_r = 1900*ease_io(prog(t, V(32.08), V(34.3)))
        sc = P(*CITY["BELGRADE"])
        for nm, cxy in [(RS, (21, 44)), (AH, (17, 47.5)), (DE, (10.5, 51)), (RU, (30, 55)), (FR, (2.5, 47)), (BE, (4.6, 50.6)), (UK, (-1.5, 53))]:
            dd = math.dist(sc, P(*cxy)); lifts[nm] = max(lifts.get(nm, 0), 14*clamp((ring_r - dd)/300) * (1 - 0.5*prog(t, V(34.3), 35.5)))
    img = map_frame(cam, fills, lifts, night=night)
    cp = keys_cam(t - 1/FPS, CAMK); px, py = cp.fwd(cam.cx, cam.cy); vx = W/2 - px
    amt = clamp((abs(vx) - 25)/150)
    if amt > 0.02: img = X.whip(img, amt*0.8, 1 if vx > 0 else -1).convert("RGBA")
    ov = img
    # ---- S6 Sarajevo
    if t < 21.4:
        a = prog(t, V(18.3), V(18.6)) * (1 - prog(t, 20.6, 21.2))
        city(ov, cam, "SARAJEVO", alpha=a, color=(255, 70, 60), pulse=(t*0.9) % 1, size=52, side="l", sub="BOSNIA — RULED BY AUSTRIA-HUNGARY")
        headline(ov, t, 18.8, "28 JUNE 1914", "THE ASSASSINATION IN SARAJEVO", t_out=21.0, accent=(214, 40, 40))
    # ---- S7 Germany / Russia / France
    if 20.6 < t < 24.6:
        map_label(ov, cam, AH, alpha=prog(t, 20.6, 21.0)*(1 - prog(t, 22.0, 22.4)), size=40, lift=4)
        map_label(ov, cam, RS, alpha=prog(t, 20.6, 21.0)*(1 - prog(t, 22.0, 22.4)), size=36)
    if t > GER_T and t < 27.4:
        map_label(ov, cam, DE, alpha=prog(t, GER_T, GER_T + .3), lift=lifts.get(DE, 0))
    p = prog(t, V(21.32), V(22.15))
    if p > 0 and t < 24.4:
        M.draw_arrow(ov, M.arc_points(cam, wpt("BERLIN"), wpt("ST PETERSBURG"), 0.3, t1=ease_io(p)), color=(255, 64, 52), width=18, head=40, alpha=1 - prog(t, 23.6, 24.2))
    if t > RU_T and t < 24.4: map_label(ov, cam, RU, alpha=prog(t, RU_T, RU_T + .3)*(1 - prog(t, 23.6, 24.2)))
    p = prog(t, V(22.98), V(23.5))
    if p > 0 and t < 24.6:
        M.draw_arrow(ov, M.arc_points(cam, wpt("BERLIN"), wpt("PARIS"), 0.3, t1=ease_io(p)), color=(255, 64, 52), width=18, head=40, alpha=1 - prog(t, 24.2, 24.6))
    if t > FR_T and t < 25.0: map_label(ov, cam, FR, alpha=prog(t, FR_T, FR_T + .3)*(1 - prog(t, 24.4, 24.8)))
    headline(ov, t, GER_T + 0.15, "1 AUGUST", "GERMANY DECLARES WAR ON RUSSIA", t_out=FR_T, accent=COL[DE])
    headline(ov, t, FR_T, "3 AUGUST", "GERMANY DECLARES WAR ON FRANCE", t_out=24.4, accent=COL[DE])
    # ---- S8 Belgium
    if 24.3 < t < 27.6:
        map_label(ov, cam, BE, alpha=prog(t, 24.6, 24.9), lift=lifts.get(BE, 0), size=60)
        bx, by = cam.fwd(*P(4.6, 50.25)); by -= lifts.get(BE, 0) - 70
        cr = V(26.2)
        if t < cr: put(ov, NB, bx, by, alpha=prog(t, 24.7, 25.0), shadow=.5)
        else:
            q = prog(t, cr, cr + 0.9); hw = NB.width//2
            L_ = NB.crop((0, 0, hw, NB.height)); R_ = NB.crop((hw, 0, NB.width, NB.height))
            put(ov, L_, bx - hw/2 - q*60, by + q*q*220, alpha=1 - q, rot=q*25, shadow=.4)
            put(ov, R_, bx + hw/2 + q*60, by + q*q*240, alpha=1 - q, rot=-q*30, shadow=.4)
        for k, (a_, b_, bend) in enumerate(SCHLIEFFEN):
            p = prog(t, V(25.04) + k*0.15, V(25.04) + k*0.15 + 0.85)
            if p > 0: M.draw_arrow(ov, M.arc_points(cam, P(*a_), P(*b_), bend, t1=ease_io(p)), color=(150, 8, 20), width=26, head=56, outline=(255, 240, 220), alpha=1 - prog(t, 27.2, 27.6))
        city(ov, cam, "LIÈGE", alpha=prog(t, 25.2, 25.5)*(1 - prog(t, 27.2, 27.5)), size=34, sub="FIRST FORTRESS ATTACKED")
    headline(ov, t, V(24.0), "4 AUGUST 1914", "GERMAN FORCES INVADE NEUTRAL BELGIUM", t_out=27.3, accent=COL[DE])
    # ---- S9 Britain at night
    if t > 27.2:
        if night > 0.05:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(gl)
            for nm in ["LONDON", "PARIS", "BRUSSELS", "BERLIN"]:
                x, y = cam.fwd(*wpt(nm))
                for r_, a_ in [(30, 40), (14, 120), (6, 255)]: d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(255, 210, 120, int(a_*night)))
            ov.alpha_composite(gl.filter(ImageFilter.GaussianBlur(3)))
        if t < 30.6: map_label(ov, cam, UK, alpha=prog(t, UK_T, UK_T + .3)*(1 - prog(t, 30.1, 30.5)), lift=lifts.get(UK, 0), size=66)
        p = prog(t, V(27.76), V(28.6))
        if p > 0 and t < 30.8:
            M.draw_arrow(ov, M.arc_points(cam, wpt("LONDON"), wpt("BERLIN"), 0.28, t1=ease_io(p)), color=(196, 150, 255), width=18, head=40, alpha=1 - prog(t, 30.2, 30.7))
        headline(ov, t, V(27.6), "4 AUGUST · 11 PM", "BRITAIN DECLARES WAR ON GERMANY", t_out=30.3, accent=COL[UK])
    # ---- S10 37 days
    if t > 30.3:
        cp = prog(t, V(29.86), V(30.55)); n = int(round(37*ease_out(cp)))
        a = prog(t, 30.3, 30.5)*(1 - prog(t, 35.2, 35.5))
        panel = Image.new("RGBA", (470, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(panel)
        d.rounded_rectangle([0, 0, 469, 329], 20, fill=(12, 10, 14, 200)); d.rectangle([0, 0, 469, 10], fill=(214, 40, 40))
        num = X.gradient_fill(text_layer(str(n), "BebasNeue-Regular.ttf", 210, fill="white"), (255, 226, 130), (230, 120, 40))
        panel.alpha_composite(num, (40, 10)); d.text((250, 70), "DAYS", font=font("BebasNeue-Regular.ttf", 96), fill=(255, 255, 255))
        d.text((235, 290), "28 JUNE  –  4 AUGUST 1914", font=font("Oswald-Variable.ttf", 32), fill=(255, 220, 170), anchor="mm")
        put(ov, panel, 300, 250, alpha=a, shadow=.6)
        if ring_r is not None and ring_r < 1890:
            cxy = P(*CITY["BELGRADE"]); q = prog(t, V(32.08), V(34.3))
            for k in range(3):
                rr = ring_r - k*120
                if rr > 10:
                    M.line_blend(ov, world_circle(cam, cxy, rr), (255, 120, 60, int(255*(1 - q)*(1 - k*0.3))), 8 - k*2)
        if t > V(32.5): legend(ov, t, V(32.5), a)
    return ov

def legend(ov, t, t0, a):
    p = ease_out(prog(t, t0, t0 + .4))*a
    if p <= 0: return
    rows = [([COL[DE], COL[AH]], "CENTRAL POWERS", "Germany · Austria-Hungary"),
            ([COL[FR], COL[RU], COL[UK], COL[RS]], "ENTENTE & ALLIES", "France · Russia · Britain · Serbia"),
            ([COL[BE]], "INVADED NEUTRAL", "Belgium"),
            ([(214, 198, 160)], "STILL NEUTRAL", "Aug 1914")]
    pw, ph = 600, 60 + len(rows)*82
    pn = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(pn)
    d.rounded_rectangle([0, 0, pw-1, ph-1], 20, fill=(12, 10, 14, 205))
    d.text((30, 18), "AUGUST 1914", font=font("BebasNeue-Regular.ttf", 40), fill=(255, 206, 96))
    for i, (cols, title, sub) in enumerate(rows):
        y = 70 + i*82
        for k, c in enumerate(cols): d.rounded_rectangle([30 + k*30, y + 8, 30 + k*30 + 26, y + 56], 6, fill=c, outline=(255, 255, 255), width=2)
        d.text((170, y), title, font=font("BebasNeue-Regular.ttf", 44), fill="white")
        d.text((170, y + 44), sub, font=font("Oswald-Variable.ttf", 24), fill=(220, 214, 200))
    put(ov, pn, W - pw/2 - 50 + (1 - p)*120, H - ph/2 - 50, alpha=p, shadow=.6)

# ------------------------------------------------------------------ S11 CHAIN (35.5 - 38.8)
CHAIN_CODES = ["AH", "RS", "RU", "DE", "FR", "UK"]; CHAIN_NAMES = ["AUSTRIA-HUNGARY", "SERBIA", "RUSSIA", "GERMANY", "FRANCE", "BRITAIN"]
MEDS = [X.medallion(c, 92) for c in CHAIN_CODES]
MX = [960 + (i - 2.5)*310 for i in range(6)]; MY = 600
def link_img(vertical):
    w, h = (86, 46) if not vertical else (86, 18)
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w + 3, h + 3], h//2, outline=(196, 200, 210, 255), width=11 if not vertical else 8)
    d.rounded_rectangle([7, 6, w, h//2], h//4 + 1, outline=(250, 250, 255, 160), width=3)
    return im
LK = [link_img(False), link_img(True)]
BREAK_T = V(37.12)
rngc = np.random.default_rng(21)
LINKS = []
for i in range(5):
    for k in range(3):
        x = MX[i] + 100 + (k + 0.5)*(MX[i+1] - MX[i] - 200)/3
        LINKS.append((x, k % 2, rngc.normal(0, 520), -rngc.random()*700 - 200, rngc.normal(0, 720)))
S11_HITS = [(BREAK_T, 1.2)]
def s11(t):
    img = X.stage(t, inner=(36, 76, 150), outer=(4, 10, 24), smoke_col=(110, 160, 240), smoke_amt=0.3, seed=18)
    words = [("NOT", V(35.06), (255, 70, 60)), ("ONE", V(35.5), (255, 255, 255)), ("AUTOMATIC", V(35.76), (255, 255, 255)), ("CHAIN", V(36.12), (255, 255, 255))]
    if t < V(37.4):
        x = W/2 - 520
        layers = [text_layer(w, "BebasNeue-Regular.ttf", 110, fill=c) for w, _, c in words]
        tot = sum(l.width for l in layers) - 0; x = W/2 - tot/2
        for (w, tw, c), l in zip(words, layers):
            p = prog(t, tw, tw + .2)
            if p > 0: put(img, l, x + l.width/2, 230 + (1 - ease_out(p))*40, alpha=p*(1 - prog(t, BREAK_T, BREAK_T + .3)), shadow=.5)
            x += l.width
    dim = 1 - 0.55*prog(t, V(37.4), V(37.4) + .3)
    # chain
    if t < BREAK_T:
        for j, (x, vert, *_rest) in enumerate(LINKS):
            p = prog(t, 35.9 + j*0.045, 36.1 + j*0.045)
            if p > 0: put(img, LK[vert], x, MY, alpha=p, shadow=.6, sh_blur=6)
    else:
        dtb = t - BREAK_T
        for x, vert, vx, vy, vr in LINKS:
            put(img, LK[vert], x + vx*dtb, MY + vy*dtb + 1400*dtb*dtb, rot=vr*dtb, alpha=clamp(1 - dtb*1.2), shadow=.5, sh_blur=6)
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); rs = np.random.default_rng(5)
        for k in range(80):
            i = k % 5; x0 = (MX[i] + MX[i+1])/2; a = rs.random()*6.28; v = 300 + rs.random()*900
            x = x0 + math.cos(a)*v*dtb; y = MY + math.sin(a)*v*dtb + 600*dtb*dtb
            if dtb < 0.7: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 220, 140, int(255*(1 - dtb/0.7))))
        img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1)))
    for i in range(6):
        p = prog(t, 35.5 + i*0.06, 35.8 + i*0.06)
        if p > 0:
            put(img, MEDS[i], MX[i], MY, alpha=p*dim, scale=0.6 + 0.4*ease_back(p), shadow=.6)
            put(img, text_layer(CHAIN_NAMES[i], "BebasNeue-Regular.ttf", 40, fill=(240, 236, 226)), MX[i], MY + 135, alpha=p*dim, shadow=.5)
    if t > V(37.12):
        put(img, text_layer("BUT THROUGH", "Oswald-Variable.ttf", 50, fill=(240, 236, 226)), W/2, 330, alpha=prog(t, V(37.12), V(37.3)), shadow=.5)
    if t > V(37.4):
        p = prog(t, V(37.4), V(37.4) + .16)
        ch = X.gradient_fill(text_layer("CHOICES", "BebasNeue-Regular.ttf", 280, fill="white", stroke=4, stroke_fill=(60, 30, 0)))
        put(img, ch, W/2, 560, scale=1.8 - 0.8*ease_out(p), alpha=min(1, p*3), shadow=.7)
    X.dust(img, t, seed=20, color=(220, 230, 255))
    z = 1.0 + 0.06*ease_io(prog(t, 35.5, 38.8))
    out = X.cam2d(img, z=z, rot=0.6 - 1.0*prog(t, 35.5, 38.8), shake=X.shake_at(t, S11_HITS + [(V(37.4), .6)], 26))
    if t > BREAK_T: out = X.flash(out, 0.5*(1 - prog(t, BREAK_T, BREAK_T + .2)))
    return out

# ------------------------------------------------------------------ S12 FOUR CHOICES (38.8 - 43.8)
CHOICES = [("scroll", "ULTIMATUM", "23 July · Vienna to Belgrade", COL[AH], V(38.42)),
           ("soldiers", "MOBILIZATION", "Russia 30 July · Germany 1 Aug", COL[RU], V(39.36)),
           ("plan", "WAR PLANS", "Germany's plan: strike west first", COL[DE], V(40.74)),
           ("border", "CROSSING BORDERS", "Into Belgium · 4 August", (214, 160, 20), V(41.5))]
def choice_card(kind, title, sub, col):
    w, h = 390, 520; c = X.paper_card(w, h, tint=(242, 232, 210)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, 280], 18, fill=col); d.rectangle([0, 250, w - 1, 280], fill=col)
    c.alpha_composite(X.icon(kind, 220, col=(255, 248, 232), acc=(30, 24, 20)), ((w - 220)//2, 30))
    ft = font("BebasNeue-Regular.ttf", 66 if len(title) < 14 else 54)
    d.text((w/2, 340), title, font=ft, fill=(30, 22, 18), anchor="mm")
    for k, ln in enumerate(X.wrap(sub, "Oswald-Variable.ttf", 30, w - 50)):
        d.text((w/2, 410 + k*40), ln, font=font("Oswald-Variable.ttf", 30), fill=(90, 60, 40), anchor="mm")
    return c
CC = [choice_card(k, ti, s, c) for k, ti, s, c, _ in CHOICES]
CCX = [960 + (i - 1.5)*440 for i in range(4)]
def s12(t):
    img = X.stage(t, inner=(128, 72, 20), outer=(18, 9, 2), smoke_col=(250, 170, 60), smoke_amt=0.32, seed=22)
    put(img, text_layer("THE CHOICES THAT SPREAD THE WAR", "BebasNeue-Regular.ttf", 76, fill=(255, 214, 120)), W/2, 175, alpha=prog(t, 38.8, 39.1), shadow=.5)
    active = -1
    for i, (_, _, _, _, ti) in enumerate(CHOICES):
        if t >= ti - 0.05: active = i
    for i, (_, _, _, col, ti) in enumerate(CHOICES):
        p = prog(t, ti - 0.05, ti + 0.2)
        if p <= 0: continue
        e = ease_out(p); rot = (1 - e)*(10 if i % 2 else -10) + (-1.5 if i % 2 else 1.5)
        cd = CC[i]
        if i != active and active >= 0:
            cd = cd.copy(); cd = Image.fromarray((np.asarray(cd).astype(np.float32)*np.array([.78, .78, .78, 1])).astype(np.uint8))
        if i == active:
            gl = Image.new("RGBA", (cd.width + 80, cd.height + 80), (0, 0, 0, 0))
            ImageDraw.Draw(gl).rounded_rectangle([20, 20, cd.width + 60, cd.height + 60], 30, fill=(*col, 140))
            put(img, gl.filter(ImageFilter.GaussianBlur(22)), CCX[i], 600, alpha=p, shadow=0)
        put(img, cd, CCX[i], 600 - (1 - e)*320, scale=1.25 - 0.25*e, rot=rot, alpha=min(1, p*2), shadow=.65, sh_blur=16)
    X.dust(img, t, seed=24)
    tx = CCX[max(0, active)] / W if active >= 0 else 0.5
    # camera follows the active card, then reveals all four
    follow = 1 - ease_io(prog(t, V(41.95), V(42.5)))
    cx = 0.5 + (tx - 0.5)*0.55*follow
    z = 1.0 + 0.11*follow*ease_io(prog(t, 38.8, 39.3))
    hits = [(ti + 0.12, .45) for *_, ti in CHOICES]
    return X.cam2d(img, z=z, cx=cx, rot=0.4 - 0.8*prog(t, 38.8, 43.8), shake=X.shake_at(t, hits, 14))

# ------------------------------------------------------------------ S13 FINALE (43.8 - 51.0)
PATH = ["SARAJEVO", "VIENNA", "ST PETERSBURG", "BERLIN", "BRUSSELS", "LONDON"]
PATH_TXT = ["ASSASSINATION", "ULTIMATUM", "MOBILIZATION", "WAR DECLARATIONS", "INVASION", "BRITAIN JOINS"]
PATH_LBL = [(32, 10, "lm"), (-32, 0, "rm"), (32, 0, "lm"), (32, -12, "lm"), (0, 34, "mt"), (-32, 0, "rm")]
TITLE = X.gradient_fill(text_layer("WORLD WAR I", "BebasNeue-Regular.ttf", 250, fill="white", stroke=5, stroke_fill=(50, 20, 0)), (255, 232, 150), (220, 100, 30))
def s13(t):
    cam = keys_cam(t, [(43.8, cam_at(15.0, 50.5, 0.56, 28, -1), ease_out), (51.0, cam_at(16.5, 50.0, 0.47, 21, 1), ease_io)])
    fills = {k: (c, 1) for k, c in COL.items()}
    lifts = {DE: 8, AH: 8, RS: 9, RU: 4, FR: 6, UK: 6, BE: 7}
    img = map_frame(cam, fills, lifts)
    ov = img
    if t < V(45.2):
        q = text_layer("SO WHAT CHANGED AT ", "BebasNeue-Regular.ttf", 92, fill=(255, 255, 255))
        q2 = text_layer("EACH STEP?", "BebasNeue-Regular.ttf", 92, fill=(255, 206, 96))
        a = prog(t, V(43.4), V(43.7))*(1 - prog(t, V(44.9), V(45.2)))
        bw = q.width + q2.width + 40
        bar = Image.new("RGBA", (bw, 130), (0, 0, 0, 0)); ImageDraw.Draw(bar).rounded_rectangle([0, 0, bw - 1, 129], 18, fill=(12, 10, 14, 205))
        bar.alpha_composite(q, (20, 4)); bar.alpha_composite(q2, (20 + q.width - 10, 4))
        put(ov, bar, W/2, 130, alpha=a, shadow=.6)
    # path of decisions
    p = prog(t, V(45.16), V(46.4))
    if p > 0:
        pts = []
        for a_, b_ in zip(PATH, PATH[1:]):
            A, B = wpt(a_), wpt(b_)
            for s in np.linspace(0, 1, 20): pts.append((A[0] + (B[0] - A[0])*s, A[1] + (B[1] - A[1])*s))
        n = max(2, int(len(pts)*p)); sx, sy = cam.fwd(np.array([q[0] for q in pts[:n]]), np.array([q[1] for q in pts[:n]]))
        fade = 1 - prog(t, V(47.9), V(48.3))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line(list(zip(sx, sy)), fill=(255, 214, 110, int(255*fade)), width=7, joint="curve")
        g = lay.filter(ImageFilter.GaussianBlur(8)); ov.alpha_composite(g); ov.alpha_composite(lay)
        bl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(bl)
        for k, nm in enumerate(PATH):
            if p*(len(PATH) - 1) >= k - 0.01:
                x, y = cam.fwd(*wpt(nm))
                d2.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(20, 14, 10, 235), outline=(255, 214, 110, 255), width=4)
                d2.text((x, y), str(k + 1), font=font("BebasNeue-Regular.ttf", 36), fill=(255, 230, 160), anchor="mm")
                lx, ly, anc = PATH_LBL[k]
                d2.text((x + lx, y + ly), PATH_TXT[k], font=font("BebasNeue-Regular.ttf", 36), fill=(255, 248, 230), anchor=anc, stroke_width=4, stroke_fill=(16, 10, 8))
        if fade < 1: bl.putalpha(bl.getchannel("A").point(lambda v: int(v*fade)))
        ov.alpha_composite(bl)
    # regional -> world
    if t > V(46.52):
        r = 210 + 2200*ease_io(prog(t, V(47.4), V(48.3)))
        a = prog(t, V(46.52), V(46.8))*(1 - prog(t, V(48.0), V(48.5)))
        c = P(19.5, 44.5)
        if a > 0: M.line_blend(ov, world_circle(cam, c, r), (255, 90, 60, int(255*a)), 8)
        x, y = cam.fwd(c[0], c[1] + r)
        if r < 600: M.label(ov, "A REGIONAL CRISIS", (x, y + 40), size=54, color=(255, 200, 170), alpha=a)
    if t > V(48.0):
        p = prog(t, V(48.0), V(48.0) + .2)
        dark = Image.new("RGBA", (W, H), (6, 4, 4, int(150*ease_io(prog(t, V(48.0), V(48.0) + .5))))); ov.alpha_composite(dark)
        sm = X.stage(t, inner=(0, 0, 0), outer=(0, 0, 0), smoke_col=(255, 200, 150), smoke_amt=0.25, seed=30)
        sm.putalpha(Image.fromarray((np.asarray(sm.convert("L")).astype(np.float32)*1.0).astype(np.uint8))); ov.alpha_composite(sm)
        put(ov, text_layer("THE JULY CRISIS  ·  1914", "Oswald-Variable.ttf", 50, fill=(255, 238, 214), track=4), W/2, 380, alpha=prog(t, V(48.2), V(48.6)), shadow=.6)
        put(ov, TITLE, W/2, 560, scale=1.6 - 0.6*ease_out(p), alpha=min(1, p*3), shadow=.8, sh_blur=20)
        put(ov, text_layer("A regional crisis became a world war", "PlayfairDisplay-Variable.ttf", 46, fill=(240, 228, 206)), W/2, 740, alpha=prog(t, V(48.6), V(49.1)), shadow=.6)
    out = X.cam2d(ov, z=1 + 0.04*prog(t, V(48.0), 51), shake=X.shake_at(t, [(V(48.0), 1.0)], 20))
    if t > V(48.0): out = X.flash(out, 0.6*(1 - prog(t, V(48.0), V(48.0) + .25)))
    if t > 50.3: out = Image.blend(out.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), prog(t, 50.3, 51.0)).convert("RGBA")
    return out

# ------------------------------------------------------------------ master timeline
SCENES = [(0.0, 4.6, s1), (4.6, 9.9, s2), (9.9, 12.1, s3), (12.1, 15.9, s4), (15.9, 18.6, s5), (18.6, 35.5, smap),
          (35.5, 38.8, s11), (38.8, 43.8, s12), (43.8, 51.0, s13)]
WHIPS = {12.1: 1, 15.9: -1, 35.5: 1, 38.8: -1}
FLASHES = {9.9: 0.7, 18.6: 0.5, 43.8: 0.35}
def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b: img = fn(t); break
    else: img = SCENES[-1][2](DUR - 0.01)
    img = img.convert("RGB")
    for c, dr in WHIPS.items():
        dd = abs(t - c)
        if dd < 0.14: img = X.whip(img, (1 - dd/0.14)**1.5, dr)
    for c, a in FLASHES.items():
        if 0 <= t - c < 0.2: img = X.flash(img, a*(1 - (t - c)/0.2))
    # map whip during fast camera moves
    return X.finish(img, t, grain=5.5)

def render():
    dst = os.path.join(BUILD, "frames"); os.makedirs(dst, exist_ok=True)
    n = int(round(DUR*FPS))
    for i in range(n):
        fp = f"{dst}/f{i:05d}.jpg"
        if os.path.exists(fp): continue
        frame(i/FPS).save(fp + ".tmp.jpg", quality=93); os.replace(fp + ".tmp.jpg", fp)
        if i % 30 == 0: print("frame", i, "/", n, flush=True)
    print("FRAMES DONE", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for s in sys.argv[2:]:
            frame(float(s)).save(f"{BUILD}/prev_{float(s):05.2f}.jpg", quality=88)
    elif sys.argv[1] == "render":
        render()
