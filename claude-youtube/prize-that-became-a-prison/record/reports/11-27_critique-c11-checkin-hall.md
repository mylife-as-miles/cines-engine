# critique:C11:checkin_hall

*Helper report, 2026-11-27 07:59 UTC*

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

Better than round 5 in the places Codex named, and still not at fern's level. Two fixes landed. The wide's crushed blacks are down from about 30% to 6.6% below 8/255 (I measured 6.6% on luminance and 7.9% at 8 or below, which matches the claim), and the glazing, the counter row and the back wall now hold detail. The agent now types with both hands, curved, on the keyboard, which reads at once in the profile. But the one beat this stage exists for, Dawn handing over her passport, still does not read in the reverse, which is the shot meant to carry it. The passport is a mauve sliver about 25 px tall cut by the bottom edge of the frame. Her hand sits on that edge with near-vertical, spread fingers and the nails toward the lens: still a claw pressing a counter, not a hand sliding a booklet across. Two round-5 P2s are untouched. In the reverse the hand is still hotter than her face (graded median 160 on the hand, 130 on the forehead). In the profile the blank monitor is still the brightest surface, sitting between the two people (median 169 against a p95 of 148 on Dawn's face). The scale close-up is the same framing as before: 35% empty floor on the right, a black counter-end slab on the left, and now slices of Dawn's hand and white calf cut by the left edge. The charcoal case changes between cameras: near-black in the scale close-up (graded 29), slate blue-grey and clearly lighter than the duffel in the profile and the wide. The hair is still faceted with a stepped shell above the ear. The trolley still reads as a wire cart. The wide's brightest large shape is still the blank lightbox sign directly above the counters, not the exchange. These are mid-6 frames with a 5 on the story beat they exist for.

## answers

1) Does the gesture read as passing a passport in the reverse? No. Contact is now real: the pads land on the booklet and leave small contact shadows, and at 4x zoom I see no gap. But three problems kill the read. (a) The passport is almost out of frame. Only a mauve strip about 25 px tall shows along the bottom edge (y about 695-720), with no visible thickness, page block or outline, so it reads as a coloured patch on the counter. (b) The hand is posed to press, not to pass. The four fingers drop nearly vertically from knuckles that are high above the booklet, they are spread apart, the nails face the lens and the thumb is hidden. That is a claw or a piano chord. A hand handing something over lies flat, fingers together, with the pads behind the booklet's near edge pushing it toward the agent. (c) The hand is the hottest skin in the frame (graded 160 against a forehead of about 130) and sits on the frame edge, so the eye lands on a cut-off white hand. In the profile the same gesture half-reads: a hand flat on the high ledge over a dark card. The card is too small and dark to name at 1280 px, though. 2) Do the baggage scale and duffel read together? In the wide, yes, and well: duffel in front, case behind, both on the raised plate, the display on its post at the plate's corner and the belt walls behind. In the scale close-up they read as sitting on one plate, but weakly. The duffel (graded 27) and the case (29) are near-black on a near-black plate, so the plate's steel rim lines are the brightest structure. The display hangs off to the right on its post with 35% dead floor beyond it, so the frame reads as 'bags, and a screen over there' rather than one weighing unit. Slivers of Dawn's hand and calf are cut by the left edge. In the profile both bags sit on the scale, but the case turns slate blue-grey, lighter than the duffel and unlike its look in the scale close-up: a continuity break for the 'charcoal case'. 3) Does the terminal have enough depth without taking attention off the exchange? Depth: enough. The counter row recedes left, the glazing and apron lights read, columns frame the hall and the back wall now holds panels. Attention: not yet. The blank overhead sign panel (graded median about 83, a flat lightbox) is the largest bright shape in the frame and sits right above the counter. A haze shaft under the right-hand tubes draws a vertical bar on the back wall. The chrome queue posts are the highest-contrast forms in the left half, and the nearest one is planted at the bottom centre. The exchange itself fills about 110 x 230 px, and its brightest note is Dawn's bare white calves, not the hand or faces at the counter. The bottom third is empty, mid-grey floor.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The passport is cut off by the frame bottom (a 25 px mauve sliver) and the hand reads as a vertical claw, so the reverse does not show a passport being handed over.
  
  #### fix
  
  Tilt the shoulder camera down: lower the aim z by about 0.06 m (or rotate the camera X by about -2.5 deg) so the counter top fills the bottom 20-25% of frame. The headroom above her hair is about 115 px now, so the head stays in. Move the passport 3-4 cm toward the agent (-Y toward camera) and turn it about 8 deg so it is not square to the lens. Make it a booklet: 125 x 88 x 5 mm with a 1.5 mm bevel, a dark navy or burgundy cover (val about 0.12, rough 0.6, no emblem or text) and a lighter page-block edge strip (cream, val 0.55) on the two edges facing the camera, so its thickness shows. Re-pose the hand to push it: in rest_hand use curl about 8 with the fingers held together (spread 0), and drop the wrist so the MCP knuckles sit 12-15 mm above the cover. The index, middle and ring pads should sit 10-20 mm in from the booklet's near (Dawn-side) edge, so the pads rest on the cover behind its far half. Thumb tucked along the booklet's near-left edge. Check: at least 70% of the booklet's outline is visible, 40 px or more inside the bottom edge, and the fingers read as a flat hand at 3x zoom.
