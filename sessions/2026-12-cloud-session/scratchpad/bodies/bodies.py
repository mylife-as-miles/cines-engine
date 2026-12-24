"""New-look bodies for the RUN:TIME stills. Spliced in front of each file's take log by splice.py."""

NEW = "New look, 12 December: the author's direction, Monumental Mythological Realism (`design/VISUAL_BIBLE.md`), with their four answers: Solforiz's sacred green, dawn with a low sun, all costumes redone, the ward a pale shaft of light. Everything is futuristic and ancient at once: ancient forms made with impossible precision, then worn by time."

FIN = ("Finish: shot on 65 mm colour negative film with a {lens} lens, deep focus, fine organic grain, soft highlight roll-off, "
       "restrained exposure, deep rich blacks that still hold detail. Desaturated environment colours, warm highlights and cool shadows{skin}. "
       "Painterly in composition and physically real in every surface: weight, dust, wear. Not digital sharpness, no HDR, no glossy rendering, "
       "no fantasy sheen, no game look{ret}.")
SKIN = "; natural, slightly bronze skin with pores, sweat and imperfections"
RET = ", no beauty retouching"

def fin(lens, people=True):
    return FIN.format(lens=lens, skin=SKIN if people else "", ret=RET if people else "")

DAWN_SKY = "Behind {who} there is only open sandstone ground and a muted blue-grey dawn sky, paler and warmer toward a low, flat horizon, with nothing on it."

BODIES = {}

# ---------------------------------------------------------------- R01
BODIES["R01"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **The face and build from the third pass** (job aaadeaa3), attached as Image 1 for nothing else.
- **The armour:** seamless matte obsidian plates sculpted like ancient ceremonial armour (a one-piece breastplate, layered lames over the shoulders like a closed fan, a high collar to the jaw), machined, with no rivets and no ornament, scratched and dusted. Worn over a black robe to the ground. The greatcoat, the cartridge belt and the respirator are gone.
- **The mantle:** an enormous mantle of blood-red raw silk from both shoulders, open at the front, its train running many metres across the sandstone and out of frame. It is his one impossible thing, and the only crimson until the banners open.
- **Kept:** the bare right forearm bandaged wrist to elbow, the blood near-black; no crown, no helmet.
- **Light:** dawn, a low sun from frame left. Your image 8 (the canyon) is attached for light, colour and finish only.

## References, in this order

1. Cael, the third pass (Higgsfield job aaadeaa3-a482-447c-9077-35f7032ff4a7): his face, hair, beard, age and build only
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 2:3, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The same face, hair, beard and build as Image 1.
- Seamless black sculpted plate, no rivets, no greatcoat; the high collar; the black robe to the ground.
- The crimson mantle open at the front, its train long across the stone; the only red.
- The right forearm bare and bandaged, the stain near-black.
- A low sun from the left, long cool shadows, a blue-grey sky; film grain, not a digital finish.

## The prompt

```text
Image 1 is this man: keep his face, hair, beard, age and build exactly; change everything he wears. Image 2 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no architecture, no carpet.

A full-length editorial portrait of one man, as a still from a monumental epic film. He stands upright and still, like a statue, on a flat floor of pale, weathered sandstone, facing the camera, his head turned a few degrees to his right so his eyes look just past the lens, arms at his sides, the whole figure from the top of the hair to the soles of the boots in frame. {DAWN_SKY.format(who="him")}

He is a king at the end of a war, about forty-five, tall, broad and heavy, exhausted but upright, with the face of Image 1: weathered skin bronzed by the sun, with pores, sweat, small old scars, dust and soot in every line; short dark hair greying at the temples; a short dark beard; deep-set grey eyes under a heavy brow; the jaw set.

He wears a long robe of heavy, matte black cloth that falls to the ground. Over it, armour of seamless, matte obsidian-black plates, sculpted like the ceremonial armour of an ancient empire but machined with impossible precision: a breastplate shaped to the chest and stomach in one piece; layered, curved lames over each shoulder like a closed fan; a high sculpted collar of the same black plate rising to his jaw; long plates down the outside of the upper arms and the thighs. Every edge is dead straight or perfectly curved. There are no rivets, no bolts and no visible fixings, no ornament and no emblem; the plates are scratched, chipped at the edges and dusted. From both shoulders falls an enormous mantle of heavy blood-red raw silk (#791E17), open at the front so the armour shows; it falls behind him to the ground and runs on across the sandstone in a long, wide train, many metres long, that curves away to the left and out of the frame. His right forearm is bare from the elbow down and bound from wrist to elbow in grey linen bandage, soaked through with old blood dried near-black, not red. Dark leather gloves, the right one cut away at the fingers. Plain black boots. A king of an ancient empire who is also from the future: not a medieval knight, not a science-fiction soldier.

Light: dawn. A low sun just above the horizon at frame left, warm, through thin haze, rakes across him: it models the left side of his face, draws thin warm lines along the edges of the black plates and lies in the folds of the red silk. The shadows fall long to frame right, cool blue-grey, and still hold detail. His long shadow crosses the sandstone to the right.

Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D, a muted blue-grey sky #829498, and blood red #791E17, which appears only in the mantle and is the one saturated colour.

{fin("85 mm")}

No text, no letters, no watermark, no signature, no logo, no border, no crown, no helmet, no mail, no knight's armour, no rivets, no greatcoat, no gold, no jewellery, no weapons, no shield, no banner, no violet, no glowing light, no other people.
```
""")

# ---------------------------------------------------------------- R02
BODIES["R02"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **The face from the second pass** (job be3fb704, uploaded as 0b60b27c), attached as Image 1 for her face and build only.
- **The robe:** sandstone raw linen to the ground with a high wrapped collar, and a close sculpted breast-piece of dull pale ceramic, seamless. Her Solforiz mask (smooth pale ceramic with a slit of dark glass) hangs at her back, so hers is the one face of Solforiz.
- **The stole:** an enormous stole of Solforiz's sacred green, wrapped once at her neck, its ends streaming behind her in the wind, many times her height. It is her one impossible thing, and the only colour on her.
- **Her hair** is black, pulled back hard into a low knot, as before. Your direction mentions impossibly long hair; I kept one impossible thing per figure, so she has the stole and not the hair. Say if you want both.
- **Light:** dawn, a low sun from frame left. Your image 8 is attached for light, colour and finish only.

## References, in this order

1. Liora, the second pass (Higgsfield upload 0b60b27c-81d3-4edb-8404-7a24f4491e48, from job be3fb704): her face, skin, eyes, brows, age and build only
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 2:3, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The same face as Image 1, the scar through the left eyebrow.
- The sandstone robe to the ground, the pale ceramic breast-piece, the mask hanging at her back.
- The green stole streaming far behind her: deep and muted, the only colour, no red anywhere.
- A low sun from the left, a blue-grey sky; film grain.

## The prompt

```text
Image 1 is this young woman: keep her face, skin, eyes, brows, age and build exactly; change everything she wears. Image 2 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no red cloth, no architecture.

A full-length editorial portrait of one young woman, as a still from a monumental epic film. She stands upright and still on a flat floor of pale, weathered sandstone, facing the camera, her head turned a few degrees to her right so her eyes look just past the lens, arms relaxed at her sides, the whole figure from the top of the head to the hem of the robe in frame. {DAWN_SKY.format(who="her")}

She is the signal keeper of a besieged desert city, about twenty, slight and wiry, tired but alert, with the face of Image 1: warm brown skin with pores, a sheen of sweat, fine dust on her cheeks and forehead, chapped lips; dark brown eyes, straight dark brows, a small scar through the left eyebrow; black hair pulled back hard into a low knot. No make-up. Her face is her own, not like any known actress or public figure.

She wears a long robe of heavy raw linen the colour of sandstone, falling to the ground, with long sleeves and a high collar wrapped close to her chin. Over her chest and shoulders, a close, sculpted breast-piece of dull pale ceramic, seamless, shaped to her body like the armour of an ancient priestess made with impossible precision, chipped and dusted. Hanging at her back from a hood on her shoulders, her mask: a smooth, sculpted face-mask of the same dull pale ceramic, like an ancient funerary mask, featureless but for one narrow slit of dark glass at the eyes, pushed back off her face. Around her shoulders, an enormous stole of heavy, deep, muted sacred green (#2A7A50), wrapped once around her neck; its two long ends stream far behind her to the left in the dawn wind, many times her height, rippling low over the sandstone and out of the frame. A satchel of earth-brown leather on a strap across her body. Her hands wrapped in strips of linen.

Light: dawn. A low sun just above the horizon at frame left, warm, through thin haze, rakes across her: it models the left side of her face, catches the edge of the ceramic and lies along the folds of the green. The shadows fall long to frame right, cool blue-grey, and still hold detail. Her long shadow crosses the sandstone to the right.

Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D and a muted blue-grey sky #829498, with Solforiz's deep, muted sacred green #2A7A50, which appears only in the stole and is the one saturated colour.

{fin("85 mm")}

No text, no letters, no watermark, no signature, no logo, no border, no jewellery, no weapons, no lantern, no red or crimson anything, no green but the stole, no violet, no glowing light, no other people.
```
""")

# ---------------------------------------------------------------- R04
BODIES["R04"] = dict(title="# King of Kings · RUN:TIME · R04 · The captain, the standard-bearer and a soldier of the line", body=f"""{NEW}

Choices of mine, for the author to overrule:
- **Both faces from the third pass** (job 733c0b1d), attached as Image 1 for faces and builds only.
- **A third man, a soldier of the line,** so Aethelgard's army has a uniform the charge and the formations can repeat: a closed, sculpted obsidian helmet with one narrow slit of dark glass, so no face is seen; the full armour; a long rifle held upright like a spear, with a leaf-shaped bayonet like an ancient spearhead; a tall obsidian shield.
- **The captain:** the obsidian armour, plainer than Cael's, over an earth-brown robe; a curved blade at his hip; bare-headed; no crimson.
- **The standard-bearer:** a breastplate and collar over a shorter robe; the tall black pole with the banner bound in black cloth and cord, so none of the crimson shows until it opens in Beat 2.
- **Light:** dawn, a low sun from frame left. Your image 8 is attached for light, colour and finish only.

## References, in this order

1. The captain and the standard-bearer, the third pass (Higgsfield job 733c0b1d-c37d-41b2-a2c8-c03fc446b1d9): their faces, hair, ages and builds only
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 3:2, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The captain's and the standard-bearer's faces as in Image 1.
- Seamless sculpted black plate on all three, no rivets, no greatcoats.
- The soldier's helmet closed with a slit of dark glass; the rifle long and spear-like, with a leaf-shaped bayonet; it reads as ancient and future at once, not as a modern rifle.
- The banner bound in black, no crimson showing; no crimson anywhere.
- A low sun from the left, long shadows to the right, a blue-grey sky.

## The prompt

```text
Image 1 is the two men on the left and in the middle: keep their faces, hair, ages and builds exactly; change everything they wear. Image 2 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no architecture, no carpet.

A full-length editorial portrait of three soldiers of the same army, as a still from a monumental epic film. They stand upright and still, like statues, side by side on a flat floor of pale, weathered sandstone, a little space between them, all three complete from head to boots, with space above the top of the pole. {DAWN_SKY.format(who="them")}

All three wear armour of seamless, matte obsidian-black plates, sculpted like the ceremonial armour of an ancient empire but machined with impossible precision: a breastplate shaped to the body in one piece, layered curved lames over the shoulders like a closed fan, a high sculpted collar rising to the jaw. Every edge is dead straight or perfectly curved; no rivets, no bolts, no visible fixings, no ornament, no emblem; the plates are scratched, chipped at the edges and dusted. Under the armour, long robes of heavy earth-brown cloth.

On the left, the captain of Image 1, facing the camera: about fifty, square-built and upright, clean-shaven, grey hair cropped short, a hard straight mouth, weathered skin bronzed by the sun. His robe falls to the ankle; his armour is complete and kept in good order. At his left hip, a long curved blade in a plain black scabbard. Bare-headed. He stands at attention.

In the middle, the standard-bearer of Image 1, facing the camera: about eighteen, thin and narrow-shouldered, dark hair, anxious eyes, sweat and dust on his face. His robe falls to the knee over dark wrapped trousers; he wears only the breastplate and the collar. Bare-headed. In his right hand he holds upright a tall pole of black wood, twice his height, with a banner bound tight around its upper half in a sleeve of black cloth and many turns of black cord, so nothing of the banner's colour shows.

On the right, a soldier of the line, turned a quarter toward the other two: his face hidden by a closed helmet of smooth, sculpted obsidian-black, fitted to the skull, with an ancient silhouette, cheek-guards closing to the chin and one narrow horizontal slit of dark glass across the eyes. He wears the full armour over a robe to the ankle. In his right hand he holds upright at his side, like a spear, a long rifle taller than he is: a slender barrel of blackened steel, a dark wooden stock worn smooth, and fixed at the muzzle a long, leaf-shaped bayonet blade like an ancient spearhead. In his left hand, resting on the ground, a tall rectangular shield of the same obsidian plate, plain.

Light: dawn. A low sun just above the horizon at frame left, warm, through thin haze, rakes across them: it models the left side of each face and draws thin warm lines along the edges of the black plates, the blade and the bayonet. The shadows fall long to frame right, cool blue-grey, and still hold detail. Their long shadows cross the sandstone to the right.

Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D and a muted blue-grey sky #829498. No red or crimson is visible.

{fin("50 mm")}

No text, no letters, no watermark, no signature, no logo, no border, no emblems, no crest, no red or crimson cloth visible, no crown, no gold or brass, no mail, no knight's armour, no rivets, no greatcoats, no cartridge belts, no respirators, no modern military rifle, no scope, no glowing lights, no violet, no other people.
```
""")

# ---------------------------------------------------------------- R10
BODIES["R10"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **Three men side by side, full length,** as before, so the crowds repeat the costume.
- **No faces:** each wears a smooth sculpted mask of dull pale ceramic, like an ancient funerary mask, featureless but for one narrow slit of dark glass, under a hood. The old respirators, which read as gas masks, are gone.
- **The costume:** layered robes and wraps of sandstone linen and earth-brown wool; seamless sculpted plates of the same pale ceramic over chest and shoulders; a long stole of sacred green across every chest.
- **The weapons, one each:** a spear with a black volcanic-glass blade; the banner, a long narrow green cloth on a tall pole streaming far in the wind; a flame lance (a long dark staff ending in a ceramic nozzle with a short flame) and a salvaged long rifle wrapped in cloth on his back. Curved blades at every hip.
- **Light:** dawn, a low sun from frame left. Your image 8 is attached for light, colour and finish only.

## References, in this order

1. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 3:2, thinking level high, png, one image, the picture above as the image reference. Quoted at 0.75 credits.

## What to look for when it comes back

- Three men, full length, faces hidden by smooth pale ceramic masks with a dark slit: ancient, not gas masks.
- Sandstone and earth-brown robes, pale sculpted plates, the green stole on every man; the banner long and streaming; the green the only colour.
- A black glass spear blade, a flame lance with a short flame, a cloth-wrapped rifle, curved blades.
- A low sun from the left, long shadows, a blue-grey sky. Not medieval, not science-fiction troopers.

## The prompt

```text
Image 1 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no red cloth, no architecture.

A full-length editorial portrait of three soldiers of an ancient desert empire, as a still from a monumental epic film. They stand upright and still, like statues, side by side on a flat floor of pale, weathered sandstone, the middle one facing the camera, the other two turned a quarter toward him, all three complete from the top of the hood to the feet. {DAWN_SKY.format(who="them")}

They wear the same uniform. A deep hood of heavy sandstone-coloured linen over each head; under it, covering the whole face, a smooth, sculpted mask of dull pale ceramic, like an ancient funerary mask made with impossible precision, featureless but for one narrow horizontal slit of dark glass at the eyes, so no face is seen. Long robes of sandstone linen to the ankle, layered with wraps of earth-brown wool at the waist, the forearms and the shins, worn and dusted. Over the chest and shoulders, seamless sculpted plates of the same dull pale ceramic, shaped to the body, chipped at the edges, with no rivets and no ornament. Across every chest, from the right shoulder to the left hip and falling to the knee, a long stole of heavy, deep, muted sacred green (#2A7A50), faded at its edges. A curved blade in a plain earth-brown scabbard at every hip. Wrapped feet in plain sandals of dark leather.

The man on the left holds upright a long spear, taller than he is, its shaft of dark wood, its long narrow blade of polished black volcanic glass. The man in the middle holds upright a tall pole of dark wood, twice his height, from which a long, narrow banner of the same sacred green, plain, without emblem or letters, streams far out to the left in the dawn wind, many times longer than he is tall, rippling across the sky. The man on the right holds a flame lance across his body: a long staff of dark, dull metal, smooth and seamless, ending in a narrow nozzle of pale ceramic from which a short tongue of flame burns; on his back, on a strap, a long rifle with its barrel and stock wrapped in strips of earth-brown cloth.

Light: dawn. A low sun just above the horizon at frame left, warm, through thin haze, rakes across them: it lies on the left planes of the masks, catches the edge of the glass blade and lights the green from within its folds. The shadows fall long to frame right, cool blue-grey, and still hold detail. Their long shadows cross the sandstone to the right.

Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D and a muted blue-grey sky #829498, with Solforiz's deep, muted sacred green #2A7A50, which appears only in the stoles and the banner and is the one saturated colour. The small flame is the only warm point.

{fin("50 mm", people=False)}

No faces, no skin, no text, no letters, no watermark, no signature, no logo, no border, no emblems or crests, no red or crimson anything, no gold or brass, no gas masks, no respirators, no goggles, no rivets, no rust, no knights' helmets, no chain mail, no science-fiction armour, no glowing lights on the armour, no violet, no other people.
```
""")

# ---------------------------------------------------------------- R05 (environment template)
BODIES["R05"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **Monumental symmetry:** the camera low on the causeway, on its axis. The causeway runs straight from the bottom centre to the gate, and the stair carries the same line up the centre of the city to the Crown at the top of frame. The terraces step up evenly on both sides, with the green banners in matched pairs.
- **The Crown, new:** one vast perfectly round ring of seamless dark stone, plain and monolithic, with tall plain cylinders inside and steam rising. It is a temple and a machine at once. The rusted iron, the rivets and the flare stacks are gone.
- **The city:** few colossal pure forms carved from the mountain, raw sandstone weathered smooth, with only rows of deep square ports. No bolted iron, scaffolds or pipes.
- **The war's first light:** the sun just over the horizon at frame left through smoke, a muted blue-grey sky, small fires on the lower terraces with their smoke leaning right.
- **References:** your image 8 for light, colour and finish, and for the monumental stair; image 14 for the plain concentric architecture.

## References, in this order

1. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour, haze, finish, and the monumental axial stair
2. The author's image 14, the round hall (watermark cropped, Higgsfield upload 2083d490-01ef-4a6a-a13b-d12221c36f81): the plain, concentric, monolithic architecture only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- Centred and on axis: causeway, gate, stair and Crown on one line; the terraces matched on both sides.
- A city carved from a mountain, not a mound on a plain; sheer smooth sandstone, deep square ports, no ornament, no battlements.
- The Crown a plain round ring of dark stone with cylinders and steam inside; no turrets, no rivets.
- Long green banners in pairs; the only colour beside the small fires.
- A low sun from the left through smoke, a blue-grey sky; film grain, not a game render.

## The prompt

```text
# CROWNFALL: KING OF KINGS — ENVIRONMENT REFERENCE PROMPT

## SOLFORIZ AND THE CROWN — THE CAUSEWAY, THE GATE AND THE CAPITAL, AT THE FIRST LIGHT OF DAWN

REFERENCE IMAGES: Image 1 guides the light, the sky, the colour, the haze, the photographic finish and the monumental scale of one long axial stair; take no people, no red carpet and no figure from it. Image 2 guides the architecture only: plain, concentric, monolithic forms, raw smooth stone, no ornament; take not its darkness, its interior or its red cloth.

Create a photorealistic cinematic environment reference image for SOLFORIZ AND THE CROWN: the causeway across the plain, the gate, and the capital carved into the mountain, rising to the Crown at its summit, at the first light of dawn during the siege.

This is a FILM PRODUCTION LOCATION REFERENCE, not concept art, not an architectural visualization, not advertising photography.

---

# LOCATION IDENTITY

LOCATION: Solforiz, the capital of an ancient desert empire, seen from low on its causeway, on the city's axis.

COUNTRY / REGION: No real place. An invented desert empire, ancient and futuristic at once.

SETTING: A city carved out of a mountain above a vast flat plain of dark fused glass under earth-brown dust.

TIME PERIOD: Timeless: ancient forms made with impossible precision, then worn by centuries. Not medieval, not modern.

OVERALL FEEL: Monumental, ordered, sacred, besieged. A temple-city of sandstone at dawn, its lower terraces burning.

---

# SPATIAL GEOGRAPHY

- foreground: the causeway, a straight road of plain dark fitted stone, running from the bottom centre of the frame straight to the gate; the plain on both sides, flat, dark, dusted, with a few broken blocks
- middle: the gate at the centre of the frame, two plain square gate towers of sheer sandstone, one cracked, the gateway between them dark; small against the city
- the city: the mountain carved into a few colossal, pure forms, rising evenly on both sides of the centre line almost to the top of the frame: sheer, slightly tilted slab walls of smooth sandstone like cut cliffs, many storeys high, and great terraces stepping up in concentric tiers, the same on the left and the right; their only openings rows of deep, square, dark ports
- the great stair: one long, straight stair cut up the centre of the city from the gate to the summit, continuing the causeway's line
- the banners: long, narrow banners of sacred green hanging straight down the terrace walls in matched pairs on either side of the stair, each many storeys long
- the summit: THE CROWN, centred at the top of the stair, far larger than any form below it
- the sky: open on both sides of the mountain
- sightlines: the causeway leads the eye to the gate, the stair carries it up to the Crown; everything is on one axis
- camera positions that exist: on the causeway (this view), in the gate, on the stair, on the terraces

Do not create impossible architecture. Do not create a city that changes scale from one side to the other. Do not create walls that block the stair.

---

# ARCHITECTURE

WALLS: Few, colossal, pure forms carved from the mountain rather than built on it: sheer, smooth, slightly tilted slab walls of plain sandstone and concentric terraces, raw and weathered smooth, scarred by fire, with no ornament and almost no openings. Every top edge flat and plain: no battlements, no crenellations, no turrets, no domes.

THE CROWN: one vast, perfectly round ring wall of seamless dark stone, almost black, plain and monolithic, its rim flat and precise, set on the summit like a crown, ancient and futuristic at once. From inside it rise several tall, plain cylinders of the same dark stone, of different heights, with flat tops, and from them white steam and grey smoke rise into the sky. It is a temple and a machine at once: no turrets, no rivets, no pipes, no scaffolds, no windows.

FLOOR: The causeway's fitted stone; the plain of dark fused glass under a skin of earth-brown dust.

FIXTURES: Fires burning in a few of the lower terraces, small and orange in the dawn light, their smoke rising and leaning to the right across the face of the city.

---

# MATERIALS + TEXTURE

- sandstone in vast, smooth, fine-grained faces, weathered and scorched
- the Crown's seamless dark stone, dulled and dusted
- dark fused glass under dust; the causeway's worn stone
- the banners' heavy, faded green cloth

Nothing freshly generated, pristine or glossy.

---

# COLOR IDENTITY

Five colours, strictly: sandstone #B6A58A in the city, earth brown #68513D in the plain and the shadows of the stone, obsidian black #171713 in the Crown and the deepest shadows, a muted blue-grey sky #829498 in the sky and the haze, with Solforiz's deep, muted sacred green #2A7A50 only in the banners, the one saturated colour. The small fires are the only other warm colour. Desaturated, disciplined. Never neon. No red.

---

# LIGHTING DESIGN

The first light of dawn. A low sun just above the horizon at frame left, warm and softened by smoke and haze, rakes across the city from the left: it lights the left faces of every terrace and tower in warm sandstone and leaves the right faces in cool blue-grey shadow, so the symmetric forms are modelled by light. Long shadows fall to the right. Shafts of light through the smoke. Deep shadows that hold detail. Restrained exposure; natural falloff. No midday, no afternoon, no night.

---

# CAMERA / OPTICAL LANGUAGE

65 mm colour negative film, aspect 2.39:1, a 40 mm lens, deep focus from the causeway to the Crown, fine organic grain, soft highlight roll-off, gentle halation around the fires, natural textures. Not digital sharpness, no HDR.

---

# COMPOSITION

- monumental symmetry: the camera low on the causeway, exactly on its axis, level, looking straight at the city
- the causeway, the gate, the stair and the Crown on the vertical centre line; the terraces and the paired banners mirrored left and right
- the Crown near the top of the frame, centred; the gate small at the centre; the horizon low, in the lower quarter
- the city fills the middle of the frame, the sky on both sides
- immense scale: the gate tiny against the city, the city tiny against the Crown's mountain

---

# ATMOSPHERE

Smoke from the lower terraces rising and leaning right; haze in distinct layers between the causeway, the gate, the terraces and the Crown, each layer paler and bluer than the one before, so the Crown reads through haze; steam from the Crown; dust over the plain catching the low sun. Atmosphere from physical conditions, not digital effects.

---

# REALISM LOCK

Photorealistic. Physically believable. Architecturally coherent. Understated. No fantasy glow. No floating objects.

---

# CONTINUITY LOCK

A stable reference for: the causeway, the gate towers, the great stair, the terraces and their ports, the paired green banners, the Crown and its cylinders, and the camera geography.

---

# NEGATIVE LOCK

Avoid: people, soldiers, crowds; text, letters, watermark, signature, logo, border; red or crimson anything; violet; emblems or letters on the banners; any green but the banners; vegetation; rivets, rusted iron, scaffolds, pipes, flare stacks, cranes; battlements, crenellations, turrets, castles, domes, minarets, palaces; small houses or many small windows; airships; night, a moon, midday light; neon, glowing magic, oversaturation, extreme HDR; a game render; fisheye; distorted architecture.
```
""")

# ---------------------------------------------------------------- R06 (environment template)
BODIES["R06"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **Monumental symmetry through the arch:** the camera stands in the forecourt on the stair's axis. The freestanding arch is centred, and through its round opening the great stair climbs straight to the burning terraces. The lantern hangs at the crown of the opening, and the bound green flag leans against the left leg.
- **Minimal:** a few broken blocks and ash on the paving, and nothing else. The heavy guns are gone, so the old cannon problem goes with them.
- **The lantern** is an old temple lamp of dark bronze and thick clear glass, with a round polished mirror inside: the mirror Liora flashes at the ship.
- **Dawn:** a low sun from frame left throws the arch's long shadow across the paving to the right, with dust in the light.
- **References:** your image 8 for light and finish, and image 14 for the plain round opening and the shaft of light.

## References, in this order

1. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour, haze, finish and the monumental axial stair
2. The author's image 14, the round hall (watermark cropped, Higgsfield upload 2083d490-01ef-4a6a-a13b-d12221c36f81): the plain round opening, the raw stone and the shaft of light only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- Centred: the arch on axis, the stair seen climbing through its round opening.
- The arch one plain block, no mouldings or keystone; sheer smooth walls either side of the stair.
- The bronze lantern with its round mirror under the arch's crown; the green flag bound tight against the left leg, the only colour.
- No guns, no rivets, no people. The arch's long shadow to the right; dust in the low sun.

## The prompt

```text
# CROWNFALL: KING OF KINGS — ENVIRONMENT REFERENCE PROMPT

## THE FORECOURT, THE SIGNAL ARCH AND THE GREAT STAIR, AT THE FIRST LIGHT OF DAWN

REFERENCE IMAGES: Image 1 guides the light, the sky, the colour, the haze, the photographic finish and the monumental scale of one long axial stair; take no people, no red carpet and no figure from it. Image 2 guides only the plain round opening cut through raw stone and the way light falls through it; take not its darkness, its interior or its red cloth.

Create a photorealistic cinematic environment reference image for THE FORECOURT of Solforiz at the foot of THE GREAT STAIR, with THE SIGNAL ARCH, its lantern and its bound green signal flag, at the first light of dawn during the siege.

This is a FILM PRODUCTION LOCATION REFERENCE, not concept art, not an architectural visualization, not advertising photography.

---

# LOCATION IDENTITY

LOCATION: The forecourt inside the gate of an ancient desert capital, at the foot of the great stair that climbs into the city.

COUNTRY / REGION: No real place. An invented desert empire, ancient and futuristic at once.

TIME PERIOD: Timeless: ancient forms made with impossible precision, then worn by centuries. Not medieval, not modern.

OVERALL FEEL: Monumental, sacred, emptied, waiting. A temple threshold in the smoke of a war.

---

# SPATIAL GEOGRAPHY

- foreground: the forecourt's paving of huge, smooth, fitted sandstone slabs, cracked, dusted with ash; two or three broken blocks lying on it, nothing else
- the centre of the frame: THE SIGNAL ARCH, freestanding, about six metres high: one single, thick block of plain sandstone, its faces flat and smooth from the ground to the top, with one round opening cut straight through it; no mouldings, no ledges, no keystone, no joints
- hanging at the crown of the round opening from a short dark bronze rod: THE STORM LANTERN, an old temple lamp of dark bronze with thick, slightly uneven clear glass, a round polished mirror inside behind a small pale flame
- leaning against the arch's left leg: THE SIGNAL FLAG on a short dark pole, deep sacred green, rolled tight around the upper half of the pole and bound along its whole length with many turns of dark cord, no cloth hanging free, the green clearly showing between the turns
- seen through the round opening and rising above the arch: THE GREAT STAIR, about twelve metres wide, one long straight flight climbing steeply on the same axis between two sheer, smooth slab walls of sandstone like cut cliffs, to the terraces of the city high above, where fires burn in the smoke
- either side of the arch, the forecourt runs to the foot of the sheer walls; the walls rise out of the top of the frame
- sightlines: from the camera, through the round opening, up the stair into the burning city: one axis
- camera positions that exist: in the forecourt (this view), under the arch, on the stair looking down

Do not create impossible architecture. Do not create rubble that blocks the stair. Do not create a stair that changes width or angle.

---

# ARCHITECTURE

WALLS: Sheer, smooth, slightly tilted slab walls of plain sandstone, as if cut from the living rock, many storeys high, scorched, with no ornament, no openings near the ground and no visible joints. Every top edge flat. No battlements, no turrets, no coursed small blocks.

THE ARCH: one monolithic block, plain and precise, ancient and futuristic at once, chipped at its edges, dusted.

FLOOR: Smooth fitted sandstone slabs, cracked, ash and dust in the cracks.

FIXTURES: The lantern's small pale flame; far above, the fires of the terraces in the smoke.

---

# MATERIALS + TEXTURE

- sandstone in vast, smooth, fine-grained faces, weathered and scorched
- the lantern's dark bronze, worn smooth, and its thick clear glass and polished mirror
- the flag's heavy, faded green wool, bound tight with dark cord
- ash, grit and fine dust

Nothing freshly generated, pristine or glossy.

---

# COLOR IDENTITY

Five colours, strictly: sandstone #B6A58A in the stone, earth brown #68513D in the shadowed stone and the lantern's bronze, obsidian black #171713 in the deepest shadows, a muted blue-grey sky #829498 in the sky and the haze, with Solforiz's deep, muted sacred green #2A7A50 only in the bound flag, the one saturated colour. The lantern's small flame and the far fires are the only other warm colour. Desaturated, disciplined. No red. No violet.

---

# LIGHTING DESIGN

The first light of dawn. A low sun just above the horizon at frame left, warm, softened by smoke, rakes across the forecourt from the left: it lights the left face of the arch and the left wall of the stair in warm sandstone, and throws the arch's long shadow across the paving to the right. The right faces fall into cool blue-grey shadow that holds detail. Dust and fine ash hang in the low light in soft shafts. The sky above the stair is a muted blue-grey, smoke across it. Restrained exposure. No midday, no night.

---

# CAMERA / OPTICAL LANGUAGE

65 mm colour negative film, aspect 2.39:1, a 35 mm lens, deep focus from the paving to the fires above the stair, fine organic grain, soft highlight roll-off, natural textures. Not digital sharpness, no HDR.

---

# COMPOSITION

- monumental symmetry: the camera at standing eye level in the forecourt, exactly on the stair's axis, level, looking straight at the arch
- the arch centred; the stair seen through its round opening and rising above it to the top of the frame; the two sheer walls mirrored left and right
- the lantern on the centre line at the crown of the opening; the bound flag the one thing off-centre, at the left leg
- immense scale: the arch large to a person, small to the stair; the stair small to the walls

---

# ATMOSPHERE

Smoke drifting across the top of the stair, lit warm by the fires above and the low sun; dust and ash hanging in the light of the forecourt; a few flakes of ash falling. Atmosphere from physical conditions, not digital effects.

---

# REALISM LOCK

Photorealistic. Physically believable. Architecturally coherent. Understated. No fantasy glow. No floating objects.

---

# CONTINUITY LOCK

A stable reference for: the forecourt, the signal arch, the lantern and its mirror, the bound green flag, the great stair and its walls, and the camera geography.

---

# NEGATIVE LOCK

Avoid: people, soldiers, crowds; text, letters, watermark, signature, logo, border; red or crimson anything; violet; a green lantern or green light; any green but the flag; a flag hanging loose or waving; emblems on the flag; guns, cannon, carriages, wheels; rivets, rusted iron, scaffolds, pipes; mouldings, keystones, imposts, coursed small blocks; battlements, turrets, castles; vegetation; night, a moon, midday light; neon, glowing magic, oversaturation, extreme HDR; a game render; fisheye; distorted architecture.
```
""")

# ---------------------------------------------------------------- R07
BODIES["R07"] = dict(title=None, body=f"""{NEW}

Choices of mine, for the author to overrule:
- **The first ship, redesigned as both fleets in one:** a colossal hull like a stepped temple turned upside down, square in section, of dark weathered stone-grey in a plain grid of rectangular plates, seamless at a distance (Kwind-09). Three great hoops of polished silver ring it (Korvenia). A round lens of clear glass sits in its keel, unlit here; the ward falls from it in Beat 2. The canvas envelopes, propellers, rivets and the violet are gone. Nothing visible holds it up.
- **Scale and symmetry:** seen from low on the plain, bow-on and centred. It comes straight out of the morning haze over the two gate towers, which stand small at the bottom centre.
- **Light:** the same low sun from frame left lights the silver hoops and the left planes of the hull. The underside is a dark monolith.
- **Reference:** your image 8 for light, colour and finish only.

## References, in this order

1. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour, haze and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the picture above as the image reference. Quoted at 0.75 credits.

## What to look for when it comes back

- One colossal ship, bow-on and centred, coming out of haze; the gate towers tiny beneath it.
- A dark, stepped, gridded hull, seamless at a distance; three polished silver hoops; a clear lens in the keel.
- No envelopes, propellers, rivets or lights; nothing violet; it reads as an ancient temple that flies, not a spaceship or an airship.
- A low sun from the left on the silver; a blue-grey sky; film grain.

## The prompt

```text
Image 1 is a guide to light, sky, colour, haze and photographic finish only: take nothing else from it, no people, no red carpet, no architecture.

A photorealistic extreme wide still from a monumental epic film, 21:9, 40 mm lens, from low on a flat plain, level and centred. It is a little after dawn. Out of a bank of morning haze and smoke, one colossal ship comes straight toward the camera above the plain, bow-on, its centre on the centre of the frame, filling the upper two-thirds of the frame from edge to edge. Far below it, small at the bottom centre of the frame, the two plain square gate towers of a ruined sandstone city, one cracked, smoke rising from beyond them: the ship is many hundreds of times their size.

The ship is ancient and futuristic at once: a vast hull like a stepped temple turned upside down, square in section, narrowing in great plain steps toward its keel, of dark, weathered, stone-grey material in a plain grid of rectangular plates, seamless at a distance, worn, scored and dusted like old monuments. Around it, three great hoops of polished silver, dulled by the haze, ring the hull from side to side, each as wide as a city street. Set in the centre of its keel, at its lowest point, a large round lens of thick clear glass, unlit. Nothing holds it up: no envelopes, no propellers, no engines, no wings, no lights. It moves slowly and silently, as heavy as a mountain.

From below, its underside reads as one dark monolith against the sky.

Light: a little after dawn. A low sun just above the horizon at frame left, warm, through haze and smoke, lights the left planes of the hull and runs along the silver hoops in long warm highlights; the rest of the ship falls into deep, cool shadow that holds detail. The sky is a muted blue-grey, paler toward the sun. Haze lies in distinct layers between the camera, the gate towers and the ship, so the ship's far end dissolves into the haze. Dust hangs in the low light over the plain.

Palette: five colours, strictly: obsidian black #171713 in the underside, sandstone #B6A58A in the towers and the plain, earth brown #68513D, a muted blue-grey sky #829498 in the sky and the haze, with the silver of the hoops. Desaturated and disciplined. No red. No violet.

{fin("40 mm", people=False)}

No people, no figures, no birds, no flags, no markings, no emblems, no text, no letters, no watermark, no signature, no logo, no border, no sun disc, no rivets, no pipes, no canvas envelopes, no balloons, no propellers, no engine glow, no lights on the hull, no violet, no red, no green, no sleek spaceship, no airship, no planets.
```
""")

# ---------------------------------------------------------------- R11
BODIES["R11"] = dict(title=None, body=f"""{NEW}

Made after R07, from its result.

Choices of mine, for the author to overrule:
- **Monumental symmetry:** the first ship centred and coming on, with the fleet in ranks behind it on both sides, receding into the morning haze, so the end of it is never seen.
- **Two kinds:** Kwind-09's ships are heavy, square, stepped and gridded, like the first ship without its hoops, and there are many of them. Korvenia's are fewer: long rounded hulls of polished silver, ringed by hoops, dulled by haze.
- **Scale:** from low on a rubble mound behind Aethelgard's army. The army stands tiny below in dark ranks, looking up, and the broken gate towers are small at the centre.
- **References:** R07 (the first ship) and your image 8.

## References, in this order

1. R07, the first ship, new look (its Higgsfield job, once made): draw the first ship exactly to this design
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour, haze and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The first ship of R07 centred and nearest; dozens behind it in layers of haze to the horizon, symmetric.
- Two kinds that read apart: dark square stepped hulls, and fewer rounded silver ones with hoops.
- The army tiny in dark ranks, the gate towers small; no envelopes, propellers, lights or violet.
- A low sun from the left; a blue-grey sky; film grain.

## The prompt

```text
Image 1 shows the first ship: draw it exactly to this design, centred, nearest and largest. Image 2 is a guide to light, sky, colour, haze and photographic finish only: take nothing else from it, no people, no red carpet, no architecture.

A photorealistic extreme wide still from a monumental epic film, 21:9, 35 mm lens, from low on a mound of broken stone behind an army, level and centred. It is a little after dawn. A vast fleet comes out of the morning haze toward the camera, in perfect order.

At the centre, nearest and largest, the first ship of Image 1, bow-on: a colossal hull like a stepped temple turned upside down, dark weathered stone-grey in a plain grid of plates, ringed by three great hoops of polished silver, a round clear lens in its keel.

Behind it and to both sides, in ranks that mirror each other left and right, dozens more ships, each rank smaller, paler and bluer in the haze than the one in front, until they dissolve into the sky, so the end of the fleet is never seen. They are of two kinds, flying together:

Many are heavy, square-sectioned hulls like the first ship without its hoops: dark, stone-grey, stepped toward the keel, in a plain grid of rectangular plates, seamless at a distance, worn like ancient monuments.

Fewer, flying among them, are long, rounded hulls of polished silver, smooth and seamless, each ringed along its length by several great silver hoops, catching the low sun.

Nothing holds any of them up: no envelopes, no propellers, no engines, no lights. They move slowly and silently.

Below, across the bottom of the frame: dark broken blocks of stone near the lens at both edges; beyond them, on a vast flat plain of dark dust, an army in long dark ranks seen from behind, tiny, too small to see faces, looking up, their long shadows falling to the right; at the centre, small, the two broken sandstone gate towers of a ruined city, smoke rising from beyond them.

Light: a little after dawn. A low sun just above the horizon at frame left, warm, through haze and smoke, runs along the silver hoops and the silver hulls in long warm highlights and lights the left planes of the dark hulls; their undersides are dark monoliths against the sky. The sky is a muted blue-grey, paler toward the sun. Haze lies in distinct layers between the ranks of ships.

Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D, a muted blue-grey sky #829498, with the silver of the Korvenian hulls and hoops. Desaturated and disciplined. No red. No violet.

{fin("35 mm", people=False)}

No text, no letters, no markings, no emblems, no flags, no watermark, no signature, no logo, no border, no sun disc, no rivets, no canvas envelopes, no balloons, no propellers, no engine glow, no lights, no violet, no red, no green, no sleek spaceships, no airships, no dragons, no birds, no planets, no lasers or beams.
```
""")

# ---------------------------------------------------------------- R12
BODIES["R12"] = dict(title=None, body=f"""{NEW}

Made after R10 and R04, from their results.

Choices of mine, for the author to overrule:
- **God's-eye:** straight down from very high. At dawn every man throws a shadow many times his length, so from above the armies become geometry: Aethelgard in perfect black rectangles, rank on rank; Solforiz a sand-and-earth flood with green stoles and long green banners; a diagonal lane between them, and the fronts meeting at the centre.
- **The weapons from above:** a line of white smoke puffs along Aethelgard's front rank (the rifle volley); heavy guns at the lower left, each with a long smoke plume; glowing lines of molten glass arcing down from the top edge and bursting into sparks over Aethelgard's blocks; short flames of the flame lances where the fronts meet.
- **The ground:** a dark plain of fused glass under earth-brown dust, so both armies read against it.
- **References:** R10 and R04 (new look) for the uniforms; your image 7 (the crowd from above, cropped) for the god's-eye geometry and finish only; your image 8 for light and colour.

## References, in this order

1. R10, the soldiers of Solforiz, new look (its Higgsfield job, once made): the uniform of the army at the upper right only
2. R04, the captain, the standard-bearer and a soldier of the line, new look (its Higgsfield job, once made): the uniform of the army at the lower left only
3. The author's image 7, the crowd from above (watermark cropped, `nb3/S2_crowd.jpg` in the scratchpad, uploaded when the author says go): the overhead geometry of ranks and lane and the photographic finish only
4. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, colour and finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, the four pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- Straight down, from very high: thousands of men as geometry, not toy figures; long shadows all falling the same way.
- Aethelgard in strict black rectangles with spear-like rifles; Solforiz a looser pale flood with green; a lane between, the fronts meeting at the centre.
- Smoke puffs along the front, plumes from the heavy guns, glowing arcs with sparks, small flames at the meeting; no beams, no tracer lines.
- No red train or red figure taken from image 7; no crimson anywhere; film grain.

## The prompt

```text
Image 1 shows the soldiers of Solforiz and Image 2 the soldiers of Aethelgard: dress the two armies exactly in these uniforms, and take nothing else from them. Image 3 is a guide to the god's-eye geometry of ranks and a lane seen from directly above, and to photographic finish only: take not its robes, its people or its red train, and put no figure in red anywhere. Image 4 is a guide to light and colour only.

A photorealistic still from a monumental epic war film, 21:9, seen from directly above, very high, looking straight down at a battlefield at dawn. Two vast armies meet on a flat plain of dark fused glass under a thin skin of earth-brown dust. From this height every man is small, and the armies read as geometry.

The lower left half of the frame: the army of Image 2, thousands of men in seamless black sculpted armour and closed black helmets, in perfect rectangular blocks of ranks and files, the blocks separated by straight narrow lanes, every man in his place; the long spear-like rifles held upright make a fine, even texture over each block. Along the front rank of the foremost blocks, a long straight line of small puffs of white smoke from a rifle volley. Behind them, at the lower left corner, a row of heavy guns, long black barrels on low carriages, each trailing a long plume of white smoke.

The upper right half of the frame: the army of Image 1, thousands of men in sandstone and earth-brown robes and hoods with long green stoles, pouring from the upper right corner in a dense, looser flood, long narrow green banners streaming over them on tall poles.

Between the two armies, an open lane of dark plain running diagonally from the lower right to the upper left, narrowing toward the centre of the frame, where the two fronts meet and break into each other: there, small bright tongues of flame from flame lances and a haze of dust.

From the upper edge of the frame, three long glowing lines of molten glass, bright orange-white at their heads, curve down across the frame and burst into rains of sparks over the black blocks; small fires burn where earlier ones have landed. Smoke drifts across both armies in thin layers.

Light: dawn. A low sun from the left side of the frame, warm, rakes across the battlefield: every man, every banner and every gun throws a long, sharp shadow to the right, many times its own length, so the blocks of men are striped with shadow and the flood of men is laced with it. The light catches the tops of the black helmets in small warm points. The shadows are cool and blue-grey and hold detail.

Palette: five colours, strictly: obsidian black #171713 in Aethelgard's army and the shadows, sandstone #B6A58A and earth brown #68513D in Solforiz's army and the plain, a muted blue-grey #829498 in the shadows, smoke and haze, with Solforiz's deep, muted sacred green #2A7A50 only in their stoles and banners. The glowing arcs, the sparks and the flames are the only warm light. Desaturated and disciplined. No red.

{fin("50 mm", people=False)} Thousands of real men, not toy figures, not a model, not a map, not a game screenshot.

No text, no letters, no watermark, no signature, no logo, no border, no red or crimson anything, no figure in red, no violet, no lasers or beams, no tracer lines, no airships or aircraft, no dragons, no buildings, no snow, no night.
```
""")
