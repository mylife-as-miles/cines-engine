# critique:checkin_hall#3

*Helper report, 2026-11-26 19:56 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4

**story_read:** 5

**technical:** 5

**pro_level:** False

## verdict

Not at the fern bar yet. The wide is the best frame and comes close to the film's look. The haze shaft over the only lit desk, the dark closed row and the chrome posts leading in all read as the night check-in hall. The other three frames each have a fault that would look amateur on YouTube. SHOULDER is the weakest. It sits about one stop hotter than the rest of the stage (raw mean 75 against 35-49 for the other cameras). Because of that, Dawn's dark umber elegantsuit reads as a light grey open-collar shirt, which breaks continuity with the wide and the profile, where it reads dark. It also turns the dark counter top and the dark passport into flat light-grey slabs. Her face is hot on the forehead, has empty black eye sockets from top light, carries a teal-green cast on the jaw and neck in the raw, and shows a black seam line at the hairline. Her eyeline goes level rather than up to him. Her hand is splayed and stiff, the fingers are spread and straight, and a black band at the wrist reads as a bracelet. The bottom 20% of the frame is a featureless grey counter slab, which the brief bans by name. PROFILE stages well and the bags read dark. But the monitor face is turned to the camera and Dawn more than to the agent, so he seems to read the edge of a screen that faces her. His face gets no visible screen spill: it is the same value as his suit and has no cool lift. Dawn's lower legs read as bare stone with dark socks and chunky trainer-like shoes. The scale display post makes a dark vertical bar at the frame edge, and the foreground plinth is a dark slab cut by the bottom edge. SCALE hits its brief: the duffel is in focus, the display is the brightest thing in frame and Dawn is out of shot. But the right third is empty black floor, and the display face is a flat grey card that throws no light onto the post or the bags. The 'conveyor' behind is an empty trough with rails that reads as a cage, not as rubber belting. WIDE: the queue belts are thin taut rods, not about 5 cm webbing with a sag, and the front-left post stands unconnected. The trolley reads as a supermarket wire cart. The closed desks are identical grey boxes with no workstation detail. The right wall is a large featureless dark slab. A big glowing blank sign panel at top centre-right competes with Dawn's island. Across the stage the grade crushes 25-29% of pixels to 8/255 or below in the wide and scale frames. Materials are generic: the counter is a plain grey box with no laminate, edge banding or kick plate, and the ledge reads light instead of the brief's dark top. Compared with the craft in the reference films (koi-pond-keycap's dense, worn, bevelled materials), surface detail is thin everywhere except the bags and the stanchions.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  Frame is about one stop hotter than the other cameras: Dawn's dark umber suit reads as a light grey shirt (a continuity break and the 'bare skin' risk people.py warns about), the forehead is near clipping, and the dark passport and counter top read light grey.
  
  #### fix
  
  Bring the shoulder key down by about 1 EV: either set a per-camera exposure 0.8-1.0 lower than now, or cut the downlight/area light that keys Dawn by 50% and lower it so it grazes less. Check the raw: the jacket should average under about 55/255 and the forehead peak under about 215/255. Do not grey the suit tint.
- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  Dawn's face: black eye sockets from pure top light, a teal-green cast on the jaw and neck (raw), a dark seam line between the sculpted hair cap and the forehead, and an eyeline that is level rather than up to the agent.
  
  #### fix
  
  Add a weak, soft, cool fill from the agent's side at counter height: an area light about 0.4x0.25 m, 1.2 m in front of her face at z about 1.15, aimed at her eyes, 2-4 W, colour (0.75,0.82,1.0), so the sockets lift to readable mid-dark. Find and remove the green spill source (probably a coloured screen or emission near her chin): set its colour to neutral-cool (0.62,0.72,1.0) or drop its power. Close the hair seam: offset the hair mesh 1-2 mm outward, or shrinkwrap its lower edge onto the scalp. Pose with head down about -10 deg (chin up) and turn about 5-8 deg toward the agent's eye position, and raise the agent's eye height 5-8 cm (a platform behind the counter), so she visibly looks up.
- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  Her hand on the ledge is splayed: the fingers are straight and spread wide, the thumb sticks out, and a black band at the wrist (sleeve cuff or lining) reads as a bracelet.
  
  #### fix
  
  In rigged.pose_figure, curl every finger 15-20 deg at each joint, close the finger spread to 3-5 deg, and bring the thumb in along the index finger. Pull the sleeve end back 1-2 cm, or set the cuff inner face to the suit material so there is no dark band. Keep the wrist about 20 cm out from the body centre, as the brief says. Re-check the hand from the profile camera too.
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  The agent's monitor reads as turned toward Dawn and the camera, not toward him, and his face is not lit by it: it has the same value as his suit and no cool lift. The story beat (he reads the weight on his screen) does not land.
  
  #### fix
  
  Raise MON's yaw from 48 to about 68-72 deg so the screen normal points at his eyes, accepting a more oblique view of the face from the profile camera. Add an area light the size of the screen (0.37x0.2 m) 2 cm in front of mon_screen, facing the same way, 4-8 W, colour (0.6,0.75,1.0), with spread about 60 deg. His cheek, nose and brow should come out clearly brighter and cooler than his suit in the graded frame. Keep his head down 15-20 deg.
