# critique:C56:tim_desk

*Helper report, 2026-11-28 17:03 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

tim_desk r4 (mean 5.4, lowest 5): not yet fern level. The set is now one consistent room. I projected the monitor (0.58, -0.187, turned 202 degrees), the lamp, the mug, the frame, the phone and the tray into all four cameras, and they sit where they should in each angle. The window wide is the best frame of the stage, and the letters overhead is a good insert. Two things still stop the four angles cutting as one sequence.

1. The monitor plate is a prop insert, not coverage. It is shot from standing height behind an empty chair, at f/8, with no Tim. The screen fills only 32 % x 35 % of the frame, in the upper left. The lamp's bulb is the brightest thing in the frame (graded 218, against about 125 on the screen), and the whole plate sits about one stop above the other angles: mean luma 41.0, against 25.0 (desk) and 27.0 (window).

2. The lamp changes colour between angles. Only the writing angle uses lamp_spot colour (1.0, 0.195, 0.013); the others use st.WARM. Lamp-lit pad paper has saturation 0.31 in desk and 0.27 in letters, but 0.14 in window and 0.14 in monitor.

All four frames are clean of clipping (max 226; 0 % at or above 250) and of text. Two problems remain: desk still crushes 20.6 % of its pixels below 8/255, and the airmail chevrons put red on the desk, which the red-only-on-the-seam decision forbids.

## answers

Q1. Does the monitor belong to the same warm desk as the writing and window angles?
- **Props and positions: yes.** In my projection, the monitor housing falls at x 524-757 / y 217-380 in the 1920 window frame, which matches the render. It sits left of the lamp in both the window and monitor angles, and the mug, photo frame, phone and tray agree across all four frames. The laptop is gone from the code.
- **Colour: it matches the window, but not the writing angle.** Lamp-lit pad paper (top 20 % of the patch, graded) measures:
  - desk: rgb 146/115/101, saturation 0.31
  - letters: saturation 0.27
  - window: rgb 194/176/167, saturation 0.14
  - monitor: rgb 150/136/129, saturation 0.14

  The cause is in apply_camera: lamp_spot.color = (1.0, 0.195, 0.013) is set for "desk" only. A cut from writing to monitor reads as the bulb being changed.
- **Level: the monitor plate is the outlier.** Mean luma is 41.0, against 25.0 (desk) and 27.0 (window). The painted apron under the sill is a neutral flat slab, luma 42.5 with R-B -0.6, while the desk's back wall is 27.7. This is the "big flat grey slab" the brief warns about. It comes from TRIMS monitor room_fill 5.0 with exposure -1.0.
- **Your 43.3 % figure.** I cannot reproduce it. On the graded monitor.jpg, with the matte excluded (mask < 0.01), 79.3 % of pixels above luma 60 have R-B > 10. That percentage is dominated by the lamp pool, so it is the wrong test: the cool grey wall and sill mass is what reads as not warm.

Q2. Which structural issue remains most visible?
- **The monitor angle has no Tim and no point of view.** The camera stands at (0.42, 0.95, 1.40), behind and above an empty chair. The testimony would play to an empty room, while every other angle shows him writing with the screen idle at 0.035.
- **It is not fern's over-the-shoulder at the monitor.** The screen is too small for C-SPAN to read on a phone: 405 x 238 px of 1280 x 720. The lamp head, with the bulb facing the camera, is a bigger and brighter shape than the screen.
- **Second:** the lamp hue jump between desk and the other angles (Q1).
- **Third:** the desk angle is still crushed. 20.6 % of its pixels are below 8/255 and 42.4 % below 16, against the 8.6 % average that grade A was fixed to. Letters is at 13.3 % below 8/255.

Your measurements:
- **Window gap:** confirmed. On columns 620-680, the screen face (luma 23) ends at y about 352-362, the bezel runs to about 395-404, and the crown starts at about 406-414. Screen to crown is about 50-55 px. Measured from the bezel's lower edge to the crown it is smaller.
- **Window warmth:** 80.0 % of pixels above luma 60 meet R-B > 10. Confirmed.
- **Clipping:** confirmed. Max is 158 (desk), 187 (letters), 218 (monitor) and 226 (window), with 0 % at or above 250.
- **Marks:** there is no text. However, the airmail chevrons (tim_desk_mats.airmail, red (0.4, 0.07, 0.06)) show clearly as red in letters: hue 10, saturation 0.39, 3.6 % of the bundle's area. DECISIONS says red appears only on the seam.

Plate quality:
- **Matte:** clean. Its edges go from 0 to 1 within 1-2 px, all four corners are in frame, and the raw panel is flat (std 0.46).
- **Glass pass:** faint and warm (mean about 6/255 over the screen). Good.

Under a slow 5-10 % push:
- **Monitor:** the screen corners stay in frame (top-left 268,103 goes to about 231,77 at 10 %). However, the round light in the night backdrop seen through the blinds, at about (745, 17-65), crosses the top edge mid-push: a bright practical cut by the frame.
- **Window:** safe. The 50 px gap grows with the push. For depth parallax, the head (about 2.5 m) sits only 0.084 1/m in front of the monitor (about 3.1 m), so a 5 cm boom shifts them about 7 px against each other. Keep moves to pushes and horizontal drifts.
- **Desk:** the monitor housing projects to x -17 to -173, just outside the left edge. Any leftward drift or pull-out from a still has no pixels to reveal there.
- **Letters:** safe. The tray sits 33 px from the top edge.

Tim's writing hand (planned Cycles close-up):
- **Grip:** at 720p the right hand reads as a clenched fist. The pen comes out under the little finger, with no visible thumb-and-index grip on the barrel.
- **Free hand:** the left hand lies flat, with parallel, mitten-like fingers.
- **What the beat needs:** its own close camera; a tripod grip with the nib in contact; enough subdivision on the hands to hold up at 100 mm; and an ink trace that can never read as letters.

Note: stages.json has no "tim_desk" entry, so I could not read the stage's brief. The module docstring calls the desk camera "from his right front", but loc x = +1.33 is his left side.

## fixes

- **priority:** 1
  
  **camera:** monitor
  
  #### problem
  
  Empty-desk insert from standing height with no Tim. The screen fills 32 % of the frame width and the lamp dominates, so it is not coverage that cuts with the writing angles.
  
  #### fix
  
  Re-stage it as fern's over-the-shoulder at the monitor:
  - Set CAMERAS['monitor'] to cast=True, loc about (0.30, 0.82, 1.30), aim at st.MONITOR (0.58, -0.187, 1.177), lens 45, focus fx_monitor, fstop 4.0.
  - Add a 'watching' pose variant in apply_camera for this camera: UPPER head (8, 28) turned toward +X, chest (10, 6), both forearms resting with no pen (hide the pen and show pen_desk).
  - His dark left shoulder and ear should fill the lower-left third, defocused.
  - Check in monitor.corners.json that the screen fills 45-55 % of the frame width and that no part of Tim comes within 40 px of any matte edge.
- **priority:** 1
  
  **camera:** desk
  
  #### problem
  
  The lamp changes colour between angles: lamp-lit pad paper has saturation 0.31 in desk and 0.27 in letters, but 0.14 in window and 0.14 in monitor.
  
  #### fix
  
  Make all four cameras share one lamp colour:
  - In apply_camera, delete the desk-only lamp_spot.data.color = (1.0, 0.195, 0.013) and use st.WARM for every camera.
  - Set room_fill_colour to one value for desk, window and monitor.
  - Raise the warmth of st.WARM, or lower it, until lamp-lit pad paper in all four graded frames measures saturation 0.20-0.25 at hue 20-26 (top 20 % of the pad patch).
  - Re-render desk, window and monitor together, so the four finals come from the same commit.
- **priority:** 2
  
  **camera:** monitor
  
  #### problem
  
  The plate is about one stop hotter than the set (mean luma 41.0 vs 25-27). The apron under the sill is a neutral flat grey slab at luma 42.5, and the lamp bulb (218) outshines the screen.
  
  #### fix
  
  Bring the plate down to the set's level and kill the bulb hotspot:
  - In TRIMS['monitor'], set room_fill 5.0 to 1.8 and lamp_spill 3.5 to 2.0.
  - Set CAMERAS['monitor'] exposure from -1.0 to -1.3, so the apron wall lands at luma 24-28 and leans warm (R-B > 3) from 'lamp wall return'. Light-link that return to the window wall in this camera, not only room_wall-x.
  - For this camera, scale the lamp_bulb material emission and lamp_glow by 0.5, so the bulb peak stays below the composited screen level (about 130 raw).
- **priority:** 2
  
  **camera:** monitor
  
  #### problem
  
  A round lit shape in the night backdrop, seen through the blinds at about (745, 17-65), sits 17 px under the top edge. A 10 % push cuts it.
  
  #### fix
  
  In apply_camera('monitor'), clear that light out of the top band:
  - Set bpy.data.objects['night'].visible_camera = False, or move that emissive window of the M['night'] backdrop.
  - Alternatively, tilt the aim down 0.05 m, so no backdrop light lies within 80 px of the frame top.
- **priority:** 3
  
  **camera:** desk
  
  #### problem
  
  Crushed blacks: 20.6 % of pixels are below 8/255 and 42.4 % below 16. The monitor housing sits 17-173 px outside the left edge, so a drift reveals nothing.
  
  #### fix
  
  Lift the shadows and give the plate room for drifts:
  - Raise TRIMS['desk'] 'lamp wall return' from 1.5 to 2.5 and night_glow from 1.5 to 2.2, or set the desk exposure to -1.3. Target under 9 % below 8/255 on the graded frame.
  - Render the final with 8 % overscan (sensor_width 36 * 1.08, res 1382x778), so a left drift has rendered pixels. Check that the monitor bezel either stays out of frame or enters as a whole dark shape, not a sliver.
- **priority:** 3
  
  **camera:** letters
  
  #### problem
  
  The airmail chevrons put saturated red on the desk (hue 10, saturation 0.39), which breaks DECISIONS' rule that red appears only on the seam.
  
  #### fix
  
  In tim_desk_mats.airmail, change the red bar colour (0.4, 0.07, 0.06) to a muted navy-grey (0.10, 0.11, 0.16), or drop it to the white ground. Keep the blue (0.06, 0.1, 0.32) bars, so the border still reads as airmail.
- **priority:** 4
  
  **camera:** desk
  
  #### problem
  
  The writing hand reads as a fist, with the pen coming out under the little finger, so it is not ready for the Cycles writing close-up.
  
  #### fix
  
  Pose a real grip and build the insert camera:
  - In CURLS['R'], relax f_index to (8, 18, 10) so it lies along the barrel, f_middle to (22, 40, 20) so it supports the pen from below, and THUMB_CURL['R'] to 25, opposing the index.
  - In grip_pen, set the pen 45-50 degrees to the page and leaning back over the first knuckle, with the nib touching the sheet (tip z = TOP + PAD_H).
  - Add a 'hand' camera: lens 100, about 0.35 m from the nib on the lamp side, fstop 2.0, focus on the index knuckle.
  - Give the hands a level-2 subdivision for this camera.
  - Animate the ink as one growing curve (bevel 0.0003, ink material) that makes a continuous wave, never letter shapes. Keep the nib's leading edge just outside the focus plane.
- **priority:** 5
  
  **camera:** letters
  
  #### problem
  
  From straight above, the photo frame at the top centre reads as an ambiguous dark slab with a metal edge (it looks like a stapler or a phone stand).
  
  #### fix
  
  Move the overhead camera's aim 0.04 m toward +Y, so the frame is cut by the top edge, or turn photo_frame(-0.12, -0.19, 121.0) to about 150 degrees, so its strut and hardboard back read as a picture frame from above.
