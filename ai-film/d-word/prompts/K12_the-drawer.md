# D-Word · Take 12 · "The drawer" · 30 s

The rest of Act V, film time 4:55–5:20 (`design/TAKES.md` gives 25 s; written at 30 s like takes 1–11). Straight on
from take 11's last frame: Stan alone at his corner, typing the report nobody asked for, the folders stacked at the right
of his keyboard. He stops. Made by the author in CapCut. Written with the 2D AUTEUR template.

**Dialogue:** none. The treatment: "No monologue. No breakdown. No crying." (`design/TAKES.md`: "No words.")

The treatment (Act V): "They move on. Stan continues typing. Then he stops. He looks at the document. It doesn't need to
be completed. Nobody asked for it. Nobody will read it. He slowly closes the window. The desktop displays his Employee of
Eternity photograph. He opens his drawer. All the awards are there. Thousands of years of recognition; thousands of years
of being exceptionally good at something he doesn't even like. He takes one out. Looks at it. Puts it back. No monologue.
No breakdown. No crying. He looks at his identification badge. STAN — EMPLOYEE OF ETERNITY. For the first time, the
title doesn't feel like an achievement." The author's scene table: the trophy drawer realisation leads with Arcane;
concealed depression with Perfect Blue (takes 9–12). The bible: "Repeat compositions from the beginning with a changed
meaning: the drawer, the badge, the terminal, the clock."

Choices of mine, for the author to overrule:
- **The corner as take 11 left it** (`E08`, take 11's last frame: the whole desk, the folders stacked at the right of the
  keyboard, the skull kept); the monitor only in inserts from his eyeline, as in takes 10 and 11.
- **The report window as take 11 drew it** (the terminal's blue window with the red "Inactivity Report" bar, "Stan" in
  its first field); closing it shows the desktop from the terminal sheet (`P06`): the Employee of Eternity wallpaper
  with his own photograph, the same flat face.
- **The drawer as take 2 drew it** (`E09`, take 2's drawer insert: the dark wooden drawer packed with gold horned-skull
  trophies): in take 2 the new award went in with everyone laughing; now he takes one out alone. The trophies and their
  plaques follow `P07`.
- **The badge** lies in the drawer on top of the trophies (the bible's "Stan's badge"; his sheet has no lanyard, so he
  does not wear it). It is `P07`'s badge: his photo, STAN, EMPLOYEE OF ETERNITY. He picks it up and looks at it; the
  take ends on him holding it, its back to us.
- **No music** in the take, as in all the others; any score is for the edit.

## References, in this order (5)

1. `refs/C01_stan_sheet.png` — STAN
2. `refs/E08_stans-corner-wide.png` — Stan's corner as take 11 left it (take 11's last frame, watermark out)
3. `refs/P06_soul-intake-terminal.png` — the terminal: the Employee of Eternity desktop with his photograph (only this
   screen and the report window)
4. `refs/P07_employee-of-eternity.png` — the award, the drawer of awards and Stan's badge
5. `refs/E09_stans-drawer.png` — the drawer of awards as take 2 drew it

**Settings:** CapCut · 16:9 · 30 s · sound on. Afterwards, free: watermark out, the cel pass on strict twos in the
take's own colours (`cel_look.py --full --no-grade`); garbled writing on the screen, the plaques or the badge laid back
in from `P06` and `P07` if needed.

**What CapCut got wrong before, named in the prompt:** long dark pointed nails on Stan (takes 2 and 7: take 2's own
drawer insert has them, so the prompt insists on short plain nails), a Stan–Gary mix (glasses, teal horn tips, a tail),
green-skinned clerks (takes 1, 3, 4, 9), props that change between cuts (take 5's phone), writing that was not designed
(take 5's signs; take 2's plaques came out mirrored). Each is in the negatives.

**Filter risk:** none expected.

## The film's references for this take (the author's)

- **Primary reference for the trophy drawer realisation:** Arcane (the author's scene table): the restraint of the face,
  the hands doing the acting.
- **Concealed depression:** Perfect Blue (takes 9–12): the private face; nobody sees.
- **Writing and tone:** BoJack Horseman (S4 E6 especially) for what is under the joke; About Schmidt and Ikiru for the
  man and his life's work; nothing is said.
- **Movement:** Stan — BoJack Horseman + Archer: minimal, restrained; the smallest gestures carry it.
- **The author's visual rules here:** keep the colours bright; repeat compositions from the beginning with a changed
  meaning (the drawer, the badge); no tears; nobody looks out at the viewer.
- **The look to match:** takes 1–11 as delivered. Not attached (image references only).

## Inspiration for each cut (study only, never attached)

| Cut | StillsLab | FrameThrower (animation library) |
| --- | --- | --- |
| 1–3 He stops | Arcane S1E6 60 (the stillness of someone who has run out of work); Arcane S1E7 54 (the face lowered and held) | Erased ep 3: alone at a desk among empty desks ([view](https://framethrower.ai/animation/erased-2016?clip=0254)) |
| 4–5 The desktop photo | Perfect Blue 52 (the private face over the public picture) | — |
| 6–7 The drawer, the award | Arcane S1E8 80 (two hands turning a small medallion, the face out of frame) | Attack on Titan: No Regrets ep 2: looking down into a drawer ([view](https://framethrower.ai/animation/attack-on-titan-no-regrets-2014?clip=0126)); Blue Orchestra S2 ep 6: a figure before a wall of trophies ([view](https://framethrower.ai/animation/blue-orchestra-season-2-2025?clip=0449)); [all results](https://framethrower.ai/animation?q=a%20character%20opening%20a%20desk%20drawer%20full%20of%20old%20trophies%20and%20awards%2C%20looking%20down%20at%20them%20quietly) |
| 8–9 The badge | Arcane S1E7 52 (the frontal hold, the mouth flat, the eyes from under heavy brows); Your Name 353 (a tired man alone at work, no tears) | — |

## The prompt

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — TAKE 12 · THE DRAWER · STAN'S CORNER
References: @Image 1 — model sheet: STAN · @Image 2 — background: Stan's corner exactly as the film has drawn it (the whole desk, lava lamp, mug, keyboard, nameplate, the folders stacked at the right of the keyboard, the skull, the chair, the glass wall and the emptied floor behind) · @Image 3 — prop sheet: the soul-intake terminal (only its Employee of Eternity desktop with his photograph, and the report window) · @Image 4 — prop sheet: EMPLOYEE OF ETERNITY (the award, the drawer of awards, Stan's badge) · @Image 5 — insert: the drawer of awards exactly as the film has drawn it
Reference mode · 30 s · 9 cuts · 16:9 · 2D cel animation, adult comedy · no dialogue · no music

## SCENE INTENT
Stan stops typing the report nobody asked for. Nobody will read it. He closes it, and behind it his desktop shows his own Employee of Eternity photograph, the same flat face. He opens the drawer: it is packed with the same award, thousands of years of them. He takes one out, looks at it, puts it back. On top of them lies his badge: STAN, EMPLOYEE OF ETERNITY. He picks it up and looks at it, and for the first time the title does not feel like an achievement. No words, no breakdown, no tears; the colours stay bright and nobody sees.

## GLOBAL LOCKS
Style — 2D cel animation exactly in the style of the references: clean dark-brown line of even weight, flat fill with one soft cel-shade tone, painted backgrounds in warm mauves, browns and reds. Stan on model in every drawing, with his sheet proportions. 2D cel animation only: not 3D, not CG, not photoreal, not anime.
Character model — STAN on model as @Image 1: tall and thin, olive-green skin, messy brown hair, dark curved horns dark all the way to the tips, pointed ears with red-pink insides, heavy-lidded red-brown eyes, a small chin beard; white shirt with rolled sleeves, loose dark-red tie, black belt, grey-brown trousers, black shoes; olive-green hands with four fingers and a thumb and SHORT, PLAIN, ROUNDED NAILS the same olive green as his fingers, never dark, never pointed, never long; no glasses, no tail, no lanyard. Only Stan, once in a layout, never twice. No one else; the floor behind the glass empty. No sheet backdrops, no names or captions.
Costume override — none: he wears exactly what his sheet shows.
Background continuity — Stan's corner exactly as @Image 2: the whole desk square-on, the red-orange lava lamp on its silver base at the left, the plain cream mug, the black keyboard, the brass STAN / MANAGER nameplate on the front of the desk, the stack of manila folders at the right of the keyboard, the pale skull at the right end of the desk, the worn dark-brown high-backed chair; behind him the glass wall with its dark mullions and, through it, the emptied floor, the terminals glowing 000, the long window of lava falls. The right-hand drawer under the desk exactly as @Image 5: dark wood, a pale metal handle.
Props and their state — HIS MONITOR, seen only in inserts from his eyeline: first the report window as the last take drew it (the terminal's blue window, its red bar reading Inactivity Report, "Stan" typed in its first field, the cursor blinking); then, when it is closed, the desktop exactly as @Image 3: the Employee of Eternity wallpaper, the horned emblem and the words Employee of Eternity at the left over a lava valley, his own photograph at the right. THE AWARDS as @Image 4 and @Image 5: gold horned bull skulls on dark wooden bases, each with a gold plaque reading EMPLOYEE OF ETERNITY, hundreds of them packed into the drawer, every one the same. STAN'S BADGE as @Image 4: a worn card on a plum reel clip, his photo with the same flat face, STAN, EMPLOYEE OF ETERNITY, a barcode; it lies on top of the awards. No phone, no laptop, no cup in his hands, no second skull.

## COLOUR KEY
The corner's own warm mauves, browns and brick reds; the lava lamp's orange; the lava window's orange-red glow; the terminal's blue window with its red bar; the desktop's warm lava valley; the awards' gold against the drawer's dark wood. Bright and warm throughout, never desaturated; the gold of the awards shines.
Influences, each with its purpose — Arcane: the restraint of the face, the hands doing the acting in the inserts. Perfect Blue: the private face over the public picture; nobody sees. BoJack Horseman and Archer: Stan's minimal acting. Grammar, never imitation: everything stays in the references' 2D style.
Layout and timing — flat layouts; Stan's corner square-on exactly as @Image 2, horizon line at desk height; the inserts square-on to the screen, the drawer and the hands, the writing level and readable; painted backgrounds held still; character animation on twos, slow, with long clean holds; nothing hurried. No camera moves, no depth of field, no lens effects.

## AUDIO DESIGN
The emptied floor: the fluorescent hum, the faint hum of the 000 terminals. Typing that stops. A single mouse click; the window's soft close. The drawer sliding open; the dull clink of the awards against each other; one award lifted and set back with a small clink; the badge's reel clip. Stan's breath. No voices, no music.

## OPENING LAYOUT
Stan's corner exactly as @Image 2, as the last take left it: Stan in his chair, typing, the folders stacked at the right of the keyboard, the floor behind the glass emptied.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — he stops
[TIME] 0.0–4.0 s
[LAYOUT] the opening layout; Stan's corner square-on as @Image 2; background held.
[ACTING] Stan types at his easy pace, eyes lowered to his screen. Then he stops. His hands stay on the keys. He does not move.
[SFX] typing, then nothing.
[STATE OUT] Stan still, his hands on the keys.
### CUT 2 — the report
[TIME] 4.0–7.0 s
[LAYOUT] insert from his eyeline: his monitor square-on, the screen filling the layout, the dark bezel at the edges; background held.
[ACTING] The report window as the last take drew it: the red bar reading Inactivity Report, "Stan" in the first field, the cursor blinking after it. Nothing else happens.
[SFX] the hum only.
[STATE OUT] the report, the cursor blinking.
### CUT 3 — nobody asked
[TIME] 7.0–10.5 s
[LAYOUT] Stan's face close, square-on, his eyes lowered to the screen just below the frame, the emptied floor soft behind the glass; background held.
[ACTING] A long look at the report. It does not need doing; nobody asked for it; nobody will read it. One slow blink. He does not look at the viewer.
[SFX] the hum.
[STATE OUT] Stan looking at the screen.
### CUT 4 — the desktop
[TIME] 10.5–14.0 s
[LAYOUT] insert as cut 2.
[ACTING] The pointer drifts slowly to the window's close box and clicks. The report window closes. Behind it, the desktop exactly as @Image 3: the Employee of Eternity wallpaper over the lava valley, and his own photograph at the right, the same flat face. Held.
[SFX] one click; the window's soft close.
[STATE OUT] the desktop, his photograph.
### CUT 5 — his own face
[TIME] 14.0–16.5 s
[LAYOUT] as cut 3.
[ACTING] Stan looking at his photograph. Nothing changes in his face. Held.
[SFX] the hum.
[STATE OUT] Stan looking at his photograph.
### CUT 6 — the drawer
[TIME] 16.5–20.0 s
[LAYOUT] insert: the right-hand drawer exactly as @Image 5, the edge of the desk top above; background held.
[ACTING] His olive-green hand with short plain nails pulls the drawer open: it is packed to the brim with the same award, gold horned skulls on dark bases, every plaque reading EMPLOYEE OF ETERNITY; his badge lies on top of them.
[SFX] the drawer sliding; the awards clinking.
[STATE OUT] the drawer open, full, the badge on top.
### CUT 7 — the award
[TIME] 20.0–24.5 s
[LAYOUT] insert: his two hands square-on at chest height over the open drawer, the face out of frame; background held.
[ACTING] He lifts one award out of the drawer, turns it slowly so its plaque faces him: EMPLOYEE OF ETERNITY, exactly as @Image 4. He holds it a moment. Then he sets it back among the others.
[SFX] a small clink out; a small clink back.
[STATE OUT] the award back in the drawer.
### CUT 8 — the badge
[TIME] 24.5–27.0 s
[LAYOUT] insert: the badge in his fingers, square-on, filling the middle of the layout; background held.
[ACTING] His fingers pick the badge up off the awards and hold it level: his photo with the same flat face, STAN, EMPLOYEE OF ETERNITY, exactly as @Image 4. Held still.
[SFX] the reel clip's small rattle.
[STATE OUT] the badge in his fingers.
### CUT 9 — the title
[TIME] 27.0–30.0 s
[LAYOUT] Stan from the chest up at his corner, square-on, the emptied floor behind the glass; background held.
[ACTING] Stan holds the badge in front of his chest, its back to us, and looks down at it. No words, no tears. A long, still hold; his face does not change. Nothing else moves.
[SFX] the hum only.
[STATE OUT] Stan looking at his badge.

## PERFORMANCE ARC
Stan: comfortable typing → stops → a long look at work that does not matter → closes it → his own photograph, unmoved → the drawer, full → one award, looked at, put back → the badge → for the first time the title is not an achievement. Every change is small; nothing is played.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
The drawer repeated from the beginning with a changed meaning: in the morning the newest award went in with everyone laughing; now he takes one out alone and puts it back. The photograph on the desktop and on the badge is the same face he has now.

## ANIMATION LOCKS
On model in every drawing. Timing on twos; slow movement, long clean holds. His mouth stays closed. Hands with four fingers and a thumb, olive green, the nails short, plain, rounded and olive green in every drawing, even in the close inserts. Horns, ears and hair keep their drawn shapes. The awards, the drawer and the badge keep their shapes and colours in every cut; every award identical. Writing exactly as @Image 3 and @Image 4: Inactivity Report, "Stan", Employee of Eternity, EMPLOYEE OF ETERNITY on the plaques, STAN on the badge; never mirrored, nothing else written. No morphing between drawings, no motion blur.

## AUDIO LOCKS
No spoken words. No music.

## CONTINUITY LOCKS
[POSITIVE] Stan on model, once per layout · Stan's corner exactly as @Image 2 · the desktop exactly as @Image 3 · the awards and the badge exactly as @Image 4 · the drawer exactly as @Image 5 · Stan's nails short, plain and olive green · bright colours all the way through
[NEGATIVE] 3D, CG, photoreal or live-action rendering · lens effects · a camera move · a look out at the viewer · any spoken word · tears or crying · anyone else in the layouts · a figure behind the glass · a character drawn twice · Stan with glasses, teal horn tips, a tail, a lanyard, a badge worn on him, or long, dark or pointed nails · a green-skinned clerk · a second skull · mirrored or garbled writing · awards that differ from each other · props that change between cuts · desaturated or gloomy colour · music

## GENERATION PRIORITY ORDER
1. The 2D cel style and Stan on model, his nails short and plain in the close inserts  2. The desktop photograph, the awards' plaques and the badge readable, exactly as @Image 3 and @Image 4  3. The award taken out, looked at, put back; the badge picked up  4. No words, no tears; long still holds  5. The corner exactly as @Image 2, the drawer exactly as @Image 5

## FINAL STATE
Stan at his corner, his badge in his hand, looking at it; the title no longer feels like an achievement, and nobody has seen.
```

## Take log

- Package written 2 December 2026. Waiting for the author's CapCut take.
- **CapCut take 1 (2 December):** `out/takes/K12_capcut_take1.mp4` (the file the author sent as "Take 12"), 1280×720,
  24 fps, 30.04 s (721 frames; the sound runs to 30.08 s).
  - Sound: no words and no music, as the package asks. Whisper small and base in 12 s windows make up different words
    every time, all at low confidence: "I'm going to use the same tool." (small, 0–12 s, a mean log-probability of
    −2.0) and "I'm going to put the other one in the middle." (base, −1.7) over the typing, which is unvoiced taps
    only; "I'm going to make a salad." (base, 12–30 s, −1.8) over the drawer and the clinks; "I'm going to have to go
    to bed." (base, 24–30 s, −1.6) over near-silence. Two short sounds get a word from both sizes, and neither is
    speech: "Hmm" / "Mmm" (6–24 s) is the window's close at 12.60–12.99 s, a soft tone gliding 230 → 278 → 250 Hz
    whose second harmonic is 31 dB down and third 48 dB down (a sine, not a voice; Stan speaks at about 95–125 Hz);
    "Sigh" (small, 18–30 s) is a low puff at 29.01–29.35 s, 89 % of it under 60 Hz with no voice in it, as Stan
    shifts the badge (28.8–29.2 s): his breath, which the audio design allows. The rest: typing 0–1.7 s (taps at
    1.2–2.9 kHz; his hands move to frame 43, then hold); five soft taps over the report insert (4.0–6.25 s); the mouse
    click, two clicks at 12.23 and 12.33 s; a knock as his hand takes the handle (16.65 s); the drawer sliding
    (17.7–18.4 s) and stopping (18.45–18.57 s, −9.7 dBFS); clinks as the award comes up (20.2–20.6 s) and as it goes
    back (23.94–24.10 s, −13.5 dBFS); the reel clip (24.68–24.94 s); under it all the room's hum at 97, 121 and 238 Hz,
    about −43 dBFS. No tonal line, chord or beat anywhere. −31.9 LUFS, true peak −3.8 dBFS.
  - Cuts (64×36 thumbnails, mean change over 22): eight layouts, not nine; the package's cuts 7 and 8 are one.
    0–3.96 Stan's corner as `E08` (the lamp, the cream mug, the keyboard, the STAN / MANAGER plate, the folders at the
    right of the keyboard, the skull, the chair, the glass wall, the emptied floor): typing to 1.8 s, then still, his
    hands on the keys · 3.96–7.13 his monitor square-on: the blue SOUL INTAKE window, its red bar reading only "000",
    with a white "Inactivity Report" dialog over it, "Stan" as the label of an empty field and the text cursor
    blinking in it; notes on the bezel, the lamp at the left edge · 7.13–10.17 Stan's face close, square-on, eyes
    lowered; one slow blink (closing 7.5 s, shut 7.9–9.0 s, open 9.3 s); the chair's back behind him · 10.17–14.5 the
    monitor as before: the pointer goes up to the window's close box (11.0–12.2 s) and clicks (12.23 s), and the blue
    window dissolves away (12.46–12.8 s) onto the Employee of Eternity desktop as `P06`, his photograph at the right
    with the same flat face, the report dialog still open over it (below) · 14.5–16.17 the face again, the same
    drawing as cut 3 (mean change 1.4), dead still · 16.17–19.88 the drawer as `E09`, the lamp's silver base on the
    desk top above: his hand takes the handle (16.6 s) and pulls it open (17.7–18.6 s, frames 424–447) onto gold horned
    skulls on dark bases, the badge on top at the left · 19.88–27.04 looking down into the drawer: his two hands lift
    one award (20.4 s), hold it with its plaque to him (21–23.8 s), set it back (23.8–24.1 s) and leave; the drawer
    goes soft (24.4 s) and the badge rises into the frame from below in his hand (24.6–25.0 s) and is held to the cut ·
    27.04–30.04 Stan at his corner from the waist up, closer than cut 1: the badge at his chest, its back to us, its
    strap hanging to the desk; he looks down at it and does not move.
  - On model, checked at full size and at 2–4× in every cut against `C01`, `E08`, `P06`, `P07` and `E09`: Stan (olive
    green, horns dark to the tips, no glasses, no tail, nothing round his neck, his mouth shut throughout: no fangs, no
    tears). His hands: typing, four fingers and a thumb each with short plain nails; on the drawer's handle, the thumb on
    top with a short rounded nail a shade darker olive than the finger, the fingers curled under the handle in one
    mass; lifting the award, both thumbs in front with short plain nails and three or four fingers behind; holding its
    base (21–23 s), large wrapped hands whose fingers are behind it; on the badge, the thumb in front with a short plain
    olive nail; at the end, a fist pinching the badge. No nail is dark, long or pointed. Nobody else: no green figure,
    nobody behind the glass but the small pale clerk sitting far back in both corner layouts (set dressing, as in take
    9). No look at the viewer: in the face cuts his irises sit on his lower lids, looking down just under the lens; at
    the end he looks down at the badge. The desktop is `P06`'s: the horned emblem and "Employee of Eternity" at the
    left over the lava valley, his photograph on model at the right. The award is `P07`'s, its plaque reading EMPLOYEE
    OF ETERNITY whenever he holds it; every award in the drawer is the same skull, seen from different sides. The badge
    is `P07`'s: the lava strip, his photo, STAN, EMPLOYEE OF ETERNITY, the barcode, a plum reel clip; readable in the
    drawer and in his hand. The skull on the desk is kept.
  - Wrong: (1) **The report is not closed.** The click closes the blue SOUL INTAKE window and leaves an Inactivity
    Report dialog open over the desktop to the end of the cut. `P06`'s own desktop has that dialog drawn on it, and the
    package asked for "the desktop exactly as @Image 3": the package's fault, not the model's. A desktop with the report
    really gone needs a redraw (no clean wallpaper under it can be had for free). (2) **The report is not take 11's
    window.** Take 11 drew the report as the blue window itself, its red bar reading "Inactivity Report" and "Stan"
    typed into its third row; here the bar reads "000" and the report is a separate white dialog with "Stan" as a
    field label. (3) **A second badge.** The badge he holds up rises into the frame from below while the badge that lay
    on the awards stays in the drawer, soft at the lower left behind his hand, to the cut (24.6–27.0 s, frames 590–648).
    (4) **Depth of field:** the drawer goes soft as the badge comes up, a focus pull the package rules out (from 24.4 s).
    (5) **Writing:** the drawer's plaques are `E09`'s, garbled and mirrored ("ALNYEE OF / SOETERNITY", "DAWDIZE OF
    ETERNITY" upside down, a mirrored upright one, "EMPLIYES OF"), and the upright plaque at the back of the award cut
    is mirrored ("CINNIBGE 08 / LIYNIELI"); the monitor's bezel reads "BCLC"; the desktop dialog's four field labels are
    garbled ("woyris:", "Sci", "Eock", "Reavorr:") and its title is `P06`'s "Inactivıty", the second i without its
    dot; in the drawer's slide the badge's in-betweens smear STAN to "CIAN" (426–435). (6) A red shape at the right
    edge of the opening wide (x 1250–1279, y 597–719: two rounded red tips, a stalk and a red mass, outlined in dark
    red), beyond the glass wall's last mullion; not in `E08` or take 11's last frame.
  - Differences from the package, not changed: the face cuts have the chair's back behind him, not the floor through the
    glass; cut 5 is cut 3's drawing; the award and the badge share one layout; the last layout is closer than the
    opening one, and the badge's strap hangs from his hand (held, not worn).
  - Free fixes here (`tools/fix_k12.py`, `out/takes/K12_fixed.mp4`): (1) the red shape filled away in every frame of
    the opening wide: the mullion's columns from their own colour above it, the glass right of it from the glass left
    of the mullion (its downward lightening and the floor line at y 699–700), shifted to each column's own level; red
    pixels at the edge 1,516–1,547 a frame in the take, 0–7 after, 0 in the cel pass. (2) "BCLC" on the bezel replaced
    by take 11's linked-rings mark (`P06`'s), in this badge's own light and halo colours, in both monitor cuts.
    (3) The desktop dialog's garbled labels taken out (four empty fields under the title) and the second i given the
    first one's dot; through the window's dissolve (299–307) the correction is laid in at the dissolve's own weight,
    fitted on the corrected pixels (0.12 at frame 299 to 0.98 at 307; the screen's average weight left the labels'
    fill 4 levels lighter than the paper). (4) The four drawer plaques' letters taken out and `P07`'s EMPLOYEE OF /
    ETERNITY laid on each plate in perspective, in each plaque's own ink, keeping its way up; the top-left one runs
    under the badge, which stays on top. While the drawer slides (428–447) the corrected plates ride on the drawer's
    own motion (SIFT, 50–800 inliers) and are laid in whole where the plate shows (the in-betweens draw their garbled
    letters differently each time); 424–427 are left, the plaques still under the desk. (5) The mirrored plaque in the
    award cut likewise, laid in where it shows: whole to 487, the visible part while the horns and his hands pass
    (488–572; nothing in 524–550, where 2 % or less shows), whole again from 574, softened with the rack focus (a
    2.5–6 px blur from 585), covered by the badge from 597. Old letters are left in a 1–3 px band along a passing horn's
    edge in the two-frame drawings at 488–490 and 570–573. Every fix checked at 2–4× beside the take on frames 0, 60,
    96, 300–307, 320, 347, 424–447, 460, 476–500, 520, 560–596. Then the watermark taken out (`remove_watermark.py
    --grow 2 --pix-fmt yuv444p`, a mask of 3,172 px): gone at 3× in every cut, with soft smudges where its fill crossed
    a drawn edge: the glass wall's left mullion in the corner wide (x 47–55, y 30–45), the chair's seam in the face
    cuts (x 35–55, y 8–17), the left note's edge (x 18–26) and the bezel's corner (x 98–105) in the monitor cuts, and
    a dark blob (x 21–55, y 32–47) and a lighter gap (x 105–138) in the desk top's edge line in the drawer cut; the
    award cut and the last corner are clean. Then the cel pass `--full --no-grade` (`out/takes/K12_cel_v1.mp4`, kept for comparison). It
    left pieces of the closed window on the desktop: cel_look keeps the drawing on screen where the source changed by
    less than 8 since the last drawing, and the dissolve changes much of the screen by less than that per drawing, so
    the blue window's rows and the first dialog's field edges were never redrawn and stayed on the desktop's dialog to
    the end of the cut (300–347), faint light lines and patches. `fix_k12.py cel` runs the same pass (cel_look's own
    `render_full`, cuts and colour match; in `--full` mode a drawing has no boil) and draws the monitor's glass whole
    from frame 300, the dissolve's drawings from their own frames and the still desktop from 308 on frame 320's
    drawing; everywhere else it is `K12_cel_v1` again (a mean difference of 0.14 at most outside the glass in 300–347,
    0.03 in every other frame: the encode): `out/takes/K12_cel.mp4`, 721 frames, 30.04 s. Twos checked by the pixels each frame changes: every new
    drawing starts on an even place in its cut, nothing changes inside a hold (2 px at most), and the only drawing held
    one frame is the opening wide's last (frame 94, at its cut; the cut is 95 frames). The cel pass added no marks to
    the flat areas (the glass and floor, the dialog's paper, the drawer's front, the lava window, at 2×). The original
    colours are kept: every cut is within L −0.7, a −0.6, b ±0.3 of the take (on average L −0.3, a −0.2, b 0.0). The
    sound is the take's, in sync (0 ms), −31.9 LUFS, true peak −3.8 dBFS, cut at the picture's end (30.02 s) as in
    every cel pass. Last frame `out/frames/K12_last_frame_cel.png`: Stan at his desk, the badge at his chest, looking
    down at it.
  - Noted, not changed: the skull on Stan's desk (continuity). The face cuts look down just under the lens; one look
    settles whether it reads as at the viewer.
  - Needs a redraw, only reported: the report window closed for real (the desktop clear of it) and drawn as take 11's;
    one badge only (the drawer's badge picked up off the awards, or gone from the drawer when he holds it), with the
    drawer kept sharp; the badge's smear in the drawer's slide.
  - **Second check (2 December):** (1) The face cuts look at the viewer: in cuts 3 and 5 the irises hang from the upper
    lids, centred, with white below, in a square-on face (a level look into the lens; the last shot shows his lowered
    eyes, irises on the lower lids). They are not "on his lower lids" as written above. Free fix: repaint the irises onto
    the lower lids (cut 5 is one drawing). (2) The text cursor never blinks. It stays on and creeps right and back
    (frames 115–147) with the taps at 4.8 and 5.3 s: typing that leaves no letters, after he has stopped. (3) The click
    is on the white report dialog's own × (frames 286–298), not the blue window's. The report then comes back as a
    different, larger dialog while the window behind it goes, so it reads as a report that will not close. (4) The badge
    reads as worn: in the last shot its plum reel sits on his tie knot, and in the badge insert a strap runs from the
    reel up out of frame. (5) Garbled upside-down letters on a plaque fragment between his right fingers as the award
    comes up (frames 477–480). The rest holds.
