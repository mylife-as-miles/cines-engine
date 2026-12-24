# critique:C44:detention_corridor

*Helper report, 2026-11-28 04:37 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 5

**cast:** 6

**story_read:** 5.5

**technical:** 6.5

**pro_level:** False

## verdict

Not at pro level yet (mean 5.75, lowest scores 5 for materials and grounding). The corridor and chair frames carry the stage. The one-point corridor has a real rhythm of pools and dead gaps, the meal tray, the drain and recessed doors. The chair shot is a clean lit island with the empty chair. The new envelope_high is the weakest frame in the stage. It reads as a product shot of a paper card on a grey desk. The table fills about 85 % of the frame at mid grey (graded median 63, mean 74.6, against 30-35 for corridor and chair). The envelope has no contact shadow and the flap tip reads as an open slot. The chair is gone, and with it the link to the room. The door close-up still shows the generated model's melted lump by the latch, a flat, evenly lit leaf and a cell interior that does not read as a bunk. Across the sequence the room seen from the corridor is amber and the same room seen from inside is cold blue-grey, so the stage shows two different rooms.

## answers

SEALED FLAP (envelope_high): the flap reads closed but not sealed. The top flap's polygon ends in a flat 16 mm tip, (±W*0.035, -D*0.06) in detention_corridor_set.envelope(), and the lambda lifts that tip by 0.9 mm "where the glue gave". Together they draw a dark horizontal bar about 25 px wide at the V's apex (x 622-660, y 375-380 at 1280). The bar reads as a slit or mouth: the one detail in the frame that says the envelope is open. The flap and body are almost the same value (flap 0.587 vs body 0.6), so the V rests on two hairlines and nothing else. There is no glued band and no thickness step at the flap edge. For a 1.46 s cut on "It wasn't enough" the V does read as an envelope, but the slot undercuts "sealed".

PAPER CONTACT: fails. Measured on the raw PNG along row 400, the table runs at 141 right up to the left edge and steps straight to 203 on the paper, with zero darkening. Down column 500 the near edge has a 1 px dark line (76), then the table is back at 115 immediately, with no occlusion falloff. The 0.8 mm body and 0.3 mm flaps are too thin to cast anything under a pendant 0.72 m up. The 3 mm far-left corner curl the docstring promises is invisible from this height. The envelope looks laid in, like a sticker. The cup ring at laminate rings (0.17, -0.06) runs right up to the near-right corner, a tangent that makes the paste-on look worse.

RELATION TO THE GREY HALLWAY: the insert does not belong to the stage's light. Graded means: corridor 35.1, chair 33.0, envelope 48.8, door 58.7, envelope_high 74.6 (median 63, under 0.05 % of pixels below 8). It is the only frame with no dark falloff round the subject: the table glows mid grey into all four corners (the left strip averages 42), apart from a 60 px dark band at the top. The camera sits at TOP+0.61 = 1.35 m, 11 cm under the shade rim. It most likely sees the pendant's sheen in the laminate (rough 0.58, scratches in roughness only), which would explain why the four-angle crosshatch scratches show over the whole top. They read as a regular procedural hatch, and the three cup rings read as stamped circles, two of them cut by the frame edges. The chair, the one thing that ties this table to the room and the story, is out of frame. At the top right a soft cool bar (x 1120-1280, y 75-105, peak 65 graded) is cut by the frame edge; it is most likely the bd_under strip under the back door. In the edit, the insert also jumps from a dark, cold room to a bright grey plate for 1.46 s. The older low `envelope` plate is the better story frame because it keeps the empty chair, though its table is also over-grey (median 34) and its rings repeat.

MAIN STRUCTURAL ISSUE: the corridor and the visitation room are lit as two different places, and no shot connects them. In `corridor`, TRIMS sets room_warm to 3400 W with AMBER_ROOM, vd_floor_wedge to 1800 W and the pendant off. The doorway at the vanishing point is the corridor's promise: graded hue 21°, saturation 0.35, and its floor wedge at 160 is brighter than any fitting. Every shot inside that room (chair, envelope, envelope_high) has room_warm at 0, and the room grades cold blue-grey (hue 204-210°, saturation about 0.08 on the table). The EDL makes this worse. 05-01 (door) cuts straight to 05-02 (chair) with no shot that crosses from corridor to room. The amber door is never entered or answered. The space is padded with repeats instead: door in 05-01, 05-06 (at 1.25x, 21 s later) and 07-13; corridor in 04-19 and 05-11. The stage needs one light state for the room and one connecting shot from the threshold.

WHAT EACH CAMERA'S BEAT NEEDS:
- corridor: the room must outshine the floor. Doorway interior is 126 graded against a floor wedge of 160 and a lit fitting of 147. The drain's damp stain also reads lighter and warm instead of dark.
- door: a real rake. Leaf left and right both average about 75 graded, so the key is not shaping. The melted lump at the latch side (x 820-850, y 100-230) must go, and the cell must read through the bars. Now it shows a white slatted object, a pale panel and diagonal stripes, not a bunk.
- chair: it is the stage's best frame. It needs the room's light to match the corridor's promise, and the cool under-door strip (90-100 graded, a hard line) toned down so it does not compete with the envelope.
- envelope: needs contact and fewer, softer rings.
- envelope_high: needs the island (dark falloff), contact, a sealed apex and the chair's edge back in frame.

## fixes

- **priority:** 1
  
  **camera:** envelope_high
  
  #### problem
  
  The insert is a mid-grey plate (graded mean 74.6, median 63) with no lit island or dark falloff, and it no longer contains the chair, so it does not cut with the corridor (35) or the chair shot (33).
  
  #### fix
  
  In detention_corridor.py, lower and pull back the camera so it stops seeing the shade's sheen and keeps the far table edge and the chair. Start from CAMERAS['envelope_high'] = dict(CAMERAS['envelope'], loc=(0.22, 14.62, st.TOP + 0.48), aim=(0.0, 15.72, st.TOP + 0.06), lens=50, fstop=4.0). Iterate until the envelope sits on the lower-middle third and the far table edge plus the chair seat's front rail lie in the top 20 %. Add TRIMS['envelope_high'] = {'pendant_light': 25.0, 'pendant_pool': 300.0} and narrow the pool's cone for this camera only: in apply_camera, set LIGHTS['pendant_pool'].data.spot_size = radians(26) for it and restore the original afterwards. Target: graded median at most 40, table corners at most 25, paper 175-195.
- **priority:** 1
  
  **camera:** envelope_high
  
  #### problem
  
  No paper contact. The left edge steps from 141 straight to 203 with no darkening, the near edge has a 1 px line and nothing more, and the curl is invisible. The envelope reads pasted on.
  
  #### fix
  
  In detention_corridor_set.envelope(): raise the pillow amplitude from 0.0024 to 0.0045 and the body SOLIDIFY from 0.0008 to 0.0012. Add a near-right corner lift (a second q term on the (+W/2, -D/2) corner, 0.0025 over 0.06). Add a per-camera contact light 'env_rake': st.area at (ENVELOPE x - 0.05, y + 0.38, st.TOP + 0.12), size (0.12, 0.04), aimed at the envelope's centre, glossy=False, energy 0 by default and 4-6 W in TRIMS for envelope and envelope_high. The edges should then throw 3-6 mm shadows toward the lens. Check: the luminance 3 px outside the left and near edges is at least 20 % below the table 15 px further out.
- **priority:** 1
  
  **camera:** chair
  
  #### problem
  
  Structural: the corridor shows the room as an amber glow (doorway hue 21°, saturation 0.35) and the floor wedge out of it, but inside, the same room is cold blue-grey (hue about 205°). It is two rooms, and no shot links them.
  
  #### fix
  
  Pick one room light and use it in every camera. Recommended: the room keeps a warm tungsten island. In detention_corridor_set, change room_warm's colour from AMBER_ROOM to AMBER and vd_floor_wedge's from AMBER_DEEP to LEAK, so the corridor's doorway reads hue 25-35° and saturation about 0.25 graded. Give the pendant spots ('pendant_light', 'pendant_pool') the colour LEAK instead of WARM for chair, envelope and envelope_high: add a COLOURS dict handled in apply_camera beside TRIMS. Add room_warm at 150-250 W to TRIMS['chair'] so the walls near the shade take a faint warmth. Check: in the graded frames, the table pool's hue in chair and envelope is within 10° of the doorway interior's hue in corridor.
