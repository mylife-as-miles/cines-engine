# 521 Days Missing: what only a human ear can judge

Claude cannot hear. Everything below was measured (ffmpeg's EBU R128, numpy on the stems) or checked with earshot
(`audio/sfx/check.json`, `audio/score/check.json`); what follows is what those cannot settle. Written 3 December 2026.

## The proof: `out/audio/test_ch01_02.m4a` (2:29)

Chapters 01 and 02 of the working narration (Kokoro `am_michael`, the scratch read) with their beds, the one effect
and the working score, on the clock built from `audio/vo/scratch/lines.json` with this plan's hold after 02.07
(no picture yet). Made with:

    <python with numpy> audio/tools/mix.py --lines 01.01-02.08 --out out/audio/test_ch01_02.wav --m4a out/audio/test_ch01_02.m4a

**Measured** (report `out/audio/test_ch01_02.json`; the AAC file measured again independently with ffmpeg):

| | |
| --- | --- |
| Integrated loudness | -14.2 LUFS (WAV and AAC) |
| True peak | -2.0 dBTP (WAV), **-1.9 dBTP after AAC** (256 kb/s, 48 kHz): under the -1.5 ceiling |
| Loudness range | 2.3 LU (the narration carries it; a short stretch with no quiet passage) |
| Quietest / loudest minute | 2:00-2:29 at -14.3 LUFS / 0:00-1:00 at -14.1 LUFS |
| Digital silence | none (the air floor runs under everything, including the end fade) |
| Music under the voice | about 26 dB under it (400 ms RMS); the stop-downs take it to nothing |
| Beds | about 24 dB under the voice, as loud as the music (both near -41 dBFS RMS against the voice's -17) |

**Listen for, with times in the proof:**

1. **0:00-0:05, the entry.** The room alone for a breath, then the pulse rising from nothing under the first line.
   Is a 50 bpm low C pulse "subdued" or does it read as a heartbeat effect? Is it audible at all at 26 dB under the
   voice on a laptop or phone speaker (the pulse is mostly below 130 Hz)?
2. **0:15.7-0:17.1, the one-beat drop at "Among Us".** The music cuts out just before "Among" and returns from nothing
   over 2.5 s after the line. Measured: the score is at zero for 1.4 s. Because the music sits low under the voice,
   **is the drop noticeable?** If not, the cue wants to be a few dB higher before it (C01_pulse `lufs`), not the drop
   longer. The position came from the pauses in the scratch take: re-measure it when the final voice arrives.
3. **The level of the whole score.** It uses the last film's accepted moves (raised 8.5 dB, ducked 16.5 dB, slow),
   with cue levels 2 to 5 dB lower than that film's because the script asks for "muted" and "lower" music. In these
   two chapters the lines are only 0.45 s apart, which the duck holds as one line on purpose (no pumping), so **the
   music never rises between lines here** (measured: +1.2 dB in the few gaps, which are mostly stop-downs). It rises
   only in holds and between chapters. Is that the author's "a little up between lines", or should the cut leave
   longer breaths? The knob is `audio/cues.json` mix `score_gain_db`/`duck_db`, or holds in the cut.
4. **1:02-1:07, the change to May 2025.** The tick texture rises under the end of 01.07 as the pulse fades; the
   meeting room gives way to the lake at dusk for one short line (4.3 s: the edit will likely hold the establishing
   shot longer). earshot hears the texture as "a ticking clock countdown" (70 % against "sparse soft high piano notes"):
   the script asks for "sparse ticking texture; no thriller jump scare". **Does it feel like a countdown?** If so,
   widen the gaps or soften the notes (`score_synth.py cue_tick`).
5. **1:07-2:04, the family house.** Near silence (a refrigerator in another room) under the complaint lines. Is the
   room audible enough to carry the cut, or a hole?
6. **2:04-2:16, Logan Canyon.** The river (the loudest bed, -38) under 02.06-02.07. It must not read as a splash or
   an event for the phone.
7. **2:15.9-2:16.9, the half beat after "...was gone."** The tick stops on "gone"; 0.95 s of the river alone; the
   drone returns from nothing under 02.08. Long enough? Too long?
8. **2:17.3, the far car.** One car passing far off on "The vehicle continued toward Oregon" (28 dB under the voice).
   It stands for him: does it read as a car going away, and is it too literal? (earshot: 78 % "a car passing by on a
   road", 15 % wind.)
9. **The voice itself** is the scratch Kokoro read; earshot rates synthetic voices oddly, and 02.04 has the slurred
   "allege" (audio/vo/VOICE.md). Not a sound-mix question, but it is what is heard most.

## The rest of the film (not in the proof; judge when the cut exists)

- **04.07, the silence before "And a small opening in the isolation..."**: the rhythm stops at the full stop after
  "months" and the high note rises from nothing under the last sentence. The script's own words ("Brief silence before
  'But the search did not stop.'") quote a line the read does not have; the other reading is a silence before 03.08,
  "Still, the search had not stopped." The author's call.
- **05.03, the Wi-Fi reveal**: the high note dips 6 dB. Audible as softening, or just quieter?
- **06.07, the held silence**: 0.45 s pause and a 1.5 s hold with the music out and the computer fan 6 dB down. The
  fan (`amb_bedroom_fan`) read to earshot as "an aircraft engine" in both takes (92 % in the one kept): **does it
  sound like a computer fan or a jet?** If a jet, use the office bed or none for the gamer room.
- **07.01h, 07.02h, the hand-offs**: one low B-flat in each 0.6 s hold. A clean beat, or a cue that tells the
  audience what to feel?
- **08.02-08.03**: no music, the meeting room alone under what she described. Right weight?
- **09.05 to 09.07, the swell**: the only swell in the film, from the end of "brought to safety", over a 2 s hold and
  "She was no longer missing." Relief without triumph? The synthesised pad is the weakest part of this working score.
- **09.01, the patrol cars on gravel** (third take; earshot 99 % "a car driving on gravel", though its nearest
  vocabulary match was "fireworks exploding"): it must not sound like a shot or a breach.
- **12.05 to the end**: the piano stops clean at the end of 12.05, 1.5 s of the lake's air, the last two sentences over
  the lake alone, then the last chord (A-flat and a high C) 0.3 s after "...ended with a rescue.", left to decay over
  about 15 s. **Should the last note come under 12.07 instead of after it?** Does the decay end the film, or is
  12 s of tail too long for the picture?
- **The beds' changes** (0.4 s crossfades on line starts): when the shot plan exists, `--beds picture` cuts them with
  the picture instead; listen for a room changing where the picture does not.
- **The synthesised score as a whole**: it is in tune and has no drums (earshot: drums at most 2 % in every cue), but a
  felt piano made of sine partials is not a piano. It is a working bed; the real score is the Lyria package in
  `audio/SCORE.md`, waiting on the author's go.
