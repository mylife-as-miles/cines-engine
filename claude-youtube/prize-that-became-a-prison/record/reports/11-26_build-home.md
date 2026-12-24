# build:home

*Helper report, 2026-11-26 17:53 UTC*

## cameras

- **name:** kitchen
  
  #### beat
  
  Ch 02, the email that opened the door: Dawn at the round kitchen table at night, forearms on the table, right hand at the trackpad, head bowed to the blank laptop screen whose cool glow lights her face, arms, the mug and the table. Behind her: tiled splash lit low by an under-cabinet night light, the sink and gooseneck faucet under a dark double-hung window. The lid's back is soft in the right foreground. Camera at 50 mm, f/2.4, across the table from her right, a little below her eyes.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_kitchen_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_kitchen.png
- **name:** dining
  
  #### beat
  
  Ch 10, the father who did not get to see her (establishing): from the foot corner of the dining room, the table runs away to the empty chair at the head. Street light through the foot-end venetian blind runs its stripes down the table, the rug and the floor, crosses the chair's back and throws the chair's striped shadow on the wainscot behind it. The side window's blinds glow at the left, the pendant hangs off at the top, and the side chairs sit toward the foot so the head chair stands apart. 26 mm, f/5.6.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_dining_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_dining.png
- **name:** chair
  
  #### beat
  
  Ch 10, the image before the cut to black: a controlled close-up on the empty head chair, set back from the table and turned a little, with blind stripes across its back and legs. Its striped spindle shadow falls on the wainscot and wall beside it, and the head of the table is soft at the right. Shot from beside the table's head with the street light over the camera's shoulder. 30 mm, f/4.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_chair_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_chair.png

## changes

I made three new files and edited no shared ones: scenes/stages/home.py (the stage), home_set.py (geometry, lights) and home_mats.py (materials; the node helpers are copied from departure_gate_mats). All are under /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/.

**Layout.** Two closed rooms. The dining room is at x 1..5 and the kitchen at x 6..10.8, on its +X side, so the dining room's street light from -X has open night to come through.

**Kitchen.**
- Room: painted plaster walls, linoleum tile floor, baseboard and crown mouldings extruded as real profiles.
- Window: double-hung with jamb liners, sashes with prairie muntins, a lock, casing with a head cap, stool and apron. Outside is an emissive night backdrop.
- Counter run: shaker cabinets with knobs, speckled laminate top, a stainless sink with a rolled rim, a gooseneck faucet with levers, a folded towel.
- White range: oven door with glass and handle, burners and grates, a chrome kettle.
- Glazed subway-tile splash, and wall cabinets hung high so their underside clears Dawn's head.
- Props: the kitchen-table prop (turned 45 deg), two dining-chair props (hers scaled to 0.91 m).
- Laptop: built in Python instead of the prop (the prop's texture is a patchwork and its lid back could carry a mark). Bevelled aluminium base, 78 dark keys with no legends, trackpad, hinge, black-glass bezel and a blank screen with a soft centre falloff. It is placed under her hands: the trackpad sits under the right fingers.
- Table things: a lathe-turned slate mug with coffee and a handle, blank envelopes, a pen, a phone face down.
- Light: the screen face plus an area light the size of the screen in front of it; a cool window glow; a low warm under-cabinet LED strip and lens. Haze trace 0.004.

**Dawn.**
- people.py has no at-home Dawn, so dawn_home() rebuilds people.dawn()'s body (168 cm, age 0.45, bun) in female_casualsuit01. The T-shirt (dark slate) and trousers are split and tinted flat, with a woven bump; shoes04 black.
- Seated through Rigify with a solve adapted from departure_gate: she sinks 2 cm into the cushion, and the feet point so the soles reach the floor.
- Elbows rest at the table edge, forearms converge on the laptop, and a loop tips each hand up until the lowest finger clears the palm rest.
- seat_eyes() fixes a black-eye artefact (see helper problems).

**Dining room.**
- Room: grey-green walls over a panelled wainscot with stiles, chair rail, baseboard and crown; strip-oak floor with butt joints and seams; a low-pile rug.
- A mulled pair of double-hung windows on the +Y wall, each with a 2 in venetian blind: about 30 crowned slats, head rail, valance, bottom rail, ladder tapes, lift cords, tilt wand, cord and tassel. A cast-iron column radiator with valve and pipe sits under them.
- A cottage-sash window with a blind in the foot-end wall.
- Ceiling medallion, cord and bronze pendant (off) with a frosted bulb.
- Props: the dining-table prop with six chair props. The head chair is set back and turned 6 deg.
- On the tables and chests: a speckled bowl toward the foot; a sideboard with shaker doors, brass knobs, a lidded jar and candlesticks; a framed dark canvas (not a photograph).
- The tables' up-facing faces get a clean flat-sawn grain over Tripo's patchwork texture. Specular is cut and roughness floored on all props.
- Light: two far, small street spots, a main one through the end blind and a weaker side one; a faint sky glow at the side windows; haze 0.018. Area lights are hidden from camera rays so the windows show the night.

**Iterations (11 of 12 renders).**
- The side-window beam missed the head chair, so I added the end window.
- The meeting rail would have banded the chair, so the end window got a short lower sash.
- I removed a lit runner that outshone the chair.
- I raised the pendant out of the beam (its shadow read as a second lamp).
- I moved the side chairs toward the foot.
- I moved the chair camera off the table (the table top had filled half the frame).
- I darkened the T-shirt.
- I raised the wall cabinets: their bright LED line ran behind her head.
- I re-rendered the kitchen final once to fix the eye.

No text, logos or numbers anywhere; screens are blank.

## weaknesses

- Kitchen: her legs under the table were never checked visually, because the table top hides them. Her feet are pointed (heels raised) to reach the floor from the 0.44 m seat, and her thighs may graze the table's apron ring.
- Kitchen: the counter edge runs behind her right shoulder at roughly shoulder height (a near-tangent on the image left). The envelopes and pen sit at the bottom edge and the phone is hidden behind the lid.
- Kitchen: the window reads dim; the neighbour's warm windows on the backdrop are not in view through it. Her hands on the keyboard are mostly hidden by the lid.
- Dining wide: dark overall; the left half is murky though readable. The near side chair's silhouette overlaps the head chair's legs and seat, which are in the table's shadow anyway. The side window is cut by the left edge (dim), the pendant enters from the top edge with its cord out of frame, and the bowl's rim catches a bright stripe.
- Chair close-up: the street light is low (about 15 deg), so the seat sits in the table's own shadow and only the chair's back and legs carry stripes. The chair is the Tripo prop: its wood texture is patchy, with pale worn spots that read as an old chair. The soft table on the right is a little busy.
- The eye fix is a workaround in my module (eyes 2 mm forward, 6% larger), not a fix in cast.py.
- Generated-prop wood on chair frames and table legs keeps Tripo's patchwork grain (only the up-facing table tops were replaced). The bowl, canvas and sideboard are simple.
- Working files t1_*, t2_* and t3_* remain in out/stages/home/ beside the finals.

## helper_issues

- MPFB (through cast.person or cast.dress) purges orphan data while it builds a person. Materials created before Dawn but not yet assigned to any object (my laptop, mug and screen materials) were deleted, which raised 'StructRNA of type Material has been removed'. Worked around by setting use_fake_user on every cached material in home_mats._remember.
- cast._statue_eyes: lit from below by a screen, one statue eye rendered as a black almond at 1280x720 / 64 spp, though it looked fine at 960 / 24 spp. Ray casts showed the eyeball is present, has outward normals and sees the whole screen. The likely cause is the render subdivision (render_levels 2 against viewport 1) opening a gap between eyeball and lids. Worked around with home.seat_eyes() (eyes moved 2 mm out from the head centre and scaled 1.06). Worth fixing in cast.py for other low-key scenes.
- people.py has no at-home Dawn. I built dawn_home() in home.py from people.dawn()'s exact body parameters, with the casual suit split into a flat T-shirt and trousers (the T-shirt detected as the loose part above 0.6 m, as departure_gate does). Consider promoting it to people.py for continuity.
- The departure_gate seat solve assumes feet reach the floor. On the 0.95 m dining-chair prop (seat about 0.46 m), a 168 cm figure's soles hang about 10 cm, so the old solve dropped the thighs to about 62 deg (perched). I used a 0.91 m chair, a 2 cm cushion sink and pointed feet instead. During the seat solve the default hanging hands were counted as the seat, so the solve now holds the arms forward.
- Cycles area lights are visible to camera rays by default. Placed in a window, they replaced the view of the night backdrop, so I set visible_camera False on them.
- Stages built side by side can shadow each other's outside lights: a far spot aimed into one room can be blocked by the neighbouring room's box. I moved the kitchen to the +X side for this reason.
