# CROWNFALL: KING OF KINGS · B1 · The war · beat 1 of 2 · shots 1–8 · film 0:00–0:44 (44 s on screen, generate 45 s)

The first of the RUN:TIME cut's two HappyWan generations. **Rewritten 12 December for the new shape** after the author asked where the war was ("What about the army from both sides? ... start from... those 2 videos I sent... they're running... Then... 2 army of people colliding. That is exactly what then it's given on to the bit of it being destroyed"). It opens like their two reels and ends on the fall:
- Aethelgard's charge across the glass plain under fire, seen from among the runners;
- Solforiz's pressure-guard pouring out of the gate under green banners;
- the two armies colliding, seen from above;
- Aethelgard's heavy guns turning from the gate to the Crown;
- the last salvo through Cael's open hand;
- the city burning while he watches;
- Liora bringing the last civilians to the arch;
- the fall.

What the author settled on 12 December, written in:
- **Weapons:** guns, blades and fire arcs, a mix of advanced and medieval "like Dune or Mad Max". Rifles and heavy guns fire with flash and smoke, Solforiz's terraces hurl glowing arcs of molten glass, and the two sides meet with spears, curved blades and shields.
- **The clash** is seen from above, as in their reel.
- **Solforiz's soldiers** are a desert pressure-guard.
- **Night:** a crescent moon, cold blue haze, fire the only warm light.
- **The film can lean sci-fi.**
- **Sound:** no one speaks and nothing is sung in the take. It carries effects only, and the song is laid over it in the edit from 0:00.7.
- **Green:** Solforiz glass green #2A7A50 appears only on Solforiz's sashes, its banners and the bound flag.
- **No names:** no film or director is named in the prompt.

The earlier beat ("Troy burns", red dawn, cloak) is in git history as `B1_troy-burns.md`.

Choices of mine, for the author to overrule:
- **Shot 1 moves with the runners and shot 3 drifts down,** as in the author's reels. Every other shot is locked off at eye height.
- **Cael stands on a broken outwork at the edge of the plain,** not at the gatehouse breach, because in this beat Solforiz still holds the gate. The hand frame and the over-the-shoulder shot are both there.
- **Shot 4, the guns turning to the Crown,** is the bridge from the war to the salvo. The last salvo is Aethelgard's heavy guns', as in the screenplay.
- **The fighting goes on, small, while the city falls.** It stops only for the fleet, at the start of Beat 2.
- **Cael's face is not in this beat.** It is in Beat 2, as he watches the ward.
- **The lantern is not smashed.** In Beat 2, in the blue hour with no sun, Liora flashes its own flame up at the ship with its mirror.
- **The forecourt picture is R13,** the forecourt with heavy guns, once made. If the author does not want it made, R06 is used instead, with its old cannon.

## References, in this order (8)

