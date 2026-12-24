# The Prize That Became a Prison: sound plan

Every sound in the film, on the script's clock. Written 27 November 2026 by the sound session from
`design/script/SCRIPT_V2.md` (each chapter's Sound column, "How it hooks", the intensity map), `design/REFERENCES.md`,
`design/DECISIONS.md` and the house sound reference (`.claude/skills/cines-engine/references/sound.md`).

| File | What it is |
| --- | --- |
| `audio/cues.json` | The cue sheet: direction rows, bed spans, effects, silences, drops, levels. The house mixer's shape (`fps`, `cues[]` with `t`, `sound`, `weight`, `align`), plus each item's chapter, row and offset. |
| `audio/score_plan.json`, `audio/SCORE.md` | The score: motifs, key map, arc, 15 placements, 12 ready Lyria prompts, cost. **Not generated** (waits on the author's go). |
| `audio/sfx/*.wav`, `audio/sfx/INDEX.md` | The effects and beds made free and locally, with how each was made, its earshot verdict and its licence. |
| `audio/tools/retime.py` | Moves every cue, bed, silence and score placement when the edit gives the rows new times. |

## Status

| Part | State |
| --- | --- |
| This plan, the cue sheet, the score plan | Done. |
| Effects and beds (36 sounds) | Made locally: see `sfx/INDEX.md` for which are done and which still want a human ear. |
| Score (9 Lyria generations planned) | **Waiting on the author's go**: about USD 0.72 planned, USD 1.44 at most (see `SCORE.md`). Also needs a Gemini key on this machine. |
| Narration | Another agent (`audio/vo/`). Its takes fill `voice[]` in the cue sheet. |
| Mix and master | After the narration and the score exist (steps at the end). |

## The clock

- Times are SCRIPT_V2's script clock in seconds: 0:00 to 12:55 (775 s), 24 fps (the film's graphics run at 24).
- The script times the cold open's rows; chapters 1 to 9 give only a chapter start. Inside those chapters each row was
  placed by the length of its lines at the script's pace (about 150 words a minute in exposition, 120 to 135 in the last
  three chapters). **Every item carries its chapter, its direction row (`04.03` = chapter 4, third row of its DIRECTION
  table) and its offset from the row's start**, and a cue also names the word or action it sits on (`anchor`). When the
  edit exists, write each row's real start to a small JSON map and run `python3 audio/tools/retime.py ROWS.json`.
  Before the edit, the narration's scratch read (`audio/vo/`, with each line's measured length in its `lines.json`, per
  `audio/VOICE_PLAN.md`) is the best source for those row times.
- One conflict in the script: the cold open's heading says 0:00-1:30, but its own rows put the title on the peak at
  1:37 and a 4 s decay after it. This plan follows the rows: chapter 1 starts at **1:42**, on the silence, and keeps
  its 3:05 end. The edit decides.

## What the sound does

