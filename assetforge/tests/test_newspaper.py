"""Newspaper family tests — Phase 4 vertical slice."""
import pytest

from assetforge.registry import default_registry


@pytest.fixture(scope="module")
def reg():
    return default_registry()


@pytest.fixture(scope="module")
def page(rep=None):
    return None


def _render(reg, params=None, content=None, seed=1914):
    return reg.render(reg.create("newspaper.front_page.v1", params, content or {}, seed=seed))


def test_newspaper_renders(reg):
    out = _render(reg)
    img = out["image"]
    assert img.size == (1240, 1660)
    rep = out["report"]
    assert rep["design_language"] == "archival_documentary"
    assert "column_flow" in rep["layers"] and "halftone_photo" in rep["layers"]


def test_three_variations_are_distinct(reg):
    a = _render(reg, seed=1)
    b = _render(reg, {"columns": 4, "photo_anchor": "banner", "folded": "quarter"}, seed=2)
    c = _render(reg, {"columns": 3, "photo": False, "design_language": "scientific_publication",
                      "folded": "none"}, seed=3)
    fa, fb, fc = (reg.fingerprint(x["image"]) for x in (a, b, c))
    assert len({fa, fb, fc}) == 3


def test_determinism(reg):
    assert reg.fingerprint(_render(reg, seed=7)["image"]) == reg.fingerprint(_render(reg, seed=7)["image"])


def test_seed_changes_materials(reg):
    assert reg.fingerprint(_render(reg, seed=5)["image"]) != reg.fingerprint(_render(reg, seed=6)["image"])


def test_body_flow_reported(reg):
    rep = _render(reg)["report"]
    assert rep["flow"]["lines_total"] > 10
    assert "truncated_with_marker" in rep["flow"]


def test_no_silent_clipping_extreme_content(reg):
    huge = {"body": " ".join(["word"] * 2000)}
    rep = _render(reg, content=huge)["report"]
    if rep["flow"]["truncated_with_marker"]:
        assert rep["overflow_ok"] is False      # explicit failure, visible CONTINUED marker
    else:
        assert rep["overflow_ok"] is True       # or it genuinely fits at 12pt


def test_design_language_changes_identity(reg):
    pal = {}
    for lang in ("archival_documentary", "scientific_publication", "financial_reporting"):
        img = _render(reg, {"design_language": lang}, seed=9)["image"]
        pal[lang] = img.getpixel((8, 8))[:3]
    assert len(set(pal.values())) == 3          # three different paper stocks


def test_misregistration_flag_changes_pixels(reg):
    off = _render(reg, {"misregistration": 0.0}, seed=11)
    on = _render(reg, {"misregistration": 2.5}, seed=11)
    assert reg.fingerprint(off["image"]) != reg.fingerprint(on["image"])


def test_fold_creases_present(reg):
    flat = _render(reg, {"folded": "none", "aged": 0.0}, seed=13)["image"]
    folded = _render(reg, {"folded": "half", "aged": 0.0}, seed=13)["image"]
    y = 1660 // 2
    row_flat = [flat.getpixel((x, y))[:3] for x in range(200, 1000, 100)]
    row_fold = [folded.getpixel((x, y))[:3] for x in range(200, 1000, 100)]
    assert row_flat != row_fold                  # crease shading on the fold line


def test_semantic_content_drives_not_params(reg):
    h1 = reg.create("newspaper.front_page.v1", content={"headline": "ONE"}, seed=17)
    h2 = reg.create("newspaper.front_page.v1", content={"headline": "TWO VERY DIFFERENT HEADLINE"},
                    seed=17)
    assert h1.params == h2.params
    assert reg.fingerprint(reg.render(h1)["image"]) != reg.fingerprint(reg.render(h2)["image"])


def test_photo_toggle(reg):
    withp = _render(reg, {"photo": True}, seed=19)
    without = _render(reg, {"photo": False}, seed=19)
    assert reg.fingerprint(withp["image"]) != reg.fingerprint(without["image"])
    assert "photo" in withp["report"]["regions"]


def test_marks_applied(reg):
    rep = _render(reg)["report"]
    assert any(m.startswith("circle") for m in rep["marks_applied"])
    assert any(m.startswith("highlight") for m in rep["marks_applied"])
    assert any(m.startswith("margin_note") for m in rep["marks_applied"])
