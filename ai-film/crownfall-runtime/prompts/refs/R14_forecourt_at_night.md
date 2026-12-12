# King of Kings · RUN:TIME · R14 · The forecourt, the great stair and the arch, at night · environment master

New look, 12 December: the author's direction, Monumental Mythological Realism (`design/VISUAL_BIBLE.md`), with Solforiz's sacred green, all costumes redone and the ward a pale shaft of light. The light, as the author set it: Beat 1 (the war and the fall) at night, Beat 2 (the fleet) at dawn.

At night, 12 December: the first pass of the new look was lit at dawn, from my misreading of the light. The author's light is night for Beat 1, and this place belongs to Beat 1. So the dawn still is relit for night: it is attached as the only reference, with the instruction to keep everything and change the time.

Choices of mine, for the author to overrule:
- **A second still of the forecourt:** R06 at dawn stays for the ward in Beat 2. Liora's arch in Beat 1 is at night, so this is R06 relit (job 79f43fbe), keeping its arch, round opening, stair, canyon walls, flag and camera.
- **Night:** the lamp in the round opening lit, a small warm flame behind its glass and the round mirror throwing its light back; the stair rising into the burning city, its top glowing orange in the smoke; a strip of moonlit sky between the walls; embers falling.
- **One fix:** the buildings at the top of the stair have flat tops, without the battlements the dawn still drew.
- **The author's style block** (12 December, 18:40) goes in word for word, with two changes of mine for the night: “natural directional sunlight” becomes “natural directional moonlight and firelight”, and “selective blood-red accents” is left out because no red may show here.
- **Your image 8 is left off:** it is a daylight picture and would pull the light back toward day.

## References, in this order

1. R06, the forecourt at dawn, new look (Higgsfield job 79f43fbe-3d01-4083-bd7b-7fc1783b63c8): everything but the time, the light and the battlements

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the picture above as the only image reference. Quoted at 0.75 credits.

## What to look for when it comes back

- The same arch, opening, stair, walls, flag and camera as Image 1, at night.
- The lamp in the opening as a small warm light; the top of the stair burning far above; moonlight on the walls.
- Flat tops on the buildings at the top of the stair; no battlements.
- The bound green flag still reads green; no red, no people; film grain.

## The prompt

```text
Image 1 is this forecourt: keep the arch and its round opening, the lamp hanging in it, the bound green flag at the arch's left leg, the great stair, the sheer canyon walls, the paving, the camera position and the composition exactly as they are. Change only the time and the light, and the tops of the buildings at the head of the stair: it is now night, during the siege.

A photorealistic still from a monumental epic film, 21:9: the forecourt of Solforiz at the foot of its great stair, between sheer canyon walls of sandstone, with a freestanding arch of one plain sandstone block, cut through by a round opening, at the centre; seen at night.

Night: above, between the tops of the canyon walls, a strip of deep, muted blue-grey night sky with smoke across it. Cold moonlight falls from high on the left onto the upper half of the left wall in pale blue-grey; below, the forecourt lies in deep shadow that still holds detail.

The lamp hanging in the round opening is lit: a small, steady, warm flame behind its thick glass, its round mirror throwing the light forward, so a soft pool of warm light lies on the inner rim of the opening and on the paving under the arch. Far up the stair, the city is burning: the top of the stair and the buildings at its head glow orange in thick smoke, and that glow runs down the steps and along the inner faces of the canyon walls, fading toward the forecourt. Embers drift down through the dark. The bound green flag at the arch's left leg is lit faintly by the lamp, the green still clear between the turns of cord.

The buildings at the head of the stair have plain, flat tops, without battlements or crenellations.

Palette: obsidian black #171713 in the night and the deepest shadows, a muted blue-grey #829498 in the sky, the moonlight and the smoke, sandstone #B6A58A and earth brown #68513D in the stone, Solforiz's deep, muted sacred green #2A7A50 only in the bound flag, and the lamp and the fires as the only warm light. Desaturated and disciplined. No red. No violet.

Camera: a 35 mm lens, deep focus from the paving to the fires above the stair.

Style: Monumental mythological realism, surrealist arthouse cinematography, large-format 65mm film aesthetic, Kodak Vision3-inspired color reproduction, painterly composition, sculptural human silhouettes, ancient brutalist architecture, monumental environmental scale, extreme human-to-environment scale contrast, carefully choreographed flowing fabrics, ritualistic visual staging, natural directional moonlight and firelight, dramatic chiaroscuro lighting, deep organic shadows, soft highlight roll-off, desaturated earthy tones, muted blue-grey skies, authentic skin pores and imperfections, subtle photochemical film grain, physically grounded materials, architectural symmetry, intentional negative space, restrained cinematic color grading, timeless atmosphere, sophisticated high-fashion editorial direction.

Avoid oversaturated colors, artificial HDR, plastic skin, excessive digital sharpness, generic fantasy aesthetics, artificial glow and conventional vintage overlays.

No people, no text, no letters, no watermark, no signature, no logo, no border, no red or crimson anything, no violet, no battlements, no crenellations, no turrets, no domes, no airships, no daylight, no sun.
```

## Take log

- First pass, 12 December, `nano_banana_3` 2k, job be6bafcb, from R06 (job 79f43fbe) as the only reference (the author's go). Partly: the lamp in the round opening is lit and the top of the stair burns, but the walls are still lit like late day with a hard diagonal shadow, and the battlements at the top stayed. Free fix: `tools/night_grade.py` at dark 0.68 gives `out/refs/pass8/R14_graded.png`, which reads as night, the diagonal now reading as moonlight; the rim of the round opening keeps an odd warm glow from the original. Uploaded as 96a6b8f9-5dbd-40b6-80b5-7f195270516a.
