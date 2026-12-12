# SISYPHUS · V05 · The eye · shot 05 · 0:27–0:33 (6 s on screen, generate 8 s)

Act I, the last live shot before the medium breaks. Straight on from 04: the foot has found the groove, the push resumes. The bible:
> His face is pressed close to the stone. Sweat crosses his temple. The jaw tightens; the eye stays fixed uphill. The camera closes in on that eye until the iris dominates. His breath catches at the peak of effort.

This is the first half of the match test (T1). Its last frame becomes K06, the eye drawn in ink, and V06 opens on that.

Choices of mine, for the author to overrule:
- **The framing:**
  - It starts as a close profile at about 85 mm: his face in profile facing right on the left third, his forehead and brow pressed against the stone, which fills the right of the frame. We see his right side, so the sweat crosses his right temple, toward us.
  - It ends after a slow, steady push in: the right eye large on the left third, upper third, the iris and pupil sharp, the stone a rust blur at the right edge.
  - The end must be held still for the last second, so the last frame is clean and sharp for K06.
- **The eye looks uphill, up and to frame right past the stone's curve,** not at the viewer. The catchlight is high in the eye, from the brighter sky at upper left behind him.
- **The breath catch** is the shot's last sound, held over the last second. No grunt.
- **Generate 8 s:** the first 2 s are trimmed (models start slow). The film keeps 6 s ending on the held eye.

## References, in this order (3)

1. R03 — SISYPHUS (character sheet)
2. R01 — THE BOULDER (prop sheet)
3. R05 — THE MOUNTAIN (slope master)

## Settings

- **Model:** Weave video node, the film's model (proposed Kling 3; Veo 3.1 the alternative).
- **Format:** 16:9, 8 s (Veo: 8 s), highest resolution offered, sound on (a guide track).
- **References:** the three above. There is no start frame.
- **After, free:** the last frame is extracted and measured (pupil, iris, lid, tilt) for K06, the grade, and grain.

## What to look for when it comes back

- **His face:** R03's: brow, crease, beard, curls, age.
- **The stone:** in contact with his brow, rust and dry. It does not shift colour or turn smooth.
- **The push:** it ends on the eye and holds. There is no drift after it, no blink in the last 12 frames, and the eye is not looking out at us.
- **Sweat:** a sheen and one drop, not glitter. No tears.
- **The light:** soft, from behind him at upper left. No warm sun on the face.

## Inspiration for this shot (study only, never attached)

See `design/REFERENCES_STILLSLAB.md` and `design/REFERENCES_FRAMETHROWER.md`, shot 05. The table is filled from those files when the research is in.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — SHOT 05 · THE EYE · THE SLOPE, CLOSE ON SISYPHUS

References: @Image 1 — character sheet: SISYPHUS · @Image 2 — prop: THE BOULDER · @Image 3 — environment: THE MOUNTAIN

Reference-to-video · 8 s · 1 shot · 16:9

---

## SCENE INTENT

Sisyphus is at the peak of his effort, his face pressed against the boulder he is driving uphill. The camera closes slowly on his eye as his breath catches at the top of an inhale. By the last frame the audience is inside that one held moment of strain, the iris filling the frame, just before the world breaks.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS exactly as @Image 1: a weathered man of about forty, sun-darkened olive-tan skin, short tight dark curls damp at the temple, a short dense dark beard close to the jaw with a few grey hairs, a heavy distinctive brow ridge with a deep vertical crease between the brows, deep-set dark brown eyes, a straight strong nose, lines at the corner of the eye.
**Wardrobe override** — none: wardrobe exactly as @Image 1 (a charcoal-brown wool waist wrap, out of frame in this shot); bare shoulders.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 3: the barren ash-grey slope rising to the right; in this close shot only a soft out-of-focus band of grey slope and pale overcast sky shows behind his head at the left of frame. Overcast midday, the sky brightest at upper left.

**Props and temporal state** — THE BOULDER exactly as @Image 2: weathered fine-grained rust-red sandstone, clay red where lit, darker rust in shade, small pits, pale dust in the hollows; it fills the right of the frame, his forehead and brow pressed against its surface; it is moving uphill to the right very slowly under his push.

---

## MOVIE COLOR

Muted warm earth against cool stone: his olive-tan skin and the boulder's clay red (#B86A51) and rust (#9C4C39) against the ash (#797B76) and slate (#494E4B) of the mountain behind; warm-neutral blacks, soft white-grey sky. Never golden, never teal-and-orange.

