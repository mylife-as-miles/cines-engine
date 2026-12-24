# Mutant World

*Mutant World*, by Osita Miles: a 2D hand-drawn anime project made on Kling 4.5 Preview. Its first test is the scene FOOTHOLD · KNOCK TWICE, part 1 of 3, "The body moves first", 1 min 30 s in two 45 s takes. On a ruined field at sunset, Gaku, a mutant heavyweight, beats Lucy to death beside a shelter hatch and walks away. Something in her spine stands her back up.

**Read first:** `design/HOW_WE_MAKE_IT.md` (the whole process, step by step, with the file for each step) and `design/LESSONS.md` (every mistake made on this film, and the rule it left).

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

## The score (20 December): Crybaby from its peak, then D.V.M.N., each straight through

Two pieces by Kensuke Ushio (*Devilman Crybaby*), each played straight through. The author's notes on the first score, a cue sheet that cut Crybaby and D.V.M.N. into pieces timed to the picture: "you are forcing it ... When the action come, you are forcing it again, like it's cutting the flow. Keep the music flowing to the end ... start from the main peak of the Crybaby ... then now proceed to this other DVN style ... and you don't cut the flow." A second score put the original after D.V.M.N. (`music/dvmn-style/`) in the second place; the author answered "No. Pls bring back the orchestra dvwn...".

