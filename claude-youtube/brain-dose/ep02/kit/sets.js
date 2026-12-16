/*!
 * kit/sets.js: the six rooms of Brain Dose Episode 02 and the school desk. Owner: Sets.
 * Sheets: kit/sheets/sets/sets_1_bedroom.png, sets_2_rooms_a.png, sets_3_rooms_b.png, sets_4_guides.png (every anchor
 * drawn over its room), sets_5_row26.png. Adds through POPW.ep02.add only; nothing in POPW or POPP is touched.
 * Deterministic: seeded line wobble, motion only from opts.t (stepped on floor(t * 12)) and the state options.
 * Colours: POPW.ep02.TOK only; no rec red and no ochre in any room. Light is a flat shape. Nothing written anywhere.
 * Needs no other Episode 02 kit file; it looks Machine's phone and phoneStand up at CALL time and draws plain ones if
 * they are not loaded.
 *
 * ---------------------------------------------------------------------------------------------- HOW A SET WORKS
 *   const K = POPW.ep02, cam = EP.camAt(t, [{t, ...K.bedroom.cams.wide}, {t, ...K.bedroom.cams.nora, ease: 'smooth'}]);
 *   const R = K.bedroom(g, {x: cam.x, y: cam.y, scale: cam.scale, lw: K.LW * cam.scale, t: fl12(t), ...states});
 *   ... draw the cast on R.anchors (page px) ...
 *   R.front();                                    // whatever stands in front of the cast (see each room)
 * Every set is drawn for a 1920 x 1080 frame at scale 1 and to its edges (pans and pushes stay inside it).
 *   opts   x, y, scale (the camera), lw (default max(1.15, 2.75 * scale); at a push pass lw: K.LW * Math.pow(scale, .6)
 *          so the set's lines stay near the figures' 3-4 px: K.LW x scale makes them 22 px at z 8), t (seconds), seed, wobble (0 = ruled lines),
 *          fill: false (no field), clip: false, draw: false (anchors only), plus the room's states below.
 *   ->     {name, bg, ink, floorY (page px), scale, anchors (page px), cams (set px), state, hasFront (the room has a
 *          front()), front(g?)}
 *   static K.<set>.cams (frozen, set px: {px, py, z} for EP.camAt / EP.frameIn), K.<set>.floorY (set px),
 *          K.<set>.field, K.<set>.ink, K.<set>.at(opts) -> the same result with nothing drawn (anchors before drawing).
 * Anchors are in PAGE px (x + X * scale): points {x, y}, rects {x, y, w, h}, lines {x0, x1, y}. All numbers below are
 * SET px (scale 1).
 *   Each room's marks below are read at R.anchors.marks (e.g. R.anchors.marks.up).
 *   A mark  {x, y (feet), s, facing, h}: s = the figure scale to draw a person at there (POPP.ep02.SCALE.adult x the
 *           set's scale = .93 at scale 1; children's specs are smaller at the same scale); h = the standing height the
 *           room was sized for (568 adult, 454 nora12, 409 nora10, 341 ellie6: SCALE x 568).
 *   A seat  {x, y (seat top), floor, facing, s, h}: pass it as POPP's `seat` option (pelvis on y, feet to floor).
 *
 * ---------------------------------------------------------------------------------------------- bedroom (night, cream line)
 * Nora's bedroom at 2 a.m., the master "One chair. One person.". Left: the window with a vertical-slat blind over an
 * empty floor (the desks come here). Centre: the chair facing right, the phone on its stand (a light tripod), a rug
 * (the one lit patch of floor). Right, against the wall: the bedside table, the bed (head at the left, a dark space
 * under it, the duvet down to the floor, off the right edge), a shelf with books and the desk fan. floorY 930; the
 * furniture against the wall stands on y 836.
 *   opts   desks   0 none | n: the first n desks stand (a fraction = the next one part-way in from the left edge) |
 *                  true: all 9 | [u0..u8]: each slot's own slide 0-1. Slot 0 is the boy's desk (row 3: desks: 0 -> 1).
 *                  Order: second row (lanes A B C), then the row nearest her, then the row at the left edge.
 *          retract 0-1: the desks leave, the nearest to the bed first: they slide right BEHIND her chair, shrink to .4,
 *                  pass behind the bedside table, cross the dark under the bed and go behind the hanging duvet.
 *          sitter  (g, desk) => after?: called for each desk between its chair and its desk, in page px (desk = an
 *                  entry of anchors.desks); may return a function(g) drawn after the desk (arms on the lid):
 *                  sitter: (g, d) => { C.classKid(g, i, {seat: d.seat, table: {top: d.top.y}, scale: d.fs, ...}); ... }
 *          bus     0-1: a bus passes: a band of slats lit (nightLit) crosses the blind left to right, its stripes
 *                  cross the floor under the window the other way (busFloor: false = blind only). Off at 0, 1, null.
 *          fan     false = still. Else the blades step 40 degrees a drawing: 9 drawings a turn, and the bent blade
 *                  TICKS on the first drawing of each turn (two marks by the cage; result.state.fanTick is true
 *                  on that drawing: every 0.75 s). K.fanTick(t, on) -> {d, a, tick, period} for the sound cue.
 *          phone   'stand' (default) | 'pillow' | false. Drawn by Machine's K.phone(g, x, y, .9, {rot, t, ...phoneOpts})
 *                  (phoneOpts: its screen and states) with K.phoneStand as the stand's head; plain ones if those are
 *                  not loaded. phoneFn(g, {x, y, s, rot, on, bottom}) draws it yourself (page px; x, y = its centre).
 *                  When the set draws K.phone itself, that phone's own anchors (send, del, recDot, dot, trace, bin,
 *                  screen, corners ...: whatever its screen returns, page px) are added to anchors.phone and to
 *                  anchors.standPhone / pillowPhone (the one drawn): aim bed_tap at R.anchors.phone.send.
 *          rug     false = no rug.
 *   front() redraws the desks' front halves (only when no sitter callback was given and nothing retracts).
 *   anchors chair {860, 770, floor 930, facing 1} (seat top 160 above the floor); chairBack {774, 592};
 *           stand {1150, 596, floor 930} (the cradle: the phone's bottom edge; her eye line seated is about y 545);
 *           standPhone {1150, 551, s .9, rot 0, bottom {1150, 596}} and pillowPhone {1442.7, 583, s .9, rot -0.3, bottom
 *           {1456, 626}}: the phone's two places (centre, Machine's phone scale, lean); phone = the one in use, or null;
 *           pillow rect {1404, 620, 142 x 48}; bedSeat {1686, 656, floor 862, facing -1} (the bed's edge, on the duvet,
 *           beside the pillow); bedTop line y 664 from x 1394; bedside {1271, 646, w 138} (the table top: the machine
 *           stands here, base centre; 411 px from the chair seat: she leans and reaches, its arm does the rest);
 *           window rect {262, 150, 396 x 416}; blind rect {282, 170, 356 x 344}; slats[9] {x, y 190, w 33.1, h 324, lit}
 *           (vertical, hanging from the head rail: a row of them is a row of teeth); slatGap rect {470.6, 190, 19 x 324}
 *           (the one wide gap, between slats 4 and 5; the other gaps are 5; the bead chain is broken there and slat 5
 *           hangs askew); slatEnds {480.1, 514} (the gap at the slats' lower ends); slatPair rect {437.4, 418, 81.2 x 96}
 *           (the two slat ends and the gap: slat 33, gap 19, slat 29);
 *           underBed rect {1410, 742, 236 x 94}; fan {1704, 312, r 50}; shelf {1500, 396, w 290};
 *           empty rect {40, 822, 790 x 138} (the floor behind her); deskSlots[9] and desks[] (those standing now):
 *           {i, row, lane, x, y, s, fs, u, vis, boy, seat {x, y, floor, facing}, top {x, y, w}, topNear, topFront,
 *           back, under}. Slots: rows x 306 (second row; slot 0, the boy's: seat {306, 820}, top {411, 744, w 128}),
 *           556 (nearest her), 56; lanes A y 930 s 1, B y 890 s .93 (x - 78), C y 852 s .86 (x - 156).
 *           A sitter's figure scale is desk.fs (= .93 x desk.s x the set's scale).
 *   marks   nora = chair; bed = bedSeat; up {988, 930} (standing by the chair: where e2_n28_rise ends, its info.next);
 *           byBed {1580, 880, facing -1};
 *           room {520, 930} (the empty floor); row26 {1380, 930, facing -1}.
 *   cams    wide {960, 540, 1}; behind {700, 640, 1.5} (her and the floor behind her: row 3); nora {1010, 640, 1.7}
 *           (medium: chair, stand, bedside table, pillow); close {1010, 570, 3}; class {520, 640, 1.45};
 *           desk {400, 770, 3.2} (the boy's desk, close: rows 8, 12); slats {480, 440, 5}; gap {480, 484, 10} (match
 *           with the tooth gap: two slat ends and the dark between); bed {1560, 610, 1.9} (the final take);
 *           bedside {1300, 600, 3.2}; fan {1704, 330, 4}; row26 {1180, 620, 1.3}.
 *
 * ---------------------------------------------------------------------------------------------- classroom (moss, ink line)
 * The front of the room is at the right: a wiped blackboard, the door. Three tall windows. 14 desks in five rows face
 * her. floorY 900.
 *   opts   desks (as in the bedroom; default all 14; the order is row by row from the front), sitter (as above).
 *   front() redraws the desks' front halves (when no sitter callback was given): call it if you draw sitters yourself.
 *   anchors front = marks.front {1420, 900, facing -1, h 454} (Nora at twelve); desks[row][lane] (row 0 nearest her:
 *           rows x 1016, 766, 516, 266, 16; lanes y 900 s 1 | y 862 s .93 (x - 78) | y 826 s .86 (x - 156); the last
 *           row has two): each as a bedroom desk; boy = desks[1][0] (x 766: seat {766, 790, floor 900}, top
 *           {871, 714, w 128}); list (the desks standing now); board rect {1240, 226, 560 x 330}.
 *   marks   front, nora12 (the same), door {1840, 900}, row26 {1380, 900, facing -1, h 568}.
 *   cams    wide; front {1400, 640, 2}; boy {790, 660, 2.8}; class {560, 640, 1.5}; row2 {700, 650, 2}; row26.
 *
 * ---------------------------------------------------------------------------------------------- ellieKitchen (night, cream line)
 * A kitchen at 2 a.m.: wall cupboards, a window on the night, the counter (kettle, two baby bottles, a rack, the tap,
 * a mug), a cooker, a plain fridge; one hanging lamp throws the only light: a flat cone and its pool on the floor.
 * floorY 930. No options.
 *   anchors ellie = marks.ellie {1215, 930, facing -1} (in the pool); pool {1215, 942, rx 290, ry 46}; lamp {1215, 232};
 *           counter line y 584 (x 0-930); window rect {600, 176, 290 x 300}; fridge rect {1510, 236, 240 x 600}.
 *   cams    wide; ellie {1215, 560, 1.9}; close {1215, 470, 3.2}; hands {1215, 600, 4}.
 *
 * ---------------------------------------------------------------------------------------------- bunkRoom (plum, cream line)
 * The sisters' room, years ago, at night: a bunk bed side-on (heads at the left), the slats' ends under the top
 * mattress, a ladder at the foot, a window with a moon, a child's drawing of a boat, a toy shelf, a rug. floorY 900.
 *   opts   view: 'below' = the slats from underneath, from Ellie's pillow (three planks across, the mattress above;
 *          anchors slats[3] rects, heel {960, 480}, heelSlat, hand {700, 562}; cam `under`). Else the side view:
 *   anchors top {x0 626, x1 1294, y 512, head {700, 512}, h 409} and bottom {.., y 734, head {700, 734}, h 341}: the
 *           mattress lines (lie the sleeper on y, head at head.x); slats[9] rects {640 + 72 i, 556, 50 x 18};
 *           slatLine y 574 (their underside: 160 above the bottom mattress = Family's comfortable knee, 170 x .93);
 *           heel {881, 574} (the underside of slat 3: where her heel knocks) and heelSlat; hand {809, 574} (slat 2) and
 *           handSlat; topPillow {636, 472, 128 x 40}; bottomPillow {636, 694, 128 x 40}; gap rect {626, 574, 668 x 160}
 *           (between the bunks); ladder {1364, 900}; boat rect {1560, 250, 170 x 130}.
 *           C.ellieBunk(g, {x, y: bottom.y, scale: bottom.s, slatY: slatLine.y, slatX: hand.x, ...}).
 *   marks   nora10 = top; ellie6 = bottom; floor {430, 900}.
 *   cams    full {960, 540, 1}; wide {970, 610, 1.35}; slats {890, 652, 3}; top {760, 478, 3.2}; bottom {770, 700, 3.2};
 *           heel {881, 612, 6}; hand {809, 618, 6}; under {960, 540, 1} (for view: 'below').
 *
 * ---------------------------------------------------------------------------------------------- familyKitchen (plum, cream line)
 * The family's kitchen at a birthday, by day: a dresser with plates, a window, bunting and balloons, a doorway at the
 * right, and the table. floorY 950.
 *   opts   variant 0 | 1 | 2 (or year): three birthdays: the bunting, the balloons and the cloth change.
 *   front() draws the TABLE (its cloth, plates, cups, a jug at the far end): the family stand behind it.
 *   anchors table rect {440, 716, 720 x 22}; tableTop line y 716 (x 440-1160; 234 above the floor); cake {800, 716}
 *           (kept clear); group {409, 350, 783 x 567, tableY 716}: Family's crowd rect and table line: C.crowd(g,
 *           {kind: 'family', ...group, variant}) stands the family on y 917 with its adults 550 px tall (the rig
 *           figures' height at .93), its table line on this table top (tableY) and its cake point on `cake`;
 *           nora = steps[0] {1340, 950, facing -1} (at the edge of the group); steps[0..3] (each 58 px further right:
 *           one play of Nora's e2_n28_aside; she steps aside); tickets[0..3] {1262 + 58 i, 950} (where a ticket slips
 *           in beside her, 78 px left of its step);
 *           handIn {984, 610, to {1270, 620}} (a hand enters at the left edge of cam `nora`, over the low end of the
 *           table); door rect {1650, 196, 200 x 624}; window rect {250, 168, 310 x 290}.
 *   marks   nora, aside (= steps[3]), door {1750, 900}, row26 {1380, 950, facing -1}.
 *   cams    wide; table {800, 560, 1.7}; nora {1420, 590, 2.2}; cake {800, 640, 3}; aside {1420, 590, 1.6}; row26.
 *
 * ---------------------------------------------------------------------------------------------- machineSpace (forest, cream line)
 * The machine's own space: a counter across the frame with a lip a ticket can be tucked under, a deeper front below
 * it (the caption band falls on it, plain) and an arched niche behind the machine. floorY = the counter top, 770.
 *   opts   niche: false = no niche (a bare wall).
 *   anchors counter line y 770; machine {960, 770} (its base, in the niche; the niche holds the prop up to about s 4.8:
 *           Machine's prop is 465 px tall at s 5, 565 with its arm at rest, about 640 at `rise`);
 *           aside {470, 770} (where it steps to); console {960, 770, s 1.25} (the karaoke console takes the niche at
 *           K.karaoke scale s x the set's scale: 1.5 sticks out of the arch) and
 *           beside {1480, 770} (or stands beside it); lip line y 806 (the lip is y 770-806); slot rect
 *           {810, 806, 300 x 16} (the dark under the lip in front of the machine) and slotAside {320, 806, 300 x 16};
 *           niche rect {640, 150, 640 x 620}; us {960, 1010} (where a ticket slid towards us ends: the CENTRE of a
 *           K.ticket; a ticket larger than s .6 there runs off the frame, so centre a larger one at y 1080 - 100 s or above);
 *           underCounter {1040, 802} and underCounterAside {550, 802}: the point just below the counter's edge for
 *           Machine's `arm: 'tuck', to` (base x + 80, counter + 32: its own default at s 3.6, in reach from s 3 up;
 *           for facing -1 use base x - 80).
 *   front() redraws the COUNTER (lip, slot and front: everything below y 770) over what was drawn: call it after the
 *           machine in row 29 and the hand and the ticket go down behind the counter. It also cuts the near feet of
 *           the machine's plinth (they dip about 12 x s px below its base: 59 px at s 5) and leaves the counter's top line a hair
 *           bolder, so call it on every frame of that shot or on none. Do not call it when something lies on the
 *           counter's front or comes towards us (the tucked ticket in `slot`, the ticket at `us`).
 *   cams    wide; machine {960, 560, 1.5}; brass {960, 600, 2.4}; slot {960, 800, 3}; aside {720, 560, 1.35}.
 *
 * ---------------------------------------------------------------------------------------------- the desk, the guides
 *   K.desk(g, x, y, s, {part: 'all' | 'back' (the chair) | 'front' (the desk), chair: false, facing 1 | -1, lw, seed})
 *       the small school desk (moss, ink line), the same drawing in the classroom and the bedroom. Origin (x, y): the
 *       floor under the sitter (the seat point); the sitter faces +x. At s 1: x -70..169, 230 high; -> page px
 *       {seat {x, y - 110, floor, facing}, top {x + 105, y - 186, w 128}, topNear {x + 41, y - 180},
 *        topFront {x + 169, y - 191}, back {x - 60, y - 230}, under {x + 110, y - 150}, x0, x1, floor, s, fs}.
 *       g null = anchors only. K.desk.DIM = these numbers. Sized to Family's seated child (familyLook().seat: 118, 198,
 *       44 at figure scale 1 = seat 110, lid 184, near edge 41 ahead here): C.classKid(g, i, {x, y, scale: fs}) sits on
 *       it as it is, and its `desk` callback can draw K.desk(g, x, y, s, {part: 'front'}).
 *   K.setGuides(g, result, {labels, band, safe, size}): a set's anchors, marks, floorY, the caption band and title safe,
 *       drawn over the frame (sheets and staging only).
 *   K.fanTick(t, on) -> {d, a, tick, period .75}: the bedroom fan's drawing and its tick, without drawing.
 *
 * ROW 26: classroom, familyKitchen and bedroom share cams.row26 and marks.row26 (x 1380). Their floors differ on purpose
 * ("the feet adjust to each floor"): 900, 950, 930. Each result's floorY is that floor in page px, level across the frame.
 * To hold one line instead: y: cam.y + (line - K.<set>.floorY) * cam.scale.
 * CAPTION BAND (x 480-1440, y 960-1026 at cams.wide): only flat floor, the rug's edge, the pool of light or the counter
 * front fall in it.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW || !POPW.ep02) throw new Error('ep02/kit/sets.js: load pop_world.js, pop_people.js and ep02_kit.js first');
  const K = POPW.ep02, TOK = K.TOK, TAU = Math.PI * 2, DEG = Math.PI / 180, FW = 1920, FH = 1080;
  const SC = (root.POPP && root.POPP.ep02 && root.POPP.ep02.SCALE) || { adult: 0.93, nora12: 0.80, nora10: 0.72, ellie6: 0.60, boy: 0.80 };
  const ADULT = SC.adult, ADULT_H = 568;   // POPP's sam at .93 is 568 px from the floor to the top of the head: the furniture is sized to it
  const hOf = id => (!id || id === 'adult') ? ADULT_H : Math.round(ADULT_H * (SC[id] || 1));   // SCALE gives a child's HEIGHT as a fraction of the adult's

  // ------------------------------------------------------------------ helpers
  const D2 = t => Math.floor((+t || 0) * 12 + 1e-6);
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const lerp = (a, b, u) => a + (b - a) * u;
  function rng(seed) {
    let a = (seed | 0) ^ 0x9E3779B9;
    return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function deepFreeze(o) { for (const k in o) if (o[k] && typeof o[k] === 'object') deepFreeze(o[k]); return Object.freeze(o); }
  const copy = o => JSON.parse(JSON.stringify(o));
  // a pen whose straight lines bow a little, seeded, so the line feels drawn and never swims
  function mkPen(g, seed, wob) {
    const r = rng(seed), w = wob == null ? 1 : wob;
    const P = {
      to(x1, y1, x2, y2) { const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, b = (r() - 0.5) * 2 * Math.min(L * 0.006, 2.4) * w; g.quadraticCurveTo((x1 + x2) / 2 - dy / L * b, (y1 + y2) / 2 + dx / L * b, x2, y2); },
      line(x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); P.to(x1, y1, x2, y2); g.stroke(); },
      poly(pts, close, fill, noStroke) {
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) P.to(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
        if (close) { const l = pts[pts.length - 1]; P.to(l[0], l[1], pts[0][0], pts[0][1]); g.closePath(); }
        if (fill) { g.fillStyle = fill; g.fill(); }
        if (!noStroke) g.stroke();
      },
      rect(x, y, w2, h, fill) { P.poly([[x, y], [x + w2, y], [x + w2, y + h], [x, y + h]], true, fill); },
      rrect(x, y, w2, h, rad, fill) { g.beginPath(); g.roundRect(x, y, w2, h, rad); if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); },
      circle(x, y, rad, fill) { g.beginPath(); g.ellipse(x, y, rad * (1 + (r() - 0.5) * 0.03 * w), rad * (1 + (r() - 0.5) * 0.03 * w), 0, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); },
      ellipse(x, y, rx, ry, fill, noStroke) { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (!noStroke) g.stroke(); },
      curve(pts, close, fill, noStroke) {   // a smooth line through the points (quadratic mid-points)
        g.beginPath();
        if (close) {
          const n = pts.length, m = i => [(pts[i % n][0] + pts[(i + 1) % n][0]) / 2, (pts[i % n][1] + pts[(i + 1) % n][1]) / 2];
          const s = m(0); g.moveTo(s[0], s[1]);
          for (let i = 1; i <= n; i++) { const c = pts[i % n], e = m(i); g.quadraticCurveTo(c[0], c[1], e[0], e[1]); }
          g.closePath();
        } else {
          g.moveTo(pts[0][0], pts[0][1]);
          for (let i = 1; i < pts.length - 1; i++) { const c = pts[i], e = i === pts.length - 2 ? pts[i + 1] : [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]; g.quadraticCurveTo(c[0], c[1], e[0], e[1]); }
          if (pts.length === 2) g.lineTo(pts[1][0], pts[1][1]);
        }
        if (fill) { g.fillStyle = fill; g.fill(); }
        if (!noStroke) g.stroke();
      },
    };
    return P;
  }
  const thin = (g, f, fn) => { g.save(); g.lineWidth *= f; fn(); g.restore(); };
  const flat = (g, c, fn) => { g.beginPath(); fn(); g.fillStyle = c; g.fill(); };

  // anchors: set px -> page px. x-like keys move with x, y-like with y, sizes scale; everything else passes through.
  const XK = { x: 1, x0: 1, x1: 1, cx: 1 }, YK = { y: 1, y0: 1, y1: 1, cy: 1, floor: 1, tableY: 1 }, SK = { w: 1, h: 1, r: 1, s: 1, fs: 1, rx: 1, ry: 1 };
  function mapA(a, x, y, k) {
    if (a == null || typeof a !== 'object') return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, x, y, k));
    const o = {};
    for (const key in a) {
      const v = a[key];
      if (typeof v === 'number') o[key] = XK[key] ? x + v * k : YK[key] ? y + v * k : SK[key] ? v * k : v;
      else o[key] = mapA(v, x, y, k);
    }
    return o;
  }

  // ------------------------------------------------------------------ the set framework
  // def: {field, ink, floorY, cams, layout(o, F) -> {anchors, ...state}, back(g, o, F, pen, L, cast), front(g, o, F, pen, L)}
  // pen(id) gives each piece of furniture its own seeded pen, so a state (a desk more, a lit slat) never moves another line.
  function makeSet(name, def) {
    const fn = function (g, opts) {
      const o = Object.assign({}, opts || {});
      const k = o.scale || 1, x = o.x || 0, y = o.y || 0;
      const lwOut = o.lw != null ? o.lw : Math.max(1.15, K.LW * k);
      const F = { name, k, lw: lwOut / k, bg: TOK[def.field], ink: TOK[def.ink], t: +o.t || 0, d: D2(o.t), seed: 9001 + name.length * 37 + (o.seed || 0) * 7919 };
      const L = def.layout(o, F) || { anchors: {} };
      const draws = !!g && o.draw !== false;
      const enter = gg => {
        gg.save(); gg.translate(x, y); gg.scale(k, k);
        if (o.clip !== false) { gg.beginPath(); gg.rect(0, 0, FW, FH); gg.clip(); }
        gg.lineCap = 'round'; gg.lineJoin = 'round'; gg.lineWidth = F.lw; gg.strokeStyle = F.ink; gg.setLineDash([]);
      };
      const penOf = gg => id => mkPen(gg, F.seed + id * 131, o.wobble);
      if (draws) {
        const M0 = g.getTransform();
        // cast(fn, ...args): run a page callback in PAGE px from inside the set (still clipped to the set), for sitters
        const cast = (cb, a) => { g.save(); g.setTransform(M0); g.lineWidth = lwOut; let r; try { r = cb(g, mapA(a, x, y, k)); } finally { g.restore(); } return r; };
        const castAfter = (cb) => { g.save(); g.setTransform(M0); try { cb(g); } finally { g.restore(); } };
        enter(g);
        if (o.fill !== false) { g.fillStyle = F.bg; g.fillRect(0, 0, FW, FH); }
        def.back(g, o, F, penOf(g), L, { cast, castAfter });
        g.restore();
      }
      const res = { name, bg: F.bg, ink: F.ink, floorY: y + def.floorY * k, scale: k, anchors: mapA(L.anchors || {}, x, y, k), cams: copy(def.cams), state: L.state || {}, hasFront: !!def.front };
      res.front = function (g2) {
        const gg = g2 || g; if (!def.front || !gg) return;
        enter(gg); def.front(gg, o, F, penOf(gg), L); gg.restore();
      };
      return res;
    };
    fn.cams = deepFreeze(copy(def.cams)); fn.floorY = def.floorY; fn.field = TOK[def.field]; fn.ink = TOK[def.ink];
    fn.at = opts => fn(null, Object.assign({}, opts || {}, { draw: false }));   // the anchors for these options, nothing drawn
    return fn;
  }
  const mark = (x, y, facing, who) => ({ x, y, s: ADULT, facing: facing || 1, h: hOf(who || 'adult') });
  const ROW26 = deepFreeze({ x: 1380, cam: { px: 1180, py: 620, z: 1.3 } });   // row 26: one mark x and one camera for classroom, familyKitchen and bedroom

  // ================================================================== THE SCHOOL DESK (moss, ink line)
  // Local units at s = 1, origin = the floor under the sitter (the seat point), the sitter facing +x. Sized to Family's
  // seated child (POPP.ep02.familyLook().seat: seat 118 and desk top 198 at figure scale 1, the desk's near edge 44 ahead
  // = 110, 184 and 41 px here, where a figure is drawn at .93): seat top 110 above the floor, lid 180 (near) to 191 (far).
  const DESK = deepFreeze({ seat: { x: 0, y: -110 }, top: { x: 105, y: -186, w: 128 }, topNear: { x: 41, y: -180 }, topFront: { x: 169, y: -191 }, back: { x: -60, y: -230 }, under: { x: 110, y: -150 }, x0: -70, x1: 169, h: 230 });
  function deskDraw(g, o, lw, P) {
    const part = o.part || 'all', ink = TOK.ink;
    g.strokeStyle = ink; g.lineWidth = lw;
    const quad = (pts, fill) => P.poly(pts, true, fill);
    if (part !== 'front' && o.chair !== false) {
      quad([[-55, -100], [-46, -100], [-50, 0], [-59, 0]], TOK.mossDeep);                 // rear leg
      quad([[30, -100], [39, -100], [44, 0], [35, 0]], TOK.mossDeep);                     // front leg
      thin(g, 0.8, () => P.rect(-52, -50, 90, 7, TOK.mossDeep));                         // stretcher
      quad([[-58, -108], [-48, -108], [-56, -224], [-66, -224]], TOK.mossDeep);          // back post
      P.rrect(-70, -230, 17, 66, 7, TOK.moss);                                           // the back board, edge-on
      P.rrect(-62, -110, 110, 13, 5, TOK.moss);                                          // seat
    }
    if (part !== 'back') {
      quad([[61, -152], [70, -152], [66, 0], [57, 0]], TOK.mossDeep);                     // the frame: two legs and a foot rail
      quad([[152, -152], [161, -152], [165, 0], [156, 0]], TOK.mossDeep);
      thin(g, 0.8, () => P.rect(61, -36, 100, 7, TOK.mossDeep));
      quad([[55, -170], [165, -179], [165, -152], [55, -152]], TOK.moss);                 // the book box under the lid
      thin(g, 0.7, () => P.line(63, -161, 157, -167));
      quad([[41, -180], [169, -191], [169, -179], [41, -168]], TOK.mossPale);             // the lid, sloped to the sitter
      thin(g, 0.7, () => { g.beginPath(); g.ellipse(151, -191.5, 6, 2.2, -0.085, 0, TAU); g.fillStyle = TOK.mossDeep; g.fill(); g.stroke(); });   // the inkwell
    }
    return copy(DESK);
  }
  // prop: desk(g, x, y, s, {part 'all' | 'back' (the chair) | 'front' (the desk), chair: false, facing 1 | -1, lw, seed})
  function desk(g, x, y, s, o) {
    o = o || {}; s = s || 1; const f = (o.facing || 1) < 0 ? -1 : 1;
    if (g) {
      g.save(); g.translate(x, y); g.scale(s * f, s); g.lineCap = 'round'; g.lineJoin = 'round';
      deskDraw(g, o, (o.lw != null ? o.lw : K.LW) / s, mkPen(g, 5101 + (o.seed || 0) * 17, o.wobble));
      g.restore();
    }
    const p = q => ({ x: x + q.x * s * f, y: y + q.y * s });
    return { seat: Object.assign(p(DESK.seat), { floor: y, facing: f }), top: Object.assign(p(DESK.top), { w: DESK.top.w * s }), topNear: p(DESK.topNear), topFront: p(DESK.topFront), back: p(DESK.back), under: p(DESK.under),
      x0: x + (f > 0 ? DESK.x0 : -DESK.x1) * s, x1: x + (f > 0 ? DESK.x1 : -DESK.x0) * s, floor: y, s, fs: ADULT * s, facing: f };
  }
  // the desks of a room: which stand, how far each has slid in (from the left edge), and where a retract has taken them
  function deskStates(o, slots, cfg) {
    const n = slots.length, arr = Array.isArray(o.desks) ? o.desks : null, num = arr ? 0 : (o.desks === true ? n : +o.desks || 0), out = [];
    slots.forEach((S, i) => {
      const u = cl01(arr ? arr[i] : num - i); if (u <= 0) return;
      out.push({ i, row: S.row, lane: S.lane, u, x: lerp(-(DESK.x1 + 14) * S.s, S.x, u), y: S.y, s: S.s, vis: 1 });
    });
    const r = cl01(o.retract), T = cfg && cfg.retract;
    if (r > 0 && T) {
      const order = out.slice().sort((a, b) => b.x - a.x), m = order.length, D = 0.45;
      order.forEach((d, j) => {
        const e = cl01(r * (1 + D) - D * (m > 1 ? j / (m - 1) : 0)), q = e * e;
        d.x = lerp(d.x, T.x, q); d.y = lerp(d.y, T.y, Math.min(1, q * 1.8)); d.s = lerp(d.s, T.s, Math.min(1, q * 1.5)); d.vis = d.x < T.hideX ? 1 : 0; d.q = q;
      });
    }
    return out;
  }
  const deskAnchor = (d, boy) => {
    const a = desk(null, d.x, d.y, d.s, {});
    return { i: d.i, row: d.row, lane: d.lane, x: d.x, y: d.y, s: d.s, fs: a.fs, u: d.u, vis: d.vis, facing: 1, boy: !!boy, seat: a.seat, top: a.top, topNear: a.topNear, topFront: a.topFront, back: a.back, under: a.under };
  };
  // draws the desks back to front; opts.sitter(g, deskAnchor in page px) is called between a desk's chair and its desk,
  // and may return a function drawn after the desk (arms on the lid)
  function drawDesks(g, o, F, pen, L, C) {
    const list = L.desks.slice().sort((a, b) => a.y - b.y || a.x - b.x);
    for (const d of list) {
      const one = part => { g.save(); g.translate(d.x, d.y); g.scale(d.s, d.s); deskDraw(g, { part }, F.lw / d.s, pen(700 + d.i * 2 + (part === 'front' ? 1 : 0))); g.restore(); g.strokeStyle = F.ink; g.lineWidth = F.lw; };
      one('back');
      let after = null;
      if (typeof o.sitter === 'function') after = C.cast(o.sitter, L.deskA[d.i]);
      one('front');
      if (typeof after === 'function') C.castAfter(after);
    }
  }
  function frontDesks(g, o, F, pen, L) {   // for a page that draws its sitters itself: the desks again, over their knees
    if (typeof o.sitter === 'function' || !L.desks.length || cl01(o.retract) > 0) return;   // retracting desks pass BEHIND her
    const list = L.desks.slice().sort((a, b) => a.y - b.y || a.x - b.x);
    for (const d of list) { g.save(); g.translate(d.x, d.y); g.scale(d.s, d.s); deskDraw(g, { part: 'front' }, F.lw / d.s, pen(700 + d.i * 2 + 1)); g.restore(); }
  }

  // ================================================================== 1. NORA'S BEDROOM, 2 A.M. (night, cream line)
  const BRW = deepFreeze({ x0: 262, y0: 150, x1: 658, y1: 566, ix0: 282, iy0: 170, ix1: 638, iy1: 546, slatTop: 190, slatBot: 514, n: 9, gap: 5, big: 17, after: 4 });
  function brSlats() {   // nine vertical slats; the one after the wide gap hangs a little askew
    const W = BRW, w = (W.ix1 - W.ix0 - 6 - (W.n - 2) * W.gap - W.big) / W.n, out = [];
    let x = W.ix0 + 3;
    for (let i = 0; i < W.n; i++) {
      const twisted = i === W.after + 1;
      out.push({ i, x: x + (twisted ? 2 : 0), w: w - (twisted ? 4 : 0), y: W.slatTop, h: W.slatBot - W.slatTop, sk: twisted ? 3 : i === W.after ? -1.5 : 0 });
      x += w + (i === W.after ? W.big : W.gap);
    }
    return out;
  }
  const BR_GAP = (() => { const sl = brSlats(), a = sl[BRW.after], b = sl[BRW.after + 1]; return { x: a.x + a.w, w: b.x - a.x - a.w, cx: Math.round(a.x + a.w + (b.x - a.x - a.w) / 2) }; })();
  const BR = deepFreeze({
    floorY: 930, yB: 836, skirt: [780, 800],
    win: BRW,
    shelf: { x0: 1500, x1: 1790, y: 396 }, fan: { x: 1704, y: 312, r: 50 },
    bed: { hx0: 1368, hx1: 1394, htop: 512, top: 664, rail: 716, under: 742 },
    pillow: { x: 1404, y: 620, w: 142, h: 48 }, pillowPhone: { x: 1456, y: 626, rot: -0.3 },
    ns: { x0: 1212, x1: 1330, top: 646 },
    chair: { x: 860, y: 770 }, stand: { x: 1150, y: 596 }, rug: { x: 1005, y: 926, rx: 300, ry: 34 }, bedSeat: { x: 1686, y: 656, floor: 862 },
    rows: [556, 306, 56], lanes: [{ dx: 0, y: 930, s: 1 }, { dx: -78, y: 890, s: 0.93 }, { dx: -156, y: 852, s: 0.86 }],
    order: [[1, 0], [1, 1], [1, 2], [0, 0], [0, 1], [0, 2], [2, 0], [2, 1], [2, 2]],
    retract: { x: 1960, y: 836, s: 0.4, hideX: 1800 },
    cams: {
      wide: { px: 960, py: 540, z: 1 }, behind: { px: 700, py: 640, z: 1.5 }, nora: { px: 1010, py: 640, z: 1.7 }, close: { px: 1010, py: 570, z: 3 },
      class: { px: 520, py: 640, z: 1.45 }, desk: { px: 400, py: 770, z: 3.2 }, slats: { px: BR_GAP.cx, py: 440, z: 5 }, gap: { px: BR_GAP.cx, py: 484, z: 10 },
      bed: { px: 1560, py: 610, z: 1.9 }, bedside: { px: 1300, py: 600, z: 3.2 }, fan: { px: 1704, py: 330, z: 4 }, row26: ROW26.cam,
    },
  });
  const BR_SLOTS = BR.order.map(([row, lane]) => ({ row, lane, x: BR.rows[row] + BR.lanes[lane].dx, y: BR.lanes[lane].y, s: BR.lanes[lane].s }));
  // the fan's drawing: 9 drawings to a turn, one tick a turn (the bent blade)
  function fanTick(t, on) {
    const d = D2(t), run = on !== false && on !== 0;
    return { d, a: run ? (d % 9) * 40 * DEG : 20 * DEG, tick: run && ((d % 9) + 9) % 9 === 0, period: 9 / 12 };
  }
  // a 1 x 1 scratch canvas: the bedroom asks Machine's phone for its anchors here, so .at() and a drawn set agree
  let DRY = null;
  const dryG = () => { if (!DRY && typeof document !== 'undefined') DRY = document.createElement('canvas').getContext('2d'); return DRY; };
  function bedroomLayout(o, F) {
    const W = BR.win, slats = brSlats(), bus = o.bus == null ? null : +o.bus;
    const busOn = bus != null && bus > 0 && bus < 1, busX = busOn ? lerp(W.ix0 - 70, W.ix1 + 70, bus) : null;
    for (const s of slats) s.lit = busOn && Math.abs(s.x + s.w / 2 - busX) < 64;
    const desks = deskStates(o, BR_SLOTS, { retract: BR.retract });
    const deskA = {}; for (const d of desks) deskA[d.i] = deskAnchor(d, d.i === 0);
    const fan = fanTick(o.t, o.fan);
    const a = slats[W.after], b = slats[W.after + 1], gx = a.x + a.w, gw = b.x - gx;
    // the phone's two places, as Machine's phone wants them: its CENTRE, its scale (s 1 = 50 x 100 px) and its lean
    const place = (b, rot, on) => ({ x: b.x + Math.sin(rot) * PHONE_S * 50, y: b.y - Math.cos(rot) * PHONE_S * 50, s: PHONE_S, rot, on, bottom: { x: b.x, y: b.y } });
    const standPhone = place(BR.stand, 0, 'stand'), pillowPhone = place(BR.pillowPhone, BR.pillowPhone.rot, 'pillow');
    const phoneAt = o.phone === 'pillow' ? pillowPhone : o.phone === false ? null : standPhone;
    // the phone's own anchors (send, del, recDot ...) join its place when the set draws it: worked out here, with the same
    // options the drawing uses, so that .at() gives them too (the drawing then only adds what is missing)
    if (phoneAt && typeof o.phoneFn !== 'function' && K.has('phone') && dryG()) {
      try { const pa = K.phone(dryG(), phoneAt.x, phoneAt.y, phoneAt.s, Object.assign({ rot: phoneAt.rot, t: o.t, lw: F && F.lw }, o.phoneOpts || {})); if (pa && typeof pa === 'object') for (const key in pa) if (!(key in phoneAt)) phoneAt[key] = pa[key]; } catch (e) { /* the drawing reports it: state.phoneError */ }
    }
    const chair = { x: BR.chair.x, y: BR.chair.y, floor: BR.floorY, facing: 1, s: ADULT, h: ADULT_H };
    const bedSeat = { x: BR.bedSeat.x, y: BR.bedSeat.y, floor: BR.bedSeat.floor, facing: -1, s: ADULT, h: ADULT_H };
    return {
      slats, busX, desks, deskA, fan, phoneAt,
      state: { fanTick: fan.tick, fanD: fan.d, bus: busOn ? bus : null, desks: desks.length, phone: phoneAt ? phoneAt.on : null },
      anchors: {
        chair, chairBack: { x: BR.chair.x - 86, y: BR.chair.y - 178 }, stand: { x: BR.stand.x, y: BR.stand.y, floor: BR.floorY }, phone: phoneAt, standPhone, pillowPhone,
        pillow: copy(BR.pillow), bedSeat, bedTop: { x0: BR.bed.hx1, x1: FW, y: BR.bed.top },
        bedside: { x: (BR.ns.x0 + BR.ns.x1) / 2, y: BR.ns.top, w: BR.ns.x1 - BR.ns.x0 + 20 },
        window: { x: W.x0, y: W.y0, w: W.x1 - W.x0, h: W.y1 - W.y0 }, blind: { x: W.ix0, y: W.iy0, w: W.ix1 - W.ix0, h: W.slatBot - W.iy0 },
        slats: slats.map(s => ({ x: s.x, y: s.y, w: s.w, h: s.h, lit: s.lit })),
        slatGap: { x: gx, y: W.slatTop, w: gw, h: W.slatBot - W.slatTop }, slatEnds: { x: gx + gw / 2, y: W.slatBot }, slatPair: { x: a.x, y: W.slatBot - 96, w: b.x + b.w - a.x, h: 96 },
        underBed: { x: 1410, y: BR.bed.under, w: 236, h: BR.yB - BR.bed.under }, fan: { x: BR.fan.x, y: BR.fan.y, r: BR.fan.r }, shelf: { x: BR.shelf.x0, y: BR.shelf.y, w: BR.shelf.x1 - BR.shelf.x0 },
        empty: { x: 40, y: BR.lanes[2].y - 30, w: 790, h: BR.floorY - BR.lanes[2].y + 60 },
        deskSlots: BR_SLOTS.map((S, i) => deskAnchor({ i, row: S.row, lane: S.lane, u: 1, x: S.x, y: S.y, s: S.s, vis: 1 }, i === 0)),
        desks: desks.map(d => deskA[d.i]),
        marks: {
          nora: chair, bed: bedSeat, up: mark(BR.chair.x + 128, BR.floorY, 1), byBed: mark(1580, 880, -1), room: mark(520, BR.floorY, 1), row26: mark(ROW26.x, BR.floorY, -1),
        },
      },
    };
  }
  const PHONE_S = 0.9;   // Machine's phone at s 1 is 50 x 100 px: 45 x 90 in the wide
  function phoneFallback(g, lw, ps) {   // a plain small phone, centre origin: ink body, paper screen (until Machine's phone is loaded)
    const w = 50 * ps, h = 100 * ps;
    g.save(); g.lineWidth = lw;
    g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 7 * ps); g.fillStyle = TOK.ink; g.fill(); g.strokeStyle = TOK.line; g.stroke();
    g.beginPath(); g.roundRect(-w / 2 + 5 * ps, -h / 2 + 7 * ps, w - 10 * ps, h - 20 * ps, 3 * ps); g.fillStyle = TOK.paper; g.fill();
    g.restore();
  }
  function bedroomBack(g, o, F, pen, L, C) {
    const bg = F.bg, lw = F.lw, yB = BR.yB, W = BR.win;
    let P = pen(1);
    // the wall meets the floor
    P.line(0, BR.skirt[0], FW, BR.skirt[0]); P.line(0, BR.skirt[1], FW, BR.skirt[1]);
    // ---- the window and its blind (vertical slats: a row of them hangs like a row of teeth; one hangs askew)
    P = pen(2);
    P.rect(W.x0, W.y0, W.x1 - W.x0, W.y1 - W.y0, bg);
    g.fillStyle = TOK.nightDeep; g.fillRect(W.ix0, W.iy0, W.ix1 - W.ix0, W.iy1 - W.iy0);
    for (const s of L.slats) {
      const x0 = s.x, x1 = s.x + s.w, yt = s.y, yb = s.y + s.h, k = s.sk;
      g.beginPath(); g.moveTo(x0, yt); g.lineTo(x1, yt); g.lineTo(x1 + k, yb - 5); g.lineTo(x1 + k - 4, yb); g.lineTo(x0 + k + 4, yb); g.lineTo(x0 + k, yb - 5); g.closePath();
      g.fillStyle = s.lit ? TOK.nightLit : bg; g.fill(); g.stroke();
    }
    thin(g, 0.6, () => {   // the bead chain that links the slat ends (it is broken at the wide gap: that is why the slat hangs askew)
      g.beginPath();
      L.slats.forEach((s, i) => { const cx = s.x + s.w / 2 + s.sk, y = s.y + s.h - 12; if (!i || i === W.after + 1) g.moveTo(cx, y); else { const p = L.slats[i - 1], px = p.x + p.w / 2 + p.sk; g.quadraticCurveTo((px + cx) / 2, y + 7, cx, y); } });
      g.stroke();
    });
    P.rect(W.ix0, W.iy0, W.ix1 - W.ix0, W.slatTop - W.iy0, bg);                         // the head rail
    g.strokeRect(W.ix0, W.iy0, W.ix1 - W.ix0, W.iy1 - W.iy0);
    thin(g, 0.7, () => { P.line(W.ix1 - 9, W.slatTop, W.ix1 - 11, 432); g.beginPath(); g.roundRect(W.ix1 - 15, 432, 8, 22, 3); g.fillStyle = bg; g.fill(); g.stroke(); });   // the wand
    P.rect(W.x0 - 18, W.y1, W.x1 - W.x0 + 36, 16, bg);                                  // the sill
    // ---- the shelf and the fan
    P = pen(3);
    { const S = BR.shelf;
      for (const bx of [S.x0 + 34, S.x1 - 34]) P.poly([[bx, S.y + 12], [bx, S.y + 50], [bx + (bx < 1600 ? 30 : -30), S.y + 12]], true, bg);
      P.rect(S.x0, S.y, S.x1 - S.x0, 12, bg);
      // books: three upright, one leaning
      P.rect(S.x0 + 26, S.y - 88, 22, 88, bg); P.rect(S.x0 + 48, S.y - 74, 18, 74, bg); P.rect(S.x0 + 66, S.y - 96, 26, 96, bg);
      thin(g, 0.7, () => { P.line(S.x0 + 26, S.y - 70, S.x0 + 48, S.y - 70); P.line(S.x0 + 66, S.y - 76, S.x0 + 92, S.y - 76); P.line(S.x0 + 66, S.y - 20, S.x0 + 92, S.y - 20); });
      P.poly([[S.x0 + 100, S.y], [S.x0 + 122, S.y - 80], [S.x0 + 142, S.y - 74], [S.x0 + 120, S.y]], true, bg);
    }
    { const f = BR.fan, a0 = L.fan.a;
      const Pf = pen(4);
      Pf.rrect(f.x - 36, f.y + 68, 72, 16, 7, bg);                                      // base
      Pf.rect(f.x - 5, f.y + 44, 10, 26, bg);                                           // neck
      g.beginPath(); g.arc(f.x, f.y, f.r, 0, TAU); g.fillStyle = bg; g.fill(); g.stroke();
      for (let i = 0; i < 3; i++) {
        const a = a0 + i * TAU / 3, bent = i === 0;
        g.beginPath(); g.ellipse(f.x + Math.cos(a) * (bent ? 21 : 24), f.y + Math.sin(a) * (bent ? 21 : 24), bent ? 15 : 18.5, bent ? 11.5 : 9.5, a + (bent ? 0.85 : 0.5), 0, TAU);
        g.fillStyle = bg; g.fill(); g.stroke();
      }
      thin(g, 0.65, () => { g.beginPath(); g.arc(f.x, f.y, f.r - 13, 0, TAU); g.stroke(); });
      g.beginPath(); g.arc(f.x, f.y, 8, 0, TAU); g.fillStyle = F.ink; g.fill();
      if (L.fan.tick) { g.beginPath(); g.moveTo(f.x + 48, f.y - 44); g.lineTo(f.x + 60, f.y - 56); g.moveTo(f.x + 60, f.y - 30); g.lineTo(f.x + 76, f.y - 36); g.stroke(); }
    }
    // ---- the rug under the chair and the stand: the one lit patch of floor
    if (o.rug !== false) flat(g, TOK.nightLit, () => g.ellipse(BR.rug.x, BR.rug.y, BR.rug.rx, BR.rug.ry, 0, 0, TAU));
    // ---- the bus: its light slides over the floor under the window, the other way
    if (L.busX != null && o.busFloor !== false) {
      const cx = 2 * (W.ix0 + W.ix1) / 2 - L.busX;
      g.fillStyle = TOK.nightLit;
      for (let i = -2; i <= 2; i++) { const x = cx + i * 44; g.beginPath(); g.moveTo(x - 12, 858); g.lineTo(x + 12, 858); g.lineTo(x - 30, 1012); g.lineTo(x - 66, 1012); g.closePath(); g.fill(); }
    }
    // ---- the dark space under the bed, then the school desks (moss, ink line): behind everything that stands in the room,
    //      so a retracting desk slides behind her, behind the bedside table, into the dark and away behind the hanging duvet
    g.fillStyle = TOK.nightDeep; g.fillRect(BR.bed.hx1, BR.bed.under, FW - BR.bed.hx1, yB - BR.bed.under);
    drawDesks(g, o, F, pen, L, C);
    g.strokeStyle = F.ink; g.lineWidth = lw;
    // ---- the bed: headboard, mattress, rail, the dark under it, pillow, sheet, duvet
    P = pen(5);
    { const B = BR.bed;
      P.rect(B.hx1, B.under - 2, 16, yB - B.under + 2, bg);                                    // the leg at the head
      P.rect(B.hx1, B.rail, FW + 40 - B.hx1, B.under - B.rail, bg);                            // the side rail
      P.rect(B.hx1, B.top, FW + 40 - B.hx1, B.rail - B.top, bg);                               // the mattress
      P.rrect(B.hx0, B.htop, B.hx1 - B.hx0, yB - B.htop, [12, 12, 0, 0], bg);                  // the headboard, edge-on
      // the pillow, propped on the headboard
      const p = BR.pillow;
      P.curve([[p.x + 2, p.y + 30], [p.x + 6, p.y + 2], [p.x + 50, p.y - 4], [p.x + 104, p.y + 2], [p.x + p.w, p.y + 16], [p.x + p.w - 4, p.y + p.h], [p.x + 70, p.y + p.h + 2], [p.x + 8, p.y + p.h]], true, TOK.nightLit);
      thin(g, 0.7, () => P.curve([[p.x + 18, p.y + 12], [p.x + 60, p.y + 6], [p.x + 110, p.y + 14]]));
      // the sheet turned down, then the duvet: it hangs over the side and reaches the floor towards the foot
      P.poly([[1556, B.top - 2], [1618, B.top - 4], [1622, B.top + 26], [1556, B.top + 22]], true, TOK.nightLit);
      P.curve([[1606, B.top + 30], [1600, B.top - 16], [1640, B.top - 20], [1760, B.top - 14], [1890, B.top - 18], [1990, B.top - 14], [1990, yB + 20], [1900, yB + 4], [1830, yB - 8], [1770, yB - 46], [1700, B.under + 30], [1640, B.under + 6], [1612, B.rail + 8]], true, bg);
      thin(g, 0.7, () => { P.curve([[1690, B.top + 2], [1700, B.top + 40], [1730, B.rail + 30]]); P.curve([[1800, B.top - 2], [1806, B.top + 50], [1840, yB - 40]]); P.curve([[1630, B.top + 4], [1680, B.top - 2], [1740, B.top + 6]]); });
    }
    // ---- the bedside table: its top is the Relief Machine's place
    P = pen(6);
    { const N = BR.ns, w = N.x1 - N.x0;
      for (const lx of [N.x0 + 6, N.x1 - 12]) P.rect(lx, 812, 6, yB - 812, bg);
      P.rect(N.x0, N.top + 14, w, 812 - N.top - 14, bg);
      P.rect(N.x0 + 10, N.top + 24, w - 20, 50, bg);                                          // the drawer
      g.beginPath(); g.arc(N.x0 + w / 2, N.top + 49, 5, 0, TAU); g.fillStyle = F.ink; g.fill();
      g.fillStyle = TOK.nightDeep; g.fillRect(N.x0 + 10, N.top + 86, w - 20, 812 - N.top - 96); g.strokeRect(N.x0 + 10, N.top + 86, w - 20, 812 - N.top - 96);
      P.rect(N.x0 + 20, 786, 62, 12, bg); P.rect(N.x0 + 26, 774, 52, 12, bg);                  // two books lying on the shelf
      P.rect(N.x0 - 10, N.top, w + 20, 14, bg);                                               // the top
    }
    // ---- the chair (facing the stand) and the phone stand
    P = pen(7);
    { const c = BR.chair, fl = BR.floorY;
      P.poly([[c.x - 76, c.y + 14], [c.x - 66, c.y + 14], [c.x - 72, fl], [c.x - 82, fl]], true, bg);     // rear leg
      P.poly([[c.x + 60, c.y + 14], [c.x + 70, c.y + 14], [c.x + 74, fl], [c.x + 64, fl]], true, bg);     // front leg
      thin(g, 0.8, () => P.rect(c.x - 72, c.y + 96, 140, 8, bg));                                        // stretcher
      P.poly([[c.x - 78, c.y + 2], [c.x - 66, c.y + 2], [c.x - 78, c.y - 176], [c.x - 90, c.y - 176]], true, bg);   // back post
      P.rrect(c.x - 96, c.y - 182, 20, 78, 8, bg);                                                       // the back rest, edge-on
      P.rrect(c.x - 82, c.y, 160, 15, 6, bg);                                                            // seat
    }
    // ---- the stand: a light tripod; its head is Machine's phoneStand (looked up now), the phone sits in it
    const drawPhone = p => {
      if (typeof o.phoneFn === 'function') { C.cast(o.phoneFn, p); return; }
      if (K.has('phone')) {
        try {   // the phone's own anchors (send, del, recDot ...) join the anchor of its place (set px here, page px in the result)
          const pa = K.phone(g, p.x, p.y, p.s, Object.assign({ rot: p.rot, t: o.t, lw }, o.phoneOpts || {}));
          if (pa && typeof pa === 'object') for (const key in pa) if (!(key in p)) p[key] = pa[key];
          return;
        } catch (e) { L.state.phoneError = String(e && e.message || e); }
      }
      g.save(); g.translate(p.x, p.y); g.rotate(p.rot); phoneFallback(g, lw, p.s); g.restore();
    };
    { const s = BR.stand, fl = BR.floorY, foot = s.y + 12 * PHONE_S, Ps = pen(8), onStand = L.phoneAt && L.phoneAt.on === 'stand';
      Ps.line(s.x, fl - 58, s.x - 50, fl + 2); Ps.line(s.x, fl - 58, s.x + 50, fl + 2); Ps.line(s.x, fl - 58, s.x + 10, fl + 8);
      Ps.rect(s.x - 3.5, foot, 7, fl - 58 - foot, bg);
      Ps.rrect(s.x - 8, fl - 70, 16, 14, 4, bg);
      Ps.rrect(s.x - 8, foot, 16, 12, 4, bg);
      let head = false;
      if (K.has('phoneStand')) { try { K.phoneStand(g, s.x, foot, PHONE_S, { layer: 'back', lw }); head = true; } catch (e) { L.state.standError = String(e && e.message || e); } }
      if (!head) { g.beginPath(); g.roundRect(s.x - 28, foot - 6, 56, 6, 3); g.fillStyle = bg; g.fill(); g.stroke(); g.beginPath(); g.roundRect(s.x - 7, foot - 58, 14, 54, 4); g.fill(); g.stroke(); }
      if (onStand) drawPhone(L.phoneAt);
      if (head) K.phoneStand(g, s.x, foot, PHONE_S, { layer: 'front', lw });
      else { g.beginPath(); g.roundRect(s.x - 22, foot - 15, 44, 10, 4); g.fillStyle = bg; g.fill(); g.stroke(); }
      g.strokeStyle = F.ink; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    }
    // ---- the phone on the pillow
    if (L.phoneAt && L.phoneAt.on === 'pillow') drawPhone(L.phoneAt);
  }
  function bedroomFront(g, o, F, pen, L) { frontDesks(g, o, F, pen, L); }

  // ================================================================== 2. THE CLASSROOM, SIXTEEN YEARS AGO (moss, ink line)
  const CL = deepFreeze({
    floorY: 900, skirt: [752, 772],
    rows: [1016, 766, 516, 266, 16], lanes: [{ dx: 0, y: 900, s: 1 }, { dx: -78, y: 862, s: 0.93 }, { dx: -156, y: 826, s: 0.86 }],
    front: { x: 1420, y: 900 }, board: { x: 1240, y: 226, w: 560, h: 330 },
    cams: { wide: { px: 960, py: 540, z: 1 }, front: { px: 1400, py: 640, z: 2 }, boy: { px: 790, py: 660, z: 2.8 }, class: { px: 560, py: 640, z: 1.5 }, row2: { px: 700, py: 650, z: 2 }, row26: ROW26.cam },
  });
  const CL_SLOTS = [];
  CL.rows.forEach((rx, row) => CL.lanes.forEach((ln, lane) => { if (rx + ln.dx > -120) CL_SLOTS.push({ row, lane, x: rx + ln.dx, y: ln.y, s: ln.s }); }));
  function classroomLayout(o) {
    const oo = Object.assign({}, o, { desks: o.desks == null ? true : o.desks, retract: 0 });
    const desks = deskStates(oo, CL_SLOTS, null), deskA = {};
    for (const d of desks) deskA[d.i] = deskAnchor(d, CL_SLOTS[d.i].row === 1 && CL_SLOTS[d.i].lane === 0);
    const grid = CL.rows.map(() => []);
    CL_SLOTS.forEach((S, i) => { grid[S.row][S.lane] = deskAnchor({ i, row: S.row, lane: S.lane, u: 1, x: S.x, y: S.y, s: S.s, vis: 1 }, S.row === 1 && S.lane === 0); });
    const front = mark(CL.front.x, CL.front.y, -1, 'nora12');
    return { desks, deskA, state: { desks: desks.length },
      anchors: { front, desks: grid, boy: grid[1][0], list: desks.map(d => deskA[d.i]), board: copy(CL.board),
        marks: { front, nora12: front, door: mark(1840, CL.floorY, -1, 'nora12'), row26: mark(ROW26.x, CL.floorY, -1) } } };
  }
  function classroomBack(g, o, F, pen, L, C) {
    const bg = F.bg;
    let P = pen(1);
    P.line(0, CL.skirt[0], FW, CL.skirt[0]); P.line(0, CL.skirt[1], FW, CL.skirt[1]);
    // three tall windows on the far wall: plain daylight
    P = pen(2);
    for (const x0 of [70, 400, 730]) {
      P.rect(x0, 138, 270, 372, bg);
      g.fillStyle = TOK.mossPale; g.fillRect(x0 + 16, 154, 238, 340); g.strokeRect(x0 + 16, 154, 238, 340);
      thin(g, 0.8, () => { P.line(x0 + 135, 154, x0 + 135, 494); P.line(x0 + 16, 268, x0 + 254, 268); });
      P.rect(x0 - 14, 510, 298, 14, bg);
    }
    // the blackboard behind her: wiped, nothing written
    P = pen(3);
    { const b = CL.board;
      P.rect(b.x, b.y, b.w, b.h, bg);
      g.fillStyle = TOK.mossDeep; g.fillRect(b.x + 16, b.y + 16, b.w - 32, b.h - 32); g.strokeRect(b.x + 16, b.y + 16, b.w - 32, b.h - 32);
      g.save(); g.strokeStyle = TOK.moss; g.lineWidth = 26; g.lineCap = 'round';
      g.beginPath(); g.moveTo(b.x + 90, b.y + 210); g.quadraticCurveTo(b.x + 200, b.y + 90, b.x + 330, b.y + 150); g.stroke();
      g.beginPath(); g.moveTo(b.x + 300, b.y + 250); g.quadraticCurveTo(b.x + 400, b.y + 190, b.x + 470, b.y + 226); g.stroke();
      g.restore();
      P.rect(b.x - 10, b.y + b.h, b.w + 20, 14, bg);
      P.rect(b.x + 70, b.y + b.h - 8, 34, 8, TOK.paper); P.rect(b.x + 120, b.y + b.h - 7, 22, 7, TOK.paper);   // two sticks of chalk
      P.rrect(b.x + b.w - 130, b.y + b.h - 16, 62, 16, 3, TOK.mossPale);                                       // the duster
    }
    // two hanging lamps
    P = pen(4);
    for (const lx of [560, 1130]) { P.line(lx, 0, lx, 70); P.poly([[lx - 16, 70], [lx + 16, 70], [lx + 58, 112], [lx - 58, 112]], true, bg); }
    // the door at the far right, ajar
    P = pen(5);
    P.rect(1836, 250, 110, CL.skirt[1] - 250, bg); thin(g, 0.8, () => P.rect(1852, 266, 90, 220));
    drawDesks(g, o, F, pen, L, C);
  }
  function classroomFront(g, o, F, pen, L) { frontDesks(g, o, F, pen, L); }

  // ================================================================== 3. ELLIE'S KITCHEN, 2 A.M. (night, cream line)
  const EK = deepFreeze({
    floorY: 930, yB: 836, skirt: [780, 800], ellie: { x: 1215, y: 930 }, lamp: { x: 1215, y: 232 }, pool: { x: 1215, y: 942, rx: 290, ry: 46 }, counter: { x1: 930, y: 584 },
    cams: { wide: { px: 960, py: 540, z: 1 }, ellie: { px: 1215, py: 560, z: 1.9 }, close: { px: 1215, py: 470, z: 3.2 }, hands: { px: 1215, py: 600, z: 4 } },
  });
  function ellieKitchenLayout() {
    const ellie = mark(EK.ellie.x, EK.ellie.y, -1);
    return { anchors: { ellie, marks: { ellie }, pool: { x: EK.pool.x, y: EK.pool.y, rx: EK.pool.rx, ry: EK.pool.ry }, lamp: copy(EK.lamp), counter: { x0: 0, x1: EK.counter.x1, y: EK.counter.y },
      window: { x: 600, y: 176, w: 290, h: 300 }, fridge: { x: 1510, y: 236, w: 240, h: 600 } } };
  }
  function ellieKitchenBack(g, o, F, pen) {
    const bg = F.bg, yB = EK.yB, cy = EK.counter.y, cx1 = EK.counter.x1;
    // the one pool of light: a flat cone from the hanging lamp to the floor
    { const l = EK.lamp, p = EK.pool;
      flat(g, TOK.nightLit, () => { g.moveTo(l.x - 66, l.y); g.lineTo(l.x + 66, l.y); g.lineTo(p.x + p.rx, p.y); g.lineTo(p.x - p.rx, p.y); g.closePath(); });
      flat(g, TOK.nightLit, () => g.ellipse(p.x, p.y, p.rx, p.ry, 0, 0, TAU));
    }
    let P = pen(1);
    P.line(0, EK.skirt[0], FW, EK.skirt[0]); P.line(0, EK.skirt[1], FW, EK.skirt[1]);
    // wall cupboards
    P = pen(2);
    P.rect(60, 176, 470, 232, bg);
    for (const dx of [0, 1, 2]) { thin(g, 0.85, () => P.rect(74 + dx * 152, 190, 138, 204)); g.beginPath(); g.roundRect(74 + dx * 152 + (dx === 2 ? 14 : 116), 350, 8, 30, 4); g.fillStyle = bg; g.fill(); g.stroke(); }
    // the window over the sink: the night, and a few windows still lit across the way
    P = pen(3);
    P.rect(600, 176, 290, 300, bg);
    g.fillStyle = TOK.nightDeep; g.fillRect(616, 192, 258, 268);
    g.fillStyle = TOK.nightLit; for (const [wx, wy] of [[640, 392], [668, 392], [640, 424], [756, 408], [812, 380], [812, 436]]) g.fillRect(wx, wy, 16, 20);
    g.strokeRect(616, 192, 258, 268);
    thin(g, 0.8, () => { P.line(745, 192, 745, 460); P.line(616, 300, 874, 300); });
    P.rect(586, 476, 318, 14, bg);
    P.poly([[792, 476], [800, 446], [838, 446], [846, 476]], true, bg);                                         // a plant on the sill
    P.curve([[812, 446], [800, 420], [806, 404]]); P.curve([[820, 446], [824, 414], [838, 402]]); P.curve([[826, 446], [846, 430], [856, 416]]);
    // the counter: cupboards, the cooker, the worktop, the sink's tap
    P = pen(4);
    P.rect(-20, cy + 16, cx1, 812 - cy - 16, bg);
    P.rect(-20, 812, cx1 - 14, yB - 812, bg);
    for (const x of [150, 320, 520, 730]) thin(g, 0.85, () => P.line(x, cy + 16, x, 812));
    thin(g, 0.85, () => { P.line(-20, cy + 70, 150, cy + 70); P.line(520, cy + 70, cx1 - 20, cy + 70); });
    for (const x of [75, 625, 830]) { g.beginPath(); g.roundRect(x - 22, cy + 38, 44, 8, 4); g.fillStyle = bg; g.fill(); g.stroke(); }
    for (const x of [75, 235, 625, 830]) { g.beginPath(); g.roundRect(x - 4, cy + 96, 8, 34, 4); g.fillStyle = bg; g.fill(); g.stroke(); }
    // the cooker
    P.rect(332, cy + 78, 176, 138, bg); g.fillStyle = TOK.nightDeep; g.fillRect(346, cy + 92, 148, 86); g.strokeRect(346, cy + 92, 148, 86);
    g.beginPath(); g.roundRect(346, cy + 64, 148, 8, 4); g.fillStyle = bg; g.fill(); g.stroke();
    for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(362 + i * 39, cy + 40, 8, 0, TAU); g.fillStyle = bg; g.fill(); g.stroke(); }
    P.poly([[426, cy + 68], [470, cy + 68], [474, cy + 150], [430, cy + 156]], true, bg); thin(g, 0.7, () => { P.line(434, cy + 96, 471, cy + 94); P.line(436, cy + 122, 472, cy + 120); });   // a tea towel
    P.rect(-20, cy, cx1 + 14, 16, bg);                                                                          // the worktop
    // on it: the kettle, two baby bottles, the rack, a mug; the tap under the window
    P = pen(5);
    P.curve([[96, cy], [88, cy - 60], [110, cy - 92], [150, cy - 92], [172, cy - 60], [164, cy]], false, bg); P.line(96, cy, 164, cy);
    g.beginPath(); g.moveTo(170, cy - 70); g.quadraticCurveTo(214, cy - 64, 196, cy - 22); g.stroke(); P.line(92, cy - 66, 72, cy - 78); P.rrect(118, cy - 104, 24, 12, 5, bg);
    for (const bx of [246, 290]) { P.rrect(bx - 15, cy - 62, 30, 62, 6, bg); g.fillStyle = TOK.nightLit; g.fillRect(bx - 12, cy - 34, 24, 30); P.rrect(bx - 17, cy - 74, 34, 13, 4, bg); P.curve([[bx - 9, cy - 74], [bx - 8, cy - 92], [bx, cy - 98], [bx + 8, cy - 92], [bx + 9, cy - 74]], false, bg); thin(g, 0.7, () => { P.line(bx - 15, cy - 46, bx - 5, cy - 46); P.line(bx - 15, cy - 30, bx - 5, cy - 30); }); }
    P.rect(540, cy - 10, 130, 10, bg);
    for (const px of [566, 596, 626]) { g.beginPath(); g.ellipse(px, cy - 40, 9, 34, 0.12, 0, TAU); g.fillStyle = bg; g.fill(); g.stroke(); }
    P.curve([[716, cy], [716, cy - 78], [740, cy - 96], [766, cy - 84], [768, cy - 60]]); P.rrect(708, cy - 10, 16, 10, 3, bg); P.line(734, cy - 30, 754, cy - 30);
    P.rrect(850, cy - 44, 40, 44, 5, bg); g.beginPath(); g.arc(894, cy - 24, 12, -1.2, 1.2); g.stroke();
    // the fridge: plain
    P = pen(6);
    P.rrect(1510, 236, 240, yB - 236 - 10, 12, bg); P.rect(1526, yB - 12, 18, 12, bg); P.rect(1716, yB - 12, 18, 12, bg);
    P.line(1510, 448, 1750, 448);
    for (const [hy, hh] of [[330, 86], [476, 120]]) { g.beginPath(); g.roundRect(1528, hy, 10, hh, 5); g.fillStyle = bg; g.fill(); g.stroke(); }
    // the lamp
    P = pen(7);
    { const l = EK.lamp; P.line(l.x, 0, l.x, l.y - 62); P.poly([[l.x - 26, l.y - 62], [l.x + 26, l.y - 62], [l.x + 70, l.y], [l.x - 70, l.y]], true, bg); g.beginPath(); g.ellipse(l.x, l.y, 18, 9, 0, 0, Math.PI); g.fillStyle = TOK.line; g.fill(); }
  }

  // ================================================================== 4. THE BUNK-BED ROOM, YEARS AGO (plum, cream line)
  const BK = deepFreeze({
    floorY: 900, skirt: [770, 790], x0: 600, x1: 1320, post: 26, top: 420,
    up: { slatY: 556, slatH: 18, mat: 512, pillow: { x: 636, y: 472, w: 128, h: 40 } },
    low: { mat: 734, rail: 786, under: 812, pillow: { x: 636, y: 694, w: 128, h: 40 } },
    slat0: 640, slatW: 50, slatP: 72, nSlat: 9, heelSlat: 3, handSlat: 2,
    cams: { full: { px: 960, py: 540, z: 1 }, wide: { px: 970, py: 610, z: 1.35 }, slats: { px: 890, py: 652, z: 3 }, top: { px: 760, py: 478, z: 3.2 }, bottom: { px: 770, py: 700, z: 3.2 }, heel: { px: 881, py: 612, z: 6 }, hand: { px: 809, py: 618, z: 6 }, under: { px: 960, py: 540, z: 1 } },
  });
  const bkSlats = () => { const out = []; for (let i = 0; i < BK.nSlat; i++) out.push({ i, x: BK.slat0 + i * BK.slatP, y: BK.up.slatY, w: BK.slatW, h: BK.up.slatH }); return out; };
  // the same slats from underneath (opts.view 'below'): Ellie's view from her pillow, looking up
  const BKB = deepFreeze({ slats: [{ y: 138, h: 150 }, { y: 398, h: 164 }, { y: 676, h: 180 }], heel: { x: 960, y: 480 }, railL: 250, railR: 1670 });
  function bunkLayout(o) {
    if (o.view === 'below') {
      const sl = BKB.slats.map((s, i) => ({ i, x: BKB.railL, y: s.y, w: BKB.railR - BKB.railL, h: s.h }));
      return { below: true, anchors: { slats: sl, heel: copy(BKB.heel), heelSlat: sl[1], hand: { x: 700, y: sl[1].y + sl[1].h }, marks: {} } };
    }
    const slats = bkSlats(), U = BK.up, Lw = BK.low, ix0 = BK.x0 + BK.post, ix1 = BK.x1 - BK.post;
    const hs = slats[BK.heelSlat], ha = slats[BK.handSlat];
    const top = { x0: ix0, x1: ix1, y: U.mat, head: { x: ix0 + 74, y: U.mat }, facing: 1, s: ADULT, h: hOf('nora10') };
    const bottom = { x0: ix0, x1: ix1, y: Lw.mat, head: { x: ix0 + 74, y: Lw.mat }, facing: 1, s: ADULT, h: hOf('ellie6') };
    return { slats, anchors: {
      top, bottom, slats: slats.map(s => ({ i: s.i, x: s.x, y: s.y, w: s.w, h: s.h })), slatLine: { x0: ix0, x1: ix1, y: U.slatY + U.slatH },
      heel: { x: hs.x + hs.w / 2, y: U.slatY + U.slatH }, heelSlat: { x: hs.x, y: hs.y, w: hs.w, h: hs.h }, hand: { x: ha.x + ha.w / 2, y: U.slatY + U.slatH }, handSlat: { x: ha.x, y: ha.y, w: ha.w, h: ha.h },
      topPillow: copy(U.pillow), bottomPillow: copy(Lw.pillow), gap: { x: ix0, y: U.slatY + U.slatH, w: ix1 - ix0, h: Lw.mat - U.slatY - U.slatH },
      ladder: { x: BK.x1 + 44, y: BK.floorY }, boat: { x: 1560, y: 250, w: 170, h: 130 },
      marks: { nora10: top, ellie6: bottom, floor: mark(430, BK.floorY, 1, 'nora10') },
    } };
  }
  function bunkBelow(g, o, F, pen) {
    const bg = F.bg;
    // the mattress above, its ticking; the slats across; the two side rails
    g.fillStyle = TOK.plumDeep; g.fillRect(BKB.railL, 0, BKB.railR - BKB.railL, FH);
    g.save(); g.strokeStyle = TOK.plum; g.lineWidth = 5; for (let x = BKB.railL + 60; x < BKB.railR; x += 74) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, FH); g.stroke(); } g.restore();
    let P = pen(1);
    BKB.slats.forEach((s, i) => {
      P.rect(BKB.railL - 10, s.y, BKB.railR - BKB.railL + 20, s.h, TOK.plumPale);
      thin(g, 0.6, () => { g.save(); g.strokeStyle = TOK.plumDeep; P.curve([[BKB.railL + 60, s.y + s.h * 0.36], [700, s.y + s.h * 0.3], [1100, s.y + s.h * 0.42], [BKB.railR - 60, s.y + s.h * 0.34]]); P.curve([[BKB.railL + 160, s.y + s.h * 0.7], [820, s.y + s.h * 0.64], [BKB.railR - 200, s.y + s.h * 0.72]]); g.beginPath(); g.ellipse(BKB.railL + 330 + i * 260, s.y + s.h * 0.52, 26, 9, 0, 0, TAU); g.stroke(); g.restore(); });
    });
    P = pen(2);
    P.rect(BKB.railL - 150, -20, 150, FH + 40, TOK.plumPale); P.rect(BKB.railR, -20, 150, FH + 40, TOK.plumPale);
    thin(g, 0.6, () => { g.save(); g.strokeStyle = TOK.plumDeep; P.line(BKB.railL - 96, 0, BKB.railL - 90, FH); P.line(BKB.railR + 88, 0, BKB.railR + 94, FH); g.restore(); });
    void bg;
  }
  function bunkBack(g, o, F, pen, L) {
    if (L.below) return bunkBelow(g, o, F, pen);
    const bg = F.bg, fl = BK.floorY, U = BK.up, Lw = BK.low, x0 = BK.x0, x1 = BK.x1, pw = BK.post, ix0 = x0 + pw, ix1 = x1 - pw, wood = TOK.plumPale;
    let P = pen(1);
    P.line(0, BK.skirt[0], FW, BK.skirt[0]); P.line(0, BK.skirt[1], FW, BK.skirt[1]);
    flat(g, TOK.plumDeep, () => g.ellipse(960, 962, 520, 44, 0, 0, TAU));                                     // the rug
    // the window: night, a thin moon, curtains
    P = pen(2);
    P.rect(120, 160, 320, 330, bg);
    g.fillStyle = TOK.plumDeep; g.fillRect(136, 176, 288, 298);
    flat(g, TOK.line, () => { g.arc(330, 262, 30, 0, TAU); }); flat(g, TOK.plumDeep, () => g.arc(344, 254, 28, 0, TAU));
    g.strokeRect(136, 176, 288, 298); thin(g, 0.8, () => { P.line(280, 176, 280, 474); P.line(136, 320, 424, 320); });
    P.rect(100, 490, 360, 14, bg);
    P.line(84, 144, 476, 144);
    P.curve([[96, 144], [92, 300], [120, 420], [100, 520], [150, 524], [176, 470], [150, 300], [170, 144]], true, bg); thin(g, 0.7, () => { P.curve([[120, 150], [118, 300], [136, 500]]); P.curve([[146, 150], [140, 280], [156, 440]]); });
    P.curve([[464, 144], [468, 300], [440, 420], [460, 520], [410, 524], [384, 470], [410, 300], [390, 144]], true, bg); thin(g, 0.7, () => { P.curve([[440, 150], [442, 300], [424, 500]]); P.curve([[414, 150], [420, 280], [404, 440]]); });
    // a child's drawing of a little boat, pinned up
    P = pen(3);
    { g.save(); g.translate(1645, 315); g.rotate(-0.04);
      P.rect(-85, -65, 170, 130, TOK.paper);
      g.strokeStyle = TOK.ink; g.lineWidth = F.lw * 1.2;
      P.curve([[-52, 14], [-30, 40], [30, 40], [54, 14]]); P.line(-56, 14, 58, 14); P.line(0, 14, 0, -42); P.poly([[4, -40], [38, 4], [4, 4]], true); P.poly([[-4, -30], [-30, 4], [-4, 4]], true);
      thin(g, 0.8, () => { P.curve([[-70, 48], [-54, 42], [-38, 48], [-22, 42], [-6, 48]]); P.curve([[10, 50], [26, 44], [42, 50], [58, 44], [72, 50]]); });
      g.restore(); g.strokeStyle = F.ink; g.lineWidth = F.lw;
      flat(g, TOK.plumDeep, () => g.arc(1645, 254, 6, 0, TAU));
    }
    // a low shelf of books and toys
    P = pen(4);
    P.rect(1500, 660, 300, 220, bg); P.rect(1516, 676, 268, 86, bg); P.rect(1516, 778, 268, 86, bg); P.rect(1508, 880, 16, 20, bg); P.rect(1776, 880, 16, 20, bg);
    for (const [bx, bw, bh] of [[1526, 20, 70], [1546, 26, 78], [1572, 16, 62], [1588, 24, 74]]) P.rect(bx, 762 - bh, bw, bh, bg);
    P.poly([[1618, 762], [1640, 690], [1660, 696], [1640, 762]], true, bg);
    P.circle(1720, 736, 26, bg); thin(g, 0.7, () => P.curve([[1696, 728], [1720, 742], [1744, 728]]));
    P.rect(1530, 818, 46, 46, bg); P.rect(1576, 834, 30, 30, bg); P.rect(1548, 788, 30, 30, bg);
    P.curve([[1680, 864], [1672, 824], [1690, 806], [1712, 806], [1730, 824], [1722, 864]], true, bg); P.curve([[1686, 812], [1680, 780], [1694, 784], [1698, 806]], true, bg); P.curve([[1716, 812], [1722, 780], [1708, 784], [1704, 806]], true, bg);   // a rabbit
    // ---- the bunk bed, side-on
    P = pen(5);
    g.fillStyle = TOK.plumDeep; g.fillRect(ix0, Lw.under, ix1 - ix0, fl - Lw.under);                           // under the bottom bunk
    P.poly([[700, fl - 2], [706, fl - 20], [744, fl - 22], [760, fl - 8], [760, fl - 2]], true, bg);            // a slipper
    // the far-side guard rail of the top bunk (behind whoever sleeps there)
    P.rect(ix0, U.mat - 62, ix1 - ix0, 14, wood);
    // ladder at the foot
    { const lx0 = x1 + 14, lx1 = x1 + 74;
      for (let i = 0; i < 5; i++) P.rect(lx0, 818 - i * 78, lx1 - lx0, 12, wood);
      P.rect(lx0 - 6, U.mat - 40, 12, fl - U.mat + 40, wood); P.rect(lx1 - 6, U.mat - 40, 12, fl - U.mat + 40, wood);
    }
    // bottom bunk: mattress, rail; top bunk: the thin ledge, the slats' ends under the mattress, the mattress
    P.rect(ix0, Lw.mat, ix1 - ix0, Lw.rail - Lw.mat, bg);
    P.rect(ix0, Lw.rail, ix1 - ix0, Lw.under - Lw.rail, wood);
    thin(g, 0.6, () => { g.save(); g.strokeStyle = TOK.plumDeep; P.curve([[ix0 + 40, Lw.rail + 10], [ix0 + 300, Lw.rail + 7], [ix1 - 60, Lw.rail + 12]]); P.curve([[ix0 + 160, Lw.rail + 19], [ix0 + 420, Lw.rail + 16], [ix1 - 140, Lw.rail + 20]]); g.restore(); });
    P.rect(ix0, U.mat, ix1 - ix0, U.slatY - U.mat, bg);
    thin(g, 0.6, () => { for (let x = ix0 + 44; x < ix1 - 20; x += 88) { g.beginPath(); g.arc(x, U.mat + 22, 3.5, 0, TAU); g.stroke(); } });   // mattress buttons
    thin(g, 0.6, () => { for (let x = ix0 + 44; x < ix1 - 20; x += 88) { g.beginPath(); g.arc(x, Lw.mat + 22, 3.5, 0, TAU); g.stroke(); } });
    P.rect(ix0, U.slatY + 3, ix1 - ix0, 9, wood);                                                             // the ledge the slats sit on
    for (const s of L.slats) {
      const Ps = pen(40 + s.i);
      Ps.rrect(s.x, s.y, s.w, s.h, 3, wood);
      thin(g, 0.5, () => { g.save(); g.strokeStyle = TOK.plumDeep; g.beginPath(); g.ellipse(s.x + s.w / 2, s.y + s.h / 2, s.w * 0.3, s.h * 0.2, 0, 0, TAU); g.stroke(); g.restore(); });
    }
    // pillows (head end, left)
    for (const p of [U.pillow, Lw.pillow]) {
      P.curve([[p.x + 2, p.y + 26], [p.x + 4, p.y + 2], [p.x + 44, p.y - 4], [p.x + 96, p.y + 2], [p.x + p.w, p.y + 14], [p.x + p.w - 4, p.y + p.h], [p.x + 60, p.y + p.h + 2], [p.x + 6, p.y + p.h]], true, TOK.line);
      thin(g, 0.6, () => { g.save(); g.strokeStyle = TOK.plumPale; P.curve([[p.x + 16, p.y + 12], [p.x + 56, p.y + 6], [p.x + 104, p.y + 14]]); g.restore(); });
    }
    // the posts, in front
    for (const px of [x0, x1 - pw]) {
      const Pp = pen(px === x0 ? 60 : 61);
      Pp.rect(px, BK.top, pw, fl - BK.top, wood);
      Pp.circle(px + pw / 2, BK.top - 12, 14, wood);
      thin(g, 0.6, () => { g.save(); g.strokeStyle = TOK.plumDeep; Pp.line(px + 9, BK.top + 30, px + 8, fl - 30); g.restore(); });
    }
  }

  // ================================================================== 5. THE FAMILY KITCHEN AT BIRTHDAYS (plum, cream line)
  const FK = deepFreeze({
    floorY: 950, yB: 860, skirt: [800, 820], table: { x0: 440, x1: 1160, y: 716 }, cake: { x: 800, y: 716 },
    nora: { x: 1340, y: 950 }, step: 58,   // one play of Nora's e2_n28_aside moves her 58 px at s .93
    cams: { wide: { px: 960, py: 540, z: 1 }, table: { px: 800, py: 560, z: 1.7 }, nora: { px: 1420, py: 590, z: 2.2 }, cake: { px: 800, py: 640, z: 3 }, aside: { px: 1420, py: 590, z: 1.6 }, row26: ROW26.cam },
  });
  function familyKitchenLayout(o) {
    const T = FK.table, cn = FK.cams.nora, steps = [0, 1, 2, 3].map(i => mark(FK.nora.x + i * FK.step, FK.floorY, -1));
    return { variant: ((+o.variant || +o.year || 0) % 3 + 3) % 3, anchors: {
      table: { x: T.x0, y: T.y, w: T.x1 - T.x0, h: 22 }, tableTop: { x0: T.x0, x1: T.x1, y: T.y }, cake: copy(FK.cake),
      group: { x: 409, y: 350, w: 783, h: 567, tableY: FK.table.y }, nora: steps[0], steps,
      tickets: [0, 1, 2, 3].map(i => ({ x: FK.nora.x - 78 + i * FK.step, y: FK.floorY })),
      handIn: { x: 960 - 960 / cn.z + (cn.px - 960), y: 610, to: { x: FK.nora.x - 70, y: 620 } },
      door: { x: 1650, y: 196, w: 200, h: 624 }, window: { x: 250, y: 168, w: 310, h: 290 },
      marks: { nora: steps[0], aside: steps[3], door: mark(1750, 900, -1), row26: mark(ROW26.x, FK.floorY, -1) },
    } };
  }
  function familyKitchenBack(g, o, F, pen, L) {
    const bg = F.bg, v = L.variant, yB = FK.yB;
    let P = pen(1);
    P.line(0, FK.skirt[0], 1634, FK.skirt[0]); P.line(0, FK.skirt[1], 1634, FK.skirt[1]); P.line(1866, FK.skirt[0], FW, FK.skirt[0]); P.line(1866, FK.skirt[1], FW, FK.skirt[1]);
    // the window, daylight, a half curtain
    P = pen(2);
    P.rect(250, 168, 310, 290, bg); g.fillStyle = TOK.plumPale; g.fillRect(266, 184, 278, 258); g.strokeRect(266, 184, 278, 258);
    thin(g, 0.8, () => P.line(405, 184, 405, 442));
    P.line(258, 316, 552, 316);
    P.curve([[266, 316], [262, 380], [270, 446], [300, 440], [330, 448], [360, 440], [390, 448], [420, 440], [450, 448], [480, 440], [510, 448], [540, 444], [548, 380], [544, 316]], false, bg);
    thin(g, 0.7, () => { for (const cx of [310, 370, 430, 490]) P.line(cx, 320, cx + 4, 436); });
    P.rect(234, 458, 342, 14, bg);
    // the dresser with the plates
    P = pen(3);
    P.rect(40, 230, 170, 400, bg); P.rect(28, 630, 194, 16, bg); P.rect(40, 646, 170, yB - 646, bg);
    thin(g, 0.85, () => { P.line(40, 362, 210, 362); P.line(40, 496, 210, 496); P.line(125, 660, 125, yB - 14); });
    for (const [py, n] of [[362, 3], [496, 3]]) for (let i = 0; i < n; i++) { g.beginPath(); g.arc(74 + i * 51, py - 36, 24, 0, TAU); g.fillStyle = bg; g.fill(); g.stroke(); thin(g, 0.6, () => { g.beginPath(); g.arc(74 + i * 51, py - 36, 14, 0, TAU); g.stroke(); }); }
    for (let i = 0; i < 3; i++) { P.rrect(62 + i * 48, 590, 28, 40, 5, bg); }
    for (const kx of [100, 150]) { g.beginPath(); g.arc(kx, 740, 5, 0, TAU); g.fillStyle = F.ink; g.fill(); }
    // the doorway to the hall: where somebody can come in from
    P = pen(4);
    P.rect(1634, 180, 232, FK.skirt[1] - 180, bg); g.fillStyle = TOK.plumDeep; g.fillRect(1650, 196, 200, FK.skirt[1] - 196); g.strokeRect(1650, 196, 200, FK.skirt[1] - 196);
    // the bunting and the balloons: three birthdays, three ways (no numbers, no words)
    P = pen(5 + v);
    { const cols = [TOK.plumPale, TOK.cream, TOK.plumDeep, TOK.slatePale];
      const sag = x => 96 + 46 * Math.sin((x - 600) / 1000 * Math.PI) * (v === 1 ? 0.6 : 1);
      g.beginPath(); for (let x = 600; x <= 1600; x += 20) { const y = sag(x); if (x === 600) g.moveTo(x, y); else g.lineTo(x, y); } g.stroke();
      const n = v === 2 ? 10 : 12;
      for (let i = 0; i < n; i++) {
        const x = 630 + i * (940 / (n - 1)), y = sag(x) + 2, c = cols[(i + v) % cols.length];
        if (v === 0) P.poly([[x - 24, y], [x + 24, y], [x, y + 54]], true, c);
        else if (v === 1) { g.beginPath(); g.moveTo(x - 24, y); g.lineTo(x + 24, y); g.arc(x, y, 24, 0, Math.PI); g.closePath(); g.fillStyle = c; g.fill(); g.stroke(); }
        else P.rect(x - 20, y, 40, 46, c);
      }
      // balloons taped up by the door, their strings hanging loose (above head height: a close shot of Nora stays clean)
      const B = v === 0 ? [[1478, 232, 0], [1548, 214, 1], [1512, 178, 3]] : v === 1 ? [[1540, 226, 1], [1482, 204, 0]] : [[1470, 236, 3], [1528, 214, 0], [1494, 172, 1], [1580, 240, 2]];
      for (const [bx, by] of B) thin(g, 0.6, () => P.curve([[bx, by + 50], [bx + 9, by + 76], [bx - 7, by + 100], [bx + 5, by + 126]]));
      for (const [bx, by, ci] of B) { g.beginPath(); g.ellipse(bx, by, 34, 42, 0, 0, TAU); g.fillStyle = cols[ci]; g.fill(); g.stroke(); P.poly([[bx - 6, by + 50], [bx, by + 42], [bx + 6, by + 50]], true, cols[ci]); }
    }
    // a chair at the far end of the table
    P = pen(9);
    P.poly([[352, 804], [362, 804], [358, FK.floorY], [348, FK.floorY]], true, bg); P.poly([[470, 804], [480, 804], [484, FK.floorY], [474, FK.floorY]], true, bg);
    P.poly([[350, 792], [362, 792], [352, 620], [340, 620]], true, bg); P.rrect(334, 612, 20, 76, 8, bg); P.rrect(344, 790, 146, 15, 6, bg);
  }
  function familyKitchenFront(g, o, F, pen, L) {
    const bg = F.bg, T = FK.table, v = L.variant, fl = FK.floorY;
    let P = pen(20);
    for (const lx of [T.x0 + 34, T.x1 - 46]) P.poly([[lx, T.y + 60], [lx + 12, T.y + 60], [lx + 10, fl], [lx + 2, fl]], true, bg);
    // the cloth, then the top's edge
    const hem = T.y + 74, cloth = v === 1 ? TOK.plumPale : TOK.cream;
    if (v === 2) P.rect(T.x0 - 6, T.y + 18, T.x1 - T.x0 + 12, 48, bg);
    else {
      g.beginPath(); g.moveTo(T.x0 - 14, T.y + 4); g.lineTo(T.x1 + 14, T.y + 4); g.lineTo(T.x1 + 14, hem);
      const n = 12, w = (T.x1 - T.x0 + 28) / n;
      for (let i = 0; i < n; i++) { const xa = T.x1 + 14 - i * w; if (v === 0) g.quadraticCurveTo(xa - w / 2, hem + 22, xa - w, hem); else { g.lineTo(xa - w / 2, hem + 18); g.lineTo(xa - w, hem); } }
      g.closePath(); g.fillStyle = cloth; g.fill(); g.save(); g.strokeStyle = TOK.ink; g.stroke(); g.restore();
    }
    g.save(); if (v !== 2) g.strokeStyle = TOK.ink;
    P.rect(T.x0 - 16, T.y, T.x1 - T.x0 + 32, 18, v === 2 ? bg : cloth);
    g.restore();
    // on the table, either side of the cake's place: plates, cups, a jug
    P = pen(21);
    g.save(); g.strokeStyle = TOK.ink;
    for (let i = 0; i < 4; i++) P.rrect(530, T.y - 8 - i * 7, 84, 8, 3, TOK.paper);
    for (const [cx, c] of [[644, TOK.slatePale], [680, TOK.plumPale], [968, TOK.slatePale], [1004, TOK.paper], [1090, TOK.plumPale]]) P.poly([[cx - 13, T.y - 40], [cx + 13, T.y - 40], [cx + 9, T.y], [cx - 9, T.y]], true, c);
    { const jx = 470;   // the jug stands at the far end: the end by Nora stays low, a hand reaches in over it
      P.curve([[jx, T.y], [jx - 8, T.y - 50], [jx, T.y - 84], [jx + 16, T.y - 88], [jx + 34, T.y - 84], [jx + 40, T.y - 50], [jx + 32, T.y]], false, TOK.paper); P.line(jx, T.y, jx + 32, T.y);
      g.beginPath(); g.moveTo(jx - 6, T.y - 70); g.quadraticCurveTo(jx - 36, T.y - 60, jx - 6, T.y - 24); g.stroke(); }
    g.restore();
  }

  // ================================================================== 6. THE MACHINE'S OWN SPACE (forest, cream line)
  const MS = deepFreeze({
    counterY: 770, lip: 36, tuck: { dx: 80, dy: 32 }, niche: { x0: 640, x1: 1280, top: 150 }, machine: { x: 960, y: 770 }, aside: { x: 470, y: 770 }, console: { x: 960, y: 770 }, beside: { x: 1480, y: 770 },
    cams: { wide: { px: 960, py: 540, z: 1 }, machine: { px: 960, py: 560, z: 1.5 }, slot: { px: 960, py: 800, z: 3 }, aside: { px: 720, py: 560, z: 1.35 }, brass: { px: 960, py: 600, z: 2.4 } },
  });
  function machineSpaceLayout() {
    const y = MS.counterY;
    return { anchors: {
      counter: { x0: 0, x1: FW, y }, machine: copy(MS.machine), aside: copy(MS.aside), console: Object.assign(copy(MS.console), { s: 1.25 }), beside: copy(MS.beside),
      slot: { x: MS.machine.x - 150, y: y + MS.lip, w: 300, h: 16 }, slotAside: { x: MS.aside.x - 150, y: y + MS.lip, w: 300, h: 16 }, lip: { x0: 0, x1: FW, y: y + MS.lip },
      niche: { x: MS.niche.x0, y: MS.niche.top, w: MS.niche.x1 - MS.niche.x0, h: y - MS.niche.top }, us: { x: 960, y: 1010 },
      underCounter: { x: MS.machine.x + MS.tuck.dx, y: y + MS.tuck.dy }, underCounterAside: { x: MS.aside.x + MS.tuck.dx, y: y + MS.tuck.dy },
      marks: { machine: copy(MS.machine), aside: copy(MS.aside), console: copy(MS.console), beside: copy(MS.beside) },
    } };
  }
  function machineSpaceBack(g, o, F, pen) {
    const y = MS.counterY, N = MS.niche, P = pen(1);
    // the niche the machine stands in: an arched recess, a shade deeper
    if (o.niche !== false) {
      const r = (N.x1 - N.x0) / 2, cx = (N.x0 + N.x1) / 2;
      g.beginPath(); g.moveTo(N.x0, y); g.lineTo(N.x0, N.top + r); g.arc(cx, N.top + r, r, Math.PI, 0); g.lineTo(N.x1, y); g.closePath(); g.fillStyle = TOK.forestDeep; g.fill(); g.stroke();
      thin(g, 0.7, () => { g.beginPath(); g.moveTo(N.x0 - 22, y); g.lineTo(N.x0 - 22, N.top + r); g.arc(cx, N.top + r, r + 22, Math.PI, 0); g.lineTo(N.x1 + 22, y); g.stroke(); });
    }
    thin(g, 0.7, () => { if (o.niche === false) P.line(0, 610, FW, 610); else { P.line(0, 610, N.x0 - 22, 610); P.line(N.x1 + 22, 610, FW, 610); } });   // a dado line
    machineSpaceCounter(g, F, pen);
  }
  // the counter: its top edge has a lip a ticket can be tucked under; the front is a shade deeper. Drawn by the back and
  // again by front() (the same pen, so the same line), over an arm that goes down behind it (row 29).
  function machineSpaceCounter(g, F, pen) {
    const y = MS.counterY, P = pen(2);
    g.fillStyle = TOK.forestDeep; g.fillRect(0, y + MS.lip, FW, FH - y - MS.lip);
    thin(g, 0.7, () => { for (const x of [240, 1680]) P.line(x, y + MS.lip + 22, x, FH); P.line(0, y + MS.lip + 22, FW, y + MS.lip + 22); });
    g.fillStyle = TOK.ink; g.fillRect(0, y + MS.lip, FW, 9);                                                  // the dark under the lip: the slot
    P.rect(-20, y, FW + 40, MS.lip, F.bg);
    thin(g, 0.6, () => P.line(0, y + 11, FW, y + 11));
  }
  function machineSpaceFront(g, o, F, pen) { machineSpaceCounter(g, F, pen); }

  // ================================================================== guides (for sheets and for staging)
  // setGuides(g, res, {labels: true, band: true, safe: true}): draws a set result's anchors, floor line, caption band and
  // title-safe area in page px, over whatever is on the canvas.
  function setGuides(g, res, o) {
    o = o || {};
    const k = res.scale || 1, col = K.col(o.colour, 'paper', 'setGuides colour'), hot = TOK.burnt, sz = o.size || 15;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.font = `700 ${sz}px Lato, Arial, sans-serif`; g.textBaseline = 'middle';
    const placed = [];
    const tag = (s, x, y, c) => {
      const w = g.measureText(s).width + 8, h = sz * 1.24; x = Math.max(2, Math.min(FW - w - 2, x));
      for (let n = 0; n < 8 && placed.some(r => x < r[0] + r[2] && x + w > r[0] && y - h / 2 < r[1] + r[3] && y + h / 2 > r[1]); n++) y += h;
      placed.push([x, y - h / 2, w, h]); g.globalAlpha = 0.8; g.fillStyle = TOK.ink; g.fillRect(x, y - sz * 0.62, w, h); g.globalAlpha = 1; g.fillStyle = c || col; g.fillText(s, x + 4, y + 1);
    };
    if (o.safe !== false) { g.globalAlpha = 0.4; g.strokeStyle = TOK.paper; g.lineWidth = 1.5; g.setLineDash([10, 8]); g.strokeRect(96, 54, FW - 192, FH - 108); g.globalAlpha = 1; }
    if (o.band !== false) { g.setLineDash([8, 6]); g.strokeStyle = hot; g.lineWidth = 2; g.strokeRect(480, 960, 960, 66); tag('caption band', 484, 972, hot); }
    g.setLineDash([14, 8]); g.strokeStyle = TOK.burnt; g.lineWidth = 2; g.beginPath(); g.moveTo(0, res.floorY); g.lineTo(FW, res.floorY); g.stroke();
    tag('floorY ' + Math.round(res.floorY), 8, res.floorY - 14, TOK.burnt);
    g.setLineDash([]);
    const walk = (a, name) => {
      if (a == null || typeof a !== 'object') return;
      if (Array.isArray(a)) { a.forEach((v, i) => walk(v, name + '[' + i + ']')); return; }
      const isPt = typeof a.x === 'number' && typeof a.y === 'number', isRect = isPt && typeof a.w === 'number' && typeof a.h === 'number', isSpan = typeof a.x0 === 'number' && typeof a.x1 === 'number' && typeof a.y === 'number';
      const short = name.replace(/^marks\./, '');
      if (isRect) { g.strokeStyle = col; g.lineWidth = 1.5; g.setLineDash([5, 4]); g.strokeRect(a.x, a.y, a.w, a.h); g.setLineDash([]); if (o.labels !== false && !/\[\d+\]$/.test(name) || /\[0\]$/.test(name)) tag(short, a.x + 2, a.y - sz * 0.7); }
      else if (isSpan) { g.strokeStyle = col; g.lineWidth = 2.5; g.beginPath(); g.moveTo(a.x0, a.y); g.lineTo(a.x1, a.y); g.stroke(); if (o.labels !== false) tag(short + ' y ' + Math.round(a.y), a.x0 + 4, a.y - sz * 0.8); }
      else if (isPt) {
        const seat = typeof a.floor === 'number', mk = typeof a.s === 'number' && !seat;
        g.fillStyle = seat ? TOK.burnt : mk ? TOK.slatePale : col; g.strokeStyle = TOK.ink; g.lineWidth = 1.5;
        g.beginPath(); g.arc(a.x, a.y, 6, 0, TAU); g.fill(); g.stroke();
        if (seat) { g.strokeStyle = TOK.burnt; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(a.x, a.floor); g.stroke(); g.setLineDash([]); }
        if (o.labels !== false && (!/\[\d+\]/.test(name) || /\[0\]/.test(name))) tag(short + (typeof a.s === 'number' ? ' s ' + (a.s / k).toFixed(2) : ''), a.x + 9, a.y - 10, seat ? TOK.burnt : mk ? TOK.slatePale : col);
      }
      for (const key in a) { const v = a[key]; if (v && typeof v === 'object' && key !== 'marks' && !(isRect || isPt || isSpan)) walk(v, name ? name + '.' + key : key); }
    };
    const A = res.anchors || {};
    for (const key in A) { if (key === 'marks' || key === 'deskSlots' || key === 'list') continue; walk(A[key], key); }
    if (A.marks) for (const key in A.marks) { const m = A.marks[key]; if (m && typeof m.x === 'number') { g.fillStyle = TOK.slatePale; g.strokeStyle = TOK.ink; g.lineWidth = 1.5; g.beginPath(); g.moveTo(m.x, m.y); g.lineTo(m.x - 8, m.y + 14); g.lineTo(m.x + 8, m.y + 14); g.closePath(); g.fill(); g.stroke(); if (o.labels !== false) tag('mark ' + key, m.x + 10, m.y + 22, TOK.slatePale); } }
    g.restore();
  }

  // ================================================================== export
  K.add('prop', 'desk', desk);
  K.add('set', 'bedroom', makeSet('bedroom', { field: 'night', ink: 'line', floorY: BR.floorY, cams: BR.cams, layout: bedroomLayout, back: bedroomBack, front: bedroomFront }));
  K.add('set', 'classroom', makeSet('classroom', { field: 'moss', ink: 'ink', floorY: CL.floorY, cams: CL.cams, layout: classroomLayout, back: classroomBack, front: classroomFront }));
  K.add('set', 'ellieKitchen', makeSet('ellieKitchen', { field: 'night', ink: 'line', floorY: EK.floorY, cams: EK.cams, layout: ellieKitchenLayout, back: ellieKitchenBack }));
  K.add('set', 'bunkRoom', makeSet('bunkRoom', { field: 'plum', ink: 'line', floorY: BK.floorY, cams: BK.cams, layout: bunkLayout, back: bunkBack }));
  K.add('set', 'familyKitchen', makeSet('familyKitchen', { field: 'plum', ink: 'line', floorY: FK.floorY, cams: FK.cams, layout: familyKitchenLayout, back: familyKitchenBack, front: familyKitchenFront }));
  K.add('set', 'machineSpace', makeSet('machineSpace', { field: 'forest', ink: 'line', floorY: MS.counterY, cams: MS.cams, layout: machineSpaceLayout, back: machineSpaceBack, front: machineSpaceFront }));
  K.add('graphic', 'setGuides', setGuides);
  K.add('graphic', 'fanTick', fanTick);
  K.desk.DIM = DESK;
})(typeof window !== 'undefined' ? window : globalThis);
