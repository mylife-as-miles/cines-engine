# The Weight of Heaven

*The Weight of Heaven*, written by Osita Miles. A short film made with video generation models, cut planned at 6:40 (the author, 25 November; the draft at the Visual Bible's pace ran 14:05): a floating kingdom, sinking under its own weight, is brought down out of the sky by the admiral sent to save it. Eleven scenes (about 140 shots at the 14:05 pace), 2.39:1.

Status: **on hold since 30 November 2026**, at cut v32 (5:15.2, Q01–Q14; `edit/film_v32.md`), the cut planned at 6:40. Q15's three takes are made and its wide was rejected; Q16–Q26 are not made. TWELVE and The D-Word were made in the meantime, and the author's word on 1 December was to "move to another film before we continue weight of Heaven". The reference set: 64 approved images in `refs/`, each with its prompt and verdict under `prompts/refs/`. Takes and renders are only in the ignored `out/` of the machine that made them; the job ids in each package's take log are the way back. To resume, read the last rows of `design/DECISIONS.md`, Q15's verdict in `prompts/Q15.md`, `edit/film_v32.md`, `LESSONS.md` from row 147, and `../MAGI2.md`; what the film taught is in the handbook's `references/ai-film-weight-of-heaven.md`.

## Watch

Cut v32 is `out/review/film_v32.mp4` and everything so far with Q15 is `out/review/film_so_far_with_Q15.mp4` (both in the ignored `out/`).

## How it is built

Treatment, decisions and the film bible first (`design/`), then a reference still for every character, location and recurring prop, approved by the author, then one auteur video prompt per sequence (`prompts/`), 480p drafts with one take each (never completed to 1080p; only MAGI-2 runs at 1080p), selects, an edit list built with ffmpeg, our own sound, and a finish that mattes to 2.39:1, grades, adds grain and sets the supers and title. The handbook is `.claude/skills/cines-engine/references/ai-film.md`; the author's prompt templates are in `.claude/skills/cines-engine/assets/ai-film/`.

## Layout

| Path | What it is |
| --- | --- |
| `design/source/` | The screenplay (third draft) and the Visual Bible (v1), the production's sources of truth |
| `design/TREATMENT.md` | The film on one page: logline, deliverable, look, people, what it never shows, structure |
| `design/DECISIONS.md` | What is settled, what the bible proposes, what is still open, and the film bible blocks for the templates |
| `design/screenplay.txt`, `design/script.json` | The screenplay as text, numbered by `tools/parse_script.py` (Oren's parser): L01–L45 dialogue, A01–A121 action |
| `design/CUT_PLAN.md`, `design/SONG.md` | The 6:40 cut: four montages cut to an original song, four held blocks |
| `design/BEATS.md` | 42 beats in eight movements, as in *My Name Is Oren* |
| `design/SHOTS.md` | 26 generations, Q01–Q26: beats, lines, images to attach, continuity |
| `prompts/` | One auteur prompt per sequence with its take log; `prompts/refs/` the reference-still prompts with chosen job ids |
| `refs/` | Approved reference stills |
| `edit/film_vNN.edl.json`, `edit/I_bell_vN.edl.json` | The edit lists, one per cut (`film_v32.edl.json` is the latest), each with its notes in the `.md` of the same name |
| `tools/env_prompts.py`, `prop_prompts.py`, `char_prompts.py` | Build the location, prop and ship, and character prompts from the author's templates and this film's bible |
| `tools/fal_seedream.py` | Generates on fal (Seedream 5.5, Nano Banana Pro, Nano Banana 2.1), saves previews and logs every take |
| `tools/` | Edit, finish and mix scripts |
| `design/VOICE_BIBLE.md` | How everyone speaks: registers, a Voice DNA paragraph per speaker, delivery, rooms, how the voices are made |
| `audio/lines.json` | Every spoken line, exactly as written, with speaker, scene, direction and room |
| `audio/` | Sound sources and mix |
| `out/` | Generated clips and renders (not committed) |

## Credits

Written by Osita Miles. Visual Bible by Osita Miles. Voices, music, sounds and fonts to be listed as they are made, with licences.
