# The previous Crownfall trailers (v1–v5): what they were, what the creator said, what to learn

Research for the Open Game Jam trailer, 19 Dec 2026. This is a read-only study of the Crownfall repository
(`/home/user/crownfall`), done through git objects only. It covers these branches:
- `ccr-f35f8eef-j0bu6t`, where the **delivered** v5 is recorded;
- `trailer-v5`, which holds a parallel 86.3 s cut;
- `trailer-captures`, `films/brutal-gambit` and `main`;
- the narration and sound-effect stems in this cines-engine repository.

Both trailer branches keep the trailer in `films/crownfall-meta-vr-2026/`. They share history up to the v4 delivery
(`deebe336`) and split after it. All of it was made on 18 Nov 2026.

Quotes are exact, and each one names its file or commit. Short names used below:
- "CCR" means `origin/ccr-f35f8eef-j0bu6t:films/crownfall-meta-vr-2026/`.
- "TV5" means `origin/trailer-v5:films/crownfall-meta-vr-2026/`.
- A file named with no branch is the same on both.

Sections 1–6 report the record. Section 7 is my own judgement, marked as such. **The previous trailer means the
delivered v5 (2:10.38)**.

**The new rule.** As of today, the author says the new trailer must not show or mention Meta Quest or VR. It is
desktop and mobile, in the browser. Every v5 shot, line, card and treatment that depends on Quest or VR is flagged
(see 2b and 7a).

---

## 1. History in one paragraph

All versions were made on 18 Nov 2026 for the **Meta VR Start Developer Competition 2026**, titled *The King Cannot Be
Captured*.

**The morning plan and the drafts.** The morning plan (`531c255c`, 09:03 UTC) was a locked **2:50** rough cut on the
creator's 17-beat brief: story films in 2.39:1 turning into the Quest build, AI Battles as gameplay, and three
"signature moments". By 09:29 a Blender Cycles cold open, built from the game's own army models, had replaced the story
recap. Two review rounds followed (draft 4 at 1:47, which the director reviewer scored 5/10; draft 10 at 2:20). In the
same period the creator recorded GPU captures of the real main game on their own PC (branch `trailer-captures`). These
turned the cut into living armies, duels and spells.

**v1, the 1:50.25 master** (EDL `addbf3d`), applied the round-3 review: honest source labels on every shot, a provenance
line on the end card, the hook moved to the duel clash, and the Legacy-act sag and two visual defects cut.
**v2 (2:04.58)** went back over two minutes at the creator's request: the Eclipse wide, village shots of 5–7 s, the pond
and two montage flashes returned. The creator also asked to stop the review and ship.
**v3 (2:04.58)**, the "final v3", is v2 with the end card's provenance line removed at the creator's request.

**v4 (2:05.67)**, "a trailer, not a demo", made these changes:
- No labels at all.
- The desktop HUD cropped away with a punch-in of about 1.4×.
- The Prologue shown playing on Quest's in-world film screen.
- The Quest table-top miniature of the Elderbloom village pushed into and faded to the village at eye level.
- A match cut from the war table to the lone King in place of the montage.

**v5 (2:10.38)**, delivered at 19:21 UTC (EDL `d1dd03f`, branch `ccr-f35f8eef-j0bu6t`), is v4 with:
- more gameplay: the Queen's **wyvern summon**, and an Eclipse battle of 5 s instead of 3 s;
- a **"cinematic float"**, a synthetic drift, roll and vignette on every desktop gameplay shot. The creator asked for it
  to "look cinematic and like it's on a VR".

Its wyvern credit was taken off screen at the creator's direction and has to go in the video description. Narration,
music and titles are v4's.

**In parallel**, another cloud session that could not reach the v4 renders built an **86.3 s alternative cut**
(`f7c45fd6`, branch `trailer-v5`, here "v5-alt"). It has newly generated ElevenLabs lines, *Sanguis et Terra*, spell
and summon effect reels, a head-sway on every shot, and AI-edited key art reading *COMING TO META QUEST*. Its voice
files are the ones copied into this production.

No master of any version is in git. v2–v5 were never scored by a reviewer.

| Version | Master (local only, not in git) | Length | Frames | EDL / commits |
|---|---|---|---|---|
| rough cut | `out/crownfall-trailer-roughcut.mp4` | 2:50.00 | 4,080 | `531c255c` |
| drafts 2–10 | `out/crownfall-trailer-draftN.mp4` | 2:50 → 1:47 → 1:53 → 1:26 → 1:47 → 1:37 → 2:15 → 2:20 | | QC in `out/qc/` |
| **v1** (1:50 master) | `out/crownfall-meta-vr-start-2026-final.mp4`, 281 MB | 1:50.25 | 2,646 | `addbf3d8`, delivered `d637c910` |
| **v2** | `…-final-v2.mp4`, 329 MB | 2:04.58 | 2,990 | `c998fb2b` |
| **v3** | `…-final-v3.mp4`, 329 MB | 2:04.58 | 2,990 | `4f8f465e`, delivered `faaf9db8` |
| **v4** | `…-final-v4.mp4`, 339 MB | 2:05.67 | 3,016 | `5a1fd1d3`, delivered `deebe336` |
| **v5 (delivered)** | `…-final-v5.mp4`, 332,555,780 B, SHA-256 `80ae9fde…7bdc25` | **2:10.38** | 3,129 | `999cb812` → `d1dd03fb`, delivered `5102683e`, QC `9e0b95f9`, `3f0b2b54` (CCR) |
| v5-alt (parallel cut) | not named | 1:26.3 | — | `f7c45fd6` (TV5 `v5/`) |

---

## 2. Shot structure

### 2a. v3, "The King Cannot Be Captured" (the final v3, 2:04.58)

This table rebuilds v3 from `SHOT_LIST.md` at `c998fb2b`, with the overlays from `src/edl.mjs` at `4f8f465e`. Those two
are the same timeline: v3 differs from v2 only by the end card. The format is 1920×1080 at 24 fps, all full-frame 16:9.

Every shot except Y01 and T01 carries a lower-left label, in 24 px Cinzel caps on a scrim:
- *PRE-RENDERED · BLENDER · GAME MODELS* (Blender);
- *MAIN GAME · DESKTOP BROWSER CAPTURE* (main game);
- *MY LEGACY · DESKTOP BROWSER CAPTURE* (My Legacy captures);
- *MY LEGACY · IN-ENGINE CINEMATIC · DESKTOP* (the village film);
- *QUEST BUILD · WEBXR EMULATION, TRACKED HANDS* (Quest).

"Capture NN" refers to `trailer-captures/<take>/take.mp4` on branch `trailer-captures`.

| Time | Shot | Picture | Source | Sound / voice |
|---|---|---|---|---|
| 0:00.0–0:06.0 | Y01 | Embers in darkness; card **YEAR 33 · ASH & AETHER INTERREGNUM** (0:00.9–0:05.9) | Blender `t01` | *Le Roi Muet* from track 0.5 s (gain 0.55); distant bell `P01_bell` at 0:00.17; **Cael: "They told me I was born without a name. I wasn't. They buried it."** (0:01.2) |
| 0:06.0–0:09.5 | B01 | The lone King on the dark board | Blender `b1` | music |
| 0:09.5–0:13.5 | B02 | The Sovereign Crown cracks and bursts into gold shards | Blender `b2` | Narrator: "Thirty-three years ago, the Sovereign Crown shattered." (0:09.9); `E09_shatter` (0:11.25) |
| 0:13.5–0:18.5 | B03 | Crane up and back: two armies on a giant board under a red sky | Blender `b3` | Narrator: "The King's Gambit offered another way." (0:15.2) |
| 0:18.5–0:22.0 | B04 | King's Gambit centre, rising to a high board | Blender `b4` | Narrator: "Sixteen living representatives against sixteen." (0:18.3); the music's silence at 0:21.0 |
| 0:22.0–0:25.1 | A02 | dxe5: the Combat Director's Pawn duel, spear on shield, to the killing blow; card **EVERY MOVE DEMANDS A PRICE** | capture 02 f18–92 | **Le Roi Muet's downbeat on the first gameplay frame**; `E17_strike` ×2, `E13_blade` |
| 0:25.1–0:28.5 | Q03 | The tracked hand pinches 2× speed, then Play | Quest emulation (cloud capture 08) | Quest UI select and confirm tones |
| 0:28.5–0:31.5 | A01 | Eclipse: both living armies | capture 01 f0–71 | music |
| 0:31.5–0:35.6 | A2B | A second Pawn duel, the shield bash | capture 02b f0–98 | `E17_strike`, `E13_blade` |
| 0:35.6–0:41.9 | A03 | Bxg5: the Bishop's frost-line; the Pawn falls and is claimed | capture 03 f0–150 | `E10_shards`; Narrator: "By the board's judgment, men won land, passage, custody, and the right to govern." (0:36.0) |
| 0:41.9–0:47.4 | A06 | The Violet Night battlefield | capture 06 f0–131 | Narrator: "But the board could declare only a victor." (0:44.5) |
| 0:47.4–0:50.25 | A5D | Checkmate: the defeated army drops its weapons | capture 05 f88–156 | **Arbiter: "Mate. The king is dead."** (0:47.9) |
| 0:50.25–0:52.3 | A5W | The defeated army kneels | capture 05 f332–380 | `E28_fall` |
| 0:52.3–0:54.9 | A5R | AETHELGARD WINS | capture 05 f392–454 | wind; *Le Roi Muet* fades (2.6 s) |
| 0:54.9–0:58.5 | E02 | Low run into the morning village | `crownfall-ealdholt-opening.mp4` 4.6 s at 0.8× | **La Fêlure Demeure** in (from track 105.4 s); Narrator: "You are not one of the Seven." / "You have only a banner, a handful of people, and the decisions that will become their history." |
| 0:58.5–1:08.0 | E03 | Swoop round the church towers, rise over the village | same film 17.2 s at 0.8× | music |
| 1:08.0–1:30.0 | L07, L10, L08, L09 | Overview with Watch labels; following the Retired Guard ("Eyes on the road."); churchyard; pond (5–7 s each) | captures 07, 10, 08, 09 | music (no game audio) |
| 1:30.0–1:35.0 | L11 | The Elderbloom village as the Quest table-top holding | capture 11, cropped | Narrator: "In Aethelgard, such things are easily forgotten." (1:31.5) |
| 1:35.0–1:42.5 | W04 | War table: the four powers ignite as they are named | Blender `war4` | Narrator: "Four great powers endured. Korvenia. Solforiz. Kwind-09." / "And Aethelgard." |
| 1:42.5–1:51.6 | M0A, M0C, M01, M02, M03, M04, M05 | Montage: Violet Night, the duel clash, red-sky ranks, shield bash, frost-line, Crown shards, Gambit board | captures 06, 02, 02b, 03; Blender `b3`, `b2`, `b4` | cuts on *La Fêlure*'s hits at −8.0, −5.43 and −4.23 s from the montage end |
| 1:51.6–1:55.1 | M06 | The lone King; card **THE KING CANNOT BE CAPTURED** | Blender `b1` | *La Fêlure*'s crescendo peak, then a **hard cut to silence** |
| 1:55.1–2:04.6 | T01 | Embers; end card from 1:59.0: crown, **CROWNFALL** striking white-hot and cooling to gold, *AETHELGARD*, *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS* | Blender `t01` | air bed; **Narrator: "Unless you give the kingdom a reason to remember."** (1:55.4); the same bell as the first sound (1:58.6); `E33_title_boom` (1:59.0) |

Sources in v2 and v3 (DELIVERY.md): Blender 37.5 %, main-game desktop 27.7 %, My Legacy desktop 17.7 %, in-engine
village film 10.5 %, Quest WebXR emulation 6.7 %.

### 2b. v5, the delivered trailer (2:10.38), with every Quest/VR dependency flagged

From CCR `SHOT_LIST.md` (`d1dd03fb`; 29 shots, 130.375 s) and the `src/edl.mjs` and `tools/build.mjs` diffs.

**Treatment.** Every main-game and My Legacy desktop shot (marked ✦) is cropped past the game's HUD: 1300×731 of the
main game, 1380×776 of My Legacy. It then gets the **cinematic float**: "two layered sines per axis, about ±60 px and
±0.3° at 1080p, a different phase per shot, supersampled… and a light lens vignette".

**No labels.**

The last column marks what the new desktop-and-mobile, no-VR rule rules out:
- **⛔ Quest**: it shows the Quest build or its sounds.
- **⚠ VR**: it exists to imitate VR, or it says Quest or VR on screen.

