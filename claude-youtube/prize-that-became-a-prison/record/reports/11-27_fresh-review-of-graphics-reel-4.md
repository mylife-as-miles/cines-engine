# Fresh review of graphics reel 4

*Helper report, 2026-11-27 15:08 UTC*

I'm failing the set: overall **7.5 / 10** against the 8.5 bar. Six pieces are already at fern level: the statement page, the mail client, both YES pieces, WHEN?, and the cell count. They are held back by the cut-away, the three maps and the search. One problem is about the facts, not the look: the statement page names the airport (fault 7).

**1. Scores (1–10)**

| # | Piece | Score |
|---|---|---|
| 1 | OVERWEIGHT scale | 8 |
| 2 | 2014 / CHINA | 7.5 |
| 3 | YES twice | 8.5 |
| 4 | One-second seam trace | 7 |
| 5 | Death-sentence card | 8 |
| 6 | Title | 8 |
| 7 | Mail client | 8.5 |
| 8 | Search | 6.5 |
| 9 | Chicago–Hong Kong map | 7 |
| 10 | Mainland China and Australia map | 6 |
| 11 | Two dashed lines | 6.5 |
| 12 | Full seam trace | 8 |
| 13 | Cut-away | 5.5 |
| 14 | Congressional statement | 8.5 |
| 15 | Calendar | 7 |
| 16 | LIFE IN PRISON | 8 |
| 17 | Cell count | 8 |
| 18 | January 25, 2026 | 7.5 |
| 19 | YES to WHEN? | 8.5 |

What works: one consistent serif type system, grain on almost every piece, the out-of-focus mail screen, the marker on the statement, the slowing year count as the cell shrinks into the dark, the hand-off from YES to WHEN?, and the seam trace passing correctly behind the tote's handles.

**2. Faults, most damaging first**

1. **Cut-away (61–66 s).** Five problems, with fixes:
   - **Looks like a slide template.** It reads as flat extruded slabs. Add a leather texture, stitch holes and a slight focus falloff.
   - **Seam drawn wrong on the slanted edge.** Along the receding top edge (x 370–500, y 320–425) the seam is a staircase of flat horizontal ticks. Draw it as one dashed line along the projected edge.
   - **No grain, so the background bands.** Frame-to-frame difference is 0.0 here against about 0.9 in every other piece, and the dark radial background shows rings when brightened. Add the same per-frame grain (σ ≈ 1 luma) and dither the gradient.
   - **It fades up from black.** It rises over f1464–1476. Start fully drawn on frame 1, with its seam at the same height and span as the tote's red seam (y ≈ 380, x 1262–1735), so the cut from the tote is a straight match cut.
   - **The close is a snap.** It opens over 20 frames but shuts in 4 (f1539–1544). Ease the close over 10–12 frames.

2. **Mainland map (45–52.5 s): three problems.**
   - **Label straddles the border.** "MAINLAND CHINA / ABOUT 9 MORE DAYS" (x 358–848, y 275–370) runs across China's border, the Yellow Sea and Korea. Move it to open Pacific east of Japan (about x 1000–1450, y 300–380) with a thin leader line, or keep it inside China at a smaller size over a dark scrim.
   - **Ghost arc.** A faint leftover of the Chicago–Hong Kong arc stays on screen (x 780–900, y 0–330, f1104–1380) and runs through the label. Set its opacity to 0 after f1104.
   - **Arrowhead reads as a city.** The Australia line ends in an arrowhead at an exact inland point (875, 890), which looks like a named destination. Stop the line at the coast and fill Australia the way China is filled.

3. **Two dashed lines (52.5–57.5 s).**
   - The QINGDAO label (x 792–992, y 244–271) lies across Korea and the Sea of Japan coastlines.
   - The Qingdao dashes (x 700–760, y 280–400) run along the coastline and disappear at phone size. Curve the line offshore (control point about 820, 340) with a 2.5 px stroke, and put the label over sea with a leader.
   - The two endings differ (a ring at Qingdao, an arrowhead at Australia). Give both the same end mark, or one route looks settled.