**Influences, each with its purpose** — the restraint of a held close shot in a silent film about labour: the face reads the effort without performing it. Influence is grammar, never imitation of shots, characters or frames.

**Camera package** — full-frame digital cinema look · 16:9 · 85 mm, ending effectively at 100 mm after the push · shallow but not paper-thin focus held on the eye · locked on a slow, steady push in. Soft, low-contrast, motivated light: the flat overcast sky, brightest at upper left behind him / the soft bounce of the pale dusty slope from below.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Close and intimate. His breathing moves to the front: two working breaths, then one long inhale through the nose that catches at its top and is held, silent, for the last second. Under it the low grinding scrape of the stone against the slope, slowing as he strains; a little skin-on-stone rasp at his brow. A thin, continuous mountain wind far behind. No music, no whoosh, no heartbeat.

---

## FIRST-FRAME ANCHOR

His face in profile facing right on the left third of the frame, head low, his forehead and brow pressed to the rust stone that fills the right half; his right eye open, turned up and to the right along the stone's curve, toward the slope above; a bead of sweat at the hairline above the temple; behind his head at the far left, a soft band of grey slope and pale sky.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1
**[TIME]** 0.0–8.0 s
**[CAM]** Close profile, 85 mm, at his eye height, camera on his right side looking across him toward the stone; a slow, perfectly steady push in from 0.0 to 7.0 s toward his right eye, ending with the eye large on the left third and upper third of the frame, iris and pupil sharp, the stone's surface a rust blur at the right edge; locked and still from 7.0 to 8.0 s.
**[BLOCK]** He leans into the stone, his forehead pressed to it, the stone filling the right half of the frame and moving to the right a few centimetres over the shot; his shoulder and the top of his straight right arm cross the bottom left corner; nothing else in the frame.
**[ACT]** He is pushing with everything. A bead of sweat runs from the curls at his temple down across it toward his cheekbone (1.0–4.0 s). His jaw tightens; the muscle at the hinge of the jaw stands out; his nostrils flare on the inhale. His eye never leaves the slope above: fixed uphill to the right, unblinking from 5.0 s to the end. At 6.0 s his breath catches at the top of the inhale and he holds it; everything in his face locks.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Breath through the nose, close (0.0–6.0 s); the inhale catching at 6.0 s and held in silence to 8.0 s; stone scraping slowly on rock under everything, slowing; faint wind far behind.
**[STATE OUT]** Held still: his right eye large on the left third, upper third, looking right and slightly up, the lid wide, the iris dark brown with a soft high catchlight, sweat on the temple; the breath held; the stone at the right edge.

---

## PERFORMANCE ARC

SISYPHUS: working steadily under the load → the effort gathers into the jaw and the eye → the breath catches and holds: a man at the very edge of what a body can do, not giving up, not breaking, simply held.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The eye is the door between the two worlds: this frame's eye is matched exactly by the drawn eye that opens the next shot, so the medium breaks while the man does not.

---

## PHYSICS LOCKS

Real skin under strain: the skin of the brow flattened where it presses on the stone, sweat moving with gravity and following the skin's contours, never jumping; the stone moves very slowly and only to the right; dust grains on the stone stay on the stone; the hair damp and still; no wind on the face strong enough to move the curls.

---

## AUDIO LOCKS

Breath only: no words, no hum, no music, no added sound effects with no visible source; the breath per the Voice DNA; the inhale held silent at the end.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- His face, brow, crease, beard and curls exactly as @Image 1; the stone exactly as @Image 2; overcast light brighter from the upper left behind him; he faces and looks to the right (uphill); the push ends on the eye and holds still.

**[NEGATIVE]**
- No look into the lens, no blink in the last second, no tears, no glitter sweat, no warm sunlight on the face, no sunset, no lens flare, no second person, no text, captions, logos or watermarks, no change of the stone's colour, no camera shake, no cut.

---

## GENERATION PRIORITY ORDER

1. Character identity (the face) and the eye held sharp at the end
2. The slow, steady push ending on the eye on the left third, then still
3. Performance truth: the sweat, the jaw, the caught breath
4. The stone in contact and its texture
5. Colour and the overcast light
6. Audio: breath and scrape only

---

## FINAL STATE

The breath held at its limit: the audience is inside one moment of effort that cannot last, waiting for something to give.
```

## Take log

- t1:
