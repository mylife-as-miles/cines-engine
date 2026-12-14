# SISYPHUS · C1 · The drawn struggle: colour cel, then ink, then the abstract · 26 s (shots 06–08 and the drawn fall, 0:33–0:59)

The author, 14 December: "where is the cel animation before the hand drawn ink...!?" and, offered the choice, "Colour cel, then ink": live action → 2D colour cel animation → black brush ink → abstract ink → live. Written in the author's 2D AUTEUR template (`.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt-2d.md`): 2D words only, no lens or camera terms.

Choices of mine, for the author to overrule:
- **Three cuts in one generation:** colour cel (9 s), black brush ink (8 s), the abstract and the fall (9 s). The test showed HappyWan cuts cleanly between media inside one generation.
- **The colour drains here, for free:** cut 1 stays in colour to its end; over its last half second I lift the fills to white so only the line is left, then the ink cut follows. A drain asked of the model is untried; done in code it is exact.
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

- Cut 1: clean black line and flat colour, one shadow tone, painted background held; the man on model; he pushes left to right.
- Cut 2: black ink on white only; the stone swelling.
- Cut 3: the man reduced to a few strokes; the stone tips back and falls left; the last drawing is its strike on the line.
- Nothing photographic, 3D or CG anywhere; no text.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## SISYPHUS — C1 · THE DRAWN STRUGGLE: COLOUR CEL, INK, ABSTRACTION

References: @Image 1 — colour cel model sheet: SISYPHUS, THE STONE AND THE SLOPE · @Image 2 — ink model sheet: SISYPHUS, THE STONE AND THE SLOPE IN BLACK BRUSH INK · @Image 3 — character sheet: SISYPHUS · @Image 4 — prop sheet: THE BOULDER

Reference-to-video · 26 s · 3 cuts · 16:9 · 2D cel animation

---

## SCENE INTENT

The middle of a silent art film about Sisyphus, where his effort becomes too great for a real image and the world turns to drawing. First the struggle in clean colour cel animation, then in black brush ink on white paper as the stone swells, then reduced to a white mass, a black arc and a few strokes of a man, until the stone tips back and falls. By the last drawing the audience has felt the weight in the line itself, and the stone is falling.

---

## GLOBAL LOCKS

**Style** — Cut 1: 2D colour cel animation as @Image 1: a clean black outline of even weight, flat colour fills, one cel-shade tone on the side away from the light, a held painted background; limited animation on twos with holds under load and short bursts of movement. Cuts 2 and 3: black brush ink on plain white paper as @Image 2: single strokes, heavy and wide where weight concentrates, thin and trembling where the body gives, dry-brush breaks at the end of fast strokes; no grey, no wash, no fill, no colour, no paper texture; held drawings, then bursts on ones. 2D cel animation only: not 3D, not CG, not photoreal, not live action.
**Character model** — SISYPHUS on model as @Image 1 in colour and @Image 2 in ink, his design from @Image 3: a lean, strong labourer of about forty, short tight dark curls, a short dense dark beard, a heavy brow with a crease, deep-set dark eyes, a straight nose, lean ropy limbs, bare feet; in ink the brow one heavy stroke, the nose one line, the beard a solid black shape.
**Costume override** — none: a knee-length charcoal-brown waist wrap knotted at his LEFT hip, as @Image 3; he always faces right, so the knot stays on his far side; in ink the wrap in outline with a small black loop for the knot.

**Background continuity** — the mountain: one slope rising from lower left to upper right at about 25 degrees, a narrow ridge at upper right. Cut 1: a held painted background of flat ash-grey rock under a flat low grey sky, the horizon line low on the left and climbing with the slope. Cuts 2 and 3: no background at all; the slope one rising black stroke on white paper.

**Props and their state** — THE BOULDER as @Image 4, about two metres across, a head taller than him, a soft flat at its base and a shallow dent on its upper right; in colour cel a flat clay-red fill with a rust shadow tone and a few drawn pits; in ink a white shape held by one closed, weighted black ring. It moves only uphill to the right until it falls in cut 3; then only left and down.

---

## COLOUR KEY

