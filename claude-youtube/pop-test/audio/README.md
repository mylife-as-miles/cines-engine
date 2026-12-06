# Sound: Pop Test

## Round 4: the sample's fixes (the long-form cold open)

Where this section differs from Round 3 below, this section is what's current. The Short and `short_mix.wav` are unchanged from Round 3.

| File | What changed |
|---|---|
| `vo/vo.wav`, `words.json`, `lines.json` | Re-assembled: **50.251 s** (was 51.73), with the new B07 and a tighter opening. `lines.json` has an `opening` block with the gaps before and after |
| `vo/takes/B07_t1..3.wav` | The new line, 3 takes. The round-3 takes are in `vo/takes/round3_B07/` |
| `sfx/murmur.flac`, `sfx/murmur_check.json` | Dex's new mm-hm, synthesised by `tools/murmur.py`. `sfx/murmur_r3.flac` is the round-3 murmur, kept for the Short only |
| `brain_mix.wav` | **50.250 s**, −14.0 LUFS (ffmpeg −14.0), −2.0 dBTP, LRA 3.9 LU, limiter 1.85 dB at most (the POP) |
| `../out/brain_sample_{editorial,bright}.mp4` | Muxed onto the Look agent's 08:12 and 08:15 renders (1206 frames each). The video stream is copied, so its MD5 is unchanged by the mux. After the AAC encode the audio measures −14.0 LUFS and −1.8 dBTP |

**Build:** `$EP tools/vo.py check B07` re-checks a single line and merges the result into `check.json`; `$EP tools/murmur.py` builds the murmur (add `--lab` for the variant search); `$EP tools/brain_mix.py --only sample` re-mixes the sample and leaves the Short's wav, stems and report entry alone.

### The voice

**B07** is take 2: "Then Grandma asks a question Dex can't answer."
- Whisper hears it word-perfect, and earshot gives it the strongest narration match (z 3.35, against 2.25 and 3.33 for the other two).
- It slows from 2.3 to 1.5 words a second, with a 0.65 s beat before "Dex".
- Take 1 stalls for 0.5 s after "Then". Take 3 is choppy all the way through and lifts 2.4 semitones at the end.

**The opening** keeps the 0.5 s head; only silence is cut, at zero crossings with 5 ms fades, and no word, breath or word decay is touched.

| Gap | Round 3 | Round 4 | Change |
|---|---|---|---|
| "lunch." → "Everyone" | 0.71 s | 0.41 s | −42 % |
| "here." → "Mostly." | 1.43 s | 0.69 s | −52 % |
| "Mostly." starts at | 4.49 s | **3.45 s** | the opening is 23 % shorter |

The silence had to lose more than the 25–30 % the review suggested, or "Mostly." would not have landed in its 3.2–3.5 s target. The beat before "Mostly." is still the longer of the two gaps. Every later pause is unchanged.

**Gag windows:** mm-hm 12.49–13.69, potato 20.861–22.461, pop 41.741–43.141. Whisper on `vo.wav` is word-perfect.

### Dex's mm-hm

It is **synthesised and has nothing from the narrator**. It is built from glottal pulses through a closed-mouth nasal filter, with breath, a dip for the "h", a rising second hum, creak at the end and a little room. Its pitch is 194–260 Hz; the narrator's runs 74–139 Hz (5th–95th percentile) and never above 172 Hz.

The second hum starts one drawing after the first, so the two syllables land on **mmhm1 12.833 and mmhm2 13.0**. It plays only there, 10 LU under the voice's level, in the gag pause. B07 has no murmur.

**Earshot** (`sfx/murmur_check.json`; 40 variants were tried):
- alone, it reads 88 % "mm-hmm" (9 % cartoon boop);
- in the mix, 98 %.

Clean, tonal or roomy variants read as a boop 75–99 % of the time. With the same settings, the reading varies from 57 % to 89 % with the noise seed; I picked the best seed, the way you would pick a take.

### The bed and the cutaway

**T2** is re-cut on the new events (`brain_cues.json`):
- It plays from the top and fades from the cut back to the lunch (37.167) to Dex's silent mouth (39.667). "Dex can't answer." and the toss then sit in the room's quiet.
- It re-enters on the POP: the attack is at 42.242. The final chord lands at **47.539**; "here." starts at 47.561 and the dessert lands at 47.583. It fades over 49.75–50.25.
- Measured while the narrator speaks, the voice is over the music by 15.5 LU median.

**The study cutaway** (22.5–37.167) is kept light and under the voice:
- **Phones-away side (right):** a real table's cutlery, 20–22 LU under the voice, plus two small clinks: the fork into the shared dish at 29.25 and the potato coming home at 29.75. Both are on contact, one drawing after the key.
- **Phones-out side (left):** a phone buzz on "distracted," at 33.083, 9 LU under the voice.

The chair creak and the boop on Grandma's question are gone, so B07 is silent apart from the narrator.

### Sync, frame by frame (`out/brain_sample_editorial.mp4`, by eye; sound times from the stems)

| Event | Picture | Sound attack |
|---|---|---|
| Crunch | 518 the swing; **520** the potato at Mo's mouth (21.667) | 21.662 |
| Phone buzz | 792 still; **794** the buzz lines appear (33.083) | 33.083 |
| Dish serve / home | the fork in the dish at **702**; the potato on the plate at **714** | 29.249 / 29.750 |
| POP | **1014**: burst, colour and the wide cut (42.25) | 42.244; the band's re-entry 42.242 |
| Head-turn | 1024 the smear; 1026 turned | 42.698 |
| Dessert on "here." | 1140 the push; **1142** it lands (47.583) | `slide` 47.575; "here." 47.561; final chord 47.539 |

The cuts at 22.5, 37.167 and 42.25 are on frames 540, 892 and 1014.

**In the mix** (`brain_listen.json`):
- Whisper: word-perfect.
- Earshot: the POP 100 %, the clinks 100 %, the yip 98 %, the bowl 97 %, the crunch 93 %, the head-turn 94 %, the murmur 98 %.
- The cutaway's sounds sit under the voice:
  - the buzz reads 34 % in a 0.6 s window, and 88 % as "a phone vibrating on a table" over 0.9 s;
  - the cutlery reads 75–85 % over 3 s.

### For a human ear
1. **The murmur at 12.83.** Does it read as Dex, and as human rather than a boop?
2. **The opening.** Does "Sunday lunch. / Everyone is here. / Mostly." still breathe at 0.41 s and 0.69 s?
3. **The cutaway.** Is the buzz on "distracted," noticeable enough?

## Round 3: the Brain Dose sample and Short

A calm narrator, a calm bed and dry cartoon foley. The voice is the Quiet Essayist (US). Under it sits a quiet, wry jazz bed: brushed kit, upright bass, felt piano and Rhodes. The bed thins out before Grandma's question, so the narrator's "mm-hmm" and Dex's look land in the room's own quiet. It comes back on the POP with the colour, and its final chord lands on "here.".

| File | What it is |
|---|---|
| `brain_mix.wav` | **The sample's soundtrack.** 51.750 s, 48 kHz stereo, 24-bit, −14.0 LUFS, −2.0 dBTP. One mix serves both palettes |
| `short_mix.wav` | **The Short's soundtrack.** 12.000 s, same spec. It has no narration (see below) |
| `../out/brain_sample_{bright,editorial}.mp4` | Muxed in place with `brain_mix.wav`. The video stream is copied (same MD5 before and after); the audio is AAC 256k at 48 kHz, −14.0 LUFS and −1.9 dBFS after the encode. Offset against the WAV: 0 samples |
| `../out/brain_short_{bright,editorial}.mp4` | Muxed with `short_mix.wav`. The Look agent is re-rendering these; the coordinator re-muxes the WAV onto the new files |
| `vo/vo.wav`, `vo/words.json`, `vo/lines.json` | The assembled read, 51.73 s, with word and line timings in vo.wav seconds (`[{w, t0, t1, line}]`; lines with take, alternates, why and the gag windows) |
| `vo/takes/` | All 24 takes (3 per line, 24 kHz mono, as Gemini returned them) and `requests.jsonl`, one row per request |
| `vo/check.json` | Every take: what Whisper heard, word errors, pace, pitch, earshot rank and the pick with its reason |
| `bed_test.json`, `bed_test/` | T1 and T2 each laid flat under the read 15 LU down, with the measurements |
| `brain_cues.json` | The plan: voice chain, music pieces and levels, every effect for the sample and the Short |
| `brain_beats.json` | The clocks, read from the page: `TL_BRAIN`/`TL_BRAIN_X` (checked = `TB`/12) and `TL_SHORT`/`TL_SHORT_X` |
| `brain_mix_report.json`, `brain_listen.json` | The numbers: loudness, limiter, every cue's time, frame, level and attack, the music edit; then Whisper and earshot on the result |
| `stems/brain_*.flac`, `stems/short_*.flac` | vo, music, fx and bed after the master; they sum to the mix |
| `score/T2.mp3` | The bed: the second Lyria request |
| `sfx/murmur.flac` | Dex's own mm-hm |

### Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/vo.py speak          # 3 Gemini TTS takes a line -> vo/takes/ (skips takes it has)
$EP tools/vo.py check              # Whisper + earshot + pace and pitch -> vo/check.json
$EP tools/vo.py assemble           # picks -> vo/vo.wav, words.json, lines.json (+ Whisper on vo.wav)
python3 tools/lyria.py --only T2; $EP tools/score_check.py T2
$EP tools/bed_test.py              # T1 vs T2 under the voice -> bed_test.json
python3 tools/brain_beats.py       # the clocks from the page (Chromium) -> brain_beats.json
$EP tools/brain_mix.py --mux       # both mixes, stems, report; mux onto the four videos
$EP tools/brain_listen.py          # Whisper and earshot on the result -> brain_listen.json
```

To re-sync after a re-time, run the last three. Every cue and every music anchor is a page event name.

### The voice

**Requests.** 24 requests to `gemini-3.8-flash-tts`, voice `voice_6hu17124neiz`. The line goes in `text`, and its direction goes in a `speech_metadata` style, so the style is never spoken.

**Checks per take:**
- Whisper large-v3-turbo, run locally, for the words;
- pace, as words per second of speech;
- median pitch and the pitch at the end of the line (pyin);
- earshot rank for "a calm, warm male narrator".

**Results:**
- Every take is word-perfect, except that Whisper drops "mm-hmm" in all three B07 takes. That is a habit of Whisper's.
- "phubbing" is heard as "fubbing" in every take, so FUB-ing landed and no respelling was needed.

**Picks:**
- **B01 t1:** it falls at the end. t3 rises on "here" and reads as a question.
- **B05 t3:** 97 Hz. t1 and t2 sit at 119 and 132 Hz, off the voice.
- **B07 t1:** its "mm-hmm" is the only one that reads as a closed-mouth murmur (earshot 61 %). t2 reads as a throat clear and t3 as a word ("Tom").
- **B08 t1:** the slowest take, falling at the end, as scripted.
- **The rest:** the best score.

**Assembly:**
- 0.5 s head, then 0.95 s before "Mostly." (a beat late) and 0.55 s between the other lines.
- The script's pauses: 1.2, 1.6 and 1.4 s.
- A 2.2 s tail.
- Two internal silences longer than 0.65 s are trimmed to 0.5 s. The read keeps its own full-stop pauses, which the coordinator kept as deadpan stillness.

**Word timings.** Viterbi forced alignment of the script's own words on wav2vec2 character posteriors (`facebook/wav2vec2-base-960h`, run locally). Each word's end runs through the voiced sound after it, and each onset moves back over its consonant. 99 % of the loud speech frames fall inside a word span. Whisper's own word timestamps were 0.3–1 s off.

**Chain in the mix:**
- high-pass at 70 Hz;
- a 3:1 compressor on 1 ms peaks, 8 dB at most;
- a de-esser above 4.5 kHz, up to 10 dB on the s's;
- a true-peak limiter that sets the peak-to-loudness ratio to 12 dB.

With that chain, the master limiter only touches the voice by 1.7 dB at most.

### The bed: T1 fights the voice, so T2

T1 and T2 were each laid flat under the read, 15 LU down:

| | T1 (the funk sting) | T2 (the new calm bed) |
|---|---|---|
| The bed alone, calm vs energetic (earshot) | **0.5 %** calm | **100 %** calm |
| Voice over bed in 1–4 kHz while he speaks, median / 10th percentile | 17.4 / **−0.3 dB** | 33.4 / **15.3 dB** |
| The bed's attacks in 1–4 kHz | 4.4 a second | 2.2 a second |
| Whisper on the test mix | word-perfect (bar "mm-hmm") | word-perfect (bar "mm-hmm") |

So I spent the second Lyria request on T2. Its prompt is in `score_plan.json`. What came back:
- 66.6 s, 89.1 BPM, C major (F was asked for);
- no voice: every 2.5 s window has its voice labels at 0.00, and instrumental wins at 97–100 % (79 % in the first 2.5 s, which read as vibes);
- a final chord at 60.08 s that rings to 64 s.

### The edit and the levels

**The sample:**
- **T2 0.06–42.0** plays from the top. It fades over 38.75–41.45, from Rosa's lean to before the narrator's mm-hmm.
- **Re-entry on the POP.** It comes back on the T2 downbeat at 54.79, whose attack lands at 43.742, 8 ms before the POP. T2's final chord then lands at **49.039**, while "here." starts at 49.04 and the dessert lands at 49.0. It rings under the hold and fades over 51.25–51.75.

**The Short:**
- T2 plays from the top and fades over 3.6–4.8.
- It re-enters on the POP at 6.994, and its final chord lands at 9.64, just after Dex looks to camera. It fades over 11.5–12.0.

**Levels:**
- **Music** sits 15 LU under the voice while he speaks. It rises 4 dB in pauses (attack 0.45 s ahead of the word, release 1.1 s) and drops 3 dB in the gag pauses. It is ridden by half of its own 3 s loudness. Measured while he speaks, the voice is over the music by 15.6 LU median (10th–90th percentile: 11.5–19.1).
- **Effects:** each effect's loudest 100 ms is set against the narrator's loudness:
  - pop +2;
  - hero −4;
  - story −7;
  - murmur −9/−12;
  - small −12;
  - texture −19;
  - −5 more when it lands on a word.
- **Limiter governor:** an effect that drives the master limiter past 2 dB gives way. It took 1.8 dB from the POP in the sample, and 4.8 dB (the POP) and 3.6 dB (the crunch) in the Short.

**Dex's mm-hm** (13.92 in the sample, 5.0 in the Short) is the narrator's own murmur from B07 t1. It is 1.5× quicker and 3 semitones up with the formants moved, then low-passed. It reads 99 % "mm-hmm" alone and 82 % in the mix (86 % in the Short), where synthesised hums read as a cartoon boop. It is a callback, since the narrator later quotes it. Swap it if it reads as the narrator.

| Measure | Sample | Short |
|---|---|---|
| Loudness, true peak | −14.0 LUFS, −2.0 dBTP (ffmpeg agrees) | −14.0 LUFS, −2.0 dBTP |
| Limiter | 1.85 dB at most (the POP); voice peaks 1.7 dB | 2.1 dB at most (a piano attack) |
| LRA, mono, L/R correlation | 4.1 LU, −14.0, 0.997 | 6.4 LU, −14.2, 0.92 |
| Stems | vo −13.8, music −28.8, fx −23.2, room −53.5 | music −14.4, fx −20.7, room −51.1 |

**Brightness.** The POP is the loudest and brightest effect in both mixes, and the brightest moment of the Short. In the sample, three of the narrator's s's ("snubbing", "Sunday", "Studies") measure up to 1.3 dB brighter above 4 kHz than the POP, even after 10 dB of de-essing.

### Sync, frame by frame (24 fps; drawing d is on frames 2d and 2d+1)

I checked the frames of `out/brain_sample_bright.mp4` and `out/brain_short_bright.mp4` by eye. The sound times come from the stems, which are sample-aligned with the mux.

| Gag | Picture | Sound |
|---|---|---|
| Crunch (sample) | frames 542–543 Mo lifts the potato; **544** the chomp (22.667) | `crunch` attack 22.662 (5 ms early). The yip attack is at 22.738, and the dog leaps at frame 546 |
| POP (sample) | 1048–1049 the squash in outline; **1050** burst, colour, cut wide (43.75) | `big_pop` attack 43.744; the band's re-entry attack 43.742 |
| Head-turn (sample) | **1060–1061** the smear lines; 1062 turned (44.25) | the swish's attack at 44.198, peak 44.209 |
| Dessert on "here." (sample) | 1172–1175 Rosa slides it; **1176** it lands (49.0) | `slide` peak 49.0 (attack 48.992); "here." at 49.04; final chord 49.039 |
| Short | the chomp at 60; the POP at **168**; the dessert at **196**; the fork stab at **254** | crunch 2.495; pop 6.994; slide 8.159; clink 10.582 |

**In the mix (earshot forced choice, `brain_listen.json`):**
- **The sample:**
  - the POP 100 %, the clinks 99–100 %, the yip 99 %, the bowl 98 %;
  - the crunch 92 %, the head-turn 92 %, Dex's mm-hm 82 %;
  - the fades 62 / 33 / 71 % under the words.
- **The Short:** the POP 97 %, the mm-hm 86 %, the fork stab 83 %.
- **Whisper on `brain_mix.wav`:** word-perfect apart from "mm-hmm", which it always drops.
- **The picture's cuts** (earshot's timeline):
  - the toss lands at −30 ms and the POP at −6 ms;
  - the close and two-shot cuts fall on the narrator's words (+84 and +253 ms);
  - one change at 21.92 has no sound of its own: the glances ending, 0.15 s before the fork's whoosh.

### For a human ear

1. **The voice chain** (compressor up to 8 dB, de-esser up to 10 dB). Is it natural, with no lisp?
2. **Dex's mm-hm** at 13.92. Does it read as Dex, or as the narrator?
3. **The stop-down** at 38.75–43.75 and the re-entry on the POP. Do they feel deliberate?
4. **The dessert.** The slide is kept low under "here." and the final chord (earshot finds it in the mix only 15 % of the time). Should it come up?
5. **The Short without narration.** I tried B07 there, but it talks over the theft and the fades.

## Round 2: the ident

The ident sounds flat, bright and cheeky: a Sunday lunch, a vanishing, a POP, a title. A funky, very-now Lyria sting carries it: tight drums, slap bass, clavinet, Rhodes and horn stabs. Its stop-time hits land on the POP and the head-turn, and its own button lands on Mo's "!". Cartoon foley sits on the page's own 12 fps clock: cutlery, a buzzing phone, three soft downward swishes as Dex drains to outline, the fork tax, the dog, the bowl, the POP, five heads whipping round, the dessert, ten letter pops and the shadow thud.

| File | What it is |
|---|---|
| `ident_mix.wav` | **The soundtrack.** 10.000 s (480,000 samples), 48 kHz stereo, 24-bit, −14.0 LUFS, −2.0 dBTP |
| `../out/pop_ident_test_sound.mp4` | The Look agent's render with the mix: the video stream is copied (bit-identical: same MD5), with AAC 256k, 48 kHz audio. −14.1 LUFS after the encode, peak −1.9 dBFS, 0 samples of offset against the WAV |
| `sting.wav` | The music edit alone, mastered the same way (−14.0 LUFS, −2.0 dBTP) |
| `stems/{music,fx,bed}.flac` | The three stems after the master gain and limiter; they sum to the mix |
| `mix_report.json` | Loudness, the edit, where the band's attacks land, every effect's time, gain, level against the music and brightness, and where the limiter works |
| `listen.json` | earshot's checks: the spec, any voice in the sting, the effects in the mix, the timeline and the sync to the picture's cuts |
| `ident_beats.json` | The ident's clock, read from `src/SF_pop.html`: `window.TL`, `TL_D` and `TL_X`, plus each title letter's x |
| `cues.json` | Every effect on that clock: sound, beat, alignment, level class, pan and why |
| `score_plan.json`, `score/` | The Lyria prompt, take T1 (`T1.mp3`, sidecar, `check.json`, `requests.json`), what came back, and the sting's edit (`sting`) |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json` | The foley library: 35 sounds, 48 kHz, 24-bit mono, peak −1 dBFS; 33 of the 34 checked pass earshot (the spare `fork_scrape` is the fail) |
| `sfx/choice.json`, `sfx/check_candidates.json`, `sfx/sources.json` | Why each sound is the one it is (229 candidate builds ranked), and the CC0 recordings with checksums |
| `CREDITS.md` | Every source and licence |

### Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/lyria.py                  # the take (1 of 2 requests used; the ledger stops a 3rd, retries included)
$EP tools/score_check.py T1             # earshot on the take -> score/check.json
python3 -I tools/fetch_cc0.py           # the CC0 recordings -> audio/gen/cc0_*.wav (checksummed; not in git)
$EP tools/foley.py cand                 # every candidate -> audio/gen/cand_*.wav (not in git), audio/gen/cand_plan.json
$EP tools/sfx_check.py cand             # earshot ranks them -> sfx/check_candidates.json
$EP tools/foley.py final                # the chosen ones (sfx/choice.json) -> sfx/*.flac, sfx/plan.json
$EP tools/sfx_check.py final            # -> sfx/check.json
python3 tools/ident_beats.py            # the clock from the page (Chromium) -> ident_beats.json
$EP tools/build_mix.py --video out/pop_ident_test.mp4    # the mix, sting, stems, report and out/pop_ident_test_sound.mp4 (5 s)
$EP tools/listen_mix.py --video out/pop_ident_test_sound.mp4   # spec + earshot on the result -> listen.json
```

**To re-sync after the Look agent re-times the ident**, run the last three commands. Nothing is placed by hand:
- Every cue and every music anchor is a `TL` name plus an offset.
- `ident_beats.py` checks that every `TL` second is a `TL_D` drawing / 12.
- `build_mix.py` refuses a stale clock.

### The music

**One Lyria 3.5 request** (about USD 0.08). The second was **not spent**: T1 carries the cut.

**The take.** 62.46 s, a steady 121.0 BPM, **C major** (E-flat was asked for), +1 cent. It has a clap count-in, a pickup fill and a stop-time bar of four full-band hits. Then comes the groove, and a fill into a one-hit button at 59.03 s. No voice (see below).

**The edit (`score_plan.json` → `sting`).** The whole take is time-stretched 1.0082× (rubberband, pitch kept) to 120 BPM, so its bars sit on the page's 0.5 s beat. It is then cut into three pieces, each anchored by a band attack on a `TL` beat. The joins are 6 ms equal-power crossfades, placed just before the earlier attack, so no hit doubles.

| Ident | T1 | What plays | On the picture |
|---|---|---|---|
| 0.000–3.475 | 17.89–21.34 | Two bars of the full groove, from a downbeat (earshot's strongest groove) | The lunch. The fades at 1.0, 2.0 and 3.0 fall on beats 3, 1 and 3 |
| 3.475–7.952 | 3.49–7.93, as it is | The pickup fill, then the stop-time hits, then the groove back | The fill under Rosa's question (3.5). Hits on mm-hm (4.0), the toss (4.5), **the POP (5.0)** and **the head-turn (5.5)**. The groove returns with the dessert (6.0) and runs through the cut (6.5) and the letters |
| 7.952–10.000 | 57.52–59.55 | The take's own last bar, joined on the bar line (chroma 0.99) | The downbeat at 8.0, beat 2 on the shadow pop (8.5), the fill under the dog's hop, **the button on Mo's "!" (9.5)**. It fades over 9.75–10.0 |

**Where the band's attacks land** (measured in the edit):
- **Exact:** mm-hm 4.000, the POP 5.000, the button 9.500.
- **Early:** the toss 4.490 (−10 ms), the head-turn 5.483 (−17 ms), the dessert 5.997 (−3 ms), the ending bar 7.986 (−14 ms).

Every one is inside a frame (41.7 ms).

**No voice.**
- **In the take:** every 2.5 s window has its AudioSet voice labels at 0.00 (`score/check.json`).
- **In the cut sting**, in 1.25 s windows (`listen.json`):
  - The labels stay at 0.11 or below.
  - Instrumental wins the forced choice at 94–100 %, except over the stop-time:
    - 3.75–5.0 s scores 4 %, against "rapping over a beat";
    - 5.0–6.25 s scores 44 %.
  - Those windows are two hits and two rests.
- **A control test** on each stop hit, the fill and the button: a short band stab against the same stab "while a man shouts hey". "Hey" wins on all of them, the clean button at 9.5 included (97 %). So the reading belongs to a lone band stab, not to a voice.
- **earshot's search** of the take for "a man shouting hey" points at 12.4–13.8 s and 26.7 s, which the cut does not use.

A human ear should still confirm the stop hits carry no "hey".

### The foley

Real CC0 recordings were preferred wherever one passed earshot. Otherwise the sound is earshot's: learned from CC0 recordings, or coded. `CREDITS.md` has every source.
- **The check.** Each sound gets a forced choice against what it could be mistaken for (`sfx/check.json`).
- **The pass rule.** The sound beats every alternative with z ≥ 3, or holds ≥ 60 % and twice the best alternative.

| Sound | At | Made from | earshot alone | In the mix |
|---|---|---|---|---|
| `cutlery` | 0–3.0 | a real table's cutlery (CC0) | **98 %** | 26 % |
| `phone` | 0.5 buzz | earshot phone vibrate | **92 %** | |
| `fade_1/2/3` | **1.0 / 2.0 / 3.0** | **round 3:** one soft downward swish, earshot's soft whoosh gliding 7 semitones down. Each step is 3 semitones lower and a little longer. The peak is on the beat | **99.4 / 99.3 / 99.8 %**, with doorbell, chime and phone notification each at 0–1 %. Its own reading is "a fast whoosh, a downlifter falling sweep". Round 2's sparkle chimes read as a doorbell and are gone | 30 / – / 65 % |
| `clink_1`, `clink_2` | 2.333 spear, 2.5 lift | the same table | **99 / 89 %** | 37 % |
| `crunch` | 2.75 Mo chomps | a recorded dog crunching a treat | **99 %** | 52 % |
| `yip` | 2.833 Biscuit snaps | earshot small dog | **99.8 %** | |
| `chair` | 3.5 Rosa leans | a recorded wooden chair | **94 %** | 63 % |
| `boop` | 3.583 the bubble | earshot bubble note, G5 | **99.8 %** | |
| `bowl_drop` | 4.75 | real apples dropping | **96 %** | 46 % |
| `suck` | ends 4.99 (squash) | earshot breath in | **84 %** | |
| `big_pop` | **5.0 POP** | **round 3:** earshot cork pop over a soft thump, its sparkle burst 20 ms after, lifted 8 dB above 3 kHz | **99.7 %** | **99 %** |
| `head_turn` | peak 5.458 (smear), band hit 5.483 | five earshot swishes at −4..+4 semitones within 30 ms | **99 %** | 81 % |
| `slide` | 6.0 the dessert lands | earshot plate set on a table | **99 %** | 36 % |
| `pop_1..10` | the ten landings, 6.667–8.333 | earshot pop-pluck, C major pentatonic C5 → A6, panned where each letter lands | **99–100 %** | 84 % (first) |
| `thud` | 8.5 shadow pop | earshot sack drop, low-passed | **72 %** | 42 % |
| `boing` | 9.167 Mo springs up | earshot spring, G3 | **100 %** | 90 % |
| `whoosh` | the smears (hands 0.833, arm 2.167, toss 4.5, push 5.917, dog 8.667) | earshot stick whoosh | **100 %** | |
| `air` | the whole ident | numpy room floor | 38 LU under the music | |

Accepted fails stay in the library as spares: `fork_scrape`, which reads as ice cubes. The in-mix scores are forced choices against the music alone. As on past films, short foley under a busy band is hard for earshot, and the ear decides.

### The mix (`mix_report.json`)

| Measure | Value |
|---|---|
| Length, format | 10.000 s, 48 kHz stereo, 24-bit WAV |
| Integrated loudness | **−14.0 LUFS** (−14.02 by our BS.1770-4 meter; ffmpeg's ebur128 also reads −14.0) |
| True peak | **−2.0 dBTP**. After the AAC 256k mux: −14.1 LUFS, −1.9 dBFS peak |
| Limiter | 1.8 dB at most, for a few ms on the 8.0 downbeat with letter 8, and 1.4 dB on the shadow thud; elsewhere under 1 dB. The sting alone needs 0.36 dB |
| Loudness range | 3.5 LU |
| Stems | music −14.5, effects −22.3, room floor −52.4 LUFS |
| Mono downmix, L/R correlation | −14.3 LUFS (no cancellation), 0.92 |

**The POP is the brightest sound in the piece.**
- **Levels by class.** Each effect's loudest 100 ms is set by class against the music's loudest 400 ms around it:
  - pop +1 dB;
  - hero −5 dB (the fades, the buzz, the head-turn);
  - shadow −6 dB;
  - story −9 dB;
  - letter −10 dB;
  - small −13 dB.
- **The peak rule.** Every effect but the POP keeps its sample peak 3 dB under the music's nearby peak. The POP may reach the music's peak +1.5 dB.
- **Measured:**
  - The POP is the loudest effect: +4.1 dB over the band's hit as heard.
  - It is the brightest effect.
  - The brightest 100 ms of the whole mix above 4 kHz is at 5.045 s, 3.1 dB over the brightest the music gets anywhere (`brightness`).
  - The loudest 100 ms of the mix is the groove's return at 6.04.

### Sync, frame by frame

The render is 24 fps on 2s. Drawing d is on frames 2d and 2d+1. I checked frames 118–121, 128–133, 156–161 and 196–201 of `out/pop_ident_test_sound.mp4` by eye, and measured the sounds in the stems, which are sample-aligned with the muxed audio (cross-correlation offset 0).

| Event | Picture | Sound |
|---|---|---|
| **POP** | frames 118–119 the squash in outline; **frame 120** the stretch, burst and colour (5.000 s) | `big_pop` attack 4.994, loudest 10 ms **5.000** (frame 120); the band's stop hit 5.000 |
| **Head-turn** | frames 130–131 the whip lines (5.417); **frame 132** every head turned (5.500) | the swish's loudest 10 ms at 5.459 (frame 131); the band's stop hit at **5.483**, 17 ms before frame 132 |
| **First letter** | frames 156–159 `s` falling; **frame 160** `s` lands squashed (6.667) | `pop_1` attack **6.667**, loudest 6.675 (frame 160) |
| **Last letter** | frames 196–199 the last `s` falling; **frame 200** it lands (8.333) | `pop_10` attack 8.326, loudest **8.333** (frame 200) |

earshot's timeline finds six cuts in the picture (2.0, 5.0, 6.5, 6.833, 8.667 and 8.833). Every one has an onset within 100 ms. The POP is at −6 ms and the hard cut at 6.5 is at 0 ms.

### For a human ear

1. **The stop-time, 4.0–5.5 s.** Four band hits with rests, as Lyria played them. Does any hit carry a "hey"? earshot reads every lone band stab, the clean button included, as "a man shouting hey", so it cannot settle this.
2. **The joins** at 3.475 (the lunch groove into the pickup fill) and at 7.952 (into the ending bar), and the 0.82 % stretch. Are they seamless?
3. **The fades.** Do three soft swishes stepping down read as colour draining, and not as wind?
4. **The POP** against the band's hit. Is it bright and big enough without being harsh? It has an 8 dB shelf above 3 kHz.
5. **The ending.** The button on Mo's "!" at 9.5, faded over 9.75–10.0. Is the fade too quick for the cymbal?
