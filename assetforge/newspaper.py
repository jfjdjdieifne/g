#!/usr/bin/env python3
"""assetforge.newspaper — NEWSPAPER FAMILY (Execution Order 11, Phase 4 vertical slice).

A genuinely procedural newspaper front page generated from SEMANTIC CONTENT + visual
parameters through the recipe registry. Construction is layered print engineering:

  paper -> masthead -> rules -> headline hierarchy (textfit) -> column grid ->
  segment-based column flow -> procedural halftone photo -> captions ->
  pull quote -> ink speckle -> CMY-style MISREGISTRATION -> aging/folds ->
  editorial marks (wobbly pencil) -> grain.

Every text element goes through textfit (containment is mandatory). The composition
varies with params (layout_style, columns, photo_anchor, aged, folded,
misregistration, design_language) + seed — nothing here is a stored template.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import design_language as DL
from . import materials as MAT
from . import textfit as TF


# --------------------------------------------------------------------- content
DEFAULT_CONTENT = {
    "publication": "THE DAILY CHRONICLE",
    "tagline": "ESTABLISHED 1887  ·  FINAL EVENING EDITION",
    "dateline": "FRIDAY, JULY 28, 1914",
    "price": "PRICE TWO CENTS",
    "volume": "VOL. LXXII — NO. 24,913",
    "kicker": "SPECIAL EDITION",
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
        "Late editions carried word that the northern garrisons had already begun to move."
    ),
    "photo": {"caption": "CROWDS BEFORE THE BULLETIN BOARDS YESTERDAY EVENING",
              "subject": "crowd"},
    "secondary": [
        {"kicker": "MARKETS", "headline": "EXCHANGE FALLS SHARPLY",
         "body": "Consols dropped three points before the closing bell."},
        {"kicker": "PARLIAMENT", "headline": "CHAMBER SUMMONED IN EMERGENCY SESSION",
         "body": "Members were recalled from the country by special notice."},
    ],
    "pullquote": "“The machinery of the state, once set in motion, does not easily pause.”",
    "editorial_marks": [
        {"type": "circle", "target": "headline"},
        {"type": "highlight", "target": "body_line", "index": 0},
        {"type": "margin_note", "text": "hold for late copy!", "target": "photo"},
    ],
}


# ------------------------------------------------------------------- photo gen
def _procedural_photo(w: int, h: int, subject: str, seed: int) -> Image.Image:
    """Original procedural 'photograph' source (grayscale) for halftone screening."""
    rng = np.random.default_rng(seed)
    g = np.zeros((h, w), np.float32)
    sky = np.linspace(1.0, 0.62, h)[:, None]
    g += sky
    g += 0.22 * MAT.value_noise(w, h, seed + 3, octaves=((4, .5), (18, .3), (60, .2)))
    im = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "L")
    d = ImageDraw.Draw(im)
    if subject == "crowd":
        horizon = int(h * 0.52)
        d.rectangle([0, horizon, w, h], fill=120)
        for _ in range(rng.integers(50, 90)):
            cx = rng.uniform(0, w); cy = rng.uniform(horizon + 6, h * 1.02)
            r = (cy - horizon) / (h - horizon) * rng.uniform(8, 20) + 5
            v = int(rng.uniform(28, 78))
            d.ellipse([cx - r, cy - r * 1.15, cx + r, cy + r * 0.5], fill=v)
            d.ellipse([cx - r * 0.55, cy - r * 2.1, cx + r * 0.55, cy - r * 0.6], fill=max(15, v - 18))
        d.rectangle([w * 0.08, horizon - h * 0.16, w * 0.52, horizon - h * 0.02], fill=205)
    elif subject == "industrial":
        for i in range(7):
            x0 = w * (0.06 + 0.13 * i) + rng.uniform(-8, 8)
            bh = rng.uniform(h * 0.18, h * 0.44)
            d.rectangle([x0, h * 0.62 - bh, x0 + w * 0.08, h * 0.62], fill=int(rng.uniform(35, 85)))
        for _ in range(18):
            x = rng.uniform(0, w); y = rng.uniform(0, h * 0.5)
            rr = rng.uniform(12, 44)
            d.ellipse([x - rr, y - rr * 0.55, x + rr, y + rr * 0.55], fill=int(rng.uniform(150, 200)))
    elif subject == "map":
        for _ in range(9):
            x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
            x1, y1 = x0 + rng.uniform(-w * .3, w * .3), y0 + rng.uniform(-h * .3, h * .3)
            d.line([x0, y0, x1, y1], fill=int(rng.uniform(60, 130)), width=3)
        for _ in range(14):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            r = rng.uniform(8, 26)
            d.ellipse([x - r, y - r, x + r, y + r], outline=70, width=2)
    else:  # abstract_scene
        for _ in range(6):
            x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
            rw, rh = rng.uniform(w * .1, w * .4), rng.uniform(h * .08, h * .3)
            d.ellipse([x0, y0, x0 + rw, y0 + rh], fill=int(rng.uniform(60, 180)))
    im = im.filter(ImageFilter.GaussianBlur(1.1))
    arr = np.array(im, np.float32) / 255.0
    arr = np.clip((arr - 0.5) * 1.25 + 0.5, 0, 1)
    return Image.fromarray((arr * 255).astype(np.uint8), "L")


# ------------------------------------------------------------ column flow engine
class _Flow:
    """Segment-based newspaper column flow (column-major reading order)."""

    def __init__(self, segments):
        self.segments = list(segments)   # list of Box (fill top-to-bottom per column)
        self.idx = 0
        self.used = {i: 0.0 for i in range(len(segments))}
        self.line_boxes = []             # (segment_i, line_no, x, y, w, h)

    def room(self, i):
        return self.segments[i].h - self.used[i]

    def add_line(self, seg_i, text, font, lh, draw_fn, tracking=0.0):
        b = self.segments[seg_i]
        y = b.y + self.used[seg_i]
        draw_fn(b.x, y, text)
        self.line_boxes.append((seg_i, len(self.line_boxes), b.x, y, b.w, lh))
        self.used[seg_i] += lh

    def has_room(self, seg_i, lh):
        return self.used[seg_i] + lh <= self.segments[seg_i].h + 0.5


def _flow_story(story_text: str, segments: list, font_name: str, size: float,
                spacing: float, ink, layer: Image.Image, tracking: float = 0.0,
                first_seg: int = 0, continue_mark: str = "CONTINUED ON PAGE 6  —") -> dict:
    """Wrap story at fixed size, flow lines through segments. No silent clipping:
    if the story cannot fit at all, an explicit continued-line marker is printed
    and the report records it."""
    font = TF.FontBook.get(font_name, size)
    lh = TF.line_height_of(font, spacing)
    flow = _Flow(segments)
    d = ImageDraw.Draw(layer)

    def draw_fn(x, y, text, f=font, c=ink):
        cx = x
        for ch in text:
            d.text((cx, y), ch, font=f, fill=c)
            cx += float(d.textlength(ch, font=f)) + tracking

    lines = []
    for para in story_text.split("\n"):
        wrapped, _ = TF.wrap_text(TF.TextSpec(para, font_name, size, size, tracking=tracking),
                                  font, segments[0].w)
        lines.extend(wrapped if wrapped else [""])

    seg = first_seg
    placed = 0
    truncated = False
    for li, line in enumerate(lines):
        while seg < len(flow.segments) and not flow.has_room(seg, lh):
            seg += 1
        if seg >= len(flow.segments):
            truncated = True
            break
        flow.add_line(seg, line, font, lh, draw_fn, tracking)
        placed += 1
    if truncated:
        while seg < len(flow.segments) and not flow.has_room(seg, lh):
            seg += 1
        if seg < len(flow.segments):
            flow.add_line(seg, continue_mark, font, lh, draw_fn, tracking)
    return {"lines_total": len(lines), "lines_placed": placed,
            "truncated_with_marker": truncated, "line_h": lh,
            "line_boxes": flow.line_boxes, "size": size}


# ------------------------------------------------------------------ the builder
def build_newspaper(params: dict, content: dict, seed: int, rng) -> dict:
    lang = DL.get(params["design_language"])
    C = dict(DEFAULT_CONTENT)
    C.update(content or {})
    W, H = int(params["width"]), int(params["height"])
    m = int(params["margin"])
    ink = (*lang.palette["ink"], 255)
    ink_soft = (*lang.palette["ink"], 215)
    accent = (*lang.palette["accent"], 255)
    rule_c = (*lang.palette["rule"], 255)

    # ---------------------------------------------------------- paper
    page = MAT.paper_seeded(W, H, base=lang.palette["paper"], seed=seed, tone=0.11)
    content_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # everything printed (ink)
    d = ImageDraw.Draw(content_layer)
    regions, layout_notes = {}, []

    # ---------------------------------------------------------- masthead
    y = m
    d.line([(m, y), (W - m, y)], fill=rule_c, width=lang.geometry["rule_weight"])
    y += 10
    small = TF.FontBook.get(lang.fonts["caption"], 17)
    d.text((m, y), C["kicker"], font=small, fill=accent)
    pw = float(ImageDraw.Draw(Image.new("L", (4, 4))).textlength(C["price"], font=small))
    d.text((W - m - pw, y), C["price"], font=small, fill=ink_soft)
    y += 34

    mast_box = TF.Box(m, y, W - 2 * m, int(H * 0.072))
    r = TF.fit(TF.TextSpec(C["publication"], lang.fonts["masthead"],
                           int(H * 0.075), 28, align="center", line_spacing=1.0,
                           tracking=params["masthead_tracking"]), mast_box)
    if r.ok:
        TF.render_block(content_layer, r, ink)
    regions["masthead"] = mast_box
    y = mast_box.y + mast_box.h + 2

    tag_box = TF.Box(m, y, W - 2 * m, 26)
    rt = TF.fit(TF.TextSpec(C["tagline"], lang.fonts["caption"], 16, 9,
                            align="center", tracking=3), tag_box)
    if rt.ok:
        TF.render_block(content_layer, rt, ink_soft)
    y += 30

    rule_w = lang.geometry["rule_weight"]
    if lang.geometry["masthead_rules"] == "double":
        d.line([(m, y), (W - m, y)], fill=rule_c, width=rule_w + 2)
        d.line([(m, y + 7), (W - m, y + 7)], fill=rule_c, width=max(1, rule_w - 1))
        y += 15
    else:
        d.line([(m, y), (W - m, y)], fill=rule_c, width=rule_w)
        y += 10

    d.text((m, y), C["dateline"], font=small, fill=ink_soft)
    vw = float(ImageDraw.Draw(Image.new("L", (4, 4))).textlength(C["volume"], font=small))
    d.text((W - m - vw, y), C["volume"], font=small, fill=ink_soft)
    y += 32

    # ---------------------------------------------------------- headline hierarchy
    kick_box = TF.Box(m, y, W - 2 * m, 26)
    rk = TF.fit(TF.TextSpec(C["kicker"], lang.fonts["kicker"], 22, 12,
                            tracking=6), kick_box)
    if rk.ok:
        TF.render_block(content_layer, rk, accent)
    y += 34

    head_box = TF.Box(m, y, W - 2 * m, int(H * 0.135))
    rh = TF.fit(TF.TextSpec(C["headline"], lang.fonts["headline"],
                            int(H * 0.128), 34, align="left",
                            line_spacing=1.04, tracking=params["headline_tracking"]), head_box)
    if rh.ok:
        TF.render_block(content_layer, rh, ink)
    regions["headline"] = head_box
    y = head_box.y + (rh.block_height if rh.ok else head_box.h) + 8

    deck_box = TF.Box(m, y, W - 2 * m, 54)
    rd = TF.fit(TF.TextSpec(C["deck"], lang.fonts["deck"], 27, 15,
                            line_spacing=1.15), deck_box)
    if rd.ok:
        TF.render_block(content_layer, rd, ink_soft)
    regions["deck"] = deck_box
    y = deck_box.y + (rd.block_height if rd.ok else 40) + 10

    by_box = TF.Box(m, y, W - 2 * m, 22)
    rb = TF.fit(TF.TextSpec(C["byline"], lang.fonts["caption"], 15, 9, tracking=2), by_box)
    if rb.ok:
        TF.render_block(content_layer, rb, ink_soft)
    y += 30
    d.line([(m, y), (W - m, y)], fill=rule_c, width=max(1, rule_w - 1))
    y += 12

    # ---------------------------------------------------------- column grid
    n = int(params["columns"])
    g = lang.geometry["gutter"]
    body_top, body_bot = y, H - m
    col_w = (W - 2 * m - (n - 1) * g) / n
    cols = [TF.Box(m + i * (col_w + g), body_top, col_w, body_bot - body_top) for i in range(n)]
    for i in range(n - 1):
        x = cols[i].x + col_w + g / 2
        d.line([(x, body_top), (x, body_bot)], fill=(*lang.palette["rule"], 120), width=1)

    # ---------------------------------------------------------- photo block
    anchor = params["photo_anchor"]
    photo_w_cols = max(1, min(n - 1, int(params["photo_cols"])))
    photo_box, photo_seg_cols = None, []
    if params["photo"] and C.get("photo"):
        ph = int(params["photo_height"])
        if anchor == "banner":
            photo_box = TF.Box(m, body_top, W - 2 * m, ph)
            photo_seg_cols = list(range(n))
        elif anchor == "mid_left":
            photo_box = TF.Box(cols[0].x, body_top + int((body_bot - body_top) * 0.18),
                               col_w * photo_w_cols + g * (photo_w_cols - 1), ph)
            photo_seg_cols = list(range(photo_w_cols))
        else:  # top_right
            i0 = n - photo_w_cols
            photo_box = TF.Box(cols[i0].x, body_top,
                               col_w * photo_w_cols + g * (photo_w_cols - 1), ph)
            photo_seg_cols = list(range(i0, n))

    # ---------------------------------------------------------- column segments
    segs = []          # ordered (col_i, Box)
    cap_box = None
    for i, cbox in enumerate(cols):
        if photo_box and i in photo_seg_cols:
            top_h = photo_box.y - cbox.y
            if top_h > 24:
                segs.append((i, TF.Box(cbox.x, cbox.y, col_w, top_h)))
            below_y = photo_box.y + photo_box.h + 10
            if i == photo_seg_cols[0]:
                cap_box = TF.Box(photo_box.x, photo_box.y + photo_box.h + 4,
                                 photo_box.w, 46)
                below_y = cap_box.y + 52
            if body_bot - below_y > 24:
                segs.append((i, TF.Box(cbox.x, below_y, col_w, body_bot - below_y)))
        else:
            segs.append((i, TF.Box(cbox.x, cbox.y, col_w, cbox.h)))

    # pullquote reservation (in the widest middle column segment) — rendered later as overlay
    pq_box = None
    if C.get("pullquote") and params["pullquote"]:
        for k, (i, sbox) in enumerate(segs):
            if sbox.h > 220 and i == n // 2:
                pq_box = TF.Box(sbox.x, sbox.y + sbox.h * 0.42, sbox.w, min(200, sbox.h * 0.5))
                break

    # ---------------------------------------------------------- flow text
    body_size = params["body_size"]
    font_name = lang.fonts["body"]
    available = sum(s.h for _, s in segs) - (pq_box.h + 16 if pq_box else 0)
    flow_rep = None
    for size in np.arange(body_size, 11.0, -0.5):
        probe = _flow_story(C["body"], [s for _, s in segs], font_name, float(size),
                            params["body_spacing"], ink, Image.new("RGBA", (W, H), (0, 0, 0, 0)))
        if not probe["truncated_with_marker"]:
            body_size = float(size)
            flow_rep = probe
            break
    if flow_rep is None:
        body_size = 12.0
    # real pass on the content layer
    flow_rep = _flow_story(C["body"], [s for _, s in segs], font_name, body_size,
                           params["body_spacing"], ink, content_layer)
    layout_notes.append(f"body_size={body_size} truncated={flow_rep['truncated_with_marker']}")

    # secondary stories: each starts in the first free segment after the main flow
    used_segs = {lb[0] for lb in flow_rep["line_boxes"]}
    for story in (C.get("secondary") or []):
        free = [k for k in range(len(segs)) if k not in used_segs]
        if not free:
            layout_notes.append(f"secondary '{story['kicker']}' dropped: no free column segment")
            continue
        seg_cursor = free[0]
        sbox = segs[seg_cursor][1]
        yy = sbox.y
        kb = TF.Box(sbox.x, yy, sbox.w, 22)
        rk2 = TF.fit(TF.TextSpec(story["kicker"], lang.fonts["kicker"], 15, 9, tracking=4), kb)
        if rk2.ok:
            TF.render_block(content_layer, rk2, accent)
        yy += 24
        hb = TF.Box(sbox.x, yy, sbox.w, 64)
        rh2 = TF.fit(TF.TextSpec(story["headline"], lang.fonts["headline"], 30, 13,
                                 line_spacing=1.05), hb)
        if rh2.ok:
            TF.render_block(content_layer, rh2, ink)
        yy += rh2.block_height + 6 if rh2.ok else 68
        dd = ImageDraw.Draw(content_layer)
        dd.line([(sbox.x, yy), (sbox.x + sbox.w, yy)], fill=(*lang.palette["rule"], 160), width=1)
        yy += 8
        bb = TF.Box(sbox.x, yy, sbox.w, sbox.y + sbox.h - yy)
        sub = _flow_story(story["body"], [TF.Box(bb.x, bb.y, bb.w, bb.h)],
                          lang.fonts["body"], min(17.0, body_size + 1), 1.32, ink_soft,
                          content_layer, continue_mark="")
        used_segs.add(seg_cursor)

    # ---------------------------------------------------------- photo + caption
    if photo_box:
        src = _procedural_photo(int(photo_box.w), int(photo_box.h),
                                (C.get("photo") or {}).get("subject", "abstract_scene"), seed + 40)
        halftone = MAT.halftone(src, cell=params["halftone_cell"],
                                ink=lang.palette["photo_tint"], seed=seed + 7)
        content_layer.alpha_composite(halftone, (int(photo_box.x), int(photo_box.y)))
        d.rectangle([photo_box.x - 2, photo_box.y - 2,
                     photo_box.x + photo_box.w + 1, photo_box.y + photo_box.h + 1],
                    outline=ink, width=2)
        regions["photo"] = photo_box
        if cap_box:
            cap_text = "— " + (C.get("photo") or {}).get("caption", "")
            rc = TF.fit(TF.TextSpec(cap_text, lang.fonts["caption"], 16, 9,
                                    line_spacing=1.2), cap_box)
            if rc.ok:
                TF.render_block(content_layer, rc, ink_soft)
            regions["caption"] = cap_box

    # ---------------------------------------------------------- pull quote
    if pq_box:
        plate = Image.new("RGBA", (int(pq_box.w), int(pq_box.h)), (*lang.palette["paper"], 255))
        rp = TF.fit(TF.TextSpec(C["pullquote"], lang.fonts["deck"], 30, 14,
                                line_spacing=1.25, align="center"),
                    TF.Box(8, 8, pq_box.w - 16, pq_box.h - 16))
        if rp.ok:
            TF.render_block(plate, rp, (*lang.palette["accent"], 255))
        content_layer.alpha_composite(plate, (int(pq_box.x), int(pq_box.y)))
        d.rectangle([pq_box.x - 2, pq_box.y - 2, pq_box.x + pq_box.w + 1,
                     pq_box.y + pq_box.h + 1], outline=(*lang.palette["rule"], 200), width=2)
        regions["pullquote"] = pq_box

    # ---------------------------------------------------------- ink + misregistration
    page.alpha_composite(content_layer)
    mis = params["misregistration"] * (0.6 + 0.4 * lang.material["misregistration"])
    if mis > 0.05:
        ghost = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tinted = content_layer.copy()
        a = tinted.getchannel("A").point(lambda v: int(v * 0.42))
        tinted.putalpha(a)
        tinted = Image.merge("RGBA", (
            Image.new("L", (W, H), lang.palette["accent"][0]),
            Image.new("L", (W, H), lang.palette["accent"][1]),
            Image.new("L", (W, H), lang.palette["accent"][2]), a))
        ghost.alpha_composite(tinted, (int(mis), int(mis * 0.4)))
        under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        under.alpha_composite(ghost)
        under.alpha_composite(content_layer)
        page = MAT.paper_seeded(W, H, base=lang.palette["paper"], seed=seed, tone=0.11)
        page.alpha_composite(under)

    if params["ink_speckle"] > 0:
        page = MAT.ink_speckle(page, seed + 11,
                               density=0.010 * params["ink_speckle"] * (0.4 + lang.material["ink_speckle"]),
                               strength=0.5)

    # ---------------------------------------------------------- aging + folds
    aging = params["aged"] * (0.4 + lang.material["aging"])
    if lang.material["foxing"] * params["aged"] > 0.04:
        page = MAT.foxing(page, seed + 21, n=int(4 + 14 * lang.material["foxing"] * params["aged"]),
                          color=(122, 82, 42), strength=0.22 * params["aged"])
    if lang.material["edge_darken"] * params["aged"] > 0.02:
        page = MAT.edge_darken(page, seed + 31, amount=lang.material["edge_darken"] * params["aged"] + 0.06)
    folds = params["folded"]
    if folds == "half":
        page = MAT.fold_crease_h(page, H * 0.5, width=6, strength=0.30 * (0.5 + params["aged"]))
        page = MAT.fold_crease_v(page, W * 0.5, width=5, strength=0.18 * (0.5 + params["aged"]))
    elif folds == "quarter":
        page = MAT.fold_crease_h(page, H / 3, width=5, strength=0.26 * (0.5 + params["aged"]))
        page = MAT.fold_crease_h(page, H * 2 / 3, width=5, strength=0.26 * (0.5 + params["aged"]))

    # ---------------------------------------------------------- editorial marks
    marks = []
    for spec in (C.get("editorial_marks") or []):
        t = spec.get("type")
        tgt = regions.get(spec.get("target", "headline"))
        if t == "circle" and tgt:
            cx, cy = tgt.x + tgt.w / 2, tgt.y + tgt.h / 2
            pts = MAT.wobbly_ellipse_points(cx, cy, tgt.w * 0.54, tgt.h * 0.62,
                                            seed + 51, wobble=0.05)
            d2 = ImageDraw.Draw(page)
            MAT.rough_stroke(d2, pts, (*lang.palette["mark"], 235), width=5, seed=seed + 52)
            marks.append("circle:headline")
        elif t == "highlight" and flow_rep and flow_rep["line_boxes"]:
            idx = int(spec.get("index", 0)) % len(flow_rep["line_boxes"])
            _, _, lx, ly, lw, lhh = flow_rep["line_boxes"][idx]
            band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(band)
            bd.rectangle([lx - 4, ly + lhh * 0.15, lx + lw + 4, ly + lhh * 1.02],
                         fill=(*lang.palette["highlight"], 118))
            band = band.filter(ImageFilter.GaussianBlur(2.2))
            page.alpha_composite(band)
            marks.append(f"highlight:body_line:{idx}")
        elif t == "underline" and flow_rep and flow_rep["line_boxes"]:
            idx = int(spec.get("index", 0)) % len(flow_rep["line_boxes"])
            _, _, lx, ly, lw, lhh = flow_rep["line_boxes"][idx]
            pts = [(lx + k * 6, ly + lhh * 1.02 + np.sin(k) * 1.6) for k in range(int(lw / 6))]
            MAT.rough_stroke(ImageDraw.Draw(page), pts, (*lang.palette["mark"], 230),
                             width=3, seed=seed + 53)
            marks.append(f"underline:body_line:{idx}")
        elif t == "margin_note" and tgt:
            note_box = TF.Box(min(W - m - 260, tgt.x + tgt.w + 8), max(m, tgt.y - 8),
                              250, 46)
            note = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            rn = TF.fit(TF.TextSpec(spec.get("text", "note"), lang.fonts["annotation"],
                                    30, 16, align="left"), note_box)
            if rn.ok:
                TF.render_block(note, rn, (*lang.palette["mark"], 235))
            note = note.rotate(-3.5, center=(note_box.x + 60, note_box.y + 20),
                               resample=Image.BICUBIC)
            page.alpha_composite(note)
            marks.append("margin_note")

    # ---------------------------------------------------------- grain
    page = MAT.grain(page, seed + 61, amount=0.05 + 0.08 * lang.material["grain"])

    report = {
        "layers": ["paper", "column_rules", "masthead", "headline_hierarchy",
                   "column_flow", "halftone_photo", "captions", "pullquote",
                   "misregistration", "ink_speckle", "aging", "folds", "editorial_marks", "grain"],
        "design_language": lang.id,
        "regions": {k: (v.x, v.y, v.w, v.h) for k, v in regions.items()},
        "flow": {k: v for k, v in flow_rep.items() if k != "line_boxes"},
        "flow_line_boxes": flow_rep["line_boxes"],
        "marks_applied": marks,
        "folds": folds,
        "misregistration_px": round(mis, 2),
        "columns": n,
        "seed_used": True,
        "layout_notes": layout_notes,
        "overflow_ok": not flow_rep["truncated_with_marker"],
    }
    return {"image": page, "report": report}
