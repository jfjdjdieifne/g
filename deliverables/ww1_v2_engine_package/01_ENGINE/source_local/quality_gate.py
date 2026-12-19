#!/usr/bin/env python3
"""quality_gate.py — automatic rejection of "PowerPoint-looking" explainer videos.
usage: python3 quality_gate.py video.mp4 [more.mp4 ...]   -> prints table + writes <video>.gate.json
Checks (thresholds from EXPLAINER_VISUAL_SYSTEM.md §1):
  vivid_ratio (pixels with chroma>70 AND luma>60)                      mean >= 0.25
  hue_families (12 hue bins holding >=3% of vivid pixels, whole video) >= 4
  (colorfulness & HSV saturation are reported only — dark navy fools them)
  flat-background ratio (8x8 blocks with luma std < 2.5 at 480x270)   mean <= 0.35
  longest static window (mean |Δ| between 2fps samples < 1.2)          <= 4.0 s
  visual events per 10 s (hue+luma histogram jump > 0.12)             >= 4
"""
import sys, json, subprocess, numpy as np
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
TH = dict(vivid_min=0.25, hue_families_min=4, flat_max=0.35, static_max=4.0, events_per10=4.0)
# NOTE: plain colorfulness / HSV saturation are REPORTED but not gated: a dark navy flat
# background scores "saturated" in HSV (v1 WWI got sat 0.60). vivid_ratio requires chroma AND light.
FPS, Wd, Hd = 2, 480, 270

def frames(path):
    p = subprocess.Popen([FF, "-loglevel", "error", "-i", path, "-vf", f"fps={FPS},scale={Wd}:{Hd}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    sz = Wd*Hd*3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(Hd, Wd, 3).astype(np.float32)
    p.wait()

def colorfulness(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    rg = R - G; yb = 0.5*(R + G) - B
    return float(np.sqrt(rg.std()**2 + yb.std()**2) + 0.3*np.sqrt(rg.mean()**2 + yb.mean()**2))

def saturation(a):
    mx = a.max(2); mn = a.min(2)
    return float(np.where(mx > 0, (mx - mn)/np.maximum(mx, 1e-6), 0).mean())

def flat_ratio(a):
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    b = L[:Hd//8*8, :Wd//8*8].reshape(Hd//8, 8, Wd//8, 8).std(axis=(1, 3))
    return float((b < 2.5).mean())

def vivid_ratio(a):
    mx = a.max(2); mn = a.min(2); L = a.mean(2)
    return float(((mx - mn) > 70) & (L > 60)).mean() if False else float((((mx - mn) > 70) & (L > 60)).mean())

def hue_hist(a):
    mx = a.max(2); mn = a.min(2); c = mx - mn; L = a.mean(2)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    h = np.degrees(np.arctan2(np.sqrt(3)*(G - B), 2*R - G - B)) % 360
    m = (c > 50) & (L > 45)
    hist = np.histogram(h[m], bins=12, range=(0, 360))[0].astype(np.float32)
    lum = np.histogram(L, bins=16, range=(0, 255))[0].astype(np.float32)
    return hist, lum, m.mean()

def gate(path):
    C, S, F, D, Vv, HF, HE = [], [], [], [], [], [], []
    prev = None; ph = None; hue_total = np.zeros(12, np.float32)
    for a in frames(path):
        C.append(colorfulness(a)); S.append(saturation(a)); F.append(flat_ratio(a)); Vv.append(vivid_ratio(a))
        D.append(0.0 if prev is None else float(np.abs(a - prev).mean())); prev = a
        hh, lum, vm = hue_hist(a); hue_total += hh
        HF.append(int((hh/(hh.sum() + 1e-6) > 0.04).sum()))
        sig = np.concatenate([hh/(hh.sum() + 1e-6)*vm*2, lum/lum.sum()])
        HE.append(0.0 if ph is None else float(np.abs(sig - ph).sum())); ph = sig
    n = len(C); dur = n/FPS
    C, S, F, D = map(np.array, (C, S, F, D))
    win = np.convolve(C, np.ones(FPS)/FPS, mode="valid") if n >= FPS else C
    HE = np.array(HE)
    run = best = 0
    for d, he in zip(D[1:], HE[1:]):
        run = run + 1 if (d < 1.2 or he < 0.03) else 0; best = max(best, run)
    static_s = best/FPS
    events = int((HE > 0.12).sum()); ev10 = events/dur*10 if dur else 0
    fam = int((hue_total/(hue_total.sum() + 1e-6) > 0.03).sum())
    m = dict(duration_s=round(dur, 2), colorfulness_mean=round(float(C.mean()), 1), colorfulness_worst1s=round(float(win.min()), 1),
             saturation_mean=round(float(S.mean()), 3), vivid_ratio_mean=round(float(np.mean(Vv)), 3), hue_families=fam,
             flat_bg_ratio_mean=round(float(F.mean()), 3),
             longest_static_s=round(static_s, 1), events_per_10s=round(ev10, 1), mean_motion=round(float(D[1:].mean()), 2))
    fails = []
    if m["vivid_ratio_mean"] < TH["vivid_min"]: fails.append("vivid_ratio")
    if m["hue_families"] < TH["hue_families_min"]: fails.append("hue_families")
    if m["flat_bg_ratio_mean"] > TH["flat_max"]: fails.append("flat_bg_ratio")
    if m["longest_static_s"] > TH["static_max"]: fails.append("static_window")
    if m["events_per_10s"] < TH["events_per10"]: fails.append("too_few_events")
    m["verdict"] = "PASS" if not fails else "REJECT"; m["fails"] = fails
    json.dump(m, open(path + ".gate.json", "w"), indent=1)
    return m

if __name__ == "__main__":
    rows = [(p, gate(p)) for p in sys.argv[1:]]
    keys = ["duration_s", "colorfulness_mean", "saturation_mean", "vivid_ratio_mean", "hue_families", "flat_bg_ratio_mean", "longest_static_s", "events_per_10s", "mean_motion", "verdict"]
    print("metric".ljust(24) + "".join(p.split("/")[-1][:28].ljust(30) for p, _ in rows))
    for k in keys: print(k.ljust(24) + "".join(str(m[k]).ljust(30) for _, m in rows))
    for p, m in rows:
        if m["fails"]: print(p.split("/")[-1], "FAILS:", ", ".join(m["fails"]))
