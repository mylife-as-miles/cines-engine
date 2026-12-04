/* I DON'T HATE RENÉE · LOOK C "PICTOGRAM" · palette and helpers
   A film of signs. Objects isolated on bands of colour; people reduced to hands, wrists and silhouettes, never a face;
   strictly frontal or in profile; four colours a frame. Three icons: the knot, the socket's X, the marigold.
   Built on kit/otm.js (OTM.S shapes, seeded noise). No outlines, no texture, no gradient inside a shape:
   the vignette is the only gradient. Deterministic: every irregularity comes from seeded noise. */
(function (global) {
  'use strict';
  const { S, W, H, vnoise } = OTM;

  // ---------- palette: six colours for the whole film, four in any one frame ----------
  const P = {
    blue: '#0F327C',   // night; the window at dusk (the reference's blue)
    ink: '#0B1A3F',    // the deepest dark: earth, soot, scorch, floor, the black
    amber: '#E1A43A',  // the one warm: every living thing (hands, cat, marigolds, Dad), the curtain, the fire
    cream: '#F3E6CC',  // paper and light: walls, the socket, the plug, bones, the dawn sky, words
    red: '#D0262E',    // the ribbon. Nothing else is ever red.
    faded: '#B9675E',  // the ribbon after years in the earth
  };

  // ---------- geometry helpers ----------
  const rad = d => d * Math.PI / 180;
  function bez(p0, p1, p2, p3, n) {
    n = n || 24; const out = [];
    for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; out.push([u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0], u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]]); }
    return out;
  }
  // Catmull-Rom through points (open, or closed when closed=true)
  function spline(pts, n, closed) {
    n = n || 8; const out = []; const m = pts.length;
    const get = i => closed ? pts[(i + m) % m] : pts[Math.max(0, Math.min(m - 1, i))];
    const last = closed ? m : m - 1;
    for (let i = 0; i < last; i++) {
      const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
      }
    }
    if (!closed) out.push(pts[m - 1].slice());
    return out;
  }
  const blob = (pts, n) => S().poly(spline(pts, n || 8, true));   // a smooth closed shape through control points
  // A tapered capsule with fine arcs (the kit's capsule facets at large radii).
  function cap(sh, x1, y1, r1, x2, y2, r2) {
    const dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy) || 1e-6;
    if (d <= Math.abs(r1 - r2)) { const b = r1 > r2; return sh.poly(arcPts(b ? x1 : x2, b ? y1 : y2, Math.max(r1, r2), 0, Math.PI * 2)); }
    const a = Math.atan2(dy, dx), off = Math.acos(Math.max(-1, Math.min(1, (r1 - r2) / d)));
    return sh.poly(arcPts(x1, y1, r1, a + off, a + Math.PI * 2 - off).concat(arcPts(x2, y2, r2, a - off, a + off)));
  }
  function arcPts(cx, cy, r, a0, a1) { const n = Math.max(6, Math.ceil(Math.abs(a1 - a0) / (Math.PI / 48))), out = []; for (let i = 0; i <= n; i++) { const t = a0 + (a1 - a0) * i / n; out.push([cx + Math.cos(t) * r, cy + Math.sin(t) * r]); } return out; }

  // A band of varying half-width along a centreline: ribbon tails, stems, roots, cords, legs, tails.
  // r: number or fn(t), t in 0..1 along the length. o.notch: swallowtail depth at the end; o.round: [startCap, endCap].
  function strand(pts, r, o) {
    o = o || {}; const n = pts.length; const Ls = [], Rs = []; const cum = [0];
    for (let i = 1; i < n; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const tot = cum[n - 1] || 1; const rr = t => typeof r === 'function' ? r(t) : r;
    const tan = i => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; return [tx / l, ty / l]; };
    for (let i = 0; i < n; i++) { const [tx, ty] = tan(i), w = rr(cum[i] / tot); Ls.push([pts[i][0] - ty * w, pts[i][1] + tx * w]); Rs.push([pts[i][0] + ty * w, pts[i][1] - tx * w]); }
    const poly = []; const round = o.round || [false, false];
    const cap = (c, t, w, from) => { for (let k = 1; k < 12; k++) { const a = from - Math.PI * k / 12; poly.push([c[0] + Math.cos(a) * w, c[1] + Math.sin(a) * w]); } };
    Ls.forEach(p => poly.push(p));
    { const [tx, ty] = tan(n - 1), e = pts[n - 1], w = rr(1);
      if (o.notch) poly.push([e[0] - tx * o.notch, e[1] - ty * o.notch]);
      else if (round[1]) cap(e, [tx, ty], w, Math.atan2(tx, -ty)); }
    for (let i = n - 1; i >= 0; i--) poly.push(Rs[i]);
    if (round[0]) { const [tx, ty] = tan(0), w = rr(0); cap(pts[0], [tx, ty], w, Math.atan2(-tx, ty)); }
    return S().poly(poly);
  }

  // A limb from a far point to a joint: a slight muscle swell a third of the way, tapering to the joint. w0 far half-width, w1 near.
  function limb(x0, y0, w0, x1, y1, w1, bow) {
    const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, b = bow || 0;
    const pts = bez([x0, y0], [x0 + dx / 3 + nx * b, y0 + dy / 3 + ny * b], [x0 + dx * 2 / 3 + nx * b, y0 + dy * 2 / 3 + ny * b], [x1, y1], 20);
    return strand(pts, t => (w0 + (w1 - w0) * t) * (1 + 0.1 * Math.sin(Math.PI * Math.min(1, t * 1.4))), { round: [true, true] });
  }

  // A person in profile, small and whole: only ever in a window, a doorway, a distance. No face. Unit = standing height.
  // pose 'kneelWave': kneeling on one knee, leaning to the ground, one hand flat on the soil, the near hand lifted.
  function person(o) {
    const s = o.s || 200, X = o.x || 0, Y = o.y || 0, fx = o.facing === -1 ? -1 : 1, sh = S();
    // kneeling on the near knee, leaning to the ground; ground at y = 0, facing +x
    sh.add(blob([[-0.1, -0.6], [0.0, -0.645], [0.085, -0.615], [0.12, -0.5], [0.11, -0.38], [0.07, -0.29], [-0.06, -0.27],
      [-0.13, -0.34], [-0.14, -0.47]], 6));                                   // torso: broad back, leaning in
    sh.add(blob([[0.03, -0.66], [0.06, -0.74], [0.12, -0.765], [0.17, -0.73], [0.175, -0.67], [0.14, -0.63], [0.08, -0.62]], 6)); // head, tipped up
    cap(sh, -0.07, -0.33, 0.085, 0.14, -0.3, 0.068); cap(sh, 0.14, -0.3, 0.062, 0.165, -0.02, 0.05);   // far leg: knee up, foot planted
    sh.add(blob([[0.12, -0.045], [0.25, -0.04], [0.26, 0], [0.12, 0]], 4));
    cap(sh, -0.09, -0.31, 0.08, -0.05, -0.045, 0.06); cap(sh, -0.05, -0.045, 0.055, -0.28, -0.035, 0.042); // near leg: knee down
    cap(sh, 0.06, -0.55, 0.05, 0.22, -0.36, 0.042); cap(sh, 0.22, -0.36, 0.04, 0.31, -0.07, 0.036);       // reaching arm
    sh.add(blob([[0.27, -0.06], [0.4, -0.045], [0.41, 0], [0.27, 0]], 4));                                 // hand flat on the soil
    cap(sh, -0.03, -0.56, 0.05, -0.17, -0.6, 0.042); cap(sh, -0.17, -0.6, 0.04, -0.13, -0.8, 0.035);    // lifted arm, elbow out
    sh.add(blob([[-0.165, -0.79], [-0.18, -0.86], [-0.15, -0.905], [-0.1, -0.895], [-0.085, -0.84], [-0.1, -0.785]], 5)); // open hand, waving
    return sh.transform([s * fx, 0, 0, s, X, Y]);
  }

  // ---------- living edges ----------
  // A slow displacement field: straight edges bow a little, circles go slightly egg-shaped, as if cut by hand.
  // The field is global, so shapes that touch keep touching.
  function warp(shape, amp, wl, seed) {
    amp = amp == null ? 2.2 : amp; wl = wl || 170; seed = seed || 1;
    const out = S();
    shape.polys.forEach(poly => {
      if (poly.length < 3) return;
      out.polys.push(OTM.resample(poly, 6).map(([x, y]) => {
        const u = x / wl, v = y / wl;
        const dx = (vnoise(u, v, seed) * 2 - 1) + 0.35 * (vnoise(u * 3.1, v * 3.1, seed + 3) * 2 - 1);
        const dy = (vnoise(u + 31.3, v - 17.9, seed + 7) * 2 - 1) + 0.35 * (vnoise(u * 3.1 - 9, v * 3.1 + 4, seed + 9) * 2 - 1);
        return [x + dx * amp, y + dy * amp];
      }));
    });
    return out;
  }
  // Fill a shape flat. o: amp/wl/seed (living edge), rough (tiny edge tremor), evenodd (rings), gap + ground (a cut of the
  // ground colour around the shape where it passes in front of a shape of the same colour: a pictogram cut, not an outline;
  // gapClip limits the cut to those shapes' paths, gapNot keeps it off others).
  function paint(g, shape, color, o) {
    o = o || {};
    const sh = o.amp === 0 ? shape : warp(shape, o.amp, o.wl, o.seed);
    const p = sh.path(o.rough == null ? 0.3 : o.rough, o.seed || 1);
    if (o.gap) {   // gapClip: the cut is made only inside these paths (the shapes of the same colour behind)
      g.save(); if (o.gapClip) { const c = new Path2D(); [].concat(o.gapClip).forEach(q => c.addPath(q)); g.clip(c); }
      if (o.gapNot) { const c = new Path2D(); c.rect(-10, -10, W + 20, H + 20); [].concat(o.gapNot).forEach(q => c.addPath(q)); g.clip(c, 'evenodd'); }
      g.strokeStyle = o.ground; g.lineWidth = o.gap * 2; g.lineJoin = 'round'; g.stroke(p); g.restore();
    }
    g.fillStyle = color; g.fill(p, o.evenodd ? 'evenodd' : 'nonzero');
    return p;
  }
  const band = (g, y0, y1, color) => { g.fillStyle = color; g.fillRect(-4, y0, W + 8, y1 - y0); };

  // ---------- the vignette: the reference's, measured ----------
  // The corners of the reference are a self-multiply of each field (hue kept, white stays white): about 50 % at the corners,
  // 22 % at the edge midpoints, nothing inside the central third. Applied per pixel to whatever has been drawn.
  function vignette(ctx, A) {
    A = A == null ? 0.5 : A;
    const img = ctx.getImageData(0, 0, W, H), d = img.data, cx = W / 2, cy = H / 2, ky = 0.85, norm = Math.hypot(1, ky);
    for (let y = 0; y < H; y++) {
      const vy = (y - cy) / cy * ky;
      for (let x = 0; x < W; x++) {
        const u = Math.hypot((x - cx) / cx, vy) / norm; if (u <= 0.3) continue;
        const a = A * Math.pow(Math.min(1, (u - 0.3) / 0.7), 1.5), o = (y * W + x) * 4;
        d[o] = d[o] * (1 - a + a * d[o] / 255); d[o + 1] = d[o + 1] * (1 - a + a * d[o + 1] / 255); d[o + 2] = d[o + 2] * (1 - a + a * d[o + 2] / 255);
      }
    }
    ctx.putImageData(img, 0, 0);
  }

  // ---------- ICON 1: MOM'S KNOT ----------
  // A double-loop knot: two round loops (the left one bigger and lifted higher, like an ear), a square core that stands proud
  // of the loops' necks, two short tails cut in a swallowtail (the left one longer). The asymmetry is Mom's hand: it is the
  // same knot every time it appears. Local unit w = the ribbon's width; core centre at (0,0), +y down.
  const KNOT = { L: { ang: 206, d: 2.6, R: 1.8, band: 1.0 }, R: { ang: -19, d: 2.3, R: 1.56, band: 0.95 }, neck: 0.4 };
  function knot(o) {
    const w = o.w || 24, a = rad(o.rot || 0), X = o.x || 0, Y = o.y || 0;
    const TS = sh => sh.transform([Math.cos(a) * w, Math.sin(a) * w, -Math.sin(a) * w, Math.cos(a) * w, X, Y]);
    const loop = q => {
      const c = [Math.cos(rad(q.ang)) * q.d, Math.sin(rad(q.ang)) * q.d];
      const out = cap(S(), 0, 0, KNOT.neck, c[0], c[1], q.R);
      const hole = cap(S(), c[0] * 0.42, c[1] * 0.42, 0.06, c[0] * 1.05, c[1] * 1.05, q.R - q.band);
      return { ring: TS(S().add(out).add(hole)), hole: TS(hole), out: TS(out) };
    };
    const lL = loop(KNOT.L), lR = loop(KNOT.R);
    const tail = (pts, notch) => TS(strand(bez(pts[0], pts[1], pts[2], pts[3], 18), t => 0.5 + 0.09 * t, { notch }));
    const tails = S().add(tail([[-0.1, 0.3], [-0.4, 1.3], [-0.85, 2.35], [-1.3, 3.5]], 0.6))
      .add(tail([[0.2, 0.3], [0.48, 1.15], [0.92, 1.95], [1.38, 2.8]], 0.55));
    const core = TS(blob([[-0.7, -0.78], [0.04, -0.9], [0.74, -0.74], [0.82, 0.02], [0.7, 0.78], [-0.02, 0.88], [-0.76, 0.74], [-0.84, -0.02]], 6));
    return { rings: [lL.ring, lR.ring], outs: [lL.out, lR.out], holes: [lL.hole, lR.hole], core, tails, w };
  }
  // Draw the knot flat in one colour. With o.ground, the core gets two hairline cuts of that colour where the loops pass
  // under it, left and right (the pictogram cut: never an outline).
  function drawKnot(g, o) {
    const k = knot(o), col = o.color || P.red, e = { amp: o.amp == null ? 1.5 : o.amp, wl: 110, seed: o.seed || 5, rough: 0.2 };
    k.paths = [paint(g, k.tails, col, e)];
    const rings = k.rings.map(r => paint(g, r, col, Object.assign({ evenodd: true }, e))); k.paths.push(...rings);
    const mid = new Path2D(); mid.rect((o.x || 0) - 0.42 * k.w, (o.y || 0) - 3 * k.w, 0.84 * k.w, 6 * k.w);   // cut only at the sides
    k.paths.push(paint(g, k.core, col, Object.assign(o.ground ? { gap: o.cut || k.w * 0.09, ground: o.ground, gapClip: rings, gapNot: mid } : {}, e)));
    return k;
  }

  // ---------- HANDS ----------
  // A hand seen frontally (its back or its palm to the camera): the clearest hand there is, all five digits side by side.
  // Local space: wrist at (0,0), fingers along +x; side = +1 puts the thumb on the -y side. Unit L = wrist to middle tip.
  // o: x, y, angle (deg), L, side, f: {i,m,r,l}: [fold 0..1 (0 straight, 1 tucked under), splay deg], thumb: [angle deg, reach 0..1],
  //    arm (forearm length in L), armW [wristHalf, elbowHalf], palmW (scale of the palm's width).
  const TOPF = {
    i: { y: -0.142, len: 0.42, w: 0.061, a: -3 }, m: { y: -0.047, len: 0.47, w: 0.063, a: -1 },
    r: { y: 0.048, len: 0.44, w: 0.059, a: 2 }, l: { y: 0.137, len: 0.355, w: 0.051, a: 5 },
  };
  // one finger seen from its back: tapered, very slightly curved, a rounded tip
  function digit(b, a, len, w, fold, curve) {
    const tip = [b[0] + Math.cos(a) * len, b[1] + Math.sin(a) * len], n = [-Math.sin(a), Math.cos(a)], c = (curve || 0) * len;
    const pts = bez(b, [b[0] + Math.cos(a) * len * 0.35 + n[0] * c, b[1] + Math.sin(a) * len * 0.35 + n[1] * c],
      [b[0] + Math.cos(a) * len * 0.7 + n[0] * c, b[1] + Math.sin(a) * len * 0.7 + n[1] * c], tip, 14);
    const tp = 0.2 * (1 - fold);   // a curled finger is blunt: seen from above it is its knuckle
    return { sh: strand(pts, t => w * (1 - tp * t + 0.04 * fold) * (t > 0.85 ? Math.sqrt(Math.max(0.05, 1 - Math.pow((t - 0.85) / 0.15, 2) * 0.55)) : 1), { round: [true, true] }), tip };
  }
  function handTop(o) {
    const L = o.L || 300, sd = o.side === -1 ? -1 : 1, ang = rad(o.angle || 0), X = o.x || 0, Y = o.y || 0, pw = o.palmW || 1;
    const f = Object.assign({ i: [0.1, 0], m: [0.12, 0], r: [0.14, 0], l: [0.16, 0] }, o.f || {});
    const th = o.thumb || [-38, 0.9, 10];
    const sh = {}, tips = {}, py = v => v * pw;
    // palm: narrow at the wrist, widest across the knuckles; the heel of the thumb bulges on its side
    sh.palm = blob([[0, py(-0.14)], [0.16, py(-0.19)], [0.33, py(-0.2)], [0.47, py(-0.185)], [0.52, py(-0.1)], [0.53, 0], [0.515, py(0.1)],
      [0.48, py(0.17)], [0.36, py(0.18)], [0.18, py(0.16)], [0, py(0.13)]], 6);
    ['l', 'r', 'm', 'i'].forEach(k => {
      const F = TOPF[k], fold = f[k][0], len = F.len * (1 - 0.88 * fold) - 0.025 * fold, a = rad(F.a + f[k][1]);
      const b = [0.45 + (k === 'm' ? 0.03 : k === 'l' ? -0.035 : 0.012), py(F.y)];
      const d = digit(b, a, len + 0.05, F.w, fold, (k === 'i' ? -0.02 : 0.02) + (f[k][2] || 0)); sh[k] = d.sh; tips[k] = d.tip;
    });
    { // the thumb, joined to the palm by its web
      const a = rad(th[0]), r0 = [0.1, py(-0.12)], l1 = 0.19 * th[1] + 0.06, l2 = 0.16 * th[1] + 0.05, a2 = a + rad(th[2] == null ? 10 : th[2]);
      const k1 = [r0[0] + Math.cos(a) * l1, r0[1] + Math.sin(a) * l1], k2 = [k1[0] + Math.cos(a2) * l2, k1[1] + Math.sin(a2) * l2];
      const c = S(); cap(c, r0[0], r0[1], 0.078, k1[0], k1[1], 0.064); cap(c, k1[0], k1[1], 0.062, k2[0], k2[1], 0.048);
      c.poly([[r0[0], r0[1]], [k1[0], k1[1]], [0.4, py(-0.15)], [0.3, py(-0.12)]]);   // the web
      sh.thumb = c; tips.t = k2;
    }
    const ca = Math.cos(ang), sa = Math.sin(ang), M = [ca * L, sa * L, -sa * L * sd, ca * L * sd, X, Y];
    const tw = q => q.transform(M), P2 = p => [M[0] * p[0] + M[2] * p[1] + M[4], M[1] * p[0] + M[3] * p[1] + M[5]];
    const armLen = (o.arm == null ? 1.2 : o.arm) * L, aw = o.armW || [0.125, 0.155];
    const arm = armLen > 0 ? limb(X - ca * armLen, Y - sa * armLen, aw[1] * L, X, Y, aw[0] * L, (o.armBow || 0) * L * sd) : S();
    const parts = { arm }; ['palm', 'thumb', 'i', 'm', 'r', 'l'].forEach(k => parts[k] = tw(sh[k]));
    const all = S(); ['arm', 'palm', 'l', 'r', 'm', 'i', 'thumb'].forEach(k => all.add(parts[k]));
    const T = {}; Object.keys(tips).forEach(k => T[k] = P2(tips[k]));
    return { all, parts, L, tips: T, P: P2, M };
  }
  // Build a hand (fn = handTop or hand) so that digit `key`'s tip lands exactly on target [x, y].
  function handAt(fn, o, key, target) {
    const h0 = fn(Object.assign({}, o, { x: 0, y: 0 })), t = h0.tips[key];
    return fn(Object.assign({}, o, { x: target[0] - t[0], y: target[1] - t[1] }));
  }
  // ---------- MUFFINS ----------
  // A ginger cat in profile, facing +x. Unit = his sitting height (ground to ear tips); ground at y = 0. Poses: 'sit', 'dig'.
  function cat(o) {
    const s = o.s || 300, X = o.x || 0, Y = o.y || 0, fx = o.facing === -1 ? -1 : 1;
    const T = sh => sh.transform([s * fx, 0, 0, s, X, Y]);
    const sh = S(), pose = o.pose || 'sit';
    if (pose === 'sit') {
      // back: neck, shoulder, a long convex fall to the haunch; chest; belly tucked between foreleg and haunch
      sh.add(blob([[-0.03, -0.74], [-0.1, -0.64], [-0.2, -0.53], [-0.31, -0.4], [-0.41, -0.26], [-0.45, -0.13], [-0.42, -0.03],
        [-0.3, 0.0], [-0.13, 0.0], [-0.04, -0.06], [0.03, -0.13], [0.07, -0.3], [0.12, -0.46], [0.13, -0.6], [0.09, -0.7]], 8));
      cap(sh, 0.085, -0.36, 0.052, 0.098, -0.02, 0.04);                       // near foreleg
      sh.add(blob([[0.06, -0.04], [0.12, -0.055], [0.175, -0.035], [0.18, 0.0], [0.06, 0.0]], 5));   // near forepaw
      // head: round skull, short muzzle, soft chin
      sh.add(blob([[-0.06, -0.8], [-0.02, -0.885], [0.06, -0.925], [0.15, -0.91], [0.215, -0.86], [0.255, -0.8], [0.25, -0.765],
        [0.2, -0.735], [0.12, -0.705], [0.04, -0.7], [-0.03, -0.73]], 6));
      sh.poly(spline([[-0.035, -0.84], [-0.02, -1.0], [0.07, -0.905]], 3));    // far ear
      sh.poly(spline([[0.06, -0.9], [0.15, -1.005], [0.195, -0.875]], 3));     // near ear
      // tail: from under the haunch, forward along the floor round the paws, tip lifting
      sh.add(strand(spline([[-0.36, -0.035], [-0.2, -0.018], [0.02, -0.018], [0.2, -0.026], [0.28, -0.06], [0.3, -0.12]], 6),
        t => 0.036 - 0.01 * t, { round: [true, true] }));
    } else {
      // dig: frozen mid-scratch. Haunches up, shoulders down, head low over the hole with the ears pricked; the near forepaw
      // lifted and curled, stopped in the air above the earth; the tail up in a hook.
      sh.add(blob([[-0.44, -0.53], [-0.3, -0.54], [-0.16, -0.5], [-0.02, -0.43], [0.1, -0.39], [0.17, -0.33], [0.18, -0.25],
        [0.12, -0.19], [-0.02, -0.2], [-0.2, -0.22], [-0.32, -0.2], [-0.47, -0.27], [-0.53, -0.38], [-0.51, -0.48]], 8));
      cap(sh, -0.41, -0.33, 0.08, -0.49, -0.11, 0.034); cap(sh, -0.49, -0.11, 0.032, -0.43, -0.012, 0.026);   // near hind leg
      sh.add(blob([[-0.49, -0.035], [-0.39, -0.04], [-0.34, -0.012], [-0.35, 0.0], [-0.49, 0.0]], 5));
      cap(sh, -0.3, -0.26, 0.05, -0.37, -0.1, 0.028); cap(sh, -0.37, -0.1, 0.026, -0.3, -0.01, 0.022);       // far hind leg
      sh.add(blob([[-0.35, -0.03], [-0.26, -0.032], [-0.23, 0.0], [-0.35, 0.0]], 4));
      cap(sh, 0.08, -0.28, 0.046, 0.1, -0.02, 0.03);                          // far foreleg, planted
      sh.add(blob([[0.06, -0.035], [0.15, -0.04], [0.18, -0.008], [0.17, 0.0], [0.06, 0.0]], 5));
      cap(sh, 0.13, -0.3, 0.046, 0.25, -0.17, 0.032); cap(sh, 0.25, -0.17, 0.03, 0.33, -0.14, 0.026);    // near foreleg, raised
      sh.add(blob([[0.31, -0.16], [0.36, -0.16], [0.385, -0.12], [0.37, -0.085], [0.335, -0.095], [0.315, -0.125]], 5)); // paw, curled
      // head, round, short-muzzled, lowered to look into the hole
      sh.add(blob([[0.155, -0.37], [0.195, -0.425], [0.265, -0.44], [0.32, -0.405], [0.35, -0.35], [0.368, -0.31], [0.345, -0.278],
        [0.3, -0.262], [0.23, -0.268], [0.17, -0.3]], 6));
      sh.poly(spline([[0.17, -0.405], [0.168, -0.515], [0.24, -0.435]], 3));   // far ear
      sh.poly(spline([[0.232, -0.437], [0.28, -0.54], [0.318, -0.41]], 3));    // near ear
      // tail: up off the rump in a hook
      sh.add(strand(spline([[-0.5, -0.46], [-0.6, -0.52], [-0.66, -0.62], [-0.665, -0.74], [-0.62, -0.82], [-0.56, -0.835]], 6),
        t => 0.038 - 0.012 * t, { round: [true, true] }));
    }
    return T(sh);
  }

  // ---------- THE BONES ----------
  // A small child's forearm and hand, seen flat like the hands: radius and ulna, a few round carpals, five metacarpals,
  // the finger bones in short segments, every growth cap a separate small disc. Small, pale, apart: at first glance roots
  // and pebbles. Local: wrist at (0,0), fingers along +x, thumb on -y when side = +1; unit L = wrist to middle fingertip.
  function bones(o) {
    const L = o.L || 240, sd = o.side === -1 ? -1 : 1, ang = rad(o.angle || 0), rnd = OTM.rng(o.seed || 9), j = k => (rnd() - 0.5) * k;
    const all = S();
    const bone = (x0, y0, x1, y1, r0, r1, rm, bw) => {   // a shaft with rounded, slightly swollen ends; bw bows it
      const n = 12, pts = [], l = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / l, ny = (x1 - x0) / l;
      for (let i = 0; i <= n; i++) { const t = i / n, b = (bw || 0) * Math.sin(Math.PI * t); pts.push([x0 + (x1 - x0) * t + nx * b, y0 + (y1 - y0) * t + ny * b]); }
      all.add(strand(pts, t => { const e0 = Math.max(0, 1 - t / 0.3), e1 = Math.max(0, 1 - (1 - t) / 0.3); return rm + (r0 - rm) * e0 * e0 + (r1 - rm) * e1 * e1; }, { round: [true, true] }));
    };
    const disc = (x, y, rx, ry, a) => all.add(S().ellipse(x, y, rx, ry, a || 0));
    // forearm: radius (thumb side) and ulna, a little apart; a growth cap at each end
    bone(-0.96, -0.1, -0.1, -0.08, 0.05, 0.062, 0.032, 0.03); disc(-0.035, -0.083, 0.026, 0.056, 0.05); disc(-1.02, -0.1, 0.024, 0.044);
    bone(-1.02, 0.1, -0.13, 0.078, 0.052, 0.048, 0.03, -0.02); disc(-0.072, 0.08, 0.024, 0.042, -0.05); disc(-1.08, 0.1, 0.022, 0.04);
    // carpals: a handful of round pebbles
    [[0.04, 0.035, 0.045], [0.05, -0.045, 0.038], [0.112, -0.004, 0.034], [0.104, 0.075, 0.03], [0.0, -0.105, 0.026]]
      .forEach(([x, y, r]) => disc(x + j(0.012), y + j(0.012), r, r * (0.82 + rnd() * 0.25), rnd() * 3));
    // metacarpals and fingers, fanned like a hand at rest: [base, head, phalanx lengths]; thumb first
    const D = [
      { b: [0.1, -0.15], h: [0.225, -0.24], ph: [0.11, 0.075], r: 0.046, cap0: true },
      { b: [0.2, -0.09], h: [0.41, -0.148], ph: [0.13, 0.085, 0.06], r: 0.044 },
      { b: [0.21, -0.025], h: [0.435, -0.04], ph: [0.145, 0.095, 0.065], r: 0.045 },
      { b: [0.205, 0.042], h: [0.41, 0.08], ph: [0.13, 0.09, 0.06], r: 0.042 },
      { b: [0.185, 0.1], h: [0.36, 0.158], ph: [0.105, 0.072, 0.054], r: 0.038 },
    ];
    D.forEach((d, i) => {
      const dx = d.h[0] - d.b[0], dy = d.h[1] - d.b[1], l = Math.hypot(dx, dy), ux = dx / l, uy = dy / l, gap = 0.05;
      if (d.cap0) { disc(d.b[0] - ux * 0.03, d.b[1] - uy * 0.03, d.r * 0.55, d.r * 0.85, Math.atan2(uy, ux)); bone(d.b[0] + ux * 0.012, d.b[1] + uy * 0.012, d.h[0], d.h[1], d.r, d.r * 1.04, d.r * 0.72); }
      else { bone(d.b[0], d.b[1], d.h[0] - ux * gap, d.h[1] - uy * gap, d.r, d.r * 0.95, d.r * 0.7); disc(d.h[0] + ux * 0.004, d.h[1] + uy * 0.004, d.r * 0.8, d.r * 0.95, Math.atan2(uy, ux)); }
      let p = [d.h[0] + ux * (gap + 0.02), d.h[1] + uy * (gap + 0.02)], a = Math.atan2(uy, ux) + rad(j(5));
      d.ph.forEach((pl, k) => {
        const q = [p[0] + Math.cos(a) * pl, p[1] + Math.sin(a) * pl], r0 = d.r * (0.9 - 0.11 * k), r1 = r0 * (k === d.ph.length - 1 ? 0.74 : 0.9);
        bone(p[0], p[1], q[0], q[1], r0, r1, r0 * 0.8);
        p = [q[0] + Math.cos(a) * gap, q[1] + Math.sin(a) * gap]; a += rad(o.curl == null ? 7 : o.curl) * [1.2, 0.6, 0, -0.5, -0.8][i] + rad(j(5));
      });
    });
    const ca = Math.cos(ang), sa = Math.sin(ang), M = [ca * L, sa * L, -sa * L * sd, ca * L * sd, o.x || 0, o.y || 0];
    return { all: all.transform(M) };
  }

  // ---------- ICON 3: THE MARIGOLD ----------
  // A pom-pom of ruffles: a scalloped head with an inner ruffle set off by a cut of the ground colour, and a button at the
  // centre. In a bed they rise out of a low mound of feathery leaves.
  function marigold(o) {
    const x = o.x, y = o.y, r = o.r, rnd = OTM.rng(o.seed || 3), turn = rnd() * 6.28;
    const ruff = (rr, n, br) => { const sh = S().circle(x, y, rr * 0.8); for (let k = 0; k < n; k++) { const a = turn + (k + rnd() * 0.25) / n * Math.PI * 2; sh.circle(x + Math.cos(a) * rr * 0.76, y + Math.sin(a) * rr * 0.76 * (o.sy || 1), rr * br * (0.9 + rnd() * 0.2)); } return sh; };
    return { outer: ruff(r, 13, 0.27), inner: ruff(r * 0.56, 9, 0.3), eye: S().circle(x, y, r * 0.2) };
  }
  function drawMarigold(g, o) {
    const m = marigold(o), e = { amp: o.amp == null ? 0.8 : o.amp, wl: 50, seed: o.seed || 3, rough: 0.2 }, col = o.color || P.amber;
    paint(g, m.outer, col, e);
    if (o.r > 14) paint(g, m.inner, col, Object.assign({ gap: Math.max(1.6, o.r * 0.07), ground: o.ground }, e));
    if (o.r > 30) paint(g, m.eye, col, Object.assign({ gap: Math.max(1.6, o.r * 0.06), ground: o.ground }, e));
  }
  // A bed of marigolds along a ground line y0 from x0 to x1: a mound of cut leaves, heads standing out of it.
  function drawBed(g, o) {
    const rnd = OTM.rng(o.seed || 21), x0 = o.x0, x1 = o.x1, y0 = o.y, hh = o.h || 40, col = o.color || P.amber;
    const top = []; const n = Math.round((x1 - x0) / (hh * 0.32));
    for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, u = i / n, env = Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.02)) ** 0.5;
      top.push([x, y0 - hh * env * (0.62 + 0.38 * (i % 2 ? rnd() * 0.5 : 0.8 + rnd() * 0.2))]); }
    const leaves = S().poly([[x0, y0 + 2]].concat(top).concat([[x1, y0 + 2]]));
    paint(g, leaves, col, { amp: 0.8, wl: 40, seed: o.seed || 21, rough: 0.3 });
    (o.heads || []).forEach((q, i) => {   // [x, height above ground, r]
      const st = strand([[q[0], y0 - hh * 0.4], [q[0] + (q[3] || 0), y0 - q[1]]], Math.max(1.6, q[2] * 0.12));
      paint(g, st, col, { amp: 0.4, seed: 70 + i });
      drawMarigold(g, { x: q[0] + (q[3] || 0), y: y0 - q[1], r: q[2], seed: (o.seed || 21) + i * 7, ground: o.ground, color: col });
    });
  }

  // ---------- flame and tape ----------
  // A flame-shaped tongue: base from b0 to b1, swelling by sw, tapering to tip. The scorch is one in ink; the fire is
  // stacks of them in amber and cream.
  function tongue(b0, b1, tip, sw) {
    const m = [(b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2], up = [tip[0] - m[0], tip[1] - m[1]];
    return S().poly(bez(b1, [b1[0] + sw + up[0] * 0.3, b1[1] + up[1] * 0.35], [tip[0] + 10, tip[1] - up[1] * 0.25], tip, 16)
      .concat(bez(tip, [tip[0] - 6, tip[1] - up[1] * 0.3], [b0[0] - sw + up[0] * 0.25, b0[1] + up[1] * 0.4], b0, 16)));
  }
  // A strip of tape centred at (cx, cy), at ang degrees, len long, w wide, with torn ends.
  function tape(cx, cy, ang, len, w, seed) {
    const r = OTM.rng(seed || 3), a = rad(ang), u = [Math.cos(a), Math.sin(a)], n = [-u[1], u[0]];
    const end = s => { const pts = []; for (let k = 0; k <= 5; k++) { const t = k / 5 - 0.5, jt = (r() - 0.5) * 12 + (k % 2 ? 6 : -4);
      pts.push([cx + u[0] * (s * len / 2 + jt * s) + n[0] * t * w, cy + u[1] * (s * len / 2 + jt * s) + n[1] * t * w]); } return pts; };
    return S().poly(end(1).concat(end(-1).reverse()));
  }

  // ---------- words ----------
  function subtitle(g, str, o) {
    o = o || {};
    return OTM.text(g, str, o.x || W / 2, o.y || H - 70, { family: 'Libre Franklin', weight: o.weight || 500, size: o.size || 46, color: o.color || P.cream, tracking: o.tracking == null ? 1 : o.tracking, align: 'center' });
  }

  global.LC = { P, rad, bez, spline, blob, cap, arcPts, strand, limb, person, warp, paint, band, vignette, knot, drawKnot, KNOT, handTop, handAt, TOPF, cat, bones, marigold, drawMarigold, drawBed, tongue, tape, subtitle };
})(window);
