# SISYPHUS · R02 · Sisyphus, the identity still

This still is the single source of truth for his face and body. It feeds R03, the author's three-panel character sheet, which needs "an uploaded reference image of the character". There is no actor or photograph, so this still is made first from the bible's words. It is one of the bible's six assets: "front and profile character stills". It is used only through R03 and R04, and never attached to a video node directly.

Choices of mine, for the author to overrule:
- **Front, full figure, standing, on mid-grey.** The sheet template will do the rear and the three-quarter face from it. A full figure shows the build, the wrap and the bare feet in one picture.
- **Details added to the bible's lock** (`design/BIBLE.md` §4), so the models cannot drift:
  - olive-tan, sun-darkened skin;
  - a deep vertical crease between the brows;
  - a few grey hairs in the beard;
  - calloused, dust-grey palms;
  - the wrap knee-length, rough wool, frayed, knotted once at the left hip.
- **He looks slightly off to the side,** not into the lens. The sheet's third panel asks for eye contact, which is fine on a sheet and never used in the film.
- **Light:** soft even studio light for a sheet, slightly brighter from frame left, so the face reads the way it will under the film's overcast sky.

## References, in this order

None (text to image).

## Settings

- Weave image node: the picker's strongest photoreal portrait model (Nano Banana Pro, GPT Image, or Imagen, whichever Weave offers).
- Portrait 3:4 if offered, else 16:9.
- Highest resolution offered.
- One candidate.

## What to look for when it comes back

- About 40, not younger. Weathered, not a model.
- The brow is heavy and distinctive. Eyes deep-set. Beard short and close to the jaw. Hair short tight curls.
- Lean labourer's build with long ropy muscle. Not a bodybuilder, not thin.
- The wrap is charcoal-brown, knee-length, with one knot at **his left hip** (frame right when he faces us).
- Bare feet. Nothing else on him: no jewellery, belt, cord, scar or tattoo.
- Nothing in the picture says Greek costume: no laurel, toga drape, sandals or columns.

## The prompt

```text
Photorealistic full-length portrait of a single man standing straight on a seamless neutral mid-grey (#808080) studio background, facing the camera, head turned a few degrees to his right so his eyes look just past the camera, arms relaxed at his sides, feet bare and flat on the floor, the whole figure from the top of the hair to the soles in frame with a little space above and below.

He is a weathered labourer of about forty. Strong but lean build: long ropy muscle over a narrow waist, broad flat shoulders, visible tendons in the forearms, ribs faintly showing, no bodybuilder bulk. Sun-darkened olive-tan skin with dust in the creases of the knuckles and knees. Short, tight, dense dark curls, slightly damp at the temples. A short dark beard close to the jaw with a few grey hairs at the chin. A heavy, distinctive brow ridge with a deep vertical crease between the brows, deep-set dark brown eyes under it, a straight strong nose, lines at the corners of the eyes. Hands large, palms calloused and grey with stone dust, nails short and broken.

He wears one garment only: a single knee-length waist wrap of rough hand-woven wool, charcoal-brown, weathered and faded, frayed at the hem, wrapped around the hips and knotted once at his left hip, its free end hanging to mid-thigh on that side. Bare chest, bare legs below the knee, bare feet.

Soft, even, diffused light, a little brighter from frame left, gentle shadows to frame right, true skin tones, neutral white balance, every part of the figure in sharp focus, 85 mm full-frame look, high detail in skin, hair and wool.

No text, no labels, no logos, no jewellery, no belt, no rope or cord, no sandals, no scars, no tattoos, no weapons, no armour, no laurel wreath, no toga, no props, no furniture, no columns, no landscape.
```

## Take log

- t1:
