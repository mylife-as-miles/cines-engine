# How We Make Films with Claude: building the picture (the team note)

Read this, `film/FILM.md` (the series engine: anchors, shots, transitions, motion helpers, art kits, tools) and the
script `design/SCRIPT.md` (every spoken line with a SCREEN note) before writing a sequence. Facts come from
`research/01–04`; never invent a number or a name on screen.

## The video

- 1920×1080, 24 fps, about 21.5 minutes (23 chapters since two were added), narrated by Gemini TTS (voice Leda). The narration is the clock:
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
