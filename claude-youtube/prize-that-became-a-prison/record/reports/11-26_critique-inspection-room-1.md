# critique:inspection_room#1

*Helper report, 2026-11-26 15:15 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 4

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

The look is right, and the empty and two_shot frames come close: a lit island in a dark institutional room, the door light line, haze, believable bench construction. It is not fern level yet. Five craft failures give away the CG. (1) The props read at the wrong values. The "charcoal" suitcase is light grey, near white in the raw tag frame. The "black" extra bag is mid grey. The cognac tote grades to salmon pink. So the bags never read as Dawn's dark luggage with one warm prize. (2) The overhead bench top clips: about 4.9% of raw pixels are 250 or above. It is a flat white lightbox with no steel, no thickness and no contact shading, so the bags look like stickers on paper. (3) The cast reads as mannequins in a shop window, not people in a scene. The two officers are near clones in face, suit, height and stance, standing side by side. In the wide, the questioning officer's gesture is hidden behind the suitcase, so the 'Are these your bags?' beat has no action. Dawn's and the officer's hands are splayed claws, and Dawn's knit pinstripe dress shimmers. (4) The tag close-up is the weakest frame. The tag is blown to white, not manila. The twine is a smooth white plastic cord. The case fabric is lumpy grey clay with no weave. The Tripo zip pulls are mangled chrome blobs that are nearly in focus. The officer "beyond" is an unreadable grey smear. (5) Framing errors. In the wide, Dawn's shoes are cut by the bottom edge, the scanner's top edge runs tangent behind the officers' necks, and the lower-left corner is crushed (4.3% of raw pixels are under 5). In the overhead, Dawn's head is cut by the bottom edge and a pale object pokes in at the top centre. In the two_shot, a hot troffer is cut by the top-right corner while the "glowing" scanner monitor reads as dead grey. The block walls are mottled rather than textured, which looks like denoiser mush at 64 spp. The empty frame is the best and nearly sits in the film, but the gap where the tote was does not read.

## fixes

- **priority:** 1
  
  **camera:** all (wide, two_shot, empty, tag, overhead)
  
  #### problem
  
  Bag values are wrong. The charcoal suitcase renders light grey (near white in the raw tag frame). The black extra bag renders mid grey. The cognac tote grades to salmon pink. Nothing reads as Dawn's dark luggage with one warm prize.
  
  #### fix
  
  In inspection_room.py PROPS: dawn-suitcase -> dict(sat=0.6, val=0.38, rough_add=0.15); extra-bag-closed and extra-bag-open -> val 0.35 -> 0.16, keep rough_add 0.3; handbag-tote -> hue shifted toward orange (hue about +0.03 to +0.05 if props.load hue is an offset; target base colour about (0.32, 0.15, 0.06) linear), sat 1.0, val 0.7, so that after the film grade it reads tan or cognac, not pink. Check on the graded frame that the suitcase's front panel sits at about 25-35% luminance under the troffer and the tote is the only warm hue.
- **priority:** 1
  
  **camera:** overhead
  
  #### problem
  
  The bench top clips (about 4.9% of raw pixels at 250 or above). It reads as a white lightbox with no brushed steel, no edge thickness and no contact shading, and the bags look like stickers.
  
  #### fix
  
  Set the overhead's exposure from -2.6 to about -3.4. In inspection_room_set.materials() lower the 'bench steel' brushed_steel rgb from (0.66, 0.67, 0.69) to about (0.48, 0.49, 0.5), roughness 0.33 -> 0.26, and raise smudge 0.1 -> 0.25 so fingerprint and wipe patches break up the top. The straight-down view sees the troffer's reflection in the top, so either shift the camera about 0.25 m off the troffer axis in X with aim unchanged, or make the top's anisotropic streaks stronger (aniso 0.5 -> 0.8) so the hot spot becomes a streak. Target: bench top peak at about 85-90% (about 220/255), with visible ambient-occlusion darkening under every bag (the _ao node at distance about 0.05).
- **priority:** 2
  
  **camera:** wide, two_shot
  
  #### problem
  
  The officers are near clones (same face, suit, cap and stance, shoulder to shoulder). In the wide, the questioning officer's gesture is hidden behind the suitcase, so the question beat has no visible action. Hands are splayed claws.
  
  #### fix
  
  Make the two officers different. Build OfficerB with height_cm 171, age 0.7, and a different MakeHuman face/weight if castkit.person exposes one; tint his suit a touch lighter (0.24, 0.28, 0.36). Move OFFICER_B to about (-1.05, 1.15) so he stands a step back by the scanner belt with hands clasped behind (r_arm/l_arm about (-20, 10, 40)) or arms folded, not a second sentry beside A. Move OFFICER_A to about (-0.2, 0.62), so that in the wide his open hand shows to the left of the suitcase and over the tote. Pose him with head (16, 8) looking down at the bags, l_arm (45, 18, 35), fingers 40-45 so the hand is relaxed and cupped, not a flat splay. Dawn: replace fingers 32 with clasp(d) at defaults, or fingers 15-18, so her hands are loosely closed.
