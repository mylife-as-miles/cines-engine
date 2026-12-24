# critique:evidence_table#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 6

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 5

**cast:** 5

**story_read:** 6

**technical:** 7

## rule_violations



**pro_level:** False

## verdict

Rules are clean: no people, no text or brand, no amber or red (graded colour is neutral-cold throughout; nothing clips; the brightest raw pixel is 231). The craft is not at the fern bar yet. The record pages read as foam board or stretched canvas, not paper. Every sheet has a constant 4-8 px black band along its shadowed edges (page bottom and right, page_foot lower edge, overhead page_b and page_c). It reads as a thick dark side face plus a hard offset shadow, so the paper looks 3-5 mm thick and raised. The sheet faces are perfectly uniform with no tooth, cockle or falloff, and the composited type will sit on a lightbox. page: a dead-centre, square-on rectangle with a pen beside it. It is serviceable as a comp plate, but static, and the pool's left edge is a clean spotlight arc. page_foot: the bottom 35% is a soft grey slab (the rounded front edge) over black. The wood at this grazing angle is a horizontal smear, which is the 'streaky' look the brief bans. overhead: the lamp is a big black dome with no glow (the practical does not read as lit). The closed folder is invisible. The pages crowd the right third. The bottom 15% is a flat band. The wood grain is regular cartoon ellipses. The table is nearly empty: one page, a pen and a ring stain do not say 'the case file'. The last film's evidence_table had more life. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/evidence_table.critique1.json; enlarged crops are in $WORK/crit_et/.

## fixes

- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  Paper reads as thick board or canvas: a constant dark band 4-8 px wide runs along each shadowed edge (the side face plus a hard offset shadow), and the corners are rounded like card.
  
  #### fix
  
  In evidence_table_paper.py set the sheet thickness to 0.0001-0.00015 m, or use a single-sided plane. Remove the edge bevel or cut it to under 0.05 mm. Give any side face the paper material, not a dark one. Seat page_main 0.2 mm above the wood, with only the lifted corner higher. Raise the lamp's soft size to 0.03-0.05 m so the contact shadow grades from a 1 px dark line into nothing over 3-6 px instead of a uniform black stripe. Check this enlarged on page's bottom-right corner and page_foot's lifted corner.
- **priority:** 2
  
  **camera:** page
  
  **problem:** The sheet face is a uniform grey-white lightbox: no fibre, cockle or falloff.
  
  #### fix
  
  Paper material: add a fine tooth bump (noise scale about 350-500 per m, strength 0.015-0.03). Raise the cockle to 1.2-2 mm amplitude over 6-10 cm wavelengths, plus a faint tri-fold crease at 1/3 and 2/3 height (0.3 mm ridge). Vary the albedo by 0.76-0.82 with a low-contrast noise. Keep roughness at 0.85-0.9. Aim the lamp so the page carries a 20-30% falloff from its top-left to its bottom-right corner.
- **priority:** 3
  
  **camera:** page_foot
  
  #### problem
  
  The bottom third is a soft grey slab (the rounded front edge) over black, and the table top at 36 deg is a horizontal smear of streaky grain.
  
  #### fix
  
  Tilt the aim up 3-5 deg, or raise the camera z by about 4 cm, so the front face and the dark below fill at most the bottom 15%. Set worn_wood streaks to 0 here. Add pores and fine scratches as bump (scale 800-1500, strength 0.02). Use f/11, or move focus 2 cm closer, so the foreground is not a blur band. Optionally lay a soft pen end or a second sheet's corner into the lower-left as a foreground layer.
- **priority:** 4
  
  **camera:** overhead
  
  **problem:** The lamp is a large black dome with no glow (the practical does not read as lit) and it dominates the top-left.
  
  #### fix
  
  Rotate the lamp head 15-25 deg toward the camera so the inner enamel rim and a sliver of the bulb show. Give the bulb an emission of 6-12 neutral-cold (0.86, 0.92, 1.0) so it blooms slightly. Raise the reflector's inner albedo to 0.7. Pull the lamp base 8-12 cm further out of frame so only the head and arm enter, the head covering no more than about 12% of the frame width.
- **priority:** 5
  
  **camera:** overhead
  
  **problem:** The folder is invisible, the pages crowd the right third, and the bottom 15% is a flat band.
  
  #### fix
  
  Move the folder 0.10-0.15 m toward the pool. Give it a grey-board value of 0.22-0.28 with a lighter worn spine and edge. Spread page_b and page_c by 3-5 cm and rotate them 6-10 deg further apart. Let the floor spill fall off left to right (0.3 to 0.05), and give the table's front arris a thin highlight so the band reads as an edge and a floor, not a slab.
- **priority:** 6
  
  **camera:** all
  
  **problem:** Set dressing is too sparse to say 'the case file'; nothing shows that someone works here.
  
  #### fix
  
  Add blank, cold props built in Python. A 3-5 sheet stack with a plain black binder clip (19-32 mm). A pencil or a second capped pen at 10-20 deg. A closed grey document box or second folder at the pool's far edge. A matt grey mug (roughness 0.6, value 0.25, no warm tint) at the dark top right. Keep everything off page_main. In the page camera, show only a soft corner of the stack at the top right. No text or logos.
- **priority:** 7
  
  **camera:** page
  
  #### problem
  
  The page sits dead centre and square-on, with a big empty dark wedge at top-left and a crisp spotlight arc for the pool edge.
  
  #### fix
  
  Rotate page_main 3-6 deg about Z, and truck the camera so the page centre sits about 45% from the left with the pen in the right third. Keep about 70% frame height; the corners and matte handle the rotation. Raise the spot blend to 0.7-0.85 so the pool edge grades over 15-25% of the frame. Let one corner of another sheet or the folder sit soft at the top-right edge for depth.
- **priority:** 8
  
  **camera:** overhead
  
  **problem:** The wood grain is regular large ellipses (cartoon knots), and the boards share one tone, so it reads as CG.
  
  #### fix
  
  In worn_wood: cut the ring contrast by about 50% and stretch the grain 4-6x along the board length. Add a per-board offset (±0.04 value, ±0.01 hue) by board index. Vary roughness 0.45-0.7 with a large noise. Add fine scratches and dents near the front edge. Lift the albedo so the graded wood reads as dark brown-grey (mean about 50 rather than 42) without greying the shadows.
