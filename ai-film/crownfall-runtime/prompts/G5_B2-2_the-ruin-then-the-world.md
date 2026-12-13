# Crownfall: King of Kings · RUN:TIME · G5 · B2-2 · The ruined kingdom, then the world · film 0:50–1:00 (generate 10 s)

The author's change to the story, generated on its own: "it will show the ruin kingdom then it will show the view of the planet with the arrival of the ship on the surface of the planet", with the author's third video as its reference ("the inverted video ... in duration 00:02...00:06").

Built by `tools/build_shot_prompts.py`; edit the script, not this file.

Readings of mine, for the author to overrule:
- **"Inverted" is read as turned upright.** The clip lies on its side in the vertical video; turned a quarter turn, the mountain and the planet are the right way up. It is not played backwards.
- **"00:02–00:06" is used as 3.05–6.0 s.** The second before that is a title card with words on it, and a different shot; it is left out.
- **Two shots, one hard cut at 4.0 s:** the ruin for 4 s, the world from orbit for 6 s.
- **The ships are this film's ships** (the stepped dark hull ringed in silver), not the craft in the video. The leading ships sink toward the surface with small sparks of heat at their keels; one is far ahead.
- The video is another artist's work. The prompt takes its camera and motion only; the copy given to the model stays out of the repository and off the page.

## References, in this order (3)

1. VIDEO: 3.05–6.0 s of the author's third upload, turned upright (upload f1e6b463-e05b-4f34-9491-9d205599b386; the maker's handle blurred out): camera and motion only
2. THE CITY BEFORE IT FELL, R05 at dawn (job 495e8c9c-a08d-475d-a1d3-f3c83be7ebc1): geometry only, to show what stood where the ruin is
3. THE FIRST SHIP, R07 cropped to the ship alone (`out/refs/crop/R07_ship_only.jpg`, upload 17d5e7c0-b2ff-4da1-ba32-86b3d0820487): the ships' design only

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the video as `video_references` and the 2 pictures as `image_references`, in this order.
- **Format:** 10 s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.
- **Cost:** quoted by Higgsfield on 12 December 2026 at 22:20 UTC with this exact prompt and these references: 20 credits at 720p (`quote:3b5quIGqyayOMXCoYMjQew`). 480p was not quoted; it has been half.
- **Sound:** `generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** 8,194 characters (the limit set for this cut is 15,000).
- **In the edit:** Film 0:50–1:00, whole, between the first and second shots of G6.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B2-2 · THE RUINED KINGDOM, THEN THE WORLD

References: camera and motion only: @Video 1 — A PUSH TOWARD A VAST SHAPE, THEN A WORLD FROM ORBIT · geometry only: @Image 1 — THE CITY BEFORE IT FELL · design only: @Image 2 — A SHIP OF THE FLEET

Reference-to-video · 10 s · 2 shots, one hard cut at 4.0 s · 2.35:1

---

## SCENE INTENT

Dawn after the fall of the Crown. First, what the war has left: the ruined kingdom, still smoking. Then the whole world seen from above it, and what is arriving: a fleet beyond counting, coming out of the dark and down toward the surface. The victory is one morning old and already small.

---

## GLOBAL LOCKS

**Character identity** — No person is seen close. THE FLEET: every ship as @Image 2 in design: a colossal hull like a stepped temple turned upside down, dark weathered stone, ringed by three hoops of polished silver, a round clear lens in its keel; among them, fewer, long silver hulls ringed with hoops.
**Wardrobe override** — None. The few soldiers in shot 1 are small dark figures seen from behind, in smooth, faceless black helmets shaped like the heads of ancient statues.

**Location / environment continuity** — @Video 1 gives the camera and the motion only: in its first part, a slow push forward past dark shapes close to the lens toward one vast shape beyond; in its second, a slow drift high above a world's lit edge while a craft falls toward the surface. Take nothing else from it: not its trees, snow, mountain or buildings, its station or craft, its light, colour or grade, and no text or mark in it. @Video 1 runs 3 s and this sequence runs 10 s: each of its two moves is carried on, slower, for the time stated. @Image 1 gives the city's geometry only, as it stood before it fell: never its framing, its light or its whole summit. @Image 2 gives a ship's design only, never its place. THE RUIN: the mountain of stepped sandstone terraces of @Image 1, broken: the summit gone, the great dark ring fallen, the upper terraces slid away into rubble, smoke rising where the Crown stood, torn green banners; the plain before it strewn with broken stone and the dead. THE WORLD, from orbit: a pale, dust-coloured world of plains and bare mountains under thin cloud, with one thread of smoke where the kingdom was.

**Props and temporal state** — Dawn: the first sun at the world's edge. Nothing on the ships glows but small sparks of heat at the keels of those entering the air.

---

## MOVIE COLOR

Dawn after fire: a muted blue-grey sky #829498; sandstone #B6A58A in stone and dust; obsidian black #171713 in the ships' undersides and in space; earth brown #68513D in the land; Solforiz's muted sacred green #2A7A50 only on the torn banners of the ruin. No red in these shots. From orbit the world's edge is a thin line of pale blue-grey light; space is black, with few stars.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — a still wide after battle: grief, not spectacle; then a cut to the scale of a world: a fleet seen from afar, arriving. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · the two camera moves of @Video 1, slow and composed; no shake. A low sun rakes the ruin from the side; the same sun, small and white, stands at the world's edge.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

No music. Wind over the ruin and stone settling far off; then, at the cut, near silence and one vast low hum growing as the fleet comes: no engines.

---

## FIRST-FRAME ANCHOR

Dawn. Past dark, broken shapes close to the lens (a leaning banner pole, the helmets of a few soldiers standing with their backs to us), the ruined city fills the middle of the frame under smoke and low cloud, its summit gone.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE RUINED KINGDOM
**[TIME]** 0.0–4.0 s
**[CAM]** The first move of @Video 1: low, 35 mm, a slow push forward past dark foreground shapes toward the ruin; steady.
**[BLOCK]** Close to the lens at left and right, dark and soft: a leaning pole with a torn green banner, broken stone, the helmets and shoulders of a few of Aethelgard's soldiers standing with their backs to us. Beyond them, vast, the ruin: broken terraces, the summit gone, smoke climbing into low cloud; the low sun raking it from the left. No ship in the sky.
**[ACT]** Nothing moves but the smoke, the torn banner and the camera.
**[DIALOGUE] / V.O.** none
**[SFX]** Wind; stone settling far off.
**[STATE OUT]** The ruin, vast and silent.

### SHOT 2 — THE WORLD, AND WHAT COMES
**[TIME]** 4.0–10.0 s
**[CAM]** The second move of @Video 1: from orbit, 50 mm, a slow drift; the curved edge of the world low across the frame, the small white sun at the right.
**[BLOCK]** The world's lit edge curving across the lower frame, dawn along it, night still on most of its face; one thread of smoke at the dawn line where the kingdom was. In the foreground, vast, one ship of the fleet seen from behind and above; beyond it, rank beyond rank into the distance, hundreds more, small and pale, all pointed at the world.
**[ACT]** 4.0–7.0 s: the fleet slides toward the world, slowly, all together. 7.0–10.0 s: far ahead, the leading ships tip down and sink toward the surface along the dawn line, small sparks of heat at their keels as they enter the air; one ship far ahead of all the rest, already low over the thread of smoke.
**[DIALOGUE] / V.O.** none
**[SFX]** Near silence; a vast low hum growing.
**[STATE OUT]** The fleet coming down on the world.

---

## PERFORMANCE ARC

From stillness and grief to scale and dread: the ruin holds; the world turns; the fleet arrives.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

What one king destroyed in a night is a thread of smoke on a world; what answers it fills the sky above that world.

---

## PHYSICS LOCKS

The ships are as heavy as mountains and move slowly; no engines, no lights, no beams: only small sparks of heat at the keels of those entering the air. Far ships are small, pale and soft with distance. The world is a real sphere seen from orbit: a thin band of air at its edge, cloud and land below; no borders, no city lights. Smoke rises slowly.

---

## AUDIO LOCKS

No speech, no words, no music.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Dawn in both shots.
- One hard cut at 4.0 s; the two camera moves of @Video 1.
- The ruin's summit gone; no whole Crown.

**[NEGATIVE]**
- Nothing of @Video 1's picture: only its camera and motion: no trees, no snow, no wheel-shaped station.
- No copy of @Image 1's framing or light; no ship over the ruin in shot 1.
- No violet, no coloured beam, no lasers, no engines or lights on the ships, no city lights on the world.
- No camera shake, no slow motion, no text or logos, no music, no words.
- No morphing.

---

## GENERATION PRIORITY ORDER

1. Two shots with one hard cut at 4.0 s.
2. The two camera moves of @Video 1.
3. Scale: the ruin vast; the world vast; the fleet beyond counting, arriving.
4. The ships' design.
5. Colour and light: dawn.
6. Sound.

---

## FINAL STATE

Grief, then vertigo: the kingdom is a thread of smoke, and the sky above the world is full.
```

## What to look for when it comes back

- **Shot 1 (0–4 s), the ruined kingdom:** a slow push past a torn green banner and soldiers' helmets toward the ruin of the city, the Crown gone. Dawn. No ship in the sky.
- **Hard cut at 4.0 s.**
- **Shot 2 (4–10 s), the world:** the planet's lit edge from orbit; one vast ship in the foreground, hundreds beyond in order; from 7 s the leading ships sink toward the surface.
- **The ships as their still:** the stepped dark hull, the silver hoops. No engines' glow, no lights, no lasers.
- **Nothing else from the video:** no handle, mark or text, none of its craft or colour.
- **Sound:** effects only; no voices, no music.

## Take log

- t1 (job 870de082, 10.04 s, 20 credits): **passes.** Two shots, cut at 4.04 s. The ruin at dawn past the helmets of Aethelgard's men, who clear the frame as the camera pushes in: the summit broken, rubble on the great stair, green banners, smoke. Then the world from orbit: the first ship close, hundreds more going down toward the surface, engines burning, a column of smoke rising from the world below. Both are its own pictures; from the reference it took the push past a foreground and the curve of the world with the sun at the right. In the cut as it is.
- The author's verdict (13 December): "50s to 1:00 is nothing like the reference I gave you". A retake that follows the reference shot for shot is package G5R.
