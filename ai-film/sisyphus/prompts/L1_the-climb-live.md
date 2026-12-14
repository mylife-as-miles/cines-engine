# SISYPHUS · L1 · The climb, live · 33 s (shots 01–05, 0:00–0:33)

The author, 14 December, after the media-switch test: "I don't like the cinematography... where is the cel animation before the hand drawn ink...!?", then "we will separate my beat... We use our normal auteur prompt for live action and cel auteur prompt for cel". Asked what they disliked, they chose: light and colour, the eye close-up, framing and camera moves. So the film is now three generations, one per medium: **L1** live (0:00–0:33), **C1** cel then ink (0:33–0:59, `C1_the-drawn-struggle.md`), **L2** live (0:59–1:28, `L2_the-fall-and-return-live.md`). They are independent, so all three can run at once.

What changed from beat 1, for the cinematography:
- **Light and colour:** low, heavy cloud with texture, never a white sky; the light from the upper left falls behind him, so the side of his face we see sits in shadow with a rim on brow, cheekbone and the wet edge of the eye; muted, never orange skin; haze in layers.
- **The eye:** his brow and cheek pressed against the stone, the stone's grain sharp beside the eye, sweat and grit, the face half in shadow; the author's 100 mm macro push-in (the test had it locked).
- **Framing and camera moves:** the author's lens and movement table exactly, never square-on to the slope, something in front of the subject in every shot, the man beside the stone for its size, one frame with size (shot 03).
- **The films are named** in Influences, as the author's template has it (the test described them without names).

## References, in this order (4)

1. The clay image — the challenge's source frame (`out/source/clay.png`, untouched)
2. R03 — SISYPHUS (character sheet)
3. R01 — THE BOULDER (prop sheet)
4. R05 — THE MOUNTAIN (slope master)

## Settings

- Weave HappyWan node, reference images as above in this order; if it also takes a start frame, the clay image there as well.
- 33 s (or the nearest length the node offers above it; trimmed here), 16:9, 1080p, sound on (guide only), one candidate.

## What to look for

- 01 opens on the clay image and turns to stone in place.
- The sky is grey cloud with shape, never white; his face is in shadow on our side, rimmed from behind.
- He pushes left to right, uphill, from the stone's left side; the stone a head taller than him.
- 05 ends on the eye, large at the left third, upper third, still for the last second.
- No music, speech or text.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — L1 · THE CLIMB

References: @Image 1 — source frame: THE CLAY BALL · @Image 2 — character sheet: SISYPHUS · @Image 3 — prop: THE BOULDER · @Image 4 — environment: THE MOUNTAIN

Reference-to-video · 33 s · 5 shots, hard cuts · 16:9 · live action

---

## SCENE INTENT

The opening of a silent art film about Sisyphus. A clay ball becomes a real boulder, and a lone labourer pushes it up a barren grey mountain under a heavy sky. Every shot is effort only: hands, weight, a slipping foot, a held breath, an eye fixed uphill. By the last frame the audience is pressed against the stone with him and his breath has stopped.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS exactly as @Image 2: a weathered man of about forty, sun-darkened olive skin, short tight dark curls, a short dense dark beard, a heavy brow with a deep vertical crease, deep-set dark brown eyes, a straight strong nose, lean ropy muscle, calloused dust-grey palms, bare feet; dust in his hair and beard, sweat streaking the dust on his skin.
**Wardrobe override** — none: exactly as @Image 2, a knee-length charcoal-brown wool waist wrap, worn and dust-stained, knotted at his LEFT hip; he always faces right, so we see his right side and the knot stays on his far side. Nothing else on him.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 4: one barren slope of ash-grey scree, dark bedrock and compacted pale dust, a single worn track rising from lower left to upper right at about 25 degrees, a narrow ridge at upper right lost in low cloud; below, a valley filled with haze and layered grey ridges fading into fog. No plants, ruins, animals or other people.

**Props and temporal state** — THE BOULDER exactly as @Image 3: about two metres across, a head taller than him, slightly wider than tall, a soft flat at its base and a shallow dent on its upper right; rough weathered rust-red sandstone, deeply pitted and cracked, chipped edges, pale dust packed in every pit and crack; heavy, never smooth, never polished, never a ball. It moves only uphill to the right, slowly, only when he pushes.

