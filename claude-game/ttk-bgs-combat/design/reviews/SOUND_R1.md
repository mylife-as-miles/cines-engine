# Sound review, round 1 (independent; effects and score, voice not yet in)

A fresh reviewer, without the makers' notes, judged `audio/sfx/review/`, `audio/score/review/` and the combined proxy
`audio/review/full_exchange.wav` with earshot (CLAP z, forced choice, p_real, timeline) and measurements. The bar is
8.5. Sheets: `sound_r1_hit_ladder.png`, `sound_r1_sheet_full_exchange.png`, `sound_r1_sheet_intro.png`.

| Axis | Score | Pass | Rests on |
| --- | --- | --- | --- |
| Impact feel | 5.5 | no | light hits read as crisp punches (z +3.9 to +4.0); escalation flat (momentary max light −31.9, medium −30.9, heavy −29.9, ult −28.9 LUFS; peaks fall as tiers rise); heavy hits and KO read as kick drum (forced choice 91 %, 96 %); guard reads as snare; guard-break 97 ms attack; Tome ult no match (z +1.5); page-flurry, cyclone-turn/slice, book-open do not read as paper/book |
| Sync | 6.5 | no | effects: 93 % of 15 contacts within 40 ms, all 11–35 ms late (silence at file starts); intro: 56 % of 23 cues within 40 ms, grid ~35 ms late, no onset at the cuts at 3.733, 4.667, 5.133 s; ultimates' biggest accents 100–133 ms after the impact frames |
| Score | 7.0 | no | reads as a produced orchestral battle score (z +3.6 to +4.3, p_real 0.87–0.98); tempo and tuning right; Exam not clearly G minor and −10 cents; loop pulse weak (clarity 0.27) and each wrap drops ~5 LU |
| Mix | 5.5 | no | music under voice falls to ~22 dB below it (9 dB duck on a −9 dB bus); at the Tome impact the effect is 5.7 dB (low) and 7.6 dB (1–4 kHz) **under** the score; heavy hit's crack only +3.7 dB over music |
| Cohesion | 6.5 | no | magic tones on D-minor notes; impact lows at G#1–C#2 and the KO near A♭1, a tritone against the score's D; effects dry mono, score 1.3–2.3 s tail; in the full mix hits blur into the score's percussion |

## Fixes asked (most damaging first)

1. **Tome impact**: the game plays only the first 133 ms of `ult-oblivion-1` at frame 173 and it peaks at −19.6 dBFS. Put a complete impact in those 133 ms; leave a hole in the score on that frame. Target: the loudest combat event, ≥ 6 dB over the jabs and ≥ 6 dB over the music at 1–4 kHz, "massive impact" z ≥ 3.
2. **Escalation and identity**: 8–10 dB of momentary max from light to ultimate, peaks rising per tier; a 1–4 kHz crack on heavy and KO (kick-drum forced choice < 30 %); a hard short guard (z ≥ 3); guard-break attack ≤ 10 ms plus a shatter.
3. **Paper and book**: page riffles, page snaps, a cover slap (z ≥ 3 for "pages fluttering", "heavy book opening"); book-open in the capture within 6 dB of the voice or 150 ms clear of the line.
4. **Score hit points**: intro grid 35 ms earlier and drums on the three missing cuts (≥ 80 % within 40 ms, every cut ≥ 7 dB over the bed); each ultimate's biggest accent on its impact frame (173 / 132 / 154), the Tome split across its hit-stop.
5. **Bus balance**: duck music 3–6 dB, not 9; effects up 4–6 dB so heavy and ultimate hits reach the voice ±3 dB; a loop whose wrap does not drop 5 LU.

Proxy artefacts, not problems: the silent tail of `full_exchange.wav`, the Tome cue started on frame 2, the loop
starting at bar 1, no theme return after the cue.

Only a human ear can judge: the motif's memorability, orchestration realism, the defeat cue's muffle, the Exam's
harmony, character fit, the anime stylisation of the hits, stereo placement in game.

## Orchestrator's actions

- Mixer: music duck 9 → **5 dB** (`storm/mixer.mjs` `DUCK.depth`).
- Foley: fixes 1–3, the effects half of 5, effect lows tuned to D/A, files starting on their transient, one shared
  short room baked into the effects for cohesion.
- Composer: fix 4, the score half of 1 and 5, a clearer G minor in the Exam, a stronger pulse in the loop.
