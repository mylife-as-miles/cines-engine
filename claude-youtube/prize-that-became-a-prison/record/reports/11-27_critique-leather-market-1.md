# critique:leather_market#1

*Helper report, 2026-11-27 00:44 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4

**story_read:** 4

**technical:** 6

**pro_level:** False

## verdict

Not at a fern bar yet. The stall frame is the only one that works: a believable wall of bags, a bare tube and Dawn as a small dark figure facing it. Even that frame has a product-catalogue grid of pastel bags and a big flat grey counter slab filling the lower right. The wide has good bones: a long shuttered lane, wet concrete and reflections, and the shutters are well modelled. But 53% of the graded frame sits below 5/255, with dead black bands at the left 18% and right 15%. The lit stall is not the brightest thing in the lane (the foreground batten at top right competes with it). Most important, the beat does not read: no bag is visible, there is no stallholder, and Dawn stands apart in the lane facing the camera with her hands splayed instead of watching the handover. The puddle edges are blotchy camouflage noise, not water. The purchase close-up is the weakest. Two pale stone hands lie mirror-symmetric on a lumpy black duffel that fills 60% of the frame, so nothing pushes and nothing takes. The camera is near level, not looking down. The foreground holds an unexplained flat dark slab (it reads as a tablet) and a 'tape roll' that reads as a candle or a cheese wheel. The lighting is flat overhead fill with no rake on the bag. The renders are technically clean: no clipping, low noise, no fireflies. Means: about 5. No legible text or brands seen.

## fixes

- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  Hands are mirror images: same height, same flat pose, same value, both resting on the top. There is no push and no take, so the transaction does not read and looks staged.
  
  #### fix
  
  In pose_buy, break the symmetry. Stallholder (L hand): put the heel of the palm against the bag's far END face, not the top. Wrist target about BX+0.40 at bag mid-height (bag_top-0.12), wrist dorsiflexed about 30 deg, fingers spread and curl 6, chest lean 18 deg toward the organiser, so the hand reads as pushing. Organiser (R hand): close it around the strap. Raise the strap loop 4-6 cm off the bag (edit the hero bag's strap verts or add a separate curve strap), set fingers to 70-80 curl and the thumb over the strap, and set the wrist 6-8 cm higher than the stallholder's. Darken the organiser's hand with hands_stone(value=0.28) so the two men differ. Check the palm contact from this camera (no gap under the palm).
- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The camera is near level and on the bag's axis. The bag fills about 60% of the frame as a black blob, and the brief's 'looking down onto the counter' is not delivered.
  
  #### fix
  
  Move the camera to about loc=(1.0, 3.3, 2.15), aimed at the bag centre (BX, BY, TOP+0.08), lens 50, fstop 2.8. That is about a 40 deg down angle, offset 30-35 deg off the bag's long axis so the bag lies diagonally across the frame. Keep the bag at 35-45% of the frame width, with the counter edge running diagonally and the tags and tape readable in the lower third. Keep both men's sleeves entering from the frame edges.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  The beat does not read: no bag is visible and no stallholder. Dawn stands apart, faces the camera and is the brightest object; the organiser just reaches into a stall.
  
  #### fix
  
  Unhide the Stallholder in the wide and put him behind the counter, lit by hero_ceil_a. Turn the hero bag so its long axis faces the lane and is half off the counter edge in the organiser's grip, silhouetted against the bright bag wall. Rotate Dawn to face the stall (about 75 deg toward +X, a 3/4 back view to the camera), 1.0-1.2 m behind the organiser, and pose her hands loosely clasped in front (l_arm/r_arm forward 20-25, elbow 35). Lower her skin value in this camera (hands_stone and the face to about 0.38) so she does not out-shine the stall.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The lit island is weak. The stall barely spills into the lane, the nearest lane batten (top right) is a competing hot spot, and 53% of the frame is crushed black, with dead bands at both sides.
  
  #### fix
  
  TRIMS wide: raise hero_ceil_a/b to 3.0-3.5x and lower hero_lane from 1.7 to 0.9. Turn off, or set to 'dim' at about 15 W, the nearest lane batten at frame top right. Add a 1.4 x 2.2 m area light in the stall's open front facing -X into the lane, 70-90 W, colour (0.85, 0.93, 1.0), so a hard-edged pool of light lies on the wet floor and the puddles reflect the stall's interior. Make the left wall readable: a dim_stall or one warm bulb (6-10 W) behind a shutter raised 30 cm on the left at mid-depth, plus a slightly higher shutter specular (roughness 0.35), so the left 20% shows ribs rather than black. Check that no more than 25-30% of pixels fall below 5/255 after grading.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The wet floor mask is blotchy, camouflage-like noise with hard edges, scattered everywhere; it does not read as puddles in low spots.
  
  #### fix
  
  In the lane floor material, replace the wet mask with Noise scale 0.6-0.9 m, detail 2, through a ColorRamp smoothstep (0.48-0.55) multiplied by a gradient that favours the centre drain and the wall feet. Use three bands: puddle roughness 0.03 with a flat normal, a damp halo roughness 0.25 with albedo darkened 15% over 10-15 cm, and dry concrete roughness 0.65 with aggregate bump. Add a few tiny ripple bumps in the puddles.
- **priority:** 2
  
  **camera:** purchase
  
  #### problem
  
  Foreground props fail. The black carrier-bag stack reads as a tablet or ledger slab. The tape is a solid cylinder with a disc on top (a candle or cheese wheel).
  
  #### fix
  
  counter_tape: model a real annulus (outer r 0.048, inner r 0.036, height 0.048) with a cardboard core 3 mm thick (an inner tube, a true hole through to the counter) and packing-tape material: amber (0.55, 0.38, 0.16), transmission 0.3, roughness 0.15, with a 4 cm loose tail curling onto the counter. Replace the slab with 4-6 folded thin black poly bags: subdivided planes with crease displacement, offset 1-2 cm each, roughness 0.45, edges catching light. Move the blank-tag bundle closer to the camera and fan it with the string loose.
- **priority:** 2
  
  **camera:** stall
  
  #### problem
  
  The wall of bags is a regular product grid: even rows and columns, every bag flat to the wall, too many pastels (cream, lilac, pale pink) under even light. It looks like a boutique catalogue, not a crammed market stall, and the four source models are noticeably cloned.
  
  #### fix
  
  In hang_wall, jitter hook x by +/-0.05 m and row z by +/-0.06 m. Hang 2-3 bags on about 40% of hooks, each 4-6 cm forward of the last, with random yaw +/-10 deg and roll +/-5 deg so handles splay. Scale the copies 0.85-1.15 non-uniformly (x vs z) to break the clones. Re-draw the palette toward real leather: 60% blacks, browns, cognac and burgundy at val 0.2-0.45, 25% navy, olive and taupe, at most 15% light (cream, pale pink, grey). Add a few clear poly dust bags over some bags. Let the light fall off toward the floor and the left wall (move hero_ceil_b toward the counter or add a barn-door blocker) so the top rows glow and the lower rows go dim.
- **priority:** 3
  
  **camera:** stall
  
  #### problem
  
  The counter fills the lower right quarter as a flat, featureless grey slab (a lesson already in the brief). The black extra bag stands end-on and reads as a backpack, not a duffel.
  
  #### fix
  
  Either move the camera about 0.4 m left and to aim (3.4, 5.7, 1.3) so the counter takes at most 18% of the frame, or dress it: a brushed steel top with scratches and a dented bevelled front lip (bevel 6 mm), a laminate front with a scuffed lower edge, a rolled cable and a stack of carrier bags. Rotate the hero bag 30-40 deg on Z so its long side and both handles show in 3/4 view, and add a rim from hero_ceil_b so its silhouette separates from the wall.
- **priority:** 3
  
  **camera:** stall
  
  **problem:** Dawn's chin is not lifted, and from directly behind she reads as an exact back view, not a lost profile.
  
  #### fix
  
  In pose_look, raise the aim target to about z 2.6 and add head pitch -18 to -22 deg (chin up) plus chest (-6, 0). Rotate her holder 12-15 deg so the camera sees her cheek and jaw line edge-on against the bright bags. Curl the fingers of the right hand that hangs by the shelf to 40 and move it 4 cm off her thigh.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The lane reads as a storage-unit corridor, not a Chinese leather market: the cables, awnings and clutter are not visible.
  
  #### fix
  
  Light the overhead: let lane battens graze the corrugated awnings (set their energy so the awning undersides read at about 0.05-0.1). String 3-5 sagging cable bundles (the catenary bundle helper, sag 0.25-0.4) across the lane at 2.6-3.2 m so they silhouette against the haze. Add stacked cardboard cartons and a folded hand trolley outside two shutters, a tarp-covered bale and a plastic stool. Hang 2-4 bags from an S-hook rail outside the hero stall's front post so the trade reads from afar. Keep all cartons blank.
- **priority:** 4
  
  **camera:** purchase
  
  #### problem
  
  Flat overhead fill: the duffel's wrinkles are lit softly from above with no raking light or rim, and the counter is uniform grey.
  
  #### fix
  
  Cut the overhead contribution: TRIMS purchase hero_ceil_a 0.6. Make hero_alley a narrower key (size 0.05 x 0.8, energy 30-40) at a 35-45 deg rake from the stallholder's side so the PVC folds get hard highlights and a shadow side. Add a 0.3 x 0.3 rim at 15 W behind the bag at counter height. Counter top: roughness 0.35-0.45 with brushed anisotropy and a slight scratch/grime map, plus a bevelled front edge.
- **priority:** 4
  
  **camera:** all
  
  **problem:** The hanging bags have a uniform satin CG sheen with no seams or edge piping; up close they read as soft plastic.
  
  #### fix
  
  Per copy, randomise rough_add between 0.15 and 0.35 and add a fine leather-grain bump (Voronoi scale about 400, strength 0.05). Give the edges a slight darkening from an AO or pointiness mask (edge piping and wear), so neighbours differ in sheen as well as hue.