| Time | Shot | Picture | Source | Sound / voice | Quest/VR |
|---|---|---|---|---|---|
| 0:00.0–0:06.0 | Y01 | Embers; **YEAR 33 · ASH & AETHER INTERREGNUM** | Blender `t01` | *Le Roi Muet* from track 0.5 s (to 1:10.0); bell `P01`; **Cael (C00): "They told me I was born without a name. I wasn't. They buried it."** (0:01.2) | — |
| 0:06.0–0:09.5 | B01 | The lone King | Blender `b1` | music | — |
| 0:09.5–0:13.5 | B02 | The Crown shatters | Blender `b2` | "Thirty-three years ago, the Sovereign Crown shattered." (0:09.9); `E09_shatter` | — |
| 0:13.5–0:18.5 | B03 | Two armies under a red sky | Blender `b3` | "The King's Gambit offered another way." (0:15.2) | — |
| 0:18.5–0:22.0 | B04 | King's Gambit centre | Blender `b4` | "Sixteen living representatives against sixteen." (0:18.3) | — |
| 0:22.0–0:30.0 | Q01 | The Prologue's Muster board on **Quest's in-world film screen**, on the downbeat; the head leans back 0.35 m into the headset view | Quest emulation, cloud capture 05 f0–191 (lost) | downbeat `E17_strike`; Prologue narration in sync with the screen: "And when their champion came through it, he closed the door." (L24, 0:22.5), "Ealdholt kept its road. And for once, its banner was spoken of in the south." (L25, 0:26.5) | **⛔ Quest** (the lines themselves are not VR) |
| 0:30.0–0:33.75 | Q02 | **Quest Home in the headset**: the sorcerer; the hand ray pinches Showcase | Quest emulation, capture 01 f20–109 (lost) | Quest UI select tone | **⛔ Quest** |
| 0:33.75–0:37.1 | Q03 | The **tracked hand** pinches 2× speed, then Play | Quest emulation, capture 08 f30–109 (lost) | Quest UI select and confirm tones | **⛔ Quest** |
| 0:37.1–0:40.2 | A02 ✦ | dxe5: the Pawn duel, spear on shield, to the killing blow; card **EVERY MOVE DEMANDS A PRICE** | capture 02 f18–92 | `E17_strike`, `E13_blade` | float ⚠ |
| 0:40.2–0:45.2 | A01 ✦ | Eclipse: both living armies (now 5 s) | capture 01 f0–119 | music | float ⚠ |
| 0:45.2–0:49.3 | A2B ✦ | Second Pawn duel, the shield bash | capture 02b f0–98 | `E17_strike`, `E13_blade` | float ⚠ |
| 0:49.3–0:55.6 | A03 ✦ | Bxg5: the frost-line, the Pawn falls and is claimed | capture 03 f0–150 | `E10_shards`; "By the board's judgment, men won land, passage, custody, and the right to govern." (0:49.75) | float ⚠ |
| 0:55.6–0:56.5 | A4A ✦ | **New: the Queen summons the wyvern**; it dives on the board; the summon flash | capture 04 f0–21 | game sounds `rite_wyvern_wingbeat_1`, `rite_wyvern_screech_1`, `rite_wyvern_strike_1` (on f18) | float ⚠ |
| 0:56.5–0:58.0 | A4W ✦ | **New: the wyvern over the board** under the eclipse (cut before the bite; gore from about f90) | capture 04 f54–88 | `rite_wyvern_wingbeat_2`, `rite_wyvern_screech_2` | float ⚠ |
| 0:58.0–1:03.5 | A06 ✦ | The Violet Night battlefield | capture 06 f0–131 | "But the board could declare only a victor." (1:00.6) | float ⚠ |
| 1:03.5–1:06.4 | A5D ✦ | Checkmate: the downfall | capture 05 f88–156 | **Arbiter: "Mate. The king is dead."** (1:04.0) | float ⚠ |
| 1:06.4–1:08.4 | A5W ✦ | The defeated army kneels | capture 05 f332–380 | `E28_fall` | float ⚠ |
| 1:08.4–1:10.0 | A5R ✦ | AETHELGARD WINS | capture 05 f416–454 | wind | float ⚠ |
| 1:10.0–1:13.0 | L11 | The Elderbloom village as the **Quest build's table-top miniature** | capture 11 (Quest emulation) from 4.0 s, cropped | **La Fêlure Demeure** in at 1:10.5 (from track 114.7 s); "You are not one of the Seven." (1:10.6) | **⛔ Quest** (the miniature opening exists only in the Quest build, take 11 note) |
| 1:13.0–1:14.8 | L1Z | A gentle push toward the miniature village, then the fade ("Signature C") | capture 11 from 7.0 s | "You have only a banner, a handful of people, and the decisions that will become their history." (1:13.25); `E04_whoosh_up` into the fade | **⛔ Quest** |
| 1:14.8–1:18.4 | E02 | Low run into the morning village | `crownfall-ealdholt-opening.mp4` 4.6 s at 0.8× | music | — |
| 1:18.4–1:23.4 | L08 ✦ | The churchyard | capture 08 from 3.0 s | music | float ⚠ |
| 1:23.4–1:30.4 | L10 ✦ | Following the Retired Guard ("Eyes on the road.") | capture 10 from 3.5 s | music | float ⚠ |
| 1:30.4–1:35.4 | L07 ✦ | Overview, the Watch labels over the people | capture 07 from 1.0 s | music | float ⚠ |
| 1:35.4–1:40.4 | L09 ✦ | The village pond | capture 09 from 2.0 s | music | float ⚠ |
| 1:40.4–1:49.9 | E03 | Swoop round the church, rise over the village | same film 17.2 s at 0.8× | "In Aethelgard, such things are easily forgotten." (1:41.9) | — |
| 1:49.9–1:57.4 | W04 | War table: the four powers ignite on their names | Blender `war4` | "Four great powers endured. Korvenia. Solforiz. Kwind-09." (1:50.1), "And Aethelgard." (1:56.3) | — |
| 1:57.4–2:00.9 | M06 | The lone King (match cut, no montage); card **THE KING CANNOT BE CAPTURED** | Blender `b1` | *La Fêlure*'s peak, then a hard cut to silence | — |
| 2:00.9–2:10.4 | T01 | Embers; end card from 2:04.8: **CROWNFALL / AETHELGARD**, *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS* | Blender `t01` | air bed; **"Unless you give the kingdom a reason to remember."** (2:01.2); bell (2:04.4); `E33_title_boom` (2:04.8) | **⚠ VR** (end line) |

**Share by source**, which I computed from the shot list:

| Source | Seconds | Share |
|---|---|---|
| Blender | 42.5 s | 32.6 % |
| Main-game desktop capture | 33.0 s | 25.3 % |
| My Legacy desktop capture | 22.0 s | 16.9 % |
| **Quest emulation** | **19.9 s** | **15.2 %** |
| In-engine village film | 13.0 s | 10.0 % |

**What the no-VR rule removes or changes in v5:**
- **Remove** Q01, Q02, Q03, L11 and L1Z: 19.9 s, together with the three Quest UI tones.
- **Lose the shot, not the lines:** the Prologue lines L24 and L25 were cut to Q01. Keep them only if they get a
  non-Quest picture.
- **Lose v4/v5's "major reveal":** the miniature-to-village transition (Signature C) is Quest-only. On desktop the
  village opens directly.
- **Drop the end line** *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS*.
- **Drop or re-justify the float:** its only stated purpose is to look "like it's on a VR".

Nothing in v5's narration or statement cards mentions Quest or VR.

### 2c. v5-alt, the parallel 86.3 s cut (branch `trailer-v5`, not delivered)

From TV5 `v5/README.md` and `v5/build.py`. The README gives no time for each voice line, and its mix was never
committed, so the voice column below is **inferred** from the order and the meaning of the eight lines.

Treatments in `build.py`:
- *story*: letterboxed to about 2.37:1, which also hides the burned-in subtitles;
- *vr*: a 1.45× HUD crop with a sinusoidal "head" sway (16 px over 3.1 s and 9 px over 2.3 s) and a vignette;
- *vr720*: the same at 1.5× on upscaled 720p reels;
- *vrsoft*: a 1.15× crop with the sway.

| Time | Shot | Source | Sound / voice (inferred) | Quest/VR |
|---|---|---|---|---|
| 0:00–0:06 | Cael on the pyre | `crownfall-prologue.mp4` 286.5 s | *Sanguis et Terra* from track 49.5 s; Harry: "They told me I was born without a name. I wasn't. They buried it." | — |
| 0:06–0:10.5 | The First-Born | `crownfall-opening.mp4` 104 s | George: "When the crown fell, the Seven turned war into a game." | — |
| 0:10.5–0:14.5 | Board, opening position | capture 01 (vr) | George: "Now the board is yours. Step inside it." | sway ⚠; the line hints at VR ⚠ |
| 0:14.5–0:21.5 | Two Pawn duels | captures 02, 02b (vr) | George: "Every capture is a battle." | sway ⚠ |
| 0:21.5–0:25.5 | Bishop's spell | capture 03 (vr) | George: "Every spell, a storm." | sway ⚠ |
| 0:25.5–0:31.5 | Korvenia's Lance; field gun | effect reels `va-lance`, `vb-fieldgun` (720p, Low preset, **lost**) | game sound | sway ⚠ |
| 0:31.5–0:36.5 | The Queen's summons (wyvern-run, fatality with severing) | capture 04 from 0.4 s (vr) | George: "And when the Queen calls, the sky answers." | sway ⚠ |
| 0:36.5–0:48.5 | Phoenix; wyvern; undead army | reels `phoenix-model-violet-night-full`, `stump-wyvern`, `stump-undead` (**lost**) | game sound | sway ⚠ |
| 0:48.5–0:52.5 | Violet Night wide | capture 06 (vr) | music | sway ⚠ |
| 0:52.5–0:56.5 | **Quest: the Elderbloom village (emulation)** | capture 11 (vrsoft) | George: "Between the wars, build a house that outlives you." | **⛔ Quest** |
| 0:56.5–1:04.5 | A villager's day; the church spiral | capture 10; village film 18 s | music | sway ⚠ |
| 1:04.5–1:13.0 | Checkmate and the downfall | capture 05 from 5.0 s | music | sway ⚠ |
| 1:13.0–1:17.0 | Chapter One card *The Pawn Who Would Not Die* | `crownfall-prologue.mp4` 349 s | Harry: "This time, I won't stay buried." | — |
| 1:17.0–1:18.5 | Black | — | the bell, `web/src/assets/audio/gambit/check_toll.mp3` | — |
| 1:18.5–1:26.3 | Key art + **COMING TO META QUEST** | `main game/public/assets/launch/cinematic-v2/splash.webp` | *Sanguis et Terra* 140–147.5 s | **⚠ Quest** (the line; the art itself is fine) |

