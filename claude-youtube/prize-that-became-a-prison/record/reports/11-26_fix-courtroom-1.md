# fix:courtroom#1

*Helper report, 2026-11-26 21:25 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 07 'The sentence': the room from the back of the gallery, near-symmetrical down the aisle. Empty public benches, the bar gates open, Dawn small and alone in the dock in the one pool of light (a dark-shirted figure with her head bowed against the lit fascia), the empty bench with three chairs and the recessed blank panel beyond.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_wide.png
- **name:** dock
  
  #### beat
  
  Ch 07: Dawn in the dock from behind three-quarter at f/2.8. Head bowed, palms on the ledge, prison clothes clearly darker than her stone skin. The empty chairs and the recessed panel beyond, the clerk's desk at lower right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_dock_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_dock.png
- **name:** bench
  
  #### beat
  
  Ch 07: the empty bench from the well's left side at standing eye height. The cap line sits about 30% up the frame, the three judges' chairs are whole down to the armrests, and the recessed panel is near the centre above the presiding chair. The centre-to-wing step reads as a lit return, and the clerk's empty chair and desk are in the right foreground.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_bench_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_bench.png

## changes

All work is in scenes/stages/courtroom.py, courtroom_set.py and courtroom_mats.py. I used 10 renders: two 3-camera previews, the 3 finals, and one bench re-render. Finals are 1280x720 at 64 spp.

P1, Dawn's clothes. The reviewer's diagnosis was wrong: the garment material does apply. I checked the node tree: the casual suit's base colour is 0.075, and MPFB's Delete.female_casualsuit01 mask sits before the smoothing, so no skin pokes through. It read pale because a 0.075 satin garment under strong top light comes out at only about 0.6x the skin through AgX. New dress_prison() re-surfaces the garment in place with mt.refabric():
- matt cotton at (0.05, 0.052, 0.056), roughness 0.9, specular 0.2, a small dark sheen
- a crossed-thread weave bump (scale 600) on top of the garment's own normal map
- the alpha link to the texture removed
Measured garment against skin: dock 106 vs 212 (0.5x, target met), wide 119 vs 196 (0.6x; the pool spot lights her shoulders from above). She now reads clothed in every frame.

P1, pose.
- DAWN y = LEDGE[0]-0.21. At -0.14 the garment went 1 cm into the ledge; the new spot measures her front 6.0 cm from it (printed).
- HAND_X 0.22, wrists 5 cm onto the ledge.
- The solve_arm pole is now behind and below the shoulder (back 0.25, out 0.05, down 0.35). Printed result: each elbow is 4.3 cm outside the shoulder line and 24 cm below it.
- POSE head (32,-4), neck (16,0), chest (10,0), fingers 15, shoulders rolled forward 5 degrees. The bow reads in the wide and the dock frame.

P1, lit island.
- New recessed downlight over the dock (trim ring, glowing lens) with a spot straight down: 2600 W, 36 degrees, blend 0.5. 900 W made no visible pool.
- Wide trims: well panels 0.15-0.2, except the centre panel at y=1.4 (0.9); bench rows 0.6. The row behind her is low, so her dark back stands against the lit fascia.
- Each panel's diffuser now dims with its light (st.LENS).
- Result: the floor beside the dock is 163 against 83 in the aisle at y=-3 (raw), about 1.5-2 stops.
- Windows: a 0.24 m reveal lined in paler plaster, frame, mullion and transom at 0.04-0.045 sections with bevel 0.004. Glass emission is down to 1.15 left / 0.8 right. Each window has a soft glow light for the jambs plus a slanted beam (spread 32 degrees, 420 W left / 150 W right). The gallery windows aim at the far wainscot at 45% power, so the gallery stays dark.
- Haze is 0.004, not the 0.008-0.012 asked for; see weaknesses.

P2, emblem panel. The bronze frame and the slab are gone. The feature boards are boolean-cut into a niche about 3 cm deep, with a smoked-oak field 15% lighter inside and a raised bolection moulding (one mitred mesh, bevel 0.01, 4 segments). blank_wash is now 40 W at 50 degrees. Two departures:
- I made the moulding in smoked oak, not pale ash: a pale-ash one rendered as an empty picture frame.
- I split the wall cap at the centre feature, because it showed as a ledge inside the niche.

