# Fix two motion graphics

*Helper report, 2026-12-23 00:26 UTC*

**Both faults are fixed, and all your later orders are done. v2-04-08 and v2-04-09 are already in your film of 03:23:57, where I looked at them.**

R = /home/user/cines-engine/claude-youtube/521-days-missing
G = $WORK/agents/graphics

## The two faults
- **v2-03-06:** the phone is now opaque black glass once its light goes out, in its coral case. Changed: `gfx3/shaders/deep_view.glsl`, `gfx3/shots_water.py` `make()`.
- **v2-04-08 to v2-04-09:** the dive now starts as the next frame of the storm (same world, camera, speed and light), and the dive into 9:44 is kept. Changed: `gfx3/shots_page.py` `storm_world()`, `Moved`, `joined()`, `minute_dive()`.

## Clips in R/out/gfx3 (all 1920x1080, 24 fps, frame counts kept)
| Clip | Time | Frames | What changed |
|---|---|---|---|
| v2-03-03 | 02:48 | 103 | one town light in pale gold |
| v2-03-04 | 03:03 | 119 | OREGON lies on the land; stain in the lake gone |
| v2-03-06 | 02:21 | 57 (film uses 49, from frame 8) | black glass, coral case |
| v2-04-03b | 02:26 | 96 | orange window grows, the others dim |
| v2-04-08 | 03:22 | 112 | one move with 04-09; names only the state; word spaces |
| v2-04-09 | 03:22 | 106 | continues the storm; word spaces |
| v2-06-05, v2-06-06, v2-09-05 | 02:48, 02:48, 02:36 | 90, 137, 80 | word spaces |
| v2-07-11 | 03:14 | 128 | prints without the figure; dots on the string gone; fine edge on the agents' sheet |

v2-09-01 (03:15, 127 frames) is your render. Its last headline is right.

**Headlines:** every page shot in the cut is clean. v2-04-03b, v2-04-07, v2-06-06b, v2-09-02 and v2-09-04 show no article at all.

## If a shot is rendered again
- **v2-04-03b, v2-03-03:** `render.py` gives only the plain clip. Run `gfx3/layers.py SHOT PLAIN.mp4 OUT.mp4` on it afterwards.
- **v2-07-11:** run `gfx3/glass.py IN.mp4 OUT.mp4`, then blend back to the plain clip in frames 52–73. The weight of the plain clip is `ss(52,57,n)*(1-ss(66,73,n))`. I did that blend by hand; it is not in the file.
- **Page shots:** a new render gets the right word spaces by itself (`respace` in `shots_page.py`). Do not run `gfx3/respace_clip.py` on it as well.
- **v2-04-08 and v2-04-09** must keep the same entry in `design/edit/tones.json`.
- **Sub values:**
  - 04-08: 6 for frames 0–35, then 4
  - 04-09: 3 for frames 0–33, the rest is the old clip
  - 03-06: 9
  - 03-04: 5
  - 06-05, 09-05: 6
  - 07-11, 09-01: 4

Also changed in gfx3: `render.py` (weight from `GFX_AG`), `shots_lines.py`, `shots_map.py`, `terrain.py`, `shaders/lines_rooms.glsl`, `shaders/land.glsl`. New: `layers.py`, `respace_clip.py`, `glass.py`. I also took the lines v2-07-11 and v2-04-09 out of `col/hold_shots`. Nothing is committed.

## Pictures and old versions
- **Before and after:** G/fixes.jpg (15 pairs). There is none for v2-09-01, because its old text named the place more exactly.
- **Fallback clips:** G/old/v2-07-11_0203.mp4, G/old/v2-04-08_0134.mp4, G/old/v2-04-09_0217.mp4. Delete them when you no longer want them. The code from before my changes is in G/old too.

## Checked
- **Counts:** the filmed frame counts match the edit list for all my clips.
- **Stills:** I looked at filmed stills of every clip. Inside the 03:23:57 film I looked only at v2-04-08, v2-04-09 and v2-09-01.
- **Not checked:** I judged stills and numbers only. I have not watched anything as running video or with sound.

## Still open (all small)
- **v2-07-11, frames 55–66:** two soft glows remain where the string goes through the glass.
- **v2-04-08:** the small, dim pages at the left and right edge still have the narrow word spaces.
- **v2-03-06:** in the fast part the bright ripple lines split into fine parallel lines, which I saw only in full-size stills. The two faint arcs on the screen in filmed frames 32–33 are reflections, not see-through glass.
- **`gfx/data/articles.json`:** `sources.C.title_words` still holds the old wording that names the part of the state. It is not shown anywhere.
- **Film line:** its log still ends with "STOP: little disk" (1.7 GB free at 03:25). I did not restart it.

A safety check blocked one of my clean-up commands because its path came from a variable. I then deleted only my own test files, by full path. No program of mine is running, and nothing here came from memory.
