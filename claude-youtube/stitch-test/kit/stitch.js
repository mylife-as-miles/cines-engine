/* =============================================================================
   STITCH: hand embroidery on linen, in Canvas 2D            kit/stitch.js  v1.1
   Stitch Test. Plain script, attaches the global `STITCH`. Deterministic:
   everything is seeded (mulberry32); there is no Math.random and no clock.
   Look: design/refs/reference_detail.jpg. Sheet: src/SHEET_stitches.html.
   =============================================================================

   CONVENTIONS
   g        a CanvasRenderingContext2D (kits assume 1920x1080, any size works).
   pts      a polyline [[x,y], [x,y], ...]. STITCH.smooth(pts) makes curves.
   path     a closed polygon (pts), or an array of rings [[pts],[pts]] (even-odd,
            so an inner ring is a hole). Close it or not: both work.
   angle    DEGREES. 0 = threads run left-right, 90 = threads run top-bottom.
   colour   a key of STITCH.C ('brick', 'rose', 'mustard', ...) or '#rrggbb'.
   t        seconds. The boil steps at 12 fps: step = floor(t*12). The layout of
            threads comes from `seed`; end-point jitter (about 0.5-1.5 px) and the
            sheen come from (seed, step), so within one step a frame is identical
            and every step re-stitches slightly. The fabric never moves.
   seed     integer. Defaults to a hash of the geometry: PASS ONE for any shape
            whose points move (a posed limb), so it keeps its threads.
   boil     jitter amplitude in px (default 1). 0 freezes the stitching.
   cycle    optional: wrap the boil step (e.g. 4) so cached states repeat.
   sheen    0..1.5 strength of the light along each thread (default 1).
   Light comes from the upper left; threads across that light shine more.
   Draw order = stacking order: fills first, then outlines, then details.

   FABRIC
   STITCH.fabric(g, w, h, {seed, tone, weave, contrast, hoop, crease, vignette}) -> canvas
       Cream linen: supersampled plain weave (warp ribs), slubs in stretches,
       soft light. Built once per option set (~0.4 s at 1920x1080), cached,
       then drawImage'd (~1 ms). tone: 'linen' (default) | 'oat' | 'white' |
       'natural' | 'grey' | '#rrggbb'. weave: thread pitch px (default 2.7).
       contrast: weave contrast (default 1.3). vignette: 0..0.2 (default 0.07).
       hoop: true | {cx, cy, r} soft shadow of an embroidery hoop rim.
       crease: true | {x0, y0, x1, y1, width} a soft fold. g = null only builds.

   COLOUR
   STITCH.C   the palette: brick, red, wine, rose, blush, coral, peach,
              mustard, yellow, lemon, ochre, brown, maroon, leaf (= green), sage,
              moss, teal, sky, denim, black, charcoal, grey, cream, white.
              Keep to a few per frame: brick/red/rose, mustard/yellow, leaf, black,
              cream; sky only now and then.
   STITCH.thread(colour, tone?) -> {base, light, dark, mid, deep, glow[3], rgb}
              CSS strings for a thread's sheen; tone -1..1 = darker/lighter dye lot.

   LINE STITCHES  fn(g, pts, {colour, w, len, t, seed, boil, sheen, hand, closed})
   w = thread width px (default 3.4), len = stitch length px, hand = sideways
   wobble of stitch ends px (default 0.9). Stitches land exactly on sharp corners.
   STITCH.running   dashes with gaps (gap = space between dashes, default len*0.65)
   STITCH.back      continuous joined stitches, a small hole at each join. Outlines.
   STITCH.stem      overlapping slanted stitches, rope-like (slant). Stems, outlines.
   STITCH.chain     loops (len = loop length, width = loop fatness 1)
   STITCH.split     each stitch pierces the end of the last
   STITCH.couching  a thick laid thread (lay = its width, default w*2.3) tacked
                    every len (tack: 'bar' (default) | 'x', tackColour)
   STITCH.column    satin column along a path {width, gap, slant, taper 0..0.5,
                    widthFn(f 0..1)}: thick outlines, arches, letters, hair locks
   STITCH.line(g, pts, {style: 'running'|'back'|'stem'|'chain'|'split'|'couching'|'column', ...})
   STITCH.outline(g, path, {style, ...})   the same, closed (every ring)

   FILLS  fn(g, path, opts) for a closed path
   STITCH.satin(g, path, {colour, angle | dirField, gap, t, seed, sheen, edge,
                maxLen, split, len, shade, gaps, doubles, tilt, shadow})
       Threads laid edge to edge across the shape (angle, default 90). Each thread
       is darker at its edges, lighter in the body, with twisted-floss highlights.
       gap: thread pitch px (default 3; thread width = gap*1.32). edge: ragged
       ends px (default 1.8). gaps / doubles: chance of a thin spot where the cloth
       shows / a doubled thread (0.012 / 0.04). tilt: lean of each stitch (0.55).
       maxLen (default 64; 0 = never split): longer spans become long-and-short,
       split:'stagger' (default) or 'band' (rows break on the same lines: knits).
       dirField(x, y) -> degrees or [dx, dy]: directional long-and-short of
       stitches about `len` px (default 26) for hair, fur, swirls.
       shade(x, y) -> -1..1: form shading (lighter dye lot and more sheen where
       positive), e.g. a puff sleeve or a round fruit.
   STITCH.stripes(g, path, {colours:[...], angle, band, threads:'along'|'across',
                  phase, divider:{colour, style, w}, ...satin opts})
       Striped satin. angle = direction of the stripes (default 90, vertical);
       band = width px or a list of widths (one per colour). 'along': threads
       run with the stripes (a skirt); 'across': threads cross them and break at
       each stripe edge (a knit). divider: a stem (or other) line on each edge.
   STITCH.fillStitch(g, path, {type:'tatami'|'seed', colour, angle, w, len, gap, space, spacing})
       tatami: rows of offset running stitches (lawns, walls). seed: scattered
       pairs of tiny stitches (sand, speckle).
   STITCH.crossStitch(g, path, {colour, cell, w, origin:[x,y]})  cells inside path
   STITCH.crossGrid(g, x, y, cell, rows, map, opts)  rows: ['..x..', ...],
       map: {x: 'rose', ...}. A cross-stitch pattern.
   STITCH.lattice(g, path, {colour, spacing, angle, angle2, w, tack})  trellis, baskets
   STITCH.fill(g, path, {type:'satin'|'stripes'|'tatami'|'seed'|'cross'|'lattice', ...})
   STITCH.shape(g, path, {t, seed, fill:{type, ...}, outline:{style, ...}})  both

   SINGLE STITCHES  (opts: colour, w, t, seed, boil, sheen)
   STITCH.frenchKnot(g, x, y, r, opts)     dots, eyes, flower centres
   STITCH.lazyDaisy(g, x, y, len, angleDeg, {width, ...})   petal loop from (x,y)
   STITCH.fly(g, x, y, size, angleDeg, {tail, ...})   V opening toward angle (grass)
   STITCH.straight(g, x0, y0, x1, y1, opts)   one long stitch (loose hair, rays)
   STITCH.star(g, x, y, r, {points, angle, ...})
   STITCH.cross(g, x, y, size, opts)
   STITCH.daisy(g, x, y, r, {petals, centre, knots, angle, ...})   lazy-daisy flower
   STITCH.fern(g, pts, {size, spacing, spread, ...})   stem stitch + paired leaves

   LETTERING  (own single-stroke font: letters are polylines in code, no font files)
   STITCH.text(g, str, x, y, size, {colour, style:'back'|'chain'|'stem'|'split'|
               'running'|'satin', align:'left'|'center'|'right', w, len, track,
               wobble, t, seed})
       y = baseline, size = capital height px. A-Z, a-z, 0-9 and . , ; : ! ? ' " - – —
       · … ‘ ’ “ ” / ( ) + & # * = %. 'satin' is the thick title style. Dots are French knots.
       Returns the width.  STITCH.textWidth(str, size, {track})

   PATHS
   STITCH.smooth(pts, closed, n)   Catmull-Rom through pts
   STITCH.circle(cx, cy, r, n) / ellipse(cx, cy, rx, ry, rotDeg, n) / rect(x, y, w, h)
   STITCH.roundRect(x, y, w, h, r) / arc(cx, cy, rx, ry, a0Deg, a1Deg, n)
   STITCH.blob(cx, cy, r, {seed, wobble, n, rx, ry})   an organic closed shape
   STITCH.wave(x0, y0, x1, y1, amp, waves, n)   a wavy line
   STITCH.move(pts, dx, dy), STITCH.inside(path, x, y), STITCH.bounds(path),
   STITCH.spans(path, angleDeg, x, y) -> [[p0, p1], ...] where a line crosses a path

   SPEED  (a satin fill costs about 1 ms per 5000 px2; line stitches are cheap)
   STITCH.cache(key, w, h, drawFn) -> canvas: drawFn(g, canvas) runs once per key.
   STITCH.cached(g, key, x, y, w, h, t, drawFn, cycle)
       Draws region (x, y, w, h) through a per-boil-step offscreen cache:
       drawFn(g, tStep) draws in page coordinates, once per step (or per
       step % cycle). Use it for sets, props and anything still: with cycle 4
       a full stitched 1080p set costs ~2 ms a frame after its first 4 steps.
   STITCH.cacheLimit (pixels, LRU), STITCH.clearCache(), STITCH.quality (1; <= 0.5
   drops twisted highlights and loose fibres for fast previews),
   STITCH.step(t, cycle), STITCH.rng(seed), STITCH.hash(...), STITCH.canvas(w, h)
   ========================================================================== */
(function (root) {
  'use strict';
  const S = {};
  S.version = '1.1';
  S.FPS = 12;
  S.quality = 1;   // 1 = full; 0.5 or less = draft (no twisted highlights or loose fibres), for previews
  const PI = Math.PI, TAU = PI * 2, D2R = PI / 180;
  // The light comes from the upper left. (LX, LY) points toward it.
  const LX = -0.6, LY = -0.8;
  const SX = 0.7, SY = 1.0;              // cast shadow offset of a thread
  const SHADOW = 'rgba(60,40,22,0.24)';
  const LIGHT_AZ = Math.atan2(LY, LX);

  // ---------------------------------------------------------------- random
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hash() {
    let h = 0x811c9dc5;
    for (let i = 0; i < arguments.length; i++) {
      const a = arguments[i];
      if (typeof a === 'string') {
        for (let k = 0; k < a.length; k++) { h ^= a.charCodeAt(k); h = Math.imul(h, 0x01000193); }
      } else {
        const v = Math.round((+a || 0) * 64) | 0;
        h ^= v & 0xffff; h = Math.imul(h, 0x01000193);
        h ^= (v >>> 16) & 0xffff; h = Math.imul(h, 0x01000193);
      }
      h ^= h >>> 13;
    }
    return h >>> 0;
  }
  S.hash = hash;
  S.rng = function (seed) { return mulberry32(hash(seed)); };
  S.step = function (t, cycle) {
    const s = Math.floor((t || 0) * S.FPS + 1e-6);
    return cycle ? ((s % cycle) + cycle) % cycle : s;
  };
  function streams(seed, kind, o) {
    const st = S.step(o.t, o.cycle);
    return { R: mulberry32(hash(seed, kind)), J: mulberry32(hash(seed, kind, st, 'boil')) };
  }
  function autoSeed(pts) {
    if (!pts || !pts.length) return 1;
    const m = pts[(pts.length / 2) | 0], l = pts[pts.length - 1];
    return hash(pts.length, pts[0][0], pts[0][1], m[0], m[1], l[0], l[1]);
  }

  function mk(w, h) {
    w = Math.max(1, Math.ceil(w)); h = Math.max(1, Math.ceil(h));
    if (typeof document !== 'undefined') {
      const c = document.createElement('canvas'); c.width = w; c.height = h; return c;
    }
    return new OffscreenCanvas(w, h);
  }
  S.canvas = mk;

  // ---------------------------------------------------------------- colour
  const C = S.C = {
    brick: '#a63f2f', red: '#c23a44', wine: '#8c3442', rose: '#dc6b7b', blush: '#eba5a3',
    coral: '#e0654f', peach: '#efb48e',
    mustard: '#d99f1b', yellow: '#ebc634', lemon: '#f1db6b', ochre: '#b37f22',
    brown: '#6b3f24', maroon: '#6a2420',
    leaf: '#2e8450', green: '#2e8450', sage: '#7aa36a', moss: '#566f2e', teal: '#2f7d78',
    sky: '#79a9d1', denim: '#47709e',
    black: '#1e1b1c', charcoal: '#3d3738', grey: '#8d8781', cream: '#f2e9cf', white: '#f8f4e8'
  };
  function rgbOf(c) {
    if (Array.isArray(c)) return c;
    let h = C[c] || c || '#000';
    if (h[0] === '#') h = h.slice(1);
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    const n = parseInt(h, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  S.rgb = rgbOf;
  const cl = (v) => (v < 0 ? 0 : v > 255 ? 255 : v | 0);
  const css = (r) => 'rgb(' + cl(r[0]) + ',' + cl(r[1]) + ',' + cl(r[2]) + ')';
  const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  function satur(a, k) {
    const m = (a[0] + a[1] + a[2]) / 3;
    return [m + (a[0] - m) * k, m + (a[1] - m) * k, m + (a[2] - m) * k];
  }
  S.css = css;
  const palCache = {};
  S.thread = function (c, tone) {
    const key = (Array.isArray(c) ? c.join(',') : c) + '|' + (tone || 0);
    if (palCache[key]) return palCache[key];
    let rgb = rgbOf(c);
    if (tone) rgb = tone > 0 ? mix(rgb, [255, 250, 236], tone) : mul(rgb, 1 + tone);
    const lum = (0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]) / 255;
    const light = satur(mix(rgb, [255, 249, 232], lum < 0.2 ? 0.30 : lum > 0.8 ? 0.55 : 0.40), 0.9);
    const dark = lum > 0.8 ? mix(mul(rgb, 0.80), [150, 120, 80], 0.08) : satur(mul(rgb, lum < 0.2 ? 0.55 : 0.68), 1.12);
    const deep = mul(rgb, lum > 0.8 ? 0.62 : 0.42);
    const darkRGB = lum > 0.8 ? mix(mul(rgb, 0.80), [150, 120, 80], 0.08) : satur(mul(rgb, lum < 0.2 ? 0.55 : 0.68), 1.12);
    const mid = mix(rgb, darkRGB, 0.8);
    const glow = [0, 0.1, 0.2].map((k) => css(mix(rgb, light, k)));
    return (palCache[key] = { base: css(rgb), light: css(light), dark: css(dark), mid: css(mid), deep: css(deep), glow: glow, rgb: rgb, lum: lum });
  };
  const TONES = [-0.14, -0.055, 0.03, 0.1];
  function tonePals(c) { return TONES.map((k) => S.thread(c, k)); }

  // ---------------------------------------------------------------- geometry
  function ringsOf(path) {
    if (!path || !path.length) return [];
    return Array.isArray(path[0][0]) ? path : [path];
  }
  function measure(pts) {
    const P = [pts[0]], cum = [0];
    for (let i = 1; i < pts.length; i++) {
      const a = P[P.length - 1], b = pts[i];
      const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (d < 1e-6) continue;
      P.push(b); cum.push(cum[cum.length - 1] + d);
    }
    return { pts: P, cum: cum, total: cum[cum.length - 1] };
  }
  function at(m, s) {
    const cum = m.cum, P = m.pts, n = cum.length;
    if (n < 2) return [P[0][0], P[0][1], 1, 0];
    if (s < 0) s = 0; if (s > m.total) s = m.total;
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (cum[mid] <= s) lo = mid; else hi = mid; }
    const L = cum[hi] - cum[lo] || 1e-9, f = (s - cum[lo]) / L, a = P[lo], b = P[hi];
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[0] - a[0]) / L, (b[1] - a[1]) / L];
  }
  function closeRing(pts) {
    const a = pts[0], b = pts[pts.length - 1];
    return (Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.01) ? pts : pts.concat([a]);
  }
  // split a polyline at sharp corners, so stitches land exactly on them
  function pieces(pts, deg) {
    const lim = Math.cos((deg || 38) * D2R), out = [];
    let cur = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      cur.push(pts[i]);
      if (i < pts.length - 1) {
        const a = pts[i - 1], b = pts[i], c = pts[i + 1];
        const ux = b[0] - a[0], uy = b[1] - a[1], vx = c[0] - b[0], vy = c[1] - b[1];
        const lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy);
        if (lu > 1e-6 && lv > 1e-6 && (ux * vx + uy * vy) / (lu * lv) < lim) { out.push(cur); cur = [pts[i]]; }
      }
    }
    if (cur.length > 1) out.push(cur);
    return out;
  }
  function insideRings(rings, x, y) {
    let c = false;
    for (const r of rings) {
      for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
        const xi = r[i][0], yi = r[i][1], xj = r[j][0], yj = r[j][1];
        if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
      }
    }
    return c;
  }
  S.inside = function (path, x, y) { return insideRings(ringsOf(path), x, y); };
  function boundsOf(rings) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const r of rings) for (const p of r) {
      if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1];
    }
    return { x: x0, y: y0, w: x1 - x0, h: y1 - y0, x0, y0, x1, y1 };
  }
  S.bounds = function (path) { return boundsOf(ringsOf(path)); };
  // project polygon edges into a frame rotated by ang (u along, v across)
  function project(rings, ang) {
    const ca = Math.cos(ang), sa = Math.sin(ang), E = [];
    let vmin = 1e9, vmax = -1e9, umin = 1e9, umax = -1e9;
    for (const r of rings) {
      const n = r.length;
      for (let i = 0; i < n; i++) {
        const p = r[i], q = r[(i + 1) % n];
        const pu = p[0] * ca + p[1] * sa, pv = -p[0] * sa + p[1] * ca;
        const qu = q[0] * ca + q[1] * sa, qv = -q[0] * sa + q[1] * ca;
        if (pv === qv && pu === qu) continue;
        E.push(pu, pv, qu, qv);
        if (pv < vmin) vmin = pv; if (pv > vmax) vmax = pv; if (pu < umin) umin = pu; if (pu > umax) umax = pu;
      }
    }
    return { E, ca, sa, vmin, vmax, umin, umax };
  }
  function crossings(P, v) {
    const E = P.E, xs = [];
    for (let i = 0; i < E.length; i += 4) {
      const pv = E[i + 1], qv = E[i + 3];
      if ((pv <= v && qv > v) || (qv <= v && pv > v)) xs.push(E[i] + ((v - pv) / (qv - pv)) * (E[i + 2] - E[i]));
    }
    return xs.sort((a, b) => a - b);
  }
  // spans of the line (direction angDeg, through point px,py) inside path
  S.spans = function (path, angDeg, px, py) {
    const P = project(ringsOf(path), angDeg * D2R);
    const v = -px * P.sa + py * P.ca, xs = crossings(P, v), out = [];
    for (let i = 0; i + 1 < xs.length; i += 2) {
      out.push([[xs[i] * P.ca - v * P.sa, xs[i] * P.sa + v * P.ca], [xs[i + 1] * P.ca - v * P.sa, xs[i + 1] * P.sa + v * P.ca]]);
    }
    return out;
  };

  // ---------------------------------------------------------------- shapes
  S.smooth = function (pts, closed, n) {
    n = n || 8;
    const N = pts.length;
    if (N < 3) return pts.map((p) => p.slice());
    const get = (i) => (closed ? pts[((i % N) + N) % N] : pts[Math.max(0, Math.min(N - 1, i))]);
    const out = [], segs = closed ? N : N - 1;
    for (let i = 0; i < segs; i++) {
      const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
      }
    }
    if (!closed) out.push(pts[N - 1].slice());
    return out;
  };
  S.ellipse = function (cx, cy, rx, ry, rotDeg, n) {
    n = n || Math.max(16, Math.ceil((rx + ry) * 0.5));
    const r = (rotDeg || 0) * D2R, cr = Math.cos(r), sr = Math.sin(r), out = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU, x = Math.cos(a) * rx, y = Math.sin(a) * ry;
      out.push([cx + x * cr - y * sr, cy + x * sr + y * cr]);
    }
    return out;
  };
  S.circle = function (cx, cy, r, n) { return S.ellipse(cx, cy, r, r, 0, n); };
  S.rect = function (x, y, w, h) { return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]; };
  S.arc = function (cx, cy, rx, ry, a0, a1, n) {
    n = n || Math.max(6, Math.ceil(Math.abs(a1 - a0) / 6));
    const out = [];
    for (let i = 0; i <= n; i++) { const a = (a0 + ((a1 - a0) * i) / n) * D2R; out.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); }
    return out;
  };
  S.roundRect = function (x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    return [].concat(
      S.arc(x + w - r, y + r, r, r, -90, 0, 6), S.arc(x + w - r, y + h - r, r, r, 0, 90, 6),
      S.arc(x + r, y + h - r, r, r, 90, 180, 6), S.arc(x + r, y + r, r, r, 180, 270, 6));
  };
  S.blob = function (cx, cy, r, o) {
    o = o || {};
    const R = mulberry32(hash(o.seed || 7, 'blob')), n = o.n || 9, wob = o.wobble != null ? o.wobble : 0.18, pts = [];
    const rx = o.rx || r, ry = o.ry || r;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU, k = 1 + (R() - 0.5) * 2 * wob;
      pts.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]);
    }
    return S.smooth(pts, true, 6);
  };
  S.wave = function (x0, y0, x1, y1, amp, waves, n) {
    n = n || 60;
    const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, out = [];
    for (let i = 0; i <= n; i++) {
      const f = i / n, s = Math.sin(f * TAU * (waves || 1)) * (amp || 0);
      out.push([x0 + dx * f + nx * s, y0 + dy * f + ny * s]);
    }
    return out;
  };
  S.move = function (pts, dx, dy) { return pts.map((p) => [p[0] + dx, p[1] + dy]); };

  // ---------------------------------------------------------------- thread drawing
  function ln(g, x0, y0, x1, y1) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }
  function facingOf(ux, uy) { return Math.abs(ux * LY - uy * LX); } // 1 = across the light: catches it

  // one straight stitch, drawn now (used where stitch order matters)
  function seg(g, c, x0, y0, x1, y1, w, pal) {
    w = w || c.w; pal = pal || c.pal;
    const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 0.001, ux = dx / L, uy = dy / L;
    let nx = -uy, ny = ux;
    if (nx * LX + ny * LY < 0) { nx = -nx; ny = -ny; }
    g.lineCap = 'round';
    g.strokeStyle = SHADOW; g.lineWidth = w * 1.25; ln(g, x0 + SX, y0 + SY, x1 + SX, y1 + SY);
    g.strokeStyle = pal.dark; g.lineWidth = w; ln(g, x0, y0, x1, y1);
    const e = Math.min(w * 0.24, L * 0.22), o1 = w * 0.07;
    g.strokeStyle = pal.base; g.lineWidth = w * 0.6;
    ln(g, x0 + ux * e + nx * o1, y0 + uy * e + ny * o1, x1 - ux * e + nx * o1, y1 - uy * e + ny * o1);
    if (w >= 4.2 && L > w * 1.6) { // floss strands
      g.strokeStyle = pal.dark; g.globalAlpha = 0.32; g.lineWidth = Math.max(0.6, w * 0.08);
      for (const k of [-0.2, 0.17]) ln(g, x0 + ux * e * 1.5 + nx * w * k, y0 + uy * e * 1.5 + ny * w * k, x1 - ux * e * 1.5 + nx * w * k, y1 - uy * e * 1.5 + ny * w * k);
      g.globalAlpha = 1;
    }
    const sh = c.sheen * (0.5 + 0.5 * facingOf(ux, uy)) * (0.7 + 0.5 * c.J());
    if (sh > 0.04 && L > w * 0.7) {
      const a0 = 0.1 + 0.12 * c.J(), a1 = 0.7 + 0.18 * c.J(), o2 = w * 0.15;
      // soft glow, then twisted highlights
      g.globalAlpha = Math.min(1, sh * 0.22); g.strokeStyle = pal.light; g.lineWidth = w * 0.6;
      ln(g, x0 + dx * a0 * 0.6 + nx * w * 0.06, y0 + dy * a0 * 0.6 + ny * w * 0.06, x0 + dx * (a1 + 0.08) + nx * w * 0.06, y0 + dy * (a1 + 0.08) + ny * w * 0.06);
      g.globalAlpha = Math.min(1, sh * 0.85); g.lineWidth = w * 0.27;
      g.beginPath();
      if (w >= 2 && L > w * 2.2) twistDashes(g, x0, y0, x1, y1, w, a0, a1, (c.R() * 4294967296) | 0, c.J(), o2 * 0.7);
      else { g.moveTo(x0 + dx * a0 + nx * o2, y0 + dy * a0 + ny * o2); g.lineTo(x0 + dx * a1 + nx * o2, y0 + dy * a1 + ny * o2); }
      g.stroke();
      g.globalAlpha = 1;
    }
  }

  // a thread laid along a curve (loops, couched threads). sheen only where it faces the light
  function threadPath(g, c, pts, w, pal, closed, twist) {
    pal = pal || c.pal;
    const tp = (dx, dy) => {
      g.beginPath(); g.moveTo(pts[0][0] + dx, pts[0][1] + dy);
      for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0] + dx, pts[i][1] + dy);
      if (closed) g.closePath();
    };
    g.lineCap = 'round'; g.lineJoin = 'round';
    tp(SX, SY); g.strokeStyle = SHADOW; g.lineWidth = w * 1.25; g.stroke();
    tp(0, 0); g.strokeStyle = pal.dark; g.lineWidth = w; g.stroke();
    tp(0, 0); g.strokeStyle = pal.base; g.lineWidth = w * 0.6; g.stroke();
    const n = pts.length - (closed ? 0 : 1);
    if (twist) {
      g.beginPath();
      for (let i = 0; i < n; i++) {
        const a = pts[i], b = pts[(i + 1) % pts.length];
        const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
        if (L < 0.01) continue;
        const ux = dx / L, uy = dy / L, nx = -uy, ny = ux, step = w * 0.75;
        for (let s = (i * 0.37 % 1) * step; s < L; s += step) {
          const x = a[0] + ux * s, y = a[1] + uy * s;
          g.moveTo(x + nx * w * 0.42 - ux * w * 0.3, y + ny * w * 0.42 - uy * w * 0.3);
          g.lineTo(x - nx * w * 0.42 + ux * w * 0.3, y - ny * w * 0.42 + uy * w * 0.3);
        }
      }
      g.strokeStyle = pal.deep; g.globalAlpha = 0.45; g.lineWidth = Math.max(0.6, w * 0.13); g.stroke(); g.globalAlpha = 1;
    }
    g.beginPath();
    for (let i = 0; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
      if (L < 0.01) continue;
      const ux = dx / L, uy = dy / L;
      if (facingOf(ux, uy) < 0.5) continue;
      let nx = -uy, ny = ux;
      if (nx * LX + ny * LY < 0) { nx = -nx; ny = -ny; }
      const o2 = w * 0.16;
      g.moveTo(a[0] + nx * o2, a[1] + ny * o2); g.lineTo(b[0] + nx * o2, b[1] + ny * o2);
    }
    g.strokeStyle = pal.light; g.globalAlpha = Math.min(1, 0.75 * c.sheen * (0.8 + 0.4 * c.J())); g.lineWidth = w * 0.26;
    if (w >= 2) { g.setLineDash([w * 1.1, w * 0.5]); g.lineDashOffset = c.J() * w * 1.6; }
    g.stroke(); g.setLineDash([]);
    g.globalAlpha = 1;
  }

  // Many parallel threads at once (satin, columns, fills). Batched by colour
  // bucket and layer: shadow, dark edge, body, sheen core, loose fibres.
  // T: [{x0,y0,x1,y1,b,sh,a0,a1}], pals[b]
  function drawThreads(g, T, pals, w, o) {
    if (!T.length) return;
    o = o || {};
    g.save();
    g.lineCap = 'round'; g.lineJoin = 'round';
    if (o.shadow !== false) {
      g.beginPath();
      for (const s of T) { g.moveTo(s.x0 + SX, s.y0 + SY); g.lineTo(s.x1 + SX, s.y1 + SY); }
      g.strokeStyle = SHADOW; g.lineWidth = w * 1.3; g.stroke();
    }
    const groups = pals.map(() => []);
    for (const s of T) (groups[s.b] || groups[0]).push(s);
    // edges between threads: full dark for line work, softer for satin
    g.lineWidth = w;
    const edgeKey = o.soft ? 'mid' : 'dark';
    for (let b = 0; b < pals.length; b++) {
      const G = groups[b]; if (!G.length) continue;
      g.beginPath();
      for (const s of G) { g.moveTo(s.x0, s.y0); g.lineTo(s.x1, s.y1); }
      g.strokeStyle = pals[b][edgeKey]; g.stroke();
    }
    // bodies, slightly inset so the ends read darker where they enter the cloth;
    // a thread that catches more light gets a lighter body
    g.lineWidth = w * (o.body || 0.62); g.lineCap = 'butt';
    const lvOf = (sh) => (sh < 0.33 ? 0 : sh < 0.66 ? 1 : 2);
    for (let b = 0; b < pals.length; b++) {
      const G = groups[b]; if (!G.length) continue;
      for (let lv = 0; lv < 3; lv++) {
        g.beginPath(); let any = false;
        for (const s of G) {
          if (lvOf(s.sh) !== lv) continue;
          const dx = s.x1 - s.x0, dy = s.y1 - s.y0, L = Math.hypot(dx, dy) || 1, e = Math.min(w * 0.35, L * 0.25) / L;
          g.moveTo(s.x0 + dx * e, s.y0 + dy * e); g.lineTo(s.x1 - dx * e, s.y1 - dy * e);
          any = true;
        }
        if (any) { g.strokeStyle = pals[b].glow[lv]; g.stroke(); }
      }
    }
    // sheen: twisted-floss highlights (or a plain core), three strengths
    g.lineCap = 'round';
    const core = o.core || 0.3, twist = o.twist !== false && w >= 2 && S.quality > 0.5;
    g.lineWidth = w * core;
    for (let b = 0; b < pals.length; b++) {
      const G = groups[b]; if (!G.length) continue;
      for (let lv = 0; lv < 3; lv++) {
        g.beginPath(); let any = false;
        for (const s of G) {
          if (lvOf(s.sh) !== lv || s.sh < 0.06) continue;
          if (twist) twistDashes(g, s.x0, s.y0, s.x1, s.y1, w, s.a0, s.a1, s.rs, s.ph, w * 0.1);
          else {
            const dx = s.x1 - s.x0, dy = s.y1 - s.y0, L = Math.hypot(dx, dy) || 1;
            let nx = -dy / L, ny = dx / L;
            if (nx * LX + ny * LY < 0) { nx = -nx; ny = -ny; }
            const off = w * 0.14;
            g.moveTo(s.x0 + dx * s.a0 + nx * off, s.y0 + dy * s.a0 + ny * off);
            g.lineTo(s.x0 + dx * s.a1 + nx * off, s.y0 + dy * s.a1 + ny * off);
          }
          any = true;
        }
        if (!any) continue;
        g.globalAlpha = [0.36, 0.64, 0.92][lv] * (o.sheenK || 1);
        g.strokeStyle = pals[b].light; g.stroke();
      }
    }
    g.globalAlpha = 1;
    // loose fibres: fine strands lying across a few threads
    if (o.fuzz !== 0 && S.quality > 0.5) {
      const R = mulberry32(hash(T.length, T[0].x0, 'fz'));
      const fz = o.fuzz != null ? o.fuzz : 0.22;
      for (let pass = 0; pass < 2; pass++) {
        g.beginPath();
        for (let i = pass; i < T.length; i += 2) {
          if (R() > fz) continue;
          const s = T[i], dx = s.x1 - s.x0, dy = s.y1 - s.y0, L = Math.hypot(dx, dy) || 1;
          const nx = -dy / L, ny = dx / L, a = R() * 0.6, b2 = a + 0.2 + R() * 0.4, o1 = (R() - 0.5) * w * 0.9, o2 = o1 + (R() - 0.5) * w * 1.6;
          g.moveTo(s.x0 + dx * a + nx * o1, s.y0 + dy * a + ny * o1);
          g.lineTo(s.x0 + dx * b2 + nx * o2, s.y0 + dy * b2 + ny * o2);
        }
        g.lineWidth = Math.max(0.5, w * 0.16);
        g.globalAlpha = pass ? 0.28 : 0.35;
        g.strokeStyle = pass ? pals[0].deep : pals[pals.length - 1].light; g.stroke();
      }
      g.globalAlpha = 1;
    }
    g.restore();
  }
  S._drawThreads = drawThreads;
  // one soft shadow under a whole fill (cheaper than one per thread)
  function shapeShadow(g, rings, k) {
    g.save(); g.beginPath();
    for (const r of rings) { g.moveTo(r[0][0] + SX * k, r[0][1] + SY * k); for (let i = 1; i < r.length; i++) g.lineTo(r[i][0] + SX * k, r[i][1] + SY * k); g.closePath(); }
    g.fillStyle = SHADOW; g.fill('evenodd'); g.restore();
  }

  function threadRec(T, x0, y0, x1, y1, b, sh, R, ph) {
    T.push({ x0, y0, x1, y1, b, sh, a0: 0.1 + R() * 0.14, a1: 0.68 + R() * 0.2, rs: (R() * 4294967296) | 0, ph: ph || 0 });
  }
  // twisted-floss highlights: short slanted dashes along a thread, from a0 to a1 of its length
  function twistDashes(g, x0, y0, x1, y1, w, a0, a1, seed, ph, off) {
    const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
    let nx = -uy, ny = ux;
    if (nx * LX + ny * LY < 0) { nx = -nx; ny = -ny; }
    let st = seed | 0;
    const rnd = () => ((st = (Math.imul(st, 1664525) + 1013904223) | 0) >>> 0) / 4294967296;
    let pos = a0 * L + (ph + rnd()) * w * 0.8;
    const end = a1 * L, k = w * 0.22;
    while (pos < end) {
      const dl = Math.min(end - pos, w * (0.9 + rnd() * 1.2));
      const ox = nx * off, oy = ny * off;
      g.moveTo(x0 + ux * pos + ox - nx * k, y0 + uy * pos + oy - ny * k);
      g.lineTo(x0 + ux * (pos + dl) + ox + nx * k, y0 + uy * (pos + dl) + oy + ny * k);
      pos += dl + w * (0.45 + rnd() * 0.8);
    }
  }

  // ---------------------------------------------------------------- fills
  // soft low-frequency noise in 0..1, for patches of light and dye across a fill
  function lowNoise(seed, scale) {
    const R = mulberry32(hash(seed, 'low')), f = [], k = TAU / (scale || 60);
    for (let i = 0; i < 3; i++) f.push([k * (0.6 + R() * 0.8) * Math.cos(R() * TAU), k * (0.6 + R() * 0.8) * Math.sin(R() * TAU), R() * TAU]);
    return (x, y) => 0.5 + (Math.sin(x * f[0][0] + y * f[0][1] + f[0][2]) * 0.45 + Math.sin(x * f[1][0] + y * f[1][1] + f[1][2]) * 0.35 + Math.sin(x * f[2][0] * 2.1 + y * f[2][1] * 2.1 + f[2][2]) * 0.2) * 0.5;
  }
  const DEF_GAP = 3.0, WIDTH_K = 1.32;   // satin thread pitch and thread width / pitch

  // scanline satin: threads at angle ang across rings
  function scanThreads(rings, angDeg, o, R, J, T, colourAt) {
    const ang = angDeg * D2R, P = project(rings, ang), ca = P.ca, sa = P.sa;
    const gap = o.gap || DEF_GAP, boil = o.boil != null ? o.boil : 1, edge = o.edge != null ? o.edge : 1.8;
    const gapsP = o.gaps != null ? o.gaps : 0.012, dblP = o.doubles != null ? o.doubles : 0.04;
    const maxLen = o.maxLen === 0 ? 1e9 : (o.maxLen || 64), split = o.split || 'stagger';
    const sheen = (o.sheen != null ? o.sheen : 1) * (0.55 + 0.45 * Math.abs(Math.sin(ang - LIGHT_AZ)));
    const nt = TONES.length, tilt = o.tilt != null ? o.tilt : 0.55, shade = o.shade;
    const N1 = lowNoise(hash(o._seed || 0, 'tone'), 70), N2 = lowNoise(hash(o._seed || 0, 'sheen'), 46);
    const jit = () => (J() * 2 - 1) * boil;
    const emit = (a, b, va, vb, ci, endA, endB) => {
      if (endA) a -= edge * (R() * 1.3 - 0.4); else a -= 1 + R() * 2.5;
      if (endB) b += edge * (R() * 1.3 - 0.4); else b += 1 + R() * 2.5;
      a += jit(); b += jit();
      va += jit() * 0.35; vb += jit() * 0.35;
      if (b - a < 0.8) return;
      const x0 = a * ca - va * sa, y0 = a * sa + va * ca, x1 = b * ca - vb * sa, y1 = b * sa + vb * ca;
      const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
      const sv = shade ? Math.max(-1, Math.min(1, shade(mx, my))) : 0;
      const tb = Math.max(0, Math.min(nt - 1, Math.floor((N1(mx, my) * 0.75 + R() * 0.45 + sv * 0.55) * nt - 0.1)));
      const sh = sheen * (0.2 + 1.1 * N2(mx, my)) * (0.6 + 0.5 * R()) * (0.8 + 0.4 * J()) * (1 + sv * 0.9);
      threadRec(T, x0, y0, x1, y1, ci * nt + tb, sh, R, J());
    };
    let k = 0;
    for (let v = P.vmin + gap * (0.35 + R() * 0.3); v < P.vmax; v += gap * (0.85 + R() * 0.3), k++) {
      const xs = crossings(P, v);
      for (let i = 0; i + 1 < xs.length; i += 2) {
        const u0 = xs[i], u1 = xs[i + 1], L = u1 - u0;
        if (L < 0.6) continue;
        // cut points
        let cuts = [u0];
        if (o._cuts) {
          for (const c0 of o._cuts(u0, u1)) cuts.push(c0 + (R() - 0.5) * 1.4);
        } else if (L > maxLen) {
          const n = Math.ceil(L / maxLen), pl = L / n;
          if (split === 'band') {
            for (let j = 1; j < n; j++) cuts.push(u0 + pl * j + (R() - 0.5) * pl * 0.12);
          } else {
            const off = R();
            for (let j = 0; j <= n; j++) { const c0 = u0 + pl * (j + off) + (R() - 0.5) * pl * 0.3; if (c0 > u0 + pl * 0.25 && c0 < u1 - pl * 0.25) cuts.push(c0); }
          }
        }
        cuts.push(u1);
        cuts.sort((x, y) => x - y);
        for (let j = 0; j + 1 < cuts.length; j++) {
          const a = cuts[j], b = cuts[j + 1];
          const ci = colourAt ? colourAt(v, (a + b) / 2, P) : 0;
          if (ci < 0) continue;
          let a2 = a, b2 = b;
          if (R() < gapsP) { // a thin spot: the stitch stops short and the cloth shows
            if (b - a < 24) continue;
            if (R() < 0.5) a2 += 4 + R() * 10; else b2 -= 4 + R() * 10;
          }
          // each stitch leans a little: the needle never lands on a perfect line
          const lean = (R() - 0.5) * gap * tilt * Math.min(1, (b - a) / 20);
          const va = v + (R() - 0.5) * gap * 0.3 - lean, vb = v + (R() - 0.5) * gap * 0.3 + lean;
          emit(a2, b2, va, vb, ci, j === 0 && a2 === a, j === cuts.length - 2 && b2 === b);
          if (R() < dblP) emit(a + R() * 3, b - R() * 3, va + gap * 0.5, vb + gap * 0.4, ci, j === 0, j === cuts.length - 2);
        }
      }
    }
    return P;
  }

  // directional long-and-short: stitches follow dirField(x, y)
  function fieldThreads(rings, field, o, R, J, T) {
    const gap = o.gap || DEF_GAP, len = o.len || 26, boil = o.boil != null ? o.boil : 1, edge = o.edge != null ? o.edge : 1.4;
    const B = boundsOf(rings), cell = Math.sqrt(gap * len * 0.55), nt = TONES.length;
    const N1 = lowNoise(hash(o._seed || 0, 'tone'), 70), N2 = lowNoise(hash(o._seed || 0, 'sheen'), 46);
    const end = (x, y, dx, dy, d) => {
      if (insideRings(rings, x + dx * d, y + dy * d)) return [d, false];
      let lo = 0, hi = d;
      for (let i = 0; i < 7; i++) { const m = (lo + hi) / 2; if (insideRings(rings, x + dx * m, y + dy * m)) lo = m; else hi = m; }
      return [lo, true];
    };
    for (let y = B.y0 - cell * 0.5; y < B.y1; y += cell) {
      for (let x = B.x0 - cell * 0.5; x < B.x1; x += cell) {
        let px = x + R() * cell, py = y + R() * cell;
        if (!insideRings(rings, px, py)) { px = x + R() * cell; py = y + R() * cell; if (!insideRings(rings, px, py)) continue; }
        let f = field(px, py), a = Array.isArray(f) ? Math.atan2(f[1], f[0]) : f * D2R;
        a += (R() - 0.5) * 0.1;
        const dx = Math.cos(a), dy = Math.sin(a), L = len * (0.6 + R() * 0.65);
        const e0 = end(px, py, -dx, -dy, L * 0.5), e1 = end(px, py, dx, dy, L * 0.5);
        let d0 = e0[0] + (e0[1] ? edge * (R() * 1.3 - 0.4) : 0) + (J() * 2 - 1) * boil;
        let d1 = e1[0] + (e1[1] ? edge * (R() * 1.3 - 0.4) : 0) + (J() * 2 - 1) * boil;
        if (d0 + d1 < 1) continue;
        const sv = o.shade ? Math.max(-1, Math.min(1, o.shade(px, py))) : 0;
        const tb = Math.max(0, Math.min(nt - 1, Math.floor((N1(px, py) * 0.75 + R() * 0.45 + sv * 0.55) * nt - 0.1)));
        const sh = (o.sheen != null ? o.sheen : 1) * (0.55 + 0.45 * Math.abs(Math.sin(a - LIGHT_AZ))) * (0.25 + 1.0 * N2(px, py)) * (0.6 + 0.5 * R()) * (0.8 + 0.4 * J()) * (1 + sv * 0.9);
        threadRec(T, px - dx * d0, py - dy * d0, px + dx * d1, py + dy * d1, tb, sh, R, J());
      }
    }
  }

  S.satin = function (g, path, o) {
    o = o || {};
    const rings = ringsOf(path); if (!rings.length) return [];
    const seed = o.seed != null ? o.seed : autoSeed(rings[0]);
    const { R, J } = streams(seed, 'satin', o);
    const T = [], oo = Object.assign({ _seed: seed }, o);
    if (o.dirField) fieldThreads(rings, o.dirField, oo, R, J, T);
    else scanThreads(rings, o.angle != null ? o.angle : 90, oo, R, J, T, null);
    const pals = tonePals(o.colour || 'rose'), w = (o.gap || DEF_GAP) * WIDTH_K;
    if (o._collect) { o._collect.push({ T, pals, w }); return T; }
    if (o.shadow !== false) shapeShadow(g, rings, 1.6);
    drawThreads(g, T, pals, w, Object.assign({ soft: true }, o, { shadow: false }));
    return T;
  };

  function bandIndex(pos, bands, n) {
    if (!Array.isArray(bands)) return ((Math.floor(pos / bands) % n) + n) % n;
    const tot = bands.reduce((a, b) => a + b, 0);
    let p = ((pos % tot) + tot) % tot;
    for (let i = 0; i < bands.length; i++) { if (p < bands[i]) return i % n; p -= bands[i]; }
    return 0;
  }
  function bandEdges(lo, hi, bands, phase) {
    const out = [], list = Array.isArray(bands) ? bands : [bands];
    const tot = list.reduce((a, b) => a + b, 0);
    let p = lo - (((lo - phase) % tot) + tot) % tot, i = 0;
    while (p < hi) { if (p > lo) out.push(p); p += list[i % list.length]; i++; }
    return out;
  }
  S.stripes = function (g, path, o) {
    o = o || {};
    const rings = ringsOf(path); if (!rings.length) return;
    const colours = o.colours || ['mustard', 'brick'], band = o.band || 16, n = colours.length;
    const sAng = o.angle != null ? o.angle : 90, across = o.threads === 'across';
    const seed = o.seed != null ? o.seed : autoSeed(rings[0]);
    const { R, J } = streams(seed, 'stripes', o);
    const T = [], pals = [].concat.apply([], colours.map(tonePals)), phase = o.phase || 0;
    const oo = Object.assign({ _seed: seed }, o);
    let P;
    if (!across) {
      P = scanThreads(rings, sAng, oo, R, J, T, (v, u, P2) => bandIndex(v - P2.vmin + phase, band, n));
    } else {
      // threads run across the stripes and break at each stripe edge
      const Pp = project(rings, (sAng + 90) * D2R);
      oo._cuts = (u0, u1) => bandEdges(u0, u1, band, Pp.umin + phase);
      P = scanThreads(rings, sAng + 90, oo, R, J, T, (v, u) => bandIndex(u - Pp.umin + phase, band, n));
    }
    const w = (o.gap || DEF_GAP) * WIDTH_K;
    if (o._collect) o._collect.push({ T, pals, w });
    else { if (o.shadow !== false) shapeShadow(g, rings, 1.6); drawThreads(g, T, pals, w, Object.assign({ soft: true }, o, { shadow: false })); }
    // dividers on the stripe edges
    if (o.divider) {
      const d = o.divider, Pd = project(rings, sAng * D2R);
      const edges = bandEdges(Pd.vmin, Pd.vmax, band, Pd.vmin + phase);
      edges.forEach((v, i) => {
        const xs = crossings(Pd, v);
        for (let j = 0; j + 1 < xs.length; j += 2) {
          const a = [xs[j] * Pd.ca - v * Pd.sa, xs[j] * Pd.sa + v * Pd.ca], b = [xs[j + 1] * Pd.ca - v * Pd.sa, xs[j + 1] * Pd.sa + v * Pd.ca];
          S.line(g, [a, b], Object.assign({ style: 'stem', w: 2.6, t: o.t, seed: hash(seed, 'div', i, j) }, d));
        }
      });
    }
  };

  S.fillStitch = function (g, path, o) {
    o = o || {};
    const rings = ringsOf(path); if (!rings.length) return;
    const seed = o.seed != null ? o.seed : autoSeed(rings[0]);
    const type = o.type || 'tatami', w = o.w || 2.4, boil = o.boil != null ? o.boil : 1;
    const { R, J } = streams(seed, type, o);
    const T = [], nt = TONES.length, pals = tonePals(o.colour || 'leaf');
    const sheen = o.sheen != null ? o.sheen : 1;
    if (type === 'seed') {
      const len = o.len || w * 1.8, sp = o.spacing || w * 3.4, B = boundsOf(rings);
      for (let y = B.y0; y < B.y1; y += sp) for (let x = B.x0; x < B.x1; x += sp) {
        const px = x + R() * sp, py = y + R() * sp;
        if (!insideRings(rings, px, py)) continue;
        const a = R() * PI, dx = Math.cos(a) * len * 0.5, dy = Math.sin(a) * len * 0.5;
        const nx = -Math.sin(a) * w * 0.55, ny = Math.cos(a) * w * 0.55;
        const pair = o.pairs !== false;
        for (const k of pair ? [-1, 1] : [0]) {
          const j1 = (J() * 2 - 1) * boil * 0.6, j2 = (J() * 2 - 1) * boil * 0.6;
          threadRec(T, px - dx + nx * k + j1, py - dy + ny * k + j2, px + dx + nx * k + j2, py + dy + ny * k - j1, (R() * nt) | 0, sheen * (0.5 + 0.5 * R()), R);
        }
      }
    } else {
      const ang = (o.angle != null ? o.angle : 20) * D2R, P = project(rings, ang), ca = P.ca, sa = P.sa;
      const len = o.len || w * 5, gapR = o.gap || w * 1.15, sp = o.space || w * 0.7, pitch = len + sp;
      let k = 0;
      for (let v = P.vmin + gapR * 0.5; v < P.vmax; v += gapR, k++) {
        const xs = crossings(P, v), off = ((k * 0.38) % 1) * pitch;
        for (let i = 0; i + 1 < xs.length; i += 2) {
          for (let u = Math.floor((xs[i] - off) / pitch) * pitch + off; u < xs[i + 1]; u += pitch) {
            let a = Math.max(u, xs[i]), b = Math.min(u + len, xs[i + 1]);
            if (b - a < w * 0.8) continue;
            a += (J() * 2 - 1) * boil * 0.6; b += (J() * 2 - 1) * boil * 0.6;
            const vv = v + (R() - 0.5) * 0.5;
            threadRec(T, a * ca - vv * sa, a * sa + vv * ca, b * ca - vv * sa, b * sa + vv * ca, (R() * nt) | 0, sheen * (0.4 + 0.6 * R()), R);
          }
        }
      }
    }
    drawThreads(g, T, pals, w, Object.assign({ fuzz: 0.1 }, o));
  };

  function crossRecs(Tb, Tt, cx, cy, size, w, R, J, boil, sh) {
    const h = size * 0.5 - w * 0.35, j = () => (J() * 2 - 1) * boil * 0.5, nt = TONES.length;
    threadRec(Tb, cx - h + j(), cy + h + j(), cx + h + j(), cy - h + j(), (R() * nt) | 0, sh * (0.5 + 0.5 * R()), R);
    threadRec(Tt, cx - h + j(), cy - h + j(), cx + h + j(), cy + h + j(), (R() * nt) | 0, sh * (0.5 + 0.5 * R()), R);
  }
  S.crossStitch = function (g, path, o) {
    o = o || {};
    const rings = ringsOf(path); if (!rings.length) return;
    const cell = o.cell || 10, w = o.w || cell * 0.3, org = o.origin || [0, 0], B = boundsOf(rings);
    const seed = o.seed != null ? o.seed : autoSeed(rings[0]);
    const { R, J } = streams(seed, 'cross', o), Tb = [], Tt = [];
    const boil = o.boil != null ? o.boil : 1, sh = o.sheen != null ? o.sheen : 1;
    for (let y = Math.floor((B.y0 - org[1]) / cell) * cell + org[1]; y < B.y1; y += cell) {
      for (let x = Math.floor((B.x0 - org[0]) / cell) * cell + org[0]; x < B.x1; x += cell) {
        if (!insideRings(rings, x + cell / 2, y + cell / 2)) continue;
        crossRecs(Tb, Tt, x + cell / 2, y + cell / 2, cell, w, R, J, boil, sh);
      }
    }
    const pals = tonePals(o.colour || 'brick');
    drawThreads(g, Tb, pals, w, { fuzz: 0 }); drawThreads(g, Tt, pals, w, { fuzz: 0 });
  };
  S.crossGrid = function (g, x, y, cell, rows, map, o) {
    o = o || {};
    const seed = o.seed != null ? o.seed : hash(x, y, rows.length);
    const { R, J } = streams(seed, 'xgrid', o), w = o.w || cell * 0.3, boil = o.boil != null ? o.boil : 1;
    const by = {};
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) {
        const ch = row[i], col = map[ch]; if (!col) continue;
        const e = by[col] || (by[col] = { Tb: [], Tt: [] });
        crossRecs(e.Tb, e.Tt, x + (i + 0.5) * cell, y + (j + 0.5) * cell, cell, w, R, J, boil, o.sheen != null ? o.sheen : 1);
      }
    });
    for (const col in by) drawThreads(g, by[col].Tb, tonePals(col), w, { fuzz: 0 });
    for (const col in by) drawThreads(g, by[col].Tt, tonePals(col), w, { fuzz: 0 });
  };
  S.lattice = function (g, path, o) {
    o = o || {};
    const rings = ringsOf(path); if (!rings.length) return;
    const seed = o.seed != null ? o.seed : autoSeed(rings[0]);
    const { R, J } = streams(seed, 'lattice', o);
    const sp = o.spacing || 14, w = o.w || 2.8, boil = o.boil != null ? o.boil : 1, nt = TONES.length;
    const angs = [o.angle != null ? o.angle : 45, o.angle2 != null ? o.angle2 : (o.angle != null ? o.angle : 45) + 90];
    const pals = tonePals(o.colour || 'wine');
    angs.forEach((ad, f) => {
      const P = project(rings, ad * D2R), T = [];
      for (let v = P.vmin + sp * (0.3 + R() * 0.4); v < P.vmax; v += sp * (0.94 + R() * 0.12)) {
        const xs = crossings(P, v);
        for (let i = 0; i + 1 < xs.length; i += 2) {
          const a = xs[i] - 0.5 + (J() * 2 - 1) * boil, b = xs[i + 1] + 0.5 + (J() * 2 - 1) * boil, va = v + (J() - 0.5) * boil, vb = v + (J() - 0.5) * boil;
          threadRec(T, a * P.ca - va * P.sa, a * P.sa + va * P.ca, b * P.ca - vb * P.sa, b * P.sa + vb * P.ca, (R() * nt) | 0, 0.5 + 0.5 * R(), R);
        }
      }
      drawThreads(g, T, pals, w, { fuzz: 0.05 });
    });
    if (o.tack) {
      const c = lineCtx([[0, 0], [1, 1]], { colour: o.tack, w: Math.max(1.4, w * 0.5), t: o.t, seed: seed + 3, boil: boil });
      const a = angs[0] * D2R, b = angs[1] * D2R, B = boundsOf(rings);
      const u = [Math.cos(a), Math.sin(a)], v2 = [Math.cos(b), Math.sin(b)];
      // walk the crossings of the two families
      const P0 = project(rings, a);
      for (let i = -60; i < 60; i++) for (let j = -60; j < 60; j++) {
        const x = B.x0 + B.w / 2 + i * sp * u[0] + j * sp * v2[0], y = B.y0 + B.h / 2 + i * sp * u[1] + j * sp * v2[1];
        if (x < B.x0 || x > B.x1 || y < B.y0 || y > B.y1 || !insideRings(rings, x, y)) continue;
        const s = w * 0.9;
        seg(g, c, x - s, y + s * 0.2, x + s, y - s * 0.2);
      }
      void P0;
    }
  };

  // ---------------------------------------------------------------- line stitches
  function lineCtx(pts, o, kind) {
    const seed = o.seed != null ? o.seed : autoSeed(pts);
    const { R, J } = streams(seed, kind || 'line', o);
    return {
      w: o.w || 3.4, pal: S.thread(o.colour || 'black'), R, J,
      boil: o.boil != null ? o.boil : 1, sheen: o.sheen != null ? o.sheen : 1, seed,
      hand: o.hand != null ? o.hand : 0.9
    };
  }
  // a point on the path, nudged sideways by the embroiderer's hand (fixed per seed)
  function handAt(c, m, s) {
    const p = at(m, s), k = (c.R() - 0.5) * c.hand;
    return [p[0] - p[3] * k, p[1] + p[2] * k, p[2], p[3]];
  }
  function prep(pts, o) { return o.closed ? closeRing(pts) : pts; }
  const jit = (c, k) => (c.J() * 2 - 1) * c.boil * (k || 0.8);
  function holes(g, c, list) {
    if (!list.length) return;
    g.beginPath();
    for (const p of list) { g.moveTo(p[0] + c.w * 0.3, p[1]); g.arc(p[0], p[1], c.w * 0.3, 0, TAU); }
    g.fillStyle = 'rgba(70,50,30,0.22)'; g.fill();
  }

  S.running = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'run'), len = o.len || c.w * 3.8, gp = o.gap != null ? o.gap : len * 0.65;
    g.save();
    for (const pc of pieces(pts, 50)) {
      const m = measure(pc);
      let s = c.R() * gp * 0.4;
      while (s < m.total - len * 0.3) {
        const s1 = Math.min(s + len * (0.86 + c.R() * 0.28), m.total), a = handAt(c, m, s), b = handAt(c, m, s1);
        seg(g, c, a[0] + jit(c), a[1] + jit(c), b[0] + jit(c), b[1] + jit(c));
        s = s1 + gp * (0.8 + c.R() * 0.4);
      }
    }
    g.restore();
  };
  S.back = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'back'), len = o.len || c.w * 3.2, H = [];
    g.save();
    for (const pc of pieces(pts)) {
      const m = measure(pc), n = Math.max(1, Math.round(m.total / len)), L = m.total / n;
      let prev = null;
      for (let i = 0; i < n; i++) {
        const s0 = i * L, s1 = (i + 1) * L;
        const a = prev || handAt(c, m, s0), b = i === n - 1 ? at(m, s1) : handAt(c, m, s1);
        const ax = a[0] + (prev ? 0 : jit(c)), ay = a[1] + (prev ? 0 : jit(c));
        const bx = b[0] + jit(c), by = b[1] + jit(c);
        const ux = (bx - ax) / (L || 1), uy = (by - ay) / (L || 1), e = Math.min(0.5, L * 0.08);
        seg(g, c, ax + ux * e + jit(c, 0.25), ay + uy * e + jit(c, 0.25), bx - ux * e, by - uy * e);
        H.push([bx, by]);
        prev = [bx, by];
      }
    }
    holes(g, c, H);
    g.restore();
  };
  S.stem = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'stem'), len = o.len || c.w * 3.4, sl = o.slant != null ? o.slant : 0.34;
    g.save();
    for (const pc of pieces(pts, 70)) {
      const m = measure(pc), n = Math.max(1, Math.round((m.total - len * 0.5) / (len * 0.5))), stp = (m.total - len * 0.5) / n;
      for (let i = 0; i < n || i === 0; i++) {
        const s0 = Math.max(0, i * stp), s1 = Math.min(m.total, s0 + len);
        const a = handAt(c, m, s0), b = handAt(c, m, s1);
        let dx = b[0] - a[0], dy = b[1] - a[1]; const L = Math.hypot(dx, dy) || 1; dx /= L; dy /= L;
        const nx = -dy * c.w * sl, ny = dx * c.w * sl;
        seg(g, c, a[0] + nx + jit(c), a[1] + ny + jit(c), b[0] - nx + jit(c), b[1] - ny + jit(c));
        if (n === 0) break;
      }
    }
    g.restore();
  };
  S.split = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'split'), len = o.len || c.w * 3.4;
    g.save();
    for (const pc of pieces(pts)) {
      const m = measure(pc), adv = len * 0.68, n = Math.max(1, Math.ceil((m.total - len) / adv) + 1), stp = n > 1 ? (m.total - len) / (n - 1) : 0;
      const marks = [];
      for (let i = 0; i < n; i++) {
        const s0 = i * stp, s1 = Math.min(m.total, s0 + Math.min(len, m.total));
        const a = handAt(c, m, s0), b = handAt(c, m, s1);
        const ax = a[0] + jit(c, 0.6), ay = a[1] + jit(c, 0.6), bx = b[0] + jit(c), by = b[1] + jit(c);
        seg(g, c, ax, ay, bx, by);
        if (i > 0) marks.push([ax, ay, b[2], b[3]]);
      }
      // the split: where the needle came up through the previous stitch
      g.beginPath();
      for (const k of marks) {
        g.moveTo(k[0] - k[2] * c.w * 0.1, k[1] - k[3] * c.w * 0.1);
        g.lineTo(k[0] + k[2] * c.w * 0.55, k[1] + k[3] * c.w * 0.55);
      }
      g.strokeStyle = c.pal.deep; g.globalAlpha = 0.55; g.lineWidth = Math.max(0.6, c.w * 0.2); g.lineCap = 'round'; g.stroke(); g.globalAlpha = 1;
    }
    g.restore();
  };
  // teardrop loop from a to b, pinched at a (chain links, lazy daisies)
  function loopPts(ax, ay, bx, by, half, pinch, n) {
    const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, nx = -uy, ny = ux, out = [];
    n = n || 18;
    for (let i = 0; i < n; i++) {
      const ph = (i / n) * TAU, al = (1 - Math.cos(ph)) / 2, sd = Math.sin(ph) * half * Math.pow(al, pinch);
      out.push([ax + ux * al * L + nx * sd, ay + uy * al * L + ny * sd]);
    }
    return out;
  }
  S.chain = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'chain'), w = c.w * 0.8, len = o.len || c.w * 4.2, m = measure(pts);
    const n = Math.max(1, Math.round(m.total / (len * 0.86))), stp = m.total / n;
    g.save();
    let last = null;
    for (let i = 0; i < n; i++) {
      const s0 = i * stp, s1 = Math.min(m.total + len * 0.1, s0 + stp * 1.12);
      const a = at(m, s0), b = at(m, s1);
      const lp = loopPts(a[0] + jit(c, 0.5), a[1] + jit(c, 0.5), b[0] + jit(c), b[1] + jit(c), stp * 0.36 * (o.width || 1), 0.45, 16);
      threadPath(g, c, lp, w, null, true);
      last = b;
    }
    if (last) { // anchoring stitch over the last loop
      seg(g, c, last[0] - last[2] * w * 0.6, last[1] - last[3] * w * 0.6, last[0] + last[2] * w * 1.1, last[1] + last[3] * w * 1.1, w * 0.9);
    }
    g.restore();
  };
  S.couching = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const c = lineCtx(pts, o, 'couch'), W = o.lay || c.w * 2.3, len = o.len || W * 2.6, m = measure(pts);
    const lay = pts.map((p, i) => [p[0] + jit(c, 0.35), p[1] + jit(c, 0.35)]);
    g.save();
    threadPath(g, c, lay, W, null, false, true);
    const tc = Object.assign({}, c, { pal: S.thread(o.tackColour || o.colour || 'black', o.tackColour ? 0 : -0.35) });
    const n = Math.max(1, Math.round(m.total / len)), tw = Math.max(1.2, c.w * 0.5);
    for (let i = 0; i <= n; i++) {
      const p = at(m, (i / n) * m.total), nx = -p[3], ny = p[2], h = W * 0.85;
      if (o.tack === 'x') {
        const k = h * 0.75;
        seg(g, tc, p[0] - p[2] * k + nx * h + jit(c, 0.4), p[1] - p[3] * k + ny * h, p[0] + p[2] * k - nx * h, p[1] + p[3] * k - ny * h + jit(c, 0.4), tw);
        seg(g, tc, p[0] + p[2] * k + nx * h, p[1] + p[3] * k + ny * h + jit(c, 0.4), p[0] - p[2] * k - nx * h + jit(c, 0.4), p[1] - p[3] * k - ny * h, tw);
      } else {
        seg(g, tc, p[0] + nx * h + jit(c, 0.4), p[1] + ny * h + jit(c, 0.4), p[0] - nx * h + jit(c, 0.4), p[1] - ny * h + jit(c, 0.4), tw);
      }
    }
    g.restore();
  };
  // satin column along a path
  function columnThreads(pts, o, R, J, T, ci) {
    const m = measure(pts), width = o.width || 10, gap = o.gap || 2.6, boil = o.boil != null ? o.boil : 1;
    const slant = o.slant != null ? o.slant : 0.22, taper = o.taper || 0, edge = o.edge != null ? o.edge : 0.9, nt = TONES.length;
    const sheen = o.sheen != null ? o.sheen : 1;
    if (m.total < 0.5) return;
    const win = Math.max(width * 0.6, gap * 2);
    for (let s = gap * R() * 0.5; s <= m.total; s += gap * (0.88 + R() * 0.24)) {
      const p = at(m, s), q0 = at(m, s - win), q1 = at(m, s + win);
      let tx = q1[0] - q0[0], ty = q1[1] - q0[1]; const tl = Math.hypot(tx, ty) || 1; tx /= tl; ty /= tl;
      if (tl < 0.01) { tx = p[2]; ty = p[3]; }
      const nx = -ty, ny = tx, f = s / m.total;
      let hw = width / 2;
      if (typeof o.widthFn === 'function') hw = o.widthFn(f) / 2;
      if (taper) hw *= Math.max(0.25, Math.min(1, f / taper, (1 - f) / taper));
      const e0 = hw + edge * (R() * 1.3 - 0.4) + (J() * 2 - 1) * boil, e1 = hw + edge * (R() * 1.3 - 0.4) + (J() * 2 - 1) * boil;
      const sl = hw * slant;
      const ft = facingOf(nx, ny);
      threadRec(T, p[0] + nx * e0 + tx * sl, p[1] + ny * e0 + ty * sl, p[0] - nx * e1 - tx * sl, p[1] - ny * e1 - ty * sl,
        (ci || 0) * nt + ((R() * nt) | 0), sheen * (0.5 + 0.5 * ft) * (0.55 + 0.6 * R()) * (0.8 + 0.4 * J()), R, J());
    }
  }
  S.column = function (g, pts, o) {
    o = o || {}; pts = prep(pts, o);
    const seed = o.seed != null ? o.seed : autoSeed(pts);
    const { R, J } = streams(seed, 'column', o), T = [];
    columnThreads(pts, o, R, J, T, 0);
    const pals = tonePals(o.colour || 'mustard'), w = (o.gap || 2.6) * WIDTH_K;
    if (o._collect) { o._collect.push({ T, pals, w }); return T; }
    drawThreads(g, T, pals, w, Object.assign({ soft: true }, o));
    return T;
  };
  const LINE = { running: 'running', back: 'back', backstitch: 'back', stem: 'stem', chain: 'chain', split: 'split', couching: 'couching', column: 'column', satin: 'column' };
  S.line = function (g, pts, o) {
    o = o || {};
    const fn = S[LINE[o.style || 'back'] || 'back'];
    return fn(g, pts, o);
  };
  S.outline = function (g, path, o) {
    o = Object.assign({}, o || {}, { closed: true });
    for (const r of ringsOf(path)) S.line(g, r, o);
  };
  S.fill = function (g, path, o) {
    o = o || {};
    const ty = o.type || 'satin';
    if (ty === 'satin') return S.satin(g, path, o);
    if (ty === 'stripes') return S.stripes(g, path, o);
    if (ty === 'tatami' || ty === 'seed') return S.fillStitch(g, path, o);
    if (ty === 'cross') return S.crossStitch(g, path, o);
    if (ty === 'lattice') return S.lattice(g, path, o);
  };
  S.shape = function (g, path, o) {
    o = o || {};
    const t = o.t, seed = o.seed;
    if (o.fill) S.fill(g, path, Object.assign({ t, seed }, o.fill));
    if (o.outline) S.outline(g, path, Object.assign({ t, seed: seed != null ? seed + 1 : undefined }, o.outline));
  };

  // ---------------------------------------------------------------- single stitches
  function single(o, x, y, kind) {
    o = o || {};
    const seed = o.seed != null ? o.seed : hash(x, y, kind);
    const { R, J } = streams(seed, kind, o);
    return { w: o.w || 3.2, pal: S.thread(o.colour || 'black'), R, J, boil: o.boil != null ? o.boil : 1, sheen: o.sheen != null ? o.sheen : 1, o };
  }
  S.straight = function (g, x0, y0, x1, y1, o) {
    const c = single(o, x0 + x1, y0 + y1, 'str');
    g.save(); seg(g, c, x0 + jit(c), y0 + jit(c), x1 + jit(c), y1 + jit(c)); g.restore();
  };
  S.frenchKnot = function (g, x, y, r, o) {
    const c = single(o, x, y, 'knot');
    r = r || c.w * 0.9;
    x += jit(c, 0.45); y += jit(c, 0.45);
    const pal = c.pal, a = c.R() * TAU + (c.J() - 0.5) * 0.9;
    g.save();
    g.fillStyle = SHADOW; g.beginPath(); g.arc(x + SX * 1.1, y + SY * 1.1, r * 1.08, 0, TAU); g.fill();
    g.fillStyle = pal.dark; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
    g.fillStyle = pal.base; g.beginPath(); g.arc(x - r * 0.1, y - r * 0.12, r * 0.74, 0, TAU); g.fill();
    // the wraps
    g.lineCap = 'round';
    g.strokeStyle = pal.dark; g.globalAlpha = 0.8; g.lineWidth = Math.max(0.5, r * 0.2);
    g.beginPath(); g.arc(x, y, r * 0.42, a, a + 2.4); g.stroke();
    g.beginPath(); g.arc(x, y, r * 0.78, a + 2.9, a + 4.6); g.stroke();
    g.strokeStyle = pal.light; g.globalAlpha = Math.min(1, 0.85 * c.sheen); g.lineWidth = Math.max(0.6, r * 0.3);
    const h0 = -2.5 + (c.J() - 0.5) * 0.5;
    g.beginPath(); g.arc(x - r * 0.05, y - r * 0.05, r * 0.52, h0, h0 + 1.3); g.stroke();
    g.globalAlpha = Math.min(1, 0.6 * c.sheen); g.lineWidth = Math.max(0.5, r * 0.2);
    g.beginPath(); g.arc(x + r * 0.1, y + r * 0.1, r * 0.2, h0 + 0.4, h0 + 1.9); g.stroke();
    g.globalAlpha = 1;
    g.restore();
  };
  S.lazyDaisy = function (g, x, y, len, angleDeg, o) {
    o = o || {};
    const c = single(o, x, y, 'daisy'), a = (angleDeg != null ? angleDeg : -90) * D2R;
    const ux = Math.cos(a), uy = Math.sin(a), w = c.w * 0.85, L = len * 0.9;
    const bx = x + jit(c, 0.4), by = y + jit(c, 0.4), tx = x + ux * L + jit(c), ty = y + uy * L + jit(c);
    g.save();
    threadPath(g, c, loopPts(bx, by, tx, ty, len * 0.24 * (o.width || 1), 0.38, 20), w, null, true);
    seg(g, c, tx - ux * w * 0.3, ty - uy * w * 0.3, x + ux * (len * 0.9 + w * 1.4) + jit(c, 0.4), y + uy * (len * 0.9 + w * 1.4) + jit(c, 0.4), w * 0.85);
    g.restore();
  };
  S.fly = function (g, x, y, size, angleDeg, o) {
    o = o || {};
    const c = single(o, x, y, 'fly'), a = (angleDeg != null ? angleDeg : -90) * D2R;
    const fx = Math.cos(a), fy = Math.sin(a), sx = -fy, sy = fx, h = size * 0.5;
    const L = [x + fx * size * 0.62 + sx * h + jit(c), y + fy * size * 0.62 + sy * h + jit(c)];
    const Rt = [x + fx * size * 0.62 - sx * h + jit(c), y + fy * size * 0.62 - sy * h + jit(c)];
    const V = [x + jit(c, 0.4), y + jit(c, 0.4)];
    const mid = (p) => [(p[0] + V[0]) / 2 + fx * size * 0.06, (p[1] + V[1]) / 2 + fy * size * 0.06];
    g.save();
    threadPath(g, c, [L, mid(L), V, mid(Rt), Rt], c.w, null, false);
    const tail = o.tail != null ? o.tail : size * 0.32;
    seg(g, c, V[0] + fx * c.w * 0.4, V[1] + fy * c.w * 0.4, x - fx * tail + jit(c, 0.5), y - fy * tail + jit(c, 0.5));
    g.restore();
  };
  S.star = function (g, x, y, r, o) {
    o = o || {};
    const c = single(o, x, y, 'star'), n = Math.max(2, Math.round((o.points || 8) / 2)), a0 = (o.angle || 0) * D2R;
    g.save();
    for (let i = 0; i < n; i++) {
      const a = a0 + (i / n) * PI, rr = r * (i % 2 ? 0.78 : 1);
      seg(g, c, x - Math.cos(a) * rr + jit(c), y - Math.sin(a) * rr + jit(c), x + Math.cos(a) * rr + jit(c), y + Math.sin(a) * rr + jit(c));
    }
    S.frenchKnot(g, x, y, c.w * 0.55, Object.assign({}, o, { seed: (o.seed || 0) + 11 }));
    g.restore();
  };
  S.cross = function (g, x, y, size, o) {
    o = o || {};
    const c = single(o, x, y, 'x'), h = size * 0.5;
    g.save();
    seg(g, c, x - h + jit(c), y + h + jit(c), x + h + jit(c), y - h + jit(c));
    seg(g, c, x - h + jit(c), y - h + jit(c), x + h + jit(c), y + h + jit(c));
    g.restore();
  };
  S.daisy = function (g, x, y, r, o) {
    o = o || {};
    const n = o.petals || 6, seed = o.seed != null ? o.seed : hash(x, y, 'fl'), R = mulberry32(hash(seed, 'petals'));
    const a0 = o.angle != null ? o.angle : R() * 60;
    for (let i = 0; i < n; i++) {
      const a = a0 + (i * 360) / n + (R() - 0.5) * 10, ar = a * D2R, inner = r * 0.22;
      S.lazyDaisy(g, x + Math.cos(ar) * inner, y + Math.sin(ar) * inner, r * (0.86 + R() * 0.2), a, Object.assign({}, o, { seed: hash(seed, i) }));
    }
    if (o.centre !== false) {
      const cc = o.centre || 'mustard', k = o.knots || (r > 14 ? 3 : 1);
      for (let i = 0; i < k; i++) {
        const a = (i / k) * TAU + 0.5, d = k > 1 ? r * 0.16 : 0;
        S.frenchKnot(g, x + Math.cos(a) * d, y + Math.sin(a) * d, Math.max(2, r * 0.13), { colour: cc, t: o.t, seed: hash(seed, 'c', i) });
      }
    }
  };
  S.fern = function (g, pts, o) {
    o = o || {};
    const seed = o.seed != null ? o.seed : autoSeed(pts), R = mulberry32(hash(seed, 'fern'));
    const size = o.size || 14, sp = o.spacing || size * 0.75, w = o.w || 2.6, colour = o.colour || 'leaf';
    S.stem(g, pts, { colour, w, t: o.t, seed, len: w * 3.2 });
    const m = measure(pts);
    let i = 0;
    for (let s = m.total - sp * 0.3; s > sp * 0.6; s -= sp * (0.85 + R() * 0.3), i++) {
      const p = at(m, s), fwd = Math.atan2(p[3], p[2]), spread = (o.spread || 42) * D2R, k = 1 - (s / m.total) * 0.35;
      for (const side of [-1, 1]) {
        const a = fwd + side * (spread + (R() - 0.5) * 0.25), L = size * k * (0.75 + R() * 0.35);
        S.straight(g, p[0], p[1], p[0] + Math.cos(a) * L, p[1] + Math.sin(a) * L, { colour, w: w * 0.9, t: o.t, seed: hash(seed, i, side) });
      }
    }
    // the tip
    const e = at(m, m.total);
    S.straight(g, e[0] - e[2] * 2, e[1] - e[3] * 2, e[0] + e[2] * size * 0.6, e[1] + e[3] * size * 0.6, { colour, w: w * 0.9, t: o.t, seed: hash(seed, 'tip') });
  };

  // ---------------------------------------------------------------- lettering
  // Single-stroke font. Cap height 10 units (y 0 top .. 10 baseline), x-height 6
  // (y 4..10), descenders to 13. 'width|stroke;stroke'. A stroke is points 'x,y'
  // and arcs 'a:cx,cy,rx,ry,a0,a1' (degrees, 0 = right, 90 = down). A one-point
  // stroke is a dot (stitched as a French knot).
  const FONT = {
    A: '6.4|0,10 3.2,0 6.4,10;1.4,6.6 5,6.6',
    B: '5.6|0,10 0,0 2.8,0 a:2.8,2.4,2.4,2.4,-90,90 0,4.8;2.8,4.8 a:3,7.4,2.6,2.6,-90,90 0,10',
    C: '6.6|a:3.6,5,3.4,5,-42,-318',
    D: '6.2|0,0 0,10 1.6,10 a:1.6,5,4.6,5,90,-90 0,0',
    E: '5.2|5.2,0 0,0 0,10 5.2,10;0,5 4.2,5',
    F: '5|5,0 0,0 0,10;0,5 4,5',
    G: '7|a:3.6,5,3.4,5,-42,-360 4.2,5',
    H: '6|0,0 0,10;6,0 6,10;0,5 6,5',
    I: '0|0,0 0,10',
    J: '4.6|4.6,0 4.6,7.4 a:2.3,7.4,2.3,2.6,0,170',
    K: '5.6|0,0 0,10;5.6,0 0,6.2;1.9,4.4 5.8,10',
    L: '5|0,0 0,10 5,10',
    M: '7.4|0,10 0,0 3.7,7.2 7.4,0 7.4,10',
    N: '6|0,10 0,0 6,10 6,0',
    O: '7.2|a:3.6,5,3.6,5,-90,270',
    P: '5.6|0,10 0,0 2.8,0 a:2.8,2.6,2.6,2.6,-90,90 0,5.2',
    Q: '7.2|a:3.6,5,3.6,5,-90,270;4.4,7.2 7.4,10.4',
    R: '5.8|0,10 0,0 2.8,0 a:2.8,2.6,2.6,2.6,-90,90 0,5.2;2.6,5.2 5.8,10',
    S: '5.4|a:2.7,2.5,2.5,2.5,-25,-270 a:2.7,7.5,2.7,2.5,-90,155',
    T: '6|0,0 6,0;3,0 3,10',
    U: '6|0,0 0,7 a:3,7,3,3,180,0 6,0',
    V: '6.2|0,0 3.1,10 6.2,0',
    W: '8.6|0,0 2.15,10 4.3,2.6 6.45,10 8.6,0',
    X: '6|0,0 6,10;6,0 0,10',
    Y: '6|0,0 3,5 6,0;3,5 3,10',
    Z: '5.8|0,0 5.8,0 0,10 5.8,10',
    a: '4.8|a:2.3,7,2.3,3,-90,270;4.8,4 4.8,10',
    b: '5|0,0 0,10;a:2.5,7,2.5,3,-180,180',
    c: '4.6|a:2.5,7,2.5,3,-40,-320',
    d: '5|a:2.5,7,2.5,3,0,360;5,0 5,10',
    e: '5|0.1,7 5,7 a:2.5,7,2.5,3,0,-310',
    f: '3.4|a:2.9,2,1.3,1.8,-30,-180 1.6,10;0.2,4.4 3.2,4.4',
    g: '5|a:2.5,7,2.5,3,0,360;5,4 5,11.2 a:2.5,11.2,2.5,1.9,0,160',
    h: '4.8|0,0 0,10;0,6.8 a:2.4,6.6,2.4,2.6,-180,0 4.8,10',
    i: '0|0,4 0,10;0,1.8',
    j: '2|2,4 2,11.8 a:0.6,11.8,1.4,1.3,0,160;2,1.8',
    k: '4.4|0,0 0,10;4.2,4 0,7.6;1.5,6.5 4.4,10',
    l: '0|0,0 0,10',
    m: '7.6|0,4 0,10;0,6.4 a:1.9,6,1.9,2,-180,0 3.8,10;3.8,6.4 a:5.7,6,1.9,2,-180,0 7.6,10',
    n: '4.8|0,4 0,10;0,6.6 a:2.4,6.6,2.4,2.6,-180,0 4.8,10',
    o: '5.2|a:2.6,7,2.6,3,-90,270',
    p: '5|0,4 0,13;a:2.5,7,2.5,3,-180,180',
    q: '5|a:2.5,7,2.5,3,0,360;5,4 5,13',
    r: '3.6|0,4 0,10;0,6.8 a:2.6,6.8,2.6,2.6,-180,-55',
    s: '4.2|a:2.1,5.5,1.9,1.5,-20,-270 a:2.1,8.5,2.1,1.5,-90,160',
    t: '3.4|1.4,1.4 1.4,8.6 a:2.7,8.6,1.3,1.4,180,40;0,4.4 3.2,4.4',
    u: '4.8|0,4 0,7.4 a:2.4,7.4,2.4,2.6,180,0;4.8,4 4.8,10',
    v: '4.8|0,4 2.4,10 4.8,4',
    w: '7|0,4 1.75,10 3.5,5.4 5.25,10 7,4',
    x: '4.6|0,4 4.6,10;4.6,4 0,10',
    y: '4.8|0,4 2.4,10;4.8,4 1.6,12.4 0.2,13',
    z: '4.4|0,4 4.4,4 0,10 4.4,10',
    0: '5.4|a:2.7,5,2.7,5,-90,270',
    1: '3.2|0.4,2.2 2.6,0 2.6,10',
    2: '5.4|a:2.7,2.7,2.6,2.6,-165,25 0,10 5.4,10',
    3: '5.4|a:2.6,2.5,2.4,2.5,-160,90 a:2.6,7.4,2.8,2.6,-90,160',
    4: '5.6|4.2,10 4.2,0 0,7 5.6,7',
    5: '5.6|5.2,0 0.7,0 0.4,4.6 a:2.7,6.8,2.9,3.1,-130,150',
    6: '5.4|a:4.8,6.6,4.6,6.4,-95,-175 a:2.7,7.2,2.7,2.8,-180,180',
    7: '5.4|0,0 5.4,0 1.8,10',
    8: '5.4|a:2.7,2.5,2.3,2.5,90,450;a:2.7,7.4,2.7,2.6,-90,270',
    9: '5.4|a:2.7,2.9,2.6,2.9,0,360;5.3,2.9 4.8,7 2,10',
    ' ': '3.2|',
    '.': '0|0,9.6',
    ',': '0.6|0.6,9.4 0,11.2',
    '!': '0|0,0 0,7;0,9.6',
    '?': '4.6|a:2.3,2.4,2.3,2.4,-165,60 2.3,6.4 2.3,7.2;2.3,9.6',
    '-': '3.4|0,6.2 3.4,6.2',
    "'": '0|0,0 0,2.6',
    '"': '1.6|0,0 0,2.4;1.6,0 1.6,2.4',
    ':': '0|0,5;0,9.6',
    ';': '0.6|0.6,5;0.6,9.4 0,11.2',
    '\u00b7': '0.6|0.3,5.6',
    '\u2013': '5|0,6.2 5,6.2',
    '\u2014': '8|0,6.2 8,6.2',
    '\u2018': '0.6|0.6,0 0,2.6',
    '\u2019': '0.6|0.6,0 0,2.6',
    '\u201c': '2.2|0.6,0 0,2.6;2.2,0 1.6,2.6',
    '\u201d': '2.2|0.6,0 0,2.6;2.2,0 1.6,2.6',
    '\u2026': '4.4|0,9.6;2.2,9.6;4.4,9.6',
    '/': '4|0,10.5 4,-0.5',
    '(': '2|a:3.6,5,3.6,5.6,-130,-230',
    ')': '2|a:-1.6,5,3.6,5.6,-50,50',
    '+': '4|0,6 4,6;2,4 2,8',
    '&': '6|6.2,10 2.6,5.4 1.7,3.9 1.6,2.3 2.3,1.1 3.3,0.8 4.2,1.4 4.4,2.6 3.7,3.8 1.6,5.6 0.5,7.1 0.5,8.7 1.6,9.8 3.2,9.9 4.8,8.9 5.9,6.6',
    '#': '5.6|1.6,1 1,10;4.6,1 4,10;0,3.8 5.6,3.8;0,7.2 5.6,7.2',
    '*': '4|2,1 2,6;0,2.2 4,4.8;4,2.2 0,4.8',
    '=': '4|0,4.8 4,4.8;0,7.4 4,7.4',
    '%': '6|6,0 0,10;a:1.4,1.8,1.4,1.8,0,360;a:4.6,8.2,1.4,1.8,0,360'
  };
  const GL = {};
  for (const ch in FONT) {
    const [ws, body] = FONT[ch].split('|');
    const strokes = !body ? [] : body.split(';').map((s) => {
      const pts = [];
      s.trim().split(/\s+/).forEach((tok) => {
        if (!tok) return;
        if (tok[0] === 'a') {
          const [cx, cy, rx, ry, a0, a1] = tok.slice(2).split(',').map(Number);
          const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 15));
          for (let i = 0; i <= n; i++) { const a = (a0 + ((a1 - a0) * i) / n) * D2R; pts.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); }
        } else { const [x, y] = tok.split(',').map(Number); pts.push([x, y]); }
      });
      return pts;
    });
    GL[ch] = { w: +ws, s: strokes };
  }
  S.FONT = GL;
  const trackOf = (o) => (o.track != null ? o.track : (o.style === 'satin' || o.style === 'column') ? 2.7 : 1.9);
  S.textWidth = function (str, size, o) {
    o = o || {};
    const sc = size / 10, tr = trackOf(o);
    let w = 0;
    for (const ch of str) { const gl = GL[ch] || GL[ch.toUpperCase()] || GL[' ']; w += (gl.w + tr) * sc; }
    return Math.max(0, w - tr * sc);
  };
  S.text = function (g, str, x, y, size, o) {
    o = o || {};
    const style = o.style || 'back', sc = size / 10, tr = trackOf(o);
    const seed = o.seed != null ? o.seed : hash(str, x, y), R = mulberry32(hash(seed, 'txt'));
    const W = S.textWidth(str, size, o);
    let cx = x - (o.align === 'center' ? W / 2 : o.align === 'right' ? W : 0);
    const wob = o.wobble != null ? o.wobble : 1;
    const colour = o.colour || 'maroon';
    const sat = style === 'satin' || style === 'column';
    const w = o.w || (sat ? size * 0.15 : Math.max(1.5, size * 0.055));
    const collect = sat ? [] : null;
    let i = 0;
    for (const ch of str) {
      const gl = GL[ch] || GL[ch.toUpperCase()] || GL[' '];
      const rot = (R() - 0.5) * 0.06 * wob, dy = (R() - 0.5) * 0.35 * sc * wob, gsc = 1 + (R() - 0.5) * 0.05 * wob;
      const ox = cx + (gl.w * sc) / 2, oy = y - 5 * sc, cr = Math.cos(rot), sr = Math.sin(rot);
      gl.s.forEach((stroke, si) => {
        const pts = stroke.map((p) => {
          const lx = (p[0] - gl.w / 2) * sc * gsc + (R() - 0.5) * 0.12 * sc * wob, ly = (p[1] - 5) * sc * gsc + (R() - 0.5) * 0.12 * sc * wob;
          return [ox + lx * cr - ly * sr, oy + lx * sr + ly * cr + dy];
        });
        const sseed = hash(seed, i, si);
        if (pts.length === 1) {
          S.frenchKnot(g, pts[0][0], pts[0][1], sat ? w * 0.62 : Math.max(1.6, w * 0.95), { colour, t: o.t, seed: sseed, boil: o.boil });
          return;
        }
        if (sat) S.column(g, pts, { colour, width: w, gap: o.gap || Math.max(1.6, Math.min(2.6, size * 0.03)), slant: o.slant != null ? o.slant : 0.35, t: o.t, seed: sseed, boil: o.boil, sheen: o.sheen, edge: 0.6, _collect: collect });
        else S.line(g, pts, { style, colour, w, len: o.len || Math.max(3, size * (style === 'chain' ? 0.16 : 0.13)), t: o.t, seed: sseed, boil: o.boil, sheen: o.sheen });
      });
      cx += (gl.w + tr) * sc; i++;
    }
    if (collect && collect.length) {
      const T = [].concat.apply([], collect.map((c) => c.T));
      drawThreads(g, T, collect[0].pals, collect[0].w, { fuzz: 0.12, soft: true });
    }
    return W;
  };

  // ---------------------------------------------------------------- fabric
  const fabCache = {};
  const FTONES = { linen: [236, 232, 219], oat: [228, 217, 194], white: [242, 240, 231], natural: [225, 214, 192], grey: [220, 218, 209] };
  S.fabric = function (g, w, h, o) {
    o = o || {};
    w = Math.round(w); h = Math.round(h);
    const key = JSON.stringify([w, h, o.seed || 1, o.tone || 'linen', o.weave || 2.7, o.contrast || 1, o.hoop || 0, o.crease || 0, o.vignette != null ? o.vignette : 0.07]);
    let c = fabCache[key];
    if (!c) c = fabCache[key] = makeFabric(w, h, o);
    if (g) g.drawImage(c, 0, 0);
    return c;
  };
  function makeFabric(w, h, o) {
    const c = mk(w, h), g = c.getContext('2d');
    const R = mulberry32(hash('fabric', o.seed || 1));
    const base = Array.isArray(o.tone) ? o.tone : (typeof o.tone === 'string' && o.tone[0] === '#') ? rgbOf(o.tone) : (FTONES[o.tone] || FTONES.linen);
    const p = o.weave || 2.7, SUB = 4;
    function threads(n, along) {
      const N = Math.ceil((n + 12) * SUB), idx = new Int32Array(N), fr = new Float32Array(N), cen = [];
      let pos = 0, k = 0, cur = p * (0.85 + 0.3 * R());
      cen.push(pos + cur / 2);
      for (let i = 0; i < N; i++) {
        const x = i / SUB;
        while (x >= pos + cur) { pos += cur; k++; cur = p * (0.8 + 0.4 * R()) * (R() < 0.025 ? 1.25 : 1); cen.push(pos + cur / 2); }
        idx[i] = k; fr[i] = (x - pos) / cur;
      }
      // tone varies along each thread in stretches (slubs), not over its whole length
      const SEG = 36, ns = Math.ceil(along / SEG) + 2, nt = k + 2, tone = new Float32Array(nt * ns);
      for (let j = 0; j < nt; j++) {
        const base = (R() - 0.5) * 0.02;
        for (let q = 0; q < ns; q++) tone[j * ns + q] = 1 + base + (R() < 0.16 ? (R() - 0.4) * 0.09 : (R() - 0.5) * 0.02);
      }
      const at2 = (j, pos) => {
        const f = pos / SEG, q = f | 0, t = f - q, a = tone[j * ns + q], b = tone[j * ns + q + 1];
        return a + (b - a) * t * t * (3 - 2 * t);
      };
      return { idx, fr, tone: at2, cen };
    }
    const X = threads(w, h), Y = threads(h, w);
    function wobble(n, amp) {
      const a = new Float32Array(n), ph = [R() * TAU, R() * TAU, R() * TAU], fq = [0.011 + R() * 0.006, 0.037 + R() * 0.01, 0.09 + R() * 0.03];
      for (let i = 0; i < n; i++) a[i] = amp * (0.55 * Math.sin(i * fq[0] + ph[0]) + 0.3 * Math.sin(i * fq[1] + ph[1]) + 0.15 * Math.sin(i * fq[2] + ph[2]));
      return a;
    }
    const wobX = wobble(h, 1.1), wobY = wobble(w, 1.1);
    function grid(cell) {
      const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2, v = new Float32Array(gw * gh);
      for (let i = 0; i < v.length; i++) v[i] = R() * 2 - 1;
      return { gw, gh, v, cell };
    }
    function vn(G, x, y) {
      const fx = x / G.cell, fy = y / G.cell, ix = fx | 0, iy = fy | 0;
      let tx = fx - ix, ty = fy - iy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
      const i = iy * G.gw + ix, a = G.v[i], b = G.v[i + 1], cc = G.v[i + G.gw], d = G.v[i + G.gw + 1];
      return a + (b - a) * tx + (cc - a) * ty + (a - b - cc + d) * tx * ty;
    }
    const G1 = grid(Math.max(w, h) / 5), G2 = grid(90), G3 = grid(14);
    const PROF = new Float32Array(65);
    for (let i = 0; i <= 64; i++) PROF[i] = Math.pow(Math.sin((PI * i) / 64), 0.6);
    const vig = o.vignette != null ? o.vignette : 0.07;
    let hoop = null;
    if (o.hoop) hoop = Object.assign({ cx: w / 2, cy: h / 2, r: Math.hypot(w, h) * 0.47 }, o.hoop === true ? {} : o.hoop);
    let cr = null;
    if (o.crease) {
      cr = Object.assign({ x0: w * 0.62, y0: -20, x1: w * 0.5, y1: h + 20, width: 26 }, o.crease === true ? {} : o.crease);
      const L = Math.hypot(cr.x1 - cr.x0, cr.y1 - cr.y0); cr.nx = -(cr.y1 - cr.y0) / L; cr.ny = (cr.x1 - cr.x0) / L;
    }
    const img = g.createImageData(w, h), d = img.data;
    let hs = hash('grain', o.seed || 1) | 0;
    const ct = o.contrast != null ? o.contrast : 1.3;
    const SS = [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]];
    for (let y = 0; y < h; y++) {
      const wy = wobX[y];
      for (let x = 0; x < w; x++) {
        // 2x2 supersampled weave: warp (vertical) threads dominate, as in linen
        let wv = 0, wsum = 0;
        for (let q = 0; q < 4; q++) {
          const xi = ((x + SS[q][0] + 6 + wy) * SUB) | 0, yi = ((y + SS[q][1] + 6 + wobY[x]) * SUB) | 0;
          const ci = X.idx[xi], ri = Y.idx[yi];
          const pw = PROF[(X.fr[xi] * 64) | 0], pf = PROF[(Y.fr[yi] * 64) | 0];
          let v;
          if (((ci + ri) & 1) === 0) { v = (0.93 + 0.085 * pw * (0.75 + 0.25 * pf)) * X.tone(ci, y); wsum += 1; }
          else { v = (0.945 + 0.065 * pf * (0.75 + 0.25 * pw)) * Y.tone(ri, x); }
          wv += v;
        }
        let b = 1 + (wv / 4 - 0.985) * ct;
        const warp = wsum >= 2 ? 1 : 0;
        b *= 1 + 0.028 * vn(G1, x, y) + 0.016 * vn(G2, x, y) + 0.009 * vn(G3, x, y);
        if (vig) { const dx = (x / w - 0.5) * 2, dy = (y / h - 0.5) * 2; b *= 1 - vig * Math.pow((dx * dx + dy * dy) / 2, 1.5); }
        if (hoop) {
          const r = Math.hypot(x - hoop.cx, y - hoop.cy) / hoop.r;
          if (r > 0.8) b *= 1 - 0.13 * Math.min(1, (r - 0.8) / 0.2) ** 2;
          if (r > 1) b *= 0.93 - Math.min(0.05, (r - 1) * 0.4);
        }
        if (cr) {
          const sd = ((x - cr.x0) * cr.nx + (y - cr.y0) * cr.ny) / cr.width;
          b *= 1 + 0.07 * sd * Math.exp(-sd * sd) - 0.025 * Math.exp(-sd * sd * 3);
        }
        hs = (Math.imul(hs ^ (hs >>> 15), 0x2c1b3c6d) + 0x9e3779b9) | 0;
        b *= 1 + ((hs >>> 8) / 16777216 - 0.5) * 0.03;
        const i4 = (y * w + x) * 4;
        d[i4] = cl(base[0] * b * (warp ? 1.004 : 0.997));
        d[i4 + 1] = cl(base[1] * b);
        d[i4 + 2] = cl(base[2] * b * (warp ? 0.99 : 1.006));
        d[i4 + 3] = 255;
      }
    }
    g.putImageData(img, 0, 0);
    // slubs: thicker, lighter stretches of single threads
    const ns = Math.round((w * h) / 9000);
    g.lineCap = 'round';
    for (let i = 0; i < ns; i++) {
      const vert = R() < 0.5, T = vert ? X : Y, k = (R() * (T.cen.length - 1)) | 0, c0 = T.cen[k] - 6;
      const s0 = R() * (vert ? h : w), L = 8 + R() * 40, lw = p * (0.7 + R() * 0.5), bright = R() < 0.75;
      const col = bright ? 'rgba(255,253,244,' : 'rgba(150,135,105,';
      g.lineWidth = lw; g.strokeStyle = col + (bright ? 0.28 : 0.12) + ')';
      g.beginPath();
      if (vert) { g.moveTo(c0 - wobX[Math.min(h - 1, s0 | 0)], s0); g.lineTo(c0 - wobX[Math.min(h - 1, (s0 + L) | 0)], s0 + L); }
      else { g.moveTo(s0, c0 - wobY[Math.min(w - 1, s0 | 0)]); g.lineTo(s0 + L, c0 - wobY[Math.min(w - 1, (s0 + L) | 0)]); }
      g.stroke();
    }
    // a few stray fibres lying on the cloth
    const nf = Math.round((w * h) / 90000);
    g.lineWidth = 0.6;
    for (let i = 0; i < nf; i++) {
      const x = R() * w, y = R() * h, a = R() * TAU, L = 6 + R() * 16;
      g.strokeStyle = R() < 0.5 ? 'rgba(255,252,240,0.5)' : 'rgba(140,120,90,0.25)';
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 0.8) * L * 0.6, y + Math.sin(a + 0.8) * L * 0.6, x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke();
    }
    return c;
  }

  // ---------------------------------------------------------------- caching
  const cacheMap = new Map();
  let cachePix = 0;
  S.cacheLimit = 160e6; // pixels kept (~640 MB); least recently used are dropped
  S.cache = function (key, w, h, drawFn) {
    const e = cacheMap.get(key);
    if (e) { cacheMap.delete(key); cacheMap.set(key, e); return e; }
    const c = mk(w, h);
    drawFn(c.getContext('2d'), c);
    cacheMap.set(key, c); cachePix += c.width * c.height;
    while (cachePix > S.cacheLimit && cacheMap.size > 1) {
      const k0 = cacheMap.keys().next().value, c0 = cacheMap.get(k0);
      cachePix -= c0.width * c0.height; cacheMap.delete(k0);
    }
    return c;
  };
  S.cached = function (g, key, x, y, w, h, t, drawFn, cycle) {
    const st = S.step(t, cycle);
    x = Math.floor(x); y = Math.floor(y);
    const c = S.cache(key + '@' + st + '@' + x + ',' + y, w, h, (cg) => { cg.translate(-x, -y); drawFn(cg, st / S.FPS); });
    g.drawImage(c, x, y);
    return c;
  };
  S.clearCache = function () { cacheMap.clear(); cachePix = 0; };

  root.STITCH = S;
})(typeof window !== 'undefined' ? window : globalThis);
