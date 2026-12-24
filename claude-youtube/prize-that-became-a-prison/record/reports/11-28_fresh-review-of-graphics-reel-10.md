# Fresh review of graphics reel 10

*Helper report, 2026-11-28 07:27 UTC*

**Review of graphics_preview_10.mp4: overall 7.6, fail against 8.5**

The set is consistent. It uses one cream serif type system and one set of blur-fade and letter-dissolve moves, and the colour is restrained. Every piece of story type reads on a phone. Fern's graphics are more layered and more custom-made, and this set does not beat them. Several pieces are flat vector work over a dark empty stage, and a few precision slips give away the craft.

**1) Scores (1–10)**
- Scale display, OVERWEIGHT: 7.5
- 2014 / CHINA: 8
- YES twice: 8
- One-second seam trace: 7.5
- Sentence card: 8
- Flash-forward montage: 8 (the cuts speed up nicely, from 0.79 s to 0.50 s)
- Title: 7.5
- Chapter title: 8
- Mail client: 8
- Search: 7
- Route map Chicago to Hong Kong: 7.5
- Mainland China and the Australia line: 7
- Two open lines: 7
- Full seam trace: 7
- Cut-away: 7.5
- Statement page 1: 7
- Split frame: 7
- Calendar: 6
- LIFE IN PRISON change: 7.5
- Year counter: 7.5
- Statement page 2: 8.5
- JANUARY 25, 2026: 8
- YES to WHEN?: 8

**2) Faults, most damaging first**

1. **Split frame, 85.2–90.8 s: the tote's colour doesn't hold.** The left half's warm grade lifts the tote to a light caramel: median RGB 140,89,53, hue 25°, lightness 0.38. Right half before 87.4: the cold grade drains it to a taupe-khaki, with saturation of about 0.3. From 87.4 the cut-away leather in that same right half is a dark cognac: 66,38,21, hue 23°, lightness 0.17. None of these is mustard. But the "same leather" reads as three materials. Fix: grade all tote and leather shots to one target, about hue 20–22°, lightness 0.25–0.30, saturation at least 0.40. That means pulling the warm half down about 25% and keeping saturation up in the cold half. Also remove the part of the black bag clipped against the divider, at x 963–1030, y 520–900.

2. **AUSTRALIA sits in the bottom unsafe zone, 62.6–69.7 s.** Its box is x 656–995, y 976–1008. YouTube's progress bar, controls and captions cover it. Fix: set the label's baseline at 940 or above. One option is right-aligning it to x≈1070, just left of the arrowhead at y≈905–935. The other is moving the map framing up about 90 px.

3. **Statement page 1: the lit lines start mid-word, 79.0–85.2 s.** The left edge of the frame (x 0–60, y 360–560) cuts the highlight, so it reads "elonged / nged to her" and "nd each time". Fix: start the marker at "to which" on line one and at "each" on line two. Alternatively, stop the push about 120 px earlier so "belonged" and "and" stay whole. Either way, the lit run should start at least 40 px inside the frame.

4. **The seam stroke is uneven, 16–17 s and 69.7–73.2 s.**
   - The line thins from 5–6 px (x 1240–1370) to 2 px (x 1620–1750).
   - It dims from 232,69,40 to about 165,55,40.
   - It kinks at the left handle (x≈1375–1400), so it reads as three broken pieces.

   Fix: one continuous spline along the stitch line, 3 px, a constant #E8452A, with a 6–8 px glow at about 30%. Let the handles hide it.

5. **The calendar isn't a calendar, 90.8–98.3 s.** It is one large year (x 115–490, y 475–610) with a rolling last digit. It uses the same typeface, landing and odometer as the year counter at 104.8, so it looks like a duplicate, and it spends 7.5 s on four values. Fix: give it a calendar shape. For example, show four year columns or 48 thin month ticks that fill from left to right, with the year above them.

6. **The mainland highlight is too weak, 57.2–69.7 s.** The China fill is lightness ≈0.25 against land at ≈0.16, about 1.4:1, and barely separates on a phone. Fix: raise the fill to 0.35–0.40, add a 2 px cream outline at 60%, and dim the other land further.

7. **The route map has no Great Lakes, 50.7–57.2 s.** The Chicago dot (1820, 421) sits on solid land while Hudson Bay is drawn. Fix: add Natural Earth 50m lakes for North America.

8. **Search results look like a page still loading, 49.0–50.7 s.** The grey rounded bars above and below each result, and the tab row, read as a loading skeleton or wireframe. Fix: replace them with dim generic text, such as breadcrumb-like paths and dates, at the same blur. Keep it unbranded.

9. **The digit roll is mechanical, 92.5, 94.2, 95.9, 106.4 and 109.2 s.** A hard rectangular mask slices the glyphs. At 2019→2020 two digits roll together and tangle for 3 frames (109.25–109.35). Fix: feather the mask 8–10 px, start the tens digit 2 frames after the units, and limit the blur.

10. **The year-counter background crushes to near black, 104.8–118.8 s.** Mean brightness is about 3/255. The grain on it is already blocking into 8×8 squares, and YouTube's re-encode will make that worse. Fix: lift the black floor to about 8–10 with grain on top.

11. **The scale display reads as a printed card, 0–5 s.** It has no glass, no backlight and no bloom, and the white keyline inside the bezel looks like a sticker. Fix: add a faint glass gradient and a 4–6 px glow onto the bezel on the "on" frames, and remove the keyline.

12. **The title looks like a stock trailer lockup, 27.7–32.7 s.** Spaced small caps, a hairline rule and big caps is the most template-like piece in the set. Fix: let "PRIZE" become "PRISON" with the film's own letter-dissolve, the one used in YES→WHEN?, so the title states the turn.

13. **Mail client body copy may need checking, 42–45 s.** Supporting lines are readable on a phone: "Please reply to this message to confirm your entry…" and "All arrangements will be made for you, at no cost to you." If the sources do not support them, blur them further.

14. **Sentence card wording, 17–21.5 s.** "TWO-YEAR REPRIEVE" alone could be read as a release. "WITH TWO-YEAR REPRIEVE" states the legal term exactly.

15. **Chapter title is crowded, 32.7–37 s.** The bottom of "The winner" (y≈235) sits 15 px above the picture frame (y≈250). Move the title up 20–30 px.

These checked clean: no banding, grain present throughout, eased camera moves with no stalls, no on-screen labels, red used only on the seam and nothing reading as mustard. All other type sits inside the top and bottom overlays.

**3) The three changes that would raise the set most**

- **Lock the cognac.** Give the tote one hue and lightness target across every grade, and make the seam a clean, continuous, glowing stroke. The bag is the film's central object, and it currently changes colour from shot to shot.
- **Rebuild the maps.** They are the longest stretch of graphics, about 19 s. Add lakes, raise the mainland fill and outline, move AUSTRALIA into the safe area, and add a subtle land texture or relief so they stop reading as flat vector work.
- **Separate and refine the time devices.** Make the calendar a real calendar shape, tidy the odometer roll, and tie the title to the film's own letter-change move. That would also break up the repeated pattern of serif type over an empty spotlight stage, which is where the set feels closest to a template.

I kept crops of the faults; everything else I extracted is deleted. They are in $WORK/review10/keep/:
- fault_australia_bottom_68.5s.png
- fault_page1_midword_84.9s.png
- fault_seam_stroke_72.9s.png
- fault_split_colour_89.8s.png
- fault_china_fill_60.5s.png
- fault_no_great_lakes_55.5s.png
- fault_digit_roll_109.1s.png
- fault_search_pills_50.4s.png

I edited no project files.
