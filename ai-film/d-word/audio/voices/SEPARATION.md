# THE D-WORD: dialogue / background separation for the voice pass

2 December 2026. For the voice pass (`edit/voice/LINES.md`): every line not in its character's reference take is to be
re-spoken in that voice and laid back over exactly its span. For that, each take's sound is split here into **voice**
and **background** (effects, room, chatter), so an old line can come out without the background going with it.
Free and local: no paid generation, no Higgsfield, Gemini or fal calls.

## The method

**Route 1, Demucs, works here; routes 2 and 3 were not needed as the split.** `pip install demucs` in the earshot venv
installs demucs 4.1.0 with einops, julius, lameenc and sphn (torch 2.15.0+cpu untouched, no torchaudio needed). Its
weights come from **huggingface.co** (`adefossez/HTDemucs-ft`, 321 MB; `adefossez/HTDemucs`, 81 MB, both now in
`~/.cache/huggingface`), not from dl.fbaipublicfiles.com (which also answers here). Nothing was blocked. Route 3's
idea, the take's own room tone from the nearest stretch with no voice, is used inside the bed (below) to put back what
the voice stem takes from under a line.

- **Model:** the vocals specialist of the fine-tuned Hybrid Transformer Demucs bag (`htdemucs_ft`, model 4 of 4: the
  same vocals as the whole bag at a quarter of the cost). Chosen over plain `htdemucs` on take 11 (table below): it
  keeps more of the effects out of the voice and leaves less voice in the background.
- **Settings:** the take's sound read with ffmpeg (soxr) at 44.1 kHz, normalised as Demucs's own `separate` does,
  `shifts=2` (seeded), `overlap=0.5`, torch on 2 threads; the vocals brought to 48 kHz (`resample_poly`, linear phase).
  About 66 s a take on the machine alone, 2-3 min while it is shared.
