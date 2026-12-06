# Pop Test: look, style frames, the ident (round 2) and the Brain Dose test (round 3)

Owner: Look agent. One page, `src/SF_pop.html`, draws the three style frames and the 10 s ident from the two kits: `kit/pop_people.js` (`POPP`, cast v2) and `kit/pop_world.js` (`POPW`: the dining place, the table props, the lettering and fx). Everything is Canvas 2D, seeded, and stepped to 12 drawings a second. Round 1 (skater, lift, violet title) is gone.

## Outputs

| File | What it is |
|---|---|
| `frames/SF_pop_1.png` | Title card on **bottle green**: "small chaos" with a bubblegum-pink face and a tomato and white striped stack. Biscuit sits bottom left with the stolen roast potato; Uncle Mo pops up bottom right with an empty fork and a "!". Tagline "everyday life, slightly wrong". |
| `frames/SF_pop_2.png` | Sunday lunch on **sky blue** (World's `dining`, butter cloth): Dex mid-fade (hands and legs already outline, phone under the table in colour); Mo, still chatting to Lena, has his fork in Dex's potato behind his own back. |
| `frames/SF_pop_3.png` | "saved you a seat" on **bubblegum pink**: Mo solid on the sofa, scrolling, "omw!! 5 mins"; Dex in outline in the seat beside him. |
| `out/pop_ident_test.mp4` | The 10 s ident: 1920×1080, 24 fps, H.264 High, CRF 16, yuv420p, BT.709, silent, 240 frames, on 2s. |
| `frames/SHEET_ident.jpg` | Contact sheet, one frame every 0.5 s (0.25, 0.75 … 9.75). |
| `out/pop_ident_test_sound.mp4` | The ident with `audio/ident_mix.wav` once Sound delivers it (video copied, AAC 256 k). |

## Render

```
cd claude-youtube/pop-test
for i in 1 2 3; do node tools/shoot.js "src/SF_pop.html?m=sf$i" frames/SF_pop_$i.png 1920 1080 600; done
node ../../.claude/skills/cines-engine/scripts/canvas_render.js src/SF_pop.html seq ident 0 10 out/pop_ident_raw.mp4
ffmpeg -i out/pop_ident_raw.mp4 -c:v libx264 -profile:v high -preset slow -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -movflags +faststart out/pop_ident_test.mp4
python3 ../../.claude/skills/cines-engine/scripts/contact_sheet.py out/pop_ident_test.mp4 frames/SHEET_ident.jpg \
  $(python3 -c "print(' '.join(f'{0.25+0.5*i:.2f}' for i in range(20)))") --cols 5 --width 384
ffmpeg -i out/pop_ident_test.mp4 -i audio/ident_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/pop_ident_test_sound.mp4
```

Page modes: `?m=sf1|sf2|sf3|ident`, plus test modes `lunch` and `title` (with `&t=` seconds). Test overrides: `&lb=` lunch field colour, `&cl=cloth,stripe`, `&tb=` title field, `&tc=face,shadow1,shadow2,shadow3`.

## Storyboard (on 2s; a beat = 6 drawings = 0.5 s)

1. **0–6.5 s, Sunday lunch** (one wide, World's `dining` at 1.12×, sky field, white line, butter cloth). Far side, left to right: Lena, Mo, Dex, Rosa, Pip; Biscuit sits at the near edge of the table, in front of the cloth, between Mo and Dex.
   - 0.5 s Dex's lap buzzes; 0.83 s his hands drop under the table (smear).
   - **Fade 1** (1.0 s): the hand goes. **Fade 2** (2.0 s): the legs go. **Fade 3** (3.0 s): everything but the mouth.
   - **The tax** (2.08–2.83 s): Mo, still facing Lena and talking, sends his back arm the long way round (wind-up, smear reach, spear, lift, apex, smear back, chomp). The lift knocks Dex's second potato off the plate; it arcs over the edge and Biscuit jumps and snaps it out of the air (2.83 s).
   - 3.5 s Rosa leans in: "and you, Dex?" Only his red mouth answers: "mm-hm" (4.0 s, 4.17 s). She squints.
2. **The pop.** 4.5 s Dex tosses the phone; 4.75 s it lands face down in the fruit bowl (bowl squashes, an orange jumps out). 4.92 s squash, **5.0 s POP**: one stretch drawing, arms up, white burst behind him, all colour back. 5.42 s whip-line smear, **5.5 s every head turns to Dex at once**. 5.83 s Rosa's palm push (smear), 6.0 s her dessert lands at Dex's plate and wobbles. He grins.
3. **6.5–10 s, the title** on bottle green. Letters drop one per 2 drawings (a one-step gap for the space), the striped stack pops at 8.5 s. Biscuit hops in with the potato (8.67, lands 8.83, sits). 9.17 s the tagline, and Mo rises from the bottom edge, fork up, smug; 9.5 s he sees the dog has his potato: "!", the fork droops.

## Ident timing for Sound (`window.TL`, seconds; `window.TL_D` the same in drawings)

Drawing `d` is on 24 fps frames `2d` and `2d+1`, from `t = d / 12`. The page's beat grid is 0.5 s; at 121 BPM (0.496 s) the drift is under 0.05 s by 6.5 s, so the fades, the pop and the head-turn sit on the score's beats 2, 4, 6, 10 and 11 within a frame or so.

| `TL` key | t (s) | Frame (24) | Drawing | Event |
|---|---|---|---|---|
| `buzz` | 0.500 | 12 | 6 | Phone buzzes in Dex's lap (white buzz marks) |
| `handDrop` | 0.833 | 20 | 10 | Dex's hands drop under the table (smear) |
| `fadeHand` | 1.000 | 24 | 12 | **Fade 1**: arms and hands to outline |
| `fadeLegs` | 2.000 | 48 | 24 | **Fade 2**: legs, hips, shoes to outline |
| — | 2.083 | 50 | 25 | Mo's wind-up (fork up behind him) |
| `forkReach` | 2.167 | 52 | 26 | Reach: arm smear across the table |
| `fork` | 2.333 | 56 | 28 | **Fork spears Dex's potato** (jab lines), held 2 drawings |
| `forkLift` | 2.500 | 60 | 30 | Lift; the second potato pops off the plate and falls |
| — | 2.583 | 62 | 31 | Apex: potato high over the fruit bowl |
| — | 2.667 | 64 | 32 | Smear back to Mo |
| `crunch` | 2.750 | 66 | 33 | **Mo chomps** the potato (then chews to 5.0 s) |
| `dogSnap` | 2.833 | 68 | 34 | Biscuit jumps and snaps the falling potato |
| `fadeAllButMouth` | 3.000 | 72 | 36 | **Fade 3**: all of Dex outline except his mouth |
| `lean` | 3.500 | 84 | 42 | Rosa leans in |
| `question` | 3.583 | 86 | 43 | Bubble: "and you, Dex?" (to 4.5 s) |
| `mmhm1`, `mmhm2` | 4.000, 4.167 | 96, 100 | 48, 50 | The mouth opens: "mm-hm" |
| — | 4.250 | 102 | 51 | Rosa squints |
| `phoneToss` | 4.500 | 108 | 54 | Dex (outline) throws the phone up (arc, 3 drawings) |
| `bowlDrop` | 4.750 | 114 | 57 | **Phone lands face down in the fruit bowl**; bowl squash, an orange jumps (3 drawings) |
| `squash` | 4.917 | 118 | 59 | Dex squashes (anticipation) |
| `pop` | 5.000 | 120 | 60 | **POP**: stretch drawing, colour back, white burst (4 drawings) |
| `headTurnSmear` | 5.417 | 130 | 65 | Whip lines on Lena, Mo, Pip |
| `headTurn` | 5.500 | 132 | 66 | **All heads turn to Dex** |
| `dessertPush` | 5.833 | 140 | 70 | Rosa's palm on the dessert; 5.917 push smear |
| `dessertSlide` | 6.000 | 144 | 72 | **Dessert lands** at Dex's plate; wobble 4 drawings |
| `cut` | 6.500 | 156 | 78 | Hard cut to the title; `s` already falling |
| `letter1`…`letter5` | 6.667, 6.833, 7.000, 7.167, 7.333 | 160…176 | 80…88 | `s m a l l` land (squash) |
| `letter6`…`letter10` | 7.667, 7.833, 8.000, 8.167, 8.333 | 184…200 | 92…100 | `c h a o s` land (one-step gap for the space) |
| `shadowPop` | 8.500 | 204 | 102 | Striped stack pops out (3 drawings) with a burst |
| `dogIn` | 8.667 | 208 | 104 | Biscuit hops in bottom left, potato in mouth |
| `dogLand` | 8.833 | 212 | 106 | Biscuit lands (squash, dust), then sits at 9.0 |
| `tagline`, `moIn` | 9.167 | 220 | 110 | Tagline; Mo rises from the bottom right (overshoot 9.25, settle 9.33) |
| `moSee` | 9.500 | 228 | 114 | Mo sees the dog's potato: "!", fork droops |
| `end` | 10.000 | 240 | 120 | End |

Each title letter falls over the two drawings before it lands, squashes on the landing drawing, overshoots on `d+1` and settles on `d+2`.

### `window.TL_X` (screen x, px of 1920, for panning)

| Key | x | Key | x |
|---|---|---|---|
| `lena` | 330 | `plateLena` | 350 |
| `mo` | 650 | `plateMo` | 670 |
| `dex` | 1130 | `plateDex` | 1110 |
| `rosa` | 1450 | `platePip` | 1692 |
| `pip` | 1712 | `bowl` | 915 |
| `biscuit` (at the table) | 968 | `dessertStart` → `dessertEnd` | 1424 → 1248 |
| `titleBiscuit` | 300 | `title` | 960 (Mo's peek at 1660) |

## How the page is built

- **Place and props (POPW):** `dining` with `seats`, `boost` (cushions so the short sitters clear the table), `near`, `swing` and a butter `cloth`; draw order place → cast → `front()` → table props. Props are World's: `plate {food}` (Dex's plate loses slot 1 at the spear and slot 0 at the lift), `potato`, `fork {potato}` (grip in the fist), `fruitBowl {phone}`, `dessert` (flipped so Rosa pushes from her side), `potatoBowl`, `jug`, `phone`, `bubble`, `title`, `label`, `fx` (burst, speed lines, dust).
- **Cast (POPP v2):** `lena`, `mo`, `dex`, `rosa`, `pip`, `biscuit` (old ids work as aliases). Seated key drawings are built in the kit's units from the dining seat anchors (knees set so the shins drop under the cloth); hands are placed on canvas targets (plates, the bowl, Dex's lap, Mo's mouth) by a small damped solver, so the staging survives rig changes. Three passes per drawing: everyone's `back`, `body`, then `arms` after the props, so Mo's arm crosses the table in front of the bowl.
- **Absence:** Dex's absent parts use POPP's `absent` (a part list, then `true`); a field-coloured silhouette first hides what is behind him, so the chair and wall lines stop at his outline. The mouth is drawn back in tomato when only it is left.
- **SF3** uses the kit's own `sit` with `seat` heights.

## Look decisions (round 2)

- **No echo of the reference's beats or mapping.** The reference runs crowd on yellow → title on violet → figure on pink. Ours: a family at a table on **sky** → title on **bottle green** (style frame 3 on pink is a still, a sofa with two people, not a travelling figure).
- **Title colours:** pink face, tomato and white striped stack, on bottle green. No yellow letters, no violet field, no orange-red shadow pair.
- **One wide shot for the lunch:** every gag reads in the same frame (fork, plate, bowl, mouth, dog), so the eye can follow the tax and the fade together. The butter cloth closes the table so they read seated; the open space under it keeps the phone, Dex's legs and the dog.
- **Line:** about 2.6 px on faces, hands, props; absent outline 4.2 px for Dex on the sofa, kit default at the table.

## Review (full size, 480 px, beside `reference_frames.jpg` and `reference_cast.jpg`)

| Checked | Result |
|---|---|
| Beats and colour mapping | Reference: crowd on yellow → title on violet → one figure on pink over a line horizon. Ours: a seated family at a table on sky → title on bottle green. No crowd-with-phones, no travelling figure, no violet. |
| Title | Same technique the brief asks for (script, stacked striped shadow), but pink face, tomato and white stack, green field; no yellow letters, no orange and red pair. |
| Cast | No puffer, slip or red dress, cowboy, muscle man, skater or white-tee-green-trousers. Stylised skin on Rosa (pink) and Pip (peach), neither an archetype echo. Dex's red bucket hat is red, not a white cowboy hat. |
| SF3 on pink | The one pink field is a still sofa scene (kept by the brief), not a figure crossing a horizon. |
| At 480 px | Fork across the table, the outline Dex, the phone in the bowl, the pop and Biscuit all read. Plate potatoes are small, so the tax is sold by the arm and the potato on the fork. |
| Found and fixed this round | Cast read as standing behind a counter → World's cloth (butter) closes the table, knees spread. Pop drawing hid Dex's face under his sleeves → elbows out (the kit's `sit_pop` bend). Burst covered his face → drawn behind him, big on the pop drawing. Hand solver oscillated near the shoulder → damped solver; the chomp fork is aimed at Mo's actual mouth. Biscuit's head hidden by the cloth → he sits in front of it. Bubble over Dex's head → raised above both heads. Dog's title hop crossed the `s` → lowered. |
| On 2s | Decoded pairs (2d, 2d+1) differ by at most 0.008 mean grey level (codec noise); BT.709 tagged; 240 frames. |

## Not done or open

- Re-rendered on the final cast v2 kit (tomato Pip, Dex's drooping bucket hat) and World's anchor fix (`table.back` and `boost` in output px; the page reads `table.back` either way and uses seat tops, which did not move). `TL` diffed against the reported table: no change.
- Characters' table poses (`sit_eat`, `sit_reach`, `sit_ask`, `sit_offer`, `sit_pop`, `look`) and kit fork hands are not used: the page's seated keys and World's fork already hit every mark, and swapping them in would risk moving events Sound is mixing to.
- The page keeps test overrides (`lb`, `cl`, `tb`, `tc`, and the `lunch`/`title` modes); they do nothing unless set in the URL.
- No sound mux yet: `audio/ident_mix.wav` does not exist.

## Round 3: Brain Dose voice and palette test

The ident and `window.TL` are locked, unchanged since round 2 (40 keys, the same as the version I reported). Round 3 adds three page modes on the same lunch: `brain`, `short` and `sfb1`/`sfb2`. It also adds a palette switch. All three modes use the same lunch code, which reads its clock from `TL` (switched per mode: `TD` ident, `TS` Short, `TB` brain) and its staging from `SETS` (`wide` or `duo`).

### Outputs

| File | What it is |
|---|---|
| `out/brain_sample_bright.mp4`, `out/brain_sample_editorial.mp4` | The narrated sample, 51.75 s (the length of `audio/vo/vo.wav`), 1920×1080, 24 fps, 1242 frames, on 2s, silent. Identical motion in both, checked frame by frame. |
| `out/brain_short_bright.mp4`, `out/brain_short_editorial.mp4` | The Short: 12 s, 1080×1920, 288 frames, on 2s, silent. |
| `frames/SF_brain_{bright,editorial}_1.png` | Wide, the mm-hmm gag: Lena's wordless "…", Dex in outline but for his mouth, "mm-hm". |
| `frames/SF_brain_{bright,editorial}_2.png` | Two-shot, B07: Grandma's "?", Dex's outline mouth echoing the narrator's "mm-hmm", and Pip stopping mid-meal to watch. |

### Render

```
node ../../.claude/skills/cines-engine/scripts/canvas_render.js src/SF_pop.html seq brain@bright 0 51.75 raw.mp4 --size 1920x1080
node ../../.claude/skills/cines-engine/scripts/canvas_render.js src/SF_pop.html seq short@editorial 0 12 raw.mp4 --size 1080x1920
# then the same delivery encode as the ident (H.264 High, CRF 16, yuv420p, BT.709, faststart, -an)
node tools/shoot.js "src/SF_pop.html?m=sfb1&pal=editorial" frames/SF_brain_editorial_1.png 1920 1080 600
```

**Palette.** Set it with `?pal=bright|editorial` or a mode suffix (`draw('brain@editorial', t)`). The page calls `POPW.setPalette` and `POPP.setPalette`, falling back to its own copy of the shared map if they are missing. Then it re-reads its colours from `POPW.C`. Page-only colours: potato, crust and the phone glow. In editorial the phone keeps a cool cyan glow (`#CDEFFA` / `#86CFEA`), so the phone is the one live light in a muted room.

### The brain sample

The sample runs on the wide set and the absence device, timed to Sound's forced alignment. Timings come from `audio/vo/words.json` and `audio/vo/lines.json`. The resolved timing is embedded in the page between the `BRAIN_TIMING` markers, as `TB` (drawings), `BRAIN_LINES` and `BRAIN_SRC`. Every event sits on the 1/12 s grid.

| Event | Anchor |
|---|---|
| hands to outline | "Mostly." + 0.22 s |
| legs to outline | "phubbing" |
| caption "phubbing / phone + snubbing" | "Phone," to "An" |
| all but the mouth | "ordinary" |
| Lena's "…", mouth mm-hm ×2, label | inside the mm-hmm window (13.53–14.73) |
| Lena, Mo and Pip glance at each other | "phubbed" to "heard" |
| the three glance at Dex | "heard" to the theft |
| potato theft (10 drawings) and Biscuit's catch, then a deadpan hold | inside the theft window (21.90–23.50) |
| slow push-in, k 1 → 1.24 | "In" to the end of B05 + 0.4 s |
| source card "Dwyer, Kushlev & Dunn, 2018" | "experiment" to the end of B06 |
| cut to Dex's plate (k 1.85), a held still; Mo's fork creeps back and trembles | B06; the fork from "distracted" |
| cut to the two-shot (k 1.5) | B07 |
| Rosa leans | "Grandma" |
| "?" | "asks" |
| Rosa squints, Pip stops eating | "question" |
| Dex's mouth opens | "mm-hmm" |
| Dex looks up | "can't" |
| toss → bowl → squash → pop (cut wide) → head-turn | inside the pop window (43.22–44.62) |
| Dex looks at camera, deadpan | "Dex" |
| the dessert lands | "here." |
| Dex smiles, then a still hold | to 51.75 |

**Stillness.** In `TB.still` windows the idle loops freeze: B01, the deadpan after the theft, the B06 close-up, the end hold, and every pause of 0.6 s or more between words. Lena's chat, Mo's chat and Pip's bites also run 3× slower than in the ident. Only the phone's scroll, Biscuit's breathing and Mo's smug chewing keep moving.

`window.TL_BRAIN` gives the same events in seconds, plus `lines` and the `gags` windows. `window.TL_BRAIN_X` gives the screen x, out of 1920, of each sound source through the camera at that moment.

| Event | Seconds | | Event | Seconds |
|---|---|---|---|---|
| fadeHand | 4.75 | | cutTwoShot | 38.1667 |
| fadeLegs | 7.0 | | lean | 39.0 |
| fadeAllButMouth | 12.4167 | | question | 39.6667 |
| lenaAsk | 13.5833 | | mmhmEcho | 42.0 |
| mmhm1, mmhm2 | 13.9167, 14.0833 | | lookUp | 42.4167 |
| glanceEach | 16.8333 | | phoneToss | 43.25 |
| glanceDex | 19.25 | | bowlDrop | 43.5 |
| forkReach | 22.0833 | | squash | 43.6667 |
| fork | 22.25 | | pop, cutWide | 43.75 |
| forkLift | 22.4167 | | headTurnSmear | 44.1667 |
| crunch | 22.6667 | | headTurn | 44.25 |
| dogSnap | 22.75 | | lookToCamera | 45.5 |
| pushInStart, pushInEnd | 23.5, 31.0833 | | dessertPush | 48.8333 |
| cutClose | 31.5833 | | dessertSlide | 49.0 |
| forkWiggle | 34.1667 | | end | 51.75 |

### The Short (9:16, 12 s)

The Short is re-staged, not cropped. The `duo` set puts Dex (x 960) and Rosa (x 1200) side by side, with the fruit bowl small between them and Biscuit under Rosa. Mo is off-frame left: only his arm and fork reach in.

A camera (`SHORT_CAM`, k 2.0 at 770, 130) frames that staging at 1080×1920. Because the camera scales the canvas, line widths scale with it (k 2 ≈ the 2.2× the kit suggests).

POPP anchors come back in device px, so `userPts()` maps them back through the inverse transform. Labels outside the ident get a field-coloured halo.

The beats:
- 0–3 s: Dex already absent (hands, then legs, then all but the mouth); the uncle's arm takes the tax and Biscuit snaps the second potato.
- 4–7 s: Grandma leans in with "and you, Dex?"; mm-hm; the phone goes into the bowl; the pop.
- 8–12 s: the dessert slides; Dex looks at camera and, without looking, palms it away from the uncle's second fork. The fork stabs the cloth.

`window.TL_SHORT` gives the Short's events in seconds; `window.TL_SHORT_X` gives screen x in px of 1080.

### Palette verdict

**Editorial is stronger with this narrator.** The slate field and ochre cloth recede, so the absence device carries the frame. Outline Dex, his tomato mouth and the cyan phone are the brightest things on screen. That matches the dry, unhurried read, and the deadpan holds feel intentional rather than paused.

Bright still wins for the wordless ident and the Short's thumbnail punch. In editorial, Rosa's skin stays away from rose fields, and Pip's wellies sit under the table on slate, not on the ochre cloth.

## Round 4: cold-open fixes (supersedes the Round 3 brain timing)

The brain sample is now the long-form cold open: **50.25 s**, timed to the re-assembled `audio/vo/vo.wav`. **Editorial is primary.**
- Outputs: `out/brain_sample_editorial.mp4` and `out/brain_sample_bright.mp4`, 1920×1080, 1206 frames, on 2s, silent.
- Re-time: `python3 tools/brain_time.py`. It reads `audio/vo/words.json` (with Sound's line ids) and `lines.json`, writes `TB` between the page's `BRAIN_TIMING` markers and asserts that every gag sits inside its window.

1. **The opening.** The dissolve (`fadeHand`, 3.5 s) starts on "Mostly." (3.45 s), on the first drawing inside the word.
2. **B07, "Then Grandma asks a question Dex can't answer."** The moment is silent. After "question", Dex's outline mouth hangs open (39.67–40.17 s), with a tiny empty "…" bubble beside Grandma's "?". Nothing comes out, and it shuts before the narrator says "Dex". There is no label and no sound. The audible mm-hm is only in the first window, answering Lena. If a future read leaves no pause after "question" (under 0.45 s), the script puts the open mouth at the head of the pop window instead.
3. **The study cutaway (22.5–37.17 s, B05–B06).** One overhead split screen built with World's `POPW.tableTop` and its top-down props, with `POPP.hand` for the hands:
   - Left panel, card "phones out": four phones glowing among the plates; the dish has gone cold, with no steam. The diners' forearms and hands are absent: field fill with a line. One scrolls from the start, one drifts to its phone, one puts its fork down for the phone, and one phone buzzes before its hand drifts over.
   - Right panel, card "phones away": a roll is lifted, passed across and taken home; a fork takes a potato from the steaming centre dish; the plates are emptier by "enjoyed".
   - Every move lands on a word, with one in-between drawing; idle loops freeze in the voice's pauses. The source card stays lower left. It cuts back to the lunch two-shot for B07.
   - The old B05 push-in, the B06 close-up and Mo's fork wiggle are gone.

| Event | s | | Event | s |
|---|---|---|---|---|
| fadeHand | 3.5 | | studyPhoneBuzz | 33.0833 |
| fadeLegs | 5.9167 | | studyPlatesEmptier | 35.1667 |
| fadeAllButMouth | 11.4167 | | studyOut (cut to the two-shot) | 37.1667 |
| lenaAsk / mmhm1 / mmhm2 | 12.5 / 12.8333 / 13.0 | | lean / question | 37.9167 / 38.5833 |
| glanceEach / glanceDex | 15.75 / 18.1667 | | dexMouthOpen / dexMouthShut (silent) | 39.6667 / 40.1667 |
| forkReach / fork / forkLift | 21.0833 / 21.25 / 21.4167 | | lookUp | 41.0 |
| crunch / dogSnap | 21.6667 / 21.75 | | phoneToss / bowlDrop / squash | 41.75 / 42.0 / 42.1667 |
| studyIn | 22.5 | | pop (cut wide) | 42.25 |
| studyHandToPhone | 23.5 | | headTurnSmear / headTurn | 42.6667 / 42.75 |
| studyBreadLift / Pass / Taken | 24.3333 / 25.6667 / 26.25 | | lookToCamera | 44.0833 |
| studyForkDown | 27.1667 | | dessertPush / dessertSlide | 47.4167 / 47.5833 |
| studyDishServe / DishHome | 29.1667 / 29.6667 | | end | 50.25 |

`TL_BRAIN_X` gives the study's sources in frame px:
- hand to phone 261, fork down 697, buzz 693 (left panel);
- bread 1443, dish 1463, plates 1443 (right panel);
- Dex's mouth 818 (the two-shot).

Test mode: `?m=study&t=` draws the cutaway alone.
