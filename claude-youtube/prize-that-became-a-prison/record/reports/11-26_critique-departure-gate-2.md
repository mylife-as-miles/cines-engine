# critique:departure_gate#2

*Helper report, 2026-11-26 18:20 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 4.5

**grounding_scale:** 5

**cast:** 5

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Not at fern level yet (mean about 5.4). The seated medium is the only frame that holds up. The perforated steel seats and the charcoal suitcase, with its contact shadow, its wheels and a pocket that reads, are the best things in the stage. The rest is let down by the view outside the glass. The airliner looks like a toy blimp. Its nose is a plain ellipsoid. The cockpit has rotated diamond side panes that read as a cartoon face with raised eyebrows. There is no nose gear, no doors, no panel lines and no radome seam. The engine nacelle seems to sit on the apron (window). In the window frame the floodlight cuts a hard cone across the nose (a visible streak from the bottom of the nose up to its right). The jet bridge is a flat billboard with vertical stripes. It has no tunnel volume, no rotunda, no drive wheels and no cab meeting a door. Its lit 'windows' look like square sticky notes. The apron is an empty, evenly grey floor with no markings, no ground vehicles and no taxiway edge lights. The night glass reflects nothing of the lit room, and that reflection is the strongest cue of a gate at night. In the wide, Dawn is about 3% of the frame height. Her 'pool of light' barely separates from the floor around it. The top quarter is a black ceiling with thin glowing slots that light nothing. 16% of the graded wide and 29% of the graded window crush to pure black, including the whole left third of the window frame. On the cast, Dawn's blouse reads as body paint over the sculpted torso. The 'dark trousers' are the same stone grey as the blouse, so the brief's wardrobe does not read. From behind (window), the bun hair reads as a baseball cap with a peak. The floor is large stone-like tiles, not carpet tiles. The brief asks for soft rows behind her in the seated shot, but they are sharp, and a flat grey seat slab is cut by the left edge of the frame. Technically the frames are clean: no fireflies, no clipping (raw p99 is 119/208/118), and the grain is light. The camera ideas are right for the film. The modelling and the dressing outside the glass are not.

## fixes

- **priority:** 1
  
  **camera:** window, wide
  
  #### problem
  
  The airliner reads as a toy: an ellipsoid nose, cartoon diamond side panes, no gear, no doors, no panel lines, and the nacelle resting on the apron.
  
  #### fix
  
  Rebuild the fuselage as a loft: a 3.9 m diameter barrel, then a 6 m drooped ogive nose with its tip at about 38% of the fuselage height (the belly curve fuller, the crown sweeping down). Make the cockpit band as six panes on a common straight sill line about 0.3 m above the nose midline. Two front windscreens as near-rectangles about 0.75 x 0.55 m; the side panes trapezoids raked back 15-25 deg, with tops descending, never rotated diamonds. Inset each pane 15 mm with a 10 mm bevel and use a near-black glossy glass (roughness 0.08). Add a radome seam ring 1.6 m back from the tip, an L1 door outline (1.9 x 1.1 m, 8 mm groove via bevel or a boolean groove) and a faint panel-line bump (Voronoi or brick texture, strength 0.05). Add a nose gear: strut 1.9 m, two 0.75 m wheels with dark rubber, the belly about 2.3 m above the apron at the nose. Hang each engine nacelle so its lowest point sits 0.7-0.9 m above the ground, on a pylon. Paint: base value 0.55, roughness 0.35, clearcoat 0.3, a slightly darker belly gradient.
- **priority:** 1
  
  **camera:** window
  
  **problem:** The floodlight on the nose shows a hard-edged cone and a streak; it looks like a CG spot, not apron flood masts.
  
  #### fix
  
  Replace the nose spot with 2-3 apron mast lights: area or spot lights 18-22 m high and 25-40 m away, spot_size 70-90 deg and spot_blend 0.9 or higher, so the falloff is soft and comes from above. Model one mast with a lamp-head cluster (the T pole already at top right can become it) so the light has a source. Keep the nose top-lit with a gentle gradient to a darker belly.
- **priority:** 2
  
  **camera:** window, wide
  
  #### problem
  
  The jet bridge is a flat corrugated billboard with no volume and no connection to the aircraft or the terminal; its lit squares read as sticky notes.
  
  #### fix
  
  Build the bridge as a 3 m wide x 3 m tall box tunnel in two telescoping sections. Add a cylindrical rotunda at the terminal end, a drive column with a two-wheel bogie under the outer section, and a cab with an accordion bellows (a 10-fold arc of beveled boxes) closing on the L1 door. Make the ribs real geometry: corrugation by displace or an array of 40 mm beveled ribs at a 0.3 m pitch. Swap the square windows for one thin horizontal glazing strip 0.5 m high with a dim warm interior emission (strength 0.5-1). Darken its value to sit below the fuselage.
