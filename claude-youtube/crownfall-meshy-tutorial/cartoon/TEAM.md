# TEAM: "How we made Crownfall's armies with Meshy" (cartoon cut, 132.04 s)

Style = the making-of explainer (`../../making-of-cines-engine`): flat-cartoon kit, the teal-hoodie hero, the studio,
real clips on dark monitors, cream prints, chips, cards, the terminal. Template: `film/seq_making_of_examples/G01_game.js`.
The engine contract is `film/FILM.md`. Narration is fixed (do not re-voice). Deadline: sequences on disk by **07:14 UTC**.

## Who writes what
| File | Lines | Spans (s) |
|---|---|---|
| `film/seq/T1_intro.js` (lead) | L1 L2 L3 | 0.00 – 47.50 |
| `film/seq/T2_build.js` | L4 L5 L6 | 47.50 – 87.50 |
| `film/seq/T3_game.js` | L7 L8 L9 | 87.50 – 132.04 (end) |

Line texts: `audio/vo/script.json`. Word times (`FILM.W`) are spread evenly inside each line (no Whisper), so they are
good to ~0.3 s. Anchor each sequence's `from` and shots to words of YOUR lines only.

## A sequence (copy this shape)
```js
(function () {
  'use strict';
  const START = FILM.W('Step four');                 // a unique phrase at the start of your first line (T2: 'Step four', T3: first words of L7)
  const { W, Wend } = FILM.from(START);              // W('phrase') = first match after START (global seconds)
  const { seg, clamp, lerp } = FILM;                 // seg(t, t0, t1, 'outCubic') -> 0..1
  const C = MKF.C;                                   // INK TEAL TEAL_D ORANGE CREAM PAPER RED GREEN GOLD SLATE VIOLET GREY
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  MK.addClips({ kv_turn: { src: 'media/tt/korvenia-k-turntable.mp4', loop: true } });   // loop: true for the 3 s turntables
  MK.add({ kv_line: 'media/st/korvenia-lineup.jpg' });                                   // stills (cream prints)
  const T = { a: START, rig: W('auto-rig'), hand: W('hand bones') };
  FILM.seq({
    id: 'T2', title: 'The rig', chapter: 'The rig', from: T.a,          // id = first 2-3 chars of the file name
    shots: [
      { at: T.a, name: 'card', in: { type: 'wipe', dir: 'right' }, push: 1.03,
        draw(c) { MKD.bg(c, '#F4C98E'); STAGE.chapterCard(c, T.a + 0.05, T.a + 1.8, 'Step 4 · The rig');
                  hero(c, { x: 1500, y: 1040, pose: 'point', look: [-1, -0.2] }); } },
      // a REAL CLIP on a dark monitor. NO push and NO `in` transition on a clip shot; keep graphics off its rect.
      { at: T.rig, name: 'turntable', clips: [{ name: 'kv_turn', rect: [120, 140, 1120, 630], srcIn: 0 }],
        draw(c) { const g = c.g; MKD.bg(c, '#CFE3E6');
                  MK.clipFrame(c, c.shot.clips[0], { label: 'meshy auto-rig · 24 bones' });   // bezel + dark placeholder; video laid in after render
                  hero(c, { x: 1560, y: 1040, s: 0.62, look: [-1, -0.3], turn: 0.4, expr: 'happy' }); } },
    ],
  });
})();
```
- Every shot lasts until the next shot's `at`; the sequence lasts until the next sequence's `from`.
- `c.t` global s, `c.st` shot-local. Deterministic: no `Math.random`/`Date` (use `FILM.rng(seed)`).
- Transitions `in`: `cut` (default), `wipe` `{dir, color}`, `slide`, `fade`, `pop`, `iris {x,y}`. Push: `push: 1.04` (never < 1).

## Drawing kit (all exist; see headers of `film/mk.js`, `mk_a.js`, `mk_d.js`, `mk_f.js`)
- Background: `MKD.bg(c, '#F4C98E')` (plain colour) or the studio `const A = MK.studio(c, { shelf: true, desk: true, laptop: {screen:(g,r)=>...}, chair: true })` -> `A.hero {x,y,s}`, `A.laptop` rect.
- **Hero** (teal hoodie): `hero(c, {x, y, s, face, pose, expr, look:[dx,dy], turn, blinks:[t]})`. Feet at (x, y); s 0.5–0.7.
  Poses (tested): `stand` `think` `explain` `point` `finger_up` `arms_up` `shrug` `hands_clasped` `hand_mouth` `walk` (with FILM.walk). Expr: `neutral` `happy` `confused` `surprised`.
- **Real clip**: `clips: [{ name, rect: [x,y,w,h], srcIn, loop }]` + `MK.clipFrame(c, c.shot.clips[0], { label })`. Rect 16:9.
  Use `MKA.clipStill(c, c.shot.clips[0], 'stillName', { bezel: 'monitor' })` to also draw a still under it (preview frames).
- **Still on a cream print**: `MK.screen(g, 'kv_line', x, y, w, h, { style: 'print', label: 'lineup' })` or `MKF.pic(g, name, x, y, w, h, {zoom})`.
- **Chip**: `MK.chip(g, 'meshy-t2.5', x, y, { px: 48, color: C.TEAL })`; `MK.nameChip` for upper case.
- **Text**: `MKD.text(g, 'text', x, y, { px: 56, weight: 900, color: C.INK, align: 'center' })`. Slide-in: `MKD.slideIn(g, c.t, t0, dx, dy, () => ...)`.
- **Card with rows**: `MKA.card(g, x, y, w, h, { title: 'Animation library', color: C.TEAL }, (gg, x, y, w) => MKA.rows(gg, x, y + 20, w, ['idle', 'attack', 'walk', 'death'], { rh: 90, px: 48, n: 4 * seg(c.t, t0, t1) }))`.
- **Terminal**: `MK.term(g, x, y, w, h, { title: 'blender', lines: ['$ blender -b -P export.py', {who:'out', text:'korvenia_k.glb'}], typed: chars })`.
- **Copy this card** (end of a chapter): `MK.copyCard(c, 'One skeleton for every figure.', t0, t1)`.
- Chapter title: `STAGE.chapterCard(c, t0, t1, 'Step 4 · The rig')` held ~1.8 s.

## Media (paths relative to `cartoon/`)
- Turntables (3 s, use `loop: true`): `media/tt/{korvenia-k,solforiz-k,kwind09-k,solforiz-q,kwind09-n}-turntable.mp4`,
  `media/tt/{korvenia,solforiz,kwind09}-lineup.mp4`, `media/tt/{korvenia-k,solforiz-k,kwind09-k}-wireframe.mp4`,
  `media/tt/korvenia-k-attack.mp4` (7.3 s), `media/tt/kwind09-n-attack.mp4` (3 s).
- Gameplay 1280×720 with HUD: `media/gp/violet-night-match.mp4` (90.8 s), `four-kingdoms.mp4` (12), `downfall-duel.mp4` (20),
  `fire-spell-dragon.mp4` (30.7), `phoenix-summon.mp4` (17.6), `skull-sorcerer.mp4` (16), `match-intro-cards.mp4` (15.3),
  `promotion-gold.mp4` / `promotion-red.mp4` (8.2). Trailer: `media/trailer.mp4` (125.7 s, 1080p).
- Stills (jpg) in `media/st/`: the lineups, turntables, wireframes (same names as above) and `violet-night-match`, `four-kingdoms`,
  `downfall-duel`, `phoenix-summon`, `match-intro-cards`.
- Every clip and still name must be unique across files: prefix with your sequence (`t2_`, `t3_`).

## Facts to show
L4 rig: Meshy auto-rig, 24-bone humanoid skeleton, hand bones carry props (sabres, muskets, spears, staffs).
L5 animation: Meshy animation library; idle / attack / walk / death; Korvenian pawn fires musket (`korvenia-k-attack`); Solforiz rook piston maul.
L6 export: creator's Blender 5.2 script; one rigged figure + one skeleton-only file per clip + baked still pose; three.js binds clips by bone name.
L7–L9: the fix (hips 1–6 cm off, reset to rest; baked still pose so no figure shows a T-pose), credits Korvenia 201, Solforiz 174;
the wyvern and phoenix are NOT Meshy; end: free in the browser, desktop and mobile, @MeshyAI. Read the exact lines in `audio/vo/script.json`.

## Check your file
`node tools/strip.js T2 1 /tmp/claude-0/s/367461839752/scratchpad/t2.jpg` (contact sheet every 1 s + warnings), or
`node tools/frame.js T2 3.5 out.png`. A JS error in your file drops the whole sequence: run strip once before 07:14.
Do not edit shared files (engine, mk*.js, load.js); keep helpers inside your own file.
