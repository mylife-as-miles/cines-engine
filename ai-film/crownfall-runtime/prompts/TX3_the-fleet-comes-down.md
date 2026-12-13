# Crownfall: King of Kings · RUN:TIME · TX3 · The fleet comes down (v12, 1:00.00 to 1:06.79)

A 7-second shot added in v12 after the ship in space: the whole fleet sinking into a sea of cloud at dawn, seen from the side, with no land ever in view. It uses the 6.5 s the film had left under the contest's 90 s, plus the 7 frames the wyvern edit (TX4) gave back.

**The author's words (13 December, about 10:00 to 10:40 UTC):** "generate a 5, 6 or 7 second video whereby we're showing that ship descending in the sky ... a massive amount of those ship coming down in the sky"; "No use HappyWan prime ... 7s"; on the first still, which showed the desert: "It should never show land. It should be in the sky"; then "it should be cloud ... just descended from the surface and entering into the cloud ... it shouldn't shoot from the front, it should fall from the sides"; on the cloud still: "Yes this is it and they be moving and the sky should move too... Now generate it". Each paid step was shown and approved first.

| Step | Model and settings | Inputs | Job | Credits |
| --- | --- | --- | --- | --- |
| Still 1, the fleet over the desert (rejected: land) | Seedream 5.0 Pro (`seedream_v5_pro`), 21:9, 2K | R15 (the stone ship), G6 frame 663 (the dawn field) | 661058ee-8a25-4567-8f85-038e3bfd997b | 2.5 |
| Free crops A/B/C of still 1, sky only (not used) | local crop | | | 0 |
| Still 2, the fleet entering the clouds, from the side (approved) | Seedream 5.0 Pro, 21:9, 2K | R15, still 1 | 6e2640b0-c79f-40e6-81bc-57c90480f69a | 2.5 |
| The shot | HappyWan Prime (`happy_wan_prime`), 720p, 7 s, 21:9, its own sound | still 2 as `start_image` | 6b1b22c7-a727-48ed-a6a2-aac4d9b13767 | 21 quoted |

The take came back at 1470×630, 24 fps, 169 frames. The cut uses frames 6 to 168 (163 frames), so it ends on the take's last frame, the nearest ship half under the cloud. Its sound is quiet (−35.6 LUFS) and plays under the song.

## Still 1 prompt (rejected)

```text
Cinematic film still, 21:9, photographic, shot on a large-format film camera. Dawn over the vast flat desert plain of reference image 2: pale sand, thin dry grass, a low warm sun hidden in thin haze, the sky pale gold fading to grey-blue overhead. Coming down out of the high haze is a massive fleet of the stone ship of reference image 1, exactly that design: a flat stepped hull of grey stone blocks bound by curved steel bands, with a round glass eye on its underside. Dozens upon dozens of the same ship at every distance, all level and belly-down, sinking slowly toward the ground in loose, staggered ranks. The three nearest ships are large in the upper half of the frame, their undersides and steel bands clearly visible, a faint orange glow beneath each; behind them the fleet grows smaller and paler into the haze until the farthest are tiny grey shapes. Fine dust and sand stream down from the nearest hulls. Atmospheric haze thickens with distance. Far below, small along the horizon, the dark ranks of a standing army with tall furled black banners; the plain is empty in the foreground. Low camera on the plain looking up and out, the horizon in the lower third. Soft natural light, warm on the hulls' sunlit edges, cool grey in their shadows, a muted palette of sand, grey stone and pale gold. No text, no border, no people in the foreground.

```

## Still 2 prompt (approved)

```text
Cinematic film still, 21:9, photographic, shot on a large-format film camera. High in the sky at dawn, inside a vast sea of cloud. A massive fleet of the stone ship of reference image 1 is descending through the clouds, seen from the side: the camera is level with the fleet among the clouds, looking across at the ships in profile, not from below and not from the front. The nearest ship, huge, fills the right half of the frame in side view: a flat stepped hull of grey stone blocks bound by curved steel bands, the round glass eye at its front corner. It sinks into a thick bank of cloud; cloud spills over its top edge, tears around its bands and streams upward past the hull as it falls. Behind it, ship after ship in the same profile, staggered at different depths and heights, half-swallowed by cloud, the farthest only dark shapes in the glowing mist. Above them thin high cloud and a pale blue-grey sky; below them more cloud. No land, no ground, no horizon anywhere. A low warm dawn sun behind the clouds at the left lights the cloud tops gold and rims the hulls' upper edges; the ships' undersides are cool and dim, wet with mist. The ships' stone and steel and the dawn light exactly as in reference image 2. A muted palette of grey stone, steel, pale gold and blue-grey. No text, no border, no people.
```

## The video prompt, as sent

```text
# AUTEUR VIDEO PROMPT

## CROWNFALL: KING OF KINGS — B2-2b · THE FLEET COMES DOWN

References: first frame: @Image 1 — THE FLEET DESCENDING INTO THE CLOUDS, SEEN FROM THE SIDE (the approved still)

Image-to-video from a first frame · 7 s · 1 shot · 2.35:1

---

## SCENE INTENT

The ship that fell from orbit was not alone. The whole fleet has come down from space and is entering the clouds: dozens of the same stone ship sinking slowly into a vast sea of cloud at dawn, seen from the side, the nearest huge, the farthest lost in mist. We see only cloud, sky and ships, never the ground. By the last frame the audience knows something far greater than the war below has arrived.

---

## GLOBAL LOCKS

**Character identity** — No person is seen close. Every ship is the same ship as in @Image 1: a flat hull of weathered grey stone blocks stepped down to a flat keel, bound by curved steel bands that arch above its top edge and meet beneath the keel, one round glass lens on its underside. The ships never change shape, size or design as they move.
**Wardrobe override** — None.

**Location / environment continuity** — The sea of cloud of @Image 1 and nothing else: billowing cloud below and around the ships, thin high cloud and a pale blue-grey sky above, a low warm sun glowing through haze at the upper left. Only cloud, sky and ships fill the frame for the whole shot: no land, no ground, no army, no buildings ever come into view.

**Props and temporal state** — Dawn, the same minute as @Image 1. Cloud spills over the ships' top edges, tears around their steel bands and streams upward past their hulls as they sink. The whole sky moves: the sea of cloud below rolls and churns, banks of cloud drift steadily from right to left across the frame, and the thin high cloud above slides past. Nothing on any ship glows.

---

## MOVIE COLOR

Dawn above the clouds: a muted blue-grey sky #829498; pale gold on the cloud tops; grey stone and steel in the ships; obsidian black #171713 in the ships' undersides. No red, no green in this shot. Mist turns the far ships pale grey.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional sunlight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, selective blood-red accents, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

**Influences, each with its purpose** — scale shown by cloud: a camera among the clouds, level with the fleet, watching shapes too big to take in sink past it. Grammar, never imitation.

**Camera package** — large-format 65 mm film look · 2.35:1 · 24 fps, 180-degree shutter · 40 mm, level with the fleet among the clouds, seeing the ships from the side, never from below or the front. The low sun behind haze at the upper left rims the hulls' upper edges warm; their undersides stay cool and dim, wet with mist.

---

## VOICE DNA (immutable)

No one speaks.

---

## AUDIO DESIGN

No music. A deep, slow pressure of sound rising out of near silence: a vast low hum, high wind, the rush of cloud tearing past stone, the far groan of stone under strain; no engines roaring, no explosions.

---

## FIRST-FRAME ANCHOR

Exactly @Image 1: the nearest ship huge at the right in side view, sinking into a bank of cloud; the fleet behind it at the left, half-swallowed by cloud; the dawn sky above.

---

## SHOT-BY-SHOT BREAKDOWN

### SHOT 1 — THE FLEET COMES DOWN
**[TIME]** 0.0–7.0 s
**[CAM]** 40 mm, level with the fleet, starting on @Image 1's framing; a very slow drift sideways to the left and a slow sink with the ships, steady, no shake. The camera stays level and sees the ships from the side; no ground ever enters the frame.
**[BLOCK]** The nearest ship huge at the right, in profile; behind it at the left, ship after ship in the same profile, staggered at different depths and heights, half-swallowed by cloud; only cloud and sky around them.
**[ACT]** Every ship sinks slowly and level into the cloud, each at its own steady pace, and drifts slowly forward to the left; the sky moves with them the whole time, cloud rolling below and drifting across the frame, nothing in the frame ever still. 0.0–2.5 s: the nearest ship sinks; cloud spills over its top edge and tears around its bands. 2.5–5.0 s: more ships slide down into the frame from above, out of the bright sky, and sink toward the clouds. 5.0–7.0 s: the nearest ship is half under the cloud, only its upper courses and bands showing; the far ships vanish one by one into the mist; the descent goes on, unhurried.
**[DIALOGUE] / V.O.** none
**[SFX]** The low hum swelling; wind; cloud rushing past stone; stone groaning under strain.
**[STATE OUT]** The sky full of ships, all still coming down.

---

## PERFORMANCE ARC

From a sky that is already full to one that keeps filling: the descent never stops.

---

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC

The one spark that fell from orbit becomes a whole fleet in the clouds: what answers the king's war is bigger than any army.

---

## PHYSICS LOCKS

The ships are as heavy as mountains: they sink slowly and level, never tilting, bobbing or turning; their speed is constant. Far ships move less across the frame than near ones. Cloud parts around the hulls and closes over them; it streams upward past them as they sink. Mist grows with distance. No ship passes through another.

---

## AUDIO LOCKS

No speech, no words, no music.

---

## CONTINUITY LOCKS

**[POSITIVE]**
- Dawn, the light and cloud of @Image 1; cloud, sky and ships only.
- One continuous shot, no cut.
- Every ship the same design as in @Image 1.

**[NEGATIVE]**
- No beams, lasers, explosions or fire from the ships; no engines blazing.
- No land, ground, army or building anywhere in the frame at any moment.
- The ships seen from the side; never from directly below or head-on.
- No people; no text or logos; no music; no camera shake; no slow motion.
- No morphing.

---

## FINAL STATE

Awe turning to dread: there is no end to them, and they are still coming down.

```
