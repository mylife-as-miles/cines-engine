# How I Made One More Christmas

*How I Made One More Christmas*, by Osita Miles. A 5:24 explainer for YouTube, animated in code in the look of *How We
Make Films with Claude* (`claude-youtube/making-of-cines-engine`), about how *One More Christmas*
(`ai-film/one-more-christmas`) was made with Claude. That film is 90 seconds of 2D cel animation continuing a 3D trailer,
made for the CapCut Seedance 2.5 4K "Wanted: Gingerbread" challenge. The explainer covers the brief, the switch from 3D to
2D, the twelve reference sheets, the auteur prompts, the takes made with Seedance 2.5 4K in CapCut Video Studio, the edit
and the review that caught the wrong ending, and the score written in code. The film's real sheets, prompts and clips play
on screens inside the drawing.

## Watch

**The video:** `out/omc_1080p.mp4` (1920×1080, 24 fps, 5:24; −14.0 LUFS, true peak −2.2 dBTP). It opens with a 10 s cold
open of the film, then the narration, then an 8 s end screen. `out/omc_1080p_subtitled.mp4` is the same video with the
captions burned in (the same words and times as the .srt; the sound copied untouched). Renders are not in git.

**To rebuild it** (from this folder):
1. `bash tools/media/omc.sh`, then `for x in c01_03 c04_05 c06_07 c08_10; do bash tools/media/$x.sh; done`. These cut the
   sheets, stills and clips from the film into `out/media/` (they need `ai-film/one-more-christmas`'s own renders and
   `source/`, which are not in git).
2. `python3 design/script_src.py` writes the script (`design/SCRIPT.md`, `audio/vo/script.json`).
   `uv run --no-project --with soundfile --with librosa python tools/narrate_gemini.py` voices it with Gemini TTS (voice
   Leda), one request per chapter, cached in `out/vo/chapters/`, and joins the chapters. The join applies the script's
   `cut` and `air`.
   - `… --words` (with `torch` and `transformers`) times every word with Whisper small.en.
   - `python3 -I tools/fix_words.py` puts the script's spellings back.
   - `node tools/film.js sync --force` hands the word times to the engine.
3. `uv run --no-project --with numpy --with soundfile python tools/score_bed.py` writes the music bed
   (`out/score/omc_bed.wav`). Its turns are pinned to the narration's words.
4. `node tools/cuesheet.js` and `node tools/inserts.js` list every sound and every film clip on the clock.
5. `uv run tools/build_mix.py --name omc_mix` makes the mix (`out/mix/omc_mix.wav`, stems, `report.json`), and
   `uv run tools/check_mix.py` checks it.
6. `node tools/export.js out/omc_picture.mp4 --workers 3 --crf 18 --maxrate 12M --no-audio` renders the drawn picture.
   `python3 tools/inserts.py out/omc_picture.mp4 out/omc_picture_inserts.mp4 --crf 18 --maxrate 12M` lays the film's
   clips into their screens.
7. Mux: `ffmpeg -i out/omc_picture_inserts.mp4 -i out/mix/omc_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k
   -ar 48000 -shortest -movflags +faststart out/omc_1080p.mp4`.
8. `python3 -I tools/make_captions.py` writes the captions and chapters (`publish/`).
9. `uv run --no-project --with pillow python tools/burn_captions.py` burns them in (`out/omc_1080p_subtitled.mp4`); add
   `--preview --sheets` for a fast burn and check sheets of every caption (`out/subs/check_*.jpg`). Where each caption sits
   is a table in the tool, set by looking at every caption on the picture.

**For upload** (`publish/`):
- `description.txt` (with the chapters) and `upload.md` (titles, pinned comment, settings).
- The captions: `how_i_made_one_more_christmas.en.srt` and `.vtt`.
- `chapters.txt`.

## How it is built

- **The script** (`design/script_src.py` → `design/SCRIPT.md`, `audio/vo/script.json`): ten narrated chapters, 734
  spoken words. Every fact comes from `research/01_one_more_christmas.md`, which cites the film's own files and commits.
- **The voice:** Gemini TTS, voice Leda (the author's choice). The narration is the clock: every shot and sound is
  anchored to a spoken word.
  - Two clauses that turned out not to be true were cut from the reading in its pauses (`cut`), with no new paid take.
  - Two pauses were opened (`air`) so the film's own sound plays alone.
- **The look:** the earlier explainer's flat-cartoon kits and engine (`kit/`, `src/`, `film/engine.js`), its graphics
  (`film/mk.js`, `mk_a.js` … `mk_j.js`) and its round-2 standards: one studio, one author's chair (the author is never
  drawn), moving clips on the dark monitor, stills on cream prints, text at least 48 px and never before its word.
- **The sequences** (`film/seq/C00_cold.js` … `C10_end.js`): one per chapter, written by four agents from the team note
  (`design/ENGINE_NOTES.md`). Each was checked on strips and full frames.
- **Real video in the cartoon:** a shot declares its clip (`clips: [...]`), the engine draws the screen, and
  `tools/inserts.py` lays the video in after the render, so the drawn picture stays deterministic.
- **The sound:** the narration; a bed written in code (`tools/score_bed.py`); the series' effects library; the film's own
  sound under its clips (`audio/CREDITS.md`).
- **What went wrong and what it taught:** `design/LESSONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `design/` | DECISIONS, LESSONS (what went wrong and what it taught), the script (`script_src.py`, `SCRIPT.md`), `ENGINE_NOTES.md`, the first picture review, the style frames (`style/`) |
| `research/` | The fact sheet every line of the script comes from |
| `kit/`, `src/`, `film/` | The series kits and engine; `film/seq/` this video's eleven sequences; `film/seq_examples/` the earlier explainer's, kept as examples |
| `audio/` | Script and word times (`vo/`), effects (`sfx/`), the sound map, the score plan, CREDITS |
| `tools/` | Narration, word fixes, media scripts, score, cue sheet, inserts, mix, export, frames and strips, captions |
| `publish/` | Description, upload notes, captions, chapters |
| `out/` | Media cut from the film, renders and mixes (ignored by git) |

## Credits

- **Written and directed by** Osita Miles (the film, its story and every decision in it).
- **Script, animation, sound and mix of this explainer:** Claude, from the film's own record.
- **Narration:** Gemini TTS, voice Leda. **Music:** written in code. Effects: `audio/CREDITS.md`.
