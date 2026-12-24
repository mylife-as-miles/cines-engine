# critique:map

*Helper report, 2026-12-20 19:06 UTC*

**score:** 6.4

**pass:** False

## rule_breaches

- map (gfx/map.html, shots 02-18 arc_in, 02-19 arc_end, 02-32 arc_out, 08-04 arc_redraw; stills map_arc_in_1.2/2.9, map_arc_end_1.3, map_arc_out_1.4/2.7, map_arc_redraw_0.5/2.0): this is a route drawn as fact. The arc's Utah end defaults to Perry (PE() returns K('perry') unless PLAN.arc_end is 'home_town'), the complaint's reported pickup place. That point is 47 miles from the [home town] pin the narration names. A glowing head travels along the arc between Perry and Huntington. Together they draw the accused's alleged drive, ending at the precise alleged pickup site, as a plain fact on the map. The shot plan forbids this ('No route and no pickup town', row 02-18), the module's own header says 'no route... no pickup town', and it settles open question 7, which is the author's to answer.

## verdict

Fail on one breach. Outside the arc, the group is disciplined. Ground, lines and pins are cold. Amber appears only where the plan puts it: the live Oregon point, the 06.05 outline and rising line, the ruler from 08.06, and the 11.05 path; a pixel scan found no other warm pixels. The bottom-right corner is kept empty. The type is Archivo light in tracked capitals at a cap height of 33 px or more, which a phone can read. There are no labels, brands or credits. It is not yet at the fern/LEMMiNO bar. The labels sit in a dark halo, a sticker look the house type does not use, and they collide with the lines under them: the Snake River runs through the U of HUNTINGTON at 08-14, and the Wyoming line runs into [home town] at 01-11. The ruler's 50 even ticks read as a measuring scale. The close shots are a dot in an empty void with angular 10 m border vertices showing. The 07-16 zone is a dotted UI ring that already holds the named point and the ruler's end. On the continent, the 04-04 fan of leads becomes a tangle, and the 11-14 amber path runs from northern Mexico through real Texas, Tennessee and Pennsylvania towns out to the Atlantic, which reads as a physical journey and not a network. The search-board pins are glossy 3D clip-art spheres with hard shadows, and the plate composites look like a flat grey projection with threads floating across the frame bezel. Fix the Perry arc first, then the labels and the ruler, and the map group should clear 7.5. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/map/critique.json, with enlarged crops in /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/map/crit/.

## fixes

- **priority:** 1
  
  **page:** map (gfx/map.html: PE, arc(); shots 02-18, 02-19, 02-32, 08-04)
  
  #### problem
  
  The arc's unnamed Utah end sits on Perry, the complaint's alleged pickup site, and a bright head travels along it. This draws the alleged drive and pickup as fact (hard-rule breach), against shot plan row 02-18 and open question 7.
  
  #### fix
  
  Flip the default to the home pin: const PE = () => K(P().arc_end === 'perry' ? 'perry' : 'home_town'), and leave Perry for the author to opt into. In arc() remove the travelling head glow and point bloom: draw the arc as a plain 1.25 px cold line growing by f, with no head sprite and no glow wider than 4 px. Re-render map_arc_in/arc_end/arc_out/arc_redraw and check that 02-19's close lands on the [home town] pin, not on a point east of the Great Salt Lake.
- **priority:** 2
  
  **page:** map (gfx/map.html: label(); 01-11 utah, 02-14 huntington, 08-14 verify, 12-02 dates)
  
  #### problem
  
  Labels carry a dark blurred halo (sticker look, not the house type) and still collide with map lines. The Wyoming/Utah line runs into the G of [home town] (map_utah_2.4 at x~1325). The Snake River crosses the U of HUNTINGTON, OREGON (map_verify_3.8). The 6 of NOVEMBER 1, 2026 sits about 20 px from the Snake line and the pin (map_dates_3.6).
  
  #### fix
  
  Remove the shadowBlur/halo stroke. Instead, before drawing text, erase the lines under each label: fill the text's bounding box plus 14 px with the ground colour at 0.9 alpha and a 10 px feathered edge (or clip the line layers). Re-place the labels: HUNTINGTON, OREGON in 08-14 to offset [+34, -18] so it sits right of the point over Idaho, clear of the river; [home town] in 01-11 to dy -26 (above the border); NOVEMBER 1, 2026 shifted 40 px left and 20 px down so its right edge clears the river by at least 50 px.
