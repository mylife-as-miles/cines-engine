# Chess capture: rig, test stills and timing

Crownfall Open Game Jam trailer, capture lead, 2026-12-19. Phase 1 (sections 1 to 9) was shot without the
battlefield look; phase 2 (section 10) re-shoots with it, now installed.

Game repository `/home/user/crownfall`, branch `claude/ecstatic-volta-9z6dfh`, HEAD `5397ab15`. It was read only:
nothing in it was edited. The desktop game was served by the Vite dev server on `http://127.0.0.1:5405/`. The arenas
are `main game/public/gameport/scene-01|02` and the look package `main game/public/gameport-look/` (both
git-ignored). The machine has 4 cores, 15.7 GB of RAM and no GPU, so Chromium 158 drew with SwiftShader (WebGL2 in
software).

## Summary

PHASE2_SUMMARY

### Phase 1, without the look (kept for reference)

- **The rig works.** `tools/capture/rig.mjs` opens a Local Duel on Setting 1 Eclipse at 1920×1080 on Extra High,
  with automatic graphics off and the texture cap lifted. It plays a scripted game (the Opera Game, Aethelgard
  against Solforiz) through the match's own controller. It films on a virtual clock at a fixed fps, in clean or ui
  framing, with the game's own fight cameras or scripted rig cameras.
- **Speed without the look: about 1.9 s of wall time per 1920×1080 frame**, plus about 115 s to boot each run.
- **Stills:** 25 test stills in `out/capture/chess/stills/`, contact sheet `out/capture/chess/sheet.jpg`.
- **Test clips:** `out/capture/chess/test-clip.mp4` (Knight) and `test-clip-wyvern.mp4`, 2 s at 30 fps. Motion is
  right, with no virtual-clock stutter. The rig's own camera moves (`out/capture/chess/moves/`) are smooth too.
- **Without the look** every frame read as a game: flat grey-brown sky, procedural board, flat light.

## 1. The rig

Files in `tools/capture/`:

| File | What it does |
|---|---|
| `rig.mjs` | Opens the desktop game and starts a Local Duel. Plays a scripted game through the match's own controller. Grabs frames on a virtual clock. |
| `harness.mjs` | The page-side part: preferences, the virtual clock, seeded `Math.random`, the draw gate, the sound log, the GPU-name option and the rig camera. |
| `games/opera.json` | The Opera Game (Morphy, Paris 1858): 33 plies, 12 captures, mate by 17. Rd8#. Aethelgard (White) against Solforiz (Black). Checked legal with chess.js. |
| `games/phoenix.json` | 1. d4 e5 2. Bg5 Qxg5: the Solforiz Queen's phoenix summon at ply 4. It has not been run. |
| `plans/stills.json` | The full-size test stills (section 4). |
| `plans/clip.json` | The two 60-frame test clips (section 5). |
| `plans/moves.json` | Rig camera moves: a push-in and a low orbit, plus two re-timed frost stills. |
| `plans/survey.json`, `make-survey.mjs` | A 960×540 survey: one frame every 0.5 s after each capture. Use it to find moments before a full-size shoot. |
| `plans/probe.json` | A three-shot smoke test. |
| `plans/stills-look.json`, `plans/clip-look.json`, `plans/violet.json` | The re-shoot with the battlefield look (24 fps): the key Eclipse stills, the 48-frame wyvern clip, and the Violet Night wides. |
| `plans/look-probe.json`, `plans/ff-probe.json` | Probes of the look: the cost of a frame, and of a fast-forward. |
| `compare-look.py` | Labelled side-by-side panels: `python3 tools/capture/compare-look.py out.jpg --cols 3 --width 640 "label\|path" ...`. |
| `sheet.py` | Contact sheets: `python3 tools/capture/sheet.py out.jpg a.png b.png ... --cols 3 --width 640`. |

### Running it

The dev server must be running (`npm run dev` in `main game`; this session used port 5405). The DEV build matters,
because `MatchExperience.tsx` exposes the match engine as `window.__crownfallMatchEngine` only in DEV. Every run must
hold the shared WebGL lock:

```sh
cd /home/user/cines-engine/claude-game/crownfall-open-game-jam-trailer
flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock \
  node tools/capture/rig.mjs --game tools/capture/games/opera.json \
    --plan tools/capture/plans/stills.json --out out/capture/chess/stills
```

Options: `--size 1920x1080`, `--fps 30`, `--quality ultra` (`low|medium|high|ultra`), `--violence cinematic`
(`minimal|cinematic|full`), `--gpu-name "<name>"` or `none`, `--rotate`, `--grab cdp|canvas`, `--jpeg <q>`,
`--preroll <n>`, `--only a,b`, `--seed <n>` (default 1858), `--angle <backend>` (default `swiftshader`), `--url`,
`--setting 1|2` (1 Eclipse, the default, or 2 Violet Night), `--no-lean-ff`, `--lean-ff-from <ply>` and `--profile`
(times the WebGL calls of the fast-forward). Each option is described at the top of `rig.mjs`.

A plan is a list of shots. Each shot has these fields:

- `name`.
- `ply`: the move the shot belongs to. 0 is the board before the first move.
- `t`: seconds of game time after that move is played.
- `frames`: default 1.
- `framing`: `clean`, the default, hides every element but `canvas[aria-label="Crownfall chessboard"]` with CSS;
  `ui` shows the real game screen.
- `crests`: rank badges. Shown in `ui` framing only, by default.
- `camera`:
  - `"game"`: the default.
  - a fixed pose `{ position, target, fov, focus, shake }`.
  - a move `{ from, to, ease, path: "line"|"orbit", turn, focus }`, interpolated over the shot's frames.
  - `{ type: "opening", shots: [...] }`: the engine's own opening camera (`playMatchOpening`). Not exercised yet.
- `keep: true`: leave the game camera at the rig's last pose after the shot (see below). By default the rig puts it
  back.
- `note`: free text, copied to `take.json`.

A shot must fall before the next move is played, except for shots of the last ply in the plan. The pause after each
move comes from the game file: `hold.capture` is 2.5 s, `hold.quiet` is 1.2 s, and `holds[ply]` overrides either. A
plan may set `firstMoveAfter` to give ply 0 more time. Single frames go to `<out>/<name>.png`, and multi-frame shots to
`<out>/<name>/f0000.png`. Each run also writes:

- `take.json`: the settings, setup checks, each ply's start and settle time, each shot's game time and camera, the
  history, steel and tray counts, the timings and the page errors. `look` records whether the battlefield look runs:
  `active` (the engine has the look's pipeline), `unavailableWarning` (the match logged `battlefield look
  unavailable`), the look's `setting` and quality knobs (`knobs`: scale, MSAA, bloom, shadow map, area lamps, embers,
  ray samples, LUT), and the HUD's `[data-battlefield-stats]` (`boardModel` baked or procedural, `quality`, render
  scale, pixels). `lookEnd` reads them again at the end of the run, and each shot has `prerollSeconds`.
- `trace.json`: the engine's combat trace, each entry stamped with its game time `vt`.
- `sounds.json`: every sound the game started, with its game time, for rebuilding the soundtrack.

### What the rig sets, and why

- **Preferences.** The game keeps settings in `localStorage['crownfall.main-game.preferences']`
  (`main game/src/settings-types.ts`). The rig writes
  `{ quality: "ultra", automaticGraphics: false, renderScale: 100, frameLimit: 0, motion: true, violence: "cinematic", subtitles: true, fullscreen: false, volume: 65 }`
  and `crownfall.opening.seen = "true"`. `ultra` is the menu's **Extra High**. With `automaticGraphics: false` the
  preset is not chosen from the device.
- **No automatic step-down.** Without the look package, the match's `sampleFps` drops one preset when the average is
  under 40 fps after 8 s. SwiftShader always triggers it. The rig sets `engine.autoAdjusted = true` once the match is
  up. Every take checks that `preset` is still `ultra`, with no `fallbackStage`, no `safeMode` and postfx not bypassed.
- **No texture cap.** `shared/play/battlefield-graphics.ts` treats SwiftShader as integrated graphics and caps textures
  at 2048 px on High and Extra High. The rig reports a desktop card through `WEBGL_debug_renderer_info` (RTX 3070
  strings). Only those two strings change; every real capability is still SwiftShader's. `getTextureSizeCap()` then
  returns Infinity. `--gpu-name none` turns this off.
- **The black-frame watchdog.** It samples the canvas at 2, 3.4, 4.8, 6.2 and 8 s of match time and drops a layer of
  the picture for each black sample: the post chain, then the reflections, then safe mode. Without the look all five
  passed while the match loaded in real time (`darkChecks: 5` at setup). Under the look a frame takes seconds, so
  none has run when the rig takes the clock (`darkChecks: 0`), and they then fall in the fast-forward, where the main
  view's draws are skipped and the canvas is black on purpose. The first look probe that ran past 8 s
  (`out/capture/chess/ff-probe/`) went into safe mode that way (`fallbackStage: 4`). The rig now stands the watchdog
  down at setup, as the game does once it has seen a picture (`darkChecksStoodDown: true`); the rig's own first frames
  are the proof that the picture is there. Every take since has `fallbackStage: 0` and `safeMode: false`.
- **The virtual clock.** It is copied from `main game/scripts/verify-cinematic-replay.mjs`. requestAnimationFrame,
  timers, `performance.now`, `Date.now` and the audio clock advance only when the rig steps them. Every frame is exactly
  1/fps of game time after the last, however long SwiftShader takes to draw it.
- **Seeded randomness.** `Math.random` is seeded (1858) and seeded again when the clock starts. The game's sparks,
  shards, blood and procedural textures draw on it.
- **Fast-forward.** Frames that no shot needs are stepped with the main view's draw calls skipped. The gate is
  `postfx.render` and `battlefieldRenderer.render`. The pictures the game paints over time, such as the battlefield
  history and the wound masks, still paint, so scars are right when the camera arrives. One frame is drawn before
  each shot (`--preroll 1`) so temporal effects are warm. Under the look the main view's clears and MSAA resolves are
  skipped too (`lean`, on by default, `take.fastForward.leanFromPly: 0`): ANGLE otherwise keeps them until something is
  drawn and presented, and the first drawn frame after a long fast-forward runs them all on SwiftShader's one queue
  thread, about a second for each skipped frame (section 10).
- **Board rotation.** `setRotateBoard(false)`: a Local Duel normally swings the view to the side to move. `--rotate`
  keeps the game's behaviour.
- **Grabbing.** CDP `Page.captureScreenshot` (PNG) of the 1920×1080 viewport at device pixel ratio 1, after the frame
  is drawn. `--grab canvas` reads `toDataURL` from the drawing buffer instead. That path was not timed in this session.
  SwiftShader finishes its GPU work asynchronously, so part of each frame's draw cost lands in the grab.

### The cameras

The match engine (`web/src/scene/sceneEngine.ts`) exposes:

- `engine.camera`: a PerspectiveCamera.
- `engine.controls`: OrbitControls. `controls.target` is the look-at point.
- `engine.lensFov`.
- `engine.postfx.setCinematic(active, focus)`: the duel look. Depth of field focuses at `focus` world units, with a
  3-unit range and bokeh 0.75. The duel grade and light passes come with it.
- `engine.shake.offset`.
- `engine.confineCamera()`: keeps the camera inside the hall.
- `engine.playMatchOpening(shots, preset)` and `skipMatchOpening()`.
  An `OpeningShot` (`web/src/scene/matchOpening.ts`) is
  `{ from: pose, to: pose | "rest", seconds, ease?, path?: "line"|"orbit", muster?: { side, from: "a"|"h"|"flanks", start?, end? }, focus? }`,
  where a pose is `{ position, target, fov?, exposure? }`.

The game's own duel, spell, summon, claim, checkmate and downfall cameras run untouched when `camera` is `"game"`. For
a rig camera, `harness.mjs` wraps `controls.update`. Each frame, after the game has placed its camera, it writes the
shot's pose, lens and focus over it and skips `confineCamera` for that frame. The fight's timing does not change.

**Handing the camera back matters.** Between moves, the game camera stays wherever the player left it. The fight
cameras are framed from that pose, and the camera comes back to it afterwards. So after a rig shot, `rig.mjs` restores
the game camera exactly as it found it: position, rotation, target, lens and depth of field. Without this, every later
fight is framed from the rig's last pose. The first full-size take (`out/capture/chess/stills-v1/`) shows it: the
wyvern turned to the dull side of the arena, the frost spell lost its cloud, and the "game" stills after a rig shot
were still in the rig's pose. A shot with `keep: true` leaves the camera on purpose, as a way to steer the next
fights' cameras.

`keep` has been smoke-tested once, at 960×540. A pose kept before the first move did not hold: 0.4 s later the game
had put its camera back on its seat by itself. In `stills-v1`, rig poses left after the first move did stay. So use
`keep` after the first move, and check the result.

Board coordinates: a1 = (−3.57, 0, 3.57), h8 = (3.57, 0, −3.57), one square = 1.02. White sits at +z. Captured pieces
stand in trays at x = ±5.03: White's losses at −x, Black's at +x. Pieces are about 0.9 to 1.6 units tall.

## 2. Timing

The timings are for 1920×1080, Extra High, with every check passing (`preset: ultra`, texture cap lifted, no
fallback, postfx on). The machine is 4 Xeon cores at 2.3 GHz with SwiftShader.

| Step | Time |
|---|---|
| Boot to a ready match: menu, armies, the arena and the real-time opening | 112 to 117 s per run |
| **One frame: draw plus PNG grab** | **1.8 s** in `take.json` (draw 1.02 s, grab 0.80 s, over the clip's 120 frames). **1.9 s of wall time per frame** including the PNG write (60 frames in 112 to 115 s). |
| One still, including its warm-up frame | 3 to 4 s as a rule. The first frames of a new effect or angle take longer, sometimes 10 s or more, while SwiftShader compiles shaders. |
| Fast-forward (no draws) | 1.3 to 2× real time. The 227 s Opera Game reaches its last move in about 3 minutes of wall time. |
| Size on disk | About 2 MB per 1920×1080 PNG. 60 frames is 110 MB. |
| 960×540 (survey) | 0.77 s per frame |

What this means for the edit: **one second of 30 fps footage costs about a minute of rendering**, so 30 s of chess
footage at 30 fps is about 57 minutes. Each locked run should stay under about 20 minutes. After boot and
fast-forward, one run fits about 450 to 500 frames: 15 to 16 s of footage. Splitting a plan across runs works: with
the same seed and plan settings, every ply settles on the same frame and the pictures match to within a few
particles (section 5). At 24 fps the same footage is 20 % cheaper.

## 3. How the test stills were shot

- **Plan:** `tools/capture/plans/stills.json`.
- **Output:** `out/capture/chess/stills/`, 25 PNGs at 1920×1080, plus `take.json`, `trace.json` and `sounds.json`.
  Two re-timed frost stills, `03d` and `03e`, came from the `moves` run (`out/capture/chess/moves/`).
- **Contact sheet:** `out/capture/chess/sheet.jpg`.
- **Run:** load 116 s, total 398 s.
- **Checks:** preset `ultra`, no fallback, postfx on, texture cap lifted, 5 of 5 dark-frame checks passed, baked
  arena (`look: false`).
- **Framing:** clean unless noted. "Game" means the match's own camera.

Other outputs in `out/capture/chess/`:

- `stills-v1/` is the first full-size take, before the camera hand-back was fixed (section 8, item 3). Keep it only
  as evidence of that problem.
- `probe/` is the first smoke test. It has the armies the other way round (Solforiz as White).
- `survey/` is the 960×540 survey.
- `clip/` and `moves/` hold the frames behind the clips.
- Each run's log is `<name>.log`.

## 4. Test stills

| Still | Ply, t | Camera | What it shows | Verdict |
|---|---|---|---|---|
| `01-opening-wide` | 0, 0.1 | rig: three-quarter high wide | The untouched board in the Eclipse arena, both armies on their rings. | Usable as an establishing shot. Reads as a game board: procedural tiles, flat light, broken geometry along the top. |
| `01b-opening-versus` | 0, 0.3 | rig: side, the engine's versus framing | Both armies facing across the board, from the side. | Weak: flat grey sky, dark cut-out ridges. |
| `02-duel-knight` | 19, 2.5 | game duel camera | 10. Nxb5: the Aethelgard Knight vaults on blue ink wings, light slashes crossing, against the eclipse and the giant skull, with the Solforiz ranks below. | **Trailer-worthy.** The best fight still. A cloaked figure fills the right edge. |
| `02d-duel-knight-wings` | 19, 2.3 | game | The same vault 0.2 s earlier, with a glow behind the wings. | **Trailer-worthy.** |
| `02b-duel-pawns` | 7, 2.0 | game duel camera | 4. dxe5: the Pawns squaring up, low and close. | Good, readable. The board tiles look like plastic up close. |
| `02c-duel-strike` | 7, 2.7 | game | The blow: a blue slash, the struck Pawn glowing red, shards. | Fine in motion, busy as a still. |
| `03-spell-sun` | 8, 2.5 | game | 4...Bxf3: the Solforiz Bishop's sun sigil blazing round the Knight, the scene graded dark. | **Trailer-worthy.** |
| `03b-spell-burning` | 8, 4.5 | game | The Knight burning in a column of fire, Aethelgard's King and Queen behind. | **Trailer-worthy.** The fire is the best effect in the game. |
| `03c-spell-frost` | 21, 2.0 | game | 11. Bxb5+: the frost spell starting: white arcs, dark scene. | Weak at this moment. The frost cloud comes later. |
| `03d-spell-frost` (in `out/capture/chess/moves/`) | 21, 2.6 | game | The frost cloud, ice crystals and a light pillar, with the casting Bishop's hood in the foreground. | Good. |
| `03e-spell-frost` (in `moves/`) | 21, 3.2 | game | The cloud spreading and the pillar thinning. | Usable. |
| `04-summon-wyvern` | 9, 4.0 | game summon camera | 5. Qxf3: the Aethelgard Queen's wyvern banking over the board, under the eclipse, between the giant skull and the stone hand. | **The strongest still.** Scale and silhouette are right. The arena textures are blocky close up, and the sky is flat. |
| `04b-summon-wyvern-close` | 9, 2.0 | game | The wyvern diving across the frame towards the board. | **Trailer-worthy** in motion. |
| `05-midwar-wide` | 32, 9.6 | rig: three-quarter high wide | After 16...Nxb8: frost scars, blood pools and spatter, sigils, fallen steel, the jade claim thread rising over b8, and White's ghost tray at the left. History: 12 sigils, 21 of 40 steel props, 12 ghosts in the trays. | Good story beat ("the board remembers"). Game-like rather than epic. |
| `05b-midwar-game` | 32, 10.0 | game, between moves | The same moment from the player's seat, with the claim's light burst. | Usable. |
| `05c-midwar-top` | 32, 10.4 | rig: top-down | The whole scarred board and both trays. | Usable as a graphic insert. It flattens the figures. |
| `06-mate-ring` | 33, 8.5 | game | 17. Rd8#: a ring of light round the mated King. | Usable. |
| `06b-mate-finisher` | 33, 9.0 | game | Aethelgard's finisher: a huge sun over the King, snow, light shafts. | **Trailer-worthy** (the climax flash). |
| `06c-downfall-skull` | 33, 15.5 | game downfall camera | The fallen Solforiz King, turned grey, before the giant skull under the eclipse. | Composition strong, rendering weak: untextured grey and brown backdrop. Grade or crop it. |
| `06d-downfall-armies` | 33, 18.5 | game | Low among the frozen grey armies. | Weak: murky. |
| `06e-aftermath-wide` | 33, 22.5 | game | The end: a rotated high wide of the scarred board. | Usable as a closing wide. |
| `07-ui` | 22, 1.6 | game, **ui framing** | The real game screen: Local Duel panel, Aethelgard to move, the move list to 11...Nbd7, the toolbar (Undo, Flip board, Sound, Resign, Rematch, Back to Play), rank crests and a caption ("FALLEN AETHELGARD KNIGHT — I swore an oath. It died with me."). There is no VR or Quest element on screen. | Usable for a "real gameplay" beat. |
| `08-hero-shoulder` | 0, 0.5 | rig: low, over the Aethelgard King's shoulder towards Solforiz, focus 2.0 | The King's cloak and crown in the foreground; the Solforiz line, the skull and the eclipse beyond. | **Trailer-worthy.** The best rig angle. |
| `08b-hero-wall` | 0, 0.7 | rig: low in no-man's land, up at Aethelgard's line | King, Queen and Pawns against an empty grey sky. | Weak backdrop. The models are good. |
| `08c-hero-solforiz-king` | 2, 3.0 | rig: low through the gap 1...e5 opened | The Solforiz King's sun crown and red sword; the eclipse and the skull behind. | Strong subject. The crop is tight, and the sky is flat. |
| `08d-hero-queen` | 13, 5.6 | rig: low close on the Aethelgard Queen on b3 | A beautiful character model against an empty grey sky and black spires. | Weak backdrop. Usable tight, or with a sky composite. |
| `08e-hero-solforiz-queen` | 14, 3.6 | rig: low on the Solforiz Queen on e7 | The Solforiz Queen, masked and crowned, against the eclipse ring and the skull. | **Trailer-worthy** with a grade. |

**Honest overall verdict.** The game's own fight cameras and effects deliver real trailer moments: the wyvern, the
Knight's vault, the sun spell and the fire, the finisher. The best rig angles are the low ones looking into the
eclipse side. Without the look package, though, every frame looks like a game rather than a film:

- a flat grey-brown sky,
- a procedural board,
- flat lighting,
- blocky low-detail arena textures in close shots,
- an untextured downfall backdrop.

`out/capture/chess/compare-look.jpg` puts the author's GPU captures (branch `trailer-captures`, made with the look
package) next to the rig's stills of the same arena and moments. The look version has a painted, hazy sky with the
eclipse, lava light, a marble and gold board and atmosphere. It is in a different class.

## 5. The test clip and motion

`out/capture/chess/test-clip.mp4` is the deliverable: 1920×1080, 30 fps, 60 frames, 2.000 s, H.264 CRF 16, yuv420p,
7.0 MB. It is the Aethelgard Knight's capture 10. Nxb5 (ply 19), from 1.7 to 3.7 s after the move, all in the game's
own cameras. A second clip, `out/capture/chess/test-clip-wyvern.mp4` (5.0 MB), is the wyvern summon 5. Qxf3 (ply 9),
from 1.8 to 3.8 s, in one continuous camera. The source frames are `out/capture/chess/clip/clip-knight/` and
`clip/clip-wyvern/` (PNG), and the run's log is `out/capture/chess/clip.log`.

Encode:

```sh
ffmpeg -framerate 30 -i out/capture/chess/clip/clip-knight/f%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p \
  -movflags +faststart out/capture/chess/test-clip.mp4
```

**Motion looks right. There is no virtual-clock stutter.** The evidence:

- `ffprobe` counts 60 frames at 30/1 in each clip.
- ffmpeg `mpdecimate` drops none, so no frame repeats.
- In the wyvern clip, the mean difference between neighbouring frames rises and falls smoothly: 2 → 8 → 15 → 19 →
  3 grey levels as the wyvern dives, banks and climbs. There are no zero steps and no doubled steps. The only spike is
  one frame, f0020 to f0021, where the game's struck effect turns the picture black and white.
- Every frame is exactly 1/30 s of game time after the last, because the rig steps the clock and the game reads only
  virtual time.

The knight clip has four cuts, at f0005/6, f0030/31, f0042/43 and f0057/58. They are the game's own: the board view,
the duel camera on the vault with ink wings against the eclipse, the wide strike, the black-and-white struck frame
with blood, then a reverse angle as the victim is thrown.

**Repeatability.**

- **Plies settle on the same frame.** The two seeded runs (`clip` and `stills`, seed 1858) used different plans, and
  every ply in them settled on the same frame.
- **The same game time gives the same picture, up to a few particles.** `stills/02d-duel-knight-wings.png` and
  `clip/clip-knight/f0018.png` were drawn in different runs. 95.8 % of their pixels are within 4 grey levels, with a
  mean difference of 1.4, against 26 between neighbouring frames. The wyvern pair (`stills/04b-summon-wyvern-close.png`
  and `clip/clip-wyvern/f0006.png`) is 99.3 % within 4 levels. The leftovers are probably sparks and trails, which
  depend on which frames were drawn before.
- **The seed moves a few fight timings.** Compared with the unseeded survey, plies 9, 10, 20 and 21 took 15.43, 4.03,
  7.13 and 11.23 s, against 15.23, 3.77, 7.87 and 10.20 s. All other plies matched to the frame.
- **What happens before a fight can move its timing.** The `moves` run gave ply 0 four seconds instead of one, and
  drew 90 frames there. In that run, ply 10 took 4.17 s and ply 21 took 10.13 s (against 4.03 and 11.23 s).
- **A fight whose length changes can shift its beats.** The frost cloud of ply 21 was on screen at 2.0 s in the
  unseeded survey, but not yet at 2.0 s in the seeded stills. The wyvern, the Knight and the sun spell showed their
  beats at the same "t" in both. Keep `firstMoveAfter`, the holds and the seed the same
  across the runs of one edit, and re-survey with the final settings before the full-size shoot.
- **The rig camera matters more than the seed.** The camera bug in `stills-v1` changed fight timings and cameras far
  more (sections 1 and 8).

**Rig camera moves** (`plans/moves.json`, output in `out/capture/chess/moves/`). Both were checked frame by frame and
are smooth:

- `move-push-in.mp4` is a 1.5 s, 45-frame push-in on the untouched board, line path, ease in-out. Neighbouring frames
  differ by an even ramp: 0.7, 1.5, 2.2 … 13.2 … 1.9, 1.0.
- `move-orbit-low.mp4` is a 1.5 s, 25° low orbit behind White's King and Queen. The skull and the eclipse slide behind
  the figures; differences ramp 5, 10, 20, 29, 20, 10, 3.

Both moves are too fast at that length. They were only tests. For the trailer, give a push-in 4 to 6 s, and an orbit
of that size 4 s or more.

## 6. The Opera Game, move by move (for the edit)

This is the 960×540 survey (`out/capture/chess/survey/`, 293 frames, every 0.5 s after each capture). The game time
is when each move was played and when the board was free again. "t" is seconds after the move. The game camera between
moves is a high wide from White's side.

| Ply | Move | Played at (s) | Board free (s) | Took (s) | What happens (t = s after the move) |
|---|---|---|---|---|---|
| 1 | e4 | 1.00 | 3.70 | 2.70 |  |
| 2 | e5 | 4.90 | 7.30 | 2.40 |  |
| 3 | Nf3 | 8.50 | 9.43 | 0.93 |  |
| 4 | d6 | 10.63 | 12.37 | 1.73 |  |
| 5 | d4 | 13.57 | 16.27 | 2.70 |  |
| 6 | Bg4 | 17.47 | 22.07 | 4.60 |  |
| 7 | dxe5 | 23.27 | 27.40 | 4.13 | Pawn duel (Aethelgard Pawn takes). Duel camera 1.0–3.5; 2.5 a black-and-white struck frame; 3.0 the blood spray. |
| 8 | Bxf3 | 29.90 | 42.17 | 12.27 | Solforiz Bishop's spell on the f3 Knight: the sun flash 2.0–2.5, then the Knight burns 3.5–7.0. |
| 9 | Qxf3 | 44.67 | 59.90 | 15.23 | **Aethelgard Queen's summon: the wyvern.** 1.0–5.0 in one continuous camera, with the eclipse, the giant skull and the stone hand behind: the dive at 2.0, a black-and-white flash at 2.5, then the wyvern banks over the board 3.0–5.0. |
| 10 | dxe5 | 62.40 | 66.17 | 3.77 | Pawn duel (Solforiz Pawn takes). |
| 11 | Bc4 | 68.67 | 72.53 | 3.87 |  |
| 12 | Nf6 | 73.73 | 74.67 | 0.93 |  |
| 13 | Qb3 | 75.87 | 80.90 | 5.03 |  |
| 14 | Qe7 | 82.10 | 85.13 | 3.03 |  |
| 15 | Nc3 | 86.33 | 87.27 | 0.93 |  |
| 16 | c6 | 88.47 | 90.20 | 1.73 |  |
| 17 | Bg5 | 91.40 | 95.77 | 4.37 |  |
| 18 | b5 | 96.97 | 99.37 | 2.40 |  |
| 19 | Nxb5 | 100.57 | 109.23 | 8.67 | **Knight's vault with blue ink wings**, about 1.9–2.9 in the duel camera, against the eclipse and the skull; the strike and the blood 3.0–3.7. |
| 20 | cxb5 | 111.73 | 119.60 | 7.87 | Pawn takes Knight. |
| 21 | Bxb5+ | 122.10 | 132.30 | 10.20 | Aethelgard Bishop's frost spell, with check: frost cloud, ice crystals and a light pillar about 2.0–3.5 (unseeded; later in seeded runs, see `03d`/`03e`); shattered ice at 4.5. |
| 22 | Nbd7 | 134.80 | 135.73 | 0.93 |  |
| 23 | O-O-O | 136.93 | 145.40 | 8.47 | Castles long: King and Rook walk (no fight). |
| 24 | Rd8 | 146.60 | 150.53 | 3.93 |  |
| 25 | Rxd7 | 151.73 | 156.00 | 4.27 | Rook fight (a cramped camera; the stone burst at 4.0–4.5). |
| 26 | Rxd7 | 158.50 | 162.90 | 4.40 | Rook fight. |
| 27 | Rd1 | 165.40 | 170.87 | 5.47 |  |
| 28 | Qe6 | 172.07 | 174.17 | 2.10 |  |
| 29 | Bxd7+ | 175.37 | 188.17 | 12.80 | Bishop's spell with check; the Aegis sphere round the checked King. |
| 30 | Nxd7 | 190.67 | 199.60 | 8.93 | Solforiz Knight's vault with red wings at 2.5; a blocky grey background. |
| 31 | Qb8+ | 202.10 | 206.43 | 4.33 | Queen sacrifice with check (no capture): the Aegis sphere. |
| 32 | Nxb8 | 207.63 | 216.40 | 8.77 | Knight takes Queen; the jade claim thread rises over b8 (seen at 9.6–10.4 in the stills). |
| 33 | Rd8# | 218.90 | 226.93 | 8.03 | **Checkmate.** 0–8 a wide with a red pillar; 8.5 a ring of light round the King; 9.0 Aethelgard's finisher, a huge sun; 9.5–14 white blizzard (whiteout); 14.5–17 the downfall camera at the skull under the eclipse, pieces turned grey; 18–21 low on the ground among the armies (dark); 22–24 a rotated high wide of the scarred board. |

The survey ran with `Math.random` unseeded. With the default seed, plies 9, 10, 20 and 21 take 15.43, 4.03, 7.13 and
11.23 s, so later moves are played a little later. Most beats keep their "t after the move". The frost spell of ply
21 is the exception seen so far. The
opening, between ply 0 and the first move, is 1.0 s long by default. Set a longer `firstMoveAfter` in the plan for
longer ply-0 moves.

## 7. Looks and arenas

- **Installed now: the battlefield look package.** The coordinator installed `main game/public/gameport-look/` from
  release `gameport-look-360-2026-11-10` ("Verified 23 look assets (267180918 bytes) and four required lightmaps"):
  the painted 360° panoramas and depth panoramas of both settings (`look/setting1_pano.exr`, `setting2_pano.exr` and
  their `_depth`), the optimized arenas (`optimized/scene-01|02/`), each setting's extras (`look/setting-01|02/`), the
  baked marble and gold board (`look/board/board.glb`), the AgX LUT and the decoders. The Violet Night lightmaps are in
  `main game/public/gameport/scene-02/`. Both folders are git-ignored; the game repository is still clean.
- **A match now gets the look by itself** (`MatchExperience.tsx` about line 488, `main game/src/play/battlefield-look.ts`):
  the panorama sky, the eclipse (Setting 1) or the black hole (Setting 2), the four-armed sorcerer, embers, lava light,
  area lamps, light shafts, bloom and the film grade, and the baked board. Every look take records `look.active: true`,
  `unavailableWarning: false`, `boardModel: "baked"` and the tier's knobs (section 10).
- **The look's tiers** (`QUALITY` in `battlefield-look.ts`): Extra High (`ultra`) is MSAA 4, eleven area lamps, a
  2048 shadow map, 2600 embers, 60 samples per light shaft and the LUT. High drops the area lamps except the two that
  light the pieces, MSAA 2, 2000 embers and 40 samples. The rig's GPU-name override keeps the look off its
  integrated-graphics path (no dynamic resolution, no Medium cut-downs).
- **The look has no depth of field.** It replaces the engine's post chain, so `postfx.setCinematic(true, focus)` does
  nothing under it: a rig camera's `focus` is ignored, and the duel cameras are sharp front to back.
- **Other local material.** `cines-engine/claude-game/crownfall-arena-skies/out/sky-eclipse.webp` and
  `sky-violet.webp` are painted skies the game does not use. With the look installed they are no longer needed.

## 8. Problems

1. **No look package: the biggest limit on quality.** The baked-arena fallback has these weaknesses:
   - **Backdrop.** Low and level shots look into a flat grey-brown sky and black silhouettes wherever the arena has
     no geometry. This shows in the hero angles towards White, in the low downfall shot, and in any fight camera turned
     that way (the wyvern in `stills-v1`). High wides show broken, stretched arena geometry along the top of the frame.
   - **Board and lighting.** The board is procedural: flat cream and black tiles that read as a game board, not a
     battlefield. The lighting is flat, apart from the effects.
   - **Downfall backdrop.** It renders as untextured grey and brown shapes round the skull. The author's GPU capture
     C05 shows the same between 6.3 and 14.8 s.
2. **The arena's good side is one direction.** The eclipse, the giant skull and the stone hand stand behind Black, at
   −z. Shots looking towards −z are rich (08-hero-shoulder, the Knight's vault, the wyvern). Shots looking towards +z,
   behind White, see the dull side.
3. **The game's fight cameras depend on where the player's camera is.** In the first full-size run
   (`out/capture/chess/stills-v1/`, kept for reference), a rig camera left the game camera at its last pose. Every
   later fight was then framed from there: the wyvern looked at the dull side, and the frost spell lost its cloud.
   The 'game' stills at ply 32 and 33 were also still in the rig's pose. The rig now hands the camera back exactly as
   it found it: position, rotation, target, lens and depth of field. Any future change to the rig must keep that.
4. **Blood spray is drawn as flat red discs** in the Pawn duel (3.0 s, `out/capture/chess/survey/s07-03.0.png`).
   They look cheap close up, so cut before them. `--violence minimal` removes the spray, but for the whole run: it
   leaves one small stain per capture and no wounds, board stains or pools (`shared/menu/violence.ts`). The ground
   pools and spatter decals at the default setting look fine.
5. **Black-and-white struck frames.** The game turns the picture black and white for about 0.1 to 0.5 s on a heavy
   blow (the wyvern at 2.5 s, the Knight at about 3.1 s). This is intended and reads well in motion. A still taken on one
   looks broken.
6. **Foreground occlusion.** The duel camera sometimes puts a large figure across a third of the frame, for example
   the cloaked figure at the right of the Knight's vault. This is acceptable in motion, but a crop will not remove it.
7. **SwiftShader limits.** Every take kept `preset: ultra` with no fallback and postfx on. I found no fault that I
   could pin on software rendering. The blocky arena textures in close shots may belong to the baked arena itself:
   the GPU captures used the look package's arenas, so a like-for-like comparison was not possible. The costs are
   speed (1.9 s a frame) and the GPU-name override needed to lift the 2048 px texture cap. Without the override
   (`--gpu-name none`), textures are capped as on integrated graphics.
8. **Fight timing depends on the seed and the run's timeline (slightly), and on the game camera's pose (strongly).**
   See section 5. Keep the seed, `firstMoveAfter`, the holds and the camera hand-back the same across the runs of one
   edit, and re-survey if any of them changes.
9. **Page warnings.** Each run logs `performance warning: READ-usage buffer…` (SwiftShader) and
   `KHR_parallel_shader_compile not supported`. Both are harmless, and the rig now filters them out of
   `take.json.errors`. The remaining warning is the missing look package.
10. **Music.** The match plays `audio/soundtrack/la-felure-demure.mp3`, which is track 3, tagged Suno. `sounds.json`
    logs it with the effects. Per `design/DECISIONS.md` it stays out of the trailer until the author confirms.
11. **The wyvern model needs a credit** (CC BY 4.0), as `research/footage-log.md` notes for C04.

## 9. Recommendations

The most cinematic in-game moments in the Opera Game, in order:

1. **The wyvern summon, 5. Qxf3 (ply 9), 1.0 to 5.0 s.** Use the game camera. It is one continuous move over the board
   under the eclipse, with the skull and the stone hand behind. This is the trailer's money shot from the chess. Cut
   around the black-and-white flash at 2.5 s, or use it as a hit on the music.
2. **The Knight's vault with ink wings, 10. Nxb5 (ply 19), 1.9 to 2.9 s.** Use the duel camera, against the eclipse.
   The wings opening at 2.0 to 2.5 s is the frame. The rest of the fight (2.9 to 3.7 s) is a good fast cut sequence.
3. **The sun spell, 4...Bxf3 (ply 8), 2.0 to 2.5 s, then the burning Knight, 3.5 to 7.0 s.** The flash and the fire
   are both strong. The fire reads well even in a wide.
4. **The checkmate, 17. Rd8# (ply 33).** The ring of light at 8.5 s, the finisher's sun at 9.0 s, the whiteout at 9.5
   to 14 s (a natural transition to white), then the downfall at the skull under the eclipse at 14.5 to 17 s.
   Grade or crop the downfall: its backdrop is untextured.
5. **The frost spell, 11. Bxb5+ (ply 21), about 2.5 to 3.5 s** (2.6 s in `moves/03d-spell-frost.png`): frost cloud,
   crystals and a light pillar. Re-survey it in the final run, because its timing moves with what came before.
6. **The mid-war wide (05-midwar-wide, ply 32).** It sells "the battlefield remembers": frost scars, blood, sigils,
   fallen steel, the jade claim thread and the ghost trays. Use it as a breath between fights, ideally as a slow dolly.

Camera angles that work for rig shots:

- **Look towards −z, behind Black.** That puts the eclipse, the skull and the stone hand in the background.
  `08-hero-shoulder` (low over the Aethelgard King's shoulder) is the model: a low eye, 1 to 1.5 units up, a 30 to 35°
  lens, and focus on the near piece.
- **Hero close-ups of Solforiz pieces from the front.** They face +z, so the eclipse side is behind them. Aethelgard
  close-ups from the front face the dull side. Use them only tight, or high enough to keep the board as the
  background.
- **Establishing:** the three-quarter high wide (`01-opening-wide`, or `05-midwar-wide` later in the game), as a slow
  push-in. Use a multi-frame shot with `{from, to, ease: "in-out"}`, as tested in `moves/move-push-in.mp4`, but over 4
  to 6 s at 30 fps, which is 4 to 6 minutes of rendering. Set `firstMoveAfter` to give ply 0 the time.
- **A low orbit behind White's line towards the eclipse** (`moves/move-orbit-low.mp4`, `path: "orbit"`) gives strong
  parallax against the skull. Slow it to 4 s or more.
- **Top-down** (`05c-midwar-top`) shows the whole war at once but flattens the figures.
- **The engine's own opening camera** (`camera.type "opening"`, `playMatchOpening`) for the musters. It was not
  filmed in this session. Its shots are defined in `shared/play/match-opening.ts`.

To capture at full quality:

- Install the look package and scene-02 (the author, or a session given the token).
- Re-survey at 960×540 to re-time the beats against the new backdrops.
- Shoot the chosen beats at 1920×1080 in runs of about 450 frames.
- If a GPU machine is available, run the same rig there with `--angle default` (or `gl`, `vulkan`, `d3d11`,
  `metal`) and `--gpu-name none`. Frames should then take seconds instead of minutes. Those options are untested:
  this machine has no GPU. Check `setup.real` and `setup.renderer` in `take.json`.
- If a fight's camera faces the dull side, move the player's camera before that move. A rig shot with `keep: true`
  in the ply before should do this after the first move, though it has only been smoke-tested (section 1). In these runs the fight
  cameras followed the player's camera, not the seed: the seeded `stills` and the unseeded survey framed the fights I
  compared alike (the sun spell, the wyvern, the Knight, the checkmate). `--seed` changed only particles and a few
  fight timings.

## 10. The re-shoot with the battlefield look (phase 2)

Sections 2 to 6 and 8 to 9 were written without the look package. This section is the shoot with it: the same rig,
game, seed and board, now at **24 fps** (the trailer's rate), clean framing, Setting 1 Eclipse unless noted.

### The look is on

Every look take checks it and writes it to `take.json` (`look`, `lookEnd`, `setup`):

- `look.active: true`: the engine runs the look's pipeline (`battlefieldRenderer`).
- `look.unavailableWarning: false`: no `[match] battlefield look unavailable` in the console. `take.errors` is empty.
- `look.setting: 1` (or `2` on Violet Night) and `stats.boardModel: "baked"`: the marble and gold board, not the
  procedural one.
- `look.knobs`: the tier. Extra High is `{scale 1, msaa 4, bloom, shadow 2048, area true, pieceArea true, embers 2600,
  rays 60, lut true}`; High is `{msaa 2, area false, pieceArea true, embers 2000, rays 40}`.
- `setup.preset` as asked, `fallbackStage: 0`, `safeMode: false`, texture cap lifted.

The sky in every frame is the painted panorama: the eclipse, the giant skull, the stone hand, the four-armed sorcerer
and the flying wyverns on Eclipse (`stills-look/01c-master-eclipse.png`, `08-hero-shoulder.png`).

### What a frame costs with the look

| Step | Without the look (section 2) | With the look |
|---|---|---|
| Boot to a ready match | 112–117 s | 135–186 s, then 20–45 s for the setup checks (the page answers only between frames) |
| One 1920×1080 frame, Extra High | 1.9 s | **7.5 s** (draw 7.0, grab 0.5; probe `look-probe-ultra`, 4 frames) |
| One 1920×1080 frame, High | — | **7.5 s** (draw 6.9, grab 0.6; probe `look-probe-high`, 4 frames) |
| A frame in a fight (sun spell, burning, the wyvern) | 2–4 s | 8.4 s (Extra High); **9.9 s** (High, the wyvern clip: draw 9.1, grab 0.8) |
| Fast-forward (draws skipped) | 1.3–2× real time | 20–36 ms a frame at 24 fps (1.2–2× real time) once the opening's first plies are past |
| One second of 24 fps footage | about 46 s | **about 3 minutes** |

**High is not cheaper than Extra High here.** Under SwiftShader the two tiers drew the same frames in the same time
(6.94 against 6.96 s a draw). What Extra High adds is warm light: the eleven area lamps rim the far sculpts and lift
the lava pools, so the wide is more golden and the hero's sky haze warmer; High is a little cooler and flatter
(compare `out/capture/chess/look-probe-ultra/` with `look-probe-high/`). The difference is small. The production clips
are shot at **High**, as the lead asked, to match the author's November takes.

**Two traps the look exposed, both fixed in the rig:**

1. **The black-frame watchdog put the match into safe mode** (`out/capture/chess/ff-probe/`, `fallbackStage: 4`,
   warnings "Post-processing produced an empty frame", "switched to plain skylight", "Switched to safe rendering").
   Its checks at 2–8 s of match time fell in the fast-forward, where the canvas is black on purpose. The rig now
   stands it down at setup (section 1, "What the rig sets").
2. **The first drawn frame after a long fast-forward took minutes.** The sun spell's first frame took **12.7 min**
   after 766 skipped frames (`stills-look.log`, `03-spell-sun`); the wyvern's was still running after 8 min (1135
   skipped frames). The GPU process showed one thread busy, SwiftShader's queue thread, running JIT-compiled code. The
   main view's clears and MSAA resolves are not draw calls, so the fast-forward still issued them, and ANGLE ran them
   all at the first frame that was drawn and presented, at about a second per skipped frame. The rig now skips them
   too while fast-forwarding (`lean`, on by default). With lean, the wyvern's first frame after 1115 skipped frames
   took **50.6 s** instead of more than 8 minutes (`clip-wyvern.log`). Holding back texture re-uploads instead was
   tried and did not help; it was removed. The rig also takes the virtual clock as soon as the match is ready, before
   its setup checks, which saves about 45 s a run (each check used to wait for a real-time frame).

**What it means for a shoot on this machine.** About 3 minutes of rendering per second of 24 fps footage, plus about
4 minutes of boot and setup per run, plus the fast-forward to the shot. With runs held under 20 minutes, one run gives
one 3-second clip and a few stills. A GPU machine would change this completely (section 9).

### Timing beats with the look

The plies settle as before up to the sun spell: 1. e4 at 3.63 s, 2. e5 at 7.29 s … 4. dxe5 (ply 7) at 27.42 s. From
the spell on, runs with different shot lists drift by a fraction of a second: ply 7 settled at 27.42 s in three runs
and at 27.58 s in another; ply 8 at 41.79, 42.92 and 43.08 s. Beats inside a fight keep their "t after the move" to
within a frame or two, so the survey times of section 6 still place the shots. Each take's `plies` gives the exact
times of its own run.

### The production shoot (24 fps, High)

The lead asked for the production shots in this order, Eclipse first, at High: the wyvern, the Knight's vault, the
mid-war wide, the mate and the kneel, a low hero, a 3–4 s moving clip for each of the first four, then the Violet
Night wides. `tools/capture/shoot-production.sh` runs them one by one under the lock (each run under 20 minutes),
encodes each clip as soon as its run ends (24 fps, H.264 CRF 16, yuv420p, faststart) into
`out/capture/chess/clips/<shot>.mp4`, copies the stills into `out/capture/chess/stills-look/`, and logs one line per
file in `out/capture/chess/production.log`. Stills of the fights are frames of their clips. One run fits one clip of
2.5–3 s: about 4 minutes of boot and setup, the fast-forward, about a minute for the first drawn frame, then 72 frames
at about 8.8 s. Mid-war and mate are 2.5 s (60 frames) because their fast-forward is longest.

PRODUCTION_TABLE

### Earlier look stills (Extra High, before the switch to High)

| Still | Ply, t | Camera | Verdict |
|---|---|---|---|
| `01c-master-eclipse` | 0, 0.3 | rig: low behind Aethelgard, `[0, 2.9, 10.5]` → `[0, 1.7, −6]`, fov 44 | **The master wide.** The whole board, both armies, and behind them the skull, the eclipse, the stone hand and the sorcerer, a wyvern in the sky. A poster frame. |
| `01-opening-wide` | 0, 0.1 | rig: three-quarter high wide from White's left | Good establishing shot of the marble and gold board in the ruined arena; it looks away from the eclipse, so the sky is only a band of haze. Matches the author's C01 in look. |
| `03-spell-sun` | 8, 2.5 | game | The spell's moment darkens the arena round a column of white light. Readable, less punchy than without the look. Usable in motion. |
| `03b-spell-burning` | 8, 4.5 | game | The burning Knight in bright haze. The look's bloom and grade wash the fire out (the author's C03 is as bright). Usable, not a hero frame. |