- **Few, quiet effects.** 26 placements of 16 sounds in 12:55, about one every 30 s, all at 11 to 24 dB under the
  voice (the author's taste, sound.md 2). Only one sound is allowed to be big, and it is heard twice: **one low impact**
  at DEATH SENTENCE / 2017 (1:10) and at "death sentence" (7:30), tuned to the score's D. **Nothing at "life".**
- **Every place has its own air.** 19 beds, quiet (22 to 36 dB under the voice), loop-ready, one per kind of place,
  so no shot is digitally dead; an air floor at -60 LUFS runs under the whole film, even under the total silence.
- **A sound drop before every turn** (the script's rule from the reference study): the fee, YES, the linings, the
  sentence, "Deceived", Gene's death, "It was hers". 27 silences and drops in all, never more than 88 s apart.
- **Silence is the loudest sound.** The pulse stops dead on "Yes." (0:33); everything stops at the discovery (5:31);
  the clock stops on "worse" (7:18) and again on the cut to the empty chair (10:48), where the film goes **totally
  silent** for 6.5 s (score, room tone and clock all out), "He never saw Dawn come home." spoken into it, and only the
  void's air returns after it. The question "When would she be released?" also sits in silence: the phone line's hiss
  cuts out under it.
- **Plants and payoffs in sound,** like the picture's: the scale's beep (0:00 and 4:41, the same file at the same
  level), the steel door (0:20 and 5:12), the tannoy (0:09, 0:15 and 5:05), the clock (warm at home in chapter 1, in the
  detention years in chapter 5, at Gene's table in chapter 8), the drone (0:56, and back at 12:32 under YES -> WHEN?),
  and the score's pulse and four-note phrase (`SCORE.md`).
- **No voices, and nothing intelligible.** No walla or crowd anywhere (crowd walla read as chanting in an earlier
  film; the market and the hearing room are footsteps, bags, rustle and air). The tannoy is a generic two-note chime and
  a vowel texture built from a buzz and noise, band-limited to about 600-1100 Hz in a large hall: it reads as a far loudspeaker
  and cannot say a word. Every bed was checked for speech by the AudioSet tagger, and takes that showed it were set
  aside.
- **Small truths.** The tubes in the inspection room and the detention corridor hum at 100 Hz, from China's 50 Hz
  mains, not America's 60 Hz; the visiting-room line carries a faint 50 Hz hum; the impacts and the drone sit on D.

## Levels and loudness

- **Master**: -14 LUFS integrated, true peak -1 dBTP, loudness range 7 LU or more (SCRIPT_V2's mix rule). The two
  reference films measure flat: fern's CIA film -15.6 LUFS with 6.0 LU, the Dark Web film -10.5 LUFS with 4.8 LU. Our
  range comes from the quiet last four minutes and the silences, not from loud effects.
- **The voice is the reference.** Every level in the cue sheet is dB under the narration's short-term loudness while it
  speaks (about -14 LUFS in a -14 LUFS master).
- **Effects** -11 (the impact) to -24 (the far tannoy). Hero cues (story sounds) may be lifted by the mixer if its
  band levelling would bury them; support cues are never lifted. Never two within 150 ms.
- **Beds** -22 (the baggage belt, the street, the rain) to -36 (the evidence table's room). Not ducked: they are set
  under the voice already. Looped with 0.6 s equal-power crossfades from a seeded offset (keep the seed when re-cutting,
  or untouched scenes change); fades as listed.
- **Score** -14 (the cold-open pulse) to -24 dB under the voice, up to the voice's own level only for the title peak,
  which has no voice over it; ducked 9 dB where it competes with the voice; stop-downs instead of ducking at the YES lines.
- **The files** in `audio/sfx/`: effects peak at -1 dBFS; beds sit at -24 LUFS integrated (true peak at or under -3
  dBTP). The mix gains live in the cue sheet, not in the files.

## Chapter by chapter

**00 · Cold open (0:00-1:42).** The belt motor and the scale's soft beep, the terminal behind; no music for 2 s, then
a low D creeps in. The booklet on the laminate. A far tannoy behind the wide; closer as her head lifts, and the pulse
starts under it. The steel door. The pulse under the room, stopped dead on "Yes."; the second YES has only the room.
One second of silence; the pulse rebuilds from nothing under the linings; a dry, close zip on the tote; the void's air
and the drone under her; score and drone cut dead on "were not." 1.5 s of air. One low impact on DEATH SENTENCE /
2017. Rain and wind at the tower. The hearing room, very quiet, near silence after "answer". The title cue builds from
nothing over the montage (carried over it, not cut to its beat), peaks on the title and decays to silence; the cut to
chapter 1 lands on the silence.

**01 · The winner (1:42-3:05).** Chicago through glass; the piano warms. Pencils and paper on the entries. The house:
a low room and a clock. One muted chime as the message lands (an invented mail client, no product's sound). Keys for
the search, paper for the tickets. The gate: the hall and a far boarding chime. 1.5 s of silence.

**02 · Eighteen days (3:05-4:00).** Engine hum; a street in light rain with a tram; the hotel's air conditioner; rails.
The travel pad and its tick, dropping out on "one more gift"; 1 s of silence.

**03 · The gift (4:00-5:05).** A soft hotel room; the market and a shutter; two zips as she packs; the seam, and a small
metallic click as the cut-away closes; a drop, then the same beep as 0:00 just before "Overweight."; the baggage belt's
rollers, and the pulse returning over them.

**04 · Yes (5:05-6:20).** The tannoy, muffled; the door; the pulse stops for each "Yes"; hard stop at the discovery:
1.5 s with nothing but the air floor; the room returns on the split frame; a cold held note under the two meanings and
the route map; the corridor's hum; a door far down the corridor; 1.5 s.

**05 · Three years (6:20-7:25).** No score. The corridor hum; paper (the emails); in the void the clock, very low,
under the rolling years, and it stops on "worse". 1.5 s.

**06 · The sentence (7:25-8:45).** The courtroom's tone, no gavel; a drop; one low impact on "A death sentence";
nothing on "life". Grave strings thinning to one held note; paper for the ministry's sheet; a drop before "Deceived.";
2 s of silence.

**07 · The wait (8:45-10:10).** Rain on concrete (it leads the cut by 1 s); the phone line's hiss; the void and a slow,
distant pulse under the pull back; pen on paper; the hearing room; paper; the desk. Spare piano throughout. 1.5 s.

**08 · The father (10:10-11:10).** The cold house and the clock; spare piano that rings out before the date; a drop;
the line; then the straight cut to the empty chair and **total silence** under "He never saw Dawn come home." and after
it; the void's air returns with the chair alone in its pool.

**09 · When? (11:10-12:55).** Rain at the gate; the line's hiss and spare piano, both cut for the question: silence
under "When would she be released?"; piano again for September 2026 and "Remember the question"; out for "It was
hers." and 2 s; the status line over the void's air alone; the drone returns under YES -> WHEN? and one warm piano note
rings over it; the end card; 2 s of silence.

## The cue sheet

Generated from the same data as `cues.json` (times on the script clock; "dB re voice" is under the narration).