- **priority:** 3
  
  **page:** map (gfx/map.html: ruler(); 03-14, 04-14, 05-10, 06-12, 07-16, 08-14, 09-05, 09-11, 12-02)
  
  #### problem
  
  The ruler carries about 50 evenly spaced graduations. They read as a measured scale that invites mileage, and at the Oregon end they tangle with the Snake River line (map_verify_3.8 crop). The ruler also starts about 20 px off each point, so its end caps float.
  
  #### fix
  
  Remove the graduations (or keep at most 5 at 0.2 alpha, 4 px long). Keep only the two square end caps, 10 px long. Start and end the line at the pin ring's edge (gap 9-10 px, not 20). Keep the amber state as one clean 1.5 px line with a 6 px glow at 0.25.
- **priority:** 4
  
  **page:** map (gfx/map.html: ground(), baseMap(), corner(); 01-28 oregon_close, 02-15 huntington_close, 01-29 slide)
  
  #### problem
  
  The close shots are a dot and one line in an empty void, and they look unfinished next to fern's material maps. At zoom 5-6 the 10 m border shows straight segments with hard corners (map_oregon_close_1.5, map_huntington_close_1.4). The timestamp-corner darkening reads as a visible dark blot in the lower right of these closes.
  
  #### fix
  
  Multiply a very faint desaturated shaded relief (Natural Earth SR 1:10m, cropped to the region, 3-5 % luminance swing, cold tint) into the ground so terrain is felt but not seen. Smooth border, river and coast polylines with two Chaikin passes when zoom > 3. Widen and soften corner(): radius 470 -> 720, peak alpha 0.92 -> 0.6, with an eased falloff.
- **priority:** 5
  
  **page:** map (gfx/map.html: zone(); 07-16 zone, 08-14 verify)
  
  #### problem
  
  The 'possible location' zone is a grey disc with a dotted circumference (a UI placeholder look). It sits 45 px off Huntington, so it visibly holds the already-named point and the ruler's end, which kills the 'nobody knew where' read (map_zone_3.3, map_verify_0.8).
  
  #### fix
  
  Remove the dotted ring. Make the zone a soft radial gradient about 1.6x larger at 0.10-0.14 peak alpha, centred about 110 px west-south-west of Huntington over eastern Oregon. Hide the ruler's last 35 % (fadeR at least the zone radius, eased) so no line points into it. In 08-14 keep the tighten-to-point, with the ruler re-growing into the point only after the zone has closed.
- **priority:** 6
  
  **page:** map_continent (gfx/map_continent.html: route(); 11-14; stills cont_route_2.2, cont_route_4.3)
  
  #### problem
  
  The amber path enters from northern Mexico, crosses real Texas, Arkansas, Tennessee, Kentucky and Pennsylvania towns, passes near the NYC/Philadelphia cluster (node at about 1448,383) and runs off over the Atlantic. That reads as a physical journey across real places (even a border corridor), not 'a way through a network'. It also invites a viewer to place the other family somewhere east.
  
  #### fix
  
  Before the path lights, fade the coast, borders and graticule to at most 15 % of their 11-13 level so the frame reads as a network of points, not a map of cities. Keep the path inside the frame, between x 700-1250 and y 380-720: 5-6 hops, with both ends fading out within one hop and no run off the coasts or across the Mexican border. Snap nodes only to places with population under 50k, at least 120 km from any metro above 1M.
- **priority:** 7
  
  **page:** map_continent (gfx/map_continent.html: leads(); 04-04; stills cont_leads_1.6, cont_leads_3.95)
  
  #### problem
  
  At 3.95 s, 46 lines converge into a white bloom on [home town]: a dense airline-route tangle, not a quiet accumulation. At 1.6 s each arriving lead carries a grey smudge head about 30 px wide that looks like a smear.
  
  #### fix
  
  Cap LEADS at 20 and keep the 230 km spacing (raise it to 320 km). Lines arrive at 0.35 alpha and settle to 0.12. Drop the bloom at the pin (keep the dot and ring only). Replace the smudge head with a 2 px cold head with no blur, or no head at all. Keep the 3-4 lines that come in from beyond the frame for 'other countries'.
- **priority:** 8
  
  **page:** search_pins (gfx/search_pins.html; stills pins_*_0, pins_arrive_*, pins_arrive_2.9_plate, pins_months_0_plate)
  
  #### problem
  
  The pins are glossy specular spheres with hard drop shadows, a clip-art look against the matte noir. In the plate composites the board reads as a flat, washed grey projection. Threads and off-board pins float across the black bezel with no shadow: one pin sits on the frame at about 1600,405, and one thread ends exactly in the frame corner at about 1635,170.
  
  #### fix
  
  Draw matte pins: a flat 9-10 px cold-white disc with a 1 px darker rim, no specular, a soft 3-4 px contact shadow at 0.25, offset toward the plate's key light. Threads 1 px at 0.55. In the plate composite, multiply the board texture by the plate's own luminance and vignette, lower paper white to about 80 %, and add 15 % of the plate's grade. Route threads that leave the board onto the wall with a 1 px shadow, and never end one on the bezel or a frame corner.
