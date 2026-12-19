# FH2: FOOTHOLD · KNOCK TWICE 1 of 3 · take B (0:45–1:30)

Take B continues from where take A (`FH1_take_A.md`) actually ended. The story is the take B JSON delivered on 19 December, rewritten in AUTEUR ANIME (`.claude/skills/cines-engine/assets/ai-film/auteur-anime.md`). This version adds six reference images cut from take A, a new opening cut, background animation and impact frames, as the author asked on 19 December.

## My choices (the author's to change)

- **Six reference images, all frames of take A.** Kling 4.5 Preview cannot take reference images and a start frame together, so take A's last frame is reference 1, the style, light and place master, not a start frame. Cut 1 is that same layout, so the take opens where A ended.
- **A new cut 1 (0.0–2.0 s), THE FIELD STILL,** in case the take opens on a still board of the reference images, as 3 of the 11 Fish takes did. It is the field as A left it, with the grass moving and Gaku walking on, and the edit can lose it. Everything after it moved by 2.0 s, and five cuts are a little shorter: the blast 5.3 s (was 6.3), the legs 6.5 s (7.0), the rising 5.8 s (6.0), the hit 3.5 s (3.7), the face 4.3 s (4.5).
- **Background animation in three cuts, as the author asked:** the place turns round the subject while the background is redrawn by hand every drawing, never a 3D or CG turn. I had taken these out by my template's rule "No 3D turn of the place", and the template now allows them. They are:
  - cut 4: a half turn round Lucy as the legs lift her, ending with the sun behind her;
  - cut 6: a quarter turn as the legs turn her on Gaku, bringing the viaduct and him round to the left;
  - cut 10: a slow quarter turn round her as the orbs form, while the drawing widens to her whole.
- **Impact frames, smears and hitstop:**
  - The snap (cut 2) and the hit (cut 7) are named IMPACT FRAMES: black, white and one accent colour, with speed lines.
  - Smears are added to the cords tearing out (cut 4), the whip (cut 6) and Gaku's ribs knocking back (cut 8).
  - The stretch, drybrush and hitstop were already in and are kept.
- **Lucy's bruise is now on her LEFT cheekbone.** Take A's prompt said RIGHT. But take A drew it on her left cheek in both face drawings I checked (20.9 s and 25.2 s), and reference 2 shows it there.
- **Kept from the last version:**
  - The style describes take A's look.
  - The designs and the geography follow take A.
  - The rail is a steel crash barrier at the foot of the viaduct.
  - Times are to one decimal.
- **Untried here:** reference images and background animation are both new to this production. My rule is to test new things on a short draft first, for example cuts 1 to 4 as a 15 s draft (about 15 credits). Without a test, the 45 s draft is the test.
- **Length: 25,299 characters, longer than any prompt I know Kling 4.5 took.** Take A's was 15,946, and the longest Fish prompt about 18,500. If the page refuses it or cuts it off, a shorter version can be made.

## The references (send in this order)

All are frames of take A (`05154c77-412578.mp4`, 1280×720, 24 fps), taken with `ffmpeg -i takeA.mp4 -vf "select=eq(n\,N)" -frames:v 1`. Crops were enlarged 2× with Lanczos. The PNGs are not in git; they were sent to the author.

| # | File | Frame (time) | Crop | What it gives |
| --- | --- | --- | --- | --- |
| 1 | `MW_FH2_ref1_field_lastframe.png` | 1080 (45.0 s), take A's last frame | none | THE FIELD WIDE: style and light master, the field, viaduct, sun; Lucy face down by the hatch, Gaku far off |
| 2 | `MW_FH2_ref2_lucy_face.png` | 502 (20.9 s) | x 705–1255, y 20–570, 2× | Lucy's face, white lock, bruise, blood, jacket |
| 3 | `MW_FH2_ref3_lucy_hanging.png` | 700 (29.2 s) | none | Lucy's whole costume, hanging limp, from below: trousers, high-tops, wraps |
| 4 | `MW_FH2_ref4_gaku_face.png` | 605 (25.2 s) | x 40–660, y 100–720, 2× | Gaku's head, face and upper body |
| 5 | `MW_FH2_ref5_gaku_body.png` | 108 (4.5 s) | none | Gaku from the chest down: trousers, yellow cord, bare feet; Lucy face down by the hatch |
| 6 | `MW_FH2_ref6_hatch_from_above.png` | 787 (32.8 s) | none | The hatch's square riveted lid and Lucy, from straight above |

