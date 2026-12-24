# critique:C45:visiting_room

*Helper report, 2026-11-28 04:37 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 6

**set_dressing:** 6.5

**grounding_scale:** 6.5

**cast:** 3.5

**story_read:** 5

**technical:** 4.5

**pro_level:** False

## verdict

Not yet a fern-level sequence. Taken one at a time, the wide and the glass frames are good: a real lit island, a caged fitting, painted block, steel booths, visitor chairs, a CCTV dome, a yellow floor line, and Tim's ghost in the glass. As a set of four that cut together, they fail. The new reverse comes from the ca05f8d build, but the published wide, glass and empty were rendered on 27 Nov at 05:44. That is before 5c34308 (long-sleeved uniform), fc6fe96 (Tim's hearing-witness build and hairline), 5927049 (smoothed handsets) and 3b8f025 (Tim's temple). So Dawn wears the banned short-sleeved T-shirt in wide and glass, with a bare upper arm and a sleeve hem plainly visible in glass, and then a collared long-sleeved uniform in the reverse. Tim's head and hair also change between frames. On top of that, the reverse is lit as a different, brighter room. Its graded mean is 52.7, against 29.9 for the wide. The visitors' back wall reads 52-64, the same value as Tim's suit (50), so his silhouette dissolves into the wall. Both over-the-shoulder foreground heads also read as pale, bald-looking domes with a dark band and a round dark lump on the right. Measured graded values: Dawn's crown 77 against her hair band 20 in the reverse, and Tim's crown 65 against 11 in glass. This makes the two OTS frames near-identical in silhouette, so the viewer cannot tell whose shoulder they are over. The reverse also has an unexplained pale tube running from Dawn's left ear down her jaw to her collar, which reads as a headset wire or a cannula. The empty frame's glass marks sit at film 3.0 and film_diffuse 6.0, so they read as white splats; the same pane in glass and reverse runs at film 1.0. No text, letter-like marks or logos were found in any frame.

## answers

1) Does Tim listen through the handset?
- In the reverse, yes. This is the best thing in the commit. The receiver is under his closed right hand at his right ear, the mouthpiece sits at his chin with the steel cord falling to the box on frame left, his mouth is closed and his head is a little down. The fingers wrap convincingly.
- In the published glass frame, no. The camera is over his LEFT shoulder and the handset is on his RIGHT ear, so it is hidden behind his head. It shows only in his reflection and as a soft dark lump at the right of his skull (around x 1180-1260, y 480-560), which reads as a hair bun.
- In the wide, yes but small: the handset shows dark against his ear and the hand is raised.

2) Do both figures read through the glass?
- Wide: Dawn reads clearly through the pane. Her face is 119 graded against 26-58 around her. She is small, but she is the subject.
- Glass: she reads well (face 146 against a background of 21-31), and Tim's ghost beside her face sells the glass. This is the strongest frame.
- Reverse: Tim reads (face 153), and Dawn's faint ghost to the right of his head sells the glass. But the background wall is as bright as his suit, so his shape is carried only by the face and hand.
- The real problem is that across the cut they are not the same two people. Dawn goes from a short-sleeved T-shirt (wide, glass) to a collared long-sleeved uniform (reverse), and Tim changes build and hairline. That breaks the decision that prison scenes use the long-sleeved uniform everywhere.

3) Does the booth feel like the same restricted space across the cuts?
- Partly. The geometry is consistent: Dawn's phone box is on her right (-X) and Tim's on his right (+X), mirrored correctly in wide, glass and reverse. The steel frames and riveted mullions match.
- The light does not match. The wide's visitors' room is dark (walls 26 graded) and the glass background is dark (21-31), but the reverse shows the visitors' back wall about 2.6 m behind Tim, evenly lit at 52-64 and fairly sharp at the default f/4 (glass uses f/2.8). The reverse therefore plays as an open, lit room, not a cramped booth.
- The glass itself changes character from camera to camera: heavy milky blotches in empty, almost invisible in glass and reverse.
- The wide's 20 mm lens from 1.9 m makes the room look spacious, and the verticals lean.

Highest-priority structural issue: the stage is a mix of renders from different builds. Three of the four published frames predate the wardrobe and casting commits, so the set cannot be cut together and two frames break the long-sleeve rule. Re-render all four from one build before any other review.

What each beat still needs:
- wide: the long-sleeved Dawn and the current Tim; less lens distortion, so it feels confined.
- glass: Tim's handset readable directly, not only in the reflection, and a foreground head that does not read as Dawn's.
- reverse: a dark visitors' room behind Tim, separation for his suit, and matching depth of field.
- empty: believable marks and the empty stool beyond the glass.

## fixes

- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  The published wide, glass and empty (rendered 27 Nov 05:44) predate 5c34308, fc6fe96, 5927049 and 3b8f025, but the reverse comes from ca05f8d. Dawn wears the banned short-sleeved T-shirt in wide and glass and long sleeves in the reverse; Tim's build and hair differ.
  
  #### fix
  
  With VISIT_ONLY unset, render wide, glass, reverse and empty from a single build at ca05f8d (shoot.py visiting_room all ... --res 1280x720 --spp 64), regrade, and publish all four together. Then verify: crop Dawn's upper arm in glass and wide and confirm the people.PRISON_UNIFORM sleeve runs to the wrist with no skin between shoulder and cuff, and compare Tim's head in the wide and glass reflection against the reverse.
