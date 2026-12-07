# Sound: POV: Someone Says Just Say a Few Words

The soundtrack has three parts, mixed for YouTube:

- **The voice:** the author's narration, `out/vo/narration.wav` (206.98 s), used whole.
- **The music:** a score composed in code, all in E-flat major. It moves from a warm Afro-pop wedding groove to a comic C-minor walk to the mic, then a cheeky set of mistakes, a long-winded waltz for the life story, a steady and sincere rescue plan and a gentle demo speech. The groove comes home at the end, on its own chord. It has five stop-downs where the jokes land. The plan and credits are in `audio/score/SCORE.md`. No Lyria and no paid request.
- **The effects:** the series library plus 15 new ones, led by the running gag: THE CLOCK swinging in on its cable (`clock_card`), ticking while it runs (the `clock_tick` bed) and whirring down to 0:00 (`clock_whir`).

The video runs 214.98 s; the last 8 s are an end screen with music only. Every sound is placed from data, never by hand: the Engine's `out/cuesheet.json` (141 cues, 8 beds, 5 silences) names it on the narration clock, and `audio/sound_map.json` says what plays and where it lands against the picture (`out/preview1.mp4`).

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
$EP -I tools/score_build.py            # compose (tools/score_compose.py, its checks), render, master -> out/score.wav, out/score_stems/
$EP -I tools/synth_sfx.py --fewwords   # this video's new effects -> audio/sfx/*.flac, merged into audio/sfx/plan.json (--only a,b)
python3 tools/sfx_check.py [names]     # earshot on each effect -> audio/sfx/check.json (merged when names are given)
python3 tools/cues_draft.py            # audio/cues_draft.json, the draft from design/SEQUENCES.md (only used if out/cuesheet.json is missing)
uv run tools/build_mix.py --no-music   # -> out/mix_nomusic.wav, out/mix_nomusic_report.json
uv run tools/build_mix.py              # -> out/mix.wav, out/mix_stems/{voice,music,fx}.flac, out/mix_report.json
python3 tools/listen_mix.py            # earshot on the chapters, the busiest windows, the tick bed and the key effects -> out/mix_listen.json
ffmpeg -i out/preview1.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart out/preview1_mix.mp4
```

- **`build_mix.py`** needs `pyloudnorm`, which the earshot venv lacks, so run it with `uv run`. It reads the Engine's `out/cuesheet.json`, or `audio/cues_draft.json` until that exists (`--sheet PATH` forces either). A name the sound map does not know prints as `MISSING`.
- **New in `build_mix.py`:** an effect bed's `xf_s` sets its loop crossfade. The tick bed loops a 4.0 s take of eight ticks with a 5 ms crossfade, so the ticks stay 0.5 s apart across the seam. `right_offset: 0` plays the same take on both sides. A bed's `variants` swap its file by the nearest word (`if_word`), as a cue's do: the last tick run, "Back to the wedding", plays `clock_whir`.
- **Memory and the shared machine:** do not run a mix, a render and an earshot batch at the same time (15 GB of RAM, no swap). Other teams render here too, so listen only when `pgrep -f chromium` and `pgrep -f "ffmpeg.*export"` find nothing.

## The mix (measured on `out/mix.wav`, from `out/mix_report.json`)

| Measure | Target | Result |
|---|---|---|
| Loudness | −14 LUFS | −14.0 LUFS integrated, LRA 3.8 LU |
| True peak | limiter at −2.0 dBTP | −2.0 dBTP, sample peak −2.0 dBFS |
| Music under the voice | about 15 dB under, ducked | median 17.3 dB under in speech (p95 14.3); the end screen −17.5 LUFS |
| Music under the voice, by the sheet | no `S.duck`; silences on the score's stops | the sheet has no ducks; its five silences snap to the score's stop-downs (within 0.01 s) |
| Story effects | 12–15 dB under, as heard | median 13.1 dB under (9.5 to 17.4, n 52) |
| Impacts | about 9 dB under, as heard | median 9.4 dB under (6.7 to 12.8, n 10: the stamps, the loud claps, the trap) |
| Pops, whooshes, wipes | 20 dB or more under | median 25.0 dB under (19.4 to 27.7, n 75) |
| Mono | mono-safe | fold −0.05 dB, mono downmix −14.02 LUFS, L/R correlation 0.98 (the voice is centred; the lowest 400 ms is the final chord's room tail at −36 dBFS) |
| On the picture | ≤ −1.5 dBTP after AAC | `out/preview1_mix.mp4` (video copied, AAC 320 kbps, faststart): −14.0 LUFS, −1.9 dBTP |

**The effects-only mix** (`out/mix_nomusic.wav`) is mastered the same way: −14.0 LUFS, −2.0 dBTP.

**The music:**
- It plays whole, from 0 s to the last frame. It is ducked under the voice to at most 15 dB under its 3 s loudness, with a 3 dB presence dip at 2.5 kHz, and it rises 3 dB in the pauses.
- It steps back 5 dB under "Everyone claps, why is clapping so loud?", because the score's shaker and congas read as part of the applause. The giant hands clap from "why" (29.74 s), so that clap is the loud one.
- It comes up 3.5 dB on the end screen.
- The cue sheet's silences snap onto the score's own five stop-downs.

**How it is heard** (`tools/listen_mix.py`, on the Engine's sheet):
- Every chapter reads as "a person talking over soft background music", 91–99 %, and so do the three busiest 8 s windows (96–99 %).
- The end screen reads as "warm, gentle music ending on a final chord", 98 %.
- Heard clearly over the voice: the mic feedback (99.5 %), the door shut (99.5 %), the trap snap (98 %), the tumbleweed (97 %), the shop bell (97 %), the stamps (86–99 % but one), the clock's entrance at 2:30, "Quick pause.", "pause the clock" and 0:00 (82–100 %), the first laugh (99 %), the clock's soft bell (80 %), the heart (72 %), the photocopier and the splash (67 %).
- Quiet under the voice, as meant: the soft chairs, the later claps, the tick bed under the score's own tick-tock (3–35 %), the clock's first two entrances (6 %, 19 %: the score's hit on 3:00 covers them), the stamp at 177 s (25 %).
- "Silence." (the first stop-down, 49–54 s) splits 48/44 % between "talking over soft music" and "loud effects drowning out a voice" only because the music is out there. Asked fairly, it is "a person talking clearly, with quiet sound effects behind the voice", 100 % (z +3.5).

## The effects new for this video

Made by `tools/synth_sfx.py --fewwords`. Each was ranked against its rivals and checked with earshot (`audio/sfx/check.json`). All 15 pass: the description beats every alternative with z ≥ 3, or holds at least 60 % and twice the best alternative.

| Name | What it is | Heard as (forced choice, z) |
|---|---|---|
| `clock_card` | THE CLOCK swinging in on its cable: a low whoosh, a chain rattle, a clunk with a bell ting (E-flat7, B-flat6), a creak, two tuned wooden ticks. Placed at one fixed level as heard, 11 dB under the voice, every time. | "a heavy sign swinging down on a chain and clanking to a stop" 79 % (z +1.8) |
| `clock_tick_loop` | the tick bed: One Too Many's tick and tock, 0.5 s apart, a seamless 4 s loop | "a clock ticking" 86 % (z +1.8) |
| `clock_bell` | the soft bell at 0:00: one small bell on E-flat6 | "a bell ding" 68 % |
| `mic_feedback` | a mic bump, then a howl rising on E-flat7 | "microphone feedback squeal" 99 % (z +4.2) |
| `chair_scrape` | One Too Many's chair2, 2 semitones lower | "a chair scraping on a wooden floor" >99 % (z +3.7) |
| `clap_crowd` | about 90 single claps over a small audience | "a crowd applauding" 95 % (z +3.3) |
| `clap_loud` | the same, brighter, with four close claps | "a crowd applauding" 89 %; "loud applause in a big hall" 96 % |
| `crowd_laugh` | One Too Many's laugh_room2 | "a group of people laughing" 99 % (z +4.6) |
| `cheer` | earshot crowd/cheer | "a crowd cheering and whooping" 53 % vs 30 % (z +3.6) |
| `door_shut` | earshot door/shut: a swing and a latch | "a door swinging shut with a latch click" 80 % (z +3.0) |
| `splash` | earshot splash/plunge and two small bubbles | "a phone dropped into a sink of water" 99 % (z +3.8) |
| `photocopier` | earshot's paper shredder, 2.4 s | "a photocopier making copies" 61 % (z +4.1) |
| `heart_pound` | One Too Many's beat, five times at 103 a minute | "a heart pounding" 100 % (z +3.9) |
| `clock_whir` | the clock whirring from 1:00 to 0:00 in 1.36 s: One Too Many's tick and tock, easing out from 90 ms apart to a stop | "a roulette wheel clicking, slowing to a stop" 97 % (z +4.1) |
| `trap_snap` | the trap's cage door: earshot lock/latch over the library's thud | "a trap snapping shut" 99 % (z +3.2) |

**The variants that lost:**
- **The tick:** tuned wooden tick-tocks on B-flat6 and E-flat6 (heard as a wooden block or a woodpecker), escapement clicks, and earshot clock/mechanical and stopwatch/tick (a spacebar, typing). CLAP files every steady tick under "a metronome" too.
- **The clock's entrance:** without the ting or the ticks (heard as a cash register).
- **The feedback:** B-flat6 with E-flat7, and D7 (both strong, but out of key or harsher).
- **The chair:** the library's `chairs` and One Too Many's chair1 (a cow).
- **The claps:** earshot's applause alone (it reads as cheering); louder close claps or a big hall (a snare roll, frying bacon).
- **The laugh:** earshot laugh/crowd (also strong; the CC0 room laugh was stronger).
- **The cheer:** take 3 (booing).
- **The door:** door/shut take 2 (a slam) and close/door.
- **The splash:** a plop and a puddle step.
- **The photocopier:** two copiers made in code (motor, scan sweeps, ka-chunk feeds), heard as a typewriter and a fax, and earshot's fax machine.
- **The bell:** two-strike bells, a boxing bell, a timer bell, the desk bell and the bicycle bell (each heard as a doorbell, an alarm or a success chime).
- **The heart:** earshot heart/beat (stronger, but slower).
- **The whir:** ticks 35 ms apart (a drum roll).
- **The trap:** a chain rattle on the latch (glass breaking).

## The sound map and the cue sheet

**`out/cuesheet.json`** (the Engine's) drives the mix: 141 cues, the music bed, six tick runs, the footsteps and the five stop-downs, with no ducks. Every name it uses is in the map; `MISSING` is empty. 137 cues play, three are silent on purpose and one is muted (the `ding` 0.2 s after the subscribe press).

**`audio/sound_map.json`:**
- **The fixed names first:** `clock_card`, `clock_tick` (bed and one-shot), `bell`, `mic_feedback`, `chair_scrape`, `clap_crowd`, `crowd_laugh`, `cheer`, `tumbleweed`, `cricket`, `door_shut`, `splash`, `photocopier`, `heartbeat`, `trap_snap`, `gulp`, `typing`, `stamp`, `pop`, `whoosh`, `wipe`, `ding`, `spotlight`.
- **Then the series' entries,** so a new Engine name still finds a sound. Monday's word-anchored variants are removed.
- **Variants:** `bell` turns into `clock_bell` on "zero seconds". `clap_crowd` turns into `clap_loud` with `p.kind: 'loud'` or on "why" / "loud" / "clapping". `chair_scrape` turns into the softer `chairs` when you sit ("sit", "end."). The `clock_tick` bed on "Back to the wedding" plays `clock_whir`.
- **`silent_on_purpose`** says why each null cue is silent: the score plays the karaoke and the waiter, and a pop would make the rice's thinning steam an event.

**Where a sound lands is the picture's frame** (checked on `out/preview1.mp4`, 12–24 fps tiles):
- `clock_card` plays 0.15 s early, so its clunk lands as the card reaches the bottom of its swing.
- `door_shut` is aligned on its latch, 0.06 s after the cue: the door closes at 53.25 s.
- `gulp` sits 0.76 s after the sheet's cue, on the frame your eyes shut (15.90 s); `cheer` 0.1 s early, as Uncle's arms go up (185.08 s); the tumbleweed on the cut it rolls in on (50.49 s).
- The loud claps on "why" (29.74 s), the hands' first clap; the bell on 0:00 (181.0 s).
- **After the line, where the picture allows it:** the mic feedback (no grab on screen: the mic is in your hand from 41 s) and the three laughs (the guests laugh through each shot) sit in the breath after the line, with `after_speech` 0.9, so the punchline words stay clear.

**`audio/cues_draft.json`** (79 cues, `tools/cues_draft.py`) was the stand-in until the Engine's sheet came; it is kept only as the fallback.
