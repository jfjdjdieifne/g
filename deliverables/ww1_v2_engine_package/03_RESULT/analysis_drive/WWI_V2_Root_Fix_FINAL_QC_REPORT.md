# WWI V2 Root Fix — final render QC

## Deliverable
- **Full film:** `WWI_V2_Root_Fix_COMPLETE_9M14.mp4`
- **Runtime:** 9:14.40 (554.40 seconds)
- **Format:** H.264 High, 1920×1080, 30 fps; AAC-LC stereo, 44.1 kHz
- **Continuation:** 503.40 seconds / 15,102 frames; original V2 opening: 51.00 seconds
- **Drive:** https://drive.google.com/file/d/1WTnJDmTiIXsyy0IWO_NEtfXzZLIayRal/view?usp=drivesdk

## Timeline and audio
- Timing is based on decoded PCM sample counts rather than MP3 container duration.
- Continuation audio contains voiceover plus restrained story-specific SFX only; no music.
- Required designed holds are digital silence in the final AAC decode: 2 seconds after the Armenian Genocide passage, 6 seconds at the 11:00 Armistice hold, and 3 seconds at the end card.
- The approved 51-second opening's 1,530 video frames are frame-identical to the source. Its AAC audio was stream-copied without re-encoding; the final MP4 is remuxed for the concatenated timeline.
- **Runtime timeline JSON:** https://drive.google.com/file/d/1mUdzowSsiJSPkLg_EVskhHWd6QyM9cjg/view?usp=drivesdk

## Automated visual gate — PASS
| Metric | Continuation | Full film |
|---|---:|---:|
| Vivid pixel ratio | 0.378 | 0.376 |
| Hue families | 6 | 6 |
| Flat background ratio | 0.324 | 0.317 |
| Longest static window | 3.0 s | 3.0 s |
| Visual events per 10 s | 4.8 | 5.3 |
| Verdict | **PASS** | **PASS** |

Shot-by-shot visual review sheet: `engine/projects/ww1/fullfilm_v2_rootfix_01/preview/fullfilm_contact_sheet_final.jpg`.

The script remains labelled a draft because the user has not line-reviewed the continuation narration.
