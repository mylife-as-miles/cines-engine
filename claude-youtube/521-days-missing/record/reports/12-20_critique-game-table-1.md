# critique:game_table#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 6

**story_read:** 6

**technical:** 7

## rule_violations



**pro_level:** False

## verdict

A competent noir void with clean renders (no clipping anywhere: raw max 235 on chain_4, no fireflies), good contact shadows and a nice haze cone, and top is a clear graphic that carries its beat. It is not at fern level yet. (1) The amber on chain_4 is not a rim. It is a broad, khaki-tan wash over half of each pawn and over the block's whole left face, so the block reads as a light-wood box and the signal colour reads as a material. (2) final_chain_matte_4 has a 0-value notch line along the block's front base inside its pool, which is a hole in the deliverable. (3) In two, a double plank seam or crack runs on the table exactly between the pawn bases, where the amber thread will be drawn, and the two rotationally symmetric pawns cannot read as 'turned toward each other'. They are also darker than the soft ring behind them. (4) shadow does not land the hidden-role beat: the odd pawn's shading and its shadow look physically consistent, and the neighbours' shadows point three different ways, so a viewer sees a normal pawn. (5) In ring, the ring does not read as a circle from the level camera: two pairs of pawns overlap (around x 500-535 and x 915-930), there is no table edge, so the planks read as a floor, the cord is lost so the shade floats, and an unexplained dark slab (the card stack) sits at the pool's left edge. (6) The pawns are untextured matte clay with no lathe marks, wear or edge catch, and the table scratches are long, ruler-straight CG hairlines. (7) pair has bright out-of-focus pawns cut by the left frame edge, and the subjects are darker than the background pawns. ring_out has a flat, empty grey floor across the bottom third. (8) chain is a square-on, centred, evenly spaced product line-up, and chain_0 is nearly crushed (graded 99.9th percentile 49). No hard-rule breaches: no faces, hands, figures of the accused or the other child, text, logos or red. Amber appears only on the chain signal and its reflection. Saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/game_table.critique1.json

## fixes

- **priority:** 1
  
  **camera:** chain_matte_4
  
  #### problem
  
  final_chain_matte_4.png has a black (0) outline at the block's front-bottom edge and front-left base inside the white pool (about px 1010-1120, y 385-410). Composited, it will show a dark line from the chain_0 plate around the FBI block in the LIT and FBI-only states.
  
  #### fix
  
  In set_matte(k), make the pool matte and the piece matte a union: render the pool disc with matte_white at z = table top + 0.0005, and put matte_emit on every polygon of chain_4_block, including the bevel faces and the bottom cap. If the block's bevel modifier leaves a gap, set the block's matte material on all slots and turn off its shadow casting (visible_shadow = False) in the matte pass so the pool stays 255 under its contact edge. Then check with numpy that the matte has no 0-pixels inside the pool ellipse.
- **priority:** 2
  
  **camera:** chain_4
  
  #### problem
  
  The 'amber rim' is a broad side wash, desaturated to khaki after the grade. On the block it floods the whole left face, so the block reads as a light-wood box and the signal reads as a material, not as light.
  
  #### fix
  
  Make each rim a real edge light. Use one small spot or area light per piece (size 0.01-0.02 m, spot_size 20 deg), placed behind the piece at 150-165 deg from the camera axis and 3-5 cm above its top, aimed at the piece's silhouette edge. Colour about (1.0, 0.52, 0.16), with energy raised until a 2-5 px saturated edge survives the grade. Put the rim on the block's back-left vertical edge and top edge only, raking at under 10 deg to the left face so the face stays dark with a bright edge. Set block_paint roughness to 0.55 and add a faint 0.6 mm bevel so that edge catches. Keep the cold top pools as they are.
- **priority:** 2
  
  **camera:** two
  
  #### problem
  
  A double plank seam or crack runs on the table from the left pawn's base to the right one's, exactly where the amber thread will be composited, so it will double or fight the thread. The pawns cannot read as 'turned toward each other', and the pair is darker than the soft ring behind, so the eye goes to the background.
  
  #### fix
  
  In game_table_mats.table_wood, rotate or offset the plank mapping (or move the joint) so no plank joint passes within 3 cm of the segment between the two_girl and two_other bases, and mask _scratches to 0 in that band (a gradient mask in object space). Lean each pawn 4-6 deg about its local horizontal axis toward the other (rotation_euler set so the tops tilt together) so 'turned toward' reads. Add a weak cool kicker (area light 0.05 m, about 6500 K, from behind and above the pair) or move the pair 2-3 cm toward the pool centre so their tops and edges carry more light than the blurred ring. Rewrite two_positions.json afterwards.
- **priority:** 2
  
  **camera:** shadow
  
  #### problem
  
  The hidden-role beat does not read. The odd pawn's own shading matches its shadow (lit cap upper-left, shadow falling right-back), so it looks normally lit, and the soft neighbours' shadows point left, toward camera and back, with no common direction to contradict. The lamp and the pool centre are out of frame.
  
  #### fix
  
  Re-aim the shadow camera about 25-30 deg down at 55-60 mm, f/7-8, so the odd pawn, two neighbours on either side (all in acceptable focus) and the bright pool centre are in frame. Turn the ring so both neighbours' shadows clearly fan away from the hot centre while the odd one lies on the centre side. Keep the odd pawn's surface shading from the true lamp (its lit side facing the centre), so its shadow visibly falls on its lit side. Keep the ghost-light setup, but check that only the shadow is mirrored.
- **priority:** 3
  
  **camera:** ring
  
  #### problem
  
  From the level camera the ring reads as a scattered group, not a circle: two pairs of pawns overlap in silhouette (x about 500-535 and 915-930). There is no table edge, so the planks read as a floor and the pawns as bollards. The cord is invisible, so the shade floats like a disc. An unexplained dark slab (the card stack) sits at the pool's left edge, and the ring is barely right of centre (about x 710).
  
  #### fix
  
  Raise the ring camera to about 22-30 deg elevation, keeping the lens shift for the vertical cord, and turn the ring about 18 deg (the ring() start angle) until no two pawns overlap. Move the camera so the ring centre sits at about x 800-830 of 1280. Bring the table's round edge into frame as a bevelled rim (0.004 m bevel, wood end grain slightly lighter) caught by the pool's falloff. Make the cord read: set fabric_cord rgb to about 0.04 and add a faint back light (area light, energy low, behind the cord) so a 1-2 px line rises from the shade. Either light the card stack's edges so it reads as face-down cards (edge rgb 0.46 already exists: move it 4-6 cm into the pool's falloff) or remove it from this camera.
- **priority:** 3
  
  **camera:** shadow, pair, two
  
  #### problem
  
  The pawns are untextured matte clay with no lathe rings, wear or edge catch, and the collar and base lip show no highlight. The table scratches are long, ruler-straight parallel hairlines that read as procedural (very visible in shadow and top).
  
  #### fix
  
  In pawn_paint: roughness 0.5 with noise variation of +-0.08 (noise scale about 60), a faint lathe-ring bump (wave texture BANDS on object Z, scale about 300, bump strength 0.015), and edge wear (Geometry Pointiness or an AO node driving a 10% lighter, rougher paint on the base lip and the collar). Add a 0.3-0.5 mm bevel to the lathe profile's collar and base lip edges so they catch a thin highlight. In _scratches, multiply by a broken noise mask so each scratch is 2-6 cm long, and halve the density.
- **priority:** 4
  
  **camera:** pair, ring_out
  
  #### problem
  
  In pair, two bright out-of-focus pawns are cut by the left frame edge, and the subjects are darker than the bright blurred pawns behind them. In ring_out, the bottom third is an empty, flat, dark-grey floor gradient (the 'big flat grey slab in the foreground' the lessons warn about).
  
  #### fix
  
  pair: yaw the camera 8-10 deg right, or turn the ring, so no pawn is cut by the frame edge. Raise the spot blend or narrow the pendant cone slightly, or move the pair 2 cm toward the centre, so the in-focus pair is brighter than the background pawns. ring_out: lower the camera 1-1.5 cm or tilt it up 3-4 deg so the floor takes about 25% of the frame, and let the table's edge or its grain catch a little falloff from the pool so the foreground has texture rather than an even ramp.
- **priority:** 4
  
  **camera:** chain_0, chain_4
  
  #### problem
  
  The chain is a square-on, centred, evenly spaced line-up, which reads as a product shot. chain_0 is nearly crushed (graded 99.9th percentile 49, mean 10), so its 'faint cold fill and edge light' barely separates the pieces from the black.
  
  #### fix
  
  Yaw the chain camera 10-15 deg so the row recedes slightly from left to right (keep the spacing so every word anchor still has clear table in front of it), and lower it about 1 cm for a little more height in the pieces. Keep chain_0, chain_4 and the mattes on that one camera and seed, and rewrite chain_positions.json. For chain_0, raise the cold edge light about 2x (or add a 6500 K back-top area light at low energy) so each silhouette carries a 1-2 px cool edge and the graded faces sit at about 20-30, not black.
