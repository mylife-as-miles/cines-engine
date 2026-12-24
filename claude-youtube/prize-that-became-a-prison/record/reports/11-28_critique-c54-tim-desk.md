# critique:C54:tim_desk

*Helper report, 2026-11-28 12:58 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 6

**set_dressing:** 5

**grounding_scale:** 5

**cast:** 5

**story_read:** 4

**technical:** 6

**pro_level:** False

## verdict

The new monitor plate works well as a corner-pin plate, but as a shot it fails. The other three frames have not changed since r2 (window still 21 % warm, desk 31.6 % below 8/255, letters 23.5 % below 8). The code now holds r2's camera and trim fixes, but none of those frames has been republished, and none of them contains the monitor.

The plate is technically clean. The raw panel is a flat emission at L 130.6 with std 0.47, with no glare and no clipping (graded max 146). I re-measured the exported pins against the rendered edges on all four sides and they agree within 0.2-0.5 px. All four corners survive an 8 % push about the frame centre. Nothing in it is letter-like.

As a picture it does not read as Tim's desk:
- No desk is in frame. The desk top and the monitor foot project below the bottom edge (foot about y 1042), and the laptop lid hides the post. So the monitor seems to stand on the window stool: its lower bezel is 7.6 cm above the 0.98 m sill, and from z 1.255 the two line up.
- None of Tim's things is visible: no wood, pad, letters or mug.
- The bottom 10 % is the laptop lid. It is a dark slab (graded mean 13) with a lumpy lit edge, and it is a second screen.
- The lamp shows only as a black, unlit arm. Its elbow sits about 15 px from the right bezel, and its shade is a sliver cut by the top-right edge (x 1235-1280, y 60-200). No bulb, no pool and no warm light on any surface is visible. A black spring arm next to a monitor reads as a mic boom.
- The grade leaves it cold. Of lit pixels outside the panel, 6.4 % are warm on the graded frame (29 % raw). The blank panel carries 76 % of the frame's light, a light-grey card (graded L 114, R-B -19) that lights nothing around it.

Three things in the code make it cold:
- room_fill_colour has no 'monitor' entry, so room_fill runs at x8.0 in the default blue (0.6, 0.72, 1.0).
- The slat exclusion is applied only when name == 'window'.
- The camera looks at the side of the desk the lamp's shade faces away from (the light falls along (-0.6, 0.8), toward the pad).

The panel is also 29° off axis: the right edge is 401 px against 515 px on the left, a 22 % keystone that will squeeze Tim's face in the testimony insert.

This needs a reframe that puts the screen on the lamplit desk. The laptop has to leave the sightline, and the plate needs a matte pass and a glass pass. Then it would be a fern-style "real media on a rendered screen" insert.

## answers

C54 Q1, does the cutaway read as a screen on Tim's desk? No. It reads as a blank monitor in front of a window in a cold room.
- No desk surface is in frame. By exact projection (it reproduces the corners file to 0.1 px), the monitor foot lands at y about 1042 of 720.
- The post vanishes behind the laptop lid. So the monitor seems to rest on the window stool: its bottom bezel is 7.6 cm above the 0.98 m sill, and from z 1.255 they meet in the image.
- Nothing of Tim's is visible: no oak, pad, letters, mug or glasses.
- The only foreground is the laptop's lid, a second screen. It is a dark slab across the bottom 10 % (graded mean 13), and its Tripo bezel edge looks lumpy when lifted.
- No published frame establishes the monitor at all. desk.jpg (05:18) and window.jpg (05:42) predate it. By projection it lands at about x -51..89, y 135-752 in `desk` (a dark slab cut by the left edge) and about x 508-748, y 220-390 of the 1920 `window` frame.

Q2, do the lamp and blinds place it in the room? The blinds do: they are the same white slats as `window`. But they are the cool element, with graded slats at L 53-57 behind the top bezel.
- The lamp does not. Only its black spring arm shows, plus a cut sliver of shade at the top-right edge. There is no lit shade rim, no bulb glow and no pool on any surface.
- The arm's elbow sits about 15 px from the right bezel (x 950-1000, y 390-470), so the two dark silhouettes merge (graded 5-12). The arm alone reads as a mic boom or monitor arm, not a desk lamp.
- Measured: 6.4 % of lit pixels outside the panel are warm (R-B > 10) on the graded frame, against 29 % raw, so the grade removes what warmth there was.
- Causes in tim_desk.py:
  - apply_camera's room_fill_colour has entries only for desk and window. So for 'monitor', room_fill (trim 8.0) burns the default cool (0.6, 0.72, 1.0).
  - The slat exclusion from room_fill and night_glow is applied only for 'window'.
  - laptop_screen_light stays at 0.18.
  - The camera looks at the side of the desk the shade faces away from.

Q3, will the panel carry an insert cleanly? Mechanically yes. As a believable screen, not yet.
- Good:
  - The raw panel is a flat emission (L 130.6, std 0.47, max-min 3), with no glare, moiré or reflection to fight the insert.
  - The pins match the rendered 50 % edge crossings within 0.2-0.5 px on all four sides, with a 2-3 px anti-aliased edge.
  - Corners through a push about the frame centre: at 5 % all stay well inside. At 8 %, TL is at (186, 45), TR (974, 68), BR (963, 502), BL (204, 601). The housing top lands about 17 px from the top edge, so the corners are safe and the bezel nearly touches.
- Problems:
  - The panel is 29° off axis. Its right edge is 401 px tall against 515 px on the left (a 22 % keystone), which squeezes a talking head.
  - On the graded JPEG the vignette makes the panel fall from L 123 at its centre to 83 at its top-left. Composite onto the raw PNG and grade afterwards, or the insert will sit unvignetted.
  - The 1-2 px edge pixels already mix the light-grey panel. A dark testimony frame pinned to the polygon will show a faint light rim, so a rendered coverage matte is needed.
  - Glare: none, and that is the realism problem. Lit by a lamp 29° off axis with blinds behind, a real panel would carry a faint reflection. Without a glass pass the insert will look pasted on.
  - Darkness: the panel is a near-white page (emission 0.61 on (0.68, 0.75, 0.86)), yet it throws no visible light on the bezel, sill or arm (the ring just outside the bezel is L 17). Hearing footage averages far darker than a white page, so plate and insert will not agree on how much light the screen gives.
  - Depth of field: at f/5.6 focused at 0.836 m it runs about 0.78-0.90 m, while the panel spans 0.72-0.96 m. The near-left and far-right ends of the bezel are about 1-2 px soft, while a pinned insert will be uniformly sharp. Stop down to f/8, or defocus the insert's ends in the comp.

Does it still read as Tim's warm lamplit desk? No: it reads as one more of the film's cold rooms.

Stage, for scoring:
- `desk`, `letters` and `window` are the r2 frames, unchanged. The code already holds r2's camera and trim fixes (window lens 30 and exposure -1.3, letters at x -0.20 and lens 120, desk loc y 0.23), but the finals were not re-rendered.
- So the measured faults stand: window 21 % warm, desk 31.6 % below 8/255 with the claw hand, letters 23.5 % below 8 with the black right band.

## fixes

- **priority:** 1
  
  **camera:** monitor
  
  #### problem
  
  The cutaway shows no desk, none of Tim's things, and no lamp light. The monitor seems to stand on the window stool. The laptop lid is a dark foreground slab, the lamp arm is tangent to the right bezel, and the shade is cut at the top-right edge. The panel is 29° off axis, a 22 % keystone that squeezes a face.
  
  #### fix
  
  Reframe nearly frontally from behind the chair's left side and include the desk and the lamp:
  - CAMERAS['monitor'] = dict(loc=(0.42, 0.95, 1.40), aim=(0.42, -0.12, 1.03), lens=30, focus='fx_monitor', fstop=8.0, beat='ch09', exposure=-1.0, cast=False). With the chair empty the desk pen shows on the pad, and no soft near figure tears in 2.5D parallax moves.
  - By exact projection (the same maths reproduces the current corners file to 0.1 px), on 1280x720:
    - panel TL (268, 102), TR (675, 88), BR (673, 298), BL (294, 340), 17.7° off axis instead of 29°;
    - housing top at y 76-90;
    - lamp shade whole at about x 850-960, y 150-305 (back of the shade, no bare bulb: the camera is 72° off the reflector axis);
    - lamp base at (792, 565), the monitor foot's front at (533, 592), and the lamp's pool on the oak entering at about (948-1029, 643-704).
  - At an 8 % push about the frame centre the housing top stays 53 px from the edge.
  - Before rendering, verify with sk.screen_frame_metadata and world_to_camera_view on 'lamp_bulb', 'monitor foot' and the pad.
  - Accept when:
    - the monitor's foot meets visible wood with a contact shadow;
    - the lamp shade is whole and at least 60 px from every edge;
    - the housing is at least 60 px from every edge;
    - no object crosses within 30 px of the bezel.
- **priority:** 2
  
  **camera:** monitor
  
  #### problem
  
  The laptop stands directly between Tim's side of the desk and the monitor. Its lid hides the monitor's post and foot here, and it would block any frontal view of the panel: the line from the proposed camera to the panel passes x about 0.47 at y 0.10, where LAPTOP sits. Two screens 0.29 m apart also split the beat.
  
  #### fix
  
  Make the monitor Tim's one screen:
  - Remove st.group('laptop', st.laptop()) from build() (and its light 'laptop_screen_light'), and update the docstring and its TRIMS entries. This also removes r2's cool spill on his face and the bright lid edge behind his head in `window`.
  - If the lead wants a laptop kept, close it: lid shut, about 25 mm thick. Lay it at about (0.62, 0.18, TOP), turned 0°, clear of every camera-to-panel line. Check with a ray cast from each camera to the four panel corners that nothing hits before monitor_screen.
- **priority:** 3
  
  **camera:** monitor
  
  #### problem
  
  Graded, 6.4 % of lit pixels outside the panel are warm (29 % raw). room_fill runs at x8.0 in the default blue (0.6, 0.72, 1.0), because room_fill_colour has no 'monitor' key. The slat exclusion applies only to 'window', and laptop_screen_light is 0.18. The panel carries 76 % of the frame's light.
  
  #### fix
  
  In apply_camera:
  - Add 'monitor': (0.80, 0.75, 0.67) to room_fill_colour.
  - Change the receiver_collection test to `name in ('window', 'monitor')` so the slats leave room_fill and night_glow.
  - TRIMS['monitor'] = {'room_fill': 3.0, 'night_glow': 1.0, 'lamp_spill': 3.5, 'lamp_spot': 2.0, 'laptop_screen_light': 0.0}.
  - Accept on the graded frame:
    - at least 45 % of pixels with L > 40 outside the panel are warm (R-B > 10);
    - the lamp's shade rim and the oak beside its base are the warmest large areas;
    - the blinds' mean is below the lit oak's;
    - fewer than 12 % of pixels are below 8/255.
- **priority:** 4
  
  **camera:** monitor
  
  #### problem
  
  The plate has no glass and no coverage matte. A pinned insert will look pasted on, with no reflection and a faint light rim in the 1-2 px anti-aliased edge. On the graded JPEG the vignette makes the panel fall from L 123 at its centre to 83 at its top-left.
  
  #### fix
  
  Publish two extra passes beside monitor.png from the same camera, samples and pixel filter:
  - monitor.matte.png: every material overridden to black emission, monitor_screen to white emission 1.0; view transform 'Standard', exposure 0, no denoise, no grade. This gives an anti-aliased coverage matte.
  - monitor.glass.png: monitor_screen's material swapped for mt.screen('monitor glass', (0, 0, 0), 0.0, 0.43, 0.43*9/16), a black glossy face (roughness 0.12, Specular IOR Level 0.35). Its panel pixels then hold only the lamp and blind reflections, to add over the insert.
  - Name both in monitor.corners.json, with a note that the composite goes onto the raw PNG and the A-fixed grade (regrade_frames.sh) is applied after.
- **priority:** 5
  
  **camera:** monitor
  
  #### problem
  
  The panel is a near-white page (emission 0.61 on (0.68, 0.75, 0.86), emission_sampling NONE) that lights nothing. The ring just outside the bezel is L 17, and the sill and lamp arm show no screen light. Hearing footage averages far darker, so plate and insert will disagree on the screen's light.
  
  #### fix
  
  In tim_desk_set.monitor():
  - Set MONITOR_EMISSION to about 0.30 and the panel colour to a neutral (0.78, 0.80, 0.84), so the plate matches an average testimony frame.
  - Add an area light 'monitor_spill' at the panel centre plus 0.03 m along its normal (-0.375, 0.927, 0): size (0.43, 0.242), colour (0.78, 0.84, 1.0), about 2 W, spread 120, aimed along the normal. Register it in st.LIGHTS so TRIMS can zero it in desk, window and letters, where the panel idles at 0.035.
  - Accept when the oak in front of the foot reads graded L 25-40 with a cool-neutral cast, the post's front shows a soft sheen, and the lamp's warm pool still dominates.
- **priority:** 6
  
  **camera:** desk
  
  #### problem
  
  The published desk, window and letters frames predate the monitor (05:18 and 05:42, against the 12:27 monitor plate) and do not show r2's fixes, which the code already holds. No angle establishes the monitor. By projection it lands as a dark slab cut by the left edge of `desk` (about x -51..89, y 135-752) and beside Tim's head in `window` (about x 508-748, y 220-390 of 1920).
  
  #### fix
  
  After fixes 2-5, re-render desk, window and letters as finals at HEAD (1280x720, or 1920x1080 for window, 64 spp) and republish them, with the monitor idle at 0.035.
  - In `desk`: if the monitor sits cut at the left edge, either keep it wholly out (pan the aim about 0.04 m toward -X and re-check the lamp head stays whole) or let it read whole. Do not leave a sliver.
  - In `window`: check that his head clears the monitor's bezel by at least 40 px, and re-measure r2's acceptance numbers: at least 55 % of lit pixels warm, and the pool's mean at least 1.4 times the blinds'.
- **priority:** 7
  
  **camera:** monitor
  
  #### problem
  
  The bezel's silhouette is weak. On the graded frame the left bezel is L 4-9 against the wall at 14-15, and the right bezel (10-12) merges into the lamp arm (5-19).
  
  #### fix
  
  The reframe in fix 1 puts the blinds and the lit lamp behind more of the housing. Additionally:
  - In monitor(), raise the 'monitor charcoal housing' roughness from 0.46 to 0.32 and bevel its outer edges at 0.004, so the housing rims catch the lamp and the spill.
  - Accept when every bezel edge differs from what lies behind it by at least 12 graded levels along at least 80 % of its length.
