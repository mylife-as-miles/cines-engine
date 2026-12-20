# FH4 remake: FOOTHOLD · KNOCK TWICE 2 of 3 · take B2, fast, from A2's last frame (2:15–3:00)

Beats 08 to 15 of the author's part 2 document, "ONE HUNDRED PERCENT" (19 December), as the second 45 s take of part 2. It replaces `FH4_P2_take_B.md`, which was written before take A existed. B2 is made the way A2 was: a start image only and no references, at A2's speed.

## My choices (the author's to change)

- **The start image is A2's real last frame.** A2 ended much as the author's prompt asked (Lucy below centre in the dent), but Gaku stands on the walkway instead of turning away, so this take opens on what Kling drew:
  - The view is from high above the stalled red tram.
  - Lucy sits up in the dent in its roof, with the cleaver in her left hand and her right sleeve torn away.
  - Gaku stands on the brick walkway beside the rail, not in the air.
- **Start image only, as A2.** There are no references, and no sacrificial cut.
- **As fast as A2:**
  - 12 cuts, not 16.
  - Nothing on threes, and no hold longer than 0.8 s.
  - The PACE section from A2, with this take's own line on what the speed shows: she is faster than he can see, then he stops holding back.
- **Merged to keep the action unbroken:**
  - The tear, the spine, the struts and her laugh are one cut, with the place turning round her from behind to her face.
  - The facade and the three punches are one cut.
  - The glass falling up and the blade passing through him are one cut.
  - Her escape from the falling floors, the climb through the falling city and the cleaver on his silver forearm are one cut.
- **Restaged for the start image (my reading):**
  - The missing drawings happen on the walkway beside the tram, where A2 left him, in one held layout so that her vanishing reads.
  - His last elbow throws him across the avenue to the glass facade.
  - He catches her fist on the same walkway.
- **The line 「なら、百パーセントだ。」 at 20.6 s**, at the start of beat 12, with the cord still and the glass held.
- **The cleaver.**
  - It melts back into an orb in the first second, because her missing drawings are punches.
  - It forms again for the swing that passes through him, and stays until it splashes apart on his silver forearm at the one HIT, 38.0 s.
- **The ending is the doc's loaded fist, before the swing.** A2's prompt asked for a hold, and Kling held its last 2.3 s still. A still drawing on a loaded fist reads as a choice, and part 3 can open on the swing. Everything is still moving in the last cut (they are falling), in case Kling keeps it moving.
- **From A2's faults, now in the locks:**
  - one Gaku only, never copies;
  - no black oval, hole in the air or portal (written when I took A2's oval for a portal; it was the shield the author's A2 prompt asked for. B2 has no shield, so the ban does no harm, but take it out if her shields should appear);
  - exactly four legs, said again;
  - people in the street.
  - The start image shows the thing with about six legs, and Kling may keep what the frame shows, as it did in A2.
- **Kept from my unsent A2 prompt:**
  - faces turned away in the fastest drawings;
  - cubic debris;
  - bodies rebounding off the place;
  - painted light shafts;
  - extreme background animation and curved perspective.
- **Untried in this film:**
  - the missing drawings;
  - the blade passing through him;
  - glass held still, then falling up;
  - the chain collapse.
  - As with A2, the 45 s draft is the test.
- **The light follows the start image.** It is dusk, pinker and more muted than A2's field.

## The start image

`MW_P2B_start_frame_plain.png`, 848×480: A2's last frame (frame 1063, 44.29 s) exactly as Kling drew it, with no upscale (the author rejected the upscaler on 20 December; it replaces the upscaled `MW_P2B2_start_frame.png`). It is in the scratchpad, not in git.

```
ffmpeg -i A2.mp4 -vf "select=eq(n\,1063)" -fps_mode passthrough -frames:v 1 MW_P2B_start_frame_plain.png
```

What it shows (positions as % of width and height):
- The view looks steeply down on the elevated rail. The stalled red tram runs from the lower right up to the right edge, its roof crumpled into a wide dent.
- Lucy sits up in the dent at (50,62), legs spread on the roof. Her right sleeve is torn away at the shoulder, and the cleaver is in her left hand at (58,60).
- A floating oil orb sits above her at (53,28).
- Gaku stands on the brick walkway beside the rail, behind its railing, at (22,18). He is small, three-quarter from behind, looking down.
- A steel gantry for the overhead wires stands at the left edge, and an air unit with three fans sits on the tram roof at upper right.
- The light is a muted dusk of mauve and pink, with violet shade.

## Settings

| What | Value |
| --- | --- |
| Model | Kling 4.5 Preview (on Higgsfield: `kling_4_5_preview`, `prompt_mode` `director`) |
| Inputs | The text below, and `MW_P2B_start_frame_plain.png` as the start image. No references and no end image. |
| Length | 45 s |
| Aspect | 16:9 |
| Resolution | A 480p draft (`draft: true`), about 45 credits as for A2; finishing a keeper at 1080p is about 112.5 more |

## The prompt (send the text between the fences as it stands)

```text
【TITLE】 MUTANT WORLD · FOOTHOLD · KNOCK TWICE 2 OF 3 · ONE HUNDRED PERCENT · TAKE B (2:15–3:00)

【FORMAT】 2D hand-drawn anime, drawn frame by frame. 12 cuts, hard cuts only, only at the times written. 45 seconds, ending exactly at 45.0 s. 16:9, 24 frames a second. Spoken in Japanese: one line. Native sound: voices and effects, no music. No title card, no text.

【START IMAGE】 The take begins on the start image and moves from its very first drawing: no hold on it. The start image is the drawing just before this scene and the master for everything: the style, the line, the colour, the light, the place and the characters' designs. Every later drawing is drawn the same way, in the same light.

【PACE】 Fast. Sakuga fight animation at full speed, never slow motion. Nothing lingers: no hold longer than 0.8 s, no pause between actions, no character standing and waiting. Every cut enters mid-action and leaves mid-action. When one action ends, the next has already begun. The speed tells the story: the thing takes more of her and for a moment she is faster than he can see; then he stops holding back, and every move of his is plain, heavy and final.

【SCENE INTENT】 Knocked into the tram roof, Lucy lets the thing take more of her, and for a moment she is faster than he can see. She laughs. Then she sees her oil sealed under his new skin, and he stops holding back: one hundred percent. Her blade passes through him, he drives her through a tower, the city comes down round them, and she is still coming as his fist loads.

【STYLE】 2D hand-drawn cel animation only, drawn exactly as the start image: flat 2D cel paint, thin tapered ink contours in dark warm brown (never pure black), broad cel shadows, one shadow tone and one highlight tone per colour, hand-painted backgrounds of the city, painted skies of layered clouds, deep blue overhead, apricot and pink low. Finished colour drawings of Japanese TV action anime. Characters and background are one picture in one light. Live line with a faint boil. Clean colour: no hatching, no noise or grain. Not 3D, not CG, no CG sheen, not photoreal.

【RULES IN EVERY FRAME】
1 One of each: Lucy, Gaku, the thing, the tram, the clock tower and every prop appear once. One Lucy even when she vanishes and reappears. One Gaku always: no copies in this take.
2 Bodies: one head, two arms, two legs, joined in order, from any side. The thing has exactly FOUR legs, two front and two rear, rooted in her spine between her shoulder blades; no extra legs.
3 Contact: outlines never cross; a fist against ribs is two shapes; every blow lands on a drawn contact before anything breaks. The one exception: her blade passing through him in cut 8.
4 Hands: five fingers. Lucy's RIGHT ring finger is broken and bent sideways; her right hand cannot grip; weapons and punches only from her LEFT.
5 Props: one of each; they stay put until something moves them; broken things stay broken.
6 Designs: as in the start image and CHARACTERS; only the state changes written there happen. Lucy never heals.
7 No text, numbers, subtitles, logos or watermarks; no writing on signs, the tram or the clock. No number on screen for one hundred percent.

【CHARACTERS】
LUCY: hurt past caring; when the thing takes more of her, something in her laughs. Her feeling shows in her jaw, her breath and her laugh, never in the black eyes.
LOCK LUCY: 1 Deep brown skin, oval face, high cheekbones, full lips; both eyes solid black, whites included, never glowing; branching black veins over her temples and cheeks; a split through the LEFT eyebrow, a purple bruise on the LEFT cheekbone, blood from nose and mouth. 2 Short dense black corkscrew curls, one white lock at the front. 3 Bloodied white wraps on both hands; her RIGHT ring finger broken and bent sideways. 4 A crimson zip track jacket, high collar, an ivory stripe down the left sleeve, its right sleeve torn away at the shoulder (her bare right arm), split up the back, blotched with mud, dust and blood; muddy navy track trousers; white high-top sneakers. 5 28, lean and athletic, half Gaku's bulk. 6 From cut 2 a ridged black spine runs down the outside of her back and short black struts hook round her sides. She hangs, swings or springs on her four legs, sneakers clear of the ground. Her wounds stay open; blood stays visible.
GAKU: bored until the seed; then, without raising his voice, he stops holding back. Feeling shows only in his brows.
LOCK GAKU: 1 Tan skin, a broad square head on a thick neck, heavy jaw, heavy brows over small deep-set pale eyes, broad flat nose, wide thin mouth. 2 A shaved scalp with a grey stubble shadow; clean-shaven face. 3 No accessories. 4 Shirtless; loose indigo trousers gathered at the shins, tied with a mustard-yellow cord, its two ends hanging at the front; barefoot. 5 38, a towering heavyweight: barrel chest, heavy belly over hard muscle, a head and a half taller than Lucy. 6 He walks and he flies. His wounds regenerate in one order, fast: tendons draw together across the opening, muscle fills it, skin seals from the rim, two wet clicks; his blood stays on the outside. From cut 5 a dark lump of her oil under the skin of his left shoulder, moving towards his chest. From cut 8 both arms flat silver metal to the shoulders, and thin branching lightning drawn under the skin of his chest, neck and face, to the end.
THE THING: Lucy's four legs, and now her spine: it takes more of her, and moves her.
LOCK THE THING: exactly four long jointed legs of glossy black oil, thick as her forearm at the root, each longer than Gaku is tall, with hooked tips; thin lavender highlights, never a glow. From cut 2 their roots knot into a ridged spine down her back, and short rib-shaped struts, each no longer than her forearm, hook round her sides. Their tips shed floating oil spheres; a sphere can form a weapon of viscous black crude with strings, drips and a lavender glint. The oil never turns to metal or opens portals.

【BACKGROUND AND SPACE】 Left and right are the frame's; (a,b) is a% of the width from the left and b% of the height from the top.
THE TRAM ROOF, as the start image: the stalled red tram on the elevated rail, its roof dented, Lucy sitting up in the dent (50,62); Gaku on the brick walkway beside the rail, behind its railing, at upper left (22,18).
THE AVENUE: below the rail, an avenue of glass-fronted office towers, shops with awnings, overturned cars, dust, smoke and running people; across the avenue from the tram, a tower with a tall glass facade; a stone clock tower with a white face above the roofs at the avenue's end, the low sun beyond it.
THE LOADED FIST: level, from the side, above the buckled tram: Gaku at LEFT (30,45); Lucy at RIGHT (70,45), airborne; the cracked clock tower leaning behind them at the centre (50,30); one shard of red glass between their faces (50,35).

【PROPS AND STATE】 The cleaver: in Lucy's LEFT hand at the start; melts back into an orb at 0.8 s; formed again at 24.5 s; splashes apart at 38.0 s. The glass facade: cracked at 11.6 s; Gaku's reflection in it shatters at 12.0 s; its glass falling from then, held still in the air at 21.6 s, falling up from 23.8 s. The office columns: broken one after another from 26.4 s. The tower: drops one storey at 29.8 s and folds. The chain of buildings: falling from 30.8 s. The rail and the tram: buckled at 32.0 s. The clock tower: cracked and leaning from 32.4 s.

【COLOUR KEY】 Dusk, as the start image: mauve and pink light, violet shade, peach edges; deep blue sky overhead, apricot low beyond the clock tower; the tram a flat warm red; the glass pale blue with flat white glints; Gaku's silver a cold flat grey-white with hard highlights; the lightning thin flat white-violet lines, never glowing; blood wet vermilion; the oil glossy black with lavender glints. One light, the low apricot sun beyond the clock tower: peach rims, long shadows, smoke turning the streets violet-black, and through the smoke flat, hard-edged painted shafts, never glow. Inside the tower only the window light on the floor. From cut 8 the lightning lights his face in flat white-violet flashes. Hard-edged flat light and shadow. The impact frames are effect drawings, not light.

【LAYOUT AND TIMING】 What moves are drawings, and in this take the layouts move a lot. EXTREME BACKGROUND ANIMATION, where a cut's MOVE names it: the place itself is redrawn by hand every drawing, on ones, its perspective and horizon changing drawing by drawing: it turns around the fighters, travels beside a thrown body, whips past falling concrete, and turns upside down, then resolves to a readable contact drawing at each hit. EXTREME CURVED PERSPECTIVE in every action layout: edges bending outward, strong foreshortening, near limbs huge, near layers crossing the frame; faces and contacts clear near the centre. Bodies use the place in three dimensions: they rebound off rails, columns, glass and falling slabs, and Lucy's four legs plant, hook, vault and haul on whatever is drawn there. DEBRIS: breaking concrete, glass and steel burst into hand-drawn chunks, many of them cubic, each with one flat lit face and one flat shadow face, tumbling on ones, the near ones large and crossing the frame. Impact grammar: two tight anticipation drawings, then explosive spacing. SMEAR: the striking limb wildly off model for ONE or TWO passing drawings, stretched along its arc as solid tapered ink, snapping back to clean anatomy at contact, then immediate recoil; curls, cuffs, blood and grit arrive after the body. MISSING DRAWINGS: Lucy is in one drawing and gone in the next, no inbetweens, no dissolve; in the drawing after she leaves, a jagged black shape of negative space where her silhouette was, for one drawing only. IMPACT FRAMES: ONE drawing in black on white, ONE reversed silhouette, hard flat shapes and speed lines, then full colour. HITSTOP, only at the one HIT: the drawing holds on the contact for three drawings, the impact frames follow, colour snaps back, the drawing shakes twice, smaller the second time. Any other hold on a contact is a plain hold of two drawings.

【ANIMATION MODE】 Hand-drawn, frame by frame, at 24 frames a second. On ones (a new drawing every frame): all action, every strike, every fall, every smear, and everything during background animation. On twos (each drawing held two frames): only the spine knotting, the seed under his skin and Gaku's line. Nothing on threes. Never smooth and floating like AI: a little stepped rather than too smooth. Every move on an arc, with anticipation, a snap into the pose, overshoot and settle, follow-through and overlap. Drag: Lucy's curls and torn cuff two drawings behind; Gaku's cord ends two drawings behind him, until the cord stops in cut 7. Faces in fast action: during smears, swings, falls and travel, faces are turned away, in shadow or small; faces are clear and on model where the action breathes: her laugh, the seed, his line, both faces after the HIT, and the end. Contrast: the few beats that breathe make the speed around them felt. Gaku's mouth moves only on his words. Lucy's black eyes do not blink.

【UNBROKEN ACTION】 Each action is the result of the one before and the cause of the next. A cut changes the layout, not the time: each cut enters mid-action and leaves an action unfinished. Gaze: Lucy's black eyes are always on Gaku or where he will be; Gaku looks at her, or away when bored, until cut 7, when he looks at her and keeps looking. Neither looks out at the viewer; a face seen whole is always turned at least a quarter towards the other.

【VOICE DNA】
GAKU: Japanese; a deep conversational bass, almost bored; quiet, no effort, never shouting.
LUCY: Japanese; a low, rough adult alto with an audible intake of air. She says no words in this take; her cracked laugh is a sound.

【AUDIO DESIGN】 No background music. Immersive environmental sound design only. Every sound hits on its contact, close and hard, as each cut's SFX says; screams have no words. Under everything: wind, the city's hum, far sirens. From cut 8, the crackle of the lightning under his skin.

【CUTS】
CUT 1 (0.0–1.2 s) | THE ROOF
ENTER: the start image: Gaku already turning his back.
LAYOUT: the start image.
ACTING:
0.0–1.2 s (on ones): Gaku turns his back and steps away along the walkway; in the dent Lucy pitches forward onto her LEFT hand, the cleaver melting back into an orb at 0.8 s; her legs claw at the roof; dust shakes off her.
SFX: wind; far sirens; her ragged breath; metal creaking.
STATE OUT: Lucy face down on all fours in the dent, her back up.

CUT 2 (1.2–5.4 s) | THE SPINE
ENTER: the split up the back of her jacket already opening.
LAYOUT: from above and behind her, her back filling the drawing: the torn jacket, the roots of her legs between her shoulder blades, the dented red roof round her.
EMOTION: Lucy letting go (strongest), then something laughing in her (strong, shown).
ACTING:
1.2–2.2 s (on twos): the old tear opens wider, like a mouth taking air.
2.2–3.4 s (on twos): the four roots knot into a ridged black spine down the outside of her back to her waist; short rib-shaped struts hook round her sides.
3.4–4.2 s (on ones): a shudder runs up the spine to her jaw.
4.2–5.4 s (on ones): a cracked laugh leaks out of her; her four legs plant on the roof and lift her.
SFX: a wet stretching breath; oil creaking as it knots; struts clicking; 4.2 s a cracked, breathy laugh, no words.
STATE OUT: Lucy rising on her four legs, the struts spread.
MOVE: EXTREME BACKGROUND ANIMATION 3.4–5.4 s: the roof and the avenue turn round her, from behind her to beside her face, three-quarter, her black eyes towards Gaku at screen left, on ones.

CUT 3 (5.4–10.0 s) | MISSING DRAWINGS
ENTER: Lucy already rising in the dent.
LAYOUT: along the rail at walkway height, held: the dented tram roof at right (75,55); Gaku at left (30,45) on the walkway, his back half to her; the avenue's towers beyond, the glass facade across the avenue behind him.
EMOTION: Lucy joy in the speed (strong); Gaku surprised (small, only in his brows).
ACTING:
5.8 s (on ones): she is gone from the dent in a single drawing; one drawing of jagged black negative space where she was.
5.9 s (on ones): she is at Gaku's side, her LEFT fist driven into his ribs; a plain hold of two drawings on the contact; he bends round the fist.
6.8 s (on ones): gone in one drawing; she is above his shoulder, heel across his face; his head snaps round.
7.6 s (on ones): gone in one drawing; she is below him, LEFT elbow up into his jaw; his feet leave the walkway.
7.8–10.0 s (on ones): he flies backwards over the avenue towards the glass facade, each wound healing with two wet clicks; she springs after him off the railing.
SFX: 5.8 s a dry snap of air; 5.9 s a thud into ribs; 6.8 s a crack; 7.6 s a crack; two wet clicks after each; her cracked laugh between hits.
STATE OUT: Gaku flung towards the facade, Lucy springing after him.

CUT 4 (10.0–15.0 s) | THE FACADE
ENTER: Lucy already in the air after him.
LAYOUT: beside the tower's glass facade, in extreme curved perspective: the facade fills the background; Lucy at the centre (50,50).
EMOTION: Lucy joy in the speed (strongest); Gaku annoyed (small).
ACTING:
10.0–11.6 s (on ones): she runs along the facade on her legs, nearly upside down, overtakes him and drives him into the glass; it cracks.
11.6–12.0 s (on ones): he rebounds off the glass; a beat late his reflection in it shatters, and the glass begins to fall.
12.0–13.6 s (on ones): her legs braced on the glass round him, three LEFT-handed punches into his face and chest, each with two anticipation drawings and a SMEAR; he gives with each.
13.6–14.4 s (on ones): her legs slip on the falling glass; they fall together past the floors.
14.4 s (on ones): a hooked leg tip scores his left shoulder; blood after, glass falling with them.
SFX: 11.6 s a heavy crack of glass; 12.0 s glass shattering; three thuds; legs scraping glass; 14.4 s a wet scrape; wind.
STATE OUT: the cut in his left shoulder, open.
MOVE: EXTREME BACKGROUND ANIMATION 10.0–12.0 s: the facade turns until it hangs nearly upside down, and back to level as he rebounds, on ones; 13.6–15.0 s the facade's floors rush upwards past them.

CUT 5 (15.0–17.0 s) | THE SEED
ENTER: the shoulder wound already starting to close.
LAYOUT: his left shoulder fills the drawing, the wound at the centre (50,50); falling glass passing in the near layer.
ACTING:
15.0–16.0 s (on twos): the wound seals in its order: tendons draw together, muscle fills it, skin seals from the rim; a dark lump of Lucy's oil is trapped under the new skin.
16.0 and 16.2 s (on ones): two wet clicks.
16.2–17.0 s (on twos): the lump creeps under the skin towards his chest.
SFX: wet knitting; 16.0 and 16.2 s two wet clicks; a slow wet creak.
STATE OUT: the lump under his skin, moving.

CUT 6 (17.0–19.6 s) | HE CATCHES IT
ENTER: Gaku already landing on the walkway beside the rail, his back to her.
LAYOUT: on the walkway beside the stalled tram: Gaku at left (35,50), back to her; Lucy at right (70,45) landing on her legs on the railing; glass still falling round them.
EMOTION: Lucy fear (strong, in her breath); Gaku bored (strong).
ACTING:
17.0–17.6 s (on ones): she lands and sees the lump moving under his skin; her laugh stops.
17.6–18.4 s (on ones): she lunges with her LEFT fist.
18.4 s (on ones): without turning, he reaches back and catches her fist in his hand; a plain hold of two drawings on the catch.
18.6–19.6 s (on ones): she wrenches, her legs clawing at the walkway; she cannot pull free.
SFX: 17.6 s her laugh cut off; 18.4 s a hard slap of palm on fist; glass tinkling.
STATE OUT: her fist in his hand; his head starting to turn.

CUT 7 (19.6–23.4 s) | ONE HUNDRED
ENTER: his head already turning to her.
LAYOUT: the two of them from the side at shoulder height: Gaku at left (35,40), three-quarter, now looking at her; Lucy at right (68,45), her fist in his hand between them; the falling glass round them.
EMOTION: Gaku decided (strongest, quiet); Lucy fear (strong, hidden).
ACTING:
19.6–20.4 s (on twos): he turns his head to her; the yellow cord stops fluttering.
20.6–22.4 s (on twos): he speaks, his mouth moving only on the words, eyes on her.
21.6 s (on ones): every falling glass fragment stops in the air.
22.4–23.4 s (on ones): her breath shakes; flat silver starts at his fingers round her fist.
DIALOGUE: GAKU at 20.6: 「なら、百パーセントだ。」 (low, quiet, no effort)
SFX: falling glass cut off at 21.6 s; her breath and the wind; 22.4 s a thin metal ring.
STATE OUT: silver spreading from his hand, the glass held still in the air.

CUT 8 (23.4–26.0 s) | THROUGH THE BLADE
ENTER: silver already racing up his arm.
LAYOUT: on the walkway, in curved perspective: Gaku at left (35,45), Lucy at right (65,45), the held glass round them.
EMOTION: Gaku calm (strongest); Lucy rage (strongest).
ACTING:
23.4–23.8 s (on ones): flat silver races up both his arms to the shoulders; thin lightning branches under the skin of his chest, neck and face.
23.8–24.4 s (on ones): the glass falls UP, every fragment rising past them into the sky; he lets go of her fist.
24.5 s (on ones): the cleaver forms in her LEFT hand.
24.6–25.0 s (on ones): she swings it through his body; for three drawings he is ink outline only, no colour, and the blade passes through him.
25.0 s (on ones): his colour snaps back; he is solid inside her guard, chest to her chest.
25.1–26.0 s (on ones): his shoulder drives into her and carries her off the walkway into the tower beside the rail.
SFX: a ringing metal sweep; the crackle of lightning; glass rushing upwards; 24.6 s a hollow rush of air; 25.0 s a solid thud.
STATE OUT: Lucy driven backwards into the tower.

CUT 9 (26.0–29.6 s) | THE COLUMNS
ENTER: Lucy already driven backwards, Gaku's shoulder in her.
LAYOUT: inside the tower, from the side, in extreme curved perspective: a row of office columns; Gaku and Lucy at the centre (50,45).
EMOTION: Gaku calm (strong); Lucy pain (strong).
ACTING:
26.0–29.0 s (on ones): he drives her through the row of columns; from 26.4 s they break one after another, cubic concrete chunks bursting round her back; she rebounds off each and is driven on.
29.0–29.6 s (on ones): the floor above them sags.
SFX: a rhythm of concrete columns breaking; steel groaning.
STATE OUT: the tower beginning to drop.
MOVE: 26.0–29.0 s a pan of the background with them, on ones, the columns in the near layer sliding past fastest.

CUT 10 (29.6–33.6 s) | THE CITY GIVES WAY
ENTER: the tower already dropping.
LAYOUT: across the avenue at street level: the tower at left (30,30); the buildings beyond it to the right; the stalled tram on its rail across the middle; the clock tower at the avenue's end (70,20); people in the street.
EMOTION: terror (strong, shown).
ACTING:
29.6–29.8 s (on ones): the tower drops one storey.
29.8–30.8 s (on ones): it folds, and leans into the next building.
30.8–32.0 s (on ones): a chain of buildings falls towards the tram, one into the next; people in the street run from it.
32.0–32.4 s (on ones): the rail buckles like wire; the tram buckles with it.
32.4–33.6 s (on ones): the last building strikes the clock tower; it cracks and leans.
SFX: a deep roar of falling buildings; steel shrieking; 32.0 s the rail twisting; screams without words.
STATE OUT: the floors of the falling tower coming apart in the air.

CUT 11 (33.6–39.6 s) | STILL COMING
ENTER: two falling floors already closing on Lucy.
LAYOUT: between two falling concrete floors, in extreme curved perspective: Lucy at the centre (50,50).
EMOTION: Lucy rage (strongest); Gaku calm (strongest).
ACTING:
33.6–34.4 s (on ones): she catches herself between the two falling floors on all four legs, two braced up, two braced down.
34.4–35.0 s (on ones): she springs out between them.
35.0–37.0 s (on ones): she shoots up through the falling city, rebounding off falling slabs from leg to leg, the cleaver in her LEFT hand.
37.0–37.6 s (on ones): Gaku is already there above her, his silver forearm rising.
37.6–38.0 s (on ones): two tight anticipation drawings, a SMEAR of the cleaver.
38.0 s HIT (on ones): the cleaver strikes his silver forearm and splashes apart; HITSTOP; IMPACT FRAMES.
38.4–39.6 s (on ones): colour back; oil spatters; both faces in view; his right fist draws back; she brings up her LEFT forearm, empty.
SFX: concrete grinding; 34.4 s a hard snap of her legs; wind roaring; 38.0 s a hard wet clang; oil spattering.
STATE OUT: his fist drawing back; her forearm up.
MOVE: EXTREME BACKGROUND ANIMATION 35.0–37.6 s: the drawing rises with her through the falling city, slabs and windows tumbling past in the near layer and turning round her, on ones; it resolves to a readable contact drawing at 38.0 s.

CUT 12 (39.6–45.0 s) | THE LOADED FIST
ENTER: his fist already drawing back.
LAYOUT: THE LOADED FIST.
EMOTION: Gaku calm (strongest); Lucy fury (strongest).
ACTING:
39.6–41.6 s (on ones): both falling together above the buckled tram; he twists from the hips, his right fist drawn back by his cheek, lightning crawling under his skin; she coils her four legs, her LEFT forearm raised.
41.6–43.4 s (on ones): oil spheres bead at her legs' tips and harden into hooks; the red shard turns between their faces; dust and her curls stream upwards as they fall.
43.4–45.0 s (on ones): the last of the wind-up, his whole weight loading into the fist. Ends at 45.0 s on the loaded fist, before the swing, with everything still moving: the lightning, her curls, the dust, the shard. Full colour, no fade.
SFX: the lightning crackling; wind roaring.
STATE OUT: the fist loaded, not yet thrown.
MOVE: 39.6–45.0 s the background slides upwards behind them as they fall, the leaning clock tower rising behind them, on ones.

【PERFORMANCE ARC】 LUCY: she gives the thing more of herself, laughs at her speed, stops laughing at the seed, and still comes at him. GAKU: bored, then quiet and decided at one hundred percent.

【ANIMATION LOCKS】 Volume and weight; nothing passes through anything, except her blade through his body in cut 8. Regeneration always in its order. Impact frames only at 38.0 s. On model at anticipation, contact, recovery and rest; off model only in the one or two smear drawings of a strike. No morphing, motion blur, glow, flare, frame blending or transparent trails.

【AUDIO LOCKS】 Lip sync to the exact words only, spoken once, by Gaku only. These words only, verbatim, in Japanese: 「なら、百パーセントだ。」 (GAKU, 20.6 s). No other words. Laughs, screams and breaths are sounds, not syllables. No music, no narrator, no sound without a source.

【CONTINUITY LOCKS】
POSITIVE: everyone as the start image and their LOCKS in every drawing; the thing with exactly four legs; Lucy's eyes solid black, her wounds open and bleeding, her right sleeve torn away, her right hand unable to grip. One Gaku. His silver arms and the lightning under his skin from cut 8 to the end. State changes as in PROPS AND STATE.
NEGATIVE: slow motion, lingering holds, characters standing still; the thing with more than four legs; struts as long as legs; two Lucys; two Gakus or copies of him; bodies merging; ghosting or blur when the blade passes through him; Lucy's wounds healing; Lucy gripping with her right hand; changes to faces, hair or costume except as written; dissolves, fades, or cuts except at the times written; a look out at the viewer; 3D, CG or photoreal rendering; glowing eyes, oil or lightning; the oil turning to metal; a black oval, a hole in the air or a portal; text, numbers or a percentage on screen.

【GENERATION PRIORITY ORDER】
1 Fast, unbroken action at full speed, every blow landing
2 The 2D hand-drawn style of the start image; Lucy, Gaku and the thing on model, the thing with exactly four legs, one Gaku
3 Timing: the beats and cuts at their times; the line on Gaku's lips
4 Background animation and curved perspective where written
5 Colour key
6 Sound

【FINAL STATE】 He has stopped holding back; she is still coming; the fist is loaded.
```

## Pre-send checks

Run on the text between the fences on 20 December:

| Check | Result |
| --- | --- |
| Characters | 25,966, under A1's 26,273, the longest Kling has taken here |
| Cuts tile 0 to 45.0 s | Yes: 12 cuts, no gaps or overlaps, ending at 45.0 |
| Every time inside its own cut | Yes, 0 outside; every "cut N" named in the text is the right cut |
| The line inside its cut | 「なら、百パーセントだ。」 at 20.6 s, in cut 7 (19.6 to 23.4 s), matching AUDIO LOCKS |
| Images | None named: a start image only |
| Camera, lens, shot, zoom, focus, dolly, tracking, angle, close-up, fisheye, millimetres, gore | 0; "pan" only as "a pan of the background" (once) |
| Holds | None over 0.8 s on purpose; nothing on threes; one HIT, at 38.0 s |

## Take log

| Take | Where and how | Cost | Verdict |
| --- | --- | --- | --- |
| (none yet) | | | |
