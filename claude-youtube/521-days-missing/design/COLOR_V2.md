# The color script (V2)

The author, 22 Dec 2026: "I want you to show color... Both in the environment and the characters." The reference is
[ROMA](https://github.com/Leonxlnx/roma). This replaces the cold, stone-grey look.

## What ROMA does, and what we take from it

- **The color is in the paint, not in the grade.** Every surface has a real pigment (lime plaster, clay, red cloth,
  gilding), with variation inside it. The grade only prints it: warm highlights, slate-blue shade, a soft shoulder,
  saturation a little over one.
- **Two lights of two colors in every frame**: a warm one that comes from somewhere you can see, and the blue of the
  sky in the shade. Color shows where they meet.
- **One loud color in a calm frame** (the red standard on pale stone). Never five loud colors at once.

## Rules for every frame

1. No neutral greys in a large surface. White paint is cream or pale blue; concrete is ochre-grey and green-grey;
   asphalt is blue-black; metal picks up the room.
2. One dominant color, one contrasting color, one small accent. The frame should read as "the teal room", "the pink
   dawn", on a phone.
3. Warm light and blue shade in the same frame, each with a source that can be seen or named.
4. **The signal keeps its own color**: a deep, saturated orange, linear (1.0, 0.30, 0.03), on phones, the laptop face,
   the speaker lamp and the map thread. Nothing else in the film is that orange. Practical lamps, candles and lit
   windows are pale gold, about (1.0, 0.74, 0.44).
5. Skin is skin. Hair, eyes and cloth are their real colors (`cast_link.place(..., look="color")`, the default).
6. The bounce colors, if a stage keeps a second plain material for them, change with the main ones.
7. Brightness on a phone (graded, 8-bit luma): night 35–60 mean, day 75–120 mean, p90 at least 80, p99 130–225. Shadows
   keep color; only small areas go to black.
8. Mood still comes first: color is not cheerfulness. The basement and the void stay lonely by being nearly one
   color; the homes are the warm places.

## People (`scenes/cast/cast_spec.json`, "color")

| Who | Clothes |
|---|---|
| Her (only ever from behind) | plum hoodie, blue denim, pale shoes. Invented: not a record of what anyone wore |
| The other parent | deep teal cardigan, cream top, blue trousers |
| Agent at the laptop | navy suit, pale blue shirt, crimson tie |
| Agent standing beside him | burgundy blazer, ivory blouse, midnight trousers |
| Older agent at the blinds | camel jacket, sky-blue shirt, slate trousers |

## Places

| Place | Dominant | Against it | Accent | Light |
|---|---|---|---|---|
| Call room, night | deep teal walls, navy carpet | cherry-wood table, rust chairs | yellow pad, red folder | one warm ceiling light over the table, warm corridor; the blue city night in stripes through the blinds |
| Her end: the basement | green-blue concrete, one wall with old mint paint flaking | her plum hoodie | an ochre blanket with a dull red stripe | moonlight, blue-green, through the small window; the phone's orange |
| The other parent's kitchen, night | sage-green cabinets, cream tile | teal cardigan against honey wood | blue tea towel, a bowl of lemons and red apples, a red kettle | pale-gold light under the cabinets; blue night at the window |
| The other parent's hallway | terracotta-pink wall | teal cardigan | patterned runner in deep blue and red, coats in mustard and green | a pale-gold table lamp; blue from the far window |
| The empty game desk | indigo-blue dark, a violet and cyan light strip behind the desk | magenta and cyan only, nothing orange | colored book spines | the light strip, the monitor |
| Family street and porch, night | blue-violet dusk-to-night sky | painted houses: butter yellow, barn red, sage, pale blue; a teal front door | flower pots in pink and white | pale-gold porch lamps and windows |
| Town at dawn, driveway, drone | peach and rose sky, violet mountains | green lawns and trees, warm brick | a denim-blue jacket on the drive | the first sun, low and peach, blue shade |
| Vigil | blue night | red brick, candle gold | flowers: pink, magenta, yellow, purple, white, with green leaves | the flames |
| Her room, dusk | lavender-blue walls, rose dusk sky in the window | coral, teal and white patchwork bed cover | plants, colored book spines, fairy lights unlit | pale-gold desk lamp; pink-violet dusk |
| Her room, dawn | the same room, peach sun on the wall | blue shade | the clean rectangle in the dust | low peach sun |
| The void | midnight blue to violet floor and haze | each phone, headset and laptop in its own color: coral, cobalt, sea-green, violet | none | one colored pool each, the orange line joining them |
| Huntington house, night | teal-blue night, stars, a low moon | pale yellow clapboard, red-brown gravel | a rust-red door | the moon; the window's orange when the story says so |
| Huntington house, afternoon | deep blue sky with white cloud | golden sage and rabbitbrush, yellow house | rust-red door | warm late sun |
| Desert road, day and the stop | blue sky into gold | ochre and sage desert, red-brown hills | the light bars' red and blue lenses, unlit | low sun |
| Desert road, night | blue night, violet hills | red tail-lights | a yellow center line | headlights, moon |
| The river | Watershed's river at sunset, then blue-green water | pink and gold sky | the dark phone | sunset, then light rippling through water |
| Courtroom | mahogany and honey oak | burgundy carpet, green leather chairs | brass | warm sun through tall windows, blue in the shade |
| Game table | walnut | pawns in clear colors: red, blue, yellow, green, violet, white | none | one warm lamp, blue edge |
| Paper map | a printed relief map: greens, ochres, blue rivers | dark wood | brass pins, red-and-white string before the orange | warm lamp |
| Evidence table | green blotter, walnut | cream paper | brass lamp with a green shade | the lamp |

## Graphics

The page grounds change from near-black grey to deep blue-violet; the map is a colored relief; the calendar is printed
in color; the day grid shifts through the year's seasons. The signal is still the only orange. See `GRAPHICS_V3.md`.

## Not changed

She is only ever seen from behind. No faces of real people, no names, no real brands, no labels or source credits on
screen, no staged abuse. The accused and the other child are never shown.
