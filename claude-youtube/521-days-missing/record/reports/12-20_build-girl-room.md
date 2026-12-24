# build:girl_room

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** wide
  
  **beat:** 02-06, 02-07, 04-12
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_wide.png
- **name:** cable
  
  **beat:** 02-08
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_cable_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_cable.png
- **name:** backpack
  
  **beat:** 02-09
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_backpack_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_backpack.png
- **name:** doorway
  
  **beat:** 02-20
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_doorway_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_doorway.png
- **name:** window
  
  **beat:** 02-07 (added insert)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/final_window.png

## changes

All five cameras have final frames at 1280x720, 64 spp, raw and graded. All 16 renders are used. There is no corners file, because no camera frames a screen or a page. The report is at scenes/agent_loop/reports/girl_room.json. I changed three files: girl_room.py, girl_room_set.py and girl_room_props.py.

(1) Cameras. I re-framed backpack, cable, doorway and window using ray-cast maps of what each part of the frame sees, without rendering.
- Backpack: the old camera saw only the side of the comforter. The new one is low beside the bed, with the bag against the chair and the jacket above it.
- Cable: it now looks straight down the desk.
- Window: the insert is tighter.

(2) Doorway: the hall light on the floor.
- The hall ceiling light is moved to (2.5, -1.0), and the camera stands in front of it.
- Two spots sit at the fitting's own position. They are light-linked: one lights only the floor (1000 W), the other only the foot of the bed (300 W). Both are lit only for this camera.
- The result is a band of light on the oak floor running in to the bed's foot. Its left edge is the shadow of the door frame.
- The fitting itself and the hall fill are dimmed for this camera (x0.08 and x0.15), so the door's face is no longer a bright slab.
- Measured brightness in the raw frame: floor band 69 against 3 for unlit floor; door face 40; foot of the bed 103.

(3) Window view.
- The far ridge in the backdrop is lowered, so the lower pane shows the pale horizon.
- The neighbour's house is moved off the centre of the pane (x 10 to 18). Before, the pane read black, with the room reflected in it.

(4) Backpack. A small dusk-coloured area light (7 W) is lit only for this camera, so the bag reads. A new per-camera hook, CAM_LIGHTS (watts per camera, dark elsewhere), sits beside TRIMS.

(5) Jacket. The cloth simulation blew up into spikes and is gone. The jacket is now shaped directly from its flat pattern:
- an open zip with two metal tapes;
- fronts that part toward the hem;
- a gathered rib hem with a soft blouse above it;
- sides that roll back round the chair posts;
- deeper folds.
The worst stretch of any edge against the pattern is 1.54x.

(6) Closet. The rails of the folding doors overlapped the uprights. Once the wide's fill reached the closet, those overlaps rendered as black squares at every joint. The rails now stop at the uprights.

(7) Wide. The ceiling fill is raised x1.7 so the closet reads. The hall light is trimmed x0.6 so the foot of the bed is no longer the brightest part of the frame.

What I did not check:
- No people are in this stage (none were called for).
- Nothing was rendered above 1280x720 or 64 spp, and there are no camera moves.
- The cable, backpack and window finals were rendered before the last fixes (closet rails, the split floor and bed lights, the trims). By the ray maps and the light setup those fixes do not reach these frames, but they were not re-rendered.
- The zip tapes were seen only in rough grey ray-cast images, never in a close render.

Scratch tools, not deliverables:
- $WORK/girl_room_check.py: ray-cast framing maps, with marks for which floor the hall light reaches.
- $WORK/girl_room_clay.py: rough grey ray-cast images of each camera and of the hall light alone.

Previews kept (3): p2_backpack, p2_doorway, p2_window. Nothing was committed. No other agent's files were touched.

## weaknesses

- Window insert: the glass reflects the lit hall doorway behind the camera as a pale rectangle in the left half of the lower pane. The neighbour's roof shows as a large dark trapezoid at the pane's right. The render budget was spent, so neither is fixed. Next run: trim hall_light for the window camera or close the door for it, and move the neighbour to x 16 or more, or lower its roof.
- Jacket: shaped, not simulated. From the low backpack camera it reads as dark hanging cloth with a parted zip and a hem band, but mostly as a silhouette. It has no hood, pockets or seams, and the sleeves are flat strips of the pattern, not tubes.
- Doorway light is a lighting cheat. The floor band and the bed's foot are lit by two light-linked spots that light nothing else, and the fitting itself is dimmed to 0.08, so the door's hall face is darker than a real fitting that close would leave it. The haze does not receive the band, so there is no visible shaft of light.
- Cable close-up: the desk veneer's grain shows as strong horizontal bands.
- Wide: the closet is lifted by a general fill trim, not by a light with a visible source. The foreground bed foot is dark and soft.
- Backpack frame: dark overall (exposure -1.2). The chair seat and the jacket form one dark mass across the upper left third.
- The cable, backpack and window finals predate the last three code changes (closet rails, split floor and bed lights, doorway and wide trims). The changes should not reach those frames, but they were not re-rendered.

## helper_issues

- Render lock: each round waited 24 to 60+ minutes in a queue of about ten stage agents behind the one machine-wide lock. A job wrapped in `timeout` is killed while it is still waiting for the lock. Long jobs must run in the background with no timeout.
- Early in the run, free disk on / fell to 9 MB (below the brief's 1 GB stop) because of other jobs, which blocked rendering until it recovered. It ends at 9.7 GB free.
- The bpy venv has no PIL; ffmpeg was used for crops and brightness checks.
- The earlier run's cloth-simulated jacket exploded into spikes when dropped onto the chair rail. Settling a pre-draped sheet snagged on the thin spindles. Thin chair parts are a poor surface to simulate cloth against.
