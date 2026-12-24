#!/usr/bin/env python3
"""One-off: write the four environment packages from one copy of the author's template.
The .md files it writes are the source of truth afterwards; edit them, not this."""
from pathlib import Path

OUT = Path("/home/user/cines-engine/ai-film/princes-without-kingdoms/prompts/refs")


def bullets(xs):
    return "\n".join(f"- {x}" for x in xs)


PROMPT = """# CROWNFALL: PRINCES WITHOUT KINGDOMS — ENVIRONMENT REFERENCE PROMPT

## {name}

Create a photorealistic cinematic environment reference image for {name}.

This is a FILM PRODUCTION LOCATION REFERENCE, not concept art, not an architectural visualization, not advertising photography.

The environment must feel physically real, inhabited, spatially coherent, and suitable for repeated use as a continuity reference across multiple generated film shots.

THE LIGHT COMES FIRST. {light_first}

There are no people anywhere in this image. {empty}

---

# LOCATION IDENTITY

LOCATION:
{location}

WORLD / REGION:
{region}

SETTING:
{setting}

TIME PERIOD:
{period}

SOCIAL / ECONOMIC CHARACTER:
{social}

OVERALL FEEL:
{feel}

The location should feel like a place that existed before the camera arrived.

It must not feel production-designed for symbolism.

---

# SPATIAL GEOGRAPHY

Establish clear, believable geography.

Include:

{geography}

The geography must be easy to understand and remain reproducible from different camera angles.

Do not create impossible architecture.

Do not create furniture that blocks basic movement.

Do not create a room that changes scale from one side to another.

---

# ARCHITECTURE

Preserve believable architecture appropriate to:

- the world it stands in
- the age of the building
- who built it and who uses it
- function
- climate

Specify:

WALLS:
{walls}

CEILING:
{ceiling}

FLOOR:
{floor}

WINDOWS:
{windows}

DOORS:
{doors}

TRIM / MOULDING:
{trim}

FIXTURES:
{fixtures}

The architecture is monumental and plain: ancient and futuristic at once, cut and joined with machine precision and then worn by centuries of use. One pure form at colossal scale. No ornament.

---

# MATERIALS + TEXTURE

Use tactile, photorealistic materials.

{materials}

Surfaces should contain subtle wear.

Nothing should look freshly generated, pristine, glossy, or showroom-perfect unless story requires it.

---

# PRODUCTION DESIGN

Include only story-relevant objects.

PRIMARY OBJECTS:

{primary}

SECONDARY LIVED-IN DETAILS:

{secondary}

Objects should feel casually accumulated over time.

Avoid excessive dressing.

Avoid obvious symbolic props unless specifically requested.

The environment should remain visually usable for performance.

---

# COLOR IDENTITY

{colour_head}

Permanent palette of this world:

{palette}

For this environment specifically:

DOMINANT:
{dominant}

SECONDARY:
{secondary_colour}

ACCENT:
{accent}

NEUTRALS:
{neutrals}

The palette should be FELT rather than loudly displayed.

Never neon.

Never radioactive.

Never generic teal-and-orange cinema grading.

---

# LIGHTING DESIGN

ONE LIGHT PLAN.
DEEP SHADOW THAT STILL HOLDS DETAIL.

Primary motivated source:

{light_primary}

Secondary motivated source:

{light_secondary}

Maintain:

- light that belongs to the place and comes from where its source stands
- natural falloff into darkness
- most of the frame in shadow, with detail still readable in it
- gentle highlight roll-off
- realistic practical-light behavior
- believable exposure

{light_not}

No beauty lighting.

No hard artificial key unless story requires it.

No exaggerated rim light.

No glossy commercial lighting.

---

# CAMERA / OPTICAL LANGUAGE

CAMERA:
large-format digital cinema camera, printed to film

ASPECT RATIO:
21:9

LENS CHARACTER:
spherical prime, a moderate wide angle of about 28 mm, deep focus, verticals upright

Maintain:

- dimensional space
- moderate microcontrast
- smooth highlight roll-off
- deep shadows that still hold detail
- fine photochemical grain
- restrained, natural colour
- natural textures

The environment should look like a frame from the film, not a location catalogue.

---

# COMPOSITION

Create a useful master environment reference.

{view}

Prefer:

- wide view
- clear geography
- human eye-level perspective: the camera stands on the floor at the eye height of a standing person, level
- enough negative space to understand circulation
- major architectural anchors visible simultaneously

Do not use an extreme cinematic angle that hides geography.

The image must be useful later for generating:

- wides
- mediums
- close-ups
- reverse angles
- entrances
- exits

---

# ATMOSPHERE

Atmosphere:

{atmosphere}

Atmosphere must emerge from physical conditions, not digital effects.

---

# REALISM LOCK

Photorealistic.

Physically believable.

Architecturally coherent.

Credible for its world.

Lived-in.

Monumental in scale, understated in detail.

The scale must read as real: {scale} It must not look like a miniature, a scale model or a render.

Monumental architecture is required here. It is the work of engineers, not of magic: no fantasy spires, no ornament, no floating structures.

No impossible reflections.

No floating props.

No warped furniture.

No excessive depth-of-field blur that hides the location.

---

# CONTINUITY LOCK

The final environment must establish a stable reference for:

- architecture
- room dimensions
- major furniture
- doors
- windows
- practical lights
- material palette
- object positions
- camera geography

Future generations should be able to reproduce this exact location.

---

# NEGATIVE LOCK

Avoid:

- people, figures, silhouettes, faces, statues
- text, letters, numbers, signage, watermark, logo, border
{negative}
- generic AI interiors
- luxury redesign
- excessive décor
- glossy architectural visualization
- showroom cleanliness
- extreme HDR
- oversaturation
- neon
- cyberpunk lighting
- random signage
- impossible room proportions
- duplicated furniture
- floating objects
- distorted architecture
- fisheye
- concept-art or matte-painting look"""

