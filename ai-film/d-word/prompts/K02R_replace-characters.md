# D-Word · Take 2 · replace the off-model characters (MAGI-2) · package

The author, 1 December 2026, sending their CapCut take 2 (`out/takes/K02_capcut_take1.mp4`): "Replace all the wrong
characters here... With the right characters with Magi 2".

## What is right and what is wrong in the take (checked here against the sheets)

- **Dialogue: right.** All five lines word for word, in order, each once (Whisper small): CHAZ "Morning, sunshine."
  0.0–2.5 s · STAN "I hope your children disappoint you." 2.5–4.9 s · CHAZ "I don't have children." 4.9–6.3 s · STAN
  "Plenty of time, then." 6.3–8.7 s · CHAZ "Congratulations, dude. You're officially better than us at being miserable."
  about 18.0–21.4 s.
- **Stan: on model.** Green skin, brown hair, dark horns, white shirt, red tie.
- **Chaz: off model.** Dark red hair (sheet: reddish-brown), yellow eyes, headphones on his head (sheet: round his
  neck), a hoodie with one white X (sheet: an X-eyed dripping smile), a devil's tail (sheet: none).
- **Ron: off model.** An animal muzzle and brown hair (sheet: a man's face, grey hair and goatee), tan trousers (sheet:
  black), a devil's arrow tail (sheet: a brown fluffy tail with a cream tip).
- **Gary: off model.** A bald goat's head (sheet: brown hair, a thin man's face, round glasses), a tail (sheet: none).
- **Piper: off model.** Short curly pink hair and pink-and-white striped stockings (sheet: long wavy peach hair, pink
  leggings with cream stripes, white crop top, white boots).
- **Karen: off model.** Long white-blonde hair and no horns, a pink tail (sheet: a blonde bob, short black horns, a
  black arrow-tipped tail).
- Kept as the take has them, because the author asked for the characters only: the cuts, layouts, backgrounds, props
  (the real skull on the desk included), acting and timing.

## The route

MAGI-2 takes the take itself as a **video reference** (`video_references`, up to 30 s) together with the character
sheets as image references, so it can keep the take's cuts, layouts and timing and redraw the characters. The take is
sent with CapCut's watermark taken out first (`tools/remove_watermark.py`, free), so the mark is not copied.

Two things are new on this production and untried: a video reference (until now image references only, by the
author's rule, made for previs block-outs), and MAGI-2 asked to keep another video's drawing while changing who is in
it. By the method (try untried things short and cheap first), a **5 s test on the busiest cut** comes first: cut 4,
9.5–14.5 s of the take, four wrong characters in one layout (Chaz, Ron, Gary, Piper) and Stan beside them, no dialogue.
If it holds, the whole take.

| Run | Video reference | Image references | Length | Quote |
| --- | --- | --- | --- | --- |
| A. Test | `K02_test_group_9.5-14.5.mp4` (media 3b80551d…) | C01 Stan, C03 Chaz, C02 Ron, C06 Gary, C04 Piper | 5 s | 12.5 credits |
| B. Whole take | `K02_capcut_clean.mp4` (media b0648bbc…) | C01 Stan, C03 Chaz, C02 Ron, C04 Piper, C05 Karen, C06 Gary, P07 trophy | 30 s | 75 credits |

Settings for both: MAGI-2 · 16:9 · 1080p (the only size) · sound on · one take. Balance now 935.34.

Sound: MAGI-2's own sound stays on. Afterwards, free: if the redrawn mouths keep the take's timing, the take's own
dialogue track (already right, word for word) can be laid back under the new picture; the author chooses between the
two by ear. Then the cel pass on strict twos (`cel_look.py --full`).

## Prompt A · the 5 s test

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2, CUT 4 · TALK AROUND HIM (characters redrawn on model)
References: @Video 1 — the cut to redraw (layout, staging, acting, timing) · @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — model sheet: GARY · @Image 5 — model sheet: PIPER
Video-reference mode · 5 s · 1 cut · 16:9 · 2D cel animation

## SCENE INTENT
The same cut as @Video 1, drawing for drawing, with every character drawn correctly from their model sheet. Stan keeps typing while his team stands around his desk; Gary lays an intake report in front of him, and the moment work is mentioned Stan's eyes come up, he initials it, and he goes straight back to typing. The audience should see the real cast of the office for the first time, exactly as designed.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of @Video 1 and the sheets: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Keep from @Video 1, unchanged — the layout, the painted background, the desk, keyboard, skull and papers, where every character stands, every pose and gesture, the timing of every movement, Gary's entrance from the right, the report laid on the desk, Stan's glance and initials, Chaz's wink.
Change from @Video 1 — only how each character is drawn: each one on model as their sheet, replacing the drawing in @Video 1 in the same place and pose.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie; no tail. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (not on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip (not an arrow tail). GARY on model as @Image 4: thin, grey-beige skin, a thin man's face, brown side-parted hair, small black horns tipped teal, pointed ears, round wire glasses, cream shirt, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts; no tail. PIPER on model as @Image 5: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops, white crop top under an off-the-shoulder cream jacket, pink leggings with cream stripes. Each character appears once, never twice.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — exactly @Video 1's: Stan's dark swivel chair at the left, the desk running across the bottom of the frame, the glass partition and the floor's red glow behind, the plant at the right.
Props and their state — as @Video 1: the keyboard, the skull on the desk, Gary's intake report.

## COLOUR KEY
Exactly @Video 1's palette: warm mauves, browns and brick reds, the cream ceiling tone, the red-orange glow behind the partition. Stan's olive green and white shirt, Chaz's pink and black, Ron's orange and navy, Gary's plum argyle, Piper's peach and white stand out against the browns.
Influences, each with its purpose — Fantastic Mr. Fox: square-on deadpan staging; Inside Job and Smiling Friends: Gary's fussy delivery; BoJack Horseman and Archer: Stan's minimal, dry movement. Grammar, never imitation: everything stays in the sheets' 2D style.
Layout and timing — @Video 1's layout held exactly; the painted background still; animation on twos with clean holds; Stan moves least of anyone. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
No one says a word in this cut. STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds; a man who sounds about forty, low, dry, flat baritone. CHAZ: Laid-back Southern California American; a young man in his twenties with a light, loose tenor and a slacker's drawl. Everyone else's talk is indistinct chatter with no clear words.

## AUDIO DESIGN
The office morning: fluorescent hum, keyboards clacking, distant phones; the colleagues' chatter as indistinct sound; paper on the desk; a pen scratch as Stan initials. No music.

## OPENING LAYOUT
@Video 1's first drawing: Stan from the chest up at the left in his chair, typing; Chaz leaning behind him; Ron with arms crossed in the middle; Piper standing at the right; the desk and skull across the bottom.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — talk around him
[TIME] 0.0–5.0 s
[LAYOUT] as @Video 1: square-on to the desk, horizon line at the characters' chests, the painted background held.
[STAGING] as @Video 1: Stan left in his chair; Chaz behind him; Ron centre; Gary enters from the right at 0.4 s and stands in front of Piper.
[ACTING] as @Video 1: Stan types; Gary lays the report on the desk (1.6–2.0 s); Stan's eyes come up to it at once (2.5 s), he reaches over and initials it (3.0–4.0 s), then goes straight back to typing (4.5 s); Chaz winks; Ron and Piper idle.
[DIALOGUE] (no dialogue: indistinct chatter only)
[SFX] keys, paper, pen, chatter.
[STATE OUT] Stan typing again, the report initialled, the four standing round him.

## PERFORMANCE ARC
Stan: absent → alert for one beat at the word work → absent again. The team: idle, chatting, around him but not with him.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Social separation: they share the space and the chat; Stan shares only the work.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still. Hands with four fingers and a thumb, as on the sheets. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
No spoken words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model as their sheet, each once · @Video 1's layout, background, props, poses and timing
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · a character drawn twice · any writing · music

## GENERATION PRIORITY ORDER
1. Every character on model as their sheet  2. @Video 1's layout, staging and timing kept  3. The 2D cel style unchanged  4. Stan's glance and initials on the beat

## FINAL STATE
The office's real faces at last, chatting around a man who only looks up for paperwork.
```

## Prompt B · the whole take (30 s), if the test holds

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2 · "MORNING, SUNSHINE" (characters redrawn on model)
References: @Video 1 — the take to redraw (cuts, layouts, staging, acting, timing, dialogue) · @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — model sheet: PIPER · @Image 5 — model sheet: KAREN · @Image 6 — model sheet: GARY · @Image 7 — prop sheet: THE TROPHY
Video-reference mode · 30 s · 10 cuts · 16:9 · 2D cel animation

## SCENE INTENT
The same take as @Video 1, cut for cut and drawing for drawing, with every character drawn correctly from their model sheet. Chaz needles Stan, Stan insults him back without looking up, the team chats around him, Karen drops off his Employee of Eternity award, Chaz congratulates him, Stan gives him the finger, everyone laughs, and the award goes into the drawer. The audience should meet the real cast exactly as designed, and laugh with them.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of @Video 1 and the sheets: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Keep from @Video 1, unchanged — the ten cuts at the same times, every layout, painted background and prop (the lava lamp, the mug, the skull on the desk, the STAN / MANAGER nameplate, the monitor, the drawer), where every character stands, every pose and gesture, the timing of every movement and every mouth.
Change from @Video 1 — only how each character is drawn: each one on model as their sheet, replacing the drawing in @Video 1 in the same place and pose.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie; no tail. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (not on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip (not an arrow tail). PIPER on model as @Image 4: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops and bangles, white crop top under an off-the-shoulder cream jacket, pink leggings with cream stripes, white boots. KAREN on model as @Image 5: a blonde chin-length bob, short black horns, pointed ears, gold earrings, dark lipstick, black trouser suit, white blouse, a thin black devil's tail with an arrow tip. GARY on model as @Image 6: thin, grey-beige skin, a thin man's face, brown side-parted hair, small black horns tipped teal, pointed ears, round wire glasses, cream shirt, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts; no tail. Each character appears once in a layout, never twice.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — exactly @Video 1's: Stan's Corner with the dark swivel chair, the desk, the lava lamp, the nameplate, the glass partition and the red-lit floor beyond; the monitor and pinboard in the trophy cut; the drawer.
Props and their state — as @Video 1; THE TROPHY as @Image 7: the gold horned-skull cup, arriving in cut 5 and going into the drawer in cuts 9–10.

## COLOUR KEY
Exactly @Video 1's palette: warm mauves, browns and brick reds, the cream ceiling tone, the red-orange glow beyond the partition, the lava lamp's orange. Stan's olive green and white shirt, Chaz's pink and black, Ron's orange and navy, Piper's peach and white, Karen's black and blonde, Gary's plum argyle stand out against the browns; the trophy's gold catches the light.
Influences, each with its purpose — Fantastic Mr. Fox: workplace banter, square-on deadpan staging. Family Guy and The Office (UK): deadpan, cut away right after the joke. Stan as BoJack Horseman and Archer, minimal and dry; Chaz as Helluva Boss and Smiling Friends, loose and bouncy; Ron as Hotel Transylvania's big warm movement (movement only); Karen as Archer and Inside Job, fast and sharp; Gary as Inside Job and Smiling Friends, fussy; Piper as Helluva Boss, big gestures. Grammar, never imitation: everything stays in the sheets' 2D style.
Layout and timing — @Video 1's layouts held exactly; painted backgrounds still; animation on twos with clean holds; Stan moves least of anyone. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan, every insult delivered at the same level as a weather report. He never raises his voice. When he forces a laugh it is a little too loud and a little too long, and audibly performed. Tired, not sad: the sadness is never in the voice.
CHAZ: Laid-back Southern California American. A young man in his twenties with a light, loose tenor and a slacker's drawl, a giggle always close; says "dude" and "brother" as punctuation. Fast when excited, lazy otherwise.
Only Stan and Chaz speak words. Everyone else's talk is indistinct chatter with no clear words.

## AUDIO DESIGN
As @Video 1: the office morning, fluorescent hum, keyboards, distant phones; the colleagues' chatter and laughter as indistinct sound; the trophy set on the desk; the drawer sliding shut. The two voices close and clear. No music.

## OPENING LAYOUT
@Video 1's first drawing: Stan square-on at his desk in the dark swivel chair, the lava lamp and mug at the left, the nameplate on the desk front, the skull at the right; Chaz leaning in at the right behind the partition, waving.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the exchange
[TIME] 0.0–5.0 s
[LAYOUT] as @Video 1: Stan's Corner square-on, Stan centre, Chaz at the right.
[STAGING] as @Video 1.
[ACTING] as @Video 1: Chaz waves and grins; Stan answers without moving.
[DIALOGUE] CHAZ: "Morning, sunshine." (0.0–2.5 s) — bright, teasing. STAN: "I hope your children disappoint you." (2.5–4.9 s) — flat, not looking up.
[SFX] office room tone.
[STATE OUT] Chaz grinning; Stan unmoved.

### CUT 2 — Chaz
[TIME] 5.0–7.0 s
[LAYOUT] as @Video 1: Chaz from the chest up, filling the right of the frame, waving.
[DIALOGUE] CHAZ: "I don't have children." (4.9–6.3 s) — amused, unbothered.
[STATE OUT] Chaz's grin.

### CUT 3 — Stan
[TIME] 7.0–9.1 s
[LAYOUT] as @Video 1: Stan in his chair, three-quarter, the monitor edge at the left.
[DIALOGUE] STAN: "Plenty of time, then." (7.0–8.7 s) — dead flat.
[STATE OUT] Stan's tired eyes.

### CUT 4 — talk around him
[TIME] 9.1–14.8 s
[LAYOUT] as @Video 1: Stan typing at the left; Chaz, Ron, Gary and Piper around the desk.
[ACTING] as @Video 1: Gary lays a report on the desk; Stan's eyes come up at once, he initials it and goes back to typing.
[DIALOGUE] (indistinct chatter only)
[STATE OUT] Stan typing again.

### CUT 5 — the trophy arrives
[TIME] 14.8–18.0 s
[LAYOUT] as @Video 1: the desk and monitor, the pinboard behind.
[ACTING] as @Video 1: Karen sets the trophy on the desk and leaves; her tail is the last thing out.
[DIALOGUE] (none)
[STATE OUT] the trophy on the desk.

### CUT 6 — congratulations
[TIME] 18.0–21.75 s
[LAYOUT] as @Video 1: Stan's Corner square-on, the trophy on the desk, Chaz at the right.
[DIALOGUE] CHAZ: "Congratulations, dude. You're officially better than us at being miserable." (about 18.0–21.4 s) — delighted.
[STATE OUT] Chaz grinning at the trophy.

### CUT 7 — the finger
[TIME] 21.75–25.0 s
[LAYOUT] as @Video 1: Stan from the chest up in his chair, the trophy at the right.
[ACTING] as @Video 1: Stan raises his middle finger without changing his face.
[DIALOGUE] (none)
[STATE OUT] the finger held.

### CUT 8 — everyone laughs
[TIME] 25.0–27.7 s
[LAYOUT] as @Video 1: Stan at the left; Chaz, Ron, Piper and Gary behind the desk laughing; the trophy and skull on the desk.
[ACTING] as @Video 1: their whole bodies laugh; Stan almost smiles.
[DIALOGUE] (laughter only)
[STATE OUT] the team still laughing.

### CUT 9 — the drawer
[TIME] 27.7–29.0 s
[LAYOUT] as @Video 1: the desk's drawers.
[ACTING] as @Video 1: Stan's hand pulls the drawer open.

### CUT 10 — into the drawer
[TIME] 29.0–30.0 s
[LAYOUT] as @Video 1.
[ACTING] as @Video 1: the trophy in the open drawer, Stan's hand on the handle.
[STATE OUT] the award in the drawer.

## PERFORMANCE ARC
Stan: flat and absent → one beat of attention for paperwork → the finger → almost a smile. Chaz: teasing → delighted. The team: idle chatter → whole-body laughter.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The award begins as a joke and goes into a drawer; it ends the film as evidence.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still. Mouths move only on their own lines, in sync, exactly where @Video 1's mouths move. Hands with four fingers and a thumb, as on the sheets; Stan's raised finger clear. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Five lines in order, each said a single time, word for word, at @Video 1's times: CHAZ "Morning, sunshine." · STAN "I hope your children disappoint you." · CHAZ "I don't have children." · STAN "Plenty of time, then." · CHAZ "Congratulations, dude. You're officially better than us at being miserable." Only Stan and Chaz speak words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model as their sheet, each once per layout · @Video 1's cuts, layouts, backgrounds, props, poses and timing · the trophy as @Image 7
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · Karen with long white hair or no horns · a character drawn twice in one layout · any line other than the five · any writing other than the nameplate · music

## GENERATION PRIORITY ORDER
1. Every character on model as their sheet  2. @Video 1's cuts, layouts and timing kept  3. The five lines word for word, in order, each once, in sync  4. The 2D cel style unchanged  5. The trophy as @Image 7

## FINAL STATE
Everyone laughing at the office's most miserable man, including him, almost; and the award, already forgotten in a drawer.
```

## Take log

- Package written 1 December 2026; clips uploaded (free); quotes A 12.5, B 75. Waiting for the author's go.
- Not run: the author sent CapCut take 2 the same evening with every character on model (see the K02 take log). Nothing
  spent; the uploads stay on Higgsfield unused.

## Run C · take 1's chatting cut, redrawn on model, for take 2 (1 December)

The author on take 2's chatting cut (9.1–14.6 s, the team at an empty cubicle, Stan not there): "This is wrong unlike
the other that got the characters wrong". Take 1 staged that cut right, at Stan's desk (Stan typing, the team round
him, Gary lays the report down, Stan initials it), with the wrong characters. So: take 1's cut as the video reference,
redrawn on model, laid into take 2 in place of its own cut. Take 1's cut starts on the same frame as take 2's (219,
9.125 s), so the reference is exactly the length of the gap: frames 219–350 of take 1, 5.5 s
(`out/takes/K02_take1_cut4_9.125-14.625.mp4`, watermark out, Higgsfield media 6fe58a74…).

Settings: MAGI-2 · 16:9 · 1080p · 6 s (whole seconds only; the first 5.5 s are used) · sound on · one take. Image
references C01 Stan, C03 Chaz, C02 Ron, C06 Gary, C04 Piper. **Quote 15 credits**; balance 935.34. Afterwards, free:
scaled to 1280×720, laid into take 2 at 9.125–14.625 s under take 2's own sound (chatter only, no words in this cut),
then the cel pass on the whole take.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2, CUT 4 · TALK AROUND HIM (characters redrawn on model)
References: @Video 1 — the cut to redraw (layout, staging, acting, timing) · @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — model sheet: GARY · @Image 5 — model sheet: PIPER
Video-reference mode · 6 s · 1 cut · 16:9 · 2D cel animation

## SCENE INTENT
The same cut as @Video 1, drawing for drawing, with every character drawn correctly from their model sheet. Stan keeps typing while his team stands around his desk; Gary lays an intake report in front of him, and the moment work is mentioned Stan's eyes come up, he initials it, and he goes straight back to typing. The audience should see the real cast of the office around a man who only looks up for paperwork.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of @Video 1 and the sheets: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Keep from @Video 1, unchanged — the layout, the painted background, the desk, keyboard, skull and papers, where every character stands, every pose and gesture, the timing of every movement, Gary's entrance from the right, the report laid on the desk, Stan's glance and initials, Chaz's wink.
Change from @Video 1 — only how each character is drawn: each one on model as their sheet, replacing the drawing in @Video 1 in the same place and pose.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie; no tail. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (not on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip (not an arrow tail). GARY on model as @Image 4: thin, grey-beige skin, a thin man's face, brown side-parted hair, small black horns tipped teal, pointed ears, round wire glasses, cream shirt, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts; no tail. PIPER on model as @Image 5: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops, white crop top under an off-the-shoulder cream jacket, pink leggings with cream stripes, white boots. Each character appears once, never twice.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — exactly @Video 1's: Stan's dark swivel chair at the left, the desk running across the bottom of the frame, the glass partition and the floor's red glow behind, the plant at the right.
Props and their state — as @Video 1: the keyboard, the skull on the desk, Gary's intake report.

## COLOUR KEY
Exactly @Video 1's palette: warm mauves, browns and brick reds, the cream ceiling tone, the red-orange glow behind the partition. Stan's olive green and white shirt, Chaz's pink and black, Ron's orange and navy, Gary's plum argyle, Piper's peach and white stand out against the browns.
Influences, each with its purpose — Fantastic Mr. Fox: square-on deadpan staging; Inside Job and Smiling Friends: Gary's fussy delivery; BoJack Horseman and Archer: Stan's minimal, dry movement. Grammar, never imitation: everything stays in the sheets' 2D style.
Layout and timing — @Video 1's layout held exactly; the painted background still; animation on twos with clean holds; Stan moves least of anyone. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
No one says a word in this cut. STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds; a man who sounds about forty, low, dry, flat baritone. CHAZ: Laid-back Southern California American; a young man in his twenties with a light, loose tenor and a slacker's drawl. Everyone else's talk is indistinct chatter with no clear words.

## AUDIO DESIGN
The office morning: fluorescent hum, keyboards clacking, distant phones; the colleagues' chatter as indistinct sound; paper on the desk; a pen scratch as Stan initials. No music.

## OPENING LAYOUT
@Video 1's first drawing: Stan from the chest up at the left in his chair, typing; Chaz leaning behind him; Ron with arms crossed in the middle; Piper standing at the right; the desk and skull across the bottom.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — talk around him
[TIME] 0.0–6.0 s
[LAYOUT] as @Video 1: square-on to the desk, horizon line at the characters' chests, the painted background held.
[STAGING] as @Video 1: Stan left in his chair; Chaz behind him; Ron centre; Gary enters from the right at 0.8 s and stands in front of Piper.
[ACTING] as @Video 1: Stan types; Gary lays the report on the desk (2.0–2.4 s); Stan's eyes come up to it at once (2.8 s), he reaches over and initials it (3.2–4.2 s), then goes straight back to typing (4.8 s); a slow blink (5.2 s); after 5.5 s, a still hold on the same layout. Chaz winks; Ron and Piper idle.
[DIALOGUE] (no dialogue: indistinct chatter only)
[SFX] keys, paper, pen, chatter.
[STATE OUT] Stan typing again, the report initialled, the four standing round him.

## PERFORMANCE ARC
Stan: absent → alert for one beat at the word work → absent again. The team: idle, chatting, around him but not with him.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Social separation: they share the space and the chat; Stan shares only the work.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still. Hands with four fingers and a thumb, as on the sheets. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
No spoken words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model as their sheet, each once · @Video 1's layout, background, props, poses and timing
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · a character drawn twice · any writing · music

## GENERATION PRIORITY ORDER
1. Every character on model as their sheet  2. @Video 1's layout, staging and timing kept  3. The 2D cel style unchanged  4. Stan's glance and initials on the beat

## FINAL STATE
The office's real faces at last, chatting around a man who only looks up for paperwork.
```
- Run C sent 1 December after the author's "Send it now": job `e9d46fdf-12df-419c-b857-0c7afcca2c65`, quote 15,
  balance before 935.34.

## Run D · take 1's drawer, redrawn with the sheet's trophy and the drawer full (1 December)

The author: "I prefer the drawer... Of the first", then, asked about its gold cup and the books inside: "Redraw, drawer
full: 10". Reference: take 1's drawer cut, frames 664–720 (2.375 s), its last drawing held to make 4.0 s
(`out/takes/K02_take1_drawer_ref4s.mp4`, media a4d64d42…). Image references: `P07` (the trophy, and the drawer full of
them), `C01` (Stan's hand and cuff). Settings: MAGI-2 · 16:9 · 1080p · 4 s (the first 2.375 s are used) · sound on ·
one take. **Quote 10 credits.** Afterwards, free: laid into take 2 at 27.67–30.0 s in place of take 1's drawer.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2, THE LAST CUT · INTO THE DRAWER
References: @Video 1 — the cut to redraw (layout, the hand's action, timing) · @Image 1 — prop sheet: THE TROPHY (and the drawer full of them) · @Image 2 — model sheet: STAN (his hand and cuff)
Video-reference mode · 4 s · 1 cut · 16:9 · 2D cel animation

## SCENE INTENT
The same cut as @Video 1, drawing for drawing: Stan's hand slides his desk drawer open, drops this year's Employee of Eternity award in, and shuts it. Only the trophy and what is in the drawer change: the drawer is already full of identical awards. The audience laughs at a man who has won so often he files the prize with the others without looking.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of @Video 1: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, warm painted browns and the orange lamp glow on the desk top. 2D cel animation only: not 3D, not CG, not photoreal.
Keep from @Video 1, unchanged — the layout (the desk's front and its drawers filling the frame, the desk top across the top edge with the lamp's base and red button), the hand's path and every movement's timing: the drawer pulled open, the award put in, the drawer pushed shut.
Change from @Video 1 — the award and the drawer's contents only.
Character model — STAN's hand as @Image 2: olive-green skin, four fingers and a thumb, short plain nails, the white shirt cuff rolled at the forearm.
Props and their state — THE TROPHY as @Image 1: a gold horned bull skull on a dark wooden base with a small gold plaque; not a cup, no handles. THE DRAWER as @Image 1's open drawer: packed with identical gold horned-skull awards on dark bases, lying every which way, a heap of them; no books.
Background continuity — exactly @Video 1's desk: dark reddish-brown wood, two drawers, the metal handles.

## COLOUR KEY
Exactly @Video 1's palette: warm reddish browns, the orange lamp glow on the desk top, the gold of the awards catching it. The heap of gold in the dark drawer is the brightest thing in the frame.
Influences, each with its purpose — Family Guy and The Office (UK): the deadpan button, cut away right after the joke; BoJack Horseman: the sadness under it, never played. Grammar, never imitation.
Layout and timing — @Video 1's layout held exactly; the painted background still; animation on twos. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
No one speaks. (STAN, were he to: flat, dry London English, a low, dry, flat baritone.)

## AUDIO DESIGN
The drawer sliding out on worn runners; the award landing on the others with a hollow metal clunk and a rattle of the pile; the drawer shoved shut. The colleagues' laughter fading away behind. No music.

## OPENING LAYOUT
@Video 1's first drawing: the shut drawer, Stan's hand on its handle from the left.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — into the drawer
[TIME] 0.0–4.0 s
[LAYOUT] as @Video 1: the desk's drawers fill the frame, the desk top along the top edge with the lamp base.
[STAGING] Stan's hand from the left of frame.
[ACTING] as @Video 1: the hand pulls the drawer open (0.0–0.4 s), revealing it packed with awards; the hand leaves and comes back with the new award (1.1 s), drops it on the heap (1.3–1.8 s), and shoves the drawer shut (2.0–2.2 s); the hand rests on the handle (2.3 s); from 2.4 s, a still hold on the shut drawer.
[DIALOGUE] (none)
[SFX] drawer out, the clunk and rattle on the heap, drawer shut.
[STATE OUT] the drawer shut, the hand on its handle.

## PERFORMANCE ARC
Stan's hand: automatic, practised, unbothered.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The drawer full of awards is the film's evidence: here a joke, at the end the proof of how long he has been here.

## ANIMATION LOCKS
Timing on twos. The hand with four fingers and a thumb, on model. The awards keep their shape from drawing to drawing; no morphing; no motion blur.

## AUDIO LOCKS
No words. No music.

## CONTINUITY LOCKS
[POSITIVE] the award as @Image 1 · the drawer packed with identical awards as @Image 1 · @Video 1's layout, hand path and timing
[NEGATIVE] a cup or a trophy with handles · books or papers in the drawer · 3D, CG or photoreal rendering · a camera move · long black claws · any writing other than the plaque · music

## GENERATION PRIORITY ORDER
1. The award as @Image 1 and the drawer full of them  2. @Video 1's layout, hand action and timing  3. The 2D cel style unchanged

## FINAL STATE
A laugh that catches slightly: one more award on a pile nobody has ever counted.
```
- **Run C result:** done, 15 charged (935.34 → 920.34 after both runs' first). `out/takes/K02_magi_cut4.mp4`, 1920×1080,
  25 fps, 6.16 s. Checked here: take 1's staging and timing kept (Gary in at 0.8 s, the report down at 2.0–2.4, Stan's
  eyes up at 2.8, initials 3.2–4.2, back to typing 4.8); every character on model (Chaz's hair, horns, hoodie and
  headphones round his neck; Ron's own face, grey hair and goatee, fluffy tail; Gary's hair and glasses; Piper's long
  hair). Left over: a thin orange devil's tail with a cream tip behind Chaz (take 1's Chaz had one; his sheet has none),
  painted out here for free (`tools/paint_out_tail.py`, checked at 2–3.2× on frames 0–140: gone, hand and pen
  untouched; a faint thin blur stays low down where it met Ron's tail). Stan's hands carry long black nails here, as in
  take 1. Its own sound has a voice (Whisper: "He didn't even need to turn here, did he?"), so take 2's chatter stays
  under it.
- **Run D:** sent after the author's "Go: 10", job `e1156be3-c92d-47c1-9ee7-833e4be4258c`. Done, 10 charged; balance
  910.34. `out/takes/K02_magi_drawer.mp4`, 25 fps, 4.24 s. Checked: the drawer packed with `P07` awards on their bases
  with "EMPLOYEE OF ETERNITY" plaques (a few letters garbled), the new award bright gold among the dull old ones, the
  hand's timing as take 1's (open 0–0.33 s, in 1.33–1.67, shut 2.0–2.17); Stan's long black nails again. Its sound reads
  to Whisper as "Thank you for watching! Don't forget to like and subscribe!" (Whisper's usual invention on noise),
  so take 1's drawer sound, timed to the same action, is kept.

## Run E · take 1's laughing cut, redrawn on model, for take 2 (1 December, waiting for the author's go)

Take 2's laughing cut (25.33–27.67 s) stands at the same empty cubicle as its rejected chatting cut, without Stan. Take 1
staged the laugh at Stan's desk: Stan typing in front, almost smiling; Chaz, Ron and Piper laughing with their whole
bodies behind the desk, Gary deadpan at the right, the trophy and the skull on the desk. Reference: take 1's frames
600–663 (25.0–27.67 s), the last drawing held to 4.0 s (`out/takes/K02_take1_laugh_ref4s.mp4`, media a472ebbf…).
Image references: C01 Stan, C03 Chaz, C02 Ron, C04 Piper, C06 Gary, P07 the trophy (take 1 drew a two-handled cup;
take 2's desk has `P07`'s horned skull on its base). Settings: MAGI-2 · 16:9 · 1080p · 4 s · sound on · one take.
**Quote 10 credits**; balance 910.34. Afterwards, free: the first 2.33 s laid into take 2 at 25.33–27.67 s under take
2's own laughter, then the cel pass.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2, CUT 8 · EVERYONE LAUGHS (characters redrawn on model)
References: @Video 1 — the cut to redraw (layout, staging, acting, timing) · @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — model sheet: PIPER · @Image 5 — model sheet: GARY · @Image 6 — prop sheet: THE TROPHY
Video-reference mode · 4 s · 1 cut · 16:9 · 2D cel animation

## SCENE INTENT
The same cut as @Video 1, drawing for drawing, with every character drawn correctly from their model sheet and the award drawn as its prop sheet. Stan has just given Chaz the finger; the whole team behind his desk laughs, and Stan keeps typing, very nearly smiling. The audience laughs with them at the office's most miserable man, who is almost in on it.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of @Video 1 and the sheets: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Keep from @Video 1, unchanged — the layout, the painted background, the desk, keyboard and skull, where every character stands, every pose and gesture, the timing of every laugh and of Stan's near-smile.
Change from @Video 1 — only how each character is drawn, each one on model as their sheet in the same place and pose; and the award on the desk, drawn as @Image 6.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie; hands with short plain nails; no tail. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (not on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip. PIPER on model as @Image 4: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops and bangles, white crop top under an off-the-shoulder cream jacket, pink leggings with cream stripes, white boots. GARY on model as @Image 5: thin, grey-beige skin, a thin man's face, brown side-parted hair, small black horns tipped teal, pointed ears, round wire glasses, cream shirt, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts; no tail. Each character appears once, never twice.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — exactly @Video 1's: Stan's dark swivel chair at the left, the desk across the bottom of the frame, the glass partition and the floor's red glow behind.
Props and their state — THE TROPHY as @Image 6, standing on the desk where @Video 1 has its cup: a gold horned bull skull on a dark wooden base with a small gold plaque; not a cup, no handles. The skull on the desk and the keyboard as @Video 1.

## COLOUR KEY
Exactly @Video 1's palette: warm mauves, browns and brick reds, the cream ceiling tone, the red-orange glow behind the partition. Stan's olive green and white shirt, Chaz's pink and black, Ron's orange and navy, Piper's peach and white, Gary's plum argyle stand out against the browns; the trophy's gold catches the light.
Influences, each with its purpose — Hotel Transylvania (movement only): Ron's big warm laugh with his whole body; Helluva Boss: Chaz's and Piper's loose, bouncy laughs; BoJack Horseman and Archer: Stan's minimal, dry near-smile; Inside Job: Gary's fussy deadpan. Grammar, never imitation: everything stays in the sheets' 2D style.
Layout and timing — @Video 1's layout held exactly; the painted background still; animation on twos; when Chaz and Ron laugh their whole bodies join in; Stan moves least of anyone. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
No one says a word in this cut; only laughter. STAN: Flat, dry London English, a low, dry, flat baritone; he does not laugh aloud here. CHAZ: Laid-back Southern California American; a young man in his twenties with a light, loose tenor, a giggle always close.

## AUDIO DESIGN
The team's laughter, big and warm, Ron's deepest; Stan's keys clacking under it; the office hum. No music.

## OPENING LAYOUT
@Video 1's first drawing: Stan from the chest up at the left in his chair, typing; Chaz leaning in behind him; Ron behind the desk in the middle; Piper and Gary at the right; the trophy and the skull on the desk.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — everyone laughs
[TIME] 0.0–4.0 s
[LAYOUT] as @Video 1: square-on to the desk, horizon line at the characters' chests, the painted background held.
[STAGING] as @Video 1.
[ACTING] as @Video 1: Chaz, Ron and Piper laugh with their whole bodies; Gary stays deadpan; Stan keeps typing, his mouth curling into the barest smile and his eyes closing for a moment (1.3 s); after 2.7 s, a still hold on the same layout.
[DIALOGUE] (no words: laughter only)
[SFX] laughter, keys.
[STATE OUT] the team still laughing, Stan typing, the trophy on the desk.

## PERFORMANCE ARC
Stan: deadpan → almost a smile → deadpan. The team: whole-body laughter at him, warm, not cruel.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The award begins as a joke on his desk; the next cut files it in the drawer with all the others.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still. Hands with four fingers and a thumb, as on the sheets. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
No spoken words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model as their sheet, each once · the trophy as @Image 6 · @Video 1's layout, background, props, poses and timing
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a cup or a trophy with handles · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · Stan with long black nails · a character drawn twice · any writing other than the plaque · music

## GENERATION PRIORITY ORDER
1. Every character on model as their sheet  2. The trophy as @Image 6  3. @Video 1's layout, staging and timing kept  4. The 2D cel style unchanged

## FINAL STATE
Everyone laughing at the office's most miserable man, including him, almost.
```
- **Run E:** sent after the author's "Go: 10", job `d8e8944f-455f-4406-8bbc-4c4a2e4d31a1`. Done, 10 charged; balance
  900.34. `out/takes/K02_magi_laugh.mp4`. **Failed on the characters**: only the trophy changed (`P07`'s skull on its
  base, "EMPLOYEE OF ETERNITY" on the plaque). MAGI-2 kept take 1's off-model drawings this time: Chaz with dark red
  hair, headphones on his head, the single-X hoodie and a tail; Ron with the animal muzzle and brown hair; Gary
  goat-faced; Piper with short hair (her clothes came right). Same route and the same kind of prompt as Run C, which
  held: the video reference can win over the sheets. Not laid in; take 2's own laugh stays until the author decides.

## Run F · the laugh animated from an on-model first drawing (1 December)

The author, after Run E failed: "From the good redraw: 10". First drawing, made here for free
(`out/frames/K02_laugh_first_frame.png`, media cc8e4aa1…): the last drawing of Run C (the team on model round Stan's
desk, the stray tail painted out), with `P07`'s trophy cut from Run E's drawing and set on the desk on Gary's report,
a flat cel shadow under its base. MAGI-2 in first-frame mode (`start_image`; no reference images allowed with it, so
the faces come from that drawing alone). Settings: 4 s · 16:9 · 1080p · sound on · one take. **Quote 10 credits**;
balance 900.34. Afterwards, free: the first 2.33 s into take 2 at 25.33–27.67 s under take 2's laughter, then the cel
pass. Untried: first-frame mode with this cast.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 2, CUT 8 · EVERYONE LAUGHS
References: first frame — the cut's opening drawing (the picture to start from, exactly)
First-frame mode · 4 s · 1 cut · 16:9 · 2D cel animation

## SCENE INTENT
Stan has just given Chaz the finger. The whole team round his desk bursts out laughing, and Stan keeps typing, very nearly smiling. The audience laughs with them at the office's most miserable man, who is almost in on it.

## GLOBAL LOCKS
Style — exactly the first frame's 2D cel style: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — every character stays exactly as drawn in the first frame, in every drawing: STAN at the left in his dark chair (olive-green skin, messy brown hair, dark curved horns, pointed ears, white shirt, dark-red tie); CHAZ behind him (pale pink skin, reddish-brown hair, short cream horns, blue headphones round his neck, black hoodie with the X-eyed dripping smile, tattooed forearm); RON in the middle (orange skin, a man's face with grey hair and a grey goatee, cream ram horns, navy polo); GARY at the right (grey-beige skin, brown hair, black horns tipped teal, round glasses, argyle vest, lanyard); PIPER behind Gary (long wavy peach-pink hair, cream-to-violet horns, white jacket, pink leggings). No one changes face, hair, horns, colours or clothes; no one is added; no tails appear.
Costume override — none.
Background continuity — exactly the first frame's: the glass partition, the floor's red glow beyond, the plant at the right, the desk across the bottom.
Props and their state — on the desk, exactly as in the first frame: the keyboard, the initialled report, the gold horned-skull award on its dark base with its plaque, the skull. Nothing on the desk moves.

## COLOUR KEY
Exactly the first frame's colours: warm mauves and brick reds, the cream ceiling tone, the red-orange glow behind the glass; Stan's olive green, Chaz's pink and black, Ron's orange and navy, Gary's plum argyle, Piper's peach, the award's gold.
Influences, each with its purpose — Hotel Transylvania (movement only): Ron's big warm laugh with his whole body; Helluva Boss: Chaz's and Piper's loose, bouncy laughs; BoJack Horseman and Archer: Stan's minimal, dry near-smile; Inside Job: Gary's fussy deadpan. Grammar, never imitation.
Layout and timing — the first frame's layout held exactly: no camera moves, no zoom. Animation on twos; when Chaz and Ron laugh their whole bodies join in; Stan moves least of anyone.

## VOICE DNA (immutable)
No one speaks; only laughter. STAN does not laugh aloud. CHAZ: a young man's light, loose tenor, a giggle always close.

## AUDIO DESIGN
The team's laughter, big and warm, Ron's deepest; Stan's keys clacking under it; the office hum. No music.

## OPENING LAYOUT
The first frame exactly.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — everyone laughs
[TIME] 0.0–4.0 s
[LAYOUT] the first frame's layout, held.
[STAGING] everyone stays where they are.
[ACTING] at once (by 0.3 s) Chaz throws his head back laughing, fangs showing, shoulders shaking; Ron uncrosses his arms and booms with laughter, his whole big body bouncing; Piper laughs with her hand to her mouth; Gary stays deadpan, a tiny disapproving tilt; Stan keeps typing, eyes half-closed, the corner of his mouth curling into the barest smile (1.0–1.6 s), then flat again. Hold the laughter to the end.
[DIALOGUE] (no words: laughter only)
[SFX] laughter, keys.
[STATE OUT] the team laughing, Stan typing, the award on the desk.

## PERFORMANCE ARC
Stan: deadpan → almost a smile → deadpan. The team: whole-body laughter at him, warm, not cruel.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The award begins as a joke on his desk; the next cut files it in the drawer with all the others.

## ANIMATION LOCKS
Every character on model as the first frame in every drawing. Hands with four fingers and a thumb. Horns, ears and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
No spoken words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character, the award and the desk exactly as the first frame
[NEGATIVE] 3D, CG or photoreal rendering · a camera move or zoom · a face, hair or costume that changes · headphones on Chaz's head · an animal muzzle on Ron · a tail on anyone but Ron · a new character · any new writing · music

## GENERATION PRIORITY ORDER
1. Every character exactly as the first frame  2. The laugh at once and with whole bodies  3. Stan's near-smile  4. The 2D cel style unchanged

## FINAL STATE
Everyone laughing at the office's most miserable man, including him, almost.
```
- **Run F:** sent after the author's "Go: 10", job `631abc8d-5ccf-4ee4-bac6-f4680e11026f`. Done, 10 charged; balance
  890.34. `out/takes/K02_magi_laugh_f.mp4`, 25 fps, 4.24 s. **Held**: every character stays as the first drawing (on
  model) the whole way; Chaz, Ron and Piper burst out laughing by 0.5 s (Piper with her hand to her mouth), Gary stays
  deadpan, Stan keeps typing with the barest smile; the trophy and desk do not move. Laid into take 2 at 608–663 from
  0.4 s in (where the laughter has started, to meet take 2's laughter on the cut), take 2's laughter kept under it.
  First-frame mode holds faces where a video reference can lose them (Run E).
