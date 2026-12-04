# How We Make Films with Claude

*How We Make Films with Claude*, by Osita Miles. A 21-minute explainer for YouTube, animated in code in the look of the
author's explainer series, about how two films were made with Claude and the `cines-engine` handbook: *The Weight of
Heaven* (a live-action AI film, on hold at cut 32) and *The D-Word: Employee of Eternity* (a finished 2D cel-animated
comedy, 8:44), with two shorter chapters on a documentary built in Blender (*The Prize That Became a Prison*) and a game trailer in code (*Crownfall*). It shows the real material inside the cartoon: takes from both films, reference sheets, prompts as sent,
commands, before-and-after fixes, the mix.

## Watch

**The video:** version 2 is `out/v2/How_We_Make_Films_with_Claude_v2.mp4` (1920×1080, 24 fps, 27:38, 496 MB; −14.0 LUFS,
LRA 3.7, peak −2.0 dBFS: a 12 s cold open, the narration, an 8 s end screen), sent to the author on 4 December 2026. It adds
the four chapters the author asked for that day (animated shorts made in code, the story series, motion graphics, and
teaching Claude a style from a video; see `design/OUTLINE.md`). Version 1 (21:46, 24 chapters) was sent earlier the same
day. Renders are not in git.

**To rebuild it** (from this folder):
1. `for x in a b c d e f g h i j; do bash tools/media/$x.sh; done` cuts the stills and
   short clips from the two films into `out/media/` (needs the films' own `out/` renders, which are not in git).
2. `python3 tools/narrate_gemini.py` voices `audio/vo/script.json` with Gemini TTS (voice Leda), one request per chapter,
   and joins them after a 12 s lead (`out/vo/narration.wav`); `… --words` (in a Python with `transformers`) times every
   word with Whisper small.en (`audio/vo/words.json`); `node tools/film.js sync --force` hands both to the engine.
3. `node tools/cuesheet.js` and `node tools/inserts.js` list every named sound and every real-video insert on the clock.
4. `uv run tools/build_mix.py` makes the mix (`out/mix/making_mix.wav`, stems, `report.json`).
5. `node tools/export.js out/making_picture.mp4 --workers 4 --crf 18 --maxrate 12M --no-audio` renders the drawn picture;
   `python3 tools/inserts.py out/making_picture.mp4 out/making_picture_inserts.mp4 --crf 18 --maxrate 12M` lays the film
   clips into their screens, all 57 in one encode (about 13 minutes on four cores; `--batch N` splits it).
6. Mux: `ffmpeg -i out/making_picture_inserts.mp4 -i out/mix/making_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k
   -ar 48000 -shortest -movflags +faststart out/how_we_make_films_1080p.mp4`.

**For upload** (`publish/`): captions (`how_we_make_films.en.srt`, `.vtt`, from `tools/make_captions.py`),
`chapters.txt`, titles, description, pinned comment. **Thumbnails** in `thumbs/`.

## How it is built

- **The script** (`design/SCRIPT.md`, `audio/vo/script.json`): 23 chapters, about 3,100 spoken words, every claim traced
  to the research notes (`research/01–06`: The Weight of Heaven, The D-Word, cines-engine as a system, the whole git
  history, the Blender documentary, the Crownfall films). The plan is `design/OUTLINE.md`; what was settled with the author is in `design/DECISIONS.md`.
- **The voice:** Gemini TTS, voice Leda (the author's choice). The narration is the clock: every shot and sound is
  anchored to a spoken word.
- **The look:** the series' flat-cartoon kits (`kit/pov.js`, `kit/sets.js`) and engine (`film/engine.js`,
  `film/FILM.md`), copied from *I Told One Person*, plus the making-of's own graphics: `film/mk.js` (screens that hold a
  real still, the corkboard, the prompt document, the Claude Code terminal, the "Copy this" card, real-video inserts)
  and each team member's helpers (`film/mk_a.js` … `mk_d.js`).
- **The sequences** (`film/seq/C00_cold.js` … `C21_end.js`, with `B01_blender.js` and `G01_game.js` after C16), one per chapter, written by a team of six agents from the
  team note `design/BUILD.md`; another made the soundtrack.
- **Real video in the cartoon:** a shot declares its clip (`clips: [...]`), the engine draws the screen's frame, and
  `tools/inserts.py` lays the video in after the render, so the drawn picture stays deterministic.
- **The sound:** the narration; the series' five Lyria 3.5 music takes, moved into one key and alternated by chapter;
  the series' effects library; the films' own sound under the clips that play with it (`audio/README.md`,
  `audio/CREDITS.md`).

## Layout

| Path | What it is |
| --- | --- |
| `design/` | DECISIONS, OUTLINE (chapter plan), SCRIPT, BUILD (the team note), the style frames' source |
| `research/` | The four research notes every fact comes from |
| `kit/`, `film/` | The series kits and engine; `film/mk*.js` the making-of graphics; `film/seq/` the 24 sequences (`seq_told/`, `seq_youve_changed/` are the earlier videos', kept as examples) |
| `audio/` | The script and word times (`vo/`), music takes and plan (`score/`), effects (`sfx/`), sound map, README, CREDITS |
| `tools/` | Narration, word times, media scripts, cue sheet, inserts, mix, export, frames and strips, captions |
| `publish/`, `thumbs/` | Captions, chapters, titles, description; the thumbnails |
| `out/` | Media cut from the films, renders and mixes (ignored by git) |

## Credits

- **Written and directed by** Osita Miles (the two films, their stories and every decision in them).
- **Script, animation, sound and mix of this explainer:** Claude, from the repository's own record.
- **Narration:** Gemini TTS, voice Leda. **Music:** Lyria 3.5 takes made for the explainer series.
