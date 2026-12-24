# How *Mutant World* is made

The whole path from an idea to master v3 of FOOTHOLD / KNOCK TWICE (2:14, 3226 frames at 24 fps), in the order the work happened between 19 and 24 December 2026. Each step names the file that does it. What went wrong along the way, and the rule each mistake left behind, is in `LESSONS.md`. The author's decisions, in their own words, are in `DECISIONS.md`.

The split of work is always the same. The author writes or approves the scene, generates every take on their own account, and judges the result. This session writes prompts, checks takes, and does every free, local step after generation: timing, joins, fixes, grade, sound, score, subtitles and delivery. It never spends the author's credits.

## 1. The scene and the prompt

- **The scene document is the author's.** FOOTHOLD / KNOCK TWICE comes in three parts of 1:30 each ("The body moves first", "One hundred percent", and a third still to come). Each part is cut into two 45 s takes, the longest that Kling 4.5 Preview makes.
- **The template is AUTEUR ANIME** (`.claude/skills/cines-engine/assets/ai-film/auteur-anime.md`), the 2D version of the author's AUTEUR video prompt. The author asked for it on 19 December, in place of the Kling AUTEUR template.
- **A prompt is written in the author's own form when one exists.** For example, take B3 follows the author's GROUND STUDY 04, section for section. It also uses camera words the way the author does: camera height and angle, tracking, fisheye bowing on acceleration, "lock camera" for holds, frame-numbered timing. The 2D drawing words stay. 3D, CG, photoreal rendering, motion blur and frame blending are banned.
- **The audio section opens with the author's two sentences, word for word:** "No background music. Immersive environmental sound design only."
- **Each take gets a package in `prompts/`:**
  - the choices made and why;
  - the model and its settings;
  - the references;
  - the exact prompt to paste;
  - after the take comes back, its log and the check.

  `prompts/payloads/` keeps the structured JSON the part 1 prompts were built from (`build.py` turns take B's source into its send copy). `prompts/archive/` keeps a first draft.
- **References or a start frame, never both.** Kling 4.5 Preview cannot combine them.
  - Part 1 take B used six reference images, all cut from take A. Take A's last frame was reference 1, the master for style, light and place.
  - Part 2's takes use a start frame only: the previous take's last frame, as drawn, at its own size.

## 2. The take comes back: the intake check

The author sends each take as an upload, usually with no words. The check (`prompts/FH*_*.md`, under "Log") covers:

- **The file:** frame count, frame rate and size, read with `ffprobe`.
- **Kling's own cuts,** found by mean grey change at 320×180, and where they fall against the prompt's shots.
- **What each shot shows:** a contact sheet at one frame every 0.5 s, plus full-size frames wherever something looks wrong (a black oval, two Gakus, a face drifting, six legs).
- **The spoken lines:** Whisper small and medium (`tools/checks/whisper_*.py`), compared with the line asked for. `tools/checks/` also holds the checks of the joined film's sound (`film_check.py`).
- **Loudness:** of the take's own sound.
- **The prompt it is judged against:** first ask the author which prompt they actually used.

## 3. Timing on ones and twos

`tools/on_twos.py` times a take the way The D-Word was timed:

- **Twos by default:** each drawing is held two frames, 12 drawings a second.
- **Ones where the whole picture sweeps** (blasts, hits, a turning background), so arcs don't strobe.
- **Still areas held dead still.**
- **No fills or re-inking,** so the painted sky and grass keep their texture.

The frame count and the picture time are unchanged, so the sound stays in sync.

- **Part 1:** 2162 frames in and out, 22 cuts, 1261 drawings. 16% of the frames are on ones.
- **Free picture fixes are frame swaps that keep the length** (`--swap N:F=G`). Part 2's A2 got two of them:
  - each three-frame impact flash cut to one monochrome frame, with the contact held before it;
  - five frames of a doubled Gaku covered by holding the frame before them.
- **Timing sheets:**
  - `edit/timing/MW_film_timing.tsv` is the 2:14 in use.
  - `MW_part1_timing.tsv` is part 1 alone.
  - The `_REJECTED` sheet is the upscaled build the author turned down.

## 4. Size: a plain resize, no AI upscale

Each frame is resized from the take's 720p or 480p to 1920×1080 with Lanczos inside `on_twos.py`. Lanczos redraws nothing. An AI upscale (Real-ESRGAN animevideov3 on the CPU, `tools/upscale/`) was used for the first joins. The author rejected it on 20 December ("Remove the upscaler it's messing up. The video"), and the whole film was rebuilt without it. The upscaler stays in the repo as a record, with the comparison scripts in `tools/upscale/dev/`.

## 5. The join, the subtitles and the film's own sound

- **The join:** `tools/join_film.sh` times part 1's takes A and B and part 2's A2 in one pass, so the cuts between takes are timed as one film. `tools/join_part1.sh` was the 1:30 version.
- **The subtitles:** `tools/subtitles.py` burns them in white Inter SemiBold, 54 px, low centre, with no speaker names. Each line is timed to where Whisper hears it:
  - "I heard you." 9.20–10.80 s
  - "Still want to get up?" 26.70–28.30 s
  - "That was ten percent." 90.90–92.90 s

  A clean version and an `.srt` (`edit/MW_film_en.srt`) are made as well.
- **Sound, as the author wants it:** the takes' own sound, untouched, with a quiet seeded wind 14 LU under it.
  - The wind dips under the lines and on the impact frames, and drops away where the picture is silent.
  - It is built by `audio/build_mix.py original_wind_film`.
  - Part 1 also has a fully local mix: Stable Audio effects on the CPU, numpy beds, and the lines from take A's Demucs vocal stem. See `audio/CUES.md`.

## 6. The score, played in code

The temp score is two pieces by Kensuke Ushio, each transcribed from the author's screenshots of a published arrangement and played in code:

- **Crybaby,** from `music/crybaby/` (the piano).
- **D.V.M.N.,** from `music/dvmn/` (the orchestra, on recorded samples fetched from the npm registry).

The transcriptions are not in git, because the music and the arrangements belong to others. The dev scripts used to read the screenshots and check the renders are in each piece's `tools/dev/`.

`audio/score/score_cues.py` plays them as the author asked:

- Crybaby from its main peak (bars 53–66) up to the blast.
- Then D.V.M.N. from bar 1, starting on the blast, straight through to the end.
- Nothing is cut, reordered or timed to the picture.
- The only changes: 15 dB dips under the three lines, and one limiter at −2.0 dBTP.

It is a temp score for the author's own use. If it were published, Ushio's music would very likely be claimed. `music/dvmn-style/` is an original in D.V.M.N.'s manner that could stand in for it.

## 7. The art pass becomes the master picture

The author shared a cel cleanup and effects pass, made elsewhere, from their Drive: FOOTHOLD / Knock Twice. Its C++ drawing project is in `artpass/`. Its README explains how it rebuilds.

- **What it adds:** a contour pass on every frame, new drawings on 1124 frames, 582 camera moves, and seven one-frame monochrome flashes.
- **The frame log:** `artpass/Foothold_Frame_Log.csv` has one row per frame: source frame, exposure, new or held drawing, overlays, camera, and a Check flag on 22 ranges.
- **The master:** the pass's full-quality picture, copied untouched, with the 24-bit score mix as PCM in a .mov.
- **The review:** the 22 flagged ranges were looked at as stills at full size (`design/artpass_flagged_ranges.json`).

## 8. Frame fixes, spliced in without touching the rest

Each fix is free and local. Each is drawn or painted from the film's own frames, and only the GOPs it touches are re-encoded, with the master's own x264 settings. Everything else stays bit-identical.

| Master | Frames | Fix | Code |
| --- | --- | --- | --- |
| v2 | 450–455 | The grip. No drawing of 452 was clean, so 452 holds 451, the contact. | `tools/framefix/fix_grip/`, `tools/splice_gop.py` |
| v2.1 | 2722 | The catching palm, redrawn in code in the clean drawings' style | `tools/framefix/fix_catch/` (`dev/` has the mask and review steps) |
| v2.1 | 2175–2196 | Lucy painted out of the view through Gaku's stabbed palm, from a clean plate built from the shot's own frames | `tools/framefix/fix_hole/` (`dev/` has every step) |

`tools/framefix/seg.py FIRST LAST module.py out.mp4` encodes a stretch through a fix module, and `splice_gop.py` puts it back by packet copy.

The checks after every splice:
- the frame count;
- framemd5 outside the touched GOPs;
- the audio's md5;
- PSNR of the re-encoded untouched frames;
- a clean decode with `-xerror`;
- the changed frames and their neighbours looked at full size in the finished file.

## 9. The gloomy shade pass (master v3)

The author asked for shade drawn over every frame, gloomy, over the AI blur ("actually draw on each of the frame"), with several agents working in a loop. How it was done:

1. **A shared brief.** Every agent got `design/shade_pass/BRIEF.md`: the film, the helper library, the author's words, the rules (free, local, no neural redraw, deterministic, look at it enlarged) and the machine limits.
2. **The smear map.** `tools/shade/smear/` scores every frame for AI smear on several features, groups the frames into 61 ranges graded 1 to 3 (573 frames in all), and writes `tools/shade/smear_ranges.json`. `tools/shade/scan/blur_scan.py` was the first, simpler blur scan, and it undercounted.
3. **Three looks in parallel,** one agent each:
   - A, cel shadow and ink;
   - B, a pen-hatched cover;
   - C, a flat cel repaint.

   Plus a fourth agent for ink impact frames on the worst smears. Their code is in `tools/shade/lookdev/`. Their briefs and reports are in `design/shade_pass/agents/`.
4. **Blind review every round.** A fresh agent saw only before-and-after sheets built by `tools/shade/review_build.py`, scored a fixed rubric out of 10 against a bar of 8, and named the worst faults. The reviews are in `design/shade_pass/reviews/` and `agents/review_*.md`.
5. **The result.** No look passed over the smeared shots: 3, 3, 3 and 2. What held up every round was a grade that uses the drawing's own cel shadows on clean frames. That became `tools/shade/shade.py`:
   - a cold night grade, navy and violet, with a dim warm last light;
   - shadows deepened with a hard edge only where the drawing has a crisp light-to-shadow boundary;
   - true blacks kept black and skin kept warm;
   - one grade per shot, so nothing pops inside a shot.
6. **The ink flashes.** On seven hits, one or two frames are replaced by a notan flash: solid ink figures with Lucy's red and a paper rim (`tools/shade/ink/flash_only.py`).
7. **The render.** `tools/shade/render.py` runs it all. Chunks run in parallel, each starting on a new drawing, and a held drawing reuses the previous output, so nothing crawls on a hold. The subtitles are re-lettered over the graded frame with `subs.protect2`. The command is in the README.

The author chose this free version over re-generating the worst five seconds (about 130 frames in 15 stretches) with the video model.

## 10. Delivery

- **Two files for every master:**
  - The master `.mov` (H.264 and 24-bit PCM).
  - A play copy `.mp4` with AAC 320k, because many phone players play PCM silent.
- **Checks before sending:**
  - the frame count and duration;
  - the audio's md5 against the last master;
  - a clean decode;
  - which frames changed and by how much;
  - a contact sheet of the whole film and crops at full size.
- **Saying what was checked.** Every message about a delivery says plainly what was looked at, and that nobody here can watch playback.
- **Files under 400 MiB** go to the author with `SendUserFile`.
- **Git holds source only.** Renders, takes, patches cut from the film's frames and audio stay out.

## Rebuilding master v3 from scratch

The masters themselves were on the RAM disk and were lost when the container restarted on 24 December. To make them again:

1. **The takes:** take A, take B and part 2's A2 are the author's uploads.
2. **The picture:** the art pass's full-quality picture is on the author's Drive, as a two-part zip.
3. **The sound:** `audio/build_mix.py original_wind_film` (the film's own sound) and `audio/score/score_cues.py render` and `mix` (the score). The score needs `music/dvmn/` re-rendered (`bank.py`, then `render.py`) and the transcriptions in each piece's `data/`, which are kept outside git.
4. **The master:** mux the picture with the score mix as `pcm_s24le` in a `.mov` (the command is in the README).
5. **Master v2:** splice in the grip fix, as in section 8.
6. **The shade pass:** run `tools/shade/render.py` on master v2, as in section 9. Its `--fix` modules apply the palm hole and the catching palm in the same render (`fix_catch/build_patch.py --fresh` makes the palm patch first).
7. **The play copy:** make it with AAC 320k.
