/* zine_doodles.js : ZDOODLE, crude boiling ink doodles for the Zine Test look.
 *
 * Thick marker / brush-pen ink on photocopy paper, redrawn ("boiled") with a new
 * seed every 2 frames at 24 fps (boil step = Math.floor(t * 12)).
 *
 * Contract: plain script, one global, Canvas 2D, deterministic (no Math.random,
 * no wall clock). Everything is seeded; the boil is driven by opts.t (seconds).
 *
 * Engine
 *   ZDOODLE.stroke(g, points, {w, t, seed, wobble, taper, ink, dry, skip, blob, sharp, nib, rag, boil})
 *   ZDOODLE.fill(g, path, {t, seed, mode:'solid'|'marker'|'hatch'|'cross'|'scribble', ink, w, outline, angle, gap})
 *
 * Doodles: ZDOODLE.<name>(g, x, y, scale, {t, seed, ink, rot, ...})
 *   x, y is the centre; scale 1 is about 200 px across. Marker width follows
 *   scale^0.6, so small doodles read as drawn with the same fat pen.
 *   Common opts: t, seed, ink, paper (colour for "white-out" parts), rot (radians),
 *   w (pen width px), wobble (0..2), shake (0..2), boil (steps per second, 0 = frozen), alpha.
 *   ZDOODLE.draw(g, name, x, y, scale, opts)  dispatcher;  ZDOODLE.list  names;  ZDOODLE.variants
 */
