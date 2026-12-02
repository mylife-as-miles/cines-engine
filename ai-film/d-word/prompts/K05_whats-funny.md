# D-Word · Take 5 · "What's funny?" · 30 s

Act III, scene A, film time 2:00–2:30 (written at 30 s like takes 1–4). Straight on from take 4 (Stan alone at his corner,
the clock on five seconds): he gets up and goes to find something to do. Made by the author in CapCut. Written with the
2D AUTEUR template.

**Dialogue: the author's, word for word, each said once, in this order** (`design/TREATMENT.md` Act III A, with the
author's new lines of 1 December for Stan as the boss; `design/VOICE_BIBLE.md` L18–L26):

> STAN: "What's funny?"
> CHAZ: "Nothing. Just this idiot."
> *(Stan watches the video. Ron bursts into laughter. Stan looks at Ron. Then at Chaz. He forces himself to laugh. A
> little too loudly. A little too long. Both of them stop.)*
> CHAZ: "Dude, you're scaring me."
> STAN: "What?"
> RON: "Are we getting fired?"
> STAN: "Why would you be getting fired?"
> RON: "You're laughing."
> *(Chaz and Ron exchange a look. Stan stops laughing.)*
> STAN: "Fuck you both."
> *(They burst into laughter again. Stan walks away.)*

The treatment: "Genuinely funny: no sad music, no lingering reaction yet." No other words.

Choices of mine, for the author to overrule:
- The video on Chaz's phone is the one on the author's prop sheet (`P05`): an office chair winning a race; seen once, in
  an insert, so the joke reads.
- Stan keeps up his forced grin, stiff, through "What?" and "Why would you be getting fired?", and drops it only on the
  look between them, so "You're laughing" lands on a face still trying.
