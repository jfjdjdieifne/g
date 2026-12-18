"""Design-language interface tests — Phase 5 (Execution Order 11)."""
import pytest

from assetforge import design_language as DL
from assetforge.registry import default_registry

REQUIRED_ROLES = {"paper", "ink", "accent", "accent2", "rule", "photo_tint", "mark", "highlight"}
REQUIRED_FONTS = {"masthead", "headline", "deck", "body", "caption", "kicker", "annotation"}
THREE = ("archival_documentary", "scientific_publication", "financial_reporting")


def test_three_identities_complete():
    for lid in THREE:
        lang = DL.get(lid)
        assert REQUIRED_ROLES <= set(lang.palette), lid
        assert REQUIRED_FONTS <= set(lang.fonts), lid
        assert "aging" in lang.material and "misregistration" in lang.material
        assert "rule_weight" in lang.geometry and "entry" in lang.motion


def test_identities_are_distinct():
    papers = {DL.get(l).palette["paper"] for l in THREE}
    inks = {DL.get(l).palette["ink"] for l in THREE}
    accents = {DL.get(l).palette["accent"] for l in THREE}
    assert len(papers) == 3 and len(inks) == 3 and len(accents) == 3
    mastheads = {DL.get(l).fonts["masthead"] for l in THREE}
    bodies = {DL.get(l).fonts["body"] for l in THREE}
    assert len(mastheads) >= 2 and len(bodies) >= 2   # not one voice everywhere


def test_no_single_generic_identity():
    # the mission bans one generic dark+gold+red identity repeated; ensure material axes differ
    agings = [DL.get(l).material["aging"] for l in THREE]
    assert max(agings) - min(agings) > 0.4
    mis = [DL.get(l).material["misregistration"] for l in THREE]
    assert max(mis) - min(mis) > 0.5


def test_registry_recipes_resolve_all_languages():
    reg = default_registry()
    for rid in reg.all_ids():
        for lid in reg.get(rid)["design_languages"]:
            lang = DL.get(lid)
            assert lang.id in DL.known_ids()
    for lid in THREE:
        params = reg.resolve_params("newspaper.front_page.v1", {"design_language": lid})
        assert params["design_language"] == lid


def test_same_recipe_same_semantics_distinct_outputs():
    from assetforge.registry import default_registry
    reg = default_registry()
    content = {"headline": "IDENTICAL MEANING ACROSS IDENTITIES", "body": "Same words."}
    fps = []
    for lid in THREE:
        out = reg.render(reg.create("paper_card.document.v1",
                                    {"design_language": lid},
                                    {"title": content["headline"], "body": content["body"]},
                                    seed=42))
        fps.append(reg.fingerprint(out["image"]))
    assert len(set(fps)) == 3
