# Cinetic v3 playbook for the Crownfall Open Game Jam trailer

How to apply Cinetic Studio (Cinetic v3, MIT, Leonxlnx, commit `ba59853`, cloned read-only at
`/home/user/leonxlnx/cinetic`) to this trailer. Every command marked **verified** ran on this machine on 2026-12-19
(Ubuntu 24.04, 4 cores, ffmpeg 6.1.1, Python 3.13), on real Crownfall captures where possible. Proof outputs are
private and live in the git-ignored `out/cinetic-proof/`.

Cinetic is written for software launch films. Its rules about "the product" map here onto **the game in play**: the
board, the duel, the spell, the summon, the checkmate. Where a rule and this brief disagree, the disagreement is named.

## 0. Tools that run here

Shorthand used below (paste into a shell first):

```sh
T=/home/user/cines-engine/claude-game/crownfall-open-game-jam-trailer
PY=$T/out/cinetic-py                                   # venv python + the libEGL fix
S=/home/user/leonxlnx/cinetic/skills/cinetic-studio/scripts
```

Setup (verified):

```sh
python3 -m venv $T/out/venv
$T/out/venv/bin/pip install numpy scipy skia-python uharfbuzz opencv-python-headless   # numpy 2.5.5, scipy 1.18.1,
                                                         # skia-python 144.1, uharfbuzz 0.57.0, opencv 5.1.0
$T/out/venv/bin/pip install fonttools brotli            # only to turn the films' WOFF2 fonts into TTF (section 3)
```

| Problem found | Fix (all inside `out/`, nothing installed system-wide) |
| --- | --- |
| `import skia` failed: `libEGL.so.1: cannot open shared object file` (the host has libGL/libGLX but no libEGL; `docs/studio.md` › Start small lists `libgl1 libegl1 libfontconfig1` for minimal Ubuntu) | Downloaded `libegl1_1.7.0-1build1_amd64.deb` (same version as the installed libglvnd0) from archive.ubuntu.com, extracted it with `dpkg-deb -x` to `out/syslibs/root`, and put that on `LD_LIBRARY_PATH` in the wrapper `out/cinetic-py`. |
| Running the scripts wrote `__pycache__/` into the read-only clone | Removed it; the wrapper sets `PYTHONDONTWRITEBYTECODE=1`. The clone is clean (`git status --ignored` empty). |
| CPU on a shared 4-core box | The scripts already bound themselves (fx_preview: `cv.setNumThreads(1)`, ffmpeg `threads=2`; listen/study/review: ffmpeg `-threads 1`). None takes a worker flag. Run under `nice -n 10`; the wrapper also caps `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` at 2. For your own renders pass `threads=2` to `stage.render`. |
| The films' Archivo is WOFF2; `lettering` accepts only TTF/OTF | `fontTools` conversion to `out/fonts/Archivo-var.ttf` (section 3). Cinzel is embedded as TTF and was extracted to `out/fonts/Cinzel-var.ttf`. |

Proof runs (verified, wall times with `nice -n 10`):

| Command (from `out/cinetic-proof/`) | Result |
| --- | --- |
| `$PY $S/fx_preview.py --sheet out/FX.png --movie out/FX.mp4` | 4.7 s. `FX.png` 1600×1440 (8 operations × 5 samples); `FX.mp4` 640×360, 60/1 fps, 768 frames, 12.8 s, BT.709 tagged. I looked at the sheet: coarse cut, advancing matte with accent cells, seam, bands, ink transfer, focus, passing tiles and light spill all render correctly. |
| `$PY $S/tempo.py out/FX.mp4 --out out/pace.json --tail 1` | 0.8 s. Median changed area 7.7 %; inspect 8.8–10.2 s and 6.4–7.8 s; strongest 5.1–6.5 s. |
| `$PY /home/user/leonxlnx/cinetic/evals/studio.py --font /usr/share/fonts/opentype/inter/Inter-Regular.otf` (with `TMPDIR=$T/out/cinetic-proof/tmp`) | 9 s, offline, all checks pass ("Checked 120 progressive frames, stereo AAC and the local player."). |
| `fx_on_footage.py` (my script, `out/cinetic-proof/fx-on-footage/`) | `fx.coarse_cut`, `fx.Front.cut`, `fx.spill` on real 1920×1080 captures: 12.5, 23.3 and 102 ms per frame, single thread. Sheet `fx-on-footage.png`, 24 fps proof `fx-on-footage.mp4`. |
| `rough/rough.mp4` | An 11 s, 24 fps rough proof cut from captures 02, 03, 04 with a test-tone bed and clicks on the kill and the two cuts, used to exercise the whole review chain (section 5). |

