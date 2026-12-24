# critique:C26:void_stage

*Helper report, 2026-11-27 13:51 UTC*

## scores

**composition:** 7

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 4

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

The cut from match to bags now works as a match cut, and bags is the best frame on the stage. Four things are fixed since r4:
- Both plates are native 2560x1440.
- They share the 0.03 lens shift.
- The tag is gone from both, so nothing vanishes.
- The pocket holds across the cut: graded median 41 in the room against 38 in the void (it was 75 against 28).

In my 1920 build (push 1.00 to 1.04, the shoot.py grade, temporal grain), phase correlation of the gradients either side of the cut gives a (0, 0) px shift on the case, the duffel and the handle. The room goes in one frame and the bags do not move.

Two weaknesses remain in the final image itself:
- **The trolley handle turns into a ghost.** In the room it is a solid dark U: the posts are 22 and 27 graded against a wall of 40-42. In the void the posts are 17 and 22 against haze of 20-23, and the grip body is 25 against 21-23. Only the top rim line survives, and it is about 1.4x dimmer than the room's (peak 98 against 136). After YouTube compression the handle will read as a bar floating over the case.
- **The pool still has a scratch.** The diagonal sheet-end joint on the right of the pool (the r4 priority-3 fix) has not been applied.

The match plate has one new problem for the first YES. A dark horizontal line runs across the whole width at plate y 81-87 (2560 px), which is y≈62 at 1920. That is 4 px above the YES cap tops (y 66), so it runs tangent to the serifs for the whole first landing.

The stage as a whole cannot pass. dawn, dawn_high, cell_close and cell_far are still the 07:30 renders, so every r4 failure is still in them:
- Dawn reads as a man in a flat cap, with bell cuffs and tube trousers.
- The cell's barred patch reads as white cards.
- None of the six cut cameras has a published frame.

Cast stays at 4, and materials and set dressing stay at 5. bags alone is about a 7 and would sit in a fern film once the handle and the joint are fixed.

## answers

Method:
- I scaled both raw masters to 1920 exactly as gfx/plate_type.py does (k = 0.75 · z · push, with its clamped bx/by and the spot darkening). I graded them with GRADE from scenes/shoot.py (allf=t+u) and laid the real look-B type over them, rendered by gfx/type_render.js still yes at t = 2.9, 3.0, 3.1, 3.25, 3.5 and 4.5.
- I built a straight cut of 48 + 48 frames, with match pushing 1.00 to 1.02 and bags pushing 1.02 to 1.04, with and without YES. I judged frames 46-49.
- Values are graded 0-255 on the 2560 JPEGs unless marked raw.
- Files: $WORK/c26/cut_yes.mp4, cut_plain.mp4 and stills/.

1. **Pocket and lid values. They hold.**

   | Region | match | bags |
   | --- | --- | --- |
   | Pocket (x 980-1140, y 760-960), p50 / p90 | 41 / 48 | 38 / 56 |
   | Upper front panel ("lid", y 645-690), p50 / p90 | 62 / 89 | 73 / 89 |
   | Top face strip, p50 / p90 | 46 / 109 | 29 / 92 |
   | Top grab handle, p50 / p90 | 46 / 116 | 32 / 87 |
   | Left side panel | 25 | 28 |
   | Duffel front | 11 | 14 |

   Your 40/37 and 60/70 reproduce. The case no longer collapses on the cut. What changes is the gradient and the texture:
   - **Gradient.** The lower pocket goes from 48 to 33: front-lit in the room, falling off downward under the top spot in the void. That suits a change of light.
   - **Texture.** In the room the pocket shows a fine ripstop grid. In the void the grid is gone and the top light rakes soft diagonal creases and a scalloped right-hand piping into the pocket (about x 1180-1200, y 760-950). At 1:1 the fabric looks like a different, crumpled material. It is minor at 1920, but it is the one non-light change on the case.
   - **Zip glint.** The zip pulls glint up to 212 in the void (185 px above 140). That is small and believable.

2. **Disappearance of the room. It works.** In one frame the wall, the bench, the legs and the floor go, and the bags stay where they are (gradient phase correlation (0, 0) at 1920 on the case, the duffel and the handle).
   - The 1920 frame mean falls from 26.9 to 20.9, and the bright mass moves from the wall and bench top (35-42 and about 110-130) to the pool (106-125 at the front, up to 143 just left of the case).
   - The floor in the void sits at the bench top's image height, so the contact reads continuous.
   - The duffel's lit top drops from about 110-130 to 65-100, and its front hardly moves (11 to 14).
   - The one thing that reads as lost rather than relit is the trolley handle (see 3).
   - 41.7 % of the void frame is below 8 after the grade. That is right for a void, but watch the beam's haze gradient for banding on YouTube.

3. **Both handle outlines.**
   - **Trolley handle.** Its geometry registers. Its outline type changes:
     - Room: grip top rim peaks at 136. The posts (22 and 27) and the grip body (26) are dark on a 40-42 wall, so it reads as a crisp dark U.
     - Void: the rim peaks at 98. The posts are 17 and 22 against haze of 20-23 (3-6 levels), and the grip body is 25 against 21-23.
     - At 1920 on a good monitor the posts are just visible. Through compression the handle becomes a floating grey bar. This is the main defect left in the final image (fix 1).
   - **Top grab handle.** It reads in both, with a rim on its upper edge: p90 116 in the room against 87 in the void.
   - **Duffel straps.** They read in both, drawn by the rim.
   - **Your remark about the room's upper edge being stronger:** confirmed at a 1.4x peak ratio. That is acceptable; it is the posts that matter.

4. **Air above the case.**
   - **First YES** (baseline 283; ink y 66-286, x 675-1224): 97.7 px from ink to handle at push 1.00 and 92.2 px at push 1.04, on either plate. That is good.
   - **Second YES under the 9 % crop** (baseline 243; ink bottom 246-247 settled). PLATE.yes asks for cy 0.56, but plate_type's clamp pins the plate's bottom to the frame (by = H - dh), so the crop is effectively bottom-anchored. The push therefore lifts the handle toward the type:

     | Push | Handle top (y) | Settled gap | Gap at landing |
     | --- | --- | --- | --- |
     | 1.00 | 316.5 | 78 px | 74.5 px |
     | 1.017 (about t = 3 s of a 6.5 s shot) | 301 | 63 px | 60 px |
     | 1.04 | 286 | 49 px | 45 px |

     The figures are the same on both plates, because they register. There is no overlap at any point.
   - **The nearest ink is the foot of the Y's stem** (x≈725-765). It sits directly over the handle's right post (x≈747-759 at 1920) in both crops, so stem and post line up into one vertical. At 92 px that reads as a deliberate tie. At 45 px it reads as the Y standing on the handle.
   - **This is the lead's call, not the plates'.** Hold the push at 1.0 after the cut at t = 3.0, or run it only on the first half, and the second YES keeps 74-78 px.
   - **Also for the lead:** with from 1.45, the landing YES runs off the top of the frame for about 5 frames (ink at y 0 at t = 3.0 and 3.1, y 7 at 3.25). The serifs are clipped. from 1.25 or a lower anchor would avoid it.

5. **inspection_room match at native 2560 for the YES composite.** The field behind YES is quiet: wall p50 35, p10 28, p90 40. The mortar grid shows faintly and does not fight the letterforms.

   The problem is a full-width dark line at plate y 81-87:
   - It is about 10 raw levels deep in the centre and falls to 1-2 raw at the edges, so it is likely a shadow edge or a rail joint.
   - At 1920 it lands at y≈62, 4 px above the YES cap tops (66), so the serifs ride along it.
   - The push carries it up to y 43 by push 1.04, but it is tangent through the first landing.
   - Under the 9 % crop it is out of frame (y -29), so only the first YES is affected.

6. **Rest of the stage.** dawn, dawn_high, cell_close and cell_far are unchanged since 07:30 and keep all their r4 failures. bags carries these scores; the other frames hold them down.

## fixes

- **priority:** 1
  
  **camera:** dawn, dawn_high, cell_close, cell_far, plus pool, chair, cell_dawn, dawn_close, cell_floor, divide
  
  #### problem
  
  Four of the five published frames are still the 07:30 renders, so the stage's cast, materials and set-dressing scores cannot move:
  - Dawn reads as a man in a flat cap, with bell cuffs and tube trousers.
  - The cell's barred patch reads as flat white cards, and the pool's back edge is a hard arc.
  - The six cameras the cut uses have no published frame.
  
  #### fix
  
  Render the whole stage from the current void_stage.py (ac0fd1b or later) through scenes/shoot.py and publish it in one batch:
  - the 1280x720 64 spp finals;
  - pool and cell_dawn at their 2560 final_res.
  
  Before publishing, check these in dawn and dawn_close:
  - the bun projects at least 6 px clear of the skull;
  - the hand median is 50-60 graded.
- **priority:** 1
  
  **camera:** bags
  
  #### problem
  
  In the void the trolley handle loses its outline. Graded values:
  - the posts are 17 and 22 against haze of 20-23;
  - the grip body is 25 against 21-23;
  - only the grip-top rim remains, at a peak of 98 against 136 in the room.
  
  In the room the handle is a crisp dark U on a 40 wall. In the film's final image it becomes a faint bar floating over the case, and compression will remove the posts entirely.
  
  #### fix
  
  Add a pair of narrow rims for the handle in build_bags_island, after rim_bags. The case centre is hx, hy = G[0] + CASE[0], G[1] + CASE[1].
  
  for s, n in ((-1, 'L'), (1, 'R')):
      li = st.area(f'rim_handle_{n}', (hx + s * 0.55, hy + 1.3, 1.0), (hx, hy, 0.85), (0.12, 0.5), 12.0, (0.88, 0.92, 1.0))
      li.visible_glossy = True
      st.link_lights([li], receivers=_meshes(bags_pair[0]), tag=f'handle_rim_{n}')
  
  The lamps sit behind and to each side at handle height, so they draw both edges of each post and the underside of the grip. Linked to the case only, they light nothing else.
  
  Adjust the watts until, at 2560 graded:
  - each post edge sits at 12 or more levels above the haze beside it (target 35-45);
  - the grip's lower edge separates from the haze by at least 8 levels;
  - the case's side panels gain no more than about 6 levels;
  - the YES field (x 700-1860, y 100-440) keeps p90 at or below 30.
  
  Alternative: lift the haze behind the handle so the posts read dark on light, as in the room. Add a faint st.haze box from (hx-0.6, hy+0.4, 0.5) to (hx+0.6, hy+1.3, 1.5) at about 0.02 with drift. Aim for the haze beside the posts to reach 32-35 graded while the posts stay at or below 20. Check that the box's edges do not show.
- **priority:** 2
  
  **camera:** inspection_room match (for the first YES)
  
  #### problem
  
  A full-width dark horizontal line at plate y 81-87 (2560 px) lands at y≈62 at 1920. That is 4 px above the YES cap tops (y 66), so it runs tangent to the serifs through the first landing:
  - 10 raw levels deep in the centre, falling to 1-2 raw at the frame edges;
  - the push lifts it only to y≈54 by t = 3 s.
  
  #### fix
  
  Find the source:
  1. Render match once with 'match wall cutter' hidden (its 2.30 m box is the likely shadow edge).
  2. Check the block wall's top course or rail at that height.
  
  Then either move it out of the type zone or flatten it:
  - Move it: raise the cutter's z, or lower the cutter's front edge, so the line sits at or above plate y 20 (out of frame) or at or below plate y 165 (behind the letters, where the mortar already sits). The type is 1920 px wide over the plate's 2560, so 1 px at 1920 is 1.33 px on the plate.
  - Flatten it: bring it to within 4 raw levels of the wall.
  
  Do not move YES lower: that eats the 98 px of air above the handle.
- **priority:** 2
  
  **camera:** bags
  
  #### problem
  
  The pool still carries the diagonal sheet-end joint on its right (2560: from about (2135, 1090) to (2270, 1175)). It reads as a scratch in the final image. This was the r4 priority-3 fix, and it has not been applied.
  
  #### fix
  
  In void_stage_set.stage_floor, offset only the brick node's vector: br = _brick(nt, _vmath(nt, 'ADD', o, (-0.25, 0.0, 0.0)), 2.44, 1.22, ...). The other nodes keep `o`. This centres the front-row sheet on the bags' centre (world x -40.01) and puts its end joints 1.22 m out, past the pool's edge.
  
  Targets:
  - no end joint inside the lit pool;
  - the row joint behind the bags no more than about 6 raw levels below the floor.
  
  Re-check dawn, dawn_high and divide, because the offset moves the joints on every island.
- **priority:** 3
  
  **camera:** bags
  
  #### problem
  
  The pocket fabric changes character on the cut. In the room a fine ripstop grid reads under frontal light. In the void the top spot rakes the normal map into soft diagonal creases, and a scalloped, crumpled-looking piping runs down the pocket's right edge (2560: x≈1180-1200, y 760-950). The lower pocket also drops from 48 to 33.
  
  #### fix
  
  In bags(), for the case's materials only, scale the Normal Map node's strength by about 0.5. Raise 'case front return' from 85 W until the lower pocket (x 980-1140, y 900-1000) reaches about 40 graded, keeping the pocket median at or below 42 and the upper panel at or below 75.
  
  Targets:
  - crease contrast inside the pocket (p90 - p10) of 15 levels or less;
  - the weave grid visible at 1:1;
  - the right piping edge straight.
- **priority:** 3
  
  **camera:** bags (lead's compositor, gfx/type.html PLATE.yes)
  
  #### problem
  
  The 9 % crop at cy 0.56 is clamped by the plate's bottom edge, so the push drives the handle up toward the second YES:
  - 78 px of air at push 1.00;
  - 63 px at push 1.017;
  - 49 px at push 1.04.
  
  The foot of the Y's stem sits right over the handle's right post. Separately, the 1.45x landing runs the YES off the top of the frame for about 5 frames.
  
  #### fix
  
  No Blender change is needed. Pass these to the lead:
  - Freeze the push after the cut at t = 3.0, or limit the shot's push to 1.0-1.02. That keeps at least 63 px, and 74-78 px when frozen.
  - Change the landing to from 1.25, so the cap tops never leave the frame.
