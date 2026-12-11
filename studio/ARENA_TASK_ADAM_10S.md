# Arena Execution Task — Adam 10-Second Character Film
Date: 2026-12-11
Repository: jfjdjdieifne/g
Target branch: arena/b2ef2032-g
Status: READY FOR ARENA AGENT EXECUTION

## User authorization
The user explicitly asked: "Let Arena do everything." Treat this document as the execution brief for the user's connected Arena coding agent. Produce an actual 10-second MP4 using the existing video engine in this repository, not an explanation.

## Non-negotiable constraints
1. Work only on `arena/b2ef2032-g`. Do not merge to main or change the base branch.
2. Read first: `studio/USER_RULES.md`, `studio/CURRENT_STATE.json`, `studio/OPERATIONS.md`, `studio/ENGINE_PROGRESS_2026-12-11.md`, and `video_engine/README.md`.
3. Extend and integrate the existing engine. Do not create a parallel replacement pipeline.
4. Deliver an actual playable MP4, not a storyboard, still image, contact sheet, HTML preview, or a claimed render.
5. Do not use a static image with pan/zoom/parallax as a substitute for a 3D animated character.
6. No paid APIs, paid assets, or assumed local GPU. Prefer free/open-source tooling and assets with clear licenses. Record asset provenance and license.
7. Never fake completed rigging, animation, physics, rendering, visual review, or audio review. Report what actually ran and what was inspected.
8. If a fully rigged high-quality character cannot be sourced or generated in the available environment, identify the exact blocker and implement/test the strongest real path possible; do not downgrade to a still image.

## Creative brief: Adam
Create one original recurring protagonist named Adam, designed for premium stylized 3D feature animation — not childish, not primitive low-poly, not photorealistic human.
- Male young adult, approximately 25.
- Attractive, memorable silhouette and face; dark brown hair, warm hazel eyes.
- Contemporary practical adventurer outfit with layered fabric, believable stitching/materials, tasteful distinctive details.
- Expressive face and readable body language.
- Preserve one consistent character identity across every shot. Document character design and asset sources.
- Do not imitate a copyrighted franchise character or a living artist's exact style.

## Film brief: “The Abandoned Observatory”
Create a 10-second cinematic test scene:
- Night storm outside an abandoned astronomical observatory.
- Adam enters the observatory, hears a strange sound, turns with a clear facial expression change from curiosity to surprise.
- A large antique astronomical mechanism begins rotating/activating; light from it affects Adam and the environment.
- Adam approaches cautiously and reaches toward the mechanism.
- The scene must contain actual 3D spatial geometry, an animated character with a functioning rig/skeleton (or clearly documented equivalent), animated body/face actions, animated environment/mechanism, and deliberate camera movement.
- Target 24 or 30 fps; total duration exactly 10 seconds. Audio/ambience optional if it can be produced cleanly; do not let audio block the visual deliverable.

## Production approach
1. Audit the existing project and choose the shortest reliable path through current Chromium/Three.js and/or Blender backends. Reuse current adapters and render infrastructure.
2. Inventory available character assets, animation clips, Blender add-ons, and render capabilities already present. Search environment/repo before introducing dependencies.
3. Acquire or create a properly licensed rigged character and suitable animation clips if needed. Prefer a reusable rigged character pipeline, not a one-off image. Record URLs, license, attribution, hashes, and local paths. If online downloads are unavailable, report that limitation precisely.
4. Build a real observatory environment and mechanical prop. Use quality materials, lighting, shadows, depth, and composition. Avoid primitive placeholder geometry in the final output.
5. Implement character loading, rig validation, animation playback/retargeting, action sequencing, and camera choreography as reusable engine capabilities where practical. Do not hardcode Adam-only behavior into generic runtime if a reusable abstraction is reasonable.
6. Render the 10-second MP4 through the existing engine's actual production entrypoint.
7. Run automated technical QC (ffprobe, full decode, frame count/fps/duration, black/frozen frame checks, audio stream/loudness if audio exists).
8. Perform editorial visual QC on the encoded MP4: inspect sequential samples across the whole duration and denser samples around character actions, facial turns, mechanism activation, camera moves, and cuts. If audio exists, inspect waveform/technical properties and listen if environment supports actual playback. Distinguish actual visual/audio inspection from automated checks.
9. Fix material defects and rerender. Do not call output final until QC is complete.
10. Save MP4 and poster/preview plus concise production report in repository's designated output/artifact location. Ensure artifact can be retrieved from Arena run or GitHub Actions artifact; do not commit huge binaries unless repository policy explicitly allows it.

## Acceptance criteria
- A real MP4 exists and is playable.
- Exactly 10 seconds, with verified frame rate and dimensions.
- Adam appears as a 3D animated character, not a still image or flat cutout.
- Character identity is visually consistent across the clip.
- At least: entry/walk, stop or reaction, head/eye/face expression change, approach/reach action.
- Observatory has visible depth and coherent lighting; mechanism has actual animated motion.
- Camera movement is intentional and cinematic, not merely a static camera or arbitrary zoom.
- No obvious missing textures, broken rig, floating limbs, severe clipping, frozen character, or broken frame sequence.
- Report includes commit SHA, commands actually run, test results, render path/artifact URL, asset licenses/provenance, QC method, and known limitations.

## Required final response from Arena
Return evidence, not promises:
1. MP4 artifact link or exact retrievable artifact path.
2. Poster/preview link.
3. Actual duration, resolution, FPS, render backend, and render time.
4. Character asset identity/source/license and proof that it is rigged/animated.
5. Tests and QC performed, including what was visually inspected.
6. Files changed and commit SHA on this branch.
7. Any unmet acceptance criteria and precise blocker.

If Arena cannot render locally, configure and run an appropriate repository/cloud CI render job and retrieve its artifact. Do not stop after merely writing code or a workflow: execute it and verify the artifact.
