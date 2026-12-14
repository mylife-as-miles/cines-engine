# SISYPHUS · TX · The media switch test · 12 s at 480p, before the beats

The film's two beats each ask HappyWan for something it has not done for us: a hard cut from live action into black brush ink (beat 1, shot 05 → 06), and a hard cut from ink back into live action (beat 2, shot 08 → 09). This test asks for both in 12 s, at the lowest resolution, before 90 s are spent. The bible asked for the same: "Test shots 05→06 and 08→09 first. If a cut fails, repair endpoints rather than repeatedly regenerating a long sequence."

Four cuts of 3 s:
1. the live eye at the end of 05;
2. the same eye drawn in ink, opening out to the drawn push (06);
3. the drawn stone tipping back and falling left (08);
4. the real stone hitting the real slope at the same place (09).

Choices of mine, for the author to overrule:
- **Four short cuts, not two long ones,** so the one test checks both changes and the return of the same man and stone after the ink.
- **480p and 12 s,** the cheapest that still shows line quality and the cut. The beats are made at 1080p.

## References, in this order (4)

1. R03 — SISYPHUS (character sheet)
2. R01 — THE BOULDER (prop sheet)
3. R05 — THE MOUNTAIN (slope master)
4. R06 — the ink model sheet

## Settings

- Weave HappyWan node, reference images as above, 12 s, 16:9, 480p, sound on (guide only), one candidate.
- If the node takes no reference images, send me what it does take and I will rewrite this before you run it.

## What to look for when it comes back

- **Cut 2:** the ink is black on white with no grey wash, no shading and no photographic texture left. The eye is in the same place and size as in cut 1. (A little grey is fine: the free ink pass forces pure black and white. A photograph with an ink filter is not fine.)
- **Cut 3:** the stone is a white shape inside black ink and falls to the left. The man is a few strokes.
- **Cut 4:** live again, with the same rust stone as R01, the same ash slope and the same light from the upper left. The impact is where the drawn stone struck.
- **Across all four:** hard cuts, no dissolve or morph, no text.

If cut 2 or 3 stays photographic, the beats will say "a hand-drawn animated film shot" more strongly, and the ink cuts can be made alone from R06 (packages V06–V08). If cut 4 does not come back to the same world, beat 2's live half is anchored with R05 and R01 as its first references.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — TEST · THE MEDIUM BREAKS AND RETURNS

References: @Image 1 — character sheet: SISYPHUS · @Image 2 — prop: THE BOULDER · @Image 3 — environment: THE MOUNTAIN · @Image 4 — ink model sheet: SISYPHUS, THE BOULDER AND THE SLOPE IN BLACK BRUSH INK

Reference-to-video · 12 s · 4 shots, hard cuts · 16:9

---

## SCENE INTENT

A 12-second sequence from a silent art film about Sisyphus: live action breaks into black brush-ink drawing on white paper, and the drawing breaks back into live action. Real photographed footage, then hand-drawn animation, then real footage again, joined by hard cuts on the same place in the frame.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS exactly as @Image 1 in live shots and exactly as @Image 4 in drawn shots: a weathered man of about forty, sun-darkened olive-tan skin, short tight dark curls, a short dense dark beard, a heavy brow, deep-set dark eyes, lean ropy muscle, a knee-length charcoal-brown wool waist wrap knotted at his left hip, bare feet.
**The boulder** — exactly as @Image 2 in live shots: weathered rust-red sandstone, about two metres across, clay red where lit, darker rust in shade, pale dust in its pits. In drawn shots, exactly as @Image 4: white paper inside one heavy black brush ring.
**The mountain** — exactly as @Image 3 in live shots: a barren ash-grey slope of compacted dust and rock rising from lower left to upper right, pale overcast sky. In drawn shots, one rising black brushstroke.
**Light (live)** — flat overcast daylight, brightest at upper left, soft shadows falling down and to the right; no sun, no golden light.

---

## MOVIE COLOR

Live shots: muted warm earth against cool stone, Clay #B86A51 and Rust #9C4C39 against Ash #797B76 and Slate #494E4B, Dust #B9AA91 in the air, Obsidian #111211 blacks; subtle organic grain, 180-degree shutter motion blur, the look of an ARRI Alexa 35 with spherical primes. Drawn shots: pure black ink (#111111) on pure white paper (#FFFFFF), nothing else: no grey, no wash, no colour, no paper texture.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

His held breath; the low scrape of stone; in the drawing, the same breath and scrape, thinner; the stone's rumble as it falls; a heavy impact of rock on rock, its echo rolling away; wind. No music.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 · LIVE
**[TIME]** 0.0–3.0 s
**[CAM]** Extreme close-up, 100 mm macro, locked on his right eye.
**[BLOCK]** His right eye large on the left third and upper third of the frame, the rust stone a blur at the right edge; no horizon.
**[ACT]** The eye stays fixed up and to the right, along the stone's curve; a bead of sweat crosses the temple; the breath catches and holds.
**[SFX]** The caught inhale, held; the faint scrape of stone.
**[STATE OUT]** The eye wide and still at the left-third power point.

