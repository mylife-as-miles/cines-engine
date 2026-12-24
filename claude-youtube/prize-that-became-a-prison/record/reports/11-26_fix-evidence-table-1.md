# fix:evidence_table#1

*Helper report, 2026-11-26 20:44 UTC*

## cameras

- **name:** overhead
  
  #### beat
  
  Spread (Ch 00-02, 06-11): the whole investigation from straight above. The lamp reaches in from the left as a readable shape (base, arm, rim-lit shade); its pool falls on the open folder, two cockled sheets with lifted corners, boarding passes and the passport. Around it are three glossy blank prints in three tones, the letter and pen, the envelope, the case-folder stack (now fully inside the frame with dark wood above it), the mug, and the rolled receipt on bare wood at the pool's right edge. A mug ring is visible on the wood in the pool.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_overhead.png
- **name:** push
  
  #### beat
  
  Spread, low slow push across the table: sheet_a's lifted corner is sharp at f/2.2, the spread goes soft, and the whole desk lamp stands beyond (base, arm, rim-lit shade in three-quarter view) with a faint cone in the haze. The foreground is dark wood with the highlighter; the letter, envelope and receipt are hidden for this set-up.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_push_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_push.png
- **name:** laptop
  
  #### beat
  
  Ch 02, the email, at night: the laptop's blank screen glows inside a darker bezel and spills cool light onto the keys and table. The passport (navy, cream page edge and sprung cover visible) lies across the two boarding passes on bare wood in front of it, with the mug and case stack at left under the turned-down lamp and dark wood in the foreground. The documents are put away for this beat.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_laptop_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_laptop.png
