# SISYPHUS · R01 · The boulder: prop reference sheet · one still

This is the film's one recurring object, seen from four sides on mid-grey: the challenge's clay ball turned into the stone Sisyphus pushes. It is made from the clay image, so the shape the film opens on is the shape he pushes. Every live take with the stone carries it (V02, V03, V04, V05, V09 if the node takes references, V12). The ink sheet (R06) takes its silhouette from it. Written on the author's prop-reference template, with YELLOW's locks swapped for this film's bible (`design/BIBLE.md` §2 and §4).

Choices of mine, for the author to overrule:
- **Made from the clay image (@Image 1)**, not from words alone. The template asks for one exact object, and the film's promise is that this is the same ball.
- **Size: about 2 m across**, its top a head above him (`BIBLE.md` §4). The sheet shows no man and no object for scale. Scale comes only from the size of its pits and grains, as the template asks.
- **The stone:** fine-grained rust-red sandstone, dry and dusty, with no veins, moss or carving. The clay's thumb-pressed facets become weathered planes. The shallow dent on its upper right is kept as its one identity marker.
- **The sheet's light is brightest from upper left.** It stays neutral and soft, as the template asks, but comes from the same side as the film's sky, so later takes do not have to relight the stone.
- **Layout:** five areas on one 16:9 sheet: three views on the top row, the back view and one detail on the bottom row. No labels.
- **The template's lists:** where its example lists were about phones and coats, they are replaced with examples for a stone. Its manufacturing words (seams, hinges, controls, logos, hardware) are replaced with their stone equivalents, so the model is not asked to add them. Two sections that cannot apply to a stone say "None" in one line.

## References, in this order (1)

1. @Image 1: the challenge's clay image, untouched (`out/source/clay.png`, 1536×864): the shape, the dent and the hue.

## Settings

Weave image node · the picker's strongest model that takes an image reference (Nano Banana Pro or GPT Image, whichever Weave offers) · 16:9 landscape sheet · the highest resolution offered · one candidate.

## What to look for when it comes back

- **Silhouette:** in the front view, the clay ball's outline. Slightly wider than tall, a soft flat at the base, the shallow dent on the upper right. It must not be a perfect sphere, an egg or a pebble.
- **Colour:** Clay #B86A51 on the lit upper left, Rust #9C4C39 in shade, pale dust only in the hollows. It must not be orange, pink, brown-grey or glossy.
- **Material:** dry sandstone with small pits and a few hairline cracks. No veins, moss, lichen, carvings, polish or wet look.
- **The same object in all four views:** the dent appears where the rotation puts it, and the flat base is at the bottom in every view.
- **Nothing else on the sheet:** no text, no labels, no hands, no ground other than a soft contact shadow on #808080.

## The prompt

