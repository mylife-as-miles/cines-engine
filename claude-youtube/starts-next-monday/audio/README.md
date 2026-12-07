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
| `audio/sfx/*.flac` | 231 effects: the library, the 18 made for this video, and One Too Many's tick and tock (`timer_tick`, `timer_tock`, CC0), copied in for the timers. |
| `audio/sfx/plan.json` | For every effect: its source, licence, how it was made and its length. |
| `audio/sfx/check.json` | earshot's verdict on every effect made for this video. |
| `audio/sound_map.json` | Every Engine cue and bed name mapped to a file, a level and placement rules, with a `why` for each. The `mix` block holds the mix settings. |
| `audio/*_whatsapp.*` | The map, README and credits this production started from (Your Mum Discovers WhatsApp), kept for reference. |
| `out/score.wav` | The score alone: −23.1 LUFS, −3.0 dBTP. Its stems are in `out/score_stems/*.flac`. |
| `out/mix_nomusic.wav` | Voice and effects, no music, mastered the same way. |
| `out/mix.wav` | The final mix. Its stems are in `out/mix_stems/{voice,music,fx}.flac`; the numbers are in `out/mix_report.json`. |
| `out/mix_listen.json` | earshot's listening on the final mix. |
| `out/preview3.mp4` | A check copy: the preview 3 picture muxed with `out/mix.wav` (AAC 320k, `+faststart`). |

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
ffmpeg -i out/preview3_picture.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest out/preview3.mp4
```

The score anchors itself to `audio/vo/words.json`. If the words are re-transcribed, run `score_build.py` again before the mix.

## How the mix is built (`tools/build_mix.py`)

**Inputs**
- The voice is `out/vo/narration.wav`, compressed and levelled to −18.1 LUFS before the master.
- The cue sheet is `out/cuesheet.json`. This round's sheet (preview 3) has 176 cues, 20 beds, 1 duck and 6 silences.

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
- The Engine dropped the duck at 175.9 (it would have buried the score's braced roll); `mix.sheet_ducks_skip` still names it, in case it comes back.

**Effects**
- The level is set as heard: an effect's loudest 400 ms against the voice's 3 s loudness around it (floor: the voice's integrated loudness −10).
- Story effects are held 12–15 dB under the voice, impacts about 9 under, and pops 20 or more under.
- `heard_db` fixes one heard level for every use of a gag.
- Effects are panned from the cue's `x`, and wide ones are made from two offsets of the recording, so they stay mono-safe.
- An impact on a stressed syllable is nudged a few frames off it, unless the picture shows the hit (`nudge: false`).
- `offset_s` moves a sound later. The board's clatter is placed two frames late because the board shows 1–4 frames after its cue.
- `sync` (new for preview 3) places a cue on the frame where its action first shows on the current picture, measured frame by frame, in place of the cue's time plus `offset_s`. Each entry has its frame and its reason. Re-measure it when the Engine re-times a shot.
- `extra_cues` (new) adds on-screen actions that the cue sheet has no cue for yet, each anchored to its spoken word. A map cue is dropped once the sheet has a cue of the same name within 0.3 s; the Engine is asked for them in `design/REQUESTS.md`.
- A stepped cue with an end (`until_at`, or the cue's `p.until`) and no `p.n` plays one step per `gap` until then: the timers tick once a second until their cut.

**The master**
- Three passes of gain and limiting reach −14 LUFS, through a −2.0 dBTP look-ahead true-peak limiter.

## The final numbers (`out/mix_report.json`)

| | `mix.wav` | `mix_nomusic.wav` |
|---|---|---|
| Integrated loudness | −14.0 LUFS | −14.0 LUFS |
| True peak | −2.0 dBTP | −2.0 dBTP |
| Loudness range | 4.5 LU | 4.5 LU |
| Master gain | +1.34 dB | +1.18 dB |
| Most limiting | −2.86 dB | −2.7 dB |
| Voice in the mix | −13.9 LUFS | −14.0 LUFS |
| Music against voice, in speech | median −17.6 dB, p95 −14.2; deepest duck −15.3 dB | none |
| End screen (music) | −18.5 LUFS | none |
| Mono | fold −0.04 dB; mono downmix −13.98 LUFS; L/R correlation 0.98 | |

**After AAC:** `out/preview3.mp4` measures −14.0 LUFS, −1.9 dBTP and LRA 4.6 LU, at 216.83 s; its mono downmix measures −14.0 LUFS and −1.9 dBTP. The `moov` atom is at the front (`+faststart`).

**Effects as heard against the voice** (169 placed: 165 of the sheet's 176 cues, 10 silent on purpose, 1 dropped, plus the map's 4 extra cues):

| Class | Median | Range | Count |
|---|---|---|---|
| Story | −13.5 dB | −17.0 to −8.8 | 104 |
| Pops | −24.4 dB | −27.6 to −20.6 | 60 |
| Impacts | −9.5 dB | −9.5 to −9.2 | 5 |

**Story effects louder than −12, on purpose**
- The board's clatter, the running gag: −9.5, 12 times.
- `stare_sting` (−9.0) and `choir_ahh` (−10): small stings.
- The alarm at 5:00 (−11.5), the crunch (−11.0), and the museum's spotlight and choir (−11.8, −11.9).
- The end-screen `page_turn`. It reads −8.8 only because there is no voice there, so it is measured against the floor; it is a peaky card flip, well under the closing chord.
- Two `ding`s in pauses (20.28, 140.06).

**One cue dropped on purpose:** the `ding` on "subscribe" (81.97).

## Preview 2 to preview 3: what changed in the cue sheet

Diffed against the sheet the preview 2 mix used (the Engine's copy, 180 cues): 158 cues are the same, 17 moved or changed, 1 is new and 5 are gone. The beds, silences and sequences are unchanged, except that `room_night` and `suitcase_wheels` (both silent) moved and the duck at 175.9 is gone.

- **Moved:**
  - Q01's timer tick, 18.54 → 17.83: the timer ticks from the moment it lands.
  - Q02's wall board, 42.42 → 39.58: it boots with the hall's wipe.
  - Q07's `shrink_zip` (144.32 → 144.97) and `type_keys` (146.36 → 146.31).
  - Q08's `doors_slide`, 184.00 → 184.98: the ARRIVED TUE board is held 1.5 s before it lifts.
  - Restaged in Q07 at the same times, with new positions on screen: the three step numbers, TODAY, the three step lights, the timer, the scribble, the scales, the notebook and the trainers.
- **New:** a `whoosh` at 138.92, the cut to the desk, which replaces a wipe.
- **Gone:**
  - Q05's `whoosh` at 97.64: the ×40 board no longer lifts, and holds to the wipe.
  - Q07's wipes at 138.92, 141.78, 157.38 and 168.40: these are cuts now.
- **One knock-on effect:** the Q01 tick's word changed from "starts" to "trick". Its variant in the map now matches both words; otherwise it would have fallen back to a plain click.

## Checked against the picture (preview 3)

Every board cue and every restaged action was found frame by frame on `out/preview3_picture.mp4`.

**The board flaps (12 cues)**
- On preview 3 the drop-ins first show 3–4.5 frames after their cues:
  - 13.19 → frame 320, the board's own shot;
  - 54.18 → frame 1305;
  - 73.28 → frame 1763;
  - 96.86 → frame 2329;
  - 119.56 → frame 2873, the board's own shot;
  - 181.26 → frame 4355.
- Q02's wall board is revealed by the hall's wipe at frame 954 (39.75 s), 4 frames after its cue at 39.58.
- With the fixed 2-frame offset the clatter would have led the picture by up to 3 frames, so each of these is in `sync` at its measured frame. So is NOW ARRIVING, which starts to turn at frame 1792.
- DUE TO MONDAY (frame 1823) and ARRIVED (frame 4394) still sit within half a frame of cue + 0.083.
- At 97.44 (×39 to ×40) and 120.02 (NEVER ARRIVES) the board is still cascading in. These keep the offset.
- ×40 is readable from 97.75 and held to the wipe at 99.52. ARRIVED TUE is held from 183.08 until the board rises at frame 4450.

**The restaged chapter 7 and the fix round's other new actions** (all at story level, as heard)

| Action | Frames | Sound | As heard |
|---|---|---|---|
| The 10:00 timer ticks (Q01) | lands at 17.38–17.83; 9:59 at frame 452 (18.83) | tick, tock, once a second, 17.83 to the cut (five) | −14.5 dB |
| The 10:00 timer ticks (Q07) | lands at frame 3430; 9:59 at frame 3433 | tick, tock, once a second from 143.04 until "Write one terrible" (three) | −14.5 dB |
| SHRINK IT, START UGLY, SET UP TOMORROW slide into the tracker | 142.58, 155.58, on "make" | a light card slap (`card_land_*`), an extra cue | −15 dB |
| A step lights, and the one before gets its tick | 141.83, 154.12, 164.40 | a crisp click (`play_click`) | −14 dB |
| You type "It was a Tuesday." | hands on the keys at frame 3506 (146.08), typing to the cut at 148.04 | `typing_taps`, looped | −14 dB |
| You scribble in the notebook | lines fill from 158.68 | a pencil writing (`chalk`) to the cut | −15 dB |
| You lay the notebook down | down at 170.04 | `thud` (earshot book/place) | −13.5 dB |
| You set the trainers on the mat | down at 171.93–171.96 | two soft steps (`step_2`, `step_4`, 0.12 s apart) at 171.94, ahead of the score's kalimba at 171.98 | −12.5 dB |
| WAKE UP AT 5 types into the search bar (Q05) | 94.84–95.49 | `typing_taps`, an extra cue | −16.5 dB |
| The doors open as the ARRIVED TUE board rises | the rise starts at frame 4450 | `whoosh` at 185.38 (it was under the held board) | −13.3 dB |

- The board's clatter stays at −9.5 dB, louder than story level on purpose: it is the running gag, as before.
- Nothing was synthesised. Every sound is from the library; only One Too Many's tick and tock were copied in.
- Each sound alone matched its action against the alternatives that matter:
  - `typing_taps`: "typing on a laptop keyboard" 89 % against a phone screen 11 %. The library's `typing` read as a phone, 86 %.
  - `chalk`: "scribbling with a pencil in a notebook" 99 %.
  - the 1-per-second ticks: "a clock ticking" over 99 %.
  - `thud`: "a notebook laid down on a desk" 95 %.
  - the two steps: "shoes set down on the floor" 98 %. Step 1 and step 3, 0.18 s apart, read as a door knock (62 %).
  - `card_land_2`: "a card slapped down on a table" 95 %.
  - `play_click`: "a box ticked on a checklist" 94 %. `rec_start` read as a camera shutter.

**Stop-downs (the music stem, 100 ms steps)**

| Stop | The music | The picture |
|---|---|---|
| "Except you." (52.40–54.25) | Digital silence. | The hard cut from the ticked checklist to pyjama you on the sofa is at 52.458, 1.4 frames after the band stops. |
| "Due to Monday." (75.75–78.66) | Only the air floor until the sheet's silence at 77.76. | POSTPONED, then the DUE TO MONDAY row, then the AGAIN stamp. |
| "nothing exploded." (177.61–181.27) | Only the air floor, then digital silence 178.84–181.26. | The braced hero at the gate, a single leaf falling. The tracker has faded out at 175.9, before the stop. The board drops in at 181.46, just after the score comes back at 181.27. |
| "Finally," (189.37–191.08) | Only the air floor. | The cut to the glowing Monday you is at 190.21; "Finally" is spoken at 190.48, and the horn comes back at 191.08. |

- The air floor is at about −56 dBFS peak, some 48 dB under the voice.
- Every stop, including "scratch", "stare" and "awkward", holds its whole line.
- Preview 3 moved no stop onto a busy new shot:
  - the narration is unchanged, so the score's anchors hold;
  - the new board shots (13.2, 119.6), the restaged chapter 7 (137.6–175.9) and the held ARRIVED TUE (181.5–185.4) all sit inside running sections;
  - "awkward" (125.09–126.93) is now in the flat, but it is still one frozen grin and a cricket.
- The effects inside the stops are the same as on preview 2: the scratch, the crunch, the stare sting, the flap, the stamp, the freeze, the cricket.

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

Run on the preview 3 mix, with no render running.

**The score's sections, on the music stem**

| Section | Heard as | Score |
|---|---|---|
| 1 | Light Afro-pop | 99 % |
| 2 | Light Afro-pop | 71 % |
| 3, the calm brain | A soft lullaby | 99.5 % |
| 4, the subscribe vamp | Light Afro-pop | 99.5 % |
| 4, the trap | Light Afro-pop | 94 % |
| 5 | Sneaky pizzicato | 89 % |
| 6, the fix | Sincere and steady | 98 % |
| 8 | Ends on a final chord | 90 % |
| The end screen | Ends on a final chord | 92 % |

**Section 7, "he arrives"**
- On the ducked stem it still reads as "a pop song with vocals", 61 % against "warm, hopeful piano music" at 33 %.
- It has no vocals. On `out/score.wav` the same seconds read as warm, hopeful piano at 85 %.
- The duck under continuous speech prints the voice's rhythm on the music; that is what the model hears. Nobody hears the stem alone.

**The narration**
- Every chapter, Q01 to Q09, reads as "a person talking over soft background music" at 97–98 %.
- So do the three busiest 8 s windows (94–98 %) and all 32 story windows (80–99 %; the lowest is the "Except you" stop-down, where 7 % hear no music, as planned).
- Nothing reads as music or effects drowning the voice.

**Key effects** were matched fairly: "talking over music, with X" against "talking over music" and "…with a bell chime", or, in a stop-down, "talking, with X" against "talking alone".
- **New or changed this round:**
  - the timer ticks 99 % (17.8) and 98 % (143.0);
  - the typing 99 %, and the search bar's typing 98 %;
  - the notebook put down 96 %;
  - the tracker's titles 86, 97 and 82 %;
  - the tracker's step lights, as "a small click", 99, 98 and 97 %;
  - the pencil on the checklist 99.5 %;
  - the doors' whoosh 82 %.
- **The trainers on the mat are weak:** "shoes set down" 24 % against plain music 38 % and the bell chime 38 %. Alone they read as shoes at 98 %. The score's kalimba and piano land on the same beat, so the mix moves the steps 40 ms ahead and plays them at −12.5.
- **Unchanged and reading as themselves (52–99.5 %):** the alarm (3), the scratch, the stamp, the zipper, the till, the vault lock, the crickets, the spotlight (4), the stare sting, the choir (2), the kalimba hello and the jar drops (4).
- **The board's clatter reads as itself in 10 of 12 windows** (51–99 %), up from 7 of 12 on preview 2, now that each flap is synced to its frame.
  - The window at 97.04 (the ×40 roll) reads as the score's bell chime 46 %.
  - The window at 183.08 (MON struck) reads as the bell chime 58 %.
  - The chime plays with those flips on purpose.
  - Alone, every flap reads as clattering flaps at 97–100 %.

## Open

- **Section 7 on the stem:** see above. The score itself reads right.
- **The trainers at 171.94:** see above. A louder step would sit above story level. The other choice is to hold the score's kalimba one beat.
- **The picture's tail:** the Engine re-rendered the tail from 137.83 (`out/p3fix/joined.mp4`) with Characters' typing and notebook fixes. `out/preview3_picture.mp4` was not replaced while this mix was made.
  - The Q07 cue times did not change, so the mix holds.
  - When the picture is swapped, re-mux `out/preview3.mp4` (see Rebuild) and measure it again.
- **The `sync` table belongs to this picture.** If the Engine re-times a board or the Q08 lift, re-measure it (asked in `design/REQUESTS.md`).
- **The Engine is asked to put four cues in the sheet** (`tracker_title` ×3, `search_typed`). Until then, `extra_cues` in the sound map places them.
- **Handled in the map:** the duck at 175.9 is gone from the sheet. Bed gaps are not used as silences.
