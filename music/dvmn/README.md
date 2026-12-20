# D.V.M.N., played in code

Kensuke Ushio's "D.V.M.N." (*Devilman Crybaby* OST), in Freontwel's orchestral transcription on MuseScore
(♩ = 66, A minor, 4/4, 59 bars), played note for note in code. The forces are piccolo, flutes, oboes, clarinets,
four horns, trumpet, trombone, tuba, timpani, toms, two chudaiko, crash and suspended cymbals, tambourine, an SATB
choir and strings.

The strings, flutes, clarinets, brass and timpani are played from **recorded orchestral samples**, note by note.
That covers 3774 of the 4786 notes. The oboe, choir, toms, chudaiko, cymbals and tambourine are still played by
FluidSynth through the MuseScore General soundfont, because no free recordings of them could be reached from here.

```
python music/dvmn/tools/bank.py --src SCRATCH   # once: fetch the samples, build music/dvmn/bank/ (141 MB)
python music/dvmn/tools/render.py               # -> music/dvmn/out/dvmn.wav (24-bit) and dvmn.m4a (AAC 256k)
DV_STEMS=1 python ...                           # also out/stems/ (large: about 85 MB per stem)
DV_TUNE=1 python ...                            # tuning runs: no m4a
DV_PLAN=plan.json DV_OUT=cue.wav python ...     # a film cue: {"bars": [...], "bpm": ...}, bars in that order, 0 a rest
```

Needs:
- FluidSynth and the MuseScore General soundfont (`apt install fluidsynth musescore-general-soundfont`);
- numpy, scipy, soundfile, soxr, pyloudnorm and mido, plus librosa for `bank.py`;
- curl and tar to fetch the samples, and ffmpeg for the m4a.

The sampler uses TWELVE's sample code and its cello and double-bass recordings (`ai-film/twelve/tools/score_dsp.py`
and `ai-film/twelve/audio/score/bank/`).

**What is not in git:**
- `data/notes.py`, the transcription (read from the author's 17 screenshots of the score);
- `bank/`, which `bank.py` rebuilds from the npm registry;
- `out/`.

The arrangement is Freontwel's and the music is Ushio's, so neither is published here. The render is a cover for
private listening. Uploaded to YouTube or elsewhere, it would very likely be claimed for the original.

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
3. **The sample bank** (`bank.py`). Free recordings, fetched as npm tarballs and read only as audio:
   - VSCO 2 Community Edition (CC0): violin section sustains with vibrato, cello section spiccato, F horn, tenor
     trombone and tuba sustains, timpani, and the VSCO 1 concert bass drum;
   - tonejs-instruments (CC BY 3.0): flute, clarinet and trumpet;
   - TWELVE's bank: the cello section sustain (soft and full bow) and the double bass.

   Each recording is cut at its onset and its pitch measured, not taken from its file name:
   - VSCO names octaves one lower than MIDI;
   - two tonejs trumpet files are named an octave low, and are corrected;
   - the top clarinet note measures a semitone flat, and is dropped.

   The timpani's pitch comes from pairing each drum's first two modes. That gives principal tones of MIDI 41.5,
   49.5 and 54.6, so the A2s are played on the lowest drum and the E3s on the middle one. Every dynamic of a note keeps its recorded level
   difference, and the loudest is set to −20 dBFS, so velocity alone sets the level.
4. **The sampler** (`sampler.py`):
   - A sustained note keeps its own attack, has its sustain lengthened from its own loop region with cross-fades,
     and ends in its own recorded release.
   - Where a note starts inside its recording depends on how it is played. The violin sustains swell in over
     0.25–2 s, so a legato note starts 60 ms before the sound reaches full level, and a detached stroke 15 ms
     before. A spiccato note starts at its first −12 dB, so the stroke speaks at once.
   - The dynamic layer is chosen from the velocity rounded to steps of 16. Picking from the raw velocity let the
     humanised jitter flip low-brass notes between recordings up to 14 dB apart.
   - Round robins play in turn, and a second part on the same line (second violins, horns 2 and 4) takes the
     next-nearest recorded note, so the two parts are not one recording.
   - Instruments with a single dynamic darken as they get softer.
5. **Who plays what** (`render.py`):

   | part | samples |
   |---|---|
   | violins, short notes | violin section, detached, over a quiet cello spiccato up to F5 |
   | violins, the tune | violin section, legato |
   | violas | cello spiccato, over a quiet violin section |
   | cellos / basses | cello spiccato over cello sustain / double bass over cello spiccato |
   | col legno | a light cello spiccato, with the orchestra kit's stick for the wood |
   | tremolo | the section sustain, pulsed at about 13 strokes a second |
   | piccolo, flutes · clarinets | flute · clarinet |
   | horns, trombone, tuba, trumpet | horn, trombone, tuba, trumpet |
   | timpani | timpani; rolls as 14 strokes a second that swell into the bar line |
   | chudaiko (low) | the soundfont's, with the concert bass drum under it |

   A sampled section ostinato needs more than one layer. A violin section's stroke still blooms, and spiccato
   alone is thin, so each short string note is the stroke plus a quieter stroke of the other kind.
6. **Performance:**
   - a few milliseconds of human timing per part, and seating across the stereo field;
   - a balance per part inside each section;
   - staccato and accent lengths;
   - suspended-cymbal rolls written as single strokes;
   - the closing tremolo swells in bar 58 and dies away in bar 59.

   A second choir section sits about 8 cents off the first and slightly later, so the soundfont choir reads as a
   choir rather than one voice per part.
7. **Mix:**
   - a highpass and linear-phase EQ per section;
   - the section buses levelled to the soundfont render's loudness per passage, within about 0.5 dB;
   - stereo width;
   - a limiter on the timpani bus;
   - a synthetic concert hall (RT 2.6 s, 24 ms predelay, early reflections);
   - a master EQ, a slow 2:1 glue compressor and a true-peak limiter;
   - −13 LUFS.

   There is no exciter and no saturation. Crybaby taught that lesson: they read as grain and scratching.

## Against the original (bars 43–51, the stretch the preview holds)

| | original preview | soundfont render | recorded render |
|---|---|---|---|
| loudness | −8.9 LUFS (0.0 dBTP, 13 clipped samples) | −10.9 LUFS (−1.2 dBTP) | −11.1 LUFS (−1.2 dBTP) |
| brightness (spectral centroid) | 1966 Hz | 1824 Hz | 1873 Hz |
| sub / low / low-mid / mid (dB share) | −10.1 / −3.8 / −5.0 / −8.0 | −16.4 / −4.0 / −5.4 / −5.5 | −15.9 / −4.3 / −4.5 / −6.4 |
| presence / air / top | −20.1 / −26.5 / −39.6 | −18.8 / −26.6 / −44.1 | −19.0 / −25.8 / −42.6 |
| 4–10 kHz flatness (0 tone, 1 noise) | 0.271 (breakbeat hats) | 0.037 | 0.048 |

The recorded render sits a little closer to the original in the low-mid, mid, air and top bands. The original
still has 6 dB more sub, because it has an electronic bass. This render leaves the sub orchestral: tuba, basses,
timpani and taiko.

Over the whole track, 4–10 kHz flatness rises from 0.089 to 0.136. That is the bow noise of the real spiccato in
the low strings, most of it in the chant at bars 33–40. A rolloff on the low strings above 6 kHz takes that passage
from 0.217 to 0.187.

Whole track: 222.0 s (59 bars plus the hall's tail), −13.0 LUFS, LRA 7.4 LU, true peak −1.0 dBTP after AAC. The
limiter takes at most 4.8 dB, and more than 2 dB on 0.48% of the track (soundfont render: 4.2 dB, 0.26%). The peaks
are downbeats where taiko, toms and violins land together. The last second is silent (−145 dBFS).

**Ear-model checks prove nothing here.** Asked to choose between "a real symphony orchestra recorded in a concert
hall" and "a General MIDI synthesizer playing orchestral sounds", earshot picks MIDI for both renders (73–97%). It
picks MIDI for the original release too (57–86%). Its realness score puts all three at 0.95–0.99. Neither test
separates them, so the judgement is the listener's.

**Clicks checked.** Each section was rendered alone and searched for spikes above 7 kHz:
- The trumpet's low E4 looked suspect, but its spikes fall 3.0 ms apart, which is the note's own pitch period:
  it is brass buzz, not a click.
- The Standard-kit toms carry a very bright 3 ms stick click. A minimum-phase 5 kHz lowpass on the toms (no
  pre-ring on the hits) takes it down 5 dB, to 10 dB under the cymbals.
- What the full mix still flags is 14 drum onsets in the drum break, at 104–116 s. They fall exactly one beat
  (0.909 s) apart, so they are the hits themselves.

## Credits

- Music: Kensuke Ushio, "D.V.M.N." (*Devilman Crybaby*).
- Orchestral transcription: Freontwel (MuseScore).
- Recorded samples:
  - VSCO 2 Community Edition by Versilian Studios (recorded by Sam Gossner and Simon Dalzell; sample cutting by
    Elan Hickler, Soundemote), CC0 1.0, as carried by the npm packages `@minicut/music-samples-1` and `-2` 1.0.0:
    violin section, cello section (spiccato and, through TWELVE's bank, sustain), F horn, tenor trombone, tuba,
    timpani, and the VSCO 1 concert bass drum.
  - tonejs-instruments by Nicholaus P. Brosowsky, recorded by Versilian Studios, CC BY 3.0 (npm
    `tonejs-instrument-*-wav` 1.1.0): flute, clarinet, trumpet and, through TWELVE's bank, double bass.
- Soundfont: MuseScore General by S. Christian Collins, after Frank Wen's FluidR3 and Michael Cowgill's mono
  version, MIT licence (Debian/Ubuntu `musescore-general-soundfont`). It plays the oboe, choir, toms, chudaiko,
  cymbals, tambourine and col legno stick.
- Synthesis: FluidSynth.
