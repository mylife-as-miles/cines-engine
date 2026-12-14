# How We Make Films with Claude: building the picture (the team note)

Read this, `film/FILM.md` (the series engine: anchors, shots, transitions, motion helpers, art kits, tools) and the
script `design/SCRIPT.md` (every spoken line with a SCREEN note) before writing a sequence. Facts come from
`research/01–04`; never invent a number or a name on screen.

## The video

- 1920×1080, 24 fps, about 27.5 minutes (27 chapters: two added on 3 December, four on 4 December), narrated by Gemini TTS (voice Leda). The narration is the clock:
  `out/vo/narration.wav`, word times `audio/vo/words.json` → `film/words.js`, loudness `film/vo_env.js`. The first 12 s are
  silence: the cold open (C00) plays there. An 8 s end screen follows the last word (the engine's END_S).
- The look: the series' flat cartoon (the kits `kit/pov.js`, `kit/sets.js`; the engine `film/`), with the films' real
  material shown inside it: stills, reference sheets, prompts, commands, waveforms, and real video clips. Style frames
  the author saw: `out/STYLE_board.jpg` (made by `design/S01_style_frames.js`): A the studio (a real take on a big
  screen, a Claude Code terminal, the hero), B the corkboard of real reference sheets, C the auteur prompt as a document
  beside the take it made.
- Who is on screen: the series hero (`hero`, teal hoodie) is the film-maker the viewer follows: "you", never drawn as
  the author. Osita Miles is named by the voice and never drawn. Claude is the terminal window (`MK.term`, titled
  "Claude Code") or a laptop screen, never a character with a face and never Anthropic's logo. Other kit faces
  (`friend`, `coworker`, `boss`, `heroine`, ...) may play reviewers, critics and agents.

## Sequences and owners

One file per chapter, `film/seq/CNN_<name>.js`, id `CNN` (the first three characters), in this order (`film/load.js`).
Each sequence starts at its chapter's first spoken word (`FILM.from(...)` on a phrase from that chapter's first line),
except C00, which starts at 0.

| Owner | Sequences | Helpers file | Media script |
| --- | --- | --- | --- |
| A | C00 cold open, C01 hook, C02 what you'll get, C03 what cines-engine is, C04 build your own | `film/mk_a.js` | `tools/media/a.sh` |
| B | C05 the Weight of Heaven story, C06 look and camera, C07 references, C08 the auteur prompt, C09 generating the takes, C10 edit, grade, sound | `film/mk_b.js` | `tools/media/b.sh` |
| C | C11 the D-Word story, C12 2D look and references, C13 takes in CapCut, C14 the free clean-up, C15 sound for the D-Word, C16 the voice experiment | `film/mk_c.js` | `tools/media/c.sh` |
| D | C17 how Claude listens, C18 skills, agents, reviews, C19 where it falls short, C20 cost and what we'd keep, C21 end card | `film/mk_d.js` | `tools/media/d.sh` |
| E | B01 a documentary built in Blender (added 3 December; plays after C16; script `design/SCRIPT_C22.md`) | `film/mk_e.js` | `tools/media/e.sh` |
| F | G01 a game trailer in code (added 3 December; plays after B01; script `design/SCRIPT_C23.md`) | `film/mk_f.js` | `tools/media/f.sh` |
| G | F01 animated shorts made in code (added 4 December; plays after G01; script `design/SCRIPT_C24.md`) | `film/mk_g.js` | `tools/media/g.sh` |
| H | Y01 a narrated story series (added 4 December; after F01; `design/SCRIPT_C25.md`) | `film/mk_h.js` | `tools/media/h.sh` |
| I | M01 motion graphics (added 4 December; after Y01; `design/SCRIPT_C26.md`) | `film/mk_i.js` | `tools/media/i.sh` |
| J | V01 teach Claude a style from a video (added 4 December; after M01, before C17; `design/SCRIPT_C27.md`) | `film/mk_j.js` | `tools/media/j.sh` |

Edit only your own files. `film/mk.js` (shared: `MK.screen`, `MK.doc`, `MK.cork`, `MK.term`, `MK.chip`, `MK.bigText`,
`MK.clipFrame`) and the engine are shared: if you need a change there, say so in your report instead of editing.
Your helpers go in your `film/mk_<x>.js` under a namespace (`MKA`, `MKB`, `MKC`, `MKD`).

