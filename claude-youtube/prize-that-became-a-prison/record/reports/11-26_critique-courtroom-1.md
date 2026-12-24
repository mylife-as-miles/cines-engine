# critique:courtroom#1

*Helper report, 2026-11-26 20:16 UTC*

## scores

**composition:** 6

**lighting:** 4.5

**materials:** 4.5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 3.5

**story_read:** 5.5

**technical:** 6

**pro_level:** False

## verdict

Not at the fern bar yet, mean about 5.1. The camera work is the strongest part. The wide is a near-symmetrical shot down the aisle to a small figure before the empty bench, and the dock shot has good depth at f/2.8 with the blank panel set over the presiding chair. Four things fail it. (1) Dawn reads as a nude mannequin. people.dawn_prison() tints the casual suit very dark grey (0.075), but in the raw and graded frames her torso and arms are the same pale stone as her skin. The only sign of the garment is a sleeve hem at the upper arm, so 'prison clothes' does not read at all. In the wide her elbows splay out and the pose reads as hands on hips, not palms on a ledge. Her head is barely bowed (17 degrees reads as a turn, not a bow). (2) The light has no island. The well, the bench, the walls and the floor sit at one even cool mid grey, and the floor under the dock is no brighter than the aisle. Dawn is a white figure against a pale-ash bench, so the figure merges with the ground behind her. The high windows are flat emissive rectangles with no mullion depth, no shafts and no patches of light on the floor or the opposite wall. At density 0.002 the haze does nothing. (3) The blank emblem panel reads as a switched-off TV: a lighter matt slab in a dark bronze bezel, picked out by its own spot. (4) Materials and the bench shot. At every distance the pale ash reads as cream-painted MDF or plastic with no visible grain, and on the bench fascia the board texture becomes fine, regular pinstripes that look corrugated. In the bench frame the fascia fills the lower 45% as a flat grey slab (a lesson the brief already lists), the chairs show only as headrest tops, a fourth microphone is cut at the right edge, and a dark slit at the centre-to-wing joint reads as a crack. Set dressing is restrained but looks unused rather than empty: bare counsel desks, a bare bench top, no clerk's station, and featureless upper walls. Technically the frames are clean, with no clipping (p99 about 155) and no fireflies. There is mild denoiser mottle in the dark side walls, and 6.6% of the wide sits at pure black in the foreground benches and upper corners.

## fixes

- **priority:** 1
  
  **camera:** all (dock, wide)
  
  #### problem
  
  Dawn's prison clothes do not render: torso and arms are the same pale stone as her skin, so she reads as a nude mannequin and the 'prison' beat is lost. Pale figure on pale-ash bench also kills figure/ground separation.
  
  #### fix
  
  In courtroom.py dawn(), after people.dawn_prison(), walk h.children_recursive and print each object's name and material for the casualsuit and body meshes. Something in the stage is overriding the garment (st.materials()/M.clear, a stone override, or the body mesh poking through the garment: check for a delete-under-clothes / mask modifier). Work around it inside the module: reassign a flat matt fabric material to the female_casualsuit01 mesh, base colour about (0.10, 0.105, 0.11), roughness 0.9, sheen 0.3, plus a fine weave bump (Noise scale 600, strength 0.05). Make sure the body's skin is hidden under the garment: enable the MakeHuman delete-group mask or add a Shrinkwrap/solidify offset of 3 mm on the garment. Verify in a --res 960x540 dock render that the suit reads clearly darker than her neck and hands (target garment luminance under half the skin's).
- **priority:** 1
  
  **camera:** wide, dock
  
  #### problem
  
  Arms: in the wide the elbows splay sideways and the pose reads as hands on hips; she stands a step back from the ledge, so the forearms fold. The head is barely bowed.
  
  #### fix
  
  Move DAWN forward so her body is 6-8 cm from the ledge's inner face (DAWN y = st.LEDGE[0] - 0.14 or so). Set HAND_X to 0.21-0.23. In solve_arm, add a pole target behind and below the elbow (about 0.25 m behind the shoulder, z = shoulder - 0.35) so the elbows drop and point back, not out. Check from the wide that each elbow stays within about 8 cm of the torso silhouette. POSE: head (30, -4), neck (10, 0), chest (8, 0), with the shoulders rolled forward about 5 degrees and fingers at 15 degrees of curl. A bowed head is the beat; it must read at 1280x720 in the wide.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  There is no lit island: the well, bench, walls and floor share one even mid grey; the 'one pool of light' on the dock is absent, and the windows motivate nothing.
  
  #### fix
  
  In the wide trims, set the well panels at y=-0.6 and y=1.4 to 0.25, except the one nearest the dock (x=0.0), which goes to 1.3. Add a soft spot straight down over the dock: spot('dock_pool', (0, DOCK[1], H-0.2), (0, DOCK[1], 0), energy about 900 W, COOL, size 32 deg, blend 0.6), so the floor under and around the dock is about 1.5 stops above the aisle at y=-3. Bench-row panels to 0.6. Raise the haze density to 0.008-0.012 and turn each window's light into a sun-like slanted spot or area (spread 25-35 deg) aimed down across the room, so each window throws a visible soft patch on the floor or the opposite wainscot, with faint shafts through the haze. Keep the gallery dark, but lift the side walls about 0.3 stop with the window spill so they do not crush to black in the grade.
- **priority:** 2
  
  **camera:** wide, dock, bench
  
  **problem:** The blank emblem panel reads as a switched-off TV or monitor: a lighter slab in a dark bezel with its own spot.
  
  #### fix
  
  In back_wall(), drop the bronze blank_frame pieces. Make the panel a recessed field: a 0.04 m deep niche in the smoked oak, with a raised pale-ash bolection moulding (bevel 0.01, segs 4) round it, and the field itself in smoked oak about 15% lighter than the boarding, or matt limestone (0.2, 0.2, 0.195) with roughness 0.85. Cut blank_wash to about 40 W and widen it to 50 deg, so it grazes the moulding rather than lighting a rectangle. A square at that size and height can stay, or try a 1.1 m disc (the usual emblem shape) with the same moulding.
- **priority:** 2
  
  **camera:** bench
  
  #### problem
  
  Composition: the fascia fills the lower 45% as a flat grey slab, the chairs show only as headrests, a fourth microphone is cut at the right edge, the top-right corner is dead, and the dark slit at the centre/wing joint reads as a crack.
  
  #### fix
  
  Raise the camera to about 1.15 m and pull it back to y ~ 1.6, lens 30, with the aim so the bench cap's line sits on the lower third. The chairs should show their backs down to the armrests, and the fascia take no more than 30% of the frame. Pan so the last microphone sits fully inside the frame, at least 60 px from the edge, or leaves it altogether. Where the centre section stands CENTRE_OUT proud, model a lit return end panel (the same ash, bevel 0.006) and continue the cap round the corner, so the joint reads as a step, not a gap. Fascia falloff: keep the light row above at full and add a dark floor (or drop the well's floor bounce), so the fascia goes from bright under the cap to about 1.5 stops darker at the dais nosing.
