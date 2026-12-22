# The graphics, rebuilt (V3)

The author, 22 Dec 2026: "Use cinetic 3 to make the motion graphics insane." References: Cinetic 3
(`Leonxlnx/cinetic`, skill `cinetic-studio`) and its films (`Leonxlnx/cinetic-films`). The method is theirs: start in
action, one visual rule developed in different ways, one place to read, a new development every 0.3 to 1.4 s and then
one longer payoff, real material instead of panels. The pictures are ours.

## The one rule: every graphic is a place

No flat cards on black. Each idea is a world with depth, weather, light and colour, and the camera travels through it.
The deep orange line (her signal) is the only thing that passes from one world into the next.

| World | Shots | What it is |
|---|---|---|
| **The land** | v2-03-03, 03-04, 06-11 | Real terrain, real rivers, flown over. Borders ignite, names lie on the mountains. Built: `gfx3/shots_map.py` |
| **The year** | v2-04-01, 04-03, 04-04, 08-05 | 521 days as a landscape: one coloured tile for each day, the seasons running through it |
| **The page** | v2-04-08, 04-09, 06-05, 06-06, 09-01 to 09-05 | Articles as huge lit sheets of paper in deep space; the camera goes in between the lines |
| **The lines between people** | v2-05-05, 05-08, 05-13, 07-02, 07-11 | Coloured threads of light, tokens and glass |

## The year

A ribbon of day tiles winds through blue-violet space, one tile per day from 29 May 2025 to 1 November 2026 (521 days on
the last tile; check the count against `gfx/day_grid.html`). Colour is the season, blended day by day: June greens and
gold, August amber-wheat (never the signal orange), October rust-red and plum, December ice blue and white, February
violet-grey, April pink blossom and fresh green, then summer and autumn again. Tiles are real objects: bevelled, printed
with their date number, catching a warm low light on one side and blue on the other. Month names are large type standing
in the world.

- **v2-04-01 (2.29 s), "In August of 2025, the FBI's Salt Lake City office learned of the disappearance."** Start already
  flying low along June and July; tiles flip as the camera passes, each a small click of light; brake hard at AUGUST 2025
  standing full width.
- **v2-04-03 (5.17 s), "By December, her details were in national missing persons databases."** The rush: September gold,
  October red, November brown and first frost, then DECEMBER 2025 in snow-blue. A tile lifts and turns over for each day
  passed. Reading time for the month: at least 1.3 s.
- **v2-04-04 (2.04 s), "Then May came around again."** Faster still: ice to blossom to green; MAY 2026 lands. The ribbon
  is seen to have turned one full circle: last May lies directly below this one.
- **v2-08-05 (4.62 s), "She was seventeen now. Troopers took her into protective custody..."** Up and out until the
  whole ribbon is one shape, every season in it. All tiles rest. The last one lights in the signal orange, softly, and
  the light runs back to the first tile. The number 521 in type, still, for the last 1.5 s.

## The page

Real paper: warm cream sheets the size of buildings, fibre and curl, printed ink with thickness, colour in the masked
photographs (soft coloured light, nothing recognisable), a warm light raking from one side and violet-blue from the
other. Text, dates, facts and masks come only from `gfx/data/articles.json`. Names stay solid bars. No outlet, no label.

- **v2-04-08 (4.67 s), "By then, a stranger could go online and read about that night in detail"**: out of the dark, a
  storm of sheets and small lit screens wheels past the camera and settles into a canyon of pages; card A swings to the
  front and is read.
- **v2-04-09 (4.42 s), "right down to the minute she texted her mother goodnight."**: one continuous dive from the whole
  sheet into the line that says 9:44 p.m., until the letters are the height of the frame and the ink is a landscape;
  rack focus along the line; the dusk colours of her room (rose to violet) glow up through the paper behind the time.
- **v2-06-05 (3.75 s), "They were about a fifteen-year-old who'd gone missing in Utah."**: card B; each spoken phrase
  (15-year-old, missing, Utah) lifts off the paper as it is said, with a real shadow. In the last 12 frames the word Utah
  opens: the coloured land is seen through its letters.
