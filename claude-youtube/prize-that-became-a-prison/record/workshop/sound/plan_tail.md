
## Building the mix (when the narration and the score exist)

1. **Voice.** Place the narration takes (`audio/vo/`, another agent) on the clock; list them in `voice[]` of the cue
   sheet (`file`, `start_s`). If the read changes the timing, re-time the rows first (`audio/tools/retime.py`).
2. **Score.** Only after the author's go: generate per `SCORE.md`, check and retune every take, window each placement,
   and render `out/audio/score_bed.wav` with the placements' entries and exits (hard stops are hard).
3. **Beds.** For each bed span: loop its file from a seeded offset with 0.6 s equal-power crossfades, set it to its
   level under the voice, apply its fades; mute what each silence names for its span (`silences[].out`); lay the air
   floor (noise LP 900 / HP 60 at -60 LUFS) under the whole film.
4. **Effects and master.** `uv run ~/bodila51/opus-sound-layer/scripts/mix.py audio/cues.json --out out/audio`
   places each effect by its `align` (peak or start) on `t`, levels it in its band, adds one shared room (0.6 s,
   -18 dB), ducks the score 9 dB under the voice and masters: two-pass loudnorm to -14 LUFS, true peak -1 dBTP; check
   the loudness range is 7 LU or more.
5. **QA.** `qa.py` on the muxed film, earshot `timeline` and `sheet` on the mix with `--cues audio/cues.json`,
   `ebur128=peak=true`, and a person's ear on the list below.

Do not run the mix, a picture render and an earshot or Stable Audio batch at once on this machine (sound.md 8).

## For a person's ear

earshot cannot judge these; a person should:

- **The tannoy** (0:09, 0:15, 5:05): it must read as a far loudspeaker and say nothing. It is built from noise and a
  buzz shaped into random vowels, band-limited to about 600-1100 Hz in a hall; the tagger hears no speech in it (0.00).
- **The fluorescent hum and the phone line**: synthetic beds; the tagger heard music in the hum's harmonics.
- **The total silence** at 10:48 (6.5 s with only the -60 LUFS air floor): it must feel deliberate, not like a dropout,
  on a laptop and on phone speakers.
- **The clock's stops** on "worse" (7:18) and on the cut to the empty chair (10:48): between ticks, no fade.
- **The drone** (73 Hz) on phone speakers: its upper partials carry it there; check it is still felt.
- **The two impacts**: the same weight at 1:10 and 7:30, and nothing at "life".
- Every bed for any voice-like murmur (the tagger heard no speech in any bed that was kept, but a person should listen once).

## Licences (the full list per file is in `sfx/INDEX.md`)

- **earshot** renders (catalogue takes, recipes and the sound bank): free to use, commercial too, no credit needed.
  Catalogue sounds are new takes of public-domain recordings; the bank's sounds are made in code, 15 of them fitted from
  CC0 recordings.
- **Stable Audio 3.0 Small SFX** (through audio.cpp): Stability AI Community License, free under USD 1M annual revenue;
  say so in the credits (`audio/CREDITS.md` when the mix is made, or the YouTube description). Never on screen.
- **Synthesised here** (numpy, `synth_*` takes): made for this film; no third-party material.
- **Lyria** (when made): SynthID-watermarked; credit as generated music.
