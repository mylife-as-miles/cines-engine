# SISYPHUS · V09 · The fall · shot 09 · 0:59–1:03 (4 s on screen, generate 5 s)

Act II ends; reality returns. Straight on from V08: the drawn stone has tipped back, rolled left down the slope line and met the ground on V08's last frame. The bible:
> The outlined boulder tips backward. His grip opens. The arc rolls left, downhill. At 00:59, its first hard contact cuts to the real terracotta boulder striking the same slope, moving in the same direction. It rolls out of frame. Dust settles. Sisyphus is left above it.

T3: "Cut on the first ground impact. Match the boulder's screen position, direction and apparent velocity. Let the live-action shot complete the fall downhill. A single impact sound carries the cut; no flash or portal effect."

This is the second half of the 08→09 match test. It opens on K09, the real stone at the instant of first contact, made from V08's last frame.

**Measures from V08's last frames.** I fill these before this node runs. The prompt's speed line is written from them.

| Measure (from V08's last frames) | Value |
| --- | --- |
| Frame size | (to fill) |
| Stone centre x, y; diameter | (to fill) |
| Slope line angle under the stone | (to fill) |
| Direction | left and down (to confirm) |
| Speed, px per frame over the last 6 frames | (to fill) |
| Where the figure is (strokes), if in frame | (to fill) |

Choices of mine, for the author to overrule:
- **A locked frame, about 35 mm, with no chase.** The stone leaves the frame and the camera stays with the slope and the man (bible: "Stay on Sisyphus rather than following the stone with a spectacular chase shot").
- **One bounce, then a roll out of frame left.** It is heavy, so the bounce is short and low: a stone of this size does not fly. It is out of frame by about 2.5 s. The rest is dust drifting down and to the right with the wind and settling.
- **The man is above and to the right** only if K09 has him (because V08's last drawing had his strokes there). If K09 has no figure, none is added: he is seen again in 10.
- **Generate 5 s:** the film keeps the first 4 s from frame 0, the impact on the cut.

## References, in this order (3)

1. K09 — the stone at the instant of impact (start frame)
2. R01 — THE BOULDER (prop sheet)
3. R05 — THE MOUNTAIN (slope master)

## Settings

- **Model:** Weave video node, the film's model (proposed Kling 3; Veo 3.1 the alternative).
- **Format:** 16:9, 5 s (Veo: 6 s), highest resolution offered, sound on (a guide track).
- **Start frame:** K09. R01 and R05 as references if the node takes references with a start frame; if it takes only one, the start frame.
- **After, free:** the first frames checked against V08's last drawing (position, size, direction, speed in px per frame), the grade, and grain.

## What to look for when it comes back

- **Frame 0** is K09 unchanged. The stone does not jump, shrink or change colour as the take starts.
- **Direction and speed:** the stone moves **left and down** from the first frames, at about the measured speed. It does not start from rest and does not roll right.
- **One stone, R01's,** heavy: a short low bounce, no spin into the air, no break-up.
- **Dust** lifts at the contact and drifts down to the right, then settles. No flash, glow, sparks or slow motion.
- **The man (if in frame):** still, bent, hands open. He does not run after it.

## Inspiration for this shot (study only, never attached)

See `design/REFERENCES_STILLSLAB.md` and `design/REFERENCES_FRAMETHROWER.md`, shot 09. The table is filled from those files when the research is in.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — SHOT 09 · THE FALL · THE SLOPE, THE STONE ROLLS DOWN

References: @Image 1 — first frame: THE STONE AT THE INSTANT OF IMPACT · @Image 2 — prop: THE BOULDER · @Image 3 — environment: THE MOUNTAIN

Start-frame-to-video · 5 s · 1 shot · 16:9

---

## SCENE INTENT

The stone he has been pushing has slipped from his hands and is falling back down the mountain. This shot is its first hard impact on the real slope and its roll out of sight, while the man is left standing above with nothing in his hands. By the last frame the audience feels the sudden emptiness of the slope and the weight of everything that has just been undone.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS (only if present in @Image 1): the man of the film, small in the frame above and to the right of the stone, a weathered man of about forty, short dark curls, short beard, lean build, sun-darkened olive skin.
**Wardrobe override** — none: the knee-length charcoal-brown wool waist wrap knotted at his left hip, bare feet, exactly as the film's character sheet.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 3 and as @Image 1: the barren ash-grey slope of broken scree and dusty bedrock with its single worn track, rising from lower left to upper right at the angle in @Image 1; the valley and the way down to the left; pale even overcast sky above, brighter at upper left. Overcast midday.

**Props and temporal state** — THE BOULDER exactly as @Image 2: about two metres across, weathered fine-grained rust-red sandstone, clay red where lit, darker rust in shade, its shallow dent, small pits, pale dust in the hollows. At frame 0 it is exactly where @Image 1 shows it, at the instant of its first hard contact with the slope, already rolling to the left and down at [SPEED: measured, px per frame, from V08] pixels per frame.

---

## MOVIE COLOR

Muted warm earth against cool stone: the boulder's clay red (#B86A51) and rust (#9C4C39) against the ash (#797B76) and slate (#494E4B) of the mountain; pale grey dust; warm-neutral blacks, soft white-grey sky. Never golden, never teal-and-orange.

**Influences, each with its purpose** — the plain, unspectacular weight of a falling stone in a silent film about labour: the camera does not chase, the slope simply receives it. Influence is grammar, never imitation of shots, characters or frames.

**Camera package** — full-frame digital cinema look · 16:9 · 35 mm · deep focus across the slope · locked off, no move, no shake. Soft, low-contrast, motivated light: the flat overcast sky, brightest at upper left / the soft bounce of the pale dusty slope.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

One heavy stone-on-rock impact at frame 0, deep and dry, carried in from the cut before; then the grinding, bumping roll of the boulder going away down the slope, the second smaller thud of its bounce, and the long rumble of rock receding into the valley below, fading. A fine patter of dust and small stones settling. His breathing stops for a beat after the impact: silence from him. The continuous mountain wind under everything. No music, no whoosh, no slow-motion sound.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1: the real rust boulder at the instant of its first contact with the slope, at that position and size in the frame; the first puff of pale dust lifting from the point of contact; the slope at that angle; the pale overcast sky; the man, if present, small above and to the right, bent forward, hands open.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1
**[TIME]** 0.0–5.0 s
**[CAM]** Wide, 35 mm, locked off exactly as @Image 1; no pan, no tilt, no push, no shake; the camera does not follow the stone.
**[BLOCK]** The boulder at its @Image 1 position on the slope; the valley and the way down to the left; the man, if present, above and to the right on the track, where he was left; nobody else.
**[ACT]** Frame 0: the stone hits the slope moving left and down and keeps that speed. It bounces once, short and low, a hand's height off the ground (0.3–0.8 s), lands, and rolls on to the left and down the slope, heavy, turning over its dent, throwing out a few small stones, and leaves the frame at the left edge by about 2.5 s. Dust lifts from each contact point, drifts down and to the right in the wind, thins, and settles (1.0–5.0 s). The man, if present, does not move: bent forward, hands open where the stone left them.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The heavy impact at 0.0 s; the bounce's smaller thud at about 0.8 s; the roll grinding away to the left and fading into a distant valley rumble; small stones skittering; dust settling; the wind.
**[STATE OUT]** The slope empty of the stone; a thin haze of dust settling along the track; the worn track running down to the left; the man, if present, still above and to the right, bent, hands open; the rumble fading.

---

## PERFORMANCE ARC

SISYPHUS (if present): bent forward at the top of the effort → the stone gone from his hands → stillness; he does not react, run or cry out.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The return to the real world is made by the stone itself: the impact that ends the drawing is the first thing the real image shows, moving the way the drawing moved. The fall is opposite to the ascent, right to left.

---

## PHYSICS LOCKS

A two-metre sandstone boulder has enormous weight: a short, low bounce, no flying, no spinning in the air, no breaking apart; it keeps rolling in one direction, left and down, gaining speed with the slope; dust rises from each contact point and then falls under gravity, drifting slightly right with the wind; kicked stones bounce and stop; contact shadows stay under the stone as it rolls; the stone's size never changes.

---

## AUDIO LOCKS

No words, no music, no added effects without a visible source; one impact at the cut, one bounce, the receding roll; his breath silent for a beat; room acoustics of an open mountainside, the roll echoing faintly into the valley.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Frame 0 exactly @Image 1; the boulder exactly @Image 2; the slope exactly @Image 3 at @Image 1's angle; the stone moving left and down at the measured speed from the first frame; overcast light brighter at upper left, shadows down and to the right; the camera locked.

**[NEGATIVE]**
- No flash, light burst, glow, portal, ink lines, motion trails or slow motion; no camera move or chase; no second stone; the stone never rolls right or uphill; no man added if @Image 1 has none; no one running, shouting or falling; no text, captions, logos or watermarks; no sunlight, sunset or lens flare.

---

## GENERATION PRIORITY ORDER

1. Frame 0 kept exactly as @Image 1 and the stone's direction and speed continued from it
2. The boulder's identity and weight (one short bounce, rolling out left)
3. The locked frame on the slope, no chase
4. Dust behaviour and the man's stillness, if present
5. Colour and the overcast light
6. Audio: one impact, the receding roll, silence from him

---

## FINAL STATE

Sudden loss: the weight is gone and the slope is empty again, and the audience feels the whole climb undone in a few seconds.
```

## Take log

- t1:
