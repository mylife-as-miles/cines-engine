# Footage and music log: Crownfall Open Game Jam trailer

Logged 2026-12-19 so the editor can cut on these moments without watching every source.

**Method.** Every source was probed with `ffprobe`. Each capture got a contact sheet at 0.5 s steps, then denser sheets
(every 2 to 3 frames, and single frames around the kills) over its best stretches. The films got sheets at 1 to 4 s
steps, then 0.125 to 0.5 s steps over their key beats. Every capture was scanned frame by frame for black frames,
repeated frames and cuts (`out/analysis/*.frames.txt`). The music was measured with ffmpeg `ebur128`, a 50 ms RMS
scan and a numpy spectral-flux onset detector. Every time below was read off those sheets and scans, not taken from
earlier notes. All the material stays on this machine, in the git-ignored `out/`.

**Paths.**

- Captures: `out/footage/captures/<take>/take.mp4` and `take.json`. These were extracted from branch
  `trailer-captures`, and every blob hash was checked.
- Films: `out/footage/films/`. These were copied from the working tree's `main game/public/video/`, and their SHA-256
  hashes match `provenance.json`.
- Notes from trailer-v5: `out/footage/CAPTURE_REPORT.md` and `out/footage/SHOT_INVENTORY.md`.
- Sheets: `out/sheets/`. Measurements: `out/analysis/`.

**Timecodes.** Capture times are seconds from the start of the file, with frame numbers in brackets (24 fps, so frame
f is at f/24 s). Film times are seconds in the source file.

## 1. Sources

| # | File | Res | fps | Length | Audio | HUD? | Quality | Verdict |
|---|---|---|---|---|---|---|---|---|
| C01 | captures/01-a1-opening-position-wide | 1920×1080 | 24 | 6.000 s (144 f) | none | yes, arena HUD (§2) | Clean. Static seat camera, armies idle. | Usable (Eclipse establishing shot) |
| C02 | captures/02-a2-pawn-duel | 1920×1080 | 24 | 10.000 s (240 f) | none | yes, plus "Skip fight" and a speech caption | Excellent duel. **Black from 6.333 to 8.958 s (f152–f214)**: the main-branch NaN-bloom bug. The first 0.25 s after it are washed out. | **Strong** (0.7–6.3 s and 9.0–10.0 s) |
| C02b | captures/02b-a2-second-pawn-duel | 1920×1080 | 24 | 5.958 s (143 f) | none | yes | Clean. A blood pool from the earlier capture sits lower left. | **Strong** |
| C03 | captures/03-a3-bishop-spell | 1920×1080 | 24 | 6.875 s (165 f) | none | yes | Clean spell. 3.9 to 6.3 s is washed white by bloom (the claim glow). | **Strong** (1.0–3.9 s) |
| C04 | captures/04-a4-queen-summon | 1920×1080 | 24 | 9.458 s (227 f) | none | yes | Clean. Heavy gore from 4.2 to 7 s. **The wyvern model is CC BY 4.0 and needs a credit (§5).** | **Strongest source** |
| C05 | captures/05-a5-checkmate-downfall-result | 1920×1080 | 24 | 18.958 s (455 f) | none | yes, plus "Skip ending", captions and the result panel | Good to 6.3 s. **From 6.29 to 14.8 s the backdrop renders as flat, untextured brown and grey cut-outs.** 0 to 0.33 s is washed out, coming out of the black bug. | **Strong** (0.5–6.3 s); 6.3–14.8 s usable if graded or cropped |
| C06 | captures/06-a6-violet-night-wide | 1920×1080 | 24 | 6.000 s (144 f) | none | yes, arena HUD | Clean, rich purple. Static high wide shot. | Usable (best establishing shot) |
| C07 | captures/07-b1-overview | 1920×1080 | 24 | 11.500 s (276 f) | none | **heavy**: village HUD (§2) plus speech bubbles | Clean, slow orbit seen from above. Dark edges. | Usable with a crop |
| C08 | captures/08-b1-churchyard | 1920×1080 | 24 | 11.500 s (276 f) | none | **heavy**, plus bubbles | From about 5 s, the foreground tree draws **black leaf-card shapes** on the left third. | Usable from 0 to 4.5 s |
| C09 | captures/09-b1-village-pond | 1920×1080 | 24 | 11.500 s (276 f) | none | **heavy**, plus bubbles | 0 to 0.45 s shows an empty dark panel box while the HUD animates in. Foreground branches pass at 2.0–3.0 and 4.0–5.0 s. | Usable as a calm insert |
| C10 | captures/10-b2-people-follow-a-villager | 1920×1080 | 24 | 13.000 s (312 f) | none | **dominant**: Watch list, Following panel | Static Overview. The follow camera never moves. A "Now playing" toast appears. | Weak (UI demo only) |
| C11 | captures/11-b4-quest-elderbloom-village-emulation | 1920×1080 | 24 | 12.000 s (288 f) | none | Quest panels in the world | Quest **emulation**: a flat miniature on a bare plane. A dark shape floats in the sky. The ground texture pops between 0.5 and 1.0 s. The head is held still from 0 to 4 s, so those frames repeat. | **Unusable**: not desktop, and not cinematic |
| F1 | films/crownfall-opening.mp4 | 1280×720 | 24 | 241.408 s | AAC 48 kHz stereo: narration, music (includes track 3), SFX | no HUD; **subtitles burned in** at y≈635–665 of 720 | Code-drawn illustration, CRF 28 (soft when scaled up 1.5×) | Inserts for story and lore |
| F2 | films/crownfall-prologue.mp4 | 1280×720 | 24 | 356.000 s | AAC 48 kHz: voices, music (includes track 3), Stable Audio SFX | **subtitles burned in** (same band) | As F1 | Inserts for story and lore |
| F3 | films/crownfall-ealdholt-opening.mp4 | 1280×720 | **30** | 30.000 s | AAC 48 kHz: Stable Audio cue and SFX | none | In-engine village. 30 fps needs conforming to 24 fps (§5). **7.52–16.8 s uses unlicensed FIRST BLOOM camera moves** | **Strong** (17.2–24.7 s) |
| F4 | films/crownfall-opening-titles.mp4 | 1280×720 | 24 | 28.333 s | AAC 48 kHz | none | Text cards | Title reference only |
| F5 | films/crownfall-end-credits.mp4 | 1920×1080 | 24 | 182.253 s | AAC 44.1 kHz ("Sanguis et Terra") | none | Text cards in 1080p | Possible end card (title about 18–30 s) |

All the captures come from the creator's GPU (Quadro T1000), recorded on a virtual clock and encoded at CRF 16. The
frame-difference scan found **no dropped or repeated frames, so no stutter**, in any desktop take. The one exception
is C02's black stretch.

## 2. The HUD, and crops that hide it

Coordinates are source pixels at 1920×1080. The crops are drawn on real frames in `out/sheets/hud-safe-crops.jpg`.

- **Arena takes (C01–C06).** The HUD sits in these places:
  - Players panel, top left: x 0–320, y 0–240.
  - Toolbar (Undo, Flip board, Sound, Resign, Rematch, Back to Play), top right: x 960–1905, y 15–80.
  - MOVES panel, right: x 1600–1905, y 93–350. A VIEW hint sits under it while there is no fight.
  - "Esc Skip fight" or "Skip ending" button, bottom left: x 18–150, y 1018–1062.
  - Speech caption, bottom centre: about x 835–1085, y 1010–1068.
  - C05 ends with the result panel (CHECKMATE, AETHELGARD WINS, "The Fall of Solforiz", PLAY AGAIN) at about
    x 660–1260, y 190–890, the centre of the frame, from 15.92 s onward.

  **HUD-free 16:9 window: 1280×720 with x 320–1600, its top edge anywhere from y 82 to y 285.** That is a 1.5× scale-up
  to 1080p. v5 cropped 1.45–1.6× and accepted a sliver of HUD. A 2.39:1 letterbox (1920×803) does not clear the
  HUD on its own.
- **Village takes (C07–C10).** The HUD sits in these places:
  - MY LEGACY / HOUSE EALDHOLT title and Chronicle link, top left: x 0–390, y 0–180.
  - Home / Play / pause, top right: x 1625–1880, y 28–70.
  - Observer panel (time, sky, bandits, Follow a villager), right: x 1440–1880, y 113–820.
  - "Now playing" toast: x 1493–1793, y 809–907.
  - Views / Watch / Houses / Camera toolbar, bottom centre: x 683–1170, y 989–1056.
  - Key hints, bottom left: x 40–336, y 1025–1047.

  **HUD-free 16:9 window: 1424×801 at x 8, y 184** (a 1.35× scale-up). The villagers' speech bubbles float in the
  world and cannot be cropped out.
- **Films.** They have no game HUD. The subtitles in F1 and F2 sit at y≈635–665 of 720. A 2.39:1 letterbox (1280×536,
  y 92–628) hides them, which is how v5 did it.

## 3. Moments, best first within each category

