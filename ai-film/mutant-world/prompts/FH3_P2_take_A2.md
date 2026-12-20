# FH3 remake: FOOTHOLD · KNOCK TWICE 2 of 3 · take A2, faster, from a start frame (1:30–2:15)

**Not used.** The author made A2 from their own prompt, "GROUND STUDY 04" (`FH3_P2_take_A2_author_prompt.md`). This prompt was never sent; it is kept as written, with the take log at the end.

The author on take A1 (`FH3_P2_take_A.md`), 20 December: "This is so bad... It is not fast paced to fuckin slow....we will use start frame only...". Asked which take comes next, the author chose "Remake 2A, faster": the same beats 01 to 07, starting from part 1's last frame, with no references.

## Why A1 was slow (my check of it, 20 December)

- **Kling followed my timing.** It cut at 2.0, 7.17, 11.38, 13.38, 16.58, 22.58, 25.79, 30.21, 34.21, 36.21, 39.62 and 42.54 s, against the 2.0, 7.2, 11.4, 13.4, 16.6, 22.6, 25.8, 30.2, 34.2, 36.2, 39.6 and 42.4 I wrote. It moves more than part 1 overall: a mean frame-to-frame change of 8.3, against 4.5 and 4.8 for part 1's takes.
- **The slowness is mine:**
  - Two 45 s takes gave beats 01 to 07 twice the doc's time.
  - The prompt asked for a 2 s opening hold.
  - The palm, healing, line, fist and her hand took 9 s (4–13.4 s), and 8–10 s barely moves (0.6 to 0.7 a second).
  - Gaku was on threes and "unhurried"; the fist closed "slowly, every finger".
  - Slow stretches also came at 30–34 s (the rail, 1.1 to 1.5 a second), 36–39 s (the empty street) and 42.5–45 s (the end, 0.4 to 0.8).
- **What worked:** the spear, the line on his lips, four Gakus round her, the silver shoulder into the pier, the drop into the city, the clock-tower uppercut and the tram roof.

## My choices (the author's to change)

