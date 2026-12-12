# SISYPHUS · B1 · The climb · beat 1 of 2 · shots 01–06 · film 0:00–0:43 (43 s on screen, generate 45 s)

The first of the film's two HappyWan generations. This beat runs from the challenge's clay ball to the drawn push. It holds the first break of the medium, T1 ("reality breaks"): the live eye cuts to the same eye in brush ink. Beat 2 opens on shot 07, the drawn weight.

The author's text, shot by shot (`design/TREATMENT.md`):
> **01** A reddish clay ball sits in the precise composition supplied by the challenge: pale background, central sphere, soft shadow. Hold the untouched image. A faint rumble enters. Its surface hardens into rough terracotta stone as the pale ground becomes dusty rock. The shape and centre of the sphere do not shift.
>
> **02** Two weathered hands enter frame and settle against the boulder. A cut reveals its true scale: Sisyphus stands behind it, feet braced on a steep slope. His shoulders lean in. Nothing moves. He exhales and pushes again.
>
> **03** In a wide profile, the enormous stone occupies the upper-right of the frame. Sisyphus drives it uphill, left to right. It advances barely a fraction of its diameter. He pauses without letting go. His weight remains on the rock.
>
> **04** A bare foot searches for purchase. Pebbles shift. His heel slides backward, then plants again in a shallow worn groove. The boulder stops momentarily. His foot trembles as he forces it forward.
>
> **05** His face is pressed close to the stone. Sweat crosses his temple. The jaw tightens; the eye stays fixed uphill. The camera closes in on that eye until the iris dominates. His breath catches at the peak of effort.
>
> **06** The pupil occupies exactly the same place in the frame. Real skin loses colour and becomes a black brush contour on white. Pull back into the same push. His broad back compresses, his elbows straighten, and the stroke thickens where his weight concentrates. His foot digs in again. The stone continues turning uphill.

The author's direction for these shots: 01 a centred object, 50 mm, locked; 02 a low-angle medium, 35 mm, slow dolly backwards; 03 a full-body profile, 35 mm, slow lateral tracking, the Diagonal (he low in the frame, the boulder dominating the upper part); 04 a ground-level close-up, 85 mm, restrained handheld; 05 an extreme facial close-up, 100 mm macro, slow push in, claustrophobic (no horizon); 06 matched perspective, then fixed profile framing.

Choices of mine, for the author to overrule:
- **Beat timing:**
  - 01 0–5 s, 02 5–12 s, 03 12–20 s, 04 20–27 s, 05 27–33 s, 06 33–45 s.
  - The author's times are kept, except that 06 runs one second longer (to 0:43). Beat 2 then starts at 0:43.
  - The last 2 s of 06 are the drawn push held. They are spare for the edit.
- **02 has no cut inside it.** The author's text has a cut from the hands to the reveal. The author's camera table has "slow dolly backwards — reveal its immense scale". I follow the table: the shot opens close on the hands and pulls back, low, to a medium-wide in which his braced feet just come into the frame. The treatment says "feet braced", so the medium is widened to show them.
- **03's track keeps pace with him.** He gains only a fraction of the stone's width, so the track is very slow. A few foreground stones slide past to show the progress.
- **05 has no sky.** This is the author's composition B: his shoulder, his face and the stone fill the frame from the first frame to the last.
- **T1 is a hard match cut inside the generation, not a morph.** The bible's own rule is "Generate compatible endpoints rather than relying on a single uncontrolled style-morph clip". A hard cut keeps that rule even inside one take. If the drawn pupil lands off the live pupil, the free fix is to scale and shift the drawn part in the edit until they sit on the same pixel.
- **Films are not named in the prompt.** They are described as grammar, as in every V prompt, so the model does not copy their frames.
- **The camera look is named once** ("the look of an ARRI Alexa 35 with spherical cinema primes"). The negatives forbid any visible camera, text or logo.

## References, in this order (5)

1. The clay image — the challenge's source frame (`out/source/clay.png`, untouched)
2. R03 — SISYPHUS (character sheet)
3. R01 — THE BOULDER (prop sheet)
4. R05 — THE MOUNTAIN (slope master)
5. R06 — SISYPHUS, THE STONE AND THE SLOPE IN BRUSH INK (ink model sheet)

## Settings

