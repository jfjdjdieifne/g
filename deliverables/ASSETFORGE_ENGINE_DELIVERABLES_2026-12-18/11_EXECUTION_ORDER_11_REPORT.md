# EXECUTION ORDER 11 — ENGINEERING REPORT
**Universal Editorial Graphic Asset Engine · foundation + newspaper vertical slice**
Date 2026-12-18 · isolated R&D area `video_studio/assetforge/` · all evidence under `assetforge/evidence/`
Protected areas verified untouched: WWI snapshot `engine_src/explainer_engine/`, production engine
`engine_src/repo/`, approved V5/V6 outputs.

---

## 1. GENUINELY IMPLEMENTED (code + tests + rendered evidence)

### Phase 1 — Text-fit engine ✅ IMPLEMENTED
`assetforge/textfit.py` — measured (real PIL font metrics), auto-wrapping (greedy + hard char-break),
auto-fit in [size_min..size_max] (largest fitting size — hierarchy preserved), tracking / line-spacing /
margins / alignment (left/center/right/justify) / valign, mixed-role multi-block layouts, Arabic
reshaping+bidi (installed `arabic-reshaper`+`python-bidi`), **post-composite ink-bbox overflow check**,
and explicit `LayoutFailure` (`cannot_fit_at_min_size` + measured overflow) — text is NEVER silently
clipped or shrunk below the configured minimum.
- **Tests:** `tests/test_textfit.py` — 15/15 ✅ (long/short/narrow/extreme-token/multilingual-Latin+Arabic/
  min-size failure/fixed-size overflow/degenerate box/tracking/spacing/alignment/mixed roles/post-composite).
- **PNG before/after:** `evidence/p1_textfit/A2_BEFORE_AFTER.png` (before: 4 lines cross the card edge,
  measured overflow 4×~190px; after: all contained, post_overflow=0). Corrected card:
  `A2_AFTER_textfit.png`; machine proof: `p1_overflow_report.json`.

### Phase 2 — Recipe Registry ✅ IMPLEMENTED
`assetforge/registry.py` + `schema.py` + `builders.py` + `recipes/*.json` + `fxadapter.py`.
- Recipes = schema-validated generative specs (family, semantic_purpose, recipe_id, parameter specs with
  ranges, ordered layers, typography rules, material rules, design-language compatibility, behaviors,
  renderer, provenance, limitations, rendered examples). **No finished composition is stored as a template.**
- Semantic `content` is passed separately from visual `params` (test proves identical params + different
  content → different pixels).
- Deterministic `BuildHandle{params, content, seed, rng}` — same seed → byte-identical PNG
  (sha256 fingerprint test). fxkit.stamp documented as internally fixed-grit in its limitations.
- fxkit/mapkit reused read-only via `fxadapter` (symlink guard only; zero rewrites of WWI code).
- Schema validator rejects missing/unknown/wrong-type/out-of-range/enum violations.
- **Tests:** `tests/test_registry.py` — 11/11 ✅ (incl. render-every-registered-recipe).
- **PNG:** `evidence/p2_registry/P2_parameter_seed_language_variations.png` — stamps varied purely by
  parameters (text/color/size/rot), paper_card seed 1 vs 2, design-language previews.
  `p2_registry_report.json` + full pytest log.

### Phase 3 — Provisional taxonomy ✅ DOCUMENTED (working, not frozen)
`assetforge/taxonomy.json` (machine-readable source of truth) → `docs/TAXONOMY_PROVISIONAL.md` (generated).
**64 families** across 5 categories (A archival props 18, B editorial info-graphics 18, C map/geo 10,
D symbolic 10, E typographic 8): **EXISTS=14 · EXTEND=15 · NEW=35**. Status rule enforced: a visually
similar image is never grounds for EXISTS. Each entry: semantic purpose, construction layers, behaviors,
notes. Newspaper row flipped NEW→EXISTS after the Phase-4 build (working document updated).

### Phase 4 — Newspaper family vertical slice ✅ IMPLEMENTED + RENDERED + ANIMATED
`assetforge/newspaper.py` (builder) + `recipes/newspaper.front_page.v1.json` + `anim.py` (motion).
Genuine print engineering — NOT text-on-rectangle:
masthead with double rules + dateline/price/volume rows → headline hierarchy (kicker/headline/deck/byline
all textfit-contained) → N-column grid with hairline rules → **segment-based column flow** (story wraps and
flows column-major around photo/pullquote holes) → **procedural halftone photo** (seeded scene → grayscale
→ rotated dot screen in photo-tint ink) → captions with em-dash leaders → pull-quote overlay plate →
**CMY-style misregistration** (accent-tinted ghost under ink layer) → ink speckle voids → foxing + edge
aging → **fold creases (h+v shading)** → editorial marks (wobbly multi-pass pencil circle, translucent
highlight, Caveat margin note) → grain. Body auto-fits size so the story fits; if impossible at 12pt a
VISIBLE "CONTINUED ON PAGE 6" marker is printed and `overflow_ok=false` (never silent).
- **3 visually distinct outputs** (content AND layout AND identity all differ):
  1. `evidence/p4_newspaper/NEWSPAPER_1_war_1914_ARCHIVAL.png` — 1914 war, archival sepia, broadsheet,
     5 cols, top-right halftone crowd photo, hand-drawn red circle + highlight + margin note, half-fold.
  2. `NEWSPAPER_2_crash_1929_FINANCIAL.png` — 1929 crash, financial cream/navy, tabloid, 4 cols,
     banner photo, underline+highlight marks, quarter-fold.
  3. `NEWSPAPER_3_science_2026_SCIENTIFIC.png` — 2026 particle result, scientific white/teal, compact,
     3 cols, mid-left photo, data-highlight + margin note, no folds.
  All three: `overflow_ok: true` (`p4_render_reports.json`).
- **MP4 evidence:** `evidence/p4_newspaper/anim/newspaper_unfold_reveal.mp4` — 7.0s, 1280×720, 24fps,
  168 frames (1.3–4.4MB). Motion is REAL geometry (homography projection solved per frame —
  `test_homography_inverse_roundtrip` exact): perspective entry (animated canvas quad) → **UNFOLD**
  (fold-factor geometry: the folded half's outer edge physically expands from the crease, crease shading
  fades) → camera tilt/zoom nudge → narrative reveal order (highlight band sweeps headline → pencil
  circle drawn by arc-length growth → margin note clip-wipes on) → settle. Keyframes:
  `anim/keyframes_sheet.png` (6 phases verified visually).
- **Tests:** `tests/test_newspaper.py` 12/12 ✅ + `tests/test_anim.py` 5/5 ✅ (identity warp, perspective,
  cam-quad motion, homography round-trip, fold-factor geometry).
- **Known limitations (honest):** no page-curl physics (fold = geometry + shading); photos are procedural
  halftone stand-ins (documented in recipe limitations); secondary stories start at the first free column
  segment (jump-lines are textual); scene background is a plain dark stage (no fxkit stage in anim).

### Phase 5 — Design-language compatibility ✅ IMPLEMENTED + TESTED
`assetforge/design_language.py` — parameter objects (palette roles: paper/ink/accent/accent2/rule/
photo_tint/mark/highlight; font roles: masthead/headline/deck/body/caption/kicker/annotation; material:
aging/foxing/grain/misregistration/ink_speckle/edge_darken/fold_style; geometry; motion).
3 identities required + neutral default:
`archival_documentary` (sepia/oxblood, Playfair masthead, heavy aging, 1.6px misreg) vs
`scientific_publication` (cool white/teal, Oswald+PlexMono voice, ~zero aging, hairlines) vs
`financial_reporting` (cream/navy, Bebas condensed, red/green data accents, light misreg).
- Same recipe + same semantic content under 3 languages:
  `evidence/p5_design_languages/P5_same_content_three_languages.png` (strip) + 3 full PNGs.
  Three different paper stocks, inks, accents, voices — NO shared dark+gold+red generic.
