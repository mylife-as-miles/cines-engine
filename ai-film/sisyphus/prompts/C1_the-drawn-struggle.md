# SISYPHUS · C1 · The drawn struggle: colour cel, then ink, then the abstract · 26 s (shots 06–08 and the drawn fall, 0:33–0:59)

The author, 14 December: "where is the cel animation before the hand drawn ink...!?" and, offered the choice, "Colour cel, then ink": live action → 2D colour cel animation → black brush ink → abstract ink → live. Written in the author's 2D AUTEUR template (`.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt-2d.md`): 2D words only, no lens or camera terms.

Choices of mine, for the author to overrule:
- **One continuous drawing, no cuts** (revised after the author: "the transition of live action to ink was bad... It wasn't fluid... the ink was made like live action looking 3D instead of being drawn"). The colour drains out and the line turns to brush ink inside the drawing; the stone swells; detail falls away; it falls. HappyWan is built for one continuous take. If the drain comes back wrong, the free drain in code is the fallback.
- **Flat, drawn, never rendered:** the test's ink had volume shading on the stone and engraving hatching on the eye, which read as 3D. The style lock now forbids shading, hatching, rendered volume and light on forms, and asks for a hand-drawn line that boils slightly from drawing to drawing.
- **The live-to-drawn change is its own short bridge** (`TB1_the-eye-becomes-a-drawing.md`), made after L1 and C1 from their meeting frames.
- **A colour cel model sheet first (R07):** there is no colour cel reference yet, and a cel look without a model sheet drifts. R07 is an edit of R06 (`prompts/refs/R07_cel_sheet.md`): one still, before C1.
- **The eye's place** is matched to L1's last frame in the edit (scale and position, free), since they are now separate generations.

## References, in this order (4)

1. R07 — SISYPHUS, THE STONE AND THE SLOPE IN COLOUR CEL (colour cel model sheet; made first)
2. R06 — the ink model sheet
3. R03 — SISYPHUS (character sheet)
4. R01 — THE BOULDER (prop sheet)

## Settings

- Weave HappyWan node, reference images as above in this order; no start frame.
- 26 s (or the nearest length above; trimmed here), 16:9, 1080p, sound on (guide only), one candidate.

## What to look for

- One drawing from start to end, no cuts.
- Flat: no shading, hatching or volume anywhere; the stone a flat shape in one outline.
- 0–8 s colour cel; 8–10 s the colour drains and the line turns to brush; then black ink on white only; the man reduced to a few strokes; the stone tips back and falls left; the last drawing is its strike on the line.
- Nothing photographic, 3D or CG anywhere; no text.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — C1 · THE DRAWN STRUGGLE: COLOUR CEL BECOMES INK, INK BECOMES ALMOST NOTHING

References: @Image 1 — colour cel model sheet: SISYPHUS, THE STONE AND THE SLOPE · @Image 2 — ink model sheet: SISYPHUS, THE STONE AND THE SLOPE IN BLACK BRUSH INK · @Image 3 — character sheet: SISYPHUS · @Image 4 — prop sheet: THE BOULDER

Reference-to-video · 26 s · 1 cut (one continuous drawing, no cuts within it) · 16:9 · 2D cel animation

---

## SCENE INTENT

The middle of a silent art film about Sisyphus, where his effort becomes too great for a real image and the world becomes a drawing. One continuous hand-drawn shot: the struggle in flat colour cel animation; the colour drains away and the clean line turns into rough black brush ink as the stone swells over him; the drawing loses everything but a white mass, a black arc and a few strokes of a man; the stone tips back and falls. By the last drawing the audience has felt the weight in the line itself, and the stone is falling.

---

## GLOBAL LOCKS

**Style** — Hand-drawn 2D animation, flat, every frame a drawing on paper. 0–8 s: flat colour cel as @Image 1: a clean black outline, flat colour fills, one hard-edged shadow tone, a flat painted background. From 10 s: black brush ink on plain white paper as @Image 2: single brush strokes, heavy where weight concentrates, thin and trembling where the body gives, dry-brush breaks. Always flat: outlines and flat shapes only; no shading, no hatching, no cross-hatching, no stippling, no rendered volume, no light and shadow modelled on any form, no texture inside shapes, no gradients. The line boils slightly from drawing to drawing, as if each drawing were traced again by hand; animated on twos, with holds under the load and bursts on ones. 2D cel animation only: not 3D, not CG, not photoreal, not live action, not a filter over footage, not a sketch traced over a photograph, not an engraving.
**Character model** — SISYPHUS on model as @Image 1 in colour and @Image 2 in ink, his design from @Image 3: a lean, strong labourer of about forty, short tight dark curls drawn as a solid dark shape, a short dense beard as a solid dark shape, a heavy brow as one thick stroke, a straight nose as one line, lean limbs in simple contour, bare feet; no muscle lines, no anatomy drawn inside the body.
**Costume override** — none: a knee-length charcoal-brown waist wrap knotted at his LEFT hip, as @Image 3; he always faces right, so the knot stays on his far side; in ink the wrap in outline with a small black loop for the knot.

**Background continuity** — the mountain: one slope rising from lower left to upper right at about 25 degrees, a narrow ridge at upper right. 0–8 s: a held flat painted background, flat ash-grey rock under a flat pale grey sky, the horizon line low on the left and climbing with the slope. From 10 s: no background; the slope one rising black brushstroke on white paper.

**Props and their state** — THE BOULDER as @Image 4, a head taller than him, a soft flat at its base and a shallow dent on its upper right: in colour a flat clay-red shape with one flat rust shadow tone on its lower right; in ink a flat white shape held by one closed, weighted black outline, the dent one short stroke, nothing else drawn inside it. It moves only uphill to the right until it falls; then only left and down.

---

## COLOUR KEY

0–8 s: line black #111111; flat fills, muted: his skin dusty olive-tan with one flat darker tone, the wrap charcoal-brown, the stone Clay #B86A51 with a flat Rust #9C4C39 tone, the slope Ash #797B76 with a flat Slate #494E4B tone, the sky flat pale grey; every shadow tone on the lower right side of a form, hard-edged. 8–10 s: the fills drain to white paper. From 10 s: two values only, black ink #111111 and white paper #FFFFFF; weight shown by line thickness, never by tone.

**Influences, each with its purpose** — Marcell Jankovics, *Sisyphus* (1974): the ink, a single line that thickens under the load and deforms with effort, white negative space; grammar only, never his drawings · Michaël Dudok de Wit, *The Red Turtle*: the colour cel, wordless gesture, a clean line and flat muted colour in a bare place. Influence is grammar, never imitation of drawings, characters or frames.

**Layout and timing** — flat 2D layout in side view; the layout widens once at the start, from his eye to his whole figure, then holds; nothing turns in depth; animation on twos with holds of 8 to 16 frames under the load and bursts on ones. No camera moves, no depth of field, no lens effects.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

The caught breath released as a long exhale on the first drawing, then working breath, grunts on the pushes, the stone's dry scrape and low rumble; as the colour drains, the breath closer and more irregular with silences between exertions; a sharp intake as the stone tips; the grinding roll; the strike on the last drawing. Wind under everything. No music, no whoosh, no speech.

---

## OPENING LAYOUT

His right eye in flat colour cel, large on the left third and upper third of the frame, looking up and to the right: the upper lid one black line, the brow one thick dark shape, the iris a flat dark brown disc with a solid black pupil and one small white highlight, the skin around it one flat dusty olive with one flat darker tone under the brow; the stone's flat clay-red edge filling the right side of the frame. No horizon, no hatching, no shading.

---

## CUT-BY-CUT BREAKDOWN

### CUT 1 — ONE CONTINUOUS DRAWING
**[TIME]** 0.0–26.0 s
**[LAYOUT]** 0.0–0.5 s: the eye held as the opening layout. 0.5–4.0 s: the layout widens steadily from the eye to his whole figure in side view, then holds for the rest of the shot: the man at the left, the stone at the right, the slope rising across the bottom from lower left to upper right. Nothing in the layout moves after 4.0 s; only the drawing changes.
**[STAGING]** He leans into the stone at about 45 degrees, facing right, palms flat on its left flank, head low between straight arms, rear left leg straight, front right knee bent; the stone up the slope to his right; nothing else.
**[ACTING]**
- 0.5–4.0 s, colour cel: the long exhale; his back loosens, then gathers.
- 4.0–8.0 s, colour cel: hold under the load; a burst as his back compresses and his elbows lock; hold; his front foot digs in again, higher; the stone turns a little uphill.
- 8.0–10.0 s, the colour drains: every flat fill fades away to white paper, the painted background with it, and the clean even outline breaks and thickens into rough black brushstrokes; the drawing stays exactly in place; he keeps pushing.
- 10.0–17.0 s, black ink: the stone swells until its white fills two-thirds of the page and the man shrinks small and bent at its lower left; his torso contracts, stretches and bends; heavy strokes alternate with thin, trembling contours; his front foot slips back in a burst of short strokes, the knee buckling; a hold; he digs in and pushes again.
- 17.0–21.0 s, the drawing reduces: his face goes, then the lines of his body, then everything but the rising line; what remains is the stone as an enormous white shape held by a heavy black arc and the man as three or four distorted strokes at its lower left, his contact point on the arc and his push up and to the right always kept; with each effort his strokes collapse and reform, fewer each time.
- 21.0–22.0 s: his arm-stroke stretches up the arc toward the lip.
- 22.0–22.8 s: the stone hesitates: one held drawing.
- 22.8–23.4 s: it tips back; his stroke-hands open and fall away.
- 23.4–25.9 s: the arc rolls left down the line on ones, accelerating, the same size, its outline smearing into dry-brush streaks; his strokes stay above and right, arms raised.
- 26.0 s: on the last drawing it strikes the line left of centre.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The long exhale (0.0–2.5 s); working breath; a grunt as the elbows lock; the dry scrape of the stone; faster, irregular breath as the colour drains; a grunt on each push; the scrape of the slip; silence in the hesitation; a sharp intake as it tips; the grinding roll; the strike.
**[STATE OUT]** The white mass striking the line left of centre, rolling left; his strokes above and right, arms open, empty.

---

## PERFORMANCE ARC

SISYPHUS: the breath released into the drawing → gathered and pushing harder → crushed small beneath a swelling stone, slipping, digging in again → reduced to a few strokes, still pushing → the grip opening as it falls. Never breaking, never performing.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The medium breaks before he does: colour, then line, then almost nothing, all in one drawing that never stops. What is kept to the end is the contact point between his hands and the stone and the direction of his push.

---

## ANIMATION LOCKS

One continuous drawing, no cuts; flat 2D in every frame, outlines and flat shapes only; on model as @Image 1 in colour and @Image 2 in ink; the colour line even, the ink line heavy under load and thin where the body gives; the line boils slightly between drawings; timing on twos with the holds and bursts written; squash and stretch only under the load; the stone keeps its silhouette and dent until it falls; flat drawings never turn like 3D models; no motion blur, lens flare or depth of field.

---

## AUDIO LOCKS

Breath only from him, no words; no music, no whoosh, no transformation sound; silence where written; the wind continuous.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- One continuous drawing; he pushes left to right, uphill, from the stone's left side, seen from his right side, the knot on his far hip; the stone's silhouette and dent the same in colour and in ink; 0–8 s flat colour cel as @Image 1, from 10 s black ink on white as @Image 2; the stone falls only to the left.

**[NEGATIVE]**
- No shading, hatching, cross-hatching, stippling, rendered volume or modelled light on any form; no gradients or airbrush; no photographic, live-action, 3D or CG look; no filter over footage, no traced photograph, no engraving; no grey wash or tone in the ink; no paper texture; no cut; no camera moves; no other people; no text, captions, letters, signatures, logos or watermark; no look out at the viewer.

---

## GENERATION PRIORITY ORDER

1. Flat hand-drawn 2D in every frame: outlines and flat shapes, no shading or volume, nothing photographic or 3D
2. One continuous drawing: colour cel, the colour draining, black ink, reduction, the fall
3. The man and the stone on model in every drawing
4. Acting and timing: holds under the load, bursts, the slip, the hesitation, the fall
5. Layout and staging: side view, the push up and to the right, the fall to the left
6. Colour key
7. Audio: breath, scrape, the strike

---

## FINAL STATE

The weight has become too much even for a drawing: the audience feels the line itself give way, and the stone is already falling.
```

## Take log

- t1:

## Take log

- t1 (made by the author in Weave, HappyWan reference-to-video; received 14 Dec, 05:58 UTC; `out/intake/take_0543.mp4`): 1920×1080, 24 fps, 625 frames, 26.04 s, sound on (guide only), no cuts. **Kept.**
  - 0–8 s flat colour cel on model: the eye close-up (the iris opens at 958, 552, 2.8 times the size of L1's last live iris), pulling back to the push up the slope; one flat shadow tone, no hatching. The hand on the stone at 2.4 s is correct.
  - 8–10.4 s the colour drains inside the drawing (paper 163 → 250, colour gone by frame 250); from 10.4 s black brush ink on white only (paper 250, saturation 0.2, almost no grey), so the ink pass is not needed.
  - 17–23 s the reduction: the stone swells to dominate and the man shrinks to a small figure, more drawn than the "three or four strokes" asked, still reading.
  - 23.4–26 s the fall: the stone rolls back down to the left through his figure (the white stone drawn over him, his lines faint inside it), and he is left above and to the right, arms raised, as asked; the last drawing has the stone on the line at the lower left.

### Codex pass · v5

Run `python3 tools/c1_v5.py` from `ai-film/sisyphus/` with NumPy, OpenCV, ffmpeg and ffprobe. The renderer takes `media/cel/C1_2d.mp4` and `media/cut/SISYPHUS_v2.mp4` and writes both movies to `out/v5/`.

- The first 20 frames trace the iris and lids onto the registered live eye. Cel paint spreads out from the pupil on each exposure. The remaining drawings run on twos with short holds under load.
- The climb keeps the take's scale. Flat clay and ochre fills give way to ink. The heavier strokes fall at the contact with the slope. Curved hatching holds steady from frames 406 to 510 and lifts before the roll.
- Two poses lead into the stone crossing in front of the figure. The change of overlap is quick. The underlying hand drawings and anatomy remain largely as delivered.
- The camera follows the rollback. On the last drawing the stone is centred near (939, 436). The first live frame continues left at about (925, 437). The live shots, title and mix use the approved v2 packets.
