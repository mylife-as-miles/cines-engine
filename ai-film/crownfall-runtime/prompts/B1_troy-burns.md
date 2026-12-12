# CROWNFALL: KING OF KINGS · B1 · Troy burns · beat 1 of 2 · shots 1–7 · film 0:00–0:44 (44 s on screen, generate 45 s)

This is the first of the RUN:TIME cut's two HappyWan generations, built from `design/CUT.md`. It is the end of the fight, under the song's opening verse and the start of its build:
- the last salvo through Cael's open hand (hand frame 1);
- the city burning under its green banners while he watches;
- Liora in her green sash bringing the last civilians down to the arch;
- his face;
- the fall;
- the lantern smashed;
- the red dawn and the standard-bearer's unanswered banner.

Beat 2 opens under that red sky.

**Rewritten 12 December as a musical, on the author's brief.** The earlier beat (the open hand, from the city before dawn to the second hold) is in this file's git history as `B1_the-open-hand.md`.
- **Sound:** no one speaks and nothing is sung in the take. It carries effects only, and the song is laid over it in the edit.
- **Green:** Solforiz glass green (the author's choice) appears only in the banners, Liora's sash and the furled flag in her arch. The storm lantern is now plain glass with a pale amber flame, and the truce lamp is long dark.
- **Cael:** never triumphant. He watches what he ordered with horrified complicity, seen over his shoulder, then close in the firelight.
- **No names:** no film or director is named in the prompt.

Choices of mine, for the author to overrule:
- **Where Cael stands in shot 1:** at the gatehouse breach, the place of shots 2 and 4, so all three shots of him are in one place.
- **A person in every frame:**
  - In shot 1, Aethelgard's gun crews stand small in the forecourt below. When his hand comes down, the frame still holds people.
  - In shot 5, three soldiers stand small among the abandoned cannon at the lower left, and Liora and the boy are tiny under the arch at the lower right. Shot 6 joins it.
- **The captain in shot 7:** he stands small at the front of the ranks, so Beat 2 can open behind his shoulder. CUT.md does not name him in Beat 1.
- **The red sun:** a dull disc low at frame left, behind smoke, with no flare.
- **"Troy" is kept out of the prompt.** The prompt's title says "The city burns", because the word could pull in a classical look.

## References, in this order (6)

1. CAEL (character sheet, three panels; R08)
2. LIORA, with her green sash (character sheet, three panels; R09)
3. THE BOY (identity still, full figure; R03)
4. THE CAPTAIN AND THE STANDARD-BEARER (identity still, two full figures side by side; R04)
5. SOLFORIZ AND THE CROWN, with the green banners (environment; R05)
6. THE FORECOURT, THE GREAT STAIR AND THE ARCH, with the amber lantern and the furled green flag (environment; R06)

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the six pictures above as `image_references` in this order.
- **Format:** 45 s, 21:9, 720p or 480p: the author's choice.
- **Cost (quoted 12 December 2026):** 90 credits at 720p; 45 credits at 480p.
- **Sound:** `generate_audio` on, for effects only: the guns, the hum and its cut, fire, the collapse, glass, the pipes. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** 14,566 characters, measured with the sheet's parser. HappyWan takes up to 25,000.
- **After the take, free fixes in the edit:**
  - trim to 0–44 s;
  - lay the song over the take, entering at film 0:00.7 (`tools/make_music.py`), with the effects under it;
  - the grade and fine grain.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — BEAT 1 · THE CITY BURNS

References: @Image 1 — character sheet: CAEL · @Image 2 — character sheet: LIORA · @Image 3 — identity still: THE BOY · @Image 4 — identity still: THE CAPTAIN AND THE STANDARD-BEARER · @Image 5 — environment: SOLFORIZ AND THE CROWN · @Image 6 — environment: THE FORECOURT, THE GREAT STAIR AND THE ARCH

Reference-to-video · 45 s · 7 shots, hard cuts · 21:9 · live action, photographed realism

---

## SCENE INTENT

The end of a siege, before dawn. A king holds a city's last armoured shutter open with his raised hand for one more salvo, lets it go, and then stands still and watches the city he ordered destroyed burn, fall and go dark, while a young signal keeper brings the last of its people to shelter. He is never triumphant: by the red dawn the audience has seen the beauty of the destruction and the man who made it, and no one cheers.

---

## GLOBAL LOCKS

**Character identity** — CAEL exactly as @Image 1: about forty-five, broad, heavy-shouldered, tall, weathered pale olive skin, short dark hair greying at the temples, a short dark beard, deep-set grey eyes under a heavy brow. LIORA exactly as @Image 2: about twenty, slight, warm brown skin, dark brown eyes, black hair pulled back hard, dust on her face. THE BOY exactly as @Image 3: about six, a respirator a size too big, its strap slipping. THE CAPTAIN and THE STANDARD-BEARER exactly as @Image 4: the captain about fifty, square, clean-shaven, grey hair cropped; the standard-bearer about eighteen and thin, his tall banner bound tight in black cord.
**Wardrobe override** — none: exactly as the pictures. Cael: dented, blackened plate, no colour, crown or emblem; a heavy charcoal wool cloak; his RIGHT forearm bound in grey linen from wrist to elbow, the blood soaked through near-black, never red. Liora: respirator hood pushed back onto her shoulders; a long ash-grey and umber coat to her shins; across it, left shoulder to right hip, a broad sash of worn glass-green cloth, plain, no emblem. The boy: a dusty umber tunic.

**Location / environment continuity** — SOLFORIZ exactly as @Image 5: a capital climbing a mountain terrace on terrace in weathered sand and ash-grey stone, older than anyone alive, to THE CROWN at the summit: a brutal, monolithic ring of black iron pressureworks towers, pipes and armoured shutters on a great retaining wall. Long plain glass-green banners hang down the terrace walls and from the Crown's towers. THE FORECOURT exactly as @Image 6: broken paving, abandoned cannon and dust at the foot of the wide, cracked great stair; a stone signal arch where stair meets forecourt. THE GATEHOUSE BREACH: a ruined command post, one wall gone, looking out over the forecourt and the city to the Crown.

**Props and temporal state** — THE CROWN'S SHUTTERS: iron plates over its openings, all shut but the last at the start. THE STORM LANTERN in the arch: plain clear glass, a small pale amber flame, a round mirror behind it; it hangs until shot 6. THE SIGNAL FLAG: glass green, furled tight on a short pole against the arch. THE STANDARD-BEARER'S BANNER: bound, near-black, never opened here. The truce lamp is long dark: no white lamp anywhere.

---

## MOVIE COLOR

Pre-dawn slate #2B3640 sky and shadowed stone; ash #8E887D stone, dust and cloth; charcoal #141414 shadows that hold detail. Fire in furnace amber #E08A3A and a deeper orange inside the smoke, always seen through layered haze, with embers. Solforiz glass green #2A7A50 only in three things: the banners, Liora's sash and the furled flag; worn cloth, clearly green against slate and fire, the only green. From shot 7: the sun up through smoke, the sky blood red, ochre dust #B59A6A hanging in it. Skin natural, blood near-black. No gold, no teal-and-orange, no green light.

**Influences, each with its purpose** — monumental scale and atmospheric perspective: haze in layers, far forms fading into the sky, an oppressive iron machine, a restrained camera, people dwarfed by what they built · formations and bound banners in a world older than its people · a burning land, a blood-red sky, a king isolated by what he ordered · the disturbing beauty of destruction, spectacle against suffering · a commander watching the city his orders burn with horrified complicity: over his shoulder against the burning land, then his face close in the firelight. Grammar, never imitation.

**Camera package** — large-format digital cinema, spherical primes · 21:9 · 24 fps · 180-degree shutter · fine, even grain · deep focus, except shot 2's soft foreground shoulder and shot 4's close · always at standing eye level; locked off; no zooms, no moves, no aerials. Light only from things we can see: the pre-dawn sky, fire, gun-flash, the lantern, then the red sun. No flare, no bloom; highlights clip cleanly.

---

## VOICE DNA (immutable)

No one speaks in this take: no words, no voices, no singing, no crowd.
CAEL, breath only: a big man of about forty-five breathing too hard for a man standing still, slow and heavy through the nose, held down; heard only close, in shots 1 and 4.

---

## AUDIO DESIGN

Effects only, no music; spare, so a song can be laid over it later. Guns, and a low hum like pressure in the ears while he holds, cut dead as his hand falls; fire far off and wind; ash and feet; his breath close; a long, deep collapse; the roar of the dust and breaking glass; then near silence and air hissing from broken pipes. Loud to quiet.

---

## FIRST-FRAME ANCHOR

Hand frame 1: the back of Cael's raised open right hand centred, fingers up, thumb to frame LEFT, filling 65 percent of frame height, the bandaged forearm entering from the bottom; beyond, sharp, through the breach, the burning city climbing to the Crown at the top of frame, every shutter shut but one stalled halfway. Pre-dawn dark.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE LAST SALVO (HAND FRAME)
**[TIME]** 0.0–8.0 s
**[CAM]** 40 mm, the lens 1.0 m behind the back of Cael's raised right hand, at the hand's own height, level and square to it; deep focus; locked. Only his hand and bandaged forearm, from the bottom of frame.
**[BLOCK]** He stands in the gatehouse breach. His open right hand centred, fingers up, thumb to frame LEFT, 65 percent of frame height. Beyond, sharp: below, Aethelgard's gun crews small at their batteries in the forecourt, partly hidden by his forearm; the city climbing in haze; far up, above and between his fingertips, the Crown, long green banners on its towers, some burning. Every shutter is shut but the last, stalled halfway across its opening.
**[ACT]** 0.0–2.5 s: the shutter hangs dead still; the air at its edge warps like heat; nothing glows. His fingers shake; the linen darkens. Gun-flash lights the haze from below. 2.5 s: the second salvo goes in through the opening: fire blooms inside the Crown and out through the gap, embers rising. 5.0 s: the hand comes down and drops out of the bottom of frame. At once the shutter drops shut with its full weight; fire pushes out around its edges. 5.0–8.0 s: the Crown burning far up; the gun crews small below.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The guns; the hum while he holds, cut as the hand falls; the slam and the hit, far.
**[STATE OUT]** The shutter shut, fire leaking round it; the hand gone.

### SHOT 2 — THE BURNING CITY
**[TIME]** 8.0–14.0 s
**[CAM]** Hard cut. 35 mm, standing eye height, over Cael's right shoulder at the breach; locked. His dark shoulder, cloak and the back of his head fill the left third, soft; the city sharp beyond.
**[BLOCK]** Through the breach the whole capital climbs tier on tier to the Crown at the top of frame; haze in layers between the forecourt, the terraces and the Crown, each paler. Long green banners hang down the terrace walls.
**[ACT]** Fire burns inside the haze on every tier; embers rise into the slate sky; the green banners burn from the bottom up, burning pieces falling. Cael does not move. Only smoke, fire and embers move.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Fire roaring far off; wind.
**[STATE OUT]** The city burning to its summit; Cael still.

### SHOT 3 — THE LAST OF THEM
**[TIME]** 14.0–20.0 s
**[CAM]** Hard cut. Wide, 35 mm, eye level, from the forecourt toward the foot of the great stair; locked.
**[BLOCK]** As @Image 6: the stair climbs from lower centre into the burning city; the arch at frame right, its lantern a pale amber flame, the green flag furled beside it. Liora small and off centre on the lower flight behind the last civilians, the boy holding her coat.
**[ACT]** Ash falls through the frame. Liora drives the last civilians down the lower flight, one arm sweeping them on, her green sash across her coat. 17.0 s: they reach the arch and pass under it. 18.0–20.0 s: she stops at the arch and looks back up at the burning terraces, the boy against her.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Ash falling; feet on stone; distant fire.
**[STATE OUT]** Liora at the arch looking up; the boy holding her coat.

### SHOT 4 — HIS FACE
**[TIME]** 20.0–25.0 s
**[CAM]** Hard cut. Close, 75 mm, eye level, locked. His face in profile in the left third, facing right toward the city, room before him; the breach's dark edge soft behind him.
**[BLOCK]** Cael alone. The fire is off frame right; its light falls across his face.
**[ACT]** Firelight moves on his face, amber and shifting, dust in his beard. His eyes on the city. Nothing in his face moves but the light: he does not blink, speak or turn. No tears.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** His breath, slow and too hard; the fire far off.
**[STATE OUT]** His still face in the moving light.

### SHOT 5 — THE FALL
**[TIME]** 25.0–33.0 s
**[CAM]** Hard cut. Extreme wide, 24 mm, standing eye height in the forecourt, horizon low, locked.
**[BLOCK]** Lower left: three of Aethelgard's soldiers small among abandoned cannon, backs to camera, watching. Lower right: the arch, Liora and the boy tiny beneath it. Beyond: the stair and the burning terraces climbing to the Crown on its great retaining wall, haze in layers.
**[ACT]** 25.0–27.0 s: a burning tower of the Crown leans outward. 27.0–29.0 s: it falls across the great retaining wall; the wall cracks and gives where it strikes. 29.0–33.0 s: terrace after terrace below settles and slides down in fire and dust, the green banners going down with it; fire blooms inside the dust; embers rise in sheets; the upper city comes down; a wall of dust starts rolling toward the forecourt.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** A long, deep collapse: stone grinding and breaking; fire.
**[STATE OUT]** The upper city gone into fire and dust; the dust wall coming on.

### SHOT 6 — THE ARCH
**[TIME]** 33.0–38.0 s
**[CAM]** Hard cut. Medium-wide, 35 mm, eye level at the arch; locked.
**[BLOCK]** The arch at frame right, the lantern under its crown, the furled green flag against one leg; Liora and the boy at its mouth; the forecourt behind them at frame left.
**[ACT]** 33.0–34.5 s: the dust wall rolls in over the forecourt, grey-brown, full of embers. Liora pulls the boy under the arch and folds her coat round him. 35.0 s: the lantern shakes loose, falls and smashes on the paving; the glass bursts, the flame goes out. 36.0–38.0 s: she pulls its round mirror free of the wreck and holds it to her chest, her green sash dark with dust; dust pours past the arch.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The roar of the dust; glass breaking.
**[STATE OUT]** Liora and the boy under the arch, the mirror in her hand.

### SHOT 7 — THE RED DAWN
**[TIME]** 38.0–45.0 s
**[CAM]** Hard cut. Wide, 24 mm, standing eye height in the forecourt, horizon on the lower third, two-thirds sky; locked.
**[BLOCK]** The army of Aethelgard small in its ranks among abandoned cannon across the lower third, facing the ruins; the captain small at the front; the standard-bearer at frame right. Where the upper city stood, a low, broken ridge of smouldering ruin.
**[ACT]** 38.0–40.0 s: the dust thins. The skyline is gone. The sun is up through the smoke, a dull red disc low at frame left, and the sky is blood red; embers drift down like snow. 41.0–43.0 s: the standard-bearer lifts his bound banner high. No one answers; no one moves. 43.0–45.0 s: he lowers it.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Silence; air hissing from broken pipes.
**[STATE OUT]** The army still under the red sky; the banner lowered, bound.

---

## PERFORMANCE ARC

CAEL: holding the shutter, shaking → lets it go → stands still and watches what he ordered, and does not look away. Never triumphant, never weeping: the horror held under a face that does not move.
LIORA: driving the last of them, fast and hard → looks back at the burning city → under the arch, the boy against her, the mirror in her hand.
THE BOY: holds her coat throughout.
THE STANDARD-BEARER: lifts his banner to a silent army → lowers it.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The hand that held the shutter open lets go, and the city dies. The city's green burns and goes down with it; one green sash is left standing. Every spectacle is followed by a small human frame: the burning city by his face, the fall by the arch.

---

## PHYSICS LOCKS

The held shutter in shot 1 stops dead halfway: it does not wobble, drift or rise, and keeps its angle. Nothing glows: no beams, aura, sparks or energy, no light from his hand. Only the air at its edge warps, like heat haze. When the hand comes down, the shutter drops at once with its full weight. Fire blooms inside dust and smoke as many flames in the haze, never a single round fireball. The fall has a visible cause: the tower strikes the retaining wall and the wall gives there; the terraces settle and slide in sequence, heavy and slow at that scale. Banners burn upward and fall in burning pieces. The lantern breaks into glass; its mirror stays whole. Real weight in armour and cloth.

---

## AUDIO LOCKS

No speech, no lip movement, no crowd voices; no music, no singing, no score. Only effects with a visible source; no whoosh or magic sound for the hold, only the hum.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Faces, armour, coats and the RIGHT-forearm bandage as the pictures in every shot. Liora's green sash in every shot she is in. The lantern amber until it smashes. Pre-dawn slate and fire until shot 7, then the blood-red sky. Eye level, locked, in every shot.

**[NEGATIVE]**
- No aerial or high-angle view; no low heroic angle on Cael; no crown; no triumph, raised fist or smile; no looks into the lens; no truce lamp or white lamp; no green but the banners, the sash and the flag: no green light, glass, fire or sky; no glowing hand or magic effects; no single round fireball; no red cloth, the banner stays bound; no extra fingers.

---

## GENERATION PRIORITY ORDER

1. The hold in shot 1: the shutter dead still, nothing glowing; it drops when the hand comes down
2. The hand frame: right hand, back to camera, fingers up, thumb to frame left, 65 percent, deep focus
3. Character identity, Liora's green sash, the right-forearm bandage, the near-black blood
4. Green only in the banners, the sash and the flag; the lantern amber
5. The fall's cause: the tower across the retaining wall
6. Eye level, locked; people small against the city; layered haze, fire inside it, embers
7. Light: slate and fire, then the blood-red dawn
8. Effects only: no voices, no music

---

## FINAL STATE

Awe turning to shame: the burning was beautiful, and the man who ordered it could not look away. When the sun comes up red and no one answers the banner, the victory feels like a grave.

Use hard cuts only between shots, no morphing or dissolves. Keep every character identical in every shot. No subtitles, on-screen text, letters, symbols, logos or watermarks anywhere.
```

## What to look for when it comes back

- **The hold (shot 1):**
  - The far shutter stops dead halfway: no drift, wobble or rise.
  - Nothing glows anywhere; only the air at its edge warps.
  - It drops at once when the hand comes down, and fire comes round its edges.
- **The hand frame (shot 1):**
  - His right hand, back to camera, fingers up, thumb to frame left, about two-thirds of frame height, five fingers.
  - The Crown and the city beyond are sharp. Beat 2 repeats this frame twice.
- **Cael (shots 2 and 4):**
  - Still. Never triumphant, never weeping.
  - Over his shoulder in shot 2, with the city sharp; his face close in shot 4, with only the light moving.
  - The face and black plate of Image 1, no crown; the bandage on the right forearm, the blood near-black.
- **The green:**
  - The banners on the terraces and the Crown read as green and burn.
  - Liora's sash is green in shots 3, 5 and 6.
  - The furled flag in the arch is green.
  - Nothing else is green: the lantern is amber, and there is no green light.
- **The fall (shot 5):**
  - The tower visibly strikes the retaining wall before the terraces go.
  - Fire inside the dust, no round fireball, embers rising.
- **The arch (shot 6):** the lantern falls and smashes, and Liora holds the round mirror after.
- **The red dawn (shot 7):**
  - A blood-red sky through smoke; embers falling like snow.
  - The standard-bearer lifts the bound banner and lowers it; it stays bound and near-black.
- **Sound:** effects only. No voices, no singing, no music. The hum cuts as the hand falls.
- **Throughout:**
  - Eye level, locked, no aerials.
  - A person in every frame.
  - No text, letters or symbols anywhere.

## Take log

- t1:
