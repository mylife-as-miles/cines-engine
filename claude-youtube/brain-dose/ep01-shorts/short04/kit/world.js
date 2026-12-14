/*!
 * world.js — POPW.short04: the sets and props for Brain Dose Short 04, "Why Anger Is Contagious" (standalone, 9:16,
 * 1080 x 1920, 24 fps, drawings on 2s). Owner: Short 04 sets. Sheet: short04/kit/world_sheet/.
 *
 * LOAD after pop_world.js and bd_research.js (and after Cast's people.js if the screens should show Cast's faces):
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../../../kit/bd_research.js"></script>
 *   <script src="../kit/world.js"></script>
 *   await BDR.fonts();          // Lato for the source cards, the labels, the names, the findings
 * ADDS ONE KEY to POPW, POPW.short04. Nothing in POPW, BDR or POPP is replaced, wrapped or patched; the palette is never
 * switched. Deterministic: no Math.random, no clock; motion only from opts.t (s) and state params, on 2s (d = floor(t*12)).
 *
 * CONVENTIONS
 *   Page px of a 1080 x 1920 frame, camera at rest (the page applies its pushes as a g transform; pass lw = LW / k).
 *   SETS  POPW.short04.<set>(g, opts) -> {name, bg, ink, anchors, front(g?)}: the field and the back layer; draw the
 *         cast, then res.front() for what stands in front of them. opts: x, y, scale (default 0, 0, 1), lw (default
 *         2.75), field (token or hex), ink (line colour), fill:false (no field), clip:false, bleed (px of field past the
 *         frame on every side, for pans and pull-backs; default 0), wobble (pen bow, default 1), t.
 *         Rects in anchors are {x, y, w, h} with x, y = TOP-LEFT; points are {x, y}; ys / xs are plain numbers.
 *   PROPS POPW.short04.<prop>(g, x, y, s, opts) -> anchors in output px. opts: rot (rad), lw (default 2.75), t.
 *   COLOUR (TOK, fixed hexes): forest #23432F, ochre #D8A84E, paper #FAF6EC, terracotta #C4553D for anger only, with
 *         their tints (cream #F3E6C8, line #F6EEDC, forestDeep, night, sage, ochreTint, road, shade, tea) and ink
 *         #1B1820; plum #7B5E8C only in a source card's [n] (BDR's look). Any colour within 28 RGB of #F8CC00/#E0B000,
 *         the lavenders or the #86CFEA glows throws. Wordless props: no logo, no brand, no real service, no numbers but
 *         the published group means, no brain.
 *   FIELDS teaRoom forest (cream line); city paper (forest line: the spheres are the only hot colour); conveyor
 *         forestDeep (cream line, ochre brass); researchCanvas and split cream (ink line).
 *
 * SETS
 *   teaRoom(g, {t, door 0 shut..1 open, click (s since it shut), steam true|0-1, cupJostle (int >= 1: the stand-in's
 *         rattle drawing; 0-1: a rattle on t), rattle 0-1, slosh 0-1, clink (s since), cup true|false|'saucer',
 *         picture, lamp, chair})   forest wall, floor y 1560 (skirting 1514); table x 360-960, top 1190, pedestal 715
 *         (front()); cup on its saucer at x 600 (s 1.15, handle left, Sam's side; front()); chair seat (250, 1345)
 *         facing +1; door x 850-1050, y 520-1560, hinged right, swings into the room; lamp x 590; empty picture left.
 *         -> anchors: floor, tableTop, skirt (ys); table, cup {base, rim, tea, handle, saucer, steam}, seat, chairBack,
 *            door {rect, handle (now), handleShut, hinge, opening, edge}, doorway, visitor (860, 1560), offstage
 *            (1170, 1560), entrance [offstage, doorway, visitor], exit [visitor, doorway, offstage], rest {x 822,
 *            y 1050, r 140, contact}, lap {405, 1182, r 136}, lamp, picture, cams {close, wide}.
 *   researchCanvas(g, {layout: 'faces' | 'recall' | 'means', t, ...})   cream, ink drawings.
 *     'faces'  two rows (participant side-on facing +1, a desk, a monitor on it); opts mood [a, b] (-1..1; Cast's
 *              POPP.short04.face when loaded, else a plain stand-in face), who [a, b], pw [nA, nB] (dots 0-6),
 *              pulse [a, b], hot [a, b], heads [[x, y], [x, y]] (bubble trails). Bubbles are in front().
 *              -> anchors: rows [{seat, floor, desk {x0, x1, y}, screen (rect), face {x, y, r}, bubble, sphere}],
 *                 source {60, 292}. Seats (190, 950) / (190, 1400); desks y 832 / 1282, x 300-960; screens (770, 640) /
 *                 (770, 1090) 330 x 250; faces r 96; bubbles (300, 552) / (300, 1002).
 *     'recall' one participant (seat (250, 1380), desk y 1262, x 340-800) + front(): the memory frame at (600, 760),
 *              460 x 320; opts grow 0-1, open 0-1, hot (terracotta edge), u (the incident 0-1), trail (true: thought
 *              dots from anchors.head), paths 0-1 (they draw out of the opened halves). Pan with opts.y.
 *              -> anchors: seat, floor, desk, frame (rect + cx, cy), head {330, 1020}, paths [left, right] (ends).
 *     'means'  the optional [1] graphic on the canvas (meansGraphic at x 60-950, y 540). -> anchors.means (box).
 *   city(g, {t})   paper sky (y 240-480 clear for the label), low far blocks (tops 520-680) on the far pavement 1120,
 *         a road, the near pavement 1420; no signs, text or logos. -> anchors: ground 1420, far 1120 (ys), near
 *         [{175, 1420}, {520, 1420}, {860, 1420}], farMarks [{330, 1120}, {640, 1120}], holdNear y 1020, holdFar y 880,
 *         label {540, 380}, sky (rect), scale {near .84, far .5}, r {near 48, far 30}.
 *   conveyor(g, {t, clicks | phase (clicks, 3 to a 60 px slat) | slats, speed (clicks/s; with t), clock (machineClock
 *         opts), stop (true or s since), tick, heap (n), portal, lamp})   forestDeep; belt top y 1300, drums x 90 /
 *         990 r 74 (front()); top run moves left; ratchet 12 teeth, one tooth a click; pawl lifts on a tick; the
 *         replays ride out of a dark portal x 930-1130, y 560-1300 (back); lamp above it: ochre while running, dark
 *         when stopped. -> anchors: beltTop 1300, floor 1490 (ys), belt {x0, x1, y}, ends {L, R}, drums [{x, y, r}],
 *         station {650, 1300}, enter {1220, 1300}, heap {780, 1318, r 44: base behind the belt band}, sam {360, 1300}, off {170, 1490},
 *         portal (rect), lamp, label {540, 380}, clicks, stopped. The heap and portal are the back layer: whatever the
 *         page draws between conveyor() and res.front() stands behind the belt (that is the behind hook).
 *   split(g, {rum, reap, observer (s since each cue; undefined = at rest, < 0 = not yet), frameY (800; 760 for
 *         the results), heads, results [t1, t2, t3] (front()), wording 'script' | 'precise'})   cream; divider x 540,
 *         y 500-1400; RUMINATION (295, 572) / REAPPRAISAL (755, 572); frames 380 x 270 at (295, frameY) /
 *         (755, frameY): left repeats (copies stack, a loop arrow), right pulls back and an observer appears.
 *         Also desks (default on) and slide (px the left desk and seat move out with their sitter for the results).
 *         -> anchors: divider, cols [295, 755], heads, frames [rect + cx, cy], seats [{200, 1340}, {650, 1340}],
 *            desks [{300-500}, {740-960}] top 1257, floor 1490,
 *            results (rect x 70-510, y 1010-1380), source {60, 292}.
 *
 * PROPS
 *   sphere(g, x, y, r, {state 'rest'|'spin'|'bounce'|'settle'|'thud'|'wobble', t, spin (turns/s), height (bounce,
 *         radii), amp, loop, squash (number: sy, area kept; or [sx, sy]), sq ([sx, sy], Cast's), outline (dashed
 *         memory look), outlineColour, alpha, lw, seam, seams, highlight, fx, fxColour})   (x, y) = centre at rest;
 *         squash pivots on the contact point. -> {centre, top, bottom, contact, left, right, cradle {L, R},
 *         hug {L, R}, r, rx, ry, state}
 *   sphereState(state, t, o) -> {d, dy (radii), sx, sy, rot, turn, fx, done}: bounce 6-drawing cycle; settle 5;
 *         thud 4 (impact lines 2); wobble 6 (or loop).
 *   heap(g, x, y, n, {r 44, seed, lw})   a mound of spheres on base y. -> {n, top, next (where the next lands), spheres}
 *   toss(a, b, u, {lift 120}) -> {x, y}: a point on the arc from a to b (u 0-1), for a sphere passed hand to hand.
 *   teaCup(g, x, y, s, {part 'all'|'cup'|'saucer', tilt (rad), slosh 0-1, rattle 0-1, jostle (int), clink (s since),
 *         steam, handle -1|1, t, fxColour})   paper cup, ochre band, cream saucer; origin = the saucer's base ('cup':
 *         the cup's base). -> {base, rim, tea, handle, saucer, steam}
 *   cupInHand(g, a, {scale .85, lw, steam, t})   a = Cast's cup argument {x, y, tilt, s, handle, slosh, facing}: the
 *         cup's body centre on (a.x, a.y), its handle toward a.handle (the fist). -> teaCup's anchors.
 *   door(g, {x0, x1, y0, y1, handleY}, u, {click, lw, field, ink})   the tea room's door on its own. -> door anchors
 *   monitor(g, x, y, w, h, {mood, who, faceR, standTo, lw})   centre origin; plain bezel, no brand; the screen's inner
 *         border turns terracotta for an angry face, ochre for a happy one. -> {screen, centre, face, foot}
 *   face(g, x, y, r, mood, {who, lw, standIn})   Cast's POPP.short04.face if loaded (s = r / 80), else a stand-in.
 *   faceGrid(g, x, y, {cols 3, rows 2, w 240, h 190, gap 26, moods [], who [], lw})   top-left origin. -> {cells, box}
 *   desk(g, x0, x1, y, {legs, floor, lw})   ochre top 18 px. chair(g, x, y, {facing, floor, lw}) seat top (x, y).
 *   pwBubble(g, x, y, s, {n 0-6, to [x, y], hot, lw})   masked dots and a padlock only. -> {x, y, w, h, dots}
 *   passwordCard(g, x, y, s, {show 'dots'|'text', n, lw})   centre origin; the invented password MAPLE-47 (no service).
 *   meansGraphic(g, x, y, w, {t, lw})   GROUP MEANS, anger/irritation on the full 1-7 scale: 2.53 after angry faces,
 *         2.05 after happy faces (Kelly et al. 2016); no change over time. -> box
 *   memoryFrame(g, x, y, w, h, {open 0-1, grow 0-1, edge, content(g, x, y, w, h), paths 0-1, pathTo [[x, y], [x, y]],
 *         outline, lw})   centre origin; splits down its middle when open. -> {rect, halves, paths}
 *   handoffMini(g, x, y, s, {u 0-1, outline, lw})   the incident as a pictogram: a visitor hands a sphere to a seated
 *         figure at a table (u 0 held by the visitor, 1 in the seated one's arms).
 *   machineClock(t, {speed 6 clicks/s | fn(t) -> clicks, start, stopAt, wind 1 s, offset, perPass 24})
 *         -> {d, clicks, slats, travel (px), pass, passU, tick, moving, stopped}. machineCues(t0, t1, o) -> [{t, clicks,
 *         n, pass}] (the drawings where it clicks, for sound).
 * TYPE (BDR's look; needs bd_research.js's fonts)
 *   label(g, 'contagion'|'rumination'|'reappraisal'|string|[lines], x, y, {t, size 64, maxW 890})   a term board,
 *         cream, ink edge, forest caps (Lato Black, >= 44 px), centre origin, 3-drawing drop-in. -> box at rest
 *   year(g, text, x, y, {t, size 150}), name(g, text, x, y, {t, size 58})   baselines; pop / underline wipe in.
 *   namesCard(g, {x 540, dy, t {card, year, names [3]}, card})   2008 and Rebecca Ray, Frank Wilhelm, James Gross
 *         on a paper card x 200-880, y 560-1160 (year baseline 740, names 880 / 980 / 1080). -> anchors
 *   splitLabel(g, text, x, y, {t, colour, rule})   Lato Black 44, centred, an ochre rule. -> box
 *   finding(g, 'up', text, x, y, maxW, {t, size 44})   y = the first line's middle. -> height
 *   results(g, {t [3], x 70, y 1010, w 440, size 44, wording 'script'|'precise'})   the three findings, no numbers:
 *         script: more anger / more persistent thinking / greater physiological signs of stress; precise: ... /
 *         greater sympathetic nervous system activation. -> {x, y, w, h, items}
 *   sourceCard(g, n, x 60, y 292, {t, scale 1.15, maxW 890, pulse})   page 2's reference exactly (authors bold,
 *         journal and volume italic, hanging indent), BDR's card. -> {x, y, w, h, lines}; 1.15: 4 lines, h 189
 *         (to y 481); 1.0: 3 lines, h 130 (to y 422).  sourceText(n) -> the plain string.
 *   TEXT, SAFE {x0 60, x1 950, y0 240, y1 1500, railX 950, railY 1000, labelY [280, 470]}, guides(g, {alpha}).
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW) throw new Error('short04/kit/world.js: load pop_world.js first');
  if (POPW.short04) return;
  const TAU = Math.PI * 2, FW = 1080, FH = 1920, DEG = Math.PI / 180;
  const SANS = '"Lato", "Inter", Arial, sans-serif';

  // ------------------------------------------------------------------ colour
  const hex2 = h => { let s = String(h).replace('#', ''); if (s.length === 3) s = s.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
  function mix(a, b, t) { const A = hex2(a), B = hex2(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('').toUpperCase(); }
  const B0 = { forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', terracotta: '#C4553D', cream: '#F3E6C8', line: '#F6EEDC', ink: '#1B1820', soft: '#6B6470', plum: '#7B5E8C', rule: '#D9D1BF' };
  const TOK = Object.freeze(Object.assign({}, B0, {
    forestDeep: mix(B0.forest, B0.ink, 0.3), night: mix(B0.forest, B0.ink, 0.62), leaf: mix(B0.forest, B0.paper, 0.1),
    sage: mix(B0.forest, B0.paper, 0.62), ochreDeep: mix(B0.ochre, B0.ink, 0.28), ochreTint: mix(B0.ochre, B0.paper, 0.45),
    road: mix(B0.ochre, B0.paper, 0.8), shade: mix(B0.terracotta, B0.ink, 0.3), tea: mix(B0.ochre, B0.ink, 0.45),
    skin: mix(B0.ochre, B0.paper, 0.5),
  }));
  const FIELD = { teaRoom: 'forest', researchCanvas: 'cream', city: 'paper', conveyor: 'forestDeep', split: 'cream' };
  const INK = { teaRoom: 'line', researchCanvas: 'ink', city: 'forest', conveyor: 'line', split: 'ink' };
  const BANNED = ['#F8CC00', '#E0B000', '#B7A6E3', '#E4DCF6', '#8F7CC2', '#9C8AB0', '#DCD3E3', '#B08FEA', '#E6D6FF',
    '#86CFEA', '#CDEFFA', '#7FD3F5', '#BFEFFF', '#6CC3F2'].map(hex2);
  function rgbOf(c) {
    if (typeof c !== 'string') return null;
    const s = c.trim();
    if (/^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i.test(s)) return hex2(s.slice(0, 7));
    const m = s.match(/^rgba?\(([^)]+)\)/i); if (m) return m[1].split(',').slice(0, 3).map(parseFloat);
    return null;
  }
  const isBanned = c => { const p = rgbOf(c); return !!p && BANNED.some(b => Math.hypot(p[0] - b[0], p[1] - b[1], p[2] - b[2]) < 28); };
  function col(c, d) {
    if (c == null || c === true) c = d;
    const v = (typeof c === 'string' && TOK[c]) ? TOK[c] : (typeof c === 'string' && c[0] === '#') ? c : POPW.col(c);
    if (isBanned(v)) throw new Error('POPW.short04: ' + c + ' is banned here (no #F8CC00, no lavender, no #86CFEA)');
    return v;
  }

  // ------------------------------------------------------------------ helpers (POPW's own conventions, copied)
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => u * u * (3 - 2 * u);
  const hash = (a, b) => { const h = Math.imul((a | 0) ^ 0x45d9f3b, 0x27d4eb2d) ^ Math.imul((b | 0) + 0x165667b1, 0x85ebca6b); return (h ^ (h >>> 15)) | 0; };
  const jit = (i, s) => ((hash(i, s) >>> 0) % 1000) / 1000 - 0.5;
  const before = t => t != null && D2(t) < 0;                       // t given and the cue not reached yet
  const prog = (t, n) => { if (t == null) return 1; const d = D2(t); return d < 0 ? 0 : d >= n ? 1 : (d + 1) / (n + 1); };
  function deepFreeze(o) { for (const k in o) if (o[k] && typeof o[k] === 'object') deepFreeze(o[k]); return Object.freeze(o); }
  const copy = o => JSON.parse(JSON.stringify(o));
  function mkPen(g, seed, wob) {
    const r = POPW.rng(seed), w = wob == null ? 1 : wob;
    const P = {
      to(x1, y1, x2, y2) { const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, b = (r() - 0.5) * 2 * Math.min(L * 0.006, 2.4) * w; g.quadraticCurveTo((x1 + x2) / 2 - dy / L * b, (y1 + y2) / 2 + dx / L * b, x2, y2); },
      line(x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); P.to(x1, y1, x2, y2); g.stroke(); },
      poly(pts, close, fill) {
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) P.to(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
        if (close) { const l = pts[pts.length - 1]; P.to(l[0], l[1], pts[0][0], pts[0][1]); g.closePath(); }
        if (fill) { g.fillStyle = fill; g.fill(); }
        g.stroke();
      },
      rect(x, y, w2, h, fill) { P.poly([[x, y], [x + w2, y], [x + w2, y + h], [x, y + h]], true, fill); },
    };
    return P;
  }
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw != null ? o.lw : 2.75) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'ink');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) / DEG).scale(s, s);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); for (const k of ['w', 'h', 'r']) if (p[k] != null) r[k] = p[k] * s; return r; });
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const ls = (g, px) => { if ('letterSpacing' in g) g.letterSpacing = (+px || 0).toFixed(2) + 'px'; };
  const font = (g, w, px, it) => { g.font = `${it ? 'italic ' : ''}${w} ${px}px ${SANS}`; };

  // ------------------------------------------------------------------ the set framework (Short 03's, + bleed)
  function makeSet(name, def) {
    return function (g, opts) {
      const o = Object.assign({}, opts || {});
      const k = o.scale || 1, x = o.x || 0, y = o.y || 0, bl = o.bleed || 0;
      const lwOut = o.lw != null ? o.lw : 2.75 * k;
      const bg = col(o.field != null ? o.field : o.bg, FIELD[name]), ink = col(o.ink, INK[name]);
      const F = { name, k, lw: lwOut / k, bg, ink, deep: mix(bg, TOK.ink, 0.32), t: o.t || 0, d: D2(o.t), bleed: bl, seed: (o.seed || 0) * 7919 };
      const enter = gg => {
        gg.save(); gg.translate(x, y); gg.scale(k, k);
        if (o.clip !== false) { gg.beginPath(); gg.rect(-bl, -bl, FW + 2 * bl, FH + 2 * bl); gg.clip(); }
        gg.lineCap = 'round'; gg.lineJoin = 'round'; gg.lineWidth = F.lw; gg.strokeStyle = ink;
      };
      enter(g);
      if (o.fill !== false) { g.fillStyle = bg; g.fillRect(-bl, -bl, FW + 2 * bl, FH + 2 * bl); }
      const A = def.back(g, o, F, mkPen(g, 404 + F.seed + name.length * 17, o.wobble)) || {};
      g.restore();
      const xf = p => { const q = Object.assign({}, p); q.x = x + p.x * k; q.y = y + p.y * k; for (const kk of ['w', 'h', 'r']) if (q[kk] != null) q[kk] *= k; if (q.cx != null) q.cx = x + p.cx * k; if (q.cy != null) q.cy = y + p.cy * k; return q; };
      const res = { name, bg, ink, anchors: mapA(A.anchors || {}, xf), hasFront: !!def.front };
      for (const key in (A.ys || {})) res.anchors[key] = y + A.ys[key] * k;
      for (const key in (A.xs || {})) res.anchors[key] = x + A.xs[key] * k;
      for (const key in (A.vals || {})) res.anchors[key] = A.vals[key];
      res.front = function (g2) {
        if (!def.front) return; const gg = g2 || g;
        enter(gg); def.front(gg, o, F, mkPen(gg, 505 + F.seed + name.length * 17, o.wobble), A); gg.restore();
      };
      return res;
    };
  }

  // ================================================================== THE SPHERE (anger)
  const SPH = { tilt: -18 * DEG, seam: 0.35, hl: { x: -0.42, y: -0.46, rx: 0.17, ry: 0.095, rot: -35 * DEG } };
  const BOUNCE_U = [0, 0.62, 0.95, 0.95, 0.62, 0.1], BOUNCE_Q = [[1.14, 0.86], [0.93, 1.08], [1, 1], [1, 1], [0.94, 1.07], [1.03, 0.97]];
  const SETTLE = [[-0.4, 0.97, 1.03], [0, 1.14, 0.86], [-0.1, 0.96, 1.04], [0, 1.04, 0.96], [0, 0.99, 1.01]];
  const THUD = [[0, 1.24, 0.78], [0, 0.94, 1.06], [0, 1.04, 0.96], [0, 1, 1]];
  const WOBBLE = [0, 0.07, -0.055, 0.035, -0.018, 0.008], WOBBLE_LOOP = [0.05, 0, -0.05, 0];
  function sphereState(state, t, o) {
    o = o || {}; state = state || 'rest';
    const d = Math.max(0, D2(t)), S = { state, d, dy: 0, sx: 1, sy: 1, rot: 0, turn: 0, fx: null, done: true };
    const spin = o.spin != null ? o.spin : state === 'spin' ? 0.5 : 0;
    S.turn = t == null ? 0 : spin * d / 12;
    if (state === 'bounce') {
      const c = d % 6, H = o.height == null ? 0.9 : o.height;
      S.dy = -BOUNCE_U[c] * H; S.sx = BOUNCE_Q[c][0]; S.sy = BOUNCE_Q[c][1]; S.fx = c === 0 ? 'land' : null; S.done = false;
    } else if (state === 'settle') {
      if (d < SETTLE.length) { const q = SETTLE[d]; S.dy = q[0]; S.sx = q[1]; S.sy = q[2]; S.done = false; S.fx = d === 1 ? 'land' : null; }
    } else if (state === 'thud') {
      const q = THUD[Math.min(d, THUD.length - 1)]; S.sx = q[1]; S.sy = q[2]; S.done = d >= THUD.length - 1; S.fx = d < 2 ? 'thud' : null;
    } else if (state === 'wobble') {
      const a = o.amp == null ? 1 : o.amp;
      if (o.loop) { S.rot = WOBBLE_LOOP[d % 4] * a; S.done = false; } else { S.rot = (d < WOBBLE.length ? WOBBLE[d] : 0) * a; S.done = d >= WOBBLE.length; }
    }
    return S;
  }
  function sphere(g, x, y, r, o) {
    o = o || {}; r = Math.max(0.5, +r || 0);
    const S = sphereState(o.state, o.t, o);
    let sx = 1, sy = 1; const q = o.sq != null ? o.sq : o.squash;
    if (Array.isArray(q)) { sx = +q[0] || 1; sy = +q[1] || 1; } else if (typeof q === 'number' && q > 0 && q !== 1) { sy = q; sx = 1 / q; }
    sx *= S.sx; sy *= S.sy;
    const lwIn = o.lw != null ? o.lw : 2.75, lw = Math.max(0.75, Math.min(lwIn, r * 0.085));
    const cy0 = y + r, lift = S.dy * r;
    const fill = col(o.colour, 'terracotta'), shade = o.colour ? mix(fill, TOK.ink, 0.3) : TOK.shade;
    g.save();
    g.globalAlpha *= o.alpha == null ? 1 : cl01(o.alpha);
    g.translate(x, cy0); if (S.rot) g.rotate(S.rot); g.translate(0, lift); g.scale(sx, sy); g.translate(0, -r);
    const L = lw / Math.sqrt(sx * sy);
    g.lineCap = 'round'; g.lineJoin = 'round';
    const disc = () => { g.beginPath(); g.arc(0, 0, r, 0, TAU); };
    if (o.outline) {
      g.lineWidth = L * 1.15; g.strokeStyle = col(o.outlineColour, 'line');
      g.setLineDash([Math.max(4, r * 0.17), Math.max(3, r * 0.12)]); disc(); g.stroke();
    } else {
      g.fillStyle = shade; disc(); g.fill();
      g.save(); disc(); g.clip();
      g.fillStyle = fill; g.beginPath(); g.arc(-r * 0.12, -r * 0.16, r * 0.94, 0, TAU); g.fill();
      if (r >= 16 && o.seams !== false) {
        g.rotate(SPH.tilt); g.strokeStyle = shade; g.lineWidth = L * 0.85;
        const ph = (o.seam == null ? SPH.seam : o.seam) + S.turn * TAU;
        for (const p of [ph, ph + Math.PI / 2]) {
          const sn = Math.sin(p), cs = Math.cos(p), rx = Math.max(0.5, r * Math.abs(sn)), right = sn * cs > 0;
          g.beginPath(); g.ellipse(0, 0, rx, r, 0, right ? -Math.PI / 2 : Math.PI / 2, right ? Math.PI / 2 : Math.PI * 1.5); g.stroke();
        }
      }
      g.restore();
      if (r >= 12 && o.highlight !== false) {
        g.save(); g.globalAlpha *= 0.92; g.fillStyle = TOK.paper;
        g.beginPath(); g.ellipse(SPH.hl.x * r, SPH.hl.y * r, SPH.hl.rx * r, SPH.hl.ry * r, SPH.hl.rot, 0, TAU); g.fill(); g.restore();
      }
      g.lineWidth = L; g.strokeStyle = col(o.ink, 'ink'); disc(); g.stroke();
    }
    g.restore();
    const rx = r * sx, ry = r * sy, yc = cy0 + lift - ry;
    if (S.fx && o.fx !== false) {   // impact lines at the contact, outward and up
      g.save(); g.globalAlpha *= o.alpha == null ? 1 : cl01(o.alpha);
      g.strokeStyle = col(o.fxColour, 'line'); g.lineWidth = Math.max(1.5, lwIn * 1.1); g.lineCap = 'round';
      const n = S.fx === 'thud' ? 3 : 2;
      for (const sg of [-1, 1]) for (let i = 0; i < n; i++) {
        const a = (18 + i * 26) * DEG, x0 = x + sg * rx * (0.82 + 0.06 * i), y0 = cy0 - r * (0.05 + 0.16 * i), len = r * (0.3 - 0.05 * i);
        seg(g, x0 + sg * r * 0.08 * Math.cos(a), y0 - r * 0.08 * Math.sin(a), x0 + sg * (r * 0.08 + len) * Math.cos(a), y0 - (r * 0.08 + len) * Math.sin(a));
      }
      if (S.fx === 'thud') for (const sg of [-1, 1]) seg(g, x + sg * rx * 1.08, cy0, x + sg * rx * 1.42, cy0);
      g.restore();
    }
    const c35 = Math.cos(35 * DEG), s35 = Math.sin(35 * DEG);
    return {
      centre: { x, y: yc }, top: { x, y: yc - ry }, bottom: { x, y: cy0 + lift }, contact: { x, y: cy0 },
      left: { x: x - rx, y: yc }, right: { x: x + rx, y: yc },
      cradle: { L: { x: x - rx * c35, y: yc + ry * s35 }, R: { x: x + rx * c35, y: yc + ry * s35 } },
      hug: { L: { x: x - rx * 0.98, y: yc - ry * 0.12 }, R: { x: x + rx * 0.98, y: yc - ry * 0.12 } }, r, rx, ry, state: S,
    };
  }
  const HEAP_ROWS = [5, 4, 4, 3, 2, 1];
  function heapLayout(x, y, n, r, seed) {
    const out = []; let k = 0;
    for (let row = 0; row < HEAP_ROWS.length && k < n; row++) {
      const m = HEAP_ROWS[row];
      for (let i = 0; i < m && k < n; i++, k++) out.push({ x: x + (i - (m - 1) / 2) * r * 1.92 + (row % 2) * r * 0.22 + jit(k, seed) * r * 0.14, y: y - r - row * r * 1.62 + jit(k, seed + 7) * r * 0.08, seam: 0.35 + jit(k, seed + 13) * 2.4 });
    }
    for (; k < n; k++) out.push({ x: x + jit(k, seed) * r * 2, y: y - r - (HEAP_ROWS.length + (k - 19)) * r * 1.5, seam: 0.35 + jit(k, seed + 13) * 2.4 });
    return out;
  }
  function heap(g, x, y, n, o) {
    o = o || {}; const r = o.r || 44, seed = 911 + (o.seed || 0), N = Math.max(0, Math.round(n || 0));
    const P = heapLayout(x, y, N, r, seed);
    for (const p of P) sphere(g, p.x, p.y, r, { lw: o.lw, seam: p.seam });
    const nx = heapLayout(x, y, N + 1, r, seed)[N];
    return { n: N, top: P.length ? { x: P[P.length - 1].x, y: P[P.length - 1].y - r } : { x, y }, next: { x: nx.x, y: nx.y, r }, spheres: P.map(p => ({ x: p.x, y: p.y, r })) };
  }
  function toss(a, b, u, o) {
    const ax = a.x != null ? a.x : a[0], ay = a.y != null ? a.y : a[1], bx = b.x != null ? b.x : b[0], by = b.y != null ? b.y : b[1];
    const lift = (o && o.lift != null) ? o.lift : 120, v = cl01(u);
    return { x: lerp(ax, bx, v), y: lerp(ay, by, v) - lift * Math.sin(v * Math.PI) };
  }

  // ================================================================== THE CUP AND SAUCER
  // s 1: saucer 132 x 20 (its top at -7), cup base -10, rim -80 (84 wide), ochre band -66..-57, handle loop at x +-44
  const CUP = { saucerY: -7, rx: 66, ry: 10, base: -10, rim: -70, wRim: 42, wBase: 24, band: [-56, -47], hx: 44, hy: -40, grip: 58 };
  function cupLocal(part, hs) {
    const b = part === 'cup' ? 0 : CUP.base;
    return { base: { x: 0, y: 0 }, rim: { x: 0, y: b + CUP.rim }, tea: { x: 0, y: b + CUP.rim + 1 }, handle: { x: hs * CUP.grip, y: b + CUP.hy },
      saucer: { x: 0, y: CUP.saucerY, w: CUP.rx * 2 }, steam: { x: 0, y: b + CUP.rim - 16 } };
  }
  const RATTLE = [[0, 0, 0], [7, 0.09, 8], [-6, -0.07, 2], [4, 0.05, 5], [-2, -0.02, 0], [1, 0.01, 1]];
  function cupDraw(g, o, lw) {
    const part = o.part || 'all', hs = o.handle === 1 ? 1 : -1, d = Math.max(0, D2(o.t));
    let jx = 0, jr = 0, jy = 0;
    if (o.jostle != null && o.jostle >= 1) { const q = RATTLE[((Math.round(o.jostle) - 1) % 5) + 1]; jx = q[0]; jr = q[1]; jy = q[2]; }
    else if (cl01(o.rattle) > 0) { const a = cl01(o.rattle), q = RATTLE[1 + (d % 5)]; jx = q[0] * a; jr = q[1] * a; jy = q[2] * a; }
    const cd = o.clink != null ? D2(o.clink) : -1;
    if (cd >= 0 && cd < 3) jy += [4, 1.5, 0][cd];
    const tilt = o.tilt || 0, slosh = cl01(o.slosh), b = part === 'cup' ? 0 : CUP.base;
    if (part !== 'cup') {   // the saucer: a cream dish and its well
      g.beginPath(); g.ellipse(0, CUP.saucerY, CUP.rx, CUP.ry, 0, 0, TAU); g.fillStyle = TOK.cream; g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; g.beginPath(); g.ellipse(0, CUP.saucerY - 1, CUP.rx * 0.58, CUP.ry * 0.45, 0, 0, TAU); g.stroke(); g.restore();
    }
    if (part !== 'saucer') {
      g.save(); g.translate(jx, b - jy); g.rotate(jr + tilt);
      // the handle (behind the body's edge): a paper ring, the outer half
      const a0 = hs > 0 ? -Math.PI / 2 : Math.PI / 2, a1 = hs > 0 ? Math.PI / 2 : Math.PI * 1.5;
      g.beginPath(); g.ellipse(hs * CUP.hx, CUP.hy, 17, 21, 0, a0, a1); g.ellipse(hs * CUP.hx, CUP.hy, 8, 11, 0, a1, a0, true); g.closePath();
      g.fillStyle = TOK.paper; g.fill(); g.stroke();
      // the body
      const body = () => { g.beginPath(); g.moveTo(-CUP.wRim, CUP.rim); g.lineTo(CUP.wRim, CUP.rim); g.quadraticCurveTo(CUP.wRim - 1, -12, CUP.wBase, 0); g.lineTo(-CUP.wBase, 0); g.quadraticCurveTo(-CUP.wRim + 1, -12, -CUP.wRim, CUP.rim); g.closePath(); };
      body(); g.fillStyle = TOK.paper; g.fill();
      g.save(); body(); g.clip(); g.fillStyle = TOK.ochre; g.fillRect(-60, CUP.band[0], 120, CUP.band[1] - CUP.band[0]); g.restore();
      body(); g.stroke();
      // the rim and the tea (the surface stays near level; slosh rocks it)
      g.beginPath(); g.ellipse(0, CUP.rim, CUP.wRim, 6.5, 0, 0, TAU); g.fillStyle = TOK.paper; g.fill(); g.stroke();
      const wave = slosh * 0.24 * [1, -0.7, 0.5, -0.3][d % 4], la = -(jr + tilt) * 0.85 + wave;
      g.save(); g.beginPath(); g.ellipse(0, CUP.rim, CUP.wRim - 3, 5, 0, 0, TAU); g.clip();
      g.beginPath(); g.ellipse(0, CUP.rim + 1.5, CUP.wRim - 6, 4, la, 0, TAU); g.fillStyle = TOK.tea; g.fill(); g.restore();
      if (slosh > 0.5) { g.fillStyle = TOK.tea; for (const sx of [-1, 1]) { g.beginPath(); g.arc(sx * 16 + wave * 30, CUP.rim - 10 - slosh * 8 + (sx > 0 ? 4 : 0), 3.2, 0, TAU); g.fill(); g.stroke(); } }
      g.restore();
      // rattle ticks either side
      if (Math.abs(jx) > 1.5) { g.save(); g.strokeStyle = col(o.fxColour, 'line'); g.lineWidth = lw * 1.1; for (const sx of [-1, 1]) { seg(g, sx * 62 + jx, b - 62, sx * 74 + jx, b - 70); seg(g, sx * 64 + jx, b - 42, sx * 78 + jx, b - 44); } g.restore(); }
    }
    // steam: three cream wisps, on 2s (a 6-drawing cycle); strength 0-1 thins them out
    const st = o.steam === true ? 1 : cl01(o.steam);
    if (st > 0 && part !== 'saucer') {
      g.save(); g.strokeStyle = TOK.line; g.lineWidth = lw * 1.05; g.lineCap = 'round';
      const y0 = b + CUP.rim - 14 - jy;
      [-16, 0, 16].forEach((ox, i) => {
        if (st < 0.5 && i !== 1) return;
        const ph = (d + i * 2) % 6; g.globalAlpha = 0.88 * Math.min(1, st * 1.4);
        g.beginPath();
        for (let k = 0; k <= 7; k++) { const yy = y0 - k * 12 - ph * 2.5, xx = jx + ox + Math.sin(k * 0.9 + ph * 1.05 + i) * 6 * (1 + k * 0.08); if (!k) g.moveTo(xx, yy); else g.lineTo(xx, yy); }
        g.stroke();
      });
      g.restore();
    }
    // the clink: three short lines off the cup's foot, away from the handle (3 drawings)
    if (cd >= 0 && cd < 3) {
      g.save(); g.strokeStyle = col(o.fxColour, 'line'); g.lineWidth = lw * 1.1; const cx = -hs * 46, cy = b - 10, L = [16, 20, 12][cd];
      for (const a of [-20, -48, -76]) { const r0 = 10, u = [Math.cos(a * DEG) * -hs, Math.sin(a * DEG)]; seg(g, cx + u[0] * r0, cy + u[1] * r0, cx + u[0] * (r0 + L), cy + u[1] * (r0 + L)); }
      g.restore();
    }
    return cupLocal(part, hs);
  }
  const teaCup = (g, x, y, s, o) => prop(g, x, y, s, o, (gg, o2, lw) => cupDraw(gg, o2, lw));
  function cupInHand(g, a, o) {
    o = Object.assign({}, o || {}); a = a || {};
    const s = (o.scale || 0.85) * (a.s || 1), fac = (a.facing || 1) < 0 ? -1 : 1;
    const hx = a.handle ? (Array.isArray(a.handle) ? a.handle[0] : a.handle.x) : null;
    const hs = hx != null ? (Math.sign(hx - a.x) || -fac) : -fac;
    const cx = 0, cy = -CUP.rim / 2;   // the body's middle is 35 above the cup's base: shift it onto (a.x, a.y)
    return prop(g, a.x, a.y, s, { rot: a.tilt || 0, lw: o.lw }, (gg, o2, lw) => { gg.translate(cx, cy); const r = cupDraw(gg, Object.assign({}, o, { part: 'cup', handle: hs, slosh: a.slosh || 0, rot: 0 }), lw); return mapA(r, p => Object.assign({}, p, { x: p.x + cx, y: p.y + cy })); });
  }

  // ================================================================== THE DOOR (tea room)
  function doorDraw(g, P, D, u, click, F) {
    const w = D.x1 - D.x0, h = D.y1 - D.y0, hy = D.handleY || D.y0 + h * 0.5;
    P.poly([[D.x0 - 16, D.y1], [D.x0 - 16, D.y0 - 16], [D.x1 + 16, D.y0 - 16], [D.x1 + 16, D.y1]], false);
    g.fillStyle = TOK.night; g.fillRect(D.x0, D.y0, w, h);
    g.fillStyle = mix(TOK.night, F.bg, 0.3); g.fillRect(D.x0, D.y1 - 70, w, 70);
    const th = cl01(u) * 80 * DEG, cw = Math.cos(th), sn = Math.sin(th);
    const cd = click != null ? D2(click) : -1, jx = cd === 0 ? 3 : cd === 1 ? -1 : 0;
    const xf = D.x1 - w * cw + jx, up = sn * h * 0.021, dn = sn * h * 0.044;
    P.poly([[D.x1, D.y0], [xf, D.y0 - up], [xf, D.y1 + dn], [D.x1, D.y1]], true, F.leaf || TOK.leaf);
    const at = (s, v) => { const yT = lerp(D.y0 - up, D.y0, s), yB = lerp(D.y1 + dn, D.y1, s); return [lerp(xf, D.x1, s), lerp(yT, yB, v)]; };
    if (w * cw > 34) for (const [v0, v1] of [[0.07, 0.44], [0.56, 0.93]]) P.poly([at(0.17, v0), at(0.83, v0), at(0.83, v1), at(0.17, v1)], true);
    const hv = (hy - D.y0) / h, hp = at(0.1, hv), hr = 11 * (0.55 + 0.45 * cw);
    g.save(); g.fillStyle = TOK.ochre; g.strokeStyle = TOK.ink; g.lineWidth = Math.max(1.5, g.lineWidth);
    g.beginPath(); g.arc(hp[0], hp[1], hr, 0, TAU); g.fill(); g.stroke();
    g.beginPath(); g.roundRect(hp[0], hp[1] - 4, 26 * cw + 4, 8, 4); g.fill(); g.stroke(); g.restore();
    if (cd >= 0 && cd < 3) {   // the click: ticks off the latch side of the frame
      const L = [22, 26, 16][cd];
      for (const a of [-34, 0, 34]) { const ux = -Math.cos(a * DEG), uy = Math.sin(a * DEG); seg(g, D.x0 - 16 + ux * 24, hy + uy * 24, D.x0 - 16 + ux * (24 + L * 0.8), hy + uy * (24 + L * 0.8)); }
    }
    return { rect: { x: D.x0, y: D.y0, w, h }, handle: { x: hp[0], y: hp[1] }, handleShut: { x: D.x0 + w * 0.1, y: hy }, hinge: { x: D.x1, y: hy },
      opening: { x: D.x0, y: D.y0, w: Math.max(0, xf - D.x0), h }, edge: { x: xf, y: (D.y0 + D.y1) / 2 }, u: cl01(u) };
  }
  function doorProp(g, D, u, o) {
    o = o || {};
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = o.lw != null ? o.lw : 2.75; g.strokeStyle = col(o.ink, 'line');
    const bg = col(o.field, 'forest');
    const a = doorDraw(g, mkPen(g, 77 + (o.seed || 0), o.wobble), D, u, o.click, { bg, leaf: mix(bg, TOK.paper, 0.1) });
    g.restore(); return a;
  }

  // ================================================================== 1. THE TEA ROOM
  const TEA = deepFreeze({
    floor: 1560, skirt: 1514, tableTop: 1190, tableX0: 360, tableX1: 960, slab: 26, ped: 715, pedW: 30, footRx: 120,
    cupX: 600, cupS: 1.15, door: { x0: 850, x1: 1050, y0: 520, y1: 1560, handleY: 1040 },
    seat: { x: 250, y: 1345 }, chair: { x0: 140, x1: 330, back: 140, backTop: 1010, legs: [165, 312] },
    rest: { x: 822, y: 1050, r: 140 }, lap: { x: 405, y: 1182, r: 136 }, visitor: { x: 860, y: 1560 },
    doorway: { x: 950, y: 1560 }, offstage: { x: 1170, y: 1560 },
    lamp: { x: 590, top: 560, bottom: 636 }, picture: { x: 210, y: 372, w: 176, h: 212 },
    cams: { close: { k: 1.25, px: 630, py: 1040, fx: 540, fy: 1000 }, wide: { k: 1, px: 540, py: 1000, fx: 540, fy: 1000 } },
  });
  function teaRoomBack(g, o, F, P) {
    const T = TEA, bl = F.bleed;
    g.fillStyle = F.deep; g.fillRect(-bl, T.floor, FW + 2 * bl, FH - T.floor + bl);
    P.line(-bl, T.floor, FW + bl, T.floor);
    P.line(-bl, T.skirt, T.door.x0 - 16, T.skirt); P.line(T.door.x1 + 16, T.skirt, FW + bl, T.skirt);
    if (o.picture !== false) {   // an empty picture: a sun and two hills, no words
      const p = T.picture;
      P.rect(p.x, p.y, p.w, p.h, F.bg); P.rect(p.x + 16, p.y + 16, p.w - 32, p.h - 32, mix(F.bg, TOK.paper, 0.08));
      g.save(); g.beginPath(); g.rect(p.x + 16, p.y + 16, p.w - 32, p.h - 32); g.clip();
      g.beginPath(); g.arc(p.x + p.w * 0.66, p.y + p.h * 0.36, 22, 0, TAU); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
      P.poly([[p.x + 10, p.y + p.h - 52], [p.x + p.w * 0.36, p.y + p.h * 0.56], [p.x + p.w * 0.6, p.y + p.h - 70], [p.x + p.w * 0.8, p.y + p.h * 0.64], [p.x + p.w + 10, p.y + p.h - 40], [p.x + p.w + 10, p.y + p.h + 10], [p.x - 10, p.y + p.h + 10]], true, F.deep);
      g.restore();
    }
    if (o.lamp !== false) {
      const L = T.lamp;
      P.line(L.x, -bl - 10, L.x, L.top);
      g.beginPath(); g.arc(L.x, L.bottom, 15, 0, Math.PI); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
      P.poly([[L.x - 18, L.top], [L.x + 18, L.top], [L.x + 62, L.bottom], [L.x - 62, L.bottom]], true, F.bg);
    }
    const door = doorDraw(g, P, T.door, o.door == null ? 0 : o.door, o.click, { bg: F.bg, leaf: mix(F.bg, TOK.paper, 0.1) });
    if (o.chair !== false) {
      const C = T.chair, s = T.seat;
      P.rect(C.back, C.backTop, 18, s.y - C.backTop, F.bg); P.line(C.back - 6, C.backTop, C.back + 30, C.backTop);
      for (const lx of C.legs) P.line(lx, s.y + 18, lx, T.floor);
      P.line(C.legs[0], s.y + 140, C.legs[1], s.y + 140);
      P.rect(C.x0, s.y, C.x1 - C.x0, 18, F.bg);
    }
    const cl = cupLocal(o.cup === 'saucer' ? 'saucer' : 'all', -1), cm = p => Object.assign({}, p, { x: T.cupX + p.x * T.cupS, y: T.tableTop + p.y * T.cupS, w: p.w != null ? p.w * T.cupS : undefined });
    return {
      ys: { floor: T.floor, tableTop: T.tableTop, skirt: T.skirt },
      anchors: {
        table: { x: T.tableX0, y: T.tableTop, w: T.tableX1 - T.tableX0, h: T.slab }, cup: { base: cm(cl.base), rim: cm(cl.rim), tea: cm(cl.tea), handle: cm(cl.handle), saucer: cm(cl.saucer), steam: cm(cl.steam) },
        seat: copy(T.seat), chairBack: { x: T.chair.back + 9, y: T.chair.backTop }, door, doorway: copy(T.doorway), visitor: copy(T.visitor), offstage: copy(T.offstage),
        entrance: [copy(T.offstage), copy(T.doorway), copy(T.visitor)], exit: [copy(T.visitor), copy(T.doorway), copy(T.offstage)],
        rest: Object.assign(copy(T.rest), { contact: { x: T.rest.x, y: T.tableTop } }), lap: copy(T.lap),
        lamp: { x: T.lamp.x, y: T.lamp.bottom }, picture: copy(T.picture), cams: copy(T.cams),
      },
    };
  }
  function teaRoomFront(g, o, F, P) {
    const T = TEA;
    P.rect(T.ped - T.pedW / 2, T.tableTop + T.slab, T.pedW, T.floor - 12 - T.tableTop - T.slab, F.deep);
    g.beginPath(); g.ellipse(T.ped, T.floor - 7, T.footRx, 10, 0, 0, TAU); g.fillStyle = F.deep; g.fill(); g.stroke();
    P.rect(T.tableX0, T.tableTop, T.tableX1 - T.tableX0, T.slab, F.deep);
    if (o.cup !== false) {
      const j = o.cupJostle || 0;
      teaCup(g, T.cupX, T.tableTop, T.cupS, { part: o.cup === 'saucer' ? 'saucer' : 'all', lw: F.lw, t: o.t, handle: -1,
        jostle: j >= 1 ? j : null, rattle: j > 0 && j < 1 ? j : o.rattle, slosh: o.slosh, clink: o.clink, steam: o.steam == null ? true : o.steam, fxColour: 'line' });
    }
  }

  // ================================================================== 2. THE RESEARCH CANVAS (evidence [1] and [2])
  const RES = deepFreeze({
    faces: {
      rows: [
        { seat: { x: 190, y: 950 }, floor: 1150, desk: { x0: 300, x1: 960, y: 832, legs: [330, 540] }, screen: { x: 770, y: 640, w: 330, h: 250 }, bubble: { x: 300, y: 552 }, sphere: { x: 470, y: 832 } },
        { seat: { x: 190, y: 1400 }, floor: 1600, desk: { x0: 300, x1: 960, y: 1282, legs: [330, 540] }, screen: { x: 770, y: 1090, w: 330, h: 250 }, bubble: { x: 300, y: 1002 }, sphere: { x: 470, y: 1282 } },
      ],
      faceR: 96, source: { x: 60, y: 292 },
    },
    recall: { seat: { x: 250, y: 1380 }, floor: 1580, desk: { x0: 340, x1: 800, y: 1262, legs: [370, 770] }, frame: { x: 600, y: 760, w: 460, h: 320 }, head: { x: 330, y: 1020 }, paths: [{ x: 430, y: 1110 }, { x: 810, y: 1110 }] },
    names: { x: 540, year: 740, names: [880, 980, 1080], card: { x: 200, y: 560, w: 680, h: 600 } },
    means: { x: 60, y: 540, w: 890 },
  });
  function moodEdge(m) { return m == null ? TOK.rule : m <= -0.25 ? TOK.terracotta : m >= 0.25 ? TOK.ochre : TOK.rule; }
  function face(g, x, y, r, mood, o) {
    o = o || {}; const m = Math.max(-1, Math.min(1, +mood || 0));
    const PF = root.POPP && root.POPP.short04 && root.POPP.short04.face;
    if (PF && !o.standIn) { PF(g, x, y, r / 80, { mood: m, who: o.who || 0, lw: o.lw }); return { x, y, r, cast: true }; }
    // stand-in: a plain round face; anger = brows down and in, a set mouth; happy = a smile
    const lw = o.lw != null ? o.lw : 2.75, A = Math.max(0, -m), H = Math.max(0, m);
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    g.fillStyle = TOK.skin; g.beginPath(); g.arc(x, y, r * 0.8, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = TOK.ink; g.beginPath(); g.arc(x, y - r * 0.12, r * 0.8, Math.PI * 1.08, Math.PI * 1.92); g.closePath(); g.fill();
    for (const sx of [-1, 1]) {
      g.beginPath(); g.arc(x + sx * r * 0.27, y + r * 0.02, r * 0.07, 0, TAU); g.fill();
      g.lineWidth = lw * 1.6; seg(g, x + sx * r * 0.42, y - r * 0.16 - A * r * 0.08 - H * r * 0.06, x + sx * r * 0.13, y - r * 0.15 + A * r * 0.1 - H * r * 0.06);
    }
    g.lineWidth = lw * 1.4; g.beginPath(); g.moveTo(x - r * 0.24, y + r * 0.36 + A * r * 0.04); g.quadraticCurveTo(x, y + r * 0.36 + (H * 0.22 - A * 0.12) * r, x + r * 0.24, y + r * 0.36 + A * r * 0.04); g.stroke();
    g.restore();
    return { x, y, r, cast: false };
  }
  function monitor(g, x, y, w, h, o) {
    o = o || {}; const lw = o.lw != null ? o.lw : 2.75;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    const bz = 14, bot = y + h / 2 + bz, standTo = o.standTo != null ? o.standTo : bot + 70;
    g.fillStyle = TOK.ink; g.fillRect(x - 12, bot, 24, Math.max(0, standTo - 14 - bot)); rr(g, x - 72, standTo - 14, 144, 14, 4); g.fill();
    rr(g, x - w / 2 - bz, y - h / 2 - bz, w + 2 * bz, h + 2 * bz, 14); g.fill();
    g.fillStyle = TOK.paper; g.fillRect(x - w / 2, y - h / 2, w, h);
    g.restore();
    const fr = o.faceR != null ? o.faceR : Math.min(w, h) * 0.38;
    let f = null;
    if (o.mood !== undefined) {
      g.save(); g.beginPath(); g.rect(x - w / 2, y - h / 2, w, h); g.clip();
      f = face(g, x, y + (o.faceDy || 0), fr, o.mood, { who: o.who, lw });
      g.restore();
    }
    g.save(); g.strokeStyle = moodEdge(o.mood); g.lineWidth = 7; g.strokeRect(x - w / 2 + 6.5, y - h / 2 + 6.5, w - 13, h - 13); g.restore();
    return { screen: { x: x - w / 2, y: y - h / 2, w, h }, centre: { x, y }, face: { x, y: y + (o.faceDy || 0), r: fr, cast: !!(f && f.cast) }, foot: { x, y: standTo } };
  }
  function faceGrid(g, x, y, o) {
    o = o || {}; const C = o.cols || 3, R = o.rows || 2, w = o.w || 240, h = o.h || 190, gap = o.gap == null ? 26 : o.gap, lw = o.lw != null ? o.lw : 2.75;
    const cells = [];
    for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) {
      const k = j * C + i, cx = x + i * (w + gap) + w / 2, cy = y + j * (h + gap) + h / 2, m = (o.moods || [])[k];
      g.save(); g.lineWidth = lw; g.strokeStyle = TOK.ink; g.fillStyle = TOK.paper; rr(g, cx - w / 2, cy - h / 2, w, h, 10); g.fill(); g.stroke(); g.restore();
      g.save(); g.beginPath(); g.rect(cx - w / 2, cy - h / 2, w, h); g.clip(); face(g, cx, cy + h * 0.04, Math.min(w, h) * 0.36, m || 0, { who: (o.who || [])[k] != null ? o.who[k] : k, lw }); g.restore();
      g.save(); g.strokeStyle = moodEdge(m); g.lineWidth = 8; rr(g, cx - w / 2 + 7, cy - h / 2 + 7, w - 14, h - 14, 6); g.stroke(); g.restore();
      cells.push({ x: cx, y: cy, w, h, mood: m || 0 });
    }
    return { cells, box: { x, y, w: C * w + (C - 1) * gap, h: R * h + (R - 1) * gap } };
  }
  function desk(g, x0, x1, y, o) {
    o = o || {}; const lw = o.lw != null ? o.lw : 2.75, floor = o.floor != null ? o.floor : y + 300, legs = o.legs || [x0 + 30, x1 - 30];
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    for (const lx of legs) { g.fillStyle = TOK.ochreDeep; g.beginPath(); g.rect(lx - 8, y + 18, 16, floor - y - 18); g.fill(); g.stroke(); }
    g.fillStyle = TOK.ochre; g.beginPath(); g.rect(x0, y, x1 - x0, 18); g.fill(); g.stroke();
    g.restore();
    return { top: { x: (x0 + x1) / 2, y }, x0, x1, y, legs: legs.slice(), floor };
  }
  function chair(g, x, y, o) {
    o = o || {}; const lw = o.lw != null ? o.lw : 2.75, f = (o.facing || 1) < 0 ? -1 : 1, floor = o.floor != null ? o.floor : y + 200;
    const bx = x - f * 80, s = o.size || 1;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw; g.fillStyle = TOK.forest;
    g.beginPath(); g.rect(Math.min(bx, bx - f * 16), y - 250 * s, 16, 250 * s); g.fill(); g.stroke();
    for (const lx of [x - f * 66, x + f * 60]) seg(g, lx, y + 14, lx, floor);
    g.beginPath(); g.rect(Math.min(x - f * 84, x + f * 74), y, 158, 14); g.fill(); g.stroke();
    g.restore();
    return { seat: { x, y }, back: { x: bx, y: y - 250 * s }, floor };
  }
  function pwBubble(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw != null ? o.lw : 2.75, n = o.n == null ? 6 : Math.max(0, Math.min(6, Math.round(o.n))), w = 250 * s, h = 92 * s;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw; g.fillStyle = TOK.paper;
    if (o.to) { const tx = o.to.x != null ? o.to.x : o.to[0], ty = o.to.y != null ? o.to.y : o.to[1]; for (let i = 1; i <= 2; i++) { const u = i / 3; g.beginPath(); g.arc(x + (tx - x) * u * 0.9, y + h / 2 + (ty - y - h / 2) * u, (10 - i * 3) * s + 2, 0, TAU); g.fill(); g.stroke(); } }
    rr(g, x - w / 2, y - h / 2, w, h, h / 2); g.fill(); g.stroke();
    // the padlock
    const px = x - w / 2 + 42 * s;
    g.lineWidth = lw * 1.5; g.beginPath(); g.arc(px, y - 6 * s, 10 * s, Math.PI, TAU); g.stroke(); g.lineWidth = lw;
    g.fillStyle = TOK.ink; rr(g, px - 15 * s, y - 6 * s, 30 * s, 26 * s, 4 * s); g.fill();
    g.fillStyle = TOK.paper; g.beginPath(); g.arc(px, y + 5 * s, 3.5 * s, 0, TAU); g.fill();
    const dots = [];
    for (let i = 0; i < 6; i++) {
      const cx = x - w / 2 + 88 * s + i * 27 * s; dots.push({ x: cx, y: y + 3 * s });
      g.beginPath(); g.arc(cx, y + 3 * s, 8.5 * s, 0, TAU);
      if (i < n) { g.fillStyle = o.hot ? TOK.terracotta : TOK.ink; g.fill(); } else { g.strokeStyle = TOK.rule; g.stroke(); g.strokeStyle = TOK.ink; }
    }
    g.restore();
    return { x: x - w / 2, y: y - h / 2, w, h, dots, n };
  }
  const PASSWORD = 'MAPLE-47';   // invented; it belongs to no service
  function passwordCard(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw != null ? o.lw : 2.75, w = 440 * s, h = 150 * s, show = o.show || 'dots';
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    g.fillStyle = TOK.paper; rr(g, x - w / 2, y - h / 2, w, h, 14 * s); g.fill(); g.stroke();
    g.fillStyle = TOK.ochre; g.fillRect(x - w / 2 + 2, y - h / 2 + 2, 10 * s, h - 4);
    const px = x - w / 2 + 62 * s;
    g.lineWidth = lw * 1.6; g.beginPath(); g.arc(px, y - 10 * s, 15 * s, Math.PI, TAU); g.stroke(); g.lineWidth = lw;
    g.fillStyle = TOK.forest; rr(g, px - 22 * s, y - 10 * s, 44 * s, 38 * s, 6 * s); g.fill(); g.stroke();
    const n = o.n == null ? 99 : o.n;
    if (show === 'text') {
      font(g, 900, 56 * s); ls(g, 3 * s); g.fillStyle = TOK.forest; g.textBaseline = 'middle'; g.textAlign = 'left';
      g.fillText(PASSWORD.slice(0, Math.max(0, Math.min(PASSWORD.length, n))), x - w / 2 + 112 * s, y + 4 * s); ls(g, 0);
    } else {
      for (let i = 0; i < 8; i++) { g.beginPath(); g.arc(x - w / 2 + 128 * s + i * 36 * s, y + 4 * s, 11 * s, 0, TAU); if (i < n) { g.fillStyle = TOK.ink; g.fill(); } else { g.strokeStyle = TOK.rule; g.stroke(); g.strokeStyle = TOK.ink; } }
    }
    g.restore();
    return { x: x - w / 2, y: y - h / 2, w, h, text: show === 'text' ? PASSWORD : null };
  }
  // the optional [1] graphic: group means on the full 1-7 scale, as published (no change over time)
  function meansGraphic(g, x, y, w, o) {
    o = o || {}; x = x == null ? RES.means.x : x; y = y == null ? RES.means.y : y; w = w || RES.means.w;
    const lw = o.lw != null ? o.lw : 2.75, d = o.t == null ? 99 : D2(o.t);
    if (d < 0) return null;
    const x0 = x + 80, x1 = x + w - 80, X = v => x0 + (x1 - x0) * (v - 1) / 6;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.textBaseline = 'alphabetic';
    g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = lw; rr(g, x, y, w, 790, 16); g.fill(); g.stroke();
    g.fillStyle = TOK.ochre; g.fillRect(x + 2, y + 2, w - 4, 10);
    g.textAlign = 'center'; g.fillStyle = TOK.forest; font(g, 900, 52); ls(g, 5); g.fillText('GROUP MEANS', x + w / 2, y + 96); ls(g, 0);
    font(g, 700, 44); g.fillStyle = TOK.ink; g.fillText('anger/irritation, 1–7 scale', x + w / 2, y + 158);
    const rows = [['after angry faces', 2.53, TOK.terracotta], ['after happy faces', 2.05, TOK.ochre]];
    rows.forEach(([lab, v, c], i) => {
      if (d < 2 + i * 2) return;
      const ly = y + 268 + i * 290, sy = ly + 104;
      g.textAlign = 'left'; font(g, 900, 44); g.fillStyle = TOK.ink; g.fillText(lab, x0 - 20, ly);
      g.strokeStyle = TOK.forest; g.lineWidth = 5; seg(g, x0, sy, x1, sy);
      g.textAlign = 'center'; font(g, 700, 44); g.fillStyle = TOK.soft;
      for (let k = 1; k <= 7; k++) { seg(g, X(k), sy - 14, X(k), sy + 14); g.fillText(String(k), X(k), sy + 64); }
      g.fillStyle = c; g.strokeStyle = TOK.ink; g.lineWidth = lw * 1.2; g.beginPath(); g.arc(X(v), sy, 24, 0, TAU); g.fill(); g.stroke();
      font(g, 900, 48); g.fillStyle = TOK.ink; g.fillText(v.toFixed(2), X(v), sy - 40);
    });
    g.restore();
    return { x, y, w, h: 790, scale: { x0, x1, at: X } };
  }
  // the memory frame and the incident inside it
  function handoffMini(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = (o.lw != null ? o.lw : 2.75) / s, u = o.u == null ? 1 : cl01(o.u), ol = !!o.outline;
    g.save(); g.translate(x, y); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    if (ol) g.setLineDash([7, 6]);
    const shape = (fill, fn) => { g.beginPath(); fn(); if (!ol) { g.fillStyle = fill; g.fill(); } g.stroke(); };
    // the table
    seg(g, -40, 40, 80, 40); seg(g, 22, 40, 22, 92); seg(g, 2, 92, 42, 92);
    // the seated figure (left): head, body, lap, legs
    shape(TOK.forest, () => { g.arc(-74, -50, 15, 0, TAU); });
    shape(TOK.forest, () => { g.roundRect(-92, -30, 34, 66, 12); });
    shape(TOK.forest, () => { g.roundRect(-92, 24, 64, 16, 6); });
    shape(TOK.forest, () => { g.roundRect(-40, 30, 14, 62, 5); });
    // the visitor (right), standing
    shape(TOK.soft, () => { g.arc(112, -86, 15, 0, TAU); });
    shape(TOK.soft, () => { g.roundRect(96, -66, 32, 86, 12); });
    shape(TOK.soft, () => { g.roundRect(97, 18, 13, 74, 5); g.roundRect(114, 18, 13, 74, 5); });
    g.setLineDash([]);
    const sx = lerp(66, -36, u), sy = lerp(-14, -2, u) - Math.sin(u * Math.PI) * 30;
    g.lineWidth = lw * 1.6; seg(g, 98, -46, sx + 16, sy + 2); if (u > 0.5) seg(g, -64, -8, sx - 14, sy + 8);
    g.restore();
    sphere(g, x + sx * s, y + sy * s, 22 * s, { lw: o.lw, outline: ol, outlineColour: 'terracotta' });
    return { sphere: { x: x + sx * s, y: y + sy * s, r: 22 * s } };
  }
  function memoryFrame(g, x, y, w, h, o) {
    o = o || {}; const lw = o.lw != null ? o.lw : 2.75, open = cl01(o.open), gr = o.grow == null ? 1 : Math.max(0.05, o.grow);
    const edge = col(o.edge, 'ochre'), b = 16;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ink; g.lineWidth = lw;
    g.translate(x, y); g.scale(gr, gr); g.lineWidth = lw / gr;
    const draw = (clipSide) => {
      g.save();
      if (clipSide) { g.translate(clipSide * open * w * 0.3, 0); g.beginPath(); g.rect(clipSide < 0 ? -w / 2 - 2 : 0, -h / 2 - 2, w / 2 + 2, h + 4); g.clip(); }
      if (o.outline) { g.setLineDash([14, 10]); g.strokeRect(-w / 2, -h / 2, w, h); g.setLineDash([]); }
      else {
        g.fillStyle = edge; g.fillRect(-w / 2, -h / 2, w, h); g.fillStyle = TOK.paper; g.fillRect(-w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b);
        if (o.content) { g.save(); g.beginPath(); g.rect(-w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b); g.clip(); o.content(g, 0, 0, w - 2 * b, h - 2 * b); g.restore(); }
        g.strokeRect(-w / 2, -h / 2, w, h); g.strokeRect(-w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b);
      }
      if (clipSide) { g.beginPath(); g.moveTo(0, -h / 2); g.lineTo(0, h / 2); g.stroke(); }
      g.restore();
    };
    if (open > 0) { draw(-1); draw(1); } else draw(0);
    g.restore();
    const halves = [-1, 1].map(sd => ({ x: x + gr * (sd * w / 4 + sd * open * w * 0.3), y, w: w / 2 * gr, h: h * gr }));
    const ends = o.pathTo || [[x - w * 0.36, y + h / 2 + 270], [x + w * 0.42, y + h / 2 + 270]];
    const pathsOut = [];
    const pu = o.paths == null ? 0 : cl01(o.paths);
    if (pu > 0 && open > 0) {
      g.save(); g.lineCap = 'round'; g.lineWidth = lw * 1.7; g.setLineDash([18, 12]);
      [-1, 1].forEach((sd, i) => {
        const a = [halves[i].x, y + h * gr / 2 + 10], e = Array.isArray(ends[i]) ? ends[i] : [ends[i].x, ends[i].y], c = [a[0] + sd * 10, lerp(a[1], e[1], 0.7)];
        const P = v => [(1 - v) * (1 - v) * a[0] + 2 * (1 - v) * v * c[0] + v * v * e[0], (1 - v) * (1 - v) * a[1] + 2 * (1 - v) * v * c[1] + v * v * e[1]];
        g.strokeStyle = i ? TOK.forest : TOK.terracotta; g.beginPath(); g.moveTo(a[0], a[1]);
        for (let k = 1; k <= 24; k++) { const p = P(k / 24 * pu); g.lineTo(p[0], p[1]); } g.stroke();
        if (pu >= 1) { const p = P(1), q = P(0.94), ang = Math.atan2(p[1] - q[1], p[0] - q[0]); g.setLineDash([]); g.fillStyle = g.strokeStyle; g.beginPath(); g.moveTo(p[0] + Math.cos(ang) * 14, p[1] + Math.sin(ang) * 14); g.lineTo(p[0] + Math.cos(ang + 2.4) * 16, p[1] + Math.sin(ang + 2.4) * 16); g.lineTo(p[0] + Math.cos(ang - 2.4) * 16, p[1] + Math.sin(ang - 2.4) * 16); g.closePath(); g.fill(); g.setLineDash([18, 12]); }
        pathsOut.push({ from: { x: a[0], y: a[1] }, to: { x: e[0], y: e[1] } });
      });
      g.restore();
    }
    return { rect: { x: x - w * gr / 2, y: y - h * gr / 2, w: w * gr, h: h * gr }, halves, paths: pathsOut };
  }
  function researchBack(g, o, F, P) {
    const lay = o.layout || 'faces';
    if (lay === 'faces') {
      const L = RES.faces, A = { rows: [], source: copy(L.source) };
      L.rows.forEach((R, i) => {
        chair(g, R.seat.x, R.seat.y, { lw: F.lw, floor: R.floor });
        desk(g, R.desk.x0, R.desk.x1, R.desk.y, { lw: F.lw, legs: R.desk.legs, floor: R.floor });
        const m = (o.mood || [])[i], mon = monitor(g, R.screen.x, R.screen.y, R.screen.w, R.screen.h, { lw: F.lw, mood: m === undefined ? (i ? 1 : -1) : m, who: (o.who || [0, 3])[i], faceR: L.faceR, standTo: R.desk.y });
        A.rows.push({ seat: copy(R.seat), floor: { x: R.seat.x, y: R.floor }, desk: copy(R.desk), screen: mon.screen, face: mon.face, bubble: copy(R.bubble), sphere: copy(R.sphere) });
      });
      return { anchors: A };
    }
    if (lay === 'recall') {
      const R = RES.recall;
      chair(g, R.seat.x, R.seat.y, { lw: F.lw, floor: R.floor });
      desk(g, R.desk.x0, R.desk.x1, R.desk.y, { lw: F.lw, legs: R.desk.legs, floor: R.floor });
      const f = R.frame;
      return { anchors: { seat: copy(R.seat), floor: { x: R.seat.x, y: R.floor }, desk: copy(R.desk), frame: { x: f.x - f.w / 2, y: f.y - f.h / 2, w: f.w, h: f.h, cx: f.x, cy: f.y }, head: copy(R.head), paths: copy(R.paths) } };
    }
    if (lay === 'means') { const b = meansGraphic(g, RES.means.x, RES.means.y, RES.means.w, { lw: F.lw, t: o.t == null ? null : o.t }); return { anchors: { means: b ? { x: b.x, y: b.y, w: b.w, h: b.h } : null } }; }
    return { anchors: {} };
  }
  function researchFront(g, o, F) {
    const lay = o.layout || 'faces';
    if (lay === 'faces') {
      RES.faces.rows.forEach((R, i) => {
        const n = (o.pw || [6, 6])[i], pulse = (o.pulse || [])[i] || 1, head = (o.heads || [])[i] || [R.seat.x + 80, R.seat.y - 300];
        if (n == null || n < 0) return;
        g.save(); g.translate(R.bubble.x, R.bubble.y); g.scale(pulse, pulse); g.translate(-R.bubble.x, -R.bubble.y);
        pwBubble(g, R.bubble.x, R.bubble.y, 1.1, { n, lw: F.lw, to: head, hot: (o.hot || [])[i] });
        g.restore();
      });
    } else if (lay === 'recall') {
      const R = RES.recall, f = R.frame, gr = o.grow == null ? 1 : cl01(o.grow);
      if (gr <= 0) return;
      if (o.trail !== false) {
        g.save(); g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = F.lw;
        for (let i = 1; i <= 3; i++) { const u = i / 4; if (u > gr + 0.25) break; const px = lerp(R.head.x, f.x - f.w * 0.3, u), py = lerp(R.head.y, f.y + f.h / 2, u); g.beginPath(); g.arc(px, py, 6 + i * 4, 0, TAU); g.fill(); g.stroke(); }
        g.restore();
      }
      const fx = lerp(R.head.x, f.x, gr), fy = lerp(R.head.y, f.y, gr);
      memoryFrame(g, fx, fy, f.w, f.h, { lw: F.lw, grow: gr, open: o.open, edge: o.hot ? 'terracotta' : 'ochre', paths: o.paths, pathTo: R.paths.map(p => [p.x, p.y]),
        content: (gg, cx, cy) => handoffMini(gg, cx - 10, cy + 18, 0.95, { lw: F.lw, u: o.u == null ? 1 : o.u }) });
    }
  }

  // ================================================================== 3. THE CITY (emotional contagion)
  const CITY = deepFreeze({
    ground: 1420, far: 1120, kerb: 26, sky: { x: 60, y: 240, w: 890, h: 240 }, label: { x: 540, y: 380 },
    near: [175, 520, 860], farMarks: [330, 640], scale: { near: 0.84, far: 0.5 }, r: { near: 48, far: 30 }, hold: { near: 1020, far: 880 },
    blocks: [[-40, 600, 220, 'sage'], [180, 522, 172, 'ochreTint'], [352, 676, 150, 'cream'], [502, 548, 204, 'sage'], [706, 636, 150, 'ochreTint'], [856, 526, 176, 'cream'], [1032, 612, 120, 'sage']],
    post: { x: 1000 },
  });
  function cityBack(g, o, F, P) {
    const C = CITY, bl = F.bleed, G = C.ground, Fr = C.far;
    // the far blocks: flat tints, forest line, plain windows (a few lit ochre), no signs or words
    C.blocks.forEach(([x, top, w, fill], bi) => {
      P.rect(x, top, w, Fr - top, TOK[fill]);
      P.line(x - 6, top + 16, x + w + 6, top + 16);
      const wf = fill === 'cream' ? TOK.sage : TOK.paper;
      g.save(); g.lineWidth = F.lw * 0.8;
      for (let yy = top + 52, j = 0; yy < Fr - 150; yy += 96, j++) for (let xx = x + 30, i = 0; xx < x + w - 50; xx += 64, i++) {
        g.beginPath(); g.rect(xx, yy, 26, 36); g.fillStyle = ((hash(bi * 31 + i, j) >>> 0) % 7 === 0) ? TOK.ochre : wf; g.fill(); g.stroke();
      }
      if (bi % 2 === 1) { g.beginPath(); g.rect(x + w / 2 - 22, Fr - 86, 44, 86); g.fillStyle = TOK.forest; g.fill(); g.stroke(); }
      g.restore();
    });
    // a roof box on two blocks
    P.rect(232, 486, 56, 36, TOK.ochreTint); P.rect(560, 510, 48, 38, TOK.sage);
    // the far pavement and a lamp post on it (nothing round: round is the sphere)
    P.rect(-bl, Fr, FW + 2 * bl, C.kerb, TOK.cream);
    P.line(C.post.x, Fr, C.post.x, Fr - 300); P.line(C.post.x, Fr - 300, C.post.x - 44, Fr - 300);
    g.save(); g.beginPath(); g.ellipse(C.post.x - 48, Fr - 292, 14, 9, 0, 0, TAU); g.fillStyle = TOK.ochre; g.fill(); g.stroke(); g.restore();
    // the road and its centre line
    g.fillStyle = TOK.road; g.fillRect(-bl, Fr + C.kerb, FW + 2 * bl, G - Fr - C.kerb);
    g.save(); g.lineWidth = F.lw * 1.6; for (let x = -bl - 20; x < FW + bl; x += 150) seg(g, x, (Fr + C.kerb + G) / 2 + 6, x + 74, (Fr + C.kerb + G) / 2 + 6); g.restore();
    // the near pavement
    g.fillStyle = TOK.cream; g.fillRect(-bl, G, FW + 2 * bl, FH - G + bl);
    P.line(-bl, G, FW + bl, G); P.line(-bl, G + 14, FW + bl, G + 14);
    for (let x = -bl + 60; x < FW + bl; x += 180) P.line(x, G + 14, x - 24, G + 80);
    return {
      ys: { ground: G, far: Fr, holdNear: C.hold.near, holdFar: C.hold.far },
      anchors: { near: C.near.map(x => ({ x, y: G })), farMarks: C.farMarks.map(x => ({ x, y: Fr })), label: copy(C.label), sky: copy(C.sky) },
      vals: { scale: copy(C.scale), r: copy(C.r) },
    };
  }

  // ================================================================== 4. THE REPLAY MACHINE (anger rumination)
  const MACH = deepFreeze({
    belt: 1300, x0: 90, x1: 990, r: 74, band: 24, floor: 1490, legs: [200, 540, 880], slat: 60, click: 20, teeth: 12,
    station: 650, enter: 1220, heap: { x: 780, y: 1318, r: 44 }, sam: { x: 360, y: 1300 }, off: { x: 170, y: 1490 },
    portal: { x0: 930, x1: 1130, y0: 560, y1: 1300 }, lamp: { x: 1010, y: 506, r: 20 }, label: { x: 540, y: 380 },
  });
  function machineClicksAt(tq, o) {
    if (typeof o.fn === 'function') return o.fn(tq);
    const v = o.speed == null ? 6 : o.speed, t0 = o.start || 0, tt = Math.max(0, tq - t0);
    if (o.stopAt == null) return v * tt;
    const wind = o.wind == null ? 1 : o.wind, b = Math.max(0, o.stopAt - t0), a = Math.max(0, b - wind);
    if (tt <= a) return v * tt;
    const u = Math.min(1, (tt - a) / Math.max(1e-6, b - a));
    return v * a + v * (b - a) * (u - u * u / 2);
  }
  function machineClock(t, o) {
    o = o || {}; const d = D2(t), tq = d / 12, per = o.perPass || 24, off = o.offset || 0;
    const c = Math.floor(machineClicksAt(tq, o) + off + 1e-6), p = Math.floor(machineClicksAt((d - 1) / 12, o) + off + 1e-6);
    const stopped = o.stopAt != null && tq >= o.stopAt;
    return { d, clicks: c, slats: c / 3, travel: c * MACH.click, pass: Math.floor(c / per), passU: (c % per) / per, tick: d > 0 && c !== p, moving: c !== p, stopped };
  }
  function machineCues(t0, t1, o) {
    o = o || {}; const out = [], per = o.perPass || 24;
    for (let d = D2(t0); d <= D2(t1); d++) {
      const a = machineClock(d / 12, o), b = machineClock((d - 1) / 12, o);
      if (a.clicks !== b.clicks) out.push({ t: d / 12, clicks: a.clicks, n: a.clicks - b.clicks, pass: Math.floor(a.clicks / per) !== Math.floor(b.clicks / per) });
    }
    return out;
  }
  function machState(o) {
    let clicks = o.clicks != null ? o.clicks : o.phase != null ? o.phase : o.slats != null ? o.slats * 3 : null, tick = o.tick;
    if (clicks == null && o.t != null && (o.speed != null || o.clock)) { const c = machineClock(o.t, o.clock || { speed: o.speed }); clicks = c.clicks; if (tick == null) tick = c.tick; }
    const stopped = o.stop === true || (typeof o.stop === 'number' && D2(o.stop) >= 0);
    return { clicks: Math.floor(clicks || 0), tick: !!tick && !stopped, stopped };
  }
  function conveyorBack(g, o, F, P) {
    const M = MACH, bl = F.bleed, S = machState(o);
    g.fillStyle = F.deep; g.fillRect(-bl, M.floor, FW + 2 * bl, FH - M.floor + bl);
    P.line(-bl, M.floor, FW + bl, M.floor);
    if (o.portal !== false) {   // the replays come out of a dark doorway (the room's door, remembered)
      const Q = M.portal;
      g.fillStyle = TOK.night; g.fillRect(Q.x0, Q.y0, Q.x1 - Q.x0, Q.y1 - Q.y0);
      P.poly([[Q.x0 - 16, Q.y1], [Q.x0 - 16, Q.y0 - 16], [Q.x1 + 16, Q.y0 - 16], [Q.x1 + 16, Q.y1]], false);
      P.poly([[Q.x0, Q.y1], [Q.x0, Q.y0], [Q.x1, Q.y0]], false);
    }
    if (o.lamp !== false) {   // ochre and lit while it runs; dark when it has stopped
      const Lm = M.lamp;
      P.line(Lm.x, Lm.y + Lm.r, Lm.x, M.portal.y0 - 16);
      g.beginPath(); g.arc(Lm.x, Lm.y, Lm.r, 0, TAU); g.fillStyle = S.stopped ? F.deep : TOK.ochre; g.fill(); g.stroke();
      if (!S.stopped && (S.tick || o.tick == null)) { g.save(); g.strokeStyle = TOK.ochre; g.lineWidth = F.lw * 1.3; for (const a of [-150, -115, -65, -30]) { const u = [Math.cos(a * DEG), Math.sin(a * DEG)]; seg(g, Lm.x + u[0] * (Lm.r + 8), Lm.y + u[1] * (Lm.r + 8), Lm.x + u[0] * (Lm.r + 22), Lm.y + u[1] * (Lm.r + 22)); } g.restore(); }
    }
    if (o.heap != null && o.heap > 0) heap(g, M.heap.x, M.heap.y, o.heap, { r: M.heap.r, lw: F.lw });
    return {
      ys: { beltTop: M.belt, floor: M.floor },
      anchors: {
        belt: { x0: M.x0, x1: M.x1, y: M.belt, x: M.x0 }, ends: { L: { x: M.x0, y: M.belt }, R: { x: M.x1, y: M.belt } },
        drums: [{ x: M.x0, y: M.belt + M.r, r: M.r }, { x: M.x1, y: M.belt + M.r, r: M.r }],
        station: { x: M.station, y: M.belt }, enter: { x: M.enter, y: M.belt }, heap: copy(M.heap), sam: copy(M.sam), off: copy(M.off),
        portal: { x: M.portal.x0, y: M.portal.y0, w: M.portal.x1 - M.portal.x0, h: M.portal.y1 - M.portal.y0 }, lamp: { x: M.lamp.x, y: M.lamp.y, r: M.lamp.r }, label: copy(M.label),
      },
      vals: { clicks: S.clicks, stopped: S.stopped },
    };
  }
  function conveyorFront(g, o, F, P) {
    const M = MACH, S = machState(o), yb = M.belt + 2 * M.r, cy = M.belt + M.r;
    for (const lx of M.legs) { P.line(lx, yb, lx, M.floor); P.line(lx - 22, M.floor, lx + 22, M.floor); }
    // the belt loop
    g.beginPath(); g.moveTo(M.x0, M.belt); g.lineTo(M.x1, M.belt); g.arc(M.x1, cy, M.r, -Math.PI / 2, Math.PI / 2); g.lineTo(M.x0, yb); g.arc(M.x0, cy, M.r, Math.PI / 2, Math.PI * 1.5); g.closePath();
    g.fillStyle = mix(F.bg, TOK.ink, 0.22); g.fill(); g.stroke();
    // the slats on the top run, moving left one click (a third of a slat) at a time
    const off = ((S.clicks * M.click) % M.slat + M.slat) % M.slat;
    g.save(); g.beginPath(); g.rect(M.x0, M.belt - 2, M.x1 - M.x0, M.band + 4); g.clip();
    for (let x = M.x1 - off + M.slat; x > M.x0 - M.slat; x -= M.slat) seg(g, x, M.belt, x, M.belt + M.band);
    g.restore();
    P.line(M.x0, M.belt + M.band, M.x1, M.belt + M.band);
    // the drums (spokes turn with the clicks) and the ratchet on the right drum, one tooth a click
    const ang = -S.clicks * TAU / M.teeth;
    for (const x of [M.x0, M.x1]) {
      g.beginPath(); g.arc(x, cy, M.r - 20, 0, TAU); g.fillStyle = F.bg; g.fill(); g.stroke();
      for (let k = 0; k < 4; k++) { const a = ang + k * Math.PI / 2; seg(g, x + Math.cos(a) * 10, cy + Math.sin(a) * 10, x + Math.cos(a) * (M.r - 26), cy + Math.sin(a) * (M.r - 26)); }
    }
    const rx = M.x1, R1 = 36, R0 = 25;
    g.save(); g.fillStyle = TOK.ochre; g.strokeStyle = TOK.ink; g.beginPath();
    for (let k = 0; k < M.teeth; k++) { const a = ang + k * TAU / M.teeth; g.lineTo(rx + Math.cos(a) * R1, cy + Math.sin(a) * R1); g.lineTo(rx + Math.cos(a + 0.32) * R0, cy + Math.sin(a + 0.32) * R0); g.lineTo(rx + Math.cos(a + TAU / M.teeth) * R0, cy + Math.sin(a + TAU / M.teeth) * R0); }
    g.closePath(); g.fill(); g.stroke();
    g.fillStyle = TOK.ochreDeep; g.beginPath(); g.arc(rx, cy, 9, 0, TAU); g.fill(); g.stroke(); g.restore();
    // the pawl: pivots up-left of the ratchet; lifts on a tick, seated otherwise (and when stopped)
    const pv = [rx - 86, cy - 40], lift = S.tick ? -0.22 : 0, pa = Math.atan2(cy - 30 - pv[1], rx - 30 - pv[0]) + lift, pl = 62;
    g.save(); g.strokeStyle = F.ink; g.lineWidth = F.lw * 2.6; seg(g, pv[0], pv[1], pv[0] + Math.cos(pa) * pl, pv[1] + Math.sin(pa) * pl); g.restore();
    g.beginPath(); g.arc(pv[0], pv[1], 8, 0, TAU); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
  }

  // ================================================================== 5. THE SPLIT (rumination | reappraisal) + the results
  const SPLIT = deepFreeze({
    x: 540, y0: 500, y1: 1400, cols: [295, 755], headY: 572, frame: { y: 800, w: 380, h: 270 }, frameResults: 760,
    seats: [{ x: 200, y: 1340 }, { x: 650, y: 1340 }], desks: [{ x0: 300, x1: 500, y: 1257 }, { x0: 740, x1: 960, y: 1257 }], floor: 1490, results: { x: 70, y: 1010, w: 440, h: 370 }, source: { x: 60, y: 292 },
  });
  const at01 = (t, n) => t == null ? 1 : D2(t) < 0 ? 0 : Math.min(1, (D2(t) + 1) / (n + 1));
  function splitBack(g, o, F) {
    const S = SPLIT, fy = o.frameY != null ? o.frameY : S.frame.y, fw = S.frame.w, fh = S.frame.h, lw = F.lw;
    g.save(); g.strokeStyle = TOK.forest; g.lineWidth = 4; seg(g, S.x, S.y0, S.x, S.y1); g.restore();
    let heads = null;
    if (o.heads !== false) heads = [splitLabel(g, 'RUMINATION', S.cols[0], S.headY, { t: o.rum }), splitLabel(g, 'REAPPRAISAL', S.cols[1], S.headY, { t: o.reap })];
    // left: the same event, repeating: copies stack behind it (one more every 5 drawings), a loop arrow on its corner
    const rumOn = o.rum !== undefined && !before(o.rum) && o.rum != null, dR = rumOn ? D2(o.rum) : 0;
    const reps = rumOn ? Math.min(4, Math.floor(dR / 5) + 1) : 0, L = S.cols[0];
    for (let i = reps; i >= 1; i--) memoryFrame(g, L + i * 12, fy + i * 12, fw - 10, fh - 10, { lw, edge: 'terracotta' });
    memoryFrame(g, L, fy, fw, fh, { lw, edge: rumOn ? 'terracotta' : 'ochre', content: (gg, x, y) => handoffMini(gg, x - 8, y + 16, 0.92, { lw, u: rumOn ? (dR % 5) / 5 : 1 }) });
    if (rumOn) {
      g.save(); const cx = L - fw / 2 + 6, cy = fy - fh / 2 + 6;
      g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = lw; g.beginPath(); g.arc(cx, cy, 40, 0, TAU); g.fill(); g.stroke();
      g.strokeStyle = TOK.terracotta; g.lineWidth = 8; g.lineCap = 'round'; const a0 = (dR % 6) * 1.05;
      g.beginPath(); g.arc(cx, cy, 23, a0, a0 + 4.6); g.stroke();
      const ax = cx + Math.cos(a0 + 4.6) * 23, ay = cy + Math.sin(a0 + 4.6) * 23, tg = a0 + 4.6 + Math.PI / 2;
      g.fillStyle = TOK.terracotta; g.beginPath(); g.moveTo(ax + Math.cos(tg) * 12, ay + Math.sin(tg) * 12); g.lineTo(ax + Math.cos(tg + 2.3) * 11, ay + Math.sin(tg + 2.3) * 11); g.lineTo(ax + Math.cos(tg - 2.3) * 11, ay + Math.sin(tg - 2.3) * 11); g.closePath(); g.fill();
      g.restore();
    }
    // right: the same event, reframed: the picture pulls back to a wider view; an observer stands at its side
    const pull = o.reap === undefined ? 0 : smooth(at01(o.reap, 6)), obs = o.observer === undefined ? 0 : at01(o.observer, 2), Rx = S.cols[1];
    memoryFrame(g, Rx, fy, fw, fh, { lw, edge: 'ochre', content: (gg, x, y) => {
      if (pull > 0) { gg.save(); gg.strokeStyle = TOK.rule; gg.lineWidth = lw; seg(gg, x - 170, y + 96, x + 170, y + 96); gg.restore(); }
      handoffMini(gg, x + lerp(-8, 40, pull), y + lerp(16, 30, pull), lerp(0.92, 0.52, pull), { lw, u: 1 });
      if (obs > 0) {
        const ox = x - 118, oy = y + 72;
        gg.save(); gg.globalAlpha *= obs; gg.strokeStyle = TOK.forest; gg.fillStyle = TOK.forest; gg.lineWidth = lw * 1.3; gg.lineCap = 'round';
        gg.beginPath(); gg.arc(ox, oy - 64, 12, 0, TAU); gg.fill(); seg(gg, ox, oy - 50, ox, oy); seg(gg, ox, oy, ox - 9, oy + 24); seg(gg, ox, oy, ox + 9, oy + 24); seg(gg, ox, oy - 38, ox + 16, oy - 20);
        gg.restore();
      }
    } });
    // the participants' desks (scale .7 figures); opts.slide moves the left one out with its sitter for the results
    const sl = o.slide || 0;
    if (o.desks !== false) S.desks.forEach((k, i) => desk(g, k.x0 - (i ? 0 : sl), k.x1 - (i ? 0 : sl), k.y, { lw, floor: S.floor, legs: [k.x0 + 96 - (i ? 0 : sl), k.x1 - 24 - (i ? 0 : sl)] }));
    return {
      anchors: {
        divider: { x: S.x, y: S.y0, w: 0, h: S.y1 - S.y0 }, heads: S.cols.map(x => ({ x, y: S.headY })),
        frames: S.cols.map(x => ({ x: x - fw / 2, y: fy - fh / 2, w: fw, h: fh, cx: x, cy: fy })),
        seats: S.seats.map((p, i) => ({ x: p.x - (i ? 0 : sl), y: p.y })), desks: S.desks.map((k, i) => ({ x0: k.x0 - (i ? 0 : sl), x1: k.x1 - (i ? 0 : sl), y: k.y })), floor: S.floor,
        results: copy(S.results), source: copy(S.source),
      },
      vals: { cols: S.cols.slice(), headBoxes: heads },
    };
  }
  function splitFront(g, o, F) { if (o.results) results(g, { t: o.results, wording: o.wording, lw: F.lw }); }

  // ================================================================== TYPE (BDR's look)
  const SRC = {
    1: [['[1]', 'tag'], ['Kelly, J. R., Iannone, N. E., & McCarty, M. K. (2016). ', 'b'], ['Emotional contagion of anger is automatic: An evolutionary explanation. ', 'r'], ['British Journal of Social Psychology, 55', 'i'], ['(1), 182–191. doi:10.1111/bjso.12134', 'r']],
    2: [['[2]', 'tag'], ['Ray, R. D., Wilhelm, F. H., & Gross, J. J. (2008). ', 'b'], ['All in the mind’s eye? Anger rumination and reappraisal. ', 'r'], ['Journal of Personality and Social Psychology, 94', 'i'], ['(1), 133–145. doi:10.1037/0022-3514.94.1.133', 'r']],
  };
  const TEXT = deepFreeze({
    labels: { contagion: ['EMOTIONAL', 'CONTAGION'], rumination: ['ANGER', 'RUMINATION'], reappraisal: ['COGNITIVE', 'REAPPRAISAL'] },
    heads: { rumination: 'RUMINATION', reappraisal: 'REAPPRAISAL' }, year: '2008', names: ['Rebecca Ray', 'Frank Wilhelm', 'James Gross'],
    findings: { script: ['more anger', 'more persistent thinking', 'greater physiological signs of stress'], precise: ['more anger', 'more persistent thinking', 'greater sympathetic nervous system activation'] },
    means: { title: 'GROUP MEANS', unit: 'anger/irritation, 1–7 scale', rows: [['after angry faces', 2.53], ['after happy faces', 2.05]] },
    password: PASSWORD, sources: SRC,
  });
  const sourceText = n => { const r = SRC[n]; if (!r) throw new Error('POPW.short04.sourceText: n is 1 or 2'); return (r[0][0] + ' ' + r.slice(1).map(p => p[0]).join('')).trim(); };
  function sourceCard(g, n, x, y, o) {
    o = o || {}; const runs = SRC[n]; if (!runs) throw new Error('POPW.short04.sourceCard: n is 1 or 2');
    x = x == null ? 60 : x; y = y == null ? 292 : y;
    if (o.t != null && D2(o.t) < 0) return null;
    const s = o.scale == null ? 1.15 : o.scale, px = 26 * s, lh = 34 * s, pad = 22 * s, bar = 8 * s, maxW = o.maxW == null ? 890 : o.maxW;
    const FN = { tag: `700 ${px}px ${SANS}`, b: `700 ${px}px ${SANS}`, r: `400 ${px}px ${SANS}`, i: `italic 400 ${px}px ${SANS}` };
    g.save(); ls(g, 0); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    g.font = FN.tag; const tagW = g.measureText(runs[0][0]).width, indent = tagW + 12 * s, left = bar + pad, avail = maxW - left - indent - pad;
    const lines = [[]]; let lx = 0;
    for (let q = 1; q < runs.length; q++) {
      const [text, st] = runs[q]; g.font = FN[st];
      for (const word of text.split(/(?<= )/)) {
        if (!word) continue;
        const w = g.measureText(word).width, wt = g.measureText(word.trimEnd()).width;
        if (lx + wt > avail && lx > 0) { lines.push([]); lx = 0; }
        lines[lines.length - 1].push({ word, st, x: lx, w: wt }); lx += w;
      }
    }
    const used = Math.max(...lines.map(L => L.length ? L[L.length - 1].x + L[L.length - 1].w : 0));
    const W = Math.min(maxW, left + indent + used + pad), H = (62 + (lines.length - 1) * 34) * s;
    const k = o.t == null ? 1 : (() => { const d = D2(o.t); if (d >= 2) return 1; const u = (d + 1) / 3; return 1 - (1 - u) * (1 - u); })();
    if (o.pulse && o.pulse !== 1) { g.translate(x, y + H / 2); g.scale(o.pulse, o.pulse); g.translate(-x, -(y + H / 2)); }
    g.beginPath(); g.rect(x - 2, y - 2, (W + 4) * k, H + 4); g.clip();
    g.fillStyle = TOK.line; rr(g, x, y, W, H, 6 * s); g.fill();
    g.fillStyle = TOK.ochre; g.fillRect(x, y, bar, H);
    const edge = x - 2 + (W + 4) * k - 2, by = y + 41 * s, tx = x + left + indent;
    const put = (str, px2, py, w) => { if (k >= 1 || px2 + w <= edge) g.fillText(str, px2, py); };
    g.font = FN.tag; g.fillStyle = TOK.plum; put(runs[0][0], x + left, by, tagW);
    g.fillStyle = TOK.ink;
    lines.forEach((L, i) => L.forEach(wd => { g.font = FN[wd.st]; put(wd.word, tx + wd.x, by + i * lh, wd.w); }));
    g.restore();
    return { x, y, w: W, h: H, lines: lines.length, scale: s, px };
  }
  const DROP = [[-36, 0.05, 1.06], [10, -0.02, 0.98], [-3, 0.006, 1]];
  function label(g, which, x, y, o) {
    o = o || {}; x = x == null ? 540 : x; y = y == null ? 380 : y;
    let lines = Array.isArray(which) ? which.slice() : TEXT.labels[which] ? TEXT.labels[which].slice() : [String(which).toUpperCase()];
    const d = o.t == null ? 99 : D2(o.t); if (d < 0) return null;
    const maxW = o.maxW || 890, pad = 30, lw = o.lw != null ? o.lw : 2.75;
    let px = Math.max(44, o.size || 64);
    g.save(); g.textBaseline = 'alphabetic'; g.textAlign = 'center';
    const meas = () => { font(g, 900, px); ls(g, 0.04 * px); return Math.max(...lines.map(s => g.measureText(s).width)); };
    let tw = meas();
    if (lines.length === 1 && tw + 2 * pad > maxW) { const ws = lines[0].split(' '), m = Math.ceil(ws.length / 2); lines = [ws.slice(0, m).join(' '), ws.slice(m).join(' ')]; tw = meas(); }
    while (tw + 2 * pad > maxW && px > 44) { px -= 2; tw = meas(); }
    const lh = px * 1.08, w = tw + 2 * pad, h = lines.length * lh + pad * 1.3;
    const q = d < DROP.length ? DROP[d] : [0, 0, 1];
    g.translate(x, y + q[0]); g.rotate(q[1]); g.scale(q[2], q[2]);
    g.fillStyle = col(o.fill, 'cream'); g.strokeStyle = TOK.ink; g.lineWidth = lw; g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.fill(); g.stroke();
    g.fillStyle = TOK.ochre; g.fillRect(-w / 2 + pad, h / 2 - 15, w * 0.38, 6);
    g.fillStyle = col(o.colour, 'forest');
    const base = [];
    lines.forEach((s, i) => { const by = -h / 2 + pad * 0.55 + lh * (i + 0.8); g.fillText(s, 0, by); base.push({ x, y: y + by }); });
    ls(g, 0); g.restore();
    return { x: x - w / 2, y: y - h / 2, w, h, px, lines: base, d };
  }
  function year(g, text, x, y, o) {
    o = o || {}; const d = o.t == null ? 99 : D2(o.t); if (d < 0) return null;
    const px = o.size || 150;
    g.save(); font(g, 900, px); ls(g, 0.02 * px); g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = col(o.colour, 'forest');
    const sc = [1.18, 0.96, 1][d] || 1; g.translate(x, y); g.scale(sc, sc); g.fillText(text, 0, 0);
    const w = g.measureText(text).width; ls(g, 0); g.restore();
    return { x: x - w / 2, y: y - px * 0.72, w, h: px * 0.72 };
  }
  function name(g, text, x, y, o) {
    o = o || {}; const d = o.t == null ? 99 : D2(o.t); if (d < 0) return null;
    const px = Math.max(44, o.size || 58);
    g.save(); font(g, 800, px); ls(g, 0); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = col(o.colour, 'ink');
    g.globalAlpha *= d === 0 ? 0.5 : 1; g.translate(x, y + (d === 0 ? 10 : 0)); g.fillText(text, 0, 0);
    const w = g.measureText(text).width;
    if (d >= 1) { g.fillStyle = TOK.ochre; g.fillRect(-w / 2, 14, w * Math.min(1, d / 3), 6); }
    g.restore();
    return { x: x - w / 2, y: y - px * 0.72, w, h: px * 0.72 };
  }
  function namesCard(g, o) {
    o = o || {}; const N = RES.names, x = o.x == null ? N.x : o.x, dy = o.dy || 0, t = o.t || {}, lw = o.lw != null ? o.lw : 2.75;
    const C = { x: N.card.x + (x - N.x), y: N.card.y + dy, w: N.card.w, h: N.card.h };
    if (o.card !== false && !before(t.card)) {
      g.save(); g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = lw; rr(g, C.x, C.y, C.w, C.h, 14); g.fill(); g.stroke();
      g.fillStyle = TOK.ochre; g.fillRect(C.x + 2, C.y + 2, C.w - 4, 10); g.restore();
    }
    const yb = year(g, TEXT.year, x, N.year + dy, { t: t.year });
    const nb = TEXT.names.map((s, i) => name(g, s, x, N.names[i] + dy, { t: (t.names || [])[i] }));
    return { card: C, year: { x, y: N.year + dy, box: yb }, names: N.names.map((yy, i) => ({ x, y: yy + dy, box: nb[i] })) };
  }
  function splitLabel(g, text, x, y, o) {
    o = o || {}; const d = o.t == null ? 99 : D2(o.t); if (d < 0) return null;
    const px = Math.max(44, o.size || 44);
    g.save(); font(g, 900, px); ls(g, 0.06 * px); g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    const w = g.measureText(text).width - 0.06 * px;
    g.globalAlpha *= d === 0 ? 0.5 : 1; g.fillStyle = col(o.colour, 'forest'); g.fillText(text, x + 0.03 * px, y);
    g.fillStyle = col(o.rule, 'ochre'); g.fillRect(x - w / 2, y + 14, w * (d === 0 ? 0.4 : 1), 6);
    ls(g, 0); g.restore();
    return { x: x - w / 2, y: y - px * 0.72, w, h: px * 0.72 + 20 };
  }
  function wrapLines(g, text, maxW) {
    const words = String(text).split(' '), L = []; let cur = '';
    for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > maxW && cur) { L.push(cur); cur = w; } else cur = tt; }
    if (cur) L.push(cur); return L;
  }
  function finding(g, icon, text, x, y, maxW, o) {
    o = o || {}; const d = o.t == null ? 99 : D2(o.t); const px = Math.max(44, o.size || 44), lh = px * 1.12;
    g.save(); font(g, 900, px); ls(g, 0); const L = wrapLines(g, text, maxW - 80); g.restore();
    if (d < 0) return L.length * lh;
    g.save(); g.globalAlpha *= d === 0 ? 0.45 : 1;
    const sc = [1.12, 0.97, 1][d] || 1; g.translate(x, y); g.scale(sc, sc);
    sphere(g, 30, 0, 30, { lw: o.lw, highlight: false, seams: false });
    g.strokeStyle = TOK.paper; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(17, 7); g.lineTo(30, -7); g.lineTo(43, 7); g.stroke();
    font(g, 900, px); ls(g, 0); g.fillStyle = col(o.colour, 'ink'); g.textAlign = 'left'; g.textBaseline = 'middle';
    L.forEach((s, i) => g.fillText(s, 80, i * lh + px * 0.04));
    g.restore();
    return L.length * lh;
  }
  function results(g, o) {
    o = o || {}; const R = SPLIT.results, x = o.x == null ? R.x : o.x, y = o.y == null ? R.y : o.y, w = o.w == null ? R.w : o.w, px = Math.max(44, o.size || 44), gap = o.gap == null ? 22 : o.gap;
    const W = TEXT.findings[o.wording === 'precise' ? 'precise' : 'script'], ts = Array.isArray(o.t) ? o.t : [o.t, o.t, o.t], lh = px * 1.12;
    let yy = y; const items = [];
    W.forEach((s, i) => { const h = finding(g, 'up', s, x, yy + lh / 2, w, { t: ts[i], size: px, lw: o.lw }); items.push({ x, y: yy, w, h, text: s }); yy += h + gap; });
    return { x, y, w, h: yy - gap - y, items };
  }
  const SAFE = Object.freeze({ x0: 60, x1: 950, y0: 240, y1: 1500, railX: 950, railY: 1000, labelY: Object.freeze([280, 470]) });
  function guides(g, o) {
    o = o || {}; const a = o.alpha == null ? 1 : o.alpha;
    g.save(); g.globalAlpha *= a;
    g.fillStyle = 'rgba(27,24,32,0.28)'; g.fillRect(0, 0, FW, SAFE.y0); g.fillRect(0, SAFE.y1, FW, FH - SAFE.y1); g.fillRect(SAFE.railX, SAFE.railY, FW - SAFE.railX, SAFE.y1 - SAFE.railY);
    g.lineWidth = 3; g.setLineDash([14, 10]); g.strokeStyle = '#F3E6C8'; g.strokeRect(SAFE.x0, SAFE.y0, SAFE.x1 - SAFE.x0, SAFE.y1 - SAFE.y0);
    g.strokeStyle = TOK.ochre; g.strokeRect(SAFE.x0, SAFE.labelY[0], SAFE.x1 - SAFE.x0, SAFE.labelY[1] - SAFE.labelY[0]);
    g.strokeStyle = TOK.terracotta; g.strokeRect(SAFE.railX, SAFE.railY, FW - SAFE.railX, FH - SAFE.railY);
    g.restore();
  }

  // ================================================================== export
  POPW.short04 = {
    TOK, FIELD, TEXT, SAFE, W: FW, H: FH, TEA, RES, CITY, MACH, SPLIT, isBanned,
    teaRoom: makeSet('teaRoom', { back: teaRoomBack, front: teaRoomFront }),
    researchCanvas: makeSet('researchCanvas', { back: researchBack, front: researchFront }),
    city: makeSet('city', { back: cityBack }),
    conveyor: makeSet('conveyor', { back: conveyorBack, front: conveyorFront }),
    split: makeSet('split', { back: splitBack, front: splitFront }),
    sphere, sphereState, heap, toss, teaCup, cupInHand, door: doorProp,
    face, faceGrid, monitor, desk, chair, pwBubble, passwordCard, meansGraphic, memoryFrame, handoffMini,
    machineClock, machineCues,
    label, year, name, namesCard, splitLabel, finding, results, sourceCard, sourceText, guides,
  };
})(typeof window !== 'undefined' ? window : globalThis);