- **Model:** the Weave HappyWan node, in its reference mode (reference images), with the five images above in this order.
- **Start frame:** if the node also takes a start frame, put the clay image there as well, and keep it as Image 1 in the list so the numbers in the prompt hold.
- **Format:** 45 s, 16:9, 1080p.
- **Sound:** on. It is a guide track only: the effects are made locally.
- **Candidates:** one.
- **Prompt length:** 14,940 characters. HappyWan takes up to 25,000. If the node refuses it or cuts it short, tell me the limit and I will fit the prompt to it without losing a lock.
- **After, free:** the pupil match at 33 s; the ink pass on 33–45 s (pure black and white, holds and bursts); the grade and grain on 0–33 s.

## What to look for when it comes back

- **01:**
  - The first frame is the clay image.
  - The sphere does not move or change size while it turns to stone.
  - No hands, man or mountain appear in 01.
- **The man in 02–05:** R03's face, brow crease, beard, curls and build. The wrap is knotted at his left hip, on the far side, so it barely shows.
- **Screen direction:** every push goes left to right, uphill. He is always on the stone's left (downhill) side.
- **03:** he is low in the frame and the stone dominates the upper right. He is a full figure, head to feet, and is not tiny.
- **04:** the handheld is a breath, not a shake.
- **05:**
  - No sky.
  - The push ends on the right eye at the left third, upper third, and holds still for the last second.
  - No blink and no look into the lens.
- **06:**
  - The cut lands on the drawn eye in the same place. The paper is pure white and the ink black, with no grey wash.
  - He is the same man on model with R06: the brow stroke, the nose line, the black beard and the knot loop.
  - The stone is a white mass in a black ring.
- **Throughout:**
  - Overcast light from the upper left; shadows fall down and to the right.
  - No sun, no gold, no teal.
  - No music, no speech, no text.

## Inspiration for this beat (study only, never attached)

The author's leads:
- **The Northman:** the primary live look.
- **Jankovics's *Sisyphus* (1974):** the primary animation. This is the author's own study stills; it is not in FrameThrower.
- **The Revenant:** physical suffering.
- **The Turin Horse:** pacing. It is not on StillsLab or FrameThrower.
- **The Green Knight:** composition.
- **The Red Turtle:** silent storytelling.

The frames below are from `design/REFERENCES_STILLSLAB.md` and `design/REFERENCES_FRAMETHROWER.md`.

