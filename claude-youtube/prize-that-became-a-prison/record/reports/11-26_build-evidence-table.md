# build:evidence_table

*Helper report, 2026-11-26 16:08 UTC*

## cameras

- **name:** overhead
  
  #### beat
  
  spread (the documents establishing shot used across Ch 00-02 and Ch 07-11): straight down with a long lens (85 mm from 3.3 m, a flat plan). The lamp's pool falls across an open manila folder holding two document sheets, a paper clip, two boarding passes and the navy passport. Around it: three white-bordered prints, an opened tri-fold letter with a pen, a sealed envelope, a curled receipt, a highlighter, a mug and the stack of case folders. The spread falls off into dark wood.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_overhead.png
- **name:** push
  
  #### beat
  
  spread (mood and transition shot into the documents): 7 cm above the table at its front right, looking across toward the lamp. f/2.2, focused on the near edge of the top sheet in the pool. The passport and boarding passes sit on the folder, the stack and mug are mid-ground right, the opened letter and pen are a soft foreground, and the lamp's glowing reflector and bulb are upper left. The receipt is hidden for this camera (it sat 16 cm from the lens).
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_push_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_push.png
- **name:** laptop
  
  #### beat
  
  Ch 02, the email: night, the lamp turned down to half. The laptop is open at the back of the table, its blank screen glowing inside the bezel (ready for the recreated email) and lighting its own keyboard. The passport lies on the documents in the soft foreground, the case-folder stack is left, the mug is beside the laptop. Focus is on the screen.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_laptop_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_laptop.png
- **name:** purses
  
  #### beat
  
  Ch 04 (and Ch 05): the three handbags in a row on the dark table: burgundy shoulder bag, black satchel with its clasp to camera, cognac tote. They are lit from the front-left by the lamp, which is moved to a mark out of frame for this beat. The thermal receipt curls in the pool in front of them, in focus at f/4.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_purses_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_purses.png
- **name:** passport
  
  #### beat
  
  Ch 02, the passport and the tickets: a controlled close-up (70 mm, f/2.8) on the plain navy passport lying across the two blank boarding passes on the folder. The page block shows under the cover, which springs open slightly at the fore-edge, and the perforated stubs lift. The lamp's light comes from behind left.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_passport_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/evidence_table/final_passport.png

## changes

New stage, written only to my own files:
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/evidence_table.py: cameras, beats, table, lamp, laptop, bags, layout and a render hook copied in pattern from inspection_room.
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/evidence_table_paper.py: paper and small-prop geometry.
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/evidence_table_mats.py: materials; the node helpers are copied from inspection_room_mats.

What I built:
- **Room and table:** a black room with a dark floor and no walls. A 2.2 x 1.05 m table: four flat-sawn boards with hairline joints and rounded arrises, plus an apron and legs. The worn-wood shader has growth rings round a pith (cathedral figure), a different tone per board, pores, two families of scratches, dents, worn patches along the front edge, pale sanded edges, grime in the joints and three old mug rings.
- **Lamp (the only light):** the desk-lamp prop. A ray probe of its shade found the bulb position and the reflector axis (47 deg down). The shade's inner faces are re-materialled as pale enamel, with an emissive bulb inside. The cone is a spot along the axis (96 deg, soft edge), plus a small sphere light for rim spill and the glow inside the shade. A very weak, diffuse-only ceiling bounce of the lamp's own light (about 2 % of the pool) keeps the table beyond the pool dark but readable. Haze sits over the table at 0.013.
- **Paper props, all faces blank:** each is a grid dropped by rays onto the table and everything already placed. The support is smoothed so stiff paper ramps over edges instead of following them, then a rest shape is added (curl, waves, folds, puff) and a Solidify gives real thickness.
  - An open top-tab manila folder with a raised fold and a cut tab.
  - Two A4 sheets with lifted corners and a wire paper clip.
  - A tri-fold letter opened out, with creases.
  - Three lustre prints: 6x4 and 5x7, white borders, an even grey image area for compositing, fingerprints in the gloss.
  - Two 203 x 82 mm boarding passes with a perforated stub.
  - Thermal receipts: a saw-tooth torn edge and a rolled curl.
  - A sealed C5 envelope: puffed body, bottom flap seams and a sealed top flap.
