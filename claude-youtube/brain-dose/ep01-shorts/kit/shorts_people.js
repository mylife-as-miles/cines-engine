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

  // ================================================================== Short 01 (Look): the portrait wardrobe
  // Built on Look's marks (1080 x 1920, floor 1480, both at EP01.SAM_SCALE .93): the dresser x 110-390, top 1190; the box
  // anchor (244, 1190); the guard's post x 300 facing +1; Sam's lid mark x 460 (= Ep01's 1170 - 710: lift_v2's aims hold
  // there as they are). Aims are baked from those set points (px at scale 1 from the mark, +x = the way he faces), so a
  // pose lands on the set when it is drawn at its mark; move the mark and the aims move with it.
  const F01 = 1480, S01 = .93;
  const SP = (mx, f, Xp, Yp) => [(Xp - mx) * f / S01, (Yp - F01) / S01];   // a set point -> local px from a mark at mx facing f
  const GP = (Xp, Yp) => SP(300, 1, Xp, Yp);                                 // ... from the guard's post
  const GD = KEY('guard_stand', 0);
  const GH = 42;                                                             // the guard's hand (px at scale 1)
  // the guard up on his toes (u 0-1), as place_v2's PTT but at his own post
  const GTT = (u) => ({ root: [0, -.96 - .07 * u], tst: 1 + .1 * u, lB: lg(-.08, -.05 * u, 42 * u), lF: lg(.10, -.05 * u, 42 * u) });
  const GAIM = (p, ra, s, z, x2) => { const A = ra * Math.PI / 180; return Object.assign({ at: 'aim', ap: p, ao: [-Math.cos(A) * .30, -Math.sin(A) * .30], s: s || 'grip', b: -1, r: 0, ra, hi: 'aim', z: z || 'back' }, x2); };

  // ---- G1 form_slam_v2 (0:02): World's clipboard form (150 x 200 at scale 1) by its bottom edge, both hands together at
  // its middle (the guard's arms are too short to hold it by its sides above his head). Flat at his chest (sy .3), a dip,
  // up on his toes with it tilted back over his head, the smear, SLAM on 1s: its bottom edge on the dresser top at
  // (250, 1190) (GP), upright; he lets go (it stays standing, leaning on the box), back on his heels, one proud heel click.
  // info.pairHeld = the form's centre while he holds it (0-6); POPP.shorts.held -> {deg, sy (1 = upright, face on)}.
  const FB = GP(250, 1190);                                                 // where the bottom edge's middle lands
  const FORM = (g, deg, sy, s, x2) => { const c = add(g, RT([0, -100 * sy], deg));
    return { aF: GAIM(add(g, RT([5, 0], deg)), null, s, 'back', Object.assign({ ra: deg - 90, po: sub(c, add(g, RT([5, 0], deg))) }, x2)), aB: GAIM(add(g, RT([-5, 0], deg)), null, s, 'back', Object.assign({ ra: deg - 90 }, x2)) }; };
  NEW.form_slam_v2 = { loop: false, follow: true, hero: 5, keys: [
    X(GD, X(FORM([34, -150], 0, .3), { lean: 0, head: { tilt: -10 }, expr: 'fussy', fr: 4 })),                                    // 0 the form flat at his chest
    X(GD, X(FORM([30, -128], 0, .3), { root: [0, -.92], tst: .95, lean: 6, head: { tilt: -4 }, expr: 'fussy', fr: 3 })),          // 1 a dip
    X(GD, X(GTT(.7), X(FORM([-28, -318], -40, .8), { lean: -8, head: { tilt: -30 }, expr: 'fussy', fr: 2 }))),                      // 2 up, the form going over
    X(GD, X(GTT(1), X(FORM([-44, -336], -62, .9, 'grip', { st: .16 }), { lean: -12, bend: -4, head: { tilt: -34 }, expr: 'strain', fr: 4 }))),   // 3 held back over his head (on his toes)
    X(GD, X(GTT(1), X(FORM([-50, -326], -22, 1, 'grip', { st: .16 }), { lean: -4, head: { tilt: -28 }, expr: 'fussy',
      smear: [{ limb: 'aF', from: [-.10, -1.0], via: [-.30, -1.05], type: 'brush', n: 4, col: 'sleeve' }], ones: 2 }))),           // 4 the smear
    X(GD, X(GTT(.9), X(FORM(FB, 0, 1, 'grip', { st: .16 }), { sq: [1.03, .97], lean: 0, head: { tilt: -26 }, expr: 'deadpan', ones: 2 }))),   // 5 SLAM (1s)
    X(GD, X(GTT(.9), X(FORM(FB, 0, 1, 'grip', { st: .16 }), { lean: 0, head: { tilt: -26 }, expr: 'deadpan', ones: 2 }))),        // 6 pressed
    X(GD, { root: [0, -.95], lean: -6, head: { tilt: -22 }, expr: 'proud', aF: am(.20, -.30, 'open', -1, -40, 'back'), aB: am(.10, -.20, 'open', -1, -40, 'back'), fr: 2 }),   // 7 lets go: back on his heels
    X(GD, { root: [0, -.92], tst: .93, expr: 'proud', ones: 2 }),                                                                  // 8 dip
    X(GD, { root: [0, -.98], air: .07, tst: 1.05, head: { tilt: -18 }, lB: lg(0, -.08, -22, 1), lF: lg(.02, -.08, 22, 1), expr: 'proud', ones: 2 }),   // 9 click
    X(GD, { root: [0, -.93], tst: .94, sq: [1.04, .96], expr: 'proud', ones: 2 }),                                                 // 10 land
    X(GD, { expr: 'proud', head: { tilt: -18 }, fr: 8, settle: 1 })] };                                                           // 11 proud
  HELD.form_slam_v2 = [{ deg: 0, sy: .3 }, { deg: 0, sy: .3 }, { deg: -40, sy: .8 }, { deg: -62, sy: .9 }, { deg: -22, sy: 1 }, { deg: 0, sy: 1 }, { deg: 0, sy: 1 }, null, null, null, null, null];
  REL.form_slam_v2 = 7;

  // ---- G2 stamp_high_v2 (0:08.5): stamp_v2's beats, stamping UP into the standing form: the stamp's face on (250, 1120)
  // (GP), the stamp pointing up and back (his reach ends about there). holdF 'stamp': info.propF = the stamp's face.
  const STF = GP(250, 1120), STRA = -112;
  const STAIM = (e, ra, x2) => { const A = (ra == null ? STRA : ra) * Math.PI / 180; return Object.assign({ at: 'aim', ap: add(STF, e || [0, 0]), ao: [-Math.cos(A) * 1.27, -Math.sin(A) * 1.27], s: 'grip', b: -1, r: 0, ra: ra == null ? STRA : ra, z: 'back' }, x2); };
  const STH = (x2) => X(GD, X({ holdF: 'stamp', expr: 'fussy' }, x2));
  NEW.stamp_high_v2 = { loop: false, follow: true, hero: 3, keys: [
    STH({ head: { tilt: -30 }, aF: am(.34, .46, 'grip', -1, 40, 'back'), fr: 3 }),                                                // 0 eyes the form (up)
    STH(X(GTT(0), { root: [0, -.92], tst: .95, lean: 8, head: { tilt: -28 }, aF: am(.10, .40, 'grip', -1, 0, 'back', { ra: -100 }), fr: 3 })),   // 1 the wind-up: down, the stamp at his chest
    STH(X(GTT(.8), { lean: -4, head: { tilt: -32 }, expr: 'deadpan', aF: STAIM([10, 40], -105, { st: .1 }),
      smear: [{ limb: 'aF', from: [.10, .40], via: [.0, -.40], type: 'brush', n: 5, col: 'sleeve' }], ones: 1 })),                   // 2 the smear
    STH(X(GTT(1), { sq: [.97, 1.03], lean: -6, head: { tilt: -34 }, expr: 'deadpan', aF: STAIM([0, 0], STRA, { st: .2 }), ones: 1 })),   // 3 STAMP (1s)
    STH(X(GTT(1), { lean: -6, head: { tilt: -33 }, expr: 'deadpan', aF: STAIM([0, 0], STRA, { st: .2 }), fr: 3 })),                // 4 pressed
    STH(X(GTT(.4), { lean: -2, head: { tilt: -26 }, expr: 'proud', aF: STAIM([14, 30], -100, { st: .1 }), fr: 2 })),                // 5 lift
    STH({ lean: -6, head: { tilt: -20 }, expr: 'proud', aF: am(.40, .40, 'grip', -1, 40, 'back'), fr: 8, settle: 1 })] };       // 6 proud

  // ---- G3 deal_v2 (0:23.5): the deck (3) in his far hand at his chest; three deals a second apart: the near hand thumbs
  // one off (the card by its edge: holdF 'card', cs DCS), THE FLICK on 1s (a smear, then the RELEASE: arm up and on, the
  // card at the fingertips: info.propF its centre, held.deg its angle), the follow-through, back to the deck, a proud hold.
  // info.pairHeld = the deck's centre (far hand); held.deck = cards left in it.
  const DCS = 2.4;
  const DECK = (x2) => am(.34, .34, 'grip', -1, 0, 'front', Object.assign({ ra: -20, hi: 'palm', po: [8, -4] }, x2));
  const DK = (x2) => X(GD, X({ turn: .55, lean: -4, head: { tilt: -8 }, expr: 'proud', aB: DECK() }, x2));
  const DEAL = (last) => [
    DK({ holdF: 'card', head: { tilt: 0 }, expr: 'fussy', aF: am(.40, .30, 'grip', -1, 0, 'front', { ra: -30, cs: DCS }), fr: 1 }),                                   // thumbs one off
    DK({ holdF: 'card', lean: 2, head: { tilt: -10 }, expr: 'deadpan', aF: am(.70, -.10, 'grip', -1, 0, 'front', { ra: -40, cs: DCS }),
      smear: [{ limb: 'aF', from: [.40, .30], via: [.62, .12], type: 'brush', n: 4, col: 'sleeve' }], ones: 1 }),                                                  // THE FLICK (smear)
    DK({ holdF: 'card', lean: 4, head: { tilt: -16 }, expr: 'deadpan', aF: am(.82, -.46, 'open', -1, 0, 'front', { ra: -55, cs: DCS, splay: 1.2 }), ones: 1 }),       // RELEASE
    DK({ lean: 2, head: { tilt: -20 }, expr: 'proud', aF: am(.70, -.56, 'open', -1, -30, 'front'), fr: 2 }),                                                         // follow-through (eyes after it)
    DK({ head: { tilt: -12 }, expr: 'proud', aF: am(.36, .34, 'relax', -1, -20, 'front'), fr: 2 }),                                                                  // back to the deck
    DK({ head: { tilt: -14 }, expr: 'proud', aF: am(.34, .36, 'relax', -1, -20, 'front'), fr: last ? 8 : 6, settle: last ? 1 : undefined })];                       // proud hold
  NEW.deal_v2 = { loop: false, follow: true, hero: 2, keys: [].concat(DEAL(), DEAL(), DEAL(true)) };
  NEW.deal_v2.keys.forEach(k => { if (k.settle === undefined) delete k.settle; });
  REL.deal_v2 = [2, 8, 14];
  HELD.deal_v2 = [0, 1, 2].map(n => [{ deck: 3 - n, card: -30 }, { deck: 2 - n, card: -40 }, { deck: 2 - n, card: -55 }, { deck: 2 - n }, { deck: 2 - n }, { deck: 2 - n }])
    .reduce((a, b) => a.concat(b), []).map(e => Object.assign({ deg: e.card != null ? e.card : 0 }, e));

  // ---- G4 read_slip_v2 (0:29.5): the slip held at his eye level 120 px in front ((420, 1250)): he reads it (two small eye
  // moves), a pause, one small reluctant nod. Serious. 36 frames. Hands behind his back.
  NEW.read_slip_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { head: { tilt: -6 }, expr: 'notice', fr: 2 }),                                                     // 0 looks at it
    X(GD, { head: { tilt: -4, dx: .02 }, expr: 'deadpan', fr: 3 }),                                           // 1 reads
    X(GD, { head: { tilt: -3, dx: .05 }, expr: 'deadpan', fr: 3 }),                                           // 2 ... on along it
    X(GD, { head: { tilt: -5, dx: .03 }, expr: 'deadpan', fr: 5 }),                                           // 3 the pause
    X(GD, { head: { tilt: 7, dx: .03 }, shrug: .05, expr: 'deadpan', fr: 2 }),                                // 4 the nod (reluctant: small)
    X(GD, { head: { tilt: -8, dx: .02 }, expr: 'deadpan', fr: 3, settle: 1 })] };                            // 5 back up

  // ---- G5 unlock_v2 (0:31): the key from his belt, up on his toes, into the lock plate at (330, 1178) (GP), the reluctant
  // turn: two quarter turns with an 8-frame pause between (drawings 6 and 7: Sound's cues), the click, the key back to his
  // belt. info.pairHeld = the key's tip; held -> {deg: the key's angle (90 = pointing down), turn 0 .25 .5 (of a full turn)}.
  const LK0 = GP(330, 1178);
  const KEYH = (p, ra, tipOff, s, x2) => Object.assign({ at: 'aim', ap: p, ao: [-Math.cos(ra * Math.PI / 180) * .30, -Math.sin(ra * Math.PI / 180) * .30], s: s || 'grip', b: -1, r: 0, ra, hi: 'aim', z: 'front', po: tipOff }, x2);
  const KT = (u, ra, x2) => KEYH(add(LK0, RT([-22, 0], ra)), ra, RT([22, 0], ra), 'grip', Object.assign({ st: u > .5 ? .12 : 0 }, x2));   // the fingers on the key's bow, its tip in the lock
  NEW.unlock_v2 = { loop: false, follow: true, hero: 6, keys: [
    X(GD, { head: { tilt: -24 }, expr: 'deadpan', fr: 2 }),                                                                         // 0 looks at the lock
    X(GD, { head: { tilt: -10 }, expr: 'deadpan', aF: am(.10, .80, 'grip', -1, 0, 'front', { ra: 90, hi: 'palm', po: [0, 20] }), fr: 2 }),   // 1 the hand to his belt
    X(GD, { head: { tilt: -16 }, expr: 'deadpan', aF: am(.26, .40, 'grip', -1, 0, 'front', { ra: -80, hi: 'palm', po: [0, -26] }), fr: 2 }),   // 2 the key out
    X(GD, X(GTT(.7), { lean: -4, head: { tilt: -30 }, expr: 'fussy', aF: KT(.7, -80, { ap: add(LK0, [-4, 30]), po: [4, -30] }), fr: 2 })),     // 3 up on his toes, reaching
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -32 }, expr: 'fussy', aF: KT(1, -90), fr: 3 })),                                    // 4 in: CONTACT
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -28 }, shrug: .08, expr: 'wistful', aF: KT(1, -90), fr: 3 })),                      // 5 a reluctant beat
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -30 }, expr: 'deadpan', aF: KT(1, -90, { ra: -90, s: 'grip', tt: 1 }), fr: 4 })),   // 6 the first quarter turn (cue) ... the pause
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -31 }, expr: 'deadpan', aF: KT(1, -90, { tt: 1, flip: true }), fr: 2 })),           // 7 the second (cue)
    X(GD, X(GTT(.6), { sq: [1.02, .98], lean: -4, head: { tilt: -24 }, expr: 'notice', aF: KT(.6, -90, { flip: true }), fr: 2 })),   // 8 the click
    X(GD, { head: { tilt: -18 }, expr: 'deadpan', aF: am(.26, .40, 'grip', -1, 0, 'front', { ra: -80, hi: 'palm', po: [0, -26] }), fr: 2 }),   // 9 the key out, back on his heels
    X(GD, { head: { tilt: -10 }, expr: 'deadpan', aF: am(.10, .80, 'grip', -1, 0, 'front', { ra: 90, hi: 'palm', po: [0, 20] }), fr: 2 }),   // 10 to his belt
    X(GD, { head: { tilt: -16 }, expr: 'deadpan', fr: 6, settle: 1 })] };                                                         // 11 hands behind his back
  HELD.unlock_v2 = [null, { deg: 90, turn: 0 }, { deg: -80, turn: 0 }, { deg: -80, turn: 0 }, { deg: -90, turn: 0 }, { deg: -90, turn: 0 }, { deg: -90, turn: .25 },
    { deg: -90, turn: .5 }, { deg: -90, turn: .5 }, { deg: -80, turn: 0 }, { deg: 90, turn: 0 }, null];

  // ---- G6 lift_glass_v2 (0:32.5): both hands under the hood's base front edge (as near x 190 and 300 at y 1190 as his
  // arms reach), on his toes, he lifts it as far as he can reach (see the reach note), holds it with a 2-drawing strain
  // loop (drawings 3-4: loop them for Sam's take), lowers it back down and drops to his heels. info.handF / handB = the grips.
  const HGF = GP(300, 1190), HGB = GP(214, 1190);
  const HL = (dy, s, x2) => ({ aF: GAIM(add(HGF, [0, dy]), -90, s || 'palm', 'back', Object.assign({ st: .16 }, x2)), aB: GAIM(add(HGB, [0, dy]), -120, s || 'palm', 'back', Object.assign({ st: .16 }, x2)) });
  NEW.lift_glass_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { head: { tilt: -30 }, expr: 'fussy', aF: am(.22, .50, 'relax', 1, -30, 'back'), aB: am(.14, .54, 'relax', 1, -30, 'back'), fr: 2 }),   // 0 eyes up: the gather
    X(GD, X(GTT(.8), X(HL(0, 'open'), { lean: -6, head: { tilt: -34 }, expr: 'fussy', fr: 2 }))),                                  // 1 up: the hands under the edge
    X(GD, X(GTT(1), X(HL(-26), { lean: -8, head: { tilt: -38 }, expr: 'strain', fr: 2 }))),                                         // 2 the lift
    X(GD, X(GTT(1), X(HL(-48, 'palm', { splay: 1.3 }), { lean: -9, tst: 1.12, head: { tilt: -40 }, expr: 'strain', fr: 1 }))),     // 3 held up: strain (loop 3-4)
    X(GD, X(GTT(1), X(HL(-46, 'palm', { splay: 1.5 }), { lean: -10, tst: 1.11, head: { tilt: -41 }, expr: 'strainb', fr: 1 }))),   // 4
    X(GD, X(GTT(1), X(HL(-20), { lean: -8, head: { tilt: -36 }, expr: 'fussy', fr: 2 }))),                                          // 5 lowering it
    X(GD, X(GTT(.9), X(HL(0), { lean: -6, head: { tilt: -32 }, expr: 'fussy', fr: 2 }))),                                           // 6 down on the box
    X(GD, { root: [0, -.92], sq: [1.03, .97], tst: .96, head: { tilt: -26 }, expr: 'o', aF: am(.20, -.20, 'open', -1, -40, 'back'), aB: am(.10, -.10, 'open', -1, -40, 'back'), fr: 1 }),   // 7 drops to his heels
    X(GD, { head: { tilt: -20 }, expr: 'deadpan', fr: 6, settle: 1 })] };                                                         // 8 hands behind his back
  HELD.lift_glass_v2 = [null, { lift: 0 }, { lift: 26 * S01 }, { lift: 48 * S01 }, { lift: 46 * S01 }, { lift: 20 * S01 }, { lift: 0 }, null, null];

  // ---- S1 write_v2 (0:03-0:08.5): Sam at x 470 facing -1 fills in the form standing on the dresser. The pen in his near
  // hand (holdF 'pen': info.propF = its tip) writes along a line in the form's lower half, x 205 -> 295 at y 1135 (on 2s, a
  // 3-drawing scribble 6 times along it), then lifts and goes back for the next line (the paper unrolls: the line stays at
  // that height). The far hand steadies the form's top right corner (320, 1010). A loop of 20 drawings (1.75 s).
  const WM = 470, WP = (Xp, Yp) => SP(WM, -1, Xp, Yp);
  const PENTIP = ra => { const A = ra * Math.PI / 180, d = [Math.cos(A), Math.sin(A)]; return [1.06 * d[0] + .02 * d[1], 1.06 * d[1] - .02 * d[0]]; };
  const PEN = (tip, ra, x2) => { const w = PENTIP(ra).map(v => -v); return Object.assign({ at: 'aim', ap: tip, ao: w, s: 'grip', b: -1, r: 0, ra, z: 'front' }, x2); };
  const WB = (x2) => X(SAM1, X({ turn: .45, tuck: .5, root: [.02, -.975], lean: 12, bend: 4, head: { tilt: 22, dx: .05 }, expr: 'neutral', holdF: 'pen',
    lB: lg(-.16, 0, -2), lF: lg(.14, 0, 3), aB: { at: 'aim', ap: WP(320, 1010), ao: [-.30, .10], s: 'open', b: -1, r: 0, ra: -20, hi: 'aim', z: 'back' } }, x2));
  const WSC = [[-.10, -.10], [.14, -.04], [-.02, .10]];
  NEW.write_v2 = { loop: true, follow: true, keys: [].concat(
    [...Array(18).keys()].map(i => { const u = Math.floor(i / 3) / 5, j = i % 3, tip = add(WP(205 + 90 * u, 1135), WSC[j].map(v => v * 12));
      return WB({ head: { tilt: 22 + [0, 1, .5][j], dx: .05 - .02 * u }, aF: PEN(tip, -128 + [0, 4, -3][j]), fr: 1 }); }),
    [WB({ head: { tilt: 20, dx: .02 }, aF: PEN(add(WP(300, 1135), [0, -24]), -120), fr: 2 }),                                   // the pen up at the end of the line
     WB({ head: { tilt: 21, dx: .05 }, aF: PEN(add(WP(205, 1135), [0, -14]), -126), fr: 1 })]) };                                // back to its start
  HELD.write_v2 = null;

  // ---- S2 put_back_v2 (0:11.4): from lift_v2 7 (cradled) at the lid mark (portrait x 460), the pair back into the box:
  // lift_v2 6 -> 4 -> CONTACT (= lift_v2 3, the pair on the shoe spot), the fingers open, the hands out, a small step
  // back and a guilty look down. info.pairHeld = the pair's ground point while he holds it (0-3), as lift_v2.
  const LIFT = d => KEY('lift_v2', d);
  const NOPO = k => { for (const a of ['aF', 'aB']) if (k[a]) delete k[a].po; return k; };
  NEW.put_back_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(LIFT(7), { expr: 'calm', fr: 1 }),                                                                                           // 0 = lift_v2 7
    X(LIFT(5), { expr: 'guilty', head: { tilt: 24 }, fr: 2 }),                                                                     // 1 toward the box
    X(LIFT(4), { expr: 'guilty', head: { tilt: 26 }, fr: 2 }),                                                                     // 2 over it
    X(LIFT(3), { expr: 'guilty', head: { tilt: 28 }, fr: 3 }),                                                                     // 3 CONTACT: on the shoe spot
    X(NOPO(LIFT(2)), { expr: 'guilty', head: { tilt: 27 }, aF: { s: 'open' }, aB: { s: 'open' }, fr: 2 }),                       // 4 the fingers open
    X(NOPO(LIFT(1)), { expr: 'guilty', head: { tilt: 24 }, fr: 1 }),                                                               // 5 the hands come out
    X(SAM1, { turn: .4, root: [-.10, -.975], lean: -3, shrug: .14, tuck: .6, head: { tilt: 20, dx: .02 }, expr: 'guilty', lB: lg(-.36, 0, -4), lF: lg(-.04, 0, 3),
      aF: am(.02, .95, 'relax', -1, 4), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 2 }),                                       // 6 a small step back
    X(SAM1, { turn: .38, root: [-.12, -.978], lean: -1, shrug: .18, tuck: .65, head: { tilt: 28, dx: .02 }, expr: 'guilty', lB: lg(-.36, 0, -4), lF: lg(-.04, 0, 3),
      aF: am(.02, .95, 'relax', -1, 4), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 4, settle: 1 })] };                       // 7 a guilty look down (held)

  // ---- S3 exhausted_v2 (0:19.7): on a landing, facing +1: bent over, hands on his knees, a 4-drawing breath loop on 2s
  // (strain). exhausted_up_v2 (after it): he half straightens (0) and looks up the stair, weary (1, held).
  const EX = (x2) => X(SAM1, X({ turn: .45, tuck: .3, root: [-.02, -.86], lean: 44, bend: 10, head: { tilt: -6, dx: .06, nl: .8 }, expr: 'strain',
    lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2), aF: { kn: 'F', ko: [-.10, -.30], s: 'relax', hs: 'relax', b: 1, r: -10, z: 'front' }, aB: { kn: 'B', ko: [-.10, -.30], s: 'relax', hs: 'relax', b: 1, r: -10, z: 'back' } }, x2));
  NEW.exhausted_v2 = { loop: true, follow: true, keys: [
    EX({ shrug: .05, tst: .97, fr: 1 }),                                                                                           // out
    EX({ shrug: .22, tst: 1.02, root: [-.02, -.865], expr: 'strainb', fr: 1 }),                                                     // in: the shoulders heave up
    EX({ shrug: .30, tst: 1.04, root: [-.02, -.868], head: { tilt: -9 }, expr: 'strainb', fr: 1 }),                                // in
    EX({ shrug: .12, tst: .99, fr: 1 })] };                                                                                        // out
  NEW.exhausted_up_v2 = { loop: false, follow: true, after: 'exhausted_v2', hero: 1, keys: [
    X(SAM1, { turn: .4, tuck: .4, root: [-.01, -.93], lean: 22, bend: 6, shrug: .2, head: { tilt: -12, dx: .05 }, expr: 'meh', lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2),
      aF: { kn: 'F', ko: [.05, -.80], s: 'relax', hs: 'relax', b: 1, r: -10, z: 'front' }, aB: am(.10, .80, 'relax', -1, 4, 'back'), fr: 2 }),   // 0 half straightens, a hand still on his knee
    X(SAM1, { turn: .4, tuck: .45, root: [-.01, -.945], lean: 14, bend: 4, shrug: .26, head: { tilt: -30, dx: .03 }, expr: 'meh', lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2),
      aF: am(.20, .80, 'relax', -1, 4, 'front'), aB: am(.06, .86, 'relax', -1, 4, 'back'), fr: 10, settle: 1 })] };             // 1 looks up the stair: weary (held)

  // ---- S4 circle_tuesday_v2 (0:28): Sam at x 520 facing -1. World's TUESDAY slip (POPW.inviteCard 'tuesday' at s .55:
  // 132 x 148 px) in his far hand at his chest, face on (held by its bottom edge); the pen in his near hand (holdF 'pen':
  // info.propF = its tip) rings the word in 4 drawings; then he bends and holds the slip down to the guard at (420, 1250),
  // held 1.2 s. Calm, not a victory. info.pairHeld = the slip's centre (held.deg its angle; 0 = upright).
  const CM = 520, CP = (Xp, Yp) => SP(CM, -1, Xp, Yp);
  const SLIPH = 148 / S01;   // the slip's height at scale 1
  const SLIP = (c, deg, x2) => { const g0 = add(c, RT([0, SLIPH / 2 - 6], deg)); return GRAB(g0, c, 'grip', 'front', Object.assign({ ra: deg - 90 + 180 * 0 - 0, ao: [.02, .30] }, x2)); };
  const SC0 = [150, -560];   // the slip's centre at his chest (local)
  const RING = (th) => add(SC0, [Math.cos(th) * 52, Math.sin(th) * 24 - 10]);
  const CT = (x2) => X(SAM1, X({ turn: .4, tuck: .5, head: { tilt: 20, dx: .04 }, expr: 'calm', holdF: 'pen', aB: SLIP(SC0, 0) }, x2));
  NEW.circle_tuesday_v2 = { loop: false, follow: true, hero: 7, keys: [
    CT({ aF: am(.30, .50, 'grip', -1, 0, 'front', { ra: -120 }), fr: 2 }),                                                                   // 0 the slip up, the pen ready
    CT({ aF: PEN(RING(Math.PI), -125), fr: 2 }),                                                                                              // 1 the ring: left
    CT({ aF: PEN(RING(Math.PI * 1.5), -120), head: { tilt: 19 }, fr: 2 }),                                                                    // 2 top
    CT({ aF: PEN(RING(0), -115), head: { tilt: 20 }, fr: 2 }),                                                                                // 3 right
    CT({ aF: PEN(RING(Math.PI * .5), -122), head: { tilt: 21 }, fr: 2 }),                                                                     // 4 bottom: round
    CT({ aF: PEN(add(RING(Math.PI * .9), [0, -30]), -120), head: { tilt: 16 }, fr: 2 }),                                                      // 5 the pen off
    X(SAM1, { turn: .45, tuck: .4, root: [.04, -.94], lean: 20, bend: 8, head: { tilt: 26, dx: .05 }, expr: 'calm', holdF: 'pen', lB: lg(-.16, 0, -2), lF: lg(.20, 0, 3),
      aF: am(.10, .70, 'grip', -1, 0, 'front', { ra: -100 }), aB: SLIP(CP(420, 1250), -4), fr: 2 }),                                       // 6 bends: the slip down to the guard
    X(SAM1, { turn: .45, tuck: .4, root: [.04, -.935], lean: 21, bend: 8, head: { tilt: 28, dx: .05 }, expr: 'calm', holdF: 'pen', lB: lg(-.16, 0, -2), lF: lg(.20, 0, 3),
      aF: am(.10, .72, 'grip', -1, 0, 'front', { ra: -100 }), aB: SLIP(CP(420, 1250), -2), fr: 14, settle: 1 })] };                       // 7 held there (1.2 s)
  HELD.circle_tuesday_v2 = [0, 0, 0, 0, 0, 0, -4, -2].map(d => ({ deg: d }));

  // ---- S5 set_down_v2 (0:35): after the carry to the bench, facing +1 at x 700 (the seat's x), the pair cradled at his
  // chest: he crouches and sets it on the floor at (796, 1480) (= SEAT.x + 96), lets go, and stands, ready for sit_lace on
  // the seat {x 700, y 1330, floor 1480}. 24 frames. info.pairHeld = the pair's ground point while he holds it (0-3).
  const SDM = 700, SDP = (Xp, Yp) => SP(SDM, 1, Xp, Yp), G5 = SDP(796, 1480);
  const CRAD = (g, x2F, x2B) => { const nF = add(g, [2 / S01, 6 / S01]), nB = add(g, [34 / S01, -14 / S01]);   // hands under the soles (World's display pair, unmirrored: facing +1)
    return { aF: Object.assign({ at: 'aim', ap: nF, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: false, hi: 'aim', po: sub(g, nF), z: 'front' }, x2F),
      aB: Object.assign({ at: 'aim', ap: nB, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: true, hi: 'aim', z: 'back' }, x2B) }; };
  const SDK = (x2) => X(SAM1, X({ turn: .4, tuck: .5, expr: 'calm', lB: lg(-.16, 0, -2), lF: lg(.14, 0, 3) }, x2));
  NEW.set_down_v2 = { loop: false, follow: true, hero: 3, keys: [
    SDK(X(CRAD([100, -470]), { head: { tilt: 22, dx: .04 }, fr: 2 })),                                                                    // 0 cradled at his chest
    SDK(X(CRAD([115, -300]), { root: [0, -.86], lean: 24, bend: 8, head: { tilt: 24, dx: .05 }, lB: lg(-.22, 0, -4), lF: lg(.10, 0, 2), fr: 2 })),   // 1 the crouch begins
    SDK(X(CRAD(add(G5, [0, -30])), { root: [-.04, -.62], lean: 34, bend: 10, head: { tilt: 26, dx: .05 }, lB: lg(-.26, 0, 30, 1), lF: lg(.10, 0, 4), fr: 2 })),   // 2 low, nearly down
    SDK(X(CRAD(G5, { s: 'open' }, { s: 'open' }), { root: [-.04, -.60], lean: 35, bend: 10, head: { tilt: 27, dx: .05 }, lB: lg(-.26, 0, 30, 1), lF: lg(.10, 0, 4), fr: 2 })),   // 3 CONTACT: on the floor
    SDK({ root: [-.04, -.66], lean: 30, bend: 8, head: { tilt: 22, dx: .05 }, lB: lg(-.26, 0, 26, 1), lF: lg(.10, 0, 4), aF: am(.40, .70, 'open', -1, -20, 'front'), aB: am(.30, .72, 'open', -1, -20, 'back'), fr: 1 }),   // 4 lets go
    SDK({ root: [-.02, -.88], lean: 12, bend: 4, head: { tilt: 16, dx: .04 }, aF: am(.14, .88, 'relax', -1, 4), aB: am(.02, .90, 'relax', -1, 3, 'back'), fr: 1 }),   // 5 rising
    SDK({ root: [0, -.975], head: { tilt: 14, dx: .04 }, aF: am(.02, .95, 'relax', -1, 4), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 4, settle: 1 })] };   // 6 standing, ready to sit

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