Cut 1: line black #111111, even weight; fills flat and muted: his skin a dusty olive-tan with one darker shadow tone, the wrap charcoal-brown, the stone Clay #B86A51 with a Rust #9C4C39 shadow tone, the slope Ash #797B76 with a Slate #494E4B shadow tone, the sky a flat pale Dust #B9AA91 grey; the light from the upper left, so every shadow tone sits on the lower right side of a form; no gradients, no glow, no highlights beyond one small tone on the stone's upper left. Cuts 2 and 3: two values only, black ink #111111 and white paper #FFFFFF; weight shown by line thickness, never by tone.

**Influences, each with its purpose** — Marcell Jankovics, *Sisyphus* (1974): the ink cuts, the line that thickens under the load, the body deformed by effort, white negative space; grammar only, never his drawings · Michaël Dudok de Wit, *The Red Turtle*: the colour cel cut, wordless gesture, a clean line and flat, muted colour in a bare place. Influence is grammar, never imitation of drawings, characters or frames.

**Layout and timing** — flat 2D layouts, side view throughout; cut 1's painted background held still; cuts 2 and 3 on bare white paper; animation on twos with holds of 8 to 16 frames under the load and bursts on ones; the layout widens only once, in cut 1, from the eye to the whole figure. No camera moves, no depth of field, no lens effects.

---

## VOICE DNA (immutable)

SISYPHUS (breath only, no words, ever): a man of about forty breathing through the nose under load and out through the mouth on release; low and close, a dry rasp at the top of each inhale; at the hardest push a closed-mouth grunt in the chest, never a shout, a word or a cry; he never speaks, never sighs theatrically, never pants.

---

## AUDIO DESIGN

The caught breath released as a long exhale at the first drawing, then working breath, grunts on the pushes, the stone's dry scrape and low rumble; in the ink, closer and more irregular breath with silences between exertions; a sharp intake as the stone tips; the grinding roll; the strike on the last drawing. Wind under everything. No music, no whoosh, no speech.

---

## OPENING LAYOUT

His right eye in colour cel, large on the left third and upper third of the frame, looking up and to the right: the upper lid one black line, the brow a heavy dark shape with its crease, the iris dark brown with a solid black pupil and one small white highlight, his skin a flat dusty olive with a shadow tone below the brow; the stone's flat clay-red edge filling the right side of the frame. No horizon.

---

## CUT-BY-CUT BREAKDOWN

### CUT 1 — THE PUSH (colour cel)
**[TIME]** 0.0–9.0 s
**[LAYOUT]** Opens on the eye as the opening layout, held 0.5 s; then the layout widens steadily (0.5–4.0 s) from the eye to his whole figure in side view; from 4.0 s held: the man on the left half, the stone on the right half, the slope rising across the bottom from lower left to upper right, the low grey sky above, the horizon line low on the left.
**[STAGING]** He leans into the stone at about 45 degrees on the left, facing right, palms flat on its left flank, head low between straight arms, rear left leg straight, front right knee bent; the stone up the slope to his right; nothing else.
**[ACTING]** 0.5–4.0 s: the long exhale; his back loosens, then gathers. 4.0–5.0 s: hold under the load. 5.0–5.5 s: a burst: his broad back compresses, his elbows lock, his shoulders drive in. Hold. 6.5–7.0 s: his front foot digs in again, higher. Hold. 7.0–8.5 s: the stone turns slowly uphill, its dent rolling forward. 8.5–9.0 s: held under the load.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The long exhale (0.0–2.5 s); working breath; a closed-mouth grunt as the elbows lock; grit; the dry scrape of the stone turning.
**[STATE OUT]** The man pressed into the stone, back compressed, front foot newly dug in, the stone turned a little uphill; held.

