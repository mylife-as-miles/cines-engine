# The Murder That Was Never Fiction: the sound

Checked 1 January 2027. Everything here is made on this machine and costs nothing. Nobody has listened to it by ear yet: what was
checked was checked by measurement, and the last section lists what only a person can judge.

## One command

From the film's folder, after any change of time, place, light or words (`GFXPY` is the graphics Python):

```sh
GFXPY audio/tools/parts.py            # edit/cut.json -> out/score/stems_voice/{music,tune,effects,rooms}.wav + stems.json
GFXPY edit/mix.py                     # voices + the four parts -> out/film/sound/whole.m4a, -14 LUFS
```

`edit/film.py` does the second step by itself. There is one mixer, `edit/mix.py`, and it belongs to the edit. It adds; it never dips or
raises a part. All dips, levels and silences are made in `parts.py`, from two files:

| File | What it says |
| --- | --- |
| `edit/cut.json` | the times: every row with `t` and `said`, every shot with its place, light and marks, and the silences. The edit writes it |
| `audio/cues.json` | the sound: how loud each cue is, which room belongs to which place, which effect lies on which shot |

`parts.py` needs under a gigabyte and about 80 s. Music that has not moved is not played again; a completely new cut takes about 4 minutes.
`--only effects,rooms` skips the music. `--tune lullaby` puts tune B where tune A is.

## The chain

| Track | What is done to it, in this order | Level before the last gain |
| --- | --- | --- |
| Narrator | his takes, 70 Hz high-pass, de-esser (`audio/vo/tools/deess.py`), one gain for all lines. No compressor, no equaliser, never stretched | -18 LUFS |
| Real recordings | one gain each, a fade of 12 ms in and 45 ms out. Nothing else: no filter, no cleaning, no effect | -18 LUFS |
| Music and tune | each cue at its own two levels (below) | -20.5 to -29 where nobody speaks, -27 to -34 under words |
| Effects | the loudest moment of each is set; 3 dB less under words; held under -14 dB peak | -24 to -38 |
| Rooms | by place; 3 dB less under words, 6 dB less where the picture leaves a recording that is still playing | -37 to -48, and air at -60 under everything |
| The film | the sum, one gain, a limiter at 48 and 192 kHz, AAC 256 kb/s | **-14 LUFS, true peak at most -1.5 dBTP, measured in the AAC** |

**The dip.** The music goes down 0.25 s before the words, takes 0.35 s for it, and comes back in 0.5 s. A pause under 0.65 s is no pause.
In a longer one it rises a part of the way, and all of the way from 2.2 s on, so that a breath between two sentences does not pump. It
also dips where a line is not recorded yet.

## Silences

`parts.py` checks these itself and writes every fault into `stems.json` under `wrong`.

| Where | What is heard |
| --- | --- |
| Before the title (0.01 to 0.06) | rooms and one effect. No music |
| 2.08, the metal door | the door. No music, no words |
| 2.18, and 3.14 | the street. No music |
| 3.02, "The phone doesn't ring." | the kitchen, two seconds |
| 4.03, his interview | the room. No music |
| The last half second before 4.12 | **nothing at all**, then the cut to gold |
| 4.13, two seconds after Ina Suci's words | the hall. No music, no effect |
| 4.21, "We don't know what it says." | the room, five seconds |
| 4.23, the last picture | the stove, a candle, snow outside |
| Every real recording | the recording. Never music, never an effect |

## The music

One piece, two ideas: a **clock** (low strings and a felt piano, two strokes in a bar of five, no ticking) and **her tune** (`music.py`,
`TUNE`: A `carol` for a solo violin, B `lullaby` for a solo cello). It is written as notes in `audio/score/` and played by recorded instruments.
Levels are LUFS where nobody speaks / under the words.

