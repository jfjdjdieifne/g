# Universal Video Engine — runtime core

This package is the deterministic execution boundary between Arena's AI director and the repository's original rendering toolchain. Arena supplies structured story/shot plans; this package validates them, invokes registered adapters safely and records machine-checkable delivery properties.

## First commands

\`\`\`bash
python -m video_engine.cli probe
python -m video_engine.cli validate path/to/job.json
python -m video_engine.cli qc path/to/final.mp4
python -m unittest discover -s tests -v
\`\`\`

## Directing principle

The unit of planning is the story beat, not the sentence and not the shot. The director interprets every line, identifies the viewer takeaway and causal relationships, then selects the medium that best communicates the idea. Several sentences may form one beat; a single complex sentence may need multiple shots. Shot transitions explicitly carry continuity state so visual evidence can flow from one scene into another.

## Registered render adapters

- \`webgl_profile\`: the repository's original shared Three.js stage, Puppeteer/packaged Chromium capture, and original score/final-mux pipeline. It renders an authored project profile; it does not invent a scene from prose.
- \`chromium_scene\`: the existing \`youtube_documentary/tools/build_scene.py\` renderer for authored board/geo/story scene configs. Its probe attempts a real Playwright Chromium launch.
- \`blender\`: renders a supplied, authored \`.blend\` file inside an isolated job workspace. It does not author geometry, rigs, physics or animation from prose.
- \`ffmpeg\`: deterministic assembly and encoded-stream inspection.

The \`probe\` command checks actual installed dependencies and reports unavailable backends rather than inferring readiness from source-file presence. A runnable probe is not a quality-verification receipt.

## Current implementation boundary

Implemented here: typed job/shot models, structured plan normalization, shot-graph continuity validation, safe subprocess invocation, capability registry, resumable task orchestration, original WebGL/Chromium/Blender/FFmpeg adapters and machine-readable media QC.

Not yet implemented or verified: LLM reasoning itself, integrated web research provider, automatic Blender scene authoring, character rig/animation, mechanical simulation, semantic camera choreography generation, archive search/download, speech generation and automatic semantic visual repair. Existing profile scenes demonstrate authored 3D capability, not universal text-to-world authoring. These capabilities must be added as tested adapters; do not advertise them as available until a cloud smoke test renders and reviews real output.

## Render safety

Subprocesses are argv-based and never use \`shell=True\`. Model-generated shell text is never executed. Adapters validate job paths and write artifacts into isolated per-job workspaces. Keep secrets in the cloud secret manager, never in job JSON or Git.
