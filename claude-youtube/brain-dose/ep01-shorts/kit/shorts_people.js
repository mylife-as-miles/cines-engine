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
 *   - All poses are on 2s (the Shorts' rule; 1s only on the guard's slams and flicks), eased, with no smears on Future
 *     Sam. Only Future Sam looks to camera (sip_look, once). Only the guard stamps (stamp_high_v2). Tuesday is no victory.
 *   - Aims: every at-aim drawing of a hand aims at ONE point per pose (the offsets ride on ao), baked to the director's
 *     marks, so opts.aimF / aimB (canvas px at the call) move the whole action with its target. On those drawings
 *     info.handX is the aim point; where a held thing is, is info.pairHeld or info.propX.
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
 *   pick_low      the books off the heap on the floor (opts.aimF = their centre; baked (445, 1450) from (330, 1480)):
 *                 0 bends, 1 CONTACT (pairHeld from here), 2 = toss_up_small 0. 4 4 4 frames.
 *   pick_low_flick the tickets (aimF; baked (453, 1468)) in the near hand: the same, ending on toss_flick 0.
 *   card_catch_read 0:29-0:33. Looks up, both hands rise, the catch at chest height (drawing 3), brings it in, reads it.
 *                 Look B's note card (POPP.shorts.size.card, px at scale 1: 221 x 153 page px at .76) held by its side
 *                 edges, the hands 145 px (scale 1) either side of its centre.
 *   calendar_clear 0:33-0:43. The calendar on his right: the near hand into the square (opts.aimF = the square's centre,
 *                 page px), pulls the block out, sets it aside low, takes the book from his far hand and places it in
 *                 the square (aimF again), a pat, a step back, a small breath. No victory. The block goes one row down: 4
 *                 puts it at the square + 73 page px (MOVE_TO), riding on aimF.
 *   phone_down_read 0:49-0:54. Beside the stack, the closed book in his far hand: watches the phone ringing on the
 *                 stack, the near hand to it (opts.aimF = the phone's centre, page px), turns it face down (held
 *                 flip 0 .5 1), the hand back, both hands bring the book up, open it, reading. No camera glance.
 * ---- Short 01 (Look), the portrait wardrobe: floor 1480, Sam and the guard at .93; the guard's post x 300 facing +1
 *   form_slam_v2  0:02. World's form by its bottom edge: flat at his chest, a dip, overhead on his toes, the smear, SLAM
 *                 (drawing 5, frame 29) its bottom centre on (250, 1190) (aimF), lets go, one proud heel click.
 *                 pairHeld = the board's centre on 0-6; held {deg, sy}. 12 drawings, 59 frames.
 *   stamp_high_v2 8.42 s. stamp_v2's beats stamping up into the standing form (the mark (270, 1132): aimF), the stamp to
 *                 his far hand, the take: CONTACT on the board's bottom edge (9, frame 20), down, upright at his side
 *                 (11). pairHeld = the board's bottom centre on 9-11. 28 frames.
 *   deal_v2       0:23.5. Three deals a second apart from the deck in his far hand (pairHeld, held.deck): RELEASE on 2, 8,
 *                 14 (info.propF = the card's centre, held.deg its angle; arg.card 2:1 as World's card).
 *   read_slip_v2  0:29.5. Reads the slip held at (420, 1250): two small eye moves, a pause, one small nod. 36 frames.
 *   unlock_v2     0:31. The key from his belt into the lock (330.4, 1178) (aimF, 3-8), two quarter turns (6, 7: held.turn
 *                 .25, .5) with an 8-frame pause, the click (8), back to his belt. pairHeld = the key's tip (1-3, 9-10).
 *   lift_glass_v2 0:32.5. Both hands under the hood's base front (300 and 214 at y 1190: aimF / aimB), on his toes, the
 *                 lift his reach allows from the floor (held.lift 18 page px), a strain loop (3-4), lowered, down on his heels.
 *   lift_glass_step_v2 / lift_glass_step95_v2  the same from World's footstool at x 300 (70 / 95 px: top 1410 / 1385): steps
 *                 up (0-1), lifts the base 87 / 112 page px, strain loop on 4-5 (held.strain), lowers, steps down (9-10).
 * ---- Short 01, Sam
 *   write_v2      0:03-0:08.5, x 470 facing -1. A 20-drawing writing loop (40 frames) along a line of the standing form
 *                 (aimF its middle (250, 1135)), the far hand on its corner (320, 1010) (aimB). holdF 'pen'.
 *   put_back_v2   0:11.4, x 460 facing -1. lift_v2 7 -> 3 backwards (the pair back on the shoe spot, CONTACT on 3), the
 *                 fingers open, the hands out, ending on retreat_v2 4-5 (guilty). pairHeld on 0-3. 36 frames.
 *   exhausted_v2  0:19.7, facing +1. Bent over, hands on his knees, a 4-drawing breath loop. exhausted_up_v2 after it:
 *                 half straightens, looks up the stair, weary.
 *   circle_tuesday_v2 0:28, x 520 facing -1. The TUESDAY slip in his far hand (pairHeld = its centre, held.deg), the pen
 *                 rings the word (1-4), he bends and holds it to the guard at (420, 1250) (6-7), then pockets slip and
 *                 pen (8: held.pocket) and stands, nothing held (9).
 *   carry_pair_v2 the walk 460 -> 770 facing +1 with the pair cradled at his chest (lift_v2 7 -> set_down_v2 0): stroll_v2's
 *                 12-drawing loop on 2s, 32.5 page px a drawing at .93; pairHeld every drawing.
 *   set_down_v2   34.67 s, x 770 facing -1. From the pair cradled at his chest he crouches and sets it at (664, 1480)
 *                 (CONTACT on 3), lets go, stands for sit_lace (seat x 760). pairHeld on 0-3. 20 frames.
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
  // KEY: a drawing's key, copied without its timing (an Ep01 pose's, or one built here above)
  const KEY = (pose, d) => { const k = JSON.parse(JSON.stringify((NEW[pose] || POSES[pose]).keys[d])); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };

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
  const D2 = Math.PI / 180, dv = ra => [Math.cos(ra * D2), Math.sin(ra * D2)], mulv = (v, k) => [v[0] * k, v[1] * k];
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
  // ---- pick_low / pick_low_flick (Look B): from the heap on the floor in front of him (mark (330, 1480) facing +1, .76:
  // the books' centre (445, 1450), the tickets' (453, 1468): opts.aimF), he bends (0), grips (1, CONTACT: info.pairHeld =
  // the item's centre) and rises into toss_up_small 0 / toss_flick 0 (2 = that drawing). 4, 4, 4 frames.
  const PKB = [(445 - 330) / .76, (1450 - 1480) / .76], PKT = [(453 - 330) / .76, (1468 - 1480) / .76];
  const PAT = (A, Q, ra, s, z, x2) => Object.assign({ at: 'aim', ap: A, ao: sub(mulv(sub(Q, A), 1 / HAND), mulv(dv(ra), .30)), s, b: -1, r: 0, ra, hi: 'palm', z }, x2);   // the palm on Q
  const PKBEND = { root: [.06, -.80], lean: 26, bend: 8, head: { tilt: 28, dx: .05 }, expr: 'neutral', lB: lg(-.22, 0, 16, 1), lF: lg(.20, 0, 4) };
  const PKLOW = { root: [.10, -.60], lean: 40, bend: 12, head: { tilt: 30, dx: .06 }, expr: 'neutral', lB: lg(-.26, 0, 30, 1), lF: lg(.20, 0, 8) };
  NEW.pick_low = { loop: false, follow: true, hero: 1, keys: [
    X(PSB, X(PKBEND, { aF: PAT(PKB, add(PKB, [56, -110]), 100, 'open', 'front'), aB: PAT(PKB, add(PKB, [-56, -100]), 80, 'open', 'back'), fr: 2 })),   // 0 bends
    X(PSB, X(PKLOW, { aF: PAT(PKB, add(PKB, [52, 0]), 110, 'grip', 'front', { po: [-52, 0] }), aB: PAT(PKB, add(PKB, [-52, 0]), 70, 'grip', 'back'), fr: 2 })),   // 1 CONTACT: the books by their ends
    X(KEY('toss_up_small', 0), { fr: 2 })] };                                                                                      // 2 = toss_up_small 0
  NEW.pick_low_flick = { loop: false, follow: true, hero: 1, keys: [
    X(PSB, X(PKBEND, { aF: PAT(PKT, add(PKT, [10, -110]), 90, 'open', 'front'), aB: am(.10, .80, 'relax', -1, 4, 'back'), fr: 2 })),   // 0 bends
    X(PSB, X(PKLOW, { aF: PAT(PKT, add(PKT, [0, -14]), 85, 'grip', 'front', { po: [0, 14] }), aB: { kn: 'B', ko: [-.10, -.30], s: 'relax', hs: 'relax', b: 1, r: -10, z: 'back' }, fr: 2 })),   // 1 CONTACT: pinched
    X(KEY('toss_flick', 0), { fr: 2 })] };                                                                                         // 2 = toss_flick 0
  HELD.pick_low = [null, { deg: 0 }, { deg: 0 }];
  HELD.pick_low_flick = [null, { deg: 0 }, { deg: -10 }];

  // ---- card_catch_read: the card by its side edges. Look B's note card: 221 x 153 page px at .76; the hands at +-145
  // (+-110 page px), on its side edges
  const SH = { cardW: 221 / .76, cardH: 153 / .76 };
  const CARD2 = (c, deg, s, x2) => {
    const r = deg * Math.PI / 180, hx = 145, ux = [Math.cos(r) * hx, Math.sin(r) * hx];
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
  const MV = 73 / .76;      // Look B: the block goes one row down (CLEAR (541, 1186) -> MOVE_TO (541, 1259)): +73 page px
  const CC = (x2) => X(PSB, X({ turn: .7, head: { tilt: 4, dx: .03 }, expr: 'neutral', lB: lg(-.14, 0, -2), lF: lg(.12, 0, 3) }, x2));
  const BOOKB = (h, x2) => am(h[0], h[1], 'grip', -1, 0, 'back', Object.assign({ ra: 90, hi: 'palm', po: [0, 40] }, x2));   // the book hangs in the far hand
  const SQH = (ao, s, x2) => Object.assign({ at: 'aim', ap: SQ, ao, s, b: -1, r: 0, ra: -10, hi: 'aim', z: 'front' }, x2);
  NEW.calendar_clear = { loop: false, follow: true, hero: 8, keys: [
    CC({ aB: BOOKB([-.04, .93]), fr: 3 }),                                                                                           // 0 looks at the square
    CC({ lean: 4, head: { tilt: 0 }, aF: SQH([-.30, .10], 'open'), aB: BOOKB([-.04, .93]), fr: 2 }),                                 // 1 the near hand in
    CC({ lean: 5, head: { tilt: 0 }, aF: SQH([-.30, .0], 'grip', { po: [0, 0] }), aB: BOOKB([-.04, .93]), fr: 2 }),                // 2 grips the block
    CC({ lean: 0, head: { tilt: 8 }, aF: am(.46, .30, 'grip', -1, 0, 'front', { ra: 0, hi: 'palm', po: [24, 0] }), aB: BOOKB([-.04, .93]), fr: 2 }),   // 3 pulls it out
    CC({ root: [.01, -.975], lean: 6, bend: 0, head: { tilt: 12 }, aF: SQH([-.30, MV / HAND], 'grip', { ra: 0, hi: 'palm', po: [0, 0] }), aB: BOOKB([-.10, .90]), fr: 2 }),   // 4 into the square a row down (MOVE_TO)
    CC({ root: [.01, -.975], lean: 5, bend: 0, head: { tilt: 10 }, aF: SQH([-.38, (MV - 10) / HAND], 'open', { ra: -10, hi: 'palm' }), aB: BOOKB([-.10, .90]), fr: 2 }),   // 5 lets go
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
  // Look's marks (1080 x 1920, floor 1480, Sam and the guard at EP01.SAM_SCALE .93): the dresser x 110-390, top 1190;
  // the box anchor (244, 1190); the guard's post x 300 facing +1; Sam's lid mark x 460 (= Ep01's 1170 - 710, where
  // lift_v2's aims hold as they are). The aims are baked from those set points, so a pose lands on the set when it is
  // drawn at its mark. Every at-aim drawing of a hand aims at ONE point (its offsets ride on ao), so opts.aimF / aimB
  // move the whole action with the target when a page passes them; info.handX is then the aim point, and the held
  // things are info.pairHeld (po; = a holdX function's arg.pair) with POPP.shorts.held(pose, d, facing) for the angle.
  const F01 = 1480, S01 = .93;
  const SP = (mx, f, Xp, Yp) => [(Xp - mx) * f / S01, (Yp - F01) / S01];   // a set point -> local px from a mark at mx facing f
  const GP = (Xp, Yp) => SP(300, 1, Xp, Yp);                                 // ... from the guard's post
  // a hand aimed at A (local px) whose point k hand-lengths from the wrist along its angle ra sits on Q; hi 'palm' (k .30)
  // keeps info.handX on the real hand when Q is off the aim
  const ATK = H => (A, Q, ra, k, s, z, x2) => Object.assign({ at: 'aim', ap: A, ao: sub(mulv(sub(Q, A), 1 / H), mulv(dv(ra), k)), s: s || 'grip', b: -1, r: 0, ra, z: z || 'front' }, x2);
  const GAT = ATK(42), SAT = ATK(HAND);
  const GD = KEY('guard_stand', 0);
  const GTT = (u) => ({ root: [0, -.96 - .07 * u], tst: 1 + .1 * u, lB: lg(-.08, -.05 * u, 42 * u), lF: lg(.10, -.05 * u, 42 * u) });   // up on his toes (0-1)
  const GPALM = (A, Q, ra, s, z, x2) => GAT(A, Q, ra, .30, s, z, Object.assign({ hi: 'palm' }, x2));

  // ---- G1 form_slam_v2 (0:02): World's form (POPW.shorts.form, origin = the board's bottom centre) by its bottom edge,
  // both hands together at its middle (his arms are too short to take it by its sides overhead). Flat at his chest,
  // a dip, up on his toes with it over his head, the smear, SLAM (1s) on frame 29: its bottom centre on (250, 1190), upright;
  // pressed; he lets go (World's pose 'standing'), back on his heels, one proud heel click. The aim is that point (aimF).
  // info.pairHeld = the board's CENTRE while he holds it (0-6: World's 'held' board drawn 100 s below it, then rotated by
  // held.rot and squashed by held.sy about it); held -> {deg (0 = upright), sy (1 = face on, .3 = flat at his chest)}.
  const FB = GP(250, 1190);
  const FORM = (g, deg, sy, x2) => { const e = RT([7, 0], deg), qF = add(g, e), qB = sub(g, e), c = add(g, RT([0, -100 * sy], deg));   // g: the bottom centre
    return { aF: GPALM(FB, qF, deg - 90, 'grip', 'front', Object.assign({ po: sub(c, qF) }, x2)), aB: GPALM(FB, qB, deg - 90, 'grip', 'back', x2) }; };
  NEW.form_slam_v2 = { loop: false, follow: true, hero: 5, keys: [
    X(GD, X(FORM([30, -170], 0, .3), { head: { tilt: -8 }, expr: 'fussy', fr: 4 })),                                                    // 0 flat at his chest
    X(GD, X(FORM([22, -146], 8, .4), { root: [0, -.92], tst: .95, lean: 6, head: { tilt: -2 }, expr: 'fussy', fr: 3 })),               // 1 the dip
    X(GD, X(GTT(.7), X(FORM([-22, -292], -16, .8, { st: .08 }), { lean: -6, head: { tilt: -28 }, expr: 'fussy', fr: 2 }))),             // 2 up
    X(GD, X(GTT(1), X(FORM([-46, -350], -12, 1, { st: .16 }), { lean: -10, bend: -4, head: { tilt: -34 }, expr: 'strain', fr: 5 }))),   // 3 over his head, on his toes
    X(GD, X(GTT(1), X(FORM([-52, -328], -4, 1, { st: .16 }), { lean: -6, head: { tilt: -30 }, expr: 'fussy',
      smear: [{ limb: 'aF', from: [-.10, -1.0], via: [-.30, -1.05], type: 'brush', n: 4, col: 'sleeve' }], ones: 1 }))),          // 4 the smear
    X(GD, X(GTT(.9), X(FORM(FB, 0, 1, { st: .16 }), { sq: [1.03, .97], lean: -2, head: { tilt: -26 }, expr: 'deadpan', ones: 2 }))),   // 5 SLAM (1s, frame 29)
    X(GD, X(GTT(.9), X(FORM(FB, 0, 1, { st: .16 }), { lean: -2, head: { tilt: -26 }, expr: 'deadpan', ones: 2 }))),                 // 6 pressed
    X(GD, { root: [0, -.95], lean: -6, head: { tilt: -22 }, expr: 'proud', aF: am(.20, -.30, 'open', -1, -40, 'back'), aB: am(.10, -.20, 'open', -1, -40, 'back'), fr: 2 }),   // 7 lets go, back on his heels
    X(GD, { root: [0, -.92], tst: .93, expr: 'proud', ones: 2 }),                                                                  // 8 dip
    X(GD, { root: [0, -.98], air: .07, tst: 1.05, head: { tilt: -18 }, lB: lg(0, -.08, -22, 1), lF: lg(.02, -.08, 22, 1), expr: 'proud', ones: 2 }),   // 9 the heel click
    X(GD, { root: [0, -.93], tst: .94, sq: [1.04, .96], expr: 'proud', ones: 2 }),                                                 // 10 lands
    X(GD, { expr: 'proud', head: { tilt: -18 }, fr: 8, settle: 1 })] };                                                           // 11 proud
  HELD.form_slam_v2 = [[0, .3], [8, .4], [-16, .8], [-12, 1], [-4, 1], [0, 1], [0, 1]].map(([deg, sy]) => ({ deg, sy })).concat([null, null, null, null, null]);
  REL.form_slam_v2 = 7;

  // ---- G2 stamp_high_v2 (8.42 s): stamp_v2's beats stamping UP into the standing form (the stamp's face on its mark,
  // (270, 1132): the aim), then the take: the ribbon zips out (9.17 s), the stamp goes to his far hand, up on his toes,
  // the near hand takes the board by its bottom edge (CONTACT on 9, frame 20 = 9.25 s), down, the board upright at his
  // side. holdF 'stamp' (info.propF = its face) on 0-6, holdB 'stamp' from 7. info.pairHeld = the board's bottom centre
  // on 9-11 (World's form origin, full size), held.deg its angle (0 = upright): 9-10 by its bottom edge (over his head
  // as it comes down), 11 re-gripped by its near edge at his hip, the board upright beside him (its top level with his
  // kepi), held.side 1.
  const STF = GP(270, 1132), BB = GP(250, 1190);
  const STA = (Q, ra, x2) => GAT(STF, Q, ra, 1.27, 'grip', 'back', x2);   // the stamp's face on Q
  const STH = (x2) => X(GD, X({ holdF: 'stamp', expr: 'fussy' }, x2));
  const TAKE = (g, deg, s, x2) => GPALM(STF, g, deg - 90, s, 'front', Object.assign({ po: [0, 0] }, x2));
  NEW.stamp_high_v2 = { loop: false, follow: true, hero: 3, keys: [
    STH({ head: { tilt: -30 }, aF: am(.34, .46, 'grip', -1, 40, 'back'), fr: 1 }),                                                            // 0 eyes the mark
    STH(X(GTT(0), { root: [0, -.92], tst: .95, lean: 8, head: { tilt: -26 }, aF: STA([12, -150], -92), fr: 2 })),                              // 1 the wind-up: down, the stamp low
    STH(X(GTT(.8), { lean: -4, head: { tilt: -32 }, expr: 'deadpan', aF: STA(add(STF, [6, 38]), -96, { st: .1 }),
      smear: [{ limb: 'aF', from: [.20, .50], via: [.10, -.30], type: 'brush', n: 5, col: 'sleeve' }], ones: 1 })),                           // 2 the smear
    STH(X(GTT(1), { sq: [.97, 1.03], lean: -6, head: { tilt: -34 }, expr: 'deadpan', aF: STA(STF, -100, { st: .2 }), ones: 1 })),              // 3 STAMP (frame 7, 8.71 s)
    STH(X(GTT(1), { lean: -6, head: { tilt: -33 }, expr: 'deadpan', aF: STA(STF, -100, { st: .2 }), fr: 2 })),                                 // 4 pressed
    STH(X(GTT(.4), { lean: -2, head: { tilt: -26 }, expr: 'proud', aF: STA(add(STF, [10, 44]), -94, { st: .1 }), fr: 1 })),                    // 5 lift
    STH({ lean: -2, head: { tilt: -12 }, expr: 'proud', aF: am(.30, .44, 'grip', -1, 20, 'front', { ra: -70 }), aB: am(.30, .50, 'open', -1, 0, 'front', { ra: -20 }), fr: 1 }),   // 6 the stamp to his far hand
    X(GD, { holdB: 'stamp', head: { tilt: -30 }, expr: 'fussy', aB: am(-.10, .90, 'grip', -1, 0, 'back', { ra: 80 }), aF: am(.20, .40, 'open', -1, -20, 'front'), fr: 1 }),   // 7 eyes up: the ribbon zips (9.17 s)
    X(GD, X(GTT(.8), { holdB: 'stamp', lean: -6, head: { tilt: -34 }, expr: 'fussy', aB: am(-.10, .90, 'grip', -1, 0, 'back', { ra: 80 }), aF: TAKE(add(BB, [6, 20]), -10, 'open', { st: .1 }), fr: 1 })),   // 8 up for the board
    X(GD, X(GTT(1), { holdB: 'stamp', lean: -8, head: { tilt: -34 }, expr: 'fussy', aB: am(-.10, .90, 'grip', -1, 0, 'back', { ra: 80 }), aF: TAKE(BB, 0, 'grip', { st: .16 }), fr: 1 })),   // 9 CONTACT: the board's bottom edge (9.25 s)
    X(GD, X(GTT(.3), { holdB: 'stamp', lean: -2, head: { tilt: -16 }, expr: 'fussy', aB: am(-.10, .90, 'grip', -1, 0, 'back', { ra: 80 }), aF: TAKE([-14, -236], -6), fr: 1 })),   // 10 down: the board comes off
    X(GD, { holdB: 'stamp', head: { tilt: -14 }, expr: 'proud', aB: am(-.10, .90, 'grip', -1, 0, 'back', { ra: 80 }), aF: GPALM(STF, [24, -120], 0, 'grip', 'front', { po: [75, 50] }), fr: 2, settle: 1 })] };   // 11 at his side: by its near edge, upright beside him (9.42 s)
  HELD.stamp_high_v2 = [null, null, null, null, null, null, null, null, null, { deg: 0, side: 0 }, { deg: -6, side: 0 }, { deg: 3, side: 1 }];
  REL.stamp_high_v2 = 3;   // the stamp drawing (frame 7)

  // ---- G3 deal_v2 (0:23.5): the deck (3) in his far hand at his chest (info.pairHeld = its centre, held.deck = cards in
  // it); three deals a second apart (24 frames each): the near hand thumbs one off (holdF 'card' by its edge, cs/csy to
  // World's 2:1 card: arg.card {x, y, rot, s (of World's 300-wide card), sy, w, h} in a holdF function, info.propF = its
  // centre), THE FLICK (a 1s smear), the RELEASE (1s, the arm up and on, the card at the fingertips), the follow-through
  // (eyes after it), back to the deck, a proud hold. Release drawings: 2, 8, 14 (frames 3, 27, 51).
  const DCS = 2.4, DCY = .69;
  const DECK = (x2) => am(.34, .34, 'grip', -1, 0, 'front', Object.assign({ ra: -20, hi: 'palm', po: [8, -4] }, x2));
  const DK = (x2) => X(GD, X({ turn: .55, lean: -4, head: { tilt: -8 }, expr: 'proud', aB: DECK() }, x2));
  const CD = (h, ra, s, x2) => am(h[0], h[1], s || 'grip', -1, 0, 'front', Object.assign({ ra, cs: DCS, csy: DCY }, x2));
  const DEAL = (last) => [
    DK({ holdF: 'card', head: { tilt: 0 }, expr: 'fussy', aF: CD([.40, .30], -30), fr: 1 }),                                                  // thumbs one off
    DK({ holdF: 'card', lean: 2, head: { tilt: -10 }, expr: 'deadpan', aF: CD([.70, -.10], -40),
      smear: [{ limb: 'aF', from: [.40, .30], via: [.62, .12], type: 'brush', n: 4, col: 'sleeve' }], ones: 1 }),                          // THE FLICK (smear)
    DK({ holdF: 'card', lean: 4, head: { tilt: -16 }, expr: 'deadpan', aF: CD([.82, -.46], -55, 'open', { splay: 1.2 }), ones: 1 }),       // RELEASE
    DK({ lean: 2, head: { tilt: -20 }, expr: 'proud', aF: am(.70, -.56, 'open', -1, -30, 'front'), fr: 2 }),                                // follow-through
    DK({ head: { tilt: -12 }, expr: 'proud', aF: am(.36, .34, 'relax', -1, -20, 'front'), fr: 2 }),                                         // back to the deck
    DK(Object.assign({ head: { tilt: -14 }, expr: 'proud', aF: am(.34, .36, 'relax', -1, -20, 'front'), fr: last ? 8 : 6 }, last ? { settle: 1 } : {}))];   // proud hold
  NEW.deal_v2 = { loop: false, follow: true, hero: 2, keys: [].concat(DEAL(), DEAL(), DEAL(true)) };
  REL.deal_v2 = [2, 8, 14];
  HELD.deal_v2 = [].concat(...[0, 1, 2].map(n => [{ deck: 3 - n, deg: -30 }, { deck: 2 - n, deg: -40 }, { deck: 2 - n, deg: -55 }, { deck: 2 - n }, { deck: 2 - n }, { deck: 2 - n }]));

  // ---- G4 read_slip_v2 (0:29.5): the slip held at his eye level 120 px in front ((420, 1250)): he looks up at it, reads
  // (two small eye moves), a pause, one small reluctant nod, back up. Serious. 36 frames. Hands behind his back.
  NEW.read_slip_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { head: { tilt: -6 }, expr: 'notice', fr: 2 }),                                                     // 0 looks at it
    X(GD, { head: { tilt: -4, dx: .02 }, expr: 'deadpan', fr: 3 }),                                           // 1 reads
    X(GD, { head: { tilt: -3, dx: .05 }, expr: 'deadpan', fr: 3 }),                                           // 2 ... on along it
    X(GD, { head: { tilt: -5, dx: .03 }, expr: 'deadpan', fr: 5 }),                                           // 3 the pause
    X(GD, { head: { tilt: 7, dx: .03 }, shrug: .05, expr: 'deadpan', fr: 2 }),                                // 4 the nod (small)
    X(GD, { head: { tilt: -8, dx: .02 }, expr: 'deadpan', fr: 3, settle: 1 })] };                            // 5 back up

  // ---- G5 unlock_v2 (0:31): the key from his belt, up on his toes, into the lock plate (330.4, 1178): the aim (aimF),
  // the reluctant turn: two quarter-turn drawings (6 and 8; Sound's cues) with an 8-frame pause between, the click (9),
  // the key back to his belt. info.pairHeld = the key's TIP (World's key: its bow 27 px back along held.rot) on 1-3 and
  // 9-10, and the lock on 4-8; held -> {deg: the key's angle, turn: of a full turn (.25 on 6, .5 from 7)}.
  const LK0 = GP(330.4, 1178), KPK = .62;   // the pinch, hand-lengths from the wrist
  const KPO = ra => mulv(dv(ra), (KPK - .30) * 42 + 27);   // palm -> the key's tip (the bow in the pinch)
  const KH = (Q, ra, x2) => GPALM(LK0, add(Q, mulv(dv(ra), -(KPK - .30) * 42)), ra, 'grip', 'front', Object.assign({ po: KPO(ra) }, x2));   // the pinch on Q
  const KL = (ra, x2) => KH(LK0, ra, Object.assign({ po: mulv(dv(ra), (KPK - .30) * 42) }, x2));   // in the lock: info.pairHeld = the lock (the pinch)
  const KAM = (h, ra) => am(h[0], h[1], 'grip', -1, 0, 'front', { ra, hi: 'palm', po: KPO(ra) });
  NEW.unlock_v2 = { loop: false, follow: true, hero: 6, keys: [
    X(GD, { head: { tilt: -24 }, expr: 'deadpan', fr: 2 }),                                                                        // 0 looks at the lock
    X(GD, { head: { tilt: -10 }, expr: 'deadpan', aF: KAM([.10, .80], 90), fr: 2 }),                                               // 1 the hand to his belt: the key
    X(GD, { head: { tilt: -16 }, expr: 'deadpan', aF: KAM([.26, .40], -80), fr: 2 }),                                              // 2 the key out
    X(GD, X(GTT(.7), { lean: -4, head: { tilt: -30 }, expr: 'fussy', aF: KH(add(LK0, [-6, 36]), -80, { st: .06 }), fr: 2 })),      // 3 up on his toes, reaching
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -32 }, expr: 'fussy', aF: KL(-95, { st: .1 }), fr: 3 })),                      // 4 in: CONTACT
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -28 }, shrug: .08, expr: 'wistful', aF: KL(-95, { st: .1 }), fr: 3 })),        // 5 a reluctant beat
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -30 }, expr: 'deadpan', aF: KL(-50, { st: .1 }), fr: 4 })),                    // 6 the first quarter turn (cue) ... the pause (8 frames)
    X(GD, X(GTT(1), { lean: -6, head: { tilt: -31 }, expr: 'deadpan', aF: KL(-5, { st: .1 }), fr: 2 })),                     // 7 the second (cue)
    X(GD, X(GTT(.6), { sq: [1.02, .98], lean: -4, head: { tilt: -24 }, expr: 'notice', aF: KL(-5), fr: 2 })),                 // 8 the click
    X(GD, { head: { tilt: -18 }, expr: 'deadpan', aF: KAM([.26, .40], -80), fr: 2 }),                                              // 9 the key out, back on his heels
    X(GD, { head: { tilt: -10 }, expr: 'deadpan', aF: KAM([.10, .80], 90), fr: 2 }),                                               // 10 to his belt
    X(GD, { head: { tilt: -16 }, expr: 'deadpan', fr: 6, settle: 1 })] };                                                         // 11 hands behind his back
  HELD.unlock_v2 = [null, { deg: 90, turn: 0 }, { deg: -80, turn: 0 }, { deg: -80, turn: 0 }, { deg: -95, turn: 0 }, { deg: -95, turn: 0 }, { deg: -50, turn: .25 },
    { deg: -5, turn: .5 }, { deg: -5, turn: .5 }, { deg: -80, turn: 0 }, { deg: 90, turn: 0 }, null];

  // ---- G6 lift_glass_v2 (0:32.5): both hands under the hood's base front edge (y 1190) at x 300 and x 240 (190 is out of
  // his reach), on his toes; he lifts it as far as his arms go from the floor, 18 px (see lift_glass_step_v2 for more),
  // holds it with a 2-drawing strain loop (3-4: repeat for the take), lowers it, drops to his heels. Aims: aimF the near
  // grip, aimB the far one. info.handF / handB = the grips (the palms); held.lift = page px up from y 1190 at scale .93.
  const HGF = GP(300, 1190), HGB = GP(240, 1190);   // the far hand's nearest sure grip (190 and 214 are out of reach)
  const HL = (dy, s, x2) => ({ aF: GPALM(HGF, add(HGF, [0, -dy]), -90, s || 'grip', 'back', Object.assign({ st: .22, up: .2 }, x2)), aB: GPALM(HGB, add(HGB, [0, -dy]), -100, s || 'grip', 'back', Object.assign({ st: .22, up: .2 }, x2)) });
  const LIFTPX = [null, 0, 10, 19, 18, 8, 0, null, null];   // local px: all his far hand's reach gives from the floor (18 page px)
  NEW.lift_glass_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { head: { tilt: -30 }, expr: 'fussy', aF: am(.22, .50, 'relax', 1, -30, 'back'), aB: am(.14, .54, 'relax', 1, -30, 'back'), fr: 2 }),   // 0 eyes up
    X(GD, X(GTT(.8), X(HL(0, 'open'), { lean: -6, head: { tilt: -34 }, expr: 'fussy', fr: 2 }))),                                  // 1 up: the hands under the edge
    X(GD, X(GTT(1), X(HL(26), { lean: -8, head: { tilt: -38 }, expr: 'strain', fr: 2 }))),                                          // 2 the lift
    X(GD, X(GTT(1), X(HL(48, 'grip', { splay: 1.3 }), { lean: -9, tst: 1.12, head: { tilt: -40 }, expr: 'strain', fr: 1 }))),      // 3 held up: strain (loop 3-4)
    X(GD, X(GTT(1), X(HL(46, 'grip', { splay: 1.5 }), { lean: -10, tst: 1.11, head: { tilt: -41 }, expr: 'strainb', fr: 1 }))),    // 4
    X(GD, X(GTT(1), X(HL(20), { lean: -8, head: { tilt: -36 }, expr: 'fussy', fr: 2 }))),                                           // 5 lowering it
    X(GD, X(GTT(.9), X(HL(0), { lean: -6, head: { tilt: -32 }, expr: 'fussy', fr: 2 }))),                                           // 6 down on the dresser
    X(GD, { root: [0, -.92], sq: [1.03, .97], tst: .96, head: { tilt: -26 }, expr: 'o', aF: am(.20, -.20, 'open', -1, -40, 'back'), aB: am(.10, -.10, 'open', -1, -40, 'back'), fr: 1 }),   // 7 drops to his heels
    X(GD, { head: { tilt: -20 }, expr: 'deadpan', fr: 6, settle: 1 })] };                                                         // 8 hands behind his back
  HELD.lift_glass_v2 = LIFTPX.map(v => v == null ? null : { lift: +(v * S01).toFixed(1) });
  // ---- lift_glass_step_v2 (Look's re-stage): the same lift from World's footstool at his post (x 250-350), his mark
  // still on the floor (300, 1480), facing +1, after unlock_v2 11 (hands behind his back). 0-1 he steps up, 2 the hands
  // under the base, 3 the lift, 4-5 the strain loop (held.strain = 1: loop that pair), 6-7 lowered onto the dresser,
  // 8 down on his heels, 9-10 he steps down, 11 hands behind his back on the floor. Aims: aimF / aimB the grips.
  // On a 70 px stool (top y 1410) his reach lifts the base 87 page px (to y 1103); lift_glass_step95_v2 is the same on a
  // 95 px stool (top y 1385): 112 px (to y 1078). held.lift = page px up from 1190.
  const STEPUP = (stoolPx, L) => { const STL = stoolPx / S01 / 92;   // the stool's height in his legs (92 px at scale 1)
    const ON = (u, x2) => X({ root: [0, -.96 - .07 * u - STL], tst: 1 + .1 * u, lB: lg(-.08, -STL - .05 * u, 42 * u), lF: lg(.10, -STL - .05 * u, 42 * u) }, x2 || {});
    const pose = { loop: false, follow: true, hero: 4, keys: [
      X(GD, { root: [.02, -.96 - .45 * STL], lean: 8, bend: 3, head: { tilt: -14 }, expr: 'fussy', lB: lg(-.10, 0, 6), lF: lg(.12, -STL, -4, 1),
        aF: am(.30, .50, 'open', -1, -30, 'front'), aB: am(-.20, .60, 'open', -1, -30, 'back'), fr: 2 }),                            // 0 the near foot up onto the stool
      X(GD, X(ON(0), { lean: 2, head: { tilt: -26 }, expr: 'fussy', aF: am(.22, .50, 'relax', 1, -30, 'back'), aB: am(.14, .54, 'relax', 1, -30, 'back'), fr: 2 })),   // 1 up: eyes on the hood
      X(GD, X(ON(.2), X(HL(0, 'open'), { lean: -4, head: { tilt: -30 }, expr: 'fussy', fr: 2 }))),                                    // 2 the hands under the base
      X(GD, X(ON(.6), X(HL(L[3]), { lean: -6, head: { tilt: -36 }, expr: 'strain', fr: 2 }))),                                        // 3 the lift
      X(GD, X(ON(1), X(HL(L[4], 'grip', { splay: 1.3 }), { lean: -9, tst: 1.12, head: { tilt: -40 }, expr: 'strain', fr: 1 }))),     // 4 held up: strain (loop 4-5)
      X(GD, X(ON(1), X(HL(L[5], 'grip', { splay: 1.5 }), { lean: -10, tst: 1.11, head: { tilt: -41 }, expr: 'strainb', fr: 1 }))),   // 5
      X(GD, X(ON(.5), X(HL(L[6]), { lean: -7, head: { tilt: -34 }, expr: 'fussy', fr: 2 }))),                                         // 6 lowering it
      X(GD, X(ON(.2), X(HL(L[7]), { lean: -5, head: { tilt: -30 }, expr: 'fussy', fr: 2 }))),                                         // 7 down on the dresser
      X(GD, X(ON(0, { root: [0, -.92 - STL], tst: .96 }), { sq: [1.03, .97], head: { tilt: -24 }, expr: 'o', aF: am(.20, -.20, 'open', -1, -40, 'back'), aB: am(.10, -.10, 'open', -1, -40, 'back'), fr: 1 })),   // 8 lets go: down on his heels
      X(GD, { root: [-.02, -.96 - .55 * STL], lean: -4, head: { tilt: -12 }, expr: 'deadpan', lB: lg(-.10, -STL, 4), lF: lg(.14, -.30, -10, 1),
        aF: am(.30, .50, 'open', -1, -30, 'front'), aB: am(-.20, .60, 'open', -1, -30, 'back'), fr: 2 }),                            // 9 the near foot down
      X(GD, { root: [0, -.94], sq: [1.02, .98], head: { tilt: -16 }, expr: 'deadpan', fr: 1 }),                                     // 10 both down, at his post
      X(GD, { head: { tilt: -18 }, expr: 'deadpan', fr: 6, settle: 1 })] };                                                         // 11 hands behind his back
    const held = L.map((v, i) => v == null ? null : Object.assign({ lift: +(v * S01).toFixed(1) }, i === 4 || i === 5 ? { strain: 1 } : {}));
    return [pose, held]; };
  [NEW.lift_glass_step_v2, HELD.lift_glass_step_v2] = STEPUP(70, [null, null, 0, 50, 94, 92, 42, 0, null, null, null, null]);
  [NEW.lift_glass_step95_v2, HELD.lift_glass_step95_v2] = STEPUP(95, [null, null, 0, 60, 121, 119, 50, 0, null, null, null, null]);

  // ---- S1 write_v2 (0:03-0:08.5): Sam at x 470 facing -1 fills in the form standing on the dresser (its face x 175-325,
  // y 990-1190). The pen in his near hand (holdF 'pen': info.propF = its tip) writes along one line at y 1135, x 205 ->
  // 295 (6 places, a 3-drawing scribble at each, on 2s), lifts at its end and goes back to its start: the next line
  // (the paper feeds up, so the line stays put). A loop of 20 drawings, 40 frames. The far hand steadies the board's
  // top right corner (320, 1010). Aims: aimF the line's middle (250, 1135), aimB the corner.
  const WP = (Xp, Yp) => SP(470, -1, Xp, Yp), WLA = WP(250, 1135), WCR = WP(320, 1010);
  const PENT = ra => { const d = dv(ra); return [1.06 * d[0] + .02 * d[1], 1.06 * d[1] - .02 * d[0]]; };   // wrist -> the pen's tip (hand-lengths)
  const PENA = (A, tip, ra, x2) => Object.assign({ at: 'aim', ap: A, ao: sub(mulv(sub(tip, A), 1 / HAND), PENT(ra)), s: 'grip', b: -1, r: 0, ra, z: 'front' }, x2);
  const WB = (x2) => X(SAM1, X({ turn: .45, tuck: .5, root: [.02, -.975], lean: 12, bend: 4, head: { tilt: 22, dx: .05 }, expr: 'neutral', holdF: 'pen',
    lB: lg(-.16, 0, -2), lF: lg(.14, 0, 3), aB: SAT(WCR, WCR, -30, .30, 'open', 'back', { hi: 'palm' }) }, x2));
  const WSC = [[-.10, -.10], [.14, -.04], [-.02, .10]];
  NEW.write_v2 = { loop: true, follow: true, keys: [].concat(
    [...Array(18).keys()].map(i => { const u = Math.floor(i / 3) / 5, j = i % 3, tip = add(WP(205 + 90 * u, 1135), mulv(WSC[j], 12));
      return WB({ head: { tilt: 22 + [0, 1, .5][j], dx: .05 - .02 * u }, aF: PENA(WLA, tip, -40 + [0, 4, -3][j]), fr: 1 }); }),
    [WB({ head: { tilt: 20, dx: .02 }, aF: PENA(WLA, add(WP(300, 1135), [0, -26]), -48), fr: 1 }),                                  // the pen up at the end of the line
     WB({ head: { tilt: 21, dx: .05 }, aF: PENA(WLA, add(WP(205, 1135), [0, -16]), -36), fr: 1 })]) };                              // back to its start

  // ---- S2 put_back_v2 (0:11.4): from lift_v2 7 (cradled) at the lid mark (x 460, facing -1), the pair back into the box:
  // lift_v2 5 -> 4 -> CONTACT (= lift_v2 3, the pair on the shoe spot), the fingers open, the hands out, a small step back
  // and a guilty look down. info.pairHeld = the pair's ground point while he holds it (0-3), as lift_v2. 36 frames.
  const LIFT = d => KEY('lift_v2', d);
  const NOPO = k => { for (const a of ['aF', 'aB']) if (k[a]) delete k[a].po; return k; };
  NEW.put_back_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(LIFT(7), { expr: 'calm', fr: 1 }),                                                                   // 0 = lift_v2 7
    X(LIFT(5), { expr: 'guilty', head: { tilt: 24 }, fr: 2 }),                                             // 1 toward the box
    X(LIFT(4), { expr: 'guilty', head: { tilt: 26 }, fr: 2 }),                                             // 2 over it
    X(LIFT(3), { expr: 'guilty', head: { tilt: 28 }, fr: 3 }),                                             // 3 CONTACT: on the shoe spot
    X(NOPO(LIFT(2)), { expr: 'guilty', head: { tilt: 27 }, aF: { s: 'open' }, aB: { s: 'open' }, fr: 2 }), // 4 the fingers open
    X(NOPO(LIFT(1)), { expr: 'guilty', head: { tilt: 24 }, fr: 1 }),                                       // 5 the hands come out
    X(KEY('retreat_v2', 4), { fr: 2 }),                                                                    // 6 a small step back (= retreat_v2 4: Ep01's guilty stand)
    X(KEY('retreat_v2', 5), { head: { tilt: 24, dx: -.04 }, fr: 5, settle: 1 })] };                       // 7 a guilty look down (held)

  // ---- S3 exhausted_v2 (0:19.7): on a landing, facing +1: bent over, hands on his knees, a 4-drawing breath loop on 2s
  // ('strain'). exhausted_up_v2 (after it): he half straightens (0) and looks up the stair, weary (1, held). No smears.
  const EXK = (side, x2) => Object.assign({ kn: side, ko: [-.10, -.30], s: 'relax', hs: 'relax', b: 1, r: -10, z: side === 'F' ? 'front' : 'back' }, x2);
  const EX = (x2) => X(SAM1, X({ turn: .45, tuck: .3, root: [-.02, -.86], lean: 44, bend: 10, head: { tilt: -6, dx: .06 }, expr: 'strain',
    lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2), aF: EXK('F'), aB: EXK('B') }, x2));
  NEW.exhausted_v2 = { loop: true, follow: true, keys: [
    EX({ shrug: .05, tst: .97, fr: 1 }),                                                                   // out
    EX({ shrug: .22, tst: 1.02, root: [-.02, -.865], expr: 'strainb', fr: 1 }),                            // in: the shoulders heave
    EX({ shrug: .30, tst: 1.04, root: [-.02, -.868], head: { tilt: -9 }, expr: 'strainb', fr: 1 }),       // in
    EX({ shrug: .12, tst: .99, fr: 1 })] };                                                               // out
  NEW.exhausted_up_v2 = { loop: false, follow: true, after: 'exhausted_v2', hero: 1, keys: [
    X(SAM1, { turn: .4, tuck: .4, root: [-.01, -.93], lean: 22, bend: 6, shrug: .2, head: { tilt: -12, dx: .05 }, expr: 'meh', lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2),
      aF: EXK('F', { ko: [.05, -.80] }), aB: am(.10, .80, 'relax', -1, 4, 'back'), fr: 2 }),             // 0 half straightens, a hand still on his knee
    X(SAM1, { turn: .4, tuck: .45, root: [-.01, -.945], lean: 14, bend: 4, shrug: .26, head: { tilt: -30, dx: .03 }, expr: 'meh', lB: lg(-.20, 0, -2), lF: lg(.16, 0, 2),
      aF: am(.20, .80, 'relax', -1, 4, 'front'), aB: am(.06, .86, 'relax', -1, 4, 'back'), fr: 10, settle: 1 })] };   // 1 looks up the stair: weary (held)

  // ---- S4 circle_tuesday_v2 (0:28): Sam at x 520 facing -1. World's TUESDAY slip (inviteCard 'tuesday' at s .55, 132 x
  // 148) in his far hand at his chest, face on, held by its bottom edge; the pen in his near hand (holdF 'pen': info.propF
  // = its tip) rings the word in 4 drawings (1-4); then he bends and holds the slip down to the guard: its centre on
  // (420, 1250) (6-7, held 1.2 s). Calm. 8-9 (Look: no pop into lift_v2): up, the slip into his back trouser pocket and
  // the pen into his front one (8), hands at his sides, nothing held (9). info.pairHeld = the slip's centre (= a holdB function's arg.pair), held.deg its
  // angle (0 = upright). Aims baked; aimB (optional) = the slip's centre on 6-7, (420, 1250): the whole action moves with it.
  const CP = (Xp, Yp) => SP(520, -1, Xp, Yp), SLH = 148 / S01, SLD = CP(420, 1250);
  const SLIP = (c, deg, x2) => { const q = add(c, RT([0, SLH / 2 - 8], deg)); return SAT(SLD, q, deg - 90, .30, 'grip', 'front', Object.assign({ hi: 'palm', po: sub(c, q) }, x2)); };   // its bottom edge in his palm
  const SC0 = [150, -470];   // the slip's centre at his chest: chin to belly
  const RING = (th) => add(SC0, [Math.cos(th) * 52, Math.sin(th) * 24 - 10]);
  const CT = (x2) => X(SAM1, X({ turn: .4, tuck: .5, head: { tilt: 20, dx: .04 }, expr: 'calm', holdF: 'pen', aB: SLIP(SC0, 0) }, x2));
  const PB = (tip, ra) => PENA(SC0, tip, ra);
  const CBEND = (x2) => X(SAM1, X({ turn: .45, tuck: .4, root: [.04, -.80], lean: 26, bend: 10, head: { tilt: 24, dx: .05 }, expr: 'calm', holdF: 'pen',
    lB: lg(-.22, 0, 20, 1), lF: lg(.20, 0, 6), aF: am(.10, .70, 'grip', -1, 0, 'front', { ra: -100 }) }, x2));
  NEW.circle_tuesday_v2 = { loop: false, follow: true, hero: 7, keys: [
    CT({ aF: am(.30, .50, 'grip', -1, 0, 'front', { ra: -60 }), fr: 2 }),                                  // 0 the slip up, the pen ready
    CT({ aF: PB(RING(Math.PI), -45), fr: 2 }),                                                              // 1 the ring: its left
    CT({ aF: PB(RING(Math.PI * 1.5), -40), head: { tilt: 19 }, fr: 2 }),                                    // 2 top
    CT({ aF: PB(RING(0), -35), head: { tilt: 20 }, fr: 2 }),                                                // 3 right
    CT({ aF: PB(RING(Math.PI * .5), -42), head: { tilt: 21 }, fr: 2 }),                                     // 4 bottom: round
    CT({ aF: PB(add(RING(Math.PI * .9), [0, -30]), -40), head: { tilt: 16 }, fr: 2 }),                      // 5 the pen off
    CBEND({ root: [.04, -.84], lean: 22, aB: SLIP(SLD, -4), fr: 2 }),                                           // 6 bends: the slip down to the guard
    CBEND({ aB: SLIP(SLD, -2), fr: 14 }),                                                                   // 7 held there (1.2 s)
    X(SAM1, { turn: .4, tuck: .55, root: [.01, -.97], lean: 4, head: { tilt: 14, dx: .03 }, expr: 'calm', holdF: 'pen',
      aF: am(.12, .66, 'grip', -1, 0, 'front', { ra: 100 }), aB: am(-.30, .66, 'grip', -1, 0, 'back', { ra: 90, hi: 'palm', po: [0, 54] }), fr: 2 }),   // 8 the slip to his back pocket, the pen to his front one
    X(SAM1, { turn: .4, tuck: .6, head: { tilt: 10, dx: .03 }, expr: 'calm', fr: 6, settle: 1 })] };       // 9 hands at his sides
  HELD.circle_tuesday_v2 = [0, 0, 0, 0, 0, 0, -4, -2, 90].map(d => ({ deg: d })).concat([null]);
  HELD.circle_tuesday_v2[8].pocket = 1;   // 8: going into the pocket (draw it behind him, or not at all)

  // ---- carry_pair_v2 (Look, after lift_v2 7 -> set_down_v2 0): the walk from the lid mark (460) to 770, facing +1, the pair
  // cradled at his chest as lift_v2 7 (both palms up under the soles). stroll_v2's legs (12 drawings on 2s, planted feet,
  // stride .11 leg a drawing: POPP.stride('sam', 'carry_pair_v2', .93) = 32.5 page px), its bob carried into the pair.
  // info.pairHeld = the pair's ground point every drawing (World's 'display' pair unflipped at facing +1: the near hand
  // under the near shoe, the far hand under the far one, as lift_v2's PAIRC mirrored).
  const SVP0 = POSES.stroll_v2;
  const CRP = (j) => { const dy = (.984 + SVP0.keys[j].root[1]) * 318, g = [119.4, -393.5 + dy], nF = add(g, [2 / S01, 6 / S01]), nB = add(g, [34 / S01, -14 / S01]);
    return { aF: { at: 'aim', ap: nF, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: false, hi: 'aim', po: sub(g, nF), z: 'front' },
      aB: { at: 'aim', ap: nB, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: true, hi: 'aim', z: 'back' } }; };
  NEW.carry_pair_v2 = { loop: true, follow: true, stride: SVP0.stride, keys: SVP0.keys.map((k, j) => {
    const q = JSON.parse(JSON.stringify(k)); delete q.aF; delete q.aB;
    return Object.assign(q, { turn: .55, tuck: .65, lean: 3, head: { tilt: 20 + q.head.tilt, dx: .04 }, expr: 'calm' }, CRP(j)); }) };

  // ---- S5 set_down_v2 (34.67 s): after the carry, at x 770 now facing -1 (toward the box), the pair cradled at his chest
  // (as lift_v2 6): he crouches and sets it on the floor at (664, 1480), 106 px in front of him (CONTACT on 3), lets go
  // and stands, ready for sit_lace on the seat {x 760, y 1330, floor 1480} facing -1. 20 frames. info.pairHeld = the
  // pair's ground point while he holds it (0-3), as lift_v2. Aims baked (aimF / aimB would be the hands at CONTACT).
  const SDP = (Xp, Yp) => SP(770, -1, Xp, Yp), G5 = SDP(664, 1480);
  const AF5 = SDP(664 + 2, 1480 + 6), AB5 = SDP(664 + 34, 1480 - 14);   // the hands at CONTACT: every drawing aims there
  const CRAD = (gx, gy, x2F, x2B) => { const nF = SDP(gx + 2, gy + 6), nB = SDP(gx + 34, gy - 14);   // lift_v2's PAIRC from this mark
    return { aF: Object.assign({ at: 'aim', ap: AF5, ao: add(mulv(sub(nF, AF5), 1 / HAND), [-.34, .04]), s: 'relax', b: -1, r: 0, ra: -8, flip: false, hi: 'aim', po: sub(SDP(gx, gy), AF5), z: 'front' }, x2F),
      aB: Object.assign({ at: 'aim', ap: AB5, ao: add(mulv(sub(nB, AB5), 1 / HAND), [-.34, .04]), s: 'relax', b: -1, r: 0, ra: -8, flip: true, hi: 'aim', z: 'back' }, x2B) }; };
  const SDK = (x2) => X(SAM1, X({ turn: .4, tuck: .5, expr: 'calm', lB: lg(-.16, 0, -2), lF: lg(.14, 0, 3) }, x2));
  const CROUCH = { root: [-.04, -.60], lean: 35, bend: 10, head: { tilt: 27, dx: .05 }, lB: lg(-.26, 0, 30, 1), lF: lg(.10, 0, 4) };
  NEW.set_down_v2 = { loop: false, follow: true, hero: 3, keys: [
    SDK(X(CRAD(658, 1116), { root: [0, -.982], lean: 3, tuck: .65, head: { tilt: 28, dx: .04 }, fr: 1 })),                                    // 0 cradled at his chest (= lift_v2 6, here)
    SDK(X(CRAD(662, 1260), { root: [0, -.84], lean: 22, bend: 8, head: { tilt: 26, dx: .05 }, lB: lg(-.22, 0, 12, 1), lF: lg(.10, 0, 2), fr: 1 })),   // 1 the crouch begins
    SDK(X(CRAD(664, 1452), X(CROUCH, { fr: 2 }))),                                                                                               // 2 low, nearly down
    SDK(X(CRAD(664, 1480, { s: 'open' }, { s: 'open' }), X(CROUCH, { root: [-.04, -.59], fr: 2 }))),                                             // 3 CONTACT: on the floor
    SDK({ root: [-.04, -.66], lean: 30, bend: 8, head: { tilt: 22, dx: .05 }, lB: lg(-.26, 0, 26, 1), lF: lg(.10, 0, 4), aF: am(.40, .70, 'open', -1, -20, 'front'), aB: am(.30, .72, 'open', -1, -20, 'back'), fr: 1 }),   // 4 lets go
    SDK({ root: [-.02, -.88], lean: 12, bend: 4, head: { tilt: 16, dx: .04 }, aF: am(.14, .88, 'relax', -1, 4), aB: am(.02, .90, 'relax', -1, 3, 'back'), fr: 1 }),   // 5 rising
    SDK({ root: [0, -.975], head: { tilt: 14, dx: .04 }, aF: am(.02, .95, 'relax', -1, 4), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 2, settle: 1 })] };   // 6 standing, ready to sit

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
