# Ep01 pilot sound (00:00 to the box snap)

The pilot runs 49.542 s (1189 frames at 24 fps), the length of the narration. Nothing is time-stretched. The picture is
`out/ep01_pilot_0045_picture.mp4` (Look) and the clock is `design/cues.json` (Look, locked to `vo/words.json`). The
deliverable is `out/ep01_pilot_0045.mp4`: the picture's video stream copied, this mix as AAC 256k.

## Rebuild

Every Python step except `vo_ep01.py speak` and `lyria_ep01.py` runs locally in the earshot venv
(`/home/user/leonxlnx/earshot/.venv/bin/python`). The tools import the pop-test tools (`../../pop-test/tools`)
rather than copying them.

| Step | Command | Writes |
|---|---|---|
| Narration | `tools/vo_ep01.py speak`, then `check`, `assemble`, `trim` | `vo/takes/`, `vo/check.json`, `vo/vo.wav`, `words.json`, `lines.json` (and the `*_untrimmed` copies) |
| Music (paid; ledger) | `tools/lyria_ep01.py`, then `tools/score_check_ep01.py` | `score/E1.mp3`, `E2.mp3`, `requests.json`, `check.json` |
| CC0 foley | `tools/fetch_cc0_ep01.py search/add/fetch_all` | `sfx/sources.json`, `gen/cc0_<id>.wav` |
| Foley library | `tools/foley_ep01.py cand`, then `rank`, then `final` | `gen/cand_*.wav`, `gen/rank.json`, `sfx/*.flac`, `sfx/plan.json` |
| Mix | `tools/mix_ep01.py --mux` | `ep01_pilot_mix.wav`, `stems/ep01_*.flac`, `mix_report.json`, the mp4 |
| Listening checks | `tools/listen_ep01.py` | `listen_report.json` |

The `gen/*.wav` files are gitignored. `cand` rebuilds them; `earshot make` is seeded, and the CC0 cuts come from the
previews listed in `sources.json`.

## Narration

The narrator is Quiet Essayist (US), `voice_6hu17124neiz`, on `gemini-3.8-flash-tts`, with the same style annotation
as the brain sample. Paragraphs P1 and P2 are spoken verbatim as 10 sentence takes (`vo/script.json`), three takes
each; M2 was re-voiced as "listing them evenly", which makes 33 requests in all. Whisper large-v3-turbo hears every
pick word for word, including "twelve-dollar" (singular; the CTC decode reads TWELVE DOLLAR).

Picks:
- Q2 take 2: the only take whose answer falls; the others lift "nicer?".
- W3 take 2: the other takes breathe mid-sentence.
- M2 take 2: 2.18 words a second.

Timing (`tools/vo_ep01.py assemble`):
- 1.00 s head and 1.60 s tail.
- Each question-to-answer beat is set from the TTS's own 0.95–1.47 s: 0.85 s for Q1 and Q2, 0.95 s for Q3.
- M3 gets a 0.65 s beat.
- W1 lands at 18.76, so P1 ends at 17.359 and the switch and fold sit in the gap.

All edits fall in silence, at zero crossings with 5 ms fades.

Pilot revision 2 (`tools/vo_ep01.py trim`) shortens three P2 sentence pauses so the restaged wardrobe moves faster.
Speech end to next speech start:

| After | Was | Now | Removed |
|---|---|---|---|
| "wardrobe." | 0.730 s | 0.50 s | 0.230 s |
| "use." | 0.810 s | 0.55 s | 0.260 s |
| "occasion." | 0.759 s | 0.45 s | 0.309 s |

Every cut sits inside the digital silence that `assemble` put between two takes, with a 5 ms crossfade, so the trimmed
`vo.wav` is the untrimmed one with only zero samples removed (checked sample for sample). It is now 48.747 s. Whisper
still hears it with 0 errors.

Unchanged: the words, their durations, the question-to-answer beats, the 1.40 s gap before "And" and the 1.25 s gap
before "Apparently". The assembly is kept as `vo_untrimmed.wav`, `words_untrimmed.json` and `lines_untrimmed.json`,
and `lines.json` records the cuts under `trim`.

## Music (Lyria 3.5: 2 of the pilot's 3 requests; the episode budget is about 8)

**E1 (museum)** is a Baroque minuet for string quartet and harpsichord, 76 BPM.
- Its first downbeat is at 0.42 s, so the museum hush is heard alone first.
- It is cut dead (3 ms) 2 ms after the light switch's attack at 17.750 s, mid-bar and mid-phrase. This is the gag.
- From the switch to the fold, the music and bed stems are digital silence.

**E2 (wardrobe)** is cello, felt piano and pizzicato.
- It is edited to nine of its eighteen bars: bars 1–4, then bars 14–18 and the final chord.
- The splice is the closest pair by chroma: 0.84 at the splice, and 0.78 for the bar before. It falls on a downbeat attack at 32.41 s, under "special".
- The final chord lands with the box snap at 48.250, and the entry follows from that: 19.79 s, on "Sam's wardrobe".
- The chord rings into the black and fades out from the cut (48.375) to the end.

**Levels.** The music sits 15 LU under the voice while he speaks (median 15.8 LU in the mix) and 3 dB up in pauses.
From the proud click on, it holds the under-voice level, so it does not swell into the last chord. E2 is 1 dB quieter
again.

E1 reads as G major and E2 as F major. The dead cut and the dark gap separate them, so neither take is pitch-shifted.

## Foley (`sfx/plan.json`; placed by `mix_plan.json`)

The foley is dry and selective. It follows the brief's list: museum hush, the guard's heels and steps, the switch, the
fold, three cards and card 3's zip, Sam's stomp, two heel clicks for the posts and the rope, the rope hook, the proud
click and the box snap.

These are left silent: the hat fix, Sam's reach and retreat, his sigh, the cards leaving, and card 2's push.

The guard's heels and steps (in the brief, "little heel clicks") are two takes from a real marble recording (Freesound
118984, CC0), used in turn so that repeats differ:
- Each is placed on its main transient (the first ms within 12 dB of its peak), which falls at the start of its drawing's frame.
- In the museum they get a synthetic 1.6 s marble-hall tail. In the wardrobe they are dry.
- The steps keep an even level under the words.
- A brighter high-heels recording (Freesound 452532) was tried and read as "a wooden tick", so it is not used.

The other sounds:
- **switch:** an earshot design (`switch/wall`), a two-part click.
- **fold:** a page turn slowed 4 semitones.
- **cards:** three page/card takes; the zip is card 2's take at 1.6x.
- **hook:** a small metal tick.
- **box:** a real box lid (Freesound 711721, CC0) whose snap peaks on the impact drawing (frame 1158).
- **beds:** earshot room tones. The museum's (−30 LU against the voice) dies with the music; the bedroom's (−38 LU) rises under the fold and stops at the cut to black.

## Mix (`tools/mix_ep01.py`; numbers in `mix_report.json`)

- Loudness: −14.01 LUFS integrated (ffmpeg −14.0), −2.0 dBTP, LRA 3.6 LU.
- Master limiter: at most 1.68 dB, on the proud click; 43 ms over 1 dB. Elsewhere it stays under 0.9 dB.
- Mono loudness −14.02; left–right correlation 0.993.
- Voice chain: the brain sample's, unchanged.
- Sync, measured in the mix. Cue times are taken from the frame numbers in `design/cues.json`, which are exact; its rounded times are not used.
  - The attacks of the heels, steps, switch, hook and stomp are inside their cue frames.
  - The fold and the cards start on their cue frames and swell after.
  - The lights go out on frame 426, and the switch attack is at 17.750 s.
  - The box snap peaks at 48.250 (frame 1158); the picture cuts to black on frame 1161.
- The mp4's video stream is MD5-identical to the 12:08 picture. The decoded AAC lines up with the WAV at the switch and the snap, with 0 ms lag.

## Listening checks (`listen_report.json`)

- **Whisper** on the mix: 0 errors in 90 words.
- **Forced choices** (earshot):
  - 100 % for the switch, the fold, the posts' heel click and the box snap.
  - 33–83 % for the museum insert's clicks and landings.
- **The music:** 100 % "Baroque chamber music" before the switch; the stem is silent after it.

The small sounds under the narration (cards, hook, stomp, proud click, steps) score 2–36 % in earshot's three-way choice.

An A/B against the same mix without effects scores about the same, so this test cannot resolve quiet sounds under
speech; those numbers are not a verdict. Instead, `mix_report.json` gives each effect's margin over the rest of the
mix in its strongest third-octave band:

| Sound | Margin | Band |
|---|---|---|
| cards | 21–26 dB | 5 kHz |
| hook | 25 dB | 10 kHz |
| proud click | 15 dB | 800 Hz |
| stomp | 7 dB | 400 Hz |
| museum insert clicks | 21–36 dB | 635–800 Hz |

Over the pizzicato and the harpsichord, earshot's timeline hears the evenly spaced steps as "a clock ticking".
