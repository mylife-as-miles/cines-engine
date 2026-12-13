# Crownfall: King of Kings · RUN:TIME · G2 · B1-2 · The war from above · film 0:05–0:11 (generate 6 s)

The war seen from above, generated on its own with the author's video of two armies closing as its reference for the camera and for how the masses move and collide ("use that video I sent of people clashing ... for the camera angle and collusion simulation with its first 3sec ... extend to match our duration ... Don't forget the explosions").

Built by `tools/build_shot_prompts.py`; edit the script, not this file.

Readings of mine, for the author to overrule:
- **"Extend to match our duration"** is read as one 6 s generation: the camera of the 3 s reference carries on along the same path, and the fronts, which only close in the video, meet and break here. The other reading is the model's own extend mode on a 3 s take, which costs a second generation.
- **The bible's rules hold against the video:** night, the two armies of this film, arcs of molten glass and shell bursts for the explosions, no tracer streaks.
- The video is another artist's work. The prompt takes its camera and motion only; the copy given to the model stays out of the repository and off the page.

## References, in this order (3)

1. VIDEO: the first 3.0 s of the author's upload of two armies closing (upload 45d4dd51-843a-49c5-9a6b-9fdfba1076a3; 1280×720, no sound, no mark on it): camera and motion only
2. THE MEN OF AETHELGARD, the night grade of R04 cropped to the captain and the standard-bearer (upload dd5a645c-94a4-4391-87b5-0292c547a68c): armour and robes only
3. THE SOLDIERS OF SOLFORIZ, the night grade of R10 (upload fafdca85-7805-4ce7-bc04-9cf9f293b830): costume and weapons only

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the video as `video_references` and the 2 pictures as `image_references`, in this order.
- **Format:** 6 s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.
- **Cost:** quoted by Higgsfield on 12 December 2026 at 22:20 UTC with this exact prompt and these references: 12 credits at 720p (`quote:0pUO58sBU3ddwU9gB_cxAA`). 480p was not quoted; it has been half.
- **Sound:** `generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** 7,693 characters (the limit set for this cut is 15,000).
- **In the edit:** Film 0:05–0:11, whole.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B1-2 · THE WAR FROM ABOVE

References: camera and motion only: @Video 1 — TWO ARMIES CLOSING ACROSS A LANE · armour and robes only: @Image 1 — THE MEN OF AETHELGARD · costume and weapons only: @Image 2 — THE SOLDIERS OF SOLFORIZ

Reference-to-video · 6 s · one shot, no cut · 2.35:1

---

## SCENE INTENT

The last assault, witnessed from above. Two armies of thousands run at each other across a lane of open ground and collide under bombardment; in six seconds the order of both is gone.

---

## GLOBAL LOCKS

**Character identity** — THE ARMY OF AETHELGARD: the seamless black stone-like shell over a straight earth-brown robe, as @Image 1. THE ARMY OF SOLFORIZ exactly as @Image 2: hoods, pale ceramic masks with one slit, sandstone robes, a long deep-green stole on every man; spears, curved blades, cloth-wrapped rifles, flame lances; long narrow deep-green banners on tall poles.
**Wardrobe override** — @Image 1 shows two bare-headed officers. Every soldier of the line wears their armour and robe with a smooth, faceless black helmet shaped like the head of an ancient statue, with no crest, brim or visor, and carries a long, seamless rifle of black metal with a blade beneath the muzzle.

**Location / environment continuity** — @Video 1 gives the camera and the motion only: the height and angle of the view, the camera's path and speed, the lane of open ground on the diagonal between two masses of men, and the way the two masses surge toward each other and close it. Take nothing else from it: not its figures, their kit or weapons, its machines, its ground, weather, light, colour or grade, and no text or mark in it. @Video 1 runs 3 s and this shot runs 6 s: the camera carries on along the same path at the same speed, and the fronts, which only close in the video, meet and break here. The pictures give armour, robes and weapons only: never their poses, framing, backgrounds or light. THE PLAIN: a vast flat of pale dust at night. On the left of the lane, Aethelgard: black blocks in ranks. On the right, Solforiz: a looser tide under green banners. Behind Aethelgard's blocks, at the lower-left corner, THE HEAVY GUNS: long, plain, seamless black barrels on low carriages with solid disc wheels.

**Props and temporal state** — Night. Both armies carry small torches. Aethelgard's banners stay bound in black: no red anywhere in this shot.

---

## MOVIE COLOR

A cold, desaturated, low-key night with warm fire: charcoal #101A20 in armour and deepest shadows; steel grey #35464D on moonlit dust; smoke blue #526B7D in haze and smoke; Solforiz's muted sacred green, #29483F in the dark and #2A7A50 in firelight, only on their stoles and banners; ember orange #F4B477 in fire alone: torches, the arcs, muzzle flashes in white smoke, bursts, embers. No red in this shot. Fire is the brightest thing in frame, never saturated; it lights the smoke and men near it.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — formations as mathematical patterns, then order destroyed by bombardment. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · the camera of @Video 1, composed and steady while the world breaks; no shake. Cold moonlight from a thin crescent moon; haze thickens with distance.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

Effects only: the roar of two armies running; a volley; the heavy guns; the hiss of the arcs and their bursts; the crash of the fronts meeting, like surf.

---

## FIRST-FRAME ANCHOR

From high above at night, at the angle of @Video 1: a lane of pale open dust on the diagonal between two dark masses of thousands of men, torches glinting in both, both already moving toward it.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE WAR FROM ABOVE
**[TIME]** 0.0–6.0 s
**[CAM]** The camera of @Video 1: a high oblique aerial looking steeply down, drifting slowly forward and down along the lane; carried on at the same speed to the end of the shot.
**[BLOCK]** The lane on the diagonal through the frame; Aethelgard's black blocks on its left, Solforiz's tide under green banners on its right; smoke drifting low.
**[ACT]** 0.0–3.0 s: as in @Video 1, both armies surge into the lane from both sides at a run; a volley ripples along the black front in flash and white smoke; arcs of molten glass climb from the green side. 3.0–4.0 s: the fronts meet along the whole lane at once; the front ranks buckle and a wave runs down the line. 4.0–6.0 s: the arcs fall and burst among the ranks, some small, one very large, at uneven moments; the heavy guns' shells burst deep in the green tide; men are thrown down; the blocks break into irregular knots; smoke spreads unevenly.
**[DIALOGUE] / V.O.** none
**[SFX]** The roar; the volley; the guns; the arcs' hiss and burst; the crash.
**[STATE OUT]** One broken line under smoke; the order gone.

---

## PERFORMANCE ARC

Two disciplined bodies of men become one chaos: the run → the impact → the breaking.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The top view is an emperor's power: men as a pattern, and the pattern destroyed.

---

## PHYSICS LOCKS

Crowds are separate men with real weight, never a liquid or a texture; no men merging or appearing. The arcs are heavy molten glass on slow ballistic curves, with no smoke trail, bursting into falling sparks: never beams or rockets. Gunfire is muzzle flash and white smoke at the gun; nothing glows in flight. Explosions differ in size and timing; smoke rises in columns and low uneven banks, never round puffs.

---

## AUDIO LOCKS

No speech, no words, no music, no choir.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Night; fire the only warm light.
- One unbroken shot; the camera of @Video 1 throughout.
- Green only on Solforiz; no red.

**[NEGATIVE]**
- Nothing of @Video 1's picture: only its camera and motion.
- No copy of any picture's pose, framing, background or light.
- No daylight, no ships, no red, no violet, no lasers, no tracer streaks.
- No knights, no horses, no crested, brimmed or visored helmets, no rivets, no steampunk.
- No camera shake, no cut, no slow motion, no text or logos, no speech, no music.
- No morphing.

---

## GENERATION PRIORITY ORDER

1. The camera and the surge of @Video 1, carried on to six seconds.
2. Two armies that truly meet: the impact and the breaking.
3. Explosions and arcs, uneven in size and timing; uneven smoke.
4. Crowds as separate men; each army's costume.
5. Colour: cold night, ember fire; green only on Solforiz.
6. Sound: effects only.

---

## FINAL STATE

Awe and horror at once: from this height the dying looks like a pattern coming apart.
```

## What to look for when it comes back

- **The camera of the video:** a high, steep, oblique aerial drifting forward over the lane. One shot, no cut.
- **0–3 s:** the two masses surge; a volley; arcs climb. **3–4 s:** the fronts meet along the lane. **4–6 s:** arcs fall and burst, the heavy guns' shells burst, the blocks break into knots of men.
- **Separate men with weight,** never a liquid or a texture.
- **Nothing else from the video:** no medieval kit, no daylight, none of its ground or colour.
- **Colour:** green only on Solforiz's banners; no red in this shot. No text anywhere.
- **Sound:** effects only.

## Take log

- t1 (job 6c4ad5d9, 6.04 s, 12 credits): **passes.** One continuous shot. For about 2.5 s it follows the clash video's high oblique view of a lane between two masses, as its own picture; the lane closes at about 2.2 to 2.8 s with a volley of flash and white smoke; the camera sinks; green banners; a crescent moon. Short of the prompt: the arcs have smoke trails and the bursts are round fireballs. The video reference gave camera and motion and nothing of its picture. In the cut as it is.
