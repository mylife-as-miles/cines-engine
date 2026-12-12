# SISYPHUS · V01 · The object · shot 01 · 0:00–0:05 (5 s on screen, generate 5 s)

Act I opens on the challenge's own image. The bible:
> A reddish clay ball sits in the precise composition supplied by the challenge: pale background, central sphere, soft shadow. Hold the untouched image. A faint rumble enters. Its surface hardens into rough terracotta stone as the pale ground becomes dusty rock. The shape and centre of the sphere do not shift.

This is the film's first transformation (clay into stone). It runs from the untouched clay image to K01, the same frame as live stone. K01 also opens V13, so the film ends where it began.

Choices of mine, for the author to overrule:
- **First and last frame:** the untouched clay image as the start frame and K01 as the end frame. The model only has to make the one difference between them, in order. The frame is locked and nothing else moves.
- **The timing:**
  - 0.0–1.5 s: the untouched clay holds.
  - 1.5–4.0 s: the change. The skin hardens from the top-left (the lit side) outward, and the ground turns to dusty rock from beneath the sphere outward.
  - 4.0–5.0 s: K01 holds to the end.
- **No person in this shot.** The object is the subject; he arrives in 02.
- **No sound of a transformation.** The rumble is felt rather than heard, and the wind rises from near silence. Neither is a whoosh.

## References, in this order (2)

1. The clay image, untouched (`out/source/clay.png`): start frame
2. K01 — the opening frame as live stone: end frame

## Settings

- **Model:** Weave video node, the film's model (proposed Kling 3; Veo 3.1 the alternative).
- **Format:** 16:9, 5 s (Veo: 6 s, with the extra second trimmed from the end hold), highest resolution offered, sound on (a guide track).
- **Frames:** the clay image as start frame, K01 as end frame. If the node has no end frame, use the start frame only; the prompt carries the change.
- **After, free:**
  - The first frame is checked against the clay image: it must be the untouched image.
  - The sphere's outline is checked through the change, by differencing frames 0, 36 and 119 against the clay image.
  - Then the grade and grain, from where the stone becomes real.

## What to look for when it comes back

- **The opening:** frame 0 is the clay image unchanged, with no zoom, re-crop or colour shift.
- **The sphere:** its outline and centre never move. It does not wobble, squash, rotate or roll.
- **The change reads as hardening,** not as a dissolve between two pictures: the surface turns to stone and the ground to grit.
- **The end:** it holds on K01: rust sandstone, pits, dust, a pale overcast haze behind.
- **Nothing else:** no hand, no person, no second object, no text.

## Inspiration for this shot (study only, never attached)

See `design/REFERENCES_STILLSLAB.md` and `design/REFERENCES_FRAMETHROWER.md`, shot 01. The table is filled from those files when the research is in.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — SHOT 01 · THE OBJECT · CLAY INTO STONE

