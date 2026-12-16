# Episode 02: the look (director)

The series look is Episode 01's (`design/PIPELINE.md` §1: flat fields, sets as line art filled with the field, props as
flat fills with a thin ink line, Lato and Marcellus, drawings on 2s). This note gives Episode 02's colours their
meanings. The hexes are `POPW.ep02.TOK` in `kit/ep02_kit.js`; use the tokens, never a new hex without asking.

## Five places, five fields
| Place | Field | Line | Tints for furniture |
|---|---|---|---|
| **Tonight, 2 a.m.**: Nora's bedroom, Ellie's kitchen | `night #26334A` | `line #F6EEDC` | `nightLit #36486A` (lit surfaces), `nightDeep #1B2536` (under the bed, shadow) |
| **School, sixteen years ago**: the classroom, the small desk | `moss #8A8A45` | `ink #1B1820` | `mossPale #A9A866` (desk tops), `mossDeep #6E6E36` |
| **The family home, years ago**: the bunk-bed room, the birthday kitchen | `plum #7B5E8C` | `line #F6EEDC` | `plumPale #A8909F` (wood, slats), `plumDeep #5E4670` |
| **Evidence**: the three studies | `cream #F3E6C8` | `ink` | BDR's research look, unchanged |
| **The machine's own space**: close on brass, the lab tone | `forest #23432F` | `line` | `forestDeep #1B3526` |

An object keeps the colours of the place it comes from. The school desk that slides into the bedroom is moss with an
ink line in a night-blue room with a cream line: that is how the picture says "the past is in the room".
The paper waveform is a strip of `paper #FAF6EC` with an ink trace. The end card is `paper` with the forest wordmark.

## Two reserved colours
- **`rec #C4553D` means recording.** The record light, the one red button on Nora's school uniform, the red dot beside
  Ellie's name, the recorder's dot. Nothing else in the film is red: no red stamps, cheeks, lips, cakes or warnings.
- **Ochre means the Relief Machine.** `ochre #D8A84E` brass, `ochreDeep #B8873A` its shade, `ticket #E8C77A` its
  tickets, the brass gear. Nothing else is ochre or gold: no lamps, hair, wood or candle flames. (The wordmark's
  underline is the series' own ochre, on the end card only.)

## People
| Who | Clothes |
|---|---|
| Nora, 28 | what she sleeps in: an oversized `cream` T-shirt, `slate` pyjama bottoms, bare feet. In the daytime memories (solos, the choir, birthdays): the same cream top under a `slate` cardigan. |
| Nora, 12 | school uniform: `slate` jumper, cream collar, dark skirt, and **one `rec` button** at the collar (the others cream). |
| Nora, about 10 | cream pyjamas with slate stripes. |
| Ellie, grown | a `burnt #D9783F` cardigan over cream. |
| Ellie, about 6 | burnt pyjamas. |
| The baby | a cream swaddle. |
| The boy, the class | the same slate uniform (cream buttons). |
| The choir, the family | simple figures in slate, cream, moss, plum tints: never ochre, never red. |

Nora's hair, face and one unmistakable feature (Cast's choice: for instance a fringe and one loose strand) are the
same at 10, 12 and 28, so the three read as one person without a caption. Skin tones come from the shared kit's
editorial palette. Nobody resembles a real person.

Heights (`POPP.ep02.SCALE`): an adult stands at figure scale 0.93 in a set drawn at scale 1 (as Sam did). Nora at 12 is
0.80 of the adult's height, at 10 0.72, Ellie at 6 0.60, the boy 0.80. Children have larger heads for their height.

## Type on screen
Only the words listed in `design/STORY.md` ("Every word on screen"). Lato for the phone, the chart and the cards;
Marcellus small capitals for book spines, tickets and the envelope. Nothing under 22 px at 1080p; the phone's words
must be readable at 480 px wide in a close shot (that means a phone close-up, not a phone in a wide shot).
The invented phone: an `ink` body, a `paper` screen, bubbles in `rule #D9D1BF` and `slatePale #8FA7C0`, icons drawn
from plain shapes. No real app's layout, colours, icons, status bar or font. No battery, clock, signal or brand.

## Not used
Episode 01's reserved colours (shoe yellow `#F8CC00`, the lavenders, the café salmon, the notification glow
`#86CFEA`): `ep02_kit.js` throws on a near match. Also no gradients, blur, glow or drop shadows: light is a flat
shape in `nightLit`.

## Frame
1920 x 1080, 24 fps, on 2s. Title safe 96 / 54 px. The caption band (x 480-1440, y 960-1026) holds nothing that must
be read. Source cards sit top-left at (96, 54).
