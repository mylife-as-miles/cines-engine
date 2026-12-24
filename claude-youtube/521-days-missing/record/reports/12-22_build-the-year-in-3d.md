# Build the year in 3D

*Helper report, 2026-12-22 07:59 UTC*

1. Neither clip is finished yet. Both render unattended in one line (setsid nohup, resumable, PID 20242). v2-04-03b started 19:52:37 UTC (12 of 96 frames by 19:56, 10 s a frame). v2-09-02 starts by itself right after it, I expect between 20:12 and 20:35, so perhaps later than your 20:15. Both should be done between about 20:55 and 22:15, depending on load.
2. Log: `$WORK/win/both.log` (lines START, DONE, INCOMPLETE, HELD, BOTH ENDED). If it stops, run `setsid nohup bash $WORK/win/both.sh >> <log> 2>&1 &` and it goes on after the last whole piece.
3. A clip gets its final name only if frame count, 24 fps and the black-block check pass. Otherwise it stays as `.part_<shot>.mp4` and the log says why.
4. `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/v2-04-03b.mp4`: 0.0 s her lit window; 0.5 first lamps above her roof; 1.1–1.5 the whole house, neighbours sliding past; 1.9–2.3 down her street, her lamp now orange; 2.5–4.0 about 2,100 lit windows from edge to edge, hers the one orange spark just right of the middle.
5. `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/v2-09-02.mp4`: 0 s low lamps, no snow, her window dark but not singled out; 1.36 the first window turns cold; about 9 at 3 s, 37 at 4 s, 112 at 5 s, 227 at 6 s; from 4.5 the camera goes in; 7.2 one dark house lights up orange; from 8.7 close and practically still (fully at rest at 9.0), cold windows soft around it.
6. Changed since your stills: her spark is the signal's deep orange (it had burnt out to pale pink) and the only orange; windows in one house now differ; the seam round the close picture at 0.2–0.4 s is gone; the last second is a little brighter.
7. Until the log says BOTH ENDED, please leave `gfx3/gl.py`, `gfx3/shots_windows.py`, `gfx3/shaders/windows.glsl` and `out/stages/window_tiles/` alone. An edit makes a resumed render start that clip again.
8. Not done: I have seen only stills and the first 12 final frames, not either clip in motion, so please watch both before joining. Sound is yours.
9. Weaker than briefed: 7 photographed windows instead of 29 (fronts, curtains and rooms are mixed to hide it). v2-09-02 is darker than your mean of 35 until about 8 s (28–34), then 38–39.
10. I committed nothing; the latest `gfx3/shots_windows.py` and `gfx3/shaders/windows.glsl` are uncommitted.