- **priority:** 2
  
  **camera:** reverse
  
  #### problem
  
  A pale tube runs from Dawn's left ear down her jaw to her collar (around x 965-1000, y 470-650). It reads as a headset wire or oxygen cannula. Her handset is on her right ear (-X, off frame right), so this is not her handset.
  
  #### fix
  
  Name the object: in the built scene, cast a ray from the reverse camera through pixel (985, 560) (bpy_extras.view3d_utils.region_2d_to_vector_3d, or the camera's view_frame) with scene.ray_cast and print the hit object. Then hide it from this camera (add it to apply_camera's per-camera hide list) or reroute or trim it: a cord_*, a sculpted-hair loop or a garment edge are the likely sources.
- **priority:** 3
  
  **camera:** reverse
  
  #### problem
  
  This is the brightest frame of the set (mean 52.7 graded against 29.9 for the wide). The visitors' back wall reads 52-64, equal to Tim's suit (50), so his shoulders melt into it, the lit island is lost, and the room no longer matches the dark visitors' room in the wide. The background is also sharper than in glass (default f/4 against glass's f/2.8).
  
  #### fix
  
  In TRIMS['reverse'], drop whatever lights the back wall: set 'night' to 0.0, f'fitv{st.OCC}' to about 0.45, and the visitors' room fittings and door spills to 0. Add a small rim for Tim only: st.area('rim_Tim', at eye_centre(Tim) + (0, -0.45, 0.55), size 0.3x0.1, about 6 W, glossy=False), aimed at his shoulders and trimmed to 0 in every other camera. Set CAMERAS['reverse'] fstop=2.8. Target, graded: wall at or below 30, suit shoulder edge at or above 60, face about 150.
- **priority:** 4
  
  **camera:** glass
  
  #### problem
  
  Tim's handset does not read in the foreground; it is hidden behind his head and only the reflection shows it. The dark lump of the handset beside his skull reads as a hair bun, so this OTS has the same silhouette as the reverse's Dawn (pale crown, dark band, round lump on the right), and the viewer cannot tell whose shoulder it is.
  
  #### fix
  
  In glass_camera(), try his RIGHT shoulder: loc = te + Vector((0.30, -1.05, 0.12)), aim = de + Vector((-0.10, 0, -0.08)), lens 55. His hand, the handset and the cord to phone_v_occ then form a sharp, dark foreground shape against the glass. Then re-solve TIM_DX and DAWN_DX (for example TIM_DX = -0.04, DAWN_DX = -0.16) so his ghost still falls beside her face, not on it. If the left shoulder stays, pull back and up (te + (-0.30, -1.30, 0.22), lens 50) so the cord's drop from his right ear shows past his cheek.
- **priority:** 5
  
  **camera:** glass, reverse
  
  #### problem
  
  The foreground hair crowns read as pale bald domes: Dawn's crown 77 against her hair band 20 (reverse), Tim's crown 65 against 11 (glass). This repeats the round-1 'bald egg' note.
  
  #### fix
  
  In sculpt_hair(), lower the values further for the OTS cameras (Tim 0.04, DawnPrison 0.045), with Roughness 0.95 and Specular IOR Level 0.05. Also trim the foreground sitter's own fitting: TRIMS['reverse'] f'fiti{st.OCC}' from 0.6 to 0.35, and TRIMS['glass'] f'fitv{st.OCC}' from 0.5 to 0.3. Target: crown no brighter than about 1.5 times the hair band.
- **priority:** 6
  
  **camera:** empty
  
  #### problem
  
  The glass marks at film=3.0 and film_diffuse=6.0 read as large white splats (top-left x 340-520, centre x 520-700, y 280-520), not as prints and wipes. The same pane material runs at 1.0 in glass and reverse, so the glass changes character between cuts. The empty stool beyond the glass is lost in the dark, so the inmates' side of the empty booth does not read.
  
  #### fix
  
  Set film to about 1.6 and film_diffuse to about 2.5 in empty, and raise glass and reverse to film 1.3, so all cameras share one glass. In visiting_room_mats.py, scale the mark noise up (finer, smaller prints and smears). Add st.area('emp_stool', (st.BX[EMPTY], st.STOOL_Y, 1.3), (0.25, 0.25), about 8 W, COOL, spread=60, glossy=False) so the empty stool's seat catches a highlight through the pane.
- **priority:** 7
  
  **camera:** wide
  
  #### problem
  
  The 20 mm lens from 1.9 m makes the room feel large, not restricted, and tilting down leans the baffles. A dark bin is cut by the left frame edge (x 0-50, y 545-660) and reads as an unidentified blob. The foreground chairs are cut by the bottom edge.
  
  #### fix
  
  Use lens 26-28 from loc about (1.2, -3.2, 1.55). Keep the aim level and use cam.data.shift_y of about 0.08 instead of tilt so the baffles stay vertical, and keep the lit fitting fully in frame. Move 'bin' in dressing() to (-XW + 0.3, VD['y'] + 1.6) so it is either fully in frame or out of it.