4. **Search (34.5–38.5 s).**
   - All 24 characters are typed in 26 frames (f838–864, about 22 characters a second), far faster than a person types.
   - The one-frame backspaces at f846→847 and f852→853 read as flicker, not as typos.
   - About 75% of the frame is blank screen for 2 s.
   - Fix: type at 8–10 characters a second with 50–140 ms jitter and pauses between words, hold any typo at least 4 frames, and push in about 1.8× on the search bar with the same focus falloff as the mail piece.

5. **Map type and coastline data.** HONG KONG, CHICAGO, AUSTRALIA and MAINLAND CHINA are 19–22 px tall in a thin serif, about 1.4 mm on a 6-inch phone, and the hairlines will break up under YouTube compression. The coastline data is coarse: Japan and Korea look blobby once the map zooms in.
   - Raise labels to at least 28 px cap height at medium weight, with a soft dark halo.
   - Use 10m coastline data for zoomed views, with a 1 px stroke at 60% opacity.

6. **Hong Kong label.** "HONG KONG / 9 DAYS" (x 305–557, y 562–662) sits over the India and Myanmar coastlines, with the "9" on Sri Lanka. Move it over the South China Sea or the Pacific, aligned to the marker.

7. **Statement page names the airport (66–73 s).** "…her trips went to the Baiyun L…" is fully readable at f1584 and partly visible through the rest of the piece (right edge, x 1720–1920, y 340–400). That names the departure airport, which your rules keep unnamed. Reframe so the line is cut before "Baiyun", or put that area out of focus. If you decide this real document is an exception, say so.

8. **One-second seam trace (16–17.5 s).** The line vanishes in one frame at f408, with 12 frames of the shot left, and it starts at f385 with about a third already drawn. Draw it from zero length, and hold it to the cut or fade it over 6 frames.

9. **Calendar (73–80.5 s).**
   - The "2014" ends at x 600, 25 px from the suitcase at x 625 (f1789).
   - Years are italic here and in the cell count but roman in the place super and the sentence card. Pick one style.
   - Shrink the year about 20% and set it at x 110–486, which leaves about 140 px clear of the suitcase.

10. **Date over the chair (101–105 s).** "25," sits on the bright stripes of light from the blinds (x 380–560, y 900–940) and loses contrast. Darken the area behind the date by 25–30% in a radius of about 350 px centred near (370, 918).

11. **Sentence cards crowd the figure.** The text ends at x 835–845, only 35–65 px from the figure (900 at 17.5 s, 880 at 80.5 s). Keep the block at least 120 px left of the figure.

12. **2014 / CHINA (5–9 s).** "2014" sits over a stanchion post and its base (x 250–330, y 790–870). Move the super to the plain floor at lower right (about x 1450, y 860–960), or darken behind it.

13. **Scale display (0–1.3 s).** The unlit "OVERWEIGHT" is faintly readable from frame 0 (x 1040–1240, y 255–290), before the bar passes the limit, which gives away the payoff. Drop it to 4% or less until the bar crosses the tick.

14. **Cell count (87–101 s).** The year stays at y 80–245 while the cell shrinks to y 420–700, leaving a 175 px empty gap by f2400. Over the last 4 s, ease the year down about 120 px.

15. **YES to WHEN? (f2546).** One fully blank frame sits between the erase and the typing. Overlap the two by 2 frames.

**3. The three changes that would raise the set most**

1. **Rebuild the cut-away** (fault 1): start it on the tote's seam as a match cut, give it texture and grain, fix the seam drawing, and ease the close. This takes the weakest piece from 5.5 to about 8.
2. **One pass over all three maps** (faults 2, 3, 5, 6): one label system at 28 px or more, labels over sea with leader lines, no ghost arc, finer coastlines, Australia filled rather than pointed at, and the Qingdao route offshore. That lifts three pieces by about 1.5 points each and removes the arrowhead's false "destination".
3. **A layout and screen pass:** the human typing rhythm and tighter framing on the search, one year style, and at least 120 px between text and subjects (calendar, sentence cards, 2014 / CHINA, the date). Do this, and take the airport name off the statement page.

Frames and crops are in `$WORK/rev4/`, with full frames under `full/f_NNNN.jpg` (frame number + 1). I edited no project files.

From memory, I used the notes on no on-screen labels, straight cuts and checking the design before removing anything, and I asked for no labels. Possibly worth saving: the 2024 statement as composited shows "Baiyun" (seen in this review).
