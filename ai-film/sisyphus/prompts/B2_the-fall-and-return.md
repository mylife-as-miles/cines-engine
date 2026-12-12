# SISYPHUS · B2 · The fall and the return · beat 2 · shots 07–13 · 0:43–1:28 (45 s on screen, generate 45 s)

This is the second of the film's two HappyWan generations. The author: "We will use HappyWan and 2 beat if 45s each". It picks up from beat 1's last frame, the drawn push, and runs to the cut before the stone moves. All 45 s are used. The 2 s title card after it is made in code (`tools/make_title.py`).

The bible, shot by shot:
> **07 · 2D INK · SUBJECTIVE SCALE.** The slope becomes a single rising brushstroke. The boulder swells relative to the man, its white interior almost filling the frame. His torso contracts, stretches and bends beneath it. Heavy black strokes alternate with thin, trembling contours as he strains, slips, and pushes again. The ridge is still just beyond reach.
>
> **08 · ABSTRACT · REDUCTION TO INK.** Detail disappears. The boulder is a vast white form held by a black arc; the mountain is one rising line. Sisyphus shrinks to a few expressive strokes beneath it. With each effort his silhouette collapses, then reforms. He reaches toward the lip. The boulder hesitates.
>
> **09 · INK → LIVE · THE FALL.** The outlined boulder tips backward. His grip opens. The arc rolls left, downhill. At 00:59, its first hard contact cuts to the real terracotta boulder striking the same slope, moving in the same direction. It rolls out of frame. Dust settles. Sisyphus is left above it.
>
> **10 · LIVE · STILLNESS.** Sisyphus remains bent forward, hands suspended where the stone had been. Slowly they drop. He does not shout or strike the ground. He looks down the worn path. His chest rises, falls, and settles.
>
> **11 · LIVE · THE WALK BACK.** A wide, static frame. Sisyphus walks down the slope, right to left. He is small against the empty mountain. He stops briefly. Looks at his worn palm. Closes his fingers, releases them, and continues. No smile; no visible revelation.
>
> **12 · LIVE · RETURN.** The boulder rests at the same place where the ascent began. Sisyphus approaches without urgency. The worn path leads from it toward the distant ridge. He plants his feet in the familiar grooves.
>
> **13 · LIVE · RETURN TO THE OPENING FRAME.** Return to the opening composition: the round reddish boulder occupies the same position, now unmistakably real stone. His hands enter in the same placement as before. He takes a breath. Pressure builds against the rock. Cut before we can see if it moves.

T3, the cut back to live action: "Cut on the first ground impact. Match the boulder's screen position, direction and apparent velocity. Let the live-action shot complete the fall downhill. A single impact sound carries the cut; no flash or portal effect."

The author's direction for this half:
- **Lenses and camera:**
  - 09: 35 mm, static.
  - 10: 50 mm, static medium.
  - 11: 24 mm extreme wide, locked; he is under a tenth of the frame's height.
  - 12: 35 mm rear medium-wide.
  - 13: 50 mm, the opening framing.
  - "The camera should never feel unnecessarily energetic."
- **Composition D for 08:** "The boulder becomes an enormous white shape surrounded by black ink. Sisyphus becomes increasingly distorted."
- **The look:**
  - an ARRI Alexa 35 look with spherical primes, a 180° shutter and subtle organic grain;
  - overcast from the upper left, no golden hour;
  - Obsidian, Slate, Ash, Rust, Clay and Dust.

Choices of mine, for the author to overrule:
- **The cut to live action is at 0:57 (14.0 s in the beat), not 0:59.**
  - The drawn tip and roll now close 08, so each shot is in one medium and the medium changes on a single hard cut.
  - 07 is 7 s, not 8: beat 1 ends at 0:43, so these seven shots fill 45 s exactly.
- **08 does in 7 s what V08 did in 10:**
  - 3 s of reduction, with collapse and reform;
  - 1 s for the reach;
  - 0.6 s for the hesitation;
  - 2.4 s for the tip and the roll to the impact.
- **"An enormous white shape surrounded by black ink"** I read as the bible's ink key: a white mass held by one heavy black ring, with the paper staying white.
  - If you meant the page itself going black around the stone, say so. It changes the ink key for 06–08.
- **09:** the real stone matches the drawing's place and size in the frame, so it is near and large.
  - The man is far up the slope, small, above and to the right. That keeps "Sisyphus is left above it".
  - The camera does not chase the stone.
- **10:** he looks down the path by turning his head and shoulders over his left shoulder, away from the camera. His body stays facing uphill.
- **11:** the palm is his left hand, the near one as he walks left.
- **12, the "rear medium-wide":**
  - The camera is below the stone, looking uphill.
  - He comes in from the right edge, still walking right to left as in 11.
  - He stops at the stone's downhill face and turns his back to us to face it and the slope. So the shot ends on his back, the stone, and the track rising to the ridge.
- **13:**
  - At the clay image's scale a two-metre stone leaves room for the whole man. So he is in view at its left from the first frame of 13, as 12 left him, and his hands come in onto its left flank at shot 02's placement.
  - Hands entering alone from the frame edge would need a closer frame than the clay image's, and that would break the match with the first frame.
- **The prompt names no film.** The influences are described as grammar only, as in every other prompt of this film.
- **Six references**, more than any take on this production has used so far. If the test takes show HappyWan holds fewer, Image 4 (the mountain) is the first to drop: the prompt describes it in full.
- **In the two drawn cuts the tags are the 2D template's ([LAYOUT], [STAGING], [ACTING])**, so no camera words reach the ink.

## References, in this order (6)

1. Beat 1's last frame: the drawn push (exported from B1 as PNG at full size)
2. R03: SISYPHUS (character sheet)
3. R01: THE BOULDER (prop sheet)
4. R05: THE MOUNTAIN (slope master)
5. R06: the ink model sheet
6. The clay image: the film's first frame, for 13's composition only

## Settings

- **Model:** Weave's HappyWan node in reference mode (reference to video).
- **Format:**
  - 45 s, 16:9, 1080p;
  - sound on, as a guide track only (the film's effects are made locally);
  - one candidate.
- **If the node also takes a start frame:** put beat 1's last frame there too, and keep it as Image 1 in the references, so the numbers in the prompt hold.
- **If the node can extend a video,** extending beat 1 is the alternative. What changes:
  - Video 1 (beat 1) takes the place of Image 1.
  - The prompt's "@Image 1" lines become "continues Video 1 from its last frame".
  - On fal's API the extend mode takes only videos as references. If Weave's does the same, Images 2–6 are dropped, and the man's identity then comes from beat 1 itself.
  - The original 45 s is billed as well as the new 45 s (that is fal's rule; check Weave's quote).
  - Tell me, and I rewrite the prompt for it.
- **Prompt length:** 14,766 characters. HappyWan takes up to 25,000. If Weave's node refuses it or cuts it short, tell me its limit.
- **Afterwards, here, at no cost:**
  - intake: a contact sheet and the seven cut points;
  - the ink pass on 0–14 s: pure black and white, holds and bursts;
  - the T3 check: the stone's centre, size and direction either side of 14.0 s;
  - the live grade and grain;
  - the sound, made locally.

## What to look for when it comes back

- **Frame 0** carries on from beat 1's last drawing, with no jump.
- **07–08 stay black ink on white:** no grey wash, no colour, no 3D. The ink pass forces black and white, but it cannot turn a photograph into a drawing.
- **The drawn stone keeps its size** through the fall and rolls left.
- **One hard cut at 14.0 s,** on the impact, into live action. There is no morph, dissolve or flash. The real stone is at the drawn stone's place and size, moving left and down.
- **The man:**
  - The same face, beard and build in 10, 11, 12 and 13.
  - The knot at his left hip: on the far side when he faces right, toward us as he walks left, at the left of his waist from behind.
- **Directions:** the fall and the walk go left; uphill is right.
- **11:** he is under a tenth of the frame's height, and the camera does not move.
- **13:**
  - The stone is where the clay ball is in the first frame, at the same size, and it is real stone.
  - It does not move before the end.
- **Seven shots, hard cuts:**
  - no text, no music, no speech;
  - light from the upper left, no sun.

## Inspiration for this beat (study only, never attached)

The author's leads:
- The Northman, for the live look.
- Sisyphus (Jankovics, 1974), for the ink. It is study only: grammar, never its drawings.
- The Turin Horse, for the pacing and the descent.
- The Revenant, for the body under strain.
- The Green Knight, for composition.
- The Red Turtle, for silent storytelling.

The Turin Horse is on neither StillsLab nor FrameThrower. Jankovics's film is not in FrameThrower's animation library.

Northman and Green Knight frames: `design/REFERENCES_DIRECTION.md`.

| Shot | The author's lead | StillsLab | FrameThrower |
| --- | --- | --- | --- |
| 07 subjective scale | Sisyphus (1974): the stone grows as the man shrinks | none (no 2D ink there) | Kaguya 0593, the tiny figure drawn calm between bursts ([view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0593)); Feeling from Mountain and Water 0091, a man as one mark on a brush ridge ([view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0091)) |
| 08 reduction and fall | Sisyphus (1974): the loss of form; composition D | none | Feeling from Mountain and Water 0100, a white mass held inside black strokes ([view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0100)); Kaguya 0591, the line fully broken ([view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0591)) |
| 09 the fall, real | The Northman: the weight and grey of an ancient world | none (no falling stone in the galleries) | Genius Party Beyond 0091, a huge sphere rolling down a slope ([view](https://framethrower.ai/animation/genius-party-beyond-2008?clip=0091)); Il Bidone, dust thrown up on a gravel slope ([view](https://framethrower.ai/#frame/9eb00a94-b1e9-301e-c541-2d5c7086db2b)) |
| 10 stillness | The Turin Horse: stillness, an indifferent world | Valhalla Rising 92 and 20 ([gallery](https://stillslab.com/gallery/valhalla-rising)) | Gerry, a man standing still after effort under low cloud ([view](https://framethrower.ai/#frame/127b177b-89f0-8009-fa30-153fac892b53)) |
| 11 the walk back | The Turin Horse, the descent; The Red Turtle, the gesture | Dune: Part Two 95, Dune: Part One 167, Valhalla Rising 88 | The Red Turtle, a tiny figure on a huge grey hill ([view](https://framethrower.ai/#frame/fe4167b2-13f8-ca7d-0797-42aac71d4814)); Passengers, the look into the palm, gesture only ([view](https://framethrower.ai/#frame/2f8f9759-7b1c-b438-412c-16aa6299f01e)) |
| 12 the return | The Green Knight: painterly, mythic framing | Dune: Part One 19, footprints climbing a slope (Leading Lines); Society of the Snow 55 | Duck, You Sucker, bare feet among footprints ([view](https://framethrower.ai/#frame/5af50364-8d56-bc2d-7a16-8b1ed5ef918b)) |
| 13 again | Our own first frame (Parallels) | n/a | The Prowler, the man small at the foot of the hill, as in 02 ([view](https://framethrower.ai/#frame/7439e098-ff64-944e-7beb-1f21dd70dece)) |
| all live shots | The Revenant: the body under strain, breath close | The Revenant 97, 169, 79 ([gallery](https://stillslab.com/gallery/the-revenant)) | (StillsLab serves it better) |

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — BEAT 2 · THE FALL AND THE RETURN · SHOTS 07–13

References: @Image 1 — opening drawing: THE DRAWN PUSH (the last frame of beat 1) · @Image 2 — character sheet: SISYPHUS · @Image 3 — prop: THE BOULDER · @Image 4 — environment: THE MOUNTAIN · @Image 5 — model sheet: SISYPHUS, THE STONE AND THE SLOPE IN BRUSH INK · @Image 6 — the film's first frame: THE CLAY BALL (composition only)

Reference-to-video · 45 s · 7 shots (2 drawn in black brush ink, then 5 live action) · 16:9

---

## SCENE INTENT

A 45-second sequence from a silent art film: a man pushing a huge stone up a barren mountain, already drawn in black brush ink, is crushed by its weight until the drawing breaks down to a few strokes; the stone falls back, and on its impact the film cuts to real live action. The stone rolls away, the man stands with empty hands, walks back down, and sets himself against the stone again where it all began. By the last frame the audience knows he will push again, and that he knows it too.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS exactly as @Image 2: a weathered man of about forty, short tight dark curls damp at the temples, a short dense dark beard with a few grey hairs, deep-set dark brown eyes under a heavy brow with a deep vertical crease, a straight strong nose, sun-darkened olive skin with dust in its creases, a lean ropy labourer's build, calloused palms grey with stone dust, bare feet. In the drawn shots he is the drawn man of @Image 5: the brow one heavy black stroke, the nose one line, the beard a solid black shape, the knot a small black loop at the hip.
**Wardrobe override** — none: only the knee-length rough-woven charcoal-brown wool waist wrap, frayed at the hem, knotted once at his left hip; nothing else on him. Facing right we see his right side and the knot is on the far side; walking left we see his left side and the knot faces the camera; from behind, the knot is at the left of his waist.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 4: one barren ash-grey mountain of broken scree, bedrock slabs and compacted pale dust; one worn track from the foot of the slope up to a narrow ridge; in side views the slope rises at about 25 degrees from lower left to upper right, so uphill is always right and the valley and the way down always left; a faint flat grey range far below in the haze in the widest shot. No plants, ruins, roads, animals or other people. The foot of the slope, where the climb began, is near-level pale dust under pale haze, as empty and pale as @Image 6.

**Props and temporal state** — THE BOULDER exactly as @Image 3: about two metres across, its top a head above him, slightly wider than tall, a soft flat at its base, a shallow dent on its upper right; weathered fine-grained rust-red sandstone, clay red where lit and rust in shade, small pits, hairline cracks, pale dust in its hollows. It is the clay ball of @Image 6 become real stone: never clay, never smooth, never another colour. Drawn, it is the same silhouette as pure white paper held by one closed, heavy black ring. It falls in shots 2–3 and rests again at the foot of the slope in shots 6–7.

**Drawn style (shots 1–2 only)** — black brush ink on pure white paper, as @Image 5 and @Image 1: single confident strokes, heavy where weight concentrates, thin and trembling where the body gives, dry-brush breaks at the end of fast strokes; held drawings under load, then short bursts on ones. No grey, wash, hatching, tone, colour or paper texture; flat 2D drawing, not 3D, not CG, not photoreal.

---

## MOVIE COLOR

Live action: Obsidian (#111211), Slate (#494E4B), Ash (#797B76) and Dust (#B9AA91) for the mountain; the stone's Clay (#B86A51) and Rust (#9C4C39) are the only warm colour. Muted earth tones, moderate-to-high contrast, deep shadows that keep their detail, warm-neutral blacks, a pale grey-white sky. Never golden hour, never teal-and-orange. Drawn shots: black ink and white paper only.

**Influences, each with its purpose** — the ancient-world realism, gloomy natural light, rugged faces and restrained colour of a modern Norse epic; physical suffering felt close, in skin and breath, from a frontier survival film; the patient, repetitive pacing and indifferent world of a slow black-and-white film about daily routine; painterly mythic framing; and, for the drawing, the brush-ink grammar of a hand-drawn animated short about this myth: weighted contours, a drawing that breathes under load, the stone growing as the man shrinks. Influence is grammar, never imitation of shots, characters or frames.

**Camera package** — the look of an ARRI Alexa 35 with spherical cinema primes · 16:9 · 180-degree shutter, natural motion blur · subtle organic grain · every live shot static or locked off: no handheld, no drone, no orbit, no chase. Soft, motivated light: one even overcast sky, brightest at upper left; soft shadows falling down and to the right; dust, a subtle haze and distant fog; real pores, sweat and dust on skin. No sun.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Breath, stone, grit and wind; no music, no speech. Shot 1: faster, irregular breathing, and the stone's low rumble pressing close. Shot 2: stark, close breath and friction with real silence between exertions; a sharp intake as the stone tips; its grinding roll. One heavy stone-on-rock impact carries the cut into live action at 14.0 s; the rumble recedes into the valley and his breathing stops for a beat. Then the last echo fading into wind and one small breath; unhurried bare footsteps and one long exhale; the last two footsteps, the wrap shifting; the long inhale, held. The mountain wind runs continuous under every shot, with no seam at any cut. No whoosh, no transformation sound.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1: the drawn push in black brush ink on white paper. The man in side view facing right at the lower left, leaning into the stone, palms flat on its black ring, head low between straight arms, rear leg straight; the stone's white mass up the slope to his right; the slope one rising stroke from lower left to upper right; the ridge a small break in the line at upper right. The beat carries on from this drawing without a jump.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — SUBJECTIVE SCALE (drawn)
**[TIME]** 0.0–7.0 s
**[LAYOUT]** Held layout on white paper; the slope one rising stroke from the lower left corner to the upper right edge, the ridge a small break in it at the upper right, still beyond reach; the layout never moves.
**[STAGING]** The man in side view facing right, small at the lower left; the stone up the line to his right, swelling until its white fills about two-thirds of the page while he stays small beneath it; nothing else on the page.
**[ACTING]** Continuing @Image 1: under the growing stone his torso contracts, stretches and bends; heavy black strokes alternate with thin, trembling contours. Held drawings of 8 to 16 frames under load, then short bursts on ones: a push (0.0–1.5 s); a hold (1.5–2.5 s); his front foot slips back down the line in a burst of short strokes, the knee buckling (2.5–3.5 s); a hold (3.5–4.3 s); he digs in and pushes again, the stone swelling further (4.3–6.0 s); a hold, the ridge still beyond the stone (6.0–7.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Faster, irregular breathing, a closed-mouth grunt on each push; the stone's low rumble close; the scrape of the slip.
**[STATE OUT]** The white stone filling two-thirds of the page in its black ring; the man small and bent at its lower left, palms on the ring; the one rising line beneath both.

### SHOT 2 — REDUCTION, AND THE FALL (drawn)
**[TIME]** 7.0–14.0 s
**[LAYOUT]** Hard cut to a held side-view layout: the man in profile at the lower left, the stone above him up the line, the line rising to the upper right edge. The layout never moves; only the strokes do.
**[STAGING]** Detail goes in order: his face by 8.5 s, the lines inside his body and the wrap by 9.5 s, every mark of landscape but the one rising line by 10.0 s. What remains: the stone as an enormous white shape held by a heavy black arc; the one rising line; the man as three or four distorted strokes at the arc's lower left (the back, the arms, the straight rear leg, the dug-in foot), his contact point on the arc and his push up and to the right always kept.
**[ACTING]** With each effort his silhouette collapses into scattered strokes, then reforms, fewer each time (7.0–10.0 s). His arm-stroke stretches up the arc toward the lip of the climb (10.0–11.0 s). The stone hesitates: one held drawing (11.0–11.6 s). It tips back toward him; his stroke-hands open and fall from the arc (11.6–12.0 s). The arc rolls left, down the line, on ones, accelerating, at the same size; his strokes stay above and to the right, arms still raised (12.0–13.9 s). On the last drawing the arc's lowest point strikes the line, low and to the left (14.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Close breath and friction with true silence between exertions; silence in the hesitation; a sharp intake as it tips; the grinding roll; the impact begins on the last drawing.
**[STATE OUT]** The white mass in its black arc striking the line low on the left, rolling left; his few strokes above and to the right, arms open, empty.

### SHOT 3 — THE FALL, REAL
**[TIME]** 14.0–20.0 s
**[CAM]** Hard cut on the impact, from drawing to live action. Wide, 35 mm, low on the slope, static; the camera never follows the stone.
**[BLOCK]** The real boulder at exactly the place and size in the frame where the drawn stone struck the line, moving the same way, left and down; the slope rising to the upper right; the man far up the slope above and to the right, small, bent forward, facing right.
**[ACT]** The stone strikes the slope moving left and down at the drawing's speed, bounces once, short and low, rolls on, and leaves the frame at the left edge by 16.5 s. Dust lifts at each contact, drifts down and to the right, and settles. The man does not move: bent forward, hands open in the air.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** One heavy stone-on-rock impact at 14.0 s; a smaller thud at the bounce; the roll grinding away left and receding into the valley; small stones skittering; his breath stopped; the wind.
**[STATE OUT]** The slope empty of the stone, dust settling on the track; the man far above and to the right, bent, hands open.

### SHOT 4 — STILLNESS
**[TIME]** 20.0–26.0 s
**[CAM]** Medium, 50 mm, at waist height from the downhill side, static.
**[BLOCK]** The upper slope: he stands right of centre on the worn track, facing right, seen from his right side, the ridge close behind him at upper right; the empty slope and the track run down to the left across the left half of the frame.
**[ACT]** Still bent forward, hands suspended in the air where the stone had been (20.0–21.5 s). Slowly his hands drop to his sides and his back straightens a little (21.5–23.5 s). He turns his head and shoulders away from the camera, over his left shoulder, and looks back down the worn path to the left (23.5–25.0 s). His chest rises, falls, and settles (25.0–26.0 s). He does not shout, kneel or strike the ground.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The last distant echo fading; the wind; one small breath out; quiet.
**[STATE OUT]** He stands right of centre, arms at his sides, head turned to look down the path to the left; breathing quiet.

### SHOT 5 — THE WALK BACK
**[TIME]** 26.0–34.0 s
**[CAM]** Extreme wide, 24 mm, at eye level from across the slope, locked off; no move.
**[BLOCK]** The whole mountain: the slope crossing the frame, the horizon at about two-thirds of its height, a faint grey range far below in the haze. He is less than a tenth of the frame's height, walking down the track from right to left. Nothing else moves.
**[ACT]** He walks down, unhurried, weight back on his heels, seen from his left side with the knot toward the camera (26.0–29.5 s). In the left third he stops (29.5 s), raises his left hand palm up and looks at it (30.0–31.5 s), closes his fingers, opens them (31.5–32.5 s), lowers the hand and walks on to the left without leaving the frame (32.5–34.0 s). No smile, no look at the sky or the camera.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Distant, unhurried bare footsteps on dust and small stones; the steps stop; one long exhale; the steps resume; long silence in the wind.
**[STATE OUT]** He walks on down the track in the left third, small, seen from his left side; the slope behind him empty.

### SHOT 6 — THE RETURN
**[TIME]** 34.0–40.0 s
**[CAM]** Rear medium-wide, 35 mm, at waist height below the boulder, looking uphill; static.
**[BLOCK]** The boulder rests at the foot of the slope in the centre of the frame; the worn track runs from it up the mountain to the distant ridge at upper right. He comes in from the right edge, between the camera and the stone, and stops at its downhill face.
**[ACT]** He walks in from the right without hurry, seen from his left side, the knot toward the camera (34.0–36.5 s). At the stone he turns his back to the camera to face it and the slope, the knot now at the left of his waist (36.5–37.5 s). He sets his right foot, then his left, into two shallow worn hollows in the dust at the stone's base, settling his weight, arms at his sides (37.5–40.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** His last two bare footsteps, close and distinct as each foot settles; the wrap shifting once; quiet breathing; the wind holding.
**[STATE OUT]** His back to us at the stone's downhill face, feet in the hollows, arms down; the track rising beyond the stone to the ridge.

### SHOT 7 — AGAIN
**[TIME]** 40.0–45.0 s
**[CAM]** Hard cut to the composition of @Image 6: about 50 mm, eye level, locked off; the stone exactly where @Image 6 places the clay ball and at its size, a little below centre, on pale dust under pale haze, the background empty. No move.
**[BLOCK]** The real boulder in the clay ball's place; he stands at its left side as the last shot left him, in full view, facing right, seen from his right side, feet in the hollows, a hand's gap from its flank. Nothing else.
**[ACT]** His hands come in from the left and settle flat on the stone's left flank at chest height, fingers spread (40.0–41.5 s). He leans in, head lowering between his arms, rear leg straightening (41.5–42.5 s). He breathes in through his nose, long, and holds it (42.5–43.8 s). The pressure builds: back, arms and calves tighten, toes digging into the dust (43.8–45.0 s). The stone does not move.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Palms settling on stone; the long inhale, held; skin straining on stone; grit under his toes; the thin wind.
**[STATE OUT]** He leans into the stone, palms flat on its flank, breath held, every muscle tight; the stone unmoved in @Image 6's place.

---

## PERFORMANCE ARC

SISYPHUS: crushed to a few strokes but still pushing → the grip opening as the stone goes → stillness, no outcry → one look down the path → the walk down, one look at his palm → setting his feet at the stone without hurry → the breath drawn in again. No smile, no revelation, no despair played.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The drawing breaks before he does; on the fall the film snaps back to the real world, and the real world is unchanged. The walk back answers the climb: the same mountain, the opposite direction, the man far smaller, the stone gone. The last shot is the first frame again, the clay now real stone and the man at it: the end is the beginning.

---

## PHYSICS LOCKS

A two-metre sandstone boulder is enormously heavy: one short, low bounce, no flying, spinning or breaking; it rolls only left and down, gaining speed; its size never changes. Dust rises at each contact and falls, drifting right with the wind. Bare feet press into dust with weight and grit shifts under them; the wrap swings with each step and hangs still when he stands; contact shadows under the stone and his feet. In the drawn shots the stone keeps its size and silhouette through the fall.

---

## AUDIO LOCKS

No words, no music, no whoosh or transformation sound; breath only from him; silence where written; one impact carries the cut to live action; the wind continuous across every cut.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Opens exactly on @Image 1; shots 1–2 in black ink on white only, as @Image 5; the medium changes once, on the impact at 14.0 s; the same man as @Image 2, the same boulder as @Image 3, the same mountain as @Image 4 in every live shot; uphill always right, the fall and the walk back going left; the knot at his left hip; overcast light brightest at upper left, soft shadows down and to the right; the last shot in @Image 6's composition, in real stone.

**[NEGATIVE]**
- No morphing, dissolves, flashes, glows or portals; no ink lines over live action and no photographic texture in the drawing; no grey wash or colour in the drawn shots; no sun, golden light, lens flare, slow motion or speed lines; no camera chase, handheld, drone or orbit; no second stone, no other people, plants, ruins or animals; he never speaks, shouts, kneels or looks at the camera; no clay look in the last shot; no subtitles, captions, on-screen text, readable words, logos or watermarks; no music.

---

## GENERATION PRIORITY ORDER

1. Seven shots joined by hard cuts; drawing turns to live action only on the impact at 14.0 s
2. The same man, stone and mountain in every live shot; the knot at his left hip; uphill right, the fall and the walk back left
3. The drawn shots in black ink on white only, carrying on from @Image 1, in holds and bursts
4. The fall: the stone tipping back and rolling left at the same size, matched across the cut
5. The last shot in @Image 6's composition, the stone real and unmoved
6. The overcast light and the colour
7. Audio: breath, the impact, wind, footsteps; no music, no speech

---

## FINAL STATE

The whole climb undone, he goes back to the stone without hurry and sets himself against it again: the audience feels the weight of the repetition and the quiet of a man who has taken it on.

Use hard cuts only between shots, no morphing or dissolves. Keep the man, the stone and the mountain identical in every live shot. No subtitles, no captions, no on-screen text, no readable words, no logos, no watermarks. No music, no speech.
```

## Take log

- t1:
