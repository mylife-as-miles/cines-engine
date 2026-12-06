/* =====================================================================================
   Short 03 cast: "Why Eye Contact Makes Your Mind Go Blank"              short03/kit/people.js
   =====================================================================================
   Owner: Short 03 cast. A plain script. Load it AFTER pop-test/kit/pop_people.js (and pop_world.js):
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../kit/people.js"></script>

   What it does, and what it never does
     - Adds poses named s03_* to POPP's pose table (POPP._POSES, the table POPP.figure reads); a name that already
       exists is never replaced. Puts everything else under POPP.short03. Changes no existing pose, cast spec, function
       or export; pop_people.js is untouched. POPP.poses / POPP.v2 / POPP.ids are snapshots taken when pop_people.js
       loaded, so nothing that lists the Ep01 cast or poses sees these. Proof: kit/cast_sheet/proof.json (0 px: every
       drawing of every pre-existing pose, every cast id, the option paths; run cast_sheet/shoot.js proof).
     - The new cast are specs in POPP.short03.cast (not in POPP.cast). Draw them, and Sam's new business, with
       POPP.short03.figure or the hooks below (plain POPP.figure(g, POPP.short03.cast.partner, ...) also works but gives
       the partner the rig's fallback head instead of her own).
     - Deterministic: everything is picked from opts.t (seconds, 12 drawings a second, on 2s) or opts.drawing; no
       Math.random, no clock. No #F8CC00 (a cast colour within 40 of it refuses to load), no lavender, no salmon, no
       #86CFEA. Sam never looks to camera; the partner's eyes stay on Sam.
     - Sheets: kit/cast_sheet/short03_cast_1_conversation.png, _2_gag, _3_examiner, _4_office (sheet.html, shoot.js).

   Frame and units
     1080 x 1920 page px, camera at rest. Lines 2.75 px (opts.lw; the clerks 2.2). figure() returns info points in
     DEVICE px like POPP (through g's transform at the call); the hooks return them in the CALL's coordinates (info.device
     keeps device px). holdF functions get PAGE px (POPP's rule). A page that pushes in with a g transform passes
     lw: 2.75 / k to keep 2.75 px on screen.

   ---- API (one line each) -------------------------------------------------------------------------------------
   POPP.short03.figure(g, who, o) -> info   who: 'partner' | 'examiner' | 'clerk_a'..'clerk_d' | 'sam' (or a spec).
       o = POPP.figure's opts (x, y, scale, facing, pose, t | drawing, mod, aimF / aimB, holdF / holdB, layer, seat,
       table, expr, lw), plus:
         anchor 'waist'   x, y = the waist (pelvis) point of the pose's drawing 0 instead of the feet (waist-up shots).
         seat, table      seated poses: POPP's own (seat {x, y} = the seat top, or a height above y; table {top} | {h});
                          hands on the table are POPP table-space hands, so they land on the top at any staging.
                          opts.aimF / aimB move a table hand: with a seat (object, or x) and table {top} the aim is
                          turned into table space, the hand's centre (info.handX) lands on it and the forearm lies on
                          the top behind it; otherwise the hand is aimed (info.handX = the aim).
         aims {tag: [x, y]}  page targets for tagged hands. Page tags default to Sets' anchors: grab (107, 684) and place
                          (430, 605) = the bubble's grip held from below (speechBubble gripAngle 90) at its lost and home
                          anchors; show (600, 760), stack (900, 1228), pile (560, 1228). Clerk tags drawer, trayA, trayB
                          default to offsets from the clerk's own mark. opts.aimF / aimB always win.
         gaze [dx, dy]    Sam (dot eyes): moves his eye dot, -1..1; +x the way the head looks, +y down. Keys may carry it.
         flat true        Sam's FLAT-EYE MODE: small whites with ink pupils; pupil [dx, dy] (eye units, 1 = the white's
                          edge; or {L, R}); pupils false = empty whites; blink 1 | 2. info.eyeL / eyeR {x, y, r, w, h,
                          hidden} (profile: the far eye is hidden behind the nose, where the second pupil comes from).
         hx {...}         the partner's head: look [dx, dy] (-1..1, +x toward the way she faces), lid 0-1, blink 0|1|2,
                          brow (lift, head heights), mouth 'soft'|'smile'|'o'|'flat', turn 0-.9. Keys carry it; opts win.
                          With opts.t she blinks on a seed (half, shut, half every 43 drawings); autoBlink false = off.
       info adds: eyeL, eyeR (screen left / right), face, mouth, propF / propB (held card centres), handF / handB, release
       (true on a release drawing).
   Hooks (the names the director's page calls; POPP.figure's opts, role defaults, info in the call's coordinates):
   POPP.short03.partner(g, o)   default pose s03_partner_listen, facing -1; expr 'sleepy' = a shut blink, 'smile' | 'happy'
       | 'calm' = her smile, 'o'; recog n (no pose given) = s03_partner_recognise drawing n.
   POPP.short03.samConv(g, o)   default s03_sam_listen, facing 1 (flat / pupil / pupils / gaze as above).
   POPP.short03.samSeat(g, o)   default s03_sam_sit_look, facing 1; no x, y, seat: Sets' seat (300, 1330), table top 1230,
       scale 1.3. Rest hands on his own side of the table: F (432, 1219), B (404, 1219); opts.aimF / aimB move them.
   POPP.short03.examiner(g, o)  default s03_exam_hold, facing -1; no x, y, seat: Sets' seat (800, 1330), table top 1230,
       scale 1.3. Rest hand B (690, 1219) (and F (680, 1219) when it is not holding the card).
   POPP.short03.worker(g, o)    o.who 'clerk_a'..'clerk_d' or o.n 0-3; default s03_clerk_sort, scale .48.
   POPP.short03.samFlatEye(g, info, {pupil, pupils, blink, pose, drawing, mod}) -> {eyeL, eyeR, eyes}   flat eyes over a
       Sam already drawn (info from samConv / figure).
   POPP.short03.userInfo(g, info) -> info   device px -> the coordinates of g's current transform (info.device kept).
   POPP.short03.drawingAt(pose, t) -> {drawing, done}   on 2s from t (seconds); a pose with loopFrom loops its tail.
   POPP.short03.giantEyes(g, x, y, s, {n, gap, look, lid, blink, dilate, squash, streak, iris, brows, skin, lw})
       -> {eyes: [{x, y, w, h, iris: [x, y], r}]}   flat almond eyes, 400 x 250 page px each at s 1 (page px, g's
       transform). n 1 | 2, gap = centre to centre (page px, default 520 s), look [-1..1, -1..1] (screen),
       lid 0-1, blink 0 | 1 (half) | 2 (shut) (a blink on 2s: 1, 2, 1), dilate 0-1, squash = the height factor (1 none,
       < 1 squashed and wider, > 1 stretched and narrower; volume kept) or [sx, sy] about each eye's centre,
       streak [dx, dy] (speed lines trailing a fast move, page px).
   POPP.short03.pupilBug(g, x, y, s, {pose, t, drawing, facing, dir, lw}) -> {x, y, r, top, hands}
       Sam's escaped pupil as a creature: an ink disc 26 px across at s 1 with two line legs and a glint. (x, y) = the
       ground point between its feet, except 'peek': (x, y) = the point on the wall's top edge it peeks over (draw it
       before the wall's front layer). Poses: 'hop' (4), 'run' (4), 'duck' (2), 'peek' (4), 'zip' (1: the snap-back
       smear; dir = the travel direction, radians), 'stand' (2). At the face camera s .55 = the size of his pupil.
   POPP.short03.eyeFrame(info, who, o) -> {O, U, V}   the head frame in device px (head heights) from an info.
   POPP.short03.card(g, x, y, s, {rot, text, lines})   the default held card (the page's own wordCard / questionCard
       replace it through o.holdF / holdB functions: they get POPP's arg plus arg.card {x, y, rot, s, w, h}; e.g.
       questionCard(g, a.card.x, a.card.y, a.card.w / 300) or wordCard(g, a.card.x, a.card.y, a.card.w / 70)).
   POPP.short03.flatEye(g, w, h, o)   the eye itself at g's origin. .cast, .clerks, .poses, .staging, .release(pose),
       .loopFrom(pose), .colors, .version.

   ---- Cast ----------------------------------------------------------------------------------------------------
   partner   the conversation partner. Waist-up opposite Sam, facing -1. Warm and neutral: burnt-orange cardigan over
             a mint top, long dark hair, a three-quarter head of her own with flat almond eyes (the giantEyes design)
             that always look at Sam. About Sam's height at the same scale.
   examiner  serious, upright, long-armed; silver crop, small round glasses, forest blazer, paper shirt. Seated.
   clerk_a .. clerk_d   the miniature inner-office workers (about 230 px tall at scale .48): a round one in ochre,
             a tall one in mint, one in terracotta with long auburn hair, a small one in paper and plum.
   ---- Poses (24 fps; frames per drawing on 2s; 1s marked o) ----------------------------------------------------
   Partner (standing, waist-up; anchor 'waist'):
     s03_partner_listen     16, 20, 12 (loop)              attentive, eyes on Sam, a slow breath. Her blink is seeded from
                                                           opts.t (half, shut, half every 43 drawings; opts.blink 0|1|2
                                                           or hx.blink overrides, autoBlink false turns it off).
     s03_partner_wait       10, 6, 14, 6 (loop)            patient: a small head tilt and back.
     s03_partner_recognise  4, 4, 4, 16                    brows up, a small nod (chin dips, a soft smile), held.
   Sam, conversation (standing, facing +1, waist-up; anchor 'waist'; default mark: scale 2.0, waist (290, 1320), head about y 770-940; the
                          partner: waist (835, 1330), facing -1):
     s03_sam_listen         12, 12 (loop)                  a breath, hands low.
     s03_sam_blank          4, 2o, 2o, 4, 20               about to answer, the jolt (1s), overshoot (1s), the startled
                                                           stare, held (the bubble empties on 1).
     s03_sam_pupils         4, 2o, 2o, 6, 4                the body for the flat-eye gag: the stare (hold 0, empty),
                                                           the snap back (jolt, 1s), a blink (1s), settle, held.
     s03_sam_look_aside     4, 4, 16                       the head turns away and UP to screen left (2 drawings), the
                                                           eyes up-left, thinking (held).
     s03_sam_reach_bubble   4, 4, 2o, 2o, 4, 4, 6, 8       the far hand up-left to aims.grab (107, 684), grabs (1s),
                                                           the pull (brush smear, 1s), in to aims.place (430, 605), lets
                                                           go, the hand down (held). info.handB = the hand's grip point.
     s03_sam_turn_back      4, 2, 12                       the head comes back to the partner (one in-between), held.
     s03_sam_recognise      4, 4, 4, 16                    a tiny beat: brows up, then a closed small smile + chin dip.
   Sam, examiner table (seated, facing +1, seat (300, 1330), scale 1.3, table top edge y 1230):
     s03_sam_sit_look       12, 12 (loop)                  attentive, eyes up at the card.
     s03_sam_glance_aside   4, 3o, 3o, 6                   the eyes flick away and back (1s).
     s03_sam_look_away      4, 4, 16                       the head turns away and up, eyes up-left (held, thinking).
     s03_sam_answer         4, 4 (loop)                    mouth open, an open hand / closed: a 2-drawing talk loop.
     s03_sam_watch_screen   4, 16                          the head up toward a screen up-right (held).
   Examiner (seated, facing -1, seat (800, 1330), scale 1.3, table top edge y 1230; the near hand holds the card):
     s03_exam_next          4, 4, 4, 4                     the near hand back to the stack (aims.stack (900, 1228)),
                                                           takes the top card, brings it in. propF from drawing 1.
     s03_exam_present       4, 2o, 2o, 4, 8                lifts it (brush smear, 1s), up to aims.show (600, 760), card
                                                           face cheated to camera, overshoot, settle.
     s03_exam_hold          12, 12 (loop)                  holding it up, waiting, a tiny head tilt.
     s03_exam_file          4, 4, 4, 8                     down to the done pile (aims.pile (560, 1228)), lets go on 2.
     s03_exam_nod           4, 4, 8                        a small neutral nod.
   Clerks (standing; scale .48 = about 230 px; floor y = opts.y):
     s03_clerk_search       4, 4, 4, 4 | 4, 4, 4, 4 (loopFrom 3)  reach the drawer (aims.drawer), pull it, hand in,
                                                           rummage loop. s03_clerk_rummage = the loop alone.
     s03_clerk_carry        2 x 8 (walk on 2s)             a word card held up in the near hand. stride .2 leg.
     s03_clerk_compare      6, 4, 6, 4 (loop)              a card in each hand, the head goes between them.
     s03_clerk_select       4, 4, 2o, 2o, 12               looks, lifts, 'got it' (up on the toes, 1s), settles, held.
     s03_clerk_blocked      2o, 2o, 4 | 2, 2, 2, 2 (loopFrom 2)  stopped short, leans back peering up (at a giant eye),
                                                           a small fluster loop.
     s03_clerk_sort         4, 4, 6, 4, 4 (loop)           calm: takes a card from aims.trayA, looks, files it in
                                                           aims.trayB, the hand back.
     s03_clerk_toss         4, 4, 2o, 2o, 4, 8             wind, the toss (brush smear), RELEASE (drawing 3:
                                                           info.release), follow, settle.
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short03 people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;

  // ---- small helpers (pop_people.js's own, copied; it does not export them)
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
  const mul = (a, s) => [a[0] * s, a[1] * s], lerp = (a, b, t) => a + (b - a) * t;
  const lerp2 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const copy = v => JSON.parse(JSON.stringify(v));
  const KEY = (pose, d) => { const k = copy(POSES[pose].keys[d]); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };

  // ---- colours: the editorial palette (bible 07) plus Short 03's forest, ochre and paper
  const C = {
    ink: '#16121a', forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC',
    slate: '#5F7FA0', plum: '#7B5E8C', terracotta: '#C4553D', burnt: '#D9783F', moss: '#8A8A45', mint: '#A9C9B5',
    iris: '#3a2722', skinShade: 'rgba(22,18,26,0.12)'
  };
  const LW = 2.75;

  // ================================================================== the cast (specs; POPP.cast is not touched)
  const CAST = {};
  // The conversation partner: an ordinary woman of Sam's age, warm and neutral. Burnt-orange cardigan over a mint top,
  // charcoal-plum trousers, long dark hair with a soft side part. Her own three-quarter head (s03head) carries the flat
  // almond eyes the ECU blows up. Clear of Sam's navy and cream, shoe yellow, lavender and salmon; reads on plum.
  CAST.partner = {
    id: 's03_partner', name: 'The partner', role: 'Brain Dose Short 03', ep: 1, seed: 131, expr: 'neutral',
    head: 64, neck: 24, neckW: 24, torso: 180, leg: 322, arm: 286, ankle: 22, hipW: 24, shW: 46, hand: 70, shoe: 104,
    body: { hip: 50, waist: 40, chest: 46, sh: 44, bust: 8 },
    legW: { thigh: 46, knee: 30, calf: 33, ankle: 19 }, armW: { up: 24, el: 21, fo: 23, wr: 18 },
    skin: '#a8673f', face: { nose: 'button', ear: 0, brow: 1, lash: 1, eyeY: -.52 },
    hair: { type: 'long', color: '#2a1915' },
    top: { type: 'cardigan', color: C.burnt, armShade: '#C4662F', inner: C.mint, sleeve: .94, ease: 7, hem: -.16, buttons: C.paper, pocket: 0 },
    bottom: { type: 'wide', color: '#3d3443', w: [68, 58, 54], crop: .92, cuff: 0 },
    socks: { color: '#3d3443', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: {}, over: {}, lw: LW,
    s03head: { hair: '#2a1915', hairHi: '#4a2e25', iris: C.iris, brow: '#2a1915', lip: '#8e4a32', turn: .42 }
  };
  // The examiner: serious, upright, long arms and a long neck; a silver crop, small round glasses, heavy dark brows,
  // a forest blazer with ochre buttons over a paper shirt. Seated at the examiner table; reads on slate.
  CAST.examiner = {
    id: 's03_examiner', name: 'The examiner', role: 'Brain Dose Short 03', ep: 1, seed: 137, expr: 'deadpan',
    head: 62, neck: 34, neckW: 22, torso: 206, leg: 344, arm: 322, ankle: 22, hipW: 22, shW: 46, hand: 80, shoe: 112,
    body: { hip: 44, waist: 38, chest: 46, sh: 46, bust: 10 },
    legW: { thigh: 40, knee: 28, calf: 30, ankle: 19 }, armW: { up: 27, el: 22, fo: 25, wr: 19 },
    skin: '#e6b48f', headK: [.95, 1.07, 1.0], face: { nose: 'pointy', ear: 1, brow: 2, eyeY: -.54 },
    hair: { type: 'crew', color: '#d6cfc1' },
    top: { type: 'blazer', color: C.forest, shirt: C.paper, buttons: C.ochre, cuff: C.forest, sleeve: 1, ease: 8, sleeveEase: 5 },
    bottom: { type: 'wide', color: '#2b2a30', w: [50, 42, 40], cuff: 0, lines: '#1d1c21' },
    shoes: { type: 'lace', color: C.ink, sole: C.ink, shade: '#3a3440', lace: '#4a4450' },
    acc: { glasses: 'round' }, over: {}, lw: LW
  };
  // The inner-office clerks: toy proportions (bigger heads, short legs) so they read at 230 px. No logos, no caps.
  const CLERK = { ep: 1, expr: 'neutral', over: {}, lw: 2.2, head: 74, neck: 12, ankle: 20, hand: 66, shoe: 92,
    socks: { color: '#3a3430', h: .1 }, shoes: { type: 'lace', color: '#3a312d', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' } };
  CAST.clerk_a = merge(CLERK, { id: 's03_clerk_a', name: 'Clerk A (round)', seed: 141, torso: 150, leg: 196, arm: 210, hipW: 26, shW: 46,
    body: { hip: 56, waist: 60, chest: 58, sh: 48, belly: 30 }, legW: { thigh: 40, knee: 30, calf: 31, ankle: 19 }, armW: { up: 26, el: 22, fo: 24, wr: 18 },
    skin: '#e7a37c', face: { nose: 'bulb', ear: 1, brow: 1 }, hair: { type: 'crew', color: '#cfc6b6' },
    top: { type: 'cardigan', color: C.ochre, inner: C.paper, sleeve: .92, ease: 12, hem: -.14, buttons: '#7a5a2a', pocket: 1 },
    bottom: { type: 'wide', color: '#4a3a32', w: [56, 50, 48], cuff: 0 }, acc: { glasses: 'round' } });
  CAST.clerk_b = merge(CLERK, { id: 's03_clerk_b', name: 'Clerk B (tall)', seed: 149, head: 68, neck: 22, torso: 176, leg: 250, arm: 246, hipW: 20, shW: 40,
    body: { hip: 38, waist: 34, chest: 38, sh: 40 }, legW: { thigh: 32, knee: 24, calf: 25, ankle: 16 }, armW: { up: 22, el: 18, fo: 20, wr: 16 },
    skin: '#6e4430', face: { nose: 'long', ear: 1, brow: 1 }, hair: { type: 'hightop', color: '#1f1714' },
    top: { type: 'shirt', color: C.mint, sleeve: .5, roll: 1, ease: 10 },
    bottom: { type: 'wide', color: C.slate, w: [46, 40, 38], cuff: 1 } });
  CAST.clerk_c = merge(CLERK, { id: 's03_clerk_c', name: 'Clerk C (auburn)', seed: 151, torso: 160, leg: 214, arm: 222, hipW: 22, shW: 42,
    body: { hip: 46, waist: 38, chest: 42, sh: 42, bust: 8 }, legW: { thigh: 36, knee: 26, calf: 28, ankle: 17 }, armW: { up: 24, el: 19, fo: 21, wr: 16 },
    skin: '#f0c19c', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1 }, hair: { type: 'long', color: '#8a3d26' },
    top: { type: 'jumper', color: C.terracotta, band: C.cream, ease: 14, long: .1 },
    bottom: { type: 'wide', color: C.cream, w: [50, 44, 42], crop: .9, cuff: 1 } });
  CAST.clerk_d = merge(CLERK, { id: 's03_clerk_d', name: 'Clerk D (small)', seed: 157, head: 70, torso: 134, leg: 180, arm: 190, hipW: 18, shW: 36,
    body: { hip: 36, waist: 32, chest: 36, sh: 36 }, legW: { thigh: 30, knee: 22, calf: 24, ankle: 15 }, armW: { up: 21, el: 17, fo: 19, wr: 15 },
    skin: '#9a5c3c', face: { nose: 'button', ear: 1, brow: 1 }, hair: { type: 'bun', color: '#1c1512' },
    top: { type: 'shirt', color: C.paper, sleeve: .45, roll: 1, ease: 8 },
    bottom: { type: 'wide', color: C.plum, w: [40, 36, 34], cuff: 1, belt: C.ink } });
  const CLERKS = ['clerk_a', 'clerk_b', 'clerk_c', 'clerk_d'];
  // Short 03 carries no shoe yellow: refuse any cast colour that is #F8CC00 or within 40 of it per channel
  (function guard(v, at) {
    if (typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v)) {
      const n = parseInt(v.slice(1), 16), d = Math.max(Math.abs((n >> 16) - 0xF8), Math.abs(((n >> 8) & 255) - 0xCC), Math.abs((n & 255) - 0x00));
      if (d <= 40) throw new Error('short03 people.js: ' + at + ' ' + v + ' is shoe yellow (#F8CC00 is reserved)');
    } else if (v && typeof v === 'object') for (const k in v) guard(v[k], at + '.' + k);
  })({ CAST, C }, 'cast');
  const castOf = who => typeof who === 'string' ? (CAST[who] || POPP.cast[who]) : who;

  // ================================================================== staging (the director's boards, 2026-12-06)
  // Aims are baked as POPP's ap (px at scale 1 from the mark, +x = facing) for these marks; opts.aims / aimF override.
  const STG = {
    samConv: { scale: 2.0, facing: 1, waist: [290, 1320] },        // head about x 330, y 770-940 (the director's board)
    partner: { scale: 2.0, facing: -1, waist: [835, 1330] },       // head about x 790
    samTable: { scale: 1.3, facing: 1, seat: [300, 1330], table: 1230 },
    examiner: { scale: 1.3, facing: -1, seat: [800, 1330], table: 1230, show: [600, 760], stack: [900, 1228], pile: [560, 1228] },
    // the hand's grip on the bubble, held from below (Sets' speechBubble gripAngle 90): the lost bubble (90, 560) rot -8 deg
    // and its place (430, 480), 380 x 250 (Sets' conversation anchors)
    bubble: { grab: [107, 684], place: [430, 605], gripAngle: 90 },
    clerk: { scale: .48, floor: 1180 }
  };
  // page targets for tagged hands (page px, camera at rest; Sets' anchors). opts.aims overrides any of them; clerk tags
  // (drawer, trayA, trayB) have no page default and fall back to their baked offsets from the clerk's own mark.
  const PAGE_AIMS = { grab: STG.bubble.grab, place: STG.bubble.place, show: STG.examiner.show, stack: STG.examiner.stack, pile: STG.examiner.pile };
  // the mark (POPP's opts.x, y) for a seat anchor without floor, as POPP.figure computes it
  const seatMark = (ch, seat, scale, facing) => [seat[0] + .06 * ch.leg * scale * facing, seat[1] + (ch.leg * .48 + ch.ankle - ch.legW.thigh * .5) * scale];
  // the mark for a waist anchor: the standing root is [rn0 * L, rn1 * L - ankle] from the mark
  const waistMark = (ch, waist, root, scale, facing) => [waist[0] - root[0] * ch.leg * scale * facing, waist[1] - (root[1] * ch.leg - ch.ankle) * scale];
  const apOf = (mark, scale, facing, p) => [(p[0] - mark[0]) / (scale * facing), (p[1] - mark[1]) / scale];

  // ================================================================== poses
  const NEW = {}, REL = {}, LOOPF = {};

  // ---- the partner (standing, facing -1 toward Sam; waist-up). hx = her head (look toward Sam: +x).
  const PB = { turn: .4, root: [0, -.97], lean: 4, arch: .02, ptilt: 3, tilt: -2, tuck: .4, head: { tilt: 4, dx: .03 }, expr: 'neutral',
    lB: lg(-.14, 0, -2), lF: lg(.12, 0, 3),
    aF: am(-.04, .95, 'relax', -1, 2, 'front'), aB: am(-.06, .95, 'relax', -1, 2, 'back'),
    hx: { look: [.62, .05], mouth: 'soft' } };
  NEW.s03_partner_listen = { loop: true, follow: true, hero: 0, keys: [
    X(PB, { fr: 8 }),
    X(PB, { tst: 1.012, shrug: .05, head: { tilt: 3 }, fr: 10 }),
    X(PB, { head: { tilt: 5 }, fr: 6 })] };
  NEW.s03_partner_wait = { loop: true, follow: true, hero: 2, keys: [
    X(PB, { fr: 5 }),
    X(PB, { head: { tilt: -2, dx: .04 }, tilt: -4, hx: { look: [.6, .02] }, fr: 3 }),
    X(PB, { head: { tilt: -7, dx: .05 }, tilt: -5, hx: { look: [.6, 0], brow: .01, mouth: 'smile' }, fr: 7 }),
    X(PB, { head: { tilt: -2, dx: .04 }, tilt: -3, fr: 3 })] };
  NEW.s03_partner_recognise = { loop: false, follow: true, hero: 3, keys: [
    X(PB, { fr: 2 }),
    X(PB, { head: { tilt: 0 }, hx: { brow: .035, look: [.62, -.05], mouth: 'soft' }, fr: 2 }),
    X(PB, { head: { tilt: 12, dx: .04 }, lean: 6, hx: { brow: .02, mouth: 'smile', lid: .15 }, fr: 2 }),
    X(PB, { head: { tilt: 6 }, hx: { brow: .01, mouth: 'smile' }, fr: 8, settle: 1 })] };

  // ---- Sam, conversation (standing, facing +1, waist-up)
  const SAM1 = KEY('stand_v2', 0);
  const SC = X(SAM1, { turn: .4, root: [0, -.982], lean: 3, tuck: .6, ptilt: 3, tilt: -1, head: { tilt: 5, dx: .03 }, expr: 'neutral' });
  const SCM = waistMark(POPP.cast.sam, STG.samConv.waist, SC.root, STG.samConv.scale, 1);
  const SAP = p => apOf(SCM, STG.samConv.scale, 1, p);
  NEW.s03_sam_listen = { loop: true, follow: true, keys: [
    X(SC, { fr: 6 }),
    X(SC, { tst: 1.01, shrug: .05, head: { tilt: 4 }, fr: 6 })] };
  NEW.s03_sam_blank = { loop: false, follow: true, hero: 3, keys: [
    X(SC, { lean: 5, head: { tilt: 0, dx: .04 }, expr: 'ask', aF: am(.16, .52, 'palm', -1, -50, 'front'), fr: 2 }),          // 0 about to answer
    X(SC, { lean: -2, tst: 1.04, shrug: .35, head: { tilt: -6, dx: .01 }, expr: 'notice',
      aF: am(.13, .56, 'open', -1, -30, 'front', { splay: 1.4 }), ones: 2 }),                                                  // 1 the jolt (1s)
    X(SC, { lean: 0, tst: 1.02, shrug: .28, head: { tilt: -3 }, expr: 'notice', aF: am(.14, .56, 'open', -1, -36, 'front', { splay: 1.2 }), ones: 2 }),   // 2 overshoot (1s)
    X(SC, { lean: 1, tst: 1.0, shrug: .24, head: { tilt: -2 }, expr: 'blank', aF: am(.07, .72, 'relax', -1, -12, 'front'), fr: 2 }),   // 3 the stare
    X(SC, { lean: 1, shrug: .22, head: { tilt: -2 }, expr: 'blank', aF: am(.06, .74, 'relax', -1, -10, 'front'), fr: 10, settle: 1 })] };   // 4 held
  // the gag: flat-eye mode is the wrapper's (opts.flat); these keys only carry the body (and pupil defaults)
  const SG = X(SC, { lean: 1, shrug: .22, head: { tilt: -2 }, expr: 'blank', aF: am(.06, .74, 'relax', -1, -10, 'front'), flat: 1 });
  NEW.s03_sam_pupils = { loop: false, follow: true, hero: 0, keys: [
    X(SG, { pupils: 0, fr: 2 }),                                                                                              // 0 the empty stare (hold it while they run)
    X(SG, { tst: .95, shrug: .4, head: { tilt: 4 }, pupil: [0, 0], ones: 2 }),                                                // 1 SNAP: they land (1s)
    X(SG, { tst: 1.03, shrug: .15, head: { tilt: -4 }, pupil: [0, 0], blink: 1, ones: 2 }),                                    // 2 a blink (1s)
    X(SG, { shrug: .1, head: { tilt: 0 }, pupil: [.1, 0], fr: 3 }),                                                           // 3 settle
    X(SG, { shrug: .08, head: { tilt: 1 }, pupil: [.2, 0], fr: 2, settle: 1 })] };                                             // 4 held
  // look aside: away and UP to screen left (back over the near shoulder: head.flip), eyes up toward the far corner
  NEW.s03_sam_look_aside = { loop: false, follow: true, hero: 2, keys: [
    X(SC, { head: { tilt: -8, dx: .02 }, expr: 'neutral', gaze: [-.9, -.6], fr: 2 }),                                          // 0 the eyes go first
    X(SC, { lean: -1, head: { tilt: -12, flip: true, fx: .06 }, tilt: -2, expr: 'neutral', gaze: [.6, -.8], fr: 2 }),         // 1 the head turns
    X(SC, { lean: -2, shrug: .06, head: { tilt: -20, flip: true, fx: .08 }, tilt: -3, expr: 'neutral', gaze: [.7, -.9], fr: 8, settle: 1 })] };   // 2 thinking (held)
  // reach_bubble: the far hand (B) goes up-left (behind him) to the bubble's grip, takes it, pulls it in over the gap
  const RB = (x2) => X(SC, X({ head: { tilt: -18, flip: true, fx: .08 }, tilt: -3, expr: 'neutral', gaze: [.6, -.6] }, x2));
  const GRAB_AP = SAP(STG.bubble.grab), PLACE_AP = SAP(STG.bubble.place);
  const BH = (tag, p, s, x2) => Object.assign({ at: 'aim', ap: p, ao: [0, 0], hi: 'aim', tag, s: s || 'grip', b: 1, r: 0, z: 'back' }, x2);
  NEW.s03_sam_reach_bubble = { loop: false, follow: true, hero: 3, keys: [
    RB({ lean: -2, aB: am(-.24, -.30, 'open', 1, -150, 'back'), fr: 2 }),                                                     // 0 the hand rises
    RB({ lean: -4, tilt: -6, aB: BH('grab', GRAB_AP, 'open', { ra: -125, lead: .4, st: .12, splay: 1.3 }), fr: 2 }),           // 1 at the bubble, open
    RB({ lean: -4, tilt: -6, aB: BH('grab', GRAB_AP, 'grip', { ra: -125, lead: .4, st: .12 }), ones: 2 }),                     // 2 GRABS (1s)
    RB({ lean: 2, tilt: -2, head: { tilt: -12, flip: false, fx: 0 }, gaze: [.4, -.7],
      aB: BH(['grab', 'place', .62], lerp2(GRAB_AP, PLACE_AP, .62), 'grip', { ra: -100, st: .06,
        smear: 1 }), smear: [{ limb: 'aB', from: [-.55, -.75], type: 'brush', n: 3 }], ones: 2 }),                             // 3 the pull (1s)
    RB({ lean: 3, head: { tilt: -10, flip: false, fx: 0 }, gaze: [.3, -.8], aB: BH('place', PLACE_AP, 'grip', { ra: -90 }), fr: 2 }),   // 4 in, over the gap
    RB({ lean: 3, head: { tilt: -8, flip: false, fx: 0 }, gaze: [.3, -.7], aB: BH('place', PLACE_AP, 'open', { ra: -90, splay: 1.2 }), fr: 2 }),   // 5 lets go
    RB({ lean: 2, head: { tilt: -2, flip: false, fx: 0 }, gaze: [.2, -.3], aB: am(-.16, .50, 'relax', -1, 14, 'back'), fr: 3 }),   // 6 the hand comes down
    RB({ lean: 3, head: { tilt: 4, flip: false, fx: 0 }, gaze: null, expr: 'neutral', aB: am(-.04, .9, 'relax', -1, 6, 'back'), fr: 4, settle: 1 })] };   // 7 held
  NEW.s03_sam_turn_back = { loop: false, follow: true, hero: 2, keys: [
    X(SC, { lean: -2, shrug: .06, head: { tilt: -20, flip: true, fx: .08 }, tilt: -3, expr: 'neutral', gaze: [.7, -.9], fr: 2 }),   // 0 = look_aside 2
    X(SC, { lean: 0, head: { tilt: -6, dx: .03 }, tilt: -2, expr: 'neutral', gaze: [-.5, -.3], fr: 1 }),                       // 1 the in-between (the eyes lag)
    X(SC, { lean: 3, head: { tilt: 5, dx: .03 }, expr: 'neutral', fr: 6, settle: 1 })] };                                       // 2 back on the partner
  NEW.s03_sam_recognise = { loop: false, follow: true, hero: 3, keys: [
    X(SC, { fr: 2 }),
    X(SC, { head: { tilt: 1 }, expr: 'notice', fr: 2 }),                                                                       // brows up: the beat
    X(SC, { head: { tilt: 10, dx: .035 }, lean: 4, expr: 'calm', fr: 2 }),                                                     // the chin dips, a closed smile
    X(SC, { head: { tilt: 7 }, expr: 'calm', fr: 8, settle: 1 })] };

  // ---- Sam, examiner table (seated, facing +1): forearms on the table, the head up toward the raised card.
  // Hands on the table are POPP's table-space hands (tb: arm lengths from the table's near edge; opts.table sets its top),
  // so they land on the top at any seat, scale and table height.
  const SB0 = { seat: 1, turn: .35, root: [-.06, 0], legs: 'FB', lF: lg(.40, 0, -6, 1), lB: lg(.47, 0, 4, 1, { r: .7 }) };
  // A rest hand: tb = the wrist; tk = the elbow on the top behind it, by a forearm that foreshortens as the hand comes in
  // toward the body (the elbow goes out to the side, toward camera, never back through the body). figure() uses the same
  // rule when opts.aimF / aimB move a table hand.
  const FORE = x => Math.min(.46, Math.max(.16, .16 + .8 * (x + .3)));
  const ON = (x, y, s, r, z, x2) => am(0, 0, s || 'relax', 1, r == null ? -6 : r, z || 'front', Object.assign({ tb: [x, y], tk: [x - FORE(x), y], fl: 0 }, x2));
  const ST0 = X(SB0, { lean: 10, tilt: 2, tuck: .4, head: { tilt: -14, dx: .05 }, expr: 'neutral',
    aF: ON(-.195, -.03, 'relax', -6, 'front'), aB: ON(-.27, -.03, 'relax', -6, 'back') });   // rest hands on his own side of the table
  NEW.s03_sam_sit_look = { loop: true, follow: true, keys: [X(ST0, { fr: 6 }), X(ST0, { tst: 1.01, head: { tilt: -15 }, fr: 6 })] };
  NEW.s03_sam_glance_aside = { loop: false, follow: true, hero: 0, keys: [
    X(ST0, { fr: 2 }),
    X(ST0, { head: { tilt: -10 }, gaze: [-1, -.4], ones: 3 }),                                                                 // the eyes flick away (1s)
    X(ST0, { head: { tilt: -13 }, gaze: [.3, 0], ones: 3 }),                                                                   // and back (1s)
    X(ST0, { fr: 3, settle: 1 })] };
  NEW.s03_sam_look_away = { loop: false, follow: true, hero: 2, keys: [
    X(ST0, { head: { tilt: -16 }, gaze: [-.9, -.6], fr: 2 }),
    X(ST0, { lean: 6, head: { tilt: -16, flip: true, fx: .06 }, gaze: [.6, -.8], fr: 2 }),
    X(ST0, { lean: 5, shrug: .06, head: { tilt: -24, flip: true, fx: .08 }, gaze: [.7, -.9], expr: 'neutral', fr: 8, settle: 1 })] };
  NEW.s03_sam_answer = { loop: true, follow: true, keys: [
    X(ST0, { lean: 12, head: { tilt: -10 }, expr: 'ask', aF: am(.40, .20, 'palm', -1, -40, 'front', { tb: null, tk: null, fl: 0 }), fr: 2 }),
    X(ST0, { lean: 11, head: { tilt: -12 }, expr: 'neutral', aF: am(.38, .25, 'open', -1, -30, 'front', { tb: null, tk: null, fl: 0 }), fr: 2 })] };
  NEW.s03_sam_watch_screen = { loop: false, follow: true, hero: 1, keys: [
    X(ST0, { head: { tilt: -26 }, gaze: [.4, -.6], fr: 2 }),
    X(ST0, { lean: 4, head: { tilt: -38, dx: .02 }, gaze: [.5, -.8], expr: 'neutral', fr: 8, settle: 1 })] };

  // ---- the examiner (seated, facing -1). The near hand (F) holds the card; the far hand (B) rests on the table.
  // The card hand is aimed at page targets by tag (show / stack / pile, from Sets' anchors; opts.aims moves them; td =
  // a page-px offset); the baked ap is the same point for the default seat (800, 1330) at 1.3, a fallback only.
  const EXC = CAST.examiner, EXS = STG.examiner;
  const EXM = seatMark(EXC, EXS.seat, EXS.scale, -1);
  const EAP = p => apOf(EXM, EXS.scale, -1, p);
  const EP = (tag, td) => { const T = t => PAGE_AIMS[t]; const p = Array.isArray(tag) ? lerp2(T(tag[0]), T(tag[1]), tag[2]) : T(tag); return EAP(td ? add(p, td) : p); };
  const EH = (tag, td, s, x2) => Object.assign({ at: 'aim', ap: EP(tag, td), ao: [0, 0], hi: 'aim', tag, td: td || null, s: s || 'grip', b: -1, r: 0, z: 'front' }, x2);
  const EB = X(SB0, { turn: .4, lean: 2, arch: -.02, tilt: -2, tuck: .5, head: { tilt: -4, dx: .02 }, expr: 'deadpan',
    aB: ON(-.27, -.03, 'relax', -6, 'back'), aF: ON(-.245, -.03, 'relax', -6, 'front') });   // rest hands on his own side
  NEW.s03_exam_next = { loop: false, follow: true, hero: 2, keys: [
    X(EB, { head: { tilt: 4 }, aF: EH(['pile', 'stack', .7], [0, -70], 'open', { ra: 40, ao: [0, -.6], tb: null, tk: null, fl: 0 }), fr: 2 }),   // 0 the hand back to the stack
    X(EB, { lean: -2, head: { tilt: 10 }, aF: EH('stack', [0, -10], 'grip', { ra: 80, ao: [0, -.25], tb: null, tk: null, fl: 0 }), card: 1, fr: 2 }),   // 1 takes the top card
    X(EB, { lean: 0, head: { tilt: 6 }, aF: EH(['stack', 'show', .35], null, 'grip', { ra: -60, tb: null, tk: null, fl: 0 }), card: 1, fr: 2 }),   // 2 brings it in
    X(EB, { lean: 2, head: { tilt: 2 }, aF: EH(['stack', 'show', .5], null, 'grip', { ra: -80, tb: null, tk: null, fl: 0 }), card: 1, fr: 2 })] };   // 3 ready
  const EHU = (tag, td, s, x2) => EH(tag, td, s, Object.assign({ tb: null, tk: null, fl: 0 }, x2));
  NEW.s03_exam_present = { loop: false, follow: true, hero: 3, keys: [
    X(EB, { lean: 3, head: { tilt: 0 }, aF: EHU(['stack', 'show', .55], null, 'grip', { ra: -80 }), card: 1, fr: 2 }),                   // 0 low, ready
    X(EB, { lean: -2, tst: 1.03, head: { tilt: -6 }, aF: EHU(['stack', 'show', .9], null, 'grip', { ra: -95, st: .05 }), card: 1,
      smear: [{ limb: 'aF', from: [.20, .40], type: 'brush', n: 3, col: 'sleeve' }], ones: 2 }),                                        // 1 the lift (1s)
    X(EB, { lean: -3, tst: 1.04, head: { tilt: -8 }, aF: EHU('show', [0, -14], 'grip', { ra: -95, st: .06 }), card: 1, ones: 2 }),       // 2 overshoot (1s)
    X(EB, { lean: -1, head: { tilt: -5 }, aF: EHU('show', null, 'grip', { ra: -92 }), card: 1, fr: 2 }),                                  // 3 presented
    X(EB, { lean: -1, head: { tilt: -4 }, aF: EHU('show', null, 'grip', { ra: -92 }), card: 1, fr: 4, settle: 1 })] };                     // 4 held
  NEW.s03_exam_hold = { loop: true, follow: true, keys: [
    X(EB, { lean: -1, head: { tilt: -4 }, aF: EHU('show', null, 'grip', { ra: -92 }), card: 1, fr: 6 }),
    X(EB, { lean: -1, head: { tilt: 2, dx: .03 }, aF: EHU('show', null, 'grip', { ra: -92 }), card: 1, fr: 6 })] };
  NEW.s03_exam_file = { loop: false, follow: true, hero: 3, keys: [
    X(EB, { lean: 2, head: { tilt: 4 }, aF: EHU(['show', 'pile', .5], null, 'grip', { ra: -40 }), card: 1, fr: 2 }),                      // 0 down
    X(EB, { lean: 6, head: { tilt: 10 }, aF: EHU('pile', [0, -30], 'grip', { ra: 60, ao: [0, -.2] }), card: 1, cardFlat: .5, fr: 2 }),   // 1 over the pile
    X(EB, { lean: 6, head: { tilt: 10 }, aF: EHU('pile', null, 'open', { ra: 70, ao: [0, -.35] }), fr: 2 }),                              // 2 laid down, lets go
    X(EB, { fr: 4, settle: 1 })] };                                                                                                       // 3 rest
  REL.s03_exam_file = 2;
  NEW.s03_exam_nod = { loop: false, follow: true, hero: 0, keys: [
    X(EB, { fr: 2 }), X(EB, { head: { tilt: 12 }, fr: 2 }), X(EB, { fr: 4, settle: 1 })] };

  // ---- the clerks (standing). Aims at scale 1 from the mark: drawer forward at chest height, trays at table height.
  const CK = { turn: .35, root: [0, -.96], lean: 3, arch: .02, ptilt: 2, tilt: -2, head: { tilt: 4 }, expr: 'neutral',
    lB: lg(-.17, 0, -3), lF: lg(.15, 0, 4), aB: am(-.06, .9, 'relax', -1, 4, 'back'), aF: am(.06, .88, 'relax', -1, 6, 'front') };
  const CA = (tag, p, s, x2) => Object.assign({ at: 'aim', ap: p, ao: [0, 0], hi: 'aim', tag, s: s || 'grip', b: -1, r: 0, z: 'front' }, x2);
  const DRAWER = [150, -330], TRAYA = [90, -250], TRAYB = [230, -250];
  NEW.s03_clerk_search = { loop: false, follow: true, hero: 2, keys: [
    X(CK, { lean: 6, head: { tilt: 0 }, aF: CA('drawer', DRAWER, 'open', { ra: 0 }), fr: 2 }),                                        // 0 the hand to the drawer
    X(CK, { lean: -6, root: [-.02, -.95], head: { tilt: -4 }, aF: CA('drawer', add(DRAWER, [-46, 0]), 'grip', { ra: 0 }), fr: 2 }),      // 1 pulls it out
    X(CK, { lean: 16, head: { tilt: 22, dx: .06 }, expr: 'focus', aF: CA('drawer', add(DRAWER, [-10, 6]), 'open', { ra: 70 }),
      aB: am(.34, .46, 'relax', -1, -10, 'back'), fr: 2 }),                                                                            // 2 the hand in, peering
    X(CK, { lean: 18, head: { tilt: 26, dx: .07 }, expr: 'focus', aF: CA('drawer', add(DRAWER, [-24, 10]), 'grip', { ra: 80 }), aB: am(.34, .46, 'relax', -1, -10, 'back'), fr: 2 }),   // 3 rummage
    X(CK, { lean: 17, head: { tilt: 24, dx: .06 }, expr: 'focus', aF: CA('drawer', add(DRAWER, [4, 4]), 'open', { ra: 60 }), aB: am(.34, .46, 'relax', -1, -10, 'back'), fr: 2 }),
    X(CK, { lean: 19, head: { tilt: 28, dx: .07 }, expr: 'squint', aF: CA('drawer', add(DRAWER, [-16, 12]), 'grip', { ra: 90 }), aB: am(.34, .46, 'relax', -1, -10, 'back'), fr: 2 }),
    X(CK, { lean: 17, head: { tilt: 23, dx: .06 }, expr: 'focus', aF: CA('drawer', add(DRAWER, [8, 6]), 'open', { ra: 50 }), aB: am(.34, .46, 'relax', -1, -10, 'back'), fr: 2 })] };
  LOOPF.s03_clerk_search = 3;
  NEW.s03_clerk_rummage = { loop: true, follow: true, keys: NEW.s03_clerk_search.keys.slice(3).map(copy) };
  // carry: the walk's keys with the near hand holding a card up by the face
  const WALK = POSES.walk.keys.map(k => { const q = copy(k); delete q.smear; return q; });
  NEW.s03_clerk_carry = { loop: true, hold: 1, stride: .2, follow: true, keys: WALK.map((k, i) => X(k, {
    expr: 'neutral', head: { tilt: -6 }, aF: am(.44, -.06 + (i % 4 === 1 ? .02 : 0), 'grip', -1, -70, 'front'), card: 1 })) };
  NEW.s03_clerk_compare = { loop: true, follow: true, keys: [
    X(CK, { lean: 2, head: { tilt: -10 }, aF: am(.46, .10, 'grip', -1, -60, 'front'), aB: am(.30, .44, 'grip', -1, -40, 'back'), card: 1, cardB: 1, expr: 'focus', fr: 3 }),
    X(CK, { lean: 3, head: { tilt: 4 }, aF: am(.46, .12, 'grip', -1, -60, 'front'), aB: am(.30, .44, 'grip', -1, -40, 'back'), card: 1, cardB: 1, expr: 'neutral', fr: 2 }),
    X(CK, { lean: 5, head: { tilt: 20 }, aF: am(.46, .12, 'grip', -1, -60, 'front'), aB: am(.30, .42, 'grip', -1, -40, 'back'), card: 1, cardB: 1, expr: 'focus', fr: 3 }),
    X(CK, { lean: 3, head: { tilt: 4 }, aF: am(.46, .12, 'grip', -1, -60, 'front'), aB: am(.30, .44, 'grip', -1, -40, 'back'), card: 1, cardB: 1, expr: 'neutral', fr: 2 })] };
  NEW.s03_clerk_select = { loop: false, follow: true, hero: 3, keys: [
    X(CK, { lean: 6, head: { tilt: 14 }, aF: am(.40, .40, 'grip', -1, -50, 'front'), card: 1, expr: 'focus', fr: 2 }),
    X(CK, { lean: 2, head: { tilt: 0 }, aF: am(.36, .12, 'grip', -1, -70, 'front'), card: 1, expr: 'o', fr: 2 }),
    X(CK, { root: [0, -1.0], lean: -4, tst: 1.05, lB: lg(-.17, -.04, 30), lF: lg(.15, -.03, 26), head: { tilt: -12 },
      aF: am(.30, -.62, 'grip', -1, -90, 'front'), card: 1, expr: 'grin', smear: [{ limb: 'aF', from: [.36, .12], type: 'brush', n: 2 }], ones: 2 }),   // got it (1s)
    X(CK, { root: [0, -.98], lean: -2, tst: 1.02, head: { tilt: -8 }, aF: am(.30, -.56, 'grip', -1, -90, 'front'), card: 1, expr: 'happy', ones: 2 }),
    X(CK, { lean: -1, head: { tilt: -6 }, aF: am(.32, -.50, 'grip', -1, -88, 'front'), card: 1, expr: 'happy', fr: 6, settle: 1 })] };
  NEW.s03_clerk_blocked = { loop: false, follow: true, hero: 2, keys: [
    X(CK, { lean: 8, head: { tilt: -10 }, expr: 'o', aF: am(.34, .40, 'open', -1, -20, 'front', { splay: 1.4 }), aB: am(.20, .50, 'open', -1, -10, 'back'), ones: 2 }),   // stopped short (1s)
    X(CK, { root: [-.02, -.95], lean: -12, bend: -4, head: { tilt: -24 }, expr: 'notice', aF: am(.30, .30, 'open', -1, -40, 'front', { splay: 1.3 }),
      aB: am(.10, .40, 'open', -1, -30, 'back'), ones: 2 }),                                                                         // leans back, peering up (1s)
    X(CK, { root: [-.02, -.95], lean: -12, bend: -4, head: { tilt: -26 }, expr: 'o', aF: am(.26, .26, 'open', -1, -50, 'front', { splay: 1.4 }), aB: am(.12, .38, 'open', -1, -40, 'back'), fr: 2 }),
    X(CK, { root: [-.02, -.95], lean: -11, bend: -5, head: { tilt: -22, dx: -.02 }, expr: 'notice', aF: am(.30, .34, 'open', -1, -30, 'front', { splay: 1.2 }), aB: am(.16, .40, 'open', -1, -20, 'back'), fr: 1 }),
    X(CK, { root: [-.02, -.95], lean: -12, bend: -4, head: { tilt: -27 }, expr: 'o', aF: am(.24, .24, 'open', -1, -56, 'front', { splay: 1.4 }), aB: am(.10, .36, 'open', -1, -44, 'back'), fr: 1 }),
    X(CK, { root: [-.02, -.95], lean: -12, bend: -4, head: { tilt: -23 }, expr: 'notice', aF: am(.30, .32, 'open', -1, -34, 'front', { splay: 1.2 }), aB: am(.14, .40, 'open', -1, -24, 'back'), fr: 1 })] };
  LOOPF.s03_clerk_blocked = 2;
  NEW.s03_clerk_sort = { loop: true, follow: true, keys: [
    X(CK, { lean: 8, head: { tilt: 16 }, expr: 'calm', aF: CA('trayA', TRAYA, 'open', { ra: 60 }), fr: 2 }),                           // 0 at tray A
    X(CK, { lean: 6, head: { tilt: 8 }, expr: 'calm', aF: CA(['trayA', 'trayB', .3], add(lerp2(TRAYA, TRAYB, .3), [0, -60]), 'grip', { ra: -40 }), card: 1, fr: 2 }),   // 1 a card up
    X(CK, { lean: 5, head: { tilt: 6 }, expr: 'calm', aF: CA(['trayA', 'trayB', .5], add(lerp2(TRAYA, TRAYB, .5), [0, -70]), 'grip', { ra: -60 }), card: 1, fr: 3 }),   // 2 a look at it
    X(CK, { lean: 9, head: { tilt: 18 }, expr: 'calm', aF: CA('trayB', add(TRAYB, [0, -16]), 'grip', { ra: 50 }), card: 1, fr: 2 }),   // 3 into tray B
    X(CK, { lean: 6, head: { tilt: 10 }, expr: 'serene', aF: CA(['trayB', 'trayA', .5], add(lerp2(TRAYB, TRAYA, .5), [0, -24]), 'relax', { ra: 30 }), fr: 2 })] };   // 4 the hand back
  NEW.s03_clerk_toss = { loop: false, follow: true, hero: 3, keys: [
    X(CK, { lean: 2, head: { tilt: 4 }, aF: am(.34, .40, 'grip', -1, -40, 'front'), card: 1, fr: 2 }),
    X(CK, { lean: -6, root: [-.02, -.95], head: { tilt: 0 }, aF: am(-.30, .70, 'grip', -1, 30, 'front'), card: 1, fr: 2 }),          // wind back
    X(CK, { lean: 8, head: { tilt: -6 }, aF: am(.56, .20, 'grip', -1, -40, 'front', { st: .1 }), card: 1,
      smear: [{ limb: 'aF', from: [-.30, .70], type: 'brush', n: 3 }], ones: 2 }),                                                       // the toss (1s)
    X(CK, { lean: 10, head: { tilt: -10 }, aF: am(.70, -.10, 'open', -1, -60, 'front', { st: .12, splay: 1.3 }), ones: 2 }),           // RELEASE (1s)
    X(CK, { lean: 6, head: { tilt: -8 }, expr: 'smile', aF: am(.62, .02, 'open', -1, -40, 'front'), fr: 2 }),
    X(CK, { lean: 3, head: { tilt: -4 }, expr: 'smile', fr: 4, settle: 1 })] };
  REL.s03_clerk_toss = 3;

  // ---- register (never replacing an existing pose)
  const names = [];
  for (const n of Object.keys(NEW)) {
    if (Object.prototype.hasOwnProperty.call(POSES, n)) { if (W.console) W.console.warn('short03 people.js: ' + n + ' exists; not replaced'); continue; }
    POSES[n] = NEW[n]; names.push(n);
  }

  // ================================================================== timing: on 2s, ones-aware, loopFrom
  function exposure(def) { return def.keys.map(k => k.ones ? (k.ones === true ? 1 : k.ones) : (k.fr || def.hold || 1) * 2); }
  function drawingAt(pose, t) {
    const def = POSES[pose]; if (!def) return null;
    const ex = exposure(def), tot = ex.reduce((a, b) => a + b, 0), lf = LOOPF[pose];
    let f = Math.floor(t * 24 + 1e-6), done = false;
    if (def.loop === false && lf != null) {
      const head = ex.slice(0, lf).reduce((a, b) => a + b, 0), tail = tot - head;
      if (f >= head) f = head + ((f - head) % tail);
    } else if (def.loop === false) { if (f >= tot - 1) done = true; f = clamp(f, 0, tot - 1); }
    else f = ((f % tot) + tot) % tot;
    f = Math.max(0, f);
    let i = 0; while (i < ex.length - 1 && f >= ex[i]) { f -= ex[i]; i++; }
    return { drawing: i, done, frame: f, frames: ex[i] };
  }
  const keyOf = (pose, o) => {
    const def = POSES[pose]; if (!def) return { key: {}, i: 0, def: null };
    const n = def.keys.length;
    const i = o.drawing != null ? ((o.drawing % n) + n) % n : o.t != null ? drawingAt(pose, o.t).drawing : (def.hero || 0);
    return { key: def.keys[i], i, def };
  };

  // ================================================================== the flat almond eye (giantEyes, the partner, Sam)
  // drawn at (0, 0) in the current transform, w wide and h tall, the outer corner at +x. o: lid 0-1, look [-1..1, -1..1]
  // (local), dilate 0-1, lw (in these units), iris, pupils (false: empty), skin (lid colour; null = no lid surface),
  // lash (outer lashes 0-3), hl (true), whiteCol.
  function almondPts(w, h, lid) {
    const k = h / .8625, oy = .056 * k;
    const P = (x, y) => [x * w, y * k + oy];
    const Ci = P(-.5, .04), Co = P(.5, -.10);
    const top = [P(-.22, -.66), P(.26, -.62)], bot = [P(.24, .50), P(-.24, .52)];
    const t = clamp(lid || 0, 0, 1), botRev = [bot[1], bot[0]];
    const lidC = [lerp2(top[0], botRev[0], t), lerp2(top[1], botRev[1], t)];
    return { Ci, Co, top, bot, lidC, k, oy };
  }
  function flatEye(g, w, h, o) {
    o = o || {};
    const A = almondPts(w, h, o.lid), lw = o.lw || LW, look = o.look || [0, 0];
    const path = (c1, c2, close) => { const p = new Path2D(); p.moveTo(A.Ci[0], A.Ci[1]); p.bezierCurveTo(c1[0][0], c1[0][1], c1[1][0], c1[1][1], A.Co[0], A.Co[1]);
      if (close) p.bezierCurveTo(A.bot[0][0], A.bot[0][1], A.bot[1][0], A.bot[1][1], A.Ci[0], A.Ci[1]); return p; };
    const full = path(A.top, null, true), open = path(A.lidC, null, true);
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    if (o.skin && (o.lid || 0) > 0) { g.fillStyle = o.skin; g.fill(full); }
    const r = h * .40, info = { iris: [0, 0], r };
    if ((o.lid || 0) < .97) {
      g.fillStyle = o.whiteCol || C.paper; g.fill(open);
      if (o.pupils !== false) {
        g.save(); g.clip(open);
        const ix = look[0] * (w * .5 - r * .95), iy = look[1] * (h * .5 - r * .62) + h * .02;
        info.iris = [ix, iy];
        g.fillStyle = o.iris || C.iris; g.beginPath(); g.arc(ix, iy, r, 0, TAU); g.fill();
        g.fillStyle = C.ink; g.beginPath(); g.arc(ix, iy, r * (.46 + .18 * (o.dilate || 0)), 0, TAU); g.fill();
        if (o.hl !== false) { g.fillStyle = C.paper; g.beginPath(); g.arc(ix + r * .36, iy - r * .40, r * .19, 0, TAU); g.fill(); }
        g.restore();
      }
      // the lower lid: a thin line
      g.strokeStyle = C.ink; g.lineWidth = lw;
      const lo = new Path2D(); lo.moveTo(A.Co[0], A.Co[1]); lo.bezierCurveTo(A.bot[0][0], A.bot[0][1], A.bot[1][0], A.bot[1][1], A.Ci[0], A.Ci[1]); g.stroke(lo);
    }
    // the upper lid: a tapered ink crescent along the lid curve, a flick of lashes at the outer corner
    const th = Math.max(lw * 1.2, h * .045);
    const up = [add(A.lidC[0], [0, -th * 1.45]), add(A.lidC[1], [0, -th * 1.45])];
    const cres = new Path2D(); cres.moveTo(A.Ci[0], A.Ci[1]);
    cres.bezierCurveTo(A.lidC[0][0], A.lidC[0][1], A.lidC[1][0], A.lidC[1][1], A.Co[0], A.Co[1]);
    cres.lineTo(A.Co[0] + w * .03, A.Co[1] - th * .55);
    cres.bezierCurveTo(up[1][0], up[1][1], up[0][0], up[0][1], A.Ci[0], A.Ci[1]); cres.closePath();
    g.fillStyle = C.ink; g.fill(cres); g.strokeStyle = C.ink; g.lineWidth = lw * .6; g.stroke(cres);
    const nl = o.lash == null ? 2 : o.lash;
    for (let i = 0; i < nl; i++) {
      const a = -.5 - i * .45, b0 = add(A.Co, [-w * (.06 + i * .07), -th * (.2 + i * .25)]);
      const L = h * (.13 - i * .02), e = add(b0, [Math.cos(a) * L, Math.sin(a) * L * 1.2]);
      g.lineWidth = lw * 1.1; g.beginPath(); g.moveTo(b0[0], b0[1]); g.quadraticCurveTo(b0[0] + L * .6, b0[1] - L * .1, e[0], e[1]); g.stroke();
    }
    if (o.crease && (o.lid || 0) < .5) {
      g.lineWidth = lw * .8; g.strokeStyle = o.creaseCol || C.ink;
      const cr = new Path2D(); const k2 = [add(A.top[0], [0, -h * .16]), add(A.top[1], [0, -h * .14])];
      cr.moveTo(A.Ci[0] + w * .14, A.Ci[1] - h * .30); cr.bezierCurveTo(k2[0][0] + w * .08, k2[0][1] + h * .05, k2[1][0] - w * .06, k2[1][1] + h * .05, A.Co[0] - w * .1, A.Co[1] - h * .30); g.stroke(cr);
    }
    g.restore();
    return info;
  }

  // ---- giantEyes: the partner's eyes as big flat shapes (the ECU, the sky eye, the office eyes)
  function giantEyes(g, x, y, s, o) {
    o = o || {}; s = s == null ? 1 : s;
    const n = o.n === 1 ? 1 : 2, gap = o.gap != null ? o.gap : 520 * s, w = 400 * s, h = 250 * s;
    const bl = o.blink === 2 || o.blink === true ? 1 : o.blink === 1 ? .55 : 0, lid = Math.max(o.lid || 0, bl);
    const q = o.squash == null ? 1 : o.squash, sx = Array.isArray(q) ? q[0] : 1 / Math.max(.2, q), sy = Array.isArray(q) ? q[1] : Math.max(.2, q);
    const look = o.look || [0, 0], lw = o.lw || LW, out = [];
    const cs = n === 2 ? [[x - gap / 2, y, -1], [x + gap / 2, y, 1]] : [[x, y, 1]];
    g.save(); g.lineCap = 'round';
    for (const [cx, cy, m] of cs) {
      if (o.streak) {   // speed lines trailing a fast move (the loom in, the withdraw)
        const d = o.streak, L = Math.hypot(d[0], d[1]) || 1, u = [d[0] / L, d[1] / L], nrm = [-u[1], u[0]];
        g.strokeStyle = o.streakCol || C.line; g.lineWidth = lw * 1.2;
        for (const k of [-.36, 0, .36]) {
          const b = add([cx, cy], mul(nrm, k * h * sy * 1.2)), a0 = add(b, mul(u, -w * .5 * sx)), a1 = add(a0, mul(u, -L * (.7 - Math.abs(k) * .5)));
          g.beginPath(); g.moveTo(a0[0], a0[1]); g.lineTo(a1[0], a1[1]); g.stroke();
        }
      }
      if (o.brows) {   // flat brows (her hair colour) for a reading as a face
        g.save(); g.translate(cx, cy); g.scale(m * sx, sy); g.fillStyle = typeof o.brows === 'string' ? o.brows : CAST.partner.s03head.brow;
        const by = -h * (.78 - .25 * Math.min(lid, .6)) - (o.browLift || 0) * h;
        const bp = new Path2D(); bp.moveTo(-w * .46, by + h * .10); bp.quadraticCurveTo(-w * .05, by - h * .16, w * .42, by - h * .02);
        bp.quadraticCurveTo(w * .47, by + h * .02, w * .40, by + h * .06); bp.quadraticCurveTo(-w * .05, by - h * .04, -w * .44, by + h * .17); bp.closePath(); g.fill(bp);
        g.restore();
      }
      g.save(); g.translate(cx, cy); g.scale(m * sx, sy);
      const r = flatEye(g, w, h, { lid, look: [look[0] * m, look[1]], dilate: o.dilate, lw: lw / ((sx + sy) / 2), iris: o.iris, skin: o.skin,
        crease: !!o.skin, lash: o.lash == null ? 3 : o.lash });
      g.restore();
      out.push({ x: cx, y: cy, w: w * sx, h: h * sy, iris: [cx + r.iris[0] * m * sx, cy + r.iris[1] * sy], r: r.r * sy });
    }
    g.restore();
    return { eyes: out };
  }

  // ================================================================== Sam's pupils as creatures
  function pupilBug(g, x, y, s, o) {
    o = o || {}; s = s == null ? 1 : s;
    const pose = o.pose || 'stand', f = o.facing < 0 ? -1 : 1, lw = (o.lw || LW);
    const dn = { hop: 4, run: 4, duck: 2, peek: 4, zip: 1, stand: 2 }[pose] || 1;
    const d = o.drawing != null ? ((o.drawing % dn) + dn) % dn : o.t != null ? Math.floor(o.t * 12 + 1e-6) % dn : 0;
    const R = 13 * s, legL = 15 * s;
    // per pose: body centre offset above the ground, squash [sx, sy], legs [[hip dx, foot dx, foot dy] x 2], hands
    let cy = -(legL + R * .9), sq = [1, 1], legs = [[-.35, -.5, 0], [.35, .5, 0]], hands = null, lean = 0;
    if (pose === 'hop') {
      // 0 crouch, 1 take-off (stretched, toes down), 2 up (legs tucked under), 3 landing (squash)
      const c1 = -(legL * .9 + R * 1.9), c2 = -(legL + R * 2.9);
      const H = [{ cy: -(legL * .55 + R * .8), sq: [1.18, .84], legs: [[-.4, -.8, 0], [.4, .8, 0]] },
        { cy: c1, sq: [.86, 1.18], legs: [[-.3, -.25, c1 + R * 1.0 + legL * .95], [.3, .3, c1 + R * 1.0 + legL * .95]] },
        { cy: c2, sq: [1, 1], legs: [[-.35, -.7, c2 + R * .8 + legL * .55], [.35, .1, c2 + R * .8 + legL * .65]] },
        { cy: -(legL * .6 + R * .82), sq: [1.14, .88], legs: [[-.4, -.7, 0], [.4, .7, 0]] }][d];
      cy = H.cy; sq = H.sq; legs = H.legs;
    } else if (pose === 'run') {
      const ph = [[[-.3, -.9, -2], [.3, .9, 0]], [[-.3, -.1, -legL * .5], [.3, .2, 0]], [[-.3, .9, 0], [.3, -.9, -2]], [[-.3, .2, 0], [.3, -.1, -legL * .5]]][d];
      legs = ph; cy = -(legL * (d % 2 ? .95 : .8) + R * .9); lean = 12;
    } else if (pose === 'duck') {
      cy = -(legL * .3 + R * .7); sq = d ? [1.2, .82] : [1.14, .86]; legs = [[-.4, -.9, 0], [.4, .9, 0]];
    } else if (pose === 'peek') {
      // (x, y) = the wall's top edge: the disc rides with its centre a little below the edge, two stub hands on the lip
      cy = [-R * .05, -R * .3, -R * .2, R * .1][d]; legs = null;   // up to the glint, a bob, about to duck
      hands = [[-1.12 + (d === 2 ? .08 : 0), 0], [1.12 - (d === 0 ? .08 : 0), 0]];   // little mitts on the lip, clear of the disc
    } else if (pose === 'zip') {
      sq = [1.9, .62]; legs = null; cy = -(legL + R * .9);
    } else if (pose === 'stand') { cy = -(legL + R * .9) + (d ? 1.5 * s : 0); }
    const cx = 0;
    g.save(); g.translate(x, y); g.scale(f, 1);
    g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = C.ink; g.lineWidth = lw;
    if (pose === 'zip') {   // the snap back: a stretched disc along dir, speed lines behind
      const a = (o.dir || 0) * f;   // dir is in screen radians; mirrored with facing
      g.save(); g.translate(cx, cy); g.rotate(f < 0 ? Math.PI - (o.dir || 0) : (o.dir || 0));
      for (const k of [-.5, 0, .5]) { g.beginPath(); g.moveTo(-R * 2.2, k * R); g.lineTo(-R * (5 - Math.abs(k) * 2), k * R); g.stroke(); }
      g.fillStyle = C.ink; g.beginPath(); g.ellipse(0, 0, R * sq[0], R * sq[1], 0, 0, TAU); g.fill();
      g.restore(); g.restore();
      return { x, y: y + cy, r: R, top: y + cy - R * sq[1], hands: null };
    }
    if (legs) for (const [hx, fx, fy] of legs) {
      const hp = [cx + hx * R * sq[0] + lean * .02 * R, cy + R * .7 * sq[1]], fp = [cx + fx * R * .6, fy];
      g.beginPath(); g.moveTo(hp[0], hp[1]); g.quadraticCurveTo((hp[0] + fp[0]) / 2 + R * .15, (hp[1] + fp[1]) / 2, fp[0], fp[1]); g.stroke();
      g.beginPath(); g.moveTo(fp[0], fp[1]); g.lineTo(fp[0] + R * .32, fp[1]); g.stroke();   // a tiny foot
    }
    g.save(); g.translate(cx, cy); g.rotate(lean * D2R);
    g.fillStyle = C.ink; g.beginPath(); g.ellipse(0, 0, R * sq[0], R * sq[1], 0, 0, TAU); g.fill();
    g.fillStyle = C.paper; g.beginPath(); g.arc(R * .34 * sq[0], -R * .36 * sq[1], R * .22, 0, TAU); g.fill();   // the glint: it is still a pupil
    g.restore();
    let hp = null;
    if (hands) {
      hp = hands.map(([hx]) => [x + f * (cx + hx * R), y]);
      g.fillStyle = C.ink;
      for (const [hx] of hands) { g.beginPath(); g.ellipse(cx + hx * R, -R * .12, R * .3, R * .2, 0, 0, TAU); g.fill();
        g.beginPath(); g.moveTo(cx + hx * R * .8, -R * .1); g.lineTo(cx + Math.sign(hx) * R * .85, cy); g.stroke(); }   // the stub arm to the disc
    }
    if (pose === 'run') { g.lineWidth = lw * .8; g.strokeStyle = C.line; for (const k of [-.3, .3]) { g.beginPath(); g.moveTo(cx - R * 1.6, cy + k * R); g.lineTo(cx - R * 2.6, cy + k * R); g.stroke(); } }
    g.restore();
    return { x, y: y + cy, r: R, top: y + cy - R * sq[1], hands: hp };
  }

  // ================================================================== head frames from a POPP info
  // page(u, v) = O + u U + v V, u and v in head heights in the head's own frame (+u = the way it faces, +v down).
  function frameProfile(info) {
    const P0 = info.head, d1 = sub(info.face, P0), d2 = sub(info.mouth, P0), det = .3 * .87 - .55 * .32;
    const U = [(.87 * d1[0] - .55 * d2[0]) / det, (.87 * d1[1] - .55 * d2[1]) / det];
    const V = [(.3 * d2[0] - .32 * d1[0]) / det, (.3 * d2[1] - .32 * d1[1]) / det];
    return { O: add(P0, mul(V, 1.05)), U, V };
  }
  // a front head is drawn rotated .6 x the head angle and shifted -.02 head; a similarity (no sq / skew on those drawings)
  function frameFront(info, facing) {
    const f = facing < 0 ? -1 : 1, d1 = sub(info.face, info.head), w = [d1[0] * f, d1[1]];
    const c = Math.hypot(w[0], w[1]) / Math.hypot(.3, .55), a = Math.atan2(w[1], w[0]) - Math.atan2(.55, .3);
    const V0 = [-c * f * Math.sin(a), c * Math.cos(a)], O = add(info.head, mul(V0, 1.05)), a2 = .6 * a;
    const U = [c * f * Math.cos(a2), c * Math.sin(a2)], V = [-c * f * Math.sin(a2), c * Math.cos(a2)];
    return { O: add(O, mul(U, -.02)), U, V };
  }
  // a head.flip profile: the profile mirrored about the neck and turned by -2 tilt, shifted fx along the new look
  function frameFlip(F, tiltDeg, fx) {
    const a = -2 * (tiltDeg || 0) * D2R, c = Math.cos(a), s = Math.sin(a);
    // local rotation in the head frame: e1 -> (c, s), e2 -> (-s, c); then mirror x
    const U0 = add(mul(F.U, c), mul(F.V, s)), V0 = add(mul(F.U, -s), mul(F.V, c));
    return { O: add(F.O, mul(U0, -(fx || 0))), U: mul(U0, -1), V: V0 };
  }
  const at = (F, u, v) => [F.O[0] + u * F.U[0] + v * F.V[0], F.O[1] + u * F.U[1] + v * F.V[1]];
  const unit = F => Math.hypot(F.U[0], F.U[1]);
  function eyeFrame(info, who, o, key) {
    o = o || {}; const k = key || (o.mod ? merge(keyOf(o.pose, o).key || {}, o.mod) : keyOf(o.pose, o).key) || {}, hd = k.head || {};
    const front = o.view === 'front' || (o.look != null ? +o.look >= .99 : (hd.front || 0) >= .99);
    if (front) return Object.assign(frameFront(info, o.facing || 1), { front: true });
    let F = frameProfile(info);
    if (hd.flip) F = frameFlip(F, hd.tilt, hd.fx);
    return Object.assign(F, { front: false, flip: !!hd.flip });
  }
  const setFrame = (g, F) => g.setTransform(F.U[0], F.U[1], F.V[0], F.V[1], F.O[0], F.O[1]);

  // ---- Sam's eyes: dot gaze and flat-eye mode
  function samEyes(g, info, ch, o, k) {
    const F = eyeFrame(info, ch, o, k), eyY = (ch.face || {}).eyeY || (F.front ? -.54 : -.56), h1 = unit(F);
    const flat = o.flat != null ? !!o.flat : !!k.flat;
    const gz = o.gaze !== undefined ? o.gaze : k.gaze;
    const pts = F.front ? [[-.15, eyY], [.15, eyY]] : [[.22, eyY]];
    const res = {};
    const lwU = (o.lw || LW) / h1;
    const M0 = g.getTransform();
    g.save();
    if (flat) {
      const pupils = o.pupils != null ? o.pupils : k.pupils != null ? k.pupils : true;
      let pp = o.pupil || k.pupil || [0, 0];
      const blink = o.blink != null ? o.blink : k.blink || 0;
      const ew = F.front ? .25 : .21, eh = F.front ? .165 : .16;
      pts.forEach((p, i) => {
        setFrame(g, F); g.translate(p[0], p[1]);
        const mir = F.front && i === 0 ? -1 : 1;   // outer corners outward
        g.scale(mir, 1);
        const pv = Array.isArray(pp) ? pp : (pp[i === 0 && F.front ? 'L' : 'R'] || [0, 0]);
        // pupil inside the white: eye units -> local (the flat eye's look is iris-based; use a small iris)
        flatSamEye(g, ew, eh, { pupils: !!pupils, look: [pv[0] * mir, pv[1]], lid: blink === 2 ? 1 : blink === 1 ? .55 : 0, lw: lwU });
      });
      g.setTransform(M0);
    } else if (gz) {
      const skin = ch.skin;
      pts.forEach(p => {
        setFrame(g, F); g.translate(p[0], p[1]);
        g.fillStyle = skin; g.beginPath(); g.arc(0, 0, .072, 0, TAU); g.fill();
        g.fillStyle = C.ink; g.beginPath(); g.arc(gz[0] * .05, gz[1] * .042, .054, 0, TAU); g.fill();
      });
      g.setTransform(M0);
    }
    g.restore();
    // info: device px; screen left / right
    const ew = F.front ? .25 : .21, eh = F.front ? .165 : .16;
    const mk = (p, hidden) => { const c = at(F, p[0], p[1]); return { x: c[0], y: c[1], r: .055 * h1, w: ew * h1, h: eh * h1, hidden: !!hidden }; };
    let eyes = pts.map(p => mk(p));
    if (!F.front) eyes.push(mk([.40, eyY], true));   // the far eye, behind the bridge of the nose (where it would pop out)
    eyes.sort((a, b) => a.x - b.x);
    res.eyeL = eyes[0]; res.eyeR = eyes[eyes.length - 1];
    res.eyes = eyes; res.frame = F;
    return res;
  }
  // Sam's white: a smaller almond with a dot pupil (no iris), so it is still his eye
  function flatSamEye(g, w, h, o) {
    const A = almondPts(w, h, o.lid);
    const p = new Path2D(); p.moveTo(A.Ci[0], A.Ci[1]); p.bezierCurveTo(A.lidC[0][0], A.lidC[0][1], A.lidC[1][0], A.lidC[1][1], A.Co[0], A.Co[1]);
    p.bezierCurveTo(A.bot[0][0], A.bot[0][1], A.bot[1][0], A.bot[1][1], A.Ci[0], A.Ci[1]); p.closePath();
    g.lineJoin = 'round'; g.lineCap = 'round';
    // cover the rig's dot and lid marks with skin first? the white is larger than every rig eye mark, so no
    g.fillStyle = C.paper; g.fill(p);
    const r = .055;
    if (o.pupils && (o.lid || 0) < .9) {
      g.save(); g.clip(p);
      const lk = o.look || [0, 0];
      g.fillStyle = C.ink; g.beginPath(); g.arc(lk[0] * (w * .5 - r * 1.05), lk[1] * (h * .5 - r * .8) + h * .03, r, 0, TAU); g.fill();
      g.restore();
    }
    g.strokeStyle = C.ink; g.lineWidth = o.lw; g.stroke(p);
    g.lineWidth = o.lw * 1.5;
    const lt = new Path2D(); lt.moveTo(A.Ci[0], A.Ci[1]); lt.bezierCurveTo(A.lidC[0][0], A.lidC[0][1], A.lidC[1][0], A.lidC[1][1], A.Co[0], A.Co[1]); g.stroke(lt);
  }

  // ================================================================== the partner's three-quarter head
  // In head heights, origin = the head base (top of the neck), +x = the way she faces, +y down. hx: turn (0 front ..
  // 1 profile; default .42), look, lid, blink, brow, mouth. Returns local points.
  function drawHead3q(g, ch, F, hx, lwPx) {
    const H = ch.s03head || {}, sk = ch.skin, h1 = unit(F), lw = lwPx / h1;
    const th = clamp(hx.turn != null ? hx.turn : H.turn != null ? H.turn : .42, 0, .9) * 80 * D2R;
    const sn = Math.sin(th), cs = Math.cos(th);
    const cx = 0, cyC = -.55, rx = .40, ry = .50;
    const lon = (phi, r) => r * Math.sin(th + phi), vis = phi => Math.cos(th + phi);
    const M0 = g.getTransform();
    setFrame(g, F);
    g.lineJoin = 'round'; g.lineCap = 'round';
    const fill = (p, c) => { g.fillStyle = c; g.fill(p); };
    const P = pts => { const p = new Path2D(); const n = pts.length; p.moveTo(pts[0][0], pts[0][1]);
      for (let i = 0; i < n; i++) { const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n], k = 1 / 6;
        p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]); }
      p.closePath(); return p; };
    // ---- hair behind: a soft mass to the shoulders, fuller on the back side
    const bx = -.16 * sn;
    fill(P([[bx - .50, -.86], [bx - .62, -.42], [bx - .62, .10], [bx - .56, .46], [bx - .30, .58], [bx + .02, .50], [.30 * cs + bx * .2, .44], [.46, .06], [.46, -.6], [.2, -1.02], [-.2, -1.06]]), H.hair || C.ink);
    // ---- the face: cranium + jaw (fills merge; no outline, as the rig's heads)
    const chinX = .26 * sn, jawB = -.34 + -.06 * sn, jawF = .32 + .06 * sn;
    const face = P([[-rx, -.62], [-.36, -.94], [0, -1.06], [.34, -.96], [rx + .02 * sn, -.62], [jawF, -.30], [chinX + .14, -.05], [chinX, .02], [chinX - .16, -.04], [jawB, -.26]]);
    fill(face, sk);
    // nose: a wedge toward +x at longitude 0, past the cheek line when turned
    const nX = lon(0, .42), nTip = [nX + .07 * sn + .01, -.36];
    const nose = P([[nX - .02, -.56], [nTip[0] + .02, nTip[1] - .02], [nTip[0] - .02, nTip[1] + .03], [nX - .07, -.32]]);
    fill(nose, sk);
    g.strokeStyle = C.ink; g.lineWidth = lw;
    { const p = new Path2D(); p.moveTo(nTip[0] + .01, nTip[1] + .01); p.quadraticCurveTo(nX - .02, -.30, nX - .08, -.33); g.stroke(p); }
    // ---- eyes: longitudes -/+ 30 deg, flat almonds foreshortened by cos
    const eyY = -.53, out = { eyes: [] };
    const blinkLid = hx.blink === 2 ? 1 : hx.blink === 1 ? .55 : 0, lid = Math.max(hx.lid || 0, blinkLid);
    for (const phi of [-.52, .52]) {
      const v = vis(phi); if (v < .12) continue;
      const ex = lon(phi, .39), ew = .19 * (.35 + .65 * v), eh = .118;
      g.save(); g.translate(ex, eyY); g.scale(phi < 0 ? -1 : 1, 1);
      const lk = hx.look || [.6, 0];
      const r = flatEye(g, ew, eh, { lid, look: [lk[0] * (phi < 0 ? -1 : 1), lk[1]], lw: lw * .9, iris: H.iris, lash: 1, hl: true });
      g.restore();
      out.eyes.push({ u: ex, v: eyY, w: ew, h: eh, r: r.r });
      // brow
      const bl = (hx.brow || 0), by = eyY - .14 - bl;
      g.fillStyle = H.brow || C.ink;
      const b0 = ex - ew * .55 * (phi < 0 ? -1 : 1) * -1, b1 = ex + ew * .55 * (phi < 0 ? -1 : 1) * -1;
      const bp = new Path2D(); const xa = Math.min(b0, b1), xb = Math.max(b0, b1);
      bp.moveTo(xa, by + .02); bp.quadraticCurveTo((xa + xb) / 2, by - .035, xb, by + .005); bp.quadraticCurveTo((xa + xb) / 2, by - .005, xa, by + .035); bp.closePath(); g.fill(bp);
    }
    // ---- mouth at longitude 0 (a touch toward the near side)
    const mX = lon(-.06, .38), mY = -.20, mw = .085 * (.5 + .5 * cs);
    g.strokeStyle = C.ink; g.lineWidth = lw;
    const m = hx.mouth || 'soft';
    if (m === 'o') { g.fillStyle = '#5b1020'; g.beginPath(); g.ellipse(mX, mY, .03, .04, 0, 0, TAU); g.fill(); g.stroke(); }
    else {
      const curveY = m === 'smile' ? .035 : m === 'flat' ? 0 : .014;
      const p = new Path2D(); p.moveTo(mX - mw, mY - curveY * .3); p.quadraticCurveTo(mX, mY + curveY * 1.4, mX + mw * 1.05, mY - curveY * .5); g.stroke(p);
      if (H.lip && m !== 'flat') { g.lineWidth = lw * .8; g.strokeStyle = H.lip; const q = new Path2D(); q.moveTo(mX - mw * .5, mY + .035); q.quadraticCurveTo(mX, mY + .05, mX + mw * .5, mY + .033); g.stroke(q); }
    }
    // ---- hair on top: a cap with a soft side part (the part toward the back side), side locks framing the face
    const part = lon(-.7, .40);
    fill(P([[-.52 + bx * .5, -.50], [-.50, -.86], [-.24, -1.10], [part, -1.12], [.30, -1.06], [.46, -.88], [.48, -.62], [.42, -.70], [.24, -.86], [part + .06, -.88], [-.06, -.78], [-.30, -.64], [-.40, -.30], [-.48, -.10]]), H.hair || C.ink);
    // the near-side lock in front of the ear, falling past the jaw
    fill(P([[-.42 + .05 * sn, -.70], [-.30 + .05 * sn, -.56], [-.28 + .06 * sn, -.10], [-.36 + .06 * sn, .14], [-.48 + .04 * sn, .02], [-.50, -.40]]), H.hair || C.ink);
    // the far-side lock at the cheek edge (only while the far cheek shows)
    if (sn < .8) fill(P([[.44 + .02 * sn, -.80], [.48 + .02 * sn, -.40], [.44 + .02 * sn, -.06], [.36 + .04 * sn, .04], [.38 + .04 * sn, -.40], [.36, -.72]]), H.hair || C.ink);
    if (H.hairHi) { g.strokeStyle = H.hairHi; g.lineWidth = lw * 1.1; const hp = new Path2D(); hp.moveTo(-.30, -1.0); hp.quadraticCurveTo(-.08, -1.08, part - .02, -1.06); g.stroke(hp); }
    g.setTransform(M0);
    out.mouth = [mX, mY]; out.face = [lon(0, .3), -.5];
    return out;
  }

  // ================================================================== the default held card
  function card(g, x, y, s, o) {
    o = o || {}; s = s == null ? 1 : s;
    const w = (o.w || 110) * s, h = (o.h || 78) * s;
    g.save(); g.translate(x, y); g.rotate(o.rot || 0);
    g.lineJoin = 'round'; g.fillStyle = o.color || C.paper; g.strokeStyle = C.ink; g.lineWidth = (o.lw || LW);
    g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.fill(); g.stroke();
    if (o.text) { g.fillStyle = C.ink; g.font = `900 ${Math.round(h * .34)}px Lato, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.text, 0, h * .02); }
    else { g.lineWidth = (o.lw || LW) * .8; for (const k of (o.lines || [-.18, .12])) { g.beginPath(); g.moveTo(-w * .3, k * h); g.lineTo(w * (k < 0 ? .3 : .12), k * h); g.stroke(); } }
    g.restore();
    return { x, y, w, h };
  }
  // a held card: upright (face cheated to camera), held by its bottom edge in the fist; arg.card for the page's prop
  function holdCard(draw, size, flat) {
    return (g, a) => {
      const s = a.H / 70, w = size[0] * s, h = size[1] * s * (flat ? .35 : 1);
      const c = [a.fist[0], a.fist[1] - h * .5 + a.H * .12];
      const cd = { x: c[0], y: c[1], rot: 0, s, w, h };
      if (draw) { draw(g, Object.assign({}, a, { card: cd })); } else card(g, c[0], c[1], s * (size[0] / 110), { w: 110, h: 78 * size[1] / size[0] * (flat ? .35 : 1) });
      return c;
    };
  }
  const CARD_SIZE = { examiner: [150, 106], clerk: [96, 64] };

  // a point in the call's coordinates -> POPP table space for this call (the inverse of POPP's tbl(): x = arm lengths x
  // depth from the near edge, y = arm lengths below the top), with POPP's own defaults for the edge (table.dx, back) and
  // depth. Needs table {top} (or {h} with y) and x or a seat {x}; else null.
  function tableSpace(ch, o, scale, facing, q) {
    const tb = o.table, st = o.seat;
    if (!isObj(tb) || !ch.arm || !ch.leg) return null;
    const top = tb.top != null ? tb.top : tb.h != null && o.y != null ? o.y - tb.h : null;
    const ox = o.x != null ? o.x : isObj(st) && st.x != null ? st.x + .06 * ch.leg * scale * facing : null;
    if (top == null || ox == null) return null;
    const tX = tb.dx != null ? tb.dx / scale : tb.back != null ? ch.leg * .04 : ch.leg * .3;
    const kD = tb.depth != null ? tb.depth : o.depth != null ? o.depth : tb.back != null ? .5 : 1;
    const A = ch.arm * (q && q.st ? 1 + q.st : 1);
    const f = p => [((p[0] - ox) * facing / scale - tX) / (A * kD), (p[1] - top) / (A * scale)];
    f.unit = A * kD; f.edge = [ox + facing * scale * tX, top];
    return f;
  }

  // ================================================================== the wrapper
  function figure(g, who, o) {
    o = Object.assign({}, o || {});
    const ch = castOf(who); if (!ch) throw new Error('short03: unknown character ' + who);
    const pose = o.pose || 'stand';
    const K = keyOf(pose, o), k = o.mod ? merge(K.key || {}, o.mod) : (K.key || {});
    const scale = o.scale == null ? 1 : o.scale, facing = (o.facing || 1) < 0 ? -1 : 1;
    if (o.lw == null) o.lw = ch.lw || LW;
    // waist anchor: x, y = the pelvis of the pose's drawing 0
    if (o.anchor === 'waist' && K.def) {
      const r0 = (K.def.keys[0].root) || [0, -.97];
      const m = waistMark(ch, [o.x || 0, o.y || 0], r0, scale, facing); o.x = m[0]; o.y = m[1];
    }
    // tagged aims -> POPP's aimF / aimB (page px), with in-between tags [a, b, t] and a key's td offset (page px).
    // Page tags (grab, place, show, stack, pile) default to Sets' anchors; others only when opts.aims names them.
    { const A = Object.assign({}, PAGE_AIMS, o.aims || {});
      const P2 = v => v == null ? null : Array.isArray(v) ? v : [v.x, v.y];
      for (const sd of ['F', 'B']) {
        const q = k['a' + sd]; if (!q || !q.tag || q.at !== 'aim' || o['aim' + sd]) continue;
        const tg = q.tag; let p = null;
        if (Array.isArray(tg)) { const a = P2(A[tg[0]]), b = P2(A[tg[1]]); if (a && b) p = lerp2(a, b, tg[2]); }
        else p = P2(A[tg]);
        if (p) o['aim' + sd] = q.td ? add(p, q.td) : p;
      } }
    // opts.aimF / aimB move a table-space (tb) hand too. With a seat and a table top the aim goes into table space (the
    // wrist .6 hand behind it, so info.handX lands on it, the elbow on the top behind by FORE); else POPP's aim does it.
    for (const sd of ['F', 'B']) {
      const q = k['a' + sd], a0 = o['aim' + sd];
      if (!a0 || !q || !q.tb || q.at === 'aim') continue;
      const T = tableSpace(ch, o, scale, facing, q);
      let m = { at: 'aim', tb: null, tk: null, fl: 0, ao: [-.6, 0], hi: 'aim' };
      if (T) { const v = T(Array.isArray(a0) ? a0 : [a0.x, a0.y]), x = v[0] - .6 * ch.hand / T.unit; m = { tb: [x, v[1]], tk: [x - FORE(x), v[1]], fl: 0 }; }
      o.mod = merge(o.mod || {}, { ['a' + sd]: m });
    }
    // held cards: keys mark card (F) / cardB (B); the page's holdF / holdB functions draw them, else the default card
    const cs = ch === CAST.examiner ? CARD_SIZE.examiner : CARD_SIZE.clerk;
    if (k.card && typeof o.holdF !== 'string') o.holdF = holdCard(typeof o.holdF === 'function' ? o.holdF : null, cs, !!k.cardFlat);
    else if (!k.card && typeof o.holdF === 'function') o.holdF = null;
    if (k.cardB && typeof o.holdB !== 'string') o.holdB = holdCard(typeof o.holdB === 'function' ? o.holdB : null, cs, false);
    else if (!k.cardB && typeof o.holdB === 'function') o.holdB = null;
    // a key's blink (or opts.blink) for the rig's own heads: POPP blinks when (frame + seed x 7) % 43 == 0
    const blink = o.blink != null ? o.blink : k.blink;
    if (blink && !ch.s03head && !o.flat && !k.flat) { o.t = o.t != null ? o.t : 0; o.offset = (((43 - (Math.floor(o.t * 12 + 1e-6) + ch.seed * 7) % 43) % 43) + 43) % 43; if (o.drawing == null) o.drawing = K.i; }
    else if (o.t != null && o.drawing == null) { o.drawing = K.i; }   // our timing (loopFrom), POPP draws that drawing
    let info;
    if (ch.s03head) {
      // her own head: the rig draws the body with its head invisible, then the head, then the arms in front
      const hide = { absent: ['head', 'hair', 'face', 'mouth', 'hat'], absentColor: 'rgba(0,0,0,0)', look: 0 };
      const want = o.layer || 'all';
      const call = layer => POPP.figure(g, ch, Object.assign({}, o, hide, { layer }));
      if (!['all', 'back', 'body', 'front', 'arms'].includes(want)) return Object.assign(call(want), { pose, release: false });   // e.g. 'table': no head
      if (want === 'all' || want === 'back') info = call('back');
      if (want === 'all' || want === 'body' || want === 'front') info = call('body');
      if (want !== 'back' && want !== 'arms') {
        const F = frameProfile(info);
        const hx = Object.assign({}, k.hx || {}, o.hx || {});
        if (o.blink != null) hx.blink = o.blink;
        else if (hx.blink == null && o.t != null && o.autoBlink !== false) {
          // the seeded blink (POPP's rhythm: every 43 drawings, phase from the seed): half, shut, half on 2s
          const ph = (((Math.floor(o.t * 12 + 1e-6) + (o.offset || 0) + ch.seed * 7) % 43) + 43) % 43;
          if (ph < 3) hx.blink = ph === 1 ? 2 : 1;
        }
        const hd = drawHead3q(g, ch, F, hx, o.lw);
        info.face = at(F, hd.face[0], hd.face[1]); info.mouth = at(F, hd.mouth[0], hd.mouth[1]);
        const eyes = hd.eyes.map(e => { const c = at(F, e.u, e.v), h1 = unit(F); return { x: c[0], y: c[1], r: e.r * h1, w: e.w * h1, h: e.h * h1, hidden: false }; }).sort((a, b) => a.x - b.x);
        info.eyeL = eyes[0]; info.eyeR = eyes[eyes.length - 1]; info.eyes = eyes;
      }
      if (want === 'all' || want === 'arms' || want === 'front') { const a = call('arms'); if (!info) info = a; info.handF = a.handF; info.handB = a.handB; if (a.propF) info.propF = a.propF; if (a.propB) info.propB = a.propB; }
    } else {
      info = POPP.figure(g, ch, o);
      if (ch === POPP.cast.sam || ch.id === 'sam') {
        const hv = o.look != null ? (o.look === 'smear' ? .5 : +o.look) : ((k.head || {}).front || 0);
        if (hv < .02 || hv > .98) {
          const e = samEyes(g, info, ch, Object.assign({}, o, { pose, facing }), k);
          info.eyeL = e.eyeL; info.eyeR = e.eyeR; info.eyes = e.eyes;
        }
      }
    }
    info.pose = pose; info.release = REL[pose] != null && info.drawing === REL[pose];
    return info;
  }

  // ================================================================== hooks for the director's page
  // figure() with each role's defaults. Info points come back in the CALL's coordinates (the user space of g's transform
  // at the call, as the page's own fig() returns them); info.device keeps POPP's device px.
  function userInfo(g, info) {
    const inv = g.getTransform().inverse(), sc = Math.sqrt(Math.abs(inv.a * inv.d - inv.b * inv.c));
    const cv = (x, y) => { const q = inv.transformPoint(new DOMPoint(x, y)); return [q.x, q.y]; };
    const conv = v => {
      if (Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' && typeof v[1] === 'number') return cv(v[0], v[1]);
      if (v && typeof v === 'object' && !Array.isArray(v) && typeof v.x === 'number' && typeof v.y === 'number') {
        const q = cv(v.x, v.y), r = Object.assign({}, v, { x: q[0], y: q[1] });
        for (const f of ['r', 'w', 'h']) if (typeof v[f] === 'number') r[f] = v[f] * sc;
        return r;
      }
      return v;
    };
    const out = { device: info };
    for (const kk in info) out[kk] = kk === 'eyes' && Array.isArray(info.eyes) ? info.eyes.map(conv) : kk === 'frame' ? info.frame : conv(info[kk]);
    return out;
  }
  const hook = (who, defPose, fix, facing) => (g, o) => {
    o = Object.assign({}, o || {});
    if (o.facing == null && facing) o.facing = facing;
    const posed = !!o.pose; if (!posed) o.pose = defPose;
    if (fix) fix(o, posed);
    return userInfo(g, figure(g, typeof who === 'function' ? who(o) : who, o));
  };
  // the partner: expr maps onto her own head (sleepy = a shut blink, smile / happy / calm = the soft smile, o = 'o');
  // recog n >= 0 (no pose given) = s03_partner_recognise's drawing n
  const partnerHook = hook('partner', 's03_partner_listen', (o, posed) => {
    const hx = Object.assign({}, o.hx || {});
    if (!posed && o.recog != null && o.recog >= 0) { o.pose = 's03_partner_recognise'; o.drawing = Math.min(3, o.recog | 0); }
    if (o.expr === 'sleepy') hx.blink = 2;
    else if (o.expr === 'smile' || o.expr === 'happy' || o.expr === 'calm') hx.mouth = 'smile';
    else if (o.expr === 'o') hx.mouth = 'o';
    o.hx = hx; delete o.expr;
  }, -1);
  const seatDefault = (seat, table, scale) => o => { if (o.seat == null && o.x == null && o.y == null) { o.seat = { x: seat[0], y: seat[1] }; if (o.table == null) o.table = { top: table }; if (o.scale == null) o.scale = scale; } };
  const samSeatHook = hook('sam', 's03_sam_sit_look', seatDefault(STG.samTable.seat, STG.samTable.table, STG.samTable.scale), 1);
  const examinerHook = hook('examiner', 's03_exam_hold', seatDefault(STG.examiner.seat, STG.examiner.table, STG.examiner.scale), -1);
  const workerHook = hook(o => o.who || CLERKS[((o.n || 0) % 4 + 4) % 4], 's03_clerk_sort', o => { if (o.scale == null) o.scale = STG.clerk.scale; });
  // Sam's flat eyes over a Sam already drawn (info from samConv / figure); o: pupil, pupils, blink, pose, drawing, mod
  function samFlatEye(g, info, o) {
    o = Object.assign({ pose: 's03_sam_pupils' }, o || {});
    const d = info.device || info, k = Object.assign({}, keyOf(o.pose, o).key || {}, o.mod || {}, { flat: 1 });
    const e = samEyes(g, d, POPP.cast.sam, Object.assign({}, o, { flat: true }), k);
    return userInfo(g, { eyeL: e.eyeL, eyeR: e.eyeR, eyes: e.eyes });
  }

  POPP.short03 = {
    figure, giantEyes, pupilBug, card, eyeFrame, drawingAt,
    partner: partnerHook, samConv: hook('sam', 's03_sam_listen', null, 1), samSeat: samSeatHook, examiner: examinerHook, worker: workerHook,
    samFlatEye, userInfo,
    flatEye,                        // (g, w, h, o): the eye itself, at the origin of g's transform
    cast: CAST, clerks: CLERKS.slice(), poses: names.slice(), staging: copy(STG), colors: Object.assign({}, C),
    release: pose => REL[pose] == null ? null : REL[pose],
    loopFrom: pose => LOOPF[pose] == null ? null : LOOPF[pose],
    version: 'final 2026-12-06'
  };
})(typeof window !== 'undefined' ? window : this);
