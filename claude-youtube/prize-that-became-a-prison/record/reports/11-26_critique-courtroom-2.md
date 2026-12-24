# critique:courtroom#2

*Helper report, 2026-11-26 23:57 UTC*

## scores

**composition:** 6

**lighting:** 4

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 6

**story_read:** 7

**technical:** 6

**pro_level:** False

## verdict

The story reads and the restraint is right. The wide is the strongest frame: a symmetrical aisle, empty benches and one small grey figure in the dock in front of three empty chairs. The wide would almost cut into a fern film as it is. The set still lets it down in several places. (1) The lighting is flat institutional fill, not a lit island. The dock frame's raw 1st percentile is 69 and the bench frame's is 51, so nothing in those frames goes properly dark. The well, the bench and the backdrop all get the same even light. The promised pool of light on Dawn does not exist: the dock is lit no differently from the clerk's desk or the side tables. (2) There is a clear modelling artefact in all three cameras. Where the backdrop frame's verticals meet its header, the top corners show pure black squares (wide at about x485/787, y65; dock at x455, y25; bench at x905, y38). (3) The Tripo gallery benches are rustic church pews. They have blurry, fibrous plank textures and turned feet, which clash with the crisp, modern pale-wood dock and bench. In the wide, their ends are cut by the bottom corners of the frame. (4) The bench camera spends about 70% of the frame on one flat grey wall panel and the bottom 28% on a flat pale fascia slab. The empty chairs are left in a thin band, and the centre-to-wing step reads as a seam, not a lit return. (5) In the dock frame, Dawn's top reads as a casual T-shirt rather than prison clothing. Her one visible hand lies flat on a post knob, not palms-on-the-ledge. The 'f/2.8' background is nearly sharp. The clerk's dead grey monitor slab is the second-strongest shape in the frame and competes with her. (6) There is a stray diamond-shaped object on the upper-left wall between the windows in the wide. The aisle runner stops mid-aisle. The left judge's place has no microphone in the bench view, and no bench microphones read in the wide. The materials are clean and believable at a distance, but they have no wear. The judge chairs show Tripo crumple blotches. Noise and grain are fine, nothing clips, and there are no fireflies. This is competent previs, not yet a finished frame.

## fixes

- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  Pure black squares at both top corners of the backdrop frame, where the vertical pilasters meet the header. There is a gap, or open/flipped geometry, showing the void or a backface.
  
  #### fix
  
  In the backdrop-frame builder, lengthen the header box by one pilaster width on each side (header x-extent = panel width + 2*pilaster_w) so it overlaps the pilaster tops by the full section. Alternatively, add a corner block box (pilaster_w x pilaster_d x header_h) with the same pale-wood material at each corner. Run bmesh.ops.recalc_face_normals on both and make sure neither box has a dark/emission default material. Check from the bench camera at 960x540 --nocast.
- **priority:** 1
  
  **camera:** wide, dock
  
  #### problem
  
  There is no lit island: the well, the bench and the backdrop are evenly filled, and Dawn is not in the 'one pool of light'. The dock and bench frames have no deep shadow (raw p1 69 and 51).
  
  #### fix
  
  Cut the general ceiling-panel/fill area lights by about 60% (or delete the largest fill). Add one area light directly over the dock: about 2.8 m up, 1.0x1.0 m, spread about 35 deg, roughly 120-200 W at exposure -1.5, so the dock and Dawn sit about 1.5 stops above the bench fascia. Light the backdrop with a narrow wall-grazer at the cap line (an area light 3 m x 0.1 m, aimed up, about 40 W) so the panel falls off toward the ceiling. Bring in the high windows as cool area lights (4000 K equivalent, about 30 W each), throwing soft shafts through haze density about 0.012 onto the side walls. Target raw p1 below 25 in the dock and bench frames, with the side walls and pews still readable.
