# build:screens

*Helper report, 2026-12-20 19:06 UTC*

## pages

- **name:** call_window
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/call_window.html
  
  #### modes
  
  Each shot id works as the mode: 01-02, 01-05, 01-18, 01-19, 08-02, 08-06 and 08-08 are live; 07-17 is waiting; 07-18 is golive; 01-04 is wave. The state names also work as modes: live, waiting, golive, wave. With no PLAN, 'screen' gives live and 'main' gives wave. Devices: laptop face 1600x1000 (16:10, PLAN.size overrides it); 'full' is 1920x1080, opaque, and draws its own push and grain. The window has two tiles of blurred cold shapes (no figure, nothing that reads as a face) and an amber waveform driven by smooth noise (a travelling carrier with a quieter second trace). In waiting, the tiles are empty and the line is flat and cold. In golive, the shapes fill in and the line warms to amber from PLAN.live over 1.2 s.
  
  **plan_fields:** shot, state, size, device, live (s, 0.7), amp (1), push (%), secs, pass ('amber': only the amber, on black)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_live_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_waiting_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_golive_t11.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_golive_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_wave_t07.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_laptop_live.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_over_live.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_laptop_waiting.jpg
- **name:** phone_status
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/phone_status.html
  
  #### modes
  
  Shot ids as the mode: 01-24 and 05-03 are noservice; 05-06 is connected; 05-09 is paths (full frame, a 3% push over 3.6 s). The state names also work: noservice, connected, paths. With no PLAN, 'screen' gives noservice and 'main' gives paths. Phone face 720x1544 (PLAN.size overrides it). noservice: black glass until PLAN.wake (0.3 s), then a cold face with four empty bars and NO SERVICE. connected: the Wi-Fi mark lights amber from the dot outward at PLAN.lit, with an amber warmth on the face and 'Wi-Fi / CONNECTED' on two lines. paths: a phone mark, a dashed grey line to a tower that gives out, and amber arcs rising past it and leaving the top of the frame. The type is Inter Display from gfx/fonts. No brand and no real status bar.
  
  **plan_fields:** shot, state, size, wake (s, 0.3), lit (s, wake+0.35), push (%), secs, pass ('amber')
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_noservice_t16.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_connected_t075.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_connected_t24.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_paths_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_noservice.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_connected.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_connected_amberback.jpg
- **name:** lobby
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/lobby.html
  
  #### modes
  
  Shot ids as the mode: 01-25 turn (full); 01-26 and 06-06 held (monitor); 05-14 fill (phone); 05-15 held (full, a 4% push over 5.15 s); 06-04 link (full); 06-07 fold (full); 11-12 cold (full, a 3% push over 4.2 s). The state names also work: turn, held, fill, link, fold, cold. With no PLAN, 'screen' gives held on a monitor and 'main' gives held full frame. Devices: full (1920x1080 with its own ground, push and grain), monitor (1920x1080 face, card at 1.12x), phone (720x1544). The lobby is ten grey rows, each a dot and a blank bar, with no names and no game shapes, palette or layout. Only her dot is amber, plus the amber line it draws in link. fold closes the rows onto y 540, with the card following the outermost rows, then her bar runs out. The optional PLAN.unlit cools her dot before the cut to 06-08.
  
  #### plan_fields
  
  shot, state, device, size, her (row 3), other (row 7), turn (0.45), fill (0.25), link (1.6), fold (0.15), unlit (off), push (%), secs, zoom (monitor 1.12), pass ('amber')
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_turn_t14.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_held_t2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_link_t32.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fold_t075.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fold_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fold_unlit_t29.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_cold_t2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fill_t09.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fill_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_monitor_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_monitor_lobby.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_lobby.jpg
- **name:** platform_panel
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/platform_panel.html
  
  #### modes
  
  Shot ids as the mode: 06-09 is arrive (full); 06-10 and 06-16 are held (monitor). The state names also work: arrive, held. With no PLAN, 'main' gives arrive and 'screen' gives held. arrive: a single lobby row on the left; the amber line leaves its dot at PLAN.line (0.5 s), lands on the panel's dot at 2.1 s and lights it, then the lobby row dims. The panel is clear of the bottom-right corner. held: the blank panel alone on the monitor face, with one amber dot in its header and no messages.
  
  **plan_fields:** shot, state, device, size, line (s, 0.5), pass ('amber')
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_arrive_t13.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_arrive_t38.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_monitor_t2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_monitor_panel.jpg
- **name:** speaker_light
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/speaker_light.html
  
  #### modes
  
  Shot ids as the mode: 07-03 is turn; 11-17 is amber. The state names also work: turn, amber, cold. With no PLAN, 'main' and 'screen' give amber. It is a transparent 1920x1080 layer over the call_room speaker frame; setBG(url) is for previews only. turn: nothing is drawn (the plate's own cold light shows) until PLAN.turn (0.8 s), then the light goes amber over 0.5 s and holds. It draws a hot-to-amber core, a soft halo, and a warm sheen on the grille that falls off quickly and has a feathered edge. The layer follows the plate's push from PLAN push, secs and z0, so the light stays on its pixel.
  
  #### plan_fields
  
  shot, state, at [x,y], r, grille {c,rx,ry,rot}, spill (1.7 rx), turn (0.8), push (%), secs ((frames-1)/24), z0 (1.004), pass ('amber')
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t04.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t10.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t20.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/standin_speaker.jpg

## notes

The contact sheet is at /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/sheet.jpg. It has labels; the stills do not. Per-shot overrides for the lead are in /home/user/cines-engine/claude-youtube/521-days-missing/gfx/data/screens_shots.json. That file is advisory: nothing reads it automatically. It also holds the hand-off and stage notes.

What the lead needs to know:
1. **The plan does not select any state yet.** make_cut gives screen textures the mode 'screen' and full-frame graphics the mode 'main', and the assembler passes no PLAN. So every shot falls back to its page's default. Every page takes a shot id as its mode and reads that shot's state, device and push from its own table. Each shot therefore needs an override:
   - screen shots: `tex: {gfx: '<page>', mode: '<shot id>'}`
   - full-frame shots: `mode: '<shot id>'`

   For 05-14 this is required, not optional: the default would draw a monitor face onto the phone's pins.
2. **Screens are composited by multiplying** (composite.py: plate times texture). Every screen in call_room, gamer_room and basement_room has to render as a neutral white glow. With PHONE=dark the screen shows nothing, and an amber-lit screen would tint the words.
3. **The grade mutes screen amber.** hue=s=0.55 runs after the screen composite. Every page has PLAN.pass 'amber' (the amber alone on black) as a mask for putting amber back after the grade. pin_phone_connected.jpg and pin_phone_connected_amberback.jpg show the difference. Wiring it in is assemble.py's job, which I did not touch.
4. **make_cut turns 'static' and 'match cut' into a 3% push** (parse_move falls back to push 3). For 07-03, either set the move to `{push: 0}` or give the speaker_light layer push 3 and secs. Layers do not follow the plate's move, which is why speaker_light follows it itself.
5. **01-05's 'counter+call_window' names no page.** It should become a screen shot on call_room.over with call_window:01-05, and the counter stays a type layer (the type group's).
6. **06-07 to 06-08 hand-off.** The fold's last frame is:
   - one row centred on y 540
   - her dot at x 616, r 12
   - the bar from x 652 to 1312, 16 px tall
   - the card at 480-1440 x 454-626

   chain_words draws its folded row elsewhere: a cold dot of r 7 and a 10 px bar placed by its words. PLAN.unlit 3.2 cools her dot before the cut so the unlit row in 06-08 follows without a jump in colour; the two positions still differ. Whether one page moves to meet the other is the lead's call.
7. **Phone type size.** NO SERVICE and CONNECTED have a cap height of 0.094 of the face width (68 px on the 720 px face). To get 32 px caps at 1080p, the phone face must be at least 340 px wide in 01-24, 05-03 and 05-06. On my 300 px stand-in the caps are about 28 px. The type already fills 79-84% of the face width, so it cannot get bigger.
8. **05-06 timing.** The face is awake on the cut (wake 0). Set lit to the frame where the plate's amber spill begins (the PHONE=dark to PHONE=on switch).
9. **speaker_light needs real numbers from the stage.** call_room should return, in 1920x1080 frame pixels:
   - the light's centre and radius
   - the grille's ellipse (centre, rx, ry, rotation)

   Until then the defaults are stand-ins and the layer should not go into a cut.

How the stills were made and checked:
- I looked at every still at full size or in side-by-side joins, and fixed what I saw. Fixes this pass:
  - the lobby and panel now fill more of the monitor face
  - the speaker grille glow had a hard, flat edge; it now falls off from the light and has a feathered edge
  - I re-rendered stale lobby stills made before the layout change
- I loaded every page in main, screen and the amber pass with no page errors.
- The composites (pin_*) were done through the real tools/composite.py and the film's GRADE, on stand-in plates with plausible pins. No call_room, gamer_room or basement_room frame exists yet. In the pin_* stills, the white outline around each screen and the grey disc in the speaker stills are parts of my stand-in plates, not of the graphics.
- Shot lengths come from audio/vo/timing_scratch.json and need recomputing if the voice is re-recorded.

Files and process:
- I wrote only my five pages and gfx/data/screens_shots.json. Nothing was committed or pushed, and I made no paid calls.
- Scratch tools are in $WORK/screens/ (batch.js renders with one Chromium; pin.py makes the stand-in composites; join.py, sheet.py, measure.py). Scratch textures and joins are deleted. out/gfx/screens is 3.3 MB, and 13 GB of disk is free.

Memory: I used only the stored rule against on-screen labels, tags, citations or source credits, which matches the brief. Nothing new is worth saving to the user's general memory; everything learned here is about this repository.

## not_done

- Not tested on real stage frames: call_room, gamer_room and basement_room have no frames or pins yet, so all screen composites use stand-in plates and invented pins.
- speaker_light positions are stand-ins: the light's centre, radius and grille ellipse must come from the call_room stage.
- The amber-after-grade pass (PLAN.pass 'amber') exists in every page but is not wired into the assembler, which belongs to another group.
- The plan does not yet set the per-shot modes: the overrides in gfx/data/screens_shots.json have to be copied into design/edit/overrides.json by the lead.
- Not done: the chain_words geometry for the 06-07 to 06-08 hand-off (that page belongs to another group).
- No full-length motion sequences were rendered because of the CPU limit; timing was checked with stills at key times only.
- No still exists for lobby 06-06 or platform_panel 06-10 by shot id; they use the same held monitor state shown in lobby_monitor_t1 and panel_monitor_t2.
