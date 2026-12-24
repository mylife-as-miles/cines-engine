# Fresh read of three thumbnails

*Helper report, 2026-11-30 16:57 UTC*

## Thumbnail review: Prize That Became a Prison

**Verdict:** B passes. A and C fail. I expect B to win Test & Compare, with A close behind.

I looked at all three at full size, at 160 px and 120 px, at 25% brightness and in greyscale. I also put them in mock YouTube feeds in light mode (#fff) and dark mode (#0f0f0f), and measured brightness. Nothing in the repo was edited.

### A, "SHE SAID YES." (bag) — 41/60, FAIL (just under)
| Clear idea | Emotion | Text | Contrast | Fit | Honesty |
|---|---|---|---|---|---|
| 7 | 6 | 9 | 6 | 6 | 7 |

- **At a glance:** a handbag lit like evidence in the dark, and she agreed to something.
- **The red seam doesn't survive:** it is 4 px tall at 1280, about half a pixel at 160, and gone in greyscale. So "something is hidden in the lining" does not come across before the title.
- **Dark mode:** 80% of the pixels are near black, and the edge is 1.08:1 against the dark feed. The frame vanishes, and only the text and the amber bag float.
- **Fit:** "She said" appears in both the picture and the title, and the title answers the picture's question outright.
- **Honesty:**
  - "It Cost Her 12 Years" is literally true (2014 to 2026), but it reads as a 12-year sentence when she is serving life.
  - "She Said the Bags Were Hers" has to be said in the film, with a source. Otherwise it is an invented admission that frames her as guilty.

### B, "WHEN?" (phone through the visiting glass) — 44/60, PASS
| Clear idea | Emotion | Text | Contrast | Fit | Honesty |
|---|---|---|---|---|---|
| 7 | 7 | 9 | 7 | 7 | 7 |

- **At a glance:** a prisoner on a visiting-room phone with someone on this side, waiting for an answer.
- **Strengths:**
  - It is the only one with a person you can read at 160 and 120 px.
  - It is the brightest of the three (average brightness 51 out of 255, against about 29 for A and C), so it keeps its shape in dark mode.
  - The grey statue figure signals the fern-style genre.
  - Picture and title complete each other without repeating.
- **Weaknesses:**
  - The see-through reflection reads as a second person on a phone at 160.
  - The back of the head in the foreground takes up a third of the frame.
  - The statue face shows no expression.
  - The pair says nothing about China, drugs or the prize. "Keeps asking the same question" could be read as a dementia story.
- **Honesty:** this depends on the film actually showing a visit like this and sourcing the repeated question. Also, this figure has short hair while C's has a bun. If they are both Dawn, check that B matches the film's model.

### C, "YOU WON." (cell) — 39/60, FAIL
| Clear idea | Emotion | Text | Contrast | Fit | Honesty |
|---|---|---|---|---|---|
| 6 | 5 | 9 | 5 | 5 | 9 |

- **At a glance:** "you won" over an empty, dark prison cell.
- **The woman is invisible at 160 and 120 px:**
  - Her body is almost as dark as the wall behind her.
  - Her pale head touches the towel hanging from the top bunk, and the two merge into one hanging shape.
- **Dark mode:** 78% of the pixels are near black and the edge is 1.05:1. At 25% brightness only the text, the window and the bunk outline are left.
- **Fit:** the picture says the title over again (prize becomes prison) and adds nothing.
- **Honesty:** the most honest of the three. "You won" is what she was told.

### Expected winner: B
- It has the only readable human.
- It is the only image that holds up in the dark feed.
- Picture and title leave a real open question.

A's title is the strongest title, and that may keep A close. But A's picture is an object in black, and its title frames her as having confessed. One risk for B: it gives no hint of the subject, so it may draw clicks that don't stay, and watch time is what decides the test. C comes last.

### Fixes, most valuable first
1. **A's title:** change "It Cost Her 12 Years" to "Now She's Serving Life". That fixes the misleading number and raises the stakes. Only keep "She Said the Bags Were Hers" if the film shows her saying it.
2. **B:**
   - Remove the reflection, or halve its opacity (about x 520–760, y 210–520).
   - Push in about 15% on the woman and give her eyes a direction, up toward the glass or the brother.
   - To stop the dementia reading, consider the title "From Prison, She Keeps Asking Her Brother One Question".
3. **C:** reframe on her.
   - Crop to roughly x 560–1280, y 260–665 and scale up, then set "YOU WON." on the left wall.
   - Lower her or move the towel so her head no longer touches it.
   - Let the window's shaft of light fall on her face.
4. **Dark-mode edges on A and C:**
   - A's border is about 4/255 and C's about 8/255, against YouTube dark at 15. Lift the borders to about 20–25.
   - In A, add a faint warm haze in the dead top-right (x 700–1280, y 0–250).
   - In C, lift the left wall (x 0–400).
5. **A's bag:**
   - Make the red seam 10–12 px with a glow, or open the lining slightly to show a pale packet, so "hidden inside" reads at 160 and in greyscale.
   - Clear the purple blob on the left edge (x 0–120) and the dark case with the silver clasp (x 220–560, y 380–620). Both are just smudges at 160.

All my review images are in `$WORK/thumbrev/`; the most useful are `feed_dark_160_x2.png`, `feed_light_160_x2.png`, `stack160_x4.png`, `stack_dim25.png` and `stack_gray.png`. No memory notes were used.
