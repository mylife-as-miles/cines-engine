# critique:C50:evidence_table

*Helper report, 2026-11-28 06:26 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 5

**set_dressing:** 5.5

**grounding_scale:** 6

**cast:** 6

**story_read:** 5.5

**technical:** 5.5

**pro_level:** False

## verdict

evidence_table at e8f6efb. The two new frames are purses (3103170) and seam (e8f6efb), both 2560x1440; I read both in detail. The other twelve frames are unchanged and I re-read and measured all of them. Mean 5.6, lowest 5 (materials). Not pro level.

The Ch 04 pair has progressed on everything r10 measured:
- The tote is no longer mustard. Purses front panel (x1850-2150, y650-850) graded median-Lab is (20.9, 5.2, 11.1): hue 65.0 deg, chroma 12.3. Lab of the mean RGB gives 63.4 / 12.2, so Codex's 63.62 / 12.31 is confirmed.
- The raw blue channel is no longer clipped: median 13, with 10.6% of the panel below 8 (r10: 92% at 0).
- The macro matches the master on open panel: x900-1800, y800-1200 measures h 60.7, C 12.7, L 20.9, dE76 1.03 to purses; x900-1800, y1000-1400 measures h 64.3, C 12.3, dE76 0.31. Codex's 0.55 falls in that range.
- The bare-leather gaps beside both straps are closed.
- The tote's hardware is no longer lime. Ring chroma now peaks at about 19 (r10: 28) at hue about 53.
- The receipt no longer competes. Its graded p95 is 44 against the tote panel's 60.

What still keeps this below a fern film:
1. The macro's stitch row does not read as saddle thread. Each stitch is a near-white sliver (graded peak L median 34, p90 53, against leather at L 21) sitting over a dark wedge of its own shadow (Y about 35 against 54 for the leather). The row reads as a line of slits or white slashes, and it does not match the cream dashes baked into the tabs in the same frame.
2. The exported trace is now a sawtooth. In seam.seam.json the trace swings ±5 px around a smooth curve (2nd-98th percentile -4.8 to +5.4) with one tooth per stitch. purses.seam.json swings ±0.8 px. A red line drawn from it will zigzag.
3. The fittings are subdued in colour but read as chalk.
   - The tote's rings on seam are blotchy white-grey putty (Y p99 131-135), not brass.
   - On purses, the satchel's clasp and handle rings are off-white plastic. The clasp peaks at 117.7, second only to the tote's left edge (125 at 1637,930).
4. The receipt is quieter but no longer reads as paper. It is cold slate grey (Lab L about 7, b -0.8) with a heavy roll shadow, so it reads as a grey card.
5. The seam frame's brightest area is the left strap's lit face: about 25,000 of its pixels are at 120 or above. The face is pale pink-beige (L 53, hue 44 against the panel's 61) and reads as vinyl.
6. The olive smudge behind the lip remains at (1300-1360, 580-605): hue about 78, chroma 7, dimmer than before.
7. The macro panel has no leather grain. High-pass std is 0.49, which is grain and JPEG noise only. There is also a 15-level dark speck at (907, 876), and a matching one on purses at (1752, 812).
8. The purses master is the dimmest frame in the stage: p99 69 (seam 107, push 164, page 190) and p50 9, with 43% of pixels below 8. The tote, the chapter's hero, peaks at a panel p95 of 60. The satchel body is still black (p50 16).

Highest-priority structural issue across the sequence: Ch 04 asks one generated mesh with one material (handbag-tote.glb) to hold up in a 63 mm macro.
- Every macro fault above is a patch on that asset: the lip normal retouch, ray-cast stitches, a metallic-mask hardware tint, texel paint-overs, the olive blob, the chalky rings, the lumpy lip and the strap's vinyl sheen.
- Ten rounds of patching have moved the numbers but not the read.
- The fix is a procedural hero front for the seam camera, parented to the tote: panel, rolled lip, tabs, straps and rings, with their own leather, brass and thread materials, and stitches seated in punched holes. Or reframe the macro to a magnification the asset can hold.

Secondary sequence issue: the graphics plates are flat and lifted (page_foot p50 113, pair 68) against the noir masters (purses 9, push 7). Unless the composite darkens them, they will cut as a different film.

Other twelve frames:
- push, passport and laptop/laptop_before remain the strongest.
- entries, tickets and motifs still show white scratch streaks on the wood.
- overhead's lamp shade reads black while push's reads white-grey. Check that it is the same practical.

Process note: 0fe8551 (the tracked tote seam) changed noir-kit/props.py (tote_topstitch's behind_tabs/slant, project_tote_seam). scenes/AGENT_BRIEF.md forbids stage agents to edit noir-kit, so the lead should confirm that Codex's lane allows it.

## answers

1. Purses master and seam macro, tote colour (D65 Lab, sRGB JPEG)
- Purses, x1850-2150 y650-850:
  - median of per-pixel Lab: L 20.85, h 64.98, C 12.27;
  - Lab of the median RGB: 63.12 / 11.79;
  - Lab of the mean RGB: 63.37 / 12.21.
  - Codex's 63.62 / 12.31 is confirmed.
- Hue is on target. Chroma is 0.7 under the 13-14 floor.
- Raw panel median RGB is (106, 54, 13), and only 10.6% of pixels have blue below 8. The sat clip is gone.
- Seam: the same pixel box (x1850-2150, y650-850) is the wrong place to measure. On the macro it contains the right strap's lit face and the stitch row, and gives h 54.5, C 13.5, dE 2.7. On open panel it matches:
  - x900-1800, y800-1200: h 60.7, C 12.7, L 20.85, dE76 1.03;
  - x900-1800, y1000-1400: h 64.3, C 12.3, dE76 0.31.
  - Codex's 0.55 sits inside that range. The match passes.
- Read: the tote is no longer mustard. At L 21 and C 12 under the warm key it reads camel or tan-taupe more than deep cognac. Pushing chroma to about 13.5 at the same hue would help. Both plates pass the numeric gate.

2. The thread beside both strap edges (seam)
- Fixed.
- occluded_x_px is now [472-670] and [2106-2298].
- The visible tracks are -490 to 470, 673 to 2098 and 2300 to 3219.
- On the frame, stitches start within about 3-5 px of the left strap's inner edge (about x 672) and end at about x 2100 against the right strap.
- No visible span runs over bare leather.
- Two new problems:
  a) The sidecar trace now follows each stitch's slant and snaps back. Against a 25-sample moving mean the residual is -4.8 to +5.4 px (2nd-98th percentile), one tooth per stitch (about 58 px). Purses is ±0.8 px. The red trace will zigzag; r10 fix 3.4 asked for it to stay smooth.
  b) The row reads as white slits rather than thread:
     - the graded stitch crowns are L median 34, p90 53, against leather at L 21, with chroma about 7;
     - each crown has a dark shadow wedge under it (Y about 35 against leather 54) from the 'tote lip graze' light;
     - the thread colour (0.30, 0.20, 0.11) is lost to the graze;
     - the tabs in the same frame carry baked cream dashes, so the frame has two different kinds of stitching.
- Purses: the row is continuous and faint outside the tab intervals (1835-1871 and 2111-2147), which is acceptable at plate scale.

3. The subdued fittings
- Colour is fixed: the tote's ring chroma on seam is now p95 about 15-16 and max 17-19 at hue about 53. There is no lime.
- But they read as chalk:
  - the rings are blotchy white-grey putty with a dark slot (Y p99 131-135), not aged brass;
  - there is a small dark-green fleck at about (647, 823) on the left ring.
- On purses:
  - the satchel's clasp, top rings and side clip are pale grey-white plastic;
  - the clasp still has a melted, crumpled form;
  - the clasp max is 117.7, the frame's second-brightest point after the tote's left edge (125 at 1637, 930);
  - the tote's feet are near-neutral grey (hue -11).
- The olive smudge above the trace's centre is still there: (1300-1360, 580-605), hue 77.6, chroma 7.4.

4. The receipt under the table lamp (purses)
- Value is fixed:
  - roll: p50 20.7, p95 43.7, max 46;
  - flat tail: p95 21;
  - the tote panel's p95 is 60, so the receipt is more than 15 below it.
- Identity is lost. It is cold neutral grey (Lab L 7, a 0, b -0.8, chroma under 3) and reads as a slate card or grey tile with a heavy roll shadow, not thermal paper.
- For Ch 04 it must still read as a receipt: paper-white with a slight warmth, kept dark only by the light falloff.

5. Score, and the highest-priority structural issue
- Scores: composition 6, lighting 5.5, materials 5, set dressing 5.5, grounding/scale 6, cast (staged absence) 6, story read 5.5, technical 5.5. Mean 5.6. Not pro level.
- Structural issue: Ch 04's hero shot depends on a generated single-mesh, single-material tote, shot at 63 mm and f/6.3 from 0.37 m.
  - Each remaining macro defect comes from that asset or from patching it: the chalk rings, the lumpy lip creases above the row, the olive texel blob, the pink-vinyl strap sheen, the absent grain, and ray-cast stitch tubes floating proud of the surface with cast-shadow wedges.
  - Build the macro's subject procedurally (fix 1), or reframe the insert to a magnification the GLB holds.
- Second structural issue: tonal continuity. The graphics plates (page_foot p50 113, pair 68, page 37) are flat and lifted, while the noir masters are deep (purses p50 9, push 7). The purses master itself peaks at p99 69, the dimmest highlight in the stage.

## fixes

- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  The 63 mm macro rests on handbag-tote.glb: one mesh, one material, baked stitching on the tabs. The result is chalky rings, lumpy lip creases, an olive texel blob, a vinyl strap sheen, no grain, and ray-cast stitch tubes floating proud with shadow wedges. Ten rounds of patching have not made it read as leather goods.
  
  #### fix
  
  1. In a new scenes/stages/evidence_table_tote.py, build a 'tote hero front' parented to the tote holder and visible only for seam (hide_render elsewhere, as with 'tote lip graze'). It has these parts:
     a. A panel slab about 0.30 x 0.20 m and 2.5 mm thick, sitting 0.3 mm proud of the GLB face along the existing ray-cast surface, with a rolled lip: a 4 mm-radius half-cylinder along the top edge, bevel 3 segments.
     b. Two tabs, pentagon outline about 34 x 46 mm and 3 mm thick, with a 1 mm bevel and their own edge-paint strip (darker, about 0.6 x leather).
     c. Straps as swept curves: a rounded-rectangle profile 14 x 4 mm following the GLB strap path.
     d. D-rings as torus segments (major radius 9 mm, minor radius 1.6 mm).
  2. Materials:
     - leather: base (0.26, 0.11, 0.045), roughness 0.55, spec 0.3, pebble bump at 0.4 mm with strength 0.12, plus a 2 cm value variation of ±6%;
     - brass: (0.36, 0.22, 0.09), metallic 0.7, roughness 0.45.
  3. Punch the row's needle holes as 0.6 mm dimples, and seat the thread spline 0.1 mm into them (see fix 2).
  4. Match purses panel Lab within dE 2 at x900-1800, y800-1200.
  5. If this is too much for one pass, pull CAMERAS['seam'] back instead (lens 63 to 45, or loc 4-5 cm further out) so the GLB is never magnified beyond the scale where its texture holds.
- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  The thread reads as white slits: graded crowns at L median 34 and p90 53 against leather at L 21, chroma about 7, a dark shadow wedge (Y about 35) under each stitch, and a different stitch language from the tabs' baked dashes.
  
  #### fix
  
  1. In a stage-side copy of tote_topstitch (evidence_table_mats.py), sink the thread: centre point at normal*-0.00002 instead of +0.00015, ends at -0.00025, and bevel_depth 0.00026 instead of 0.00032.
  2. Lower 'tote lip graze' energy from 0.55 to about 0.22, or narrow the shutter slot (card offset 0.032 to 0.026) so it catches the lip, not the thread crowns.
  3. Keep thread_colour (0.30, 0.20, 0.11), roughness 0.8.
  4. Targets: graded crown L 27-31, chroma at least 9 at hue 60-70, and the shadow under each stitch no more than 8 below the leather.
  5. Match the tabs: either render the tab outlines with the same spline, or tint the row so it sits within dE 4 of the tabs' baked dashes.
- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  The exported trace in seam.seam.json is a sawtooth: ±5 px around a smooth curve, one tooth per stitch (about 58 px), because _sample_tote_trace interpolates between every control point, slanted ends included. purses.seam.json is ±0.8 px.
  
  #### fix
  
  1. In a stage-side wrapper around project_tote_seam, feed _sample_tote_trace only the middle control point of each 3-point stitch spline. Or smooth the sampled y with a centred moving average about 60 px wide before writing 'seam'.
  2. Keep the occluded flags and occluded_x_px unchanged.
  3. Acceptance: the residual against a 25-sample moving mean stays within ±1 px on seam, and seam_paths_px uses the same centres.