## 1. Treatment rules that apply

**Make its point clear on mute; start in action.** "Make its point clear on mute… Start in action. Give the first two
seconds a visible change specific to the subject." (`SKILL.md`, opening and the bold line under the title). The
captures are silent anyway, and the OpenGame hover preview is a silent 3–6 s loop (research/open-game-jam.md), so the
mute test is literal here: the duel, the spell and the summon must read without the music.

**Running time.** "For an open brief try … 22–32 s for a launch … Go longer when the story needs distinct additional
evidence … Avoid stretching the same demonstration" (`SKILL.md` › Choose a treatment › Earn the running time).
Against that: OpenGame takes 5–60 s (2 min since 18 Dec), the house reference trailer is 62 s, and Cinetic's own
launch film is 60 s (`examples/launch/edit.json`: 67 beats, median beat 0.83 s, the name first readable at 7.6 s, a
2.4 s closing hold). Practical reading: cut a 30–35 s core that passes every test below, then extend toward 55–60 s
only with **new evidence** (the checkmate downfall, Violet Night, a second beast), never by holding shots longer. Keep
title cards under 25 % of the running time (platform rule).

**The first two seconds.** "Sketch three very different first two seconds. Try opening on the outcome, an interrupted
action and a detail of the input that becomes the whole composition. Choose the most specific, surprising and
instantly legible one. Skip dead time before the first event." (`SKILL.md` › Build a visual argument; also
`effects.md` › Cut for momentum: "material, an intervention, then a different state … Try opening halfway through the
action"). For Crownfall:
1. Outcome: capture 05, frames 94–142: the beaten army drops its weapons and kneels.
2. Interrupted action: capture 02, clash at f31 into the killing blow at f65 (1.4 s).
3. Detail that becomes the whole composition: one square of the board (a piece moves onto it in the wide shot 01/06),
   the square opens and becomes the floor of the duel (cut into 02 at f11, the duel camera).
Option 3 is the most specific to this game (chess → duel in one move); option 2 is the safest hover-preview stretch.

**One visual rule.** "Choose one visual rule and develop it in different ways. Work from actual source material."
(`SKILL.md` › Build a visual argument; `launch.md` › Develop one visual rule: show the relationship once clearly,
again under a new condition, and use the same language for type and for a whole screen). Proposed rule: **the board's
8×8 grid decides how everything travels.** First read: a capture opens one square into a duel. Harder variation: a
spell spreads square by square across the board (an advancing matte ordered by grid distance from the caster); the
summon's shadow crosses ranks; a montage exchanges material along the rank lines. Payoff: the board, the eclipse and
the title lock together on the last image. One rule, four uses, every one in the game's own geometry.

**Internal rhythm.** "Mark the first readable word, first useful result and next change of composition. Try two or
three visual developments during a single readable line. A sharp cut or 6–18 frame transfer can connect them. Follow a
rush with a short, clean payoff … A three-second screen with just … camera drift … needs another cut" (`SKILL.md` ›
Build a visual argument › Give every passage an internal rhythm). Cinetic states its timings at 60 fps; "Use the actual
frame rate for every timing decision" (`SKILL.md` › Choose a treatment). Converted through seconds to the 24 fps
delivery (section 6):

| Cinetic trial (source) | At 60 fps | Seconds | At 24 fps |
| --- | --- | --- | --- |
| Transfer between passages (`SKILL.md`) | 6–18 f | 0.10–0.30 | 2–7 f |
| Making room before a new word (`launch.md` › Tempo has more than one clock) | 5–12 f early | 0.08–0.20 | 2–5 f |
| Emphatic arrival / settle (same table) | 4–8 f / 8–16 f | 0.07–0.13 / 0.13–0.27 | 2–3 f / 3–6 f |
| Passing to another form (same table) | 8–22 f | 0.13–0.37 | 3–9 f |
| A phrase on screen (`effects.md` › Cut for momentum) | — | 1.2–1.8 | 29–43 f |
| Lively passage: arrival, variation, composition change, payoff (same) | — | ≤0.25, +0.25–0.55, ≤0.8–1.4, then a longer hold | ≤6 f, +6–13 f, ≤19–34 f |
| Clean stationary ending (`SKILL.md` › Finish from the exported file) | — | 1.0–1.5 | 24–36 f |

At 24 fps a two-frame move is coarse: "work in seconds and latch discrete edits at integer frames" (`SKILL.md` › Build
and test › Control time), and prefer a hard cut on a hit over a three-frame effect.

**Depth.** "Create depth with exact occlusion, contrasting travel, selective exposure, focus and real detail at several
scales … Test with the camera locked … Avoid … successive zooms." (`SKILL.md` › Build a visual argument). And from the
review table: "The camera is the only actor for a whole passage → Lock it. Move words, masks, relationships, light"
(`launch.md` › Decide whether the cut deserves to ship). The game's duel camera already gives parallax; the v5 cut on branch `trailer-v5` (its README) added a
head-like sway and a 1.45–1.6× push to every gameplay shot to feel like VR. This trailer is desktop only: drop the
global sway, let the game's own cameras move, and get depth from occlusion (a shield crossing the lens), exposure (the
spell's light) and scale changes between shots.

**Ending.** "Design the last change from the final mark backwards. Keep the signature intact, center its complete
visible extent, inspect at phone size and let it rest on an uncluttered ground." (`launch.md` › Direct the hardest
second › Finish the proof) and "Lock the complete signature by its visible bounds at the optical center. Leave a
clean, stationary ending, often 1–1.5 seconds. Check for drift, late sparkle … or a clipped tail." (`SKILL.md` ›
Finish from the exported file). Tools: `motion.center_mark(bounds, frame=(1920,1080))` returns the translation that
centres the title group's visible ink; `study.py … --out movement.json` reports `final_image` and
`quiet_tail_seconds` on the export. Let the score's last note decay inside the hold.

