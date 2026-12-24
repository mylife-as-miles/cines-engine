# Lengthen score, new mix

*Helper report, 2026-12-23 00:26 UTC*

The score and mix for the 368.5 s clock are finished. The film uses the 01:47:59 mix, and it still fits the edit list rebuilt at 02:07:38. I measured no fault in it. I cannot hear, so everything below is measured, plus a speech recogniser run on 16 lines of the m4a.

## 1. Where a viewer could stumble (mildest first, worst last)
1. **158.4-159.6 s, pause before chapter 3.** The music is 10.9 dB below the voice, the thinnest of the long pauses. It can feel empty for a second.
2. **327.6-328.2 s, after the player's last sentence.** The music alone is 21 dB below the voice, the quietest pause after the opening. Then a chord rises about 11 dB just as the narrator starts.
3. **73.0 s, and back at 84.4 s, the girl's mother.** Her open-air recording has almost nothing above 4 kHz. It is the biggest change of sound colour in the film, and the music steps back about 4 dB there. The tree in the picture explains it.
4. **229.6 s, narrator to the other player's mother.** The gap is only 0.25 s, the shortest in the film, and she speaks 4.3 words per second.
5. **289.6-308.4 s, the run-up to "They found her alive."**
   - The voice changes four times in 19 s, with gaps of 0.45-0.58 s.
   - Her two sentences are the fastest in the film (4.5 and 4.4 words per second).
   - They come from two recordings that sound different (webcam, then kitchen).

Places 4 and 5 would need about 0.25 s more air before 06.05r, 08.01r and 08.02r. That is a timing change, so edit list, score and mix would have to be made again.

## 2. New pictures for v2-08-03, v2-08-07 or v2-08-08
Nothing has to be made again if the cut times stay. Those shots have no effect and no picture sound, only open-air wind. Only an indoor picture would need another room: one entry in `audio/cues_v2.json`, then a mix.

## Numbers
| | new mix | old mix |
|---|---|---|
| Loudness | -14.2 LUFS | -14.2 |
| True peak, wav / AAC | -2.0 / -1.8 dB | -2.0 / -1.8 |
| Loudness range | 2.8 | 2.5 |
| Voice, median | -16.4 LUFS | -16.2 |
| Music and rooms under words, below the voice | 14.5 dB (11.0-19.5) | 14.2 (11.0-19.8) |
| In pauses of 0.9 s or more | 8.1 dB (5.1-10.9) | 7.6 (5.1-13.5) |
| First second | 9.3 dB below | 9.2 |

| Real voice | against the narrator around it | music and rooms below it | words recognised |
|---|---|---|---|
| 02.07r | +0.4 dB | 15.6 dB | 31 of 31 |
| 06.04r | +0.1 | 14.8 | 19 of 20 |
| 06.05r | +0.4 | 15.6 | 38 of 38 |
| 08.01r | +0.3 | 15.3 | 24 of 25 (first word misheard) |
| 08.02r | -0.2 | 14.4 | 35 of 35 |
| 08.04r | +0.4 | 15.3 | 23 of 23 |

## What was done in the new places
- **Score, piece one:** 91 bars, landing at 308.58 s.
- **Score, piece two:** 14 bars, last chord at 365.30 s.
- **Old bars:** they keep their notes, and their level on average. A few bars beside the new ones are calmer; the largest change is 4.6 dB softer at 84.8 s.
- **Girl's mother:** three new bars with a slow, low cello. The tree wind is now made in code, and it is dulled under the shots of her room.
- **Player and his mother, 221-239 s:** five new bars with a falling bass, no eighths and no piano melody. The existing room runs on, then almost silent house air under her kitchen and laptop.
- **Before the landing:** four new bars in which the pulse thins out. There is no effect from 08.01r to 08.03; the tyres under 08.02 are gone.
- **08-06b:** one new bar under the player, with a very low ship tone.
- **05-08 laptop:** the neighbouring room runs on.
- **03-02b:** open wind from the road sign on.
- **03-03:** the map tap follows the clip's new start.
- **03-06:** a sharp tick at 108.83 s is removed. `mix.py` now takes single ticks out of every room.

## Files
- **Not committed yet:** `audio/score/placements_v2.json`, `audio/tools/mix.py`, `audio/tools/score_v2.py`.
- **Not in git:** `audio/sfx/amb_tree_wind.flac` is ignored like the other airs. `audio/tools/foley.py leaves` makes it again in seconds.
- **Kept for comparison:** `out/audio/mix_v2_old.m4a` and `.json`. My other copies and test files are deleted.

After any timing change, run these from the project folder (about 4 and 3 minutes tonight):
```
$S/gfxenv/bin/python audio/tools/score_v2.py
$S/gfxenv/bin/python audio/tools/mix.py --edl design/edit/EDL_v2.json --cues audio/cues_v2.json --place audio/score/placements_v2.json --out out/audio/mix_v2.wav --m4a out/audio/mix_v2.m4a --stems --keep-wav
```
To see in seconds whether the finished mix still fits the edit list: `S=<scratchpad> $S/gfxenv/bin/python $S/agents/music/valid.py`

## Open
- **Last tool changes:** both tools changed after the 01:47 mix, to accept the optional passage. I tested them with the score's plan on both clocks and a 26-second trial mix, not with a full run.
- **Optional passage (06.05t1, u, v, w):** no number has to be set. The plan gives 96 bars and the landing at 324.90 s. Its new shots may need their own room entry in `cues_v2.json`.
- **`audio/SCORE.md`, V2 part, is out of date** and is not my file. It should say:
  - piece one: 70.8 bpm, 0:00 to 5:09
  - piece two: 5:12 to the end
  - no effects
  - the measurements from the first table