- Stan walks off out of the layout at the left while they roll about behind him; the cut ends on them laughing (the
  treatment's "no lingering reaction yet").
- The rest of the cast (Piper, Gary, Karen) is elsewhere in the break room for takes 6–8 and kept out of these
  layouts, so no one can be drawn off model or twice.

## References, in this order (7)

1. `refs/C01_stan_sheet.png` — STAN
2. `refs/C03_chaz_sheet.png` — CHAZ
3. `refs/C02_ron_sheet.png` — RON
4. `refs/C08_stan_acting-poses.png` — Stan's forced laugh (its top-left pose only)
5. `refs/E03_break-room.png` — the break room
6. `refs/P01_break-room-dressing.png` — the couch, coffee table and dressing
7. `refs/P05_the-extended-break.png` — Chaz's phone and its video, the chips, the remote

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`), the phone's screen laid in from `P05` if garbled.

**What CapCut got wrong before, named in the prompt:** off-model Chaz (headphones on his head, a single-X hoodie, a tail),
Ron with an animal muzzle, a Stan–Gary mix (glasses, teal horn tips, a tail), long black nails on Stan, characters drawn
twice; the acting sheet's laptop and gold cup could be copied, so both are ruled out.

**Filter risk:** "Fuck you both." is the second strong word (take 4's "fucking" not yet checked: take 4 arrived while
this was written). The line is the author's and is not changed without them.

## The film's references for this take (the author's)

- **Primary reference for Stan's awkward forced laughter:** Fantastic Mr. Fox (the author's scene table, take 5).
  **For Chaz and Ron's chaotic comedy:** Into the Spider-Verse (takes 5 and 11).
- **Writing and tone:** Family Guy (cut away right after the joke), The Office (UK) (the forced laugh is David Brent
  territory: workplace deadpan, the boss trying too hard), BoJack Horseman (the loneliness under it, never played yet).
- **Movement:** Stan — BoJack Horseman + Archer (minimal; the laugh is the only big thing he does, and it is a
  performance); Chaz — Helluva Boss + Smiling Friends; Ron — Hotel Transylvania (movement only).
- **The author's visual rules here:** "when Chaz and Ron laugh, their whole bodies join in"; Stan animated with less
  energy than everyone; social separation (Chaz and Ron share layouts and closeness; Stan apart); "Early on, cut away
  immediately after a punchline"; nobody looks out at the viewer.
- **The look to match:** takes 1–4 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1–2 Chaz and Ron on the couch, Stan arrives | Into the Spider-Verse 267 (two bodies cramming the frame, the room crowded by two people) | Goodbye, Don Glees!: two friends laughing at a phone ([view](https://framethrower.ai/animation/goodbye-don-glees-2022?clip=0089)); Grand Blue Dreaming ep 12: two faces over a phone ([view](https://framethrower.ai/animation/grand-blue-dreaming-2018?clip=1020)) |
| 4–5 The forced laugh, they stop | Fantastic Mr. Fox 17 (a toothy grin held too long, the eyes not joining in); 11 (one face performing, the one beside it not buying it); 296 (two at the frame's edges staring at one in the middle) | Rosario + Vampire ep 3: amusement and discomfort side by side ([view](https://framethrower.ai/animation/rosario-vampire-2008?clip=0160)); SANDA ep 11: a nervous forced smile ([view](https://framethrower.ai/animation/sanda-2025?clip=1191)) |
| 6–8 "Dude, you're scaring me" … "You're laughing" | Fantastic Mr. Fox 252 (deadpan faces in a row, the joke in the stillness); Into the Spider-Verse 290 (the two exchanging a look past one head) | [all results](https://framethrower.ai/animation?q=a%20man%20forcing%20an%20awkward%20fake%20laugh%20while%20two%20others%20stare%20at%20him%20uncomfortably) |
| 9–10 "Fuck you both", he walks off | Perfect Blue 71 (one in front not joining in while the fun carries on behind) | Baby Steps 2 ep 2: a man walks past two in a common room with couches ([view](https://framethrower.ai/animation/baby-steps-2-2015?clip=0112)) |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 5 · WHAT'S FUNNY? · THE BREAK ROOM, THE COUCH
References: @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — acting sheet: Stan's forced laugh (the top-left pose only) · @Image 5 — background design: the break room of Hell's office · @Image 6 — prop sheet: the break room's couch, coffee table and dressing · @Image 7 — prop sheet: THE EXTENDED BREAK (Chaz's phone and its video, the chips, the remote)
Reference mode · 30 s · 10 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: three voices, each line said a single time · no music

## SCENE INTENT
With nothing to do for the first time in eternity, Stan, the boss, tries to join his two slacker employees laughing at a video on the break-room couch. His forced laugh is too loud and too long; it frightens them more than anything he has ever said; they think they are about to be fired. He gives up, swears at them, and they collapse laughing again as he walks off. Genuinely funny, quick and dry: no sad music, no lingering on his face yet.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie, grey-brown trousers, black shoes; hands with short plain nails; no glasses, no tail, no lanyard. His forced laugh as @Image 4's top-left pose: one hand flat on his chest, the other held out, mouth wide, eyes not joining in. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (never on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms, ripped dark jeans, black high-tops; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, black work boots, a brown fluffy tail with a cream tip that wags when he laughs. Only these three, each once in a layout, never twice. No one else in the room in these layouts. No sheet backdrops, no names or captions.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — the break room as @Image 5 and @Image 6: the long red couch at the right with its green throw; the low coffee table in front of it (horn mug, takeaway cup, chips, books, remote); the horn lava lamp on the side table at the far right; the round table with red chairs and the vending machine at the left; through the doorway, the floor and the lava.
Props and their state — CHAZ'S PHONE as @Image 7, playing a video of an office chair winning a race. The bowl of chips and the remote on the coffee table. No laptop, no cup or trophy in anyone's hands.

## COLOUR KEY
The break room's own warm mauves and browns; the red couch and its green throw; the lava lamp's orange glow at the right; the cool glow of Chaz's phone on the two faces. Chaz's pink and black, Ron's orange and navy, Stan's olive green and white shirt. Bright and lively, a sitcom room.
Influences, each with its purpose — Fantastic Mr. Fox: the forced grin held too long, the eyes not joining in; one face performing while the faces beside it don't buy it; square-on deadpan staging. Into the Spider-Verse: Chaz and Ron's chaos, whole bodies crammed into the frame. The Office (UK): the boss trying far too hard to be one of the lads. Family Guy: cut away right after the joke. Character animation: Stan as BoJack Horseman and Archer, minimal (the laugh his only big movement, and it is a performance); Chaz as Helluva Boss and Smiling Friends, loose; Ron as Hotel Transylvania's big warm movement (movement only, not its 3D look). Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts square-on to the couch, horizon line at the height of the seated heads; painted backgrounds held still; character animation on twos, snappy poses, clean holds; when Chaz and Ron laugh their whole bodies join in; Stan moves least of anyone except in the laugh. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan, every insult delivered at the same level as a weather report. He never raises his voice. When he forces a laugh it is a little too loud and a little too long, and audibly performed. Tired, not sad: the sadness is never in the voice.
CHAZ: Laid-back Southern California American. A young man in his twenties with a light, loose tenor and a slacker's drawl, a giggle always close; says "dude" and "brother" as punctuation. Fast when excited, lazy otherwise.
RON: Warm Texan American, slow and drawling. A huge man with a warm, booming bass and a big belly laugh that fills the room. Slow, friendly, a little simple; everything he says sounds like good news.
Only Stan, Chaz and Ron speak.

## AUDIO DESIGN
The break room: the vending machine's hum, the fridge; the tinny sound of the video from Chaz's phone (a chair's wheels, a crowd cheering); Chaz's giggle and Ron's belly laugh. Stan's forced laugh: loud, rhythmic, mirthless, "HA. HA. HA. HA." Then a dead silence where the laughter was. Their laughter erupting again at the end; Stan's footsteps walking away. No music.

## OPENING LAYOUT
The couch square-on as @Image 5 and @Image 6: Chaz and Ron slumped side by side on the red couch, Chaz at the left holding his phone up between them, both laughing; the coffee table in front; the lava lamp at the right.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the couch
[TIME] 0.0–3.0 s
[LAYOUT] the opening layout, the couch square-on, the two of them from the knees up; background held.
[STAGING] Chaz at the left, Ron at the right, shoulders touching, the phone between them.
[ACTING] Both laugh hysterically at the phone, Chaz kicking his feet, Ron's belly shaking, his tail wagging. At 2.0 s Stan's legs and hands come into the layout at the left, standing by the arm of the couch.
[SFX] the phone's tinny video; their laughter.
[STATE OUT] Stan standing at the couch's end, looking down at them.
### CUT 2 — what's funny
[TIME] 3.0–5.0 s
[LAYOUT] Stan from the waist up at the left, the couch and the two below him at the right, seen past the couch's arm; background held.
[ACTING] Stan, hands in his pockets, flat.
[DIALOGUE] / V.O. STAN (about 3.3 to 4.3 s): "What's funny?" — flat, not curious.
[STATE OUT] Stan looking down at the phone.
### CUT 3 — the idiot
[TIME] 5.0–7.5 s
[LAYOUT] Chaz and Ron on the couch from the chest up, square-on; background held.
[ACTING] Chaz, still giggling, tilts the phone toward Stan without looking up.
[DIALOGUE] / V.O. CHAZ (about 5.2 to 6.8 s): "Nothing. Just this idiot." — giggling.
[STATE OUT] the phone tilted up toward Stan.
### CUT 4 — the video
[TIME] 7.5–9.5 s
[LAYOUT] the phone's screen as @Image 7 fills the frame: the office chair rolling down a corridor and winning a race.
[ACTING] The chair crosses the finish line; tiny cheering.
[SFX] the tinny video; then Ron's huge laugh bursts out over it.
[STATE OUT] the chair at the finish.
### CUT 5 — the forced laugh
[TIME] 9.5–14.5 s
[LAYOUT] a three-shot square-on: Chaz and Ron on the couch at the right, Stan standing at the left; background held.
[ACTING] Ron bursts into laughter. Stan looks at Ron. Then at Chaz. A beat. Then he forces himself to laugh, in @Image 4's pose: one hand flat on his chest, the other held out, mouth wide, "HA. HA. HA. HA.", a little too loud, a little too long, his eyes not joining in. Chaz and Ron stop laughing mid-breath and stare up at him, frozen.
[SFX] Ron's laugh, then Stan's loud, rhythmic forced laugh going on too long, then nothing.
[STATE OUT] Stan still laughing; Chaz and Ron staring, motionless.
### CUT 6 — scaring me
[TIME] 14.5–17.5 s
[LAYOUT] Chaz and Ron from the chest up, square-on, staring up out of the layout at the left (at Stan); background held.
[ACTING] Chaz leans away an inch, wide-eyed. Ron's tail stops.
[DIALOGUE] / V.O. CHAZ (about 14.8 to 16.2 s): "Dude, you're scaring me." — quiet, genuinely spooked. STAN, from out of the layout (about 16.6 to 17.1 s): "What?" — flat, still smiling stiffly.
[STATE OUT] the two staring.
### CUT 7 — fired
[TIME] 17.5–21.5 s
[LAYOUT] Stan from the waist up at the left, his stiff grin still on; Ron's head and shoulders at the right edge in the foreground, looking up at him; background held.
[ACTING] Ron, worried, slow. Stan answers through the stiff grin, the grin not moving.
[DIALOGUE] / V.O. RON (about 17.7 to 19.1 s): "Are we getting fired?" — slow, worried, still warm. STAN (about 19.4 to 21.2 s): "Why would you be getting fired?" — flat, through the grin.
[STATE OUT] Stan grinning stiffly.
### CUT 8 — you're laughing
[TIME] 21.5–24.5 s
[LAYOUT] Ron from the chest up on the couch, Chaz beside him; background held.
[ACTING] Ron says it simply; then Chaz and Ron turn their heads and exchange a long look.
[DIALOGUE] / V.O. RON (about 21.7 to 22.9 s): "You're laughing." — plainly, as if that explains everything.
[STATE OUT] Chaz and Ron looking at each other.
### CUT 9 — fuck you both
[TIME] 24.5–26.5 s
[LAYOUT] Stan from the chest up, square-on, alone in the layout; background held.
[ACTING] The grin drops off his face all at once to his usual flat look.
[DIALOGUE] / V.O. STAN (about 25.0 to 26.1 s): "Fuck you both." — flat, a weather report.
[STATE OUT] Stan, deadpan. Cut away right on the line.
### CUT 10 — they lose it
[TIME] 26.5–30.0 s
[LAYOUT] as cut 1, the couch square-on, Chaz and Ron from the knees up, Stan at the left edge; background held.
[ACTING] Chaz and Ron burst into laughter again, rolling against each other, Chaz kicking, Ron slapping his knee, his tail wagging hard. Stan turns and walks out of the layout at the left without looking back.
[SFX] their laughter; Stan's footsteps going.
[STATE OUT] the two of them helpless with laughter on the couch; Stan gone.

## PERFORMANCE ARC
Stan: flat → trying (the forced laugh, a performance) → stiff grin held through the questions → flat again → gone. Chaz: helpless laughter → spooked → helpless laughter. Ron: belly laugh → worried → plain → belly laugh.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Social separation: Chaz and Ron share the couch and every layout; Stan stands apart, at the edge, and leaves alone.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Stan's holds long and still, his laugh rhythmic and mechanical. Mouths move only on their own lines and laughs, in sync. Hands with four fingers and a thumb, as on the sheets; Stan's nails short and plain. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Eight lines in order, each said a single time, word for word: STAN "What's funny?" · CHAZ "Nothing. Just this idiot." · CHAZ "Dude, you're scaring me." · STAN "What?" · RON "Are we getting fired?" · STAN "Why would you be getting fired?" · RON "You're laughing." · STAN "Fuck you both." Stan's forced laugh between the second and third lines. Only Stan, Chaz and Ron speak. No music.

## CONTINUITY LOCKS
[POSITIVE] Stan, Chaz and Ron on model, each once per layout · the break room and couch as @Image 5 and @Image 6 · Chaz's phone and its video as @Image 7 · Stan's laugh pose as @Image 4
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any line other than the eight · a character drawn twice · anyone else in the room · Stan with glasses, teal horn tips, a tail, a lanyard or long black nails · a laptop or a gold cup · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · writing other than on the phone · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and Stan, Chaz and Ron on model  2. The eight lines word for word, in order, each once, in sync  3. Stan's forced laugh, too loud and too long, and their frozen stare  4. "Fuck you both" and the laughter after it  5. The break room as @Image 5

## FINAL STATE
A laugh that should have been easy, made impossible: the boss tried to join in and only managed to frighten them, and they are laughing again before he has even left.
```

## Take log

- Package written 2 December 2026. Waiting for the author's CapCut take.