### CUT 2 — SUBJECTIVE SCALE (black brush ink)
**[TIME]** 9.0–17.0 s
**[LAYOUT]** Hard cut to black brush ink on white paper. A held layout: the slope one rising stroke from the lower left corner to the upper right edge, the ridge a small break in it, beyond reach; nothing else on the page.
**[STAGING]** The man in side view facing right, small at the lower left; the stone up the line to his right, a white shape in a heavy black ring, swelling until its white fills two-thirds of the page.
**[ACTING]** Under the growing stone his torso contracts, stretches and bends; heavy strokes alternate with thin, trembling contours. A push (9.0–10.5 s); a hold (10.5–11.5 s); his front foot slips back in a burst of short strokes, the knee buckling (11.5–12.5 s); a hold (12.5–13.3 s); he digs in and pushes again, the stone swelling (13.3–15.5 s); a hold (15.5–17.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Faster, irregular breathing, a grunt on each push; the stone's low rumble close; the scrape of the slip.
**[STATE OUT]** The white stone filling two-thirds of the page; the man small and bent at its lower left, palms on its ring; the line beneath both.

### CUT 3 — REDUCTION, AND THE FALL (abstract ink)
**[TIME]** 17.0–26.0 s
**[LAYOUT]** Hard cut to a held side-view layout on white paper: the man at the lower left, the stone above him up the line. Only the strokes move.
**[STAGING]** Detail goes in order: his face by 18.5 s, the lines inside his body by 19.5 s, everything but the rising line by 20.0 s. What remains: the stone as an enormous white shape held by a heavy black arc; the one line; the man as three or four distorted strokes at the arc's lower left, his contact point on the arc and his push up and to the right always kept.
**[ACTING]** With each effort his silhouette collapses into scattered strokes, then reforms, fewer each time (17.0–21.0 s). His arm-stroke stretches up the arc toward the lip (21.0–22.0 s). The stone hesitates: one held drawing (22.0–22.8 s). It tips back; his stroke-hands open and fall away (22.8–23.4 s). The arc rolls left down the line on ones, accelerating, the same size, its ring smearing into dry-brush streaks; his strokes stay above and right, arms raised (23.4–25.9 s). On the last drawing it strikes the line low on the left of centre (26.0 s).
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Close breath and friction, true silence between exertions and in the hesitation; a sharp intake as it tips; the grinding roll; the strike on the last drawing.
**[STATE OUT]** The white mass striking the line left of centre, rolling left; his strokes above and right, arms open, empty.

---

## PERFORMANCE ARC

SISYPHUS: the breath released into the drawing → gathered and pushing harder → crushed small beneath a swelling stone, slipping, digging in again → reduced to a few strokes, still pushing → the grip opening as it falls. Never breaking, never performing.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The medium breaks before he does: colour, then line, then almost nothing. What is kept to the end is the contact point between his hands and the stone and the direction of his push.

---

## ANIMATION LOCKS

On model in every drawing, as @Image 1 in colour and @Image 2 in ink; colour line weight even, ink line weight heavy under load and thin where the body gives; timing on twos with the holds and bursts written; squash and stretch only under the load, as the style allows; the stone keeps its silhouette and dent until it falls; flat drawings never turn like 3D models; no morphing between drawings; no motion blur, lens flare or depth of field.

---

## AUDIO LOCKS

Breath only from him, no words; no music, no whoosh, no transformation sound; silence where written; the wind continuous.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- He pushes left to right, uphill, from the stone's left side, seen from his right side, the knot on his far hip; the stone's silhouette and dent the same in colour and in ink; cut 1 in flat colour cel as @Image 1, cuts 2 and 3 black ink on white as @Image 2; the stone falls only to the left.

**[NEGATIVE]**
- No photographic, live-action, 3D or CG rendering; no gradients, airbrush or painted shading in cut 1; no grey, wash, tone, fill or colour in cuts 2 and 3; no paper texture; no camera moves; no other people; no text, captions, letters, signatures, logos or watermark; no look out at the viewer.

---

## GENERATION PRIORITY ORDER

1. The 2D style: flat colour cel in cut 1, black ink on white in cuts 2 and 3, nothing photographic
2. The man and the stone on model in every drawing
3. Acting and timing: holds under the load, bursts, the slip, the hesitation, the fall
4. Layout and staging: side view, the push up and to the right, the fall to the left
5. Colour key
6. Audio: breath, scrape, the strike

---

## FINAL STATE

The weight has become too much even for a drawing: the audience feels the line give way, and the stone is already falling.
```

## Take log

- t1:
