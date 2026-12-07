# Sound: Your Mum Discovers WhatsApp

The soundtrack has three parts, mixed for YouTube:

- **The voice:** the author's narration, `out/vo/narration.wav` (243.6 s; a 24 kHz recording resampled to 48 kHz).
- **The music:** the series' warm, playful colour made light and universal for an international episode (ukulele, pizzicato strings, a light acoustic guitar, upright bass, brushed percussion, a cheeky clarinet and bassoon; no regional flavour, no vocals); a game-show thinking hold while Mum types; a tender bed for the translation and the three small things; a closing take that ends on its own chord on the end screen; and three comic stop-downs.
- **The effects:** cartoon-clean, the series library plus 37 new ones, led by the MESSAGE card's notification pop. Every phone and app sound is original: no real app's notification, ringtone or keyboard sound.

The video runs 251.6 s; the last 8 s are an end screen with music only. Every sound is named on the narration clock and placed from data, never by hand.

## Build

```
EP=/home/user/leonxlnx/earshot/.venv/bin/python
python3 tools/lyria.py                 # music takes (Lyria 3.5; 7 of 8 requests used)
$EP tools/score_hold.py                # the typing hold, made in code -> audio/score/H1.flac
$EP tools/score_check.py               # listen to the takes: tuning, key, tempo, shape, earshot -> audio/score/check.json
$EP tools/synth_sfx.py --mum           # only this video's new effects -> audio/sfx/*.flac, merged into audio/sfx/plan.json
                                       # (--only a,b renders the named ones; without a flag it re-renders the whole library)
python3 tools/sfx_check.py [names]     # earshot on every effect (or the named ones) -> audio/sfx/check.json
python3 tools/cues_draft.py            # audio/cues_draft.json (the Engine's first sheet's 154 cues) (used only when out/cuesheet.json is missing)
uv run tools/build_mix.py              # -> out/mix/mum_mix.wav, out/mix/stems/{voice,music,fx}.flac, out/mix/report.json
python3 tools/listen_mix.py            # earshot on the beds, the story's windows and the key effects -> out/mix/listen.json
```

- **`build_mix.py`** needs `pyloudnorm`, which the earshot venv lacks, so run it with `uv run`. It reads the Engine's `out/cuesheet.json`, or `audio/cues_draft.json` until that exists; `--sheet PATH` forces either one, and `--out DIR` writes a test mix beside the real one (`listen_mix.py --mix DIR` listens to it). A name the sound map does not know prints as `MISSING`. A mix takes about 1.5 minutes and 3.5 GB of RAM.
- **New in `build_mix.py`:**
  - **The music breathes between lines** (after the review of preview 2: the whole narration is one ducking region, so the bed never rose). Where the narration pauses for 0.6 s or more, the bed comes up 4 dB (rising from 0.1 s after the last word over 0.22 s) and is back under 0.05 s before the next word (`mix.bloom_*`). 32 pauses, most of them 0.6–0.9 s, each reaching the full 4 dB.
  - A cue's `lead_speech` keeps it clear of the next spoken word (the MESSAGE card: at least 0.25 s before "Message", but never more than `max_lead` 0.2 s ahead of the card), and `heard_db` sets one fixed level as heard (the MESSAGE card at −11 dB, every time).
  - A cue's `p.until` (the drum roll until "Okay.", the delete key until "delete?") loops the sound from the map's `loop_from_s` and cuts it there with a `cut_s` fade.
  - The voice takes a steep zero-phase low-pass at 11.8 kHz (`mix.voice.source_lp_hz`). The narration is a 24 kHz recording, and the resampler in `vo_edit.py` leaves faint images above 12 kHz (−44 dB re the voice at 12–13 kHz, where a soxr resample has none). Below 12 kHz the two resamples agree to −41 dB. The voice is full: its band energy below 500 Hz is untouched (high-pass at 70 Hz only), and its 5–11 kHz air is as strong as its 2–5 kHz presence in speech. The source simply has nothing above 12 kHz to lose.
  - The output is `out/mix/mum_mix.wav`. The limiter is at −2.0 dBTP.
