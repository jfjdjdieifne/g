#!/usr/bin/env python3
"""assetforge.design_language — minimum viable design-language interface (Phase 5).

A DesignLanguage is a PARAMETER OBJECT (palette roles, font roles, material behavior,
geometry, motion defaults). Recipes consume it — same semantic purpose, visibly
different identities. Deliberately avoids one generic look (dark bg + gold + red).
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class DesignLanguage:
    id: str
    description: str
    palette: dict = field(default_factory=dict)
    fonts: dict = field(default_factory=dict)
    material: dict = field(default_factory=dict)
    geometry: dict = field(default_factory=dict)
    motion: dict = field(default_factory=dict)


LANGUAGES = {
    # 1) ARCHIVAL DOCUMENTARY — warm sepia paper, high-contrast historical print,
    #    heavy aging/foxing, serif masthead, handwritten editorial marks.
    "archival_documentary": DesignLanguage(
        id="archival_documentary",
        description="Early-20th-century broadsheet: warm aged paper, oxblood accents, serif voice.",
        palette={
            "paper": (233, 219, 188), "ink": (40, 31, 23), "accent": (156, 38, 30),
            "accent2": (86, 62, 38), "rule": (78, 58, 40), "photo_tint": (58, 44, 30),
            "mark": (170, 44, 34), "highlight": (226, 196, 92),
        },
        fonts={
            "masthead": "PlayfairDisplay-Variable.ttf", "headline": "PlayfairDisplay-Variable.ttf",
            "deck": "PlayfairDisplay-Variable.ttf", "body": "Oswald-Variable.ttf",
            "caption": "Oswald-Variable.ttf", "kicker": "BebasNeue-Regular.ttf",
            "annotation": "Caveat.ttf",
        },
        material={"aging": 0.75, "foxing": 0.7, "grain": 0.55, "misregistration": 1.6,
                  "ink_speckle": 0.5, "edge_darken": 0.35, "fold_style": "half"},
        geometry={"rule_weight": 3, "gutter": 26, "masthead_rules": "double",
                  "corner_radius": 2, "column_min": 180},
        motion={"entry": "unfold_and_settle", "reveal_style": "editorial_marks"},
    ),

    # 2) SCIENTIFIC PUBLICATION — cool white stock, blue-black ink, teal accent,
    #    clean hairlines, mono data voice, almost no aging.
    "scientific_publication": DesignLanguage(
        id="scientific_publication",
        description="Modern research bulletin: cool white stock, blue-black ink, mono voice, clean rules.",
        palette={
            "paper": (246, 247, 249), "ink": (26, 33, 45), "accent": (0, 102, 153),
            "accent2": (0, 140, 130), "rule": (150, 160, 172), "photo_tint": (30, 60, 90),
            "mark": (0, 110, 160), "highlight": (120, 200, 220),
        },
        fonts={
            "masthead": "Oswald-Variable.ttf", "headline": "Oswald-Variable.ttf",
            "deck": "IBMPlexMono-Regular.ttf", "body": "IBMPlexMono-Regular.ttf",
            "caption": "IBMPlexMono-Regular.ttf", "kicker": "IBMPlexMono-Bold.ttf",
            "annotation": "IBMPlexMono-Regular.ttf",
        },
        material={"aging": 0.06, "foxing": 0.0, "grain": 0.25, "misregistration": 0.4,
                  "ink_speckle": 0.12, "edge_darken": 0.08, "fold_style": "none"},
        geometry={"rule_weight": 1, "gutter": 30, "masthead_rules": "single",
                  "corner_radius": 0, "column_min": 200},
        motion={"entry": "precise_slide", "reveal_style": "data_highlight"},
    ),

    # 3) FINANCIAL REPORTING — cream-grey newsprint, navy-black ink, restrained red/green
    #    data accents, condensed display voice, light press misregistration.
    "financial_reporting": DesignLanguage(
        id="financial_reporting",
        description="Market press: cream-grey stock, navy ink, condensed display, red/green data accents.",
        palette={
            "paper": (240, 236, 227), "ink": (22, 28, 40), "accent": (150, 28, 30),
            "accent2": (22, 102, 64), "rule": (66, 72, 84), "photo_tint": (40, 48, 62),
            "mark": (150, 32, 32), "highlight": (232, 204, 120),
        },
        fonts={
            "masthead": "BebasNeue-Regular.ttf", "headline": "BebasNeue-Regular.ttf",
            "deck": "Oswald-Variable.ttf", "body": "Oswald-Variable.ttf",
            "caption": "Oswald-Variable.ttf", "kicker": "IBMPlexMono-Bold.ttf",
            "annotation": "Caveat.ttf",
        },
        material={"aging": 0.22, "foxing": 0.12, "grain": 0.4, "misregistration": 1.0,
                  "ink_speckle": 0.3, "edge_darken": 0.18, "fold_style": "quarter"},
        geometry={"rule_weight": 2, "gutter": 22, "masthead_rules": "double",
                  "corner_radius": 1, "column_min": 170},
        motion={"entry": "slide_and_fold", "reveal_style": "number_pulse"},
    ),

    # neutral fallback (uses explicit params only)
    "default": DesignLanguage(
        id="default",
        description="Neutral fallback — params define everything.",
        palette={"paper": (238, 228, 205), "ink": (35, 30, 25), "accent": (150, 40, 30),
                 "accent2": (60, 60, 60), "rule": (90, 75, 60), "photo_tint": (60, 50, 40),
                 "mark": (170, 50, 40), "highlight": (225, 200, 110)},
        fonts={"masthead": "PlayfairDisplay-Variable.ttf", "headline": "BebasNeue-Regular.ttf",
               "deck": "Oswald-Variable.ttf", "body": "Oswald-Variable.ttf",
               "caption": "Oswald-Variable.ttf", "kicker": "BebasNeue-Regular.ttf",
               "annotation": "Caveat.ttf"},
        material={"aging": 0.35, "foxing": 0.25, "grain": 0.45, "misregistration": 0.8,
                  "ink_speckle": 0.3, "edge_darken": 0.2, "fold_style": "none"},
        geometry={"rule_weight": 2, "gutter": 24, "masthead_rules": "single",
                  "corner_radius": 4, "column_min": 180},
        motion={"entry": "fly_in", "reveal_style": "highlight"},
    ),
}


def get(lang_id: str) -> DesignLanguage:
    return LANGUAGES.get(lang_id, LANGUAGES["default"])


def known_ids() -> list:
    return sorted(LANGUAGES)
