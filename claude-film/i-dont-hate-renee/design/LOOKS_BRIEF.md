# I DON'T HATE RENÉE: one style, three readings

*I Don't Hate Renée* is a short psychological horror film by Osita Miles, about 90 seconds, narrated. Read `design/STORY_BRIEF.md` and the latest draft, `design/drafts/draft4_final_polish.txt`, before drawing anything. (A rewrite of the screenplay is under way; the three moments below are the story's spine and survive it.) `design/DECISIONS.md` holds what the author has settled.

A dead older sibling, buried long ago as a small child under the marigolds in the family's back garden, narrates one evening in a young, conversational, almost tender voice. One by one the narrator spoils things for Renée, 16, the "little sister": her cat is let out, her tablets are flushed, her essay is drowned, her phone is unplugged, each with the same denial, "I didn't … because I hate her." The acts drive Renée out to a 24-hour copy shop on the night the narrator slides a frayed plug into a scorched socket and the house burns with the parents inside. "I did it so they couldn't bury her here... like me." At dawn the cat scratches up a faded red ribbon, still tied in Mom's double-loop knot, around a small child's wrist bones.

## The style is settled: the author's reference

The author chose the film's art style from a reference film (a 45-second flat motion-graphics piece). **One frame of it is available: `design/ref/reference_frame.jpg`. Open it with the Read tool and study it before you draw.** What it shows:

- A tennis ball on a court line, seen straight on. The frame is three horizontal bands: a deep blue above (`#0F327C`), an amber court (`#E1AC3C`), and a pure white line crossing the whole frame. The ball (`#EADC4C`, with two white seams) sits large in the centre, on a flat oval shadow of one darker tone (`#CD7D10`).
- **Flat fields of colour.** No outlines anywhere. No gradients inside shapes, no texture, no grain, no photographic light, no blur, no glow. Five colours in the whole frame.
- **Shadow is a shape**: one flat oval of a single darker tone, not a soft falloff.
- **The only gradient is the frame's vignette**: the corners are about 15 % darker than the centre (blue `#071F61`, amber `#D6962F` at the corners), a soft radial darkening that keeps each field's own hue.
- **Edges are clean but alive**: the ball is not a perfect circle and its seams wobble slightly, as if cut by hand. Nothing is mechanically perfect.
- **The object is the hero**: big, centred, simple enough to be a sign, with generous empty space around it. The composition is frontal and built from bands.

Everything in this film is drawn in that grammar. The reference is a guide to the look only: do not draw a tennis ball, a court or anything else from it.

## Non-negotiable (every reading)

- **The grammar above.** Flat fills, no outlines, flat one-tone shadow shapes, a small palette per frame (five or six colours at most), the soft vignette as the only gradient, living hand-cut edges, big simple hero shapes, frontal banded composition, generous negative space.
- **The narrator is never drawn.** No ghost, no figure, no shadow, no eyes, no hand. The narrator's presence is carried only by composition: where the frame stands, what it leaves empty.
- **The parents are not villains.** The author's direction: the parents' guilt remains uncertain; the narrator's love does not. Mom's hands are gentle and sure, Dad smiles. Draw a loving family on a warm evening. Whatever dread there is comes from composition and from what the audience later learns, never from a sinister face.
- **Restraint.** The bones in moment 3 are small, pale, flat shapes: a child's wrist and finger bones, not a skull, not a body, nothing graphic. At a first glance they might be roots or pebbles; at a second they cannot be anything else.
- **Words.** Any text in the picture is word for word from the screenplay.
- **Craft.** These are finished frames from a premium motion-graphics film: a strong focal point, a silhouette that reads at thumbnail size, colour harmony, every shape designed. No clip-art, no stock-vector blandness, no default gradients, no mechanical symmetry.
- **Code only.** Canvas 2D in HTML, rendered by the kit's headless browser. No image generators, no external images. Deterministic: never `Math.random` or `Date`; use `OTM.rng(seed)`, `OTM.vnoise`, `OTM.fbm`.

## The three moments (draw the same three in every reading, so they compare)

1. **THE KNOT** (INT. KITCHEN, dusk; the film's first image). A thin red ribbon. Mom's hands tighten a distinctive **double-loop knot** on Renée's wrist. Renée (16) has Muffins, her ginger cat, with her. Through the kitchen window: the back garden, a bed of marigolds beside a shed, and Dad kneeling there, patting the soil flat; he looks up and smiles. It must read as a warm family evening, and the knot must be the thing the eye lands on. **Design the knot**: a simple, unmistakable flat shape with two loops that will be recognised instantly when it returns in moment 3.
2. **THE SOCKET** (INT. LIVING ROOM, night). An empty room. Low on the wall, beneath a curtain: a scorched wall socket marked with an X of tape. On the floor, inches from it: the frayed plug of a lamp's cord. Nobody is here. This is the held frame just before the only supernatural movement in the film, when the plug slides into the socket by itself and the curtain catches. The frame has to hold dread with nothing happening, in flat, friendly shapes. The curtain must hang within reach of the socket.
3. **THE RIBBON IN THE EARTH** (EXT. BACK GARDEN, dawn; the film's last image, held in silence). The same marigold bed, which the fire spared; the burnt house, or what is left of it, may stand behind. Muffins is frozen in mid-scratch. In the opened earth among the marigolds' roots: the red ribbon, faded now, still tied in the same double-loop knot, around a small child's wrist and finger bones. Subtitle in the picture, bottom centre: `…like me.`

## Characters

- **Renée**, 16. The film's heart: ordinary, likeable, a little tired, loved.
- **Mom** and **Dad**: warm, ordinary. See "not villains" above.
- **Muffins**: a ginger cat. He leads us to the grave twice.
- The reference frame has no people in it, so **how people are drawn in this style is the main open question; solve it.** Flat shapes, no outlines; faces minimal at most. Hands matter most: they must be able to tie a knot and feel gentle. Keep your designs consistent across your three frames; the author will settle the cast with the look.

## The three readings

**A: COURT COLOURS (the faithful reading).** The reference's own palette family and brightness, all the way through the film: deep blue, amber, white and yellow, with the ribbon's red as the one foreign colour and the marigolds living inside the amber. The film never goes visually dark: night is the deep blue, fire is amber and yellow, dawn is as bright as dusk. The horror is the gap between a cheerful picture and what it means. Frontal compositions in bands, the hero object large and centred, as the ball sits on its line.

**B: DUSK TO ASH (the colour-script reading).** The same flat grammar, but the palette travels with the night: a warm kitchen dusk (amber, cream, a blue window); deep blue night rooms; the fire as the amber coming back and swallowing the frame; then a dawn drained to ash greys and a cold pale blue, in which only the marigolds and the ribbon keep their colour. Colour tells the story: by the end the audience has learnt what the warm colour costs.

**C: PICTOGRAM (the most reduced reading).** Push the reference's reduction as far as it goes: almost a film of signs. Objects isolated on bands of colour; people reduced to hands, wrists and silhouettes, never a face; everything strictly frontal or in profile; the largest possible shapes and the fewest possible elements, three or four colours a frame. The knot, the socket's X and the marigold become the film's three icons. The risk is coldness: the hands have to carry all the tenderness.

## Technical

- Work in `/home/user/cines-engine/claude-film/i-dont-hate-renee`. Draw each frame in `src/<LOOK><n>_<name>.html`: `src/A1_knot.html`, `src/A2_socket.html`, `src/A3_earth.html` (B and C likewise).
- Render with `node tools/shoot.js src/A1_knot.html frames/A1_knot.png` (1920x1080), then `ffmpeg -v error -y -i frames/A1_knot.png -q:v 2 frames/A1_knot.jpg`, and delete the PNG. LOOK at every render with the Read tool, critique it like the art director of a motion-graphics studio, and redraw. Do at least three rounds per frame, and stop only when the frame could sit beside the reference frame and belong to the same film.
- The drawing kit is `kit/otm.js` (its API is documented in `../one-too-many/KIT.md`): the shape builder `OTM.S()` with `.path(rough, seed)` for a living edge (keep `rough` small here: the reference's edges wobble slightly, they are not torn paper), type (`OTM.text`), seeded noise, and the frame compositor. The kit was written for a cut-paper film with grain: **this film has no grain, fibre, halation or lamp bands.** If you use `OTM.frame(ctx)`, finish with `f.finish({grain: 0, fibre: 0, halation: 0, vignette: 0, letterbox: 0})` and draw your own vignette in the reference's manner (darkening each field toward the corners, not laying black over it); or draw straight onto `OTM.stage()`'s canvas. `kit/figures.js` holds another film's ink figures: do not use them; design your own people. **Never edit `kit/otm.js` or `kit/figures.js`**; three people use them at once. Put your own helpers in `kit/look_<a|b|c>.js` and keep them small and reusable: the film's rig and sets will grow from the winning kit.
- Worked examples of the method (not of this style): `../long-distance/src/*.html`, `../autopilot/src/*.html`.
- Fonts available offline (`fonts/fonts.css`): Abril Fatface, Archivo Black, Archivo, Barlow Condensed, Cormorant Garamond, IBM Plex Mono, Libre Franklin, Oswald, Six Caps. Load them with `await OTM.loadFonts('../fonts/fonts.css')`. Set `window.FRAME_READY = true` when the frame is drawn.
- Write `design/look_<a|b|c>.md`: the reading's name and one-line pitch; its palette (hex values) and its colour script through the film (kitchen at dusk, back door and shed, bathroom, bedroom at night, front hall, the copy shop, the empty living room, the fire, the dawn street, the garden at dawn, the black); how people, hands and the cat are drawn; the knot's design; how the narrator's presence is felt though never drawn; the motion grammar (what moves and how, and how the plug's move is made to feel different from everything before it, given that in motion graphics objects conventionally move by themselves); the fire and the parents' deaths within the restraint; how subtitles and on-screen words appear (the laptop's "BIOLOGY FINAL - DUE 11:59 PM", the phone's "2%" and "MOM CALLING", the copy shop's sign); and what it would cost to build all 90 seconds.
