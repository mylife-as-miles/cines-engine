# critique:game_table#2

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 7

**lighting:** 7

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 8

**cast:** 7

**story_read:** 7

**technical:** 6

## rule_violations



**pro_level:** False

## verdict

Clear progress since round 1, and no hard-rule breaches. There are no figures or faces, no text or logos and no red. The only warm pixels in the whole set are on chain_4: 2,385 pixels, the rims and their reflections, mean graded RGB about (129,115,103). The other seven frames have 0 warm pixels. ring_out is the best frame: a near-silhouette pawn at the edge of the haze with the ring as soft discs behind it. It would sit in a fern film. top now lands its beat (the upper-left pawn's shadow is the one spoke pointing in). shadow now reads too: the odd pawn's short shadow lies on the pool side while the others fan outward. two is clean between the bases, and its positions JSON matches the frame (bases at about x 440 and 832, y 461-466). The chain mattes are clean unions. It is still not pro level, for five reasons. (1) The chain mattes do not cover everything the lit state changes. chain_4 differs from chain_0 by more than 8 levels (up to 63) on 14,231 pixels outside all four mattes. These are the lit pieces' reflections in the table's satin coat: a vertical streak below each pool, strongest under the block. They lie exactly in the word zone (y 418-485), so the LIT=1-3 and FBI-only comps will lose them or cut them off hard at the pool's edge. (2) The amber rim is still a wash. It covers the block's whole left face and a 15-25 px band down each pawn's left side, and the grade turns it cream. It reads as pale wood, not as a hot amber edge. 73 raw pixels clip to 255 on the rim highlights. (3) The table wood reads as brushed metal, not wood. In shadow, pair and top it shows long parallel motion-blur-like streaks, with bright hairline 'rays' near the odd pawn's base. The pawns' lathe rings are evenly spaced stripes, with no wear or edge catch. (4) In ring, the lamp and its flat, hard-edged bulb dominate the upper middle. The ring is squeezed into the bottom 40%, about 550 px on the left is dead black, and the front pawn's base sits about 30 px above the bottom edge. The pool does not read: the table is lit almost evenly to its rim. (5) chain is still an evenly spaced line-up of four identical hard-edged elliptical spotlight pools under about 30% black frame.

## fixes

- **priority:** 1
  
  **camera:** chain_matte_1..4 (and chain_4)
  
  #### problem
  
  The mattes leave out the lit pieces' reflections in the table. Outside the union of the four mattes, 14,231 pixels differ by more than 8 levels (max 63) between chain_4 and chain_0: a vertical streak below each pool, toward the camera, in the word zone. LIT=1, 2, 3 and FBI-only comps will lose the streak or cut it off hard at the pool's edge.
  
  #### fix
  
  Do one or both of these. (a) In set_matte(k), give the table a glossy-only matte material instead of a black holdout (base colour 0, the same coat specular, roughness and bump as table_wood), so piece k's white emission reflects into the matte as it does in chain_4, then clamp to 1. Alternatively, (b) remove the reflection at the source: set specular_factor 0 on chain_rim_k and chain_pool_k as seen by the table, or raise the table coat roughness to 0.6 in a 6 cm band in front of each pool. Then verify with numpy: for each k, |chain_4 - chain_0| > 4 must fall inside matte_k, with fewer than 50 pixels outside every matte.
- **priority:** 2
  
  **camera:** chain_4
  
  #### problem
  
  The amber rim is still a broad warm wash. It covers the block's whole left face and a 15-25 px band on each pawn, and the grade turns it cream (about 129,115,103). It reads as pale wood, not as a signal edge. 73 raw pixels clip to 255 (block corner near x 999, y 234, and pawn 1).
  
  #### fix
  
  In _chain_rim, move each spot to 160-170 deg from the camera axis (now about 145), 2-3 cm above the piece top, spot_size 10-14 deg, blend 0.2. Rake the block's back-left vertical edge at 4-6 deg (now 16), so the face stays within 1.5x of chain_0 and only a 2-4 px edge and the top-left bevel glow. Cut energy about 35% (raw max at most 245). Also render a rim-only matte per piece (chain_rim_matte_k, rim light alone, white on black), so the edit can tint that edge to AMBER (1.0, 0.50, 0.13) after the grade, as SHOTPLAN intends.
- **priority:** 2
  
  **camera:** shadow, pair, top, two
  
  #### problem
  
  The table reads as brushed aluminium: long, parallel, motion-blur-like streaks across the whole frame, bright hairline streaks around the odd pawn's base, and no readable figure, pores or board changes.
  
  #### fix
  
  In game_table_mats.table_wood, change the figure noise mapping from (0.35, 9, 9) to about (0.8, 5, 5). Change the fine noise mapping from (0.25, 14, 14) to (0.6, 8, 8) and its weight from 0.24 to 0.12. Change the wave mapping scale from (0.12, 1, 1) to (0.3, 1, 1) and its distortion from 11 to 6. Set any coat anisotropy to 0. Raise the board-tone map from 0-0.22 to 0-0.4 so the planks separate, and make the pores sparser (map 0.62-0.70). Check a 2x crop of shadow around (540, 460): soft figure and pores, no hairline streaks.
- **priority:** 3
  
  **camera:** ring
  
  #### problem
  
  The lamp and its flat, hard-edged bulb dominate, and the ring is squeezed into the bottom 40% with 550 px of dead black on the left. The front pawn's base is about 30 px from the bottom edge. The table is lit almost evenly to its rim, so there is no pool and no lit island.
  
  #### fix
  
  Lower the aim about 4 cm, or pull back 8-10 cm with the same lens shift, so the front base sits at about y 610 and the shade's mouth at about y 200-230 (the shade may be cut by the top edge, the cord stays vertical). Narrow the pendant spot (spot_size about 20% smaller, blend 0.35) so the falloff ends 4-6 cm outside the ring and the table's outer third drops to about 30% of the centre. Give the bulb a soft glow: an emissive core inside a slightly larger frosted sphere, not a hard white disc.
- **priority:** 3
  
  **camera:** shadow, two, pair
  
  #### problem
  
  The pawns are uniform matte clay. The lathe rings are evenly spaced stripes (both bodies banded like a coil in two), and the collar and base lip show no wear or edge catch.
  
  #### fix
  
  In pawn_paint, halve the lathe-ring bump (to about 0.007). Give the wave distortion 2-3 times a noise multiplier so the spacing varies, and fade it out over the top 40% of the body. Add edge wear: Pointiness mapped 0.52-0.56 (or AO at 0.002 m) to a 12% lighter, 0.15 rougher paint on the base lip and collar. Add per-pawn roughness noise of +/-0.06 at scale 80.
- **priority:** 4
  
  **camera:** chain_0, chain_4
  
  #### problem
  
  Four identical, hard-edged, perfectly elliptical pools under about 30% empty black frame, with mechanically even spacing, read as theatre spots or a product line-up.
  
  #### fix
  
  Raise chain_pool spot_blend from about 0.15 to about 0.45 and vary each pool's radius by +/-10%. Tilt the camera down 2-3 deg so the black above drops to about 20% of the frame, keeping the word zone clear. Nudge the spacing irregularly (0, +1.5, -1, +2 cm along the row) and rewrite chain_positions.json, keeping one camera and seed for all chain renders.
- **priority:** 4
  
  **camera:** ring_out
  
  #### problem
  
  A bright, ruler-straight plank seam runs diagonally across the lower-left foreground and pulls the eye from the pawn. The out-of-focus ring overlaps in clumps (near x 340-380 and x 880-1000).
  
  #### fix
  
  Lower table_wood's joint mix weight from 0.9 to 0.6 and its width from 0.006 to 0.003, or offset joint_y about 3 cm so no seam crosses the bottom quarter in this camera. Yaw the camera 3-4 deg (pawn kept at about x 860) so the background pawns separate into distinct discs.
