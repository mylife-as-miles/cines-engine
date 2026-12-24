# critique:C32:hotel_room

*Helper report, 2026-11-27 17:34 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 5

**cast:** 5

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

Better than r1, but not fern level yet. Mean 5.5. The two worst r1 problems are mostly fixed. Pack is no longer mud: 22.6% of graded pixels are below L20, against 53% before. The overheads now fall off from the lamp: the duvet is L132-139 by the lamp and L57 at the foot. In window, Dawn is larger, on the right third, and her head (L44) is now brighter than the sky behind it (L33). Accept is a good new establishing frame: a diagonal bed, a lamp island and a clear subject. Overhead_pre states the 'luggage full' idea plainly: one closed case and three gifts, with no extra bag yet.

What still makes it look amateur:
(1) The hands. In pack, the gripping hand is a white plaster fist (L95 against a sleeve of L26) with no fingers you can read. In overhead_pre, the right hand hovers splayed beside the case instead of resting on it, and the left hand, seen from straight above, reads as sitting on her own shoulder.
(2) Pack does not show 'into'. The duffel's eased mouth faces Dawn (BAG turn 180), so the camera sees the duffel's closed top, and the burgundy bag hangs beside it.
(3) Continuity. The open case in overhead is drawn as a hard shell: black rounded rims and a teal lining tray. The closed case in overhead_pre is the soft charcoal case with its front pocket. They read as two different suitcases.
(4) The bed is still made of foam. Pillows are rigid slabs: in accept and pack they are tilted wedges with crisp edges. The duvet edge has a regular sine scallop.
(5) The tissue still reads as paper. tissue_fresh on the runner reads as a page with a curled corner, which is the wrong signal in an investigative film. The other sheets read as plaster. There is also a pale blank notepad card on each nightstand.
(6) Both overheads cut the lit lamp at the top-right corner, and the raw frame clips there (about 3,300-3,800 px at 250 or more). The brief forbids cutting a bright fitting at the frame edge.
(7) The near city still reads as CG. Seen from above, the dark roof diamonds over lit facades make rows of black funnels and teeth. The windows are large, even squares, and there is no street glow.
(8) Gift colour. The satchel is black, the same black as the extra duffel it stands next to (satchel L22-44 neutral, duffel L26 neutral). In accept, the burgundy shoulder bag is crushed to L10 and reads black, so the three gifts read as tan, black, black.
Nothing letter-like is in frame. The signs are blank and the notepads are blank. The bun seen from above leaves a small cross-shaped crease on the crown; it is not a glyph, but it is an odd mark.

## answers

1) Accept: Dawn's weight on the mattress. It does not read yet. The 'Dawn at the bed edge' shape key is a 46 mm Gaussian with radii of 0.29 x 0.26 m. That is so broad and shallow that on screen the duvet beside her hip is a smooth, unbroken plane (L92): no dish, no creases running out from her seat, no rim and no shadow line where the skirt meets the cover. duvet_bounce at 2.5x in accept flattens what little gradient there is. She also sits with her thighs sloped steeply (sit_legs 57) and her knees well below her hips, so she reads as perched on the edge rather than sinking in.

2) Accept: both hands on the tote. Yes. Both hands are on the handles at their apex. The screen-left hand shows curled fingers around the strap, which is a real improvement. The screen-right hand is a closed fist over the other side. The tote's base bears against her thighs, so it is supported and not floating. Caveats: the hands (L98) are the second-brightest thing after her face (L146) and still read as white gloves. The tote is a little yellow for cognac: graded hue about 29 and L75, against the evidence table's hue 22 and L51. Its raw colour is a saturated orange (138, 74, 12).

3) Overhead_pre: one closed case and three separate gifts. Yes on both counts. There is one closed charcoal case with its handle up, no extra bag, and the satchel, tote and shoulder bag stand apart in a column with clear gaps. Problems:
- The shoulder bag sits on the seam between the duvet and the runner, half on each, and reads only as a dark blob (L23).
- Dawn's right hand hovers, splayed, beside the case's left edge instead of resting on its top.
- From directly above, her hanging left hand reads as resting on her own shoulder.
- The lamp is cut at the top-right corner and clips in the raw frame.

4) Pack and overhead as different beats. They do not tell different beats. Both cameras use beat="pack": the same pose snapshot and the same hobo placement. They are a wide and an insert of one instant. Overhead shows the hobo in the duffel's mouth with both fists at it; pack shows the same bag hanging from the same fist. The only real progression is in the props around it: the case is now open, there is tissue, and the tote is stuffed. In the edit that is acceptable as coverage. As a separate beat it is redundant, and from overhead it still reads as rummaging. SCRIPT_V2 chapter 03 uses only pack, so overhead is the one to change.

5) Window: Dawn at the curtains against the warm room and the city. Against the city, yes. Her head (L44) has an edge against the sky (L33). Her dark suit (L9) is a clean silhouette against the windowed towers (L30). The arm drawing the sheer reads dark against the lit voile (L65).
Against the room, she does not need to: she never overlaps it. But the room is not warm. The wall is neutral (L37, saturation 0.05), and only the lamp shade (hue 23) and its cone on the headboard carry warmth, so the warm/cold split is thin. Her bare stone calves (L37) are still the brightest part of her below the head. The flat grey bed foot at the bottom (L45) and the large empty wall from x 380 to 560 are dead area.

6) Chapter title area on accept (x 138-560, y 110-290 on the 1920 frame; x 92-373, y 73-193 on this 1280 render). It is plain enough for light type: mean L22, std 6.6, 95th percentile L34, max L42. The headboard channels are low-amplitude (columns differ by about 0.6 L on average). Dawn's head starts at about x 698 (1920), roughly 140 px clear of the box. One caution: the headboard's top rail is a dark horizontal band (L10-14) crossing the box at about y 128-155 (1920), with the lighter wall above it (L28-30). Do not set the hairline on that edge, or it will read as doubled.

7) Gift colours against every other bag in the film.
- Satchel (black) matches the extra duffel (black nylon), which stands beside it here and appears in checkin_hall, baggage_belt and inspection_room. Measured graded, both are neutral black. It also sits close to the charcoal dawn-suitcase.
- Shoulder bag (burgundy) matches baggage_belt's oxblood_case, tint (0.055, 0.013, 0.012).
- Tote (cognac) is close to baggage_belt's tan_case, tint (0.12, 0.08, 0.045).
- This stage's hidden 'hotel bag charcoal' and kraft carriers are near the satchel and tote colours. They are not visible in any camera, so delete them or keep them hidden.
- hongkong_street's display pieces (slate blue, warm stone, olive) do not clash with the gifts.
This is a decision for the whole film (see the fixes).

## fixes

- **priority:** 1
  
  **camera:** pack
  
  #### problem
  
  Two problems. 'Into the bag' does not read: the duffel's eased mouth faces Dawn (BAG turn 180, mouth toward world -Y), so the camera sees the closed top, and the burgundy bag hangs beside the duffel. The gripping hand is a white fist with no readable fingers (L95 against a sleeve of L26).
  
  #### fix
  
  Show the opening. Either turn BAG to about 150 so the eased lip faces the camera, or raise and steepen the camera: loc (0.05,-1.00,1.65), aim at the mouth (-1.06,-0.67,0.80), lens 55, f/2.8. Give the duffel's inside a lining a stop lighter than the shell (about 0.05-0.06 grey-taupe) so the mouth reads as a hole. Lower the hobo another 6-8 cm (grip_z = lip_z - 0.08 + apex + 0.024) so its base sits visibly inside the lip, with the lip deformed around it. Replace curl(h,-1,62,78,28) with rigged.articulate_hand on 'R', as accept already does, so the index and middle fingers wrap the strap with separated knuckles and the thumb crosses it. Drop hands_stone from 0.28 to about 0.20 for this camera, and cut duvet_bounce 1.25 and ceiling_bounce 0.72 in TRIMS['pack'] so the hand is lit by the lamp from beyond (a rim) rather than lit from the front. Verify with numpy: the hand should be no brighter than about L70 graded, and the lining should be visible around the hobo's base.
- **priority:** 1
  
  **camera:** overhead
  
  #### problem
  
  Overhead is the same instant as pack (both use beat='pack' with an identical pose and hobo), so it adds no beat and reads as rummaging.
  
  #### fix
  
  Give overhead its own beat, 'packed', with a new snapshot: hobo hidden as packed (or only its strap showing at the mouth), the satchel moved inside the duffel or hidden, the duffel's zip half drawn. Set Dawn's right palm on the zip pull at the mouth's far end (ik_arm onto the duffel's top edge, palm down, fingers curled 15-20 deg) and her left hand flat on the duffel's top. The tote on its tissue stays as the last gift. Add 'packed' to set_beat and point CAMERAS['overhead'].beat at it. The sequence then reads pre (case full, gifts laid out) -> accept -> pack (a bag going in) -> overhead (all but one packed, zipping).
- **priority:** 1
  
  **camera:** overhead
  
  #### problem
  
  Continuity break: the open case reads as a hard-shell (black rounded rims, teal lining tray), but in overhead_pre the closed case is the soft charcoal fabric case with its front pocket.
  
  #### fix
  
  In hotel_room_props.open_suitcase, make the lining trays read as fabric. Lower their rims to the gusset, give them the case's own charcoal fabric material (same tune as dawn-suitcase: sat 0.6, val 0.9, weave bump), and replace the teal lining with a dark warm grey (about 0.045). Run a zip coil and tape (5 mm, dark) along both cut edges, and let the gusset sag softly instead of standing as a crisp rounded frame. Check the open case and the closed case side by side at the same scale: the fabric, value and corner radius must match.
- **priority:** 2
  
  **camera:** accept
  
  #### problem
  
  Dawn's weight on the mattress does not read: the duvet beside her hip is a smooth plane, with no dish, creases or rim. The burgundy shoulder bag at frame right is crushed to L10 and reads black, so the gifts read as tan, black, black.
  
  #### fix
  
  In build(), make the seat shape key narrower and deeper: radii about 0.17 x 0.15 m and depth 0.06 m. Add a raised ring of about +8 mm at radius 0.24 m, and 6-8 radial crease grooves of 4-6 mm (a sin(7*angle) term multiplied by a smoothstep from 0.12 to 0.35 m). Push the duvet's side drape outward about 2 cm under her thigh. Cut TRIMS['accept'] duvet_bounce from 2.5 to about 1.2 so the cover keeps a gradient that shows the dish. Move the early shoulder bag (x -0.50) about 0.25 m toward the lamp, or turn its face into the lamp's light, so it reads burgundy (target graded L30-40, hue about 345, saturation at least 0.15). Keep the title box (x 92-373, y 73-193 at 1280) at or below L42.
- **priority:** 2
  
  **camera:** overhead_pre
  
  #### problem
  
  Dawn's right hand hovers splayed beside the case instead of touching it. Her hanging left hand reads as sitting on her own shoulder from straight above. The bun leaves an odd cross mark on the crown.
  
  #### fix
  
  In premarket_poses, set the palm target on the case's top surface about 8 cm in from its near edge, for example (-1.02,-0.60, surface_z + 0.012). Curl the fingers 15-25 deg with rigged.articulate_hand so they rest flat on the fabric. Move the left arm forward so its hand rests on the bed edge (ik_arm on the duvet at about x -1.30, y -0.80) and clears the shoulder silhouette. Smooth or rotate the bun mesh for this camera so the crown shows no star-shaped crease.
- **priority:** 2
  
  **camera:** overhead
  
  #### problem
  
  Both overheads cut the lit lamp at the top-right corner, and the raw frame clips there (3,340 px in overhead_pre and 3,827 px in overhead at 250 or more).
  
  #### fix
  
  Either reframe both overhead cameras so the lamp shade and the night_w top sit wholly inside the frame (shift_x of about -0.04 plus lens 42-44, accepting a little more carpet at the left), or frame it out entirely so only its pool shows. Put a diffuser disc (translucent, about 0.6 transmission) in the shade's open top so the lamp_bulb emission does not clip from above. Verify that no raw pixel reaches 250 or more.
- **priority:** 3
  
  **camera:** accept
  
  #### problem
  
  Gift colours clash with other bags in the film: the black satchel matches the black extra duffel beside it, the burgundy shoulder bag matches baggage_belt's oxblood_case, and the cognac tote is close to tan_case.
  
  #### fix
  
  This needs a film-level decision by the lead, applied in every stage that shows these bags. Option A: recolour the extra bag (extra-bag-open/closed) to a dark slate-navy nylon, about linear (0.020,0.026,0.040), in hotel_room PROPS and the other stages, and keep the satchel black. Option B: give the satchel a hue shift toward deep bottle green. Either way, in baggage_belt OTHERS change oxblood_case to a cold grey-blue and tan_case to a pale stone grey, so no other bag shares burgundy or cognac. In this stage, delete shopping_carriers()' charcoal and kraft carriers; no camera sees them.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  The near city still reads as CG: dark roof diamonds over lit facades make rows of black funnels and teeth, the windows are large even squares, and there is no street glow. The room reads neutral rather than warm, and the bare calves pull the eye.
  
  #### fix
  
  In hotel_room_city.building_mat, raise the roof term from 0.008*K to about 0.02*K and the parapet lip from 0.030*K to about 0.06*K. Add lit roof plant and water-tank boxes on about 30% of roofs. Halve the window cell size on the near-district towers (y < 400 m) and jitter the lit ratio per floor. Raise the street up-wash from 0.09*K to about 0.25*K. In the room, warm the wall's base colour a touch (hue about 25, saturation +0.05), or let lamp_spill reach the wall at x 380-560 (TRIMS['window'] lamp_spill from 0.55 to about 0.9). Darken Dawn's legs for this camera (a skin-mask multiplier of about 0.7 below the knee) or let the bed foot occlude them to mid-calf by lowering the camera 5 cm.
- **priority:** 4
  
  **camera:** pack
  
  #### problem
  
  Pillows are rigid slabs and tilted wedges with crisp edges (pack and accept). The duvet edge has a regular sine scallop. The tissue reads as paper: tissue_fresh with its rolled edge reads as a document page, and the others as plaster. A pale blank notepad card on each nightstand catches the eye in the overheads.
  
  #### fix
  
  In hotel_room_set.pillow, add a subdivision modifier (level 2) and a corner pinch: pull the four corner verts in 15 mm and down 10 mm. Bow the long edges and add a vertical crease noise of about 6 mm so the pillows sag rather than stand. Lay the top pair back at -14 deg, not -24. Replace the periodic edge displacement of the duvet with a low-frequency noise (scale about 3 per metre, 10 mm). Delete tissue_fresh. Give all tissue a Translucent mix of about 0.35, roughness 0.6 and an ivory tint (0.62,0.60,0.55) below the duvet's value. Make tissue_loose a looser, larger sheet with soft rolled folds. Remove the notepad cards from bedside_dressing, or set them at about 0.12 value.
