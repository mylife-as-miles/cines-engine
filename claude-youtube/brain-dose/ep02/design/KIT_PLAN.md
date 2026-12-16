# Episode 02: the kit plan (director)

Five kit files, five owners. Each is a plain script loaded after `kit/ep02_kit.js` (read its header: it is the whole
contract for adding things). The act pages stage with these pieces only, so each piece must do what the script rows
below ask of it. Rows are script rows (`script/Brain_Dose_Ep02_Draft_02.txt` pages 1-7; `audio/vo/script.json` gives
each row's time). Read `design/TEAM.md`, `STORY.md`, `LOOK.md` and `PIPELINE.md` first.

| File | Owner | Adds | Sheets in |
|---|---|---|---|
| `kit/nora.js` | Cast: Nora | `nora28`, `nora12`, `nora10`; her poses, sung mouths, close-ups | `kit/sheets/nora/` |
| `kit/family.js` | Cast: family | `ellie`, `ellie6`, `baby`, `boy`; class, choir, family; hands | `kit/sheets/family/` |
| `kit/sets.js` | Sets | the six rooms and their furniture | `kit/sheets/sets/` |
| `kit/machine.js` | Machine and phone | the Relief Machine, tickets, the phone and its screens, the paper waveform, the six notes | `kit/sheets/machine/` |
| `kit/research.js` | Research and props | studies A, B, D, books, envelope, karaoke console, small props | `kit/sheets/research/` |

## Rules for every kit file
- Add through `POPW.ep02.add(kind, name, fn)`, `POPP.ep02.addCast / addPoses / add`. Never write to `POPW`, `POPP`,
  `BDR`, or another owner's names. A name that is taken throws: pick names from your list below.
- No kit file may need another at load time. Where a piece shows another owner's piece (a hand round the phone, a
  photograph of the choir), take it as an option (a callback or a name looked up at call time) and draw a plain
  fallback when it is missing.
- Conventions as Short 04's kits (`ep01-shorts/short04/kit/world.js`, `people.js` headers): sets are
  `(g, opts) -> {name, bg, ink, floorY, anchors, front(g?)}` with `opts {x, y, scale, lw, t, ...states}` (draw the set,
  then the cast, then `front()`); props are `(g, x, y, s, opts) -> anchors`; points are `{x, y}`, rects `{x, y, w, h}`
  top-left, in output px. Motion only from `opts.t` (s, stepped on `floor(t * 12)`) and state options (`u` 0-1).
  Deterministic.
- Every piece that another piece must meet exposes the meeting point as an anchor (a seat, a hand, a slot, a button,
  a gap), and its header says so in one line. The act pages hang things on anchors, never on guessed pixels.
- Colours from `POPW.ep02.TOK` only (`design/LOOK.md`). `rec` and the ochres are reserved. No gradients, blur, glow.
- Words on screen: only those in `STORY.md`. Everything else is wordless (pictograms, plain shapes, ruled lines for
  text that is not meant to be read). No real app, brand, logo, console, game, song title or lyric.
- A header comment at the top of the file is the API: one line per piece with its options and anchors. The act
  directors read only that header.
- Sheets: an HTML page per sheet in your sheets folder, shot with
  `chromium_turn.sh node ../../pop-test/tools/shoot.js <page.html> <out.png> 2560 1440 600` (paths from `ep02/`; the page
  sets `window.FRAME_READY = true`). Every pose drawing, every state, both facings where used, at the size it will be
  used and at 480 px wide. Label each cell. Look at your own sheets at full size before reporting.
- One Chromium at a time across the whole team: every command that opens Chromium goes through
  `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`.
- You do not commit. You write only your kit file and your sheets folder; requests to another owner go in
  `design/REQUESTS.md` (`- [ ] to <owner> from <owner>: what, why`).

## 1. Nora (`kit/nora.js`)
One woman at three ages; the film depends on believing it. Sheet first: the three ages side by side, then poses.
- **Models**: `nora28` (LOOK.md: cream T-shirt, slate pyjama bottoms, bare feet; option `wear: 'day'` adds the slate
  cardigan and shoes), `nora12` (uniform; `info.button = {x, y, r}` is the red button, so the first shot can match the
  record light to it), `nora10` (pyjamas). Heights per `POPP.ep02.SCALE`.
- **Singing**: seven mouth shapes, one per syllable of "Lit-tle boat, car-ry me home", plus rest, breath-in and a
  closed smile; the same shape set at 12 and 28 (option `sing: 0..6 | 'rest' | 'breath'`). `EP.SONG` in
  `src/ep02_common.js` has the syllables and their timing. The body sings too: the chest lifts on the breath, the head
  tips a little on the long notes.
- **Nora 28, seated on the bedroom chair** (rows 2, 3, 5, 10, 11, 35, 36): idle with the phone on its stand in front of
  her; singing; the laugh lands (she stops on "me", her eyes go to the empty room behind her); holding the phone,
  thumb hovering; the tap; **her shoulders drop a good two inches** (row 10-11: it must read in the wide shot: draw
  the before and after and check the difference at 480 px wide); taking the offered ticket with her thumb over the
  print (row 11); pocketing it without looking (row 22); her hand shaking (row 36, two alternating drawings); a small
  breath in.
- **Nora 28, on the bed by her pillow** (rows 35-36 and the final take): she moves the phone from the stand to the
  pillow and sits on the bed turned to it; sings the whole line to the phone; on "me" the laugh returns and she keeps
  going; stops the recording; one thumb crosses the screen and presses send; stays.
- **Nora 28, standing** (rows 24-25, daytime): steps aside (three times, small and polite); a relieved smile; a hand
  gives her a camera before she moves and she takes it; holds the camera up; **the smile held a beat too long**.
- **Nora 12, standing at the front of the class** (row 1): sings six notes, hands clasped; freezes on the laugh.
- **Nora 10, in the top bunk** (row 32): asleep on her side; rolls over smiling into her pillow; opens one eye.
  (A lying figure under a blanket: a hook `POPP.ep02.noraBunk(g, opts)` is fine. Ask Sets for the mattress anchor.)
