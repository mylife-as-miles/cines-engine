# TWELVE — test T01 · The Girl sings one phrase

The author, 30 November: **"The song doesn't work... We can test with 4s on magi to see if she can sing"**. One 4-second take on MAGI-2 to hear one thing: whether a video model can make a five-year-old sing the carol, alone, in tune. It is not a clip of the film.

Mode: reference (no first frame).
Attach, in this order: 1. `refs/C05_girl_sheet.jpg` (the Girl). 2. `refs/E06_the-room.jpg` (the room and its tree).
Higgsfield: MAGI-2 (`magi_2`) · 21:9 · 4 s · 1080p (the only resolution it has; the author allowed 1080p for MAGI-2 on 29 November) · sound on · the model does not rewrite the prompt · one take. Quoted 10 credits.

The phrase is the last of a verse, "and a partridge in a pear tree.", because it has the carol's best-known turn of tune and fits in four seconds with a breath before it.

Text as sent: `out/prompts_txt3/T01_girl-sings.txt`, sha256 `f12cb8a2bebb5d8cbef7ba7d25d1f3dfa3d9fee67895c3c6c6c24204bb8c8931`.

```text
# AUTEUR VIDEO PROMPT
## TWELVE — TEST T01 · THE ROOM, CHRISTMAS EVE · THE GIRL SINGS ONE PHRASE
References: @Image 1 — character sheet: THE GIRL (rear view only) · @Image 2 — the place: the living room and its Christmas tree
Reference mode · 4 s · 1 shot · 2.35:1 · photoreal live action · one child sings one phrase, a single time, unaccompanied · no music

## SCENE INTENT
A test of one thing: a small child singing alone. Christmas Eve, night. A girl of five in pyjamas stands in front of the Christmas tree with her back to us and sings the end of a carol's verse to the tree, with great care. We must hear a real five-year-old singing a tune, alone in a quiet room.

## GLOBAL LOCKS
Character identity — THE GIRL exactly as the rear view of @Image 1, its middle panel: five years old, dark hair in two short plaits, pale yellow pyjamas; only ever seen from behind. Her face is never in the picture. The sheet's grey backdrop is not in the picture.
Wardrobe override — none.
Location / environment continuity — the living room of @Image 2, seen from inside it: the Christmas tree in small warm gold lights with white and gold baubles, parcels in brown and cream paper under it, a wooden floor. Take the room and its light from @Image 2, not its framing and not its window: the camera is in the room, behind her.
Light — the tree's small gold lights in front of her: her back in soft shade, a gold edge on her hair and shoulders. No other light source in the frame.
Props and temporal state — nothing is carried. The tree's lights are steady.

## MOVIE COLOR
Warm gold and deep shadow; pale yellow cotton; fir green. No red anywhere. Low key: the tree's lights are the brightest things and hold their detail. Fine grain.
Influences, each with its purpose — Denis Villeneuve, Prisoners: an ordinary room lit by one source. Grammar, never imitation.
Camera package — ARRI Alexa 65, large format, spherical lenses, fine grain; 2.35:1. 50 mm at the height of her shoulders, on a tripod, still.

## VOICE DNA (immutable)
THE CHILD: Plain British English. A girl of five with a small, high, thin child's voice, light and breathy, untrained. She sings alone, with no instrument and no other voice, slowly and with great care, one word at a time, a little under the note. Never an adult's voice, never a trained singer, never a choir.

## AUDIO DESIGN
A quiet room at night: no television, no music, no other voice. Only her singing, close and dry, and the small sounds of the room. She sings the traditional carol "The Twelve Days of Christmas" to its own traditional tune.

## FIRST-FRAME ANCHOR
Medium shot from behind: the girl stands in the middle of the frame, an arm's length from the tree, facing it, her back to us; the tree fills the frame beyond her.

## SHOT-BY-SHOT BREAKDOWN
### SHOT 1
[TIME] 0.0–4.0 s
[CAM] medium, 50 mm, at the height of her shoulders, on a tripod, perfectly still.
[BLOCK] the girl in the centre, seen from behind from the knees up, facing the tree; the tree's lights soft beyond her.
[ACT] She stands still, her hands at her sides, and sings the phrase to the tree. Her shoulders rise once as she breathes in before it; her head tips a little with the tune. She does not turn round.
[DIALOGUE] / V.O. THE CHILD, singing (about 0.5 to 3.8 s): "and a partridge in a pear tree." — sung, not spoken, to the carol's own tune, slowly and with great care. Sung a single time.
[SFX] one small breath in before she sings; otherwise the quiet of the room.
[STATE OUT] she stands as she was, the last note finished, the tree's lights steady.

## PERFORMANCE ARC
THE GIRL: careful, absorbed, singing to the tree as if it were listening.

## THEMATIC / SYMBOLIC / STRUCTURAL LOGIC
None: a test of her voice.

## PHYSICS LOCKS
Natural real-time speed. One continuous take, no cuts. She breathes before she sings. Nothing else moves.

## AUDIO LOCKS
One child's voice and no other. Sung, not spoken. No instrument, no accompaniment, no backing voices, no humming under her, no music, no score. No narration. The words exactly as written, once.

## CONTINUITY LOCKS
[POSITIVE] the girl from behind as her sheet · the tree in gold lights · a still camera · one sung phrase, once, in a small child's voice, unaccompanied
[NEGATIVE] her face · an adult's or a trained singer's voice · a choir or a second voice · any instrument or music · added or repeated words · anything red · writing anywhere · other people · a cut · camera movement

## GENERATION PRIORITY ORDER
1. A five-year-old's own voice, singing alone, unaccompanied  2. The carol's tune and the words exactly, once  3. The girl from behind as her sheet, her face never seen  4. A still camera in a quiet room

## FINAL STATE
The plain, slightly wobbling care of a small child getting a song right when she thinks nobody is listening.
```

Staged on Higgsfield, free, 30 November: the text in its sandbox at `/home/user/twelve/tests/T01_girl-sings.txt` (the service read 4,810 characters, the same sha256); the Girl's sheet as job `a1f1ead7-b64a-4681-967a-d184c51b55f2`; the room, with its curtains turned grey-blue here, as media `59a3b227-d187-42ff-88d9-daa951fc9d5e`. Quoted 10 credits for exactly this request.

## Takes

- t1, 30 November, on the author's "Proceed" (their answer to the package and its quote): job `aa0bc49d-6094-4be9-be2f-1c33ac18b0a3`, read back from the account's list: `magi_2`, 21:9, 4 s, 1080p, sound on, the prompt not rewritten, the two images attached, the text read by the service word for word (sha256 as above). Quoted 10 credits. The balance read 1,700.34 before and 1,615.34 after: 85 lower, of which 75 is not this film's (a 30-second MAGI-2 job of another project, `d8a64b5c`, stands in the list at 17:49 UTC). `out/takes/T01_girl-sings_t1.mp4`: 2206 x 946, 25 frames a second, 4.24 s.
  - **Picture:** as asked. The Girl from behind as her sheet (two plaits, pale pyjamas), an arm's length from the tree, the room of the reference, the camera still. Her face is never seen.
  - **Words:** "And a partridge in a pear tree", once. Whisper small heard exactly that; Whisper base heard "portrait" for "partridge". Nothing added.
  - **Sung or spoken:** sung. Seven held notes between 0.73 and 3.8 s, each a steady pitch (`tools/sung_take_check.py`; spectrum in `out/review/look/T01_spectrum.png`).
  - **Alone:** one voice and nothing else: a single set of harmonics, and between the notes the sound falls to the room's quiet (about 20 dB under her). A faint room hum near 140 Hz lies about 25 dB under her before and after she sings. 0.18 % of the energy is under 180 Hz.
  - **Pitch:** 263 to 400 Hz (middle C to the G above it), median 323 Hz. Pitch alone does not say how old a voice is.
  - **The tune:** in key and ending on its home note, but by measurement not the carol's own. She sings mi, fa, sol, sol, fa, re, do (a rise of a third, then down by step). The carol's ending goes sol, la, fa, mi, do, re, do.
  - **Not judged here:** whether she sounds five, and whether it reads as the carol to a listener. The author's ear.