- **v2-06-06 (5.71 s), "The person sending them was the girl in the stories."**: the film's turn. The headline's black
  name bar is held. On "the girl in the stories" the bar heats from inside to the signal orange, lights the paper around
  it, and the line runs from it to the edge of frame. The bar *is* her. Nothing else moves while that happens.
- **v2-09-01 (5.29 s), "For seventeen months, people had been looking for a girl who disappeared from Utah."**: back in
  the canyon, dates passing, each page's bar black.
- **v2-09-02, 09-03 (3.96 s, 3.04 s), "Usually, when someone shares a story about a missing child, they're hoping it'll
  reach somebody who's seen her."**: one page folds light out of itself into thousands of points: people, as lights over
  dark country at night (a generic spread, not a real map of where anyone lives). Threads fan out, coloured, and most
  fade.
- **v2-09-04 (5.54 s), "This time, one of those stories reached the family of a young player she'd met in a game."**: one
  thread is orange. Ride it, close, through the crowd of lights to one warm window-gold light.
- **v2-09-05 (3.33 s), "And the girl they were looking for was the one who sent it."**: the same thread ridden back the
  other way, fast, to the page it came from, and to the bar, glowing. Hold.
- **v2-09-06**: three seconds of black, as planned.

## The lines between people

- **v2-05-05 (4.5 s), "Prosecutors say that was one of the ways he controlled who she could reach. We don't know how
  often she had the phone to herself."**: a plain phone at the centre of dozens of bright coloured fibres, each running
  off to someone (a distant coloured light). Bundle by bundle they go dark and slacken, until one thin thread is left,
  flickering. No hands, no figure.
- **v2-05-08 (4.2 s), "In October 2026, she was online, playing Among Us. It's a game where a crew tries to figure out
  who's secretly working against them. To do that, players can talk to each other, even if they've never met."**: a ring
  of glossy coloured tokens (plain rounded pawns: not the game's characters, shapes or art) floating in a violet-teal
  starfield; talk is light jumping between them; one token turns and its back is dark; one carries the signal colour as a
  small light inside it.
- **v2-05-13 (4.1 s), "Their conversation continued on a different app."**: a seam opens in the violet world
  (Cinetic `fx.split`) and the orange thread passes through into a teal one made of glass panels and rounded bubbles with
  no words in them.
- **v2-07-02 (2.3 s), "How could they tell who was sending them?"**: the ring again, colder, all tokens turned away.
- **v2-07-11 (5.3 s), "The mother took pictures of the call and shared them with investigators."**: the split of two
  rooms (the plates of basement_room and gamer_room when their colour finals exist), joined by the thread; soft camera
  flashes freeze the picture into a stack of prints that slides to a third, blue room.

## The engine (`gfx3/`)

- `gl.py`: OpenGL 4.5 off screen (Mesa llvmpipe, on the CPU), linear HDR, motion blur and edges from several moments per
  frame, `Track` for paths, `Camera`, `finish()` (bloom, print curve, grain). `terrain.py` and `shaders/` show how a shot
  is put together, including type set with skia into textures (`face()`, `atlas()`, `tracked()`).
- `render.py SHOT --still t,t --size 960x540 --sub 3` for stills, without `--still` for the clip at the cut's exact
  length. Add your module to `MODULES`. `make(shot, gl, seconds)` returns `f(t, sub) -> {"hdr", "over", "finish"}`.
- Cinetic 3's tools are at `/home/user/leonxlnx/cinetic/skills/cinetic-studio/scripts` (MIT): use `fx.py` for seams,
  fronts, ink transfer and focus, `kinetic.py`/`lettering.py` for type, `tempo.py` and `review.py` to check pace.
- Bake what does not change once and cache it in `out/gfx3/`. Target under 8 s a frame at 1920x1080 with 6 moments on an
  idle machine. The machine is shared: at most 2 render processes, `nice -n 10`.

## Rules that stay

One place to read, sans serif (Archivo), type big enough for a phone (at least 5 % of frame height for what must be read)
and still for its reading time. No labels, sources, outlet names, brands, real interface, invented messages. Her name,
face and town never appear. The signal orange, linear (1.0, 0.30, 0.03), is used for her line and nothing else, and must
stay deep, not peach. The other colours are full and rich. Cuts between shots are straight; transitions live inside a
shot. Facts, dates and counts do not change.
