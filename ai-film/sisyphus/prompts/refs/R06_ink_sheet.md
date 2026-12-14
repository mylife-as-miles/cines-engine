# SISYPHUS · R06 · The ink model sheet: monochrome poses and brush-motion study

This is the bible's "monochrome pose and brush-motion study". It is the drawn world's model sheet:
- the man, the stone and the slope in black brush ink on white paper;
- six drawings that run from detailed brush figure to abstraction, in the order the film goes (06 → 07 → 08).

It is attached to every ink node (V06, V07, V08) and to K06, so the line, the paper and the reduction stay one style.

The bible: "Black ink on white; weighted contours and visible strain" → "White mass, black arc, diagonal and figure. No detail beyond effort." The grammar is studied from Jankovics's *Sisyphus* (1974) and Takahata's *The Tale of the Princess Kaguya*. It is grammar only: none of their drawings is copied, and neither is named in the prompt.

Choices of mine, for the author to overrule:
- **A 3 × 2 grid of six drawings on one white sheet,** no lines between them and no labels.
  - Top row, the brush figure: the hands setting on the stone; the full push with the back compressed; the slip, heel sliding.
  - Bottom row, the reduction: the push as heavy and thin strokes; the stone swollen over a small figure; the abstract arc, line and a few strokes.
- **His drawn head keeps the bible's marks:** the brow as one heavy stroke, the nose as one line, the beard as a solid black shape, and the hip knot as a small black loop.
- **Pure black and white,** no grey wash. A model's grey will be forced out in code later, but it is better not drawn.

## References, in this order (2)

1. R03 — SISYPHUS (character sheet): for his build, face and wrap only, to be drawn in ink
2. R01 — THE BOULDER (prop sheet): for the stone's silhouette only, drawn as a white shape in a black ring

## Settings

- Weave image node: the picker's strongest model at following a drawing style (Nano Banana Pro or GPT Image, whichever Weave offers), with the two references attached.
- 16:9.
- Highest resolution offered.
- One candidate.

## What to look for when it comes back

- **Ink and paper only:** pure black ink on pure white. No grey tones, no paper texture, no colour, no 3D or painted look.
- **Line weight carries the strain:** heavy at the shoulders, the planted foot, and where the stone meets his hands and the slope; thin and broken at the bending knee.
- **The stone:** white inside a closed black ring, keeping R01's silhouette (the dent upper right).
- **The figure:** every drawing pushes **left to right**, the slope rising to the right; the brow, beard and hip knot are recognisable in the top row.
- **The page is clean:** no letters, numbers, signatures, seals, frames or panel lines.

## The prompt

```text
A 2D animator's model sheet drawn in black brush ink on plain white paper, 16:9, six drawings arranged in three columns and two rows on one continuous white page with no lines, boxes or labels between them. Pure black ink and pure white paper only: no grey wash, no tones, no hatching, no colour, no paper texture. Every line is a single confident brush stroke; the stroke is heavy and wide where weight concentrates and thin, broken and trembling where the body gives; dry-brush breaks at the end of fast strokes. Flat 2D drawing, not 3D, not painted, not photographic.

The character is the man in @Image 1, drawn in ink: a lean, strong labourer of about forty, short curly hair drawn as a few black curls, a heavy brow drawn as one thick black stroke, a straight nose as one line, a short beard as a solid black shape under the jaw, a knee-length waist wrap drawn in outline with a small black loop for the knot at his left hip, bare feet. The stone is the boulder in @Image 2, drawn as a white shape inside one closed, weighted black ring, keeping its slightly flattened base and the shallow dent on its upper right; the ring is heaviest where it presses on his hands and on the slope. The slope is one rising brush stroke from lower left to upper right. In every drawing he pushes the stone from the left, uphill to the right.

Top row, left to right: (1) his two hands arriving flat on the stone's left flank, the arms drawn in long lines, the stone large; (2) the full push in side view: body leaning at about 45 degrees, head low between straight arms, back long and compressed under the stone, rear leg straight, front knee bent, the stroke thickest across his shoulders and his planted foot; (3) the slip: his front heel sliding back on the slope line, knee buckling, a burst of short strokes where the foot loses the ground, the arms still on the stone.

Bottom row, left to right: (4) the same push reduced: the face gone, the body only heavy and thin strokes, the hands and the contact point still exact; (5) subjective scale: the white stone swollen to fill most of the drawing, the man small and bent beneath it at its lower left, the slope a single line under both; (6) abstraction: a vast white mass held by one heavy black arc, one rising line for the mountain, the man only three or four expressive strokes at the arc's lower left, still pushing up and to the right.

No text, letters, numbers, signatures, seals, stamps, frames, borders, panel lines, speech bubbles, background scenery, sky, sun, grey tones, colour, shading, 3D rendering, photographic texture.
```

## Take log

- t1 (made by the author in Weave; received 14 Dec, 04:55 UTC; kept at `out/refs/R06_t1.webp`, 2000×1125): six drawings, pure black on white, the stone a flat white shape in one outline with its dent, the slope one stroke, the last drawing reduced to an arc, a line and a few strokes. Flat, not shaded: the 3D look in the media-switch test came from the video model, not from this sheet. A few light muscle and fold lines inside the man in drawings 1–3. Kept.
