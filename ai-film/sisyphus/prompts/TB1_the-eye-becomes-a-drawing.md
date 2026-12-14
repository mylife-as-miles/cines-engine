# SISYPHUS · TB1 · The eye becomes a drawing · 4 s bridge at 0:33 (live → colour cel)

The author, 14 December, on the media-switch test: "the transition of live action to ink was bad... It wasn't fluid". Their bible's T1: "Real skin loses colour and becomes a black brush contour on white... Match the pupil position, eyelid contour, gaze." Now that live and cel are separate generations (L1, C1), the change is made as its own short clip between their two meeting frames, so it flows instead of cutting.

Made **after** L1 and C1 are back. I send the two frames within minutes:
- **Start frame:** L1's last frame, the live eye (exported here at full size).
- **End frame:** C1's first frame, the cel eye, scaled and placed here so the pupil sits on the live pupil's pixel.

If Weave's HappyWan node takes no start and end frames, I build the bridge here for free: the live eye flattens to cel colour and its edges become line over about a second, into the cel eye.

## Settings

- Weave HappyWan node in start-and-end-frame mode: start frame and end frame as above, no other references.
- 4 s, 16:9, 1080p, sound on (guide only), one candidate.

## What to look for

- The pupil stays on the same spot from first frame to last; the eye never blinks, moves or looks at the lens.
- Skin texture flattens into colour and the edges become line; no dissolve between two pictures, no morph of the face's shape, no zoom.
- It lands exactly on the end frame.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — TB1 · THE EYE BECOMES A DRAWING

References: @Image 1 — start frame: the live eye (the last frame of the climb) · @Image 2 — end frame: the same eye in flat colour cel animation

Start-and-end-frame to video · 4 s · 1 shot, no cuts · 16:9 · live action becoming 2D cel animation

---

## SCENE INTENT

The moment a silent art film about Sisyphus leaves reality: at the peak of his effort, held on his eye, the real image turns into a drawing without a cut. The audience should feel the world give way while the man, and his gaze, stay exactly where they are.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS's right eye exactly as @Image 1 at the start and exactly as @Image 2 at the end: the same eye, lid, brow and gaze, looking up and to the right along the stone.
**Wardrobe override** — none.

**Location / environment continuity** — the stone's edge at the right side of the frame in both, real rust sandstone at the start, a flat clay-red shape at the end. No sky, no horizon.

**Props and temporal state** — the stone pressed against his brow, unmoving.

---

## MOVIE COLOR

From @Image 1's muted live palette, dusty olive skin, rust stone, deep shadow, to @Image 2's flat cel colours, one flat skin tone with one flat shadow tone, the stone flat clay red, black outlines; no grey wash, no gradient at the end.

**Influences, each with its purpose** — Marcell Jankovics, *Sisyphus* (1974): the line as the carrier of effort; grammar only.

**Camera package** — locked off on the eye, no zoom, no drift, no shake; the frame never moves; the eye's position and size identical from the first frame to the last.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

The held breath at the top of the inhale, in silence, then the start of a long exhale as the drawing arrives; faint wind. No whoosh, no transformation sound, no music.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1; the last frame exactly @Image 2.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE EYE BECOMES A DRAWING
**[TIME]** 0.0–4.0 s
**[CAM]** Locked off, exactly @Image 1's framing; it never moves.
**[BLOCK]** His right eye large at the left third and upper third, the stone filling the right edge, as in both frames.
**[ACT]** 0.0–0.8 s: the live eye holds, breath held. 0.8–3.2 s: the real image is drawn over from the edges inward: pores, sweat and skin texture smooth away into flat colour, the shadows harden into one flat tone, the colour mutes, and the contours of the lid, brow and iris become clean black lines, the pupil a solid black disc; the stone's rough surface flattens into one flat clay-red shape with a single outline. The eye never moves or blinks. 3.2–4.0 s: the finished drawing holds, exactly @Image 2.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The held breath; the start of the long exhale at 3.0 s; faint wind.
**[STATE OUT]** Exactly @Image 2: the eye in flat colour cel, looking up and to the right.

---

## PERFORMANCE ARC

SISYPHUS: the breath held at the peak of the effort, then the first release as the world becomes a drawing.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The medium breaks before he does: his gaze is the one thing that does not change.

---

## PHYSICS LOCKS

The eye, lid and brow keep their exact shape and place; nothing in the frame moves except the surface becoming a drawing; no morphing of the face's shape.

---

## AUDIO LOCKS

Breath only; no whoosh or transformation sound; no music; no speech.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Starts exactly on @Image 1, ends exactly on @Image 2; the pupil on the same spot throughout; one continuous shot.

**[NEGATIVE]**
- No cut, no cross-dissolve between two pictures, no zoom, no camera move, no blink, no look into the lens; no shading, hatching or 3D look in the drawing at the end; no glow, flash or particles; no text, logos or watermark.

---

## GENERATION PRIORITY ORDER

1. Starts on @Image 1 and lands exactly on @Image 2
2. The eye stays in place and does not move or blink
3. The real surface turning into flat colour and line, not a dissolve or a morph
4. Audio: the held breath, the exhale

---

## FINAL STATE

The world has quietly given way and only his gaze remains: the audience feels they have slipped inside his effort without being told.
```

## Take log

- t1:
