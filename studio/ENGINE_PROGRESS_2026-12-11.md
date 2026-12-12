# Video Engine Progress — 2026-12-11

## Scope and safety
- Main engine repository: `jfjdjdieifne/g`.
- Active branch: `arena/b2ef2032-g`.
- Reference/library repository: `jfjdjdieifne/b`, branch `arena/3dc01639-b`.
- No merge to main. No film production or publication. This is shared-engine development only.
- Existing engine is the foundation. Do not replace it with a parallel engine.

## Current verified baseline
- Read current `studio/USER_RULES.md`, `studio/CURRENT_STATE.json`, and `studio/OPERATIONS.md`.
- Current creative policy requires meaningful, motivated motion; authentic subject material where appropriate; continuity; accurate maps; rights/provenance; no slideshow/PowerPoint-like output; no claims of human review or listening without actual review.
- Current state explicitly keeps film production paused. Shared engine development is authorized. Benchmark order: mechanical vault, then a five-minute WWI documentary.
- Existing repository contains a substantial shared production system and renderers. `youtube_documentary/tools/build_scene.py` is a real Chromium/Playwright frame renderer for board/geo/story scene configs; it renders at 30fps, synthesizes configured SFX and muxes MP4 with FFmpeg. Its CLI is positional: `build_scene.py CONFIG [OUTPUT_NAME] [POSTER_TIME]`.
- `blender_xyz.py` is a Cycles CPU geometry renderer, not by itself a text-to-world/character/physics authoring system.
- `film_runtime.py` contains shared media/audio/image/depth helpers.
- `encoded_review.py` extracts half-second frames, cut neighborhoods and motion-window frames, performs full decode and loudness analysis. Its own audit explicitly does NOT claim manual visual review or listening.
- `video_engine` provides typed production jobs, continuity checks, orchestration/receipts, capability registry, FFmpeg and Blender adapters, and an Arena-plan normalization boundary. It is not yet a complete AI director or a full semantic production pipeline.

## New verified defect and correction
- Found a concrete integration bug in `video_engine/adapters/chromium_scene.py`: it appended `--output OUTPUT_NAME`, but the existing `build_scene.py` does not implement that flag. It accepts the output name as the second positional argument and poster time as the third.
- Fixed adapter CLI construction to use the actual positional contract, added required-config/path validation, guarded output-name traversal and non-negative poster time.
- Added `tests/test_chromium_scene_adapter.py` to verify the real CLI argument contract and validation behavior.
- Changes are on the active branch; no merge occurred:
  - adapter fix commit: `323000dd13064680e395c141e310fea5d5bcd5a6`
  - test commit: `85dddb2171583becb309a40332e8da37ec7eeec4`
- GitHub Actions run for the test commit: `48701262145`, workflow `Video Engine Tests`, observed `in_progress`. Do not claim test pass until final status is checked.

## Reference-study evidence already present in repository b
- The 16 reference MP4 study reports 14,599 source frames decoded, 1,047 half-second visual samples, 108 event strips at approximately 15fps, and 51 contact-sheet pages.
- The study explicitly says this is not human inspection of every original 24/30fps frame. The event strips/full-speed playback are the human-review artifacts for fast cues.
- `OBSERVATIONS_AR.md` records useful observed patterns: persistent spatial worlds, camera-led scale changes, independently moving layers, motivated handoffs, evidence paths, meaningful text-match cuts, and pacing that varies with narrative purpose.
- `COCKTAIL_METHOD` documents a searchable technique bank with source timecodes, intent, conditions, parameters, anti-patterns and implementation/QC status. Treat it as a useful prior system to integrate, not a separate engine to recreate.
- Do not claim the original 16 MP4s were played at full speed with audio in this session. Existing contact sheets/notes are valuable but not equivalent to full playback.

## Next work, in order
1. Check run `48701262145` until completed and inspect any failing logs.
2. Inspect current existing engine integration points and project configs; do not create duplicate render pipelines.
3. Audit the remaining adapters against actual CLI/API contracts. In particular, inspect path handling and artifact-location behavior in Blender/FFmpeg adapters.
4. Continue reference viewing at temporal resolution: at least one representative minute per reference where duration permits, plus targeted event windows and native playback where source MP4s can be accessed. Record timestamps, frame sequence, camera/action/transition/audio observations, and distinguish directly observed facts from interpretation.
5. Connect the existing technique bank to executable engine capabilities with evidence-backed readiness states; do not mark techniques ready merely because their descriptions exist.
6. Build a small end-to-end smoke scene using the existing Chromium scene renderer first; only then add Blender scene authoring/physics as needed. Review the encoded MP4 and extracted frames before claiming quality.
7. Preserve production pause and do not create the vault/WWI films until explicitly requested as benchmark production.

## Handoff rule
A new session should start by reading this file plus the three current authority files in `studio/`, checking the active branch head and the latest Actions run, then continue from the next-work list. This report is a dated checkpoint, not a replacement for the live repository state.


## 2026-12-12 — targeted runtime audit and repairs

See [ENGINE_AUDIT_2026-12-12.md](ENGINE_AUDIT_2026-12-12.md) for exact findings, commit IDs and verification limits.

- Hardened TaskRunner receipt IDs, missing-dependency diagnostics, workspace confinement and declared-artifact hash checks.
- Isolated the existing Chromium scene renderer's frame/audio/output paths per job to prevent cross-job collisions.
- Wired the existing Chromium adapter to the job workspace and made it return an explicit artifact record.
- Added regression tests for the new behavior.
- **Not yet verified:** the new test suite has not been executed; the GitHub connector showed no Actions run/status for the test commit. No real MP4 smoke render was performed during this audit.
- Remaining next step: run the full test suite on this exact branch, then render and inspect one real scene through the original Chromium/Three.js renderer. Do not use Pillow/NumPy fallback or claim cinematic quality from metadata/tests.
