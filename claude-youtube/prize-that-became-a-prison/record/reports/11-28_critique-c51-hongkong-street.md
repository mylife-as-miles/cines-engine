# critique:C51:hongkong_street

*Helper report, 2026-11-28 10:02 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5.5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5

**technical:** 6.5

**pro_level:** False

## verdict

Hongkong_street r4 is a small step up from r3 but still not a fern plate. Mean 5.56, lowest 4.5. The night canyon in `wide` is believable, with wet road, rails and wires, and its top title area is clean. `dawn` is still the best frame: a woman stopped at a window with real carriers in her hands. `window` is a quiet, well-lit shelf of handbags. Three things hold the stage back.

1. `company` is still in the published set, but SCRIPT_V3 retired it (rows 108 and 575: "it invents two male organizers"). The code still names one of the two men "Organiser". It reads exactly as what V3 forbids: Dawn walking between two men in dark suits.

2. The stage is built as four separately cheated stills. `apply_camera()` changes light energies, light visibility, the sky gain (0.16 in `wide`, 1.0 elsewhere), haze, glass reflectance, subdivision and whether Dawn shows in reflections, all per camera. The bags are placed by `matrix_world`, not parented to the hands. Every walker holds one solved stride. The sign layout is carved around the wide's 2D title rectangle. None of this survives a moving camera or moving figures.

3. Up close the street is still made of primitives. The signs are uniform colour slabs (magenta face std 3.6, white 7.6, no cabinet depth, grime or falloff). The near right building is one big lit grey balcony band (mean 64) with none of the AC units, cages or windows that dress the left side. The far tower's windows form an even grid like an LED panel. The road is empty of any vehicle. The walkers on the left pavement stand in an even line along the shopfront, like a queue of statues.

Next to the koi-pond stills, which have detail at every scale, this set has almost none below 1 m. No clipping anywhere (raw max under 254).

## answers

Q1. Do the loose walking pair and the companion ahead read as a social group (`company`)?
No. They read as an escort.
- Dawn, the "Organiser" and T1 walk abreast, in step and evenly spaced, all from behind and all in near-black. Dawn's jacket measures 22, the Organiser's 20 and T1's 40 on the raw frame.
- The two men have the same domed stone heads.
- The coded glances (+24, -12, -18 degrees) are invisible from behind; only the centre man's ear turns slightly.
- Nobody gestures and nobody carries anything. Her bags are hidden in this beat (`hide_render = beat == "company"`), which also breaks continuity with `wide` and `dawn`, where she holds them.
- The picture says "a woman between two men in suits": minders, not friends.

None of that matters, though. SCRIPT_V3 retires `company` because any version gives the organizers a number (two), a sex (men) and a look. That is exactly what this frame does, and the code even names one figure "Organiser". This is the frame the lead asked me to flag: it reads as a specific group of organizers. Do not fix the pose; remove the camera.

Also, Dawn's far leg in `company` reads as bare stone. On the raw frame it measures 50 against 24.6 for the near leg. Either the warm "boutique door spill" light is lifting the tights mask, or the mask misses that leg. Check it, because the same body is used in `dawn` and `wide`.

In `wide`, if that is what you meant: the pair walking away ahead of Dawn (W2/M5) and the couple coming toward camera on the left (M2/W1) do read as couples at 40-80 px. They correctly have no relation to Dawn. That is right for V3's 6:25 use ("its figures too small to count"), although at roughly 16 figures they can still be counted.

Q2. Does the display read separately from the gift bags?
In `dawn`, yes in space, but the display barely reads at all.
- The display sits behind glass at shoulder height; the gift bags hang at knee height in front of the glass.
- The display bags measure 33 mean luma, about 60 px tall. The olive bag is half hidden behind the slate tote, so together they read as two dark lumps.
- The brightest thing in the window is the shelf's lip-light line, not the bags.

In `window`, the separation is clear: olive, warm-taupe satchel and slate tote against the kraft and dark boutique carriers. The satchel is no longer one shade off the black gift satchel. The silhouettes are deliberately those of the evidence purses (COVERAGE row 124), so the match cut still works.

V3 does not use `window` at all; it cuts only `wide` and `dawn`.

Q3. Do Dawn and the two carriers keep the eye on her (`dawn`)?
Only partly. The graded frame has four nearly equal bright targets:
- her head: 89
- the kraft bag: 97 (the brightest thing near her, pulling the eye down and right off her head)
- the turquoise lightbox at upper left: 96
- its streak on the pavement: 93 (pulls the eye left onto empty pavement)

The white tissue in the left bag adds another hot spot. The worst problem is T1 (the 186 cm man in casualsuit05, the same actor who is the "companion" in `company`). He walks toward camera at about x 455, right in the gap between Dawn and the street. He becomes a second subject, and in a beat about trust a man coming up behind a woman at night reads as a threat. In `wide`, Dawn is about 85 px tall at a luma of 38, against 53-57 for the near signs. She is not the subject there, which is acceptable for "the city", not for "Dawn among the walkers".

Builder's measurements:
- Title area: confirmed on the graded JPEG (mean 12.83, p95 21.08, peak 36.8).
- But V3 (2:27) puts the held words "treated her well" low on the dark of the plate, not in the top area. The low centre (x 400-880, y 590-700) carries the rail and road reflections: mean 30, p95 74, peak 166. Settle the type position with the lead before calling the plate type-ready.
- Blank panels and marks: I saw nothing letter-like. The signs are plain fields, and the stripes on the right balcony band and the tower window grid do not read as glyphs.

What breaks once the camera and figures move:
1. `hang_bag()` sets `bag.matrix_world` once. The bags are not parented or constrained to the hands, so they stay in the air when the arms swing.
2. Every walker is one frozen `legs_walk` stride with a solved head. There is no cycle and no root motion. `stand_look` and `at_counter` are single held poses.
3. The `window` beat rotates `forearm_fk.R` by 24 degrees so the far carrier clears the skirt in projection from that one camera. Seen from any other angle the arm is wrong.
4. These per-camera states all pop on a move between views: `TRIMS`; the lights zeroed outside their view ("display shelf return", "left pavement return", the "display ... bounce" lights, "reflected cheek"); `visible_glossy` toggles on Dawn (her reflection is hidden only in `dawn` because it read as a second person); `sky_gain` 0.16 against 1.0; haze 0.0022 / 0.0025 / 0.0; `glass_refl` and `glass_grazing`; `hide_glossy`.
5. Subdivision level is switched by distance to the camera, so it will pop during a dolly.
6. Signs are tucked or lowered by `meets_wide_title()` / `separated_sign()` against the wide's projected rectangle. A tracking move reveals the carved hole in the sign rhythm.
7. Cable routing (`cable_views`) is tuned to three fixed views.
8. Exposure differs per camera (-1.9 / -1.5 / -1.65 / -1.15). That is fine across cuts but needs a ramp inside a move.

## fixes

- **priority:** 1
  
  **camera:** company
  
  #### problem
  
  SCRIPT_V3 rows 108 and 575 retire `company` because it invents two male organizers. It is still rendered and published, and the code still names a figure "Organiser".
  
  #### fix
  
  In hongkong_street.py, delete CAMERAS["company"], BLOCK["company"], the TRIMS["company"] entry, the "left pavement return" light and its view mapping, the `if beat == "company"` branches in act(), and the `hide_render = beat == "company"` bag line. Remove frames/graded/hongkong_street/company.jpg and frames/raw/hongkong_street/company.png from the published set and drop it from CABLE_VIEWS. In BLOCK["walk"], rename "Organiser" to a neutral walker (for example "M8") and give him a different suit and height from T1, so no figure in the code or the picture stands for the organizers. Before deleting, re-check Dawn's far-leg tights value (50 against 25) in a `dawn` test, since the body is shared.
- **priority:** 2
  
  **camera:** all
  
  #### problem
  
  The stage is four per-camera cheats that break under the planned animation. The bags are placed, not parented. The walkers are frozen strides. Lights, sky, haze, glass and reflection visibility are changed inside apply_camera().
  
  #### fix
  
  (a) In make_bags()/hang_bag(), parent each bag to the rig with a CHILD_OF constraint on `ORG-hand.R`/`ORG-hand.L` (or bone-parent to `hand_fk`), with the handle apex at the grip_point(). Add a DAMPED_TRACK pointing at -Z so the bag hangs plumb while the hand moves. (b) Replace the one-frame legs_walk() pose with a keyed walk cycle: four phases per stride (contact, down, pass, up), legs_walk(lead) mirrored, root moving about 1.25 m/s along the facing, arms counter-swinging about 14 degrees, cycled with an NLA strip and a Cycles modifier. (c) Move per-camera state into one scene state. Use a single sky gain: pick one value between 0.16 and 1.0 and make the wide's dark sky with geometry, not gain. Use one haze density (0.0024) and one glass_refl and glass_grazing. No zeroed lights: instead of "display shelf return" existing only for `dawn`, keep it on and limit it by light linking only. Leave Dawn's visible_glossy on, and fix the second-person read in `dawn` by moving the camera or glass angle. Use a fixed subdivision level of 1 for walkers more than 15 m away. (d) Replace the wide-projection tests meets_wide_title()/separated_sign() with a 3D keep-out volume above the road (for example x -3..3, z 9-25, y 20-70), so the sign rhythm holds when the camera tracks.
- **priority:** 3
  
  **camera:** dawn
  
  #### problem
  
  Four equal bright targets (head 89, kraft bag 97, turquoise sign 96, its pavement streak 93) split the eye. T1 walking toward camera behind her becomes a second subject that reads as a man approaching her, and he is the same actor as the retired companion.
  
  #### fix
  
  Remove T1 from BLOCK["window"], or move him across the road to about (-5.6, 31.0) walking away. Lower M["kraft"] base colour about 25% (or take the kraft bag out of the "display shelf return" receivers so the 28 W light models only the suit) so the bag sits near 70 against her head's 89. Swing the camera aim from (7.24, 23.29, 1.0) to about (7.55, 23.2, 1.05) so the turquoise lightbox leaves the frame's upper left and its streak shortens. Do not dim it per camera. Raise the display bags from 33 to about 55 luma by bringing bq_spot_tote and bq_spot_shoulder from 280 to about 450 W, and dim the shelf lip-light line so the bags, not the line, are the window's brightest read.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The signs are flat colour slabs with no physical construction (magenta face std 3.6, white 7.6). The near right building is one big lit grey balcony band (mean 64) with no AC units, cages, windows or laundry. These are the CG tells the koi-pond bar would never allow.
  
  #### fix
  
  In sign_box(), deepen the cabinet (t 0.15 to 0.28) and bevel the rims 8 mm. In the sign face material, multiply emission by a UV box gradient (centre 1.0, edges 0.78) and by a grime mask: a Noise texture at scale 6 stretched 1x8 vertically, ColorRamp 0.55-0.8, darkening the bottom 25% and under each bracket by 20-35%. Keep it isotropic, with no stroke-like shapes. Give the dead signs painted-metal roughness 0.7 with rust-tinted streaks. Put 60% of lit signs at strength 0.15-0.35 so only three or four burn. For the near right building in building()/floors_slab(), break the balcony band into bays with window() openings, cage() grilles, ac_window_mesh() units and two laundry() poles per floor, and drop the fascia albedo so it falls under 40 luma. Randomise the far tower's lit windows: 40% dark, a mix of 3200 K and 5000 K, varied curtain cover.
- **priority:** 5
  
  **camera:** wide
  
  #### problem
  
  The left-pavement figures stand in an even line along the shopfront, like a queue of statues. The road has no vehicle, so the 'busy Hong Kong street' reads as a stage set. Dawn (about 85 px, luma 38) is weaker than every near sign.
  
  #### fix
  
  Stagger BLOCK["walk"]: put ShopFar inside the shop doorway (x about -8.7). Put M3 and the renamed walker at the kerb (x about -4.9) facing each other in conversation. Pull T1 off the wall line to x about -5.0, mid-crossing toward the road. Add one parked tram body (a long box with a bevelled roof, dark-green paint, blank side panels, interior lit at 0.4, no numbers) at y 45-58 on the far track, and in the animated version one passing at 4 m/s. Lift Dawn with a warm practical (the "boutique pavement spill" already exists): point it so her coat and the kraft bag reach about 60 luma, then check that no near sign out-reads her within 200 px.
- **priority:** 6
  
  **camera:** window
  
  #### problem
  
  Dawn's reflection reads as a featureless ghost: a soft lobe at 28 luma on felt at 14, std 3.9, with no bun, no shoulder line and nothing that says 'her'. The flat grey left wall (x 0-200, mean 34) is as bright as the bags (36). The empty top shelf is cut by the right edge.
  
  #### fix
  
  In BLOCK["reflect"], turn Dawn's head 20-25 degrees toward the shelf so the bun reads in profile. Raise "reflected cheek" from 8 to about 18 W and narrow it to 0.25 x 0.18 m. Show the top of the kraft bag's handles in the reflection by keeping the bag visible to glossy rays, which ties the window to `dawn`. Darken the boutique's left side wall albedo about 40% so it falls under 20 luma. Either remove the upper floating shelf or move the camera aim 0.15 m left so it ends inside the frame.
- **priority:** 7
  
  **camera:** wide
  
  #### problem
  
  V3 at 2:27 holds 'treated her well' low on the dark of the plate. The low centre (x 400-880, y 590-700) is the brightest reflective band (mean 30, p95 74, peak 166), while the clean area the builder measured is at the top.
  
  #### fix
  
  Confirm the type position with the lead. If it stays low, lower the near-road wet reflectance for the first 10 m in front of the camera (street_ground roughness 0.18 rising to 0.35 for y < 10) and the rail specular there, so that band sits under p95 40 without darkening the far streaks that lead to the vanishing point.
