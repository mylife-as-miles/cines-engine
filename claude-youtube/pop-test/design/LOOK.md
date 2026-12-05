# Pop Test: look, style frames and the ident

Owner: Look agent. One page, `src/SF_pop.html`, draws all three style frames and the 10 s ident from the two kits: `kit/pop_people.js` (`POPP`, the cast) and `kit/pop_world.js` (`POPW`, places, props, lettering, fx). Everything is in Canvas 2D, seeded, and stepped to 12 fps.

## Outputs

| File | What it is |
|---|---|
| `frames/SF_pop_1.png` | Title card: "small chaos" in the stacked-shadow script on violet. Pip in the white puffer is mid-jump at the left and Dele mid-air grab at the right; small sans tagline "everyday life, slightly wrong". |
| `frames/SF_pop_2.png` | The crowded lift on butter yellow, five crammed in with five attitudes: Uncle Femi holds his phone at arm's length to read it, Pip eats crisps, Mira takes a selfie, Bo nods along in headphones, and Biscuit the dog begs for the crisps. A "MAX 8 PERSONS" sign, though five of them already fill it. |
| `frames/SF_pop_3.png` | The absence idea on bubblegum pink: Uncle Femi, solid, slumped on the sofa, scrolling; his phone says "omw!! 5 mins"; the seat beside him holds only an outline of Dele, the friend who is "on his way". Label: "saved you a seat". |
| `out/pop_ident_test.mp4` | The 10 s ident: 1920×1080, 24 fps, H.264 High, CRF 16, BT.709, silent, 240 frames. |
| `frames/SHEET_ident.jpg` | Contact sheet, one frame every 0.5 s (0.25, 0.75 … 9.75). |
| `out/pop_ident_test_sound.mp4` | The ident with `audio/ident_mix.wav` (when Sound delivers): video copied, AAC 256 k. |

## Render

```
cd claude-youtube/pop-test
# stills (the page draws the mode named in ?m= and sets FRAME_READY)
for i in 1 2 3; do node tools/shoot.js "src/SF_pop.html?m=sf$i" frames/SF_pop_$i.png 1920 1080 600; done
# ident (page contract: canvas #c, window.draw(mode, t), window.READY)
node ../../.claude/skills/cines-engine/scripts/canvas_render.js src/SF_pop.html seq ident 0 10 out/pop_ident_raw.mp4
ffmpeg -i out/pop_ident_raw.mp4 -c:v libx264 -profile:v high -preset slow -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -movflags +faststart out/pop_ident_test.mp4
python3 ../../.claude/skills/cines-engine/scripts/contact_sheet.py out/pop_ident_test.mp4 frames/SHEET_ident.jpg \
  $(python3 -c "print(' '.join(f'{0.25+0.5*i:.2f}' for i in range(20)))") --cols 5 --width 384
# with sound
ffmpeg -i out/pop_ident_test.mp4 -i audio/ident_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/pop_ident_test_sound.mp4
```

The full ident renders in about 20 s. Every 24 fps pair (`2d`, `2d+1`) was checked pixel-identical at the source, so the whole film is on 2s.

## How the page is built

- **Modes:** `sf1`, `sf2` and `sf3` are the stills (t ignored); `ident` runs from 0 to 10 s. The whole page reads one drawing index `d = floor(t × 12)`, and every kit call gets `d / 12`, so nothing moves between drawings.
- **Cast (POPP):** the kit's poses are used where they fit: `skate` push and glide drawings (with its own smear), `jump`, `phone`, `sit`, `dance_b`, `wave`, and the dog's `beg`, `jump`, `stand` and `sit`. The moments the kit has no pose for are extra key drawings in the kit's own units, registered from the page into `POPP._POSES` without editing the kit:
  - the skate: crouch, ollie pop, three air drawings, landing squash, a second kick drawing and a leg return;
  - the lift: the far-sighted phone read, crisps, the selfie, the lurch, the four reaction drawings, the shaky hold, and the stiff "nothing happened" stance at the ding;
  - SF1 and the end: the air grab, and a wave standing on the board.