- **priority:** 2
  
  **camera:** wide, window
  
  #### problem
  
  The night glass reflects nothing, and the apron is an empty uniform grey with no markings, vehicles or field lights, so the place under-reads.
  
  #### fix
  
  Give the window panes a glass that mixes about 6-10% reflection (Principled IOR 1.5, transmission 1, roughness 0.02, or a Fresnel-weighted mix) so the lit seat pool and ceiling fittings ghost faintly into the window. Kill the stray bright fitting cut at the top edge of the window frame. On the apron: a yellow lead-in line and stop bar (painted strip, value 0.35, sat 0.4 before the grade), roughness varying 0.3-0.7 so the floods streak on wet-look patches, a dark tug, a belt loader and 2-3 baggage carts as low-poly silhouettes near the engine, a row of blue taxiway edge lights (emission 3-5, spacing 30 m) receding to the runway, and a faint sodium horizon glow (gradient in the world shader near the horizon).
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  Dawn is tiny and her pool of light barely separates; the ceiling is a black void with slots that light nothing; 16% of the frame is crushed to black.
  
  #### fix
  
  Put a single downlight above her seat (area 0.6 x 0.6 m at z 3.0-3.2, power about 150-250 W, cool white) so a 1.5-2 m disc of floor and her row clearly out-reads everything else, by about 2 stops. Make the ceiling slot fittings light their surroundings: an emissive strip plus a weak area light pointing down (20-40 W each) and acoustic ceiling tiles (a 0.6 m grid, a 4 mm groove bevel) so the ceiling reads as a surface, not a void. Raise the floor fill only enough that the far seats and the floor keep detail, with the graded p1 above 4. Lens from about 28 mm to 35-40 mm, or move the camera 3-4 m closer and tilt down 3 deg, so Dawn is at least 8% of the frame height and the upper ceiling band shrinks.
- **priority:** 3
  
  **camera:** seated, window, wide
  
  #### problem
  
  The wardrobe does not read: the blouse is body paint over the sculpted torso, the 'dark trousers' are the same stone grey, and the bun reads as a baseball cap from behind.
  
  #### fix
  
  Keep people.dawn() but give it a value split. Tint the trousers dark (base value 0.10-0.15) and the blouse light stone (0.5-0.55), so trousers and blouse read apart in all three frames. If the garment is the tight elegantsuit shell, use female_casualsuit01's top or add a 1.03 scale / solidify-offset cloth layer so it hangs off the bust instead of moulding it. Add an ankle hem. Lower the hair bun to the nape and reduce its peak protrusion so the back silhouette is a head, not a cap. Interlace and curl the fingers (rigged.pose_figure fingers about 40-60 deg).
- **priority:** 3
  
  **camera:** seated
  
  #### problem
  
  The background rows are sharp despite the brief; a big bright seat slab is cut at the left edge; two flat white rectangles at top left pull the eye; the floor is stone tiles, not carpet.
  
  #### fix
  
  Enable depth of field: focus on Dawn's knees (about 3 m), f-stop 2.0-2.8, so the rear rows and wall go soft. Pan the camera 0.3-0.4 m right or rotate 4-6 deg so the near seat is not a cut grey slab, or let it fall off into shadow with a flag (a black plane blocking the overhead fitting toward it). Dim the two top-left panels to emission 0.2 or replace them with a dark blank display bezel. Replace the floor with carpet tiles: 0.5 m squares, alternate tiles rotated 90 deg with a ±4% value variation, a pile bump (noise scale 300-500, strength 0.15), roughness 0.95, value about 0.18.
- **priority:** 4
  
  **camera:** window
  
  **problem:** The left third is a pure-black void (a column and a cut seat), and 29% of the graded frame crushes to black.
  
  #### fix
  
  Either let the apron floods spill through the left glass onto the floor and a seat row there (a rim to readable dark grey, graded value 15-30), or reframe 0.5 m right so the left edge lands on a mullion with readable glass beyond. Lift the black point in the grade for this camera so the p1 sits around 3-5/255.
- **priority:** 5
  
  **camera:** all
  
  #### problem
  
  The interior structure (columns, podium, door surround) is plain and featureless and the dressing is thin for a real gate.
  
  #### fix
  
  Bevel all column and podium edges (0.01-0.02 m) and add a stainless kick plate and a slight wear roughness map on the podium front. Add restrained gate detail: a blank-glow gate number panel (no digits), floor-level power posts between the seat rows, a rope or retractable-belt stanchion pair at the podium (build in Python: 1 m post, 0.32 m base disc), a carpet-to-hard-floor transition strip at the door, and one bin. Nothing legible.