- **priority:** 2
  
  **camera:** shoulder, profile
  
  #### problem
  
  Brightness hierarchy is still wrong. Shoulder: the hand (graded 160) is hotter than the forehead (about 130). Profile: the monitor face (median 169) is brighter than Dawn's lit face (p95 148) and sits between the two people.
  
  #### fix
  
  Shoulder: add a shadow-only flag (a 0.25 x 0.20 m plane with visible_camera, visible_diffuse, visible_glossy, visible_transmission and visible_volume_scatter set False) about 0.5 m above the ledge, between the island key and the hand. Slide it in Y until the hand reaches graded 120-130, below the forehead, and the face does not move. Profile: lower the monitor's screen emission strength by about 40% (5.0 to 3.0) while keeping its spill light's watts, so the screen's graded median is 115-125. Re-measure both.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The blank overhead sign panel is the largest bright shape in the frame and sits directly above the counter. A haze shaft under the right-hand tubes paints a vertical bar on the back wall. The chrome queue posts are the highest-contrast forms in the lower-left. All three pull the eye from the exchange.
  
  #### fix
  
  Cut the sign panels' emission to about 40% so the lit one reads graded 45-55, below the stone skin. Exclude the right-hand fluorescent tube emitters from the volume (or lower the haze density locally) so no visible shaft forms on the wall. Give the queue posts a satin finish: roughness 0.35-0.45 and darker base colour (val 0.35), so their reflections drop under 150 graded. Optionally push the lens from its current value by about 15% and lower the camera 0.3 m so the counter group fills about 30% of frame width and the empty bottom-third floor shrinks.
- **priority:** 3
  
  **camera:** scale
  
  #### problem
  
  Same framing as round 5: 35% empty floor on the right, a black counter slab on the left, and now Dawn's hand and white calf cut by the left edge. The duffel (27) and the case (29) are near-black on near-black, so the plate rim is the brightest structure.
  
  #### fix
  
  Lens 35 to about 42 mm and aim x to about 1.62 so the duffel, the case and the display head fill the frame, with the display in the upper-right third. Hide Dawn from this camera, or pan until no part of her is within 60 px of the left edge. Re-aim the display's light-linked fill about 35 deg down onto the bag faces nearest the display, about 18 W inside its link, so the case side and the duffel end reach raw 40-50 with a cool edge, clearly above their shadow sides. Keep the plate's front rim 25 px or more inside the bottom edge.
- **priority:** 3
  
  **camera:** profile, wide
  
  #### problem
  
  The charcoal case reads slate blue-grey (graded 39 in the profile), lighter than the duffel and unlike its look in the scale close-up. It reads as a different bag.
  
  #### fix
  
  Find what lights the case's camera-facing side in the profile (likely the blue display fill or the island key at a grazing angle). Lower the case's sat from 0.6 to about 0.35 and its val by about 20%, or exclude the case from that light's link, until the case face is graded 28-32 in the profile and the wide, matching the scale close-up and a touch above the duffel.
- **priority:** 4
  
  **camera:** shoulder
  
  #### problem
  
  The counter top in the reverse shows big soft cloudy blotches, like a stained or marbled slab rather than dark laminate, at the frame's most important edge.
  
  #### fix
  
  In the counter-top material, shrink the noise scale by about 8x (finer grain) and cut its colour-ramp contrast to about 25% of now. Add a faint linear brushed or laminate bump (strength 0.05) so the surface reads as a uniform dark laminate with soft specular falloff, not mottle.
- **priority:** 4
  
  **camera:** shoulder, profile
  
  #### problem
  
  Shared kit: the sculpted hair is a faceted shell with hard stepped bands above the ear (shoulder) and a ball bun stuck on the back of the head (profile).
  
  #### fix
  
  Request to Codex in people.py: subdivide the hair mesh once with smooth shading, shrinkwrap its border loop onto the scalp at 0.5 mm, and make the bun an ellipsoid (scale 1.0, 0.8, 0.85) sunk about 30% into the head. Re-check the side of the head at 3x zoom in the shoulder frame.
- **priority:** 5
  
  **camera:** wide, profile
  
  #### problem
  
  The trolley still reads as a wire supermarket cart, and the queue belts are straight, taut bars. Dawn's hanging right hand in the profile is stiff, with slightly spread white fingers.
  
  #### fix
  
  In checkin_hall_trolley.py, replace the mesh panel with one bent-tube push frame plus a brake bar, and make the deck a solid steel_dark plate with a 3 mm bevel. Belts: 50 x 2 mm webbing in three segments with 1.5 cm sag at mid-span. Dawn's right hand: curl 15-18 with fingers together and the thumb against the index side.
