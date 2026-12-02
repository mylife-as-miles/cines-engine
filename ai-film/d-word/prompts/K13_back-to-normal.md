# D-Word · Take 13 · "Back to normal" · 30 s

Act VI opens, film time 5:20–5:50 (`design/TAKES.md` gives 25 s; written at 30 s like takes 1–12). Straight on from
take 12's last frame: Stan alone at his corner, his badge in his hand. The alarm. Mortality resumes and everything goes
back to normal. Made by the author in CapCut. Written with the 2D AUTEUR template. Take 14 (the last take) follows.

**Dialogue, each said once** (`design/VOICE_BIBLE.md` L54–L57):

> ANNOUNCER (the PA): "Mortality has officially resumed. Thank you for your patience during this unfortunate period of
> human prosperity." — **L54, the author's, word for word.**
>
> CHAZ: "Oh, come on." — **L55, my proposal, not yet approved.** The treatment has "Chaz complains" without words.
> If not approved: cut 3's [DIALOGUE] becomes "(Chaz's groan, no words)" and the line leaves the AUDIO LOCKS.
>
> KAREN: "Back to it! Intake's at one and climbing." — **L56, my proposal, not yet approved.** The treatment has
> "Karen returns and begins issuing instructions" without words. If not approved: cut 4's [DIALOGUE] becomes "(her
> orders indistinct, no words)" and the line leaves the AUDIO LOCKS.
>
> STAN (into the desk phone): "Intake. Name, cause, and please stop crying." — **L57, my proposal, not yet
> approved.** The treatment has "Answers a call. Processes a soul. Makes a sarcastic remark." without the words. If not
> approved: cut 8's [DIALOGUE] becomes "(his words into the phone indistinct)" and the line leaves the AUDIO LOCKS.

The treatment (Act VI): "An alarm interrupts the silence. ANNOUNCER: Mortality has officially resumed. Thank you for
your patience during this unfortunate period of human prosperity. Everyone groans. Chaz complains. Ron finishes his
noodles. Karen returns and begins issuing instructions. Gary starts complaining about the printer again. Piper ends her
phone call. Stan immediately returns to work. He types. Answers a call. Processes a soul. Makes a sarcastic remark. For
a brief moment, he is visibly happier: the return of work feels like relief. Then, without exaggerating the moment, we
allow him to recognize that relief." (Then "He looks across the room. STAN: Karen?" opens take 14.) The bible: "Repeat
compositions from the beginning with a changed meaning: the drawer, the badge, the terminal, the clock."

Choices of mine, for the author to overrule:
- **The beginning repeated:** take 3's alarm in reverse (the beacons, the PA, the terminals, 000 to 001), and take 1's
  layouts for the others: Gary at the jammed printer, Chaz and Ron in their cubicle, Piper at her cubicle, Karen striding
  down the aisle toward us. The film ends where it started, as if nothing happened.
- **Stan's corner** as take 12 left it (`E10`, take 12's last frame: the badge in his hand, the folders, the skull
  kept). He lays the badge face down on the desk when the alarm goes.
- **The desk phone** is new at his corner (none has been seen there): a plain black office phone with a coiled cord at
  the right of his keyboard, in front of the folders. The voice bible already has his line "into the desk phone".
- **The announcer** is made to sound like a ceiling PA afterwards, for free, as in take 3 (`tools/pa_voice.py`).
- **The relief, then seeing it:** a small real smile on the phone, then it stops a fraction smaller and his eyes go
  still: he has noticed. Not played.

## References, in this order (10)

