# Fresh review of graphics reel 5

*Helper report, 2026-11-27 15:51 UTC*

**Graphics preview 5 review: overall 7.2, fail against 8.5**

Only the scale display reaches the bar. The type cards and the statement page are close. The three maps and the cut-away hold the set back.

**(1) Scores**

| # | Piece | Score |
|---|---|---|
| 1 | Scale, OVERWEIGHT | 8.5 |
| 2 | 2014 / CHINA | 8 |
| 3 | YES twice | 7.5 |
| 4 | Seam flash | 8 |
| 5 | Sentence card | 8 |
| 6 | Title | 7.5 |
| 7 | Mail client | 8 |
| 8 | Search | 6 |
| 9 | Chicago to Hong Kong map | 6.5 |
| 10 | Mainland and Australia map | 5.5 |
| 11 | Two dashed lines | 5 |
| 12 | Seam trace | 7.5 |
| 13 | Cut-away | 5.5 |
| 14 | Statement | 7.5 (9 with fix 1) |
| 15 | Calendar | 7 |
| 16 | LIFE IN PRISON | 8 |
| 17 | Years over cell | 7.5 |
| 18 | January date | 8 |
| 19 | WHEN? | 8 |

**What works:**
- The scale display: faint unlit letters show behind the text, it blinks three times, and the bar ends just past the limit.
- The statement page with its marker. It is the most fern-like piece.
- The red seam is hidden correctly behind the handles.
- The word-by-word sentence cards.
- The years slow down as they count over the cell.

**(2) Faults, most damaging first.** Frame numbers count from 0 at 24 fps.

1. **The statement crop points to the airport** (65.5–72.5 s, frames 1585–1739, area x1700–1920, y330–420). After the first half-second the push-in moves "Leather Market" off the right edge. For six seconds the screen reads "went to the Baiyun" one line above "called by airport security", which names the departure airport by implication. Fix: shift the page about 250 px left, or end the push earlier, so "Baiyun Leather Market" stays whole with at least 40 px of margin.

2. **The MAINLAND CHINA leader line reads as a trip to Japan** (frames 1110–1247). The line runs from (605,320) to (995,283) straight across Korea and Kyushu. Fix: drop the leader and set both lines inside the lit China shape (about x430–860, y220–330). Or put a dot on the coast and keep the label in open sea without crossing any land.

3. **QINGDAO is labelled over the wrong place** (frames 1300–1367, x865–1115, y240–276). The label sits over the Sea of Japan and its leader crosses South Korea; Qingdao is at about (757,268). Fix: put a solid dot on the point and right-align the label near x≈740 over the China shape or the Yellow Sea.

4. **The dashed lines are close to invisible** (44.5–57 s). The dashes are about 3 px wide at luma about 160, on a background of 14–55. They thread through the coastlines of the Philippines, Borneo and Sulawesi (x690–850, y400–760). At quarter size they vanish, so the "two unresolved routes" beat is lost on a phone. Fix:
   - Match the Chicago arc: 4 px wide, luma about 240, 12/8 dash rhythm.
   - Add a 1.5 px dark under-stroke and an 8 px glow at 30%.
   - Draw the lines on with a moving head.
   - Dim the coastlines to 40% in a 60 px corridor along each path.

5. **The Australia line implies she arrived.** It ends with an arrowhead on the coast near Darwin (850,760). That reads as arrival at a specific place, and she was stopped in China. Fix: end it 70–90 px short, in the sea, with an open chevron.

6. **HONG KONG / 9 DAYS collides with the Philippines** (41–44.5 s, x622–910, y570–680). The label sits on Luzon, coastlines run through the "H" and the "9", and the leader stops 12 px short of the "H". Fix: move the block to open sea (x700–1000, y420–520), or put a feathered plate behind it (60% of the ocean colour, 40 px feather). End the leader on the label.

7. **The year rolls break the digits**, 15 times in all:
   - Calendar: frames 1782–85, 1823–25 and 1864–66.
   - Years over cell: every tick from 2106–08 to 2310–13.

   The incoming digit enters below the baseline; at frame 2106 a grey bar sits at y≈245–255 under the "4". Hard mask edges also slice the glyphs. Fix: clip the roll to a window from 4 px above cap height to 4 px below the baseline, with a 6 px feather, 180° motion blur and a 6–8 frame ease. Alternatively, use a 6-frame cross-fade with a 12 px slide.