- **priority:** 2
  
  **camera:** tag
  
  #### problem
  
  The close-up fails on materials. The tag is blown white, not manila. The twine is a smooth white cord. The case top is lumpy grey clay with no fabric weave. The Tripo zip pulls are mangled chrome blobs that are nearly in focus. The officer beyond is an unreadable grey smear. The frame is flat, with no key direction.
  
  #### fix
  
  (a) mats.paper 'manila tag' rgb (0.58, 0.46, 0.28) -> (0.34, 0.24, 0.12), roughness 0.85, add a 1-2 mm fibre bump (noise scale about 400, strength 0.05); tag_ring about (0.4, 0.3, 0.16). (b) Twine: curve bevel_depth to about 0.0009, resolution 3, rgb (0.26, 0.21, 0.14), roughness 0.9, add a twist bump (wave texture along the curve, scale about 300, strength 0.3) so it reads as hairy jute, not nylon. (c) The suitcase's own material: add a fabric weave bump (a brick or wave texture at about 1.2 mm period on object coords, strength 0.15) and the val fix from priority 1. (d) Camera tag: fstop 3.2 -> 1.8, focus on the tag hole, and nudge loc forward about 4 cm and down about 3 cm so the zip pulls fill the bottom 15% as pure bokeh. Hide or replace the two foreground zip-pull meshes with clean Python-built pulls (a 22 x 9 x 2 mm bevelled box plus a ring) if the Tripo ones stay readable. (e) Re-aim so officer A's dark torso and pale hand sit between the trolley tubes as a readable silhouette (move the camera about 8 cm in +X and check the frame). (f) Add one low grazing motivated light: a 0.3 x 0.05 m area light at troffer-edge height, angled about 25 deg to the case top, about 30% of the troffer energy, to rake the weave and give the tag a cast shadow.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  Framing errors. Dawn's shoes are cut by the bottom edge. The scanner's top edge runs tangent through the officers' necks. The lower-left corner crushes to black (4.3% of raw pixels under 5). The bench island and cast sit low and left, with dead wall above.
  
  #### fix
  
  Pull the camera back and up a little: loc (2.25, -1.95, 2.2) -> about (2.55, -2.3, 2.35), aim z 0.9 -> 0.75, lens 22 -> 20, so Dawn's feet clear the bottom by about 5% of frame height. Move SCANNER from (-0.80, 1.98) to about (-1.25, 2.05), or drop the camera about 0.15 m, so the scanner top no longer lines up with the heads; it should sit either clearly below their shoulders or clearly beside them. Raise floor fill so the near floor stays readable: door_gap_light 2.2 -> 4, and add a very weak 1 x 1 m bounce area light under the bench pointing up (about 3-5 W, cool) to lift the floor near the bench to about 6-10% luminance.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  The frame edges cut people and objects. Dawn's head is cut by the bottom edge, and a pale object (a third hand or fixture) pokes in at the top centre. The floor tiles are a perfect, unworn grid.
  
  #### fix
  
  Move the camera to about (0.05, 0.05, 5.3) with lens 35 -> 32, or shift aim Y by -0.08, so Dawn's whole head and shoulders sit inside the bottom 15%. Find and hide the object at the top centre (probably a figure's hand or a cable end at y about 1.6). In vinyl_floor add a per-tile value jitter of plus or minus 12% (a cell-id hash into a colour ramp), 2-3 scuff and wheel-mark streaks with a noise mask (roughness up 0.15, value down 8%), and darker grime along the bench footprint.
- **priority:** 3
  
  **camera:** two_shot
  
  #### problem
  
  A hot troffer is cut by the top-right corner and pulls the eye. The scanner monitor that should glow blank reads as dead grey. The bench top is a dull dark slab with no steel reading.
  
  #### fix
  
  Either dim that troffer (k about 0.25) to fit the brief's 'dim scanner troffer', or lower the aim z 1.32 -> 1.22 so its lens is out of frame. Scanner screen glow strength 1.6 -> about 5 with colour (0.6, 0.78, 0.95), so it reads as a lit blank panel after the -2 exposure. For the bench edge facing the camera, give the bench_edge_f box a 4 mm bevel with 3 segments, so it catches a bright specular line from the troffer, and drop the steel roughness to about 0.24 so the top picks up a soft sheen from the door glass.
- **priority:** 3
  
  **camera:** wide, two_shot, empty
  
  #### problem
  
  The block walls read as low-frequency mottling, like denoiser mush, not painted block. The haze adds speckle to the dark wall in the two_shot.
  
  #### fix
  
  In mats.block_wall drop the large-scale noise amplitude by about half. Make the block coursing legible: mortar joints at 0.2 m x 0.4 m with a 6 mm groove, bump strength about 0.4, joints about 15% darker. Render finals at spp 128 with the denoiser on, or raise the haze density only if the speckle clears; at 0.004 with 64 spp it adds blotch without adding depth.
- **priority:** 4
  
  **camera:** wide, two_shot
  
  #### problem
  
  Dawn's knit pinstripe dress (female_elegantsuit01 texture) shimmers at wide sizes and reads as a sweater dress, not a travelling outfit. Her hands hang in a stiff spread pose.
  
  #### fix
  
  In dawn(), after castkit.dress, replace the dress material's base-colour texture link with a flat colour (0.18, 0.17, 0.16), roughness 0.75 and a faint cloth noise bump, or tint toward a darker jacket colour, so there are no fine stripes. Pose her with a small weight shift (chest (5, 4)) and clasp() or fingers about 15.
- **priority:** 4
  
  **camera:** empty
  
  **problem:** The gap where the tote stood does not read; it is just two bags. The frame is otherwise the strongest.
  
  #### fix
  
  Reframe so the empty tote spot (0.0, -0.23, TOP) sits near the optical centre of the lit top: aim (-0.25, 0.3, 0.95) -> about (-0.05, 0.0, 0.92), and keep the suitcase in the right third. Optionally leave a very faint lighter dust-free rectangle on the steel where the tote stood (a decal mask in the steel's smudge texture: 0.3 x 0.14 m, roughness about 0.04 lower) as a restrained 'something was here'.
