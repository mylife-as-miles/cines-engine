# Sound: Pop Test ident

The ident should sound flat, bright and cheeky. A funky, very-now Lyria sting carries it: tight drums, slap bass, clavinet, Rhodes and horn hits. Cartoon foley made in code sits on the page's own 12 fps clock.

**Status (round 2).** The coordinator has re-choreographed the ident as a Sunday-lunch table:
- Dex fades to outline in three steps;
- Mo's fork steals a potato and Biscuit crunches one;
- the phone goes into the fruit bowl;
- the POP back into colour, and the family turns its heads;
- "small chaos" drops in letter by letter, then its shadow pops.

Everything that does not depend on the timing is done: the score take, the foley library, the credits and the check tools. **The mix waits on the Look agent's round-2 timings.** `ident_beats.json` is still round 1's (skater, lift), is marked `_stale`, and must not be mixed to.

| File | What it is |
|---|---|
| `score_plan.json`, `score/` | The Lyria prompt and take T1 (`T1.mp3`, its sidecar, `check.json`, `requests.json`). `came_back` holds what the take has to cut from: tempo grid, key, stop-time hits, groove windows, button |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json` | The foley library: 34 sounds, 48 kHz, 24-bit mono, peak −1 dBFS, each with its source, `peak_s` and earshot's verdict (29 of the 33 checked pass; 4 are accepted fails) |
| `sfx/choice.json`, `sfx/check_candidates.json`, `sfx/sources.json` | Why each sound is the one it is: 208 candidate builds ranked, and the CC0 recordings with checksums |
| `CREDITS.md` | Every source and licence |
| `ident_beats.json` | **Stale (round 1).** Rewritten from the round-2 page |
| *to come:* `cues.json`, `ident_mix.wav`, `sting.wav`, `stems/`, `mix_report.json`, `listen.json` | The mix, after the timings |

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/lyria.py                  # the take (1 of 2 requests used; the 2nd is reserved; the ledger stops a 3rd, retries included)
$EP tools/score_check.py T1             # earshot on the take -> score/check.json
python3 -I tools/fetch_cc0.py           # the CC0 recordings -> audio/gen/cc0_*.wav (checksummed; not in git)
$EP tools/foley.py cand                 # every candidate -> audio/gen/cand_*.wav (not in git), audio/gen/cand_plan.json
$EP tools/sfx_check.py cand             # earshot ranks them -> sfx/check_candidates.json
$EP tools/foley.py final                # the chosen ones (sfx/choice.json) -> sfx/*.flac, sfx/plan.json
$EP tools/sfx_check.py final            # -> sfx/check.json
# after the Look agent locks round 2:
python3 tools/ident_beats.py            # the clock from the page -> ident_beats.json (to be rewritten for the table)
uv run tools/build_mix.py --video out/<render>.mp4      # (to write) the mix -> ident_mix.wav, sting.wav, stems, mix_report.json
$EP tools/listen_mix.py --video out/<render>.mp4        # spec + earshot on the result -> listen.json
```

`fetch_cc0.py search "<query>"` and `fetch_cc0.py add <id>…` find and add more CC0 recordings. Every page is checked for CC0 before its preview is fetched.

## The music: take T1

**One Lyria 3.5 request** (about USD 0.08). The second is **unspent and reserved**: T1 has everything the sting needs, and it is edited, not regenerated.

**The take.** 62.46 s, 44.1 kHz stereo.
- **Tempo:** a steady **121.0 BPM**. Beat n falls at 0.073 + 0.49592·n s; the 120 tracked beats sit 9 ms rms off that grid. Bars start at 0.07, 2.04, 4.04, 6.01 … s.
- **Key:** **C major** (r 0.81), +1 cent. E-flat was asked for. Every pitched foley sound follows C major.

**Material for the cut.**
- **0–3.47 s:** a sparse clap count-in. Not used.
- **3.995, 4.47, 4.985 and 5.46 s:** four full-band **stop-time hits**. Each falls 34–43 dB within 0.35 s, so each is a clean one-shot: one for each fade step, and one for the POP.
- **From 5.97 s:** the groove. The strongest stretches are 13.92–15.90, 17.88–20.36, 26.55–30.02 and 46.0–50.04 s (z +4.3 to +5.0 for "a tight funky groove").
- **59.03 s:** the **button**, one full-band hit, after a fill at 58.41. It is silent by 59.75: the ending under the shadow pop.

**No voice.** earshot's voice labels are 0.00 in every 2.5 s window. The instrumental description wins the forced choice from 5 s to the end (77–100 %). The 2.5–5 s window carries a "Grunt" label at 0.21. Half-second checks of each stop hit give the band 69–99 % against "a man grunting", and 100 % over 3.9–6.0 s. The hit at 4.47 s is the weakest (grunting 29 %); a human should listen before using it alone.

**Edit plan (after the timings).**
- The groove is laid on the bar grid with bar-aligned crossfades.
- Stop-time hits land on the fade steps and the POP.
- The letters run over the groove.
- The button closes it on the shadow pop or the final beat.
- Small stretches (under 3 %) make each hit land on its frame.

## The foley

Real CC0 recordings were preferred wherever one passed earshot. Otherwise the sound is earshot's: learned from CC0 recordings, or coded. `CREDITS.md` has every source.
- **The check.** Each sound gets a forced choice against what it could be mistaken for (`sfx/check.json`).
- **The pass rule.** The sound beats every alternative with z ≥ 3, or holds ≥ 60 % and twice the best alternative.
- **Fails.** A fail is evidence, not a veto.

| Sound | For | Made from | earshot |
|---|---|---|---|
| `cutlery` | the lunch bed, 3 s | a real table's cutlery (Ultra-Edward, CC0) | **98 %**, z +5.5 |
| `clink_1..3` | forks on plates | the same table, and a knife-and-fork recording | **99 / 89 / 86 %** |
| `fork_scrape` | Mo's fork lifting the potato | a recorded fork scraping a plate | accepted fail: 20 %, z +4.5. All three real fork scrapes read as "ice cubes in a glass" (80–100 %); this one's own reading includes "a metal scrape" |
| `chair` | a chair creak | a recorded wooden chair | **94 %**, z +4.0 ("a wood creak") |
| `fade_1..3` | Dex fading to outline in three steps | earshot's magic sparkle on C, G and C (each step lower), dying in 0.25 s | accepted fail: 55 / 15 / 37 %, losing to "a doorbell". 19 builds were tried (numpy shimmers, teleport-out, reversed glow, falling notes, downlifters); every chime reads as a doorbell and every falling sweep as a whoosh. Its own closest reading is "a magic sparkle chime" |
| `big_pop` | the POP back into colour | earshot's cork pop (learned) | **100 %**, z +3.5 ("a cork pop"). The colour burst is `sparkle`, layered in the mix |
| `sparkle` | the colour bursting back | earshot's sparkle burst | **79 %** |
| `head_turn` | five heads turning at once | earshot's fast swish, five takes at −4..+4 semitones within 30 ms | **99 %**, z +2.8 |
| `crunch` | Biscuit's potato | a recorded dog crunching a treat | **99 %**, z +4.3. The cracker-eating dogs read as ice cubes |
| `bowl_drop` | the phone into the fruit bowl | real apples dropping, the first thud | **96 %**, z +3.5. The phone-drop recordings read as a book dropped |
| `slide` | Rosa's dessert slid across | earshot's plate set on a table | **99 %**, z +2.0 |
| `boop` | Rosa's question bubble | earshot's bubble note on G5 | **99.8 %** |
| `pop_1..10` | the title's letters | earshot's pop-pluck, climbing C major's pentatonic C5 to A6 | **99–100 %**, z +3.2 to +4.2 |
| `thud` | the shadow popping out | earshot's sack drop, low-passed at 500 Hz | **72 %** (three times a gunshot) |
| `boing` | the closing character beat | earshot's spring onto G3 | **100 %**, z +6.7 |
| `whoosh`, `scratch`, `phone`, `bark`, `yip` | spares: the title's drop, Rosa's freeze, a buzz before the bowl, Biscuit | earshot (learned) | 100 / 100 / 92 / 99 / 99.8 % |
| `air` | the room floor | numpy noise, 12 s seamless | about 38 LU under the music |

Round 1's skate, lift and crowd candidates are still in `tools/foley.py`, but are no longer chosen.

## What waits on the timings

- **`tools/ident_beats.py`.** Rewrite it for the round-2 page:
  - the fade steps, the fork, the crunch, the question bubble, the bowl drop, the POP, the head-turn and the slide;
  - the ten letters and the shadow pop;
  - the plates' and people's x positions for pan.
- **`audio/cues.json`.** Place the library on those beats.
- **`tools/build_mix.py`.** Adapt it from the Stitch Test's version:
  - level effects by class against the music;
  - the peak rule;
  - pan from screen x;
  - −14 LUFS with a true-peak limiter at −2.0 dBTP.
- **The sting edit**, described above.

## Notes

- **Loudness meters.** `tools/listen_mix.py` measures loudness with the BS.1770-4 analogue-prototype filters, as libebur128 does: a −20 dBFS 997 Hz sine reads −20.00. pyloudnorm reads 0.04 dB lower. The mix should be mastered and checked on the same meter.
- **Chimes and falling sounds.** earshot hears every bright chime as a doorbell and every falling sweep as a whoosh, which is why the fade shimmer stays an accepted fail. In the mix, under the music and on the picture, it may read better.
