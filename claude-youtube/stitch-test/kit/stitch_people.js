/* stitch_people.js — SPEOPLE: the stitched cast of "Stitch Test".
 * ---------------------------------------------------------------------------
 * Six original characters, hand-embroidered in the naive style: satin-stitch
 * skin and clothes (solid or striped threads), back-stitch outlines (black on
 * skin and shoes, a near-black thread of the garment's own colour on clothes),
 * black satin hair laid from the crown or French-knot curls, French-knot eyes,
 * a tiny nose stitch and a small mouth stitch. Every body part is a path plus a
 * stitch style, drawn through the Stitch engine (window.STITCH, kit/stitch.js).
 * Without the engine, parts fall back to flat fills with dashed outlines.
 *
 * Load order: kit/stitch.js, (kit/stitch_world.js), then this file. Canvas 2D.
 *
 * THE CAST (ids; aliases in brackets)
 *   mira  (lead)                 young adult; black bob with a fringe; rose/brick
 *                                striped jumper, wide mustard trousers; skin4
 *   elsa  (gran, older_woman)    short and round; white French-knot curls, round
 *                                glasses; rose cardigan, long brick skirt; skin1
 *   joe   (grandad, older_man)   tall, slight stoop; bald, white fringe and
 *                                moustache; brick waistcoat, pinstripes; skin6
 *   pip   (child, kid)           bowl cut; mustard raincoat, brick wellies; skin3
 *   teo   (friend)               tall; French-knot curls; leaf jacket, sky/cream
 *                                striped trousers; skin5
 *   bram  (neighbour)            stout; ginger beard, striped beanie; striped
 *                                shirt, leaf dungarees; skin2
 *   Skin threads run pale (skin1) to deep brown (skin6).
 *
 * SIZE
 *   SPEOPLE.ADULT_H = 330: at scale 1 the lead stands exactly 330 px tall
 *   (the World's places use scale 460/330 = 1.39). Others: Elsa 294, Joe 347,
 *   Pip 201, Teo 359, Bram 337. SPEOPLE.height(who, scale) gives any of them.
 *   Thread weight stays near real size: a small figure gets fewer threads, not
 *   thinner ones.
 *
 * API
 *   SPEOPLE.figure(g, who, opts) -> anchors
 *     opts   x, y      canvas point on the ground under the hips      [960, 900]
 *            scale     1 = the lead is ADULT_H (330) px tall          [1]
 *            facing    1 = looks right, -1 = looks left               [1]
 *            pose      'stand' 'walk' 'run' 'sit' 'kneel' 'wave' 'point'
 *                      'hug' 'hold' 'look_up'                        ['stand']
 *            phase     cycles for walk/run/wave (0..1 = one cycle). Held
 *                      drawings, not tweens: walk and run have 4 drawings,
 *                      wave 2. Omitted: phase = t * rate (walk 1/s, run 1.5/s,
 *                      wave 2/s).
 *            expr      'neutral' 'happy' 'sad' 'surprised' 'worried' 'asleep'
 *                      (eyes, brows and the mouth stitch change; sad tilts the
 *                      head down and adds a sky-blue tear; hug defaults happy)
 *            t         seconds. The boil re-stitches at 12 fps: same
 *                      floor(t*12) -> identical pixels.
 *            holding   'cup' | 'letter' | 'basket'. With pose 'hold' the arms
 *                      take the object (letter: both hands; basket: hanging);
 *                      with any other pose it sits in the front hand.
 *            seat      'ground' (sit on the floor, one knee up) or a chair
 *                      (default). seatY: canvas y of a seat surface (e.g.
 *                      SWORLD.chair(...).seatY or a place's anchors.seats[i].y):
 *                      hips go on it, shins angle forward if it is low, feet
 *                      dangle if it is high. Without seatY the hips sit at
 *                      knee height; anchors.seat tells the World where.
 *            partner   for 'hug': a cast id -> both drawn hugging (SPEOPLE.hug)
 *            zzz       with 'asleep': little stitched z's above the head
 *            boil      engine jitter amplitude (1); wobble: part nudge px (0.45)
 *     anchors (canvas px): { head, headTop, hands:{front, back},
 *              feet:{front, back}, hip, seat, hold (held object centre or null),
 *              shoulders:{front, back}, bbox:[x0,y0,x1,y1], height }
 *
 *   SPEOPLE.hug(g, whoA, whoB, {x, y, scale, t, expr, exprB}) -> {a, b}
 *     A on the left facing right, B on the right facing left, centred on x.
 *     Each front arm crosses the other's back; heads lean in; eyes happy.
 *     The shorter one stands in front; an adult kneels to hug a child.
 *   SPEOPLE.bust(g, who, {x, y, scale, facing, expr, t, look:'up', clipW})
 *     Head and shoulders for close-ups; (x, y) is the chin point; clipW = clip
 *     width in px. Returns anchors.
 *   SPEOPLE.stride(who, 'walk'|'run', scale)  ground covered per cycle in px:
 *     x = x0 + stride * phase keeps feet from skating.
 *   SPEOPLE.held(t)        t on the 12 fps stop-motion clock; step positions
 *                          with it too (x = x0 + speed * SPEOPLE.held(t)).
 *   SPEOPLE.height(who, scale), SPEOPLE.ADULT_H
 *   SPEOPLE.cast / .ids / .poses / .expressions / .drawings(pose)
 *   SPEOPLE.layers(who, opts) -> {ops, anchors}: parts grouped by layer
 *     (behind, legs, body, head, front, over) for custom compositing;
 *     draw them with SPEOPLE.drawOps(g, ops, opts) using the same opts.
 *
 * Speed: about 3-30 ms a figure at 1080p (French-knot curls cost most).
 * Draw order in a place: place -> figures -> SWORLD <place>Front.
 * Deterministic: no Math.random, no clock.
 * ---------------------------------------------------------------------------
 */
(function (root) {
  'use strict';

  // ---------------------------------------------------------------- utils
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hashStr(s) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  const PI = Math.PI;
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const mul = (a, k) => [a[0] * k, a[1] * k];
  const len = (a) => Math.hypot(a[0], a[1]);
  const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l]; };
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  const rot = (p, a) => { const c = Math.cos(a), s = Math.sin(a); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; };
  // angle measured from straight down, + swings toward facing (+x)
  const dirA = (a) => [Math.sin(a), Math.cos(a)];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  function smooth(pts, closed = true, seg = 5) {
    const n = pts.length, out = [];
    const get = (i) => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
    const last = closed ? n : n - 1;
    for (let i = 0; i < last; i++) {
      const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
      for (let s = 0; s < seg; s++) {
        const t = s / seg, t2 = t * t, t3 = t2 * t;
        out.push([
          0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
          0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
        ]);
      }
    }
    if (!closed) out.push(pts[n - 1]);
    return out;
  }
  function ellipse(c, rx, ry, n = 22, a = 0) {
    const out = [];
    for (let i = 0; i < n; i++) {
      const t = (i / n) * 2 * PI;
      out.push(add(c, rot([Math.cos(t) * rx, Math.sin(t) * ry], a)));
    }
    return out;
  }
  // capsule from p0 to p1 with radii r0, r1; caps 'round' | 'flat'
  function capsule(p0, p1, r0, r1, cap0 = 'round', cap1 = 'round', n = 7) {
    const d = sub(p1, p0);
    const th = Math.atan2(d[1], d[0]);
    const out = [];
    if (cap0 === 'round') {
      for (let i = 0; i <= n; i++) { const a = th + PI / 2 + (i / n) * PI; out.push([p0[0] + Math.cos(a) * r0, p0[1] + Math.sin(a) * r0]); }
    } else {
      out.push([p0[0] + Math.cos(th + PI / 2) * r0, p0[1] + Math.sin(th + PI / 2) * r0]);
      out.push([p0[0] + Math.cos(th - PI / 2) * r0, p0[1] + Math.sin(th - PI / 2) * r0]);
    }
    if (cap1 === 'round') {
      for (let i = 0; i <= n; i++) { const a = th - PI / 2 + (i / n) * PI; out.push([p1[0] + Math.cos(a) * r1, p1[1] + Math.sin(a) * r1]); }
    } else {
      out.push([p1[0] + Math.cos(th - PI / 2) * r1, p1[1] + Math.sin(th - PI / 2) * r1]);
      out.push([p1[0] + Math.cos(th + PI / 2) * r1, p1[1] + Math.sin(th + PI / 2) * r1]);
    }
    out.cap0n = cap0 === 'round' ? n + 1 : 2; // points in the start cap (for open outlines)
    return out;
  }
  // one polygon along p0-p1-p2 (a nearly straight limb), mitred at p1
  function limbPoly(p0, p1, p2, r0, r1, r2, cap0 = 'round', cap2 = 'round', n = 7) {
    const d1 = norm(sub(p1, p0)), d2 = norm(sub(p2, p1));
    const n1 = [-d1[1], d1[0]], n2 = [-d2[1], d2[0]];
    let nm = norm(add(n1, n2)); if (!isFinite(nm[0])) nm = n1;
    const k = r1 / Math.max(0.5, nm[0] * n1[0] + nm[1] * n1[1]);
    const th1 = Math.atan2(d1[1], d1[0]), th2 = Math.atan2(d2[1], d2[0]);
    const out = [];
    if (cap0 === 'round') for (let i = 0; i <= n; i++) { const a = th1 + PI / 2 + (i / n) * PI; out.push([p0[0] + Math.cos(a) * r0, p0[1] + Math.sin(a) * r0]); }
    else { out.push(add(p0, mul(n1, r0)), add(p0, mul(n1, -r0))); }
    const c0 = out.length;
    out.push(add(p1, mul(nm, -k)));
    if (cap2 === 'round') for (let i = 0; i <= n; i++) { const a = th2 - PI / 2 + (i / n) * PI; out.push([p2[0] + Math.cos(a) * r2, p2[1] + Math.sin(a) * r2]); }
    else { out.push(add(p2, mul(n2, -r2)), add(p2, mul(n2, r2))); }
    out.push(add(p1, mul(nm, k)));
    out.cap0n = c0;
    return out;
  }
  const bendOf = (p0, p1, p2) => { const a = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]), b = Math.atan2(p2[1] - p1[1], p2[0] - p1[0]); let d = Math.abs(b - a); if (d > PI) d = 2 * PI - d; return d; };
  function hull(points) {
    const p = points.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    if (p.length < 3) return p;
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
    for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
    up.pop(); lo.pop();
    return lo.concat(up);
  }
  // 2-bone IK: shoulder s, target t, lengths l1,l2; bend +1/-1 -> [elbow, wrist]
  function ik(s, t, l1, l2, bend) {
    let d = sub(t, s); let dl = len(d);
    const max = (l1 + l2) * 0.995;
    if (dl > max) { d = mul(norm(d), max); dl = max; }
    dl = Math.max(dl, Math.abs(l1 - l2) + 0.5);
    const base = Math.atan2(d[1], d[0]);
    const a = Math.acos(clamp((l1 * l1 + dl * dl - l2 * l2) / (2 * l1 * dl), -1, 1));
    const e = add(s, [Math.cos(base + bend * a) * l1, Math.sin(base + bend * a) * l1]);
    return [e, add(s, d)];
  }

  // ---------------------------------------------------------------- palette
  // Names follow the team palette; STITCH.C wins when it defines the name.
  const FALLBACK = {
    linen: '#efe6d2', cream: '#f6efdf', white: '#fbf7ee', black: '#1d1a17', charcoal: '#34302b',
    brick: '#b8402f', red: '#c8442f', rose: '#e58f8c', pink: '#f0a8a2', mustard: '#e2ad2b', yellow: '#f0c63e',
    leaf: '#5e9a4f', green: '#5e9a4f', sky: '#86b4d6', brown: '#6b4128', ginger: '#c4692c',
    grey: '#b9b3a8', silver: '#dcd8cf', wine: '#8e2f3c', tan: '#c99367',
    skin1: '#f1d6c1', skin2: '#e6b896', skin3: '#d39c6e', skin4: '#b07a50', skin5: '#84512f', skin6: '#5b331e'
  };
  function col(name) {
    if (!name) return FALLBACK.black;
    if (name[0] === '#') return name;
    const C = root.STITCH && root.STITCH.C;
    if (C && typeof C[name] === 'string') return C[name];
    return FALLBACK[name] || name;
  }
  function shade(hex, k) { // k<0 darker, k>0 lighter
    const h = col(hex).replace('#', '');
    const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16);
    let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    const t = k < 0 ? 0 : 255, f = Math.abs(k);
    r = Math.round(r + (t - r) * f); g = Math.round(g + (t - g) * f); b = Math.round(b + (t - b) * f);
    return '#' + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
  }
  function luma(hex) {
    const n = parseInt(col(hex).replace('#', ''), 16);
    return (0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;
  }

  // ---------------------------------------------------------------- the cast
  // Proportions in px at scale 1. torso = hip joint to shoulder line.
  const CAST = {
    mira: {
      name: 'Mira', role: 'the lead, young adult', skin: 'skin4', skinName: 'warm medium brown',
      head: [56, 66], neck: 9, shW: 82, waistW: 68, hipW: 72, torso: 104,
      thigh: 76, shin: 72, ankle: 10, upper: 56, fore: 52, armW: 22, legW: [34, 33, 38], hand: 19, foot: 36,
      face: 'oval', hair: { style: 'bob', colour: 'black' }, brow: 'black', mouth: true, cheeks: false,
      top: { kind: 'jumper', mat: { type: 'stripes', colours: ['rose', 'brick'], band: 7, angle: 'h' } },
      sleeve: { type: 'stripes', colours: ['rose', 'brick'], band: 7, angle: 'across' },
      legs: { kind: 'trousers', mat: { type: 'satin', colour: 'mustard', angle: 'along' }, cap: 'flat', flare: true },
      shoes: 'black'
    },
    elsa: {
      name: 'Elsa', role: 'older woman', skin: 'skin1', skinName: 'pale pink',
      head: [56, 62], neck: 6, shW: 84, waistW: 86, hipW: 90, torso: 98,
      thigh: 64, shin: 60, ankle: 9, upper: 52, fore: 48, armW: 24, legW: [20, 17, 15], hand: 18, foot: 32,
      face: 'round', hair: { style: 'curlsWhite', colour: 'white' }, brow: 'grey', mouth: true, cheeks: true, glasses: true,
      top: { kind: 'cardigan', mat: { type: 'satin', colour: 'rose', angle: 'v' }, blouse: 'cream', buttons: 'brick', hemBelow: 0.16 },
      sleeve: { type: 'satin', colour: 'rose', angle: 'along' },
      legs: { kind: 'skirt', skin: true, skirt: { colour: 'brick', hem: 'mustard', length: 0.62, flare: 12 } },
      shoes: 'black'
    },
    joe: {
      name: 'Joe', role: 'older man', skin: 'skin6', skinName: 'deep brown',
      head: [52, 66], neck: 9, shW: 76, waistW: 62, hipW: 62, torso: 112, stoop: 0.07,
      thigh: 84, shin: 80, ankle: 10, upper: 62, fore: 58, armW: 20, legW: [24, 21, 19], hand: 18, foot: 38,
      face: 'long', hair: { style: 'bald', colour: 'white' }, brow: 'white', mouth: false, moustache: 'white', ear: true,
      top: { kind: 'vest', mat: { type: 'satin', colour: 'brick', angle: 'v' }, shirt: 'cream', buttons: 'cream' },
      sleeve: { type: 'satin', colour: 'cream', angle: 'along' },
      legs: { kind: 'trousers', mat: { type: 'stripes', colours: ['charcoal', 'charcoal', 'charcoal', 'cream'], band: 3.2, angle: 'along' }, cap: 'flat' },
      shoes: 'brown'
    },
    pip: {
      name: 'Pip', role: 'child', skin: 'skin3', skinName: 'light tan',
      head: [56, 58], neck: 4, shW: 56, waistW: 54, hipW: 52, torso: 58, child: true,
      thigh: 40, shin: 36, ankle: 8, upper: 34, fore: 29, armW: 17, legW: [16, 14, 13], hand: 14, foot: 27,
      face: 'round', hair: { style: 'bowl', colour: 'black' }, brow: 'black', mouth: true, cheeks: true,
      top: { kind: 'raincoat', mat: { type: 'satin', colour: 'mustard', angle: 'v' }, buttons: 'black', length: 0.78 },
      sleeve: { type: 'satin', colour: 'mustard', angle: 'along' },
      legs: { kind: 'skirt', skin: true, boots: 'brick' },
      shoes: 'brick'
    },
    teo: {
      name: 'Teo', role: 'the friend', skin: 'skin5', skinName: 'brown',
      head: [56, 68], neck: 10, shW: 92, waistW: 74, hipW: 72, torso: 112,
      thigh: 84, shin: 78, ankle: 10, upper: 62, fore: 58, armW: 24, legW: [29, 25, 22], hand: 20, foot: 40,
      face: 'oval', hair: { style: 'curls', colour: 'black' }, brow: 'black', mouth: true, ear: true,
      top: { kind: 'jacket', mat: { type: 'satin', colour: 'leaf', angle: 'v' }, collar: 'cream' },
      sleeve: { type: 'satin', colour: 'leaf', angle: 'along' },
      legs: { kind: 'trousers', mat: { type: 'stripes', colours: ['sky', 'cream'], band: 6, angle: 'along' }, cap: 'flat' },
      shoes: 'black'
    },
    bram: {
      name: 'Bram', role: 'the neighbour', skin: 'skin2', skinName: 'light peach',
      head: [60, 66], neck: 6, shW: 96, waistW: 106, hipW: 92, torso: 106, belly: true,
      thigh: 72, shin: 66, ankle: 10, upper: 58, fore: 52, armW: 26, legW: [34, 29, 26], hand: 20, foot: 40,
      face: 'oval', hair: { style: 'beanie', colour: 'ginger' }, brow: 'ginger', mouth: true, cheeks: true, beard: 'ginger',
      top: { kind: 'dungarees', mat: { type: 'stripes', colours: ['brick', 'cream'], band: 5, angle: 'v' }, bib: 'leaf', buttons: 'mustard' },
      sleeve: { type: 'stripes', colours: ['brick', 'cream'], band: 5, angle: 'along' },
      legs: { kind: 'trousers', mat: { type: 'satin', colour: 'leaf', angle: 'along' }, cap: 'flat' },
      shoes: 'black'
    }
  };
  const ALIAS = {
    lead: 'mira', gran: 'elsa', older_woman: 'elsa', grandma: 'elsa', grandad: 'joe', older_man: 'joe', grandpa: 'joe',
    child: 'pip', kid: 'pip', friend: 'teo', neighbour: 'bram', neighbor: 'bram'
  };
  const IDS = ['mira', 'elsa', 'joe', 'pip', 'teo', 'bram'];
  function resolve(who) { const id = ALIAS[who] || who; if (!CAST[id]) throw new Error('SPEOPLE: unknown character ' + who); return id; }

  // ---------------------------------------------------------------- poses
  // legs: [thigh, shin], arms: [upper, fore] — angles from straight down,
  // + toward facing. f = facing-side limb, b = the other one.
  const POSES = ['stand', 'walk', 'run', 'sit', 'kneel', 'wave', 'point', 'hug', 'hold', 'look_up'];
  const EXPRS = ['neutral', 'happy', 'sad', 'surprised', 'worried', 'asleep'];
  const DRAWINGS = { walk: 4, run: 4, wave: 2 };
  const RATE = { walk: 1, run: 1.5, wave: 2 };

  function poseSpec(pose, k, P, o) {
    const hang = { f: [0.13, 0.07], b: [-0.13, -0.07] };
    const standLegs = { f: [0.035, 0.02], b: [-0.035, -0.02] };
    switch (pose) {
      case 'walk': {
        const W = [
          { legs: { f: [0.34, 0.30], b: [-0.32, -0.40] }, arms: { f: [-0.34, -0.2], b: [0.34, 0.6] }, lean: 0.03 },
          { legs: { f: [0.02, 0.0], b: [0.32, -0.42] }, arms: { f: [-0.06, 0.02], b: [0.08, 0.2] }, lean: 0.02 },
          { legs: { f: [-0.32, -0.40], b: [0.34, 0.30] }, arms: { f: [0.34, 0.62], b: [-0.34, -0.2] }, lean: 0.03 },
          { legs: { f: [0.32, -0.42], b: [0.02, 0.0] }, arms: { f: [0.08, 0.22], b: [-0.06, 0.02] }, lean: 0.02 }
        ][k];
        return Object.assign({ spread: 0.3 }, W);
      }
      case 'run': {
        const R = [
          { legs: { f: [0.85, 0.32], b: [-0.42, -1.35] }, arms: { f: [-0.65, 0.55], b: [0.75, 1.95] }, lean: 0.2, lift: 0.05 },
          { legs: { f: [0.08, -0.08], b: [0.55, -0.85] }, arms: { f: [-0.1, 1.2], b: [0.2, 1.4] }, lean: 0.18 },
          { legs: { f: [-0.42, -1.35], b: [0.85, 0.32] }, arms: { f: [0.75, 1.95], b: [-0.65, 0.55] }, lean: 0.2, lift: 0.05 },
          { legs: { f: [0.55, -0.85], b: [0.08, -0.08] }, arms: { f: [0.2, 1.4], b: [-0.1, 1.2] }, lean: 0.18 }
        ][k];
        return Object.assign({ spread: 0.25, fists: true }, R);
      }
      case 'sit':
        if (o.seat === 'ground') {
          return { legs: { f: [2.05, 1.05], b: [1.58, 1.62] }, arms: { f: [1.0, 1.75], b: [-0.42, -0.3] }, armBFront: false, lean: -0.06, spread: 0.45, headLean: -0.02 };
        }
        return { legs: { f: [1.5, 0.06], b: [1.45, 0.0] }, arms: { f: [0.32, 1.35], b: [0.22, 1.25] }, lean: -0.03, spread: 0.65, seat: true };
      case 'kneel':
        return { legs: { f: [1.4, 0.04], b: [0.08, -1.5] }, arms: { f: [0.5, 1.25], b: [-0.12, -0.05] }, lean: 0.06, spread: 0.4 };
      case 'wave':
        return { legs: standLegs, arms: { f: [2.3, k ? 3.25 : 2.75], b: hang.b }, handF: 'open', head: 0.05 };
      case 'point':
        return { legs: { f: [0.06, 0.03], b: [-0.05, -0.03] }, arms: { f: [1.5, 1.58], b: hang.b }, handF: 'point', lean: 0.03 };
      case 'hug':
        return { legs: standLegs, arms: { f: [1.05, 1.62], b: [0.95, 1.55] }, armBFront: true, lean: 0.03, handF: 'open', handB: 'open' };
      case 'hold': {
        const h = o.holding || 'cup';
        if (h === 'basket') return { legs: standLegs, arms: { f: [0.06, 0.02], b: hang.b }, handF: 'fist' };
        if (h === 'letter') return { legs: standLegs, arms: { f: [0.32, 2.15], b: { target: 'letter' } }, armBFront: true, handF: 'fist', handB: 'fist', head: -0.08 };
        return { legs: standLegs, arms: { f: [0.22, 2.0], b: hang.b }, handF: 'fist', head: -0.04 };
      }
      case 'look_up':
        return { legs: standLegs, arms: { f: [0.3, 0.55], b: hang.b }, head: 0.5, lean: -0.05, look: 'up' };
      case 'stand':
      default:
        return { legs: standLegs, arms: { f: hang.f, b: hang.b } };
    }
  }

  // ---------------------------------------------------------------- shapes
  const FACES = {
    oval: [[0, -1], [0.62, -0.88], [0.94, -0.4], [0.97, 0.12], [0.84, 0.58], [0.46, 0.94], [0.04, 1.0], [-0.5, 0.86], [-0.88, 0.42], [-0.99, -0.12], [-0.76, -0.74]],
    round: [[0, -1], [0.7, -0.78], [1.0, -0.12], [0.92, 0.5], [0.52, 0.92], [0.02, 1.0], [-0.52, 0.9], [-0.92, 0.46], [-1.0, -0.14], [-0.72, -0.76]],
    long: [[0, -1], [0.6, -0.9], [0.92, -0.42], [0.95, 0.1], [0.8, 0.6], [0.42, 0.96], [0.02, 1.0], [-0.46, 0.88], [-0.86, 0.45], [-0.98, -0.12], [-0.74, -0.76]]
  };
  const FEATURES = {
    adult: { ey: 0.04, eb: -0.18, ef: 0.42, er: 0.12, by: -0.18, nose: [0.6, 0.3], my: 0.6, mx: 0.34, cheek: 0.42 },
    child: { ey: 0.16, eb: -0.22, ef: 0.42, er: 0.13, by: -0.06, nose: [0.58, 0.4], my: 0.66, mx: 0.3, cheek: 0.54 }
  };

  // hair shapes, head-normalised (x in half-widths, y in half-heights; +x = facing)
  function hairShapes(style, rng) {
    const H = { back: [], front: [], knots: [], extra: [] };
    if (style === 'bob') {
      const back = [];
      for (let i = 0; i < 26; i++) {
        const a = (i / 26) * 2 * PI;
        let x = -0.1 + Math.cos(a) * 1.2, y = -0.08 + Math.sin(a) * 1.12;
        if (y > 0.86) y = 0.86 + (y - 0.86) * 0.15;
        back.push([x, y]);
      }
      H.back.push({ poly: back, angle: 'v', field: [0.2, -1.3] });
      H.front.push({
        poly: [[-1.02, -0.45], [-0.84, -0.9], [-0.25, -1.14], [0.45, -1.06], [0.9, -0.74], [1.04, -0.36], [0.92, -0.3], [0.6, -0.3],
          [0.25, -0.33], [-0.1, -0.3], [-0.42, -0.31], [-0.55, -0.2], [-0.6, 0.15], [-0.7, 0.55], [-0.86, 0.86], [-1.12, 0.84], [-1.16, 0.3]],
        angle: 'v', smoothSeg: 3, field: [0.2, -1.3]
      });
    } else if (style === 'curls') {
      const pts = [];
      for (let i = 0; i < 13; i++) {
        const a = PI * 0.92 + (i / 12) * PI * 1.22;
        const r = 1 + 0.06 * Math.sin(i * 2.7);
        pts.push([0.0 + Math.cos(a) * 1.18 * r, -0.62 + Math.sin(a) * 0.72 * r]);
      }
      pts.push([0.98, -0.38], [0.72, -0.42], [0.2, -0.5], [-0.35, -0.42], [-0.7, -0.2], [-0.78, 0.2], [-0.98, 0.18], [-1.14, -0.2]);
      H.front.push({ poly: pts, angle: 'v', knots: true, smoothSeg: 3 });
    } else if (style === 'curlsWhite') {
      const pts = [];
      for (let i = 0; i < 12; i++) {
        const a = PI * 0.85 + (i / 11) * PI * 1.25;
        pts.push([-0.05 + Math.cos(a) * 1.16, -0.48 + Math.sin(a) * 0.74]);
      }
      pts.push([0.9, -0.42], [0.55, -0.55], [0.0, -0.58], [-0.5, -0.4], [-0.72, -0.05], [-0.8, 0.3], [-1.02, 0.36], [-1.16, 0.0]);
      H.front.push({ poly: pts, angle: 'v', knots: true, smoothSeg: 3 });
    } else if (style === 'bowl') {
      H.front.push({
        poly: [[-1.1, 0.38], [-1.16, -0.25], [-0.86, -0.92], [-0.1, -1.14], [0.7, -0.98], [1.06, -0.5], [1.08, -0.22], [0.8, -0.2],
          [0.4, -0.21], [0.0, -0.2], [-0.4, -0.2], [-0.56, -0.1], [-0.62, 0.2], [-0.8, 0.4]],
        angle: 'v', smoothSeg: 3, field: [0.0, -1.35]
      });
    } else if (style === 'bald') {
      H.front.push({ poly: [[-0.5, -0.5], [-0.9, -0.4], [-1.06, 0.0], [-0.98, 0.42], [-0.76, 0.5], [-0.72, 0.1], [-0.58, -0.25]], angle: 0.4, smoothSeg: 3 });
      H.front.push({ poly: [[0.72, -0.48], [0.94, -0.32], [0.96, -0.08], [0.82, -0.12], [0.74, -0.3]], angle: 1.2, smoothSeg: 3 });
    } else if (style === 'beanie') {
      H.front.push({ poly: [[-0.62, -0.3], [-0.98, -0.3], [-1.06, 0.05], [-0.98, 0.38], [-0.74, 0.34], [-0.62, 0.0]], angle: 'v', smoothSeg: 3, hairColour: true });
      // the hat: dome + folded band
      H.hat = {
        dome: [[-1.02, -0.4], [-0.98, -0.95], [-0.5, -1.36], [0.12, -1.46], [0.72, -1.26], [1.02, -0.8], [1.04, -0.4]],
        band: [[-1.05, -0.62], [1.05, -0.6], [1.06, -0.2], [-1.05, -0.22]],
        pom: [0.1, -1.5]
      };
    }
    return H;
  }

  // ---------------------------------------------------------------- build
  function drawingIndex(pose, o) {
    const n = DRAWINGS[pose] || 1;
    if (n === 1) return 0;
    const ph = (o.phase != null) ? o.phase : (o.t || 0) * (RATE[pose] || 1);
    return ((Math.floor(ph * n) % n) + n) % n;
  }

  // Build all parts of a figure in the figure frame. Returns {ops, J}.
  function construct(id, o) {
    const P = CAST[id];
    const pose = o.pose || 'stand';
    const k = drawingIndex(pose, o);
    const sp = Object.assign({}, poseSpec(pose, k, P, o));
    if (o._legs) { sp.legs = o._legs; sp.spread = o._spread != null ? o._spread : sp.spread; }
    // sitting on a given seat surface (canvas y): hips on the seat, shins reach for the floor
    if (pose === 'sit' && o.seat !== 'ground' && o.seatY != null) {
      const sH = ((o.y != null ? o.y : 900) - o.seatY) / (o.scale || 1);
      const hg = P.ankle + 5;
      const space = sH + P.legW[0] * 0.5 - P.thigh * Math.cos(sp.legs.f[0]);
      const a2 = space < P.shin + hg ? Math.acos(clamp((space - hg) / P.shin, 0.05, 1)) : 0.04;
      sp.legs = { f: [sp.legs.f[0], a2 + 0.04], b: [sp.legs.b[0], a2] };
      sp.hipY = -(sH + P.legW[0] * 0.5);
    }
    const expr = o.expr || (pose === 'hug' ? 'happy' : 'neutral');
    const rng = mulberry32(hashStr(id + ':shape'));

    const ops = { behind: [], legs: [], body: [], head: [], front: [], over: [] };
    const OUT = { type: 'back', colour: 'black' };
    // garments get a darker thread of their own colour, skin and shoes get black
    const OUTG = (c) => { const m = typeof c === 'string' ? c : (c.colour || (c.colours && c.colours[0])); return { type: 'back', colour: shade(col(m), luma(col(m)) > 0.75 ? -0.62 : -0.72), w: 2.0 }; };
    // open: index where an open outline starts (skips a capsule's start cap so chained limbs show no joint line)
    const fill = (L, poly, mat, outline, pid, open) => ops[L].push({ k: 'fill', poly, mat, outline: outline === undefined ? OUT : outline, id: pid, open: open ? poly.cap0n - 1 : null });
    const line = (L, pts, st, pid) => ops[L].push({ k: 'line', pts, st, id: pid });
    const knot = (L, p, r, colour, pid) => ops[L].push({ k: 'knot', p, r, colour, id: pid });

    // ----- skeleton (hip frame: hip centre at 0,0)
    const lean = (sp.lean || 0) + (P.stoop || 0) * (pose === 'run' ? 0.3 : 1);
    const up = [Math.sin(lean), -Math.cos(lean)], rt = [Math.cos(lean), Math.sin(lean)];
    const T = P.torso;
    const TB = (a, b) => [rt[0] * a + up[0] * b, rt[1] * a + up[1] * b];
    const spread = sp.spread != null ? sp.spread : 1;
    const legs = {};
    for (const side of ['b', 'f']) {
      const sx = (side === 'f' ? 1 : -1) * P.hipW * 0.24 * spread;
      const hj = TB(sx, -2);
      const [a1, a2] = sp.legs[side];
      const knee = add(hj, mul(dirA(a1), P.thigh));
      const ankle = add(knee, mul(dirA(a2), P.shin));
      legs[side] = { hj, knee, ankle, a1, a2 };
    }
    // shoes
    const shoePoly = (L) => {
      const d = dirA(L.a2), f = [Math.cos(L.a2), -Math.sin(L.a2)];
      const Lf = P.foot * 1.08, hg = P.ankle + 5;
      const S = [[-0.26, -0.3], [0.28, -0.3], [0.52, 0.12], [0.78, 0.36], [0.9, 0.7], [0.82, 1.0], [-0.22, 1.0], [-0.3, 0.72], [-0.3, 0.05]];
      return smooth(S.map(([x, y]) => add(L.ankle, add(mul(f, x * Lf), mul(d, y * hg)))), true, 3);
    };
    for (const s of ['b', 'f']) legs[s].shoe = shoePoly(legs[s]);
    // ground: lowest point of legs, knees, shoes, seat
    let maxY = -1e9;
    for (const s of ['b', 'f']) {
      const L = legs[s];
      for (const p of L.shoe) maxY = Math.max(maxY, p[1]);
      maxY = Math.max(maxY, L.knee[1] + P.legW[1] * 0.5, L.hj[1] + P.legW[0] * 0.5);
    }
    const lift = (sp.lift || 0) * P.thigh * 2;
    const dy = sp.hipY != null ? sp.hipY : -maxY - lift;
    const sh = (p) => [p[0], p[1] + dy];
    const hip = sh([0, 0]);
    for (const s of ['b', 'f']) {
      const L = legs[s];
      L.hj = sh(L.hj); L.knee = sh(L.knee); L.ankle = sh(L.ankle); L.shoe = L.shoe.map(sh);
    }
    const TP = (a, b) => add(hip, TB(a, b)); // torso frame (a across, b up from hip) -> figure frame

    // shoulders, neck, head
    const shC = TP(0, T);
    const shoulder = { f: TP(P.shW / 2 - P.armW * 0.62, T - P.armW * 0.45), b: TP(-(P.shW / 2 - P.armW * 0.62), T - P.armW * 0.45) };
    const neckBase = TP(0, T - 4);
    const neckTop = TP(0, T + P.neck);
    let tilt = sp.head || 0;
    if (expr === 'sad') tilt -= 0.12;
    if (expr === 'asleep') tilt -= 0.16;
    if (expr === 'happy' && pose !== 'look_up') tilt += 0.04;
    const headLean = (sp.headLean != null ? sp.headLean : lean * 0.6) + (P.stoop ? P.stoop * 0.6 : 0);
    const headRot = headLean - tilt + (o._headRot || 0);
    const hw = P.head[0], hh = P.head[1];
    const headC = add(neckTop, rot([0, -0.4 * hh], headRot));
    const HP = (nx, ny) => add(headC, rot([nx * hw / 2, ny * hh / 2], headRot));

    // arms
    const arms = {};
    const armSpec = sp.arms;
    function solveArm(side, spec) {
      const s = shoulder[side];
      if (Array.isArray(spec)) {
        const el = add(s, mul(dirA(spec[0]), P.upper));
        const wr = add(el, mul(dirA(spec[1]), P.fore));
        return { s, el, wr };
      }
      return null;
    }
    arms.f = solveArm('f', (o._armF) || armSpec.f);
    if (o._targetF) { const [el, wr] = ik(shoulder.f, o._targetF, P.upper, P.fore, o._bendF || 1); arms.f = { s: shoulder.f, el, wr }; }
    const bs = (o._armB) || armSpec.b;
    if (bs && bs.target === 'letter') {
      const t = add(arms.f.wr, [-P.hand * 2.3, P.hand * 0.3]);
      const [el, wr] = ik(shoulder.b, t, P.upper, P.fore, -1);
      arms.b = { s: shoulder.b, el, wr };
    } else arms.b = solveArm('b', bs);
    if (o._targetB) { const [el, wr] = ik(shoulder.b, o._targetB, P.upper, P.fore, o._bendB || -1); arms.b = { s: shoulder.b, el, wr }; }

    // ----- materials
    const skin = P.skin;
    const skinMat = (angle) => ({ type: 'satin', colour: skin, angle: angle == null ? 'along' : angle, sheen: 0.6 });
    const trouser = P.legs.kind === 'trousers';

    // pelvis piece for trousers (under the thighs)
    if (trouser) {
      const pel = smooth([TP(-P.hipW / 2, 10), TP(P.hipW / 2, 10), TP(P.hipW / 2 + 1, -6), TP(P.hipW * 0.25, -14), TP(0, -12), TP(-P.hipW * 0.25, -14), TP(-P.hipW / 2 - 1, -6)], true, 3);
      fill('legs', pel, Object.assign({}, P.legs.mat, { angle: 'v' }), OUTG(P.legs.mat), 'pelvis');
    }
    // ----- legs (back leg first, then front)
    const legOrder = ['b', 'f'];
    for (const s of legOrder) {
      const L = legs[s];
      const W = P.legW;
      if (trouser) {
        fill('legs', L.shoe, { type: 'satin', colour: P.shoes, angle: Math.atan2(-Math.sin(L.a2), Math.cos(L.a2)) }, OUT, 'shoe' + s);
        const mat = P.legs.mat;
        const r0 = W[0] / 2, r1 = W[1] / 2, r2 = W[2] / 2;
        const ank = P.legs.flare ? add(L.ankle, mul(dirA(L.a2), 2)) : L.ankle;
        if (bendOf(L.hj, L.knee, ank) < 0.5) fill('legs', limbPoly(L.hj, L.knee, ank, r0, r1, r2, 'round', 'flat'), mat, OUTG(mat), 'leg' + s);
        else {
          fill('legs', capsule(L.hj, L.knee, r0, r1, 'round', 'round'), mat, OUTG(mat), 'thigh' + s);
          fill('legs', capsule(L.knee, ank, r1, r2, 'round', 'flat'), mat, OUTG(mat), 'shin' + s, true);
        }
      } else {
        // bare legs / tights in skin thread
        const r0 = W[0] / 2, r1 = W[1] / 2, r2 = W[2] / 2;
        if (bendOf(L.hj, L.knee, L.ankle) < 0.5) fill('legs', limbPoly(L.hj, L.knee, L.ankle, r0, r1, r2), skinMat('along'), OUT, 'leg' + s);
        else {
          fill('legs', capsule(L.hj, L.knee, r0, r1), skinMat('along'), OUT, 'thigh' + s);
          fill('legs', capsule(L.knee, L.ankle, r1, r2, 'round', 'round'), skinMat('along'), OUT, 'shin' + s, true);
        }
        if (P.legs.boots) {
          const top = lerp(L.knee, L.ankle, 0.3);
          fill('legs', capsule(top, add(L.ankle, mul(dirA(L.a2), 2)), r1 + 1.6, r2 + 1.8, 'flat', 'round'), { type: 'satin', colour: P.legs.boots, angle: 'along' }, OUTG(P.legs.boots), 'boot' + s);
        }
        fill('legs', L.shoe, { type: 'satin', colour: P.shoes, angle: Math.atan2(-Math.sin(L.a2), Math.cos(L.a2)) }, OUT, 'shoe' + s);
      }
    }
    // skirts and coats (hull over the thighs)
    const hemPoints = (frac, flare) => {
      const pts = [];
      for (const s of ['b', 'f']) {
        const L = legs[s];
        const total = P.thigh + P.shin;
        const d = frac * total;
        let p, dir;
        if (d <= P.thigh) { p = lerp(L.hj, L.knee, d / P.thigh); dir = norm(sub(L.knee, L.hj)); } else { p = lerp(L.knee, L.ankle, Math.min(1, (d - P.thigh) / P.shin)); dir = norm(sub(L.ankle, L.knee)); }
        const n = [-dir[1], dir[0]];
        pts.push(add(p, mul(n, flare)), add(p, mul(n, -flare)));
        // knee bumps keep the cloth over the knee when legs fold
        if (d > P.thigh) { const kn = [-norm(sub(L.knee, L.hj))[1], norm(sub(L.knee, L.hj))[0]]; pts.push(add(L.knee, mul(kn, flare * 0.8)), add(L.knee, mul(kn, -flare * 0.8))); }
      }
      return pts;
    };
    if (P.legs.kind === 'skirt' && P.legs.skirt) {
      const S = P.legs.skirt;
      const waist = [TP(-P.waistW / 2 - 2, 26), TP(P.waistW / 2 + 2, 26), TP(-P.hipW / 2 - 3, 2), TP(P.hipW / 2 + 3, 2)];
      const outer = hull(waist.concat(hemPoints(S.length, S.flare)));
      if (S.hem) {
        fill('legs', smooth(outer, true, 2), { type: 'satin', colour: S.hem, angle: 'v' }, OUTG(S.colour), 'skirtHem');
        const inner = hull(waist.concat(hemPoints(S.length - 0.065, S.flare - 0.5)));
        fill('legs', smooth(inner, true, 2), { type: 'satin', colour: S.colour, angle: 'v' }, null, 'skirt');
      } else fill('legs', smooth(outer, true, 2), { type: 'satin', colour: S.colour, angle: 'v' }, OUTG(S.colour), 'skirt');
    }

    // ----- torso
    const top = P.top;
    const sw = P.shW / 2, ww = P.waistW / 2, hw2 = P.hipW / 2;
    const nk = hw * 0.2;
    const torsoKeys = (hemB) => {
      const belly = P.belly ? 6 : 0;
      return [
        [-hw2 - 1, hemB], [-ww - belly, T * 0.42], [-sw + 1, T * 0.8], [-sw + 5, T - 1], [-nk - 4, T + 1], [-nk, T - 3], [0, T - 6],
        [nk, T - 3], [nk + 4, T + 1], [sw - 5, T - 1], [sw - 1, T * 0.8], [ww + belly, T * 0.42], [hw2 + 1, hemB], [0, hemB - 3]
      ];
    };
    // neck
    fill('body', capsule(neckBase, add(neckTop, rot([0, -0.1 * hh], headRot)), hw * 0.17, hw * 0.16, 'flat', 'round'), skinMat('v'), OUT, 'neck');

    const vAngle = 'v';
    if (top.kind === 'raincoat') {
      // coat: hull of shoulders, waist and hem points
      const hemFrac = top.length || 0.75;
      const keys = [TP(-sw + 2, T - 2), TP(sw - 2, T - 2), TP(-sw, T * 0.75), TP(sw, T * 0.75), TP(-nk - 3, T + 1), TP(nk + 3, T + 1), TP(-hw2 - 4, 0), TP(hw2 + 4, 0)];
      const coat = hull(keys.concat(hemPoints(hemFrac * 0.62, 12)));
      fill('body', smooth(coat, true, 2), top.mat, OUTG(top.mat), 'coat');
      // placket, collar, buttons, pockets
      line('body', [TP(1, T - 4), TP(1, 2), add(TP(0, 0), [0, P.thigh * hemFrac * 0.5])], { type: 'back', colour: shade(top.mat.colour === 'mustard' ? '#e2ad2b' : top.mat.colour, -0.35) }, 'placket');
      fill('body', [TP(-nk - 4, T + 1), TP(-1, T - 9), TP(-nk - 8, T - 12)], { type: 'satin', colour: 'cream', angle: 0.3 }, OUTG('cream'), 'collarB');
      fill('body', [TP(nk + 4, T + 1), TP(1, T - 9), TP(nk + 8, T - 12)], { type: 'satin', colour: 'cream', angle: -0.3 }, OUTG('cream'), 'collarF');
      knot('body', TP(5, T * 0.62), 2.4, top.buttons, 'btn1');
      knot('body', TP(5, T * 0.32), 2.4, top.buttons, 'btn2');
      knot('body', TP(5, T * 0.02), 2.4, top.buttons, 'btn3');
    } else {
      const hemB = top.kind === 'cardigan' ? -T * (top.hemBelow || 0.14) : (top.kind === 'jacket' ? -T * 0.1 : -2);
      const torso = smooth(torsoKeys(hemB).map(([a, b]) => TP(a, b)), true, 4);
      if (top.kind === 'vest') {
        fill('body', torso, { type: 'satin', colour: top.shirt, angle: vAngle }, OUTG(top.shirt), 'shirt');
        const vest = smooth([[-hw2 - 1, hemB - 4], [-ww, T * 0.42], [-sw + 6, T * 0.8], [-sw + 10, T - 3], [-nk - 3, T - 2], [-3, T * 0.5], [3, T * 0.5], [nk + 3, T - 2], [sw - 10, T - 3], [sw - 6, T * 0.8], [ww, T * 0.42], [hw2 + 1, hemB - 4], [hw2 * 0.4, hemB - 12], [0, hemB - 6], [-hw2 * 0.4, hemB - 12]].map(([a, b]) => TP(a, b)), true, 3);
        fill('body', vest, top.mat, OUTG(top.mat), 'vest');
        fill('body', [TP(-nk - 3, T + 2), TP(0, T - 10), TP(-nk - 9, T - 11)], { type: 'satin', colour: top.shirt, angle: 0.4 }, OUTG(top.shirt), 'collarB');
        fill('body', [TP(nk + 3, T + 2), TP(0, T - 10), TP(nk + 9, T - 11)], { type: 'satin', colour: top.shirt, angle: -0.4 }, OUTG(top.shirt), 'collarF');
        for (let i = 0; i < 3; i++) knot('body', TP(0, T * 0.36 - i * T * 0.13), 2.1, top.buttons, 'vb' + i);
      } else if (top.kind === 'cardigan') {
        fill('body', torso, top.mat, OUTG(top.mat), 'cardigan');
        const v = [TP(-nk - 4, T + 1), TP(nk + 4, T + 1), TP(2, T * 0.42), TP(-2, T * 0.42)];
        fill('body', v, { type: 'satin', colour: top.blouse, angle: 'v' }, OUTG(top.blouse), 'blouse');
        // scalloped blouse collar
        const sc = [];
        for (let i = 0; i <= 8; i++) { const a = -nk - 5 + (i / 8) * (2 * nk + 10); sc.push(TP(a, T + 1 - (i % 2 ? 4 : 0) - 2 * Math.sin((i / 8) * PI))); }
        line('body', sc, { type: 'stem', colour: top.buttons }, 'collar');
        line('body', [TP(2, T * 0.42), TP(2, hemB)], OUTG(top.mat), 'opening');
        for (let i = 0; i < 4; i++) knot('body', TP(5, T * 0.34 - i * T * 0.14), 2.2, top.buttons, 'cb' + i);
      } else if (top.kind === 'jacket') {
        fill('body', torso, top.mat, OUTG(top.mat), 'jacket');
        line('body', [TP(1, T - 6), TP(1, hemB + 2)], { type: 'back', colour: 'cream', w: 1.8 }, 'zip');
        fill('body', [TP(-nk - 6, T + 1), TP(-2, T - 12), TP(-nk - 12, T - 15)], { type: 'satin', colour: top.collar, angle: 0.4 }, OUTG(top.collar), 'collarB');
        fill('body', [TP(nk + 6, T + 1), TP(2, T - 12), TP(nk + 12, T - 15)], { type: 'satin', colour: top.collar, angle: -0.4 }, OUTG(top.collar), 'collarF');
        line('body', [TP(-ww + 7, T * 0.25), TP(-9, T * 0.25)], { type: 'running', colour: 'cream', w: 1.8 }, 'pocketB');
        line('body', [TP(9, T * 0.25), TP(ww - 7, T * 0.25)], { type: 'running', colour: 'cream', w: 1.8 }, 'pocketF');
        fill('body', capsule(TP(-hw2 - 1, hemB + 3), TP(hw2 + 1, hemB + 3), 4, 4, 'flat', 'flat'), { type: 'satin', colour: shade(col('leaf'), -0.25), angle: 'h' }, OUTG('leaf'), 'hemband');
      } else if (top.kind === 'dungarees') {
        fill('body', torso, top.mat, OUTG(top.mat), 'shirt');
        // bib + straps
        const bib = [TP(-ww * 0.62, T * 0.66), TP(ww * 0.62, T * 0.66), TP(ww * 0.72, -2), TP(-ww * 0.72, -2)];
        fill('body', smooth(bib, true, 2), { type: 'satin', colour: top.bib, angle: 'v' }, OUTG(top.bib), 'bib');
        fill('body', capsule(TP(-ww * 0.52, T * 0.64), TP(-sw + 12, T - 2), 3.6, 3.6, 'flat', 'flat'), { type: 'satin', colour: top.bib, angle: 'along' }, OUTG(top.bib), 'strapB');
        fill('body', capsule(TP(ww * 0.52, T * 0.64), TP(sw - 12, T - 2), 3.6, 3.6, 'flat', 'flat'), { type: 'satin', colour: top.bib, angle: 'along' }, OUTG(top.bib), 'strapF');
        knot('body', TP(-ww * 0.5, T * 0.6), 2.6, top.buttons, 'db1');
        knot('body', TP(ww * 0.5, T * 0.6), 2.6, top.buttons, 'db2');
        line('body', [TP(-ww * 0.32, T * 0.42), TP(ww * 0.32, T * 0.42), TP(ww * 0.32, T * 0.24), TP(-ww * 0.32, T * 0.24), TP(-ww * 0.32, T * 0.42)], { type: 'running', colour: 'mustard' }, 'bibpocket');
      } else {
        fill('body', torso, top.mat, OUTG(top.mat), 'jumper');
        fill('body', capsule(TP(-hw2, hemB + 3), TP(hw2, hemB + 3), 3.6, 3.6, 'flat', 'flat'), { type: 'satin', colour: 'brick', angle: 'v' }, OUTG('brick'), 'rib');
      }
    }

    // ----- arms & hands
    const handPolys = (A, kind) => {
      const d = norm(sub(A.wr, A.el));
      const n = [d[1], -d[0]];
      const hl = P.hand * 1.2, hwd = P.hand * 0.92;
      const base = add(A.wr, mul(d, -1.5));
      const ang = Math.atan2(d[1], d[0]);
      const polys = [];
      if (kind === 'point') {
        polys.push(capsule(add(base, mul(d, hl * 0.3)), add(base, mul(d, hl * 1.25)), hwd * 0.16, hwd * 0.14));
        polys.push(ellipse(add(base, mul(d, hl * 0.38)), hl * 0.42, hwd * 0.5, 16, ang));
      } else if (kind === 'fist') {
        polys.push(ellipse(add(base, mul(d, hl * 0.4)), hl * 0.42, hwd * 0.52, 16, ang));
      } else {
        const big = kind === 'open' ? 1.12 : 1;
        polys.push(ellipse(add(base, add(mul(d, hl * 0.32), mul(n, hwd * 0.42 * big))), hl * 0.3, hwd * 0.17, 12, ang - 0.7));
        polys.push(ellipse(add(base, mul(d, hl * 0.5 * big)), hl * 0.52 * big, hwd * 0.5 * big, 18, ang));
      }
      return { polys, tip: add(base, mul(d, hl * (kind === 'point' ? 1.3 : 1))), c: add(base, mul(d, hl * 0.45)), d, n };
    };
    const drawArm = (L, side, A) => {
      const r0 = P.armW / 2, r1 = P.armW * 0.46, r2 = P.armW * 0.42;
      const sl = P.sleeve;
      if (bendOf(A.s, A.el, A.wr) < 0.45) { fill(L, limbPoly(A.s, A.el, A.wr, r0, r1, r2, 'round', 'flat'), sl, OUTG(sl), 'arm' + side); return; }
      fill(L, capsule(A.s, A.el, r0, r1), sl, OUTG(sl), 'upper' + side);
      fill(L, capsule(A.el, A.wr, r1, r2, 'round', 'flat'), sl, OUTG(sl), 'fore' + side, true);
    };
    const drawHand = (L, side, A, kind) => {
      const H = handPolys(A, kind);
      H.polys.forEach((p, i) => fill(L, p, skinMat('along'), OUT, 'hand' + side + i));
      if (kind === 'open' || kind === 'mitt') {
        const nf = kind === 'open' ? [-1, 0, 1] : [-0.5, 0.5];
        nf.forEach((i, j) => {
          const b = add(H.c, add(mul(H.d, P.hand * (kind === 'open' ? 0.3 : 0.36)), mul(H.n, i * P.hand * 0.2)));
          line(L, [b, add(b, mul(H.d, P.hand * (kind === 'open' ? 0.36 : 0.26)))], { type: 'straight', colour: 'black', w: 1.7 }, 'finger' + side + j);
        });
      }
      return H;
    };
    const kindF = sp.handF || (sp.fists ? 'fist' : 'mitt');
    const kindB = sp.handB || (sp.fists ? 'fist' : 'mitt');
    // back arm
    let handB = null, handF = null;
    const bFront = o._armBFront != null ? o._armBFront : (sp.armBFront != null ? !!sp.armBFront : !(pose === 'walk' || pose === 'run'));
    if (!bFront) { drawArm('behind', 'b', arms.b); handB = drawHand('behind', 'b', arms.b, kindB); }

    // ----- head
    const FE = P.child ? FEATURES.child : FEATURES.adult;
    const HS = hairShapes(P.hair.style, rng);
    const hairCol = P.hair.colour;
    const hairMat = (a) => ({ type: 'satin', colour: hairCol, angle: a });
    const angleIn = (a) => a === 'v' ? PI / 2 + headRot : (a === 'h' ? headRot : a + headRot);
    const fieldOf = (h) => h.field ? { c: HP(h.field[0], h.field[1]), len: hw * 0.95 } : null;
    for (const h of HS.back) fill('head', smooth(h.poly.map(([x, y]) => HP(x, y)), true, h.smoothSeg || 4), Object.assign(hairMat(angleIn(h.angle)), { field: fieldOf(h) }), { type: 'back', colour: 'black' }, 'hairBack');
    const facePoly = smooth(FACES[P.face].map(([x, y]) => HP(x, y)), true, 5);
    fill('head', facePoly, { type: 'satin', colour: skin, angle: angleIn(0.12), sheen: 0.55, gap: 2.2 }, OUT, 'face');
    if (P.ear) {
      fill('head', ellipse(HP(-0.78, 0.06), hw * 0.09, hh * 0.1, 12, headRot), { type: 'satin', colour: skin, angle: angleIn(1.4) }, OUT, 'ear');
      line('head', [HP(-0.8, -0.02), HP(-0.74, 0.08), HP(-0.8, 0.14)], { type: 'straight', colour: shade(col(skin), -0.4) }, 'earIn');
    }
    // hair front / curls
    for (const h of HS.front) {
      const poly = smooth(h.poly.map(([x, y]) => HP(x, y)), true, h.smoothSeg || 4);
      const c = h.hairColour ? hairCol : hairCol;
      const isLight = luma(col(c)) > 0.7;
      fill('head', poly, { type: 'satin', colour: isLight ? shade(col(c), -0.08) : c, angle: angleIn(h.angle), field: fieldOf(h) }, isLight ? { type: 'back', colour: 'grey' } : { type: 'back', colour: 'black' }, 'hair');
      if (h.knots) {
        // French-knot curls scattered inside the mass
        const xs = h.poly.map(p => p[0]), ys = h.poly.map(p => p[1]);
        const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
        const inside = (x, y) => { let c2 = false; const q = h.poly; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { if (((q[i][1] > y) !== (q[j][1] > y)) && (x < (q[j][0] - q[i][0]) * (y - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0])) c2 = !c2; } return c2; };
        const r = mulberry32(hashStr(id + 'curls'));
        const step = 0.17;
        const knotsCol = isLight ? ['white', 'cream', 'silver', 'white'] : ['black', 'black', 'charcoal', 'black'];
        for (let y = y0 + 0.05; y < y1; y += step * 0.85) {
          for (let x = x0 + (Math.round((y - y0) / step) % 2 ? step / 2 : 0); x < x1; x += step) {
            const jx = x + (r() - 0.5) * 0.08, jy = y + (r() - 0.5) * 0.08;
            if (!inside(jx, jy)) continue;
            knot('head', HP(jx, jy), hw * (0.045 + r() * 0.02), knotsCol[Math.floor(r() * 4)], 'k' + Math.round(x * 100) + '_' + Math.round(y * 100));
          }
        }
      }
    }
    if (HS.hat) {
      const dome = smooth(HS.hat.dome.map(([x, y]) => HP(x, y)), true, 4);
      fill('head', dome, { type: 'stripes', colours: ['brick', 'brick', 'cream'], band: 3.4, angle: angleIn(0) }, OUTG('brick'), 'hat');
      fill('head', smooth(HS.hat.band.map(([x, y]) => HP(x, y)), true, 2), { type: 'satin', colour: 'brick', angle: angleIn(PI / 2) }, OUTG('brick'), 'hatband');
      for (let i = -4; i <= 4; i++) line('head', [HP(i * 0.24, -0.56), HP(i * 0.24, -0.26)], { type: 'straight', colour: shade(col('brick'), -0.4) }, 'rib' + i);
      const pc = HP(HS.hat.pom[0], HS.hat.pom[1]);
      const pr = mulberry32(hashStr(id + 'pom'));
      for (let i = 0; i < 11; i++) { const a = i * 2.4, rr = (i / 11) * hw * 0.16; knot('head', add(pc, [Math.cos(a) * rr, Math.sin(a) * rr]), hw * 0.06 + pr() * 1.2, i % 3 ? 'mustard' : 'yellow', 'pom' + i); }
    }
    if (P.beard) {
      const bd = [[-0.72, 0.1], [-0.66, 0.6], [-0.3, 1.0], [0.1, 1.16], [0.55, 1.08], [0.9, 0.7], [0.98, 0.36], [0.8, 0.4], [0.62, 0.42], [0.45, 0.5], [0.12, 0.46], [-0.2, 0.32], [-0.5, 0.12]];
      fill('head', smooth(bd.map(([x, y]) => HP(x, y)), true, 3), { type: 'satin', colour: P.beard, angle: angleIn(PI / 2) }, { type: 'back', colour: shade(col(P.beard), -0.45) }, 'beard');
    }
    if (P.moustache) {
      const m = [[0.18, 0.5], [0.42, 0.42], [0.66, 0.46], [0.8, 0.58], [0.74, 0.66], [0.5, 0.58], [0.28, 0.6], [0.12, 0.66], [0.06, 0.6]];
      fill('head', smooth(m.map(([x, y]) => HP(x, y)), true, 3), { type: 'satin', colour: P.moustache, angle: angleIn(0) }, { type: 'back', colour: 'grey' }, 'moustache');
    }

    // ----- face (expression)
    const dark = luma(col(skin)) < 0.42;
    const eyeCol = 'black';
    const lookUp = sp.look === 'up';
    const ey = FE.ey + (lookUp ? -0.05 : 0) + (expr === 'sad' ? 0.03 : 0);
    const by = FE.by + (lookUp ? -0.06 : 0);
    const eyes = [[FE.eb, ey], [FE.ef, ey]];
    const er = FE.er * (hw / 2);
    const st = (pts, colour, pid, type) => line('head', pts.map(([x, y]) => HP(x, y)), { type: type || 'straight', colour }, pid);
    const browCol = P.brow || 'black';
    const browSet = {
      neutral: [[-0.13, 0.0], [0.13, -0.02]], happy: [[-0.13, -0.02], [0, -0.07], [0.13, -0.03]], surprised: [[-0.14, -0.06], [0, -0.14], [0.14, -0.07]],
      asleep: [[-0.13, 0.05], [0.13, 0.05]]
    };
    eyes.forEach(([ex, eyy], i) => {
      const inner = i === 0 ? 1 : -1; // direction toward the other eye
      let bpts;
      if (expr === 'sad') bpts = [[-0.12 * inner, by + 0.04], [0.12 * inner, by - 0.05]];
      else if (expr === 'worried') bpts = [[-0.13 * inner, by + 0.0], [0.0, by - 0.06], [0.12 * inner, by - 0.12]];
      else bpts = (browSet[expr] || browSet.neutral).map(([bx, b]) => [bx, by + b]);
      st(bpts.map(([bx, b]) => [ex + bx, b]), browCol, 'brow' + i, 'back');
      if (expr === 'happy') st([[ex - 0.12, eyy + 0.04], [ex, eyy - 0.06], [ex + 0.12, eyy + 0.04]], eyeCol, 'eye' + i, 'back');
      else if (expr === 'asleep') st([[ex - 0.12, eyy - 0.01], [ex, eyy + 0.07], [ex + 0.12, eyy - 0.01]], eyeCol, 'eye' + i, 'back');
      else if (expr === 'surprised') {
        fill('head', ellipse(HP(ex, eyy), er * 1.55, er * 1.75, 14, headRot), { type: 'satin', colour: 'white', angle: angleIn(PI / 2) }, { type: 'back', colour: 'black' }, 'eyeW' + i);
        knot('head', HP(ex + 0.02, eyy), er * 0.85, eyeCol, 'eye' + i);
      } else {
        knot('head', HP(ex, eyy + (lookUp ? -0.03 : 0)), er, eyeCol, 'eye' + i);
        if (dark) knot('head', HP(ex + 0.04, eyy - 0.05 + (lookUp ? -0.03 : 0)), Math.max(0.9, er * 0.32), 'white', 'glint' + i);
      }
    });
    if (expr === 'sad') st([[FE.ef - 0.02, ey + 0.16], [FE.ef - 0.04, ey + 0.3]], 'sky', 'tear', 'straight');
    // nose: a tiny hook toward the facing side
    const [nx, ny] = FE.nose;
    st([[nx - 0.01, ny - 0.13], [nx - 0.03, ny + 0.04], [nx + 0.07, ny + 0.04]], dark ? 'black' : shade(col(skin), -0.62), 'nose', 'straight');
    // cheeks
    if (P.cheeks || expr === 'happy') {
      const cc = dark ? 'brick' : 'rose';
      fill('head', ellipse(HP(P.child ? -0.5 : -0.44, FE.cheek), er * 1.1, er * 0.9, 16, headRot), { type: 'satin', colour: cc, angle: angleIn(0.3), gap: 2.0, sheen: 0.7 }, null, 'cheekB');
      fill('head', ellipse(HP(0.72, FE.cheek), er * 0.95, er * 0.85, 16, headRot), { type: 'satin', colour: cc, angle: angleIn(0.3), gap: 2.0, sheen: 0.7 }, null, 'cheekF');
    }
    // mouth
    const mx = FE.mx, my = FE.my + (P.beard ? 0.02 : 0) + (P.moustache ? 0.1 : 0);
    const mouthCol = P.beard ? 'black' : (dark ? 'rose' : 'brick');
    if (expr === 'happy') st([[mx - 0.17, my - 0.03], [mx - 0.06, my + 0.05], [mx + 0.06, my + 0.05], [mx + 0.16, my - 0.04]], mouthCol, 'mouth', 'back');
    else if (expr === 'sad') st([[mx - 0.13, my + 0.05], [mx, my - 0.02], [mx + 0.13, my + 0.05]], mouthCol, 'mouth', 'back');
    else if (expr === 'surprised') fill('head', ellipse(HP(mx, my + 0.04), er * 0.95, er * 1.2, 10, headRot), { type: 'satin', colour: P.beard ? 'black' : 'wine', angle: angleIn(PI / 2) }, { type: 'back', colour: 'black' }, 'mouth');
    else if (expr === 'worried') st([[mx - 0.13, my + 0.01], [mx - 0.05, my - 0.03], [mx + 0.03, my + 0.02], [mx + 0.12, my - 0.02]], mouthCol, 'mouth', 'back');
    else if (expr === 'asleep') st([[mx - 0.05, my + 0.01], [mx + 0.05, my + 0.01]], mouthCol, 'mouth', 'straight');
    else if (P.mouth) st([[mx - 0.08, my], [mx + 0.08, my - 0.01]], mouthCol, 'mouth', 'straight');
    if (P.glasses) {
      eyes.forEach(([ex, eyy], i) => line('head', ellipse(HP(ex, eyy), er * 2.3, er * 2.1, 14, headRot).concat([ellipse(HP(ex, eyy), er * 2.3, er * 2.1, 14, headRot)[0]]), { type: 'back', colour: 'charcoal' }, 'glass' + i));
      st([[FE.eb + 0.2, ey - 0.04], [FE.ef - 0.2, ey - 0.04]], 'charcoal', 'bridge', 'straight');
    }
    if (expr === 'asleep' && o.zzz) {
      const z0 = HP(0.9, -1.2);
      [[0, 0, 1], [0.6, -0.7, 0.75], [1.1, -1.3, 0.55]].forEach(([zx, zy, zs], i) => {
        const s0 = hw * 0.15 * zs, c = add(z0, [zx * hw * 0.36, zy * hw * 0.36]);
        line('over', [add(c, [-s0, -s0]), add(c, [s0, -s0]), add(c, [-s0, s0]), add(c, [s0, s0])], { type: 'back', colour: 'sky' }, 'z' + i);
      });
    }

    // ----- front arms, held objects, hands
    const frontArms = ['f'];
    if (bFront) frontArms.unshift('b');
    for (const s of frontArms) drawArm('front', s, arms[s]);
    // held object
    let holdC = null;
    const holding = o.holding || (pose === 'hold' ? 'cup' : null);
    const HF = handPolys(arms.f, kindF);
    if (holding === 'cup') {
      const cw = P.hand * 1.45, ch = P.hand * 1.65;
      const c = add(HF.c, [P.hand * 0.25, -P.hand * 0.45]);
      holdC = c;
      line('front', smooth([add(c, [cw * 0.45, -ch * 0.3]), add(c, [cw * 0.95, -ch * 0.15]), add(c, [cw * 0.9, ch * 0.2]), add(c, [cw * 0.45, ch * 0.25])], false, 4), { type: 'stem', colour: 'sky' }, 'cuphandle');
      const body = [add(c, [-cw / 2, -ch / 2]), add(c, [cw / 2, -ch / 2]), add(c, [cw * 0.46, ch / 2]), add(c, [-cw * 0.46, ch / 2])];
      fill('front', body, { type: 'satin', colour: 'sky', angle: PI / 2 }, OUT, 'cup');
      fill('front', [add(c, [-cw / 2, -ch / 2]), add(c, [cw / 2, -ch / 2]), add(c, [cw / 2, -ch * 0.3]), add(c, [-cw / 2, -ch * 0.3])], { type: 'satin', colour: 'cream', angle: 0 }, OUT, 'cuprim');
      for (let i = 0; i < 2; i++) {
        const b = add(c, [(-0.15 + i * 0.32) * cw, -ch * 0.62]);
        line('front', smooth([b, add(b, [3, -5]), add(b, [-2, -10]), add(b, [2, -15])], false, 3), { type: 'running', colour: 'grey' }, 'steam' + i);
      }
    } else if (holding === 'letter') {
      const lw = P.hand * 2.9, lh = P.hand * 1.95;
      const c = lerp(arms.f.wr, arms.b.wr, 0.5);
      const cc = add(c, [0, -lh * 0.12]);
      holdC = cc;
      const a = -0.08;
      const R = (x, y) => add(cc, rot([x, y], a));
      fill('front', [R(-lw / 2, -lh / 2), R(lw / 2, -lh / 2), R(lw / 2, lh / 2), R(-lw / 2, lh / 2)], { type: 'satin', colour: 'white', angle: a }, OUT, 'letter');
      line('front', [R(-lw / 2, -lh / 2), R(0, lh * 0.08), R(lw / 2, -lh / 2)], { type: 'back', colour: 'black' }, 'flap');
      knot('front', R(0, lh * 0.06), P.hand * 0.22, 'brick', 'seal');
    } else if (holding === 'basket') {
      const bw = P.hand * 3.3, bh = P.hand * 2.2;
      const top = add(HF.c, [0, P.hand * 1.35]);
      holdC = add(top, [0, bh / 2]);
      // contents: apples
      const pr = mulberry32(hashStr(id + 'apples'));
      for (let i = 0; i < 4; i++) {
        const ac = add(top, [(-0.3 + i * 0.2) * bw, -P.hand * (0.2 + 0.15 * (i % 2))]);
        fill('front', ellipse(ac, P.hand * 0.42, P.hand * 0.38, 12), { type: 'satin', colour: i % 2 ? 'brick' : 'red', angle: PI / 2 + pr() * 0.4 }, OUT, 'apple' + i);
      }
      const body = [add(top, [-bw / 2, 0]), add(top, [bw / 2, 0]), add(top, [bw * 0.38, bh]), add(top, [-bw * 0.38, bh])];
      fill('front', body, { type: 'stripes', colours: ['mustard', 'tan'], band: 3, angle: 0 }, OUT, 'basket');
      for (let i = 1; i < 6; i++) { const u = i / 6; line('front', [lerp(body[0], body[1], u), lerp(body[3], body[2], u)], { type: 'back', colour: 'brown' }, 'stake' + i); }
      line('front', smooth([add(top, [-bw * 0.42, 0]), add(top, [-bw * 0.32, -P.hand * 1.2]), HF.c, add(top, [bw * 0.32, -P.hand * 1.2]), add(top, [bw * 0.42, 0])], false, 4), { type: 'stem', colour: 'brown' }, 'handle');
    }
    if (frontArms.indexOf('b') >= 0) handB = drawHand('front', 'b', arms.b, kindB);
    handF = drawHand('front', 'f', arms.f, kindF);

    const J = {
      hip, headC, headTop: HP(0, -1.05), hands: { f: handF.c, b: (handB || handPolys(arms.b, kindB)).c },
      feet: { f: add(legs.f.ankle, [0, P.ankle]), b: add(legs.b.ankle, [0, P.ankle]) },
      seat: add(hip, [0, P.legW[0] * 0.5]), hold: holdC, shoulder, neckTop, arms, legs, P
    };
    return { ops, J };
  }

  // ---------------------------------------------------------------- render
  function hasEngine() { return !!(root.STITCH && root.STITCH.satin); }

  // map figure frame -> canvas
  function mapper(o) {
    const s = o.scale || 1, f = (o.facing || 1) < 0 ? -1 : 1, x0 = o.x != null ? o.x : 960, y0 = o.y != null ? o.y : 900;
    return { s, f, x0, y0, P: (p) => [x0 + f * s * p[0], y0 + s * p[1]] };
  }
  function resolveAngle(mat, poly, f) {
    let a = mat.angle;
    if (a === 'v' || a == null) a = PI / 2;
    else if (a === 'h') a = 0;
    else if (a === 'along' || a === 'across') {
      // principal axis of the polygon
      let cx = 0, cy = 0; for (const p of poly) { cx += p[0]; cy += p[1]; } cx /= poly.length; cy /= poly.length;
      let xx = 0, yy = 0, xy = 0; for (const p of poly) { const dx = p[0] - cx, dy = p[1] - cy; xx += dx * dx; yy += dy * dy; xy += dx * dy; }
      a = 0.5 * Math.atan2(2 * xy, xx - yy);
      if (mat.angle === 'across') a += PI / 2;
      return a; // poly already in canvas space
    }
    return f < 0 ? PI - a : a;
  }

  // Draw built ops onto g. opts: x,y,scale,facing,t, who (seed), wobble
  function drawOps(g, list, o, who) {
    const M = mapper(o);
    const t = o.t || 0;
    const step = Math.floor(t * 12 + 1e-6);
    const wob = (o.wobble != null ? o.wobble : 0.45) * Math.min(1.6, Math.max(0.6, M.s));
    const eng = hasEngine();
    const thread = threadScale(M.s);
    const boil = o.boil != null ? o.boil : 1;
    for (const op of list) {
      const seed = hashStr(who + ':' + op.id) >>> 0;
      const r = mulberry32((seed ^ Math.imul(step + 1, 0x9E3779B1)) >>> 0);
      const jx = (r() - 0.5) * 2 * wob, jy = (r() - 0.5) * 2 * wob, ja = (r() - 0.5) * 0.01;
      const X = { t, seed, s: M.s, thread, boil, map: M.P, f: M.f };
      if (op.k === 'fill') {
        let poly = op.poly.map(M.P);
        let cx = 0, cy = 0; for (const p of poly) { cx += p[0]; cy += p[1]; } cx /= poly.length; cy /= poly.length;
        poly = poly.map(p => { const q = rot([p[0] - cx, p[1] - cy], ja); return [cx + q[0] + jx, cy + q[1] + jy]; });
        const ang = resolveAngle(op.mat, poly, M.f);
        BR.fill(g, poly, op.mat, ang, X, eng);
        if (op.outline) {
          const ol = op.open != null ? poly.slice(op.open).concat([poly[0]]) : poly.concat([poly[0]]);
          BR.outline(g, ol, op.outline, Object.assign({}, X, { seed: seed + 7 }), eng);
        }
      } else if (op.k === 'line') {
        const pts = op.pts.map(M.P).map(p => [p[0] + jx * 0.6, p[1] + jy * 0.6]);
        BR.line(g, pts, op.st, X, eng);
      } else if (op.k === 'knot') {
        const p = M.P(op.p);
        BR.knot(g, p[0] + jx * 0.5, p[1] + jy * 0.5, Math.max(1.4, op.r * Math.pow(M.s, 0.75)), op.colour, X, eng);
      }
    }
  }
  // thread weight: real thread barely changes with figure size
  function threadScale(s) { return Math.pow(clamp(s, 0.25, 4), 0.35); }

  // ---------------------------------------------------------------- bridge
  // Calls STITCH when it exists; otherwise flat fills with dashed outlines.
  const DEG = 180 / PI;
  const BR = {
    fill(g, poly, mat, ang, x, eng) {
      if (eng) {
        const S = root.STITCH;
        const gap = 2.5 * x.thread;
        const common = { t: x.t, seed: x.seed, gap: mat.gap ? mat.gap * x.thread : gap, boil: x.boil, edge: 1.1 * x.thread, maxLen: mat.maxLen || 70 * x.thread, split: 'stagger' };
        if (mat.sheen != null) common.sheen = mat.sheen;
        if (mat.field && S.satin) {
          const c = x.map(mat.field.c);
          const f = x.f;
          S.satin(g, poly, Object.assign(common, {
            colour: col(mat.colour), len: (mat.field.len || 16) * x.s, maxLen: undefined,
            dirField: (px, py) => { const dx = px - c[0], dy = py - c[1]; return Math.hypot(dx, dy) < 2 ? 90 : Math.atan2(dy, dx) * DEG; }
          }));
          void f;
        } else if (mat.type === 'stripes' && S.stripes) {
          S.stripes(g, poly, Object.assign(common, { colours: mat.colours.map(col), angle: ang * DEG, band: (mat.band || 6) * Math.max(0.6, Math.min(1.4, x.s)), threads: 'along' }));
        } else {
          S.satin(g, poly, Object.assign(common, { colour: col(mat.type === 'stripes' ? mat.colours[0] : mat.colour), angle: ang * DEG }));
        }
        return;
      }
      g.save();
      g.beginPath(); poly.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath();
      if (mat.type === 'stripes') {
        g.clip();
        let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const p of poly) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); }
        const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.hypot(x1 - x0, y1 - y0) / 2 + 2;
        g.translate(cx, cy); g.rotate(ang);
        const band = (mat.band || 6) * Math.max(0.55, Math.min(1.3, x.s));
        let i = 0;
        for (let y = -R; y < R; y += band, i++) { g.fillStyle = col(mat.colours[i % mat.colours.length]); g.fillRect(-R, y, 2 * R, band + 0.6); }
      } else {
        g.fillStyle = col(mat.colour); g.fill();
      }
      g.restore();
    },
    outline(g, pts, st, x, eng) { this.line(g, pts, st, x, eng); },
    line(g, pts, st, x, eng) {
      if (eng) {
        const S = root.STITCH;
        const w = (st.w || (st.type === 'stem' ? 2.6 : 2.2)) * x.thread;
        const o = { colour: col(st.colour), t: x.t, seed: x.seed, w, boil: x.boil };
        if (st.type === 'straight') {
          for (let i = 0; i + 1 < pts.length; i++) S.straight(g, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], Object.assign({}, o, { seed: x.seed + i }));
          return;
        }
        if (st.type === 'back') o.len = (st.len || 7) * x.thread;
        const fn = S[st.type] || S.back;
        fn(g, pts, o);
        return;
      }
      g.save();
      g.strokeStyle = col(st.colour); g.lineWidth = (st.type === 'stem' ? 2.4 : 1.8) * x.thread; g.lineCap = 'round'; g.lineJoin = 'round';
      if (st.type !== 'straight') g.setLineDash(st.type === 'running' ? [5 * x.thread, 4 * x.thread] : [6 * x.thread, 1.6 * x.thread]);
      g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
      g.restore();
    },
    knot(g, px, py, r, colour, x, eng) {
      if (eng && root.STITCH.frenchKnot) { root.STITCH.frenchKnot(g, px, py, r, { colour: col(colour), t: x.t, seed: x.seed, boil: x.boil * 0.6 }); return; }
      g.save(); g.fillStyle = col(colour); g.beginPath(); g.arc(px, py, r, 0, 2 * PI); g.fill(); g.restore();
    }
  };

  // ---------------------------------------------------------------- public
  const ORDER = ['behind', 'legs', 'body', 'head', 'front', 'over'];
  function flat(ops) { return ORDER.reduce((a, k) => a.concat(ops[k]), []); }

  function anchorsOf(J, o) {
    const M = mapper(o);
    const P = J.P;
    const pts = [M.P(J.headTop), M.P(J.feet.f), M.P(J.feet.b), M.P(J.hands.f), M.P(J.hands.b)];
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    const pad = P.shW * 0.6 * M.s;
    return {
      head: M.P(J.headC), headTop: M.P(J.headTop),
      hands: { front: M.P(J.hands.f), back: M.P(J.hands.b) },
      feet: { front: M.P(J.feet.f), back: M.P(J.feet.b) },
      hip: M.P(J.hip), seat: M.P(J.seat), hold: J.hold ? M.P(J.hold) : null,
      shoulders: { front: M.P(J.shoulder.f), back: M.P(J.shoulder.b) },
      bbox: [Math.min(...xs) - pad, Math.min(...ys) - 4, Math.max(...xs) + pad, Math.max(...ys) + 4],
      height: (M.P(J.feet.f)[1] - M.P(J.headTop)[1])
    };
  }

  // ---- size normalisation: at scale 1 the lead (an adult) is exactly ADULT_H px tall
  const ADULT_H = 330;
  let UNIT = 0;
  function rawHeight(id) {
    const { ops } = construct(id, { pose: 'stand', x: 0, y: 0, scale: 1 });
    let y0 = 0;
    for (const k in ops) for (const op of ops[k]) for (const p of (op.poly || op.pts || [op.p])) y0 = Math.min(y0, p[1]);
    return -y0;
  }
  function unit() { if (!UNIT) UNIT = ADULT_H / rawHeight('mira'); return UNIT; }
  // public opts -> internal opts (scale in kit units)
  function eff(opts, dflt) { const o = Object.assign({}, dflt || {}, opts || {}); o.scale = (o.scale != null ? o.scale : 1) * unit(); return o; }
  // height in px of a character standing, at this scale
  function height(who, scale) { return rawHeight(resolve(who)) * unit() * (scale != null ? scale : 1); }

  function figure(g, who, opts) {
    const o = eff(opts);
    const id = resolve(who);
    if (o.pose === 'hug' && o.partner) {
      const r = hugInner(g, id, o.partner, o);
      return r.a;
    }
    const { ops, J } = construct(id, o);
    drawOps(g, flat(ops), o, id);
    return anchorsOf(J, o);
  }

  function layers(who, opts) {
    const o = eff(opts);
    const id = resolve(who);
    const { ops, J } = construct(id, o);
    return { ops, anchors: anchorsOf(J, o), id };
  }

  // two figures hugging: A on the left facing right, B on the right facing left.
  // A is in front. Each front arm crosses the other's back to their far side.
  // An adult kneels (both knees) to hug a child.
  function hug(g, whoA, whoB, opts) { return hugInner(g, whoA, whoB, eff(opts, { x: 960, y: 900, t: 0 })); }
  function hugInner(g, whoA, whoB, o) {
    const a = resolve(whoA), b = resolve(whoB);
    const PA = CAST[a], PB = CAST[b];
    const s = o.scale;
    const kneelLegs = { f: [0.1, -1.5], b: [-0.02, -1.56] };
    const kneelA = !!PB.child && !PA.child, kneelB = !!PA.child && !PB.child;
    const gap = (PA.shW + PB.shW) * 0.5 * 0.66;
    const base = { y: o.y, scale: s, t: o.t, wobble: o.wobble, boil: o.boil, pose: 'hug' };
    const oa = Object.assign({}, base, { x: o.x - gap * 0.5 * s, facing: 1, expr: o.expr || 'happy' });
    const ob = Object.assign({}, base, { x: o.x + gap * 0.5 * s, facing: -1, expr: o.exprB || o.expr || 'happy' });
    if (kneelA) Object.assign(oa, { _legs: kneelLegs, _spread: 0.5 });
    if (kneelB) Object.assign(ob, { _legs: kneelLegs, _spread: 0.5 });
    const A0 = construct(a, oa).J, B0 = construct(b, ob).J;
    const toCanvas = (p, oo) => [oo.x + oo.facing * oo.scale * p[0], oo.y + oo.scale * p[1]];
    const toLocal = (p, oo) => [(p[0] - oo.x) / (oo.facing * oo.scale), (p[1] - oo.y) / oo.scale];
    // far side of the partner's back (their 'b' side), A's hand high, B's hand lower
    const backPoint = (J, P, oo, up) => toCanvas(add(J.hip, [-(P.shW * 0.5 + P.armW * 0.15), -P.torso * up]), oo);
    const tA = backPoint(B0, PB, ob, PB.child ? 0.62 : 0.7);
    const tB = backPoint(A0, PA, oa, PA.child ? 0.62 : (PB.child ? 0.75 : 0.42));
    const A = construct(a, Object.assign({}, oa, { _targetF: toLocal(tA, oa), _bendF: 1, _armB: [0.25, 0.55], _armBFront: false, _headRot: 0.13 }));
    const B = construct(b, Object.assign({}, ob, { _targetF: toLocal(tB, ob), _bendF: 1, _armB: [0.25, 0.55], _armBFront: false, _headRot: 0.13 }));
    // the shorter one stands in front
    const aFront = !(PB.child && !PA.child);
    const F = aFront ? [A, oa, a] : [B, ob, b], K = aFront ? [B, ob, b] : [A, oa, a];
    drawOps(g, K[0].ops.behind.concat(K[0].ops.legs, K[0].ops.body, K[0].ops.head), K[1], K[2]);
    drawOps(g, F[0].ops.behind.concat(F[0].ops.legs, F[0].ops.body, F[0].ops.head), F[1], F[2]);
    drawOps(g, K[0].ops.front.concat(K[0].ops.over), K[1], K[2]);
    drawOps(g, F[0].ops.front.concat(F[0].ops.over), F[1], F[2]);
    return { a: anchorsOf(A.J, oa), b: anchorsOf(B.J, ob) };
  }

  // head & shoulders close-up; (x,y) = chin point
  function bust(g, who, opts) {
    const o = eff(opts, { x: 960, y: 540, scale: 3, facing: 1, t: 0 });
    const id = resolve(who);
    const P = CAST[id];
    const pose = o.look === 'up' ? 'look_up' : 'stand';
    const probe = construct(id, Object.assign({}, o, { pose, x: 0, y: 0, scale: 1 })).J;
    const chin = add(probe.headC, [0, P.head[1] * 0.5]);
    const oo = Object.assign({}, o, { pose, x: o.x - (o.facing < 0 ? -1 : 1) * chin[0] * o.scale, y: o.y - chin[1] * o.scale });
    const { ops, J } = construct(id, oo);
    g.save();
    const w = (o.clipW != null ? o.clipW / 2 : (P.shW / 2 + P.armW * 1.1) * o.scale), top = o.y - P.head[1] * 2.2 * o.scale, bottom = o.y + P.torso * 0.55 * o.scale;
    g.beginPath(); g.rect(o.x - w, top, 2 * w, bottom - top); g.clip();
    drawOps(g, ops.behind.concat(ops.body, ops.head, ops.front, ops.over), oo, id);
    g.restore();
    return anchorsOf(J, oo);
  }

  // ground covered by one walk/run cycle (two steps), in px at this scale:
  // move a walking figure by stride * cycles so its feet don't skate.
  function stride(who, pose, scale) {
    const id = resolve(who);
    const J = construct(id, { pose: pose === 'run' ? 'run' : 'walk', phase: 0, x: 0, y: 0, scale: 1 }).J;
    return 2 * Math.abs(J.legs.f.ankle[0] - J.legs.b.ankle[0]) * unit() * (scale != null ? scale : 1);
  }
  // time held to the 12 fps stop-motion clock (use it for x positions too)
  const held = (t) => Math.floor((t || 0) * 12 + 1e-6) / 12;

  root.SPEOPLE = {
    ADULT_H, height, figure, hug, bust, layers, stride, held,
    drawOps: (g, ops, o) => drawOps(g, Array.isArray(ops) ? ops : flat(ops), eff(o), (o && o.who) || 'x'),
    cast: CAST, ids: IDS.slice(), poses: POSES.slice(), expressions: EXPRS.slice(),
    drawings: (pose) => DRAWINGS[pose] || 1, resolve, colour: col, hasEngine
  };
})(typeof window !== 'undefined' ? window : globalThis);