Measured (commit `f7c45fd6`): −16.0 LUFS, −3.3 dBTP. There is no QC file in git, and the README says "nobody has
listened to the mix on speakers".

---

## 3. The creator's directions and reactions

There is no transcript of the creator in git. What survives is what the production recorded as theirs, quoted below.
No explicit praise is recorded anywhere. Approval shows only indirectly: "ship this version" for v2, and each later
request building on the previous cut.

### 3a. The original brief, as the docs report it (the brief itself is not in git)

| Direction | Quote | Source |
|---|---|---|
| Arc and length | "Kept the locked 17-beat arc of the brief and its act boundaries (0:28, 1:01, 1:46, 2:29, 2:39)… Exactly 2:50.000" | EDIT_DECISIONS.md, *Structure* |
| Signature moments | "A — The film becomes VR… B — The capture that rewinds… C — From board to kingdom" (C being "the planned miniature-to-full-size Walk Mode shot") | TREATMENT.md |
| Suggested lines | "The brief's suggested new lines ("In the thirty-third year… the throne remains empty", "They buried a name…", "Every move demands a price", "And every choice becomes a legacy", "The King cannot be captured") were **not voiced**". Three of them became cards. | SOURCE_MANIFEST.md |
| Film cut | "This is the cut the creator chose" (the opening film at cines-engine `e0b131f`) | `main game/public/video/SOURCES.md` |

### 3b. During production (v1–v3)

| What | Quote | Source |
|---|---|---|
| Supplied footage | Drive folder "Crownfall My Legacy films" 02–16, "uploaded 17 Nov 2026" | CAPTURE_REPORT.md §A |
| **Rejected** the stylised holding | "18 Nov: the stylised table-top holding (Ambroise Walk Mode, Drive 02–05) is **not My Legacy**. Only the Elderbloom village is. All stylised-holding footage was excluded, and its reshoot was cancelled." | REVIEW.md; commit `8de020f1` ("at the creator's direction") |
| Licence | "18 Nov: the Elderbloom licence covers promotional video." (13 Nov: "the village may ship in the game") | REVIEW.md; SOURCE_MANIFEST.md; `149fa1c0` |
| **Rejected**, then later restored, the illustrated Prologue on the in-world screen | "Real in-world film screen, but it shows the illustrated Prologue: cut at the creator's direction" | CAPTURE_REPORT.md §C; `7a50c0bb` |
| **Asked for** the Year 33 opening | "Cael: *"They told me I was born without a name. I wasn't. They buried it."* (creator's request)." | EDIT_DECISIONS.md *Final cut* 1; `aa7982af` |
| **Asked for** the main game, not AI Battles | "The main game replaces the AI Battles footage (creator, 18 Nov). One Quest shot is kept: the hand itself." | `src/edl.mjs`; CAPTURE_REPORT.md §E; `7c04b7be` |
| Captured the gameplay themselves | "the creator is recording the main game (original Play, living armies) and Elderbloom My Legacy gameplay locally" | REVIEW.md round 2; `749d49b8`, `f8f5e1a5` (creator's account) |
| **Removed** the HOUSE EALDHOLT card | "The stylised prototype holding and the HOUSE EALDHOLT card were removed at the creator's direction." | EDIT_DECISIONS.md *Final cut* 5; `3e06e189` |
| **Wanted more length**, and stopped the review | "At the creator's request the cut went back over two minutes after the round-3 trims… The creator asked to stop the review of the 1:50 master and ship this version; no reviewer has scored it." | DELIVERY.md; `c998fb2b` |
| **Removed** the end-card provenance line | "remove the gameplay-provenance line from the end card (creator's request)" | `4f8f465e`; DELIVERY.md |

### 3c. v4, "a trailer, not a demo"

| What | Quote | Source |
|---|---|---|
| The notes | "Creator's notes: remove every desktop/Blender/emulation label; less "Crownfall demonstrated on a computer", more "a world coming alive before stepping inside it"; restore the Prologue and Quest moments; make the miniature-to-full-size transition the major reveal; better cinematography, less interface, match cuts and sound bridges instead of a montage." | EDIT_DECISIONS.md *v4*; `56a06355` "a trailer, not a demo" |
| **No labels** | "**No source lower-thirds** (creator's request)" | DELIVERY.md; `src/edl.mjs` |
| Accepted the representation risk | "about 45 % of the picture is desktop-browser or in-engine desktop footage and 38 % pre-rendered Blender, under a Meta Quest end line. This was the creator's decision" | DELIVERY.md (v4) |

### 3d. v5 (delivered; CCR)

| What | Quote | Source |
|---|---|---|
| The notes | "Creator's notes: more gameplay, special attacks that wow, gameplay that moves like VR, new clips from the Drive folder, optionally a new voice-over in the same voices." | CCR EDIT_DECISIONS.md *v5* |
| **"Look cinematic and VR-like"** | "**Cinematic float, "like it's in VR"** (creator: "only modify it to look cinematic and like it's on a VR")" | CCR EDIT_DECISIONS.md; commit `d1dd03fb` "cinematic float and lens vignette on desktop gameplay shots (creator: look cinematic and VR-like)" |
| **No on-screen wyvern credit** | "no on-screen wyvern credit (creator); credit goes in the submission description". The first cut (`999cb812`) had added *WYVERN MODEL: "ZAGMATORAH - AN ANCIENT DRAGON" BY SETH SANTOS · CC BY 4.0* under the end card. | commit `d1cfda70`; CCR SOURCE_MANIFEST.md |
| Push-ins replaced | `999cb812` gave the wide battles slow push-ins (1.0→1.16× and 1.0→1.12×); `d1dd03fb` replaced them with the float. | the two commits |
| What was not done | "The voice-over was not regenerated: the existing stems are already the same ElevenLabs voices, and a new read needs the creator's ElevenLabs key and is paid." No Drive clips: "the folder holds only the old stylised holding (02–10) and grey model checks (11–16)". | CCR EDIT_DECISIONS.md, DELIVERY.md |
| v5-alt's reading of the same notes | "The creator asked for more gameplay, the special attacks that wow, gameplay that moves like VR, a new voice-over in the same voices, and the My Legacy clips." | TV5 `v5/README.md`; `f7c45fd6` |

### 3e. Labels and the end card, version by version

| Stage | Labels | Line under CROWNFALL / AETHELGARD |
|---|---|---|
| Rough cut | lower-left *QUEST BUILD · WEBXR, EMULATED HANDS* | *META QUEST · WEBXR · PLAY WITH YOUR HANDS* |
| Round 2 | every Blender and village shot labelled | *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS* ("PLAY WITH YOUR HANDS" was judged an overclaim) |
| v1, v2 | bottom-left, 24 px, on a scrim | + *GAMEPLAY: DESKTOP BROWSER + QUEST WEBXR EMULATION* |
| v3 | same | provenance line removed (creator) |
| v4, v5 | **none** (creator) | *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS* (v5's wyvern credit line briefly added, then removed) |
| v5-alt | none | key art + *COMING TO META QUEST* |

Statement cards in v1–v5: *EVERY MOVE DEMANDS A PRICE* and *THE KING CANNOT BE CAPTURED*. *EVERY CHOICE BECOMES A
LEGACY* was dropped because it "clashed with narration and the game's title" (`5f4cc318`). There was never a URL or a
call to action: "none was provided" (DELIVERY.md).

The CCR thumbnails (`0003c0be`) are Blender stills under the gold CROWNFALL / AETHELGARD lockup:
- primary: the lone King, with the tagline *THE KING CANNOT BE CAPTURED*;
- alternate: the face-off.

There is no VR text on either.

### 3f. Related directions outside the trailer folder

- **Brutal Gambit** (branch `films/brutal-gambit`, `README.md`, `1b36897e`): "A vertical short (1080×1920) in the shape
  of the reference the creator supplied: one side makes the other's army disappear."
  - The game (`game.json`, 119 plies, legal by chess.js): one Solforiz Knight takes all fifteen of Korvenia's pieces in
    16 moves. Eight Pawns are crowned Knights, and "60. Ncd6#" mates with ten Knights on the board.
  - The branch is main with the elements branch merged, so the match plays its element spells: "Wind Slash and Dust
    Devils on the Knight's captures, an Aegis on every check, an Aurora Veil on every crowning, and Solforiz's
    Supernova at the mate".
  - The capture kit (`tools/capture.mjs`, `--size 1920x1080` also works) uses the game's virtual clock. It logs every
    sound the game plays (`sounds.json`).
  - It needs the creator's Windows PC with the private Eclipse arena. `tools/edit.mjs`, named in the README, is not on
    the branch. No footage exists.
  - On `main`, `docs/chronicles/encyclopedia-drafts/APPROVAL_QUEUE.md` §F says: "The creator asked for an encyclopedia
    article on the brutal Gambit of the Knight's Harrow lesson, with the game playable from the article."
- **The fights** (`origin/main:docs/CODEX_HANDOFF.md`): "The creator asked for captures that feel like a Soulslike
  fight." The game now has hit-stop, weapon trails, wind-up and sparks. Also: "At the creator's request every capture
  now has the sound of the blade or the fire going into a body." All the trailer captures predate this.
- **Key art** (`main game/public/assets/launch/cinematic-v2/SOURCES.md`): "Edited with the built-in imagegen tool on
  2026-11-09 at the user's request". This is the four-arm sorcerer correction; v5-alt ends on it.

---

## 4. Review rubrics, scores and defects

**Method** (REVIEW.md): "Reviewers were separate agents given the rendered video only, plus the documents for intent.
They extracted and examined frames themselves and measured the audio (ebur128, astats, mid/side)… told not to give
unearned scores."

| Round | Cut reviewed | Reviewers and rubric | Scores |
|---|---|---|---|
| 1 | rough cut, 2:50 | Reviewer A, "AAA trailer director" | no score; 8 findings |
| 2 | draft 4, 1:47 | A: overall /10. B, "VR competition judge": truthful representation, hands-first, newcomer clarity, visual clarity, compliance | **A 5/10. B: truthful 5, hands-first 3, newcomer clarity 4, visual clarity 5, compliance 8** |
| 3 | draft 10, 2:20 | combined director and judge: cinematic, truthful representation, hands-first, newcomer clarity, compliance | **cinematic 6, truthful 5, hands-first 2, newcomer clarity 5, compliance 6** |
| — | v1 | measured QC and a check "by eye… not by a fourth reviewer" | — |
| — | v2, v3, v4, v5, v5-alt | none | — |

**Round 1 findings:**
- The music decayed under the last line, so there was no true silence before the title.
- The narration sat only 3–5 dB above the rising music.
- The bell repeated four times, 15 dB over the narration, and the title section was mono.
- There was a black slate before the downbeat, and the downbeat's attack was soft.
- Story shots were mis-slipped.
- The statement lines were lost on bright picture, and the secondary type was about 10 px.
- The montage showed the church three times.
- The "distant" bell was the loudest thing in Act I.

Kept on the reviewer's advice: "the title strike with 0.4 s of dead air before the boom".

**Round 2 findings:**
- "The 16 s Blender cold open is near AAA; the gameplay act spends ~33 s on flat menu panels with a small board, and the
  montage repeats earlier shots."
- The downbeat landed on a menu.
- The rewind was unreadable.
- The act ending was weak.
- The Legacy act sagged.
- The title had a long black pre-roll, a masked bell and an unreadable tagline.
- The labels covered the app's UI, and the UI tones were inaudible.
- "PLAY WITH YOUR HANDS" was an overclaim.
- The main risk was desktop footage ahead of a Quest end card.

**Round 3 findings:**
- "Representation blocker: a Quest entry of mostly desktop footage with keyboard prompts under "HAND-TRACKED, NO
  CONTROLLERS"". By source the footage was desktop ≈60 %, Blender ≈34 %, Quest emulation ≈7 %, and none of it from a
  headset.
- A "34 s sag in the Legacy act".
- A weak hook: an idle board.
- A flat backdrop behind the kneel, and the summon's skeleton.
- Illegible labels.
- A weak Quest shot.

Left open after round 3: "Hands-first stays weak… Gore suits a teen audience, not family-safe. No store link or URL on
the end card." Noted as better than round 2: the living-army duels, the spell and the downfall; the ducking; and "the
ending (hard music cut, last line alone, bell, boom)".

**Other recorded defects:**
- **The build** (TECHNICAL_AUDIT.md): an ffmpeg 6.1 `adelay` timestamp bug truncated *La Fêlure* (the QC silence scan
  caught it), and the First-Born's eye had a wrong in-point.
- **The Blender shots** (`blender/README.md`):
  - B2 shows a bright disc for about 2 frames at f41, and its tail is sparse.
  - B4 crosses a bright stretch of board.
  - The ember pits are rectangles.
  - In war4, "all four are lit for only the last 9 frames".
- **The captures** (`take.json`): on Windows (ANGLE D3D11), Queen spells and the soul claim go black for 2–3 s; those
  frames were cut out. Take 10's follow does not move the camera. No take has game audio.
- **v5-alt**: three effect reels were 720p Low preset, upscaled, and the mix was only metered.

**Measured QC** (`out/qc/*.txt`; v5 from CCR):

| Master | Frames | Duration | Integrated | Peak | LRA | Black > 0.4 s |
|---|---|---|---|---|---|---|
| v1 | 2,646 | 110.250 s | −15.9 LUFS | −1.43 dBFS | 7.7 LU | 0–6 s, 100.75–104.75 s |
| v2 / v3 | 2,990 | 124.583 s | −15.9 | −1.49 dBFS | 8.4 | 0–6, 115.08–119.08 |
| v4 | 3,016 | 125.667 s | −15.9 | −1.51 dBFS | 7.8 | 0–6, 116.17–120.50 |
| **v5** | 3,129 | 130.375 s | −15.9 | −1.51 dBFS (−1.5 dBTP) | 7.7 | 0–6, 120.875–124.875 |
| v5-alt | — | 86.3 s | −16.0 | −3.3 dBTP | — | no report |

All of these masters decoded cleanly, with no silence longer than 1 s. Every version opens on **6 s that QC flags as
black** (the embers) and has a 4 s black beat before the title. v5 runs at about 20.4 Mb/s.

---

## 5. Voice-over and music

### 5a. Voice in v1–v5 (delivered): the films' own stems, nothing new voiced

All voices are ElevenLabs **eleven_v4** on the creator's account:
- **George** (`JBFqnCBsd6RMkjVDRZzb`, tempo 1.06) narrates;
- **Harry** (`SOYHLrjzK2X1ezoPC6cr`) is Cael;
- **Bill** (`pqHfZKP75CvOlQylNhV4`) is the Arbiter.

Each film's `narration/final/lines.json` records these. Trailer cue *n* is entry *n* (counting from 1) of the intro's
`lines.json`.

**Files**, in this repository (`/home/user/cines-engine`):
- at the approved commits: `e0b131f4…:films/crownfall-intro/narration/final/` and
  `27c75f77…:films/crownfall-prologue/narration/final/`;
- byte-identical, checked by blob hash, on the current branch (= `main` `d91266d`):
  `claude-game/crownfall-intro/narration/final/` and `claude-game/crownfall-prologue/narration/final/`.

| Line | Speaker | Stem | Used in |
|---|---|---|---|
| "They told me I was born without a name. I wasn't. They buried it." | Cael | prologue `C00.mp3` | v1–v5 |
| "Thirty-three years ago, the Sovereign Crown shattered." | Narrator | intro cue 5 = `L06.mp3` | v1–v5 |
| "The King's Gambit offered another way." | Narrator | cue 30 = `L31.mp3` | v1–v5 |
| "Sixteen living representatives against sixteen." | Narrator | cue 31 = `L32.mp3` | v1–v5 |
| "And when their champion came through it, he closed the door." | Narrator | prologue `L24.mp3` | v4, v5 (synced to the Quest screen shot) |
| "Ealdholt kept its road. And for once, its banner was spoken of in the south." | Narrator | prologue `L25.mp3` | v4, v5 (same) |
| "By the board's judgment, men won land, passage, custody, and the right to govern." | Narrator | cue 37 = `L38.mp3` | from draft 9 |
| "But the board could declare only a victor." | Narrator | cue 38 = `L40.mp3` | v1–v5 |
| "Mate. The king is dead." | Arbiter | prologue `A03.mp3` | v1–v5 |
| "You are not one of the Seven." | Narrator | cue 44 = `L46.mp3` | v1–v5 |
| "You have only a banner, a handful of people, and the decisions that will become their history." | Narrator | cue 46 = `L48.mp3` | v1–v5 |
| "In Aethelgard, such things are easily forgotten." | Narrator | cue 47 = `L49.mp3` | from draft 9 |
| "Four great powers endured. Korvenia. Solforiz. Kwind-09." | Narrator | cue 8 = `L09.mp3` | from `1eec4ee6` |
| "And Aethelgard." | Narrator | cue 9 = `L10.mp3` | from `1eec4ee6` |
| "Unless you give the kingdom a reason to remember." | Narrator | cue 48 = `L50.mp3` | v1–v5, over the title |
| "Burn the name. Burn the boy. I will come back for both." | Cael | prologue `C03.mp3` | morning plan only |

None of these lines mentions Quest or VR.

### 5b. Voice in v5-alt: newly generated, and now copied into this production

The lines are ElevenLabs **eleven_v4** in the films' voices (TV5 `v5/README.md`).

**Files:**
- in git: branch `trailer-v5`, `films/crownfall-meta-vr-2026/v5/vo/`;
- **copied to `audio/vo-v5/`** with `git show`, binary-safe. Every blob hash matches.

Each `lines.json` row is `[file, ElevenLabs voice ID, number, number, text]`. The two numbers are not labelled; they
are probably voice settings such as stability and style. The files are MP3, mono, 44.1 kHz, about 193 kb/s.

| File | Voice | Params | Duration | Line | Quest/VR |
|---|---|---|---|---|---|
| `v01.mp3` | Harry (Cael) `SOYHLrjzK2X1ezoPC6cr` | 0.4, 0.45 | 4.91 s | "They told me I was born without a name. I wasn't. They buried it." | — |
| `v02.mp3` | George `JBFqnCBsd6RMkjVDRZzb` | 0.5, 0.3 | 4.05 s | "When the crown fell, the Seven turned war into a game." | — |
| `v03.mp3` | George | 0.5, 0.3 | 3.16 s | "Now the board is yours. Step inside it." | ⚠ "Step inside it" reads as VR |
| `v04.mp3` | George | 0.45, 0.35 | 2.12 s | "Every capture is a battle." | — |
| `v05.mp3` | George | 0.45, 0.35 | 2.35 s | "Every spell, a storm." | — |
| `v06.mp3` | George | 0.45, 0.4 | 3.40 s | "And when the Queen calls, the sky answers." | — |
| `v07.mp3` | George | 0.5, 0.3 | 3.63 s | "Between the wars, build a house that outlives you." | — |
| `v08.mp3` | Harry (Cael) | 0.4, 0.5 | 2.43 s | "This time, I won't stay buried." | — |

### 5c. Music

**Files:** `main game/public/audio/soundtrack/<id>.mp3` on `origin/main` and `origin/trailer-v5`.

Its `provenance.json` reads: "Six user-supplied soundtrack files, authorized for Crownfall game assets… MP3 bytes and
embedded tags are preserved". `main game/public/video/SOURCES.md` credits them to the creator.

| Track | File | Trailer use |
|---|---|---|
| **Le Roi Muet** | `le-roi-muet.mp3`, 3,928,880 B, 163.45 s | **v1–v5, Acts I–II.** It falls silent for about 0.9 s (21.5–22.4 s), then gives its first full downbeat at 22.5 s. Started at track 0.5 s, that silence falls at 0:21.0 and the downbeat on the first gameplay frame at 0:22.0. Gain 0.55. In v5 it runs 0:00–1:10.0 (70.0 s) and fades out over 2.6 s. |
| **La Fêlure Demeure** | `la-felure-demure.mp3`, 3,795,431 B, 168.84 s | **v1–v5, Legacy act to the end.** It is offset so its crescendo peak (164.5 s of the track) lands on the last cut before the title, then hard-cut. In v5 it plays from track 114.7 s, at 1:10.5–2:00.9. |
| **Sanguis et Terra** | `sanguis-et-terra.mp3`, 4,380,902 B, 182.28 s | **v5-alt only**: track 49.5–126.5 s, then 140–147.5 s under the end card. v1–v5 rejected it: "already the credits' score; loud from bar one". |
| Slay the Iron Slave, Cyning Slieht, Krom Shahid | same folder | Rejected: "no silence-to-downbeat shape for the turn", and Krom Shahid has "too short a build". |

**Licensing:**
- *La Fêlure Demeure*'s tags read artist `myles4miles` and comment `made with suno; created=2026-10-24T05:06:50Z`. It is a
  Suno track, so commercial use depends on the creator's Suno plan; `design/DECISIONS.md` holds it back until the
  author answers. *Le Roi Muet* and *Sanguis et Terra* carry no tags at all, so git records nothing about how they were
  made. I would ask about them too.
- `origin/main` also has **twenty "Songs of the Interregnum"** (Google Lyria 3.5 through the Gemini API, made 21 Nov).
  "Lyria output carries Google's SynthID audio watermark." No trailer has used them.
- **Sound effects** are Stable Audio 3.0 Small SFX under the Stability AI Community License (free below US$1M a year in
  revenue): `P01_bell`, `E04_whoosh_up`, `E09_shatter`, `E10_shards`, `E13_blade`, `E14_wind`, `E17_strike`, `E28_fall`,
  `E33_title_boom`. They are in this repo at `claude-game/crownfall-{intro,prologue}/audio/sfx_sa/`. The E-series is not
  at intro commit `e0b131f`, although the trailer README's rebuild recipe says it is.
- **Game sounds:**
  - v5 used `web/src/assets/audio/gambit/rite_wyvern_{wingbeat_1,wingbeat_2,screech_1,screech_2,strike_1}.mp3`, cut
    from CC0 recordings (`docs/play/SUMMONS.md`).
  - v5-alt used `check_toll.mp3` and the effect reels' own audio.
  - v1–v5's Quest UI tones are in TV5 `audio/quest-ui-*.wav`, made by `tools/quest-ui-sounds.py`. These are Quest
    sounds and are out under the new rule.

---

## 6. Sources: in git, and local-only

### 6a. Media in git (reachable now)

Refs checked against GitHub: `trailer-captures` `f8f5e1a5`, `ccr-f35f8eef-j0bu6t` `3f0b2b54` and `trailer-v5`
`f7c45fd6` match `git ls-remote`.

| What | Path | Branch | Size |
|---|---|---|---|
| **The creator's gameplay captures**: 1920×1080, 24 fps, H.264 CRF 16, virtual clock, **no audio**, from main at `272ece4a` on a Windows 11 PC with a Quadro T1000. Each has a `take.json` with events logged by frame. | `trailer-captures/01-a1-opening-position-wide` (6 s), `02-a2-pawn-duel` (10 s), `02b-a2-second-pawn-duel` (5.96 s), `03-a3-bishop-spell` (6.88 s), `04-a4-queen-summon` (9.46 s, wyvern and fatality), `05-a5-checkmate-downfall-result` (18.96 s), `06-a6-violet-night-wide` (6 s), `07-b1-overview`, `08-b1-churchyard`, `09-b1-village-pond` (11.5 s each), `10-b2-people-follow-a-villager` (13 s); `11-b4-quest-elderbloom-village-emulation` (12 s, **Quest: unusable now**) | `origin/trailer-captures` (`749d49b8`, `f8f5e1a5`) | 11 takes, 331.5 MB in all. The coordinator's earlier note said "20 clips, 422 MB", but this ref holds 11 MP4s plus 11 JSONs. |
| Game films | `main game/public/video/crownfall-opening.mp4` (241.4 s, 720p), `crownfall-prologue.mp4` (356 s, 720p), `crownfall-ealdholt-opening.mp4` (30 s, 720p30), `crownfall-opening-titles.mp4`, `crownfall-end-credits.mp4` (1080p) | `origin/main`, `origin/trailer-v5` | 27.6, 31.6, 13.8, 1.3, 7.6 MB |
| Soundtrack | `main game/public/audio/soundtrack/*.mp3` | `origin/main` (26), `origin/trailer-v5` (6) | 3–4.4 MB each |
| v5-alt voice | `films/crownfall-meta-vr-2026/v5/vo/` | `origin/trailer-v5` | 631 KB, **copied to `audio/vo-v5/`** |
| v5 thumbnails (Blender + gold lockup) | `films/crownfall-meta-vr-2026/out/thumbnail/crownfall-thumbnail-{1920.png,1280x720.jpg}`, `…-alt-faceoff-{1920.png,1280x720.jpg}` | `origin/ccr-f35f8eef-j0bu6t` | 766,007 / 92,089 / 1,657,801 / 104,456 B |
| v5 QC reports | `films/crownfall-meta-vr-2026/out/qc/{crownfall-meta-vr-start-2026-final-v5,final-v5-qc-full}.txt` | `origin/ccr-f35f8eef-j0bu6t` | 1 KB each |
| Hero stills: 13 JPEGs from the **v1** 1:50 master (labels, HUD and Quest shots visible; v5 has none of its own) | `films/crownfall-meta-vr-2026/out/hero/` | both trailer branches | 2.8 MB |
| Blender scene sources (B1–B4, m02, m06, t01, war4; Blender 5.3 `bpy`) and the army models they load | `films/crownfall-meta-vr-2026/blender/src/`; `main game/public/models/{korvenia,solforiz}/` (85 files) | both trailer branches; models also on `main` | 115 KB; 28.7 MB |
| Trailer tools: EDL builder with float and push-in, story renderer, titles (incl. the `thumb` lockup), QC, Quest capture harness | `films/crownfall-meta-vr-2026/{src,tools}/` | `origin/ccr-f35f8eef-j0bu6t` (latest) | — |
| Launch key art v2 (AI-edited, 1672×941) | `main game/public/assets/launch/cinematic-v2/splash.webp` | `origin/trailer-v5` | 249,334 B |
| Game sounds | `web/src/assets/audio/gambit/*.mp3` | `origin/main`, both trailer branches | — |
| Brutal Gambit game and capture kit (no footage) | `films/brutal-gambit/` | `origin/films/brutal-gambit` | 29 KB |
| Narration stems, SFX, film sources | `claude-game/crownfall-{intro,prologue,ealdholt-opening,credits}/` | this repo | — |

### 6b. Local-only on other machines: not reachable now

| What | Where it was | Status |
|---|---|---|
| Every master and draft, including **the delivered v5** (332,555,780 B, SHA-256 `80ae9fdeaddd6409b987641c37ce9d02668c74fd1d773ac7f753425f4b7bdc25`), and the contact sheets | v1–v5 session `session_01Ufmw2oxiZJS84HKPArFuU7` (branch `ccr-f35f8eef-j0bu6t`); v5-alt session `session_01A8JfgudBGJa2MHqXpBHSsJ` | gone; no GitHub release holds them |
| Blender renders (`blender/out/`, `out_gpu/`, `patch/*.blend`), rendered on Patch L40S GPUs | v1–v5 session and Patch | can be re-rendered from `blender/src/`; all 10 jobs cost 408 Patch credits ($4.08) |
| Quest emulation captures (`capture/01…11`), used as Q01–Q03 | v1–v5 session | gone, and excluded by the new rule anyway |
| The creator's Drive clips 02–16 (folder `1G0jqlGC6KTS8wony1nEKhQiR6OINpJG3`) | the copy in the v1–v5 session | that copy is gone. The originals may still be in Drive, but I did not check. All are excluded footage anyway. |
| v5-alt effect reels (`va-lance`, `vb-fieldgun`, `phoenix-model-violet-night-full`, `stump-wyvern`, `stump-undead`), its segments and its mix | an earlier session's scratchpad (`/tmp/claude-0/-home-user/fe077ac9-…`) | **gone**; `v5/build.py` points there |
| The native-1080p story and title frames (`.cache/`) and the stems (`.sources/`) | v1–v5 session | can be rebuilt with `tools/render-story.cjs` from the cines-engine commits in this repo |
| The private assets needed for new captures: arena package `gameport-look-360-2026-11-10` and Elderbloom release `elderbloom-village-2026-11-06` | the creator's Windows PC | only the creator can capture with them |

### 6c. Gaps and contradictions in the record

- TV5 `README.md`, TREATMENT.md and the first half of EDIT_DECISIONS.md still describe the 2:50 morning plan.
- v4's `SHOT_LIST.md` totals 126.000 s, but DELIVERY.md says 3,016 frames (125.67 s). v5's numbers agree (130.375 s,
  3,129 frames).
- Two different "v5"s exist on two branches, from two sessions, both made on the same evening. TV5's `v5/README.md`
  cites a mix command that was never committed.
- The v1–v4 rules "No new voice, music or imagery is generated by AI" and "The wyvern and phoenix (CC BY) are not shown"
  were each broken by a v5:
  - v5-alt used new voices and AI key art, and shows both creatures with no credit.
  - The delivered v5 shows the wyvern, with the credit moved to the description.
  - The licence text (`main game/public/models/crownfall-wyvern.CREDITS.md`) says "The credit must appear wherever the
    model is used". CCR SOURCE_MANIFEST.md argues that "CC BY 4.0 accepts credit in any reasonable manner for the
    medium".

---

## 7. Keep, avoid, do better: my own judgement (not from the documents)

All of this section is my opinion. It assumes the author's current rules: Open Game Jam; **desktop and mobile in the
browser only, no Quest or VR at all**; focus on the chess game; new captures of My Legacy and the Chronicles library.
It also assumes the jam's page limits as relayed by the coordinator: up to 2 min, 16:9 1080p, under 100 MB, titles at
most 25 % of the running time.

### 7a. What the no-Quest/VR rule takes out of the previous trailer

| Element | Where | Action |
|---|---|---|
| Q01 Prologue on Quest's in-world screen, plus the head lean | v4/v5 0:22–0:30 | cut. Prologue lines L24/L25 only with a new desktop picture, or drop them. |
| Q02 Quest Home in the headset, Q03 the tracked hand pinching | v4/v5 0:30–0:37; v1–v3 Q03 | cut, with the Quest UI tones |
| L11 + L1Z, the Quest table-top miniature pushed into and faded to the village | v4/v5 1:10–1:14.8 | cut. The "miniature to kingdom" reveal has to be rebuilt from desktop material (for example the village Overview into the eye-level run) or dropped. |
| Capture 11 (Quest Elderbloom emulation) | `trailer-captures`; v5-alt 0:52.5 | do not use |
| The "cinematic float" (v5) and head sway (v5-alt) | every desktop gameplay shot | The stated purpose is VR. Replace them with motivated camera moves: the game's own cameras, push-ins, Blender. |
| *META QUEST · WEBXR · HAND-TRACKED, NO CONTROLLERS*; *COMING TO META QUEST* | end cards | replace with a desktop and mobile, browser-based call to action |
| "Now the board is yours. **Step inside it.**" | v5-alt `v03.mp3` | avoid. It reads as VR, and the rest of the line is not strong without it. |
| Labels naming QUEST or WEBXR; the v1 hero stills | v1–v3 | not reusable |
| The 1080×1920 Brutal Gambit plan | `films/brutal-gambit` | not VR. A vertical cut would actually suit mobile, but the jam page wants 16:9. |

### 7b. Keep

- **The music-architecture edit.** A track's own silence-then-downbeat lands on the first gameplay frame, and a
  crescendo peaks on the last cut. Then: a hard cut to silence, the last line alone, the bell, the boom, the title.
  Reviewers praised this ending twice.
- **Cael's line, "They told me I was born without a name…"**. The creator asked for it, and both v5s kept it. So did
  "Mate. The king is dead." and "Unless you give the kingdom a reason to remember." From v5-alt, the voice stems
  "Every capture is a battle." / "Every spell, a storm." / "And when the Queen calls, the sky answers." are the clearest
  "what is this game" copy ever made for it, and they are already paid for.
- **The bell bookend and the CROWNFALL strike.** On lettering: the previous production read Cinetic's ban on serif and
  gold against Crownfall's identity, and applied Cinetic's own rule that "a supplied brand wins" (TECHNICAL_AUDIT.md).
  It kept Cinzel gold for the title and adopted only Cinetic's mechanics: centred statements, few type events, 3:1
  legibility, no cross-dissolves. I would do the same with Cinetic v3: Cinzel gold for CROWNFALL and the end card, and
  Cinetic's timing grid and one-line discipline for everything else.
- **The strongest gameplay beats in git**, all desktop: the duel clash, the frost-line, the wyvern dive (f0–21, f54–88),
  the downfall and kneel, AETHELGARD WINS and the Violet Night wide. Also the **virtual-clock capture method** and sound
  placed on logged frames. And the gates: measured QC and an independent review of the *final* cut.
- **HUD cropped away**: "less interface" was an explicit note. For the jam, though, one honest beat of the real UI
  (a move being played on desktop, and on a phone) may help newcomers.

### 7c. Avoid

- **Over the limits.** v5 runs 2:10 and is 333 MB. The jam page wants ≤2:00 and <100 MB. At 1080p24, two minutes needs
  roughly ≤6 Mb/s in total.
- **The 6 s black opening**, which every version had. It costs the hook on a jam page. Put the Year 33 / Cael idea over
  picture instead.
- Flat menu panels; montages of repeated shots; long static village holds.
- **The known defects:**
  - the ANGLE black frames;
  - the summon skeleton and the flat-backdrop kneel;
  - B2's bright-disc frames;
  - war4 lighting Aethelgard for only 9 frames. If W04 is reused, re-render it so all four powers hold.
- Lingering gore: check it against the jam's content rules.
- **CC BY creatures with no credit.** If the wyvern or phoenix appears, put the credit in the description at least. The
  creator chose that; the licence file asks for more.
- **Uncleared music.** Hold *La Fêlure* (Suno) until the plan is confirmed, and ask about *Le Roi Muet* and *Sanguis et
  Terra* too.
- Narration overload: v5 carries 15 lines in 130 s.

### 7d. Do better

- **New captures of today's game**, since every take is from 17 Nov. That means:
  - the chess match with hit-stop, weapon trails and the element spells;
  - My Legacy;
  - the **Chronicles library**, which no trailer has ever shown;
  - **the game running on a phone browser**, which no trailer has shown either.

  Capture **with game audio** this time: the Brutal Gambit kit's `sounds.json` already rebuilds the soundtrack from the
  game's own voices and blows.
- **One spectacle sequence.** The Brutal Gambit (one Knight eats an army; ten Knights; the Supernova mate) is a
  ready-made, creator-referenced set piece. It has to be filmed 16:9, on the creator's GPU PC.
- **Clarity in the first 5 s**: chess where every capture is a fight between living armies. Newcomer clarity never
  scored above 5/10.
- **An end card with a URL or call to action.** No trailer has had one. Ask the author for the link.
- **Reproducibility.** Commit the EDL and the mix, and keep the renders in this production's ignored `out/`. Neither
  v5 can be rebuilt exactly today.
