# King of Kings · RUN:TIME · R15 · The first ship, the reference sheet

The author's prop-reference template (`.claude/skills/cines-engine/assets/ai-film/prop-reference.md`), filled for the first ship, with the title and the palette swapped for this film as the template asks. Asked for by the author on 13 December: "Remember ships... It should use the ship sheets for spatial understanding", then, of the choice between R07 and R11 as they are and a new sheet made first, "B". No ship sheet existed (all 80 uploads and the Visual Bible were searched; the first R07 pass, a four-view sheet of the old design, was removed from the project at the author's request). The sheet is for the retake G5R, where the ship is seen from the side, from above and from behind as it sweeps past and away: one view leaves the model to guess the rest.

Settled by the author (13 December, about 05:10 UTC):
- **The two faces R07 does not show mirror the two it does: eight doubled bands,** the four on the front faces meeting under the front corner, the four on the back faces under the back corner. (Asked: "Mirrored, eight bands" or "Plain stone at the back".)
- **Engine fire in the video only:** the sheet shows no engines; in G5R the orange fire burns from the back corner, opposite the lens. (Asked against engine mouths drawn on the sheet, and no engines at all.)

Corrected after an independent review against the R07 crop (checked by eye and by measurement before changing):
- The lens is on the front corner, the one R07 looks at, in a wedge-shaped niche in the second-lowest step, facing outward; the first draft put it in the centre of the keel. It measures about a fourteenth of the hull's width (180 px of 2,580 px across in the crop), not a twentieth. Its rim is dull dark metal, not silver.
- The bands arch free above the top edge and come down onto the top; they are narrow, and doubled (two strips with a gap). The first draft said they loop down from the top edges and left their number open.
- The hull: square in plan, a thick upper course about a third of its height, then five or six shallow steps to a flat keel about a third as wide as the top; mid-grey stone with a faint warm cast, not dark.
- The view headings now say what each view is (the template's FRONT, SIDE and BACK are the same on a square hull), the sheet asks for five views laid out with grey space between them, and the negatives add a toy or scale model and a second lens.

Choices of mine, for the author to overrule:
- **R07 as it is, not redesigned:** the sheet is made from the cropped R07 (upload 17d5e7c0) and keeps its bands' path. The R07 prompt asked for three straight hoops; the still came back with these arched bands, and the author kept it.
- **Five views:** three-quarter from below (as R07), a level side view, three-quarter from above and behind, straight up from below, and a close detail of the lens.
- **16:9 at 2k**, on grey, as the template asks; never used as a frame.

## References, in this order (1)

1. R07, the first ship, cropped to the ship alone (`out/refs/crop/R07_ship_only.jpg`, Higgsfield upload 17d5e7c0-b2ff-4da1-ba32-86b3d0820487): THE FIRST SHIP

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 16:9, thinking level high, png, one image, with the R07 crop as the image reference (role `image_references`). Quoted at 0.75 credits.

## What to look for when it comes back

- The same ship as R07 in every view: the square stepped hull of weathered mid-grey blocks, the thick upper course, five or six steps to a flat keel; nothing redesigned between views.
- Eight doubled bands, two on each face, each arching free above the top edge; four meeting under the front corner, four under the back corner, at small plates.
- One lens only, on the front corner just above the keel, in its wedge-shaped niche, dark rim.
- Five views on one unbroken mid-grey, not touching, no lines between them, no text or labels.
- No engines, lights, propellers, envelopes, rivets or violet; no people, no scenery; nothing that reads as a model or a toy.

## The prompt

```text
# CROWNFALL: KING OF KINGS — PROP REFERENCE PROMPT

## THE FIRST SHIP

Create a photorealistic film-production prop reference image for:

THE FIRST SHIP, the leading ship of the fleet

This is an EXACT CONTINUITY REFERENCE for the feature film CROWNFALL: KING OF KINGS.

The uploaded reference image is the single source of truth for the ship's design. Do not redesign or reinterpret it. It shows two faces of the ship; the two faces it does not show mirror them, as described below.

This is not advertising photography.
This is not a product commercial.
This is not stylized concept art.

The primary goal is to establish one specific physical object that can remain visually identical across multiple scenes, camera angles, lighting conditions, and generated video clips.

---

# PROP IDENTITY

PROP:
One colossal flying ship, the leading ship of a fleet: the exact ship of the uploaded reference image.

OWNER / USER:
The fleet built by two powers together.

STORY PERIOD:
A timeless age, ancient and futuristic at once.

COUNTRY / REGION:
A dust-coloured world of plains and bare mountains.

FUNCTION:
A vessel that crosses from orbit to the surface and hangs over the land, as heavy as a mountain.

STORY FUNCTION:
It arrives over a kingdom destroyed in one night. It must read as an ancient temple that flies, never as a sleek spaceship or an airship.

The object should feel like a real physical thing that existed before the camera arrived.

It must not look artificially designed to communicate symbolism.

---

# CORE DESIGN

Establish one exact design: the design of the uploaded reference image.

OBJECT TYPE:
A flying hull of stone and silver.

OVERALL SHAPE:
A stepped temple turned upside down, square in plan, flat and level on top. A thick upper course with straight vertical sides, about a third of the hull's height; below it five or six shallow steps, each a thin projecting ledge over a recessed course, each set in from the one above it on all four sides, down to a flat keel about a third as wide as the top.

PROPORTIONS:
Much wider than it is deep: about three times as wide as it is tall from its flat top to its keel.

DIMENSIONS / SCALE:
Colossal: about two kilometres from side to side.

PRIMARY COLOR:
Weathered mid-grey stone with a faint warm cast, as in the reference image.

SECONDARY COLOR:
Polished silver, dulled by age.

CONSTRUCTION:
Built of great rectangular stone blocks laid in courses like ancient masonry, with fine joints, seamless at a distance.

DISTINCTIVE GEOMETRY:
The four-sided stepped underside; the narrow doubled silver bands that arch free above the top edges and run down the faces to meet beneath the keel, exactly on their path in the reference image; the one round lens on the front corner, just above the keel.

The silhouette must be immediately recognizable from multiple angles.

Do not redesign the object between views.

---

# MATERIAL LOCK

PRIMARY MATERIAL:
Weathered stone in large cut blocks.

SECONDARY MATERIAL:
Polished silver metal in narrow flat bands.

SURFACE FINISH:
The stone matte, scored, cracked and dusted like old monuments; the silver smooth, polished, dulled and lightly scratched.

TEXTURE:
Rough cut stone with fine cracks and chipped block edges; smooth metal.

TRANSPARENCY / OPACITY:
All opaque except the lens, which is thick clear glass.

REFLECTIVITY:
The stone does not reflect; the silver gives soft long highlights; the lens reflects softly.

EDGE CHARACTER:
Block edges slightly worn and chipped; the bands' edges clean and rounded.

Materials must behave physically correctly.

Do not substitute materials.

---

# COLOR LOCK

Exact object color:

Weathered mid-grey stone with a faint warm cast for the whole hull; polished silver for the bands; dull dark metal for the lens's rim and the bands' plates; clear glass for the lens.

Maintain the same color across all views.

Color response should remain physically believable under neutral reference lighting.

If the prop belongs naturally within the film's palette, favor:

- obsidian black #171713
- sandstone #B6A58A
- muted blue-grey #829498
- earth brown #68513D

However:

DO NOT force the film's palette onto an object that should naturally be another color.

Object credibility comes first. No red, no green, no violet anywhere on the ship.

---

# AGE + CONDITION

The prop is:

Ancient and long in service, worn by time, sound in every part.

Specify physical history:

- fine cracks across the faces of the blocks
- block edges chipped and softened
- dust settled on the upper faces of each step
- the silver bands dulled, with fine scratches

Wear must be subtle and physically plausible.

The object must not appear artificially distressed.

---

# UNIQUE IDENTITY MARKERS

Preserve these exact identifying features:

1. The square plan and the stepped underside: the thick upper course, then five or six shallow steps down to a flat keel, the same on all four sides.
2. Eight narrow doubled silver bands, two on each face, as in the reference image: each arches free above the top edge and runs down its face standing clear of the stone. The four on the two front faces meet beneath the front corner of the keel; the four on the two back faces meet beneath the back corner.
3. One round lens of clear glass in a thick dull dark metal rim, on the front corner only, just above the keel, recessed in a wedge-shaped stone niche.
4. The flat, level top.

These details distinguish this specific prop from generic versions of the same object.

These markers must survive every later generation.

---

# COMPONENT GEOMETRY

Define important components individually.

## COMPONENT 1 — THE HULL

Shape:
A square stepped temple turned upside down, flat on top: the thick upper course, then five or six shallow steps down to a flat keel about a third as wide as the top.

Position:
The whole body of the ship.

Material:
Weathered stone in large cut blocks.

Color:
Mid-grey with a faint warm cast.

Scale:
About two kilometres from side to side.

## COMPONENT 2 — THE SILVER BANDS

Shape:
Eight doubled bands, each two parallel narrow flat strips with a thin gap between them. On each face, one band near the front or back corner and one near the far end of that face. Each rises in a free-standing rounded arch well above the top edge, with open air beneath the arch, and comes down onto the flat top; at its other end it runs down the face, standing clear of the stone, and curves in under the hull. The four bands of the two front faces meet at a small rectangular metal plate beneath the front corner of the keel, directly below the lens, exactly as in the reference image. The four bands of the two back faces mirror them and meet at a matching plate beneath the back corner.

Position:
Outside the hull, standing a little off its surface.

Material:
Polished silver metal.

Color:
Dulled silver.

Scale:
Slender against the hull: each strip about as wide as a city street.

## COMPONENT 3 — THE LENS

Shape:
One large round lens of thick clear glass in a thick circular rim of dull dark metal.

Position:
On the front corner of the hull, the corner the reference image looks at, set into the second-lowest step just above the keel, facing outward and slightly down along that corner, recessed in a wedge-shaped stone niche, wider at the top, with slanted sides. There is no lens on any other corner.

Material:
Clear glass, dull dark metal rim.

Color:
Clear, reflecting softly; unlit.

Scale:
About a fourteenth of the hull's width.

Maintain the exact spatial relationship between components.

No component may move, disappear, duplicate, or change design between views.

---

# SCALE REFERENCE

The object must maintain believable real-world scale.

APPROXIMATE DIMENSIONS:

HEIGHT:
About 700 metres from the flat top to the keel.

WIDTH:
About 2 kilometres.

DEPTH:
About 2 kilometres (square in plan).

WEIGHT / PHYSICAL FEEL:
As heavy as a mountain; it moves slowly and silently.

If relevant, communicate scale through neutral visual presentation rather than adding random objects.

Do not accidentally enlarge or miniaturize the prop.

---

# FUNCTIONAL STATE

Default reference state:

Hanging still and level, the lens unlit, nothing lit anywhere on the ship.

The reference establishes the object's DEFAULT physical state.

---

# REFERENCE-SHEET COMPOSITION

Create a clean multi-view production reference showing the SAME EXACT PROP.

Five views in all on one 16:9 sheet: View 1 large at the left; Views 2 to 5 smaller in a two-by-two grid at the right; each view with clear grey space around it, none touching or overlapping another.

## VIEW 1 — HERO 3/4 FROM BELOW

Primary identifying view.

Show the complete object.

The three-quarter view of the reference image: from below, looking up at the front corner, the lens corner.

Clearly establish:

- silhouette
- proportions
- primary materials
- major identifying features

---

## VIEW 2 — LEVEL SIDE VIEW

Seen level and square onto one face, the front corner at the right end.

Minimal perspective distortion.

Show the profile: the thick upper course, the steps narrowing to the keel, the band arches standing above the top line, the lens seen at an angle at the lower right.

---

## VIEW 3 — THREE-QUARTER FROM ABOVE AND BEHIND

Exact same object.

Looking down at the back corner, the one opposite the lens.

Show:

- the flat top
- the bands' arches rising above the top edges and coming down onto the top
- the steps falling away below

---

## VIEW 4 — STRAIGHT UP FROM BELOW

Exact same object.

Looking straight up: the steps as nested squares around the keel, the bands converging to their two plates beneath the front and back corners of the keel, the lens on the front corner seen almost edge-on.

---

## VIEW 5 — LENS DETAIL

A close detail of the front corner just above the keel: the round clear lens, its thick dull dark rim, the wedge-shaped stone niche, and the bands meeting at their plate below it.

The detail must belong to the exact same object.

---

# BACKGROUND LOCK

Use a plain neutral mid-grey seamless background.

Approximately:

#808080

No environmental context.

No sky, no clouds, no ground, no planet.

No people.

No unrelated objects.

No decorative background.

The prop must be easy to isolate and reference later.

---

# LIGHTING LOCK

Neutral soft studio reference lighting.

LOW CONTRAST.

Use:

- broad diffused source
- gentle fill
- realistic material response
- readable dark surfaces
- controlled highlights on the silver

The purpose is to reveal physical construction.

No dramatic cinematic lighting.

No colored light.

No hard spotlight.

No glossy commercial beauty lighting.

---

# CAMERA / OPTICAL REFERENCE

Natural perspective.

Approximately 50–85mm equivalent perspective.

Keep geometry accurate.

Entire object readable and in focus.

Avoid wide-angle distortion.

Avoid exaggerated perspective.

This is primarily an IDENTITY REFERENCE.

---

# PHOTOREALISM LOCK

Photorealistic physical object.

Maintain:

- realistic materials
- real masonry joints between the blocks
- realistic edge thickness
- believable construction
- correct reflections
- appropriate surface imperfections

It must look physically real, as if built.

No concept-art abstraction.

---

# IDENTITY CONSISTENCY — ABSOLUTE LOCK

EVERY VIEW DEPICTS THE EXACT SAME PHYSICAL OBJECT.

Maintain exactly:

- shape
- proportions
- dimensions
- materials
- colors
- the number and path of the silver bands
- the one lens and its position on the front corner
- wear
- cracks

Think of the ship as one object being rotated in front of the camera.

Not several similar objects.

---

# PHYSICS LOCK

Maintain:

- realistic material thickness
- the bands standing rigid and evenly off the hull
- correct transparency in the lens
- correct reflections
- correct structural rigidity

The object's physical behavior must match its real material.

---

# CONTINUITY LOCK

This image becomes the authoritative reference for the ship's:

- identity
- silhouette
- dimensions
- proportions
- construction
- color
- materials
- bands
- lens
- wear

Every future CROWNFALL: KING OF KINGS scene containing this ship should preserve these properties.

Lighting and physical orientation may change later.

THE OBJECT ITSELF DOES NOT.

---

# NEGATIVE LOCK

Avoid:

- alternate designs between views
- different colors between views
- different proportions
- material changes
- duplicated components, a second lens
- missing components
- floating pieces
- impossible construction
- a miniature, a scale model or a toy
- engines, exhausts, thrusters, propellers, wings, canvas envelopes, balloons
- rivets, pipes, antennae, weapons
- lights, glowing parts, violet light
- sleek spaceship design, airship design
- glossy advertising aesthetic
- dramatic reflections
- dramatic cinematic background
- environmental scene
- people, figures
- labels, logos, text, numbers, measurements, typography
- divider lines, borders, frames or panels between views; views touching or overlapping
- generic AI redesign
- stylization
- concept art
- cartoon
```

## Take log

- Sheet: job 9bf323b3, 0.75 credits, made on "Sure". Its straight-up view lost the lens, so that view was painted out for free (upload f88fbd17).
- G5R on this sheet: job f5895d68, made on "Yes, make G5R". The ship in it follows the sheet: a dark keel with banded hoops arching above it. Its shot 2 kept the reference video's station, which was removed for free, and three copies of the ship were added at the author's word (see `tools/g5r_free_edit/`).
