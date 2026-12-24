# fix:checkin_hall#1

*Helper report, 2026-11-26 15:17 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 04 'the gift inside the gift', establishing: the dark night check-in hall with one open position as a lit island. Dawn at the counter, the agent behind it, her bags on the scale, queue lanes, the Python trolley, closed positions falling off into the dark, the glazed end wall onto the night apron.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_wide.png
- **name:** scale
  
  #### beat
  
  Ch 04, the excess-baggage moment: the black extra duffel and the charcoal suitcase on the steel weigh plate, the blank glowing weight display as the brightest thing on the right (exposed for the display at -2.0).
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_scale_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_scale.png
- **name:** profile
  
  #### beat
  
  Ch 04: Dawn side-on at the counter, left hand flat on the ledge and eyes on the agent. The agent, lit blue by his monitor, reads the scale display. Bags on the scale in the foreground, the night glazing and trolley behind.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_profile_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_profile.png
- **name:** shoulder
  
  #### beat
  
  Ch 04, the extra reverse: over the agent's shoulder (a dark soft mass, bottom right) to Dawn looking at him, eyes on the upper third, hand on the ledge. Behind her: chrome stanchions, a column, polished-floor reflections and varied forecourt bokeh.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_shoulder_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_shoulder.png

## changes

I changed scenes/stages/checkin_hall.py and added a new helper, scenes/stages/checkin_hall_trolley.py. Renders used: 12 of 12 (two preview rounds of all four cameras at 960x540, spp 24, then the finals at 1280x720, spp 64).

P1 lighting:
- Deleted the hall_bounce light.
- Added a cool moonlight outside the glazed end wall (3x6 m, colour 0.5/0.62/0.85). I used 260 W, not 15 W, because 15 W at 20 m or more does nothing. It is hidden from camera and transmission rays, and the end glass no longer blocks shadow rays, so the light gets in without caustic noise.
- Darkened the walls (wall 0.035, upper wall 0.03) and the bulkhead (0.05).
- Downlight spread is now 60 degrees. The front run is split: 505 W over the passenger, ending at x0+0.75, and a 30 W dim pool over the scale. The visible diffuser strips match the split. down_agent is now 70 W.
- Added two shadow-only objects you can't see in any shot: a flag over the agent, so he is lit by his monitor, and a barn-door cutter at the end of the desk, so the downlight doesn't spill onto the bags.
- Hall fittings now throw smaller pools (55 W, spread 85). The strong fitting is 450 W. Each lit fitting has an uplight for the ceiling.
- Wide results: closed counters p50 30 (target under 40), back wall behind Dawn p99 44 (target under 60).

P1 scale display:
- Bezel is now near-black (0.03). Added a 1.5 mm emissive bleed edge (strength 4) round the screen.
- disp_light is 8 W at spread 120, plus a 4 W cyan spill aimed down and back onto the collar, plate rim and duffel.
- Emission is 14 with falloff 0.3. The scale camera exposure is -2.0, so the display is exposed for and stays below clipping (graded p99 180, max 185).
- The black duffel is darker (val 0.35 to 0.25). Its top is now graded p50 67, against 152 before. The right third has p50 32.

P1 reverse (shoulder):
- Dawn's gaze and the agent's gaze are now solved numerically: Dawn looks at the agent's eyes (0.3 degree error) and the agent looks at the scale display (0.6 degree error).
- The real eye heights are 1.43 to 1.50 m, lower than the reviewer assumed. So I moved the camera to (0.40, 1.68, 1.58), above the agent's head, aimed at (0.29, -0.3, 1.36). Dawn's eyes land on the upper third (y about 240 of 720), and the agent becomes a dark soft mass at the right edge and bottom right (p50 17, p99 97, against her face at p50 159 and p99 218).
- Moved the monitor 0.2 m to the agent's right so its glowing screen is out of the reverse.

P2 changes:
- Reverse background: chrome stanchions with specular kicks, a column at (2.2, -6.6), and 22 forecourt lamps at varied depths, sizes and brightnesses, mixing sodium and cool white. These replace the even row of six. The night outside is now a sky gradient that is brightest at the horizon (strength 1.5), and I added 14 more apron lamps.
- Dawn's pose: a solver places her left hand palm-down and flat on the ledge. Measured from the mesh: palm 1.2 mm above the ledge top, fingertips touching, thumb on the inner side. Her right arm hangs at her side, 0.99 m clear of the display. Dawn moved to (0.5, -0.34).
- Agent's face key: mon_light 25 W, monitor emission 5.
- Profile camera: moved to (5.2, -0.5, 1.38), aimed at (0.3, 0.2, 0.9). The conveyor guards use a new dull steel (0.3).
- Wide camera aim z is now 1.15.

P3 changes:
- Weigh plate: stretch (1,120,120), cvar 0.05, bump 0.008, roughness 0.25-0.4, anisotropy 0.6.
- Desk and column corner guards: a new satin steel with no stretch.
- Laminates: a kick-zone scuff band (darker by 15%, rougher by 0.15, patchy) and grime either side of the reveal.
- Dark ledge: grease smudges that raise roughness to 0.45.
- The Tripo trolley is replaced by a Python trolley: 25 mm tubes, a 0.55 x 0.9 m deck of 4 mm rods at 40 mm pitch, a back mesh, 200 mm rear wheels, 100 mm castors, a grip and a brake bar.
- coll_end crate is replaced by a plough, a roller bridge and a framed, flapped portal in the back wall, facing the camera.
- New set dressing: a column beside the queue with an extinguisher on it, a litter bin, and ceiling beams every 1.2 m.
- Shoes: Dawn now wears shoes04 with its texture dropped. A custom material makes it dark leather below a 6.5 cm line and her stone tone above, so the shoe's built-in sock reads as her ankle. The agent also wears plain shoes04.

P4 contact: soles were measured at z = -0.5 mm (Dawn) and -3.8 mm (agent, hidden behind the counter). The trolley wheels touch z = 0.

Where I departed from the review, and why:
- Moonlight power: 260 W instead of 15 W, for the reason above.
- Display emission plus a per-camera exposure, instead of making the face 1.5 stops brighter: under AgX the face clips to flat white, which is exactly what made it read as a grey card.
- The reverse camera is higher than suggested, because the cast is shorter than assumed.
- Forearm: horizontal, not angled down 20 degrees (see weaknesses).

## weaknesses

- Wide: graded black is 12.4%, against the reviewer's target of under 3%. It comes from the shared grade's vignette over the still-dark ceiling and upper corners. Stronger uplights only partly lifted the beams, and the frame is darker overall (mean 33) now that the fill is gone. The island peaks at p99 about 179, below the target of about 200.
- Scale: the display is now the brightest thing on the right (graded p50 150 against duffel-top p50 67), but it has no bloom, so up close it still reads partly as a pale panel. The cyan spill on the duffel top and the plate rim is faint after the grade desaturates it. A few specular highlights on the duffel top reach 189-218.
- Profile: Dawn's forearm lies horizontal, not angled down 20 degrees. She measures about 1.59 m (eyes at 1.495 m), so the 1.095 m ledge is above her elbow and a downward forearm isn't reachable without a lean. The wrist solver also hit its inward-swing limit, so the wrist missed its target by 38 mm, though the hand still lands flat on the ledge.
- Dawn's resting fingers keep MakeHuman's slight natural spread. They are not pressed together.
- Reverse: the camera now sits above the agent's head, so no fluorescent fittings are in frame. The reviewer's 'fittings in perspective' is replaced by floor reflections, stanchion speculars and the varied lamp bokeh. There are faint grainy patches in the far floor reflections at 64 spp.
- Profile: two tiny specks from distant fittings still touch the top edge.
- Lighting uses two shadow-only objects you can't see in any shot: a flag over the agent and a cutter between the desk downlight and the scale. They are a film-style cheat; if the camera rig moves, check that they still do what they are meant to.
- Cross-stage consistency: departure_gate.py and inspection_room.py still dress Dawn in shoes05 (striped sneakers), and the agent/officers in shoes06. Only this stage now uses plain shoes04 with the stone ankle line, so the orchestrator may want to align the others.
- The ceiling beams only show faintly, in the top-left of the wide. The ceiling is still mostly a dark mass.

## helper_issues

- cast.person heights seem short. I measured eye centres at 1.495 m for Dawn (168 cm requested) and 1.435 m for the agent (177 cm requested, head tipped 14 degrees down). Both figures stand roughly 8-20 cm shorter than asked, which affects framing and counter reach. I worked around it in my module, with the camera, Dawn's position and solved poses, and did not edit noir-kit.
- rigged.pose_figure: the Rigify head does not follow the chest, so pose 'head' turns are not added to the chest turn. A chest of (6, 8) left a gaze error of exactly that size. My aim_head in checkin_hall.py solves from the head's axis as actually posed.
- cast.py names the statue eyes '<holder['body']>_eye0/1', i.e. 'Dawn_body_eye0', not '<holder name>_eye0'. Code that looks them up by holder name finds nothing.
- MPFB bodies carry non-deform vertex groups such as 'body' with weight 1, and Delete.* mask modifiers. Measuring a part, like a hand, needs the masks and subdivision turned off and only DEF- groups counted. That is handled inside my module's _hand_verts.
- Cycles: a light behind glass needs the glass's visible_shadow set to False to get through without caustic noise, and the light's visible_transmission set to False so it doesn't show through the glass as a white panel. I set both inside my module.
