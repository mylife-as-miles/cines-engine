/* I DON'T HATE RENEE - look B, "Dusk to Ash" (the colour-script reading).
   Flat fields, no outlines, shadow as a flat shape, one soft vignette, hand-cut living edges.
   Needs kit/otm.js (shape builder, seeded noise). Everything here is deterministic.

   LB.P                      the film's colours (one family per time of night)
   LB.spline(pts, closed)    Catmull-Rom polyline through points
   LB.band(pts, w, o)        a line with width as a filled Shape (ribbon, cord, limb, stem, seam)
   LB.blob(pts)              a closed smooth Shape through points
   LB.cut(shape, amp, seed)  Path2D with the living edge (slow wobble, like a shape cut by hand)
   LB.fill(g, shape, color, amp, seed)
   LB.fields(g, [[y, color], ...])   horizontal bands, top to bottom
   LB.oval(g, x, y, rx, ry, color)   the flat one-tone shadow
   LB.seam(g, pts, w, color)         an inner line, as the reference's ball has seams
   LB.vignette(ctx, k)       the only gradient: corners darker, each field keeps its hue
   LB.knot(g, x, y, s, o)    Mom's double-loop knot (the same shape every time it appears)
   LB.marigold(g, x, y, r, o)  one flower head;  LB.plant(g, x, y, h, o)  stem, leaves and head;  LB.foliage(...)  the bed
   LB.limb / LB.hand / LB.head   the people;  LB.subtitle(g, str)  the narrator's words
*/
(function (global) {
  'use strict';
  const O = global.OTM, W = O.W, H = O.H, S = O.S;

  // ---------- the colour script ----------
  const P = {
    // dusk: the warm colour and its shade, the family's cream, the window's blue
    amber: '#E1AC3C', ember: '#CD7D10', cream: '#F6EBD3',
    blue: '#0F327C', night: '#081B4F', haze: '#2F5DB5',
    // the two colours that never change field: the ribbon and (with amber) the marigold
    red: '#D8352A', redFaded: '#C4503F',
    // skin (the cat is ember, the marigold's shade)
    umber: '#7C4527',
    // dawn: everything else is ash (the bones and the last subtitle take the sky's pale; ashLight is for the dawn street)
    dawn: '#C9D6E1', ashLight: '#A2A8AF', ash: '#62666E', char: '#25282E',
  };

  // ---------- geometry ----------
  function spline(pts, closed, step) {
    step = step || 6; const n = pts.length, out = [];
    const at = i => closed ? pts[(i % n + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
    const segs = closed ? n : n - 1;
    for (let i = 0; i < segs; i++) {
      const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
      const k = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
      for (let j = 0; j < k; j++) {
        const t = j / k, t2 = t * t, t3 = t2 * t;
        out.push([0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
          0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)]);
      }
    }
    if (!closed) out.push(pts[n - 1].slice());
    return out;
  }
  // a smooth closed shape through points
  function blob(pts, step) { return S().poly(spline(pts, true, step)); }

  // a line with width. w: number | [w0, w1] | fn(t). o.smooth: pass the points through a spline first.
  // o.cap: 'round' (default) | 'flat';  o.skew: slant of the end cut in px (a ribbon's diagonal end)
  function band(pts, w, o) {
    o = o || {}; if (o.smooth !== false) pts = spline(pts, false, o.step || 5);
    const n = pts.length; let len = 0; const acc = [0];
    for (let i = 1; i < n; i++) { len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); acc.push(len); }
    const wf = typeof w === 'function' ? w : Array.isArray(w) ? (t => w[0] + (w[1] - w[0]) * t) : (() => w);
    const L = [], R = [];
    for (let i = 0; i < n; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
      let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
      const t = len ? acc[i] / len : 0, h = wf(t) / 2;
      let sk = 0; if (o.skew && i === n - 1) sk = o.skew;
      L.push([pts[i][0] - ty * h + tx * sk, pts[i][1] + tx * h + ty * sk]);
      R.push([pts[i][0] + ty * h - tx * sk, pts[i][1] - tx * h - ty * sk]);
    }
    const poly = L.slice();
    if (o.cap !== 'flat' && !o.skew) {       // round end cap
      const e = pts[n - 1], p = pts[n - 2] || e, a0 = Math.atan2(e[1] - p[1], e[0] - p[0]), h = wf(1) / 2;
      for (let k = 1; k < 8; k++) { const a = a0 + Math.PI / 2 - Math.PI * k / 8; poly.push([e[0] + Math.cos(a) * h, e[1] + Math.sin(a) * h]); }
    }
    for (let i = n - 1; i >= 0; i--) poly.push(R[i]);
    if (o.cap !== 'flat' && o.capStart !== 'flat') {   // round start cap
      const e = pts[0], p = pts[1] || e, a0 = Math.atan2(e[1] - p[1], e[0] - p[0]), h = wf(0) / 2;
      for (let k = 1; k < 8; k++) { const a = a0 + Math.PI / 2 - Math.PI * k / 8; poly.push([e[0] + Math.cos(a) * h, e[1] + Math.sin(a) * h]); }
    }
    return S().poly(poly);
  }

  // ---------- the living edge ----------
  // The reference's shapes are clean but not mechanical: a slow wobble of a pixel or two, never a torn edge.
  // Noise is sampled by position, so two shapes that share an edge wobble together and stay shut.
  function cut(shape, amp, seed) {
    amp = amp == null ? 1.3 : amp; seed = seed == null ? 11 : seed;
    const out = new Path2D();
    shape.polys.forEach(poly => {
      if (poly.length < 3) return;
      let pts = O.resample(poly, 6);
      let area = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; area += a[0] * b[1] - b[0] * a[1]; }
      if (area < 0) pts.reverse();
      const n = pts.length;
      for (let i = 0; i < n; i++) {
        const a = pts[(i - 2 + n) % n], b = pts[(i + 2) % n], p = pts[i];
        let nx = b[1] - a[1], ny = -(b[0] - a[0]); const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
        const k = amp ? (O.vnoise(p[0] * 0.012, p[1] * 0.012, seed) * 2 - 1) * amp + (O.vnoise(p[0] * 0.05, p[1] * 0.05, seed + 31) * 2 - 1) * amp * 0.4 : 0;
        const x = p[0] + nx * k, y = p[1] + ny * k;
        if (i) out.lineTo(x, y); else out.moveTo(x, y);
      }
      out.closePath();
    });
    return out;
  }
  function fill(g, shape, color, amp, seed) { g.fillStyle = color; g.fill(cut(shape, amp, seed)); return shape; }

  // horizontal fields, top to bottom: [[yTop, color], ...]. Their edges wobble a little, like the court line.
  function fields(g, list, amp) {
    list.forEach((f, i) => {
      const y0 = f[0], y1 = i + 1 < list.length ? list[i + 1][0] : H;
      const top = i === 0 ? -40 : y0;
      fill(g, S().rect(-40, top, W + 80, (i + 1 < list.length ? y1 + 3 : H + 40) - top), f[1], amp == null ? 0.9 : amp, 5);
    });
  }
  function oval(g, x, y, rx, ry, color, rot, seed) { return fill(g, S().ellipse(x, y, rx, ry, rot || 0), color, 2.2, seed || 3); }
  function seam(g, pts, w, color, o) { return fill(g, band(pts, w, o), color, 0.7, 19); }

  // the only gradient in the film: soft-light black, nothing at the centre, about 0.45 at the corners
  // (fitted to the reference: blue #0F327C -> #071F61, amber #E1AC3C -> #D6962F; each field keeps its hue)
  function vignette(ctx, k) {
    k = k == null ? 1 : k;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.translate(W / 2, H / 2); ctx.scale(W / 2, H / 2);
    const gr = ctx.createRadialGradient(0, 0, 0.3, 0, 0, 1.4142);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.45, 'rgba(0,0,0,' + 0.12 * k + ')'); gr.addColorStop(1, 'rgba(0,0,0,' + 0.46 * k + ')');
    ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = gr; ctx.fillRect(-1, -1, 2, 2);
    ctx.restore();
  }

  // ---------- the knot ----------
  // Mom's double-loop knot: two loops standing in a V from one small knot, like a seedling's first two leaves,
  // and two tails cut on the slant. s = the length of a loop in px. It is the same drawing at dusk and at dawn.
  // o: {color, rot, tails: [[angle, len], [angle, len]], band: half-length of the band that goes round the wrist (0 = none), wrap: its angle}
  function knotShapes(s, o) {
    o = o || {}; const hw = (o.thick || 0.125) * s;
    const loop = (ang, len, fat) => {
      const c = Math.cos(ang), n = Math.sin(ang), q = (u, v) => [u * len * c - v * len * n, u * len * n + v * len * c];
      return band([q(0, 0), q(0.26, -0.17 * fat), q(0.66, -0.3 * fat), q(0.97, -0.1 * fat), q(0.97, 0.12 * fat), q(0.68, 0.28 * fat), q(0.28, 0.15 * fat), q(0, 0)], hw, { step: 4 });
    };
    const tail = (ang, len, bend, skew) => {
      const c = Math.cos(ang), n = Math.sin(ang), q = (u, v) => [u * len * c - v * len * n, u * len * n + v * len * c];
      return band([q(0, 0), q(0.35, bend * 0.6), q(0.7, bend), q(1, bend * 0.55)], hw, { skew: skew, capStart: 'round' });
    };
    const up = -Math.PI / 2;
    const tails = o.tails || [[up + 2.05, 0.78, 0.1, 0.05], [up - 2.3, 0.6, -0.12, -0.05]];
    return {
      loops: [loop(up - 0.56, s * 1.0, 1.0), loop(up + 0.5, s * 0.92, 1.06)],
      tails: tails.map(t => tail(t[0], t[1] * s, t[2] == null ? 0.1 : t[2], (t[3] == null ? 0.05 : t[3]) * s)),
      nub: blob([[-0.15 * s, -0.02 * s], [-0.02 * s, -0.13 * s], [0.14 * s, -0.03 * s], [0.03 * s, 0.12 * s]], 3),
    };
  }
  function knot(g, x, y, s, o) {
    o = o || {}; const k = knotShapes(s, o), rot = o.rot || 0, col = o.color || P.red;
    const put = sh => sh.rotate(rot).translate(x, y);
    k.tails.forEach((t, i) => fill(g, put(t), col, 0.6, 40 + i));
    k.loops.forEach((l, i) => fill(g, put(l), col, 0.6, 50 + i));
    fill(g, put(k.nub), col, 0.5, 60);
    return k;
  }

  // ---------- the marigold ----------
  // A ruffled head: scalloped rings of amber and its shade, one inside the other. The only warm thing left at dawn.
  function ruff(r, n, depth, seed, rot) {
    const pts = [], m = n * 12;
    for (let i = 0; i < m; i++) {
      const a = i / m * Math.PI * 2 + (rot || 0);
      const k = 1 - depth * (1 - Math.pow(Math.abs(Math.sin(n * a / 2)), 0.55)) + (O.vnoise(Math.cos(a) * 1.7 + 5, Math.sin(a) * 1.7 + 5, seed) - 0.5) * 0.09;
      pts.push([Math.cos(a) * r * k, Math.sin(a) * r * k]);
    }
    return S().poly(pts);
  }
  // o: {color, coreColor, seed, rings (1..3; small flowers need fewer)}
  function marigold(g, x, y, r, o) {
    o = o || {}; const seed = o.seed || 1, rings = o.rings || 3, A = o.color || P.amber, B = o.coreColor || P.ember;
    fill(g, ruff(r, 12, 0.15, seed, seed * 0.7).translate(x, y), A, 0.7, seed);
    if (rings > 1) fill(g, ruff(r * 0.68, 9, 0.17, seed + 9, seed * 1.3).translate(x - r * 0.02, y + r * 0.03), B, 0.5, seed + 2);
    if (rings > 2) fill(g, ruff(r * 0.36, 6, 0.2, seed + 5, seed * 2.1).translate(x + r * 0.01, y + r * 0.02), A, 0.4, seed + 3);
  }
  // one leaflet: a slim almond from (x, y), length L, pointing along a
  function almond(x, y, L, a, fat) {
    const c = Math.cos(a), s = Math.sin(a), w = L * (fat || 0.2), q = (u, v) => [x + u * c - v * s, y + u * s + v * c];
    return S().M(...q(0, 0)).C(...q(L * 0.25, -w), ...q(L * 0.7, -w * 0.9), ...q(L, 0)).C(...q(L * 0.7, w * 0.9), ...q(L * 0.25, w), ...q(0, 0)).Z();
  }
  // a marigold leaf: a rib with pairs of leaflets (deeply cut, as the real ones are, but cut with round scissors)
  function leafShape(x, y, L, a) {
    const c = Math.cos(a), s = Math.sin(a), q = (u, v) => [x + u * c - v * s, y + u * s + v * c], sh = S();
    sh.add(band([q(0, 0), q(L * 0.5, -L * 0.03), q(L * 0.9, 0)], [L * 0.07, L * 0.04], { smooth: false }));
    for (let i = 0; i < 3; i++) { const u = L * (0.16 + i * 0.24), l = L * (0.42 - i * 0.07); [-1, 1].forEach(sd => sh.add(almond(...q(u, 0), l, a + sd * 0.95, 0.24))); }
    sh.add(almond(...q(L * 0.78, 0), L * 0.36, a, 0.26));
    return sh;
  }
  function leaf(g, x, y, L, a, col, seed) { return fill(g, leafShape(x, y, L, a), col, 0.4, seed); }
  // a whole plant: the stem rises from (x, y) to the head, leaves low on it. o: {r, lean, seed, stem, leaves, color, coreColor, rings}
  function plant(g, x, y, h, o) {
    o = o || {}; const col = o.stem || P.char, r = o.r || h * 0.25, lean = o.lean || 0, seed = o.seed || 1, rnd = O.rng('plant' + seed);
    const top = [x + lean, y - h], mid = [x + lean * 0.25, y - h * 0.5];
    fill(g, band([[x, y + 4], mid, top], [r * 0.2, r * 0.14]), col, 0.6, seed);
    const leaves = o.leaves == null ? 3 : o.leaves;
    for (let i = 0; i < leaves; i++) {
      const t = 0.14 + 0.42 * (i / Math.max(1, leaves - 1)) + (rnd() - 0.5) * 0.05, side = (i + seed) % 2 ? 1 : -1;
      leaf(g, x + lean * t * t, y - h * t, r * (1.55 - 0.5 * t) * (0.9 + rnd() * 0.25), -Math.PI / 2 + side * (0.9 + rnd() * 0.3), col, seed + i);
    }
    // the calyx: the small cup the head sits in
    fill(g, blob([[top[0] - r * 0.4, top[1] - r * 0.12], [top[0] + r * 0.4, top[1] - r * 0.12], [top[0] + r * 0.2, top[1] + r * 0.4], [top[0] - r * 0.2, top[1] + r * 0.4]], 3), col, 0.5, seed);
    marigold(g, top[0], top[1] - r * 0.74, r, { seed: seed, color: o.color, coreColor: o.coreColor, rings: o.rings });
    return { head: [top[0], top[1] - r * 0.74], r: r };
  }
  // the bed's low foliage: one flat band with a leafy top edge, from x0 to x1, standing h above y
  function foliage(g, x0, x1, y, h, col, seed) {
    const rnd = O.rng('bed' + seed), sh = S().poly([[x0 - 6, y + 8], [x0 + 34, y - h * 0.22], [x1 - 34, y - h * 0.22], [x1 + 6, y + 8]]);
    for (let x = x0; x <= x1; x += 30 + rnd() * 22) {
      const L = h * (0.62 + rnd() * 0.42), a = -Math.PI / 2 + (rnd() - 0.5) * 1.5;
      sh.add(leafShape(x, y - h * 0.18, L, a));
    }
    return fill(g, sh, col, 0.5, seed);
  }

  // ---------- people ----------
  // An arm or leg: a tapering band through its joints. pts = [shoulder, elbow, wrist], w = [w0, w1].
  function limb(pts, w) { return band(pts, w, { step: 6 }); }

  // A hand as one flat shape; the fingers are parted by seams, as the reference's ball is, never by outlines.
  // Local frame: wrist at 0,0, fingers along +x, length 1 (wrist to the tip of the middle finger), thumb on +y.
  //   'flat'   the back of a resting hand seen from above, fingers a little fanned      (Renee's, on the table)
  //   'pinch'  fingers together and bent, the thumb come up to meet them at (0.93, 0.07) (Mom's, at the ribbon)
  // Returns {shape, seams: [[pts...]], at} in world space. o: {x, y, s, rot, flip}
  function hand(pose, o) {
    o = o || {}; const s = o.s || 100, rot = o.rot || 0, fy = o.flip ? -1 : 1;
    const c = Math.cos(rot), n = Math.sin(rot), T = p => [o.x + (p[0] * c - p[1] * fy * n) * s, o.y + (p[0] * n + p[1] * fy * c) * s];
    const sh = S(), seams = [];
    const cap = (a, b, r1, r2) => { const A = T(a), B = T(b); sh.capsule(A[0], A[1], r1 * s, B[0], B[1], r2 * s); };
    if (pose === 'flat') {
      sh.poly(spline([[-0.06, -0.2], [0.2, -0.25], [0.46, -0.26], [0.53, 0.0], [0.47, 0.23], [0.2, 0.24], [-0.06, 0.2]].map(T), true, 4));
      cap([0.42, -0.19], [0.79, -0.235], 0.058, 0.046);  // little finger
      cap([0.44, -0.075], [0.92, -0.1], 0.061, 0.049);   // ring
      cap([0.45, 0.045], [0.97, 0.035], 0.063, 0.051);   // middle
      cap([0.44, 0.16], [0.9, 0.175], 0.061, 0.049);     // fore
      cap([0.08, 0.17], [0.33, 0.35], 0.09, 0.062); cap([0.33, 0.35], [0.5, 0.385], 0.062, 0.05);   // thumb, lying a little apart
      seams.push([[0.5, -0.135], [0.79, -0.17]].map(T), [[0.51, -0.015], [0.88, -0.035]].map(T), [[0.5, 0.1], [0.86, 0.105]].map(T));
    } else {       // pinch
      sh.poly(spline([[-0.06, -0.2], [0.2, -0.27], [0.46, -0.27], [0.56, -0.06], [0.42, 0.2], [0.16, 0.25], [-0.06, 0.2]].map(T), true, 4));
      cap([0.42, -0.12], [0.72, -0.09], 0.15, 0.118); cap([0.72, -0.09], [0.9, 0.02], 0.118, 0.082);     // the fingers, together, bending down to the thumb
      cap([0.12, 0.13], [0.5, 0.235], 0.1, 0.074); cap([0.5, 0.235], [0.86, 0.105], 0.074, 0.056);       // the thumb, come up to meet them
      seams.push([[0.5, -0.17], [0.74, -0.14], [0.9, -0.03]].map(T), [[0.5, -0.06], [0.72, -0.035], [0.86, 0.04]].map(T));
    }
    return { shape: sh, seams: seams, at: T };
  }

  // A head in profile, facing +x (flip for -x): skull, brow, nose, lips and chin as one cut shape.
  // o: {x, y, s (about the head's height), rot (+ = chin down), flip, nose (0.56), chin (0.5)}
  // Returns {face, at} in world space; the hair is drawn by the frame (each character has their own).
  function head(o) {
    const s = o.s || 100, rot = o.rot || 0, f = o.flip ? -1 : 1, c = Math.cos(rot), n = Math.sin(rot), ns = o.nose || 0.56, ch = o.chin || 0.5;
    const T = p => [o.x + f * (p[0] * c - p[1] * n) * s, o.y + (p[0] * n + p[1] * c) * s];
    const face = S().poly(spline([[-0.1, -0.5], [0.22, -0.45], [0.4, -0.22], [0.43, -0.04], [ns, 0.12], [0.44, 0.17], [0.45, 0.25], [0.41, 0.3], [0.43, 0.37], [0.34, ch], [0.12, ch + 0.04], [-0.12, 0.4], [-0.4, 0.2], [-0.48, -0.1], [-0.38, -0.38]].map(T), true, 3));
    return { face: face, at: T };
  }

  // ---------- words ----------
  // The narrator's subtitle: plain, small, bottom centre, in the frame's palest colour. Nothing behind it.
  function subtitle(g, str, o) {
    o = o || {};
    return O.text(g, str, W / 2, o.y || H - 92, { family: 'Libre Franklin', weight: 500, size: o.size || 46, color: o.color || P.cream, align: 'center', tracking: 0.5 });
  }

  global.LB = { P, spline, blob, band, cut, fill, fields, oval, seam, vignette, knot, knotShapes, ruff, marigold, almond, leafShape, leaf, plant, foliage, limb, hand, head, subtitle };
})(window);
