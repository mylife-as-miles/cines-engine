# critique:map_table#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 4

**lighting:** 4

**materials:** 4

**set_dressing:** 3

**grounding_scale:** 4

**cast:** 5

**story_read:** 4

**technical:** 6

## rule_violations



**pro_level:** False

## verdict

No hard-rule breaches: no people, no text, no red. The amber sits only on the thread, which is the signal. It is not pro level. string_low is the hero for seven beats and it fails on scale and shape. The thread is a fat three-ply rope, and its 1.75 loose turns round the shaft read, when enlarged, as a white clenched fist gripping a stick. So the pin reads as a lollipop or a little figure, and the whole set reads as a miniature. The span runs almost straight down the lens axis, so at f/8 it smears into a widening soft cone. It reads as a light beam or lightsaber shooting from the pin head, not as a taut thread to a second place, and the Oregon pin is only a grey blob. The upper 45% of the frame is dead black (33% of raw pixels are 0-3), with one unexplained defocused bright bar at the top left. There is no table edge, no wood and no map edge, so the frame shows no map on a table, only a ball on an endless grey sweep. In the amber variant the colour does not read as amber. The graded coil is (148,138,130) and the raw is (190,158,125); even the matte peaks at (205,168,128), which is beige, not the film's AMBER (1.0,0.5,0.14). The faint line on the paper cannot be seen, and the glowing coil and tail read as a beige rope. The sheet camera is a usable plate for the graphic: all four corners are in frame, nothing clips and the grain is clean. But it reads as a lit tablet or monitor on a black desk: one uniformly bright rectangle, the softboard margin reading as a bezel, and the fold lines reading as panel seams. Neither pin has a visible cold-white head; each is a 4 px dark tick with a bent wire. The thread reads as a dark line, which is its shadow. The spool, spare pins and pencil are invisible or a ghost disc in the black, so the dressing tells nothing. Technically clean (no fireflies or clipping), but the defocus beam is a visible artefact. Saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/map_table.critique1.json.

## fixes

- **priority:** 1
  
  **camera:** string_low
  
  #### problem
  
  The thread is rope-thick, and the coil of 1.75 fat loose turns round the Utah shaft reads, enlarged, as a white fist clenched round a stick; the pin reads as a lollipop or a small figure and the set as a miniature.
  
  #### fix
  
  In map_table_set, scale the thread so the whole 3-ply cord is about 0.9-1.0 mm across (PLY_R about 0.00022-0.00025, PLY_OFF to match). Rebuild the wrap as one tight turn hugging the shaft (WRAP_R = SHAFT_R + ply diameter, pitch about 1.2 mm), tied off with a single small half hitch. Cut the frayed tail to 10-15 mm, lying flat on the paper with a few stray fibres. Check enlarged that the coil is under about 1/3 of the head's width and no longer reads as fingers.
- **priority:** 1
  
  **camera:** string_low
  
  #### problem
  
  The span runs nearly along the lens axis, so its defocused far half is a widening soft cone that reads as a light beam from the pin head; the Oregon pin is a shapeless blob and the thread never reads as a line from one place to another.
  
  #### fix
  
  Swing the camera off the thread's line so the span crosses the frame diagonally: in _string_low use off about 0.14-0.18 (instead of 0.054) and back about 0.22, raise loc.z to PAPER_TOP + 0.05-0.06, and drop the lens to 60-65 mm. Focus at about one third of the way along the span (not at the Utah head) at f/5.6-8, so the Utah head stays crisp and the thread stays a thin line that softens evenly. Recheck that the Oregon pin's head reads as a round soft disc with its shaft, about 40-60 px across at 1280 wide.
- **priority:** 1
  
  **camera:** string_low (amber)
  
  #### problem
  
  The amber is not amber: the graded coil is (148,138,130), the matte peaks at a beige (205,168,128), the faint line on the paper cannot be seen, and the coil and tail glow as well as the span.
  
  #### fix
  
  In map_table_mats.cotton with glow > 0, drive Emission Color from AMBER (1.0, 0.50, 0.14) without mixing in the base colour, and raise the strength from 1.2 to about 4-6 on the span only. Use a separate non-glowing material on the coil and tail, or an attribute mask so only the span between the shafts emits. Raise the amber line light under the span from 0.008 W to about 0.04-0.06 W so a visible warm line about 2-4 mm wide sits on the paper. Check the matte: its brightest pixels should be about (255,160,40), with saturation above 0.75. Ask the lead to composite the matte after the grade, or make shoot.py's grade keep the hue inside the matte.
- **priority:** 2
  
  **camera:** string_low
  
  #### problem
  
  The top 45% is dead black (raw: 33% of pixels at 0-3) apart from a defocused bright horizontal bar at the top left that nothing explains; no wood, table edge or map edge shows, so nothing says 'a map on a table in a room'.
  
  #### fix
  
  Re-aim so the paper's far edge and 3-6 cm of the dark wood beyond it cross the upper third (aim.z down about 4 mm, or raise the camera as in the fix above). Shape the window as a readable slatted glow (three or four soft bars) or move it out of frame; never leave a lone smear. Add a very weak cold back-rim on the room (an area light about 2 m behind the table, 3-5 W, blue-grey) so the far wall and table edge grade to 8-15/255 instead of 2.
- **priority:** 2
  
  **camera:** sheet
  
  #### problem
  
  The pins have no visible cold-white heads (each is a 4 px dark tick with a bent wire), and the thread reads as a dark line (its shadow) rather than off-white cotton, so the plate does not deliver 'two pins and a thread'.
  
  #### fix
  
  Make HEAD radius about 5-6 mm (a real map pin), shift the sheet lamp's aim so both heads catch a specular highlight from the north-east, and raise the head's base colour value to about 0.85. Tighten the lens from 56 to about 62-65 mm while keeping all four corners in frame (crop the board margin, not the paper). Then the heads are about 8-10 px and read as white dots. Check that the thread's lit top is lighter than the paper next to it, raising its colour value or the key's elevation if not.
- **priority:** 2
  
  **camera:** sheet
  
  #### problem
  
  The sheet reads as a lit tablet or monitor: the paper is the only bright thing, it is evenly lit, the dark softboard margin reads as a bezel, and the vertical fold lines read as panel seams.
  
  #### fix
  
  Lower the sheet lamp (LAMP_MARKS['sheet'] head z from TOP+0.95 to about TOP+0.55, moved out to about 0.4 m off the sheet's north-east corner, energy about 120) so the pool falls off about 2 stops to the south-west corner and the folds take a raking light: mountain folds catch a lit edge, valley folds a soft shadow. Let the same pool spill onto 10-20 cm of wood grain past the north-east corner. Shrink the softboard to a 1-2 cm margin, or make it darker cork with a fibre texture and a slightly uneven edge, so it stops reading as a frame.
- **priority:** 3
  
  **camera:** sheet
  
  #### problem
  
  The dressing is invisible: the spool is a ghost disc in the black at the right edge, the spare pins and pencil cannot be seen, and the wood shows no grain, so nothing tells an investigator's table.
  
  #### fix
  
  Move the spool, two spare pins and pencil within about 15 cm of the sheet's lit east or south edge, where the pool spill reaches them. Lay the pencil at an angle, partly on the paper's margin, with a contact shadow. Give the table wood a visible grain and the board joints a value of about 20-35/255 in the graded frame. Keep them out of the paper's area so the map graphic is not obstructed.
- **priority:** 3
  
  **camera:** string_low
  
  #### problem
  
  The paper in the foreground is a smooth, featureless grey gradient, and a straight dark hairline shadow runs off the right edge at about y=570 with no caster in frame, reading as a second thread or a crack.
  
  #### fix
  
  Add paper tooth to page_map: a fine noise bump (scale about 400-800 per metre, strength 0.05-0.1) plus a fold ridge in the near field so the raking key picks out texture. Find the caster of the y≈570 line (the tail's or coil's shadow). Shorten that object or turn the tail so its shadow ends inside the frame.
