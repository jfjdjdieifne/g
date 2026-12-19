# 08 — Uncertainties & What the Evidence Cannot Establish
Rules: OBSERVED = supported by frames/audio/metadata. INFERRED = reasoned interpretation. HYPOTHESIS =
possible but unproven. Nothing below is claimed as fact beyond its label.

## About the WWI intro
1. **Flash duration (D3):** f352 is white in the 5-frame strip; whether the flash is 1, 2, or 3 frames
   and whether it is a hard white or a blown-out motion blur cannot be settled from the sampled strip.
   Full-res consecutive frames f350–354 exist (`intro_frames_full/`) — a 1-frame re-inspection would settle it.
2. **Stamp/texture authoring:** the WAR stamp reads as a textured raster overlay (OBSERVED it moves with
   the document layer). Whether the texture is a scanned real stamp or a procedural asset is NOT knowable
   from pixels alone; the engine source (`explainer_engine_src.zip`, `MONTAGE_THEORY.md`) may say — not
   yet audited line-by-line.
3. **Narration word-timing:** no transcript/SRT for the 51 s intro exists in the inspected artifacts
   (the film-level script draft only says what the intro already covers). Audio onsets (189) and 0.5 s
   RMS blocks are OBSERVED, but mapping events to specific *words* needs either the original VO takes
   (in recovery ZIPs on Drive) or ASR. All A/V sync claims above are event-level, not word-level.
4. **Music vs SFX bed:** RMS/ZCR/flatness blocks suggest a designed SFX bed + voice, no melodic music
   (the film script says "Music: none in the continuation; restrained SFX"), but the intro's exact layer
   split (which hit is SFX vs ambience) is not separated — stems were not available.
5. **"37 DAYS" counter semantics:** OBSERVED the counter appears at ~33.7 s. What it counts (days from
   Sarajevo to war — matching the historical 37 days) is INFERRED from history + position; the intro
   itself may label it differently at full resolution.
6. **Which intro version is "the" approved one:** the analysis subject is `1 - WWI Intro v4 (HD draft)`
   (50.03 s). The film embeds `WWI_Explainer_Intro_v2.mp4` (51.00 s incl. end hold). Frame-identity
   between v4 and the film's v2 intro is NOT verified (v4 is 0.97 s shorter — likely the end-hold trim).
   If the user wants the *film's* intro perfected, we must pull the first 51 s of
   `WWI_V2_Root_Fix_COMPLETE_9M14.mp4` (211 MB, beyond the 100 MiB connector limit — fetchable via the
   public endpoint used for Vaping/Apple) and diff it against v4.

## About the reference videos
7. **Vaping/Apple/WW2 analysis depth:** only Vaping 0–60 s is ingested so far (frame index + stats).
   Visual event cards for it are 1 fps observations; frame-accurate event segmentation of the other
   segments is pending (files and chunks are local and ready).
8. **ffmpeg scene detection found 0 cuts in Vaping 0–60 s** despite a cut-driven look (diff_max 201.7 =
   flash frames). Explanation not settled: likely transitions through black/smoke fall under the 0.25
   threshold or land on duplicated frames. Needs per-frame review of the 1 fps strip before claiming
   cut counts.
9. **Instagram references:** only one IG-origin file identified (vertical reel). If the user has more
   reels, they are not yet on Drive under recognizable names; the inventory cannot claim completeness.
10. **Channel production claims** (OverSimplified=AE, Kurzgesagt=Illustrator+AE, RealLifeLore=GEOlayers…)
    come from the channels' own descriptions (2026-10-14 session, `REFERENCE_ACCESS_REPORT.md` §1) —
    self-declarations, not verified pipelines.

## About the engine history ("how did it reach this level?")
11. **Provenance of the intro's design:** OBSERVED artifacts show a long iteration chain
    (NULTRACE_Teaser V2→V6, intro new-engine→v4, motion-proof 8.9 s, quality_gate.py,
    EXPLAINER_VISUAL_SYSTEM.md). The claim "the engine made it" is supported by
    `explainer_engine_src.zip` + `WWI_intro_from_zero_motion_proof` naming and the runtime timeline,
    but exactly which engine version produced which render has NOT been traced file-by-file.
12. **Quality gate coverage:** `quality_gate.py` exists (5.2 KB) in the V2 folder; what it actually
    verifies (technical vs editorial) is unread at this point. The mission's rule — "a passing test is
    not creative approval" — must be checked against its actual code before we trust it.

## Methodological limits of this session
13. Optical flow here is 2-D Farneback on 320×180 downscales: it cannot separate camera-zoom from
    layer-scale with certainty (E1 "camera push-in" vs "document scaling" is INFERRED from the fact that
    background texture does not scale — good evidence, still inference).
14. No object tracking / segmentation / OCR pass has been run yet (planned Phase-1 extensions); text
    contents in this report were read visually from frames, not OCR'd.
15. 2-core / 2 GB sandbox: full-resolution flow or video-wide ML passes are out of scope here; the
    pipeline is designed for windows, not whole films, on this machine.