- **name:** purses
  
  #### beat
  
  Ch 04/05, the purses with the receipt: burgundy shoulder bag, black satchel and cognac tote (maker's plate removed) stand in a soft-edged pool from an off-frame lamp at left. In front of the tote lies a rolled thermal receipt, its curl at the lamp end.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_purses_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_purses.png
- **name:** passport
  
  #### beat
  
  Controlled close-up (Ch 01-02): the plain navy passport, its front cover sprung 2.5 degrees with the cream page edge showing along the near edge, lying across the boarding passes on the manila folder. The passes behind fall under it (lamp cheated to the front left plus a graduated net).
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_passport_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_passport.png

## changes

Files: scenes/stages/evidence_table.py, evidence_table_mats.py and evidence_table_paper.py. Scratch probe scripts are in $WORK/et2/. Renders: 12 total (5 + 2 previews, 5 finals); framing was checked with build-only projections in between.

P1 lamp:
- lamp() now treats the generated material as painted enamel: Metallic is MINIMUM 0.12, roughness is about 0.35 (map x0.2 + 0.26), and the paint is dark grey (texture value x0.26, about 0.06 average).
- Added a lamp-only rim light: area 0.3 m, 2.2 W, warm, above and behind the head, light-linked through a receiver collection holding only the lamp meshes.
- Added cone_haze(): a 0.6 x 0.62 x 0.44 m box in the lamp's own frame at density 0.035, with an ellipsoid smoothstep falloff so no box edge shows. It moves with the lamp.
- Spot is now set per beat (SPOT dict): 75 degrees with blend 0.55 for the spread and Ch 02, 90 degrees for Ch 04.
- PUSH: camera at TOP+0.10, aim z TOP+0.12, 28 mm lens. The letter and envelope are hidden. fx_push is computed on sheet_a's 13 mm lifted corner. The lamp is cheated 20 degrees off the lens for this camera only (a new per-camera `lamp` key), because facing the lens it still read as an orb. Base, arm, shade and cone now show.

P1 paper:
- paper(): warmer base (0.74, 0.71, 0.64), a +-3% scale-6 tone drift, a chained fibre bump (Noise 900, detail 8, strength 0.03, distance 0.2 mm) and translucency 0.08 (a Translucent BSDF mixed under the Principled).
- Sheets: waves 3 and 3.5 mm. One corner lifted per sheet (sheet_a 13 mm at the corner nearest the push camera, sheet_b 10 mm). sheet_b is offset 26 x 24 mm and turned 6.5 degrees from sheet_a.
- Boarding card: (0.66, 0.66, 0.63), roughness 0.75, plus a fibre bump and translucency. Stubs are hinged on the perforation (pass_2 lifted 9 mm with a twist). The passport moved 2 cm so it no longer rests on that stub.

P2 prints:
- Three materials: mid 0.12 with a 35% gradient, near-black 0.03, cool 0.072/0.076/0.08.
- Coat 0.7 on the image and 0.45 on the border, coat roughness 0.12 plus fingerprints, base roughness 0.35, border 5 mm, a 0.6 mm darker paper edge, photo_2 curl 3 mm.
- The stray line with a dot was photo_2 creasing over photo_1's corner. Prints are now stiff (60 smoothing passes), so they ramp over an edge and the line is gone.

P2 purses:
- Shoulder bag sat 0.8 / val 0.55. Tote hue 0.52 / sat 1.25; graded tote face is about (93, 71, 40), so R > G > B.
- Bags sit 1 mm into the table.
- The maker's mark is modelled geometry (1-1.5 mm bumps on a 5 mm mesh), not texture. I widened the retouch box and added flatten_patch(), which relaxes the 110 vertices round the plate along their normals. The mark is gone.
- Lamp: the suggested mark (-0.62, -0.30, -60) put the lamp head inside the left frame edge (I projected the lamp mesh to check). I used (-0.84, -0.38, -70) at level 2.2 with a 90 degree cone (a 75 degree cone misses the tote) and exposure -1.0.

P2 receipt: rebuilt as an 80 x 240 mm strip, 0.06 mm thick, 80 x 170 segments, built from an integrated curvature profile:
- a tightening roll of 200 degrees over the last 70 mm (36 mm tall);
- a 2.8 mm cross cup and the flat end lifting slightly;
- a 1 mm zig-zag torn end.
Thermal material: 0.62 slightly cool, roughness 0.55, translucency 0.15. Placement:
- Overhead: on bare wood at (0.6, -0.035) lying across the light. The suggested (0.42, -0.02) overlapped photo_2 and the letter.
- Purses: in the falloff in front of the tote. Its flat part is about 0.2 stop under the tote face.

P3 overhead:
- Camera and aim x moved to +0.03 and height to 3.6 m.
- The stack is now 0.30 m, half height, at y 0.29, about 30 px inside the top edge. At y 0.33 it would still have been cut.
- room_bounce is set per beat (BOUNCE dict): 2.0 for the spread (1.6 crushed the wood beyond the pool), 2.4 for Ch 02 and Ch 04. Exposure -1.3.

P3 passport:
- Cover is a flat navy (0.025, 0.035, 0.07) with no albedo noise, Voronoi 1500 grain bump at 0.35, coat 0.2 / roughness 0.45. The suggested coat 0.3 / roughness 0.3 mirrored the lamp across the whole cover as a grey sheen in preview.
- Front cover hinged and sprung 2.5 degrees (5.4 mm at the fore-edge), with a cream endpaper lining. Page block is 3.5 mm, cream (0.7, 0.66, 0.58), inset 1.5 mm, with striations.
- For this insert the lamp is cheated to the front left (-0.61, -0.32, -55), so the sheen leaves the lens and the page edge faces the light.
- A graduated shadow-only net (60%) is placed for that lamp. The aim is panned 3.5 cm and the envelope is hidden.

P4 laptop:
- Screen spill is now 2.6 W, panel-sized, 2 cm in front of the screen, no shadow casting. Exposure -1.3, f/4.
- Ch 02 now hides the folder, letter, envelope and highlighter. New passes_c2 and passport_c2 lie on bare wood in front of the laptop, dropped onto the table only.

P5 wood: added stretched streaks (Noise 4 x 400, roughness +-0.08) and a darker, rougher forearm band 0.5-4 cm in from the front edge. One mug ring moved to (-0.22, -0.235); it shows in OVERHEAD and PURSES.

Also added: three dark plaster walls (room()). Generic support: per-camera `show`, `lamp` and CAMERA_ONLY groups.

## weaknesses

- Large areas are still crushed black. Graded pixels below 4/255: overhead 45% (was 40.7%), push 51% (was 45%), laptop 38% (was 41%), purses 32% (was 38%). The three plaster walls I added get far too little light to read, so the black room stays a void in PUSH and LAPTOP. Making them read would need a deliberate wall wash, which I judged against the brief's lit-island rule.
- OVERHEAD: the lamp now reads as a lamp (lit base, arm, rim on the shade), but the shade's body is still a dark cone. The receipt sits in deep falloff, so its roll reads only weakly as a tube in plan.
- PUSH: the reflector is still near white, though it no longer clips in the graded frame (0.02% at the bulb in the raw). The lamp is turned 20 degrees off the lens for this camera only, which is a continuity cheat against the overhead. The cone shows only faintly in the haze.
- PURSES: the receipt's curl highlight sits about 0.7 stop above the tote's lit face, while its flat part is about 0.2 stop under it. White thermal paper and cognac leather in the same pool cannot meet 'one stop under' without putting the receipt in shadow. The shoulder bag on the left is the dimmest because the lamp is turned toward the tote. The tote leans slightly mustard-cognac after the grade.
- PASSPORT: the cover reads navy now, but the leatherette grain is not resolved at 1280 px. The sprung-cover wedge is subtle, and the passes are still brighter than the navy cover. The net plus the lamp cheat dim their top, but white card versus navy cannot fall below the cover. The lamp is cheated for this insert too.
- LAPTOP: the table's back edge does not catch a line. The screen faces away from it, and I did not add a kicker light just for it.
- Not done: the 3-4 mm front-edge table bevel. The front edge is below the PURSES frame (checked by projection), so it could not catch a highlight there. The plank bevel is unchanged at 2.8 mm.
- Smaller deviations from the review: sheet waves at the low end (3-3.5 mm), the passport opened 2.5 degrees rather than 3-4, and overhead room_bounce at 2.0 rather than 1.6. Paper fibre detail is mostly sub-pixel at these camera distances. The paper now reads through cockle shading, lifted corners and edge shadows, not texture.

## helper_issues

- setkit.render sets max_bounces to 6 after this stage's render hook sets 8, so the stage's value is overridden. This was already the case and is harmless; noir-kit was left untouched.
- Light linking (Object.light_linking.receiver_collection) works in this Blender 5.3 build. lamp() falls back to a weaker rim if it is ever missing.
- shoot.py's `all` mode (one build, five frames) was used for r1 and the finals, which kept the build cost down. The render lock waits were 8-21 minutes per batch.
- Memory: I read the no-on-screen-labels note; it matches the brief's no-text rule and changed nothing here. Nothing new from this run is worth saving.
