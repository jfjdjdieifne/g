# Engine Audit & Repair — 2026-12-12

Repository: `jfjdjdieifne/g`
Working branch: `arena/b2ef2032-g`
Scope: repair the existing shared engine; no parallel renderer and no merge to main.

## Confirmed defects in the inspected source

1. `video_engine/orchestrator.py` accepted task IDs directly as receipt filenames. A task ID containing path traversal could write receipts outside the receipts directory.
2. Missing task dependencies were detected only after selecting runnable tasks. In practice, a missing dependency could be reported as a generic cycle/deadlock.
3. Successful task receipts were reused based on the task fingerprint alone. The runner did not verify that declared output artifacts still existed or retained the same bytes.
4. `youtube_documentary/tools/build_scene.py` used one global `.cache/scene_frames` directory and scene-ID-only WAV names. Concurrent jobs could overwrite each other's frames/audio. Its output was always written to the project-level `renders/` directory.
5. `video_engine/adapters/chromium_scene.py` accepted a workspace argument but did not use it. It therefore did not isolate renderer intermediates or output per production job, and did not return a machine-verifiable artifact record.

## Repairs committed to the working branch

- Hardened task IDs and dependency validation in `video_engine/orchestrator.py`.
- Added workspace confinement and SHA-256 verification for handler-declared artifacts. A cached success is reused only while its declared artifacts still exist and match the recorded hashes.
- Added regression tests in `tests/test_orchestrator.py` for path traversal, missing dependencies, artifact loss and workspace escape.
- Added optional job-scoped render directories to the existing `build_scene.py` entry point through `VIDEO_ENGINE_WORKSPACE` and `VIDEO_ENGINE_OUTPUT_DIR`. Existing CLI use remains supported.
- Connected the existing Chromium scene adapter to those job-scoped paths, made it require a workspace, and made it return the actual output artifact and a workspace-relative artifact record.
- Added adapter regression tests for positional CLI compatibility, workspace isolation and artifact reporting.

Relevant commits:
- `b3a88f41be2d679b851ce6e56906a08e05a1d94c` — orchestrator hardening
- `76262a300974dafde7d48fd05d078e5f60144a14` — orchestrator regression tests
- `3cf94b00258dbf9eea83be6a44256a84bfc41258` — job-isolated renderer workspaces
- `256b2a801329bd9e1f83e8b6567253d605768796` — Chromium adapter workspace routing
- `e39f1df15ebb21a8fe3e49d67695e315aaeebc46` — job-relative artifact record
- `383dd7158b05eecf67dd9d2cd862cab917d7e20a` — adapter regression assertion

## Verification status — do not overstate

- Source changes and test additions are committed on the authorized working branch.
- The GitHub connector returned no Actions runs and no status checks for the latest test commit at the time of this audit. The test suite has **not** been executed in this session. Do not call the new tests green yet.
- No MP4 was rendered in this audit. No encoded scene has been visually reviewed.
- These repairs improve safe, isolated execution and resumability; they do not by themselves make the engine a professional cinematic director.

## Remaining gaps confirmed in the current runtime README/spec

- No implemented/verified semantic LLM director or research provider in the deterministic package.
- Blender adapter renders an already-authored `.blend`; it is not a Blender scene authoring system.
- No verified character rigging/facial performance/lip-sync, mechanical or physics authoring, automatic camera choreography, archive search/download, speech/music generation, semantic visual review or automatic visual repair.
- Existing Chromium renderer is a real repository renderer, but its supported scene families and assets must be exercised through a cloud smoke render before claiming a production-ready scene pipeline.
- FFmpeg assembly and Blender adapter path/output contracts still need dedicated hardening and runtime tests.

## Required next verification

1. Run `python3 -m unittest discover -s tests -v` on this exact branch and report the real count/result.
2. Run the existing `ChromiumSceneAdapter` against a genuine repository scene config, using a unique job workspace. Verify frames, WAV, MP4 and artifact receipt are all inside that job.
3. Render a scene using the original Three.js/Chromium pipeline only; fail the job if it falls back to Pillow/NumPy or any unregistered renderer.
4. Inspect the encoded MP4 chronologically at 2fps, inspect motion and joins at finer intervals, and listen to the actual audio. Record concrete findings.
5. Only after that smoke test passes, proceed to the existing mechanical-vault benchmark. Keep film production paused and do not start the WWI documentary without its separately authorized benchmark assignment.