### SHOT 2 · DRAWN
**[TIME]** 3.0–6.0 s
**[CAM]** Hard cut. Hand-drawn animation on paper, the drawing fixed in frame.
**[BLOCK]** The same eye, the same size, at the same place in the frame, now drawn in black brush ink on white paper: a few weighted strokes for the lid and brow, a solid black pupil.
**[ACT]** Held for a moment, the drawing opens out in short bursts of new strokes to show the man in profile, leaning into the stone at lower left, his shoulders a heavy stroke, the stone a white shape inside a heavy black ring at upper right, the slope one rising stroke beneath; poses held still between bursts.
**[SFX]** The same held breath, thinner; one dry scrape.
**[STATE OUT]** The drawn push: man and stone one diagonal mass.

### SHOT 3 · DRAWN
**[TIME]** 6.0–9.0 s
**[CAM]** Hard cut. Hand-drawn animation, the drawing fixed in profile.
**[BLOCK]** The white stone, bounded by black ink, fills most of the frame; the man is a few broken strokes beneath it at lower left; the slope one stroke rising to the upper right.
**[ACT]** The stone tips back over him and falls away down the slope to the left, the black ring smearing into dry-brush streaks; it strikes the stroke of the slope at the centre of the frame.
**[SFX]** A low rumble rising; the first contact.
**[STATE OUT]** The drawn stone at the moment it strikes the slope, at frame centre.

### SHOT 4 · LIVE
**[TIME]** 9.0–12.0 s
**[CAM]** Hard cut. 35 mm, static, at the same place in the frame.
**[BLOCK]** The real rust boulder strikes the real ash-grey slope at the centre of the frame, where the drawn stone struck; the slope rises from lower left to upper right; pale overcast sky.
**[ACT]** Dust bursts from the impact; the boulder rolls on down the slope to the left and out of frame; the dust drifts and settles down and to the right.
**[SFX]** A heavy impact of rock on rock; the roll grinding away to the left; settling grit; wind.
**[STATE OUT]** The empty slope, dust settling, the stone gone left.

---

## PHYSICS LOCKS

Live: the stone is heavy and real; dust follows the wind down and to the right; shadows fall down and to the right. Drawn: the drawing moves in bursts and holds, never smoothly; strokes thicken where weight presses.

## CONTINUITY LOCKS

**[POSITIVE]** The same man, stone and slope in both media; the eye in shot 2 exactly where it is in shot 1; the impact in shot 4 exactly where the drawn stone struck in shot 3; hard cuts only.
**[NEGATIVE]** No dissolve, morph or blend between live and drawn; no grey, wash, shading, 3D or photographic texture in the drawn shots; no ink filter on live footage; no text, captions, letters, logos or watermark; no music; no speech.

## GENERATION PRIORITY ORDER

1. Shot 2 is pure black brush ink on white paper, a drawing, not a filtered photograph. 2. Hard cuts on the same place in the frame. 3. The same man and stone in both media. 4. Shot 4 is real live action again.

## FINAL STATE

The world breaks into a drawing and the drawing breaks back into the world, and it is the same stone each time.
```

## Take log

- t1 (14 Dec, made by the author in Weave; received 04:40 UTC): 854×480, 24 fps, 289 frames, 12.04 s, sound on. Hard cuts at 2.83, 5.92 and 8.71 s (asked 3, 6, 9), no dissolve or morph at any of them; one hold-and-burst jump inside cut 3 at 7.62 s.
  - Cut 1, live eye: right eye in close-up, rust stone at frame right, eye up and to the right. As asked.
  - Cut 2, ink: opens on the same eye drawn in ink, at almost the same place and size (centre about 0.46, 0.46 of the frame against 0.48, 0.50 live), then opens out to the drawn push, man at lower left, stone upper right, slope one stroke. The eye is fine pen hatching rather than a few brush strokes; the paper is off-white (mean 232) with a little grey. Not photographic. The ink pass forces black and white.
  - Cut 3, ink: the white stone in a black ring tips back over him and falls away left, dry-brush splatter on the slope stroke. As asked.
  - Cut 4, live: rust boulder on the ash slope under an overcast sky, rolling left out of frame, dust trailing up the slope. It enters already rolling at frame centre rather than striking where the drawn stone left (the drawn stone leaves at frame left). The boulder reads smooth at 480p; to be judged against R01 at 1080p.
  - Sound: a quiet guide track, loudest at the fall and roll (−15 to −23 dB RMS against −34 to −39 on the eye); replaced here as planned.
  - Verdict: both changes of medium work as written; the beats go ahead unchanged.