---

## MOVIE COLOR

Muted, heavy, cold earth under a low overcast sky: Obsidian #111211 blacks, Slate #494E4B and Ash #797B76 rock, Dust #B9AA91 ground, the boulder Clay #B86A51 where the light touches it and Rust #9C4C39 in shade; his olive skin muted and grey with dust, never orange; the sky a low ceiling of grey cloud with shape and weight, darker toward the top of the frame, never white, never blown out. Low-key: the subject a stop or more under the sky, deep shadows that keep detail, moderate to high contrast. Dust in the air, layered haze, fog in the valley. Never golden, never sunlit, never saturated, never teal-and-orange.

**Influences, each with its purpose** — Robert Eggers and Jarin Blaschke, *The Northman*: the primary look, ancient-world realism, gloomy natural light, monumental bare land, a rugged body in a hostile place, restrained colour · Alejandro G. Iñárritu and Emmanuel Lubezki, *The Revenant*: physical suffering, the camera close to skin, breath and pain · Béla Tarr, *The Turin Horse*: patient, unhurried camera and the weight of repetition · David Lowery, *The Green Knight*: painterly composition and atmospheric depth. Grammar, never imitation of shots, characters or frames.

**Camera package** — the look of an ARRI Alexa 35 with spherical cinema primes · 16:9 · 24 fps · 180-degree shutter, natural motion blur · subtle organic grain · 50 mm (shot 1), 35 mm (shots 2–3), 85 mm (shot 4), 100 mm macro (shot 5) · the camera never energetic; every move slow and motivated; never square-on to the slope; something in front of the subject in every shot. One light plan for every shot: soft directional overcast from the upper left and behind him, as he faces right; his far side and back catch the light, the side of him we see falls into soft shadow with a thin rim along brow, nose, shoulder and arm; shadows fall down and to the right. Real pores, sweat, dust and imperfect skin.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Near silence, a faint rumble, a distant wind that rises and never stops. Then palms on stone, breath and the scrape of stone on rock settling into a rhythm; a slip of gravel; breathing moving to the foreground and catching, held in silence at the end. No music, no whoosh, no speech.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1, untouched: the reddish clay ball on the pale ground, a little below the centre of the frame, its soft shadow to the lower right, the pale backdrop behind; the same framing, size and light.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE OBJECT
**[TIME]** 0.0–5.0 s
**[CAM]** Locked off at the framing of @Image 1, 50 mm, centred still-life view; no zoom, drift, shake or focus change.
**[BLOCK]** The sphere alone, centred, resting on the ground; nothing enters or leaves.
**[ACT]** 0.0–1.5 s: the untouched clay ball holds. 1.5–4.0 s: in place, its surface hardens from the upper left into rough, pitted, cracked rust-red sandstone as @Image 3; the pale ground darkens into dusty ash-grey grit; the bright backdrop dims into grey haze and low cloud, the light falling a stop. The outline and centre never move. 4.0–5.0 s: the real stone holds, heavy and dark.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Near silence; a faint low rumble (1.5–4.0 s); distant wind rising.
**[STATE OUT]** The real boulder on dusty rock under grey haze, its shadow soft to the lower right; still.