| Cue | From, to | What plays | Level |
| --- | --- | --- | --- |
| maria | the title to 2.00 | comes in softly with the title. Her tune, plain, then another instrument takes it up. It stops before its last note and the clock is there | -23.5 / -30.5 |
| student | 2.00 to the door | nothing of hers: one plain low line of cellos, later the clock | -28.5 / -34 |
| booked | 2.11 to 2.18 | the same. When she arrives the clock has stopped, and there is one open fifth, her colour | -28.5 / -34 |
| never_found, owner | 2.19 to 2.27 | the low line and the clock | -28.5 / -34 |
| same_night | 2.27 to 3.02 | the hospital's clock becomes the kitchen's: the first two pieces of her tune | -26 / -32.5 |
| he_tries | 3.03 to 3.08b | the third piece gets further | -26 / -32.5 |
| guest | 3.08b to 3.14 | the clock; her highest line when somebody picks up a phone, broken off when they find her | -26.5 / -33 |
| her_name | 3.15 to 3.17 | the last line begins and does not end | -25.5 / -32 |
| books_again | 3.17 to the arrest | the clock, for the last time | -28.5 / -34 |
| four | 3.20 to 4.00 | no clock any more: the first thing she sang, left open | -25.5 / -32 |
| pages | 4.00 to the interview | one soft low note a second after each page has turned | -29 / -34 |
| gold | 4.12 to her last word | everything plays; it stops being careful | -20.5 / -28.5 |
| headlines | 4.14 to 4.21 | what belongs under her tune, without the tune | -26.5 / -33 |
| home | 4.17 to 4.23 | the last line, alone: the only time in the film that it reaches its end | -21.5 / -27 |

Today's times of every cue are in `out/score/stems_voice/stems.json`. In his scenes there are no deep basses, no high metal and no half steps. No
stroke of the clock falls on a cut (`score.py` moves the bar by up to 0.9 s for that). Each note of her tune is measured in the room and
brought onto its line, so no note falls out.

**Are the tunes ours?** Both were compared by program with 206,988 written-down melodies and with every part of 254,077 scores in the
public domain, popular Romanian carols among them, in any key and also in other rhythms. The first two pairs were thrown away because they
came too near to known tunes. Of these two, no eight notes in a row stand in any of them in a like rhythm; the longest run is seven. That
covers what those collections hold, not every song that exists.

The collections were only searched. Nothing of them is in the film or in this repository, and the search files (2.5 GB) are deleted.
`audio/tools/tune_check/build.sh` fetches the same versions and builds them again (it is written from the commands that were used, but has not
been run from start to end); `tunes_idx.py` and `pdmx_scan.py` beside it do the search.

| Collection | From | What its makers say about the terms |
| --- | --- | --- |
| MelodyHub: 221,040 melodies, among them The Session, FolkWiki, the Dutch tune collections, Bach's chorales | huggingface.co, `sander-wood/melodyhub`, version fd08ed84, `train.jsonl` and `validation.jsonl` | MIT; "for research use only", they believe all of it to be in the public domain |
| PDMX: 254,077 scores of MuseScore users, every part's top line (418,651 lines) | huggingface.co, `openmusic/pdmx`, version 1abcc481, `PDMX.tar.gz` (a mirror of zenodo.org/records/13763756) | each score is marked: 210,364 public domain, 43,713 CC0 |
| Folk tunes with Romania and the Balkans | github.com, `syntithenai/abc2book`, version 962838a1, `abcresources` and `scrape` | the program is MIT; nothing is said about the tunes |
| Essen folk songs | github.com, `ccarh/essen-folksong-collection`, version 2d0ca75e | CCARH's own licence: for academic use, not for commercial editions |
| Christmas and Dutch songs | github.com, `AlexKetelaars/SMT-project-C-Christmasify`, version 5b919c7a, `datasets_original` | no licence named |
| The scores inside music21 10.5.3 | pypi.org | the program is BSD; the scores have terms of their own |

Together 267,998 melodies, 206,988 without copies, and the scores of PDMX beside them.

## The rooms

Every shot has the sound of its place and light (`rooms` in `cues.json`; the first line that fits counts). At a cut one goes over into the
next in 0.4 s.

| Place | Heard |
| --- | --- |
| hospital_bay | the air plant, a long corridor. No machine that beeps |
| evidence_table, photo | a quiet room with one lamp; under her photograph a kitchen |
| student_room | a television through a wall: invented voices without a word in them, no programme. It stops dead in 2.10 and in 2.29 |
| teaching_lab, lockers | ventilation; the tubes hum from the moment they wake in the picture |
| her_kitchen | a fridge; at dusk also the street through the shut window, cars that go home; from outside only the street |
| friend_room, suitcase_hall | a warm flat, the street when the door is open |
| shared_hall, plain_room | stairs and pipes, a shut window |
| shared_hall, the landing upstairs | closer and softer than the hall; behind the shut door the hum of the lamp that shines under it, and nothing else: no radio, no voices, no steps |
| drive_night | a damp street and a far road; by day more traffic; in the blue scenes a police car that stands with its engine running |
| pavement, court | wind in a hedge; a large empty room |
| romania_table | a stove, a candle, snow outside; in the early evening somebody lays a table two rooms away |

## The effects

Few and soft, each one something that the picture shows. They lie on a mark of the shot if `cut.json` or `out/clips/marks.json` has one,
else at the second in `cues.json`. Tubes that wake (2.04, 2.08) and the car that stops (1.08) are made for the cut each time, because the
picture sets their times.

Phone on wood (0.02, 2.14, 2.22, 3.12) · coat and a wet road (1.06) · a small car stops (1.08) · a phone turned over (2.07) · the roller
door (2.08) · doors (2.13, 2.19) · a curtain, a far trolley (2.27) · the television goes off (2.29) · a car passes outside (3.01) · a pin
(3.05) · a key (3.09, 3.11) · pages (4.01, 4.07), a folder (4.10), a screen (4.02) · 174 slips of paper (4.14) · a phone laid down (4.15)

**Never:** a scream, a stab, a struggle, a dog, an emergency call, a made-up call or radio, a voice made to sound like a real person, a
ringtone, a siren, a gavel, a heartbeat, drums for danger, a boom, a riser, a whoosh, a hit on a cut.

## Made of what

| What | From | Licence |
| --- | --- | --- |
| Strings, bowed vibraphone, piano | VSCO 2 Community Edition and VCSL (Versilian), solo cello by Karoryfer Samples and bigcat Instruments, played by Kamila Borowiak. `audio/tools/fetch_samples.sh` fetches them | CC0 |
| Accordion and cimbalom, far away | MuseScore_General, played by FluidSynth | MIT |
| Rooms and most effects | made in code, `audio/tools/made.py` | ours |
| Pages, curtain, doors, lock, cup, cutlery | earshot, `audio/tools/sfx.py takes` | MIT |
| Takes that may replace some of them | Stable Audio 3 Small SFX through audio.cpp, `audio/tools/sfx.py gen` (prompts and seeds in `audio/sfx/plan.json`) | Stability AI Community License, as in the last film |

No sound file is in the repository. To make everything again on a new machine: `fetch_samples.sh`, then `sfx.py takes`, `sfx.py made`,
`sfx.py finish`, then the one command at the top.

## What only an ear can judge

1. Tune A or B, and whether it touches without begging.
2. Chapter 2: is the low line calm and plain, or does it say "be afraid of him"? It must not.
3. The notes after the pages in chapter 4: a page that weighs something, or a sting?
4. The cut to gold at 4.12 after half a second of nothing: on loudspeakers and on a phone.
5. The roller door in 2.08: a metal door, or a crash?
6. The television through the wall: nobody may hear a word in it.
7. The music under the narrator: can every word be understood on a phone at low volume?
