# Fresh read of thumbnail set 3

*Helper report, 2026-11-30 19:25 UTC*

## Thumbnail critique: "The Prize That Became a Prison", set 3

**None of the three is ready to test.** All are below the 42/60 bar. C comes closest, and its first two fixes should get it over.

I looked at the sheet, the three 1280 px files, the 160 px copies at 4x, zoomed crops of every cut-out edge, and the source cut-outs in `out/thumbs/src/` (dawn01/03/04). I also measured the frames.
- **Darkness:** average brightness (0 = black, 255 = white) is A 65, B 110, C 80.
- **Background:** A and C sit on a flat #1E1F23. That is almost the same as YouTube's dark feed (#0F0F0F), so their edges disappear there. On the light feed all three hold.
- **Softness:** the softness in all three faces comes from the original photos. Photo 04's face is shown below its native size in B, and is still soft. So the remedy is to show the faces smaller or as old prints, not to sharpen them.

### Scores (out of 10)

| Criterion | A "LIFE." | B "12 YEARS" | C "YOU WON." |
|---|---|---|---|
| 1. Reads at 160 px | 8 | 7 | 7 |
| 2. Pull / curiosity | 5 | 6 | 7 |
| 3. Story in one glance | 5 | 6 | 6 |
| 4. Contrast, dark and light feed | 4 | 7 | 6 |
| 5. Words | 8 | 6 | 8 |
| 6. Craft | 4 | 5 | 5 |
| **Total (bar 42)** | **34** | **37** | **39** |

### A, "LIFE." (34)
**What works:**
- It is the most legible of the three. The word is about 19 px tall at 160 px.
- It pairs well with its title: the title sets up the free trip, the thumbnail gives the ending.

**What fails:**
- It is the familiar true-crime "face behind bars + one word" layout.
- It gives away the ending and shows nothing of the prize, the trip or the luggage.
- It is the darkest frame and disappears on the dark feed.
- The bars look like plain grey CG tubes, and the top crossbar makes them read as a clip-art cage.
- She sits in the gap between bars rather than behind them.
- The face, enlarged about 1.2x, looks waxy, with a blown forehead.

**Fixes:**
1. **Replace the black void with a lit cell.**
   - Use a cool concrete wall at about #50555E in the middle, falling to #2E3138 at the edges.
   - Add one hard shaft of window light from the upper left across the bars and her near cheek.
   - Aim for average brightness around 95–110, up from 65.
2. **Rebuild the bars.**
   - Use two thick, scuffed, darker steel bars (about 60 px wide) with a cold highlight from above.
   - Run one bar in front of her, softly out of focus, past the left edge of her jaw and shoulder, never over the eyes.
   - Delete the top crossbar, or drop it behind her shoulders at about y=620.
3. **Show the face smaller and grade it.**
   - Show the face at no more than native size, about 290 px wide instead of about 350, and move it 40 px toward the word.
   - Grade the forehead highlight down about 10%.
   - Take about 20% saturation out of the lipstick, so it does not become a second red.
   - Lay 2–3% grain over the whole frame, so the softness reads as an old print rather than a smoothing filter.

### B, "12 YEARS" (37)
**What works:**
- It is the brightest, so it is the strongest on the dark feed.
- The before/after split is understood instantly.
- It is the only one that uses the seam.

**What fails:**
- The right half is mush at 160 px: the bunk is a black slab and the floor streaks are noise.
- The red seam reads as a glowing LED strip or a "cut here" line, not as a luggage lining. It also leans about 1.5°, which looks like a mistake.
- The tight crop hides that she is a flight attendant. The source shows a uniform jacket with gold wings; the crop reads as a school jumper.
- "12 YEARS" is generic, and sits a little oddly against "Life Sentence" in the title.

**Fixes:**
1. **Make the right half say "prison" at 160 px.**
   - Drop the bunk-and-room render.
   - Use a plain concrete wall and floor, with mid-tones lifted from about #1C1D21 to about #3C3F46.
   - Cross the lower half with 5–6 hard shadows of window bars, under the words.
2. **Re-crop photo 04 wider.**
   - Frame from the top of her hair to just below the gold wings pin, so her face is about 45% of the frame height.
   - This states "flight attendant", the story's first fact, and makes the soft scan less visible.
   - First check at 1280 px that the pin carries no readable airline mark. If it does, stop the crop just above the pin and keep the lapel and collar.
3. **Redraw the seam as stitching.**
   - Make it exactly vertical.
   - Remove the neon glow and the dash pattern.
   - Draw a band of dark navy lining fabric, 24–30 px wide, with one red running stitch (10 px stitches, 6 px gaps).
   - Pull the seam slightly open at y≈350–450, with a white sliver showing. That hints "something was sewn in" and keeps red on the seam only.

### C, "YOU WON." (39)
**What works:**
- It has the only real curiosity gap: being told she won, set against a prison.
- It is the only one that brings in the prize.
- The warm face and gold window go together.
- The title adds the airport and the life sentence, so the thumbnail and title together tell the whole story without repeating each other.

**What fails:**
- The window is a 6×2 grid of panes. At 160 px it reads as a house window, not bars, so the irony depends on the title.
- She is a floating head: the source ends at the scarf, and there is a black void to the right of her ear.
- The cut-out is rough on the short hair and the sunglasses. There is a white sky fringe at her left cheek, around x 680–692, y 420–450.
- The window and its light shaft float in a void, and the shaft falls straight down the same wall, which is physically wrong.
- The words are small: about 8.5 px tall at 160 px.

**Fixes:**
1. **Make the window say "prison" and build the room around it.**
   - Use 5 thick vertical bars and no crossbar.
   - Put the window in a warm dark wall: about #3A3029 at the centre, #26211D at the edges.
   - Let its light fall as a slanted band of bar shadows across the wall, her neck and scarf, and her near cheek.
   - Keep the shadows to about 35% density. That is a light-and-shade grade only; her features are untouched.
   - If the author counts shadow on the face as altering it, keep the shadows on the wall and scarf.
2. **Fix the floating head and the cut-out.**
   - Move her about 110 px right and scale her about 10% up, so her right ear and hair run off the right edge and no void is left.
   - On the hair and sunglasses, shrink the cut-out by 2 px and soften its edge by 2 px.
   - Remove the white fringe at the left cheek.
   - Spill a little of the window's gold onto her window-side edge, so she sits in its light.
3. **Enlarge the words.**
   - Set "YOU / WON." on two lines at the top left, about 110–120 px tall (about 14 px at 160 px), with a 48 px margin.
   - Shrink the window about 20%, move it down under the words, and angle its light down and to the right onto her neck.
   - Nothing goes near the bottom-right corner.

### Expected Test & Compare winner: C
- It is the only one that makes the viewer ask a question rather than handing over the ending.
- "YOU WON." over a smiling woman and a cell is the hook; the paired title adds a second hook (the airport answer) and the outcome (life).
- **Likeliest upset: B.** It is clearly the brightest on the dark feed, where most mobile viewers are, and its split is the fastest to understand.
- **A should come last.** It is the most legible, but it is the most familiar layout, it gives away the ending, and it is the darkest frame.

### Notes
- Every fix keeps to the constraints: grading, cropping and cut-out work only on the faces; no brands or logos; red only on the seam; no words in the bottom-right corner. The two borderline points are flagged above: B's wings pin and C's shadows on the face.
- `thumbs/README.md` says the set 3 photos are not to be committed and need the family's OK before publication.
- I did not use any memory notes for this.
- My zoomed crops are in `$WORK/crit/` if you want to see them.
