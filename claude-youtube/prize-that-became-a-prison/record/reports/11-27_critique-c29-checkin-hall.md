# critique:C29:checkin_hall

*Helper report, 2026-11-27 16:21 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 5

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Real progress on the round-7 notes, but this is still not fern level. The best changes: the wide is now a native 1920 plate with a clean floor for the title. The scale has the depth of field it needed (focus 2.55 m, f/5.6). The post highlight on the scale dropped from 200-208 to 170, below the display face (190). The bag edges came up (duffel right end 42, case right edge 49, up from 18-27). In the shoulder, the hand lies flatter and is no longer the hottest skin: frame max 183 is on her face, the lit hand has a median of 114 and a p95 of 165, and the face has 141/162.

Four things still keep it amateur:
1. The new payment card does not read. It sits centred under the finger pads, so all that shows are three slivers between the fingers. They grade 97-136 on a cover of 85-93, with no corner or edge visible. Nothing in any of the four frames says 'pays'.
2. Dawn's face in the shoulder, the film's first face at 0:04, still has the stepped dark bands in the hair shell above the near ear and the pale knob on the frame-right jaw. Both were reported in round 7 and are unchanged.
3. In the profile, hands are hotter than faces: the agent's hands have a p95 of 201 and Dawn's hand 174, against her face's 156 (median only 63). The charcoal case also reads light grey there (67 graded against 35 in the scale and wide), because the new 'scale bag edge' light faces the profile camera.
4. The scale's opening frame is still about 40% dead black (left counter-end slab median 15, right floor and wall 12). The composite's push to the readout is a 1.44x digital zoom (the display grows from 178 to 256 px), so the bags at the end of the push are upscaled and soft.

The wide is the strongest frame and sits closest to pro. The shoulder close-up is where a viewer will judge the cast, and it is the weakest.

## answers

PINS AND EDGE (verified on the graded scale.jpg against scale.corners.json). I took each edge as the halfway point between the face (median 190) and the bezel (16-26).
- Rows y 190/212/235: the left edge lies 1.8-1.9 px outside the left pins and the right edge 2.6-2.7 px outside the right pins.
- Columns x 1190/1260/1330: the top edge lies 2.0-2.2 px outside and the bottom edge 2.5-2.7 px outside.
- The 10-90% transition is 2-3 px.
Your 1.6-3.0 px and 2.1-2.7 px figures stand. The pins track the face, and the outward bias is the bleed hairline plus the residual defocus. In scale_ow.png the face edge rises 15 -> 153 -> 185 within about 2 px, but the letter strokes ramp over about 8-10 px (column through the O: 189 down to 71). The word is still softer than the glass it sits on. Lower the type blur until a stroke edge rises over 3 px or less.

1) SCALE (0:00). It now works as an object shot. Duffel and case both sit on the plate with contact, the duffel's folds and straps read, and their frame-right edges separate from the dark (42 and 49). The display face is the brightest area at a median of 190, and the post's highlight peaks at 170 just under the head, so the round-7 competition is gone.
Two problems remain:
- The case's zip pullers (x 790-850, y 370-420) peak at 228 and are still the hottest pixels in the frame: 90 pixels outside the face are at or above the face's median.
- The opening frame is about 40% near-black dead space: the left counter end with its stepped shelf has a median of 15, the right floor and wall 12. The shelf reads as an abstract dark staircase.
In the composite, OVERWEIGHT reads at once on a desktop (face 256 px wide, word about 200 px, type min 30 on a 188 face). But that size comes from a 1.44x digital push on the 1920 plate, so the duffel and case at the end of the push are upscaled and soft. Natively the display is only 178 px wide (9% of the frame).

2) SHOULDER (0:04, 'she pays it'). Does the payment read immediately? No.
- The card sits centred under the pads (pose_cast: centre = pad + 5 mm - fwd*8 mm), so the hand covers almost all of it. All that shows are three slate slivers about 5 px tall between the fingers, graded 97-136 against a cover of 85-93. No rounded corner, no leading edge and no shadow edge of the card are visible.
- At 1280x720 it reads as a lighter patch on the passport, not a second object. In the profile it is hidden under the hand, and in the wide it cannot be seen.
- The 'pays' beat is carried by the voice alone.
'Three finger pads meet the blank card within 0.3 mm': at pixel level the index, middle and ring pads touch the card with contact shadows and no visible gap, so I accept it. But contact is not the problem. Visibility is.
Other notes on this frame:
- The passport now shows its pale page edge (up to 157) along the near side, a good gain.
- The hand still reads as a mannequin hand: four straight tube fingers, the pinky planted steeply on its tip, the thumb hidden.
- The counter ledge is still a plain grey slab (median 70) across the bottom fifth. Nothing in frame says check-in, so the frame reads as a desk, close to the inspection bench at 0:20.

3) WIDE (0:09, 2014 / CHINA). Is the floor clear for the title? Yes.
- In wide_2014.png the type box is x 144-350, y 797-953. Under it, with a 30 px margin, the plate has a median of 22, a p90 of 28, a p99 of 35 and a max of 36, with no post pixels.
- q1_0's base (projected at 221,733) ends about 60 px above the '20'.
- q1_1's base disc starts about 48 px right of the '4' and about 73 px right of 'CHINA'. Its shaft rises about 80 px right of the '4'.
- The date no longer looks planted on a post. q1_0 still stands directly above the '20' as a column over the date: acceptable, though moving it would help.
- The plate is native 1920, so the round-7 upscale note is closed.
Remaining nits:
- The near post q0_3 (1.0, -2.1) has its base front edge about 7 px from the frame bottom (projected 1073), a bright chrome form (105-139) almost cut at the bottom centre.
- The fire extinguisher at the left (x 100-125, y 520-600) is a faint maroon (chroma 12). The film reserves red for the seam.

4) BAGS ACROSS ANGLES.
- Scale and wide match: case 35/35, duffel 26/32, the duffel in front with the case behind and the display at the back corner.
- The profile breaks it: the case's side reads 67 against the duffel's 54, a light grey nylon case instead of charcoal. Cause: the light-linked 'scale bag edge' light at (SX+0.99, 0.42, PLATE+0.10) sits on the +X side, which is where the profile camera (x 5.2) looks from, so it front-lights the case for that camera.

5) PROFILE.
- The layout reads: Dawn at the ledge with her hand on the passport, the agent typing, the monitor between them and the bags on the scale below. The monitor now sits at 152, an improvement.
- The hands outshine the faces. The agent's hands at the keys have a p95 of 201 (lit by mon_light) and Dawn's hand on the passport 174. Dawn's face has a median of 63 and a p95 of 156, the agent's 65/151. The eye goes to hands and paper, not people.
- The scale display post is a dark vertical through the right third, top to bottom.
- Behind the scale, the belt housing and the next position read as a staircase (two lit steps at y 510 and 600).
- A window mullion runs into the top of Dawn's head (x about 497).

6) CAST ACROSS ALL FOUR ANGLES.
- Continuity holds: one Dawn, one agent, the same outfit, bun and flats, and the axis is kept (Dawn screen-left, agent screen-right in shoulder, profile and wide). Feet are grounded in the wide and the profile.
- In the shoulder close-up, the hair bands above the near ear and the knob on the frame-right jaw (x about 478-495, y 195-228, it reads as a pearl earring) are unchanged since round 7.
- The blank statue eyes read as closed lids at this size. That is acceptable by design, but it leaves the hand to carry the beat, and the hand reads as a mannequin's.
- The agent in the shoulder is a large, unlit black mass over the right 20% of the frame. That is fine for a dirty single, but he has no rim to separate him from the dark background.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The payment card is hidden under the fingers. Only three 5 px slivers show, graded 97-136 on a cover of 85-93, with no corner or edge, so 'she pays it' does not read in any frame.
  
  #### fix
  
  In pose_cast, move the card out past the fingertips toward the agent. Replace centre = hand['pad'] + Vector((0, 0.005, 0)) - fwd * 0.008 with centre = hand['pad'] + fwd.normalized() * 0.048 + Vector((0, 0, 0)). Then raise card.location.z by 0.0006 so it sits on the front cover. About 55% of its 85.6 mm length should then lie beyond the pads, with both leading rounded corners clear and about 15 mm overhanging the booklet's agent-side edge, so it casts a visible shadow line on the cover and the ledge.
  
  Raise the card's value so its silhouette reads against the 0.021 cover. Change sk.mat('plain slate payment card', (0.10, 0.15, 0.17), 0.52) to a neutral (0.24, 0.25, 0.26) at roughness 0.45. Add a chip: box 'desk0_card_chip' 0.011 x 0.0085 x 0.0003 m, bevel 0.0005, satin metal (0.50, 0.48, 0.42) at roughness 0.35, parented to the card, its centre 0.012 m in from the card's trailing short edge and 0.006 m off the long axis. It is not letter-like, and it says 'bank card' at once.
  
  Re-render the shoulder and check:
  - at least 1,500 px of card visible at 1280x720;
  - both leading corners visible;
  - the card's graded median 115-135, under the face median of 141;
  - the card's edge contrast against the cover at least 30 levels.
- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The film's first face, at 0:04, still shows hard stepped dark bands in the hair shell above the near ear, and a pale knob on the frame-right jaw at mouth level (x about 478-495, y 195-228). Both were reported in round 7 and are unchanged.
  
  #### fix
  
  Bands. First find the cause with one test render: in people._sculpt_hair, set the hair BUMP Strength to 0.0 for a shoulder --nocast-free test.
  - If the bands vanish, they are the TEX_WAVE 'combed undulation'. Raise its Scale from 22 to 40, cut Distortion from 4.0 to 1.0, and keep Strength at 0.02.
  - If they stay, they are in the shape. Add hair.modifiers.new('relax', 'SMOOTH') directly after 'hug' (factor 0.8, iterations 15), and raise hair.modifiers['hug'].offset from 0.0005 to 0.0025.
  
  Knob. Project Dawn's head-region vertices through the shoulder camera with project(cam, p, 1280, 720), and list which objects (body, ear, hair, bun, eye) land in x 478-495, y 195-228.
  - If it is the far ear lobe, cut aim_head_iter's target turn by about 4 deg, or add the lobe vertices to the hair shell's hug group so the shell covers them.
  - If it is the bun, sink the bun 6-8 mm further into the skull (raise the -0.024 y offset in _sculpt_hair to -0.032).
  
  Check at 3x zoom in the shoulder, and in one other stage that uses people.dawn().
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  The charcoal case reads light grey in the profile (side face 67 graded) against 35 in the scale and wide shots and 54 on the duffel beside it. The 'scale bag edge' light at (SX+0.99, 0.42, PLATE+0.10) sits on the +X side, facing the profile camera (x 5.2), so it front-lights the case for that camera only.
  
  #### fix
  
  Make 'scale bag edge' a scale-camera-only light. In build()'s render() wrapper, add: edge_lamp = bpy.data.objects['scale bag edge']; edge_lamp.hide_render = name != 'scale' before calling orig, and restore it in the finally block.
  
  If the profile then needs separation on the bags, give it a weak 3 W rim from behind the scale, at about (SX+0.2, 1.3, PLATE+0.6), aimed at the bags and light-linked to the same 'scale bag edge receivers' collection.
  
  Target in the profile: case side 45-55 graded, no more than 5 levels above the duffel.
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  Hands are hotter than faces. The agent's hands at the keyboard have a p95 of 201 and Dawn's hand on the passport 174. Dawn's face has a median of 63 and a p95 of 156, the agent's 65/151. The eye goes to the hands and the passport before either person.
  
  #### fix
  
  Agent: mon_light (6 W, spread 92) floods the keys. In desk(), raise its target tgt from z 1.45 to 1.62 and cut the spread to 60, so the cone sits on his face and collar, not the keyboard. If his hands are still above 170, add an unseen shadow-only flag (0.30 x 0.18 m, every visibility flag off except shadow, like 'pos0_hand flag2') 0.18 m above the keyboard at (0.10, 0.80, WORK + 0.20).
  
  Dawn: in the render wrapper for name == 'profile' only, multiply 'counter eye bounce' energy from 2.5 to about 7 W, which gives her near cheek a key from the agent's side.
  
  Target in the profile: both faces at a graded median of at least 90, and every hand's p95 at or below its own face's p95.
