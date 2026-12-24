# build:desert_road

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** night_away
  
  **beat:** ch02 02.08 'the vehicle continued toward Oregon' (TIME=night): low on the centre line, the tail lamps small in the dark
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_night_away_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_night_away.png
  
  **variant:** PREVIEW ONLY (960x540, from 18 Dec): final_night_away.png not rendered, disk full
- **name:** day_response
  
  #### beat
  
  ch01 01.05 flash-forward / ch08 08.09 'that afternoon, officers went to Huntington' (TIME=afternoon): two patrol cars from behind, heading for the horizon
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_day_response_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_day_response.png
  
  **variant:** PREVIEW ONLY (960x540, from 18 Dec): final_day_response.png not rendered, disk full
- **name:** day_side
  
  **beat:** ch08 08.09 / ch09 09.01 (TIME=afternoon): long lens across the sagebrush, the cars passing behind the fence
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_day_side_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_day_side.png
  
  **variant:** PREVIEW ONLY (960x540, from 18 Dec): final_day_side.png not rendered, disk full
- **name:** stop
  
  #### beat
  
  ch09 09.03 the separate traffic stop (TIME=stop): the two vehicles on the shoulder from across the road, small in a wide frame
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_stop_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_stop.png
  
  **variant:** PREVIEW ONLY (960x540, from 18 Dec): final_stop.png not rendered, disk full
- **name:** stop_bar
  
  **beat:** ch09 09.03 (TIME=stop): close on the patrol car's light bar and windscreen, no one visible
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_stop_bar_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/p1_stop_bar.png
  
  **variant:** PREVIEW ONLY (960x540, from 18 Dec): final_stop_bar.png not rendered, disk full

## changes

BLOCKED: no renders and no code changes this run. The root volume was full. df -h / showed 524 MB free at the start, 147 MB while an unrelated `git fetch` unpacked, then 0 MB (a Bash call failed with 'Disk full'), and it settled at about 9 MB once the fetch ended. The brief says to stop rendering under 1 GB free, so none of the 16 renders were used and no final_<cam>.png exists. I also did not edit the existing modules: a write that fails on a full disk could cut a module short, so this run made no code changes. The stage as it stands, from the 18 December run: /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/desert_road.py, plus desert_road_set.py (road, fence, delineators, pole line, hills, sage), desert_road_cars.py (generic vehicles, lamps, light bar) and desert_road_mats.py. It is complete: all five cameras are framed, TIME=night|afternoon|stop works, there are no people, and no amber. The five 960x540 previews were rendered after the last code edit, so they show the current code. I reviewed them and wrote fixes for the next run into the report /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/desert_road.json (written; it is a few KB). To finish the stage, free space so df shows over 1 GB, apply the fixes below, then run one build that renders all five finals: `shoot.py -- desert_road all out/stages/desert_road/final.png --res 1280x720 --spp 64`, checking first how shoot.py names multi-camera outputs. I did not delete the 10 preview files, about 8 MB, which is more previews than the brief's three. They are the only frames of this stage, and deleting them would not fix the full disk. The lead can remove them once finals exist.

## weaknesses

- No final frames exist: every path given is a 960x540, 24-sample preview from 18 December, not a 1280x720, 64-sample final.
- night_away: the beam_haze volume box shows as a hard-edged lit rectangle at the vanishing point. The two tail lamps do not read as two small points: the car reads as a dark shape on a light patch. The centre line reads as a solid dark stripe, not a faded painted dash. The ground beside the road looks pale like snow, not high desert. The sky is a flat dark navy with no moonlit gradient.
- day_side: the sagebrush reads as bare, leafless twiggy shrubs. The leaf clumps in desert_road_set.sage_mesh are too sparse and thin to show at 80 m. The near hill band (hills_a) is a flat, hard saw-tooth cut-out that looks like a toy. The two patrol cars are identical side-on copies, and the fence posts barely pass in front of them, so the 'behind fence posts' beat is weak.
- stop: the same bare-shrub foreground. A dark flat slab sits in the brush at the left of the frame (around x 230, y 410 in the preview) and has not been identified. Otherwise the wide works: vehicles small, big sky, low behind the far fence.
- stop_bar: the patrol car body reads as a plain box this close, and the windscreen is a flat dark plane with no sky or light-bar reflections, which this camera is meant to show. The light bar itself (white and blue LED modules, no red or amber) reads well.
- day_response: the composition and overcast light work, but the cars are boxy and simple. The near car's tall body reads almost like a van.
- Not checked this run: the stop_bar windscreen corners (frame_metadata returns None; no camera frames a screen for graphics, so no corners file is needed), whether the module still builds with the current Blender env (the scratchpad bpyenv could not be listed on the full disk), and the 'no legible text' rule at final resolution.

## helper_issues

- The root filesystem is full (about 9 MB free, 100% used). The scratchpad volume that holds bpyenv and the render lock is the same disk, so every agent's renders and file writes will fail until space is freed. An unrelated `git fetch` of the cines-engine repo ran at session start (19:07) and used the last ~500 MB. I deleted nothing I did not create.
- shoot.py and the setkit helpers were not exercised this run, so I have no helper problems to report.
