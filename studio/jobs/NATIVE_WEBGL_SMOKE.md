# Arena Task — Native WebGL Internet Explainer Smoke Render

## Authority and scope
- Repository: jfjdjdieifne/g
- Branch: arena/b2ef2032-g
- Profile: youtube_documentary/engine/projects/internet_message/
- This is a 10-second engineering smoke test of the original shared Three.js/WebGL renderer, not a finished film or approval of the visual style.
- Read studio/USER_RULES.md, studio/CURRENT_STATE.json, studio/OPERATIONS.md, studio/ENGINE_PROGRESS_2026-12-11.md, studio/ENGINE_AUDIT_2026-12-12.md and video_engine/README.md before acting.
- Do not switch branches, push to main, merge, start the mechanical-vault benchmark or start WWI production.
- Do not use Pillow/NumPy, a custom fallback renderer, still-image zoom/pan or a different video generator. If native WebGL cannot run, stop and report the exact blocker.

## Required native pipeline
1. Confirm the exact branch HEAD and ensure render.json, scene.mjs, MATERIALS.json, style_contract.json and display_manifest.json exist in the profile.
2. Install only pinned dependencies from youtube_documentary/engine/runtime/webgl_dependencies.json and youtube_documentary/engine/package.json. Resolve any version conflict by making the manifests agree; do not silently float versions.
3. Set DOCENGINE_NODE_MODULES to the installed Node modules directory, DOCENGINE_PYTHON to the Python interpreter with NumPy/Pillow/imageio-ffmpeg, and DOCENGINE_BUILD to a unique job-scoped output directory.
4. Run:
   - python youtube_documentary/tools/style_contract.py check --project youtube_documentary/engine/projects/internet_message
   - python youtube_documentary/tools/production_policy.py youtube_documentary/engine/projects/internet_message/display_manifest.json
   - documentary_materials.material_errors() against the profile MATERIALS.json
5. Render using the original engine only:
   - node youtube_documentary/tools/render_webgl_profile.mjs youtube_documentary/engine/projects/internet_message
   - python youtube_documentary/tools/mix_webgl_profile.py youtube_documentary/engine/projects/internet_message
6. Confirm the final MP4 exists in the job-scoped build directory. Run ffprobe and a full ffmpeg -xerror -i OUTPUT.mp4 -f null - decode.
7. Extract a contact sheet from the encoded MP4 itself, not source frames. Review the complete 10 seconds chronologically and inspect camera travel, packet movement, branching, destination arrival, return path, object continuity, exposure, typography and final mux.
8. Check black/frozen/repeated frames and verify audio is present. This smoke profile has an original score/effects bed only; do not claim voiceover or speech exists.
9. Upload MP4, contact sheet, ffprobe JSON, render log and mix audit as a GitHub Actions artifact or another approved persistent artifact store. Do not commit binary renders to the source tree.

## Hard acceptance conditions
- Renderer logs must prove render_webgl_profile.mjs and Puppeteer/Chromium were used.
- The artifact must come from the original Three.js/WebGL renderer and original mix pipeline.
- Duration, dimensions, fps, codecs and full decode must be reported from the encoded file.
- Report all failures honestly. Green unit tests are not a render pass; a render pass is not an artistic-quality pass.
- If scene code changes to make rendering work, add a focused regression test or explain why the issue is profile-specific.

## Final report
Return exact branch HEAD and commits; dependency versions and actual backend; artifact path and persistent download link; ffprobe metadata and full-decode result; contact-sheet path and chronological visual findings; audio findings (no listening claim unless actually listened); and remaining blockers. Do not claim production-ready or user-approved.


Catalog maintenance: this smoke-render task was added after reviewing the engine source and is the trigger for the one-time source catalog refresh. The refresh is restricted to FILE_CATALOG.json and INTEGRITY.json; no source or policy files are rewritten by that step.
