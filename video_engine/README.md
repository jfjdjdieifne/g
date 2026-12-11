# Universal Video Engine — runtime core

This package is the deterministic execution boundary between Arena's AI director and the rendering toolchain. It is intentionally not an AI model: Arena supplies structured story/shot plans; this package validates continuity, invokes adapters safely and records machine-checkable delivery properties.

## First commands

```bash
python -m video_engine.cli probe
python -m video_engine.cli validate path/to/job.json
python -m video_engine.cli qc path/to/final.mp4
python -m unittest discover -s tests -v
```

## Directing principle

The unit of planning is the story beat, not the sentence and not the shot. The director interprets every line, identifies the viewer takeaway and causal relationships, then selects the medium that best communicates the idea. Several sentences may form one beat; a single complex sentence may need multiple shots. Shot transitions explicitly carry continuity state so visual evidence can flow from one scene into another.

## Current implementation boundary

Implemented here: typed job/shot models, structured plan normalization, shot graph and continuity validation, safe subprocess invocation, FFmpeg assembly/metadata inspection, CLI and unit tests.

Not yet implemented or verified: LLM reasoning itself, web research provider, Blender scene generator, character rig/animation, mechanical simulation, automatic camera choreography, archive search/download, speech generation, music generation, semantic visual review and automatic repair. Those must be added as tested adapters; do not advertise them as available until a cloud smoke test renders and reviews real output.

## Render safety

Subprocesses are argv-based and never use shell=True. Adapters must validate all paths and options, avoid executing model-generated shell text, and write artifacts into an isolated per-job workspace. Keep secrets in the cloud secret manager, never in job JSON or Git.
