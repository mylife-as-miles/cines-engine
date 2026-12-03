# Research 06: the Crownfall game films

For the explainer "How We Make Films with Claude", by Osita Miles.
Written 3 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026). Read with `git show origin/main:<path>`.
- **Also read:** the five production branches `origin/crownfall-credits`, `origin/crownfall-intro`, `origin/crownfall-prologue`, `origin/crownfall-arena-skies`, `origin/crownfall-ealdholt-opening` (for commit dates and messages).
- **Skill reference:** `.claude/skills/cines-engine/references/claude-game.md` (467 lines on main), written in commit `ddc72309` (19 Nov 2026). Cited below as "game ref §N".
- "(measured here)" marks a number I measured in this container on 3 Dec 2026.
- "the creator" is the word the files use for the author.
- Scratch folder used below, called `$X`:
  `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/crownfall`

---

## 0. Ten lines

- Five game productions are on main, all in `claude-game/`. None of the five folders is called a trailer.
- Four are drawn in code on an HTML canvas: the opening, the prologue, the end credits, two sky panoramas.
- One is shot inside the game's own three.js village, frame by frame, through a hook in the game's development build.
- The narrated films are built voice first. The narration takes set the timeline. Every picture is keyed to a narration line.
- A free local voice (Kokoro `bm_lewis`) times the cut. A paid voice (ElevenLabs "George") is the final read.
- Music is the author's own tracks, or one Stable Audio cue picked from four seeds by its loudness shape.
- Effects: the author found 33 "too many and too loud". The game ships the cut with 8 sounds made in numpy.
- Each film has a 1080p master and a 1280×720 game cut. The game repo records bytes and SHA-256.
- A sixth piece, "the House Ealdholt trailer" (75 s, November 2026), exists only as a lesson in the skill. It has no folder.
- Private game assets (the village model) are never in this repo. Canvas films can be rendered here for free.

---

## 1. What each film is

### 1.1 The names, exactly

| Name people use | What it really is | Folder | In the game as |
| --- | --- | --- | --- |
| "the intro", "the opening" | *Crownfall: Aethelgard*, opening film **"The Seven That Remained"** | `claude-game/crownfall-intro/` | `crownfall-opening.mp4` and `crownfall-opening-titles.mp4` |
| "the prologue" | Story mode prologue **"The Name They Buried"** | `claude-game/crownfall-prologue/` | not recorded |
| "the credits" | End credits scored to "Sanguis et Terra" | `claude-game/crownfall-credits/` | not recorded |
| "the skies" | Arena skies **Eclipse** and **Violet Night** | `claude-game/crownfall-arena-skies/` | two `.webp` files in the game's sky folder |
| "the Ealdholt opening" | **House Ealdholt, the My Legacy opening**, ends on the title HOUSE EALDHOLT | `claude-game/crownfall-ealdholt-opening/` | `crownfall-ealdholt-opening.mp4` |
| "the House Ealdholt trailer" | A 75 s gameplay trailer for a hackathon. A stills trailer shipped. | **no folder in this repo** | n/a |

Sources: `claude-game/README.md`; each production's `README.md`; game ref §0 and §6.

- **Which one is "the trailer"?** Strictly, only the House Ealdholt trailer. It is described in game ref §6 and `SKILL.md` line 44 ("a stills trailer beat no trailer"). No file of it is in the repo.
- The piece that looks most like a trailer and can be shown is the **Ealdholt opening**: 30 s, a fast camera, a title at the end.
- The piece with the most copyable method is the **intro**: narration, kits, map, sound plan, game cut.

### 1.2 Lengths, formats, deliverables

| Production | Picture | Format | Length | Sound | Master | Game cut |
| --- | --- | --- | --- | --- | --- | --- |
| crownfall-intro | Canvas 2D, `film/kit.js` + 7 scene files | 1920×1080, 24 fps | 4:01 (`total` 241.398 s) | George + 2 of the author's tracks + effects | `node tools/export.js out/crownfall-intro.mp4` (CRF 17, AAC 256k) | 1280×720, CRF 28: full film 27.6 MB, title sequence 1.3 MB |
| crownfall-prologue | Canvas 2D + optional WebGL paint pass (off) | 1920×1080, 24 fps | 5:56 (`total` 356.029 s) | 9 ElevenLabs voices + 4 tracks + 11 quiet effects | `tools/export.js` (CRF 19) | none recorded |
| crownfall-credits | Canvas 2D, `film/credits.js` | 1920×1080, 24 fps | 3:02 (`TOTAL = 182.25`) | "Sanguis et Terra", muxed as is | `tools/export.js` (CRF 17, AAC 256k) | none recorded |
| crownfall-arena-skies | Canvas 2D, seeded noise | 4096×1280 still | n/a | none | `out/sky-eclipse.webp` 140,978 bytes; `out/sky-violet.webp` 215,584 bytes | the same two files |
| crownfall-ealdholt-opening | The game's own three.js renderer + a canvas title | 1920×1080, 30 fps, 900 frames | 30 s | 1 Stable Audio music cue + 14 effects, no voice | `out/house-ealdholt-opening-1080p.mp4` (CRF 15, BT.709, AAC 256k) | 1280×720, CRF 26 capped at 4.2 Mbit/s, AAC 160k |

Sources: game ref §0; `claude-game/crownfall-intro/tools/export.js`, `tools/game_cut.sh`; `claude-game/crownfall-prologue/tools/export.js`; `claude-game/crownfall-ealdholt-opening/tools/finish.mjs`.

- The masters and game cuts are **not in git**. Every `out/` is ignored. Only the two skies are committed.
- The prologue's `LOOK.md` still says "about 5 min 36 s". The timeline says 5:56 since commit `f15f13be` (9 Nov).

### 1.3 Dates and commits

| Production | First commit | Last commit | Commits | Notes |
| --- | --- | --- | --- | --- |
| credits | `48addf4a` 8 Nov 2026 | `60b737a0` 8 Nov | 2 | |
| intro | `0ee2a3aa` 8 Nov 17:39 UTC | `0443c569` 9 Nov 06:45 | 28 | scenes, narration, mix all on 8 Nov |
| prologue | `8c507cea` 9 Nov 09:17 | `9d48fafb` 9 Nov 20:08 | 16 | parked the same day |
| skies | `faf23d26` 9 Nov 20:36 | same | 1 | |
| Ealdholt opening | `a1332ec5` 13 Nov (picture; committed from the author's account, time zone +01:00) | `e5e32971` 13 Nov 08:25 UTC (sound; committed by Claude from a cloud session) | 2 | merged as PR #1, `0872c456`, 13 Nov |
| studio folders + skill | `ddc72309` 19 Nov | | 1 | `films/` became `claude-game/` |

Source: `git log origin/crownfall-*`; `git log origin/main --merges`.

### 1.4 What each film shows

- **Intro** (`claude-game/crownfall-intro/README.md`): Project EON card, 7 narrated scenes, `YEAR 33 • ASH & AETHER INTERREGNUM`, then CROWNFALL / AETHELGARD and the tagline "Your Banner. Your People. Your Legacy."
  - The game plays the whole film on first start. On later starts it plays only the title sequence.
  - Idea (`LOOK.md`): "the chronicle becomes the world". It starts as a book and ends as a world.
- **Prologue** (`claude-game/crownfall-prologue/LOOK.md`): a cold open with a whisper, 8 scenes, then the card "CHAPTER ONE / THE PAWN WHO WOULD NOT DIE".
  - Idea: "a painted legend that wakes up". Painted tableaux, silhouettes, faces rarely seen.
- **Credits** (`claude-game/crownfall-credits/README.md`): studio mark 0:00–0:09, creator card, title 0:15–0:27, cards to 2:43, closing card to 3:02.
  - The data was gathered from all 13 branches of the Crownfall repository. "Nothing is credited that the data does not record."
- **Skies** (`claude-game/crownfall-arena-skies/README.md`): two cylindrical panoramas. The noise wraps, so there is no seam.
- **Ealdholt opening** (`claude-game/crownfall-ealdholt-opening/README.md`):

  | Time | Shot | What happens |
  | --- | --- | --- |
  | 0–4.6 s | the watch | before dawn, a slow glide to the village. The only slow shot. |
  | 4.6–15.4 s | the run | low and fast round the lanes, about 22 m a second |
  | 15.4–16.79 s | the climb | up through the tree crowns |
  | 16.79–23.7 s | the spiral | a banked dive on the church, then round its towers |
  | 23.7–30 s | the rise and the title | pull back; the dark gathers at 24.8 s; arms strike at 26.75 s; black by 29.95 s |

  Source for times: `film/src/world/timeline.js` `TIMES`; `tools/title.html` `T0 = 24.8`.

---

## 2. How a game film is made in code

### 2.1 The brief

- The skill's rule today: restate the brief, record choices in `design/DECISIONS.md` (`SKILL.md`, "The way of working", step 1).
- The five Crownfall folders came **before** that rule. None has a `design/DECISIONS.md`.
- Their brief is `LOOK.md` (the idea, the rules, the palette, a brief per scene) plus `README.md`.
- The author's direction is written into those files and the commits:
  - Prologue: make it "cinematic and epic", on the level of the openings of Elden Ring and Clair Obscur: Expedition 33, and let Cael die "like Saint Lawrence on the gridiron, mocking his killers" (`claude-game/crownfall-prologue/LOOK.md`; `narration/script.json` note).
  - Ealdholt: the first direction was "the camera and scenario of first-bloom". The first cut "looked like that film, not like Crownfall". The second direction: "keep how the camera moves; make the beginning, the ending, the colour and the title Crownfall's own" (`claude-game/crownfall-ealdholt-opening/LOOK.md`).
  - Sound: "the creator found the opening film's 33 effects too many and too loud, and preferred the cut with a handful of subtle ones" (`claude-game/crownfall-prologue/audio/sfx_plan.json` note).
  - Prologue, "From the creator's notes": no retelling of the opening; the curse; the Wyrdmark; quiet sound (commit `d91655bd`).

### 2.2 The rules every painted scene keeps (`claude-game/crownfall-intro/LOOK.md`)

- **Deterministic.** `draw(ctx, t, sc)` gives the same picture for the same `t`. No `Math.random`, `Date`, `performance.now`. Use `K.rng(seed)`, `K.hash`, `K.noise`, `K.fbm`.
- **Keyed to the narration.** Never hard-code seconds. Use `K.cue('L19').start` / `.end`. "A new voice re-times the film."
- **Always moving.** An eased camera, never parked.
- **Fast enough.** Under about 120 ms a frame. Build static things once with `K.cached(key, make)`.
- **Text on screen is rare.** Place names on maps only. No house names; a house is shown by what it holds and by its arms.
- **Care.** Violence is told, not lingered on. No real-world flags or religious symbols.
- **One file per scene.** `film/scenes/sN.js` registers `SCENES[n] = {join, joinDur, draw}`. A scene author edits only that file.
- Checked here: 40 `K.cue('…')` calls and 117 `cached(` calls in the 7 scene files. No `Math.random` in any scene file.

### 2.3 Script and narration first (intro)

1. **Script as data.** `narration/script.json`: 50 lines with `id`, `scene`, `text`. Optional `say` (how to pronounce), `pause`, `cut`, `added`.
   - Example: text "Kwind-09", say "Kwind Oh-Nine" (line L09).
   - 2 lines are marked `cut` (L03, L39). 5 lines are marked `added` (L33–L37, the King's Gambit rule).
   - The full text is kept in `narration/script-full.json`.
2. **Working voice, free and local.** `python tools/narrate_kokoro.py <kokoro-v1.0.onnx> <voices-v1.0.bin> [--voice bm_lewis] [--speed] [--set working]`
   - Kokoro (kokoro-onnx, Apache-2.0), voice `bm_lewis`, `lang='en-gb'`, sentence pause 0.42 s, clause pause 0.12 s.
   - Each take is trimmed at −48 dB and written as 24 kHz WAV. `lines.json` holds each take's duration.
3. **Timeline from the takes.** `node tools/build_timeline.js [working|final]` writes three files:
   - `film/timeline.js` (`window.TIMELINE`): studio card, 7 scenes with each line's start and end, YEAR 33, title.
   - `narration/<set>/cues.vtt`: the subtitles.
   - `narration/<set>/placement.json`: where the mix puts each take.
   - Constants in the tool: studio card 0–8.6 s; picture before a scene's first line 1.3–2.8 s; picture after its last line 0.6–2.8 s; gap between lines 0.32 s; YEAR 33 card 5.4 s; title 15 s.
4. **Final voice, paid.** `python tools/narrate_elevenlabs.py <voice_id> --model eleven_v4 --tempo 1.06`
   - Voice **George** (`JBFqnCBsd6RMkjVDRZzb`), "a British storyteller", model `eleven_v4`.
   - Each line is sent with `previous_text` (the two lines before) and `next_text` (the line after), "so the delivery runs on like one reading".
   - Settings in the tool: stability 0.5, similarity 0.8, style 0.25, speaker boost on, speed 0.95, output `mp3_44100_192`.
   - Then ffmpeg trims silence at −50 dB and applies `atempo=1.06` (6% quicker, pitch kept) into a 48 kHz mono WAV.
   - `--reprocess` re-cuts the WAVs from the MP3s with no API call.
   - The tool's default model is `eleven_multilingual_v2`. The final used `eleven_v4`. Pass the flags (game ref §4).
   - "The API key is never handled here: the session's proxy adds it to requests to api.elevenlabs.io."
5. **Rebuild.** `node tools/build_timeline.js final`. The whole film re-times itself.

The three take sets, as committed:

| Set | Voice | Lines voiced | Voice total | Film total |
| --- | --- | --- | --- | --- |
| `narration/working-long/` | Kokoro `bm_lewis`, speed 1.0 | 50 | 209.6 s | 307.402 s (5:07) |
| `narration/working/` | Kokoro `bm_lewis`, speed 1.1 | 48 | 155.8 s | 229.387 s (3:49) |
| `narration/final/` | George, `eleven_v4`, tempo 1.06 | 48 | 167.8 s | 241.398 s (4:01) |

Sources: each set's `lines.json` and `placement.json`; commits `f1a089be` (shorter cut), `00e144de` (3:49), `fd70c9f5` (George, 4:01).

**Prologue differences** (`claude-game/crownfall-prologue/narration/script.json`, `tools/narrate_elevenlabs.py`):
- A `voices` map: 9 ElevenLabs voices, each with its own stability and style. George narrates (40 lines), Harry is Cael (5), Lily is the voice in the dark (3), six more voices speak one line each.
- 56 lines, 2 cut, 54 voiced, 273.9 s of voice.
- Audio tags go in `say`: `[whispers]`, `[laughs]`. Tempo 1.06 for the narrator only.
- Six in-world lines are in Old Aethel and High Drakonic, from the author's own linguistic atlas, subtitled in English (`narration/LANGUAGES.md`; commit `6e6e5c0c`).

### 2.4 The canvas film engine and the kit (intro)

| File | Lines | What it does |
| --- | --- | --- |
| `film/kit.js` | 709 | `window.KIT`: W 1920, H 1080, FPS 24. Parchment, linen, nib strokes, washes, gold leaf, reveal masks, figures, crowds, horses, heraldry, map glyphs, smoke, embers, snow, rain, camera, grade, bloom, vignette, grain. |
| `film/map.js` + `film/mapdata.js` | 249 + data | The map of Aethelgard, drawn in ink from traced shapes. |
| `film/assets/worldmap.js` | data | The author's painted world map, embedded. The only image in the film. |
| `film/intro.js` | 285 | `FILM.renderAt(t)`, the studio card, joins, YEAR 33, the title, subtitles, grain. |
| `film/scenes/s1.js` … `s7.js` | 276 to 2,249 each | One scene each. |
| `film/timeline.js` | generated | Do not edit. |
| `film/index.html` | | The player, synced to `audio/intro-mix.m4a`. |
| `film/headless.html` | | For the tools. Takes `?subs=1` and `?scene=N`. |

- Film code is 10,258 lines (with the generated timeline); tools are 1,506 lines (`wc -l`, measured here).
- The prologue reuses the kit byte for byte (`cmp` of the two `kit.js` files, measured here). Its film code is 10,700 lines.
- Scenes were built in parallel, one agent per file: "Snapshot of the eight scene files while four agents draw them" (commit `3bfc19de`, prologue).
- A bug found while building: drawing state leaked from one frame to the next. Fix: `K.layer` and `FILM.renderAt` call `ctx.reset` (commit `9db1f7ce`).

### 2.5 The map traced from the author's map

- `python tools/trace_map.py <coloured-layout.png> [debug-dir]` (201 lines; numpy, pillow, scikit-image).
  - Input: the author's working layout "Blood-Throne of Aethelgard" (v0.2, "proposals, not canon"). It stays out of the repo.
  - It shrinks the map to 1000×825, then reads shapes from colours: sea, glacier, forest, mountains, lava, the frontier.
  - Places, roads and halls are read off by hand.
  - A blue ring the author drew round the player's home is lifted out of the shapes and kept as `HOME`.
  - Output: `film/mapdata.js` (45 KB of polygons, in map units 2000×1650).
- `python tools/clean_worldmap.py <map.jpg> <out.jpg> <Cinzel[wght].ttf> <preview.jpg>` (90 lines; OpenCV). Run once.
  - "With the creator's permission": four gold rings on the painted world map are found by colour, fitted with ellipses, and inpainted out.
  - Two clipped labels are re-lettered in full in Cinzel (KORVENIA, AETHELGARD).
  - The film then draws its own ring round each realm as it is named (commit `660d4de0`).

### 2.6 Looking at the work, then rendering

- `node tools/frame.js 27.5 out/a.png [--subs] [--scene N]`: one frame; prints the draw time.
- `node tools/strip.js 9 38 2 out/s1.png 5 --scene 1`: a contact sheet (from, to, step, out, columns).
- `node tools/perf.js <t1> <t2> …`: frame times with warm caches.
- `node tools/map_demo.js [out.png] [cx cy zoom]` and `node tools/kit_demo.js [out.png]`: the map and a sheet of kit pieces.
- `node tools/export.js out/crownfall-intro.mp4 --workers 4 [--subs] [--from] [--to] [--scale] [--no-audio]`
  - Playwright Chromium opens `film/headless.html` at 1920×1080.
  - Each frame: `FILM.renderAt(i/24 + 1e-4)` → `canvas.toDataURL('image/jpeg', 0.94)` → ffmpeg `image2pipe` → libx264 medium, CRF 17, `-tune grain`.
  - N workers render contiguous ranges. Segments are joined. The mix is muxed at AAC 256k.

### 2.7 Rendering the real game world (Ealdholt opening)

- **The game does the drawing.** `tools/shoot.mjs` opens the game with `?ealdholtFilm=1`.
- That address turns on a hook, `window.__ealdholtFilm`, that exists only in the game's development build (game ref §2).
  - `take()`: takes the camera and the clock from the player.
  - `pose(position, quaternion, fov, focus, near)`: sets the camera; marks shadows dirty.
  - `clock({residentMilliseconds, skyMinute, seconds, sky})`: villager time, sun minute, animation seconds, weather.
  - `state()`: render count and pending work.
- **Per frame:** set the clock, set the pose, wait until the world has drawn it, take a screenshot.
- **Settling** (`shoot.mjs` line 149): a cut waits at least 8 renders and 7 s (up to 40 s); a normal frame waits 2 renders (up to 8 s).
- **Motion blur:** `--blur run:4,canopy:4,swoop:2,flyby:2` shoots 2 or 4 moments inside each frame. `tools/finish.mjs` averages them. "Real motion blur, half-open shutter."
- **Quick look first:** `node tools/shoot.mjs --out out/look --step 5`, then `node tools/sheet.mjs out/look out/look.jpg --cols 8 --w 320`.
- **Safety:** a reloaded page or a PNG under 60 KB aborts the shoot. It resumes by skipping files that exist.
- **The camera** (`film/src/world/timeline.js`, 170 lines; `layout.js`, 55 lines): every position, lens and hour for the 900 frames. `ground.js` bakes a 0.5 m height grid from the village model so the camera knows the ground.
- **The title** is a separate canvas layer: `node tools/title.mjs` renders `tools/title.html` as transparent frames. "Forged, not typeset": gold `#f6d98a` / `#c8963c` / `#8a5f22`.
- **Launch flags in the repo:** `--use-angle=d3d11 --ignore-gpu-blocklist --enable-gpu --mute-audio` (`shoot.mjs` line 81). That is a Windows GPU path.
- **(inference)** The opening was shot on the author's own Windows machine with a GPU: the tools default to Windows paths, the picture commit came from the author's account, and the README says the soundtrack "can be made on another machine".
- "No SwiftShader flags exist anywhere in the repo" (game ref §2).

**Without a GPU** (game ref §6; `references/environment.md`, "Headless browser"). This was done for the House Ealdholt trailer, in the cloud container, November 2026:
- Flags: `--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`.
- Speed: the 174 MB village loaded in about 3 minutes, then rendered at about 1.5 fps on 4 cores.
- `page.screenshot()` timed out at that rate. CDP `Page.captureScreenshot` worked.
- So real-time capture is impossible there. Frame-by-frame capture through the hook is the only way to smooth footage: about 1,800 frames for 75 s, "an hour or more of capture".
- The hook is development-only. A production build does not have it.
- For UI that animates on its own: replace `requestAnimationFrame`, `performance.now` and `Date.now` with a virtual clock that advances 1/24 s per captured frame.
- Hide the HUD with injected CSS for cinematic shots. Select UI by `data-` attributes, not by exact text (CSS uppercases it).

### 2.8 The private assets rule

- `SKILL.md`, "Keys, privacy and private assets": private game assets "are never committed, hosted or forwarded; render from them locally and commit only code and documents. Do not push to the game repos from here."
- The village model is licensed (Fab Standard License, NoAI). "The model and its frames go to no generative service" (`claude-game/crownfall-ealdholt-opening/README.md`, Sources).
- `.gitignore` there excludes `*.glb`, `out/` and `node_modules/`.
- The author's reference maps and images "stay out of the repo" (game ref §4). Only traced shapes are kept.
- first-bloom's camera moves are credited with its commit (`713525b`). Its repo states no licence for its code, so "the author's permission for these two pieces should be confirmed before the film ships" (README, Sources).

### 2.9 Music

- **The author's own tracks** (intro): "Cyning Slieht", then "La Fêlure Demeure", by Osita Miles (`audio/cyning-slieht.mp3`, 176.1 s; `audio/la-felure-demure.mp3`, 168.8 s).
  - "The bytes match the game's copies (SHA-256 feed6d0e… and d961f13a…)" (README). Checked here: the committed files hash to `feed6d0e…` and `d961f13a…`.
  - Placement (`tools/mix.py`): the first opens under the studio card. The second is placed so its dip, 147 s into the track, falls on the YEAR 33 card and its last swell under the title (commit `76df3a4c`).
- **Prologue:** four of the author's tracks handed over by scene: Le Roi Muet → Slay the Iron Slave → Krom Shahid → La Felure Demure (`tools/mix.py` lines 34–37).
- **Credits:** the film's length is pinned to the song. The music card lands on the song's lift at 1:03.
- **Stable Audio Music** (Ealdholt, `tools/music.py`, `audio/music/pick.json`):
  - Model Stable Audio 3.0 Small Music, 32 s, one take each for seeds 601, 602, 603, 604. Run locally on CPU.
  - The prompt: "an epic medieval fantasy film cue: a quiet dark drone and a lone low horn, then a sudden drum hit and fast driving war drums with urgent strings and a rising brass theme … 132 BPM, cinematic, orchestral" (`audio/sfx_plan.json`, `music.prompt`).
  - earshot heard all four as "orchestral film music with drums and brass".
  - **Seed 602 was picked by its loudness shape:** a sparse low pulse under the watch, a hit at 4.5 s as the run starts, a build from 8 s, a full section from 23 to 29 s under the title's strike (26.75 s), its own ring-out by the black.
  - "601, 603 and 604 are level at about −14 dB from their first second to their end."
  - Placed at offset 0, gain −6 dB, 4 s fade-in, 1 s fade-out.

### 2.10 Effects

| | Code sounds | Stable Audio sounds |
| --- | --- | --- |
| Tool | `tools/sfx.py` (118 lines, numpy, seed 3311) | `tools/stable_sfx.py` + `tools/listen_sfx.py` |
| Count (intro) | 8 sounds, placed 9 times | 33 sounds, E01–E33 |
| What | pen 3.9 s, tear 1.5 s, crack 1.6 s, shatter 3.4 s, boom 5.0 s, wind 14 s, fire 10 s, swell 7 s | pen, ink, whoosh, tear, dust, flames, crown crack and shatter, war, wingbeat, roar, cheer, chains, gate, coin, hearth, title boom, and more |
| Cost | free, instant | free, local CPU: 12.7 min for the 33 (10 to 88 s each) |
| Checked by | ear | earshot: 32 of 33 passed; 14 were retaken |
| In the game? | **yes** (the cut at `e0b131f`) | no |

Sources: `tools/sfx.py`; `tools/mix.py` lines 80–84 (the nine placements); `audio/sfx_sa/plan.json` (`gen_s`); `audio/sfx_sa/check.json`.

- The plan is data: `audio/sfx_plan.json`. Each sound has `prompt`, `dur`, `seed`, `at`, `align`, `level`, `check`, `not`.
  - `at` is structural: a narration cue (`{cue:'L06', edge:'start', offset}`), a scene, the studio card, YEAR 33 or the title.
  - `level` is dB against the narrator's loudest 0.4 s. "0 = as loud as George, −10 = well under him."
  - `check` is what earshot should hear. `not` lists the confusions it must rank lower.
- earshot's pass rule (`check.json`): the check beats every `not` alternative, and is "strong" (z ≥ 3) or has at least 60% of the choice and twice the best alternative.
- Retakes in the intro's log: a bloom "lost to 'music'"; shards "lost to 'coins counted'"; a war bed "lost to 'a sports crowd'"; a candle snuff "lost to 'a snake'" (5 takes); a muster "lost to 'a train'".
- One never passed: `E27_chains_taut`, 7 takes, still "lost to 'coins'".
- **The author's verdict:** 33 effects were "too many and too loud".
  - The intro's levels ran from −13 to +2 dB against the voice (median −8). The title boom sat at +2.
  - The game ships "the cut the creator chose (commit `e0b131f`: George's narration, the code-made sounds)" (`claude-game/crownfall-intro/README.md`).
  - The prologue then went from 42 planned sounds to 13 to 11, at −11 to −22 dB, with `duck: 0` (commits `1aff1ba8`, `d91655bd`, `f15f13be`).
  - Ealdholt: 14 sounds at −10 to −24 dB under a leading music cue. All 14 passed.
- Ealdholt's bell took six takes. The first five "rang bright and glassy, and earshot heard a doorbell". The sixth prompt asked for "a big low cathedral bell toll, deep loud bong" (commit `e5e32971`; `audio/sfx_sa/check.json`, `L10_bell`).

### 2.11 The mix

**With a voice** (`claude-game/crownfall-intro/tools/mix.py`, 179 lines; numpy + ffmpeg):
- The music "rides the narration". An envelope drawn from the lines lowers it by **19 dB** while a line is spoken.
- Lines closer than **1.4 s** share one duck, "so it never pumps between them". Attack 0.45 s, release 1.1 s.
- Result at `e0b131f`: the music sits 20 dB under the voice (median; at least 15.7 dB). It is at full in "about a fifth of the film" (commit `e0b131f4`).
- The music also dips 3–8 dB under the louder effects, so a sound in a gap is heard.
- Bus weights: music 1, voice 1.25, effects 1. A 3 s fade-out.
- `loudnorm=I=-16:TP=-1.5:LRA=11` → `audio/intro-mix.m4a` (AAC 192k).
- Prologue adds a cold reverb (2.4 s, 42% wet) on the voice in the dark.

**Without a voice** (`claude-game/crownfall-ealdholt-opening/tools/mix.py`, 107 lines):
- `peak` puts a sound's loudest 50 ms on a film time (the strike at 26.75 s).
- Two-pass linear loudnorm. Result: 30.0 s, −16.2 LUFS, true peak −2.2 dBTP. "The music leads by 4 to 10 dB" (commit `e5e32971`).

Loudness of the committed mixes (measured here with ffmpeg `ebur128`):

| File | Length | Integrated |
| --- | --- | --- |
| `claude-game/crownfall-intro/audio/intro-mix.m4a` | 241.398 s | −15.7 LUFS |
| `claude-game/crownfall-prologue/audio/prologue-mix.m4a` | 356.029 s | −16.2 LUFS |
| `claude-game/crownfall-ealdholt-opening/audio/ealdholt-opening-mix.m4a` | 30.000 s | −16.2 LUFS |

- Game films target −16 LUFS. YouTube targets −14 LUFS (`references/sound.md` line 86).

### 2.12 The 720p game cuts

`tools/game_cut.sh <video-1080p.mp4> <approved-delivery.mp4> <out-dir>` (intro, 23 lines):
- Input 1: the 1080p picture with burned subtitles, rendered at commit `e0b131f` (`node tools/export.js out/video.mp4 --workers 3 --subs --no-audio`).
- Input 2: the delivery the author approved. "Its soundtrack is copied unchanged."
- Encode: `scale=1280:720:flags=lanczos`, libx264 slow, CRF 28, `-tune film`, 24 fps, faststart.
- Output 1: `crownfall-opening.mp4`, the whole film, 27.6 MB.
- Output 2: `crownfall-opening-titles.mp4`, 0–7.9 s joined to 221.0 s–end, 1.3 MB, AAC 160k.
- Why 720p: it "keeps the grain at a size a web game can stream … and is lighter for Quest to decode".
- The join times are hard-coded. Re-check them against `film/timeline.js` after any re-time.

Ealdholt (`tools/finish.mjs`, 65 lines):
- Averages the blur subframes, adds a 1.6 s fade from black, overlays the title, adds the mix.
- Master: libx264 slow, CRF 15, 30 fps, AAC 256k. Game cut: 1280×720, CRF 26, `-maxrate 4200k`, AAC 160k.

### 2.13 Delivery into the game

- `node tools/install_in_game.mjs [--game <checkout>] [--cut out/game/….mp4]` (Ealdholt, 40 lines).
  - Copies the cut into the game's `main game/public/video/`.
  - Replaces the old byte count and SHA-256 in `provenance.json`, `SOURCES.md` and `shared/menu/opening-film.ts`.
- This runs on the machine that holds the game checkout. From the cines-engine sessions: "Do not push to the game repos" (`SKILL.md`).
- The skies exporter prints each file's size and SHA-256 for the game's record.
  - Repainted here: `sky-eclipse.webp` and `sky-violet.webp` came out with the **same SHA-256** as the committed files (`6210d1d6…`, `a27068ce…`). Same code, same bytes.
- The Ealdholt soundtrack was made on a different machine from the picture. It needs only the folder, not the picture: the README gives a clock of key moments in seconds ("Making the soundtrack somewhere else").

---

## 3. What failed, and the lessons

There is no review folder and no rubric for the five game films. The failures are recorded in commits, plans and `LOOK.md` files.

| # | What happened | What changed | Source |
| --- | --- | --- | --- |
| 1 | 33 designed effects were "too many and too loud". | The game ships the earlier cut with 8 code-made sounds. Later films use 11 to 14 quiet sounds. | intro `README.md`; prologue `audio/sfx_plan.json` note; commit `d91655bd` |
| 2 | The first Ealdholt cut copied first-bloom whole. It "looked like that film, not like Crownfall". | Keep the camera moves; make the start, the end, the look and the title the game's own. | Ealdholt `LOOK.md` |
| 3 | The narration ran long: 5:07 with the full text. | Tightened to 3:49 (two lines cut, the rest shortened). 4:01 with the final voice. | `narration/*/placement.json`; commits `f1a089be`, `00e144de`, `fd70c9f5` |
| 4 | The prologue retold what the opening had told. | Cut to one recap line. The author's notes added the curse and the Wyrdmark. | commit `d91655bd` |
| 5 | The prologue's picture did not satisfy. | "The creator has set the prologue's visuals aside for now." A painterly shader is kept, off by default. | commit `9d48fafb` |
| 6 | Five bell takes were heard as a doorbell. | A sixth prompt asked for a deep, low toll and passed. | commit `e5e32971`; `check.json` |
| 7 | "no music" in a prompt brought music in. The text encoder ignores negation. | Describe the texture you want instead. | game ref §4; intro `check.json` (E02 "lost to 'music'") |
| 8 | In a sky, a tall thin tower crossed by a streak of cloud "read as a cross". | No tall thin towers in the skyline. | skies `README.md` |
| 9 | Drawing state leaked between frames. | `ctx.reset` on every frame and scratch layer. | commit `9db1f7ce` |
| 10 | A game trailer was wanted fast. Software WebGL gave 1.5 fps and screenshots timed out. | A stills trailer shipped in time. "A stills trailer beat no trailer." The author then asked for real moving footage. | game ref §6; `SKILL.md` line 44 |
| 11 | The loudness-shape tool took half an hour a take (`np.convolve`, 24,000 taps). | Running sums. | commit `e5e32971` |
| 12 | Subtitles did not read on pale vellum. | "A soft band of shade" behind them. | commit `0ee2a3aa` |

More, from game ref §4:
- A failed earshot check "is not a veto: intro and prologue ship with some failures, and the ear decides".
- Do not edit the game's source during a shoot. A dev reload aborts it.
- A README can go stale: the Ealdholt README still says "Sound: not made yet". The sound was made the same day.

**Two lessons that are not from a game film.** `references/sound.md` §11 says: "Crowd walla read as chanting — cut it. Title typing read as footsteps — replaced."
- Both come from the Claude Film `listen.py` tool (`references/claude-film.md` line 217).
- The walla is *One Too Many*: "The party's crowd walla read as people chanting, so it is out of the film" (`claude-film/one-too-many/audio/README.md` line 30).
- Do not credit them to Crownfall.

---

## 4. What a trailer needs, as the skill states it

The skill has **no section on trailer structure** (hook, pacing, title card, end card). What it does say:

| The skill says | Where |
| --- | --- |
| "A game trailer for YouTube is Claude Game for the picture and Claude YouTube for the packaging." | `SKILL.md` line 23 |
| Say plainly which you are making: a stills trailer or real moving footage. | game ref §6 |
| The stills trailer recipe: game screenshots at 1280×720, slow zoompan moves, 0.6 s crossfades, titles in the game's own font, the game's soundtrack, a George narration, ducked, levelled to −14 LUFS. | game ref §6 |
| "Trailer grammar for feeds": few words, big and bold, on cards **between** the footage, not over it. A hero loop that crossfades the last shot into the first. Check every part for black or frozen frames. | game ref §7 |
| A construction reveal for titles and trailers: 4 to 5 seconds, with a sound per stage. | game ref §7 |
| Look up "genre trailer conventions, platform specs for store trailers" rather than guess. | `references/research.md` line 54 |
| Borrow grammar, never content. "No recreation of a specific film, game, trailer or character." | `references/research.md` line 46 |

Packaging and specs, from `references/claude-youtube.md` (main):
- Long-form: 1920×1080, 24/25/30 fps. A hook within 15 s. Change something every 5–10 s.
- Short: 1080×1920. "The hook is felt by 1 s." Re-lay out, never crop.
- The end screen needs a clean, quiet background for its last 5–20 s.
- Delivery: H.264 High, yuv420p, CRF 16–18, AAC 320k 48 kHz, faststart, −14 LUFS, −1 dBTP.
- Thumbnail: 1280×720 JPG under 2 MB, readable at 160 px wide.

What the Crownfall films themselves do (the practice, not a rule in the skill):

| Element | Intro | Ealdholt opening |
| --- | --- | --- |
| Hook | studio mark drawn by a pen, 0–8.6 s; first line at 10.8 s | 4.6 s of quiet, then the run "starts hard" with a music hit at 4.5 s |
| Pacing | set by the narration: 7 scenes of 18 to 46 s | one slow shot, then five fast ones; cuts at first-bloom's times |
| Title card | CROWNFALL / AETHELGARD + tagline, 225.9–240.9 s | HOUSE EALDHOLT strikes at 26.75 s; MY LEGACY beneath |
| End | fade over the last 3 s of sound | black by 29.95 s |
| Size for the platform | 1280×720 web game file, 27.6 MB | 1280×720, capped at 4.2 Mbit/s |

Sources: `claude-game/crownfall-intro/film/timeline.js`; `claude-game/crownfall-ealdholt-opening/README.md` (the sound clock).

---

## 5. Not found

- The House Ealdholt trailer: no folder, script, stills, cut, date or commit. Only game ref §6, `SKILL.md` line 44 and `references/sound.md` line 66 mention it. Its exact date in November 2026 is not recorded.
- No `design/DECISIONS.md`, no review reports and no rubric scores for any of the five game films.
- No committed frame, board, look sheet or thumbnail for the game films (only the two skies).
- The rendered masters and game cuts. They are not in git. Sizes come from tool comments.
- The game repository itself (the hook's source, `provenance.json`). It is not on this machine. Facts about it come from game ref §2.
- How long the real 900-frame shoot took on the author's GPU machine. Not recorded.
- The author's words on the stills trailer. The skill says only that "the author then asked for real moving footage".
- Whether first-bloom's author gave permission. The README says it "should be confirmed".
- Where the game plays the prologue and the credits. Not recorded.
- "Crowd walla read as chanting" and "title typing read as footsteps" as Crownfall lessons: they are from Claude Film (section 3).

---

## 6. Visual material

### 6.1 Committed in the repo (safe to show)

There are **no frames, boards, look sheets, kit demos or thumbnails** committed for the five game films. The committed pictures are:

| Path (origin/main) | What it shows |
| --- | --- |
| `claude-game/crownfall-arena-skies/out/sky-eclipse-preview.jpg` | Eclipse sky, 1600 wide: warm eclipse glow, cloud, a skyline of arches and keeps |
| `claude-game/crownfall-arena-skies/out/sky-violet-preview.jpg` | Violet Night sky, 1600 wide: a river of stars, violet nebula |
| `claude-game/crownfall-arena-skies/out/sky-eclipse.webp`, `sky-violet.webp` | The two 4096×1280 panoramas the game ships |
| `claude-game/crownfall-intro/film/assets/worldmap.js` | The author's painted world map (1280×720 JPEG as data). Used with permission, cleaned. |
| `claude-game/crownfall-intro/film/mapdata.js` | Traced shapes of the author's map (polygons, not a picture) |

Everything else must be rendered from the code. That is free and fast here (6.2).

Unmerged, on other branches (not in this brief; pointers only):
- `origin/ccr-a1ca9fd6-0m96vq:claude-game/crownfall-king-of-kings/board/proof/frames/*.jpg`: storyboard frames for *Crownfall: King of Kings*.
- `origin/ccr-b63ea410-arj1je:claude-game/ttk-bgs-combat/…/review/*.png`: sound review sheets for another game.

### 6.2 Rendered here from code, for free

All in `$X` (see the top). No paid service was called. Playwright and Chromium were already installed.

**Commands that worked:**

```sh
cd /home/user/cines-engine
git archive origin/main claude-game/crownfall-intro | tar -x -C $X/src          # 59 MB with audio
cd $X/src/claude-game/crownfall-intro
node tools/frame.js 6.5 $X/frames/a.png                                         # one frame, 2.3 s wall
node $X/scripts/batch_frames.js . $X/frames intro 6.5 14 22.5 31 …              # 19 frames, one browser, 17.8 s
node tools/map_demo.js $X/demos/intro_map_demo.png                              # 1.8 s
node tools/kit_demo.js $X/demos/intro_kit_demo.png                              # 1.1 s
node tools/strip.js 26.5 54 2.5 $X/strips/intro_s2_strip.png 4 --scene 2        # 12 frames, 3.4 s
node tools/frame.js 150.9 $X/frames/intro_150.9s_subs.png --subs                # with a subtitle
node tools/perf.js 31 92 147 208.5                                              # 18, 71, 41, 34 ms warm
node tools/export.js $X/clip/a.mp4 --workers 2 --from 226 --to 234 --no-audio   # 192 frames in 14.6 s
# the Ealdholt title needs no game and no private asset:
cd $X/src/claude-game/crownfall-ealdholt-opening
PLAYWRIGHT_FROM=/opt/node-tools/node_modules/playwright/package.json \
  node tools/title.mjs --out $X/ealdholt_title --times 25.6,26.8,27.4,28.2,29.2 # 5 frames, 11.2 s
# the skies:
cd $X/src/claude-game/crownfall-arena-skies && node tools/export.js $X/skies    # both skies, 15.8 s
```

- `require('playwright')` resolved without any setup (`/opt/node-tools/node_modules/playwright`).
- `$X/scripts/batch_frames.js` is a 20-line helper I wrote. It calls the production's own `tools/film.js` and `FILM.renderAt(t)`.

**Time per frame (measured here, 1920×1080):**

| What | Time |
| --- | --- |
| First draw of a frame (caches cold) | 18 ms to 4.6 s; most 80 to 700 ms |
| Same frame with warm caches (`perf.js`) | 18 to 71 ms |
| Export, title section, 2 workers | 192 frames in 14.6 s (about 13 fps) |
| Export, First-Born snow scene, 2 workers | 144 frames in 21.5 s (about 6.7 fps) |
| Whole intro, 5,794 frames, 2 workers | about 7 to 15 minutes (estimate from the two rows above) |

**Intro frames** (`$X/frames/`, PNG, 1920×1080, from `origin/main`):

| File | Shows |
| --- | --- |
| `intro_006.5s.png` | Project EON studio card: the mark on pale paper, the O flooded vermilion |
| `intro_014.0s.png` | S1: the Hollow King in a gold triptych above the rulers |
| `intro_022.5s.png` | S1: tilt down from the triptych to the map on a candlelit desk |
| `intro_031.0s.png` | S2: the crown's gold shards falling across the ink map |
| `intro_041.5s.png` | S2: the author's painted world map, a gold ring round Korvenia |
| `intro_049.5s.png` | S2: the map of Aethelgard rising into a diorama of mountains |
| `intro_062.0s.png` | S3: an inset on the map (a house shown by its granary) |
| `intro_079.5s.png` | S3: the tapestry, seven crowned figures in house colours joining hands |
| `intro_092.0s.png` | S4: a First-Born over a burning village in snow |
| `intro_110.5s.png` | S4: the creature's head close, bridled, the gold eye |
| `intro_120.0s.png` | S5: an illuminated miniature in an arched frame: people before a raised desk of officials |
| `intro_133.0s.png` | S5: the council chamber at its long table, hands raised, the hangings torn |
| `intro_147.0s.png` | S6: the living chess board, figures taking their squares |
| `intro_150.9s_subs.png` | S6 with the subtitle "Only the Seven may raise knights, bishops and rooks." |
| `intro_170.0s.png` | S6: the wide arena |
| `intro_186.2s.png` | S7: the board from above, burning at its edges |
| `intro_196.0s.png` | S7: a sealed challenge, red wax crown seal |
| `intro_208.5s.png` | S7: the blank standard on the table by candlelight |
| `intro_224.0s.png` | YEAR 33 • ASH & AETHER INTERREGNUM |
| `intro_233.5s.png` | The title: CROWNFALL / AETHELGARD and the tagline |

**The shipped cut's Scene 2** (rendered from commit `e0b131f4`, extracted to `$X/src_e0b131f`):

| File | Shows |
| --- | --- |
| `$X/frames/shipped_e0b131f_intro_034.0s.png` | the ink map with gold shards |
| `$X/frames/shipped_e0b131f_intro_041.5s.png` | four roundels drawn in code for the four powers (no painted map) |

**Kit and map demos, strips, clips:**

| File | Shows |
| --- | --- |
| `$X/demos/intro_map_demo.png` | The whole map of Aethelgard in ink, traced from the author's map |
| `$X/demos/intro_kit_demo.png` | A sheet of kit pieces: coast, mountains, trees, compass, a nib stroke, two washes, gold leaf, 8 figures, a rider, 8 shields, 2 banners |
| `$X/strips/intro_s2_strip.png` | Contact sheet of Scene 2, 12 frames |
| `$X/strips/intro_s6_strip.png` | Contact sheet of Scene 6, 16 frames |
| `$X/clip/intro_226-234_title.mp4` | 8 s silent clip: the title arriving (1080p, 24 fps, 3.9 MB) |
| `$X/clip/intro_88-94_firstborn_crf24.mp4` | 6 s silent clip: the convoy, the shadow, the First-Born (5.0 MB) |

**Prologue frames** (`$X/frames/`; this film's picture is parked work, see 6.3):
`prologue_009.0s.png` (cold-open title), `prologue_050.0s.png` (a wing over the burning capital), `prologue_097.0s.png` (the burning streets), `prologue_131.0s.png` (the register: a quill writes "Cael"), `prologue_150.0s.png` (spear training at dusk), `prologue_180.0s.png` (the living board at the ford), `prologue_217.0s.png` (the board from above, the Knight), `prologue_228.0s.png` (the silver star pinned), `prologue_262.0s.png` (masked men with torches), `prologue_300.0s.png` (the fire, wide), `prologue_315.0s.png` (the curse's red veins), `prologue_338.0s.png` (the Wyrdmark), `prologue_350.0s.png` (the Chapter One card).

**Credits frames** (`$X/frames/`): `credits_005.0s.png` (Project EON mark), `credits_012.0s.png` (creator card), `credits_023.0s.png` (title), `credits_045.0s.png`, `credits_064.0s.png` (music card), `credits_120.0s.png`, `credits_172.0s.png` (closing card).

**Ealdholt title** (`$X/ealdholt_title/`): `title-25.6.png`, `title-26.8.png`, `title-27.4.png`, `title-28.2.png`, `title-29.2.png` are transparent 1920×1080 layers (gold leaves, the arms, HOUSE EALDHOLT letter by letter, MY LEGACY). The `…_on_dark.png` copies sit on a dark ground so they can be seen.

**Skies** (`$X/skies/`): `sky-eclipse.webp`, `sky-violet.webp`, `sky-eclipse-preview.jpg`, `sky-violet-preview.jpg`. Byte-identical to the committed files.

**Overview sheets** (JPG, for a quick look): `$X/sheet_intro_frames.jpg`, `$X/sheet_prologue_frames.jpg`, `$X/sheet_credits_frames.jpg`, `$X/sheet_ealdholt_title.jpg`, `$X/sheet_skies.jpg`, `$X/sheet_demos.jpg`, `$X/sheet_subs_and_strip.jpg`, `$X/sheet_s2_shipped_vs_main.jpg`, `$X/sheet_clip_firstborn.jpg`.

The scratch folder is 244 MB. It can be cleared by a reboot. Re-render with the commands above.

### 6.3 What must not be shown, and what to check first

- **No picture of the three.js village exists in this repo, and none can be made here.** The village model is private and licensed. The Ealdholt opening's 900 frames, its master and its game cut are not in git.
  - So the in-engine shoot can only be shown as code, a diagram, the shot table, and the title layer.
  - Never send village frames to a generative service (licence: NoAI).
- **The House Ealdholt trailer** has no files here: no stills, no cut, no script.
- **The author's reference maps** (the ink map, the coloured layout, the diorama) are not in the repo. Show the traced map (`intro_map_demo.png`), not the originals.
- **main is not the cut the game ships.** After the chosen cut (`e0b131f4`), Scene 2 changed and the mix changed:
  - Scene 2 on main uses the author's painted world map. The shipped cut uses four roundels drawn in code.
  - `audio/intro-mix.m4a` on main is the later mix with the 33 Stable Audio effects (commit `660d4de0`): the mix the author found too loud.
  - The shipped mix is `git show e0b131f4:films/crownfall-intro/audio/intro-mix.m4a` (the path was `films/` then).
  - The README's claim "apart from the world map there are no images" is true of main. The shipped cut has none at all.
- **The prologue's picture is parked.** Ask the author before showing it as finished work. Its fire scene (`prologue_300.0s.png`) shows a death in silhouette.
- **Credits cards name third parties** (tools, libraries, people). The data lists some credits as unconfirmed. Show the title or the creator card unless the author says otherwise.
- **A local path with a user folder name** is hard-coded in the Ealdholt tools. Do not put those lines on screen.

---

## 7. How to make one, in 12 steps

Distilled from game ref §5 and the files above.

1. **Write the brief.** `README.md` (what it is, the film table, how to build, sources) and `LOOK.md` (the idea in one line, the rules, the palette, a brief per scene). Record the author's choices in `design/DECISIONS.md`.
2. **Choose how the picture is made.** Painted in code for openings, prologues, cards and stills. An in-engine hook when the film should be the game's own picture. Say plainly if it is a stills trailer.
3. **Write the script as data.** `narration/script.json`: an id per line, the text, how to say it, the pause after it.
4. **Voice it free first.** Kokoro `bm_lewis` takes into `narration/working/`. Cut and tighten the text here, while it costs nothing.
5. **Build the timeline from the takes.** `node tools/build_timeline.js working`. It writes the scene times, the subtitles and the placements. No one types a time by hand.
6. **Build the kit, then the scenes.** One drawing kit. One file per scene, one author per file. Every beat keyed to a line with `K.cue('L19')`. No random numbers without a seed.
7. **Look before you render.** `frame.js` for one frame, `strip.js` for a scene. For an in-engine film, shoot every fifth frame and make a sheet. Fix the camera path, then shoot all frames.
8. **Record the final voice.** ElevenLabs George, `eleven_v4`, each line sent with its neighbours, tempo 1.06. Run `build_timeline.js final`. The film re-times itself.
9. **Add music.** The author's own tracks, placed so their swells land on the cards. Or four Stable Audio seeds: read the loudness shape of each and pick the one that fits the picture.
10. **Add few, quiet effects.** Write a plan with a `check` and a `not` for each sound. Make them in numpy or with local Stable Audio. Let earshot listen. Then let the author's ear decide.
11. **Mix.** Duck the music 19 dB under the voice. Merge ducks closer than 1.4 s. Level to −16 LUFS for a game, −14 LUFS for YouTube. Commit the mix.
12. **Deliver.** A 1080p master. A 1280×720 game cut. Record bytes and SHA-256 in the game's own records, on the machine that holds the game. Keep private assets out of git. Credit every voice, track, font and borrowed move.
