# SISYPHUS · K06 · The eye, drawn (T1, 0:33)

This is V05's last frame redrawn as brush ink, with the pupil on the same pixel. It is the **start frame of V06**: the match cut "on the held inhale" from the live eye to the drawn eye.

The bible: "The pupil occupies exactly the same place in the frame. Real skin loses colour and becomes a black brush contour on white." It also says: "Match the pupil position, eyelid contour, gaze, head angle and light direction."

**Made after V05 comes back.** Before this node runs, I measure V05's last frame and write the numbers into the table below:
- the pupil's centre and the iris's radius in pixels;
- the eyelid's curve;
- the gaze;
- the head tilt.

When K06 comes back, I lay it over V05's last frame and check the pupil to within a few pixels.

| Measure (from V05's last frame) | Value |
| --- | --- |
| Frame size | (to fill) |
| Pupil centre x, y | (to fill) |
| Iris radius | (to fill) |
| Upper lid: highest point x, y; the lid's angle | (to fill) |
| Gaze | uphill, frame right (to confirm) |
| Head tilt | (to fill) |

Choices of mine, for the author to overrule:
- **An image edit of the live frame, not a new drawing,** so the eye cannot move. Colour goes completely; skin becomes white paper. The contours of the lid, the brow and the lashes become black brush strokes. The iris and pupil become a solid black disc with one white highlight left where the live catchlight was.
- **The rest of the frame (skin, stone) becomes white with a few strokes,** so V06 can draw back from it. The stone's edge, if it is in frame, is one heavy curved stroke.

## References, in this order (2)

1. V05's last frame, as the image to edit
2. R06 — the ink model sheet, for the line only

## Settings

- Weave image node in edit mode, the same model as R06, with V05's last frame as input and R06 as a style reference if the node takes two images.
- 16:9 at V05's size.
- One candidate.

## What to look for when it comes back

- **The pupil centre** within a few pixels of V05's.
- **The lid's curve** follows the live lid.
- **Black and white only:** no grey skin tone, no colour.
- **Style:** it reads as brush ink, like R06, not as a filtered photograph. No pencil hatching, no halftone.

## The prompt

```text
Redraw this exact image as a 2D drawing in black brush ink on plain white paper. Keep the composition exactly: the eye, its pupil and iris, the eyelids, lashes and brow stay in exactly the same position, size, angle and shape in the frame; do not move, resize, recrop or rotate anything.

Remove all colour and all tone. The skin becomes plain white paper. The upper eyelid's edge becomes one heavy, confident black brush stroke following its exact curve; the lower lid a thinner stroke; the lashes a few short strokes; the brow above one thick black stroke. The iris and pupil become a solid black disc of exactly the same size and position, with one small white highlight left where the light catches the eye. Any wrinkle, sweat line or edge of the boulder in the frame becomes at most one or two thin black strokes; everything else is empty white paper.

Pure black ink and pure white paper only: the style of the brush-ink model sheet in @Image 2. Flat 2D drawing; no grey, no shading, no hatching, no halftone, no paper texture, no colour, no photographic detail, no text.
```

## Take log

- t1:
