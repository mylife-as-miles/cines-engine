# One More Christmas · C00 · The lineup, to scale

Everyone side by side, to scale: the lead officer, Gingerbread, the child, the father. It is the scale reference for every shot with more than one character, and the place where the bible's scale rule is settled (page 6: "Keep protagonist comparable to the trailer's village inhabitants; design the feast platter as a large serving dish and the chair to fit him"). Made last of the characters, from the three approved sheets; it designs nothing.

**Used in shots:** 02, 07, 08, 09, 10, 13, 14, 15 (every shot with two or more characters), and by `P01`, `P02`, `P03` for object sizes.

## The scale (unit H = Gingerbread, crown to sole)

| Who | Crown | Antler tips | Note |
| --- | --- | --- | --- |
| Gingerbread | 1.00 H | — | the snow-sugar on the crown included |
| Lead officer | 0.75 H (cap crown) | 1.00 H | antler tips level with his crown |
| Father | 0.80 H | 1.10 H | chin about 0.45 H |
| Mother (not in the lineup; `C03`) | 0.75 H | 0.95 H | chin about 0.42 H |
| Child | 0.45 H | 0.48 H (buds) | crown at the parents' chins, between his second and third buttons |

**How it was measured.** The trailer never shows him beside an officer, but its last shot passes both by the same lamp post. At 28.50 s he stands about at the post's depth and is about 175 px tall (frame at half size); at 29.25 s the officers pass the same post, its plinth the same width on screen (about 40–45 px), nearer to the viewer than the post, about 120 px to the cap and 150 px to the antler tips. So an officer is at most about 0.7 H to the cap and 0.85–0.9 H to the antlers; a 3D trailer's scale is loose, and I rounded to 0.75 H and 1.0 H so that his crown and their antler tips share one line, which reads as "comparable". The parents follow the officers' build; the child follows the parents. If the author prefers him smaller (equal to an officer's cap), every other row scales with it.

## References, in this order

1. @Image 1 — `refs/C01_gingerbread_sheet.png` (approved).
2. @Image 2 — `refs/C02_reindeer-officers_sheet.png` (approved).
3. @Image 3 — `refs/C03_reindeer-child_sheet.png` (approved).
4. @Image 4 — trailer 28.50 s: Gingerbread beside the lamp post (the scale yardstick).
5. @Image 5 — trailer 29.25 s: the officers passing the same lamp post.

## Settings and cost

GPT Image 2.6 · 16:9 · high · 2k · one candidate · **2 credits** (quoted 13 December 2026, without references).

## Choices of mine, for the author to overrule

- **Free first.** This sheet designs nothing, so it can be built here for nothing: cut the front (or three-quarter) views out of the approved `C01`–`C03`, scale them to the table and set them on one baseline on the same paper. That is exact to the pixel, which a model is not. The paid prompt below is for when the author wants the lineup's own poses (each turned toward the others), or if the cut-outs look pasted.
- The order, left to right: the lead officer, Gingerbread, the child, the father: duty on one side, the family on the other, Gingerbread between them.
- One parent, the father, because his antlers show the top of the range. The mother's height is fixed in the table and on `C03`.
- Gentle, characterful standing poses as on the D-Word's lineup, not stiff turnaround poses; each faces slightly toward the middle; nobody looks out at the viewer.
- Thin plain level guide lines across the sheet at 1.00 H, 0.75 H and 0.45 H, no numbers. Cleaned off the copy sent to video models (free).

## Traps (what a model will get wrong)

- Everyone drawn the same height (the model's habit on lineups), or Gingerbread shrunk to a cookie on a plate.
- The characters redesigned on the way in: a fourth button, a capless officer, a child in navy.
- The child taken for a fifth officer next to the officer.
- Labels or names under the figures; numbers on the guide lines.
- A ground, a street or snow added.

## The prompt (on `assets/ai-film/character-sheet.md`)

The template's order and section labels, as a lineup of approved characters, in 2D terms.

```text
Create a 2D hand-drawn cel-animation character lineup sheet of four characters standing side by side TO SCALE, based strictly on the attached reference images: the first three are the film's approved 2D model sheets (Gingerbread; the reindeer police officers; the reindeer child and family) and are the single source of truth for every design, colour and proportion; the last two are frames of the 3D trailer that show their relative size. Copy each character exactly from its sheet. Do not redesign or reinterpret anyone.

LAYOUT — Horizontal 16:9 landscape sheet. Four full-body figures standing on one shared level baseline across the middle of the sheet, evenly spaced with generous room between them, read left to right: Panel 1 the lead reindeer police officer; Panel 2 Gingerbread; Panel 3 the reindeer child; Panel 4 the child's father. Three thin plain level guide lines run across the whole sheet behind the figures: one at the top of Gingerbread's head, one at the crown of the officer's cap, one at the crown of the child's head. No numbers on them. One continuous composition on the same plain paper: no divider lines between figures, no boxes, borders or gaps.

PANEL 1 — THE LEAD OFFICER
Exactly as on his model sheet: standing at ease, three-quarter toward screen right (toward the others), arms at his sides, a calm firm face. The crown of his cap at three-quarters of Gingerbread's height; the tips of his antlers level with the top of Gingerbread's head.

PANEL 2 — GINGERBREAD
Exactly as on his model sheet, three buttons, wrist and ankle icing, no fingers or toes: standing, almost frontal, turned a little toward screen right, arms out and slightly down, a quiet neutral face, looking toward the child. He is the tallest figure at the crown: the reference height.

PANEL 3 — THE CHILD
Exactly as on the child's model sheet, the muted green scarf and the antler buds: standing, three-quarter toward screen left, looking up at Gingerbread with a small shy smile. The crown of the child's head (not counting the buds) at a little under half of Gingerbread's height, level with the space between his second and third buttons.

PANEL 4 — THE FATHER
Exactly as on the family's model sheet, the oatmeal scarf, brown knitted waistcoat and four-tined antlers: standing, three-quarter toward screen left, one hoof slightly raised toward the child. The crown of his head at four-fifths of Gingerbread's height, his chin level with the crown of the child's head, his antler tips a little above Gingerbread's crown.

PANELS 1–4 — SCALE-LOCKED
All four drawn at one single scale, as if standing in a row on one floor, seen from one fixed point straight ahead, with no perspective distortion: the sizes above are exact. The baseline is one level line; the contact shadows sit on it.

CONSISTENCY
Every character identical to their approved model sheet in design, colour, line and shading. This is a 2D animation scale reference, a technical sheet for animators, not an illustration or a group portrait.

BACKGROUND
Plain flat warm paper (#DCD4C6) across the entire sheet, one even tone, no texture, no vignette, no ground, no scenery. Only a small flat contact shadow under each figure.

LIGHTING & RENDER
2D cel animation, the same hand as the model sheets: clean dark-brown contour lines (#2B1B17), flat local colour, exactly one cel-shadow shape on each form away from a soft warm light from the upper left, small warm highlights only where motivated. No gradients, no airbrush, no gloss.

NEGATIVE
No text, names, letters, numbers, labels, captions, titles, arrows, rulers with numbers, colour swatches, signatures, logos or watermarks anywhere. No divider lines, borders, boxes or panel gaps. No other characters, no duplicates, no props, no gift, no scenery, no snow. Nobody looking out at the viewer. No redesign: no fourth button, no fingers, no officer without his cap, no child in navy or with branching antlers. No 3D render, CG, plush or photorealism.
```

## Before it goes to a video model

Measure the result against the table above (pixels at the crowns and antler tips) before approval; a sheet more than about 5 % off on any row is redrawn by laying the approved figures out here at the right sizes, free, not by paying for another candidate. The cleaned copy (guide lines off) is what takes attach.

## Take log

Not generated. Awaiting the author's approval (after C01, C02, C03).
