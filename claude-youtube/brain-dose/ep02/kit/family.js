/*!
 * kit/family.js: Episode 02's people who are not Nora. Owner: Cast, Family. Sheets: kit/sheets/family/01..08 (+ proof.json).
 * Load after pop_world.js, pop_people.js, ep02_kit.js (and after kit/nora.js when it is there: see "The look").
 * Additive: 4 cast ids, 12 poses (all e2_*), 11 hooks on POPP.ep02; nothing in the shared kits is replaced.
 *
 * READ FIRST
 *   C = POPP.ep02. Figures: C.figure(g, id, opts). Hooks: C.<name>(g, opts).
 *   scale     every figure here takes the SAME scale as Nora: the mark's `s` (SCALE.adult .93 x the set's scale). The
 *             children are built small: do NOT multiply by SCALE.ellie6 / SCALE.boy. Heights at scale .93: Ellie 544 px
 *             (Nora at 28: 550), Ellie at six 330, the boy 440, the class 413 to 464.
 *   time      opts.t (seconds) or opts.drawing (an index). Drawings are on 2s (12 a second); "x 5" below = each
 *             drawing held 5 of those (10 frames). One-shots hold their last drawing. No t and no drawing = drawing 0.
 *   points    every point or rect RETURNED here is in the coordinates of the call (page px when you draw on the page):
 *             [x, y] for points, {x, y, w, h} (top-left) for rects. The rig's info (head = top of the head, face, mouth,
 *             chest, hip, handB, handF, footB, footF, drawing, drawings) comes back the same way. B and F are the rig's
 *             two arms and legs: Ellie's B hand holds the baby, her F hand the phone; in the bunk, B is the leg and the
 *             arm that go up.
 *   facing    1 = looks right (default), -1 = mirrored. Nobody here speaks: there are no talking mouths.
 *   colours   TOK only, plus the shared rig's own skin and hair tones. No `rec`, no ochre. A colour option takes a
 *             token's name or value (POPW.ep02.col); skin, babySkin, fingerSkin and hair take a token or a shared skin /
 *             hair tone (POPW.ep02.tone); anything else throws.
 *
 * CAST (C.figure(g, id, {x, y, scale, facing, pose, t | drawing, offset, expr, mod, lw}); (x, y) = between the feet, on the floor)
 *   'ellie'   Ellie, grown (rows 4, 32-34): burnt cardigan over a cream nightdress, slippers, hair in a loose knot; the
 *             baby on her near shoulder, the phone in her far hand. Default pose e2_ellie_sway. One call draws all of her
 *             (no layer passes), in profile only (with opts.look / view the rig draws her alone, without the baby).
 *             Needs from the set: a floor; nothing in front of her above the knee.
 *               baby      'awake' (default) | 'cry' | 'settle' | 'asleep' | false (no baby: the near arm hangs)
 *               babyT, babyDrawing   the baby's own clock (default: t) or drawing (cry 0-2, settle 0-3)
 *               tap       seconds since her thumb's two taps began (C.twoTaps; contacts at .25 s and .50 s); tapGap (s)
 *               phone     false = no phone (the far arm hangs); tired: false = no line under her eye; mark = colour of
 *                         the baby's cry marks (default TOK.line)
 *             -> the rig's info + baby [x, y] (the centre of the baby's head), babyR, babyDrawing, phone [x, y] (the
 *                screen's centre, while she holds it), tap (C.twoTaps' result when opts.tap is given).
 *   'baby'    the baby alone: {x, y (the CENTRE of its head), scale, state 'awake' | 'cry' | 'settle' | 'asleep', t |
 *             drawing, rot (deg; 0 = the bundle hangs down), facing, mark} -> {head, r, drawing, drawings}. Cream swaddle.
 *             cry: 3 drawings, loop on 2s. settle: 4 drawings x 5, one-shot (whimper, eyes half, closing, asleep).
 *   'ellie6'  Ellie at about six, standing (the line-up only; default pose e2_kid_stand): burnt pyjamas, bare feet, a
 *             sprout of a ponytail (no fringe: the fringe is Nora's). In the bunk she is drawn by C.ellieBunk.
 *   'boy'     the boy in the second row, standing (default e2_kid_stand): the class's slate uniform, cream buttons,
 *             shorts, a side parting. At his desk use C.classKid(g, 'boy', ...).
 *
 * POSES (pass as opts.pose; drawings x hold)
 *   e2_ellie_sway    loop, 8 x 5 (3.33 s): the slow sway, weight from the back foot to the front and back. 'ellie'.
 *   e2_ellie_steady  one-shot, 7 drawings held 2 2 2 1 1 2 6 (1.33 s): 0 as the sway, 1 the phone comes down, 2 into the
 *                    cardigan pocket, 3 the free hand comes up, 4 arrives, 5 on the baby's head, 6 settled, her head
 *                    bowed to the baby (row 34). 'ellie'.
 *   e2_ellie_hold    loop, 8 x 5: after the steady (drawing 0 = steady 6): the hand stays on the head, a smaller sway.
 *   e2_kid_stand     loop, 2 x 10: a child standing. 'ellie6', 'boy', C.classKid(.., {stand: true}).
 *   e2_kid_sit       loop, 2 x 12: a child at a desk (C.classKid lays each child's own hands and head over it).
 *   e2_kid_laugh     loop, 4 x 2: the class laughing (C.classKid(.., {laugh: 1})).
 *   e2_boy_laugh     one-shot, 7 drawings held 3 2 2 2 2 4 6 (1.75 s): 0 looking at the front, 1 it catches him, 2-4
 *                    ha, ha, 5 a hand over his mouth, 6 quiet again (C.classKid(g, 'boy', {laugh: 1, t})).
 *   e2_bunk_rest     loop, 2 x 8;  e2_bunk_knock  one-shot, 6 x 2 (rest, lift, CONTACT, lift, CONTACT, rest);
 *   e2_bunk_reach    loop, 2 x 10; e2_bunk_slip   one-shot, 6 drawings held 3 3 2 1 2 6 (1.42 s); e2_bunk_asleep
 *                    loop, 2 x 14. All five only through C.ellieBunk (pose 'rest' | 'knock' | 'reach' | 'slip' | 'asleep').
 *
 * HOOKS
 *   C.classKid(g, i, opts)   one child of the class, seated at a desk. i = 0-15 (sixteen children, each their own; they
 *       wrap) or 'boy'. (x, y) = the SEAT POINT on the floor (under the hips).
 *         look     0 = away (each child's own: down at the desk, back to a friend, up at the window) .. 1 = at the front
 *                  (default 1; .34 to .67 = halfway): rows 1 and 7, "heads turn to the front"
 *         laugh    1 = laughing: the class loops e2_kid_laugh, each on their own count; the boy plays e2_boy_laugh once
 *                  from t = 0
 *         front    true = the face turned to the camera;  stand: true = standing, (x, y) at the feet
 *         desk     true = this file's plain chair and desk | function(g, {x, y, scale, facing, seat, top, dx}) = yours,
 *                  called between the body and the arms | a desk anchor of kit/sets.js (.seat {x, y, floor, facing},
 *                  .topNear, .fs): x, y, scale, facing, seat and table are taken from it and no furniture is drawn
 *         part     'body' (the body and the arm behind it: then draw the desk's front) | 'arms' (the arm in front,
 *                  over the lid)
 *         scale, facing, t | drawing, offset, pose, mod, expr, lw, seat, table: as the rig takes them
 *       Needs from the set, x scale: the seat's top 118 above the floor, the desk's top 198 above the floor, the desk's
 *       near edge 44 ahead of the seat point (C.familyLook().seat = {h: 118, desk: 198, dx: 44, deskW: 150}).
 *       -> the rig's info (with part: that pass's).
 *   C.classSitter(opts)      -> the function kit/sets.js's classroom takes as `sitter`: it seats a child at every desk
 *       (the boy at the desk marked `boy`), the body before the desk's front and the arms after it. opts = classKid's
 *       (look, laugh, t ...) + each(desk, id) -> more options for that child, or false for an empty desk.
 *         K.classroom(g, {..., sitter: C.classSitter({look: 1, each: (d, id) => id === 'boy' ? {laugh: 1, t} : null})})
 *   C.ellieBunk(g, opts)     Ellie at six on her back in the bottom bunk, side-on (rows 31-32, 34).
 *         x | headX  her hip's page x, or headX = the centre of her head;  y = the mattress line she lies on
 *         facing   1 = her head at the left (default)
 *         slatY    the underside of the slats above her (default y - 170 x scale)
 *         heelX    where along the bed her heel lands (default: a little headward of her hip, the knee over her middle)
 *         slatX    the page x of the slat her hand holds (default: over her shoulder)
 *         room     kit/sets.js's bunkRoom anchors: gives y, headX, scale, slatY, heelX and slatX at once
 *         pose     'rest' (one foot up, the sole flat on the slats) | 'knock' | 'reach' (a hand on a slat) | 'slip' (the
 *                  hand slides off, the arm falls, asleep) | 'asleep';  t | drawing
 *         knock    seconds since the two knocks began: plays the knock on C.twoTaps' timing (contacts ON .25 s and
 *                  .25 + knockGap, default gap .25 s: the same rhythm as Ellie's thumb, opts.tap)
 *         bed      true = a plain stand-in bunk;  scale, expr, mod, lw
 *       Needs from the set, x scale: a mattress line; the slats' underside 120 to 196 above it (170 is a comfortable
 *       knee; kit/sets.js has 172); she is 355 long, her head's centre 148 headward of her hip; at that height her
 *       hand reaches a slat from 65 headward to 100 footward of her shoulder, which is 114 headward of her hip
 *       (measured in kit/sets.js's bunk room at scale .93: slatX 672 to 827; its `hand` slat at 809 is in reach).
 *       -> the rig's info + heel [x, y] (while the foot is up; ON the slat line at a contact), sole, contact (the sole
 *          is on the slat in this drawing), hit (true on the first frame of each contact, with opts.knock: the sound),
 *          reach (false = the slats are beyond her leg), slatHand [x, y] (where the hand holds, while it does), slatY,
 *          mattressY, knock (C.twoTaps' result).
 *   C.gapSmile(g, {x, y, w, open, gap, face, skin, lw})   the boy's smile, close (rows 1, 7). The mouth is w wide,
 *       centred on x, its corners at y - .08 w. open 0 (shut) .. 1 (a laugh); gap = the space between his two front
 *       teeth, in tooth widths (default .24); face: true = the lower face around it (default: the mouth alone).
 *       gapTo {x, y, w, h} (page px, e.g. the bedroom's slat gap at cams.gap): sizes and places the smile so the
 *       returned gap rect IS that rect (w, gap, x and y are then worked out; open as given).
 *       -> {gap {x, y, w, h} (the dark space between the front teeth), mouth {x, y, w, h}, teeth (their height)}.
 *   C.crowd(g, {kind, x, y, w, h, ...})   flat, small people drawn into the rect you give (no kind = the choir).
 *       kind 'choir' (row 23: the photograph): rows [6, 7, 6] (front row first), gap [1, 3] (row, place: the empty
 *         place in the second row, both counted from 0; false = nobody missing), t (the mouths sing, each on their
 *         own count), sing: false, sway: false, lw
 *         -> {people [{x, y, h, head, r}], gap {x, y, w, h} (the empty place), spot {x, y, h} (the feet and the
 *            height of whoever is missing)}.
 *       kind 'family' (rows 24-25: five or six round a cake, singing, clapping): variant 0 | 1 | 2 (three birthdays:
 *         the people change places, Ellie grows), t, sing: false, sway: false, arms: false, ellie: false, floor (the
 *         page y of their feet; default y + h), tableY (default: .34 of the way up from the floor to y: y + .66 h),
 *         table: true (a stand-in table), cake: true (a stand-in) | function(g, {x, y, w, candles}) (kit/research.js's
 *         K.cake), candles, lw. The table is the set's: draw the crowd, then the set's front().
 *         -> {people, table {x, y, w, h}, cakeAt [x, y] (the middle of the table line), cakeW, floor, adult (an
 *            adult's height, px), spot {x, y, h} (a free place behind the table, by or behind the cake)}.
 *         K.familyKitchen: C.crowd(g, Object.assign({kind: 'family', variant}, anchors.group)).
 *   Hands, large (from the back, fingers up; s = the hand's width across the knuckles, px; skin defaults to the sisters'):
 *   C.babyHand(g, {x, y, s, curl | drawing, finger, sleeve, rot (degrees), flip, arm, skin, lw})   the baby's fingers curling
 *       over a grown finger (row 33). (x, y) = where its middle finger goes over the upper edge of the finger it
 *       holds. curl 0 (open) .. 1 (closed); drawing 0-4. finger: true = a stand-in finger | function(g, rect).
 *       -> {curl, edge, knuckles [x, y]}.
 *   C.slatHand(g, {x, y, s, slip | drawing, slat, age 'six' | 'baby' | 'grown', sleeve, rot (degrees), flip, arm, skin, lw})   Ellie's hand at six on a
 *       slat (rows 33-34). (x, y) = where her middle finger goes over the slat's upper edge. slip 0 (hooked over it) ..
 *       .6 (the fingers have come back over the edge) .. 1 (gone, falling); drawing 0-7. slat: true = a stand-in |
 *       function(g, rect). THE MATCH CUT: babyHand and slatHand given the same x, y, s put the knuckles in the same
 *       place at the same width (babyHand curl 1 = slatHand slip 0). arm = the forearm's length in hand widths: in a
 *       set at cams.hand give it enough to reach the frame's bottom, and slat: false to let the set's own slat show.
 *       -> {slip, edge, knuckles, off, gone}.
 *   C.headHand(g, {x, y, s, p | drawing, head, sleeve, rot (degrees), flip, arm, skin, babySkin, lw})   the same hand, grown, on
 *       the baby's head (row 34). (x, y) = the centre of the baby's head seen from behind (its radius .82 s). p 0
 *       (arriving) .. 1 (resting); drawing 0-3. head: false = the hand alone. -> {p, head, r, knuckles}.
 *   C.cameraHand(g, {x, y, s, from, camera, sleeve, arm, skin, lw})   a hand reaching in with a camera (row 25).
 *       (x, y) = the camera's centre; from 'right' (default) | 'left' = the side the arm comes in from (the lens looks
 *       the other way); camera: ANY held prop, function(g, {x, y (centre), w, h, dir}, {lw}) drawn between the palm
 *       and the fingers: kit/research.js's K.camera, or e.g. the invitation held out (row 24a):
 *       camera: (g, r) => K.invitation(g, r.x, r.y, r.w / 280); a plain camera without it. sleeve = a token name
 *       (default nightDeep: nobody in the family wears it on top, so the arm is nobody's in the group) | null;
 *       arm = its length past the camera, in hand widths (default 3).
 *       -> {camera {x, y, w, h}, lens [x, y], dir, button [x, y]}: lens and button are the callback's own when it
 *       returns them (K.camera does), else the plain camera's.
 *   C.twoTaps(t, gap)   the timing the thumb and the heel share: t = seconds since the pattern began. 24 fps: at rest
 *       4 frames, lift 2, CONTACT on t = .25 s, lift 2, CONTACT on t = .25 + gap (default .25 s), then at rest.
 *       -> {drawing 0-5, contact, hit (the first frame of a contact), done}.
 *   C.familyLook(set?)  -> the look and the numbers the sets build to: {skin, hair, nose, adultHeight 592, seat, bunk,
 *       kids 16, slip [...], ...}. familyLook({followNora: false, hair: '#3b2a22'}) changes LOOKS (below) for the page.
 *
 * THE LOOK
 *   Ellie is Nora's little sister: with kit/nora.js loaded she takes Nora's skin, hair colour and nose at call time
 *   (cast.nora28) and the class takes the colours of Nora-at-12's uniform (a `rec` on it becomes cream: the one red
 *   button is Nora's alone). She is her own person: her hair pulled back off the forehead into a loose knot (the
 *   fringe and the loose strand are Nora's alone), a long cardigan, slippers. Without nora.js, LOOKS below.
 *
 * FROM OTHER OWNERS (each has a plain stand-in here): the desk and the bunk (kit/sets.js: `desk`, `room`, classSitter),
 *   the table (the set's front()), the cake and the camera (kit/research.js: `cake`, `camera`). Ellie's phone is the
 *   shared rig's phone hand (a dark slab, a slate glint); for a phone that must be read, cut to kit/machine.js's.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW, POPP = root.POPP;
  if (!POPW || !POPP || !POPW.ep02 || !POPP.ep02) throw new Error('family.js: load ep02_kit.js first');
  const K = POPW.ep02, C = POPP.ep02, TOK = K.TOK, LW = K.LW;
  // colour options: given -> a token (K.col) or, for skin and hair, a token or a shared rig tone (K.tone); not given -> the default.
  // null / false where the header allows it (a sleeve) means none.
  const optCol = (v, dflt, where) => v === undefined ? dflt : (v === null || v === false) ? v : K.col(v, null, 'family.js ' + where);
  const optTone = (v, dflt, where) => v ? K.tone(v, null, 'family.js ' + where) : dflt;
  const TAU = Math.PI * 2, D2R = Math.PI / 180;

  // ================================================================== THE LOOK, in one place
  // The sisters share skin and hair. With followNora on, Ellie takes Nora's skin and hair tone at CALL time from
  // POPP.ep02.cast.nora28 (skin, hair.color, face.nose) and the class takes the COLOURS of Nora-at-12's uniform
  // (cast.nora12.top / .bottom / .socks / .shoes; a `rec` turned cream: only Nora has the red button). Without her file,
  // the values below. Sizes: every figure here is drawn at the same `scale` as Nora (POPP.ep02.SCALE.adult x the set's
  // scale); the children's bodies are built small, so SCALE's fractions are already in the specs.
  const LOOKS = {
    followNora: true,
    skin: '#e2ad86',            // the sisters' skin (every skin and hair tone in this file is one the shared rig uses)
    hair: '#3b2a22',            // the sisters' hair
    ellieHair: 'knot',          // grown: hair pulled back off the forehead into a loose top-knot, wisps at the nape
    ellie6Hair: 'sprout',       // at six: a short cap of hair and a sprout of a ponytail on top (no fringe: that is Nora's)
    nose: 'pointy',             // the sisters' nose (the rig's NOSE table); at six it is 'button'
    boySkin: '#f1c7a3', boyHair: '#5a4032',   // the boy: fair, mid-brown hair, a side parting with a cowlick (the only one in the class)
    uniformTop: { type: 'cardigan', color: TOK.slate, inner: TOK.cream, buttons: TOK.cream, sleeve: .96, ease: 9, hem: -.08 },
    uniformDark: TOK.nightDeep, // skirt and shorts
    socks: TOK.cream, shoes: TOK.ink,
    slippers: TOK.slatePale     // Ellie grown: slippers under a cream nightdress
  };

  // ================================================================== small maths and paths
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const lerp = (a, b, t) => a + (b - a) * t;
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
  const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = (base, over) => merge(base, over);
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);
  // paths (Path2D). A point is [x, y] or [x, y, 1] (a corner).
  function pBlob(pts) {
    const p = new Path2D(), n = pts.length;
    p.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
      p.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    p.closePath(); return p;
  }
  function pCurve(pts) {
    const p = new Path2D(), n = pts.length;
    p.moveTo(pts[0][0], pts[0][1]);
    if (n === 2) { p.lineTo(pts[1][0], pts[1][1]); return p; }
    for (let i = 0; i < n - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]);
    }
    return p;
  }
  function pCaps(a, b, r0, r1) {   // a tapered stadium from a to b
    if (r1 == null) r1 = r0;
    const p = new Path2D(), an = Math.atan2(b[1] - a[1], b[0] - a[0]), h = Math.PI / 2;
    p.arc(a[0], a[1], r0, an + h, an + 3 * h); p.arc(b[0], b[1], r1, an - h, an + h); p.closePath(); return p;
  }
  const pEll = (x, y, rx, ry, rot) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, rot || 0, 0, TAU); return p; };
  const pCirc = (x, y, r) => pEll(x, y, r, r, 0);
  function pRR(x, y, w, h, r) { const p = new Path2D(); r = Math.min(r, w / 2, h / 2); if (p.roundRect) p.roundRect(x, y, w, h, r); else p.rect(x, y, w, h); return p; }
  // a union of shapes with ONE outline: stroke them all at 2 lw, then fill them all
  function union(g, paths, fill, lw, ink) {
    paths = [].concat(paths);
    if (lw > 0) { g.strokeStyle = ink || TOK.ink; g.lineWidth = lw * 2; g.lineJoin = 'round'; g.lineCap = 'round'; for (const p of paths) g.stroke(p); }
    g.fillStyle = fill; for (const p of paths) g.fill(p);
  }
  function line(g, path, lw, col) { g.strokeStyle = col || TOK.ink; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(path); }
  function fill(g, path, col) { g.fillStyle = col; g.fill(path); }

  // device space: the rig's info points are canvas device px; a frame {O, U, V} maps local units to device px
  const devScale = M => Math.sqrt(Math.abs(M.a * M.d - M.b * M.c)) || 1;
  const unit = F => Math.hypot(F.U[0], F.U[1]);
  function inFrame(g, F, fn) { g.save(); g.setTransform(F.U[0], F.U[1], F.V[0], F.V[1], F.O[0], F.O[1]); g.lineCap = 'round'; g.lineJoin = 'round'; fn(unit(F)); g.restore(); }
  // the profile head: page(u, v) = O + u U + v V, u and v in head heights (+u = the way the face looks, +v down), origin
  // at the base of the skull (the rig's head frame, recovered from info.head / face / mouth)
  function headFrame(info) {
    const P0 = info.head, d1 = sub(info.face, P0), d2 = sub(info.mouth, P0), det = .3 * .87 - .55 * .32;
    const U = [(.87 * d1[0] - .55 * d2[0]) / det, (.87 * d1[1] - .55 * d2[1]) / det];
    const V = [(.3 * d2[0] - .32 * d1[0]) / det, (.3 * d2[1] - .32 * d1[1]) / det];
    return { O: add(P0, mul(V, 1.05)), U, V };
  }
  // every point this file returns is in the coordinates of the CALL (the transform current when the function was called)
  function callSpace(g) {
    const inv = g.getTransform().inverse();
    return p => { const q = inv.transformPoint(new DOMPoint(p[0], p[1])); return [q.x, q.y]; };
  }
  function toCall(g, info) {
    const P = callSpace(g), out = {};
    for (const k in info) { const v = info[k]; out[k] = Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' ? (isFinite(v[0]) && isFinite(v[1]) ? P(v) : null) : v; }
    return out;   // a point the rig cannot give (a seated child in shorts has no lap) comes back null, never NaN
  }

  // ================================================================== the cast's specs (the shared rig's fields)
  const SKINS = ['#e3a882', '#8a573a', '#f1c7a3', '#e2ad86', '#7a4e36', '#f1c7a3', '#b4673a', '#5e2f1c', '#e2ad86', '#c98b62', '#a35a32', '#e3a882', '#b4673a', '#7a4e36', '#f1c7a3', '#e3a882'];
  // the inside of an open mouth's tongue: the next darker of the rig's skins (no red)
  const TONGUE = { '#f1c7a3': '#b4673a', '#e3a882': '#b4673a', '#e2ad86': '#b4673a', '#c98b62': '#8a573a', '#b4673a': '#7a4e36', '#a35a32': '#7a4e36', '#8a573a': '#5e2f1c', '#7a4e36': '#5e2f1c', '#5e2f1c': '#3e2116' };
  const tongueOf = skin => TONGUE[String(skin).toLowerCase()] || '#8a573a';
  // the class: sixteen children, each their own (index 0-15; the director seats about fourteen)
  //   g: a girl (skirt) | a boy (shorts); k: height against the boy's; hair: the shared rig's cut, or own: a cut drawn
  //   here over a profile head ('round' 'pony' 'plait'; hair is then what the rig draws on a head turned to camera);
  //   idle: what the hands do at the desk;
  //   away: where the head is before it turns to the front ('down' at the desk, 'back' to a friend behind, 'up' at the window)
  const KIDS = [
    { g: 1, hair: { type: 'bob' }, k: 1.00, lash: 1, idle: 'desk', away: 'down' },
    { g: 0, hair: { type: 'crew' }, k: 1.04, idle: 'chin', away: 'up' },
    { g: 1, hair: { type: 'bun', color: '#4a3328' }, k: .96, lash: 1, idle: 'fold', away: 'back' },
    { g: 0, hair: { type: 'mop' }, k: 1.00, glasses: 1, idle: 'desk', away: 'down' },
    { g: 1, hair: { type: 'puffs' }, k: .94, lash: 1, idle: 'chin', away: 'down' },
    { g: 0, own: 'round', col: TOK.ink, hair: { type: 'crew' }, k: 1.06, idle: 'fold', away: 'back' },
    { g: 1, hair: { type: 'long' }, k: 1.02, lash: 1, idle: 'desk', away: 'up' },
    { g: 1, own: 'pony', col: '#8a573a', hair: { type: 'bun', color: '#8a573a' }, k: .98, lash: 1, idle: 'desk', away: 'back' },
    { g: 1, hair: { type: 'bob' }, k: .95, lash: 1, glasses: 1, idle: 'fold', away: 'down' },
    { g: 0, hair: { type: 'crew' }, k: 1.01, idle: 'chin', away: 'down' },
    { g: 1, hair: { type: 'bun', color: '#231a17' }, k: 1.03, lash: 1, idle: 'desk', away: 'back' },
    { g: 0, hair: { type: 'mop' }, k: .97, idle: 'fold', away: 'up' },
    { g: 1, own: 'plait', col: '#231a17', hair: { type: 'bun', color: '#231a17' }, k: .99, lash: 1, idle: 'chin', away: 'down' },
    { g: 0, hair: { type: 'crew' }, k: 1.05, idle: 'desk', away: 'down' },
    { g: 1, hair: { type: 'long' }, k: .93, lash: 1, idle: 'desk', away: 'back' },
    { g: 0, hair: { type: 'crew' }, k: 1.00, glasses: 1, idle: 'chin', away: 'up' }
  ];
  function familyLook() {
    const n = LOOKS.followNora && C.cast ? C.cast.nora28 : null, hex = v => typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v);
    const ok = v => { try { return hex(v) && !!K.tone(v, null, 'family.js familyLook'); } catch (e) { return false; } };   // only a token or a shared rig tone is followed
    const hair = n && n.hair && ok(n.hair.color) && n.hair.color.toLowerCase() !== TOK.ink.toLowerCase() ? n.hair.color : LOOKS.hair;
    return { skin: n && ok(n.skin) ? n.skin : LOOKS.skin, hair, nose: n && n.face && n.face.nose ? n.face.nose : LOOKS.nose };
  }
  function scrubRec(v) {   // a copy with every `rec` turned cream
    if (typeof v === 'string') return v.toLowerCase() === TOK.rec.toLowerCase() ? TOK.cream : v;
    if (Array.isArray(v)) return v.map(scrubRec);
    if (isObj(v)) { const o = {}; for (const k in v) o[k] = scrubRec(v[k]); return o; }
    return v;
  }
  function uniform() {   // the cut is this file's (a buttoned slate top, a cream collar, cream buttons); the colours follow Nora at twelve
    const n = LOOKS.followNora && C.cast ? C.cast.nora12 : null, hex = v => typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v);
    const of = (part, dflt) => n && isObj(n[part]) && hex(n[part].color) ? scrubRec(n[part].color) : dflt;
    const dark = of('bottom', LOOKS.uniformDark), shoe = of('shoes', LOOKS.shoes);
    return { top: Object.assign({}, LOOKS.uniformTop, { color: of('top', LOOKS.uniformTop.color) }), dark, skirt: { type: 'skirt', color: dark, hem: .5 },
      socks: { color: of('socks', LOOKS.socks), h: .34 }, shoes: { type: 'lace', color: shoe, sole: shoe } };
  }
  // Heights at scale 1 (the top of the skull above the floor). The adult is 592 (550 at SCALE.adult), the same as Nora at
  // 28 in kit/nora.js; a child = the adult x POPP.ep02.SCALE[...]: Ellie at six 0.60 (355), the boy 0.80 (474), the class
  // 0.75 to 0.85. Children are not small adults: the head is as large as the adult's or larger and the body under it is
  // short (the head with its hair: about a fifth of a twelve-year-old, about a quarter of a six-year-old), short necks,
  // small hands and feet.
  const ADULT_H = 592;
  const BASE = {
    ellie: { id: 'ellie', name: 'Ellie', seed: 23, expr: 'calm',
      head: 66, neck: 18, neckW: 24, torso: 177, leg: 312, arm: 276, ankle: 23, hipW: 25, shW: 46, hand: 64, shoe: 88,
      body: { hip: 49, waist: 41, chest: 46, sh: 47, belly: 4, bust: 6 },
      legW: { thigh: 46, knee: 30, calf: 32, ankle: 19 }, armW: { up: 27, el: 23, fo: 25, wr: 19 },
      face: { nose: 'pointy', ear: 1, brow: 1, lash: 1 },
      top: { type: 'cardigan', color: TOK.burnt, inner: TOK.cream, sleeve: .97, ease: 26, hem: -.22, buttons: TOK.cream, pocket: 1 },
      bottom: { type: 'skirt', color: TOK.cream, hem: .9 },                                   // a nightdress to the ankle
      shoes: { type: 'slipper', color: LOOKS.slippers, sole: TOK.cream, fluff: TOK.cream }, acc: {} },
    ellie6: { id: 'ellie6', name: 'Ellie at six', seed: 29, expr: 'neutral', headK: [1.06, 1, .95],
      head: 72, neck: 5, neckW: 18, torso: 107, leg: 160, arm: 144, ankle: 16, hipW: 16, shW: 31, hand: 40, shoe: 62,
      body: { hip: 32, waist: 30, chest: 31, sh: 32, belly: 5 },
      legW: { thigh: 27, knee: 19, calf: 21, ankle: 14 }, armW: { up: 19, el: 16, fo: 17, wr: 13 },
      face: { nose: 'button', ear: 1, brow: 1, lash: 1 },
      top: { type: 'cardigan', color: TOK.burnt, inner: TOK.cream, buttons: TOK.cream, sleeve: .95, ease: 12, hem: -.2 },   // a pyjama jacket (its V shows her skin: set in spec())
      bottom: { type: 'wide', color: TOK.burnt, w: [38, 33, 35], cuff: 0, lines: TOK.burntDeep, spotless: 1 },
      shoes: { type: 'sock', color: TOK.ink, shade: TOK.ink }, acc: {} },   // bare feet: the sock in her skin (set in spec())
    boy: { id: 'boy', name: 'The boy in the second row', seed: 41, expr: 'neutral', headK: [1.04, 1, .96],
      head: 76, neck: 8, neckW: 20, torso: 148, leg: 232, arm: 202, ankle: 18, hipW: 19, shW: 36, hand: 48, shoe: 70,
      body: { hip: 36, waist: 32, chest: 35, sh: 36, belly: 3 },
      legW: { thigh: 30, knee: 21, calf: 23, ankle: 15 }, armW: { up: 20, el: 17, fo: 18, wr: 14 },
      face: { nose: 'button', ear: 1, brow: 1 }, acc: {} }
  };
  const specCache = {};
  function spec(id) {
    const f = familyLook(), u = uniform(), key = id + '|' + f.skin + f.hair + f.nose + '|' + JSON.stringify(u);
    if (specCache[key]) return specCache[key];
    let ch;
    if (id === 'ellie') ch = Object.assign({}, BASE.ellie, { skin: f.skin, hair: { type: 'none' }, hairCol: f.hair, hairStyle: LOOKS.ellieHair,
      face: Object.assign({}, BASE.ellie.face, { nose: f.nose }) });
    else if (id === 'ellie6') ch = Object.assign({}, BASE.ellie6, { skin: f.skin, hair: { type: 'none' }, hairCol: f.hair, hairStyle: LOOKS.ellie6Hair,
      top: Object.assign({}, BASE.ellie6.top, { inner: f.skin }), shoes: { type: 'sock', color: f.skin, shade: f.skin } });
    else {
      const boy = id === 'boy', i = boy ? -1 : +id.slice(3), kd = boy ? { g: 0, k: 1, hair: { type: 'side', color: LOOKS.boyHair } } : KIDS[i], k = kd.k;
      const B = BASE.boy;
      const thin = /crew|bun|side/.test(kd.hair.type);   // little hair: a touch more skull, so the heads weigh the same
      ch = Object.assign({}, B, { id, name: boy ? B.name : 'class ' + i, seed: boy ? B.seed : 5 + i * 7,
        head: boy ? B.head : thin ? B.head + 1 : B.head - 2,
        torso: Math.round(B.torso * k), leg: Math.round(B.leg * (k * 1.12 - .12)), arm: Math.round(B.arm * k),
        skin: boy ? LOOKS.boySkin : SKINS[i], hair: kd.own ? { type: 'none' } : Object.assign({}, kd.hair), hairCol: kd.own ? kd.col : null, hairStyle: kd.own || null, hairRig: kd.hair,
        face: boy ? B.face : { nose: 'button', ear: kd.hair.type === 'long' || kd.hair.type === 'bob' || kd.own === 'round' ? 0 : 1, brow: 1, lash: kd.lash || 0 },
        acc: kd.glasses ? { glasses: 'round' } : {},
        top: u.top, socks: u.socks, shoes: u.shoes,
        bottom: kd.g ? u.skirt : { type: 'shorts', color: u.dark, len: .47, w: B.legW.thigh + 14 } });
    }
    K.guard(ch, 'family.' + id);
    return (specCache[key] = ch);
  }

  // ================================================================== hair and faces drawn over the rig's head
  // (profile heads only: with opts.look / view the sisters wear the rig's own coloured bun instead)
  function hairOver(g, F, ch, lw) {
    const col = ch.hairCol, lite = TOK.ink, ink = TOK.ink;   // the comb lines are ink, as the rig's own bun
    if (ch.headK) F = { O: F.O, U: mul(F.U, ch.headK[0]), V: F.V };   // a wider skull, a wider cap
    inFrame(g, F, u => {
      const w = lw / u;
      if (ch.hairStyle === 'knot') {
        // the knot, slipped a little to the back, then the cap pulled off the forehead, then what has come loose
        union(g, [pEll(-.42, -.99, .25, .21, -.35)], col, w * .5, ink);
        line(g, pCurve([[-.55, -1.06], [-.44, -1.10], [-.33, -1.02], [-.40, -.94]]), w * .8, lite);
        union(g, [pBlob([[-.44, -.33], [-.49, -.70], [-.31, -.98], [.04, -1.07], [.31, -.95], [.41, -.77], [.25, -.79], [.05, -.73], [-.13, -.58], [-.23, -.35]])], col, w * .5, ink);
        line(g, pCurve([[.22, -.88], [-.06, -.95], [-.30, -.83]]), w * .8, lite);
        line(g, pCurve([[-.41, -.34], [-.47, -.24], [-.44, -.14]]), w * 1.5, col);     // wisps at the nape
        line(g, pCurve([[-.33, -.33], [-.36, -.22], [-.31, -.15]]), w * 1.3, col);
        line(g, pCurve([[-.62, -.90], [-.72, -.80], [-.69, -.66]]), w * 1.4, col);     // one that left the knot
      } else if (ch.hairStyle === 'round') {      // a child in the class: a short round afro
        union(g, [pBlob([[-.39, -.25], [-.55, -.58], [-.47, -.99], [-.13, -1.19], [.23, -1.13], [.44, -.91], [.41, -.75], [.21, -.80], [-.01, -.70], [-.16, -.47], [-.21, -.27]])], col, w * .5, ink);
      } else if (ch.hairStyle === 'pony') {       // pulled back, a ponytail out behind
        union(g, [pBlob([[-.38, -.84], [-.62, -.97], [-.84, -.78], [-.86, -.36], [-.74, -.10, 1], [-.69, -.42], [-.58, -.62], [-.40, -.64]])], col, w * .5, ink);
        union(g, [pBlob([[-.44, -.34], [-.48, -.70], [-.30, -.98], [.04, -1.06], [.30, -.94], [.40, -.76], [.24, -.78], [.04, -.72], [-.14, -.58], [-.24, -.36]])], col, w * .5, ink);
        line(g, pCurve([[.22, -.88], [-.06, -.94], [-.30, -.82]]), w * .8, lite);
        line(g, pCurve([[-.47, -.88], [-.43, -.74], [-.46, -.62]]), w * .8, ink);
      } else if (ch.hairStyle === 'plait') {      // a neat cap and one plait down the back
        union(g, [pEll(-.50, -.12, .10, .13, .2), pEll(-.55, .10, .095, .13, .1), pEll(-.57, .32, .085, .12, 0), pBlob([[-.63, .42], [-.51, .42], [-.50, .58], [-.57, .66], [-.64, .58]])], col, w * .5, ink);
        union(g, [pBlob([[-.46, -.20], [-.50, -.70], [-.31, -.99], [.04, -1.07], [.31, -.95], [.41, -.77], [.25, -.79], [.05, -.73], [-.13, -.58], [-.24, -.26]])], col, w * .5, ink);
        line(g, pCurve([[.22, -.88], [-.06, -.95], [-.30, -.83]]), w * .8, lite);
      } else {
        // the sprout: three locks fanning from a band on the crown; the cap short to the nape
        union(g, [pBlob([[-.20, -1.02], [-.44, -1.20], [-.50, -1.40, 1], [-.30, -1.30], [-.20, -1.52, 1], [-.08, -1.30], [.10, -1.42, 1], [.04, -1.20], [-.04, -1.02]])], col, w * .5, ink);
        union(g, [pBlob([[-.43, -.16], [-.50, -.62], [-.33, -.98], [.04, -1.08], [.32, -.96], [.42, -.77], [.27, -.79], [.07, -.73], [-.10, -.57], [-.17, -.32], [-.25, -.12, 1]])], col, w * .5, ink);
        line(g, pCurve([[.22, -.89], [-.06, -.96], [-.30, -.84]]), w * .8, lite);
        union(g, [pEll(-.12, -1.05, .095, .05, -.12)], TOK.cream, w * .5, ink);         // the band
      }
    });
  }
  // an open, laughing mouth over the rig's (size 1 | 2): ink inside, a strip of teeth under the top lip
  function laughMouth(g, F, lw, size) {
    inFrame(g, F, u => {
      const w = lw / u, s = size > 1 ? 1 : .72;
      const m = pBlob([[.175, -.245], [.385, -.255], [.375 - .02 * s, -.245 + .185 * s], [.24, -.245 + .205 * s]]);
      union(g, [m], TOK.ink, w * .5, TOK.ink);
      g.save(); g.clip(m); g.fillStyle = TOK.line; g.fillRect(.12, -.30, .32, .105); g.restore();
    });
  }
  // tired: one soft line under the eye
  function tiredEye(g, F, ch, lw) {
    const ey = (ch.face || {}).eyeY || -.56;
    inFrame(g, F, u => line(g, pCurve([[.16, ey + .085], [.22, ey + .105], [.29, ey + .09]]), lw / u * .6, TOK.soft));
  }

  // ================================================================== timing shared by the thumb and the heel
  // twoTaps(t, gap): t = seconds since the pattern began (null or negative: at rest). 24 fps: 4 frames at rest, the lift
  // 2 frames, the first contact ON t = .25 s, the lift 2 frames, the second contact ON t = .25 + gap (default gap .25 s,
  // never under 4 frames), then at rest. -> {drawing 0-5 (rest, lift, contact, lift, contact, rest), contact, hit (the
  // first frame of a contact: the sound), done}
  function twoTaps(t, gap) {
    if (t == null || t < 0) return { drawing: 0, contact: false, hit: false, done: false };
    const G = Math.max(4, Math.round((gap == null ? .25 : gap) * 24)), f = Math.floor(t * 24 + 1e-6);
    const seq = [4, 2, G - 2, 2, G - 2];
    let a = 0;
    for (let i = 0; i < seq.length; i++) { if (f < a + seq[i]) return { drawing: i, contact: i === 2 || i === 4, hit: (i === 2 || i === 4) && f === a, done: false }; a += seq[i]; }
    return { drawing: 5, contact: false, hit: false, done: true };
  }

  // ================================================================== the baby (nine days old, a cream swaddle)
  // Drawn in its own frame: origin = the centre of the head, +x = the way the holder faces, +y = down the holder's
  // spine, units = px at figure scale 1 (the head is 46 across, the bundle 112 long).
  // state 'awake' (very: wide eyes) | 'cry' (3 drawings on 2s) | 'settle' (4 drawings, one-shot: whimper, eyes half,
  // eyes closing, asleep) | 'asleep'. d = the drawing.
  const BABY = { R: 23, cry: 3, settle: 4 };
  function babyDrawing(state, t, drawing) {
    if (state === 'cry') return drawing != null ? ((drawing % 3) + 3) % 3 : t != null ? Math.floor(t * 12 + 1e-6) % 3 : 0;
    if (state === 'settle') return drawing != null ? clamp(drawing | 0, 0, 3) : t != null ? clamp(Math.floor(t * 12 / 5 + 1e-6), 0, 3) : 3;
    return 0;
  }
  function drawBaby(g, w, look, state, d, o) {
    o = o || {};
    const R = BABY.R, skin = look.skin, ink = TOK.ink, mark = optCol(o.mark || undefined, TOK.line, 'baby mark');
    const cry = state === 'cry', asleep = state === 'asleep' || (state === 'settle' && d >= 3);
    const wob = cry ? [0, -2.5, 1.5][d] : 0;                       // the head throws back as it cries
    // the bundle: shoulders under the chin, a rounded foot, one fold across
    const ax = o.axis || [.2, 1], al = Math.hypot(ax[0], ax[1]), A = [ax[0] / al, ax[1] / al], N = [-A[1], A[0]];
    const at = (s, k) => [2 + A[0] * s + N[0] * k, 12 + A[1] * s + N[1] * k];
    const bundle = pBlob([at(-6, 22), at(26, 29), at(66, 28), at(98, 20), at(112, 0), at(98, -20), at(66, -28), at(26, -29), at(-6, -22), at(-12, 0)]);
    union(g, [bundle], TOK.cream, w, ink);
    line(g, pCurve([at(2, 25), at(30, 4), at(52, -28)]), w * .8, ink);
    line(g, pCurve([at(0, -22), at(14, -6), at(22, 6)]), w * .7, ink);
    line(g, pCurve([at(84, 24), at(92, 6), at(104, -6)]), w * .6, TOK.soft);
    // a fist out of the swaddle when it cries
    if (cry) {
      const fp = add(at(6, -27), [[0, 0], [-3, -7], [2, -3]][d]);
      union(g, [pCirc(fp[0], fp[1], 7.2)], skin, w, ink);
      line(g, pCurve([[fp[0] - 3.4, fp[1] - 2.6], [fp[0] - 1.2, fp[1] + .6]]), w * .6, ink); line(g, pCurve([[fp[0] + .4, fp[1] - 3.6], [fp[0] + 2, fp[1] - .4]]), w * .6, ink);
    }
    // the head
    g.save(); g.translate(0, 0); g.rotate(wob * D2R * 3);
    union(g, [pEll(21, 3, 5, 6.5, .2), pEll(0, 0, R, R * .96, 0)], skin, w, ink);
    line(g, pCurve([[19.5, 1], [22, 3.5], [20, 6]]), w * .55, ink);
    line(g, pCurve([[1, -R * .96 + 1], [5, -R - 5], [10, -R - 7], [12, -R - 3], [8, -R - 1.5]]), w * 1.25, look.hair);   // one curl
    const ex = [-13, 5], ey = 4;
    if (cry) {
      for (const x of ex) { const s = x < 0 ? 1 : -1; line(g, pCurve([[x - 4 * s, ey - 3.6], [x + 3.4 * s, ey], [x - 4 * s, ey + 3.4]]), w * .9, ink); }
      line(g, pCurve([[ex[0] - 5, ey - 9], [ex[0] + 4, ey - 6.5]]), w * .8, ink); line(g, pCurve([[ex[1] + 5, ey - 9], [ex[1] - 4, ey - 6.5]]), w * .8, ink);
      const mw = [9.5, 7.5, 11][d], mh = [8.5, 6.5, 10][d], mx = -4, my = 14.2;
      const m = pBlob([[mx - mw, my - mh * .55], [mx, my - mh * .8], [mx + mw, my - mh * .55], [mx + mw * .7, my + mh * .75], [mx, my + mh], [mx - mw * .7, my + mh * .75]]);
      union(g, [m], ink, w * .4, ink);
      g.save(); g.clip(m); fill(g, pEll(mx, my + mh * 1.05, mw * .62, mh * .6, 0), tongueOf(skin)); g.restore();
      for (const a of [-2.75, -2.25, -1.8]) { const c = Math.cos(a), s = Math.sin(a), r0 = R + [8, 6, 10][d], r1 = r0 + [9, 7, 12][d]; line(g, pCurve([[c * r0, s * r0], [c * r1, s * r1]]), w * .9, mark); }
    } else if (asleep) {
      for (const x of ex) line(g, pCurve([[x - 4, ey + .5], [x, ey + 3.2], [x + 4, ey + .5]]), w * .85, ink);
      line(g, pCurve([[-6.5, 14.2], [-4, 15.2], [-1.5, 14.2]]), w * .8, ink);
    } else {
      const half = state === 'settle' ? [0, .45, .8][d] || 0 : 0, big = state === 'awake' ? 4.1 : 3.5;
      for (const x of ex) {
        fill(g, pCirc(x, ey, big), ink);
        if (half > 0) { g.save(); g.fillStyle = skin; g.fillRect(x - big - 1, ey - big - 1, big * 2 + 2, (big * 2 + 1) * half); g.restore(); line(g, pCurve([[x - big - .4, ey - big + (big * 2) * half], [x + big + .4, ey - big + (big * 2) * half]]), w * .8, ink); }
        else fill(g, pCirc(x + 1.2, ey - 1.4, 1.15), TOK.line);
      }
      if (state === 'awake') { line(g, pCurve([[ex[0] - 4, ey - 9.5], [ex[0], ey - 10.8], [ex[0] + 4, ey - 9.5]]), w * .7, ink); line(g, pCurve([[ex[1] - 4, ey - 9.5], [ex[1], ey - 10.8], [ex[1] + 4, ey - 9.5]]), w * .7, ink); }
      if (state === 'settle' && d === 0) union(g, [pEll(-4, 14.6, 4.2, 3, 0)], ink, 0);          // the last of the crying: a small open mouth
      else if (state === 'awake') union(g, [pEll(-4, 14.4, 2.3, 2.6, 0)], ink, 0);
      else line(g, pCurve([[-6.5, 14.4], [-4, 15.2], [-1.5, 14.4]]), w * .8, ink);
    }
    line(g, pCurve([[-5.6, 8.2], [-4.2, 9.6], [-2.6, 8.6]]), w * .7, ink);                       // the nose
    g.restore();
  }

  // ================================================================== poses (the shared rig's keys; all e2_*)
  const GL = TOK.slatePale;   // the phone's glint (the rig's own default is a lavender: not used in Episode 02)
  // ---- Ellie, grown: the baby on her near shoulder, the phone in the far hand
  // She stands flat in her slippers, the feet close under the hem, the weight on the back hip; the sway takes it to the
  // other foot and back (s = 1: on the back foot).
  const EL = { turn: .32, root: [-.032, -.975], lean: .8, ptilt: 4, tilt: -1.6, head: { tilt: 17, dx: .03 }, expr: 'calm',
    lB: lg(-.085, 0, 0), lF: lg(.10, 0, 0),
    aB: am(.14, .385, 'relax', -1, 0, 'front', { ra: -32, k: [-.05, .36], hi: 'aim' }),
    aF: am(.27, .27, 'phone', -1, -38, 'front', { tt: 0, glint: GL }) };
  const swayKey = i => { const s = Math.cos(i / 8 * TAU), c = Math.cos((i - 1) / 8 * TAU);
    return X(EL, { root: [.008 - .04 * s, -.975 + .006 * (1 - Math.abs(s))], lean: -1 + 1.8 * s, ptilt: 4 * s, tilt: -1.6 * s, head: { tilt: 17 - 2.5 * c, dx: .03 } }); };
  const ES = X(EL, { lean: 0, head: { tilt: 12, dx: .02 } });
  const HOLD = X(ES, { fOver: 1, hold: [31, -19], lean: -1.5, aF: am(-.09, -.02, 'relax', 1, 0, 'front', { ra: -174, k: [.125, .41] }), head: { tilt: 19, dx: -.03 }, expr: 'serene' });
  const holdKey = i => { const u = (1 - Math.cos(i / 8 * TAU)) / 2, c = Math.cos((i - 1) / 8 * TAU);
    return X(HOLD, { root: [-.032 + .03 * u, -.975 + .004 * Math.sin(i / 8 * TAU * 2) ** 2], lean: -1.5 - .8 * u, ptilt: 4 - 3 * u, tilt: -1.6 + 1.2 * u, head: { tilt: 19 - 1.5 * (c - Math.SQRT1_2), dx: -.03 } }); };
  // ---- children at a desk (seated: opts.seat, opts.table as the rig takes them)
  const KS = { seat: 1, turn: .35, root: [-.06, 0], lean: 4, legs: 'FB', lF: lg(.36, 0, -4, 1), lB: lg(.44, 0, 4, 1, { r: .7 }), head: { tilt: 3 }, expr: 'neutral' };
  const ON = (x, y, s, r, z, x2) => am(0, 0, s || 'relax', 1, r == null ? -6 : r, z || 'front', Object.assign({ tb: [x, y], fl: 1, at: null, tk: null }, x2));
  const DESK = { aB: ON(.26, -.03, 'relax', -6, 'back'), aF: ON(.40, -.03, 'relax', -6, 'front') };
  const CHIN = { tb: null, fl: 0, at: 'chin', tk: [.12, -.02], s: 'fist', b: 1, r: 0 }, MOUTH = { tb: null, fl: 0, at: 'mouth', tk: [.14, -.02], s: 'relax', b: 1, r: 0 };
  const IDLE = { desk: {}, chin: { lean: 15, tilt: 4, arch: -.04, aF: CHIN }, fold: { lean: 13, aB: { tb: [.30, -.03] }, aF: { tb: [.31, -.035] } } };
  const AWAY = { down: { head: { tilt: 24, dx: .03 } }, back: { head: { flip: 1, tilt: 3 } }, up: { head: { tilt: -15 }, expr: 'bored' } };
  const HALF = { down: { head: { tilt: 11 } }, back: { lean: 1, head: { tilt: -7 } }, up: { head: { tilt: -8 } } };
  const FRONT = { head: { tilt: -2 } };
  const LAUGHV = { desk: {}, chin: { aF: MOUTH }, fold: { lean: 9, aB: { tb: [.30, -.03] }, aF: { tb: [.31, -.035] } } };
  const KD = X(KS, DESK), KL = X(KD, { expr: 'happy' });
  // ---- Ellie at six in the bottom bunk. The rig stands her up; ellieBunk lays the drawing down (so here +x is UP off the
  // mattress and -y is toward her head). Her near leg (lB) and near arm (aB) do the work.
  const BK = { turn: .85, root: [0, -.97], lean: 0, legs: 'FB', head: { tilt: 5 }, expr: 'neutral',
    lF: lg(-.10, -.02, -6, 1), lB: lg(.80, -1.19, -90, 1),
    aB: am(.27, .43, 'relax', -1, 0, 'front', { ra: 70, k: [.03, .33] }),
    aF: am(-.09, .82, 'relax', -1, 0, 'back') };
  const BR = X(BK, { lB: lg(-.085, -.02, 0, 1), lF: lg(-.07, -.44, 90, 1), aB: am(0, 0, 'grip', -1, 0, 'front', { at: 'aim', ra: 0, k: null, hi: 'aim', st: .12 }) });   // the hand on a slat (opts.aimB)
  const BA = X(BR, { lF: lg(-.10, -.05, -4, 1), aB: am(.27, .43, 'relax', -1, 0, 'front', { at: null, ra: 70, k: [.03, .33] }), head: { tilt: 12 }, expr: 'serene' });   // asleep
  const NEW = {
    e2_ellie_sway: { loop: true, hold: 5, keys: [0, 1, 2, 3, 4, 5, 6, 7].map(swayKey) },
    e2_ellie_steady: { loop: false, hold: 2, keys: [
      X(EL, { fr: 2 }),
      X(ES, { aF: am(.17, .50, 'phone', -1, -30, 'front', { tt: 0, glint: GL }), fr: 2 }),
      X(ES, { aF: am(.06, .60, 'pocket', 1, 0, 'front'), head: { tilt: 8 }, fr: 2 }),
      X(ES, { aF: am(.20, .42, 'relax', -1, -10, 'front'), head: { tilt: 6 }, fr: 1 }),
      // hold: [x, y] = her wrist from the centre of the baby's head (px at scale 1: +x toward her face, +y down her spine);
      // the hand lies back over the crown and leaves the baby's face clear
      X(ES, { fOver: 1, hold: [52, 12], aF: am(-.02, .02, 'relax', 1, 0, 'front', { ra: -138, k: [.17, .40] }), head: { tilt: 8 }, fr: 1 }),
      X(ES, { fOver: 1, hold: [35, -20], lean: -1, aF: am(-.08, -.03, 'relax', 1, 0, 'front', { ra: -168, k: [.135, .40] }), head: { tilt: 16, dx: -.02 }, expr: 'serene', fr: 2 }),
      X(HOLD, { fr: 6 })] },
    // after the steady: the hand stays on the baby's head and the sway goes on, smaller (u = 0: on the back foot, as steady 6)
    e2_ellie_hold: { loop: true, hold: 5, keys: [0, 1, 2, 3, 4, 5, 6, 7].map(holdKey) },
    // children, standing (the line-up)
    e2_kid_stand: { loop: true, hold: 10, keys: [
      { turn: .25, root: [.01, -.96], lean: 1, ptilt: 3, head: { tilt: 2 }, lB: lg(-.12, 0, 0), lF: lg(.12, 0, 0), aB: am(-.07, .93, 'relax', -1, 4), aF: am(.07, .93, 'relax', 1, -2) },
      { turn: .25, root: [.012, -.957], lean: 1.4, ptilt: 3, head: { tilt: 3 }, lB: lg(-.12, 0, 0), lF: lg(.12, 0, 0), aB: am(-.07, .93, 'relax', -1, 5), aF: am(.07, .93, 'relax', 1, -2) }] },
    // at a desk: idle (classKid lays each child's own hands and head over it), the class laughing, the boy's one laugh
    e2_kid_sit: { loop: true, hold: 12, keys: [KD, X(KD, { lean: 4.6, head: { tilt: 3.6 } })] },
    e2_kid_laugh: { loop: true, hold: 2, keys: [
      X(KL, { lean: -3, shrug: .55, head: { tilt: -15 }, laugh: 2 }),
      X(KL, { lean: 3, shrug: .15, head: { tilt: -4 }, laugh: 1 }),
      X(KL, { lean: -1, shrug: .45, head: { tilt: -11 }, laugh: 2 }),
      X(KL, { lean: 6, shrug: .1, head: { tilt: 3 }, laugh: 1 })] },
    e2_boy_laugh: { loop: false, hold: 2, keys: [
      X(KD, { head: { tilt: 0 }, fr: 3 }),                                                               // 0 looking at the front
      X(KD, { lean: 1, shrug: .3, head: { tilt: -6 }, expr: 'notice', laugh: 1, fr: 2 }),                // 1 it catches him (this file's open mouth: the rig's is red)
      X(KL, { lean: -4, shrug: .6, head: { tilt: -16 }, laugh: 2, fr: 2 }),                              // 2 ha
      X(KL, { lean: 3, shrug: .2, head: { tilt: -4 }, laugh: 1, fr: 2 }),                                // 3
      X(KL, { lean: -2, shrug: .5, head: { tilt: -12 }, laugh: 2, fr: 2 }),                              // 4 ha
      X(KD, { lean: 9, shrug: .35, head: { tilt: 8 }, expr: 'guilty', aF: MOUTH, fr: 4 }),               // 5 a hand over it
      X(KD, { lean: 6, shrug: .1, head: { tilt: 5 }, expr: 'polite', aF: { tb: [.36, -.03] }, fr: 6 })] },   // 6 quiet again
    // the bottom bunk (drawn through ellieBunk, which sets the foot and the hand to the slats)
    e2_bunk_rest: { loop: true, hold: 8, keys: [BK, X(BK, { lB: { a: -84 }, head: { tilt: 4 } })] },
    e2_bunk_knock: { loop: false, hold: 2, keys: [
      BK, X(BK, { lB: { a: -74 }, knock: 1 }), X(BK, { knock: 2 }), X(BK, { lB: { a: -74 }, knock: 1 }), X(BK, { knock: 2 }), X(BK, { head: { tilt: 4 } })] },
    e2_bunk_reach: { loop: true, hold: 10, keys: [X(BR, { expr: 'calm' }), X(BR, { expr: 'sleepy', head: { tilt: 6 } })] },
    e2_bunk_slip: { loop: false, hold: 2, keys: [
      X(BR, { expr: 'sleepy', head: { tilt: 7 }, fr: 3 }),                                                                 // 0 the hand on the slat, eyes heavy
      X(BR, { expr: 'serene', head: { tilt: 9 }, aB: { s: 'relax', ra: -8 }, slip: .5, fr: 3 }),                           // 1 eyes shut, the fingers loosen
      X(BR, { expr: 'serene', head: { tilt: 10 }, aB: { s: 'relax', ra: -20 }, slip: 1.5, fr: 2 }),                        // 2 it slides off
      X(BA, { aB: am(.42, .30, 'relax', -1, 0, 'front', { at: null, ra: 40, k: [.16, .30] }), head: { tilt: 11 }, fr: 1 }),    // 3 the arm falls
      X(BA, { aB: am(.25, .45, 'relax', -1, 0, 'front', { at: null, ra: 78, k: [.02, .34] }), fr: 2 }),                    // 4 lands, a little deep
      X(BA, { fr: 6 })] },                                                                                                 // 5 asleep
    e2_bunk_asleep: { loop: true, hold: 14, keys: [BA, X(BA, { aB: { h: [.285, .425] }, head: { tilt: 12.6 } })] }
  };
  C.addPoses(NEW);
  // the rig's own choice of drawing (12 drawings a second, a key's fr or the pose's hold; no keys on 1s here)
  function pick(pose, o) {
    const def = POPP._POSES[pose] || POPP._POSES.stand, n = def.keys.length; let i;
    if (o.drawing != null) i = ((o.drawing % n) + n) % n;
    else if (o.t != null) {
      const fr = Math.floor(o.t * 12 + 1e-6) + (o.offset || 0), durs = def.keys.map(k => k.fr || def.hold || 1), tot = durs.reduce((a, b) => a + b, 0);
      let f = def.loop === false ? Math.min(fr, tot - 1) : ((fr % tot) + tot) % tot; i = 0;
      while (i < n - 1 && f >= durs[i]) { f -= durs[i]; i++; }
    } else i = def.hero || 0;
    return { key: def.keys[i], i, n, def };
  }

  // ================================================================== figures
  const lwFor = (o, scale) => o.lw || 2.6 * Math.pow(scale, .6);   // the shared rig's own default, as Nora is drawn
  const keyOf = (o, info) => { const def = POPP._POSES[o.pose] || POPP._POSES.stand, k = def.keys[info.drawing] || {}; return o.mod ? merge(k, o.mod) : k; };
  const profile = (o, k) => !(o.look || o.view || k.view || ((k.head || {}).front || 0) > .01);
  function headFrameK(info, k) {   // the head's frame, mirrored when the key's head looks back (head.flip)
    const F = headFrame(info), hd = k.head || {};
    if (!hd.flip) return F;
    const a = -2 * (hd.tilt || 0) * D2R, c = Math.cos(a), s = Math.sin(a);
    const U0 = add(mul(F.U, c), mul(F.V, s)), V0 = add(mul(F.U, -s), mul(F.V, c));
    return { O: add(F.O, mul(U0, -(hd.fx || 0))), U: mul(U0, -1), V: V0 };
  }
  // the sisters with a head turned to camera: the rig's own coloured bun
  const rigHair = ch => Object.assign({}, ch, { hair: ch.hairRig || { type: 'bun', color: ch.hairCol } });

  // a person: the rig's figure, then hair / mouth over the head. opts.between(g) is called between the body and the arms
  // (a desk top goes there); opts.layer passes through to the rig.
  function person(g, ch, o) {
    o = Object.assign({}, o); const scale = o.scale == null ? 1 : o.scale; o.lw = lwFor(o, scale);
    const between = o.between; delete o.between;
    const k0 = pick(o.pose, o).key, turned = !profile(o, o.mod ? merge(k0, o.mod) : k0), rc = turned && ch.hairCol ? rigHair(ch) : ch;
    const over = info => {
      const k = keyOf(o, info); if (!profile(o, k)) return;
      const F = headFrameK(info, k), dl = o.lw * devScale(g.getTransform());
      if (ch.hairCol) hairOver(g, F, ch, dl);
      if (k.laugh && !(k.head || {}).flip) laughMouth(g, F, dl, k.laugh);
    };
    let info;
    if (between && !o.layer) {
      POPP.figure(g, rc, Object.assign({}, o, { layer: 'back' }));
      info = POPP.figure(g, rc, Object.assign({}, o, { layer: 'body' })); over(info);
      between(g);
      const ia = POPP.figure(g, rc, Object.assign({}, o, { layer: 'arms' })); info.handB = ia.handB; info.handF = ia.handF;
    } else { info = POPP.figure(g, rc, o); if (!o.layer || o.layer === 'body' || o.layer === 'front') over(info); }
    return toCall(g, info);
  }

  // ---- Ellie, grown, with the baby
  function ellie(g, spec0, o) {
    o = Object.assign({ pose: 'e2_ellie_sway' }, o);
    const ch = spec('ellie'), scale = o.scale == null ? 1 : o.scale; o.lw = lwFor(o, scale);
    const kp = pick(o.pose, o).key || {};
    if (!profile(o, kp)) return toCall(g, POPP.figure(g, rigHair(ch), o));
    const state = o.baby === undefined ? 'awake' : o.baby;
    const mod = Object.assign({}, o.mod);
    const hasPhone = (kp.aF || {}).s === 'phone' && o.phone !== false;
    if ((kp.aF || {}).s === 'phone' && o.phone === false) mod.aF = Object.assign({ h: [.05, .93], s: 'relax', b: 1, r: -2 }, mod.aF);
    const tp = o.tap != null ? twoTaps(o.tap, o.tapGap) : null;
    if (tp && hasPhone) mod.aF = Object.assign({}, mod.aF, { tt: [0, -1.1, .3, -1.1, .3, 0][tp.drawing] });
    const base = Object.assign({}, o, { mod });
    const pass = (layer, m2) => POPP.figure(g, ch, Object.assign({}, base, { layer }, m2 ? { mod: merge(mod, m2) } : null));
    pass('back');
    const info = pass('body'), k = keyOf(base, info), F = headFrameK(info, k), dl = o.lw * devScale(g.getTransform());
    hairOver(g, F, ch, dl);
    if (o.tired !== false) tiredEye(g, F, ch, dl);
    const out = toCall(g, info), P = callSpace(g);
    let iF = null;
    if (state) {
      // the far arm goes behind the bundle (the phone hand is clear of it); a key with fOver: 1 brings it over (the hand on the head)
      if (!k.fOver) iF = pass('arms', { aB: { z: 'back' } });
      const iB = pass('arms', { aF: { z: 'back' } });
      // the torso's frame in device px: O = the shoulder line's centre, V down the spine, U the way she faces
      const u1 = unit(F) / ch.head, sp = sub(info.hip, info.chest), sl = Math.hypot(sp[0], sp[1]) || 1, V = mul(sp, u1 / sl);
      let U = [-V[1], V[0]]; if (U[0] * F.U[0] + U[1] * F.U[1] < 0) U = mul(U, -1);
      const bp = k.babyAt || [-23, -7], O = add(add(info.chest, mul(U, bp[0])), mul(V, bp[1]));
      const d = babyDrawing(state, o.babyT != null ? o.babyT : o.t, o.babyDrawing);
      inFrame(g, { O, U, V }, () => drawBaby(g, dl / u1, ch, state, d, { mark: o.mark, axis: k.babyAxis }));
      // her near hand again, over the bundle
      const hb = P(iB.handB), aB = k.aB || {};
      POPP.hand(g, hb[0], hb[1], aB.s || 'relax', { size: ch.hand * scale, angle: aB.ra == null ? 0 : aB.ra, skin: ch.skin, facing: o.facing, lw: o.lw, flip: false });
      out.handB = hb; out.baby = P(O); out.babyR = BABY.R * scale; out.babyDrawing = d;
      if (!iF) {
        const hp = k.hold ? P(add(O, add(mul(U, k.hold[0]), mul(V, k.hold[1])))) : null;
        iF = POPP.figure(g, ch, Object.assign({}, base, { layer: 'arms', mod: merge(mod, { aB: { z: 'back' }, aF: hp ? { at: 'aim', hi: 'aim' } : {} }) }, hp ? { aimF: hp } : null));
      }
    } else {
      const iA = pass('arms', { aB: { h: [-.07, .93], s: 'relax', b: -1, r: 4, ra: null, k: null } });
      out.handB = P(iA.handB); iF = iA;
    }
    out.handF = P(iF.handF);
    if (hasPhone && iF.propF) out.phone = P(iF.propF);
    if (tp) out.tap = tp;
    return out;
  }

  // ---- the baby on its own: (x, y) = the centre of its head; rot (degrees) turns the bundle about it (0 = the bundle
  // hangs down); facing -1 mirrors
  function babyFig(g, spec0, o) {
    o = o || {}; const s = o.scale == null ? 1 : o.scale, st = o.state || o.baby || 'awake', d = babyDrawing(st, o.t, o.drawing), look = familyLook();
    g.save(); g.translate(o.x || 0, o.y || 0); g.rotate((o.rot || 0) * D2R); g.scale(s * ((o.facing || 1) < 0 ? -1 : 1), s); g.lineCap = 'round'; g.lineJoin = 'round';
    drawBaby(g, lwFor(o, s) / s, look, st, d, { mark: o.mark, axis: o.axis });
    g.restore();
    return { head: [o.x || 0, o.y || 0], r: BABY.R * s, drawing: d, drawings: st === 'cry' ? 3 : st === 'settle' ? 4 : 1 };
  }

  // ---- the class. What a seated child needs from the classroom, px at figure scale 1 (x scale): the seat's top above the
  // floor, the desk's top above the floor, the desk's near edge ahead of the seat point, the desk's depth.
  const SEAT = { h: 118, desk: 198, dx: 44, deskW: 150 };
  function deskFallback(g, x, y, s, facing, part) {   // plain stand-ins: the classroom is Sets'
    g.save(); g.translate(x, y); g.scale((facing < 0 ? -1 : 1) * s, s); const w = LW * .8 / s;
    if (part === 'chair') union(g, [pRR(-52, -SEAT.h - 96, 9, 100, 3), pRR(-50, -SEAT.h, 72, 9, 3), pRR(-46, -SEAT.h + 8, 7, SEAT.h - 8, 2), pRR(12, -SEAT.h + 8, 7, SEAT.h - 8, 2)], TOK.mossDeep, w, TOK.ink);
    else {
      union(g, [pRR(SEAT.dx + SEAT.deskW - 30, -SEAT.desk + 10, 8, SEAT.desk - 10, 2)], TOK.mossDeep, w, TOK.ink);
      union(g, [pRR(SEAT.dx + 18, -SEAT.desk + 10, SEAT.deskW - 40, 30, 3)], TOK.mossDeep, w, TOK.ink);
      union(g, [pRR(SEAT.dx - 8, -SEAT.desk, SEAT.deskW, 12, 3)], TOK.mossPale, w, TOK.ink);
    }
    g.restore();
  }
  function classKid(g, i, o) {
    o = Object.assign({}, o);
    const boy = i === 'boy', n = KIDS.length, idx = boy ? -1 : ((((i | 0) % n) + n) % n), kd = boy ? { idle: 'desk', away: 'down' } : KIDS[idx];
    const ch = spec(boy ? 'boy' : 'kid' + idx), scale = o.scale == null ? 1 : o.scale, facing = (o.facing || 1) < 0 ? -1 : 1;
    const laugh = o.laugh, look = o.look == null ? 1 : +o.look, part = o.part; let desk = o.desk; delete o.laugh; delete o.look; delete o.desk; delete o.part;
    if (o.front) o.look = 1;
    if (o.stand) return person(g, ch, Object.assign({ pose: 'e2_kid_stand' }, o));
    if (isObj(desk) && desk.seat) {   // a desk anchor of kit/sets.js: the seat point, the seat top, the lid's near edge, the figure scale
      const st = desk.seat, tn = desk.topNear || desk.top;
      if (o.scale == null) o.scale = desk.fs || 1;
      if (o.facing == null) o.facing = st.facing || desk.facing || 1;
      o.x = st.x; o.y = st.floor != null ? st.floor : desk.floor; o.seat = o.y - st.y;
      if (tn) o.table = { top: tn.y, dx: Math.abs((desk.topNear ? tn.x : tn.x - (tn.w || 0) / 2 * (o.facing < 0 ? -1 : 1)) - st.x) };
      desk = null;
      return classKid(g, i, Object.assign(o, { laugh, look, part }));
    }
    if (o.seat == null) o.seat = SEAT.h * scale;
    if (o.table == null) o.table = { h: SEAT.desk * scale, dx: SEAT.dx * scale };
    let mod = {};
    if (!o.pose) {
      if (laugh) { o.pose = boy ? 'e2_boy_laugh' : 'e2_kid_laugh'; if (!boy && o.offset == null) o.offset = (idx * 5) % 8; mod = boy ? {} : LAUGHV[kd.idle]; }
      else { o.pose = 'e2_kid_sit'; if (o.offset == null) o.offset = idx * 7; mod = merge(IDLE[kd.idle], look < .34 ? AWAY[kd.away] : look < .67 ? HALF[kd.away] : FRONT); }
    }
    o.mod = o.mod ? merge(mod, o.mod) : mod;
    if (desk && !o.layer) {
      const fx = o.x || 0, fy = o.y || 0, fn = typeof desk === 'function' ? desk : null;
      if (!fn) deskFallback(g, fx, fy, scale, facing, 'chair');
      o.between = gg => { if (!fn) return deskFallback(gg, fx, fy, scale, facing, 'desk'); gg.save(); try { return fn(gg, { x: fx, y: fy, scale, facing, seat: SEAT.h * scale, top: SEAT.desk * scale, dx: SEAT.dx * scale }); } finally { gg.restore(); } };
    }
    if (part === 'arms') return person(g, ch, Object.assign(o, { layer: 'arms' }));
    if (part === 'body') { person(g, ch, Object.assign({}, o, { layer: 'back' })); return person(g, ch, Object.assign(o, { layer: 'body' })); }
    return person(g, ch, o);
  }
  // classSitter(opts) -> the function a set takes as `sitter` (kit/sets.js: classroom, bedroom): it seats a child at each
  // desk (the boy at the desk marked `boy`), the body before the desk and the arms after it. opts = classKid's (look,
  // laugh, t ...) plus each(desk, id) -> more options for that child, or false for an empty desk.
  function classSitter(opts) {
    opts = opts || {};
    return function (g, desk) {
      const id = desk.boy ? 'boy' : (desk.i | 0), extra = typeof opts.each === 'function' ? opts.each(desk, id) : null;
      if (extra === false) return null;
      const o = Object.assign({}, opts, extra, { desk }); delete o.each;
      classKid(g, id, Object.assign({}, o, { part: 'body' }));
      return function (g2) { classKid(g2 || g, id, Object.assign({}, o, { part: 'arms' })); };
    };
  }

  // ================================================================== Ellie at six in the bottom bunk
  // BUNK: what she needs from the bunk-bed set, px at figure scale 1 (x scale): her back lies `back` above the mattress
  // line; the underside of the slats `best` above the mattress line is a comfortable knee (she reaches `min` to `max`).
  const BUNK = { back: 30, min: 120, best: 170, max: 196, hip: .97 * BASE.ellie6.leg + BASE.ellie6.ankle, head: BASE.ellie6.torso + BASE.ellie6.neck + BASE.ellie6.head * .5, arm: BASE.ellie6.arm * 1.12 };
  function bedFallback(g, x, y, s, facing, slatY) {   // plain stand-ins: the bunk bed is Sets'
    g.save(); g.translate(x, y); g.scale((facing < 0 ? -1 : 1) * s, s); const w = LW * .8 / s, sy = (slatY - y) / s;
    union(g, [pRR(-330, sy - 46, 600, 34, 6)], TOK.plumDeep, w, TOK.line);                              // the top bunk's mattress
    for (let i = 0; i < 10; i++) union(g, [pRR(-318 + i * 60, sy - 12, 38, 12, 2)], TOK.plumPale, w, TOK.line);   // its slats, end on
    union(g, [pRR(-330, 0, 600, 40, 8)], TOK.plumPale, w, TOK.line);                                    // her mattress
    union(g, [pBlob([[-BUNK.head - 74, 2], [-BUNK.head - 62, -18], [-BUNK.head - 6, -24], [-BUNK.head + 48, -16], [-BUNK.head + 56, 2]])], TOK.cream, w, TOK.ink);    // the pillow
    g.restore();
  }
  function ellieBunk(g, o) {
    o = Object.assign({}, o);
    const R = o.room;   // the anchors of kit/sets.js's bunkRoom: her mattress line, the slats' underside, the heel's and the hand's slat
    if (R && R.bottom) { const num = v => typeof v === 'number' ? v : v && v.y;
      o = Object.assign({ y: num(R.bottom), headX: R.bottom.head && R.bottom.head.x, scale: typeof R.bottom.s === 'number' ? R.bottom.s : undefined, slatY: R.slatLine != null ? num(R.slatLine) : R.heel && R.heel.y, heelX: R.heel && R.heel.x, slatX: R.hand && R.hand.x }, o); }
    const ch = spec('ellie6'), s = o.scale == null ? 1 : o.scale, facing = (o.facing || 1) < 0 ? -1 : 1, y = o.y || 0, L = ch.leg;
    const x = o.x != null ? o.x : o.headX != null ? o.headX + facing * BUNK.head * s : 0;
    const slatY = o.slatY != null ? o.slatY : y - BUNK.best * s, axisY = y - BUNK.back * s;
    const pose = { rest: 'e2_bunk_rest', knock: 'e2_bunk_knock', reach: 'e2_bunk_reach', slip: 'e2_bunk_slip', asleep: 'e2_bunk_asleep' }[o.pose || 'rest'] || o.pose;
    const tp = o.knock != null ? twoTaps(o.knock, o.knockGap) : null;
    const po = { pose: tp ? 'e2_bunk_knock' : pose, t: o.t, drawing: tp ? tp.drawing : o.drawing, offset: o.offset };
    const k = pick(po.pose, po).key || {};
    if (o.bed) bedFallback(g, x, y, s, facing, slatY);
    // the slats' underside in her own units: +x off the mattress. The near foot's sole goes flat to it (the knee takes up
    // the difference); a slat out of reach is not touched
    const Xs = (axisY - slatY) / s, lift = k.knock === 1 ? 20 : 0, mod = Object.assign({}, o.mod);
    let reach = true;
    if ((k.lB || {}).a < -45) {
      // along the bed the heel goes to opts.heelX (default: a little headward of her hip, the knee over her middle)
      const dy = o.heelX != null ? clamp(facing * (o.heelX - x) / s - .16 * ch.shoe, -.5 * L, .8 * L) : -.22 * L;
      const ax = Xs - ch.ankle - lift, mx = Math.sqrt(Math.max(0, (.965 * L) * (.965 * L) - dy * dy));
      reach = ax <= mx + .5;
      mod.lB = Object.assign({ f: [Math.min(ax, mx) / L, -.97 + dy / L] }, mod.lB);
    }
    // the hand on a slat: opts.slatX = the slat's page x (default: over her shoulder); a key's slip drops it
    const H = ch.hand, hx = o.slatX != null ? o.slatX : x - facing * (ch.torso * .82 + 26) * s;
    const handPage = [hx, slatY + (.36 * H + (k.slip || 0) * 9) * s];
    const base = { x: 0, y: BUNK.hip * s, scale: s, pose: po.pose, drawing: pick(po.pose, po).i, mod, lw: lwFor(o, s), expr: o.expr };
    if ((k.aB || {}).at === 'aim') base.aimB = [axisY - handPage[1], facing * (handPage[0] - x)];
    const P = callSpace(g);
    g.save(); g.translate(x, axisY); if (facing < 0) g.scale(-1, 1); g.rotate(-Math.PI / 2);
    const info = POPP.figure(g, ch, base), kk = keyOf(base, info);
    hairOver(g, headFrameK(info, kk), ch, base.lw * devScale(g.getTransform()));
    g.restore();
    const out = {}; for (const key in info) { const v = info[key]; out[key] = Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' ? P(v) : v; }
    // the heel: under the ankle's far side, on the slats when the sole is down
    const up = (k.lB || {}).a < -45, contact = up && reach && !lift;
    if (up) { out.heel = [out.footB[0] + facing * .16 * ch.shoe * s, contact ? slatY : out.footB[1] - ch.ankle * s]; out.sole = [out.footB[0] - facing * .1 * ch.shoe * s, out.heel[1]]; }
    out.contact = contact; out.hit = !!(tp && tp.hit && contact); out.reach = reach; out.slatY = slatY; out.mattressY = y;
    if ((k.aB || {}).at === 'aim') out.slatHand = [handPage[0], slatY];
    if (tp) out.knock = tp;
    return out;
  }

  // ================================================================== the boy's smile, close: gapSmile(g, {x, y, w, open, gap})
  function gapSmile(g, o) {
    o = o || {};
    if (o.gapTo) {   // size and place the smile so its gap rect is this rect (bottom of the teeth at gapTo.y + h)
      const R = o.gapTo, op = clamp(o.open == null ? 1 : o.open, 0, 1), th0 = Math.min(.17, .46 * .44 * op), ww = R.h / (th0 * .97);
      o = Object.assign({}, o, { w: ww, gap: R.w / (ww * .15), x: R.x + R.w / 2, y: R.y - .025 * ww }); delete o.gapTo;
    }
    const x = o.x || 0, y = o.y || 0, w = o.w || 400, open = clamp(o.open == null ? 1 : o.open, 0, 1), lw = (o.lw || LW) / w;
    const skin = optTone(o.skin, LOOKS.boySkin, 'gapSmile skin'), tw = .15, gp = clamp(o.gap == null ? .24 : o.gap, 0, .8) * tw;
    const topM = .03, botM = topM + .44 * open, cyT = 2 * (topM + .04), cyB = 2 * (botM + .04), th = Math.min(.17, .46 * (botM - topM));
    g.save(); g.translate(x, y); g.scale(w, w); g.lineCap = 'round'; g.lineJoin = 'round';
    if (o.face) {   // the lower face around it: cheeks, chin, the tip of the nose
      union(g, [pBlob([[-1.02, -.95], [-1.06, -.2], [-.80, .52], [-.30, .92], [.30, .92], [.80, .52], [1.06, -.2], [1.02, -.95]])], skin, lw, TOK.ink);
      line(g, pCurve([[-.13, -.50], [-.06, -.42], [.05, -.42], [.13, -.50]]), lw * .9, TOK.ink);
      line(g, pCurve([[-.20, botM + .30], [0, botM + .35], [.20, botM + .30]]), lw * .8, TOK.soft);
    }
    const mouth = new Path2D(); mouth.moveTo(-.5, -.08); mouth.quadraticCurveTo(0, cyT, .5, -.08); mouth.quadraticCurveTo(0, cyB, -.5, -.08); mouth.closePath();
    if (open > .02) {
      fill(g, mouth, TOK.ink);
      g.save(); g.clip(mouth);
      if (open > .45) fill(g, pEll(0, botM + .05, .26, .16 * open, 0), tongueOf(skin));      // the tongue, no red
      // the top teeth: a band under the lip, the two front ones apart
      const band = new Path2D(); band.moveTo(-.5, -.08); band.quadraticCurveTo(0, cyT, .5, -.08); band.lineTo(.5, -.08 + th); band.quadraticCurveTo(0, cyT + th, -.5, -.08 + th); band.closePath();
      fill(g, band, TOK.line);
      g.save(); g.clip(band);
      g.fillStyle = TOK.ink; g.fillRect(-gp / 2, -.2, gp, .6);
      for (const sx of [-1, 1]) for (const d of [tw, tw + .125, tw + .235, tw + .33]) line(g, pCurve([[sx * (gp / 2 + d), -.2], [sx * (gp / 2 + d), .4]]), lw * .7, TOK.ink);
      g.restore();
      line(g, band, lw * .7, TOK.ink);
      g.restore();
    }
    line(g, mouth, lw * 1.25, TOK.ink);
    for (const sx of [-1, 1]) line(g, pCurve([[sx * .53, -.16], [sx * .57, -.08], [sx * .53, -.01]]), lw, TOK.ink);   // the corners
    g.restore();
    // the gap: from the lip to the teeth's edge at the middle
    const gy0 = topM - .005, gh = th * .97;
    return { gap: { x: x - gp / 2 * w, y: y + gy0 * w, w: gp * w, h: gh * w }, mouth: { x: x - .5 * w, y: y - .08 * w, w, h: (botM + .08) * w }, teeth: gh * w };
  }

  // ================================================================== crowds: flat and small (the choir, the family)
  // one flat person, front on: {x, y (feet), h, body, skin, hair, cut, child, sing 0|1|2, tilt, collar, legs (a colour: a
  // top over two legs; without it a robe to the floor), skirt, arms 'down' | 'clap' (beat 0|1)}
  function mini(g, m, lw) {
    const h = m.h, hd = h * (m.child ? .215 : .158), rx = hd * .43, ry = hd * .5, sh = h * (m.child ? .15 : .145), top = m.y - h, cx = m.x, cy = top + ry + hd * .02, shY = top + hd * 1.08;
    g.save(); g.translate(m.x, m.y); g.rotate((m.tilt || 0) * D2R); g.translate(-m.x, -m.y); g.lineCap = 'round'; g.lineJoin = 'round';
    const hair = m.hair, ink = TOK.ink;
    if (m.cut === 'long' || m.cut === 'bob') union(g, [pBlob([[cx - rx * 1.2, cy - ry * .2], [cx - rx * .9, cy - ry * 1.08], [cx, cy - ry * 1.22], [cx + rx * .9, cy - ry * 1.08], [cx + rx * 1.2, cy - ry * .2],
      [cx + rx * 1.26, cy + ry * (m.cut === 'long' ? 1.5 : .78)], [cx + rx * .6, cy + ry * (m.cut === 'long' ? 1.7 : .95)], [cx - rx * .6, cy + ry * (m.cut === 'long' ? 1.7 : .95)], [cx - rx * 1.26, cy + ry * (m.cut === 'long' ? 1.5 : .78)]])], hair, lw, ink);
    if (m.cut === 'bun' || m.cut === 'knot') union(g, [pCirc(cx + (m.cut === 'knot' ? rx * .2 : 0), cy - ry * 1.28, rx * .46)], hair, lw, ink);
    if (m.cut === 'sprout') union(g, [pBlob([[cx - rx * .16, cy - ry * 1.0], [cx - rx * .62, cy - ry * 1.6, 1], [cx - rx * .12, cy - ry * 1.42], [cx, cy - ry * 1.86, 1], [cx + rx * .12, cy - ry * 1.42], [cx + rx * .62, cy - ry * 1.6, 1], [cx + rx * .16, cy - ry * 1.0]])], hair, lw, ink);
    // the body: a soft bell from the shoulders to the floor; the neck; a collar
    const hipY = m.y - h * (m.child ? .40 : .47);
    let bell = pBlob([[cx - sh, shY + h * .035], [cx - sh * .5, shY - h * .004], [cx + sh * .5, shY - h * .004], [cx + sh, shY + h * .035], [cx + sh * 1.12, m.y - h * .32], [cx + sh * 1.0, m.y, 1], [cx - sh * 1.0, m.y, 1], [cx - sh * 1.12, m.y - h * .32]]);
    if (m.legs) {
      const lw2 = sh * .5, lx = sh * .44, ly = hipY - h * .03, lh = m.y - ly - h * .014, hemY = hipY + h * (m.skirt ? .17 : .03);
      union(g, [pRR(cx - lx - lw2 / 2, ly, lw2, lh, lw2 * .2), pRR(cx + lx - lw2 / 2, ly, lw2, lh, lw2 * .2)], m.legs, lw, ink);
      union(g, [pRR(cx - lx - lw2 * .66, m.y - h * .03, lw2 * 1.32, h * .03, h * .012), pRR(cx + lx - lw2 * .66, m.y - h * .03, lw2 * 1.32, h * .03, h * .012)], ink, 0);
      bell = pBlob([[cx - sh, shY + h * .035], [cx - sh * .5, shY - h * .004], [cx + sh * .5, shY - h * .004], [cx + sh, shY + h * .035], [cx + sh * 1.05, hipY - h * .1], [cx + sh * (m.skirt ? 1.16 : 1.02), hemY, 1], [cx - sh * (m.skirt ? 1.16 : 1.02), hemY, 1], [cx - sh * 1.05, hipY - h * .1]]);
    }
    union(g, [bell, pRR(cx - rx * .3, cy + ry * .6, rx * .6, hd * .3, rx * .1)], m.body, lw, ink);
    if (m.arms) {   // sleeves: down at the sides, or the hands together in front (clapping: beat 1 = together)
      const ar = sh * .25, hr = hd * .16;
      for (const sx of [-1, 1]) {
        const a = [cx + sx * sh * .84, shY + h * .065], clap = m.arms === 'clap';
        const b = clap ? [cx + sx * hd * (m.beat ? .16 : .42), shY + h * (m.beat ? .17 : .19)] : [cx + sx * sh * 1.04, hipY - h * .015];
        union(g, [pCaps(a, b, ar, ar * .86)], m.body, lw, ink);
        union(g, [pCirc(b[0] - (clap ? sx * hr * .15 : 0), b[1] + (clap ? -hr * .3 : hr * 1.0), hr)], m.skin, lw, ink);
      }
    }
    fill(g, pRR(cx - rx * .3, cy + ry * .6, rx * .6, hd * .24, rx * .1), m.skin);
    if (m.collar) { const c = new Path2D(); c.moveTo(cx - sh * .46, shY - h * .004); c.lineTo(cx, shY + h * .075); c.lineTo(cx + sh * .46, shY - h * .004); c.closePath(); union(g, [c], m.collar, lw * .8, ink); }
    // the head, the ears, the hair on top
    union(g, [pEll(cx - rx * .98, cy + ry * .08, rx * .16, ry * .2, 0), pEll(cx + rx * .98, cy + ry * .08, rx * .16, ry * .2, 0), pEll(cx, cy, rx, ry, 0)], m.skin, lw, ink);
    if (m.cut === 'bald') { for (const sx of [-1, 1]) union(g, [pBlob([[cx + sx * rx * .96, cy - ry * .42], [cx + sx * rx * 1.16, cy - ry * .1], [cx + sx * rx * 1.0, cy + ry * .16], [cx + sx * rx * .86, cy - ry * .1]])], hair, lw * .7, ink); }
    else {
      const lo = m.cut === 'long' ? -.2 : m.cut === 'bob' ? -.3 : -.42;
      union(g, [pBlob([[cx - rx * 1.04, cy + ry * lo], [cx - rx * .96, cy - ry * .72], [cx, cy - ry * 1.12], [cx + rx * .96, cy - ry * .72], [cx + rx * 1.04, cy + ry * lo],
        [cx + rx * .62, cy - ry * .52], [cx + rx * (m.part || .1), cy - ry * .62], [cx - rx * .5, cy - ry * .46]])], hair, lw * .7, ink);
    }
    // the face: eyes, a singing mouth
    const er = Math.max(.9, hd * .042), ey = cy + ry * .1;
    if (m.sing === 2 && m.shut) for (const sx of [-1, 1]) line(g, pCurve([[cx + sx * rx * .38 - er * 1.6, ey], [cx + sx * rx * .38, ey - er * 1.1], [cx + sx * rx * .38 + er * 1.6, ey]]), lw * .8, ink);
    else for (const sx of [-1, 1]) fill(g, pCirc(cx + sx * rx * .38, ey, er), ink);
    if (m.sing) fill(g, pEll(cx, cy + ry * .56, hd * (m.sing > 1 ? .075 : .055), hd * (m.sing > 1 ? .105 : .06), 0), ink);
    else line(g, pCurve([[cx - rx * .2, cy + ry * .5], [cx, cy + ry * .58], [cx + rx * .2, cy + ry * .5]]), lw * .8, ink);
    g.restore();
    return { x: m.x, y: m.y, h, head: [cx, cy], r: ry };
  }
  const CUTS = ['crop', 'bob', 'bun', 'long', 'crop', 'bob', 'long', 'crop'];
  const DARKS = ['#231a17', '#3b2a22', '#1f1714', '#4a3328', '#2a1d17', TOK.ink];
  // singing on 2s: every person holds each mouth 3 drawings, each on their own count
  const singAt = (t, i) => t == null ? 1 + (i % 2) : 1 + ((Math.floor(t * 12 / 3 + 1e-6) + i * 2 + (i % 3)) % 2);
  const swayAt = (t, i) => t == null ? 0 : [0, 1.6, 0, -1.6][(Math.floor(t * 12 / 5 + 1e-6) + i) % 4];
  function choir(g, o) {
    const x = o.x || 0, y = o.y || 0, w = o.w || 600, h = o.h || 360, rows = o.rows || [6, 7, 6], nr = rows.length;
    const gapAt = o.gap === false ? null : (o.gap || [1, 3]), lw = o.lw || clamp(h / 230, 1.1, 2.4);
    const H = h * .60, step = (h - H - h * .02) / Math.max(1, nr - 1), people = [], out = { people };
    let n = 0;
    for (let r = nr - 1; r >= 0; r--) {   // back row first
      const c = rows[r], sp = Math.min(w / (Math.max.apply(null, rows) + .4), H * .42), x0 = x + w / 2 - sp * (c - 1) / 2, fy = y + h - (r > 0 ? step * r : 0);
      for (let i = 0; i < c; i++, n++) {
        const px = x0 + i * sp, id = r * 7 + i;
        if (gapAt && gapAt[0] === r && gapAt[1] === i) { out.gap = { x: px - sp / 2, y: fy - H, w: sp, h: H * .52 }; out.spot = { x: px, y: fy, h: H }; continue; }
        const sing = o.sing === false ? 0 : singAt(o.t, id);
        people.push(mini(g, { x: px, y: fy, h: H * (.95 + ((id * 7) % 5) * .018), child: 1, body: TOK.slate, collar: TOK.cream, skin: SKINS[(id * 5 + 3) % SKINS.length], hair: (id % 5 === 2) ? '#4a3328' : DARKS[id % DARKS.length],
          cut: CUTS[(id * 3 + r) % CUTS.length], part: ((id % 3) - 1) * .3, sing, shut: id % 4 === 1, tilt: o.sway === false ? 0 : swayAt(o.t, id) * .5 }, lw));
      }
    }
    return out;
  }
  // the family round the cake: three birthdays (variant 0, 1, 2). u = place across the rect (0-1), k = height (1 = an
  // adult); the middle of the rect is left clear for the cake, and the child (Ellie, in burnt) stands beside it
  const FAMILY = [
    [{ u: .10, k: .92, body: 'plumPale', hair: '#cfc6b6', cut: 'bun', arms: 'clap' }, { u: .27, k: 1.0, body: 'slate', legs: 'nightDeep', hair: '#231a17', cut: 'crop', arms: 'down', skin: '#a35a32' },
      { u: .75, k: .95, body: 'moss', hair: 'fam', cut: 'bob', arms: 'clap' }, { u: .91, k: .98, body: 'mossPale', legs: 'mossDeep', hair: '#3b2a22', cut: 'bald', arms: 'down' },
      { u: .635, k: .58, body: 'burnt', legs: 'skin', skirt: 1, hair: 'fam', cut: 'sprout', child: 1, arms: 'clap' }],
    [{ u: .08, k: 1.0, body: 'slate', legs: 'nightDeep', hair: '#231a17', cut: 'crop', arms: 'clap', skin: '#a35a32' }, { u: .235, k: .91, body: 'plumPale', hair: '#cfc6b6', cut: 'bun', arms: 'down' },
      { u: .635, k: .96, body: 'cream', legs: 'plumDeep', skirt: 1, hair: '#2a1d17', cut: 'long', arms: 'down' }, { u: .775, k: .95, body: 'moss', hair: 'fam', cut: 'bob', arms: 'clap' },
      { u: .92, k: .99, body: 'mossPale', legs: 'mossDeep', hair: '#3b2a22', cut: 'bald', arms: 'down' }, { u: .365, k: .64, body: 'burnt', legs: 'skin', skirt: 1, hair: 'fam', cut: 'sprout', child: 1, arms: 'clap' }],
    [{ u: .09, k: .95, body: 'moss', hair: 'fam', cut: 'bob', arms: 'down' }, { u: .255, k: .98, body: 'slatePale', legs: 'nightDeep', hair: '#cfc6b6', cut: 'bald', arms: 'clap' },
      { u: .76, k: .90, body: 'plumPale', hair: '#cfc6b6', cut: 'bun', arms: 'clap' }, { u: .91, k: 1.0, body: 'slate', legs: 'nightDeep', hair: '#231a17', cut: 'crop', arms: 'down', skin: '#a35a32' },
      { u: .63, k: .72, body: 'burnt', legs: 'skin', skirt: 1, hair: 'fam', cut: 'knot', child: 1, arms: 'clap' }]
  ];
  const NORA_U = [.44, .50, .44];   // a free place by the cake in each (where a sixth could stand)
  function cakeFallback(g, x, y, w, n) {   // a plain cake (the cake is Research's): cream, a plum band, candles with pale flames
    const lw = clamp(w / 70, 1, 2.4), hh = w * .34;
    union(g, [pRR(x - w * .62, y - w * .05, w * 1.24, w * .09, w * .04)], TOK.plumPale, lw, TOK.ink);
    union(g, [pRR(x - w / 2, y - w * .05 - hh, w, hh, w * .06)], TOK.cream, lw, TOK.ink);
    g.save(); g.fillStyle = TOK.plumDeep; g.fillRect(x - w / 2 + lw, y - w * .05 - hh * .5, w - lw * 2, hh * .16); g.restore();
    for (let i = 0; i < n; i++) { const cx = x - w * .36 + i * (w * .72 / Math.max(1, n - 1)), ty = y - w * .05 - hh;
      union(g, [pRR(cx - w * .018, ty - w * .2, w * .036, w * .2, 1)], TOK.slatePale, lw * .7, TOK.ink);
      union(g, [pBlob([[cx, ty - w * .32, 1], [cx + w * .035, ty - w * .24], [cx, ty - w * .2], [cx - w * .035, ty - w * .24]])], TOK.paper, lw * .7, TOK.ink); }
  }
  function family(g, o) {
    const x = o.x || 0, y = o.y || 0, w = o.w || 700, h = o.h || 420, v = (((o.variant | 0) % 3) + 3) % 3, list = FAMILY[v], fam = familyLook();
    const floor = o.floor != null ? o.floor : y + h, A = (floor - y) * .97, lw = o.lw || clamp(A / 200, 1.1, 2.6), people = [];
    const tableY = o.tableY != null ? o.tableY : floor - (floor - y) * .34;   // y + .66 h when the feet are on the rect's foot: kit/sets.js's table top
    const order = list.map((m, i) => [m, i]).sort((a, b) => a[0].k - b[0].k < 0 ? 1 : -1);   // tall ones first (behind)
    for (const [m, i] of order) {
      if (m.child && o.ellie === false) continue;
      const skin = m.skin || fam.skin, beat = o.t == null ? i % 2 : (Math.floor(o.t * 12 / 3 + 1e-6) + i) % 2;
      people.push(mini(g, { x: x + m.u * w, y: floor, h: A * m.k, child: m.child, body: TOK[m.body], skin, legs: m.legs === 'skin' ? skin : m.legs ? TOK[m.legs] : null, skirt: m.skirt,
        arms: o.arms === false ? null : o.sing === false ? (m.arms && 'down') : m.arms, beat,
        hair: m.hair === 'fam' ? fam.hair : m.hair, cut: m.cut, part: (i % 3 - 1) * .3, collar: m.body === 'slate' ? TOK.cream : null,
        sing: o.sing === false ? 0 : singAt(o.t, i + v), shut: i % 3 === 1, tilt: o.sway === false ? 0 : swayAt(o.t, i + v) }, lw));
    }
    const out = { people, spot: { x: x + NORA_U[v] * w, y: floor, h: A * [.72, .80, 1.0][v] }, table: { x: x + w * .04, y: tableY, w: w * .92, h: floor - tableY }, cakeAt: [x + w * .5, tableY], cakeW: w * .2, floor, adult: A };
    if (o.table) { union(g, [pRR(out.table.x, tableY, out.table.w, A * .07, 4)], TOK.plumPale, lw, TOK.line);
      g.save(); g.fillStyle = TOK.plumDeep; g.fillRect(out.table.x + w * .03, tableY + A * .07, out.table.w - w * .06, floor - tableY - A * .07); g.restore(); }
    if (typeof o.cake === 'function') o.cake(g, { x: out.cakeAt[0], y: tableY, w: out.cakeW, candles: o.candles || [3, 4, 5][v] });
    else if (o.cake) cakeFallback(g, out.cakeAt[0], tableY, out.cakeW, o.candles || [3, 4, 5][v]);
    return out;
  }
  function crowd(g, o) { o = o || {}; g.save(); const r = o.kind === 'family' ? family(g, o) : choir(g, o); g.restore(); return r; }

  // ================================================================== hands, large (the close-ups)
  // One hand, three ages, always seen from the BACK with the fingers up: the baby's, Ellie's at six, Ellie's grown. Units =
  // the hand's width across the knuckles; origin = the middle of the knuckle line; +y down to the wrist.
  //   fl finger lengths (index, middle, ring, little), fr finger radius, palm = knuckles to wrist, wrist = half width
  const HAND = {
    baby: { fl: [.50, .56, .52, .40], fr: .116, palm: .74, wrist: .37, thumb: .34 },
    six: { fl: [.70, .78, .72, .56], fr: .108, palm: .92, wrist: .31, thumb: .44 },
    grown: { fl: [.90, 1.0, .93, .72], fr: .098, palm: 1.06, wrist: .285, thumb: .56 }
  };
  const FBX = [-.36, -.12, .12, .36], FBY = [.02, -.03, -.01, .06];
  // backHand(g, h): h = {x, y (the knuckles' middle, page px), s (width px), age, len [4] (each finger's visible length, in
  // widths; shorter than its own length = folded away over an edge there), splay (deg between fingers), rot (deg), flip
  // (the thumb on the right), thumbA (deg; -90 = up), arm (the forearm's length in widths), sleeve (colour | null), lw}
  function backHand(g, h) {
    const A = HAND[h.age] || HAND.six, s = h.s, w = (h.lw || LW) / s, skin = h.skin, ink = TOK.ink, sp = (h.splay || 0) * D2R;
    g.save(); g.translate(h.x, h.y); g.rotate((h.rot || 0) * D2R); g.scale(h.flip ? -s : s, s); g.lineCap = 'round'; g.lineJoin = 'round';
    const arm = h.arm == null ? 2.2 : h.arm, pw = A.wrist;
    const parts = [];
    // the forearm, the back of the hand, the thumb
    parts.push(pBlob([[-pw, A.palm - .1], [pw, A.palm - .1], [pw * 1.12, A.palm + arm * .5], [pw * 1.2, A.palm + arm, 1], [-pw * 1.2, A.palm + arm, 1], [-pw * 1.12, A.palm + arm * .5]]));
    parts.push(pBlob([[-.50, .07], [-.34, -.05], [-.10, -.10], [.14, -.08], [.36, -.02], [.50, .11], [.47, A.palm * .5], [pw + .03, A.palm], [-(pw + .03), A.palm], [-.50, A.palm * .5]]));
    const ta = (h.thumbA == null ? -108 : h.thumbA) * D2R, tb = [-.43, A.palm * .56], tm = [tb[0] + Math.cos(ta - .25) * A.thumb * .55, tb[1] + Math.sin(ta - .25) * A.thumb * .55],
      tt = [tm[0] + Math.cos(ta + .2) * A.thumb * .5, tm[1] + Math.sin(ta + .2) * A.thumb * .5];
    parts.push(pCaps(tb, tm, A.fr * 1.5, A.fr * 1.22), pCaps(tm, tt, A.fr * 1.22, A.fr * 1.08));
    // the fingers
    const tips = [];
    for (let i = 0; i < 4; i++) {
      const L = Math.max(.02, Math.min(A.fl[i], h.len ? h.len[i] : A.fl[i])), a = -Math.PI / 2 + sp * (i - 1.5), b = [FBX[i], FBY[i] + .05], t = [b[0] + Math.cos(a) * L, b[1] + Math.sin(a) * L];
      parts.push(pCaps(b, t, A.fr * 1.04, A.fr * .95)); tips.push({ b, t, a, L, folded: L < A.fl[i] - .02 });
    }
    union(g, parts, skin, w, ink);
    // marks: a fold at each folded finger, a nail on each open one, the knuckles (dimples on the baby), the wrist
    for (let i = 0; i < 4; i++) {
      const f = tips[i], c = Math.cos(f.a), sn = Math.sin(f.a), n = [-sn, c], r = A.fr;
      if (f.folded) { if (f.L > r * 1.6) line(g, pCurve([[f.t[0] - n[0] * r * .62 - c * r * .5, f.t[1] - n[1] * r * .62 - sn * r * .5], [f.t[0] - c * r * .78, f.t[1] - sn * r * .78], [f.t[0] + n[0] * r * .62 - c * r * .5, f.t[1] + n[1] * r * .62 - sn * r * .5]]), w * .7, ink); }
      else line(g, pCurve([[f.t[0] - n[0] * r * .52 - c * r * .5, f.t[1] - n[1] * r * .52 - sn * r * .5], [f.t[0] - n[0] * r * .5 + c * r * .25, f.t[1] - n[1] * r * .5 + sn * r * .25], [f.t[0] + c * r * .58, f.t[1] + sn * r * .58],
        [f.t[0] + n[0] * r * .5 + c * r * .25, f.t[1] + n[1] * r * .5 + sn * r * .25], [f.t[0] + n[0] * r * .52 - c * r * .5, f.t[1] + n[1] * r * .52 - sn * r * .5]]), w * .6, ink);
      if (h.age === 'baby') fill(g, pCirc(FBX[i], FBY[i] + .16, .017), TOK.soft);
      else line(g, pCurve([[FBX[i] - .055, FBY[i] + .15], [FBX[i], FBY[i] + .115], [FBX[i] + .055, FBY[i] + .15]]), w * .7, ink);
    }
    if (h.age === 'baby') line(g, pCurve([[-pw * .8, A.palm - .03], [0, A.palm + .03], [pw * .8, A.palm - .03]]), w * .7, ink);
    // the sleeve
    if (h.sleeve) {
      const y0 = A.palm + (h.cuff == null ? .34 : h.cuff), e = .07;
      union(g, [pBlob([[-pw * 1.1 - e, y0, 1], [pw * 1.1 + e, y0, 1], [pw * 1.2 + e * 1.6, A.palm + arm + .1, 1], [-pw * 1.2 - e * 1.6, A.palm + arm + .1, 1]])], h.sleeve, w, ink);
      line(g, pCurve([[-pw * 1.1 - e, y0 + .12], [pw * 1.1 + e, y0 + .12]]), w * .8, ink);
      if (h.rib) for (let i = -2; i <= 2; i++) line(g, pCurve([[i * pw * .44, y0 + .02], [i * pw * .44, y0 + .11]]), w * .6, ink);
    }
    g.restore();
  }
  // where the fingers fold when the knuckles sit D (widths) under an edge: each finger shows what is under the edge
  const foldLens = (A, D) => A.fl.map((l, i) => Math.min(l, D + FBY[i] + .05 + (i === 1 ? 0 : -.0)));
  const HOOK = .40;   // hooked: this much of the middle finger shows under the edge (of its length)
  const SLIP = [0, .1, .25, .42, .6, .78, .92, 1];   // slatHand's drawings
  // the little hand on a slat, and slipping off it. (x, y) = where the middle finger meets the slat's lower-front edge...
  function slatHand(g, o) {
    o = o || {};
    const age = HAND[o.age] ? o.age : 'six', A = HAND[age], s = o.s || 300, look = familyLook();
    const slip = o.drawing != null ? SLIP[clamp(o.drawing | 0, 0, SLIP.length - 1)] : clamp(o.slip || 0, 0, 1);
    const a = clamp(slip / .6, 0, 1), b = clamp((slip - .6) / .4, 0, 1), eb = b * b;
    const D = lerp(HOOK * A.fl[1], A.fl[1] + .02, a) - .05 + .03, x = o.x || 0, y = o.y || 0;
    if (o.slat) {
      const r = { x: x - s * 1.7, y: y, w: s * 3.4, h: s * .46 };
      if (typeof o.slat === 'function') { g.save(); o.slat(g, r); g.restore(); }
      else { g.save(); union(g, [pRR(r.x, r.y, r.w, r.h, s * .03)], TOK.plumPale, o.lw || LW, TOK.line); g.restore(); }
    }
    const len = foldLens(A, D + (b > 0 ? .5 : 0)).map((l, i) => b > 0 ? A.fl[i] * (1 - .1 * b) : l);
    const ky = y + D * s + eb * 1.7 * s, kx = x + .12 * s * (o.flip ? -1 : 1) * 0 + eb * .18 * s * (o.flip ? -1 : 1);
    backHand(g, { x: kx, y: ky, s, age, len, splay: lerp(1.5, 4, a) + b * 3, rot: (o.rot || 0) + eb * 9 * (o.flip ? -1 : 1), flip: o.flip, thumbA: lerp(-96, -112, a) - b * 14,
      arm: o.arm, sleeve: optCol(o.sleeve, TOK.burnt, 'slatHand sleeve'), skin: optTone(o.skin, look.skin, 'slatHand skin'), lw: o.lw });
    return { slip, edge: y, knuckles: [kx, ky], off: slip >= .6, gone: slip >= 1 };
  }
  // the baby's fingers curling over a finger: the SAME place and width as slatHand at slip 0 when curl = 1
  function babyHand(g, o) {
    o = o || {};
    const A = HAND.baby, s = o.s || 300, look = familyLook(), x = o.x || 0, y = o.y || 0;
    const steps = [0, .3, .62, .86, 1], curl = o.drawing != null ? steps[clamp(o.drawing | 0, 0, 4)] : clamp(o.curl == null ? 1 : o.curl, 0, 1);
    const D = HOOK * HAND.six.fl[1] - .02;   // the knuckles sit where the six-year-old's do
    if (o.finger) {   // the grown finger it holds (a stand-in for Ellie's: the page may draw its own)
      const r = { x: x - s * 1.5, y: y, w: s * 3.6, h: s * .40 };
      if (typeof o.finger === 'function') { g.save(); o.finger(g, r); g.restore(); }
      else { g.save(); union(g, [pCaps([r.x + r.h / 2, r.y + r.h / 2], [r.x + r.w + s, r.y + r.h / 2], r.h / 2, r.h / 2)], optTone(o.fingerSkin, look.skin, 'babyHand fingerSkin'), o.lw || LW, TOK.ink);
        line(g, pCurve([[r.x + r.h * .16, r.y + r.h * .2], [r.x + r.h * .62, r.y + r.h * .12], [r.x + r.h * .66, r.y + r.h * .5]]), (o.lw || LW) * .6, TOK.ink); g.restore(); }
    }
    const fold = foldLens(A, D), len = A.fl.map((l, i) => lerp(l, Math.min(l, fold[i]), curl));
    backHand(g, { x, y: y + D * s, s, age: 'baby', len, splay: lerp(9, 1.5, curl), rot: o.rot || 0, flip: o.flip, thumbA: lerp(-150, -100, curl), arm: o.arm == null ? 1.6 : o.arm,
      sleeve: optCol(o.sleeve, TOK.cream, 'babyHand sleeve'), cuff: .16, skin: optTone(o.skin, look.skin, 'babyHand skin'), lw: o.lw });
    return { curl, edge: y, knuckles: [x, y + D * s] };
  }
  // the same hand, grown, on the baby's head. (x, y) = the centre of the baby's head (seen from behind), s = the hand's width;
  // p 0 (arriving, open) .. 1 (resting, the fingers round the head)
  function headHand(g, o) {
    o = o || {};
    const A = HAND.grown, s = o.s || 300, look = familyLook(), x = o.x || 0, y = o.y || 0, lw = o.lw || LW, R = .82 * s;
    const steps = [0, .45, .8, 1], p = o.drawing != null ? steps[clamp(o.drawing | 0, 0, 3)] : clamp(o.p == null ? 1 : o.p, 0, 1), q = 1 - p;
    if (o.head !== false) {
      g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
      union(g, [pBlob([[x - R * 1.5, y + R * 2.4, 1], [x - R * 1.32, y + R * 1.2], [x - R * .6, y + R * .74], [x + R * .6, y + R * .74], [x + R * 1.32, y + R * 1.2], [x + R * 1.5, y + R * 2.4, 1]])], TOK.cream, lw, TOK.ink);
      line(g, pCurve([[x - R * .5, y + R * .8], [x + R * .1, y + R * 1.2], [x + R * .9, y + R * 1.0]]), lw * .8, TOK.ink);
      union(g, [pEll(x - R * .98, y + R * .12, R * .13, R * .2, 0), pEll(x + R * .98, y + R * .12, R * .13, R * .2, 0), pEll(x, y, R, R * .97, 0)], optTone(o.babySkin, look.skin, 'headHand babySkin'), lw, TOK.ink);
      line(g, pCurve([[x - R * .1, y - R * .96], [x + R * .08, y - R * 1.2], [x + R * .3, y - R * 1.27], [x + R * .38, y - R * 1.1], [x + R * .22, y - R * 1.04]]), lw * 1.5, look.hair);
      for (const dx of [-.3, .0, .26]) line(g, pCurve([[x + R * dx, y - R * .62], [x + R * (dx + .05), y - R * .42], [x + R * (dx - .02), y - R * .24]]), lw * .6, look.hair);
      g.restore();
    }
    const kx = x + (.10 + q * .34) * s, ky = y + (.34 + q * .5) * s, bend = lerp(1, .86, p);
    backHand(g, { x: kx, y: ky, s, age: 'grown', len: A.fl.map(l => l * bend), splay: lerp(8, 4.5, p), rot: (o.rot == null ? 7 : o.rot) + q * 10, flip: o.flip, thumbA: lerp(-150, -128, p),
      arm: o.arm, sleeve: optCol(o.sleeve, TOK.burnt, 'headHand sleeve'), rib: 1, skin: optTone(o.skin, look.skin, 'headHand skin'), lw });
    return { p, head: [x, y], r: R, knuckles: [kx, ky] };
  }
  // a hand reaching in with a camera (the birthday). (x, y) = the camera's centre, s = the hand's width; from 'right' | 'left'
  // (the side of the frame the arm comes from; the lens looks the other way). The camera is Research's: opts.camera(g,
  // {x, y, w, h, dir}) draws it between the palm and the fingers; without it, a plain one.
  function cameraFallback(g, r, lw) {
    const d = r.dir, cx = r.x, cy = r.y, w = r.w, h = r.h;
    union(g, [pRR(cx - d * w * .5 - w * .16 + (d > 0 ? 0 : 0), cy - h * .22, w * .32, h * .5, h * .05)].concat([pRR(cx - w / 2, cy - h / 2, w, h, h * .12), pRR(cx + d * w * .2 - w * .09, cy - h * .62, w * .18, h * .14, h * .04)]), TOK.ink, lw, TOK.ink);
    union(g, [pRR(cx - d * (w * .5 + w * .2) - w * .08, cy - h * .3, w * .16, h * .66, h * .05)], TOK.soft, lw, TOK.ink);          // the lens barrel, side on
    line(g, pCurve([[cx - w * .36, cy - h * .28], [cx + w * .36, cy - h * .28]]), lw * .8, TOK.slatePale);
    union(g, [pRR(cx - d * w * .3 - w * .07, cy - h * .16, w * .14, h * .12, 2)], TOK.line, lw * .6, TOK.ink);                        // the viewfinder's window
  }
  function cameraHand(g, o) {
    o = o || {};
    const s = o.s || 220, x = o.x || 0, y = o.y || 0, lw = o.lw || LW, from = o.from === 'left' ? -1 : 1, skin = optTone(o.skin, familyLook().skin, 'cameraHand skin'), sleeve = optCol(o.sleeve, TOK.nightDeep, 'cameraHand sleeve');
    const cw = s * 1.5, chh = s * .95, gx = x + from * cw * .34, w = lw;   // the grip: the camera's near end
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    // the arm and the palm, behind the camera
    const ay = y + s * .22, ex = x + from * (cw * .5 + s * (o.arm == null ? 3 : o.arm));
    union(g, [pBlob([[gx + from * s * .30, ay - s * .30], [ex, ay - s * .42, 1], [ex, ay + s * .40, 1], [gx + from * s * .30, ay + s * .34]]),
      pBlob([[gx - from * s * .10, y - s * .44], [gx + from * s * .34, y - s * .40], [gx + from * s * .50, y], [gx + from * s * .40, y + s * .5], [gx - from * s * .12, y + s * .54]])], skin, w, TOK.ink);
    if (sleeve) { const sx = gx + from * s * .86; union(g, [pBlob([[sx, ay - s * .44, 1], [ex + from * 4, ay - s * .52, 1], [ex + from * 4, ay + s * .5, 1], [sx, ay + s * .44, 1]])], sleeve, w, TOK.ink);
      line(g, pCurve([[sx + from * s * .1, ay - s * .44], [sx + from * s * .1, ay + s * .44]]), w * .8, TOK.ink); }
    // the camera
    const r = { x, y, w: cw, h: chh, dir: -from };
    let cr = null;   // any held prop: the callback gets the line weight too, and its own lens / button come back when it gives them
    if (typeof o.camera === 'function') { g.save(); cr = o.camera(g, r, { lw }); g.restore(); } else cameraFallback(g, r, lw);
    const pnt = q => q && (Array.isArray(q) ? [q[0], q[1]] : q.x != null ? [q.x, q.y] : null);
    // the fingers over its near end, the first finger up on the button
    const fr = s * .105, parts = [];
    for (let i = 0; i < 3; i++) { const fy = y - s * .08 + i * s * .215; parts.push(pCaps([gx + from * s * .34, fy + s * .02], [gx - from * s * (.30 - i * .03), fy], fr, fr * .92)); }
    union(g, parts, skin, w, TOK.ink);
    union(g, [pCaps([gx + from * s * .36, y - s * .36], [gx + from * s * .02, y - chh * .5 - fr * .5], fr, fr * .9), pCaps([gx + from * s * .02, y - chh * .5 - fr * .5], [gx - from * s * .2, y - chh * .5 - fr * .2], fr * .9, fr * .86)], skin, w, TOK.ink);
    g.restore();
    return { camera: { x: x - cw / 2, y: y - chh / 2, w: cw, h: chh }, lens: (cr && pnt(cr.lens)) || [x - from * cw * .78, y + chh * .03], dir: -from,
      button: (cr && pnt(cr.button)) || [gx - from * s * .2, y - chh * .5] };
  }

  // ================================================================== register
  C.addCast('ellie', Object.assign({}, BASE.ellie, { skin: LOOKS.skin, hair: { type: 'bun', color: LOOKS.hair } }), ellie);
  C.addCast('ellie6', Object.assign({}, BASE.ellie6, { skin: LOOKS.skin, hair: { type: 'bun', color: LOOKS.hair }, shoes: { type: 'sock', color: LOOKS.skin, shade: LOOKS.skin } }),
    (g, s0, o) => person(g, spec('ellie6'), Object.assign({ pose: 'e2_kid_stand' }, o)));
  C.addCast('boy', spec('boy'), (g, s0, o) => { o = Object.assign({}, o); const seated = (pick(o.pose || 'e2_kid_stand', o).key || {}).seat;
    if (seated) { const sc = o.scale == null ? 1 : o.scale; if (o.seat == null) o.seat = SEAT.h * sc; if (o.table == null) o.table = { h: SEAT.desk * sc, dx: SEAT.dx * sc }; }
    return person(g, spec('boy'), Object.assign({ pose: 'e2_kid_stand' }, o)); });
  C.addCast('baby', { id: 'baby', name: 'The baby', skin: LOOKS.skin, swaddle: TOK.cream }, babyFig);
  C.add('classKid', classKid);
  C.add('classSitter', classSitter);
  C.add('ellieBunk', ellieBunk);
  C.add('gapSmile', gapSmile);
  C.add('crowd', crowd);
  C.add('babyHand', babyHand);
  C.add('slatHand', slatHand);
  C.add('headHand', headHand);
  C.add('cameraHand', cameraHand);
  C.add('twoTaps', twoTaps);
  // the look and the numbers the sets need: familyLook() reads them; familyLook({hair: '#...'}) changes the look for the page
  C.add('familyLook', function (set) {
    if (set) {   // colours: skin and hair take a token or a shared rig tone, the clothes a token; anything else throws
      const v = Object.assign({}, set);
      for (const k of ['skin', 'hair', 'boySkin', 'boyHair']) if (v[k] != null) v[k] = K.tone(v[k], null, 'familyLook ' + k);
      for (const k of ['uniformDark', 'socks', 'shoes', 'slippers']) if (v[k] != null) v[k] = K.col(v[k], null, 'familyLook ' + k);
      Object.assign(LOOKS, v); for (const k in specCache) delete specCache[k];
    }
    return Object.assign({ adultHeight: ADULT_H, seat: Object.assign({}, SEAT), bunk: Object.assign({}, BUNK), kids: KIDS.length, slip: SLIP.slice() }, LOOKS, familyLook());
  });
})(typeof window !== 'undefined' ? window : globalThis);