### A. Kills and duels

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| A1 | C02 | **0.708–3.417 s (f17–f82)**. Cut on the kill at **2.708 (f65)** | The camera whips from the seat down into the Combat Director's duel camera (f17–f26). The steel-and-blue Aethelgard Pawn (tower shield) fights the Solforiz Pawn (red round shield): clash at f31 (1.29), counter at f44 (1.83), **killing blow at f65**. Frames f65–f67 are a desaturated hit flash, and colour returns at f68. The Solforiz Pawn falls from f70 (2.92) and lands at about f82. | Medium close, low angle, against a dark arena | Full arena HUD. Caption "What, no! I don't want to die!" bottom centre. "Skip fight" bottom left | The white tiles bloom hot. Otherwise clean |
| A2 | C02b | **1.333–3.333 s (f32–f80)**. Kill at **2.875 (f69)** | Second duel, reversed: shield bash at f38 (1.58) with an orange flash. Orange strike flash f66–f68, then **the Solforiz spear impales the Aethelgard Pawn** (f69–f78, held 2.88–3.31). The victim falls from f74 (3.08). | Medium wide, low, three-quarter view | As A1 | An old blood pool in the lower left |
| A3 | C02b | **3.875–4.417 s (f93–f106)** | The victor stands over the fallen Aethelgard Pawn in a spreading blood pool, with a spear tip in the foreground. A strong "the fallen" frame. | Close, from above | As A1 | Moderate gore |
| A4 | C02b | 1.042–1.333 s (f25–f32) | The camera dives from the Player 2 seat onto the duel square. Good energy as a whip transition. | Moving, high to low | As A1 | – |
| A5 | C02 | 3.417–4.000 s (f82–f96) | The Solforiz Pawn lies dead in blood, its killer stepping back. | Medium, from above | As A1 | Gore. v5 cut on the blow instead |
| A6 | C02 | 4.042–5.792 s (f97–f139) | Lingering close on the body and the blood pools. | Close, from above | As A1 | Lingering gore. Avoid for a public audience |

### B. Spells

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| B1 | C03 | **1.458–3.458 s (f35–f83)**. Peak frame **2.30 s (f55)** | The Aethelgard Bishop's **frost-line**: the board goes dark under a spotlight. A line of ice crystals erupts across the squares toward the Solforiz Pawn (f37–f47). A white glyph flash hits at f47–f51 (1.96–2.12). The Pawn is struck and frozen in a wall of glittering ice, with a great blade of ice through it (f52–f75). The ice shatters and melts away (f76–f92, 3.17–3.83). | Low, medium wide across the board | Full arena HUD. Caption bottom centre | 1.96–2.12 s is intentionally near-monochrome (impact) |
| B2 | C03 | 1.042–1.458 s (f25–f35) | The spell camera settles in the dark with a spotlit centre. Good as a pre-hit beat. | Medium wide | As B1 | – |
| B3 | C03 | 0.625–1.042 s (f15–f25) | Whip from the seat into the spell camera (a bright flash on the tiles). | Moving | As B1 | Overexposed |
| – | C03 | 3.9–6.3 s | The board floods white with bloom (the claim). | – | – | **Avoid**: washed out |

The summoning glyph in C04 (§C2) also plays as a spell.

### C. Summons (wyvern, phoenix, undead)

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| C1 | C04 | **2.167–4.167 s (f52–f100)** | **The Aethelgard Queen's wyvern hangs in the sky before the black eclipse.** It spreads 30 m wings over the board. Behind it stand a giant skull, a colossal stone hand and lava falls, and a second wyvern of the flock circles at the left. It dives at f100–f104. **The single most epic image in the footage.** | Wide, low | Full arena HUD. The left panel shows CHECK | Washed sepia sky (that is the look). **Needs the CC BY credit for the wyvern** |
| C2 | C04 | **0.917–1.833 s (f22–f44)** | **The summoning glyph**: between the wyvern's talons, a blazing ice-blue hexagonal sigil X-rays the Solforiz Queen down to her skeleton. | Extreme close | Full HUD | 0.667–0.833 s is an intentional desaturated flash. The talons are wyvern (credit) |
| C3 | C04 | 0.000–0.625 s (f0–f15) | The wyvern stoops out of the dark sky toward the lit board. | High wide | Full HUD | Dark. Wyvern visible (credit) |
| C4 | C04 | 1.875–2.167 s (f45–f52) | A giant talon passes the camera, then the wyvern rises (a fast swoop). | Close, then wide | Full HUD | Wyvern visible |
| C5 | C04 | 4.167–5.500 s (f100–f132) | **Fatality**: the wyvern strikes the Solforiz Queen. Head and leg are severed and body parts fly through a red spray. | Low wide | Full HUD | **Heavy gore.** v5 left out f110–f220 |
| C6 | C04 | 8.250–9.458 s (f198–f227) | The Aethelgard Queen claims the fallen Queen (red-robed figure on the board edge). | Low wide | Full HUD | Gore remains on the board |
| – | – | – | **Phoenix (Solforiz) and undead (Kwind-09): no footage in the available sources.** v5's phoenix, wyvern-stump, undead and VFX reels are not on any fetched branch or on this disk. A new in-engine capture is needed to show them. | – | – | – |

