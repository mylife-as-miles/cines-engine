# Confirming read of thumbnail set 2

*Helper report, 2026-11-30 17:36 UTC*

## Thumbnail review: C wins clearly, B scrapes the 42 bar, A fails

**How I looked:** I read all three at full size and read the sheet. Then I made my own 160 px and 120 px versions, greyscale versions, and mock feeds on #ffffff and #0f0f0f. Each feed has two bright, colourful placeholder thumbnails in between, so I could judge them against competition. I also measured how dark the text is against its background (a contrast ratio):
- A: about 8:1
- B: about 14:1
- C: about 17:1

I edited nothing in the repository.

| | One idea at 160 px | Emotion / intrigue | Text legibility | Feed contrast | Fit with title | Honesty | **Total** |
|---|---|---|---|---|---|---|---|
| A "YES." | 6 | 5 | 9 | 5 | 8 | 8 | **41 (fail)** |
| B "WHEN?" | 5 | 6 | 10 | 6 | 6 | 9 | **42 (pass, just)** |
| C "YOU WON." | 8 | 8 | 9 | 7 | 9 | 8 | **49 (pass)** |

**At a glance:**
- **A:** It reads as "she said yes to customs officers about a bag", but it looks like an evenly lit room of grey mannequins.
  - Nothing is the focal point: the woman, the suitcase, the bag and the officers all carry the same weight.
  - Nothing is tense.
  - It is a pale, flat grey tile on the white feed.
  - The officer's palm-out hand reads as "stop", not "is this yours?".
  - The title and thumbnail pair well: the title says "one answer", the thumbnail gives it.
- **B:** "WHEN?" sits over a mostly empty dark stage, so the picture adds almost nothing to the word.
  - At 160 px the woman is a thin sliver.
  - The luggage is cut off at the left edge.
  - The middle third is dead space.
  - The text gives away the title's "one question" straight away. What's left ("when will she be free?") is a question the video cannot answer.
- **C:** "YOU WON." over a woman slumped in a cell puts the whole irony of the story in one frame. It is the only one that tells the premise.
  - It supplies the prize hook the title leaves out, so there is no repetition. "Won what, and how did it end here?" is a question the video answers.
  - Weak points: she is small, mid-grey on a mid-grey bunk, and the light shaft fogs her body until she looks see-through.
  - The space between YOU and WON nearly closes up at 120 px.
  - The bottom-left corner sinks into the dark feed.

**Expected Test & Compare winner:** C, by a clear margin. It has the strongest emotion, the highest contrast, and the only image that tells the story at 160 px. B would come second and A last.

**Fixes, most valuable first (all for C):**
1. **Make her the subject.** Push in or crop so the seated figure is about 40–50% of the frame height. Light her face and shoulders and keep the shaft off her body so she stops looking like a ghost. Put a clean dark area behind her head.
2. **Add one warm accent.** All three thumbnails are almost colourless, and they look drab next to colourful neighbours in both feeds. A gold window light would link to "prize". Also lift the bottom-left corner a little so the frame's edge holds against #0f0f0f.
3. **Put the text in quotes and open the gap: "YOU WON."** The quotes make clear it is what she was told, which is more honest and keeps it from looking like a giveaway video. A wider word gap stops "YOUWON" running together at small sizes.

**Pass or fail against 42/60:**
- A: fail (41)
- B: pass, right on the line (42)
- C: pass (49)

Scratch files are in `$WORK/thumbrev4/`:
- `feed_light_x2.png` and `feed_dark_x2.png` (the mock feeds)
- `strip160_x3.png` and `strip120_x4.png` (the small sizes, enlarged)
- `stripgray160_x3.png` (greyscale)
