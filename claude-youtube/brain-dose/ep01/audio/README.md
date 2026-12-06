# Ep01 pilot sound (00:00 to the cut after the box snap)

The pilot runs 48.167 s (1156 frames at 24 fps). The picture cuts to black on frame 1144 (47.667 s), just after the box
snap, and holds black for 0.5 s. Nothing is time-stretched. The narration (`vo/vo.wav`, 48.747 s after the revision-2
trim) ends at 46.717 s, and the silence after it is cut at the picture's end. The picture is
`out/ep01_pilot_0045_picture.mp4` (Look's final revision-2 render) and the clock is `design/cues.json` (Look, locked to
`vo/words.json`). The deliverable is `out/ep01_pilot_0045.mp4`: the picture's video stream copied, this mix as AAC 256k.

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

Revision 2 made no new request: E1 is unchanged, and E2 is re-edited to the new clock.

**E1 (museum)** is a Baroque minuet for string quartet and harpsichord, 76 BPM. It is unchanged.
- Its first downbeat is at 0.42 s, so the museum hush is heard alone first.
- It is cut dead (3 ms) 2 ms after the light switch's attack at 17.750 s, mid-bar and mid-phrase. This is the gag.
- From the switch until E2 enters, the music stem is digital silence. The bed stem is silent until the fold.

**E2 (wardrobe)** is cello, felt piano and pizzicato.
- It is edited to nine of its eighteen bars: bars 1–4, then bars 14–18 and the final chord.
- The splice is the closest pair by chroma: 0.84 at the splice, and 0.78 for the bar before. It falls on a downbeat attack at 31.49 s, in the breath before "a special".
- The final chord's attack lands with the box snap at 47.333 s (frame 1136), and the entry follows from that: 18.877 s, just after the fold lands (18.750) and on "And", the paragraph's first word.
- The chord rings into the black and fades out from the cut (47.667) to the end (48.167).

**Levels.** The music sits 16 LU under the voice while he speaks (median 16.0 LU in the mix; 12.1–19.0 LU from the
10th to the 90th percentile) and 3 dB up in pauses. From the proud click on, it holds the under-voice level, so it
does not swell into the last chord. E2 is 1 dB quieter again.

E1 reads as G major and E2 as F major. The dead cut and the dark gap separate them, so neither take is pitch-shifted.

## Foley (`sfx/plan.json`; placed by `mix_plan.json`)

The foley is dry and selective. Each sound is placed on the frame number of its cue in `cues.json`.

| Scene | Sounds |
|---|---|
| Museum (unchanged) | the hush, the guard's heels and steps, the switch, the fold |
| Sam | a sock step as he rocks; two as he steps back to the battered pair; a leather pull on each toe-in; the stomp |
| Party card | card in, the pop-up, a small confetti puff, the fold away |
| Restaurant card | card in, the pop-up, the tablecloth flap one drawing later, the table sliding off |
| Calendar | card in, the looming whoosh, the zip-off |
| Guard | nine off-screen steps under the calendar, then one on screen; two heel clicks for the posts and the rope; the rope hook; the proud click with the salute snap; the landing |
| Box | the lid's snap, its bounce, its settle |

These are left silent: the hat fix, Sam's glances, reach and retreat, his sigh and shoe wiggle, the recoil, the cards
opening and leaving, the table touch and push, and the box's fall.

The guard's heels and steps (in the brief, "little heel clicks") are two takes from a real marble recording (Freesound
118984, CC0), used in turn so that repeats differ:
- Each is placed on its main transient (the first ms within 12 dB of its peak), which falls at the start of its drawing's frame.
- In the museum they get a synthetic 1.6 s marble-hall tail. In the wardrobe they are dry.
- The off-screen steps are 5–5.5 dB down, panned right and low-passed at 4 kHz; the on-screen one is 2 dB down.
- Sam's stomp is a heel take low-passed at 900 Hz.
- A brighter high-heels recording (Freesound 452532) was tried and read as "a wooden tick", so it is not used.

The other sounds are earshot designs, each ranked against wrong answers (`gen/rank.json`), except the box's three:
- **switch:** `switch/wall`, a two-part click. **fold:** a page turn slowed 4 semitones.
- **cards:** three page/card takes. The party card folds away on card 3's take at 1.3x.
- **pop-ups:** two paper takes, one for each card that springs open. A third (`popup_3`) is in the library but not placed. **confetti:** the smallest party-popper design; the worded ones read as a drum hit.
- **tablecloth:** a cloth swipe. **table:** a short panel slide. It starts on frame 940, where the table leaves Sam's hand, and is silent by frame 950 (`table.out`).
- **loom:** a papery rising whoosh at 1.206x, stopped dead on the zip. The deep designs are too big for paper.
- **zip:** a fast page. Every swish design read as a sword swing.
- **socks:** two soft-step designs. **shoe:** a soft leather grab, 1.15x on the second toe-in.
- **salute:** the best of ten, still heard half as a whip crack, so it sits under the proud click.
- **hook:** a small metal tick.
- **box:** a real box lid (Freesound 711721, CC0); its transient starts 17 ms before the impact drawing (frame 1136) and peaks on it. The bounce is a real cardboard tap (Freesound 364740, CC0). The settle is cut from the same recording as the snap.
- **beds:** earshot room tones. The museum's (−30 LU against the voice) dies with the music; the bedroom's (−38 LU) rises under the fold and stops at the cut to black.

## Mix (`tools/mix_ep01.py`; numbers in `mix_report.json`)

- Loudness: −14.01 LUFS integrated (ffmpeg −14.0), LRA 3.4 LU.
- True peak: the WAV is −2.3 dBTP. **The mp4 is −2.1 dBTP** (ffmpeg; −2.09 decoded and oversampled 4x).
  - The AAC encoder adds 0.15–0.3 dB of true peak, by no fixed amount. So the WAV is mastered to −2.3; the tool encodes, decodes and measures it. If either reading is over −2.0, it lowers the ceiling 0.1 dB and tries again (`aac` in the report).
  - The first try passed. The mp4 carries that exact encode, stream-copied.
- Master limiter: at most 1.99 dB, on "promoted" with the proud click (46.33 s); 55 ms over 1 dB. Elsewhere it stays under 0.8 dB.
- Mono loudness −14.03; left–right correlation 0.993.
- Voice chain: the brain sample's, with its peak-to-loudness target lowered from 11 to 10 dB. With the old target, the lower ceiling held the limiter over 1 dB for 750 ms.
- The proud click lands on the narrator's loudest syllable, so the effects governor takes it down 3.8 dB. The salute's 5 kHz snap carries the accent.
- Sync, measured in the mix. Cue times are taken from the frame numbers in `design/cues.json`, which are exact; its rounded times are not used.
  - The attacks of the heels, steps, switch, socks, shoe, stomp, pop-ups, confetti, tablecloth, zip, hook, salute, bounce and settle are inside their cue frames.
  - The fold, the cards, the loom and the table slide start on their cue frames and swell after.
  - The lights go out on frame 426, and the switch attack is at 17.750 s.
  - The box snap and E2's final chord meet at 47.333 (frame 1136); the picture cuts to black on frame 1144.
  - The parity fixes in the final picture (frames 934, 940, 1031 and 1037) move nothing. The table's small lift on 934 and the recoil holds have no sound.
- The mp4 has 1156 frames, and its video stream is MD5-identical to the final picture. `-shortest` is not used: with a stream copy it dropped the last 3 frames. The decoded AAC lines up with the WAV at the switch and the snap, with 0 samples of lag.

## Listening checks (`listen_report.json`)

- **Whisper** on the mix: 0 errors in 90 words.
- **Forced choices** (earshot):
  - 100 % for the switch, the fold, the posts' heel click, the confetti and the box snap; 98 % for the bounce and 96 % for the settle.
  - 32–81 % for the museum insert's clicks and landings.
- **The music:** 100 % "Baroque chamber music" before the switch; the stem is digital silence from the switch to E2's entry.
- **Timeline** against the picture: of the 35 cuts earshot finds, 71 % have a sound onset within a frame (48 % by chance) and 94 % within 100 ms. The median offset is 23 ms.

The other small sounds under the narration score 3–88 % in earshot's three-way choice. An A/B against the same mix without
effects scores about the same, so this test cannot resolve quiet sounds under speech; those numbers are not a verdict.
Instead, `mix_report.json` gives each effect's margin over the rest of the mix in its strongest third-octave band:

| Sound | Margin | Band |
|---|---|---|
| cards | 22–31 dB | 5–8 kHz |
| pop-ups | 14–27 dB | 3.2–6.4 kHz |
| loom | 27 dB | 5 kHz |
| salute | 27 dB | 5 kHz |
| hook | 32 dB | 10 kHz |
| proud click | 22.5 dB | 635 Hz |
| tablecloth | 12 dB | 800 Hz |
| zip | 10 dB | 2 kHz |
| bounce | 9 dB | 10 kHz |
| shoe pulled on | 5–24 dB | 500 Hz–8 kHz |
| sock steps | 6 and 18 dB | 5 kHz |
| stomp, table slide | 5–6 dB | 635–800 Hz |
| museum insert clicks | 9–35 dB | 400–800 Hz |

Three sounds sit under others and are felt more than heard:
- the third sock step (−11 dB);
- the confetti (−1 dB, under the pop-up, though earshot hears it at 100 %);
- the guard's landing (−7 dB, two frames after the proud click and salute).

The settle is 2 dB clear.

earshot hears the evenly spaced steps as "a clock ticking", over the narrator in the museum and over the pizzicato in
the wardrobe.