- **Background = the take minus the voice**, at 48 kHz. So, sample for sample, `K0N_voice.wav + K0N_bg.wav` is the
  take's own sound at 48 kHz (ffmpeg, soxr; largest error 3e-8), and nothing that is not voice is lost anywhere: what
  the model misses (above 22.05 kHz in the 48 kHz takes, anything it calls neither) stays in the background. Voice
  and take line up at lag 0 (correlation 0.998-0.99997 in K11's lines, gain 0.998-1.005).
- **Files**, 48 kHz stereo 32-bit float WAV, each the take's full length (11.5 MB):
  `out/voice/K01_voice.wav` / `K01_bg.wav` ... `K14_voice.wav` / `K14_bg.wav`, from the takes as they stand in the
  film (`out/takes/K0N_cel.mp4`; K13 with its PA treatment), and **`K13_raw_voice.wav` / `K13_raw_bg.wav`** from
  `out/takes/K13_quickclean.mp4`, take 13 before the PA treatment (see the announcer, below).
- **Tools:** `tools/separate_dialogue.py` (the split; `--takes K11` for one), `tools/voice_bed.py` (takes lines out and
  lays the room tone in; below), `tools/check_separation.py` (every measure here; `--whisper` for the listening by
  Whisper). The numbers for every line are in `audio/voices/separation_check.json`.

## The test: take 11 (five lines, all to be re-spoken)

K11 has five lines in a row (20.2-28.3 s), a drawer and folders, a refresh chime, keystrokes, Stan's "ah", Ron's bag and
box, and the room's 121 Hz hum. Both Demucs models were run on it; `htdemucs_ft` was kept.

What each measure means: **voice vs take** is the voice stem's level against the take's over the line; **residual
under the line** is how far below the line (speech band) the whole background stem sits there, every bit of it counted
as leak; **leak in the voice's bins** is the background stem against the voice in the time-frequency bins where the
voice is 20 dB or more over the room (where a leak would be); **pitched frames** is the share of 10 ms frames in the
background stem that are pitched and 6 dB over the room; **Whisper, background** is Whisper small on the background
stem alone (Whisper scales every clip to its own loudest part, so this hears a leak at any level, far louder than it
would ever play); **old words in the bed** is Whisper on the take with the old line taken out and the room tone laid
in, with 0.8 s of the take on each side at its real level; **room under the line** is the median level under the line
of the background stem alone, then of the bed with the fill, against the room tone next to it (0 dB: the room carries
on).

| Line | Voice vs take | Residual under the line (ft / plain) | Leak in the voice's bins (ft / plain) | Pitched frames | Whisper, voice stem | Whisper, background alone | Old words in the bed | Room under the line: bg alone / bed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L49 Chaz "Are you seriously working?" 20.18-21.20 | -0.1 dB | 24.0 / 30.6 dB | 41.6 / 35.4 dB under | 0 % | word for word | "Thank you." | none | -14.2 / +0.3 dB |
| L50 Stan "Unlike some people, I have standards." 21.86-23.65 | 0.0 | 36.8 / 38.6 | 36.4 / 34.4 | 0 % | word for word | "I don't like something like that. I'm scared of it." | none | -17.1 / -0.5 |
| L51 Chaz "Brother, we're in Hell. The standard is pretty low." 24.00-25.93 | 0.0 | 48.8 / 48.0 | 45.9 / 44.3 | 0 % | word for word | "What the hell? The stand-in is pretty low." | none | -21.4 / +0.2 |
| L52 Ron "We got noodles." 26.15-26.90 | 0.0 | 25.1 / 36.4 | 30.1 / 36.5 | 0 % | word for word | "Thank you." | none | -14.2 / +1.1 |
| L53 Stan "Fascinating." 27.68-28.27 | 0.0 | 39.0 / 40.9 | 40.0 / 36.8 | 0 % | word for word | "Thank you." | none | -19.2 / -0.2 |

(ft = `htdemucs_ft`, kept; plain = `htdemucs`.) L52's background holds Ron's bag and box (26.1-26.4 s, under the start
of his line), a real sound, which `htdemucs_ft` keeps and plain `htdemucs` mostly hands to the voice: that is its
lower figure there.

The effects, share of each in the background stem (ft / plain): the drawer's thump (1.6-1.9 s) 100 / 100 %, the
folders' thump (2.35-2.65 s) **95 / 27 %**, the refresh chime (12.85-13.4 s) 100 / 99.4 % (voice stem 77 / 55 dB under
it), the keystrokes (14.25-15.6 s) 100 / 99.3 % (77 / 55 dB under), the last cut's room (28.5-30 s) 96 / 93 %. Stan's
"ah" (16.75-16.95 s, not a line) is 97 % in the voice stem in both: a voice, so it is voice.

So, on K11: the voice stem is the line, whole (Whisper word for word, 0.0-0.1 dB from the take); what is left of the old
voice in the background is 30-46 dB under it in its own bins and never pitched above the room; Whisper finds pieces of
two lines in the background only when it is blown up on its own ("... pretty low", about -63 dBFS, 49 dB under the
line), and none at all once the line is taken out of the take in context. The artefact is the room: see below.

## All fourteen takes

ALL_TAKES_PLACEHOLDER

## What to watch

1. **The room under a line goes with the voice.** While a character speaks, Demucs gives the room's steady sound under
   the words (the hiss and hum that come with the CapCut voices, a corridor's air) to the voice stem along with the
   words. The background stem alone is therefore 9-26 dB quieter under a line than the room next to it (K11: 13-21 dB;
   K09's corridor under Karen: 26 dB), and a line taken out leaves a hole that the new line would not cover in its
   pauses. `tools/voice_bed.py` fills it: grains of the steadiest 0.2 s of the take within 1.5 s of the line (outside
   every line, in the same shot, from the picture's cuts), shaped band by band to add only what the background stem
   lacks there. With it the room under the window comes within about 1 dB of the room beside it on K11 and K09.
   The fill is a texture, not the real thing: it carries the room's hum too, and grains of 0.1 s give a hum a slight
   flutter (on K11's 117 Hz hum, a 20 ms level spread of 3-4 dB against about 1-2 dB), far under the new line.
2. **Other voices are voice.** Laughs, giggles, gasps, breaths, Stan's "ah", the floor's chatter and cheering all go to
   the voice stem. Outside the lines' spans nothing changes (the bed is the take there, sample for sample), so they
   stay. Inside a span they go with the old line. The one line where this matters by the take log: **L17** (K04, Stan
   "Finally. Some fucking peace.", 17.97-20.29 s), where the floor's cheering fades out under the line. In the bed the
   fill holds the floor's sound at its level just before the line (17.64-17.84 s, about -45 dBFS, with the cheer's
   last steady tones in it) through the span, where the take had its fading cheer between Stan's words (about -38 to
   -41 dBFS after "Finally.", more air above 4 kHz); after the span the take falls silent at 20.3 s as before. Listen
   there before laying the new line in.
3. **The spans are the first and last sound of each line** (`lines.json`); the voice stem goes with 30 ms ramps just
   outside them. A breath before a line is outside its span and stays: if the new line brings its own breath, one of
   the two goes.
4. **The announcer.** K03's announcer lines are kept (the reference take) and K03's split is of the take with the PA
   treatment; the lines re-spoken there (L11-L13) are before it. In **K13**, L54 is re-spoken and goes through the PA
   treatment again, which also treats the background in 4.40-10.98 s and leaves a reverb tail after it. So K13 is built
   from **`K13_raw`**, the split of the take before the PA treatment (outside 4.4-12.5 s the two takes' sound differs
   by -54 to -70 dBFS, the codec, against a take at about -24 dBFS): take all four lines out of `K13_raw`, lay the
   four new lines in, then run `tools/pa_voice.py` over 4.40-10.98 s as before. `K13_voice.wav` / `K13_bg.wav` (with
   the PA) are there for comparison.
5. **Not listened to.** Every figure here is measured or Whisper's; no ear and no paid listening check (the Gemini
   key) heard the beds. One listen to a bed or two (K11's five lines, K09's L47, K04's L17) settles it.

## How to use it

For a take with lines to re-speak (`LINES.md` lists them per take):

1. **The bed:** the take's sound with the old lines out and the room laid in:

   ```bash
   /root/leonxlnx/earshot/.venv/bin/python -I tools/voice_bed.py K11 L49,L50,L51,L52,L53 /path/K11_bed.wav
   ```

   or in Python:

   ```python
   import sys; sys.path.insert(0, "tools")
   from voice_bed import load, lines_of, make_bed, cuts_of, SR
   v, b = load("K11")                      # out/voice/K11_voice.wav, K11_bg.wav (48 kHz, float)
   bed, info = make_bed(v, b, lines_of("K11"), ["L49", "L50", "L51", "L52", "L53"], cuts=cuts_of("K11"))
   ```

   Outside the lines' spans (and their 30 ms ramps) the bed is the take's own sound, unchanged.
2. **The new line:** at 48 kHz, trimmed to its first and last sound and fitted to the old span (`start`-`end` in
   `lines.json`) without changing its pitch, so the mouths still match.
3. **Its level:** match the old line: the voice stem's RMS over the span (the `voice` figure for the line in
   `separation_check.json`, dBFS over both channels). The old voice's level against the take is unchanged by the split
   (0.0-0.1 dB).
4. **Lay it in:** add it to the bed from `start` (mono to both channels, as the takes' voices are centred), check the
   peak, and put the sound under the take's picture into a new file (never over `out/takes` or `out/cuts`), e.g.
   `ffmpeg -i out/takes/K11_cel.mp4 -i K11_new.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ...`.
   K13: build it from `K13_raw` as above, then `pa_voice.py` over 4.40-10.98 s.
5. **Check** each new line word for word and in sync (Whisper small on the span, the onset at `start`), and that no
   old word is left: `tools/check_separation.py` does the latter for the old lines.
