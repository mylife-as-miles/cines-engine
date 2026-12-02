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
- **CapCut take 1 (2 December):** `out/takes/K08_capcut_take1.mp4`, 1280×720, 24 fps, 30.04 s (721 frames).
  - Dialogue: the eight lines word for word, in order, each once (Whisper small per cut, Whisper base as a check; the
    times from the voicing, the two voices' pitch, Stan about 95–125 Hz and Karen 130–260 Hz, and the mouths): Stan
    "Any updates?" 5.9–6.4 s · Karen "No." 6.94–7.17 s, off her face (an insert of her back) · Stan "Anything that needs
    doing?" 8.15–9.1 s · Karen "No." 10.2–10.5 s, off her face · Stan "Any outstanding—" 11.36–12.17 s, cut off by
    Karen's "Stan." 12.22–12.53 s · Karen "Go enjoy yourself." 13.47–14.29 s · Stan "I am enjoying myself."
    15.75–16.85 s · Karen "Jesus Christ. That's depressing." 23.38–25.7 s (not bleeped, not changed). Every mouth moves
    on its own line. The silence before the last line runs 6.5 s (16.85–23.38 s): the look's cut holds 4.3 s of it, the
    two-shot 1.75 s more. No music. Whisper base writes "Any outstanding is Stan."; the "is" (11.93–12.19 s) is Stan's
    own voice at 104–125 Hz, the end of his cut-off "outstanding", before Karen's "Stan." comes in at 264 Hz at 12.22 s.
    Both sizes add "Thank you (very much) for watching" over cuts 1, 8 and 10, Whisper's usual invention on noise;
    nobody says it. Cut 1 holds the fridge door (0.53–0.73 s), its thud as it shuts (2.38–2.51 s, −12 dBFS) and the
    lunch box and steps (4.25–4.85 s), with 3 to 5 voiced 10 ms frames in each against about half in a line; cut 8 stays
    under −37 dBFS with no voiced frame; cut 10 is her heels every half second, 26.35–28.35 s, no voiced frame.
  - Cuts: 0–5.08 the kitchen corner square-on (the fridge, the counter, the doorway onto the floor at the left): Karen
    at the counter, then at the fridge for her lunch box (0.5–2.4 s); Stan comes in from the left at about 1.4 s and
    stops by the doorway; she packs the box into her plum handbag · 5.08–6.67 Stan from the chest up, three-quarter,
    facing right · 6.67–7.96 an insert: Karen's back from the waist, her hand on the bag's strap, the lunch box in the
    bag · 7.96–9.42 Stan as before · 9.42–11.13 the insert again: she takes out her black phone, glances at it and slides
    it into her trouser pocket · 11.13–14.58 the two-shot: Stan at the left, Karen by the fridge at the right, her bag on
    the counter; she turns to him and raises a flat palm · 14.58–17.33 Stan square-on from the waist up, alone ·
    17.33–21.63 Karen square-on from the chest up: the look, her eyes narrowing and a brow lifting · 21.63–25.92 the
    two-shot again; she lifts her bag at the end · 25.92–30.04 a new wide from further back (the round table, the couch
    at the right): Karen, the bag on her shoulder, walks left past Stan, behind the table and behind the wall end at
    the left of the doorway, gone at 28.67 s; Stan turns his back to us (26.1–26.75 s) and stands facing the picture on
    the wall, alone for 1.4 s.
  - On model, checked at full size and at 2–3× in every cut against `C01`, `C05` and `P05`: Stan (olive green, horns
    dark to the tips, no glasses, no tail, no lanyard, short plain nails, four fingers and a thumb); Karen (the sleek
    blonde chin-length bob, short black horns, gold earrings, the beauty mark, dark plum lipstick, the black trouser suit
    over a white blouse, pink pumps, the thin black arrow-tipped tail, the dark nails of her sheet). Her handbag is
    `P05`'s: the plum tote with gold buckles and the pale horn-logo tag, the clear-lidded salad box in it. The break room
    is `E03`'s (the steel fridge and its notes, the grey cupboards, the mugs, the coffee machine and cups, the round
    table and red chairs, the couch, the vending machine, the horn emblem). Nobody drawn twice, nobody else in the room or
    on the floor beyond the doorway, no green figure but Stan, no skulls. No writing: the notes on the fridge (cuts 6, 9,
    10) and the paper pinned behind Karen (cut 8) carry scribble lines, as `E03`'s own noticeboard notes do; the snack
    packets, the microwave and the vending machine show logos and blank displays only.
  - Wrong: (1) **Karen fades out as she leaves (28.42–28.67 s, frames 682–687).** She is passing behind the wall end
    (from frame 680 her front is cut off there), but the model also dissolves her: her legs go first, then her jacket and
    bag go see-through, and for two frames only her blonde bob is left, floating at the wall end with no body under it.
    (2) **Her tail does not go still in the look** (cut 8): it sways at the frame's left edge through the whole hold,
    coming up from the bottom edge some 250 px from her shoulder with nothing leading back to her. (3) Not faults,
    differences from the package: her two "No."s are said over inserts of her back and the bag, not over her face; Stan
    stops two arm's lengths from her, by the doorway; in the last cut she brushes past him with her face against his
    shoulder (26.9–27.3 s), squeezing between him and the wall, and he turns his back to us to face the picture on the
    wall rather than the doorway; the silence before the last line is 6.5 s, not about 4; the phone goes into her
    trouser pocket, not her jacket. Cuts 7 and 8 are square-on as the package's layout asks, so Stan and then Karen each
    look straight out of the frame, which the negatives forbid: that comes from the layout, and is the author's call.
  - Free fixes here (`tools/fix_k08.py`, `out/takes/K08_fixed.mp4`): (1) Karen's exit. The last cut is drawn on twos,
    so the fade is three drawings (682, 684, 686); each is now her last whole drawing (680) slid left at her own pace
    (21, 42 and 63 px; her face's leading edge moved about 21 px a drawing over drawings 664–678), over the empty room
    (the median of frames 700–720), hidden by the wall end (left of x 220, as in the take) and, below the table top, by
    the chair backs and the table. She walks on behind the wall end whole and is gone at frame 688 as in the take.
    Checked at 2× and 3× beside the take in `K08_fixed.mp4` and again in `K08_cel.mp4`: legs, tail, jacket, bag and bob
    solid in every drawing; in 686 the last sliver of her bob has her bag's back edge under it; her heel under the table
    moves with her; the room round her matches frames 681 and 688. Then the watermark taken out
    (`remove_watermark.py --grow 2 --pix-fmt yuv444p`, a mask of 3,165 px): gone at 3× in every cut, with smudges where
    its fill crossed a drawn edge: the ceiling seam in the wides (cuts 1 and 10, broken off at about x 110 with a dark
    blob), the ceiling light's lower edge behind Stan (cuts 2 and 4, stepped) and in the two-shots (cuts 6 and 9, ragged
    across x 20–135), the yellow note's lower edge in the inserts (cuts 3 and 5) and the top edge of the paper behind
    Karen in the look (cut 8), both ragged; cut 7 is clean. Then the cel pass `--full --no-grade`:
    `out/takes/K08_cel.mp4`, 721 frames, 30.04 s. Twos checked by each frame's place in its cut: every frame in a
    repeat place shows the same drawing as the one before (largest change 0.018), and no drawing is held for a single
    frame except the last frames of cuts 3 and 5 (frames 190 and 266), each at its cut; the other odd-length cuts end on
    a hold. The original colours are kept: every cut is within L −0.7, a ±0.3, b +0.5 of the take (on average L −0.4,
    a −0.1, b +0.2). Whisper small on the result hears the eight lines word for word. The sound is the take's, in sync
    (0 ms), −16.6 LUFS and a peak of −1.1 dBFS, as the take. Last frame `out/frames/K08_last_frame.png`: Stan alone, his
    back to us.
  - Proposed, free, not done: (a) the watermark's smudges mended as `fix_k05.py clean` does for take 5: the background
    is held in each of these places, so the picture under the mark can be recovered from the take itself by un-blending
    the mark, and laid in where the frame still matches; the two-shots' light (7.3 s on screen) and the note in the
    inserts show it most. (b) The tail in the look: it moves over a held background apart from Karen, so one drawing
    of it can be held through the hold (still, as the package asks), or it can be painted out from the cut's median
    background (a chest-up layout need not show it). It is in her design, so which (or neither) is the author's call.
  - Needs a redraw, only reported: the brush-past in the last cut and Stan facing the wall, not the doorway, if the
    author wants the package's staging (she leaves through the doorway, he watches it); a free edit cannot restage them.
  - Second check (2 December, independent): Whisper small per cut on `K08_cel.mp4` hears the eight lines as logged
    (base's "Nope." for the first "No." is a mishearing: nothing after 7.21 s but the room's floor); cuts, twos,
    colour, loudness, sync, the watermark smudges and the last frame hold. Missed: in the exit fix (frames 682–687)
    her pink heel, with specks of her trouser hem, is laid over the far red chair back under the table (x 232–319,
    y 503–536), where the chair should hide it: a shoe with no leg, 0.25 s. `fix_k08.py`'s chair test (red above 95)
    misses the chair back's shaded part (BGR about 45, 40, 88). Corrected: the tail in the look does not sway all
    through it; it swings twice (frames 423–438 and 464–484) and holds still in between.
