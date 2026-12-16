# A track after "D.V.M.N."

A standalone track, 3:34, written in code in the manner of Kensuke Ushio's *D.V.M.N. -Theme From "DEVILMAN crybaby"-*, the author's reference (16 December 2026). The notes are original: none of Ushio's melody, bass line or chord order is used. The track belongs to no film.

**Listen:** `out/dvmn_style.m4a` (AAC 256k), or `out/dvmn_style.wav` (24-bit, 48 kHz). Both files are ignored by git; to remake them, run:

```
/root/leonxlnx/earshot/.venv/bin/python tools/compose.py
```

It takes about 1.5 minutes, is free and runs locally.

## What the reference is made of

These were measured on Apple's official 30 s preview, the loud body of the track; the full track runs 3:34 according to the iTunes metadata. The tools were beat tracking, Demucs htdemucs_ft stems, pitch tracking on the bass, chroma, earshot bands, and Whisper on the voice stem, which found no words.

- About 99.4 BPM.
- Mastered as a wall: −8.9 LUFS, LRA 0.9 LU, clipped to 0 dBFS.
- Chopped, syncopated breakbeat drums on a 16th grid, saturated. Boomy at 60–250 Hz and dark above 2 kHz.
- A distorted sub-bass pumping in octave eighths, creeping by semitones around G.
- Dark minor and modal harmony on sustained synths.
- A wordless choir entering on top, at the drums' level.

## The track

It runs at 99.4 BPM in G minor (G major at the end), in 88 bars of 2.41 s. Everything grows from one cell: D Eb D A / Bb A G F#, semitone neighbours around G.

| Bars | Time | Section |
| --- | --- | --- |
| 1–8 | 0:00 | Intro: a low drone, the cell on a glass tine, the choir far off, war drums approaching through a closing filter. |
| 9–16 | 0:19 | Build: the bass wakes on Gm Gm Eb D, the drums open, the cell comes back as a pluck. A beat of silence before the drop. |
| 17–32 | 0:39 | Drop: breakbeat, distorted octave bass, supersaw pads, the choir on top. The riff enters at bar 21; the second loop (Cm Ab Eb D) starts at bar 25. |
| 33–40 | 1:17 | Breakdown: Eb Bb Cm D, the theme on glass and then on the lead, a heartbeat kick. |
| 41–48 | 1:37 | Build: half-time, then the break, the cell on glass and pluck. |
| 49–64 | 1:56 | Second drop, bigger: the riff from the start, a low choir under the high one, the arp running. |
| 65–72 | 2:35 | Bridge: half-time, toms; the choir chants the cell slowly, a tritone over Ab. |
| 73–84 | 2:54 | Last drop: it lifts to G major (G Am F G), then Eb F G. |
| 85–88 | 3:23 | Outro: one last hit; the G major chord rings out; the cell once more, in major. |

Everything is synthesised in numpy except the choir:

- PolyBLEP saws, FM tines, distorted bass, supersaws.
- Synthesised kick, snare, hats, toms, crashes and risers.
- Side-chain pumping from the kick, a drum bus with saturation and EQ, a hall and a room.
- A bus compressor, a section level lane, and a look-ahead true-peak limiter.

The choir is FluidR3_GM's "Choir Aahs" and "Voice Oohs", played by FluidSynth.

## Matched to the reference

Measured on the drops of the master, split by the same Demucs model as the reference:

| | Reference | This track (three drops) |
| --- | --- | --- |
| Bass over drums | +2.6 dB | +2.7 to +4.0 dB |
| Other harmony over drums | +5.7 dB | +4.7 to +6.8 dB |
| Voices over drums | −0.2 dB where sung | −6.4 to −10.8 dB (the choir sings through every drop) |
| Bands: sub, low, lowmid, mid, presence, air (dB) | −10.1, −3.8, −5.0, −8.0, −20.1, −26.5 | within about 2 dB of each |
| Brightness | 1966 Hz | 1885–1996 Hz |
| Loudness of a drop | −8.9 LUFS | −8.4 to −9.3 LUFS |

The whole track measures −10.0 LUFS with an LRA of 7.2 LU, because the intro and the breakdown are quieter. The true peak is −1.2 dBTP on the AAC file. The click scan was clear.

Two notes on the measurements:

- FluidSynth's choir on its own is heard by Demucs as voices (+15.6 dB over "other"). A formant-synth choir was not (−72 dB), and adding vibrato did not help, so the choir stayed. It was brought forward in the mix instead.
- The preview is only the loud 30 seconds. The quiet sections and the song's shape are this track's own guess at the style.

## Credits

Composed and produced by Osita Miles with Claude. The choir samples are from FluidR3_GM by Frank Wen, under the MIT licence.
