# 00 — Reference & Source Inventory + Technical Metadata
**REFINTEL Phase 1 · 2026-12-18 · workspace: /home/user/video_studio**

## 1. Engine identity (what we found)
The "engine" is **NOT a folder on Drive** — Drive only holds media. The engine is the Git repository
`github.com/jfjdjdieifne/g`, branch **`arena/b2ef2032-g`** (NOT `main`), release `studio-2026-10-16-v1`.
Cloned read-only to `video_studio/engine_src/repo/` (552 files, do not modify, do not push).

| Component | Location | Role |
|---|---|---|
| Shared engine runtime | `youtube_documentary/engine/runtime/` | the renderer/production pipeline |
| Style system | `youtube_documentary/engine/STYLE_REGISTRY.json`, `STYLE_PLAYBOOK.md` | selectable styles |
| Film projects | `youtube_documentary/engine/projects/<slug>/` | per-film scripts, scene direction |
| Studio control | `studio/tools/projectctl.py` (doctor/brief/init/gate) | onboarding + gates |
| Reference lab (previous attempt) | `youtube_documentary/engine/reference_lab/` | earlier reference tooling |
| Explainer engine snapshot | Drive `explainer_engine_src.zip` (7 MB, inside WWI V2 folder) | engine source at WWI V2 time |

WWI v2 (the user's best output) = **`WWI_V2_Root_Fix_COMPLETE_9M14.mp4`** (9:14.4, 16,632 frames @30fps,
1920×1080). Per `WWI_V2_Root_Fix_RUNTIME_TIMELINE.json`: **the intro = first 51.00 s**
(`WWI_Explainer_Intro_v2.mp4`, preserved frame-identical in the film), continuation = 503.4 s of acts 1–9.
Per user decision (2026-12-18): **only the intro is in scope for perfection**; the continuation is not liked.

## 2. Local analysis copy of the intro (primary subject)
| File | Drive ID | Bytes | Tech |
|---|---|---|---|
| `1 - WWI Intro v4 (HD draft).mp4` | 12TTC1LA_BtBpJVg5f-uMoIt8Mw9R2Zb- | 60,168,249 | h264 1920×1080, **30/1 fps, 1501 frames**, 50.033 s, aac 48 kHz stereo, 9.62 Mbps |

Frame-extraction test: `intro_frames_full/frame_%08d.jpg` — **1,501 / 1,501 frames extracted, 0 skipped**
(q:v 2, fps_mode passthrough). Count matches `nb_frames` exactly. Audio: `intro_audio/intro.wav` (49.941 s, 48 kHz).
Machine artifacts: `01_WWI_INTRO_METADATA.json`, `02_frame_index.csv` (1501 rows: diff, optical-flow mag+dir,
brightness, edge density, 3×3 activity grid), `03_motion_analysis.json`, `04_audio_analysis.json`.

Other WWI intro versions on Drive (for later comparison, not yet downloaded):
`NULTRACE_WWI_Intro_Teaser_V2_FINAL/V3/V4/V5/V5_1/V6` (49 s), `1 - WWI Intro - new engine (HD draft)` (49.9 s),
`1 - WWI Intro v3` (50 s), `NULTRACE_WWI_intro_from_zero_motion_proof_REVIEW_ONLY` (8.9 s motion proof).

## 3. Reference videos — YouTube (the videos whose ideas we want to understand)
User statement: the references are the YouTube downloads + Instagram reels. Full inventory:

| # | Video | ID | Channel | Duration | On Drive | Local status |
|---|---|---|---|---|---|---|
| 1 | The Disturbing TRUTH About Vaping | xkfctt5038w | MagnatesMedia | 27:27 | yes 154,032,842 B | ✅ downloaded + 14 chunks (120 s) |
| 2 | Apple Is Now Completely F*cked | jnQBhiipsQM | Moon | 17:29 | yes 338,293,925 B | ✅ downloaded + 9 chunks (120 s) |
| 3 | WW2 OverSimplified Part 1 | _uk_6vfqwTA | OverSimplified | 13:45 | yes 83,792,230 B | ✅ downloaded |
| 4 | WW2 OverSimplified Part 2 | fo2Rb9h788s | OverSimplified | 15:34 | yes 101,426,886 B | ✅ downloaded |
| 5 | The Dark Truth About PayPal | DwTK_VT54OY | MagnatesMedia | 57:34 | no | ⏳ pending |
| 6 | The Incredibly Satisfying Collapse of Dubai | rWgWd-4L9uY | Moon | 3:01:42 | no | ⏳ pending |
| 7 | Crypto: The World's Greatest Scam | ORdWE_ffirg | James Jani | 54:18 | no | ⏳ pending |
| 8 | AI Just Crossed the Terrifying Line | ujkD4SxPKOI | Kurzgesagt | 21:44 | no | ⏳ pending |
| 9 | Why Everything is Going Wrong for Saudi Arabia | U_UoAZrOTNU | RealLifeLore | 25:20 | no | ⏳ pending |

Notes: (a) Drive `download_file` caps at **100 MiB** per transfer; videos 1–4 were fetched to the workspace,
1–2 via the public `drive.usercontent.google.com/download?...&confirm=t` endpoint (files are link-readable),
then split into lossless 120 s chunks (`media/reference_videos/chunks_*`) per user instruction.
(b) Full narration transcripts of all 9 + chapter lists already exist from an earlier session
(`REFERENCE_ACCESS_REPORT.md`, 2026-10-14) — visuals were never analysed until now.

## 4. Reference videos — Instagram
| File | Bytes | Tech | Content (observed) |
|---|---|---|---|
| `cf00c45165fa449daad56c05a69a44cd.mp4` | 8,726,681 | h264 720×1280 vertical, 30 fps, 516 frames, 17.2 s, aac | IG reel (@CREA.VISUALS): "Opus 5.5 cooked — Comment CLAUDE for full guide"; shows an AI style-transfer workflow: a portrait turned into a sepia "film-noir" cinematic card ("Crime never pays — his only currency", ring product shot). Demonstrates editorial transformation of a plain asset into a designed cinematic frame. |

Only one Instagram-origin file identified so far (hash-named, vertical). If more reels exist, they need to be
uploaded to `YouTube Downloads` and will be ingested automatically.

## 5. WWI intro — headline technical facts (OBSERVED)
- 30.000 fps constant, 1501 frames, 50.033 s, yuv420p, 1920×1080.
- **Zero hard cuts** (ffmpeg scene>0.25 → none; even scene>0.1 shows no full replacement): the whole intro
  is one continuously transforming canvas (document → stamp → date card → photo → clouds → map → evidence
  table → war map).
- 960/1501 frames are near-static (optical flow < 0.2 px) — motion arrives in 16 discrete bursts
  (mean flow 0.83 px, p95 4.78 px, max 15.78 px at f1234–1243 = the invasion-arrow sweep).
- Biggest pixel change of the whole intro: f357 (11.90 s) diff=66.06 — the white-flash/whip transition.
- Audio: continuous narration + designed SFX bed; 10 silence spans ≥0.25 s (0.26–0.48 s micro-beats +
  1.26 s end hold at 48.65–49.91 s).

## 6. Deliverable map (this folder)
| File | Content |
|---|---|
| `00_INVENTORY_AND_METADATA.md` | this file |
| `01_WWI_INTRO_METADATA.json` | ffprobe + extraction record |
| `02_frame_index.csv` | per-frame metrics, all 1501 frames |
| `03_motion_analysis.json` | cuts, diff peaks, motion bursts, flow stats |
| `04_audio_analysis.json` | RMS profile, onsets (189), silences, 0.5 s blocks |
| `05_WWI_INTRO_EVENT_TIMELINE.md` | event cards + A/V sync report |
| `06_DEEP_SEGMENT_9.7-20.2s.md` | frame-accurate deep analysis + WHY examples |
| `07_EDITORIAL_PRINCIPLES.md` | transferable principles + reference comparison |
| `08_UNCERTAINTIES.md` | what evidence cannot establish |
| `09_ARCHITECTURE_PROPOSAL.md` | integration into the existing Video Engine |
| `05_vaping_0_60_motion.json` + `_frame_index.csv` | reference forensics, Vaping 0–60 s |