- **Memory:** do not run a mix, a render and an earshot batch at the same time (15 GB of RAM, no swap).

Mux over the picture with `-c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart`.

## Files

| Path | What it is |
|---|---|
| `score_plan.json` | The six Lyria takes (prompts, what each came back as), the made-in-code hold, and the five beds (take, transposition, windows, loop, levels, why). |
| `score/T1-T6.mp3`, `score/H1.flac`, `score/*.json`, `score/check.json`, `score/requests.json` | The takes, their sidecars, the listening check and the request ledger. T3 and T6 are not used. |
| `sound_map.json` | Cue names to sounds, levels and classes; the music timeline; the mix settings; aliases for other names. |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json` | The 209 finished effects (48 kHz mono, 24-bit, peak −1 dBFS), with the source and earshot verdict for each. |
| `cues_draft.json` | The draft cue sheet (154 cues, 13 beds and 6 ducks under the Engine's names, anchored to words), used only when the Engine's sheet is missing. |
| `*_i_told_one_person.*` | The last video's sound README, credits and sound map, kept for reference. |

## Music

**The takes.** Seven Lyria 3.5 requests of eight:

| Take | Asked for | Came back | Used |
|---|---|---|---|
| T1 | warm, playful, light: ukulele, pizzicato, guitar, upright bass, brushes, a cheeky clarinet | C major, 103 BPM, +2.0 c; earshot >99 % its description | `main_a` |
| T2 | a second playful bed: pizzicato, guitar, ukulele, clarinet and bassoon, glockenspiel | C major, 103 BPM, +0.7 c; >99 % | `main_b` |
| T3 | one held suspense note | a music-box melody in E-flat | no |
| T4 | tender: nylon guitar, felt piano, soft strings, celesta | G major, 76 BPM, +1.0 c; >99 % "tender, gentle, heartfelt" | `tender` |
| T5 | the close, ending on a held chord | D major, 92 BPM, +3.0 c; a ritardando and a final chord at 59.1 s | `end` |
| T6 | one held tremolo note, again | a C-major melody with timpani | no |
| T7 | a clarinet and a bassoon alone, staccato, tiptoeing (after the review of preview 2) | B-flat major, 99 BPM; >99 % "a clarinet and a bassoon playing playful staccato phrases", AudioSet Clarinet 0.4-0.8 | over the hold, up 5 semitones |

No take has a speech or singing tag in any 8 s window. T2 was also matched in 8 s windows against "a pop song with vocals" and "a person singing": over 99 % instrumental throughout.

**The typing hold** (`H1`, `tools/score_hold.py`). Lyria would not hold a note, so the hold is made in code: a game-show "thinking" hold in E-flat major at 100 BPM, all consonant.
- a wood-block clock, tick-tock on every beat;
- a soft pizzicato tremolo in thirds, ten strokes a second, climbing a step at a time (E-flat/G, F/A-flat at 4.8 s, G/B-flat at 8.4 s), each stroke a little louder;
- a light pizzicato bass every other beat;
- on top, after the review of preview 2, a cheeky clarinet and bassoon tiptoeing in staccato: 12 s of T7, moved up 5 semitones into E-flat with rubberband, at 0.55 of the hold's RMS. Synthesised reeds read 95 % as an organ, and the clarinet inside T1 and T2 is buried under their ukulele.

It rises over 12 s and drops out dead on "OK". With the woodwinds it reads 98 % "comedic suspense music" (dark and tense 1 %, celebratory 1 %), 96 % "playful and quirky", and its top mood is now "triumphant and heroic"; in the mix, 99.5 %. Without them it read 99 % "comedic suspense music" and 59 % "quiz show thinking music, waiting for an answer" against a horror score (6 %) and dark suspense (33 %). The first version (a bowed string ensemble and a pizzicato tremolo on one E-flat) read 98 % "a horror movie score"; a vibraphone, a marimba or a held pizzicato pedal in the same frame read as horror or dark suspense too.

**One key.** Every bed is moved into **E-flat major**, the series' key, so the effects library stays in tune. The shifts are T1 and T2 +3, T4 −4 and T5 +1 semitones, with rubberband (tempo kept), less each take's measured tuning. The new tonal effects are in E-flat too: the MESSAGE card (B-flat5, E-flat6), the typing dots, the glitter, the halo, the boss sting (C minor), the thinking hold.

| Bed | Where |
|---|---|
| `main_a` (T1) | The hook and message one (Q01–Q02), from the take's soft ukulele start. Message three (Q04) from its later section, a downbeat on "Message 3"; under "have you eaten?" the Engine's duck lowers it 10 dB, and it stops dead after "That was the emergency." |
| `main_b` (T2) | Message two (Q03), a downbeat on "Message two". The quick pause (Q05), back on a downbeat on "If your mum has ever sent you", stopping dead on "the final boss". The voice note (Q06), back on a downbeat on "Message four"; the Engine's duck lowers it 8 dB for the kettle, the door and the rice; it eases out after "Anyway, call me." |
| `hold` (H1) | Mum is typing (Q07): the thinking hold from "Mum is typing", ticking and climbing; the Engine's duck hushes it under "One word."; it drops out dead on "OK" |
| `tender` (T4) | It comes in softly under "Mum, what did you type and delete?" as her heartfelt paragraph deletes itself, a downbeat on "But now, let me translate", through the translation, the three small things and "Keep one."; 3 dB softer from "Because one day" to "So your mum discovered", then on to "Now tell me" (Q08–Q10). |
| `end` (T5) | "Now tell me" into the end screen (after the review of preview 2; the tender bed holds through "Keep one" and "…a single one"). Its final chord lands at 247.7 s and dies away by 251.6 s. |

**The comic stop-downs** (null segments of the timeline in `sound_map.json`):

1. After "That was the emergency." (99.2 s): the slump onto the desk, the freeze frame and "Quick pause." in dead air. The music returns on "If your mum…" (101.0 s).
2. On "the final boss" (112.5 s): the 8-bit boss sting in dead air under "…is coming." The music returns on "Message four" (114.4 s).
3. The thinking hold drops out dead on "OK" (164.7 s): "Okay. Four minutes. For two letters." in dead air, with the deflate and the sad trombone. The tender bed begins at 168.4 s.

There is also a breath before the hold, so the MESSAGE 5 card's pop plays on its own (152.2–153.4 s).

## Effects

Each effect is levelled from its loudest 100 ms relative to the narration. `report.json` gives each one as heard: its loudest 400 ms against the voice's 3 s loudness around it.

### New sounds (`tools/synth_sfx.py`, `mum`)

| Sound | What it is | earshot |
|---|---|---|
| `msg_card` | The MESSAGE n card, five times: two round sine pops rising a fourth (B-flat5, E-flat6), with a short damped marimba E-flat6 on the second | 99.5 % "a message notification pop", z +3.1; 62 % "a pleasant notification ding" against 20 % an error sound |
| `buzz_table` | The phone buzzing on the coffee table and the bedside table: earshot phone/vibrate, twice | 100 %, z +4.9 |
| `phone_hop` | The phone hopping: a buzz burst and the phone landing | 99 % |
| `glitter` | Glitter falling from the sky: 26 tiny pings falling through E-flat major pentatonic | 98 %, z +3.4 |
| `forward_whoosh` | The forward, sent flying (earshot send/swoosh) | 99.5 %, z +3.7 |
| `heart_monitor` | "Your heart rate is now a sport": ten B-flat5 beeps speeding up | 92 %, z +3.4 |
| `referee_whistle`, `crowd_cheer` | The scoreboard: a whistle, a crowd cheering (two windows of earshot crowd/cheer) | 57 %; 38 % against 33 % applause, z +3.8 |
| `dial`, `ringback` | Calling: three soft keypad beeps; the ringing tone while you wait | 99.5 %; 98 % |
| `subscribe_press` | SUBSCRIBE pressed: a push button, a round pop and the library's sparkle | 93 % |
| `boss_hit`, `boss_sting` | The final boss: an 8-bit slam; the slam, a falling arpeggio, "dun, dun" and a sagging low chord | 99.5 %; 99 %, z +3.9 |
| `kettle_swell` | The voice note's kettle: 1.2 s of earshot kettle/whistle from its breathy start, lowered 2 semitones, swelling under "kettle," into the pause before "a door" | 95 %, z +4.1 (a window of the full whistle alone read as a scream) |
| `mic_bump` | Mum shouting into the phone: its microphone crackling | 99 % "a phone microphone crackling" |
| `play_click`, `rec_start`, `rec_stop`, `screen_tap` | The voice-note play/pause, the record buttons, screen taps (earshot's mouse, pen and trackpad clicks) | 92–99.5 % "a small button click" |
| `typing_taps`, `typing_dots` | Typing on glass (light key taps); the typing dots (three soft blips E-flat6 G6 B-flat6) | 99.5 %; 82 % |
| `delete_run` | The delete key held: a light key tap speeding up, 0.16 → 0.075 s apart; looped until "delete?" | 100 %, z +3.2 |
| `heart_pop` | The heart under the rose: a round pop and celesta G6 B-flat6 | 85 % |
| `angelic` | The halo ("very blessed", the lemon that cures everything): a harp glissando and a celesta chord, no voices | 99.5 %, z +3.1 |
| `ominous` | "or you will have bad luck": a low pizzicato dun-dun-dunnn | 97 % |
| `sad_trombone` | "Four minutes. For two letters.": a synthesised muted brass wah-wah-wah-waaah | 97 %, z +3.9 |
| `meow`, `cat_hiss` | The waving cat; the chain letter's black cat | 99.5 %, z +4.9; 55 % |
| `retro_pop` | The 1998 word art: an 8-bit pickup | 99.5 %, z +6.2 |
| `soft_chimes`, `glow` | The second language hiding in the messages; a soft glow | 83 %; 99.5 % |
| `heartbeat_1`, `jar_drop` | One lub-dub ("the one that stops your heart"); a card dropped into the comments jar | 80 %; 98 % |
| `keep_note` | "Keep one": one soft felt-piano E-flat5 as the star lands on the voice note (in place of the success ting, after the review) | 99.5 % "a single soft piano note" |
| `cheer_burst` | The cheer cut to 1.1 s to fit the pause after "sport."; not used: every 1.1 s window read as applause or screaming | 18 % against 77 % applause |
| `dawn_birds` | The bedroom at dawn: a robin outside, low-passed and distant | accepted fail (below) |
| `thunder_small`, `hug_rustle` | Last week's forward under a small storm; hugging the phone | accepted fails (below) |

**Variants that lost** to earshot, and were replaced:

| Variant | Read as |
|---|---|
| The MESSAGE card as a marimba pair over a vibration buzz; pairs on FM bell, kalimba, glockenspiel, music box, glass pluck; earshot's notify/lift, notify/pair, notify/motif and coin/bright | A doorbell (up to 97 %) or an error sound |
| A band-passed air sweep with a tonal flick as the forward | A laser (72 %) |
| A soft tap with a tonal blip as the clicks | A water drop (87–94 %) |
| Fingertip and tone taps as typing | Popcorn popping |
| The delete run at 0.13 → 0.04 s | A machine gun or a drum roll |
| One window of the crowd cheer | Applause (85–99 %) |
| A bell on the SUBSCRIBE press | A doorbell (70 %) |
| Every thump as the mic bump (synthesised, earshot tap/fingertip, thump/soft) | A kick drum (99 %) |
| The cat's first take | A dog whining |
| The robin dry, or the library's synthesised chirps | A record scratch (64–94 %) |
| Synthesised string ensembles, earshot's string pad, a marimba roll, a vibraphone roll, and the first bowed-ensemble hold as the typing hold | A synth pad, a horror score (up to 98 %) |

**Accepted fails** (`sfx/check.json`; the ear decides):

| Sound | earshot |
|---|---|
| `dawn_birds` | 40 % "birds chirping in the morning" against 44 % a record scratch (z +3.8: its top description is "birds singing in the morning"). A bed 26 dB under the voice, under a 6 dB music duck |
| `thunder_small` | 21 % against 73 % a drum roll (z +2.1); thunder/crack and explosion/far read as an explosion |
| `hug_rustle` | 47 % "clothes rustling" against 51 % a whoosh |
| The library's old fails | As in `README_i_told_one_person.md` |

### The Engine's cue sheet

- **The names:** 166 cues and 13 beds, all mapped (aliases in `sound_map.json`). Nothing prints `MISSING`.
- **162 cues play.** Silent on purpose:
  - `boss_rumble` and `boss_sting`: the boss sting starts on `boss_slam` ("final") and holds its sagging low chord under "is coming."; three hits in 0.7 s would be too many.
  - `suspense_riser`: the thinking hold is the riser.
  - The `ding` on "subscribe": the SUBSCRIBE press carries its own sparkle.
- **Beds:**
  - `dawn_birds`: the robin, 26 dB under the voice.
  - `clock_tick_loop`: One Too Many's tick-tock, 22 dB under.
  - `kitchen_room`: silent on purpose. The voice note's kitchen is told by its kettle, its door and its creak.
- **Into the pauses, raised** (after the review: earshot did not hear them over the voice):
  - the meow moves into the pause after "cat." (44.0 s), about 10 dB under the voice as heard;
  - the crowd cheer moves into the pause after "sport." (91.8 s; the whistle stays on the word), lifted to 8 dB under;
  - the kettle swells under "kettle," into the 0.33 s pause before "a door", 10 dB under;
  - the door bangs in the pause after "door," (127.9 s), not under the word.
  `after_speech` now finds the first pause of at least 80 ms, so a 10 ms dip inside a word no longer counts.
- **Mapping notes:**
  - `msg_in` (the messages arriving, 8 times) is the library's `receive`; `group_ping` is `notify`; `family_aww` is the chat flurry (pings, no voices).
  - `groan` and `squint_groan` are soft huffs, and `soft_gasp` a quiet gasp in the pause after its word.
  - `freeze_frame` is a camera shutter, `pause_click` the play/pause click, `fast_forward` the clock spin.
  - `sip` is the cartoon gulp, `strike` a marker stroke, `thinking_whirr` the computing blips.
  - `card_flick` (the six comment cards) is a card slap, `key_tap` a screen tap, `heart_float` three soft rising pops.
  - `drum_roll` and `keyboard_delete` loop until the sheet's `until`.
  - The MESSAGE cards: the Engine moved each card 0.35 s earlier. Three now land 0.23–0.26 s before "Message"; cards 2 and 4 still sat 0.07–0.08 s before it, so their chime moves a further 0.18 and 0.17 s ahead of the card. All five play at −11 dB as heard.
  - `star_ting` (the star landing on "voice note", 227.1 s) is the soft piano note.

## The mix (`out/mix/report.json`, on the Engine's final cue sheet of 166 cues)

| Measure | Value |
|---|---|
| Integrated loudness | **−14.0 LUFS** |
| True peak | **−2.0 dBTP** (sample peak −2.0 dBFS); after an AAC 256 kbps encode, −14.0 LUFS and a −1.7 dBFS peak |
| Loudness range | 3.7 LU |
| Voice | High-pass at 70 Hz, the image filter at 11.8 kHz, a gentle 2:1 compressor (at most 4.9 dB); −14.0 LUFS in the mix |
| Master | +1.4 dB of gain; the true-peak limiter does at most 2.4 dB, on the loudest syllables. The stems take the same gain curve, so they sum to the mix |
| Music under the voice | Median **15.4 dB under** (3 s windows inside speech; p95 12.5). By bed: main_a 15.1, main_b 15.2, hold 15.4, tender 15.8, end 16.1. Up 4 dB in the 32 pauses of 0.6 s or more |
| End screen | Music at −19.9 LUFS (about 6 LU under the speech); the final chord rings out to 251.6 s |
| Stereo, mono | 48 kHz stereo. The voice is centred and the music stays stereo. Effects are panned by their cue's x, at most ±0.3. Mix L/R correlation 0.988; the mono downmix is −14.01 LUFS against −14.0, with no cancellation |

**Effects as heard, by class:**

| Class | As heard re the voice | Count |
|---|---|---|
| Impacts and gag hits (the boss sting, the ominous dun-dun-dunnn) | Median **−9.0 dB** (−9.2 to −8.8) | 2 |
| Story effects | Median **−13.7 dB** (−17.7 to −8.1; the cheer, the kettle and the meow raised to −8 to −10; the MESSAGE card fixed at −11) | 99 |
| Pops, swishes, card lands, ticks | Median **−22.2 dB** (−26.8 to −19.7) | 61 |

The quietest story sounds are soft on purpose: the groan at 6 a.m. (−17 dB), the soft heartbeat as Mum holds the phone to her heart (−17 dB), the arriving message as you call first (−17 dB).

**earshot on the mix** (`out/mix/listen.json`, on the final mix):

- **The voice:** every story window and the three busiest 8 s windows read 84–100 % "a person talking over soft background music". "Loud sound effects drowning out a voice" is under 1 % everywhere. "Music drowning out a voice" is 16 % under the heart monitor and scoreboard (90–99 s) and under the kettle and the door (125–133 s); it is 0.5–4 % elsewhere.
- **The beds** (on the music stem):
  - `main_a` 99–99.5 %, `main_b` 94–98 %, `tender` 89 %, `end` 100 %; no singing or choir anywhere.
  - The thinking hold, with its clarinet and bassoon, reads 99.5 % "comedic suspense music".
  - The quick-pause stretch of `main_b` (101–112.5 s) reads 68 % "a pop song with vocals" on the ducked stem, though that window of the raw take reads over 99 % instrumental.
- **The end screen** reads 97 % "warm, gentle music ending on a final chord".
- **The key effects over the voice** (the effect against plain talking over music):

  | Effect | Read |
  |---|---|
  | The MESSAGE card, now clear of "Message" | 72–100 %, every card (18–99 % before) |
  | The heart monitor, the boss sting, the delete run, the jar drops | 94–99.5 % |
  | The door, after "door," | 85 % |
  | The kettle, swelling into the pause | 56 % |
  | The crowd cheer, in the pause after "sport." | 9 %, at 8 dB under the voice as heard |
  | The meow | 2 %: its window now also holds the MESSAGE 2 card, which moved into the same pause |

  As in the last three videos, earshot does not pick most short sounds out of continuous speech. The ear decides.

## For a human ear

1. **The MESSAGE card pop,** five times (16.4, 44.9, 72.4, 114.1, 152.0 s). Is it a pleasant phone notification every time, never a doorbell?
2. **The thinking hold** (153.4–164.7 s). Does it read as a playful game-show wait with the clarinet and bassoon, and does the cut on "OK" land?
3. **"Keep one"** (227.1–236.9 s): the one soft piano note on the star, the tender bed held to "Now tell me". Is it quiet enough, and is the end take's entry on "Now tell me" warm rather than a swell?
4. **The music between lines:** does the 4 dB lift in the pauses breathe, or pump?
5. **The three stop-downs:** after "emergency" (99.2 s), the boss (112.5 s), "Okay." (164.7 s). Do they land as jokes?
6. **The key moves.** T4 goes down 4 semitones, T1 and T2 up 3. Listen for rubberband's softening on the guitar and strings, and for the crossfades at 45.4, 72.7 and 229.0 s.
7. **The quick-pause stretch** (101–112.5 s), which earshot files under pop on the stem: is it still the light playful bed?
8. **The scoreboard** (91.4–93.4 s): the referee's whistle and the crowd. Does the cheer read as a cheer, not applause? And **the kettle** (126.7 s), now swelling into the pause before "a door", and **the door** after the word (127.9 s): are they loud enough, or too loud?
9. **The dawn robin** (18–20.8 s), which earshot hears as near a record scratch when dry, and the **thunder** (57.2 s), which it hears as a drum roll.
