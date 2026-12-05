# THE D-WORD: dialogue / background separation for the voice pass

2 December 2026. For the voice pass (`edit/voice/LINES.md`): every line not in its character's reference take is to be
re-spoken in that voice and laid back over exactly its span. For that, each take's sound is split here into **voice**
and **background** (effects, room), so an old line can come out without the background going with it. Free and
local: no paid generation, no Higgsfield, Gemini or fal calls.

## In short

- **Demucs works here** (route 1): `htdemucs_ft`, run on the CPU, weights from huggingface.co. All fourteen takes are
  split into `out/voice/K0N_voice.wav` + `K0N_bg.wav` (48 kHz), plus take 13 before its PA treatment (`K13_raw_*`).
  Voice + background = the take, sample for sample.
- **The voice stem holds each line whole:** Whisper reads 54 of the 58 line spans word for word from the voice stem
  alone (the other four are Whisper's own known misreadings of the takes themselves, noted in `lines.json`), and the
  voice stem is within 0.6 dB of the take over every line.
- **Leak:** what is left of the old voice in the background stem is 19-48 dB under it in its own time-frequency bins
  (median 37 dB). Whisper, blowing the background up on its own, still makes out a word or two of 6 of the 58 lines.
- **The bed** (`tools/voice_bed.py`, the take with old lines out) deals with the two things the split leaves: it holds
  the leak down to the room, and it puts back the room tone the voice stem takes with the words. In the bed, the old
  voice's bins sit at the room's own level (-1.4 to +2.1 dB against it), Whisper finds **none** of a re-spoken line's
  words, alone or in the take, and the room under the line carries on (within 2 dB of the room beside it at 89 % of the
  re-spoken lines' starts and ends; the exceptions are below).
- **To listen to before laying lines in** (no ear has heard any of this): K04's L17 (the cheer fading under it), K06's
  L28 (Piper's breath before it), K08's L39 and K05's L21 (a word's last sound runs past the measured end: take the
  span out longer if so), and one bed for the room tone's texture (K11's five lines).

## The method

**Route 1, Demucs, works; routes 2 and 3 were not needed for the split.** `pip install demucs` in the earshot venv
installs demucs 4.1.0 with einops, julius, lameenc and sphn (torch 2.15.0+cpu untouched; no torchaudio needed). Its
weights come from **huggingface.co** (`adefossez/HTDemucs-ft`, 321 MB; `adefossez/HTDemucs`, 81 MB, both now in
`~/.cache/huggingface`), not from dl.fbaipublicfiles.com (which also answers here). Nothing was blocked. Route 3's
idea, the take's own room tone from the nearest stretch with no voice, is used inside the bed.

- **Model:** the vocals specialist of the fine-tuned Hybrid Transformer Demucs bag (`htdemucs_ft`, model 4 of 4: the
  same vocals as the whole bag at a quarter of the cost). Chosen over plain `htdemucs` on take 11 (below): it keeps
  more of the effects out of the voice and leaves less voice in the background.
- **Settings:** the take's sound read with ffmpeg (soxr) at 44.1 kHz, normalised as Demucs's own `separate` does,
  `shifts=2` (seeded), `overlap=0.5`, torch on 2 threads; the vocals brought to 48 kHz (`resample_poly`, linear phase).
  About 66 s a take with the machine to itself, 2-3 min while it is shared.
- **Background = the take minus the voice**, at 48 kHz. So `K0N_voice.wav + K0N_bg.wav` is the take's own sound at
  48 kHz (ffmpeg, soxr) to within 6e-8, and nothing that is not voice is lost: whatever the model leaves (anything
  above 22.05 kHz in the 48 kHz takes, anything it does not call voice) stays in the background. Voice and take line up
  at lag 0 (correlation 0.998-0.99997 over K11's lines, gain 0.998-1.005).
- **Files** (48 kHz stereo 32-bit float WAV, each the take's full length, 11.5 MB; 330 MB in all):
  `out/voice/K01_voice.wav`, `K01_bg.wav` ... `K14_voice.wav`, `K14_bg.wav`, from the takes as they stand in the film
  (`out/takes/K0N_cel.mp4`; K13 with its PA treatment), and **`K13_raw_voice.wav`, `K13_raw_bg.wav`** from
  `out/takes/K13_quickclean.mp4`, take 13 before the PA treatment (see the announcer, below).
- **Every voice is voice.** The floor's chatter, laughs, giggles, gasps and breaths go to the voice stem along with
  the lines. Outside the lines' spans that changes nothing (the bed is the take there, sample for sample).
- **Tools:** `tools/separate_dialogue.py` (the split; `--takes K11` for one take), `tools/voice_bed.py` (the bed),
  `tools/check_separation.py` (every measure here; `--whisper` for Whisper's). Every line's figures:
  `audio/voices/separation_check.json`.

### The bed: taking an old line out

`tools/voice_bed.py` builds the take's sound with chosen lines taken out, ready for the new lines to be added:

    bed = voice x (1 - w) + background (leak held down under the line) + room tone x w

`w` is 1 over the line's span (`start`-`end` in `lines.json`) with 30 ms raised-cosine ramps just outside each edge.
Two things the split alone would leave wrong, both measured below, are dealt with inside the span only:

- **The room under the words goes with the voice.** While someone speaks, Demucs hands the room's steady sound under
  the words (the hiss and hum that come with the CapCut voices, a corridor's air) to the voice stem with the words.
  The background stem alone is therefore a median 14 dB quieter under a line than the room beside it (up to 28 dB;
  22 dB under K11's L51, 21 dB at the end of K09's L47), a hole the new line would show in every pause. The fill
  is the take's own room tone: the quietest steady 0.2 s of the take within 1.5 s before the line and the same after it
  (outside every line; in the line's own shot, from the picture's cuts, unless the next shot's is 6 dB quieter),
  each laid end to end in 0.1 s grains with sine crossfades, the one crossfading into the other across the line,
  shaped band by band to add only what the background stem lacks there. Effects in the background under the line stay.
- **The leak is held down.** In the bins where the old voice is 10 dB or more over the room, the background stem may
  be no louder than the room's own spectrum there; other bins are untouched. That matters most on a few short, loud
  words where Demucs leaves more behind: K06's "No." (L30), K14's "Karen?" (L58), 19 dB under the voice; K10's "Never
  mind." (L48) and K13's L56, 22 dB.

Options: `--span L39=5.84-6.56` takes a line out over other times than `lines.json`'s; `--fill-from L28=13.16-13.36`
takes its room tone from a span chosen by ear; `--no-fill`, `--no-cap`.

## The test: take 11

K11 has five lines in a row (20.2-28.3 s), all to be re-spoken, and around them a drawer and folders, a refresh chime,
keystrokes, Stan's "ah", Ron's bag and box, and the room's 121 Hz hum. Both Demucs models were run on it.

| Line | Voice stem vs take | Whisper, voice stem | Residual under the line, speech band (ft / plain) | Old voice left in its own bins (ft / plain) | Whisper, background stem alone | Bed: old voice's bins against the room | Whisper, bed alone / bed in the take | Room under the line: bg alone / bed (start, end) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L49 Chaz "Are you seriously working?" 20.18-21.20 | -0.1 dB | word for word | 24 / 31 dB | 42 / 35 dB under | "Thank you." | -0.2 dB | "Thank you." / "I'm sorry ..." | -8, -16 / +1, -1 dB |
| L50 Stan "Unlike some people, I have standards." 21.86-23.65 | 0.0 | word for word | 37 / 39 | 36 / 34 | "I don't like something like that. I'm scared of it." | +1.6 | "Let's see." / "brother we're in" (L51's start) | -15, -15 / +2, 0 |
| L51 Chaz "Brother, we're in Hell. The standard is pretty low." 24.00-25.93 | 0.0 | word for word | 49 / 48 | 46 / 44 | "What the hell? The stand-in is pretty low." | +0.6 | "I don't know what to do with this." / "standards. We got new" (neighbours) | -22, -22 / -1, +1 |
| L52 Ron "We got noodles." 26.15-26.90 | 0.0 | word for word | 25 / 36 | 30 / 37 | "Thank you." | +1.7 | "Oh, sorry." / "pretty low." (L51's end) | +2, -19 / +1, +2 |
| L53 Stan "Fascinating." 27.68-28.27 | 0.0 | word for word | 39 / 41 | 40 / 37 | "Thank you." | +0.5 | "Thank you." / "I don't know what I'm talking about ..." | -16, -18 / +1, 0 |

How to read it: **residual under the line** is how far below the line the whole background stem sits over its span
(250-4000 Hz), every bit of it counted as leak; **old voice left in its own bins** is the background stem against the
voice in the time-frequency bins where the voice is 20 dB or more over the room, where a leak would be; the
**background stem alone** goes through Whisper blown up to full scale (Whisper scales every clip to its own loudest
part), a far harsher test than any listener; **bed in the take** is Whisper on the bed with 0.8 s of the take each side
at its real level; Whisper's "Thank you", "I'm sorry" and the like on near-silence are its usual inventions. **Room
under the line** is the median 20 ms level over the first and last third of the span against the room tone before and
after (0 dB: the room carries on). ft = `htdemucs_ft` (kept), plain = `htdemucs`.

- L52's lower figures on `htdemucs_ft` are Ron's bag and box (26.1-26.4 s, under the start of his line), a real sound,
  which `htdemucs_ft` keeps in the background and plain `htdemucs` mostly hands to the voice.
- The effects, share of each in the background stem (ft / plain): the drawer's thump (1.6-1.9 s) 100 / 100 %, the
  folders' thump (2.35-2.65 s) **95 / 27 %**, the refresh chime (12.85-13.4 s) 100 / 99.4 % (the voice stem 77 / 55 dB
  under it), the keystrokes (14.25-15.6 s) 100 / 99.3 % (77 / 55 dB under), the last shot's room (28.5-30 s) 96 / 93 %.
  Stan's "ah" (16.75-16.95 s, not a line) is 97 % voice in both.
- The background stem never holds a pitched frame 6 dB over the room under any of the five lines; Whisper makes out
  "... pretty low" (L51) and "... standards" (plain only, L50) in it only blown up on its own, the leak there being
  about -63 dBFS, 46-49 dB under the line. In the bed none of the five lines' words is left, alone or in the take.
- With all five lines out (`voice_bed.py K11 L49,L50,L51,L52,L53`), the bed equals the take exactly outside the spans
  (largest difference 0.0) and keeps two breaths that lie between the spans (23.72-23.82 s, before Chaz's "Brother",
  and 26.98-27.08 s, both about -34 dBFS); a spectrogram of it shows the room running on unbroken through 19-29.5 s.

## All fourteen takes

The 58 line spans of `lines.json` (42 to re-speak), on the takes as they stand in the film; K13's four also on
`K13_raw` (below the table).

- **Voice stem:** word for word for 54 of 58 by Whisper small (L14 "sole processing", L33 "actuarial", L35 "stand",
  L56 "Intakes" are Whisper's readings of the takes themselves, noted in `lines.json`); within 0.6 dB of the take.
- **Old voice left in the background stem**, in its own bins: 19-48 dB under it, median 37 dB (re-spoken lines: 19-48,
  median 35). Under 25 dB only on L30, L58 (19 dB), L48 (22) and L56 (22). Pitched frames 6 dB over the room in the
  background stem under 6 lines (L30's "No.": 72 % of its frames; L09, L12, L36, L55, L58: 3-13 %). Whisper, blown
  up, finds a word or two of 6 lines in it (L09 "plenty, time", L27, L28 "classic", L34 "fun", L45 "am, myself", L51).
- **In the bed:** the old voice's bins at -1.4 to +2.1 dB against the room (median +0.6); no pitched frame over the
  room under any re-spoken line; Whisper finds none of a re-spoken line's words, on the bed alone or in the take. (Two
  kept lines, whose beds are never used, keep a word: L27's "God" on the bed alone, which takes in the gasp just before
  her span, and L31's "Okay." in the take, Piper going straight back into her call; neither was looked into.)
- **Room under the line:** the background stem alone, a median 14 dB under the room beside the line (-28 to +14 dB);
  the bed, a median 0.1 dB (-2.3 to +19 dB), within 2 dB at 89 % of the re-spoken lines' starts and ends, within
  3 dB at 93 %. The ones further out: L17 (+19 dB at its end: the take falls silent right after it, and the bed fades the cheer's
  room into that silence across the line), L28 (+8 at its end: the room before "Classic." is Piper's breath), L59
  (+4: a 0.36 s word between a louder room and a quieter one), L10, L56 and L57 (+3 to +4 at their start).
- **Outside the lines** nothing changes; how much of the take there the voice stem holds shows how much laughing and
  chatter each take has (voice stem / take, dBFS): K01 -32.6 / -28.2 · K02 -31.0 / -28.5 · K03 -37.3 / -34.3 ·
  K04 -30.8 / -29.8 · K05 -29.9 / -29.5 · K06 -28.1 / -27.5 · K07 -37.5 / -34.1 · K08 -50.8 / -33.9 ·
  K09 -35.5 / -32.9 · K10 -52.4 / -38.3 · K11 -40.0 / -33.5 · K12 -41.7 / -34.8 · K13 -33.5 / -29.8 ·
  K14 -50.0 / -34.8.

Every line (bed: the take with that line alone taken out):

| Line | Who | Span (s) | Voice | Voice stem: Whisper / level vs take | Old voice left in its own bins: bg, dB under the voice / bed, dB against the room | Words of the line Whisper finds: bg alone / bed alone / bed in the take | Room under the line, start and end: bg alone / bed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L05 (K01) | Stan | 26.23-29.66 | kept | word for word / -0.1 dB | 38 / +0.2 | none / none / none | -12, -19 / +1, -1 dB |
| L06 (K02) | Chaz | 1.07-2.15 | re-speak | word for word / +0.0 dB | 38 / +0.8 | none / none / none | -14, -14 / +0, +0 dB |
| L07 (K02) | Stan | 2.72-4.33 | re-speak | word for word / +0.0 dB | 34 / +0.7 | none / none / none | -12, -13 / +0, +0 dB |
| L08 (K02) | Chaz | 5.62-6.48 | re-speak | word for word / +0.0 dB | 38 / +0.4 | none / none / none | -14, -16 / -1, +0 dB |
| L09 (K02) | Stan | 7.90-8.83 | re-speak | word for word / -0.1 dB | 27 / +0.8 | plenty, time / none / none | -4, -6 / +0, -1 dB |
| L10 (K02) | Chaz | 18.52-21.57 | re-speak | word for word / +0.0 dB | 36 / +1.2 | none / none / none | -9, -15 / +4, +0 dB |
| L11 (K03) | Gary | 6.46-8.55 | re-speak | word for word / -0.1 dB | 32 / +1.1 | none / none / none | -15, -19 / +0, +0 dB |
| L12 (K03) | Chaz | 9.28-10.27 | re-speak | word for word / +0.0 dB | 40 / +0.2 | none / none / none | -18, -23 / +0, -1 dB |
| L13 (K03) | Gary | 11.08-12.88 | re-speak | word for word / +0.0 dB | 37 / +1.1 | none / none / none | -17, -17 / +0, +1 dB |
| L14 (K03) | Announcer | 15.58-21.59 | kept | "Due to an unprecedented decline in human fatalities, sole processing operations have been temporarily suspended." / -0.1 dB | 47 / -0.2 | none / none / none | -27, -26 / -1, +0 dB |
| L15 (K03) | Announcer | 26.38-29.91 | kept | word for word / +0.0 dB | 46 / +0.6 | none / none / none | -20, -23 / +1, +1 dB |
| L16 (K04) | Karen | 13.22-15.48 | kept | word for word / +0.0 dB | 48 / +1.5 | none / none / none | -20, -23 / +1, +0 dB |
| L17 (K04) | Stan | 17.97-20.29 | re-speak | word for word / -0.1 dB | 31 / +0.5 | none / none / none | -13, +6 / +0, +19 dB |
| L18 (K05) | Stan | 4.14-4.75 | re-speak | word for word / +0.1 dB | 35 / -1.4 | none / none / none | -20, -11 / -2, +2 dB |
| L19 (K05) | Chaz | 6.18-7.88 | kept | word for word / +0.0 dB | 45 / +2.0 | none / none / none | -14, -28 / +6, +0 dB |
| X01 (K05) | Stan | 12.34-15.84 | kept | word for word / +0.0 dB | 31 / +1.1 | none / none / none | -18, -15 / +0, +0 dB |
| L20 (K05) | Chaz | 16.25-17.45 | kept | word for word / +0.0 dB | 47 / +0.6 | none / none / none | -16, -18 / +0, +0 dB |
| L21 (K05) | Stan | 17.77-18.09 | re-speak | word for word / +0.0 dB | 48 / +0.1 | - / - / - | -26, -20 / +1, +2 dB |
| L23 (K05) | Ron | 18.88-19.97 | kept | word for word / +0.0 dB | 42 / +1.3 | none / none / - | -10, -19 / +0, +0 dB |
| L24 (K05) | Stan | 20.54-21.85 | re-speak | word for word / +0.0 dB | 44 / -0.4 | none / none / none | -15, -19 / -1, -1 dB |
| L25 (K05) | Ron | 22.45-23.22 | kept | word for word / +0.0 dB | 44 / -0.0 | none / none / none | -13, -15 / -1, +0 dB |
| L26 (K05) | Stan | 25.44-26.27 | re-speak | word for word / +0.1 dB | 34 / +0.7 | none / none / none | -17, -5 / -2, +2 dB |
| L27 (K06) | Piper | 8.35-10.97 | kept | word for word / +0.0 dB | 46 / +1.8 | actually, said / god / none | -14, -25 / +4, +0 dB |
| L28 (K06) | Stan | 11.87-12.46 | re-speak | word for word / +0.1 dB | 33 / +1.0 | classic / none / none | -16, -14 / +1, +8 dB |
| L29 (K06) | Piper | 17.84-18.76 | kept | word for word / +0.0 dB | 41 / +0.6 | none / none / none | -8, -12 / -1, -1 dB |
| L30 (K06) | Stan | 20.77-21.06 | re-speak | word for word / -0.6 dB | 19 / +0.4 | - / - / - | +14, +5 / +0, +0 dB |
| L31 (K06) | Piper | 22.05-22.45 | kept | word for word / -0.1 dB | 45 / +0.6 | none / none / okay | -7, -14 / +1, +0 dB |
| L32 (K07) | Stan | 4.27-4.77 | re-speak | word for word / +0.0 dB | 31 / +2.1 | none / none / none | -9, -7 / +0, +1 dB |
| L33 (K07) | Gary | 5.86-9.04 | kept | "A historically-actuarial reconstruction of the Siege of Heaven." / +0.0 dB | 35 / +0.8 | none / none / none | -12, -12 / +0, +0 dB |
| L34 (K07) | Stan | 12.70-13.79 | re-speak | word for word / +0.0 dB | 34 / +1.1 | fun / none / none | -9, -8 / +0, +2 dB |
| L35 (K07) | Gary | 14.29-18.91 | kept | "People also watch reality television stand. Civilisation has a broad spectrum." / +0.0 dB | 39 / +0.7 | none / none / none | -11, -14 / +1, +0 dB |
| L36 (K07) | Gary | 21.71-22.15 | kept | word for word / +0.0 dB | 38 / -0.0 | - / - / - | -2, +6 / +0, +6 dB |
| L37 (K07) | Stan | 23.11-24.08 | re-speak | word for word / +0.0 dB | 37 / +0.5 | none / none / none | -4, -10 / -1, -2 dB |
| L38 (K07) | Gary | 24.96-25.28 | kept | word for word / +0.0 dB | 34 / +1.3 | - / - / - | +1, -15 / +3, -2 dB |
| L39 (K08) | Stan | 5.84-6.38 | re-speak | word for word / +0.0 dB | 37 / +1.0 | none / none / none | -2, -7 / +2, -1 dB |
| L40 (K08) | Karen | 6.95-7.22 | re-speak | word for word / +0.0 dB | 43 / -0.3 | - / - / - | -10, -14 / -1, -1 dB |
| L41 (K08) | Stan | 8.16-9.12 | re-speak | word for word / +0.0 dB | 34 / +0.5 | none / none / none | -4, -5 / +0, +0 dB |
| L42 (K08) | Karen | 10.19-10.51 | re-speak | word for word / +0.0 dB | 44 / +0.1 | - / - / - | -12, -16 / -2, -1 dB |
| L43 (K08) | Stan | 11.37-12.20 | re-speak | word for word / +0.0 dB | 34 / +1.3 | none / none / none | -6, -7 / +0, +0 dB |
| L44 (K08) | Karen | 12.21-14.43 | re-speak | word for word / -0.1 dB | 44 / +0.9 | none / none / none | -14, -14 / +1, +1 dB |
| L45 (K08) | Stan | 15.74-16.96 | re-speak | word for word / +0.1 dB | 35 / +1.0 | am, myself / none / none | -6, -15 / +0, +0 dB |
| L46 (K08) | Karen | 23.29-25.72 | re-speak | word for word / -0.1 dB | 31 / +0.8 | none / none / none | -11, -2 / -1, +1 dB |
| L47 (K09) | Karen | 15.20-16.46 | re-speak | word for word / -0.1 dB | 42 / +0.4 | none / none / none | -13, -21 / -1, +1 dB |
| L48 (K10) | Stan | 24.66-25.32 | re-speak | word for word / -0.6 dB | 22 / +1.8 | none / none / none | -1, -2 / +0, -1 dB |
| L49 (K11) | Chaz | 20.18-21.20 | re-speak | word for word / -0.1 dB | 42 / -0.2 | none / none / none | -8, -16 / +1, -1 dB |
| L50 (K11) | Stan | 21.86-23.65 | re-speak | word for word / +0.0 dB | 36 / +1.6 | none / none / none | -15, -15 / +2, +0 dB |
| L51 (K11) | Chaz | 24.00-25.93 | re-speak | word for word / +0.0 dB | 46 / +0.6 | hell, pretty, low / none / none | -22, -22 / -1, +1 dB |
| L52 (K11) | Ron | 26.15-26.90 | re-speak | word for word / +0.0 dB | 30 / +1.7 | none / none / none | +2, -19 / +1, +2 dB |
| L53 (K11) | Stan | 27.68-28.27 | re-speak | word for word / +0.0 dB | 40 / +0.5 | none / none / none | -16, -18 / +1, +0 dB |
| L54 (K13) | Announcer | 4.95-10.73 | re-speak | word for word / +0.0 dB | 38 / +0.2 | none / none / none | -18, -13 / +1, +0 dB |
| L55 (K13) | Chaz | 11.04-12.54 | re-speak | word for word / +0.0 dB | 36 / +0.5 | none / none / none | -20, -20 / +0, +0 dB |
| L56 (K13) | Karen | 13.58-15.74 | re-speak | "Back to it. Intakes at one and climbing." / -0.1 dB | 22 / +0.3 | none / none / none | -9, -25 / +4, +0 dB |
| L57 (K13) | Stan | 22.79-25.65 | re-speak | word for word / +0.0 dB | 33 / +0.5 | none / none / none | -7, -25 / +3, -2 dB |
| L58 (K14) | Stan | 5.67-6.04 | re-speak | word for word / -0.4 dB | 19 / +0.4 | none / none / none | +6, -3 / -1, +0 dB |
| L59 (K14) | Karen | 8.04-8.40 | re-speak | word for word / +0.0 dB | 37 / +0.3 | none / none / none | -6, -2 / +0, +4 dB |
| L60 (K14) | Stan | 12.84-14.31 | re-speak | word for word / -0.1 dB | 34 / -0.9 | none / none / none | -6, -15 / +1, -1 dB |
| L61 (K14) | Karen | 15.72-16.83 | re-speak | word for word / -0.1 dB | 43 / +0.2 | none / none / none | -16, -11 / +0, +1 dB |
| L62 (K14) | Stan | 19.96-20.45 | re-speak | word for word / -0.1 dB | 34 / +0.6 | none / none / none | -8, -7 / +0, +0 dB |

Take 13 before its PA treatment (`K13_raw`, from which K13 is to be built):

| Line | Who | Span (s) | Voice | Voice stem: Whisper / level vs take | Old voice left in its own bins: bg, dB under the voice / bed, dB against the room | Words of the line Whisper finds: bg alone / bed alone / bed in the take | Room under the line, start and end: bg alone / bed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L54 (K13_raw) | Announcer | 4.95-10.73 | re-speak | word for word / +0.0 dB | 34 / +0.1 | none / none / none | -20, -20 / +1, +0 dB |
| L55 (K13_raw) | Chaz | 11.04-12.54 | re-speak | word for word / +0.0 dB | 32 / +0.5 | none / none / none | -23, -21 / +0, +0 dB |
| L56 (K13_raw) | Karen | 13.58-15.74 | re-speak | "Back to it. Intakes at one and climbing." / -0.2 dB | 22 / +0.3 | none / none / none | -8, -25 / +4, +0 dB |
| L57 (K13_raw) | Stan | 22.79-25.65 | re-speak | word for word / +0.0 dB | 33 / +0.5 | none / none / none | -6, -24 / +3, -2 dB |

## What to watch

1. **Edges.** The spans are the first and last sound of each line as measured for `lines.json`, and the voice stem
   goes only over them (with 30 ms ramps). Just outside these re-spoken spans the voice stem holds sound 6 dB or more
   over the room (`edge` in `separation_check.json` flags 10 dB):
   - **L39** (K08, Stan "Any updates?", 5.84-6.38): the "s" of "updates" runs on to about 6.55 s (-28 to -30 dBFS,
     5-7 kHz). Take it out with `--span L39=5.84-6.56` (checked: the bed then sits at the room, -41 to -45 dBFS).
   - **L21** (K05, Stan "What?", 17.77-18.09): a breath or the "t"'s release at 18.16-18.21 s (-35 dBFS, 7-8 kHz);
     `--span L21=17.77-18.22` if it is his.
   - **L28** (K06, Stan "Classic."): Piper's breathy sound before it (11.64-11.80 s, -25 dBFS) is hers and stays; it is
     also the only steady sound before the line in Stan's close-up, so the fill starts from it. If the start of the
     bed sounds breathy, `--fill-from L28=13.16-13.36` (the room in the next shot, -46 dBFS).
   - **L18** (K05, Stan "What's funny?"): a short click at 3.95 s (-33 dBFS), 0.2 s before the line; stays.
   - In K11, the breath before Chaz's "Brother" (23.72-23.82 s, -34 dBFS) stays (between L50 and L51).
   - **L54** in `K13_raw`: the announcer's last word rings on to about 10.78 s (-36 dBFS, 0.05 s past the span);
     `--span L54=4.95-10.80` if it shows once the PA treatment is on again.
2. **Other voices under a line go with it.** By the take logs, one re-spoken line has the floor's voices under it:
   **L17** (K04, Stan "Finally. Some fucking peace.", 17.97-20.29 s), where the cheering fades under the line and the
   take falls silent at 20.3 s. The bed crossfades the room before the line (17.65-17.85 s, about -46 dBFS, the cheer's
   last steady tones) into the silence after it (-73 dBFS) across the line, where the take had the fading cheer between
   Stan's words (about -38 to -41 dBFS after "Finally."). Listen there before the new line goes in.
3. **The room tone is a texture.** It is made of 0.1 s grains of 0.2 s of the take; a hum in it (K11's 117-121 Hz) gets
   a slight flutter from the grains (its level in 20 ms frames spreads 3.5-4.4 dB, against 1.0-1.7 dB in the take).
   It sits 10-30 dB under the lines; it shows, if anywhere, in a new line's pauses.
4. **The announcer.** K03's announcer lines are kept (the reference take); the lines re-spoken in K03 (L11-L13) are
   before its PA treatment, so K03's split (of the take with the PA) serves. In **K13**, L54 is re-spoken and goes
   through the PA treatment again, which treats the whole sound in 4.40-10.98 s and leaves a reverb tail after it (in
   `K13_cel`, the voice stem just after L54 and just before L55 holds that tail, -24 dBFS). So K13 is built from
   **`K13_raw`**: take all four lines out of it (its figures, below the table, match K13's: old voice 22-34 dB under
   in its bins; in the bed, at the room, +0.1 to +0.5 dB; no word left), lay the four new lines in, then run
   `tools/pa_voice.py` over 4.40-10.98 s as before. Outside 4.4-12.5 s the two takes' sound differs by -54 to
   -70 dBFS (the codec), against a take at about -24 dBFS. `K13_voice.wav` / `K13_bg.wav` (with the PA) are there for
   comparison.
5. **Nobody has listened.** Every figure here is measured or Whisper's; no ear and no paid listening check (the Gemini
   key) heard the beds. One listen to the beds named in "In short" settles them.
6. Takes K01 and K05-K12 and K14 are 32 kHz in their files (nothing above 16 kHz); K02-K04 and K13 are 48 kHz.
   Both stems are 48 kHz either way.

## How to use it

For a take with lines to re-speak (`LINES.md` lists them per take):

1. **The bed:** the take's sound with the old lines out:

   ```bash
   cd /home/user/cines-engine/ai-film/d-word
   /root/leonxlnx/earshot/.venv/bin/python -I tools/voice_bed.py K11 L49,L50,L51,L52,L53 /path/K11_bed.wav
   /root/leonxlnx/earshot/.venv/bin/python -I tools/voice_bed.py K08 L39,L40,L41,L42,L43,L44,L45,L46 /path/K08_bed.wav \
       --span L39=5.84-6.56
   ```

   or in Python:

   ```python
   import sys; sys.path.insert(0, "tools")
   from voice_bed import load, lines_of, make_bed, cuts_of, SR
   v, b = load("K11")                      # out/voice/K11_voice.wav, K11_bg.wav (48 kHz, float)
   bed, info = make_bed(v, b, lines_of("K11"), ["L49", "L50", "L51", "L52", "L53"], cuts=cuts_of("K11"))
   ```

   Outside the spans (and their 30 ms ramps) the bed is the take's own sound, unchanged. All of a take's lines go in
   one call.
2. **The new line:** at 48 kHz, trimmed to its first and last sound and fitted to the old span without changing its
   pitch, so the mouths still match.
3. **Its level:** the old line's, which the split leaves unchanged: the voice stem's RMS over the span (`voice` for the
   line in `separation_check.json`, dBFS over both channels).
4. **Lay it in:** add it to the bed from `start` (to both channels: the takes' voices are centred), check the peak,
   and put the sound under the take's picture in a new file (never over `out/takes` or `out/cuts`), e.g.
   `ffmpeg -i out/takes/K11_cel.mp4 -i K11_new.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ...`.
   K13: build the sound from `K13_raw`, put it under `out/takes/K13_quickclean.mp4`'s picture in a new file, run
   `tools/pa_voice.py NEW.mp4 NEW_pa.mp4 4.40-10.98` on that, and take its sound to K13's picture.
5. **Check:** each new line word for word and in sync (Whisper small on the span; its onset at `start`), and the bed's
   old words gone (`tools/check_separation.py out/voice --takes K11 --whisper` measures the beds of every line).

`separation_check.json` holds, per line: `mix`, `voice`, `bg` (dBFS over the span), `res_under_line`, `tf_leak` (dB
against the voice) and `bed_tf_over_room`, `voiced_bg`, `fill` (the room-tone spans before and after, their levels,
`room_match` and `room_match_unfilled` at the start and end), the Whisper texts (`whisper_voice`, `whisper_bg`,
`whisper_bed`, `whisper_removed`) and `edge` (the loudest 20 ms of the voice stem just outside the span); per take,
the voice stem's and the take's levels outside the lines.
