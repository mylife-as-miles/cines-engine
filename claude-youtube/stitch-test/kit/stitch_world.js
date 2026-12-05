/* =============================================================================
 * stitch_world.js : SWORLD, the stitched world of "Stitch Test"
 * Places, plants, objects and lettering, embroidered on linen through STITCH
 * (kit/stitch.js). Plain script, one global, Canvas 2D, 1920x1080 space.
 *
 * Load after kit/stitch.js. Without STITCH it draws stand-ins (flat fills,
 * dashed lines) so pages still work.
 *
 * ---- Conventions -------------------------------------------------------------
 * Every drawing function takes (g, ..., opts) and draws into g (CanvasRenderingContext2D).
 * Common opts:
 *   t     seconds (default 0). The boil re-stitches at 12 fps: seeds change with
 *         Math.floor(t*12). Moving parts move in held stop-motion steps.
 *   seed  integer, picks the variant (leaf placement etc.); same seed -> same drawing.
 *   s     scale (default 1). Sizes are set for 1080p scenes with a standing adult
 *         figure about 460 px tall (SWORLD.FIG_H). Thread width does not scale.
 *   boil  false to freeze the re-stitching (one fixed stitching).
 *   sway  multiplier for the held-step swaying of leaves (default 1, 0 = still).
 *   cache false to draw the still layers of places live; by default they go through
 *         STITCH.cached with `cycle` boil states (default 6) so a 24 fps render is cheap.
 * Things that stand (plants, furniture, most objects) take (x, y) = bottom centre,
 * where they touch the floor or table. Sky things and wall things take the centre.
 * Colours are palette names (SWORLD.C keys, or STITCH.C keys) or any CSS colour.
 *
 * ---- Plants ------------------------------------------------------------------
 *   tree(g, x, y, {h=820, trunk, leaf, knot=true, lean=0, part})   stem-stitch trunk with
 *        bark lines and a knot, limbs, running-stitch twigs, fly-stitch leaf sprigs (sway).
 *        part: 'wood' | 'leaves' draws one half (cache the wood, draw the leaves live)
 *   bush(g, x, y, {w=220, h=150, berries:null|colour})       fan of fly-stitch sprigs
 *   grass(g, x, y, w, {h=1, density=1})                      fly + straight stitch tufts
 *   flower(g, x, y, {h=110, c='rose', center='yellow', petals=6, r=14})  lazy daisy
 *   tulip(g, x, y, {h=96, c='red'})                          satin cup, straight leaves
 *   pottedPlant(g, x, y, {kind:'fern'|'flowers'|'cactus', pot='brick', band='cream'})
 *   meadow(g, x0, y0, x1, y1, {n, avoid(x,y)})               grass groups scattered over an area
 *   hedge(g, x0, y0, x1, y1, {n, greens})                    airy mass of pale fly-stitch sprigs
 *   vine(g, pts, {c='leaf', every=26, flower:null|colour})   stem stitch along pts
 *        with lazy-daisy leaves (pts: [[x,y],...], smoothed)
 *
 * ---- Places ------------------------------------------------------------------
 * Each place draws the full 1920x1080 frame (fabric not included: draw the fabric
 * first; the stitching only covers what is there) and returns
 *   { floorY, anchors }   anchors: named {x, y} points (feet for `stand`,
 *   seat surfaces for `seats`), all in 1920x1080 space, plus figH (460) and
 *   figScale (the SPEOPLE scale for that height, 460/330).
 * Draw order: place -> figures -> <place>Front (what stands in front of figures).
 *   kitchen(g, o)   / kitchenFront(g, o)   table (+ teapot, cup, bread), chairs, window, shelf with jars, clock
 *   garden(g, o)    / gardenFront(g, o)    running-stitch fence, path, tree, flowers
 *   street(g, o)    / streetFront(g, o)    three house fronts, roofs, windows, doors; lamp post in front
 *   bedroom(g, o)   / bedroomFront(g, o)   bed (blanket + footboard in front), lamp, window
 *   busStop(g, o)   / busStopFront(g, o)   shelter, bench, bus sign
 *   room(g, o)      / roomFront(g, o)      floor line + perspective floor, satin doorway
 *   o: {t, seed, sky:'day'|'night' (street, garden, busStop), rain:false}
 *   SWORLD.PLACES lists the names; SWORLD.place(name, g, o) / SWORLD.front(name, g, o).
 *
 * ---- Objects -----------------------------------------------------------------
 *   cup(g, x, y, {c='rose', steam=true})       steam rises in chain stitch
 *   teapot(g, x, y, {c='sky', steam=false})
 *   letter(g, x, y, {rot=0, open=false})        (x, y) = centre; satin envelope, cross-stitch stamp
 *   basket(g, x, y, {fill:'apples'|'bread'|'eggs'|'flowers'|null})  lattice weave
 *   phone(g, x, y, {kind:'old'|'mobile', ringing=false})
 *   clock(g, x, y, {r=40, time=10.15, rate=1})  (x, y) = centre; hands tick with t
 *        (time in hours; rate = clock seconds per real second, ticking once a second)
 *   lamp(g, x, y, {kind:'table'|'floor'|'hanging', on=false})  hanging: (x, y) = ceiling point
 *   chair(g, x, y, {view:'side'|'front', dir=1, c='mustard'})  returns {seatY}
 *   table(g, x, y, {w=300, h=196, c='brown', cloth:null|'check'|'stripes'})  returns {topY, x0, x1}
 *   window(g, x, y, {w=220, h=250, curtains:['rose','cream'], sky:null|'day'|'night'})
 *        (x, y) = centre of the glass; returns {x0, y0, x1, y1} of the glass
 *   cloud(g, x, y, {w=220, c='sky', drift=0})   running-stitch outline; drift px/s
 *   sun(g, x, y, {r=48})   moon(g, x, y, {r=40})
 *   stars(g, x, y, w, h, {n=12})                star stitches that twinkle
 *   rain(g, x, y, w, h, {density=1})            straight stitches falling
 *   birds(g, x, y, {n=3, speed=30, spread=160})  backstitch birds flapping
 *
 * ---- Lettering ---------------------------------------------------------------
 *   title(g, text, x, y, size, {c='title', align='center'})   big satin-stitched title
 *   sign(g, text, x, y, {size=34, board='white', frame='brick', ink='black',
 *        mount:'post'|'hang'|'none', postH=160})   (x, y) = centre of the board; returns {w, h}
 *
 * ---- Helpers (for the other kits) ----------------------------------------------
 *   SWORLD.C        palette (names -> CSS colours; STITCH.C wins where it defines a name)
 *   SWORLD.G        geometry: rect, rrect, ell, bez, quad, cr (spline), hatch, along, len
 *   SWORLD.K        the stitch adapter used here (satin, stripes, back, stem, running,
 *                   chain, knot, daisy, fly, straight, cross, star, lattice, text)
 *   SWORLD.FIG_H    460, the standing-figure height the places are drawn for
 * ============================================================================= */
(function (root) {
  'use strict';
  const SW = {};
  const TAU = Math.PI * 2;
  const FIG_H = 460;

  // ------------------------------------------------------------------ random
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hash() {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < arguments.length; i++) {
      let v = arguments[i];
      if (typeof v === 'string') { for (let k = 0; k < v.length; k++) { h ^= v.charCodeAt(k); h = Math.imul(h, 16777619); } continue; }
      v = Math.floor(v * 1000) | 0;
      h ^= v + 0x9e3779b9 + (h << 6) + (h >>> 2);
      h = Math.imul(h, 16777619); h ^= h >>> 13;
    }
    return h >>> 0;
  }
  const held = (t, fps) => Math.floor((t || 0) * fps + 1e-6) / fps;
  const lerp = (a, b, u) => a + (b - a) * u;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  // One drawing context per public call: stable shape randomness (r), boiling
  // stitch seeds (sd), child seeds (kid) and the scale.
  // The engine lays threads out from `seed` (stable) and boils them from (seed, floor(t*12)).
  // CUR carries t / boil / cycle of the element being drawn to the adapter; sd() refreshes it.
  const CUR = { t: 0, boil: 1, cycle: undefined };
  function ctx(o, salt) {
    o = o || {};
    const t = +o.t || 0;
    const step = Math.floor(t * 12 + 1e-6);
    const base = hash(o.seed == null ? 1 : o.seed, salt);
    const boil = o.boil === false ? 0 : (typeof o.boil === 'number' ? o.boil : 1);
    const r = mulberry32(hash(base, 77));
    let n = 0;
    return {
      o, t, step, base,
      s: o.s == null ? 1 : +o.s,
      r, rr: (a, b) => a + (b - a) * r(),
      pick: arr => arr[Math.floor(r() * arr.length) % arr.length],
      sd: () => { CUR.t = t; CUR.boil = boil; CUR.cycle = o.cycle; return hash(base, ++n) & 0x7fffffff; },
      kid: k => hash(base, 'kid', k),
      sub: (k, extra) => Object.assign({ t: o.t, boil: o.boil, cycle: o.cycle }, extra || {}, { seed: hash(base, 'kid', k) }),
    };
  }

  // ------------------------------------------------------------------ palette
  const PAL = {
    linen: '#efe6d2', cream: '#f5eedd', white: '#fbf8f0',
    black: '#211b1b', ink: '#2b2322',
    red: '#c8433a', brick: '#a73a2f', wine: '#8c2c3a', rose: '#d9808b', pink: '#e8a7ae', salmon: '#e18c72', peach: '#f0c9a8',
    mustard: '#d9a12a', yellow: '#efc33f', gold: '#b8841f', ochre: '#c88b2a',
    leaf: '#4d8c4f', green: '#356d3f', fresh: '#5d9e4e', mint: '#a9cf98', sage: '#88ae79', mint: '#a8c79b',
    sky: '#8db3d1', blue: '#5a83aa', navy: '#34506e', brown: '#7a4a32', wood: '#a0653b', title: '#6c2a24',
    grey: '#9a948b', stone: '#cfc5b2', smoke: '#c4c3c0',
  };
  // CSS colour for a name (engine palette first, then ours)
  function col(c) {
    if (!c) return PAL.black;
    const S = root.STITCH;
    if (S && S.C && typeof S.C[c] === 'string' && !OWN[c]) return S.C[c];
    return PAL[c] || c;
  }
  // names we keep our own hue for even if the engine defines them
  const OWN = { green: 1 };
  // what the engine gets: its own palette name, or '#rrggbb'
  function thr(c) {
    const S = root.STITCH;
    if (S && S.C && typeof c === 'string' && typeof S.C[c] === 'string' && !OWN[c]) return c;
    const v = col(c);
    if (v[0] === '#') return v;
    const [r, g, b] = hexRgb(v); return '#' + [r, g, b].map(n => ('0' + Math.round(n).toString(16)).slice(-2)).join('');
  }
  function hexRgb(c) {
    c = col(c);
    if (c[0] === '#' && c.length === 7) return [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
    if (c[0] === '#' && c.length === 4) return [parseInt(c[1] + c[1], 16), parseInt(c[2] + c[2], 16), parseInt(c[3] + c[3], 16)];
    const m = c.match(/\d+(\.\d+)?/g); return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
  }
  function shade(c, k) { // k>0 lighter, k<0 darker
    const [r, g, b] = hexRgb(c);
    const f = v => ('0' + Math.max(0, Math.min(255, Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k)))).toString(16)).slice(-2);
    return '#' + f(r) + f(g) + f(b);
  }
  SW.C = new Proxy(PAL, { get: (tgt, k) => (typeof k === 'string' ? col(k) : undefined) });

  // ------------------------------------------------------------------ geometry
  const G = {
    rect: (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
    ell(cx, cy, rx, ry, n, a0, a1) {
      n = n || 36; a0 = a0 || 0; a1 = a1 == null ? TAU : a1;
      const full = Math.abs(a1 - a0) >= TAU - 1e-9, p = [], m = full ? n : n + 1;
      for (let i = 0; i < m; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); }
      return p;
    },
    rrect(x, y, w, h, r, n) {
      r = Math.min(r, w / 2, h / 2); n = n || 5;
      const p = [];
      const corner = (cx, cy, a0) => { for (let i = 0; i <= n; i++) { const a = a0 + (Math.PI / 2) * i / n; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
      corner(x + w - r, y + r, -Math.PI / 2); corner(x + w - r, y + h - r, 0); corner(x + r, y + h - r, Math.PI / 2); corner(x + r, y + r, Math.PI);
      return p;
    },
    bez(p0, p1, p2, p3, n) {
      n = n || 16; const p = [];
      for (let i = 0; i <= n; i++) {
        const u = i / n, v = 1 - u;
        p.push([v * v * v * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u * u * u * p3[0],
          v * v * v * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u * u * u * p3[1]]);
      }
      return p;
    },
    quad(p0, p1, p2, n) {
      n = n || 12; const p = [];
      for (let i = 0; i <= n; i++) { const u = i / n, v = 1 - u; p.push([v * v * p0[0] + 2 * v * u * p1[0] + u * u * p2[0], v * v * p0[1] + 2 * v * u * p1[1] + u * u * p2[1]]); }
      return p;
    },
    seg(x1, y1, x2, y2, n) { n = n || 2; const p = []; for (let i = 0; i <= n; i++) p.push([lerp(x1, x2, i / n), lerp(y1, y2, i / n)]); return p; },
    // Catmull-Rom spline through pts
    cr(pts, closed, n) {
      n = n || 6; const N = pts.length; if (N < 3) return pts.slice();
      const get = i => closed ? pts[(i + N) % N] : pts[clamp(i, 0, N - 1)];
      const out = [], segs = closed ? N : N - 1;
      for (let i = 0; i < segs; i++) {
        const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
        for (let k = 0; k < n; k++) {
          const t = k / n, t2 = t * t, t3 = t2 * t;
          const f = j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3);
          out.push([f(0), f(1)]);
        }
      }
      if (!closed) out.push(pts[N - 1].slice());
      return out;
    },
    len(pts) { let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return L; },
    // point and tangent angle at distance d along a polyline
    along(pts, d) {
      for (let i = 1; i < pts.length; i++) {
        const dx = pts[i][0] - pts[i - 1][0], dy = pts[i][1] - pts[i - 1][1], L = Math.hypot(dx, dy);
        if (d <= L || i === pts.length - 1) { const u = L ? clamp(d / L, 0, 1) : 0; return { x: pts[i - 1][0] + dx * u, y: pts[i - 1][1] + dy * u, a: Math.atan2(dy, dx) }; }
        d -= L;
      }
      return { x: pts[0][0], y: pts[0][1], a: 0 };
    },
    sub(pts, d0, d1, step) { // sub-polyline between distances
      step = step || 6; const out = [];
      for (let d = d0; d < d1; d += step) { const p = G.along(pts, d); out.push([p.x, p.y]); }
      const p = G.along(pts, d1); out.push([p.x, p.y]); return out;
    },
    // straight segments of a line family at angle a (radians, thread direction), spacing sp, clipped to polygon
    hatch(pts, a, sp, ph) {
      const ca = Math.cos(a), sa = Math.sin(a), n = pts.length, out = [];
      let mn = Infinity, mx = -Infinity;
      for (const p of pts) { const d = -sa * p[0] + ca * p[1]; if (d < mn) mn = d; if (d > mx) mx = d; }
      const start = mn + (((ph || 0) % sp) + sp) % sp + 0.01;
      for (let d = start; d <= mx; d += sp) {
        const ts = [];
        for (let i = 0; i < n; i++) {
          const A = pts[i], B = pts[(i + 1) % n];
          const da = -sa * A[0] + ca * A[1] - d, db = -sa * B[0] + ca * B[1] - d;
          if ((da > 0) !== (db > 0)) { const u = da / (da - db); const x = A[0] + (B[0] - A[0]) * u, y = A[1] + (B[1] - A[1]) * u; ts.push(ca * x + sa * y); }
        }
        ts.sort((p, q) => p - q);
        for (let k = 0; k + 1 < ts.length; k += 2) out.push([ca * ts[k] - sa * d, sa * ts[k] + ca * d, ca * ts[k + 1] - sa * d, sa * ts[k + 1] + ca * d]);
      }
      return out;
    },
    // map local points (origin bottom centre) to world: scale s, flip fx
    tf: (pts, ox, oy, s, fx) => pts.map(p => [ox + p[0] * s * (fx || 1), oy + p[1] * s]),
    rot: (pts, cx, cy, a) => { const c = Math.cos(a), sn = Math.sin(a); return pts.map(p => [cx + (p[0] - cx) * c - (p[1] - cy) * sn, cy + (p[0] - cx) * sn + (p[1] - cy) * c]); },
    wob(pts, amp, rnd) { return pts.map(p => [p[0] + (rnd() - 0.5) * 2 * amp, p[1] + (rnd() - 0.5) * 2 * amp]); },
    bbox(pts) { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const p of pts) { if (p[0] < a) a = p[0]; if (p[1] < b) b = p[1]; if (p[0] > c) c = p[0]; if (p[1] > d) d = p[1]; } return { x0: a, y0: b, x1: c, y1: d }; },
  };
  SW.G = G;

  // ------------------------------------------------------------------ stand-ins
  // Used only while window.STITCH (or one of its functions) is missing.
  const FB = {
    path(g, pts, closed) { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); if (closed) g.closePath(); },
    satin(g, pts, o) {
      const c = col(o.c);
      g.save(); FB.path(g, pts, true); g.fillStyle = c; g.fill(); g.clip();
      g.strokeStyle = shade(c, 0.16); g.lineWidth = 1; g.beginPath();
      for (const s of G.hatch(pts, o.a == null ? Math.PI / 2 : o.a, 3.4)) { g.moveTo(s[0], s[1]); g.lineTo(s[2], s[3]); }
      g.stroke(); g.restore();
    },
    stripes(g, pts, o) {
      const cs = o.cs || ['rose', 'cream'], w = o.w || 10, a = o.a == null ? Math.PI / 2 : o.a;
      // bands perpendicular to the threads' normal: stripe boundaries follow the thread direction
      const bb = G.bbox(pts);
      g.save(); FB.path(g, pts, true); g.clip();
      const ca = Math.cos(a), sa = Math.sin(a), R = Math.hypot(bb.x1 - bb.x0, bb.y1 - bb.y0);
      const cx = (bb.x0 + bb.x1) / 2, cy = (bb.y0 + bb.y1) / 2;
      for (let i = -Math.ceil(R / w), k = 0; i * w < R; i++, k++) {
        const d = i * w; g.beginPath();
        const nx = -sa, ny = ca;
        g.moveTo(cx + nx * d - ca * R, cy + ny * d - sa * R); g.lineTo(cx + nx * d + ca * R, cy + ny * d + sa * R);
        g.lineTo(cx + nx * (d + w) + ca * R, cy + ny * (d + w) + sa * R); g.lineTo(cx + nx * (d + w) - ca * R, cy + ny * (d + w) - sa * R);
        g.fillStyle = col(cs[((i % cs.length) + cs.length) % cs.length]); g.fill();
      }
      g.restore();
    },
    line(g, pts, o, dash) {
      g.save(); FB.path(g, pts, o.closed); g.strokeStyle = col(o.c); g.lineWidth = o.w || 2.6; g.lineCap = 'round'; g.lineJoin = 'round';
      if (dash) g.setLineDash(dash); g.stroke(); g.restore();
    },
    knot(g, x, y, o) { g.beginPath(); g.arc(x, y, o.r || 3, 0, TAU); g.fillStyle = col(o.c); g.fill(); },
    daisy(g, x, y, a, L, o) {
      const w = o.wid || L * 0.32, cx = x + Math.cos(a) * L / 2, cy = y + Math.sin(a) * L / 2;
      g.save(); g.translate(cx, cy); g.rotate(a); g.beginPath(); g.ellipse(0, 0, L / 2, w / 2, 0, 0, TAU);
      g.strokeStyle = col(o.c); g.lineWidth = o.w || 2.4; g.stroke(); g.restore();
    },
    straight(g, x1, y1, x2, y2, o) { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.strokeStyle = col(o.c); g.lineWidth = o.w || 2.6; g.lineCap = 'round'; g.stroke(); },
    text(g, str, x, y, size, o) {
      g.save(); g.font = (o.style === 'satin' ? '600 ' : '500 ') + size + 'px "DejaVu Sans", sans-serif';
      g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
      if (o.style === 'satin') { g.fillStyle = col(o.c); g.fillText(str, x, y); } else { g.strokeStyle = col(o.c); g.lineWidth = 2; g.setLineDash([6, 3]); g.strokeText(str, x, y); }
      g.restore();
    },
  };

  // ------------------------------------------------------------------ the stitch adapter
  // One place where SWORLD meets STITCH. Shapes are point arrays [[x,y],...].
  const has = n => !!(root.STITCH && typeof root.STITCH[n] === 'function');
  const DEG = 180 / Math.PI;
  const TW = 1.15; // thread weight: our widths x this for the engine (its default line is 3.4 px)
  // common engine options for one call
  const eo = (o, extra) => Object.assign({ colour: thr(o.c), seed: o.seed, t: CUR.t, boil: CUR.boil, cycle: CUR.cycle }, extra);
  const K = {
    // satin fill; o: {c, a: thread angle in radians (default vertical), gap: thread pitch}
    satin(g, pts, o) { o = o || {}; if (pts.length < 3) return; if (has('satin')) return root.STITCH.satin(g, pts, eo(o, { angle: (o.a == null ? Math.PI / 2 : o.a) * DEG, gap: o.gap, edge: o.edge })); FB.satin(g, pts, o); },
    // striped satin, threads running with the stripes; o: {cs: [colours], w: stripe width, a: thread/stripe angle}
    stripes(g, pts, o) { o = o || {}; if (pts.length < 3) return; if (has('stripes')) return root.STITCH.stripes(g, pts, eo(o, { colours: (o.cs || ['rose', 'cream']).map(thr), band: o.w || 10, angle: (o.a == null ? Math.PI / 2 : o.a) * DEG, threads: 'along', gap: o.gap })); FB.stripes(g, pts, o); },
    back(g, pts, o) { o = o || {}; if (has('back')) return root.STITCH.back(g, pts, eo(o, { w: (o.w || 2.6) * TW, len: o.len, closed: !!o.closed })); FB.line(g, pts, o, [9, 2.5]); },
    stem(g, pts, o) { o = o || {}; if (has('stem')) return root.STITCH.stem(g, pts, eo(o, { w: (o.w || 2.6) * TW, len: o.len, closed: !!o.closed })); FB.line(g, pts, o, null); },
    running(g, pts, o) { o = o || {}; if (has('running')) return root.STITCH.running(g, pts, eo(o, { w: (o.w || 2.6) * TW, len: o.len, gap: o.gap, closed: !!o.closed })); FB.line(g, pts, o, [o.len || 12, o.gap || 8]); },
    chain(g, pts, o) { o = o || {}; if (has('chain')) return root.STITCH.chain(g, pts, eo(o, { w: (o.w || 2.6) * TW, len: o.len, closed: !!o.closed })); FB.line(g, pts, o, [6, 2]); },
    // satin column along a path (legs, posts, handles); o: {c, width}
    column(g, pts, o) {
      o = o || {};
      // straight bars (legs, posts, frames): threads laid along the bar, like wood grain;
      // curved paths (handles): a satin column with threads across
      if (!o.across && (pts.length === 2 || (o.closed && pts.length === 4))) {
        const segs = pts.length === 2 ? [[pts[0], pts[1]]] : pts.map((p, i) => [p, pts[(i + 1) % 4]]);
        const ext = o.closed ? (o.width || 10) / 2 : 0;
        segs.forEach((sg, i) => {
          const [a, b] = sg, L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L;
          const A = [a[0] - ux * ext, a[1] - uy * ext], B = [b[0] + ux * ext, b[1] + uy * ext];
          K.satin(g, bar([A, B], o.width || 10), { c: o.c, a: Math.atan2(uy, ux), gap: o.gap || 2.3, seed: (o.seed || 0) + i * 7 });
        });
        return;
      }
      if (has('column')) return root.STITCH.column(g, pts, eo(o, { width: o.width || 10, slant: o.slant == null ? 0.12 : o.slant, taper: o.taper, closed: !!o.closed }));
      FB.satin(g, bar(pts, o.width || 10), Object.assign({}, o, { a: 0 }));
    },
    knot(g, x, y, o) { o = o || {}; if (has('frenchKnot')) return root.STITCH.frenchKnot(g, x, y, o.r || 3.2, eo(o)); FB.knot(g, x, y, o); },
    // lazy daisy petal from (x,y) towards angle a (rad), length L; o.wid = loop width px
    daisy(g, x, y, a, L, o) { o = o || {}; if (has('lazyDaisy')) return root.STITCH.lazyDaisy(g, x, y, L, a * DEG, eo(o, { w: o.w ? o.w * TW : undefined, width: o.wid ? o.wid / (0.48 * L) : 0.75 })); FB.daisy(g, x, y, a, L, o); },
    // fly stitch: vertex at (x,y), arms about L long opening towards a (rad), tail back along a+PI (o.tail px)
    fly(g, x, y, a, L, sp, o) {
      o = o || {}; sp = sp == null ? 0.55 : sp;
      if (has('fly')) return root.STITCH.fly(g, x, y, L / 0.8, a * DEG, eo(o, { w: (o.w || 2.4) * TW, tail: o.tail }));
      const ax = x + Math.cos(a - sp) * L, ay = y + Math.sin(a - sp) * L, bx = x + Math.cos(a + sp) * L, by = y + Math.sin(a + sp) * L;
      const tl = o.tail == null ? L * 0.4 : o.tail, tx = x - Math.cos(a) * tl, ty = y - Math.sin(a) * tl;
      FB.line(g, [[ax, ay], [x, y], [bx, by]], o, null); if (tl > 0) FB.straight(g, x, y, tx, ty, o);
    },
    straight(g, x1, y1, x2, y2, o) { o = o || {}; if (has('straight')) return root.STITCH.straight(g, x1, y1, x2, y2, eo(o, { w: (o.w || 2.6) * TW })); FB.straight(g, x1, y1, x2, y2, o); },
    cross(g, x, y, r, o) { o = o || {}; if (has('cross')) return root.STITCH.cross(g, x, y, r * 2, eo(o, { w: (o.w || 2) * TW })); K.straight(g, x - r, y - r, x + r, y + r, o); K.straight(g, x + r, y - r, x - r, y + r, Object.assign({}, o, { seed: (o.seed || 0) + 1 })); },
    // star stitch: n crossing straight stitches through the centre (+ a knot)
    star(g, x, y, r, o) {
      o = o || {}; const n = o.n || 4, a0 = o.a || 0;
      if (has('star')) return root.STITCH.star(g, x, y, r, eo(o, { w: (o.w || 2) * TW, points: n * 2, angle: a0 * DEG }));
      for (let i = 0; i < n; i++) { const a = a0 + Math.PI * i / n, rr = i % 2 ? r * 0.72 : r; K.straight(g, x - Math.cos(a) * rr, y - Math.sin(a) * rr, x + Math.cos(a) * rr, y + Math.sin(a) * rr, Object.assign({}, o, { seed: (o.seed || 0) + i })); }
    },
    // lattice (basket weave, checks): two families of laid threads clipped to the shape; angles in rad
    lattice(g, pts, o) {
      o = o || {}; const sp = o.sp || 12, a1 = o.a1 == null ? Math.PI / 4 : o.a1, a2 = o.a2 == null ? -Math.PI / 4 : o.a2;
      if (has('lattice')) return root.STITCH.lattice(g, pts, eo(o, { spacing: sp, angle: a1 * DEG, angle2: a2 * DEG, w: (o.w || 2.2) * TW, tack: o.tack }));
      let i = 0;
      for (const a of [a1, a2]) for (const s of G.hatch(pts, a, sp, o.ph || 0)) K.straight(g, s[0], s[1], s[2], s[3], { c: o.c, w: o.w, seed: (o.seed || 0) + (i++) });
    },
    // lettering; y = baseline, size = capital height; style 'satin' | 'back' | 'chain' | 'stem' | 'running'
    text(g, str, x, y, size, o) {
      o = o || {};
      if (has('text')) return root.STITCH.text(g, str, x, y, size, eo(o, { style: o.style || 'satin', align: o.align || 'center', w: o.w, track: o.track }));
      FB.text(g, str, x, y - size / 2, size, o);
    },
    textWidth(str, size, o) { return has('textWidth') ? root.STITCH.textWidth(str, size, o || {}) : str.length * size * 0.75; },
  };
  SW.K = K;

  // a thick stroke as a polygon (for satin bars: legs, posts, handles)
  function bar(pts, w0, w1) {
    w1 = w1 == null ? w0 : w1;
    const L = [], R = [], n = pts.length;
    for (let i = 0; i < n; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
      const ang = Math.atan2(b[1] - a[1], b[0] - a[0]), w = lerp(w0, w1, n > 1 ? i / (n - 1) : 0) / 2;
      L.push([pts[i][0] - Math.sin(ang) * w, pts[i][1] + Math.cos(ang) * w]);
      R.push([pts[i][0] + Math.sin(ang) * w, pts[i][1] - Math.cos(ang) * w]);
    }
    return L.concat(R.reverse());
  }
  // open path up the left side, round the two top corners (radius r), down the right side
  function archPath(x0, x1, top, bottom, r) {
    const p = [[x0, bottom]];
    for (let i = 0; i <= 8; i++) { const a = Math.PI + (Math.PI / 2) * i / 8; p.push([x0 + r + Math.cos(a) * r, top + r + Math.sin(a) * r]); }
    for (let i = 0; i <= 8; i++) { const a = -Math.PI / 2 + (Math.PI / 2) * i / 8; p.push([x1 - r + Math.cos(a) * r, top + r + Math.sin(a) * r]); }
    p.push([x1, bottom]);
    return p;
  }
  // satin thread angle running across a bar (perpendicular to it)
  const across = (x1, y1, x2, y2) => Math.atan2(y2 - y1, x2 - x1) + Math.PI / 2;
  // leaves sway in held steps (4 a second by default); opts.sway scales it (0 = still)
  const sway = (c, ph, amp, fps) => (c.o.sway == null ? 1 : c.o.sway) * (amp * Math.sin(held(c.t, fps || 4) * TAU * 0.45 + ph) + amp * 0.35 * Math.sin(held(c.t, fps || 4) * TAU * 1.1 + ph * 2.3));
  // a K that draws nothing (seeds are still consumed, so layouts match between parts)
  const NOP = new Proxy({}, { get: () => () => {} });
  // Draw fn(g, opts) through STITCH.cached: one offscreen per boil state (states repeat every
  // opts.cycle steps, default 6), for still layers. box = [x, y, w, h] in page space.
  function still(g, c, key, box, fn) {
    const S = root.STITCH;
    if (!S || typeof S.cached !== 'function' || c.o.cache === false) return fn(g, c.o);
    const frozen = c.o.boil === false;
    S.cached(g, 'SW:' + key + ':' + c.base + (frozen ? ':f' : ''), box[0], box[1], box[2], box[3], frozen ? 0 : c.t,
      (cg, tt) => fn(cg, Object.assign({}, c.o, { t: tt })), frozen ? 1 : (c.o.cycle || 6));
  }

  // =================================================================== PLANTS
  // a fly-stitch sprig from (x,y) heading a, length L: fly stitches stacked towards the tip,
  // each tail running back to the one before, so the tails make the vein (as it is sewn)
  function sprig(g, c, x, y, a, L, o, kk) {
    o = o || {}; kk = kk || K;
    const bend = o.bend == null ? 0.25 : o.bend, n = 7, pts = [[x, y]];
    let px = x, py = y, ang = a;
    for (let i = 1; i <= n; i++) { ang += bend / n; px += Math.cos(ang) * L / n; py += Math.sin(ang) * L / n; pts.push([px, py]); }
    const leaf = o.c || 'leaf';
    const nf = Math.max(3, Math.round(L / (o.gap || 10)));
    let prev = 0;
    for (let j = 0; j < nf; j++) {
      const u = 0.16 + 0.76 * j / (nf - 1), d = u * L;
      const p = G.along(pts, d);
      const arm = (o.arm || L * 0.25) * (1.05 - 0.55 * u);
      kk.fly(g, p.x, p.y, p.a, Math.max(5, arm), o.sp || 0.62, { c: leaf, tail: d - prev + 1, w: 2.2, seed: c.sd() });
      prev = d;
    }
    return pts;
  }

  SW.tree = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'tree'), h = o.h || 820, k = h / 820;
    // part: 'wood' (trunk, limbs, twigs: still) | 'leaves' (the swaying sprigs) | all
    const KW = o.part === 'leaves' ? NOP : K, KL = o.part === 'wood' ? NOP : K;
    const trunkC = o.trunk || 'salmon', barkC = o.bark || 'rose', leafC = o.leaf || 'fresh', leaf2 = o.leaf2 || 'sage';
    const lean = (o.lean || 0) * h;
    const th = 0.56 * h;
    const bw = 0.105 * h, ww = 0.07 * h, tw = 0.082 * h;
    // trunk edges as functions of v in [0,1] (0 = base, 1 = top)
    const prof = v => (v < 0.12 ? lerp(bw * 1.45, bw, Math.pow(v / 0.12, 0.6)) : v < 0.45 ? lerp(bw, ww, (v - 0.12) / 0.33) : lerp(ww, tw, (v - 0.45) / 0.55));
    const cxAt = v => x + lean * v + Math.sin(v * 3.1 + 0.4) * 0.012 * h;
    const edgeL = v => cxAt(v) - prof(v) * (1 + 0.04 * Math.sin(v * 9)), edgeR = v => cxAt(v) + prof(v) * (1 + 0.05 * Math.sin(v * 7 + 1));
    const NV = 22;
    const edge = f => { const p = []; for (let i = 0; i <= NV; i++) { const v = i / NV; p.push([f(v), y - v * th]); } return p; };
    // knot
    const kv = 0.4, kx = lerp(edgeL(kv), edgeR(kv), 0.66), ky = y - kv * th, krx = 0.022 * h, kry = 0.05 * h;
    // bark lines
    const nl = Math.max(7, Math.round((2 * ww) / 9.5));
    for (let i = 0; i < nl; i++) {
      const u = (i + 0.5) / nl;
      const v0 = c.r() < 0.35 ? c.rr(0.02, 0.2) : 0.0, v1 = c.r() < 0.3 ? c.rr(0.75, 0.95) : 1.0;
      const ph = c.rr(0, 6), p = [];
      for (let j = 0; j <= NV; j++) {
        const v = lerp(v0, v1, j / NV);
        let px = lerp(edgeL(v), edgeR(v), u) + Math.sin(v * 11 + ph) * 1.6, py = y - v * th;
        if (o.knot !== false) { // flow around the knot
          const dx = (px - kx) / (krx * 2.2), dy = (py - ky) / (kry * 1.5), d = Math.hypot(dx, dy);
          if (d < 1) { const push = (1 - d) * krx * 2.2 * Math.sign(dx || 1); px += push * 0.9; }
        }
        p.push([px, py]);
      }
      KW.stem(g, p, { c: barkC, w: 2.2, len: 9, seed: c.sd() });
    }
    if (o.knot !== false) {
      KW.stem(g, G.ell(kx, ky, krx, kry, 20), { c: trunkC, w: 2.4, closed: true, len: 7, seed: c.sd() });
      KW.stem(g, G.ell(kx + 1, ky + 2, krx * 0.45, kry * 0.5, 14), { c: barkC, w: 2.2, closed: true, len: 6, seed: c.sd() });
    }
    KW.stem(g, edge(edgeL), { c: trunkC, w: 3, len: 10, seed: c.sd() });
    KW.stem(g, edge(edgeR), { c: trunkC, w: 3, len: 10, seed: c.sd() });
    // roots
    for (const sgn of [-1, 1]) {
      const bx = sgn < 0 ? edgeL(0) : edgeR(0);
      KW.stem(g, G.quad([bx, y], [bx + sgn * 0.05 * h, y + 0.004 * h], [bx + sgn * 0.09 * h, y + 0.012 * h], 6), { c: trunkC, w: 2.6, seed: c.sd() });
    }
    // limbs (bundles of stem lines that taper)
    const topY = y - th, txc = cxAt(1);
    const limbs = o.limbs || [
      { to: [-0.42, -0.86], c1: [-0.06, -0.7], w: 0.55 },
      { to: [0.05, -1.04], c1: [0.0, -0.78], w: 0.45 },
      { to: [0.4, -0.9], c1: [0.1, -0.72], w: 0.5 },
    ];
    const twigBases = [];
    limbs.forEach((L, li) => {
      const p0 = [txc + (li - 1) * tw * 0.55, topY + 4], p3 = [x + L.to[0] * h, y + L.to[1] * h];
      const p1 = [x + L.c1[0] * h, y + L.c1[1] * h], p2 = [lerp(p1[0], p3[0], 0.55), lerp(p1[1], p3[1], 0.55) + 0.04 * h];
      const ctr = G.bez(p0, p1, p2, p3, 18), Lc = G.len(ctr), m = Math.max(2, Math.round(L.w * 5));
      for (let j = 0; j < m; j++) {
        const u = m === 1 ? 0 : (j / (m - 1)) * 2 - 1, p = [];
        for (let q = 0; q <= 18; q++) {
          const d = (q / 18) * Lc, pt = G.along(ctr, d), w = tw * L.w * (1 - 0.85 * q / 18);
          p.push([pt.x - Math.sin(pt.a) * u * w, pt.y + Math.cos(pt.a) * u * w]);
        }
        KW.stem(g, p, { c: j === 0 || j === m - 1 ? trunkC : barkC, w: 2.2, len: 9, seed: c.sd() });
      }
      for (let q = 0.45; q <= 1.0001; q += 0.18) { const pt = G.along(ctr, q * Lc); twigBases.push([pt.x, pt.y, pt.a, li]); }
    });
    // drooping twigs (running-stitch garlands), leaf sprigs along them, clusters at the limb ends
    const sprigs = [];
    const dens = o.leaves == null ? 1 : o.leaves;
    twigBases.forEach((b, i) => {
      const dir = b[3] === 0 ? -1 : b[3] === 2 ? 1 : (i % 2 ? 1 : -1);
      const len = c.rr(0.16, 0.26) * h;
      const end = [b[0] + dir * len, b[1] + c.rr(-0.03, 0.05) * h];
      const mid = [lerp(b[0], end[0], 0.5), Math.max(b[1], end[1]) + c.rr(0.04, 0.08) * h];
      const tw2 = G.quad([b[0], b[1]], mid, end, 10), L2 = G.len(tw2);
      KW.running(g, tw2, { c: barkC, w: 2.2, len: 8, gap: 5, seed: c.sd() });
      const ns = Math.max(3, Math.round(L2 / (16 / dens)));
      for (let j = 0; j < ns; j++) {
        const p = G.along(tw2, (0.1 + 0.9 * j / ns) * L2);
        const up = j % 3 !== 1;
        const a = up ? -Math.PI / 2 + dir * c.rr(0.15, 0.9) : Math.PI / 2 + dir * c.rr(0.2, 0.8);
        sprigs.push([p.x, p.y, a, c.rr(0.055, 0.1) * h, c.r() < 0.62 ? leafC : leaf2]);
      }
      sprigs.push([end[0], end[1], dir < 0 ? Math.PI + 0.3 : -0.3, c.rr(0.07, 0.1) * h, leafC]);
    });
    limbs.forEach((L, li) => { // a fan of sprigs at each limb end
      const ex = x + L.to[0] * h, ey = y + L.to[1] * h;
      for (let j = 0; j < 5; j++) sprigs.push([ex, ey, -Math.PI / 2 + (j - 2) * 0.55 + c.rr(-0.1, 0.1), c.rr(0.07, 0.11) * h, j % 2 ? leaf2 : leafC]);
    });
    sprigs.forEach((sp, i) => {
      const a = sp[2] + sway(c, i * 0.9, 0.08);
      sprig(g, c, sp[0], sp[1], a, sp[3], { c: sp[4], bend: (i % 2 ? 0.3 : -0.3), gap: 8.5 * Math.max(0.8, k) }, KL);
    });
    return { topY: y - h, trunkTop: topY };
  };

  SW.bush = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'bush'), w = o.w || 220, h = o.h || 150;
    const n = o.n || Math.round(8 + w / 16);
    const greens = o.greens || ['leaf', 'sage', 'green'];
    for (let i = 0; i < n; i++) {
      const u = (i + c.rr(0.1, 0.9)) / n;
      const a = lerp(-Math.PI + 0.28, -0.28, u);
      const bx = x + (u - 0.5) * w * 0.35, by = y;
      const rx = w / 2, ry = h, L = 1 / Math.sqrt(Math.pow(Math.cos(a) / rx, 2) + Math.pow(Math.sin(a) / ry, 2));
      const ang = a + sway(c, i * 0.7, 0.07);
      sprig(g, c, bx, by, ang, L * c.rr(0.78, 1.0), { c: greens[i % greens.length], bend: (u - 0.5) * 0.7, gap: 10 });
    }
    if (o.berries) {
      for (let i = 0; i < Math.round(w / 22); i++) {
        const a = c.rr(-Math.PI + 0.4, -0.4), rad = c.rr(0.35, 0.8);
        K.knot(g, x + Math.cos(a) * w / 2 * rad, y + Math.sin(a) * h * rad, { c: o.berries, r: 3.6, seed: c.sd() });
      }
    }
  };

  SW.grass = function (g, x, y, w, o) {
    o = o || {};
    const c = ctx(o, 'grass'), k = o.h || 1, dens = o.density || 1;
    const greens = o.greens || ['leaf', 'sage', 'green'];
    let px = x + c.rr(0, 20);
    let i = 0;
    while (px < x + w) {
      const cc = greens[i % greens.length], sw = sway(c, i * 1.3, 0.06, 3);
      const kind = c.r();
      if (kind < 0.45) { // fan of straight stitches
        const m = 2 + Math.floor(c.r() * 2);
        for (let j = 0; j < m; j++) {
          const a = -Math.PI / 2 + (j - (m - 1) / 2) * 0.38 + c.rr(-0.1, 0.1) + sw, L = c.rr(16, 32) * k;
          K.straight(g, px, y, px + Math.cos(a) * L, y + Math.sin(a) * L, { c: cc, w: 2.4, seed: c.sd() });
        }
      } else if (kind < 0.85) { // fly stitch tuft
        const L = c.rr(13, 22) * k;
        K.fly(g, px, y - c.rr(4, 9) * k, -Math.PI / 2 + sw, L, 0.55, { c: cc, tail: c.rr(5, 9) * k, w: 2.3, seed: c.sd() });
      } else { // single tall blade, stem stitch
        const L = c.rr(26, 40) * k, bend = c.rr(-0.5, 0.5);
        K.stem(g, G.quad([px, y], [px + bend * 6, y - L * 0.6], [px + bend * 16 + sw * 30, y - L], 5), { c: cc, w: 2.2, seed: c.sd() });
      }
      px += c.rr(16, 40) / dens; i++;
    }
  };

  // an airy mass of pale fly-stitch sprigs over an area (background foliage, hedges, far trees);
  // the top edge follows a soft bumpy line
  SW.hedge = function (g, x0, y0, x1, y1, o) {
    o = o || {};
    const c = ctx(o, 'hedge'), greens = o.greens || ['mint', 'sage', 'fresh'];
    const n = o.n || Math.round((x1 - x0) * (y1 - y0) / 2600);
    const topAt = x => y0 + (y1 - y0) * 0.25 * (1 + Math.sin(x / 70 + c.base % 7) * 0.6 + Math.sin(x / 31) * 0.3);
    for (let i = 0; i < n; i++) {
      const x = c.rr(x0, x1), top = topAt(x), y = top + 18 + (y1 - top - 18) * Math.sqrt(c.r());
      const a = -Math.PI / 2 + c.rr(-1.0, 1.0) + sway(c, i * 0.6, 0.06);
      const L = Math.min(y - top + 10, c.rr(30, 58));
      sprig(g, c, x, y, a, L, { c: greens[i % greens.length], bend: c.rr(-0.4, 0.4), gap: 8 });
    }
  };

  // grass scattered over an area (x0,y0)-(x1,y1): small groups at random places, not rows
  SW.meadow = function (g, x0, y0, x1, y1, o) {
    o = o || {};
    const c = ctx(o, 'meadow'), n = o.n || Math.round((x1 - x0) * (y1 - y0) / 9000);
    for (let i = 0; i < n; i++) {
      const gx = c.rr(x0, x1), gy = y0 + (y1 - y0) * Math.pow(c.r(), 0.8);
      if (o.avoid && o.avoid(gx, gy)) continue;
      SW.grass(g, gx, gy, c.rr(20, 70), c.sub(i, { density: 1.4, h: 0.8 + 0.4 * (gy - y0) / Math.max(1, y1 - y0), greens: o.greens }));
    }
  };

  SW.flower = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'flower'), h = o.h || 110, pr = o.r || 14, np = o.petals || 6;
    const sw = sway(c, c.rr(0, 6), 0.05 * h / 110 * 2.2) * 14;
    const head = [x + (o.lean || c.rr(-8, 8)) + sw, y - h];
    const stem = G.quad([x, y], [x + c.rr(-6, 6), y - h * 0.55], head, 10);
    K.stem(g, stem, { c: o.stemC || 'leaf', w: 2.4, len: 8, seed: c.sd() });
    if (o.leaves !== false) {
      const L = G.len(stem);
      [[0.3, -1], [0.52, 1]].forEach(([u, sd]) => {
        const p = G.along(stem, u * L);
        K.daisy(g, p.x, p.y, p.a + sd * 0.85, h * 0.2, { c: o.leafC || 'leaf', wid: h * 0.07, seed: c.sd() });
      });
    }
    const a0 = c.rr(0, TAU);
    for (let i = 0; i < np; i++) {
      const a = a0 + TAU * i / np;
      K.daisy(g, head[0] + Math.cos(a) * 3, head[1] + Math.sin(a) * 3, a, pr, { c: o.c || 'rose', wid: pr * 0.8, seed: c.sd() });
    }
    K.knot(g, head[0], head[1], { c: o.center || 'yellow', r: Math.max(3, pr * 0.28), seed: c.sd() });
    if (pr > 16) for (let i = 0; i < 3; i++) K.knot(g, head[0] + Math.cos(i * 2.1) * 3.5, head[1] + Math.sin(i * 2.1) * 3.5, { c: o.center || 'yellow', r: 2.6, seed: c.sd() });
    return { head };
  };

  SW.tulip = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'tulip'), h = o.h || 96, s = h / 96;
    const sw = sway(c, c.rr(0, 6), 5 * s);
    const hx = x + (o.lean || c.rr(-5, 5)) + sw, hy = y - h;
    K.stem(g, G.quad([x, y], [x + c.rr(-3, 3), y - h * 0.5], [hx, hy + 6 * s], 8), { c: 'leaf', w: 2.5, seed: c.sd() });
    // two leaves: long straight stitches from the base
    K.stem(g, G.quad([x, y], [x - 12 * s, y - 22 * s], [x - 20 * s, y - 44 * s], 5), { c: 'leaf', w: 2.4, seed: c.sd() });
    K.stem(g, G.quad([x, y], [x + 10 * s, y - 18 * s], [x + 16 * s, y - 36 * s], 5), { c: 'sage', w: 2.4, seed: c.sd() });
    const w = 25 * s, ch = 26 * s;
    const cup = G.cr([[hx - w / 2, hy - ch], [hx - w * 0.47, hy - ch * 0.45], [hx - w * 0.25, hy - ch * 0.06], [hx, hy + 2 * s], [hx + w * 0.25, hy - ch * 0.06], [hx + w * 0.47, hy - ch * 0.45], [hx + w / 2, hy - ch]], false, 4)
      .concat([[hx + w * 0.2, hy - ch * 0.7], [hx, hy - ch * 1.08], [hx - w * 0.2, hy - ch * 0.7]]);
    K.satin(g, cup, { c: o.c || 'red', a: Math.PI / 2, seed: c.sd() });
    K.straight(g, hx, hy - ch * 0.98, hx, hy - 2, { c: shade(o.c || 'red', -0.25), w: 1.8, seed: c.sd() });
  };

  SW.pottedPlant = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'potted'), s = c.s, kind = o.kind || 'fern';
    const pw = (o.potW || 74) * s, ph = (o.potH || 70) * s;
    const top = y - ph;
    // plant first (stems go into the pot), pot on top
    if (kind === 'fern') {
      const n = o.n || 8;
      for (let i = 0; i < n; i++) {
        const u = n === 1 ? 0.5 : i / (n - 1);
        const a = lerp(-Math.PI + 0.45, -0.45, u) + c.rr(-0.12, 0.12) + sway(c, i, 0.08);
        sprig(g, c, x + (u - 0.5) * pw * 0.4, top + 4, a, c.rr(70, 120) * s * (1 - Math.abs(u - 0.5) * 0.6), { c: i % 3 ? 'leaf' : 'sage', bend: (u - 0.5) * 0.9, gap: 10 });
      }
    } else if (kind === 'flowers') {
      const n = o.n || 5, fc = o.flower || ['rose', 'pink', 'red'];
      for (let i = 0; i < n; i++) {
        const u = n === 1 ? 0.5 : i / (n - 1);
        const ang = lerp(-2.4, -0.74, u) + c.rr(-0.1, 0.1), L = c.rr(80, 130) * s;
        const sw = sway(c, i * 1.7, 0.06);
        const end = [x + Math.cos(ang + sw) * L, top + Math.sin(ang + sw) * L];
        const st = G.quad([x + (u - 0.5) * pw * 0.3, top + 4], [x + Math.cos(ang) * L * 0.4, top + Math.sin(ang) * L * 0.6], end, 8);
        K.stem(g, st, { c: 'green', w: 2.3, seed: c.sd() });
        const p = G.along(st, G.len(st) * 0.5);
        sprig(g, c, p.x, p.y, p.a + (u < 0.5 ? -0.9 : 0.9), 26 * s, { c: 'leaf', bend: 0, gap: 8 });
        for (let j = 0; j < 5; j++) { const a = j * TAU / 5 + i; K.daisy(g, end[0] + Math.cos(a) * 2, end[1] + Math.sin(a) * 2, a, 12 * s, { c: Array.isArray(fc) ? fc[i % fc.length] : fc, seed: c.sd() }); }
        K.knot(g, end[0], end[1], { c: 'yellow', r: 3.2, seed: c.sd() });
      }
    } else if (kind === 'cactus') {
      const sw = sway(c, 0.5, 0.02);
      const body = G.ell(x, top - 52 * s, 24 * s, 56 * s, 28);
      const arm = G.cr([[x + 16 * s, top - 46 * s], [x + 40 * s, top - 50 * s], [x + 44 * s, top - 80 * s], [x + 36 * s, top - 92 * s], [x + 28 * s, top - 80 * s], [x + 28 * s, top - 62 * s], [x + 16 * s, top - 58 * s]], true, 4);
      K.satin(g, G.rot(arm, x, top, sw), { c: 'leaf', a: Math.PI / 2, seed: c.sd() });
      K.satin(g, body, { c: 'green', a: Math.PI / 2, seed: c.sd() });
      for (let i = 0; i < 4; i++) K.straight(g, x + (i - 1.5) * 11 * s, top - 100 * s + Math.abs(i - 1.5) * 12 * s, x + (i - 1.5) * 12 * s, top - 8 * s, { c: shade('green', -0.3), w: 1.6, seed: c.sd() });
      for (let i = 0; i < 9; i++) K.cross(g, x + c.rr(-16, 16) * s, top - c.rr(14, 96) * s, 2.6, { c: 'cream', w: 1.6, seed: c.sd() });
      for (let j = 0; j < 5; j++) { const a = -Math.PI / 2 + (j - 2) * 0.55; K.daisy(g, x, top - 108 * s, a, 13 * s, { c: 'pink', seed: c.sd() }); }
      K.knot(g, x, top - 108 * s, { c: 'yellow', r: 3, seed: c.sd() });
    }
    // pot: tapered, rounded foot, rim band, a running-stitch zigzag band
    const potC = o.pot || 'brick';
    const body = G.cr([[x - pw * 0.46, top + 10 * s], [x - pw * 0.42, top + ph * 0.55], [x - pw * 0.34, y - 2], [x, y + 1], [x + pw * 0.34, y - 2], [x + pw * 0.42, top + ph * 0.55], [x + pw * 0.46, top + 10 * s]], false, 4);
    if (o.stripes) K.stripes(g, body, { cs: o.stripes, w: 9 * s, a: Math.PI / 2, seed: c.sd() });
    else K.satin(g, body, { c: potC, a: Math.PI / 2, seed: c.sd() });
    const rim = G.rrect(x - pw / 2 - 3 * s, top, pw + 6 * s, 14 * s, 4 * s);
    K.satin(g, rim, { c: shade(potC, -0.18), a: Math.PI / 2, seed: c.sd() });
    if (!o.stripes && o.band !== false) {
      const zz = [], by = top + ph * 0.48, n = 7;
      for (let i = 0; i <= n; i++) zz.push([x - pw * 0.4 + pw * 0.8 * i / n, by + (i % 2 ? -6 : 6) * s]);
      K.back(g, zz, { c: o.band || 'cream', w: 2.2, len: 8, seed: c.sd() });
    }
    return { topY: top };
  };

  SW.vine = function (g, pts, o) {
    o = o || {};
    const c = ctx(o, 'vine');
    const path = pts.length > 2 ? G.cr(pts, false, 8) : pts;
    K.stem(g, path, { c: o.stemC || 'green', w: 2.5, len: 9, seed: c.sd() });
    const L = G.len(path), every = o.every || 26;
    let i = 0;
    for (let d = every * 0.6; d < L - 4; d += every, i++) {
      const p = G.along(path, d), side = i % 2 ? 1 : -1;
      const a = p.a + side * (0.95 + sway(c, i, 0.15));
      if (o.flower && i % (o.flowerEvery || 4) === 3) {
        const fx = p.x + Math.cos(a) * 12, fy = p.y + Math.sin(a) * 12;
        for (let j = 0; j < 5; j++) { const b = j * TAU / 5 + i; K.daisy(g, fx + Math.cos(b) * 2, fy + Math.sin(b) * 2, b, 10, { c: o.flower, seed: c.sd() }); }
        K.knot(g, fx, fy, { c: o.center || 'yellow', r: 2.8, seed: c.sd() });
      } else {
        K.daisy(g, p.x, p.y, a, c.rr(15, 21), { c: i % 3 ? (o.c || 'leaf') : 'sage', seed: c.sd() });
      }
    }
  };

  // =================================================================== OBJECTS
  SW.cup = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'cup'), s = c.s, w = 36 * s, h = 32 * s, cc = o.c || 'rose';
    // handle
    const hd = G.ell(x + w * 0.5, y - h * 0.55, 9 * s, 9 * s, 16, -Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    K.stem(g, hd, { c: shade(cc, -0.2), w: 3.4, len: 5, seed: c.sd() });
    const body = G.cr([[x - w / 2, y - h], [x - w * 0.47, y - h * 0.4], [x - w * 0.32, y - 1], [x + w * 0.32, y - 1], [x + w * 0.47, y - h * 0.4], [x + w / 2, y - h]], false, 4);
    K.satin(g, body, { c: cc, a: Math.PI / 2, seed: c.sd() });
    K.back(g, G.ell(x, y - h, w / 2, 4 * s, 18), { c: shade(cc, -0.32), closed: true, w: 2, len: 6, seed: c.sd() });
    if (o.band !== false) K.running(g, [[x - w * 0.46, y - h * 0.55], [x + w * 0.46, y - h * 0.55]], { c: o.band || 'white', w: 2, len: 5, gap: 4, seed: c.sd() });
    if (o.saucer) K.satin(g, G.ell(x, y + 2 * s, w * 0.8, 5 * s, 20), { c: o.saucer, a: 0, seed: c.sd() });
    if (o.steam !== false) steam(g, c, x, y - h - 6 * s, s, o.steamC || 'smoke', 2);
  };
  // chain-stitch wisps that rise in held steps
  function steam(g, c, x, y, s, cc, n) {
    const st = Math.floor(c.t * 6 + 1e-6); // 6 held steps a second
    for (let i = 0; i < n; i++) {
      const H = 64 * s, u0 = ((st * 0.11 + i * 0.47) % 1);
      const pts = [];
      const off = (i - (n - 1) / 2) * 18 * s;
      for (let k = 0; k <= 14; k++) {
        const u = u0 * 0.35 + k / 14 * 0.6;
        const yy = y - u * H, xx = x + off + Math.sin(u * 7 + st * 0.9 + i * 0.7) * (2.5 + u * 6) * s;
        pts.push([xx, yy]);
      }
      K.chain(g, pts, { c: cc, w: 2.2, len: 7, seed: c.sd() });
    }
  }

  SW.teapot = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'teapot'), s = c.s, cc = o.c || 'sky', w = 74 * s, h = 52 * s;
    // spout (left) and handle (right) first, body over them
    const spout = [[x - w * 0.38, y - h * 0.32], [x - w * 0.62, y - h * 0.55], [x - w * 0.78, y - h * 0.98], [x - w * 0.7, y - h * 1.02], [x - w * 0.55, y - h * 0.75], [x - w * 0.3, y - h * 0.62]];
    K.satin(g, G.cr(spout, true, 3), { c: shade(cc, -0.1), a: 0.6, seed: c.sd() });
    const hd = G.ell(x + w * 0.46, y - h * 0.55, 15 * s, 17 * s, 18, -Math.PI / 2, Math.PI / 2);
    K.column(g, hd, { c: shade(cc, -0.15), width: 7 * s, seed: c.sd() });
    const body = G.cr([[x - w * 0.5, y - h * 0.55], [x - w * 0.42, y - h * 0.12], [x - w * 0.22, y], [x + w * 0.22, y], [x + w * 0.42, y - h * 0.12], [x + w * 0.5, y - h * 0.55], [x + w * 0.36, y - h * 0.9], [x, y - h], [x - w * 0.36, y - h * 0.9]], true, 4);
    K.satin(g, body, { c: cc, a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.ell(x, y - h - 5 * s, w * 0.24, 7 * s, 18, Math.PI, TAU).concat([[x + w * 0.24, y - h + 1], [x - w * 0.24, y - h + 1]]), { c: shade(cc, -0.12), a: Math.PI / 2, seed: c.sd() });
    K.knot(g, x, y - h - 13 * s, { c: o.knob || 'brick', r: 4.2, seed: c.sd() });
    // a band of little flowers
    for (let i = 0; i < 3; i++) {
      const fx = x + (i - 1) * w * 0.27, fy = y - h * 0.48;
      for (let j = 0; j < 5; j++) { const a = j * TAU / 5 - Math.PI / 2; K.daisy(g, fx, fy, a, 7 * s, { c: o.flower || 'white', wid: 4 * s, seed: c.sd() }); }
      K.knot(g, fx, fy, { c: 'rose', r: 2.4, seed: c.sd() });
    }
    if (o.steam) steam(g, c, x - w * 0.76, y - h * 1.1, s * 0.8, 'smoke', 1);
  };

  SW.letter = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'letter'), s = c.s, w = 70 * s, h = 46 * s, rot = o.rot || 0;
    const R = pts => G.rot(pts, x, y, rot);
    const x0 = x - w / 2, y0 = y - h / 2;
    if (o.open) {
      K.satin(g, R([[x0 + 6 * s, y0 + 6 * s], [x0 + w - 6 * s, y0 + 6 * s], [x0 + w - 6 * s, y0 - h * 0.5], [x0 + 6 * s, y0 - h * 0.5]]), { c: 'cream', a: 0, seed: c.sd() });
      for (let i = 0; i < 3; i++) K.running(g, R([[x0 + 14 * s, y0 - h * 0.36 + i * 8 * s], [x0 + w - 18 * s - i * 6 * s, y0 - h * 0.36 + i * 8 * s]]), { c: 'blue', w: 1.8, len: 5, gap: 3, seed: c.sd() });
    }
    K.satin(g, R(G.rect(x0, y0, w, h)), { c: o.c || 'white', a: 0, seed: c.sd() });
    K.back(g, R(G.rect(x0, y0, w, h)), { c: o.ink || 'brick', closed: true, w: 2.2, len: 8, seed: c.sd() });
    if (o.open) K.back(g, R([[x0, y0], [x + 0, y0 - h * 0.55], [x0 + w, y0]]), { c: o.ink || 'brick', w: 2.2, len: 8, seed: c.sd() });
    else K.back(g, R([[x0, y0], [x, y0 + h * 0.58], [x0 + w, y0]]), { c: o.ink || 'brick', w: 2.2, len: 8, seed: c.sd() });
    K.back(g, R([[x0, y0 + h], [x - w * 0.12, y0 + h * 0.5]]), { c: o.ink || 'brick', w: 2, len: 7, seed: c.sd() });
    K.back(g, R([[x0 + w, y0 + h], [x + w * 0.12, y0 + h * 0.5]]), { c: o.ink || 'brick', w: 2, len: 7, seed: c.sd() });
    if (!o.open) { // stamp: a tiny cross-stitched square
      const sx = x0 + w - 16 * s, sy = y0 + 5 * s;
      K.satin(g, R(G.rect(sx, sy, 11 * s, 12 * s)), { c: o.stamp || 'red', a: Math.PI / 2, seed: c.sd() });
      const p = R([[sx + 5.5 * s, sy + 6 * s]])[0]; K.cross(g, p[0], p[1], 2.4 * s, { c: 'white', w: 1.4, seed: c.sd() });
    }
  };

  SW.basket = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'basket'), s = c.s, w = 88 * s, h = 56 * s, cc = o.c || 'brick';
    const top = y - h;
    // handle behind
    K.stem(g, G.ell(x, top + 2, w * 0.4, h * 0.95, 22, Math.PI, TAU), { c: cc, w: 3, len: 8, seed: c.sd() });
    K.stem(g, G.ell(x, top + 2, w * 0.4 - 4, h * 0.95 - 4, 22, Math.PI, TAU), { c: shade(cc, 0.2), w: 2.4, len: 8, seed: c.sd() });
    // contents peeking over the rim
    const f = o.fill === undefined ? 'apples' : o.fill;
    if (f === 'apples') for (let i = 0; i < 4; i++) K.satin(g, G.ell(x + (i - 1.5) * 19 * s, top - 3 * s - (i % 2) * 5 * s, 11 * s, 10 * s, 16), { c: i % 2 ? 'red' : 'salmon', a: Math.PI / 2, seed: c.sd() });
    if (f === 'bread') { K.satin(g, G.ell(x - 12 * s, top - 6 * s, 30 * s, 12 * s, 18), { c: 'ochre', a: 0.3, seed: c.sd() }); K.satin(g, G.ell(x + 20 * s, top - 4 * s, 22 * s, 11 * s, 18), { c: 'mustard', a: -0.3, seed: c.sd() }); for (let i = 0; i < 3; i++) K.straight(g, x - 26 * s + i * 13 * s, top - 13 * s, x - 20 * s + i * 13 * s, top - 2 * s, { c: 'brown', w: 1.8, seed: c.sd() }); }
    if (f === 'eggs') for (let i = 0; i < 3; i++) K.satin(g, G.ell(x + (i - 1) * 20 * s, top - 6 * s, 9 * s, 12 * s, 16), { c: 'cream', a: Math.PI / 2, seed: c.sd() });
    if (f === 'flowers') for (let i = 0; i < 3; i++) SW.flower(g, x + (i - 1) * 22 * s, top + 6, c.sub(i, { h: 50 * s + i * 8, r: 9, c: ['rose', 'yellow', 'pink'][i], center: i === 1 ? 'brick' : 'yellow', leaves: false }));
    const body = [[x - w / 2, top], [x + w / 2, top], [x + w * 0.4, y], [x - w * 0.4, y]];
    K.lattice(g, body, { c: cc, sp: 9 * s, w: 1.9, seed: c.sd() });
    K.back(g, body, { c: cc, closed: true, w: 2.6, len: 8, seed: c.sd() });
    K.satin(g, G.rrect(x - w / 2 - 3, top - 4 * s, w + 6, 9 * s, 3), { c: shade(cc, -0.1), a: 0.2, seed: c.sd() });
  };

  SW.phone = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'phone'), s = c.s;
    const ring = !!o.ringing, st = Math.floor(c.t * 8 + 1e-6);
    const jx = ring ? (st % 2 ? 2 : -2) * s : 0;
    if ((o.kind || 'old') === 'old') {
      const cc = o.c || 'red', w = 72 * s, h = 40 * s;
      const body = G.cr([[x - w / 2 + jx, y], [x - w * 0.42 + jx, y - h * 0.6], [x - w * 0.28 + jx, y - h], [x + w * 0.28 + jx, y - h], [x + w * 0.42 + jx, y - h * 0.6], [x + w / 2 + jx, y]], false, 4);
      K.satin(g, body, { c: cc, a: Math.PI / 2, seed: c.sd() });
      // handset, lifted a little when ringing
      const hy = y - h - 8 * s - (ring && st % 2 ? 4 * s : 0);
      const hs = G.cr([[x - w * 0.52 + jx, hy + 7 * s], [x - w * 0.5 + jx, hy - 6 * s], [x - w * 0.3 + jx, hy - 8 * s], [x + w * 0.3 + jx, hy - 8 * s], [x + w * 0.5 + jx, hy - 6 * s], [x + w * 0.52 + jx, hy + 7 * s], [x + w * 0.34 + jx, hy + 8 * s], [x + w * 0.28 + jx, hy + 1 * s], [x - w * 0.28 + jx, hy + 1 * s], [x - w * 0.34 + jx, hy + 8 * s]], true, 3);
      K.satin(g, hs, { c: 'black', a: 0, seed: c.sd() });
      // dial
      const dx = x + jx, dy = y - h * 0.48;
      K.satin(g, G.ell(dx, dy, 14 * s, 12 * s, 20), { c: 'cream', a: 0, seed: c.sd() });
      for (let i = 0; i < 8; i++) { const a = -Math.PI * 0.35 + i * TAU / 10; K.knot(g, dx + Math.cos(a) * 9 * s, dy + Math.sin(a) * 7.5 * s, { c: 'black', r: 1.8, seed: c.sd() }); }
      K.knot(g, dx, dy, { c: cc, r: 2.4, seed: c.sd() });
      // coiled cord
      const cord = []; for (let i = 0; i <= 40; i++) { const u = i / 40; cord.push([x + w * 0.5 + jx + u * 34 * s + Math.cos(u * 26) * 4 * s, y - 6 * s + Math.sin(u * 26) * 5 * s + u * 2]); }
      K.back(g, cord, { c: 'black', w: 1.8, len: 5, seed: c.sd() });
    } else {
      const w = 28 * s, h = 50 * s, x0 = x - w / 2 + jx;
      K.satin(g, G.rrect(x0, y - h, w, h, 6 * s), { c: o.c || 'black', a: Math.PI / 2, seed: c.sd() });
      K.satin(g, G.rect(x0 + 4 * s, y - h + 7 * s, w - 8 * s, h - 17 * s), { c: o.screen || 'sky', a: 0, seed: c.sd() });
      K.knot(g, x + jx, y - 5 * s, { c: 'grey', r: 2.2, seed: c.sd() });
      if (o.lines !== false) for (let i = 0; i < 3; i++) K.straight(g, x0 + 8 * s, y - h + 14 * s + i * 8 * s, x0 + w - 8 * s - (i === 2 ? 6 * s : 0), y - h + 14 * s + i * 8 * s, { c: 'white', w: 1.7, seed: c.sd() });
    }
    if (ring) { // straight-stitch "ring" marks, alternating sides per step
      const sc = (o.kind || 'old') === 'old' ? 1 : 0.6, cy = y - 34 * s;
      for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) {
        const a = (sd < 0 ? Math.PI : 0) + (i - 1) * 0.5, r0 = (st % 2 ? 46 : 52) * s * sc, r1 = r0 + 12 * s;
        K.straight(g, x + Math.cos(a) * r0, cy + Math.sin(a) * r0, x + Math.cos(a) * r1, cy + Math.sin(a) * r1, { c: 'brick', w: 2.2, seed: c.sd() });
      }
    }
  };

  SW.clock = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'clock'), r = (o.r || 40) * c.s, cc = o.c || 'mustard';
    K.satin(g, G.ell(x, y, r, r, 40), { c: cc, a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.ell(x, y, r * 0.78, r * 0.78, 36), { c: o.face || 'white', a: 0, seed: c.sd() });
    for (let i = 0; i < 12; i++) {
      const a = i * TAU / 12, r0 = r * (i % 3 ? 0.62 : 0.56), r1 = r * 0.7;
      if (i % 3) K.straight(g, x + Math.cos(a) * r0, y + Math.sin(a) * r0, x + Math.cos(a) * r1, y + Math.sin(a) * r1, { c: 'black', w: 1.8, seed: c.sd() });
      else K.knot(g, x + Math.cos(a) * r * 0.64, y + Math.sin(a) * r * 0.64, { c: 'brick', r: 2.6, seed: c.sd() });
    }
    // time: ticks once a real second; rate = clock seconds per tick
    const secs = (o.time == null ? 10.15 : o.time) * 3600 + Math.floor(c.t + 1e-6) * (o.rate == null ? 1 : o.rate);
    const hA = (secs / 43200) * TAU - Math.PI / 2, mA = ((secs % 3600) / 3600) * TAU - Math.PI / 2, sA = (Math.floor(secs % 60) / 60) * TAU - Math.PI / 2;
    K.back(g, [[x, y], [x + Math.cos(hA) * r * 0.36, y + Math.sin(hA) * r * 0.36]], { c: 'black', w: 3.2, len: 6, seed: c.sd() });
    K.back(g, [[x, y], [x + Math.cos(mA) * r * 0.56, y + Math.sin(mA) * r * 0.56]], { c: 'black', w: 2.6, len: 7, seed: c.sd() });
    if (o.seconds !== false) K.straight(g, x - Math.cos(sA) * r * 0.12, y - Math.sin(sA) * r * 0.12, x + Math.cos(sA) * r * 0.6, y + Math.sin(sA) * r * 0.6, { c: 'red', w: 1.5, seed: c.sd() });
    K.knot(g, x, y, { c: 'red', r: 3, seed: c.sd() });
  };

  SW.lamp = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'lamp'), s = c.s, kind = o.kind || 'table';
    const shadeCs = o.shade || ['rose', 'cream'];
    const st = Math.floor(c.t * 4 + 1e-6);
    let sx = x, sy; // shade bottom centre
    if (kind === 'hanging') {
      const len = (o.len || 160) * s;
      sy = y + len + 46 * s;
      K.back(g, [[x, y], [x, y + len]], { c: 'black', w: 2, len: 9, seed: c.sd() });
      const sh = G.cr([[x - 8 * s, y + len], [x - 34 * s, y + len + 22 * s], [x - 52 * s, sy]], false, 4).concat(G.cr([[x + 52 * s, sy], [x + 34 * s, y + len + 22 * s], [x + 8 * s, y + len]], false, 4));
      K.stripes(g, sh, { cs: shadeCs, w: 8 * s, a: Math.PI / 2, seed: c.sd() });
      K.back(g, [[x - 52 * s, sy], [x + 52 * s, sy]], { c: shade(shadeCs[0], -0.3), w: 2.2, len: 7, seed: c.sd() });
      if (o.on) K.satin(g, G.ell(x, sy + 3 * s, 10 * s, 7 * s, 14), { c: 'yellow', a: 0, seed: c.sd() });
    } else {
      const stemH = (kind === 'floor' ? 300 : 56) * s;
      // base
      K.satin(g, G.ell(x, y - 5 * s, (kind === 'floor' ? 30 : 24) * s, 7 * s, 18).concat([]), { c: o.base || 'mustard', a: 0, seed: c.sd() });
      K.column(g, [[x, y - 6 * s], [x, y - stemH]], { c: o.base || 'mustard', width: 6 * s, seed: c.sd() });
      sy = y - stemH;
      const sw = (kind === 'floor' ? 48 : 40) * s, shH = (kind === 'floor' ? 58 : 48) * s;
      const sh = [[sx - sw * 0.55, sy - shH], [sx + sw * 0.55, sy - shH], [sx + sw, sy], [sx - sw, sy]];
      K.stripes(g, sh, { cs: shadeCs, w: 8 * s, a: Math.PI / 2, seed: c.sd() });
      K.back(g, [[sx - sw, sy], [sx + sw, sy]], { c: shade(shadeCs[0], -0.3), w: 2.2, len: 7, seed: c.sd() });
      K.back(g, [[sx - sw * 0.55, sy - shH], [sx + sw * 0.55, sy - shH]], { c: shade(shadeCs[0], -0.3), w: 2.2, len: 7, seed: c.sd() });
    }
    if (o.on) { // rays of light, flickering lengths
      for (let i = 0; i < 7; i++) {
        const a = Math.PI / 2 + (i - 3) * 0.34, r0 = 16 * s, r1 = r0 + (22 + ((i + st) % 3) * 7) * s;
        K.straight(g, sx + Math.cos(a) * r0, sy + Math.sin(a) * r0, sx + Math.cos(a) * r1, sy + Math.sin(a) * r1, { c: 'yellow', w: 2.2, seed: c.sd() });
      }
    }
  };

  SW.chair = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'chair'), s = c.s, cc = o.c || 'mustard', dir = o.dir || 1, view = o.view || 'side';
    const seatH = 118 * s, backH = 118 * s, lw = 9 * s;
    const dark = shade(cc, -0.22);
    if (view === 'side') {
      const d = 84 * s, xb = x - dir * d / 2, xf = x + dir * d / 2;
      // back legs + back post
      K.column(g, [[xb, y], [xb - dir * 6 * s, y - seatH - backH]], { c: cc, width: lw, seed: c.sd() });
      K.column(g, [[xf, y], [xf + dir * 3 * s, y - seatH]], { c: cc, width: lw, seed: c.sd() });
      // back slats
      for (let i = 0; i < 2; i++) { const yy = y - seatH - backH * (0.45 + i * 0.4); K.column(g, [[xb - dir * 4 * s, yy], [xb + dir * 14 * s, yy]], { c: dark, width: 10 * s, seed: c.sd() }); }
      // stretcher
      K.straight(g, xb, y - seatH * 0.35, xf, y - seatH * 0.35, { c: dark, w: 2.4, seed: c.sd() });
      // seat: a slab
      K.satin(g, G.rrect(Math.min(xb, xf) - 8 * s, y - seatH - 7 * s, d + 16 * s, 14 * s, 4 * s), { c: dark, a: Math.PI / 2, seed: c.sd() });
      return { seatY: y - seatH - 7 * s };
    }
    // front view: back above the seat, two legs, seat slab
    const w = 92 * s;
    for (const sd of [-1, 1]) {
      K.column(g, [[x + sd * w / 2, y], [x + sd * w * 0.47, y - seatH]], { c: cc, width: lw, seed: c.sd() });
      K.column(g, [[x + sd * w * 0.44, y - seatH], [x + sd * w * 0.46, y - seatH - backH]], { c: cc, width: lw, seed: c.sd() });
    }
    for (let i = 0; i < 2; i++) { const yy = y - seatH - backH * (0.55 + i * 0.36); K.column(g, [[x - w * 0.44, yy], [x + w * 0.44, yy]], { c: dark, width: 12 * s, seed: c.sd() }); }
    K.straight(g, x - w * 0.48, y - seatH * 0.4, x + w * 0.48, y - seatH * 0.4, { c: dark, w: 2.4, seed: c.sd() });
    K.satin(g, G.rrect(x - w / 2 - 6 * s, y - seatH - 8 * s, w + 12 * s, 16 * s, 4 * s), { c: dark, a: Math.PI / 2, seed: c.sd() });
    return { seatY: y - seatH - 8 * s };
  };

  SW.table = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'table'), s = c.s, w = (o.w || 300) * s, h = (o.h || 196) * s, cc = o.c || 'wood';
    const topY = y - h, th = 16 * s, lw = 11 * s;
    const dark = shade(cc, -0.2);
    // back legs (shorter, inset), front legs
    for (const sd of [-1, 1]) K.column(g, [[x + sd * (w / 2 - 34 * s), topY + th], [x + sd * (w / 2 - 36 * s), y - 14 * s]], { c: dark, width: lw * 0.85, seed: c.sd() });
    for (const sd of [-1, 1]) K.column(g, [[x + sd * (w / 2 - 16 * s), topY + th], [x + sd * (w / 2 - 12 * s), y]], { c: cc, width: lw, seed: c.sd() });
    // top surface sliver + edge slab
    K.satin(g, [[x - w / 2 + 18 * s, topY - 14 * s], [x + w / 2 - 18 * s, topY - 14 * s], [x + w / 2, topY], [x - w / 2, topY]], { c: shade(cc, 0.12), a: 0, seed: c.sd() });
    K.satin(g, G.rect(x - w / 2, topY, w, th), { c: cc, a: Math.PI / 2, seed: c.sd() });
    if (o.cloth) {
      const cloth = [[x - w / 2 + 18 * s, topY - 14 * s], [x + w / 2 - 18 * s, topY - 14 * s], [x + w / 2 + 4 * s, topY], [x + w / 2 + 4 * s, topY + 56 * s], [x - w / 2 - 4 * s, topY + 56 * s], [x - w / 2 - 4 * s, topY]];
      if (o.cloth === 'stripes') K.stripes(g, cloth, { cs: o.clothCs || ['red', 'cream'], w: 10 * s, a: Math.PI / 2, seed: c.sd() });
      else { K.lattice(g, cloth, { c: o.clothC || 'red', sp: 14 * s, a1: 0, a2: Math.PI / 2, w: 2.6, seed: c.sd() }); }
      const hem = []; for (let i = 0; i <= 16; i++) hem.push([x - w / 2 - 4 * s + (w + 8 * s) * i / 16, topY + 56 * s + (i % 2 ? 5 : 0) * s]);
      K.back(g, hem, { c: o.clothC || 'red', w: 2.4, len: 8, seed: c.sd() });
      K.back(g, [[x - w / 2 - 4 * s, topY], [x - w / 2 - 4 * s, topY + 56 * s]], { c: o.clothC || 'red', w: 2.2, seed: c.sd() });
      K.back(g, [[x + w / 2 + 4 * s, topY], [x + w / 2 + 4 * s, topY + 56 * s]], { c: o.clothC || 'red', w: 2.2, seed: c.sd() });
    }
    return { topY: topY - 6 * s, x0: x - w / 2, x1: x + w / 2 };
  };

  SW.window = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'window'), s = c.s, w = (o.w || 220) * s, h = (o.h || 250) * s;
    const x0 = x - w / 2, y0 = y - h / 2, x1 = x + w / 2, y1 = y + h / 2, fw = 12 * s, fc = o.frame || 'white';
    if (o.sky === 'day') K.satin(g, G.rect(x0, y0, w, h), { c: 'sky', a: 0, seed: c.sd() });
    if (o.sky === 'night') {
      SW.moon(g, x0 + w * 0.68, y0 + h * 0.28, c.sub(1, { r: 22 * s }));
      SW.stars(g, x0 + 14 * s, y0 + 12 * s, w - 28 * s, h * 0.6, c.sub(2, { n: 6 }));
    }
    // frame: a satin column round the glass, and the cross bars
    K.column(g, G.rect(x0 - fw / 2, y0 - fw / 2, w + fw, h + fw), { c: fc, width: fw, closed: true, seed: c.sd() });
    K.column(g, [[x, y0], [x, y1]], { c: fc, width: fw * 0.75, seed: c.sd() });
    K.column(g, [[x0, y - h * 0.08], [x1, y - h * 0.08]], { c: fc, width: fw * 0.75, seed: c.sd() });
    K.back(g, G.rect(x0 - fw, y0 - fw, w + 2 * fw, h + 2 * fw), { c: o.edge || 'grey', closed: true, w: 2, len: 9, seed: c.sd() });
    // sill
    K.satin(g, G.rrect(x0 - fw - 14 * s, y1 + fw, w + 2 * fw + 28 * s, 13 * s, 3), { c: o.sill || 'wood', a: Math.PI / 2, seed: c.sd() });
    // curtains: striped, gathered by a tie
    if (o.curtains !== false) {
      const cs = o.curtains || ['rose', 'cream'];
      const sw = sway(c, 0.3, 0.02);
      const rodY = y0 - fw - 16 * s;
      K.back(g, [[x0 - fw - 40 * s, rodY], [x1 + fw + 40 * s, rodY]], { c: 'brown', w: 3, len: 10, seed: c.sd() });
      K.knot(g, x0 - fw - 44 * s, rodY, { c: 'brown', r: 4.5, seed: c.sd() }); K.knot(g, x1 + fw + 44 * s, rodY, { c: 'brown', r: 4.5, seed: c.sd() });
      for (const sd of [-1, 1]) {
        const ox = sd < 0 ? x0 - fw - 34 * s : x1 + fw + 34 * s, inn = sd < 0 ? x0 + w * 0.2 : x1 - w * 0.2;
        const tieY = y + h * 0.12, tieX = ox - sd * 6 * s + sw * 40 * sd;
        const shape = G.cr([[ox, rodY], [inn, rodY], [lerp(inn, tieX, 0.6) - sd * 6 * s, lerp(rodY, tieY, 0.6)], [tieX + sd * 14 * s, tieY], [tieX + sd * 6 * s, tieY + 30 * s], [tieX - sd * 10 * s + sd * 26 * s, y1 + fw + 40 * s], [ox - sd * 18 * s, y1 + fw + 46 * s], [ox - sd * 10 * s, tieY], [ox, rodY + 20 * s]], true, 4);
        K.stripes(g, shape, { cs, w: 9 * s, a: Math.PI / 2, seed: c.sd() });
        K.satin(g, G.rrect(tieX - 14 * s, tieY - 5 * s, 30 * s, 10 * s, 4), { c: o.tie || 'mustard', a: 0, seed: c.sd() });
      }
    }
    return { x0, y0, x1, y1 };
  };

  SW.cloud = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'cloud'), s = c.s, w = (o.w || 220) * s, h = w * 0.42;
    x += held(c.t, 4) * (o.drift || 0);
    const n = o.bumps || 5, pts = [], circ = [];
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, sp = w / n, rad = sp * 0.64 * (1 + 0.15 * Math.sin(Math.PI * u)) * c.rr(0.92, 1.08);
      circ.push([x - w / 2 + w * u, y + h * 0.2 - sp * 0.25 - h * 0.42 * Math.sin(Math.PI * u) * c.rr(0.85, 1.1), rad]);
    }
    const xa = x - w / 2 - circ[0][2] * 0.25, xb = x + w / 2 + circ[n - 1][2] * 0.25;
    for (let k2 = 0; k2 <= 40; k2++) {
      const px = lerp(xa, xb, k2 / 40);
      let top = y + h * 0.2;
      for (const [cx, cy, rad] of circ) { const dx = px - cx; if (Math.abs(dx) < rad) top = Math.min(top, cy - Math.sqrt(rad * rad - dx * dx)); }
      pts.push([px, top]);
    }
    const bottom = G.quad([xb, y + h * 0.2], [x, y + h * 0.34], [xa, y + h * 0.2], 8);
    K.running(g, pts.concat(bottom), { c: o.c || 'sky', w: 2.6, len: 11, gap: 6, closed: true, seed: c.sd() });
    if (o.inner !== false) K.running(g, G.quad([x - w * 0.3, y + h * 0.08], [x - w * 0.05, y - h * 0.08], [x + w * 0.22, y + h * 0.06], 8), { c: o.c2 || 'white', w: 2.2, len: 9, gap: 6, seed: c.sd() });
    return { x };
  };

  SW.sun = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'sun'), r = (o.r || 48) * c.s, st = Math.floor(c.t * 3 + 1e-6);
    const n = o.rays || 14, rot = (st % 2) * (Math.PI / n);
    for (let i = 0; i < n; i++) {
      const a = rot + i * TAU / n, long = (i + st) % 2 === 0, r0 = r * 1.18, r1 = r * (long ? 1.75 : 1.45);
      K.straight(g, x + Math.cos(a) * r0, y + Math.sin(a) * r0, x + Math.cos(a) * r1, y + Math.sin(a) * r1, { c: long ? (o.c2 || 'mustard') : (o.c || 'yellow'), w: 3, seed: c.sd() });
    }
    K.satin(g, G.ell(x, y, r, r, 40), { c: o.c || 'yellow', a: 0.3, seed: c.sd() });
    K.stem(g, G.ell(x, y, r, r, 40), { c: o.c2 || 'mustard', closed: true, w: 2.4, seed: c.sd() });
  };

  SW.moon = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'moon'), r = (o.r || 40) * c.s;
    const outer = G.ell(x, y, r, r, 30, -Math.PI / 2 - 0.15, Math.PI / 2 + 0.15).reverse();
    const d = r * 0.55;
    // inner arc: points on the circle centred at (x - d, y) between the two horns
    const inner = [];
    const ha = Math.PI / 2 + 0.15, hx = x + Math.cos(ha) * r, hy = y + Math.sin(ha) * r;
    const R2 = Math.hypot(hx - (x - d), hy - y), a0 = Math.atan2(hy - y, hx - (x - d)), a1 = Math.atan2(-hy + y, hx - (x - d));
    for (let i = 0; i <= 24; i++) { const a = lerp(a1, a0, i / 24); inner.push([x - d + Math.cos(a) * R2, y + Math.sin(a) * R2]); }
    // outer goes from bottom horn round the left... build: outer arc on the right side
    const right = G.ell(x, y, r, r, 30, -Math.PI / 2 - 0.15, Math.PI / 2 + 0.15);
    const shape = right.concat(inner.reverse());
    K.satin(g, G.rot(shape.map(p => [p[0] + r * 0.2, p[1]]), x, y, o.rot == null ? -0.35 : o.rot), { c: o.c || 'yellow', a: 0.2, seed: c.sd() });
    void outer;
  };

  SW.stars = function (g, x, y, w, h, o) {
    o = o || {};
    const c = ctx(o, 'stars'), n = o.n || 12, st = Math.floor(c.t * 3 + 1e-6);
    for (let i = 0; i < n; i++) {
      const sx = x + c.r() * w, sy = y + c.r() * h, big = c.r() < 0.35, ph = Math.floor(c.r() * 5);
      const tw = (st + ph) % 5 === 0; // twinkle: shrink for one step
      const r = (big ? 9 : 6) * (tw ? 0.55 : 1) * (o.s || 1);
      K.star(g, sx, sy, r, { c: i % 4 === 0 ? (o.c2 || 'white') : (o.c || 'yellow'), n: big ? 4 : 3, a: c.rr(0, 1), w: 2, seed: c.sd() });
      if (big && !tw) K.knot(g, sx, sy, { c: o.c || 'yellow', r: 2.4, seed: c.sd() });
    }
  };

  SW.rain = function (g, x, y, w, h, o) {
    o = o || {};
    const c = ctx(o, 'rain'), dens = o.density || 1, sp = 66 / Math.sqrt(dens), L = (o.len || 22), sl = o.slant == null ? 0.25 : o.slant;
    const fall = (c.step * 17) % (sp * 2);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    let row = 0;
    for (let yy = y - sp * 2 + fall; yy < y + h; yy += sp, row++) {
      for (let xx = x + ((row % 2) * sp / 2) - sp; xx < x + w + sp; xx += sp) {
        const rk = row - Math.floor(fall / sp), jx = (hash(rk, xx) % 100) / 100 * sp * 0.9, jy = (hash(xx, rk) % 100) / 100 * sp * 0.8;
        if (hash(rk, xx, 3) % 100 < 22) continue; // gaps, so it is not a grid
        const px = xx + jx, py = yy + jy;
        K.straight(g, px, py, px - sl * L, py + L, { c: o.c || 'sky', w: 2.2, seed: c.sd() });
      }
    }
    g.restore();
  };

  SW.birds = function (g, x, y, o) {
    o = o || {};
    const c = ctx(o, 'birds'), n = o.n || 3, s = c.s, st = Math.floor(c.t * 4 + 1e-6);
    const dx = held(c.t, 4) * (o.speed == null ? 30 : o.speed);
    for (let i = 0; i < n; i++) {
      const bx = x + dx + c.rr(-1, 1) * (o.spread || 160), by = y + c.rr(-0.4, 0.4) * (o.spread || 160) + Math.sin(st * 0.7 + i) * 3;
      const up = (st + i) % 2 === 0, k = (c.rr(0.8, 1.2)) * 18 * s;
      const wing = sd => up ? G.quad([bx, by], [bx + sd * k * 0.45, by - k * 0.6], [bx + sd * k, by - k * 0.35], 6) : G.quad([bx, by], [bx + sd * k * 0.5, by - k * 0.3], [bx + sd * k, by + k * 0.12], 6);
      K.back(g, wing(-1).reverse().concat(wing(1).slice(1)), { c: o.c || 'black', w: 2.4, len: 6, seed: c.sd() });
    }
  };

  // =================================================================== LETTERING
  // big satin-stitched title; y = baseline, size = capital height. Returns the width.
  SW.title = function (g, text, x, y, size, o) {
    o = o || {};
    const c = ctx(o, 'title:' + text);
    return K.text(g, text, x, y, size || 120, { c: o.c || 'title', style: o.style || 'satin', align: o.align || 'center', track: o.track, w: o.w, seed: c.sd() });
  };

  // small backstitched label on a stitched board; (x, y) = centre of the board
  SW.sign = function (g, text, x, y, o) {
    o = o || {};
    const c = ctx(o, 'sign:' + text), size = o.size || 30;
    const tw = K.textWidth(text, size, {});
    const w = o.w || Math.max(size * 2.2, tw + size * 1.6), h = o.h || size * 2.1;
    const x0 = x - w / 2, y0 = y - h / 2;
    const mount = o.mount || 'post';
    if (mount === 'post') K.column(g, [[x, y + h / 2 - 4], [x, y + h / 2 + (o.postH || 160)]], { c: o.post || 'brown', width: 10, seed: c.sd() });
    else if (mount === 'hang') {
      K.back(g, [[x0 + w * 0.2, y0 + 2], [x, y0 - h * 0.7], [x0 + w * 0.8, y0 + 2]], { c: o.post || 'brown', w: 2.2, len: 8, seed: c.sd() });
      K.knot(g, x, y0 - h * 0.7, { c: 'brown', r: 4, seed: c.sd() });
    }
    const board = G.rrect(x0, y0, w, h, o.r == null ? 8 : o.r);
    if (o.board !== null) K.satin(g, board, { c: o.board || 'white', a: 0, seed: c.sd() });
    K.chain(g, board, { c: o.frame || 'brick', closed: true, w: 2.4, len: 9, seed: c.sd() });
    K.text(g, text, x, y + size / 2, size, { c: o.ink || 'black', style: o.style || 'back', align: 'center', seed: c.sd() });
    return { w, h };
  };

  // =================================================================== PLACES
  // shared: a running-stitch floor line and perspective floor dashes below it
  function floorLines(g, c, y, o) {
    o = o || {};
    K.running(g, [[o.x0 || -10, y], [o.x1 || 1930, y]], { c: o.c || 'brick', w: 2.8, len: 16, gap: 9, seed: c.sd() });
    if (o.persp === false) return;
    const vp = o.vp == null ? 960 : o.vp, k = o.k || 1.7, sp = o.sp || 100;
    for (let fx = (o.x0 || 0) - 400; fx <= (o.x1 || 1920) + 400; fx += sp) {
      const bx = vp + (fx - vp) * k;
      const y2 = o.yb || 1090;
      const ax = fx, ay = y + 10;
      // clip the line to the frame
      if (Math.max(ax, bx) < -20 || Math.min(ax, bx) > 1940) continue;
      if (o.skip && o.skip(ax, bx)) continue;
      K.running(g, [[ax, ay], [bx, y2]], { c: o.c || 'brick', w: 2.6, len: 18, gap: 10, seed: c.sd() });
    }
  }

  SW.kitchen = function (g, o) {
    o = o || {};
    const c = ctx(o, 'kitchen');
    const floorY = 812;
    // back wall: a dado line in running stitch
    K.running(g, [[-10, 560], [1930, 560]], { c: 'mustard', w: 2.4, len: 10, gap: 10, seed: c.sd() });
    floorLines(g, c, floorY, { c: 'brick', sp: 120, k: 1.5 });
    // shelf with jars, left
    const shY = 380, sx0 = 170, sx1 = 560;
    K.satin(g, G.rect(sx0, shY, sx1 - sx0, 14), { c: 'wood', a: Math.PI / 2, seed: c.sd() });
    for (const bx of [sx0 + 40, sx1 - 40]) K.stem(g, [[bx, shY + 14], [bx, shY + 44], [bx - 26, shY + 14]], { c: 'brown', w: 2.6, seed: c.sd() });
    const jars = [[215, 62, 'mustard', 'brick'], [282, 80, 'rose', 'wine'], [352, 54, 'sage', 'brick'], [470, 70, 'sky', 'mustard']];
    jars.forEach(([jx, jh, jc, lc], i) => {
      const jw = 44 + (i % 2) * 8;
      K.satin(g, G.rrect(jx - jw / 2, shY - jh, jw, jh - 1, 9), { c: jc, a: Math.PI / 2, seed: c.sd() });
      K.satin(g, G.rect(jx - jw / 2 + 4, shY - jh - 10, jw - 8, 11), { c: lc, a: 0, seed: c.sd() });
      K.running(g, [[jx - jw / 2 + 8, shY - jh * 0.5], [jx + jw / 2 - 8, shY - jh * 0.5]], { c: 'white', w: 2, len: 5, gap: 4, seed: c.sd() });
    });
    SW.pottedPlant(g, 410, shY, c.sub(1, { s: 0.45, kind: 'fern', pot: 'brick', band: false }));
    // clock above the table, window right, a hanging lamp
    SW.clock(g, 960, 230, c.sub(2, { r: 44, time: o.time == null ? 8.2 : o.time }));
    const win = SW.window(g, 1500, 360, c.sub(3, { w: 230, h: 230, curtains: ['rose', 'cream'], sky: o.sky === 'night' ? 'night' : null }));
    if (o.sky !== 'night') SW.cloud(g, 1470, 330, c.sub(4, { w: 120, drift: 0, inner: false }));
    SW.pottedPlant(g, 1500, win.y1 + 10, c.sub(5, { s: 0.55, kind: 'flowers', pot: 'mustard', band: 'brick' }));
    // chairs behind the table (front view)
    const ch1 = SW.chair(g, 830, 860, c.sub(6, { view: 'front', c: 'mustard' }));
    SW.chair(g, 1090, 860, c.sub(7, { view: 'front', c: 'mustard' }));
    SW.pottedPlant(g, 1760, 900, c.sub(8, { s: 1.15, kind: 'fern', pot: 'brick' }));
    return {
      floorY,
      anchors: {
        seats: [{ x: 830, y: ch1.seatY }, { x: 1090, y: ch1.seatY }],
        tableTop: { x: 960, y: 680, x0: 700, x1: 1220 },
        stand: [{ x: 360, y: 900 }, { x: 560, y: 920 }, { x: 1380, y: 920 }],
        window: { x: 1500, y: 360 }, shelf: { x: 365, y: shY }, clock: { x: 960, y: 230 },
      },
    };
  };
  SW.kitchenFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'kitchenFront');
    const tb = SW.table(g, 960, 905, c.sub(1, { w: 540, h: 220, c: 'wood', cloth: 'check', clothC: 'red' }));
    SW.teapot(g, 880, tb.topY + 4, c.sub(2, { s: 1.2, c: 'sky', steam: false }));
    SW.cup(g, 1010, tb.topY + 4, c.sub(3, { s: 1.15, c: 'rose' }));
    SW.cup(g, 760, tb.topY + 4, c.sub(4, { s: 1.15, c: 'mustard', steam: false }));
    SW.basket(g, 1130, tb.topY + 4, c.sub(5, { s: 0.95, fill: 'bread' }));
  };

  // the garden's still layer: fence, path, stones, the tree's wood, the bushes along the fence
  function gardenStill(g, o) {
    const c = ctx(o, 'garden'), floorY = 700;
    const fy0 = 520, fy1 = floorY;
    SW.hedge(g, 0, 380, 760, 690, c.sub(7, { sway: 0 }));
    SW.hedge(g, 1060, 430, 1460, 690, c.sub(8, { sway: 0, n: 30 }));
    // fence: pointed pickets in running stitch, two rails
    for (let fx = -20; fx < 1400; fx += 58) {
      const px = fx + c.rr(-3, 3), top = fy0 + c.rr(-6, 6);
      K.running(g, [[px - 14, fy1], [px - 14, top + 16], [px, top], [px + 14, top + 16], [px + 14, fy1]], { c: 'brown', w: 2.6, len: 12, gap: 7, seed: c.sd() });
    }
    for (const ry of [fy0 + 50, fy0 + 130]) K.running(g, [[-10, ry], [1400, ry + 4]], { c: 'brown', w: 2.8, len: 16, gap: 8, seed: c.sd() });
    K.running(g, [[-10, floorY], [1930, floorY]], { c: 'leaf', w: 2.4, len: 12, gap: 12, seed: c.sd() });
    SW.tree(g, 1620, floorY + 20, c.sub(4, { h: 820, trunk: 'salmon', bark: 'rose', part: 'wood' }));
    SW.bush(g, 300, floorY, c.sub(5, { w: 260, h: 140, berries: 'red', sway: 0 }));
    SW.bush(g, 1180, floorY, c.sub(6, { w: 220, h: 120, sway: 0 }));
    // the path: two running-stitch edges converging, stepping stones
    K.running(g, G.quad([700, 1090], [800, 860], [890, floorY], 10), { c: 'ochre', w: 2.6, len: 14, gap: 9, seed: c.sd() });
    K.running(g, G.quad([1220, 1090], [1110, 860], [1010, floorY], 10), { c: 'ochre', w: 2.6, len: 14, gap: 9, seed: c.sd() });
    [[960, 1040, 70, 18], [955, 940, 54, 14], [962, 860, 42, 11], [958, 795, 32, 9], [960, 742, 24, 7]].forEach(([sx, sy, rx, ry]) =>
      K.satin(g, G.ell(sx, sy, rx, ry, 20), { c: 'stone', a: 0, seed: c.sd() }));
  }
  SW.garden = function (g, o) {
    o = o || {};
    const c = ctx(o, 'garden');
    const floorY = 700;
    if (o.sky === 'night') { SW.moon(g, 300, 160, c.sub(1, { r: 46 })); SW.stars(g, 80, 60, 1100, 300, c.sub(2, { n: 14 })); }
    else { SW.sun(g, 260, 170, c.sub(1, { r: 50 })); SW.cloud(g, 760, 170, c.sub(2, { w: 260, drift: o.drift == null ? 14 : o.drift })); }
    if (o.birds !== false && o.sky !== 'night') SW.birds(g, 1080, 260, c.sub(3, { n: 3, speed: 18, spread: 90 }));
    still(g, c, 'garden', [0, 0, 1920, 1080], gardenStill);
    // the tree's leaves sway, live
    SW.tree(g, 1620, floorY + 20, c.sub(4, { h: 820, trunk: 'salmon', bark: 'rose', part: 'leaves' }));
    // flower beds
    const fl = [[140, 800, 'rose'], [210, 830, 'yellow'], [520, 780, 'pink'], [1350, 790, 'rose'], [1430, 840, 'yellow'], [1800, 800, 'pink']];
    fl.forEach(([fx, fy, fc], i) => SW.flower(g, fx, fy, c.sub(10 + i, { h: 90 + (i % 3) * 18, c: fc, center: fc === 'yellow' ? 'brick' : 'yellow' })));
    [[340, 790], [380, 805], [600, 820], [1520, 800], [1570, 830]].forEach(([tx, ty], i) => SW.tulip(g, tx, ty, c.sub(20 + i, { c: i % 2 ? 'red' : 'rose' })));
    SW.grass(g, 0, floorY + 8, 1920, c.sub(30, { density: 0.7 }));
    const onPath = (gx, gy) => { const u = (gy - floorY) / (1090 - floorY), half = 55 + u * 230; return Math.abs(gx - 960) < half + 20; };
    SW.meadow(g, 0, floorY + 40, 1920, 1060, c.sub(31, { n: 34, avoid: onPath }));
    if (o.rain) SW.rain(g, 0, 0, 1920, 1080, c.sub(40, {}));
    return {
      floorY,
      anchors: {
        path: { x: 960, y: 960 }, stand: [{ x: 620, y: 940 }, { x: 960, y: 900 }, { x: 1300, y: 940 }],
        tree: { x: 1620, y: floorY + 20 }, fenceTop: { y: 520 },
      },
    };
  };
  SW.gardenFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'gardenFront');
    SW.bush(g, 120, 1090, c.sub(1, { w: 300, h: 200 }));
    SW.bush(g, 1840, 1090, c.sub(2, { w: 260, h: 170, berries: 'rose' }));
    [[300, 1070, 'red'], [350, 1060, 'rose'], [1620, 1072, 'red']].forEach(([x, y, cc], i) => SW.tulip(g, x, y, c.sub(3 + i, { h: 110, c: cc })));
    SW.flower(g, 1700, 1076, c.sub(9, { h: 130, c: 'pink', r: 17 }));
    SW.grass(g, 380, 1078, 1180, c.sub(10, { density: 0.5, h: 1.2 }));
  };

  const HOUSES = [
    { x0: 110, x1: 640, wallTop: 470, wall: 'rose', roof: 'brick', door: 'wine', kind: 'satin' },
    { x0: 680, x1: 1200, wallTop: 400, wall: 'mustard', roof: 'red', door: 'blue', kind: 'satin' },
    { x0: 1240, x1: 1810, wallTop: 500, wall: null, roof: 'brick', door: 'green', kind: 'brick' },
  ];
  const doorX = (hs, i) => (i === 1 ? (hs.x0 + hs.x1) / 2 : i === 0 ? hs.x0 + (hs.x1 - hs.x0) * 0.68 : hs.x0 + (hs.x1 - hs.x0) * 0.3);
  // the street's still layer: three house fronts
  function streetHouses(g, o) {
    const c = ctx(o, 'street'), floorY = 860;
    HOUSES.forEach((hs, i) => {
      const { x0, x1, wallTop } = hs, w = x1 - x0;
      // roof: a trapezoid outline in running stitch with rows of tiles
      const rh = 120, ov = 26;
      const roof = [[x0 - ov, wallTop], [x0 + 40, wallTop - rh], [x1 - 40, wallTop - rh], [x1 + ov, wallTop]];
      if (i === 1) K.satin(g, G.rect(x1 - 130, wallTop - rh - 70, 44, 80), { c: 'brick', a: Math.PI / 2, seed: c.sd() }); // chimney
      K.running(g, roof.concat([roof[0]]), { c: hs.roof, w: 2.8, len: 14, gap: 7, seed: c.sd() });
      for (let tx = x0 - ov + 22; tx < x1 + ov - 10; tx += 20) {
        const u = (tx - (x0 - ov)) / (w + 2 * ov);
        K.running(g, [[lerp(x0 + 40, x1 - 40, u), wallTop - rh + 8], [tx, wallTop - 6]], { c: hs.roof, w: 2.4, len: 9, gap: 6, seed: c.sd() });
      }
      // wall: satin, or an outline with running-stitch brick courses
      const wall = G.rect(x0, wallTop, w, floorY - wallTop);
      if (hs.kind === 'satin') K.satin(g, wall, { c: hs.wall, a: Math.PI / 2, seed: c.sd() });
      else {
        K.back(g, wall, { c: 'brick', closed: true, w: 2.6, len: 12, seed: c.sd() });
        for (let by = wallTop + 34; by < floorY - 10; by += 34) K.running(g, [[x0 + 6, by], [x1 - 6, by]], { c: 'salmon', w: 2, len: 22, gap: 12, seed: c.sd() });
      }
      // door with a step
      const dw = 110, dh = 230, dx = doorX(hs, i);
      K.satin(g, G.rrect(dx - dw / 2, floorY - dh, dw, dh, 10), { c: hs.door, a: Math.PI / 2, seed: c.sd() });
      K.back(g, [[dx - dw / 2 + 14, floorY - dh + 20], [dx + dw / 2 - 14, floorY - dh + 20], [dx + dw / 2 - 14, floorY - dh * 0.55], [dx - dw / 2 + 14, floorY - dh * 0.55]], { c: shade(hs.door, 0.3), closed: true, w: 2, seed: c.sd() });
      K.knot(g, dx + dw / 2 - 18, floorY - dh * 0.45, { c: 'yellow', r: 4.6, seed: c.sd() });
      K.satin(g, G.rect(dx - dw / 2 - 12, floorY - 2, dw + 24, 14), { c: 'stone', a: Math.PI / 2, seed: c.sd() });
      // windows
      const wins = i === 1 ? [[x0 + 110, wallTop + 120], [x1 - 110, wallTop + 120]] : i === 0 ? [[x0 + 120, wallTop + 150]] : [[x0 + w * 0.7, wallTop + 120]];
      wins.forEach(([wx, wy], j) => SW.window(g, wx, wy, c.sub(10 + i * 3 + j, { w: 110, h: 120, frame: 'white', curtains: (i + j) % 2 ? ['red', 'cream'] : false, sky: o.sky === 'night' ? null : 'day', sill: 'brown', sway: 0 })));
      if (i === 2) SW.sign(g, '12', x0 + w * 0.3, floorY - 280, c.sub(20, { size: 26, mount: 'none', board: 'white', frame: 'blue', ink: 'blue', w: 60, h: 40 }));
    });
  }
  SW.street = function (g, o) {
    o = o || {};
    const c = ctx(o, 'street');
    const floorY = 860;
    if (o.sky === 'night') { SW.moon(g, 1720, 120, c.sub(1, { r: 40 })); SW.stars(g, 100, 40, 1700, 160, c.sub(2, { n: 12 })); }
    else { SW.cloud(g, 520, 120, c.sub(1, { w: 230, drift: o.drift == null ? 12 : o.drift })); SW.cloud(g, 1500, 90, c.sub(2, { w: 170, drift: o.drift == null ? 9 : o.drift })); }
    still(g, c, 'street', [60, 196, 1800, 690], streetHouses);
    steam(g, c, 1092, 200, 1.1, 'smoke', 1); // from the chimney
    const doors = HOUSES.map((hs, i) => ({ x: doorX(hs, i), y: floorY + 16 }));
    // pavement and road lines
    K.running(g, [[-10, floorY + 16], [1930, floorY + 16]], { c: 'grey', w: 2.8, len: 18, gap: 8, seed: c.sd() });
    K.running(g, [[-10, 990], [1930, 990]], { c: 'grey', w: 2.8, len: 30, gap: 14, seed: c.sd() });
    K.running(g, [[-10, 1050], [1930, 1050]], { c: 'mustard', w: 3, len: 40, gap: 40, seed: c.sd() });
    SW.grass(g, 0, floorY + 14, 110, c.sub(40, {})); SW.grass(g, 1810, floorY + 14, 110, c.sub(41, {}));
    SW.pottedPlant(g, 560, floorY + 4, c.sub(42, { s: 0.8, kind: 'flowers', pot: 'brick' }));
    return {
      floorY: floorY + 16,
      anchors: { doors, stand: [{ x: 400, y: 960 }, { x: 960, y: 960 }, { x: 1500, y: 960 }], pavementY: floorY + 16, roadY: 1050 },
    };
  };
  SW.streetFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'streetFront');
    // a lamp post in front, left
    const px = 230, py = 1085;
    K.column(g, [[px, py], [px, 600]], { c: 'black', width: 12, seed: c.sd() });
    K.satin(g, G.rect(px - 22, py - 30, 44, 30), { c: 'black', a: Math.PI / 2, seed: c.sd() });
    const lan = [[px - 26, 600], [px + 26, 600], [px + 34, 540], [px - 34, 540]];
    K.satin(g, lan, { c: o.sky === 'night' ? 'yellow' : 'cream', a: Math.PI / 2, seed: c.sd() });
    K.back(g, lan, { c: 'black', closed: true, w: 3, seed: c.sd() });
    K.satin(g, [[px - 42, 540], [px + 42, 540], [px, 506]], { c: 'black', a: Math.PI / 2, seed: c.sd() });
    K.knot(g, px, 500, { c: 'black', r: 5, seed: c.sd() });
    SW.bush(g, 1760, 1090, c.sub(2, { w: 240, h: 150 }));
  };

  SW.bedroom = function (g, o) {
    o = o || {};
    const c = ctx(o, 'bedroom');
    const floorY = 780, night = o.sky !== 'day';
    floorLines(g, c, floorY, { c: 'brick', sp: 120, k: 1.5 });
    // window behind the bed
    SW.window(g, 1080, 330, c.sub(1, { w: 240, h: 220, curtains: ['sky', 'cream'], sky: night ? 'night' : null, tie: 'rose' }));
    // headboard (left) and bed base
    const hx = 520, bx1 = 1380, mtY = 640;
    K.satin(g, G.rrect(hx - 26, 470, 46, 420, 14), { c: 'wood', a: 0, seed: c.sd() });
    K.satin(g, G.cr([[hx + 20, 480], [hx + 60, 455], [hx + 100, 480]], false, 4).concat([[hx + 100, 640], [hx + 20, 640]]), { c: 'wood', a: Math.PI / 2, seed: c.sd() });
    // mattress
    K.satin(g, G.rrect(hx + 20, mtY - 6, bx1 - hx - 30, 56, 12), { c: 'white', a: 0, seed: c.sd() });
    K.satin(g, G.rect(hx + 20, mtY + 50, bx1 - hx - 30, 36), { c: shade('wood', -0.1), a: Math.PI / 2, seed: c.sd() });
    for (const lx of [hx + 40, bx1 - 30]) K.column(g, [[lx, mtY + 86], [lx, floorY + 70]], { c: 'wood', width: 14, seed: c.sd() });
    // pillow
    K.satin(g, G.cr([[hx + 36, mtY - 4], [hx + 40, mtY - 52], [hx + 120, mtY - 62], [hx + 190, mtY - 50], [hx + 196, mtY - 6], [hx + 110, mtY + 2]], true, 4), { c: 'cream', a: 0.15, seed: c.sd() });
    K.back(g, G.cr([[hx + 36, mtY - 4], [hx + 40, mtY - 52], [hx + 120, mtY - 62], [hx + 190, mtY - 50], [hx + 196, mtY - 6], [hx + 110, mtY + 2]], true, 4), { c: 'sky', closed: true, w: 2.2, seed: c.sd() });
    // bedside table with a lamp and a clock
    const tb = SW.table(g, 330, floorY + 90, c.sub(2, { w: 150, h: 170, c: 'wood' }));
    SW.lamp(g, 300, tb.topY + 6, c.sub(3, { kind: 'table', on: night, shade: ['rose', 'cream'] }));
    SW.clock(g, 370, tb.topY - 26, c.sub(4, { r: 22, time: o.time == null ? 6.98 : o.time, c: 'red', seconds: false }));
    // rug
    K.running(g, G.ell(960, 980, 300, 54, 40), { c: 'rose', closed: true, w: 2.6, len: 14, gap: 8, seed: c.sd() });
    K.running(g, G.ell(960, 980, 250, 38, 40), { c: 'mustard', closed: true, w: 2.4, len: 10, gap: 8, seed: c.sd() });
    // slippers
    for (const sx of [880, 930]) K.satin(g, G.ell(sx, 900, 18, 9, 16), { c: 'wine', a: 0, seed: c.sd() });
    SW.pottedPlant(g, 1700, floorY + 110, c.sub(5, { s: 1.1, kind: 'cactus', pot: 'mustard', band: 'brick' }));
    return {
      floorY,
      anchors: {
        pillow: { x: hx + 116, y: mtY - 40 }, bedTop: { y: mtY - 6, x0: hx + 20, x1: bx1 - 10 }, sitEdge: { x: 1000, y: mtY },
        lamp: { x: 300, y: tb.topY }, stand: [{ x: 640, y: 940 }, { x: 1500, y: 940 }], window: { x: 1080, y: 330 },
      },
    };
  };
  SW.bedroomFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'bedroomFront');
    const hx = 520, bx1 = 1380, mtY = 640;
    // blanket in stripes over the bed, hanging over the side with a hem
    const bl = G.cr([[hx + 170, mtY - 46], [hx + 420, mtY - 58], [bx1 - 40, mtY - 44], [bx1 + 4, mtY - 20]], false, 5)
      .concat([[bx1 + 8, mtY + 110], [hx + 170, mtY + 110]]);
    K.stripes(g, bl, { cs: o.blanket || ['red', 'pink', 'cream', 'pink'], w: 13, a: 0, seed: c.sd() });
    K.back(g, [[hx + 170, mtY + 110], [bx1 + 8, mtY + 110]], { c: 'wine', w: 2.6, len: 9, seed: c.sd() });
    K.running(g, [[hx + 170, mtY + 98], [bx1 + 8, mtY + 98]], { c: 'white', w: 2.2, len: 8, gap: 6, seed: c.sd() });
    // a sheet fold over the top of the blanket
    K.satin(g, G.cr([[hx + 160, mtY - 48], [hx + 186, mtY - 54], [hx + 212, mtY - 50], [hx + 214, mtY + 40], [hx + 210, mtY + 111], [hx + 162, mtY + 111], [hx + 158, mtY + 30]], true, 4), { c: 'white', a: Math.PI / 2, seed: c.sd() });
    // footboard
    K.satin(g, G.rrect(bx1 - 14, 560, 40, 330, 12), { c: 'wood', a: 0, seed: c.sd() });
  };

  SW.busStop = function (g, o) {
    o = o || {};
    const c = ctx(o, 'busStop');
    const floorY = 820;
    if (o.sky === 'night') { SW.moon(g, 1650, 140, c.sub(1, { r: 40 })); SW.stars(g, 100, 40, 1700, 220, c.sub(2, { n: 12 })); }
    else { SW.cloud(g, 420, 150, c.sub(1, { w: 240, drift: o.drift == null ? 14 : o.drift })); SW.cloud(g, 1350, 110, c.sub(2, { w: 180, drift: o.drift == null ? 10 : o.drift })); }
    still(g, c, 'busHedge', [30, 500, 600, 340], (cg, oo) => SW.hedge(cg, 50, 560, 600, 822, Object.assign({}, oo, { sway: 0, n: 46 })));
    // shelter: roof bar, back posts, glass in running stitch
    const sx0 = 640, sx1 = 1380, roofY = 360;
    K.satin(g, G.rect(sx0 - 40, roofY - 26, sx1 - sx0 + 80, 26), { c: 'blue', a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.rect(sx0 - 40, roofY - 34, sx1 - sx0 + 80, 8), { c: 'navy', a: Math.PI / 2, seed: c.sd() });
    for (const px of [sx0, sx1]) K.column(g, [[px, roofY], [px, floorY]], { c: 'navy', width: 12, seed: c.sd() });
    K.running(g, G.rect(sx0 + 30, roofY + 40, sx1 - sx0 - 60, 300), { c: 'sky', closed: true, w: 2.4, len: 14, gap: 8, seed: c.sd() });
    for (let i = 0; i < 3; i++) K.straight(g, sx0 + 80 + i * 40, roofY + 80, sx0 + 140 + i * 40, roofY + 140, { c: 'white', w: 2, seed: c.sd() });
    // timetable on the glass
    SW.sign(g, 'times', sx1 - 140, roofY + 140, c.sub(3, { size: 22, mount: 'none', board: 'white', frame: 'navy', ink: 'navy', w: 120, h: 110 }));
    // bench
    const bx0 = 760, bx1 = 1200, seatY = 700;
    for (const lx of [bx0 + 40, bx1 - 40]) K.column(g, [[lx, seatY], [lx, floorY + 4]], { c: 'black', width: 10, seed: c.sd() });
    K.satin(g, G.rect(bx0, seatY - 104, bx1 - bx0, 22), { c: 'brick', a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.rect(bx0, seatY - 70, bx1 - bx0, 22), { c: 'brick', a: Math.PI / 2, seed: c.sd() });
    for (const lx of [bx0 + 40, bx1 - 40]) K.column(g, [[lx, seatY], [lx, seatY - 112]], { c: 'black', width: 8, seed: c.sd() });
    K.satin(g, G.rect(bx0 - 10, seatY - 12, bx1 - bx0 + 20, 20), { c: 'red', a: Math.PI / 2, seed: c.sd() });
    // kerb, road
    K.running(g, [[-10, floorY], [1930, floorY]], { c: 'grey', w: 2.8, len: 18, gap: 8, seed: c.sd() });
    K.running(g, [[-10, floorY + 30], [1930, floorY + 30]], { c: 'grey', w: 2.4, len: 10, gap: 10, seed: c.sd() });
    K.running(g, [[-10, 1010], [1930, 1010]], { c: 'mustard', w: 3, len: 44, gap: 40, seed: c.sd() });
    SW.grass(g, 0, floorY, 560, c.sub(4, {})); SW.grass(g, 1460, floorY, 460, c.sub(5, {}));
    SW.bush(g, 300, floorY, c.sub(6, { w: 200, h: 120 }));
    if (o.rain) SW.rain(g, 0, 0, 1920, 1080, c.sub(7, {}));
    return {
      floorY,
      anchors: { seats: [{ x: 860, y: seatY - 12 }, { x: 980, y: seatY - 12 }, { x: 1100, y: seatY - 12 }], stand: [{ x: 520, y: 880 }, { x: 1500, y: 880 }], sign: { x: 1580, y: 330 }, kerbY: floorY },
    };
  };
  SW.busStopFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'busStopFront');
    // the bus sign on its pole, in front
    const px = 1580;
    K.column(g, [[px, 900], [px, 380]], { c: 'grey', width: 11, seed: c.sd() });
    K.satin(g, G.ell(px, 330, 68, 68, 36), { c: 'red', a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.ell(px, 330, 50, 50, 32), { c: 'white', a: 0, seed: c.sd() });
    K.text(g, 'BUS', px, 346, 28, { c: 'navy', style: 'satin', seed: c.sd() });
    SW.sign(g, 'line 24', px, 460, c.sub(2, { size: 20, mount: 'none', board: 'mustard', frame: 'brick', ink: 'black', w: 120, h: 44 }));
  };

  SW.room = function (g, o) {
    o = o || {};
    const c = ctx(o, 'room');
    const floorY = 760;
    const dx0 = 1060, dx1 = 1440, dTop = 250, fw = 46;
    floorLines(g, c, floorY, { c: 'red', sp: 110, k: 1.7, vp: 960 });
    // doorway: satin frame with rounded top corners, vertical thread curtain inside, a step
    // curtain of vertical stitches inside the opening
    const ri = 70, ro = ri + fw;
    for (let lx = dx0 + 16, i = 0; lx < dx1 - 8; lx += 22, i++) {
      const dl = Math.max(0, dx0 + ri - lx, lx - (dx1 - ri));
      const topAt = dTop + ri - Math.sqrt(Math.max(0, ri * ri - dl * dl));
      const sw = sway(c, i * 0.4, 1.5, 6);
      K.running(g, [[lx, topAt + 8], [lx + sw * 2, floorY - 20]], { c: i % 3 === 1 ? 'pink' : 'yellow', w: 2.2, len: 12, gap: 7, seed: c.sd() });
    }
    // the frame: an arch band (rounded top corners), satin across the band
    const outer = archPath(dx0 - fw, dx1 + fw, dTop - fw, floorY, ro), inner = archPath(dx0, dx1, dTop, floorY, ri);
    K.satin(g, outer.concat(inner.reverse()), { c: 'mustard', a: 0, seed: c.sd() });
    // vertical satin on the jambs (stitch direction like a real doorway band)
    K.satin(g, G.rect(dx0 - fw, dTop + ri, fw, floorY - dTop - ri), { c: 'mustard', a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.rect(dx1, dTop + ri, fw, floorY - dTop - ri), { c: 'mustard', a: Math.PI / 2, seed: c.sd() });
    K.satin(g, G.rect(dx0 - fw - 10, floorY, dx1 - dx0 + 2 * fw + 20, 22), { c: 'yellow', a: Math.PI / 2, seed: c.sd() });
    K.running(g, [[dx0 - fw - 6, floorY + 32], [dx1 + fw + 6, floorY + 32]], { c: 'mustard', w: 2.4, len: 12, gap: 6, seed: c.sd() });
    // picture on the wall: a small embroidered landscape in a satin frame
    const px = 470, py = 330, pw = 200, ph = 150;
    K.satin(g, G.rect(px - pw / 2 - 16, py - ph / 2 - 16, pw + 32, ph + 32), { c: 'rose', a: 0, seed: c.sd() });
    K.satin(g, G.rect(px - pw / 2, py - ph / 2, pw, ph), { c: 'white', a: 0, seed: c.sd() });
    K.satin(g, G.cr([[px - pw / 2, py + ph * 0.2], [px - 30, py - 4], [px + 40, py + 20], [px + pw / 2, py + 4]], false, 5).concat([[px + pw / 2, py + ph / 2], [px - pw / 2, py + ph / 2]]), { c: 'sage', a: 0.1, seed: c.sd() });
    K.knot(g, px + 52, py - 36, { c: 'yellow', r: 9, seed: c.sd() });
    K.back(g, [[px, py - ph / 2 - 16], [px, py - ph / 2 - 60]], { c: 'brown', w: 2, seed: c.sd() });
    K.knot(g, px, py - ph / 2 - 62, { c: 'brown', r: 4, seed: c.sd() });
    // a small table with a lamp, and a plant by the door
    const tb = SW.table(g, 470, floorY + 120, c.sub(1, { w: 220, h: 190, c: 'wood', cloth: 'stripes', clothCs: ['mustard', 'cream'] }));
    SW.lamp(g, 430, tb.topY + 6, c.sub(2, { kind: 'table', on: !!o.lampOn }));
    SW.letter(g, 530, tb.topY - 6, c.sub(3, { s: 0.9, rot: -0.12 }));
    SW.pottedPlant(g, 880, floorY + 20, c.sub(4, { s: 1.0, kind: 'flowers', pot: 'brick' }));
    SW.vine(g, [[dx1 + fw + 4, floorY - 10], [dx1 + fw + 30, 600], [dx1 + fw + 8, 440], [dx1 + fw + 34, 300], [dx1 + fw - 10, dTop - 30], [dx0 + 200, dTop - fw - 18]], c.sub(5, { flower: 'rose', every: 30 }));
    return {
      floorY,
      anchors: { door: { x: (dx0 + dx1) / 2, y: floorY + 10 }, doorway: { x0: dx0, x1: dx1, top: dTop }, stand: [{ x: 700, y: 900 }, { x: 1260, y: 880 }, { x: 1600, y: 920 }], tableTop: { x: 470, y: tb.topY }, picture: { x: px, y: py } },
    };
  };
  SW.roomFront = function (g, o) {
    o = o || {};
    const c = ctx(o, 'roomFront');
    SW.pottedPlant(g, 1760, 1060, c.sub(1, { s: 1.6, kind: 'fern', pot: 'mustard', stripes: ['mustard', 'red'] }));
    SW.grass(g, 0, 1076, 300, c.sub(2, { density: 0.4 }));
  };

  SW.PLACES = ['kitchen', 'garden', 'street', 'bedroom', 'busStop', 'room'];
  // every place also reports the figure height it was drawn for, and the SPEOPLE scale that gives it
  const figScale = () => FIG_H / ((root.SPEOPLE && root.SPEOPLE.ADULT_H) || 330);
  SW.PLACES.forEach(name => {
    const fn = SW[name];
    SW[name] = function (g, o) { const res = fn(g, o) || {}; res.anchors = res.anchors || {}; res.anchors.figH = FIG_H; res.anchors.figScale = figScale(); return res; };
  });
  SW.place = (name, g, o) => SW[name](g, o);
  SW.front = (name, g, o) => SW[name + 'Front'](g, o);
  SW.FIG_H = FIG_H;
  SW.held = held;
  SW.hash = hash;
  SW.rng = mulberry32;
  SW.engine = () => (root.STITCH && root.STITCH.satin ? 'STITCH' : 'stand-in');

  root.SWORLD = SW;
})(typeof window !== 'undefined' ? window : globalThis);
