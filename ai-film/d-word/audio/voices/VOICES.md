# THE D-WORD: reference voices

One reference voice per character, from the take the author picked on 2 December ("Pick one voice per character, from
the take where they sound right"): Stan take 1, Karen take 4, Chaz and Ron take 5, Piper take 6, Gary take 7, the
announcer take 3 before the PA treatment. Every other line is to be re-spoken in that voice later and laid back where
the old line was. Made here for free with `tools/make_voice_refs.py` (run from `ai-film/d-word`; it rebuilds all seven
files exactly). Nothing was generated and nothing in `out/` was changed.

All files: mono, 44.1 kHz, 24-bit PCM, integrated loudness -20 LUFS (less where the true peak would pass -1 dBTP).

## The files

| File | Take (source) | Lines in it, in order | Length | Median pitch (10th-90th pct) | Loudness, true peak |
| --- | --- | --- | --- | --- | --- |
| `ref_STAN.wav` | 1 (`out/takes/K01_cel.mp4`) | L05 | 3.58 s | 85 Hz (72-122) | -21.3 LUFS, -1.0 dBTP |
| `ref_KAREN.wav` | 4 (`out/takes/K04_cel.mp4`) | L16 | 2.41 s | 286 Hz (226-410) | -20.0 LUFS, -2.5 dBTP |
| `ref_CHAZ.wav` | 5 (`out/takes/K05_cel.mp4`) | L19, L20 | 3.48 s | 156 Hz (121-218) | -20.0 LUFS, -1.8 dBTP |
| `ref_RON.wav` | 5 (`out/takes/K05_cel.mp4`) | L23, L25 | 2.41 s | 141 Hz (80-221) | -20.0 LUFS, -2.9 dBTP |
| `ref_PIPER.wav` | 6 (`out/takes/K06_cel.mp4`) | L27, L29, L31 | 4.91 s | 316 Hz (182-433) | -20.0 LUFS, -4.4 dBTP |
| `ref_GARY.wav` | 7 (`out/takes/K07_cel.mp4`) | L33, L35, L36, L38 | 10.26 s | 123 Hz (93-178) | -20.3 LUFS, -1.0 dBTP |
| `ref_ANNOUNCER.wav` | 3 (`out/takes/K03_cel_before-pa.mp4`) | L14, L15 | 10.14 s | 185 Hz (155-247) | -20.0 LUFS, -1.5 dBTP |

Pitch: Praat autocorrelation (parselmouth) over the voiced frames of the file. Ron's median is not a good summary: his
voice sits at 80-105 Hz at rest ("Are we", "You're", "-ing") and the take lifts him to 180-255 Hz on "fired?" and
"laugh-", so the median falls between the two. Loudness: ITU BS.1770 (pyloudnorm), true peak at 4x oversampling.

### Where each line is (take time, measured edges -> time in the file)

The file holds each line from 80 ms before its first sound to 80 ms after its last; lines of the same character are
joined by 0.3 s of the same take's room tone (so 0.46 s from the end of one line to the start of the next).

- **STAN** L05 "Another beautiful day in the worst place imaginable." take 26.245-29.665 s -> 0.080-3.500 s. The last
  syllable "-ble" is weak (29.54-29.66 s, voiced, mostly below 300 Hz) and is kept.
- **KAREN** L16 "Extended break, everyone. Stay reachable." take 13.225-15.470 s -> 0.080-2.325 s. Her cut starts
  with 80 ms of quiet (13.14-13.22 s, -54 dB); the next cut's floor sound rises from 15.55 s, where the pad ends.
- **CHAZ** L19 "Nothing. Just this idiot." take 6.195-7.860 s -> 0.080-1.745 s (after his closed-mouth giggle at
  5.45-5.70 s, before the phone insert's cheering from 7.95 s); L20 "Dude, you're scaring me." take 16.255-17.450 s
  -> 2.205-3.400 s.
- **RON** L23 "Are we getting fired?" take 18.900-19.950 s -> 0.080-1.130 s (after Stan's "What?", whose "t" ends at
  18.28 s); L25 "You're laughing." take 22.475-23.215 s -> 1.590-2.330 s.
- **PIPER** L27 "Oh my God, she actually said that?" take 8.415-10.985 s -> 0.080-2.650 s ("that?" runs 0.11 s over
  the cut and ends well before Stan's "Classic." at 11.8 s); L29 "Did you need something?" take 17.855-18.750 s
  -> 3.110-4.005 s; L31 "Okay." take 22.065-22.430 s -> 4.465-4.830 s.
- **GARY** L33 "A historically accurate reconstruction of the Siege of Heaven." take 5.865-9.040 s -> 0.080-3.255 s;
  L35 "People also watch reality television, Stan. Civilization has a broad spectrum." take 14.305-18.895 s
  -> 3.715-8.305 s; L36 "Don't." take 21.725-22.170 s -> 8.765-9.210 s (ends before Stan's hands-up burst at
  22.44 s); L38 "Don't." take 24.975-25.480 s -> 9.670-10.175 s. L38's "t" is released after a 0.1 s hold
  (25.36-25.48 s): its spectrum matches the "t" of L36 and not the angel's click (24.81 s, over by 24.89 s, before
  the pad), so it is kept as Gary's.
- **ANNOUNCER** L14 "Due to an unprecedented decline in human fatalities, soul-processing operations have been
  temporarily suspended." take 15.585-21.585 s -> 0.080-6.080 s; L15 "We sincerely apologize for the continued
  survival of humanity." take 26.375-29.890 s -> 6.540-10.055 s. One continuous pitch track through L15, including
  over Chaz and Ron's cut from 28.1 s: no other voice under it.

No word of any of these lines is overlapped by another voice or a loud effect, so no word had to be skipped.

## What was done to the sound

- **Cut** at the edges above, read from 10 ms band levels (below 300 Hz, 300 Hz-1 kHz, 1-4 kHz, above 4 kHz), the
  pitch track and spectrograms, with 80 ms pads. 50 ms fades only at the very start and end of each file, inside the
  pads (the announcer's fade-in also takes away the last of the chime before L14, -43 dB and fading).
- **Room tone, gently down.** A spectral gate with the profile of each take's own room tone next to the lines: at most
  10 dB down, only where the sound is near the room tone's level (mean + 2.5 sigma per frequency; 1.5 for Stan, whose
  low, creaky voice sits in take 1's hum). It is a gain on each frequency bin with the phase kept, decided on a
  locally averaged spectrogram and only ever softened outward from the voice. Checked: the energy of the voice's
  harmonics over its voiced frames is unchanged (0.00-0.01 dB; only 2 of Stan's 226 voiced frames, his faintest, lose
  about 1 dB), the loudest 50 ms windows of speech change by at most 0.3 dB, and the pauses keep the room's own
  texture, quieter, with no chirps (spectrograms before and after). The
  room tone came down by:

  | | Stan | Karen | Chaz | Ron | Piper | Gary | Announcer |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Gate | -6.9 dB | -3.1 dB | -7.1 dB | -6.0 dB | -6.7 dB | -6.5 dB | -5.1 dB |
  | Room tone in the file | -41 dBFS | -46 dBFS | -52 dBFS | -50 dBFS | -54 dBFS | -53 dBFS | -45 dBFS |

  Stan's room tone is the loudest (take 1's floor, mostly hum below 100 Hz); taking more out started to touch his
  quietest voiced frames, so it stays at 7 dB. Karen's is already 26 dB under her voice, and her cut has only 145 ms
  of room tone to learn it from, so the gate does little there.
- **One tick taken out:** inside Piper's "Oh my God" (take 8.680-8.725 s; 0.345-0.390 s in the file) a 20 ms
  broadband click, 10-15 dB over her own sound above 4 kHz. Above 4 kHz only, each bin over that span is brought down
  to the level of the same bin just around it; below 4 kHz nothing is touched.
- **Resampled** to 44.1 kHz. The takes are 32 kHz AAC at heart (CapCut), with real content up to 15.8 kHz and nothing
  above 16 kHz. The 32 kHz sources go up with a long filter, flat to 15.5 kHz and 90 dB down from 16 kHz (scipy's
  default left images above 16 kHz at about -40 dB). Takes 3 and 4 reach here as 48 kHz files (converted earlier in the
  cel pass); their faint trace above 16 kHz from that conversion (-50 to -60 dB under the voice) is left as it is.
- **Normalised** with gain only, to -20 LUFS (Stan and Gary land at -21.3 and -20.3 LUFS, held by the -1 dBTP
  ceiling).
- **Pitch not moved:** frame by frame against the same lines straight from the take, the median difference is 0.0
  cents for every file (95% of frames within 1.2 cents; Piper 7 cents, where Praat's own tracking of her high voice
  wobbles at the voicing edges).
- The `_cel` takes' sound is the CapCut take re-encoded once (checked on takes 1, 5 and 7: same timing and level, the
  difference 41-44 dB under the lines), so nothing was lost by using them.

## Whisper on the files (small and base, one window each, all under 12 s)

| File | Whisper small | Whisper base | Words |
| --- | --- | --- | --- |
| STAN | Another beautiful day in the worst place imaginable. | the same | as written |
| KAREN | Extended break, everyone. Stay reachable. | Extended break everyone, stay reachable. | as written |
| CHAZ | Nothing. Just this idiot. Dude, you're scaring me. | Nothing, just this idiot. Dude, you're scaring me! | as written |
| RON | Are we getting fired? You're laughing. | the same | as written |
| PIPER | Oh my god, she actually said that. Did you need something? Okay. | the same | as written |
| GARY | A historically-actuarial reconstruction of the Siege of Heaven. People also watch reality television stand. Civilisation has a broad spectrum. Don't. Don't. | a historically actuar reconstruction ... television stand. Civilization ... Don't! Don't! | see below |
| ANNOUNCER | Due to an unprecedented decline in human fatalities, sole processing operations have been temporarily suspended. We sincerely apologize for the continued survival of humanity. | the same | as written ("sole" is Whisper's spelling of "soul") |

Only punctuation, capitals and spelling ("Civilisation", "sole") differ, apart from these two, neither made here:

- **Gary, "accurate":** both Whisper sizes write "actual", "actuarial" or "actuar" for it, and they do the same on the
  untouched take in the same window (the doubt recorded in `prompts/K07_dont.md`: one listen at 6.4-7.1 s of the take,
  0.6-1.3 s of the file, settles it). If the service that takes these references also wants their transcript, give it
  the word Gary actually says there.
- **Gary, "Stan":** Whisper writes "stand", its habit on a word before a pause; the take log found "Stan." the
  likelier reading when the text is forced.

## Compromises

- **Karen (2.41 s) and Ron (2.41 s) are under the 3 s aimed for.** Take 4 holds one line of Karen's and take 5 two of
  Ron's; there is nothing more of their voices to add. The only other Ron sound in take 5 is his laugh from 9.6 s,
  which is not a line and is not in the file (not checked for overlap). If the re-voicing service asks for a longer
  sample, these are the two that will be short.
- **Stan's room tone** stays the most audible of the seven (about 20 dB under his voice), as above.
- A 20 ms tick in Chaz's pause between "Nothing." and "Just" (take 6.86 s; 0.745 s in the file) is left: 10 dB over the
  room tone in 1-4 kHz and 25-30 dB under his voice.

## Check

**Independent check, 2 December (measured, not heard).** All seven files are as described: mono, 44.1 kHz, 24-bit, with these lengths: STAN 3.58 s, KAREN 2.41 s, CHAZ 3.48 s, RON 2.41 s, PIPER 4.91 s, GARY 10.26 s, ANNOUNCER 10.14 s. Loudness and true peak, measured again, match the table. Every line was found in its stated take at its stated time by cross-correlation (lag 0, correlation 0.993-1.000, a gain change only), and Whisper small and base give the words listed above. Scored against each other, Whisper prefers "actual" to "accurate" in Gary's file by only a small margin (1.5-2.2 nats), so the listen at 0.6-1.3 s of `ref_GARY.wav` is still needed. I found no second voice: each file's pitch track stays in its character's range, and the Demucs background stem sits 25-35 dB under the voice over every span, with two small exceptions. Inside Gary's first "Don't." there is a hit that is not voice, his hand snatching the angel (take 7 at 22.00 s, about 9.04 s in the file), 15 dB under his voice. That is quieter than "a loud effect" but it is in the file. And the first 50 ms of `ref_STAN.wav`, under its fade-in, carry the tail of an earlier sound, 16 dB under his voice. Gary's last "t" (take 25.36-25.48 s) goes wholly to the voice stem, which supports keeping it as his (`edit/voice/lines.json` still calls it a click). Karen and Ron remain under 3 s. I also checked the split in `out/voice` (SEPARATION.md). It has all 30 stems at full take length, and voice plus background gives back the take. Measured separately (a different STFT, with the room taken from the take), the old voice left in the background is 19-51 dB under it (median 38 dB), against the reported 19-48 dB (median 37 dB), with the same four worst lines: L30 and L58 (19 dB), L48 (22 dB) and L56 (22-25 dB).