## Media (real material)

- Stills and clips made from the films go in `out/media/<x>/` (git-ignored). Write every command that makes them into
  your `tools/media/<x>.sh` (ffmpeg, run from the production folder), so the build can be redone from git.
- Register stills at the top of your sequence file: `MK.add({ b_fleet: 'out/media/b/fleet.jpg' })` (paths from the
  production folder; committed sheets can be read in place, e.g. `'../../ai-film/d-word/refs/C01_stan_sheet.png'`).
  Use names prefixed with your letter so nobody collides.
- Sources: the D-Word final `../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4` (8:44); The Weight of Heaven
  `../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4` (5:15, 992×432) and its takes in `out/takes/`;
  reference sheets in each film's `refs/`; prompts in `prompts/`; boards in `design/boards/`; the grade board
  `grade/look_board.jpg`. The research files list the best moments with times.
- **Never on screen**: frames from other people's films (Villeneuve, The Odyssey, StillsLab or FrameThrower frames, the
  `*_study.jpg` sheets), the illustrator-signed style pictures (`out/review/style_test/`), any source credit or citation
  tag. Naming text is fine: a film title under a screen, a sheet's name, a prompt's section names (the author's choice).
- The Weight of Heaven's Lyria song and string theme are never heard: its clips play picture only (`audio: false`).
  The D-Word's clips may keep their own sound, strong language included (the author's choice).

## Real video clips

Declare a clip on its shot and draw its frame; `tools/inserts.js` lists the inserts and `tools/inserts.py` lays the
video in after the render:

```js
MK.addClips({ c_finger: { src: '../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4' } });
{ at: T.x, name: 'the finger', clips: [{ name: 'c_finger', rect: [160, 120, 1600, 900], srcIn: 83.0, audio: true, gain: -4 }],
  draw(c) { c.set('plain', { color: '#2B2F36' }); MK.clipFrame(c, c.shot.clips[0]); } }
```

- A clip plays for its whole shot (or `from`/`to` seconds within it). No `push` and no transition on a clip shot
  (`in: { type: 'cut' }`); keep other graphics outside its rect, since the video lands on top of everything.
- `audio: true` plays the clip's own sound in the mix (only where the voice pauses: the cold open, a deliberate beat such
  as Stan's "Fuck you both." in C13); otherwise leave it false.
- Rects use the source's aspect (16:9 for the D-Word; 2.30:1 for The Weight of Heaven, e.g. 1380×600).

## The rules the series learnt (film/FILM.md "Budgets"; the reviews)

- Every shot's `at` is a word anchor (`W('phrase')`, `Wend(...)`, `FILM.span`); never a typed number where a word exists.
  Anchor on unique phrases from the script; check `node tools/strip.js CNN 1` for "missing anchor" warnings.
- Something changes every 4–8 s; nothing frozen (a slow push on every still shot, the hero breathes and blinks).
- The voice tells; the screen names, labels, counts and shows. Never put the narration's sentence on screen.
- Text must read on a phone: titles 64 px or more, other lines 48 px or more (mono code lines may be 34 px when the
  point is "this is real code", but the line that matters is lit or enlarged). Keep 60 px clear of the frame edges.
- About 6 pops per owner (story beats only); small things slide, drop or fade in.
- Eyelines: the hero looks at what the voice is talking about (`look`, `turn`, `lookAt`).
- Chapter cards in empty space, held 1.5–2 s, at each chapter start (the chapter title from the script).
- A "Copy this" line ends most chapters: show it with `MK.copyCard(c, '<the takeaway, short>', W('Copy this'), tEnd)`
  (shared, the same orange card every time, so the viewer learns it; it lives in the bottom band, so stage above y 800).
- Chapter titles: `STAGE.chapterCard(c, t0, t1, 'The auteur prompt')` at the chapter's start, held 1.5–2 s.

## Standards (round 2)

The whole-film review (`design/REVIEW_round1_r_whole.md`, findings 2 to 6, 13, 14, 15) found each owner drawing the same
things differently. There is now one version of each in `film/mk.js` (the list and the terminal convention are also at the
top of that file). Use these; do not draw your own room, chair, book, can, title, terminal marks or agent windows.
`MKA.studio/desk/laptop/headphones/book/shelf/star/title` and `MKD.studio/chair/book/filmCan/headphones/laptop/agent` are
now thin calls to them.

### The rules

- **The hero never performs the author's acts.** The hero is "you": they watch, point and react. Osita is never drawn.
- **The author's decisions land on the author's chair** (`MK.chair`): the YES stamp, a note, the sign-off. A "Go" is tapped
  by a cursor (`MK.cursorTap`), never by the hero's hand. The chair carries "OSITA MILES" on its back where the viewer must
  learn whose it is (C05) and once more at C17's opening; B's teal and orange chairs stay for C06's two directors only.
- **The terminal's mark says who speaks**: `>` (yellow, the whole line) only for words the author typed; an orange bullet
  `●` for what Claude does or says; `$` (grey-green mark) for a shell command; `└` (grey, indented) for a command's output.
- **Screens**: a moving clip plays on the dark-bezel monitor on the chapter's background; a still, a sheet or a
  before/after pair is a cream-framed print. Keep the dark slate for one or two beats a chapter where the clip is the point.
- **One studio**: A's room (cream panelled wall, dado rail, plank floor) with D's furniture. The end card uses the same wall.
- **One book**: A's upright teal handbook with the star. It grows the same way every time (`MK.bookGrow`): 6 pages at C03,
  6 to 9 at C04's end, 0 to 9 over C18's git log, 9 at C19, 9 to 12 at C20's end, 12 at C21.
- **One film can**: B's, labelled "CUT 32 · 5:15". It sits on the studio shelf only from C10 on (`shelfCan: true`).
- **One title lock-up**: A's opening title; C21's end card uses it, scaled to end by x = 640.
- **Not shown**: material we may not show is `MK.withheld` (a frosted card with a padlock and a 48 px label), never grey blanks or hatching.
- **Agents and reviewers are Claude**, so they are drawn as small Claude Code windows (`MK.agent`, `MK.reviewer`: a dark window,
  orange ● rows, a teal role chip; reviewers have a violet title bar and their score above), never as faces or kit figures
  (whole-film review, round 2). `MK.REVIEWERS` and `MK.agentFaces` only key the windows; never pass them to `c.fig`.
