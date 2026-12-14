# How I Made One More Christmas: engine notes

How the copied engine works and what to change before the first sequence, for whoever builds the picture or the sound.
Everything here was read from the copied files, and checked by running it in this session (14 December 2026; see
"Smoke test" at the end). The earlier explainer's team note, `design/BUILD_making_of_cines_engine.md`, and the series
engine's own note, `film/FILM.md`, go further. When this note and those disagree, this note is right for this production.

## 1. The clock and the sequences

### The narration is the clock

```
audio/vo/script.json --narrate_gemini.py--> out/vo/narration.wav + audio/vo/lines.json
                     --narrate_gemini.py --words--> audio/vo/words.json   (Whisper word times, chapter per word)
node tools/film.js sync --force --> film/words.js   (window.FILM_WORDS = {words: [{w, t0, t1}]})
                                --> film/vo_env.js  (window.FILM_VOENV: loudness at 48 Hz, -50..-5 dBFS)
```

- `film/engine.js` reads those two scripts. `FILM.TOTAL` is the length of `vo_env.js` plus `END_S` (8 s), which is the end
  screen. Every frame is `FILM.renderAt(t)` at a global time `t` on that clock. Never use `Math.random` or `Date`. Use
  `FILM.rng(seed)`, `FILM.wob` or `FILM.noise1` instead.
- **Trap:** `film/words.js` and `film/vo_env.js` are still the old explainer's (total 1657.9 s). Until this production's
  narration exists and `node tools/film.js sync --force` has run, `FILM.W(...)` silently matches the old film's words.
  The tools only re-sync by themselves when `audio/vo/words.json` or `out/vo/narration.wav` is newer than its script.
- Anchors (engine.js):
  - `FILM.W('phrase')` gives the start of the first match. `W('no', 3)` gives the third match, and
    `W('no', {after: t})` the first match after `t`.
  - `FILM.Wend('phrase')` gives the spoken end of the phrase's last word, read from the loudness, because Whisper's `t1`
    runs into the pause.
  - `FILM.span(first, last)` gives `[t0, t1]` for `talk`.
  - `FILM.from(t)` gives a scoped `{W, Wend}` whose counts start at `t`. Use one per sequence.
  - Case and punctuation are ignored, and a phrase matches consecutive words.
  - A missing anchor warns `anchor not found` and returns the search start.

### A sequence file

One file per chapter: `film/seq/CNN_name.js`. The **id is its first three characters**, and `frame.js`, `strip.js` and
`export.js --only` look it up by those three. It registers itself with `FILM.seq({...})`, and its shots are drawn on the
global clock:

- `FILM.seq` takes `{id, title, chapter, from, bg, setup(), sound(S), shots}`.
- A sequence lasts from its `from` to the next sequence's `from`. The last one lasts to `FILM.TOTAL`.
- A shot is `{at, name, in, push, bg, clips, draw(c)}`, and it lasts until the next shot on the timeline.
- The first shot of the film must be at 0, or the engine warns `the first shot starts at ...`. The cold open (C00) is
  `from: 0`.

This is the smoke-test sequence. It rendered as shown in section 5, on a fake narration clock: "One More Christmas started
as a trailer. Claude drew twelve sheets. Here it is. Copy this: render a frame first."

```js
(function () {
  'use strict';
  MK.add({ t_still: 'out/media/t/still.jpg' });                         // stills: paths from the production folder
  MK.addClips({ t_film: { src: 'out/media/film/OMC_full_90s.mp4' } });  // real video, laid in after the render
  const { W, Wend } = FILM.from(FILM.W('One More Christmas'));         // anchors counted from this chapter's first words
  const { seg } = FILM;
  const T = { open: W('One More Christmas'), sheets: W('twelve sheets'), here: W('Here it is'), copy: W('Copy this'), end: Wend('first') };
  FILM.seq({
    id: 'T00', title: 'Smoke test', chapter: 'Smoke test', from: T.open,
    sound(S) { S.cue('click', T.sheets, { x: 560 }); S.cue('stamp_yes', T.sheets + 0.8, { x: 1330 }); },
    shots: [
      { at: T.open, name: 'the studio: the terminal types, a YES lands on the chair, you look on', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const t = c.t;
          const A = MK.studio(c, { shelf: true, book: true, desk: true, phones: true,
            chair: { stamp: { text: 'YES', k: seg(t, T.sheets + 0.8, T.sheets + 1.0) } },
            laptop: { screen: (q, r) => MK.term(q, r.x, r.y, r.w, r.h, { px: 40, typed: (t - T.sheets) * 30, cursor: t > T.sheets,
              lines: [{ who: 'author', text: 'twelve sheets' }, { who: 'claude', text: 'drawing them' }, { who: 'shell', text: 'ls refs/' }] }) } });
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: 'keen', look: [1, -0.3], turn: 0.4 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'Smoke test');
        } },
      { at: T.here, name: 'a moving clip on the dark monitor', in: { type: 'cut' },
        clips: [{ name: 't_film', rect: [240, 110, 1440, 810], srcIn: 30.0, audio: false }],
        draw(c) { MKB.bg(c, '#BFD9D6'); MK.clipFrame(c, c.shot.clips[0], { label: 'ONE MORE CHRISTMAS', labelPx: 48 }); } },
      { at: T.copy, name: 'a still on a cream print; Copy this', in: 'cut', push: 1.03,
        draw(c) {
          MKB.bg(c, '#E8D6F2');
          MK.screen(c.g, 't_still', 400, 90, 1120, 630, { style: 'print', zoom: 1 + 0.04 * seg(c.t, T.copy, T.end + 2) });
          MK.copyCard(c, 'Render one frame before you write ten shots.', T.copy, null);
        } },
    ],
  });
})();
```

(The test also put `name: 'OSITA MILES'` on the chair, and the YES stamp covered the name. Letter the chair only where
the film teaches whose chair it is, and stamp it elsewhere.)

- In `draw(c)`:
  - `c.t` is global time, `c.lt` is sequence-local, `c.st` is shot-local, and `c.g` is the 2D context.
  - `c.set('plain', {color})` and `c.fig('hero', {...})` draw through the kits (`kit/sets.js`, `kit/pov.js`).
  - `c.camera`, `c.reset()` and `c.screen()` set the space you draw in. `c.cache(key, fn)` keeps a static layer.
  - `c.impact(t0, d, amp)` shakes the frame. Call it before you draw.
- Motion helpers:
  - `FILM.seg(t, a, b, ease)` and `FILM.key` for timing.
  - `FILM.pop`, `FILM.popInOut`, `FILM.stamp`, `FILM.slide`, `FILM.punch` for things that move in.
  - `FILM.nod`, `FILM.breath`, `FILM.blinkAt` for the figures.
  - `MKB.slide(t, t0, d, from)` returns `{a, d, on}` and is used across the examples.
- Transitions (`in`) are `cut`, `wipe`, `slide`, `fade`, `dip`, `pop` and `iris`. The orange `wipe` goes only into
  chapter cards. Use `push` at 1 or more, never below 1.
- Sound: `S.cue(name, t, {x})` with a file name from `audio/sfx/` (174 `.flac` files), anchored to a word. Few cues, and
  each one led by the story. Music beds are central, so a sequence never adds `S.bed('music', ...)`.
- Real material: register stills with `MK.add({key: path})`, using your letter as a prefix. The real images load once,
  after every sequence (`MK.load` in `film/load.js`). A missing file warns `[mk] missing media` and draws a grey box.
- Seven sequence files to learn from are in `film/seq_examples/`:
  - `C00_cold`: full-frame clips, cut back from the first word.
  - `C07_refs`: the corkboard.
  - `C08_prompt`: the prompt document, the terminal, a take beside its prompt.
  - `C13_capcut`: the studio, `MKC.cursorTap`, a clip with its own sound.
  - `C14_cleanup`: before and after on the monitor.
  - `C15_dw_sound`: clips with `audio: true`, `fade` and `to`.
  - `C21_end`: the end card.

  They still anchor on the old narration and the old media.

