/* =====================================================================================
   Short 08 cast: "Why You Want to Do Everything but Do Nothing" (The Hallway)   short08/kit/people.js
   =====================================================================================
   Owner: the Short 08 director. A plain script. Load it AFTER pop-test/kit/pop_people.js and kit/shorts_people.js:
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../../kit/shorts_people.js"></script>
     <script src="../kit/people.js"></script>

   What it does, and what it never does
     - Adds poses named s08_* to POPP's pose table (POPP._POSES), built from copies of existing drawings (stand_v2,
       run, reach_v2, startled_v2); a name that already exists is never replaced. Everything else lives under
       POPP.short08. No existing pose, cast spec, function or export changes; pop_people.js and shorts_people.js are
       untouched.
     - The new cast member is a spec in POPP.short08.cast (not in POPP.cast); draw her with POPP.short08.figure.
     - Banned colours are refused at load (throws): within 40 of #F8CC00, within 28 of the lavenders and of #86CFEA.
     - No camera looks; the last beat is quiet pride, not a victory pose.

   ---- API -----------------------------------------------------------------------------------------------------
   POPP.short08.cast        { player }   the woman with one free hour (specs for POPP.figure)
   POPP.short08.figure(g, who, o) -> info    who: a cast key above, or any POPP id; o = POPP.figure's opts.
   Poses (on 2s; drawings picked by the page with opts.drawing; aims with opts.aimF, canvas px):
     s08_skid     the cold open, facing +1, travelling right: 0 the slide (heel planted, leaning back, arms flung),
                  1 deeper, 2 the stop (the body pitches forward), 3 back on her heels, 4 settled, looking up.
     s08_stand    0 standing, eyes up to the doors (hopeful), 1 the same, a breath, 2 a glance back over her
                  shoulder (alarm), 3 hands on hips, quiet pride, 4 the same, a breath (chin up a touch).
     s08_reach    the near hand out to a door (opts.aimF = the handle, canvas px): 0 the lean in, 1 reaching (on
                  aim), 2 the fingers on it.
     s08_tap      a tap on a handle (opts.aimF): 0 arriving (the arm comes up), 1 TAP (the hand on aim, squash),
                  2 the recoil (the hand off, the body already turning to go).
     s08_dash     an 8-drawing run on 2s ('run' with her lean and focus), stride .3 leg a drawing.
     s08_brake    from the dash: 0 the brake (heels in, leaning back), 1 settled.
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short08 people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;
  if (!POSES.circle_tuesday_v2) throw new Error('short08 people.js: load kit/shorts_people.js first');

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
    slate: '#5F7FA0', teal: '#3E6B6A', moss: '#8A8A45', umber: '#7A5A44', burnt: '#D9783F', rose: '#D9957F', roseDeep: '#B9705C' };
  const LW = 2.75;

  // ================================================================== the cast
  // The player: a woman in her thirties with one free hour. A dark bob, a rose cardigan over a cream top, slate-navy
  // trousers, cream trainers (the soles that skid). Plain, international, no logos.
  const CAST = {};
  CAST.player = {
    id: 's08_player', name: 'The player', role: 'Brain Dose Short 08', ep: 1, seed: 808, expr: 'neutral',
    head: 64, neck: 22, neckW: 22, torso: 176, leg: 316, arm: 278, ankle: 22, hipW: 23, shW: 44, hand: 66, shoe: 104,
    body: { hip: 48, waist: 40, chest: 46, sh: 44, bust: 8 }, legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 },
    skin: '#b97a56', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'bob', color: '#2a1a12' },
    top: { type: 'cardigan', color: C.rose, armShade: C.roseDeep, inner: C.cream, sleeve: .94, ease: 10, hem: -.12, buttons: C.cream, pocket: 0 },
    bottom: { type: 'wide', color: '#34405a', w: [56, 48, 46], cuff: 0, lines: '#262f44' },
    socks: { color: C.cream, h: .1 },
    shoes: { type: 'trainer', color: C.cream, sole: '#e9dcc0', stripe: C.terracotta },
    acc: {}, over: {}, lw: LW
  };

  // ---- banned colours, checked on every string in the cast
  const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const near = (a, b, d) => { const p = hexRGB(a), q = hexRGB(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) <= d; };
  (function guard(o, path) {
    if (typeof o === 'string' && /^#[0-9a-f]{6}$/i.test(o)) {
      if (near(o, '#F8CC00', 40) || near(o, '#86CFEA', 28) || ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => near(o, b, 28))) throw new Error('short08 people.js: banned colour at ' + path + ' ' + o);
    } else if (o && typeof o === 'object') for (const k in o) guard(o[k], path + '.' + k);
  })({ CAST, C }, 'short08');

  // ---- revision (18 Dec 2026, the review): a smaller, natural open hand for the panic beats (the reach, the glance, the
  // tap's recoil, the brake) in place of the big flat splayed one (reach_v2's oversized hand: hk 1.3, splay 1.7); and
  // the far arm with a soft elbow while she stands (it hung stiffly straight)
  const SOFT = { hk: .9, splay: .78, fing: .88 };
  const FAR = (x, y, r) => am(x, y, 'relax', 1, r, 'back');

  // ================================================================== the skid (cold open)
  const STAND = KEY('stand_v2', 0);
  const SK = x2 => X(STAND, X({ turn: .7, tuck: .3 }, x2));
  NEW.s08_skid = { loop: false, follow: true, hero: 0, keys: [
    SK({ root: [-.16, -.84], lean: -20, bend: -6, skew: -8, head: { tilt: -10, dx: -.02 }, expr: 'o',
      lF: lg(.40, -.02, -26, 1), lB: lg(-.30, 0, 8, 1), aF: am(-.42, .12, 'open', 1, 40, 'back', { splay: 1.5 }), aB: am(.52, .02, 'open', -1, -40, 'front', { splay: 1.5 }), fr: 2 }),     // 0 the slide
    SK({ root: [-.18, -.80], lean: -24, bend: -7, skew: -9, sq: [1.04, .96], head: { tilt: -12, dx: -.02 }, expr: 'o',
      lF: lg(.42, -.02, -30, 1), lB: lg(-.32, 0, 10, 1), aF: am(-.46, .04, 'open', 1, 50, 'back', { splay: 1.6 }), aB: am(.56, -.06, 'open', -1, -50, 'front', { splay: 1.6 }), fr: 2 }),   // 1 deeper
    SK({ root: [.06, -.93], lean: 16, bend: 6, head: { tilt: 8, dx: .04 }, expr: 'o',
      lF: lg(.20, 0, 0, 1), lB: lg(-.18, -.04, 16, 1), aF: am(.40, .30, 'open', -1, -30, 'front', { splay: 1.3 }), aB: am(.30, .40, 'open', -1, -20, 'back', { splay: 1.3 }), fr: 2 }),   // 2 the stop: pitches forward
    SK({ turn: .45, root: [0, -.975], lean: -4, head: { tilt: -4, dx: .02 }, expr: 'notice',
      lF: lg(.14, 0, 3, 1), lB: lg(-.14, 0, -2, 1), aF: am(.10, .80, 'relax', -1, 0, 'front'), aB: FAR(-.16, .80, 20), fr: 2 }),   // 3 back on her heels (the far arm still swinging)
    SK({ turn: .3, root: [0, -.985], lean: -2, head: { tilt: -14, dx: .02 }, expr: 'hopeful',
      lF: lg(.12, 0, 3, 1), lB: lg(-.13, 0, -2, 1), aF: am(.02, .94, 'relax', -1, 2, 'front'), aB: FAR(-.12, .86, 14), fr: 6, settle: 1 })] };   // 4 settled, looking up

  // ================================================================== standing beats
  // 3 / 4, hands on hips (revision): each fist set on her own waist, just inside the cardigan's edge, the elbows out,
  // so the bent arms read as two clean triangles; with her mark moved to x 456 (short08.html HALL2_X) her body covers
  // the piano door's handle and the near elbow sits over the cream room wall, clear of the door
  const HIPF = am(.07, .41, 'fist', 1, 110, 'front', { hk: .92 }), HIPB = am(-.08, .41, 'fist', 1, 110, 'back', { hk: .92 });
  NEW.s08_stand = { loop: false, follow: true, hero: 0, keys: [
    X(STAND, { turn: .3, head: { tilt: -14, dx: .02 }, expr: 'hopeful', aB: FAR(-.12, .86, 14), fr: 6 }),                             // 0 eyes up to the doors
    X(STAND, { turn: .3, tst: 1.01, head: { tilt: -13, dx: .02 }, expr: 'hopeful', aB: FAR(-.10, .87, 10), fr: 6, settle: 1 }),      // 1 a breath
    X(STAND, { turn: .55, lean: -4, head: { tilt: -2, dx: -.04 }, look: 0, expr: 'o', aF: am(.14, .70, 'open', -1, -10, 'front', SOFT), fr: 2 }),   // 2 a glance back (alarm)
    X(STAND, { turn: .2, root: [0, -.985], lean: -3, head: { tilt: -8, dx: .02 }, expr: 'calm',
      aF: HIPF, aB: HIPB, lF: lg(.16, 0, 6, 1), lB: lg(-.16, 0, -4, 1), fr: 6 }),          // 3 hands on hips: quiet pride
    X(STAND, { turn: .2, root: [0, -.988], lean: -4, tst: 1.012, head: { tilt: -11, dx: .02 }, expr: 'calm',
      aF: HIPF, aB: HIPB, lF: lg(.16, 0, 6, 1), lB: lg(-.16, 0, -4, 1), fr: 8, settle: 1 })] };   // 4 a breath, chin up

  // ================================================================== the reach and the tap (aimed at a handle)
  const R3 = KEY('reach_v2', 3), R4 = KEY('reach_v2', 4);
  NEW.s08_reach = { loop: false, follow: true, hero: 1, keys: [
    X(R3, { expr: 'hopeful', head: { tilt: 6 }, aF: Object.assign({ at: 'aim', ao: [-.4, 0], s: 'open' }, SOFT), fr: 2 }),            // 0 the lean in
    X(R4, { expr: 'hopeful', head: { tilt: 8 }, aF: Object.assign({ at: 'aim', ao: [0, 0], s: 'open' }, SOFT), aB: { s: 'relax' }, fr: 2 }),   // 1 reaching (on aim)
    X(R4, { expr: 'smile', head: { tilt: 8 }, aF: Object.assign({ at: 'aim', ao: [0, 0], s: 'grip' }, SOFT), aB: { s: 'relax' }, fr: 4, settle: 1 })] };  // 2 the fingers on it
  const TP = x2 => X(STAND, X({ turn: .6, root: [.04, -.965], lean: 8, bend: 3, expr: 'focus', head: { tilt: 6, dx: .04 },
    lF: lg(.24, 0, -2, 1), lB: lg(-.22, -.02, 14, 1), aB: am(-.30, .60, 'fist', 1, 30, 'back') }, x2));
  NEW.s08_tap = { loop: false, follow: true, hero: 1, keys: [
    TP({ aF: { at: 'aim', ao: [-.5, -.2], h: [.7, .3], s: 'point', b: -1, r: -10, z: 'front' }, fr: 1 }),                           // 0 the arm comes up
    TP({ lean: 11, aF: { at: 'aim', ao: [0, 0], h: [.9, .3], s: 'point', b: -1, r: -10, z: 'front' }, sq: [1.03, .97], fr: 2 }),   // 1 TAP
    TP({ lean: 4, turn: .5, head: { tilt: 0, dx: 0 }, aF: am(.36, .46, 'open', -1, -20, 'front', SOFT), fr: 2 })] };                                  // 2 off it

  // ================================================================== the dash
  const RUNK = POSES.run.keys.map(k => { const q = JSON.parse(JSON.stringify(k)); return X(q, { lean: 18, expr: 'focus', head: { tilt: -2 } }); });
  NEW.s08_dash = { loop: true, hold: 1, stride: .3, follow: true, keys: RUNK.map(k => X(k, { fr: 1 })) };
  NEW.s08_brake = { loop: false, follow: true, keys: [
    X(STAND, { turn: .7, root: [-.06, -.92], lean: -12, skew: -5, expr: 'focus', head: { tilt: -4 }, lF: lg(.30, 0, -18, 1), lB: lg(-.18, 0, 6, 1),
      aF: am(.40, .30, 'open', -1, -30, 'front', SOFT), aB: am(-.30, .40, 'open', 1, 30, 'back', SOFT), fr: 2 }),
    X(STAND, { turn: .6, root: [.02, -.97], lean: 2, expr: 'focus', head: { tilt: 2 }, lF: lg(.16, 0, 0, 1), lB: lg(-.14, 0, 0, 1), fr: 4, settle: 1 })] };

  // ---- register (never replacing an existing pose)
  const names = [];
  for (const n of Object.keys(NEW)) {
    if (Object.prototype.hasOwnProperty.call(POSES, n)) { if (W.console) W.console.warn('short08 people.js: ' + n + ' exists; not replaced'); continue; }
    POSES[n] = NEW[n]; names.push(n);
  }
  function figure(g, who, o) { return POPP.figure(g, CAST[who] || who, o || {}); }
  POPP.short08 = { cast: CAST, C, poses: names, figure };
})(typeof window !== 'undefined' ? window : globalThis);