DOC = """# Princes Without Kingdoms · {code} · {title}, the environment master

The author, 15 December, with three pictures of the scale they want: "This is the kind of architecture I'm. Looking in this 2mins movie... I want it to be so damn beautiful... Like futuristic and ancient... And pls dint use any of the image in the pdf for reference to generate any scene or stills".

One master still of {title_plain}, with no people in it, made before any first frame so that every shot set there takes its background, its materials and its light from one place. It is not a shot of the film.

Not made. Waits for the author's go.

Choices of mine, for the author to overrule:
{choices}
- **No picture is attached.** No plate from the PDFs, and none of the three pictures the author sent: two of those are frames from someone else's film, so they were studied for scale, darkness and one hard light, and nothing in them is copied.
- **No people.** {seat} gives the scale. A small figure in a wide would be a different still, and would break the bible's "waist-up or tighter".
- **It states the light before anything else,** because Nano Banana 3 set its own soft light on three of the four casting stills.
- **The author's environment template is kept section for section.** Changed for this film: the palette, the light and the camera, as the template's header asks; "COUNTRY / REGION" reads "WORLD / REGION"; the lines that asked for "ordinary and regionally credible" architecture and "No fantasy architecture unless explicitly required" now ask for monumental architecture, because the author asked for it; "Understated" reads "Monumental in scale, understated in detail"; "dramatic concept-art composition" reads "concept-art or matte-painting look". Added: the light stated first, no people, and a line that the scale must read as real.
- **The prompt is long** ({chars:,} characters; the longest casting prompt was 4,181). Untried at this length on this model.

## References (0)

None. Text only.

## Settings

- Higgsfield `nano_banana_3`, resolution 2k, aspect 21:9, thinking level high, png, one image, no image references, into the project "WCC#8 · Osita Miles" (folder 28fc854f-07cf-44e1-bcda-3f6df00f73d9). Quoted at 0.75 credits (15 December).

## What to look for when it comes back

{look}

## The prompt

```text
{prompt}
```

## Take log

None yet.
"""

