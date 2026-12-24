# critique:C31:train

*Helper report, 2026-11-27 16:21 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 6

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

Clearly better than r1, but not yet fern level. The aisle frame now has a real night setting. Only bay 2 burns. Dawn's head is the brightest thing in the frame that is not a light (best 20 px cell 173 graded), the aisle floor sits at 28 and the other travellers' heads at 32-40. That is the lit island r1 asked for. Seat is still the best image: a large, clean profile with soft streaks behind. Nothing clips in any graded frame (max 216/218/215), and black is controlled (pixels under 8/255: 7.9%, 11.0% and 4.7%).

What still holds it back:
(1) The reflection in seat does not read as Dawn. In the glass her hair (mean 35, bun crest 20) is darker than her face (48), but on the real Dawn hair and face are almost the same value (146 vs 155). So the glass shows a pale face under a dark cap with a peak at the back: a passenger in a cap.
(2) In aisle she sits almost square to the camera and looks straight down the carriage, not out of her window. LOOK is 2.8 m ahead and only 0.06 m beyond the glass, which turns her head only about 8 degrees. The stone mannequin seems to stare back at the viewer.
(3) At aisle scale a zip pull on her suitcase reads as the numeral "3" (about x 290, y 295). That breaks the rule against anything letter-like.
(4) Rack is still a product shot. The case sits left of centre against a flat dark wall, the right 40% is empty wall and bars, and there is no carriage beyond, no Dawn, no lit lamp (the camera comment says the lamp is in frame; it is not) and no motion. The case's telescopic handle sticks out about 12-15 cm, which nobody leaves out on a rack.
(5) In seat a cool hero streak runs straight into the tip of her nose (a tangent).

By frame: seat about 6.5, aisle about 6, rack about 5. The frames are clean but sparse, well short of the dense, layered detail of the reference stills.

## answers

C31: THE BUILDER'S THREE QUESTIONS

1) Do Dawn and her reflection read as the same person? Not reliably. It is closer than r1: the reflection is now a profile facing the same way she does, about half her size and at 31% of her face's value (mean 48 against 155). Those three things are right. What breaks it is the value pattern and the silhouette:
- On the real Dawn the stone hair cap and the face are almost one value (hair 146, face 155): one stone.
- In the glass the hair falls to 35, the bun to 20, and the face stays at 48. Her window side is lit by face_fill from the front and below, but nothing lights the window side of the hair dome. So the dome merges into the black glass, and the bun becomes a dark swept peak above and behind the ear.
- The result is a narrower, more angular head under a cap. A viewer reads another passenger in a soft cap, not her.
- The streaks pass across the reflection correctly, and its seat and shoulders are physically plausible. Those also make it read as somebody sitting behind the glass.
Fix the hair value in the glass (fix 1) and it should read as her.

2) Does the seated figure anchor the aisle? By value, yes. By story, no.
- Value: her face is the brightest non-practical object. Best 20 px cell 173; head box mean 124, p90 174. That is about 6x the aisle floor (28) and 3-4x the other heads (Dozer 32, Sleeper 40). She sits on a strong left third under the one burning bay. This is the main gain over r1.
- The covers: the linen covers in the row beside her still run 108-130, so a pale block at about 75% of her value sits right next to her head and splits the attention. On the right, the covers run 95-100.
- Gesture: her head is turned only about 8 degrees, so from this camera she is near-frontal and looks down the carriage into the lens. A wide that should read 'a woman looking out at the dark' reads 'a mannequin staring at us'.
- The suitcase above her, the link to the next shot, is lost (mean 32 against the dark rack and wall). The one detail that does read on it is a zip pull that looks like the numeral '3'.
- The attendant still stands exactly in the vanishing point. She is darker now (mean 22), but her pale stone legs (up to 100) under the skirt and her wide, static stance make it unclear which way she faces.
- The passing streaks in the windows are almost invisible (right windows max 51, left max 73), so the frame still does not say the train is moving.

3) Does the suitcase rest convincingly on the rack? Mostly, as geometry. As an object it is less convincing.
- Contact: rack_case() lowers the shell until it touches the crowns of the bars, and I see no float or intersection. The case's bottom edge follows the bars in perspective, and it casts a readable shadow on the wall at its left. That is the main grounding cue, and it works.
- Rigidity: the case stands on its narrow side like a book on a shelf. Its bottom panel is dead straight and rigid, with no give over the bars. A soft case loaded for weeks would bulge a few millimetres between them.
- The bars in front of it are brighter than the bars further along (about 58 against 28 mean), which is physically right for a strip above on the aisle side. But nothing under the case darkens, so the weight is not felt.
- The telescopic handle is out by about 12-15 cm, with the tubes visible. Nobody leaves it out on a rack, and it shows the case as a placed prop.
- The case on its own is fine for script v2: one case, the duffel bought later. The builder followed v2 over the older stage brief, which still lists two bags. That is correct.

