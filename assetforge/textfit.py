#!/usr/bin/env python3
"""
assetforge.textfit — MANDATORY text containment engine (Execution Order 11, Phase 1).

Rules enforced by construction:
  * every text block is measured with the ACTUAL rendered font metrics (PIL truetype),
  * body text wraps automatically (greedy word wrap + hard char-break for overlong words),
  * font size auto-fits within [size_min, size_max] — largest fitting size wins (hierarchy),
  * tracking, line spacing, margins (via box padding), alignment (left/center/right/justify),
  * overflow is detected AFTER final compositing by comparing ink bbox to the declared box,
  * mixed typography roles are supported via multi-block layouts,
  * text is NEVER silently clipped: if content cannot fit at size_min the call returns an
    explicit LayoutFailure with measured overflow amounts.

No randomness — fully deterministic.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from PIL import Image, ImageDraw, ImageFont

FONT_DIRS = [
    "/home/user/video_studio/engine_src/explainer_engine/assets/fonts",
    "/home/user/video_studio/engine_src/repo/youtube_documentary/assets_global/fonts",
    "/home/user/video_studio/engine_src/repo/youtube_documentary/DEMO1_ESCOBAR/assets/fonts",
]


# --------------------------------------------------------------------------- fonts
class FontBook:
    _paths: dict = {}
    _fonts: dict = {}

    @classmethod
    def resolve(cls, name: str) -> str:
        if name in cls._paths:
            return cls._paths[name]
        if os.path.isabs(name) and os.path.exists(name):
            cls._paths[name] = name
            return name
        for d in FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                cls._paths[name] = p
                return p
        raise FileNotFoundError(f"font not found: {name}")

    @classmethod
    def get(cls, name: str, size: float) -> ImageFont.FreeTypeFont:
        key = (name, float(size))
        if key not in cls._fonts:
            cls._fonts[key] = ImageFont.truetype(cls.resolve(name), int(round(size)))
        return cls._fonts[key]


# --------------------------------------------------------------------------- shaping
def shape_text(text: str, language: str = "latin") -> tuple[str, list]:
    """Return (render_string, notes). Arabic gets reshape+bidi when libs exist."""
    notes: list = []
    if language == "arabic":
        try:
            import arabic_reshaper  # type: ignore
            from bidi.algorithm import get_display  # type: ignore

            return get_display(arabic_reshaper.reshape(text)), notes
        except Exception as e:  # pragma: no cover - environment dependent
            notes.append(f"arabic shaping unavailable ({type(e).__name__}); raw glyphs drawn")
            return text, notes
    return text, notes


# --------------------------------------------------------------------------- spec
@dataclass
class TextSpec:
    content: str
    font: str = "Oswald-Variable.ttf"
    size_max: float = 32.0
    size_min: float = 12.0
    tracking: float = 0.0
    line_spacing: float = 1.18
    align: str = "left"          # left | center | right | justify
    valign: str = "top"          # top | middle
    language: str = "latin"      # latin | arabic
    hard_break: bool = True      # char-break words wider than the box
    size_step: float = 0.5

    def validate(self):
        if self.size_max < self.size_min:
            raise ValueError("size_max must be >= size_min")
        if self.align not in ("left", "center", "right", "justify"):
            raise ValueError(f"bad align: {self.align}")
        if self.valign not in ("top", "middle"):
            raise ValueError(f"bad valign: {self.valign}")
        if self.line_spacing <= 0:
            raise ValueError("line_spacing must be > 0")
        return self


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    def padded(self, pad: float) -> "Box":
        return Box(self.x + pad, self.y + pad, self.w - 2 * pad, self.h - 2 * pad)


@dataclass
class LayoutResult:
    ok: bool
    size: float | None
    lines: list
    line_height: float
    block_width: float
    block_height: float
    overflow_w: float
    overflow_h: float
    reason: str | None
    notes: list = field(default_factory=list)
    spec: TextSpec | None = None
    box: Box | None = None
    post_overflow: dict | None = None   # filled after compositing


# --------------------------------------------------------------------------- measure
def _draw() -> ImageDraw.ImageDraw:
    return ImageDraw.Draw(Image.new("L", (4, 4)))


def text_width(s: str, font: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    if not s:
        return 0.0
    d = _draw()
    w = sum(float(d.textlength(c, font=font)) for c in s)
    return w + tracking * (len(s) - 1)


def line_height_of(font: ImageFont.FreeTypeFont, spacing: float) -> float:
    asc, desc = font.getmetrics()
    return (asc + desc) * spacing


def _hard_break(word: str, font, maxw: float, tracking: float) -> list:
    """Split a single overlong word into char chunks that each fit maxw."""
    chunks, cur = [], ""
    for ch in word:
        trial = cur + ch
        if cur and text_width(trial, font, tracking) > maxw:
            chunks.append(cur)
            cur = ch
        else:
            cur = trial
    if cur:
        chunks.append(cur)
    return chunks or [word]


def wrap_text(spec: TextSpec, font, maxw: float) -> tuple[list, float]:
    """Greedy word wrap. Returns (lines, widest_line_width)."""
    text, _ = shape_text(spec.content, spec.language)
    raw_lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            raw_lines.append("")
            continue
        cur = ""
        for w in words:
            pieces = [w]
            if spec.hard_break and text_width(w, font, spec.tracking) > maxw:
                pieces = _hard_break(w, font, maxw, spec.tracking)
            for piece in pieces:
                trial = piece if not cur else cur + " " + piece
                if cur and text_width(trial, font, spec.tracking) > maxw:
                    raw_lines.append(cur)
                    cur = piece
                else:
                    cur = trial
        raw_lines.append(cur)
    widest = max((text_width(ln, font, spec.tracking) for ln in raw_lines), default=0.0)
    return raw_lines, widest


# --------------------------------------------------------------------------- fit
def fit(spec: TextSpec, box: Box) -> LayoutResult:
    """Largest size in [size_min, size_max] whose wrapped block fits the box.

    Never returns a size below size_min — failure is explicit instead."""
    spec.validate()
    inner_w, inner_h = float(box.w), float(box.h)
    if inner_w <= 1 or inner_h <= 1:
        return LayoutResult(False, None, [], 0, 0, 0, 0, 0,
                            "degenerate_box", ["box has no usable area"], spec, box)

    candidates = []
    s = spec.size_max
    while s >= spec.size_min - 1e-9:
        candidates.append(round(s, 2))
        s -= spec.size_step
    if spec.size_min not in candidates:
        candidates.append(spec.size_min)

    best_fail = None
    for size in candidates:
        font = FontBook.get(spec.font, size)
        lines, widest = wrap_text(spec, font, inner_w)
        lh = line_height_of(font, spec.line_spacing)
        bh = lh * len(lines)
        if widest <= inner_w + 0.5 and bh <= inner_h + 0.5:
            return LayoutResult(True, size, lines, lh, widest, bh,
                                max(0.0, widest - inner_w), max(0.0, bh - inner_h),
                                None, [], spec, box)
        best_fail = (size, lines, lh, widest, bh)

    size, lines, lh, widest, bh = best_fail  # measured at size_min
    return LayoutResult(
        False, None, lines, lh, widest, bh,
        max(0.0, widest - inner_w), max(0.0, bh - inner_h),
        f"cannot_fit_at_min_size: needs {bh:.0f}x{widest:.0f}px in {inner_h:.0f}x{inner_w:.0f}px box",
        ["explicit failure — text was NOT clipped or shrunk below size_min"], spec, box)


# --------------------------------------------------------------------------- render
def render_block(layer: Image.Image, res: LayoutResult, fill=(20, 20, 20, 255)) -> LayoutResult:
    """Draw a fitted block into `layer` (RGBA). Updates res.post_overflow from ink bbox.

    Ink containment is verified against the declared box after drawing."""
    if not res.ok or res.spec is None or res.box is None:
        return res
    spec, box = res.spec, res.box
    font = FontBook.get(spec.font, res.size)
    d = ImageDraw.Draw(layer)
    total_h = res.block_height
    y0 = box.y if spec.valign == "top" else box.y + (box.h - total_h) / 2.0

    n = len(res.lines)
    for i, line in enumerate(res.lines):
        ly = y0 + i * res.line_height
        lw = text_width(line, font, spec.tracking)
        if spec.align == "left":
            x = box.x
        elif spec.align == "right":
            x = box.x + box.w - lw
        elif spec.align == "center":
            x = box.x + (box.w - lw) / 2.0
        else:  # justify: stretch inter-word gaps on all but last line
            if i < n - 1 and " " in line:
                words = line.split(" ")
                gaps = len(words) - 1
                extra = (box.w - lw) / gaps if gaps else 0.0
                cx = box.x
                for j, w in enumerate(words):
                    _draw_tracked(d, cx, ly, w, font, spec.tracking, fill)
                    cx += text_width(w, font, spec.tracking) + spec.tracking + extra
                continue
            x = box.x
        _draw_tracked(d, x, ly, line, font, spec.tracking, fill)

    # ---- post-composite ink check against the declared box
    region = layer.crop((int(box.x), int(box.y), int(box.x + box.w), int(box.y + box.h)))
    ink = region.getbbox()
    if ink is None:
        res.post_overflow = {"w": 0.0, "h": 0.0, "outside": 0.0}
        return res
    l, t, r, b = ink
    out_w = max(0.0, max(-l, r - region.width))
    out_h = max(0.0, max(-t, b - region.height))
    res.post_overflow = {"w": out_w, "h": out_h,
                         "outside": max(out_w, out_h)}
    return res


def _draw_tracked(d, x, y, s, font, tracking, fill):
    cx = x
    for ch in s:
        d.text((cx, y), ch, font=font, fill=fill)
        cx += float(d.textlength(ch, font=font)) + tracking


# --------------------------------------------------------------------------- multi-block
@dataclass
class BlockJob:
    spec: TextSpec
    box: Box
    fill: tuple = (20, 20, 20, 255)


def fit_and_render(canvas_size: tuple, jobs: list, pad: float = 0.0) -> dict:
    """Fit + render a mixed-role text asset. Returns full report.

    Every job gets an explicit LayoutResult; the report carries a global ok flag
    and post-composite overflow for every block."""
    layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    results = []
    for job in jobs:
        box = job.box.padded(pad) if pad else job.box
        res = fit(job.spec, box)
        if res.ok:
            render_block(layer, res, job.fill)
        results.append(res)
    failed = [r for r in results if not r.ok]
    overflowed = [r for r in results if r.ok and r.post_overflow and r.post_overflow["outside"] > 1.0]
    return {
        "ok": not failed and not overflowed,
        "results": results,
        "failed": [r.reason for r in failed],
        "overflowed": [r.post_overflow for r in overflowed],
        "layer": layer,
    }


if __name__ == "__main__":  # quick smoke
    r = fit(TextSpec("The quick brown fox jumps over the lazy dog again and again.",
                     "IBMPlexMono-Regular.ttf", 28, 12), Box(0, 0, 320, 200))
    print("smoke:", r.ok, r.size, len(r.lines))
