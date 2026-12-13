# Trailer intake: One More Christmas

Source: `source/trailer.mp4`. A 3D trailer: 1920×1080, 24 fps, 721 frames, 30.042 s of picture. AAC audio, 44.1 kHz stereo, 29.954 s long.
Our 2D film picks up from it at about 00:30, through the snow cloud.
The PDF names the basis file `399711.mp4`. This intake is of `source/trailer.mp4`, which I take to be the same trailer.

Frame numbers count from f0 = 0.000 s. A frame's time is its number divided by 24, so f720 = 30.000 s and is the last frame.
Frames I saved are in `source/frames/` (listed at the end).

## Method

- **Cuts.** Every frame was scaled to 64×36 and compared with the next by mean absolute change (0–255). A second measure, normalised per frame, kept light flashes from reading as cuts. Every spike was checked by eye at full size.
- **Camera moves.** Measured by phase correlation between frames.
- **Sound.**
  - Loudness from ffmpeg `ebur128`, confirmed by earshot.
  - Speech from faster-whisper medium.en, run on the mix and on a demucs vocal stem.
  - Instrument and event labels from earshot's listening models. Its instrument names are hints, not facts.
  - Key from chroma with Krumhansl profiles. Tempo from onset autocorrelation.
- **Handbook.** `references/editing.md` does not exist in the handbook, so I used `ai-film-d-word.md` ("Intake of a take") and `sound.md`.
- **Cost.** Nothing paid was used.

## Shots

There are five shots, joined by three hard cuts and one whip-pan. There are no dissolves.

| # | In → out (time, frames) | Length | Size | Camera | What happens | Who is in frame | Screen direction | Light and colour |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.000–13.708 s, f0–f328 | 13.71 s (329 fr) | Low shot of legs and body → MCU (about 3.5 s) → CU/ECU (8.5–10 s) → his chest soft in foreground, poster in focus (10.75 s on) | One continuous move: boom/tilt up, push in, a fast arc right around him at 10.25–10.75, then a slow push on the poster | Smiling, he looks round the street. The smile fades; fear at 9.25–10.25. The camera finds the WANTED poster beside him. Red police light hits at 12.33. He spins and exits frame left at 13.17–13.29. The poster is held under red light until the cut. | Gingerbread | Faces camera. Exits **screen left**. | Night blue sky, string-light bokeh, falling snow, warm shop windows. Red/pink police light from 12.33 s. |
| 2 | 13.708–~22.125 s, f329–~f530 | about 8.4 s (about 202 fr) | Full / wide | Low, near the ground, looking slightly up; dollies back ahead of him. Ends in a whip-pan right at 22.0–22.3. | He runs straight at camera down the street, frightened, arms stiff and out. A gift cart passes on the left (17.9–18.6). Candy canes pass on the right. | Gingerbread | Toward camera, centred | Night street. Pink-red flashes about every 0.8–0.9 s; on snow they read hot pink. |
| 3 | ~22.125–25.708 s, ~f531–f616 | about 3.6 s (about 86 fr) | Wide, low angle | Retreats ahead of them | Four officers run at camera abreast. The second from left is bigger and a step ahead: the leader. | 4 officers | Toward camera | Flashes continue |
| 4 | 25.708–27.583 s, f617–f661 | 1.88 s (45 fr) | MCU two-shot | Trucks left with them; the background streams right at about 90 px a frame | Two officers frown and glance screen right as they run. One barks at 25.75. | 2 officers. The left one is smaller and farther; the right one is bigger. | Bodies turned 3/4 to screen left, moving **screen left** | Red/pink flash on for most of the shot |
| 5 | 27.583–30.042 s, f662–f720 | 2.46 s (59 fr) | High angle, wide, about 3/4 from behind | Cranes up and pans left following him (total shift of the picture +582 px right, +324 px down). Still from f707. | He runs up-frame into depth and left, into a wall of powder snow rolling in from the left, and vanishes by 28.6. The officers enter from the bottom edge at 28.75 and follow him into the cloud. The last one is gone by 29.42. | Gingerbread, then 4 officers, then no one | **Away from camera**, into depth and toward upper left | Cool lavender-blue. Warm window light from the right. Pink-red flash 27.88–28.25 and 28.71–29.46, then none. |

### How each join was found

| Join | Measure (mean change / normalised) | Result |
|---|---|---|
| f328 → f329, 13.708 s | 67.3 / 0.94 | hard cut |
| f528–f535, 22.00–22.29 s | largest at f530 → f531 | whip-pan right in motion blur. The set-up changes inside the blur at about f531 (22.125 s, ±2 frames). |
| f616 → f617, 25.708 s | 60.6 / 1.14 | hard cut |
| f661 → f662, 27.583 s | 69.8 / 1.03 | hard cut |

These spikes were checked and are **not** cuts:
- the fast arc at 10.4–10.7 s (f249–f256);
- the police-light flashes;
- foreground wipes: the cart wheel at 17.9–18.2, and candy canes at 18.9–19.1 and 19.8–20.1;
- the flash at 28.71 (f689).

earshot's own cut finder reported 8 cuts, including 11.5 and 22.04/22.17. Those extras are the arc, the gasp and the whip-pan, not cuts.

### Police light

- It first hits at 12.33 s.
- From 14.46 s it pulses about every 0.8–0.9 s and stays on about 0.4 s.
- The last runs are:
  - f669–677 (27.88–28.25);
  - f689–706 (28.71–29.46);
  - a faint flicker inside the cloud at f709–712 (29.54–29.67).
- Nothing red after 29.71 s.

| Where | Flash on | Flash off |
|---|---|---|
| on snow | #953063 | #574A68 |
| on buildings | #95001B | |

## Characters

### Gingerbread

Best frames: f40, f84, f150, f234, f402, f668.

- **Body.** A thick baked cookie with a sugar-grain surface and a dusting of sugar/snow on the crown.

  | Part | Share of height |
  |---|---|
  | head | about 0.37 |
  | torso | about 0.37 |
  | legs | about 0.27 |

  - The head is wide: about 0.64 of the arm span.
  - The arms are short and straight.
  - The legs are short and wide-set, with an upside-down V between them.
  - Hands and feet are rounded mitten ends, with no fingers or toes.
- **Face.**
  - Brows: two short white icing arcs.
  - Eyes: raised, glossy white icing discs with large dark-chocolate pupils and a white highlight.
  - No nose.
  - Mouth: a thick white icing line. When he smiles it is a curve. When he is afraid it is a flat bar with round ends, like a bone.
- **Buttons.** Three domed candy buttons on the centreline, cherry/pink-red, with a pinkish-white highlight on top (sampled #E9C7BF top, #D5898A rim).
- **Icing.**
  - Each arm end has a wavy white zigzag running along the arm, about 4–5 zigs.
  - Each leg has a horizontal zigzag band just above the foot, about 5–6 points.
- **Colour.** Lit dough measures about #A25131, with highlight #B76240 and shadow #6E2F1A, under blue night light. This is redder and darker than the PDF's Cookie #B77745.
- **Run.**
  - Stiff and waddling. His arms are held out straight and hardly swing.
  - He rocks side to side once a stride (11–12 frames) and bobs once a step.
  - A step takes about 5.75 frames (0.24 s), about 4 steps a second, measured from his head's bob over f380–470.
  - In 2D on twos, that is three drawings a step.
- **Expression.** He is frightened through all of shots 2 and 5.

### The reindeer police

Best frames: f580, f656, f698.

- **How many.** Four. They run four abreast; the second from left is bigger and leads.
- **Build.** Chibi plush. The head is about half the body height. Fuzzy tan/caramel fur.
  - Ears are tan outside and pale grey-pink inside.
  - Antlers are dark brown and branching, with 2–3 tines.
- **Face.**
  - A big glossy cherry-red oval nose, with a cream/white fur patch above it.
  - Amber-brown eyes with glossy whites.
  - Heavy, dark, furrowed brows. They look angry and determined, and glance sideways.
- **Cap.**
  - A navy peaked cap with a black glossy visor and band, and gold side buttons.
  - A silver shield badge on the front reading "POLICE", with an emblem that cannot be made out.
- **Uniform.**
  - A navy short-sleeved shirt with a collar.
  - Gold-bordered navy shoulder patches. Their emblem is unclear and their tiny letters are garbled.
  - A small gold chest badge.
  - A black belt with a holster or pouch.
  - No trousers: tan furry legs end in dark brown/black hooves.
- **Gait.** Stubby, bouncing strides with arms bent and pumping. About 5–6 frames a step, from the leader's head bob over f540–559 (rough).

### Anyone else

No villagers or other characters appear anywhere. The shop windows show only warm, blurred displays.

## Props, writing and the village

### The WANTED poster

f300, 12.50 s; full-size crop in `poster_wanted_crop_f300_12.50s.png`.

- **Paper.** Old parchment with ragged, torn edges, taped at top centre with clear tape to a dark post.
- **Heading.** "WANTED" in bold black sans-serif capitals, with a black rule under it.
- **Portrait.** A thin black frame around a flat cartoon gingerbread man. He has:
  - a white icing cap on his head;
  - white eyes with brown pupils and white brows;
  - a wide white smile;
  - three pink/red buttons;
  - zigzag icing at the wrists and ankles.
- **Bottom left.** A round chocolate-chip cookie with a bite out of the top right.
- **Bottom right.** A black gingerbread silhouette holding two red-and-white candy canes, crooks up and out.
- **Text.** None besides "WANTED".

### Other writing

- "POLICE" on the cap badges.
- Garbled tiny letters on the shoulder patches.
- There are no shop signs.

### Village dressing

- Timber chalets with thick, rounded snow roofs.
- Lights:
  - warm-white string lights on the eaves and swagged across the street;
  - black iron wall lanterns and lamps.
- Christmas greenery and candy:
  - green garlands with red berries and bows, and wreaths;
  - giant crook candy canes on walls and posts, and planted in snowbanks;
  - candy-striped corner columns.
- Shop fronts: warm multi-pane shop windows, and lattice balcony railings.
- The street:
  - dark blue-grey cobbles with snow and a wet sheen;
  - snowbanks along both sides;
  - snow-capped barrels and planters;
  - light snow falling throughout.
- The cart: a wooden handcart loaded with red and green wrapped gifts, passing on the left at 17.9–18.6. Saved in `shot02_mid_f430_17.92s_gingerbread_runs_to_camera_cart_passing.png`.

### Street geography

- **Shots 2 and 3.** One long straight street, with the vanishing point at frame centre and chalets on both sides. Both characters run straight down it at the camera.
- **Shot 1.** The same kind of street. The poster's post stands at the kerb, beside Gingerbread.
- **Shot 5.** Seen from above and behind:
  - the street runs from bottom centre to the upper left;
  - one building front is on the right, with a lattice railing, warm windows, candy canes and a garland;
  - an iron post with a cross-arm stands at the kerb on the right.

## The last two seconds

| Frames | Time (s) | What is visible | Camera | Light |
|---|---|---|---|---|
| f672–f676 | 28.00–28.17 | Gingerbread in mid-ground, left of centre, running up-frame and left. His body is turned 3/4 to screen left, his face toward camera, frightened. The snow wall starts to rise at the left edge at f676. | Craning up and panning left, about 50–65 px a frame at full size | Pink-red flash on |
| f677–f683 | 28.21–28.46 | The powder-snow wall billows in from the left and covers about 60% of the left part of the frame. He runs into it. The bare post is at centre; the building with railing, window and candy cane is at right. | Pan continues, slowing to about 25–40 px a frame | Flash off; cool blue-lavender |
| f684–f688 | 28.50–28.67 | He fades into the cloud: half-seen at f685, a dark ghost at f686–688, gone at f689. | About 25 px a frame | Cool |
| f689–f705 | 28.71–29.38 | The officers come in at the bottom edge from behind camera at f690 (antlers and caps first). Seen from behind, they run up-frame into the cloud: four together at about f697–698, fewer as they go in, one left at f705. | Pan slowing, about 20 px a frame | Strongest pink-red flash of the shot |
| f706–f707 | 29.42–29.46 | The last officer is a ghost in the cloud, then gone. | Comes to rest. Still from f707. | Flash ends at f706 |
| **f708** | **29.50** | **The hand-off frame.** No characters. (Full description below.) | Still | A faint pink glow deep in the cloud, left of centre |
| f709–f712 | 29.54–29.67 | Same picture. The pink glow inside the cloud fades. | Still | Last trace of police red |
| f713–f720 | 29.71–30.00 | Same picture. Only the cloud moves, churning slowly, most at bottom centre (f708 and f720 differ by 3.4 on average). | Still | No red |

### The hand-off frame (29.50 s, f708) and the last frame (f720)

The two are nearly identical.

- **The cloud.** A lavender-grey cloud fills the left three-quarters of the frame. It measures #8E92BC at centre and #6775A6 at left.
- **The street.**
  - Wet, dark navy cobbles (#2C3D66) run from bottom centre into the cloud.
  - A snowbank and kerb sit on the right.
- **The post.**
  - A thin black iron post at the right third (about x = 1520).
  - On top it has a horizontal cross-arm with curled scroll brackets, and **no lamp head** (checked at full size).
- **The building at the right edge.**
  - a warm multi-pane lit window, #D67F64 to amber;
  - a candy-striped corner post;
  - a big candy cane hung on the wall;
  - a garland with red baubles and string lights along the eave;
  - a low, snow-topped lattice railing with small firs.
- **Top left.** A faint lit street lantern (about x = 222, y = 88, #F5D0B7), with haze-blurred string lights and a dim window.

| | |
|---|---|
| Camera | High angle, about first-floor height, looking down the street (roughly 30°, by eye). Still for the last 14 frames (f707–f720, 0.58 s). |
| Light | Cool lavender-blue ambient from the sky and the cloud. A warm key from the window at screen right rims the post and the snow. The faint lantern is at top left. No police red at the end. |
| Direction of the chase | Away from camera, into depth, toward the upper left. Across the whole trailer the sideways direction is right to left: he exits left in shot 1, the officers move left in shot 4, and the camera pans left in shot 5. |

## Sound

### Overview

- The audio stream is 29.954 s long. It **ends 88 ms (about 2 frames) before the picture**, so f719–f720 have no sound.
- The mix is nearly mono: side is −20 dB under mid overall, and −33 dB at the end.
- There are no words.

### Music

**Section A, 0.00–11.5 s: gentle and expectant.**

- **Start.** Music is playing from the first frame (the first onset is at 0.01 s).
- **Instruments.** A bell-like plucked attack on every beat, often doubled about 0.08 s apart, over sustained strings. earshot hints:
  - pizzicato strings 84%;
  - string section 86%;
  - sleigh bells or snare about 50%;
  - "music box" (z +1.7).
- **Tempo.** About **101 BPM** (beat 0.594 s), a clear pulse.
- **Key.** **G minor / B♭ major** (Krumhansl 0.83 for G minor).
  - Notes used: B♭ D E♭ G C F A.
  - Bass: B♭–D–E♭–D–G–D–C–F–G–E♭.
  - In tune at A440 (−2 cents).
- **Shape.** It swells 9–11 s, with a stab at 10.75 as the camera arcs to the poster. The bass stops at 11.5.

**11.5–13.7 s: no music.** Only the gasp, the siren and the whoosh, listed under Effects.

**Chase cue, from 13.70 s (on the cut) to the end: busy and comic.**

- **Instruments.**
  - pizzicato strings 96%;
  - tuba/bassoon bass;
  - clip-clop percussion (earshot "hooves" 89%; AudioSet Clip-clop 0.41 at 22.3–25.6);
  - woodwinds and sleigh bells around 22–25;
  - snare near the end.
- **Pulse.** Weak, with no steady beat grid (earshot). The strongest periodicity is 0.235 s, which would be eighth notes at about 127 BPM. Gingerbread's steps (0.24 s) match it.
- **Key.** Tonal centre around **A** (A major 0.63 over 13.7–29.95), with bass on D and A and chords like D7, A7 and E7. Chromatic, in tune.
- **Build.** Short-term loudness rises from −28/−31 LUFS at 14–17 s, to −24 at 19–21, −22.5 at 22–25, and −19 at the end.
- **End.** **The music is still playing at the last audio sample.** It is cut mid-phrase and unresolved, with no fade:
  - earshot: no −30 dB decay;
  - the last 0.5 s is at −29 to −31 dBFS RMS, with peaks of −17 to −22;
  - the last 10 ms is at −27 dBFS RMS.
  - The key of the last second is unclear: D minor 0.53 / A major 0.50.

### Effects

Effort sounds were found as bursts in the vocal stem and labelled by earshot forced choice.

| Time (s) | Sound |
|---|---|
| 11.55–12.05 | a gasp of fright (AudioSet Gasp 0.84; earshot 93%) |
| 12.1–13.1 | near silence (−49 LUFS momentary at 12.5), with a faint distant **police siren** wail at 700–1200 Hz (earshot z +4.7; AudioSet Ambulance 0.41) |
| 13.15–13.5 | the biggest whoosh/boom as he whips out of frame (−9.3 dBFS, +22 dB over the bed) |
| 18.0 | whoosh/grunt as the cart passes |
| 19.4 | gasp or grunt |
| 20.5–21.6 | panting (76%) |
| 21.75–22.3 | gasp, then the whip-pan whoosh (−11 dBFS) |
| 23–25.6 | short pitched chirps at 0.7–1.6 kHz (squeaks or woodwind) |
| 25.75–26.1 | an officer's **dog-like bark** (over 99%), right after the cut to the two-shot |
| 27.8–28.6 | cartoon squeak (57%) / gasp (30%) |
| 28.58 | drum/boom impact (−2.9 dBFS) as the officers come in and the flash starts |
| **29.29–29.45** | **kick/thud impact (−3.1 dBFS) as the cloud swallows the last officer.** At 29.50 only its tail and the music remain. |

### Voice and words

There is no dialogue and no narration.

- **On the mix.** Whisper medium.en heard only "Oh" (word probability 0.04), and nothing with voice detection on.
- **On the vocal stem.** It heard "You", "Huh", "Thank you very much." (p 0.01, no-speech 0.63), "oof", "Huh?", "BARK" and "Yes!" (p 0.26).
- **Verdict.** All low-confidence guesses over wordless efforts: the gasp, the panting, the bark. A person should listen once to confirm.

### Loudness

| Span | Integrated | Peak |
|---|---|---|
| Whole trailer | **−23.8 LUFS** (loudness range 16 LU) | true peak **−2.6 dBTP** |
| Section A, 0–11.5 s | −34.1 LUFS | −16.5 dBFS |
| Chase, 13.7–29.95 s | −22.6 LUFS | −2.6 dBFS |
| **Last second, 28.95–29.95 s** | **−17.6 LUFS** | true peak −3.1 dBFS |
| 29.50–29.95 s | −25.2 LUFS | −12.6 dBFS |

- At the end, short-term loudness is −19.0 LUFS.
- Momentary loudness is −15.6 at 29.5–29.8 (it includes the impact) and −25.2 at 29.9.
- The loudest moment of the whole trailer is its end.

## What this means for the continuation

1. **First frame at 00:30.** Match f720:
   - a high-angle street, still;
   - the cloud over the left three-quarters;
   - wet navy cobbles at bottom centre;
   - the bare iron post at the right third;
   - the lit window, candy cane and garland at the right edge;
   - a faint lantern at top left.

   The camera is still for the last 0.58 s, so there is no move to carry on.
2. **The "lamp silhouette".** The PDF's "lamp silhouette" (p.7) is, in the trailer, a post with a scrolled cross-arm and **no lamp**. Draw it that way at the cut.
3. **No one is visible at the end.** Everyone is inside the cloud, and Gingerbread went in first (about 28.6 s). The chase was running **away from camera, toward the upper left**. If he bursts out toward camera at 00:30, he has turned round inside the cloud. Either show the turn, or cut to a reverse angle that keeps him going screen left.
4. **The police light has stopped by 29.71 s.** Bring it back with the officers: on about every 0.8–0.9 s for about 0.4 s, hot pink on snow (#953063) and deep red on walls (#95001B). Our palette's Police red #C64B58 is lighter than the trailer's.
5. **Sound across the cut.**
   - The trailer's music is cut mid-phrase with no fade, and the audio stops 88 ms before the picture. Our first sound should start at or just before 29.954 s, or carry a tail over the gap, so there is no dead air.
   - The cue to pick up: a centre on A (or D), pizzicato strings, tuba/bassoon, clip-clop percussion and sleigh bells. Its loose pulse of about 0.235 s also suits Gingerbread's running step.
   - The 29.3–29.45 impact lands just before the hand-off, so our film can open on the cloud's settling.
6. **Level match.** The trailer is quiet: −23.8 LUFS integrated, ending at about −19 LUFS short-term (−17.6 for the last second).
   - Our master target is −16 LUFS / −1.5 dBTP.
   - Played back to back, our opening seconds should start near −19 to −18 LUFS short-term and rise, not jump 3+ dB at the cut.
   - If the trailer is re-mastered with us, it needs about +7.8 dB, which would push its peaks over 0 dBTP, so it would need limiting.
7. **Gingerbread's model.**
   - Head, torso and legs at 0.37 / 0.37 / 0.27 of his height.
   - Three cherry buttons on the centreline.
   - Zigzag icing along the arm ends and in bands above the feet.
   - White disc eyes with chocolate pupils, icing brows, no nose.
   - A bone-shaped mouth when he is afraid.
   - A stiff, arms-out waddle of about 6 frames a step.
   - Colour: his colour under the trailer's night light (#A25131) is redder than the PDF Cookie (#B77745). Decide which one the night exterior uses. #B77745 suits the warm interior.
8. **The officers.** Keep all four with the bigger leader, running four abreast:
   - navy caps with silver POLICE shields;
   - glossy red noses;
   - tan plush fur;
   - no trousers, dark hooves.
9. **The cart.** Use the trailer's gift cart (wooden handcart, red and green parcels, 17.9–18.6 s) for "hides behind a cart" in scene 01.
10. **Keep the trailer's world.**
    - The village is empty: no villagers in the trailer, so no crowd at the cut.
    - There are no shop signs. The warm window at the right of the last frame is a natural bakery for "warm bakery light falls on him".
    - Light snow falls throughout.
    - No words, which agrees with the PDF.

## Frames saved

All frames are full size (1920×1080) PNGs in `source/frames/`, which is git-ignored.

**One per shot, from its middle:**
- `shot01_mid_f164_06.83s_gingerbread_smiling_mcu.png`
- `shot02_mid_f430_17.92s_gingerbread_runs_to_camera_cart_passing.png`
- `shot03_mid_f573_23.88s_four_officers_run_to_camera.png`
- `shot04_mid_f639_26.63s_two_officers_mcu_trucking_left.png`
- `shot05_mid_f691_28.79s_high_angle_officers_into_snow_cloud.png`

**The poster:**
- `poster_wanted_f300_12.50s.png`
- `poster_wanted_crop_f300_12.50s.png` (the poster cropped at full resolution)

**Gingerbread:**
- `gingerbread_low_angle_body_wrist_ankle_icing_f040_01.67s.png`
- `gingerbread_front_smile_f084_03.50s.png`
- `gingerbread_smile_mcu_f150_06.25s.png`
- `gingerbread_fear_cu_f234_09.75s.png`
- `gingerbread_full_body_run_front_f402_16.75s.png`
- `gingerbread_run_away_high_angle_f668_27.83s.png`

**Officers:**
- `officers_four_full_body_f580_24.17s.png`
- `officers_two_shot_mcu_f656_27.33s.png`
- `officers_rear_view_into_cloud_f698_29.08s.png`

**The hand-off:**
- `handoff_f708_29.50s_snow_cloud.png`

**The last 12 frames:**
- `last12_f709_29.54s.png` through `last12_f720_30.00s.png`

**Contact sheet:**
- `trailer_contact.jpg`: 32 frames, one a second from 0 to 29 s, plus 29.5 and the last frame.
