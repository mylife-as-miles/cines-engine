# THE D-WORD: re-voiced lines (one voice per character)

2 December 2026. The author: "The voices are not consistent ... We can fix this with Higgsfield using seed audio 1.5", then
"Go, 20 credits" for the paid part and "Do this" for the free steps.

## What was paid

Seed Audio 1.5 (`seed_audio_1_5`, generate mode) on Higgsfield, one line per call, each with its character's reference clip
(`audio/voices/ref_*.wav`, sent as 320 kb/s MP3) as `audio_references` and a short prompt: `@Audio 1, <two or three words of
delivery>: "<the line, word for word>"`. 48 kHz WAV. The price follows the prompt's length: 0.32-0.88 credits a line with a
short prompt (a long delivery note cost 1.19 for one line, so the notes were kept to a few words).

- 1 test line (L07), 41 lines, then 10 retakes, then 4 remakes after the independent check (L11 Gary, nearly an octave
  high; L26 Stan, nearer Chaz's voice; L46 Karen, off her voice; L60 Stan, high for the quiet ending): **17.76 credits** in
  all (balance 858.84 before, 841.08 after), inside the 20 approved.
- Retakes were made only where a check found a fault: the voice drifted from the reference (WavLM speaker match), the line
  ran far longer than its slot, or the pitch fell outside the character's range. The better of the two takes is used.
- The chosen takes are kept here as FLAC: `audio/voices/new/LNN.flac` (42 files).

## What was free

`tools/lay_in_voices.py` (read its docstring): each old line taken out of the take's Demucs voice stem with room tone laid
under (`tools/voice_bed.py`), the new line fitted to the old slot (rubberband, formants kept, x0.87-x1.30), tone matched
(+-4 dB), level matched to the old line, peaks held to the old line's, placed from 40 ms before the old start; peaks at most 3 dB over the old line's; L17 lifted 2 dB (the floor's cheer under it). Take 13's
announcer line went back through `tools/pa_voice.py` (4.40-11.04 s). New take sound: `out/voice/revoiced/K0N.wav`;
under its picture: `out/takes/v3/K0N.mov`.

Checks (measured, nobody listened): Whisper small reads 42 of 42 placed lines word for word in the new take sound
(after two fixes: L56 sped up less, x1.12 not x1.27; L21 not slowed). Speaker match to the reference (WavLM x-vector,
cosine): median 0.86 for the old take lines, 0.90 for the new.

Not re-voiced: the 15 lines already in their reference take; Stan's forced laugh in take 5 (X01, kept in take 5's
voice); chatter without clear words.

## The lines

| Line | Take | Who | Text | Old (s) | New (s) | Tempo | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L18 | K05 | Stan | What's funny? | 4.14-4.75 | 4.10-4.86 | x1.00 |  |
| L21 | K05 | Stan | What? | 17.77-18.30 | 17.73-18.07 | x1.00 |  |
| L24 | K05 | Stan | Why would you be getting fired? | 20.54-21.85 | 20.50-22.11 | x1.11 |  |
| L26 | K05 | Stan | Fuck you both. | 25.44-26.27 | 25.40-26.44 | x1.00 | retake (first: 0.73) |
| L54 | K13 | Announcer | Mortality has officially resumed. Thank you for your patience during this unfortunate period of human prosperity. | 4.95-10.73 | 4.91-10.99 | x1.20 |  |
| L55 | K13 | Chaz | Oh, come on. | 11.04-12.54 | 11.00-12.49 | x1.00 |  |
| L56 | K13 | Karen | Back to it! Intake's at one and climbing. | 13.58-15.74 | 13.54-16.33 | x1.12 |  |
| L57 | K13 | Stan | Intake. Name, cause, and please stop crying. | 22.79-25.65 | 22.75-25.91 | x1.08 |  |
