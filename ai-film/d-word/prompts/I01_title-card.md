# D-Word · I01 · the title card, animated · 4 s

The author, 1 December 2026: "you have to animate that title card too... Let's try it... MAGI-2". The title card is the
intro's 20–24 s; the song carries over it, so the take's own sound is not used.

Start frame: `refs/X01_title-art.png` (the author's title art), as MAGI-2's first frame (`start_image`; MAGI-2 cannot
use reference images with a first frame). Settings: MAGI-2 · 16:9 · 4 s · 1080p · sound on (not used). Quote 10 credits.

Risk and free mend: a video model can redraw lettering. If the letters or the plaque move or warp, the author's own
lettering is laid back over the animated picture from the title art, free, and only the world behind it is kept.

Two versions of what moves (one is run, the author's pick):
- **A. The world alive, the title still:** smoke, lava, lit windows; the lettering never moves.
- **B. The title arrives:** the same, and the title lands with one squash-and-stretch bounce in the first second, then
  holds still.

```text
# AUTEUR VIDEO PROMPT
## THE D-WORD — I01 · THE TITLE CARD
References: first frame — the film's title card art (the picture to start from, exactly).
First-frame mode · 4 s · 1 cut · 16:9 · 2D cel animation, a sitcom title card · no dialogue

## SCENE INTENT
The film's title card comes alive for four seconds: the painted city of Hell breathes and glows behind the title, and the title stays bold and readable from first drawing to last.

## GLOBAL LOCKS
Style — exactly the first frame's 2D style: flat painted shapes, clean dark outlines on the lettering, soft painted sky and city. 2D cel animation only: not 3D, not CG, not photoreal.
The title — "THE D-WORD" with the horned D and the red tail-arrow beneath it, and the plaque "Employee of Eternity" hanging from two gold rings: exactly as in the first frame, the same letters, shapes, colours and place. [A: The title never moves, is never redrawn and never changes.] [B: The title lands once in the first second — a small squash on landing, a stretch back, settled by 1.0 s — then never moves again; the letters keep their exact shapes throughout.] No other writing appears.
Background continuity — the first frame's world: the cream sky with curls of smoke, the purple-brown city and bridge at the left, the horned tower with its trident emblem at the right, the dark rocks and the rivers of lava below.

## COLOUR KEY
Exactly the first frame's colours: warm cream sky, maroon and red lettering, cream plaque, orange-gold lava, purple-brown city. The lava glows a touch brighter as it flows; nothing else changes colour.
Influences, each with its purpose — the author's own D Word teaser: its title card's colour and weight. Grammar, never imitation.
Layout and timing — the layout held exactly as the first frame; no camera moves, no zoom. Only these move, on twos: the smoke curls drifting slowly across the sky; the lava rivers flowing toward the bottom of the frame with a soft pulse of glow; a few lit windows in the tower and the city flickering. [B: the title's landing bounce in the first second.]

## VOICE DNA (immutable)
No one speaks.

## AUDIO DESIGN
A low rumble of lava; nothing else. (The theme song is laid over in the edit.)

## OPENING LAYOUT
The first frame exactly.

## CUT-BY-CUT BREAKDOWN
### CUT 1 — the title
[TIME] 0.0–4.0 s
[LAYOUT] the first frame's layout, held; the title centred; the city, tower and lava around it.
[STAGING] nothing enters or leaves.
[ACTING] [A: smoke drifts, lava flows, windows flicker; the title is still.] [B: the title lands with one squash-and-stretch bounce, settled by 1.0 s; then smoke drifts, lava flows, windows flicker; the title is still.]
[SFX] the lava's low rumble.
[STATE OUT] the title still and sharp over a living city.

## PERFORMANCE ARC
The title: [A: steady] [B: lands, then steady]. The world: slow, glowing, alive.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
Hell runs on, endlessly, behind the name of the film.

## ANIMATION LOCKS
Letters and plaque keep their exact shapes; no morphing between drawings; no motion blur.

## AUDIO LOCKS
No voices, no music.

## CONTINUITY LOCKS
[POSITIVE] the title, plaque, tower, city and lava exactly as the first frame
[NEGATIVE] 3D, CG or photoreal rendering · a camera move or zoom · letters that change, wobble or are redrawn · any new text · people or characters

## GENERATION PRIORITY ORDER
1. The title exactly as the first frame, readable throughout  2. The 2D style unchanged  3. The smoke, lava and windows alive

## FINAL STATE
The name of the film, bold and settled, over a Hell that never stops.
```

## Take log

- **Take 1, MAGI-2, version B** (the author: "Title lands, then still: 10"), 1 December 2026. Job
  `5491bf67-5e42-4822-bf91-fdb28630f3c0`; first frame Higgsfield media 90be599e… (the title art); 1080p, 16:9, 4 s, one
  take. Quote 10 credits; balance before 945.34.
  Done: balance after 935.34 (10 charged). Saved as `out/intro/I01_title_magi2_take1.mp4` (1920×1080, 25 fps, 4.24 s).
  **Checked here:** the title drops in from above, lands with a bounce and is settled by about 0.8 s, then holds still
  (no change in the title box from 1.0 to 3.5 s); the smoke and lava move behind it. Against the author's art at full
  size: the same lettering letter for letter (the horned D, the tail-arrow, "Employee of Eternity"), sitting slightly
  higher and smaller; no warping, so the art's lettering was not laid back. Used as the intro's 20–24 s, on twos:
  `out/intro/D-WORD_intro_v3.mp4` (30.0 s, −15.3 LUFS, peak −1.5 dBFS).
