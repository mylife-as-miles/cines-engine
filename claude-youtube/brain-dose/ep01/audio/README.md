# Ep01 sound

The pilot (00:00 to the cut after the box snap) is described first; it is act 1 of the episode. The whole episode
(acts 1-5, 464.75 s) is in "The whole episode: music, foley and mix" at the end, and its narration under "The whole
episode (sections 3-18)".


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
| Narration, pilot | `tools/vo_ep01.py speak`, then `check`, `assemble`, `trim` (all refuse once `vo_pilot.wav` exists) | `vo/takes/`, `vo/check.json`, `vo/vo.wav`, `words.json`, `lines.json` (and the `*_untrimmed` copies) |
| Narration, episode | `tools/vo_ep01.py speak`, `retake`, `retake2`, then `check_ep`, then `episode` (`episode keep-whisper` when only silences changed) | `vo/takes/P*`, `vo/check.json`, `vo/vo.wav`, `words.json`, `lines.json` (the pilot kept as `*_pilot.*`) |
| Music (paid; ledger) | `tools/lyria_ep01.py`, then `tools/score_check_ep01.py` | `score/E1.mp3`, `E2.mp3`, `R1-R5.mp3`, `requests.json`, `check.json`; the log is `score/sources.json` |
| CC0 foley | `tools/fetch_cc0_ep01.py search/add/fetch_all` | `sfx/sources.json`, `gen/cc0_<id>.wav` |
| Foley library | `tools/foley_ep01.py cand`, then `rank`, then `final` (`final episode` for acts 2-5), and `notes` for the spiral's plucks | `gen/cand_*.wav`, `gen/rank.json`, `sfx/*.flac`, `sfx/plan.json` |
| Mix, pilot | `tools/mix_ep01.py --mux` | `ep01_pilot_mix.wav`, `stems/ep01_*.flac`, `mix_report.json`, the mp4 |
| Mix, episode | `tools/mix_ep01_full.py [--mux]` (plan: `mix_plan_ep01.json`) | `ep01_full_mix.wav` (gitignored), `ep01_full_mix.flac`, `stems/ep01_full_*.flac`, `mix_report_ep01.json`; with `--mux`, `out/ep01_full.mp4` |
| Listening checks | `tools/listen_ep01.py` (`--episode` for the whole mix) | `listen_report.json`, `listen_report_ep01.json` |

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

### The whole episode (sections 3-18)

`vo/vo.wav` is now the whole episode: 464.75 s (11154 frames). The last word ends at 443.75 s, followed by 21.0 s of
digital silence: the lacing (about 9 s) and section 19's 12 s, which have no narration.

The pilot's 0-48.747 s are copied sample for sample from `vo_pilot.wav`, and `episode` asserts it. `vo_pilot.wav`,
`words_pilot.json` and `lines_pilot.json` keep the pilot-only versions.

**Takes.** Sections 3-18 are 58 lines (`vo/script.json`, P3_1-P18_2, each tagged with its `para`), spoken with the same
voice, model and style annotation, one line per request.
- The first three takes of every line ran about 20 % fast and high. Every line got takes 4-6 with "at a relaxed,
  measured pace" added.
- Nine lines that still drifted got takes 7-9 restyled (slower, lower or quieter; `RESTYLE` in the tool).
- That makes 383 requests for the episode (375 takes and 8 pace tests); the ledger is `vo/takes/requests.jsonl`.

**Picks** (`check_ep`). Each take is measured against the pilot's picks:
- pitch: median f0 92.1 Hz;
- pace: articulation rate 2.75 words/s on voiced time;
- timbre: third-octave long-term spectrum.

Takes are screened on those, then Whisper transcribes in screening order until one is word-perfect and unflagged.
- The episode's picks have a median pitch of 95.2 Hz and an articulation rate of 2.79 words/s.
- Seven kept picks carry a small flag. One pick (P6_2) overrides the score after a second pitch estimator.
- The reasons are in `EP_PICK_WHY` in `tools/vo_ep01.py` and in `lines.json`.

**Level.** Each new line is levelled the way `assemble` levelled the pilot. M1's gain is recovered from `vo_pilot.wav`
(residual −121.6 dB; W4 is predicted within 0.0 dB), and each line is moved 70 % of the way to it. New lines peak at
−2.65 dBFS.

**Timing.** Lines sit at speech-to-speech gaps, with digital silence between them:
- 0.6 s within a paragraph;
- 1.1 s between paragraphs;
- 0.50-0.75 s at sentence breaks inside a take (the read's own pause).

The holds (speech end to next speech start; `lines.json` → `episode.holds` and `holds_inside_takes`):

| Where | Hold | Why |
|---|---|---|
| "promoted." → "Let's" | 2.283 s | lands section 3 at 49.00 s; the lid snap cuts straight to the cork |
| "better?" / "special?" | 1.5 s each | script holds; the music and the dinner carry on |
| §6 "continues." | 1.2 s | the spiral's match cut |
| §7's four phrases | 1.5 s × 3 | script: four dry phrases |
| §7 "price." | 3.6 s | Look: the guard, the invitation, the NOT TODAY stamp |
| §9 "cake?" | 1.8 s | script hold: the prediction |
| §10 "used it." → "About…" | 0.7 s × 2 | the bars |
| §10 "percent." | 0.9 s, 1.2 s | the bars land with the café bell |
| §11 "time?" | 1.5 s | the blank future month |
| §12 before "Suddenly…" / "Meet Future Sam." | 0.8 s each | the beat |
| §12 "Sam." | 1.5 s | Future Sam on his cloud |
| §14 "arrived yet." | 1.5 s | script: the look to camera, one teacup clink |
| §15 "ahead." | 2.0 s | the merge, the floor plan, the quieter theme |
| §16 exhibits | 0.8 s × 2 | one exhibit at a time |
| §16 "happen." | 1.2 s | the tiny guard |
| §17 "counted." | 2.0 s | the shoes; the match cut to the bedroom |
| §18 | 1.1, 1.2, 1.5, 1.6 s | Tuesday, slower; the box and the room carry it |

**Section first words.**
- §3 0:49.00
- §4 1:13.84
- §5 1:35.40
- §6 2:01.10
- §7 2:28.46
- §8 2:41.62
- §9 3:08.23
- §10 3:38.91
- §11 4:11.85
- §12 4:42.20
- §13 5:09.62
- §14 5:48.62
- §15 6:11.01
- §16 6:24.14
- §17 6:52.46
- §18 7:10.28

**Whisper on the whole file.** It finds 5 differences in 936 words, and none is a real error:
- "Jaclyn" for "Jacqueline";
- "some day" for "Someday";
- "Thank you", invented in the silent tail. A timestamped pass hears it only while the 21 s of digital silence is
  included.

The §14 hold was shortened from 1.8 s to 1.5 s after that pass. `episode keep-whisper` checked that every non-zero
sample is unchanged and in the same order, then carried the result over.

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

## The whole episode: music, foley and mix

`tools/mix_ep01_full.py` mixes acts 1-5 on the picture's clock: 11154 frames = 464.75 s. The clock comes from
`design/acts.json` and the locked cue sheets `design/cues_act1-5.json` (Look, Look B). Every cue is placed on its sheet's
frame number by id, so a re-exported sheet moves its sounds with it. The mixer prints STALE CLOCK if a sheet's frames
or its vo.wav length disagree with `acts.json` and `vo/vo.wav`. Act 1 is the pilot's own plan, `mix_plan.json`, as it
stands; the picture now cuts from the lid snap straight into section 3, and E2's last chord fades over the first second
of act 2. Acts 2-5 are `mix_plan_ep01.json`. Everything else is the pilot mixer's model, unchanged:
- the voice chain;
- effect classes against the voice's loudness;
- the limiter governor;
- the music ride 15 LU under the voice and 3 dB up in pauses;
- the true-peak master and the AAC loop.

### Music (Lyria 3.5: 7 of the 8 authorised requests; R6 unspent)

R1-R5 all passed `score_check` except in a few 2.5 s windows where its voice labels or forced choice wavered. Only the
passing windows are used:
- R2: 0-45 s;
- R3: all except 27.5-30 s;
- R4: 7.5-20 s and from 30 s;
- R5: 0-20 s and from 30 s.

So no retake was needed. Each piece is cut on bar attacks (librosa beats, the downbeat phase with the strongest low
band) and placed by one anchor bar on a picture cue. The spans are in `mix_report_ep01.json` (`music_pieces`) and
`score/sources.json` (`mix`).

| Episode | Take (s) | Where | How |
|---|---|---|---|
| 0:47.6-1:42.0 | R1 0-29.8 + 37.6-62.2 | sections 3-4, the dinners | from the cut out of act 1; bars 11-13 cut (chroma 0.97) so that bar 21 lands on the fold (1:35.67); out under "Jonah Berger" |
| 1:40.8-2:13.0 | R2 0-32.3 | sections 5-6, the study | comes in on "Berger"; bar 13 on the cushion swelling into the spiral |
| 2:13.3-2:26.8 | (effects) | the spiral | earshot pizzicato notes in R2's C minor: G, C, E flat, G on the four landings, then 23 notes, one every 3 drawings, climbing in three-note steps to D |
| 2:27.6-2:31.5 | E1 0-3.9 | section 7, the wing | the museum theme again, its first downbeat on the pull back; cut dead on the drill's attack (the switch gag once more); the build is dry |
| 2:55.9-3:23.4 | R3 0-27.5 | sections 8-9, the café | the café's own music: low-passed at 5 kHz, a small room, 4 dB down, under the café murmur; it leaves with the café |
| 3:26.7-4:11.2 | R2 0-44.5 | sections 9-10, the sample and the bars | bar 5 on the push across to the bars; ducked 12 dB from 0.12 s before each café bell to 1.6 s after (31 % on "ten", 6 % on "only two") |
| 4:11.3-4:29.7 | R3 32.1-50.6 | section 11, the calendar | full range from the page flip; out as the Saturday column becomes a floor; the shoves and dings are dry |
| 5:01.4-5:08.8 | R4 8.2-15.6 | section 12, the cloud | a downbeat on the cut to the cloud |
| 5:08.9-5:48.1 | R2 2.4-41.6 | section 13, resource slack | bars 1-17 fill the match to the calendars and the cut back to the cloud almost exactly (39.24 s of music for 39.25 s) |
| 5:48.1-6:07.8 | R4 30.9-50.7 | section 14, the cloud | cut dead on the cut to the deadpan close (frame 8828); then 1.5 s of silence, the one teacup clink at frame 8882, and the page whoosh peaking on the cut to TODAY (8904) |
| 6:20.6-6:31.6 | E1 0-11.0 | sections 15-16 | the opening theme comes in on the museum plan through a wall (1.2 kHz low-pass, 8 dB down); in full on the act 5 cut; from the pull out it opens into a 3 s hall and thins away over 4 s |
| 6:32.3-7:04.2 | R5 0-12.3 + 41.4-61.0 | sections 16-17, the hall | the sparse minuet; bars 1-4 spliced to bar 17 (chroma 0.98), which also drops both flagged windows; its open final chord lands on the hold on the shoes (7:01.33) and is gone by the match cut to the bedroom; held 2 dB under the pause level, so it never swells |
| 7:41.75-7:44.75 | E2 56.8-59.8 | section 19 | the one soft closing note: the chord that closed the pilot, on the wordmark, ringing to the last frame |

Section 18 and the lacing have no music.

### Foley and ambiences

There are 454 placed sounds: 50 in act 1 (the pilot's) and 404 in acts 2-5. For the episode the library (`tools/foley_ep01.py`)
adds 63 earshot effect designs, 3 ambiences and the spiral's 10 plucked notes. Each effect and ambience was ranked
against wrong answers (`gen/rank.json`), and the picks are listed with their reasons in `sfx/plan.json`. Some sounds read as something else in the ranking and are kept small:
- the stamps read as a drum;
- the icing reads as mud;
- the lid and the tissue read as a crisp packet.

The punch-like thuds were dropped: the stack falls on paper slaps and pats.

Pilot sounds return in the episode:
- the heels, for the guard and the far-off steps in the hall;
- the box, bounce and settle, for the lid snap in section 17 and the shoebox;
- the cards, for OPEN TONIGHT and SAVE IT;
- the fold, loom and zip, for the diagrams and calendars;
- the socks, for section 18. Beds, each in LU against the voice:

| Bed | LU | Span |
|---|---|---|
| dinner room | −36 | rises under the tilt onto the table; out with the fold |
| museum hush | −30 | the wing, sections 7-8 |
| café murmur | −32 | sections 8-9 |
| bedroom tone | −40 | Sam at home, section 12 |
| hush | −31 | the gallery |
| hush, darker | −27 | the hall, low-passed at 3.5 kHz; cut on the match to the bedroom |
| bedroom tone | −38 | section 18 |
| street | −30 | 4 s; cut on the picture's cuts |
| hush | −30 | the pedestal; out under the wordmark |

Steps are on the contact drawings of each walk: every 4 drawings, 1/3 s. They cover the workers, the guard, the
attendant, Future Sam, the sock steps, the carry and the exit. The street stroll (P6) has its own heel strikes, one
every 12 frames, with the late landing after the toe catch; the scuff is on the stub (10932). The ticks fall one per drawing, or one
every 2 drawings, as each sheet says. Every effect aligned on its attack has that attack inside its cue frame.

The cork pops align on the pop itself (`"align": "main"`: the attack of the sound's loudest 10 ms). The cork's twist,
11 dB under the pop, plays in the 5 frames before the cue as anticipation. On its first attack the pop landed 5 frames
late. Each pour starts 4 frames after its pop, on the frame the glasses fill. Of the other 314 cues aligned on their
attack, 31 have their loudest 10 ms more than 2 frames after the first attack. All of these are double or triple hits
(the pats, slaps, plate ticks and two paper flutters) or the pilot's pops and zip. In each, the first hit is no more
than 4 dB quieter than the loudest, and sometimes louder. That first hit is a full hit, so it stays on the cue.

Fix round v2 added sounds for the new picture beats; the music is unchanged.

**NOT TODAY, now in a 6x insert:**
- a whoosh as the stamp comes down into frame;
- the rubber stamp at hero level, drier;
- the new `slam` (earshot's short boom) 3 dB under it. Alone the slam reads half as a drum hit, but with the stamp
  the pair reads 100 % as a slammed stamp, with no drum.

**The café attendant:**
- his steps in;
- one soft rub for each polish circle, 51 up to the flip. The guard's hat rustle, cut to a circle, reads 91 % as a
  cloth polishing a bell; every new polish design read as paper tearing or a balloon.
- a small pluck on each of his five hopeful glances. Each note comes from R2's chord at that glance, and the five
  fall G, A♭, F, E♭, D.

**Also:**
- Future Sam's soft steps on the research board, the page tug and its spring-back;
- nudges on the eight TODAY landings that shoulder a neighbour, and a paper slide as the blocks clear;
- the guard's steps and hat in 2G, his two proud heel clicks and the voucher's eager flick;
- the guard's glove before "please", and the hat fix v3 (a rustle on its 1s run, a click of the peak);
- the P6 stroll's heel strikes and the scuff on the stub.

Sam's small exhale as he decides is left silent: the narrator's "Nothing" starts 60 ms after it.

### Mix (`mix_report_ep01.json`)

- Loudness: −14.0 LUFS integrated (ffmpeg −14.0), LRA 4.2 LU.
- By act: −14.24, −13.84, −14.14, −13.82 and −14.34 LUFS.
- True peak: the WAV is −2.3 dBTP. The AAC encode, which the mp4 carries stream-copied, is **−2.08 dBTP** decoded and
  4x oversampled (ffmpeg −2.1). The first try passed.
- Master limiter: at most 1.97 dB, at the pilot's proud click (46.33 s). It is over 1 dB for 156 ms in all. The
  next deepest are on the narrator alone: 1.49 dB (6:01.1) and 1.38 dB (2:41.9).
- The first cork pop, which lands on the pop inside "open", is trimmed 1.5 dB. The limiter there went from 1.61 to
  1.34 dB, so less, but not gone. The voice on "open" already peaks about at the ceiling before the limiter, and the
  pop's transient adds on top of it. A low-pass would not help, since the crest stays about 12 dB. Clearing it would
  take about 5-6 dB more trim, which would bury the pop, so it stays: under the governor's 2 dB, and no deeper than the
  narrator's own peaks.
- The governor turns down one effect, the pilot's proud click (3.5 dB). No effect in acts 2-5 needed it, and none
  hits its peak cap.
- The music sits a median 16.0 LU under the voice while he speaks (11.7-22.1 LU from the 10th to the 90th
  percentile); by act the medians run 15.0-16.7 LU.
- Mono loudness −14.0; left–right correlation 0.993.
- Effects in acts 2-5 stand a median 10.9 dB clear of the rest of the mix in their strongest third-octave band. 77 %
  are clear (> 0 dB). The 11 % under −6 dB are mostly texture: the tick runs and the nudges under the blocks, the
  trolley and the pea under words, the first worker steps and the far-off hall heels. Also under −6 dB: two paper
  stamps, two of the climbing plucks, two of the attendant's glance plucks, a push scrape and two of Future Sam's sock
  steps.
- The bells are 34 and 49 dB clear at 10 kHz.
- Files:
  - `ep01_full_mix.flac`: the master, 73 MB, for git;
  - `stems/ep01_full_{vo,music,fx,bed}.flac`: 14-45 MB each, and they sum to the mix;
  - `ep01_full_mix.wav`: 134 MB, gitignored.

### Listening checks (`listen_report_ep01.json`)

- **Whisper** on the whole mix finds 5 differences in 936 words, and none is a real error:
  - "Shue" for Shu;
  - "some day" for Someday (counted as two differences);
  - "Thank you" (two), invented after the last word, where there is no narration (as on the bare narration).
- **The bells** read 100 % and 99 % in earshot's forced choice against the narrator alone or with a drum hit. Through
  each ring R2 is 11.2 and 10.1 dB lower than in the second before.
- **The dead cuts:** the music stem is digital silence from the drill's cut to the café (24.4 s) and from the cut to
  the deadpan close to the museum plan (12.8 s).
- **Forced choices** for the other story effects:
  - 91-100 %: the clinks, the drill, the thunk, the café and shop bells, the teacup, the page flip, the shoebox, the lid
    snap and the NOT TODAY slam;
  - 66-79 %: the 2 MONTHS stamp (79 %), the NOT TODAY stamp (69 %) and the P6 scuff (66 %). The cork pops are below.
  - 6-29 % under speech: the fold, the dome, the loom, the page whoosh and the 3 WEEKS stamp. These are 25-52 dB clear in
    their band, except the stamp. As the pilot found, this test cannot resolve a quiet sound under the narrator, so those
    numbers are not a verdict.
- **In context** (the v1 and v2 mixes, same windows, same alternatives):
  - NOT TODAY as "a rubber stamp slammed down hard on paper": 32 % in v1 and 34 % in v2. In v2 "a door slamming"
    takes 0.45 (0.17 in v1), so the two slams together get 79 % against 49 %, while the drum hit and the gunshot
    fall from 51 % to 21 %. The slam reads as a slam, not a drum, though CLAP hears more door than stamp in it. As
    "a rubber stamp thumped onto paper" it reads 57 % and 56 %, the top choice both times.
  - The scuff, as "a shoe toe scuffing on the pavement" over footsteps on a quiet street, in its own window: 28 % in
    v1, where a door knock took 0.51; 34 % in v2, where the knock falls to 0.34 (a near tie). The late landing at step
    36 reads 79 % as a heavier footstep (z +2.8).
- **The cork pops** read 32 % and 75 % (z +2.0, +1.8). Each lands on its frame inside "open", 12 dB clear in its band.
  The window holds the twist, the pop and the pour.
- **The delivered mp4** (`out/ep01_full.mp4`, the v2.1 picture; its audio is sample-identical to v2's, AAC stream included):
  - 11154 frames, 464.75 s of video and 464.75 s of audio (AAC 48 kHz, 263 kb/s);
  - its video stream is MD5-identical to `out/ep01_full_picture.mp4` (546da73b4c05c8eaeb93fb5b6f0b4b95);
  - the decoded AAC measures −14.02 LUFS and −2.08 dBTP (4x oversampled); ffmpeg reads −14.0 LUFS and −2.1 dBTP;
  - against the WAV, the AAC lags by 0 samples at all 37 story and hero effects.
- **The timeline of the mp4** (earshot, on its own audio and picture cuts, with the 316 onset- and main-aligned effects
  as cues):
  - **Cues:** 77.5 % have an onset within a frame (48 % by chance) and 94 % within 100 ms; the median offset is 16 ms.
    Four have no onset of their own in the mix, all quiet texture by design: two of the pilot's far-off guard steps
    (0:41.8, 0:42.2), the last worker step (2:31.2) and the voucher hop (2:59.1).
  - **Cuts:** of 200 picture cuts, 51.5 % have a sound onset within a frame (48 % by chance) and 85.5 % within 100 ms;
    the median offset is 37 ms. Many of the episode's cuts fall in narration with no effect on them. 18 have no sound
    onset at all, among them the two insert cuts at 2:40.1 and 2:41.1.
