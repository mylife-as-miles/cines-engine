# TWELVE: the score

One cue, 0:00 to 2:56, then nothing. It is written note by note in `tools/score_compose.py`, which writes `score_events.json` for `tools/score_render.py`. The methods come from the four reference scores (`design/SCORE_REFERENCES.md`). The notes all come from the carol.

The shape: a cold low floor under the station; a grief bass under the steps that moves one note every eight seconds; at the corner the music cuts off the way the corner cuts off the warning. The street gets only snow air and a church far away. From the gate a tone you feel more than hear, and a dissonance that grows slowly to a quiet peak under the Detective's promise. Then it stops, a breath before the soft sound at the gate. Only the low tone creeps back, and the music box, which plays its last note as the fifth ring goes in. Then 3 seconds of nothing before her "Five... gold... rings!", and nothing after it.

Few notes: 60 in 3 minutes (cello 10, double bass 7, organ 13, piano 13, music box 13, bowed metal 4) and 10 beds. No drums, no hits, no crescendo: the peak is a peak of density and dissonance, not of loudness.

## The material: two cells from the carol

- **PARTRIDGE: sol la fa mi (G A F E), and then do (C).** It is the turn of "a par-tridge in a [pear tree]". The score plays the first four notes and **withholds the fifth**. No instrument plays a C anywhere until the music box plays it once, as the gloved hand seats the fifth ring. The script checks this. Four notes for four boxes; the fifth is the slot. Do is also the home note, and Daniel is going home.
- **RINGS: sol / fi (G / F♯)**, the semitone inside "five gold rings". It is the Ligeti method (two notes a semitone apart, insisted on, with silence between) on the carol's own notes. The piano turns it round and round with the Detective's thumb on his ring. From the gate it is the dissonance: F♯ against the carol's F and G. In the last seconds of the film the child sings it herself.

How the cells are used:
| How | Where |
| --- | --- |
| Fragmented: four notes on the music box, the fifth slot left empty | the evidence room, 0:14.6 (far off, for boxes I to IV); the chink in the box, 1:59.5 (close, dry: the hinge) |
| Slowed: the cell as a lament bass, one note every 8.6 s | double bass G1 A1 F1 E1, 0:38 to 1:23, ending on mi, held to the corner |
| In the organ | the organ doubles that bass at the unison (the *Prisoners* pedal); on the street a far church plays the cell as a hymn's top line, G4 A4 F4 E4, over a G major chord that never resolves, 1:26 to 1:35 |
| Inverted | the cello above the lament moves against it: E D F♯ G (the cell's intervals upside down) |
| RINGS, turned and inverted | piano G4/F♯4 at the doors, round and round; F♯4 to G4 (the right way up) at Daniel's bare hand; the cello falls sol to fi (inverted) as he understands |
| The fifth note | music box, C5, at the frame the ring is seated, 2:50.6; it decays under the rings alone; at 2:56 nothing |

She completes the cell before the score does. On the street the far organ plays sol la fa mi and stops. A few seconds later, through the phone, she sings "...and a partridge in a pear tree" and reaches do. That is the film's only safe moment.

## Section by section (film time)

**1. Institutional dread, 0:00 to 0:31.3 (take 1)**
- Over black and the TV bulletin, the brass band on the radio (`radio_band`), far and thin. It stops dead at the switch, 0:11.0, with a 30 ms fade so it doesn't click. Snap it to the frame of the click.
- The strip lights' hum (`fluorescent_hum`, -34 dB) from 0:01.5 to the white. It dips 8 dB under each phone buzz.
- Barely audible low strings: sub A1 (55 Hz) and double bass A1, with the cello E3 then B2 above them. The B2 makes a cold ninth as the camera turns into the evidence room.
- The evidence room: the music box plays G A F E very far off (reverb send 0.9), one note for each box. Under the doves, a reversed child's voice at -36 dB, subliminal (the *Longlegs* layer). Where the fifth note would fall (0:18.2) everything stops for 1.6 s. Only the hum and the room are left.
- Leaving the room (0:19.8) the double bass steps down to G1 (the lament's first note). At the street doors the piano plays G4 / F♯4 six times, irregularly, as his thumb turns the ring. All of it is above 250 Hz. The sub and the double bass are gone by 0:24.6, so the phone at 0:25.4 and 0:28.4 has the low end to itself.
- A thin bowed-metal A5 rises under the last seconds. **On the white (0:31.3) the score is cut to silence.** The screenplay's "white light bursting in silence" is taken literally.

**2. Collective grief, 0:32 to 1:23 (take 2 and take 3 to the corner)**
- Nothing under the flashbulbs and shouts (to 0:38).
- From 0:38 the lament: double bass G1, A1, F1, E1, 8.6 s apart, with 3 s attacks and releases, so each change creeps in. The organ is under it at the unison. The cello above moves the other way, E3 D3 F♯3 G3. The F♯ over the bass F, under "Mine was the second", is the film's dissonance heard for the first time, softly.
- His silence (0:44 to 0:49) is where this texture is most exposed: nobody speaks, so the score sits at its own level.
- Along the rope (1:01.5 to 1:12.6): the child's voice at half speed (`child_ghost_partridge`, rate 0.5), an octave down and far away, under the candles and the mitten. It is still there when the camera finds Daniel's bare hand at 1:08.5, and gone before he speaks. That is *Get Out*'s method: the warning comes before he can hear it. The piano plays F♯4, then G4, as the flashes catch his hammered band.
- Under his call and the loudspeaker there is only the double bass E1 (41 Hz). "The warning gets a clear lane." **At the corner (1:23.0) everything is cut**, like a door closing.

**3. False security, 1:23 to 1:44 (take 3 street, take 4 to the gate)**
- The music recedes: a soft winter air (`winter_wind`, -30 dB), and from 1:26 a church organ a long way off (reverb send 1.0, -20 dB). It plays G major, the carol's dominant, with the cell as its top line, and stops on mi without resolving. It has faded by 1:37.
- 1:37 to 1:44: she sings through the phone with nothing under her but the air.

**4. Recognition, 1:44 to 2:15 (take 4 gate, take 5 face)**
- 1:44: the sub on F♯1 (46 Hz) comes up from nothing over 10 s. The Bible calls it "a low tone felt more than heard". It is a tritone under the carol's home note, under her singing.
- 1:50.5: at the V, bowed metal F♯6, a needle far above her voice (her voice lives at 260 to 520 Hz; this is at 1480 Hz).
- **1:59.5, the hinge:** she finishes the fourth day, the box chinks, and the music box plays her turn back to her, G A F E. It is close and dry, and runs down as a music box does (0.65, 0.7, 0.8 s apart). The slot is left empty, and she breathes in for "On the fifth day". Under her fifth-day line, only the sub.
- 2:08 to 2:15, his face: the reversed "five gold rings" (`child_reverse_rings`, rate 0.75) swells into the moment he understands. That is Pook's reversed sacred voice over a drone. The cello falls G2 to F♯2, and the felt F♯ becomes heard. The piano insists G3, F♯3, G3, F♯3, F♯3, and is silent before "Anna. Listen to me."

**5. Inevitable tragedy, 2:15 to 2:28.3 (take 5 garden and window)**
- The garden (2:17 to 2:22): the carol backwards at half speed (`child_ghost_partridge`, reversed), towards the window where the real child stands silent. The far church comes back as G2 and D3, without its warm third. The double bass G1 sits on the sub's F♯1, so two tones a semitone apart beat about three times a second. Bowed metal G6, then F♯6.
- The promise (2:22.5 to 2:28): the cello adds F3 (fa, the partridge's) and F♯3 (fi, the rings'). This is the quiet peak: four notes, G, F, F♯ and D, over F♯ in the sub. It sits below the TV voice's band: everything sounding is under 200 Hz or over 1400 Hz, and the TV speaker carries 300 Hz to 3 kHz.
- **2:28.3: everything stops**, 0.2 s before the soft sound at the gate ("Then nothing."). Taking sound away is the turn; there is no hit.

**6. Five gold rings, 2:28.3 to 3:02 (take 6)**
- 2:28.3 to 2:31: silence.
- From the house wall's black (2:31) only the gate's F♯1 sub creeps back over 12 s. It is felt under the empty gate, the shopping, Anna's tiny voice and her whispered count, which is left completely alone.
- 2:47, the glove: the music box plays its turn a last time, running down further (0.75, 0.85, 0.9, 1.1 s apart). **At the frame the ring is seated (2:50.6) it plays the fifth note, C5, do**: the slot filled, home reached, and the sub's F♯ still under it. It decays under the rings alone. The sub fades out, and the whole score fades over the last second to 2:56.0.
- **2:56 to 2:59: nothing at all.** 2:59: her voice alone. 3:02 to the end: absolute silence.

## Under the voices

Every spoken and sung line keeps a clear lane. Three things do it:

1. **Where the score is**: the voice textures (`child_*`) never overlap any line, spoken or sung; the script checks this against the list of lines. The piano and the music box play in the gaps between lines, and the music box does not play over the child's singing. Under a line, the score's fundamentals are mostly low (strings and organ under 200 Hz, the sub under 60 Hz) or very high (bowed metal). There are two exceptions, both meant: the far organ's hymn line (G4 to E4, -21 dB, very wet) under Anna at 1:25 to 1:29 and "All twelve days?", because a church a long way off belongs to that street; and the bowed-metal F♯6 under the card lines (1:48 to 1:57).
2. **The `ALL` automation**: the whole score drops 6 to 7 dB under each line (5 dB under her singing, which is soft) and comes back between lines. Every move takes 1.0 to 1.4 s, so it is never heard pumping. The only fast moves are the four designed cuts: the white, the corner, the soft sound, and 2:56.
3. **The mix level** (set when the stems are put together): between lines the score sits about 14 dB under the voices (short-term loudness); with the dips, about 20 dB under a voice. That puts it in the 15 to 25 dB range asked for. Measure it on the real mix, line by line, before calling it done.

## For the renderer (assumptions made here)

- An event's `release` begins at `t + dur`; a bed's fades lie inside `t0` to `t1`.
- `ALL` automation is applied to the whole score after reverb, so the cuts at 0:31.35, 1:23.05, 2:28.3 and 2:56.0 also cut reverb tails.
- `child_reverse_rings` is reversed by its maker, so it is used with `reverse: false`. If it arrives forwards, set `reverse: true` on both of its beds.
- The music box is not in `dry_insts`: its distance is set per note (send 0.9 in the evidence room, 0.15 at the gate and at the rings). The dry instruments are the radio, the hum, the wind and the sub.
- Pitched beds (`sub`) carry `midi`; the noise beds (hum, wind, radio) do not.

## Before the render

- **The key.** The score is in C, so the child's "Five" is G4. Her real takes 4 to 6 are planned, not made. When they exist, measure her key and run `python tools/score_compose.py --key N`. The withheld C must be her home note, the organ's cell must be in her key three seconds before she sings it, and the music box at the hinge must echo her in tune.
- **The times.** Takes 4 to 6 are planned. Re-time `BEAT` (and `VOICES`) in the script to the real takes, above all the chink (1:59), the soft sound (2:28.5) and the frame the ring is seated (2:50.6), then run it again. The checks will say if anything lands on a line.
- **The melody.** One check of the carol's notes against Austin's Novello score on IMSLP is still owed (`design/SCORE_REFERENCES.md`).
- **The Bible.** The Bible's "Sound world" and the Voice Bible still say "No music". The author's brief of 1 December replaces that, and those pages should say so.

## First render under takes 1 to 3 (1 December)

- Beats moved onto the real takes and the editor's joins (take 1 at 0:02.00, take 2 at 0:32.04, take 3 from its frame 7 at 1:01.54): the radio click 0:10.87 (take 1, 8.87 s), the white 0:31.71 (take 1 frame 713), the coat black 1:01.46, Daniel's hand 1:07.75, the corner 1:22.92 (take 3 frame 520); Daniel's call 1:10.75 to 1:16.75, the loudspeaker 1:18.5 to 1:22.9, Anna 1:26.25 to 1:31.25. The child's ghost along the rope now ends at 1:10.6, before Daniel speaks.
- Rendered with `tools/score_render.py` and laid under the takes' own sound by `tools/mix_takes.py`: the score 11 LU under the dialogue bus, the whole -20.0 LUFS, -1.8 dBTP. `out/review/TWELVE_takes1-3_with_score.mp4`, the score alone `out/review/TWELVE_takes1-3_score_alone.mp3`.
- The model's music taken out of takes 2 and 3 as in take 1 (`tools/remove_held_music.py`), except where it blurred words: take 2's first 8.5 s (the Press's shouts) and take 3 from 17.4 to 21.8 s (the loudspeaker) are left as they came. Every line read back by speech recognition through the score: the bulletin, the shouts, the Mother, Daniel, the loudspeaker, Anna. Left: take 3's last 8 s still carry some struck music (percussion the held-note method cannot reach).
- earshot on the score alone: take 1's part "solo piano, sad and melancholic"; the grief "strings ensemble, dark and tense, scary"; no beat, no hits. Weak: the organ under the grief is partly heard as a synth pad, and the low drone under Daniel's call as "an airplane overhead".
