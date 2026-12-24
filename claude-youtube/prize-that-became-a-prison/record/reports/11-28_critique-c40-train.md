# critique:C40:train

*Helper report, 2026-11-28 02:57 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 5

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Train at 1c9e2c2, mean 5.75. Only a little better than r2 (5.62), and not yet at fern level. Seat is still the best frame: a large, clean stone profile, the face peaking at 214 Rec.709 luma, with the window dark behind it. The aisle now works as a lit island. Dawn's face measures 165 mean and 179 peak, against a floor at 26 and a ceiling at 16, and her head turns into her own window. The builder's claim holds: no pixel reaches 250 in any frame, raw or graded (graded luma maxima 217, 214 and 171). Pixels under 8/255 are 8.6%, 11.4% and 10.0%, which is fine. Three things hold the stage back. (1) The reflection in seat reads as a second passenger in a cap, not as Dawn. It faces the same way she does, its hair dome (44) and face (45) have the same value, so the bun shows as a cap peak, and no light passes through it. Nothing in the image proves it is in the glass. (2) Rack is not a controlled close-up. The case fills only about a quarter of the frame, jammed into the top-left corner with its handle 40 px from the top edge, and Dawn's head is cut by the bottom edge at the eyes. That is the framing fault the brief bans. (3) The carriage is underdressed and too clean. The aisle shows identical rows of seats, one case on the near racks, nothing personal anywhere, and a near-right window crushed to 8.4 mean. The passing lights are hard-ended bars of even thickness that read as shelves or tubes, not motion. On hardware, the side keeper now covers the old pull. But the two caster hubs on the pocket edge render as curled bright hooks that look like a '9' and a '2' at full size, and two faint pale marks peek out at the keeper's right edge. Under the no-letter-like rule, these still need covering.

## answers

1. Aisle eyeline: mostly yes. Her nose points at her own window, and the gaze lands on dark glass with the orange streak at y about 490, so a viewer reads 'turned to the window'. It is marginal, though. The head is about 45 px tall with blank statue eyes, her body is square to the lens, and the lit pale wall pier at x 100-150 pulls the eye just past the glass. It also breaks continuity with seat. apply_camera re-aims her head per camera (AISLE_LOOK in the aisle, LOOK in seat), and LOOK sits 2.8 m ahead, so in seat she looks along the carriage, parallel to the glass, not out of it. In seat she does not read as looking out.
2. Reflection as Dawn through the moving lights: no. The ghost faces frame-left, the same way as Dawn, because LOOK sends her gaze mostly forward along -Y, so the mirror only flips a small x-component. The blurred dome plus bun reads as a cap with a peak, and dome (43.7) and face (45.2) have equal value. Its shoulders and a seat back behind it make it a second traveller seated at the glass. keep_clear removes every streak that crosses the reflected face, so the only light touching it is the bar at y about 600 across its chest. Nothing passes through the face, which would prove it is a reflection. It sits at 2.6 times the glass background (45 vs 17), which is solid rather than faint.
3. Rack as part of the carriage: partly. The rack rail, the rounded window reveal, curtains, linen-topped seats, a far traveller and a strip light at top right all match the aisle. But the seven aluminium bars merge into one black slab, and the case is a different object between cuts: bag_mute makes it 46 in the aisle and 79 in rack, and linen_tone changes per camera too. Dawn's head cut at the eyes at the bottom edge also makes the frame feel like a slip rather than a chosen close-up.
4. Plain case hardware. Aisle: clean. At about 55 px the case shows only the dark keeper and a dim pull mark at the lower right of the pocket, nothing letter-like. Rack: the keeper reads as a plain fabric tab and the two bottom zip pulls are plain metal. But two faint pale marks remain at the keeper's right edge (frame about x 170, y 172-190), and the caster hubs on the right edge (about 388,95 and 390,255) render as bright curled hooks. Enlarged, they look like a '9' and a '2'. Cover them.
5. Zero luminance above 250: confirmed. Graded maxima are 225/219/182 per channel and raw maxima 249/224/246, with no pixels at or above 250 in any frame. Note that rack's brightest point is only 171 luma: the close-up has no specular edge on its subject.

## fixes

- **priority:** 1
  
  **camera:** seat
  
  #### problem
  
  The reflection faces the same way as Dawn, so it reads as a second person beside her, and in seat she looks along the carriage, not out of the window.
  
  #### fix
  
  In train.py set LOOK = Vector((GLASS_X - 1.6, SEAT_Y - 1.0, 1.10)) (about 55-60 deg into the glass instead of 2.8 m ahead). The reflected head then turns back toward the lens as a 3/4 face, mirror-symmetric to her profile. Use the same target for the aisle (AISLE_LOOK = LOOK) and delete the per-camera re-aim branch in apply_camera, so she holds one head pose in all three cuts. Re-solve SEAT_CAM_OFFSET (try (0.70, -0.42, 0.05)) so her profile and the reflected 3/4 face both clear each other, about 250-300 px apart.
