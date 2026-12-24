# Study cinetic for our graphics

*Helper report, 2026-11-27 09:58 UTC*

I've written the brief below. All numbers come from cinetic's own source and references, not from memory. Frame counts are cinetic's 60 fps frames (1 f is about 16.7 ms), and I give milliseconds next to them. Sizes are px at 1080p, so they map 1:1 onto your 1920×1080 frames. Paths are relative to `/home/user/leonxlnx/cinetic/skills/cinetic/`. Its main lesson for you: carry motion across every cut, front-load every arrival, and never animate a blur radius.

## 1. Type
**Curves** (exact values, `assets/remotion-starter/src/lib/anim.ts`):
- snapOut `cubic-bezier(.137,.758,.128,.926)`: words, with opacity and rise as one tween.
- glideOut `(.172,.687,.393,.943)`: the default arrival.
- M.rise `(.17,.75,.29,.83)`, M.oversize `(.232,.902,.794,.997)`, E.out `(.16,1,.3,1)`.
- strongInOut `(.673,.077,.288,.943)`: camera moves.
- Exits: buildIn `(.525,.079,.724,.331)`; launchIn `(.556,.053,.835,.188)` goes into a cut and is fastest on its last frame.
- Exponential forms: expOut(k) = (1−e^(−kt))/(1−e^(−k)) and expIn(k) = (e^(kt)−1)/(e^k−1). Zooms run in log space: s = from·(to/from)^ease(p).
- Laws: no linear motion, never scale from zero, never fade a statement out (a fade over 12 f is a tell). Source: `references/motion-tokens.md` §1, §7.

**Calm reveal** (each word): opacity over 28 f (467 ms) on snapOut, and a rise of 0.33 line-height over 22 f (367 ms) on M.rise. Words start 11–12 f apart, and each gap is 0.7–1.4× that, set by the previous word's length. No blur. A third of the word shows on its first frame and 90% by 0.25 s. Source: `references/copy-and-type.md` §8.

**Hero that lands solid** (`land`): the line cuts in at ×1.7 (range 1.28–1.9) and settles in 34–36 f (≈580 ms) on M.oversize. Opacity goes 45%→100% in 6 f. Its colour cools from the accent to ink and finishes about 12 f before the scale. The strongest version: the first word at ×2.67 with a 6 px defocus held, snapping sharp in one frame when the second word lands. Optional lock punch: scale 1 + 0.018·hitPulse(t,1,4), where hitPulse is a quarter-sine up to 1 at `attack` frames, then e^(−t/τ). No overshoot on type. Sources: `assets/remotion-starter/src/fx/TypePresets.tsx` (TYPE_PRESETS), `references/devices/type-arrivals.md` ("Oversized landing").

**YES → WHEN? (erode-rise)**, about 40 f in all:
- Hold the line 54 f (0.9 s) so YES is read first.
- YES erodes from its last letter, one letter every 3 f (50 ms). Each letter fades over 6 f with opacity 1−min(1, 1.6q), through a horizontal-only blur copy (σ 10 px) at opacity 0.9·sin(πq).
- The new letters start 6 f in, 2–6 f apart. Each rises 0.45 em over 20 f (333 ms) on snapOut, with opacity min(1, 2.5r), arriving red and cooling to ink.
- The slot width reflows over 24 f.
- Sources: `assets/remotion-starter/src/fx/TypeFx.tsx` (ErodeRise), `TypePresets.tsx` (erode).

**Year counter 2014→2026:**
- Use tabular figures. Each digit is a masked strip at 1.2 em pitch, and each change rolls 12–16 f on expo-out.
- Value = round(lerp(a, b, E.out(p))) over about 80 f, computed on whole frames, with the last value landing exactly on the cue frame.
- For 12 steps, the stepped tail reads better: gaps of 1,1,1,2,2,3,3 f into the landing.
- Source: `assets/remotion-starter/src/fx/Roll.tsx`, `references/devices/data-and-numbers.md`.

**Typing** (`fx/TypeOn.tsx`):
- A person types at 30 characters a second (range 19–45), in bursts, with a beat around commas and a slower last word.
- The cursor is solid while typing and blinks 30 f on / 30 f off when idle.
- Hold at least 72 f (1.2 s) after the typing ends.
- Cinetic never types a headline: typing is only for something being typed.

**Holds:** after a line resolves, hold max(0.87 s, 0.6 s + 0.117 s per word). Never read slower than 3 words a second. While text is read, the camera stays under 90 px/s and 15%/s. Source: `references/timing-grid.md` §9.

