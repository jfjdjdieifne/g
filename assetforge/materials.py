#!/usr/bin/env python3
"""assetforge.materials — seeded procedural print materials (deterministic).

Every function consumes either an explicit seed or an rng — same seed, same pixels.
Construction methods (not textures): value-noise paper, ink speckle, halftone,
foxing, edge aging, fold creases, grain, wobbly pencil strokes.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _rng(seed):
    return np.random.default_rng(int(seed))


def value_noise(w: int, h: int, seed: int,
                octaves=((6, 0.4), (30, 0.25), (120, 0.2), (600, 0.15))) -> np.ndarray:
    """4-octave smooth value noise in [0,1], shape (h, w)."""
    rng = _rng(seed)
    acc = np.zeros((h, w), np.float32)
    for gs, amp in octaves:
        g = rng.random((max(2, int(gs * h / w) + 2), max(2, gs + 2))).astype(np.float32)
        layer = np.array(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                         np.float32) / 255.0
        acc += amp * layer
    acc -= acc.min()
    return acc / max(1e-6, acc.max())


def paper_seeded(w: int, h: int, base=(238, 228, 205), seed: int = 0,
                 tone: float = 0.14) -> Image.Image:
    n = value_noise(w, h, seed)
    tint = np.array(base, np.float32) / 255.0
    rgb = np.clip(tint[None, None, :] * (1.0 - tone + 2 * tone * n[:, :, None]), 0, 1)
    out = Image.fromarray((rgb * 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(Image.new("L", (w, h), 255))
    return out


def ink_speckle(img: Image.Image, seed: int, density: float = 0.03,
                strength: float = 0.4) -> Image.Image:
    """Sparse print voids — multiply noise into the alpha of ink-like layers."""
    if density <= 0:
        return img
    w, h = img.size
    rng = _rng(seed)
    m = rng.random((h, w)).astype(np.float32)
    mask = np.clip(1.0 - strength * (m < density).astype(np.float32) * (0.5 + rng.random((h, w))),
                   0, 1)
    a = np.array(img.getchannel("A"), np.float32) * mask
    img = img.copy()
    img.putalpha(Image.fromarray(a.astype(np.uint8), "L"))
    return img


def halftone(src: Image.Image, cell: int = 5, angle_deg: float = 18.0,
             ink=(30, 24, 18), seed: int = 0) -> Image.Image:
    """Procedural halftone screen: grayscale source -> rotated dot screen ink layer."""
    gray = np.array(src.convert("L").resize(
        (src.width, src.height), Image.LANCZOS), np.float32) / 255.0
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = np.deg2rad(angle_deg)
    u = xx * np.cos(th) + yy * np.sin(th)
    v = -xx * np.sin(th) + yy * np.cos(th)
    cu = np.mod(u, cell) - cell / 2.0
    cv = np.mod(v, cell) - cell / 2.0
    dist = np.sqrt(cu * cu + cv * cv) / (cell * 0.72)
    radius = np.sqrt(np.clip(1.0 - gray, 0, 1))          # dark -> big dots
    dots = np.clip((radius - dist) * 4.0, 0, 1)
    out = Image.new("RGBA", (w, h), (*ink, 0))
    out.putalpha(Image.fromarray((dots * 255).astype(np.uint8), "L"))
    return ink_speckle(out, seed + 91, density=0.004, strength=0.5)


def foxing(img: Image.Image, seed: int, n: int = 12, color=(122, 82, 42),
           strength: float = 0.28) -> Image.Image:
    """Age blotches."""
    if n <= 0:
        return img
    w, h = img.size
    rng = _rng(seed)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        rx, ry = rng.uniform(w * 0.015, w * 0.06), rng.uniform(h * 0.015, h * 0.06)
        a = int(255 * strength * rng.uniform(0.35, 1.0))
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(*color, a))
    layer = layer.filter(ImageFilter.GaussianBlur(max(3, w // 260)))
    out = img.copy()
    out.alpha_composite(layer)
    return out


def edge_darken(img: Image.Image, seed: int, amount: float = 0.3) -> Image.Image:
    if amount <= 0:
        return img
    w, h = img.size
    n = value_noise(w, h, seed + 17, octaves=((3, 0.5), (10, 0.3), (40, 0.2)))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex = np.minimum(xx, w - 1 - xx) / (w * 0.09)
    ey = np.minimum(yy, h - 1 - yy) / (h * 0.09)
    edge = np.clip(1.0 - np.minimum(ex, ey), 0, 1) ** 1.6
    shade = 1.0 - amount * edge * (0.65 + 0.35 * n)
    rgb = np.array(img.convert("RGB"), np.float32) * shade[:, :, None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def fold_crease_h(img: Image.Image, y: float, width: float = 7,
                  strength: float = 0.35) -> Image.Image:
    """Horizontal fold: dark crease core + soft light shoulders (real shading)."""
    w, h = img.size
    yy = np.arange(h, dtype=np.float32)[:, None]
    core = np.exp(-0.5 * ((yy - y) / (width * 0.42)) ** 2)
    shoulder = np.exp(-0.5 * ((yy - y) / (width * 2.6)) ** 2)
    shade = 1.0 - strength * core + 0.5 * strength * (shoulder - core)
    rgb = np.array(img.convert("RGB"), np.float32) * np.clip(shade, 0, 1.3)[:, :, None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def fold_crease_v(img: Image.Image, x: float, width: float = 7,
                  strength: float = 0.35) -> Image.Image:
    """Vertical fold crease (same shading physics as horizontal)."""
    w, h = img.size
    xx = np.arange(w, dtype=np.float32)[None, :]
    core = np.exp(-0.5 * ((xx - x) / (width * 0.42)) ** 2)
    shoulder = np.exp(-0.5 * ((xx - x) / (width * 2.6)) ** 2)
    shade = 1.0 - strength * core + 0.5 * strength * (shoulder - core)
    rgb = np.array(img.convert("RGB"), np.float32) * np.clip(shade, 0, 1.3)[:, :, None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def grain(img: Image.Image, seed: int, amount: float = 0.12) -> Image.Image:
    if amount <= 0:
        return img
    w, h = img.size
    rng = _rng(seed)
    n = rng.normal(0, 255 * amount * 0.16, (h, w, 1)).astype(np.float32)
    rgb = np.array(img.convert("RGB"), np.float32) + n
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def wobbly_ellipse_points(cx, cy, rx, ry, seed: int, wobble: float = 0.055,
                          n: int = 96, overshoot: float = 1.12) -> list:
    """Hand-drawn ellipse path with radial wobble and an overshoot tail (open stroke)."""
    rng = _rng(seed)
    phases = rng.uniform(0, 2 * np.pi, 3)
    pts = []
    total = n + int(n * (overshoot - 1))
    for i in range(total):
        t = i / n * 2 * np.pi
        wob = (0.55 * np.sin(3 * t + phases[0]) + 0.3 * np.sin(5 * t + phases[1])
               + 0.15 * np.sin(8 * t + phases[2])) * wobble
        pts.append((cx + rx * (1 + wob) * np.cos(t), cy + ry * (1 + wob) * np.sin(t)))
    return pts


def rough_stroke(d: ImageDraw.ImageDraw, pts: list, color, width: int = 4,
                 seed: int = 0, passes: int = 2) -> None:
    """Variable-width pencil stroke: multiple jittered passes."""
    rng = _rng(seed)
    for p in range(passes):
        jit = [(x + rng.normal(0, width * 0.22), y + rng.normal(0, width * 0.22)) for x, y in pts]
        w = max(1, int(width * rng.uniform(0.65, 1.15)))
        d.line(jit, fill=color, width=w, joint="curve")