- **priority:** 2
  
  **camera:** all
  
  #### problem
  
  Pale ash reads as cream-painted MDF or plastic: no visible grain in the wide, and on the fascia the board texture is a regular fine pinstripe that looks corrugated.
  
  #### fix
  
  In courtroom_mats.py, rebuild the ash: a Wave texture (bands, distortion 6-9, detail 4) on stretched object coordinates (scale 1 across the grain, 40 along it), mixed with a low-frequency Noise for figure. The grain should show as irregular 2-8 mm streaks at 15-25% contrast. Give each board its own value (±6%) and hue (±0.01) through Object Info random or per-board attribute, so the planks separate. Roughness 0.45-0.6 with a grain-driven variation of ±0.1, and a bump of 0.02 from the grain. Remove the regular stripe texture that makes the pinstriping. Warm the base slightly (0.62, 0.55, 0.45 before grade), so the ash reads as wood after the cool grade, not grey plastic.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Set dressing is restrained but looks unused rather than emptied: bare counsel desks and bench top, no clerk's station, featureless upper side walls and front wall.
  
  #### fix
  
  Add a clerk's desk on the floor at the foot of the bench's centre (1.6 x 0.7 x 0.76 m, ash, bevel 0.008), with a closed laptop (laptop prop, 0.33) and a blank monitor glowing faintly (emission 0.4, bezel darker, a 5 W area in front of it). On each counsel desk put 1-2 closed file-folders (0.34) and a water glass. On the bench, one closed folder in front of the presiding chair. Fit the upper side walls with vertical acoustic boarding or a 0.12 m cornice, and add a wall vent grille and two small speaker boxes near the bulkhead. Keep the public benches empty. No text anywhere.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The windows are flat pale rectangles with no reveal, mullions or depth, and they are the brightest elements at the frame edges, pulling the eye off Dawn.
  
  #### fix
  
  Give each window a 0.25 m deep reveal with lit jambs, a central mullion and a transom (frame material, 0.04 m sections, bevel 0.004), and a frosted glass with a slight vertical gradient. Drop the glass emission so each window sits about 0.5 stop under the ceiling panels. Optionally tilt the wide 1-2 deg down, or trim the top 4% of frame, so the bright ceiling panels are not near the top edge.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The floor is a flat cool grey with no contact darkening under the benches, the bar or the dock plinth, so the props sit on it rather than in it.
  
  #### fix
  
  Give the floor a subtle tile grid (600 mm, a 2 mm groove via Brick texture bump 0.02) and roughness variation from 0.35 to 0.55. Add a 0.6 m-wide charcoal carpet runner up the aisle to the bar, and an AO-driven darkening (AO node distance 0.3, mixed at 40% into base colour) so the bench feet, the bar plinth and the dock base pick up contact shadow.
- **priority:** 4
  
  **camera:** wide, bench
  
  **problem:** Denoiser mottle shows in the dark side walls and corners; the wide crushes 6.6% to pure black.
  
  #### fix
  
  Render the finals at --spp 128 for the wide (or raise sample_clamp_indirect to 10 with adaptive threshold 0.01). With the window spill from fix 3, check that the pixels under 5/255 in the graded wide fall below 2%, except in the very nearest bench backs.
