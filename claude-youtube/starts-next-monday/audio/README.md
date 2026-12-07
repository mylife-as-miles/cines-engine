# Sound: POV: Your Entire Life Starts Next Monday

This folder holds the voice, the score, the effects and the map between the Engine's cue sheet and the sound files.

- The narration runs 208.84 s at 48 kHz, followed by an 8 s end screen, for 216.84 s in total.
- The final mix is `out/mix.wav`.
- The music is composed in code; see `audio/score/SCORE.md`.
- Credits are in `audio/CREDITS.md`.

## Files

| Path | What it is |
|---|---|
| `audio/vo/` | The author's recording (`voice.flac`) and its word times (`words.json`). Owned by the voice step, not by Sound. |
| `audio/score/SCORE.md` | The score: sections, stop-downs, stings, checks and credits. |
| `audio/score/score_events.json`, `score_gm.json` | The score as data. `score_gm.json` also holds the stop-downs, which the mix and the listening read. |
| `audio/sfx/*.flac` | 229 effects: the library, plus the 18 made for this video. |
| `audio/sfx/plan.json` | For every effect: its source, licence, how it was made and its length. |
| `audio/sfx/check.json` | earshot's verdict on every effect made for this video. |
| `audio/sound_map.json` | Every Engine cue and bed name mapped to a file, a level and placement rules, with a `why` for each. The `mix` block holds the mix settings. |
| `audio/*_whatsapp.*` | The map, README and credits this production started from (Your Mum Discovers WhatsApp), kept for reference. |
| `out/score.wav` | The score alone: −23.1 LUFS, −3.0 dBTP. Its stems are in `out/score_stems/*.flac`. |
| `out/mix_nomusic.wav` | Voice and effects, no music, mastered the same way. |
| `out/mix.wav` | The final mix. Its stems are in `out/mix_stems/{voice,music,fx}.flac`; the numbers are in `out/mix_report.json`. |
| `out/mix_listen.json` | earshot's listening on the final mix. |
| `out/preview2.mp4` | A check copy: the preview 2 picture muxed with `out/mix.wav` (AAC 320k). |

## Rebuild

Run these from the production folder, one at a time. Never run a mix, a render and an earshot batch together: the machine has 15 GB of RAM and no swap.

```
PY=/home/user/leonxlnx/earshot/.venv/bin/python
$PY -I tools/synth_sfx.py --monday [--only a,b]   # the 18 new effects -> audio/sfx/*.flac (merges plan.json)
python3 tools/sfx_check.py <names>                # earshot on each effect -> audio/sfx/check.json
$PY -I tools/score_build.py                       # composes (prints "checks: all clear"), renders, masters -> out/score.wav
uv run tools/build_mix.py --no-music              # -> out/mix_nomusic.wav (+ _report.json)
uv run tools/build_mix.py                         # -> out/mix.wav, out/mix_stems/*.flac, out/mix_report.json
python3 tools/listen_mix.py                       # earshot on the mix -> out/mix_listen.json
ffmpeg -i out/preview2_picture.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest out/preview2.mp4
```

The score anchors itself to `audio/vo/words.json`. If the words are re-transcribed, run `score_build.py` again before the mix.

## How the mix is built (`tools/build_mix.py`)

**Inputs**
- The voice is `out/vo/narration.wav`, compressed and levelled to −18.1 LUFS before the master.
- The cue sheet is `out/cuesheet.json`. This round's sheet has 180 cues, 20 beds, 2 ducks and 6 silences.

**The music is one bed: the score, whole**
- Every Engine `music_*` bed is aliased to it, so the gaps between the sheet's music beds are not silences.
- It sits at `level_db` −8.5 against the voice.
- It rises 3.5 dB from "See you in the next one" into the end screen.

**Ducking**
- Speech regions are merged across gaps under 1.2 s.
- The music is held 15 dB under the voice on its louder 3 s or 1 s reading (attack 0.35 s, release 0.9 s).
- It blooms 3 dB in pauses of 0.6 s or more.
- It has a 3 dB presence dip at 2.5 kHz, and its side channel is raised 3 dB where it is correlated.
- A faint air floor (−62 LUFS) keeps the score's own stops from going digitally dead.

**The cue sheet's silences**
- They take the music bus to nothing.
- An edge within 0.25 s of one of the score's stops snaps onto it: 52.37 → 52.40, 125.08 → 125.09, 78.8 → 78.66 (the score is already back by then).

**The cue sheet's ducks**
- The duck at 190.18 (−6) is applied.
- The duck at 175.9 (−12) is skipped (`mix.sheet_ducks_skip`): it would bury the score's braced roll, which is the sheet's `tension_riser`, and the score stops dead before "nothing exploded." by itself.

**Effects**
- The level is set as heard: an effect's loudest 400 ms against the voice's 3 s loudness around it (floor: the voice's integrated loudness −10).
- Story effects are held 12–15 dB under the voice, impacts about 9 under, and pops 20 or more under.
- `heard_db` fixes one heard level for every use of a gag.
- Effects are panned from the cue's `x`, and wide ones are made from two offsets of the recording, so they stay mono-safe.
- An impact on a stressed syllable is nudged a few frames off it, unless the picture shows the hit (`nudge: false`).
- `offset_s` moves a sound later. The board's clatter is placed two frames late because the board shows 1–4 frames after its cue.

**The master**
- Three passes of gain and limiting reach −14 LUFS, through a −2.0 dBTP look-ahead true-peak limiter.

## The final numbers (`out/mix_report.json`)

| | `mix.wav` | `mix_nomusic.wav` |
|---|---|---|
| Integrated loudness | −14.0 LUFS | −14.0 LUFS |
| True peak | −2.0 dBTP | −2.0 dBTP |
| Loudness range | 4.5 LU | 4.5 LU |
| Master gain | +1.34 dB | +1.17 dB |
| Most limiting | −2.86 dB | −2.7 dB |
| Voice in the mix | −13.9 LUFS | −14.0 LUFS |
| Music against voice, in speech | median −17.6 dB, p95 −14.2; deepest duck −15.3 dB | none |
| End screen (music) | −18.5 LUFS | none |
| Mono | fold −0.04 dB; mono downmix −13.97 LUFS; L/R correlation 0.98 | |

**After AAC:** `out/preview2.mp4` measures −14.0 LUFS and −1.9 dBTP, at 216.83 s.

**Effects as heard against the voice** (169 placed):

| Class | Median | Range | Count |
|---|---|---|---|
| Story | −13.5 dB | −17.0 to −8.8 | 94 |
| Pops | −24.4 dB | −27.6 to −20.6 | 70 |
| Impacts | −9.5 dB | −9.5 to −9.2 | 5 |

**Story effects louder than −12, on purpose**
- The board's clatter, the running gag: −9.5, 12 times.
- `stare_sting` (−9.0) and `choir_ahh` (−10): small stings.
- The alarm at 5:00 (−11.5) and the crunch (−11.0).
- The end-screen `page_turn`. It reads −8.8 only because there is no voice there, so it is measured against the floor; it is a peaky card flip, well under the closing chord.
- Two `ding`s in pauses.

**One cue dropped on purpose:** the `ding` on "subscribe" (81.97).

## Checked against the picture (preview 2)

**The board flaps (13 cues)**
- The first frame where the board shows, or its row starts to turn, was found frame by frame.
- On preview 2 that comes 1–4 frames after the cue (median 3):
  - the drop-ins come down from above the frame;
  - the row flips at 74.54 and 182.98 turn 2–3 frames in;
  - DUE TO MONDAY turns at frame 1.
- The clatter is loud from its first 10 ms, so it is placed two frames late (`offset_s` 0.083). Every flap is now within two frames of the picture, and the sound never leads by more than one frame.

**The AGAIN stamp**
- It lands at frame 1839 (76.625 s), the cue's own time.
- The impact nudge had moved it 0.16 s late; the stamp is now never nudged.

**Stop-downs (the music stem, 100 ms steps)**

| Stop | The music | The picture |
|---|---|---|
| "Except you." (52.40–54.25) | Digital silence. | The hard cut from the ticked checklist to pyjama you on the sofa is at 52.458, 1.4 frames after the band stops. |
| "Due to Monday." (75.75–78.66) | Only the air floor until the sheet's silence at 77.76. | POSTPONED, then the DUE TO MONDAY row, then the AGAIN stamp. |
| "nothing exploded." (177.61–181.27) | Only the air floor, then digital silence 178.84–181.26. | The braced hero at the gate, a single leaf falling. The board drops in on "Now," at 181.26 as the score comes back. |
| "Finally," (189.37–191.08) | Only the air floor. | The cut to the glowing Monday you is at 190.21; "Finally" is spoken at 190.48, and the horn comes back at 191.08. |

- The air floor is at about −56 dBFS peak, some 48 dB under the voice.
- Every stop, including "scratch", "stare" and "awkward", holds its whole line.

## Effects

**Coverage**
- The fixed names, every one of the cue sheet's 74 cue names and its 14 bed names are in `sound_map.json`. Nothing is unmapped.
- Aliases send the Engine's other names to library sounds; each alias has its reason. For example:

| Engine name | Library sound |
|---|---|
| `card_drop_glass` | `jar_drop` |
| `gulp` | `water_pour` |
| `clock_flip` | `board_tick` |
| `vault_close` | `vault_slam` |
| `ooh_crowd_small` | `gasp` |

**Silent on purpose** (`silent_on_purpose`, each with its reason)
- Played by the score: `fanfare_small`, `sad_trombone_short`, `tension_riser`, `hmm`, `pillow_nod`.
- Carried by other effects, or the silence is the joke: `aww`, `leaf_rustle`, `receipt_print`.
- The beds `suitcase_wheels` and the room tones are silent too (the series' rule: a room tone only adds mud under the narration and score).

**New for this video** (18, `tools/synth_sfx.py` → `monday`). Each passed earshot (`audio/sfx/check.json`). The rule: mine above the best alternative with z ≥ 3, or mine ≥ 60 % and at least twice the best alternative.

| Effect | What it is | earshot |
|---|---|---|
| `board_flap` | 14 split-flap modules clattering onto their letters | 91 %, z 5.1 |
| `board_spin` | Overlapping cascades of flaps that never land | >99 %, z 5.8 |
| `board_tick` | One flap: 5:00 becomes 5:01 | 99.5 % |
| `alarm_ring` | A twin-bell alarm clock: hammer, buzz and rattle | 64 against 14, z 3.1 |
| `alarm_ring_short` | The same alarm, short | 42 against 34, z 3.1 |
| `record_scratch` | earshot `record/scratch` | 99.5 % |
| `unzip` | earshot `zipper/jacket` | 61 against 37, z 3.1 |
| `cash` | earshot `cash_register/open` | 85 % |
| `zip_lock` | The vault's spin and two heavy bolts | 76 against 23 |
| `stare_sting` | GM pizzicato "dum" and xylophone "tink" | 99 % |
| `choir_ahh` | GM choir aahs on E-flat | 99.5 % |
| `tiny_hello` | Two shy kalimba notes | 45 against 31, z 3.4 |
| `footstep_echo` | Three steps in an empty hall | 90 against 5 |
| `shrink_zip` | A slide whistle falling | 81 against 19 |
| `gate_tap` | earshot `gate/metal` | 67 against 29 |
| `laptop_open` | earshot `book/open` | 64 against 19 |
| `juggle` | Four swishes, each caught | 72 against 21 |
| `water_pour` | earshot `drink/pour` | 99.5 % |

**First takes that failed earshot and were remade**

| Effect | First heard as | Remade as |
|---|---|---|
| The alarm | A bicycle bell or a success chime | A hammer buzz and a case rattle added |
| `board_spin` | A machine gun or a ratchet | Overlapping cascades |
| `tiny_hello` | A music box or a ukulele | A kalimba |
| `footstep_echo` | A drum | Three steps, high-passed |
| `juggle` | Wind | The catches added |

**Tried and dropped**
- A small gasp read as a sigh. It was removed; `ooh_crowd_small` uses the library's gasp.
- Made printers, carts, a box lid, a carpet unroll, leaves, oohs, a gulp, a slurp and a marker failed earshot. Each is now mapped to a library sound that passes, or is silent with its reason.

**Caveat:** in earshot's open vocabulary, the alarm sits nearest "a success chime". Against the alternatives that matter, it reads as an alarm clock bell.

## Listening on the final mix (earshot, `out/mix_listen.json`)

**The score's sections, on the music stem**

| Section | Heard as | Score |
|---|---|---|
| 1 | Light Afro-pop | 99 % |
| 2 | Light Afro-pop, against a pop song with vocals | 70 % against 22 % |
| 3, the calm brain | A soft lullaby | 99.5 % |
| 4, the subscribe vamp | Light Afro-pop | 99.5 % |
| 4, the trap | Light Afro-pop | 94 % |
| 5 | Sneaky pizzicato | 89 % |
| 6, the fix | Sincere and steady | 98 % |
| 8 | Ends on a final chord | 90 % |
| The end screen | Ends on a final chord | 92 % |

**Section 7, "he arrives"**
- On the ducked stem it reads as "a pop song with vocals", 58–60 % against "warm, hopeful piano music" at 34 %.
- It has no vocals. On `out/score.wav` the same seconds read as warm, hopeful piano at 85 %. On the stem they read as "warm, gentle piano and strings with soft brass" at 82 %.
- The duck under continuous speech prints the voice's rhythm on the music; that is what the model hears. Nobody hears the stem alone.

**The narration**
- Every story window, and the three busiest 8 s windows, read as "a person talking over soft background music": 83–99 %.
- Nothing reads as music or effects drowning the voice.

**Key effects** were matched fairly: "talking over music, with X" against "talking over music" and "…with a bell chime", or, in a stop-down, "talking, with X" against "talking alone".
- These read as themselves at 52–99.5 %: the alarm (3), the scratch, the stamp, the zipper, the till, the vault lock, the crickets, the spotlight (4), the stare sting, the choir (2), the kalimba hello and the jar drops (4).
- The board's clatter reads as itself in 7 of 12 windows (50–97 %):
  - 3 windows read as the score's board chime, which plays with each flip (13.19, 181.26, 182.98);
  - 1 is a tie (120.02);
  - 1 reads as plain music (119.56).
- Alone, every flap reads as clattering flaps at 97–100 %.

## Open

- **Section 7 on the stem:** see above. The score itself reads right.
- **Two of the Engine's cue-sheet choices are handled in the map, and asked of the Engine in `design/REQUESTS.md`:**
  - the duck at 175.9;
  - bed gaps used as silences.