8. **The graphics-only pieces are dead stills with no grain.** These are the maps, both seam plates and the cut-away. Outside the moving stroke the picture does not change between frames (all of frames 1369–1451). The maps also freeze completely at frames 1057–67 and 1237–47. The 3D plates carry grain of about 1.0–1.3 per frame. Fix: add matched grain (about 3/255 luma, 1.2 px) and keep a 1–2% per second push running to the last frame.

9. **The cut-away does not show what is hidden** (60.5–65.5 s):
   - The pale flat wedge (frame 1515, x510–1450, y525–560) could be the gap, the lining or a packet.
   - The slab fills y300–570 and leaves the lower half of the frame empty.
   - 1 px outlines on a slanted box look like a stock diagram.

   Fix:
   - Centre the slab vertically.
   - Open it about 60 px and put a distinct packet between the layers, such as a white crinkled pouch with a bright edge.
   - Hold it open for 1.5 s.
   - Shade the top lighter and the sides darker, and add a contact shadow.

   Keep its line-up with the tote seam; the match cut works.

10. **The search screen is mostly empty and never finishes** (34–38 s). About 85% of the frame is blank white, and the query stops mid-word at "prize contest organiz|" (frame 911). Fix: finish the word by about 3.0 s and hold with the caret blinking. Frame 1.6× tighter on the field with a shallow focus, or add blurred, unbranded suggestion rows below.

11. **The small type is too thin for a phone, and the map labels are inconsistent.** Cap heights:
    - WITH A TWO-YEAR REPRIEVE: 22 px
    - CHICAGO and HONG KONG: 23 px
    - MAINLAND CHINA: 25 px
    - CHINA: 27 px

    This hairline serif breaks up under YouTube compression at about 1.4 mm on a 6-inch phone. Map labels range from 23 to 33 px with no system. Fix: one secondary size of at least 30 px cap height, in a semibold cut, used everywhere.

12. **The YES landings look like a stock "slam"** (frames 216–218 and 288–289). The word scales from about 160% anchored on its baseline, so the letter tops are cut by the frame edge. The second YES is identical in size and place although the frame got tighter. Fix: scale from the centre, starting at about 115%, with 2 frames of blur. Make the second YES 10–15% larger, or set it lower toward the bags.

13. **The WHEN? callback is on a different plate from the first YES.** The first YES is over the table and block wall; WHEN? is over the spotlit floor, so the echo is lost. Use the 9 s plate and framing.

14. **"2017" pops off** in LIFE IN PRISON (frames 1998–2000). It vanishes in three frames, 0.2 s before the rest of the card starts to go. Fix: remove it with the rest of the card, letter by letter like the other words.

15. **The title is static after frame 531**, and its plate is the same one used by the calendar and WHEN?. Fix: a 2–3% push or a slow swell of light on the bags during the hold.

**(3) The three changes that would raise the set most**

1. **Rebuild the three maps as one system** (the reference board's dark maps, glowing lines and rings):
   - Route lines and dashes with the same weight and glow.
   - A dot at every named point.
   - Labels on clear water or inside the lit land, with no leaders across other countries.
   - The Australia line stops short.
   - One label size of 30 px or more.
   - Matched grain and continuous drift.

   This should lift three pieces from 5–6.5 to about 8.

2. **Close the two misleading reads:** the statement crop that puts "Baiyun" next to "airport", and the placement of the QINGDAO and MAINLAND CHINA labels.

3. **Give the graphics-only pieces the same finish as the 3D plates:** matched grain, no frames where the camera stops dead, the year-roll mask fixed, and the cut-away rebuilt with a readable packet. Then finish the search query.

None of these fixes adds a label, credit or tag. I read two memory notes, "no on-screen labels" and "check the design before removing something". Following the second, I treated the faint unlit letters on the scale display as designed, not as a fault. I edited no files; the frames and crops I studied are in $WORK/rev5/.