- **priority:** 2
  
  **camera:** shoulder
  
  #### problem
  
  The counter fills the bottom 20% of the frame as a flat light-grey slab with a white edge line. The passport is a light grey tile and does not read as a passport.
  
  #### fix
  
  Make the counter top the brief's dark solid surface: base about 0.035-0.05, roughness 0.45-0.55, with a faint roughness-variation noise (scale about 40) and 3-5 fine scuffs. Tilt the camera up or raise aim z by about 3 cm so the counter fills 12% of the frame or less. Passport: keep the cover value about 0.05, raise roughness to 0.7, round the corners to 4 mm, add a slightly lighter page-block strip 1.5 mm inset on three edges, and turn it about 12 deg off-square to the counter edge.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The queue belts are thin straight rods, not webbing, and the front-left post stands alone. The trolley reads as a supermarket wire cart.
  
  #### fix
  
  Build each belt as a 50 mm x 2 mm black webbing strip (roughness 0.6, faint weave bump) between post heads, with 1-2 cm of sag at mid-span (a 3-segment curve). Run a belt from the front-left post into the lane, or delete that post. Replace or rebuild the trolley as a flat-deck airport baggage trolley: a low deck, a tall push-frame handle with a brake bar and two large rear wheels, no wire basket. Put one stray piece of luggage or nothing on it.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Set dressing is thin and cloned: the closed desks are identical bare boxes, the right wall is a large featureless dark slab, and a large glowing blank sign panel at top centre-right competes with Dawn's lit island.
  
  #### fix
  
  Vary the closed desks: put a dark monitor (screen_off, slight reflection) on each, a retractable belt hooked across two of them, and one chair pushed back. At Dawn's desk add a bag-tag printer (0.2x0.25x0.15 m) and a boarding-pass printer beside the monitor. Break the right wall: add a structural column 0.6 m wide at about two-thirds of the way along, or a closed service door with a 2 cm warm light leak at the floor. Cut the big overhead sign panel's emission by about 60%, or make it an unlit dark panel, so the brightest area in the frame is the counter island.
- **priority:** 3
  
  **camera:** scale
  
  #### problem
  
  The right third is empty black floor. The display is a flat grey card that lights nothing. The conveyor behind reads as an empty railed cage.
  
  #### fix
  
  Move the display post onto the counter side of the scale, 10-15 cm from the plinth edge, with its face toward the passenger, then reframe about 0.25 m to the right (or go from 50 to about 40 mm) so the display sits on the upper-right third above the duffel. Add an area light 0.12x0.07 m at the display face, 0.5-1 W, cool, so its post top and the near edge of the duffel catch a little light. Build a real conveyor: dark ribbed rubber belt (bump stripes every 6 mm across the belt, base 0.02, roughness 0.75), a steel side skirt and a black rubber flap curtain at the back opening.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The grade crushes 25-29% of pixels to 8/255 or below in the wide and scale frames. The ceiling, the far end of the row and the right wall go to pure black.
  
  #### fix
  
  In the grade, lift the toe by about +4 to +6 on the 0-255 scale, or lower the black point. Alternatively add a very dim cool area light (0.5-1 W/m2) along the far end of the closed row so the dark desks and the left glazing keep detail at about 10-25/255 after grading.
- **priority:** 4
  
  **camera:** profile
  
  #### problem
  
  Dawn's lower legs read as bare stone with dark socks and chunky, trainer-like soles, which looks wrong with a skirt suit. The display post makes a dark vertical bar near the right edge, and the plinth is a dark slab cut by the bottom of the frame.
  
  #### fix
  
  Check shoes04 in the raw. If its sole is thick, use the plainest flat shoe from shoes01-06 and tint it BLACK_SHOE with roughness 0.5. Give the legs dark sheer tights by tinting the lower-leg skin to about 0.15, or lengthen the skirt, so no light/dark band appears at the ankle. Move the camera about 0.2 m toward -Y, or slide the display post 0.3 m, so the post leaves the frame edge or reads clearly as the display. Tilt the camera up about 2 deg so the plinth's front edge sits inside the frame, not tangent to the bottom edge.
- **priority:** 5
  
  **camera:** wide
  
  #### problem
  
  The counter reads as a plain grey box with no laminate, edge banding or kick plate. It lacks the wear and bevel detail of the reference films.
  
  #### fix
  
  Counter front: a fine laminate (low-contrast wood-grain or speckle noise at scale about 80, base about 0.12, roughness 0.4), a 2 mm edge band of slightly darker value on every panel edge, and a brushed steel kick plate 0.10 m tall at the base with a 3 mm bevel. Add a few darker scuff marks low on the passenger side and a slightly worn, rubbed-shiny edge on the ledge where passengers lean.
