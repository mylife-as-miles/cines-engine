# Crownfall: King of Kings · RUN:TIME · G6 · Beat 2 · The fleet, at dawn · film 0:44–0:50 and 1:00–1:26.5 (generate 35 s)

The rest of Beat 2 in one take of seven shots, with the film's three spoken lines: they turn, the ward, his face, the shaking hand, the captain, the closed hand, the banners. It is Beat 2 as restaged to the author's notes on the previs, without the fleet shot (now G5) and with the later times moved 10 s earlier.

Built by `tools/build_shot_prompts.py`; edit the script, not this file.

Readings of mine, for the author to overrule:
- **The fleet does not come from the burning city** (the author's note on the previs). It has come down out of the dawn sky and stands far off along the open horizon, opposite the ruin. In the first shot both armies turn from the ruin and look up.
- **Only the first ship, far ahead of the rest, reaches the city,** for the ward over the arch. Without it there is no ward; that is the alternative.
- **The hand hangs at his side and shakes,** then closes into a fist. It is not raised (the author asked why it was raised).
- **The banners are Aethelgard's own,** raised to face the fleet (the author asked whose they were).
- **A 35 s take of seven shots with three spoken lines is untried.**

## References, in this order (7)

1. CAEL, R01 (job a0c3dca4-4c34-4c52-a364-d67c6a07fb47): face, build and costume only
2. THE CAPTAIN (left) AND THE STANDARD-BEARER (right), R04 cropped to the two of them (upload 3e5967f5-a18b-4831-811c-d9bd5f74459d): faces and costume only
3. LIORA, R02 (job 2985b8cd-170d-4a5f-87cf-42a64f1841aa): face, build and costume only
4. THE BOY, R03 (job 0bec4227-2d7f-40d8-91c6-f61f60fb0d7a): face and clothes only
5. THE SOLDIERS OF SOLFORIZ, R10 (job c5dc3ba2-17b6-4447-be7a-c58c79c2d7b2): costume only
6. THE ARCH AND THE GREAT STAIR at dawn, R06 (job 79f43fbe-3d01-4083-bd7b-7fc1783b63c8): spatial guide only
7. THE FIRST SHIP, R07 cropped to the ship alone (`out/refs/crop/R07_ship_only.jpg`, upload 17d5e7c0-b2ff-4da1-ba32-86b3d0820487): the ship's design only

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the 7 pictures as `image_references`, in this order.
- **Format:** 35 s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.
- **Cost:** quoted by Higgsfield on 12 December 2026 at 22:20 UTC with this exact prompt and these references: 70 credits at 720p (`quote:JjLl0zZ4gge37Y8XLblb3Q`). 480p was not quoted; it has been half.
- **Sound:** `generate_audio` on: three spoken lines and effects. No music.
- **Candidates:** one.
- **Prompt length:** 14,178 characters (the limit set for this cut is 15,000).
- **In the edit:** Film 0:44–0:50: the take's first 6 s. Film 1:00–1:26.5: the take from 6 s to 32.5 s. The song stops dead at take 22.0 s (film 1:16); the subtitle *Burn the sky!* goes under "Vael-bryna!".

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — BEAT 2 · THE FLEET, AT DAWN

References: faces, builds and costumes only: @Image 1 — CAEL · @Image 2 — THE CAPTAIN (left) AND THE STANDARD-BEARER (right) · @Image 3 — LIORA · @Image 4 — THE BOY · @Image 5 — THE SOLDIERS OF SOLFORIZ · spatial guide only: @Image 6 — THE ARCH AND THE GREAT STAIR · design only: @Image 7 — THE FIRST SHIP

Reference-to-video · 35 s · 7 shots, hard cuts · 2.35:1

---

## SCENE INTENT

Dawn after the fall of the Crown. The last fighting stops as both armies turn from the ruined city and look up: far across the open plain a fleet is coming down out of the dawn sky, along the whole horizon. Its first ship, far ahead, reaches the city and holds up a collapsing arch over the last civilians with a pillar of pale light. King Cael, who has just won, watches the fleet come, and the hand at his side shakes. His captain says what must be said; Cael closes the hand and orders the banners raised.

---

## GLOBAL LOCKS

**Character identity** — CAEL exactly as @Image 1 in face, build and costume: a king of about forty-five, tall and heavy; a long black robe under one seamless shell like carved black basalt; a blood-red mantle with a train many metres long; bare-headed, no crown. THE CAPTAIN exactly as the left figure of @Image 2: about fifty, a curved blade at his hip. THE STANDARD-BEARER exactly as the right figure of @Image 2: about eighteen, thin, holding a tall black pole with a banner bound in black. LIORA exactly as @Image 3: about twenty; sandstone robe, a long deep-green stole. THE BOY exactly as @Image 4: about five, a small respirator mask. THE SOLDIERS OF SOLFORIZ exactly as @Image 5: hoods, pale ceramic masks, deep-green stoles.
**Wardrobe override** — Every soldier of the line of Aethelgard wears the armour and robe of @Image 2 with a smooth, faceless black helmet shaped like the head of an ancient statue, with no crest, brim or visor, and carries a long, seamless rifle of black metal with a blade beneath the muzzle; no wood. The linen on Cael's right forearm is dark and wet from wrist to elbow, almost black.

**Location / environment continuity** — The pictures are guides, never frames. @Images 1–5 give faces, builds and costumes only: never their poses, framing, backgrounds or light. @Image 6 is a spatial guide only: take from it where things stand and the geometry; do not reproduce its exact positions, textures, light, colours or finish. @Image 7 gives the first ship's design only, never its place in the sky. No shot stands where @Image 6 stands. THE FIELD: a vast plain of pale dust before the ruined city, strewn with broken stone, fallen green banners, the dead. THE RUIN: a mountain of stepped sandstone terraces, its summit gone, smoke where the Crown stood. THE ARCH (geometry as @Image 6): at the foot of the great stair, one monolithic sandstone block with a round opening. THE FIRST SHIP (design as @Image 7): a colossal hull like a stepped temple turned upside down, dark weathered stone, ringed by three hoops of polished silver, a round clear lens in its keel. THE FLEET: far away across the open plain, on the side opposite the ruin: hundreds of ships come down out of the dawn sky and stand in ranks along the whole horizon, rank above rank, stepped stone hulls like the first ship and, fewer, long silver hulls ringed with hoops, small and pale in the haze, slowly coming toward the city. WHERE THINGS ARE: the army stands between them, the ruin behind it, the fleet far before it. Only the first ship, far ahead of the rest, reaches the city, in shot 2.

**Props and temporal state** — Aethelgard's banners stay bound in black until shot 7. The pillar of pale light stands at the arch from shot 2. Liora holds a round polished mirror.

---

## MOVIE COLOR

Dawn after fire: a muted blue-grey sky #829498; sandstone #B6A58A in stone and dust; obsidian black #171713 in armour and the ships' undersides; earth brown #68513D in robes; Solforiz's muted sacred green #2A7A50 only on their stoles and fallen banners; blood red #791E17 in Cael's mantle and, in shot 7, the opened banners. The pillar of light is pale and colourless, like sun through a temple roof, full of dust.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — a still wide after battle: grief, not spectacle; a fleet seen from afar, a wall of ships on the horizon; one trembling hand; red cloth opening as ritual. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · a composed camera: locked-off frames. A low sun just above the horizon, raking faces, stone and cloth from the side, long shadows. Shallow focus only in shots 3–6.

---

## VOICE DNA (immutable)

CAEL: a man of about forty-five; a low baritone made rough by smoke and dust; plain Common English with a faint northern hardness, no American vowels; quiet, never raised; every word placed, slower than his breathing; exhaustion held down under the words; his breath too hard between them.
THE CAPTAIN: a man of about fifty; a hard, clipped baritone; here low and hard, never shouted, each sentence cut short and falling at the end; no pardon in it.
THE STANDARD-BEARER: about eighteen; a thin, hoarse young tenor; "Vael-bryna!" torn out at full voice, cracking at the top.

---

## AUDIO DESIGN

No music. Battle dies as the men turn; then wind and a vast low hum as the fleet comes: no engines. Stone cracking; a deep soft tone as the light arrives; silence. Wind and one man's breath; two lines, close and dry; then heavy silk cracking open, and the cry, ragged.

---

## FIRST-FRAME ANCHOR

Dawn on the devastated field, wide and still: a low sun through smoke, long shadows; knots of exhausted men still fighting; the captain at the right; the ruin beyond.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THEY TURN
**[TIME]** 0.0–6.0 s
**[CAM]** Static wide, 40 mm, eye height, locked off, facing the ruin across the field.
**[BLOCK]** The field in depth: fallen men and green banners near us; knots of soldiers of both armies still fighting, slowly, in the middle distance; the captain at the right, blade in hand; the ruin beyond.
**[ACT]** 0.0–2.0 s: the fighting, tired and heavy. 2.0–4.5 s: a low hum rolls over the plain; blades stop; one by one, helmets and masked heads turn away from the ruin, toward us, and lift, looking up and far past the camera. 4.5–6.0 s: the captain lowers his blade and turns last, the low sun on his face.
**[DIALOGUE] / V.O.** none
**[SFX]** Battle dying to silence; wind; a low hum beginning.
**[STATE OUT]** Both armies still, their backs to the ruin, looking up and far past us.

### SHOT 2 — THE WARD
**[TIME]** 6.0–13.0 s
**[CAM]** In the forecourt of the ruin, low, 24 mm, locked off, looking up past the arch.
**[BLOCK]** The arch at the centre, as @Image 6 lays it out; beside it Liora, the boy against her, a few civilians crouched; above, open sky.
**[ACT]** 6.0–8.0 s: the first ship, alone, slides in high above, its shadow crossing the forecourt, its keel and round lens filling the top of the frame; the arch cracks through and blocks break from the wall above and begin to fall. Liora lifts the mirror into the low sun and flashes it at the keel four times: four hard glints. 9.5 s: the lens brightens and a pillar of pale, colourless light falls onto the arch. 10.5–13.0 s: the falling blocks slow and stop inside the light, above their heads.
**[DIALOGUE] / V.O.** none
**[SFX]** Stone cracking; a deep soft tone as the light arrives.
**[STATE OUT]** The stones held in the light; the civilians alive.

### SHOT 3 — HIS FACE
**[TIME]** 13.0–17.0 s
**[CAM]** Close-up, 85 mm, eye height, locked off.
**[BLOCK]** Cael's face fills the frame, the low sun raking it from the left: pores, dust, soot in every line.
**[ACT]** Nothing moves but his eyes: slowly along the horizon, from one end of the fleet to the other. The jaw is set. One slow breath.
**[DIALOGUE] / V.O.** none
**[SFX]** Wind; his breath.
**[STATE OUT]** His eyes fixed ahead.

### SHOT 4 — THE SHAKING HAND
**[TIME]** 17.0–22.0 s
**[CAM]** Extreme close-up at hip height from behind him, 100 mm, almost static; the hand sharp, the distance soft but readable.
**[BLOCK]** Only his right hand and bandaged forearm, hanging at his side, entering from the top edge at the right of centre; no head or shoulder in frame: the back of the hand to us, open, fingers down and apart; his black robe at the right edge. Beyond it, far across the plain: the fleet along the horizon.
**[ACT]** The fingers shiver, quick and small, several times a second, and he cannot stop it.
**[DIALOGUE] / V.O.** none
**[SFX]** Wind; his breath, held down.
**[STATE OUT]** The hand open at his side, still shaking.

### SHOT 5 — THE CAPTAIN
**[TIME]** 22.0–24.5 s
**[CAM]** Medium close, 50 mm, eye height, locked off, from in front of the two men.
**[BLOCK]** Cael's shoulder and the line of his jaw, soft, in the left third of the foreground; half a step behind him, sharp, at the right of centre, the captain facing us.
**[ACT]** The captain looks along the ranks, then at his king.
**[DIALOGUE] / V.O.** THE CAPTAIN, from 22.0 s, low and hard: "We started this. Let's end this."
**[SFX]** Wind only.
**[STATE OUT]** The captain's eyes on Cael.

### SHOT 6 — THE CLOSED HAND
**[TIME]** 24.5–26.5 s
**[CAM]** As shot 4, 100 mm, locked off.
**[BLOCK]** The back of his open, shaking hand at his side; the far fleet beyond.
**[ACT]** He closes the fingers into a fist at his side; the shaking stops; the fist holds steady.
**[DIALOGUE] / V.O.** CAEL, off-screen, at 25.0 s, quiet: "Raise the banners."
**[SFX]** Wind.
**[STATE OUT]** A closed, steady fist; the fleet beyond.

### SHOT 7 — THE BANNERS
**[TIME]** 26.5–35.0 s
**[CAM]** Wide, 35 mm, a little above head height, locked off, on the axis of a lane between the ranks, looking away from the ruin toward the fleet. Symmetric.
**[BLOCK]** Cael small at the centre, his back to us, facing the fleet, his red train toward us; on each side of the lane a row of Aethelgard's standard-bearers receding, each with a bound banner on a tall pole; the young standard-bearer nearest, at the right; beyond the end of the lane the open plain and, far off but nearer now, the fleet from edge to edge of the horizon. Nothing overhead.
**[ACT]** 26.5–27.3 s: the standard-bearer tears the black cord from his pole. 27.5 s: his banner falls open: an enormous sheet of blood-red silk, many times his height, flowing out over the ranks. 28.6–31.5 s: down both rows banner after banner opens in a wave away from us; voices take up the cry, but some men stand silent. Cael does not turn. 31.5–35.0 s: held: the red field moving in the wind, facing the fleet.
**[DIALOGUE] / V.O.** THE STANDARD-BEARER, at 27.8 s, full voice, cracking: "Vael-bryna!" Then SOLDIERS, from 28.6 s, ragged, not in unison: "Vael-bryna!"
**[SFX]** Cords torn; heavy silk cracking open; wind.
**[STATE OUT]** A field of Aethelgard's red banners facing the fleet; Cael still.

---

## PERFORMANCE ARC

CAEL: stillness with fear inside it → a hand at his side he cannot stop → the hand closed by will → three quiet words; he never turns.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The hand that ordered the last salvo now shakes: the emperor's burden. The wall of ships on the horizon is answered by a wall of banners; red opens for the first time.

---

## PHYSICS LOCKS

The ships are as heavy as mountains and move slowly; nothing on them glows but the first ship's lens. The pillar is light only: soft-edged, dusty, colourless; stones in it slow and hang, they do not rise. The hand's tremor is a quick, fine, involuntary shiver, never a slow sway or a wave; five fingers. Silk is heavy: it falls, fills and flows in the wind. Crowds are separate men.

---

## AUDIO LOCKS

Only the three lines as written, each by its speaker, at its time; lips in sync for the captain and the standard-bearer; Cael's line from off-screen. No other words, no narration, no music.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Dawn in all seven shots; a low raking sun.
- Every face and costume as its picture; red only on Aethelgard; green only on Solforiz.
- Hard cuts at 6, 13, 17, 22, 24.5 and 26.5 s.

**[NEGATIVE]**
- No copy of any picture's pose, framing, background or light.
- No night, no violet, no coloured beam, no lasers, no engines or lights on the ships.
- No ship above the army or the banners; no fleet over the ruin.
- No crested, brimmed or visored helmets, no wooden rifles, no rivets, no steampunk.
- No camera shake, no slow motion, no text or logos, no music, no added words.
- No morphing, no extra fingers, no second Cael.

---

## GENERATION PRIORITY ORDER

1. Seven separate shots at the stated times, dawn throughout.
2. The three lines, exact, from the right speakers at the right times.
3. Distance and scale: the fleet far off along the whole horizon; the banners against the men.
4. Cael's face, costume and hand.
5. The pillar of pale light and the stones held in it.
6. Colour and light.

---

## FINAL STATE

Dread answered by will: a tired man has closed his hand, and a field of red stands up to face a horizon full of ships.
```

## What to look for when it comes back

- **Seven shots, hard cuts** at about 6, 13, 17, 22, 24.5 and 26.5 s. Dawn in every one.
- **They turn (0–6 s):** the wrecked field; the fighting stops; both armies turn from the ruin and look up.
- **The ward (6–13 s):** the arch cracks; four glints of the mirror; a pale, colourless pillar of light; the stones stop above their heads; Liora's green stole; the boy.
- **His face (13–17 s):** Cael's own face; pores and dust; only the eyes move.
- **The shaking hand (17–22 s):** at his side, five fingers, the bandage near-black; the trembling small and real; the fleet far off beyond.
- **The captain (22–24.5 s):** the line exact, "We started this. Let's end this.", in sync, from 22.0 s.
- **The closed hand (24.5–26.5 s):** the fingers close; "Raise the banners." at 25.0 s, quiet.
- **The banners (26.5–35 s):** enormous blood-red silk opening down both rows; "Vael-bryna!" at 27.8 s from the standard-bearer, then from some of the men; Cael does not turn.
- **Colour:** red only on Aethelgard; green only on Solforiz; no violet.
- **Sound:** only the three lines; no music; no other words. No text anywhere.

## Take log

- t1 (job d8b94627, 35.04 s, 70 credits): **passes.** Seven shots, cuts at 6.04, 13.04, 17.04, 22.00, 24.54 and 26.54 s. They turn: the fighting stops and both armies face the camera. The ward: the first ship's keel over the arch, the mirror flashed, the pillar of pale light, the stones held in the air. His face. The hand at his side, bandaged, shaking, the fleet far off; then closed. The captain speaks in sync. The banners: bound in black, opened red down both rows; Cael does not turn. **The three lines are word for word** (two local speech models agree): "We started this." 22.2 to 22.95 s, "Let's end this." 23.6 to 24.15 s; "Raise the banners." 25.5 to 26.15 s; the standard-bearer's "Vael-bryna!" 31.7 to 32.65 s, about four seconds later than written; the army's roar 33.3 to 34.8 s, fists raised from 33.5 s. No music in the take. Short of the prompt: the fleet on the horizon is a row of small dark shapes that can read as a tree line; the pale soldiers wear face masks. Because the cry came late, the ending is trimmed at shot boundaries to hold the roar in picture (see the edit note in `design/CUT.md`).
- Free edit (13 December): from film 1:04 a light, far-off fleet in the sky of the shaking hand, the captain, the closed hand and the banners, on the author's "the sky supposed to be filled with the ships" and "go lighter and farther off". tools/g6_sky_fleet/, out/takes/G/G6_t1_ships.mp4, in cut v7.