1. CAEL (character sheet, three panels; R08, Higgsfield job 8410cb84-41a5-4a79-9191-b54ab95439ca)
2. LIORA, with her green sash (character sheet, three panels; R09, job 889ece51-ff8f-4406-a6f6-870b744f8ff6)
3. THE BOY (identity still, full figure; R03, job 0bec4227)
4. THE CAPTAIN AND THE STANDARD-BEARER: Aethelgard's uniform (identity still; R04, job 733c0b1d-c37d-41b2-a2c8-c03fc446b1d9)
5. THE SOLDIERS OF SOLFORIZ (R10, job e92bc447-ad8a-4669-89fd-08774dcf6554)
6. THE WAR FROM ABOVE (R12, job f72ae007-367c-49da-a4d8-e0a0b52bc659)
7. SOLFORIZ AND THE CROWN (environment; R05, job 208efd5b-1781-42cd-8dd0-db8f16c25f56)
8. THE FORECOURT, THE GREAT STAIR AND THE ARCH, with heavy guns (environment; R13 once made, else R06 fifth pass, job b288e51c-6caa-4acc-89e7-e7d7606504f4)

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the eight pictures above as `image_references` in this order.
- **Format:** 45 s, 21:9, 720p or 480p: the author's choice.
- **Cost (quoted 12 December 2026):** 90 credits at 720p; 45 credits at 480p.
- **Sound:** `generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** measured with the sheet's parser on the approval page; the limit set for this cut is 15,000 characters (HappyWan takes up to 25,000).
- **After the take, free fixes in the edit:**
  - trim to 0–44 s;
  - lay the song over the take from film 0:00.7 (`tools/make_music.py`), with the effects under it;
  - the grade and fine grain.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — BEAT 1 · THE WAR

References: @Image 1 — character sheet: CAEL · @Image 2 — character sheet: LIORA · @Image 3 — identity still: THE BOY · @Image 4 — identity still: THE CAPTAIN AND THE STANDARD-BEARER, the uniform of AETHELGARD · @Image 5 — THE SOLDIERS OF SOLFORIZ · @Image 6 — THE WAR FROM ABOVE · @Image 7 — environment: SOLFORIZ AND THE CROWN · @Image 8 — environment: THE FORECOURT, THE GREAT STAIR AND THE ARCH

Reference-to-video · 45 s · 8 shots, hard cuts · 21:9 · live action, photographed realism

---

## SCENE INTENT

The last night of a war in a world of rust, steam and glass. An invading army charges across a plain of black glass under fire; a desert city's guard pours out of its gate to meet it; the two collide. Then the invaders' king, at the edge of the plain, holds the city's last armoured shutter open with his raised hand for one more salvo, lets it go, and watches the city he ordered destroyed burn and fall, while a young signal keeper brings its last people to shelter. Spectacle first, then its cost: he is never triumphant.

---

## GLOBAL LOCKS

**Character identity** — CAEL exactly as @Image 1: about forty-five, broad, tall, weathered, short dark hair greying, a short dark beard, a cut across the nose, deep-set eyes. LIORA exactly as @Image 2: about twenty, slight, warm brown skin, black hair pulled back hard, dust on her face. THE BOY exactly as @Image 3: about six, a respirator a size too big. THE ARMY OF AETHELGARD in the uniform of @Image 4: long charcoal wool greatcoats with high collars, matte black riveted plate, respirators at the chest. THE ARMY OF SOLFORIZ in the uniform of @Image 5: plated iron hoods with respirators and dark glass eyes, so no faces; ash-grey and umber coats and wraps; rusted plate; a glass-green sash on every man.
**Wardrobe override** — none: exactly as the pictures. Cael: the greatcoat and black plates of @Image 1, no cloak, no crown, no emblem; his RIGHT forearm bound in grey linen from wrist to elbow, the blood soaked through near-black, never red. Liora: her hood pushed back onto her shoulders, the long ash-and-umber coat, the broad glass-green sash from left shoulder to right hip. The boy holds her coat.
**Weapons** — advanced and old together. Aethelgard: tall riveted iron shields and long spears in the front ranks; long rifles with bayonets behind; heavy guns with long barrels of riveted iron plate on low steel carriages with iron wheels. Solforiz: spears with black glass blades, curved blades, long salvaged rifles, flame lances that spurt short jets of fire; from the city's terraces, pressure engines hurl glowing arcs of molten glass.

**Location / environment continuity** — THE GLASS PLAIN as @Image 6: a vast plain of cracked, wet black glass before the fallen gate of a mountain city. SOLFORIZ exactly as @Image 7: a capital climbing a mountain in sheer, plain stone terraces with rusted iron scaffolds, gantries, pipes and plate shutters bolted on; long plain glass-green banners down the terrace walls; at the summit, on a great retaining wall, THE CROWN: one vast round ring wall of rusted riveted iron with a refinery inside it, columns, flare stacks and steam, armoured plate shutters in the ring. THE FORECOURT exactly as @Image 8: inside the fallen gate, wet broken paving, two wrecked heavy guns, the great stair rising between sheer walls, the plain stone signal arch where the stair meets the forecourt. THE OUTWORK: a broken stone bastion at the edge of the plain where Cael stands, looking across the plain to the city.

**Props and temporal state** — THE CROWN'S SHUTTERS: all shut but the last, stalled halfway at the start of shot 5. THE STORM LANTERN under the arch: clear glass, a small pale amber flame, a round mirror behind it. THE SIGNAL FLAG: glass green, bound tight on its pole against the arch. THE STANDARD-BEARER'S BANNER: bound in black cord, never opened here.

---

## MOVIE COLOR

Night. Deep moonlit blue #2B3640 in the sky, the haze and the shadows; charcoal #141414 that still holds detail; black glass with a silver sheen of moonlight; sand stone #B59A6A cooled to blue-grey; rust and black iron. Warm only in fire: furnace amber #E08A3A in the fires and flare stacks, the molten arcs' orange-white heads, the muzzle flashes, the lantern; smoke white-grey in the moonlight. Solforiz glass green #2A7A50 only on its sashes, its banners and the bound flag: the only green. No red cloth, no gold, no green light.

**Influences, each with its purpose** — monumental scale and atmospheric perspective: haze in receding layers, people dwarfed by what they built · formations and banners in a world older than its people · the disturbing beauty of destruction, held against the men under it · a commander watching the city his orders burn, with horrified complicity: over his shoulder against the burning city. Grammar, never imitation.

**Camera package** — large-format digital cinema, anamorphic lenses · 21:9 · 24 fps · 180-degree shutter · fine grain · deep focus · soft halation round fire and a faint horizontal lens streak on the brightest points · dark shapes near the lens framing the far light · light only from what we see: the crescent moon, fire, muzzle flash, the arcs, the lantern. Shots 1 and 3 move as written; every other shot is locked off at a person's eye height.

---

## VOICE DNA (immutable)

No one speaks: no words, no singing. The armies: the roar of thousands, without words.
CAEL, breath only: a big man of about forty-five breathing too hard for a man standing still, slow and heavy through the nose, held down; heard close in shot 5.

---

## AUDIO DESIGN

Effects only, no music; spare enough that a song can be laid over it. Boots on glass, breath and gear; the hiss of the molten arcs and their bursts; rifle volleys; the thunder of the heavy guns; the crash of the meeting and the roar of the melee. Then far: a low hum while he holds, cut dead as his hand falls; the slam; fire roaring far off and wind; feet on stone and falling ash; a long, deep collapse. Loud, then vast, then far.

---

## FIRST-FRAME ANCHOR

Low among Aethelgard's running soldiers on the black glass plain at night: backs of greatcoats and black plate dark near the lens on both sides; far ahead, the city's terraces burning up the mountain to the Crown under a crescent moon; a glowing arc already high in the sky.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE CHARGE
**[TIME]** 0.0–6.0 s
**[CAM]** 24 mm, low at a running man's hip among the soldiers, moving forward with them at running pace, steady.
**[BLOCK]** Aethelgard's soldiers run past and ahead of the lens across the wet black glass, shields, spears and rifles; men dark at the frame edges, cut by them. Far ahead, the city climbs the mountain in fire to the Crown, the broken gate towers at its foot.
**[ACT]** 0.0–2.0 s: the charge, hundreds running, the moon's sheen streaking on the glass under them. 2.0–4.0 s: a glowing arc of molten glass curves down out of the dark ahead and bursts on the plain to the left in a fountain of sparks; men duck and run on, shields up. 4.0–6.0 s: a volley flashes along the ranks behind, smoke rolling forward past the lens; another arc lands closer; a man falls and the line runs past him.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Boots on glass, breath, gear; the arcs' hiss and burst; the volley.
**[STATE OUT]** The charge running on toward the gate.

### SHOT 2 — THE GATE
**[TIME]** 6.0–10.0 s
**[CAM]** Hard cut. 35 mm, eye height on the plain before the fallen gate, horizon low, locked.
**[BLOCK]** The two broken gate towers left and right of centre, black against the burning terraces above; out of the breach between them, toward camera, the army of Solforiz.
**[ACT]** The pressure-guard pours out of the gate in a flood: plated hoods and dark glass eyes, green sashes, long narrow green banners streaming on tall poles above them, black-glass spears lowered. Flame lances spurt short jets of fire in the front rank; rifles flash among them. They run straight at the lens.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The roar of thousands; flame lances; rifles.
**[STATE OUT]** Solforiz's front rank filling the frame.

### SHOT 3 — THE CLASH
**[TIME]** 10.0–17.0 s
**[CAM]** Hard cut. High above the plain, looking steeply down as @Image 6, 35 mm, drifting slowly forward and down toward the point where the fronts meet.
**[BLOCK]** As @Image 6: Aethelgard's dense blocks at the lower left and along the bottom, its heavy guns at the lower-left corner; Solforiz pouring from the gate at the upper right under green banners; the lane of wet black glass between them, narrowing; the gate and the first terrace burning at the top.
**[ACT]** 10.0–12.5 s: both armies run at each other; volleys ripple along Aethelgard's rear ranks in flashes and smoke; the heavy guns fire; molten arcs fall over Aethelgard's blocks and burst into rains of sparks. 12.5–14.0 s: the fronts meet along the whole lane, shields crashing; the front ranks buckle and break into each other in a wave down the line; flame lances spurt at the meeting. 14.0–17.0 s: the melee spreads back through the ranks; fires catch on the glass; smoke drifts across.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** The crash of the meeting; the roar of the melee.
**[STATE OUT]** Two armies locked along one broken front.

### SHOT 4 — THE GUNS TURN
**[TIME]** 17.0–21.0 s
**[CAM]** Hard cut. 35 mm, eye height beside Aethelgard's gun line at the edge of the plain, locked; one gun's riveted carriage dark and close at the left edge of frame.
**[BLOCK]** A line of heavy guns receding to the right, their crews in greatcoats small beside them; beyond, across the plain, the city climbing the mountain to the Crown, high under the moon.
**[ACT]** The crews heave on the trails; the long barrels turn away from the gate and lift toward the Crown on the summit. The nearest gun fires: a great flash and a bank of smoke rolling across the frame.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Iron grinding; the guns' thunder.
**[STATE OUT]** The guns laid on the Crown, smoke drifting.

### SHOT 5 — THE LAST SALVO (HAND FRAME)
**[TIME]** 21.0–28.0 s
**[CAM]** Hard cut. 40 mm, the lens 1.0 m behind the back of Cael's raised right hand, at the hand's height, level and square to it; deep focus; locked. Only his hand and bandaged forearm, entering from the bottom of frame.
**[BLOCK]** He stands on the outwork. His open right hand centred, fingers up, thumb to frame LEFT, 65 percent of frame height. Beyond, sharp, across the plain: the city climbing in fire and haze to the Crown at the top of frame, above and between his fingertips. Every shutter in the ring is shut but the last, stalled halfway across its opening.
**[ACT]** 21.0–23.5 s: the shutter hangs dead still; the air at its edge warps like heat; nothing glows. His fingers shake; the linen darkens. Gun flashes light the plain below. 23.5 s: the salvo goes in through the opening: fire blooms inside the Crown and out through the gap, embers rising. 25.5 s: his hand comes down and drops out of the bottom of frame; at once the shutter drops shut with its full weight; fire pushes out round its edges. 25.5–28.0 s: the Crown burning, far up.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** His breath, close; a low hum while he holds, cut dead as the hand falls; the slam and the hit, far.
**[STATE OUT]** The shutter shut, fire round it; the hand gone.

### SHOT 6 — THE BURNING CITY
**[TIME]** 28.0–33.0 s
**[CAM]** Hard cut. 35 mm, standing eye height, over Cael's right shoulder on the outwork, locked. His dark shoulder, high collar and the back of his head fill the left third, soft; the city sharp beyond.
**[BLOCK]** Across the plain the whole capital climbs tier on tier to the Crown at the top of frame, haze in layers, each paler; the long green banners down the terrace walls; on the plain below, the fighting small and far.
**[ACT]** Fire burns on every terrace; the flare stacks inside the Crown burst; the green banners burn from the bottom up, burning pieces falling. Cael does not move. Only smoke, fire and embers move.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Fire roaring far off; wind.
**[STATE OUT]** The city burning to its summit; Cael still.

### SHOT 7 — THE LAST OF THEM
**[TIME]** 33.0–38.0 s
**[CAM]** Hard cut. Wide, 35 mm, eye level in the forecourt toward the foot of the great stair, locked.
**[BLOCK]** As @Image 8: the stair climbs from lower centre into the burning city; the arch at frame right, its lantern's pale amber flame, the green flag bound beside it; the wrecked heavy guns dark on the wet paving. Liora on the lower flight behind the last civilians, the boy holding her coat.
**[ACT]** Ash falls. Liora drives the last civilians down the stair, one arm sweeping them on, her green sash across her coat. 35.5 s: they reach the arch and pass under it. 36.5–38.0 s: she stops at the arch and looks back up at the burning terraces, the boy against her.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** Feet on stone; falling ash; fire far off.
**[STATE OUT]** Liora at the arch, looking up.

### SHOT 8 — THE FALL
**[TIME]** 38.0–45.0 s
**[CAM]** Hard cut. Extreme wide, 24 mm, standing eye height on the plain, horizon low, locked.
**[BLOCK]** In the foreground, small, the two armies still fighting on the black glass; beyond, the gate and the city climbing to the Crown on its great retaining wall, haze in layers, the moon above.
**[ACT]** 38.0–40.0 s: the burning ring of the Crown leans outward off the summit. 40.0–42.0 s: it falls across the great retaining wall; the wall cracks and gives where it strikes. 42.0–45.0 s: terrace after terrace below settles and slides in fire and dust, the green banners going down with it; fire blooms inside the dust; embers rise in sheets; a wall of dust starts rolling down the mountain toward the plain. The fighting goes on, small, at its foot.
**[DIALOGUE] / V.O.** (no dialogue)
**[SFX]** A long, deep collapse: stone and iron grinding and breaking.
**[STATE OUT]** The upper city gone into fire and dust; the armies still fighting below.

---

## PERFORMANCE ARC

THE ARMIES: running → meeting → locked in the melee, fighting on while the city falls.
CAEL: holding the shutter, shaking → lets it go → stands still and watches what he ordered, and does not look away. Never triumphant: the horror held under a body that does not move.
LIORA: driving the last of them, fast and hard → looks back at the burning city. THE BOY: holds her coat.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

Fire is beautiful in the dark and falls on men. The hand that held the shutter open lets go, and the city dies. The city's green burns and goes down with it; one green sash is left standing at the arch. Each spectacle is followed by a small human frame.

---

## PHYSICS LOCKS

The armies are crowds of separate men with real weight, never a liquid or a texture; no men merging or appearing. The molten arcs are heavy glass on slow curves, bursting into falling sparks where they land, never beams. Gunfire is flash and smoke at the gun; nothing glows in flight but the molten arcs. The held shutter stops dead halfway: no wobble, drift or rise; nothing glows; only the air at its edge warps. When the hand comes down, the shutter drops at once with its full weight. Fire blooms inside dust and smoke as many flames, never one round fireball. The fall has a visible cause: the ring strikes the retaining wall and the wall gives there; the terraces settle and slide in sequence, heavy and slow at that scale. Banners burn upward and fall in burning pieces.

---

## AUDIO LOCKS

No speech, no lip movement, no music, no singing, no choir. Effects with a visible source only; no whoosh or magic sound for the hold, only the hum.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Faces, coats, plates and Cael's RIGHT-forearm bandage as the pictures in every shot; Solforiz's hoods and green sashes; Liora's green sash; the lantern amber; night, the moon and fire in every shot.

**[NEGATIVE]**
- No airships or aircraft; no lasers, beams or glowing streaks of gunfire; no modern firearms or machine guns; no crown on Cael; no triumph, raised fist or smile; no looks into the lens; no green but Solforiz's sashes, banners and flag: no green light, glass, fire or sky; no glowing hand or magic effects; no single round fireball; no red cloth; no daylight, no sun; no extra fingers.

---

## GENERATION PRIORITY ORDER

1. Eight shots, hard cuts, at these times
2. The armies as separate men with weight, meeting in shot 3
3. The hold in shot 5: the shutter dead still, nothing glowing; it drops when the hand comes down
4. The hand frame: right hand, back to camera, fingers up, thumb to frame left, 65 percent of frame height, deep focus
5. Identity: Cael's face and bandage, Liora's green sash, Solforiz's hoods
6. Green only on Solforiz; the lantern amber; fire the only warm light
7. The fall's cause: the ring across the retaining wall
8. Effects only: no voices, no music

---

## FINAL STATE

Awe turning to shame: the war was beautiful in the dark, and the man who ordered its last salvo could not look away as the city fell.

Use hard cuts only between shots, no morphing or dissolves. Keep every character identical in every shot. No subtitles, on-screen text, letters, symbols, logos or watermarks anywhere.
```

## What to look for when it comes back

- **The war (shots 1–3):**
  - Men running and fighting with weight, never melting.
  - The fronts meet in shot 3.
  - The arcs read as molten glass and the gunfire as flash and smoke, never beams.
- **The gate (shot 2):** Solforiz's hoods, green sashes and banners; flame lances.
- **The guns (shot 4):** they turn and lift toward the Crown.
- **The hold (shot 5):**
  - The shutter is dead still, and nothing glows.
  - It drops when the hand comes down.
  - His right hand, back to camera, fingers up, thumb to frame left, five fingers.
  - The Crown is sharp beyond.
- **Cael (shot 6):** still, over his shoulder, the greatcoat and plates, no cloak, no crown.
- **Liora (shot 7):** her green sash, the boy, the arch with its amber lantern and bound flag.
- **The fall (shot 8):** the ring strikes the retaining wall before the terraces go; the fighting goes on small below.
- **Sound:** effects only, with no voices and no music.
- **Throughout:** no text, no ships, no daylight; green only on Solforiz.

## Take log

- t1:
