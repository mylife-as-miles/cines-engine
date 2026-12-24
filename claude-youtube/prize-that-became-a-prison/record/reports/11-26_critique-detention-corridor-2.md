# critique:detention_corridor#2

*Helper report, 2026-11-26 23:53 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 6

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Not pro level yet. All four frames are clean and the ideas are right: one-point night corridor, an empty chair in a lit island, an envelope insert. But only the chair frame would hold up next to fern's cuts or the Leonxlnx stills.

corridor: The left and right foreground walls are crushed. I measured 2-9/255 in the graded frame, and about 40% of the frame is near-black, so the block coursing and dado that carry the place are gone. The floor is the brightest large surface (about 140/255 down the middle). The pool / dead gap / pool rhythm barely shows: the gap is only about 18% darker than the pools (117 against 143). The worn-floor texture reads as blotchy camouflage, and the drain sits on a black blob that reads as a hole, not a damp patch. The visitation door at the vanishing point grades to pale beige, not amber, and the haze greys it out. The meal tray on the near hatch is unreadable: it is just a cup on a dark shelf.

door: The riveted rounded-rectangle frame with 24 dome rivets reads as a ship's porthole, not a detention vision panel. The two left bars render flat black and the two right bars light grey, so they look like two different materials. The tie bar is four floating square blocks. The bunk beyond is an unreadable shelf shape. The hinge has an oversized hex bolt and dark speckle that looks like spatter. The frame's top edge is about 15 px from the top of the picture.

chair: The best frame. The pendant pool, the hard rectangular shadow and the dead-centre empty chair carry the beat. But the table top is hardly brighter than the floor around its shadow, so the island is the floor, not the table. The clock has its own unmotivated fan-shaped hotspot. The table is a thin generic flat-pack top.

envelope: The envelope is cold near-white (raw p99 is 230) with no visible thickness. It has no contact shadow, the 9 mm curl does not show, and it looks pasted on. The flat, untextured grey table top fills about 60% of the frame: the big flat grey foreground slab the brief warns against.

Technical: no clipping and fine grain. The only artefacts are the clock hotspot and some milky haze at the far end.

## fixes

- **priority:** 1
  
  **camera:** corridor
  
  #### problem
  
  Foreground side walls crushed to 2-9/255 graded; about 40% of the frame is near-black, so the block, dado and doors in the foreground carry nothing.
  
  #### fix
  
  Light them with a motivated practical, not fill. In close_cell()/cell_doors(), give the vision panels of the two nearest doors on each side (y below 3 m) a faint cell night light: an area of about 0.2 x 0.1 m, 25-40 W, COOL, placed inside the panel and aimed out across the corridor, so each spills a soft cool patch onto the opposite wall at dado height. Also put a recessed blank-glazed door at the near end wall Y0 behind camera with a 0.3 x 1.8 m, 15 W area leaking along the floor. Target: graded foreground walls at 18-30/255 with mortar lines visible, while the corridor still opens out of darkness.
- **priority:** 1
  
  **camera:** corridor
  
  #### problem
  
  Floor is the brightest large surface (about 140/255) and the pool / dead gap / pool rhythm barely shows (gap 117 against pools 143).
  
  #### fix
  
  In detention_corridor_set.py set FIT_SPREAD from 118 to about 90, and keep fit3 (y=7.0) at 0. In floor_paint, lower bare from (0.13,0.126,0.118) to about (0.085,0.082,0.077) and the path brightening from 1.45x to 1.2x. Raise FIT_W only if the pools then read too dim. Target: the floor in the dead gap at 7 m at or below 50% of the pool luminance at 4.6 m and 9.4 m, with each pool a visible ellipse with edges.
- **priority:** 2
  
  **camera:** corridor
  
  #### problem
  
  The vanishing-point door grades to pale beige, not amber. Haze and the fitting directly above it (11.8 m, level 0.2) wash it out, so the frame's destination is weak.
  
  #### fix
  
  Drop the dying tube fit5 to level 0.06-0.08, or move it to y=11.2 so it does not sit over the door. Add a spot 'vd_floor_wedge' inside the room aimed out through the gap, low (z=0.4), 40 deg cone, AMBER, about 150 W, so a warm wedge of light lies on the corridor floor out of the door for 1.5-2 m. Raise room_warm saturation (AMBER g toward 0.32). Lower the corridor haze density from 0.004 to 0.0025 so the end is not milky. Check that the graded doorway reads orange-amber (R about 1.4x B).
