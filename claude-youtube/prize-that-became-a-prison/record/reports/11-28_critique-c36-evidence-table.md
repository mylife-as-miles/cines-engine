# critique:C36:evidence_table

*Helper report, 2026-11-28 02:56 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 4.5

**set_dressing:** 5.5

**grounding_scale:** 6

**cast:** 6

**story_read:** 5.5

**technical:** 5

**pro_level:** False

## verdict

evidence_table at 03dcdd7 (purses from 8d47b04, seam from 03dcdd7, both 2560x1440, unchanged at HEAD). Mean 5.5, lowest 4.5 (materials). Not pro level.

The stitch work has moved forward. The baked beaded row is gone, and both plates now show one physical row. The macro's "7" kink is gone, the tracks sit on the thread, and the clasp is no longer a beacon.

Three things keep the chapter-4 pair below a fern film:
1. The tote is still mustard. Purses graded front panel (x1850-2150, y650-850): Lab (18.6, 3.5, 13.1), a/b hue 75.2 deg, chroma 13.6. Target is 60-65 deg and 13-14 chroma, so the hue is 10-15 deg too yellow. The raw median is RGB (93, 50, 0): BAG_GRADE's sat=1.7 drives the blue channel to zero across the panel. The seam macro reads Lab (14.0, 3.7, 8.6), 66.9 deg, chroma 9.3: dull khaki-brown, dE about 6.4 from the purses panel, so the bag changes across the cut.
2. On the macro, the red trace's own path runs over bare leather. Next to the strap there are 55 px (x 670-725) and about 65 px (x 2035-2103) with no thread, where seam.seam.json says the hem is visible. Sampled along the track, the peak there is 64 against 62.6 background, and 39 against 35.5; everywhere else the thread peaks at 80-150.
3. The materials do not hold up at 2560:
   - The tote panel is a textureless flat sheet.
   - The shoulder bag has a wet-vinyl sheen whose lit flank turns pink-red: hue about -4 deg, chroma up to 11.5, over x 545-824, y 566-887.
   - The satchel body is a black hole (p50 13), with a flat grey putty clasp where the prop is meant to have a gold clasp.
   - The brass rings and the tote's feet grade to lime (hue 76-91 deg, chroma 17, the most saturated thing on the macro).
   - An olive out-of-focus blob behind the lip at about (1340, 590) on the macro (hue 105 deg) sits right above the trace's centre. On the purses plate the same spot is a dark knob at about (1980, 500).

Red/maroon check:
- No frame carries red except the shoulder bag's lit flank on purses (0.4% of the frame).
- Seam has 77 stray pixels: nothing.
- The other ten frames have none.

Rest of the stage, scored but not re-judged in detail: push, passport and laptop/laptop_before are the strongest. Overhead's prints and pair/page/screen are deliberately blank graphics plates. Entries has ruled lines and checkboxes on the forms: form-like but not letter-like, acceptable. Entries, page and tickets show bright white scratch streaks on the wood that read as noise.

Note on fix 2: the stitch helper (tote_topstitch) lives in noir-kit/props.py, which this stage may not edit, so the fix has to be a copy inside the stage's own files.

## answers

1. Does one real stitch line now read across the tabs?
Partly. Both plates now have a single physical row, and the macro's "7" kink is gone.
- Seam: three visible runs (x 0-469, about 725-2030, about 2300-2560) follow one smooth curve through both straps, from y 678 at the left edge to about 721 at the centre and back to 676 at the right edge. Across each strap it reads as one seam.
- But the thread stops short of the strap on its inner side: x 670-725 beside the left strap and about 2035-2103 beside the right one. The leather there is lit and seam.seam.json marks it as visible, so the red trace will run 55-65 px over bare leather on both sides.
- Cause: tote_topstitch skips every stitch whose ray along -front hits the strap ((pos-base)·front > 0.054). That is the strap's footprint seen head-on. The seam camera looks at the tote from the side, so the strap actually covers a different span of the hem.
- Purses: continuous at plate scale. The only break outside the tab intervals is about 20 px (x 1871-1890) in the strap's shadow, where the track is black (7). Acceptable.
- The stitches themselves read as uniform white grains (graded top-10% about 84/79/73, chroma 4), not tobacco waxed thread. There are no needle holes and no slant, so at 2560 they look like a dotted CG line rather than saddle stitching.