- **priority:** 2
  
  **camera:** scale
  
  #### problem
  
  Two problems. The opening frame is about 40% near-black dead space (left counter-end slab median 15, right floor and wall 12). And the OVERWEIGHT composite reaches its readable size only through a 1.44x digital push (display 178 -> 256 px), so the bags at the end of the push are upscaled and soft. The case's zip pullers still peak at 228, above the display face (190).
  
  #### fix
  
  Tighten the lens so less of the push is digital. Change CAMERAS['scale'] to lens=55, keeping loc and re-aiming to about (1.52, 0.46, 0.70), so the plate, both bags and the display head all stay in frame with 40 px or more of margin. The display face then lands at about 210-215 px natively, and the composite needs only a 1.2x push. Re-export scale.corners.json and the focus empty (keep 2.55 m and f/5.6, then recheck the duffel and display blur). The tighter frame also crops most of the left slab and the right dead floor.
  
  Pullers: after props.load('dawn-suitcase', ...), loop over the case's materials. For any Principled node whose Metallic is above 0.5, set Roughness to max(current, 0.55) and multiply Base Color by 0.6.
  
  Targets: puller peak 170 or less graded; nothing outside the display face at or above its median.
- **priority:** 3
  
  **camera:** shoulder
  
  #### problem
  
  The frame reads as a desk, not a check-in counter: a plain grey ledge slab (median 70) across the bottom fifth, with no check-in signifier. The hand reads as a mannequin's: four straight tube fingers, the pinky planted steeply on its tip, the thumb hidden.
  
  #### fix
  
  Add a handheld card terminal on the ledge at the agent's side. Body 0.075 x 0.155 x 0.035 m, bevel 0.006, dark plastic m['plastic'], tilted 20 deg toward Dawn, at about (DAWN[0] - 0.02, 0.30, LEDGE + 0.035). Give it a blank screen_mat face 0.050 x 0.038 m at strength about 1.2, with a weak 2 W area light in front of it, as the scale display has. Add twelve blank key bumps (4 x 3 grid, 0.010 x 0.008 x 0.002 m, no print). Check that it lands inside the shoulder frame between her hand and the agent's shoulder, glowing the same blank white-blue as the scale display. This ties the payment to the overweight readout.
  
  Hand, passing branch of rest_hand:
  - pinky: set bends['pinky'] = curl + 0 and spread['pinky'] = 2, so it lies flat beside the ring finger instead of standing on its tip;
  - thumb: change joints['thumb'] from (10, 25, 5, -5) to (5, 40, 5, -15), so the thumb abducts and its tip shows on the frame-left of the index along the card;
  - other fingers: change the -12/-5 joint values to -6/-2, so the fingers keep a slight natural flex instead of hyper-straight tubes.
  Check at 3x zoom.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The near post q0_3 at (1.0, -2.1) has its base front edge projected at about y 1073, 7 px from the frame bottom: bright chrome (105-139) almost cut at the bottom centre. q1_0's base (221,733) still stands as a column directly above the '20' of the title. The fire extinguisher at the left (x 100-125, y 520-600) is a faint maroon, and the film reserves red for the seam.
  
  #### fix
  
  In queue(), change row 0 to (-2.1, [-5.4, -2.6, -0.6, 0.6]). The q0_3 base front edge then projects to about y 1029, about 50 px of margin. Optionally move row 1's first post and q0_0 from x -5.4 to -6.2 (base about 194,711) and rebuild q_link0 to match, adding about 22 px of air above the date.
  
  Tint the extinguisher body a neutral dark grey (albedo about 0.06, saturation 0), or remove it.
  
  Re-measure the type box (x 144-350, y 797-953): it should hold no post pixels and a median of 25 or less.
- **priority:** 5
  
  **camera:** profile
  
  #### problem
  
  Behind the scale, the belt housing and the next position read as a staircase (two lit horizontal steps at y about 510 and 600 on the right). A window mullion runs into the top of Dawn's head (x about 497).
  
  #### fix
  
  Lower the 'service wall wash' (48 W) where it grazes those ledges: aim it about 0.4 m higher, at (3.6, 2.55, 1.6), or set its visible_glossy and diffuse light-linking to exclude the scale1_/belt objects, so the steps drop under 40 graded.
  
  For the mullion, shift the profile camera's aim by about +0.05 in y (aim=(0.3, 0.25, 0.9)) or move loc by about 0.08 m in y, so her head sits clear inside a pane. Verify a 15 px gap between the bun or crown and the nearest mullion.