**Size and spacing:**
- Calm display 160 px, weight 500, −0.01 em; hero 200 px, 500, −0.01.
- Bold display 200 px, 600, −0.035; hero 240 px, 600, −0.04. Tracking tightens as size grows.
- Statement lines are at least 72 px. Nothing under 36 px stays in focus for more than 6 f. Contrast at least 4.5:1, statements 7:1.
- Use one display token everywhere. Wide tracking at rest is a "tell". Source: `references/copy-and-type.md` §7.
- Cinetic doesn't cover tracking for all-caps; fit it to the face.

**Motion blur** (`references/finishing.md` §2):
- Choose a policy: crisp, or a 180° shutter only on frames faster than 900–1200 px/s.
- Do it outside the browser: render sub-frames at f ± 0.25 frame, average in float, quantise once.
- Samples: 1 under 2 px/f, otherwise clamp(ceil(0.5·speed/3), 4, 48).
- Never sample across a cut. Compute digits, the cursor and the grain seed from `Math.round(frame)`.
- For HTML pages, render at fps×4 and run `scripts/accumulate.py 'frames/*.png' out.mp4 --uniform 4 --in-fps 240`.
- Faking it: a fixed one-axis gaussian with σ = px/s × 0.0048, or a streak 0.3–0.5× the per-frame travel above about 720 px/s.
- Ceiling: 60–80 px/f before the samples show as stepped copies.

**Blur radii:** never animate one. Cross-fade at most 2 copies at fixed levels (0.75, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32 px). Chromium draws under 0.75 px as fully sharp, so clear an entrance blur by 60% of the move. Source: `references/chromium-rendering.md` #16–17.

## 2. Documents
- **Push:** linear in log space, about the line that matters, 2–8.5% per shot. Under a read, 1–3%/s. Type never scales with the plate.
  - A push that lands on a line: ×1.04–1.07 over 12–42 f, reaching 60/85/97% of the move at 25/50/75% of its time. Then a one-way creep of 0.06–0.2% per frame.
  - Source: `references/motion-library/camera-type.md` #2, #28, #30.
- **Depth of field:**
  - For a desk seen from above, use a focus band: sharp from 26% to 79% of the frame height, about 5 px at 12% and 90%, 8 px at the edges. Two copies only.
  - Pair each blur step with a dimming step (92→70%) and a scale step (−5 to −6%).
  - Rack focus: 6, 4, 1, 0 px over 4 f.
  - Source: `references/motion-library/effects.md` #1.
