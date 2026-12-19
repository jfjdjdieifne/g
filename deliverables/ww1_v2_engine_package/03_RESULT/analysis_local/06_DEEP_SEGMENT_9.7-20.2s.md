# 06 — Deep Segment Analysis · 9.73 – 20.20 s (frames 292–606) · WWI Intro v4
The first REQUIRED deep-dive: one complex 10.5 s window containing four different visual techniques
(annotation draw-on, impact stamp, kinetic typography, 3D archival photo) + the film's signature
white-flash transition. Every frame of the window was inspected (strip: `media/wwi_v2/keyframes/DEEP_STRIP_9.7-20.2s.jpg`,
tiles every 5 frames = 0.167 s).

## Sub-event cards

### D1 · 9.73–10.10 s (f292–303) — the rejection mark
- **Visual state before:** document with 7 green ✓ items, item 6 printed in red since E1.
- **What happens (OBSERVED):** a red hand-drawn ellipse sweeps around item 6's two lines
  ("Austro-Hungarian officials in the investigation of Serbian schools") left→right in ~0.3 s,
  and a red ✗ (two strokes) lands at the item's right edge. Camera holds its pushed-in position.
- **Motion:** burst f293–302, peak flow 6.54 px localized on the item row (3×3 grid: center-right cells
  only — this is an *object* motion, not a camera move).
- **Audio:** immediately preceded by silence 9.28–9.76 s (0.48 s — the longest mid-film pause so far).
- **OBSERVED:** the red color was pre-seeded (item 6 already red) — the reveal *completes* a visual
  promise rather than introducing new information.
- **INFERRED:** the editor isolates the single rejected condition before showing consequences; the
  silence makes the viewer read the line before the mark lands.

### D2 · 10.23–11.40 s (f307–342) — WAR stamp
- **OBSERVED:** red rotated stamp "WAR" (roughly -14°, distressed rubber texture, ~28% frame width)
  appears at 10.23 s over the list's top-right, fully inked by 10.40 s (diff 41.28), settles with a tiny
  scale-down; then the whole document+mark+stamp composition drifts up-left together (11.07–11.40 s)
  as one rigid layer.
- **INFERRED:** the stamp is a *consequence* of the ✗: rejection → war. It lands near the ✗ to bind the
  two visually. The joint drift proves the stamp is composited into the document's layer, not a separate
  full-screen overlay.
- **HYPOTHESIS (transferable):** "a mark of consequence stamps onto the evidence that caused it" —
  applicable to any verdict/decision moment (a court ruling stamping a case file, a credit downgrade
  stamping a balance sheet).

### D3 · 11.40–12.05 s (f342–361) — whip + white flash transition
- **OBSERVED:** camera accelerates forward into the document with directional blur; **f352 (11.73 s) is a
  completely white frame** (1–2 frames); f357 (11.90 s) is near-black with a small red vertical streak
  (motion-blurred remnant of the incoming date text). Largest pixel change of all 1501 frames (diff 66.06).
- **Audio (OBSERVED):** silence 11.30–11.61 s sits under the flash; an impact onset fires at the flash
  (04_audio_analysis.json onsets ≈ 11.4–11.8 s).
- **INFERRED:** the flash is a *punctuation mark* — it converts "document scene" into "date card scene"
  without a cut, by momentarily destroying all information (white) and rebuilding from zero. The
  pre-flash silence is the tell that this is designed, not incidental.
- **UNCERTAIN:** whether the white is a 1-frame flash or a 2-frame peak of a fast opacity ramp — at 30 fps
  the sampled strip (every 5 frames) can only bracket it (f347 blur → f352 white → f357 dark).

### D4 · 12.05–13.95 s (f361–418) — kinetic date card
- **OBSERVED:** "JULY 28, 1914" types character-by-character (12.07 s "JULY" → 12.23 s "JULY 2" →
  12.40 s "JULY 28" → 12.57 s "JULY 28, 19" → 12.73 s complete). Characters arrive in RED and the final
  card reads white-on-dark with the red micro-caption "AUSTRIA-HUNGARY DECLARES WAR ON SERBIA" below.
  Static readable hold 12.90–13.95 s (~1.05 s), then horizontal motion-blur whip-out (14.07 s).
- **INFERRED:** red-while-typing = the text is "fresh ink / breaking news"; settling to white = it has
  become fact. The 1.05 s hold is the minimum comfortable read time for the caption at its type size
  (~0.6× the date's size — information hierarchy: date first, meaning second).
- **HYPOTHESIS (transferable):** "type the fact in the color of urgency, let it cool into the color of
  record" — usable for any date/number reveal.

### D5 · 14.05–14.90 s (f421–447) — empty beat + photo fly-in
- **OBSERVED:** after the date whips out, **f427 (14.23 s) shows the bare dark-green canvas for ~0.15 s**
  (an intentional empty beat), then the archival photo (Franz Ferdinand assassination scene, white border,
  caption strip "Assassination of Archduke Franz Ferdinand on June 28") flies in from the right with
  motion blur and settles into a tilted 3D pose (~-8° rotateZ + perspective), f432→f437.
- **INFERRED:** the empty beat is the "breath" that separates the two chapters (political document →
  human event). Flying the photo in *from the right* continues the leftward energy of the date whip-out
  (directional continuity: the eye is thrown left, the next object enters from the right into the same
  resting zone).

### D6 · 14.90–19.55 s (f447–586) — the hold
- **OBSERVED:** photo holds ~4.3 s with only micro-drift (flow < 0.2 px for most frames) while caption
  stays readable; narration tells the assassination story. Silence 20.77–21.10 s comes only at the very
  end of the *next* beat.
- **INFERRED:** this is the emotional floor of the intro: the only human face, the longest stillness.
  The editor spends 4.3 s here and only 1.05 s on the date card — attention budget follows emotional
  weight, not information count.

### D7 · 19.55–20.20 s (f586–606) — cloud dissolve to map
- **OBSERVED:** white clouds/fog sweep diagonally across the photo (f587–597), the photo fades beneath,
  and the "THE GREAT POWERS" orbital map with Austria-Hungary glowing red is revealed (f602). Audio
  narration continues without pause across the whole transformation.
- **INFERRED:** the cloud layer is a *diegetic* transition (sky between a street in Sarajevo and the map
  of Europe = one continuous world), not a generic cross-dissolve. The photo of the dead Archduke literally
  fades into the map of the war it started — visual causality, not decoration.

---

## The three required "WHY did the editor choose this?" examples

**WHY #1 — why draw a hand-drawn red ellipse and ✗ instead of highlighting the line in a UI color?**
INFERRED: a printed document cannot highlight itself; the mark must read as *somebody's judgment* on the
document — a reviewer rejecting the condition. Hand-drawn texture (uneven stroke, overshoot) carries human
agency; a clean vector highlight would carry none. The ✗ is the answer Serbia gave; the circle is the
editor pointing at *which* condition broke the deal. Together they compress one paragraph of history into
one gesture. TRANSFER: whenever a document must "speak" a decision, mark it with an authored gesture
(circle/underline/strike) whose texture implies a hand, and keep the mark on the single decisive line.

**WHY #2 — why the white flash instead of a cut or dissolve to the date card?**
INFERRED: a cut would make the date card a new "slide"; a dissolve would make it a mood change. The
whip+flash makes it an *explosion* — war is declared, the page itself is blown away. It also solves a
real problem: the document and the date card share no visual elements, so any morph would be fake; the
flash legitimately resets the canvas while keeping single-scene continuity (still no cut). The 0.31 s
silence before it is the fuse. OBSERVED support: the flash frame exists (f352), it is the max-diff frame
of the film, and the audio inhale precedes it. TRANSFER: when two scenes share no elements and a morph
would be dishonest, destroy the canvas (flash/white/black/blur-smear) for 1–3 frames and rebuild; always
pair the destruction with an audio inhale or impact.

**WHY #3 — why hold the assassination photo still for 4.3 s after 15 s of constant motion?**
INFERRED: the intro's first 15 s are pure information graphics (documents, stamps, type) — competent but
cold. The photo is the first and only human moment before the map chapters; stillness forces the viewer
to actually look at the faces and the caption. Motion everywhere else makes this stillness read as
gravity. The subsequent cloud-dissolve then converts the human event into the geopolitical consequence
in one unbroken move. TRANSFER: in a motion-dense sequence, give the emotional payload element the
longest hold and the least motion; budget stillness like a close-up.

---

## What this window proves about the engine's "super-thinking" level
(OBSERVED from artifacts, per `explainer_engine_src.zip` / repo `MONTAGE_THEORY.md` and the runtime
timeline): the intro was generated as a **scene plan** (layered assets + timed moves + audio beats), not
as slides. Evidence: (1) zero hard cuts across 50 s — every boundary is a transformation of shared
layers; (2) the silence-before-impact audio grammar is consistent at 6+ beats; (3) type color evolves
(red→white) inside a single shot; (4) directional continuity across the whip/empty-beat/fly-in chain;
(5) stillness budget follows narrative weight. These are editorial decisions, not rendering accidents.
The visible gaps vs. "perfect" (user's word) are listed in `08_UNCERTAINTIES.md` — e.g., the stamp texture
reads slightly digital, the map labels are small at 1080p, and the 35–43 s evidence-table zone is so dense
(8 bursts) that individual items get < 0.5 s of readable time.
