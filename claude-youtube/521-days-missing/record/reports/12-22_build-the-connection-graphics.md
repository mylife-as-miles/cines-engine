# Build the connection graphics

*Helper report, 2026-12-22 07:59 UTC*

v2-07-11 and the monitor picture for v2-06-01 are finished, and all my line shots are now in out/gfx3. One file still needs your commit: `/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/shots_lines.py`. It changed again after your commit b8f1547 (+25 lines, see the cut below). My other files are already in that commit.

**Finished clips**
- `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/v2-07-11.mp4`: 128 frames, 1920x1080
- `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/v2-06-01_panel.mp4`: 134 frames, 960x540, unchanged from the sheet you approved. The orange bubble is in place at 3.50 s and the green one at 4.26 s. Mean brightness is 82–86.
- `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/v2-05-13.mp4` is the patched version. 05-05, 05-08 and 07-02 are unchanged.
- The sheet `/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/s_v2-07-11.png` now comes from the real clip.

**Cut from 07-10 to 07-11**
- **What was off:** her head and shoe were 3–4 px out, and the light edge on her hair was missing, because she is a flat cut-out in my shot. Room and body matched to about a pixel.
- **Fix:** the first frame of 07-11 is now the next frame of 07-10, drawn by the edit's own camera (`dolly.py` as of 14:51). Head and shoe are now within 0.3 px. The rest differs only by the move's own drift, at most 1.3 px.
- **If you change the move, plate or length of 07-10,** 07-11 needs a new render. Its first frame then follows by itself. The camera start after it does not: that is the constant `STOP` in `shots_lines.py`, set by hand.

**Also changed in 07-11:** in the first quarter second the tip of her line looked cut off in the motion blur. It now fades out. I restarted the render for this.

**Checks**
- `gfx3/events/v2-07-11.json` stays as it is. I recomputed all five event files from the final code and they are identical.
- There are still three flashes, about 0.4 s apart, with the same flash settings as on the approved sheet.
- I checked both clips as strips of frames, not as running playback with sound.

**Small weak points, visible only when stepping through frames**
- 07-11 at 2.54 s: two prints pass through each other for one frame, in the fastest part of the move.
- 07-11 at 3.17–3.29 s: a fine dotted texture on the upper rim of the third glass.
- 07-02 at about 1.05 s: a small rough knot, about 20 px, on a fading teal arc.

None of my renders are running and my large leftovers are deleted. The disk has 2.4 GB free, which is below your 3 GB limit.