1. `refs/C01_stan_sheet.png` — STAN
2. `refs/C03_chaz_sheet.png` — CHAZ
3. `refs/C02_ron_sheet.png` — RON
4. `refs/C05_karen_sheet.png` — KAREN
5. `refs/C06_gary_sheet.png` — GARY
6. `refs/C04_piper_sheet.png` — PIPER
7. `refs/E01_open-office.png` — the floor
8. `refs/E10_stans-corner-badge.png` — Stan's corner as take 12 left it (take 12's last frame, watermark out)
9. `refs/P06_soul-intake-terminal.png` — the terminal: SOUL INTAKE 000 and 001 (only these screens)
10. `refs/P08_infernal-resources.png` — the PA speakers and alarm beacons, the jammed copier (only these props)

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`), the announcer's line through the PA treatment (`pa_voice.py`).

**What CapCut got wrong before, named in the prompt:** characters drawn twice (Karen in take 3), off-model Chaz, Ron,
Gary, Piper and Karen (take 2's first run), a Stan–Gary mix (glasses, teal horn tips, a tail), long dark pointed nails
on Stan (takes 2 and 7), green-skinned clerks who read as Stan (takes 1, 3, 4, 9), props that change between cuts (take
5), writing that was not designed (take 5's signs), a look out at the viewer (take 6), fangs on Stan (take 6). Each is
in the negatives.

**Filter risk:** low ("Mortality", "please stop crying" are dark jokes, not violence).

## The film's references for this take (the author's)

- **The return of work:** the mortality shutdown's references in reverse: Paperman's corporate framing (takes 3 and 4).
- **Stan's relief:** Arcane's restraint (the author's scene table, takes 12 and 14); Perfect Blue for what is concealed
  (takes 9–12).
- **Writing and tone:** Family Guy and The Office (UK) for the deadpan; BoJack Horseman for what is under it.
- **Movement:** Chaz — Helluva Boss + Smiling Friends; Ron — Hotel Transylvania (movement only); Piper — Helluva Boss;
  Karen — Archer + Inside Job; Gary — Inside Job + Smiling Friends; Stan — BoJack Horseman + Archer.
- **The author's visual rules here:** repeat compositions from the beginning with a changed meaning (the terminal, the
  others' layouts); keep the colours bright; nobody looks out at the viewer; no writing except the designed text.
- **The look to match:** takes 1–12 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1–2 The alarm, the announcement | Paperman 14 (the floor of paper and the clock); take 3's own alarm | [all results: an office alarm, everyone looking up](https://framethrower.ai/animation?q=office%20workers%20at%20their%20desks%20all%20looking%20up%20at%20a%20flashing%20red%20alarm%20light%20on%20the%20ceiling) |
| 3–6 Everyone back to normal | Into the Spider-Verse 169 (eating played big: Ron's last noodles); take 1's own layouts | Bakuman S2 ep 14: noodles at a desk in the office ([view](https://framethrower.ai/animation/bakuman-season-2-2010?clip=1264)) |
| 7 001 | take 3's own terminal insert | — |
| 8 The phone | Fantastic Mr. Fox 169 (on the phone at his desk, square-on and centred) | A Couple of Cuckoos ep 10: a man in a suit on the office phone ([view](https://framethrower.ai/animation/a-couple-of-cuckoos-2022?clip=0699)) |
| 9 He sees the relief | Totoro 216, 217 (the same frame with one small change, held so it counts); Arcane S1E7 54 | — |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 13 · BACK TO NORMAL · STAN'S CORNER AND THE FLOOR
References: @Image 1 — model sheet: STAN · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: RON · @Image 4 — model sheet: KAREN · @Image 5 — model sheet: GARY · @Image 6 — model sheet: PIPER · @Image 7 — background design: the open-plan floor · @Image 8 — background: Stan's corner exactly as the film has drawn it, Stan holding his badge · @Image 9 — prop sheet: the soul-intake terminal (only its SOUL INTAKE 000 and 001 screens) · @Image 10 — prop sheet: INFERNAL RESOURCES (only the PA speakers, the alarm beacons and the jammed copier)
Reference mode · 30 s · 9 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: four voices, four lines · no music

## SCENE INTENT
The alarm breaks the silence and the PA announces, with perfect politeness, that people are dying again. The whole floor groans and goes straight back to normal: Chaz complains, Ron finishes his noodles, Karen orders everyone back to work, Gary fights the printer again, Piper ends her call. The terminal ticks to 001. Stan is back at work at once, typing, answering an intake call with a dry joke, and for a moment he is visibly happier: work is a relief. Then, without making a thing of it, he notices that he is relieved. Bright, busy, funny; the last beat small.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard, plain teeth with no fangs; white shirt with rolled sleeves, loose dark-red tie, black belt, grey-brown trousers, black shoes; olive-green hands with four fingers and a thumb and short, plain, rounded olive-green nails; no glasses, no tail, no lanyard. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, blue headphones round his neck (never on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms, ripped dark jeans, black high-tops; no tail. RON on model as @Image 3: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip. KAREN on model as @Image 4: slim, a sleek blonde chin-length bob, short black curved horns, pointed ears, gold earrings, a beauty mark under one eye, dark plum lipstick; a fitted black trouser suit over a white blouse, pink pointed pumps; a thin black devil's tail with an arrow tip. GARY on model as @Image 5: thin, grey-beige skin, a thin man's face, brown side-parted hair, small black horns tipped teal, round wire glasses, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts, white socks. PIPER on model as @Image 6: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops and bangles, white crop top under an off-the-shoulder white jacket, pink leggings with cream stripes, white heeled boots. Each character appears once in a layout, never twice. Background clerks only small and far off, none of them green-skinned. No sheet backdrops, no names or captions.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — the floor as @Image 7: rows of grey cubicles receding down a central aisle with a glowing crack; two square columns with horn emblems and red vents; the glass office up a stair on a mezzanine at the upper left; the whole back wall a long window onto falls of lava. On the columns and the ceiling, the PA speakers and the alarm beacons as @Image 10. Stan's corner exactly as @Image 8: the whole desk square-on, the lava lamp at the left, the plain cream mug, the keyboard, the brass STAN / MANAGER nameplate on the front of the desk, the stack of manila folders at the right, the pale skull at the right end, the worn high-backed chair, the glass wall and the floor behind.
Props and their state — STAN'S BADGE as in @Image 8: in his hand in cut 1; he lays it face down on the desk beside the keyboard, where it stays. STAN'S DESK PHONE: a plain black office phone with a coiled cord at the right of his keyboard, in front of the folders, from cut 1 on. THE TERMINAL as @Image 9: SOUL INTAKE 000, ticking to 001 in cut 7. THE ALARM BEACONS as @Image 10: dark at the start, lit and turning red from the end of cut 1. THE COPIER as @Image 10, paper jammed in it. Ron's kraft noodle box with chopsticks. Piper's rose-pink phone with gold corners. Nothing in Stan's hands but the badge and the phone; no second skull; no trophy out of the drawer.

## COLOUR KEY
The office's own warm mauves, browns and brick reds; the cream ceiling tone; the lava window's orange-red glow; the alarm beacons' turning red light sweeping the floor in cuts 1 and 2 and then settling to a slow pulse. Everyone's own bright colours. Bright and lively throughout, never desaturated.
Influences, each with its purpose — Paperman: the corporate floor and the work coming back. Arcane: the restraint in Stan's face at the end. Perfect Blue: what is concealed; nobody notices. Character animation: Chaz as Helluva Boss and Smiling Friends; Ron as Hotel Transylvania's big warm movement (movement only, not its 3D look); Piper as Helluva Boss; Karen as Archer and Inside Job, sharp; Gary as Inside Job, fussy; Stan as BoJack Horseman and Archer, minimal. Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts; the floor square-on down its central aisle, horizon line at desk height; Stan's corner square-on exactly as @Image 8; the insert square-on to the screen, its writing level and readable; painted backgrounds held still; character animation on twos, snappy poses, clean holds; the others lively, Stan quick and busy in cut 8, then still in cut 9. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
ANNOUNCER: Smooth, neutral mid-Atlantic broadcast English. A calm, cheerful, hollow corporate voice from the ceiling's PA speakers: small, slightly echoing down the floor, perfectly polite about terrible news.
CHAZ: Laid-back Southern California American. A young man in his twenties with a light, loose tenor and a slacker's drawl, a giggle always close. Fast when excited, lazy otherwise.
KAREN: Fast New York American. A woman in her forties with a brisk, clipped alto; impatient, efficient, dry. She talks while doing something else and never finishes a pause for anyone.
STAN: Flat, dry London English, unglamorous. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan, every insult delivered at the same level as a weather report. Here quick and brisk, almost cheerful. Tired, not sad.
Only these four speak, only these four lines. Everyone else's groans and talk have no clear words.

## AUDIO DESIGN
Silence at the start: the fluorescent hum only. Then the two-tone alarm whooping from the beacons; the PA's chime before the announcement. After it, a floor-wide groan; then the office starting up again: keyboards, distant phones, the soul-processing machines humming back to life, the terminals' soft beep as the count ticks to 001. Ron's last slurp; Karen's two claps and heels; the copier's grinding and Gary's indistinct grumble; Piper's bright indistinct goodbye; Stan's fast typing and the desk phone's ring. No music.

## OPENING LAYOUT
Stan's corner exactly as @Image 8, as the last take left it: Stan in his chair holding his badge, looking at it, the floor behind the glass quiet.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the alarm
[TIME] 0.0–2.5 s
[LAYOUT] the opening layout; Stan's corner square-on as @Image 8; background held.
[ACTING] Stan holding his badge, still. Silence. Then the alarm whoops; the red beacon light sweeps across him and the floor behind the glass. He looks up, and lays the badge face down on the desk.
[SFX] silence; the alarm's first whoop.
[STATE OUT] Stan looking up, the badge face down on the desk, red light sweeping.
### CUT 2 — the announcement
[TIME] 2.5–9.0 s
[LAYOUT] the floor as @Image 7, square-on down the central aisle, the beacons on the columns lit and turning red, the PA speakers on the columns; background held.
[ACTING] Small clerks all over the floor stop and look up at the speakers. The announcement plays. On its last words the whole floor groans at once, shoulders dropping, heads hitting desks.
[DIALOGUE] / V.O. ANNOUNCER (about 3.0 to 8.8 s), from the PA, cheerful and polite: "Mortality has officially resumed. Thank you for your patience during this unfortunate period of human prosperity."
[SFX] the PA chime; the alarm under it; the floor-wide groan.
[STATE OUT] the floor groaning, the beacons pulsing.
### CUT 3 — Chaz complains
[TIME] 9.0–11.5 s
[LAYOUT] Chaz and Ron from the waist up together in their cubicle, square-on, as at the start of the film; background held.
[ACTING] Chaz throws his head back and slumps in his chair. Ron tips his noodle box up and slurps the last noodles, cheeks full, content.
[DIALOGUE] CHAZ (about 9.3 to 10.1 s), whining: "Oh, come on."
[SFX] a long slurp.
[STATE OUT] Chaz slumped, Ron's box empty.
### CUT 4 — Karen is back
[TIME] 11.5–14.5 s
[LAYOUT] the aisle square-on, Karen from the knees up striding toward us down it, as at the start of the film; background held.
[ACTING] Karen back from her break, phone in one hand, claps twice and points clerks back to their desks without slowing down, her tail flicking.
[DIALOGUE] KAREN (about 11.9 to 14.1 s), brisk: "Back to it! Intake's at one and climbing."
[SFX] two claps; her heels.
[STATE OUT] Karen striding on, clerks scrambling to their desks.
### CUT 5 — the printer
[TIME] 14.5–16.5 s
[LAYOUT] Gary from the waist up beside the jammed copier as @Image 10, square-on, as at the start of the film; background held.
[ACTING] The copier jams again with paper crumpled in its mouth. Gary pushes his glasses up, glares, and smacks its side; it spits a page at him. His mouth goes in an angry mutter with no clear words.
[SFX] the copier grinding; a smack; an indistinct grumble.
[STATE OUT] Gary glaring at the copier.
### CUT 6 — Piper's call
[TIME] 16.5–18.5 s
[LAYOUT] Piper from the waist up at her cubicle, square-on, as at the start of the film; background held.
[ACTING] Piper, her pink phone at her ear, laughs, waves a goodbye to the call, ends it with a tap, sets the phone down and turns to her screen with a sigh.
[SFX] her bright goodbye with no clear words; a tap.
[STATE OUT] Piper at her screen.
### CUT 7 — 001
[TIME] 18.5–20.5 s
[LAYOUT] insert from Stan's eyeline: his monitor square-on, the screen filling the layout, the dark bezel at the edges; background held.
[ACTING] The SOUL INTAKE window exactly as @Image 9: the red bar's count flips from 000 to 001. A line appears in the list.
[SFX] a soft beep.
[STATE OUT] SOUL INTAKE 001.
### CUT 8 — intake
[TIME] 20.5–25.5 s
[LAYOUT] Stan from the chest up at his corner, square-on, the desk phone at the right of his keyboard, the floor busy again behind the glass; background held.
[ACTING] Stan typing fast, sharp and quick, more awake than we have seen him. The desk phone rings; he picks it up without looking and tucks it at his ear, still typing. As he talks he is visibly happier: his shoulders up, his eyes bright, the start of a real small smile. His eyes stay on his screen, never on the viewer.
[DIALOGUE] STAN (about 22.4 to 25.0 s), into the phone, dry and brisk: "Intake. Name, cause, and please stop crying."
[SFX] fast typing; the phone's ring; the floor's busy hum.
[STATE OUT] Stan on the phone, typing, smiling a little.
### CUT 9 — relief
[TIME] 25.5–30.0 s
[LAYOUT] Stan's face close, square-on, the phone at his ear, the busy floor soft behind the glass; background held.
[ACTING] Stan typing one-handed, the small smile still there. Then he notices it. The smile stops, a fraction smaller, not gone; his eyes go still for a beat; the typing slows. He recognises that he is relieved. Nothing more; held.
[SFX] the typing slowing; the floor's hum; the faint voice on the phone with no clear words.
[STATE OUT] Stan still, the phone at his ear, having noticed.

## PERFORMANCE ARC
Stan: the badge in his hand → the alarm → straight back to work, quick and almost happy → a dry joke into the phone → he notices the relief, and the smile stops. The others: groan, grumble and go straight back to their own lives, exactly as at the start.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The beginning repeated with a changed meaning: the same layouts as the opening, the terminal counting up instead of down, the alarm in reverse. Everything is back to normal; only Stan has seen something.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; the others lively, Stan quick in cut 8 and still in cut 9. Mouths move only on their own lines, in sync; the announcer is heard from the PA with no mouth on screen. Hands with four fingers and a thumb, as on the sheets; Stan's nails short, plain and olive green; Stan's teeth plain, no fangs. Horns, ears, tails and hair keep their drawn shapes. Props keep their shapes and colours in every cut. Writing exactly as @Image 9 (SOUL INTAKE, 000, 001) and the nameplate; nothing else written. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Four lines, each said a single time, word for word, in this order: ANNOUNCER "Mortality has officially resumed. Thank you for your patience during this unfortunate period of human prosperity." · CHAZ "Oh, come on." · KAREN "Back to it! Intake's at one and climbing." · STAN "Intake. Name, cause, and please stop crying." Only these lines are spoken; everyone else's talk has no clear words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model, each once per layout · the floor as @Image 7 with the beacons and speakers as @Image 10 · Stan's corner exactly as @Image 8 · the terminal as @Image 9, 000 to 001 · the badge face down on the desk from cut 1 · the desk phone at the right of the keyboard · bright colours all the way through
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any line other than the four · a character drawn twice · Stan with glasses, teal horn tips, a tail, a lanyard, fangs, or long, dark or pointed nails · Chaz with headphones on his head or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · Karen with long hair or no horns · a green-skinned clerk · a second skull · tears · writing other than the terminal's and the nameplate · props that change between cuts · desaturated or gloomy colour · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and every character on model  2. The announcer's line word for word from the PA, and the three other lines in sync  3. Everyone straight back to normal in the opening's layouts; 000 to 001  4. Stan visibly happier on the phone, then noticing it, small  5. Stan's corner exactly as @Image 8

## FINAL STATE
Everything back to normal and busy; Stan on the phone at his corner, having just noticed that he is relieved.
```

## Take log

- Package written 2 December 2026. Waiting for the author's word on the proposed lines L55, L56 and L57, and for the
  author's CapCut take.
