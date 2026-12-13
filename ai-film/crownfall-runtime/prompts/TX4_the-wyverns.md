# Crownfall: King of Kings · RUN:TIME · TX4 · The wyverns attack the Crown (v12, 0:20.92 to 0:27.63)

A video edit of take G4's frames 144 to 311 (the raised hand, the guns firing, the arcs and the burst on the Crown): the seven ships painted in for v9 to v11 are gone, and wyverns fly around the city and attack it instead.

**The author's words (13 December, about 10:00 UTC):** "remove that sheep [ships] and you give it back to my account [the original take] ... for you to have wyvern flying around and attacking the kingdom"; asked how, they chose "With a design: a wyvern still first (2.5 credits), then the edit"; then "In the meanwhile, you do that other hand raising part edit. Let me see the results", and on the result: "Yes this is it". Each paid step was shown and approved first.

| Step | Model and settings | Inputs | Job | Credits |
| --- | --- | --- | --- | --- |
| The wyvern design still | Seedream 5.0 Pro (`seedream_v5_pro`), 21:9, 2K | none | 042096b3-ab05-498a-9976-cb4004c2d16d | 2.5 |
| The edit | Seedance 2.5 (`seedance_2_5`), mode `video_edit`, 480p, sound on | G4 frames 144 to 311 with their sound (7.0 s, uploaded as media 32006d90-a18a-4af1-ac14-542efee1454a) as `video_references`; the wyvern still as `image_references` | f53a4b5a-1b00-49b9-a211-1210cae5f329 | 25 quoted |

What came back: 1000×428, 24 fps, 161 frames (6.71 s, not 7.0). The hand is unchanged; small wyverns cross the moon and the city during the raise, one passes the guns, and from about 4.4 s the model moved in closer on the city's terraces and drum, wyverns circling and the burst on the summit. Its own shot changes fall at its frames 58, 101 and 117. Its last frames show the same view of the city as the next shot (Cael's back before the burning Crown), so the join plays as a match cut.

How it is used (free, local): `G4_t1_wyv.mp4` is G4 frames 0 to 143, the edit scaled to 1472×630 (Lanczos) and cropped to 1470×630, then G4 from frame 312 on; the sound is spliced the same way, the edit's own in the middle. 714 frames; checked against G4 on both sides of the splice (mean absolute difference 0.5 to 1.0). Everything after it in the cut is 7 frames earlier than in v11 until the fleet coming down (TX3), which is 7 frames longer to make up for it.

## The wyvern still prompt

```text
Photorealistic film-production creature reference for a dark medieval war epic: a wyvern in flight, three-quarter view from below, wings fully spread, on a plain mid-grey studio background. A wyvern has two legs and two leathery wings and no front legs; the wings are its arms. A long, lean body the size of a horse, a long whip-like tail ending in a barbed spade, a narrow armoured head with a row of backswept horns and long teeth, its jaws open in a cry. Hide of dark charcoal-grey scales with a dull bronze sheen on the belly; the wing membranes are thin, dark brown, torn at the edges and translucent where light passes through. Old scars across the flank. Soft, even studio light from above; realistic anatomy, weight, and muscle and bone under the skin. No rider, no saddle, no fire, no text, no border.
```

## The edit prompt, as sent

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B1-4 · THE WYVERNS ATTACK THE CROWN

References: the shot to edit: @Video 1 — THE RAISED HAND, THE GUNS, THE ARCS AND THE BURST · the creature: @Image 1 — THE WYVERN

Video edit of @Video 1 · 7 s · its 3 shots and 2 cuts, unchanged · 2.35:1

---

## SCENE INTENT

Night, the siege of the Crown. Cael raises his hand, the guns fire, their shells arc onto the city and burst on its summit. With them, wyverns attack the kingdom: they circle the burning city, dive at its terraces and wheel away through the smoke, so the assault comes from the sky as well as the guns.

---

## GLOBAL LOCKS

**Character identity** — Every wyvern is the creature of @Image 1: two legs and two leathery wings and no front legs, a long lean body, a long whip-like tail ending in a barbed spade, a narrow armoured head with backswept horns, dark charcoal-grey scales, thin torn dark-brown wing membranes. All the wyverns are the same kind; they differ only in size with distance. No rider, no saddle.
**Wardrobe override** — None: keep everything in @Video 1 exactly as it is.

**Location / environment continuity** — Keep @Video 1 exactly: the man's raised, bandaged hand and his shoulder in the foreground, the line of guns and their crews, the burning stepped city on its hill, the crescent moon, the smoke, the shell trails, the burst, the camera's framing and movement and both cuts, frame for frame. Add only the wyverns, in the sky and around the city.

**Props and temporal state** — Night, lit by the moon and the city's fires: the wyverns are dark shapes edged with firelight from below, never brightly lit.

---

## MOVIE COLOR

Night siege: a deep blue-grey night sky; obsidian black #171713 in silhouettes and the wyverns; firelight amber on the city's terraces and on the wyverns' undersides; Solforiz's muted sacred green #2A7A50 on the city's banners. Keep @Video 1's own grade.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — creatures in a real night battle, seen at the distance of the city, as part of the siege and not a spectacle of their own. Grammar, never imitation.

**Camera package** — exactly @Video 1's: its lenses, framing, movement and cuts; nothing added to the camera.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

@Video 1's own sound — the guns, the shells, the burst — with the wyverns added: wingbeats passing overhead, far shrieks from around the city.

---

## FIRST-FRAME ANCHOR

@Video 1's first frame, unchanged, with two or three wyverns small in the sky above the burning city.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE RAISED HAND
**[TIME]** 0.0–2.0 s
**[CAM]** As @Video 1.
**[BLOCK]** The hand rises in the foreground as in @Video 1; beyond it, over the burning city, a few wyverns circle, small and dark against the smoke and the moonlit sky.
**[ACT]** The wyverns wheel around the city's summit; one dives toward the upper terraces.
**[DIALOGUE] / V.O.** none
**[SFX]** @Video 1's sound; distant shrieks.
**[STATE OUT]** The hand raised; the wyverns over the city.

### SHOT 2 — THE GUNS FIRE
**[TIME]** 2.0–3.2 s
**[CAM]** As @Video 1.
**[BLOCK]** The guns fire as in @Video 1; above them, wyverns cross the sky toward the city.
**[ACT]** A pair of wyverns sweeps low over the smoke toward the city.
**[DIALOGUE] / V.O.** none
**[SFX]** @Video 1's gunfire; wingbeats passing.
**[STATE OUT]** Shells and wyverns rising toward the city.

### SHOT 3 — THE ARCS AND THE BURST
**[TIME]** 3.2–7.0 s
**[CAM]** As @Video 1.
**[BLOCK]** The shell trails arc onto the city and burst on its summit as in @Video 1; wyverns circle the summit and dive at the terraces.
**[ACT]** Wyverns dive and tear at the terraces; as the shells burst on the summit, they wheel away through the smoke, silhouetted against the blast.
**[DIALOGUE] / V.O.** none
**[SFX]** @Video 1's burst; shrieks scattering.
**[STATE OUT]** The summit bursting, wyverns scattering around it.

---

## PERFORMANCE ARC

The siege gains a second front: the hand that commands the guns also commands the sky.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

Cael's war comes at the Crown from the ground and the air at once.

---

## PHYSICS LOCKS

The wyverns are heavy, large animals, each about the size of a horse: real wingbeats with weight, glides and banking turns, never hovering in place; they grow smaller with distance and are hidden by thick smoke; their shadows and silhouettes are lit by the fires below. No wyvern passes through the hand, a gun or a building.

---

## AUDIO LOCKS

No speech, no words, no music. Keep @Video 1's sound.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Everything in @Video 1 unchanged: the hand and its bandage, the man's shoulder, the guns and crews, the city, the moon, the smoke, the shells, the burst, the camera and the cuts.
- Every wyvern the creature of @Image 1.

**[NEGATIVE]**
- No change to the raised hand: five fingers, the same bandage.
- No ships, no airships, no dragons with four legs, no riders.
- No wyvern in front of the hand or close to the camera.
- No text or logos; no music; no morphing.

---

## FINAL STATE

The Crown has nowhere left to hide: fire from the guns, teeth from the sky.
```