- **priority:** 2
  
  **camera:** purses, seam
  
  #### problem
  
  The fittings are subdued in colour but read as chalk.
  - The tote's D-rings on seam are blotchy white-grey (Y p99 131-135), with a dark-green fleck at about (647, 823).
  - On purses, the satchel's clasp and rings are off-white plastic. The clasp max is 117.7, near the frame max, and its form is melted.
  - The tote's feet are neutral grey (hue -11).
  
  #### fix
  
  1. In evidence_table_mats.tote_fittings, instead of multiplying the texture's luminance by (0.96, 0.42, 0.30):
     - mix the masked texels to a flat aged brass (0.30, 0.19, 0.08);
     - set Roughness to 0.45 and Metallic to 0.65 through the same 'fittings' map-range mask;
     - widen the mask edge from 0.075-0.13 to 0.06-0.13 so the white texel blotches are covered.
  2. For the satchel, add the same masked brass path in tune_prop, exempt from 'ceiling' and metal_limit 0.10, with Metallic capped at 0.5.
  3. Targets: graded hue 55-70, chroma 8-14, p95 at most 55 on purses, and no fitting brighter than the tote panel's p95.
- **priority:** 2
  
  **camera:** purses
  
  #### problem
  
  The receipt now passes on value (roll p95 44, flat 21) but reads as a cold grey slate card (Lab L 7, b -0.8), not thermal paper.
  
  #### fix
  
  1. Change receipt_stock from mt.thermal('receipt under the evidence lamp', (0.053, 0.054, 0.057), spec=0.16) to about (0.12, 0.115, 0.105), with spec 0.25 for the slight thermal sheen.
  2. Move RECEIPT_C4 about 3 cm further into the front cutter's falloff, e.g. (0.19, -0.38, 73.0), so its value stays at p95 50 or less (still at least 10 under the tote panel) while its hue goes slightly warm (b +1 to +3).
  3. Shorten the curl radius so the roll's cast shadow is under half the flat tail's length.
- **priority:** 2
  
  **camera:** seam
  
  #### problem
  
  The left strap's lit face (x 500-620, y 600-760) is the brightest area of the macro: about 25,000 px at 120 or above, L 53, hue 44, chroma 9. It reads as pink vinyl and pulls the eye off the row. The right strap's face is L 34, hue 52.
  
  #### fix
  
  1. Remove the straps from the light's reach. Either take the graze's receivers down to the hem stitching only, or add a shadow_card (e.g. 0.03 x 0.10 m, camera-invisible) between 'tote lip graze' and the left strap.
  2. Raise tote rough_add from 0.32 to about 0.40 so the strap highlight broadens and drops.
  3. Target: left strap p95 no more than 15 above the panel's p95, hue 55-65.
- **priority:** 3
  
  **camera:** purses, seam
  
  #### problem
  
  The purses master is the dimmest frame in the stage (p99 69, p50 9, 43% of pixels below 8). The tote panel peaks at p95 60, and the satchel body is still black (p50 16). The hero reads muddy on a phone.
  
  #### fix
  
  1. Raise CAMERAS['purses'] exposure from -1.0 to about -0.75 and CAMERAS['seam'] from -0.76 to about -0.51 together, so the dE match holds.
  2. Re-check: tote panel L about 24, satchel clasp still below the tote panel's p95, receipt p95 still at least 10 under the tote.
  3. Raise 'bag edge return' from 3.5 to about 5 so the satchel flap rim reaches p50 20 or more.
- **priority:** 3
  
  **camera:** seam
  
  #### problem
  
  The panel has no grain at macro scale: high-pass std is 0.49, which is noise only, despite leather_grain=True. There is a 15-level dark speck at (907, 876) (and a matching one on purses at 1752, 812), and the olive smudge (hue 78, C 7.4) remains at (1300-1360, 580-605), right above the trace's centre.
  
  #### fix
  
  1. In tune_prop's leather_grain branch, raise the bump Strength from 0.05 to about 0.15 and Distance from 0.00015 to 0.0003. Target high-pass std of 1.5-2.5 on the seam panel.
  2. Add the speck's texel and the olive interior texels to the stage-side lip retouch: paint the speck to the surrounding leather, and the blob to the lining's dark brown (0.03, 0.02, 0.015).