## Settings

| What | Value |
| --- | --- |
| Model | Kling 4.5 Preview (on Higgsfield: `kling_4_5_preview`, `prompt_mode` `director`) |
| Inputs | The text below, and the six images above as `image_references`, in order. No start frame (it cannot be combined with references). |
| Length | 45 s |
| Aspect | 16:9 |
| Resolution | A 480p draft (`draft: true`), about 45 credits; finishing a keeper at 1080p is about 112.5 more. Higgsfield quoted 45 credits for the draft without references; it shows the exact quote once they are attached. |

## The prompt (send the text between the fences as it stands)

```text
【TITLE】 MUTANT WORLD · FOOTHOLD · KNOCK TWICE 1 OF 3 · THE BODY MOVES FIRST · TAKE B (0:45–1:30)

【FORMAT】 2D hand-drawn anime, drawn frame by frame. 11 cuts, hard cuts only, only at the times written. 45 seconds, ending exactly at 45.0 s. 16:9, 24 frames a second. No dialogue. Native sound: effects only, no music. No title card, no text.

【REFERENCES】 6 reference images, drawings from the scene just before this one, for designs, place and look only.
<<<image_1>>> = THE FIELD WIDE, the master for style and light. Take: the field, the viaduct, the city, the sun, the sky, the grass, the light, and how the whole picture is drawn. Do not take: its framing as a fixed layout; every other layout is this field in this light, seen from a new position.
<<<image_2>>> = Lucy's face, hair and jacket. Take: her face, the white lock, the bruise, the blood, the jacket, exactly. Do not take: her pose, or the blue trousers at the left edge.
<<<image_3>>> = Lucy's whole costume, hanging limp, seen from below. Take: the jacket, the muddy navy trousers, the white high-tops, the hand wraps. Do not take: the pose, or the man at the top left.
<<<image_4>>> = Gaku's head and upper body. Take: his face, shaved head, skin and bulk, exactly. Do not take: the pose, or the red sleeve at the right edge.
<<<image_5>>> = Gaku from the chest down, Lucy face down by the hatch. Take: his indigo trousers, yellow cord and bare feet; Lucy lying face down; the hatch. Do not take: the framing.
<<<image_6>>> = Lucy and the hatch from straight above. Take: the hatch's square riveted red lid, the mud and grass from above. Do not take: the framing.
What no image shows (the four legs, the oil, the crater, the crash barrier, every new pose and state) is drawn from the words below.

【SCENE INTENT】 Lucy lies dead in the mud where Gaku threw her, and he is walking away. The thing in her spine blasts out of the mud, grows four legs, lifts her dead body in the wrong order and strikes her killer before she knows it exists. Only when he looks back do her eyes turn black: body horror first, then a new threat. It is her, and it is not.

【STYLE】 2D hand-drawn cel animation only, in <<<image_1>>>'s way of drawing: thin tapered ink lines, flat fills, one shadow tone and one highlight tone per colour, eyes drawn as sharp wedges, painted backgrounds of a ruined field and city. Finished colour drawings of Japanese TV action anime. Lines dark warm brown, never pure black. Painted backgrounds: a wide sky of layered clouds, deep blue overhead fading to apricot and rose towards the sun; dense silver-brown grass drawn blade by blade in the near layer; the city and the viaduct as soft shapes in haze. Characters and background are one picture in one light. Live line with a faint boil. Clean colour, no noise or grain. Not 3D, not CG, not photoreal, not live action.

【RULES IN EVERY FRAME】
1 One of each: Lucy, Gaku, the thing and every prop appear once.
2 Bodies: one head, two arms and two legs, joined in order, from any side. The thing always has four legs, rooted between Lucy's shoulder blades.
3 Contact: outlines never cross; a hooked tip against a back is two shapes.
4 Hands: five fingers, the same count in every drawing.
5 Props: one of each, whole; they stay put until something moves them.
6 Designs: as in the reference images and CHARACTERS in every cut; only the state changes written there happen.
7 Cuts: hard cuts only, no dissolves or fades; the first drawing of a cut is finished and on model.
8 Space: the field's geography is fixed; a new layout is the same field from a new position, sizes unchanged.
9 No text, subtitles, logos or watermarks.

【CHARACTERS】
LUCY: dead weight in this take: carried, lifted and turned by the legs, half a beat behind them, head and arms hanging. The first thing of her own that moves is her lower lip.
LOCK LUCY: 1 Deep brown skin, oval face, high cheekbones, wedge-shaped brown eyes, straight dark brows, full lips; a split through the LEFT eyebrow, a purple bruise on the LEFT cheekbone, blood from nose and mouth over the chin. 2 Short black tight curls in a full round shape, one white lock at the front. 3 White wraps on both hands, bloodied at the knuckles; her RIGHT ring finger broken and bent sideways whenever her right hand shows. 4 A crimson zip track jacket with a high collar and an ivory stripe down each sleeve, blotched with dark brown mud and blood; muddy navy track trousers; white high-top sneakers. Nothing added, nothing missing. 5 28, lean and athletic, half Gaku's bulk. 6 Cuts 1 to 3: face down, knees under her, back hunched, head to screen right, eyes closed, neck slack. From cut 4: the jacket split along her spine; from 12.0 s carried by the legs, her feet never touch the ground. From 18.3 s: black tissue on her spine and neck. From cut 9: eyes open and solid black, fine black veins on her cheeks. 7 Expressions may push off model for two or three drawings, then return. <<<image_2>>> and <<<image_3>>> are more exact than these words.
GAKU: bored, heavy and unhurried; feeling shows only in his brows, and only once.
LOCK GAKU: 1 Tan skin, a broad square head on a thick neck, heavy jaw, heavy brows over small deep-set pale eyes, broad flat nose, wide thin mouth. 2 A shaved scalp with a grey stubble shadow. 3 No accessories. 4 Shirtless; loose indigo trousers gathered at the shins, a yellow cord at the waist with its two ends hanging at the front; barefoot. 5 38, a huge heavyweight: barrel chest, heavy belly over hard muscle, a head and a half taller than Lucy. 6 Cuts 1, 3 and 5: far off, back to us, walking away; cut 6: small, near the viaduct. Cut 7: struck in the back, ribs bowing. Cut 8: the ribs knock back into place, healed. 7 As for Lucy; <<<image_4>>> and <<<image_5>>> are more exact than these words.
THE THING: hungry when it strikes, patient once it has her.
LOCK THE THING: four slick cords, glossy black like wet oil, thick as Lucy's forearm at the root between her shoulder blades, bending into long jointed legs, each longer than Gaku is tall, with hooked tips. Black tissue of the same oil up her spine to her neck. Thin lavender highlights, never a glow. One design, always four legs.

【BACKGROUND AND SPACE】 Left and right are the frame's; (a,b) is a% of the width from the left and b% of the height from the top. An open field of crushed silver-brown grass and dark mud at the edge of a ruined city. Fixed in every layout: a long concrete viaduct, an elevated road, along the horizon from the left edge towards the sun; city towers in haze at screen LEFT behind it; the low sun always at screen RIGHT, a hand above the horizon. A square red steel shelter hatch, its riveted lid shut, stands a hand's height out of the mud just beyond Lucy's head. A steel crash barrier stands at the foot of the viaduct's nearest pier. A dead defender lies far off in the grass at left. Gaku is the only person standing.
THE FIELD WIDE, as <<<image_1>>>: low over the grass, looking across the field to the viaduct; horizon line at 52%; the sun at (86,40); grass tips large across the bottom edge; Lucy's spot near at lower right (68,78), the hatch just right of it; Gaku far off at upper left (24,52), small, back to us, walking to the viaduct.
THE STANDOFF: horizon line low, at 75%; open blue sky between the two figures; Lucy at right (72,45) on her four legs, facing left; Gaku at left (18,62) in full figure below the torn barrier, facing right.

【PROPS AND STATE】 The hatch: shut throughout. The crash barrier: whole until 24.7 s, then buckled and torn open. The oil orbs: none until cut 10. The dead defender: still.

【COLOUR KEY】 Clear late afternoon. Deep blue sky fading to apricot and rose at the sun; peach-orange light, cream edges; periwinkle and lavender in fabric shadows; silver-brown grass, near-black mud, a flat red hatch; blood a wet vermilion; the thing glossy black with lavender highlights. One light: the low sun at screen RIGHT: a cream rim on the right edge of every figure, shadows falling to screen left, in warm plum and brown, never black. A rose bounce from below keeps Lucy's skin rich, never grey. Hard-edged flat light and shadow; one brightest point per cut. A thin band of city smoke over the lower third of the sun. The impact frames are effect drawings, not light.
Influences: hand-drawn action impact work, for the hit; creature animation, for the legs, moving in the wrong order with weight that is not hers. Violence told in plain staging and holds, not gore.

【LAYOUT AND TIMING】 What moves are drawings. Every cut is a held layout unless its MOVE says otherwise. Moves happen only where written, and only moves 2D animation can make: the whole drawing slides; a short pan of the background, redrawn every drawing; layers sliding at different speeds. BACKGROUND ANIMATION: the place turns around a character who stays in the frame; the whole background (ground, grass, sky, viaduct) is redrawn by hand every drawing, on ones, its perspective changing drawing by drawing; fast at first, easing to a stop; the character on model throughout. Never a 3D or CG model of the place. Impact grammar: two tight anticipation poses before a strike, then explosive spacing. SMEAR: a limb off model for one or two drawings, snapping back at contact. STRETCH: a smear pulled long along the arc. DRYBRUSH: a jagged wedge of opaque colour. IMPACT FRAMES: drawings in pitch black, white and one accent colour only, hard flat shapes and speed lines radiating from the impact, then full colour snaps back. HITSTOP, only at the HIT: the drawing holds on the contact, impact frames follow, colour snaps back, the drawing shakes twice, smaller the second time, and holds.

【ANIMATION MODE】 Hand-drawn, frame by frame: key poses first, then inbetweens. Full-limited: the legs on ones when they strike and on twos when they creep; Lucy's body on twos, half a beat behind the legs, as dead weight; Gaku on threes, heavy and late; fast action on ones with one or two smears. Never smooth and floating like AI: a little stepped rather than too smooth. Every move on an arc, with anticipation, a snap into the pose, overshoot and settle, follow-through and overlap. Drag: Lucy's hanging arms, head and curls two drawings behind her body, swinging back once; Gaku's cord ends two drawings behind him. Moving holds: bodies still, only grass, curls, cloth and oil moving. No mouth movement. Lucy's eyes open once, in cut 9.

【UNBROKEN ACTION】 Each action is the result of the one before and the cause of the next. A cut changes the layout, not the time: each cut enters mid-action and leaves an action unfinished. Only a written hold stops. The legs act first and Lucy's body follows; nothing of Lucy's own moves until cut 9. Gaze: Gaku looks only ahead, to the viaduct, until 29.5 s, when he looks back over his right shoulder; from 30.1 s Lucy's eyes are on him; in cut 11 their eyes meet. Neither looks out at the viewer.

【VOICE DNA】 No one speaks in this take.

【AUDIO DESIGN】 No background music. Immersive environmental sound design only. Opens on the wind across the grass from screen right, the far city's low hum and a distant tram at screen left. At 2.0 s, total silence. At 3.2 s a deep sub-bass drop and a wet roar break it; then the wind returns. Close and wet: tearing cords, popping stitches, hooked feet sinking into mud, creaking joints, drips of oil. The hit: a dry crack, a bass thump, a steel barrier screaming as it tears. After it, near silence: wind and drips.

【OPENING LAYOUT】 Cut 1 opens on THE FIELD WIDE, already moving.

【CUTS】
CUT 1 (0.0–2.0 s) | THE FIELD STILL
ENTER: the grass already swaying, Gaku mid-stride.
LAYOUT: THE FIELD WIDE.
STAGING: Lucy face down at her spot (68,78), the hatch just right of her head; Gaku far off at (24,52), back to us, walking to the viaduct.
WANTS: Gaku wants to be gone. EMOTION: Gaku bored (weak).
ACTING:
0.0–2.0 s (moving hold): the near grass sways on twos; Gaku walks on, on threes; Lucy does not move.
SFX: the wind, the city's hum; at 1.8 s the wind drops away.
STATE OUT: the field still, Lucy unmoving.

CUT 2 (2.0–3.2 s) | THE SNAP
ENTER: Lucy's dead body, the mud dimpled round her spine.
LAYOUT: from straight above, closer than <<<image_6>>>: her back fills the frame, head at right (85,45), hips at left (15,55), the hatch's corner at (90,8).
STAGING: Lucy alone.
WANTS: the thing wants out. EMOTION: none; a body.
ACTING:
2.0–2.4 s (hold 10 frames): only three blades of grass move.
2.4 s (on ones): because the thing pulls, the pebbles around her snap inward to her spine all at once.
2.7–3.2 s (12 frames): IMPACT FRAMES: acid yellow on pitch black, her body a black silhouette, four hooked yellow strokes and speed lines radiating from her back.
SFX: 2.4 s a sharp tick of pebbles; the impact frames in silence.
STATE OUT: the yellow-on-black impact frame.

CUT 3 (3.2–8.5 s) | THE MUD BLAST
ENTER: the earth already bursting upward as colour returns.
LAYOUT: THE FIELD WIDE.
STAGING: the blast centred on Lucy's spot (68,78); far off at (24,52) Gaku keeps walking to the viaduct and does not turn.
LIGHT: the sun shines through thin rims of flying water; the mud crown in shadow colour, rimmed cream.
WANTS: the thing wants room; Gaku wants to be gone. EMOTION: Gaku bored (weak).
ACTING:
3.2–3.5 s (on ones): because the cords tear free beneath her, the earth blasts up in a hollow crown of black mud.
3.5–6.8 s (on ones): sheets of mud stretch into ropes, then droplets; clods tumble on low arcs; spray hangs; the grass flattens in a ring travelling out to the edges.
3.5–8.5 s (on threes): Gaku, small, walks on, back to us.
6.8–8.5 s (on twos): the mud rains back in separate wet impacts.
SFX: 3.2 s a sub-bass drop and a wet roar; clods landing one by one; the wind returns.
STATE OUT: a crater, Lucy face down in it, the last clods falling.

CUT 4 (8.5–15.0 s) | FOUR LEGS
ENTER: mud still pattering on Lucy's back in the crater.
LAYOUT: from the side at ground level: her body across the frame, head at right (78,60), feet at left (20,62); horizon line at 50%; the hatch on the crater's rim behind her (88,48); the viaduct small at left.
STAGING: the legs grow from between her shoulder blades. LIGHT: thin lavender highlights on the oil.
WANTS: the thing wants to stand. EMOTION: the thing hungry (strong, shown in its speed).
ACTING:
8.5–9.0 s (on ones): because something pushes from inside, the stitches pop one by one along her spine.
9.0–10.4 s (legs on ones, body on twos): four slick black cords tear out of her back, a SMEAR on each tear, and bend into jointed legs; her body jolts half a beat behind each tear.
10.5, 11.0, 11.5 and 12.0 s (on ones): each leg in turn tests the mud with its hooked tip.
12.0–15.0 s (on twos): the legs lift her: arms slack, head hanging, sneakers dangling and swinging back once; the hooked feet step past one another beneath her.
SFX: thread popping, wet tearing; four taps in the mud; creaking joints.
STATE OUT: Lucy hanging face down beneath four bent legs, a body's height above the crater, the sun behind her.
MOVE: BACKGROUND ANIMATION from 12.0 s: as she rises, the place turns half round beneath her, pivoting on her hanging body: the crater's rim, the hatch narrowing to a red line, the grass and the viaduct sweep past behind her, and the sun comes round behind her; fast, then easing to a stop by 15.0 s.

CUT 5 (15.0–20.8 s) | THE WRONG ORDER
ENTER: the legs already straightening under her.
LAYOUT: THE FIELD WIDE, the crater at Lucy's spot: Lucy and the legs one dark shape against the apricot sky beside the sun (72,52), large; Gaku far off at upper left, smaller, still walking away.
STAGING: the legs stand over the crater, Lucy hanging between them.
LIGHT: backlit: Lucy and the legs filled in shadow colour, cream rims on their right edges.
WANTS: the thing wants her upright. EMOTION: Gaku bored (weak).
ACTING:
15.0–16.3 s (on twos): the legs straighten.
16.3 s (on twos): because the legs pull at her back, her hips rise first; at 16.9 s her shoulders follow; her head still hangs.
17.1–18.3 s (on twos): black tissue crawls up her spine and splints her neck.
18.5, 19.2 and 20.0 s (each held 4 frames): her chin lifts in three uneven jerks.
20.4 s (on twos): one strained breath lifts her shoulders. Her sneakers stay clear of the mud.
SFX: wet creaks, the wind; 20.4 s one strained breath.
STATE OUT: Lucy upright in the air between the legs, back to Gaku, beginning to turn.

CUT 6 (20.8–24.1 s) | TURN
ENTER: the legs already turning her towards Gaku.
LAYOUT: behind Lucy, three-quarter: her back and the legs fill the right half (75,45); Gaku small at left (20,55) near the viaduct, back to us.
STAGING: she turns to face screen left, towards him.
WANTS: the thing wants him. EMOTION: the thing hungry (strongest).
ACTING:
20.8–21.7 s (on twos): the legs turn her; her arms swing two drawings behind.
21.8 s (on ones): the rear legs brace, hooks sinking into the mud.
22.3–23.1 s (on twos): because they are about to strike, the front pair coil back in a held anticipation pose.
23.1–23.8 s (on ones): they whip out across the field, a SMEAR on the whip, stretching long towards him.
23.8–24.1 s (on ones): one STRETCH drawing pulls the tips into hooks; a black DRYBRUSH crescent sweeps across the frame.
SFX: 21.8 s hooks biting mud; 23.1 s a tearing rush of air.
STATE OUT: the black crescent across the frame.
MOVE: BACKGROUND ANIMATION 20.8–21.7 s: the place swings a quarter round as she turns, the sun leaving at the right edge, the field, the viaduct and Gaku coming round into the left half; then held.

CUT 7 (24.1–27.6 s) | THE HIT
ENTER: the two hooked tips already arriving from screen right.
LAYOUT: Gaku from behind, waist up, in the left half (30,55); the viaduct's pier and the steel crash barrier just beyond him; field and sky at right.
STAGING: the tips come in from screen right. LIGHT: the sun behind the tips.
WANTS: the thing wants him down. EMOTION: Gaku surprised (weak, hidden).
ACTING:
24.1 s HIT (on ones): both tips strike his back; HITSTOP; then IMPACT FRAMES: white silhouettes on black, a white cross-shaped star at his spine, charcoal wedges and speed lines fanning out.
24.4 s (on ones): colour snaps back, his ribs bowing forward.
24.7–27.6 s (on twos): because the legs keep driving, they carry him into the crash barrier: it buckles, bolts pop, the metal tears open around him.
SFX: 24.1 s a dry crack; 24.4 s a bass thump; 24.7 s steel buckling, bolts pinging, a long metal scream.
STATE OUT: Gaku through the torn barrier, feet in the mud at the viaduct's foot, the tips withdrawing right. MOVE: the drawing shakes twice at the hit, then held.

CUT 8 (27.6–30.1 s) | HE LOOKS BACK
ENTER: Gaku still sliding, his feet trenching the mud.
LAYOUT: Gaku in full figure in the left half (28,55) at the viaduct's foot, the torn barrier behind him, the field to the right.
STAGING: he faces screen left, away from Lucy. LIGHT: his right edges rimmed cream.
WANTS: Gaku wants to know what hit him. EMOTION: Gaku interested (medium, in the brows only).
ACTING:
27.6–28.9 s (on threes): his bare feet trench two furrows as he stops.
29.0 and 29.3 s (on ones): his bowed ribs knock back into shape, a SMEAR on each knock, healed.
29.5–30.1 s (on threes): because he wants to see, eyes first, then head: he looks back over his RIGHT shoulder towards screen right, and his brows rise a fraction. For the first time he is not bored.
SFX: mud ploughing; 29.0 and 29.3 s two dull pops of bone.
STATE OUT: Gaku looking back over his right shoulder, brows raised.

CUT 9 (30.1–34.4 s) | WHAT DID HE SEE
ENTER: Lucy's face, her eyes just opening.
LAYOUT: Lucy's face fills the frame, three-quarter, facing screen left, as in <<<image_2>>> but closer, sky behind; the white lock at upper left.
STAGING: Lucy alone. LIGHT: a cream rim along the right edge of her face, the rose bounce from below.
WANTS: what is in her wants to see him. EMOTION: Lucy's own fear (strong, only in the lip).
ACTING:
30.1–31.5 s (on ones): because Gaku looked, her eyes open and black floods her pupils, then her irises, then the whites, until both eyes are solid black.
31.5–32.5 s (on twos): fine black veins fork across her cheeks.
32.5–33.4 s (on twos): her bloody lower lip trembles.
33.4–34.4 s (hold 24 frames): perfectly still. No glow.
SFX: near silence: wind, one drip of oil.
STATE OUT: her face still, eyes solid black, veins on her cheeks.

CUT 10 (34.4–39.6 s) | THE BROOD
ENTER: a bead of black oil already swelling on the tip of a front leg.
LAYOUT: the hooked tip of a front leg against the sky, centred (50,45).
STAGING: the orbs hang in the air around Lucy; Gaku out of frame at left. LIGHT: each orb with a lavender reflection and a cream rim on its right.
WANTS: the thing wants weapons. EMOTION: the thing patient (strong, hidden).
ACTING:
34.4–35.9 s (on ones): a bead of oil grows on the tip, stretches on a thread and pinches free.
35.9–37.4 s (on twos): dozens of floating orbs hang around her, sagging and swaying.
37.7 s (on ones): one flattens into a cleaver blade.
38.5 s (on ones): another draws out into a long spear. Nothing fires yet.
SFX: thin wet stretching, drips, orb touching orb.
STATE OUT: Lucy on her legs at right among the orbs, the spear turning towards Gaku.
MOVE: BACKGROUND ANIMATION from 35.9 s: the drawing widens from the tip to Lucy whole as the place turns a slow quarter round her; sky, orbs and the far viaduct redrawn every drawing, the near orbs passing faster than the far ones; easing to a stop by 39.0 s with Lucy on her legs in the right half (72,48), facing left.

CUT 11 (39.6–45.0 s) | THE POINT OF THE SPEAR
ENTER: the spear still turning to point at him.
LAYOUT: THE STANDOFF.
STAGING: Lucy at right on her four legs, facing left, eyes solid black, her broken right hand hanging in view; Gaku at left in full figure below the torn barrier, facing her; a half-formed oil spear hangs between them, pointing left at him.
LIGHT: the sun behind Lucy, rimming her cream; Gaku lit full on his front.
WANTS: Lucy wants him; Gaku wants to understand. EMOTION: Gaku wary (medium); Lucy unreadable (strongest, hidden).
ACTING:
39.6–41.0 s (on twos): the spear settles; everything settles and holds.
41.0–45.0 s (moving hold): only the oil moves, creeping on twos; one droplet stretches from the spear's underside. Ends sharp at 45.0 s, in full colour.
SFX: wind, a slow wet creak of oil.
STATE OUT: the two facing each other across blue sky, the spear between them, the droplet stretching.

【PERFORMANCE ARC】 LUCY: a body moved by something else, lifted in the wrong order; when her eyes turn black someone looks out of her again, and the lip that trembles is hers. GAKU: bored and walking away; struck and healed; he looks back, and for the first time he is not bored. THE THING: from torn cords to legs that walk, strike and make weapons.

【STRUCTURAL LOGIC】 The body moves first: legs, hips, shoulders, head, and last her eyes. From the still field to the two facing each other across open sky, before anything is fired. The place turns round her three times as the thing takes hold: as it lifts her, as it turns her on him, as it arms itself.

【ANIMATION LOCKS】 Volume and weight; nothing passes through anything; five fingers. Lucy's arms, head, curls and sneakers drag behind her body; the legs carry her whole weight and bend under it. The blast and the hit pass into mud, grass, cloth and bodies; clods bounce once and settle; mud gives under every hooked foot. Smears last one or two drawings, then snap back on model. Impact frames only at the snap and the hit; hitstop only at the HIT. Background animation only where a MOVE names it, the characters on model while the place turns. On model in every drawing; no morphing; no motion blur, no glow, no flare, no transparent trails.

【AUDIO LOCKS】 No dialogue: no words, no whispers. Breaths are sounds, not syllables. No music, no narrator, no sound without a source.

【CONTINUITY LOCKS】
POSITIVE: Lucy, Gaku and the thing as their LOCKS and the reference images in every drawing. The viaduct and city at screen LEFT, the sun at screen RIGHT, except while the place turns. The hatch stays shut. From 12.0 s Lucy's feet never touch the ground; from cut 9 her eyes are solid black; from 24.7 s the barrier is torn.
NEGATIVE: two of one character or prop; bodies crossing or merging; extra, missing or fused fingers or legs; a second person standing; props appearing, vanishing or doubling; changes to faces, hair or costume except as written; dissolves, fades, or cuts except at the times written; a look out at the viewer; 3D, CG, photoreal or live-action rendering, or a 3D model of the place turning; text or logos; glow on the eyes or the oil; anything fired or thrown; Gaku falling or dying; the hatch opening.

【GENERATION PRIORITY ORDER】
1 The 2D hand-drawn style, and Lucy, Gaku and the thing on model, as in the reference images
2 The field's geography and its one light: the viaduct left, the sun right
3 Acting and timing: the order of the rising, the coil and the hit, the holds, the cuts at their times
4 Layout, staging and the background animation
5 Colour key
6 Sound

【FINAL STATE】 Dread with a pulse in it: she has come back as something that frightens even him, and the next thing to move will be the spear.
```

## Take log

| Take | Where and how | Cost | Verdict |
| --- | --- | --- | --- |
| B1 | Made by the author on Higgsfield as a 480p draft: 848×480, 24 fps, 45.04 s, 1081 frames, AAC stereo | About 45 credits (the quote) | The author's to give; my check is below |

## My check of take B1 (19 December)

How I checked:
- cut detection over the whole take;
- contact sheets at about 70 moments;
- crops of the legs, of Gaku in the field and of the standoff;
- take A's last frame beside B's opening;
- loudness and low bass every 0.25 s;
- Whisper small, listening for words.

I did not watch it at full speed with sound in a player.

What held:
- **Cuts:** found at 2.0, 3.2, 8.5, 15.0, 20.8, 24.1, 27.6, 30.1, 34.4 and 39.7 s. Every written cut landed within two frames. There is one extra cut at 10.0 s inside cut 4, from Lucy's back seen close to the side layout.
- **No opening board:** the take opens on the field.
- **Lucy's face in cut 9 matches reference 2:** the white lock, the split left brow, the bruise on the left cheek, blood from nose and mouth. Her eyes flood black from 30.3 to 31.8 s, and the veins fork from 32.6 s.
- **Gaku:** shaved head, indigo trousers, yellow cord, bare feet.
- **Background animation came out in all three cuts:**
  - cut 4, 12.0–15.0 s: the place turns under her until the sun is behind her;
  - cut 6, 21.0–22.2 s: it swings from the sun to the viaduct, with Gaku small beneath it;
  - cut 10, 35.9–38.2 s: it turns as the drawing widens, and Lucy ends in the right half.
- **Impact frames:**
  - the snap, 3.08–3.21 s: a yellow burst with black hooked strokes, three drawings;
  - the hit, 24.42–24.54 s: a white cross-shaped star on black, then a white burst; colour is back at 24.56 s.
- **Smears:** the cords bursting out (about 9.0 s) and the whip (23.7 s).
- **The wrong order in cut 5:** hips, then shoulders, black tissue up the spine, then the chin.
- **The standoff:** horizon low; Gaku at left in full figure before the torn fence; Lucy at right on the legs; the spear between them; the dead defender in the grass.
- **Sound:**
  - the wind fades to near silence at 2.0–2.7 s (−53 to −57 dBFS);
  - the low hit peaks at 3.25 s;
  - Whisper found no words;
  - the peak is −3.0 dBFS.

Faults:
- **More than four legs in several drawings:** about six at 13.0, 35.9 and 39.0 s, so it reads as a spider. There are four at 11.6 and 22.8 s.
- **Gaku in cuts 1 and 3 is mid-distance and near the centre,** not small at upper left. He walks slowly away, back to us. So the join from take A's last frame is a cut to a new layout of the same field, not a continuation: A's Lucy is near and large, B's smaller and further off.
- **The snap's flash is three drawings at 3.08 s,** not 12 from 2.7 s. The low hit starts at 2.75 s, before the flash.
- **Gaku is not carried through the barrier:** the tips withdraw, and the fence behind him is left buckled.
- **The ribs knocking back in cut 8** do not show in the stills.
- **Cut 10: Lucy faces out at the viewer** from 35.9 to 37.4 s. At the standoff's size, her black eyes read like sunglasses.
- **The barrier is a mesh fence on posts,** not a crash barrier.
- **An unwritten bass boom** at 39.75 s, on the cut to the standoff.
- **The hatch in cut 4 is a flat red lid lying in the mud,** not the raised box take A drew.
