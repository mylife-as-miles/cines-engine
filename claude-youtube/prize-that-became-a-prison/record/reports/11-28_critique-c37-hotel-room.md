# critique:C37:hotel_room

*Helper report, 2026-11-28 02:53 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 5

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

hotel_room_r3 (mean 5.75, lowest materials and cast at 5). It is a little better than r2, but it still would not pass in a fern film. What works now: accept is a real establishing frame. The bed runs on a diagonal, the lamp makes an island, and the title area is clean (graded max 40 against the 41-42 limit, clear of the headboard cap, whose dark band ends at y 155 on the 1920 frame). Both overheads are clean top-down compositions with good falloff, and nothing clips anywhere (no pixel above Y 245). Five things still look amateur. (1) The recurring tote is mustard in accept: graded a/b hue 68.0 deg at chroma 16.9, against the target of 60-65 deg at 13-14. The raw tote is pure orange (RGB 117/57/1, a blue channel of zero). In overhead it is camel (63.5 deg, but chroma 19.4). Only overhead_pre is on target (62.7 deg, chroma 12.4). (2) The city in window looks like cut paper. Pale grey downward-pointing zigzag shapes hang across the near blocks, and beige slabs float on the roofs like cardboard cards. The near and far blocks have the same window-cell size and the same contrast, so there is no depth. (3) Pack crops the glowing lamp shade at the top and right edges of the frame, which the brief forbids. Two pure-white plastic buckles on the duffel are the brightest things in the frame after her hand. The arm is a huge featureless dark sleeve ending in white mitten hands. (4) In overhead_pre the 'bracing' hand reaches far out from the shoulder with its fingers spread. From above it reads as a wave, not as weight. Dawn's crown shows a dark X-shaped seam in both overheads, which reads like a mark and is close to letter-like. (5) Overhead reopens the suitcase that overhead_pre showed closed and full, which undercuts the 'later moment' it is meant to show. Technical: graded pixels below 8/255 cover 21.5% of overhead, 18.5% of overhead_pre and 13.4% of accept. The DECISIONS grade note gives about 8.6% as the fixed average.

## answers

Q1, does pack clearly show the hobo entering the duffel? Mostly, but not clearly. The hobo hangs from her hand by its strap and its lower 15% goes dark, so you can tell it is going down into something. But the duffel's near lip does not overlap the bag. The base ends in a hard, straight horizontal line against a black void (seen in the brightened raw crop), and that reads like a clip, not a bag sinking into a mouth. The duffel's own strap crosses in front of the bag's right side, which helps a little. The two white plastic buckles (one at about 240,445 and one at 680,540 on the 1280 frame) pull the eye away from the action. Verdict: it reads as 'lowering toward the bag', not unmistakably 'into the bag'.

Q2, does the partly zipped packed overhead read as a later moment? Partly. The hobo is gone from the row, the duffel is there with its far end closed, and her right hand is at the pull. Those say 'later'. But the zip line is barely visible at 1280. Nothing burgundy shows in the open end, so the viewer is not told where the hobo went. And the case that overhead_pre showed closed and full is open again, with clothes and tissue in it. Cutting pre to packed, that reads as going back in time or rearranging, not as finishing.

Q3, do the leather and textile cases stay distinct? Yes. In overhead the tote is warm and light (L 40, chroma 19), while the open case and the duffel are near-neutral black (chroma about 2). The satchel separates from the duffel by its shape, gloss and gold clasp. In pack the out-of-focus tote at right is dark ochre (hue 68, chroma 10, L 15) and the case corner is neutral black, so they are distinct there too. In pack the tote reads as an anonymous tan box with studs, not as the tote.

Q4, weight on the mattress in accept: it reads, but only moderately. Around her hip there is a visible basin with a soft rim, and the duvet rises beside her thigh (the 'Dawn at the bed edge' shape key: 6 cm basin plus an 11 mm rim). The tote rests on her knees, not floating. Acceptable, but the dip is shallow for a seated adult at 1280, and the duvet has no fold lines running out from the load.

Q5, both bracing hands in overhead_pre: the hand on the case is good, with curled fingers over the top near the handle. The other hand is not bracing. Her left arm runs out almost level from the shoulder to (x -1.37, y -0.80). From above the whole forearm shows with no foreshortening, and the fingers are spread flat with the wrist bent back. It reads as reaching out or waving. A hand carrying weight sits under or near the shoulder, the arm is foreshortened from above, and the fingers are relaxed and curled.

Q6, distance between the warm room and the cool city in window: there is not enough distance, in colour or in depth. Colour: the lamp shade is hue 55, chroma 11 and the sheer is b -11, chroma 11. But the warm wall around the lamp is almost neutral (chroma 4.0, L 22), and Dawn's head is cool (b -6.4). So the warm side is only the shade itself, not a warm room. Depth: near and far blocks have the same window-cell size, the same contrast and no haze step, so the city reads as a backdrop just outside the glass, not 27 floors up across a harbour.

Builder's claims checked: the accept title rectangle measured a maximum of 40 (99.9th percentile 39, mean 20.3) on a 1920 upscale; it starts 5 px below the end of the headboard cap's dark band. The vertical channel stripes behind it run from 11 to 38: low contrast, but busy behind the serif type. Both overhead shades are inside the frame, but overhead_pre's shade sits only about 3 px from the top edge (rows 3-6 already reach Y 97-114), so it touches the edge in effect. Overhead has about 19 px of clearance. Tote: as above, accept fails (hue 68.0 deg, chroma 16.9), overhead is too saturated (63.5 deg, 19.4), overhead_pre is on target (62.7 deg, 12.4) and pack is too yellow and dark (68.1 deg, 10.0).

## fixes

- **priority:** 1
  
  **camera:** accept
  
  #### problem
  
  The film's recurring tote reads mustard: graded a/b hue 68.0 deg, chroma 16.9 (target 60-65 deg, 13-14). The raw tote is pure orange (RGB 117/57/1). Overhead is camel (63.5 deg, chroma 19.4). Overhead_pre is on target (62.7 deg, 12.4), so the warm duvet bounce in accept (TRIMS duvet_bounce 1.2) is pushing it yellow.
  
  #### fix
  
  In hotel_room_props.PROPS['handbag-tote'], move the hue from 0.53 toward red (try 0.515) and cut sat from 1.0 to about 0.78, so the raw blue channel is no longer zero (aim for raw RGB about 110/60/30). Then measure the graded front panel in every camera with a chroma mask: a/b hue 60-65 deg and chroma 13-14 in accept AND overhead. If accept is still yellow after that, light-link the tote out of duvet_bounce (or drop accept's duvet_bounce from 1.2 to 0.9) instead of greying the texture.
- **priority:** 2
  
  **camera:** window
  
  #### problem
  
  The city looks like cut paper. Pale grey downward-pointing zigzag shapes hang across the near blocks, and beige slabs float on the roofs like cards. Near and far have the same window-cell size and contrast, so there is no depth and no sense of the 27th floor.
  
  #### fix
  
  In hotel_room_city.building_mat, cut roof_light from (0.018 + lip 0.038)*K to about (0.004 + lip 0.010)*K, so roofs go darker than the lit facades. First confirm with a --nocast render that the zigzags are the roof faces. In rooftop_signs, drop the orange (1.0, 0.6, 0.2) entry from pal, or give every sign with y0 < 520 a radiance of 0: after the fog those signs grade to beige cardboard. For depth, lower FOG_BUILDINGS from 1500 to about 700 so the far shore and ridge lift and flatten toward HORIZON, while the near Kowloon towers stay dark with crisp windows.
- **priority:** 3
  
  **camera:** pack
  
  #### problem
  
  The glowing lamp shade is cut by the top and right edges of the frame (top-row mean Y 54 for x > 1080), which the brief forbids. Two pure-white plastic buckles on the duffel are the brightest things after her hand. The hobo's base ends in a hard straight line against a black void instead of sinking under the duffel's lip.
  
  #### fix
  
  Swing CAMERAS['pack'] aim about 6 cm toward -X (or shift_x -0.04) so the shade either sits fully inside or leaves the frame entirely; do not stop halfway. In hotel_room_props.extra_bag, give every buckle or slider material whose base colour value is above 0.5 a charcoal plastic (rgb 0.035, roughness 0.6). Lower hobo_held about 4-5 cm (grip = mouth + Vector((0, 0.015, hobo_apex.z - 0.085))) and ease the near lip 2 cm higher, so the duffel's near lip overlaps the hobo's lower fifth with a lit zip-tape edge (duvet_bounce or a small warm card light-linked to the lip).
- **priority:** 4
  
  **camera:** overhead_pre
  
  #### problem
  
  The 'bracing' hand reaches far out from the shoulder with its fingers spread and the wrist bent back. From above it reads as a wave. Dawn's crown shows a dark X-shaped parting (also in overhead) that reads as a mark.
  
  #### fix
  
  In premarket_poses, move left_target from (-1.37, -0.80) to about (-1.20, -0.93), close beside her hip and under the shoulder, so the arm is near vertical and foreshortened from above. Change articulate_hand('L') to a relaxed weight-bearing curl (f_index (14,16,6), f_middle (16,18,7), f_ring (18,20,8), f_pinky (20,22,9), thumb (12,10,6)) with the fingers closer together. For the crown, pitch the head 15-20 deg further down in both overhead beats (pose 'head' or 'neck'), so the low bun shows and the convergence point turns away from the lens. If the seam stays, smooth the hair mesh's crown inside the stage module for overhead cameras only (do not edit people.py).
- **priority:** 5
  
  **camera:** overhead
  
  #### problem
  
  The 'later' moment is muddled. The case that overhead_pre showed closed and full is open again with clothes and tissue. Nothing shows that the hobo went into the duffel, and the zip barely reads at 1280.
  
  #### fix
  
  In set_beat, show _STATE['closed_case'] for beat 'packed' as well, and hide the open case (the 'case' holder's parts in packing_props) there, so the luggage stays full and closed from pre to packed. Place a static copy of the hobo inside the duffel's still-open end, so a burgundy curve of its strap and top shows in the gap beside her right hand. Strengthen 'duffel zip return' (energy 9 to about 14) so the closed run of the zip shows as a thin highlight from the pull to the far end.
- **priority:** 6
  
  **camera:** accept
  
  #### problem
  
  The bed-foot runner is a large flat dark-grey slab filling the lower right foreground (x 700-1280, y 465-720), with no texture. Pixels below 8/255 cover 13.4% of the frame, and the left nightstand and floor go to pure black.
  
  #### fix
  
  Either swing the accept aim about 0.15 m toward -X, or lower the camera to z 1.2 so the runner shrinks to a thin band. Give the runner material a visible woven texture (hotel_room_mats.woven, scale about 400, bump 0.35) so it reads as fabric, not as a slab. Add a weak warm area light (about 2 W, light-linked to the left nightstand and the floor in front of it) so that corner holds Y 10-15 instead of 0-7.
- **priority:** 7
  
  **camera:** window
  
  #### problem
  
  Warm against cool is carried only by the shade itself. The wall by the lamp is neutral (chroma 4, L 22) and the room does not read warm against the blue city. Dawn's feet are hidden behind the pale runner corner at the bottom of the frame, and that bright slab draws the eye.
  
  #### fix
  
  Raise TRIMS['window']['lamp_spill'] from 0.55 to about 0.9 and the wall_return energy from 15 to about 22, keeping its (1.0, 0.41, 0.17) colour. Target the graded wall around the lamp at chroma 8 or more and hue about 50, while the sheer stays at b about -11. Then raise the camera to z about 1.7 or move WIN_SPOT about 0.25 m toward +Y, so both shoes and their contact shadows clear the runner, and darken the runner corner (light-link it out of lamp_spill).
- **priority:** 8
  
  **camera:** overhead
  
  #### problem
  
  Graded pixels below 8/255 cover 21.5% of overhead and 18.5% of overhead_pre. The carpet pattern and the left nightstand fall into the vignette's crushed black, well beyond the about 8.6% the grade fix in DECISIONS was meant to reach.
  
  #### fix
  
  Add a very low cool fill light-linked only to the carpet and nightstands (an area light of 1.5 x 1.5 m at z 2.4 over x -2.6, energy about 3, colour (0.55, 0.62, 0.8)), so the floor holds Y 10-16 in the graded frame and the diamond carpet still reads. Keep the bed as the clear lit island; do not lift the bed or the exposure.
- **priority:** 9
  
  **camera:** overhead_pre
  
  **problem:** The lamp shade's top rim sits about 3 px from the top of the frame, which reads as touching the edge.
  
  #### fix
  
  Raise CAMERAS['overhead_pre'] shift_y from 0.045 to about 0.035, or move the camera 0.03 m toward -Y, so the shade has at least 15 px of clear dark above it, as overhead does (19 px).
