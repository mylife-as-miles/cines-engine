# Mutant World

*Mutant World*, by Osita Miles: a 2D hand-drawn anime project made on Kling 4.5 Preview. Its first test is the scene FOOTHOLD · KNOCK TWICE, part 1 of 3, "The body moves first", 1 min 30 s in two 45 s takes. On a ruined field at sunset, Gaku, a mutant heavyweight, beats Lucy to death beside a shelter hatch and walks away. Something in her spine stands her back up.

## State (20 December 2026)

- **Take A (0:00–0:45) is made.** The author made and sent it. My check of it is in `prompts/FH1_take_A.md`: every cut landed at its time, and both lines are spoken.
- **Take B (0:45–1:30) was made by the author as a 480p draft (B1); my check is in its prompt file.** It is in AUTEUR ANIME, the 2D anime template, and is drawn from what take A actually drew: `prompts/FH2_take_B.md`.
- **Part 1 is joined (1:30, sent 20 December):** take A then take B, both upscaled free to 1920×1080 (the author has since rejected the upscale; the 2:14 below is made without it), timed at 24 fps on ones and twos, with a soundtrack made here, in two versions: English subtitles burnt in, and clean, plus an `.srt`. See "The part 1 join" below.
- **Part 2, "ONE HUNDRED PERCENT" (1:30–3:00), is written as two 45 s takes in AUTEUR ANIME.** Take A, `prompts/FH3_P2_take_A.md`, has gone to the author to make. Take B, `prompts/FH4_P2_take_B.md`, is written from take A's planned ending and will be rewritten from its last frame.
- The author has said the project to work on after this is *Bloodmoon*.

## How it is built

- Kling 4.5 Preview, 45 s a take, with no start frame. Take A was text to video; take B adds six reference images cut from take A.
- The takes' own voices; every effect and bed made here (`audio/CUES.md`): Stable Audio on the CPU and numpy, no music. Score and lettering would be added in the edit.
- Prompts follow the author's AUTEUR template in 2D terms. From take B they use AUTEUR ANIME (`.claude/skills/cines-engine/assets/ai-film/auteur-anime.md`).
- Decisions are in `design/DECISIONS.md`.

## The part 1 join

Rebuild it with:

```
tools/upscale/run_take.sh TAKE_A.mp4 1280 720 A_1080.mp4 A.log     # about 43 min on 4 cores; B: 848 480, 22 min
tools/upscale/run_take.sh TAKE_B.mp4 848 480 B_1080.mp4 B.log
python -I audio/build_mix.py mix --a TAKE_A.mp4 --b TAKE_B.mp4 --out MW_part1_mix.wav   # see audio/CUES.md
python -I audio/build_mix.py original_wind --a TAKE_A.mp4 --b TAKE_B.mp4 --out MW_part1_original_wind.wav
#   then swap the audio: ffmpeg -i JOINED.mp4 -i MW_part1_original_wind.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k OUT.mp4
PY=python tools/join_part1.sh A_1080.mp4 B_1080.mp4 MW_part1_mix.wav OUTDIR                # about 5 min
```

- **Upscale:** Real-ESRGAN `realesr-animevideov3` x4 in bf16 on the CPU, then Lanczos to 1920×1080. Its line work, eyes and the black legs come out crisper than Lanczos alone, and take A (720p) gets the same inked look as take B. It flattens some brush mottling in the sky and smooths far grass a little.
- **Ones and twos (`tools/on_twos.py`):** 2,162 frames in and out, 22 cuts found, 1,261 drawings (14 a second). 343 frames (16%) are on ones, at blasts, hits and background turns; the rest are on twos. Still areas hold dead still. The D-Word's fill and re-inking are left out.
- **Sound, two versions.** The local mix: −16.1 LUFS and −1.5 dBTP measured on the delivered file. At the author's request (20 December), also the takes' original sound with a quiet wind under it (`build_mix.py original_wind`, the wind 14 LU under the takes): −23.1 LUFS, −2.1 dBTP. Whisper small and medium both hear 聞こえたよ and まだ立つ気か in the final mix.
- **Subtitles (`tools/subtitles.py`):** "I heard you." 9.2–10.8 s and "Still want to get up?" 26.7–28.3 s, in white Inter SemiBold, 54 px, low centre, with no speaker names.

## The film so far: part 1 and part 2's take A2 (2:14)

Part 2's take A2 (the author's, made from their own prompt `prompts/FH3_P2_take_A2_author_prompt.md`) joined after part 1 in one pass, from the takes as Kling made them. The author rejected the AI upscale ("Remove the upscaler it's messing up. The video", 20 December): each frame is only resized to 1920×1080 by Lanczos inside `on_twos.py`, which scales and redraws nothing.

```
python -I audio/build_mix.py original_wind_film --a TAKE_A.mp4 --b TAKE_B.mp4 --a2 TAKE_A2.mp4 --out FILM.wav   # about 20 s
PY=python tools/join_film.sh TAKE_A.mp4 TAKE_B.mp4 TAKE_A2.mp4 FILM.wav OUTDIR                                  # about 10 min
```

- **Picture:** 3,226 frames (134.417 s), timed on ones and twos in one pass; part 1's timing is unchanged but for its last three, near-still frames. A2 is fast: most of it is on ones by the same rule.
- **The author's free fixes to A2** (`on_twos.py --swap`, in `join_film.sh`): each impact flash cut to one monochrome frame, the contact held before it; the double Gaku at 20.2 s covered by holding the frame before it for five frames.
- **Sound:** part 1's sound to the sample up to 89.0 s, then the wind crossfades into a second seeded bed at the same level and carries on under A2's own audio, dipping under the line and on the impact frames, and fading over the last 0.5 s.
- **Subtitles:** a third line, "That was ten percent.", 90.90–92.90 s (`subtitles.py --film`).

## The score (20 December): Crybaby from its peak, then the original after D.V.M.N.

Two pieces, each played straight through. The author's notes on the first score, a cue sheet that cut Crybaby and D.V.M.N. into pieces timed to the picture: "Use the dvmn-style original instead of D.V.M.N. ... you are forcing it ... When the action come, you are forcing it again, like it's cutting the flow. Keep the music flowing to the end ... start from the main peak of the Crybaby ... then now proceed to this other DVN style ... and you don't cut the flow."

| Film time | Piece | What plays |
| --- | --- | --- |
| 0:01.4–0:48.25 | Kensuke Ushio's "Crybaby" (Countermelody's piano arrangement, `music/crybaby/`), bars 53–66 | From bar 53's downbeat, the main peak: the second climax (bars 53–62, rolled chords over the low strings), then the tune once more, quietly, over the left hand alone (63–66). Its own key and tempo (B minor, 72), as written. Its last bar ends on the blast, where her body changes. |
| 0:45.8–2:14.4 | "A track after D.V.M.N." (`music/dvmn-style/`, an original), from its start | Its first bar is only a drone fading in, so it starts one bar early, under Crybaby's last bar, and its first notes (the cell on glass) sound on the blast. Then as written, without a cut: the intro under the transformation, the build from 1:05, the drop from 1:24.5 (after the build's one beat of silence) through the standoff and the part 2 fight, and the breakdown from 2:03 to the roof. The film ends 88.6 s into the track, mid-breakdown. |

Nothing inside either piece is cut, reordered, faded to silence or timed to the picture. The only moves are the dips: 15 dB down under each of the three lines, with 1.2 s moves, then straight back. A 0.5 s fade at the very end stops a click. The film's own sound (the takes and the wind) is unchanged under it; one true-peak limiter at −2.0 dBTP goes over the sum. `audio/score/score_cues.py` renders Crybaby's bars with the renderer's cue mode (`CRY_BARS=53-66`, seed 72) and the original with `compose.py` (deterministic), sets each to a level, and mixes:

```
PY=/root/leonxlnx/earshot/.venv/bin/python
$PY -I audio/score/score_cues.py render WORK                       # Crybaby's bars; the original too, if not rendered
$PY -I audio/score/score_cues.py mix WORK FILM.wav OUT.wav         # FILM.wav from build_mix.py original_wind_film
```

**Checks (20 December).**
- Loudness: the film's sound alone is −22.1 LUFS; with the score it is −21.2 LUFS (earshot), −2.0 dBTP, LRA 12.3. The score alone is −25.6 LUFS. The limiter takes at most 0.1 dB.
- Level against the takes (median short-term): Crybaby level with the opening, 3 LU under the beating and 5.5 LU under its quiet ending in the mud; the original's intro 10 LU under the transformation, the build 4 LU over, the drop 10 LU over the quiet standoff and level with the part 2 fight, and the breakdown 7 LU under the street and the roof.
- The handover: the score stays between −43 and −33 dBFS (0.25 s rms) through the blast; there is no gap.
- The three lines: Whisper small and medium hear the same words with and without the score (聞こえたよ, まだ立つ気か, 今ので1割だ). Under them the score is 14, 16 and 9 dB below the film.
- Not yet checked by a person's ear. The place to listen for is the drop under the standoff (1:24.5–1:30), where the music is well over the take.

**Rights.** Crybaby is Ushio's music (*Devilman Crybaby*, 2018) in Countermelody's arrangement: a temp score for the author's own use, very likely claimed if published with the film. The original after D.V.M.N. uses none of Ushio's notes and is the author's to use.

## Layout

| Path | What it is |
| --- | --- |
| `prompts/FH1_take_A.json` | Take A's prompt, exactly as delivered |
| `prompts/FH1_take_A.md` | Take A's log and my check of it |
| `prompts/FH2_take_B.md` | Take B: my choices, settings, the prompt to send, and its log |
| `prompts/FH3_P2_take_A.md` | Part 2, take A: my choices, references, settings, the prompt, checks and log |
| `prompts/FH4_P2_take_B.md` | Part 2, take B: the same, written ahead of take A |
| `tools/on_twos.py` | Times a take on ones and twos at 24 fps, The D-Word's way without its fills |
| `tools/subtitles.py`, `tools/join_part1.sh` | The English subtitles, and the one-pass join into the subtitled and clean 1:30 |
| `tools/upscale/` | The free CPU upscale (Real-ESRGAN animevideov3; the weights are not committed). Rejected by the author on 20 December and no longer used |
| `audio/` | The part 1 soundtrack: cue sheet, prompts and seeds, build script, credits |
| `audio/score/score_cues.py` | The score: Crybaby's bars 53–66, then the original after D.V.M.N., each straight through on the 2:14, and the mix under the film's sound |
| `design/DECISIONS.md` | The author's decisions, in their words |
| `design/SHOTS.md` | The takes and their state |

The takes themselves are the author's files and are not committed.

## Credits

A film by Osita Miles. Picture generated with Kling 4.5 Preview; upscale with Real-ESRGAN (BSD-3-Clause); effects made with Stable Audio (see `audio/CREDITS.md`).

Score: "A track after D.V.M.N.", an original made in code here (`music/dvmn-style/`). Temp score: "Crybaby" by Kensuke Ushio (*Devilman Crybaby*), in Countermelody's piano arrangement, played in code here; not cleared for publication.