### How the sequences are listed

- `film/load.js` line 6: `window.FILM_SEQUENCES = [...]` lists the file names, without `.js`, in story order. Replace
  the old list of 28 with this video's. `FILM.build()` warns `sequences out of story order` if the anchors disagree with
  this list.
- Line 21 lists the helper scripts loaded before the sequences: `engine.js`, `art.js`, `gfx.js`, `stage.js`, `fb.js`,
  `yc.js`, `told.js`, `sound.js`, `mk.js` and `mk_a.js` to `mk_j.js`.
- `film/index.html` is the player. Open it from disk; the narration drives it. `#C03` jumps to a sequence,
  `?audio=../out/mix/x.wav` plays a mix, and `L` shows the shot names.
- `film/headless.html` is the page the tools open. `tools/film.js open()` launches Chromium with Playwright and waits
  for `FILM_READY`.

## 2. The making-of graphics

### film/mk.js (global `MK`, shared: one version of each recurring thing)

**The screens** (two styles):

- `MK.screen(g, name, x, y, w, h, o)` draws a registered still.
  - `o.style 'print'` gives the cream frame, for stills, sheets and before/after pairs.
  - The default (`'monitor'`) gives the dark bezel.
  - Other options: `o.zoom` (a slow push inside), `o.fit`, `o.k` (pop), `o.label`, `o.dim`.

**Real video:**

1. Declare the clip on its shot: `clips: [{name, rect: [x, y, w, h], srcIn, audio, gain, fade, from, to}]`.
2. Name its source with `MK.addClips({name: {src}})`.
3. Draw the frame in `draw()` with `MK.clipFrame(c, clip, o)`, the dark monitor with a black screen. Or use
   `MKC.clip(c, {bezel: 'monitor'})`, which also draws a still registered under the clip's name (or `clip.poster`) inside
   the screen, so strips and frames show the picture.
4. The video is laid in after the render, on top of everything:
   - `node tools/inserts.js` writes `out/inserts.json`. It warns where a clip with `audio: true` overlaps loud narration,
     or comes within 0.25 s of it.
   - `python3 tools/inserts.py PICTURE.mp4 OUT.mp4` overlays every insert in one ffmpeg pass. Each source is scaled to
     cover its `rect` and cropped, so make the rect the source's aspect: 16:9 for the CapCut takes, which are 1920×1080
     at 24 fps.
5. On a clip shot: `in: {type: 'cut'}`, no `push`, and nothing else drawn inside the rect.
6. `audio: true` only where the voice pauses. Give the pause with `script.json` `"air"`.

**The other shared pieces:**

- **The corkboard:** `MK.cork(g, x, y, w, h, {items: [{img, x, y, w, h, rot, label, pin, k}]})`. Item positions are
  relative to the board. Its item `label` chips are 30 px, so draw your own `MK.chip` at 48 px instead. See C07.
- **The prompt document:**
  - `MK.doc(g, x, y, w, h, {title, rows, lit, done, typed, mono, k})`: rows cap at 44 px.
  - `MKB.template(g, x, y, w, rows, lit, o)`: the auteur template, rows at 30 px and the lit row at 46 px. C08 flies
    the lit heading out to 64 px (`flyHead`).
  - For reading text, use `MKC.page` (48 px body, `rows: [{t, kind 'h'|'b'|'m'|'q', lit, done, strike}]`) or
    `MKJ.page` (52 px).
- **The terminal:** `MK.term(g, x, y, w, h, {title, lines, typed, cursor, px})`, titled "Claude Code" by default.
  `MKD.term` types rows on the clock (`{rows: [{cmd|out|text, at}], t}`). `MKE.shell` types shell commands.
- **"Copy this" card:** `MK.copyCard(c, 'takeaway', t0, t1)`. An orange card that slides up into the bottom band, the
  same every time. Keep the stage above y 800 while it shows.
