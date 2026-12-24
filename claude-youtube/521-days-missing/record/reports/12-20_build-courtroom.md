# build:courtroom

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  ch10 10-03 / 10-13 (+ story type NOVEMBER 7, 2026); also cut into ch03 03-10 and ch08 08-16. The empty courtroom from the back of the gallery.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_wide.png
  
  **variant:** From the left side aisle behind the last row, z 1.4, 26 mm, f/8, exposure -1.0
- **name:** bench
  
  **beat:** ch10 10-05 (+ legal step NOV 4 - FIRST APPEARANCE); fallback for 10-04. The judge's bench and empty chair, shot low.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_bench_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_bench.png
  
  **variant:** From the well's left, below the bench cap, 45 mm, f/4, exposure -1.5
- **name:** table
  
  **beat:** ch10 10-11. The empty defence table and chair, the bench soft beyond.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_table_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/courtroom/final_table.png
  
  **variant:** From the aisle just behind the bar, 50 mm, f/1.8, exposure -1.5

## changes

The courtroom stage is finished: three final frames, each at 1280x720 / 64 spp with the graded copy shoot.py writes beside it. I used 5 of the 16 renders: three previews, one final pass of all three cameras, and a second final pass of wide and table. Nothing was committed or pushed.

Files I wrote:
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/courtroom.py
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/courtroom_set.py
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/courtroom_mats.py
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/courtroom.json

What changed from the last film's courtroom (I only read it, never edited it):
- **Removed:** the dock, the three-judge bench, the counsel desks facing each other, and the blank emblem field.
- **Added:** these make it read as a US federal district courtroom.
  - One judge's bench on a dais, with plain boarding behind it.
  - A witness box and a twelve-seat jury box.
  - Two counsel tables facing the bench, and a lectern.
  - A closed bar with gates, and four rows of gallery pews.
- **Kept out:** there is no seal, flag, text or person, and no amber or red.

Lighting:
- **Main light:** a low, cold November sun (elevation 17°, azimuth 20°) comes in only through three steel-framed windows on the right wall. The roller shades are part-lowered and there is an emission sky outside.
- **Supporting light:** a sky fill behind each window, four recessed downlights over the bench (the rest are off), a washer on the back wall, and thin haze.
- **The look:** the shadows of the window bars cross the well, the bench front and the back wall.
- **Extra gallery window:** a fourth window over the gallery, out of frame with its shade fully down, keeps the pews and left wall from going black in the wide.

Fixes I made after checking the previews and the blockout (projection and sun-hit checks, no renders):
- **Wood:** the walnut was darkened to (0.07, 0.053, 0.04). The grain is stronger (contrast 0.5, 11 mm rings) and has a satin coat, so it reads as wood rather than pale laminate.
- **Exposure:** base -1.5, wide -1.0. No graded final has clipped pixels (graded means: wide 28.7, bench 38.3, table 36.5).
- **Lectern:** moved off the table camera's line to the judge's chair.
- **Table fronts:** the boards now face the bench.
- **Defence folders:** moved to the far end of the defence table. They still show in the wide, and a pale sliver of them no longer gets cut by the table frame's left edge.
- **Leftover comment:** removed a mention of the old dock from courtroom_mats.py.

Previews kept: p3_wide_graded.png, p3_bench_graded.png and p3_table_graded.png. There are no .blend or EXR files.

Memory: I read only the index, and nothing in it bears on this stage.

## weaknesses

- The judge's, counsel, jury and clerk chairs are all scaled copies of the same office chair from the prop library. Close up in the bench camera, the judge's chair reads as an ordinary high-back office chair, not a judge's chair.
- The grade desaturates the walnut to a cool grey, so the woodwork reads as grey wood rather than brown. The grain shows on the bench front and the table top, but it is faint at a distance.
- The downlight cones in the haze over the bench look slightly theatrical in the wide.
- The lectern sits right of the aisle, off-centre, so it does not block the table camera's view of the judge's chair. A real courtroom would centre it.
- In the wide, the left wall's pilaster makes a dark band over the left 9% of the frame.
- The upper left of the table frame is a large dark area (the back wall in shadow). It is moody but empty.
- final_bench was rendered before the defence folders moved. The folders sit behind that camera, so the frame still matches the code.
- There is no corners file, because this stage has no screen or page to composite.

## helper_issues

- At the start of the run the disk had 9.7 MB free, under the brief's 1 GB stop line, so I did not render until it was back to 12-13 GB. I deleted nothing belonging to anyone else. It was down to 9.6 GB free at the end.
- The queue for the render lock was 10-13 shoot.py jobs deep. Preview 3 waited 2316 s for the lock and the two final passes waited 3323 s and 4979 s, against about 90-500 s of actual rendering each. The lock is a plain flock, so the queue is not first-come, first-served.
- During one of my wait commands (sleep/cat/ps/df only), the agent proxy reported a blocked outbound connection to an unfamiliar host. It did not come from anything I ran. It may be worth checking which process in the session made it.
- Paid generation tools (vidIQ, Higgsfield, Tripo, ElevenLabs and others) appeared in the session partway through. I did not use any of them, per the brief.
