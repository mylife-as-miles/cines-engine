# SISYPHUS · V08 · Reduction to ink, and the fall · shots 08–09 (ink half) · 0:50–0:59 (9 s on screen, generate 10 s)

Act II's end. Straight on from V07's T2 drawing: the man small under the swollen stone, palms on its ring. This take holds two parts:
- the bible's shot 08, the reduction to abstract ink;
- the ink half of shot 09, the fall.

The cut back to live action comes on its last frame. The bible:
> Detail disappears. The boulder is a vast white form held by a black arc; the mountain is one rising line. Sisyphus shrinks to a few expressive strokes beneath it. With each effort his silhouette collapses, then reforms. He reaches toward the lip. The boulder hesitates.
>
> The outlined boulder tips backward. His grip opens. The arc rolls left, downhill. At 00:59, its first hard contact cuts to the real terracotta boulder striking the same slope, moving in the same direction.

This is the first half of the second match test (T3). Its last frames are measured here to make K09, the real stone at the moment of impact, and V09 opens on that.

Written with the 2D AUTEUR template: no camera, lens or film words.

Choices of mine, for the author to overrule:
- **It opens on V07's last drawing** (the T2 drawing) as the start frame, extracted here and sent back. For the match test before V07 exists, it opens on R06's drawing 5 (subjective scale).
- **Detail goes in the bible's order (T2):**
  1. the face (brow, beard, curls) by 2 s;
  2. the interior anatomy (the lines of the back, the arms, the wrap) by 4 s;
  3. the landscape (the ridge's break and every mark but the one rising line) by 6 s.

  What stays: the white mass, its black arc, the rising line, and the man as three or four strokes. The palms' contact point and the direction of effort (up and to the right) never change.
- **The stone keeps its size through the fall,** about two-thirds of the page, as V07 left it. "Its first hard contact" is the ring's lowest point meeting the rising line, further down the slope to the left, with the figure left above and to the right.
- **The fall is sudden** (the bible: "Let the loss of the boulder be sudden"):
  - The hesitation is held still for 0.75 s.
  - The tip back and the roll left take about 3 s on ones.
  - The last frame is the contact, not after it, so the cut lands on the impact.
- **The hold-and-burst cadence:** collapse and reform in bursts with holds between. The fall is on ones throughout. If the model moves evenly before the fall, the cadence is re-timed here for free.

## References, in this order (2)

1. V07's last drawing (start frame); or R06's drawing 5 for the match test
2. R06 — the ink model sheet

## Settings

- **Model:** Weave video node, the film's model.
- **Format:** 16:9, 10 s (Veo: 8 s, the reduction shortened), highest resolution offered, sound on.
- **Frames:** V07's last drawing as the start frame; R06 as a reference if the node takes a reference with a start frame (if it takes only one, the start frame).
- **After, free:**
  - forced to pure black and white;
  - re-timed to holds and bursts before the fall where it moves evenly;
  - the out point set on the first frame where the ring touches the line.
- **For K09:** the last six frames before that out point are measured here:
  - the stone's centre and diameter in pixels;
  - the angle of the slope line under it;
  - its direction (left and down);
  - its speed in pixels per frame;
  - where the figure's strokes are.

  These go into `prompts/refs/K09_live_impact.md` and V09's prompt.

## What to look for when it comes back

- **The first frame** is the start drawing unchanged.
- **The style:** black ink on white only. No grey, no colour, no 3D, no photographic texture.
- **The order of reduction:** face, then anatomy, then landscape. The palms stay on the ring until the grip opens.
- **The silhouette:** it collapses and reforms at least twice. He reaches toward the lip. The stone hesitates, held still.
- **The fall:** the stone tips **back and rolls left, down the line**, keeping its size and ring. The figure stays above and right. There is no second stone.
- **The last frame:** the ring's lowest point meeting the line. There is no splash of strokes, flash or burst drawn at the contact.
- **No lettering, signature or frame line** appears.

## Inspiration for each cut (study only, never attached)

See `design/REFERENCES_FRAMETHROWER.md` (animation library: the line breaking down into raw strokes; a heavy round form rolling downhill in a few strokes) and `design/REFERENCES_STILLSLAB.md`, shots 08 and 09. The table is filled from those files when the research is in.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — SHOTS 08–09 · REDUCTION TO INK, AND THE FALL · THE SLOPE IN BRUSH INK

References: @Image 1 — opening drawing: THE MAN SMALL UNDER THE SWOLLEN STONE · @Image 2 — model sheet: SISYPHUS, THE STONE AND THE SLOPE IN BRUSH INK

Start-frame-to-video · 10 s · 1 cut (one continuous drawing, no cuts within it) · 16:9 · 2D cel animation in black brush ink

---

## SCENE INTENT

At the very edge of his strength everything but the effort falls away: the face, the body, the mountain, until there is only a white mass, a black arc, one rising line and a man of a few strokes collapsing and reforming beneath it. He reaches for the lip; the stone hesitates; then it tips back, his grip opens, and it rolls away down the line. The audience feels the loss as sudden, total and silent.

---

## GLOBAL LOCKS

**Style** — black brush ink (#111111) on plain white paper (#FFFFFF) only: single confident brush strokes, heavy and wide where weight concentrates, thin and trembling where the body gives, dry-brush breaks at the end of fast strokes; no grey wash, no tones, no hatching, no colour, no paper texture; limited animation with holds under load and short bursts of movement. As the shot goes on the drawing reduces to its fewest strokes, as in @Image 2's drawing 6. 2D cel animation only: not 3D, not CG, not photoreal, not live action.
**Character model** — SISYPHUS on model as @Image 2: at the start as in @Image 1, a lean, strong labourer in side view facing right, small at the lower left, the heavy brow as one thick black stroke, the short beard as a solid black shape, the knot as a small black loop at his left hip, bare feet; then reduced, as in @Image 2's drawing 6, to three or four expressive strokes: a curve for the back, a stroke for the arms reaching up to the stone, a stroke for the straight rear leg, a short stroke for the dug-in foot. His contact point on the stone and his push up and to the right are kept in every drawing until his grip opens.
**Costume override** — none: costume exactly as @Image 2, until it is reduced away with the rest of the detail.

**Background continuity** — THE SLOPE as @Image 2: one single rising brush stroke from the lower left corner to the upper right edge at about 25 degrees; the ridge's small break at the upper right is removed with the landscape; at the end, only the one rising line; the rest of the page is white.

**Props and their state** — THE STONE as @Image 2: a vast white form, filling about two-thirds of the page, held by one heavy black arc (the ring, thick along its lower left where his palms and the slope press, thin or broken at its upper right); it keeps this size throughout, including the fall; it tips back and rolls left down the line, its arc rolling with it.

---

## COLOUR KEY

Two values only: black ink and white paper. The stone is nearly all the page's white, held by its black arc; the man is a few black strokes; the mountain one black line. Weight is shown by line thickness, never by shading; as detail goes, every remaining stroke gets heavier and more deliberate.

**Influences, each with its purpose** — the brush-ink animation of a single man straining under a stone, reduced at the climax to a few gestural marks while the action stays readable; the moment in hand-drawn animation when the drawing itself breaks into raw strokes as emotion peaks. Influence is grammar, never imitation of drawings, characters or frames.

**Layout and timing** — flat 2D layouts on a white page; the one rising line is the only horizon; the layout itself never moves; reduction and collapse in short bursts on ones with held drawings between; the hesitation a held drawing; the fall on ones throughout, accelerating. No camera moves, no depth of field, no lens effects.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

Stark and close. Sparse, dry exertions — a pull of breath, a closed-mouth grunt on each push — with real silence between them; the friction of the stone dry and near, then nothing during the hesitation; as the stone tips back, a sharp intake of breath and a low grinding that turns into the rumble of the stone rolling away; on the last frame the first heavy impact of stone on rock begins (it is carried across the cut into the live shot). The wind far behind, very low. No music, no whoosh, no transformation sound.

---

## OPENING LAYOUT

Exactly @Image 1: the man small in side view facing right at the lower left, leaning at about 45 degrees, both palms flat on the stone's ring at its lower-left quarter, head low between straight arms, rear leg straight, front foot dug in; the stone's white filling about two-thirds of the page, its ring resting on the slope stroke up the slope from him; the slope stroke rising at about 25 degrees from the lower left corner to the upper right edge, with the ridge's small break at the upper right.

---

## CUT-BY-CUT BREAKDOWN

### CUT 1 — REDUCTION TO INK (continuous, no cut)
**[TIME]** 0.0–6.0 s
**[LAYOUT]** Opens on @Image 1, held still for 0.5 s. The layout never moves. Detail disappears in order: the face (brow, beard, curls) is gone by 2.0 s; the lines inside the body (the back's muscles, the arms' contours, the wrap and its knot) by 4.0 s; the ridge's break and every mark of landscape but the one rising line by 6.0 s. What remains: the vast white stone held by its black arc, the one rising line, and the man as three or four strokes at the arc's lower left.
**[STAGING]** The man at the lower left under the stone, his stroke-arms on its arc at the same contact point; the stone up the line to his right; nothing else.
**[ACTING]** With each effort his silhouette collapses, then reforms: a push in a burst on ones, the strokes crushing down and scattering into broken marks (0.5–1.2 s); a hold (1.2–2.0 s); the strokes gathering back into the bent figure, pushing again (2.0–2.8 s); a hold (2.8–3.6 s); a second collapse and reform, the strokes fewer each time (3.6–4.8 s); then his arm-stroke stretches long, reaching up the arc toward its top, toward the lip of the climb (4.8–6.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** A pull of breath and a closed-mouth grunt on each push; silence in each hold; the dry friction of the stone, close.
**[STATE OUT]** The man as a few strokes at the lower left, his arm-stroke reaching high on the stone's arc; the vast white stone held by its arc at the top of the push; the one rising line.

### CUT 1, CONTINUED — THE STONE HESITATES, AND FALLS (the same drawing, no cut)
**[TIME]** 6.0–10.0 s
**[LAYOUT]** Held layout; only the stone and the figure's strokes move.
**[STAGING]** The stone rolls back down the line to the left, keeping its size; the man's strokes stay where they are, above and to the right of where the stone comes to meet the line.
**[ACTING]** The stone hesitates: held completely still at the top of the push, the figure's strokes held under it (6.0–6.75 s). It tips backward toward him and to the left; his stroke-hands open and fall away from the arc (6.75–7.25 s). The arc rolls left, down the line, on ones, accelerating, its heavy part turning with it, the figure left behind above and to the right, his empty stroke-arms still raised (7.25–9.9 s). On the last frame the arc's lowest point makes its first hard contact with the rising line, further down to the left (9.9–10.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Silence during the hesitation; a sharp intake of breath as it tips; the grinding of the stone turning into the rumble of its roll; the first heavy impact begins on the last frame.
**[STATE OUT]** The last frame: the vast white stone in its black arc touching the rising line at the arc's lowest point, rolling left and down; the man's few strokes above and to the right, arms open, nothing in them.

---

## PERFORMANCE ARC

SISYPHUS: crushed to a few strokes but still pushing → collapsing and reforming, again and again → reaching for the top → the grip opening as the stone goes: the effort ends not in a choice but in a loss.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The drawing strips away everything but effort, then loses even what the effort held: the fall is the one movement that is not his.

---

## ANIMATION LOCKS

On model while detail remains, then reduced to a few strokes as @Image 2's drawing 6; the order of reduction is face, then anatomy, then landscape; the contact point on the stone and the push up and to the right are kept until the grip opens; the stone keeps its size and its heavy arc throughout, including the fall; the fall goes left, down the line, never right or up; holds where written, bursts on ones, the fall on ones; he never turns toward the viewer and nothing rotates like a 3D model; no morphing into other shapes; no motion blur, speed lines, lens flare or depth of field.

---

## AUDIO LOCKS

Breath only: no words, no hum, no music; no whoosh or transformation sound; silence where written; the impact begins only on the last frame.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- The first drawing exactly @Image 1; the same man, stone and line as @Image 2; black ink and white paper only; he pushes left to right, uphill; the stone falls back to the left, downhill; the stone the same size from first frame to last; the last frame is the first contact of the arc with the line.

**[NEGATIVE]**
- No grey tones, no colour, no shading, no paper texture, no 3D, CG, photoreal or live-action rendering, no camera moves, no second figure, no second stone, no flash, burst, splash or dust drawn at the contact, no stone falling to the right, no letters, signature, seal, frame or border, no look out at the viewer.

---

## GENERATION PRIORITY ORDER

1. The first drawing kept exactly as @Image 1, and the black-ink-on-white style throughout
2. The fall: the stone tipping back and rolling left down the line at the same size, ending on its first contact with the line
3. Acting and timing: collapse and reform, the reach, the held hesitation
4. The order of reduction: face, anatomy, landscape
5. Colour key: two values only
6. Audio: breath, silence, rumble, the first impact on the last frame

---

## FINAL STATE

Everything he had went into the stone, and the stone is gone. The audience is left with the emptiness of open hands and the first sound of it striking far below.
```

## Take log

- t1:
