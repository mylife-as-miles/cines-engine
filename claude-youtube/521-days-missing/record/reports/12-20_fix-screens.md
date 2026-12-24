# fix:screens

*Helper report, 2026-12-20 19:06 UTC*

## pages

- **name:** call_window
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/call_window.html
  
  #### modes
  
  live, waiting, golive, wave, main (full-frame 1920x1080, state from PLAN.state, live by default), screen. Native layout interpolates between 16:9 and 16:10 screens.
  
  #### plan_fields
  
  shot, state, size, device (laptop | full), live, amp, lw (line-weight multiplier; SHOTS gives lw 2 to 01-05, 01-19 and 07-18), push, secs, pass (amber = amber-only mask on black)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_live_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_waiting_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_golive_t11.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_golive_t15.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_golive_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_wave_t07.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_full_live_t1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_laptop_live.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_over_live.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_laptop_waiting.jpg
- **name:** phone_status
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/phone_status.html
  
  #### modes
  
  noservice, connected, paths (full frame), main / insert (new: the whole phone face filling the frame at PLAN.fill, words on). A pin shows the glyph only unless PLAN.words is true.
  
  #### plan_fields
  
  shot, state, device (phone | full), size, words (false = glyph only, the default on pins; true = NO / SERVICE and Wi-Fi / CONNECTED), fill (insert height fraction, default 0.95), wake, lit, push (inserts push 3 over 3 s), secs, pass
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_noservice_t16.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_connected_t075.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_connected_t24.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_words_noservice_t16.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_insert_noservice_t16.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_insert_connected_t24.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_insert_connected_fill12.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/phone_paths_t26.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_noservice.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phone_connected.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phonebig_words_noservice.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_phonebig_words_connected.jpg
- **name:** lobby
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/lobby.html
  
  #### modes
  
  turn, held, fill, link, fold, cold; devices full, monitor (new MON layout: the list fills 88% of the screen height, with a larger dot and bar), phone
  
  **plan_fields:** her, other, turn, fill, link, fold, unlit, push, secs, pass
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_turn_t14.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_held_t2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_link_t22.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_link_t32.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/lobby_fold_t05.jpg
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
  
  arrive (the lobby row hands off to the panel over a trimmed amber line drawn under both dots), held; devices full, monitor. Rewritten as a blank two-pane app: header, a column of six blank entries with grey avatars (hers amber), and an empty conversation pane.
  
  **plan_fields:** line, size, pass
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_arrive_t13.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_arrive_t38.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/panel_monitor_t2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/pin_monitor_panel.jpg
- **name:** speaker_light
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/speaker_light.html
  
  #### modes
  
  turn (cold lamp dims to neutral over 5 frames, then amber rises from +3 to +11 frames), amber, cold. The layer now owns the lamp: a bloom and core, a cover disc over the plate's own lamp, and a spill laid in the perspective of the top surface and clipped to it.
  
  **plan_fields:** at, r, top {c, rx, ry, rot}, lens, reach, cover, turn, push, secs, z0, pass
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t04.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t095.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/speaker_turn_t20.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/standin_speaker.jpg

## notes

Fix round on the screens group. All eight of the critic's fixes (P1-P8) are applied. I re-rendered the stills, looked at every one, and rebuilt the contact sheet at /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/sheet.jpg (3290x1576). The shot data is in /home/user/cines-engine/claude-youtube/521-days-missing/gfx/data/screens_shots.json. It is valid and now has new sections inserts, amber and wifi_words, plus stage_needs entries. Backups of the v1 pages are in $WORK/screens/*.v1.html.

Rule breaches first:
- One amber token on every page: #FFB24A, which is (255,178,74), saturation 0.71.
- Glows are the same hue at lower alpha. Nothing blends toward white.
- No real brands. The platform panel is now a blank two-pane app.
- No labels or credits.
- The tiles hold no figure-like shapes. Only straight edge bars, a top band and diagonal washes remain. The round vignette and dome are gone (boost check: /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/screens/call_tiles_boost.png).

What I measured:
- P1 tiles: no round patch or dome in the boost check on live, golive, full frame, the laptop pin and the over pin. Some 8-bit banding shows only under the extreme boost.
- P2 phone type:
  - Pins at stand-in size now show the glyph only.
  - The words live in the new full-frame insert mode. At fill 0.95, NO / SERVICE caps are about 68-70 px and Wi-Fi / CONNECTED about 49-51 px. At fill 1.2 they are about 63 px.
  - On the big-phone pin (face 420 px wide) NO / SERVICE is about 63 px and CONNECTED about 40-42 px.
  - CONNECTED is still short of the critic's 60 px when the whole phone is framed.
- P3 pin cores: amber cores read (254-255,177-178,73-74) after the grade, saturation 0.71, on all seven amber pins.
- P4 page cores: the amber line cores read exactly (255,178,74).
  - The golive midpoint is dimmer amber (186,133,62), saturation 0.67, with no pale step.
  - The paths arcs fade by alpha as they rise, by design.
- P5 pin edges: the worst edge bump on all ten pins is now 4.3-7.7 levels, within grain (was 144).
- P6 dot size: her dot is 18x17 px on the lobby monitor pin, 24x24 px on the panel monitor pin and 14x15 px on the small phone pin. The lobby monitor list fills 88% of the screen height.
- P7 links and fold:
  - Links are drawn under the dots and stop 3 px short of each dot, with round caps.
  - The fold closes as one opaque slab onto her row. Each closing row's bar and dot fade inside its own opaque body before the rows meet, so nothing shows through.
- P8 speaker lamp: the core goes 0.85 cold, dims to a neutral 0.23 at +4 frames, then rises to 0.97 in amber by +11 (saturation 0.71). The spill adds about +26 R at 100 px, +3 R at 200 px, 0 at 300 px, and nothing below the body.

Needs from other owners (I did not edit any of these files):
1. Amber-back in the grade (assembler / composite.py). The grade (hue s=0.55, curves) turns the amber beige. My test harness fixes this: render the page with PLAN.pass='amber', warp that pass straight onto the grown pins with cv2.warpPerspective (black border), take its red channel as mask m, and set out = graded*(1-m) + AMBER*m, plus grain about sigma 2.2 inside m. The amber must not go through the plate multiply, or a hairline appears at the pin edges.
2. Pin edge: grow every screen pin 3 px along each corner bisector (offset = px / sin(half the corner angle)) and set glow sigma_px to 6. This cures the bright hairline where the plate's white screen reaches about 1.6 px past the pin corners.
3. Speaker stage: it needs the lamp modelled unlit (lens about 26,29,34), and it needs the top ellipse (centre, rx, ry, rot) in the shot data so the spill sits on the real top. The values in the data are from my stand-in.
4. My stand-in plates were made for testing, so every pin, the scale and the speaker top ellipse need re-checking on the real stage renders. The over-the-shoulder trace (01-19) is about 340 px in the stand-in.

For the lead:
- The other groups' pages use amber 255,176,72. Mine use 255,178,74. One value should be chosen for the whole film.
- 'Wi-Fi / CONNECTED' on the phone conflicts with the decision note of no Wi-Fi captions. The words are off by default (PLAN.words=false) and appear only in inserts or when asked for.
- The phone inserts are a new mode, not yet in the shot plan.
- The 05-06 hero carries no words.

Method notes worth remembering (learned this session, not from memory):
- Canvas toDataURL JPEG is 4:2:0 and greys thin amber lines. Write PNG and convert to 4:4:4 JPEG at quality 92 with cv2.
- The composite.py white-screen hairline is cured by the 3 px pin grow.

Housekeeping:
- Only stills and short tests were rendered, one Chromium at a time.
- Scratch renders were deleted. The output folder is about 9.9 MB.
- I did not touch the critic's crit/ folder or critique.json.
- Nothing was committed or pushed, and there was no paid generation.
- Memory was read as context only (its notes on no labels, a fresh review after fixes, and verifying edits before reporting). Nothing in it asked for any extra action.

## not_done

- No fresh independent review of the fixed pages was run. A new critic pass should score them before sign-off.
- The amber-back after the grade and the 3 px pin grow / glow sigma 6 are proven only in my harness. assemble.py and tools/composite.py, which belong to other groups, still need them.
- Every pin, every scale and the speaker top ellipse were tested on my stand-in plates, not on the real stage renders. They must be re-checked once those exist.
- On the full-phone insert at fill 0.95, CONNECTED caps are about 50 px (63 px at fill 1.2), below the critic's 60 px target when the whole phone is framed.
- The film still has two amber values: 255,176,72 on the other groups' pages and 255,178,74 on mine. The lead must pick one.
- The 'Wi-Fi / CONNECTED' words conflict with the no-Wi-Fi-captions decision. This is left to the lead, and the words are off by default.
- The phone insert modes are not yet in design/SHOTPLAN.md or shotplan.json. That file is not mine to edit.
