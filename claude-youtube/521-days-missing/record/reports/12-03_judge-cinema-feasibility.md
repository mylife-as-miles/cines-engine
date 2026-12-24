# judge:cinema_feasibility

*Helper report, 2026-12-03 23:38 UTC*

## lens

Director of photography and CG supervisor: still Blender frames rendered on 4 shared CPU cores, graphics in code, one editor. I judged how beautiful and varied the frames are, the motif system, whether amber is used with discipline and builds to something, how often shots repeat, how many distinct 3D frames and graphics each plan needs, whether any shot asks for something the kit cannot do, and which plan gets the most picture for the least render time.

Counts are distinct stage.camera+dial renders, counted from each plan's shot tables.

- T1: about 82 distinct 3D frames, plus a 48-frame water render. Two new stages (river_bed underwater, relay_void). 15 graphic systems. It reuses the evidence table for its doc shots without listing it as a cost, and needs one photo.
- T2: about 74 distinct 3D frames, plus a 24-frame water render and a 48-frame move along the string. One new stage, map_table, which is small and cheap, with boise_court only as a fallback. 18 graphic systems. Three photos. The evidence table is reused but not listed.
- T3: about 90 distinct 3D frames, including 13 extra cameras, relay_void (8 frames) and the evidence table (5 frames, needing a lamp re-grade). 20 graphic systems. Two photos. A 4 s dolly, and it asks for true refraction on the water.

No plan needs a person to move. Every light change is two plates, which the kit can do. The risky renders are:
- T1's underwater river_bed (caustics and floating specks).
- T1's daylight down the stairs with dust in the beam (S135, volumetric).
- T3's request for real refraction on the river.

Most picture per render-hour: T2, because it has the fewest new 3D frames and only one small new stage. But it gets there by covering about 40% of the film in flat graphics: the map 29 times, the timeline, the counter, the split frame. Its 3D variety is the lowest.

T1 has the best motif-and-light design and uses almost every camera in stages.json. Its cost is two new stages and some returns that are too frequent.

T3 renders the most and leans on about 20 evidence-table shots, several of them soft-focus filler pages. Its amber never goes away in Oregon, so the Wi-Fi return has nothing to pay off.

One check against the existing renders: in out/stages/canyon_river/p2_water.png the sinking glow reads almost white after the grade. Whichever plan wins, amber needs T1's mask-after-grade (risk table), or it will not read as one colour.

## scores

- **k:** T1
  
  **score:** 7
  
  #### why
  
  The strongest picture design. Amber grows by area: a point (S007), a screen (S071), a line (S084, S127), a chain (S104-S107), a network (S170), a sky (S182). There is a real 2:45 with no amber (S035 to S071). The same high shot of the house carries three states (S007, S063, S074). The basement door closed (S043) pays off open with daylight down the stairs (S135). The ending turns the porch light off (S184). It uses nearly every camera in stages.json and adds useful new ones (house_exterior.sky, approach_day). It loses points for: house_exterior about 17 times, game_table.ring 5, search_desk.map 5, stairs_door 5, call_room listen/over 3 each. Two new stages: one is an underwater set that is risky on CPU; the other, relay_void, duplicates the game-table chain in the same chapter (07). The desk phone at the sheriff's office lights amber (S112), which points at the wrong recipient of the tip. Day counting is off by one: DAY 1 at S034 and 521 rolling to 1 at S017.
- **k:** T2
  
  **score:** 6.5
  
  #### why
  
  The most efficient plan, and the most honest about stills: it is the only one that flags the author's earlier rejection of flat pushes and asks for depth-pass parallax. Good ideas: (1) frame point P registers the river glow, the empty place on her desk and the blanket phone on one pixel, so the death and rebirth match with no new stage; (2) map_table.string_low, a cold thread that turns amber end to end (08.06), makes the climax a physical 3D object; (3) the door (night) and door_day match is registered. The amber discipline is clean and ends calmly: none in chapter 12. The weaknesses are under my lens. The picture leans on flat graphics: map 29 times, game table about 28, the timeline in 5 chapters, the split frame 4 times, counters throughout. It has the fewest distinct 3D frames, so the film looks more like an explainer than fern or LEMMiNO. The chain lights forward twice in chapter 07 (07.01-07.03, then 07.04 again). It invents precise day numbers (490, 504) for dates nobody has verified.
- **k:** T3
  
  **score:** 5.5
  
  #### why
  
  It has the best single rule for 3D (one amber holder per frame) and a clever cold open that walks backward one link per cut. Useful new dials: the CHAIR desk/door turn and the speakerphone cold-to-amber light. But the amber never builds. The basement window glows amber in 01, 03 and 04 (03c, 03f, 03g, 04o), before the phone existed, so the 05.03 Wi-Fi beat is not a return and the 2025 window glow is factually wrong. It has the heaviest render list: about 90 frames, 13 extra cameras, relay_void with a free-standing door frame that risks looking like a toy or an advert, and the evidence table re-graded. About 20 doc shots, several of them filler with the page in soft focus and nothing marked (02m, 04k, 05j, 10d, 10m, 10o). The game table appears about 27 times. On the knife line it adds staging that breaches the hard-line restraint (01k, 08h).

**winner:** T1

## graft

- **from:** T2
  
  **where:** T1 ch02 S034-S035 and ch05 S068-S071 (replacing river_bed S035b/S070)
  
  #### idea
  
  Frame point P registration (T2 02.06, 02.07, 05.01, 05.03): put canyon_river.water/water_gone, a new girl_room.desk_match (the empty place at the end of the charging cable) and basement_room.phone_dark/phone on the same pixel. The two-phones hinge then works with existing stages, and T1's underwater river_bed stage can be cut.
- **from:** T2
  
  **where:** T1 ch08 08.06 (S127) and 09.07 (S143)
  
  #### idea
  
  The physical climax: T2's map_table.string_low (03.05 cold, 08.06 amber end to end, 85 mm, f/2, 3 cm above the paper). To avoid a new stage, build it as a THREAD=cold|amber dial plus a raking camera along the thread on search_desk's map board (a new search_desk.thread_low). Use it at 03.05 (cold) and 08.06 (amber) in place of a flat G07 map shot.
- **from:** T2
  
  **where:** T1 ch09 S134 and ch01 S013
  
  #### idea
  
  house_exterior.door_day, the door camera at TIME=afternoon with the door open, registered to the pixel with S013's closed night door (T2 09.01 shot 2; T3 09j). It pays off the cold open's closed door with a straight match. T1 currently shows the open door only from the street and approach_day.
- **from:** T2
  
  **where:** T1 ch03 03.05 (S048) or 04.06 (S064)
  
  #### idea
  
  house_exterior.road_far (T2 03.05): 135 mm from far down the valley, fence posts and dry grass in front, three hazed layers of hills, the house a speck. It gives 'a place nobody could locate' a real wide instead of a third return of the high shot, and lowers the count of house_exterior.high.
- **from:** T2
  
  **where:** T1 production notes, section 7
  
  #### idea
  
  T2's risk: the author rejected flat 2D pushes on stills on the last film. Render a depth pass with every 3D plate so the edit can move it as parallax layers, and spend the real-move budget on the hero shots.
- **from:** T3
  
  **where:** T1 ch07 07.07 (S112)
  
  #### idea
  
  Replace the sheriff's desk phone line lamp with T3's call_room.speaker dial SIGNAL=0|1 (07d): the speakerphone's light turns from cold to amber as the tip lands. That puts amber with the recipient the script names (the FBI), not the county office.
- **from:** T3
  
  **where:** T1 ch06 06.01-06.09 (S094, S097) and 07.05 (S110)
  
  #### idea
  
  Dial gamer_room CHAIR=desk|door (T3 06a, 06o, 06q): the empty chair pulled in at the desk while the conversation runs, then turned to the door at 06.09. The hand-off becomes one still-frame story beat without showing the child.
- **from:** T3
  
  **where:** T1 all 3D frames from 05.03 onward
  
  #### idea
  
  T3's one-holder-per-frame rule: in any 3D frame, amber sits on the current holder only. Only the chain and timeline graphics show the trail. This tightens T1's 06.05 run (S089 amber edge, then S092 window) and the relay shots.
- **from:** T3
  
  **where:** T1 ch04 04.02 (S059) or 04.05
  
  #### idea
  
  game_table.ring_out (T3 04e): one pawn alone at the edge of the dark, the ring soft in the lamp behind. It is a cheap, readable picture for 'she believed the police were no longer looking', and it replaces a fourth return of basement_room.room.

## cut

- **from:** T1
  
  **where:** New stage river_bed (S035b, S070)
  
  #### problem
  
  Underwater caustics, floating specks and a textured moving water sheet are a CPU risk for 4.6 s of film. T2's frame-point registration gets the same hinge from existing stages.
- **from:** T1
  
  **where:** New stage relay_void (S098, S100-S102, S111, S172)
  
  #### problem
  
  In chapter 07 it is a second chain metaphor sitting next to game_table.chain (S103-S107) and G08b. Three abstractions in two chapters. Cut it, or keep it only for chapter 11 and use game_table.chain in 07.
- **from:** T1
  
  **where:** 02.04 S029 lake_town.street_lights
  
  #### problem
  
  Headlights coming into [home town]'s main street stage the accused's vehicle arriving in her town. The reported pickup point differs (FACTCHECK puts it at Perry). The shot also costs a new camera.
- **from:** T1
  
  **where:** 02.08 S037 and 08.02 S119
  
  **problem:** It draws a route through Logan Canyon and on into Idaho as if established. Use T2's plain arc between points.
- **from:** T1
  
  **where:** 07.07 S112 search_desk.phone LINE=on
  
  **problem:** Amber on the county sheriff's desk phone implies the tip went there. It also puts the signal colour in a cold location.
- **from:** T1
  
  **where:** S017 (521 rolling to 1) and S034 (DAY 1)
  
  #### problem
  
  Counting off by one. 1 November 2026 is day 521 only if 29 May 2025 is day 0. Never show DAY 1 or DAY 0 (T3's convention).
- **from:** T1
  
  **where:** house_exterior returns: S046, S108 (07.05 door far), S066
  
  #### problem
  
  About 17 uses of one stage. These three add nothing new (same door, same dark window). Give the slots to road_far or door_day.
- **from:** T1
  
  **where:** search_desk.map x5 (S048, S057, S090, S125, S143) and game_table.ring x5 (S004, S081, S151, S171, S181)
  
  **problem:** Too much repetition. Drop S090 and S171, and pull S151 down to game_table.two only.
- **from:** T1
  
  **where:** 10.04 S154 courtroom.window (new camera)
  
  **problem:** A new camera for 5.5 s, followed by two more courtroom returns (S155, S156). Use one existing courtroom framing.
- **from:** T2
  
  **where:** Map G1 at 03.04 shot 2, 06.05 shots 3-4, 07.05 shot 1, 10.03 shot 3 (Boise point)
  
  **problem:** The map appears 29 times and turns into wallpaper. These returns add no new state. Give them 3D plates instead.
- **from:** T2
  
  **where:** 07.01-07.03 then 07.04
  
  #### problem
  
  The chain lights 2, 3, 4 and then starts again at 1, 2, 3, 4 in the same chapter. It repeats itself and blunts the hand-off.
- **from:** T2
  
  **where:** 06.02 '504', 04.07 and 05.07 '490'
  
  #### problem
  
  Precise day numbers for dates nobody has verified (mid-October, 1 October). A new fact on screen that the narration does not state.
- **from:** T2
  
  **where:** 08.03 HARD shot 2 (timeline node VIDEO CALL lights on the knife line)
  
  **problem:** A type event animates on the most sensitive line. Hold the call window alone.
- **from:** T2
  
  **where:** 08.05 search_desk.map + G4 riffle
  
  **problem:** Calendar pages riffling across a map board are two graphics fighting on one plate, and the frame is unreadable.
- **from:** T2
  
  **where:** 02.05 lake_town.road_out
  
  #### problem
  
  'Leading out toward the canyon' implies a route from [home town] to Logan Canyon, which T2's own risk section says is not established.
- **from:** T3
  
  **where:** Amber in the basement window in 2025: 03c, 03f, 03g, 04o (and the missing AMBER=0 dial)
  
  #### problem
  
  It shows a phone glow before the phone existed, and it removes the absence that makes the 05.03 return matter. Add AMBER=0 for chapters 03-04.
- **from:** T3
  
  **where:** Doc filler with the page in soft focus and nothing marked: 02m, 04k, 05j, 10d, 10m, 10o
  
  **problem:** Six frames of blurred paper on lines that need picture. Weak frames and an extra evidence-table render cost.
- **from:** T3
  
  **where:** relay_void.door (11h), a free-standing door frame in the void
  
  **problem:** It reads as a toy or an advert (the author's 'toy' note). The real door_day frame already carries RESCUE.
- **from:** T3
  
  **where:** 02j and 08d, the route along I-84 stopping at PERRY
  
  #### problem
  
  It asserts a route that has not been established and names a place the narration does not, which contradicts '[home town]'.
- **from:** T3
  
  **where:** 12d (521 on call_room.screen) and 12h (game_table.handoff)
  
  **problem:** Late returns of the call room and the game table in the ending dilute the dawn sequence.

## rule_breaches

- T3 08.03 (hard line), shot 08h: 'at "showed them" the small tile's blur brightens and shifts'. This stages the knife being shown in the private video call, on the line the plan itself marks HARD. Breaks the brief's no-staging and no-fear-for-effect rule and DECISIONS' 'no actual private video'.
- T3 08.01, shot 08b: the call window includes 'a small soft hooded blur' that stands for the girl inside the real private video call. It depicts the survivor in the private call; the brief allows her only as a small statue from behind in 3D.
- T3 01.04, shot 01k: the light on the agent's face 'shifts once on "a knife"'. A visual accent on an allegation of harm (fear played for effect).
- T3 01.04, shot 01h, gamer_room.parent_call: the parent holding up a phone that glows amber during 'Another child's parent is on the call'. It stages the real 1 November video call between the parent and the girl, which is close to a reenactment of a private moment. The brief allows the parent only from behind with a phone at the ear.
- T3 03.02-04.07 (03c, 03f, 03g, 04o), and the cold open's house shots: amber glows in the basement window during 2025, before the phone was given. This breaks the stage brief's amber rule ('only on the signal: the phone's screen glow') and shows something the record does not support.
- T3 02.04 (02j) and 08.02 (08d): the map draws the accused's line along I-84 to PERRY as fact. A route and pickup point that are not established put on screen as fact; it touches the no-invented-evidence rule.
- T1 02.04, S029: headlights arriving in [home town]'s main street stand for the accused coming to her town, a pickup location that is not established. Close to the 'nothing in a frame implies guilt or invents evidence' rule.
- T1 02.08 S037 and 08.02 S119: a route drawn through Logan Canyon into Idaho as if established (the same not-established-fact problem).
- T2 02.06/04.07/05.07: counter values 504 and 490 put unverified day-precise dates on screen. A new fact that is neither in the narration nor verified.
- T2 06.03 (type 'SHE ASKED FOR HELP IN AMONG US') and T3 06.03, shot 06g: the real game's name set as on-screen typography. Not a logo, but outside DECISIONS' list of allowed story typography. It needs the lead's ruling; both plans name a fallback of ASKED FOR HELP alone.
- T2 03.05/04.07/08.06: '339 MILES' written along the ruler is a figure the narration never states. It sits close to an on-screen annotation; it is acceptable only once verified, as T2 itself says.
