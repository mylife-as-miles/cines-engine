# FOOTHOLD · KNOCK TWICE part 1: the sound (cue sheet)

Take A and take B joined end to end. B starts at A's exact length, 1081 frames / 24 = **45.041667 s**. The whole runs 2162 / 24 = **90.083333 s** (4,324,000 samples at 48 kHz).

The soundtrack is all free and local:
- effects from Stable Audio 3.0 Small SFX through audio.cpp, on CPU with `--threads 2`;
- beds and sub layers built with numpy;
- the two spoken lines from take A's own vocal stem.

There is no music and no narrator, and none of the video models' other audio is used.

**Build it** (from `ai-film/mutant-world/`, with earshot's Python):

```
PY="/root/leonxlnx/earshot/.venv/bin/python -I"
$PY audio/separate_voice.py TAKE_A.mp4 audio/gen/A_vocals.flac   # Demucs htdemucs_ft vocals, once (~100 s)
$PY audio/build_mix.py gen                                       # the Stable Audio takes (~20 s each), cached
$PY audio/build_mix.py mix --a TAKE_A.mp4 --b TAKE_B.mp4 --out MW_part1_mix.wav
$PY audio/build_mix.py original --a TAKE_A.mp4 --b TAKE_B.mp4 --out MW_part1_original_audio.wav
$PY audio/build_mix.py cues --a TAKE_A.mp4                       # the table below
EARSHOT_THREADS=2 $PY audio/check_sounds.py WORKDIR [NAME ...]   # earshot on each cut -> audio/check.json
```

The mix is deterministic: the seeds are in `sfx_plan.json` and the beds are seeded. `audio/gen/` is ignored by its own `.gitignore`, so no audio is committed.

## The plan

**Bed.** One continuous bed runs from frame 0 to the last frame, across the join. It has three numpy layers:
- wind across the field from screen right, as two noise bands under a ±4 dB gust envelope;
- crushed-grass hiss;
- the far city at screen left: a low hum and sparse far crackles.

An air floor (60–900 Hz noise) sits under everything, so the mix never goes digitally dead. The bed is not reset at the join; B opens on the same wind.

Take A's prompt writes a silence at 44.0. The bed carries on through it instead, and B's own wind cut at B 2.0 does the job. A far tram on the elevated line (A 39.6 → B 1.8) also crosses the join, to tie the two takes together.

**Silence where the picture asks.** The bed's dB moves, from `bed_points()`:

| Film time | Move | Why |
|---|---|---|
| 0:00–0:02.5 | −60 → −6 → −2 → 0 | comes in under itself (the seeded wind opens on a gust) |
| 0:06.05–0:10.6 | −3, then −8 under the whisper | A cut 2, down at ground level; Lucy's line |
| 0:26.5–0:28.1 | −5 | under Gaku's line |
| 0:28.95–0:29.75 | −15 | the neck crack, then silence |
| 0:46.74–0:47.04 (B 1.70–2.00) | +1 → −22 | B's wind falls to near silence |
| 0:48.12–0:48.25 (B 3.08–3.21) | −45 | the yellow impact frames, left silent (only the air floor) |
| 0:48.6–0:53.5 (B 3.6–8.5) | −16 → −5 → −4 | the bed comes back as the clods fall |
| 1:09.4–1:11.1 (B 24.4–26.1) | −7 | the fence |
| 1:12.0–1:15.1 (B 27.0–30.1) | −14 | after the HIT |
| 1:15.3–1:19.4 (B 30.25–34.4) | −19 | near silence on her face: one drip |
| 1:19.5–1:24.6 (B 34.5–39.6) | −10 | the oil, the orbs |
| 1:24.8–1:30.08 (B 39.75–45.0) | −3 | the standoff: wind and one slow wet creak |

**Dialogue.** HTDemucs htdemucs_ft (the vocals specialist, shifts 2) separates take A's audio. `audio/separate_voice.py` writes the vocal stem to `audio/gen/A_vocals.flac`. Only two windows of that stem are used, each with a 40 ms fade in and a 120 ms fade out. Everything else in the stem stays out, including Lucy's breaths at about 4.0, 5.0–5.5, 12.0–12.5, 18.0–18.5 and 22.5–24.5 s.

| Window (A time) | Line | Whisper medium on the stem | Whisper medium on the final mix |
|---|---|---|---|
| 9.05–10.40 | LUCY 聞こえたよ | 9.04–9.9 | 聞こえたよ, 9.28–10.20 |
| 26.45–28.15 | GAKU まだ立つ気か | 26.72–28.24 | まだ立つ気か, 26.74–28.04 |

## Drawn times versus written times

The times below were read off the picture: contact sheets, frame differences and crops. Where they differ from the prompts, the drawing wins.

**Take A**
- **Knocks.** The first pair is drawn at 6.42 and 6.79, read from the hatch wall's motion. The second pair is not drawn, so it keeps the prompt's times, 38.4 and 39.0.
- **Lucy's taps** are at 7.79 and 8.25. The second is weaker.
- **Fist.** The smear runs 13.17–13.5 and the hit drawings 13.625–13.71, so the punch is placed at 13.62.
- **Kick.** The smear runs 14.3–14.6 and the hit frames 14.917–15.0.
- **Stab** at about 18.70. The shard stays in his hand, so there is no landing sound.
- **Neck jerk** at 28.83.
- **Fling** at 30.05–30.35.
- **Landing:** shoulder 30.83, hip 30.92, hand 31.08.

**Take B**
- **Wind cut** at 2.0.
- **Pebbles** appear at **3.00**, not the written 2.4.
- **Yellow impact frames** at 3.083–3.167; colour is back at 3.208.
- **Cords tear** at 9.62–9.95.
- **Leg taps** at **10.62, 11.00, 11.21 and 11.50**, not 10.5, 11.0, 11.5 and 12.0.
- **Whip** drawn at **23.54–23.96**, smear 23.79–23.88, not 23.1. It is placed to peak at about 23.80.
- **Tips** contact at **24.375**, not 24.1. White frames at 24.417–24.542.
- **The fence** bends from 24.6 to 26.1.
- **Not drawn: ploughing and rib pops.** In cut 8 he stands almost static, and no ploughing or rib pops are drawn. They are kept anyway, faint (−18 to −20).
- **The breath at 20.4** shows no motion. It is kept.

## The cues (film clock)

The gain is in dB on a cut peak-normalised to −1 dBFS, before the master gain of +19.4 dB. Sources are named by take and seed, with the prompts in `sfx_plan.json`. The beds, `blast_sub` (62 → 31 Hz over 1.8 s) and `hit_thump` (95 → 42 Hz over 0.6 s) are numpy.

| Time | Picture | Cue | Source | Gain |
|---|---|---|---|---|
| 0:04.30 | A 4.2: her left palm presses the mud | mud_press | Stable Audio `mud_hand` s121 | -22 |
| 0:05.10 | A 5.1: her right fingers give way in the mud | mud_give | Stable Audio `mud_hand` s121 | -27 |
| 0:06.42 | A 6.42: first knock inside the hatch (dust lifts off the paint) | knock1 | Stable Audio `hatch_knock_b` s1101 | -19 |
| 0:06.79 | A 6.79: second knock inside the hatch | knock2 | Stable Audio `hatch_knock_b` s1101 | -20 |
| 0:07.79 | A 7.79: her left knuckles tap the hatch | tap1 | Stable Audio `knuckle_tap_b` s1111 | -18 |
| 0:08.25 | A 8.25: second tap, weaker | tap2 | Stable Audio `knuckle_tap_b` s1111 | -22 |
| 0:10.30 | A 10.30: his bare foot plants beside her hand | foot1 | Stable Audio `foot_mud` s131 | -17 |
| 0:11.20 | A 11.0-12.2: she pushes up onto one knee | mud_push | Stable Audio `mud_hand` s121 | -23 |
| 0:13.05 | A 12.8-13.5: the fist comes in one stretch smear | whoosh_fist | Stable Audio `whoosh_fist` s141 | -21 |
| 0:13.62 | A 13.62 HIT: his knuckles meet her cheek (hit drawings 13.62-13.71) | punch | Stable Audio `punch_crack` s151 | -18 |
| 0:14.48 | A 14.3-14.9: the kick, a smear of three feet | whoosh_kick | Stable Audio `whoosh_fist` s141 | -21 |
| 0:14.92 | A 14.92 HIT: the kick lands (hit drawings 14.92-15.00) | kick | Stable Audio `kick_thud` s161 | -17 |
| 0:15.88 | A 15.9-16.9: she lands and skids through the mud | skid | Stable Audio `mud_skid` s171 | -19 |
| 0:17.70 | A 17.6-18.4: she pushes up onto her knees | mud_rise | Stable Audio `mud_hand` s121 | -25 |
| 0:18.25 | A 18.25: his stride as he overtakes her | foot2 | Stable Audio `foot_mud` s131 | -18 |
| 0:18.70 | A 18.70: the stab below her ribs | stab | Stable Audio `stab` s181 + `oil_stretch` s381 | -19 |
| 0:19.45 | A 19.4: he pulls the steel out (he keeps it in his hand) | pull | Stable Audio `wet_creak` s231 | -22 |
| 0:22.62 | A 22.6-23.6: her sneakers drag two furrows as she is lifted | heel_drag | Stable Audio `heel_drag` s191 | -17 |
| 0:28.83 | A 28.83: the sideways jerk, a dry crack, then silence | neck | Stable Audio `neck_crack` s201 | -17 |
| 0:29.98 | A 30.0-30.35: he flings her down to screen right | whoosh_fling | Stable Audio `whoosh_fist` s141 | -20 |
| 0:30.83 | A 30.83: her shoulder strikes the mud (from above) | land | Stable Audio `body_land` s211 | -17 |
| 0:30.94 | A 30.92: her hip | land_hip | Stable Audio `foot_mud` s131 | -19 |
| 0:31.08 | A 31.08: her limp left hand | land_hand | Stable Audio `mud_hand` s121 | -21 |
| 0:31.12 | A 31.1-32.6: the sheet of mud rains back over her | mud_rain_a | Stable Audio `mud_rain` s221 | -17 |
| 0:38.40 | A 38.4: two knocks again inside the hatch (not drawn: the prompt time) | knock3 | Stable Audio `hatch_knock_b` s1101 | -20 |
| 0:39.00 | A 39.0: second knock | knock4 | Stable Audio `hatch_knock_b` s1101 | -21 |
| 0:39.60 | A 39.6-B 1.8: one far tram on the elevated line, carried over the join | tram | Stable Audio `tram_far_b` s1241 | -21 |
| 0:43.50 | A 43.5-44.1: the knot moves under her jacket, a faint wet creak | knot | Stable Audio `wet_creak` s231 | -21 |
| 0:48.04 | B 3.00: the pebbles snap in to her spine (drawn at 3.0, written 2.4) | pebbles | Stable Audio `pebble_tick` s251 | -18 |
| 0:48.25 | B 3.21: colour back, the earth blasts up (impact frames 3.08-3.21 silent) | blast | Stable Audio `blast` s261 | -16 |
| 0:48.25 | B 3.21: sub-bass drop under the blast | blast_sub | numpy | -24 |
| 0:49.34 | B 4.3-8.5: clods and spray rain back, the last ones by 8.5 | clods1 | Stable Audio `mud_rain` s221 | -17 |
| 0:51.64 | B 6.6-8.5: the last clods | clods2 | Stable Audio `mud_rain` s221 | -19 |
| 0:54.24 | B 9.2-9.6: stitches pop along her spine | stitches | Stable Audio `cords_tear` s271 | -20 |
| 0:54.66 | B 9.62-9.95: four cords tear out of her back | tear | Stable Audio `cords_tear` s271 | -18 |
| 0:55.66 | B 10.62: a leg tip tests the mud | tip1 | Stable Audio `leg_tap` s281 | -19 |
| 0:56.04 | B 11.00: the second | tip2 | Stable Audio `leg_tap` s281 | -19 |
| 0:56.25 | B 11.21: the third | tip3 | Stable Audio `leg_tap` s281 | -19 |
| 0:56.54 | B 11.50: the fourth | tip4 | Stable Audio `leg_tap` s281 | -19 |
| 0:56.74 | B 11.7-15.0: the legs lift her, joints creaking | creak_lift | Stable Audio `joint_creak` s291 | -16 |
| 0:57.74 | B 12-15: hooked feet stepping beneath her | step1 | Stable Audio `leg_tap` s281 | -22 |
| 0:58.59 |  | step2 | Stable Audio `leg_tap` s281 | -23 |
| 0:59.39 |  | step3 | Stable Audio `leg_tap` s281 | -24 |
| 1:00.14 | B 15.0-18.3: the legs straighten; hips, then shoulders, then the black tissue | creak_rise | Stable Audio `joint_creak` s291 | -17 |
| 1:03.58 | B 18.54: her chin lifts, first jerk | jerk1 | Stable Audio `wet_creak` s231 | -22 |
| 1:04.08 | B 19.04: second | jerk2 | Stable Audio `wet_creak` s231 | -23 |
| 1:04.71 | B 19.67: third | jerk3 | Stable Audio `wet_creak` s231 | -22 |
| 1:05.39 | B 20.4: one strained breath (shoulders barely move) | breath | Stable Audio `breath` s301 | -18 |
| 1:05.89 | B 20.8-21.7: the legs turn her on him | creak_turn | Stable Audio `joint_creak` s291 | -17 |
| 1:06.84 | B 21.8: the rear legs brace, hooks biting mud | hooks | Stable Audio `leg_tap` s281 | -19 |
| 1:07.44 | B 22.3-23.1: the front pair coil back | creak_coil | Stable Audio `wet_creak` s231 | -19 |
| 1:08.54 | B 23.5-23.95: the whip, smear and drybrush crescent at 23.8 | whip | Stable Audio `whip_rush` s311 | -18 |
| 1:09.42 | B 24.375 HIT: both tips strike his back (drawn 24.375, written 24.1) | hit_crack | Stable Audio `punch_crack` s151 | -16 |
| 1:09.46 | B 24.42-24.54: white impact frames; the bass thump | hit_thump | numpy | -23 |
| 1:09.46 | B 24.42: the blow into his body | hit_body | Stable Audio `kick_thud` s161 | -20 |
| 1:09.69 | B 24.6-26.1: the legs drive on, the steel fence buckles, bolts ping, metal screams | fence | Stable Audio `fence_tear` s341 | -20 |
| 1:12.66 | B 27.6-28.2: his feet end two furrows in the mud (not drawn sliding) | plough | Stable Audio `mud_plough` s351 | -18 |
| 1:14.04 | B 29.0: a rib knocks back into place (not seen in the drawing) | pop1 | Stable Audio `bone_pop` s361 | -19 |
| 1:14.34 | B 29.3: the second | pop2 | Stable Audio `bone_pop` s361 | -20 |
| 1:18.59 | B 30.1-34.4: near silence on her face; one drip of oil in the hold | drip | Stable Audio `oil_drip` s371 | -20 |
| 1:19.49 | B 34.4-35.6: a bead of oil stretches on a thread | oil_stretch | Stable Audio `oil_stretch` s381 | -16 |
| 1:20.62 | B 35.6: the bead pinches free | drip2 | Stable Audio `oil_drip` s371 | -18 |
| 1:20.74 | B 35.7-39.6: dozens of orbs sag, sway and touch | orbs | Stable Audio `orbs` s391 | -15 |
| 1:22.74 | B 37.7: one flattens into a cleaver | cleaver | Stable Audio `orbs` s391 | -18 |
| 1:23.54 | B 38.5: another draws out into a spear | spear | Stable Audio `oil_stretch` s381 | -18 |
| 1:25.24 | B 39.7-45.0: the standoff; a slow wet creak of oil | oil_creak | Stable Audio `wet_creak` s231 | -19 |

**Two layered sounds.** These are the `LAY` entries in `build_mix.py`:
- `stab` is the dull blow from `stab` s181, with a short wet give from `oil_stretch` s381 on top.
- `pebbles` is three clicks from `pebble_tick` s251, 45 and 110 ms apart.

**Three retakes.** Each moved the seed by +1000, after earshot heard the first takes as something else:
- `hatch_knock_b` s1101: s101 was heard as a drum hit;
- `knuckle_tap_b` s1111: s111 was heard as footsteps or a clock tick;
- `tram_far_b` s1241: s241 was heard as an airplane overhead.

The old takes are marked `note` in the plan, and `gen` skips them.

## What earshot heard

`audio/check.json` holds earshot's forced choice on every cut, played as the mix plays it, after 0.25 s of silence. The two knock pairs are also tested as the film plays them. The pass rule is sound.md's: z ≥ 3 and beating every alternative, or p ≥ 0.6 and at least twice the best alternative.

**58 of 69 pass**, including the bed (`_wind`: p 0.80 against white-noise hiss 0.19). A fail is evidence, not a veto. The 11 that fail:

| Cut | Asked | Score | Best alternative | Decision |
|---|---|---|---|---|
| knock1–4, alone | a muffled knock on a thick steel door | z 3.1–3.4, p 0.03–0.11 | a drum hit 0.87–0.97 | Kept. Any single knock, earshot's own `door/knock` included, reads as a drum hit. As the pairs the film plays, both pass: 0:06 z 3.89 p 0.77, 0:38 z 4.04 p 0.81. |
| tram | a distant train passing | z 2.05, p 0.14 | an airplane overhead 0.48 | Kept: it is far, low-passed at 2.5 kHz, at −21 under the wind. Retake s1241 reads closer to a train than s241 did (airplane 0.81). |
| tear | flesh tearing wetly | z 3.62, p 0.06 | paper ripping 0.83 | Kept: strong for its own words. A low-passed, slowed version still read as paper. |
| stitches | flesh tearing wetly | z 1.91, p 0.01 | paper ripping 0.87 | Kept: a 0.45 s tick under the tear. |
| pop1, pop2 | a bone popping | z 2.5–2.7, p 0.28 / 0.58 | a knuckle cracking 0.71 / 0.41 | Kept: a knuckle crack is a bone pop, and neither is drawn. |
| blast_sub, hit_thump | a deep low boom | z 3.07 / 2.54 | a bass note 0.99 / 0.90 | Expected: these are the numpy sub layers under the blast and the HIT, never heard alone. |

The fails on earlier versions, and what fixed them:
- the stab read as a footstep: fixed by the wet layer, now p 0.90;
- the pebbles read as a lighter flick: fixed by the three-click cluster, p 0.80;
- foot1 read as a punch: fixed with another hit from the take, p 0.77;
- tips 2 and 4 and steps 2 and 3 read as water drops: fixed by a 3 kHz low-pass, and some slowed, p 0.75–0.99;
- the taps: fixed by the retake, p 0.91 and 0.95.

The whole-mix `earshot timeline` tags the bed as "ocean waves", "white noise" and "rain". On its own, the bed reads as wind (above). That is for a human ear to judge.

## Loudness

The master is gain to −16 LUFS integrated, then a 4× oversampled true-peak limiter (3 ms look-ahead, 80 ms release) with a −2.0 dBTP ceiling. The gain step repeats until it holds.

| Measure | Value |
|---|---|
| Integrated (ffmpeg `ebur128=peak=true` and `earshot measure`) | −16.0 LUFS |
| True peak | −2.0 dBTP |
| Sample peak | −2.0 dBFS, no clipped samples |
| LRA | 6.3 LU |
| Master gain | +19.4 dB |
| Limiter, largest gain reduction | 6.3 dB, on the blast's first 0.4 s |
| Other big hits | HIT stack 5.8, hooks 5.2, the rest of the hits 4–5 dB |
| Time with gain reduction | more than 3 dB: 2.0 % of the film (about 1.8 s), all on hit attacks; more than 1 dB: 9.0 % |
| Mono downmix | −17.8 LUFS |
| L/R correlation | 0.34 |

Short-term (3 s):
- the bed in A runs about −16 to −18 LUFS;
- the fights reach −13;
- B's near-silence on her face drops to −31 to −35.

Momentary maxima:

| Moment | LUFS |
|---|---|
| the blast | −10.0, the loudest event |
| the fence | −11.0 |
| Gaku's line | −11.6 |
| Lucy's whisper | −13.3 |
| the HIT itself | −15 |

**What −16 costs this film.** The film is sparse: two short lines, hits a few frames long, and a continuous field. So the bed carries most of the integrated loudness, and a −16 master puts the wind at about −17 LUFS short-term.

A quieter wind does not fix this. It only raises the master gain, so the hits would need 8–10 dB of limiting to make up the difference. Sound.md says to rebalance rather than limit more than about 3 dB. The balance here:
- the hits come down 10–14 dB from their first design;
- the textures go up about 3 dB;
- the wind's gust range is narrowed, so no gust measures like the blast;
- the hardest attacks take 4–6 dB of limiting.

If the author prefers a quieter wind and more open hits, a −19 LUFS master (like TWELVE and WoH) needs no change but the target in `build()`.

## For a human ear

- Does the wind read as wind at this level, not surf or hiss?
- Is the blast big enough after the silent yellow frames?
- Is the HIT hard enough with 5–6 dB of limiting?
- Do the knocks read as steel?
- Should the faint ploughing and rib pops, not drawn, stay or go?
