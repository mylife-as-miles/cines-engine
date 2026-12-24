# critique:void_stage#1

*Helper report, 2026-11-26 23:51 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 4

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 3

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

Not pro level yet. The staging idea is right: the cell pull-back and the two bags alone in the pool are the right images for this film. The execution fails on the one thing a viewer sees first. Dawn's prison greys are broken. In dawn and dawn_high the stone body shows through female_casualsuit01 almost everywhere. Only a dark V at the neck, a dark band under the bust, a dark triangle at the crotch and the sleeve hems read as cloth, so she looks like a near-naked mannequin in a leotard, not a prisoner in flat charcoal. There is also a white speck at her mouth in both frames (teeth or tongue showing through) and a clawed hand at frame left. That alone takes cast to 3, and the Ch 07 beat ('the sentence') turns into something odd and slightly uncomfortable. The lighting is clean, with no clipping and true blacks. But the dawn and bags pools are lit evenly from centre to edge, with no hotspot and no texture, so the floor reads as a flat CG disc. In dawn the haze beam reads as a soft grey curtain with vertical edges, not light falling. cell_close is the best frame, but it is lit like an ordinary evenly lit room, not a box under one top spot. The Tripo bunk's steel rails look like crumpled tinfoil with chrome reflections. The floor's 'wear' is cloudy noise blotches. The barred patch on the floor has 4 panes and 3 thick bars, but the window it comes from has about 7 bars and a mesh. The 20 mm camera is tilted down, so the verticals lean. A big flat right wall fills about a fifth of the frame. In cell_far the box reads more as a lit doorway cut into a black wall than a small box floating in the void, because its outer walls merge with the black. Two pale crescents of spill sit on the void floor either side of it. bags is the strongest image and nearly there. The case and duffel overlap into one black mass, their lit tops are too faint to separate them, and the floor is featureless grey. Next to the reference Blender stills (the koi pond finale's material density, the cafe racer's crisp beveled metal), these frames are below the bar on materials and on the figure.

## fixes

- **priority:** 1
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  The prison suit is effectively inside the body. The stone skin pokes through female_casualsuit01 over the shoulders, chest, belly and both full legs. Only the V-neck, the bust band, the crotch and the sleeve hems show dark cloth, so Dawn reads as a nude mannequin in a leotard.
  
  #### fix
  
  In void_stage.dawn(), after people.dawn_prison() and after rigged.pose_figure(), confirm the garment object 'DawnPrison_female_casualsuit01' has the same Armature modifier and rig as the body and is evaluated after posing. Then hide the body under the garment. Use the MPFB delete/hide vertex group, or build one: for every body vertex within 0.02 m of the garment (BVHTree.find_nearest from the evaluated garment mesh), add it to a group 'under_suit' and add a MASK modifier (invert) on the body, keeping hands, neck, head and ankles. As a belt-and-braces step, add a Displace modifier on the garment (strength 0.004-0.006 m, direction NORMAL, mid_level 0) before Subdivision. Re-render and check that the trousers run to the ankles and the T-shirt covers the shoulders and belly, with no grey skin islands, from both dawn cameras.
- **priority:** 1
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  A bright white speck at the mouth in both frames (teeth, tongue or eye helper geometry showing through the stone face), and the frame-left hand bent at the wrist with clawed, splayed fingers.
  
  #### fix
  
  Hide or delete Dawn's teeth, tongue and eyebrow helper meshes (or give them the stone material at roughness 0.9 and specular 0). Lower POSE['fingers'] from 40 to about 15-18. Set the l_arm and r_arm elbow to about 8-10 so the hands hang just in front of the outer thigh with the wrists straight. Recheck the hand silhouettes in the dawn frame at 100 %.
- **priority:** 2
  
  **camera:** cell_close
  
  #### problem
  
  The Tripo bunk's steel rails and slats look like crumpled foil with mirror-chrome reflections, and the most foreground prop in the shot carries the wobble.
  
  #### fix
  
  In the bunk() finish, give every bunk material Metallic 0, Base Color painted institutional grey-green or off-white at value about 0.25-0.35, Roughness 0.55-0.65, Specular IOR Level 0.3, plus a fine noise bump (scale 300, strength 0.1) for paint orange-peel. Painted steel hides the facet wobble that chrome exaggerates. Better still, build the frame in Python (box/cyl with 4 mm bevels: 40 mm square posts, 25 mm tube rails, flat slat deck) and keep only the Tripo mattress and bedding.
- **priority:** 2
  
  **camera:** cell_close
  
  #### problem
  
  The barred light patch on the floor has 4 panes and 3 thick bars, but the window shows about 7 thin bars and a mesh. Its edges are razor sharp with no shaft through the haze, and the floor's 'wear' is mottled cloud noise.
  
  #### fix
  
  Cast the patch from the real window geometry. Put a sun (or a 0.3 m area light) outside the back wall behind the slot, angle about 35-45 degrees down toward the camera, and use the slot's actual bar objects as the occluders. Remove any separate gobo or fake patch. Give the sun an angle of about 1.5 degrees for a slight penumbra and raise cell haze locally (a 1x1x3 m haze box along the path, density 0.02) so a faint shaft links window and patch. Replace the floor noise with painted-concrete wear: a large-scale Voronoi/Musgrave mask driving traffic paths (lighter, rougher strips from door to bunk to toilet), scuffs as thin dark streaks, and roughness 0.6 rising to 0.8 in worn areas. Keep the base value even.
