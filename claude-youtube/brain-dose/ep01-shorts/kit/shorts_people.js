/* shorts_people.js: the cast's new poses for the two Brain Dose Ep01 companion Shorts (9:16). Owner: Characters.
 *
 * Load it AFTER pop-test/kit/pop_people.js (and pop_world.js):
 *   <script src="../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../../../pop-test/kit/pop_people.js"></script>
 *   <script src="../kit/shorts_people.js"></script>
 * then call POPP.figure(g, who, {pose: '<a name below>', ...}) as for any pose.
 *
 * What it does, and what it never does
 *   - It adds new poses to POPP's pose table (POPP._POSES, the table POPP.figure reads) and puts its own helpers under
 *     POPP.shorts. It changes no existing pose, no existing function and no existing export: pop_people.js is untouched.
 *     A name that already exists is never replaced (a console warning, and that pose is skipped).
 *   - POPP.poses and POPP.v2 are snapshots taken when pop_people.js loaded, so they do not list these poses: the Ep01
 *     sheets and proofs that enumerate them see exactly what they saw before. POPP.shorts.poses lists the new ones.
 *   - All poses are on 2s (the Shorts' rule), with eased spacing and no smears on Future Sam. Only Future Sam looks to
 *     camera (sip_look, once). Nobody here stamps (stamping belongs to the guard: stamp_v2).
 *
 * Held things (items, cards, books): the kit's own mechanism, as lift_v2's pair
 *   A drawing that holds something gives its centre two ways, both in page px and exact:
 *     info.pairHeld        = the held item's centre (the kit's name for it, from lift_v2);
 *     holdF / holdB as a function (g, arg): arg.pair = the same point, drawn at the hand's layer (over the torso and the
 *                          far arm, under the near hand). On a drawing where nothing is held arg.pair is absent: draw nothing.
 *   POPP.shorts.held(pose, drawing, facing) -> {deg, rot (radians, page: mirrored for facing -1), ...} or null: the item's
 *   rotation and any extras (a book's open 0-1, a phone's flip 0-1). A card held by its edge in one hand (note_drop)
 *   uses the kit's card frame instead: holdB as a function gets arg.card {x, y, rot, s, sy, w, h}, info.propB its centre.
 *   POPP.shorts.release(pose) = the drawing on which a held thing leaves the hands (its frame there is the fall's start).
 *
 * Poses (local x = the way he faces; facings, marks and scales from the directors' boards)
 * ---- Short 02 (Look B), Future Sam seated on POPW.cloud (opts.seat = the cloud's seat), facing +1
 *   sip_look      0:02-0:05. From a sip: the cup comes down a little, the eye slides to camera, the head to camera
 *                 (deadpan, held 1.5 s: drawing 3), the head back (the eye last), the cup up, a sip, the cup down to
 *                 accept_s2's rest. His one camera look in the Short. 8 drawings.
 *   sip_loop      a calm loop: rest, the cup up, a sip, down, rest. 6 drawings.
 *   accept_s2     accept_v2 without the teapot (the far hand rests on the cloud as in cloud_sit), so the Short's tea
 *                 things are the cup alone; otherwise drawing for drawing accept_v2. Use it, or accept_v2 with the pot.
 *   cup_down      0:26.6. The cup onto POPW.cloud's saucer (opts.aimF = C.saucer), CLINK on drawing 2 (= pour_v2 11),
 *                 the fingers leave the handle, the hand rests on his thigh. From drawing 3 the cup is not in his hand:
 *                 POPP.shorts.cupOnSaucer(g, opts) draws it on the saucer (the kit's cup alone; call it before the figure).
 *   note_drop     0:27-0:30, after cup_down (same opts, aimF = C.saucer). The near hand into the vest, the note card out,
 *                 held out over the cloud's front edge by its top edge (hanging, text level), RELEASE on drawing 7 (the
 *                 fingers open), he watches it go, placidly, then the hand back to the cup on the saucer and up to rest.
 *                 The card: holdF as a function gets arg.card {x, y, rot, s, sy, w, h} on drawings 3-7 (info.propF = its
 *                 centre), as catch_sign_v2's card. 14 drawings.
 * ---- Short 02, Present Sam standing, facing +1
 *   toss_up       0:05-0:12. Underarm two-hand toss upward, the gym bag by its handles (both hands on them, the bag
 *                 hanging below): hold low, dip (the swing back), the swing up, RELEASE (drawing 3, frame 10: arms up,
 *                 eyes up), follow, settle. 4 4 2 2 4 8 frames. info.pairHeld = the bag's centre on 0-3.
 *   toss_up_small the same swing with a pair of books held by their sides.
 *   toss_flick    a one-hand underarm flick (the tickets): 0 hold, 1 back, 2 RELEASE, 3 follow, 4 settle.
 *   card_catch_read 0:29-0:33. Looks up, both hands rise, the catch at chest height (drawing 3), brings it in, reads it.
 *                 The card (POPP.shorts.size.card, px at scale 1: 420 x 300 page px at .76) held by its sides, the hands
 *                 at most 165 px (scale 1) either side of its centre.
 *   calendar_clear 0:33-0:43. The calendar on his right: the near hand into the square (opts.aimF = the square's centre,
 *                 page px), pulls the block out, sets it aside low, takes the book from his far hand and places it in
 *                 the square (aimF again), a pat, a step back, a small breath. No victory.
 *   phone_down_read 0:49-0:54. Beside the stack, the closed book in his far hand: watches the phone ringing on the
 *                 stack, the near hand to it (opts.aimF = the phone's centre, page px), turns it face down (held
 *                 flip 0 .5 1), the hand back, both hands bring the book up, open it, reading. No camera glance.
 */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('shorts_people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;

  // ---- pop_people.js's own helpers (it does not export them), copied as they are there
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
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  // an existing pose's drawing as a base: a deep copy (the original is never touched), timing and cloth fields dropped
  const KEY = (pose, d) => { const k = JSON.parse(JSON.stringify(POSES[pose].keys[d])); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };

  const NEW = {};
  const HELD = {};   // pose -> per-drawing {deg, ...} | null
  const REL = {};    // pose -> the release drawing

  // ---- the bases, taken from the Ep01 poses (copies)
  const SAM1 = KEY('stand_v2', 0);       // Sam's upright idle (feet under the hips, tuck .7)
  const FS = KEY('cloud_sit', 0);        // Future Sam seated on the cloud
  const TAC = KEY('accept_v2', 3);       // ... with the cup by its handle in the near hand (and the teapot in the far one)
  const HAND = 72, FCS = 2.2;            // Sam's hand size (px at scale 1); the kit's card size (= World's movingCard at s .5)
  const FREST = FS.aB;                   // the far hand resting on the cloud behind him (cloud_sit)

  // ================================================================== Short 02: Future Sam
  // The Short's tea things are the cup alone: the far hand rests on the cloud (no teapot).
  const T0 = X(TAC, { holdB: null, aB: null });
  T0.aB = JSON.parse(JSON.stringify(FREST));
  NEW.accept_s2 = { loop: false, hero: 1, keys: POSES.accept_v2.keys.map(k => { const q = X(JSON.parse(JSON.stringify(k)), { holdB: null }); q.aB = JSON.parse(JSON.stringify(FREST)); return q; }) };
  // the cup at his lips: held by its handle with the fist on the far side (ra 180), so the cup sits between the hand and
  // the mouth; at 'chin' so it follows the head
  const SIPH = (ao, tilt, x2) => Object.assign({ at: 'chin', ao, s: 'grip', b: -1, r: 0, z: 'front', ra: 180, cupTilt: tilt }, x2);
  const CUPLOW = (h, ra, tilt) => am(h[0], h[1], 'grip', -1, 0, 'front', { ra, cupTilt: tilt || 0 });
  const SIP = (x2) => X(T0, X({ lean: -5, head: { tilt: -12 }, expr: 'serene', aF: SIPH([1.48, .08], -18) }, x2));
  NEW.sip_look = { loop: false, hero: 3, keys: [
    SIP({ fr: 4 }),                                                                                       // 0 a sip
    X(T0, { lean: -3, head: { tilt: 2 }, aF: CUPLOW([.30, .12], 180), fr: 3 }),                          // 1 the cup comes down a little
    X(T0, { lean: -3, head: { tilt: 6 }, expr: 'deadpanb', aF: CUPLOW([.30, .12], 180), fr: 2 }),         // 2 the eye slides to camera
    X(T0, { lean: -3, head: { tilt: 0, front: 1 }, expr: 'deadpan', aF: CUPLOW([.30, .12], 180), fr: 18 }),   // 3 the head to camera: held (1.5 s)
    X(T0, { lean: -3, head: { tilt: 6 }, expr: 'deadpanb', aF: CUPLOW([.30, .12], 180), fr: 2 }),         // 4 the head back, the eye last
    X(T0, { lean: -4, head: { tilt: -4 }, aF: CUPLOW([.34, -.02], 180, -8), fr: 2 }),                     // 5 the cup up
    SIP({ fr: 6 }),                                                                                       // 6 sips again
    X(T0, { head: { tilt: -2 }, fr: 4, settle: 1 })] };                                                   // 7 down: accept_s2's rest
  NEW.sip_loop = { loop: true, keys: [
    X(T0, { head: { tilt: -6 }, fr: 6 }),                                                                 // 0 rest
    X(T0, { lean: -4, head: { tilt: -4 }, aF: CUPLOW([.34, -.02], 180, -8), fr: 2 }),                     // 1 the cup up
    SIP({ fr: 5 }),                                                                                       // 2 a sip
    SIP({ lean: -6, head: { tilt: -16 }, aF: SIPH([1.46, .10], -26), fr: 3 }),                            // 3 ... a little more
    X(T0, { lean: -3, head: { tilt: 0 }, aF: CUPLOW([.32, .08], 180), fr: 2 }),                           // 4 down
    X(T0, { head: { tilt: -6 }, fr: 6 })] };                                                              // 5 rest
  // cup_down: the cup onto POPW.cloud's saucer (opts.aimF = C.saucer; without it, beside the near knee as pour_v2), the
  // CLINK on drawing 2 (= pour_v2 11), the fingers leave the handle, the hand rests on his knee. From drawing 3 the cup
  // is no longer his: draw it on the saucer with POPP.shorts.cupOnSaucer(g, opts) (the same opts), before the figure.
  const CUPAO = e => [-.96 + e[0], -.24 + e[1]], SAUCER = e => add([.37, .03], CUPAO(e));
  const ONS = (e, x2) => Object.assign({ at: 'aim', kn: 'F', ko: SAUCER(e), ao: CUPAO(e), s: 'grip', b: -1, r: 0, z: 'front', ra: 0 }, x2);
  const KNEE = (x2) => Object.assign({ kn: 'F', ko: [-1.0, -.36], s: 'relax', hs: 'relax', b: -1, r: -10, z: 'front' }, x2);   // the near hand resting on his thigh
  NEW.cup_down = { loop: false, hero: 2, keys: [
    X(T0, { head: { tilt: -4 }, fr: 2 }),                                                                 // 0 rest
    X(T0, { lean: 6, head: { tilt: 12 }, aF: ONS([0, -.5]), fr: 2 }),                                    // 1 down to the saucer (eased: near the end)
    X(T0, { lean: 8, head: { tilt: 14 }, aF: ONS([0, 0]), fr: 3 }),                                      // 2 CLINK: on the saucer
    X(T0, { holdF: null, lean: 5, head: { tilt: 10 }, aF: ONS([-.10, -.30], { s: 'relax', hs: 'relax' }), fr: 2 }),   // 3 lets go
    X(T0, { holdF: null, lean: 1, head: { tilt: 0 }, aF: KNEE(), fr: 4, settle: 1 })] };                // 4 the hand on his knee
  // note_drop (after cup_down): the near hand into the vest, the card out, held out over the cloud's front edge by its top
  // edge, the card hanging level below the fingers (ra 0, its centre under the fist: cu .3, cv .85); the fingers open
  // (release); he watches it go; the hand goes back to the cup on the saucer (aimF = C.saucer) and lifts it: rest.
  const NC = (h, x2) => am(h[0], h[1], 'grip', -1, 0, 'front', Object.assign({ ra: 0, cs: FCS, cu: .30, cv: .85 }, x2));
  const ND = (x2) => X(T0, X({ holdF: null }, x2));
  NEW.note_drop = { loop: false, hero: 6, keys: [
    ND({ aF: KNEE(), fr: 2 }),                                                                            // 0 = cup_down 4
    ND({ head: { tilt: 6 }, aF: am(.10, .36, 'relax', -1, -40, 'front'), fr: 2 }),                       // 1 the hand to the vest
    ND({ head: { tilt: 10 }, aF: am(.06, .26, 'grip', -1, -70, 'front'), fr: 2 }),                       // 2 into it
    ND({ head: { tilt: 12 }, holdF: 'card', aF: NC([.30, .24]), fr: 2 }),                                // 3 the card out
    ND({ lean: 2, head: { tilt: 16 }, holdF: 'card', aF: NC([.62, .12]), fr: 2 }),                        // 4 out
    ND({ lean: 3, head: { tilt: 20 }, holdF: 'card', aF: NC([.86, .08]), fr: 3 }),                        // 5 over the front edge
    ND({ lean: 3, head: { tilt: 22 }, holdF: 'card', aF: NC([.87, .09]), fr: 3 }),                        // 6 held: a placid beat
    ND({ lean: 3, head: { tilt: 24 }, holdF: 'card', aF: NC([.87, .08], { s: 'open', splay: 1.2 }), fr: 2 }),   // 7 RELEASE: the fingers open
    ND({ lean: 4, head: { tilt: 30 }, aF: am(.86, .08, 'open', -1, 0, 'front', { ra: 10 }), fr: 3 }),     // 8 the hand stays; he watches it go
    ND({ lean: 4, head: { tilt: 36 }, aF: am(.80, .14, 'relax', -1, 0, 'front', { ra: 30 }), fr: 3 }),    // 9 ... down
    ND({ lean: 6, head: { tilt: 16 }, aF: ONS([-.10, -.30], { s: 'relax', hs: 'relax' }), fr: 2 }),      // 10 back to the cup
    X(T0, { lean: 8, head: { tilt: 14 }, aF: ONS([0, 0]), fr: 2 }),                                      // 11 takes it
    X(T0, { lean: 5, head: { tilt: 8 }, aF: ONS([0, -.5]), fr: 2 }),                                     // 12 up off the saucer
    X(T0, { head: { tilt: -4 }, fr: 6, settle: 1 })] };                                                   // 13 rest (accept_s2's)
  REL.note_drop = 7;

  // ================================================================== Short 02: Present Sam
  // Held items: the hand's info point (hi 'aim': the aimed point; hi 'palm': the palm's centre) + po = the item's centre
  // (info.pairHeld / arg.pair). Aims (ap) are px at scale 1 from his mark, +x = the way he faces, y up negative.
  const PSB = X(SAM1, { turn: .32, expr: 'blank', head: { tilt: 10, dx: .04 } });
  // GRAB: a hand closing on a point p (hi 'aim': info.handX = p), the wrist .3 hand behind it along the hand's angle ra;
  // c = the held item's centre (po = c - p)
  const GRAB = (p, c, s, z, x2) => { const ra = (x2 && x2.ra != null) ? x2.ra : 0, A = ra * Math.PI / 180;
    return Object.assign({ at: 'aim', ap: p, ao: [-Math.cos(A) * .30, -Math.sin(A) * .30], s: s || 'grip', b: -1, r: 0, ra, hi: 'aim', z: z || 'front' }, c ? { po: sub(c, p) } : {}, x2); };
  const RT = (v, deg) => { const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r); return [v[0] * c - v[1] * s, v[0] * s + v[1] * c]; };
  // ---- toss_up: G = where the hands close (both on the bag's handles: hx 10, the bag hanging hang below; or on a pair of
  // books' sides: hx 70, hang 0), the item turned deg about G
  const TOSS = (hx, hang, D) => {
    const two = (G, deg, s, ra, x2) => { const c = add(G, RT([0, hang], deg));
      return { aF: GRAB(add(G, RT([hx, 0], deg)), c, s, 'front', Object.assign({ ra }, x2)), aB: GRAB(sub(G, RT([hx, 0], deg)), null, s, 'back', Object.assign({ ra: hang ? ra : ra + 180 }, x2)) }; };
    const G = [[60, -300, D[0], 70], [24, -235, D[1], 80], [180, -470, D[2], 10], [120, -800, D[3], -70]];
    return { loop: false, follow: true, hero: 3, keys: [
      X(PSB, X(two(G[0], G[0][2], 'grip', G[0][3]), { head: { tilt: -22, dx: .03 }, expr: 'neutral', fr: 2 })),                         // 0 hold low, eyes on the cloud
      X(PSB, X(two(G[1], G[1][2], 'grip', G[1][3]), { root: [.02, -.93], lean: 14, bend: 5, head: { tilt: -14, dx: .04 }, expr: 'neutral', lB: lg(-.16, 0, -4), lF: lg(.14, 0, 4), fr: 2 })),   // 1 dip: the swing back
      X(PSB, X(two(G[2], G[2][2], 'grip', G[2][3]), { root: [0, -.985], lean: -2, head: { tilt: -28, dx: .02 }, expr: 'neutral', fr: 1 })),      // 2 the swing up
      X(PSB, X(two(G[3], G[3][2], 'open', G[3][3], { splay: 1.15 }), { root: [0, -1.01], lean: -7, tst: 1.03, head: { tilt: -40 }, expr: 'notice', lB: lg(-.13, -.02, 18), lF: lg(.11, -.02, 20), fr: 1 })),   // 3 RELEASE
      X(PSB, { root: [0, -.99], lean: -5, head: { tilt: -44 }, expr: 'neutral', aF: am(.62, -.34, 'open', -1, -10, 'front'), aB: am(.48, -.30, 'open', -1, -10, 'back'), fr: 2 }),   // 4 follow: the arms on, eyes up after it
      X(PSB, { lean: -3, head: { tilt: -36 }, expr: 'neutral', fr: 4, settle: 1 })] };                                                    // 5 settle, still watching
  };
  NEW.toss_up = TOSS(10, 110, [0, 18, -60, -150]);                 // the gym bag by its handles (240 x 130 page px at .76 = 316 x 171 at scale 1)
  NEW.toss_up_small = TOSS(70, 0, [0, 10, -20, -10]);             // a pair of books by their sides
  REL.toss_up = REL.toss_up_small = 3;
  HELD.toss_up = [{ deg: 0 }, { deg: 18 }, { deg: -60 }, { deg: -150 }, null, null];
  HELD.toss_up_small = [{ deg: 0 }, { deg: 10 }, { deg: -20 }, { deg: -10 }, null, null];
  // toss_flick: one hand (the near one), the tickets pinched in front of the fist
  const FL = (p, s, ra, x2) => GRAB(p, add(p, RT([26, 0], ra)), s, 'front', Object.assign({ ra }, x2));
  NEW.toss_flick = { loop: false, follow: true, hero: 2, keys: [
    X(PSB, { head: { tilt: -22 }, aF: FL([90, -320], 'grip', -10), fr: 2 }),                                                        // 0 hold, eyes up
    X(PSB, { root: [0, -.965], lean: 6, head: { tilt: -16 }, aF: FL([-30, -260], 'grip', 60), fr: 2 }),                             // 1 back
    X(PSB, { root: [0, -.995], lean: -6, head: { tilt: -36 }, expr: 'notice', aF: FL([170, -680], 'open', -70, { splay: 1.2 }), fr: 1 }),   // 2 RELEASE
    X(PSB, { lean: -5, head: { tilt: -42 }, aF: am(.50, -.50, 'open', -1, -20, 'front'), fr: 2 }),                                   // 3 follow
    X(PSB, { lean: -3, head: { tilt: -34 }, fr: 4, settle: 1 })] };                                                                   // 4 settle
  REL.toss_flick = 2;
  HELD.toss_flick = [{ deg: -10 }, { deg: 60 }, { deg: -70 }, null, null];

  // ---- card_catch_read: the card by its side edges (page px at .7254 -> scale 1)
  const SH = { cardW: 420 / .76, cardH: 300 / .76 };
  const CARD2 = (c, deg, s, x2) => {
    const r = deg * Math.PI / 180, hx = Math.min(SH.cardW / 2 - 18, 165), ux = [Math.cos(r) * hx, Math.sin(r) * hx];
    return { aF: GRAB(add(c, ux), c, s, 'front', Object.assign({ ra: deg, ao: [-.20, 0] }, x2)), aB: GRAB(sub(c, ux), null, s, 'back', { ra: 180 + deg, ao: [.20, 0] }) };
  };
  NEW.card_catch_read = { loop: false, follow: true, hero: 3, keys: [
    X(PSB, { head: { tilt: -30 }, expr: 'notice', fr: 3 }),                                                                         // 0 looks up
    X(PSB, { head: { tilt: -30 }, expr: 'notice', aF: am(.42, .30, 'open', -1, -70, 'front'), aB: am(.30, .34, 'open', -1, -70, 'back'), fr: 2 }),   // 1 both hands rise
    X(PSB, { lean: -3, head: { tilt: -26 }, expr: 'notice', aF: am(.56, .16, 'open', -1, -80, 'front', { splay: 1.2 }), aB: am(.44, .20, 'open', -1, -80, 'back', { splay: 1.2 }), fr: 3 }),   // 2 waiting, palms up
    X(PSB, X(CARD2([120, -360], -6, 'grip'), { root: [0, -.975], lean: 2, head: { tilt: -4 }, expr: 'o', fr: 2 })),                 // 3 THE CATCH, chest height
    X(PSB, X(CARD2([84, -325], -2, 'grip'), { lean: 1, head: { tilt: 12 }, expr: 'neutral', fr: 2 })),                               // 4 brings it in
    X(PSB, X(CARD2([80, -320], 0, 'grip'), { lean: 2, head: { tilt: 18 }, expr: 'neutral', fr: 12, settle: 1 }))] };              // 5 reads it
  HELD.card_catch_read = [null, null, null, { deg: -4 }, { deg: -2 }, { deg: 0 }];

  // ---- calendar_clear: opts.aimF = the square's centre (page px); without it the square is at SQ
  const SQ = [237, -434];   // Look B: the square (700, 1150) from a mark at x 520 on floor 1480, at .76
  const CC = (x2) => X(PSB, X({ turn: .7, head: { tilt: 4, dx: .03 }, expr: 'neutral', lB: lg(-.14, 0, -2), lF: lg(.12, 0, 3) }, x2));
  const BOOKB = (h, x2) => am(h[0], h[1], 'grip', -1, 0, 'back', Object.assign({ ra: 90, hi: 'palm', po: [0, 40] }, x2));   // the book hangs in the far hand
  const SQH = (ao, s, x2) => Object.assign({ at: 'aim', ap: SQ, ao, s, b: -1, r: 0, ra: -10, hi: 'aim', z: 'front' }, x2);
  NEW.calendar_clear = { loop: false, follow: true, hero: 8, keys: [
    CC({ aB: BOOKB([-.04, .93]), fr: 3 }),                                                                                           // 0 looks at the square
    CC({ lean: 4, head: { tilt: 0 }, aF: SQH([-.30, .10], 'open'), aB: BOOKB([-.04, .93]), fr: 2 }),                                 // 1 the near hand in
    CC({ lean: 5, head: { tilt: 0 }, aF: SQH([-.30, .0], 'grip', { po: [0, 0] }), aB: BOOKB([-.04, .93]), fr: 2 }),                // 2 grips the block
    CC({ lean: 0, head: { tilt: 8 }, aF: am(.46, .30, 'grip', -1, 0, 'front', { ra: 0, hi: 'palm', po: [24, 0] }), aB: BOOKB([-.04, .93]), fr: 2 }),   // 3 pulls it out
    CC({ root: [.02, -.92], lean: 22, bend: 6, head: { tilt: 20 }, aF: am(.60, .80, 'grip', -1, 0, 'front', { ra: 10, hi: 'palm', po: [24, 0] }), aB: BOOKB([-.10, .90]), fr: 2 }),   // 4 sets it aside, low
    CC({ root: [.02, -.94], lean: 16, bend: 4, head: { tilt: 14 }, aF: am(.60, .74, 'open', -1, -10, 'front'), aB: BOOKB([-.10, .90]), fr: 2 }),   // 5 lets go
    CC({ lean: 2, head: { tilt: 10 }, aF: am(.20, .40, 'grip', -1, 0, 'front', { ra: 90, hi: 'palm', po: [0, 40] }), aB: am(.12, .44, 'relax', -1, 0, 'back'), fr: 2 }),   // 6 the book into the near hand
    CC({ lean: 3, head: { tilt: 2 }, aF: SQH([-.30, -.10], 'grip', { ra: 0, po: [30, 0] }), aB: am(-.04, .93, 'relax', -1, 3, 'back'), fr: 2 }),   // 7 up to the square
    CC({ lean: 5, head: { tilt: 0 }, aF: SQH([-.30, .0], 'grip', { ra: 0, po: [30, 0] }), aB: am(-.04, .93, 'relax', -1, 3, 'back'), fr: 3 }),     // 8 in: CONTACT
    CC({ lean: 4, head: { tilt: 0 }, aF: SQH([-.20, .0], 'palm', { ra: -84 }), aB: am(-.04, .93, 'relax', -1, 3, 'back'), fr: 2 }),                 // 9 a pat
    CC({ root: [-.10, -.985], lean: -2, head: { tilt: 4 }, lB: lg(-.30, 0, -4), lF: lg(.0, 0, 2), aF: am(.06, .92, 'relax', -1, 4, 'front'), aB: am(-.06, .93, 'relax', -1, 3, 'back'), fr: 3 }),   // 10 a step back
    CC({ root: [-.10, -.988], tst: 1.012, shrug: .06, head: { tilt: 2 }, lB: lg(-.30, 0, -4), lF: lg(.0, 0, 2), aF: am(.06, .93, 'relax', -1, 4, 'front'), aB: am(-.06, .93, 'relax', -1, 3, 'back'), fr: 3 }),   // 11 a small breath in
    CC({ root: [-.10, -.985], shrug: 0, head: { tilt: 4 }, lB: lg(-.30, 0, -4), lF: lg(.0, 0, 2), aF: am(.06, .93, 'relax', -1, 4, 'front'), aB: am(-.06, .93, 'relax', -1, 3, 'back'), fr: 12, settle: 1 })] };   // 12 out: calm
  HELD.calendar_clear = [{ deg: 0, item: 'book' }, { deg: 0, item: 'book' }, { deg: 0, item: 'block' }, { deg: 0, item: 'block' }, { deg: 0, item: 'block' }, { deg: 0, item: 'book' },
    { deg: 0, item: 'book' }, { deg: 0, item: 'book' }, { deg: 0, item: 'book' }, null, null, null, null];

  // ---- phone_down_read: opts.aimF = the phone's centre on the stack (page px); without it, PHN0
  const PHN0 = [210, -330];
  const PDR = (x2) => X(PSB, X({ turn: .45, head: { tilt: 26, dx: .05 }, expr: 'neutral' }, x2));
  const PHH = (ao, s, ra, x2) => Object.assign({ at: 'aim', ap: PHN0, ao, s, b: -1, r: 0, ra, hi: 'aim', z: 'front' }, x2);
  const BK = (c, deg, open) => ({ aF: GRAB(add(c, [70, 10]), c, open ? 'grip' : 'grip', 'front', { ra: deg - 20, ao: [-.25, 0] }), aB: GRAB(add(c, [-70, 10]), null, 'grip', 'back', { ra: 200 + deg, ao: [.25, 0] }) });
  NEW.phone_down_read = { loop: false, follow: true, hero: 9, keys: [
    PDR({ aB: BOOKB([-.04, .93]), fr: 4 }),                                                                                          // 0 watches it ring
    PDR({ head: { tilt: 28 }, aB: BOOKB([-.04, .93]), fr: 4 }),                                                                      // 1 ... a beat
    PDR({ lean: 6, head: { tilt: 30 }, aF: PHH([-.30, -.30], 'open', -20), aB: BOOKB([-.04, .93]), fr: 2 }),                       // 2 the near hand over it
    PDR({ lean: 8, head: { tilt: 32 }, aF: PHH([-.30, -.04], 'grip', -10), aB: BOOKB([-.04, .93]), fr: 2 }),                        // 3 takes it
    PDR({ lean: 8, head: { tilt: 32 }, aF: PHH([-.24, -.24], 'grip', -60), aB: BOOKB([-.04, .93]), fr: 2 }),                        // 4 turns it (on edge)
    PDR({ lean: 8, head: { tilt: 32 }, aF: PHH([-.30, -.06], 'palm', -10), aB: BOOKB([-.04, .93]), fr: 2 }),                        // 5 face down, the hand on it
    PDR({ lean: 2, head: { tilt: 22 }, aF: am(.20, .62, 'relax', -1, -10, 'front'), aB: BOOKB([-.04, .93]), fr: 2 }),              // 6 the hand back
    PDR(X(BK([60, -390], 0), { head: { tilt: 22 }, fr: 2 })),                                                                        // 7 both hands bring the book up
    PDR(X(BK([60, -420], -4), { head: { tilt: 24 }, fr: 2 })),                                                                       // 8 it opens
    PDR(X(BK([62, -420], -4), { head: { tilt: 26 }, expr: 'calm', fr: 4 })),                                                         // 9 reading
    PDR(X(BK([62, -419], -4), { head: { tilt: 27 }, expr: 'calm', fr: 12, settle: 1 }))] };                                         // 10 held (to the cut)
  HELD.phone_down_read = [{ deg: 90, open: 0, flip: 0 }, { deg: 90, open: 0, flip: 0 }, { deg: 90, open: 0, flip: 0 }, { deg: 90, open: 0, flip: 0 },
    { deg: 90, open: 0, flip: .5 }, { deg: 90, open: 0, flip: 1 }, { deg: 90, open: 0, flip: 1 }, { deg: 0, open: 0, flip: 1 }, { deg: -4, open: .5, flip: 1 },
    { deg: -4, open: 1, flip: 1 }, { deg: -4, open: 1, flip: 1 }];

  // ================================================================== register (never replacing an existing pose)
  const names = [];
  for (const n of Object.keys(NEW)) {
    if (Object.prototype.hasOwnProperty.call(POSES, n)) { if (W.console) W.console.warn('shorts_people.js: ' + n + ' exists in pop_people.js; not replaced'); continue; }
    POSES[n] = NEW[n]; names.push(n);
  }
  const D2R = Math.PI / 180;
  POPP.shorts = {
    poses: names.slice(),
    // the held item's rotation and extras on a drawing (facing -1 mirrors the rotation), or null when nothing is held
    held: (pose, drawing, facing) => { const t = HELD[pose], e = t && t[drawing | 0]; if (!e) return null; const f = (facing || 1) < 0 ? -1 : 1; return Object.assign({}, e, { rot: e.deg * D2R * f }); },
    release: pose => REL[pose] == null ? null : REL[pose],
    size: { card: { w: SH.cardW, h: SH.cardH } },   // the card_catch_read card at scale 1 (px)
    // the cup left on the saucer after cup_down (its drawing 2, the cup alone): pass the same opts as the figure
    cupOnSaucer: (g, o) => POPP.figure(g, 'futuresam', Object.assign({}, o, { pose: 'cup_down', drawing: 2, t: undefined, absent: { except: ['prop'] }, absentColor: 'rgba(0,0,0,0)', follow: false })),
    version: 'first pass 2026-12-06'
  };
})(typeof window !== 'undefined' ? window : this);