- **Paper:** a static fibre noise, luma sd about 1 (paper doesn't crawl). Or editorial grain at about 2.5% luma, 1 px, re-seeded every second frame. Cinetic bans beige, cream and amber as paper or glow, so grade the paper neutral-cool and keep the lamp near-white. Sources: `references/motion-library/backgrounds.md` #18, `SKILL.md` Hard bans.
- **Highlighter and marker:** cinetic treats this as the film's single signature, used on one line at most. Source: `references/devices/marks-markers-and-annotations.md`.
  - Highlight block: about 25 px feather, padding 0.1 em, height 0.98 em. It grows in 6 f, parks 24 f, wipes off in 12 f.
  - Marker pen: about 30 px wide with round caps 1.1× the width. It writes in 20 f on stdInOut (the `stdInOut` table in `anim.ts`), holds 8–10 f, and erases in 16 f in drawing order.
  - Its dry edge is ±2–3 px from a fixed-seed feTurbulence (baseFrequency 0.18, scale 5), so the edge never boils.
  - Keep the red out of the neon zone (OKLCH C ≥ 0.27, or L ≥ 0.8 with C ≥ 0.18).
  - Cinetic draws these opaque. If you use multiply over the paper (my adaptation), bake the colour into the plate, because opacity and multiply erase the dither and it bands.
- **Pinning an element into a plate:**
  - Read the four corners off plate stills (first and last frame, every 0.5 s if the camera moves) and interpolate a matrix3d per frame.
  - Keep its whites just under the plate's brightest white, blur it 0.5 px, and lay the plate's grain over it.
  - Its shadow comes from the plate's key and takes the ground's hue, never grey: opacity 0.18 (up to 0.45 on deep night grounds), offset = height × cot(key elevation), penumbra 1.5 px for a hard lamp or 4–10 px for a soft one, contact shadow at 0.32 with a 5 px blur.
  - Match the grain by measuring the standard deviation of a flat patch on the plate and on your render.
  - Sources: `references/imagery.md` ("Pin"), `references/lighting.md` §1, `references/motion-library/effects.md` #23, #30.

## 3. Transitions and camera
- **Every hard cut carries something** (`references/transitions.md` §1): the ground kept, an anchor held within 10 px, a blur at the seam, or motion carried in the same direction. At most 10% of cuts may be bare.
- **Match cut** (`references/transitions.md` §2, §5):
  - Keep the anchor's centre within 10 px. Its size may jump.
  - The outgoing shot accelerates over its last 8–12 f.
  - The incoming shot opens one step further along, at 0.4–1.4× the outgoing speed (house 0.7), then decays ×0.85–0.9 a frame to rest in about 36 f.
  - Match every property: position, size, colour, blur, shadow.
  - This fits your straight-cut rule. Skip cinetic's "≤8 f dissolve under a bloom".
- **Cuts with nothing else to carry:** push 3% into the cut over 20 f, open the next shot 8% big and settle it over 30 f. Use 14% for act breaks. Source: `references/camera.md` §3.
- **Drift on stills:** cinetic bans periodic float outright (no sine, no bob, no back-and-forth). A hold may be completely still. Its "life" is a one-way creep of at most 0.2 px/f (12 px/s) or 1.5%/s. Handheld jitter (±1 px, ±0.1°, re-seeded each frame) is for footage only, never type. Source: `references/camera.md` §7.
- **Pushes:** 1.5–3× over 30–70 f, peaking around 5% scale a frame. A whip builds ×1.12–1.2 a frame to a peak of 110–220 px/f at 0.55 of the move, then brakes ×0.8–0.85. Cut on the peak frame, with a directional streak 0.4–0.5× the travel.
- **Impacts:** a payoff camera punch is +1.2% × hitPulse(t,3,7). A snap zoom builds 16 f, jumps on one frame, lands over 22 f, with a 4 px defocus on the jump frame. Source: `references/motion-tokens.md` §10.

## 4. Finishing (`references/finishing.md`)
- **Banding:** a gradient spanning fewer than about 30 code values bands. This applies to canvas 2D gradients too (my inference: they are 8-bit). Compute in float, add ±1 LSB triangular dither, quantise once, load it as an image at full opacity. Check at a ×12 contrast stretch. `scripts/dither-gradient.py` does this.
- **Grain:** sigma 1.2–3 on 0–255, monochrome, 1–1.5 px, re-seeded per frame, never on type, one strength for the whole film.
  - Final soften: 0.5–0.6 px gblur.
  - A lens vignette clears to 55% of the half-diagonal and reaches −20 to −35% at the corners.
  - Never pure black: use ink at OKLCH L 0.15–0.18.
- **Colour:** BT.709 limited range with all four tags. Keep `setparams` in the ffmpeg chain, use PNG frames for dark gradients, CRF 14 for the master, and 10-bit for masters you will regrade.
- **Chunked renders:** parts of 240 frames or fewer, with boundaries on cuts, joined with `-c copy`.
- **Gates:** `scripts/forensics.py film.mp4 --cuts … --freeze-ok … --no-audio` runs on any MP4. It fails on:
  - motion-stop: a move dies in one frame from above 15% of its peak speed.
  - motion-decay: moves fall from peak to 20% speed in a median under 3.5 f at 30 fps.
  - motion-snap: more than 0.6 one-frame changes per 3 s.
  - dead-stretch: 2.5 s with no change at all.
  - It also checks judder (1 px stairs), banding, smear and dissolves.

## 5. What makes it look cheap (`references/taste-and-slop.md`, `references/craft-rules.md` §8)
- Symmetric word fade-ins, statements fading out, crossfades, two layers fading through black.
- Overshoot on type, even (metronome) staggers, stall-then-lurch, linear zooms, aimless float.
- Glow or halo on type, a light pool behind a line, haze over dark grounds, visible grain at 10% or more, light leaks, glitch.
- The accent left parked: it should hold about 0.3 s and cool to ink over about 13 f.
- A blurred line left on screen for more than 6 f.
- A sweep reveal that spells another word partway through. Check the in-between frames of "1933 – 2026" and "WHEN?".

**What doesn't transfer:** the sound, logo and UI-kit rules, and the house ban on serif and italic (a supplied brand overrides it). Cinetic's "no credits in the picture" and "no fade to black mid-film" match your rules.

**From your memory notes:** you rejected a matched dissolve and asked for a straight cut, with the object in the same place on both sides. Supers sit on a dark, plain part of the establishing shot. Story supers don't count as labels. Nothing new to save.