WORLDS = [
    dict(
        file="ENV_korvenia.md", code="E01", title="Korvenia, the listening room",
        title_plain="the Lover's room in Korvenia",
        seat="One empty chair",
        choices=[
            "**The form is a circle, and it is my invention.** Your files give Korvenia one line, \"beneath a violet eclipse\", and the bible gives the room an oil lamp and a violet edge on her braids. I made the room tall and bare with one round window nine metres across, the eclipse hanging inside it over the city's terraces. Tell me what you see instead and I rewrite it.",
            "**The window is behind her chair,** so that in her close-ups the eclipse is the soft violet ring behind her head and the reason for the violet edge.",
            "**Two lights, as the bible has them:** the lamp and the eclipse. Her casting still came back lit by daylight from a window; this prompt says three times that the sky is dark.",
            "**The horn is drawn small,** as part of the room. Its own close reference comes with the hands and props.",
        ],
        look=[
            "Is it beautiful: one dark room, one perfect stone circle, the black sun and its thin violet ring inside it, one warm point of lamp light.",
            "Only two lights: lamp gold near the table, dim violet from behind. No daylight, no blue, no white.",
            "The scale reads as real: the chair small under the window, the wall two metres thick. Not a model.",
            "The chair is empty. No people, no text.",
            "The terraces below in silhouette; at most a few pinpoint lamps.",
            "The table in the left third, the door in the right wall, clear floor to walk.",
        ],
        p=dict(
            name="KORVENIA — THE LISTENING ROOM",
            light_first="Two sources and nothing else. One small oil lamp on the table: a low, warm gold flame that lights only the table, the chair and a few steps of floor around them. And the eclipse outside the round window: a dim violet light from behind, no brighter than a full moon, that lays a faint violet shape on the floor and a thin violet edge on the back of the chair and the rim of the brass horn. The sky is dark. There is no daylight, no white or blue light from the window, no light from above and no other lamp. Most of the room is in warm darkness.",
            empty="The one chair is empty.",
            location="Korvenia. A private listening room high in the terraced city, during a total eclipse.",
            region="Korvenia: a city of stepped stone terraces under a violet eclipse.",
            setting="a private room in an old house of rank, kept for one person to sit and listen",
            period="an older age of this world. The city is ancient and machine-cut; the things in the room are antique and made by hand: oil light, brass, wax recordings.",
            social="an old family, comfortable once; nothing new has come into this room for forty years",
            feel="private, warm, still, kept, a little worn; a room someone has sat in every evening of a long life",
            geography=bullets([
                "the room is a tall plain box of stone, about twelve metres wide, twelve deep and twelve high",
                "the far wall, facing the camera, holds one enormous round window about nine metres across, its lowest point one step above the floor; it is the only opening in that wall",
                "through the round window: the eclipse, a black disc ringed by a thin violet-white corona, hanging inside the circle above its centre, in a dark violet-black sky",
                "below the eclipse, the stepped terraces of the city fall away in black silhouette, with at most a few pinpoint lamps far below",
                "a low round table stands in the left third of the frame, three metres in front of the window",
                "on the table: a small brass horn player, and an oil lamp on the table's right side",
                "one high-backed chair stands at the table's left, turned three-quarters toward the camera, empty",
                "the room's only door is in the right wall, closed, in shadow",
                "the floor between the camera and the table is bare: room to walk, and to stand a camera anywhere around the chair",
            ]),
            walls="dark red-brown stone in very large fitted blocks, each taller than a person, with hairline joints; the faces finely tooled in long shallow horizontal lines",
            ceiling="flat stone slabs, about twelve metres up, in darkness",
            floor="large stone flags, worn smooth, slightly hollowed along a path from the door to the chair",
            windows="the one round window: a perfect circle cut through a wall two metres thick, so that its inner face is a deep smooth ring of stone; no glass, no frame, no bars, open to the still air",
            doors="one narrow door of dark wood bound with brass, in the right wall, closed",
            trim="none, except one shallow incised line that runs round the room at shoulder height",
            fixtures="none; no electric fittings; one iron hook beside the door",
            materials=bullets([
                "red-brown tooled stone, with a soft sheen where hands and shoulders have polished it beside the door and at the window's edge",
                "brass gone brown with age, bright only on the lip of the horn where it has been touched",
                "dark oiled wood, its edges rounded by use",
                "a worn wool rug under the table, its pattern almost gone",
                "soot on the lamp glass; fine dust in the tooling lines",
            ]),
            primary=bullets([
                "the horn player: a small wooden box carrying a little brass horn about two hands long, a needle arm and one dark wax record",
                "one oil lamp of brass with a small glass chimney, its flame turned low",
                "the low round table of dark wood",
                "the high-backed chair with a worn cushion, empty",
            ]),
            secondary=bullets([
                "three more wax records in pale paper sleeves, stacked on the table",
                "an ivory shawl folded over the arm of the chair",
            ]),
            colour_head="WARM BROWN AND LAMP GOLD, WITH ONE VIOLET.",
            palette=bullets(["deep umber #38211D", "burnt copper #98583D", "lamp gold #D79F58", "ivory #E8D8BB", "eclipse violet #625078"]),
            dominant="deep umber shadow",
            secondary_colour="burnt copper stone where the lamp reaches it",
            accent="violet, only from the eclipse: the corona, the patch on the floor, the thin edges",
            neutrals="ivory cloth, pale paper sleeves, warm blacks",
            light_primary="the oil lamp on the table: small, low, warm gold; it reaches about two metres",
            light_secondary="the eclipse through the round window: dim violet, from behind",
            light_not="No daylight. No blue moonlight. No white light. No light from above. No second lamp, no candles, no fire. The sky outside is dark.",
            view="The camera stands inside the room, about nine metres back from the round window, facing it squarely. The round window fills most of the height of the frame, a little right of centre. The table, the lamp and the empty chair sit small in the lower left third, the lamp a single warm point. The side walls fall into darkness at the edges of the frame.",
            atmosphere="The stillness of a total eclipse: no wind, warm dry air. A little lamp smoke hangs in the lamp's glow. Fine dust in the air near the window catches the violet. The city below is silent.",
            scale="the chair and the table are small beneath the window; the stone joints, the tooling lines and the far terraces grow finer with distance; a thin haze softens the far terraces.",
            negative=bullets(["daylight, a blue sky, a bright window, a full or crescent moon, lens flare", "window glass, stained glass, curtains, bookshelves, paintings, chandeliers, candles"]),
        ),
    ),
    dict(
        file="ENV_solforiz.md", code="E02", title="Solforiz, the theatre wing",
        title_plain="the theatre wing in Solforiz",
        seat="One empty stool",
        choices=[
            "**The form is a curtain, and it is my invention.** Your files give Solforiz one line, \"smoking mineral deserts\", and the bible gives the wing brass footlights from below and a strip of red velvet. I cut the theatre into a cliff of banded mineral rock and hung one curtain in the wing so tall that its top is never seen. Tell me what you see instead and I rewrite it.",
            "**The desert comes in as rock and smoke,** not as a view: banded mineral walls, pale dust in the boards, a haze of mineral smoke above head height. A window to the desert would be a second light.",
            "**One light:** the footlights, low, from the left. His casting still came back lit from the front; this prompt says the light dies a third of the way up and nothing comes from above.",
            "**The left of the frame is the empty wing,** as in his shots, where the bible keeps half the frame for the partner who is not there.",
            "**The playbook is closed and small.** The photograph inside it is its own still.",
        ],
        look=[
            "Is it beautiful: one fall of red velvet as tall as a cliff, lit only at its foot, and darkness above.",
            "One light: warm brass-gold, low, from the left. Nothing from above, nothing cold.",
            "The scale reads as real: the stool small at the foot of the rock, each fold of the curtain wider than a person. Not a model.",
            "The stool is empty. No people, no text.",
            "The rock in bands with pale mineral seams; the haze of smoke catching the light and fading upward.",
            "The table and stool at the right, the gap onto the stage beside the curtain, clear boards between.",
        ],
        p=dict(
            name="SOLFORIZ — THE THEATRE WING",
            light_first="One source. The footlights of the stage: a row of small brass lamps at floor level, seen through the gap beside the curtain. Their warm brass-gold light comes in low from the left, runs along the boards, climbs the foot of the great curtain and of the rock wall from below, and dies before it is a third of the way up. Everything above is darkness. There is no light from above, no spotlight, no beam, no daylight and no cold or blue light.",
            empty="The one stool is empty.",
            location="Solforiz. The wing of the old theatre: the tall dark space beside the stage where an actor waits for his cue.",
            region="Solforiz: a city at the edge of the smoking mineral desert. The theatre is cut into a cliff of banded mineral rock.",
            setting="backstage, at stage level, during an evening performance",
            period="an age of oil flame and brass, in a building far older than its lamps: the hall was cut from the cliff long before anyone hung a curtain in it",
            social="a working theatre, once grand, now patched and loved; the company is poor and the house is full",
            feel="hushed, warm, dusty, very tall; the held breath before an entrance",
            geography=bullets([
                "the wing is a long, narrow, very tall space like a canyon, about eight metres wide; its top is never seen",
                "its right side is the cut rock wall of the cliff",
                "its left side is the great curtain: one single fall of red velvet that hangs from the darkness to the boards",
                "just to the right of the curtain's edge, a gap about two metres wide opens onto the stage; through it, low down, a strip of bare stage boards and the row of footlights seen from the side, with the black of the house beyond",
                "against the rock wall on the right, in the middle distance, a small plain table and one stool, empty: the actor's place",
                "beyond the table the wing runs on into darkness to a small stage door",
                "the boards between the camera and the table are clear: an actor stands between the table and the curtain, and a camera can stand anywhere along the wing",
            ]),
            walls="living rock cut flat and true: level bands of dark wine-brown and rust-coloured stone with thin pale mineral seams; scuffed and stained to head height by centuries of shoulders and scenery",
            ceiling="never seen; rock and curtain rise into darkness",
            floor="wide old boards laid over the rock, dark with wax and worn pale down the middle; pale mineral dust in the gaps",
            windows="none",
            doors="one small stage door of dark wood at the far end of the wing, closed, barely visible",
            trim="none, except one iron rail along the rock wall with coils of hemp rope tied off on it",
            fixtures="the footlights: small brass shells, each with a low flame, in a row along the edge of the stage; no electric fittings",
            materials=bullets([
                "heavy red velvet, its pile crushed and darkened along the edge where hands have drawn it for generations, dusty in its folds",
                "banded mineral rock with a dull salt bloom",
                "waxed boards, worn and splintered at the joints",
                "brown brass, hemp rope, black iron",
                "ivory paint dried on the rim of a pot",
            ]),
            primary=bullets([
                "the great curtain",
                "the row of brass footlights, seen through the gap",
                "the small table: on it a little pot of ivory face paint with a fine brush across its rim, a folded cloth, and a worn cloth-bound playbook, closed",
                "the wooden stool, empty",
            ]),
            secondary=bullets([
                "chalk marks on the boards",
                "an old coat on a nail in the rock",
                "coils of rope on the rail",
            ]),
            colour_head="WINE-DARK AND BRASS, WITH ONE RED.",
            palette=bullets(["wine-black #201519", "dried-wine brown #633138", "curtain red #913A3D", "brass #AF844D", "ivory #E7DACA"]),
            dominant="wine-black darkness",
            secondary_colour="brass-gold light, low on the boards and the rock",
            accent="the red of the curtain, only where the light reaches it",
            neutrals="ivory paint, pale mineral seams, pale dust",
            light_primary="the footlights, through the gap beside the curtain: low, warm brass-gold, from the left",
            light_secondary="none; only the bounce of that light off the pale boards",
            light_not="No light from above. No spotlights, no beams, no stage lanterns overhead. No daylight and no window. No cold, blue or white light. No electric bulbs.",
            view="The camera stands in the wing and looks along it. The great curtain fills the left two fifths of the frame, hanging straight down from above the top of the frame to the boards. Beside its edge is the gap onto the stage, glowing low. The rock wall takes the right third, with the table and the empty stool small at its foot. The middle of the frame is clear boards running away into the dark.",
            atmosphere="Evening, during the performance. Warm, close, dry air. A thin haze of mineral smoke from the desert has drifted in and hangs above head height, catching the brass light as a soft glow that fades upward. Dust turns slowly in the light near the floor.",
            scale="the stool and the table are small at the foot of the rock; each fold of the curtain is wider than a person; the bands of the rock and the folds of the curtain grow finer as they rise and fade into the dark.",
            negative=bullets(["a visible ceiling, stage lights overhead, spotlights, light beams from above", "audience seats, a piano, mirrors ringed with bulbs, cables, speakers, exit signs, modern equipment"]),
        ),
    ),
    dict(
        file="ENV_aethelgard.md", code="E03", title="Aethelgard, the audience chamber",
        title_plain="Cael's audience chamber in Aethelgard",
        seat="One empty chair",
        choices=[
            "**The form is a blade of light, and it is my invention.** Your files give Aethelgard its mountains, and the bible gives the chamber cold dusk, smoked glass and a door at screen left. I cut the hall straight into the mountain and gave it one opening: a slot forty metres tall with the door at its foot, so the dusk and the crowd come from the same place. Tell me what you see instead and I rewrite it.",
            "**The smoked glass becomes two rows of tall fins** that petitioners walk between. One of them, close to the lens, is the edge that steals Cael's reflected eye.",
            "**The master looks straight at the door,** because that is the hall at its strongest. Cael's portraits are taken from the side, with the door at screen left as the bible has it; each first frame says so.",
            "**No fire of any kind.** A torch or brazier would be a second light and would put warmth into a room the bible keeps cold.",
            "**The crown is drawn small, as a plain dark band.** Its own close reference, with his wrapped hand, comes with the hands and props. Say if it should match a crown from *King of Kings*.",
            "**A plain chair, not a throne.** The bible calls this a private audience.",
        ],
        look=[
            "Is it beautiful: a black hall and one thin blade of cold light from floor to roof, with the door at its foot.",
            "One light: cold blue-grey dusk through the slot. No fire, no warmth, nothing from above.",
            "The scale reads as real: the door as tall as four men and still small, the chair smaller. Not a model.",
            "The chair is empty. No people, no text.",
            "The glass fins in two rows, smoked, upright, catching the light on their edges.",
            "The worn path from the door; the table, the crown on blue wool and the chair at the near right.",
        ],
        p=dict(
            name="AETHELGARD — THE AUDIENCE CHAMBER",
            light_first="One source. Cold blue-grey dusk enters through a single tall open slot in the far wall, above the door. It falls as one narrow blade of light down the length of the floor toward the camera and catches the edges of the things it passes. Everything outside the blade is deep slate shadow. The sun has set. There is no fire, no torch, no lamp, no candle and no warm light anywhere.",
            empty="The one chair is empty.",
            location="Aethelgard. The king's private audience chamber, cut into the mountain.",
            region="Aethelgard: a fortress kingdom in high, cold mountains.",
            setting="a hall of state used for private audiences; a great crowd waits outside its door, unseen",
            period="the reign of a conqueror king; the hall is far older than his reign",
            social="royal power kept plain: rock, bronze and glass, and nothing soft except one square of wool",
            feel="cold, vast, bare, silent; severe without cruelty",
            geography=bullets([
                "the hall is a long, narrow, very tall space cut straight into the rock: about fourteen metres wide, eighty long and forty high",
                "in the far end wall, on the centre line, a slot runs the full height of the hall, three metres wide",
                "the lowest sixth of the slot is closed by a door: one slab of dark bronze, shut",
                "above the door the slot is open to the sky: cold cloud and the far line of a snow ridge can just be seen through it",
                "a path worn pale in the floor runs from the door down the centre of the hall toward the camera",
                "on each side of the path, in the middle distance, a row of five tall fins of smoked glass stands upright from the floor, edge-on to the path; each fin is five metres tall, one metre wide and a hand thick",
                "nearer the camera, to the right of the path, stands one block table of grey stone; on it a folded square of blue wool with a plain crown resting on it",
                "a heavy plain chair stands behind the table, pushed back, empty",
                "the floor is otherwise bare: a person walks the path from the door between the glass fins to the table, and a camera can stand anywhere beside it",
            ]),
            walls="the mountain's own slate-black rock, cut flat and true from floor to ceiling in panels as wide as a house, with hairline joints and fine horizontal tooling; darker with damp near the floor",
            ceiling="flat rock, forty metres up, in darkness",
            floor="the same rock, honed; a pale path worn down its centre by generations of feet, with a thin line of bronze inlaid along each side of it",
            windows="none, except the open slot above the door; it has no glass",
            doors="the one bronze door at the foot of the slot: a single plain slab as tall as four men, dark with age, bright only at the height of a hand",
            trim="none",
            fixtures="the two rows of smoked-glass fins, each set into a bronze shoe in the floor; no lamps, no brackets, no braziers",
            materials=bullets([
                "slate-black rock with a dull wet sheen low down",
                "oxidised bronze, brown-green, rubbed bright only where it is touched",
                "thick smoked glass with small chips along its edges and a faint grey bloom",
                "a grey stone table, its top worn smooth",
                "coarse blue wool, faded along its folds",
                "a thin dusting of dry snow on the floor just inside the door",
            ]),
            primary=bullets([
                "the bronze door and the open slot above it",
                "the two rows of smoked-glass fins",
                "the stone table",
                "a plain crown, a simple band of dark metal, resting on the folded blue wool; small in the frame",
                "the heavy plain chair, empty; it is a chair, not a throne",
            ]),
            secondary=bullets([
                "the pale path worn into the floor",
                "old wet footprints dried pale along the path",
                "the dusting of snow by the door",
            ]),
            colour_head="SLATE AND COLD STEEL, WITH ONE BRONZE.",
            palette=bullets(["slate-black #171A1C", "steel blue #37464F", "cold grey #707D80", "bronze #91734F", "pale stone #C9C2AD"]),
            dominant="slate-black shadow",
            secondary_colour="steel-blue light on rock and glass",
            accent="the dull bronze of the door, the inlaid lines and the crown; the muted grey-blue of the wool",
            neutrals="cold grey, the pale worn path",
            light_primary="the dusk through the open slot above the door: cold blue-grey, one narrow blade",
            light_secondary="none; only the bounce of the blade off the pale path",
            light_not="No fire. No torches, no braziers, no candles, no lamps. No warm light of any kind. No light from above or from the sides. No sun.",
            view="The camera stands on the centre line of the path near the near end of the hall and looks straight down the hall at the door. The slot is a thin vertical blade of pale light on the centre line, rising from the door to the top of the frame. The two rows of glass fins stand left and right of the path in the middle distance. The table, the crown and the empty chair are nearer, to the right of the path, in the lower right of the frame.",
            atmosphere="Dusk after a clear, cold day. The air inside is still and very cold. Fine dry snow drifts in through the open slot and falls slowly through the blade of light, which shows in the air only where the snow passes through it.",
            scale="the door is as tall as four men and is only a sixth of the height of the slot; the chair is small; the wall joints and the glass fins shrink with distance; cold haze softens the far end of the hall.",
            negative=bullets(["fire, torches, braziers, candles, chandeliers, warm light", "banners, tapestries, carpets, a throne on a dais, columns with capitals, gothic arches, stained glass, weapons on the walls"]),
        ),
    ),
    dict(
        file="ENV_kwind15.md", code="E04", title="KWIND-15, the relay room",
        title_plain="the relay room at KWIND-15",
        seat="One empty stool",
        choices=[
            "**The form is a grid, and it is my invention.** Your files give Kwind \"towers in steam and rain\", and the bible puts a copper grid with rivets behind him. I made that grid the wall of the tower's hollow core: a drum of copper lattice fifty metres across that rises out of sight, with his desk alone at the centre of the floor. Tell me what you see instead and I rewrite it.",
            "**The rain stays on the lattice,** running down the bars and beading on the rivets; steam drifts in. None falls on the desk.",
            "**One light:** the green of the receiver glass. His casting still came back in neutral light under a green grade; this prompt says nothing glows except that one pane.",
            "**The amber lamp is on the desk, unlit.** Amber comes only on a signal, so it is not in this still.",
            "**The glass is blank.** \"NO EXTERNAL RESPONSE\" is set in the edit.",
            "**A cot and a tin mug** are my additions: he has been alone here for years. Say the word and they go.",
            "**\"KWIND-15\" is kept out of the picture:** no sign carries it.",
        ],
        look=[
            "Is it beautiful: one small green-lit desk at the bottom of a copper drum that rises out of sight.",
            "One light: steady green from the glass. No amber, no white, no blue, no red points.",
            "The scale reads as real: the stool small, hundreds of lattice squares, the rivets shrinking to points. Not a model.",
            "The stool is empty. No people, no text, nothing written on the glass.",
            "Round rivets at every crossing of the lattice, in a regular pattern, wet.",
            "The desk dead centre, square to the camera, as his portraits are.",
        ],
        p=dict(
            name="KWIND-15 — THE RELAY ROOM",
            light_first="One source. A single pane of receiver glass set in the top of the desk glows a soft, steady green. It lights the desk, the empty stool and a few steps of wet floor around them, and reaches the copper lattice behind only as a field of dim green points on its rivets, fading upward into black. Nothing else glows. There is no amber, no white, no blue and no red light, and no lamp is lit.",
            empty="The one stool is empty.",
            location="KWIND-15. The relay room: the floor of the hollow core of a relay tower, where one operator listens.",
            region="Kwind, in the far future: towers standing in steam and rain.",
            setting="a working relay station staffed by one person, at night",
            period="the far future, long after the towers were built; the machinery is old and is still kept running by hand",
            social="a forgotten posting; one operator, alone for years; everything mended and nothing replaced",
            feel="vast, dark, wet, patient; one small lit place at the bottom of something enormous",
            geography=bullets([
                "the room is the bottom of an upright cylinder about fifty metres across: the hollow core of the tower",
                "its wall, all the way round, is a lattice of copper bars with a round rivet at every crossing; it rises straight up out of sight",
                "the lattice is open to the weather: beyond it there is only night, rain and drifting steam",
                "the floor is a disc of dark iron plates, wet, with round drain gratings",
                "at the exact centre of the floor stands one desk, facing the camera, with one stool behind it, empty",
                "set in the desk's top: one pane of receiver glass, blank and glowing; beside it four faders, three small needle meters, a brass key, a small amber lamp that is not lit, and a microphone on a short stalk with a round grille",
                "a narrow cot with a folded grey blanket stands at the foot of the lattice, far to the left",
                "a walkway of iron plates leads from the desk to a low hatch in the lattice at the right",
            ]),
            walls="copper lattice: bars a hand thick crossing at right angles in squares an arm's length wide, a domed rivet at each crossing; the copper is brown-black with green patina in its joints, and bright only near the floor where hands and shoulders have rubbed it",
            ceiling="none seen; the cylinder rises into darkness",
            floor="riveted iron plates, dark and wet, dished a little toward round drain gratings from which steam rises",
            windows="none; the lattice itself is open",
            doors="one low hatch of the same lattice, in the wall at the right, closed",
            trim="none, except one heavy copper ring-beam that runs round the wall about four metres above the floor",
            fixtures="the desk, bolted to the floor; a few thick cables in a floor channel from the desk to the wall",
            materials=bullets([
                "oxidised copper, wet, rain beading on the rivets",
                "wet iron, rusted along the edges of the plates",
                "the desk's graphite-grey paint worn to bare metal at its edges and corners",
                "a brass key worn smooth and pale",
                "scratched glass",
                "a canvas-topped stool, a grey wool blanket",
            ]),
            primary=bullets([
                "the desk with its one pane of green glass, the four faders, the three needle meters, the brass key, the unlit amber lamp and the microphone",
                "the stool, empty",
            ]),
            secondary=bullets([
                "a tin mug on the desk",
                "the cot and its folded blanket",
                "a work coat hung on the lattice beside the hatch",
            ]),
            colour_head="GREEN-BLACK, WITH ONE GREEN.",
            palette=bullets(["green-black #0D181A", "deep green #203531", "grey-green #516960", "pale green #9BAF9D", "signal amber #C48142, which is not lit in this image"]),
            dominant="green-black darkness",
            secondary_colour="deep green on the wet floor and the lowest rows of the lattice",
            accent="the pale green of the glass itself",
            neutrals="dark copper, wet iron",
            light_primary="the pane of receiver glass in the desk: soft, steady green, low",
            light_secondary="none",
            light_not="No amber or orange light. No white light. No blue light. No red indicator lights. No light strips, no screens with pictures or writing, no holograms. No light from above. No lightning. No lights beyond the lattice.",
            view="The camera stands on the floor about twenty metres from the desk and faces it squarely, the desk on the centre line. The desk and the empty stool are small, in the lower centre of the frame. The copper lattice fills the whole frame behind them, curving gently toward the camera at both sides, its rivets a regular field of points, and runs out of the top of the frame.",
            atmosphere="Night. Steady rain outside. Rain runs down the copper bars and beads on the rivets; steam drifts in low through the lattice and rises from the floor gratings, catching green near the desk. No rain falls on the desk. The air is cold and wet.",
            scale="the desk and the stool are small at the centre; each square of the lattice is an arm's length wide and there are hundreds of them; the rivets shrink to points with height; steam softens the far wall.",
            negative=bullets(["amber or orange light, white light, blue light, red points of light, light strips", "several screens, monitors with writing, holograms, keyboards, city lights, windows, glass walls, clean spaceship interiors, glossy panels, robots"]),
        ),
    ),
]

for w in WORLDS:
    prompt = PROMPT.format(**w["p"])
    doc = DOC.format(code=w["code"], title=w["title"], title_plain=w["title_plain"], seat=w["seat"],
                     choices=bullets(w["choices"]), chars=len(prompt), look=bullets(w["look"]), prompt=prompt)
    (OUT / w["file"]).write_text(doc)
    print(w["file"], len(prompt), "chars")
