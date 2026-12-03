# Team brief: BGS combat sound, score, voice and cutscenes

Every agent on this production reads this file first. The orchestrator (the main session) owns it.

## The job

Project TTK (`/home/user/project-TTK`) is a native WebGPU anime arena fighter. Its BGS fight (Academy Court,
`abuja-blockout/character-lab/arsenal-rig/`, the Storm presentation layer in `storm/`) has:

- **Sound effects** that are all synthesised in code (`arsenal-impact.mjs` `synthesizeImpact`; `storm/intro-sound.mjs`).
  They are thin and toy-like. Replace them with designed sounds made with **Stable Audio 3.0 Small** and checked with
  **earshot**, keeping a coded fallback.
- **No music.** Write an original score the way *THE D-WORD* and *TWELVE* did (cines-engine, branch
  `ccr-0244e8fe-7z8rbw`, `ai-film/d-word/` and `ai-film/twelve/`): note lists in code rendered through a sampler built
  from free recorded instruments (VSCO-2-CE CC0, Salamander Grand Piano CC-BY 3.0, tonejs-instruments CC-BY 3.0), MIDI
  stings, Stable Audio textures, checked with earshot. A checkout of that branch is at
  `/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/ce-dword/` (read-only; copy tools from it).
- **BGS's voice** is CMU Flite robot speech (`scholar-voice/*.mp3`, 24 lines in `arsenal-curriculum-cinema.mjs`
  `scholarVoiceLines`). Replace it with **Fish Audio** voices.
- **Cutscenes**: the Mortal Kombat style pre-round intro (`storm/intro.mjs`, `intro-cues.mjs`, about 8.2 s, a 28-tick
  beat = 128.57 BPM) and the three cinematic ultimates (Tome of Oblivion, The Final Examination, The Theory of
  Everything; `arsenal-curriculum-cinema.mjs`, `storm/camera-cinema.mjs`). Improve their animation and direction
  with the cines-engine handbook.

The bar is **AAA**: it should hold up next to a shipped Storm / Dragon Ball FighterZ / Guilty Gear Strive presentation.
Independent reviewers score every round (rubric below); work continues until every axis is at least 8.5/10 or two
rounds stop improving.

Read the handbook: `/home/user/cines-engine/.claude/skills/cines-engine/SKILL.md`, then `references/sound.md`,
`references/claude-game.md`, `references/environment.md`. The game's own rules: `/home/user/project-TTK/AGENTS.md`
and `docs/production/storm-presentation.md` (hook contract, timing grammar, photosensitivity rules, determinism).

## Where things go

- **Game assets and code**: `/home/user/project-TTK`, branch `ccr-b63ea410-arj1je` (already checked out).
  - Sound effects: `abuja-blockout/character-lab/arsenal-rig/sound/sfx/` (files + `CREDITS.md`)
  - Score and stings: `abuja-blockout/character-lab/arsenal-rig/sound/score/` (files + `CREDITS.md`)
  - Voice: `abuja-blockout/character-lab/arsenal-rig/scholar-voice/` (replace the MP3s, rewrite `CREDITS.md`)
- **Production source** (plans, tools, check logs, notes): `/home/user/cines-engine/claude-game/ttk-bgs-combat/`,
  branch `ccr-b63ea410-arj1je`. `tools/<area>/`, `audio/<area>/` (plans, `check.json`), `design/` (notes, reviews).
  Raw takes go in `audio/gen/` (git-ignored) or the scratchpad, never committed.
- **Scratch**: `/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/<your-area>/`.

## Ownership (do not edit another agent's files; ask the orchestrator in your report)

| Agent | Owns in project-TTK `arsenal-rig/` |
| --- | --- |
| Foley (SFX) | `arsenal-impact.mjs` (audio parts), `sound/sfx/`, new `storm/sfx-*.mjs` |
| Composer (score) | `storm/intro-sound.mjs`, `sound/score/`, new `storm/score*.mjs` |
| Casting (voice) | `scholar-voice/`, `tooling/bake-bgs-scholar-voice.mjs`, the `createCurriculumVoice` function only |
| Director (cutscenes) | `storm/intro.mjs`, `storm/intro-cues.mjs`, `storm/camera*.mjs`, the camera/pose parts of `arsenal-curriculum-cinema.mjs` (not `scholarVoiceLines` or `createCurriculumVoice`), `storm/motion*.mjs` |
| Orchestrator | `storm/mixer.mjs`, `arsenal-viewer.js`, `index.html`, manifests, `TEAM.md`, git |

`arsenal-viewer.js` is the integrator's file. If you need a hook there, make the **smallest** edit: Read the file
immediately before each Edit (others may have changed it), keep the edit to a few lines, and list every edit in your
report. Never reformat or reorder it.

**Do not commit, push, or switch branches.** The orchestrator commits each round. Do not run `git stash`,
`git checkout -- <file>` or anything that discards others' work.

## The shared mixer

`storm/mixer.mjs` (orchestrator): `getMixer(window)` returns one AudioContext with buses `sfx` (-3 dB), `music`
(-9 dB, ducks 5 dB under any `voice`; was 9 until the round-1 review), `voice` (0 dB), `ui` (-8 dB), a glue compressor (threshold -12, knee 12,
ratio 2) and a limiter (-3, ratio 20). Each compressor's automatic make-up gain is taken back (`COMPRESSOR_MAKEUP`),
so the master is **unity below -12 dBFS**, -6 in gives -6.6 out, 0 dBFS gives about -2.9 (measured in Chrome).
`await mix.unlock()`, `mix.preload(urls)`, `mix.play(url|AudioBuffer,{bus,gain(dB),pan,rate,when(s),offset,duration,loop,fadeIn})`
returns `{stop(fade),ready}`, `mix.stop(bus)`, `mix.setEnabled(bool)`, `mix.state()`. Route every new sound through it
so one master and one ducking rule hold. Ask the orchestrator for changes.

Formats: **FLAC 48 kHz** for effects, stings and the intro cue (sample-exact starts, every browser decodes it);
**Ogg Opus** (with an MP3 twin if you can) only for anything over ~2 MB; voice stays **MP3**. Keep the whole
`sound/` folder under 15 MB. Load lazily (preload on the round menu), never block the first frame.

## The machine (4 cores, 15 GB RAM, no swap, no GPU)

Two heavy-job locks. Wrap every heavy command:

- `flock /tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/audio.lock <cmd>` for Stable Audio
  (audio.cpp), earshot, Whisper, demucs and full score renders.
- `flock /tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/render.lock <cmd>` for browser
  captures and long video encodes.

Use `--threads 2` (audio.cpp) and `EARSHOT_THREADS=2`. Run anything over ~8 minutes with `run_in_background` and
wait for its notification (no sleep-polling). Batch earshot through its Python API in one process, not one CLI call
per file.

Tools (installed):

- earshot: `/root/leonxlnx/earshot/.venv/bin/earshot` (Python: `/root/leonxlnx/earshot/.venv/bin/python`, `from earshot import api`). Its own skill: `/root/leonxlnx/earshot/skills/earshot/SKILL.md`.
- audio.cpp: `/root/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli` (if it is not there yet the build is still
  running: `tail /tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/logs/audiocpp.log`; do other
  work first). Weights: `/root/.soundbox/models/audiocpp/Stable-Audio-3-Small-SFX-GGUF/stable-audio-3-small-sfx-q8_0.gguf`
  and `.../Stable-Audio-3-Small-Music-GGUF/stable-audio-3-small-music-q8_0.gguf`. Run `audiocpp_cli --help` for flags;
  the handbook's line is `--task gen --family stable_audio --backend cpu --threads 2 --duration-seconds D --seed S
  --num-inference-steps 8 --guidance-scale 1.0`.
- Python audio: make a venv with `uv` (numpy, scipy, soundfile, pyloudnorm, mido, librosa as needed); `UV_NATIVE_TLS=1` if TLS fails. ffmpeg is installed. fluidsynth can be installed with apt if needed.
- Capture: `CAPTURE_GPU=swiftshader node tooling/capture-storm.cjs OUT --opponent rival --intro --ticks 0:490:14`
  (from `/home/user/project-TTK`; software WebGPU, about 3 to 5 s a tick when the machine is quiet; every tick in the
  range is simulated, so a range costs its length). See its header for `--move`, `--press`.
- Tests: `node --test tests/*.test.mjs` (baseline 335/337; the two failures are pre-existing: texture packs and physics).
  `node tooling/check-flash.cjs OUT` for photosensitivity on tick-by-tick captures.

## Rules that always hold

- Deterministic: no `Math.random()`, no wall clock in anything a capture sees; seed everything.
- Photosensitivity rules in `storm-presentation.md` stay intact; `calm` (reduced motion) keeps working.
- The 60 Hz simulation is authoritative. Presentation never changes ticks, damage or hitboxes.
- Few, designed sounds rather than many: the author found 33 effects in a 4-minute film "too many and too loud".
  Nothing louder than it needs to be; nothing silent that should be heard.
- No recreation of another game's music, sounds, characters or voices. Original work only; no real person's voice.
- Licences on everything: Stability AI Community License (Stable Audio), CC0/CC-BY sample sources, Fish Audio terms.
- Look and listen to your own work before you report. Say exactly what you checked; never claim a listen or a watch
  you did not do.

## Review rubric (reviewers score 1 to 10; 8.5 is the AAA bar)

Sound: **impact feel** (weight, transient, variety, reads as the move), **sync** (lands on the contact tick/cut),
**score** (memorable motif, fits the fight, in key and tempo with the cut, arranged like a real orchestra),
**voice** (character, acting, clarity, consistency across lines), **mix** (balance, loudness, ducking, no clipping,
no masking), **cohesion** (one world: sfx, score and voice sound like the same game).
Picture: **staging and composition**, **camera language** (shot sizes alternate, motivated moves, clean handoffs),
**timing and rhythm** (cuts on beats, holds long enough to read), **character performance** (poses, anticipation,
follow-through), **typography and effects integration**, **clarity and safety** (faces and contacts never covered,
flash limits).

## Report format (end of every round)

1. What you made (paths), what you changed (files, with line ranges for shared files).
2. What you checked and how (earshot verdicts, measurements, sheets you looked at).
3. Your own score against the rubric for your area, honestly, and what would raise it.
4. Anything you need from another agent or the orchestrator.
