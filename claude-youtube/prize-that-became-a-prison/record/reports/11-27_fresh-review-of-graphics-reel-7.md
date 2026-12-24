# Fresh review of graphics reel 7

*Helper report, 2026-11-27 20:30 UTC*

**Verdict: overall 7.7/10. The set fails the 8.5 bar.** The typography is consistent and the YES, seam and document pieces would hold their own in a fern film. The maps and the cut-away would not: they have craft errors his maps never show.

I extracted frames at the landings, rolls, typing, cuts and section starts (about 0.5 s apart in the static stretches), plus 2 fps contact sheets and crops up to 8x. They are in $WORK/review7/. I found no banding: dark frames stretched 8–12x show even, dithered grain. Nothing is clipped at the frame edges. All supers sit clear of YouTube's top and bottom overlays; the lowest, JANUARY 25, 2026, ends at y 935.

**1. Scores**

| # | Piece | Score |
|---|---|---|
| 1 | OVERWEIGHT scale display | 8.0 |
| 2 | 2014 / CHINA | 8.0 |
| 3 | YES twice | 8.5 |
| 4 | Red seam, one second | 8.5 |
| 5 | Sentence card | 7.5 |
| 6 | Flash-forward montage | 8.0 |
| 7 | Film title | 7.5 |
| 8 | Chapter title "01 The winner" | 7.5 |
| 9 | Mail client | 8.0 |
| 10 | Search | 7.5 |
| 11 | Route map Chicago to Hong Kong | 7.5 |
| 12 | Mainland, then line toward Australia | 7.0 |
| 13 | Two dashed lines (Australia, Qingdao) | 6.5 |
| 14 | Red seam in full | 8.5 |
| 15 | Cut-away of the bag wall | 6.5 |
| 16 | Statement, page 1 | 8.0 |
| 17 | Split frame, gift and evidence | 7.0 |
| 18 | Calendar 2014 to 2017 | 7.5 |
| 19 | Card changing to LIFE IN PRISON | 8.0 |
| 20 | Year counter over the cell | 8.0 |
| 21 | Statement, page 2 | 8.5 |
| 22 | JANUARY 25, 2026 over the empty chair | 8.0 |
| 23 | YES changing to WHEN? | 8.5 |

Five pieces pass on their own: 3, 4, 14, 21 and 23.

**2. Faults, most damaging first**

1. **"9 DAYS" may sit on the wrong leg (needs checking against the sources).**
   - Where: 50.7–57.2 s; "9 DAYS" at x 680–905, y 640–690, under HONG KONG.
   - Why: the film's own statement page at 78.2 s reads, in lines 2–3 at the top of the page (soft but readable), "She then flew to Mainland China and traveled around, sightseeing for nine days." `SCRIPT_V2.md` line 214 credits the Hong Kong nine days to "Tim's sworn account", and that may be this same statement.
   - Fix: confirm a separate source says nine days in Hong Kong. If none does, change the Hong Kong label and keep the nine days on the mainland leg.

