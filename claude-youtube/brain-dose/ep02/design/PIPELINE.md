# Brain Dose pipeline: how Episode 01 was built (briefing for Episode 02 act agents)

Written 16 December 2026 by reading the source; no render was run for it. Paths are relative to
`/home/user/cines-pop/claude-youtube/`. `EP01/` = `brain-dose/ep01/`, `S04/` = `brain-dose/ep01-shorts/short04/`,
`KIT/` = `pop-test/kit/`. Everything outside `brain-dose/ep02/` is read-only. "not found" = looked for, not in the repo.
Names proposed for Episode 02 files are marked *(proposed)*: the director confirms them.

## 1. The frame

| Item | Value | Source |
|---|---|---|
| Canvas | `<canvas id="c" width="1920" height="1080">`; every kit draws in a 1920×1080 design space | `EP01/src/ep01_act_template.html` |
| Rate | 24 fps (`FPS = 24`); frame `f` is drawn at `t = f / 24` | `EP01/src/ep01_common.js`, `render_ep.js` |
| Drawings | **On 2s**: anything that moves steps on `floor(t * 12)`. On 1s (`floor(t * 24)`) only inside a declared 1s window | `ep01_common.js` conventions |
| Clock | Episode clock: `t = 0` = first frame = 0.000 s of `audio/vo/vo.wav`. A page draws only its act's frames `[f0, f1)`, black outside | same |
| Determinism | No `Math.random`, `Date`, `performance.now`; seeds are constants | same |
| Movement | One mover at a time. A hold is a frozen drawing with at most one secondary thing moving. A move over 120 px inside two drawings gets one smear drawing (characters only). Camera locked off by default; a push is a scale move; close-ups and overheads are cuts | bible sheet 09 (`EP01/bible/pages/09_movement.html`) |

**Palette** (`BDR.T` in `brain-dose/kit/bd_research.js`; roles from bible sheet 07, `EP01/bible/pages/07_colour_type.html`):

| Name | Hex | Ep01 role |
|---|---|---|
| forest | `#23432F` | museum field; wordmark; chart ink |
| slate | `#5F7FA0` | Sam's home |
| plum | `#7B5E8C` | the wine scenario; kickers; a source card's `[n]` |
| cream | `#F3E6C8` | evidence register: research boards, calendars |
| paper | `#FAF6EC` | end card only |
| line (`BDR.T.white`) | `#F6EEDC` | line art on dark fields; cards, plaques |
| ink | `#1B1820` | character line; chart values |
| terracotta | `#C4553D` | guard uniform; velvet; stamp ink |
| ochre | `#D8A84E` | wordmark underline; brass; never on footwear |
| burnt | `#D9783F` | chore blocks; the cake |
| moss | `#8A8A45` | workers' kit, plants |
| rule / soft / grid | `#D9D1BF` / `#6B6470` / `#D6CBB0` | rules; secondary text; chart grid |
| rose / blush | `#D9957F` / `#E8C2B4` | in `BDR.T`; no role on sheet 07 |

- **Reserved in Ep01** (each meant one thing): shoe yellow `#F8CC00` (shade `#E0B000`), the shoes only; lavender `#B7A6E3` / pale
  `#E4DCF6` / deep `#8F7CC2`, Future Sam only; salmon `#EC9A7F` / deep `#D27B63`, the café only; glow `#86CFEA` (`#CDEFFA`), the phone
  notification only. **Banned** (sheet 07): kit lilac/lilacPale, butter `#FFE27A`, dusty rose as a field, mint, peach.