| Film time | Piece | What plays |
| --- | --- | --- |
| 0:01.4–0:48.25 | "Crybaby" (Countermelody's piano arrangement, `music/crybaby/`), bars 53–66 | From bar 53's downbeat, the main peak: the second climax (bars 53–62, rolled chords over the low strings), then the tune once more, quietly, over the left hand alone (63–66). Its own key and tempo (B minor, 72), as written. Its last bar ends on the blast, where her body changes. |
| 0:48.25–2:14.4 | "D.V.M.N." (Freontwel's orchestral transcription, `music/dvmn/`), bars 1–24 | From bar 1, its drums ff on the blast, as written in its own key and tempo (A minor, 66): the drums and the low strings' col legno under the transformation (bars 1–4), the ostinato through the HIT and the standoff (5–12), the violins' semiquavers as part 2 starts (13–16), the flutes' run into the tune at 1:45.5 and the tune through the fight, and the choir from 2:01 over the street and the roof. The film ends in bar 24. |

Nothing inside either piece is cut, reordered, faded to silence or timed to the picture. The only moves are the dips: 15 dB down under each of the three lines, with 1.2 s moves, then straight back. A 0.5 s fade at the very end stops a click. The film's own sound (the takes and the wind) is unchanged under it; one true-peak limiter at −2.0 dBTP goes over the sum. `audio/score/score_cues.py` renders Crybaby's bars with the renderer's cue mode (`CRY_BARS=53-66`, seed 72), reads D.V.M.N.'s full render (`music/dvmn/out/dvmn.wav`, or its m4a when the WAV has been cleared for disk), sets each to a level, and mixes:

```
PY=/root/leonxlnx/earshot/.venv/bin/python
$PY -I audio/score/score_cues.py render WORK                       # Crybaby's bars; D.V.M.N. too, if not rendered
$PY -I audio/score/score_cues.py mix WORK FILM.wav OUT.wav         # FILM.wav from build_mix.py original_wind_film
```

**Checks (20 December).**
- Loudness: the film's sound alone is −22.1 LUFS; with the score it is −20.8 LUFS (earshot), −2.0 dBTP, LRA 11.1. The score alone is −24.3 LUFS. The limiter takes at most 0.1 dB.
- Level against the takes (median short-term): Crybaby level with the opening, 3 LU under the beating and 5.5 LU under its quiet ending in the mud. D.V.M.N. 5 LU under the transformation, 5 LU over the HIT stretch and 9 LU over the quiet standoff, then level with the part 2 fight, the street and the roof.
- The handover: D.V.M.N.'s first stroke sounds on the blast (−24 dBFS, 0.25 s rms), over Crybaby's last chord dying away; there is no gap.
- The three lines: Whisper small and medium hear the same words with and without the score (聞こえたよ, まだ立つ気か, 今ので1割だ). Under them the score is 14, 16 and 10 dB below the film.
- D.V.M.N. is read from a fresh 24-bit render (`dvmn.wav`; its m4a came out byte for byte the same as before, so it is the same performance). The mix measures a 16 kHz bandwidth because the takes' own sound stops there (−86 dB at 15 kHz, −132 at 16 kHz); the score runs to 20 kHz.
- Not yet checked by a person's ear. The place to listen for is the ostinato under the standoff (1:24.5–1:30), where the music is well over the take.

**Rights.** Both pieces are Ushio's music (2018) in other people's arrangements. This is a temp score for the author's own use; published with the film, it would very likely be claimed. `music/dvmn-style/` is an original in D.V.M.N.'s manner that could stand in for D.V.M.N.

## The art pass and the master (20 December): FOOTHOLD / Knock Twice

The author shared, from their Drive, a cel cleanup and effects pass made elsewhere on the 2:14 (the score preview, 1280×720, as its source): "FOOTHOLD / Knock Twice". It keeps the 3226 frames and the cut. It adds a contour pass on every frame, new drawings on 1,124 frames (smears, oil limbs, rubble, glass, the six missing tram poses, a redrawn fall), 582 camera moves, seven one-frame monochrome flashes (the yellow impact frame at the blast is now black and white), and a spline resize to 1080p. It comes with its C++ drawing project, a frame log, a one-third-speed before/after reel and a two-part zip of the full-quality picture. Its own soundtrack is the score preview's AAC.

**The master** (`Foothold_Knock_Twice_master.mov`, not in git) is that full-quality picture, copied untouched, with the 24-bit score mix (`audio/score/score_cues.py mix`) as 24-bit PCM: 3226 frames, 1920×1080, 2:14.417.

```
ffmpeg -i Foothold_Knock_Twice.mp4 -i MW_2m14_sound_with_score_v3.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a pcm_s24le -movflags +faststart Foothold_Knock_Twice_master.mov
```

**Master v2 (`Foothold_Knock_Twice_master_v2.mov`): the grip fixed.** Frame 452 was the take's own in-between, morphing two of Lucy's hands into each other, and the pass had painted flat hands, a dark kite shape and a flat wrapped hand over it. No drawing of that frame was clean, so 452 now holds 451, the contact drawing: 450 is the swing smear, 451–452 the contact, and 453–455 the hit, timed as the pass had it, so the sound still lands on 453. Only the GOP holding it (frames 420–467) was re-encoded, with the pass's own x264 settings, and spliced back by packet copy (`tools/splice_gop.py`, whose docstring has the commands). Checks: every frame outside 420–467 and the audio are bit-identical to v1 (framemd5 and md5), the re-encoded frames are 46–49 dB PSNR from v1, the new 452 matches 451 at 63.8 dB, the decode is clean with `-xerror`, and frames 448–456 were looked at full size in the finished file.

**Review of its 22 flagged ranges (stills at full size, 3–4 per range, plus crops; not watched in playback).**
- Fixed in master v2: frames 450–455 (0:18.18), the grip. At 452 the new hard-edged hand and blade sit over the soft original hand, so two hands show; the clean hand is back at 453.
- Worth a look: the catching palm at 2722 is clean but flatter than the frames around it, with zigzag shading. The lifted floor tiles at 2919–2948 are plain boxes, with a stepped shape in the hole under them.
- The smeared, painterly frames (the turn at 2338, the glass and carriage at 2556–2578, the turn under the rail at 2714–2719, the background behind the fall at 3146) are in the takes themselves: the reel's "original" side shows the same smears. The pass draws new sharp shapes over them.
- The contour pass, on three untouched frames against the takes: slightly darker lines (dark pixels up 1 to 3.5 points) and a little smoothing of fine texture in the grass and mud. It is far lighter than the AI upscale the author rejected, but in the same direction.
- The other flagged ranges read cleanly at full size: Lucy's hand, the ground slide, the heel lift, the oil arc, the standoff cut, the three-way separation, the fence plant, the approach to the tram, the oil hook, the tram strikes, the second heel hook, the vertical speed drawing, and the new fall and contact.

**Master v2.1 (`Foothold_Knock_Twice_master_v2.1.mov`): the catching palm and the palm hole.** At 2722 the pass had painted a flat vector palm with zigzag shading over the take's morph frame; the palm is redrawn in code (rounded fingers, one ink line, two-tone shading matched to Gaku's clean drawings at 2724 on), and the heel meets the sleeve. Through Gaku's stabbed palm (2175–2196) Lucy was seen running towards him; she and her oil are painted out, and the hole and the finger gap show only the field, the track and the sky, from a clean plate built from the shot's own frames, until it seals at 2197. The two GOPs holding them (2175–2222 and 2691–2723) were re-encoded with the master's settings and spliced in by packet copy (`tools/framefix/`). Checks: 81 frames differ from v2, all inside those two GOPs; the audio is bit-identical (md5); the 58 untouched frames inside the re-encoded GOPs are 46–49 dB PSNR from v2; no subtitle pixel changed; the decode is clean with `-xerror`; the frames were looked at full size in the finished file. Still weak: the far track and the middle of the field in the hole are painted in and do not move, and the slit's edge at 2195–2196 is slightly jagged.

**Master v3 (`Foothold_Knock_Twice_master_v3.mov`, play copy `Foothold_Knock_Twice_v3_play.mp4`): the gloomy shade pass and the ink flash frames.** Every frame of master v2 goes through the two fixes of v2.1 and then `tools/shade/shade.py`: a cold night grade (navy and violet, with a dim warm last light low on the horizon), the source's own cel shadows deepened with a hard edge only where the drawing has a crisp light-to-shadow boundary, true blacks kept black, skin kept warm, and one grade per shot so nothing pops inside a shot. Held drawings reuse the previous output exactly, and render chunks start on a new drawing, so nothing crawls on a hold. The burnt-in subtitles are put back with `subs.protect2` (the white letters and a dark glow over the graded picture, no fringe of the old colour). On seven hits the frame is replaced by a notan flash drawn by `tools/shade/ink/` (figures solid ink with Lucy's red and a paper rim): 2473, 2493, 2557–2558, 2593–2594, 2878, 2890 and 2910–2911. The smeared shots are graded, not redrawn: three looks over eight review rounds (cel shadow and ink, a hatched cover, a flat cel repaint) never covered the AI smear without wiping out the place or the figures (blind reviews 3, 3, 3 and 2 out of 10 against a bar of 8), so the author chose this free version for now; re-generating the worst five seconds (about 130 frames in 15 stretches) with the video model is the paid alternative. Checks: 3226 frames, 2:14.417; the audio is bit-identical to v2 (md5); the decode is clean with `-xerror`; the first 2420 frames are identical to the full no-flash render and the flashes change only their own frames; contact sheets of the whole film and the flash moments were looked at, but the film was not watched in playback. Build: `python3 -I tools/shade/render.py OUT.mov --shader tools/shade/shade.py --fix tools/framefix/fix_hole/fix_hole.py --fix tools/framefix/fix_catch/fix_catch.py --post tools/shade/ink/flash_only.py --chunks 4` (the catching-palm patch PNG is not committed; `fix_catch/build_patch.py` makes it).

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
| `tools/framefix/` | The frame fixes in master v2.1 (palm hole, catching palm) and the segment encoder; its README has the commands |
| `tools/shade/` | Master v3: the gloomy shade pass (`shade.py`), the renderer (`render.py`), the review-sheet builder, the smear map it reads, and the ink impact frames (`ink/`; `flash_only.py` is the part used) |
| `tools/splice_gop.py` | Replaces one closed GOP of an H.264 master by packet copy, everything else bit-identical (the grip fix) |
| `tools/upscale/` | The free CPU upscale (Real-ESRGAN animevideov3; the weights are not committed). Rejected by the author on 20 December and no longer used |
| `audio/` | The part 1 soundtrack: cue sheet, prompts and seeds, build script, credits |
| `audio/score/score_cues.py` | The score: Crybaby's bars 53–66, then D.V.M.N. from bar 1, each straight through on the 2:14, and the mix under the film's sound |
| `design/HOW_WE_MAKE_IT.md` | How the film is made, from prompt to master v3, and how to rebuild it |
| `design/LESSONS.md` | The mistakes made on this film, and the rule each one left |
| `design/shade_pass/` | The shade pass's shared agent brief, the blind reviews, and every agent's briefs and reports (recovered from the session log) |
| `design/artpass_flagged_ranges.json` | The art pass's 22 flagged ranges, as reviewed |
| `artpass/` | The author's FOOTHOLD / Knock Twice art pass: its C++ drawing project, timing order and frame log, from the author's Drive (its own README says how to rebuild it) |
| `prompts/payloads/`, `prompts/archive/` | The JSON the part 1 prompts were built from; a first draft of take B |
| `edit/`, `edit/timing/` | The subtitles (`.srt`) and the timing sheets of the 2:14, part 1, A2's test and the rejected upscaled build |
| `tools/framefix/fix_grip/` | Master v2's grip fix: pulling the frames, crops, the splice and its check |
| `tools/shade/smear/`, `tools/shade/scan/`, `tools/shade/lookdev/` | The smear map, the first blur scan, and the three looks that failed review (see `lookdev/README.md`) |
| `tools/checks/` | Intake and sound checks: Whisper on the lines, the joined film's sound, A2's analysis |
| `tools/upscale/dev/` | The comparisons made of the rejected upscale |
| `design/DECISIONS.md` | The author's decisions, in their words |
| `design/SHOTS.md` | The takes and their state |

The takes themselves are the author's files and are not committed.

## Credits

A film by Osita Miles. Picture generated with Kling 4.5 Preview; upscale with Real-ESRGAN (BSD-3-Clause); effects made with Stable Audio (see `audio/CREDITS.md`).

Temp score: "Crybaby" and "D.V.M.N." by Kensuke Ushio (*Devilman Crybaby*), in Countermelody's piano arrangement and Freontwel's orchestral transcription, played in code here; not cleared for publication.