```text
# SISYPHUS — PROP REFERENCE PROMPT

## THE BOULDER

Create a photorealistic film-production prop reference image for:

THE BOULDER — a single weathered rust-red sandstone boulder, made from the exact shape of the clay ball in @Image 1

This is an EXACT CONTINUITY REFERENCE for the short film SISYPHUS.

This is not advertising photography.
This is not a product commercial.
This is not stylized concept art.

The primary goal is to establish one specific physical object that can remain visually identical across multiple scenes, camera angles, lighting conditions, and generated video clips.

---

# PROP IDENTITY

PROP:
One large natural boulder of fine-grained rust-red sandstone, whose shape is exactly the clay ball in @Image 1: the same silhouette, the same shallow dent on its upper right, the same thumb-pressed facets, now weathered rock.

OWNER / USER:
Sisyphus, the man condemned to push it up a barren mountain forever. He is not in this image.

STORY PERIOD:
Timeless. No sign of any historical period.

COUNTRY / REGION:
No real place. One ancient, barren, ash-grey mountain.

FUNCTION:
A rock. It does nothing; it is pushed uphill and it rolls down.

STORY FUNCTION:
The weight of the whole film. The same stone opens the film as clay, is pushed, falls and waits again at the foot of the slope. It is not a villain and not a symbol made visible: it is just a very heavy stone.

The object should feel like a real physical item that existed before the camera arrived.

It must not look artificially designed to communicate symbolism.

---

# CORE DESIGN

Establish one exact design.

OBJECT TYPE:
A natural boulder, roughly round, worn by rolling.

OVERALL SHAPE:
An imperfect sphere, exactly the outline of the clay ball in @Image 1: slightly wider than tall, a soft flat at its base where it rests, a shallow dent on its upper right, broad shallow facets over the whole surface where the clay was pressed by thumbs, now worn planes of stone.

PROPORTIONS:
Width about 1.08 times its height. Depth about the same as its width. The flat at the base is about a third of its width.

DIMENSIONS / SCALE:
About 2.0 m across: taller than a man's head if a man stood beside it. Its size is read from its surface grain, its pits and its contact shadow, not from any added object.

PRIMARY COLOR:
Weathered rust-red: Clay #B86A51 on the lit upper left, turning to Rust #9C4C39 on the shaded lower right.

SECONDARY COLOR:
Pale grey-buff dust settled in the pits, cracks and hollows; a slightly darker rust where the surface is worn smooth by rolling.

CONSTRUCTION:
One solid piece of stone. No joins, no layers that split it, no hollow.

DISTINCTIVE GEOMETRY:
The shallow dent on the upper right (as in @Image 1), the soft flat at the base, and the faceted, hand-pressed planes that break up the curve, so it never reads as a machined ball.

The silhouette must be immediately recognizable from multiple angles.

Do not redesign the object between views.

---

# MATERIAL LOCK

PRIMARY MATERIAL:
Fine-grained rust-red sandstone.

SECONDARY MATERIAL:
Dry pale dust from the mountain, lodged in the hollows.

SURFACE FINISH:
Matte, dry, weathered. Slightly smoothed on the faces that touch the ground when it rolls.

TEXTURE:
A fine sandy grain everywhere; small pits a few millimetres to two centimetres across; a few thin hairline cracks; the broad shallow facets of the clay's thumb-marks, softened by weather.

TRANSPARENCY / OPACITY:
Fully opaque.

REFLECTIVITY:
None to speak of: a dry stone with no shine, no specular highlight, no wet look.

EDGE CHARACTER:
No edges: rounded, soft transitions between facets; the outline is a slightly uneven curve.

Materials must behave physically correctly.

Examples:

- dry fine-grained sandstone
- weathered rock surface
- settled mountain dust
- hairline cracks in stone
- surfaces worn smooth by rolling

Do not substitute materials.

---

# COLOR LOCK

Exact object color:

Warm rust-red sandstone. Clay #B86A51 on the lit upper left, Rust #9C4C39 in the shade on the lower right, pale grey-buff dust in the hollows. The warm red-brown hue of the clay in @Image 1 is kept.

Maintain the same color across all views.

Color response should remain physically believable under neutral reference lighting.

If the prop belongs naturally within SISYPHUS's palette, favor:

- Clay #B86A51
- Rust #9C4C39
- Ash #797B76 (only as dust)
- Slate #494E4B (only in the deepest pits)

However:

DO NOT force the palette onto the stone beyond what weathered sandstone naturally is.

Object credibility comes first.

---

# AGE + CONDITION

The prop is:

Ancient and heavily used: it has been rolled up and down the same slope for a very long time.

Specify physical history:

- the faces that roll on the ground are slightly smoother and a touch darker than the rest
- fine dust packed into every pit and crack
- a few small chips and hairline cracks, none of them a break
- softened, rounded facets where the clay's thumb-marks were

Examples:

- grit worn smooth on the rolling faces
- dust lodged in pits
- small chipped spots
- hairline weathering cracks
- softened facets

Wear must be subtle and physically plausible.

The object must not appear artificially distressed.

---

# UNIQUE IDENTITY MARKERS

Preserve these exact identifying features:

1. The shallow dent on the upper right, exactly where the clay ball in @Image 1 has it.
2. The soft flat at the base on which it rests.
3. The slightly uneven, faceted outline: a little wider than tall, never a perfect sphere.
4. The warm rust-red colour with pale dust in the hollows.

These details distinguish this specific prop from generic versions of the same object.

Examples:

- the dent's position and depth
- the flat base's size
- the facet pattern across the front
- a hairline crack crossing the lower left
- the dust pattern in the hollows

These markers must survive every later generation.

---

# COMPONENT GEOMETRY

Define important components individually.

## COMPONENT 1 — THE MASS

Shape:
The imperfect, faceted sphere described above.

Position:
The whole object.

Material:
Fine-grained rust-red sandstone.

Color:
Clay #B86A51 to Rust #9C4C39.

Scale:
About 2.0 m across.

## COMPONENT 2 — THE DENT

A shallow, broad hollow on the upper right of the front view, about a quarter of the stone's width, as in @Image 1; dust gathered at its lowest point.

## COMPONENT 3 — THE FLAT BASE

A soft flat at the bottom, about a third of the stone's width, slightly smoother and darker from resting and rolling; the stone sits on it without rocking.

Maintain the exact spatial relationship between components.

No component may move, disappear, duplicate, or change design between views.

---

# SCALE REFERENCE

The object must maintain believable real-world scale.

APPROXIMATE DIMENSIONS:

HEIGHT:
About 1.85 m

WIDTH:
About 2.0 m

DEPTH:
About 1.95 m

WEIGHT / PHYSICAL FEEL:
Several tonnes. It feels immovable: it presses into the ground and its contact shadow is dark and tight.

If relevant, communicate scale through neutral visual presentation rather than adding random objects.

Do not accidentally enlarge or miniaturize the prop.

---

# FUNCTIONAL STATE

Default reference state:

At rest on its flat base, dry, dust in the hollows, nothing touching it.

Examples:

BOULDER:
resting on its flat base

SURFACE:
dry, never wet

DUST:
settled in the hollows, not blowing

The reference establishes the object's DEFAULT physical state.

---

# MOVING / FUNCTIONAL PARTS

None: one solid stone with no parts; it only rolls as a whole, and rests on its flat base.

---

# SCREEN / DISPLAY LOCK

None: not an electronic object.

---

# REFERENCE-SHEET COMPOSITION

Create a clean multi-view production reference showing the SAME EXACT PROP.

One 16:9 landscape sheet in two rows. Top row, left to right: VIEW 1, VIEW 2, VIEW 3. Bottom row: VIEW 4 and the DETAIL VIEW. Views 1 to 4 at the same scale, each stone resting on its own soft contact shadow, the stones in each row on one shared baseline. No lines, frames or labels between the areas.

## VIEW 1 — HERO 3/4

Primary identifying view.

Show the complete object.

Natural three-quarter angle, from slightly above, seen from the front-left.

Clearly establish:

- silhouette
- proportions
- primary materials
- major identifying features

---

## VIEW 2 — FRONT

Straight-on view, exactly as the clay ball is seen in @Image 1.

Minimal perspective distortion.

Clearly show the object's face/front geometry: the outline, the dent on the upper right, the flat base.

---

## VIEW 3 — SIDE

Exact same object, turned 90 degrees.

Clear profile.

Show:

- thickness
- depth
- the flat base in profile
- the edge of the dent where it turns out of view
- the facets in profile

---

## VIEW 4 — BACK

Exact same object, turned 180 degrees.

Show rear construction and identifying details: the far side's facets and cracks, the flat base, the dent now hidden on the far side.

---

# OPTIONAL DETAIL VIEW

If useful, include a close detail showing the prop's most important continuity marker:

The dent on the upper right and the surface around it: the sandy grain, the small pits, the dust settled in the hollow, a hairline crack.

Examples:

- the dent and its dust
- the flat base where it touches the ground
- the grain and pits at actual size

The detail must belong to the exact same object.

---

# BACKGROUND LOCK

Use a plain neutral mid-grey seamless background.

Approximately:

#808080

No environmental context.

No table unless structurally necessary.

No hands.

No character holding the object.

No unrelated accessories.

No decorative background.

The prop must be easy to isolate and reference later.

---

# LIGHTING LOCK

Neutral soft studio reference lighting, brightest from the upper left.

LOW CONTRAST.

Use:

- broad diffused source from the upper left
- gentle fill
- soft contact shadow falling down and to the right
- realistic material response
- readable dark surfaces
- controlled highlights

The purpose is to reveal physical construction.

No dramatic cinematic lighting.

No colored light.

No hard spotlight.

No glossy commercial beauty lighting.

---

# CAMERA / OPTICAL REFERENCE

Natural perspective.

Approximately 50mm full-frame equivalent perspective, at the stone's mid-height.

Keep geometry accurate.

Moderate depth of field.

Entire object readable.

Avoid extreme shallow focus.

Avoid wide-angle distortion.

Avoid exaggerated perspective.

This is primarily an IDENTITY REFERENCE.

---

# PHOTOREALISM LOCK

Photorealistic physical object.

Maintain:

- realistic sandstone grain
- real weathering
- realistic pits and hairline cracks
- believable weight and solidity
- no false reflections
- correct contact shadows
- appropriate surface imperfections

It must look like a real stone that has lain on a mountain for a very long time.

No concept-art abstraction.

---

# IDENTITY CONSISTENCY — ABSOLUTE LOCK

EVERY VIEW DEPICTS THE EXACT SAME PHYSICAL OBJECT.

Maintain exactly:

- shape
- proportions
- dimensions
- material
- colors
- the dent
- the flat base
- the facets
- wear
- cracks
- the dust pattern

Think of the prop as one object being rotated in front of the camera.

Not several similar objects.

---

# PHYSICS LOCK

Maintain:

- realistic gravity: it rests on its flat base and presses into the ground
- realistic solidity: it does not flex, dent or squash
- correct contact shadow under its base
- no reflections
- dust that lies still in the hollows

The object's physical behavior must match its real material.

---

# CONTINUITY LOCK

This image becomes the authoritative reference for the prop's:

- identity
- silhouette
- dimensions
- proportions
- the dent
- the flat base
- color
- material
- wear
- unique identifying details

Every future SISYPHUS scene containing this prop should preserve these properties.

Lighting and physical orientation may change later.

THE OBJECT ITSELF DOES NOT.

---

# NEGATIVE LOCK

Avoid:

- alternate designs between views
- different colors between views
- different proportions
- material changes
- a perfect sphere
- an egg shape
- a flat pebble shape
- veins of another colour
- moss, lichen or plants
- carvings, symbols or chisel marks
- a wet or polished surface
- a second stone
- floating pieces
- oversized object
- miniature object
- glossy advertising aesthetic
- luxury product photography
- dramatic reflections
- extreme depth of field
- dramatic cinematic background
- environmental scene
- random hands
- random characters
- random accessories
- random labels
- random logos
- unnecessary typography
- generic AI redesign
- stylization
- concept art
- cartoon
- clay or plasticine look: it is stone now
```

## Take log

- t1:
