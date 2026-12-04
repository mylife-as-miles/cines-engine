# Look A: COURT COLOURS

**The pitch.** The whole film in the reference's five colours and one red ribbon. It never gets dark: night is a blue as bright as the court, fire is the colour of the curtains, dawn has the same sky as dusk. The picture stays cheerful from the first frame to the last, and the horror is what the cheerful picture means.

Frames: `frames/A1_knot.jpg`, `frames/A2_socket.jpg`, `frames/A3_earth.jpg`. Sources: `src/A1_knot.html`, `src/A2_socket.html`, `src/A3_earth.html`. Kit: `kit/look_a.js` (294 lines, global `LA`).

## 1. Palette

Six colours for the whole film. No frame uses more than six; no tint, no second blue, no grey, no black until the last cut.

| Colour | Hex | What it is in this film |
| --- | --- | --- |
| Blue | `#0F327C` | Night, and wherever the narrator is: the gap of a door, water, a dead screen, the wall of the empty room, the opened earth. Also the film's ink: hair, stems and leaves (there is no green), the dot of an eye. |
| Amber | `#E1AC3C` | Home: walls, floors, the lawn. |
| Ochre | `#CD7D10` | Amber's one shadow tone: skin, Muffins, soil, scorch, every shadow shape on amber. |
| Yellow | `#EADC4C` | What is alive or lit: the sky at dusk and at dawn, Renée's T-shirt, marigold petals, the curtain, copper, lit screens, flame. |
| White | `#FFFFFF` | The line. One white band crosses every frame (the table, the baseboard, a sill, a desk, a kerb). Also seams, tablets, smoke, sheets, roots, bones, and the narrator's words. |
| Red | `#D4213D` | The ribbon and nothing else, ever: not the fire, not an ambulance light, not a "decline" button. After the years in the earth it is `#CF4D58`, used only in the last scene. |

Rules that come with it:

- **Shadows step one rung down a ladder**: yellow, amber, ochre, blue. A shadow on the yellow sky is amber (the burnt house in A3); on amber it is ochre (the plug's oval in A2); on ochre it is blue. So the opened earth in A3 is, literally, the reference's shadow oval. Nothing casts a shadow on white.
- **Seams, not outlines.** Where two shapes of one colour belonging to two different bodies overlap (Mom's hand on Renée's, an arm across the cat), a thin white seam separates them, as on the tennis ball. Never round a whole shape, never inside one limb.
- **The vignette is the only gradient**: an overlay that darkens each field toward the corners by about 15 % and keeps its hue (blue to about `#0C2761`, amber to about `#DA9A2F`; white stays white). `LA.vignette(ctx)`.
- Edges are cut with a small seeded wobble (`rough` 0.3 to 1.3). Ellipses are never mechanical (`LA.blob`).

## 2. Colour script

| Scene | Bands, top to bottom | Notes |
| --- | --- | --- |
| Kitchen, dusk (A1) | amber wall with the window (yellow sky, amber lawn) / white table / amber | The fullest frame in the film: all six colours. The red knot sits on the white line at the centre. |
| Back door and shed, dusk | yellow sky / amber lawn / white door sill | The door ajar is one vertical blue slit: the first blue that is not hair or cloth. Ochre bed, ochre shed with a blue roof, kibble as white dots. No red: the ribbon is indoors. |
| Bathroom, evening | amber wall / white vanity edge / amber | Two white tablets on the line, each on a flat ochre oval, exactly as the ball sits in the reference. Cut to the bowl from above: a white ring, a blue disc of water, two white discs going round. |
| Bedroom, night | blue wall / white desk edge / amber | The first night wall. The laptop is a yellow rectangle. Water is a blue shape that spreads over the keys; the screen cuts from yellow to blue. Renée's wrist, with the red knot, taps the power button at centre frame. |
| Front hall, night | blue wall / white baseboard / amber floor | The phone is a small yellow rectangle. Two white socket plates under the yellow curtain; the right one carries the ochre burn and the amber X. When Renée leaves, the red leaves the house. |
| Copy shop, night | blue (the sign) / white desk / amber | The same three bands as the house, so the shop is not a refuge by colour, only by what is in it: a row of yellow screens, Renée's yellow T-shirt, the red knot on a typing wrist. |
| Empty living room (A2) | blue wall / white baseboard / amber floor | Five colours. **The only scene with no red in it and nobody to wear it.** Curtain, socket and plug stand in one column. |
| The fire | blue is replaced, cut by cut, by yellow and amber | Flames are the curtain's scalloped hem turned upside down. No red, no black. The burning room is as bright as the kitchen at dusk. |
| Dawn street | yellow sky / amber street / white kerb | The dusk sky again. The house is an amber shadow shape on the yellow. Two white covered stretchers on ochre ovals. Renée's blanket is the blue: the night is still on her shoulders. The red knot reaches for a stretcher. |
| Garden, dawn (A3) | yellow sky / ochre earth | The frame is below the lawn. Blue survives only as the opened earth and the marigolds' stems. White roots, pebbles, bones, words. The ribbon is faded. |
| The black | `#000000`, full frame, no vignette | The one colour the film has never used. Suggestion for the author: if a title follows, set it white on the black with the acute accent of *Renée* in the ribbon's red. |

## 3. People, hands, the cat

- **One skin for the whole family**: the ochre. Hair is the blue. No outlines, no shading.
- **Proportions**: small heads, long arms, big hands (a hand is as long as a face). The hands do the acting.
- **Faces** are profiles: the silhouette's nose and lips, one blue stroke for a lowered eyelid, one for the corner of the mouth, an amber cheek. No pupils, no brows. A face can only do three things (lid down, lid up as a dot, a smile), so no beat hangs on an expression and no face can look sinister. A frontal face exists only at a distance: Dad is two dots and a white smile.
- **Who is who** is read from the silhouette. Renée: a high puff of hair with a white tie, the yellow T-shirt. Mom: a smooth cap of hair, a low bun, one white stud, a blue dress. Dad: a short crop, a white T-shirt, blue trousers. `LA.head(g, 'renee' | 'mom', ...)`, `LA.dad(...)`.
- **Limbs** are thick tapered lines between three joints (shoulder, elbow, wrist): `LA.line(pts, [w0, w1])`. A neck goes down into its collar. Sleeves merge with the body they belong to.
- **Hands** (`LA.hand`) are a palm and four thick round fingers and a thumb, 200 units long, in three poses so far: `open` (lying flat), `pinch` (thumb and forefinger meet in a ring, the other three lift away) and `hold` (closed loosely over what it holds, knuckles as three round bumps). Gentleness is in the geometry: every finger is a round-capped curve, nothing is pointed, and hands meet at the fingertips. In A1 Mom's far hand draws the little loop out through the ring of its thumb and forefinger; her near hand is closed over Renée's fingertips.
- **Muffins** (`LA.cat`) is cut from the same ochre as the family: amber stripes clipped to the body, a white muzzle and white socks, one blue dot for an eye, a blue nose, white whiskers, a fat ringed tail. Two poses drawn: `sit` (upright on the table, one paw lifted to the ribbon, tail curled up) and `scratch` (crouched, one forepaw out and down with the claws showing, tail straight up: frozen).

## 4. The knot

"Rabbit ears": **two upright loops of unequal size on one square nub: the big one and the little one.** Each loop is a slender leaf with a leaf-shaped hole, one ribbon's width all round. Measured from the wrist, the big loop leans about 23 degrees to the left and the little loop about 30 degrees to the right. Below the nub, a band round the wrist and two swallow-tailed tails: a long one that lies away along the forearm, a short one that hangs. `LA.knot(g, x, y, s, {color, rot, wrist, hold})`.

It is recognised in the last image for four reasons: the asymmetric silhouette (big left, little right) drawn by the same function with only the colour changed; the same place on the screen (the nub is at 953, 720 in both A1 and A3); the same arm under it (in A1 Renée's forearm comes in from the left with the hand lying open to the right; in A3 a child's forearm bones and hand bones lie exactly so); and the same ground (in A1 the white table, in A3 the white bones). The last cut of the film can be a match cut on the first image.

The film never says that the big loop and the little loop are two children.

## 5. The narrator, never drawn

- **The frame stands where a small child would.** In the kitchen the eye is at the table's edge; in the living room it sits on the floor; in the garden it is in the bed, at the height of what is buried there. The film never looks down on anything except into water.
- **The frame never moves** (section 6). Something is standing still and watching.
- **The hero is on the centre axis**, as the ball is: the knot, the socket, the knot again. That axis is where the narrator is looking.
- **The lowest band is kept empty.** It is the space under the table and along the floor, and it is where the voice is set as subtitles. In the last frame that band is the earth, and it is not empty.
- **Blue arrives with each act.** The acts themselves are never shown (the door is already ajar, the bowl is already flushing, the mug is heard), but each leaves a blue shape: a slit of door, water, a dead screen. By the living room the blue is the whole wall. At dawn it has shrunk to one flat shape with the narrator in it.
- No ghost, figure, shadow, eye or hand, in any scene.
- Flag for the author: Mom's dress is the blue. It can be read as mourning or as something else; the film does not say. If that tilts too far, her dress becomes white.

## 6. Motion grammar

The choice: **enforce the rule strictly, so that the plug can break it.** Motion graphics normally move by themselves, so for fifty seconds this film removes every such habit.

Before the plug:

1. **The frame is locked.** No pan, zoom, parallax or drift. Views change by hard cut only. No wipes, no morphs, no shapes that draw themselves on.
2. **Only living things, water and gravity move anything.** A ribbon moves while fingers hold it and settles in a few frames when they let go. Tablets turn because water turns them. Everything else is still. The narrator's acts arrive by cut or by an off-screen sound.
3. **Living things move on twos** (12 poses a second), pose to pose, on arcs, and their cut edge is re-seeded on each pose so they breathe a little. **Objects have dead-still edges.**
4. **Cuts rhyme on shape and place**: tablet to bowl, lit screen to lit screen to curtain, two tablets to two stretchers, the knot at centre frame.
5. Words never animate (section 8).

The plug (A2):

- The shot is first a true still, for about six seconds: no boil, no flicker, nothing. In a film where something has always been breathing, that stillness is the dread.
- Then the plug moves **on ones, in a straight line, at one constant speed: no ease, no anticipation, no overshoot.** It is the first smooth motion in the film and the first with nothing touching it. About 280 pixels in three seconds, in silence. (The blades are 100 pixels apart, as the slots are.)
- **Its shadow stays behind.** The flat ochre oval remains on the floor where the plug was. The cord follows, because the plug is pulling it.
- **It crosses the white line.** Half-way, the blue plug is centred on the white band: the reference frame's own composition, reached at the film's worst moment. The flat picture has no depth, so the plug simply slides up it, from floor to wall, and never has to lift.
- SNAP. Sparks are small yellow shapes that jump the 28 pixels from the plate to the curtain's longest fold.

After the plug the rule is gone: flame and smoke move by themselves, and the cuts come faster.

## 7. The fire and the parents

- **Fire is yellow and amber, flat, in three alternating cut-outs on twos.** Flames are the curtain's hem inverted. The blue wall is eaten outward from the curtain until the frame is the brightest in the film.
- Hard cuts, no "LATER" card. The stairwell: amber steps on blue, white smoke coming down them as flat scalloped shapes.
- **The window**: night blue, the amber wall of the house, a white sill, a yellow window with two blue figures in it, their open hands on the glass (the same `open` hand that lay on the table). The hammering is done by three jump cuts, not by animation. The hands stop. White rises from the sill as one flat shape and covers them from the feet up, until the window is a white rounded rectangle on the wall, the shape of the socket's plate. No faces, no flame on a body, no voices.
- **Dawn street**: two white covered stretchers side by side, the two tablets grown large. A paramedic's ochre hand on Renée's wrist, beside the knot, as gentle as Mom's.
- Nothing in these shapes says what the parents did. Their hands are the hands of the first image.

## 8. Words

- **Narration**: Libre Franklin Medium, 54 px at 1080p, sentence case with the screenplay's punctuation, bottom centre in the lowest band (baseline about y = 1014), two lines at most. It cuts on with the voice and off with it; never typed on, faded, boxed or shadowed. White on blue and on the ochre earth; the narrator's blue on amber and yellow, where white is too weak. `LA.subtitle(g, str, y, color)`. In A3: `…like me.`, white, in the earth, the colour of the bones.
- **Words inside the picture** are flat palette shapes, set straight on, never in perspective, word for word from the screenplay:
  - Laptop: a yellow screen; at its top a white tab with **BIOLOGY FINAL - DUE 11:59 PM** in blue Archivo caps. When the screen dies it cuts to blue and the tab goes with it.
  - Phone: a yellow screen; **2%** large in blue Archivo Black beside a white battery shape with an ochre sliver (if the full **2% BATTERY** is wanted, the word sits under the figure). Later **MOM CALLING** in blue caps over two discs, white and ochre. The screen cuts to blue before she looks.
  - Copy shop: **24-HOUR COMPUTER ACCESS** in white Barlow Condensed caps on the blue band above the white line.
- No other text in the film.

## 9. What ninety seconds would cost

About 24 shots in 11 sets; 2,160 frames at 24 a second, of which fewer than half are unique (holds, and motion on twos).

- **Kit**: `look_a.js` grows from 294 lines to roughly 800 to 1,000: a stepped timeline, the three-joint limb as a rig, four or five more hand poses (tap, grab, flat on glass, loosen), lid up and lid down, Muffins walking (a four-pose cycle) and pawing, three flame cut-outs, smoke and water shapes, the word styles above.
- **Drawing**: these three frames took 17 render-and-critique rounds (A1 six, A2 five, A3 six). Object shots behave like A2 (about four rounds); shots with people or the cat behave like A1 (six or more), and then need two or three more rounds on motion, judged on contact sheets. Roughly 14 object shots and 10 character shots: on the order of 200 rounds, about twelve times the work in this folder. Split between four artists it is three or four passes deep.
- **Hard**: the knot being tied (three to four seconds of two hands and a ribbon, about eight key poses); Muffins walking; the fire's growth. Renée never has to walk across a frame: she is hands, a torso at a desk, and cuts.
- **Cheap**: the socket shot (one still and one slide), the bowl, the screens, the sign, the stretchers, the last image (a still).
- **Rendering**: a still takes about 0.85 s on this machine including the browser's start, so the whole film is well under an hour of rendering.
- **What this look costs that another might not**: there is no darkness to hide in, so every shape in every frame has to be designed; ochre on ochre (skin, cat, soil) means every touch has to be staged for its seam; and yellow against amber is weak, so wherever yellow carries the story it must sit on blue, ochre or white (in A2 the copper strands lie on the plug's shadow for that reason).
- **What it saves**: one palette and one band structure for the whole film. Sets share their bands and their props, and nothing is ever re-graded.

## 10. Weakest parts, honestly

- A1: where Mom's near hand closes over Renée's fingers the seam does the work, and it is the least immediate shape in the frame. The frame is also busier than the reference; the knot holds the eye because it is the only red and sits on white.
- A2: the frayed strands are small and low in the frame. The burn reads as a stain before it reads as a scorch.
- A3: the forearm bones are two long white lines and read as bones only with the hand. The marigolds, seen from the earth, are as tall as sunflowers. The ochre earth makes this the heaviest of the three frames.
- Only one frame of the reference film has been seen, so the motion grammar is a proposal, not a copy of the reference's motion.