- **Second free fix (2 December): `out/takes/K08_cel_v2.mp4`** (`K08_cel.mp4` kept as it is). `clean_mark.py` (the
  un-blend) on `K08_fixed.mp4` → `K08_clean_v2.mp4` → `cel_look --full --no-grade` → `tools/fix_k08_v2.py`, which works
  on the cel pass's twos (one fix per drawing, laid on both frames): (1) the smudges: the ceiling seam in cuts 1 and 10
  runs through again (no dark blob), the light's lower edge in cuts 2, 4, 6 and 9 and the note's in cuts 3 and 5 are
  straight; the un-blend's own leftovers are taken out there too (bright specks on the light's clipped-white panel in
  cuts 6 and 9; faint letter-shaped specks on the ceiling elsewhere), and in cut 7, clean before, `K08_cel.mp4`'s own
  pixels are kept. The paper's top edge behind Karen (cut 8) is much less ragged but still a little soft and lumpy at
  3×. (2) Her tail in the look is **held**, not painted out: drawing 416's tail stands still for the whole cut (it never
  comes near her body, and the wall behind it is identical in every drawing, so no seam). (3) The looks: Stan (cut 7)
  now looks frame-right and Karen (cut 8) frame-left, at each other (in the two-shots he stands left, she right):
  both irises in each eye moved the same amount in every drawing (Stan +6 and +10 px, Karen −18 and −10 px), in the
  lid's coordinates, the white rebuilt where they were; it follows her narrowing (drawings 470–518, where the iris
  reaches the lower lid). No drawing skipped. Checked at 2–8× beside `K08_cel.mp4`: same iris size, colour, pupil and
  ring, no trace at the old place. 721 frames, sound packets identical (same MD5); outside the fixed places the
  picture differs by a mean of 1.6 (a cel-pass re-run plus one more encode; the largest single differences are ink
  edge pixels). Not touched: the heel over the chair in the exit (second check above).
