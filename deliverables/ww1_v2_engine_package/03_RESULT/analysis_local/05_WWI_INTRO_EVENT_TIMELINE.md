# 05 — WWI Intro v4 · Event-by-Event Timeline + A/V Sync Report
Frames are absolute in `1 - WWI Intro v4 (HD draft).mp4` (30 fps, 1501 frames). Every claim is OBSERVED
unless tagged. Full per-frame metrics: `02_frame_index.csv`.

## Master timeline (7 editorial events, 0 hard cuts)

| # | Time | Frames | Event | Motion evidence | Audio evidence |
|---|---|---|---|---|---|
| E1 | 0.00–9.60 | 1–291 | **ULTIMATUM document on stage.** Parchment "ULTIMATUM — Austria-Hungary to Serbia, July 23 1914" tilted ~-6° on dark-green textured canvas. Slow camera push-in (document grows from ~55% to ~85% frame height). Green ✓ marks stamp onto list items one by one (visible steps at f72≈2.4 s, f192≈6.4 s). Item 6 line already printed in red. | flow ≈0 except bursts f17–20 (0.53–0.63 s, entry settle) and f72–75 (2.4 s, ✓ ink hit, peak 5.07 px) | narration continuous (RMS 0.06–0.20); breath silences 3.86–4.23 s, 5.34–5.75 s |
| E2 | 9.60–10.10 | 288–303 | **Rejection reveal:** hand-drawn red ellipse sweeps around item 6 ("Austro-Hungarian officials in the investigation of Serbian schools") + red ✗ lands to its right. | burst f293–302 peak 6.54 px; diff 25.95 @9.87 s | **silence 9.28–9.76 s (0.48 s) immediately BEFORE the draw** — then speech resumes on the draw |
| E3 | 10.23–11.40 | 307–342 | **WAR stamp impact.** Red rotated rubber-stamp "WAR" (~-14°) lands over the list; slight scale settle; whole composition then drifts up-left as one. | diff 41.28 @10.40 s (stamp ink), then calm | onset cluster ~10.0–10.5 s; speech continues |
| E4 | 11.40–12.05 | 342–361 | **Whip + white flash transition.** Camera accelerates into the document (blur), **f352 (11.73 s) is a full-white flash frame**, f357 (11.90 s) dark with red motion streak = the strongest pixel change of the whole intro (diff 66.06). | diff peaks 42.4 @11.53, 66.06 @11.87 | **silence 11.30–11.61 s (0.31 s) lands exactly under the flash** — impact SFX onset at flash (see 04_audio onsets 11.4–11.8) |
| E5 | 12.05–13.95 | 361–418 | **Kinetic date card.** "JULY 28, 1914" types letter-by-letter (12.07→12.73 s; digits arrive in red then settle white), red micro-caption "AUSTRIA-HUNGARY DECLARES WAR ON SERBIA" fades in below; static readable hold 12.9–13.95 s (~1.05 s). | typing micro-diffs 27–42 @37.33/38.13 s of the strip… (f362–382), then stillness | narration delivers the declaration line over the hold; silence 20.77 s is far — audio is continuous here |
| E6 | 14.05–19.55 | 421–586 | **Archival photo stage.** Date card whips out left (14.07 s smear); one EMPTY canvas beat (f427, 14.23 s); assassination photo flies in from right with motion blur (f432, 14.40 s) and settles tilted ~-8° in 3D perspective with caption "Assassination of Archduke Franz Ferdinand on June 28"; then a long ~4.3 s hold with micro-drift while narration tells the story. | burst f429–434 peak 10.53 px (fly-in); diff 41.31 @14.27 s | silence 20.77–21.10 comes AFTER photo settle; speech paced slow over hold |
| E7 | 19.55–20.20 | 586–606 | **Cloud-dissolve into map.** White cloud/fog layer sweeps across the photo (f587–597) and reveals the "THE GREAT POWERS" Earth-view map with Austria-Hungary glowing red. | burst f602–606 peak 5.16 px; diff 19.12 @20.03 s | speech continues across the dissolve (no cut in audio — the picture transforms, the voice doesn't stop) |
| E8 | 20.2–34.5 | 606–1035 | **Balkans map chapter.** Slow map moves; Serbia green vs Austria red; red dashed route line; "37 DAYS" counter appears top-right (July-crisis countdown). | one burst f751–757 (25.0 s, peak 5.61) + f1007–1016 (33.5 s, peak 7.12) | silences 24.85–25.18 and 29.52–29.90 bracket the route-line and the counter beats |
| E9 | 35.0–43.5 | 1050–1305 | **Evidence-table accumulation (densest zone).** Fast zoom-out (35.1–35.5 s, peak flow 12.47) → flying vertical documents → "THREE EMPERORS · JULY 1914" portrait trio (f1121, 37.3 s) tilts into 3D cards with name plates (38.1 s) → French "ORDRE DE MOBILISATION GÉNÉRALE" + ultimatum-with-WAR-stamp collage builds (39.4–40.4 s) → **invasion arrow sweep across France/Germany map = MAX optical flow 15.78 px (41.1–41.4 s)** → whole evidence table with dates (1 AUG / 5 AUG 1914) assembles (42.2–42.7 s) → whip away (43.4 s). | 8 of the 16 motion bursts live here (f1054–1306); diff peaks 28–42 @35.27/35.40/37.33/38.13/39.20/39.37/40.23/40.37/40.53/41.20/41.43/42.50 | micro-silences 34.67–34.98 and 36.92–37.18 precede the zoom and the emperor-trio entry; onset density peaks with the arrow sweep |
| E10 | 43.5–50.03 | 1305–1501 | **Final war map + end hold.** Blur-out resolves into wide Europe map (Central Powers red vs Allies teal, cloud atmosphere), "THE GREAT POWERS" title; last move burst 46.23–47.10 s (peak 8.74, diff 17.41 @46.73); then absolute stillness + silence 48.65–49.91 s (1.26 s end hold) and fade. | burst f1388–1414 | RMS → 0.026 → 0.000 |

## A/V synchronization report
1. **Silence-before-impact grammar (strongest finding).** Every major visual beat in the first half is
   preceded by a 0.26–0.48 s micro-silence: 9.28–9.76 → red circle draws at 9.73; 11.30–11.61 → white
   flash at 11.53–11.73; 24.85–25.18 → route-line move at 25.0; 29.52–29.90 → counter/new map state at 30.0
   (block RMS jumps 0.008 → 0.196, the largest audio step in the intro); 34.67–34.98 → fast zoom at 35.1;
   36.92–37.18 → emperor trio at 37.3. OBSERVED pattern: **the audio track inhales ~0.3 s before each
   visual event, then both fire together.**
2. **No audio cut at any picture transformation.** Transitions E4/E7/E9 are visual morphs; narration flows
   through them. The picture is allowed to be spectacular while the voice stays level (RMS 0.04–0.20 band,
   no shouting peaks).
3. **Typing sync (E5).** The date letters appear at ~9 chars/s with the narration phrase "July 28, 1914";
   the readable hold (1.05 s) is timed to let the viewer finish reading the red sub-caption.
4. **End hold (E10).** 1.26 s of true silence + stillness mirrors the film-level "end hold" convention
   (the full film uses designed 2–6 s silences per `RUNTIME_TIMELINE.json`). The intro practices the same
   discipline at smaller scale.

## Rhythm profile (quantified)
- 64% of frames are near-static (flow<0.2 px) — the intro breathes; motion is concentrated in 16 bursts
  covering ~20 s of activity across 50 s.
- Median shot length is meaningless here (no cuts); the equivalent unit is the **event**: 10 events / 50 s
  = one editorial event per ~5 s — right inside the 2–6 s "idea-beat" range the previous audit measured
  for professional reference channels (`REFERENCE_ACCESS_REPORT.md` §5).