- The standalone Shorts ban `#F8CC00`, the lavenders and `#86CFEA` outright, and their kits throw at load on a near match (§3).
- **Episode 02's own reserved and banned colours: not found** (no look sheet in `ep02/design/` yet). Do not reuse Ep01's reserved colours until it exists.
- Every page calls `POPW.setPalette('editorial')` (the kit's default is `'bright'`). Ep01's cast draws editorial in both.

**Line weights.** Sets: `lw: 2.75 * cam.scale` (POPW places default `2.75 * scale`, never under 1.15). Props: default 2.5, pages pass `lw: 2.75`.
POPP figures default `2.6 * scale^0.6`. Shorts' stated rule: 2.75 px ink at 1080p; a page pushed in by a `g` transform passes `lw: 2.75 / k`.
Sets are line art in the place ink filled with the field (so they occlude); props are flat fills with thin ink; big character fills have no line.

**Fonts.** Lato 400, 400 italic, 700, 800, 900 and Marcellus 400 from `brain-dose/kit/fonts/` (`Lato-*.woff2`, `Marcellus-Regular.ttf`, OFL),
registered by `BDR.fonts()` and `POPW.loadEp01Fonts()`; `EP.boot` awaits both, then `document.fonts.ready`. Type scale `BDR.TYPE` (px at 1080p):
label 44, tag 28, caption 30, kicker 24, value 64, cat 34, count 28, tick 24, note 28 italic, source 26, detail 22, stamp 56, plaque 34 (Marcellus),
calHead 40, landing 30, wordmark 72. Minimum 22 px for anything read on screen (sheet 07). `BDR.font(g, role [, size])` sets font and tracking.

**Safe areas, 16:9** (sheet 07): title safe 96 / 54 px; action safe 67 / 38 px; source cards sit title-safe top-left, at `(96, 54)`;
the bottom-centre **caption band x 480–1440, y 960–1026** holds nothing essential (captions land there). `BDR.setEdge(32)` fades any BDR
type within 32 px of a frame edge ("never a partial word"); `BDR.textLog = []` records every guarded piece for an edge sweep.

## 2. How a page is put together

An act page is one HTML file (model: `EP01/src/ep01_act3.html`, 520 lines; template `EP01/src/ep01_act_template.html`). It loads, in order:
`KIT/pop_world.js` (POPW) → `KIT/pop_people.js` (POPP) → `brain-dose/kit/bd_research.js` (BDR) → `vo_timing.js` → `ep01_common.js` (EP).
Short 04 adds its own kits after BDR: `../kit/people.js`, `../kit/world.js`. **Contract:** `window.draw('act<N>', t)`, `window.CUES`, `window.READY`.
The page only stages (marks, cameras, acting, timing); it never patches a kit or the common file.

**`EP` (`EP01/src/ep01_common.js`, 259 lines; also loads in node):**

| Group | Members |
|---|---|
| clock | `FPS, WIDTH, HEIGHT`; `fl12 / fl24` (floor to the 2s / 1s grid), `q12 / q24` (round), `c12` (ceil), `fr` (frame), `r3`, `even(f)`, `D12` (drawing index) |
| easing | `clamp, lerp, smooth` (u²(3−2u)), `easeOut`, `easeIn`, `pt` ([x, y] or {x, y} → {x, y}) |
| narration | `EP.W(line, word, nth)`, `EP.LINE(id)`, `EP.BEAT(id)`; `EP.sec(n) -> {n, t0, t1, lines, words, provisional}`; `EP.say(n, phrase, nth) -> {t0, t1, words}` |
| acts | `EP.ACTS` (the rules), `EP.acts(VO)`, `EP.act(n) -> {act, sections, page, mode, owner, f0, f1, t0, t1, frames}`, `EP.inAct(n, t)` |
| rig | `EP.expo(pose)`, `frameOfDrawing(pose, d)`, `poseLen(pose)`, `slipOf(pose, t0)`, `EP.perform(entries, base)` with `EP.HOLD(t0, pose, drawing, mod)` / `EP.PLAY(t0, pose, modOf)`, `EP.probe(who, opts)` (a figure on a 4×4 canvas: marks without drawing) |
| camera | `EP.frameIn(px, py, z)` (centres a set point at zoom z, clamped inside the 1920×1080 set); `EP.camAt(t, keys, {ones})`, keys `[{t, px, py, z, ease: 'smooth'|'out'|'in'|'linear'|'cut'}]`, stepped on 2s, a key's ease shapes the move into it |
| cues | `EP.cueSheet({act}) -> {cue, cut, window1s, onesOf, at, export}`; `EP.onesClock(sheet)` |
| stand-ins | `EP.standin(g, name, x, y, w, h)` (hatched magenta `#FF2BD6` box), `EP.standinsUsed()` |
| boot | `EP.boot({modes: {name: drawFn(t, g)}, cues: () => sheet.export(), init})`: clears to black, calls `fn(fl24(t), g)`, loads fonts, sets `CUES`, `READY` |
| Ep01 sets | `EP.S` (= `POPW.EP01.SAM_SCALE`, 0.93), `EP.WA` / `EP.MA` (wardrobe / museum anchors) |

There are **no text or card helpers in `EP`**: all type, cards and charts are BDR's (§4). Each page writes its own small helpers (`ramp`, `dk`, `drift`).

**Time comes from the narration.** `node src/sync.js vo` reads `audio/vo/words.json` (`[{w, t0, t1, line, para}]`) and `lines.json`
(`{file, duration, lines: [{id, para, speech_t0, speech_t1, beat}]}`) and writes `src/vo_timing.js` (`window.VO = {source, duration, words, lines, provisional}`;
Ep01: 928 words, 68 lines, 464.75 s; never edited by hand). Sections not recorded yet get **provisional** words laid out from the locked
script (`prov: true`), so pages are built before the recording and conform when it lands. `node src/sync.js acts` writes `design/acts.json`
from `EP.ACTS`: a boundary sits mid-way through the silence between two sections, on an even frame. A beat hangs on a word:

```js
const w0 = (n, p, k) => say(n, p, k).t0, w1 = (n, p, k) => say(n, p, k).t1;   // section n, phrase p, kth match
T.bet  = q12(w0(9, 'safer bet'));                                          // a beat: snapped to the 12 fps grid
T.bars = EP.even(Math.round(((w1(9, 'other students') + w0(10, 'Of')) / 2) * 24)) / 24;   // a cut mid-silence, even frame
T.push = T.shove.map(x => x - EP.frameOfDrawing('push_block_v2', 2) / 24);  // start a pose so its drawing 2 hits the word
```

`say` ignores case, punctuation and apostrophes (`'havent eaten'`); the last word of a phrase is prefix-matched. Never hard-code a narrated second.
Short 04's form is by line id: `S04.W(line, word, nth)` (exact match first, then prefix) from `S04/src/s04_timing.js`, written by
`node tools/retime.js` (provisional grid from the script's timecodes) or `node tools/retime.js --words [FILE]` (the recording).

**Cues** are declared in the page and exported for Sound (`EP01/src/ep01_act3.html`):

```js
function buildCues() {
  const C = EP.cueSheet({ act: ACT_N });                 // ids get the prefix 'a<N>.'
  for (const s of SHOTS) C.cut(s.id, s.t0, s.what);      // -> cuts[] and a cue 'a3.cut.3A' of kind 'cut'
  C.cue('bell.1', T.ding1, 'foley', 'café bell: 31% lands');          // id, t, kind, what [, extra]
  C.onesOf('recoil_v2', T.recoil, 'recoil');             // declares the pose's runs of 1s as ones windows
  return C.export();                                     // {episode, act, f0, f1, vo, cuts, ones, cues: [{id, t, frame, kind, what}]}
}
```

Kinds: `foley` (a sound to sync), `sync` (an action on a word), `cut`, `music` (a hit point), `camera`. `node src/sync.js cues act<N>` loads the
page and writes `design/cues_act<N>.json` (one cue per line, diffable); `cues episode` also writes the merged `design/cues_ep01.json`.
Ep01 counts: 92 / 108 / 73 / 63 / 70 cues for acts 1–5. A cue outside the act's span is dropped with a console warning.

## 3. The character rig (POPP, `KIT/pop_people.js`, 4628 lines; the API is its header, lines 1–640)

`POPP.figure(g, who, opts) -> info`. `who` = a cast id or a spec. `x, y` = the **feet**; `scale` 1 = cast height (Sam and the guard are drawn at
`POPW.EP01.SAM_SCALE` 0.93; the same scale value gives correct relative size); `facing` 1 right, −1 left.

| Option | What |
|---|---|
| `pose` + `t` (s) / `drawing` (int) / `phase` | `t` plays the pose (cycles loop, one-shots hold); `drawing` wins. v2 poses play through `POPP.drawingAt` |
| `expr` | neutral smile grin shout o smug bored happy squint meh blank cool wink sleepy ask chew chew2 mm; Ep01 added longing guilty polite hopeful calm serene deadpan proud fussy wistful notice disgust strain strainb wince |
| `look` | 0 profile .. 1 to camera on any pose; `view: 'front' | 'back'` |
| `mod` | a partial pose deep-merged over the drawing (e.g. `{aF: {h: [-.06, .72], b: 1, r: 10}}`) |
| `holdF` / `holdB` | a prop in that hand: 'stamp' 'pen' 'card' 'plate' 'teacup' 'teapot' 'phone' 'hammer', or `(g, {wrist, fist, angle, H, side}) => {}` |
| `seat`, `table`, `aimF` / `aimB`, `reachF` / `reachB` | seat-top anchor `{x, y, floor}`; table anchor; page points the hands go to |
| `shoes`, `feet`, `pair`, `hatTilt`, `absent`, `layer`, `lw`, `follow`, `extents` | Sam's shoe states; the guard's kepi; outline-only parts; layer passes ('back' 'body' 'arms' 'front' 'table'); cloth follow-through; silhouette edges |

`info` (page px, `[x, y]` arrays): `head, face, mouth, handB, handF, footB, footF, hip, chest, top, drawing, drawings`; Ep01 adds `toeF, toeB, propF, propB, tipF, hatTop, extents, lap`.
**Hang props and cuts on `info.*` (probe it with `EP.probe`), not on hard-coded marks.**

- **Timing:** `POPP.exposure(pose) -> [{drawing, frames (at 24 fps), ones, hold}]`; `POPP.drawingAt(pose, t, offset) -> {drawing, ones, frame, frames, done, total}`;
  `POPP.stride(who, pose, scale)` = px per drawing, so feet stay planted. `EP.perform` adds the one-frame parity slip after an odd run of 1s.
  ```js
  const SAM = EP.perform([EP.HOLD(A.t0, 'stand_v2', 0)], { facing: -1, shoes: 'battered' });   // t => figure opts
  POPP.figure(g, 'guard', Object.assign({ y: ATT.y, scale: ATT.s, facing: -1 }, { pose: 'polish_v2', t: p - POLISH.rub, x: ATT.x }));
  ```
- **Mouths and blinks:** nobody lip-syncs (the films are narrated). A mouth is part of `expr`. A blink is automatic whenever `opts.t` is passed
  (`(floor(t*12) + offset + seed*7) % 43 === 0`); for a hold that must not move pass `drawing` and no `t`. Short 04's kit added `blink: 1|2`, `mouth: 'soft'|'press'|'flat'`, `gaze`.
- **Pose names** (Ep01): Sam `stand_v2 hesitate_v2 think_v2 reach_v2 retreat_v2 shoe_on_v3 recoil_v2 phone_v2 wedged_v2 generous_v2 push_block_v2 push_end_v2 look_up_v2 stroll_v2 toe_catch_v2 lid_open_v2 lift_v2 lace_v2 tuesday_go_v2`;
  guard `guard_stand hat_fix_v2/v3 heel_clicks_v2 rope_v2 promoted_v3 salute_v2 usher_v2 stamp_v2 trolley_v2 place_v2 polish_v2 polish_rub_v2 finger_rule_v2 look_vacancy_v2`;
  Future Sam `cloud_sit sip catch_sign_v2 accept_v2 pour_v2 cloud_stand_v2`; workers `work_stand_v2 carry_v2 drill_v2 hammer_v2 startled_v2 shuffle_off_v2`;
  overhead diner `POPP.topdown(g, who, o)` with `td_idle td_fork_tap td_glance td_look_up td_wave td_pea_push td_clink`. Base: stand walk run sit point wave look … (`POPP.poses`, `POPP.v2`).
- **A pose** is a list of key drawings: `name: { loop, hold, hero, keys: [X(STAND, { turn, lean, root, head: {tilt, dx}, expr, lB: lg(x, y, a), lF: …, aF: am(x, y, shape, bend, rot), aB: …, fr: 6 }), …] }`.
  A key shows `2 × fr` frames, or `ones: n` frames on 1s. Key fields: `tst` (stretch), `bend`, `skew`, `settle`, arm `lead / up / st / hk / splay`, `smear: [{limb, from, via, type: 'multi'|'stretch'|'brush', n}]`.
- **A character** is a spec in `CAST` (lines 947–1430): proportions (`head, neck, torso, leg, arm, hand, shoe`, widths), `skin, face, hair, hat, top, bottom, socks, shoes, cloth, over`, `seed`.
  How new ones were added: Future Sam `= merge(EPCAST.sam, {id: 'futuresam', expr: 'serene', seed: 90, top: {color: EP01.lavender, …}, tint})` (the same model re-dressed, "not older");
  the friend `= merge(EPCAST.sam, {skin, face, hair: {type: 'bun'}, top: {type: 'jumper'}})`; workers `= merge(WORKER, {…})`; the guard is a full spec with its own proportions
  (head 70, torso 92, leg 92 against Sam's 66 / 188 / 318: half Sam's height at the same scale). From outside the kit: `POPP.variant(id, changes)` returns a spec to pass as `who`.
- **Two ages of one person: not found** in the Brain Dose kits. Nearest: the base cast has child specs (`pip` "the kid": head 62, torso 116, leg 176; `zuzu`; `bo`, a teen) in Pop Test colours.
  Episode 02 needs both (`ep02/design/STORY.md`: Nora at 28, 12 and about 10; Ellie at about 6 and grown) and **sung mouth shapes** (seven syllables, match-cut child to adult):
  no precedent for either; the nearest mouths are the exprs `o`, `shout`, `ask` and Short 04's `mouth` option. Both are new work for the Ep02 cast kit, sheet first.
- **Cast sheets:** `EP01/bible/pages/NN_name.html` → `EP01/bible/sheets/NN_name.png` with `node ../../../pop-test/tools/shoot.js pages/NN_name.html sheets/NN_name.png 2560 1440 600`
  (run from `EP01/bible/`; frame helper `bible/sheet.js`, character helpers `bible/chars.js`); `node build_pdf.js` joins sheets 00–09 into `Brain_Dose_Ep01_Production_Bible.pdf`.
  The later section sheets (`sheets/ep01_s12_future_sam.png` …): source pages not found. Short 04: `S04/kit/cast_sheet/sheet.html` + `shoot.js sheet`.

**An additive per-production kit** (the model for Episode 02; `S04/kit/people.js`, `S04/kit/world.js`):

- A plain script loaded **after** the shared kits. It adds poses with its own prefix (`s04_*`) to `POPP._POSES` and never replaces an existing name;
  everything else lives under **one new key**: `POPP.short04` (`figure`, role hooks with the director's marks baked in such as `samTea(g, o)`, `cast`, `poses`, `staging`, `colors`, `banned(hex)`) and
  `POPW.short04` (sets `(g, opts) -> {name, bg, ink, anchors, front(g?)}`, props `(g, x, y, s, opts) -> anchors`, tokens `TOK`). `POPP.poses` / `POPP.v2` are snapshots and do not list added poses.
- New cast are specs in `POPP.short04.cast` (not in `POPP.cast`), drawn with `POPP.short04.figure`.
- Banned colours are refused at load: `guard()` throws on any hex within 40 per channel of `#F8CC00`, or within 28 of the lavenders and `#86CFEA`.
- **Pixel-identical proof:** `S04/kit/cast_sheet/shoot.js proof` renders `proof.html?with=0` and `?with=1` and writes `proof.json` (every test `"differing": 0, "maxChannelDelta": 0`).
  For the acts: `brain-dose/ep01-shorts/kit/world_sheet/proof_acts.js [framesPerAct=24]` hashes N frames of every Ep01 act, injects the kit, checks POPW gained only its key, hashes again.
  The Shorts' rule: a change to `KIT/*.js` "must be additive or opt-in, with 0 px proofs on all five acts".
- Requests between agents go in a shared `design/REQUESTS.md` (`- [ ] to <Agent> from <Agent>: <what>, <why>`); the page draws a recorded stand-in until the piece lands.

## 4. The world kit and research graphics

**POPW** (`KIT/pop_world.js`, 4537 lines; API = header lines 1–369). It is **generated** by `EP01/tools/kit_world/build.py` from `pop_world.base.js` + `ep01_block.js` + `ep01_doc.txt`: never hand-edit it.

| Kind | API | Real example |
|---|---|---|
| Set (place) | `const P = POPW.<place>(g, {x, y, scale, lw, t, …}) -> {floorY, anchors, front(g?), bg, ink}`. Draw place → cast → `P.front()`. Ep01 places: `museum museumWing museumHall wardrobe pavement bedroomToday home cafe museumToCafe` | `const P = POPW.wardrobe(g, { x: cam.x, y: cam.y, scale: cam.scale, lw: 2.75 * cam.scale, box: 'open', t: fl12(t) }); POPP.figure(g, 'sam', …); P.front();` |
| Camera on a set | `POPW.frameOn(px, py, zoom) -> {x, y, scale}` to pass to any place (`EP.frameIn` clamps it) | `EP.camAt(t, [{ t: T.move, px: 960, py: 540, z: 1 }, { t: T.move + 2, px: 1300, py: 600, z: 1.4, ease: 'smooth' }])` |
| Prop | `POPW.<prop>(g, x, y, s, opts) -> anchors`; origin = ground point unless noted; `opts: rot, flip, lw, colour, t` | `POPW.counterBell(g, x, y, 0.8, { ring: dk(t, td) < 6 ? dk(t, td) / 6 + 1 / 12 : null, lw: 2.75 });` |
| Prop with a state | drive `u` / `t` yourself, on 2s | `POPW.phone(g, 960, 650, 5, {notif: {u: 1}, rot: 0, t: fl12(t)})`; `POPW.forkHover(g, f.x, f.y, 1.5, {rot, lw: 2.75, t, dip, tap})` |
| Motion bits | `POPW.fx.dust(g, x, y, s, t, {colour, bg})` (always pass `bg` = the field), `speedLines`, `burst`, `sparkle` | `POPW.fx.dust(g, x, y, 0.6, 1 / 12, { colour: 'white' })` |
| Lettering on props | `POPW.sign(g, text, x, y, size, {font: 'sans'|'plaque', weight, colour, align})` | props stay wordless: pictograms only, no logo, no names |

**BDR** (`brain-dose/kit/bd_research.js`, 711 lines; "reusable across episodes"). Type pieces return the box they drew `{x, y, w, h}`; builders take `(g, box, opts)` (box `null` = the frame) and
`cues: {stepName: seconds}` to retime the build to the words; `BDR.CUES[name]` = defaults, `BDR.BUILD[name]` = the build order in words, `BDR.checkHolds(name, cues, endT)` = holds the cues would break.

| Piece | Real example |
|---|---|
| Source card | `BDR.sourceCard(g, 96, 54, { n: 3, authors: 'Shu & Gneezy', year: 2010, journal: 'Journal of Marketing Research', detail: 'Experiment 4', t: t - T.panelIn - C9.source, pulse })`: "[n] Author & Author (Year), Journal", wipes in over 2 drawings, words appear whole; `stack: true` puts the journal on a second line |
| Name card | Not in Ep01: names rode the source card (`C.cue('src4.in', B.names, 'sync', 'source card [4] wipes in')`). Short 04's kit added `POPW.short04.namesCard(g, {x 540, dy, t {card, year, names [3]}, card})` |
| Bars | `BDR.bars(g, null, { t: t - T.bars, cues: Object.assign({}, C10, { source: 1e6 }), beats: B10 })`: equal axis 0–100%, percent = k / n; both results held ≥ 4 s |
| Sample | `BDR.sample(g, null, { t: t - T.panelIn, cues: C9, source: false })`: pictogram people, panel in outline, field filled |
| Rating scale | `BDR.scale(g, null, { t: fl12(t) - t0, cues: { caption: 0, axis: c(B.rated), mid: c(B.monthFrom), a: c(B.more), b: c(B.both), source: 0.17 } })` |
| Others | `BDR.choice`, `BDR.conditions`, `BDR.loop` (the spiral stair), `BDR.calendar(g, x, y, w, h, {title, first, days, blocks, weekdays, numbers})`, `BDR.person` |
| Label | `BDR.label(g, 'RESOURCE SLACK = PERCEIVED SPARE CAPACITY', 960, 1004, { role: 'caption', align: 'center', colour: BT.forest, size: 36 })` |
| Tag | `BDR.tag(g, 'IMAGINED SCENARIO', W / 2, 930, { kind: 'outline', colour: BT.white, align: 'center', t: t - T.tagIn })`: outline = imagined, solid = measured |
| Stamp | `BDR.stamp(g, v.text, a.stamp.x + 6 * v.s, a.stamp.y + 54 * v.s, { size: 46 * v.s / 1.25, angle: i ? 7 : -8, colour: BT.terracotta, seed: 3 + i })`: slams 135 / 92 / 100% over 3 drawings with `t` |
| Plaque | `BDR.plaque(g, x, y, { title: 'THE CONVERSATION', line: 'Two chairs, unoccupied', size: 24 })` (Marcellus) |
| Wordmark | `BDR.wordmark(g, 960, 540, 72, { align: 'center' })`: Ep01's only appearance was the last 3 s, on paper, cut in, no animation |

**Data rules** (BDR header): never invent a number; percentages come from `BDR.pct(k, n)`; a study with no data gets no bars; ratings are ratings.
Research boards never sit still for long: a stepped drift of at most 3% on 2s, with the source card drawn screen-fixed outside the drift (`drift()` in `ep01_act3.html`).

## 5. Rendering

Chromium and Playwright are preinstalled (`require('playwright')`; never run `playwright install`). The machine has 4 cores, about 15 GB RAM, no swap, no GPU.
**One Chromium at a time across the whole team.** Run every command that opens Chromium through the lock wrapper, long ones in the background:

`/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command> [args…]`

(it takes `flock` on `…/scratchpad/chromium.lock`, waits until no `chrome-headless-shell` runs, then runs the command; checked present on 16 December).
Also never run a render, a full-length mix and an earshot batch together (handbook `environment.md`: two heavy jobs have run the machine out of memory).

`EP01/src/render_ep.js` resolves every path from its own folder, so **Ep01's copy writes into `EP01/out/`: never run it for Ep02**; a copy for Ep02 needs its `ep01_` file names changed.

| Job | Command (Ep01's, run from `EP01/`) | Output |
|---|---|---|
| Narration → timing | `node src/sync.js vo` | `src/vo_timing.js` |
| Act spans | `node src/sync.js acts` | `design/acts.json` |
| Stills | `node src/render_ep.js stills act2 F [F …]` | `out/stills/act2/f<F>.png` (exact episode frames) |
| Contact sheet | `node src/render_ep.js sheet video.mp4 out.jpg [--cols 5] [--offset F] "F|shot|label" …` | `out.jpg` + `out_640.jpg`, 480×270 cells with labels |
| Board | Not in Ep01's tool. Short 04: `node tools/render_s04.js board [out.jpg]` renders `window.BOARD` (`[[id, () => t, label, mode?]]`) | `out/board/*.png` + a sheet |
| Preview span | `node src/render_ep.js render act2 --from F --to F` | `out/preview/act2_F_F'.mkv` (stand-ins allowed) |
| One act | `node src/render_ep.js render act2` | `out/parts/ep01_act2.mkv`: lossless RGB H.264 (`libx264rgb -qp 0`), exactly `f1 - f0` frames; refused if a stand-in was drawn |
| Whole episode | `node src/render_ep.js render act1 act2 act3 act4 act5` then `node src/render_ep.js concat` | `out/ep01_full_picture.mp4`: `libx264 -profile:v high -preset slow -crf 16`, yuv420p, bt709 matrix and tags, `+faststart`, silent. Refuses a missing or short part; `concat --preview` fills a missing act with black → `out/ep01_full_preview.mp4` |
| Mux | `/home/user/leonxlnx/earshot/.venv/bin/python tools/mix_ep01_full.py --mux` | `out/ep01_full.mp4`: `-map 0:v:0 -map 1:a:0 -c copy -movflags +faststart`, AAC 256k 48 kHz; asserts the video stream's MD5 equals the picture's. No `-shortest` (with stream copy it dropped the last 3 frames) |
| On-2s check | `node src/render_ep.js on2s video.mp4 design/cues_act2.json [--from F] [--offset F]` | lists odd-frame changes outside the 1s windows and cuts |
| Frame-identity proof | `node src/render_ep.js hash act2 F0 F1 out.json` | a canvas RGBA hash per frame |
| Cue sheet | `node src/sync.js cues act2` (or `cues episode`) | `design/cues_act2.json` |

**Frame counts (Ep01, `EP01/design/acts.json`):** 11154 frames = 464.75 s. Act 1 `[0, 1144)`, act 2 `[1144, 4504)` 3360, act 3 `[4504, 6754)` 2250, act 4 `[6754, 9194)` 2440, act 5 `[9194, 11154)` 1960.
Episode 02: target 8:23 (`ep02/design/TEAM.md`) = 12072 frames at 24 fps if it lands exactly. Acts by script row (`ep02/design/STORY.md`): 1 = N01–N07, 2 = N08–N12, 3 = N13–N21,
4 = N22–N31, 5 = N32–N36 + the final take; frame spans are not set until the narration is delivered.
**Render time:** act 2 (3360 frames) took 134–149 s and act 3 (2250) 79–98 s, about 23–28 frames a second on one page; Short 04 (1793 frames, 1080×1920) 101–107 s.
These are from the session's render logs in the scratchpad, not from the repo. Concat encode time: not found. `out/` and `audio/gen/` are gitignored; disk is nearly full, so delete previews you no longer need.

## 6. Sound

Sound is another agent's (`ep02/audio/`, `ep02/tools/`); picture needs to know what it consumes. Ep01's tools (`EP01/tools/`, all run with `/home/user/leonxlnx/earshot/.venv/bin/python`, importing `pop-test/tools/` rather than copying):

| Step | Tool | Writes |
|---|---|---|
| Narration | `vo_ep01.py` (`speak`, `check_ep`, `episode`) | `audio/vo/vo.wav`, `words.json`, `lines.json`, ledger `vo/takes/requests.jsonl` |
| Foley library | `foley_ep01.py cand` → `rank` → `final` (`final episode`), `notes` | `audio/gen/cand_*.wav`, `gen/rank.json`, `audio/sfx/*.flac`, `sfx/plan.json`. Every sound is an earshot design or a CC0 cut, ranked by forced choice against what it must not be heard as |
| Mix | `mix_ep01_full.py [--mux] [--fast]` reading `audio/mix_plan_ep01.json` | `audio/ep01_full_mix.flac` (master), `stems/ep01_full_{vo,music,fx,bed}.flac` (they sum to the mix), `mix_report_ep01.json` |
| Listen | `listen_ep01.py --episode [--video out/ep01_full.mp4]` | `audio/listen_report_ep01.json` |

- **Mix plan** (`EP01/audio/mix_plan_ep01.json`): keys `about, pilot, classes, over_words_db, hp_default, voice, reverb, music, beds, cues`. `classes` = an effect's loudest 100 ms in LU against the voice:
  `{"hero": -4, "story": -7, "small": -12, "texture": -19}`, `over_words_db: -5` more when it falls on a word. A time is a cue id, `[id, offset_s]`, seconds, or a word `"w:P10_1:ten"` (`":end"` for its end).
  ```json
  {"at": "a2.friend.fork", "sound": "fork_tap", "class": "small", "align": "onset", "why": "fork tap on the plate"}
  {"sound": "cafe", "from": "a2.cafe.morph", "fade_in_s": 1.0, "to": ["a3.sample.in", 0.3], "fade_out_s": 0.6, "rel_lu": -32.0, "why": "…"}
  ```
  Cue options: `trim_db, pan` (−0.3 to +0.3), `verb`, `repeat {n, every, sounds}`, `skip_s`, `mark`, `align` `peak` (default) / `onset` / `start` / `main`. Every entry carries its `why`. Music: `under_voice_lu 15`, `gap_swell_db 3`, `duck`, `hold`, `pieces`.
- **Loudness:** −14 LUFS integrated; true peak **at most −2.0 dBTP measured on the AAC encode itself** (`AAC_MAX = -2.0`). The WAV is mastered to −2.3 dBTP (`WAV_CEIL`) because AAC 256k adds 0.15–0.3 dB; the tool encodes, decodes, measures and lowers the ceiling 0.1 dB if over.
  Delivered Ep01: −14.0 LUFS, −2.08 dBTP, LRA 4.2. A limiter governor turns down any effect that drives the master limiter past 2 dB (`LIM_FX`).
- **Listen checks:** Whisper on the whole mix against the script; earshot forced choice for story and hero effects; dead cuts are digital silence in the music stem; on the mp4: frame count, video MD5 against the picture, AAC lag against the WAV (0 samples), and earshot's timeline (Ep01: 77.5% of cues have an onset within a frame, 94% within 100 ms).
- **What Sound needs from picture:** one cue per sync point with a **stable id** (a re-time moves the sound; a renamed id orphans it); the **`frame` number is authoritative** (rounded `t` is not used);
  one cue per repeated event (each footfall or click: `s04.tea.step.01`…, `s04.belt.click.001`…, on the walk's contact drawings); every cut as `cut.<shot>`; the 1s windows; and, as Short 04 added, `x` (screen x for panning) and `anchor` (the word).
  The mixer prints `STALE CLOCK` when a sheet's frames or vo length disagree with `acts.json` and `vo.wav`. Picture asks Sound for the holds it needs (Ep01 `HOLD_AFTER` in `sync.js`; Ep02's table is in `ep02/design/NARRATION.md`).
- Episode 02 is scoreless (`ep02/design/TEAM.md`): no `music` cues are needed except where the boat song or a tone must land.

## 7. Quality rules learned in Episode 01 and the Shorts' fix rounds

| Defect a reviewer caught | Where | The fix, and the check that prevents it |
|---|---|---|
| A prop inside or touching a body: the sphere "would sit inside his belly" at the board's mark; the lap sphere's edge (x 535) touching the cup handle (x 534); the hand-over passing through the cup | Short 04 `REQUESTS.md` | Hang props on `info.sphere` / `info.propF`, not marks; keep-outs (`aims.clear`: lower edge ≥ 72 px over the rim); move marks 20 px apart. Probe every contact drawing, look at full size |
| A limb reading wrong: a sleeve dragged off the elbow by follow-through; a front-facing arm reading as an empty sleeve stump; a phone hand lost against the chest; "the merge clips through Sam" | `KIT/pop_people.js` "Ep01 v2 fix round", Shorts README round 2 | `fol: .3` on the travelling drawing; forearm brought round the hip; the hand held clear. Check each pose drawing in both facings on a sheet before staging it |
| A count that reads wrong: three shoes on screen for 8 frames | v2.1 patch | Count the objects on every drawing of a hand-off (`POPP.feetAt`) |
| Size jump: the second sphere r 100 landing on a heap of r 44 "pops"; the sphere changing size between shots; the bell at the guard's shoulder at scale .62 | Short 04; `polish_v2` notes | One on-screen size from hold to rest; one radius inside a pose; build a pose for the staging scale it will be used at (`.75`) |
| Text under captions or behind a face: a face passing under a caption during a pan (frames 892–893); findings too close to the caption | Short 04 Captions note | Keep the caption band clear (16:9: x 480–1440, y 960–1026); the caption moved to x 630; findings end 63 px above the caption |
| Type or art at a frame edge: partial words on a slide; a zoomed set running off its bottom | Ep01 act 3, `pavement` `below` | `BDR.setEdge(32)`; `EP.frameIn` clamps the camera inside the set; sets draw 600 px past both edges when they pan |
| Colour off palette or off role: the wine scenario was not plum; slate `#5F7FA0` used for a Short's machine; a soft blurred phone glow | commit `e3258be5`; Short 04 Sets | Use the sheet's role table; kits throw on banned colours and `sheet_audit.json` counts banned pixels (must be 0); the glow is flat, no gradient or blur |
| A still frame: boards frozen for more than about 2 s | Ep01 v2 | A ≤ 3% stepped drift, one existing-cast beat per long board, a build per clause; "nothing is held much past 3 s without a beat" |
| A detail too small for a phone: the toe scuff | v2.1 | Look at every frame at full size and at 480 px wide |
| Real brands, apps, logos | all team notes | Props are wordless pictograms, "no logo", mock tickets carry no names or numbers. Ep02: the phone, messages, bin, send button and the karaoke console must be invented; the song never hinted at (`ep02/design/REVIEW_draft02.md`) |
| Sound late or clipped: the cork pop 5 frames late; AAC over the peak limit; last frames lost | `EP01/audio/README.md` | `align: "main"`; master the WAV at −2.3 dBTP; no `-shortest` |

Checks to run before reporting: stills at full size and at 480 px; a contact sheet of every shot; `on2s` on the part; `hash` before and after any shared change; the 0 px kit proof; frame count = `f1 - f0`; no stand-ins.

**Traps a newcomer falls into**

1. `ep01_common.js`, `sync.js` and `render_ep.js` are **Ep01-specific**: hard-coded `ACTS`, `ACT1_END_F = 1144`, the loop over sections 3–18, `VO_TXT`, `HOLD_AFTER`, `POPW.EP01` sets, `ep01_` file names, `episode: 'ep01'`. Copy and adapt them in `ep02/src/`; never run or edit Ep01's.
2. `EP.sec` / `EP.say` need each line to carry `para: 'P<n>'`. Episode 02's lines are `N01`…`N36` (letters where a row is split) with a `row`, not a `para` (`ep02/audio/vo/script.json`); `words.json` is not delivered yet. Use the line-id form (`W(line, word, nth)`, Short 04's exact-then-prefix version) or map rows to sections: the director's call.
3. Parity: snap every beat with `q12`, start local clocks on even frames, put cuts on even frames, and declare every run of 1s; otherwise `on2s` fails.
4. `info` points are `[x, y]` arrays from POPP and `{x, y}` from POPW (`EP.pt` converts). POPP's `x, y` are the feet.
5. `KIT/pop_world.js` is generated and the shared kits are frozen as Ep01 v2.1 uses them: add in a per-production kit instead.
6. The pilot page `EP01/src/EP01.html` predates `ep01_common.js` (its own clock and `W`): model new pages on `ep01_act3.html`, not on it.

## 8. To build an Episode 02 act you would

1. Read `ep02/design/TEAM.md`, `ep02/design/STORY.md` (acts, cast, sets, every word allowed on screen), the script rows for your act, this file, then `EP01/src/ep01_act_template.html` and `EP01/src/ep01_act3.html`.
2. Check that the director's shared files exist *(proposed names)*: `ep02/src/ep02_common.js`, `ep02/src/sync.js`, `ep02/src/render_ep.js`, `ep02/src/vo_timing.js`, `ep02/design/acts.json`, and the kits `ep02/kit/people.js` (`POPP.ep02`), `ep02/kit/world.js` (`POPW.ep02`). If one is missing, ask; do not write your own copy.
3. Copy the template to `ep02/src/ep02_act<N>.html` *(proposed)*. Set `ACT_N`; add the two kit `<script>` tags after `bd_research.js`; call `POPW.setPalette('editorial')`.
4. Write the timeline table `T`: every beat a word (`q12(...)`), every cut mid-silence on an even frame. Then `SHOTS` (id, `t0`, what) and `shotAt`.
5. Stage each shot with kit pieces only: set → cast → `P.front()` → props and BDR type on top. For a piece that has not landed, draw `EP.standin(g, name, x, y, w, h)` and add a line to `design/REQUESTS.md`.
6. Declare cues in `buildCues()`: a `cut` per shot, a cue per sync point and per repeated event, `onesOf` for each pose with 1s. Keep ids stable from the first export.
7. `EP.boot({ modes: { ['act' + ACT_N]: drawAct }, cues: buildCues })`; in `drawAct` return black outside `[A.f0, A.f1)`.
8. Proof, each Chromium command through `chromium_turn.sh`:
   - `node src/sync.js cues act<N>` → `design/cues_act<N>.json`, no warning about cues outside the span;
   - `node src/render_ep.js stills act<N> F F …` for every shot's key drawing; look at them full size and at 480 px;
   - `node src/render_ep.js render act<N> --from F --to F` for the risky spans, then the whole act; the part must have exactly `f1 - f0` frames and draw no stand-in;
   - `node src/render_ep.js on2s out/parts/<part>.mkv design/cues_act<N>.json --offset <f0>` → 0 odd-frame changes;
   - `node src/render_ep.js sheet …` → one contact sheet of the act for the director; delete the preview spans.
9. Report: files made, what was checked and how, what is still a stand-in, requests made. Do not commit.
