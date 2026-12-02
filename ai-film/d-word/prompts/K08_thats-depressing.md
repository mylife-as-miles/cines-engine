# D-Word · Take 8 · "That's depressing." · 30 s

Act III, scene D, film time 3:30–4:00 (`design/TAKES.md` gives 25 s; written at 30 s like takes 1–7). Straight on from
take 7 (Stan walked out of the round table's layout at the right, leaving Gary happy with his siege): he finds Karen
packing up to leave for her extended lunch by the break room's doorway. Made by the author in CapCut. Written with the
2D AUTEUR template.

**Dialogue: the author's, word for word, each said once, in this order** (`design/TREATMENT.md` Act III D;
`design/VOICE_BIBLE.md` L39–L46):

> *(Karen is preparing to leave for an extended lunch. Stan approaches.)*
> STAN: "Any updates?"
> KAREN: "No."
> STAN: "Anything that needs doing?"
> KAREN: "No."
> STAN: "Any outstanding—"
> KAREN: "Stan. Go enjoy yourself."
> STAN: "I am enjoying myself."
> *(Karen looks at him.)*
> KAREN: "Jesus Christ. That's depressing."
> *(She picks up her bag and leaves.)*

The treatment: "For her, just another joke. For the audience, it might still be one. For Stan, it's beginning to become
something else." No proposed lines in this take: L39–L46 are all the author's. No other words.

Choices of mine, for the author to overrule:
- Karen at the kitchen counter by the break room's doorway (the take plan's "break room door"): she takes her lunch box
  out of the fridge and packs it into her plum handbag (the author's prop sheet), which stays on the counter until she
  picks it up to leave.
- Stan comes in from the left (he left take 7's layout at the right), still a boss looking for work: his three
  questions come fast and businesslike; Karen answers without stopping what she is doing.
- "Any outstanding—" is cut off by "Stan." (the dash is the author's).
- "Karen looks at him." is a long, silent, deadpan hold (about four seconds): the joke's timing lives in it.
- The last cut lets Karen leave through the doorway onto the floor and holds on Stan alone for about a second and a half
  before the cut. The bible holds on Stan only "from Act IV on"; this is the hinge into Act IV, so the hold is short.
- No one else in these layouts.

## References, in this order (5)

1. `refs/C01_stan_sheet.png` — STAN
2. `refs/C05_karen_sheet.png` — KAREN
3. `refs/E03_break-room.png` — the break room, its doorway onto the floor
4. `refs/P01_break-room-dressing.png` — the fridge, the counter and the kitchen dressing
5. `refs/P05_the-extended-break.png` — Karen's plum handbag with her lunch box, and her phone (only these props)

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`).

**What CapCut got wrong before, named in the prompt:** Karen drawn twice (take 3's whole-floor layout), Karen off model
(long white hair, no horns, a pink tail in take 2's first run), a Stan–Gary mix (glasses, teal horn tips, a tail), long
black nails on Stan, real skulls, a nameplate on the wrong desk (take 4), a wall sign with letters (take 5), a
green-skinned figure who reads as Stan. Each is in the negatives; the room is kept to the two of them.

**Filter risk:** low. "Jesus Christ." is the author's line; if CapCut bleeps or changes it, it is not changed without
the author.

## The film's references for this take (the author's)

- **Primary reference for Stan being excluded from conversations:** Perfect Blue (the author's scene table, takes
  6–9): one face delivering the line to the other across a gap.
- **Writing and tone:** Family Guy and The Office (UK) (deadpan, the boss asking for work no one has); BoJack Horseman
  (the psychology under the jokes: here it starts to show, not yet played).
- **Movement:** Karen — Archer + Inside Job (fast, sharp, impatient; the tail flicks); Stan — BoJack Horseman + Archer
  (minimal).
- **The author's visual rules here:** social separation; Stan animated with less energy than everyone; nobody looks out
  at the viewer; no writing except the designed text; from Act IV on, hold on Stan after everyone has gone (this take
  is the hinge: a short hold).
- **The look to match:** takes 1–7 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1–5 Karen packing, Stan's questions | Paperman 26 (the boss large in the foreground, the hero small behind) | Nana ep 13: a woman in a suit with her bag, on her way out ([view](https://framethrower.ai/animation/nana-2006?clip=1077)); I Have a Crush at Work ep 1: a man and a woman in office clothes facing each other ([view](https://framethrower.ai/animation/i-have-a-crush-at-work-2025?clip=0032)); [all results](https://framethrower.ai/animation?q=a%20businesswoman%20with%20her%20handbag%20on%20her%20shoulder%20about%20to%20leave%2C%20looking%20flatly%20at%20a%20man%20who%20keeps%20asking%20questions) |
| 6–9 "Go enjoy yourself", the look, "That's depressing." | Perfect Blue 72 (a flat two-shot: one face delivering it to the other, a gap of empty wall between them) | The Concierge: two standing, looking at each other in silence ([view](https://framethrower.ai/animation/the-concierge-2023?clip=0812)); When They Cry ep 18: a long look at a man ([view](https://framethrower.ai/animation/when-they-cry-2006?clip=1425)); [all results](https://framethrower.ai/animation?q=a%20woman%20stares%20at%20a%20man%20for%20a%20long%20silent%20beat%20with%20a%20deadpan%2C%20pitying%20look) |
| 10 She leaves, he stays | Paperman 26 | Suzume: someone leaving a room with a bag on the shoulder ([view](https://framethrower.ai/animation/suzume-2022?clip=1855)) |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 8 · THAT'S DEPRESSING. · THE BREAK ROOM, BY THE DOORWAY
References: @Image 1 — model sheet: STAN · @Image 2 — model sheet: KAREN · @Image 3 — background design: the break room of Hell's office, its doorway onto the floor · @Image 4 — prop sheet: the break room's dressing (the fridge, the counter) · @Image 5 — prop sheet: THE EXTENDED BREAK (Karen's plum handbag with her lunch box, and her black phone; only these props from the sheet)
Reference mode · 30 s · 10 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: two voices, each line said a single time · no music

## SCENE INTENT
Stan, the boss, still trying to find something to do, corners Karen as she packs up for her extended lunch and asks her for work: any updates, anything that needs doing, anything outstanding. She shuts every question down without stopping and tells him to go and enjoy himself. He says he is. She looks at him for a long moment, says it is depressing, and leaves. For her, just another joke; for the audience, it might still be one; for Stan, standing alone after she has gone, it is beginning to become something else.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie, black belt, grey-brown trousers, black shoes; hands with short plain nails; no glasses, no tail, no lanyard. KAREN on model as @Image 2: slim, a sleek blonde chin-length bob, short black curved horns, pointed ears, gold earrings, a beauty mark under one eye, heavy-lidded eyes with dark liner, dark plum lipstick; a fitted black trouser suit over a white blouse, pink pointed pumps; a thin black devil's tail with an arrow tip. Only these two, each once in a layout, never twice. No one else in these layouts. No sheet backdrops, no names or captions.
Costume override — none: both wear exactly what their sheet shows.
Background continuity — the break room as @Image 3 and @Image 4: the steel fridge with its sticky notes, the grey wall cupboards, the counter with the coffee machine and paper cups; the doorway onto the floor, and beyond it the rows of cubicles and the long window of lava; the round table and its red chairs nearby; the cream fluorescent panels above; the horn emblem on the wall.
Props and their state — KAREN'S HANDBAG as @Image 5: a dark plum leather tote with a gold-buckled strap and a pale horn-logo tag, open on the counter at the start; her lunch box (a clear-lidded box of salad) goes from the fridge into it in cut 1; she picks the bag up and carries it out in cut 10. KAREN'S PHONE as @Image 5: plain black. No real skulls, no laptop, no cup or trophy, no signs with writing.

## COLOUR KEY
The break room's warm mauves and browns; the cream ceiling panels' even top light; through the doorway, the floor's reds and the orange-red lava. Karen's black suit, blonde bob and pink pumps sharp against the steel fridge and grey cupboards; her plum handbag; Stan's olive green and white shirt. Bright and lively, a sitcom room, even in the long look.
Influences, each with its purpose — Perfect Blue: one face delivering the line to the other across a gap of plain wall; the conversation he is not part of. Paperman: the boss-figure large, the hero small. The Office (UK): the manager asking for work nobody has. Family Guy: deadpan, cut away on the joke. Character animation: Karen as Archer and Inside Job, fast, sharp, impatient, the tail flicking; Stan as BoJack Horseman and Archer, minimal. Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts square-on to the counter and the doorway, horizon line at the standing figures' shoulder height; painted backgrounds held still; character animation on twos, snappy poses, clean holds; Karen quick and busy, Stan still; the long look a true hold. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan, every insult delivered at the same level as a weather report. He never raises his voice. When he forces a laugh it is a little too loud and a little too long, and audibly performed. Tired, not sad: the sadness is never in the voice.
KAREN: Fast New York American. A woman in her forties with a brisk, clipped alto; impatient, efficient, dry. She talks while doing something else and never finishes a pause for anyone.
Only Stan and Karen speak.

## AUDIO DESIGN
The break room: the fridge's hum and its door, the lunch box's lid clicking, the handbag's zip and buckle, the vending machine far off. Karen's heels on the floor. In the long look: only the fridge's hum. Her heels going away across the floor beyond the doorway; then the hum alone. No music.

## OPENING LAYOUT
The counter by the doorway square-on as @Image 3 and @Image 4: Karen at the open fridge at the right, her plum handbag open on the counter beside her; the doorway onto the floor behind at the left, the cubicles and the lava beyond it; nobody else in the layout.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — packing up
[TIME] 0.0–3.5 s
[LAYOUT] the opening layout, both from the knees up; background held.
[STAGING] At 1.5 s Stan walks in from the left and stops beside the counter, an arm's length from her.
[ACTING] Karen takes her lunch box out of the fridge, shuts the fridge with her hip, drops the box into her plum handbag; quick, efficient, her tail flicking. She does not look round.
[SFX] the fridge door; the lid's click; Stan's footsteps stopping.
[STATE OUT] Karen at the counter zipping her bag; Stan beside her.
### CUT 2 — updates
[TIME] 3.5–5.5 s
[LAYOUT] Stan from the chest up, three-quarter, facing right toward her; background held.
[ACTING] Businesslike, hands at his sides.
[DIALOGUE] / V.O. STAN (about 3.8 to 4.6 s): "Any updates?" — flat, businesslike.
[STATE OUT] Stan waiting.
### CUT 3 — no
[TIME] 5.5–7.0 s
[LAYOUT] Karen from the chest up, three-quarter, facing left, busy with her bag; background held.
[ACTING] She checks the bag's buckle without looking at him.
[DIALOGUE] / V.O. KAREN (about 5.7 to 6.0 s): "No." — instant, clipped.
[STATE OUT] Karen busy.
### CUT 4 — anything
[TIME] 7.0–9.0 s
[LAYOUT] as cut 2, Stan from the chest up; background held.
[DIALOGUE] / V.O. STAN (about 7.3 to 8.5 s): "Anything that needs doing?" — flat, a touch quicker.
[STATE OUT] Stan waiting.
### CUT 5 — no
[TIME] 9.0–10.5 s
[LAYOUT] as cut 3, Karen from the chest up; background held.
[ACTING] She glances at her black phone, thumbs it, puts it in her jacket pocket.
[DIALOGUE] / V.O. KAREN (about 9.2 to 9.5 s): "No." — instant, flat.
[STATE OUT] Karen still not looking at him.
### CUT 6 — go enjoy yourself
[TIME] 10.5–14.5 s
[LAYOUT] a two-shot square-on: Stan at the left, Karen at the right with her bag on the counter between them, both from the waist up; background held.
[ACTING] Stan starts his third question; Karen turns to face him for the first time and cuts him off with a flat palm raised, then a bright, dismissive little smile.
[DIALOGUE] / V.O. STAN (about 10.8 to 11.8 s): "Any outstanding—" — cut off. KAREN (about 11.9 to 13.8 s): "Stan. Go enjoy yourself." — brisk, the way you shoo someone.
[STATE OUT] Karen facing him, palm still up.
### CUT 7 — I am
[TIME] 14.5–17.0 s
[LAYOUT] Stan from the chest up, square-on, alone in the layout; background held.
[ACTING] Completely sincere, completely flat. Nothing moves.
[DIALOGUE] / V.O. STAN (about 14.8 to 16.3 s): "I am enjoying myself." — flat, sincere.
[STATE OUT] Stan, deadpan, meaning it.
### CUT 8 — the look
[TIME] 17.0–21.5 s
[LAYOUT] Karen from the chest up, square-on, alone in the layout, a plain stretch of wall beside her; background held.
[ACTING] Karen looks at him. A long, silent, deadpan hold: her eyes narrow by a hair, one eyebrow lifts very slowly; her tail, which has flicked all scene, goes still. Nothing else moves.
[DIALOGUE] (silence)
[SFX] only the fridge's hum.
[STATE OUT] Karen still looking at him.
### CUT 9 — that's depressing
[TIME] 21.5–25.0 s
[LAYOUT] as cut 6, the two-shot square-on, a gap of counter between them; background held.
[ACTING] Karen says it flatly, half to herself, then turns to the counter.
[DIALOGUE] / V.O. KAREN (about 21.8 to 24.0 s): "Jesus Christ. That's depressing." — dry, flat, not unkind.
[STATE OUT] Karen reaching for her bag; Stan still.
### CUT 10 — she leaves
[TIME] 25.0–30.0 s
[LAYOUT] as cut 1, the counter and the doorway square-on, both from the knees up; background held.
[STAGING] Karen picks up her plum handbag, slings it onto her shoulder and walks out through the doorway onto the floor, gone from the layout by 27.5 s. Stan stays where he is.
[ACTING] Her tail flicks once as she goes. Stan stands alone by the counter, hands at his sides, looking at the empty doorway; he does not move.
[SFX] the bag lifted; her heels going away across the floor; then only the fridge's hum.
[STATE OUT] Stan alone in the break room, looking at the empty doorway.

## PERFORMANCE ARC
Stan: businesslike, asking for work → cut off → sincere ("I am enjoying myself") → alone, still, looking at the doorway. Karen: busy, not looking → shutting him down → the long look → a flat verdict → gone, already thinking about lunch.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Social separation, and the hinge into Act IV: every colleague has somewhere to be; Stan is left in the doorway's empty frame. Stan crosses the break room take by take: the couch, the counter, the round table, now the doorway.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still; Karen's movements quick and exact; the long look a true hold. Mouths move only on their own lines, in sync. Hands with four fingers and a thumb, as on the sheets; Stan's nails short and plain. Horns, ears, tail and hair keep their drawn shapes; Karen's bob stays a bob. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Eight lines in order, each said a single time, word for word: STAN "Any updates?" · KAREN "No." · STAN "Anything that needs doing?" · KAREN "No." · STAN "Any outstanding—" · KAREN "Stan. Go enjoy yourself." · STAN "I am enjoying myself." · KAREN "Jesus Christ. That's depressing." A silent hold between the last two. Only Stan and Karen speak. No music.

## CONTINUITY LOCKS
[POSITIVE] Stan and Karen on model, each once per layout · the break room and its doorway as @Image 3 and @Image 4 · Karen's plum handbag and lunch box as @Image 5 · Stan enters at the left; Karen leaves through the doorway
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any line other than the eight · a character drawn twice · anyone else in the layouts · Karen with long hair, no horns, a pink tail or a skirt · Stan with glasses, teal horn tips, a tail, a lanyard or long black nails · a green-skinned figure in the background · a real skull · a laptop, a cup or a trophy · a nameplate or a sign with writing · any writing · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and Stan and Karen on model  2. The eight lines word for word, in order, each once, in sync  3. The long silent look before "That's depressing."  4. Karen leaving with her bag, Stan left alone  5. The break room and its doorway as @Image 3

## FINAL STATE
A laugh that comes out a little thinner than the ones before it: she meant it as a joke, and he is still standing there after she has gone.
```

## Take log

- Package written 2 December 2026. Waiting for the author's CapCut take.