- **priority:** 2
  
  **camera:** cell_close
  
  #### problem
  
  The cell is lit like an ordinary evenly lit room (raw mean 98, walls uniformly mid grey) rather than a box under one hard top light in the void. The 20 mm camera is tilted down so the bunk posts and wall verticals lean, and the frame-right wall is a large flat grey slab.
  
  #### fix
  
  Lower the cell spot's blend from 0.45 to about 0.25 and remove any secondary fill or bounce. Let the walls fall from about 0.6 at floor level to about 0.1 at the top course, and let the window and patch be the brightest things after the floor. Aim exposure so the raw mean lands near 60-70. Level the camera (aim z equal to camera z, 1.4) and frame down with shift_y of about -0.12 to -0.18 so verticals stay vertical. Move the camera about 0.3 m left (x 0.55) or yaw 5 degrees left so the right wall takes no more than about 12 % of frame width. Optionally add a bunk-side detail on that wall (a steel shelf with a folded blanket and a plastic cup) so it is not an empty slab.
- **priority:** 3
  
  **camera:** cell_far
  
  #### problem
  
  Two pale crescents of spot spill lie on the void floor left and right of the box, and a lit strip sits in front of it. The box's outer walls merge with the black, so it reads as a lit doorway in a wall rather than a small box in the void.
  
  #### fix
  
  Shrink the cell spot's pool so the cone lands inside the walls (pool about 1.9-2.0 m, or move the lamp to fwd 0.0). Or give the void floor outside a radius of about 2.2 m around the cell a near-black value (0.01) so stray spill dies. Give the box a readable silhouette: let the spot graze the top edges of all three walls (a 2-3 cm bright line along each wall top), and add a very faint back-haze or a 0.5 % rim from a weak light far behind the box so its outer corners separate from the black. Keep the beam as is. Move the camera to x about 2.5 so less of the right wall's black outer face covers the interior.
- **priority:** 3
  
  **camera:** bags
  
  #### problem
  
  The case and duffel overlap into one black mass. Their lit tops and handles barely read, and the floor pool is a featureless grey disc.
  
  #### fix
  
  Open a gap: CASE to about (-0.32, 0.10, -58) and DUFFEL to about (0.30, -0.18, 17), so about 8-12 cm of lit floor shows between their silhouettes from the camera. Move the bags spot fwd from 0.55 to about 0.2 and raise its watts about 25 %, so the tops, the telescoping handle and the duffel's straps and zips catch a clear highlight (raw value about 0.35-0.45 on the tops) while the sides stay dark. Drop the camera to z about 0.55 so the bags rise against the black above the pool edge, which makes them the image's monuments.
- **priority:** 3
  
  **camera:** dawn, dawn_high, bags
  
  #### problem
  
  The pools are lit evenly to a perfect hard ellipse edge with no hotspot and no floor texture, so they read as a CG disc. In dawn the haze beam is a soft grey column with vertical edges, like a curtain behind her.
  
  #### fix
  
  Give the spots a falloff: spot_blend 0.25-0.3 and, through the light's node tree or an IES-like radial ramp, about 30 % brighter at centre than at the edge. Give the floor hardboard real texture: seams every 1.22 m with 2 mm dark grooves, slight per-board value variation (plus or minus 4 %), scuffs and tape residue marks at very low contrast, roughness 0.55-0.75. For the dawn beam, raise the lamp to about 9-10 m and narrow it so the cone tapers visibly above her head, and keep haze at 0.010 but limit it to a cylinder about 1.6 m in radius around the cone so the background behind her stays black rather than lit grey.
- **priority:** 4
  
  **camera:** dawn_high
  
  #### problem
  
  From high up the pose reads as stooping or about to sit: knees bent, hips back, shoulders hunched forward. The 'slightly bowed head' becomes a forward collapse of the whole figure.
  
  #### fix
  
  Set chest forward to 2-3 (from 6) and neck to 4 (from 8), and keep head down at about 18. Make sure both legs are straight (no knee flex from the rig defaults), with the weight on one leg and that knee locked. Check from dawn_high that the spine stays vertical and only the head tilts.
- **priority:** 4
  
  **camera:** cell_close
  
  **problem:** Set dressing is generic. Nothing says twelve years have passed.
  
  #### fix
  
  Add two or three restrained signs of long occupancy, all without text: a thin folded towel over the bunk rail, a plastic cup and a toothbrush on the basin unit's shelf, a small stack of plain-covered books or papers at the foot of the lower bunk, and a slightly sagging, creased blanket (a cloth-shaped or displaced plane, not a box). Keep them dark and low contrast so the window stays the lead.
