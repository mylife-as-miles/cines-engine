# critique:screens

*Helper report, 2026-12-20 19:06 UTC*

**score:** 6.2

**pass:** False

## rule_breaches

- call_window (call_live_t1, call_golive_t26, faintly call_golive_t11, pin_laptop_live, pin_over_live): each tile holds a soft round dome rising from the tile's bottom edge (left tile lower centre-right, right tile lower left; plain to see at gamma 2.2 in crit/call_tiles_boost.png). That is how a blurred person looks on a video call, so one tile stands for the girl. The brief says no figure and nothing standing for her.
- Text a phone cannot read (pin_phone_noservice, pin_phone_connected, pin_phone_connected_amberback): NO SERVICE and Wi-Fi CONNECTED sit at about 22 px cap height in a 1080 frame, turned about 30 degrees, on a pale grey face. The house supers are 35-50 px caps. Watched upright on a phone the words cannot be read.

## verdict

Quiet, clean and mostly within the rules: no brands, no game art, no labels or credits, no route or mileage, nothing in the bottom-right corner, and amber stays on the signal. The full-frame pages (lobby_turn, lobby_held, phone_connected_t24, phone_paths) are restrained and exact enough to sit near the house standard. The group fails on two counts. First, two rule breaches: the call tiles' bottom domes read as people, and the phone words on the pins are too small to read. Second, the compositing falls short of the fern/LEMMiNO bar. On every pin but one the amber goes beige (saturation 0.35-0.39 against 0.71 on the pages). Every pinned screen has a hot white hairline edge, the brightest thing in its frame. The monitor pins drop the 16:9 full-frame card into the screen with dead margins. The link line is drawn over its end dot. The fold's middle frame is a muddle of semi-transparent rows. Three smaller points: the platform panel is a large empty box that reads as unfinished rather than as another platform. The call window is laid out at 1600x1000, so its full-frame use needs a 1920x1080 version. Wi-Fi CONNECTED is screen content the plan asks for, so it is not counted as a label, but the plan's rule 'no WI-FI captions' contradicts it and the lead should settle which one stands. All pins are on stand-in plates, so scale and framing need checking again on the real renders. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/critique.json; crops in /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/crit/.

## fixes

- **priority:** 1
  
  **page:** call_window
  
  #### problem
  
  In paintTile, each tile's brightest soft patch is a round dome sitting on the tile's bottom edge, which reads as a blurred head and shoulders (one of them then stands for the girl). It shows in every live state and in both pins.
  
  #### fix
  
  Allow no round patch whose centre falls in the lower 55% of a tile, and no patch wider than 35% of the tile anywhere near its horizontal centre. Keep only off-axis room light: the vertical bar at x < 18% or x > 82%, the horizontal band in the top 25%, and one broad diagonal gradient from a corner with a luminance step of at most +5%. Check every state against a gamma 2.2 / contrast 1.6 boost until nothing reads as a figure. Re-render call_live, call_golive, pin_laptop_live and pin_over_live.
- **priority:** 2
  
  **page:** phone_status
  
  #### problem
  
  On the pins, NO SERVICE and Wi-Fi CONNECTED come out at about 22 px cap height, turned 30 degrees. CONNECTED already spans 83% of the screen width, so the type cannot simply be made bigger.
  
  #### fix
  
  Carry the words with the full-frame phone_status page (720x1544 face, fit to about 95% of frame height so the caps are 60 px or more) or a plate framed so the phone fills at least 45% of the frame height (caps 36 px or more). Let the angled pin carry only the glyph: drop the words from pin states shorter than 1.5 s, or set them on two lines (NO / SERVICE) at 1.4x with the bars glyph removed. Measure cap height in the final frame against 36 px at 1080.
- **priority:** 3
  
  **page:** all pins (call_window, lobby, platform_panel, phone_status)
  
  #### problem
  
  The amber is graded along with the plate, so it comes out beige: pin_monitor_lobby (205,173,126), pin_phone_lobby (212,181,137), pin_laptop_live (209,178,134), pin_over_live (180,150,112), pin_phone_connected (215,181,135); saturation 0.35-0.39. Only pin_phone_connected_amberback keeps it (255,174,84). The plan says amber is composited from a mask after the grade so it reads as one colour.
  
  #### fix
  
  Make the amber-back pass the default in the pin path. After the grade, re-composite the amber layer (stroke, dot, glyph and its glow) from its own mask at the film's token, with saturation 0.65 or more and the core at 0.95-1.0 value. Spill and glow change only alpha, not hue. Re-render all eight pin stills and check the core pixel.
- **priority:** 4
  
  **page:** call_window, phone_status (full-frame pages)
  
  #### problem
  
  The full-frame pages use more than one amber: lobby and phone cores (255,178,74, saturation 0.71), call_live wave (236,179,100, saturation 0.58), call_wave_t07 (228,179,112, saturation 0.51). Side by side in the cut they read as two colours.
  
  #### fix
  
  Define one amber token, for example #FFB24A, shared by every page. Draw the wave's core stroke at that value and build its glow from the same hue with lower alpha, not by blending toward white. Keep the ghost trace at 25-30% alpha of the same token.
- **priority:** 5
  
  **page:** all pins (pin_laptop_live, pin_laptop_waiting, pin_over_live, pin_monitor_lobby, pin_monitor_panel, pin_phone_*)
  
  #### problem
  
  A 1-2 px cold-white quad outlines every pinned screen. It is the brightest thing in each frame and looks like a guide line, against the brief's rule that a bezel is darker than its face.
  
  #### fix
  
  Remove the stroke from the pin output, and from the stand-in plates if it is theirs. If the screen needs an edge, use a 1 px inner line at about 0.6x the face's own luminance, plus the face's glow spilling a few pixels onto the bezel (sigma about 6 px at 1080).
- **priority:** 6
  
  **page:** lobby, platform_panel (monitor pins)
  
  #### problem
  
  pin_monitor_lobby and pin_monitor_panel drop the 16:9 full-frame composition into the monitor. The card fills only about 45% of the screen width, with dead black margins, so the rows are about 8 px tall on screen and the amber dot is about 10 px.
  
  #### fix
  
  Add a screen-native layout for gamer_room.screen: no outer card, the list filling about 88% of the screen height, rows about 8% of the screen height each, dots about 3.5% of the screen height. Lay the platform panel out to fill the screen in the same way, with its amber dot at least 18 px in the 1080 frame. Leave the full-frame variant as it is.
- **priority:** 7
  
  **page:** lobby
  
  #### problem
  
  In lobby_link_t32 the amber link is drawn over the cold end dot and runs to its centre: a layering slip. In lobby_fold_t075 the folding rows overlap as semi-transparent double exposures (bars stacked at y 473/507/526), which looks like a glitch rather than a fold.
  
  #### fix
  
  Draw links under the dots and stop them at the dot's edge (radius plus 3 px), with a matching cap at both ends. For the fold, ease each row with a cubic in-out toward the amber row's y. Bring each row's opacity to 0 before its box meets its neighbour (fade over the last 30% of its travel), or let rows slide behind the amber row with true occlusion. No two semi-transparent rows should ever overlap in any frame.
- **priority:** 8
  
  **page:** speaker_light
  
  #### problem
  
  The amber spill is clipped to the grille's ellipse, leaving a visible tinted oval with an edge rather than a light falling off from the lamp. The lamp is about 12 px across in a 1920 frame, so at phone size the cold-to-amber turn at 07.03, the beat where the tip lands, is nearly invisible.
  
  #### fix
  
  Make the spill one radial falloff from the lamp over the whole top surface, using the speaker's matte (inverse-square-like, reaching about 260 px at 1080), with the grille holes picking it up and nothing tinted beyond the lamp's reach. Raise the lamp to about 20-24 px with a two-stage glow (tight core at sigma 4, wide bloom at sigma 30 and 25% alpha). Pass through no white midpoint: go cold white, then dim, then amber over 10-12 frames so the turn reads as a change of colour.
