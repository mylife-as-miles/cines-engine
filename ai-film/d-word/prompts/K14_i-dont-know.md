# D-Word · Take 14 · "I don't know" · 30 s — the last take

The end of Act VI, film time 5:50–6:20 (`design/TAKES.md` gives 25 s; written at 30 s like takes 1–13). After take 13:
the office back to normal, Stan back at work at his corner, having noticed that he is relieved. He asks Karen one
question. Made by the author in CapCut. Written with the 2D AUTEUR template. Made at the same time as take 13; it does
not need take 13's last frame.

**Dialogue, each said once, all the author's, word for word** (the treatment; `design/VOICE_BIBLE.md` L58–L62):

> STAN: "Karen?" — L58
> KAREN: "Hmm?" — L59
> STAN: "Has anyone ever retired from here?" — L60
> KAREN (keeps typing): "Why would anyone do that?" — L61
> STAN (after a moment): "I don't know." — L62

The treatment (Act VI): "He looks across the room. STAN: Karen? KAREN: Hmm? STAN: Has anyone ever retired from here?
Karen keeps typing. KAREN: Why would anyone do that? Stan thinks for a moment. STAN: I don't know. Karen continues
working. Stan turns back to his monitor. Chaz and Ron are laughing about something in the background. Stan continues
typing. The camera stays with him a little longer than usual. Nothing has changed externally. But something has changed
internally. Cut to black. THE D-WORD / Employee of Eternity." The author's scene table: the final conversation with
Karen leads with Arcane. The cut to black and the title are laid in, in the edit (`design/TAKES.md`).

Choices of mine, for the author to overrule:
- **Across the room, as the treatment has it:** Stan at his corner, Karen at her desk in her own glass office
  (`E05`, the departmental supervisor's office the author kept for her), its door open, the busy floor between them.
  They talk across the room; she never looks up.
- **Stan's corner** as the film has drawn it (`E08`, take 11's last frame: the whole desk, the folders, the skull),
  with take 13's additions described: the black desk phone at the right of the keyboard and the badge face down beside
  the keyboard. His monitor is where we look from, so "Stan turns back to his monitor" is him turning back to face us
  with his eyes lowered to the screen.
- **Chaz and Ron in the background** of the last cut, small, through the glass behind him at a cubicle on the floor,
  laughing at something on Chaz's phone; they never look at Stan.
- **The last cut holds about six seconds** (24–30 s), the "little longer than usual"; the take ends on the hold, and the
  black and the title come in the edit.

## References, in this order (6)

1. `refs/C01_stan_sheet.png` — STAN
2. `refs/C05_karen_sheet.png` — KAREN
3. `refs/C03_chaz_sheet.png` — CHAZ
4. `refs/C02_ron_sheet.png` — RON
5. `refs/E08_stans-corner-wide.png` — Stan's corner as the film has drawn it (take 11's last frame, watermark out)
6. `refs/E05_karens-office.png` — Karen's glass office

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`). In the edit: the cut to black and the title (`X01_title-art`).

**What CapCut got wrong before, named in the prompt:** characters drawn twice (Karen in take 3), off-model Karen and
Chaz and Ron (take 2's first run), a Stan–Gary mix (glasses, teal horn tips, a tail), long dark pointed nails on Stan
(takes 2 and 7), fangs on Stan (take 6), a look out at the viewer (take 6), green-skinned clerks (takes 1, 3, 4, 9), soft
focus in the foreground (take 6). Each is in the negatives.

**Filter risk:** none expected.

## The film's references for this take (the author's)

- **Primary reference for the final conversation with Karen:** Arcane (the author's scene table): one absorbed in work,
  the other quietly asks; the micro-expression before the answer; the frontal hold.
- **Concealed depression:** Perfect Blue: Stan in front, not joining in, while the fun carries on behind him.
- **Writing and tone:** BoJack Horseman (S4 E6 especially), About Schmidt, Ikiru, The Apartment: nothing has changed
  externally, something has changed internally; no speech about it.
- **Movement:** Karen — Archer + Inside Job; Stan — BoJack Horseman + Archer: minimal.
- **The author's visual rules here:** Stan isolated by composition; keep the colours bright; nobody looks out at the
  viewer; "From Act IV on, hold on Stan two or three seconds after everyone has moved on" — here longer.
- **The look to match:** takes 1–13 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1–2 "Karen?" | Totoro 216, 217 (the same frame with one change, the head coming up); Arcane S1E4 48 (one at work, one who asks) | — |
| 3, 5, 7 Karen keeps typing | Across the Spider-Verse 104 (at her desk square-on, answering without stopping work); Arcane S2E2 78 (the one absorbed in work never looks up) | [all results: a woman typing at her office desk, not looking up](https://framethrower.ai/animation?q=a%20woman%20typing%20at%20her%20desk%20in%20a%20glass%20office%2C%20not%20looking%20up%2C%20answering%20someone%20off%20screen) |
| 4, 6 The question, "I don't know" | Arcane S1E6 75 (eyes lowered, lips just parted, about to answer); Fantastic Mr. Fox 169 (the desk square-on, the man centred) | — |
| 8 The last hold | Arcane S1E7 52 (the frontal hold the camera stays on); Arcane S1E4 55 (Stan in front, the others behind); Perfect Blue 71 (not joining in while the fun carries on behind); Totoro 97 | Erased ep 3: alone at a desk ([view](https://framethrower.ai/animation/erased-2016?clip=0254)) |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 14 · I DON'T KNOW · STAN'S CORNER AND KAREN'S OFFICE
References: @Image 1 — model sheet: STAN · @Image 2 — model sheet: KAREN · @Image 3 — model sheet: CHAZ · @Image 4 — model sheet: RON · @Image 5 — background: Stan's corner exactly as the film has drawn it (the whole desk, lava lamp, mug, keyboard, nameplate, folders, skull, chair, the glass wall and the floor behind) · @Image 6 — background design: Karen's glass office (her desk, her monitor, the glass wall onto the floor)
Reference mode · 30 s · 8 cuts · 16:9 · 2D cel animation, adult comedy · spoken English: two voices, five lines · no music

## SCENE INTENT
The office is back to normal, busy and bright. Stan stops typing and asks Karen, across the room, whether anyone has ever retired from here. Karen never stops typing and never looks up: why would anyone do that? Stan thinks, and says he doesn't know. She works on; he turns back to his screen and types; behind him Chaz and Ron laugh at something. Nothing has changed outside him; something has changed inside, and the last shot stays with him a little longer than usual. Quiet, dry, bright; nothing is explained.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Every character on model in every drawing, with their sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard, plain teeth with no fangs; white shirt with rolled sleeves, loose dark-red tie, black belt, grey-brown trousers, black shoes; olive-green hands with four fingers and a thumb and short, plain, rounded olive-green nails; no glasses, no tail, no lanyard. KAREN on model as @Image 2: slim, a sleek blonde chin-length bob, short black curved horns, pointed ears, gold earrings, a beauty mark under one eye, heavy-lidded eyes with dark liner, dark plum lipstick; a fitted black trouser suit over a white blouse, pink pointed pumps; a thin black devil's tail with an arrow tip. CHAZ on model as @Image 3, small in the background: pale pink skin, wild reddish-brown hair, short cream horns, blue headphones round his neck, black hoodie; no tail. RON on model as @Image 4, small in the background: huge, orange skin, a man's face with a grey goatee, cream ram horns, navy polo, a brown fluffy tail. Each character appears once in a layout, never twice. Background clerks only small and far off, none of them green-skinned. No sheet backdrops, no names or captions.
Costume override — none: everyone wears exactly what their sheet shows.
Background continuity — Stan's corner exactly as @Image 5: the whole desk square-on, the red-orange lava lamp on its silver base at the left, the plain cream mug, the black keyboard, the brass STAN / MANAGER nameplate on the front of the desk, the stack of manila folders at the right, the pale skull at the right end, the worn dark-brown high-backed chair; behind him the glass wall with its dark mullions and, through it, the floor busy again: clerks at their desks, the terminals lit, the long window of lava falls. Karen's glass office as @Image 6: her desk with its monitor, desk phone, brass lamp and in-trays; the glass wall and the open glass door onto the floor behind her.
Props and their state — at Stan's corner: a plain black desk phone with a coiled cord at the right of his keyboard, in front of the folders; his badge lying face down beside the keyboard. Karen's monitor and keyboard. Chaz's phone in Chaz's hand in cut 8. No phone in Stan's hand, no trophy, no second skull.

## COLOUR KEY
The office's own warm mauves, browns and brick reds; the cream ceiling tone; the lava window's orange-red glow; Karen's brass lamp warm on her desk. Everyone's own bright colours. Bright and warm throughout, never desaturated; the floor as lively as on the first morning.
Influences, each with its purpose — Arcane: the final conversation: one absorbed in work, the other quietly asking; the small expression before the answer; the frontal hold. Perfect Blue: Stan in front not joining in while the fun carries on behind him. BoJack Horseman and Archer: Stan's minimal acting; Archer and Inside Job: Karen's sharp, busy economy. Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts; Stan's corner square-on exactly as @Image 5, horizon line at desk height; Karen square-on at her desk as @Image 6; the two never in one layout; painted backgrounds held still, sharp all the way back; character animation on twos, clean holds; Karen never stops typing; Stan's movements small; the last cut a long, still hold. No camera moves, no depth of field, no lens effects.

## VOICE DNA (immutable)
STAN: Flat, dry London English, unglamorous, the vowels of a man who stopped caring how he sounds. A man who sounds about forty, with a low, dry, flat baritone; unhurried, deadpan. Here quiet and plain, a real question with no joke in it. Tired, not sad: the sadness is never in the voice.
KAREN: Fast New York American. A woman in her forties with a brisk, clipped alto; impatient, efficient, dry. She talks while doing something else and never finishes a pause for anyone.
Only these two speak, only these five lines. Chaz and Ron's laughter and the floor's talk have no clear words.

## AUDIO DESIGN
The busy floor: keyboards, distant phones, the soul-processing machines humming, the terminals' soft beeps. Stan's typing stopping and starting again. Karen's typing never stopping, fast, under all her lines. In the last cut, Chaz and Ron's laughter from across the floor, the floor's hum, Stan's steady typing. No music.

## OPENING LAYOUT
Stan's corner exactly as @Image 5: Stan in his chair typing, the desk phone at the right of the keyboard, the badge face down beside it, the floor busy behind the glass.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — he stops
[TIME] 0.0–4.0 s
[LAYOUT] the opening layout; Stan's corner square-on as @Image 5; background held.
[ACTING] Stan typing at his steady pace, eyes lowered to his screen. Then he stops. A beat. He looks off to the left, across the room, toward Karen's office.
[SFX] the floor's hum; typing, then nothing from him.
[STATE OUT] Stan looking off to the left.
### CUT 2 — "Karen?"
[TIME] 4.0–6.5 s
[LAYOUT] Stan from the chest up at his corner, square-on, the busy floor behind the glass; background held.
[ACTING] Looking off to the left across the room, not at the viewer.
[DIALOGUE] STAN (about 4.5 to 5.0 s), plain: "Karen?"
[SFX] the floor's hum.
[STATE OUT] Stan looking off left, waiting.
### CUT 3 — "Hmm?"
[TIME] 6.5–9.5 s
[LAYOUT] Karen from the chest up at her desk in her glass office as @Image 6, square-on, her monitor at the right edge, the open glass door and the floor behind her; background held.
[ACTING] Karen typing fast, eyes on her monitor. She does not look up.
[DIALOGUE] KAREN (about 6.9 to 7.3 s), still typing: "Hmm?"
[SFX] her fast typing.
[STATE OUT] Karen typing.
### CUT 4 — the question
[TIME] 9.5–13.0 s
[LAYOUT] as cut 2.
[ACTING] Stan, still looking across the room, asks it simply.
[DIALOGUE] STAN (about 9.8 to 12.2 s), quiet and plain: "Has anyone ever retired from here?"
[SFX] the floor's hum.
[STATE OUT] Stan waiting for the answer.
### CUT 5 — "Why would anyone do that?"
[TIME] 13.0–17.0 s
[LAYOUT] as cut 3.
[ACTING] Karen keeps typing; a beat; she answers without looking up or slowing down, as if he had asked something odd.
[DIALOGUE] KAREN (about 14.2 to 15.6 s), flat, still typing: "Why would anyone do that?"
[SFX] her fast typing, never stopping.
[STATE OUT] Karen typing.
### CUT 6 — "I don't know."
[TIME] 17.0–22.0 s
[LAYOUT] Stan's face close, square-on, the floor soft behind the glass; background held.
[ACTING] Stan thinks for a moment: his eyes lower, his lips just part, nothing else moves. Then, quietly, he answers.
[DIALOGUE] STAN (about 20.0 to 21.0 s), quietly: "I don't know."
[SFX] the floor's hum.
[STATE OUT] Stan's eyes lowered.
### CUT 7 — she works on
[TIME] 22.0–24.5 s
[LAYOUT] as cut 3.
[ACTING] Karen typing on, eyes on her monitor, as if nothing was said.
[SFX] her typing.
[STATE OUT] Karen typing.
### CUT 8 — a little longer than usual
[TIME] 24.5–30.0 s
[LAYOUT] as cut 1, Stan's corner square-on as @Image 5; through the glass behind him, small on the busy floor at the right, Chaz and Ron at a cubicle; background held.
[ACTING] Stan turns back to his screen, eyes lowered, and types, steady. Behind him, small and far off through the glass, Chaz and Ron laugh at something on Chaz's phone, Ron doubled over; they never look at Stan. Stan keeps typing. The layout stays on him, still, a little longer than usual; his face does not change.
[SFX] Chaz and Ron's laughter from across the floor; Stan's steady typing; the floor's hum.
[STATE OUT] Stan typing at his corner, alone in the busy office.

## PERFORMANCE ARC
Stan: back at work → stops → a real question, asked plainly → an answer that is no answer → he thinks → "I don't know." → back to work, and the shot stays with him. Karen: never stops typing, never looks up. Chaz and Ron: laughing in their own world.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Nothing has changed outside him: the same office, the same work, the same laughter he is not part of. Something has changed inside, and the only sign is a question nobody else would ask.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; Karen's hands typing in every drawing of her cuts; Stan's movements small; long clean holds. Mouths move only on their own lines, in sync. Hands with four fingers and a thumb, as on the sheets; Stan's nails short, plain and olive green; Stan's teeth plain, no fangs. Horns, ears, tails and hair keep their drawn shapes. Props keep their shapes and colours in every cut. No writing except the nameplate. No morphing between drawings, no motion blur.

## AUDIO LOCKS
Five lines, each said a single time, word for word, in this order: STAN "Karen?" · KAREN "Hmm?" · STAN "Has anyone ever retired from here?" · KAREN "Why would anyone do that?" · STAN "I don't know." Only these lines are spoken; Chaz and Ron's laughter and the floor's talk have no clear words. No music.

## CONTINUITY LOCKS
[POSITIVE] every character on model, each once per layout · Stan's corner exactly as @Image 5 · Karen's office as @Image 6 · Karen typing in every one of her cuts and never looking up · the desk phone and the face-down badge on Stan's desk · Chaz and Ron small and far off in the last cut · bright colours all the way through
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · depth of field or a soft foreground · a camera move · a look out at the viewer · any line other than the five · Stan and Karen in the same layout · Karen looking up at Stan · a character drawn twice · Stan with glasses, teal horn tips, a tail, a lanyard, fangs, or long, dark or pointed nails · Karen with long hair or no horns · Chaz with headphones on his head or a tail · Ron with an animal muzzle · a green-skinned clerk · a second skull · tears · writing other than the nameplate · props that change between cuts · a fade to black or a title in the take · desaturated or gloomy colour · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and every character on model  2. The five lines word for word, in order, each in sync  3. Karen never stops typing and never looks up  4. "I don't know" after a real pause, small; the last hold long and still  5. Stan's corner exactly as @Image 5 with Chaz and Ron laughing behind him

## FINAL STATE
Stan typing at his corner in the busy, bright office, Chaz and Ron laughing behind him; nothing has changed outside him, something has inside. (The cut to black and the title come in the edit.)
```

## Take log

- Package written 2 December 2026, at the same time as take 13's. Waiting for the author's CapCut take.
