# Crownfall: King of Kings · RUN:TIME · G3 · B1-3 · Into the war · film 0:11–0:15 (generate 5 s)

The third shot, generated on its own with the first 5 s of the author's effects reel as its reference for camera and motion ("B1-3 the descent we will use RJT Vfx video ... the first 5sec").

Built by `tools/build_shot_prompts.py`; edit the script, not this file.

Readings of mine, for the author to overrule:
- **The shot is no longer a descent from the air.** The reference is at ground level: behind running soldiers, a swing up into fire overhead, then a low wide with a great burst and men running in silhouette. The shot follows it.
- **It is generated at 5 s and cut to its 4 s slot** in the edit (the last second, where the smoke closes, goes).
- **The great burst is one of Aethelgard's heavy guns struck by an arc.** The reference shows a craft exploding; there are no ships in Beat 1.
- **No tracer streaks or lasers** (the reference has them): arcs of molten glass overhead instead. No modern soldiers or kit.
- The video is another artist's work. The prompt takes its camera and motion only; the copy given to the model stays out of the repository and off the page.

## References, in this order (2)

1. VIDEO: the first 5.0 s of the author's upload of the effects reel (upload 1f8053e8-7f4d-4f20-b016-a0a7b1c1eafb; letterbox cropped, the maker's handle blurred out): camera, cuts and motion only
2. THE MEN OF AETHELGARD, the night grade of R04 cropped to the captain and the standard-bearer (upload dd5a645c-94a4-4391-87b5-0292c547a68c): armour and robes only

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the video as `video_references` and the 1 picture as `image_references`, in this order.
- **Format:** 5 s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.
- **Cost:** quoted by Higgsfield on 12 December 2026 at 22:20 UTC with this exact prompt and these references: 10 credits at 720p (`quote:3mmOPR3EiAa-kg81C0Iebg`). 480p was not quoted; it has been half.
- **Sound:** `generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** 7,216 characters (the limit set for this cut is 15,000).
- **In the edit:** Film 0:11–0:15: the take's first 4 s.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B1-3 · INTO THE WAR

References: camera and motion only: @Video 1 — RUNNING INTO FIRE · armour and robes only: @Image 1 — THE MEN OF AETHELGARD

Reference-to-video · 5 s · the camera and the cuts of @Video 1 · 2.35:1

---

## SCENE INTENT

From witnessing the war to being inside it. We are on the ground behind Aethelgard's soldiers as they run into the bombardment: smoke lit from inside, fire crossing overhead, then a heavy gun struck and bursting, and men running on in silhouette against the fire. This is what an emperor's order costs his people.

---

## GLOBAL LOCKS

**Character identity** — THE ARMY OF AETHELGARD: the seamless black stone-like shell over a straight earth-brown robe, as @Image 1.
**Wardrobe override** — @Image 1 shows two bare-headed officers. Every soldier of the line wears their armour and robe with a smooth, faceless black helmet shaped like the head of an ancient statue, with no crest, brim or visor, and carries a long, seamless rifle of black metal with a blade beneath the muzzle.

**Location / environment continuity** — @Video 1 gives the camera and the motion only: where the camera stands and how it moves, its swing upward and its cut to the wide, at the same times; how the men run; where the fire crosses the sky; when and where the great burst comes; how the smoke closes. Take nothing else from it: not its figures, their kit or weapons, its machines, its ground, weather, light, colour or grade, and no text or mark in it. The picture gives armour and robes only: never its pose, framing, background or light. THE PLAIN: a vast flat of pale dust at night under drifting smoke. THE HEAVY GUNS: long, plain, seamless black barrels on low carriages with solid disc wheels.

**Props and temporal state** — Night. Aethelgard's banners stay bound in black: no red anywhere in this shot.

---

## MOVIE COLOR

A cold, desaturated, low-key night with warm fire: charcoal #101A20 in armour and deepest shadows; steel grey #35464D on moonlit dust; smoke blue #526B7D in haze and smoke; ember orange #F4B477 in fire alone: the arcs, the bursts, embers, and the smoke they light from inside. No red and no green in this shot. Fire is the brightest thing in frame, never saturated; it lights the smoke and men near it.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — ground-level war with depth: silhouettes close to the lens, smoke lit from inside, fire beyond. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · the camera of @Video 1: low and close behind running men, a swing up into the lit smoke, then a low wide that travels with the runners. Cold moonlight lost in smoke; haze thickens with distance.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

Effects only: boots on dust and hard breath, close; the arcs' hiss overhead; one great burst arriving a moment late, then a smaller one; the roar of the battle under everything.

---

## FIRST-FRAME ANCHOR

Night, at ground level: close behind three of Aethelgard's soldiers running away from us, dark against bright smoke; more men running ahead of them.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — INTO THE WAR
**[TIME]** 0.0–5.0 s
**[CAM]** The camera of @Video 1 throughout: low and close behind the runners; a swing up into the smoke; a cut to a low wide across the dust that travels with the running line.
**[BLOCK]** First the backs of three soldiers close to the lens, others ahead of them in the smoke. Then the smoke overhead. Then the wide: open dust, a row of the heavy guns far off, a line of soldiers running across the frame.
**[ACT]** 0.0–0.7 s: the three run from us into the smoke, rifles in hand. 0.7–1.7 s: the camera swings up: arcs of molten glass cross the smoke overhead, near and far, lighting it from inside. 1.7–3.5 s: the wide: far across the dust an arc falls on one of the heavy guns and it bursts in a great fireball; the line of soldiers runs on in silhouette against the fire. 3.5–5.0 s: the fire sinks into rolling smoke; a second, smaller burst among the runners throws men down; smoke closes over them.
**[DIALOGUE] / V.O.** none
**[SFX]** Boots; breath; the arcs' hiss; the great burst, a moment late; the smaller burst.
**[STATE OUT]** Smoke closing over the runners.

---

## PERFORMANCE ARC

THE SOLDIERS: a hard, tired run that does not stop, even when the men beside them fall.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The ground is his people's suffering: the same war as the pattern seen from above, at the height of one man.

---

## PHYSICS LOCKS

Crowds are separate men with real weight, never a liquid or a texture; no men merging or appearing. The arcs are heavy molten glass on slow ballistic curves, with no smoke trail, bursting into falling sparks: never beams or rockets. Gunfire is muzzle flash and white smoke at the gun; nothing glows in flight. Explosions differ in size and timing; smoke rises in columns and low uneven banks, never round puffs. Men run with weight, heavy in armour; the thrown fall and stay down.

---

## AUDIO LOCKS

No speech, no words, no music, no choir.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Night; fire the only warm light.
- The camera, the swing and the cut of @Video 1, at its times.
- Every soldier in Aethelgard's faceless helmet and black shell.

**[NEGATIVE]**
- Nothing of @Video 1's picture: only its camera and motion: no modern soldiers, packs or kit, no aircraft, no ships.
- No copy of the picture's pose, framing, background or light.
- No daylight, no red, no green, no violet, no lasers, no tracer streaks.
- No crested, brimmed or visored helmets, no wooden rifles, no rivets, no steampunk.
- No slow motion, no text or logos, no speech, no music.
- No morphing, no extra limbs.

---

## GENERATION PRIORITY ORDER

1. The camera and motion of @Video 1.
2. Depth: silhouettes close to the lens, lit smoke, fire beyond.
3. The great burst and the men running against it; uneven fire and smoke.
4. Aethelgard's armour and helmets.
5. Colour: cold night, ember fire.
6. Sound: effects only.

---

## FINAL STATE

Fear in the body: breath, boots and fire, and nobody stopping.
```

