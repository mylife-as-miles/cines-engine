# Fresh review of graphics reel 9

*Helper report, 2026-11-28 05:19 UTC*

**Review of graphics_preview_9.mp4: 7.3 overall, fail against the 8.5 bar**

The set reads as one system: one serif, warm-white type on cold plates, red used only on the seam, and documents set at fern scale. Two things keep it from sitting above fern. Motion craft breaks in a few places (camera jolts, ghosted digit rolls, highlights that pop on). Several information shots are framed for a monitor rather than a phone. Its maps and cut-away are plainer than fern's.

**1. Scores**

1. Scale, OVERWEIGHT: 7.0
2. 2014 / CHINA: 8.0
3. YES ×2: 7.5
4. One-second seam: 7.5
5. Sentence card: 8.0
6. Flash-forward montage: 7.5
7. Title: 7.5 (clean but generic, a static hold)
8. Chapter title: 8.0
9. Mail client: 6.5
10. Search: 7.5
11. Chicago to Hong Kong route: 7.5
12. Mainland, then Australia line: 7.0
13. Two dashed lines: 6.5
14. Seam in full: 7.5
15. Cut-away: 6.0
16. Statement page 1: 7.5
17. Split: 7.0
18. Calendar: 6.5
19. LIFE IN PRISON: 8.0
20. Year counter: 7.0
21. Statement page 2: 8.0
22. JANUARY 25, 2026: 8.0
23. YES to WHEN?: 8.0

**Overall: 7.3. Fail.**

**2. Faults, most damaging first**

1. **Camera jolt in the scale shot, 0.67–0.71 s (frame 16→17), whole frame.**
   - Horizontal camera velocity flips from +3.4 to −11.7 px/frame in one frame; vertical stays at +2.7. The film's first second lurches.
   - Fix: re-key the move as one eased spline with no reversal, or start the shot at frame 17.

2. **Digit rolls double-expose.**
   - Calendar: frames 2220–2225, 2261–2266 and 2302–2307 (92.5, 94.2, 95.9 s), area x 370–520, y 430–640.
   - Counter: all 12 changes between frames 2544 and 2754, area x 1000–1240, y 90–260.
   - The motion blur is 3–4 discrete stacked copies, visible as stripes on 4/5, 6/7 and 19/20.
   - Fix: use 16 or more sub-frame samples, or a vertical blur equal to each digit's travel per frame. Feather the cell mask 6–8 px.

3. **Mail prize line is too small for its beat.**
   - At 44.5 s, "You have won a travel package with cash." sits at x 690–1360, y 509–542, with a 24 px cap height. That is about 1.7 mm on a 6-inch phone.
   - The screen floats as a white card with no laptop around it.
   - Fix: end the push at about 1.8× so the line has a cap height of 45 px or more and spans about 60% of the width. Keep a sliver of bezel, hinge or keyboard glint at a frame edge.

4. **Hitch in the mail push, 38.21 s (frame 917), whole screen.**
   - A vertical drift of about 2.4 px/frame stops dead in one frame; the screen's top edge goes from +0.5 to −1.5 px/frame.
   - Fix: one continuous ease, with no keyframe 0.5 s in.

5. **Cut-away reads as a plank or book cover.**
   - At 73.2–78.2 s and in the split's right half at 87.4–90.8 s. Slab area x 322–1743, y 386–730.
   - The top is a flat orange gradient on a hard parallelogram, and the lining hinges down like a lid.
   - Fix, staying schematic and empty:
     - Add fine leather grain and a rounded painted edge.
     - Give the slab a slight bow.
     - Separate the layers parallel to each other along the seam instead of hinging them.
     - In the split, scale the slab to about 85%; it now sits 65 px from both the divider and the frame edge.

6. **Two-line map composition, 64.7–69.7 s.**
   - All the action is in x 340–1050; the right 55% of the frame is empty Pacific. The dashes are about 4 px.
   - Fix:
     - Centre on about 120°E, 15°N at about 1.6× zoom so the Qingdao and Australia lines fill the frame.
     - Make the dashes 5–6 px with a 2 px glow, and add a slow 3% push.
     - Apply the same to the Australia line at 62.5–64.7 s.

7. **The story-bearing search result is buried.**
   - "Is this contest legitimate?" is out of focus at x 70–690, y 960–1000 (47.5–50.7 s), inside YouTube's bottom control and caption band.
   - Fix: after the results load (frame 1170), drift or rack focus so this line lands sharp near y 550.

8. **Highlighter speed and colour.**
   - Page 1 swipes each line in 7 frames (1906–1913 and 1966–1973, about 210 px/frame), so it pops on. Page 2 takes 11 frames.
   - The highlight is khaki (about RGB 200,190,110) with a wide feather. The paper peaks at 189/255, so the page looks grey.
   - Fix: 14–18-frame eased swipes on both pages, a cleaner pale yellow with a 2–3 px feather, and lit paper lifted to about 225.

9. **Lower-left supers sit in the caption band.**
   - "2014 / CHINA": x 140–350, y 798–957.
   - "JANUARY 25, 2026": x 140–675, y 895–935.
   - Fix: raise both blocks so the lowest baseline is at y 830 or above.

10. **YES escalation is too weak.**
    - The second YES (12–16 s) is only about 12% tighter, and mean luma drops only from 29 to 25. On a phone it reads as the same shot twice.
    - The type is centred at x 949 while the bag pair centres at about 1030; the same offset appears under WHEN?.
    - Fix: push the second beat 1.4× or more, bring mean luma to 18 or less with a hard iris, and offset the type 80 px.

11. **Weight flicker in the mail roll.**
    - The outgoing phrase drops bold at frames 954 and 1006. The incoming phrase arrives in regular weight and snaps to bold at 962→964 and 1014→1016.
    - Fix: keep the weight constant and animate only position and opacity.

12. **Map ease and continuity.**
    - The China zoom brakes within about 6 frames, ending 2.6 px/frame to 0 at 59.62 s (frame 1431).
    - Hainan (x 1130–1170, y 855–905 at 60.8 s) is left out of the mainland fill.
    - At 57.21 s (frame 1373) both city labels vanish in one frame. At 64.71 s (frame 1553) the Australia line and label vanish and then redraw.
    - Fix: an 18-frame or longer cubic ease-out, and include Hainan. If these pieces play back to back in the film, fade over 8–10 frames or start each piece from the previous end state.

13. **Seam trace head looks like a laser pointer.**
    - At 16–17 s and 69.7–73.2 s, area x 1250–1750, y 370–400.
    - The head is a ~30 px soft salmon blob that doesn't match the line's red. The line itself is a flat, uniform 3–4 px vector.
    - Fix: a 10–12 px head in the same red with a hot core, a 1–2 px bloom, and a line width that varies from 2.5 to 4 px with the leather's light.

14. **The OVERWEIGHT display reads as a printed card.**
    - It is matte white with no glow and no pixel or segment structure.
    - The over-limit hatch is about 80×10 px (x 1080–1160, y 305–315) and doesn't read on a phone.
    - Fix: add a faint backlight bleed onto the bezel and an LCD texture, and make the over-limit segment about 20% of the bar with stronger contrast (not red).

15. **The split's warm half is underexposed.**
    - The left half peaks at 108/255 and the tote's luma is 68, so the "gift" side reads murky rather than warm.
    - Fix: lift it 0.5–0.7 stop with a warm practical light falloff.

**3. The three changes that would raise the set most**

1. **A motion-craft pass.**
   - One eased camera path in the scale and mail shots.
   - Real motion blur on all 16 digit rolls.
   - 14–18-frame highlighter swipes.
   - Longer ease-outs on the map moves.

   These are the only moments that look machine-made at full speed. Fixing them alone would add about half a point.

2. **Reframe the information shots for a 6-inch phone.**
   - Mail prize line at a cap height of 45 px or more.
   - Two-line map tight, with heavier dashes.
   - Key search result sharp in mid-frame.
   - Supers moved out of the caption band.
   - A visible over-limit segment on the scale.

3. **Give the evidence run (seam, cut-away, split) real material.**
   - Leather grain and edge paint on the slab, and layers that separate parallel to each other.
   - A true-red seam head with a hot core.
   - A warm half that glows against the cold half.

   This is the film's hinge and currently its weakest-looking stretch.

Frames and crops are in $WORK/review9/. No repository files were touched.