WHAT EACH CAMERA'S BEAT STILL NEEDS
- aisle (Ch 03, 'about nine more days'): her head turned to the black window (three-quarter or profile), the covers beside her pushed down, the suitcase above her readable as hers without the '3', a visible passing light in her window, and the attendant out of the vanishing point.
- seat (her face faint in the black glass): the window side of her hair lit, so the reflection is one stone like her; no streak ending on her face; ideally less of the egg-shaped dome lit at full value.
- rack (her one suitcase, the carriage soft beyond): a frame with depth (the rack and carriage receding to soft, distant strips), a tie to her (the top of her bun or the glowing reading lamp below the front rail), the handle stowed, and some give in the soft case.

## fixes

- **priority:** 1
  
  **camera:** seat
  
  #### problem
  
  The reflection reads as a different person in a cap. In the glass the hair is 35 and the bun 20 against a face of 48. On the real Dawn, hair and face are nearly equal (146/155).
  
  #### fix
  
  In set_cameras(), after bun_rim, add a window-side hair fill: st.area('hair_glass', tuple(eyes + Vector((-0.16, 0.02, 0.2))), (0.14, 0.14), 1.8, st.LAMP, spread=60, rot=((eyes + Vector((0, 0.1, 0.1))) - p).to_track_quat('-Z','Y').to_euler()), where p is the light's position, aimed at the window side of the dome and the bun. Light-link it to Dawn's body and hair meshes only (a receiver collection, as done for bag_edge), so the glass and seats do not brighten. Set it to 0 in TRIMS for aisle and rack. Lower face_fill on seat to about 2.2 (TRIMS['seat']['face_fill'] = 0.73). Target in the graded frame: reflected hair at least 0.9x the reflected face (about 45), bun at least 35, real face mean still above 140. Then check in a crop that the bun reads as a round knot behind the ear in the glass, not a peak.
- **priority:** 1
  
  **camera:** aisle
  
  #### problem
  
  Dawn looks straight down the carriage into the lens (LOOK is 2.8 m ahead and only 0.06 m beyond the glass, a turn of about 8 degrees), so the wide reads as a mannequin staring at the viewer, not a woman looking out of her window.
  
  #### fix
  
  Keep the Sitter: in place_dawn() set _STATE['dawn_sitter'] = s. In apply_camera(), when name == 'aisle', call aim_head(_STATE['dawn_sitter'], Vector((GLASS_X - 1.2, SEAT_Y - 1.0, 1.12)), base_turn=(-10, -22)) so her head turns about 40-45 degrees to the glass and the aisle camera sees a three-quarter profile against the black window. For every other camera, call aim_head(sitter, LOOK) again, because the seat camera was placed from her eyes in that pose. Re-run settle_hands() after each re-aim, and check that the hands still rest in her lap in both frames.
- **priority:** 1
  
  **camera:** aisle
  
  #### problem
  
  The linen covers in the row beside her run 108-130 graded, about 75% of her face. This pale block splits attention from the only lit face.
  
  #### fix
  
  In apply_camera('aisle'), scale M['linen']'s base colour from (0.24, 0.24, 0.23) to about (0.13, 0.13, 0.125), and restore it for other cameras, for example by keeping the original in _STATE['base'] the way light energies are kept. Alternatively, drop LEVELS[(2,'R')] from 0.35 to 0.2, which also darkens the right-hand covers. Target in the graded aisle frame: every cover at or below 80, so her face (best cell about 173) is at least 2x any cover.
- **priority:** 2
  
  **camera:** aisle
  
  #### problem
  
  A zip pull on the suitcase reads as the numeral '3' (about x 285-295, y 285-305 in the graded aisle frame). This breaks the rule against anything letter-like. The suitcase itself (mean 32) does not separate from the rack and wall, so it does not tie her to her luggage.
  
  #### fix
  
  In apply_camera('aisle'), give the meshes in _STATE['bag_meshes'] a material variant whose Base Color runs through a Map Range (from 0.18-1.0 to 0.05-0.09) after the texture, so the pale pulls drop to the charcoal fabric's value; restore the original materials for rack. Or turn the case so that its pulls face the wall in this view. To lift the case off the wall without the pulls, set TRIMS['aisle']['bag_edge'] to about 0.5 (the light is already linked to the bags only): target the case's top edge at 70-90 graded and its body at about 40.
