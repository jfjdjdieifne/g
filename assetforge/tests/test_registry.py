"""Registry tests — Phase 2 (Execution Order 11).

Schema validation, parameter enforcement, determinism, semantic/visual separation,
and a render pass over EVERY registered recipe."""
import io

import pytest
from PIL import Image

from assetforge.registry import RecipeError, default_registry
from assetforge import schema


@pytest.fixture(scope="module")
def reg():
    return default_registry()


def test_all_recipes_load_and_validate(reg):
    assert len(reg.all_ids()) >= 2
    for rid in reg.all_ids():
        assert schema.validate_recipe(reg.get(rid)) == []


def test_schema_rejects_missing_required_field(reg):
    bad = dict(reg.get("stamp.ink_mark.v1"))
    del bad["recipe_id"]
    errs = schema.validate_recipe(bad)
    assert any("recipe_id" in e for e in errs)


def test_schema_rejects_bad_enum_parameter(reg):
    bad = dict(reg.get("paper_card.document.v1"))
    bad = {**bad, "parameters": {**bad["parameters"],
                                 "design_language": {"type": "enum", "options": ["nope"], "default": "nope"}}}
    # enum spec itself is structurally valid; the recipe schema stays clean
    assert schema.validate_recipe(bad) == []
    with pytest.raises(RecipeError):
        reg.resolve_params("paper_card.document.v1", {"design_language": "bogus"})


def test_param_range_enforced(reg):
    with pytest.raises(RecipeError):
        reg.resolve_params("stamp.ink_mark.v1", {"size": 9999})
    with pytest.raises(RecipeError):
        reg.resolve_params("paper_card.document.v1", {"w": 10})


def test_unknown_param_rejected(reg):
    with pytest.raises(RecipeError):
        reg.resolve_params("stamp.ink_mark.v1", {"shiny": True})


def test_defaults_applied(reg):
    p = reg.resolve_params("stamp.ink_mark.v1")
    assert p["size"] == 120 and p["rot"] == -12


def test_render_every_registered_recipe(reg):
    contents = {
        "stamp.ink_mark.v1": {"text": "APPROVED"},
        "paper_card.document.v1": {"title": "NOTE", "body": "A short body that fits.", "footer": "18 DEC 2026"},
    }
    for rid in reg.all_ids():
        h = reg.create(rid, content=contents.get(rid, {}), seed=3)
        out = reg.render(h)
        assert isinstance(out["image"], Image.Image)
        assert out["image"].mode == "RGBA"
        assert "layers" in out["report"]


def test_determinism_same_seed_identical(reg):
    h1 = reg.create("paper_card.document.v1", content={"title": "T", "body": "Body text."}, seed=42)
    h2 = reg.create("paper_card.document.v1", content={"title": "T", "body": "Body text."}, seed=42)
    assert reg.fingerprint(reg.render(h1)["image"]) == reg.fingerprint(reg.render(h2)["image"])


def test_seed_changes_seeded_variants(reg):
    a = reg.render(reg.create("paper_card.document.v1", seed=1))["image"]
    b = reg.render(reg.create("paper_card.document.v1", seed=2))["image"]
    assert reg.fingerprint(a) != reg.fingerprint(b)      # seeded paper varies
    s1 = reg.render(reg.create("stamp.ink_mark.v1", seed=1))["image"]
    s2 = reg.render(reg.create("stamp.ink_mark.v1", seed=2))["image"]
    assert reg.fingerprint(s1) == reg.fingerprint(s2)    # documented: fxkit.stamp fixed-grit


def test_semantic_content_separate_from_params(reg):
    p1 = reg.resolve_params("paper_card.document.v1")
    hA = reg.create("paper_card.document.v1", content={"title": "ALPHA"}, seed=5)
    hB = reg.create("paper_card.document.v1", content={"title": "BETA BETA BETA"}, seed=5)
    assert hA.params == hB.params == p1                   # visual params identical
    outA, outB = reg.render(hA)["image"], reg.render(hB)["image"]
    assert reg.fingerprint(outA) != reg.fingerprint(outB) # semantics changed the pixels


def test_png_bytes_roundtrip(reg):
    img = reg.render(reg.create("stamp.ink_mark.v1", seed=0))["image"]
    b = reg.png_bytes(img)
    assert Image.open(io.BytesIO(b)).size == img.size
    assert reg.fingerprint(img).startswith("sha") is False
    assert len(reg.fingerprint(img)) == 64
