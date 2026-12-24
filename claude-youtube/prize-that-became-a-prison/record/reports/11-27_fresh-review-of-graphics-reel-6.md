# Fresh review of graphics reel 6

*Helper report, 2026-11-27 17:00 UTC*

The set scores **7.2 overall, a fail against 8.5.** Only the congressional statement page reaches the bar. The biggest problems are broken map geometry, digit changes that smear, and the screen pieces looking like mock-ups.

I extracted all 2,592 frames plus crops. I also used phone-size downscales, frame differencing, bounding-box tracking and sharpness measurement. Frame numbers below are at 24 fps; pixel coordinates are on the 1920×1080 frame.

## 1. Scores

| # | Piece | Score |
|---|---|---|
| 1 | Scale, OVERWEIGHT | 7.5 |
| 2 | 2014 / CHINA | 8.0 |
| 3 | YES ×2 | 8.0 |
| 4 | 1 s seam trace | 7.5 |
| 5 | Sentence card | 6.5 |
| 6 | Title | 7.5 |
| 7 | Mail client | 6.5 |
| 8 | Search | 6.0 |
| 9 | Route map | 7.5 |
| 10 | Mainland map | 7.0 |
| 11 | Two lines | 5.5 |
| 12 | Full seam trace | 7.5 |
| 13 | Cut-away | 6.5 |
| 14 | Statement page | 8.5 |
| 15 | Calendar | 6.0 |
| 16 | LIFE IN PRISON | 7.5 |
| 17 | Year counter | 7.0 |
| 18 | Date over chair | 8.0 |
| 19 | WHEN? | 8.0 |

**Overall 7.2: FAIL.**

What already holds up:
- **Statement page:** reads like fern's highlighted paper and is legible at phone size.
- **Supers:** 2014 / CHINA and the January date sit in the same bottom-left place, with good contrast and cap heights of 30 px or more.
- **YES and WHEN?:** they land cleanly.
- **Seam trace:** the red comet passes correctly behind both handles.
- **Hong Kong:** the marker sits accurately on the Pearl River Delta.
- **No banding:** the moving grain dithers every dark gradient.

## 2. Faults, most damaging first

1. **The Qingdao line forks off the Australia line at sea (from 53.8 s, frame 1292 onward).** The junction is at about (710,430), roughly 40 px south of the coast, and makes a V-shaped hook. The Australia line itself starts on land at (690,395). It reads as a change of route mid-journey, which nothing supports.
   - Fix: both lines leave one shared origin dot at (690,395).
   - Give the Qingdao curve control points north of the origin, for example P1 = origin + (40, −60) and P2 = Qingdao + (−10, 60).
   - Use the same end mark on both lines; right now one ends in an arrowhead and the other in a dot.

2. **Every digit change cross-dissolves, so the old and new digits sit on top of each other for 4–5 frames.**
   - Calendar: frames 1782–86, 1823–27, 1863–68, around (400–490, 476–610).
   - Counter: all 12 changes, for example 2106–10 and 2183–87, around (1000–1200, 80–240). From 2019 to 2020, two digits smear at once.
   - Fix: a masked slot roll. Clip to the digit's box, move the old digit up one line height and the new one in from below over 6–8 frames with ease-in-out, both at full opacity, with no alpha overlap.

3. **The sentence card breaks a compound word across lines: "WITH A TWO- / YEAR REPRIEVE"** (frames 408–515, and again 1920–2003; area 155–745, 356–565).
   - Re-break it as "WITH A / TWO-YEAR REPRIEVE".
   - Also, "2017" currently appears last, above a sentence the viewer has already read. Land it first.

4. **The year judders as it descends, 96.8–100.4 s (frames 2322–2411; area 730–1192, 79–342).** It moves in whole-pixel steps that alternate 0/1/2 px, so it stutters.
   - Draw it at sub-pixel positions: don't round y, or render at 4× and scale down.

5. **The mail client's focus is fake, 26.5–34 s.**
   - Measured edge sharpness is 8.0 on "Our team…" (y≈600) but 1.3 on "Please reply…" 50 px below, while "We are delighted…" 75 px above stays sharp. The blur has been set line by line, not by distance.
   - Fix: one continuous blur whose radius grows with distance from the focal line, the same above and below.
   - The grey placeholder bars for the sender (765–1080, 270–305) read as a wireframe. Replace them with blurred, generic sender text.

6. **"QINGDAO" plus its dot reads as "QINGDAO." with a full stop (frames 1305–1367).** The text runs 400–735, the dot is at 755, about 15 px away.
   - Put the label over the Yellow Sea, to the right of the dot, with a gap of at least 30 px, or set it above-left of the dot.

7. **"MAINLAND CHINA / ABOUT 9 MORE DAYS" floats in the Pacific beyond Taiwan (frames 1100–1247; area 865–1670, 420–545).** It reads as labelling the ocean.
   - Set it inside or right against the lit China shape, for example around (420–720, 250–340).

8. **The cut-away looks like a slide-deck primitive (60.5–65.5 s; area 320–1740, 380–790).** It is flat fills with hairline outlines, a big step down from the photoreal tote it match-cuts from.
   - Carry the tote's leather colour, grain and key light onto the top layer.
   - Make the lining a fabric weave and add a soft contact shadow.
   - Drop the outlines to 30% or remove them. Keep it schematic, with nothing inside.

9. **The search page is about 60% empty grey (area 300–1870, 560–1080).**
   - Add blurred, unbranded page structure, such as result blocks under the suggestions, or frame tighter.
   - The typing runs at a fixed one character every 3 frames, apart from pauses at word breaks. Vary it between 2 and 6 frames.

10. **Several elements sit under YouTube's top bar.**
    - The route arc's apex climbs to y=49 by 44.4 s (frames 1030–1067).
    - The counter year tops out at y=74–79.
    - YES (97) and WHEN? (101) sit just inside the 108 px title-safe line.
    - Keep everything at y ≥ 110: lower the arc or ease off the camera push, and drop the type 15–30 px.

11. **The counter's first year almost touches the cell.** At 86.5–88 s the bottom of "2014" is at y=240 and the cell's right wall begins at y=268. Scale the year down about 15% or start the cell 40 px lower.

12. **Two single-frame jolts in the type.**
    - Frame 303 (12.625 s): YES jumps 4 px wider for one frame and then settles back. The settle animation restarts; make it one continuous curve.
    - Frame 2003 (83.46 s): the card's letter spacing jumps 5–10 px in one frame when the erase starts. Ease it in over 6 frames or more.

13. **YES → WHEN?: the incoming W overlaps the fading Y (frames 2532–2534; area 390–890, 100–330).** Start the W only once the Y is below 10% opacity.

14. **The same year device appears in two different layouts.** The calendar sets the year left-aligned beside the bags; the counter centres it above the cell. Pick one placement so they read as one system.

15. **The scale display reads as a printed card, not a lit screen (area 1000–1265, 225–340).**
    - Add light spill inside the hood and a faint LCD texture.
    - The "over" in the bar is a 2 px tick. On a phone it reads as "nearly full". Make the limit mark a clear notch and push the fill visibly past it, without using red.

## 3. The three changes that would raise the set most

1. **Rebuild the two later maps' geometry and labels (faults 1, 6, 7).** The maps are the film's factual spine, and right now the line geometry suggests a route the sources don't support.
2. **Fix how numbers and type move (faults 2, 4, 11, 12, 13).** That means slot rolls instead of dissolves, sub-pixel motion, and continuous easing. This touches about 16 events across the calendar and counter. The card re-break (fault 3) is the cheapest single fix on the list.
3. **Bring the mail client, search page and cut-away up to the realism of the 3D plates (faults 5, 8, 9).** Use real focus falloff, real text instead of placeholder bars, a filled page, and the tote's actual material. That separates the set from a template look, which fern's fully realised screens never have.

I used the stored memory notes on labels and transitions only to keep every fix within the rules: none adds a label, a dissolve or black. None of the findings comes from memory, and there is nothing new to save.

Everything is in `$WORK/review6/`:
- `f/`: every frame, named by frame number (328 MB)
- `c/`: crops, frame sequences and phone-size downscales
- `sheet_01.jpg` to `sheet_14.jpg`: half-second contact sheets