2. Do any remaining leather creases compete with the stitch line?
Mildly, and the creases are not the main problem.
- A soft diagonal fold starts on the stitch line just right of the left strap, about (860, 720) to (820, 850). It is low contrast but begins exactly where the thread starts.
- A band of lumpy dimples sits between the row and the lip edge, at about x 1150-1250 and 1650-2000, y 655-690. It is faint at normal view, plain once boosted, and reads as mesh noise rather than leather. It stays above the line and does not cross it.
- The real competitors are:
  - the olive blob behind the lip at about (1340, 590), directly above the trace's centre;
  - the lime-brass rings at the tab tops (hue 76-91 deg, chroma 17, the most saturated pixels in the macro);
  - the washed pale-beige strap highlights (about 135/116/100).

3. Do the three bag materials lead the receipt and satchel clasp in the lineup?
Not convincingly.
- Clasp: much quieter (p95 51, only 197 px at or above 60), but it still holds the frame's brightest pixel (110 at 1259, 843).
- Receipt: still matches the tote at the top end. Its p95 is 74.1 against the tote's 70.7, its peak 84 against 82, and it has 3,332 px at or above 75 against the tote's 4,297 from a far larger area. Its white curl on dark wood is the strongest contrast in the right half.
- Shoulder bag: its glossy sheen (p95 62, max 97) is the next-brightest thing in the frame. It reads as wet vinyl, and its lit flank goes pink-red.
- Satchel: the body sits at p50 13 and p95 20, so its grain and leather are illegible; it reads only through its grey hardware.
- The tote wins on area, but as a flat mustard sheet.

Tote colour, as the lead requested (coordination/lead.md, 2026-11-28 00:40):
- Purses: graded hue 75.2 deg against the 60-65 target (fail); chroma 13.6 against 13-14 (pass). Raw panel median (93, 50, 0): blue clipped by sat=1.7.
- Seam: graded hue 66.9 deg, chroma 9.3 (too weak), L 14.0 against 18.6 on purses. The macro does not match its master.
- The b5233b2 grade (hue 0.50, sat 1.0, val 0.84) measured 63 deg at chroma about 13.4, right on target.

## fixes

- **priority:** 1
  
  **camera:** purses, seam
  
  #### problem
  
  The tote is mustard: purses graded front-panel hue is 75.2 deg (target 60-65 deg), and the raw blue channel is clipped to 0 by sat 1.7. The seam macro panel is 66.9 deg at chroma 9.3 and L 14, about dE 6.4 away from the purses master.
  
  #### fix
  
  In evidence_table.py, set BAG_GRADE['handbag-tote'] back to dict(sat=1.0, val=0.84, hue=0.50, rough_add=0.32); b5233b2 measured graded a/b hue 63 deg at chroma about 13.4 with this grade. Re-render both cameras. For seam, raise CAMERAS['seam'] exposure from -1.4 to about -1.0 so the panel median reaches L 18-19 and chroma 13. Check that the raw panel's blue channel stays above about 8, and report graded panel medians for both plates: purses at x1850-2150, y650-850; seam at x900-1800, y800-1200.
- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  There is no thread beside the inner edge of each strap (x 670-725 and about 2035-2103), but the track marks those spans visible, so the red trace will run over bare leather. tote_topstitch drops every stitch whose head-on ray (along -front) hits the strap, and from this camera angle the strap covers a different span.
  
  #### fix
  
  tote_topstitch is in noir-kit/props.py, which you may not edit, so put a copy in evidence_table_mats.py (for example tote_topstitch_cam). Make it break only when the hit object is a tab mesh, not a strap, or keep a stitch whenever a ray from CAMERAS['seam'] and from the purses camera reaches its crown unblocked. Call it instead of props.tote_topstitch in bags(). Then re-export seam.seam.json and purses.seam.json and confirm the thread peaks at least 25 above the leather along every point the track marks visible.
- **priority:** 2
  
  **camera:** seam
  
  #### problem
  
  The stitches read as uniform white lozenges (graded about 84/79/73, chroma 4), not tobacco saddle thread: no holes, no slant, a dotted CG line at 2560.
  
  #### fix
  
  Change the 'waxed linen saddle thread' base colour from (0.42,0.33,0.22) to about (0.30,0.20,0.11) and remove the thread from the 'tote lip graze' receivers (or cut graze energy from 0.55 to 0.3) so it reads as a warm thread, not a white highlight. Slant each stitch: offset the two end points of each 3-point spline by +/-0.0005 m in z (about 15 deg). Add a needle hole at every stitch end: a dark 0.25 mm sphere or bump dimple 0.0002 m into the leather, with a darkened channel.
- **priority:** 2
  
  **camera:** seam, purses
  
  #### problem
  
  An olive out-of-focus blob sits behind the lip at about (1340,590) on seam (hue 105 deg); on purses it is a dark knob at about (1980,500). The tab rings and the tote's feet grade to lime (hue 76-91 deg, chroma 17), the most saturated pixels on the macro.
  
  #### fix
  
  Find the tote GLB part behind the lip centre (interior snap or hardware) and hide it for ch04, or give it the leather material. For the tote's metal parts in bags(), override the base colour to aged brass (0.36,0.22,0.09) at roughness 0.45 and metallic 1.0, so the graded rings come out at hue 60-70 deg and chroma 12 or less, warm and not green.
- **priority:** 2
  
  **camera:** purses
  
  #### problem
  
  The receipt matches the tote's highlights (p95 74.1 against 70.7, peak 84 against 82), and its white curl is the strongest contrast in the right half.
  
  #### fix
  
  Darken the receipt_c4 thermal material from (0.16,0.165,0.17) to about (0.10,0.10,0.105), and/or move receipt_c4 about 4-5 cm further toward +x and -y, deeper into the spot's falloff. Target: graded receipt p95 of 55 or less, at least 15 below the tote panel's p95.
- **priority:** 3
  
  **camera:** purses
  
  #### problem
  
  The shoulder bag reads as wet vinyl, and its lit flank turns pink-red (graded hue about -4 deg, chroma up to 11.5, x545-824, y566-887). Red must belong only to the trace.
  
  #### fix
  
  In BAG_GRADE['handbag-shoulder'], lower the finish spec from 0.35 to 0.12 and raise rough_add from 0.25 to 0.42. If the flank's graded hue is still above -12 deg, add hue 0.49 (toward violet) or lower sat from 0.8 to 0.6, so the bag reads dark burgundy-plum at chroma 8 or less, never red.
- **priority:** 3
  
  **camera:** purses
  
  #### problem
  
  The satchel body is a black void (p50 13, p95 20): its pebble grain cannot be seen. Its clasp is flat grey putty rather than the prop's gold, yet still holds the frame max (110 at 1259,843).
  
  #### fix
  
  Raise BAG_GRADE['handbag-satchel'] val from 0.25 to 0.33. Point the 'bag edge return' light at the satchel's flap edge and raise it from 2.2 to about 3.5, so the body's p50 reaches 18-22 and the grain shows in the rim. Give the clasp metallic 1.0, roughness 0.35 and an aged brass colour (0.30,0.20,0.09), with metal_limit raised from 0.10 to about 0.25. Keep its graded p95 at 55 or less and its peak below the tote's.
- **priority:** 4
  
  **camera:** seam
  
  #### problem
  
  A soft diagonal fold starts on the stitch row at about (860,720)-(820,850), and lumpy dimples sit between the row and the lip edge (x 1150-1250 and 1650-2000, y 655-690): mesh noise, not leather.
  
  #### fix
  
  Widen the lip retouch locally (a stage-side copy of _paint_over_tote_lip in evidence_table_mats.py): flatten the tote normal map to (0.5,0.5,1.0) over the lip band down to about 6 mm below the stitch row. Replace it with a fine leather grain bump (Voronoi or noise at 0.4 mm scale, strength 0.05) on the whole panel, so the front reads as leather, not a flat sheet, in both plates.
