# Shared brief for every agent on "521 Days Missing"

## The film

A 14-and-a-half-minute investigative documentary for YouTube, from the author's script (`design/script/SCRIPT.md`,
`design/script/script.json`): a girl who vanished from a small town in Utah, at fifteen on 29 May 2025 was found alive in
Huntington, Oregon, 521 days later, after she used a Wi-Fi-only phone to play an online game, told another young player
she was being held, and that player's parent called the FBI. Settled choices are in `design/DECISIONS.md`: read both
first. The shot plan, when it exists, is `design/SHOTPLAN.md`.

**Target: the level of fern's and LEMMiNO's documentaries.** The channel's last film is next door
(`../prize-that-became-a-prison`): its `design/REFERENCES.md` studies what fern does, `design/boards/*.jpg` show the
house look, and its `scenes/stages/*.py` are working stage modules to learn from (read, never edit). Craft references
for procedural Blender work: `/home/user/leonxlnx/` (koi-pond-keycap, cube-to-cafe-racer, mechanical-moon, ink-dragon:
their `mats.py`, lighting, bevel habits) and `/home/user/apekshik/anyscene` (practical-light-first lighting, haze,
grounding checks). The studio handbook is `/home/user/cines-engine/.claude/skills/cines-engine/references/`
(`claude-blender.md`, `claude-youtube.md`, `sound.md`, `environment.md`).

**The look.** The channel's investigative noir: a lit island in the dark, deep but readable shadows, desaturated cold
blue-grey, practical lights that glow and spill, slow composed frames. People are matte stone statues (MakeHuman
bodies, blank statue eyes, sculpted hair), so the picture reads as reconstruction without any label. This film's one
colour is **amber, and only on the signal**: the phone's screen glow and what it lights, a router's lamp, the
connection line and lit links that the graphics add. Everything else stays cold. No red accents.

## Hard rules (the author's, and the script's "protect the survivor" boundary)

- **The survivor is a minor.** Never her face. Never her name, anywhere: not in a frame, a file name, a comment, a
  commit or a report. Never a photograph of her, never a missing-person poster. In 3D she is at most a small statue
  figure seen from behind or as a silhouette, hood up or hair down, with no facial features in frame from any camera.
  Nothing that stages abuse, restraint, fear played for effect, a rescue "as filmed" or a reunion.
- **The other child is never shown** (an empty chair, a headset, a lit screen stand for them). The parent is an adult
  statue seen from behind or in silhouette. Neither is ever named or placed in a real town.
- **The accused is a real, unconvicted man.** He is never built as a figure. A vehicle's lights and a closed door stand
  for him. Nothing in a frame says or implies guilt.
- **No real brands, logos, insignia or interfaces**: phones, laptops, cars, apps, police and federal agencies are all
  generic. The game in the story is real, but the picture never copies it: no crewmate shapes, no logo, no copied
  interface. Plain board-game pawns and an original lobby stand for "a game".
- **No legible text anywhere in 3D**: signs are blank, screens glow blank (or carry a flat colour), plates and papers
  are blank. Story typography and screen contents are added later as graphics. **No on-screen labels, citations or
  source credits ever**, even where the script's directions ask for them.
- **No invented evidence**: no fake chat bubbles, no fake screenshots, no fake radio or 911 audio, no real address or
  recognisable copy of the real house.
- **No paid generation and no asset downloads** unless your task says so: no Tripo, fal, Higgsfield, vidIQ, ElevenLabs,
  Gemini or Lyria calls. Use the props listed below, MakeHuman clothes, and geometry you build in Python.
- **Write only your own files** (your task names them). Never edit `noir-kit/*`, `scenes/shoot.py`, `scenes/people.py`
  (unless you are the cast agent), another agent's stage, or anything under `../prize-that-became-a-prison`.
- **Do not commit or push**; the lead does. Never kill a process you did not start.

## Conventions for stage modules

- Blender 5.3 as a Python module:
  `BPY=/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/bpyenv/bin/python`,
  always run as `$BPY -I`. Import `bpy` before `bmesh` / `mathutils`. Metres, Z up, floor at z = 0.
- A stage is `scenes/stages/<stage>.py` (helpers `scenes/stages/<stage>_*.py`) with `CAMERAS`, optional `EXPOSURE`, and
  `build(cast=True)`; see `scenes/shoot.py`. A camera is
  `dict(loc=(x, y, z), aim=(x, y, z), lens=35, focus="object name" or None, fstop=4.0)`, optionally `exposure`.
  A stage may read dials from the environment for variants of one set (for example `TIME=night|dawn|afternoon`),
  with a default, and say so in its docstring.
- Set parts: `noir-kit/setkit.py` (`reset`, `mat`, `emission`, `tiles`, `wood`, `box` with bevel, `cyl`, `sphere`, `arc`,
  `area_light`, `haze`, `camera`, `render`; `screen_frame_metadata` and `plate_optics` give a screen's or a page's
  corner positions for the graphics). Every edge that catches light gets a real bevel.
- **People only through `scenes/people.py`** (this film's cast; ask in your report if you need someone it lacks).
  Underneath are `noir-kit/cast.py` and `noir-kit/rigged.py` (`pose_figure`). Build at the origin facing -Y, then move
  the holder empty. Never scale a Rigify rig directly; scale a parent.
- Props you may load with `noir-kit/props.py` `load(name, size, axis, loc, turn_deg, sat, val, hue, rough_add)` from
  `noir-kit/assets/props/`: `laptop` (0.33 long), `desk-lamp` (0.55 z), `file-folders` (0.34 long), `kitchen-table`
  (0.76 z), `dining-table` (1.8 long), `dining-chair` (0.95 z), `visitor-chair` (0.82 z), `judge-chair` (1.25 z),
  `gallery-bench` (2.0 long), `microphone` (0.45 z), `reception-desk` (1.1 z, chunky: background only), `bunk-bed`
  (1.95 long), `peaked-cap` (through `cast.hat`, pass a dark rgb). Generated models face no fixed direction: check each
  one's front before placing. Everything else (houses, vehicles, roads, terrain, phones, routers, furniture) you model
  in Python, at real sizes, with bevels and believable materials. A vehicle seen at night is a dark body with correct
  proportions, lit lamps and wet highlights; do not model a recognisable make.
- **Screens and pages that graphics will fill**: give the object a clear name (`screen_laptop`, `screen_phone`,
  `page_main`), keep it flat and unobstructed in at least one camera, let it glow as an emissive surface that lights
  what is near it, and return its corner pixels through `frame_metadata(cam, scene, res)` as the last film's
  `evidence_table.py` and `tim_desk.py` do (`setkit.screen_frame_metadata`), so `shoot.py` writes
  `final_<cam>.corners.json` beside the frame.
- Exposure: light every stage so its exposure sits near -2.0 to -1.0, never by greying the props. Judge colour on the
  graded frame (`*_graded.png`, the film's grade: desaturated, cool, vignette, grain).

## Lessons already paid for (the last film's critiques): get them right first time

- **Lit island, not fill.** A big bounce flattens everything to mid grey. Light with practicals (lamps, screens,
  windows, headlights, a light under a door) and let the rest fall into deep but readable shadow. Do not let the grade
  crush to pure black the things that tell the place (the far wall, a horizon, a window).
- **Practicals glow and spill.** A screen or lamp is an emissive surface plus a weak light in front of it; its bezel is
  darker than its face.
- **No clipping.** Flat glossy tops under a lamp clip to a white lightbox: raise roughness, angle the light.
- **Materials up close.** Painted block shows mortar lines, wood shows grain along its length, fabric shows weave,
  paper is matt and slightly warm, asphalt has aggregate and a worn line. No streaky noise.
- **Garments read as skin unless dark.** `people.py` renders cloth at 0.4 of its written colour with specular 0.2 and
  roughness 0.85; keep to its helpers.
- **People are not clones**: vary height, build, age, hair, tint and pose; give each a visible action; hands rest on
  things with a bent elbow and curled fingers, never hover. **Every hand in frame must show the arm or sleeve it
  belongs to** at the framing the camera uses: a hand with no forearm reads as placed. Check hands enlarged.
- **Framing.** A clear subject; do not cut feet or heads at the frame edge; no bright fitting cut by the edge; no big
  flat grey slab in the foreground; a wide must not look like a toy (not square-on, far back and centred: get low,
  use depth, foreground and atmosphere).
- **Scale and grounding.** Real sizes; nothing floats or intersects; contact shadows under everything.

## Rendering (4 CPU cores shared by everyone; there is no GPU)

- Render **only** through `scenes/shoot.py`, which holds a machine-wide lock so renders queue:
  `cd /home/user/cines-engine/claude-youtube/521-days-missing && $BPY -I scenes/shoot.py -- <stage> <cam|a,b|all> out/stages/<stage>/<name>.png --res 960x540 --spp 24 [--nocast]`
  Look at the PNGs with the Read tool. Use `--nocast` while working on the set.
- A render can wait 10 minutes or more for the lock: give every `shoot.py` command a Bash timeout of 1,800,000 ms (or
  run it in the background and wait), and never treat waiting as a failure. Never run two Blender processes yourself.
- **At most 16 renders per agent run.** Previews at 960x540, 24 samples. Finals for review: `--res 1280x720 --spp 64`,
  named `final_<cam>.png` (the graded copy is written beside it). Use `all` or a comma list to render several cameras
  in one build.
- Disk is tight (about 2.3 GB free for everyone, as of 18 December): keep only your final frames (raw and graded) and at most three previews; delete
  the rest as you go, and never write `.blend` files or EXR passes. If `df -h /` shows under 1 GB free, stop rendering and say so.
- **No depth or Z passes, no parallax layers**: the edit moves each still with a plain push, drift or tilt (the author rejected
  depth warps on the last film). Register paired renders (night and day, dark and lit) by keeping the camera, lens and seed fixed.
- If your stage module already exists (an earlier run was interrupted on 4 December), read it first and continue it.

## Final report (short, structured where a schema is given)

Your cameras and the beat each carries, the final frame paths (graded and raw), what you built, known weaknesses, and
any helper problems. Say plainly what you did not check.
