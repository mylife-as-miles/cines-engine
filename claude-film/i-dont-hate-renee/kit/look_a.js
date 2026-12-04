/* I DON'T HATE RENÉE — look A, "COURT COLOURS".
   The reference's five colours and the ribbon's red; nothing else, in any frame.
   Flat fills, no outlines, no gradients inside shapes. Where two shapes of one colour overlap,
   a thin white SEAM (the tennis ball's seam) separates them. The only gradient is the vignette.
   Needs kit/otm.js (the shape builder OTM.S, seeded noise). Deterministic. */
(function (global) {
  'use strict';
  const O = global.OTM, S = O.S, W = O.W, H = O.H;

  const P = {
    blue: '#0F327C',    // night, and the opened earth: wherever the narrator is. Also hair, stems and leaves, and the ink of an eye
    amber: '#E1AC3C',   // home: walls, floors, the lawn
    ochre: '#CD7D10',   // amber's one shadow tone: skin, the cat, soil, scorch, shadow shapes
    yellow: '#EADC4C',  // what is alive or lit: the sky at dusk and at dawn, Renée, marigolds, the curtain, copper, flame
    white: '#FFFFFF',   // the line: table, baseboard, seams, bones, words
    red: '#D4213D',     // the ribbon, and only the ribbon
    faded: '#CF4D58',   // the same ribbon after the years in the earth
  };

  // ---------- geometry ----------
  // A smooth path through points. A point written [x, y, 1] is a corner.
  function spline(pts, closed, k) {
    k = k == null ? 0.34 : k;
    const n = pts.length, s = S(), at = i => pts[(i + n) % n];
    const tan = i => {
      const a = (closed || i > 0) ? at(i - 1) : pts[i], b = (closed || i < n - 1) ? at(i + 1) : pts[i];
      const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l];
    };
    s.M(pts[0][0], pts[0][1]);
    for (let i = 0, m = closed ? n : n - 1; i < m; i++) {
      const a = at(i), b = at(i + 1), d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const chord = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
      const ta = a[2] ? chord : tan(i), tb = b[2] ? chord : tan(i + 1);
      s.C(a[0] + ta[0] * d * k, a[1] + ta[1] * d * k, b[0] - tb[0] * d * k, b[1] - tb[1] * d * k, b[0], b[1]);
    }
    return s;
  }
  const curve = (pts, k) => spline(pts, true, k);

  // A line with thickness, as a shape: ribbons, cords, stems, roots, limbs, seams.
  // w: number | [w0, w1] | t => width.  o: {cap: 'round'|'flat', cut: px (diagonal end), notch: px (swallow-tail end), k}
  function line(pts, w, o) {
    o = o || {};
    const raw = pts.length > 2 ? spline(pts, false, o.k).polys[0] : pts.map(p => [p[0], p[1]]);
    const rs = [raw[0]]; let carry = 0; const step = o.step || 4;
    for (let i = 1; i < raw.length; i++) {
      const [x1, y1] = raw[i - 1], [x2, y2] = raw[i], d = Math.hypot(x2 - x1, y2 - y1); let t = step - carry;
      while (t <= d) { rs.push([x1 + (x2 - x1) * t / d, y1 + (y2 - y1) * t / d]); t += step; }
      carry = (carry + d) % step;
    }
    rs.push(raw[raw.length - 1]);
    const n = rs.length, wf = typeof w === 'function' ? w : Array.isArray(w) ? t => w[0] + (w[1] - w[0]) * t : () => w;
    const L = [], R = [], start = [], end = []; let T = [1, 0], N = [0, 1], h = 0;
    const arc = (c, a0, sgn) => { const out = []; for (let j = 1; j < 8; j++) { const q = a0 - sgn * Math.PI * j / 8; out.push([c[0] + sgn * Math.cos(q) * T[0] * h + Math.sin(q) * N[0] * h, c[1] + sgn * Math.cos(q) * T[1] * h + Math.sin(q) * N[1] * h]); } return out; };
    for (let i = 0; i < n; i++) {
      const a = rs[Math.max(0, i - 1)], b = rs[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      T = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; N = [-T[1], T[0]]; h = wf(i / (n - 1)) / 2;
      L.push([rs[i][0] + N[0] * h, rs[i][1] + N[1] * h]); R.push([rs[i][0] - N[0] * h, rs[i][1] - N[1] * h]);
      if (i === 0 && o.cap !== 'flat' && h > 1) arc(rs[0], -Math.PI / 2, -1).forEach(q => start.push(q));
    }
    if (o.notch) end.push([rs[n - 1][0] - T[0] * o.notch, rs[n - 1][1] - T[1] * o.notch]);     // a ribbon's swallow-tail
    else if (o.cut) { const c = o.cut; L[n - 1] = [L[n - 1][0] + T[0] * c, L[n - 1][1] + T[1] * c]; R[n - 1] = [R[n - 1][0] - T[0] * c, R[n - 1][1] - T[1] * c]; }
    else if (o.cap !== 'flat' && h > 1) arc(rs[n - 1], Math.PI / 2, 1).forEach(q => end.push(q));
    return S().poly(L.concat(end, R.reverse(), start));
  }
  // a rectangle with soft corners
  function rrect(x, y, w, h, r) { return S().M(x + r, y).L(x + w - r, y).Q(x + w, y, x + w, y + r).L(x + w, y + h - r).Q(x + w, y + h, x + w - r, y + h).L(x + r, y + h).Q(x, y + h, x, y + h - r).L(x, y + r).Q(x, y, x + r, y); }

  // An ellipse that is not mechanically perfect. o: {seed, wob, rot, scallop: lobes, la: lobe depth, phase}
  function blob(cx, cy, rx, ry, o) {
    o = o || {};
    const n = o.n || Math.max(28, Math.ceil((rx + ry) * 0.55)), seed = o.seed || 1, wob = o.wob == null ? 0.03 : o.wob, rot = o.rot || 0;
    const cr = Math.cos(rot), sr = Math.sin(rot), pts = [];
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2;
      let k = 1 + wob * (O.vnoise(Math.cos(a) * 1.4 + 9, Math.sin(a) * 1.4 + 9, seed) * 2 - 1);
      if (o.scallop) k *= 1 - (o.la || 0.15) * (1 - Math.pow(Math.abs(Math.sin(o.scallop * a / 2 + (o.phase || 0))), 0.55));
      const x = Math.cos(a) * rx * k, y = Math.sin(a) * ry * k;
      pts.push([cx + x * cr - y * sr, cy + x * sr + y * cr]);
    }
    return S().poly(pts);
  }

  // place a shape (or a point) authored at the origin: scale, mirror in y, rotate, move
  function mat(x, y, s, rot, flip) { const c = Math.cos(rot || 0), n = Math.sin(rot || 0), f = flip ? -1 : 1; s = s == null ? 1 : s; return [c * s, n * s, -n * s * f, c * s * f, x, y]; }
  const put = (shape, x, y, s, rot, flip) => shape.transform(mat(x, y, s, rot, flip));
  const pt = (p, x, y, s, rot, flip) => { const m = mat(x, y, s, rot, flip); return [m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5]]; };
  function join() { const p = new Path2D(); for (const a of arguments) if (a) p.addPath(a); return p; }

  // ---------- paint ----------
  // Fill a shape flat with a living edge. o.over = Path2D of same-coloured shapes underneath: a white seam is cut along the overlap.
  function fill(g, shape, color, o) {
    o = o || {};
    const p = shape instanceof Path2D ? shape : shape.path(o.rough == null ? 1.0 : o.rough, o.seed == null ? 5 : o.seed);
    if (o.over) { g.save(); g.clip(o.over); g.strokeStyle = o.seamColor || P.white; g.lineWidth = 2 * (o.seam || 3); g.lineJoin = 'round'; g.stroke(p); g.restore(); }
    g.fillStyle = color; g.fill(p, o.evenodd ? 'evenodd' : 'nonzero');
    return p;
  }
  const band = (g, y0, y1, color, seed) => fill(g, S().rect(-20, y0, W + 40, y1 - y0), color, { rough: 0.6, seed: seed || 2 });
  // the reference's shadow: one flat oval of one darker tone
  const shadow = (g, cx, cy, rx, ry, color, seed) => fill(g, blob(cx, cy, rx, ry, { seed: seed || 4, wob: 0.025 }), color || P.ochre, { rough: 0.8, seed: seed || 4 });
  // The only gradient in the film: each field darkens toward the corners and keeps its own hue (blue -> #0C2761, amber -> #DA9A2F, white stays white).
  function vignette(ctx, k) {
    k = k == null ? 1 : k; const v = Math.round(128 - 30 * k), m = Math.round(128 - 9 * k);
    const gr = ctx.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, Math.hypot(W, H) / 2);
    gr.addColorStop(0, 'rgb(128,128,128)'); gr.addColorStop(0.42, 'rgb(128,128,128)'); gr.addColorStop(0.74, `rgb(${m},${m},${m})`); gr.addColorStop(1, `rgb(${v},${v},${v})`);
    ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H); ctx.restore();
  }
  // narration subtitle: bottom centre, white, set once and never animated letter by letter
  function subtitle(g, str, y, color) { O.text(g, str, W / 2, y == null ? H - 62 : y, { family: 'Libre Franklin', weight: 500, size: 54, color: color || P.white, align: 'center', tracking: 0.5 }); }

  // ---------- the knot ----------
  // Mom's double-loop knot, "rabbit ears": two upright loops of unequal height (the big one and the little one) on a square nub,
  // two notched tails, a band round the wrist. (x, y) = the nub, on the top edge of the wrist; the wrist runs along the local x axis.
  // o: {color, rot, wrist: band length in px, tails: [[pts], [pts]] local override, hold: the little loop is being drawn out}
  function knot(g, x, y, s, o) {
    o = o || {}; const col = o.color || P.red, rot = o.rot || 0, rw = 23, seed = o.seed || 11;
    const F = (sh, sd, eo) => fill(g, put(sh, x, y, s, rot), col, { rough: 0.6, seed: seed + sd, evenodd: eo });
    // a loop is a slender leaf with a leaf-shaped hole: pointed at the nub, round at the far end, one ribbon's width all round
    const leaf = (a, L, w) => S().M(a, 0).C(a + (L - a) * 0.5, -w * 0.8, a + (L - a) * 1.02, -w * 1.05, L, 0).C(a + (L - a) * 1.02, w * 1.05, a + (L - a) * 0.5, w * 0.8, a, 0);
    const loop = (L, w, ang, bx) => put(S().add(leaf(0, L, w)).add(leaf(L * 0.36, L - rw * 0.92, w - rw * 1.42)), bx, -12, 1, ang);
    const wr = (o.wrist == null ? 58 : o.wrist) / s;
    F(line([[0, 0], [-3, wr * 0.5], [0, wr + 5]], rw * 0.9, { cap: 'flat' }), 0);
    const tails = o.tails || [[[-12, 10], [-30, 58], [-72, 82], [-132, 80], [-192, 94]], [[12, 10], [34, 44], [40, 84]]];
    tails.forEach((t, i) => F(line(t, rw * 0.88, { cap: 'flat', notch: 14 }), 1 + i));
    F(loop(176, 70, -1.98, -12), 3, true);                                  // the big loop, leaning left
    F(loop(o.hold ? 158 : 138, o.hold ? 50 : 60, -1.04, 12), 4, true);       // the little loop, leaning right
    F(put(rrect(-24, -21, 48, 42, 12), 0, 0, 1, -0.07), 5);
  }

  // ---------- marigolds ----------
  // A marigold is a ruffled pom-pom: three rings of small scallops, a little wider than tall, on a blue cup.
  function marigold(g, x, y, r, o) {
    o = o || {}; const sd = o.seed || 1, ph = sd * 1.7, tilt = o.tilt || 0;
    const ring = (k, lobes, la, c, i) => fill(g, put(blob(0, 0, r * k, r * k * 0.9, { scallop: lobes, la, phase: ph + i, seed: sd + i, wob: 0.05 }), x, y, 1, tilt), c, { rough: 0.5, seed: sd + i });
    if (r > 20) fill(g, put(curve([[-r * 0.34, r * 0.5, 1], [-r * 0.2, r * 1.12], [0, r * 1.2], [r * 0.2, r * 1.12], [r * 0.34, r * 0.5, 1]]), x, y, 1, tilt), P.blue, { rough: 0.5, seed: sd });
    const A = o.pale ? P.yellow : P.ochre, B = o.pale ? P.ochre : P.yellow;
    ring(1, 15, 0.17, A, 0);
    if (r > 8) ring(0.7, 11, 0.2, B, 1);
    if (r > 20) { ring(0.43, 8, 0.22, A, 2); ring(0.19, 5, 0.2, B, 3); }
  }
  // a feathery leaf: a rib and five leaflets
  function leaf(len) {
    const sh = S().add(line([[0, 0], [len * 0.5, -len * 0.03], [len * 0.9, 0]], [len * 0.07, len * 0.04]));
    const lf = (l, w) => curve([[0, 0, 1], [l * 0.4, -w], [l, 0, 1], [l * 0.45, w]]);
    [[0.3, 0.36, -0.85], [0.3, 0.34, 0.85], [0.6, 0.3, -0.75], [0.6, 0.28, 0.75], [0.84, 0.3, 0]].forEach(q => sh.add(put(lf(len * q[1], len * q[1] * 0.3), len * q[0], 0, 1, q[2])));
    return sh;
  }
  // a whole plant standing on (x, y0): blue stem and leaves (there is no green in this film), head of radius r at height h
  function flower(g, x, y0, h, r, o) {
    o = o || {}; const sd = o.seed || 1, lean = o.lean || 0, sw = Math.max(3, r * 0.14), top = [x + lean, y0 - h], mid = [x + lean * 0.3, y0 - h * 0.5];
    fill(g, line([[x, y0 + 2], mid, top], [sw * 1.15, sw * 0.85], { cap: 'flat' }), P.blue, { rough: 0.5, seed: sd });
    const n = o.leaves == null ? 2 : o.leaves;
    for (let i = 0; i < n; i++) {
      const t = 0.14 + 0.5 * (n > 1 ? i / (n - 1) : 0), side = (i + sd) % 2 ? 1 : -1, len = r * (1.5 - i * 0.22);
      const ang = (side > 0 ? -0.5 : Math.PI + 0.5) - side * i * 0.1;
      fill(g, put(leaf(len), x + lean * 0.3 * t * 2, y0 - h * t, 1, ang, side < 0), P.blue, { rough: 0.4, seed: sd + i });
    }
    marigold(g, top[0], top[1], r, { seed: sd, tilt: lean * 0.012, pale: o.pale });
  }

  // ---------- the bones ----------
  // A small child's forearm, wrist and hand, lying as Renée's arm lies in the first image: forearm from the left, hand to the right.
  // Small, pale, flat: at a glance they are roots and pebbles. (x, y) = the wrist. Draw the knot over them, its nub about 27 * s above (x, y).
  function bones(g, x, y, s, rot, o) {
    o = o || {}; const col = o.color || P.white, r = O.rng(o.seed || 31), M = sh => put(sh, x, y, s, rot || 0);
    const F = (sh, i) => fill(g, M(sh), col, { rough: 0.45, seed: 40 + i });
    F(line([[-420, 52], [-250, 12], [-110, -6], [15, -10]], t => 10 + 7 * Math.pow(t, 9)), 0);
    F(line([[-420, 96], [-250, 62], [-110, 36], [11, 13]], t => 8.5 + 6 * Math.pow(t, 9)), 1);
    [[27, -11, 6.5, 6], [39, -14, 6, 5], [51, -10, 6, 5.5], [28, 3, 6, 5], [40, 1, 6.5, 5.5], [52, 5, 5.5, 5], [35, 14, 5, 4.5]].forEach((c, i) => F(blob(c[0], c[1], c[2], c[3], { seed: i + 3, wob: 0.12, n: 14 }), 2 + i));
    const rays = [[62, -13, -0.22, 31, [21, 14, 9]], [65, -3, -0.04, 34, [23, 15, 10]], [63, 7, 0.12, 31, [21, 14, 9]], [57, 16, 0.30, 26, [16, 11, 8]], [41, -21, -0.95, 19, [15, 10]]];
    rays.forEach((f, i) => {
      let px = f[0], py = f[1], a = f[2];
      [f[3]].concat(f[4]).forEach((len, j) => {
        const stray = j > 1 || (i === 3 && j > 0), dy = stray ? (r() - 0.35) * 13 : 0, a2 = a + (stray ? (r() - 0.5) * 0.9 : 0);
        const p0 = [px + 2 * Math.cos(a), py + 2 * Math.sin(a) + dy], p1 = [p0[0] + len * Math.cos(a2), p0[1] + len * Math.sin(a2)];
        F(line([p0, p1], j ? 7.2 - j * 0.6 : 7.6), 10 + i * 4 + j);
        px += (len + 4.5) * Math.cos(a); py += (len + 4.5) * Math.sin(a); a += (i === 4 ? 0.22 : 0.16 + i * 0.03) * (j + 1) * 0.6;
      });
    });
  }

  // ---------- people ----------
  // Small heads, long arms, big hands: the hands do the acting. Skin is the ochre, hair is the blue.
  // A face is a lowered eyelid and the corner of a mouth. (x, y) = centre of the skull, h = crown to chin.
  // o: {dir: 1 faces right | -1 faces left, tilt: radians, + = chin down}
  function head(g, who, x, y, h, o) {
    o = o || {}; const dir = o.dir || 1, a = (o.tilt || 0) * dir, c = Math.cos(a), n = Math.sin(a), m = [c * dir * h, n * dir * h, -n * h, c * h, x, y];
    const F = (sh, col, i, opt) => fill(g, sh.transform(m), col, Object.assign({ rough: 0.8, seed: 90 + i }, opt || {}));
    F(line([[-0.12, 0.2], [-0.15, 0.78]], [0.29, 0.35], { cap: 'flat' }), P.ochre, 0);
    F(curve([[0.02, -0.50], [0.27, -0.43], [0.40, -0.25], [0.42, -0.08], [0.47, 0.03], [0.515, 0.12], [0.43, 0.175], [0.435, 0.255], [0.39, 0.35], [0.29, 0.47], [0.10, 0.47], [-0.04, 0.36], [-0.14, 0.20], [-0.36, 0.22], [-0.49, 0.0], [-0.43, -0.28], [-0.22, -0.46]]), P.ochre, 1);
    if (who === 'renee') {       // hair drawn back into one high puff, a white tie
      F(blob(-0.57, -0.50, 0.37, 0.36, { scallop: 9, la: 0.09, wob: 0.05, seed: 4 }), P.blue, 2);
      F(curve([[0.31, -0.40], [0.17, -0.535], [-0.14, -0.57], [-0.41, -0.41], [-0.53, -0.10], [-0.47, 0.14], [-0.31, 0.28], [-0.19, 0.20], [-0.13, 0.03], [-0.02, -0.10], [0.10, -0.22], [0.22, -0.31]]), P.blue, 3);
      F(line([[-0.27, -0.555], [-0.455, -0.30]], 0.07), P.white, 4, { rough: 0.4 });
    } else {                     // mom: a smooth cap, a low bun, one white stud
      F(blob(-0.60, 0.05, 0.215, 0.205, { wob: 0.04, seed: 6 }), P.blue, 2);
      F(curve([[0.33, -0.38], [0.20, -0.535], [-0.12, -0.58], [-0.42, -0.43], [-0.54, -0.12], [-0.50, 0.10], [-0.36, 0.24], [-0.22, 0.18], [-0.15, 0.02], [-0.03, -0.12], [0.12, -0.20], [0.25, -0.27]]), P.blue, 3);
      F(blob(-0.065, 0.17, 0.042, 0.042, { n: 14 }), P.white, 4, { rough: 0.3 });
    }
    F(blob(0.21, 0.17, 0.085, 0.075, { n: 18, seed: 5 }), P.amber, 7, { rough: 0.3 });
    F(line([[0.14, -0.05], [0.19, -0.012], [0.255, 0.004], [0.325, -0.03]], [0.03, 0.022]), P.blue, 5, { rough: 0.3 });
    F(line([[0.43, 0.262], [0.37, 0.286], [0.315, 0.256]], [0.016, 0.026]), P.blue, 6, { rough: 0.3 });
  }

  // Hands, authored 200 units long: wrist at (0, 0), fingers along +x. Place them with put(shape, x, y, scale, rot, flip).
  //   'open'  a hand lying flat, seen from above, thumb on the -y side. Returns {body (palm and fingers), thumb, all}.
  //   'pinch' thumb and forefinger meet at `tip`; the other three fingers lift away on the -y side. Returns {all, tip}.
  //   'hold'  a hand closed loosely over what it holds: knuckles in front, thumb lying forward on the -y side. Returns {all}.
  function hand(pose) {
    const palm = (x1, y1) => curve([[-8, -32], [40, -44], [92, -48], [120, -34], [x1, 2], [120, y1], [72, 48], [22, 42], [-8, 32]]);
    if (pose === 'pinch') return { tip: [194, 24], all: S().add(palm(126, 32))
      .add(line([[104, 10], [150, 2], [180, 8], [192, 20]], [28, 22])).add(line([[56, 36], [106, 54], [152, 48], [186, 28]], [32, 23]))
      .add(line([[112, -12], [158, -19], [194, -16]], [28, 23])).add(line([[108, -33], [150, -45], [182, -46]], [27, 22])).add(line([[96, -49], [130, -64], [156, -70]], [24, 19])) };
    if (pose === 'hold') return { all: S().add(palm(136, 40))
      .add(line([[110, -28], [146, -26]], 27)).add(line([[116, 0], [154, 3]], 28)).add(line([[110, 27], [146, 32]], 26))
      .add(line([[36, -36], [84, -64], [130, -68]], [32, 24])) };
    const body = S().add(palm(130, 40))
      .add(line([[104, -35], [150, -38], [192, -34]], [27, 22])).add(line([[110, -7], [160, -8], [208, -4]], [28, 23]))
      .add(line([[106, 21], [154, 24], [198, 28]], [27, 22])).add(line([[96, 45], [134, 52], [166, 59]], [24, 19]));
    const thumb = line([[34, -34], [78, -62], [122, -72]], [32, 24]);
    return { body, thumb, all: S().add(body).add(thumb) };
  }

  // Dad, far off in the garden: kneeling, both hands on the soil, his face turned to the house. (x, y) = the ground under his knees.
  function dad(g, x, y, s) {
    const F = (sh, col, i, opt) => fill(g, put(sh, x, y, s), col, Object.assign({ rough: 0.5, seed: 120 + i }, opt || {}));
    F(curve([[-34, 0, 1], [-34, -26], [-8, -40], [30, -34], [50, -16], [52, 0, 1]]), P.blue, 0);
    F(line([[-2, -86], [26, -48], [44, -12]], [17, 13]), P.ochre, 1);
    F(curve([[-30, -30], [-28, -84], [-6, -110], [26, -106], [42, -74], [36, -40], [12, -26]]), P.white, 2);
    F(line([[20, -92], [56, -54], [76, -12]], [18, 13]), P.ochre, 3); F(blob(82, -7, 13, 7.5, { n: 14 }), P.ochre, 4);
    F(line([[8, -104], [10, -122]], 15, { cap: 'flat' }), P.ochre, 5);
    F(blob(12, -138, 21, 23, { wob: 0.03, seed: 3 }), P.ochre, 6);
    F(curve([[-10, -140], [-6, -160], [14, -166], [32, -158], [35, -144], [24, -152], [6, -152], [-4, -136]]), P.blue, 7);
    [5, 21].forEach((ex, i) => F(blob(ex, -139, 2.6, 3, { n: 10 }), P.blue, 8 + i, { rough: 0.2 }));
    F(line([[3, -129], [13, -123], [24, -130]], [4.5, 4.5]), P.white, 10, { rough: 0.2 });
  }

  // ---------- Muffins ----------
  // A ginger cat cut from the ochre: amber stripes, a white muzzle and white socks, one blue dot for an eye. Seen from the side, facing right.
  // (x, y) = the ground under his chest. 'sit': upright, one paw lifted, tail curled up; returns the body's path (for seams).
  // 'scratch': crouched, one forepaw out and down, tail up and fat: frozen.
  function cat(g, pose, x, y, s, o) {
    o = o || {}; const M = sh => put(sh, x, y, s, o.rot || 0), F = (sh, c, i, opt) => fill(g, M(sh), c, Object.assign({ rough: 0.9, seed: 50 + i }, opt || {}));
    if (pose === 'sit') {       // on the table, watching the ribbon, one paw up
      const b = S();
      b.add(curve([[-72, 0, 1], [-98, -52], [-82, -122], [-38, -178], [10, -198], [46, -172], [52, -120], [42, -60], [50, 0, 1]]));
      b.add(blob(-40, -52, 64, 58, { seed: 3 })).add(line([[30, -112], [34, -52], [40, -14]], [36, 24]));
      b.add(line([[38, -134], [82, -128], [114, -150]], [34, 21])).add(line([[-76, -22], [-132, -30], [-156, -84], [-140, -138], [-152, -172]], [30, 22]));
      b.add(put(blob(0, 0, 66, 57, { seed: 7 }), 38, -222, 1, 0.3)).add(put(blob(0, 0, 25, 20, { seed: 8 }), 90, -200, 1, 0.4));
      b.add(curve([[-16, -252, 1], [-12, -324, 1], [32, -272, 1]], 0.2)).add(curve([[28, -274, 1], [66, -330, 1], [84, -258, 1]], 0.2));
      const body = F(b, P.ochre, 0, o.over ? { over: o.over } : null);
      g.save(); g.clip(body);
      [[[-96, -96], [-66, -92], [-44, -100]], [[-84, -138], [-56, -130], [-34, -138]], [[-56, -176], [-32, -164], [-12, -170]]].forEach((t, i) => F(line(t, [18, 4]), P.amber, 1 + i, { rough: 0.5 }));
      [[[-176, -80], [-154, -72], [-132, -78]], [[-166, -128], [-142, -120], [-118, -130]]].forEach((t, i) => F(line(t, 13, { cap: 'flat' }), P.amber, 5 + i, { rough: 0.5 }));
      g.restore();
      F(curve([[-6, -264, 1], [-6, -304, 1], [20, -274, 1]], 0.2), P.amber, 8, { rough: 0.4 });
      F(put(blob(0, 0, 20, 15, { seed: 9 }), 94, -197, 1, 0.4), P.white, 10, { rough: 0.5 });
      F(blob(46, -11, 21, 11, { seed: 20 }), P.white, 11, { rough: 0.5 }); F(put(blob(0, 0, 18, 14, { seed: 21 }), 120, -154, 1, -0.5), P.white, 12, { rough: 0.5 });
      F(blob(62, -230, 9, 10, { seed: 11 }), P.blue, 19, { rough: 0.3 });
      F(curve([[106, -206, 1], [116, -200, 1], [106, -193, 1]], 0.2), P.blue, 20, { rough: 0.3 });
      [[[98, -192], [136, -196]], [[98, -188], [134, -178]]].forEach((t, i) => F(line(t, [3.2, 1.2]), P.white, 21 + i, { rough: 0.2 }));
      return body;
    }
    if (pose === 'scratch') {
      const b = S();
      b.add(curve([[-208, -138], [-198, -190], [-150, -214], [-70, -202], [10, -172], [70, -152], [106, -120], [98, -78], [60, -50], [-20, -46], [-100, -56], [-150, -52], [-198, -80]]));
      b.add(line([[-168, -72], [-188, -38], [-164, -14]], [48, 27])).add(line([[-116, -70], [-132, -38], [-108, -14]], [42, 25]));
      b.add(line([[40, -92], [36, -48], [44, -14]], [40, 26])).add(line([[78, -100], [112, -60], [152, -20], [170, 6]], [42, 25]));
      b.add(line([[-200, -168], [-250, -198], [-284, -262], [-270, -330], [-238, -360]], [42, 36]));
      b.add(put(blob(0, 0, 78, 67, { seed: 7 }), 154, -146, 1, 0.62)).add(put(blob(0, 0, 29, 23, { seed: 8 }), 202, -104, 1, 0.75));
      b.add(curve([[92, -176, 1], [88, -260, 1], [146, -206, 1]], 0.2)).add(curve([[144, -208, 1], [186, -274, 1], [212, -196, 1]], 0.2));
      b.add(curve([[98, -112, 1], [78, -76, 1], [120, -84]], 0.2));
      const body = F(b, P.ochre, 0);
      // stripes on the back, rings on the tail, the inner ear
      g.save(); g.clip(body);
      [[[-158, -222], [-146, -176], [-158, -140]], [[-104, -216], [-90, -172], [-100, -138]], [[-48, -200], [-34, -160], [-42, -128]], [[6, -180], [18, -148], [12, -122]]].forEach((t, i) => F(line(t, [20, 4]), P.amber, 1 + i, { rough: 0.5 }));
      [[[-262, -212], [-284, -226], [-304, -222]], [[-262, -272], [-286, -288], [-304, -288]], [[-248, -322], [-270, -342], [-290, -346]]].forEach((t, i) => F(line(t, 15, { cap: 'flat' }), P.amber, 5 + i, { rough: 0.5 }));
      g.restore();
      F(curve([[102, -190, 1], [98, -240, 1], [134, -206, 1]], 0.2), P.amber, 8, { rough: 0.4 });
      // white: muzzle and socks
      F(put(blob(0, 0, 22, 17, { seed: 9 }), 205, -100, 1, 0.75), P.white, 10, { rough: 0.5 });
      [[-152, -11, 23, 12], [-96, -11, 21, 11], [54, -11, 21, 11]].forEach((c, i) => F(blob(c[0], c[1], c[2], c[3], { seed: 20 + i }), P.white, 11 + i, { rough: 0.5 }));
      F(put(blob(0, 0, 22, 17, { seed: 10 }), 176, 14, 1, 0.95), P.white, 14);
      [[184, 28, 1.0], [193, 20, 0.55], [172, 32, 1.45]].forEach((c, i) => F(line([[c[0], c[1]], [c[0] + 17 * Math.cos(c[2]), c[1] + 17 * Math.sin(c[2])]], [6, 1.4]), P.white, 15 + i, { rough: 0.2 }));
      // the eye, on what the paw has found; the nose; whiskers
      F(blob(180, -148, 9.5, 10.5, { seed: 11 }), P.blue, 19, { rough: 0.3 });
      F(curve([[217, -108, 1], [228, -100, 1], [216, -94, 1]], 0.2), P.blue, 20, { rough: 0.3 });
      [[[208, -94], [250, -94]], [[208, -90], [246, -74]], [[204, -86], [232, -60]]].forEach((t, i) => F(line(t, [3.4, 1.2]), P.white, 21 + i, { rough: 0.2 }));
    }
  }

  global.LA = { P, W, H, S, spline, curve, line, rrect, blob, mat, put, pt, join, fill, band, shadow, vignette, subtitle, knot, marigold, flower, bones, cat, head, hand, dad };
})(window);