- **priority:** 2
  
  **camera:** bench
  
  #### problem
  
  About 70% of the frame is one flat grey panel and about 28% is a flat fascia slab. The chairs sit in a thin band, and the centre-to-wing return does not read.
  
  #### fix
  
  Move the camera about 1.2 m further left and 0.4 m lower (eye height 1.45 m), aim it about 30-35 deg off the bench axis, and switch to a 50-65 mm lens so the three chairs fill the middle third. Keep the recessed panel's lower edge just inside the top quarter. Give the wing return its own light: a 0.1 x 0.6 m vertical area light, about 15 W, just off the return face, or angle the cap grazer so the return face is 1 stop brighter than the fascia front. Put a microphone at the left judge's place too, mic base on the desk top 0.25 m to the right of each chair.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The gallery benches are rustic church pews with blurry, fibrous Tripo textures that clash with the modern pale wood. The near pew ends are cut at the bottom-left and bottom-right corners.
  
  #### fix
  
  Build the gallery benches in Python from the same wood() material as the dock: 2.0 m long, 0.45 m seat on 3 slats of 0.12 x 0.03 m, a back of 2 slats up to 0.88 m, 30 mm-thick end panels with a 6 mm bevel and a plain plinth, with no turned feet. Make the near rows about 15% darker in value so they frame the aisle. Then tilt the wide camera up about 1.5 deg, or move the first row back 0.6 m, so no bench end is cut by the bottom corners.
- **priority:** 3
  
  **camera:** dock
  
  #### problem
  
  The f/2.8 look is not there: the chairs and panel are nearly sharp. The clerk's monitor is a dead grey slab that competes with Dawn.
  
  #### fix
  
  Set cam.data.dof.use_dof = True, focus_object = Dawn's head bone or empty (focus about 1.7 m), aperture_fstop 2.0, lens 50 mm, so the chairs at about 6 m blur by roughly 8-12 px at 1280. Turn the monitor about 160 deg so only its dark back shows, or remove it. If it stays facing camera, give the screen a faint emission (strength 0.3, cool grey) with a 15 mm bezel at value 0.05. Shift the clerk's desk about 0.3 m right and 0.2 m back so the papers are not a hot spot near the frame's centre of weight.
- **priority:** 3
  
  **camera:** dock, wide
  
  #### problem
  
  Dawn's top reads as a casual T-shirt only slightly darker than the skin, not as prison clothing. In the wide, her shirt is mid-grey, not the 'dark-shirted figure'. Her visible hand lies flat on a post knob, not palms-on-the-ledge.
  
  #### fix
  
  Keep dawn_prison() but drop the garment tint to about 0.05-0.06 linear before FABRIC_VALUE, so the shirt is at least 2 stops below the skin in the graded frame. Repose with rigged.pose_figure: chest down about 8 deg, head down about 22 deg, both arms forward about 35 deg with elbows about 25 deg, wrists about 20 cm out from the body's centre, palms on the flat ledge (not the corner post), fingers curled 15 deg. Stand her about 8 cm behind the ledge. Check that both hands show from the dock camera and that neither forearm reads as coming out of her waist.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  There is a stray diamond-shaped object on the upper-left wall between the windows. The aisle runner ends abruptly halfway up the aisle.
  
  #### fix
  
  Find and delete the rotated object at about wall height 4 m between the two left windows. If it is meant as a speaker, rebuild it as a flush 0.25 x 0.35 x 0.12 m box aligned to the wall. Extend the runner from the back wall to the bar gates (one continuous strip, 1.0 m wide), or delete it.
- **priority:** 4
  
  **camera:** all
  
  #### problem
  
  The materials are clean CG. There is no wear on the fascias, dock base or floor. The Tripo judge chairs show crumple blotches. The floor is a flat dark grey.
  
  #### fix
  
  Add a 0.1 m dark skirting board (value 0.04, roughness 0.6) along the bench fascia, the dock plinth and the clerk's desk. Add a noise-driven roughness variation (0.45-0.65) and a faint darker kick band in the lowest 0.15 m of the fascias and the dock. Load the judge-chair props with val about 0.4 and rough_add 0.25 to kill the crumple highlights. Give the floor tiles a 3 mm grout groove and a roughness range of 0.35-0.55 so the dock light makes a soft sheen pool on the floor around the dock.
