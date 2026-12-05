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
- **CapCut take 1 (2 December):** `out/takes/K05_capcut_take1.mp4`, 1280×720, 24 fps, 30.04 s (721 frames).
  - Dialogue: the eight lines word for word, in order, each once (Whisper small per cut, Whisper base as a check; the
    times from the voicing and the mouths): Stan "What's funny?" 4.2–4.7 s · Chaz "Nothing. Just this idiot." 6.1–7.9 s,
    after a closed-mouth giggle at 5.4 s · Chaz "Dude, you're scaring me." 16.3–17.4 s · Stan "What?" 17.8–18.1 s · Ron
    "Are we getting fired?" 18.8–20.0 s · Stan "Why would you be getting fired?" 20.5–21.8 s, through the grin · Ron
    "You're laughing." 22.4–23.2 s · Stan "Fuck you both." 25.5–26.1 s (not bleeped). Every mouth moves on its own line.
    Their laughter 0–3.3 s; Ron's laugh from 9.6 s, then Stan's forced "HA. HA. HA." from about 12 s, rhythmic, running
    on under the two stares and dying out at 15.8 s; a dead pause; their laughter again from 26.6 s. No music.
    Two things Whisper adds that nobody says: (1) "Thank you very much" over the phone insert (8.0–9.6 s). The sound
    there is the video's tinny cheering: a flat bed at −32 to −39 dBFS with no syllables, 2% of it voiced (Chaz's line
    33%); no-speech probability 0.47 (small) and 0.56 (base) against 0.08 and 0.14 on "What's funny?"; the phrase scores
    a mean log-probability of −1.9 against −0.2 for a real line. Whisper's usual invention on noise. (2) "Yeah!" at the
    start of the last cut (26.6 s): a breathy burst with only a 60 ms flicker of voice (a spoken "yeah" is voiced for
    about 0.3 s), as the two grins break open into the laugh (26.6–26.75 s). By every measure here it is the laugh's
    first burst, but both Whisper sizes write it fairly confidently (−0.5), so one listen at 26.6 s settles it.
  - Cuts: 0–3.3 the couch square-on, Chaz and Ron laughing at the phone, Ron's tail wagging; Stan's legs and hand come
    in at the left at 1.6–1.8 s · 3.3–4.9 Stan from the waist up, flat, past the backs of Ron's and Chaz's heads ·
    4.9–8.0 Chaz and Ron from the chest up, Chaz tilting the phone toward Stan (his hand and trousers at the left edge)
    · 8.0–9.6 the phone's screen as `P05`, in its grey rugged case: the office chair, fists pumping, breaks the finish
    ribbon past a man flat on the track · 9.6–14.4 the three-shot wide as `E03`: Stan looks at Ron, then at Chaz
    (9.6–11.8 s), then the forced laugh in `C08`'s pose from 12.0 s, a hand on his chest and the other held out; the two
    stop dead and stare up · 14.4–17.5 Chaz and Ron staring, Chaz spooked · 17.5–22.0 Stan from the waist up, grinning,
    his hand still on his chest, Ron's head in profile in the foreground · 22.0–24.5 Chaz and Ron; after the line they
    exchange a look (from 23.75 s) · 24.5–26.5 Stan alone, the grin dropping at 25.3 s to his flat look · 26.5–30.0 the
    wide again: they burst out laughing and roll back, Chaz's feet kicking; Stan turns and walks out at the left, gone
    by 29.2 s.
  - On model, checked at full size and at 2–3× in every cut against `C01`, `C03` and `C02`: Stan (no glasses, horns dark
    to the tips, short plain nails, four fingers and a thumb, no tail, no lanyard); Chaz (headphones round his neck in
    every cut, the X-eyed dripping-smile hoodie, clear in the wides and partly behind his arm on the couch, the eye and
    flame tattoos, piercings, no tail); Ron (a man's face with a grey goatee, ram horns, the navy polo, the brown fluffy
    tail with its cream tip). Nobody drawn twice, nobody else in the room. The phone's screen is clean (`P05`'s own
    video and controls): nothing to lay in. The break room is `E03`'s.
  - Wrong: (1) **The phone changes between cuts 3 and 4.** On the couch (cuts 1, 3, 5, 10) Chaz holds Piper's phone
    (`P05`'s rose-gold one with the gold horn logo, Piper's pink phone in `design/BIBLE.md`); the insert shows his own,
    in its grey rugged case, as `P05`. Take 6 is built on Piper's pink phone. (2) **Writing on a wall sign:** a red sign
    at the left edge of cuts 2, 7 and 9 glows with letters ("SAT", "AT"). It is not in `E03`, and the prompt allows
    writing only on the phone. (3) Not a fault, a difference from the package: Stan forces the laugh with his eyes
    squeezed shut (cuts 5, 7, 9), so `C08`'s eyes "not joining in" (open, sliding sideways) are not there; the sound
    carries the forcing.
  - Free fixes here: the watermark taken out (`remove_watermark.py --grow 2 --pix-fmt yuv444p`, a mask of 3,153 px):
    gone at 3× in twelve frames across all ten cuts, with soft smudges where it crossed a drawn edge: the left end of
    the front ceiling light in the wide (cuts 5 and 10, about x 100–145, y 20–45), a ceiling seam behind Stan (cut 9)
    and the plant's leaves at the noticeboard (cut 1). Then the cel pass `--full --no-grade`: `out/takes/K05_cel.mp4`,
    721 frames, 30.04 s. Twos checked: held frames repeat exactly (largest change 0.015), and no drawing is held for a
    single frame except the last frames of cut 1 (Chaz's kick, frame 78) and cut 5 (frame 344), each at its cut; the
    other odd-length cuts end on a hold. The chair's fists still pump in the insert. The original colours are kept:
    every cut is within L −0.6, a −0.4, b +0.3 of the take (on average L −0.3, a −0.2, b +0.2). Whisper small on the
    result hears the eight lines word for word. The sound is the take's, in sync (0 ms), −22.9 LUFS and a peak of −6.1
    dBFS, as the take. Last frame `out/frames/K05_last_frame.png`.
  - Proposed, free, not done: (a) the sign's letters filled with the sign's own red in cuts 2, 7 and 9 (the sign is
    still within each cut, so one mask per cut; tried in scratch on one frame of each cut: the letters go, with a faint
    trace where they touch the frame's edge, to be tidied); (b) the light's left end in the wide rebuilt from the
    fixture's own lines (one patch for each of cuts 5 and 10, whose background is held) and the seam in cut 9 drawn
    through; (c) for the phone, the rose-gold back recoloured to the case's dark grey in the couch cuts, the gold logo
    and corners painted out: delicate, because Chaz's pale pink hands overlap it in nearly the same hue, and at full
    frame it reads simply as a phone. The author's call.
  - **Second round of free fixes (2 December):** `tools/fix_k05.py` (documented at its top), two passes and then the
    cel pass. `take` on the CapCut take gives `out/takes/K05_fixed.mp4` (the sign fixed, the watermark still on).
    `clean` gives `out/takes/K05_clean_v2.mp4`: it takes the watermark out with `remove_watermark.py`'s own mask and fill
    (imported; box 0 0 0.16 0.07, grow 2, 3,159 px on this file), then patches the smudges on the watermark-free frames
    in the same pass. `cel_look.py --full --no-grade` then gives `out/takes/K05_cel_v2.mp4`. All in-between files are
    yuv444p. (a) The sign's letters are filled with the sign's own red: one mask per cut, made on the cut's median frame
    and widened over the letters' glow (1,772, 1,181 and 1,509 px). The fill is smooth and uses the frame's edge as a
    mirror. The result is a plain red sign in cuts 2, 7 and 9, with no trace at the frame's edge at 3×. (b) The smudges:
    there are four places with a held background (cut 1 until Stan walks in at frame 39, and cuts 5, 9 and 10). In each,
    the picture under the mark is recovered from the cut's median frame by dividing the mark out. Its strength is
    measured per pixel from the take, including its faint dark halo, with colour at 4:2:0 resolution. A median then
    takes out the leftover letter edges (5×5 on flat paint, 3×3 on drawn edges), and the result is laid in only where the
    frame still matches the held background, so Stan's horns and body keep the plain fill. At 3–4× beside the take and
    `K05_cel.mp4`: the light's left end is whole again (its end face, corner, lip line and the panel's end); the tile
    seams under "CapCut" run through in the wide; the seam behind Stan in cut 9 is drawn through; the leaves have their
    outlines back and the noticeboard post is straight. No letters read at 1×, and the corner and the sign hold dead
    still within each cut. Not patched: two small smears where the mark crosses Stan's shirt fold and arm outline while
    he stands in the corner (cut 1, frames 39–78). He is a moving figure, so there is no held background to take from,
    and at 1× they read as a crease. (c) The phone was tried and left unchanged. Its back, Chaz's fingers and Ron's hand
    are the same paint (Lab: back L 152–173, a 144–154, b 138–157; Chaz's fingers L 164–190, a 146–152, b 137–142; Ron's
    hand L 147–197, a 145–161, b 154–167). A key on the back's colour greys Chaz's fingers in every couch cut tried
    (frames 20, 130, 175 and 260) and Ron's hand and forearm in cuts 1 and 3. In cut 1 the outline between the phone and
    Ron's hand is open, so a region grown from inside the phone runs up his arm. Only a matte drawn on every drawing
    would separate them. Checked: 721 frames, 30.04 s. The twos are as before: every second frame repeats its drawing
    (largest mean change 0.0001), and the only single-frame drawings are frames 78 and 344, each the last frame of its
    cut. Colours are as before: outside the fixed corners each cut is within L −0.6 to −0.1, a −0.4 to 0 and b 0 to +0.3
    of the take, and within 0.02 of `K05_cel.mp4`. The sound is `K05_cel.mp4`'s, sample for sample (−22.9 LUFS, peak
    −6.2 dBFS). Whisper small per cut hears the eight lines word for word, plus the two known extras (the insert's
    cheering, here "MUSIC", and the "Yeah!" laugh burst at 26.6 s).
