#!/usr/bin/env python3
"""assetforge.anim — REAL geometric animation for the newspaper family (Phase 4).

No fake perspective, no opacity tricks:
  * homography projection (page-space -> canvas) solved per frame,
  * UNFOLD = fold-factor geometry: the folded half's outer edge physically
    expands from the crease line (page-space), crease shading follows,
  * camera interaction = animated perspective quad (tilt/zoom/rotate),
  * narrative reveals = moving highlight band, arc-length circle draw,
    clip-wipe margin note — all real draws/paths on the page before projection,
  * shadow = warped silhouette + blur (real placement under the object).
"""
from __future__ import annotations

import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import materials as MAT

FPS = 24


# ------------------------------------------------------------------ homography
def _H_from_quad(dst_quad, src_w, src_h):
    """Solve 8-DOF H mapping canvas (dst) coords -> source image coords."""
    src = np.array([[0, 0], [src_w, 0], [src_w, src_h], [0, src_h]], np.float64)
    dst = np.array(dst_quad, np.float64)
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A), np.array(b))
    return np.append(h, 1.0).reshape(3, 3)


def warp_quad(img: Image.Image, dst_quad, out_size, band_rows: int = 120) -> Image.Image:
    """Project `img` onto `dst_quad` (TL,TR,BR,BL) of an out_size canvas. True perspective.

    Memory-safe: float32 + horizontal band processing (same math as the unit tests)."""
    W, H = out_size
    src_w, src_h = img.size
    Hm = _H_from_quad(dst_quad, src_w, src_h)
    arr = np.asarray(img, np.float32)
    out = np.zeros((H, W, arr.shape[2]), np.float32)
    q = np.array(dst_quad, np.float64)

    def cross(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    for yb in range(0, H, band_rows):
        ye = min(H, yb + band_rows)
        yy, xx = np.mgrid[yb:ye, 0:W].astype(np.float32)
        den = Hm[2, 0] * xx + Hm[2, 1] * yy + np.float32(Hm[2, 2])
        sx = (Hm[0, 0] * xx + Hm[0, 1] * yy + np.float32(Hm[0, 2])) / den
        sy = (Hm[1, 0] * xx + Hm[1, 1] * yy + np.float32(Hm[1, 2])) / den

        signs = [np.sign(cross((xx, yy), q[i], q[(i + 1) % 4])) for i in range(4)]
        inside = (signs[0] == signs[1]) & (signs[1] == signs[2]) & (signs[2] == signs[3])

        x0 = np.clip(np.floor(sx), 0, src_w - 2).astype(np.int32)
        y0 = np.clip(np.floor(sy), 0, src_h - 2).astype(np.int32)
        fx = np.clip(sx - x0, 0, 1)[..., None]
        fy = np.clip(sy - y0, 0, 1)[..., None]
        c00 = arr[y0, x0]; c01 = arr[y0, x0 + 1]; c10 = arr[y0 + 1, x0]; c11 = arr[y0 + 1, x0 + 1]
        band = c00 * (1 - fx) * (1 - fy) + c01 * fx * (1 - fy) + \
               c10 * (1 - fx) * fy + c11 * fx * fy
        band[~inside] = 0
        out[yb:ye] = band
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def project(pt, Hm):
    x, y = pt
    den = Hm[2, 0] * x + Hm[2, 1] * y + Hm[2, 2]
    return ((Hm[0, 0] * x + Hm[0, 1] * y + Hm[0, 2]) / den,
            (Hm[1, 0] * x + Hm[1, 1] * y + Hm[1, 2]) / den)


def cam_quad(t):
    """Animated camera: page-space rect -> canvas quad (perspective tilt/zoom)."""
    e = _ease(min(1.0, t / 0.42))
    # entry: small, rotated, top edge shorter (looking down at the page)
    q0 = [(430, 130), (760, 95), (810, 640), (385, 610)]
    q1 = [(300, 40), (990, 60), (975, 700), (285, 682)]     # frontal, fills frame
    quad = [(x0 + (x1 - x0) * e, y0 + (y1 - y0) * e)
            for (x0, y0), (x1, y1) in zip(q0, q1)]
    if t > 0.42:
        # camera nudge then settle
        n = _pulse(t, 0.42, 0.62)
        s = _pulse(t, 0.78, 1.0)
        dx, dy = 26 * n - 10 * s, -16 * n + 8 * s
        tilt = 16 * n * (1 + 0.6 * s)
        quad = [(x + dx + (tilt if i < 2 else -tilt * 0.6), y + dy)
                for i, (x, y) in enumerate(quad)]
    return quad


def _ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def _pulse(t, a, b):
    if t <= a or t >= b:
        return 0.0
    u = (t - a) / (b - a)
    return np.sin(u * np.pi)


# ------------------------------------------------------------------ marks
def draw_mark(page: Image.Image, mark: dict, progress: float, regions: dict, lang_pal, seed):
    """Draw an editorial mark on the page at 0..1 progress (real path growth)."""
    d = ImageDraw.Draw(page)
    tgt = regions.get(mark.get("target", "headline"))
    if mark["type"] == "circle" and tgt:
        cx, cy = tgt[0] + tgt[2] / 2, tgt[1] + tgt[3] / 2
        pts = MAT.wobbly_ellipse_points(cx, cy, tgt[2] * 0.54, tgt[3] * 0.62, seed + 51, wobble=0.05)
        cut = max(3, int(len(pts) * progress))
        MAT.rough_stroke(d, pts[:cut], (*lang_pal["mark"], 235), width=5, seed=seed + 52)
    elif mark["type"] == "margin_note" and tgt:
        if progress <= 0:
            return
        note_box = (min(page.width - 320, tgt[0] + tgt[2] + 8), max(30, tgt[1] - 8))
        from . import textfit as TF
        note = Image.new("RGBA", page.size, (0, 0, 0, 0))
        rn = TF.fit(TF.TextSpec(mark.get("text", "note"), "Caveat.ttf", 30, 16),
                    TF.Box(note_box[0], note_box[1], 250, 46))
        if rn.ok:
            TF.render_block(note, rn, (*lang_pal["mark"], 235))
        note = note.rotate(-3.5, center=(note_box[0] + 60, note_box[1] + 20), resample=Image.BICUBIC)
        if progress < 1.0:  # clip-wipe reveal
            w = int(note.width * progress)
            mask = Image.new("L", note.size, 0)
            ImageDraw.Draw(mask).rectangle([0, 0, w, note.height], fill=255)
            note.putalpha(Image.composite(note.getchannel("A"), Image.new("L", note.size, 0), mask))
        page.alpha_composite(note)


def highlight_band(page: Image.Image, box, color, p):
    """Sweeping highlight band across a region (p 0..1 = sweep position)."""
    x, y, w, h = box
    band_w = w * 0.32
    bx = x + (w - band_w) * min(1.0, max(0.0, p))
    band = Image.new("RGBA", page.size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([bx, y + h * 0.12, bx + band_w, y + h * 0.98],
                                   fill=(*color, 110))
    band = band.filter(ImageFilter.GaussianBlur(6))
    page.alpha_composite(band)


# ------------------------------------------------------------------ scene
def render_frame(page: Image.Image, regions: dict, marks: list, lang_pal: dict,
                 seed: int, t: float, out_size=(1280, 720)) -> Image.Image:
    W, H = out_size
    Pw, Ph = page.size
    fold_x = Pw / 2

    # ---- material: fold factor (right half physically expands from the crease)
    if t < 0.34:
        f = 0.055 + 0.945 * _ease(t / 0.34)
    else:
        f = 1.0
    work = page.copy()
    if f < 0.999:
        work = MAT.fold_crease_v(work, fold_x, width=9, strength=0.5 * (1 - f) + 0.12)

    # ---- narrative reveal states (drawn on the page BEFORE projection)
    ht = _seg(t, 0.50, 0.66)
    if 0 < ht <= 1.0 and "headline" in regions:
        highlight_band(work, regions["headline"], lang_pal["highlight"], ht)
    ct = _seg(t, 0.62, 0.80)
    draw_mark(work, {"type": "circle", "target": "headline"}, ct, regions, lang_pal, seed)
    nt = _seg(t, 0.74, 0.88)
    draw_mark(work, {"type": "margin_note", "text": "hold for late copy!", "target": "photo"},
              nt, regions, lang_pal, seed)

    # ---- split halves with fold-factor geometry in page space
    left = work.crop((0, 0, int(fold_x), Ph))
    right = work.crop((int(fold_x), 0, Pw, Ph))

    quad = cam_quad(t)
    # _H_from_quad maps canvas->page; we need page->canvas for projecting half corners
    Hm = np.linalg.inv(_H_from_quad(quad, Pw, Ph))

    def half_quad(x0p, x1p):
        return [project((x0p, 0), Hm), project((x1p, 0), Hm),
                project((x1p, Ph), Hm), project((x0p, Ph), Hm)]

    lq = half_quad(0, fold_x)
    rq = half_quad(fold_x, fold_x + (Pw - fold_x) * f)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # shadow first (warped silhouette)
    for q, im in ((lq, left), (rq, right)):
        sil = Image.new("RGBA", im.size, (0, 0, 0, 190))
        sil.putalpha(im.getchannel("A").point(lambda v: int(v * 0.55)))
        sh = warp_quad(sil, [(x + 12, y + 18) for x, y in q], (W, H))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        canvas.alpha_composite(sh)
    for q, im in ((lq, left), (rq, right)):
        canvas.alpha_composite(warp_quad(im, q, (W, H)))
    return canvas


def _seg(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def make_animation(page: Image.Image, report: dict, lang_pal: dict, out_dir: str,
                   n_frames: int = 168, out_size=(1280, 720)) -> str:
    os.makedirs(out_dir, exist_ok=True)
    regions = report["regions"]
    seed = 1914
    for i in range(n_frames):
        t = i / (n_frames - 1)
        frame = render_frame(page, regions, [], lang_pal, seed, t, out_size)
        bg = Image.new("RGB", out_size, (18, 16, 16))
        bg.paste(frame, (0, 0), frame)
        bg.save(os.path.join(out_dir, f"f{i:04d}.png"))
    mp4 = os.path.join(out_dir, "newspaper_unfold_reveal.mp4")
    subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i",
                    os.path.join(out_dir, "f%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", mp4],
                   check=True, capture_output=True)
    return mp4