**Two platform rules that Cinetic's checks help with.** No flashing more than three times a second (OpenGame): use the
`isolated_spikes` and `--auto` events in `review.py` (section 5) and `effects.md` › Review the weak seconds ("Inspect
any flashing or repeated high-contrast reversals"). Measured here: the Queen's summon in capture 04 jumps +27.5 in mean
luma at frames 23–24, the strongest flash in the takes I checked.

## 2. The eight compositing effects (`scripts/fx.py`)

`fx.py` works on NumPy `uint8` RGB (or premultiplied RGBA) frames of matching size, masks as float coverage in [0,1];
"NumPy and OpenCV, no GPU" (its docstring). Import with `sys.path.insert(0, S)` then `import fx`. Timings below are
Cinetic's 60 fps trials (`effects.md` › Choose a movement) converted to 24 fps.

| Effect (function) | Parameters | Use in this trailer | Verdict |
| --- | --- | --- | --- |
| Advancing matte (`fx.Front(order, cell, jitter, seed)`, `Front.from_mask(mask, …)`, `.cut(a, b, t, softness, width, ink)`, `.at(t, width)`) | `order` is any 2D field: distance, luma, time. `ink` is a third registered plate drawn only along the moving edge. | **The vehicle for the one visual rule.** (a) Order by chessboard distance from the caster's square (one cell per projected square) so a spell spreads square by square into the next shot. (b) Verified on footage: order = 1 − blurred luma of the frost field (capture 03 f82), `ink` = frost blue, revealing the Violet Night board (06 f0) over 10 frames. Use `cell` 4–8 at 1080p for an organic frost edge; `cell=12` looked digital. Keep the ink in the game's palette (frost, ember, gold). | Recommended, the signature move |
| Resolution cut (`fx.coarse_cut(a, b, t, cell, origin, peak)`) | `origin` = the detail that stays registered; switch at `peak`. 17 f at 60 fps ≈ **7 f at 24 fps, switch on f3** (`peak=3/7`). | A hard join through a spell's flash: from the ice field (03 f82) into the summon's flash (04 f24), `origin` on the flash centre, `cell=48`. Verified: reads as a hit at speed. Switch the sound texture on the same frame (`effects.md` › Resolution cut). Use once at most; at 24 fps it can pass for a codec glitch if it is not on a hit. | Recommended, once |
| Moving bands (`fx.bands(a, b, t, cuts, order, lag, direction, axis, blur)`) | `cuts` = interior pixel edges; `axis="x"` moves rows sideways. 16–30 f at 60 → 6–12 f. | Cut along the measured rank lines of the wide board (01 or 06) so the board leaves rank by rank into the next shot; or drive the beasts montage. `blur` 16–24 during travel. | Recommended for the montage |
| Focus (`fx.rack(plate, t, shift, sigma, shutter, border)`) | Padded premultiplied RGBA patch; `t=0` already visible. 6–12 f at 60 → 3–5 f. | The few words: each line arrives into focus with a 1–2 % H shift on a fixed baseline, then holds sharp. `border="extend"` for opaque plates. | Recommended for the words |
| Light on contact (`fx.spill(rgb, emitter, color, radius, gain)`) | Opaque sRGB plate; emitter mask from the subject. Charge 1–2 f, fall off 4–7 f at 24 fps. | Light the board from a spell impact or a blade clash on the **dark** plates (eclipse arena, Violet Night). Verified on the bright clash frame 02 f31: barely visible at `gain=1.4`, so reserve it for dark grounds and raise `gain` to 1.5–2.5. | Useful on dark shots |
| Passing images (`fx.stamp(base, tile, center, scale, angle, opacity, sigma, travel, shutter)`) | Centred premultiplied tiles; `travel` = px per frame. One every 5–12 f at 60 → every 2–5 f. | Summoned beasts and spells passing on two depths around one protected line. Use real gameplay frames as tiles, not cut-out art, so it still "shows the game". | Optional |
| Open a seam (`fx.split(a, b, t, axis, pivot, bend, roll)`) | `pivot` on the seam, `bend` bows the lip. Use "after its words have been read". | A line such as "Every capture is a duel" opens between its words onto the duel; or the board splits along a file between two pieces. | Optional, one beat |
| Ink transfer (`fx.Transfer(source, target, count, bend, spread, stagger, seed)`, `.at(t, sigma)`, `.points(t)`) | Two matching padded alpha masks. 18–30 f at 60 → 7–12 f. | The end: the falling crown (opening film, shatter at 29.4 s) breaks into gold points that land as the CROWNFALL title. Needs a matte of the crown; the title side is the lettering ink mask. | Optional, ending only |

Rules that come with them: "A technique appears once and leaves the story unchanged → turn the transformed thing into
a useful object in the next shot, or cut it" (`launch.md` review table); "Test the hardest join at full speed" and
"Compare the direct cut" (`SKILL.md`; `type-and-vfx.md` › Decide where the eye goes: "If the two frames already match,
compare a direct cut on the recorded attack. Try it one frame sooner. A full-screen flash can destroy the point of
reference."). Add titles after warping imagery (`effects.md` › Run the toolbox).

The captures still show the game HUD (both top corners). v5 cropped 1.45–1.6× past it, which upscales a ~1250 px crop
to 1080p. A HUD-free re-capture through the same virtual-clock harness would be cleaner; that is a capture decision,
not a Cinetic one.

To render composites at the delivery cadence, `stage.render(scene, "out/cut/shot.mp4", seconds, fps=24, samples=2,
threads=2, cuts=[...], cache="out/cache", chunk=240, inputs=[__file__])` takes `scene(t, frame) -> (1080,1920,3)
uint8` and encodes H.264 with BT.709 tags, resumable by chunk (`tools.md` › Render and mix).

## 3. Lettering

Rules:
- **Sans serif throughout** unless explicitly directed otherwise (`SKILL.md` › Direct the words; `directing.md` › Build
  from accurate material › Type). In the same paragraph: "Preserve brand art. Match the product's typography and color
  behavior."
- **One place to read.** One optically centred line, regular or medium weight; one short phrase of one to five words
  gets the whole stage; shorten before wrapping (`SKILL.md` › Direct the words; `type-and-vfx.md` › One place to read).
  Wide frame: around x 50 %, y 46–53 % by visible bounds (`launch.md` › Put the words in motion).
- **Size:** actual ink about 5–8 % of frame height; at 1920×1080 a visible height of 54–86 px, usually 76–106 em px;
  check at 390 px wide (phone) (`SKILL.md`; `type-and-vfx.md` › One place to read).
- No thick poster faces, stacks, far-left slogans, extruded numerals, outline trains or RGB offsets (same sections).

How the tools set it (verified): `kinetic.title(face, text, size=88, center=(.5,.5), tracking=…, axes=…)` shapes the
line with HarfBuzz, centres the visible ink and **refuses** (never shrinks) a line that leaves the 9 % safe area.
`kinetic.Phrase(run, groups).read(frame, starts, half=…, offset=…)` brings word groups into reserved final positions;
`lettering.caption(face, text, size=48–78, y=…)` sets a small overlay; `lettering.shape(face, text, axes=…)` sets
anything else (a wordmark, a heavy weight) without the editorial checks. `title` and `caption` run `check_face`: weight
must be 350–550, width normal, and the capital H passes a stem test. They do **not** reject a serif by eye: Cinzel and
Archivo both come back `inspect` (OS/2 class 0, PANOSE 0) and must be judged by a person.

Measured at `size=88` (em px at 1080), centred, from `out/cinetic-proof/lettering_probe.py`:

| Face (file) | "Every capture is a duel" | "CROWNFALL" | Notes |
| --- | --- | --- | --- |
| Archivo, wght 400 or 500, wdth 100 (`out/fonts/Archivo-var.ttf`, from the films' `fonts.css`, OFL) | 79.6 px = 7.4 % H | 62.5 px = 5.8 % H | The variable default is wght 600, which `title()` refuses: pass `axes={"wght": 400, "wdth": 100}`. |
| Inter Regular / Medium (system) | 84.4 px = 7.8 % H | 65.7 px = 6.1 % H | "Summon what the board cannot hold" fits at 88 (6.1 %, 79 % W), refused at 100. |
| Cinzel 400 (`out/fonts/Cinzel-var.ttf`, the films' title face) | 64.4 px = 6.0 % H | 64.4 px = 6.0 % H | Caps-only design, much wider: "Summon what the board cannot hold" is refused at 88. Weights 700 and 900 are refused by `title()`; `lettering.shape(…, axes={"wght": 700}).place(150, 960, 540, align=.5, center_ink=True)` sets a 10.3 % H title that fits. |

Specimen sheets: `out/cinetic-proof/out/type.png`, `out/cinetic-proof/out/type-archivo-cinzel.png`; side by side on a
dark ground: `out/cinetic-proof/out/lettering-options.png` (its gold gradient is a quick stand-in, not the game's
forged title).

```python
import sys; sys.path.insert(0, "/home/user/leonxlnx/cinetic/skills/cinetic-studio/scripts")
import kinetic as kt
face = "out/fonts/Archivo-var.ttf"            # or out/fonts/Cinzel-var.ttf for option B
line = kt.title(face, "Every capture is a duel", size=88, axes={"wght": 400, "wdth": 100})
phrase = kt.Phrase(line, ["Every capture", "is a duel"])
def draw_line(canvas, f):                     # f in frames at 24 fps
    for g in phrase.read(f, [0, 9], half=1.0, offset=(0, 8)):
        g.draw(canvas, 0xFFEDE6D6)
```

### Decision for the author: sans throughout, or the game's title look

Crownfall's own films (opening, prologue, credits, Ealdholt opening) use Cinzel and a gold-forged CROWNFALL
title. Cinetic's default is a regular sans for every run. Both are workable:

- **A. Cinetic default, sans throughout.** The two to four editorial lines in Archivo 400/500 (already one of the
  game's film fonts, OFL) at 88 em px (about 6–7.5 % H), one centred line at a time, arriving with `rack`/`Phrase`.
  The CROWNFALL wordmark is brand art, which Cinetic says to preserve: show it as the films render it, untouched, or
  end on a standalone mark if the author wants no serif at all. Reads modern and clean, best at phone size, but further
  from the game's medieval identity.
- **B. The game's established look.** Lines in Cinzel 400 (passes the tools' weight and stem checks, about 6 % H at 88;
  copy must stay at about four words or fewer because Cinzel is wide), and the gold-forged Cinzel title from the films'
  own title renderer (`tools/title.html` in the Ealdholt opening, `film/intro.js` in the intro) as the climax, set with
  `lettering.shape` at wght 700–900. Continuous with every Crownfall film and close to OpenGame's house style (the only
  text is an in-world title), but outside Cinetic's default and smaller-reading caps on a phone.

Prototype both on the same shot and compare them with `study.py --pair` (section 5) before deciding.

## 4. Score

Workflow (`SKILL.md` › Score before locking picture; `tools.md` › Find a score, Listen against one picture):
1. **Choose by ear against one picture.** `listen.py` makes private, constant-gain, level-matched copies of up to eight
   aligned takes, muxes each onto the same picture, and writes a local player (`index.html`; brackets switch takes,
   S switches full mix and effects only, cues loop a phrase with its lead-in). Verified:
   ```sh
   $PY $S/listen.py out/audio/mix-a.wav out/audio/mix-b.wav --compare --picture out/cut/rough.mp4 --speaker \
       --cues film/listen-cues.json --fps 24 --out out/review/listen-ab
   ```
   On the proof it matched both takes to −24.2 LUFS (the common level drops below the default `--target -18` when one
   take needs headroom) and added small-speaker mono copies. Takes must be 48 kHz WAV of equal length; the picture a
   constant-rate H.264 starting at zero. Cue entries: `{"frame": 54, "action": "Killing blow", "note": "…", "before":
   1.2, "after": 1.6}` (zero-based frames on the 24 fps picture). For a quick shortlist,
   `stage.audition([(file, start_s), …], "out/audio/compare.wav", seconds=8)` concatenates 8 s excerpts at equal level.
2. **Map the beat.** `$PY $S/rhythm.py <track> --fps 24 [--bpm N] [--zero S] [--start S --seconds N] --out
   out/audio/<name>-map` writes `timing.csv` (beat, source and edit seconds, **24 fps frame**, attack offset, level,
   bass) and `map.svg`. Verified on a local Crownfall-intro track (used only as a test signal): candidates 132/176/66
   BPM, beat zero 0.0835 s, "confirm the downbeat by ear and use --zero". `--fx --frame N` finds a sound effect's real
   attack for placing it on frame N.
3. **Keep a credit record.** `$PY $S/sound.py add music <key> --file … --credit … --terms … --source … --bpm …
   --zero … --library out/audio/library.json`, then `grid`, `verify` (SHA-256) and `credits` (public credit text).
   Pass `--library` explicitly: the default is `audio/library.json` relative to where you run it.
4. **Mix.** Either cines-engine's own mixer (as in the films) or `stage.mix_audio`/`stage.finish(picture, output,
   seconds, 24, bed=(file, start), cues=[stage.Cue(file, frame, hit_ms, trim_s, len_s, peak_db, action)], ducks=[…],
   lufs=-16, log="out/audio/cues.json")`; `finish` runs a measured two-pass `loudnorm` (TP −1.8) and muxes stereo AAC
   onto the unchanged picture.

**Music source.** DECISIONS.md settles on the creator's soundtrack (not track 3 until the Suno plan is known), so
`catalog.json` is mainly for effects. `sound.py suggest` searches it offline (verified):
`$PY $S/sound.py suggest music --prefer "orchestral epic dark cinematic choir drums" --shortlist 4` → Uprising (Scott
Buckley, CC BY 4.0), Vltava (Musopen, public domain dedication), Trailer (Alexander Nakarada, CC BY 4.0);
`$PY $S/sound.py suggest fx --prefer "impact metal sword fire whoosh" --shortlist 4` → Kenney Impact Sounds (CC0),
BigSoundBank "Short air pass" (CC0). The catalogue holds 70 music and 57 effect entries, each with `rights` → a
licence block (`license`, `link`, `terms`, and for CC BY a `credit` template). Licences: CC BY 4.0 (Scott Buckley 28
tracks, Kevin MacLeod 5, and others), CC BY 3.0 (LiQWYD), CC0 (Kenney, BigSoundBank 32 effects, Loyalty Freak,
openfx), public-domain dedications (Wikimedia/Musopen recordings). Its own warning: "Audition ideas only. Recheck each
source and its terms for the intended use before booking." CC BY needs the credit line plus a description of the
edit; record CC0 sources anyway. It contains links, not recordings: fetching them needs the network (section 7).

**Loudness.** Cinetic: "For web, start near −15 to −14 LUFS integrated and below −1 dBTP after encoding" (`SKILL.md` ›
Build and test › Listen to the master); `stage.finish` defaults to −14.5 LUFS. cines-engine's game films master to
−16 LUFS, −1.5 dBTP (intro `loudnorm I=-16:TP=-1.5`; Ealdholt `mix.py` −16, TP −1), and the earlier trailers shipped at −15.9 LUFS,
−1.4 dBTP. OpenGame levels every video to −16 LUFS, −1.5 dBTP and refuses sound that is "still too harsh after we level
it". **Use −16 LUFS integrated, true peak at or under −1.5 dBTP, measured on the encoded AAC**: a −14 master would only
be turned down 2 dB and keep its extra limiting. With `stage.finish` pass `lufs=-16`; check with `review.py
--max-peak -1.5`, which reports integrated LUFS and true peak.

## 5. Review workflow

All verified on `out/cinetic-proof/rough/rough.mp4` (24 fps, 11 s). The HTML pages are local players: open them in a
browser on the author's machine with the movie kept at the same relative path (this cloud session has no browser;
the PNG sheets and JSON are readable here). Every output holds frames or audio from the game: keep it in `out/`.

1. **Pace on a rough cut** (`effects.md` › Review the weak seconds): samples a 192 px preview every 100 ms, compares
   frames 200 ms apart, lists the weakest windows and the strongest one.
   ```sh
   $PY $S/tempo.py out/cut/rough.mp4 --out out/review/pace.json --tail 1.5 [--window 1.4]
   ```
   On gameplay the moving cameras inflate the area measure (median 56 % on the proof, against 7.7 % on the FX test), so
   read it relatively: watch the two flagged windows beside the strongest at speed. "The measurement is an editing aid,
   never a quality target."
2. **Rehearse the words before rendering** (`tools.md` › Read the script on its own; Play the words before there is a
   movie). `film/edit.json` is an array of beats `{frame, kind, label, feature, carry, motion, line, role, readable,
   read_until, sample}` on the 24 fps clock (kinds: product, action, result, context, effect, copy, brand).
   ```sh
   $PY $S/review.py --plan film/edit.json --name "Crownfall OGJ" --fps 24 --seconds 60 --html --out out/review/rehearsal
   ```
3. **Colour tags on a short proof before the long render** (`tools.md` › Check color on a short proof). The captures
   are tagged matrix BT.709 but transfer and primaries "unknown"; encode with
   `-vf "scale=in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv`
   (use `in_range=full` for RGB frames from Python). Verified result: container and first AVC header both 1/1/1, range 0.
   ```sh
   $PY $S/review.py out/cut/proof.mp4 --color-only
   ```
4. **Review the export** (`tools.md` › Review a delivered file). Checks frames, cadence, BT.709, square pixels, 48 kHz
   stereo AAC alignment, true peak, LUFS; writes `overview.png`, strips at the requested frames, `edit-*.png`,
   `words-*.png`, `delta.csv`, `report.json` and an interactive `index.html` (Edit, Script, Reads, Compare cut).
   ```sh
   $PY $S/review.py out/master/crownfall-ogj.mp4 --fps 24 --size 1920x1080 --seconds 60 --web --strict-cadence \
       --max-peak -1.5 --launch --edit film/edit.json --cues film/cues.json --frame <hits…> --radius 4 \
       --detail <frame> 960 540 --auto --html --out out/review/master
   ```
   On the proof: 264 frames, no errors, the three cue clicks matched their frames (offset 0), `isolated_spikes` at the
   kill and both cuts. `film/cues.json` is `[{"frame": 54, "action": "Killing blow"}, …]`; add `stage.sync_cues`
   output for take-level evidence. The captures carry no audio, so the master needs a real stereo track for `--web`.
5. **Study the previous trailer** (`tools.md` › Read every other frame; Measure a motion reference; Test the opening
   without a title or a soundtrack). **No previous-trailer master is on this machine**: the masters were local only,
   never in git (branch `trailer-v5` holds only `films/crownfall-meta-vr-2026/v5/README.md`, which describes an
   86.3 s, 24 fps cut; `research/previous-trailers.md` lists the delivered v5 as 2:10.38, 3,129 frames,
   332,555,780 B, on another session's machine). Supply the chosen file, e.g. as `out/ref/trailer-v5.mp4`.
   ```sh
   $PY $S/study.py out/ref/trailer-v5.mp4 --every 2 --out out/review/v5-survey            # numbered sheets
   $PY $S/study.py out/ref/trailer-v5.mp4 --every 1 --span 348 372 --out out/review/v5-duel   # one join, every frame
   $PY $S/study.py out/master/crownfall-ogj.mp4 out/ref/trailer-v5.mp4 --first-look --out out/review/first-look
   $PY $S/study.py out/ref/trailer-v5.mp4 out/master/crownfall-ogj.mp4 --out out/review/movement.json
   ```
   (In the 86.3 s cut the README describes, the pawn duel starts at 14.5 s = frame 348; re-read the frame from the
   file you actually have.) `--first-look` writes `01-open.png` (16 samples of the first 6 s),
   `01-rest.png` and `times.json`: show only the open sheet first and ask what the game is. `movement.json` lists high
   change frames, scale runs (optical tracking via OpenCV, verified available), `final_image` and `quiet_tail_seconds`.
6. **Compare two moments** (`tools.md` › Compare two moments): align one visible event in each film at zero; handles
   different rates (verified pairing the 24 fps proof with the 30 fps Ealdholt film: 58 steps, 8 sheets, `pair.json`,
   `a.wav`/`b.wav` with `--sound`, player `index.html` built from `assets/pair.html`). In the player press 0 for the
   shared instant, arrows to step, D to box the reading areas.
   ```sh
   $PY $S/study.py out/ref/trailer-v5.mp4 out/master/crownfall-ogj.mp4 --pair 348 <our duel frame> \
       --before .45 --after .75 --sound --out out/review/pair-duel
   ```
   Use it for the lettering decision too: same shot, option A and option B, aligned on the line's first readable frame.

Before the long render, also run `directing.md` › Four tests before a long render (five pictures; the decisive second
at 360 px; the impossible handoff at normal and quarter speed; the loudest moment with and without music).

## 6. Cadence: deliver 24 fps

Cinetic's default is "1920 × 1080 at 60 progressive fps" **only "if open"**; it also says "Use the actual frame rate
for every timing decision", "Render at the requested cadence" and "Avoid repeated lower-rate images presented as new
animation" (`SKILL.md` › Choose a treatment; › Build and test › Control time). The material here:
- all twelve gameplay captures: 1920×1080, **24/1 fps**, virtual-clock frame-by-frame (`take.json`);
- the game's films (opening, prologue, opening titles, end credits): 24 fps (the copies in `out/footage/films` are
  1280×720; the opening and prologue are code films whose cines-engine projects render 1920×1080 at 24 fps);
- the Ealdholt opening: 1280×720 at **30 fps**; the previous trailers: 24 fps;
- OpenGame accepts 24 fps or more and plays at up to 60.

**Recommendation: master at 1920×1080, 24/1 fps progressive**, and render every Cinetic composite and title natively at
24 (`stage.render(…, fps=24, samples=2)` for motion blur). Verified: `review.py --strict-cadence` passes the 24p proof
and **fails** the same cut converted to 60p ("Repeated frames suggest a lower frame rate in motion"), because 24 into 60
is a 2:3 repeat pattern. Do not motion-interpolate to 60: blades, particles and ice shards break up. If the Ealdholt
village is used at all, re-shoot it at 24 through its frame-by-frame hook rather than dropping every fifth frame of
the 30 fps file (judder on its slow orbits), and re-render the story films at 1080p from their projects rather than
upscaling the 720p game copies. A 60p delivery is honest only if the gameplay is re-captured at 60 with the same harness
(1000/60 ms per frame, 2.5× the frames, on the creator's GPU machine) and the 24 fps story inserts are dropped or
accepted without `--strict-cadence`.

## 7. Network, GPU and paid services

- **Cinetic Studio scripts need none of them.** No script opens a network connection (`urllib.parse` in `sound.py`,
  `listen.py` and `review.py` only parses links); the four HTML players (`assets/*.html`) reference no external URL;
  `fx.py` is CPU only; `stage.py` mentions a GPU only as advice for heavy 3D. No paid API anywhere. `evals/studio.py`
  ran fully offline.
- **Network is needed for:** downloading any catalogue recording (scottbuckley.com.au, incompetech.com, kenney.nl,
  bigsoundbank.com, commons.wikimedia.org, archive.org; freesound.org needs an account), Cinetic's example films and
  launch master (GitHub releases), and pip installs (done).
- **Not needed and not used:** the Cinetic 2 Remotion kit (`skills/cinetic`), which needs Node 22, npm packages,
  a Chromium headless shell download and Remotion's own licence terms.
- **A browser** is needed to use the HTML review, pair, listen and rehearsal pages; none exists in this session.

## Proof files (private, git-ignored)

- `out/cinetic-py` (wrapper), `out/venv/`, `out/syslibs/` (libEGL), `out/fonts/{Cinzel-var.ttf, Archivo-var.ttf}`
- `out/cinetic-proof/out/{FX.png, FX.mp4, pace.json, type.png, type-archivo-cinzel.png, lettering-options.png}`
- `out/cinetic-proof/fx-on-footage/{fx_on_footage.py, fx-on-footage.png, fx-on-footage.mp4}`
- `out/cinetic-proof/rough/{rough.mp4, rough60.mp4, edit.json, cues.json, listen-cues.json, pace.json, review/,
  review-strict24/, review-strict60/, rehearsal/, look/, survey/, pair/, movement.json}`
- `out/cinetic-proof/{listen/, score/cyning/, mixes/}`, logs `fx_preview.log`, `evals-studio.log`, `lettering.log`