| Shot | Lead | Frames to study | Take | Not taken |
| --- | --- | --- | --- | --- |
| 01 | The clay image itself | FrameThrower: 500 Days of Summer ([view](https://framethrower.ai/#frame/72899694-74e9-84f2-541a-44f2495bae22)) | One small object alone, centred, in a pale empty frame | Its pool of light: ours is flat |
| 02 | The Revenant (the body against the land) | StillsLab: Valhalla Rising 16, 17 ([gallery](https://stillslab.com/gallery/valhalla-rising)); FrameThrower: The Prowler ([view](https://framethrower.ai/#frame/7439e098-ff64-944e-7beb-1f21dd70dece)) | Hands and face set on rock; the slope seen from its foot | Night blue, the rope, black and white |
| 03 | The Green Knight (composition), The Red Turtle | FrameThrower: The Red Turtle ([view](https://framethrower.ai/#frame/fe4167b2-13f8-ca7d-0797-42aac71d4814)), The Last Temptation of Christ ([view](https://framethrower.ai/#frame/afe03d83-1539-411a-98ae-f06f53f85ec9)); StillsLab: Dune: Part Two 99 | The slope as one diagonal line; the mass of the land against the man | The green-grey tint, the red-brown ground, the orange sand |
| 04 | The Revenant | StillsLab: The Revenant 97, 79 ([gallery](https://stillslab.com/gallery/the-revenant)), Dune: Part Two 103, Society of the Snow 157 | The body's angle on the slope; a foot in ground that gives way | The blue grade, the snow, the boot |
| 05 | The Revenant | StillsLab: The Revenant 169, The Lighthouse 109, Dune: Part One 107; FrameThrower: Deep Red ([view](https://framethrower.ai/#frame/0e696349-5d8a-dd5a-0f29-08db55b436fc)) | The held breath close to the lens; sweat at the temple; a face against flat light | The wide lens on the face, the night grade, the stare into the lens |
| 06 | Jankovics's *Sisyphus* (study stills) | FrameThrower animation: Towa no Quon 3, clip 0599 ([view](https://framethrower.ai/animation/towa-no-quon-03?clip=0599)); The Tale of the Princess Kaguya, clip 0594 ([view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0594)) | An eye made of a few heavy lid strokes; the face drawn hard at the peak | The grey wash, the colour, the stare into the lens |

Northman and Green Knight frames: `design/REFERENCES_DIRECTION.md`.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — BEAT 1 · THE CLIMB

References: @Image 1 — source frame: THE CLAY BALL · @Image 2 — character sheet: SISYPHUS · @Image 3 — prop: THE BOULDER · @Image 4 — environment: THE MOUNTAIN · @Image 5 — model sheet: SISYPHUS, THE STONE AND THE SLOPE IN BRUSH INK

Reference-to-video · 45 s · 6 shots, hard cuts · 16:9 · live action 0–33 s, then 2D animation in black brush ink 33–45 s

---

## SCENE INTENT

A 45-second sequence from a silent art film: a clay ball becomes a real boulder, and a lone labourer pushes it up a barren grey mountain until the strain is too much for a real image to hold and the world becomes black brush ink on white paper. Every shot is effort only: hands, weight, a slipping foot, a held breath, an eye fixed uphill. By the end the audience is inside his effort and knows only the way we see him has changed.

---

## GLOBAL LOCKS

**Character identity (live, 5–33 s)** — SISYPHUS exactly as @Image 2: a weathered man of about forty, sun-darkened olive-tan skin, short tight dark curls, a short dense dark beard, a heavy brow with a deep vertical crease, deep-set dark brown eyes, a straight strong nose, lean ropy muscle, calloused dust-grey palms, bare feet.
**Wardrobe override** — none: exactly as @Image 2, a knee-length charcoal-brown wool waist wrap knotted at his LEFT hip; he always faces right, so we see his right side and the knot stays on his far side. Nothing else on him.
**Character model (ink, 33–45 s)** — SISYPHUS on model as @Image 5: the brow one heavy stroke, the nose one line, the beard a solid black shape, the wrap in outline with a small black knot loop past his far hip.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 4: one barren slope of ash-grey scree, bedrock and compacted pale dust, a single worn track rising from lower left to upper right at about 25 degrees, a narrow ridge at upper right. In ink: one rising brush stroke at the same angle; the rest of the page white.

**Props and temporal state** — THE BOULDER exactly as @Image 3: about two metres across, a head taller than him, slightly wider than tall, a shallow dent on its upper right; weathered rust-red sandstone, small pits, pale dust in the hollows. It only moves uphill to the right, slowly. In ink: the same silhouette as a white shape inside one closed, weighted black ring.

---

## MOVIE COLOR

Muted earth tones under an ambiguous overcast day: Obsidian #111211 blacks, Slate #494E4B and Ash #797B76 rock, Dust #B9AA91 ground, the boulder Clay #B86A51 where lit and Rust #9C4C39 in shade, his olive-tan skin; a pale white-grey sky. Moderate to high contrast; deep shadows that keep their detail; a little dust in the air, subtle haze, distant fog in the valley. Never golden, never sunlit, never teal-and-orange. In ink: two values only, black ink and white paper; weight shown by line thickness, never by shading.

**Influences, each with its purpose** — the gloomy light and monumental bare land of ancient-world realism; a survival film's closeness to skin, breath and pain; the patient rhythm of a slow film about an indifferent world; brush-ink animation where the line thickens with the load. Grammar, never imitation.

**Camera package** — the look of an ARRI Alexa 35 with spherical cinema primes · 16:9 · 24 fps · 180-degree shutter, natural motion blur · subtle organic grain · 50 mm (shot 1), 35 mm (shots 2–3), 85 mm (shot 4), 100 mm macro (shot 5) · the camera never energetic; every move slow and motivated. Light: soft directional overcast from the upper left, brightest sky at upper left; shadows fall down and to the right. Real pores, sweat and imperfect skin.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Near silence, a faint rumble, a distant wind that rises and never stops. Then palms on stone, breath and the scrape of stone on rock settling into a rhythm; a slip of gravel; breathing moving to the foreground and catching, held. Across the cut to ink the breath completes as a long exhale and the scrape turns drier. No music, no whoosh, no speech.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1, untouched: the reddish clay ball on the pale ground, a little below the centre of the frame, its soft shadow to the lower right, the pale backdrop behind; the same framing, size and light.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE OBJECT
**[TIME]** 0.0–5.0 s
**[CAM]** Locked off at the framing of @Image 1, 50 mm, centred still-life view; no zoom, drift, shake or focus change.
**[BLOCK]** The sphere alone, centred, resting on the ground; nothing enters or leaves.
**[ACT]** 0.0–1.5 s: the untouched clay ball holds. 1.5–4.0 s: in place, its surface hardens from the lit upper left into weathered, pitted rust-red sandstone as @Image 3; the pale ground turns to dusty ash-grey grit; the backdrop softens into overcast haze. The outline and centre never move. 4.0–5.0 s: the real stone holds.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Near silence; a faint low rumble (1.5–4.0 s); distant wind rising.
**[STATE OUT]** The real boulder on dusty rock, its shadow to the lower right; still.

### SHOT 2 — THE FOOT OF THE SLOPE
**[TIME]** 5.0–12.0 s
**[CAM]** Hard cut. Low angle, 35 mm, close to the ground on the downhill side, three-quarter side-on to the stone's left flank, looking up the slope; opens close on the flank, then a slow dolly backwards, staying low, from 6.5 to 10.0 s, ending on a low-angle medium-wide: his braced feet just in the frame at the bottom, the stone towering above his head at the right; still from 10.0 s.
**[BLOCK]** The stone fills the right two-thirds. He stands downhill to the left of it, in the left third, facing right, seen from his right side, never toward the camera; the steep slope and the worn track rise behind and to the right; pale sky above.
**[ACT]** Two weathered, dust-grey hands enter from frame left and settle flat on the stone's left flank, fingers spread (5.0–6.5 s). As the camera pulls back his shoulders lean in, rear left leg straight, front right knee bent; nothing moves; he holds the inhale (6.5–10.0 s). He exhales and pushes again: the stone moves uphill to the right a hand's breadth (10.0–12.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Palms on rough rock; one controlled inhale, held; the exhale; grit under a bare foot; the first grind of stone on rock.
**[STATE OUT]** He leans into the stone at about 45 degrees, palms flat on it, the stone a hand's breadth further uphill; pushing.

### SHOT 3 — THE ASCENT
**[TIME]** 12.0–20.0 s
**[CAM]** Hard cut. Full-body profile, 35 mm, at hip height on the downhill side, exactly side-on; a very slow lateral track to the right at his own pace, so he and the stone hold their place in the frame while a few foreground stones slide past; the slope's diagonal from lower left to upper right.
**[BLOCK]** He is in the lower left of the frame, head to feet, facing right, seen from his right side, the knot on his far hip; the enormous stone above and ahead of him dominates the upper right of the frame, larger than he is; pale sky in the upper left behind him; the ridge at the top right edge.
**[ACT]** 12.0–17.0 s: slow pushes, one on each exhale: rear heel lifts, front foot steps up the track, the stone grinds forward a few centimetres and stops; he resets and pushes again; it gains barely a fraction of its width. 17.0–20.0 s: he pauses without letting go, arms straight, head low, his weight on the rock; only his ribs move.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Exhale on each push, inhale between; low rolling friction under each push; grit; in the pause only breath and wind.
**[STATE OUT]** He leans into the stone, weight on it, still; the stone a little further up, in the upper right.

### SHOT 4 — THE FOOTING
**[TIME]** 20.0–27.0 s
**[CAM]** Hard cut. Ground-level close-up, 85 mm, side-on from the downhill side, restrained handheld: only the faint sway of a held breath, never a shake.
**[BLOCK]** His bare right foot on the left half, toes uphill to the right; the worn groove running up and to the right; the stone's lower edge at the upper right.
**[ACT]** 20.0–21.5 s: the foot searches for purchase; pebbles shift. 21.5–22.5 s: the heel slides back down the slope to the left a hand's breadth; pebbles roll away; the stone's edge stops. 22.5–24.0 s: the heel plants again in a shallow worn hollow. 24.0–27.0 s: the foot trembles, tendons standing, as he forces it forward a short step; the stone creeps on to the right.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Stones crunching; a sharp slip of gravel; the grind stops; a heavy exhale as it resumes.
**[STATE OUT]** The foot dug in a step higher, toes gripping, heel lifted, trembling; the stone creeping uphill.

### SHOT 5 — THE EYE
**[TIME]** 27.0–33.0 s
**[CAM]** Hard cut. Extreme close-up, 100 mm macro, at his eye height on his right side, looking across him toward the stone; a slow, perfectly steady push in toward his right eye from 27.0 to 32.0 s, ending with the eye large on the left third and upper third, iris and pupil sharp, the stone a rust blur at the right edge; locked still from 32.0 to 33.0 s. No sky and no horizon anywhere in the frame.
**[BLOCK]** His face in profile facing right, his forehead and brow pressed against the stone, which fills the right half and moves to the right a few centimetres; his shoulder and straight right arm fill the lower left.
**[ACT]** Sweat crosses his temple (27.5–30.0 s). His jaw tightens; his nostrils flare. His eye stays fixed uphill, up and to the right along the stone's curve, never at the lens, unblinking from 30.0 s. At 32.0 s his breath catches at the top of the inhale and holds; his face locks.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Breath close, in the foreground; the inhale catching at 32.0 s, held in silence; the scrape slowing; faint wind.
**[STATE OUT]** Held still: his right eye large on the left third, upper third, looking right and slightly up, the iris dark brown with a soft high catchlight; the breath held.

### SHOT 6 — THE EYE DRAWN (2D brush ink on white paper)
**[TIME]** 33.0–45.0 s
**[CAM]** Hard match cut to drawing. The drawn eye sits exactly where the live eye was: same size, same place on the page, same lid, same gaze up and to the right. Held 0.5 s; then the drawn layout widens steadily (33.5–37.0 s) from the eye to the whole figure in side view, and from 37.0 s the layout is fixed in profile: the man on the left half, the stone on the right half, the slope stroke rising across the bottom. Flat 2D layout; no camera move through space, no depth of field.
**[BLOCK]** He leans into the stone at about 45 degrees on the left, facing right, palms flat on its ring, head low between straight arms, rear left leg straight, front right knee bent; the stone up the slope to his right; nothing else on the white page.
**[ACT]** The upper lid one heavy curved stroke, the iris and pupil one solid black disc with a small white highlight. As the drawing widens, the long exhale: his back loosens, then gathers. 37.0–38.0 s: hold under the load. 38.0–38.5 s: a burst on ones: his broad back compresses, his elbows lock, the strokes of his shoulders and back thicken where his weight drives in. Hold. 40.0–40.5 s: his front foot digs in again higher. Hold. 40.5–43.0 s: the stone's ring turns slowly uphill. 43.0–45.0 s: the drawing held under the load.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The caught breath completes as a long exhale (33.0–35.5 s); then the working breath; a closed-mouth grunt as the elbows lock; grit; the dry, granular scrape of the stone turning.
**[STATE OUT]** The man pressed into the stone, the strokes of his back and shoulders at their thickest, the front foot newly dug in, the stone turned a little uphill; held.

---

## PERFORMANCE ARC

SISYPHUS: braced → steady labour → the slip held → the effort gathered into the eye, the breath caught → in the drawn world, gathered again and pushing harder: never breaking, never performing.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The object becomes a world; the eye is the door between two ways of seeing, the live and drawn eye in one place, so the medium breaks while the man does not. In the drawing, line weight replaces light.

---

## PHYSICS LOCKS

Live: real weight; the stone moves only uphill, slowly, only when he pushes; skin flattens on stone; sweat follows gravity; pebbles roll downhill to the left; contact shadows under the stone and his feet. Drawn: on model in every drawing; holds of 8 to 16 frames, then short bursts on ones; the ring keeps its silhouette and dent; no motion blur.

---

## AUDIO LOCKS

Breath only from him, no words. No music, no whoosh, no heartbeat, no transformation sound; the wind never stops.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- The opening frame exactly @Image 1. His face, build, wrap and LEFT-hip knot exactly as @Image 2; the boulder exactly as @Image 3; the mountain exactly as @Image 4; the drawing exactly as @Image 5. He pushes left to right, uphill, always from the stone's left (downhill) side, seen from his right side. Overcast light from the upper left; shadows down and to the right.

**[NEGATIVE]**
- No sun, sunset, golden light or lens flare; no teal-and-orange; no look into the lens; no second person; no plants, birds, buildings or ruins; no armour, belt, sandals or jewellery; no change of the stone's size, shape or colour; no grey wash, tone, colour, paper texture or 3D in the drawing; no subtitles, captions, on-screen text, readable words, logos, watermarks or visible camera; no music; no speech.

---

## GENERATION PRIORITY ORDER

1. The opening frame exactly @Image 1; the clay becoming stone in place
2. Character identity and the left-hip knot in every live shot
3. The push left to right, uphill, from the stone's left side
4. Shot 5 ending on the eye, shot 6 opening on the drawn eye in the same place
5. Black ink on white paper only from 33 s, on model as @Image 5
6. Performance truth: weight, the slip, the caught breath
7. Colour and the overcast light
8. Audio: breath, stone, grit, wind

---

## FINAL STATE

The effort has not paused; it has only become visible. The audience feels the weight in the line itself and knows this is the same man, still pushing.

Use hard cuts only between shots, no morphing or dissolves; the only change inside a shot is the clay becoming stone in place in shot 1. Keep the man, the stone and the mountain identical in every live shot. No subtitles, no captions, no on-screen text, no readable words, no logos, no watermarks. No music. No speech.
```

## Take log

- t1:
