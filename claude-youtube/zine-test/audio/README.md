# Sound: Zine Test ident

The ident sounds like a 1980s photocopied punk zine being made on a desk while a cassette of a basement hardcore band plays: an original Lyria sting cut hard to the picture, with paper, scissors, tape, stamps, markers, a typewriter, a copier and a tape deck on the ident's own 12 fps cuts.

| File | What it is |
|---|---|
| `ident_mix.wav` | **The soundtrack.** 10.000 s, 48 kHz stereo, 24-bit, −14.0 LUFS, −2.0 dBTP |
| `sting.wav` | The music edit alone, mastered the same way |
| `stems/{music,fx,bed}.flac` | The three stems after the master gain and limiter: they sum to the mix |
| `mix_report.json` | Loudness, the edit, every effect's time, gain and level against the band |
| `listen.json` | earshot on the sting (any voice?), the hero effects in the mix, and the timeline with sync to the video's cuts |
| `score_plan.json`, `score/` | The Lyria prompt and take T1 (`T1.mp3`, its sidecar, `check.json`, `requests.json`), and the `sting` edit plan |
| `cues.json` | Every effect on the ident clock: sound, segment and local time, alignment, level class, pan, why |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json`, `sfx/recipes/` | The foley library (48 kHz, 24-bit, peak −1 dBFS), its sources, earshot's verdict on each, and two layered earshot recipes |
| `CREDITS.md` | Every source and licence |

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/lyria.py              # the take (1 of 2 requests used; the ledger stops a third)
$EP tools/score_check.py T1         # earshot on the take: voice in any 2.5 s window? tempo, best windows -> score/check.json
$EP tools/foley.py [names]          # the foley -> sfx/*.flac, sfx/plan.json (no listening model; about a minute)
$EP tools/sfx_check.py [names]      # earshot on each sound -> sfx/check.json (about 3 minutes)
uv run tools/build_mix.py --video out/zine_ident_test.mp4   # the mix (about 20 s), and a preview mux at out/sound/
$EP tools/listen_mix.py --video out/zine_ident_test.mp4     # earshot on the result -> listen.json
```

`build_mix.py` needs `pyloudnorm`, which the earshot venv lacks, so it runs with `uv run`.

**Synced from data, not by hand.** `build_mix.py` reads the page's `IDENT` table from `src/SF_zine.html`, so every time in `cues.json` and in the sting plan is a segment of the ident plus a local time (the page's own entrance times: `["object", 0.6]` is when "exhibit 07" is slapped down). If the Look agent re-times a cut, rebuild and the music edit and the effects follow it. Times checked against `out/zine_ident_test.mp4`: black 0–0.167, title, white 3.25, object 3.333, black 6.25–6.417, colour, black 8.5–8.583, colour, end card 9.333, black 9.833–10.0.

## The music

**One Lyria 3.5 request** (about USD 0.08), asked for an instrumental 1980s hardcore punk take recorded to a cheap four-track: d-beat drums at about 190 BPM, buzzing distorted power chords, an overdriven bass, tape hiss and wow, and no voice. T1 came back as 75.9 s at about 182 BPM:
- tape hiss and a stick count-in to 4.1 s, then a feedback swell;
- the band crashing in at 4.76 s;
- riffs throughout, with a drum breakdown at 31.5–36 s;
- the last chord ringing at 70.74 s, a choke, and a final stab at 72.14 s.

No second request was needed.

**No voice.** `score/check.json` checks every 2.5 s window of the take two ways: AudioSet's voice labels (Singing, Speech, Shout and others) and a forced choice against "punk with a man shouting vocals". The voice labels stay at 0.00–0.08, and instrumental wins 96–100 % of the choice everywhere except the hissy intro (not used). On the cut sting in 1.25 s windows (`listen.json`), instrumental wins 99–100 % everywhere. AudioSet reads "Speech" at 0.14–0.17 for one second, at 2.25–3.25 s (T1 6.8–7.8 s), but the forced choice "a man shouting or singing" scores 0 % in every 0.25 s step there. Demucs (`htdemucs`, two stems, on T1 4.5–44.5 s) settles it. Its vocal stem sits **29–34 dB under** the accompaniment in every half second the sting uses, and never comes within 14 dB anywhere in those 40 s. (In I Told One Person, real voice-like passages were 2–14 dB under.) It is a guitar formant, not a voice.

**The edit (the sting), on the picture:**

| Ident time | What plays | Why |
|---|---|---|
| 0.000–0.167 | The feedback swell before the crash, **spun up from a standstill** (tape start), under the deck's play key | the black first frames: someone presses play |
| 0.167 | **The crash** (T1 4.76) on the first picture | the band comes in with the page |
| 0.167–5.85 | T1 4.76–10.44, untouched | title, the copier flash, the object |
| 5.85–6.25 | **A tape stop**: the speed falls to zero over 0.4 s | the object's last beat, stopping into the black flash |
| 6.25–6.417 | Silence in the music: the stop key and a hard burst of radio static | the first black flash gets its hit |
| 6.417 | **The band slams back in** on a downbeat crash (T1 41.71) | the teal block is torn and slapped in |
| 8.5 | **The last chord** (T1 70.74) on the second black flash, trimmed inside its ring | the chord carries the flash into the last colour frames |
| 9.333 | **The final stab** (T1 72.14) on the end card | 'test transmission' is stamped |
| 9.833 | **A hard cut** to silence (8 ms fade) with the cut to black; the deck's stop key | the ending is cut short, not faded |

## The foley

All made in code: earshot's learned designs (each fitted to one CC0 recording), its coded designs, two earshot recipes, and numpy synthesis (`tools/foley.py`). Where earshot's coded design and a learned recording competed, the one earshot heard as the thing won (`sfx/check.json`):

| Sound | Made from | earshot (forced choice against its likely confusions) |
|---|---|---|
| `copier_pass` (2.2 s) | the copy key; a vacuum cleaner 9 semitones down and low-passed, as the motor; numpy light-bar sweep, stepper whine and lamp buzz; a page sliding out. Five builds tried | **98 %** "a photocopier printing a copy"; the first build read as an electric drill (90 %) |
| `lid_slam` | a microwave door's plastic-and-metal latch (CC0), 4 semitones lower, for the Concepts agent | **96 %**, z +3.6 against a car or wooden door or a book. Three layered builds read as a wooden door (80–85 %) |
| `paper_slide_1/2` | a page turned (CC0) | accepted fail: it reads as a page turning or paper rustling, which is paper. earshot's designed slide read as a cloth swipe |
| `scissors_snip_1..3`, `scissors_cut` | strokes of a recorded pair of scissors (CC0) | `scissors_cut` 100 %, `snip_1` 82 %. Single strokes 2 and 3 read as a camera shutter (accepted). earshot's coded snip read the same |
| `paper_tear_1/2` | a torn sheet (CC0) | accepted fail: strong on "paper being torn" (z +4.4) but the forced choice says fabric tearing (69–74 %). High-passing did not change it |
| `tape_rip_1/2` | sticky tape pulled off the roll (CC0), its loudest 0.7 s | **97–98 %** |
| `stamp_1/2`, `stamp_3` | earshot's rubber stamp; a stapler 5 semitones down as a self-inking stamp's clack | 72 %, 84 % (against a kick drum), 96 %. A thump layered under it read as a kick drum |
| `marker_1..3` | the squeakiest windows of a recorded whiteboard marker (CC0) | accepted fail: z +3.1 on its own words, but "a balloon squeak" wins (87–99 %). That is what a marker squeak is acoustically |
| `type_key_1..4`, `type_run_s/m/l` | a recorded typewriter's strikes (CC0), 9–18 a second | **100 %** |
| `type_return` | a small bell (CC0), then earshot's carriage-return recipe (ratchet, slide, stop) | **99.6 %** |
| `cassette_play`, `cassette_stop` | push-button clunks (earshot recipe; the press of a switch, 7 semitones down) | 98 %, 100 % |
| `tape_stop`, `tape_start` | the sting itself, slowed to a halt and spun up (the same curves the mix applies to the music) | accepted fail: read as a record scratch or a power-down, the same gesture. 24 curve/length variants all read that way |
| `crackle_bed` | earshot's vinyl crackle, two seeds as left and right, 12 s seamless | **99.5 %** |
| `static_1..3` | numpy radio static: band-limited noise in 6–25 ms grains, crackle impulses, a wandering heterodyne whistle, soft clip | **98–100 %** "a burst of radio static" |

## The mix (`mix_report.json`)

| Measure | Value |
|---|---|
| Length, format | 10.000 s (480,000 samples), 48 kHz stereo, 24-bit WAV |
| Integrated loudness | **−14.0 LUFS** (−14.01) |
| True peak | **−2.0 dBTP** (sample peak −2.0 dBFS); the limiter does at most 1.95 dB. After an AAC 256k encode (the preview mux): −14.1 LUFS, −1.9 dBTP |
| Loudness range | 1.4 LU (ffmpeg ebur128; pyloudnorm says 2.8) |
| Mono downmix, L/R correlation | −14.3 LUFS (no cancellation), 0.90 |
| Sting alone (`sting.wav`) | −14.0 LUFS, −2.0 dBTP |

- **The levels.** Each effect's loudest 100 ms is set against the band's loudest 400 ms around it:
  - heroes (stamps, the lid slam, the tear, the static) at −2 dB;
  - story sounds at −6 dB;
  - small ones at −10 dB;
  - the typing at −13 dB.
- **Never louder than the band.** Each effect's sample peak is capped 1 dB under the band's peak within 0.5 s. A governor on the effects' sum holds that rule where effects overlap (it took off at most 2.5 dB, at the colour reveal). In `mix_report.json` every effect's peak sits 0.6–14.5 dB under the band's.
- **Ducking.** The band dips 2–3 dB for 60 ms under the stamps, the lid slam and the tear, so they punch through without being raised.
- **The crackle bed** sits 24 LU under the band. You hear it only in the black flash at 6.25 s, where the band stops, and after the final cut.
- **Panning.** Effects are panned by where their piece is on screen, at most ±0.3.
- **The black flash at 6.25 s.** It has its own hit: the deck's stop key and a hard burst of static at the band's level, jumping 8 dB out of the tape stop.

**earshot on the mix** (`listen.json`):
- **The cuts.** It finds 17 picture changes in `out/zine_ident_test.mp4` (cuts and 12 fps entrances). 65 % have an onset within one frame (chance 49 %), and 82 % within 100 ms; the median offset is 7 ms. Every main cut lands its hit within 5 ms:
  - 0.167 (the crash);
  - 3.25 (the lid slam);
  - 6.25 (the stop key and static, 9 dB over the bed);
  - 6.417 (the band back in);
  - 8.5 (the last chord);
  - 9.333 (the stab and stamp).
- **The hero effects over the band.** Each was heard in its own 0.5 s window as a forced choice against the band alone:
  - the copier 83 %, the static 60 %, the stop key 54 %, the lid slam 40 %;
  - the stamps, the tape, the tear and the typing 0–7 %.

  As in past films, earshot does not pick short foley out of a wall of distorted guitars. Here those sounds sit only 1–3 dB under the band's peaks, by design. The ear decides.

## For a human ear

1. **The tape stop and the slam back in** (5.85–6.42 s). Does the stop read as a cassette dying, and does the colour reveal hit as hard as the first crash?
2. **The final edit** (8.5–9.83 s): the last chord trimmed inside its ring, then the stab on the end card cut dead at 9.833. Listen for the join at 8.95 s.
3. **Busy stretches.** The title (0.17–3.3 s) and the object (3.3–5.9 s) each carry six or seven effects over the band. Are they too busy? Tape, stamps and the lid are the ones to keep if it is thinned.
4. **The marker squeaks** (earshot calls them balloon squeaks) and **the tear** (earshot calls it fabric). Do they read as marker and paper with the picture?
5. **The copier** (2.6–4.1 s) under the white flash: does it read as a copier, or just as a machine?
