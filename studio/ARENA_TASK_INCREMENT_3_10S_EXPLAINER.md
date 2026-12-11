# Increment 3 — Minimal 10-Second Cinematic Explainer Render

Repository: jfjdjdieifne/g
Target branch: arena/b2ef2032-g

## Objective

Produce ONE short, real, playable MP4 of exactly 10 seconds to validate the first end-to-end path from the existing cinematic explanation system to an encoded video.

This is a deliberately small proof of execution, not a full benchmark film and not a broad engine rewrite.

## Required first steps

Read and obey:
- studio/USER_RULES.md
- studio/CURRENT_STATE.json
- studio/OPERATIONS.md
- studio/ENGINE_PROGRESS_2026-12-11.md
- video_engine/README.md

Inspect the current target branch and the explain implementation. The prior Increment 1/2 work is reported in repository jfjdjdieifne/b branch arena/3dc01639-b, commit 8274d8e, with a patch intended for g@9d45d22. Do NOT assume it is already integrated into this branch. Verify actual files and commits before proceeding. Do not overwrite or discard existing work.

## Short video concept

Create a 10-second cinematic explainer titled "How the Internet Moves a Message".

Explain one simple, accurate idea: a device sends a request; data is divided into packets; network equipment forwards those packets toward a destination; the destination responds.

Use a premium editorial motion-design language:
- dark, cinematic dimensional environment rather than a flat slide;
- a device/router/server represented with clean, designed 2D/2.5D or actual 3D elements supported by the existing engine;
- animated packets visibly travel through a network path;
- clear, restrained typography and labels;
- purposeful camera movement, depth, transitions and timing;
- visually coherent beginning, middle and end.

Do not pretend that a simplified animation is a physically exact simulation. Keep the explanation technically correct and label the visualization as conceptual if needed. No external archival footage is required.

## Hard scope limits

- Exactly 10 seconds.
- Prefer 1920x1080 if the existing renderer can do it reliably; otherwise use the best supported 16:9 resolution and report it.
- Use the existing build_scene.py / current rendering entry point. Do not create a parallel renderer.
- Use only available free/local dependencies and assets. No paid APIs.
- Do not add a rigged human character; it is unnecessary for this test.
- Do not expand into a long benchmark suite or implement the entire universal engine in this increment.
- Do not merge to main.
- Work only on arena/b2ef2032-g.

## Production requirements

1. Verify the explain strategy/compiler output and actual capabilities before selecting the visual representation.
2. Create a minimal production plan for the 10-second explainer.
3. Execute it through the existing renderer.
4. Produce an actual MP4 file, not just a storyboard, HTML preview, image sequence or source config.
5. Run ffprobe and full decode; verify duration, dimensions, frame rate, codec and file integrity.
6. Run black-frame and frozen-frame checks where practical.
7. Extract representative frames across the entire 10 seconds, including transitions and motion intervals. Inspect them for visual quality and continuity. Do not claim human visual inspection unless actually performed.
8. If audio can be generated cleanly with existing capabilities, include a restrained sound bed; otherwise deliver a clean silent video and report audio as not implemented. Audio must not block the MP4.
9. Fix defects and rerender if needed.

## Deliverables

Save the MP4, poster frame and a concise evidence report in a retrievable GitHub Actions artifact or another existing project-approved artifact location. Avoid committing large binaries unless repository policy explicitly permits it.

The report must include:
- exact commit SHA;
- exact command/entry point used;
- artifact name and retrieval location;
- duration, resolution, FPS, codec and file size;
- actual renderer/backend;
- tests run and results;
- QC results and inspected frame timestamps;
- what was genuinely implemented versus what remains unavailable;
- any blocker preventing completion.

Do not report success if no MP4 artifact exists. Do not substitute a written plan for the requested video. Do not claim that the engine now produces arbitrary professional explainers based on this single test.

## Final response

Return the actual MP4 artifact link, poster, concise technical evidence and remaining limitations. If the existing branch lacks the Increment 1/2 files, report that precisely and do not silently invent or port a large patch as part of this small render task.