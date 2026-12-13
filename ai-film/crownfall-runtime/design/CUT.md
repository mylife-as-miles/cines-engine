# Crownfall: King of Kings, the RUN:TIME cut (90 s), a musical

*Third version, 12 December 2026. The author's brief still stands: "It will be mostly musical, the ending part of the original movie, the war between Solforiz and Aethelgard... the song is emotional... We start with the ending of the fight... In the middle Solforiz is destroyed and we see the massive fleet of Kwind-09 and Korvenia. And we see Cael's hand shaking, with his man saying 'We started this, let's end this': that's when the musical will end." This version takes the author's direction "Monumental Mythological Realism" (`VISUAL_BIBLE.md`) and their notes on the night test: "Witness the war → Experience the war → Understand the devastation", night for Beat 1 and dawn for Beat 2. The first version (the open hand, the envoy's world) and the second ("Troy burns", a red dawn, a violet ward) are in this file's git history.*

This file is the cut's clock and shot list. The look is in `VISUAL_BIBLE.md`; people, places, wardrobe and every word given to the model are in the six generation prompts (`prompts/G1…G6`, built by `tools/build_shot_prompts.py`; the two beat prompts they came from are in `prompts/archive/`), which win where anything here disagrees. **Since 12 December, 22:00 UTC, the film is six generations, not two:** G1 (film 0:00–0:05), G2 (0:05–0:11), G3 (0:11–0:15), G4 (0:15–0:44, five shots), G5 (0:50–1:00, the ruined kingdom then the world from orbit) and G6 (0:44–0:50 and 1:00–1:26.5, seven shots and the three lines). The clock below is unchanged; the beat sections below still describe some shots as they were before the author's notes on the previs (the shadow, the fleet over the ruin, the raised hand), and the `SHOTS` list in `tools/approval_sheet.py` has them as they are now. The same shot list drives the approval page (`tools/approval_sheet.py`, `SHOTS`).

## The rules this cut is made for

- One video, 45 to 90 s, horizontal or square: **90.0 s at 21:9**, delivered 2.35:1.
- Higgsfield models only; music, voices and dialogue AI-generated. **The song is the author's** ("L'Échiquier de Sang", 2:33); the author has said it stays.
- **A green colour somewhere in the film**: **Solforiz's sacred green** (#2A7A50), its banners, its soldiers and Liora's stole. Solforiz only.
- Entries close 13 December 2026, 12:00 UTC. The author posts the film on X and submits the link.

## The shape

The song carries the film from its first second to the captain's line, then stops dead; the ending plays in its own sound.

| Film | What is heard | What is seen |
| --- | --- | --- |
| 0:00–0:44 | The song's opening verse (in at 0:00.7), then its build from 0:24. | **Beat 1, the war, at night.** Cael alone; the war from above; the descent; among the soldiers; the last salvo through his open hand; the city burning; the last civilians; the fall of the Crown. |
| 0:44–1:16 | The song's peak. | **Beat 2, the fleet, at dawn.** The shadow over both armies; the fleet; Liora's mirror and the ward; his face; his shaking hand. |
| 1:16 | The song stops at its own drop. | **The captain: "We started this. Let's end this."** |
| 1:16–1:26.5 | No music: breath, cloth, wind, the cry. | The hand closes; "Raise the banners." (1:19.0); the banners open down both rows; "Vael-bryna!" (*Burn the sky!*, 1:21.8). Cael does not turn. |
| 1:26.5–1:30 | A lock closes; one engine stroke (if the author wants the sounds). | CROWNFALL: KING OF KINGS. |

**The song edit** (free, `tools/make_music.py`): the song enters at film 0:00.7; its opening verse (song 0:00 to 0:23.63, a section boundary on a bar line) is joined on the beat to the build (song 0:52.00), then plays through the peak to the drop at song 1:43.55, which lands at **film 1:15.9**, where the author wants the music to end. The second verse (song 0:23.63 to 0:52.00) is left out. The times were measured (sections, beats, the vocal band), not heard; the join is listened to before the picture is cut to it.

**Three hand frames, one composition:** only his right hand and bandaged forearm, rising from the bottom edge, seen from behind (no head, shoulder or collar): the back of the hand to us, fingers up and apart, thumb toward frame left, the distance readable beyond it. Beat 1 shot 5, the hand open before the Crown and the guns; Beat 2 shot 5, the hand open and trembling before the fleet; Beat 2 shot 7, the hand forced shut. The second test gave the hand over his shoulder; whether that is better is the author's call.

## Beat 1, the war, at night (generate 45 s; the cut uses 0 to 44 s; no speech)

| # | Film | Take | Shot | Camera | What happens | In the song |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0:00–0:05 | 0–5 | Cael alone | God's-eye, straight down from very high, 50 mm; a very slow drift up the lane at his pace. Symmetric. | Cael walks alone up the lane between his army's black blocks, rank on rank, his crimson mantle a long red line behind him. Torches along the lane. | The song comes in: "33 hivers sous un ciel de verre" |
| 2 | 0:05–0:11 | 5–11 | The war from above | God's-eye, straight down, 40 mm; a very slow drift along the diagonal. | The black blocks and Solforiz's pale tide under green banners pour into the lane and meet along its whole length. The bombardment falls, uneven, and the blocks break into knots of men. | "33 hivers…", then "Où sont les enfants…" |
| 3 | 0:11–0:15 | 11–15 | The descent | Oblique aerial, 28 mm, about forty-five degrees down, from the height of a tower; a slow controlled descent. | Single soldiers now, green banners going down, columns of smoke climbing past the lens, the burning city pale on the horizon. | "Où sont les enfants que la couronne a perdus" |
| 4 | 0:15–0:21 | 15–21 | Among them | Ground level, shoulder height, 24 mm; a restrained hand-held track forward with Aethelgard's runners; steady. | Silhouettes crossing close to the lens, men in drifting smoke, explosions lighting the smoke from inside, and through it, enormous, the burning terraces and the Crown. | "Ce masque sourit mais la porcelaine pleure" |
| 5 | 0:21–0:28 | 21–28 | The last salvo (hand frame) | Behind Cael's raised right hand, 85 mm, locked off; the hand sharp at the right of centre, the Crown sharp far beyond. | Far up, the Crown; low in the frame, the heavy guns, barrels raised. The salvo goes in; fire blooms inside the ring. His hand comes down. | "Dans l'ombre du roi…", then the build at 0:24 |
| 6 | 0:28–0:33 | 28–33 | The city burns | Close behind Cael at shoulder height, 40 mm, locked off, on the city's axis, looking up from near and low. Symmetric. | The capital towers tier on tier beyond him, burning, its long green banners burning and falling, the Crown high at the top of the frame. He does not move. | The build |
| 7 | 0:33–0:38 | 33–38 | The last of them | In the forecourt, eye height, 35 mm, locked off, facing the arch with the great stair behind it. | Liora, her green stole streaming, brings the last civilians down the great stair to the arch, the boy at her robe, through falling ash. | The build |
| 8 | 0:38–0:44 | 38–45 | The fall | Extreme wide from very far out on the plain, 40 mm, locked off, on the city's axis, held. | The whole burning city, no taller than a third of the frame, under a great empty night sky: the Crown and the upper terraces slide down in fire and dust, the green banners with them. The night begins to thin. | The build |

"The guns turn" is no longer its own shot (my choice, flagged to the author): the guns stand low in the salvo shot.

## Beat 2, the fleet, at dawn (generate 45 s; it starts at film 0:44; the cut uses 0 to 42.5 s; the song stops at its 32.0 s)