- **The studio room:**
  - `MK.room(c, {wall, floor, floorY})` draws the room alone.
  - `MK.studio(c, o)` stages the whole studio in one call. Its options are `shelf`, `book`, `shelfCan`, `desk`,
    `laptop: {screen(q, r)}`, `phones` (the earshot headphones), `chair` (`MK.chair`'s options), `onDesk`, `onChair`
    and `dim`.
  - It returns the anchors: `laptop` (screen rect), `chair`, `book`, `shelf`, `hero` `{x: 1730, y: 1012, s: 0.66}`.
    The layout is in `MK.STUDIO`.
  - The pieces work on their own too: `MK.desk`, `MK.laptop`, `MK.shelf`, `MK.thumb`, `MK.headphones`.
- **The author's chair:** `MK.chair(g, x, y, s, {name, stamp: {text, k}, tick, note, dim})` returns
  `{seat, back, card, top}`.
  - The author is never drawn. Their decisions land on this chair.
  - Their "Go" is `MK.cursorTap(g, x, y, t, t0, o)`, or `MKC.cursorTap(c, x, y, t0, o)`.
  - `MKD.chairStamp(g, ch, text, k)` sizes the stamp's box to a longer word.
- **The hero ("you"):** `c.fig('hero', {x, y, s, face, pose, expr, look, turn, nod, talk, blinks})`, the teal hoodie.
  - Better: `MKC.hero(c, {mood: 'smile'|'keen'|'wry'|'doubt'|'wince'|'oops'|'sober', ...})` or `MKB.hero(c, o)`. Both
    add breath and drift.
  - Poses seen in the examples: `stand`, `point`, `wave`, `think`, `hands_clasped`, `hand_mouth`.
  - The hero watches, points and reacts. The hero never does the author's acts.
- **The handbook:** `MK.book(g, x, y, s, {pages, open, left, right, base})`, the teal book with the star.
  `MK.bookGrow(g, x, y, s, pages, k)` is the "one page thicker" beat.
- **Also:**
  - `MK.withheld(g, x, y, w, h, {label})`: material that may not be shown. A frosted card with a padlock; defined in
    `mk_b.js`.
  - `MK.agent` / `MK.reviewer`: agents and reviewers as small Claude Code windows, never faces.
  - `MK.chip` and `MK.nameChip`: names of things in upper case.
  - `MK.bigText`, `MK.titleLockup`, `MK.filmCan`, `MK.star`, `MK.tickMark`, `MK.text`, `MK.rr`.
  - `STAGE.chapterCard(c, t0, t1, title)` in `fb.js`: a chapter card at each chapter's start, held 1.5 to 2 s.

### film/mk_a.js ... mk_j.js (each earlier team member's helpers, one namespace each)

| File | Namespace | Built for | Useful here |
| --- | --- | --- | --- |
| `mk_a.js` | `MKA` | C00–C04 (opening, hook, engine, recipe) | `MKA.openingRoom` (the opening's room, chair, desk, you), `MKA.title` (title lands), `MKA.clipStill` (full-frame clip with its still), `MKA.poster`, `MKA.counter` (rolling numbers), `MKA.code`, `MKA.clipboard`, `MKA.sheet`, `MKA.wave`, `MKA.git`, `MKA.machine`, `MKA.plug`, `MKA.lockbox`, `MKA.icon` |
| `mk_b.js` | `MKB` | C05–C10 (live-action film: refs, prompt, takes, edit) | `MKB.bg`, `MKB.hero`, `MKB.slide`, `MKB.photo` (still as a print: `rot`, `crop`, `border`), `MKB.monitor`/`MKB.clip`, `MKB.template`, `MKB.text`/`MKB.wrap`/`MKB.fit`, `MKB.icon` (camera, check, cross, lock, coin, ...), `MKB.ticks`, `MKB.equals`, `MKB.meter`, `MKB.options`, `MKB.withheld` (= `MK.withheld`) |
| `mk_c.js` | `MKC` | C11–C16 (cartoon film: look, CapCut takes, clean-up, sound) | `MKC.hero` + `MKC.MOODS`, `MKC.clip` (frame + poster still), `MKC.still`, `MKC.page`, `MKC.note`, `MKC.ring`/`MKC.arrow` (drawn on), `MKC.wave`, `MKC.roll` (piano roll), `MKC.meter`, `MKC.litChip`, `MKC.cursorTap`, `MKC.authorChair`, `MKC.pair` |
| `mk_d.js` | `MKD` | C17–C21 (listening, agents, shortfalls, cost, end card) | `MKD.term` (rows typed on the clock), `MKD.wave`/`MKD.envWave` (the narration's own loudness), `MKD.card`, `MKD.receipt`, `MKD.goCard`, `MKD.chairStamp`, `MKD.titleLines`, `MKD.prose` (lit word spans), `MKD.chapter(id)` (old chapter starts: replace) |
| `mk_e.js` | `MKE` | B01 (a documentary built in Blender) | `MKE.frame` (crop a render into a print), `MKE.shell`, `MKE.note` (the author's words with a tail to the chair), `MKE.step` (recipe step clipboard), `MKE.stopwatch`, `MKE.prints`, `MKE.chart`, `MKE.filmStrip` |
| `mk_f.js` | `MKF` | G01 (a game trailer in code) | `MKF.rail` (a step rail), `MKF.ruler`/`MKF.take` (narration takes on a ruler), `MKF.lane*` (mix lanes), `MKF.slate`, `MKF.filmNote`/`MKF.verdictNote`, `MKF.pic` |
| `mk_g.js` | `MKG` | F01 (animated shorts made in code) | `MKG.print`, `MKG.page` (a screenplay as bars), `MKG.reel` (voice takes), `MKG.mixer`, `MKG.calendar`, `MKG.strip`, `MKG.stamp`, `MKG.trace` |
| `mk_h.js` | `MKH` | Y01 (the narrated story series) | `MKH.print`, `MKH.badge` (a video's length), `MKH.audioFile`, `MKH.clock`, `MKH.tag` (a word tag on a tick), `MKH.codeMap`, `MKH.cabinet`, `MKH.scissors` |
| `mk_i.js` | `MKI` | M01 (motion graphics) | `MKI.text` (never under 48 px), `MKI.slideIn`, `MKI.print`, `MKI.browser`, `MKI.phone`, `MKI.wave`, `MKI.upscaler`, `MKI.dataCard`, `MKI.checker`/`MKI.layer` |
| `mk_j.js` | `MKJ` | V01 (teach Claude a style from a video) | `MKJ.sheet`/`MKJ.blank` (a contact sheet), `MKJ.fileCard`, `MKJ.page`, `MKJ.swatch`/`MKJ.dropper`, `MKJ.strip`, `MKJ.frameCard` (someone else's frame, frosted), `MKJ.box`, `MKJ.drawer`, `MKJ.lapCam` |

For a new chapter's own helpers, add one file, `film/mk_k.js` with `MKK`, and add it to `load.js` line 21. You may
also reuse a helper above, but never redraw a standard piece.

### The round-2 standards (keep them)

- **One studio.** `MK.studio` / `MK.room`. The end card uses the same wall.
- **One author's chair.** `MK.chair`: the author's decisions land on it. A "Go" is `MK.cursorTap`, never the hero's
  hand. Osita is named by the voice and never drawn.
- **One terminal rule.** `MK.term` marks who is speaking:
  - `>` in yellow is only the author's typed words: `{who: 'author'}` or `'> ...'`.
  - The orange `●` is Claude: `{who: 'claude'}`.
  - `$` is a shell command: `{who: 'shell'}`.
  - `└` is a command's output: `{who: 'out'}`.
  - Claude is the terminal or the laptop, never a face.
- **Screens.** Moving clips play on the dark-bezel monitor (`MK.clipFrame` / `MKC.clip`, `bezel: 'monitor'`). Stills,
  sheets and before/after pairs are cream prints (`MK.screen(..., {style: 'print'})`, `MKB.photo`, `MKG.print`).
- **Text.**
  - Titles are 64 px or more, and every other line 48 px or more.
  - Mono code may be 34 px if the line that matters is lit or enlarged.
  - Keep text 60 px clear of every frame edge.
  - Several helpers default under 48 px; pass a bigger size:
    - `MK.clipFrame`: `labelPx` (default 34).
    - `MK.screen`: `labelPx` (default 34).
    - `MK.chip`: `px` (default 40).
    - `MK.cork` labels: fixed at 30 px, so draw your own chips.
- **Text never before the voice.** A word, label or number appears at or after the word that names it (`W(...)`, not
  `W(...) - 0.5`). The screen names, labels and counts. It never prints the narration's sentence.
- **Pace.**
  - Something changes every 4 to 8 s, with a slow push on every still shot.
  - The hero breathes and blinks, and looks at what the voice names.
  - Use about 6 pops a chapter. Small things slide, drop or fade in.
- **Names.** No source credits or citation tags on screen. Naming text is fine: titles, sheet names, prompt section
  names.

## 3. The tools (run from the production folder)

| Job | Command | State here |
| --- | --- | --- |
| Narration | `uv run --no-project --with soundfile --with librosa python tools/narrate_gemini.py [--only C03] [--force] [--lead 4]` | System `python3` lacks `soundfile` and `librosa`; this `uv` line works. It reads `audio/vo/script.json`: `{voice: 'Leda', style, lead_s, air: {C03: [[t, s]]}, lines: [{id: 'C01_01', chapter: 1, text, say?, pause_after}]}`. It sends one Gemini TTS request per chapter (`gemini-3.8-flash-tts`, the key from the network secret) to `out/vo/chapters/C01.wav`. Chapters already there are never re-sent without `--force`. It writes `out/vo/narration.wav` and `audio/vo/lines.json`. It is a paid call, so the author's go comes first. |
| Word times | `uv run --no-project --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match --with torch --with transformers --with librosa --with soundfile python tools/narrate_gemini.py --words [--only C03]` | `python3 -c 'import transformers'` fails here (no `transformers`, `torch`, `librosa`, `soundfile`, `scipy`). This `uv` line works: torch 2.15.0+cpu, transformers 5.27.1, `openai/whisper-small.en` downloaded from Hugging Face in seconds. It writes `audio/vo/words.json` with the script's spellings put back. `tools/whisper_words.py` is a separate checker (`python whisper_words.py MODEL OUT.json full NARRATION.wav`). |
| Clock | `node tools/film.js sync --force` | Rebuilds `film/words.js` and `film/vo_env.js`. Run it after every narration or word-time change. |
| One frame | `node tools/frame.js C01 3.5 out/style_C01.png` (sequence-local seconds), `node tools/frame.js ALL 27.8 out/f.png`, or `node tools/frame.js ALL w:twelve_sheets+1.5 out/f.png` (a word anchor; `_` for spaces, `#n` for the n-th match) | About 1 s. Needs at least one sequence in `film/seq/` listed in `load.js`. With none it crashes: `Cannot read properties of undefined (reading 'seq')`. |
| A style frame from an HTML page | `node tools/shoot.js src/SHEET_cast.html out/sheet_cast.png 1920 1080` | Works. The page must set `window.FRAME_READY = true`. |
| Strip / contact sheet | `node tools/strip.js C01 1 out/strip_C01.jpg` (or `ALL`, or a range like `120-140`; columns as a 4th argument) | Tiles every 1 s, labelled with time, sequence, word and shot. Prints ms per frame (20 ms here), the shot list, stand-ins and warnings. Read the image yourself. |
| A stretch or the film | `node tools/export.js out/omc_picture.mp4 --workers 3 --crf 18 --maxrate 12M --no-audio`, with `--from`, `--to`, `--only C03,C04`, `--scale 0.5` | 11 s took 9 s with 2 workers. Without `--no-audio` it muxes `--audio` (default `out/vo/narration.wav`). `--no-join` keeps `out/export_tmp/seg_*.mp4`. Pass the output name: the default is the old `out/youve_changed.mp4`. |
| Clip inserts | `node tools/inserts.js` then `python3 tools/inserts.py out/omc_picture.mp4 out/omc_picture_inserts.mp4 --crf 18 --maxrate 12M` | Works with system `python3` and ffmpeg 6.1.1. **The picture must start at 0:** `inserts.py` reads inserts on the global clock, so a picture made with `--from 7` gets none ("no inserts in this span; copied"). For a fix late in the film, see `tools/finish_v2.sh` (re-render from a keyframe, join with `-c copy`, then insert). |
| Cue sheet | `node tools/cuesheet.js` | Writes `out/cuesheet.json`: every `S.cue`/`S.bed`/`S.duck`/`S.silence` on the clock, each with its nearest spoken word. |
| Mix | `uv run tools/build_mix.py --name omc_mix` (inline deps numpy, scipy, soundfile) | Writes `out/mix/omc_mix.wav` and stems. Its inputs: `out/vo/narration.wav`, `audio/vo/words.json` + `lines.json`, `out/cuesheet.json`, `out/inserts.json`, plus **`audio/sound_map.json`** (`mix` settings, `beds.music.timeline` by chapter anchors `{ch}` / `{ch, at}`, and every cue name mapped to an `audio/sfx` file with `rel_db`), **`audio/score_plan.json`** and **`audio/score/bars.json`** (from `tools/score_prep.py`, which shifts `audio/score/T*.mp3` with ffmpeg's rubberband). None of these were copied; see section 4. Then run `uv run tools/check_mix.py --name omc_mix` and use earshot. |
| Mux | `ffmpeg -i out/omc_picture_inserts.mp4 -i out/mix/omc_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart out/omc_1080p.mp4` | |

Installed here: Node 22.23, Playwright 1.63 with its Chromium (no `playwright install`), ffmpeg 6.1.1 (with rubberband
and ebur128), ImageMagick `convert`, `uv`, system Python 3.13 with numpy only. The docstrings' interpreter,
`/root/leonxlnx/earshot/.venv/bin/python`, does not exist here; use the `uv` lines above.

## 4. What still points at the old production

| Where | What to change |
| --- | --- |
| `film/words.js`, `film/vo_env.js` | The old narration's clock (1657.9 s). Regenerate with `node tools/film.js sync --force` once `audio/vo/words.json` and `out/vo/narration.wav` exist. |
| `film/load.js` line 6 | `FILM_SEQUENCES`: the old 28 chapters (`C00_cold` ... `C21_end`). Replace with this video's. |
| `film/mk.js` line 57 `MK.MEDIA` | Old stills (`woh_*`, `dw_*` in `out/media/`; `ref_*` in `../../ai-film/d-word/refs` and `the-weight-of-heaven/refs`). With `a_th_*` below, they log 24 `missing media` warnings on every run. Empty it, or point it at this film. |
| `film/mk.js` lines 553–560 `MK.STUDIO.thumbs`, `a_th_*` | The shelf's thumbnails of the old merged films (`out/media/a/c03_thumb_*.jpg`). They draw grey today. Pass `shelf: {thumbs: [...]}` or change the defaults. |
| `film/mk.js` line 497 `MK.titleLockup` (and `halfW`), `film/mk_d.js` line 360 `MKD.titleLines`, `MKA.title` | "HOW WE MAKE FILMS / WITH CLAUDE" and the cines-engine chip. Use this video's title. |
| `film/mk.js` line 403 `MK.filmCan`, line 510 `MK.agentFaces` | The can's default label "CUT 32 · 5:15"; the six agent roles of Seven Days of No. |
| `film/mk_d.js` line 303 `CH` / `MKD.chapter` | The start phrases of old chapters C17–C21. |
| `film/index.html` lines 6, 43; `film/headless.html` line 1 | Titles still read "Firstborn in an African Home". |
| `tools/media/a.sh` ... `j.sh` | All ten cut stills and clips from the old films into `out/media/<x>/`: `../../ai-film/d-word`, `../../ai-film/the-weight-of-heaven` (neither is checked out on this branch), and `git show origin/main:` paths (claude-film, claude-youtube, `.claude/skills`). Replace each with this film's media script, using these sources: `../../ai-film/one-more-christmas/` (`refs/` and `refs/clean/` the twelve sheets, `prompts/` and `prompts/refs/`, `design/boards/refs_all12.jpg`, `source/frames/`, `source/capcut_refs/`, `source/sheet_refs/`) and the renders already in `out/media/film/` (`OMC_full_90s.mp4`, `OMC_beat1_before_recut.mp4`, `B1_clip*_raw.mp4`, `B2_clip*_raw.mp4`, `score_beat1.wav`, `score_beat2.wav`). |
| Old films' `out/` folders | `C00`, `C13`–`C15` and `make_captions.py` point at `../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4` and `../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4` (renders, never in git). This film's renders are in `out/media/film/` (git-ignored); keep every source path relative to the production folder. |
| Chapter lists | `FILM_SEQUENCES` (load.js), `MKD.chapter`'s `CH`, `audio/sound_map.json` `beds.music.timeline` (by chapter id), `publish/chapters.txt` (from `make_captions.py`). |
| Score and sound map (not copied) | `audio/score/` is empty, and there is no `audio/sound_map.json`, `audio/score_plan.json` or `audio/score/bars.json`. Either take the series' Lyria takes and map with `git show origin/main:claude-youtube/making-of-cines-engine/audio/{sound_map.json,score_plan.json,score/T1.mp3,...,score/check.json}`, re-chaptering the music timeline. Or plan this video's own music. `tools/lyria.py` generates takes, but it is paid, so ask first. Keep the cue-name entries of the old `sound_map.json`: they map every `audio/sfx` file. |
| `tools/build_mix.py` line 368, `tools/export.js` line 14, `tools/make_captions.py` lines 42–50 and 125–128, `tools/cuesheet.js` line 11, `tools/thumbs.js`, `tools/cues_draft.py`, `tools/finish_v2.sh` | Defaults and lists from the old videos: `making_mix`, `out/youve_changed.mp4`, the D-Word's `CLIP_LINES`, `publish/how_we_make_films.en.*`, "I Told One Person", thumbnails drawn from `woh_*`/`dw_*`, `out/v2/...`. |

## 5. Smoke test (14 December 2026)

**In the production folder:** `node tools/frame.js ALL 5 <png>` crashes, because `film/seq/` is empty. This is
expected; it needs one listed sequence.

**In a full copy** at
`/tmp/claude-0/-home-user-cines-engine/9e10d1bd-6a97-50af-b7db-8554dedf1065/scratchpad/engine_test/prod`, with a fake
15 s narration and words, the sequence above in `film/seq/T00_smoke.js`, and `load.js` listing only `T00_smoke`, every
step worked:

```
node tools/film.js sync --force                    # words.js rebuilt, vo_env.js rebuilt
node tools/frame.js T00 0.3 /tmp/claude-0/-home-user-cines-engine/9e10d1bd-6a97-50af-b7db-8554dedf1065/scratchpad/engine_test/T00_studio.png
node tools/frame.js ALL w:twelve_sheets+1.5 .../engine_test/T00_stamp.png   # also T00_clip.png, T00_print.png
node tools/strip.js T00 1 .../engine_test/strip_T00.jpg                     # 23 frames, 20 ms a frame
node tools/cuesheet.js && node tools/inserts.js                             # 2 cues; 1 insert
node tools/export.js out/test_picture.mp4 --to 11 --workers 2 --crf 20 --no-audio
python3 tools/inserts.py out/test_picture.mp4 out/test_inserts.mp4 --crf 20  # the film laid into the monitor
```

- The example `film/seq_examples/C08_prompt.js` also rendered against the real page, on the old clock, using
  `node .../engine_test/scripts/example_frame.js <production> film/seq_examples/C08_prompt.js "pasted unchanged" 1.2 <png>`.
  Its 54 missing old stills drew as grey squares.
- `narrate_gemini.py`'s join (with no TTS request) and `--words` (Whisper) both ran through `uv` on test audio.
- Nothing needs installing for the picture. For the sound, use the `uv` lines in section 3.
