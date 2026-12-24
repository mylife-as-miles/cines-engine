# One More Christmas

*One More Christmas*, by Osita Miles. "A Christmas fairy tale": a living gingerbread man finds out he is the missing
centrepiece of a Christmas feast, and chooses to help a child over his own freedom. The author's 30 s 3D trailer is the
first act. Two 45 s beats of new 2D cel animation continue it, *Wanted* and *A Place at the Table*, 90 s in all. The
author made them in CapCut Video Studio with Seedance 2.5 4K. It was made in one night, 13 December 2026, for the CapCut
× Machine Cinema "Wanted: Gingerbread" challenge (deadline Sunday 13 December, 07:59 UTC). There is no dialogue. How it
was made is the subject of the explainer `claude-youtube/making-of-one-more-christmas`.

## Watch

The renders are not in git. These were sent to the author:

| File | What it is |
| --- | --- |
| `One_More_Christmas_full.mp4` | The 90 s film, beat 1 then beat 2: 90.3 s, 1920×1080, 24 fps, −16.5 LUFS |
| `One_More_Christmas_90s_4K.mp4` | The same, as a lanczos upscale to 3840×2160 (186 MB). The upscale adds no detail. |
| `One_More_Christmas_Wanted_final.mp4` (+ `_4K`) | Beat 1 alone, after the picture review's recut: 45.1 s, 1083 frames, −16.2 LUFS |

**To rebuild it.** The author's four CapCut downloads go in `source/` (ignored by git; the names below are examples). Then,
from this folder:

1. `bash tools/edit_beat1.sh source/clip1.mp4 source/clip2.mp4 out/b1`. This joins beat 1's two clips with a hard cut at
   24.064 s and pulls the pink glow back to red with `selectivecolor`. It also writes the score
   (`tools/score_beat1.py`) and mixes it about 5 LU under the clips' own sound.
2. `bash tools/recut_beat1.sh source/clip1.mp4 source/clip2.mp4 out/b1/One_More_Christmas_Wanted_45s.mp4 out/b1`. This
   is the recut after the picture review:
   - the ending holds on frame 1048, him facing us;
   - it pushes in on the bakery and the gate;
   - it holds the platter insert 1 s longer;
   - the score is rebuilt on the new clock.
3. `bash tools/edit_beat2.sh source/b2clip1.mp4 source/b2clip2.mp4 out/b1/One_More_Christmas_Wanted_final.mp4 out/b2`.
   This joins beat 2's clips with a hard cut at 22.08 s and mixes `tools/score_beat2.py` under them. It then joins the two
   beats into `One_More_Christmas_90s.mp4` and makes the 4K upscale.

## How it is built

- **The bible is the author's.** `design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf` gives the seven scenes, the
  fifteen-shot edit map, the colour script and the rule of no dialogue. The decisions are in `design/DECISIONS.md`, and
  the story of the night is in `design/REVIEWS.md` and `design/CAPCUT_RUN.md`.
- **Twelve reference sheets** (`prompts/refs/`, `refs/`, `refs/clean/`) were made on GPT Image 2.6 in six waves:
  - three character sheets and a line-up, four places and four props, at 2 credits each;
  - each sheet was checked against its own list of traps before the next wave used it;
  - C00, the line-up, came back too big and was pasted to size by hand for free (`tools/paste_c00.py`);
  - then the author ruled "no more image generations".
- **Prompts in the author's auteur-prompt template.** `prompts/K04_wanted.md` and `prompts/K05_a-place-at-the-table.md`
  are one 45 s package per beat, nine reference sheets each. K04 has 9 cuts and K05 has 7. Each package holds its cut
  list, negatives and take log. The earlier routes (K01–K03 in CapCut, H01 on HappyWan) are kept as written.
- **Generation.** The author ran it in their own CapCut. Each beat came back as two clips of 21–24 s.
- **The edit.** ffmpeg recipes in `tools/`: free fixes only (a recolour, push-ins, holds), each beat joined by a hard cut.
- **The score** is written in code with numpy and a seed, so it comes out the same every time (`tools/score_beat1.py`,
  `tools/score_beat2.py`): a celesta theme, a pizzicato chase and a string pad. The chase stops dead as the gift lands,
  and the score sits about 5 LU under the clips' own sound.
- **Reviews.** Three agents checked the cut before the author saw it: picture alone, sound, and the entry text. The
  picture review caught the wrong ending (`design/REVIEWS.md`).
- **What went wrong and what it taught:** `design/LESSONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `design/` | The author's bible (PDF), DECISIONS, SHOTS, TRAILER (the trailer's intake), COMPETITION (the rules as read), CAPCUT_RUN, REVIEWS, LESSONS, the study references (StillsLab, FrameThrower), `boards/` |
| `prompts/` | The take packages (K01–K05, H01) and `refs/`, the twelve sheet prompts with their run log (`RUN.md`) and the prompts as sent (`sent/`) |
| `refs/` | The twelve sheets as made, and `clean/`, the copies without marks that went to CapCut |
| `tools/` | The sheet fixes (`paste_c00.py`, `clean_scale_bar.py`), the edit recipes and the two scores |
| `source/`, `out/` | The trailer, the author's CapCut clips and the renders, ignored by git |

## Credits

- **Written and directed by** Osita Miles: the story, the trailer, the bible and every generation in CapCut.
- **Footage:** Seedance 2.5 4K in CapCut Video Studio, generated by the author.
- **Reference sheets:** GPT Image 2.6 on Higgsfield.
- **Score:** written in code for this film (no samples).
- **Prompts, edit, mix and records:** Claude, working for the author.