- **priority:** 2
  
  **camera:** rack
  
  #### problem
  
  A product shot: the case sits against a flat dark wall, the right 40% of the frame is empty wall and bars, and there is no carriage beyond, no Dawn, no lit lamp and no motion. The comment on the camera says the lamp is visible below the rail; it is not.
  
  #### fix
  
  Look along the carriage instead of at the wall. In set_cameras(), set CAMERAS['rack'] loc to about (0.35, SEAT_Y - 1.4, 1.98), aim at about (-0.95, SEAT_Y + 1.4, 1.82), lens 40, fstop 2.8, and keep the focus on fx_bags at the case's aisle-side front. The case then fills the left-middle foreground, and the rack line, the brackets and the far bay 7 strips (0.18) recede to soft shapes on the right. Tilt it down enough that the front rail, the glowing lamp_lens_L4 and the top of Dawn's bun (out of focus) sit in the lower third, with one aisle_motion streak in the dark glass below. Render once at the final settings to confirm the lens glows in frame.
- **priority:** 2
  
  **camera:** rack
  
  #### problem
  
  The telescopic handle is out by about 12-15 cm, with the tubes visible, and the soft case sits on the bars as a rigid block with a straight bottom. It looks placed, not set down.
  
  #### fix
  
  In rack_case(), find the handle's vertices in each case mesh: in the case's local frame, those beyond the shell's top plane by more than 0.015 m. Move them about 0.12 m back along the case's height axis so the grip sits flush. If the handle is fused to the shell, rotate the case 180 degrees end for end (rotation z +180, then correct x so the pocket still faces the aisle), which puts the wheel end toward the camera. Then add a Lattice (2x2x4) or a SimpleDeform BEND of about 2 degrees on the side panel that rests on the bars, so it sinks 3-5 mm between them. Re-run the contact solve after the deform.
- **priority:** 2
  
  **camera:** seat
  
  **problem:** A cool hero streak ends exactly at the tip of her nose (graded y about 500, x about 680), a line running into the face.
  
  #### fix
  
  In HERO_STREAKS, move entry 1 from offset (0.0, -0.08, -0.25) to (0.0, -0.08, -0.36) and shorten it from 3.2 to 2.2, so it passes under her chin into the collar shadow and ends before her silhouette. Extend keep_clear() with a second keep-out zone: project eyes + Vector((0, -0.09, -0.04)) (the nose tip) through the seat camera and remove any streak, hero streaks included, whose end point lands within 0.04 frame units of it.
- **priority:** 3
  
  **camera:** aisle
  
  #### problem
  
  The attendant still stands in the vanishing point. Her pale stone legs (up to 100) under the skirt and a wide, static stance make it unclear which way she faces. The streaks in the windows are almost invisible (right max 51, left max 73), so nothing says the train is moving.
  
  #### fix
  
  Move ATTENDANT to (0.06, 16.6) inside the vestibule, or hide her in apply_camera('aisle'). If she stays, narrow the stride (foot_ik offsets 0.13/-0.11 to 0.07/-0.05) and drop the r_arm forward swing to 8, so she reads as walking away. Raise the aisle_motion streak strength from 3.8 to about 7. Add one more streak through Dawn's own pane, just in front of her face in frame: the side -1 window at bay 2, z about 1.2, depth 8 m, using the same ray method. Target: each streak at least 110 graded in its window.
- **priority:** 3
  
  **camera:** seat
  
  #### problem
  
  In close-up her cranium reads oversized and egg-like, at nearly full value (cap 146), with a hard stepped hairline running from the forehead to behind the ear. It reads more as a swim cap than as sculpted hair.
  
  #### fix
  
  Light the crown less than the face: for seat only, aim the reading lamp at READING_TARGET with z lowered from 1.15 to 1.02, and cut its energy to 0.8x, so the dome falls off toward the back (target cap mean about 115-125, face about 150). This keeps the one stone finish while the face carries the frame. Report the hard hairline step and the dome's volume as a shared-cast issue in people.py / cast.relax_sculpted_hair rather than patching it here.
