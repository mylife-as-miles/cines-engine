# Second fresh read of thumbnails

*Helper report, 2026-11-30 17:04 UTC*

## Thumbnail review: Dawn Michelle Hunt documentary

I looked at the three thumbnails at full size, at 160 px and 120 px (also enlarged), in greyscale, in a home-grid feed on #ffffff and on #0f0f0f, and in a 168 px sidebar feed. I edited nothing in the repository.

**The problem all three share:** each frame is about 70% near-black (61–77% of pixels are below luma 40), and the background is #141519. On #0f0f0f the edges of all three tiles disappear, so only the white text and one lit object show. On white they look like three similar dark blocks.

### A: "SHE SAID YES."
**At a glance:** a dim mustard handbag with a red glowing line, and the line looks like a laser cutting across it.
- The red line runs past both ends of the bag, so it reads as a scan beam rather than "something hidden in the lining".
- In greyscale the red line almost disappears.
- The bottom-left of the frame is empty black.
- "SHE SAID YES." first reads as a marriage proposal. The title then corrects that, which is a fair hook.

| Criterion | Score |
|---|---|
| One clear idea | 6 |
| Emotion / intrigue | 7 |
| Text legibility | 9 |
| Contrast | 6 |
| Fit with title | 8 |
| Honesty | 8 |
| **Total** | **44/60, PASS** |

### B: "WHEN?"
**At a glance:** a grey prisoner on a phone behind glass asks "When?", which is human and sad.
- **The figure reads as a man:** cropped hair, square jaw and a T-shirt, while the title says "She". That clash is this thumbnail's main fault.
- There are three heads in frame: the figure, a reflection and a blurred head in the foreground. At 160 px they turn to mush.
- "WHEN?" sits where YouTube's hover icons appear, top right.
- It is the brightest of the three, at mean luma 59, so it holds best on the dark feed.
- The glass-booth visit is staged. If Tim never actually visited her like this, it suggests something that may not have happened.

| Criterion | Score |
|---|---|
| One clear idea | 7 |
| Emotion / intrigue | 7 |
| Text legibility | 8 |
| Contrast | 7 |
| Fit with title | 6 |
| Honesty | 8 |
| **Total** | **43/60, PASS (barely)** |

### C: "YOU WON."
**At a glance:** "YOU WON." over a prison cell with a barred window. The irony lands in half a second, and it is the clearest idea of the three.
- Dawn is tiny and dim, and a towel hangs right on top of her head. At 160 px and 120 px she is a white blob that looks like a hand.
- The title says the same twist again: "free trip" repeats "won", and "life sentence" repeats the cell.

| Criterion | Score |
|---|---|
| One clear idea | 8 |
| Emotion / intrigue | 7 |
| Text legibility | 9 |
| Contrast | 6 |
| Fit with title | 6 |
| Honesty | 9 |
| **Total** | **45/60, PASS** |

### Expected Test & Compare winner
**C.** It has the biggest type and a premise a cold viewer gets at once. A should come second. B's mismatch between "She" and the figure costs it.

### Fixes, most valuable first
1. **C (the likely winner):** put Dawn in the light shaft at about twice the size and take the towel off her head. Lift the darkest tones from #141519 to about #22–#2a so the tile has an edge on the dark feed.
2. **B:** make the figure read clearly as a woman; C's bun would also link the set. Drop either the reflection or the blurred foreground head, and move "WHEN?" out of the top-right hover zone.
3. **A:** keep the red glow inside the bag's seam, as if light leaks out of the lining, instead of a beam that runs past the bag. Give it a near-white core so it survives greyscale, and enlarge the bag into the empty left-bottom area.

An option that is not one of the three fixes: C's image with A's title ("One Answer at the Airport. Now She's Serving Life") would pair better and repeat less than C's current title.

My working files are in $WORK/thumbrev2/. The mock feeds are feed_white.png, feed_dark.png, side_white.png and side_0x0f0f0f.png.

I did not use memory for this review, and found nothing new to save.
