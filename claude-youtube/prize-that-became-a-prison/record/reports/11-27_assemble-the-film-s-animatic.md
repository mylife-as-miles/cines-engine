# Assemble the film's animatic

*Helper report, 2026-11-27 20:29 UTC*

I've built and checked the first full animatic. It runs **12:08.95** (17,495 frames), not the script's 12:55. The `lines.json` scratch narration landed at 23:33 with all 101 lines, so the cut is timed on those measured line lengths. That voice reads faster than the script assumed: 157–174 words a minute in chapters 0–6 and 128–137 in chapters 7–9. With timing estimated from word counts the cut came to 12:53.5, so the difference is the voice, not the edit.

**Checks.** H.264 High, 1920x1080, 24 fps, video only, about 13 Mb/s, 1.18 GB. Frame count matches the EDL. The automatic checks found no black frames, no frozen runs of 12 frames or more, and no red outside the seam pieces. I looked at contact sheets at one frame every 2 s and frame by frame around every cut, plus some full frames. I have not watched it in playback.

| Ch | Title | Starts | Length | Shots |
| --- | --- | --- | --- | --- |
| 00 | Cold open: Overweight | 0:00 | 94.1 s | 30 |
| 01 | The winner | 1:34 | 92.8 s | 18 |
| 02 | Eighteen days | 3:07 | 45.3 s | 13 |
| 03 | The gift | 3:52 | 57.1 s | 16 |
| 04 | Yes | 4:49 | 68.4 s | 20 |
| 05 | Three years | 5:58 | 63.0 s | 12 |
| 06 | The sentence | 7:01 | 60.5 s | 14 |
| 07 | The wait | 8:01 | 85.5 s | 16 |
| 08 | The father | 9:27 | 56.0 s | 8 |
| 09 | When? | 10:23 | 106.3 s | 18 |

**Changes during the session:**
- **Republished plates and tools.** About 24 plates and the type, map, seam and split tools were republished while I was rendering. I made the shot cache notice that: a shot or graphics clip is re-made when any plate, tool or texture it depends on is newer.
- **Reel 7 clips re-made.** Every reel 7 clip turned out older than its current tool, so all graphics are re-rendered with today's tools; the EDL gives the exact command behind each clip.
- **New plates used.** I used the two new plates: `void_stage/dawn_close` for the sentence card and "Deceived", and `inspection_room/handbags_touch` for the officer's hand on the tote.
- **Shop window.** The Hong Kong shop window now shows other bags on purpose, so it no longer stands in for the gift.
- **Three new document shots.** These are pages of Tim's statement with a line lit: the excess-weight fee, the emails he handed over, and Gene's service. Their files are in `design/edit/shots/`.

**Five biggest picture problems the author will see:**
1. **Gene is in no plate.** Chapter 1's family and all of chapter 8 play on the empty dining room. The planned cut from Gene in his chair to the empty chair can't happen, and chapter 8 is the weakest chapter.
2. **Nothing moves inside the frame.** Every shot is a still with a 2–8 % push. It reads as a moving slideshow, and the cold open's median shot is 3.0 s against the planned 1.6–2.4 s.
3. **Prison costume continuity.** Dawn wears the short-sleeved top at the courtroom dock and in the visiting room. The void plates have the long-sleeved uniform the decisions require everywhere in prison, so the cut alternates between outfits.
4. **The tote changes colour.** Since the 23:13 purses republish, the split frame (04-10, 04-13) shows a mustard tote beside a brown one, so "the same tote" doesn't read. The fix belongs in `gfx/split.py` or the plates.
5. **A small, soft plate pool.** 79 plates cover 165 shots; Dawn in the void, Tim at the witness table and the inspection bags each recur three or four times. Most plates are 1280x720 upscaled, and four shots are tighter framings of a plate. They look soft beside the 2560 plates.

Smaller points:
- The Void Stage is 12 % of running time against the 20 % target.
- The emails line on Tim's statement is small on a phone.
- The water glass on Tim's witness desk refracts into what reads as a figurine.

**Stand-ins (17, all listed in `EDL.md`).** Gene's shots (dining and chair) and the new cameras not built yet: `profile`, `motifs`, `entries`, `kitchen_over`, `tickets`, `envelope_high`, `pool`, `divide`, `cell_floor`, `blinds`, void `chair` and `reverse`. Four framings are tighter crops of existing plates. No picture was invented.

**Script rows changed.** I added holds for the chapter titles and a breath before each second "Yes". I moved the seam trace and cut-away onto "hidden in those linings", and dropped two supers that repeated what was already on screen. Each change and its reason is listed in `EDL.md`.

**For the sound session:** `EDL.json` has each voice line's start time on this clock. The mix should place the lines there.

**To re-run** (with the graphics Python): `tools/assemble.py time`, then `render --jobs 3`, then `join`, then `sheets`. The cut plan `design/edit/cut.json` is the one file to edit; re-running `time` re-times everything from it. Cached shots are reused unless their parameters or dependencies changed.

You committed a snapshot of these files at 23:13; the current `design/edit/` files and `tools/assemble.py` have changed since and are not committed. Render caches take 5.3 GB in `out/film/shots` and `out/film/pieces`.

Files are in /home/user/cines-engine/claude-youtube/prize-that-became-a-prison:
- out/film/animatic_v1.mp4
- out/film/animatic_v1.srt (191 cues, sidecar only)
- design/edit/EDL.json
- design/edit/EDL.md
- design/edit/cut.json
- tools/assemble.py
- out/film/sheets/ (contact sheets and `checks.json`)
