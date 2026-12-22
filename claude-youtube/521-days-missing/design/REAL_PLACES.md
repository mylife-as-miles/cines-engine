# Real places instead of product shots (22 December 2026)

The author sent a finished documentary as the reference for this film (a 38-minute video by fern about an invasion of Taiwan)
and rejected "THE YEAR", the flight over shining calendar tiles: "It's like an Ad". They are right: a clean object on a
glossy floor, big letters and candy colours sell something. The reference never does that. This page says what it does
instead and what changes here.

## What the reference does (measured on the file)

1. **A real place, never a stage.** A raft at dusk, a desk before tall windows, a dark flat, a seat in an aeroplane.
2. **One light you can see**: a lantern, a fire, a window, a screen, a lamp. Everything else falls into a dark that still has
   colour (deep blue, teal, rust). Two strong hues to a picture, not a rainbow. Brightness of the whole film: median 56,
   bright tenth 101, brightest hundredth 166 of 255. Night pictures of the opening: mean 21 to 60.
3. **People from behind, in half shadow, or only a hand.** Objects very close: a telephone, a paper in two hands, a traffic
   light, a candle. The background is soft, and often something dark and soft stands at the edge of the frame in front.
4. **Air**: haze in the beam, smoke, spray, dust, glow round the lights, a little grain.
5. **Things are used**: scratches, dust, worn edges, creases.
6. **A slow camera and long shots**: six to eight seconds in the opening, a slow push or a slow slide; the light or the air moves.
7. **Hardly any words on the picture.** The voice says the date.
8. **Music and sound are loud in the pauses**: 3 dB over the voice in the opening, 3 to 4 dB under it later on; about 15 dB
   under it while it speaks. (Ours stood 19 dB under the voice even in the pauses.)

## Rules for every picture made from now on

- No object standing upright on a shining floor, no void, no backlit "hero" product, no floating things.
- No standing letters anywhere: chapter names and dates are small, quiet type in a dark part of the picture.
- One practical light source in the frame or just outside it, a second cooler light from a window or the sky.
- A phone is a thing somebody used: it lies on something, a little askew, with smudges and a scratched frame. No brand, no
  icons, no text on its screen. Her signal stays the only deep orange (linear 1.0, 0.30, 0.03).
- Full colour stays (design/COLOR_V2.md); night 35 to 60 mean, brightest hundredth 130 to 225.
- The survivor rules of scenes/BRIEF_V2.md hold without exception.

## What is replaced

| shot | was | is now |
|---|---|---|
| v2-04-01 | AUGUST 2025 on calendar tiles | her house from the lawn, a hot August evening: the shadows creep, the porch lamp comes on |
| v2-04-03 | flight over the tiles to DECEMBER 2025 | the same house under snow, nobody's steps on the path; then her window alone in the dark, and the camera goes back until thousands of other lit windows stand in the snow, one for every missing person in the databases |
| v2-04-04 | MAY 2026 in petals | the same house at first light in May, blossom on the tree; the first sun reaches her window |
| v2-01-08 | relay line on a purple floor | the agents at the table, seen through the blinds from a dark corridor |
| v2-01-09, 01-10 | two phones upright on a purple floor | her phone on her own quilt; the other phone on the rough blanket, lighting up |
| v2-02-04, 02-05 | phone upright beside 9:44 PM and 10:37 PM | the clock on her mother's night table: 9:44, 9:52, 10:37 |
| v2-02-12 | phone upright alone | a phone on a car seat at night, road lamps passing over it |
| v2-05-02 to 05-04 | two phones upright, then glassy signal signs over a phone | the phone on the rough blanket in the dark; the dark head of a cell tower before moonlit cloud ("no cellular service"); the phone again, its light comes on ("Wi-Fi") |
| v2-06-05 | the printed words lift off the page, the letters of Utah open on a landscape | the article lies on a dark desk; a small lamp clicks on and finds each word as it is said; nothing leaves the paper |
| v2-06-06 | a bright page in a canyon of pages, a glowing line running out of it | three articles on the same desk; her name's black bar turns to an ember, then the bars on the other two |
| v2-06-08, 06-09 | relay line | the other player's mother with the phone at her ear, close; the desk telephone in the FBI room |
| v2-08-05 | 521 on calendar tiles | the patrol car at dusk, its light turning over the grass, one soft shape on the back seat under a blanket |
| v2-08-06 | the house by day | a quiet hospital room at night, a soft shadow on the curtain |
| v2-01-02, 05-07, 05-13 | the game on a blank screen, the chat bubble | the cellar at night from behind: the light of a game we do not see runs over the wall; at the end her orange takes its place |
| v2-01-02b, 01-07, 05-08 to 05-12, 07-02 | stone board pieces | the film's own game world: a night freighter, its crew with ship's lamps for heads (scenes/stages/lantern.py, design/DECISIONS.md "The game") |
| v2-05-05 | a Wi-Fi sign on a phone | the low window of the cellar, orange behind it; the light goes out |
| v2-08-01, 08-02 | a printed map with a thread between two pins | one flight at night over the dark country: a single orange light crosses it and comes to rest at a small town; the other towns are faint gold (no road, no route, no words) |
| v2-08-03, 08-07, 08-08 | patrol cars and a traffic stop in bright afternoon | the same road after sunset on 1 November: a last red line, the cars' own lamps, red and blue light turning over the car and the asphalt (scenes/stages/desert_late.py) |
| v2-01-03, 02-01, 05-01, 07-01, 08-09 | big solid letters standing on the road, in the grass and on the walls | the plain picture, and the small quiet type that the author approved on the last film (tools/type.html) |

## Serious (the author, 22 Dec 2026: "Notice it's serious...")

It holds for the whole film, not only for the new pictures: nothing cute, nothing toy-like, no candy colours, no picture that sells
something. One light, deep shadow, a slow camera. Pictures that were already finished get their light through `tools/tone.py`
(`design/edit/tones.json`): a darker frame, one pool of light where the eye should be, dull colours beside her orange.