- **Chips**: upper case for names of things (films, studios, productions, agents' roles): `MK.nameChip` or `o.upper: true`.
  Descriptions, numbers, code, branch and file names, and names their makers write in lower case (cines-engine, earshot)
  keep their case.

### The helpers

| Helper | What it is for |
| --- | --- |
| `MK.room(c, o)` | the studio's room alone (A's): `o.wall`, `o.floor`, `o.floorY` (905). Returns `{floorY}` |
| `MK.studio(c, o)` | the studio staged in one call: the room plus, each on its option (`true` for its place, an object to move or change it), `shelf` (A's shelf with the merged films' thumbnails, top left, clear of the chapter cards; `shelf.thumbs`), `shelfCan` (the film can, C10 on; `canLabel`), `book` (`{pages, s}` on the shelf), `desk`, `laptop` (D's size 600 x 375; `laptop.screen(g, r)`), `phones` (the earshot headphones on the desk; `cable`), `chair` (`MK.chair`'s options), `onDesk(g, A)`, `onChair(g, ch)`, `dim`. Returns the anchors: `laptop` (screen rect), `phones`, `chair`, `shelf`, `can`, `book`, `hero` ({1730, 1012, s 0.66}). Layout in `MK.STUDIO` |
| `MK.desk(g, x, y, w, floorY, o)`, `MK.laptop(g, cx, deskY, sw, o)`, `MK.shelf(g, x, y, w)`, `MK.thumb(g, img, x, shelfY, w, h)`, `MK.headphones(g, x, y, s, o)` | the studio's pieces on their own (A's drawings). `MK.laptop`: `o.sh` (16:9 by default), `o.content(g, r)`, `o.bg`; returns the screen rect. `MK.headphones`: `o.anchor 'top'` (y is the band's top), `o.label` with `o.labelAt 'above'`, `o.cable [x, y]`, `o.rot` |
| `MK.chair(g, x, y, s, o)` | the author's chair (D's black director's chair), feet at (x, y), s 1 = 600 px tall: `o.name` ("OSITA MILES"), `o.tick` 0..1 (the sign-off), `o.stamp {text: 'YES', k}`, `o.note` 0..1 (a note drops onto the seat), `o.dim`. Returns `{seat, back, card, top, x, y, s}`: `card` is where a card or note lands on the seat |
| `MK.cursorTap(g, x, y, t, t0, o)` | the author's Go: a cursor glides in (from `t0 - o.lead`, 0.7 s), taps at t0 with a press and a ripple, leaves after `o.hold` (1.4 s). Returns `{tapped, k}` |
| `MK.book(g, x, y, s, o)` | the handbook: `o.pages` (thickness), `o.open` 0..1 with `o.left/o.right(g, x, y, w, h)`, `o.color`, `o.base` (y is the surface it stands on). Returns `{top, bottom, left, right}` |
| `MK.bookGrow(g, x, y, s, pages, k, o)` | "one page thicker", C04's beat: k 0..1 adds three pages with a bounce while a star rises |
| `MK.filmCan(g, x, y, s, o)` | B's can: `o.label` (default "CUT 32 · 5:15"), `o.lid` (1 closed), `o.reel`, `o.base` |
| `MK.titleLockup(g, x, y, s, o)` | the title (capitals, WITH CLAUDE in yellow, the cines-engine chip; `o.chip false`); `MK.titleLockup.halfW(g)` its half-width at s 1 |
| `MK.term(g, x, y, w, h, o)` | the Claude Code window. Lines: `{who: 'author'\|'claude'\|'shell'\|'out', text, color, lit}` (text may hold `\n`), or strings: `'> ...'` the author, `'$ ...'` a shell command, `'● ...'` Claude, anything else plain. `o.claudeDefault: true` reads old `'> '` strings as Claude's. `MKD.term` rows take `{who, text, at}` too. `MK.termRow` draws one row |
| `MK.clipFrame(c, clip, o)`, `MK.screen(g, name, x, y, w, h, o)` | `o.style 'monitor'` (the dark bezel, the default: moving clips) or `'print'` (the cream frame: stills, sheets, before/after pairs) |
| `MK.agentFaces`, `MK.agent(g, who, x, y, r, role, o)`, `MK.REVIEWERS`, `MK.reviewer(g, who, x, y, s, o)` | the cast: six agents `{who, role}` (characters, sets, engine, sound, packaging, thumbnails), each a small Claude Code window (about 2.2r by 1.8r) with its role on a teal chip (upper case); three fresh reviewers (violet title bar); `MK.reviewer` adds `o.score` on a chip (green at or over `o.bar` 7.5, orange under) |
| `MK.chip(..., {upper})`, `MK.nameChip(g, text, x, y, o)` | chip case (above) |
| `MK.star`, `MK.tickMark`, `MK.rr`, `MK.fs`, `MK.line`, `MK.text` | the small pieces the standards are drawn with |

## Sound in your sequences

Name effects with `S.cue('<name>', t)` from the library in `audio/sfx/` (file names without .flac: `click`, `ding`,
`page_flip`, `card_land_1`, `pop`, `typing`, ...), anchored to words; few and story-led (a stamp, a ding on a verdict, a
page flip). Music beds and the mix are done centrally; do not add `S.bed('music', ...)`.

## Checking your work

- `node tools/strip.js CNN 1 out/strip_CNN.jpg` (contact sheet every second, warnings) and `node tools/frame.js ALL
  <s|w:word> out/x.png` for a frame. Look at the strips yourself (Read the image) and at a few frames full size.
- Before you report: no warnings for your sequences, no placeholder art, nothing cut by the frame edge, every text
  legible at 480 px wide, the real media present (a missing image draws as a grey box).
- Render times: one frame takes about 0.25 s; a strip of a 60 s chapter about 20 s.

## Your report

Shots per sequence, the strip paths, the media you made (and their commands in your script), any shared-file change you
need, and what you were unsure of.