(function (root) {
  'use strict';

  var Z = {};
  Z.INK = '#0d0c0b';
  Z.PAPER = '#eeebe3';
  Z.BOIL_FPS = 12;

  // ------------------------------------------------------------------ seeded randomness
  function hash() {
    var h = 2166136261 >>> 0;
    for (var i = 0; i < arguments.length; i++) {
      var v = arguments[i];
      if (typeof v === 'string') {
        for (var j = 0; j < v.length; j++) { h ^= v.charCodeAt(j); h = Math.imul(h, 16777619); }
      } else {
        v = (typeof v === 'number' && isFinite(v)) ? Math.round(v * 997) | 0 : 0;
        h ^= v; h = Math.imul(h, 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995);
      }
      h ^= h >>> 15;
    }
    return h >>> 0;
  }
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function rng() {
    var r = mulberry32(hash.apply(null, arguments));
    r.r = function (a, b) { return a + (b - a) * r(); };
    r.n = function () { return (r() + r() + r() - 1.5) * 1.15; };   // ~gaussian, sd ~0.57
    r.s = function () { return r() < 0.5 ? -1 : 1; };
    r.i = function (a, b) { return a + Math.floor(r() * (b - a + 1)); };
    r.c = function (p) { return r() < p; };
    r.pick = function (arr) { return arr[Math.floor(r() * arr.length)]; };
    return r;
  }
  function ih(a, b) {
    var h = Math.imul(a ^ 0x9E3779B9, 0x85EBCA6B) ^ Math.imul((b | 0) + 0x632BE5AB, 0xC2B2AE35);
    h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 12; h = Math.imul(h, 0x297A2D39); h ^= h >>> 15;
    return (h >>> 0) / 4294967296;
  }
  function vnoise(seed, x) {            // 1-D value noise in [-1, 1]
    var i = Math.floor(x), f = x - i, a = ih(seed, i), b = ih(seed, i + 1);
    f = f * f * (3 - 2 * f);
    return (a + (b - a) * f) * 2 - 1;
  }
  function boilStep(t, o) {
    var fps = (o && o.boil != null) ? o.boil : Z.BOIL_FPS;
    return fps > 0 ? Math.floor((t || 0) * fps + 1e-6) : 0;
  }
  function def(v, d) { return v == null ? d : v; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function sstep(a, b, x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function lerpP(a, b, u) { return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; }

  Z.rng = rng; Z.hash = hash; Z.boilStep = boilStep; Z.noise = vnoise;

  // ------------------------------------------------------------------ geometry
  function polyLen(P) { var L = 0; for (var i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return L; }
  function bbox(P) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (var i = 0; i < P.length; i++) { var p = P[i]; if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; }
    return { x0: x0, y0: y0, x1: x1, y1: y1, w: x1 - x0, h: y1 - y0, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
  }
  function resample(P, step, sharp) {
    var out = [], n = P.length, i, k;
    if (sharp) {
      for (i = 0; i < n - 1; i++) {
        var a = P[i], b = P[i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.ceil(d / step));
        for (k = 0; k < m; k++) out.push(lerpP(a, b, k / m));
      }
      out.push(P[n - 1].slice());
      // round the corners a little, like a felt tip does
      for (var pass = 0; pass < 2; pass++) {
        var q = out.map(function (p) { return p.slice(); });
        for (i = 1; i < out.length - 1; i++) { q[i][0] = out[i - 1][0] * 0.25 + out[i][0] * 0.5 + out[i + 1][0] * 0.25; q[i][1] = out[i - 1][1] * 0.25 + out[i][1] * 0.5 + out[i + 1][1] * 0.25; }
        out = q;
      }
      return out;
    }
    for (i = 0; i < n - 1; i++) {
      var p1 = P[i], p2 = P[i + 1];
      var p0 = i > 0 ? P[i - 1] : [2 * p1[0] - p2[0], 2 * p1[1] - p2[1]];
      var p3 = i + 2 < n ? P[i + 2] : [2 * p2[0] - p1[0], 2 * p2[1] - p1[1]];
      var seg = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), m2 = Math.max(1, Math.ceil(seg / step));
      for (k = 0; k < m2; k++) {
        var u = k / m2, u2 = u * u, u3 = u2 * u;
        out.push([
          0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * u + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3),
          0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * u + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
        ]);
      }
    }
    out.push(P[n - 1].slice());
    return out;
  }
  function normals(C) {
    var N = [], n = C.length;
    for (var i = 0; i < n; i++) {
      var a = C[Math.max(0, i - 1)], b = C[Math.min(n - 1, i + 1)];
      var dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
      N.push([-dy / l, dx / l]);
    }
    return N;
  }
  function arcLen(C) { var A = [0]; for (var i = 1; i < C.length; i++) A.push(A[i - 1] + Math.hypot(C[i][0] - C[i - 1][0], C[i][1] - C[i - 1][1])); return A; }

  // a closed rough polygon (subdivided, edge displaced) for fills
  function roughen(P, R, step, amp, seed, lump) {
    var out = [], n = P.length, s = 0;
    lump = lump || 0;
    var lumpL = Math.max(8, polyLen(P.concat([P[0]])) / 9);
    for (var i = 0; i < n; i++) {
      var a = P[i], b = P[(i + 1) % n], d = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.ceil(d / step));
      var nx = -(b[1] - a[1]) / (d || 1), ny = (b[0] - a[0]) / (d || 1);
      for (var k = 0; k < m; k++) {
        var p = lerpP(a, b, k / m); s += d / m;
        var off = amp * (0.7 * vnoise(seed, s / 9) + 0.3 * (R() * 2 - 1)) + lump * vnoise(seed + 5, s / lumpL);
        out.push([p[0] + nx * off, p[1] + ny * off]);
      }
    }
    return out;
  }
  function offsetPoly(P, d) {            // grow a closed polygon outward by d
    var n = P.length, A = 0, i;
    for (i = 0; i < n; i++) { var a = P[i], b = P[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; }
    var sg = A > 0 ? -1 : 1, out = [];
    for (i = 0; i < n; i++) {
      var p0 = P[(i - 1 + n) % n], p1 = P[i], p2 = P[(i + 1) % n];
      var e1 = [p1[0] - p0[0], p1[1] - p0[1]], e2 = [p2[0] - p1[0], p2[1] - p1[1]];
      var l1 = Math.hypot(e1[0], e1[1]) || 1, l2 = Math.hypot(e2[0], e2[1]) || 1;
      var nx = (e1[1] / l1 + e2[1] / l2), ny = -(e1[0] / l1 + e2[0] / l2), nl = Math.hypot(nx, ny) || 1;
      out.push([p1[0] - sg * nx / nl * d, p1[1] - sg * ny / nl * d]);
    }
    return out;
  }
  function pathPoly(g, P) { g.moveTo(P[0][0], P[0][1]); for (var i = 1; i < P.length; i++) g.lineTo(P[i][0], P[i][1]); g.closePath(); }

  // hand-drawn ellipse points: starts at a0, goes `turns` around, drifts outward so passes don't overlap
  function ell(cx, cy, rx, ry, a0, turns, R, opt) {
    opt = opt || {};
    var dir = def(opt.dir, 1), irr = def(opt.irr, 0.05), drift = def(opt.drift, 0.06), rot = def(opt.rot, 0);
    var n = Math.max(6, Math.ceil(turns * def(opt.per, 14))), ph = R() * 6.283, ph2 = R() * 6.283, pts = [];
    var cr = Math.cos(rot), sr = Math.sin(rot);
    for (var i = 0; i <= n; i++) {
      var u = i / n, a = a0 + dir * u * turns * 6.2832;
      var rr = 1 + irr * Math.sin(a * 2 + ph) + irr * 0.6 * Math.sin(a * 3 + ph2) + drift * (u * turns - turns / 2);
      var x = Math.cos(a) * rx * rr, y = Math.sin(a) * ry * rr;
      pts.push([cx + x * cr - y * sr, cy + x * sr + y * cr]);
    }
    return pts;
  }
  function ellPoly(cx, cy, rx, ry, n, R, irr) {
    var pts = [], ph = R ? R() * 6.28 : 0;
    irr = def(irr, 0.04);
    for (var i = 0; i < n; i++) {
      var a = i / n * 6.2832, rr = 1 + (R ? irr * Math.sin(a * 2 + ph) + irr * (R() - 0.5) : 0);
      pts.push([cx + Math.cos(a) * rx * rr, cy + Math.sin(a) * ry * rr]);
    }
    return pts;
  }
  function closeOver(P, over) {   // a closed outline as an open stroke that overshoots its start
    over = def(over, 0.35);
    var Q = P.slice(); Q.push(P[0]);
    if (over > 0) Q.push(lerpP(P[0], P[1 % P.length], over));
    return Q;
  }
  Z.ellipse = function (cx, cy, rx, ry, n) { return ellPoly(cx, cy, rx, ry, n || 24); };

  // ------------------------------------------------------------------ the stroke engine
  function ribbon(g, C, N, HL, HR, i0, i1, capS, capE) {
    if (i1 <= i0) return;
    var i, p, T, r, k, ph;
    g.moveTo(C[i0][0] + N[i0][0] * HL[i0], C[i0][1] + N[i0][1] * HL[i0]);
    for (i = i0 + 1; i <= i1; i++) g.lineTo(C[i][0] + N[i][0] * HL[i], C[i][1] + N[i][1] * HL[i]);
    if (capE) {
      T = [N[i1][1], -N[i1][0]]; r = (HL[i1] + HR[i1]) * 0.5;
      for (k = 1; k < 5; k++) { ph = k / 5 * Math.PI; p = C[i1]; g.lineTo(p[0] + N[i1][0] * r * Math.cos(ph) + T[0] * r * Math.sin(ph), p[1] + N[i1][1] * r * Math.cos(ph) + T[1] * r * Math.sin(ph)); }
    }
    for (i = i1; i >= i0; i--) g.lineTo(C[i][0] - N[i][0] * HR[i], C[i][1] - N[i][1] * HR[i]);
    if (capS) {
      T = [N[i0][1], -N[i0][0]]; r = (HL[i0] + HR[i0]) * 0.5;
      for (k = 1; k < 5; k++) { ph = k / 5 * Math.PI; p = C[i0]; g.lineTo(p[0] - N[i0][0] * r * Math.cos(ph) - T[0] * r * Math.sin(ph), p[1] - N[i0][1] * r * Math.cos(ph) - T[1] * r * Math.sin(ph)); }
    }
    g.closePath();
  }
  function blobAt(g, x, y, r, R) {
    var n = 9, ph = R() * 6.28;
    for (var i = 0; i < n; i++) {
      var a = ph + i / n * 6.2832, rr = r * (1 + 0.16 * (R() - 0.5) * 2);
      if (i === 0) g.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); else g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
    }
    g.closePath();
  }

  function stroke(g, pts, o) {
    o = o || {};
    if (!pts || pts.length < 2) return;
    var w = def(o.w, 10), seed = def(o.seed, 1), st = boilStep(o.t, o);
    var wob = def(o.wobble, 1), taper = def(o.taper, 0.6), dry = def(o.dry, 0.35), skip = def(o.skip, 0.12);
    var blob = def(o.blob, 1), nib = def(o.nib, 0.36), rag = def(o.rag, 0.22), ink = o.ink || Z.INK;
    var R = rng(seed, st, 'stk');          // changes every boil step
    var Rf = rng(seed, 'stk-fixed');       // stable for the stroke's life
    var sN = hash(seed, st, 'n');
    var len0 = polyLen(pts);
    if (len0 < 0.5) { g.fillStyle = ink; g.beginPath(); blobAt(g, pts[0][0], pts[0][1], w * 0.6, R); g.fill(); return; }

    // 1. re-drawn control points (the boil)
    var J = wob * (0.2 * w + 1.1 + 0.005 * Math.min(len0, 700));
    var P = pts.map(function (p) { return [p[0] + R.n() * J, p[1] + R.n() * J]; });

    // 2. dense centre line, with a slow hand wobble and a fine tremor
    var step = clamp(w * 0.28, 1.1, 4);
    var C = resample(P, step, o.sharp);
    var N = normals(C), A = arcLen(C), L = A[A.length - 1] || 1, n = C.length, i;
    var amp = wob * (0.12 * w + 1.1), L1 = 50 + 2.5 * w;
    for (i = 0; i < n; i++) {
      var d = amp * (vnoise(sN, A[i] / L1) + 0.3 * vnoise(sN + 7, A[i] / (L1 * 0.27))) + wob * 0.3 * vnoise(sN + 13, A[i] / 5);
      C[i][0] += N[i][0] * d; C[i][1] += N[i][1] * d;
    }
    N = normals(C); A = arcLen(C); L = A[n - 1] || 1;

    // 3. width: pressure in, taper out, brush-pen nib, pressure noise
    var sW = hash(seed, st, 'w'), sL = hash(seed, st, 'l'), sR = hash(seed, st, 'r');
    var nibA = 0.8 + Rf.n() * 0.3;
    var tl = taper * Math.min(L * 0.5, 2.4 * w + 0.16 * L);
    var sIn = Math.min(L * 0.2, 0.9 * w);
    var H = new Array(n), HL = new Array(n), HR = new Array(n);
    for (i = 0; i < n; i++) {
      var s = A[i], f = 0.7 + 0.3 * sstep(0, sIn, s);
      if (tl > 0.5 && s > L - tl) f *= 0.1 + 0.9 * Math.pow((L - s) / tl, 0.75);
      else if (taper <= 0) f *= 1;
      var th = Math.atan2(N[i][0], -N[i][1]);
      f *= 1 + nib * 0.5 * Math.cos(2 * (th - nibA));
      f *= 1 + 0.3 * vnoise(sW, s / (14 + 1.6 * w)) + 0.08 * vnoise(sW + 3, s / (3 + 0.4 * w));
      H[i] = 0.5 * w * f;
    }
    // skips: the pen lifts or runs thin for a moment
    var runs = [[0, n - 1]];
    var nGaps = 0, eg = skip * L / 170;
    nGaps = Math.floor(eg) + (R() < eg - Math.floor(eg) ? 1 : 0);
    if (L < 4 * w) nGaps = 0;
    for (var gk = 0; gk < nGaps; gk++) {
      var gc = R.r(0.18, 0.82) * L, gl = w * R.r(0.35, 0.9), full = R() < 0.55;
      if (full) {
        var a0 = -1, a1 = -1;
        for (i = 0; i < n; i++) { if (A[i] >= gc - gl / 2 && a0 < 0) a0 = i; if (A[i] <= gc + gl / 2) a1 = i; }
        if (a0 > 1 && a1 < n - 2 && a1 > a0) {
          var nr = [];
          runs.forEach(function (r) { if (a0 > r[0] && a1 < r[1]) { nr.push([r[0], a0]); nr.push([a1, r[1]]); } else nr.push(r); });
          runs = nr;
        }
      } else {
        for (i = 0; i < n; i++) { var dd = Math.abs(A[i] - gc) / gl; if (dd < 1) H[i] *= 0.3 + 0.7 * dd * dd; }
      }
    }
    // ragged, toner-crumbly edges and the odd nick
    for (i = 0; i < n; i++) {
      var el = rag * (0.6 * vnoise(sL, A[i] / (1.2 + 0.14 * w)) + 0.4 * (R() * 2 - 1));
      var er = rag * (0.6 * vnoise(sR, A[i] / (1.2 + 0.14 * w)) + 0.4 * (R() * 2 - 1));
      HL[i] = Math.max(0.25, H[i] * (1 + el) + (R() - 0.5) * 0.5);
      HR[i] = Math.max(0.25, H[i] * (1 + er) + (R() - 0.5) * 0.5);
    }
    for (i = 2; i < n - 2; i++) if (R() < 0.012 * rag / 0.22) { var side = R() < 0.5 ? HL : HR, bite = R.r(0.4, 0.75); side[i] *= bite; side[i + 1] *= (1 + bite) / 2; }

    // dry-brush end: bristles thin out and break up
    var dryS = L + 1;
    if (dry > 0 && L > 3 * w && R() < 0.25 + dry) dryS = L * (1 - clamp(dry * R.r(0.35, 0.9), 0.05, 0.6));

    g.save();
    g.fillStyle = ink;
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    g.beginPath();
    var lastRun = runs.length - 1;
    runs.forEach(function (r, ri) {
      var i0 = r[0], i1 = r[1];
      if (ri === lastRun && dryS < L) {
        var jd = i1;
        for (var j = i0; j <= i1; j++) if (A[j] >= dryS) { jd = j; break; }
        var jcut = Math.min(i1, jd + Math.max(1, Math.round(0.3 * w / step)));
        ribbon(g, C, N, HL, HR, i0, jcut, true, false);
        // bristles
        var K = clamp(Math.round(w / 2.3), 4, 9);
        for (var k = 0; k < K; k++) {
          var ok = -1 + (2 * k + 1) / K + (R() - 0.5) * 0.25 / K;
          var tk = (1 / K) * R.r(1.0, 1.8);
          var endS = dryS + (L - dryS) * (R() < 0.35 ? 1 : R.r(0.1, 1));
          var BC = [], BN = [], BL = [], BR = [];
          for (j = jd; j <= i1 && A[j] <= endS; j++) {
            var hw = H[j], fade = clamp((endS - A[j]) / (0.9 * w), 0, 1);
            BC.push([C[j][0] + N[j][0] * ok * hw, C[j][1] + N[j][1] * ok * hw]);
            BN.push(N[j]);
            var bw = Math.max(0.3, tk * hw * (0.55 + 0.45 * fade) * (1 + 0.35 * (R() - 0.5)));
            BL.push(bw); BR.push(bw);
          }
          if (BC.length > 1) {
            // bristles can also skip mid-way
            var cut = R() < 0.3 ? Math.floor(R.r(0.3, 0.8) * BC.length) : -1;
            if (cut > 1 && cut < BC.length - 2) {
              ribbon(g, BC, BN, BL, BR, 0, cut, false, true);
              var re = Math.min(BC.length - 1, cut + Math.max(2, Math.round(w * 0.5 / step)));
              ribbon(g, BC, BN, BL, BR, re, BC.length - 1, true, true);
            } else ribbon(g, BC, BN, BL, BR, 0, BC.length - 1, false, true);
          }
        }
      } else ribbon(g, C, N, HL, HR, i0, i1, true, true);
    });
    g.fill();
    // ink pooled where the pen landed (own path, so its winding never punches a hole in the ribbon)
    g.beginPath();
    if (blob > 0 && Rf() < 0.75 * blob + 0.1) {
      var br = H[0] * R.r(1.05, 1.5) * (0.85 + 0.3 * Rf()), T0 = [N[0][1], -N[0][0]];
      blobAt(g, C[0][0] + T0[0] * br * 0.35, C[0][1] + T0[1] * br * 0.35, br, R);
    }
    if (blob > 0 && taper < 0.35 && Rf() < 0.35) {
      var e = n - 1; blobAt(g, C[e][0], C[e][1], H[e] * R.r(0.9, 1.25), R);
    }
    g.fill();
    // flecks
    if (blob > 0 && R() < 0.14 * blob && w > 4) {
      g.beginPath();
      var nf = R.i(1, 3);
      for (var q = 0; q < nf; q++) {
        var fa = R() * 6.28, fd = w * R.r(1.0, 2.6);
        blobAt(g, C[0][0] + Math.cos(fa) * fd, C[0][1] + Math.sin(fa) * fd, Math.max(0.7, w * R.r(0.05, 0.14)), R);
      }
      g.fill();
    }
    g.restore();
  }
  Z.stroke = stroke;

  // ------------------------------------------------------------------ fills
  function scan(P, gap, ang, R) {
    var c = Math.cos(-ang), s = Math.sin(-ang);
    var Q = P.map(function (p) { return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; });
    var b = bbox(Q), segs = [], row = 0;
    for (var y = b.y0 + gap * R.r(0.3, 0.7); y < b.y1; y += gap * R.r(0.75, 1.3), row++) {
      var xs = [];
      for (var i = 0; i < Q.length; i++) {
        var a = Q[i], e = Q[(i + 1) % Q.length];
        if ((a[1] <= y && e[1] > y) || (e[1] <= y && a[1] > y)) xs.push(a[0] + (y - a[1]) / (e[1] - a[1]) * (e[0] - a[0]));
      }
      xs.sort(function (p, q) { return p - q; });
      for (var k = 0; k + 1 < xs.length; k += 2) segs.push({ y: y, x0: xs[k], x1: xs[k + 1], row: row });
    }
    var ci = Math.cos(ang), si = Math.sin(ang);
    return { segs: segs, back: function (x, y) { return [x * ci - y * si, x * si + y * ci]; } };
  }

  function fill(g, path, o) {
    o = o || {};
    if (!path || path.length < 3) return;
    var mode = o.mode || 'solid', st = boilStep(o.t, o), seed = def(o.seed, 1);
    var R = rng(seed, st, 'fill'), Rf = rng(seed, 'fill-fixed');
    var w = def(o.w, 8), ink = o.ink || Z.INK, wob = def(o.wobble, 1);
    var b = bbox(path), size = Math.max(b.w, b.h);
    var J = wob * (0.8 + 0.012 * size);
    var P = path.map(function (p) { return [p[0] + R.n() * J, p[1] + R.n() * J]; });
    var base = { t: o.t, boil: o.boil, wobble: o.wobble, ink: ink };
    var ang = def(o.angle, -0.85 + Rf.n() * 0.25);
    var k, sc, segs, lw, gap;
    var outlined = o.outline != null ? o.outline : (mode === 'solid' || mode === 'marker');
    var grow = outlined ? def(o.ow, w) * 0.3 : 0;
    g.save();
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    if (mode === 'solid') {
      g.fillStyle = ink; g.beginPath();
      pathPoly(g, roughen(grow ? offsetPoly(P, grow) : P, R, clamp(size / 30, 2.5, 6), 0.6 + 0.06 * w + 0.006 * size, hash(seed, st, 'rp'), (outlined ? 0.01 : 0.035) * size));
      g.fill();
    } else if (mode === 'marker') {
      g.save(); g.beginPath();
      pathPoly(g, roughen(P, R, clamp(size / 30, 2.5, 6), 0.5 + 0.05 * w, hash(seed, st, 'rp')));
      g.clip();
      lw = def(o.lw, Math.max(w * 1.7, size / 9)); gap = def(o.gap, lw * 0.78);
      sc = scan(P, gap, ang, R); segs = sc.segs;
      for (k = 0; k < segs.length; k++) {
        var s0 = segs[k], ext = lw * 0.9;
        var a = sc.back(s0.x0 - ext, s0.y), e = sc.back(s0.x1 + ext, s0.y);
        if (k % 2) { var tmp = a; a = e; e = tmp; }
        stroke(g, [a, lerpP(a, e, 0.5), e], Object.assign({}, base, { w: lw, seed: hash(seed, 'mk', k), taper: 0.15, blob: 0, dry: 0.5, skip: 0, rag: 0.12 }));
      }
      g.restore();
    } else if (mode === 'hatch' || mode === 'cross') {
      lw = def(o.lw, w * 0.72); gap = def(o.gap, Math.max(lw * 2.5, 6));
      var passes = mode === 'cross' ? [ang, ang + 1.45 + Rf.n() * 0.2] : [ang];
      passes.forEach(function (an, pi) {
        var scn = scan(P, gap, an, Rf);
        scn.segs.forEach(function (sg, j) {
          var Rk = rng(seed, 'h', pi, j);
          var x0 = sg.x0 - gap * Rk.r(-0.2, 0.45), x1 = sg.x1 + gap * Rk.r(-0.25, 0.55);
          if (x1 - x0 < lw) return;
          var yy = sg.y + Rk.n() * gap * 0.15, tilt = Rk.n() * gap * 0.22 + (x1 - x0) * Rk.n() * 0.06;
          var A0 = scn.back(x0, yy - tilt), A1 = scn.back(x1, yy + tilt);
          stroke(g, [A0, lerpP(A0, A1, 0.5), A1], Object.assign({}, base, { w: lw, seed: hash(seed, 'hs', pi, j), taper: 0.7, blob: 0.4, skip: 0.05, dry: 0.2 }));
        });
      });
    } else if (mode === 'scribble') {
      lw = def(o.lw, w * 0.8); gap = def(o.gap, lw * 1.35);
      sc = scan(P, gap, ang, Rf); segs = sc.segs;
      var pts = [], over = def(o.over, 0.5) * gap;
      for (k = 0; k < segs.length; k++) {
        var sg2 = segs[k], Rk2 = rng(seed, 'sc', k);
        var xa = sg2.x0 - over * Rk2.r(-0.2, 1), xb = sg2.x1 + over * Rk2.r(-0.2, 1);
        var y2 = sg2.y + Rk2.n() * gap * 0.25;
        if (k % 2) pts.push(sc.back(xb, y2), sc.back(xa, y2 + gap * 0.3));
        else pts.push(sc.back(xa, y2), sc.back(xb, y2 + gap * 0.3));
      }
      // the pen comes off the paper now and then
      var chunk = Math.max(6, Math.round(def(o.chunk, 22)));
      for (k = 0; k < pts.length - 1; k += chunk) {
        var part = pts.slice(Math.max(0, k - 1), Math.min(pts.length, k + chunk + 1));
        if (part.length > 1) stroke(g, part, Object.assign({}, base, { w: lw, seed: hash(seed, 'scb', k), taper: 0.4, skip: 0.04, dry: 0.25 }));
      }
    }
    if (outlined) {
      stroke(g, closeOver(P, 0.4), Object.assign({}, base, { w: def(o.ow, w), seed: hash(seed, 'ol'), taper: 0.5, sharp: o.sharp, wobble: wob * 0.45 }));
    }
    g.restore();
  }
  Z.fill = fill;

  // ------------------------------------------------------------------ doodle scaffolding
  function begin(g, name, x, y, scale, o) {
    o = o || {};
    var seed = def(o.seed, 1), t = o.t || 0, st = boilStep(t, o), S = def(scale, 1);
    var Rb = rng(seed, st, name, 'shake'), sh = def(o.shake, 1);
    g.save();
    g.translate(x + Rb.n() * sh * (0.6 + 1.1 * Math.sqrt(S)), y + Rb.n() * sh * (0.6 + 1.1 * Math.sqrt(S)));
    g.rotate((o.rot || 0) + Rb.n() * 0.012 * sh);
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    var D = {
      g: g, S: S, o: o, t: t, st: st, seed: seed, name: name, k: 0,
      R: rng(seed, name, 'shape'),
      w: def(o.w, 9 * Math.pow(S, 0.6)),
      ink: o.ink || Z.INK, paper: o.paper || Z.PAPER
    };
    var base = function (ex) {
      return Object.assign({ t: t, boil: o.boil, wobble: o.wobble, ink: D.ink, dry: o.dry, skip: o.skip }, ex || {});
    };
    D.u = function (pts) { return pts.map(function (p) { return [p[0] * S, p[1] * S]; }); };
    D.line = function (pts, ex) {          // points in doodle units (scale 1 = px)
      ex = ex || {};
      var w = ex.w != null ? ex.w : D.w * def(ex.wm, 1);
      stroke(g, D.u(pts), Object.assign(base(ex), { w: w, seed: hash(seed, name, D.k++) }));
    };
    D.lineP = function (pts, ex) {         // points already in px
      ex = ex || {};
      var w = ex.w != null ? ex.w : D.w * def(ex.wm, 1);
      stroke(g, pts, Object.assign(base(ex), { w: w, seed: hash(seed, name, D.k++) }));
    };
    D.fill = function (pts, ex) {
      ex = ex || {};
      fill(g, D.u(pts), Object.assign(base({ w: D.w * def(ex.wm, 1) }), ex, { seed: hash(seed, name, 'f', D.k++) }));
    };
    D.fillP = function (pts, ex) {
      ex = ex || {};
      fill(g, pts, Object.assign(base({ w: D.w * def(ex.wm, 1) }), ex, { seed: hash(seed, name, 'f', D.k++) }));
    };
    D.dot = function (x, y, r, ex) {       // a solid ink blob (units)
      ex = ex || {};
      fill(g, D.u(ellPoly(x, y, r, r * def(ex.sq, 1), 10, D.R, 0.12)), Object.assign(base(), { mode: 'solid', outline: false, ink: ex.ink || D.ink, seed: hash(seed, name, 'd', D.k++) }));
    };
    D.end = function () { g.restore(); };
    return D;
  }

  // ------------------------------------------------------------------ face parts
  function eyeOpen(D, cx, cy, r, look, lookD) {
    var R = D.R;
    D.line(ell(cx, cy, r, r * R.r(0.9, 1.15), R.r(-2.6, -1.8), R.r(1.08, 1.25), R, { irr: 0.07, drift: 0.07 }), { wm: 0.75, taper: 0.5 });
    var pr = r * R.r(0.34, 0.46);
    D.dot(cx + Math.cos(look) * r * lookD, cy + Math.sin(look) * r * lookD, pr);
  }
  function eyeX(D, cx, cy, r) {
    var R = D.R, k = r * 1.15;
    D.line([[cx - k + R.n() * 3, cy - k], [cx + R.n() * 3, cy + R.n() * 3], [cx + k * 1.1, cy + k + R.n() * 3]], { wm: 1.0, taper: 0.5 });
    D.line([[cx + k, cy - k * 1.05 + R.n() * 3], [cx + R.n() * 2, cy + R.n() * 2], [cx - k * 1.1 + R.n() * 3, cy + k]], { wm: 1.0, taper: 0.6 });
  }
  function eyeSpiral(D, cx, cy, r) {
    var R = D.R, pts = [], turns = R.r(2.2, 2.8), a0 = R() * 6.28, dir = R.s();
    for (var i = 0; i <= 40; i++) {
      var u = i / 40, a = a0 + dir * u * turns * 6.2832, rr = r * (0.08 + 0.95 * u) * (1 + 0.08 * Math.sin(a * 3));
      pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 0.92]);
    }
    D.line(pts, { wm: 0.62, taper: 0.4, blob: 0.6 });
  }
  function teethGrid(D, left, right, topY, botY, midY, nT, wm) {
    // vertical tooth lines across a mouth: topY(x), botY(x), midY(x) are functions
    var R = D.R;
    if (midY) {
      var mp = [];
      for (var i = 0; i <= 6; i++) { var x = lerp(left + 6, right - 6, i / 6); mp.push([x, midY(x) + R.n() * 1.5]); }
      D.line(mp, { wm: wm * 0.85, taper: 0.4 });
    }
    for (var k = 1; k < nT; k++) {
      var xx = lerp(left, right, k / nT) + R.n() * (right - left) / nT * 0.18;
      var y0 = topY(xx) + 2, y1 = botY(xx) - 2;
      if (y1 - y0 > 6) D.line([[xx + R.n() * 2, y0], [xx + R.n() * 3, y1]], { wm: wm, taper: 0.3, blob: 0.4, skip: 0, dry: 0.1 });
    }
  }

  // ------------------------------------------------------------------ doodles
  var DO = {};

  // face: drawn-on face for objects. opts: eyes 'open'|'x'|'spiral'|'dot'|'black'|'mixed', mouth 'grin'|'scream'|'flat'|'wobbly'|'frown',
  //       brows false|'angry'|'worried'|'raised', sweat bool, look (radians), spread (eye spacing mult)
  DO.face = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'face', x, y, scale, o), R = D.R;
    var eyes = o.eyes || 'open', mouth = o.mouth || 'grin', sp = def(o.spread, 1);
    var look = def(o.look, R.r(-0.5, 3.6)), lookD = def(o.lookD, 0.38);
    var eL = [-40 * sp + R.n() * 4, -24 + R.n() * 4], eR = [38 * sp + R.n() * 4, -20 + R.n() * 4];
    var rL = R.r(17, 25), rR = R.r(14, 21);
    [[eL, rL, 0], [eR, rR, 1]].forEach(function (e) {
      var kind = eyes === 'mixed' ? (e[2] ? 'x' : 'open') : eyes;
      if (kind === 'open') eyeOpen(D, e[0][0], e[0][1], e[1], look + R.n() * 0.2, lookD);
      else if (kind === 'x') eyeX(D, e[0][0], e[0][1], e[1] * 0.85);
      else if (kind === 'spiral') eyeSpiral(D, e[0][0], e[0][1], e[1]);
      else if (kind === 'dot') D.dot(e[0][0], e[0][1], e[1] * 0.42);
      else if (kind === 'black') D.fill(ellPoly(e[0][0], e[0][1], e[1] * 0.95, e[1] * 0.8, 12, R, 0.1), { mode: 'solid', outline: true, wm: 0.6 });
    });
    var br = o.brows === true ? 'angry' : o.brows;
    if (br) {
      [[eL, rL, -1], [eR, rR, 1]].forEach(function (e) {
        var cx = e[0][0], top = e[0][1] - e[1] * (eyes === 'x' || eyes === 'mixed' ? 1.25 : 1) - 20, half = e[1] * 1.15, s = e[2];
        var inner = [cx - s * half * 0.9, top], outer = [cx + s * half, top];
        if (br === 'angry') { inner[1] += 11; outer[1] -= 9; }
        else if (br === 'worried') { inner[1] -= 10; outer[1] += 8; }
        var mid = [(inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - (br === 'raised' ? 12 : 2)];
        D.line(s < 0 ? [outer, mid, inner] : [inner, mid, outer], { wm: 1.25, taper: 0.7 });
      });
    }
    var mx = R.n() * 6, my = 40 + R.n() * 3;
    if (mouth === 'grin') {
      var hw = R.r(52, 62), sag = R.r(30, 40), tilt = R.n() * 5;
      var topY = function (xx) { return my - 8 + tilt * xx / hw + 3 * Math.pow(xx / hw, 2); };
      var botY = function (xx) { var u = clamp(1 - Math.pow((xx - mx) / hw, 2), 0, 1); return topY(xx) + sag * Math.sqrt(u) + 1; };
      var pts = [];
      for (var i = 0; i <= 6; i++) { var xx = mx - hw + 2 * hw * i / 6; pts.push([xx, topY(xx)]); }
      for (i = 6; i >= 0; i--) { var x2 = mx - hw + 2 * hw * i / 6; pts.push([x2, botY(x2)]); }
      pts.push([mx - hw + 8, topY(mx - hw + 8) - 2]);
      D.line(pts, { taper: 0.5 });
      teethGrid(D, mx - hw, mx + hw, topY, botY, function (xx) { return topY(xx) + sag * 0.42; }, R.i(5, 7), 0.6);
      if (R() < 0.7) D.line([[mx - hw - 10, topY(mx - hw) - 10], [mx - hw - 2, topY(mx - hw) + 2], [mx - hw - 9, topY(mx - hw) + 12]], { wm: 0.6, taper: 0.8 });
    } else if (mouth === 'scream') {
      var ry = R.r(30, 38), rx = R.r(21, 27);
      D.line(ell(mx, my + 8, rx * 1.25, ry * 1.12, R.r(-2.2, -1.4), 1.15, R, { irr: 0.06 }), { wm: 0.8, taper: 0.5 });
      D.fill(ellPoly(mx + R.n() * 2, my + 10, rx * 0.8, ry * 0.8, 12, R, 0.1), { mode: 'solid', outline: false });
    } else if (mouth === 'flat') {
      var a = [mx - 42, my + R.n() * 3], b = [mx + 40, my + R.n() * 4];
      D.line([a, lerpP(a, b, 0.5), b], { wm: 1.1, taper: 0.3 });
      D.line([[a[0] - 4, a[1] - 9], [a[0] + 1, a[1] + 8]], { wm: 0.6, taper: 0.6 });
      D.line([[b[0] + 2, b[1] - 9], [b[0] - 2, b[1] + 8]], { wm: 0.6, taper: 0.6 });
    } else if (mouth === 'wobbly') {
      var wp = [], per = R.r(3, 4.5);
      for (i = 0; i <= 24; i++) { var u = i / 24; wp.push([mx - 48 + 96 * u, my + 3 + Math.sin(u * per * 6.28) * 7 + R.n()]); }
      D.line(wp, { wm: 1, taper: 0.5 });
    } else if (mouth === 'frown') {
      D.line([[mx - 40, my + 14], [mx - 10, my - 2], [mx + 20, my], [mx + 40, my + 16]], { wm: 1.1 });
    }
    if (o.sweat) {
      var sx = Math.max(eR[0] + rR, 62) + 18;
      D.line([[sx, -62], [sx + 12, -48], [sx + 15, -30]], { wm: 0.6, taper: 0.8 });
      D.line([[sx + 20, -70], [sx + 33, -56], [sx + 36, -40]], { wm: 0.6, taper: 0.8 });
      var dx = sx + 14, dy = 2;   // a drop
      D.line([[dx, dy - 22], [dx + 9, dy - 4], [dx + 8, dy + 6], [dx, dy + 10], [dx - 8, dy + 5], [dx - 8, dy - 4], [dx + 1, dy - 21]], { wm: 0.6, taper: 0.4 });
    }
    D.end();
  };

  // mask: drawn over a cut-out head given its bounding ellipse (opts.rx, opts.ry in px; x, y = centre).
  // opts.variant 'monster'|'cyclops'|'grin'|'crossed'
  DO.mask = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'mask', x, y, 1, o), R = D.R;
    var rx = def(o.rx, 80 * def(scale, 1)), ry = def(o.ry, 100 * def(scale, 1));
    var k = Math.min(rx, ry) / 90;
    D.w = def(o.w, 9 * Math.pow(k, 0.6));
    var E = function (u, v) { return [u * rx, v * ry]; };
    var EP = function (arr) { return arr.map(function (p) { return E(p[0], p[1]); }); };
    var v = o.variant || 'monster', i, a;
    var head = function (spiky) {
      var pts = [], n = 30;
      for (i = 0; i < n; i++) {
        a = i / n * 6.2832 - 1.5708;
        var rr = 1.06 + 0.05 * Math.sin(a * 3 + R() * 2) + 0.03 * R.n();
        if (spiky && Math.sin(a) < -0.25 && i % 2 === 0) rr += R.r(0.12, 0.26);
        pts.push(E(Math.cos(a) * rr, Math.sin(a) * rr));
      }
      return pts;
    };
    if (v === 'monster' || v === 'cyclops') {
      D.fillP(head(v === 'monster'), { mode: 'solid', outline: true, sharp: v === 'monster' });
      var P = D.paper;
      if (v === 'monster') {
        var e1 = E(-0.38 + R.n() * 0.04, -0.2), e2 = E(0.36 + R.n() * 0.04, -0.26), r1 = 0.3 * rx, r2 = 0.2 * rx;
        D.fillP(ellPoly(e1[0], e1[1], r1, r1 * 0.95, 12, R, 0.08), { mode: 'solid', ink: P, outline: false });
        D.fillP(ellPoly(e2[0], e2[1], r2, r2 * 1.1, 12, R, 0.08), { mode: 'solid', ink: P, outline: false });
        D.fillP(ellPoly(e1[0] + r1 * 0.25, e1[1] + r1 * 0.15, r1 * 0.42, r1 * 0.42, 10, R, 0.1), { mode: 'solid', outline: false });
        D.fillP(ellPoly(e2[0] - r2 * 0.2, e2[1] + r2 * 0.2, r2 * 0.45, r2 * 0.45, 10, R, 0.1), { mode: 'solid', outline: false });
        // jagged mouth
        var mt = [], mb = [];
        for (i = 0; i <= 8; i++) { var u = -0.62 + 1.24 * i / 8; mt.push(E(u, 0.3 + 0.06 * u + R.n() * 0.015)); mb.push(E(u, 0.3 + 0.06 * u + (0.3 - 0.75 * u * u) + R.n() * 0.02)); }
        D.fillP(mt.concat(mb.reverse()), { mode: 'solid', ink: P, outline: false });
        var zz = [];
        for (i = 0; i <= 9; i++) { var u2 = -0.6 + 1.2 * i / 9; zz.push(E(u2, 0.33 + 0.06 * u2 + (i % 2 ? 0.17 * (1 - u2 * u2) : 0))); }
        D.lineP(zz, { sharp: true, wm: 0.8, taper: 0.3 });
        zz = [];
        for (i = 0; i <= 7; i++) { var u3 = -0.45 + 0.9 * i / 7; zz.push(E(u3, 0.3 + 0.06 * u3 + (0.3 - 0.75 * u3 * u3) - (i % 2 ? 0.14 : 0.01))); }
        D.lineP(zz, { sharp: true, wm: 0.7, taper: 0.3 });
      } else {
        var c = E(R.n() * 0.04, -0.18), er = 0.4 * rx;
        D.fillP(ellPoly(c[0], c[1], er, er * 0.9, 16, R, 0.06), { mode: 'solid', ink: P, outline: false });
        D.lineP(ell(c[0], c[1], er * 0.62, er * 0.6, R() * 6, 1.15, R, { irr: 0.06 }), { wm: 0.55, taper: 0.5 });
        D.fillP(ellPoly(c[0] + er * 0.12, c[1] + er * 0.1, er * 0.32, er * 0.32, 10, R, 0.1), { mode: 'solid', outline: false });
        D.fillP(ellPoly(c[0] + er * 0.02, c[1] - er * 0.05, er * 0.08, er * 0.08, 6, R, 0.1), { mode: 'solid', ink: P, outline: false });
        for (i = 0; i < 6; i++) {        // white lashes on the black head
          a = -2.6 + i * 0.4 + R.n() * 0.06;
          D.lineP([[c[0] + Math.cos(a) * er * 1.0, c[1] + Math.sin(a) * er * 0.95], [c[0] + Math.cos(a) * er * 1.42, c[1] + Math.sin(a) * er * 1.38]], { ink: P, wm: 0.55, taper: 0.8, blob: 0.3 });
        }
        // a squared grin, off to one side
        var gx = R.r(-0.12, 0.08), mw = 0.36, top = 0.38, bot = 0.62;
        var box = [E(gx - mw, top), E(gx, top - 0.03), E(gx + mw, top + 0.02), E(gx + mw - 0.03, bot - 0.04), E(gx, bot + 0.02), E(gx - mw + 0.03, bot)];
        D.fillP(box, { mode: 'solid', ink: P, outline: false });
        teethGrid(D, (gx - mw) * rx, (gx + mw) * rx, function (xx) { return (top - 0.01) * ry; }, function (xx) { return (bot - 0.02) * ry; }, function (xx) { return ((top + bot) / 2) * ry; }, 5, 0.5);
      }
    } else if (v === 'grin') {     // a jolly paper mask: happy shut eyes, clown nose, toothy cartoon grin
      var hp = ellPoly(0, 0, rx * 1.02, ry * 1.02, 26, R, 0.03);
      D.fillP(hp, { mode: 'solid', ink: D.paper, outline: false });
      D.lineP(ell(0, 0, rx * 1.02, ry * 1.02, R.r(-2, -1), 1.12, R, { irr: 0.03, drift: 0.05 }), { taper: 0.5 });
      for (i = 0; i < 3; i++) {     // curls of hair
        var hx = (-0.35 + i * 0.33 + R.n() * 0.04), hy = -Math.sqrt(1 - hx * hx) * 1.0;
        D.lineP(ell(hx * rx, hy * ry - 0.1 * rx, 0.1 * rx, 0.1 * rx, 1.6, 1.3, R, { dir: i % 2 ? 1 : -1, drift: -0.3 }), { wm: 0.6, taper: 0.6 });
      }
      [[-1, 0.36], [1, 0.34]].forEach(function (s) {
        var cx = s[0] * s[1] * rx, cy = -0.2 * ry, ew = 0.17 * rx, eh = 0.1 * ry;
        D.lineP([[cx - ew, cy + eh * 0.5], [cx - ew * 0.5, cy - eh * 0.6], [cx + ew * 0.5, cy - eh * 0.7], [cx + ew, cy + eh * 0.4]], { wm: 1.05, taper: 0.4 });
        D.lineP([[cx - ew * 1.05, cy - eh * 2.4], [cx, cy - eh * 3.4], [cx + ew * 1.1, cy - eh * 2.6]], { wm: 0.8, taper: 0.6 });
        for (var q = 0; q < 3; q++) {
          var lx = cx + (q - 1) * ew * 0.65, ly = cy + eh * (0.1 + 0.25 * Math.abs(q - 1));
          D.lineP([[lx, ly], [lx + (q - 1) * ew * 0.25, ly + eh * 1.1]], { wm: 0.45, taper: 0.8, blob: 0 });
        }
      });
      var nz = E(0.03, 0.04), nr = 0.12 * rx;
      D.fillP(ellPoly(nz[0], nz[1], nr, nr * 0.95, 10, R, 0.1), { mode: 'solid', outline: true, wm: 0.5 });
      D.fillP(ellPoly(nz[0] - nr * 0.35, nz[1] - nr * 0.35, nr * 0.22, nr * 0.22, 6, R, 0.1), { mode: 'solid', ink: D.paper, outline: false });
      var mw2 = 0.56, my0 = 0.3, tY = function (xx) { var u = xx / rx; return (my0 - 0.12 * u * u / (mw2 * mw2)) * ry; },
        bY = function (xx) { var u = xx / rx; return (my0 + 0.36 * Math.sqrt(clamp(1 - Math.pow(u / mw2, 2), 0, 1))) * ry; };
      var gp = [], tp = [];
      for (i = 0; i <= 8; i++) { var xx = (-mw2 + 2 * mw2 * i / 8) * rx; gp.push([xx, tY(xx)]); tp.push([xx, tY(xx)]); }
      for (i = 8; i >= 0; i--) { var x3 = (-mw2 + 2 * mw2 * i / 8) * rx; gp.push([x3, bY(x3)]); }
      D.fillP(gp, { mode: 'solid', outline: true });
      var tb = tp.concat(tp.slice().reverse().map(function (p) { var u = p[0] / rx; return [p[0] * 0.92, p[1] + 0.1 * ry * Math.sqrt(clamp(1 - Math.pow(u / mw2, 2), 0, 1)) + 2]; }));
      D.fillP(tb, { mode: 'solid', ink: D.paper, outline: false });
      for (i = 1; i < 6; i++) { var tx = (-mw2 + 2 * mw2 * i / 6) * rx * 0.9; D.lineP([[tx, tY(tx) - 1], [tx + R.n() * 2, tY(tx) + 0.09 * ry]], { wm: 0.45, taper: 0.2, blob: 0, skip: 0 }); }
      D.lineP([[-0.2 * rx, bY(0) - 0.08 * ry], [0, bY(0) - 0.14 * ry], [0.22 * rx, bY(0) - 0.07 * ry]], { ink: D.paper, wm: 0.6, taper: 0.5, blob: 0 });
      D.lineP([E(-mw2 - 0.1, my0 - 0.12), E(-mw2 - 0.02, my0 + 0.02), E(-mw2 - 0.08, my0 + 0.12)], { wm: 0.55, taper: 0.7 });
      D.lineP([E(mw2 + 0.1, my0 - 0.12), E(mw2 + 0.02, my0 + 0.02), E(mw2 + 0.08, my0 + 0.12)], { wm: 0.55, taper: 0.7 });
      D.lineP(ell(-0.66 * rx, 0.1 * ry, 0.08 * rx, 0.08 * rx, 0, 1.6, R, { drift: -0.4 }), { wm: 0.42, taper: 0.5 });
      D.lineP(ell(0.66 * rx, 0.08 * ry, 0.08 * rx, 0.08 * rx, 3, 1.6, R, { drift: -0.4 }), { wm: 0.42, taper: 0.5 });
    } else {   // crossed
      D.fillP(ellPoly(0, 0, rx * 0.98, ry * 0.98, 22, R, 0.05), { mode: 'scribble', outline: false, wm: 0.9, gap: D.w * 1.9, angle: -0.35 });
      D.lineP(ell(0, 0, rx * 1.05, ry * 1.05, -2.2, 1.2, R, { drift: 0.05 }), { wm: 1.0, taper: 0.4 });
      D.lineP([E(-1.15, -1.0), E(-0.1, -0.05), E(1.2, 1.1)], { wm: 1.9, taper: 0.4 });
      D.lineP([E(1.1, -1.1), E(0.05, 0.02), E(-1.2, 1.05)], { wm: 1.9, taper: 0.4 });
    }
    D.end();
  };

  DO.crown = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'crown', x, y, scale, o), R = D.R, np = def(o.points, 4), i;
    var bw = 72, base = 38, pts = [[-bw + R.n() * 3, base]];
    var tips = [];
    for (i = 0; i < np; i++) {
      var u = np === 1 ? 0.5 : i / (np - 1), tx = lerp(-bw - 4, bw + 4, u) + R.n() * 4, ty = -45 - (np % 2 && i === (np - 1) / 2 ? 14 : 0) + R.n() * 7;
      pts.push([tx, ty]); tips.push([tx, ty]);
      if (i < np - 1) { var vx = lerp(-bw, bw, (i + 0.5) / (np - 1)) + R.n() * 4; pts.push([vx, 2 + R.n() * 6]); }
    }
    pts.push([bw + R.n() * 3, base + R.n() * 3]);
    pts.push([-bw + 6, base + 3 + R.n() * 2]);
    pts.push([-bw - 2, base - 6]);
    D.line(pts, { sharp: true, taper: 0.35 });
    D.line([[-bw + 2, 20 + R.n() * 2], [0, 18 + R.n() * 3], [bw - 2, 19 + R.n() * 2]], { wm: 0.7, taper: 0.4 });
    for (i = 0; i < np; i++) D.dot(tips[i][0], tips[i][1] - 7, 7 + R() * 3);
    for (i = 0; i < 3; i++) {
      var jx = lerp(-bw * 0.6, bw * 0.6, i / 2) + R.n() * 4;
      if (i === 1) D.fill(ellPoly(jx, 29, 7, 6, 8, R, 0.1), { mode: 'solid', outline: false });
      else D.line(ell(jx, 29, 6, 5.5, R() * 6, 1.2, R), { wm: 0.5, taper: 0.3 });
    }
    D.end();
  };

  DO.halo = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'halo', x, y, scale, o), R = D.R;
    D.line(ell(0, 0, 78, 22, R.r(2.4, 3.2), R.r(1.15, 1.35), R, { drift: 0.07, irr: 0.04, per: 16 }), { wm: 0.9, taper: 0.5 });
    if (o.ticks !== false) {
      var n = def(o.nTicks, 5);
      for (var i = 0; i < n; i++) {
        var a = -Math.PI + 0.55 + (i / (n - 1)) * (Math.PI - 1.1) + R.n() * 0.08;
        var r0 = R.r(1.12, 1.2), r1 = r0 + R.r(0.18, 0.3);
        D.line([[Math.cos(a) * 78 * r0, Math.sin(a) * 22 * r0 - 9], [Math.cos(a) * 78 * r1, Math.sin(a) * 22 * r1 - 26]], { wm: 0.55, taper: 0.7, blob: 0.15 });
      }
    }
    D.end();
  };

  DO.eye = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'eye', x, y, scale, o), R = D.R, i;
    var W = 82, up = R.r(42, 52), lo = R.r(30, 38);
    var upper = [[-W - 6, 4], [-W * 0.5, -up * 0.85], [0, -up], [W * 0.5, -up * 0.8], [W + 8, 2]];
    var lower = [[-W + 2, -3], [-W * 0.45, lo * 0.85], [0, lo], [W * 0.5, lo * 0.8], [W + 4, -4]];
    D.line(upper, { wm: 1.05, taper: 0.4 });
    D.line(lower, { wm: 0.85, taper: 0.6 });
    var look = def(o.look, R.r(-0.4, 0.4)), ix = Math.cos(look) * 14, iy = Math.sin(look) * 6 + 2, ir = 30;
    D.line(ell(ix, iy, ir, ir * 0.97, R.r(-2.5, -1.5), 1.12, R, { irr: 0.05 }), { wm: 0.7, taper: 0.4 });
    D.dot(ix + 2, iy + 2, 13);
    if (o.highlight !== false) D.fill(ellPoly(ix - 3, iy - 3, 4, 4, 6, R, 0.1), { mode: 'solid', outline: false, ink: D.paper });
    var nl = def(o.lashes, 7);
    for (i = 0; i < nl; i++) {
      var u = (i + 0.5) / nl, px = lerp(-W * 0.82, W * 0.82, u), py = -up * Math.sqrt(1 - Math.pow(px / W, 2)) * 0.98;
      var ang = -Math.PI / 2 + (u - 0.5) * 1.9 + R.n() * 0.12, len = R.r(18, 30) * (1 - Math.abs(u - 0.5) * 0.6);
      D.line([[px, py], [px + Math.cos(ang) * len * 0.5, py + Math.sin(ang) * len * 0.55 - 2], [px + Math.cos(ang) * len, py + Math.sin(ang) * len]], { wm: 0.55, taper: 0.85, blob: 0.6 });
    }
    if (o.lower !== false) for (i = 0; i < 3; i++) {
      var px2 = lerp(-W * 0.35, W * 0.35, i / 2) + R.n() * 4, py2 = lo * Math.sqrt(1 - Math.pow(px2 / W, 2));
      D.line([[px2, py2 + 2], [px2 + R.n() * 4, py2 + R.r(10, 15)]], { wm: 0.45, taper: 0.8 });
    }
    D.end();
  };

  // arrow: opts.curve 'straight'|'curved'|'loop', bend, head 'v'|'double'|'tri', len (px), to:[x2,y2] (absolute, overrides len/rot)
  DO.arrow = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), ox = o;
    if (o.to) {   // from (x,y) to o.to: centre it and derive rotation and length
      var dx = o.to[0] - x, dy = o.to[1] - y;
      ox = Object.assign({}, o, { rot: Math.atan2(dy, dx), len: Math.hypot(dx, dy) });
      x = (x + o.to[0]) / 2; y = (y + o.to[1]) / 2;
    }
    var D = begin(g, 'arrow', x, y, S, ox), R = D.R, i;
    var L = def(ox.len, 200 * S) / S / 2, kind = o.curve || 'curved', bend = def(o.bend, kind === 'straight' ? 0.05 : 0.38);
    var pts = [], n = 10;
    if (kind === 'loop') {
      // run in, throw one loop over the top, run out
      var lr = L * 0.3, lx = -L * 0.05;
      pts = [[-L, L * 0.1], [-L * 0.55, -L * 0.02], [lx - lr * 0.2, -lr * 0.25], [lx + lr * 0.55, -lr * 1.2], [lx, -lr * 2.0], [lx - lr * 0.6, -lr * 1.25],
        [lx + lr * 0.1, -lr * 0.3], [L * 0.5, -bend * L * 0.4], [L, -L * 0.15]];
      pts = pts.map(function (p) { return [p[0] + R.n() * 2, p[1] + R.n() * 2]; });
    } else {
      for (i = 0; i <= n; i++) {
        var u = i / n;
        pts.push([lerp(-L, L, u), -Math.sin(u * Math.PI) * bend * L * 0.9 + (1 - u) * bend * L * 0.25 + R.n() * 1.2]);
      }
    }
    D.line(pts, { taper: 0.15, wm: 1 });
    var e = pts[pts.length - 1], p = pts[pts.length - 2], dir = Math.atan2(e[1] - p[1], e[0] - p[0]);
    var hl = def(o.headLen, 46) * R.r(0.85, 1.15), sp = R.r(0.48, 0.66), head = o.head || 'v';
    var h1 = [e[0] - Math.cos(dir - sp) * hl, e[1] - Math.sin(dir - sp) * hl], h2 = [e[0] - Math.cos(dir + sp * R.r(0.85, 1.15)) * hl * R.r(0.85, 1.1), e[1] - Math.sin(dir + sp) * hl];
    var tip = [e[0] + Math.cos(dir) * 4, e[1] + Math.sin(dir) * 4];
    if (head === 'tri') D.fill([h1, tip, h2, lerpP(h1, h2, 0.5)], { mode: 'solid', outline: true, wm: 0.6, sharp: true });
    else {
      D.line([h1, tip, h2], { sharp: true, wm: 1.05, taper: 0.5 });
      if (head === 'double') D.line([[h1[0] + 5, h1[1] + R.n() * 4], [tip[0] - 2, tip[1] + 3], [h2[0] + 4, h2[1] + R.n() * 4]], { sharp: true, wm: 0.8, taper: 0.6 });
    }
    D.end();
  };

  // star: opts.variant 'outline'|'filled'|'hatch'|'burst', points
  DO.star = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'star', x, y, scale, o), R = D.R, v = o.variant || 'outline', np = def(o.points, 5), i;
    var a0 = -Math.PI / 2 + R.n() * 0.15, poly = [];
    for (i = 0; i < np * 2; i++) {
      var a = a0 + i / (np * 2) * 6.2832 + R.n() * 0.06, r = (i % 2 ? R.r(34, 44) : R.r(82, 98));
      poly.push([Math.cos(a) * r, Math.sin(a) * r]);
    }
    if (v === 'burst') {
      for (i = 0; i < np * 2; i++) {
        var b = a0 + i / (np * 2) * 6.2832 + R.n() * 0.1, r1 = i % 2 ? R.r(50, 65) : R.r(80, 98);
        D.line([[Math.cos(b) * 12, Math.sin(b) * 12], [Math.cos(b) * r1, Math.sin(b) * r1]], { wm: 0.95, taper: 0.7 });
      }
      D.dot(0, 0, 12);
    } else {
      if (v === 'filled') D.fill(poly, { mode: 'marker', outline: false });
      if (v === 'hatch') D.fill(poly, { mode: 'hatch', outline: false });
      var tr = poly.concat(poly.slice(0, R.i(2, 4)).map(function (p) { return [p[0] * 1.07 + R.n() * 3, p[1] * 1.07 + R.n() * 3]; }));
      D.line(tr, { sharp: true, taper: 0.5 });
    }
    D.end();
  };

  // bolt: opts.fill 'hatch'|'solid'|'none'
  DO.bolt = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'bolt', x, y, scale, o), R = D.R, j = function () { return R.n() * 4; };
    var P = [[-22 + j(), -98], [42 + j(), -98 + j()], [10 + j(), -28 + j()], [48 + j(), -30 + j()], [-34 + j(), 100], [-6 + j(), 8 + j()], [-46 + j(), 10 + j()]];
    var f = o.fill || 'hatch';
    if (f === 'solid') D.fill(P, { mode: 'solid', outline: false });
    else if (f === 'hatch') D.fill(P, { mode: 'hatch', outline: false, wm: 0.9, angle: -0.5 });
    D.line(closeOver(P, 0.3), { sharp: true, taper: 0.45 });
    D.end();
  };

  DO.xmark = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'xmark', x, y, scale, o), R = D.R;
    D.line([[-62 + R.n() * 6, -66], [R.n() * 6, R.n() * 6], [68, 62 + R.n() * 6]], { wm: 1.55, taper: 0.55 });
    D.line([[64 + R.n() * 6, -60], [R.n() * 6, 4], [-60, 72 + R.n() * 6]], { wm: 1.45, taper: 0.65, dry: 0.6 });
    D.end();
  };

  // circleScribble: encircle something. opts.rx, opts.ry (px), loops (default ~1.35)
  DO.circleScribble = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'circleScribble', x, y, S, o), R = D.R;
    var rx = def(o.rx, 100 * S), ry = def(o.ry, 62 * S), loops = def(o.loops, R.r(1.2, 1.55));
    var pts = ell(0, 0, rx, ry, R.r(-2.8, -2.0), loops, R, { drift: 0.08, irr: 0.05, per: 16, rot: R.n() * 0.12 });
    var e = pts[pts.length - 1], p = pts[pts.length - 2];
    pts.push([e[0] + (e[0] - p[0]) * 1.4 + rx * 0.06, e[1] + (e[1] - p[1]) * 1.4 - ry * 0.04]);
    D.lineP(pts, { taper: 0.75 });
    D.end();
  };

  // underline: opts.len (px), variant 'single'|'double'|'wavy'|'scratch'
  DO.underline = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'underline', x, y, S, o), R = D.R, L = def(o.len, 220 * S) / 2, v = o.variant || 'single', i, pts = [];
    var rise = R.r(-0.06, -0.01) * L;
    if (v === 'wavy') {
      for (i = 0; i <= 26; i++) { var u = i / 26; pts.push([lerp(-L, L, u), rise * (u * 2 - 1) + Math.sin(u * 6.28 * R.r(3, 4)) * 8 * Math.sqrt(S)]); }
      D.lineP(pts, { taper: 0.6 });
    } else if (v === 'scratch') {
      for (i = 0; i < 7; i++) { var u2 = i / 6; pts.push([lerp(-L, L, u2) + (i % 2 ? -0.06 * L : 0.06 * L), rise * (u2 * 2 - 1) + (i % 2 ? 7 : -3) * Math.sqrt(S)]); }
      D.lineP(pts, { taper: 0.6, sharp: true });
    } else {
      D.lineP([[-L - 4, -rise * 0.9 + R.n() * 2], [0, R.n() * 3], [L + 8, rise + R.n() * 2]], { taper: 0.7 });
      if (v === 'double') D.lineP([[-L * 0.8, -rise * 0.7 + 14 * Math.sqrt(S)], [L * 0.1, 15 * Math.sqrt(S)], [L * 0.95, rise * 1.2 + 13 * Math.sqrt(S)]], { taper: 0.8, wm: 0.85 });
    }
    D.end();
  };

  // crossOut: for text. opts.len (px), h (px), variant 'strike'|'scribble'|'x'
  DO.crossOut = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'crossOut', x, y, S, o), R = D.R, L = def(o.len, 220 * S) / 2, H = def(o.h, 50 * S) / 2, v = o.variant || 'strike', i;
    if (v === 'scribble') {
      var pts = [], n = Math.max(6, Math.round(L * 2 / (D.w * 1.6)));
      for (i = 0; i <= n; i++) pts.push([lerp(-L - 6, L + 6, i / n) + R.n() * 3, (i % 2 ? H * R.r(0.75, 1.05) : -H * R.r(0.75, 1.05))]);
      D.lineP(pts, { sharp: true, taper: 0.4, wm: 0.9 });
      D.lineP([[-L - 10, H * 0.1], [0, -H * 0.2], [L + 12, H * 0.05]], { taper: 0.6 });
    } else if (v === 'x') {
      D.lineP([[-L, -H * 1.1], [L, H * 1.2]], { taper: 0.5, wm: 1.2 });
      D.lineP([[L * 1.02, -H * 1.15], [-L, H * 1.1]], { taper: 0.6, wm: 1.2 });
    } else {
      D.lineP([[-L - 10, H * 0.25 + R.n() * 2], [0, R.n() * 3], [L + 10, -H * 0.2]], { taper: 0.5, wm: 1.1 });
      D.lineP([[L + 6, -H * 0.05], [0, H * 0.15 + R.n() * 3], [-L - 4, H * 0.1]], { taper: 0.7, wm: 0.9 });
    }
    D.end();
  };

  // speechSquiggle: a crude speech balloon with squiggle "writing" in it; variant 'balloon'|'lines' (sound lines))))
  DO.speechSquiggle = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'speechSquiggle', x, y, scale, o), R = D.R, v = o.variant || 'balloon', i, j;
    if (v === 'lines') {
      for (i = 0; i < 3; i++) {
        var r = 34 + i * 30, sp = 0.75 - i * 0.08, pts = [];
        for (j = 0; j <= 6; j++) { var a = -sp + 2 * sp * j / 6; pts.push([-70 + Math.cos(a) * r, Math.sin(a) * r * 1.1 + R.n()]); }
        D.line(pts, { taper: 0.7, wm: 0.95 });
      }
      D.end(); return;
    }
    var side = def(o.tail, -1), rx = 96, ry = 58, pts2 = [];
    var ac = Math.PI / 2 - side * 0.62, gapA = 0.2;                 // where the tail leaves the balloon
    var a0 = ac + side * gapA, total = 6.2832 - 2 * gapA;
    for (i = 0; i <= 26; i++) {
      var aa = a0 + side * (i / 26) * total, rr = 1 + 0.05 * Math.sin(aa * 3 + 1) + R.n() * 0.015;
      pts2.push([Math.cos(aa) * rx * rr, Math.sin(aa) * ry * rr]);
    }
    D.line(pts2, { taper: 0.1 });
    var tail = [Math.cos(ac) * rx + side * 24 + R.n() * 4, Math.sin(ac) * ry + 54 + R.n() * 4];
    var back = [Math.cos(a0) * rx, Math.sin(a0) * ry];
    D.line([pts2[pts2.length - 2], pts2[pts2.length - 1], tail, back, [back[0] - side * 16, back[1] + 1]], { taper: 0.6, sharp: true, blob: 0 });
    if (o.text !== false) {
      for (i = 0; i < 3; i++) {
        var yy = -22 + i * 22, half = (i === 2 ? 40 : 62) + R.n() * 6, sq = [];
        var m = Math.round(half / 6);
        for (j = 0; j <= m * 2; j++) sq.push([-half + j * (half / m) + R.n(), yy + (j % 2 ? -5 : 5) * R.r(0.6, 1.2)]);
        D.line(sq, { wm: 0.42, taper: 0.5, blob: 0.4, skip: 0.3 });
      }
    }
    D.end();
  };

  function heartPts(cx, cy, s, R) {
    var pts = [], a0 = R.r(-0.1, 0.1);
    for (var i = 0; i <= 24; i++) {
      var t = Math.PI + (i / 24) * 6.2832 + a0;   // start at bottom tip
      var hx = 16 * Math.pow(Math.sin(t), 3), hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
      pts.push([cx + hx * s * (1 + R.n() * 0.03), cy + hy * s * (1 + R.n() * 0.03)]);
    }
    pts.push([cx + 6 * s, cy + 6 * s]);
    return pts;
  }
  // hearts: opts.n (1..5)
  DO.hearts = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'hearts', x, y, scale, o), R = D.R, n = def(o.n, 3);
    var spots = [[0, 0, 4.2], [-66, -48, 2.1], [64, -58, 1.7], [70, 50, 1.6], [-70, 46, 1.4]];
    for (var i = 0; i < Math.min(n, 5); i++) {
      var s = spots[i], cx = s[0] + R.n() * 5, cy = s[1] + R.n() * 5, sz = (n === 1 ? 5.2 : s[2]) * R.r(0.9, 1.1);
      var hp = heartPts(cx, cy, sz, R);
      var fm = i === 0 ? (o.fill || 'hatch') : (i % 2 ? 'solid' : 'none');
      if (fm === 'solid') D.fill(hp.slice(0, 24), { mode: 'solid', outline: false });
      else if (fm === 'hatch') D.fill(hp.slice(0, 24), { mode: 'hatch', outline: false, wm: 0.75 });
      D.line(hp, { wm: i === 0 ? 1 : 0.75, taper: 0.4 });
    }
    D.end();
  };

  // flowers: crude daisies. opts.n (1..3), stem (bool)
  DO.flowers = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'flowers', x, y, scale, o), R = D.R, n = def(o.n, 3), i, k;
    var spots = n === 1 ? [[0, -20, 1.3]] : [[-38, -30, 1], [48, -48, 0.8], [10, 40, 0.65]];
    for (i = 0; i < Math.min(n, 3); i++) {
      var s = spots[i], cx = s[0] + R.n() * 4, cy = s[1] + R.n() * 4, sz = s[2], np = R.i(5, 7), a0 = R() * 6.28;
      if (o.stem !== false && i < 2) {
        var sx = cx + R.n() * 10;
        D.line([[cx, cy + 12 * sz], [cx + 6 * sz, cy + 60 * sz], [sx - 4, cy + 110 * sz]], { wm: 0.6 * Math.sqrt(sz), taper: 0.5 });
        var ly = cy + 70 * sz, ls = R.s();
        D.line([[cx + 4 * sz, ly], [cx + ls * 26 * sz, ly - 18 * sz], [cx + ls * 34 * sz, ly - 6 * sz], [cx + 6 * sz, ly + 6 * sz]], { wm: 0.5, taper: 0.5 });
      }
      for (k = 0; k < np; k++) {
        var a = a0 + k / np * 6.2832 + R.n() * 0.1, pl = R.r(26, 34) * sz, pw = R.r(0.28, 0.4);
        var p0 = [cx + Math.cos(a - pw) * 11 * sz, cy + Math.sin(a - pw) * 11 * sz];
        var pt = [cx + Math.cos(a) * pl, cy + Math.sin(a) * pl];
        var p1 = [cx + Math.cos(a + pw) * 11 * sz, cy + Math.sin(a + pw) * 11 * sz];
        var m0 = [cx + Math.cos(a - pw * 0.7) * pl * 0.75, cy + Math.sin(a - pw * 0.7) * pl * 0.75], m1 = [cx + Math.cos(a + pw * 0.7) * pl * 0.75, cy + Math.sin(a + pw * 0.7) * pl * 0.75];
        D.line([p0, m0, pt, m1, p1], { wm: 0.55 * Math.sqrt(sz), taper: 0.4, blob: 0.4 });
      }
      D.fill(ellPoly(cx, cy, 10 * sz, 9 * sz, 9, R, 0.12), { mode: i === 0 ? 'scribble' : 'solid', outline: i === 0, wm: 0.5 });
    }
    D.end();
  };

  // spikes: a punk burst around a shape. opts.rx, opts.ry (px), n, variant 'zigzag'|'rays'
  DO.spikes = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'spikes', x, y, S, o), R = D.R, i;
    var rx = def(o.rx, 70 * S), ry = def(o.ry, 52 * S), n = def(o.n, 16), v = o.variant || 'zigzag';
    var a0 = R() * 6.28, pts = [];
    if (v === 'rays') {
      for (i = 0; i < n; i++) {
        var a = a0 + i / n * 6.2832 + R.n() * 0.08, r0 = 1.14 + R() * 0.06, r1 = r0 + R.r(0.25, 0.55);
        D.lineP([[Math.cos(a) * rx * r0, Math.sin(a) * ry * r0], [Math.cos(a) * rx * r1, Math.sin(a) * ry * r1]], { taper: 0.75, wm: 0.9 });
      }
    } else {
      for (i = 0; i <= n * 2 + 1; i++) {
        var b = a0 + i / (n * 2) * 6.2832 + R.n() * 0.03;
        var rr = i % 2 ? R.r(1.38, 1.8) : R.r(1.08, 1.16);
        var px = Math.cos(b) * (rx * rr + (i % 2 ? 10 * S : 0)), py = Math.sin(b) * (ry * rr + (i % 2 ? 10 * S : 0));
        pts.push([px, py]);
      }
      D.lineP(pts, { sharp: true, taper: 0.4 });
    }
    D.end();
  };

  // zigzag: opts.len (px), amp (px), n peaks, variant 'single'|'double'
  DO.zigzag = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'zigzag', x, y, S, o), R = D.R, L = def(o.len, 220 * S) / 2, A = def(o.amp, 26 * S), n = def(o.n, 8), pts = [], i;
    for (i = 0; i <= n; i++) pts.push([lerp(-L, L, i / n) + R.n() * 3, (i % 2 ? A : -A) * R.r(0.8, 1.15)]);
    D.lineP(pts, { sharp: true, taper: 0.4 });
    if (o.variant === 'double') D.lineP(pts.map(function (p) { return [p[0] + 4, p[1] + A * 1.3]; }), { sharp: true, taper: 0.5, wm: 0.7 });
    D.end();
  };

  // scribbleFill: scribbles an area. opts.rx, opts.ry (px) for an ellipse, or opts.path (px, relative to x,y); passes 1|2; gap
  DO.scribbleFill = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'scribbleFill', x, y, S, o), R = D.R;
    var path = o.path || ellPoly(0, 0, def(o.rx, 85 * S), def(o.ry, 60 * S), 18, R, 0.07);
    var passes = def(o.passes, 1), ang = def(o.angle, -0.5 + R.n() * 0.2);
    D.fillP(path, { mode: 'scribble', outline: false, angle: ang, gap: def(o.gap, D.w * 1.25), over: 0.8 });
    if (passes > 1) D.fillP(path, { mode: 'scribble', outline: false, angle: ang + 1.3, gap: def(o.gap, D.w * 1.25) * 1.6, wm: 0.8 });
    D.end();
  };

  // antennae: on top of a head; (x, y) is the top of the head. variant 'bobble'|'curly'|'spring'
  DO.antennae = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'antennae', x, y, scale, o), R = D.R, v = o.variant || 'bobble', i;
    [-1, 1].forEach(function (s) {
      var bx = s * R.r(16, 26), tx = s * R.r(48, 66), ty = -R.r(110, 135);
      if (v === 'spring') {
        var pts = [], n = 9;
        for (i = 0; i <= n; i++) { var u = i / n; pts.push([lerp(bx, tx, u) + (i % 2 ? 12 : -12) * (i > 0 && i < n ? 1 : 0), lerp(0, ty, u)]); }
        D.line(pts, { sharp: true, wm: 0.7, taper: 0.2 });
        D.dot(tx, ty - 6, 10);
      } else {
        var c = [lerp(bx, tx, 0.4) - s * 18, ty * 0.55];
        D.line([[bx, 4], c, [tx, ty]], { wm: 0.75, taper: v === 'curly' ? 0 : 0.2, blob: 0.8 });
        if (v === 'curly') {
          D.line(ell(tx + s * 10, ty - 2, 13, 12, s > 0 ? Math.PI : 0, 1.6, R, { dir: s, drift: -0.35 }), { wm: 0.6, taper: 0.6 });
        } else D.dot(tx + R.n() * 2, ty - 8, R.r(10, 14));
      }
    });
    D.end();
  };

  // horns: devil horns; (x, y) is the top of the head. variant 'devil'|'ram', fill 'hatch'|'solid'|'none'
  DO.horns = function (g, x, y, scale, o) {
    o = o || {};
    var D = begin(g, 'horns', x, y, scale, o), R = D.R, v = o.variant || 'devil', f = o.fill || 'solid';
    [-1, 1].forEach(function (s) {
      if (v === 'ram') {      // a curl that rolls up, out and back in
        var pts = [], c = [s * 62, -24], base = [s * 22, 4];
        var th0 = Math.atan2(base[1] - c[1], base[0] - c[0]), r0 = Math.hypot(base[0] - c[0], base[1] - c[1]);
        for (var i = 0; i <= 28; i++) {
          var u = i / 28, th = th0 + s * u * 6.2832 * 1.25, r = r0 * (1 - 0.72 * u) * (1 + R.n() * 0.03);
          pts.push([c[0] + Math.cos(th) * r, c[1] + Math.sin(th) * r]);
        }
        D.line(pts, { wm: 1.15, taper: 0.85, dry: 0.5 });
        return;
      }
      var b0 = [s * 30, 6], b1 = [s * 72, -4], tip = [s * R.r(70, 84), -R.r(88, 104)];
      var outer = [b1, [s * 92, -42], [s * 92, -72], tip];
      var inner = [tip, [s * 66, -60], [s * 46, -30], b0];
      var poly = outer.concat(inner.slice(1));
      if (f === 'solid') D.fill(poly, { mode: 'solid', outline: false });
      else if (f === 'hatch') D.fill(poly, { mode: 'hatch', outline: false, wm: 0.75, angle: s * 0.7 });
      D.line(outer.concat(inner.slice(1)).concat([[b0[0] + s * 8, b0[1] + 3]]), { taper: 0.3, wm: 0.9 });
    });
    D.end();
  };

  // stitches: fake sewn seam. opts.len (px) along x, or opts.path (px, relative); gap; variant 'ticks'|'x'|'running'
  DO.stitches = function (g, x, y, scale, o) {
    o = o || {};
    var S = def(scale, 1), D = begin(g, 'stitches', x, y, S, o), R = D.R, v = o.variant || 'ticks', i;
    var L = def(o.len, 230 * S) / 2;
    var path = o.path || [[-L, R.n() * 3], [-L / 3, R.n() * 5 - 3], [L / 3, R.n() * 5 + 3], [L, R.n() * 3]];
    var C = resample(path, 2, false), A = arcLen(C), N = normals(C), total = A[A.length - 1];
    var gap = def(o.gap, 26 * Math.sqrt(S)), h = def(o.h, 15 * Math.sqrt(S));
    if (v !== 'running') D.lineP(path, { wm: 0.55, taper: 0.3, blob: 0.3 });
    var j = 0;
    for (var s = gap * 0.5; s < total; s += gap * R.r(0.85, 1.15)) {
      while (j < A.length - 1 && A[j] < s) j++;
      var p = C[j], nn = N[j], tt = [nn[1], -nn[0]], sk = R.n() * 0.25;
      if (v === 'x') {
        D.lineP([[p[0] - nn[0] * h - tt[0] * h * 0.6, p[1] - nn[1] * h - tt[1] * h * 0.6], [p[0] + nn[0] * h + tt[0] * h * 0.6, p[1] + nn[1] * h + tt[1] * h * 0.6]], { wm: 0.6, taper: 0.4, blob: 0.4 });
        D.lineP([[p[0] - nn[0] * h + tt[0] * h * 0.6, p[1] - nn[1] * h + tt[1] * h * 0.6], [p[0] + nn[0] * h - tt[0] * h * 0.6, p[1] + nn[1] * h - tt[1] * h * 0.6]], { wm: 0.6, taper: 0.4, blob: 0.4 });
      } else if (v === 'running') {
        var q = C[Math.min(C.length - 1, j + Math.round(gap * 0.28))];
        D.lineP([p, q], { wm: 0.7, taper: 0.2, blob: 0.5 });
      } else {
        D.lineP([[p[0] - nn[0] * h + tt[0] * h * sk, p[1] - nn[1] * h + tt[1] * h * sk], [p[0] + nn[0] * h - tt[0] * h * sk, p[1] + nn[1] * h - tt[1] * h * sk]], { wm: 0.62, taper: 0.4, blob: 0.5 });
      }
    }
    D.end();
  };

  // ------------------------------------------------------------------ registry
  Z.list = ['face', 'mask', 'crown', 'halo', 'eye', 'arrow', 'star', 'bolt', 'xmark', 'circleScribble', 'underline', 'crossOut',
    'speechSquiggle', 'hearts', 'flowers', 'spikes', 'zigzag', 'scribbleFill', 'antennae', 'horns', 'stitches'];
  Z.variants = {
    face: { eyes: ['open', 'x', 'spiral', 'dot', 'black', 'mixed'], mouth: ['grin', 'scream', 'flat', 'wobbly', 'frown'], brows: [false, 'angry', 'worried', 'raised'], sweat: [false, true] },
    mask: { variant: ['monster', 'cyclops', 'grin', 'crossed'] },
    crown: { points: [4, 3, 5] },
    arrow: { curve: ['curved', 'straight', 'loop'], head: ['v', 'double', 'tri'] },
    star: { variant: ['outline', 'filled', 'hatch', 'burst'] },
    bolt: { fill: ['hatch', 'solid', 'none'] },
    underline: { variant: ['single', 'double', 'wavy', 'scratch'] },
    crossOut: { variant: ['strike', 'scribble', 'x'] },
    speechSquiggle: { variant: ['balloon', 'lines'] },
    spikes: { variant: ['zigzag', 'rays'] },
    zigzag: { variant: ['single', 'double'] },
    antennae: { variant: ['bobble', 'curly', 'spring'] },
    horns: { variant: ['devil', 'ram'], fill: ['solid', 'hatch', 'none'] },
    stitches: { variant: ['ticks', 'x', 'running'] },
    fill: { mode: ['solid', 'marker', 'hatch', 'cross', 'scribble'] }
  };
  Z.list.forEach(function (k) { Z[k] = DO[k]; });
  Z.draw = function (g, name, x, y, scale, opts) {
    var f = DO[name];
    if (!f) throw new Error('ZDOODLE: no doodle "' + name + '"');
    return f(g, x, y, scale, opts || {});
  };

  root.ZDOODLE = Z;
})(typeof window !== 'undefined' ? window : globalThis);
