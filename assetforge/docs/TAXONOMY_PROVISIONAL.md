# PROVISIONAL GRAPHIC-FAMILY TAXONOMY (working document — NOT frozen)
Version 0.3-provisional · updated 2026-12-18

WORKING ARCHITECTURE DOCUMENT — NOT FROZEN. Status: EXISTS=verified code+tests; EXTEND=generator exists and can be upgraded; NEW=no verified generator yet. Rule: a visually similar image is NOT grounds for EXISTS.

**Total families: 64** — EXISTS=14 · EXTEND=15 · NEW=35

Status rules: EXISTS = verified code + tests in this workspace; EXTEND = a generator exists and can be upgraded; NEW = no verified generator. A visually similar image is NEVER grounds for EXISTS.

## Archival & documentary props (A_archival_props) — 18 families

| id | family | semantic purpose | status | construction layers | behaviors | notes |
|---|---|---|---|---|---|---|
| A01 | aged_paper_sheet | physical writing/print surface grounding information in an era | **EXISTS** | 4-octave value-noise fiber; tint; optional foxing/edge aging | drift, grain | fxkit.paper + materials.paper_seeded (seeded) — both tested |
| A02 | document_card | a single document (memo/report/letter) staging typed information as an object | **EXISTS** | paper; edge mask; title/body/footer textfit; stamp; speckle | fly_in, stamp_impact, page_settle | paper_card.document.v1 registered + tested (Phase 2) |
| A03 | rubber_stamp_impression | bureaucratic verdict: refused/approved/void/classified | **EXISTS** | tracked display type; rounded border; ink grit | stamp_impact, rotate_settle | stamp.ink_mark.v1 (fxkit.stamp); circular/date variants -> EXTEND later |
| A04 | approval_rejection_marks | checklist verdicts (✓/✗) on documents | **EXISTS** | circle + drawn strokes | draw_on, pop | fxkit.check_icon/x_icon |
| A05 | handwritten_annotation | human voice commenting on printed text | **EXTEND** | Caveat type; rough pencil stroke; wobble path | write_on | materials.rough_stroke + Caveat.ttf exist; no builder yet |
| A06 | wax_seal | authenticity/closure of a document | **NEW** | blob noise; emboss; crest imprint; crack lines | press, break |  |
| A07 | letterhead_signature | authorship and authority of correspondence | **NEW** | head band; body; signature stroke path; date line | sign_on | signature.png exists in DEMO1 as FILE only — generator needed (no PNG reuse) |
| A08 | file_folder_dossier | case-file container implying investigation | **NEW** | folder silhouette; tab; label plate; paper stack | open, slide_out |  |
| A09 | ticket_stub | travel/admission evidence (journey, event) | **NEW** | perf edges; serial number; stamp; barcode-ish rules | tear, slide_in |  |
| A10 | receipt_ledger_slip | transaction record | **NEW** | narrow paper; monospace rows; totals rule | print_out, fold |  |
| A11 | identity_document | personal identification/passport evidence | **NEW** | guilloche pattern; photo window; MRZ text band | slide_in |  |
| A12 | telegram_cablegram | urgent historical message | **NEW** | form header; mono caps body; operator marks | type_on |  |
| A13 | certificate_award | official recognition/grant | **NEW** | border ornament; seal; script line; signatures | unroll |  |
| A14 | newspaper_page | public record of an event; press authority | **EXISTS** | masthead; headline hierarchy; columns; halftone photo; captions; ink misregistration; folds/aging; editorial marks | unfold, perspective_entry, reveal_marks | BUILT in Phase-4 vertical slice: newspaper.front_page.v1 — 3 rendered variants + 7s unfold/reveal MP4 in assetforge/evidence/p4_newspaper/ |
| A15 | photographic_print | documentary image evidence | **EXTEND** | halftone/duotone image; white border; caption strip; corner mount | drop_in, zoom | halftone() exists; framed print builder pending |
| A16 | contact_sheet | photographer's evidence grid | **NEW** | frame grid; sprocket rules; grease-pencil marks | pan |  |
| A17 | desk_props_set | clips/pins/tape/pen anchoring documents physically | **NEW** | clip paths; shadows; metal shading | attach, detach |  |
| A18 | torn_scrap_note | fragmentary evidence, secrecy | **NEW** | torn edge path; paper; hasty text | tear_reveal |  |

## Editorial information graphics (B_editorial_infographics) — 18 families

| id | family | semantic purpose | status | construction layers | behaviors | notes |
|---|---|---|---|---|---|---|
| B01 | comparison_card | vs/contrast of two entities or options | **NEW** | split surface; two type columns; divider; verdict marks | split_in, flip |  |
| B02 | pros_cons_list | argument balance | **NEW** | two lists; check/x marks; header bands | stack_on |  |
| B03 | stat_big_number | one decisive figure | **EXTEND** | gradient-fill display type; unit label; context line | count_up, pulse | A3 proof + fxkit.gradient_fill verified; needs recipe+counter logic |
| B04 | timeline_rail | chronology of events | **NEW** | rail; event nodes; date plates; connector ticks | draw_on, scroll |  |
| B05 | bar_column_chart | quantity comparison | **NEW** | axes; bars; value labels; grid | grow |  |
| B06 | line_chart | trend over time | **NEW** | axes; polyline; markers; band | draw_on |  |
| B07 | pie_donut | share of whole | **NEW** | wedges; leader lines; legend | sweep |  |
| B08 | ranked_list | ordering by metric | **NEW** | rank numerals; rows; bars | reorder |  |
| B09 | flow_process_diagram | how something works/proceeds | **NEW** | nodes; connectors; labels | path_draw |  |
| B10 | cause_effect_diagram | why something happened | **NEW** | cause nodes; arrows; effect plate | arrow_draw |  |
| B11 | quadrant_matrix | positioning on two axes | **NEW** | axes; quadrant labels; points | plot_in |  |
| B12 | scale_gauge | intensity/severity | **NEW** | arc; needle; zones | sweep |  |
| B13 | counter_odometer | elapsed time/countdown emphasis | **EXTEND** | digit plates; separator ticks | count, flip_digits | WW1 scene code schedules −N DAYS per word-time; generator extraction pending |
| B14 | pull_quote_card | voice of a person elevated | **EXTEND** | quote marks; serif textfit; attribution | type_on | fxkit.text_layer+wrap cover render; builder pending |
| B15 | callout_footnote_tag | side note/source citation | **NEW** | tag shape; leader line; small text | attach |  |
| B16 | evidence_table | structured comparison of facts/claims | **NEW** | header row; cells; rules; highlight row | row_stack, highlight | E9 intro table was hand-composed in scene code — no generator exists |
| B17 | kpi_strip | multi-metric dashboard band | **NEW** | segment plates; numbers; delta arrows | count_up |  |
| B18 | legend_key | decoding colors/symbols used in a frame | **NEW** | swatches; labels; frame | fade_rows | quality_gate demands legend when >=3 colors — generator needed |