- **Second check's fixes (2 December):** `tools/fix_k08_v2.py` re-run on the same cel pass with a fifth part, giving a
  new `out/takes/K08_cel_v2.mp4`. Cut 1's ceiling seam, which the un-blend had left almost gone across x 53–96 (ink
  L 26–29 against 10, the gap greyed), and the short light nick in cut 10's seam (x 29–41) are rebuilt from the seam's
  own columns either side along its fitted line. The ink across the gap is now L 11–13 and the ceiling round it
  Lab a 18–20. The paper's lumpy top edge behind Karen in cut 8 is rebuilt as the wall above going over to the paper
  below along the edge's own step, measured on the clean paper past the letters. It is straight at 5×. The faint
  lighter band across Stan's jacket in cut 5's moving frames (226–233, 256–266) is brought down to the jacket's own
  colour below it: 17.3–18.4 L against 18.8–20.8 before, as in `K08_cel.mp4`. Checked at 3–5× beside `K08_cel.mp4`
  and the previous v2. Only cuts 1, 5, 8 and 10 change. The other cuts decode bit-identical to the previous v2, and
  outside the mark's corner the changed cuts differ by encode noise only (mean 0.05–0.29). 721 frames; the sound and
  its packet timings are identical (audio MD5 f1a53f2a8135950e31cbea1d3758259d). Small leftover: the wall inside the
  letters' box in cut 8 is about 1 Lab a less red than beside it, with no letter shapes.