### SHOT 2 — THE FOOT OF THE SLOPE
**[TIME]** 5.0–12.0 s
**[CAM]** Hard cut. Low angle, 35 mm, a foot above the ground on the downhill side, three-quarter to the stone's left flank, looking up the slope; dark out-of-focus scree close to the lens along the bottom edge. Opens close on the flank, then a slow dolly backwards, staying low, from 6.5 to 10.0 s, ending on a low-angle medium-wide: his braced feet at the bottom of the frame, the stone towering above his head at the right, the slope climbing into low cloud behind; still from 10.0 s.
**[BLOCK]** The stone fills the right two-thirds, a head taller than him. He stands downhill to the left of it, in the left third, facing right, seen from his right side, never toward the camera; the worn track rises behind and to the right into the haze; heavy grey cloud above.
**[ACT]** Two weathered, dust-grey hands enter from frame left and settle flat on the stone's left flank, fingers spread (5.0–6.5 s). As the camera pulls back his shoulders lean in, rear left leg straight, front right knee bent; nothing moves; he holds the inhale (6.5–10.0 s). He exhales and pushes: the stone moves uphill to the right a hand's breadth (10.0–12.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Palms on rough rock; one controlled inhale, held; the exhale; grit under a bare foot; the first grind of stone on rock.
**[STATE OUT]** He leans into the stone at about 45 degrees, palms flat on it, the stone a hand's breadth further uphill; pushing.

### SHOT 3 — THE ASCENT
**[TIME]** 12.0–20.0 s
**[CAM]** Hard cut. The film's frame with size: full-body profile, 35 mm, at hip height on the downhill side, a little below and behind him so the slope climbs away in perspective, not square-on; a very slow lateral track to the right at his pace, so he and the stone hold their place while dark boulders in the near foreground slide past out of focus; the slope's diagonal from lower left to upper right; behind them the mountain rises into low cloud and the valley falls away into layered grey haze.
**[BLOCK]** He is in the lower left of the frame, head to feet, facing right, seen from his right side, the knot on his far hip, about a quarter of the frame's height; the enormous stone above and ahead of him dominates the upper right, larger than he is; grey cloud in the upper left behind him; the ridge at the top right edge, half hidden in cloud.
**[ACT]** 12.0–17.0 s: slow pushes, one on each exhale: rear heel lifts, front foot steps up the track, the stone grinds forward a few centimetres and stops; he resets and pushes again; it gains barely a fraction of its width. 17.0–20.0 s: he pauses without letting go, arms straight, head low, his weight on the rock; only his ribs move.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Exhale on each push, inhale between; low rolling friction under each push; grit; in the pause only breath and wind.
**[STATE OUT]** He leans into the stone, weight on it, still; the stone a little further up, in the upper right.

### SHOT 4 — THE FOOTING
**[TIME]** 20.0–27.0 s
**[CAM]** Hard cut. Ground-level close-up, 85 mm, from the downhill side and a little behind the foot, restrained handheld: only the faint sway of a held breath, never a shake; loose grit in the near foreground soft, the foot sharp.
**[BLOCK]** His bare right foot on the left half, toes uphill to the right, cracked and grey with dust; the worn groove running up and to the right; the stone's dark lower edge at the upper right, its shadow over the ground ahead of the foot.
**[ACT]** 20.0–21.5 s: the foot searches for purchase; pebbles shift. 21.5–22.5 s: the heel slides back down the slope to the left a hand's breadth; pebbles roll away; the stone's edge stops. 22.5–24.0 s: the heel plants again in a shallow worn hollow. 24.0–27.0 s: the foot trembles, tendons standing, as he forces it forward a short step; the stone creeps on to the right.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Stones crunching; a sharp slip of gravel; the grind stops; a heavy exhale as it resumes.
**[STATE OUT]** The foot dug in a step higher, toes gripping, heel lifted, trembling; the stone creeping uphill.

### SHOT 5 — THE EYE
**[TIME]** 27.0–33.0 s
**[CAM]** Hard cut. Extreme close-up, 100 mm macro, at his eye height on his right side, close along the stone's surface; a slow, perfectly steady push in toward his right eye from 27.0 to 32.0 s, ending with the eye large on the left third and upper third, iris and pupil sharp; locked still from 32.0 to 33.0 s. No sky and no horizon anywhere in the frame.
**[BLOCK]** His face in profile facing right, his brow and cheekbone pressed hard against the stone, which fills the right half of the frame, its rough pitted grain sharp where it meets his skin and falling soft beyond; his shoulder and straight right arm dark in the lower left. The light comes from behind him at the upper left: a thin rim along his brow, lashes and cheekbone and a sliver of grey sky reflected in the wet of the eye; the rest of his face on our side in deep soft shadow.
**[ACT]** A bead of sweat cuts a line through the dust on his temple (27.5–30.0 s); grit clings to his brow and lashes. His jaw tightens; his nostrils flare; the vein at his temple stands. His eye stays fixed uphill, up and to the right along the stone's curve, never at the lens, unblinking from 30.0 s. At 32.0 s his breath catches at the top of the inhale and holds; his face locks.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Breath close, in the foreground; skin pressed on stone; the inhale catching at 32.0 s, held in silence; the scrape slowing; faint wind.
**[STATE OUT]** Held still: his right eye large on the left third, upper third, looking right and slightly up, the iris dark brown with a thin grey catchlight; the face in shadow; the breath held.

---

## PERFORMANCE ARC

SISYPHUS: braced → steady labour → the slip held → the whole effort gathered into one eye, the breath caught: never breaking, never performing, never looking for pity.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The object becomes a world; the climb narrows from the whole mountain to one eye, the door through which the film will leave reality.

---

## PHYSICS LOCKS

Real weight: the stone moves only uphill, slowly, only when he pushes, and stops the moment he eases; skin flattens on stone; sweat runs with gravity through the dust; pebbles roll downhill to the left; contact shadows under the stone and his feet; dust lifts at his heel and drifts down and right. No morphing except the clay becoming stone in shot 1.

---

## AUDIO LOCKS

Breath only from him, no words. No music, no whoosh, no heartbeat; the wind never stops.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- The opening frame exactly @Image 1. His face, build, wrap and LEFT-hip knot exactly as @Image 2; the boulder exactly as @Image 3; the mountain exactly as @Image 4. He pushes left to right, uphill, always from the stone's left (downhill) side, seen from his right side. The same low grey sky, the light from the upper left and behind him, shadows down and to the right, in every shot.

**[NEGATIVE]**
- No white or blown-out sky; no sun, sunset, golden light or lens flare; no saturated or orange skin; no teal-and-orange; no smooth, polished or toy-like stone; no look into the lens; no second person; no plants, birds, buildings or ruins; no armour, belt, sandals or jewellery; no change of the stone's size, shape or colour; no subtitles, captions, on-screen text, readable words, logos, watermarks or visible camera; no music; no speech.

---

## GENERATION PRIORITY ORDER

1. The opening frame exactly @Image 1; the clay becoming stone in place
2. The light and colour: low grey sky, his face in shadow on our side, muted, heavy
3. Character identity and the left-hip knot in every shot
4. The push left to right, uphill, from the stone's left side; the stone a head taller than him
5. Shot 5 ending on the eye, large at the left third and upper third, held
6. Performance truth: weight, the slip, the caught breath
7. Composition: something in front of the subject, depth, never square-on
8. Audio: breath, stone, grit, wind

---

## FINAL STATE

Crushing, silent effort with no end in sight: the audience is pressed against the stone with him, holding the same breath.

Use hard cuts only between shots, no morphing or dissolves; the only change inside a shot is the clay becoming stone in shot 1. Keep the man, the stone and the mountain identical in every shot. No subtitles, no captions, no on-screen text, no readable words, no logos, no watermarks. No music. No speech.
```

## Take log

- t1 (made by the author in Weave; received 14 Dec, 05:23 UTC; `out/intake/L1_t1.mp4`): 1920×1080, 24 fps, 793 frames, 33.04 s, sound on. Cuts at 5.0, 11.9, 20.2 and 26.8 s (asked 5, 12, 20, 27). The new light took: low heavy cloud with shape, low-key and muted, haze and layered ridges, the stone rough and pitted, the eye pressed against the stone with the face in shadow.
  - 01: the clay ball holds, then becomes the stone through a ghosted double exposure (about 1.7–2.6 s) and the stone is larger than the ball. To fix here, for free: a cut on the object or a scaled dissolve.
  - 02: hands arrive from the left, low angle under cloud; 03: the frame with size, he and the stone low on the diagonal, ridges in haze; 04: the foot; 05: the push to the eye, ending with the eye at about 0.39, 0.50 of the frame, face in shadow.
  - The last frame is TB1's start frame.
  - Fixed 14 Dec, free, in code (`tools/fix_l1_clay.py` → `out/fix/L1_t1_fix.mp4`, 793 frames, sound unchanged). Measured: clay at frame 20 centre (946, 528), radius 192; stone from frame 88 centre (958, 560), radius 500, so 2.6 times larger. Frames 0–20 are the take's; from 20 to 92 a slow eased push-in carries the ball to the stone's size and place, and from 56 to 100 the stone takes over through a wide soft wipe from the upper left, so the one outline hardens into stone and the light drops; from 100 the take's stone plays untouched. No second sphere is ever on screen. The push breaks the prompt's "locked off" for shot 01; a clean cut on the object is the alternative if the author wants the camera still.
