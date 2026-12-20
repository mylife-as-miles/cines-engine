# Crybaby, played in code

Kensuke Ushio's "Crybaby" (*Devilman Crybaby* OST), in Countermelody's piano arrangement on MuseScore (♩ = 72,
B minor, 70 bars), played note for note in code and produced to sound like Ushio's own recording.

```
python music/crybaby/tools/render.py      # -> music/crybaby/out/crybaby.wav (24-bit) and crybaby.m4a (AAC 256k)
CRY_STEMS=1 python ...                    # also out/stems/{piano,strings,sub}.wav (about 140 MB)
CRY_TUNE=1 python ...                     # tuning runs: no m4a
CRY_BARS=3-10 CRY_TRANSPOSE=-2 CRY_OUT=cue.wav python ...   # a film cue: only those bars, at their own times
```

**What is not in git:** `data/notes.py`, the transcription (read from the author's four screenshots of the score),
and `out/`. The arrangement is Countermelody's and the music is Ushio's, so neither is published here. The render is
a cover for private listening. Uploaded to YouTube or elsewhere, it would very likely be claimed for the original.

## How it was made

1. **Notes.** All 70 bars were read off the screenshots: crops of each bar at 3.2× zoom, then checked by eye. They
   are written as sounding pitches (key signature, clefs and 8vb lines applied, ties merged), 1110 notes in all.
   `tools/score.py` loads them and checks that every bar adds up to 4 beats.
2. **The original, measured.** Apple's official 30 s preview of the track was measured locally. Chroma alignment
   against the transcription puts it at bars 41–49, at 72.0 BPM. What the preview shows:
   - a piano whose held notes die away;
   - a bowed or synth low bass that swells in under the block chords (B1 at bar 45 rises over 0.3 s);
   - no drums and no voice (Demucs stems);
   - −15.1 LUFS, LRA 4.7, side/mid −4 dB, a bright, airy top that is sustained rather than spiky.
3. **Performance** (`render.py`):
   - 72 BPM, with breaths at phrase ends and an easing in bars 67–70;
   - a dynamic curve over the whole piece;
   - metric accents, and the melody voiced over its chords;
   - running left-hand notes lighter;
   - rolled chords spread 32 ms per note;
   - 5 ms timing jitter;
   - the pedal changed every bar (every beat in bars 33 and 61);
   - a re-struck key stops its string.
4. **Sound:**
   - TWELVE's sample bank and sample player: Salamander Grand Piano, with a contrabass and a cello section an
     octave up, plus a soft sine sub, under bars 31–34 and 45–62;
   - a bright synthetic hall (RT 4.2 s, airy tail);
   - a linear-phase EQ curve fitted to the preview's long-term spectrum, with boosts stopping at 10 kHz (above that
     the samples hold only their recording's noise);
   - a slow 2:1 glue compressor and a true-peak limiter at −1.5 dBTP;
   - bars 41–49 matched to the preview's −15.1 LUFS.

## Against the original (bars 41–49, the stretch the preview holds)

| | original preview | this render |
|---|---|---|
| loudness | −15.1 LUFS, LRA 4.7 | −15.1 LUFS, LRA 4.8 |
| brightness (spectral centroid) | 961 Hz | 695 Hz |
| sub / low / low-mid / mid (dB share) | −21.6 / −4.9 / −2.0 / −13.8 | −19.9 / −4.9 / −2.1 / −13.7 |
| presence / air / top | −33.1 / −48.7 / −55.4 | −36.1 / −53.8 / −89.1 |
| 4–10 kHz flatness (0 tone, 1 noise) | 0.128 | 0.048 |
| side/mid | −4.0 dB | −3.8 dB |
| attacks against sustained sound | −22.5 dB | −17.8 dB (harder attacks) |

Whole track: 249.3 s (the original is 249.3 s), −15.4 LUFS, true peak −1.4 dBTP after AAC. The limiter takes at most
3.7 dB, and more than 2 dB on only 0.5% of the track.

**Cleaner rather than brighter.** The first version sent to the author also had an exciter, which made the missing
top end by rectifying the piano. Above 4 kHz its distortion was as loud as the piano itself (and 14 dB louder above
8 kHz), and the author heard it as grainy and scratching. It was taken out. The top end is now the piano's own,
lifted only by linear EQ. That leaves it about 5 dB darker than Ushio's above 8 kHz, and nothing above 12 kHz.

The arrangement is not the recording, so the melody sits about 5 dB further forward around 600–800 Hz than in
Ushio's mix. The EQ curve leaves that alone and does not chase single voicings.

## Credits

- Music: Kensuke Ushio, "Crybaby" (*Devilman Crybaby*).
- Piano arrangement: Countermelody (MuseScore).
- Piano: Salamander Grand Piano V3 by Alexander Holm, CC-BY 3.0.
- Cello section: VSCO-2-CE, CC0.
- Contrabass: tonejs-instruments, CC-BY 3.0. All via `ai-film/twelve/audio/score/bank` (see its CREDITS.md).