- **Tests:** `tests/test_design_language.py` 5/5 ✅ (completeness, distinctness, anti-generic axes,
  registry resolution, same-semantics-distinct-outputs).

### FULL TEST SUITE: **48/48 PASSED** — `assetforge/evidence/pytest_FINAL_all_log.txt`
### MANIFEST: `assetforge/MANIFEST.json` — 211 entries, sha256 + size + role per artifact.

---

## 2. ONLY DESIGNED / PROPOSED (not implemented)
- The remaining **35 NEW + 15 EXTEND families** of the taxonomy (seals, tickets, charts, timelines,
  flow diagrams, globe, crests… ) — classified with construction layers + behaviors, no generators yet.
- Recipe entries for stamp/paper_card in the registry are thin wrappers over fxkit (by design);
  their upgrades (circular stamps, tear/fold for paper_card) are proposed in taxonomy notes only.
- Scene-planner integration (NARRATIVE MEANING → AssetBrief → registry → compositor) — architecture is
  defined in the Phase-2 contract (create/ render/ report) but NOT wired into `engine_src/repo`
  (protected; integration needs user-authorized branch).
- Deeper print realism (ink bleed, halftone rosettes, page-curl physics) and inside pages.

## 3. EXACT FILE PATHS
- Code: `video_studio/assetforge/{textfit,schema,registry,builders,fxadapter,materials,design_language,newspaper,anim,taxonomy_to_md,manifest,render_p1_proof,render_p2_proof,render_p4_newspapers,render_p4_animation}.py`
- Recipes: `assetforge/recipes/{stamp.ink_mark.v1,paper_card.document.v1,newspaper.front_page.v1}.json`
- Tests: `assetforge/tests/{test_textfit,test_registry,test_newspaper,test_anim,test_design_language}.py`
- Taxonomy: `assetforge/taxonomy.json`, `assetforge/docs/TAXONOMY_PROVISIONAL.md`
- Evidence: `assetforge/evidence/{p1_textfit,p2_registry,p3_taxonomy,p4_newspaper,p5_design_languages}/`
  (p3 doc lives in docs/; see MANIFEST for every file hash)

## 4. DOES THE NEWSPAPER FAMILY VALIDATE THE REGISTRY? — **YES**
Decisive test passed: the family was generated **through the registry** (`registry.create(
"newspaper.front_page.v1", params, content, seed)`), producing original compositions (3 distinct
layouts/content/identities), correct typography (textfit-contained hierarchy), meaningful material
treatment (halftone, misregistration, folds, foxing), and independent animation behavior
(homography unfold + reveals) — with zero stored templates and zero reused WWI compositions.
Per-phase gates satisfied: source files ✅, implementation ✅, tests 48/48 ✅, PNG evidence ✅,
MP4 evidence ✅, before/after (A2) ✅, limitations documented ✅.

## 5. REMAINING BLOCKERS BEFORE INTEGRATION
1. **Branch authorization** — integration into `youtube_documentary/engine/` requires an
   authorized feature branch (repo is protected read-only; nothing pushed/merged).
2. **AssetBrief contract with the scene planner** — planner must emit semantic briefs; the registry
   render/report API is ready to consume them.
3. **A second vertical slice** (e.g. timeline or chart family) to confirm the architecture generalizes
   beyond newspapers before mass-producing the 35 NEW families.
4. **Performance** — a full newspaper build runs ~11s (2 CPUs); batch scene use may need cached
   materials (fxkit-style global caches) — profile before production volumes.
5. **QC hook** — wire `quality_gate.py` + REFINTEL forensics checks as the automated visual audit of
   generated assets.

## 6. PROTECTION AUDIT
- WWI snapshot: read-only (fxkit/mapkit imported via adapter; nothing written inside).
- Production repo `engine_src/repo`: never modified (fonts read only).
- V5/V6 approved outputs: never touched.
- No branch/push/merge/publish performed. All new work under `video_studio/assetforge/`.
- Dependency additions (research area only): `shapely` (already needed by mapkit), `arabic-reshaper`,
  `python-bidi` (multilingual text-fit), `pytest` (tests). No blind dependencies; each documented.