### D. Checkmate and the downfall

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| D1 | C05 | **2.167–3.292 s (f52–f79)** | **Checkmate face-off**: the cloaked Aethelgard Queen with her glowing staff stands before the sun-crowned Solforiz King and his court. The eclipse and ruins are behind them. | Low medium | Full arena HUD. Left panel shows VICTORY. "Skip ending" | Clean |
| D2 | C05 | **3.333–6.250 s (f80–f150)** | **The Solforiz army lays down its arms** (f94, 3.92) **and kneels** (f142, 5.92) as the camera eases back over the board. | Low wide | As D1. Caption from about f185 | Clean but dark |
| D3 | C05 | 6.292–10.375 s (f151–f249) | Close two-shot: the Solforiz King bows his head to the Aethelgard Queen's light, and **kneels at f240 (10.0)**. Caption: "Where do we go now? Where?" (Solforiz Pawn, from f185). A wyvern flies over. | Close | As D1 | **Backdrop renders as flat untextured cut-outs.** Wyvern (credit) |
| D4 | C05 | **10.417–14.792 s (f250–f355)** | The Aethelgard King with raised sword and his army stand over the kneeling, ashen Solforiz. Caption: **"It's over. Let my people go home."** (f260–). A wyvern crosses at about 12.5. | Low wide | As D1 | Flat brown backdrop band (same defect). Wyvern (credit) |
| D5 | C05 | 0.500–2.000 s (f12–f48) | High wide of the board at the moment of checkmate, the losing side tinted red. | High wide | As D1 | – |
| D6 | C05 | 14.792–15.875 s (f355–f381) | Swoop up to a high wide of the finished board, with blood on the squares. | Moving to high wide | As D1 | – |
| D7 | C05 | 15.917–18.958 s (f382–f455) | Result panel: **CHECKMATE, AETHELGARD WINS**, "Solforiz is checkmated", 6 moves, 0:29. | High wide with a panel | **The panel (x 660–1260, y 190–890) is the content** | UI |
| – | C05 | 0–0.333 s (f0–f8) | A backlit eclipse silhouette straight after the black bug. | – | – | Washed out. Avoid |

### E. Wide arena shots

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| E1 | C04 | 2.167–4.167 s (f52–f100) | The Eclipse arena at full scale: the eclipse, skull, colossal hand, lava falls and the board (= C1). | Wide | Full HUD | Wyvern (credit) |
| E2 | C06 | **0–6.000 s (whole take)** | **Violet Night**: the whole board in a purple, lava-cracked arena with glowing crystals. Both armies idle (Solforiz in amber, Aethelgard in steel and blue). | Static high wide | Full HUD | Clean. The best colour |
| E3 | C01 | 0–6.000 s (whole take) | Eclipse arena, opening position. Both armies idle, amber and teal. | Static high wide | Full HUD | Clean but flatter than E2 |
| E4 | C02 | 9.167–10.000 s (f220–f240) | The camera swings from the backlit eclipse down over the Solforiz ranks to a high wide of the board. | Moving to high wide | Full HUD | The first frames are washed (bloom recovering after the black stretch) |
| E5 | C02b | 4.542–5.958 s (f109–f143) | Swoop out to a high wide, settling on the board's glow. | Moving to high wide | Full HUD | – |
| E6 | C03 | 6.458–6.875 s (f155–f165) | Fast pull back to a wide of the board. | Moving | Full HUD | – |

### F. The village (My Legacy, House Ealdholt)

| Rank | File | In – out | What happens | Framing | HUD | Defects |
|---|---|---|---|---|---|---|
| F1 | F3 Ealdholt film | **17.2–24.7 s** | The camera swoops round the white church towers, banks through the treetops and rises until the village lies in its woods. This is the film's own camera move (licensed). | Aerial, moving | **None** | 720p30 (conform to 24 fps, §5). Treetop foliage is a little dark |
| F2 | F3 | 0.6–4.6 s | Before dawn: dark mountains and woods, clouds lit as the sky turns. | Wide, near-static | None | Dark, slow |
| F3 | F3 | 4.6–7.5 s | Morning: a low run along the churchyard road, graves and flowers either side. | Low tracking | None | **Stop at 7.5**: after 7.52 s the camera moves are FIRST BLOOM's, with no licence |
| F4 | F3 | 25.5–26.6 s, then 26.6–30.0 s | Golden embers rise over the dusk village, then **HOUSE EALDHOLT** in gold (MY LEGACY). | Wide, then title | None | – |
| F5 | C08 | 0–4.5 s (f0–f108) | The white timber church front among red poppies, seen from below. The camera starts its slow orbit. | Low medium | Heavy village HUD. Crop §2. Speech bubbles | Black leaf cards appear from about 5 s |
| F6 | C07 | 4.0–11.0 s (f96–f264) | The whole village seen from high above on a slow orbit: church, pond, long houses, villagers' bubbles ("I'm telling the priest!"). | High wide | Heavy. Crop §2 | Dark vignette. Bubbles stay |
| F7 | C09 | 0.5–11.5 s (f12–f276) | Lily pond with fenced bank and poppies. Foreground branches pass at 2.0–3.0 and 4.0–5.0 s and work as natural wipes. | Medium wide | Heavy. Crop §2 | 0–0.45 s: an empty panel box |
| F8 | C10 | 2.0–13.0 s | Overview with the villagers' bubbles. The Retired Guard says "Eyes on the road." at f203 (8.46). | High wide | **The panels dominate** | Weak |
| – | C11 | – | Quest emulation miniature | – | – | **Unusable** (§4) |

### G. Story and lore inserts from the game's films (code-drawn cinematics, not gameplay)

| Rank | File | In – out | What happens | Notes |
|---|---|---|---|---|
| G1 | F1 opening | **141.0–143.5**, then **143.5–146.5** | The King's Gambit: a chessboard laid on a red battlefield with the city on the horizon, then a torch-lit hall board with living pieces in ranks. | The turn from war to chess. Subtitles: letterbox |
| G2 | F1 | **111.75–113.0** (cut in at 110.95) | The First-Born's eye, a slit golden pupil filling the frame. It blinks at 111.38–111.62, then the pupil **dilates at 112.5–112.9**. Dissolves at 113.0. | A single image of threat |
| G3 | F1 | 109.62–110.9 | The First-Born's head and neck rise over the city wall, the eye igniting at 110.0. | Pairs with G2 |
| G4 | F1 | 27.0–29.4, then **29.4–31.0** | The Sovereign Crown floats over the map, then **shatters into gold shards**. | Impact beat |
| G5 | F1 | 182.0–186.0, then **186.0–187.5** | Board with red-lined squares and figures, then **fire eats the board's edges**. | Montage hit |
| G6 | F1 | 11.5–16.5, then 17.0–20.5 | The Hollow King in a gold mandorla, then his face burns away to a hole. | Iconic |
| G7 | F1 | 89.5–92.5 | The First-Born over a burning village in the snow. | Alternative for the coup |
| G8 | F2 prologue | **43.0–46.0** | A rider on the First-Born across the full moon. | The coup in one image. Caption "Down on the city! Burn!" |
| G9 | F2 | 48.8–52.0 | Fire rains on the capital, then the burning city. | – |
| G10 | F2 | 95.5–98.5 | Sive carries the heir through the burning streets. | – |
| G11 | F2 | 217.5–220.5 | The Knight's move drawn in light across the board. | Chess cleverness |
| G12 | F2 | 280.0–285.5, then 288.0–290.5 | The pyre: Cael on the iron grate among hooded men, then his profile against the flames. | Death |
| G13 | F2 | 324.0–326.8, then **327.0–330.4** | The Wyrdmark: a body rises, then a silhouette lifts its hands to white light. | Awakening. Good near the end |
| G14 | F5 credits | about 18–30, then about 168–182 | CROWNFALL / AETHELGARD title cards in 1080p. | Possible end card. The trailer may draw its own |
| G15 | F4 titles | 0–8, then 16.5–27 | PROJECT EON mark, then the CROWNFALL / AETHELGARD title. | 720p |

## 4. Unusable or weak sources

- **C11 (Quest Elderbloom emulation): unusable.** It is Quest WebXR emulation, not desktop, and the author asked for
  desktop only. It shows a flat miniature on a bare plane, a dark object floating in the sky, a ground-texture pop at
  0.5–1.0 s, and a head held still for 0–4 s.
- **C10 (people follow):** a UI demo only. The camera never follows anyone.
- **C02 6.333–8.958 s:** black (the bug). **C03 3.9–6.3 s:** white-out. **C05 0–0.33 s:** washed out.
- **C05 6.29–14.8 s:** a flat, untextured backdrop. Usable only if graded dark, kept short or cropped toward the
  figures.
- **C08 from about 5 s:** black leaf cards in the foreground tree.
- **F3 7.52–16.8 s:** not licensed (FIRST BLOOM camera moves).

## 5. Credits, licences and handling notes

- **Wyvern: CC BY 4.0.** "Zagmatorah - An Ancient Dragon" by Seth Santos (@Seth7Santos), via Sketchfab, needs a
  credit wherever it appears (`main game/public/models/crownfall-wyvern.CREDITS.md`). It appears in **C04
  throughout**, and the Eclipse arena's ambient **wyvern flock** (same model, `arena-wyverns.ts`) flies through C05
  6.4–14.6 s and other Eclipse shots. Either put the credit in the trailer's end card, or avoid these shots. v5 avoided
  them.
- **Gore:** C04 4.2–7 s, and C02 / C02b after the kills, are graphic (Violence: Full). Cut on the blow if the jam's
  audience or rating needs it.
- **Ealdholt film (F3):** the Elderbloom model is under the Fab Standard License and is private (never into git or a
  generative service). Use only 0.6–7.5 s and 17.2–30 s. F3 is **30 fps**: on a 24 fps timeline, either play every
  frame at 24 fps (0.8× speed, smooth and stately), or expect a dropped-frame judder on the fast swoop.
- **Film soundtracks:** F1 and F2 mix narration, music and SFX in one stream, and both contain track 3 (La Fêlure
  Demeure). Use their pictures only, unless track 3 is cleared.
- **Scaling:** the films are 720p (CRF 28), so 1.5× to 1080p softens them, especially F1 and F2's line art. A
  HUD-free crop of a capture is also 1.5×.

## 6. Music

All 26 tracks are in `/home/user/crownfall/main game/public/audio/soundtrack/`. Track numbers follow the game's
manifest (`shared/menu/soundtrack.ts`). All are MP3 at 192 kb/s, 44.1 kHz stereo, except track 3 (48 kHz, 180 kb/s).
SHA-256 is the first 16 hex characters.

| # | Title | File | Duration | SHA-256 (16) | Licence / provenance note |
|---|---|---|---|---|---|
| 1 | Sanguis et Terra | sanguis-et-terra.mp3 | 182.28 s (3:02.3) | 234f9f2af1889a25 | One of the creator's six ("user-supplied, authorized for Crownfall"). The credits say "composed by Osita Miles". No embedded tags. Also the end-credits score; used in v5 |
| 2 | Le Roi Muet | le-roi-muet.mp3 | 163.45 s (2:43.4) | 1f0c2ffed5eebd12 | Creator's six. No tags. Used in v3 and the prologue |
| 3 | La Felure Demure (tag: "La Fêlure Demeure") | la-felure-demure.mp3 | 168.84 s (2:48.8) | d961f13a2207179d | ⚠ **Embedded comment: "made with suno; created=2026-10-24T05:06:50Z; id=e3d3cc51-…"**, artist myles4miles, with French lyrics. **Excluded** until the author says which Suno plan made it (design/DECISIONS.md). It is also in the opening and prologue mixes |
| 4 | Krom Shahid | krom-shahid.mp3 | 127.74 s (2:07.7) | 4a8a88685f4494b0 | Creator's six. No tags |
| 5 | Cyning Slieht | cyning-slieht.mp3 | 176.12 s (2:56.1) | feed6d0e751e1bed | Creator's six. No tags |
| 6 | Slay the Iron Slave | slay-the-iron-slave.mp3 | 155.87 s (2:35.9) | 05f48d646dc3ab03 | Creator's six. No tags |
| 7 | El Tolea se el Carilel Sonne (The Hour the Bell Rings) | korvenic-the-hour-the-bell-rings.mp3 | 177.35 s | b7b31fb0775526a9 | ⚠ Songs of the Interregnum: **made with Google Lyria 3.5** (Gemini API), carries a SynthID watermark, sung in a constructed language. This and every row below |
| 8 | Va-drinch-t! (Strike!) | korvenic-strike.mp3 | 158.17 s | bac30fc5e92f0b0e | Lyria 3.5 ⚠ |
| 9 | Cloch' Vreuche Pas (The Bell Does Not Stop) | korvenic-the-bell-does-not-stop.mp3 | 177.76 s | 880e534baff5f3e5 | Lyria 3.5 ⚠ |
| 10 | Ix Carilix (The Fractured Bell) | korvenic-the-fractured-bell.mp3 | 181.37 s | dda273c578432f92 | Lyria 3.5 ⚠ |
| 11 | Al-Taral di al-Masrajin (The Night of Lamps) | kharzani-the-night-of-lamps.mp3 | 181.05 s | 2b5b6b06fa0a646d | Lyria 3.5 ⚠ |
| 12 | Ihriq al-Arbayam (Light the Engine) | kharzani-light-the-engine.mp3 | 181.42 s | c26cb5c69913e4c5 | Lyria 3.5 ⚠ |
| 13 | Masraj di al-Milh (The Salt Lantern) | kharzani-the-salt-lantern.mp3 | 176.25 s | 29950d2bd9a19c4e | Lyria 3.5 ⚠ |
| 14 | Iqwiq, Qalaj (Sleep, Child) | kharzani-sleep-child.mp3 | 174.86 s | abab2356ca702ae4 | Lyria 3.5 ⚠ |
| 15 | Rivergarthes Geot (Rivergarth's Lament) | old-aethel-rivergarths-lament.mp3 | 166.22 s | b4f8dfbb3ecc1aa9 | Lyria 3.5 ⚠ |
| 16 | Eahta Blod-Sealar (Eight Blood-Seals) | old-aethel-eight-blood-seals.mp3 | 162.77 s | f60b6efcfc0f8e65 | Lyria 3.5 ⚠ |
| 17 | Ellefen at Cold Harrow (Eleven at Cold Harrow) | old-aethel-eleven-at-cold-harrow.mp3 | 181.76 s | 78a923d563c6fe25 | Lyria 3.5 ⚠ |
| 18 | Blaca, Ealdholtes Cild (Sleep, Child of Ealdholt) | old-aethel-sleep-child-of-ealdholt.mp3 | 180.14 s | fdc5da8d273dadc4 | Lyria 3.5 ⚠ |
| 19 | Na Aelyr (Do Not Wake) | drakonic-do-not-wake.mp3 | 178.99 s | f67cb2c81ab301aa | Lyria 3.5 ⚠ |
| 20 | Vael Aryth (The Sky Falls) | drakonic-the-sky-falls.mp3 | 160.76 s | e3bb48b77dfecadb | Lyria 3.5 ⚠ |
| 21 | Vael-bryna (The First Stoop) | drakonic-the-first-stoop.mp3 | 151.01 s | 997fbb724590f40c | Lyria 3.5 ⚠ |
| 22 | Sevrin (Rejection-Fear) | drakonic-rejection-fear.mp3 | 172.93 s | 612d50e9c8e7d8e1 | Lyria 3.5 ⚠ |
| 23 | Handle wa Credit-Ping (The Name Is Written) | kwind-the-name-is-written.mp3 | 177.82 s | ded1da143b7a36f0 | Lyria 3.5 ⚠ |
| 24 | Doors: Log Lock-Live (Minute One) | kwind-minute-one.mp3 | 181.42 s | f068017f8f4deb8b | Lyria 3.5 ⚠ |
| 25 | Shift-Bell: Run (The Last Stroke) | kwind-the-last-stroke.mp3 | 156.34 s | 2fc402c91d1ebead | Lyria 3.5 ⚠ |
| 26 | Up-Credit: Null (Hope Is Unverified) | kwind-hope-is-unverified.mp3 | 180.90 s | fddba4b9d6b33384 | Lyria 3.5 ⚠ |

Track 3 is the only file carrying a generator tag. Tracks 1, 2 and 4–6 carry **no embedded metadata at all**, so
nothing in the files records how they were made. The provenance says only "user-supplied". If Open Game Jam has rules
on AI-made assets, the author should confirm these too. Songs 7–26 are AI-generated by their own record (Lyria).

### Suitability

A loudness and onset scan of all 26 tracks found only three with a trailer shape:

- **Le Roi Muet**: a quiet intro, then real silences before three slams. Loudness range 14.5 LU.
- **Sanguis et Terra**: a driving build and a lift into a long full section, but no real silence. Loudness range
  10.4 LU.
- **Krom Shahid**: a steady build, compact.

Cyning Slieht and Slay the Iron Slave are flat (loud from the first second, with no drop). The Lyria songs are
vocal-led and AI-made.

### Sanguis et Terra (track 1): primary, as asked

182.28 s. −11.5 LUFS integrated, LRA 10.4 LU, sample peak +0.3 dBFS (normalise down). Tempo **≈148 bpm (74
half-time)**. It moves in **9.73 s phrases**, and the phrase downbeats land at **24.40 + n × 9.729 s**, which the
measured hits confirm at 24.40, 34.12, 43.85, 53.60, 63.30, 102.19, 121.66, 131.38 and 141.15. A bar is about 1.62 s.
Times below are ±0.05 s.

| Time (s) | Event |
|---|---|
| 0.05–0.10 | Enters at full tilt (no intro) |
| 0.1–63.3 | **Build section**, about −15 LUFS momentary, with short breaths before each phrase |
| 23.35–23.85 | Breath, the deepest in the build (about −30 dBFS) |
| **24.40** | **Hit**: phrase re-entry |
| **34.12** | Hit |
| 39.5–43.8 | A lower stretch (−18 to −22 LUFS M): a quiet pocket for a line of voice-over |
| **43.85** | **Hit** (+7.7 dB lift) |
| **53.60** | Hit |
| 61.9–63.25 | Pre-drop breath (about −20 to −23 dBFS) |
| **63.30** | **THE DROP**: lifts to the full section (about −10 LUFS) and stays there to 162 s. The best place for the first summon or the title of the gameplay act |
| 73.03, 82.76, 92.49, 102.24, 111.97 | Phrase downbeats inside the full section (cut points) |
| 120.25–121.20 | **Stop**: drops out to about −24 dBFS |
| **121.20–121.70** | Re-entry swell, landing at 121.70 |
| 127.05–127.35 | Dip. Hit at **127.45**, accent at **128.20** |
| 140.05–140.30 | Dip. Hit at **140.35**, accent at **141.15** (phrase downbeat) |
| 142–162.3 | **Loudest stretch** (about −8.5 LUFS): the climax |
| 162.35–164.5 | Fade-out begins |
| 164.5–182.3 | Quiet tail (−23 to −35 LUFS), with soft swells at 166.55, 173.65 and 177.15. Good under an end card |

Usable windows: 34.12 → 63.30 (29.2 s build) → 92.5 or 121.7. Because the phrase grid is so regular, phrases can be
lifted out and the music stays in time (for example 34.12–63.30 + 102.24–121.70 ≈ 48.6 s, ending on the stop and
re-entry). v5 used 49.5–126.5 s and 140–147.5 s.

### Le Roi Muet (track 2): best silences and slams, the v3 track

163.45 s. −12.4 LUFS, LRA 14.5 LU, peak +0.5 dBFS. **≈65 bpm** (beat 0.923 s, bar 3.69 s).

| Time (s) | Event |
|---|---|
| 0.05–21.55 | **Quiet intro** (about −25 LUFS) for story frames. A small swell at 8.05 |
| **21.55–22.45** | **Near-silence** (−40 to −50 dBFS) |
| 22.45–22.70 | Swell into the first downbeat (22.70) |
| **23.12** | **SLAM**: full band, −6 dBFS. v3 put its first gameplay frame here |
| 44.40–44.55 | Stop. Hits at **45.28** and **45.75** |
| 51.80–51.95 | Cut-out, then a **breakdown 52.05–59.10** (−16 to −20 LUFS): a quiet pocket |
| 59.15–59.45 | Silence. Pickup at 59.50 |
| **60.05** | **SLAM 2** |
| 81.30–82.15 | Dip. Hit at **82.20** |
| **111.75–112.50** | **Hard stop**: −40 to −46 dBFS, the deepest silence in any track |
| **112.65** | **SLAM 3**, the biggest single hit in the soundtrack (about −45 to −6.5 dBFS in 0.15 s). Ideal for the title or the checkmate |
| 113–142.2 | Full section to the climax |
| 142.25–145.0 | Decay |
| 145.0–163.4 | Quiet outro, with soft accents at 145.90, 149.52 and 153.22 |

### Krom Shahid (track 4): compact alternative

127.74 s. −11.9 LUFS, LRA 5.1 LU. **≈75 bpm**. Phrases are **12.8 s** (4 bars), with downbeats at 12.85 + n × 12.8.

| Time (s) | Event |
|---|---|
| 0.05 | Enters directly |
| 11.6–12.7 | Breath |
| **12.85** | **Lift 1** |
| **25.65** | **Lift 2**, to the full level, with an accent at 26.25 |
| 38.45, 51.25 | Phrase hits |
| 63.70–64.00 | Breath, then a **stab at 64.05** and a softer rebuild 64.7–about 76 |
| 102.4 | Hit |
| **121.10** | Last hit (after a 120.9–121.05 dip) |
| 121.3–124.8 | Fade to the end |

### Recommendation

1. **Sanguis et Terra** as the bed, as the brief asks. It matches v5 and the credits. Build the opening act on
   34.12 → 63.30, put the wyvern summon (C1) or the first big title on the **63.30 drop**, cut gameplay on the 9.73 s
   phrase grid, and use the **120.25 stop → 121.70 re-entry** for the checkmate turn or the title.
2. If the cut needs a true silence before a slam (the "epic" trailer cliché), Sanguis cannot give one: its deepest
   breath is about −30 dBFS and lasts 0.5 s. **Le Roi Muet's 111.75–112.50 hard stop → 112.65 slam** is the strongest
   moment in the whole soundtrack. Either score the trailer on Le Roi Muet from about 82 s (82.20 hit → stop →
   112.65 slam → 142 climax → outro), or cut to it for the final title. v3 used its 23.12 slam, so 112.65 has not been
   used.
3. Krom Shahid is the fallback for a short (≤ 60 s) cut: 12.85 → 25.65 → 64.05.

Do not use track 3 (Suno) or the Lyria songs without the author's clearance.

## 7. Working files

- Contact sheets (`out/sheets/`):
  - `cap-*-overview.jpg`: every 0.5 s of each capture.
  - `dense-02*`, `dense-03*`, `dense-04*`, `dense-05*`: every 2–4 frames.
  - `frames-02-f60-76.jpg`, `frames-02b-f64-80.jpg`: the kills, frame by frame.
  - `film-*-overview.jpg` and `dense-film-*.jpg`: the films.
  - `full-*.jpg`: full-size checks.
  - `hud-safe-crops.jpg`: the crop windows.
  - `music-*.png`: loudness and onset plots.
- Per-frame luma and motion of each capture: `out/analysis/*.frames.txt`.
- Music profiles: `out/analysis/music/*.json`, and EBU R128 timelines in `*.ebur.txt`.
