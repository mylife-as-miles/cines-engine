# critique:C20:evidence_table

*Helper report, 2026-11-27 10:47 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 6

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

C20: evidence_table at 64abcff, judged on the screen camera. The display can now take a pin. The laptop around it can't yet, and the stage is not at pro level.

What I reviewed:
- screen.png and screen.jpg (2560x1440, 10:40) and screen.corners.json, from 64abcff.
- HEAD (9bd93a1) changes nothing in laptop() or the screen camera, so this render matches the current code.
- I measured on the raw PNG with numpy:
  - 140 bilinear profiles across each panel edge
  - a halfway crossing on each profile
  - a line fitted to each edge, with corners where the lines meet.
- The other seven frames are the same files r7 saw:
  - page (09:22) still has the khaki marker.
  - pair (10:03) predates the spot and contact-shadow code.
  - overhead, push, laptop, purses and passport are the 04:54 renders.
- So the stage scores move only slightly.

The display:
- Even, neutral and clean.
  - Raw panel luma is 192.5 with std 1.0 and range 189-194. It falls only 2 levels from top to bottom.
  - Colour is RGB 189/193/197, and high-pass noise std is 0.49.
  - The graded panel runs 147-186. That is the grade's vignette, not the panel.
- The four corners are square and sharp, with no gasket overlap.
- The black surround is clean: raw 3-10, std 0.7-1.2, no fireflies or blotches.
  - 26% of graded pixels are below luma 8. For a night insert that is acceptable, because the wood still reads at the bottom corners (graded 12-15).
- The r7 blotchy band on the left bezel is gone.

What now fights a pinned screen is not the keys but the generated laptop body around them:

(1) A crumpled, wavy glossy band runs across the hinge directly under the panel.
- It covers about 1,270 px, at raw y 1085-1160.
- Raw p95 is 131 and max 151. That makes it the second-brightest thing in frame.
- It is the panel mirrored in lumpy generated geometry, and it reads as cling film.

(2) The palm rest at the frame's bottom edge is a bright glossy band.
- Raw p95 is 149, graded 112.
- It is the brightest thing that touches a frame edge, and it pulls the eye down and out.

(3) Three letter-like or legend-like marks remain:
- a dotted strip, like an embossed wordmark, at the top right of the deck (raw x 1745-1900, y 1090-1110)
- a short dashed mark centred on the lid chin under the panel, like a badge (raw x 1265-1350, y about 1022)
- pale pips between the top-row keys (raw p99 146) from the generated deck's old legends.

(4) There is no glass or reflection layer and no screen matte. Any UI pinned on will read as a flat sticker.

Composition:
- It is a centred, frontal, static stock-mockup framing with about 85 px of headroom.
- Nothing in it says Ch 02 beyond the screen itself: the passport and passes are hidden.

Craft bar:
- Next to the koi-pond stills, the keyboard is acceptable as a soft foreground.
- The hinge and palm rest look like an unretouched generated mesh.

## answers

1. The four corners.

I measured the visible panel corners on the raw 2560x1440 PNG:
- 140 bilinear profiles across each edge
- the halfway crossing between panel (12-22 px in) and bezel (12-22 px out)
- a line fitted to each edge, RMS 0.06-0.08 px and max 0.21 px.

Measured on gamma-encoded luma, as you did:

| Corner | Visible corner (px) | JSON pin (px) | Distance |
| --- | --- | --- | --- |
| Top left | 648.36, 104.85 | 648.79, 105.23 | 0.58 px |
| Top right | 1916.69, 101.09 | 1916.03, 101.72 | 0.92 px |
| Bottom right | 1947.40, 953.01 | 1947.01, 952.67 | 0.51 px |
| Bottom left | 655.30, 980.91 | 656.03, 980.21 | 1.01 px |

- Your 0.53-1.06 px is confirmed: I get 0.51-1.01 px.
- Every edge sits outside its pinned line, and evenly: top +0.51, right +0.53, bottom +0.52, left +0.58 px.
- Converted to linear light first, the corners are 0.28, 0.48, 0.23 and 0.49 px off, and the edges +0.24 to +0.29 px out. Most of the offset is gamma bias.
- The pins are good.

For the comp:
- Push the quad out by 0.3 px, or give the UI a light edge colour, so no sliver of the blank glow shows around a dark UI.
- Use a full homography, not an affine warp. The lid is yawed (corner depths 0.763-0.800 m):
  - The bottom edge drops 27 px from right to left (980 at the left, 953 at the right).
  - The top edge drops only 3.5 px from left to right.
- The panel edges are in focus everywhere (focus 0.781 m, f/2.2, depth spread 37 mm), so one sharp warp is right.

2. The black surround and the bezel.

The surround is clean for compositing: raw 3-10 luma, std 0.7-1.2, and no fireflies, blotches or denoiser smears.

The bezel ring is quiet (raw luma):

| Outside the pinned edge | Median | p95 |
| --- | --- | --- |
| 2-14 px | 9-12 | 10-14 |
| 14-24 px | 10-23 | 33-45, max 58 |

- The 14-24 px band is a thin grey hairline on all four sides: the step between the 'LCD inner bezel' gasket box and the lid's raised lip. That is 3-4x the bezel median, so the strict 1.3x target from r7 fails.
- It reads as a plausible bezel edge, so it is a minor fix.
- The r7 blotchy left band is gone: the left 14-24 px band median is 10.8.

3. Keyboard.

The fall in key p95 is confirmed:
- Over raw y 1160-1400, x 520-2150, graded p95 is 50.8 (raw 55.5) and the median is 30.
- The key tops are dark and matte.

But the bright things are now elsewhere on the laptop:
- the hinge strip: raw p95 131, max 151, graded p95 110
- the palm rest along the bottom edge: raw p95 149, graded 112
- pale pips between the top-row keys: raw p99 146.

The hinge strip and the palm rest are the two brightest things after the panel. Both are glossy mirrors of the panel on bumpy generated geometry.

4. Does the display hold attention through the cut?

On luminance, yes:
- The panel is about 30% of the frame at raw 192.
- The next brightest things are the hinge smear and palm glare (130-150). Nothing else goes above 60.

That will weaken once a mail client is pinned:
- A white UI with dark text drops the panel's mean.
- The wavy smear sits on the screen's bottom edge, where the eye leaves it.
- The palm glare sits on the frame's bottom edge and drags the eye out.

So it holds for a 2-3 s insert, not for a longer read. Three things would make it hold:
- remove the two glossy bands
- give the comp a glass/reflection layer so the UI is not a sticker
- give the shot a reason to stay: a slow push in the comp, and a Ch 02 cue in frame (the passport corner).

Two more checks:
- Nothing in the plate breaks the no-text rule outright.
- But the deck's dotted strip and the chin badge are letter-like and should go.

## fixes

- **priority:** 1
  
  **camera:** screen
  
  #### problem
  
  A crumpled, wavy glossy band runs across the hinge directly under the panel:
  - It covers about 1,270 px wide at raw y 1085-1160.
  - Raw p95 is 131 and max 151, graded p95 110.
  - It is the panel mirrored in the generated laptop's lumpy hinge and deck-back surface, and it reads as cling film.
  - It also carries the letter-like dotted strip at raw x 1745-1900, y 1090-1110.
  
  #### fix
  
  In laptop(), after the 'laptop key well' box, cover the strip between the key well and the lid with flat matte geometry:
  1. Add a bevelled box, sk.box('laptop hinge cover', ...):
     - It runs from the key well's back edge (x = -0.009 + 0.066 = 0.057 in prop space) to xs(zbot) - 0.002. Compute the depth from those two values rather than hard-coding it.
     - Make it 0.325 wide, 0.004 thick, top at z 0.0262.
     - Use mt.plastic('keyboard surround', (0.019, 0.021, 0.023), 0.65, spec=0.24) and bevel 0.0015.
  2. Add a hinge barrel: sk.cyl with radius 0.0055 and length 0.30, axis along Y, at the lid's foot (base + up * 0.004), in the same material.
  3. Add both objects to the placement loop `for o in (scr, li, fx, deck, keys, liner)` and to the returned list.
  4. Re-render screen at 2560x1440.
  5. Target on the raw frame: band y 1085-1160, x 620-1950 has p95 of 60 or less, with no wavy highlight and no dotted strip.
- **priority:** 1
  
  **camera:** screen
  
  #### problem
  
  The palm rest along the frame's bottom edge is a bright glossy band:
  - Raw y 1370-1440 has p95 149, graded 112.
  - It is the panel's mirror image in the generated body. With roughness at 0.12 added, the body is still too glossy.
  - It is the brightest thing that touches a frame edge, and it pulls the eye out of the bottom of the frame.
  
  #### fix
  
  Raise the laptop body's roughness:
  - Either change props.load('laptop', ..., rough_add=0.12) to rough_add=0.45,
  - or, for the screen camera only, in apply_camera() add 0.3 to Roughness on every material under the laptop holder (G['laptop'][0].children_recursive).
  
  If the band is still above target, extend the matte key well forward over the palm rest:
  - depth 0.132 to 0.20
  - centre x -0.009 to -0.043
  
  Target: raw p95 of 80 or less in y 1370-1440. Keep a soft sheen there, not a hard band.
- **priority:** 2
  
  **camera:** screen
  
  #### problem
  
  Two more letter-like or legend-like marks remain:
  1. A short dashed bright mark centred on the lid chin under the panel, like a model badge. It is at raw x 1265-1350, y about 1022, with max 42 on a 10 chin.
  2. Pale pips between the top-row keys, raw p99 146 in y 1155-1185. They are the generated keycaps' old legends showing through the gaps.
  
  DECISIONS bans anything letter-like.
  
  #### fix
  
  1. Chin: add sk.box('lid chin cover', (w + 0.011, 0.018, 0.0003), ...) in the 'LCD bezel' gasket material.
     - Place it at centre - up * (hh/2 + 0.014) - nrm * 0.00032, with the same rot as the liner, so it covers the chin under the panel.
     - Add it to the 'screen spill' group and to the placement loop.
  2. Pips: raise 'laptop key well' to centre z 0.0250 with thickness 0.0040, so its top is at 0.0270.
     - Raise the key boxes in add_box from z 0.026 to 0.0285.
     - Target: in y 1155-1185, raw p99 of 70 or less, and no pale specks between keys.
- **priority:** 2
  
  **camera:** screen
  
  #### problem
  
  The plate has no screen matte and no glass layer:
  - render_paper_mask() covers only page, page_foot and pair.
  - laptop_screen has no pass_index.
  - A pinned UI with no reflection over it will read as a flat sticker on a glossy-bodied laptop.
  
  #### fix
  
  1. Set bpy.data.objects['laptop_screen'].pass_index = 1 and add 'screen' to the cameras in render_paper_mask(). Export frames/raw/evidence_table/screen.mask.png from the same render.
  2. Export a glass layer, screen.glass.png:
     - In a second pass, set the 'laptop screen' material's emission strength to 0.
     - Give the panel a near-black base (0.005), roughness 0.18 and specular IOR level 0.5.
     - Keep the lamp at ch02 level (0.25) and render only the panel, holdout elsewhere.
  3. The comp screens the glass layer over the pinned UI at about 0.3-0.5, and expands the quad by 0.3 px with a full homography.
- **priority:** 3
  
  **camera:** screen
  
  #### problem
  
  Nothing in frame says Ch 02 except the screen:
  - passport_c2 and passes_c2 are hidden.
  - The framing is a centred, static, frontal mockup with about 85 px of headroom over the lid.
  
  There is also a thin grey hairline around the bezel:
  - It sits 14-24 px outside the panel and peaks at raw p95 33-45 against a bezel median of 9-12.
  - It is the step between the 'LCD inner bezel' gasket and the lid's raised lip, and reads as a second frame line.
  
  #### fix
  
  1. Remove 'passport_c2' from the screen camera's hide tuple, so the passport's top edge enters the bottom-left corner out of focus.
     - If it lands on the keyboard, move it with an extra screen-only location offset.
     - The aim is that the shot reads as the same night as the laptop camera.
  2. Widen the gasket to cover the lip: sk.box('LCD inner bezel', (w + 0.016, hh + 0.015, 0.0003), ...).
     - Target: the 14-24 px band has p95 of 1.3x the bezel median or less.
  3. Plan a 3-4% push-in in the comp so the insert can hold for 4 s or more.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  Five frames are still the 04:54 renders:
  - overhead: 27.8% of graded pixels below luma 8, vertical tone steps, and a slate-tile passport
  - push: 55.7% below 8
  - purses: the haze bank on the burgundy bag
  - laptop and passport
  
  Two plates are also stale:
  - page.jpg (09:22) still shows the khaki marker and the pair pen.
  - pair.jpg (10:03) predates HEAD's 88-degree spot, the hidden lamp meshes, the 0.25 mm lift and the hidden cone_haze.
  
  The stage score cannot move until these are re-rendered.
  
  #### fix
  
  Re-render from HEAD and regrade with A fixed:
  - overhead, push, laptop, purses and passport at 1280x720 or 2560x1440
  - page, page_foot and pair at 2560x1440, with corners and masks.
  
  Then check the r7 targets:
  - overhead: under 5% of graded pixels below 8
  - pair: document_left's (5 mm, 5 mm) point at 0.92 or more of its (30 mm, 30 mm) point
  - page marker: hue 52-58 degrees and saturation 0.45 or more.
  
  If overhead's far wood still grades under 8, add the light-linked warm 0.6 x 0.4 m area light from r7 at (0.35, 0.15), 1 m above the table.
