# Sound: Pop Test ident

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

## Build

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

## The music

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

## The foley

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

## The mix (`mix_report.json`)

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

## Sync, frame by frame

The render is 24 fps on 2s. Drawing d is on frames 2d and 2d+1. I checked frames 118–121, 128–133, 156–161 and 196–201 of `out/pop_ident_test_sound.mp4` by eye, and measured the sounds in the stems, which are sample-aligned with the muxed audio (cross-correlation offset 0).

| Event | Picture | Sound |
|---|---|---|
| **POP** | frames 118–119 the squash in outline; **frame 120** the stretch, burst and colour (5.000 s) | `big_pop` attack 4.994, loudest 10 ms **5.000** (frame 120); the band's stop hit 5.000 |
| **Head-turn** | frames 130–131 the whip lines (5.417); **frame 132** every head turned (5.500) | the swish's loudest 10 ms at 5.459 (frame 131); the band's stop hit at **5.483**, 17 ms before frame 132 |
| **First letter** | frames 156–159 `s` falling; **frame 160** `s` lands squashed (6.667) | `pop_1` attack **6.667**, loudest 6.675 (frame 160) |
| **Last letter** | frames 196–199 the last `s` falling; **frame 200** it lands (8.333) | `pop_10` attack 8.326, loudest **8.333** (frame 200) |

earshot's timeline finds six cuts in the picture (2.0, 5.0, 6.5, 6.833, 8.667 and 8.833). Every one has an onset within 100 ms. The POP is at −6 ms and the hard cut at 6.5 is at 0 ms.

## For a human ear

1. **The stop-time, 4.0–5.5 s.** Four band hits with rests, as Lyria played them. Does any hit carry a "hey"? earshot reads every lone band stab, the clean button included, as "a man shouting hey", so it cannot settle this.
2. **The joins** at 3.475 (the lunch groove into the pickup fill) and at 7.952 (into the ending bar), and the 0.82 % stretch. Are they seamless?
3. **The fades.** Do three soft swishes stepping down read as colour draining, and not as wind?
4. **The POP** against the band's hit. Is it bright and big enough without being harsh? It has an 8 dB shelf above 3 kHz.
5. **The ending.** The button on Mo's "!" at 9.5, faded over 9.75–10.0. Is the fade too quick for the cymbal?