References: @Image 1 — start frame: THE CLAY BALL (the challenge's image, untouched) · @Image 2 — end frame: THE BOULDER, the same frame in live stone

First-and-last-frame-to-video · 5 s · 1 shot · 16:9

---

## SCENE INTENT

The film begins on the plain reddish clay ball every entrant was given. Without moving, it becomes real: its soft skin hardens into weathered rust stone and the pale ground beneath it into dusty rock. By the last frame the audience knows this is no longer a toy or a lump of clay but a heavy, ancient stone, and that something is about to be asked of it.

---

## GLOBAL LOCKS

**Character identity** — none in this shot: no person, no hands. The object is the subject; the man arrives in the next shot.
**Wardrobe override** — none: no person in this shot.

**Location / environment continuity** — the composition of @Image 1 throughout: a pale, seamless ground and backdrop, the sphere a little below the centre of the frame, its soft shadow falling to the lower right. As the shot proceeds, the ground becomes pale, dusty ash-grey rock (fine compacted grit, a few small grey pebbles) and the backdrop a soft, even, pale grey-white overcast haze with no visible horizon line, exactly as @Image 2. Overcast midday light, brightest at upper left.

**Props and temporal state** — THE BOULDER: at 0.0 s the reddish clay ball of @Image 1, soft, matte, thumb-pressed; by 4.0 s exactly the stone of @Image 2: weathered fine-grained rust-red sandstone, clay red (#B86A51) on its lit upper left turning darker rust (#9C4C39) on its lower right, the clay's facets now weathered planes, small pits, fine hairline cracks, pale dust in the hollows, dry and matte. Its outline, size, shallow dent on the upper right, flattened base and centre never change.

---

## MOVIE COLOR

Muted warm earth against cool stone: the boulder's clay red (#B86A51) and rust (#9C4C39) against the pale ash (#797B76) of the dusty ground and the soft white-grey haze; warm-neutral blacks, only in the contact shadow. Never golden, never teal-and-orange.

**Influences, each with its purpose** — the stillness of a single object held long enough to become strange: a still-life that is quietly alive. Influence is grammar, never imitation of shots, characters or frames.

**Camera package** — full-frame digital cinema look · 16:9 · the framing of @Image 1 exactly (a 50 mm still-life view, the sphere centred a little low) · everything in focus · locked off, not a millimetre of movement. Soft, low-contrast, motivated light: the flat overcast sky, brightest at upper left / the soft bounce of the pale ground from below.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants. (Not heard in this shot.)

---

## AUDIO DESIGN

Near silence at the start: the faintest room of open air. At 1.5 s a faint, very low rumble enters beneath hearing, as of rock settling deep in a mountain, felt more than heard; it fades by 4.0 s. A distant mountain wind slowly becomes audible from 1.0 s and is steady by the end. No music, no whoosh, no crackle, no transformation sound.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1, untouched: the reddish clay ball sitting on the pale ground, a little below the centre of the frame, its soft shadow to the lower right, the pale backdrop behind; the same framing, size and light.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1
**[TIME]** 0.0–5.0 s
**[CAM]** Locked off at the framing of @Image 1, 50 mm still-life view, the sphere a little below the centre of the frame; no zoom, no drift, no shake, no change of focus for the whole shot.
**[BLOCK]** The sphere alone in the frame, centred, resting on the ground; nothing enters or leaves.
**[ACT]** 0.0–1.5 s: the untouched clay ball holds, completely still. 1.5–4.0 s: its surface hardens, starting at the lit upper left and spreading across it: the smooth clay skin turns to weathered, pitted rust-red sandstone with fine cracks and pale dust in its hollows; at the same time the pale smooth ground beneath it turns to pale, dusty ash-grey grit with a few small pebbles, spreading outward from under the sphere; the backdrop softens into an even, pale overcast haze. The sphere's outline and centre do not move. 4.0–5.0 s: the stone of @Image 2 holds, completely still.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Near silence; a faint, very low rumble (1.5–4.0 s); distant wind rising from 1.0 s and steady by the end.
**[STATE OUT]** Exactly @Image 2: the real rust boulder on pale dusty rock, a soft overcast haze behind, its shadow to the lower right; still.

---

## PERFORMANCE ARC

THE BOULDER: a soft object anyone could shape → hardening from the lit side outward → a stone that cannot be shaped, only moved.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The challenge's clay becomes the stone of the myth without moving; this exact frame returns at the end of the film, so the beginning is also the place he must start again.

---

## PHYSICS LOCKS

The sphere is heavy and does not move, roll, rotate, wobble, bounce, squash or grow; its shadow stays exactly where it is; the change is a change of material, not of shape; dust and grit lie still on the ground; no particles fly.

---

## AUDIO LOCKS

No voice, no breath, no music; the rumble very faint and low, the wind distant; no whoosh, crackle or magical sound for the change.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Frame 0 is @Image 1 unchanged; the last frame is @Image 2; the sphere's outline, size, centre, dent and shadow identical throughout; the light from the upper left throughout; the frame locked.

**[NEGATIVE]**
- No person, no hands, no second object, no camera movement, no zoom, no rotation of the sphere, no dissolve or cross-fade look, no glow, sparks or magic particles, no cracks splitting the sphere open, no colour shift of the whole image, no text, captions, logos or watermarks, no visible horizon line, no sky details, no plants.

---

## GENERATION PRIORITY ORDER

1. The first and last frames kept exactly as @Image 1 and @Image 2
2. The sphere's outline and centre never moving
3. The change read as hardening from the lit side outward
4. The locked frame
5. Colour and the overcast light
6. Audio: near silence, faint rumble, rising wind

---

## FINAL STATE

A quiet unease: something soft has become immovable, and the stillness feels like a task waiting to begin.
```

## Take log

- t1:
