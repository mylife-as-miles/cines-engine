# critique:C38:home

*Helper report, 2026-11-28 02:58 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 6

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4

**story_read:** 6

**technical:** 5

**pro_level:** False

## verdict

The cold half of this set is close to fern level. In dining_gene, dining and chair_gene -> chair the blind light carves Gene and the empty chair, and the striped wall shadow that loses Gene's head is a good device. The match is clean: the raw diff of chair_gene against chair changes only Gene and his shadow (10.8 % of pixels), and the Void chair's silhouette lands within a few pixels of the home chair. The warm half is not at that level. dining_family shows two near-identical statues in the same brown jacket (graded L 59 vs 47), both pressing ten spread fingertips on a bare table. It reads like a meeting or a seance, not a family dinner. The table holds only the bowl that will still be there in 2026. Technically the key shot breaks a hard requirement. In chair and chair_gene the bottom of the end-wall stripe patch falls inside the date super's box (1280 frame x 86-373, y 586-626). Columns 312-359 average 107/255, peak 119, and the box std is 20, where it must be plain. Kitchen is the older frame: 31 % of its right third grades below 8, the forearm floats above the table and the finger hovers. Not pro yet. Fix the date box and the family blocking first.

## answers

1) Do Gene and Tim read as sharing a moment under the pendant? Not yet. The warm light works as an island: the table middle is 92 graded, the near end 54, the end wall 22, and the frame's mean R-B is +8 against -10 in the cold shots. But nothing in the frame shows a moment. The eyelines roughly meet (Gene's head is turned -25 degrees, Tim's +18). Everything else mirrors: the same sit-up-straight pose, the same spread-finger claws on the wood, the same casualsuit05 jacket, and similar size and age at this scale (Gene's face is 116 graded, Tim's 137, so the younger man is the brighter subject). There is no food, glass, plate or touch, so the "warm family" beat rests on colour alone. The pendant is never in frame: its shade bottom sits at z 1.77, which projects to about y -120, so "under the pendant" reads only as warm light from above. That is acceptable, but then the people have to carry the warmth. 2) Does the cold solitary shot feel like the same room later? Same room: yes, without doubt. The camera, bowl, chairs, blinds and radiator are identical; Tim's chair is pushed back in; the light is cold and striped; Gene's long shadow sits on the end wall. "Later" is weak. Nothing has aged or changed except the light, the empty chair_s2 and Gene's age morph (0.80 -> 0.95, which you cannot see at this size). He wears the same jacket, the same pose and the same claw hands as in 2014, so it reads as the same evening with the lamp switched off, not years on. 3) Does Gene's disappearance read across the matched chair cut? Mostly yes. The geometry is identical, the stripes are identical, and his wall shadow vanishes with him, which is the strongest part. Two things weaken it. (a) Gene perches on the front of the seat, his back about 75 px (roughly 15 cm) forward of the backrest, so the top rail and slats are fully visible and lit even while he sits there. The cut therefore reveals empty air in front of the chair, not "his" chair. (b) After the cut the brightest thing is the wall patch (97 graded), not the chair: the back averages 53 and the seat 39, darker than the wainscot behind it at 60. The eye lands on the wall, and the patch also fouls the date box. The Void chair continues the match well. 4) Seated hand contact at native size: there is contact. Fingertips touch the top with matching reflections; nothing floats or pierces. The problem is the gesture. All four hands in dining_family and both in dining_gene are high-wristed claws with the fingers fanned, palm heels about 1.5-2 cm off the wood, pointing straight ahead. At 40 px per hand, people at dinner do not hold their hands like that. In chair_gene the right hand draping along the table is fine. 5) Blind-light stripes at native size: crisp and convincing on the end wall, the floor round the chair's feet, the chair back (103 lit vs 61 unlit on the stile) and Gene's head and jacket. On the dining table top they are soft and low-contrast, 33-49 graded, about 1.4:1. They read as faint banding rather than slat light, which is the weakest place for them because the table is the room's main surface. 6) Kitchen (older frame, beat Ch 02): it needs a visible contact action and a readable room. The right third is 31 % below 8. The forearm floats about 5 cm above the table, and the index finger points down at nothing behind the lid.

## fixes

- **priority:** 1
  
  **camera:** chair (and chair_gene, identically)
  
  #### problem
  
  The bottom of the end-wall stripe patch falls inside the JANUARY 25, 2026 date box. Frame columns x 312-359 (1280 frame), y 586-626, average 107/255 with a peak of 119, and the box's std is 20 when it must be plain.
  
  #### fix
  
  In home.py add per-camera street aims so the patch slides away from the camera along the end wall (it moves right and up on screen): STREET_CAM['chair'] = STREET_CAM['chair_gene'] = dict(d=STREET['d'], target=(4.45, -0.15, 0.66)). apply_camera already moves 'street' and 'street_hero' from STREET_CAM. If moving the target alone does not clear the box, also add a shadow-only flag named 'chair_date_flag': a plane at x=4.97 covering z 0-0.32 and the patch's lower y span, with visible_camera, visible_diffuse and visible_glossy False and hide_render toggled on only for framing 'chair'. Re-render both chair cameras and check that the graded box x 86-373, y 586-626 has max < 45 and std < 6. Check that the two frames still differ only where Gene is (raw diff above 6 must stay under about 11 % of pixels).
- **priority:** 2
  
  **camera:** dining_family
  
  #### problem
  
  Gene and Tim mirror each other: high-wristed claw hands with ten spread fingertips pointing ahead, upright symmetric torsos. It reads as a formal meeting, not a shared family moment.
  
  #### fix
  
  In family_member(), stop using the same wrist target for both men and both hands. Tim2014: give him a glass or mug (lathe one in home_set and place it only in the warm layout) and put his right wrist at (hip.x - 0.05, elbow_y - 0.20) so the hand closes around it. Use articulate_hand with f_index (25,30,20), f_middle (30,35,25), f_ring (35,40,30), f_pinky (40,45,35), lean his chest 8 degrees toward Gene and set head (8, 22). Lay his left forearm flat along the edge: wrist about 0.12 m inboard, palm down, pitch_limit 8, so the heel rests on the wood. Gene2014: lean forward (torso 12, chest 14), reach his near hand toward Tim with the wrist at about (hip.x + 0.18, elbow_y - 0.32) and rotate it 25-30 degrees inward. Curl the fingers 15-25 degrees with no fan (f_index (15,18,12) ... f_pinky (22,25,18)). Optionally raise the head so the face tilts up a few degrees, as if mid-laugh. Check the hands at native size in dining_family: no two hands should share a silhouette.
- **priority:** 3
  
  **camera:** dining_family / dining_gene
  
  #### problem
  
  There is no dinner on the warm table, so the only sign that time has passed is the light. The bowl sits in the same place in both eras.
  
  #### fix
  
  In home_set build a warm-only dinner group named 'd_dinner': two plates (lathe, matte stoneware like M['bowl'] at val 0.8) at Gene's and Tim's places, two tumblers (glass, roughness 0.05), a serving dish with a lid near DT, two folded napkins (box with a 3 mm bevel, cloth()), and fill d_bowl with a few fruit spheres. In family_layout() set each object's hide_render = not warm, as is already done for the bulb. In the cold layout leave only the bowl, now empty, moved 0.25 m toward the foot, and one mug at Gene's place. Keep the head end of the table clear in both so the stripes there stay readable.
- **priority:** 4
  
  **camera:** dining_family, dining_gene, chair_gene
  
  #### problem
  
  Gene and Tim are clones in tone and garment, both in male_casualsuit05 (graded jackets 59 vs 47). Gene at 0.95 looks no older than Gene at 0.80.
  
  #### fix
  
  In family_layout() pass suit='male_casualsuit01' (or 03) for Tim2014 with tone (0.05, 0.055, 0.065) charcoal. Keep Gene in casualsuit05 but lighten him to an oatmeal (0.2, 0.18, 0.15) so the father reads lighter and older than the son. For Gene2026 make him visibly older: weight 0.30, torso (14,0), chest (16,0), head (18,-6) bowed, shoulders dropped (upper_arm_fk rolled 5 degrees forward). Use hands different from 2014: one hand resting palm-down beside the mug, the other in his lap (wrist below the table edge), so the cold shot is not a re-light of the warm pose.