- **priority:** 2
  
  **camera:** door
  
  #### problem
  
  The panel reads as a ship's porthole: a rounded frame with 24 dome rivets. The bars are inconsistent (two black, two light), the tie bar is four floating blocks, and the bunk beyond is unreadable.
  
  #### fix
  
  In window_frame(): drop to a flat welded steel frame about 50 mm wide with corner radius about 0.012 m, and either no rivets or 8 small countersunk bolt heads (5 mm dome). In cell_bars(): replace the per-bar square blocks with one continuous flat tie bar 40 x 8 mm through all four bars, bevel 1.5 mm. Light the left two bars: raise cell_close_night to 120-150 W and move it so it rims the bars from inside, or swing door_rake 8-10 deg so the inboard bars catch it. Make the bunk read: a mattress box 0.1 m thick with a folded grey blanket, rim-lit by cell_close_night, its edge level with the tie bar.
- **priority:** 2
  
  **camera:** envelope
  
  #### problem
  
  The envelope is cold near-white with no contact shadow and an invisible curl, and looks pasted on. The flat untextured table top fills about 60% of the frame.
  
  #### fix
  
  In envelope(): raise the curl to h += 0.02 * max(0, 1 - q/0.065)**2 (about 20 mm over 6.5 cm), and solidify the body to 0.8 mm so its edge shows. Set the paper albedo to a warm (0.68,0.64,0.56), roughness 0.85, with a fine fibre noise bump (scale 800, strength 0.02). Offset pendant_pool 0.15 m toward -x/+y so the curl and edges throw a visible shadow on the table. Give the table top material laminate wear: fine scratches, a dried cup ring, edge chips, roughness variation 0.45-0.7. Either drop the camera to z=0.95 and aim at the envelope so the table is under 40% of the frame and the empty chair larger, or let the pool fall off to under 35% of its centre value at the frame edges.
- **priority:** 3
  
  **camera:** chair
  
  #### problem
  
  The table top is barely brighter than the floor round its shadow, so the lit island is the floor. The clock has an unmotivated fan-shaped hotspot. The table is a thin generic top.
  
  #### fix
  
  Lower PEND_W from 180 to about 90 and narrow pendant_pool's cone from 56 to about 40 deg, keeping POOL_W 300, so the table top is at least 1.6x the surrounding floor. Set clock_kick to 0.6-1.0 W with spread 90, or delete it and let the clock read by pendant spill. In table(): make the top 35 mm thick with a steel apron, and add four floor flanges (0.1 m square, 6 mm, 4 bolts each) so it reads as bolted-down institutional furniture.
- **priority:** 3
  
  **camera:** corridor
  
  **problem:** Floor wear reads as camouflage blobs, and the drain's damp patch is a black hole.
  
  #### fix
  
  In floor_paint, stretch the wear noise along the walking direction (multiply world Y by 0.2 before the pit and big noises) so it forms long scuffed streaks, and raise pit scale from 26 to 45. Make the damp patch only about 20% darker than the paint, roughness 0.25, radius 0.3, with a soft noise edge, not a near-black blob. Sink the drain frame 2 mm and add a 3 mm dark gap round it.
- **priority:** 3
  
  **camera:** door
  
  #### problem
  
  The hinge has an oversized hex bolt and spatter-like chips. The door leaf is uniform flat grey and identical in value to the wall. The frame's top edge is crowded against the top of the picture.
  
  #### fix
  
  Replace the hinge with a barrel knuckle about 25 mm in diameter and 120 mm long, with a flush leaf and 4 countersunk screws; remove the dark speckle decal. Give the door paint a slightly different hue and value from the wall (e.g. blue-grey 0.16,0.19,0.21 against wall 0.22), with polished wear round the panel edge and handle. Aim the camera about 4 cm lower, or use lens 36, so the frame's top has at least 40 px clear.
- **priority:** 4
  
  **camera:** corridor
  
  **problem:** The meal tray on the near open hatch is unreadable: the cup reads, the tray does not.
  
  #### fix
  
  Raise the hatch slot light to about 15-20 W. Turn cd0_tray about 20 deg so its compartments face the camera, and lift the tray plastic to val about 0.35 (0.32,0.3,0.27) so it reads against the dark door. Add a spoon and a covered bowl for silhouette.