- **World (POPW):**
  - places and props: the horizon place at 1.5× scale, scrolling, for the skate; the skateboard; phones; the bubble;
  - lettering: the title with `stripes: 1`, the drop-in clock, and a shadow depth that grows at the stack pop; labels;
  - fx: speed lines, dust, burst, sparkle, and the music notes.
- **Page's own drawing:**
  - places: the lift interior (lilac line on yellow, with the floor display, the sign and the button panel) and the line-drawn sofa, lamp and plant;
  - props: the crisps and the bag, the headphones, and the leash.
- **Crowd overlaps:** the lift draws its five in three passes with POPP's `layer` option: everyone's `back`, then everyone's `body`, then everyone's `arms`. Arms that reach across a neighbour (the selfie, the arm's-length phone, Bo's dance hand, the jolt) then read in front.
- **Absence:** the outline friend is drawn as a background-coloured silhouette, then `POPP`'s `absent` outline on top, so the sofa's lines stop at the body like a real occlusion. The line is 4.2 px so it still reads at 480 px wide.

## Look decisions

- Flat fields only: butter yellow, bubblegum pink and violet from `POPW.C`; no gradients.
- Line at about 2.6 px, on faces, hands, folds and props only. Backgrounds are a single lilac or white line, kept sparse.
- The jokes carry the frames: the sign that says 8 when five of them fill the lift; the uncle reading his phone at arm's length; everyone snapping to face front at the ding, with crisps on the floor and the dog wearing the headphones; "omw!! 5 mins" beside the outline in the saved seat.

## Review round (full size, 480 px wide beside `reference_cast.jpg`, and per-drawing strips)

| Found | Fix |
|---|---|
| Stand-ins (before the kits landed) were stick-thin and stiff | Swapped to POPP; the stand-in code stays only as a fallback |
| SF2 crowd too small, too much air above | Scaled the cast to about 1.3–1.5×, so heads sit at about 22% of the height and the five touch both walls |
| Reaction stretched everyone off the top of the frame | Capped the jump `air` and the stretch; only the one smear drawing (d55) breaks the top edge, for 1/12 s |
| Bo's headphones did not read at 480 px | Larger cans with a tomato centre, plus music notes while he nods |
| SF1: Zuzu's violet hoodie vanished on violet; the burst covered his face; Dele was cropped | Pip (white puffer) instead; title moved right; Dele lowered |
| SF1: the speed lines crossed the title | Moved them above it |
| SF3: lots of empty pink; the outline friend too faint at 480 px | Zoomed the set 1.22×; absent line 4.2 px |
| SF3: Femi sat off the end of the sofa | Re-seated him, with seat heights computed per character |
| Skate: the kick was held for 3 identical drawings (read static) | Added a second kick drawing and a leg-return drawing |
| Skate: the ollie barely rose | Air doubled; the board follows the feet |
| End: Dele's waving arm overlapped the end of "chaos" | Title moved left and Dele right |
| POPP's own board deck is a thin profile, nearly invisible at about 0.8× | The page draws `POPW.skateboard` (Dele's yellow) under him in every drawing |
| Final kit (17:40): overlapping arms in the crowded lift were hidden or tangled | Layered passes (back, body, arms) |
| Final kit: Mira's selfie phone covered the lift's floor display, which the ding needs | Display moved right, above Mira and Bo |
| Final kit's `sit` puts the feet further forward, so the outline friend's shoes ran into Femi's | The friend's feet tucked in and flat; Femi moved 50 px right |

## Not done or open

- No independent subagent review (none was available to this agent); my own checks are listed above.
- Mira (long black hair, slip dress, red skin with a pink dress) sits close to the reference's red-dress woman. The Characters agent could change her hair or the colour pair. She appears in SF2 and the lift.
- Bo's pink skin matches the bubblegum background, so keep him off pink fields.

## Ident timing (10.000 s, 240 frames at 24 fps; drawn on 2s = 12 drawings a second)

Drawing `d` is shown on 24 fps frames `2d` and `2d+1`, from `t = d / 12`. All times are exact multiples of 1/12 s.

| t (s) | 24 fps frame | Drawing | Event | Sound idea |
|---|---|---|---|---|
| 0.000 | 0 | 0 | Open on pink: Dele glides in from the left; the line-drawn horizon scrolls past | rolling wheels start |
| 0.583 | 14 | 7 | Push 1: back foot strikes the ground | scuff / push |
| 0.667 | 16 | 8 | Push 1 smear drawing (leg stretched with streaks, speed lines) | whoosh |
| 1.000 | 24 | 12 | Foot back on the board | tap |
| 1.417 | 34 | 17 | Push 2: foot strike | scuff |
| 1.500 | 36 | 18 | Push 2 smear frame | whoosh |
| 1.833 | 44 | 22 | Foot back on the board | tap |
| 2.167 | 52 | 26 | Ollie crouch (anticipation) | |
| 2.333 | 56 | 28 | Ollie pop (tail snap) | pop / clack |
| 2.667 | 64 | 32 | Ollie landing (squash, dust puff) | landing clack |
| 3.083 | 74 | 37 | Skater whooshes out to the right | whoosh |
| **3.500** | **84** | **42** | **Hard cut** to the yellow lift: five crammed in, idling (Pip chewing crisps, Bo nodding in headphones, Mira's selfie, Femi's phone at arm's length, Biscuit begging) | lift hum, crunch, tinny music from the headphones |
| 4.500 | 108 | 54 | Lift lurches: frame drops, everyone squashes (anticipation) | clunk |
| 4.583 | 110 | 55 | **Everyone reacts at once** (stretch smear): arms up, crisps, both phones and the headphones fly, the dog jumps | group gasp / crash, bark |
| 4.833 | 116 | 58 | Everyone lands from the jump (squash); a shaky shocked hold follows on 2s; things fall | thump; crisps land one by one, 5.083 to 5.500 |
| 5.250 | 126 | 63 | Crisp bag lands (small burst) | crinkle thump |
| 5.417 | 130 | 65 | Uncle's phone lands on the floor | small clatter |
| 5.500 | 132 | 66 | Mira catches her phone and goes straight back to scrolling | catch |
| 5.750 | 138 | 69 | The headphones land on the dog's head | tiny boop |
| 6.000 | 144 | 72 | **Lift ding**: floor 4 to 5; everyone snaps to face front, stiff, as if nothing happened | ding, then silence |
| **6.500** | **156** | **78** | **Hard cut** to violet; the `s` is already dropping in from above | |
| 6.667 | 160 | 80 | Title letter 1 lands: `s` | letter hit 1 |
| 6.833 | 164 | 82 | `m` | 2 |
| 7.000 | 168 | 84 | `a` | 3 |
| 7.167 | 172 | 86 | `l` | 4 |
| 7.333 | 176 | 88 | `l` | 5 |
| 7.667 | 184 | 92 | `c` (one-beat gap for the word space) | 6 |
| 7.833 | 188 | 94 | `h` | 7 |
| 8.000 | 192 | 96 | `a` | 8 |
| 8.167 | 196 | 98 | `o` | 9 |
| 8.333 | 200 | 100 | `s` | 10 |
| 8.500 | 204 | 102 | The stacked, striped shadow pops out behind the title (3 drawings) | thud / bass hit |
| 8.667 | 208 | 104 | The skater drops in from the top right | whoosh |
| 8.833 | 212 | 106 | **Dele lands** on his board beside the title (squash, dust); Biscuit jumps up | landing clack, yip |
| 9.000 | 216 | 108 | Final pose: Dele waves from the board (POPP `wave`, on 2s, with an arm smear every other pair); the title boils; Biscuit pants | |
| 9.167 | 220 | 110 | Tagline appears: "everyday life, slightly wrong" | |
| 10.000 | 240 | 120 | End | |

Each letter falls over the two drawings before it lands (`d-2`, `d-1`), squashes on the landing drawing, overshoots up on `d+1`, and settles on `d+2`.
