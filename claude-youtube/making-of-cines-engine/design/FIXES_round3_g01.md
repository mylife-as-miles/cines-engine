# Fixes, round 3: chapter G01 "A game trailer in code" (fixer g01)

Files changed: `film/seq/G01_game.js`, `film/mk_f.js` (only G01 calls MKF) and `tools/media/f.sh`. Nothing committed.

## The clock

- All times below are global seconds on the current clock.
- Commit f0356321 added 12.8 s to C15, so G01 now runs 1006.295 to 1099.798 (93.50 s, 24 shots). The review's times (G01 from 993.50) are 12.8 s earlier.
- Every time in the file is a word anchor (`W()`, `Wend()`), so the shift needed no hand edits.
- One anchor is new: `shot` (W('shot inside'), 1014.67), for the camera on its hook.
- `node tools/inserts.js` was run after the edits. G01 has two clips, both `audio: false`, so Crownfall's music still never plays:
  - `f_title_v`: 1009.895 to 1011.815, srcIn 1.2.
  - `f_firstborn_v`: 1038.935 to 1043.365, srcIn 0.2.
- No clip with sound was moved. `audio/vo/` was not touched.

## What was checked

- Working frames are in `out/fix3/g01/`. I looked at each at full size:
  - `v_*.png`, `w_*.png` and `m_*.png`;
  - the joins `j_in.png` and `j_out.png`.
- I also looked at a 480 px wide copy of each changed shot: `p480_*.png`, stacked in `phone_a.png` and `phone_b.png`.
- The strip is `out/fix3/g01/strip_G01.jpg` (one frame a second, 95 frames). It has no placeholders and no G01 warnings.
  - The run prints five `missing media c_*` lines and one ERR_FILE_NOT_FOUND. They name C15's media (c_k05sting, c_cuea, c_pa_l15 and others).
  - Another fixer's uncommitted `tools/media/c.sh` adds those media but has not made them yet. They are not G01's.
- All G01 media is present in `out/media/f/`.
- Margins: every picture and text box is 60 px or more from the frame edge at the end of each push. I measured this on the render shot, where two pictures were pulled in by 16 to 20 px.

## Review r2_b01_g01

### G01-1 (high): "shot inside the game" showed a drawn title over a grey box (now 1014.0 to 1016.9): confirmed, fixed
- **Fix:** the main picture is now a monitor with a game window drawn in code, in the kit's flat style (`MKF.gameScene`):
  - a castle on a hill at dusk, a low moon, trees, a health bar and a minimap;
  - the scene pans slowly, so the game is running.
- On "shot", a small film camera (`MKF.movieCam`) is lowered into the window on a cable and hook (`MKF.hook`). It swings and settles, and its record light blinks.
- On "inside", the film's own title layer arrives as an inset over the window's lower right corner, under the chip "its title layer":
  - four frames of the Ealdholt opening's `tools/title.html`, HOUSE EALDHOLT building to the full title;
  - "drawn in code" is dropped from the chip.
- The counters (900 frames, 30 fps, 30 s) stay.
- The shot opens with an iris from the game window of the shot before. It is the chapter's only iris.
- **Rules:** nothing in the shot is Crownfall's village or any private picture. The game window is drawn, and the inset is the title layer, which needs no game file (research/06 §2.7).
- **Checked:** 1014.0 to 1016.9 at 0.2 s steps around "shot" and "inside", and at 480 px.

### G01-2 (medium): the hero on the ruler, the thread through him (now 1062.25 to 1066.3): confirmed, fixed
- **Fix:**
  - The hero stands on the floor to the right of the ruler: `{ x: 1745, y: 1044, s: 0.5 }`. He points from "beat" and looks up to the picture on "line".
  - The ruler is 1440 wide, so his hand clears it.
  - The s1.js to s7.js tabs come in at `T.file`, and the s4.js code at `T.file + 0.75`, so the frame is full from the start.
  - The thread ends at the picture's left edge (1412, 430) and no longer crosses him.
- **Checked:** 1062.3, 1063.3, 1065.8.

### G01-3 (medium) and G01-8 (low): the card over the building; two chapters open on the same building: confirmed, superseded by the whole-film fix
- The review offered a smaller card or a later start on the doors.
- The coordinator's whole-film finding goes further: G01 must not open on B01's building at all.
- **Fix:** see "Own opening" below. The building, its sign, its doors and the sky tilt are gone from G01 (the `BS`/`BX`/`DOOR` code is removed).
- The door and whoosh sounds are replaced by a shutter on "films" (the viewfinder closing) and a click on "shot" (the camera starting).

### G01-4 (medium): terminal text too small on a phone: confirmed, fixed
Every terminal is now `px: 44` with the row the voice is on lit. The terminal titles moved out of the title bar into 48 px chips above.

| Shot | Terminal | Lit row and chip |
|---|---|---|
| Hook | 80,652, 1480×330 | `--step 5` lit; chip "a quick look first: every fifth frame". The sheet command is split by hand so `--cols 8 --w 320` wraps cleanly. |
| Launch flags | 80,692, 790×300 | `--use-angle=swiftshader` lit; chip "launch flags" |
| Kokoro | 80,164 | `--voice bm_lewis --speed 1.1 --set working` lit |
| ElevenLabs | 80,160 | the `<voice_id>` command lit |
| Render | 80,150, 1360×360 | the `export.js … --workers 4` row lit |

- The phone copies read: the lit row, the chips and every number.

### G01-5 (low): a jump from the title clip to the title still (now 1011.8): confirmed, fixed
- **Fix:**
  - The clip now starts 1.2 s in (srcIn 1.2), so it plays film time 229.2 to 231.1 and ends on the whole title.
  - The next shot opens on `f_title_hold`, a still of the film at 231.1 s: the clip's last frame.
  - `f_title_in` (229.2 s) is the frame drawn under the clip's start.
- Both stills are made in `tools/media/f.sh`.

### G01-6 (low): "THE MAP, IN INK", traced from the author's map (now 1060.2 to 1062.2): confirmed, removed
- As the caller asked, the traced map sheet is gone.
  - The map is removed from `MK.add` and from `f.sh`, where `tools/map_demo.js` is now listed under NOT made.
  - `out/media/f/f_map.jpg` is deleted.
- **In its place**, something true from research/06 and SCRIPT_C23 C23_13: the kit becomes a scene.
  - THE KIT (the kit's own demo sheet, `tools/kit_demo.js`) is cropped to the figures, the rider, the shields and the banners. The sheet's seeded coast lettered AETHELGARD is left out, so nothing on screen reads as a map.
  - An arrow runs to a browser window. On "web canvas", its canvas fills left to right under a pen nib with Scene 3's tapestry: the opening film at 79.5 s, seven crowned figures in house colours, made of those same figures and shields. The chip reads `<canvas>`.
- **Checked:** 1060.3 to 1062.2.

### G01-7 (low): "ear model" before C17 explains it (now 1079.2 to 1083.9): confirmed, fixed
- The chip and the shot name read "32 of 33 passed the listening check".

### Joins
- **B01→G01 (1006.295):**
  - B01's copy card wipes (orange band) straight into G01's own opening: a game at dusk, not the building.
  - G01's card is at the default size and place.
  - Checked: `j_in.png` (1006.2, 1006.5).
- **G01→C17 (1099.798):** the review's low note (0.7 s of empty frame before the wipe) is fixed.
  - The copy card is held to `T.end + 0.6`, so it stays up into C17's wipe.
  - Checked: `j_out.png` (1099.9, 1100.3).

## The coordinator's whole-film items (REVIEW_round2_r2_whole.md)

- **Own opening:** G01 opens inside a game drawn in code, not on B01's building.
  - The game is a castle on a hill at dusk, a health bar and a minimap. It pans slowly and pushes in by 10 % up to "Crown".
  - On "films for games", viewfinder brackets close in from outside the frame and a REC dot starts blinking.
  - The same drawn game then fills the monitor of G01-1, so the chapter's opening image is the thing it talks about.
- **The orange wipe only into chapter cards:** the chapter's only wipe is its opening, which carries its card.
  - Every wipe inside the chapter is now a cut.
- **Not shown = padlock card, never grey hatching:**
  - The stills trailer, on the slate and on the laptop, is now pale blank frames that drift in slow zooms and crossfade. They sit under a frosted pane with C07's padlock (`MKB.padlock`, committed in `film/mk_b.js`), drawn by `MKF.blankCards`.
  - The loading strip's thumbnails in the no-graphics-card shot are small drawn game frames.
  - The grey box of G01-1 is gone.
  - `MKF.hatch` is kept in `mk_f.js` but no longer drawn anywhere.
  - Crownfall's music stays unplayed: both clips are `audio: false`, and the music shows only as waveform shapes.
- **Chapter card size:** `STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'A game trailer in code')` uses the default scale 0.62 at y 200, the same as the other chapters. The title is well over 64 px.
- **Kept whole, devices varied:** all 24 shots and 93.5 s are kept, and nothing is trimmed. The transitions are:
  - 1 wipe (the opening, into its card);
  - 1 iris (the shot inside the game);
  - 4 slides (shipped, Kokoro, canvas, rebuild);
  - 18 cuts.

  Most shots also carry a slow push, and something changes every 4 to 8 s, on its word.
- **Agents and reviewers:** G01 shows none, so it needs no MK.agent or MK.reviewer.

## Media (`tools/media/f.sh`)

- **Added:**
  - `f_tapestry.jpg` (the opening film at 79.5 s, Scene 3);
  - `f_title_hold.jpg` (231.1 s).
- **Changed:**
  - `f_title_in.jpg` now at 229.2 s (for srcIn 1.2);
  - `f_kit.jpg` cropped `988x880+932+190` to the figures, shields and banners.
- **Removed:** the traced map (`map_demo.js`, `f_map.jpg`).
- Everything is rendered from the film's own code on origin/main. I checked that the extracted source matches origin/main. Nothing is generated and no paid service is called.

## For other owners (not edited by me)

- `design/SCRIPT_C23.md` (the script file, not mine) is out of date in three places:
  - line 19 says "The traced ink map is" shown;
  - the C23_13 SCREEN note (line 55) lists `intro_map_demo.png`;
  - the C23_01 SCREEN note describes the six-door building, and the C23_03 note a grey placeholder.
  - It should say: G01 opens on a game drawn in code; the game is drawn on a monitor with a camera lowered on a hook; there is no map; the kit becomes Scene 3's tapestry on a web canvas.
- G01 uses the committed `MKB.padlock`, not the `MKB.withheld` helper in another agent's uncommitted `film/mk_b.js`.