- **Start frame only, the author's decision.** Kling 4.5 Preview cannot combine a start frame with references, so there are no reference images. The take starts exactly on the start image and takes its whole look from it. Characters not in it (Lucy's face close, Gaku's face close, the city, the tram, the copies) are drawn from words. Faces may drift further from part 1 than in A1, which had references.
- **No sacrificial cut.** The opening board only happened with references. The take moves from its first drawing: the spear in the start image is already flying.
- **Faster, by design:**
  - 11 cuts, not 15, with two long unbroken runs (cut 4, 6.8 s, and cut 6, 6.6 s).
  - Palm to her hand: 6 s, not 11.4.
  - Nothing on threes; ones for all action and travel; twos only for the line, the healing and her hand.
  - No holds longer than 0.8 s; a PACE section says so.
  - The freed time goes to more fighting: one more strike in the four-Gaku fight (her rear legs into a copy's chest), the passengers seen from inside the tram, a second exchange in the sky (he blocks her legs with a silver forearm, then hammers her down), and the fall to the tram as background animation. The ending has her already levering herself up as he turns away, ending mid-action.
- **From the review the author pasted (20 December), the parts that fit the author's rules:**
  - Smears are allowed off model, so "on model in every drawing" is gone. Anticipation, contact, recovery and rest stay on model.
  - "Gore" is out of the negatives; blood and wounds stay visible.
  - Fewer cuts, longer runs of action, much more background animation, and curved perspective in the action.
  - Not used: the review's "8–14mm fisheye" and other camera words, because of the author's rule for 2D prompts. It became EXTREME CURVED PERSPECTIVE drawn into the layout. Splitting part 2 into further takes is left until this take is seen.
- **The silver stays on the shoulder.** The review saw A1's silver spread beyond his shoulder, so it is now locked to the left shoulder and upper arm.
- **The start image shows Lucy's thing with more than four thin legs**, as part 1's last frame drew it. The prompt asks for four. Kling may keep what the frame shows.
- **From the Super Cube and Jujutsu Kaisen notes the author pasted (20 December, no instruction with them; applying them is my reading):**
  - Faces are turned away, shadowed or small in the fastest drawings, and clear only where the action breathes. That is how Super Cube's animator kept fast cuts on model, and it should also help a take with no references keep its faces.
  - Breaking concrete bursts into hand-drawn cubic chunks.
  - Bodies rebound off pillars, rails and tower faces, using the place in three dimensions.
  - The few beats that breathe (the line, her hand, her look at the street, the hitstops) are kept for contrast, after the critique that Super Cube ran "too fast to feel".
  - Left for the free edit, not the prompt: THE COST (cut 8) in black and white with only the blood red, and a letterbox for the climax. Both can be graded after the take is made, and neither has been asked of Kling.
  - Not used: replaying one punch from several angles, which breaks the prompt's rule that a cut never repeats time.
- **From the notes on nian41's Jujutsu Kaisen fight that the author pasted next (20 December, again no instruction; my reading):**
  - Speed that serves the story: a PACE line says every burst is Lucy throwing everything she has at a man who answers each time with one heavy move, so the speed shows the gap between them rather than running at one flat pitch.
  - His shape-changing gavel used the place in three dimensions (vaulting, yanking a catwalk down). Lucy's four legs are her version: they plant, hook, vault and haul on what is drawn there. One beat changes to show it: in cut 7 her legs hook the tower's window frames to haul her out, and the whole front tears loose with them. The facade that kills people in cut 8 now falls because of her, which gives her look at the street in cut 9 its weight. This is a story choice, the author's to undo; before, the front simply came apart.
  - Hand-painted light: the low sun falls between the towers through smoke and dust in flat, hard-edged painted shafts, never glow, and inside the office the only light is the windows' shapes on the floor. The theatre spotlights of that fight have no source in this place, so they are not used.
  - Cleanup onto model: Kling has no second pass, so the faces rule above (faces turned away in the fastest drawings, clear and on model where the action breathes) stands in for it.
- **The light:** in the start image the brightest glow is low on the horizon at left of centre, behind Gaku. A1's prompt said the sun was at screen right; this follows the frame.

## The start image

`MW_P2A2_start_frame.png`, 1920×1080: part 1 take B's last frame (frame 1080, 45.0 s), taken from the free 1080p upscale (`tools/upscale/`). It is in the scratchpad, not in git.

```
ffmpeg -i B_1080.mp4 -vf "select=eq(n\,1080)" -frames:v 1 MW_P2A2_start_frame.png
```

What it shows (positions as % of width and height):
- A low horizon at about 80%, two thirds of the frame open sky: deep blue at the top, apricot and pink low.
- The concrete viaduct at the left edge, with the torn fence behind Gaku.
- Gaku at (15,75): small, full figure, crouched and facing right.
- A fallen man in the grass at (28,80).
- The black oil spear at (65,63) in flight towards Gaku, point left, with a small black blade floating above it at (66,58).
- Lucy at (84,62) hanging on her thin black legs, facing left: red jacket, navy trousers, white sneakers clear of the grass.

## Settings

| What | Value |
| --- | --- |
| Model | Kling 4.5 Preview (on Higgsfield: `kling_4_5_preview`, `prompt_mode` `director`) |
| Inputs | The text below, and `MW_P2A2_start_frame.png` as the start image. No references and no end image. |
| Length | 45 s |
| Aspect | 16:9 |
| Resolution | A 480p draft (`draft: true`), about 45 credits as for A1; finishing a keeper at 1080p is about 112.5 more |

## The prompt (send the text between the fences as it stands)

```text
【TITLE】 MUTANT WORLD · FOOTHOLD · KNOCK TWICE 2 OF 3 · ONE HUNDRED PERCENT · TAKE A (1:30–2:15)

【FORMAT】 2D hand-drawn anime, drawn frame by frame. 11 cuts, hard cuts only, only at the times written. 45 seconds, ending exactly at 45.0 s. 16:9, 24 frames a second. Spoken in Japanese: one line. Native sound: voices and effects, no music. No title card, no text.

【START IMAGE】 The take begins on the start image and moves from its very first drawing: no hold on it. The start image is the drawing just before this scene and the master for everything: the style, the line, the colour, the light, the place and the characters' designs. Every later drawing is drawn the same way, in the same light.

【PACE】 Fast. Sakuga fight animation at full speed, never slow motion. Nothing lingers: no hold longer than 0.8 s, no pause between actions, no character standing and waiting. Every cut enters mid-action and leaves mid-action. When one action ends, the next has already begun. The speed tells the story: every burst is Lucy throwing everything she has, her four legs, the oil and the place itself, at a man who answers each time with one heavy move.

【SCENE INTENT】 The standoff breaks. His hand heals; hers never will. He splits into four, crushes her through the viaduct's pier into the city below, and they fight through a moving tram, along the elevated rail and down through an office tower, whose front she tears loose onto the people in the street. She looks at the street once, and it costs her: he blasts her into the sky and down onto a stalled tram, and turns to leave again. She is already getting up. He is barely trying; she holds nothing back.

【STYLE】 2D hand-drawn cel animation only, drawn exactly as the start image: flat 2D cel paint, thin tapered ink contours in dark warm brown (never pure black), broad cel shadows, one shadow tone and one highlight tone per colour, hand-painted backgrounds of ruins and city, painted skies of layered clouds, deep blue overhead, apricot and pink low. Finished colour drawings of Japanese TV action anime. Characters and background are one picture in one light. Live line with a faint boil. Clean colour: no hatching, no noise or grain. Not 3D, not CG, no CG sheen, not photoreal.

【RULES IN EVERY FRAME】
1 One of each: Lucy, the thing, the tram, the clock tower and every prop appear once. Gaku appears once, except in cuts 4 and 5: exactly FOUR Gakus until 17.0 s; then one again.
2 Bodies: one head, two arms, two legs, joined in order, from any side. The thing has exactly FOUR legs, two front and two rear, rooted between Lucy's shoulder blades; no extra thin tendrils.
3 Contact: outlines never cross; a heel against a jaw is two shapes; every blow lands on a drawn contact before anything breaks.
4 Hands: five fingers. Lucy's RIGHT ring finger is broken and bent sideways; her right hand cannot grip; weapons only in her LEFT hand.
5 Props: one of each; they stay put until something moves them; broken things stay broken.
6 Designs: as in the start image and CHARACTERS; only the state changes written there happen. Lucy never heals.
7 Cuts: hard cuts only; the first drawing of a cut is finished.
8 Space: the geography is fixed (BACKGROUND AND SPACE).
9 No text, numbers, subtitles, logos or watermarks; no writing on signs, the tram or the clock.

【CHARACTERS】
LUCY: hurt and furious, holding nothing back. Her feeling shows in her jaw, her breath and her broken hand, never in the black eyes.
LOCK LUCY: 1 Deep brown skin, oval face, high cheekbones, full lips; both eyes solid black, whites included, never glowing; branching black veins over her temples and cheeks; a split through the LEFT eyebrow, a purple bruise on the LEFT cheekbone, blood from nose and mouth. 2 Short dense black corkscrew curls, one white lock at the front. 3 Bloodied white wraps on both hands; her RIGHT ring finger broken and bent sideways. 4 A crimson zip track jacket, high collar, an ivory stripe down each sleeve, split up the back, blotched with mud and blood; muddy navy track trousers; white high-top sneakers. 5 28, lean and athletic, half Gaku's bulk. 6 She hangs or swings on her four legs, sneakers clear of the ground. From cut 6: concrete dust on her. From 40.0 s: her right sleeve torn away at the shoulder. Her wounds stay open; blood stays visible.
GAKU: bored, heavy, fast without effort; he switches powers inside a single movement; feeling shows only in his brows.
LOCK GAKU: 1 Tan skin, a broad square head on a thick neck, heavy jaw, heavy brows over small deep-set pale eyes, broad flat nose, wide thin mouth. 2 A shaved scalp with a grey stubble shadow; clean-shaven face. 3 No accessories. 4 Shirtless; loose indigo trousers gathered at the shins, tied with a mustard-yellow cord, its two ends hanging at the front; barefoot. 5 38, a towering heavyweight: barrel chest, heavy belly over hard muscle, a head and a half taller than Lucy. 6 His wounds regenerate in one order, fast: tendons draw together across the opening, muscle fills it, skin seals from the rim, two wet clicks; his blood stays on the outside. In cut 4: three copies of him, each solid with its own weight and shadow and a plain dark cord; only the original has the yellow cord. In cuts 5 and 9 only his LEFT shoulder and upper arm turn to silver metal, the rest of him skin, then back to skin. From cut 6 he flies.
THE THING: Lucy's four legs, fast and vicious; they brace, swing, catch and strike for her.
LOCK THE THING: exactly four long jointed legs of glossy black oil, thick as her forearm at the root between her shoulder blades, each longer than Gaku is tall, with hooked tips; thin lavender highlights, never a glow. Their tips shed floating oil spheres; a sphere can form a weapon of viscous black crude with strings, drips and a lavender glint. The oil never turns to metal or opens portals.

【BACKGROUND AND SPACE】 Left and right are the frame's; (a,b) is a% of the width from the left and b% of the height from the top.
THE FIELD, as the start image: the high field of silver-brown grass, horizon low at about 80%; the concrete viaduct and a torn fence at the LEFT edge; the brightest glow low on the horizon at left of centre, behind Gaku. Gaku at left (15,75), Lucy at right (84,62); a fallen man in the grass at (28,80).
THE CITY: beyond the viaduct the ground falls away to a populated city far below: an avenue of glass-fronted office towers, shops with awnings, cars and people; a red two-car tram on an elevated steel rail down the avenue's middle; a stone clock tower with a white face above the roofs at the avenue's end; smoke in the streets.

【PROPS AND STATE】 The oil spear: in flight at the start; through Gaku's right palm at 1.4 s; ripped out and thrown down at 2.2 s. The small floating blade: melts back into an orb at 0.6 s. The oil cleaver: in Lucy's LEFT hand from 9.0 s. The viaduct's nearest pier: holed through at 15.2 s. The red tram: moving; its windows broken by Lucy at 19.6 s; stalled from cut 8; its roof dented at 40.0 s. The office floor: smashed at 25.0 s. The facade: torn loose by Lucy's legs at 27.2 s; falling from 28.0 s. The clock tower: whole.

【COLOUR KEY】 Late afternoon, as the start image: apricot low sun, deep blue sky, periwinkle shade, peach edges; silver-brown grass, near-black mud; the tram a flat warm red; his silver a cold flat grey-white with hard highlights; blood wet vermilion; the oil glossy black with lavender glints. One light, the low apricot sun: low at screen left in the field, low between the towers in the city; peach rims, long shadows, smoke turning the streets violet-black. In the city the low sun falls between the towers through the smoke and dust in hand-painted shafts: flat, hard-edged painted shapes, part of the background painting, never glow. Inside the office the only light is the sun through its windows, laid across the floor in long flat window shapes. Hard-edged flat light and shadow. The impact frames are effect drawings, not light.

【LAYOUT AND TIMING】 What moves are drawings, and in this take the layouts move a lot. EXTREME BACKGROUND ANIMATION, where a cut's MOVE names it: the place itself is redrawn by hand every drawing, on ones, its perspective and horizon changing drawing by drawing: it turns around the fighters, dives under bodies, travels beside a thrown body, whips past falling concrete, and turns upside down in the air, then resolves to a readable contact drawing at each hit. Landmarks (the viaduct, the rail, the clock tower) keep the space readable. EXTREME CURVED PERSPECTIVE in every action layout: edges bending outward, strong foreshortening, near limbs huge, near layers crossing the frame; faces and contacts clear near the centre. Elsewhere: the whole drawing slides; a pan of the background, redrawn every drawing; layers sliding at different speeds, the near layer fastest. Never a 3D or CG model of a place. Bodies use the place in three dimensions: they rebound off pillars, rails, floors and tower faces, and Lucy's four legs plant, hook, vault and haul on whatever is drawn there: the place itself is her weapon and her way through. DEBRIS: breaking concrete, glass and asphalt burst into hand-drawn chunks, many of them cubic, each with one flat lit face and one flat shadow face, tumbling on ones, the near ones large and crossing the frame. Impact grammar: two tight anticipation drawings, then explosive spacing. SMEAR: the striking limb wildly off model for ONE or TWO passing drawings, stretched along its arc as solid tapered ink, snapping back to clean anatomy at contact, then immediate recoil; curls, cuffs, blood and grit arrive after the body. IMPACT FRAMES: ONE drawing in black on white, ONE reversed silhouette, hard flat shapes and speed lines, then full colour. HITSTOP, only at the two HITS: the drawing holds on the contact for three drawings, the impact frames follow, colour snaps back, the drawing shakes twice, smaller the second time.

【ANIMATION MODE】 Hand-drawn, frame by frame, at 24 frames a second. On ones (a new drawing every frame): all action, every strike, every fall, every smear, and everything during background animation. On twos (each drawing held two frames): only Gaku's line, the healing and Lucy's hand. Nothing on threes. Never smooth and floating like AI: a little stepped rather than too smooth. Every move on an arc, with anticipation, a snap into the pose, overshoot and settle, follow-through and overlap. Drag: Lucy's curls and torn cuffs two drawings behind; Gaku's cord ends two drawings behind him. Faces in fast action: during smears, swings, falls and travel, faces are turned away, in shadow or small; faces are clear and on model where the action breathes: Gaku's line, Lucy's hand, her look at the street, and the end. Contrast: the few beats that breathe make the speed around them felt. Gaku's mouth moves only on his words. Lucy's black eyes do not blink.

【UNBROKEN ACTION】 Each action is the result of the one before and the cause of the next. A cut changes the layout, not the time: each cut enters mid-action and leaves an action unfinished. Gaze: Lucy's black eyes are always on Gaku or where he will be, except at 31.6–32.4 s, when they go to the street; Gaku looks at her, or past her when bored. Neither looks out at the viewer; a face seen whole is always turned at least a quarter towards the other.

【VOICE DNA】
GAKU: Japanese; a deep conversational bass, almost bored; quiet, no effort, never shouting.
LUCY: Japanese; a low, rough adult alto with an audible intake of air. She says no words in this take.

【AUDIO DESIGN】 No background music. Immersive environmental sound design only. Every sound hits on its contact, close and hard, as each cut's SFX says; screams have no words. Under everything: wind, the city's hum, far sirens.

【OPENING LAYOUT】 Cut 1 is the start image, already moving.

【CUTS】
CUT 1 (0.0–1.4 s) | THE SPEAR
ENTER: the start image: the spear already flying left at Gaku.
LAYOUT: the start image.
ACTING:
0.0–1.4 s (on ones): the spear streaks left across the gap at full speed; the small blade above it melts back into an orb; Gaku's RIGHT palm snaps up to meet it.
SFX: a tearing rush of air.
STATE OUT: the spear's point a hand's length from his raised palm.
MOVE: 0.0–1.4 s a pan of the background with the spear: the grass and sky slide right as it flies left, the near grass fastest.

CUT 2 (1.4–5.8 s) | THE PALM
ENTER: the spear's point already touching his palm.
LAYOUT: from the side at hand height, in curved perspective: his raised RIGHT palm at left (35,45), his face beyond it, sky behind.
EMOTION: Gaku bored (strong).
ACTING:
1.4 s (on ones): the spear punches through his palm; the drawing holds two drawings on the contact; the point bursts out of the back of his hand, blood and grit after.
1.6–2.2 s (on ones): his LEFT hand grips the shaft and rips it out, oil strings snapping; he throws it down out of the frame.
2.2–3.2 s (on twos): the hole heals fast in its order; two wet clicks at 3.0 and 3.2 s; the blood stays on the outside.
3.4–4.8 s (on twos): he speaks, his mouth moving only on the words, eyes on her.
4.9–5.8 s (on ones): his fist snaps shut, knuckles cracking.
DIALOGUE: GAKU at 3.4: 「今ので、一割だ。」 (low, flat, almost bored)
SFX: 1.4 s a wet crack of bone; 1.8 s wet tearing; 3.0 and 3.2 s two wet clicks; 4.9 s knuckles cracking.
STATE OUT: his closed fist.

CUT 3 (5.8–7.4 s) | HER HAND
ENTER: Lucy's RIGHT hand already trying to close.
LAYOUT: matching cut 2: her open RIGHT hand at left (35,45), where his palm was; her face beyond it, three-quarter, black eyes towards Gaku at screen left.
EMOTION: Lucy rage (strong), the fear only in the hand.
ACTING:
5.8–6.8 s (on twos): she tries to close it; four fingers curl; the broken ring finger stays bent sideways; it will not close.
6.8–7.4 s (on ones): she bares her teeth and her four legs tense to spring.
SFX: a ragged intake of breath; wraps creaking.
STATE OUT: her legs launching her.

CUT 4 (7.4–14.2 s) | FOUR OF HIM
ENTER: Gaku already charging at her.
LAYOUT: low over the grass in extreme curved perspective: Gaku charging in from screen left, Lucy springing at him from screen right.
EMOTION: Lucy rage (strongest); Gaku bored (strong).
ACTING:
7.6 s (on ones): as his foot lands, three bodies shear out of his silhouette: exactly FOUR Gakus, each solid, each with its own shadow.
7.7–9.0 s (on ones): the four close on her from four sides.
9.0 s (on ones): the oil cleaver forms in her LEFT hand; she swings it at the left copy.
9.3 s (on ones): the left copy catches the blade in both hands.
9.8 s (on ones): two anticipation drawings, a SMEAR, and the right copy's knee lands in her stomach; she folds round it; spit and blood after.
10.4 s (on ones): her front leg lashes at the front copy; he catches it near its hooked tip.
10.6–11.8 s (on ones): because he holds it, she swings round that grip on her other legs.
11.8 s (on ones): two anticipation drawings, a SMEAR, and her heel lands on his jaw; his head snaps back; the jaw heals, two wet clicks.
12.2 s (on ones): the copy behind her grabs for her; her two rear legs drive back into his chest and throw him off.
12.6–14.2 s (on ones): she lands in the gap they leave; the original already charging through it, shoulder first.
SFX: 7.6 s three tearing shears; 9.3 s a wet slap of oil caught; 9.8 s a heavy thud, her breath knocked out; 11.8 s a crack of jaw, two wet clicks; 12.2 s a heavy double thud.
STATE OUT: the original's shoulder an arm's length from her side.
MOVE: EXTREME BACKGROUND ANIMATION 7.7–14.2 s: the field and the viaduct turn continuously around Lucy as the four circle and close, rising from grass level to above their heads for the swing and diving back down to the grass for her landing, on ones.

CUT 5 (14.2–18.0 s) | SILVER SHOULDER
ENTER: the original already driving in, shoulder first.
LAYOUT: from the side: the viaduct's pier at left (22,45); Lucy at centre (50,45); the original coming in from screen right.
EMOTION: Gaku bored (strong).
ACTING:
14.2–14.6 s (on ones): two tight anticipation drawings: in the same movement his LEFT shoulder and upper arm turn to silver metal, the rest of him skin.
14.6 s HIT (on ones): the silver shoulder hits her side; HITSTOP; IMPACT FRAMES.
15.0–16.0 s (on ones): colour back; he drives her sideways into the pier; the concrete bursts and she goes through it.
16.0–17.0 s (on ones): her white sneaker drags along the broken concrete, throwing sparks.
17.0–18.0 s (on ones): the three copies run back into him and vanish into his outline: one Gaku, his shoulder skin again.
SFX: 14.6 s a metal clang, then the pier bursting; sparks scraping; three soft wet snaps.
STATE OUT: Lucy bursting through the pier's far side.

CUT 6 (18.0–24.6 s) | INTO THE CITY
ENTER: Lucy already bursting out of the pier's far side into open air.
LAYOUT: in extreme curved perspective, travelling with Lucy: the whole avenue far below, the towers, the elevated rail, the red tram moving along it.
EMOTION: Lucy rage (strongest), fear in her flailing legs.
ACTING:
18.0–19.6 s (on ones): she drops towards the avenue, legs flailing, concrete chunks tumbling with her.
19.6 s (on ones): she skims in through a side window of the moving red tram, the glass bursting.
19.7–20.8 s (on ones): inside the tram: terrified passengers ducking and screaming in the near layer as she smashes past them.
20.8 s (on ones): out through the far window into the air above the avenue.
21.0–21.8 s (on ones): Gaku flies down at her from above, arms back.
21.8 s (on ones): one of her legs hooks the elevated rail.
21.9–23.0 s (on ones): because it holds, she swings round the rail and back up at him, the cleaver in her LEFT hand.
23.0 s (on ones): two anticipation drawings, a SMEAR, and the cleaver cuts across his chest; blood after.
23.2–24.6 s (on twos): the cut heals in its order as his joined fists rise above his head; two wet clicks.
SFX: wind roaring; 19.6 s glass exploding; screams without words; tram wheels on the rail; 21.8 s a hook clanging on steel; 23.0 s a wet slice; two wet clicks.
STATE OUT: his joined fists already coming down.
MOVE: EXTREME BACKGROUND ANIMATION 18.0–23.0 s: the drawing falls with her: the city rushes up and turns past her, upside down for a moment; inside the tram the seats, poles and passengers slide past fastest; at the rail the avenue wheels round the swing, on ones.

CUT 7 (24.6–28.0 s) | THROUGH THE FLOOR
ENTER: his joined fists already coming down on her back.
LAYOUT: an office floor in a tower beside the rail, in curved perspective: desks, windows at the back; Lucy at the centre (50,40).
EMOTION: Gaku bored (medium).
ACTING:
24.6 s (on ones): his joined fists hammer her back; she smashes in through the windows.
25.0 s (on ones): she smashes down through the office floor; desks, paper and concrete burst.
25.2–26.4 s (on ones): the floor breaks away round the hole in tumbling cubic chunks; she rebounds off a concrete pillar.
26.4–28.0 s (on ones): her four legs hook the window frames of the tower's front and haul her up out of the rubble; the whole front tears loose with them and begins to slide.
SFX: a crushing blow; concrete and glass bursting; steel frames shrieking.
STATE OUT: the facade beginning to slide.

CUT 8 (28.0–31.6 s) | THE COST
ENTER: the facade already sliding down.
LAYOUT: at street level, looking up the avenue: the tower's facade sliding down like a curtain across the upper half; a shop with a torn awning at left (20,70); an overturned car at right (75,78); people across the bottom; the red tram stalled on its rail beyond.
EMOTION: terror (strong, shown).
ACTING:
28.0–29.4 s (on ones): the facade crashes down; people run; falling concrete crushes several of them.
29.4–30.6 s (on twos): dust rolls through; the torn awning settles over still bodies, blood on the paving; one survivor crawls towards the overturned car.
30.6–31.6 s (on ones): a paving slab jumps as the next hit lands above.
SFX: a long roar of falling concrete; screams without words, cut short; 30.6 s a deep thud from above.
STATE OUT: the survivor still crawling.

CUT 9 (31.6–36.4 s) | PAST THE CLOCK
ENTER: Lucy on the broken edge of the office floor, already looking down at the street.
LAYOUT: Lucy at right (65,45) on her legs at the broken edge, the street far below at lower left; Gaku coming in from screen left.
EMOTION: Lucy horror (strong, in her slack jaw).
ACTING:
31.6–32.4 s (on twos): her black eyes on the bodies below, her jaw slack. The pause costs her.
32.4 s HIT (on ones): two anticipation drawings, a SMEAR, and Gaku's uppercut lands under her chin; HITSTOP; IMPACT FRAMES.
32.8–34.4 s (on ones): colour back; she blasts upwards past the clock tower's white face into open sky.
34.4–35.4 s (on ones): Gaku flies up past her; she twists in the air and drives two legs at him.
35.4–36.4 s (on ones): he blocks with his LEFT forearm turned to silver; sparks; his joined fists rise.
SFX: 32.4 s a crack; one deep bell note as she grazes the clock; wind; 35.4 s a metal clang.
STATE OUT: his joined fists coming down on her.
MOVE: from 32.8 s the drawing rises with her: the clock face slides down past her in the near layer, then only clouds, on ones.

CUT 10 (36.4–41.6 s) | THE FALL
ENTER: his joined fists already landing on her back.
LAYOUT: high above the avenue, in extreme curved perspective, looking down on Lucy as she falls; the stalled red tram on its rail far below.
EMOTION: Lucy rage (strong).
ACTING:
36.4 s (on ones): a SMEAR, and his joined fists hammer her down.
36.6–39.8 s (on ones): she falls, tumbling, legs clawing at a tower's face and tearing chunks loose as she passes.
40.0 s (on ones): she crashes onto the stalled tram's roof, denting it; her right sleeve tears away at the shoulder; grit and curls after.
40.2–41.6 s (on ones): the tram rocks on its rail, glass falling.
SFX: 36.4 s a heavy blow; wind roaring; stone tearing; 40.0 s metal crumpling; glass tinkling.
STATE OUT: Lucy in the dent on the tram roof.
MOVE: EXTREME BACKGROUND ANIMATION 36.6–40.0 s: the drawing falls with her, looking straight down: the avenue rushes up and turns round her, on ones.

CUT 11 (41.6–45.0 s) | STILL COMING
ENTER: Lucy's legs already clawing at the dented roof.
LAYOUT: low on the tram roof: Lucy at right (65,60) in the dent; Gaku hanging in the air at upper left (25,20).
EMOTION: Gaku bored (strong); Lucy rage (strongest).
ACTING:
41.6–43.0 s (on ones): her four legs lever her up out of the dent, blood dripping.
43.0–45.0 s (on twos): Gaku looks at her, bored, and turns away to leave for the second time; she is already rising. Ends mid-action at 45.0 s, in full colour.
SFX: metal groaning; her ragged breath; wind.
STATE OUT: Lucy rising on her legs; Gaku turning away above.

【PERFORMANCE ARC】 LUCY: fury with nothing held back; her hand that will not close is the first crack, the street the first doubt, and she still gets up. GAKU: bored at ten percent; he heals without looking and turns away again. THE THING: it braces, swings, catches and strikes for her.

【STRUCTURAL LOGIC】 Two hands in one layout: his heals and closes; hers cannot. He leaves twice: at the end of part 1 and at the end of this take.

【ANIMATION LOCKS】 Volume and weight; nothing passes through anything. Regeneration always in its order. Impact frames only at 14.6 and 32.4 s. On model at anticipation, contact, recovery and rest; off model only in the one or two smear drawings of a strike. No morphing, motion blur, glow, flare, frame blending or transparent trails.

【AUDIO LOCKS】 Lip sync to the exact words only, spoken once, by Gaku only. These words only, verbatim, in Japanese: 「今ので、一割だ。」 (GAKU, 3.4 s). No other words. Screams, breaths and Lucy's sounds are sounds, not syllables. No music, no narrator, no sound without a source.

【CONTINUITY LOCKS】
POSITIVE: everyone as the start image and their LOCKS in every drawing; the thing with exactly four legs; Lucy's eyes solid black, her wounds open and bleeding, her right hand unable to grip. Exactly four Gakus only from 7.6 to 17.0 s. Only his left shoulder and arm turn silver. State changes as in PROPS AND STATE.
NEGATIVE: slow motion, lingering holds, characters standing still; the thing with three, five, six or more legs; two Lucys; more than one Gaku outside 7.6 to 17.0 s; bodies crossing or merging, except the copies rejoining Gaku; extra, missing or fused fingers; Lucy's wounds healing; Lucy gripping with her right hand; props appearing, vanishing or doubling; changes to faces, hair or costume except as written; dissolves, fades, or cuts except at the times written; a look out at the viewer; 3D, CG, photoreal or live-action rendering, or a 3D model of the place turning; glowing eyes or oil; the oil turning to metal or a portal; text, numbers, writing, subtitles or logos.

【GENERATION PRIORITY ORDER】
1 Fast, unbroken action at full speed, every blow landing
2 The 2D hand-drawn style of the start image; Lucy, Gaku and the thing on model, the thing with exactly four legs
3 Timing: the beats and cuts at their times; the line on Gaku's lips
4 Background animation and curved perspective where written
5 Colour key
6 Sound

【FINAL STATE】 He is still bored and leaving; she has seen what their fight costs the city, and she is already getting up.
```

## Pre-send checks

Run on the text between the fences on 20 December:

| Check | Result |
| --- | --- |
| Characters | 25,282, under part 1 B's 25,299 and A1's 26,273 |
| Cuts tile 0 to 45.0 s | Yes: 11 cuts, no gaps or overlaps, ending at 45.0 |
| Every time inside its own cut | Yes, 0 outside |
| The line inside its cut | 「今ので、一割だ。」 at 3.4 s, in cut 2 (1.4 to 5.8 s), matching AUDIO LOCKS |
| Images | None named: a start image only |
| Camera, lens, shot, zoom, focus, dolly, tracking, angle, close-up, fisheye, millimetres | 0; "pan" only as "a pan of the background" (twice) |
| "gore" | 0 (taken out of the negatives) |
| Holds | None over 0.8 s; nothing on threes |

## Take log

| Take | Where and how | Cost | Verdict |
| --- | --- | --- | --- |
| A2 | The author's generation, sent 20 December with no words, then "I used this prompt": made from the author's own prompt, "GROUND STUDY 04" (`FH3_P2_take_A2_author_prompt.md`), not from the prompt in this file, which was never sent. A 480p draft, 848×480, 1,064 frames, 44.33 s (16 frames short of 45) | The author's | The author's to judge. My check is below. |

**My check of A2, against the author's prompt (20 December).** My first check, written before I knew which prompt was used, judged A2 against the prompt in this file and was wrong in several places: what it called Kling's own cuts, a portal, an unasked car lift and a still ending are all in the author's prompt. This check replaces it. Contact sheets every 0.5 s, full-frame checks at the line, her hand, the copies, the shield, the tram, the office, the street and the end. Lone-jump cut detection on the frame differences. Whisper small and medium. earshot.

- **Kling followed the author's 15 shots, in order, cut for cut, but every cut came 17 frames (0.708 s) early.** The cuts are at 0.54, 2.54, 3.54, 6.54, 9.54, 12.79, 15.54, 18.54, 22.04, 25.79, 29.04, 34.04, 36.58 and 40.33 s; each is the written time less 0.708 s. Shot 01, THE SPEAR, lost the difference: 0.54 s of its 1.25 s. The take is 16 frames short of 45 s.
- **Pace:** mean motion 14.2 a frame, against A1's 8.25 and part 1's 4.5 to 4.8. The fight moves from the first drawing.
- **The line:** both models hear 今ので一割だ, at about 1.0 to 2.8 s (written for 1.90). His mouth opens only from about 1.7 s, and holds one open shape.
- **As written:** the palm hole healing (shot 02); her left hand forming the cleaver (03); four Gakus (04); the upside-down kick, about 7.5 to 8.5 s (05); the black oval with a lavender rim at 10.4 to 11.0 s is shot 06's SHIELD, then the fence and both soles (06); the pier (07); the tram (08); the rail and under the sleepers (09, 10); the kick caught at his jaw, 23.4 to 24.0 s, and the avenue inverted, 25.0 to 25.5 s (10); the cleaver line across his chest, about 26.2 s, a little late; tight on the wound and her inverted face, his two fingers and the glass (11); the office, her knee, the joined fists (12); the street with a torn awning, fire and a water main arc, and the hand inside the overturned car (13); under her chin, the orb spreading over the car, the uppercut (14); the tram roof seen straight down, Lucy in the dent with the right sleeve torn, the cleaver in her left hand and the orb above, held still from 42.0 s as "Hold Lucy below centre in the dent" asks (15).
- **Faults against the author's prompt:**
  - every cut 0.708 s early, and shot 01 cut short (above);
  - the impact frames: at 13.54 s, two black-on-white frames then one white-on-black, where one frame and "No second flash" were asked; at 38.25 s, three white-on-black frames where one was asked (both also land early, as the cuts do);
  - two solid Gakus beside the tram for about four frames at 20.3 s, after the copies had folded back into him in shot 07;
  - Gaku's face younger and narrower at 23.5 to 24.2 s, at the catch;
  - the thing has about six legs, as the start image drew it, not exactly four;
  - at most one passenger in the tram (a blurred figure at 16.8 s), and no one seen ducking;
  - no still bodies under the awning in shot 13;
  - the clock face has hands, and is nearly still at 39.0 to 40.2 s;
  - Gaku stands on the walkway at upper left in shot 15 and does not turn away.
- **Not yet checked by ear:** the two taps on the car glass (36.54 and 37.08 s as written), the bell note, the siren, and whether there is any music.
- **Free fixes I can offer, if wanted:** cut the extra impact frames to one each; hold the frame before the double Gaku over its four frames; neither changes the cut.
- **Sound:** −21.6 LUFS, −4.8 dBTP, LRA 4.8.
- **The last frame (frame 1063)** is take B's start image: `MW_P2B2_start_frame.png`, made with the free 1080p upscale.