- **priority:** 1
  
  **camera:** rack
  
  #### problem
  
  Dawn's head is cut by the bottom frame edge at the eyes, and the case is jammed into the top-left corner at about a quarter of the frame. It is not a controlled close-up.
  
  #### fix
  
  In CAMERAS['rack'], move loc to (0.20, SEAT_Y - 1.05, 1.92), aim to (-1.05, SEAT_Y + 0.75, 1.88) and lens 40 -> 55. The case should then fill about 45-50% of frame width, with its top 80-100 px below the frame top and centred on the upper-left third line, and the racks receding soft to the right. Check that Dawn is either fully out of frame or shows only the crown and bun (frame bottom above her brow). Never cut through the eyes.
- **priority:** 2
  
  **camera:** seat
  
  #### problem
  
  No passing light crosses the reflected face, so nothing proves the ghost is in the glass, and the bun merges with the dome into a cap shape.
  
  #### fix
  
  Add a HERO_STREAKS entry that passes through the reflected jaw: offset (0.0, -0.02, -0.035), dist 18.0, length 10.0, height 0.025, rgb (1.0, 0.62, 0.3), k 1.2. Keep its strength low so the face shows through it (hero streaks already bypass keep_clear). Add a second faint cool streak, offset (0.0, 0.12, 0.07), dist 30.0, height 0.05, so it sits directly behind the reflected bun and outlines the bun as a round knot against light. Raise hair_glass in TRIMS['seat'] to 1.4 so the reflected bun's top takes a small highlight separate from the face plane.
- **priority:** 2
  
  **camera:** rack
  
  #### problem
  
  The caster hubs on the pocket edge render as curled bright hooks that look like a '9' and a '2', and pale marks peek out at the keeper's right edge: letter-like marks under DECISIONS.
  
  #### fix
  
  In rack_case(), cover each caster hub with a plain disc parented to the shell, the same way as the keeper: sk.cyl radius 0.024, depth 0.006, in the 'matte charcoal zipper keeper' material (0.021, 0.023, 0.026), rough 0.89, axis along the hub. Widen the keeper box from (0.057, 0.108, 0.016) to (0.066, 0.122, 0.016) and shift mount +0.004 along the shell so the pale marks at its right edge are covered. Then measure from the 1280 frame: no 3x3 px cluster on the case above 1.6 times its local mean except the zip sliders.
- **priority:** 3
  
  **camera:** all
  
  #### problem
  
  The passing lights are hard-ended bars of even thickness that read as shelves, rack bars or tubes, not as lights smeared by motion.
  
  #### fix
  
  In train_mats.streak, multiply the emission strength by a taper along the quad's length: UV x through a Map Range, smoothstep 0->0.3 and 0.7->1. Give it a brighter core across its height with a soft Gaussian edge (UV y), and add a 10-20% low-frequency noise ripple along x. In outside(), vary hgt by a further x0.5-1.6 per streak, and let about a third of them be short (length 1.2-2.5) so the spacing is irregular. The lower bar at y about 600 in seat must not run parallel to the rack bars: tilt it 1-2 degrees or shorten it.
- **priority:** 3
  
  **camera:** aisle
  
  #### problem
  
  Set dressing is thin and too clean: identical rows of seats, one case on the near racks, nothing personal, and the near-right window crushed to 8 mean.
  
  #### fix
  
  Add 5-6 more st.holdall bags at mixed sizes and tints on rows 3, 5, 6, 8 and 10, both sides. Hang a coat over one seat back (R5 aisle). Put a bottle and a paper cup on a fold-down tray at L6. Skew two linen headrest covers by 2-4 degrees and drop one onto a seat. Vary the curtains (some half-drawn). Add 3 aisle_motion streaks to the near-right windows (side +1, bays 1-2, z 1.1-1.4, depth 8-20) so the right quarter reads as glass at about 15-20 graded, not a dead slab.
- **priority:** 3
  
  **camera:** aisle
  
  **problem:** The dead ceiling takes the top 45% of the frame (mean 16), with dark seat slabs in the bottom 120 rows; Dawn is small.
  
  #### fix
  
  Lower CAMERAS['aisle'] aim z from 2.08 to 1.92 and lens 38 -> 42, so the vanishing point sits near 45% of frame height and her head grows from about 45 px to about 55 px. Keep the two burning fittings of bay 2 inside the frame, not cut by the top edge.
- **priority:** 4
  
  **camera:** rack
  
  #### problem
  
  The case is a different value in the aisle (46) and in rack (79) because of the bag_mute per-camera material switch; the seven rack bars merge into one black slab.
  
  #### fix
  
  Remove the bag_mute switch: set amount to 0.35 for every camera and get any extra aisle restraint from TRIMS['aisle']['bag_edge'] instead. In TRIMS['rack'] keep bag_edge at 1.0, but aim a second thin COOL area (0.03 x 1.5 m, about 6 W, light-linked to the rack_bar_L* objects) along the bars so each tube catches a separate highlight line. The case then reads as resting across bars, and the close-up gets a real specular edge above 180.