- **priority:** 5
  
  **camera:** chair_gene
  
  #### problem
  
  Gene perches about 15 cm forward of the backrest, so the chair's top rail and slats are fully visible while he sits there. The cut reveals air in front of the chair instead of uncovering his chair.
  
  #### fix
  
  In family_member() reduce the Gene-only forward shift (hip.y + 0.10) to about +0.01 and torso lean 8 -> 4, so his back meets the backrest. Re-solve rest_hand_on_top for the new reach: elbow toward the table edge, forearm along the top. Check in the chair camera that his jacket covers at least 60 % of the slats between y 260 and y 460 and that his seat sits on the cushion with no gap in the raw frame. Keep the chair's transform unchanged so the cut to chair and to the Void chair stays matched.
- **priority:** 6
  
  **camera:** chair (and chair_gene)
  
  #### problem
  
  In the empty-chair close-up the wall patch (97 graded) outshines the subject (chair back 53, seat 39, darker than the wainscot at 60), so the eye goes to the wall before the chair.
  
  #### fix
  
  In TRIMS['chair'] add 'street': 0.75 and raise 'street_hero' from 2.0 to 2.8. The hero light is linked only to chair_head, so the chair's lit stripes rise toward 120 graded while the wall patch drops toward 75. Because both cameras use framing 'chair', the matched pair changes together. Target: chair top-rail stripe peaks above the patch mean, and the date box still clean.
- **priority:** 7
  
  **camera:** dining, dining_gene
  
  #### problem
  
  The blind stripes on the table top are soft and low-contrast (33-49 graded, about 1.4:1), while the same light cuts crisp stripes on the wall, the floor and Gene.
  
  #### fix
  
  Raise the table top's roughness to about 0.6 and its base value by about 1.3x, without greying it, so the wood takes more diffuse slat light and less sky reflection. Alternatively light-link a weak twin of 'street' (0.5x) to the dining-table top only, as already done for chair_head. Lower d_sky_end's contribution on the table (aim it 0.3 m lower toward the foot chair) so the stripes reach about 2.5:1. Check a column through the table at x 500-600 in the graded wide.
- **priority:** 8
  
  **camera:** kitchen (and the queued kitchen angles)
  
  #### problem
  
  31 % of the right third grades below 8 (a dead void). Dawn's right forearm floats about 5 cm above the table, and her index finger points down at nothing behind the lid.
  
  #### fix
  
  In arms_on_table() drop the right elbow onto the table edge (elbow z = K_TOP + 0.035) with the forearm resting on the top. Put the fingertip on lap_trackpad (wrist about 0.06 m behind the trackpad centre, index curled 10 degrees, the other fingers 30-40). Raise FRIDGE_SPILL from 1.0 to about 2.5 W, or add a 0.3 W cool kicker on the fridge door edge, so the right third holds 12-20 graded with the door edge and handle readable. Check in kitchen_wide and kitchen_over that the hand touches the trackpad.
- **priority:** 9
  
  **camera:** dining_family
  
  #### problem
  
  The rug's corner at the bottom edge (x 900-990, y 665-715) grades 28 against 12-22 for the floor round it. It is a pale wedge cut by the frame edge, pulling the eye down.
  
  #### fix
  
  In the family layout darken the rug's material value by about 0.6, or set the d_rug object's visible_diffuse so the warm pendant does not lift it, keeping it below the surrounding floor. Alternatively pull RUG length in by 0.15 m so its corner leaves the frame.
- **priority:** 10
  
  **camera:** chair / Void chair
  
  **problem:** satin_wood re-textures the prop's padded cushion as lumpy walnut. In the close-up it reads as a melted wooden seat.
  
  #### fix
  
  In home_mats.satin_wood, skip the material slot used by the cushion faces: detect it by the material name from the GLB, or by faces whose normal z > 0.8 between seat_z 0.43 and 0.53. Give that slot a dark leather (base 0.06, 0.045, 0.035, roughness 0.55, a fine bump). Because void_stage.build_chair also calls satin_wood, the change carries over to the Void chair automatically and the cut stays matched. Tell the void_stage owner before re-rendering.
