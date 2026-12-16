/*!
 * kit/nora.js: Nora at 28, 12 and about 10 (Episode 02 cast). Owner: Cast, Nora. HEADER TO BE COMPLETED.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW, POPP = root.POPP;
  if (!POPW || !POPP || !POPW.ep02 || !POPP.ep02) throw new Error('nora.js: load pop_world.js, pop_people.js and ep02_kit.js first');
  const K = POPW.ep02, E = POPP.ep02, TOK = K.TOK, INK = (POPP.PAL && POPP.PAL.ink) || TOK.ink;
  // skin and hair are the shared rig's own editorial tones (Sam's); every other colour is a POPW.ep02.TOK token
  const SKIN = '#c98b62', HAIR = '#3b2a22';
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, s) => [a[0] * s, a[1] * s];
  const rot = (a, r) => { const c = Math.cos(r), s = Math.sin(r); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
  const norm = a => { const l = Math.hypot(a[0], a[1]) || 1e-9; return [a[0] / l, a[1] / l]; };
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = merge;
  // the shared rig's key helpers (it does not export them): leg {f, a, b}, arm {h, s, b, r, z}
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);

  // ------------------------------------------------------------------ paths (as the shared rig draws them)
  function blob(pts, tension) {
    const path = new Path2D(), n = pts.length, k = (tension == null ? 1 : tension) / 6;
    path.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      path.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    path.closePath(); return path;
  }
  function curve(pts, tension) {
    const path = new Path2D(), n = pts.length, k = (tension == null ? 1 : tension) / 6;
    path.moveTo(pts[0][0], pts[0][1]);
    if (n === 2) { path.lineTo(pts[1][0], pts[1][1]); return path; }
    for (let i = 0; i < n - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      path.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    return path;
  }
  const seg = (a, b) => { const p = new Path2D(); p.moveTo(a[0], a[1]); p.lineTo(b[0], b[1]); return p; };
  function ell(x, y, rx, ry, r) { const p = new Path2D(); r = r || 0; p.moveTo(x + Math.cos(r) * rx, y + Math.sin(r) * rx); p.ellipse(x, y, Math.abs(rx), Math.abs(ry), r, 0, TAU); p.closePath(); return p; }
  const circ = (x, y, r) => ell(x, y, r, r, 0);
  function capsule(a, b, ra, rb) {
    const path = new Path2D(), d = sub(b, a), L = Math.hypot(d[0], d[1]) || 1e-6, an = Math.atan2(d[1], d[0]);
    const s = Math.asin(clamp((ra - rb) / L, -0.99, 0.99)), a0 = an + Math.PI / 2 - s, a1 = an + 3 * Math.PI / 2 + s;
    path.moveTo(a[0] + Math.cos(a0) * ra, a[1] + Math.sin(a0) * ra);
    path.arc(a[0], a[1], ra, a0, a1); path.arc(b[0], b[1], rb, an - Math.PI / 2 + s, an + Math.PI / 2 - s);
    path.closePath(); return path;
  }
  // a pen in a local frame: flat fills with the rig's ink outline, ink lines (widths in units of the figure's line)
  function Pen(g, lw) { this.g = g; this.lw = lw; }
  Pen.prototype.shape = function (paths, col, ol) {
    const g = this.g; paths = Array.isArray(paths) ? paths : [paths];
    if (ol) { g.strokeStyle = INK; g.lineWidth = this.lw * 2 * ol; for (const p of paths) g.stroke(p); }
    g.fillStyle = col; for (const p of paths) g.fill(p);
  };
  Pen.prototype.line = function (path, w, col) { const g = this.g; g.strokeStyle = col || INK; g.lineWidth = this.lw * (w || 1); g.stroke(path); };
  Pen.prototype.dot = function (x, y, r, col) { const g = this.g; g.fillStyle = col || INK; g.fill(circ(x, y, r)); };
  // draw in a frame M (a DOMMatrix: local units -> canvas px); lwPx = the ink line in canvas px
  function inFrame(g, M, lwPx, fn) {
    g.save(); g.setTransform(M); g.lineJoin = 'round'; g.lineCap = 'round';
    const k = Math.sqrt(Math.abs(M.a * M.d - M.b * M.c)) || 1;
    const r = fn(new Pen(g, lwPx / k)); g.restore(); return r;
  }
  const mpt = (M, q) => { const r = M.transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };

  // ------------------------------------------------------------------ the three models
  // One head (the rig's skull and button nose, her own hair, eye, brow and mouths) on three bodies. Children are not
  // small adults: the head keeps nearly its size while the body under it shrinks (POPP.ep02.SCALE: 0.80 and 0.72).
  const BASE = { ep: 2, expr: 'neutral', skin: SKIN, face: { nose: 'button', ear: 0, brow: 0 }, hair: { type: 'none', color: HAIR }, acc: {}, over: {} };
  const N28 = merge(BASE, { id: 'nora28', name: 'Nora, 28', age: 28, seed: 131, stand: 'e2_n28_stand',
    head: 64, neck: 18, neckW: 21, torso: 170, leg: 300, arm: 262, ankle: 22, hipW: 24, shW: 43, hand: 60, shoe: 96,
    body: { hip: 47, waist: 40, chest: 43, sh: 44, belly: 2, bust: 8 },
    legW: { thigh: 44, knee: 28, calf: 31, ankle: 18 }, armW: { up: 26, el: 21, fo: 23, wr: 17 },
    headK: [1, 1, 1], eye: { y: -.56, r: .050 },
    top: { type: 'tee', color: TOK.cream, ease: 30, sleeve: .44, sleeveEase: 24 },
    bottom: { type: 'wide', color: TOK.slate, w: [64, 56, 56], cuff: 0 },
    shoes: { type: 'sock', color: SKIN, shade: SKIN }, barefoot: 1 });
  // daytime (the solos, the choir, the birthdays): the same cream top under a slate cardigan, dark trousers, flat shoes
  const N28D = merge(N28, { barefoot: 0,
    top: { type: 'cardigan', color: TOK.slate, inner: TOK.cream, sleeve: .97, ease: 22, sleeveEase: 12, hem: -.2, buttons: TOK.cream, pocket: 0 },
    bottom: { type: 'wide', color: TOK.nightDeep, w: [58, 48, 46], cuff: 0, lines: TOK.slate },
    shoes: { type: 'loafer', color: TOK.ink, sole: TOK.ink } });
  const N12 = merge(BASE, { id: 'nora12', name: 'Nora, 12', age: 12, seed: 137, stand: 'e2_n12_stand',
    head: 62, neck: 12, neckW: 19, torso: 132, leg: 232, arm: 196, ankle: 18, hipW: 19, shW: 36, hand: 52, shoe: 80,
    body: { hip: 36, waist: 32, chest: 34, sh: 36 },
    legW: { thigh: 30, knee: 21, calf: 23, ankle: 15 }, armW: { up: 21, el: 17, fo: 18, wr: 14 },
    headK: [1.03, 1, .97], eye: { y: -.55, r: .055 },
    top: { type: 'tee', color: TOK.slate, ease: 16, sleeve: .97, sleeveEase: 10 },
    bottom: { type: 'skirt', color: TOK.nightDeep, hem: .5 },
    socks: { color: TOK.cream, h: .34 },
    shoes: { type: 'loafer', color: TOK.ink, sole: TOK.ink }, uniform: 1 });
  const N10 = merge(BASE, { id: 'nora10', name: 'Nora, about 10', age: 10, seed: 139, stand: 'e2_n10_stand',
    head: 60, neck: 10, neckW: 18, torso: 120, leg: 204, arm: 174, ankle: 17, hipW: 18, shW: 34, hand: 50, shoe: 76,
    body: { hip: 34, waist: 31, chest: 32, sh: 34 },
    legW: { thigh: 28, knee: 20, calf: 22, ankle: 15 }, armW: { up: 20, el: 16, fo: 17, wr: 14 },
    headK: [1.05, 1, .95], eye: { y: -.545, r: .057 },
    top: { type: 'tee', color: TOK.cream, ease: 22, sleeve: .95, sleeveEase: 14, stripe: TOK.slate },
    bottom: { type: 'wide', color: TOK.cream, w: [46, 40, 40], cuff: 0, stripe: TOK.slate },
    shoes: { type: 'sock', color: SKIN, shade: SKIN }, barefoot: 1, stripes: 1 });
  const specFor = (spec, o) => spec.id === 'nora28' && o.wear === 'day' ? N28D : spec;

  // ------------------------------------------------------------------ the head (units of head height; origin = the base
  // of the skull; profile: +x = the way she faces; +y down). The skull and nose are the shared rig's, so the head sits on
  // the rig's neck exactly; the fringe and the one loose strand in front of her ear are hers at every age.
  const SKULL = [[-.20, .02], [-.42, -.28], [-.44, -.62], [-.28, -.92], [.02, -1.02], [.28, -.92], [.38, -.72], [.40, -.56], [.39, -.32], [.38, -.16], [.30, -.03], [.08, .05]];
  const NOSE = [[.36, -.52], [.50, -.44], [.50, -.34], [.38, -.32]];
  const SKULL_F = [[-.30, .02], [-.40, -.24], [-.43, -.60], [-.32, -.92], [0, -1.03], [.32, -.92], [.43, -.60], [.40, -.24], [.30, .02], [0, .10]];
  const skullPts = (K3, jaw) => SKULL.map(q => {
    let x = q[0] * K3[0], y = q[1] * (q[1] > -.2 ? K3[2] : K3[1]);
    if (jaw && q[0] > 0 && q[1] > -.2) { y += jaw * (q[1] > -.1 ? 1 : .45); x -= jaw * .2; }   // the jaw drops on an open vowel
    return [x, y];
  });
  const HAIR_P = [[.455, -.80, 1], [.475, -.92], [.33, -1.055], [.03, -1.115], [-.30, -1.05], [-.515, -.78], [-.56, -.36], [-.565, -.06], [-.61, .075, 1],
    [-.40, .095], [-.17, .06, 1], [-.135, -.22], [-.07, -.52], [.06, -.69], [.21, -.745], [.262, -.752, 1], [.285, -.815, 1], [.31, -.762, 1]];
  const STRAND_P = [[-.035, -.70], [.04, -.53], [.035, -.37], [.07, -.255, 1], [-.003, -.36], [-.013, -.53], [-.095, -.66]];
  const HAIR_F = [[-.50, .085, 1], [-.545, -.50], [-.42, -.95], [0, -1.14], [.42, -.95], [.545, -.50], [.50, .085, 1], [.335, .06, 1], [.365, -.30], [.335, -.66],
    [.30, -.775], [.10, -.752], [.062, -.755, 1], [.04, -.815, 1], [.015, -.76, 1], [-.30, -.775], [-.335, -.66], [-.365, -.30], [-.335, .06, 1]];
  const STRAND_F = [[-.34, -.70], [-.275, -.52], [-.262, -.36], [-.225, -.25, 1], [-.305, -.36], [-.322, -.52], [-.40, -.64]];
  const HAIR_B = [[-.50, .085, 1], [-.545, -.50], [-.42, -.95], [0, -1.14], [.42, -.95], [.545, -.50], [.50, .085, 1], [0, .12]];
  const MC = [.285, -.172], MCF = [0, -.18];   // the mouth's centre, profile and front: the same at every age

  // the sung mouths, one per syllable of "Lit-tle boat, car-ry me home" (w half-width, up / dn above and below the
  // centre, lift = how far the corners sit above it; o = a round mouth [rx, ry]; jaw = how far the chin drops)
  const SUNG = [
    { w: .080, up: .034, dn: .030, lift: .022, teeth: 1, jaw: .012 },   // 0 Lit
    { w: .052, up: .024, dn: .020, lift: .016, jaw: .004 },             // 1 tle
    { o: [.040, .060], jaw: .034 },                                     // 2 boat (long)
    { w: .082, up: .052, dn: .085, lift: .030, teeth: 1, jaw: .058 },   // 3 car
    { w: .095, up: .034, dn: .024, lift: .030, teeth: 1, jaw: .010 },   // 4 ry
    { w: .105, up: .030, dn: .052, lift: .034, teeth: 1, jaw: .024 },   // 5 me (long: the note the laugh lands on)
    { o: [.038, .046], jaw: .028 }];                                    // 6 home (long)
  const BREATH = { o: [.027, .035], jaw: .012 };
  function openMouth(m, c, front, k) {
    if (m.o) return ell(c[0] + (front ? 0 : .012 * k), c[1], m.o[0] * k * (front ? 1.1 : 1), m.o[1] * k, 0);
    const wb = m.w * k * (front ? 1.12 : 1), wf = m.w * k * (front ? 1.12 : .80), mx = c[0] + (wf - wb) / 2;   // profile: the far half is foreshortened
    return blob([[c[0] - wb, c[1] - m.lift * k], [mx, c[1] - m.up * k], [c[0] + wf, c[1] - m.lift * k], [c[0] + wf * .86, c[1] + m.dn * k * .45], [mx, c[1] + m.dn * k], [c[0] - wb * .86, c[1] + m.dn * k * .45]]);
  }
  function drawMouth(pen, m, front, k) {
    const c = front ? MCF : MC, g = pen.g, sx = front ? 1.15 : 1, P = (x, y) => [c[0] + x * k * sx, c[1] + y * k];
    if (isObj(m)) {
      const path = openMouth(m, c, front, k);
      pen.shape([path], TOK.ink, 1);
      if (m.teeth) { g.save(); g.clip(path); g.translate(0, -(m.up + m.dn) * k * .68); g.fillStyle = TOK.line; g.fill(path); g.restore(); }
      return;
    }
    if (m === 'smile') {
      if (front) { pen.line(curve([P(-.10, -.03), P(0, .026), P(.10, -.03)]), 1.1); for (const s of [-1, 1]) pen.line(seg(P(s * .108, -.05), P(s * .096, -.024)), .9); }
      else { pen.line(curve([P(-.105, -.032), P(-.02, .024), P(.07, -.03)]), 1.1); pen.line(seg(P(-.113, -.052), P(-.099, -.024)), .9); }
    } else if (m === 'soft') pen.line(front ? curve([P(-.075, -.012), P(0, .012), P(.075, -.012)]) : curve([P(-.07, -.012), P(-.005, .012), P(.06, -.014)]), 1.05);
    else if (m === 'tight') pen.line(front ? curve([P(-.06, .004), P(-.02, -.01), P(.02, .006), P(.06, -.006)]) : curve([P(-.06, .004), P(-.025, -.01), P(.012, .006), P(.05, -.008)]), 1.15);
    else pen.line(front ? seg(P(-.07, 0), P(.07, 0)) : curve([P(-.065, .002), P(0, .007), P(.06, -.006)]), 1.1);
  }
  // the part of a disc below a chord d from its centre (a pupil under a lid)
  function lidDot(pen, cx, cy, r, d) {
    const t = Math.asin(clamp(d / r, -1, 1)), p = new Path2D();
    p.moveTo(cx + Math.cos(t) * r, cy + Math.sin(t) * r); p.arc(cx, cy, r, t, Math.PI - t, false); p.closePath(); pen.g.fillStyle = INK; pen.g.fill(p);
  }
  // one eye: 'dot' | 'wide' | 'half' (under a lid) | 'arc' (a happy eye) | 'closed' (asleep) | 'shut' (a blink);
  // gz [dx, dy] slides the pupil (dx < 0 = behind her); sx mirrors for the far eye of a front face
  function drawEye(pen, kind, x, y, r, sx, gz) {
    const X_ = d => x + sx * d;
    if (kind === 'arc') pen.line(curve([[X_(-.07), y + .03], [x, y - .035], [X_(.07), y + .03]]), 1.15);
    else if (kind === 'closed') pen.line(curve([[X_(-.07), y - .012], [x, y + .03], [X_(.07), y - .012]]), 1.15);
    else if (kind === 'shut') pen.line(seg([X_(-.07), y + .006], [X_(.07), y + .012]), 1.15);
    else if (kind === 'half') { lidDot(pen, X_(.005), y + .02, r, -.012); pen.line(seg([X_(-.09), y + .006], [X_(.09), y + .01]), 1.3); }
    else {
      const dx = gz ? gz[0] : 0, dy = gz ? gz[1] : 0;
      pen.dot(X_(dx), y + dy, r * (kind === 'wide' ? 1.22 : 1));
      if (gz && (Math.abs(dx) > .012 || Math.abs(dy) > .012)) pen.line(curve([[X_(-.088), y - .03], [x, y - .062], [X_(.088), y - .036]]), 1);   // the lid shows when the eye turns
      pen.line(seg([X_(.035), y - .042], [X_(.085), y - .078]), .9);   // one lash
    }
  }
  // faces: eye, brow lifts [outer, middle, inner] (negative = up), mouth, gaze
  const GAZE = { ahead: null, back: [-.046, .012], down: [.012, .03], up: [.006, -.026], phone: [.02, .026] };
  const FACES = {
    neutral: { eye: 'dot', brow: [0, 0, 0], mouth: 'rest' },
    calm: { eye: 'dot', brow: [0, 0, .005], mouth: 'soft' },
    smile: { eye: 'dot', brow: [-.012, -.022, -.012], mouth: 'smile' },
    happy: { eye: 'arc', brow: [-.03, -.04, -.02], mouth: 'smile' },
    relief: { eye: 'arc', brow: [.012, -.02, -.06], mouth: 'smile' },
    held: { eye: 'dot', brow: [.0, -.012, -.05], mouth: 'smile' },          // the smile a beat too long: the eye has stopped smiling
    worry: { eye: 'dot', brow: [.02, -.02, -.08], mouth: 'tight' },
    hurt: { eye: 'dot', brow: [.022, -.012, -.075], mouth: 'tight', gaze: 'back' },
    startle: { eye: 'wide', brow: [-.05, -.08, -.07], mouth: 5 },            // the laugh lands: stopped on "me"
    firm: { eye: 'dot', brow: [-.005, .01, .03], mouth: 'rest' },
    sleep: { eye: 'closed', brow: [.01, .012, .01], mouth: 'rest' },
    sleepsmile: { eye: 'closed', brow: [.0, -.01, -.01], mouth: 'smile' }
  };
  function faceState(ch, p, o) {
    const F = FACES[o.expr || p.expr] || FACES.neutral;
    const st = { eye: F.eye, brow: F.brow.slice(), mouth: typeof F.mouth === 'number' ? SUNG[F.mouth] : F.mouth, gaze: GAZE[F.gaze] || null, jaw: 0, mk: 1 };
    const sing = o.sing != null ? o.sing : p.sing;
    if (sing === 'breath') { st.mouth = BREATH; st.brow = st.brow.map(v => v - .02); }
    else if (sing === 'smile') st.mouth = 'smile';
    else if (sing === 'rest') st.mouth = 'rest';
    else if (sing != null && SUNG[sing | 0]) { st.mouth = SUNG[sing | 0]; if (sing === 2 || sing === 5 || sing === 6) st.brow = st.brow.map(v => v - .016); }
    if (o.mouth != null) st.mouth = typeof o.mouth === 'number' ? SUNG[o.mouth] : o.mouth === 'breath' ? BREATH : o.mouth;
    if (isObj(st.mouth)) st.jaw = st.mouth.jaw || 0;
    if (o.mouthK) st.mk = o.mouthK;
    if (o.eyes != null) { if (Array.isArray(o.eyes)) st.gaze = o.eyes; else if (o.eyes in GAZE) st.gaze = GAZE[o.eyes]; else st.eye = o.eyes; }
    const fr = o.t != null ? Math.floor(o.t * 12 + 1e-6) + (o.offset || 0) : null;
    if (o.blink === true || (o.blink == null && fr != null && (fr + ch.seed * 7) % 43 === 0 && st.eye !== 'arc' && st.eye !== 'closed')) st.eye = 'shut';
    return st;
  }
  function headProfile(pen, ch, st) {
    const E_ = ch.eye, b = st.brow;
    pen.shape([blob(skullPts(ch.headK, st.jaw)), blob(NOSE)], ch.skin, 0);
    pen.line(curve([NOSE[2], NOSE[3], [.34, -.34]]), .9);
    drawEye(pen, st.eye, .22, E_.y, E_.r, 1, st.gaze);
    if (ch.age > 20) pen.line(curve([[.165, E_.y + .088], [.225, E_.y + .104], [.28, E_.y + .09]]), .7);   // 2 a.m.: grown, and tired
    drawMouth(pen, st.mouth, false, st.mk);
    pen.shape([blob(HAIR_P)], HAIR, 0);
    pen.shape([blob(STRAND_P)], HAIR, 0);
    pen.line(curve([[.115, -.672 + b[0]], [.21, -.70 + b[1]], [.32, -.684 + b[2]]]), 1.3);
  }
  function headFront(pen, ch, st, eyes) {
    const E_ = ch.eye, b = st.brow, ey = E_.y + .02, ex = .15;
    pen.shape([blob(SKULL_F)], ch.skin, 0);
    const kinds = eyes || [st.eye, st.eye];
    for (const sx of [-1, 1]) {
      drawEye(pen, kinds[sx < 0 ? 0 : 1], sx * ex, ey, E_.r, sx, st.gaze ? [st.gaze[0] * sx, st.gaze[1]] : null);
      pen.line(curve([[sx * (ex + .085), ey - .132 + b[0]], [sx * ex, ey - .162 + b[1]], [sx * (ex - .075), ey - .136 + b[2]]]), 1.3);
    }
    pen.line(curve([[-.04, -.335], [0, -.318], [.04, -.335]]), 1);
    drawMouth(pen, st.mouth, true, st.mk);
    pen.shape([blob(HAIR_F)], HAIR, 0);
    pen.shape([blob(STRAND_F)], HAIR, 0);
  }
  function headBack(pen) { pen.shape([blob(HAIR_B)], HAIR, 0); }

  // ------------------------------------------------------------------ the torso's own frame (rig units from the pelvis):
  // the rig's spine for this key, so a collar, a button or a stripe sits where the rig drew the top
  function torsoOf(ch, p) {
    const k = p.tst || 1, T = ch.torso * (p.tsy || 1) * k, w = 1 / Math.sqrt(k);
    const lean = (p.lean || 0) * D2R, lt = lean + (p.bend || 0) * D2R, arch = p.arch || 0;
    const up = [Math.sin(lean), -Math.cos(lean)], fw = [Math.cos(lean), Math.sin(lean)], upT = [Math.sin(lt), -Math.cos(lt)];
    const chest = p.bend ? add(mul(up, T * .5), mul(upT, T * .5)) : mul(up, T);
    const ctl = p.bend ? add(mul(up, T * .5), mul(fw, 2 * arch * T)) : add(mul(chest, .5), mul(fw, 2 * arch * T));
    const quad = s => { const u = 1 - s; return [2 * u * s * ctl[0] + s * s * chest[0], 2 * u * s * ctl[1] + s * s * chest[1]]; };
    const t0 = norm(ctl), t1 = norm(sub(chest, ctl));
    const spine = s => s < 0 ? mul(t0, s * T) : s > 1 ? add(chest, mul(t1, (s - 1) * T)) : quad(s);
    const stan = s => s <= 0 ? t0 : s >= 1 ? t1 : norm(sub(quad(Math.min(1, s + .02)), quad(Math.max(0, s - .02))));
    const at = (s, wd, c) => { const q = spine(s), t = stan(s), r = [q[0] - t[1] * wd, q[1] + t[0] * wd]; if (c) r.push(1); return r; };
    return { at, T, turn: p.turn == null ? .2 : p.turn, w };
  }
  // Nora at 12: the cream collar, the placket, and the buttons: the one at the collar is the film's red button
  function uniform(pen, ch, p) {
    const S = torsoOf(ch, p), at = S.at, cw = ch.neckW, off = ch.body.sh * S.w * .5 * S.turn;
    const cl = blob([at(1.035, -cw * .62, 1), at(.94, -cw * .12 + off * .35, 1), at(.965, -cw * .95 + off * .1)]);
    const cr = blob([at(1.035, cw * .62 + off * .35, 1), at(.94, cw * .22 + off * .5, 1), at(.965, cw * 1.05 + off * .45)]);
    const cx = off * .42 + cw * .05;
    pen.line(curve([at(.93, cx), at(.76, cx + 1), at(.58, cx + 1)]), .8);
    pen.shape(S.turn > .75 ? [cr] : [cl, cr], TOK.cream, 1);
    for (const s of [.74, .61]) pen.shape([circ(...at(s, cx + 1), 4)], TOK.cream, .45);
    const bc = at(.875, cx + .5), r = 5.4;
    pen.shape([circ(bc[0], bc[1], r)], TOK.rec, .45);
    return { c: bc, r };
  }
  // Nora at 10: slate stripes down the pyjama top
  function stripes(pen, ch, p) {
    const S = torsoOf(ch, p), at = S.at, b = ch.body, e = ch.top.ease || 14, kF = 1 - .2 * S.turn, kB = 1 - .38 * S.turn, g = pen.g;
    const rows = [[-.12, (b.waist + e - 2) * 1, 1], [.6, b.chest + e - 4], [.82, b.chest + e], [.95, b.sh + e * .6], [1.02, b.sh * .7], [1.05, ch.neckW * .62]];
    const F = rows.map(r => at(r[0], r[1] * S.w * kF, r[2])), B = rows.map(r => at(r[0], -r[1] * S.w * kB, r[2]));
    g.save(); g.clip(blob(F.concat(B.reverse())));
    const off = b.sh * .5 * S.turn;
    for (let x = -70; x <= 70; x += 11.5) pen.line(curve([-.12, .2, .5, .8, .955].map(s => at(s, x + off * .5))), 1.25, TOK.slate);
    g.restore();
  }

  // bare feet: the rig's socked foot in her skin, redrawn here without the sock's cuff and with toes (the same outline,
  // only below the trouser hem, so the pyjama leg still falls over the ankle)
  function ik(S, E2, l1, l2, bend) {
    const d = sub(E2, S); let c = Math.hypot(d[0], d[1]);
    const dh = c > 1e-6 ? mul(d, 1 / c) : [0, 1], n = [dh[1], -dh[0]];
    if (c >= l1 + l2 - 0.5) return add(S, mul(d, l1 / (l1 + l2)));
    c = Math.max(c, Math.abs(l1 - l2) + 1);
    const A = Math.acos(clamp((l1 * l1 + c * c - l2 * l2) / (2 * l1 * c), -1, 1));
    return add(S, add(mul(dh, l1 * Math.cos(A)), mul(n, (bend || 1) * l1 * Math.sin(A))));
  }
  function bareFeet(g, Mt, lwPx, ch, p, info) {
    const inv = Mt.inverse(), L = ch.leg, k = ch.shoe, G = ch.ankle, w = ch.legW.ankle * .56;
    const lean = (p.lean || 0) * D2R, pa = rot([Math.cos(lean), Math.sin(lean)], (p.ptilt || 0) * D2R);
    const hk = ch.hipW / Math.sqrt(p.tst || 1) * (1 - .7 * (p.turn == null ? .2 : p.turn));
    for (const s of (p.legs === 'BF' ? ['B', 'F'] : ['F', 'B'])) {
      const q = p['l' + s] || (s === 'F' ? { f: [.1, 0] } : {}), ankD = info['foot' + s], ank = mpt(inv, ankD);
      const hip = s === 'B' ? mul(pa, -hk) : mul(pa, hk * .95), sx = Math.sign(ank[0] - hip[0]) || 1, dk = add(hip, [sx * L * .49, L * .08]);
      const f = q.f || [0, 0];
      const knee = q.k ? add(ank, [(q.k[0] - f[0]) * L, (q.k[1] - f[1]) * L])
        : p.seat && Math.hypot(ank[0] - dk[0] - sx * L * (.08 + (q.sw || 0)), ank[1] - dk[1] - L * .49) < 1 ? dk : ik(hip, ank, L * .5, L * .5, q.b == null ? 1 : q.b);
      const a = q.a || 0, u = rot(norm(sub(knee, ank)), -a * D2R), n = [-u[1], u[0]];
      const at = (s2, t) => [u[0] * s2 * k + n[0] * t * w, u[1] * s2 * k + n[1] * t * w];
      inFrame(g, new DOMMatrix([Mt.a, Mt.b, Mt.c, Mt.d, ankD[0], ankD[1]]).rotate(a), lwPx, pen => {
        const c0 = mul(u, .045 * k), R = 4 * k, gg = pen.g, cl = new Path2D();
        cl.moveTo(c0[0] + n[0] * R, c0[1] + n[1] * R); cl.lineTo(c0[0] - n[0] * R, c0[1] - n[1] * R);
        cl.lineTo(c0[0] - n[0] * R - u[0] * R, c0[1] - n[1] * R - u[1] * R); cl.lineTo(c0[0] + n[0] * R - u[0] * R, c0[1] + n[1] * R - u[1] * R); cl.closePath();
        gg.save(); gg.clip(cl);
        pen.shape([blob([at(.40, 1), at(.02, 1.04), [.22 * k, G - .165 * k], [.40 * k, G - .115 * k], [.52 * k, G - .125 * k], [.615 * k, G - .065 * k],
          [.58 * k, G - .005 * k], [.40 * k, G], [.14 * k, G - .014 * k], [-.10 * k, G], [-.16 * k, G - .03 * k], [-.175 * k, G - .10 * k], at(-.03, -1.05), at(.40, -1)])], ch.skin, 1);
        gg.restore();
        pen.line(seg([.478 * k, G - .122 * k], [.486 * k, G - .078 * k]), .75);   // toes
        pen.line(seg([.538 * k, G - .116 * k], [.544 * k, G - .07 * k]), .75);
      });
    }
  }

  // ------------------------------------------------------------------ the figure
  // POPP.ep02.figure(g, 'nora28' | 'nora12' | 'nora10', opts): the shared rig draws the body in three layers (the arm
  // behind, the body, the arms in front); her head, the uniform's collar and button, the stripes and what she holds are
  // drawn between them. See the header for opts and the info it returns.
  function figureNora(g, spec0, o) {
    o = o || {};
    const ch = specFor(spec0, o);
    const pose = o.pose && POPP._POSES[o.pose] ? o.pose : spec0.stand;
    const def = POPP._POSES[pose], n = def.keys.length;
    const i = o.drawing != null ? ((o.drawing % n) + n) % n : o.t != null ? POPP.drawingAt(pose, o.t, o.offset).drawing : (def.hero || 0);
    const p0 = def.keys[i];
    const st = faceState(ch, p0, o);
    let mod = singMod(p0, o);
    if (o.mod) mod = merge(mod || {}, o.mod);
    const p = mod ? merge(p0, mod) : p0;
    const scale = o.scale == null ? 1 : o.scale, lw = o.lw || 2.6 * Math.pow(scale, .6);
    const M0 = g.getTransform(), lwPx = lw * (Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c)) || 1);
    // a held thing drawn by a function is drawn once, in the layer its arm is in
    let pass = '';
    const once = s => { const f = o['hold' + s]; return typeof f !== 'function' ? f : (gg, a) => ((p['a' + s] || {}).z === 'back' ? 'back' : 'arms') === pass ? f(gg, a) : undefined; };
    const base = Object.assign({}, o, { pose, drawing: i, mod: mod || undefined, expr: 'neutral', lw });
    if (o.holdF !== undefined) base.holdF = once('F');
    if (o.holdB !== undefined) base.holdB = once('B');
    // 1: the arm behind (and, from a profile head, the head's frame for this drawing)
    pass = 'back';
    const i0 = POPP.figure(g, ch, Object.assign({}, base, { layer: 'back', look: 0 }));
    const P0 = i0.head, d1 = sub(i0.face, P0), d2 = sub(i0.mouth, P0), det = .085;
    const U = [(.87 * d1[0] - .55 * d2[0]) / det, (.87 * d1[1] - .55 * d2[1]) / det], V = [(.3 * d2[0] - .32 * d1[0]) / det, (.3 * d2[1] - .32 * d1[1]) / det];
    const hd = p.head || {}, hA = (p.lean || 0) + (p.bend || 0) + (hd.tilt || 0), h = ch.head;
    const Mh0 = new DOMMatrix([U[0], U[1], V[0], V[1], P0[0] + 1.05 * V[0], P0[1] + 1.05 * V[1]]);
    const view = o.view || p.view || null;
    const hv = view === 'back' ? 'back' : (o.look != null ? (+o.look || 0) : view === 'front' ? 1 : (hd.front || 0)) > .5 ? 'front' : 'profile';
    const Mh = hv === 'front' ? Mh0.rotate(-.4 * hA).translate(-.02, 0) : hv === 'back' ? Mh0.rotate(-.4 * hA) : hd.flip ? Mh0.rotate(-2 * (hd.tilt || 0)).translate(-(hd.fx || 0), 0).scale(-1, 1) : Mh0;
    const Mt = new DOMMatrix([U[0] / h, U[1] / h, V[0] / h, V[1] / h, i0.hip[0], i0.hip[1]]).rotate(-hA);
    // 2: the body, then what is hers on it, then her head
    pass = 'body';
    const info = POPP.figure(g, ch, Object.assign({}, base, { layer: 'body' }));
    let button = null;
    if (ch.barefoot && !view) bareFeet(g, Mt, lwPx, ch, p, info);
    if (ch.uniform && view !== 'back') { const bt = inFrame(g, Mt, lwPx, pen => uniform(pen, ch, p)); button = { c: mpt(Mt, bt.c), r: bt.r * Math.hypot(Mt.a, Mt.b) }; }
    if (ch.stripes && view !== 'back') inFrame(g, Mt, lwPx, pen => stripes(pen, ch, p));
    inFrame(g, Mh, lwPx, pen => hv === 'front' ? headFront(pen, ch, st, o.eyePair) : hv === 'back' ? headBack(pen) : headProfile(pen, ch, st));
    // 3: the arms in front
    pass = 'arms';
    POPP.figure(g, ch, Object.assign({}, base, { layer: 'arms' }));
    // info: the rig's (page px, each point an [x, y] array that also has .x and .y), plus hers
    const inv = M0.inverse(), out = {};
    const pt = q => { const r = inv.transformPoint(new DOMPoint(q[0], q[1])), a = [r.x, r.y]; a.x = r.x; a.y = r.y; return a; };
    for (const k in info) { const v = info[k]; out[k] = Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' ? pt(v) : v; }
    out.mouth = pt(mpt(Mh, hv === 'front' ? MCF : MC));
    out.eye = pt(mpt(Mh, hv === 'front' ? [0, ch.eye.y + .02] : [.22, ch.eye.y]));
    out.top = out.head[1]; out.pose = pose; out.headView = hv;
    out.headH = Math.hypot(V[0], V[1]) / (Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c)) || 1);
    if (button) { out.button = pt(button.c); out.button.r = button.r / (Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c)) || 1); }
    return out;
  }
  // the body sings too: the chest lifts on the breath, the head tips a little on the long notes
  function singMod(p, o) {
    const s = o.sing != null ? o.sing : p.sing;
    if (s == null || s === 'rest' || s === 'smile') return null;
    const ht = (p.head || {}).tilt || 0, tst = p.tst || 1;
    if (s === 'breath') return { tst: tst * 1.035, shrug: (p.shrug || 0) + .16, head: { tilt: ht - 5 } };
    const long = s === 2 || s === 5 || s === 6;
    return { tst: tst * (long ? 1.015 : 1.006), head: { tilt: ht - (long ? 6 : s === 3 ? 3 : s === 1 ? -1 : 1) } };
  }

  E.addCast('nora28', N28, figureNora);
  E.addCast('nora12', N12, figureNora);
  E.addCast('nora10', N10, figureNora);

  // ------------------------------------------------------------------ poses
  // standing, upright and quiet (the shared rig's straight idle): a slow breath on two drawings
  const ST = { turn: .3, root: [0, -.985], lean: 0, ptilt: 2, tilt: -1, tuck: .6, head: { tilt: 5, dx: .02 }, expr: 'neutral',
    lB: lg(-.10, 0, -2), lF: lg(.09, 0, 3), aF: am(.0, .95, 'relax', -1, 2), aB: am(-.05, .95, 'relax', -1, 2, 'back') };
  const breathe = (k, x2) => [X(k, { fr: 12 }), X(k, X({ root: [k.root[0], k.root[1] - .003], tst: 1.012, fr: 12 }, x2 || {}))];
  // twelve, at the front of the class: hands clasped in front of her, feet together
  const C12 = X(ST, { turn: .15, tuck: .3, head: { tilt: 3, dx: .02 }, lB: lg(-.07, 0, -3), lF: lg(.07, 0, 3),
    aF: am(-.10, .80, 'fist', -1, 24, 'front'), aB: am(.19, .79, 'fist', 1, -4, 'front') });
  const S10 = X(ST, { head: { tilt: 8, dx: .03 }, lean: 1, lB: lg(-.09, 0, -2), lF: lg(.10, 0, 4) });
  // head and shoulders for the close-up: the same key at every age, so the heads sit alike
  const BUST = X(ST, { turn: .15, tuck: .3, head: { tilt: 2, dx: .02 } });
  E.addPoses({
    e2_n28_stand: { loop: true, keys: breathe(ST) },
    e2_n12_stand: { loop: true, keys: breathe(C12) },
    e2_n10_stand: { loop: true, keys: breathe(S10) },
    e2_n_bust: { loop: true, keys: breathe(BUST) }
  });

  // ------------------------------------------------------------------ close-up: her face (row 1 to row 2's match cut)
  // noraFace(g, {age, x, y, scale, sing, expr, eyes, blink, lw}): head and shoulders, placed by the MOUTH: (x, y) is the
  // centre of her mouth and scale 1 makes the head 540 px tall, at 12 and at 28 alike.
  function noraFace(g, o) {
    o = o || {};
    const id = o.age === 12 ? 'nora12' : o.age === 10 ? 'nora10' : 'nora28', ch = E.cast[id];
    const sc = (o.scale == null ? 1 : o.scale) * 540 / ch.head, x = o.x || 0, y = o.y || 0;
    const opts = Object.assign({}, o, { pose: o.pose || 'e2_n_bust', scale: sc, facing: o.facing || 1, lw: o.lw || K.LW * 1.8 * (o.scale == null ? 1 : o.scale) });
    if (o.t == null && o.drawing == null) opts.drawing = 0;
    // where the mouth falls for this drawing (a dry pass: nothing is painted), then the figure with the mouth on (x, y)
    g.save(); g.beginPath(); g.rect(0, 0, 0, 0); g.clip();
    const dry = figureNora(g, ch, Object.assign({}, opts, { x: 0, y: 0 })); g.restore();
    return figureNora(g, ch, Object.assign({}, opts, { x: x - dry.mouth[0], y: y - dry.mouth[1] }));
  }
  E.add('noraFace', noraFace);
})(typeof window !== 'undefined' ? window : globalThis);
