/* =====================================================================================
   Short 06 cast: "Why You Suddenly Feel Behind in Life"                    short06/kit/people.js
   =====================================================================================
   Owner: the Short 06 director. A plain script. Load it AFTER pop-test/kit/pop_people.js and kit/shorts_people.js:
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../../kit/shorts_people.js"></script>
     <script src="../kit/people.js"></script>

   What it does, and what it never does
     - Adds poses named s06_* to POPP's pose table (POPP._POSES), built from copies of existing drawings (Sam's
       circle_tuesday_v2 and stand_v2, card_catch_read); a name that already exists is never replaced. Everything else
       lives under POPP.short06. No existing pose, cast spec, function or export changes; pop_people.js and
       shorts_people.js are untouched.
     - The new cast are specs in POPP.short06.cast (not in POPP.cast); draw them with POPP.short06.figure.
     - Banned colours are refused at load (throws): within 40 of #F8CC00, within 28 of the lavenders and of #86CFEA.
     - Sam never looks to camera; no victory pose. Sam's age is never given (the bible gives none).

   ---- API -----------------------------------------------------------------------------------------------------
   POPP.short06.cast        { artist19, artist14, artist9, year1, year4 }   (specs for POPP.figure)
   POPP.short06.figure(g, who, o) -> info    who: a cast key above, or any POPP id ('sam'); o = POPP.figure's opts.
   POPP.short06.book(pose, drawing) -> {deg, sideways, open}   how Sam holds the sketchbook on that drawing
   Poses (on 2s; drawings picked by the page with opts.drawing, or played with opts.t):
     s06_sam_book    Sam, the sketchbook in his far hand at his chest (pairHeld = its centre), the pencil in his near
                     hand (holdF 'pen'). 0 grin up at the painting, 1 the eyes down to the plaque (still smiling),
                     2 the smile goes, 3 flat ('meh'), 4-7 the pencil works on the page (scratch loop), 8 the pencil
                     rests on the empty page, head down (the downward glance), 9 the same, a breath.
     s06_lean_out    an artist in her frame: 0 the portrait (brush up, three-quarter), 1 a hand to the frame's edge,
                     2 leaning out over it, head down (the downward glance), 3 held (a breath).
     s06_read        a student reading a paper held at the chest in both hands (the page draws the paper between
                     info.handF and info.handB): 0 reading, 1 the near hand lifts (a page turn), 2 reading on.
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short06 people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;
  if (!POSES.circle_tuesday_v2) throw new Error('short06 people.js: load kit/shorts_people.js first');

  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = (base, over) => merge(base, over);
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);
  const KEY = (pose, d) => { const k = JSON.parse(JSON.stringify((NEW[pose] || POSES[pose]).keys[d])); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };
  const NEW = {};

  // ---- colours (bible 07, editorial)
  const C = { ink: '#16121a', forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', cream: '#F3E6C8', terracotta: '#C4553D',
    slate: '#5F7FA0', teal: '#3E6B6A', moss: '#8A8A45', umber: '#7A5A44', burnt: '#D9783F', rose: '#D9957F' };
  const LW = 2.75;

  // ================================================================== the cast
  const ADULT_W = { body: { hip: 48, waist: 40, chest: 46, sh: 44, bust: 8 }, legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 } };
  const CAST = {};
  // The 19-year-old artist (she): long dark hair, a teal work shirt, sleeves rolled, a paint-spotted apron in cream.
  CAST.artist19 = Object.assign({
    id: 's06_artist19', name: 'The artist, 19', role: 'Brain Dose Short 06', ep: 1, seed: 619, expr: 'neutral',
    head: 64, neck: 22, neckW: 22, torso: 176, leg: 314, arm: 276, ankle: 22, hipW: 23, shW: 44, hand: 66, shoe: 102,
    skin: '#a8674a', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'long', color: '#24180f' },
    top: { type: 'shirt', color: C.teal, sleeve: .62, roll: 1, ease: 10 },
    bottom: { type: 'wide', color: '#3b3a42', w: [56, 48, 46], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    acc: {}, over: {}, lw: LW
  }, ADULT_W);
  // The 14-year-old artist: a teen, a mop of dark hair, a slate jumper.
  CAST.artist14 = {
    id: 's06_artist14', name: 'The artist, 14', role: 'Brain Dose Short 06', ep: 1, seed: 614, expr: 'neutral',
    head: 60, neck: 24, neckW: 20, torso: 168, leg: 300, arm: 262, ankle: 22, hipW: 21, shW: 40, hand: 62, shoe: 98,
    body: { hip: 40, waist: 36, chest: 40, sh: 40 }, legW: { thigh: 38, knee: 26, calf: 28, ankle: 16 }, armW: { up: 23, el: 19, fo: 21, wr: 16 },
    skin: '#e2b08c', face: { nose: 'button', ear: 1, brow: 1, eyeY: -.5 },
    hair: { type: 'mop', color: '#3a2618' },
    top: { type: 'jumper', color: C.slate, band: C.cream, ease: 14, long: .1 },
    bottom: { type: 'wide', color: '#3b3a42', w: [50, 44, 42], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: {}, over: {}, lw: LW
  };
  // The 9-year-old artist: a child (Pip's build), hair in two puffs, a terracotta jumper with a cream band.
  CAST.artist9 = {
    id: 's06_artist9', name: 'The artist, 9', role: 'Brain Dose Short 06', ep: 1, seed: 609, expr: 'neutral',
    head: 62, neck: 12, neckW: 20, torso: 116, leg: 176, arm: 160, ankle: 22, hipW: 18, shW: 38, hand: 56, shoe: 96,
    body: { hip: 34, waist: 32, chest: 34, sh: 36 }, legW: { thigh: 28, knee: 20, calf: 22, ankle: 15 }, armW: { up: 22, el: 18, fo: 19, wr: 15 },
    skin: '#6e3f2a', face: { nose: 'button', ear: 0, brow: 1, eyeY: -.5 },
    hair: { type: 'puffs', color: '#1a1310' },
    top: { type: 'jumper', color: C.terracotta, band: C.cream, ease: 24, low: -.3, long: .3 },
    bottom: { type: 'wide', color: C.forest, w: [40, 36, 34], cuff: 0, lines: '#183022' },
    socks: { color: C.forest, h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    acc: {}, over: {}, lw: LW
  };
  // The readers, Lockwood & Kunda's accounting students: YEAR 1, a young man in a moss jumper; YEAR 4, a young woman
  // in a teal cardigan over cream. Plain and international.
  CAST.year1 = Object.assign({
    id: 's06_year1', name: 'Year 1 reader', role: 'Brain Dose Short 06', ep: 1, seed: 601, expr: 'neutral',
    head: 64, neck: 22, neckW: 24, torso: 182, leg: 318, arm: 282, ankle: 22, hipW: 22, shW: 48, hand: 70, shoe: 108,
    skin: '#c58a5c', face: { nose: 'long', ear: 1, brow: 1, eyeY: -.54 },
    hair: { type: 'trim', color: '#1d1410' },
    top: { type: 'jumper', color: C.moss, band: C.cream, ease: 12, long: .06 },
    bottom: { type: 'wide', color: '#3b3a42', w: [56, 48, 46], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: {}, over: {}, lw: LW
  }, { body: { hip: 46, waist: 42, chest: 48, sh: 48 }, legW: ADULT_W.legW, armW: { up: 26, el: 22, fo: 24, wr: 18 } });
  CAST.year4 = Object.assign({
    id: 's06_year4', name: 'Year 4 reader', role: 'Brain Dose Short 06', ep: 1, seed: 604, expr: 'neutral',
    head: 64, neck: 22, neckW: 23, torso: 180, leg: 314, arm: 280, ankle: 22, hipW: 24, shW: 46, hand: 68, shoe: 104,
    skin: '#e8b996', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'bun', color: '#4a2c1e' },
    top: { type: 'cardigan', color: C.teal, armShade: '#355c5b', inner: C.cream, sleeve: .94, ease: 9, hem: -.14, buttons: C.cream, pocket: 0 },
    bottom: { type: 'wide', color: '#3f4a5a', w: [58, 50, 48], cuff: 0, lines: '#2c3440' },
    socks: { color: '#3f4a5a', h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    acc: {}, over: {}, lw: LW
  }, ADULT_W);

  // ---- banned colours, checked on every string in the cast
  const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const near = (a, b, d) => { const p = hexRGB(a), q = hexRGB(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) <= d; };
  (function guard(o, path) {
    if (typeof o === 'string' && /^#[0-9a-f]{6}$/i.test(o)) {
      if (near(o, '#F8CC00', 40) || near(o, '#86CFEA', 28) || ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => near(o, b, 28))) throw new Error('short06 people.js: banned colour at ' + path + ' ' + o);
    } else if (o && typeof o === 'object') for (const k in o) guard(o[k], path + '.' + k);
  })({ CAST, C }, 'short06');

  // ================================================================== Sam with the sketchbook
  // circle_tuesday_v2's hold: the slip (here the sketchbook) in his far hand at the chest, the pencil in his near hand.
  const CT = d => KEY('circle_tuesday_v2', d);
  const BOOK = {};   // pose -> per drawing {deg, sideways, open}
  NEW.s06_sam_book = { loop: false, follow: true, hero: 0, keys: [
    X(CT(0), { head: { tilt: -24, dx: .02 }, expr: 'grin', fr: 2 }),                                  // 0 grins up at the painting
    X(CT(0), { head: { tilt: 18, dx: .04 }, expr: 'smile', fr: 2 }),                                   // 1 the eyes down: the plaque
    X(CT(0), { head: { tilt: 12, dx: .03 }, expr: 'neutral', fr: 2 }),                                 // 2 the smile goes
    X(CT(0), { head: { tilt: 8, dx: .02 }, shrug: .08, expr: 'meh', fr: 4 }),                          // 3 flat
    X(CT(1), { head: { tilt: 24 }, expr: 'meh', fr: 1 }),                                              // 4 the pencil works
    X(CT(2), { head: { tilt: 24 }, expr: 'meh', fr: 1 }),                                              // 5
    X(CT(3), { head: { tilt: 25 }, expr: 'meh', fr: 1 }),                                              // 6
    X(CT(4), { head: { tilt: 24 }, expr: 'meh', fr: 1 }),                                              // 7
    X(CT(4), { head: { tilt: 28, dx: .04 }, expr: 'wistful', fr: 4 }),                                 // 8 the pencil rests on the page: the downward glance
    X(CT(4), { head: { tilt: 29, dx: .04 }, tst: 1.01, expr: 'wistful', fr: 8, settle: 1 })] };       // 9 held, a breath
  BOOK.s06_sam_book = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(d => ({ deg: 0, sideways: d >= 4 && d <= 7, open: 1 }));

  // ================================================================== the artists: leaning out of the frame
  const STAND = KEY('stand_v2', 0);
  const LO = x2 => X(STAND, X({ turn: .4, tuck: .5, root: [0, -.98], lB: lg(-.12, 0, -2), lF: lg(.12, 0, 3) }, x2));
  NEW.s06_lean_out = { loop: false, follow: true, hero: 0, keys: [
    LO({ lean: -2, head: { tilt: 4, dx: .03 }, expr: 'calm', holdF: 'pen', aF: am(.30, .36, 'grip', -1, 0, 'front', { ra: -70 }), aB: am(.04, .9, 'relax', -1, 3, 'back'), fr: 4 }),   // 0 the portrait, brush up
    LO({ lean: 10, bend: 4, head: { tilt: 16, dx: .04 }, expr: 'neutral', aF: am(.58, .34, 'open', -1, -20, 'front'), aB: am(.30, .55, 'relax', -1, 0, 'back'), fr: 2 }),          // 1 a hand to the frame's edge
    LO({ root: [.03, -.97], lean: 26, bend: 8, head: { tilt: 34, dx: .05 }, expr: 'neutral', aF: am(.62, .46, 'grip', -1, -10, 'front'), aB: am(.52, .52, 'grip', -1, -10, 'back'), fr: 3 }),   // 2 leaning out, head down
    LO({ root: [.03, -.97], lean: 27, bend: 8, tst: 1.01, head: { tilt: 36, dx: .05 }, expr: 'neutral', aF: am(.62, .46, 'grip', -1, -10, 'front'), aB: am(.52, .52, 'grip', -1, -10, 'back'), fr: 8, settle: 1 })] };   // 3 held

  // ================================================================== the readers
  // held at the chest by both hands (the page draws the paper over the hands: between info.handF and info.handB)
  const RDK = x2 => X(STAND, X({ turn: .3, tuck: .5, root: [0, -.98], lean: 3, lB: lg(-.12, 0, -2), lF: lg(.12, 0, 3), head: { tilt: 22, dx: .04 }, expr: 'neutral',
    aF: am(.42, .30, 'grip', -1, -80, 'front'), aB: am(.30, .32, 'grip', -1, -80, 'back') }, x2));
  NEW.s06_read = { loop: false, follow: true, hero: 0, keys: [
    RDK({ fr: 4 }),                                                                                                   // 0 reading
    RDK({ head: { tilt: 16 }, aF: am(.50, .12, 'open', -1, -40, 'front'), fr: 2 }),                                  // 1 the near hand lifts: a page turn
    RDK({ head: { tilt: 24 }, fr: 8, settle: 1 })] };                                                                // 2 reading on

  // ---- register (never replacing an existing pose)
  const names = [];
  for (const n of Object.keys(NEW)) {
    if (Object.prototype.hasOwnProperty.call(POSES, n)) { if (W.console) W.console.warn('short06 people.js: ' + n + ' exists; not replaced'); continue; }
    POSES[n] = NEW[n]; names.push(n);
  }
  function figure(g, who, o) { return POPP.figure(g, CAST[who] || who, o || {}); }
  POPP.short06 = { cast: CAST, C, poses: names, figure, book: (pose, d) => (BOOK[pose] || [])[d] || null };
})(typeof window !== 'undefined' ? window : globalThis);
