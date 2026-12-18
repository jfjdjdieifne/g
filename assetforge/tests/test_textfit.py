"""Unit tests — Phase 1 text-fit engine (Execution Order 11).

Covers: long text, short text, multilingual, narrow cards, extreme content,
min-size floor, no-silent-clip, tracking/spacing/alignment, mixed roles,
post-composite overflow detection."""
import pytest
from assetforge.textfit import (Box, BlockJob, TextSpec, fit, fit_and_render, text_width,
                                FontBook, shape_text)

MONO = "IBMPlexMono-Regular.ttf"
OSW = "Oswald-Variable.ttf"
DEJA = "DejaVuSans.ttf"
ARAB = "NotoNaskhArabic-Regular.ttf"

LONG = ("Hypothesis H2 predicted a four second decay constant but the measured "
        "value across twelve independent trials was significantly lower and the "
        "gap exceeds the calibrated instrument error band in every run.")
SHORT = "OK"
EXTREME = "SUPERCALIFRAGILISTICEXPIALIDOCIOUS" * 4   # one huge unbroken token


def test_long_text_fits_wrapped():
    r = fit(TextSpec(LONG, MONO, 28, 10), Box(0, 0, 400, 300))
    assert r.ok and r.size is not None
    assert r.size >= 10 and r.size <= 28
    assert len(r.lines) > 2
    assert r.block_width <= 400.5 and r.block_height <= 300.5


def test_short_text_keeps_max_size():
    r = fit(TextSpec(SHORT, MONO, 30, 10), Box(0, 0, 400, 300))
    assert r.ok and r.size == 30


def test_narrow_card_wraps_many_lines():
    r = fit(TextSpec(LONG, MONO, 22, 9), Box(0, 0, 120, 400))
    assert r.ok and r.size is not None
    assert len(r.lines) >= 6
    assert r.block_width <= 120.5


def test_extreme_word_hard_broken():
    r = fit(TextSpec(EXTREME, MONO, 24, 8), Box(0, 0, 150, 500))
    assert r.ok and len(r.lines) >= 2
    assert r.block_width <= 150.5


def test_min_size_failure_is_explicit_not_silent():
    r = fit(TextSpec(LONG * 3, MONO, 20, 10), Box(0, 0, 80, 60))
    assert r.ok is False
    assert r.size is None                      # never shrinks below size_min
    assert "cannot_fit_at_min_size" in r.reason
    assert r.overflow_h > 0                    # measured overflow reported
    assert any("NOT clipped" in n for n in r.notes)


def test_fixed_size_overflow_reported():
    spec = TextSpec(LONG, MONO, 24, 24)        # min == max: no auto-fit possible
    r = fit(spec, Box(0, 0, 200, 60))
    assert r.ok is False


def test_degenerate_box_rejected():
    r = fit(TextSpec("hello", MONO, 20, 10), Box(0, 0, 0, 100))
    assert r.ok is False and r.reason == "degenerate_box"


def test_alignment_modes_render():
    for align in ("left", "center", "right", "justify"):
        rep = fit_and_render((600, 200), [BlockJob(
            TextSpec("alpha beta gamma delta epsilon zeta", MONO, 22, 10, align=align),
            Box(20, 20, 400, 120))])
        assert rep["ok"], (align, rep["failed"])
        assert rep["layer"].getbbox() is not None


def test_tracking_widens_lines():
    spec0 = TextSpec("WWI 1914", OSW, 40, 10, tracking=0)
    spec1 = TextSpec("WWI 1914", OSW, 40, 10, tracking=8)
    f = FontBook.get(OSW, 40)
    assert text_width("WWI 1914", f, 8) > text_width("WWI 1914", f, 0)


def test_line_spacing_changes_height():
    r0 = fit(TextSpec(LONG, MONO, 24, 10, line_spacing=1.0), Box(0, 0, 300, 500))
    r1 = fit(TextSpec(LONG, MONO, 24, 10, line_spacing=1.8), Box(0, 0, 300, 500))
    assert r0.ok and r1.ok
    assert r1.block_height > r0.block_height


def test_multilingual_accents():
    r = fit(TextSpec("Café naïve résumé — Żółć gęślą jaźń Ærøskøbing", DEJA, 26, 10),
            Box(0, 0, 360, 200))
    assert r.ok and r.lines


def test_multilingual_arabic():
    s, notes = shape_text("الحرب العالمية الأولى", "arabic")
    assert isinstance(s, str) and s
    r = fit(TextSpec("الحرب العالمية الأولى وقعت في عام 1914", ARAB, 26, 10,
                     language="arabic"), Box(0, 0, 360, 160))
    assert r.ok                     # must fit either shaped or with the fallback note
    assert r.lines


def test_mixed_roles_one_asset():
    rep = fit_and_render((760, 400), [
        BlockJob(TextSpec("RESULT VS THEORY", OSW, 64, 26, align="left"), Box(40, 30, 680, 90)),
        BlockJob(TextSpec(LONG, MONO, 20, 11, align="left"), Box(40, 140, 680, 170)),
        BlockJob(TextSpec("FIG. 3 — instrument drift corrected", MONO, 14, 9, align="right"),
                 Box(40, 330, 680, 40)),
    ])
    assert rep["ok"], (rep["failed"], rep["overflowed"])
    assert len(rep["results"]) == 3 and all(r.ok for r in rep["results"])


def test_post_composite_overflow_detection():
    # deliberately put a small box where ink must overflow it
    rep = fit_and_render((600, 300), [BlockJob(
        TextSpec("OVERFLOW", MONO, 200, 200), Box(10, 10, 60, 30))])
    assert rep["ok"] is False       # fit fails first -> explicit
    # and a sneaky case: fitted block drawn, then overflow measured
    rep2 = fit_and_render((600, 300), [BlockJob(
        TextSpec("measure me", MONO, 40, 10), Box(10, 10, 300, 80))])
    assert rep2["ok"]
    assert rep2["results"][0].post_overflow is not None
    assert rep2["results"][0].post_overflow["outside"] <= 1.0


def test_valign_middle_centers_ink():
    rep = fit_and_render((400, 300), [BlockJob(
        TextSpec("MID", MONO, 30, 10, valign="middle"), Box(0, 0, 400, 300))])
    ink = rep["layer"].getbbox()
    cy = (ink[1] + ink[3]) / 2
    assert abs(cy - 150) < 40
