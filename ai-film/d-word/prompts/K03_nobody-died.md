# D-Word · Take 3 · "Nobody died" · 30 s

Act II opens, film time 1:00–1:30 (`design/TAKES.md` gives 25 s; written at 30 s like takes 1 and 2, the length the
author's CapCut takes come out at). Straight on from take 2 (the award shut in the drawer, the floor back at work). Made
by the author in CapCut. Written with the 2D AUTEUR template.

**Dialogue: the author's, word for word, each said once** (`design/TREATMENT.md`, Act II; L11–L15):

> GARY: "That's statistically impossible."
> CHAZ: "Your girlfriend?"
> GARY: "The mortality rate, Chaz."
> ANNOUNCER: "Due to an unprecedented decline in human fatalities, soul-processing operations have been temporarily suspended."
> *(A brief pause.)*
> ANNOUNCER: "We sincerely apologize for the continued survival of humanity."

No other words. The treatment's beats in order: "An alarm sounds. The monitors begin displaying zeroes."; Gary and Chaz;
"The system shows that nobody on Earth is dying. An emergency announcement plays throughout the building."; the
announcement, the pause, the apology. The celebration that follows is take 4.

Choices of mine, for the author to overrule:
- Stan is seen twice though he says nothing: small at his corner in the wide (the only one not looking up at the
  speakers, eyes on his own 000), and square-on at his desk under the apology, so take 4 can start on him leaning back.
- The last second is Chaz and Ron turning to each other with a slow grin, the fuse for take 4's celebration (the
  treatment's "cut away right after a punchline" for the early acts).
- Karen in the doorway of her own glass office on the mezzanine, phone at her ear, looking up.

## References, in this order (10)

1. `refs/C06_gary_sheet.png` — GARY
2. `refs/C03_chaz_sheet.png` — CHAZ
3. `refs/C01_stan_sheet.png` — STAN
4. `refs/C02_ron_sheet.png` — RON
5. `refs/C04_piper_sheet.png` — PIPER
6. `refs/C05_karen_sheet.png` — KAREN
7. `refs/E01_open-office.png` — the floor
8. `refs/P06_soul-intake-terminal.png` — the terminal: SOUL INTAKE 024, then 000
9. `refs/P08_infernal-resources.png` — the PA speakers and alarm beacons, dim and lit
10. `refs/C07_background-clerks.png` — the background clerks

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`), and the terminal's writing laid in from `P06` if it comes out
garbled.

**What CapCut got wrong before, now named in the prompt:** off-model characters in take 2's first CapCut run (Chaz with
headphones on his head and a tail, Ron with an animal muzzle, Gary goat-faced, Piper's hair short); long black nails on
Stan; a real skull on the desk. The negatives below name each.

## The film's references for this take (the author's)

- **Primary reference for the mortality shutdown:** Paperman (the author's scene table, takes 3 and 4): its composition
  and staging, not its black-and-white (the D-Word stays in colour).
- **Writing and tone:** Family Guy (deadpan, cut away right after the joke), The Office (UK) (workplace deadpan), BoJack
  Horseman (the psychology under the jokes).
- **Movement:** Gary — Inside Job + Smiling Friends; Chaz — Helluva Boss + Smiling Friends; Stan — BoJack Horseman +
  Archer; Ron — Hotel Transylvania (movement only); Karen — Archer + Inside Job; Piper — Helluva Boss.
- **The author's visual rules here:** one frame with size per location, the floor from its front; nobody looks out at
  the viewer; no writing but the designed text (the terminal's SOUL INTAKE and its count); "Early on, cut away
  immediately after a punchline".
- **The look to match:** takes 1 and 2 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1 The alarm | Paperman 30 (the office floor from high above, desks in a grid) | Dead Dead Demons Dededede Destruction ep 18: desks under red emergency light ([view](https://framethrower.ai/animation/dead-dead-demons-dededede-destruction-2024?clip=2533)); Neon Genesis Evangelion ep 22: everyone looks up at once ([view](https://framethrower.ai/animation/neon-genesis-evangelion-1995?clip=2846)); [all results](https://framethrower.ai/animation?q=an%20office%20floor%20bathed%20in%20flashing%20red%20alarm%20light%2C%20workers%20at%20their%20desks%20looking%20up) |
| 2 The zeroes | — | Mobile Police Patlabor ep 10: one glowing zero filling the display ([view](https://framethrower.ai/animation/mobile-police-patlabor-1988?clip=1111)); Ninja Kamui ep 6: a red bar of zeroes ([view](https://framethrower.ai/animation/ninja-kamui-2024?clip=0979)) |
| 3–5 Gary and Chaz | Fantastic Mr. Fox 32 (one at a desk, another cut by the frame edge) | Dead Dead Demons Dededede Destruction ep 11: a man in round glasses pushes them up ([view](https://framethrower.ai/animation/dead-dead-demons-dededede-destruction-2024?clip=1548)); Kemono Michi ep 7 ([view](https://framethrower.ai/animation/kemono-michi-rise-up-2019?clip=0689)) |
| 6–8 The announcement, the pause | Paperman 34 (low across the desks, the floor at desk height) | The Masterful Cat Is Depressed Again Today ep 11: office workers looking up at the ceiling ([view](https://framethrower.ai/animation/the-masterful-cat-is-depressed-again-today-2023?clip=1334)); Super Lovers ep 8: an office frozen in surprise ([view](https://framethrower.ai/animation/super-lovers-2016?clip=0642)); [all results](https://framethrower.ai/animation?q=office%20workers%20frozen%2C%20all%20looking%20up%20at%20a%20loudspeaker%20on%20the%20ceiling%20during%20an%20announcement) |
| 9 The apology on Stan | Paperman 13 (the hero square-on at his desk, symmetrical) | — |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 3 · NOBODY DIED · THE FLOOR
References: @Image 1 — model sheet: GARY · @Image 2 — model sheet: CHAZ · @Image 3 — model sheet: STAN · @Image 4 — model sheet: RON · @Image 5 — model sheet: PIPER · @Image 6 — model sheet: KAREN · @Image 7 — background design: the open-plan office floor of Hell · @Image 8 — prop sheet: THE SOUL INTAKE TERMINAL · @Image 9 — prop sheet: the PA speakers and alarm beacons · @Image 10 — model sheet: the background office clerks
Reference mode · 30 s · 10 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: three voices, each line said a single time · no music

## SCENE INTENT
An ordinary morning in Hell's soul-processing office stops dead. Alarm beacons light, every terminal's count drops to zero, and Gary, the office pedant, cannot believe it; Chaz makes it a joke. Then the building's voice explains, perfectly politely, that nobody on Earth is dying any more, and apologises for humanity's survival. Everyone freezes under the speakers except Stan, who just looks at his own zero. All comedy, deadpan and quick; the audience should feel the whole office's routine stall in one breath.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — GARY on model as @Image 1: thin, grey-beige skin, a thin man's face (not a goat's), brown side-parted hair, small black horns tipped teal, pointed ears, round wire glasses he pushes up, cream shirt with rolled sleeves, argyle sweater vest in plum and brown, brown tie, lanyard ID, tan shorts, white socks; no tail. CHAZ on model as @Image 2: lanky, pale pink skin, wild reddish-brown hair, short cream horns, ear piercings, small fangs, a stubbly chin, blue headphones round his neck (never on his head), black hoodie printed with a cream X-eyed dripping smile, tattooed forearms, ripped dark jeans; no tail. STAN on model as @Image 3: tall and thin, olive-green skin, messy brown hair, dark curved horns, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie; hands with short plain nails; no tail, no lanyard. RON on model as @Image 4: huge and broad, orange skin, a man's face with a grey goatee (not an animal muzzle), grey hair, cream ram horns curling round his ears, hairy forearms, navy polo with a pale stripe at collar and cuffs, black trousers, a brown fluffy tail with a cream tip. PIPER on model as @Image 5: brown skin, long wavy peach-pink hair, cream horns fading to violet, gold hoops and bangles, white crop top under an off-the-shoulder white jacket, pink leggings with cream stripes, white boots. KAREN on model as @Image 6: a blonde chin-length bob, short black horns, gold earrings, dark lipstick, black trouser suit, white blouse, pink pumps, a thin black devil's tail with an arrow tip. Each character appears once in a layout, never twice. Clerks as @Image 10 only, small, in the background, none of them green-skinned. No sheet backdrops, no names or captions.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — the floor as @Image 7: rows of grey cubicles receding down a central aisle with a glowing crack; two square columns with horn emblems and red vents; the glass office up a stair on a mezzanine at the upper left; the whole back wall a long window onto falls of lava. Stan's corner at the front left of the floor. On the columns and the ceiling, the PA speakers and the alarm beacons as @Image 9.
Props and their state — THE TERMINAL as @Image 8 on every desk: it reads SOUL INTAKE 024 at the start and drops to SOUL INTAKE 000 in cut 2, and stays at 000 to the end. The alarm beacons dim at the start, lit and turning red from cut 1 to the end. Gary's desk: his terminal, neat stacks, a pen pot. No real skulls anywhere.

## COLOUR KEY
The office's own warm mauves, browns and brick reds; a cream tone from the fluorescent ceiling panels; the orange-red lava glow from the back window. From cut 1, the beacons' light: a flat red tone sweeping over the floor and faces in slow pulses, drawn as a flat shape, never a blur. The terminals' cool green-white glow on the faces nearest them. Gary's plum argyle, Chaz's pink and black, Ron's orange and navy, Piper's peach and white, Karen's black and blonde, Stan's olive green and white shirt stand out against the browns. Bright and lively even under the red.
Influences, each with its purpose — Paperman: the floor's composition, desks in a grid, the floor from its front, the hero square-on at his desk. Fantastic Mr. Fox: the deadpan two-handers and reaction cuts. Family Guy and The Office (UK): cut away right after the joke. Character animation: Gary as Inside Job and Smiling Friends, fussy and quick to bristle; Chaz as Helluva Boss and Smiling Friends, loose; Stan as BoJack Horseman and Archer, minimal; Ron as Hotel Transylvania's big warm movement (movement only, not its 3D look); Karen as Archer and Inside Job, sharp. Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts, the floor square-on from its front with the horizon line at desk height; painted backgrounds held still; character animation on twos, snappy poses, clean holds; the beacons' red sweep the only constant movement. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
GARY: Precise, plummy upper-class English (Received Pronunciation). A thin, nasal tenor with precise diction, every consonant pronounced; pedantic and quick to bristle, his voice climbing when offended.
CHAZ: Laid-back Southern California American. A young man in his twenties with a light, loose tenor and a slacker's drawl, a giggle always close; says "dude" and "brother" as punctuation. Fast when excited, lazy otherwise.
ANNOUNCER: Smooth, neutral mid-Atlantic broadcast English. A calm, cheerful, hollow corporate voice from the ceiling's PA speakers: small, slightly echoing down the floor, perfectly polite about terrible news.
Only Gary, Chaz and the Announcer speak words. Stan says nothing. Everyone else makes no clear words.

## AUDIO DESIGN
The floor at work: keyboards, the soul-processing machines humming, distant phones. Then a two-tone alarm whooping from the beacons; the terminals' count ticking down with soft beeps to a dull flat tone at zero. The machines wind down to silence during the announcement. A PA chime before each announcement line; the Announcer's voice small and echoing from the ceiling. A brief true pause between the two announcement lines: only the alarm, quieter, and one far-off phone. Gary and Chaz close and clear. No music.

## OPENING LAYOUT
The floor square-on from its front as @Image 7, the frame with size: rows of cubicles running back to the lava window, clerks at work, the beacons on the columns dim; Stan small at his corner at the front left, typing; the mezzanine office at the upper left.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the alarm
[TIME] 0.0–3.5 s
[LAYOUT] the opening layout; the whole floor; background held.
[STAGING] clerks at their desks in rows; Stan small at the front left.
[ACTING] Everyone typing. At 1.2 s the beacons light and start turning: red sweeps across the floor; heads pop up from the cubicles one after another down the rows.
[SFX] keyboards; the alarm begins at 1.2 s.
[STATE OUT] the whole floor looking up, red light sweeping.
### CUT 2 — the zeroes
[TIME] 3.5–6.0 s
[LAYOUT] a terminal screen as @Image 8 fills the frame, square-on.
[ACTING] The number under SOUL INTAKE rolls down from 024 through the teens and single figures to 000 and stops there; the zeroes give one dull flash.
[SFX] soft beeps for each step, a flat tone at zero.
[STATE OUT] SOUL INTAKE 000.
### CUT 3 — Gary
[TIME] 6.0–9.0 s
[LAYOUT] Gary at his desk from the chest up, three-quarter, his terminal at the left edge showing 000; the cubicle partition behind him; red light pulsing across him; background held.
[STAGING] Gary facing his screen.
[ACTING] He leans in, pushes his glasses up his nose with one finger, stares, appalled.
[DIALOGUE] / V.O. GARY (about 6.6 to 8.6 s): "That's statistically impossible." — precise, offended.
[STATE OUT] Gary staring at the screen.
### CUT 4 — Chaz
[TIME] 9.0–11.0 s
[LAYOUT] Chaz's head and arms over the top of the partition from the next cubicle, filling the right half; background held.
[STAGING] Chaz looking down-left at Gary, out of the layout.
[ACTING] He props his chin on his folded arms and grins.
[DIALOGUE] / V.O. CHAZ (about 9.3 to 10.4 s): "Your girlfriend?" — lazy, delighted.
[STATE OUT] Chaz grinning.
### CUT 5 — Gary bristles
[TIME] 11.0–13.5 s
[LAYOUT] as cut 3.
[STAGING] Gary turning his head toward Chaz, out of the layout at the right.
[ACTING] Gary's eyes narrow; one stiff turn of the head; he does not move anything else.
[DIALOGUE] / V.O. GARY (about 11.3 to 13.0 s): "The mortality rate, Chaz." — clipped, his voice climbing on "Chaz".
[STATE OUT] Gary glaring. Cut away right on the line.
### CUT 6 — the speaker
[TIME] 13.5–15.0 s
[LAYOUT] a PA speaker and a turning beacon on the top of a horn-emblem column as @Image 9, seen from below, filling the frame; the ceiling panels behind; background held.
[ACTING] The beacon turns; the speaker grille gives one small pulse with the chime.
[SFX] the PA chime.
[STATE OUT] the speaker waiting.
### CUT 7 — the announcement
[TIME] 15.0–22.5 s
[LAYOUT] the floor square-on from its front as the opening layout, a little lower, at desk height; background held.
[STAGING] everyone standing or half-risen at their desks, faces turned up toward the speakers: Ron in the middle rows, Piper beside him, Gary and Chaz at their cubicles, clerks in the rows, Karen in the doorway of the glass office on the mezzanine with her phone at her ear. Stan small at his corner at the front left, the only one not looking up: his eyes on his own terminal.
[ACTING] Nobody moves; the red light sweeps over the frozen floor; a clerk's pen drops; Ron's tail droops.
[DIALOGUE] / V.O. ANNOUNCER (about 15.4 to 22.0 s), from the ceiling: "Due to an unprecedented decline in human fatalities, soul-processing operations have been temporarily suspended." — calm, cheerful, hollow.
[SFX] the machines winding down to silence under the voice; a pen on the floor.
[STATE OUT] the floor frozen, looking up.
### CUT 8 — the pause
[TIME] 22.5–24.5 s
[LAYOUT] Ron, Piper and Karen in a row of three faces, each looking up, square-on; background held.
[ACTING] A held pause: no one moves; one slow blink, Ron, then Piper; Karen's phone still at her ear.
[DIALOGUE] (silence)
[SFX] only the alarm, quieter, and a phone far off.
[STATE OUT] three blank faces.
### CUT 9 — the apology
[TIME] 24.5–29.0 s
[LAYOUT] Stan square-on at his desk, centred and symmetrical, from the chest up; his terminal at the right showing SOUL INTAKE 000; the partition and the floor behind him in red light; background held.
[STAGING] Stan alone, facing out but looking at his screen, never at the viewer.
[ACTING] He looks at the 000; then his eyes alone roll slowly up toward the ceiling speaker and stay there, flat.
[DIALOGUE] / V.O. ANNOUNCER (about 25.0 to 28.6 s), from the ceiling: "We sincerely apologize for the continued survival of humanity." — just as polite.
[SFX] the PA chime before the line; silence of the machines.
[STATE OUT] Stan looking up, deadpan. Cut away right on the line.
### CUT 10 — the fuse
[TIME] 29.0–30.0 s
[LAYOUT] Chaz and Ron side by side at the cubicle row, from the waist up; background held.
[ACTING] They turn slowly to each other; a grin spreads across both faces at once.
[DIALOGUE] (none)
[STATE OUT] Chaz and Ron grinning at each other.

## PERFORMANCE ARC
The floor: busy → stopped dead → frozen under the speakers. Gary: appalled → offended. Chaz: idle → amused → scheming with Ron. Stan: working → looking at the zero → looking up at the speaker, unmoved.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The terminal's count and the floor from its front are repeated compositions: here 024 drops to 000; in Act VI the same frame reads 001.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; holds dead still. Mouths move only on their own lines, in sync; the Announcer has no face. Hands with four fingers and a thumb, as on the sheets; Stan's nails short and plain. Horns, ears, tails and hair keep their drawn shapes. No morphing between drawings, no motion blur; the beacons' red light is a flat shape.

## AUDIO LOCKS
Five lines in order, each said a single time, word for word: GARY "That's statistically impossible." · CHAZ "Your girlfriend?" · GARY "The mortality rate, Chaz." · ANNOUNCER "Due to an unprecedented decline in human fatalities, soul-processing operations have been temporarily suspended." · ANNOUNCER "We sincerely apologize for the continued survival of humanity." A true pause between the two announcement lines. Only Gary, Chaz and the Announcer speak words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model, each once per layout · the floor as @Image 7 · the terminal as @Image 8, 024 then 000 · the speakers and beacons as @Image 9 · Stan's corner at the front left of the floor
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any line other than the five · a character drawn twice in one layout · Chaz with headphones on his head, a single-X hoodie or a tail · Ron with an animal muzzle or an arrow tail · Gary bald or goat-faced · Piper with short hair or striped stockings · Karen with long hair or no horns · Stan with long black nails · a green-skinned clerk · a real skull · writing other than SOUL INTAKE and its count · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and every character on model  2. The five lines word for word, in order, each once, in sync, with the pause  3. The terminal's 024 to 000 and the beacons' red  4. Stan unmoved under the apology  5. The floor as @Image 7

## FINAL STATE
The silly, stunned stillness of an office that has just been told there is no work, and a grin that says the party is about to start.
```

## Take log

- Package written 1 December 2026.
- **CapCut take 1 (1 December):** `out/takes/K03_capcut_take1.mp4`, 1280×720, 24 fps, 30.04 s.
  - Dialogue: the five lines word for word, in order, each once (Whisper small): Gary 6.7–8.3 s, Chaz 9.3–10.0 s, Gary
    11.1–12.9 s, the Announcer 15.4–21.6 s, a real pause, the Announcer 26.4–29.9 s (the apology runs on over the last
    cut, Chaz and Ron, from 28.1 s). No other words.
  - Cuts: 0–3.3 the alarm on the floor (the beacons drawn as a big translucent red beam sweeping the ceiling) · 3.3–5.5
    the terminal · 5.5–8.8 Gary · 8.8–10.5 Chaz over the partition · 10.5–13.1 Gary and Chaz · 13.1–14.9 the PA horn on
    a column · 14.9–21.8 the floor during the announcement · 21.8–24.75 Ron, Piper and Karen looking up · 24.75–28.1
    Stan at his desk, 000 on his screen, his eyes rolling up (the horned skull mug, as designed) · 28.1–30.0 Chaz and
    Ron.
  - On model: Gary, Chaz (headphones round his neck), Ron, Piper, Karen in the close cuts; Stan in his own cut.
  - Wrong: (1) **Karen twice** in the announcement wide (14.9–21.8 s): one beside Piper, one at the right on her phone.
    (2) **The figure at Stan's corner** in both wides (0–3.3 and 14.9–21.8 s) mixes Stan and Gary: green skin and
    Stan's shirt and tie, but Gary's round glasses and a teal horn tip, and a black devil's tail on the floor.
    (3) The counter garbled and counting up between 024 and 000 (025, 028, 051, 094...).
  - Free fixes here: the counter redrawn in code, 024 held, down on twos to 001, 000 from the model's own flash
    (`tools/fix_counter.py`, checked at 2× frame by frame); watermark out (`--grow 2`; at 3× a smudge where it crossed
    ceiling lines); the cel pass `--full --no-grade`, original colours (L −0.9, a −0.1, b +0.2 against the take), twos
    checked. `out/takes/K03_cel.mp4`; last frame `out/frames/K03_last_frame.png`.
  - Not fixed: the double Karen and the mixed figure at Stan's corner; the author's choice asked.
- **The wides redrawn (2 December):** the author: "Redraw both wides: 31.5". For each wide one frame fixed by an image
  edit (GPT Image 2.6, high, 2k; 2 credits each): frame 0 of the alarm wide (Stan without glasses, horns dark to the
  tips, the tail gone) and frame 357 of the announcement wide (the same, and the Karen beside Piper removed; the Karen on
  her phone in the aisle kept). Checked against the originals: everything else in place; colour matched back to the
  take (L −1.1 and −0.7 after). Saved as `out/frames/K03_wide1_first.png` and `K03_wide2_first.png`. Then MAGI-2 in
  first-frame mode from each: the alarm 4 s (10 credits, job `b69b38e5-5877-443a-a1b7-8865426358e1`), the announcement
  7 s (17.5 credits, job `2502da14-a983-4c3a-afba-39feeccc7aa6`). Balance before 890.34.
  **Result:** both edits and both runs held; 31.5 credits charged in all (balance 890.34 → 858.84). The alarm wide
  (`out/takes/K03_magi_wide1.mp4`): Stan on model the whole way (no glasses, no tail, dark horns), the red pulse a flat
  wash over the floor, heads popping up down the rows. The announcement wide (`out/takes/K03_magi_wide2.mp4`): one
  Karen (she lowers her phone), Chaz's jaw hanging, Ron's tail drooping, Piper looking up, Stan typing with his eyes
  on his screen and on model throughout (checked at five moments). Laid into the take at 0–78 and 357–522 under the
  take's own sound (`tools/K03_splice.json`), then the cel pass: `out/takes/K03_cel.mp4`, 721 frames, twos checked,
  the take's own cuts within L −0.9 of the CapCut take (the wides redder only by the alarm's red wash). Whisper on the
  result: the five lines word for word.
- **The Announcer over the PA (2 December):** the author: "Make the announcer voice seem like it's from a broadcast".
  Free, on the two lines only (15.35–21.75 and 26.30–30.04 s; `tools/pa_voice.py`): a small horn speaker's band
  (380 Hz–3.6 kHz, an upper-mid lift), a little speaker drive, the line again from speakers further down the floor
  (echoes at 95, 190 and 310 ms, alternating sides) and the floor's reverb, whose tail carries on into the pause; level
  matched, 60 ms crossfades. Measured on line 1: energy below 300 Hz 21% → 0%, inside the PA band 78% → 99%. Whisper
  still hears every word. `out/takes/K03_cel.mp4` (the version before is `K03_cel_before-pa.mp4`); running cut
  `out/cuts/D-WORD_intro_takes1-3_v3.mp4` (120.1 s, -16.1 LUFS, peak -1.3 dBFS).
