# Crownfall: King of Kings · RUN:TIME · G5R · B2-2 · The ruined kingdom, then the world (retake) · film 0:50–1:00 (generate 10 s)

A retake of G5, because the author said of the first take: "50s to 1:00 is nothing like the reference I gave you". The first prompt took the video's camera and motion and nothing else. This one follows the video's framing, camera and action shot for shot, with this film's ruin and ships in place of the video's building, station and craft. Revised on 13 December after the author asked that the ships "use the ship sheets for spatial understanding" and chose to have a sheet made first: the ship reference is now the sheet R15 in place of the R07 crop.

Built by `tools/build_shot_prompts.py`; edit the script, not this file.

Readings of mine, for the author to overrule:
- **"Like the reference" is read as its framing, camera and action, not its designs.** The ruin is seen from low, looking up through dark foreground, towering into cloud, as the video's building is. In orbit, a ship of the fleet hangs still where the video has its station.
- **The ship arrives as the video's craft does** (the author, of the video: "You can see how the ship arrived here... That's how I want it"): the first ship sweeps in from the left edge of the frame, close and enormous, engines blazing, passes the hanging ship and flies away down to the surface, shrinking to a spark.
- **The video's own designs are still forbidden** (its trees, building, wheel-shaped station and craft): they are another artist's work. If the take copies them anyway, as G3 copied its reel, I will say so.
- **No swarm.** The first take showed hundreds of ships. This one shows two, the one that hangs and the one that arrives, because the video shows one station and one craft.
- **Engines burn orange** on the arriving ship, as in the video. The first prompt forbade engines. The sheet shows none: the author chose "fire in the video only", from the back corner, opposite the lens.
- **The sheet's straight-up view is painted out** (free): it put the bands' meeting point at the keel's centre on a riveted plate and lost the lens, against the other views and R07. The level side view, whose middle bands run straight down, is kept for the profile.
- **The ship's bow is its lens corner,** so the stern is where the fire is: the prompt says so.
- **No soldiers' helmets in the first shot.** The foreground is torn banners and broken columns.
- **"Inverted" is still read as turned upright,** not played backwards; 3.05–6.0 s of the upload.
- The video is another artist's work. The prompt takes its camera and motion only; the copy given to the model stays out of the repository and off the page.

## References, in this order (3)

1. VIDEO: 3.05–6.0 s of the author's third upload, turned upright (upload f1e6b463-e05b-4f34-9491-9d205599b386; the maker's handle blurred out): framing, camera and action
2. THE CITY BEFORE IT FELL, R05 at dawn (job 495e8c9c-a08d-475d-a1d3-f3c83be7ebc1): geometry only, to show what stood where the ruin is
3. THE FIRST SHIP, SEEN FROM FOUR SIDES: the sheet R15 (job 9bf323b3), with its straight-up view painted out with the grey ground (`out/refs/R15/R15_t1_no_view4.png`, upload f88fbd17-1361-4aed-bdcc-e65136980501): the ships' shape from every side, for spatial understanding only

## Settings

- **Model:** Higgsfield `happy_wan` (Happy Wan), mode `generate`, with the video as `video_references` and the 2 pictures as `image_references`, in this order.
- **Format:** 10 s, 21:9, 720p (recommended) or 480p: the author's choice. Never 1080p.
- **Cost:** quoted by Higgsfield on 13 December 2026 at 05:37 UTC with this exact prompt and these references: 20 credits at 720p (`quote:GyQc9VAQTWqSLRrdwdnb3w`). 480p was not quoted; it has been half.
- **Sound:** `generate_audio` on, for effects only. No voices and no music; the song is laid in the edit.
- **Candidates:** one.
- **Prompt length:** 10,120 characters (the limit set for this cut is 15,000).
- **In the edit:** Film 0:50–1:00, whole, in place of G5's first take.

## The prompt

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B2-2 · THE RUINED KINGDOM, THEN THE WORLD

References: framing, camera and action: @Video 1 — A VAST SHAPE SEEN FROM LOW THROUGH DARK FOREGROUND, THEN A WORLD FROM ORBIT · geometry only: @Image 1 — THE CITY BEFORE IT FELL · the ships' shape from every side, for spatial understanding only: @Image 2 — THE FIRST SHIP, SEEN FROM FOUR SIDES

Reference-to-video · 10 s · the 2 shots of @Video 1, one hard cut at 4.0 s · 2.35:1

---

## SCENE INTENT

Dawn after the fall of the Crown. First, what the war has left: the ruined kingdom, towering and still smoking, seen from low among the wreck of its banners. Then the world seen from orbit, and what is arriving: a ship of the fleet already hanging over it, and THE FIRST SHIP sweeping in past us, engines burning, and away down toward the surface where the kingdom was.

---

## GLOBAL LOCKS

**Character identity** — No person is seen. THE FIRST SHIP and every ship of the fleet are the one ship @Image 2 shows from four sides: a colossal hull like a stepped temple turned upside down, square and flat on top, of weathered mid-grey stone blocks, a thick upper course over shallow steps down to a flat keel; narrow doubled silver bands, two on each face, each arching free above the top edge and running down the face to meet beneath the keel; one round clear lens on its front corner, just above the keel. The lens corner is its bow; the corner opposite is its stern.
**Wardrobe override** — None: no person is in either shot.

**Location / environment continuity** — @Video 1 gives the framing, the camera and the action of both shots; follow them closely, at its pace slowed to fill the times stated (@Video 1 runs 3 s; this sequence runs 10 s). Put this film's world where @Video 1 has its own: where it has dark trees close to the lens, here are torn green banners on leaning poles and broken columns; where it has a vast building high in cloud, here is THE RUIN; where it has a station in orbit, here a ship of the fleet hangs still; where its craft sweeps in from the left edge of the frame, engines blazing, passes the station and flies away down toward the planet, here THE FIRST SHIP does exactly that. Take none of @Video 1's designs: not its trees, snow, mountain or building, its wheel-shaped station or its craft, and no text or mark in it. @Image 1 gives the city's geometry only, as it stood before it fell: never its framing, its light or its whole summit. @Image 2 is a sheet of one ship seen from four sides on grey: use it only to understand the ship's shape in space, so that it holds true from whatever angle this shot sees it; never copy its views, its layout, its grey ground, its studio light or the angles it is seen from. THE RUIN: the mountain of stepped sandstone terraces of @Image 1, broken: the summit gone, the great dark ring fallen, the upper terraces slid away into rubble, smoke rising where the Crown stood. THE WORLD, from orbit: a pale, dust-coloured world of plains and bare mountains under thin cloud, with one thread of smoke where the kingdom was.

**Props and temporal state** — Dawn: the first sun at the world's edge. THE FIRST SHIP's engines burn orange at its stern, the corner opposite its lens, as it arrives: @Image 2 shows the ship unlit and without engines, and the fire comes only from that back corner. Nothing else on any ship glows.

---

## MOVIE COLOR

Dawn after fire: a muted blue-grey sky #829498; sandstone #B6A58A in stone and dust; obsidian black #171713 in the shadows under the ships and in space; earth brown #68513D in the land; Solforiz's muted sacred green #2A7A50 only on the torn banners of the ruin. No red in these shots. From orbit the world's edge is a thin line of pale blue-grey light; space is black, with few stars.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — a ruin seen from low, through the wreck in front of it: grief, not spectacle; then a cut to the scale of a world, and one small fire falling toward it. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · the two shots of @Video 1, framed and moved as it frames and moves them; no shake. A low sun behind haze lights the ruin's cloud from within; the same sun, small and white, stands at the right, beyond the world's edge.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

No music. Wind in torn cloth and stone settling far off; then, at the cut, near silence; the roar of engines sweeping past from left to right and falling away; a low hum.

---

## FIRST-FRAME ANCHOR

Dawn, from low to the ground, looking up: dark torn banners and broken columns close to the lens at left and right, soft and out of focus; between and above them the ruined city towers, its broken summit half lost in bright smoke and low cloud.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE RUINED KINGDOM
**[TIME]** 0.0–4.0 s
**[CAM]** The first shot of @Video 1: low to the ground, looking up, 35 mm, drifting slowly sideways and forward so the dark foreground slides across the vast shape beyond; steady.
**[BLOCK]** Close to the lens at left and right, dark and soft: torn green banners on leaning poles, broken columns. Between and above them, filling the upper frame as the building does in @Video 1, the ruin: broken terraces climbing out of sight, the summit gone, smoke and low cloud wrapped around it, lit from within by the low sun. No ship in the sky. No person.
**[ACT]** The banners stir in the wind; the smoke climbs slowly; the foreground slides past as the camera drifts.
**[DIALOGUE] / V.O.** none
**[SFX]** Wind in torn cloth; stone settling far off.
**[STATE OUT]** The ruin, towering and silent.

### SHOT 2 — THE WORLD, AND WHAT COMES
**[TIME]** 4.0–10.0 s
**[CAM]** The second shot of @Video 1: from orbit, 50 mm, almost still; the world's lit edge a bright arc from the lower left up to the right, the small white sun at the right.
**[BLOCK]** As @Video 1 frames it: the world fills the lower frame, night still on most of its face, a thin bright line of air along its edge, one thread of smoke at the dawn line where the kingdom was. A ship of the fleet hangs still, large, at the centre left, where @Video 1 has its station, seen from the side and a little above. No other ship until THE FIRST SHIP arrives.
**[ACT]** The arrival of @Video 1's craft, at this pace. 4.0–4.8 s: stillness. 4.8–5.6 s: THE FIRST SHIP sweeps in from the left edge of the frame, close to us and enormous, blurred with speed, its lens corner leading, its engines blazing orange at its stern. 5.6–6.6 s: it passes beyond the hanging ship and turns down toward the world. 6.6–10.0 s: it flies away from us toward the world's bright edge, shrinking fast to a small orange spark above the thread of smoke; the hanging ship does not move.
**[DIALOGUE] / V.O.** none
**[SFX]** Near silence; the engines' roar sweeping past and falling away; a low hum.
**[STATE OUT]** A spark falling on the world.

---

## PERFORMANCE ARC

From stillness and grief to scale and dread: the ruin holds; the world turns; one ship goes down.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

What one king destroyed in a night is a thread of smoke on a world; what answers it is already above that world, and on its way down.

---

## PHYSICS LOCKS

The ships are as heavy as mountains; the hanging ship does not move. THE FIRST SHIP crosses the frame fast because it passes close to us, then shrinks steadily with distance; its engines are steady orange flame, never a beam. The world is a real sphere seen from orbit: a thin band of air at its edge, cloud and land below; no borders, no city lights. Smoke rises slowly.

---

## AUDIO LOCKS

No speech, no words, no music.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Dawn in both shots.
- The two shots of @Video 1, framed and moved as it frames and moves them; one hard cut at 4.0 s.
- The ruin's summit gone; no whole Crown.

**[NEGATIVE]**
- None of @Video 1's designs: no trees, no snow, no wheel-shaped station, none of its craft; no text or mark from it.
- No copy of @Image 1's framing or light; no ship over the ruin in shot 1; no person in either shot.
- No swarm of ships: two ships only, the one that hangs still and the one that arrives.
- No copy of @Image 2's views or layout: no grey ground, no studio light, no ship shown twice.
- No violet, no coloured beam, no lasers, no city lights on the world.
- No camera shake, no slow motion, no text or logos, no music, no words.
- No morphing.

---

## GENERATION PRIORITY ORDER

1. The framing, camera and action of @Video 1's two shots, with one hard cut at 4.0 s.
2. This film's ruin and ships in place of the video's building, station and craft; the ships' shape true to @Image 2 from every angle.
3. Scale: the ruin towering over the lens; the world vast; the ship colossal.
4. The arrival: the ship sweeping in from the left, engines blazing, and away down to the surface.
5. Colour and light: dawn.
6. Sound.

---

## FINAL STATE

Grief, then dread: the kingdom is a thread of smoke, and something is already coming down to it.
```

## What to look for when it comes back

- **Shot 1 (0–4 s), the ruined kingdom:** from low, looking up; dark torn banners and broken columns close to the lens, sliding past; the ruin towering beyond, its broken summit in bright smoke and cloud.
- **Hard cut at 4.0 s.**
- **Shot 2 (4–10 s), the world:** the bright arc of the world's edge, the small sun at the right; a ship hanging still at centre left; at about 5 s the first ship sweeps in from the left, engines blazing, passes it and flies away down to the surface, shrinking to a spark.
- **This film's designs,** not the video's: no trees, no wheel-shaped station; no handle, mark or text.
- **Two ships only.** No person in either shot.
- **Sound:** effects only; no voices, no music.

## Take log

- First package (04:23 UTC, R07 crop as the ship): shown, not run.
- Revised package (05:37 UTC, the sheet R15 as the ship): run on the author's "Yes, make G5R".
- t1 (job f5895d68, 10.04 s, quoted at 20 credits): two shots, cut at 4.04 s. Shot 1 is the city at dawn, with green banners and the summit whole with chimneys. Shot 2 follows the reference's action: the ship sweeps in huge from the left and falls toward the world. It kept the reference's wheel-shaped station and a second craft of the reference's own design. The author: "Remove that giant rim and make that ship multiple..." ("Several ships arriving"). Free edit in tools/g5r_free_edit/: the station and the second craft are out, and three copies of the ship follow it in. That is out/takes/G/G5R_t1_edit.mp4, in cut v6 at 0:50 to 1:00. The charge was not checked: the connector now opens a different account.