| # | Film | Take | Shot | Camera | What happens | Heard |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0:44–0:50 | 0–6 | The shadow | Static wide, 40 mm, eye height, locked off, facing the ruin across the field. | A low sun through the smoke, the last tired fighting. A vast shadow slides across both armies and the fighting stops. The captain looks up. | The peak: "…born in the cinders and rain" |
| 2 | 0:50–1:00 | 6–16 | The fleet | Low on the plain behind the army, 50 mm, on the city's axis; a slow upward tilt from the gate towers into the sky. Symmetric. | Out of the morning haze, the first ship, a stepped dark hull ringed in silver, larger than the gate towers; then dozens more of both kinds, in perfect order. | "We gave you our marrow…" · "Just to buy one more dawn…" |
| 3 | 1:00–1:07 | 16–23 | The ward | In the forecourt, low, 28 mm, locked off, looking up past the arch at the dark keel filling the sky. | The arch gives. Liora flashes the lantern's mirror four times at the keel; a pillar of pale light falls from the ship's lens and the falling stones stop above their heads. Her green stole in the pale light. | "Saurez-vous aimer un miroir fidèle" |
| 4 | 1:07–1:11 | 23–27 | His face | Close-up, 85 mm, eye height, locked off. | The low sun on pores, dust, the set jaw. Nothing moves but his eyes. | "…when the both of us fade" |
| 5 | 1:11–1:16 | 27–32 | The shaking hand (hand frame) | Extreme close-up, 100 mm, almost static; the hand sharp, the distance soft but readable. | His open hand, half raised, the fingers shivering quick and small; the bandage almost black. Beyond it, where the Crown stood: the fleet. | The peak, to the drop |
| 6 | 1:16–1:18.5 | 32–34.5 | The captain | Medium close, 50 mm, eye height, locked off, from in front of the two men. | **THE CAPTAIN, low and hard: "We started this. Let's end this."** | The song has stopped. The line. |
| 7 | 1:18.5–1:20.5 | 34.5–36.5 | The closed hand (hand frame) | As shot 5, 100 mm, locked off. | He forces the hand shut. **CAEL, off-screen, at take 35.0 s (film 1:19.0), quiet: "Raise the banners."** | The line; breath. |
| 8 | 1:20.5–1:26.5 | 36.5–42.5 (handle to 45) | The banners | Wide, 35 mm, a little above head height, locked off, on the axis of a lane between the ranks. Symmetric. | The bound banners open down both rows, enormous blood-red silk. **THE STANDARD-BEARER, at take 37.8 s (film 1:21.8), full voice, cracking: "Vael-bryna!"** Then soldiers from 38.6 s, ragged, not in unison. Not every man takes it up; Cael does not turn. | The cry; cloth; wind. |

## Title (made here, `tools/make_title.py`, 3.5 s)

Cut to black on the wide; 0.75 s of black, then **CROWNFALL: KING OF KINGS** in bone on black, small capitals, widely spaced; under it the author's credit, if they keep it (open). The lock and the engine stroke, if wanted, are AI-generated sound laid in the edit.

## Subtitles (added in the edit)

- "Vael-bryna!" subtitled *Burn the sky!*, in bone italics low in the picture (letters 52 px high in the 816 px frame, enlarged once so it reads on a phone). As written, film 1:21.8 to 1:23.9; as cut in v4, 1:24.8 to 1:26.3, because the cry came later in the take; in v5, with the ward shot out, 1:18.05 to 1:19.55.
- The captain's and Cael's lines are in Common (English), not subtitled.
- The song is not subtitled.

## Lines (all the film's speech)

- CAPTAIN: "We started this. Let's end this." (the author's words, 12 December)
- CAEL: "Raise the banners."
- STANDARD-BEARER (High Drakonic): "Vael-bryna!"

## The edit (free, `tools/make_cut.py`)

**As cut on 13 December, v5** (`out/cut/crownfall_runtime_v5.mp4`, 83.25 s, sent to the author at 04:49 UTC): the author asked at about 04:27 UTC to "remove 1:00 to 1:06", the ward shot (Liora's mirror, the pillar of light, the stones held in the air). The shot ran 1:00.04 to 1:07.04 in v4, so the whole of it is gone; cutting exactly six seconds would have left one stray second of it. Ten pieces and the title, 1,998 frames at 24 fps. Every piece begins on its take's second frame, because the first frame of a take can differ from the rest (G5's and G6's did).

| Piece | Film | From | Take |
| --- | --- | --- | --- |
| g1 | 0:00.00–0:05.00 | G1, Cael alone | frames 1–120 |
| g2 | 0:05.00–0:11.00 | G2, the war from above | frames 1–144 |
| g3 | 0:11.00–0:14.96 | G3, into the war: its first shot | frames 1–95 |
| g4 | 0:14.96–0:44.29 | G4, five shots | frames 1–704 |
| g6a | 0:44.29–0:50.29 | G6, they turn | frames 1–144 |
| g5 | 0:50.29–1:00.29 | G5, the ruin, then the world | frames 1–240 |
| g6b | 1:00.29–1:09.25 | G6: his face, the shaking hand | frames 313–527 |
| cap | 1:09.25–1:11.67 | G6: the captain | frames 528–585 |
| hand | 1:11.67–1:13.38 | G6: the closed hand | frames 592–632 |
| ban | 1:13.38–1:20.50 | G6: the banners | frames 648–818 |
| title | 1:20.50–1:23.25 | 0.25 s of black, then the card | |

**The song is shorter by the same stretch** (`tools/make_music.py --cut 89.74:96.49 --film 83.25`, written to `out/music/music_edit_v5.wav`). It must still stop on the captain's cut, so it loses four bars at the place the picture lost its shot: the French line "Saurez-vous aimer un miroir friné", from the tail of "pain" (song 1:29.74) to the breath before "We'd" (1:36.49), joined with the same 80 ms crossfade as the first join; in the film the join is at 1:02.07, inside his face. The measured bass notes across the join are B, then D sharp into C, where the song had B, D sharp, A. Four bars there measure 6.73 to 6.75 s by the drums (three measurements), 6.81 s by the onsets and 6.88 s by the tracked beats; the drums' 6.75 s was taken. The picture lost 7.00 s, so G4 runs six frames (0.25 s) longer to make up the difference, which moves the dawn cut and G5 0.25 s later against the song. The song now stops at 1:09.13 and the captain's shot begins at 1:09.25, the same 0.12 s gap as in v4. The music tool with no `--cut` rebuilds v4's music sample for sample. **The join was measured, not heard.** Checked on the finished file: 1,998 frames, 83.250 s; every cut on its planned frame (dawn 1063, G5 1207, his face 1447, the captain 1662, the title 1932) with no stray frame of the ward; −14.0 LUFS, true peak −3.7 dBTP (earshot); both speech models hear "We started this. Let's end this." at 1:09.5 to 1:12.0 and "Raise the banners." at 1:12.7, and the medium model the cry at 1:18.2 under its subtitle (1:18.05 to 1:19.55); no click at the join (its largest sample step is below the music's ordinary 99.9th percentile).

**As cut on 13 December, v6** (`out/cut/crownfall_runtime_v6.mp4`, 83.25 s, sent to the author at about 06:50 UTC): v5 with the free-edited G5R take 1 (`out/takes/G/G5R_t1_edit.mp4`, frames 1 to 240) in place of G5, film 0:50.29 to 1:00.29. Everything else is v5's: the same pieces, music and mix. Checked on the finished file: 1,998 frames, 83.250 s. The same 19 cuts on the same frames as v5; only the picture inside G5's slot differs. −14.0 LUFS and true peak −3.7 dBTP (earshot). A contact sheet of 50.0 to 60.4 s shows the city with green banners, then empty space over the world, then the ship entering huge, the fleet of four, and specks falling toward the world. The G6 lines were not transcribed again; their audio is unchanged from v5. Still short: shot 1 keeps the summit whole with chimneys, and a pale vertical streak of light from the top of the frame over it, both from the take.

**As cut on 13 December, v7** (`out/cut/crownfall_runtime_v7.mp4`, 83.25 s, sent to the author at about 07:29 UTC): v6 with two free edits. G5's slot is now `G5R_t1_edit2.mp4`: the streak over the city at 0:50 to 0:54 is gone, and so are the thin black lines at the top and bottom of 0:50 to 1:00. G6 is now `G6_t1_ships.mp4`: from 1:04.29 to the black at 1:20.5 (the shaking hand, the captain, the closed hand and the banners), a light, far-off fleet hangs in the sky and sinks slowly. The pieces, music and mix are v6's. Checked on the finished file: 1,998 frames, 83.250 s. The same 19 cuts on the same frames as v5 and v6. −14.0 LUFS and true peak −3.7 dBTP, LRA 11.0 (earshot). A contact sheet of 50.5 to 80.2 s was checked, with full-size crops of the hand shots' sky at 1:04.4, 1:06.8, 1:09.15 and 1:12.4 and of the banners' sky at 1:14 and 1:19. The ships hold their places against the horizon fleet through the push and stand in the same places when the film cuts back to the closed hand. They stay behind the forearm, the poles and the banners. The hands are untouched (only sky pixels change).

**As cut on 13 December, v8** (`out/cut/crownfall_runtime_v8.mp4`, 83.25 s, sent to the author at about 08:20 UTC): v7 with two more free edits. G4's slot is now `G4_t1_ship.mp4` (`tools/g4_first_ship/`): the first ship, R07's iron airship, hangs in the night sky at upper left from 0:20.9 to 0:27.8, behind the smoke, the trails and the burst. The cut with it (`crownfall_runtime_v8_ungraded.mp4`, same pieces, music and mix) was then graded whole with `tools/grade/grade.py`: fog, lifted blacks (blue-grey at night, warm grey at dawn), lowered whites, diffusion, a glow round lights and coarse grain, with G3 (0:11.0 to 0:14.96) and the black and title card left untouched and the subtitle laid back crisp. Checked on the finished file: 1,998 frames, 83.250 s, 238 MB; the audio stream is byte-identical to the ungraded cut's. −14.0 LUFS and true peak −3.7 dBTP, LRA 11.0 (earshot). The pieces are unchanged, so the 19 cuts are on v7's frames. A contact sheet of 26 moments from 0:01 to 1:21.5 was checked, with full-size crops of the ship at 0:22 and 0:26.7, the raised hand at 0:22 (intact, in front) and the subtitle at 1:18.8 (legible). Not watched in playback: whether the grain shimmers in flat skies is for the author's eyes.

**As cut on 13 December, v9** (`out/cut/crownfall_runtime_v9.mp4`, 83.25 s, sent to the author at about 08:50 UTC): G4's slot has the fleet of first ships (`G4_t1_ship.mp4` rebuilt: the lead R07 airship plus six smaller ones behind it, all behind the smoke), cut as `crownfall_runtime_v9_ungraded.mp4` with v8's pieces, music and mix, then graded with `tools/grade/grade2.py`. The fog is on the armies colliding (0:05 to 0:11) and the soldiers running at the camera (0:15 to 0:21) only, the author's "A and B only", either side of the untouched G3. Every other shot has the clean matched grade, with grain about 0.4 of v8's and the same everywhere. Checked on the finished file: 1,998 frames, 83.250 s, 187 MB; the audio stream is byte-identical to the ungraded cut's; −14.0 LUFS, true peak −3.7 dBTP, LRA 11.0 (earshot). The pieces are unchanged, so the 19 cuts are on v7's frames. A contact sheet of 25 moments was checked, with full-size crops of the sky and hand at 0:22 (seven ships, the moon clear, the hand intact) and of the subtitle (legible). Not watched in playback.

**As cut on 13 December, v10** (`out/cut/crownfall_runtime_v10.mp4`, 83.25 s, sent to the author at about 09:12 UTC): v9 with the dawn reordered on the author's "I think scene 00:50 should come before 00:45". Pieces: `g1=g1:1f:120f, g2=g2:1f:144f, g3=g3:1f:95f, g4=g4:1f:704f, g5a=g5:1f:96f, g6a=g6:1f:144f, g5b=g5:97f:144f, g6b=g6:313f:215f, cap=g6:528f:58f, hand=g6:592f:41f, ban=g6:648f:171f`, with `--g4 out/takes/G/G4_t1_ship.mp4 --g5 out/takes/G/G5R_t1_edit2.mp4 --g6 out/takes/G/G6_t1_ships.mp4` and v9's other settings. The dawn now opens at 0:44.29 on the city with the green banners (a match from the burning city at night), the fight where they turn follows at 0:48.29, and the ships in space keep 0:54.29. Graded with grade2 (SHOTS updated). Checked on the finished file: 1,998 frames, 83.250 s, 187 MB; audio byte-identical to the ungraded cut; −14.0 LUFS, true peak −3.7 dBTP, LRA 11.0 (earshot); a contact sheet of 0:43 to 1:00.4 across the new joins. Not watched in playback.

v4 (`out/cut/crownfall_runtime_v4.mp4`, 90 s, sent at 04:19 UTC) had the ward shot as g6b's first 168 frames (take frames 145–312) and G4 as frames 1–698; v3, sent at 04:06, had the stand-in at 0:11.

**G3 is in the film at the author's instruction.** It came back as a near copy of the reference reel (see its take log), so the first cut sent (v3) had a stand-in there, the second test's descent. Shown the take beside the reel, the author wrote "Replace 11s to 15s with it". The take cuts to a second shot at its frame 96, so the piece is its frames 1 to 95 and G4 begins one frame earlier (its cuts fall one frame, 0.04 s, earlier against the song).

**The ending is re-timed, not as written above.** In the take the standard-bearer's cry came at 31.7 s, four seconds later than written, and the army's roar with raised fists at 33.3 s. With the song's stop fixed at 1:16.0 and the film at 90 s, the roar would have fallen after the picture. So three shot boundaries are trimmed by a few frames each (the captain's tail 3, the closed hand's head 3 and tail 4, the banners' head 11, all in pauses, no word touched), the black before the title is 0.25 s and the title 2.75 s. The captain's shot begins on the frame the song stops. Film times in v4: "We started this." 1:16.2, "Let's end this." 1:17.6, "Raise the banners." 1:19.25, "Vael-bryna!" 1:24.8 (subtitle 1:24.8–1:26.3), the roar from 1:26.4; the picture cut to black at 1:27.25 and the roar's tail rang under the black and into the card. In v5 all of these come 6.75 s earlier: the lines at 1:09.45, 1:10.85 and 1:12.5, the cry and its subtitle at 1:18.05–1:19.55, the black at 1:20.5.

Hard cuts. Each take is scaled with Lanczos and centre-cropped to 1920×816, with a fine grain over the whole film. The song lies over the takes' own effects (9 dB under it); when the song stops (1:16 in v4, 1:09.25 in v5) the take rises to 4 dB over its own level for the three lines and the banners. The mix is brought to −14 LUFS with the true peak under −1 dBTP. **All effects and voices in this cut are the video model's own;** nothing was added from another sound model, and the lock and engine stroke under the title are not made.

`--pieces name=take:start:length,...` replaces the piece list (a value ending in `f` is in frames); `--title-seconds`, `--title-black`, `--tail` (the last take's sound running on under the title) and `--sub in:out` set the rest; `--total` is the film's length with the title and `--song-stop` the film time at which the takes come up. The default piece list is still the plan as written before the takes came back.

## Colour and light

Five colours and one sacred green, night then dawn: see `VISUAL_BIBLE.md`. In short: blood red (#791E17) is Aethelgard's alone; green (#2A7A50) is Solforiz's alone; the ward is a pale shaft of light, never violet; gunfire is flash and white smoke, never a beam or a glowing streak. Beat 1's night is charcoal, steel grey and smoke blue with ember fire; Beat 2 is a low dawn sun through haze.
