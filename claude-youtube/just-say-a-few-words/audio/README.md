# Sound: POV: Someone Says Just Say a Few Words

The soundtrack has three parts, mixed for YouTube:

- **The voice:** the author's narration, `out/vo/narration.wav` (206.98 s), used whole.
- **The music:** a score composed in code, all in E-flat major. It moves from a warm Afro-pop wedding groove to a comic C-minor walk to the mic, then a cheeky set of mistakes, a long-winded waltz for the life story, a steady and sincere rescue plan and a gentle demo speech. The groove comes home at the end, on its own chord. It has five stop-downs where the jokes land. The plan and credits are in `audio/score/SCORE.md`. No Lyria and no paid request.
- **The effects:** the series library plus 13 new ones, led by the running gag: THE CLOCK swinging in on its cable (`clock_card`) and ticking while it runs (the `clock_tick` bed).

The video runs 214.98 s; the last 8 s are an end screen with music only. Every sound is named on the narration clock and placed from data, never by hand.

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
$EP -I tools/score_build.py            # compose (tools/score_compose.py, its checks), render, master -> out/score.wav, out/score_stems/
$EP -I tools/synth_sfx.py --fewwords   # this video's new effects -> audio/sfx/*.flac, merged into audio/sfx/plan.json (--only a,b)
python3 tools/sfx_check.py [names]     # earshot on each effect -> audio/sfx/check.json (merged when names are given)
python3 tools/cues_draft.py            # audio/cues_draft.json, drafted from design/SEQUENCES.md (used while out/cuesheet.json is missing)
uv run tools/build_mix.py --no-music   # -> out/mix_nomusic.wav, out/mix_nomusic_report.json
uv run tools/build_mix.py              # -> out/mix.wav, out/mix_stems/{voice,music,fx}.flac, out/mix_report.json
python3 tools/listen_mix.py            # earshot on the chapters, the busiest windows, the tick bed and the key effects -> out/mix_listen.json
```

- **`build_mix.py`** needs `pyloudnorm`, which the earshot venv lacks, so run it with `uv run`. It reads the Engine's `out/cuesheet.json`, or `audio/cues_draft.json` until that exists (`--sheet PATH` forces either). A name the sound map does not know prints as `MISSING`.
- **New in `build_mix.py`:** an effect bed's `xf_s` sets its loop crossfade. The tick bed loops a 4.0 s take of eight ticks with a 5 ms crossfade, so the ticks stay 0.5 s apart across the seam. `right_offset: 0` plays the same take on both sides.
- **Memory:** do not run a mix, a render and an earshot batch at the same time (15 GB of RAM, no swap).

## The mix (measured on `out/mix.wav`, from `out/mix_report.json`)

| Measure | Target | Result |
|---|---|---|
| Loudness | −14 LUFS | −14.0 LUFS integrated, LRA 3.8 LU |
| True peak | limiter at −2.0 dBTP | −2.0 dBTP, sample peak −2.0 dBFS |
| Music under the voice | about 15 dB under, ducked | median 17.3 dB under in speech (p95 14.3); the end screen −17.5 LUFS |
| Story effects | 12–15 dB under, as heard | median 13.1 dB under (9.4 to 18.1, n 40) |
| Impacts | about 9 dB under, as heard | median 9.2 dB under (8.2 to 10.7, n 8: the stamps and the loud claps) |
| Pops, whooshes | 20 dB or more under | median 25.2 dB under (20.1 to 26.5, n 31) |
| Mono | mono-safe | fold −0.05 dB, mono downmix −14.02 LUFS, L/R correlation 0.98 (the voice is centred; the lowest 400 ms is the final chord's room tail at −36 dBFS) |

**The effects-only mix** (`out/mix_nomusic.wav`) is mastered the same way: −14.0 LUFS, −2.0 dBTP.

**The music:**
- It plays whole, from 0 s to the last frame. It is ducked under the voice to at most 15 dB under its 3 s loudness, with a 3 dB presence dip at 2.5 kHz, and it rises 3 dB in the pauses.
- It steps back 5 dB under "Everyone claps, why is clapping so loud?", because the score's shaker and congas read as part of the applause.
- It comes up 3.5 dB on the end screen.
- The cue sheet's silences snap onto the score's own five stop-downs.

**How it is heard** (`tools/listen_mix.py`):
- Every chapter reads as "a person talking over soft background music", 93–99 %.
- The end screen reads as "warm, gentle music ending on a final chord", 98 %.
- Heard clearly over the voice: the mic feedback (99.5 %), the door shut (99.5 %), the tumbleweed (99 %), the heart (98 %), the stamps (85–99.5 %), the laughs (54–96 %), the photocopier (60 %), the splash (67 %).
- Heard but read as something else: CLAP files the loud claps under the voice as "frying bacon" (the fx stem alone reads "applause", z +4.1), and the clock's soft bell as part of the music (a notification ding in the window's own description).
- "Silence." reads as "loud sound effects drowning out a voice" (63 %). This is because there is no music in the stop-down. The tumbleweed, crickets and door there sit 17 dB under the voice.

## The effects new for this video

Made by `tools/synth_sfx.py --fewwords`. Each was ranked against its rivals and checked with earshot (`audio/sfx/check.json`). All 13 pass: the description beats every alternative with z ≥ 3, or holds at least 60 % and twice the best alternative.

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

## The sound map and the cue sheet

**`audio/sound_map.json`:**
- **The fixed names first:** `clock_card`, `clock_tick` (bed and one-shot), `bell`, `mic_feedback`, `chair_scrape`, `clap_crowd`, `crowd_laugh`, `cheer`, `tumbleweed`, `cricket`, `door_shut`, `splash`, `photocopier`, `heartbeat`, `stamp`, `pop`, `whoosh`, `wipe`, `ding`, `spotlight`.
- **Then the series' entries,** so a new Engine name still finds a sound. Monday's word-anchored variants are removed.
- **`bell` turns into `clock_bell`** on "zero seconds". `clap_crowd` turns into `clap_loud` with `p.kind: 'loud'` or on "loud" / "clapping".
- **`silent_on_purpose`** says why each null cue is silent. The score plays the trap, the karaoke, the waiter and "One."

**`audio/cues_draft.json`** has 79 cues, the music bed, five tick-bed spans and the five stop-downs:
- **THE CLOCK** swings in seven times: on 3:00, "Three minutes.", 2:30, "Quick pause.", "back to the clock", "pause the clock" and "zero seconds".
- **It ticks** while it runs: from "starts now", 3:00, 2:30, back into 1:30 and down to 0:00.
- **Cues meant for a breath** sit on the line's last word with `p.after_speech`, and the mix moves them to where the voice stops. `words.json`'s `t1` is only the next word's start.

## Still a stand-in

- **The mix runs on the drafted cue sheet:** `out/cuesheet.json` does not exist yet, and `film/seq/` is empty. The Engine's `film/fewwords.js` already uses `clock_card`, the `clock_tick` bed, `stamp` and `whoosh`, all mapped.
- **The tick bed is quiet** under "One minute 30" (the score's own tick-tock sits on it). It reads clearly under "Stay with me." (49 %).
- **There is no gulp** on "Stay with me." and no walla under the hall: silent on purpose, as in the series.
