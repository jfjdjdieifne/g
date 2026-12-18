#!/usr/bin/env python3
"""assetforge.builders — builders bound to recipe ids.

Contract: fn(params, content, seed, rng) -> {"image": RGBA, "report": {...}}
  * params  = resolved VISUAL parameters (registry-validated)
  * content = SEMANTIC content (words/meaning) — never mixed into params
  * seed/rng = deterministic construction randomness
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from . import design_language as DL
from . import materials as MAT


def _color(s: str, fallback=(0, 0, 0)):
    try:
        r, g, b = (int(x) for x in str(s).split(","))
        return (r, g, b)
    except Exception:
        return fallback


# --------------------------------------------------------------------- stamp
def build_stamp(params, content, seed, rng):
    from . import fxadapter
    fx = fxadapter.fxkit()
    text = str(content.get("text") or params.get("text") or "SAMPLE")
    img = fx.stamp(text, size=params["size"], color=_color(params["color"], (214, 30, 36)),
                   rot=params["rot"], w_pad=params["w_pad"])
    return {
        "image": img,
        "report": {
            "layers": ["type_layer", "rounded_border", "ink_grit"],
            "text": text,
            "renderer": "fxkit.stamp (WWI snapshot, read-only reuse)",
            "seed_used": False,
            "note": "fxkit.stamp is internally fixed-grit; deterministic. "
                    "Variation comes from parameters (text/size/color/rot/w_pad).",
        },
    }


# ----------------------------------------------------------------- paper card
def build_paper_card(params, content, seed, rng):
    from . import fxadapter
    from . import textfit as TF
    fx = fxadapter.fxkit()
    lang = DL.get(params["design_language"])
    w, h = int(params["w"]), int(params["h"])
    ink = (*lang.palette["ink"], 255)
    edge = _color(params["edge"], lang.palette["rule"])

    if params["seeded_paper"]:
        card = MAT.paper_seeded(w, h, base=_color(params["tint"], lang.palette["paper"]), seed=seed)
        mask = fx.rounded(w, h, params["radius"], (255, 255, 255, 255)).getchannel("A")
        card.putalpha(mask)
        d = ImageDraw.Draw(card)
        d.rounded_rectangle([3, 3, w - 4, h - 4], params["radius"],
                            outline=(*edge, 140), width=max(2, params["edge_width"]))
    else:
        card = fx.paper_card(w, h, tint=_color(params["tint"], lang.palette["paper"]),
                             r=params["radius"], edge=edge)

    text_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pad = params["margin"]
    jobs = []
    title = str(content.get("title") or "")
    body = str(content.get("body") or "")
    footer = str(content.get("footer") or "")

    y = pad
    regions = {}
    if title:
        b = TF.Box(pad, y, w - 2 * pad, int(h * 0.20))
        spec = TF.TextSpec(title, lang.fonts["headline"], params["max_title"],
                           max(12, params["max_title"] // 2.6), align="left",
                           line_spacing=1.06)
        jobs.append(TF.BlockJob(spec, b, ink))
        regions["title"] = b
        y = b.y + b.h + pad * 0.5
    if body:
        b = TF.Box(pad, y, w - 2 * pad, h - y - pad - (int(h * 0.12) if footer else pad))
        spec = TF.TextSpec(body, lang.fonts["body"], params["max_body"],
                           max(9, params["max_body"] // 2), align="left",
                           line_spacing=params["body_spacing"])
        jobs.append(TF.BlockJob(spec, b, ink))
        regions["body"] = b
    if footer:
        b = TF.Box(pad, h - pad - int(h * 0.09), w - 2 * pad, int(h * 0.09))
        spec = TF.TextSpec(footer, lang.fonts["caption"], max(10, params["max_body"] * 0.72),
                           max(8, params["max_body"] // 2.4), align="right")
        jobs.append(TF.BlockJob(spec, b, (*lang.palette["rule"], 255)))
        regions["footer"] = b

    fitrep = TF.fit_and_render((w, h), jobs)
    text_layer = fitrep["layer"]

    layers = ["paper", "edge", "text_title", "text_body", "text_footer"]
    stamp_text = str(content.get("stamp_text") or "")
    if stamp_text:
        st = fx.stamp(stamp_text, size=params["stamp_size"],
                      color=_color(params["stamp_color"], lang.palette["accent"]),
                      rot=params["stamp_rot"])
        card.alpha_composite(st, (w - st.width - pad, h - st.height - pad))
        layers.append("stamp")

    card.alpha_composite(text_layer)
    if params["ink_speckle"] > 0:
        card = MAT.ink_speckle(card, seed + 5, density=0.012 * params["ink_speckle"],
                               strength=0.5)
        layers.append("ink_speckle")

    layout_report = {}
    for name, r in zip([k for k, v in (("title", title), ("body", body), ("footer", footer)) if v],
                       fitrep["results"]):
        layout_report[name] = {"ok": r.ok, "size": r.size, "post_overflow": r.post_overflow}

    return {
        "image": card,
        "report": {
            "layers": layers,
            "design_language": lang.id,
            "regions": {k: (v.x, v.y, v.w, v.h) for k, v in regions.items()},
            "layout": layout_report,
            "overflow_ok": fitrep["ok"],
            "seed_used": True,
        },
    }


# --------------------------------------------------------------- registration
def register_all(reg):
    reg.register_builder("stamp.ink_mark.v1", build_stamp)
    reg.register_builder("paper_card.document.v1", build_paper_card)
    if "newspaper.front_page.v1" in reg.recipes:          # added in Phase 4
        from . import newspaper
        reg.register_builder("newspaper.front_page.v1", newspaper.build_newspaper)
