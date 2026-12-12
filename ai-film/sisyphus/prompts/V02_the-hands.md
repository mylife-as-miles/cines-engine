# SISYPHUS · V02 · The hands · shot 02 · 0:05–0:12 (7 s on screen, generate 8 s)

Act I, the man arrives. Straight on from 01: the stone, now real, at the foot of the slope. The bible:
> Two weathered hands enter frame and settle against the boulder. A cut reveals its true scale: Sisyphus stands behind it, feet braced on a steep slope. His shoulders lean in. Nothing moves. He exhales and pushes again.

The breath motif is first heard here: one controlled inhale, held, and a slow push out. Shot 13 repeats it exactly.

Choices of mine, for the author to overrule:
- **Two cuts in one generation:**
  - **Cut 1, about 0–3 s:** a close insert, low at the foot of the slope. Two weathered, dust-grey hands enter from frame left and settle flat on the stone's left flank. The stone fills the right two-thirds.
  - **Cut 2, about 3–8 s:** a low angle that reveals the stone's true scale.
- **The screen axis is kept in cut 2.** The bible's "Sisyphus stands behind it" is read as: he is behind it from the stone's point of view, downhill and to the left of it. The camera is low on the downhill side, three-quarter side-on, so we see his right side. The stone is up and to the right of him and fills the right two-thirds, with pale sky above.

  It is never a frontal shot with him behind the stone, facing the camera. That would break the left-to-right ascent before it starts. (Bible §6: "he is a dark shape behind the stone, the stone filling the right two-thirds, pale sky above.")
- **"Nothing moves" is held for about 2 s,** so the stillness reads as weight, not a pause. Then the exhale and the push: the stone moves only a hand's breadth.
- **The breath motif sits on the stillness:**
  - one controlled inhale through the nose, about 1.2 s, under the end of cut 1 and the start of cut 2;
  - held while nothing moves;
  - the slow push out through the mouth as he pushes again.
- **Fallback:** if the model will not cut inside one generation, use two nodes, V02a (4 s, cut 1) and V02b (5 s, cut 2), each with this prompt cut to its own shot.

## References, in this order (3)

1. R03 — SISYPHUS (character sheet)
2. R05 — THE MOUNTAIN (slope master)
3. R01 — THE BOULDER (prop sheet)

## Settings

- **Model:** Weave video node, the film's model (proposed Kling 3, whose multi-shot keeps the cut; Veo 3.1 the alternative, which may need the V02a/V02b fallback).
- **Format:** 16:9, 8 s (Veo: 8 s), highest resolution offered, sound on (a guide track).
- **References:** the three above. There is no start frame.
- **After, free:** the cut point found and trimmed to the plan, the grade, and grain.

## What to look for when it comes back

- **The hands come from frame left** and land on the stone's **left** flank: two hands, five fingers each, dust in the creases, no rings.
- **In cut 2:**
  - he is to the left of and below the stone, which is up and to the right;
  - we see his right side;
  - the knot at his left hip is on the far side.
  
  He must not face the camera.
- **The stone is R01's:** about 2 m across, its top a head above his, rust, dry, with the dent.
- **"Nothing moves"** truly holds for a beat before the push. The push moves the stone only a little.
- **The light:** brighter from upper left, shadows down and to the right. Overcast, no sun.

## Inspiration for each cut (study only, never attached)

See `design/REFERENCES_STILLSLAB.md` and `design/REFERENCES_FRAMETHROWER.md`, shot 02. The table is filled from those files when the research is in.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — SHOT 02 · THE HANDS · THE FOOT OF THE SLOPE, LOW ANGLE

References: @Image 1 — character sheet: SISYPHUS · @Image 2 — environment: THE MOUNTAIN · @Image 3 — prop: THE BOULDER

Reference-to-video · 8 s · 2 shots · 16:9

---

## SCENE INTENT

The stone is no longer alone: two weathered hands arrive and settle on it, and a cut shows the man behind them and the true size of what he means to move. He leans in, and nothing happens. By the last frame he has breathed out and pushed again, and the audience understands that this weight has been pushed before and will be pushed again.

---

## GLOBAL LOCKS

**Character identity** — SISYPHUS exactly as @Image 1: a weathered man of about forty, sun-darkened olive-tan skin, short tight dark curls, a short dense dark beard close to the jaw with a few grey hairs, a heavy distinctive brow ridge with a deep vertical crease between the brows, deep-set dark brown eyes, a straight strong nose, a strong but lean labourer's build with long ropy muscle; large hands, calloused palms grey with stone dust, short broken nails.
**Wardrobe override** — none: wardrobe exactly as @Image 1: one knee-length charcoal-brown rough wool waist wrap, frayed at the hem, knotted once at his left hip (on the far side of his body in this shot, its free end just showing past his left hip); bare chest, bare legs, bare feet; nothing else.

**Location / environment continuity** — THE MOUNTAIN exactly as @Image 2: the foot of the slope, where the single worn track begins on a small level shelf of dusty rock and rises steeply to the right; ash-grey broken scree and bedrock slabs under compacted pale dust; pale, even, white-grey overcast sky above, brightest at upper left; no plants, no buildings, no people. Overcast midday.

**Props and temporal state** — THE BOULDER exactly as @Image 3: about two metres across, its top a head above his; weathered fine-grained rust-red sandstone, clay red where lit, darker rust in shade, small pits, hairline cracks, pale dust in its hollows, a shallow dent on its upper right, a flattened base; resting at the foot of the slope where the track begins, then moved uphill to the right by a hand's breadth at the end.

---

## MOVIE COLOR

Muted warm earth against cool stone: his olive-tan skin, the wrap's charcoal-brown and the boulder's clay red (#B86A51) and rust (#9C4C39) against the ash (#797B76) and slate (#494E4B) of the mountain; warm-neutral blacks, soft white-grey sky. Never golden, never teal-and-orange.

**Influences, each with its purpose** — the restraint of a silent film about labour: hands shown doing work before a face is seen, the size of the task revealed by a plain cut, not by a move. Influence is grammar, never imitation of shots, characters or frames.

**Camera package** — full-frame digital cinema look · 16:9 · shot 1: 85 mm insert, low, locked · shot 2: 28 mm, very low on the downhill side, locked · natural depth of field. Soft, low-contrast, motivated light: the flat overcast sky, brightest at upper left / the soft bounce of the pale dusty slope from below.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Intimate and dry. The mountain wind, already present, continues low under everything. Two palms settle on rough rock: a dry skin-on-grit rasp. Then one controlled inhale through the nose (about 1.2 s), held in silence while nothing moves; then a slow push out through the mouth as he pushes again, and the faint start of stone grinding on rock. Grit crunches under a bare foot as he braces. No music, no whoosh.

---

## FIRST-FRAME ANCHOR

Low at the foot of the slope: the rust boulder fills the right two-thirds of the frame, its left flank lit from the upper left, pale dusty rock beneath it; the left third of the frame is empty dusty ground and pale haze, waiting for the hands.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1
**[TIME]** 0.0–3.0 s
**[CAM]** Close insert, 85 mm, low, at the height of the stone's middle, side-on to its left flank, locked.
**[BLOCK]** The stone fills the right two-thirds of the frame; the hands enter from frame left; nothing else in the frame.
**[ACT]** Two weathered hands, dust-grey, calloused, enter from frame left at chest height (0.5 s) and settle flat against the stone's left flank, fingers spread, one a little above the other (1.0–2.0 s); the fingertips press, the knuckles whiten slightly; they hold.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Palms settling on rough rock, a dry rasp (1.0–2.0 s); the inhale through the nose begins at 2.0 s.
**[STATE OUT]** Both hands flat on the stone's left flank, pressing; still.

### SHOT 2
**[TIME]** 3.0–8.0 s
**[CAM]** Low angle, 28 mm, the camera close to the ground on the downhill side, three-quarter side-on to him, looking up the slope; locked; the horizon low behind him, pale sky above.
**[BLOCK]** He stands downhill and to the left of the stone, in the left third of the frame, seen from his right side, leaning into it with both palms on its left flank; the stone up and to the right of him fills the right two-thirds of the frame, its top above his head; the steep slope and the worn track rise behind and to the right; pale overcast sky above. He faces right, up the slope, never toward the camera.
**[ACT]** His feet braced on the steep slope, rear left leg straight, front right knee bent, toes in the dust; his shoulders lean in and his back lengthens (3.0–4.0 s). Nothing moves: he holds the inhale, every muscle set, the stone does not move (4.0–6.0 s). Then he breathes out slowly and pushes again: his rear heel lifts, his back drives forward, and the stone moves uphill to the right by a hand's breadth (6.0–8.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The inhale held in silence (to about 5.5 s); the slow exhale through the mouth (6.0–7.5 s); grit crunching under his front foot as he drives; the first low grind of stone on rock; wind low behind.
**[STATE OUT]** He leans into the stone at about 45 degrees, palms flat on it, the stone a hand's breadth further up the slope; still pushing.

---

## PERFORMANCE ARC

SISYPHUS: arriving without hurry → the weight taken and held, nothing moving → the breath let go and the push renewed: no surprise and no complaint, only the work.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The hands arriving here are answered by the same hands arriving in the last shot, at the same place on the stone; the breath heard here is the breath the film ends on.

---

## PHYSICS LOCKS

The stone is enormously heavy: it does not move at all until the push, then only a hand's breadth; it never bounces or slides; his weight goes through straight arms into the stone and through his bare feet into the slope; his toes sink a little into the dust; muscles tense along his back and calves; the hands keep real grip and contact, never passing into the stone; shadows soft, falling down and to the right.

---

## AUDIO LOCKS

Breath only, no words, no hum, no music; breath per the Voice DNA; no sound with no visible source except the distant wind.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- His face, build, wrap and bare feet exactly as @Image 1; the knot at his left hip on the far side; the stone exactly as @Image 3; the foot of the slope as @Image 2; he is downhill and left of the stone and faces right; overcast light brightest at upper left, shadows down and to the right.

**[NEGATIVE]**
- No frontal shot with him facing the camera, no look into the lens, no rings, no sandals, no rope, no belt, no jewellery, no scars or tattoos, no second person, no knot at his right hip, no change of the stone's colour or size, no sun, sunset or lens flare, no camera move, no text, captions, logos or watermarks.

---

## GENERATION PRIORITY ORDER

1. Character identity and wardrobe
2. The screen axis: he is downhill and left, the stone up and to the right
3. Performance truth: the stillness, then the push
4. The two shots and their framing
5. Colour and the overcast light
6. Audio: palms, the held breath, the exhale

---

## FINAL STATE

The weight of a task that has been done before: a patient, wordless resolve, and the first sense that nothing will be easy.
```

## Take log

- t1:
