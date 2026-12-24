import pathlib, sys
root = pathlib.Path(sys.argv[1]) / "prompts/refs"
INTRO = "New look, 12 December: the author's direction, Monumental Mythological Realism (`design/VISUAL_BIBLE.md`), with their four answers: Solforiz's sacred green, dawn with a low sun, all costumes redone, the ward a pale shaft of light. Everything is futuristic and ancient at once: ancient forms made with impossible precision, then worn by time."
FINISH_PALETTE_R01 = """Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D, a muted blue-grey sky #829498, and blood red #791E17, which appears only in the mantle and is the one saturated colour.

Finish: shot on 65 mm colour negative film with a 85 mm lens, deep focus, fine organic grain, soft highlight roll-off, restrained exposure, deep rich blacks that still hold detail. Desaturated environment colours, warm highlights and cool shadows; natural, slightly bronze skin with pores, sweat and imperfections. Painterly in composition and physically real in every surface: weight, dust, wear. Not digital sharpness, no HDR, no glossy rendering, no fantasy sheen, no game look, no beauty retouching."""
FINISH_PALETTE_R04 = """Palette: five colours, strictly: obsidian black #171713, sandstone #B6A58A, earth brown #68513D and a muted blue-grey sky #829498. No red or crimson is visible.

Finish: shot on 65 mm colour negative film with a 50 mm lens, deep focus, fine organic grain, soft highlight roll-off, restrained exposure, deep rich blacks that still hold detail. Desaturated environment colours, warm highlights and cool shadows; natural, slightly bronze skin with pores, sweat and imperfections. Painterly in composition and physically real in every surface: weight, dust, wear. Not digital sharpness, no HDR, no glossy rendering, no fantasy sheen, no game look, no beauty retouching."""
SHELL = "a single shell that looks carved from one block of matte black stone, like unpolished basalt"
WHY = "Second pass of the new look, 12 December: the first pass held the {who}, but the armour came out as a medieval knight's plate and the light as a flat blue dusk. I think there are two causes: the face picture was the old night still, so its riveted costume and blue light leaked through; and the words “plates”, “lames” and “breastplate” pull the model toward European plate armour. So the {face} now come{s} from a tight crop of the first pass{poss} head{s}, in daylight with nothing below the collar; the armour is written as one carved shell with no plates in it; and the low sun is made harder."

R01 = f"""# King of Kings · RUN:TIME · R01 · Cael, the identity still

{INTRO}

{WHY.format(who="face", face="face", s="s", poss="'s", s2="")}

Choices of mine, for the author to overrule:
- **The face** from a tight crop of the new look's first pass (job f5c45c1b), uploaded as Image 1 for nothing else.
- **The armour:** one smooth shell that looks carved from a single block of matte black stone like basalt, shaped to the chest and stomach like the torso of an ancient statue, with a high collar to the jaw and two rounded shells over the shoulders like a beetle's closed wing-cases, joined without a seam. No separate plates, bands, rivets or straps. His arms are in the black robe's sleeves.
- **The mantle:** blood-red raw silk from both shoulders, as before; its train is now written lying flat and straight across the stone, three or four times his height, out of frame at the left. The camera is a little above his eye level so the ground behind him shows.
- **Kept:** the bandaged right forearm, the blood near-black; no crown, no helmet.
- **Light:** the sun a hand's breadth above the horizon at frame left, hard and golden, with the right half of his face in cool shadow. Your image 8 (the canyon) is attached for light, colour and finish only.

## References, in this order

1. Cael's head, cropped from the new look's first pass (job f5c45c1b-d683-44cb-b874-4f06129d865b; crop `out/refs/pass7/heads/R01_head.jpg`, Higgsfield upload 3b793800-a482-4470-9df9-062bc1a97162): his face, hair, beard and age only
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 2:3, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The same face, hair and beard as Image 1; the build tall and heavy.
- One carved black shell, not a knight's plate: no bands over the shoulders, nothing on the thighs, no gauntlets; the high collar; black sleeves; the robe to the ground.
- The crimson train lying long and flat across the stone to the left edge; the only red.
- The bare right forearm, bandaged, the stain near-black.
- A hard, warm low sun from the left; the right half of his face in cool shadow; a long shadow to the right; film grain, not a digital finish.

## The prompt

```text
Image 1 is a close crop of this man's head: keep his face, hair, beard and age exactly, and take nothing else from it. Image 2 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no architecture, no carpet.

A full-length editorial portrait of one man, as a still from a monumental epic film, seen from a little above his eye level so the ground behind him shows. He stands upright and still, like a statue, on a flat floor of pale, weathered sandstone, facing the camera, his head turned a few degrees to his right so his eyes look just past the lens, arms at his sides, the whole figure from the top of the hair to the soles of the boots in frame. Behind him there is only open sandstone ground and a muted blue-grey dawn sky, paler and warmer toward a low, flat horizon, with nothing on it.

He is a king at the end of a war, about forty-five, tall, broad and heavy, exhausted but upright, with the face of Image 1: weathered skin bronzed by the sun, with pores, sweat, small old scars, dust and soot in every line; short dark hair greying at the temples; a short dark beard; deep-set grey eyes under a heavy brow; the jaw set.

He wears a long robe of heavy, matte black cloth with long sleeves, which falls straight to the ground like a temple garment. Over it, from the neck to the hips, he wears {SHELL}: smooth and unbroken, sculpted to his chest and stomach like the torso of an ancient statue of a god, the muscles softly modelled in it. A high collar of the same black stone rises from it to his jaw. Over each shoulder sits a smooth, rounded shell of the same black stone, like the closed wing-case of a beetle, flowing out of the torso without a seam. There are no separate plates: no overlapping bands, no segments, no rivets, no straps, no buckles, no ornament and no emblem. It looks less like a blacksmith's work than like sculpture made with a precision no ancient hand had: every edge dead straight or perfectly curved, then scratched, chipped and dusted by long use. Below the hips there is only the black robe.

From both shoulders falls an enormous mantle of heavy blood-red raw silk (#791E17), open at the front so the black shell shows. Behind him it reaches the ground and runs back across the sandstone as one wide, flat train, three or four times his height in length, lying straight on the stone and running diagonally away to the left edge of the frame and out of it. His right sleeve is cut away at the elbow; the forearm is bare and bound from wrist to elbow in grey linen bandage, soaked through with old blood dried near-black, not red. Soft dark leather gloves, the right one cut away at the fingers. Plain black boots. A king of an ancient empire who is also from the future: not a medieval knight, not a science-fiction soldier.

Light: a little after dawn. The sun stands a hand's breadth above the flat horizon far to frame left, warm and golden, low and hard, and rakes across him from the side: the left half of his face is warm and bright, and the right half falls into cool shadow; a thin warm line runs along every left-facing edge of the black stone; the red silk glows where the sun crosses it. The shadows are cool blue-grey and still hold detail. His shadow runs long across the sandstone to the right, three times his height.

{FINISH_PALETTE_R01}

No text, no letters, no watermark, no signature, no logo, no border, no crown, no helmet, no plate armour, no knight's armour, no overlapping bands or lames, no pauldrons, no tassets, no gauntlets, no chain mail, no rivets, no greatcoat, no gold, no jewellery, no weapons, no shield, no banner, no violet, no glowing light, no other people.
```

"""

R04 = f"""# King of Kings · RUN:TIME · R04 · The captain, the standard-bearer and a soldier of the line

{INTRO}

{WHY.format(who="faces", face="faces", s="", poss="'s", s2="")}

Choices of mine, for the author to overrule:
- **Both faces** from tight crops of the new look's first pass (job 1f7d4c2b), side by side in one picture, uploaded as Image 1 for nothing else.
- **The uniform:** the same carved black shell as Cael's (one piece from the neck to the hips, a high collar, rounded shoulder shells like a beetle's wing-cases, no plates, bands or rivets), plainer, over long earth-brown robes that hang straight, with no lapels, buttons or pockets. Soft leather gloves.
- **The soldier of the line:** a closed helmet carved from the same black stone like the head of a statue, with one slit of dark glass, and no visor, hinge or ridge. The rifle is written as “like no rifle of our world”: one straight barrel the length of a spear, a stock in one flowing piece, no bolt, magazine, sling or sights, and a leaf-shaped blade at the muzzle. A tall shield of the same stone.
- **Kept:** the captain's curved blade, the standard-bearer's banner bound in black cloth and cord so no crimson shows, both bare-headed.
- **Light:** the sun a hand's breadth above the horizon at frame left, hard and golden. Your image 8 is attached for light, colour and finish only.

## References, in this order

1. The captain's and the standard-bearer's heads, cropped from the new look's first pass (job 1f7d4c2b-de4b-4741-8619-e0ee88a1e37c; crop `out/refs/pass7/heads/R04_heads.jpg`, Higgsfield upload 39b8e26b-b917-4879-a5db-708aeba150eb): their faces, hair and ages only
2. The author's image 8, the canyon (watermark cropped, Higgsfield upload 252b0d35-54cd-404c-98fe-77e0e4d9d85c): light, sky, colour and photographic finish only

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 3:2, thinking level high, png, one image, the two pictures above as image references. Quoted at 0.75 credits.

## What to look for when it comes back

- The captain's and the standard-bearer's faces as in Image 1.
- One carved black shell on each, not a knight's plate: no bands, no tassets, no gauntlets; robes that hang straight, not greatcoats.
- The soldier's helmet like a statue's head with a slit of dark glass, not a knight's helm; the rifle long, plain and spear-like, not a bolt-action.
- The banner bound in black; no crimson anywhere.
- A hard, warm low sun from the left; long shadows to the right; a blue-grey sky.

## The prompt

```text
Image 1 is two close crops of heads, side by side: on the left the captain, on the right the standard-bearer. Keep their faces, hair and ages exactly, and take nothing else from it. Image 2 is a guide to light, sky, colour and photographic finish only: take nothing else from it, no people, no architecture, no carpet.

A full-length editorial portrait of three soldiers of the same army, as a still from a monumental epic film. They stand upright and still, like statues, side by side on a flat floor of pale, weathered sandstone, a little space between them, all three complete from head to boots, with space above the top of the pole. Behind them there is only open sandstone ground and a muted blue-grey dawn sky, paler and warmer toward a low, flat horizon, with nothing on it.

All three wear the same uniform. Under it, long robes of heavy earth-brown cloth with long sleeves, which hang straight like temple garments, with no lapels, no buttons, no pockets and no belts of pouches. Over the robe, from the neck to the hips, {SHELL}: smooth and unbroken, sculpted to the body like the torso of an ancient statue, with a high collar of the same black stone rising to the jaw, and over each shoulder a smooth, rounded shell of the same stone, like the closed wing-case of a beetle, flowing out of the torso without a seam. There are no separate plates: no overlapping bands, no segments, no rivets, no straps, no buckles, no ornament and no emblem. Every edge is dead straight or perfectly curved, then scratched, chipped and dusted by long use. Soft dark leather gloves and plain black boots.

On the left, the captain of Image 1, facing the camera: about fifty, square-built and upright, clean-shaven, grey hair cropped short, a hard straight mouth, weathered skin bronzed by the sun. His robe falls to the ankle; his uniform is complete and kept in good order. At his left hip, a long curved blade in a plain black scabbard. Bare-headed. He stands at attention.

In the middle, the standard-bearer of Image 1, facing the camera: about eighteen, thin and narrow-shouldered, dark hair, anxious eyes, sweat and dust on his face. His robe falls to the knee over dark wrapped trousers; he wears only the torso shell and the collar, without the shoulder shells. Bare-headed. In his right hand he holds upright a tall pole of black wood, twice his height, with a banner bound tight around its upper half in a sleeve of black cloth and many turns of black cord, so nothing of the banner's colour shows.

On the right, a soldier of the line, turned a quarter toward the other two. His face is hidden by a closed helmet carved from the same matte black stone, smooth and seamless, shaped to the skull like the head of an ancient statue: a rounded crown, cheeks closing to the chin, and one narrow horizontal slit of dark glass across the eyes. It is not a knight's helm: no visor, no hinge, no crest, no ridge, no breathing holes. He wears the full uniform over a robe to the ankle. In his right hand he holds upright at his side, like a spear, a long rifle like no rifle of our world, taller than he is: one slender, perfectly straight barrel of blackened steel; a long, smooth stock of dark wood shaped in one flowing piece; no bolt handle, no magazine, no trigger guard, no sling and no sights; and at the muzzle a long, leaf-shaped blade like an ancient spearhead. In his left hand, resting on the ground, a tall rectangular shield of the same black stone, plain.

Light: a little after dawn. The sun stands a hand's breadth above the flat horizon far to frame left, warm and golden, low and hard, and rakes across them from the side: the left side of each face is warm and bright, and the right side falls into cool shadow; a thin warm line runs along every left-facing edge of the black stone, the blade and the spearhead. The shadows are cool blue-grey and still hold detail. Their long shadows run across the sandstone to the right, three times their height.

{FINISH_PALETTE_R04}

No text, no letters, no watermark, no signature, no logo, no border, no emblems, no crest, no red or crimson cloth visible, no crown, no gold or brass, no plate armour, no knight's armour, no overlapping bands or lames, no pauldrons, no tassets, no gauntlets, no chain mail, no knight's helm, no visor, no rivets, no greatcoats, no coats with lapels or buttons, no cartridge belts, no respirators, no bolt-action rifle, no modern military rifle, no scope, no glowing lights, no violet, no other people.
```

"""

for name, head in (("R01_cael_identity.md", R01), ("R04_captain_and_standard_bearer.md", R04)):
    p = root / name
    t = p.read_text()
    i = t.index("## Take log")
    p.write_text(head + t[i:])
print("ok")