- **Close-ups** (hooks): `noraFace(g, {age: 12 | 28, x, y, scale, sing, look, blink, expr})`: head and shoulders, the
  mouth in the SAME place and size at both ages so row 2's match cut lands ("Match her mouth at twelve to her mouth at
  twenty-eight"); returns `mouth` and, at 12, `button`. `noraHand(g, {x, y, scale, layer: 'back' | 'front', thumb: {x, y},
  press 0-1, shake, t})`: her hand holding the phone, large, in two layers so the page draws the phone between them
  (row 3: "Hold her thumb over the bin icon"; the final take: the thumb crosses the screen to send).

## 2. Family (`kit/family.js`)
- **Ellie, grown** (rows 4, 32, 33, 34): standing in her kitchen at 2 a.m., the baby on her shoulder, the phone in her
  other hand; a slow sway; her thumb taps twice on the phone (row 32: the same rhythm as the heel); her free hand comes
  up and steadies the baby's head (row 34). Tired and fond. She never speaks: no talking mouths.
- **The baby**, nine days old, on her shoulder: very awake; the cry (two or three drawings); settling.
- **Ellie, about 6, in the bottom bunk** (rows 31-32, 34), seen side-on: one foot up against the slats above her; the
  heel knocks twice (`info.heel` at contact); twice more; later her little hand resting on a slat, slipping off as she
  falls asleep. A hook `ellieBunk(g, opts)` is fine. Ask Sets for the slat and mattress anchors.
- **The boy in the second row** (rows 1, 7): seated at his desk, he laughs once (a child, not a villain); and the
  close-up `gapSmile(g, {x, y, w, open, gap})`: a hand-drawn smile with a gap between the front teeth, returning the
  gap as a rect so the page can match it to the space between two slats of Nora's blind (row 7).
- **The class** (rows 1, 7, 26): about fourteen children at desks, simple and individual; heads turn to the front;
  a state where the room laughs (row 26: "the laughing class"). `classKid(g, i, {x, y, scale, laugh, look, t})` or a
  `crowd` hook; the boy is one of them (second row).
- **The choir** (row 23: a photograph with a gap in the second row) and **the family at a birthday** (rows 24-25:
  five or six people round a cake, singing; "flip through the birthdays": three variations): `crowd(g, {kind: 'choir' |
  'family', ...})`, flat and small, drawn into a rect the caller gives.
- **Hands** (hooks, large, for close-ups): the baby's fingers curling (row 33) matched to six-year-old Ellie's hand
  (the same position and size: a match cut); the little hand slipping from a slat (row 34); the same hand, grown,
  steadying the baby's head (row 34); a hand reaching in with a camera (row 25: draw the hand and arm; the camera is
  Research's prop, passed in as a callback).

## 3. Sets (`kit/sets.js`)
Each set returns `floorY`, the marks where people stand or sit (with the figure scale to use), and `cams` (named
framings: `{px, py, z}` for `EP.camAt`). Pans and pushes stay inside the 1920 x 1080 set: draw each set to its edges.
- **`bedroom`** (night; rows 2, 3, 5, 7, 10, 11, 35, 36, the final take): the wide master, "One chair. One person.": a
  bed with a pillow and a dark space under it (the school desks retract under the bed: row 10), one chair facing a
  phone on a small stand, a window with a slatted blind (anchors for one gap between two slats: row 7), a desk fan
  (it ticks: a blade state from `t`), a bedside table where the Relief Machine can stand within her reach, an empty
  floor behind her chair where a school desk slides in (row 3) and then a whole classroom of them (row 7). Options:
  `desks` (how many school desks stand in the room and how far each has slid: 0 none, 1 the single desk, up to a
  classroom's rows; and `retract` 0-1 sending them under the bed), `bus` (0-1: a bus passes outside: its light crosses
  the blind), `fan`, `phone: 'stand' | 'pillow' | false`. Anchors: chair seat, stand top, pillow, the bed's edge seat
  beside the pillow, bedside table top, blind rect, `slatGap` rect, desk slots, the under-bed opening, `floorY`.
  `desk(g, x, y, s, opts)` is a prop of yours (moss, ink line): the small school desk, used in both rooms.
- **`classroom`** (moss; rows 1, 7, 26): the front of the room where Nora stands, rows of small desks facing her, the
  second row marked. Anchors: `front` mark, `desks[row][col] {seat, top}`, `boy` (second row).
- **`ellieKitchen`** (night; rows 4, 32, 33, 34): a kitchen at 2 a.m.: counter, window, one flat pool of light in
  `nightLit`; Ellie's mark. No brands, no fridge magnets, no clock.
- **`bunkRoom`** (plum; rows 31-32, 34): a bunk bed side-on; the wooden slats under the top mattress seen from the
  side and, in a low close framing, from below (the heel knocks them); top bunk pillow. Anchors: `top` and `bottom`
  mattress lines, `slats[]`, `heel` contact point, `topPillow`, cams `wide`, `slats`, `top`, `bottom`.
- **`familyKitchen`** (plum; rows 24-26): a table with room for a cake and five or six people round it; Nora's mark at
  the edge of the group; the place a hand can reach in from.
- **`machineSpace`** (forest; rows 11-16, 22, 27, 29, 30): a counter the machine stands on, with an edge it can tuck a
  ticket under (row 29) and room beside it for the karaoke console (row 27). Anchors: counter top line, machine
  base, console base, the under-counter slot.
- Row 26: "The laughing class gives way to a family kitchen, then an empty bedroom. The feet adjust to each floor":
  the ticket bars stand on each set's floor in turn, so `classroom`, `familyKitchen` and `bedroom` each give `floorY`
  across the frame at the same camera.

## 4. Machine and phone (`kit/machine.js`)
- **`machine`**: the Relief Machine, a character (STORY.md): a tabletop brass-and-enamel ticket printer, forest enamel
  with ochre brass. One prop function with states: `turn` (0 = three-quarter towards Nora, 1 = facing us: row 13 "The
  printer swivels towards the viewer"; and a slow rotation to its back for row 16), `arm` (`rest`, `offer` towards a
  point, `offerUs`, `tuck` under the counter (row 29), `rise` (row 35), `wait` (final take), each with `u` 0-1; a
  two-finger grip holding a ticket), `print` (0-1: the ticket slides out of the slot), `feed` (0-1: the paper waveform
  is drawn into it: row 11), `gear` (the gear seen through a window; a tooth step per drawing while the motor runs),
  `hatch` (0-1: the inspection hatch opens on one square button: row 16), `casing` (row 15: "Reveal the casing. Show
  tension rising, a tap, then release": a small spring or gauge that winds up and lets go, driven by `tension` 0-1),
  `stamp` (the seal arm comes down: rows 22-23), `shuffle` (it steps sideways on little feet: row 27), `squeak`.
  Anchors: `slot`, `tip` (the arm's grip), `ticket` rect, `hatch`, `button`, `gearWindow`, `base`.
  It is courteous: it offers, it never grabs. Sheet: the turnaround, every arm pose, at the sizes used (large in its
  own space; small on the bedside table in the bedroom wide).
- **`ticket`**: `ticket(g, x, y, s, {text: 'RELIEF', edge: 'NEGATIVE REINFORCEMENT' | null, admit: true (ONE
  ADMISSION, NO. 002), seal 0-1, price 0-1 ("One chance to find out."), flip 0-1 (to its back: a photograph drawn by a
  callback `photo(g, rect)`), rot})`; and `ticketBars(g, {xs, top, floorY | floorAt(x), ...})`: tall vertical tickets
  standing as bars across a room (rows 25-26). And `gear(g, x, y, r, {teeth, a})`: the brass gear, large (row 10: "Cut
  on the first tooth of a brass gear").
- **`phone`**: an invented phone (LOOK.md). `phone(g, x, y, s, {screen, rot, ...})` with screens:
  `recorder` (the record dot in `rec`, a live trace, the bin icon, `DELETE`, `SEND`; states: recording, stopped,
  deleted (the trace gone), `pulse` (row 27: "Her pulse flashes on the recorder")); `message` (header `ELLIE • little
  sister`; a voice-message bubble with a play / pause mark, a small trace and a progress `u`; the text bubble `Still
  awake? Can you send the boat song?`; the transcript line `How does it end again?` (row 33); an empty reply space
  (row 31); `dot` = the red dot beside Ellie's name (row 35)); `draft` (row 30: the viewer's unsent message: ruled
  lines, no words, a cursor pulsing beside `SEND`; `close` 0-1). Anchors: `screen` rect, `bin`, `send`, `del`, `dot`,
  `bubble`, `cursor`. Also `phoneStand`, and `recLight(g, x, y, r, {on})`, the record light that opens the film.
  The phone must work large (a close-up that fills the frame height) and small (on the stand in the wide).
- **`wavePaper`** (rows 6, 11): a strip of paper with an ink trace, tracked left to right: a tiny bus crosses one
  peak; the next peak turns into a wobbling fan blade; where the laugh should be, the paper stays flat (give that
  span as an anchor); and the same strip can be fed into the machine (row 11). **`tape`** (row 8): a spool of recording
  tape unwinding along a path the page gives, followed backwards.
- **`sixNotes`** (rows 13-14, 23): six note marks at the heights of the tune (`EP.SONG.step`) and an empty seventh
  slot; a dot travels across them (`u` 0-6 and beyond into the empty slot); the stamp cuts the figure off on "me"
  (row 23). No stave lines from a real score: marks on a plain line.

## 5. Research and props (`kit/research.js`)
The three studies on cream, in BDR's research look (`brain-dose/kit/bd_research.js`: use `BDR.sourceCard`, `BDR.label`,
`BDR.person`, `BDR.tag`, the type scale and `BDR.setEdge`). Exact strings and the guardrails are in STORY.md.
- **Study A** (row 9): 22 individual outlines, each a little different, arriving in a count the eye can follow; the
  same pencilled self-portrait card overlaid on changing backgrounds (three plain rooms behind one unchanged
  drawing); the word `most` as a word, never a percentage or a bar; source card A. No arrow from memory to phobia.
- **Study B** (rows 17-21): one coloured square that lights (row 17); a square lab button, held for a second; "Two
  identical screens turn around. One has a loose cable. Turn them back. From your seat, they look exactly the same"
  (row 18); source card B with room for five names (row 19); the squares, then one of them followed, repeated in two
  rows (row 19); in the top row a finger presses the button, in the lower row the square comes and goes on its own,
  neither row gets a shock (row 20); the button removed, the square held, the two groups' expectations in thought
  bubbles (row 21); the square folds into the phone's delete button (`fold` 0-1; the page gives the target rect).
  A shock is a small plain zigzag mark, never a person hurt. Squares in slate, moss, plum and burnt; the one that is
  followed is burnt.
- **Study D** (rows 27-29): the karaoke console, invented from nothing (a plain box with a small screen and a
  microphone on a hook; no logo, no song, no lyric, no real console's shape); the score display: mean accuracy on a
  0-100% axis, three bars `EXCITED 80.52%`, `NO STATEMENT 69.27%`, `ANXIOUS 52.98%`, built in the order the narration
  names the groups and then held; the small line `113 students · one song · one study`; source card D; the display
  closes and leaves the question How anxious did you feel? (no quote marks); then `No clear difference in reported
  anxiety`. One study, one task: nothing that says it works in general.
- **Books** (rows 8, 12): two spines, `SIGMUND FREUD • PSYCHOANALYSIS` and `ALFRED ADLER • TELEOLOGY`; the second
  slides into place beside the first (`u`). **Envelope** (row 12): sealed, marked `TAKE 1`; it drops out of reach of
  the desk; a latch closes (a small box or drawer with a latch).
- **Small props**: a compact camera (rows 24-25); a solo invitation (a card with one note mark); a choir poster
  ("beautifully lettered": ornament and note marks, no readable words); a birthday cake with candles (the flames are
  `line`, not ochre); a photograph frame for the ticket's back (row 23; the choir inside is Family's `crowd`, passed
  as a callback).
