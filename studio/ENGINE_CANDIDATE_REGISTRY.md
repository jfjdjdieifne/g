# External engine and software registry

Audit date: 2026-12-11
Status values: `candidate` = discovered, not yet installed or tested; `integrate-after-smoke-test` = promising adapter candidate; `reference-only` = useful research, not a dependency decision.
No third-party repository is copied or vendored by this registry.

## Initial high-value candidates

| Project | Role in this engine | Licence / risk | Initial disposition |
|---|---|---|---|
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Agentic production workflow, research/script/asset/editing pipeline patterns and tool orchestration | AGPL-3.0; inspect every dependency and provider integration. Do not copy code blindly; network deployment and redistribution obligations require legal review. | reference-only; audit schemas, pipeline definitions, tools and skills for reusable interface ideas |
| [givemotion](https://github.com/givemotion/givemotion) | Agent-authored HTML/CSS motion graphics, frame inspection and deterministic MP4 rendering | MIT per repository metadata | integrate-after-smoke-test as a possible motion-graphics adapter; not a footage/3D/character generator |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/GSAP code-authored motion graphics and scene rendering | Apache-2.0 per public project listing; verify exact checked-out LICENSE/version before use | candidate; compare against existing Three.js + Chromium runtime and givemotion before selecting |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | TypeScript timeline-based explainer animation and preview | MIT | candidate for authored explainers; test headless cloud rendering, timeline determinism and integration cost |
| [Manim Community](https://github.com/ManimCommunity/manim) | Mathematical, scientific and technical explanatory animation | MIT | candidate specialized adapter; not the universal cinematic renderer |
| [Blender](https://github.com/blender/blender) | True 3D geometry, materials, lighting, rigging, camera, constraints and simulation | GPL; invoke as external executable and keep licence boundaries explicit | existing core adapter; audit current implementation and environment |
| [Rigify](https://github.com/blender/blender-addons) | Procedural character rigging inside Blender | GPL-compatible Blender add-on; confirm bundled version | candidate for character rig adapter |
| [CharMorph](https://github.com/UpliftGames/CharMorph) | Procedural human character creation | verify upstream repository identity, licence, assets and maintenance before adoption | research candidate only; no install until verified |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Decode, encode, mux, filters and media validation | LGPL/GPL depends on build configuration and linked components | existing delivery backbone; record exact build configuration |
| [OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO) | Editorial interchange and timeline representation | Apache-2.0 | candidate for interchange boundary, not mandatory internal timeline |
| [PyMotion](https://github.com/Ohswedd/pymotion) | Python motion graphics, compositing, audio and video utilities | Source Available License 1.0; redistribution/rebranding restrictions | do not vendor or redistribute; evaluate only if its terms fit hosted use |
| [OpenCV](https://github.com/opencv/opencv) | Vision utilities, tracking, stabilization and image analysis | Apache-2.0 for current versions | existing/optional utility; not a substitute for semantic review |

## Evaluation gate before adding any dependency

For each candidate, record:
1. Canonical repository, exact commit/tag, maintenance date and archived status.
2. Exact licence file and all bundled asset/model/font licences.
3. Python/Node/Blender/OS versions and dependency footprint.
4. CPU-only cloud smoke test and memory/time measurements.
5. A real adapter test producing an artifact, not merely importing the package.
6. Deterministic rerun comparison, logs, error handling and resumability.
7. Output quality review using actual encoded frames/video and actual audio where applicable.
8. Whether the capability overlaps an existing runtime component; select one canonical implementation per responsibility unless a measured reason justifies more.
9. Security review of shell execution, downloads, model weights and remote providers.
10. Final decision: adopt, wrap as optional, reference-only or reject, with rationale.

## Selection principles

- Prefer a small number of strong specialist engines behind stable adapters, not a pile of frameworks.
- Reuse the current Blender, Three.js/Chromium and FFmpeg foundation where it already meets the bar.
- Motion-graphics engines cannot substitute for true 3D, physical mechanics or real documentary footage.
- Agentic production repositories are workflow references, not proof that their generated videos meet our quality standard.
- No dependency is installed into the production environment until its exact licence, runtime, cloud compatibility and smoke test pass.
- No API key, account secret, cookie or personal token may be committed to GitHub.
