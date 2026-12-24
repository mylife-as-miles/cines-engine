# critique:home#1

*Helper report, 2026-11-26 20:19 UTC*

## scores

**composition:** 5.5

**lighting:** 5.5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 5.5

**cast:** 6.5

**story_read:** 5.5

**technical:** 5

**pro_level:** False

## verdict

Not at the bar yet. The kitchen comes closest. Lighting from the practicals works: the screen glow models Dawn's face and forearms, the warm under-cabinet strip rakes the subway tile, and the gooseneck faucet stands out against a cool window. It reads as "a woman alone with an email at night". It is let down by a bare showroom counter, a flat mottled navy backdrop in place of a night exterior, a pale blob and an upright pen cut by the bottom frame edge, the hard (not soft) laptop lid, and the under-cabinet lens bar, which at about 180/255 is the brightest thing in frame and pulls the eye to the top edge.

The two Ch 10 frames carry the film's ending and both fail to make the empty chair read cleanly.

DINING: 51% of pixels sit at 5/255 or below, so the whole foot end, the near chairs and the left side crush to black. The top 40% is dead wall. Three chair-like silhouettes stack on the hero: the head chair, its spindle shadow on the end wall and a near side chair (chair_n2) whose back covers the head chair's legs and seat. The hero is only about 110 px tall and does not "stand apart". Plank seams crossed by blind stripes turn the tabletop into a checkerboard. The pendant shade bites a curved notch out of the top of the stripe patch on the end wall. The sideboard is cut at the right frame edge.

CHAIR: d_haze at 0.018 puts the street spot's volumetric slat shafts between the lens and the chair. The frame reads as a double exposure through glass. A straight vertical streak (a volumetric shadow edge) runs from the top of the frame to the bottom at x≈667, through the seat. The chair's top rail almost coincides with its own wall shadow, so it reads as two chairs. The rug is a flat, edge-sharp, blue-grey sheet with no pile or thickness, and reads as glass or concrete. The Tripo chair's baked texture holds up badly in close-up: the seat looks like speckled stone and the rails are blotchy. Floor contact of the legs cannot be read.

There is no clipping (maximum 151–180/255). Denoiser blotching shows in the dark window and on the walls at 64 spp.

## fixes

- **priority:** 1
  
  **camera:** chair
  
  #### problem
  
  Haze veil: the street spot's volumetric slat shafts sit between the camera and the chair, so the chair, the floor and the table read as if seen through a striped glass sheet. A straight vertical volumetric shadow line crosses the whole frame at x≈667, through the seat.
  
  #### fix
  
  In apply_camera, set the d_haze volume density per camera: chair 0.0 to 0.004 (or set bpy.data.objects['d_haze'].hide_render = True for 'chair'); dining keep about 0.012. After that, if the vertical line remains, find the end-window part casting it (a blind cord or ladder string on d_endwin) and either move the cord to the far jamb or set that object's visible_shadow = False.
- **priority:** 1
  
  **camera:** dining
  
  #### problem
  
  The hero chair does not stand apart: chair_n2's dark back overlaps the head chair's seat and legs, and the head chair's spindle shadow sits right beside it on the end wall. Three overlapping chair silhouettes, and the hero is only about 15% of the frame height.
  
  #### fix
  
  Move chair_n2 from (3.04, -0.7) to about (2.72, -0.58), and push all four side chairs in to |y| = 0.58 so their seats tuck under the top. Lower and tighten the camera: loc (1.35, -1.75, 1.38), aim (4.45, 0.05, 0.55), lens 30. Check that a clear gap of at least 60 px of lit wall shows between the head chair's back and any other chair.
- **priority:** 1
  
  **camera:** chair
  
  #### problem
  
  The chair's top rail almost coincides with its own spindle shadow on the end wall (upper left), so it reads as a doubled chair. The table head is not soft as briefed, and the leg contact is unreadable.
  
  #### fix
  
  View the end wall more edge-on so the chair-to-wall depth becomes lateral separation: loc about (4.25, 1.8, 1.08), aim (4.6, -0.25, 0.5), lens 32, f/2.8 with focus on fx_chair. That puts the table head (x 3.9) soft at the right and the chair's shadow clearly to its left on the wall. Optionally pull HEAD_CHAIR x to 4.35 so the gap to the wall grows to about 0.65 m. Add a weak contact AO: either a 0.3 x 0.3 m dark decal under each foot (alpha 0.25), or raise world AO / keep the floor rougher so shadows read.
- **priority:** 2
  
  **camera:** dining
  
  #### problem
  
  Crushed: about 51% of the frame is at or below 5/255. The foot of the table, the near chairs, the radiator and the left wall are pure black. The top 40% of the frame is empty black wall.
  
  #### fix
  
  Raise d_sky from 6 to about 16 W and street_side from 10000 to about 15000, or set the dining exposure from -1.15 to about -0.85 (maximum 151/255 leaves headroom). Target: the near table end and the foot chair at about 15–25/255 in the graded frame, with the stripes no brighter than about 200. Tilt the camera down (aim z 0.62 to 0.5) so the black upper wall drops out. Either reframe or move the sideboard so it is not cut at the right frame edge.
