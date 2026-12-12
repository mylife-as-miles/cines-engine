# King of Kings · RUN:TIME · R01 · Cael, the identity still

The single source of truth for Cael's face, build and armour. There is no actor: the face is made from the screenplay's and the bible's words (`design/CUT.md`, "The people"). It feeds R08, the author's three-panel character sheet, and is not attached to a video by itself.

Second pass, 12 December: the author asked for Nano Banana 3 for every reference and the look of the Dogan Ural images they sent: real skin, hard raking light, a pale dusty sky, sand, black and crimson, film grain. The author chose new faces from the words alone (12 December), so the first still is not attached; one of the author's images is attached for light and finish only.

Third pass, 12 December, on the author's new direction: "it's not medieval... we need to work on Aethelgard costume too". Asked, they chose war-plate on greatcoats (matte black plates riveted over long heavy wool greatcoats, high stiff collars, a respirator at the chest, cartridge belts; straight cuts, flat plate, no ornament, no knight's helmet) and to keep the faces. So the second-pass still is attached for his face and build only, and everything he wears changes.

Choices of mine, for the author to overrule:
- **The face and build from the second pass** (job 5e0dfbd2, with the blood darkened: `out/refs/nb3/R01_blood_fixed.png`), attached as Image 1 for nothing else.
- **The greatcoat replaces the cloak:** charcoal wool to mid-calf, double-breasted, a high stiff standing collar; it still reads as "broad and cloaked", a tall dark trapezoid.
- **The plates:** a flat breastplate, a high plated gorget, flat plates over the shoulders and down the upper arms, riveted to the coat and strapped on; matte black, dented, no ornament; no mail.
- **The right sleeve is cut away above the elbow** so the bandaged forearm shows, the blood near-black.
- **The film's new light:** the blue hour before sunrise, soft cold light from the pale sky at frame left and warm firelight raking from frame right, a deep blue sky over a dark plain behind, so the costume reads in the light the beats will use. The reel's first frame is attached for this light and finish only.
- **No crown, no emblem, no colour, no helmet,** as before.

## References, in this order

1. Cael, the second-pass still with the blood darkened (`out/refs/nb3/R01_blood_fixed.png`, uploaded when the author says go): his face, hair, beard, age and build only
2. The first frame of the reel the author sent on 12 December (`ref_video/REEL_key_moon.png`): light, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 2:3, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The same face, hair, beard and build as Image 1.
- The new costume: charcoal greatcoat to mid-calf with a high stiff collar; matte black flat plates riveted on (breastplate, gorget, shoulders, upper arms); cartridge belt; respirator hanging at his chest. Nothing medieval: no mail, no knight's armour, no helmet.
- The right forearm bare and bandaged wrist to elbow, the stain near-black, not red.
- Blue-hour light from the left, firelight from the right; a deep blue sky behind; no text or watermark.

## The prompt

```text
Image 1 is this man: keep his face, hair, beard, age and build exactly; change everything he wears. Image 2 is a guide to light, colour and photographic finish only: take nothing else from it.

A full-length portrait of one man, as a still from a large-format epic film. He stands upright on dark, flat, wind-scoured ground, facing the camera, head turned a few degrees to his right so his eyes look just past the lens, arms at his sides, the whole figure from the top of the hair to the soles of the boots in frame, with a little space above and below. Behind him there is only a deep blue sky before dawn, paler toward a low, dark horizon, with nothing on it.

He is a king at the end of a war, about forty-five, tall, broad and heavy, exhausted but upright, with the face of Image 1: weathered pale olive skin with pores, sweat, small old scars, grit and soot in every line; short dark hair greying at the temples, matted with dust; a short dark beard; deep-set grey eyes under a heavy brow; the jaw set.

He wears a long, heavy greatcoat of charcoal wool, double-breasted, falling to mid-calf, with a high, stiff, standing collar. Over it, plain plates of matte blackened steel, riveted to the coat and strapped on with dark leather: a flat breastplate, a high plated gorget around the collar, flat plates over the shoulders and down the outside of the upper arms. The plates are dented, scratched and dulled, dust in every seam, straight-cut and flat, with no ornament, no crest and no emblem. A broad dark leather belt with square cartridge pouches; a strap across his chest from which a plain respirator of dull steel and black rubber hangs at his chest. The right sleeve of the coat is cut away above the elbow: his right forearm is bare and bound from wrist to elbow in grey linen bandage, soaked through with old blood dried near-black, not red. Dark leather gloves, the right one cut away at the fingers. Heavy black boots with buckled straps. An industrial army's commander, not a knight: no mail, no medieval armour.

Light: the blue hour before sunrise. A soft, cold blue light from the pale sky at frame left; from frame right, low, the warm orange light of a fire out of frame, raking the edges of the plates, the right side of his face and the weave of the wool. The shadows are deep blue-black but still hold detail.

Finish: large-format digital cinema with an 85 mm lens, deep focus across the whole figure, fine natural grain, high micro-contrast, true skin tones. A deep, desaturated palette of night blue, charcoal, black steel and warm firelight on skin and metal edges. Real, heavy, worn materials. Nothing glossy, nothing glowing, no fantasy sheen, no beauty retouching, no painterly look.

No text, no letters, no watermark, no signature, no logo, no border, no crown, no helmet, no mail, no knight's armour, no cloak, no weapons, no shield, no banner, no jewellery, no red or crimson cloth, no other people.
```

## Take log

- First pass, 12 December: `gpt_image_2_6`, job 004f0876. Good face and armour on grey; the blood came out red-brown.
- Second pass, 12 December: `nano_banana_3`, job 5e0dfbd2, with image 8. A new, weathered face; plain dented plate; the bandage on the right forearm and the cloak on the left shoulder, as written. The blood came back red-brown, not near-black: darkened here for free with a colour mask on the bandage alone (`out/refs/nb3/R01_blood_fixed.png`). The light is softer and more frontal than the hard raking sun asked for. The author is happy with the characters.
- Third pass, 12 December: `nano_banana_3`, job aaadeaa3, with the blood-fixed second pass (face only) and the reel's first frame (the author's go). The face, hair, beard and build held. The new costume as written: charcoal greatcoat to mid-calf with a high collar, flat blackened plates riveted on (breastplate, gorget, shoulders, upper arms), cartridge-pouch belt, respirator at the chest, the right sleeve cut away and the forearm bandaged, gloves. Blue-hour sky, deep blue ground; the warm fire from the right is faint. This is Cael.
- Fourth pass:
