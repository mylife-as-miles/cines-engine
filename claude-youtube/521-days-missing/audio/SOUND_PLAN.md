# 521 Days Missing: sound plan

Every bed, effect and silence in the film, on the voice clock, by chapter and line id. Written 3 December 2026 by the
sound session from the script's Audio / cutting notes (`design/script/SCRIPT.md`), the stage list
(`scenes/agent_loop/stages.json`), `design/DECISIONS.md`, the house sound reference (`sound.md`) and the last film's
accepted mix (`../prize-that-became-a-prison`, v3.7).

| File | What it is |
| --- | --- |
| `audio/cues.json` | The data: the clock's holds, the mix settings, the beds (spans on line anchors), the effects, the silences, the stage-to-bed map. |
| `audio/score/placements.json`, `audio/SCORE.md` | The working score (synthesised here) and its stop-downs; the package for a real score. |
| `audio/sfx/*.flac`, `audio/sfx/plan.json`, `audio/sfx/check.json` | The nine beds and three effects made locally (Stable Audio, the clock in numpy), every take's prompt and seed, the rejected takes and why, and the earshot checks. |
| `audio/tools/mix.py` | The mixer (`--help`). `audio/tools/sfx_gen.py` makes and finishes the sounds; `audio/tools/score_synth.py` the score. |
| `audio/LISTEN.md` | What only a human ear can judge, with times in the proof. |

## The clock

The edit's clock is the voice clock (`tools/assemble.py`): each narration line starts where the one before it ended,
its speech then its 0.45 s pause, plus any hold. Every sound here is anchored on a line id ("03.02", "03.02@0.45",
"03.02$", "03.02h", +/- seconds), so a re-cut moves it. `audio/tools/mix.py` reads `design/edit/EDL.json` when it
exists; until then it builds the same clock from `audio/vo/scratch/lines.json` and the holds below.

**Holds the sound asks the cut for** (copy into `design/edit/cut.json` "holds"; each comes after the line's own
0.45 s pause):

| After | Hold | Why (the script) |
| --- | --- | --- |
| 02.07 | 0.5 s | "Hold half a beat after" the line that ends on "gone". |
| 03.02, 03.03 | 0.8 s each | "Leave space after each allegation." |
| 06.07 | 1.5 s | "A held silence at the disclosure that she could not leave." |
| 07.01, 07.02 | 0.6 s each | "One clean beat for each hand-off." |
| 09.05 | 2.0 s | "Music swells only after the line establishing safe recovery": room for it to begin. |
| 12.05 | 1.05 s | "Hold 1.5 seconds of silence before final two sentences" (0.45 + 1.05). |
| the end | 12 s tail | "Let the final note decay naturally." |

With these, the working clock is **13:07** (12:55 of narration and holds, then the tail).

## What the sound does

- **Few, quiet effects.** Two placed sounds in thirteen minutes, a far car passing (02.08) and patrol cars on gravel
  (09.01), 28 to 30 dB under the voice. Everything else is the room of each place. (A far door in the courtroom was
  dropped: all three takes read as a hit. A real clock in the kept bedroom was made but is not placed: the score's
  ticking texture is chapter 2's ticking, and two tickings fought.)
- **Every place has its own air.** Nine beds, one per kind of place, quiet (20 to 28 dB under the voice) and
  loop-ready, crossfaded 0.4 s at each change. Three abstract stretches (the game table and the chain, in 06, 07 and
  11) have no room on purpose: there the score and an air floor carry. The air floor (noise 60-900 Hz at -60 LUFS)
  runs under the whole film, so nothing is ever digitally dead.
- **The lake opens and closes the story's time**: the shore at dusk on 29 May 2025 (02.01), at first light under
  "found alive" and the last note (12.04 to the end).
- **Silence is used twice**, with the room kept 6 dB down (the author's rule from the last film: no digital silence):
  the held silence after 06.07 and the 1.5 s before 12.06. The score's own stop-downs are in `SCORE.md`.

## What is never heard (the script's and the author's rules)

- No fake radio, 911, call or video-call audio; no recreated voices; no notification, message or ringtone sounds
  presented as real. The phone, the game and the call are silent; the narration carries them.
- No splash for the phone in the river, no door breach, no gavel, no sirens, no impacts or stingers on any reference
  to abuse (chapters 3 and 8 sit on room tone).
- No game sounds: the game never sounds like anything, and nothing makes it sound heroic.
- No walla or crowd anywhere (it read as chanting in an earlier film).

## Beds

Levels are pre-master LUFS with the narration at -18 (a bed at -44 sits 26 dB under the voice); beds dip a further
3 dB while the voice speaks. Times are on the working clock.

| Ch | Lines | Working time | Bed | LUFS | Stage | Why |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | 01.01-1.0 to 02.01 | 0:00.0-1:03.1 | `amb_meeting_room` | -44 | call_room | "Muted room tone": the field office's room on the night of the call. |
| 02 | 02.01 to 02.02 | 1:03.1-1:07.4 | `amb_lake_dusk` | -40 | lake_town | 29 May 2025, Garden City: the lake shore at dusk. |
| 02 | 02.02 to 02.06 | 1:07.4-2:04.1 | `amb_house_night` | -46 | girl_room | A phone that goes silent, belongings left behind: the family house, near silence. |
| 02 | 02.06 to 02.08 | 2:04.1-2:16.9 | `amb_canyon_river` | -38 | canyon_river | Logan Canyon: the river; it carries on through the half beat after "gone". |
| 02-03 | 02.08 to 03.02@0.4 | 2:16.9-2:35.8 | `amb_desert_wind` | -43 | desert_road, house_exterior | The vehicle continued toward Oregon; the house in the high desert. |
| 03 | 03.02@0.4 to 03.05 | 2:35.8-3:09.2 | `amb_basement_hum` | -45 | basement_room | "Including in the basement": the allegations sit on this hum alone. |
| 03 | 03.05 to 03.07 | 3:09.2-3:25.1 | `amb_desert_wind` | -43 | house_exterior | The distance: a place nobody could locate. |
| 03 | 03.07 to 03.08 | 3:25.1-3:27.6 | `amb_house_night` | -46 | girl_room | "A week. A month. Then a year." |
| 03-04 | 03.08 to 04.04 | 3:27.6-4:00.0 | `amb_office_night` | -45 | search_desk | The search had not stopped: the sheriff's office at night, the FBI's leads. |
| 04 | 04.04 to 04.05 | 4:00.0-4:06.1 | `amb_house_night` | -46 | girl_room | On one side, family still searching. |
| 04-05 | 04.05 to 06.01 | 4:06.1-5:29.3 | `amb_basement_hum` | -44 | basement_room | On the other, a teenager who believes the search has ended; the phone. |
| 06 | 06.01 to 06.02 | 5:29.3-5:42.2 | none | | game_table | The abstract game table: score and air floor only. |
| 06-07 | 06.02 to 07.03 | 5:42.2-6:54.8 | `amb_bedroom_fan` | -44 | gamer_room | The other player's desk at night, through the disclosure and the hand-offs. |
| 07 | 07.03 to 07.07 | 6:54.8-7:34.6 | none | | the chain | The chain of links. |
| 07 | 07.07 to 07.08 | 7:34.6-7:48.7 | `amb_office_night` | -45 | search_desk | The FBI receiving a tip. |
| 07-08 | 07.08 to 08.05 | 7:48.7-8:33.3 | `amb_meeting_room` | -44 | call_room | The call; under 08.02-08.03 this room is all there is. |
| 08 | 08.05 to 08.06 | 8:33.3-8:40.5 | `amb_office_night` | -45 | search_desk | Months of leads. |
| 08 | 08.06 to 08.09 | 8:40.5-9:00.4 | `amb_meeting_room` | -44 | call_room | Direct contact; a reason to act. |
| 08-09 | 08.09 to 10.01 | 9:00.4-9:55.9 | `amb_desert_wind` | -43 | desert_road, house_exterior | Officers went to Huntington; the traffic stop; low under the swell. |
| 10 | 10.01 to 11.01 | 9:55.9-11:08.6 | `amb_courtroom` | -45 | courtroom | An empty courtroom's air. |
| 11 | 11.01 to 12.01 | 11:08.6-12:05.0 | none | | the chain | All nodes lit: the piano and the air floor. |
| 12 | 12.01 to 12.04 | 12:05.0-12:26.3 | `amb_house_night` | -46 | girl_room | The kept room again. |
| 12 | 12.04 to the end | 12:26.3-13:06.8 | `amb_lake_dusk` | -41 | lake_town | Found alive: the lake at first light, through the silence and the last note. |

When the shot plan settles, `mix.py --beds picture` takes each shot's room from its stage instead (cues.json
`stage_beds`; the house exterior shares the desert wind; the game table has none), cut with the picture.

## Effects

Peak levels are pre-master dBFS (the narration peaks near -6 there); effects are not ducked.

| Ch | Anchor | Working time | Sound | Peak dB | Why |
| --- | --- | --- | --- | --- | --- |
| 02 | 02.08@0.05 | 2:17.3 | `sfx_car_pass` | -28 | "The vehicle continued toward Oregon": one car, far off, passing and gone. It stands for him; nothing closer. |
| 09 | 09.01@0.2 | 9:06.7 | `sfx_gravel_arrive` | -30 | Patrol cars rolling to a stop on the gravel shoulder, idling: the arrival, not a breach. |

## Silences

| Ch | From | To | Working time | Kind |
| --- | --- | --- | --- | --- |
| 06 | 06.07$ | 06.08 | 6:36.1-6:38.0 | Room 6 dB down, effects and score out: the held silence after "could not leave". |
| 12 | 12.05$ | 12.06 | 12:43.4-12:44.9 | Room 6 dB down, effects and score out: 1.5 s before the last two sentences. |

## The sounds (made here, free)

Stable Audio 3.0 Small SFX on this machine's CPU through audio.cpp (8 steps, guidance 1.0, two threads), one take
each first; prompts and seeds in `audio/sfx/plan.json`; checks in `audio/sfx/check.json` (earshot's forced choice
against named alternatives; pass: at least 60 % and twice the best alternative). Retakes (seed + 1000, a sharper
prompt) for the four that failed: the courtroom (read as music; the retake passes at 95 %), the bedroom fan (read as
an aircraft engine twice; kept for the ear), the gravel (read as footsteps; the third take passes at 99 %), the door
(drum, gunshot, explosion; dropped). The room tones are also ridden toward their median level (`steady` in the plan:
Stable Audio's takes swelled and knocked, the fan by 17 dB). Beds finished to 48 kHz,
loop-ready (2 s equal-power seam), -24 LUFS with the true peak at or under -3 dBTP; effects trimmed to their onset,
-1 dBFS peak, 0.15 s fade-out (sound.md 3). Licence: Stability AI Community License.

| Sound | Stage | Made from |
| --- | --- | --- |
| `amb_meeting_room` | call_room | an empty office meeting room at night, air-conditioning hiss |
| `amb_lake_dusk` | lake_town | small waves lapping on a pebble shore at dusk, a light breeze |
| `amb_canyon_river` | canyon_river | a fast mountain river over rocks in a deep canyon |
| `amb_house_night` | girl_room | a family house at night, near silent, a refrigerator in another room |
| `amb_basement_hum` | basement_room | a furnace's low hum in a concrete basement |
| `amb_bedroom_fan` | gamer_room | a desktop computer fan in a quiet bedroom at night |
| `amb_office_night` | search_desk | a small office at night, fluorescent hum, ventilation |
| `amb_desert_wind` | desert_road, house_exterior | cold wind across open high desert, sagebrush |
| `amb_courtroom` | courtroom | a large empty courtroom's air |
| `sfx_clock_tick` | girl_room | **made in numpy** (the Stable Audio take had no tick): a wooden escapement click once a second, a 10 s loop. Not placed. |
| `sfx_car_pass` | canyon / road | one car passing slowly on a distant road at night |
| `sfx_gravel_arrive` | house_exterior (afternoon) | a car driving slowly on gravel, tyres crunching (third take) |
| ~~`sfx_door_far`~~ | courtroom | dropped: drum, gunshot, explosion in three takes; no file kept |

## Mix and master

`<python with numpy> audio/tools/mix.py` (see its `--help`): the narration at -18 LUFS; the beds and effects as
above; the score from `placements.json`, raised 8.5 dB and ducked 16.5 dB under the voice (0.8 s down, 1.2 s up,
0.25 s look-ahead, lines closer than 0.8 s one duck); stop-downs and silences; the air floor; the master at -14 LUFS
integrated with a look-ahead limiter; with `--m4a`, the AAC copy (256 kb/s, 48 kHz) measured and the ceiling lowered
until its true peak is at or under -1.5 dBTP. The report lists the loudness, the true peaks, every minute's loudness
(the quietest and the loudest), any digital silence and the music's level against the voice.

The proof: `mix.py --lines 01.01-02.08 --out out/audio/test_ch01_02.wav --m4a out/audio/test_ch01_02.m4a`
(results in `audio/LISTEN.md`).