2. **The cut-away seems to show something inside the wall.**
   - Where: 73.2–78.2 s; frame 1800 (75.0 s), the pale hatched wedge between the leather and the lining at x 538–1445, y 615–665. The same wedge appears in the split's right half from frame 2098.
   - Why: a lighter, hatched fill is the drawing convention for solid material, so it reads as a flat packet in the wall, the one thing the rule forbids. Separately, the 90 × 1240 px brown slab reads as a plank, not leather.
   - Fix: draw the cavity in the background colour (about #0b0f16) with only a 1 px dashed outline. Remove the hatch and the lighter fill. Make the leather thinner (about 40 px) with a bevelled edge, and put stitch holes along the red seam.

3. **The Qingdao line has a right-angle elbow, and its marker reads as a "no" sign.**
   - Where: from 66.0 s (frame 1584). The elbow is at (674, 310), with the arrowhead at (730, 282). The marker is at x 742–770, y 256–284, from frame 1612.
   - Why: a flight path with a 90° corner looks like a drawing error. Inside the marker's hollow ring, the Shandong coastline shows through as a diagonal slash, so it looks like ⊘.
   - Fix: draw one quadratic arc from the origin to the open arrowhead, with the same dash rhythm as the Australia line. Fill the ring's centre with the land colour, or put a 6 px solid dot in it, so the coastline cannot show through.

4. **Map outlines get thicker as the map zooms, and the coast grows spikes.**
   - Where: 58.3–64 s; frame 1440 (60.0 s), the south China coast at x 1100–1500, y 560–860.
   - Why: outlines that are about 1 px at the wide framing become about 4 px at the mainland framing. At that width, sharp corners in the low-resolution coastline stick out as white spikes.
   - Fix: set `lineWidth = 1.25 / zoom` and `lineJoin = 'round'`. Switch to Natural Earth 50m geometry above 2x zoom. Stroke the China border once, not on top of the coastline.

5. **The coastline runs through the AUSTRALIA label.**
   - Where: 63.7–69.7 s; text at x 690–1045, y 880–915. The west coast cuts through the first A and the east coast through the last A.
   - Fix: draw a 6 px stroke in the sea colour under each letter so the outline is masked behind the text, or cut the letter-spacing from about 0.18 em to 0.12 em.

6. **The sentence card's type is too small for a phone.**
   - Where: 17.0–21.5 s and 98.3–104.8 s; block at x 135–770, y 350–520.
   - Sizes at 1080: "2017" is about 22 px tall, "DEATH SENTENCE" about 37 px and "TWO-YEAR REPRIEVE" about 28 px. 22 px is about 1.5 mm on a 6-inch phone.
   - Fix: about 34 / 56 / 40 px, keeping the left edge at x 135.

7. **The two totes in the split don't look like the same bag.**
   - Where: 85.2–87.4 s; right-half tote at x 1120–1775, y 415–910.
   - Why: the right tote is salmon pink and the left one is tan.
   - Fix: grade only the right half: hue about −8°, saturation down about 15%, and match the left tote's mid-tone. While the plate is being replaced, also check the small raised blob at (1440, 490) on the right tote: it could read as a maker's stamp.

8. **The chapter title clips the framed print.**
   - Where: from 33.1 s (frame 794); the bottom of "Th" in "The winner" (x 145–270) reaches y 262, past the print's top edge at y 250.
   - Fix: move the block up 35 px. Also raise "01" from luma 162 to about 200 on the 33 background.

9. **The mainland's line to Australia starts from a ring that acts as a pin.**
   - Where: from 62.5 s; ring at (690, 405), on the Pearl River Delta.
   - Why: it places the departure without naming it, which is close to stating a fact the sources don't put on screen.
   - Fix: remove the ring and start the dash at the edge of the region's glow, nearer the middle of the mainland.

10. **The two marker strokes on page 1 end at different points.**
    - Where: line 1 drawn over frames 1904–1914 (79.3 s); line 2 over frames 1962–1971.
    - Line 1 runs past `"yes".` to x 1435 and touches the "S" of "She" at x 1437. Line 2 stops at x 1065, before the closing quote at x 1067–1090.
    - Fix: end line 1 at x 1425 and line 2 at x 1095.

11. **The year rolls look like a slot machine for three frames.**
    - Where: frames 2222–2225 (92.6 s, x 440–560) and 2623–2626 (109.3 s, x 900–1150).
    - Why: the soft-edged mask shows halves of the old and new digits stacked in the same space.
    - Fix: give the roll a hard mask at the digit's own height, a 12% gap between the old and new digits, and a 1.5 px vertical blur. Or switch to a 4-frame blurred swap of the digit alone.

12. **The film title is a stock fade.**
    - Where: frames 665–672 (27.7–28.0 s): a 6-frame fade, then 4.5 s with no motion.
    - Fix: stagger the two lines over 18 frames, add a 2% tracking settle and a slow 1.5% scale drift, and time the reveal to the spotlight coming up.

13. **The search opens on a second of soft grey.**
    - Where: frames 1085–1107 (45.2–46.1 s), the whole frame.
    - Fix: finish the focus pull by frame 1093.

14. **The tighter YES crowds the suitcase handle.**
    - Where: frame 289 (12.04 s). The bottom of YES is at y 376 and the handle's top at about 386; the gap is 30 px once it settles.
    - Fix: raise the tighter shot's YES by 40 px, or cut its landing overshoot from 1.25x to 1.12x.

15. **The OVERWEIGHT display text is soft.**
    - Where: 4.5 s; text at x 979–1176, y 262–292. The letter edges blur over about 3 px.
    - Fix: render the screen texture at 2x and add a faint backlight bloom.

**3. The three changes that would raise the set most**

1. **One cleanup pass on the maps (pieces 11–13):** constant screen-space strokes with round joins and finer coastlines at zoom, an arc in place of the elbow, a filled Qingdao marker, the halo behind AUSTRALIA, and no origin ring. Settle the "9 DAYS" question in the same pass. These are the most fern-like pieces and currently the most error-prone.
2. **Rebuild the cut-away so it is plainly empty and plainly leather.** It is the film's key explanatory graphic and it also appears in the split. As drawn, it risks breaking the film's own rule.
3. **A phone-legibility and precision pass on the small type and documents:** sentence-card sizes, chapter title placement and contrast, the marker stroke endpoints, and the split-frame grade match. Each fix is small, but together they decide whether the set looks finished.

The memory notes I read (no on-screen labels, match cuts only, check the design before removing something) all agree with your brief. Following the last of them, I asked for the cut-away wedge to be redrawn rather than removed. Nothing new needs saving to memory. I did not edit any project files.
