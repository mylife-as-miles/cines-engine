# Sound: Stitch Test ident

The ident sounds like a hand-embroidered world made in a sewing basket. A small original Lyria sting carries it: a music box alone on the bare linen, then the ensemble (nylon-string guitar, celesta, glockenspiel, a reed sound). The sting resolves on an F♯ major chord at the moment the last thread is snipped. Under it is close, quiet foley on the page's own 12 fps clock: needle, thread, hoop, button, footsteps, a chime and a bird.

| File | What it is |
|---|---|
| `ident_mix.wav` | **The soundtrack.** 10.000 s, 48 kHz stereo, 24-bit, −14.0 LUFS, −2.0 dBTP |
| `sting.wav` | The music edit alone, mastered the same way (−14.0 LUFS, −2.0 dBTP) |
| `stems/{music,fx,bed}.flac` | The three stems after the master gain and limiter; they sum to the mix |
| `mix_report.json` | Loudness, the edit, every effect's time, gain and level against the music, and where the limiter works |
| `listen.json` | earshot's checks: a voice anywhere in the sting? the effects in the mix; the timeline |
| `ident_beats.json` | The ident's clock, read from `src/SF_stitch.html` (every op's t0/t1, the walk's foot contacts) |
| `cues.json` | Every effect on that clock: sound, beat, alignment, level class, pan and why |
| `score_plan.json`, `score/` | The Lyria prompt, the take T1 (`T1.mp3`, its sidecar, `check.json`, `requests.json`) and the sting's edit plan |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json` | The foley library (48 kHz, 24-bit, peak −1 dBFS), its sources and earshot's verdict on each |
| `sfx/choice.json`, `sfx/check_candidates.json`, `sfx/sources.json` | Why each sound is the one it is (102 candidate builds ranked) and the CC0 recordings with checksums |
| `CREDITS.md` | Every source and licence |

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/lyria.py                  # the take (1 of 2 requests used; the ledger stops a third)
$EP tools/score_check.py T1             # earshot on the take: a voice in any 2.5 s window? tempo, key, tuning -> score/check.json
python3 -I tools/fetch_cc0.py           # the CC0 recordings -> audio/gen/cc0_*.wav (checksummed; not in git)
$EP tools/foley.py cand                 # every candidate -> audio/gen/cand_*.wav (not in git), audio/gen/cand_plan.json
$EP tools/sfx_check.py cand             # earshot ranks them -> sfx/check_candidates.json
$EP tools/foley.py final                # the chosen ones (sfx/choice.json) -> sfx/*.flac, sfx/plan.json
$EP tools/sfx_check.py final            # -> sfx/check.json
python3 tools/ident_beats.py            # the clock from the Look page -> ident_beats.json
uv run tools/build_mix.py --video out/stitch_ident_test.mp4   # the mix (about 20 s) and a preview at out/sound/
$EP tools/listen_mix.py --video out/stitch_ident_test.mp4     # earshot on the result -> listen.json
```

**To re-sync after the Look agent re-times the ident**, run the last three commands. Nothing is placed by hand:
- `ident_beats.py` loads the page in Chromium and calls its own `titleScene()` and `WALK`.
- Every beat is moved to the 12 fps step where the picture shows it. The page draws an op only once its progress is above 0, so a start at t shows on the next step, and an end on the step at or after it.
- The music's cadence and every cue follow.
- On the render of 17:34 I checked these frame by frame: the first stitch at 0.583 s, the title's last letter complete at 6.25, the caption complete at 8.0, the birds at 8.333. Each lands on its cue.

## The music

**One Lyria 3.5 request** (about USD 0.08): an instrumental folk-chamber miniature in 3/4.
- **What came back:** T1, 64.4 s, in **F♯ major** (G was asked), **+5 cents**, about 103 BPM:
  - a count-in of three clicks;
  - a music-box solo bar at 3.55 s;
  - the ensemble from 5.29 s;
  - the final F♯ major chord at 58.98 s, ringing to 63.5.
- **No voice:** in every 2.5 s window of the take, earshot's voice labels (singing, speech, humming, choir, whistling) stay at 0.07 or less. In the forced choice, instrumental beats a woman singing, a choir and humming 98–100 % everywhere except the count-in, which is near-silent clicks and is not used. On the cut sting, in 1.25 s windows, the labels stay at 0.00 and instrumental wins 100 % (`listen.json`). The second request was not needed.

**The edit (`score_plan.json` → `sting`):**

| Ident time | What plays | Why |
|---|---|---|
| 0.000–1.23 | T1 4.106, the music-box solo from its second beat | alone on the bare linen while the hoop is tightened and the first stitches go in |
| 1.23 | the ensemble comes in | the ground line and the house are being stitched |
| 0.000–4.574 | T1 4.106–8.724: three bars, stretched 0.99× with rubberband, pitch kept | lands the cadence exactly on 8.000; without it, the chord came 44 ms late |
| 4.574 | joined on a bar line to T1 55.581 | the cadence; of 36 joins, this one keeps the harmony best (chroma 0.85) |
| **8.000** | **the final F♯ major chord**, with the snip on it | the caption's last stitch, then the thread is cut |
| 8.0–9.4 | the chord rings under the birds and the wave | |
| 9.4–10.0 | a raised-cosine fade to silence with the picture | the soft resolution |

If the Look agent moves `caption.t1`, the build re-picks the start beat and the join, and stretches the head by at most 5 %, so the chord follows. The chime is written in the take's key and tuning (C♯6 then F♯6, +5 cents).

## The foley

Real recordings were preferred wherever one passed earshot (CC0, Freesound; `CREDITS.md`). The checks are forced choices against what each sound could be mistaken for (`sfx/check.json`). The pass rule wants the sound to beat every alternative with z ≥ 3, or hold ≥ 60 % and twice the best alternative.

| Sound | Made from | earshot |
|---|---|---|
| `needle_1..3` | a recorded pin through fabric; two with the pin's slide through the weave | **94 / 81 / 78 %** (vs a knife on a board, a click, a finger snap, a drop). The bare pierces at other points read as finger snaps; the slide is what made them read |
| `thread_draw` | a recorded thread pull, 4 semitones slower (a longer, heavier draw) | **87 %**, z +3.3 (vs a jacket zipper 8 %). The embroidery recording's own pulls read as a jacket zipper (74–98 %) |
| `stitch_run_s/l` | a recording of hand stitching, one pull every two 12 fps frames | accepted fail: 31 / 55 %, best alternative footsteps on grass. Six builds tried; earshot does not know hand sewing. **In the mix it reads 93 %** as "a needle and thread stitching through fabric" |
| `snip` | earshot's scissors snip, 2 semitones up | accepted fail: 62 % vs a camera shutter 35 %; its own first reading is "scissors cutting". 80 % in the mix |
| `hoop_tighten` | a recorded thumbscrew turned | 72 % (vs a ratchet wrench 28 %). Every build with a wood squeak read as a balloon squeak |
| `thimble` | a recorded thimble's first strike, 80 ms, tapped twice | accepted fail: every build reads as "a coin dropped" (90–100 %), which is what a small metal tick is |
| `button_drop` | a recorded button's drop and first bounces | **91 %**, z +3.2; the whole clatter read as dominoes |
| `rustle` | recorded cotton clothes rustling | accepted fail: its own first reading is "cloth rustling" (z +2.9), but paper wins the forced choice (70 %). All 12 builds lost to paper or a whoosh |
| `step_1..4` | earshot's footsteps on a wooden floor (learned from CC0) | the four as a walk: **99 %**, z +3.2 (vs a heartbeat, a knock, a clock, a drum). Alone, two of the four lose to a knock or a heartbeat. Grass, snow and synthetic felt steps read as a drum |
| `bird` | earshot's robin (learned from CC0) | **94 %**, z +3.0 |
| `steam` | a recorded steam hiss, low-passed | 68 %, z +4.0 |
| `tick` / `tick_1` | earshot's mechanical clock (learned from CC0): four ticks / one | 67 % as a row; one tick alone reads as a typewriter key. Not in the ident: no clock is on screen |
| `chime` | two music-box notes, C♯6 → F♯6, in the sting's key | **88 %**, z +3.3 vs a doorbell 12 %. The four-note roll read as a doorbell (76 %) |
| `air` | numpy room floor, noise low-passed at 900 Hz and high-passed at 60 Hz | 38 LU under the music, so nothing is digitally dead |

**On the clock (`cues.json`, times as the picture shows them):**
- 0.54: the hoop tightened.
- 0.583: the first pierce and the ground line's stitches, panned left to right with the line.
- 1.83–6.17: 14 footsteps on the walker's foot contacts (drawings 0 and 2 of her cycle), panned with her.
- 2.18: the long thread draw (the satin fills begin).
- 3.25: a button drop as the door knob's French knot appears.
- 3.63: steam with the chimney smoke.
- 3.67 and 4.67: a needle for each word of the title, with satin-stitch runs under them.
- 4.33: the thimble on the tree's fruit knots.
- **6.25: the chime as the title is complete.**
- 6.33: a rustle as she stops to wave.
- 7.08: the caption's backstitch; 7.88 the last draw pulled tight.
- **8.0: the snip on the final chord.**
- 8.333: a bird chirps as the stitched birds appear.

## The mix (`mix_report.json`)

| Measure | Value |
|---|---|
| Length, format | 10.000 s (480,000 samples), 48 kHz stereo, 24-bit WAV |
| Integrated loudness | **−14.0 LUFS** (−14.01) |
| True peak | **−2.0 dBTP**. After the AAC 256k preview encode: −14.0 LUFS, −2.0 dBTP |
| Limiter | 2.3 dB at most, only at the final chord with the snip (7.83–8.10 s); elsewhere under 1 dB. The sting alone needs 0.97 dB |
| Loudness range | 3.8 LU (ffmpeg ebur128); pyloudnorm says 4.9 |
| Stems | music −14.4, effects −24.6, room floor −52.4 LUFS |
| Mono downmix, L/R correlation | −14.8 LUFS (no cancellation), 0.68 |

**Intimate at −14 LUFS.**
- The music leads; the effects sit about 10 LU under it overall.
- Each effect's loudest 100 ms is set by class against the music's loudest 400 ms around it:
  - hero −4 dB: the chime and the snip;
  - story −8 dB;
  - small −12 dB;
  - texture −16 dB: the steps and stitch runs.
- No effect's sample peak passes the music's peak nearby, less 3 dB, so nothing spikes.
- The foley is high-passed at 90 Hz (no handling rumble). The steps are low-passed at 3 kHz, so a small stitched figure does not clack. The thread draws are low-passed at 8 kHz.
- In the music-box opening (0–1.2 s) the music is soft, so the hoop and the first stitches are heard as loud as it: the foley opens the ident.

**earshot on the mix (`listen.json`).** Each sound was checked in its own window, as a forced choice against the music alone:
- the stitching 93 %, the snip 80 %, the bird 80 %, the thread draw 68 %, the hoop 65 %;
- the needle 49 %, the button 45 %, the chime 44 %.

As in past films, short quiet foley under music is hard for it; the ear decides. The video has no cuts (one shot, stitched in), so earshot's cut-sync finds nothing to measure; the sync was checked frame by frame instead (above).

## For a human ear

1. **The join at 4.57 s** (bar line, T1 8.72 → 55.58) and the 0.99× stretch of the first 4.6 s. Is the join seamless, and is the stretch inaudible?
2. **The cadence and the snip at 8.0.** Is the snip clear on the chord? This is the only place the limiter works hard (2.3 dB).
3. **The footsteps.** Do 14 soft wooden-floor steps suit a little stitched figure, or should they be softer, or fewer?
4. **The thimble** (4.33) and **the rustle** (6.33): earshot calls them a coin and paper. Do they read with the picture?
5. **Busy stretch 3.25–4.7 s:** button, steam, needle, stitches, thimble and steps together. If it should thin out, drop the thimble and steam first.