P2, bench.
- Camera now at (-2.3, 0.6, 1.7), aimed at (-0.45, 6.0, 2.05), lens 26. The reviewer's 1.15 m height cannot show the chairs down to the armrests over a 1.27 m cap (checked by projection), so I used standing eye height.
- The cap sits about 30% up the frame, all three chairs are whole with armrests, the last microphone is about 190 px from the edge, and the window is out of frame.
- The centre section has 45 mm corner stiles (bevel 0.006) forming lit returns, and the centre cap runs round the corner, so the joint reads as a step, not a crack.
- Bench trims: the well row 3 m out at 0.6 and the one 1 m out at 0.8, the row over the fascia down to 0.2, and the left well windows' beams halved.

P2, ash. The veneer is rebuilt: growth rings around the grain axis (about 5 mm apart, SAW profile), their phase pushed by a noise stretched 40x along the grain (distortion 7.5, detail 4). This gives irregular streaks that merge and split, plus a slow figure and along-grain streaks. Each board gets its own ring centre, value ±6% and hue ±0.01 from Object Info random. Roughness is 0.45-0.6 ±0.1 following the grain, coat 0.12, with a light grain bump. The old regular stripe noise is gone, and the base is (0.46, 0.37, 0.26). Smoked oak uses the same shader.

P3, dressing.
- Clerk's desk (1.6 x 0.7 x 0.76, boarded ash front) right of centre at the foot of the bench, with the clerk's empty chair. On it: a closed laptop built in Python (the prop is open), a low-stand blank monitor turned toward the chair (glow 0.4, dark shell, 5 W area light), and a folder.
- Closed file-folders and a water glass on each counsel desk, placed clear of the microphones; one folder in front of the presiding chair.
- Fabric acoustic panels with reveals and an ash cornice on both side walls, a louvred vent grille, two speakers on the bench wall.
- No text anywhere; the public benches are empty.

P3/P4, other fixes.
- Wide tilted about 4 degrees down; the ceiling panels are now out of the top of the frame.
- Floor: 600 mm tiles with a 2 mm grooved joint, roughness 0.35-0.55, base 0.1, AO darkening (distance 0.3) at 40%.
- A 0.6 m charcoal runner up the aisle.
- A render_pre handler sets adaptive threshold 0.01 and indirect clamp 8. setkit.render overwrites its own 0.03 after the camera hook runs, so it cannot be set there.
- Graded wide: 2.7% of pixels below 5/255, but only 0.68% outside the bottom sixth (the nearest bench backs and the vignette). Dock and bench are about 0%, and nothing clips (p99 163-183).

## weaknesses

- Bench fascia falloff not achieved. The fascia is now even (left wing 136 under the cap vs 146 at the foot, centre about 180 both) rather than falling about 1.5 stops toward the dais. Removing the steep row above only took out the shadow band under the cap; the floor bounce still evens it out.
- Haze is 0.004, not the 0.008-0.012 asked for. At 0.01 the whole room went milky (r1 previews). The window beams lift the walls and lay soft patches, but visible shafts are only faint.
- Wide: the nearest left window is still cut by the top edge of the frame. It is now much dimmer than Dawn and the dock.
- Bench frame: the clerk's chair and desk sit at the lower right with the desk running off the edge, and a sliver of a folder stack is cut at the right edge.
- Dock frame: the back of the clerk's monitor reads as a mid-grey rectangle at the lower right and pulls a little attention.
- In the wide the garment is about 0.6x the skin's luminance (shoulders top-lit by the pool spot); 0.5x is met only in the dock frame. She clearly reads as clothed, but it is not deep black.
- The ash grain is subtle: irregular streaks show up close (bench, dock), but at wide distance the ash still reads as a pale cream-grey wood.
- Continuity: the prison clothes here are a matt re-surfaced (0.05, 0.052, 0.056), a shade darker and less glossy than people.dawn_prison()'s 0.075 tint as other stages render it.
- Finals are at 64 spp with adaptive threshold 0.01, not the reviewer's 128 spp for the wide. There is some fine mottle in the dark back-wall boarding.

## helper_issues

- noir-kit/cast.py person() -> _statue_eyes raised ZeroDivisionError (no eye-helper points within 3 cm of their median) in one shoot.py build. The same code built fine before and after, so it looks nondeterministic. Worked around in courtroom.py build_dawn(): it retries people.dawn_prison() up to 3 times and removes a failed attempt's objects.
- people.dawn_prison(): the 0.075 flat tint works (contrary to the reviewer's guess), but the MakeHuman material keeps its satin specular, and through AgX under strong top light the garment reads only about 0.6x the stone skin. Other stages using dawn_prison (visiting_room, void_stage) likely show the same pale-shirt read. A matt, darker garment in people.py would fix it for everyone; I did it only inside courtroom.py (mt.refabric).
- setkit.render sets adaptive_threshold = 0.03 after a stage's render hook has run, so a stage cannot change it there. I used a bpy.app.handlers.render_pre handler instead.
