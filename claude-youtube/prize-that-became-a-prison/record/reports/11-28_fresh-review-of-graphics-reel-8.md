# Fresh review of graphics reel 8

*Helper report, 2026-11-28 02:40 UTC*

**Review of graphics_preview_8.mp4 (133.3 s)**

I pulled every frame and opened them at full size and in close crops. I measured motion by tracking the image between frames, measured type size in pixels, and compared the clip against the fern contact sheets. Working files are in $WORK/review8/ (crops in its crops/ folder).

**(1) Scores**

1. Scale, OVERWEIGHT: 8.5. Clean device blink, and the bar stops just into the hatched zone, which matches "slightly over".
2. 2014 / CHINA: 8.5
3. YES ×2: 8
4. One-second seam: 8
5. Sentence card: 8.5
6. Flash-forward montage: 8
7. Title: 7
8. Chapter "01 The winner": 8.5
9. Mail client: 8
10. Search: 6.5
11. Route map: 8
12. Mainland → Australia: 7.5
13. Two dashed lines: 6.5
14. Seam in full: 8
15. Cut-away: 5
16. Statement page 1: 7
17. Split frame: 6.5
18. Calendar: 7.5
19. LIFE IN PRISON: 8
20. Year counter: 7.5
21. Statement page 2: 8
22. January 25, 2026: 8.5
23. WHEN?: 8.5

**Overall: 7.5. FAIL against 8.5.**

Five pieces (2, 5, 8, 22, 23) would sit in a fern film as they are. The set is held back by the cut-away, the search, the end of the map sequence and the documents. I found no banding (the dither holds in every spotlight falloff), no clipping under YouTube's top or bottom controls, and type is consistent across pieces.

**(2) Faults, most damaging first**

1. **The cut-away does not read** (73.2–78.2 s, frames 1757–1876; and the right half of the split from frame 2098).
   - At frame 1820 the lining wedge (x 325–1735, y 565–720) has fill luminance 22–30 on a background of 12–15. On a phone it disappears, so the "two layers, a gap" idea never lands.
   - The slab (x 325–1740, y 385–565) is flat-shaded and nearly grain-free: noise σ ≈ 0.15, against 0.35–0.8 everywhere else. It looks like a slide-template plank floating in a void, not part of this film.
   - Fix: give the lining a pale material (luma ≥ 90, e.g. #b9b2a3) with a 2 px rim light. Light both layers with the plates' soft top key. Add matching grain (σ ≈ 1 at luma 15). Hold the gap fully open for at least 1.5 s before it closes. Nothing goes inside the wall.

2. **The Qingdao leg reads as arrived** (66.5–69.7 s; frame 1660).
   - The arrowhead tip (about 747,287) stops about 6 px below a bullseye ring (centre 752,266, radius about 15). Australia's leg gets no marker and stops far off its coast.
   - The two disputed legs are therefore treated unequally, and Qingdao looks resolved.
   - Fix: replace the ring with a small plain dot, end the Qingdao line at least 40 px short of it, and give both lines the same open arrowhead and the same gap.

3. **Check "9 DAYS" at Hong Kong** (about 54.2–57.2 s, x 683–907, y 644–688).
   - The statement shown at 78 s ties nine days to the mainland: "flew to Mainland China and traveled around, sightseeing for nine days".
   - Unless another source gives nine days in Hong Kong, this label is unsupported, and "ABOUT 9 MORE DAYS" would then double-count.

4. **Search: double exposure and unreadable query** (45.2–50.7 s).
   - Frames 1094–1096 (45.58–45.67 s): the suggestion list cross-fades over the app tiles (x 260–1800, y 590–930), so the tiles show through the text.
   - From frame 1160 the query "prize contest organizers" shrinks to 14 px x-height, at luma 70 on 185 (about 3.3:1). That is illegible on a phone.
   - Fix: pop the dropdown opaque in 1–2 frames with the tiles hidden. End the pull-back about 2× tighter so the query is at least 28 px x-height, and darken it to luma 40 or below.

5. **Statement page 1: highlight overshoot and small type** (frame 2000, 83.3 s).
   - The second stroke runs through the "n" of "not" (x 1085–1125, y 660–700).
   - Body x-height is about 20–22 px, roughly half of fern's document crops.
   - Fix: end the stroke 4 px past the closing quote. Push in about 1.8× so the lit lines sit at 40 px or more x-height during the hold. Apply the same scale to page 2.

6. **The split frame has no warm half** (85.2–90.8 s, x 0–955).
   - On the gift side the table is neutral (RGB 34/33/32) and the background blue-black (3/4/6). The two halves read as dark versus bright, not warm versus cold.
   - Fix: grade the left half to about 3200K, with an amber key so the table reaches about (70,50,30) and a soft practical glow top-left. Keep the right half steel.

7. **The title has no identity and its lines tick** (27.7–32.7 s, x 470–1450, y 110–290).
   - It uses the same face, size and colour as YES and the dates, over the same plate, with a stock blur-and-tracking reveal.
   - The baselines are rounded to whole pixels during the slow scale. Line 1 jumps up 1 px at frame 705 (29.38 s) and line 2 jumps down 1 px at frame 754 (31.42 s).
   - Fix: draw at fractional coordinates (or render at 2× and downsample). Add hierarchy: "THE PRIZE THAT" in small tracked caps, "BECAME A PRISON" at about 90 px caps, with a hairline rule.

8. **The push-in at the end of both statement pages starts with a jolt** (frames 2021→2022 at 84.25 s, and 2995→2996 at 124.8 s).
   - The zoom rate jumps from about 0.05‰ to 1.27‰ per frame in a single frame (about 1.2 px per frame at the edges).
   - Fix: ease the zoom in over 10–12 frames (smoothstep on log scale).

9. **Year counter: uneven cadence and a crowded start** (104.8–118.8 s).
   - Gaps between rolls run 10, 14, 18, 14, 19, 17, 23, 18, 22, 24, 23 frames. The 2018, 2020 and 2022 gaps are each shorter than the one before, so the beat stumbles.
   - At 104.8–106.0 s the "2014" baseline (y ≈ 245) sits 17–26 px above the cell roof (y ≈ 265, x 640–1230).
   - Fix: take roll times from a monotonic curve, t_k = t0 + T·(k/12)^1.4. Start the year about 40 px higher.

10. **The mainland fill leaves out Hainan** (57.2–69.7 s; frame 1460, x 1135–1200, y 835–900). Hainan is drawn in the base land tone. Fill every polygon of the PRC shape except Hong Kong, Macau and Taiwan.

11. **Slivers inside the Arctic islands** (50.7–58.3 s; frame 1330, x 1500–1900, y 40–220). Horizontal fill slits appear inside the Canadian islands. Fix: clip the map at about 75°N, or use less-simplified 50 m data, and stroke after filling.

12. **Map labels pop off at the joins between pieces.** At frame 1372→1373 (57.2 s), CHICAGO, HONG KONG, 9 DAYS and the Chicago dot vanish in one frame. At frame 1552→1553 (64.7 s), AUSTRALIA and the dashed line do the same. If these pieces run back-to-back in the film, fade the labels over the last 8–10 frames inside each piece.

13. **Left margins drift.** Super left edges sit at 132 px (January), 137 (sentence card), 140 (chapter) and 145 (2014). Lock them all to one margin, for example 144 px.

**(3) The three changes that would raise the set most**

1. **Rebuild the cut-away** in this piece and in the split's right half as a lit, grained section with a pale, visible lining and a gap that holds open. It is the film's key explanatory image and currently its weakest piece. Grade the split's left half warm at the same time.
2. **Make the documents and the search readable on a phone.** Push the statement pages so the lit lines are 40 px or more x-height, end the highlight cleanly, and finish the search tight on a dark, 28 px or larger query with no double exposure. Those are the moments a fern viewer is meant to read.
3. **Settle the map ending.** Treat both unresolved legs identically (no bullseye, equal gaps and arrowheads). Confirm the Hong Kong "9 DAYS" against the sources. Fill the whole mainland, including Hainan, and clean the Arctic slivers.

Most of these fixes are in the graphics code. The split-frame warmth needs a new grade on the left half.
