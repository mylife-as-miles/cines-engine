/* =====================================================================================
   Short 07 cast: "Can You Really Read Someone's Face?"                     short07/kit/people.js
   =====================================================================================
   Owner: the Short 07 director. A plain script. Load it AFTER pop-test/kit/pop_people.js and kit/shorts_people.js:
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../../kit/shorts_people.js"></script>
     <script src="../kit/people.js"></script>

   The house rig. Every person and dog in Short 07 is drawn by POPP.figure (the rig of Shorts 01-06 and Episodes 01-02:
   the same construction, line weight and face language as Nora and Sam). This file only adds specs and one overlay:
     - The cast specs live in POPP.short07.cast (not in POPP.cast); draw them with POPP.short07.figure.
     - No pose is added or replaced; no POPP function, spec or export changes; pop_people.js and shorts_people.js are
       untouched.
     - The snarl: POPP's dog has no snarling head, so snarl() draws the dog with its head left out (POPP's own
       `absent` parts, drawn invisibly) and puts a snarling head in the same place, in the dog's own construction
       (the same head outline, flat fills, ink features, white sheen), with the ears pinned back and the teeth bared.
     - Banned colours are refused at load (throws): within 40 of #F8CC00, within 28 of the lavenders and of #86CFEA.

   ---- API -----------------------------------------------------------------------------------------------------
   const P7 = POPP.short07
   P7.C                        the colours (editorial tokens + the friend's, from the script's art)
   P7.cast                     { friend, s1 .. s6 (the filmstrip's strangers), dog (day), dogNight (the same dog lit by
                               a street lamp at night) }
   P7.figure(g, who, o)        POPP.figure with a cast key above (or any POPP id or spec); o = POPP.figure's opts
   P7.snarl(g, who, o) -> info the dog standing, head low, snarling. o: x, y (the feet line), scale, facing, lw, d (the
                               drawing, on 2s: the lip quivers and the hackles bristle on a 2-drawing cycle)
   P7.avatar(g, x, y, w, h, o) the generic profile placeholder (a pictogram head and shoulders) in a rect: the "you"
                               finalist. o.bg, o.fill.
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short07 people.js: load pop-test/kit/pop_people.js first');
  const TAU = Math.PI * 2, D2R = Math.PI / 180;
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }

  // ---- colours (bible 07, editorial; the friend's from the script's art: skin #CB8C66, hair #372934, top #9D503A)
  const C = {
    ink: '#16121a', paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC', forest: '#23432F', forestDeep: '#1B3424',
    ochre: '#D8A84E', ochreDeep: '#A97B2C', terracotta: '#C4553D', slate: '#5F7FA0', moss: '#8A8A45', teal: '#3E6B6A',
    plum: '#7B5E8C', rose: '#D9957F', umber: '#7A5A44', night: '#26334A', nightLit: '#36486A', nightDeep: '#1B2536',
    fSkin: '#C98A63', fHair: '#2F2430', fTop: '#A9533B', fTopDeep: '#8C4230', hoop: '#D9A748',
    navyTrouser: '#34405a',
  };
  const LW = 2.75;

  // ================================================================== the cast
  // The friend: a woman in her late twenties. Dark hair up in a bun, a gold hoop in each ear, a terracotta jumper,
  // slate-navy trousers, cream trainers. Plain, international, no logos. The hoop is her tell in the finalist photo.
  const CAST = {};
  CAST.friend = {
    id: 's07_friend', name: 'the friend', role: 'Brain Dose Short 07', ep: 1, seed: 707, expr: 'calm',
    head: 64, neck: 22, neckW: 22, torso: 176, leg: 316, arm: 278, ankle: 22, hipW: 23, shW: 44, hand: 66, shoe: 104,
    body: { hip: 48, waist: 40, chest: 46, sh: 44, bust: 8 }, legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 },
    skin: C.fSkin, face: { nose: 'button', ear: 1, brow: 1, lash: 1, eyeY: -.5 },
    hair: { type: 'bun', color: C.fHair },
    top: { type: 'jumper', color: C.fTop, band: C.fTopDeep, ease: 12, low: -.1, long: .9 },
    bottom: { type: 'wide', color: C.navyTrouser, w: [56, 48, 46], cuff: 0, lines: '#262f44' },
    socks: { color: C.cream, h: .1 },
    shoes: { type: 'trainer', color: C.cream, sole: '#e9dcc0', stripe: C.terracotta },
    acc: { hoops: C.hoop }, over: {}, lw: LW
  };
  // The strangers of the filmstrip: six different people, the same rig and framing as hers (never the same face twice)
  const V = (id, x) => merge(CAST.friend, Object.assign({ id: 's07_' + id, name: 'stranger ' + id, acc: { hoops: false } }, x));
  const man = { head: 66, neckW: 26, shW: 50, body: { hip: 46, waist: 44, chest: 52, sh: 50, bust: 0 }, face: { lash: 0, brow: 1 } };
  CAST.s1 = V('s1', merge(man, { seed: 711, skin: '#E3B896', face: { nose: 'long', ear: 1, eyeY: -.48 }, hair: { type: 'crew', color: '#6B4A32' }, top: { type: 'jumper', color: C.slate, band: '#4D6A87' } }));
  CAST.s2 = V('s2', { seed: 712, skin: '#6A4029', face: { nose: 'button', ear: 0 }, hair: { type: 'afro', color: '#1E1714' }, top: { type: 'jumper', color: C.moss, band: '#6E6E36' }, acc: { glasses: 'round', hoops: false } });
  CAST.s3 = V('s3', merge(man, { seed: 713, skin: '#B07A55', face: { nose: 'pointy', ear: 1, eyeY: -.5 }, hair: { type: 'side', color: '#3A2A20' }, top: { type: 'jumper', color: C.cream, band: '#D9CBA9' } }));
  CAST.s4 = V('s4', { seed: 714, skin: '#F0C9A8', face: { nose: 'pointy', ear: 0, eyeY: -.54 }, hair: { type: 'puffs', color: '#7A4A2E' }, top: { type: 'jumper', color: C.plum, band: '#5E4670' } });
  CAST.s5 = V('s5', merge(man, { seed: 715, skin: '#5B3A28', face: { nose: 'long', ear: 1, eyeY: -.46 }, hair: { type: 'hightop', color: '#1E1714' }, top: { type: 'jumper', color: C.teal, band: '#2F5452' } }));
  CAST.s6 = V('s6', { seed: 716, skin: '#D9A27C', face: { nose: 'button', ear: 0, eyeY: -.5 }, hair: { type: 'long', color: '#4A2E22' }, top: { type: 'jumper', color: C.rose, band: '#B9705C' } });

  // The dog: one dog, two lights. Day: tan with a cream bib, umber ears, a terracotta collar (the ochre field of the
  // playful clip). Night: the same dog under a street lamp (its colours mixed 45% toward the night navy).
  const mix = (a, b, u) => { const p = [1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16)), q = [1, 3, 5].map(i => parseInt(b.slice(i, i + 2), 16));
    return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * u).toString(16).padStart(2, '0')).join(''); };
  const BISCUIT = POPP.cast.biscuit;
  CAST.dog = merge(BISCUIT, { id: 's07_dog', name: 'the dog', seed: 717, color: '#B9814E', patch: C.cream, ear: '#6E4A33', collar: C.terracotta, nose: C.ink });
  CAST.dogNight = merge(CAST.dog, { id: 's07_dogNight', color: mix('#B9814E', C.night, .35), patch: mix(C.cream, C.night, .3), ear: mix('#6E4A33', C.night, .35), collar: mix(C.terracotta, C.night, .35) });

  // ---- banned colours, checked on every string in the cast
  const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const near = (a, b, d) => { const p = hexRGB(a), q = hexRGB(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) <= d; };
  (function guard(o, path) {
    if (typeof o === 'string' && /^#[0-9a-f]{6}$/i.test(o)) {
      if (near(o, '#F8CC00', 40) || near(o, '#86CFEA', 28) || ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => near(o, b, 28))) throw new Error('short07 people.js: banned colour at ' + path + ' ' + o);
    } else if (o && typeof o === 'object') for (const k in o) guard(o[k], path + '.' + k);
  })({ CAST: Object.assign({}, CAST, { dog: null, dogNight: null }), C, dog: { color: CAST.dog.color, patch: CAST.dog.patch, ear: CAST.dog.ear, collar: CAST.dog.collar } }, 'short07');

  function figure(g, who, o) { return POPP.figure(g, CAST[who] || who, o || {}); }

  // ================================================================== the snarl
  // POPP's dog, posed 'stand', with its head, face and ear left out; then the snarling head, built on the same frame:
  // dogFigure's own numbers (the body mid-line, the shoulder, the head base hb) and its head outline in head heights.
  function blob(pts) {
    const p = new Path2D(), n = pts.length, k = 1 / 6;
    p.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      p.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    p.closePath(); return p;
  }
  function curve(pts) {
    const p = new Path2D(), n = pts.length, k = 1 / 6; p.moveTo(pts[0][0], pts[0][1]);
    if (n === 2) { p.lineTo(pts[1][0], pts[1][1]); return p; }
    for (let i = 0; i < n - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]);
    }
    return p;
  }
  function snarl(g, who, o) {
    o = o || {}; const ch = CAST[who] || who, d = o.d || 0;
    const scale = o.scale == null ? 1 : o.scale, facing = (o.facing || 1) < 0 ? -1 : 1;
    // the body: POPP's own drawing, the head/face/ear parts drawn in a transparent colour (so: not at all)
    const info = POPP.figure(g, ch, { x: o.x, y: o.y, scale, facing, pose: 'stand', drawing: 0, lw: o.lw, absent: ['head', 'face', 'hair', 'prop'], absentColor: 'rgba(0,0,0,0)' });
    const lw = (o.lw || 2.6 * Math.pow(scale, .6)) / scale;
    const Ld = ch.leg, Bh = ch.bodyH, Bl = ch.body, h = ch.head, sn = ch.snout;
    const mid = [0, -(Ld + Bh * .2)], sh = [mid[0] + Bl * .36, mid[1]];
    const nb = [sh[0] + Bh * .12, sh[1] - Bh * .12];                  // the neck's root
    const hb = [sh[0] + Bh * .46, sh[1] - Bh * .38];                  // the head base: lower and forward (head down)
    const ha = 16 * D2R;                                               // nose down
    g.save(); g.translate(o.x || 0, o.y || 0); g.scale(scale * facing, scale);
    g.lineJoin = 'round'; g.lineCap = 'round';
    const fill = (p, c) => { g.fillStyle = c; g.fill(p); };
    const ink = (p, w) => { g.strokeStyle = C.ink; g.lineWidth = lw * (w || 1); g.stroke(p); };
    const sheen = (p, w) => { g.strokeStyle = 'rgba(246,238,220,.95)'; g.lineWidth = lw * (w || 1.2); g.stroke(p); };
    // the neck (as dogFigure's capsule, from the shoulder to the lowered head) and its collar
    const cap = (a, b, ra, rb) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, p = new Path2D();
      p.moveTo(a[0] + nx * ra, a[1] + ny * ra); p.lineTo(b[0] + nx * rb, b[1] + ny * rb); p.arc(b[0], b[1], rb, Math.atan2(ny, nx), Math.atan2(-ny, -nx));
      p.lineTo(a[0] - nx * ra, a[1] - ny * ra); p.arc(a[0], a[1], ra, Math.atan2(-ny, -nx), Math.atan2(ny, nx)); p.closePath(); return p; };
    fill(cap(nb, hb, Bh * .38, h * .32), ch.color);
    // (no collar: the night dog is a stray)
    // the hackles: the fur along the neck and shoulders stands up (short strokes; they bristle on 2s)
    for (let i = 0; i < 8; i++) {
      const u = i / 7, x = lerp(sh[0] - Bh * .7, hb[0] - h * .34, u), y = lerp(sh[1] - Bh * .52, hb[1] - h * .5, u) + 3;
      const L = (12 + (i % 2) * 7) * (1 - Math.abs(u - .5) * .7) + (d % 2 ? 3 : 0), a = -Math.PI / 2 - .35 + (i % 2 ? .12 : -.08);
      const p = new Path2D(); p.moveTo(x, y); p.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L); ink(p, 1.05);
    }
    g.translate(hb[0], hb[1]); g.rotate(ha);
    const H = pts => pts.map(p => [p[0] * h, p[1] * h].concat(p[2] ? [1] : []));
    const s = sn / h, q = d % 2 ? .012 : 0;
    // the head: dogFigure's outline, the lower jaw dropped a little (the mouth is open)
    const head = blob(H([[-.42, -.46], [-.32, -.80], [.04, -.92], [.34, -.82], [.46, -.68], [.7 + s * .3, -.64], [.38 + s, -.62], [.46 + s, -.46], [.42 + s, -.30], [.36 + s, -.17], [.26 + s * .6, -.1], [.3, -.06], [-.06, -.02], [-.36, -.16]]));
    fill(head, ch.color);
    g.save(); g.clip(head); g.fillStyle = ch.patch; g.beginPath(); g.ellipse(h * .42 + sn * .55, -h * .22, sn * .62, h * .15, 0, 0, TAU); g.fill(); g.restore();
    // the mouth: the lip curled up off the front teeth, the gums dark, the teeth bared top and bottom, two fangs
    const fx = .40 + s * .95;
    const mo = blob(H([[.40, -.34], [.62, -.42 - q], [fx - .02, -.47 - q], [fx + .06, -.40], [fx + .02, -.25], [.66, -.2 + q], [.42, -.28]]));
    fill(mo, '#5b1020');
    g.save(); g.clip(mo);
    const row = (y0, dir, x0, x1, n, fang) => { const p = new Path2D(), w = (x1 - x0) / n;
      for (let i = 0; i < n; i++) { const a = x0 + i * w, L = (i === fang ? .13 : .06) * h; p.moveTo(a * h, y0 * h); p.lineTo((a + w / 2) * h, y0 * h + dir * L); p.lineTo((a + w) * h, y0 * h); p.closePath(); }
      return p; };
    fill(row(-.47 - q, 1, .5, fx + .06, 6, 4), C.paper);
    fill(row(-.2 + q, -1, .56, fx + .04, 5, 3), C.paper);
    g.restore();
    ink(mo, 1);
    // the nose, the snout wrinkled, the brow pulled down hard, a narrowed eye
    fill(blob(H([[.34 + s, -.70], [.5 + s, -.68], [.52 + s, -.54], [.40 + s, -.52]])), ch.nose);
    for (let i = 0; i < 3; i++) { const x = .62 + i * .09; ink(curve(H([[x - .02, -.70], [x + .02, -.65], [x - .01, -.60]])), .9); }
    ink(curve(H([[.10, -.82], [.24, -.76], [.40, -.66]])), 1.7);
    g.fillStyle = C.ink; g.beginPath(); g.ellipse(h * .26, -h * .64, h * .05, h * .035, .5, 0, TAU); g.fill();
    // the ear, pinned flat back against the skull
    fill(blob(H([[.02, -.88], [-.30, -.90], [-.60, -.76], [-.66, -.62], [-.40, -.64], [-.06, -.74]])), ch.ear);
    sheen(curve(H([[-.28, -.70], [-.06, -.78]])), 1.1);
    g.restore();
    return info;
  }
  const lerp = (a, b, u) => a + (b - a) * u;

  // ================================================================== the generic profile placeholder
  // the "you" finalist: a pictogram head and shoulders, house colours (cream on slate), no face
  function avatar(g, x, y, w, h, o) {
    o = o || {};
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    g.fillStyle = o.bg || C.slate; g.fillRect(x, y, w, h);
    g.fillStyle = o.fill || C.cream;
    g.beginPath(); g.arc(x + w / 2, y + h * .4, w * .19, 0, TAU); g.fill();
    g.beginPath(); g.ellipse(x + w / 2, y + h * 1.02, w * .4, h * .36, 0, 0, TAU); g.fill();
    g.restore();
  }

  POPP.short07 = { C, cast: CAST, figure, snarl, avatar, mix, version: '2026-12-18b' };
})(typeof window !== 'undefined' ? window : globalThis);
