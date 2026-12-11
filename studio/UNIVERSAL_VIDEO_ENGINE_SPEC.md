# Universal Video Engine — Build Specification

Status: authorized engine-development scope, not authorization to generate a film.
Canonical repository: jfjdjdieifne/g
Architecture rule: one shared engine, capability adapters, project-specific profiles.

## Product contract

Arena is the reasoning/directing operator. The repository is the deterministic production system. Arena may research, reason, select tools and author plans; the engine must validate, execute, record provenance, render, inspect and package. A language model response is never treated as proof that a render, asset, simulation or review happened.

A user request becomes a versioned Production Job. The job owns its brief, research ledger, script, story beats, shot graph, asset manifest, scene packages, audio plan, render receipts, QC findings and final delivery. All paths are job-relative; no absolute scratch path is a durable dependency.

## Core pipeline

1. Intake and brief normalization
   - Extract subject, audience, language, duration target, aspect ratio, factual standard, style intent, delivery profile and constraints.
   - Ask only for material ambiguity; otherwise record explicit assumptions.
   - Never invent user approvals, sources, quotes, footage or voice identity.

2. Research and evidence
   - Search and collect primary/credible sources; store URL, publisher, author, publication date, access date, claim supported, exact excerpt/timecode, rights/licence and confidence.
   - Build a claim-to-evidence graph. Flag disputed, uncertain and illustrative claims.
   - Historical people/events: generated imagery is visibly illustrative and cannot masquerade as genuine archive, interviews, documents, broadcasts or quotations.

3. Script and story architecture
   - Build premise, question, stakes, causal chain, reversals, chapters and payoff.
   - Each beat links narration to a claim, intended audience understanding, visual explanation and evidence.
   - Estimate spoken duration from measured voice pace; do not force arbitrary beat lengths or scene counts.

4. Director / shot graph
   - A shot is a node with spatial state, subjects, actions, camera state, lighting, sound, narration window, source references and exit state.
   - A transition is an explicit edge with a motivation and continuity contract.
   - Support continuous camera travel, occlusion handoffs, match movement/shape, focus handoffs, spatial portals, motivated dissolves and deliberate cuts. Cuts are allowed when meaning/rhythm warrants them; "no cuts ever" is not a universal rule.
   - The planner must explain why the chosen medium best communicates the beat: genuine footage, still/photo depth, map, typography/data, 2D/2.5D, true 3D, character performance or mixed media.

5. Asset and capability selection
   - Resolve each task against a capability registry and adapter contract.
   - Prefer verified existing tools/assets; install nothing blindly. Record versions, licences, system requirements and availability.
   - Never route a task to a capability marked unavailable or unverified.

6. Scene construction and animation
   - Blender adapter: true geometry, physically based materials, lighting, camera, rigging, constraints, rigid-body/cloth where supported, render layers.
   - Three.js adapter: real-time spatial compositions, web-native motion graphics, camera choreography and preview.
   - Documentary adapter: authentic source footage, photographs, maps and evidence with provenance.
   - Graphics adapter: legible typography, data visualisation, diagrams and explanatory transformations.
   - Character adapter: rigged assets, animation retargeting, facial performance and lip-sync only where actual compatible assets/tools exist.
   - Mechanical actions must be represented by linked parts, pivots/constraints and state changes, not a texture or a fake visual overlay.

7. Audio and editorial
   - Timeline-aware narration, music, ambience, foley, effects, room tone, ducking, loudness and true silence.
   - Preserve raw voice, processed voice and edit decisions separately. Respect approved voice identity and profile-specific restrictions.
   - Sound bridges and visual transitions must be motivated by the story.

8. Render orchestration
   - Render scenes/chunks independently with deterministic settings and resumable checkpoints.
   - Cache by input hashes and tool versions. Never reuse stale outputs after inputs change.
   - Capture logs, command lines, frame ranges, durations, output hashes and resource usage.
   - Assemble only scenes whose required review gates passed.

9. Visual and audio QC
   - Automated checks: missing frames, black/frozen frames, dimensions/fps, clipping, silence, loudness, text safe areas, source attribution and timeline gaps.
   - Human/agent review: inspect actual encoded scene samples chronologically, inspect motion and joins at finer intervals, and listen to actual audio.
   - QC receipts must state exactly what was opened, viewed, heard and measured. Contact sheets are not playback; meters are not listening.
   - Failed scenes return to repair with specific findings and are rerendered. Tests do not confer artistic approval.

10. Delivery
   - Final MP4 plus script, source ledger, asset/licence ledger, job manifest, render/QC receipts, thumbnail and platform metadata.
   - Validate final mux independently. Keep all intermediate versions and mark canonical/superseded/rejected status.

## Shared interfaces

Every adapter implements:
- probe(environment) -> capability report
- validate(task, assets) -> structured diagnostics
- plan(task) -> execution graph
- execute(task, context) -> artifact references + logs
- inspect(artifact) -> measurable findings
- version() -> implementation/tool versions

Every artifact is immutable by content hash and carries provenance. Every task declares inputs, outputs, dependencies, resource estimate, timeout, retry policy and acceptance checks.

## Quality bars (non-negotiable)

- No placeholder rectangles, generic icons or arbitrary camera motion standing in for a real scene.
- No "motion every second" rule: purposeful holds are valid; meaningful motion must dominate where it helps understanding.
- No universal style recipe, fixed percentage of media types, fixed shot quota or arbitrary duration.
- Geographic visuals must be factually correct and source-backed.
- Explanations must show causal action and consequence, not merely label an object.
- Camera movement must preserve spatial continuity and readable staging.
- Source rights, provenance and factual status remain visible in the job record.
- Resource-aware profiles must run on Arena's cloud environment without assuming a local GPU.

## Implementation order and exit criteria

Phase A — contracts and capability inventory:
- Job schema, shot graph schema, adapter contract, capability registry and validation.
- Inventory current repository code and external engines before duplicating functionality.
- Exit: valid example jobs parse; invalid jobs fail with actionable diagnostics; every advertised capability has evidence/status.

Phase B — orchestration:
- Job CLI/API, dependency graph, task runner, resumable execution, content-addressed cache and receipts.
- Exit: a multi-scene job runs, resumes after interruption and produces reproducible manifests.

Phase C — scene adapters:
- Harden current Blender, Three.js, documentary, graphics and audio paths behind common contracts.
- Add real character/rig/physics adapters only after dependency, licence and runnable smoke tests.
- Exit: each adapter has a runnable sample, tests and visual evidence.

Phase D — continuity and directing:
- Shot graph planner, camera path/scene-state continuity, motivated transition selection and cross-scene handoffs.
- Exit: a benchmark sequence moves through multiple spaces without accidental hard cuts or spatial discontinuities.

Phase E — QC and delivery:
- Scene-first review, automatic repair routing, final mux verification and portable delivery.
- Exit: benchmark job produces a fully receipted MP4 with actual visual/audio review.

## Benchmark ladder

1. Mechanical vault sequence: bank exterior -> lobby -> vault corridor -> close-up lock -> linked bolt/handle action -> door swing on hinges -> reveal. Tests geometry, mechanics, character blocking, camera, lighting, sound and continuity.
2. Historical explainer sequence: WWI chronology with sourced archive, accurate maps, battlefield geography, explanatory 3D, animated diagrams, character/archival inserts and motivated transitions. Generated imagery must be labelled as illustration.
3. Five-minute documentary: full research-to-delivery pipeline, multiple chapters and mixed media, with source ledger and scene-by-scene review.

A benchmark is not passed by a plan, code compile or attractive still. It requires actual rendered video, inspected motion, listened audio and recorded evidence.
