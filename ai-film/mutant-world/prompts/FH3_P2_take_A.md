# FH3: FOOTHOLD · KNOCK TWICE 2 of 3 · take A (1:30–2:15)

Part 2, "ONE HUNDRED PERCENT", is the author's pasted document of 19 December. It is written for 45 s with 15 beats. On the author's word it becomes two 45 s takes, like part 1. This take is beats 01 to 07; take B (`FH4_P2_take_B.md`) is beats 08 to 15. It is written in AUTEUR ANIME (`.claude/skills/cines-engine/assets/ai-film/auteur-anime.md`), the same way as part 1 take B (`FH2_take_B.md`).

## My choices (the author's to change)

- **Two 45 s takes, the author's decision** ("Yes, two 45s takes for part 2"). Each beat has about twice the doc's time. The doc's order, beats and line are kept.
- **Beats 01 to 07 in this take, 08 to 15 in take B (my choice).** Beat 07 ends with Gaku turning to leave for the second time, as part 1's take A ended with him walking away.
- **Six reference images, five cut from part 1 take B and one from part 1 take A.** They were sent to the author on 19 December and are final.
  - Kling 4.5 Preview cannot take references and a start frame together. So the doc's "Use the supplied final image of Part 1 as frame one" becomes reference 1, the style, light and place master.
  - A new 2 s cut 1 holds on that layout (THE STANDOFF), in case the take opens on a still board of the images. The edit can lose it.
  - Gaku's face is part 1 take A's frame (the reference already used for part 1 B), because part 1 take B never draws his face large.
  - Lucy on her legs is the drawing at 22.2 s, from behind. It is the only one where four legs read clearly; the front drawings at 36 to 39 s have about six.
- **15 cuts.** Beats 01, 02, 03, 04 and 06 each become two cuts, as their own text already cuts or turns inside them. The line 「今ので、一割だ。」 moves from 3.45 s to 8.6 s, still on the healed palm and his face.
- **The doc's camera words, rewritten in 2D (the author's rule):**
  - "Low 28mm three-quarter two-shot" became THE TWO OF THEM, a layout drawn low over the grass.
  - "Spear and camera launch together" became a pan of the background with the spear.
  - "Arc at hip height, 14mm" became background animation: the place turns round the fighters at hip height, in curved perspective.
  - "Track her white shoe", "stay with her", "skim through" and "race up beside her" became the drawing travelling with her: the background slides past, with the near layer fastest.
  - "Then look down" became a layout from straight above.
  - "Fisheye bends the edges" became CURVED PERSPECTIVE drawn into the action layouts.
- **Ones, twos and threes at 24 frames a second, as in the author's note on exposure.**
  - On ones: attacks, smears, fast bursts, and anything moving during a pan or background animation, so it does not strobe against the background.
  - On twos: acting, lip sync and regeneration.
  - On threes: Gaku's slow moves, settles and moving holds.
  - Each ACTING line names its exposure.
- **Impact frames and hitstop at the silver shoulder (23.0 s) and the uppercut (40.4 s) (my choice).** The doc names its one impact frame in beat 14, which is in take B. The doc's form is kept: ONE black-on-white drawing and ONE reversed silhouette. Smears are at the knee, the heel, the cleaver and the uppercut.
- **Where the city is (my reading).** The doc says the avenue is "hundreds of feet below" the support Lucy is driven through. So the field sits above a valley, and the city lies far below beyond the viaduct, at screen LEFT as seen from the field.
- **Which hand (my reading).** The spear goes through Gaku's RIGHT palm, so it matches Lucy's broken RIGHT hand in the next cut. He wrenches it out with his left.
- **Carried from my check of part 1 take B:**
  - The thing grew about six legs there. "Exactly four legs, two front and two rear" is now in RULES, the thing's LOCK, the positive and negative locks and the priority order.
  - Lucy faced the viewer there. The gaze rule now says no face is turned square to the viewer. In cut 15, seen from above, her face is turned to Gaku.
  - The fence there buckled without contact. Every blow is staged as a drawn contact before anything breaks.
- **Designs that differ between the doc and what part 1 drew. I followed the drawings and the references; please decide each:**
  - Hair: the doc has "one ivory curl"; part 1 drew a white lock.
  - Jacket: the doc says vermilion; part 1 drew crimson.
  - Gaku's head: the doc says "completely bald, clean-shaven". Part 1 drew a shaved scalp with a grey stubble shadow, shown flat grey in part 1 B. I kept the stubble shadow and made his face clean-shaven.
  - Cord: the doc's "mustard-yellow" is kept; part 1's was yellow.
- **Drawn from words only:** the city, the red tram, the clock tower, the copies of Gaku, his silver skin and flight. A paid plate image of the avenue (the elevated rail, the red tram, the clock tower, in reference 1's light and drawing) could be made and sent as a reference instead of the spear crop. I have not made one.
- **Untried here:** copies of a character, a crowd, flight and the city. My rule is to test untried things short first. Cuts 6 to 9 (13.4 to 25.8 s, the four Gakus and the pier) would make a 12 s draft, about 12 credits by my estimate from the 45 s quote. Without a test, the 45 s draft is the test.
- **Length: 26,273 characters, about 1,000 more than part 1 B (25,299), which Kling accepted and followed.** To keep it near that, the cuts have no WANTS lines (the template has them): SCENE INTENT and PERFORMANCE ARC carry what each wants. The full AUDIO DESIGN list became each cut's SFX line.

## The references (send in this order)

Frames from part 1 take B (`03d11457-413271.mp4`, 848×480, 24 fps) and, for reference 4, part 1 take A (`05154c77-412578.mp4`, 1280×720). Each was taken with `ffmpeg -i take.mp4 -vf "select=eq(n\,N)" -frames:v 1`, and crops were enlarged 2× with Lanczos. The PNGs are in the scratchpad (`mw_refs_p2/`), not in git.

| # | File | Frame (time) | Crop | What it gives |
| --- | --- | --- | --- | --- |
| 1 | `MW_P2_ref1_standoff_lastframe.png` | B 1080 (45.0 s), part 1's last frame | none, 2× | THE STANDOFF: style and light master; the field, viaduct, fence, Gaku left, Lucy right, the spear |
| 2 | `MW_P2_ref2_lucy_black_eyes.png` | B 802 (33.4 s) | none, 2× | Lucy's face now: black eyes, veins, white lock, split brow, bruise, blood |
| 3 | `MW_P2_ref3_lucy_four_legs_back.png` | B 533 (22.2 s) | x 200–720, y 0–480, 2× | Lucy hanging on exactly four legs, from behind; split jacket, trousers, high-tops |
| 4 | `MW_P2_ref4_gaku_face.png` | A 605 (25.2 s) | x 40–660, y 100–720, 2× | Gaku's face, head and upper body |
| 5 | `MW_P2_ref5_gaku_full_figure.png` | B 721 (30.05 s) | x 200–650, y 60–480, 2× | Gaku whole, looking back over his shoulder: trousers, cord, bare feet |
| 6 | `MW_P2_ref6_oil_spear_cleaver.png` | B 936 (39.0 s) | x 20–440, y 100–400, 2× | The oil spear, the cleaver and the floating orbs |

## Settings

| What | Value |
| --- | --- |
| Model | Kling 4.5 Preview (on Higgsfield: `kling_4_5_preview`, `prompt_mode` `director`) |
| Inputs | The text below, and the six images above as `image_references`, in order. No start frame (it cannot be combined with references). |
| Length | 45 s |
| Aspect | 16:9 |
| Resolution | A 480p draft (`draft: true`), 45 credits as Higgsfield quoted part 1 B without references; finishing a keeper at 1080p is about 112.5 more |

## The prompt (send the text between the fences as it stands)

```text
【TITLE】 MUTANT WORLD · FOOTHOLD · KNOCK TWICE 2 OF 3 · ONE HUNDRED PERCENT · TAKE A (1:30–2:15)

【FORMAT】 2D hand-drawn anime, drawn frame by frame. 15 cuts, hard cuts only, only at the times written. 45 seconds, ending exactly at 45.0 s. 16:9, 24 frames a second. Spoken in Japanese: one line. Native sound: voices and effects, no music. No title card, no text.

【REFERENCES】 6 reference images: drawings from the scene just before this one, for designs, place and look only, never as fixed layouts.
<<<image_1>>> = THE STANDOFF, the master for style and light: the field, the viaduct, the torn fence, the sky, the light and how the whole picture is drawn; Gaku at left, Lucy at right on her legs, the oil spear between them.
<<<image_2>>> = Lucy's face now: the solid black eyes, black veins, white lock, split brow, bruise and blood, exactly.
<<<image_3>>> = Lucy from behind, hanging on her FOUR legs: the legs rooted between her shoulder blades, the split jacket, navy trousers, white high-tops.
<<<image_4>>> = Gaku's face, shaved head, skin and bulk, exactly; not the pose or the red sleeve at the edge.
<<<image_5>>> = Gaku whole: the indigo trousers, yellow cord, bare feet and back; not the pose.
<<<image_6>>> = Lucy's oil weapons: the black crude spear and cleaver with a lavender glint, and the floating orbs.
What no image shows (the city, the red tram, the clock tower, the copies of Gaku, his silver skin, every new pose and wound) is drawn from the words below.

【SCENE INTENT】 The standoff breaks. His hand heals; hers never will. He splits into four, crushes her through the viaduct's pier into the city, and they fight through a moving tram and an office floor while people die below. She looks at the street once, and it costs her: he blasts her into the sky and onto a stalled tram, and turns to leave again. He is barely trying; she holds nothing back.

【STYLE】 2D hand-drawn cel animation only, in <<<image_1>>>'s way of drawing: flat 2D cel paint, thin tapered ink contours in dark warm brown (never pure black), wedge eyes, broad cel shadows, one shadow tone and one highlight tone per colour, hand-painted backgrounds of ruins and city. Finished colour drawings of Japanese TV action anime. Painted skies of layered clouds, deep blue overhead, apricot towards the sun. Characters and background are one picture in one light. Live line with a faint boil. Clean colour: no hatching, no noise or grain. Not 3D, not CG, no CG sheen, not photoreal.

【RULES IN EVERY FRAME】
1 One of each: Lucy, the thing, the tram, the clock tower and every prop appear once. Gaku appears once, except in cuts 6 to 9: exactly FOUR Gakus; from 25.0 s, one again.
2 Bodies: one head, two arms, two legs, joined in order, from any side. The thing has exactly FOUR legs in every drawing, two front and two rear, rooted between Lucy's shoulder blades: never three, five, six or more, no extra thin tendrils.
3 Contact: outlines never cross; a heel against a jaw is two shapes; every blow lands on a drawn contact before anything breaks.
4 Hands: five fingers in every drawing. Lucy's RIGHT ring finger is broken and bent sideways; her right hand cannot grip; weapons only in her LEFT hand.
5 Props: one of each, whole; they stay put until something moves them; broken things stay broken.
6 Designs: as in the reference images and CHARACTERS; only the state changes written there happen. Lucy never heals.
7 Cuts: hard cuts only; the first drawing of a cut is finished and on model.
8 Space: the geography is fixed (BACKGROUND AND SPACE); a new layout is the same world from a new position, sizes unchanged.
9 No text, numbers, subtitles, logos or watermarks; no writing on signs, the tram or the clock.

【CHARACTERS】
LUCY: hurt and furious, holding nothing back. Her feeling shows in her jaw, her breath and her broken hand, never in the black eyes.
LOCK LUCY: 1 Deep brown skin, oval face, high cheekbones, full lips; both eyes solid black, whites included, never glowing; branching black veins over her temples and cheeks; a split through the LEFT eyebrow, a purple bruise on the LEFT cheekbone, blood from nose and mouth. 2 Short dense black corkscrew curls, one white lock at the front. 3 Bloodied white wraps on both hands; her RIGHT ring finger broken and bent sideways; the right hand cannot close. 4 A crimson zip track jacket, high collar, an ivory stripe down each sleeve, split up the back, blotched with mud and blood; muddy navy track trousers; white high-top sneakers. Nothing added, nothing missing. 5 28, lean and athletic, half Gaku's bulk. 6 Black tissue braces her neck; her right flank bleeds through the jacket. She hangs or swings on her four legs, sneakers clear of the ground. From cut 9: concrete dust on her. From 42.6 s: her right sleeve torn away at the shoulder. Her wounds never close. 7 <<<image_2>>> and <<<image_3>>> are more exact than these words.
GAKU: bored, heavy, unhurried even at full speed; he switches powers inside a single movement; feeling shows only in his brows.
LOCK GAKU: 1 Tan skin, a broad square head on a thick neck, heavy jaw, heavy brows over small deep-set pale eyes, broad flat nose, wide thin mouth. 2 A shaved scalp with a grey stubble shadow; clean-shaven face. 3 No accessories. 4 Shirtless; loose indigo trousers gathered at the shins, tied with a mustard-yellow cord, its two ends hanging at the front; barefoot. 5 38, a towering heavyweight: barrel chest, heavy belly over hard muscle, a head and a half taller than Lucy. 6 His wounds regenerate in one order: tendons draw together across the opening, muscle fills it, skin seals from the rim, then two wet clicks; his blood stays on the outside. Cuts 6 to 9: three copies of him, each solid with its own weight and shadow, each with a plain dark cord; only the original has the yellow cord. In cut 9 his left shoulder turns to silver metal, then back to skin. From cut 11 he flies. 7 <<<image_4>>> and <<<image_5>>> are more exact than these words.
THE THING: Lucy's four legs: fast and patient; they brace, swing and strike for her.
LOCK THE THING: exactly four long jointed legs of glossy black oil, thick as her forearm at the root between her shoulder blades, each longer than Gaku is tall, with hooked tips; thin lavender highlights, never a glow. Their tips shed floating oil spheres; a sphere can form a weapon of viscous black crude with strings, drips and a lavender glint: the spear and cleaver of <<<image_6>>>. The oil never turns to metal or opens portals.

【BACKGROUND AND SPACE】 Left and right are the frame's; (a,b) is a% of the width from the left and b% of the height from the top.
THE FIELD: the high field of silver-brown grass and mud of <<<image_1>>>; the concrete viaduct at screen LEFT, a torn steel fence at its nearest pier; the low sun at screen RIGHT.
THE CITY: beyond the viaduct the ground falls away to a populated city far below: an avenue of glass-fronted office towers, shops with awnings, cars and people; a red two-car tram on an elevated steel rail down the avenue's middle; a stone clock tower with a white face above the roofs at the avenue's end; smoke in the streets.
THE STANDOFF, as <<<image_1>>>: horizon low, at 74%; open blue sky; Gaku at left (21,66) in full figure before the torn fence, facing right; Lucy at right (87,55) on her four legs, facing left; the half-formed oil spear between them (55,45), pointing left at him.
THE TWO OF THEM: low over the grass, three-quarter: Lucy large at RIGHT (75,45) facing left, black eyes and broken right hand in view, sneakers just above the mud; Gaku at LEFT (22,60), braced below the viaduct; unbroken blue sky between them.

【PROPS AND STATE】 The oil spear: half-formed; launched at 3.1 s; through Gaku's right palm at 4.0 s; wrenched out and dropped at 6.4 s. The oil cleaver: in Lucy's LEFT hand from 17.4 s. The viaduct's nearest pier: holed through at 23.2 s. The red tram: moving; its windows broken by Lucy at 27.6 s; stalled from cut 13; its roof dented at 42.6 s. The office floor: smashed at 34.6 s. The facade: falling from 36.2 s. The clock tower: whole.

【COLOUR KEY】 Late afternoon: apricot sun, deep blue sky, periwinkle shade, peach edges; silver-brown grass, near-black mud; the tram a flat warm red; Gaku's silver a cold flat grey-white with hard highlights; blood wet vermilion, staying on the outside; the oil glossy black with lavender glints. One light, the low apricot sun: at screen RIGHT in the field, low between the towers in the city; peach rims, long shadows, smoke turning the streets violet-black. Hard-edged flat light and shadow. The impact frames are effect drawings, not light.

【LAYOUT AND TIMING】 What moves are drawings. Every cut is a held layout unless its MOVE says otherwise, and the only moves are those 2D animation makes: the whole drawing slides; a pan of the background, redrawn every drawing; layers sliding at different speeds, the near layer fastest. BACKGROUND ANIMATION: the place turns around a character who stays in the frame, the whole background redrawn by hand on ones, its perspective changing every drawing, fast, then easing to a stop; never a 3D or CG model. CURVED PERSPECTIVE, in the action layouts: edges bending outward; faces and impacts clear near the centre. Impact grammar: two tight anticipation drawings, then explosive spacing. SMEAR: the striking limb wildly off model for ONE or TWO passing drawings, solid tapered ink smears, snapping back to clean anatomy at contact, then immediate recoil; curls, cuffs, blood and grit arrive after the body. IMPACT FRAMES: ONE drawing in black on white, ONE reversed silhouette, hard flat shapes and speed lines, then full colour. HITSTOP, only at the two HITS: the drawing holds on the contact for three drawings, the impact frames follow, colour snaps back, the drawing shakes twice, smaller the second time.

【ANIMATION MODE】 Hand-drawn, frame by frame, played at 24 frames a second; what changes is how long each drawing is held. On ones (a new drawing every frame): attacks, smears, fast bursts with wide spacing, and anything moving during a pan or background animation, so nothing strobes against the background. On twos (each drawing held two frames): acting, lip sync, regeneration. On threes (each drawing held three frames): Gaku's slow heavy moves, settles and moving holds. Never smooth and floating like AI: a little stepped rather than too smooth. Every move on an arc, with anticipation, a snap into the pose, overshoot and settle, follow-through and overlap. Drag: Lucy's curls and torn cuffs two drawings behind; Gaku's cord ends two drawings behind him. Moving holds: bodies still, only hair, cloth, smoke and oil moving. Gaku's mouth moves only on his words. Lucy's black eyes do not blink.

【UNBROKEN ACTION】 Each action is the result of the one before and the cause of the next. A cut changes the layout, not the time: each cut enters mid-action and leaves an action unfinished. Only a written hold stops. Gaze: Lucy's black eyes are always on Gaku or where he will be, except in cut 14, when they go to the street; Gaku looks at her, or past her when bored. Neither looks out at the viewer; a face seen whole is always turned at least a quarter towards the other, never square to the viewer.

【VOICE DNA】
GAKU: Japanese; a deep conversational bass, almost bored; slow and quiet, no effort, never shouting.
LUCY: Japanese; a low, rough adult alto with an audible intake of air. She says no words in this take.

【AUDIO DESIGN】 No background music. Immersive environmental sound design only. Opens on the field's wind and one slow wet creak of oil. Every sound hits on its contact, close and hard, as each cut's SFX says; screams have no words. Under everything: wind, the city's hum, far sirens.

【OPENING LAYOUT】 Cut 1 opens on THE STANDOFF, already moving.

【CUTS】
CUT 1 (0.0–2.0 s) | THE STANDOFF
ENTER: the droplet already stretching from the spear's underside.
LAYOUT: THE STANDOFF.
EMOTION: Gaku wary (medium); Lucy unreadable (strong, hidden).
ACTING:
0.0–2.0 s (moving hold, on twos): only the oil creeps; the droplet stretches longer; the grass sways.
SFX: wind; a slow wet creak of oil.
STATE OUT: the droplet stretched to a thread.

CUT 2 (2.0–4.0 s) | RELEASE
ENTER: the droplet's thread still stretching.
LAYOUT: THE TWO OF THEM, in curved perspective.
STAGING: the spear between them, half formed from a floating orb, its point aimed left at Gaku.
EMOTION: Lucy rage (strongest, hidden); Gaku bored (medium).
ACTING:
2.0–3.0 s (on twos): the spear finishes forming, strings of oil pulling taut.
3.0 s (on ones): the stretched drop snaps.
3.1–4.0 s (on ones): because it snapped, the spear launches left across the gap; Gaku raises his RIGHT palm.
SFX: 3.0 s a wet snap; 3.1 s a tearing rush of air.
STATE OUT: the spear a hand's length from his palm.
MOVE: from 3.1 s a pan of the background with the spear: the background slides right as the spear flies left, on ones, the near grass fastest, the spear held near the centre.

CUT 3 (4.0–7.2 s) | THE PALM
ENTER: the spear's point already touching his palm.
LAYOUT: from the side at hand height: his raised RIGHT palm at left (35,45), his face beyond it, sky behind; the spear coming in from screen right.
EMOTION: Gaku bored (medium).
ACTING:
4.0 s (on ones): the spear punches through his palm; the drawing holds three drawings on the contact; the point bursts out of the back of his hand, blood and grit after.
4.2–5.4 s (on threes): he looks at the spear in his hand, unhurried.
5.4–6.4 s (on twos): his LEFT hand grips the shaft and wrenches it free, oil strings snapping.
6.4–7.2 s (on twos): he drops it out of the bottom edge; a clean hole through his palm.
SFX: 4.0 s a wet crack of bone; 5.4 s wet tearing; 6.8 s the spear landing in mud.
STATE OUT: his open RIGHT palm, holed, the first tendons twitching.

CUT 4 (7.2–11.4 s) | THE DIFFERENCE
ENTER: the tendons already reaching across the hole.
LAYOUT: his open RIGHT palm fills the near layer at left (30,50); his face beyond it at right (68,35), three-quarter, looking off to screen right at Lucy, out of view.
LIGHT: a peach rim along his fingers.
EMOTION: Gaku bored (strong, shown).
ACTING:
7.2–7.9 s (on twos): tendons draw together across the opening, muscle fills it, skin seals from the rim.
7.9 and 8.1 s (on ones): two wet clicks; the hole is gone; the blood stays on the outside.
8.6–10.0 s (on twos): he speaks, his mouth moving only on the words.
10.4–11.2 s (on threes): he closes his fist, slowly, every finger.
DIALOGUE: GAKU at 8.6: 「今ので、一割だ。」 (low, flat, almost bored)
SFX: wet knitting; 7.9 and 8.1 s two wet clicks; 10.4 s knuckles creaking.
STATE OUT: his closed fist.

CUT 5 (11.4–13.4 s) | HER HAND
ENTER: Lucy's RIGHT hand already trying to close.
LAYOUT: matching cut 4: her open RIGHT hand fills the near layer at left (30,50), where his palm was; her face beyond it at right (68,35), three-quarter, black eyes towards Gaku at screen left.
EMOTION: Lucy fear (strong, only in the hand).
ACTING:
11.4–12.6 s (on twos): she tries to close it; four fingers curl; the broken ring finger stays bent sideways.
12.6–13.4 s (moving hold, on threes): the hand trembles open. She cannot.
SFX: a ragged intake of breath; wraps creaking.
STATE OUT: her hand open, trembling.

CUT 6 (13.4–16.6 s) | FOUR OF HIM
ENTER: Gaku already stepping towards her.
LAYOUT: THE TWO OF THEM, in curved perspective.
EMOTION: Gaku bored (strong).
ACTING:
13.4–13.8 s (on twos): he steps forward, his weight dropping.
13.8 s (on ones): as his foot lands, three bodies shear out of his silhouette in three directions: exactly FOUR Gakus, each solid, each with its own shadow.
13.9–16.6 s (on ones): the four rush her from four sides: the original with the yellow cord, the three copies with plain dark cords.
SFX: 13.8 s three tearing shears; bare feet thudding.
STATE OUT: four Gakus closing on her.

CUT 7 (16.6–19.6 s) | THE DIAMOND
ENTER: the four already closing.
LAYOUT: from straight above: Lucy at the centre (50,50) on her four legs; the original at the bottom point (50,85), the copies at the top, left and right points of a diamond round her.
EMOTION: Lucy rage (strong).
ACTING:
16.6–17.4 s (on twos): the diamond closes.
17.4–17.8 s (on ones): the oil cleaver forms in her LEFT hand; she swings it at the left copy.
17.8 s (on ones): the left copy catches the cleaver's blade in both hands.
18.2 s (on ones): two anticipation drawings, a SMEAR, and the right copy's knee lands in her stomach; she folds round it; spit and blood after.
18.4–19.6 s (on twos): her legs scrabble for purchase.
SFX: 17.8 s a wet slap of oil caught; 18.2 s a heavy thud, her breath knocked out.
STATE OUT: Lucy folded over the knee, one leg lashing at the top copy.

CUT 8 (19.6–22.6 s) | NO ROOM
ENTER: her leg already lashing at the top copy.
LAYOUT: low, at hip height, in curved perspective: the top copy at left, Lucy at right, the field and the viaduct round them.
EMOTION: Lucy rage (strongest).
ACTING:
19.6–20.0 s (on ones): the copy catches her leg near its hooked tip.
20.0–21.2 s (on ones): because he holds it, she swings round that grip on her other legs.
21.2 s (on ones): two anticipation drawings, a SMEAR, and her heel lands on his jaw; his head snaps back; the jaw heals, two wet clicks.
21.4–22.6 s (on twos): she lands from the swing, facing the gap he leaves.
SFX: 21.2 s a crack of jaw; two wet clicks.
STATE OUT: a gap in the diamond, the original already coming through it.
MOVE: BACKGROUND ANIMATION 19.6–22.0 s: the place turns half round the two as she swings, on ones, easing to a stop with the viaduct's pier at left.

CUT 9 (22.6–25.8 s) | SILVER SHOULDER
ENTER: the original already coming through the gap, shoulder first.
LAYOUT: from the side: the viaduct's pier at left (22,45); Lucy at centre (50,45); the original coming in from screen right.
EMOTION: Gaku bored (strong).
ACTING:
22.6–23.0 s (on twos): two tight anticipation drawings: he lowers his left shoulder, and in the same movement it turns to silver metal.
23.0 s HIT (on ones): the silver shoulder hits her side; HITSTOP; IMPACT FRAMES.
23.2–24.2 s (on ones): colour back; he drives her sideways into the pier; the concrete bursts and she goes through it.
24.2–25.8 s (on twos): her white sneaker drags along the broken concrete, throwing sparks; from 25.0 s the three copies step back into him one by one and vanish into his outline: one Gaku, his shoulder skin again.
SFX: 23.0 s a metal clang, then the pier bursting; sparks scraping; three soft wet snaps as the copies rejoin.
STATE OUT: Lucy sliding through the pier towards its far side.

CUT 10 (25.8–30.2 s) | INTO THE CITY
ENTER: Lucy already bursting out of the pier's far side.
LAYOUT: from behind Lucy: a wedge of blue opening past her onto a whole avenue far below: towers, the elevated rail, the red tram moving along it.
EMOTION: Lucy fear (medium, in her flailing legs).
ACTING:
25.8–26.6 s (on ones): she bursts out of the concrete into open air; chunks and dust tumble after.
26.6–27.6 s (on ones): she drops towards the avenue, legs flailing.
27.6 s (on ones): she skims in through a side window of the moving red tram, the glass bursting.
27.7–29.2 s (on ones): inside, past terrified passengers ducking and screaming.
29.2–30.2 s (on ones): out through the far window, into the air above the avenue.
SFX: wind roaring; 27.6 s glass exploding; screams without words; tram wheels on the rail.
STATE OUT: Lucy tumbling above the avenue, the tram behind her.
MOVE: from 26.6 s the drawing travels with her: the city slides up past her; inside the tram the near layer of seats, poles and passengers slides past fastest, on ones.

CUT 11 (30.2–34.2 s) | THE RAIL
ENTER: Gaku already flying down after her.
LAYOUT: above the avenue, in curved perspective: the elevated rail across the lower third; Gaku at upper left (25,25); Lucy tumbling at right (70,50).
EMOTION: Lucy rage (strongest); Gaku bored (medium).
ACTING:
30.2–30.8 s (on ones): Gaku flies down at her, arms back.
30.8 s (on ones): one of her legs hooks the elevated rail.
30.9–32.0 s (on ones): because it holds, she swings round the rail and back up at him, the cleaver in her LEFT hand.
32.0 s (on ones): two anticipation drawings, a SMEAR, and the cleaver cuts across his chest; blood after.
32.2–33.4 s (on twos): before her cleaver clears the frame, the cut heals in its order; two wet clicks; the blood left on the outside.
33.4–34.2 s (on threes): unbothered, he joins his fists above his head.
SFX: 30.8 s a hook clanging on steel; 32.0 s a wet slice; two wet clicks.
STATE OUT: his joined fists already coming down.

CUT 12 (34.2–36.2 s) | THROUGH THE FLOOR
ENTER: his joined fists already coming down on her back.
LAYOUT: an office floor in a tower beside the rail, in curved perspective: desks, windows at the back; Lucy at the centre (50,40).
EMOTION: Gaku bored (medium).
ACTING:
34.2–34.6 s (on ones): his joined fists hammer her back; she smashes in through the windows.
34.6 s (on ones): she smashes down through the office floor; desks, paper and concrete burst.
34.8–36.2 s (on ones): the floor breaks away round the hole, and the tower's front starts to come apart.
SFX: a crushing blow; concrete and glass bursting.
STATE OUT: the facade beginning to slide.

CUT 13 (36.2–39.6 s) | THE COST
ENTER: the facade already sliding down.
LAYOUT: at street level, looking up the avenue: the tower's facade sliding down like a curtain across the upper half; a shop with a torn awning at left (20,70); an overturned car at right (75,78); people across the bottom; the red tram stalled on its rail beyond. Lucy and Gaku out of view above.
EMOTION: terror (strong, shown).
ACTING:
36.2–37.4 s (on twos): the facade slides down; people scatter; falling concrete crushes several of them.
37.4–38.4 s (on twos): dust; the torn awning settles over still bodies.
38.4–39.4 s (on threes): one survivor crawls towards the overturned car.
39.4 s (on ones): a paving slab jumps as the next hit lands above.
SFX: a long roar of falling concrete; screams without words, cut short; dust settling; 39.4 s a deep thud from above.
STATE OUT: the survivor still crawling.

CUT 14 (39.6–42.4 s) | PAST THE CLOCK
ENTER: Lucy on the broken edge of the office floor, already looking down at the street.
LAYOUT: Lucy at right (65,45) on her legs at the broken edge, the street far below at lower left; Gaku coming in from screen left.
EMOTION: Lucy horror (strong, in her slack jaw).
ACTING:
39.6–40.4 s (moving hold, on threes): her black eyes on the bodies below, her jaw slack. The pause costs her.
40.4 s HIT (on ones): two anticipation drawings, a SMEAR, and Gaku's uppercut lands under her chin; HITSTOP; IMPACT FRAMES.
40.6–42.4 s (on ones): colour back; she blasts upwards past the clock tower's white face into open sky.
SFX: 40.4 s a crack; one deep bell note as she grazes the clock; wind.
STATE OUT: Lucy small in open sky, at the top of her rise.
MOVE: from 40.6 s the drawing rises with her: the clock face slides down past her in the near layer, then only clouds, on ones.

CUT 15 (42.4–45.0 s) | THE TRAM ROOF
ENTER: Lucy already falling.
LAYOUT: from high above, looking straight down on the avenue: the stalled red tram on its rail at the centre (50,55); Gaku hanging in the air at upper left (25,20).
EMOTION: Gaku bored (strong).
ACTING:
42.4–42.6 s (on ones): she falls into the layout and crashes onto the tram's roof, denting it; her right sleeve tears away at the shoulder; grit and curls after.
42.8–44.2 s (on twos): she lies in the dent, legs splayed, her face turned towards Gaku, not up at the viewer.
44.2–45.0 s (on threes): Gaku turns to leave for the second time. Ends sharp at 45.0 s, in full colour.
SFX: 42.6 s metal crumpling; glass tinkling; wind.
STATE OUT: Lucy in the dent on the tram roof, her right sleeve torn; Gaku turning away above.

【PERFORMANCE ARC】 LUCY: fury with nothing held back; her hand that will not close is the first crack, the street the first doubt. GAKU: bored at ten percent; he heals without looking and turns away again. THE THING: it braces, swings, catches and strikes for her.

【STRUCTURAL LOGIC】 Two hands in one layout: his heals and closes; hers cannot. He leaves twice: at the end of part 1 and at the end of this take.

【ANIMATION LOCKS】 Volume and weight; nothing passes through anything. Regeneration always in its order. Impact frames only at 23.0 and 40.4 s. On model in every drawing; no morphing, motion blur, glow, flare, frame blending or transparent trails.

【AUDIO LOCKS】 Lip sync to the exact words only, spoken once, by Gaku only. These words only, verbatim, in Japanese: 「今ので、一割だ。」 (GAKU, 8.6 s). No other words. Screams, breaths and Lucy's sounds are sounds, not syllables. No music, no narrator, no sound without a source.

【CONTINUITY LOCKS】
POSITIVE: everyone as their LOCKS and the reference images in every drawing; the thing with exactly four legs; Lucy's eyes solid black, her wounds open, her right hand unable to grip. In the field the viaduct and city at screen LEFT, the sun at screen RIGHT. Exactly four Gakus only in cuts 6 to 9. State changes as in PROPS AND STATE.
NEGATIVE: the thing with three, five, six or more legs; two Lucys; other than four Gakus in cuts 6 to 9, or more than one Gaku elsewhere; bodies crossing or merging, except the copies rejoining Gaku; extra, missing or fused fingers; Lucy's wounds healing; Lucy gripping with her right hand; props appearing, vanishing or doubling; changes to faces, hair or costume except as written; dissolves, fades, or cuts except at the times written; a look out at the viewer, or a face square to the viewer; 3D, CG, photoreal or live-action rendering, or a 3D model of the place turning; glowing eyes or oil; the oil turning to metal or a portal; gore; text, numbers, writing, subtitles or logos.

【GENERATION PRIORITY ORDER】
1 The 2D hand-drawn style; Lucy, Gaku and the thing on model as in the reference images, the thing with exactly four legs
2 Contact: every blow lands, then what it hits breaks
3 Acting and timing: the beats, holds and cuts at their times; the line on Gaku's lips
4 Layout, staging and the moves
5 Colour key
6 Sound

【FINAL STATE】 He is still bored; she is still coming, and now she has seen what their fight costs the city.
```

## Pre-send checks

Run on the text between the fences on 19 December:

| Check | Result |
| --- | --- |
| Characters | 26,273 |
| Cuts tile 0 to 45.0 s | Yes: 15 cuts, no gaps or overlaps, ending at 45.0 |
| Every time inside its own cut | Yes, 0 outside |
| The line inside its cut | 「今ので、一割だ。」 at 8.6 s, in cut 4 (7.2 to 11.4 s), matching AUDIO LOCKS |
| `<<<image_N>>>` introduced in order | 1, 2, 3, 4, 5, 6 |
| "first frame" | 0 |
| Camera, lens, shot, zoom, focus, dolly, tracking, angle, close-up, fisheye | 0 outside the negatives; "pan" only as "a pan of the background" (twice) |

## Take log

| Take | Where and how | Cost | Verdict |
| --- | --- | --- | --- |
| A1 | Made by the author, 848×480 480p draft, 45.04 s, 1081 frames (`d0a284df-413409.mp4`), sent 20 December | About 45 credits (the author's) | The author: "This is so bad... It is not fast paced to fuckin slow". Remade as A2 from a start frame (`FH3_P2_take_A2.md`), where my check of A1 is. |
