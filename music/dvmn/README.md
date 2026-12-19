# D.V.M.N., played in code

Kensuke Ushio's "D.V.M.N." (*Devilman Crybaby* OST), in Freontwel's orchestral transcription on MuseScore
(♩ = 66, A minor, 4/4, 59 bars), played note for note in code. The forces are piccolo, flutes, oboes, clarinets,
four horns, trumpet, trombone, tuba, timpani, toms, two chudaiko, crash and suspended cymbals, tambourine, an SATB
choir and strings.

```
python music/dvmn/tools/render.py      # -> music/dvmn/out/dvmn.wav (24-bit) and dvmn.m4a (AAC 256k)
DV_STEMS=1 python ...                  # also out/stems/ (large: about 85 MB per stem)
DV_TUNE=1 python ...                   # tuning runs: no m4a
```

Needs FluidSynth and the MuseScore General soundfont (`apt install fluidsynth musescore-general-soundfont`), plus
numpy, scipy, soundfile, pyloudnorm and mido. ffmpeg makes the m4a.

**What is not in git:** `data/notes.py`, the transcription (read from the author's 17 screenshots of the score),
and `out/`. The arrangement is Freontwel's and the music is Ushio's, so neither is published here. The render is
a cover for private listening. Uploaded to YouTube or elsewhere, it would very likely be claimed for the original.

## How it was made

1. **Notes.** All 59 bars were read off the screenshots, using crops of each staff group and strips that stack one
   staff across pages. The score is transposed, so everything is written in concert pitch:
   - clarinets and trumpet sound a major 2nd down;
   - horns and English horn sound a 5th down;
   - the piccolo sounds an octave up and the basses an octave down.

   That gives 4786 note events over 23 parts. The harmony is a four-bar cycle, Am | G | F♯ø7 | Fmaj7 → G7, over a
   bass of A G F♯ F G with a G♯ pick-up back to A. The sharps on F♯ and the F natural in the fourth bar were
   checked on the second-violin staff.
2. **The original, measured.** Apple's official 30 s preview of the track was measured locally. Chroma alignment
   against this render puts it at bars 43–51, where the tune returns. The transposition is 0, so the transcription
   is in the original's key. The original is electronic rather than orchestral. Its breakbeat runs at about 99 BPM,
   which is the score's ♩ = 66 felt in triplets.
3. **Sound.** Each section is written to its own MIDI file and played by FluidSynth through MuseScore General:
   - section strings, with tremolo and pizzicato patches;
   - orchestral winds and brass;
   - timpani, choir and taiko;
   - one drum kit per stem (Standard for the toms, Orchestra for the rim, sticks, tambourine and cymbals).
4. **Performance** (`render.py`):
   - a few milliseconds of human timing per part, and seating across the stereo field;
   - a balance per part inside each section;
   - legato overlap on held lines;
   - staccato and accent lengths;
   - a re-struck note stops the one before it;
   - suspended-cymbal and timpani rolls written as single strokes that swell into the bar line;
   - col legno as pizzicato plus sticks;
   - the closing tremolo swells in bar 58 and dies away in bar 59.

   The section strings speak slowly (they reach −6 dB at about 128 ms), so the triplet ostinato blurred. Every
   short or accented string note therefore gets a quiet pizzicato underneath (−7 dB, 0.12 s), and the bow starts
   25 ms early.
5. **Mix:**
   - a highpass and linear-phase EQ per section;
   - stereo width;
   - a synthetic concert hall (RT 2.6 s, 24 ms predelay, early reflections);
   - a master EQ, a slow 2:1 glue compressor and a true-peak limiter;
   - −13 LUFS.

   There is no exciter and no saturation. Crybaby taught that lesson: they read as grain and scratching.

## Against the original (bars 43–51, the stretch the preview holds)

| | original preview | this render |
|---|---|---|
| loudness | −8.9 LUFS (0.0 dBTP, 13 clipped samples) | −10.9 LUFS (−1.2 dBTP) |
| brightness (spectral centroid) | 1966 Hz | 1824 Hz |
| sub / low / low-mid / mid (dB share) | −10.1 / −3.8 / −5.0 / −8.0 | −16.4 / −4.0 / −5.4 / −5.5 |
| presence / air / top | −20.1 / −26.5 / −39.6 | −18.8 / −26.6 / −44.1 |
| 4–10 kHz flatness (0 tone, 1 noise) | 0.271 (breakbeat hats) | 0.037 |

From low through air, the bands sit within about 2.5 dB of the original. The original has 6 dB more sub because it
has an electronic bass. This render leaves the sub orchestral: tuba, basses, timpani and taiko. It is also 2 dB
quieter, because it is mastered for headroom rather than pushed to 0 dBFS.

Whole track: 222.0 s (59 bars plus the hall's tail), −13.0 LUFS, LRA 7.4 LU, true peak −1.0 dBTP after AAC. The
limiter takes at most 4.2 dB, and more than 2 dB on only 0.26% of the track. The last second is silent
(−145 dBFS).

**Clicks checked.** Each section was rendered alone and searched for spikes above 7 kHz:
- The trumpet's low E4 looked suspect, but its spikes fall 3.0 ms apart, which is the note's own pitch period:
  it is brass buzz, not a click.
- The Standard-kit toms carry a very bright 3 ms stick click. A minimum-phase 5 kHz lowpass on the toms (no
  pre-ring on the hits) takes it down 5 dB, to 10 dB under the cymbals.
- What the full mix still flags are drum onsets in exposed bars: 13–16, and the drum break at 29–32.

## Credits

- Music: Kensuke Ushio, "D.V.M.N." (*Devilman Crybaby*).
- Orchestral transcription: Freontwel (MuseScore).
- Sounds: MuseScore General soundfont by S. Christian Collins, after Frank Wen's FluidR3 and Michael Cowgill's
  mono version, MIT licence (Debian/Ubuntu `musescore-general-soundfont`).
- Synthesis: FluidSynth.