- **priority:** 2
  
  **camera:** threshold (new)
  
  #### problem
  
  The sequence repeats the door (05-01, 05-06, 07-13) and the corridor (04-19, 05-11) but never crosses from the corridor into the room, so the amber doorway is never answered and 05-01 to 05-02 is a jump.
  
  #### fix
  
  Add CAMERAS['threshold']: loc (0.38, st.Y1 - 0.9, 1.5), aim (0.0, 15.5, st.TOP), lens 35, fstop 5.6, focus 'fx_chair', with LEAF_OPEN['threshold'] = st.VD_OPEN. The ajar leaf and jamb frame the table, the envelope under the pendant and the empty chair, and the room's warm light spills across the corridor floor in the foreground. Tell the editor to use it for 05-06 in place of the door at 1.25x, so the door appears only in 05-01 and 07-13.
- **priority:** 2
  
  **camera:** envelope_high
  
  #### problem
  
  The flap does not read as sealed: the flat 16 mm tip plus the 0.9 mm tip lift draw a dark slot at the apex, and the V rests on hairlines only.
  
  #### fix
  
  In envelope(), replace the top flap's tip pair (-W*0.035, tip[1]), (W*0.035, tip[1]) with a rounded apex: (-W*0.03, tip[1] + 0.005), (-W*0.012, tip[1] + 0.001), (0, tip[1]), (W*0.012, tip[1] + 0.001), (W*0.03, tip[1] + 0.005). Set the tip lift lambda to a constant 0.0004 (glued flat). Add a glue band: a 7 mm strip inset along both flap edges as its own thin flap at 0.0002 proud, using a 'flap' material at 0.93 of its value. No marks or print.
- **priority:** 2
  
  **camera:** envelope_high
  
  #### problem
  
  The table top reads procedural: the scratches run at four fixed angles and form a crosshatch, and three identical cup rings read as stamps. One is tangent to the envelope's corner and two are cut by the frame edges.
  
  #### fix
  
  In detention_corridor_mats.laminate(), loop over 9-11 angles drawn from a seeded random.uniform(0, pi), vary the mapping scale per set ((random 18-40, random 400-900, 28)), and halve the scratch roughness contrast. In materials(), reduce rings to two: drop (0.17, -0.06) and (0.385, -0.06), keep (0.34, -0.13), and make the inner fill 0.3 instead of 0.55 so the rings are faint dried marks, not dark discs.
- **priority:** 3
  
  **camera:** door
  
  #### problem
  
  Generated-model lump at the latch side (x 820-850, y 100-230). The leaf is flat (about 75 graded on both sides), so the rake does not shape it, and the cell through the bars is clutter (a white slatted object, a pale panel, diagonal stripes) rather than a bunk.
  
  #### fix
  
  Hide or delete the prop's latch-side mesh region and build the keeper in Python: a bevelled box(0.03, 0.05, 0.12) with bevel 0.003 on door_steel paint. Raise door_rake from 8 to 18 W and turn it 10° further toward grazing, so the leaf falls about one stop from hinge to latch. Inside the cell, hide the slatted fixture from camera (visible_camera=False) and darken the wall opposite to 0.05 albedo, so only the bunk rail and mattress edge read, as a rim-lit silhouette.
- **priority:** 3
  
  **camera:** corridor
  
  #### problem
  
  The floor wedge (160 graded) and the lit fitting (147) outshine the doorway interior (126). The drain's damp stain reads light and warm instead of dark and wet.
  
  #### fix
  
  In TRIMS['corridor'] drop vd_floor_wedge from 1800 to 1100 W and raise room_warm until the doorway interior measures 150-170 graded. In drain(), make the stain darker (albedo multiplied by 0.6) and lower its roughness to 0.25 so it reads wet, not lit.
- **priority:** 4
  
  **camera:** chair
  
  #### problem
  
  The cool strip of light under the back door is a hard line (90-100 graded) that competes with the envelope. In envelope_high the same strip shows as an out-of-focus bar cut by the top-right frame edge.
  
  #### fix
  
  In back_door(), lower mt.glow('bd under', COOL, 0.12) to 0.05 and bd_under_light from 6 W to 3 W. For envelope_high, set bd_under_light to 0 in its TRIMS, or reframe so the bar is out of frame.