## What to look for when it comes back

- **0–0.7 s:** close behind three runners of Aethelgard. **0.7–1.7 s:** the swing up, arcs overhead. **1.7–3.5 s:** the low wide, a heavy gun bursts, men run in silhouette. **3.5–5 s:** a smaller burst; smoke closes.
- **Soldiers of Aethelgard:** statue helmets and long seamless rifles; no modern kit.
- **No craft, no ship, no streaks of light.** No handle, mark or text from the video.
- **Night,** fire the only warm light.
- **Sound:** effects only.

## Take log

- t1 (job e41aacee, 5.04 s, 10 credits): **fails; not in the cut.** A near frame-for-frame copy of the effects reel, graded darker: the same soldiers in packs and modern helmets, the same red tracer streaks, the same craft exploding and craft in the air, a cut at 4.0 s. It breaks the look's rules and it is another artist's shot. The same kind of reference that gave G2 camera and motion alone gave this its whole picture.
- Stand-in (free): the second test's descent (TX2 take 1, 4.04 to 7.04 s, our own references, 480p), an angled aerial sinking into the fighting with the burning city beyond, ending in smoke over the lens; slowed from 3 s to 4 s with motion interpolation (`out/takes/G/G3_standin.mp4`). It was in the first cut sent to the author.
- **In the cut at the author's instruction (13 December):** shown the take beside the reel, the author wrote "Replace 11s to 15s with it". Frames 1 to 95 of t1 (its first shot; the take cuts to a second shot at frame 96) are film 0:11.00 to 0:14.96. The risk told to the author: the shot is recognisably the reel's.