- **priority:** 2
  
  **camera:** dining, chair
  
  #### problem
  
  The pendant shade's shadow bites a curved notch out of the top of the blind-stripe patch on the end wall (dining around (870–1000, 240–260), chair around (590–670, 60–85)). It reads as an unexplained shape.
  
  #### fix
  
  Raise the pendant drop in home_set.dining from 0.86 to about 0.7 m, or move the pendant 0.2 m toward the foot, so the shade clears the street spot's cone. Re-check that the stripe patch's top edge is the window head's straight shadow.
- **priority:** 2
  
  **camera:** chair, dining
  
  #### problem
  
  The rug reads as a flat blue-grey slab of glass or concrete with a razor edge and no thickness. The head chair's front legs straddle its edge.
  
  #### fix
  
  Make d_rug 0.012 thick with a 0.004 bevel. In mt.rug, drop the value to about 0.07–0.09, roughness 0.92, no specular, and add a pile bump (noise scale about 900, strength 0.3, distance 0.001) plus a two-tone woven border band 8 cm wide. Either shrink the rug to 2.3 x 1.7 so the head chair (x 4.42) sits fully off it on the oak, or grow it so the chair sits fully on it.
- **priority:** 2
  
  **camera:** chair
  
  #### problem
  
  The baked Tripo texture on chair_head fails in close-up: the seat looks like speckled grey stone and the back rails are blotchy reddish smears.
  
  #### fix
  
  For chair_head only, replace the base colour with a procedural satin wood (reuse oak_floor's grain or mt.pbr with stretch (1, 18, 18), rgb about (0.07, 0.035, 0.02), rough 0.45–0.55, bump 0.1). Give the seat a slightly worn, lighter patch at its front edge (value +15%). Remove the specular speckle (lower rough_add noise; spec 0.3).
- **priority:** 3
  
  **camera:** dining, chair
  
  **problem:** The dining tabletop's plank seams crossed by the blind stripes read as a checkerboard or tile grid, not wood.
  
  #### fix
  
  In dining_table's tune_prop top_wood, cut the seam and plank contrast by about half (narrow the light/dark range to about (0.09, 0.045, 0.025) / (0.06, 0.03, 0.017)) and raise the grain frequency from 70 to about 110, so the stripes dominate and the planks read as a subtle grain.
- **priority:** 3
  
  **camera:** kitchen
  
  #### problem
  
  The set dressing is too sparse for a family home: the counters are bare, there is no fridge, no dish rack, no towel, and the window shows a flat mottled navy plane like a painted backdrop.
  
  #### fix
  
  Add 4–6 restrained items to the counter run: a dish rack with two plates by the sink, a kettle on the range, a paper-towel holder, a fruit bowl, and a dish towel over the oven handle (simple cloth-sim or bent box). Behind the window glass, at y + 3.5 m, add a dark brick wall (painted brick 0.05 value) with one dim warm 0.6 x 0.9 m window and a faint cool alley light, in place of the flat noise.
- **priority:** 3
  
  **camera:** kitchen
  
  #### problem
  
  The under-cabinet lens bar is the brightest element in frame (about 180/255 against about 150 on her face) and leads the eye to the top edge. The bottom edge carries an unreadable pale blob (the envelopes) and an upright black stick (the pen) cut by the frame.
  
  #### fix
  
  Cut uc_lens emission from 9 to about 3 (keep the k_undercab area light at 3.2), or raise its y so the camera does not see the lens. Move the envelopes to about (lx - 0.36, ly + 0.08) so they sit wholly in frame beside the mug, with paper value about 0.35 and warm. Turn the pen to lie parallel to the frame's bottom edge, or remove it.
- **priority:** 3
  
  **camera:** kitchen
  
  #### problem
  
  Small cast issues. Her right hand sits flat with straight, spread fingers like a mitten on the deck. The bow of her head is slight, so 'reading' depends on the light alone. The laptop lid in the right foreground is nearly sharp, not soft.
  
  #### fix
  
  Curl the right hand's fingers 18–25 degrees, with the index alone resting at the trackpad and the thumb tucked. Add 8–12 degrees of head-down pitch via pose_figure head. Open the lens to f/1.8, or move the focus distance onto her eye so the lid (about 0.5 m nearer) goes clearly soft.
- **priority:** 4
  
  **camera:** all
  
  #### problem
  
  Denoiser blotching in large dark gradients (the kitchen window, the right walls, the dining wall) at 64 spp; the grain over it does not hide the low-frequency blobs.
  
  #### fix
  
  Render finals at --spp 128 for these dark frames (or set adaptive threshold 0.005), and keep sample_clamp_indirect at 3. If the time budget forbids that, denoise with albedo and normal passes (prefilter ACCURATE) before the grade adds grain.