## Map & geographic systems (C_map_geo) — 10 families

| id | family | semantic purpose | status | construction layers | behaviors | notes |
|---|---|---|---|---|---|---|
| C01 | terrain_map_base | geographic stage with physical reality | **EXISTS** | relief texture; sea texture; paper noise; Lambert projection | camera_zoom/tilt/rotate | mapkit.py full pipeline |
| C02 | region_highlight | identify territory/actor space | **EXISTS** | meaning-coded fill; borders | fill_on | mapkit |
| C03 | territory_lift | emphasize a country as object | **EXISTS** | lifted polygon; extruded walls; shadow; rim light | rise | mapkit |
| C04 | route_arrow | movement/invasion/logistics | **EXISTS** | arc path; head; shading | draw_on | mapkit arrows/arcs |
| C05 | map_pin_ring | point events (assassination, battle) | **EXISTS** | pin; ring pulse | drop, pulse | mapkit pins/rings |
| C06 | map_label_plate | named place/actor on map | **EXTEND** | plate; tracked type; leader | attach | screen-space plates partially in mapkit; generalization pending |
| C07 | map_legend | faction/meaning key | **EXTEND** | swatch rows; frame | slide_in | shares B18 generator when built |
| C08 | era_basemap_variant | period-correct map styling | **EXTEND** | relief recolor; hatched sea; engraved coast | crossfade | world_1914.geojson + relief exist; style recipes new |
| C09 | globe_sphere | planetary scale | **NEW** | orthographic sphere; terminator; graticule | rotate |  |
| C10 | territory_silhouette | country shape as symbol | **EXISTS** | GeoJSON polygon silhouette | fade | fxkit.silhouette |

## Symbolic & conceptual elements (D_symbolic_conceptual) — 10 families

| id | family | semantic purpose | status | construction layers | behaviors | notes |
|---|---|---|---|---|---|---|
| D01 | medallion_coin | nation/actor emblem as collectible object | **EXISTS** | rings; flag disc; specular | spin, drop | fxkit.medallion |
| D02 | procedural_flag | national/entity identity | **EXISTS** | stripe geometry; cloth sine shading; border | wave | fxkit.flag (7 codes) |
| D03 | portrait_cameo | historical person as icon | **EXTEND** | photo duotone; oval mask; name plate | zoom | composited ad hoc in WW1 scenes; recipe pending |
| D04 | emblem_badge | institution/award symbolism | **NEW** | laurel paths; shield; ribbon | emboss |  |
| D05 | balance_scales | justice/imbalance metaphor | **NEW** | beam; pans; shadow | tilt |  |
| D06 | gear_mechanism | industrial/systemic process | **EXTEND** | toothed circles; axle | rotate | fxkit.icon() has 6 fixed kinds; composable glyph grammar planned |
| D07 | shield_crest | defense/heritage | **NEW** | shield path; quarterings; helm | slam |  |
| D08 | target_aim | objective/precision | **NEW** | crosshair; rings | lock_on |  |
| D09 | chain_link | alliance/binding/break | **NEW** | link paths; metal shade | link_on, break |  |
| D10 | warning_hazard | risk/danger signal | **NEW** | triangle; glyph; stripes | flash |  |

## Typographic systems (E_typographic) — 8 families

| id | family | semantic purpose | status | construction layers | behaviors | notes |
|---|---|---|---|---|---|---|
| E01 | display_title | film/act title authority | **EXISTS** | tracked display type; gradient fill; shadow | fly_in | fxkit.text_layer+gradient_fill (WW1 gold titles) |
| E02 | kinetic_date_card | moment-in-time emphasis | **EXTEND** | char schedule type; color shift | type_on, color_shift | scene code pattern exists; generator extraction pending |
| E03 | countdown_numeral | tension via time remaining | **EXTEND** | giant numerals; unit label | count | same as B13 family engine |
| E04 | drop_cap_initial | chapter/section opening | **NEW** | ornate cap; text wrap around | press |  |
| E05 | label_plate_ribbon | name/role annotation | **EXTEND** | plate/ribbon shape; tracked caps | attach | paper_card strip + text_layer track cover basics |
| E06 | logo_title_lockup | project/brand identity mark | **NEW** | type lockup; rule frame; monogram | assemble |  |
| E07 | typewriter_line | raw transcript/data entry feel | **EXTEND** | mono chars; carriage bar | type_on | mono font + schedule pattern exist |
| E08 | signature_flourish | personal endorsement | **EXTEND** | Caveat path; underline flourish | sign_on | shares A07 engine |
