/* =====================================================================================
   Short 05 cast: "Would You Still Love It If AI Made It?"                 short05/kit/people.js
   =====================================================================================
   Owner: the Short 05 director. A plain script. Load it AFTER pop-test/kit/pop_people.js (and pop_world.js):
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../kit/people.js"></script>
   What it does, and what it never does
     - Adds poses named s05_* to POPP's pose table (POPP._POSES); a name that already exists is never replaced (a warning,
       and that pose is skipped). Everything else lives under POPP.short05. No existing pose, cast spec, function or export
       changes, and pop_people.js is untouched. Keys are built from the kit's own drawings (stand_v2 0 = SAM1, guard_stand
       0 = the guard's stance, inspect 3 = hands behind his back), copied, never edited.
     - New cast are specs in POPP.short05.cast: the two viewers and the imagined painter. Draw them with POPP.figure(g,
       spec, opts).
     - Deterministic: drawings are picked by the page (opts.drawing) or opts.t. No Math.random, no clock.
     - Banned colours are refused at load: #F8CC00, the lavenders, glow blue #86CFEA. Stamping belongs to the guard only
       (none here); Sam never looks to camera; no victory pose.

   ---- poses (aimF / aimB: page px targets through POPP's at:'aim'; drawings on 2s unless marked 1s) ----------
   Sam (Ep01 cast 'sam'; the gallery mark (812, 1500), scale 1.15, facing -1):
     s05_sam_trace    3  leans in, the near index finger out at aimF (the line); 0 lean, 1-2 the tracing breath
     s05_sam_recoil   4  the snap back from the plaque flip: 0 (1s) the jolt, 1 (1s) past it, 2 settle, 3 hold; the
                         fingertip stays at aimF (the arm stretches: st), wide eyes
     s05_sam_magnify  3  the magnifying glass held up at aimF (the grip), leaning in, squinting; the far hand behind
     s05_sam_lower    4  the glass lowered at his side (aimF = its grip), standing straight; head tilt by opts.mod; 0-1 the
                        far hand hangs loose, 2 the far hand dropping, 3 the far hand still behind his back
   The guard (Ep01 cast 'guard'; mark (330, 1470), scale 1.1, facing -1):
     s05_g_stand      2  deadpan, beside the plaque
     s05_g_tiptoe     3  0 the dip, 1 up on tiptoe (the shoe tap), 2 up, the near glove at aimF (the plaque's edge)
     s05_g_flip       4  0 (1s) the flick up, 1 (1s) the hand over the top, 2 down on his heels, 3 proud
     s05_g_walk       8  POPP's walk, deadpan, gloves at his sides
     s05_g_reach      3  up at a rope hook (aimF): 0 reach, 1 the unclip (1s), 2 the clasp in hand, arm down
     s05_g_carry      8  POPP's walk with both gloves forward at aimF / aimB (a post held upright in front)
     s05_g_hook       3  the clasp onto the hook at aimF: 0 reach, 1 click (1s), 2 back
   The viewers (POPP.short05.cast.viewerA / viewerB):
     s05_v_hold       2  a framed copy held at the chest by its two sides (aimF / aimB), looking down at it
   The painter (POPP.short05.cast.painter, drawn as an outline: absent true):
     s05_p_paint      4  a brush stroke along aimF (the brush tip, holdF 'pen'): 0 at the start, 1-2 along, 3 lift
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short05 people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = (base, over) => merge(base, over);
  const copy = v => JSON.parse(JSON.stringify(v));
  const KEY = (pose, d) => { const k = copy(POSES[pose].keys[d]); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);
  const aim = (s, b, r, z, x2) => Object.assign({ at: 'aim', s: s || 'grip', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);

  // ---- banned colours
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const dist = (a, b) => Math.hypot(...hex(a).map((v, i) => v - hex(b)[i]));
  const banned = h => (typeof h === 'string' && /^#[0-9a-f]{6}$/i.test(h)) ? (dist(h, '#F8CC00') < 40 ? 'shoe yellow' : dist(h, '#86CFEA') < 28 ? 'glow blue' : ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => dist(h, b) < 28) ? 'lavender' : null) : null;
  const walkCol = (o, path) => { for (const k in o) { const v = o[k]; if (isObj(v)) walkCol(v, path + '.' + k); else if (banned(v)) throw new Error('short05 people.js: banned colour ' + banned(v) + ' at ' + path + '.' + k + ' ' + v); } };

  // ---- the base drawings (copies)
  const SAM1 = KEY('stand_v2', 0), BEH = KEY('inspect', 3), GD = KEY('guard_stand', 0);
  const behind = { aB: BEH.aB };

  // ---- new cast
  const LW = 2.75;
  const cast = {};
  cast.viewerA = {
    id: 's05_viewer_a', name: 'Viewer A', role: 'Brain Dose Short 05', ep: 1, seed: 521, expr: 'neutral',
    head: 64, neck: 22, neckW: 23, torso: 180, leg: 314, arm: 280, ankle: 22, hipW: 24, shW: 46, hand: 68, shoe: 104,
    body: { hip: 50, waist: 42, chest: 46, sh: 44, bust: 9 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 },
    skin: '#7a4a33', face: { nose: 'long', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'puffs', color: '#1a1310' },
    top: { type: 'shirt', color: '#8A8A45', sleeve: .96, ease: 10 },
    bottom: { type: 'wide', color: '#2E3A52', w: [58, 50, 48], cuff: 0, lines: '#202a3c' },
    socks: { color: '#2E3A52', h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    cloth: { hem: .8, sleeve: .6, flap: .6 }, acc: {}, over: {}, lw: LW
  };
  cast.viewerB = {
    id: 's05_viewer_b', name: 'Viewer B', role: 'Brain Dose Short 05', ep: 1, seed: 523, expr: 'neutral',
    head: 64, neck: 22, neckW: 25, torso: 184, leg: 316, arm: 284, ankle: 23, hipW: 24, shW: 50, hand: 70, shoe: 110,
    body: { hip: 50, waist: 48, chest: 50, sh: 50, belly: 10 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 27, el: 23, fo: 25, wr: 19 },
    skin: '#e0a986', face: { nose: 'bulb', ear: 1, brow: 1, eyeY: -.54 },
    hair: { type: 'side', color: '#9a948c' },
    top: { type: 'jumper', color: '#C4553D', band: '#F3E6C8', ease: 12, long: .06 },
    bottom: { type: 'wide', color: '#3b3a42', w: [58, 50, 48], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: { glasses: 'round' }, over: {}, lw: LW
  };
  // the imagined painter: drawn as an outline (absent: true), so it reads as Sam's imagining, not a person in the room
  cast.painter = merge(cast.viewerB, { id: 's05_painter', name: 'The imagined painter', seed: 529, hair: { type: 'bun', color: '#3b2a22' },
    top: { type: 'shirt', color: '#F3E6C8', sleeve: .6, roll: 1, ease: 14 }, acc: {} });
  for (const k in cast) walkCol(cast[k], k);

  // ---- poses
  const NEW = {};
  // Sam traces the line in the air: the near hand points at aimF (the line), the far hand behind his back
  const TR = X(SAM1, X(behind, { turn: .45, root: [.05, -.976], lean: 14, bend: 8, tst: 1.03, expr: 'focus', head: { tilt: -8, dx: .07 }, lB: lg(-.16, -.01, 10), lF: lg(.13, 0, 2),
    aF: aim('point', -1, -10, 'front', { lead: .4, up: .1, st: .06 }) }));
  NEW.s05_sam_trace = { loop: true, follow: true, keys: [
    X(TR, { fr: 4 }),
    X(TR, { root: [.055, -.975], lean: 15, head: { tilt: -9, dx: .075 }, fr: 4 }),
    X(TR, { root: [.05, -.977], lean: 14, head: { tilt: -7, dx: .07 }, expr: 'squint', fr: 4 })] };
  // the recoil: the body snaps back, the fingertip does not move (aimF held: the arm stretches)
  NEW.s05_sam_recoil = { loop: false, follow: true, hero: 3, keys: [
    X(TR, { root: [-.05, -.97], lean: -10, bend: -6, skew: -5, tst: .97, shrug: .25, expr: 'o', head: { tilt: 4, dx: -.04 }, lB: lg(-.26, 0, -8), lF: lg(.10, 0, 4),
      aF: aim('point', -1, -10, 'front', { lead: .55, up: .2, st: .32 }), ones: 2 }),
    X(TR, { root: [-.08, -.968], lean: -14, bend: -8, skew: -3, tst: .98, shrug: .3, expr: 'o', head: { tilt: 2, dx: -.05 }, lB: lg(-.30, 0, -10), lF: lg(.08, 0, 4),
      aF: aim('point', -1, -12, 'front', { lead: .6, up: .22, st: .38 }), ones: 2 }),
    X(TR, { root: [-.07, -.972], lean: -11, bend: -6, tst: 1, shrug: .22, expr: 'notice', head: { tilt: 4, dx: -.04 }, lB: lg(-.28, 0, -8), lF: lg(.09, 0, 4),
      aF: aim('point', -1, -12, 'front', { lead: .6, up: .2, st: .36 }), fr: 3 }),
    X(TR, { root: [-.07, -.973], lean: -11, bend: -6, tst: 1, shrug: .18, expr: 'notice', head: { tilt: 6, dx: -.04 }, lB: lg(-.28, 0, -8), lF: lg(.09, 0, 4),
      aF: aim('point', -1, -12, 'front', { lead: .6, up: .2, st: .36 }), fr: 8, settle: 1 })] };
  // the magnifying glass up at aimF (its grip), leaning in, squinting
  const MG = X(SAM1, X(behind, { turn: .45, root: [.05, -.976], lean: 12, bend: 7, tst: 1.02, expr: 'squint', head: { tilt: -4, dx: .08 }, lB: lg(-.16, -.01, 10), lF: lg(.13, 0, 2),
    aF: aim('grip', -1, -40, 'front', { lead: .3, up: .12 }) }));
  NEW.s05_sam_magnify = { loop: true, follow: true, keys: [
    X(MG, { expr: 'focus', fr: 4 }), X(MG, { fr: 6 }), X(MG, { root: [.055, -.975], lean: 13, head: { tilt: -5, dx: .085 }, fr: 6 })] };
  // the glass lowered, standing: the MATCH composition (head tilt by opts.mod: the eyes drift to the plaque)
  const LO = X(SAM1, X(behind, { turn: .4, root: [.02, -.98], lean: 5, bend: 2, expr: 'neutral', head: { tilt: -6, dx: .05 }, aF: aim('grip', -1, -20, 'front') }));
  // drawings 0-1: the far hand hangs loose at his side; 2: the hand on its way down; 3: still behind his back (the cut in)
  const HANG = { aB: am(-.08, .93, 'relax', -1, 4, 'back') }, DROP = { aB: am(-.17, .87, 'relax', -1, 18, 'back') };
  NEW.s05_sam_lower = { loop: true, follow: true, keys: [X(LO, X(HANG, { fr: 10 })), X(LO, X(HANG, { root: [.02, -.982], tst: 1.008, fr: 10 })), X(LO, X(DROP, { fr: 2 })), X(LO, { fr: 4 })] };

  // the guard
  NEW.s05_g_stand = { loop: true, keys: [X(GD, { expr: 'deadpan', fr: 10 }), X(GD, { expr: 'deadpan', head: { tilt: -17 }, fr: 10 })] };
  const TIP = { root: [.02, -1.0], lB: lg(-.06, -.05, 40), lF: lg(.08, -.05, 40) };
  NEW.s05_g_tiptoe = { loop: false, hero: 2, keys: [
    X(GD, { root: [0, -.93], sq: [1.04, .96], expr: 'fussy', head: { tilt: -10 }, aF: am(.20, .50, 'relax', 1, 20, 'front'), fr: 2 }),
    X(GD, X(TIP, { expr: 'deadpan', head: { tilt: -22 }, aF: aim('open', 1, -70, 'front', { ao: [0, .15] }), fr: 2 })),
    X(GD, X(TIP, { expr: 'proud', head: { tilt: -24 }, aF: aim('open', 1, -70, 'front', { ao: [0, .15] }), fr: 8, settle: 1 }))] };
  NEW.s05_g_flip = { loop: false, hero: 3, keys: [
    X(GD, X(TIP, { expr: 'fussy', head: { tilt: -26 }, aF: aim('palm', 1, -90, 'front', { ao: [0, -.35] }), ones: 2 })),
    X(GD, X(TIP, { expr: 'fussy', head: { tilt: -22 }, aF: aim('palm', 1, -100, 'front', { ao: [-.1, -1.05] }), ones: 2 })),
    X(GD, { root: [0, -.93], sq: [1.04, .96], expr: 'proud', head: { tilt: -14 }, aF: am(.20, .55, 'relax', 1, 20, 'front'), fr: 2 }),
    X(GD, { expr: 'proud', head: { tilt: -18 }, fr: 8, settle: 1 })] };
  NEW.s05_g_walk = { loop: true, hold: 1, stride: .14, keys: POSES.walk.keys.map(k => X(copy(k), { lean: 4, turn: .8, head: { tilt: -14 }, expr: 'deadpan' })) };
  NEW.s05_g_reach = { loop: false, hero: 2, keys: [
    X(GD, X(TIP, { expr: 'fussy', head: { tilt: -24 }, aF: aim('grip', 1, -80, 'front'), fr: 3 })),
    X(GD, X(TIP, { expr: 'fussy', head: { tilt: -22 }, aF: aim('grip', 1, -70, 'front', { ao: [.1, .2] }), ones: 2 })),
    X(GD, { root: [0, -.95], expr: 'deadpan', head: { tilt: -14 }, aF: aim('grip', 1, -20, 'front'), fr: 6, settle: 1 })] };
  NEW.s05_g_carry = { loop: true, hold: 1, stride: .12, keys: POSES.walk.keys.map(k => X(copy(k), { lean: 8, turn: .8, head: { tilt: -18 }, expr: 'fussy',
    aF: aim('grip', -1, -60, 'front'), aB: aim('grip', -1, -60, 'back') })) };
  NEW.s05_g_hook = { loop: false, hero: 2, keys: [
    X(GD, { expr: 'fussy', head: { tilt: -16 }, aF: aim('grip', 1, -60, 'front'), fr: 3 }),
    X(GD, { root: [0, -.94], sq: [1.03, .97], expr: 'deadpan', head: { tilt: -14 }, aF: aim('grip', 1, -50, 'front', { ao: [.05, .1] }), ones: 2 }),
    X(GD, { expr: 'proud', head: { tilt: -20 }, fr: 8, settle: 1 })] };

  // the viewers: a frame held at the chest by both sides, looking down at it
  const VB = { turn: .2, root: [0, -.975], lean: 3, expr: 'focus', head: { tilt: 14, dx: .03 }, lB: lg(-.12, 0, -2), lF: lg(.12, 0, 3),
    aF: aim('grip', -1, -80, 'front'), aB: aim('grip', -1, -80, 'front') };
  NEW.s05_v_hold = { loop: true, keys: [X(SAM1, X(VB, { fr: 10 })), X(SAM1, X(VB, { root: [0, -.978], tst: 1.01, head: { tilt: 12, dx: .03 }, fr: 10 }))] };
  // the painter: one brush stroke along aimF
  const PB = X(SAM1, X(behind, { turn: .5, root: [.04, -.95], lean: 18, bend: 8, expr: 'focus', head: { tilt: 14, dx: .06 }, lB: lg(-.2, 0, 6), lF: lg(.2, 0, -2),
    holdF: 'pen', aF: aim('grip', -1, 40, 'front', { lead: .3 }) }));
  NEW.s05_p_paint = { loop: true, follow: true, keys: [X(PB, { fr: 2 }), X(PB, { lean: 20, fr: 2 }), X(PB, { lean: 21, expr: 'squint', fr: 2 }), X(PB, { lean: 16, expr: 'meh', fr: 2 })] };

  const names = [];
  for (const k in NEW) { if (POSES[k]) { console.warn('short05 people.js: pose ' + k + ' exists, skipped'); continue; } POSES[k] = NEW[k]; names.push(k); }

  POPP.short05 = { cast, poses: names, banned, version: '2026-12-16' };
})(typeof window !== 'undefined' ? window : globalThis);