- **Solid props:** a 125 x 88 x 5 mm passport with grained navy board covers wrapped round a rounded spine, a page block and a slightly sprung cover; no crest or text. It and the pen and highlighter settle rigidly by searching for the tilt that rests lowest on what is under them. Also a plain capped pen, a highlighter, and a lathe-turned stoneware mug with an unglazed foot, coffee and a handle.
- **Generated props:** file-folders (stack flattened to 62 %), laptop and the three handbags, graded as in the inspection room.
- **Laptop screen:** rays found that the lid has a raised bezel 5-7 mm proud with a recessed display. A blank glowing panel (with backlight falloff) is fitted 3 mm inside that recess, with a weak area light in front so it spills onto the keyboard.
- **Tote badge removed:** the tote's oval maker's plate is painted out of its colour, roughness and normal maps with a feathered pixel copy.
- **Beats:** groups are shown or hidden per beat and per camera. The lamp moves to a mark per beat and runs at half level for Ch 02. The passport has a second mark for Ch 02.
- **Exposures:** -1.5; push -1.15; purses -1.35.

Rendering: I used all 12 renders (2 + 4 previews, 5 finals, 1 overhead re-render). Before rendering I checked framing numerically with my own scratch scripts (no renders): projections into each camera, overlap reports and prop heights.

From the previews I fixed:
- the bulb and glow sat at the lamp base (a matrix captured before the depsgraph updated);
- the jagged laptop panel (lid bulge);
- the passport reading grey (specular sheen: now darker navy, lower specular, coarser grain);
- the receipt's kinked curl;
- the folder tab doubling the panel lift;
- scratches that never rotated;
- the push composition;
- the envelope blowing out the purses foreground.

Memory: the user's note that no on-screen labels are wanted bore on the task (it agrees with the brief); nothing in 3D carries text. No new memory items.

## weaknesses

- The lamp's body reads black. The generated material is mostly bare metal (its glTF metallic channel averages 0.63, most texels 1.0), so the shade top and the arm mirror the black room. In the overhead the head is an unreadable dark D-shape at left, with a dead black strip beyond it. In the push frame the glowing reflector floats with no visible arm or base. My MAXIMUM node on Metallic cannot lower it, and lightening val (tried 2.4 in the re-render) changed nothing. Untried fix, noted in lamp(): a MINIMUM of about 0.15 on Metallic (painted enamel), keeping the roughness satin.
- The black room leaves about half of the push and laptop frames near black (raw luma below 4 over 49 % of the frame). A critic may call the tops of those frames empty.
- Haze at 0.013 does not visibly show the cone. It would need about 0.05 or more, which would veil the overhead.
- The paper is clean and uniform, slightly CG-perfect. The tri-fold creases barely read from above. In the overhead, the receipt's curled end reads as a dark folded card. In the purses frame the receipt is a plain white strip.
- final_passport.png was rendered before the cover mottle was calmed, so its cover looks felt-like and blotchy. The current code renders a smoother grain, which only the overhead re-render shows.
- The tote's plate colour is gone, but a faint blank oval relief from the mesh itself remains on its front, visible only when zoomed in.
- The lamp is cheated per beat: it moves to an out-of-frame front-left mark for Ch 04 and runs at half level for Ch 02. The passport also has a separate Ch 02 position.
- photo_2 shows a faint ridge line where it lies over photo_1's edge.
- The push composition is top-heavy: the documents occupy the bottom third, the lamp sits upper left, and black fills the middle.
- The scratch directions were fixed after the finals, but scratches are invisible at these scales, so the frames are unaffected.

## helper_issues

- noir-kit/props.py: _grade's val and sat only touch base colour. A generated prop whose glTF metallic texture is near 1 (desk-lamp) cannot be lightened that way, because it just mirrors its surroundings. Inspect the ORM blue channel before relying on val.
- Blender 5.3 Mapping node: it scales before it rotates, so a single Mapping node cannot rotate stretched noise (scratches, streaks). Rotate in one Mapping node and scale in a second.
- scenes/shoot.py renders either one camera or all of them per lock acquisition. Separate calls each waited 4-22 minutes in the shared queue. A comma-separated camera list would save queue time.
- Objects whose location is set in the same function do not yet have a valid matrix_world until view_layer.update(). This was my bug, not a helper's, but it is easy to hit when storing local matrices for props that move per beat.
- Generated laptop: the lid has a raised bezel 5-7 mm proud around a recessed display, so a flat screen overlay must be fitted into the recess. evidence_table.laptop() measures it with rays.
- Generated tote: there is an oval brass maker's plate on its clean (+Y) face, at about px x 462-528, y 210-270 of its 4096 colour, ORM and normal maps. It reads as a badge. retouch() in evidence_table.py paints it out; the inspection room's tote still carries it.
- sk.haze below about 0.02 density gives no visible beam at table scale.
