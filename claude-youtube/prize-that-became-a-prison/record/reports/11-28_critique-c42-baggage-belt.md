# critique:C42:baggage_belt

*Helper report, 2026-11-28 02:53 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5.5

**set_dressing:** 6.5

**grounding_scale:** 6.5

**cast:** 6.5

**story_read:** 5.5

**technical:** 5.5

**pro_level:** False

## verdict

Not at fern level yet (mean about 5.9). The belt shot is still the strongest of the three and would hold for about two seconds: a one-point tunnel, battens dying into haze, the pair nearest the lens. The curtain shot has risen to almost the same level: a good backlit portal, but it has geometry artefacts in the strips. The overhead breaks the stage. It lights only Dawn's two bags with a light-linked key, so her near-black pair turns light grey (graded median: case 0.338 against 0.066 and 0.119 in the other shots; duffel 0.230 against 0.036 and 0.058). It sits them in a spotlight pool on a belt that reads as grey concrete (0.41 against 0.12 to 0.19 elsewhere) and crushes 23% of the frame below 8/255. Galvanised and brushed metal do not read as metal anywhere. I checked all three graded JPEGs and raw PNGs with 2-5x crops and luminance statistics in regions. There is no clipping (0% above 250), and nothing is letter-like apart from two tiny zip-pull dots.

## answers

1) Do the case and duffel read as the same pair? Across curtain and belt, yes. They have the same silhouettes, the same blank tags and the same spacing (duffel ahead, on the walkway side), and their values hold: graded medians are 0.066 then 0.119 for the case, and 0.036 then 0.058 for the duffel. At the sorter, no. The light "sorter key" (power 136, light-linked only to dawn_case and dawn_duffel) lifts the case to 0.338 and the duffel to 0.230. The black duffel reads as grey nylon, and the charcoal case reads as a light grey soft case. Meanwhile navy_case (the same model, 0.082) now looks more like her case from the belt shot than her own case does. Inside the overhead the pair holds together only by sharing a pool. Across the cut, the identity breaks. A spotlight that falls only on the heroine's bags is also a visible cheat: nothing in the set casts it.

2) Tag and keeper. The case tag stays blank paper and is the clearest cue for her bag in curtain and belt. In belt, though, it is a rigid flat ribbon running straight off the handle onto the belt, like a till receipt: no loop around the handle, no overlap where the ends join, no slack. In the overhead it shrinks to a 1 cm stub. The duffel tag is wrong in two different ways. In curtain it renders as a solid grey cylinder (the rolled loop), which reads as a tube or cartridge, not paper. In overhead it is the brightest object in the frame, a white bar across the handles like a velcro strap. The keeper reads as a small matte black tab: harmless and not letter-like, but featureless, a blank patch. The two pale zip pulls just above it read as a colon or a pair of eyes at full frame. This is minor.

3) Two distinct surrounding cases in the overhead. shell_case is distinct: a hard ribbed shell with a different silhouette. But it sits at the dark edge of the pool (median 0.086, and the belt under its left end is 0.014), so its ribs barely read and its left half sinks into black. navy_case differs from the shell. It does not differ enough from Dawn's case: same pocket outline, same spinner wheels, scale 1.18. Only the olive band separates them, and its dark value matches how her case looks in the other two shots, so it competes with her case instead of contrasting with it.

4) Left service area (belt). It is more readable than in round 1: bollards, hazard pillars and a low landing table show. But the left third is still the murkiest (mean 0.085 against 0.116 on the right). The service zone has 14% of pixels below 8/255, and the wall above it (x 0-400, y 0-330) has 39%. The landing table reads as an ambiguous low grey slab. In curtain, the control cabinet on the left reads cleanly, though its blank screen looks like a flat grey card: it has no glow and no spill.

5) Brushed steel. It does not read. The guards ("guard galvanised") show as flat matte dark-grey paint: no spangle, no streak along the run, just one soft highlight on each rolled top. The "brushed steel" material appears only on bolts and handles. The chute stainless in the overhead is a near-black flat slab (median 0.103, std 0.034) with no brushing direction. Only the transfer rollers in curtain read as metal.

## fixes

- **priority:** 1
  
  **camera:** overhead
  
  #### problem
  
  The light-linked 'sorter key' (power 136) lights only Dawn's pair. Her black duffel and charcoal case turn mid and light grey (3-6x their values in the other shots), the belt pool reads as grey concrete at 0.41, and the navy and shell cases sink.
  
  #### fix
  
  In sorter_returns(), drop 'sorter key' to about 25-35 and remove its receiver list, or add navy_case and shell_case to it, so it lights every bag equally. Make the pool physical: in set_layout(), raise batten2_light's overhead scale from 0.045 to about 0.3 and the general 0.085 to about 0.15. Targets on the graded frame: dawn_case median 0.12-0.15, dawn_duffel 0.06-0.08 (matching belt), belt rubber 0.18-0.24, shell and navy 0.08-0.12. Raise 'ribbed case return' from 4 to about 20 so shell_case reads its ribs.
- **priority:** 2
  
  **camera:** overhead
  
  #### problem
  
  About 40% of the frame is near-black walkway and an empty sorter. 23% of pixels sit below 8/255, the top band 49%. The belt's left end under shell_case is 0.014.
  
  #### fix
  
  Reframe so the belt and chute fill the frame. Move the camera about 0.3 m toward +Y (loc y -0.19 to about +0.12, aim to match) or use lens 24. Alternatively, roll the camera about 20 degrees so the belt runs diagonally. Move shell_case in LAYOUT from x 8.55 to about 8.9 so it sits fully in the pool. Raise 'walkway falloff' from 13 to about 30 so the walkway carries the yellow line and the cable box instead of black.
- **priority:** 3
  
  **camera:** curtain
  
  #### problem
  
  The draped PVC strips show hard, stepped rectangular notches where they meet the case: an L-shaped step at about x 795-830, y 340-470 and a rectangular cut-in at about x 1000-1050, y 330-380. These are geometry artefacts on the brightest part of the frame.
  
  #### fix
  
  In baggage_belt_set.hang()/drape_strips(), subdivide each strip to at least 40 rows along Z and 6 columns. After the BVH push-out, smooth the per-vertex offset along Z (3-5 passes of neighbour averaging, or a Smooth Corrective modifier), so displacement eases in over 15-20 cm instead of stepping. Clamp the strip's lower edge to follow the case top with a 1-2 cm gap.
- **priority:** 4
  
  **camera:** overhead
  
  #### problem
  
  navy_case is the same model as Dawn's case and differs only by its band, so the 'two distinct cases' are not distinct from her.
  
  #### fix
  
  Make the surrounding bags differ in silhouette, not only tint. Stand navy_case upright on its wheels, or lie it on its side rotated 76 to 100 degrees with the pocket face down, or replace it in the overhead with a second shell_case variant (different rib count, warm-grey tint 0.10). Keep its olive band.
- **priority:** 5
  
  **camera:** belt
  
  #### problem
  
  The tags read as flat ribbons, not airline tags. The case tag runs rigidly off the handle onto the belt like a receipt. The duffel tag is a grey cylinder in curtain and the brightest white bar in overhead.
  
  #### fix
  
  Rebuild tag() as a loop: wrap the strip round the carry grip (radius about 1.5 cm, the ends overlapping 3 cm as the adhesive join), then let a 10-14 cm tail fall under gravity with a slight curl and touch the bag surface, never the belt. Flatten the duffel loop to an ellipse (3:1) so it cannot read as a tube. Lower the paper albedo to about 0.55 so the tag in the overhead is not the brightest thing in frame.
- **priority:** 6
  
  **camera:** curtain
  
  **problem:** Dawn's duffel is almost a silhouette (median 0.036, near half below 8/255) and is cut by the bottom frame edge.
  
  #### fix
  
  In set_layout(), set bag_edge for curtain to about 0.3 (it is 0.0 now), so the straps and the near face read at about 0.06. Move dawn_duffel in LAYOUT['curtain'] from x 1.35 to about 1.55, or tilt the aim down 4 cm, so its base sits inside the frame with a contact shadow.
- **priority:** 7
  
  **camera:** belt
  
  #### problem
  
  The left third is still murky (mean 0.085, wall above the service area 39% crushed), and the landing table reads as an ambiguous slab.
  
  #### fix
  
  Add a caged bulkhead practical over the service landing (an area light of about 8-12 W at about (6.0, -1.7, 2.2), aimed at the landing table and bollards, with a visible lens using bulk_lens). Raise sbatten0 and the left grazing light so the wall's mortar lines read. Targets: left third mean of 0.10 or more, under 10% below 8/255.
- **priority:** 8
  
  **camera:** belt
  
  **problem:** The galvanised guards and the chute stainless read as flat paint; no brushed or spangled metal is visible.
  
  #### fix
  
  In galvanised(), lower inner-face roughness to about 0.28, add anisotropy 0.5 along X (stretch (30, 1, 1)) and raise spangle contrast, so the battens streak along both guards in belt and curtain. For 'chute stainless', set roughness to (0.28, 0.4) and anisotropy to 0.5 along its slope, and give it a visible batten reflection in the overhead.
- **priority:** 9
  
  **camera:** curtain
  
  **problem:** The strips read as frosted fabric, not PVC, and the cabinet screen is a dead grey card.
  
  #### fix
  
  In strip_mat(), set Transmission Weight to 0.85 and base roughness to 0.12-0.18, and add fine vertical rib bump (scale about 400 across X), so the back room refracts through. Give the cabinet screen an emission of about 1.5 and a 2-3 W area light 10 cm in front of it, so it spills onto the door and its bezel stays darker than its face.
- **priority:** 10
  
  **camera:** overhead
  
  #### problem
  
  The lacing seam is a row of black squares that reads as a dashed graphic line, and the belt shows smeary haze or denoise mottling in the pool.
  
  #### fix
  
  Replace LACING_OBS with a thin steel clipper line (value about 0.3 steel, 4 mm wide, small staple repeats). In the overhead, reduce haze density or confine it to the far run, and give the belt rubber a fine bump (strength 0.1, scale about 300) so it reads as rubber, not smudge.
