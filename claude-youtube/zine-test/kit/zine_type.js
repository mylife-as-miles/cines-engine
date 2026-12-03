/* zine_type.js: ZTYPE, the lettering of a 1980s photocopied punk zine, for Canvas 2D.
 *
 *   ZTYPE.label(g, text, x, y, size, {invert, rot, t, seed, weight, wordSpace})
 *   ZTYPE.typewriter(g, text, x, y, size, {width, t, seed, font, lineHeight, errors, overtype})
 *   ZTYPE.hand(g, text, x, y, size, {t, seed, crossOuts, font, width, lineHeight})
 *   ZTYPE.ransom(g, text, x, y, size, {t, seed, rot, spot})
 *   ZTYPE.stamp(g, text, x, y, size, {t, seed, rot, color, box, font})
 *   ZTYPE.lettering(g, text, x, y, size, {t, seed, rot, invert, font, mixed, color})
 *
 * Common rules:
 * - (x, y) is the top-left of the element's unrotated box; size is the type size in px.
 *   Every call returns {x, y, w, h} of that box so layouts can chain.
 * - rot is in DEGREES, about the box centre. Labels, ransom words and stamps get a small
 *   seeded tilt when rot is undefined; pass rot: 0 for level.
 * - The boil is opts.t (seconds) stepped to 12 fps: step = floor(t * 12); each step re-rolls
 *   the photocopy noise and shifts paper a pixel or two. opts.cycle = n loops n drawings.
 * - Deterministic: no Math.random, no clock. seed defaults to a hash of the text.
 * - Text in ~tildes~ is struck out (typewriter: x-ed over; hand: crossed out in marker).
 * - Colours: ZTYPE.INK, ZTYPE.PAPER (settable), ZTYPE.TEAL, ZTYPE.ORANGE; opts.color / opts.paper.
 * - opts.copy: false (or ZTYPE.COPY = false) skips ZTYPE's own photocopy pass, for pages that
 *   photocopy the whole frame; stamps keep their broken ink. Default: on.
 * - Wait for ZTYPE.ready (a promise) before drawing: it loads fonts/ with the FontFace API.
 *   The fonts folder is found from this script's URL (kit/../fonts/), or window.ZTYPE_FONT_BASE.
 */
(function (root) {
  'use strict';

  const ZTYPE = { version: '1.0' };
  ZTYPE.INK = '#121212';
  ZTYPE.PAPER = '#f4f2ec';
  ZTYPE.TEAL = '#3f9c9a';
  ZTYPE.ORANGE = '#e8742c';
  ZTYPE.COPY = true;     /* false: skip ZTYPE's own photocopy pass (the page copies the frame); opts.copy overrides */

  /* ------------------------------------------------------------------ fonts */
  const SCRIPT = document.currentScript;
  const BASE = root.ZTYPE_FONT_BASE ||
    (SCRIPT && SCRIPT.src ? new URL('../fonts/', SCRIPT.src).href : '../fonts/');

  const FILES = {
    elite: ['ZT Special Elite', 'SpecialElite-Regular.ttf'],
    cutive: ['ZT Cutive Mono', 'CutiveMono-Regular.ttf'],
    courier: ['ZT Courier Prime', 'CourierPrime-Regular.ttf'],
    marker: ['ZT Permanent Marker', 'PermanentMarker-Regular.ttf'],
    pen: ['ZT Covered By Your Grace', 'CoveredByYourGrace.ttf'],
    scrawl: ['ZT Rock Salt', 'RockSalt-Regular.ttf'],
    abril: ['ZT Abril Fatface', 'AbrilFatface-Regular.ttf'],
    alfa: ['ZT Alfa Slab One', 'AlfaSlabOne-Regular.ttf'],
    anton: ['ZT Anton', 'Anton-Regular.ttf'],
    archivo: ['ZT Archivo Black', 'ArchivoBlack-Regular.ttf'],
    bebas: ['ZT Bebas Neue', 'BebasNeue-Regular.ttf'],
    bowlby: ['ZT Bowlby One SC', 'BowlbyOneSC-Regular.ttf'],
    coustard: ['ZT Coustard Black', 'Coustard-Black.ttf'],
    dmserif: ['ZT DM Serif Display', 'DMSerifDisplay-Regular.ttf'],
    oldstd: ['ZT Old Standard Bold', 'OldStandard-Bold.ttf'],
    rye: ['ZT Rye', 'Rye-Regular.ttf'],
    shrikhand: ['ZT Shrikhand', 'Shrikhand-Regular.ttf'],
    staat: ['ZT Staatliches', 'Staatliches-Regular.ttf'],
    stencil: ['ZT Stardos Stencil', 'StardosStencil-Bold.ttf'],
    rubik: ['ZT Rubik Mono One', 'RubikMonoOne-Regular.ttf'],
    ultra: ['ZT Ultra', 'Ultra-Regular.ttf'],
  };
  /* key -> CSS family string, for anyone who wants the raw fonts */
  ZTYPE.FONTS = {};
  for (const k in FILES) ZTYPE.FONTS[k] = '"' + FILES[k][0] + '"';
  ZTYPE.FONTS.inter = 'Inter';

  ZTYPE.ready = Promise.all(Object.keys(FILES).map((k) => {
    const [fam, file] = FILES[k];
    const ff = new FontFace(fam, 'url("' + BASE + file + '")');
    return ff.load().then((f) => { document.fonts.add(f); },
      (e) => { console.warn('ZTYPE: font failed', file, e && e.message); });
  }).concat([
    document.fonts.load('500 20px Inter'), document.fonts.load('900 20px Inter'),
  ].map((p) => p.catch(() => {})))).then(() => ZTYPE);

  /* ------------------------------------------------------------------ random */
  function mulberry32(a) {
    a |= 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hstr(s) {
    let h = 2166136261;
    s = String(s);
    for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
    return h >>> 0;
  }
  function h3(x, y, z) {
    let h = Math.imul(x | 0, 0x27d4eb2d) ^ Math.imul(y | 0, 0x165667b1) ^ Math.imul(z | 0, 0x9e3779b1);
    h = Math.imul(h ^ (h >>> 15), 0x85ebca6b);
    h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
    h ^= h >>> 16;
    return (h >>> 0) / 4294967296;
  }
  function mix(a, b, c) { return (Math.imul((a | 0) ^ 0x5bd1e995, 31) + Math.imul(b | 0, 0x27d4eb2d) + Math.imul((c | 0) + 7, 0x165667b1)) | 0; }
  function seedOf(o, text) { return (typeof o.seed === 'number') ? (o.seed | 0) : (hstr(text) | 0); }
  function stepOf(o) {
    const s = Math.floor((o.t || 0) * 12 + 1e-6);
    return o.cycle ? ((s % o.cycle) + o.cycle) % o.cycle : s;
  }
  const rr = (R, a, b) => a + (b - a) * R();
  const sg = (R) => (R() - 0.5) * 2;
  const DEG = Math.PI / 180, TAU = Math.PI * 2;

  /* ------------------------------------------------------------------ canvases */
  const POOL = {};
  function scratch(name, w, h, read) {
    let c = POOL[name];
    if (!c) {
      c = POOL[name] = document.createElement('canvas');
      c._x = c.getContext('2d', read ? { willReadFrequently: true } : undefined);
    }
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } else { c._x.setTransform(1, 0, 0, 1, 0, 0); c._x.clearRect(0, 0, w, h); }
    return c;
  }
  const MEAS = document.createElement('canvas').getContext('2d');
  function measure(font, s) { MEAS.font = font; return MEAS.measureText(s); }
  function kOf(g) {
    const m = g.getTransform ? g.getTransform() : { a: 1, b: 0 };
    return Math.max(0.25, Math.min(3, Math.hypot(m.a, m.b)));
  }
  /* an offscreen layer W x H (user units) plus margin M, at device scale k */
  function layer(name, W, H, M, k) {
    const ks = Math.min(k, 7000 / (W + 2 * M), 5000 / (H + 2 * M));
    const c = scratch(name, Math.max(1, Math.ceil((W + 2 * M) * ks)), Math.max(1, Math.ceil((H + 2 * M) * ks)), false);
    const x = c._x;
    x.setTransform(ks, 0, 0, ks, M * ks, M * ks);
    x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
    x.fillStyle = '#000'; x.strokeStyle = '#000';
    c._k = ks; c._M = M; c._W = W + 2 * M; c._H = H + 2 * M;
    return x;
  }
  function rgbOf(col) {
    const m = /^#?([0-9a-f]{6})$/i.exec(col || '');
    if (m) { const n = parseInt(m[1], 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
    MEAS.fillStyle = col; const s = MEAS.fillStyle;
    if (s[0] === '#') return rgbOf(s);
    const p = s.match(/[\d.]+/g) || [0, 0, 0];
    return [+p[0], +p[1], +p[2]];
  }

  /* value noise field (smoothstep bilinear), w*h, cell in px */
  function vnoise(w, h, cell, seed) {
    cell = Math.max(0.75, cell);
    const gw = Math.ceil(w / cell) + 2, gh = Math.ceil(h / cell) + 2;
    const G = new Float32Array(gw * gh);
    for (let j = 0, n = 0; j < gh; j++) for (let i = 0; i < gw; i++, n++) G[n] = h3(i, j, seed);
    const ix = new Int32Array(w), fx = new Float32Array(w);
    for (let x = 0; x < w; x++) { const u = x / cell, i = u | 0, f = u - i; ix[x] = i; fx[x] = f * f * (3 - 2 * f); }
    const out = new Float32Array(w * h);
    for (let y = 0, o = 0; y < h; y++) {
      const v = y / cell, j = v | 0; let fy = v - j; fy = fy * fy * (3 - 2 * fy);
      const r0 = j * gw, r1 = r0 + gw;
      for (let x = 0; x < w; x++, o++) {
        const i = ix[x], f = fx[x];
        const a = G[r0 + i] + (G[r0 + i + 1] - G[r0 + i]) * f;
        const b = G[r1 + i] + (G[r1 + i + 1] - G[r1 + i]) * f;
        out[o] = a + (b - a) * fy;
      }
    }
    return out;
  }

  /* The photocopy pass. The layer's alpha is blurred (ink spread), pushed around by
   * multi-scale noise and grain, then thresholded with a narrow soft band: crushed,
   * broken, toner-edged ink. Writes back into the layer, coloured P.color. */
  let COPY_ON = true;   /* set per call from opts.copy / ZTYPE.COPY */
  function copyOpt(o) { COPY_ON = o.copy != null ? o.copy !== false : ZTYPE.COPY !== false; }
  function copyPass(c, P) {
    const w = c.width, h = c.height, k = c._k;
    if (!COPY_ON && !P.always) {          /* no copy pass: just ink the layer flat */
      const cx = c._x;
      cx.setTransform(1, 0, 0, 1, 0, 0);
      cx.globalCompositeOperation = 'source-in'; cx.globalAlpha = P.alpha == null ? 1 : P.alpha;
      cx.fillStyle = P.color || ZTYPE.INK; cx.fillRect(0, 0, w, h);
      cx.globalCompositeOperation = 'source-over'; cx.globalAlpha = 1;
      return c;
    }
    const b = scratch('ztBlur', w, h, true), bx = b._x;
    bx.filter = P.blur > 0 ? 'blur(' + (P.blur * k).toFixed(2) + 'px)' : 'none';
    bx.drawImage(c, 0, 0);
    bx.filter = 'none';
    const id = bx.getImageData(0, 0, w, h), d = id.data;
    const s = P.seed | 0;
    const N1 = vnoise(w, h, (P.cell1 || 3) * k, s + 11);
    const N2 = vnoise(w, h, (P.cell2 || 1.2) * k, s + 23);
    const NP = P.patch ? vnoise(w, h, P.patch * k, s + 37) : null;
    const rough = P.rough == null ? 0.3 : P.rough, grain = P.grain == null ? 0.2 : P.grain;
    const th = P.th == null ? 0.5 : P.th, soft = P.soft || 0.09;
    const holes = P.holes || 0, patchTh = P.patchTh || 0.3, patchAmt = P.patchAmt || 1.5;
    const gx = P.grad ? P.grad[0] : 0, gy = P.grad ? P.grad[1] : 0;
    const [r, gg, bb] = rgbOf(P.color || ZTYPE.INK);
    const A = P.alpha == null ? 255 : 255 * P.alpha;
    for (let y = 0, i = 0; y < h; y++) {
      const yy = gy * (y / h - 0.5);
      for (let x = 0; x < w; x++, i++) {
        const p = i << 2;
        const a = d[p + 3] / 255;
        if (a < 0.004) { d[p + 3] = 0; continue; }
        let v = a + rough * (0.6 * N1[i] + 0.4 * N2[i] - 0.5) + grain * (h3(x, y, s) - 0.5) + gx * (x / w - 0.5) + yy;
        if (NP && NP[i] < patchTh) v -= (patchTh - NP[i]) * patchAmt;
        let o = (v - th) / soft + 0.5;
        if (holes && a > 0.8 && N2[i] < holes) o = 0;
        o = o < 0 ? 0 : o > 1 ? 1 : o;
        d[p] = r; d[p + 1] = gg; d[p + 2] = bb; d[p + 3] = o * A;
      }
    }
    const cx = c._x;
    cx.setTransform(1, 0, 0, 1, 0, 0);
    cx.clearRect(0, 0, w, h);
    cx.putImageData(id, 0, 0);
    return c;
  }
  /* draw a finished layer into g: element box (bx, by, bw, bh), rotation about its centre */
  function place(g, c, bx, by, bw, bh, rotRad) {
    g.save();
    g.translate(bx + bw / 2, by + bh / 2);
    if (rotRad) g.rotate(rotRad);
    g.drawImage(c, -bw / 2 - c._M, -bh / 2 - c._M, c._W, c._H);
    g.restore();
  }

  /* ------------------------------------------------------------------ shapes */
  /* a scissor-cut edge from A towards B (B excluded): a slight bow, a wander, the odd jog */
  function cutEdge(A, B, R, amp, seg, out) {
    const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy) || 1;
    const nx = -dy / L, ny = dx / L;
    const n = Math.max(1, Math.round(L / seg));
    const bow = sg(R) * amp * 1.4;
    let off = 0;
    for (let i = 0; i < n; i++) {
      const u = i / n;
      off = off * 0.75 + sg(R) * amp * 0.45;
      if (R() < 0.06) off += sg(R) * amp * 1.8;
      const o = i === 0 ? 0 : off + Math.sin(Math.PI * u) * bow;
      out.push([A[0] + dx * u + nx * o, A[1] + dy * u + ny * o]);
    }
  }
  /* a cut quad (corners jittered, ends slanted, maybe a nicked corner) around [0,w]x[0,h] */
  function cutQuad(w, h, R, o) {
    o = o || {};
    const sl = sg(R) * (o.slant == null ? 0.1 : o.slant) * h, sr = sg(R) * (o.slant == null ? 0.1 : o.slant) * h;
    const j = o.jit == null ? 1.2 : o.jit;
    const tilt = sg(R) * h * (o.tilt == null ? 0.03 : o.tilt), tilt2 = sg(R) * h * (o.tilt == null ? 0.03 : o.tilt);
    let C = [
      [sl / 2 + sg(R) * j, sg(R) * j],
      [w + sr / 2 + sg(R) * j, tilt + sg(R) * j],
      [w - sr / 2 + sg(R) * j, h + tilt2 + sg(R) * j],
      [-sl / 2 + sg(R) * j, h + sg(R) * j],
    ];
    const amp = o.amp == null ? 0.7 : o.amp, seg = o.seg || 10;
    const pts = [];
    const nick = R() < (o.nick == null ? 0.35 : o.nick) ? (R() * 4) | 0 : -1;
    for (let i = 0; i < 4; i++) {
      const A = C[i], B = C[(i + 1) % 4];
      if (i === nick) {
        const P = C[(i + 3) % 4], d = Math.min(w, h) * rr(R, 0.06, 0.16);
        const ua = d / (Math.hypot(P[0] - A[0], P[1] - A[1]) || 1), ub = d / (Math.hypot(B[0] - A[0], B[1] - A[1]) || 1);
        const a1 = [A[0] + (P[0] - A[0]) * ua, A[1] + (P[1] - A[1]) * ua];
        const a2 = [A[0] + (B[0] - A[0]) * ub, A[1] + (B[1] - A[1]) * ub];
        pts.push(a1);
        cutEdge(a2, B, R, amp, seg, pts);
      } else cutEdge(A, B, R, amp, seg, pts);
    }
    return pts;
  }
  function polyPath(x, pts, dx, dy) {
    dx = dx || 0; dy = dy || 0;
    x.beginPath();
    x.moveTo(pts[0][0] + dx, pts[0][1] + dy);
    for (let i = 1; i < pts.length; i++) x.lineTo(pts[i][0] + dx, pts[i][1] + dy);
    x.closePath();
  }
  /* copier shadow: a thin broken dark line along some edges of a cut paper */
  function edgeShadow(x, pts, R, lw, prob, f0, f1) {
    if (R() > prob * 2.5) return;
    x.save();
    x.lineWidth = lw; x.lineCap = 'round';
    const n = pts.length;
    const runs = R() < 0.4 ? 2 : 1;
    x.beginPath();
    for (let r = 0; r < runs; r++) {
      const start = (R() * n) | 0, len = Math.max(2, Math.round(n * rr(R, f0 || 0.06, f1 || 0.22)));
      for (let i = 0; i < len; i++) {
        const a = pts[(start + i) % n], b = pts[(start + i + 1) % n];
        if (R() < 0.15) continue;
        x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]);
      }
    }
    x.stroke();
    x.restore();
  }
  /* toner specks around a polygon's edge and over an area */
  function specks(x, pts, R, n, spread, rmax) {
    for (let i = 0; i < n; i++) {
      const p = pts[(R() * pts.length) | 0];
      const a = R() * TAU, d = Math.pow(R(), 1.6) * spread;
      const r = 0.35 + Math.pow(R(), 3) * rmax;
      x.beginPath(); x.arc(p[0] + Math.cos(a) * d, p[1] + Math.sin(a) * d, r, 0, TAU); x.fill();
    }
  }
  function areaSpecks(x, w, h, R, n, rmax) {
    for (let i = 0; i < n; i++) {
      const r = 0.3 + Math.pow(R(), 4) * rmax;
      x.beginPath(); x.arc(R() * w, R() * h, r, 0, TAU); x.fill();
    }
  }
  /* big halftone dots on a 45 degree grid over [0,w]x[0,h]; dens(u,v) in 0..1 */
  function halftone(x, w, h, cell, ang, dens) {
    const ca = Math.cos(ang), sa = Math.sin(ang), R = Math.hypot(w, h);
    x.beginPath();
    for (let v = -R; v < R; v += cell) {
      for (let u = -R; u < R; u += cell) {
        const px = w / 2 + u * ca - v * sa, py = h / 2 + u * sa + v * ca;
        if (px < -cell || py < -cell || px > w + cell || py > h + cell) continue;
        const dd = dens(px / w, py / h);
        if (dd <= 0.02) continue;
        const r = cell * 0.5 * Math.sqrt(Math.min(1, dd)) * 1.18;
        x.moveTo(px + r, py); x.arc(px, py, r, 0, TAU);
      }
    }
    x.fill();
  }

  /* ------------------------------------------------------------------ text helpers */
  /* split into tokens; ~struck words~ keep their spaces; '\n' is a hard break */
  function tokens(text) {
    const out = [];
    String(text).split('\n').forEach((para, pi) => {
      if (pi > 0) out.push({ br: true });
      const re = /~([^~]+)~|(\S+)/g;
      let m;
      while ((m = re.exec(para))) out.push(m[1] != null ? { s: m[1], struck: true } : { s: m[2] });
    });
    return out;
  }
  const KEYS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'];
  function neighbourKey(ch, R) {
    const lo = ch.toLowerCase();
    for (let r = 0; r < 3; r++) {
      const i = KEYS[r].indexOf(lo);
      if (i >= 0) {
        const cand = [KEYS[r][i - 1], KEYS[r][i + 1], (KEYS[r - 1] || '')[i], (KEYS[r + 1] || '')[i]].filter(Boolean);
        const c = cand[(R() * cand.length) | 0] || lo;
        return ch === lo ? c : c.toUpperCase();
      }
    }
    return ch;
  }
  function typo(word, R) {
    const w = word.split('');
    const letters = w.map((c, i) => (/[a-z]/i.test(c) ? i : -1)).filter((i) => i >= 0);
    if (letters.length < 3) return null;
    const i = letters[1 + ((R() * (letters.length - 2)) | 0)];
    const kind = R();
    if (kind < 0.4) w[i] = neighbourKey(w[i], R);                       /* fat finger */
    else if (kind < 0.7 && i + 1 < w.length) { const t = w[i]; w[i] = w[i + 1]; w[i + 1] = t; } /* swap */
    else if (kind < 0.85) w.splice(i, 1);                                 /* dropped */
    else w.splice(i, 0, w[i]);                                            /* doubled */
    const s = w.join('');
    return s === word ? null : s;
  }

  /* ================================================================== label */
  ZTYPE.label = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text);
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x1abe1), B = mulberry32(mix(seed, step, 1));
    const inv = !!o.invert;
    const font = (o.weight || 500) + ' ' + size + 'px ' + (o.font || 'Inter');
    const words = text.split(/\s+/).filter(Boolean);
    const sp = measure(font, ' ').width * (o.wordSpace == null ? 2.0 : o.wordSpace);
    /* letters rubbed down one by one (dry transfer): kerned positions plus a hand's error */
    const lj = o.jitter == null ? 1 : o.jitter;
    const glyphs = [];
    let cx = 0;
    words.forEach((wd, wi) => {
      if (wi) cx += sp * rr(R, 0.85, 1.15);
      const chars = [...wd];
      let pre = 0;
      chars.forEach((ch, i) => {
        const at = measure(font, chars.slice(0, i).join('')).width;
        glyphs.push({ ch, x: cx + at + sg(R) * size * 0.018 * lj + pre, dy: sg(R) * size * 0.035 * lj, rot: sg(R) * 1.8 * DEG * lj });
        pre += sg(R) * size * 0.012 * lj;
      });
      cx += measure(font, wd).width + pre;
    });
    const tw = cx;
    const padL = size * rr(R, 0.24, 0.46), padR = size * rr(R, 0.26, 0.6);
    const h = size * (o.height || 1.34), w = tw + padL + padR;
    const base = h / 2 + size * rr(R, 0.25, 0.31);
    const poly = cutQuad(w, h, R, { slant: 0.22, tilt: 0.05, jit: Math.max(1, size * 0.02), amp: Math.min(2.4, Math.max(0.6, size * 0.035)), seg: Math.max(5, size * 0.2) });
    const rot = (o.rot == null ? sg(R) * 1.1 : o.rot) * DEG + sg(B) * 0.18 * DEG;
    const bx = x + sg(B) * 1.2, by = y + sg(B) * 1.2;
    const M = Math.ceil(size * 0.25 + 8);
    const paper = o.paper || ZTYPE.PAPER, ink = o.color || ZTYPE.INK;

    /* the cut strip */
    const px = layer('ztA', w, h, M, k);
    polyPath(px, poly); px.fill();
    copyPass(px.canvas, { seed: mix(seed, step, 2), color: inv ? ink : paper, blur: 0.9, rough: 0.36, cell1: 2.5, cell2: 1.1, grain: 0.28, holes: inv ? 0.06 : 0 });
    place(g, px.canvas, bx, by, w, h, rot);

    /* the print on it */
    const tx = layer('ztA', w, h, M, k);
    tx.font = font; tx.textBaseline = 'alphabetic';
    glyphs.forEach((q) => {
      tx.save();
      tx.translate(padL + q.x + sg(B) * 0.2, base + q.dy + sg(B) * 0.2);
      tx.rotate(q.rot);
      tx.globalAlpha = rr(B, 0.85, 1);
      tx.fillText(q.ch, 0, 0);
      tx.restore();
    });
    tx.globalAlpha = 1;
    if (!inv && o.shadow !== false) edgeShadow(tx, poly, R, Math.max(0.7, size * 0.016), 0.22);
    specks(tx, poly, B, Math.round(w / 16), size * 0.14, Math.max(0.6, size * 0.025));
    areaSpecks(tx, w, h, B, Math.round(w * h / 2400), Math.max(0.5, size * 0.02));
    copyPass(tx.canvas, { seed: mix(seed, step, 3), color: inv ? paper : ink, blur: Math.min(1.4, 0.6 + size * 0.008), rough: 0.36, cell1: Math.max(1.6, size * 0.05), cell2: 1, grain: 0.3, th: 0.46 });
    place(g, tx.canvas, bx, by, w, h, rot);
    return { x: x, y: y, w: w, h: h };
  };

  /* ================================================================== typewriter */
  const TYPE_FONTS = { elite: 'elite', cutive: 'cutive', courier: 'courier' };
  ZTYPE.typewriter = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text);
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x7e7e), B = mulberry32(mix(seed, step, 5));
    const machine = o.machine == null ? 1979 : o.machine;           /* per-machine slug misalignment */
    const fam = o.font === 'mono' ? 'JetBrains Mono' : ZTYPE.FONTS[TYPE_FONTS[o.font] || 'elite'];
    const font = size + 'px ' + fam;
    const adv = measure(font, 'M').width;
    const lh = size * (o.lineHeight || 1.45);
    const cols = o.width ? Math.max(4, Math.floor(o.width / adv)) : 1e9;
    const pErr = o.errors == null ? 0.035 : o.errors, pOver = o.overtype == null ? 0.05 : o.overtype;

    /* build the typed stream: typos x-ed out and retyped, ~marked~ words x-ed out */
    const toks = [];
    tokens(text).forEach((tk) => {
      if (tk.br) { toks.push(tk); return; }
      if (tk.struck) { toks.push({ s: tk.s, x: R() < 0.75 ? 'x' : '-' }); return; }
      if (/[a-z]{4,}/i.test(tk.s) && R() < pErr) {
        const t2 = typo(tk.s, R);
        if (t2) toks.push({ s: t2, x: R() < 0.8 ? 'x' : '-' });
      }
      const t = { s: tk.s };
      if (R() < pOver && tk.s.length > 2) t.over = 1 + ((R() * (tk.s.length - 1)) | 0);
      else if (R() < pOver * 0.6 && tk.s.length > 2) t.ghost = [sg(R) * 0.07 * size, sg(R) * 0.05 * size]; /* carriage slipped: retyped a hair off */
      toks.push(t);
    });
    /* lay out on the character grid */
    const glyphs = [];
    let col = 0, row = 0, maxc = 0;
    toks.forEach((tk) => {
      if (tk.br) { row++; col = 0; return; }
      const L = tk.s.length;
      if (col > 0 && col + L > cols) { row++; col = 0; }
      for (let i = 0; i < L; i++) {
        glyphs.push({ ch: tk.s[i], c: col + i, r: row });
        if (tk.x) glyphs.push({ ch: tk.x, c: col + i, r: row, strike: 1 });
        if (tk.over === i) glyphs.push({ ch: neighbourKey(tk.s[i], R), c: col + i, r: row, over: 1 });
        if (tk.ghost) glyphs.push({ ch: tk.s[i], c: col + i, r: row, gx: tk.ghost[0], gy: tk.ghost[1] });
      }
      col += L + 1;
      maxc = Math.max(maxc, col - 1);
    });
    const rows = row + 1;
    const w = Math.max(1, maxc) * adv, h = rows * lh;
    const M = Math.ceil(size * 0.6 + 6);

    /* per line: a slope and a slow wander of the baseline (paper not quite square in the platen) */
    const lines = [];
    for (let i = 0; i < rows; i++) lines.push({ slope: sg(R) * 0.0035, ph: R() * TAU, amp: size * rr(R, 0.01, 0.03), dx: sg(R) * adv * 0.08, fade: rr(R, 0.85, 1) });
    const x0 = layer('ztA', w, h, M, k);
    x0.font = font; x0.textBaseline = 'alphabetic';
    const base = size * 0.95;
    for (const gl of glyphs) {
      const cc = gl.ch.charCodeAt(0);
      const ln = lines[gl.r];
      const sdx = (h3(cc, 1, machine) - 0.5) * 0.05 * size;
      const sdy = (h3(cc, 2, machine) - 0.5) * 0.08 * size;
      const srt = (h3(cc, 3, machine) - 0.5) * 0.035;
      const gx = gl.c * adv + ln.dx;
      const wob = Math.sin(gl.c * 0.13 + ln.ph) * ln.amp + gx * ln.slope;
      const px = gx + sdx + sg(R) * size * 0.012 + sg(B) * 0.35 + (gl.gx || 0);
      const py = gl.r * lh + base + sdy + wob + sg(R) * size * 0.012 + sg(B) * 0.35 + (gl.gy || 0);
      /* ink: per strike, per ribbon stretch, per key (worn slugs fill in) */
      const ribbon = 0.82 + 0.18 * h3((gl.c / 9) | 0, gl.r, seed);
      let inkAmt = (0.48 + 0.52 * Math.pow(R(), 0.5)) * ribbon * ln.fade + sg(B) * 0.05;
      if (gl.strike) inkAmt = Math.min(0.9, inkAmt);
      x0.save();
      x0.translate(px, py); x0.rotate(srt);
      x0.globalAlpha = Math.max(0.35, Math.min(1, inkAmt));
      x0.fillText(gl.ch, 0, 0);
      if (inkAmt > 0.93 || gl.over) { x0.lineWidth = size * 0.03; x0.strokeText(gl.ch, 0, 0); }
      x0.restore();
    }
    x0.globalAlpha = 1;
    areaSpecks(x0, w, h, B, Math.round(w * h / 9000), Math.max(0.5, size * 0.04));
    const fine = Math.max(0.35, Math.min(1, (size * x0.canvas._k - 8) / 14));   /* small type: break it up less */
    copyPass(x0.canvas, { seed: mix(seed, step, 6), color: o.color || ZTYPE.INK, blur: 0.55, rough: 0.5 * fine, cell1: Math.max(1.2, size * 0.06), cell2: 0.9, grain: 0.42 * fine, th: 0.42 - 0.08 * (1 - fine), soft: 0.1 });
    place(g, x0.canvas, x, y, w, h, (o.rot || 0) * DEG);
    return { x: x, y: y, w: w, h: h, lines: rows };
  };

  /* ================================================================== hand */
  const HAND_FONTS = { marker: 'marker', pen: 'pen', scrawl: 'scrawl' };
  function markerStroke(x, pts, lw, R) {
    /* a felt-tip line: a few overlapping passes that wobble slightly */
    x.lineCap = 'round'; x.lineJoin = 'round';
    for (let p = 0; p < 2; p++) {
      x.lineWidth = lw * (p ? 0.7 : 1);
      x.beginPath();
      pts.forEach((q, i) => {
        const jx = sg(R) * lw * 0.12, jy = sg(R) * lw * 0.12;
        if (i === 0) x.moveTo(q[0] + jx, q[1] + jy); else x.lineTo(q[0] + jx, q[1] + jy);
      });
      x.stroke();
    }
  }
  function crossOut(x, x0, x1, yb, size, slope, R, B, lw) {
    const kind = R();
    const top = yb - size * 0.75, bot = yb - size * 0.05, mid = yb - size * 0.38;
    const ov = size * 0.15;
    const Y = (xx, yy) => [xx, yy + (xx - x0) * slope];
    const J = () => sg(B) * size * 0.02;
    if (kind < 0.4) {               /* one or two hard lines through it */
      const n = R() < 0.5 ? 1 : 2;
      for (let i = 0; i < n; i++) {
        const ya = mid + sg(R) * size * 0.14, yb2 = mid + sg(R) * size * 0.14;
        const pts = [];
        for (let s = 0; s <= 6; s++) { const u = s / 6; pts.push(Y(x0 - ov + (x1 - x0 + 2 * ov) * u + J(), ya + (yb2 - ya) * u + Math.sin(u * 7 + i) * size * 0.02 + J())); }
        markerStroke(x, pts, lw, B);
      }
    } else if (kind < 0.8) {        /* a zigzag scribble */
      const n = Math.max(4, Math.round((x1 - x0) / (size * 0.22)));
      const pts = [];
      for (let s = 0; s <= n; s++) {
        const u = s / n;
        pts.push(Y(x0 - ov * 0.5 + (x1 - x0 + ov) * u + sg(R) * size * 0.05 + J(), (s % 2 ? top : bot) + sg(R) * size * 0.08 + J()));
      }
      markerStroke(x, pts, lw * 0.8, B);
    } else {                        /* a loop scribble, scrubbed back and forth */
      const n = Math.max(8, Math.round((x1 - x0) / (size * 0.12)));
      const pts = [];
      for (let s = 0; s <= n; s++) {
        const u = s / n, a = u * n * 1.9;
        pts.push(Y(x0 + (x1 - x0) * u + Math.cos(a) * size * 0.14 + J(), mid + Math.sin(a) * size * 0.3 + sg(R) * size * 0.04 + J()));
      }
      markerStroke(x, pts, lw * 0.6, B);
    }
  }
  ZTYPE.hand = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text);
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x4a4d), B = mulberry32(mix(seed, step, 7));
    const key = HAND_FONTS[o.font] || 'marker';
    const fam = ZTYPE.FONTS[key];
    const T = o.keepCase ? text : text.toUpperCase();
    const font = size + 'px ' + fam;
    const lh = size * (o.lineHeight || (key === 'pen' ? 1.2 : 1.22));
    const maxW = o.width || 1e9;
    const lwMark = size * (key === 'pen' ? 0.055 : key === 'scrawl' ? 0.06 : 0.095);
    /* which words get crossed out */
    const co = o.crossOuts;
    const coList = Array.isArray(co) ? co.map((s) => String(s).toUpperCase()) : null;
    let coCount = typeof co === 'number' && co >= 1 ? co | 0 : 0;
    const coProb = co === true ? 0.16 : (typeof co === 'number' && co < 1 ? co : 0);
    const toks = tokens(T);
    const words = toks.filter((t) => !t.br);
    let forced = new Set();
    if (coCount) {
      const idx = words.map((_, i) => i).sort((a, b) => h3(a, 9, seed) - h3(b, 9, seed));
      forced = new Set(idx.slice(0, coCount));
    }
    let wi = 0;
    toks.forEach((t) => {
      if (t.br) return;
      const i = wi++;
      if (t.struck || forced.has(i) || (coList && coList.includes(t.s.replace(/[^\w'-]/g, ''))) || (coProb && R() < coProb && words.length > 1)) t.cross = true;
    });
    /* letters: a fixed hand (seeded) plus the boil (re-drawn each step) */
    const sp = measure(font, ' ').width * 1.1;
    const lay = [];
    let cx = 0, row = 0, maxx = 0;
    const lineInfo = [{ slope: sg(R) * 0.025, dx: 0 }];
    toks.forEach((t) => {
      if (t.br) { row++; cx = 0; lineInfo[row] = { slope: sg(R) * 0.025, dx: sg(R) * size * 0.15 }; return; }
      const letters = [];
      let wx = 0;
      for (const ch of t.s) {
        const sc = rr(R, 0.9, 1.1);
        const a = measure(font, ch).width * sc + size * rr(R, -0.02, 0.05);
        letters.push({ ch, x: wx, sc, rot: sg(R) * 0.07, dy: sg(R) * size * 0.05 });
        wx += a;
      }
      if (cx > 0 && cx + wx > maxW) { row++; cx = 0; lineInfo[row] = { slope: sg(R) * 0.025, dx: sg(R) * size * 0.15 }; }
      lay.push({ t, letters, x: cx, w: wx, row });
      cx += wx + sp * rr(R, 0.8, 1.3);
      maxx = Math.max(maxx, cx);
    });
    const rows = row + 1;
    const w = Math.max(size, maxx), h = rows * lh + size * 0.2;
    const M = Math.ceil(size * 0.7 + 8);
    const hx = layer('ztA', w, h, M, k);
    hx.font = font; hx.textBaseline = 'alphabetic';
    for (const wd of lay) {
      const li = lineInfo[wd.row];
      const yb = wd.row * lh + size * 0.98;
      for (const L of wd.letters) {
        const lx = wd.x + L.x + li.dx;
        hx.save();
        hx.translate(lx + sg(B) * size * 0.028, yb + L.dy + lx * li.slope + sg(B) * size * 0.028);
        hx.rotate(L.rot + sg(B) * 0.04);
        const s = L.sc * (1 + sg(B) * 0.025);
        hx.scale(s, s);
        hx.fillText(L.ch, 0, 0);
        hx.restore();
      }
      if (wd.t.cross) {
        const x0 = wd.x + li.dx, x1 = wd.x + wd.w + li.dx;
        hx.save();
        hx.translate(0, x0 * li.slope);
        crossOut(hx, x0, x1, yb, size, li.slope, mulberry32(mix(seed, wd.x | 0, wd.row)), B, lwMark);
        hx.restore();
      }
    }
    areaSpecks(hx, w, h, B, Math.round(w * h / 12000), Math.max(0.6, size * 0.03));
    copyPass(hx.canvas, { seed: mix(seed, step, 8), color: o.color || ZTYPE.INK, blur: 0.65, rough: 0.32, cell1: Math.max(1.5, size * 0.04), cell2: 1, grain: 0.25, th: 0.48 });
    place(g, hx.canvas, x, y, w, h, (o.rot || 0) * DEG);
    return { x: x, y: y, w: w, h: h, lines: rows };
  };

  /* ================================================================== ransom */
  /* "magazines": font key or system family, weight, italic, case rule (u = caps only), size scale */
  const MAGS = [
    { k: 'abril' }, { k: 'alfa', s: 0.92 }, { k: 'anton', s: 1.05 }, { k: 'archivo', s: 0.92 },
    { k: 'bebas', u: 1, s: 1.08 }, { k: 'bowlby', s: 0.9 }, { k: 'coustard', s: 0.92 }, { k: 'dmserif' },
    { k: 'oldstd' }, { k: 'rye', s: 0.9 }, { k: 'shrikhand', s: 0.95 }, { k: 'staat', u: 1, s: 1.05 },
    { k: 'stencil' }, { k: 'rubik', u: 1, s: 0.82 }, { k: 'ultra', s: 0.9 }, { k: 'elite' }, { k: 'courier' },
    { f: 'Inter', w: 900, s: 0.95 }, { f: 'Inter', w: 300 }, { f: 'Inter', w: 700, i: 1 },
    { f: 'DejaVu Serif', w: 700 }, { f: 'FreeSerif', w: 700, i: 1 }, { f: 'Caladea', w: 700 },
    { f: 'Carlito', w: 700 }, { f: 'JetBrains Mono', w: 800, s: 0.95 }, { f: 'FreeSans', w: 700 },
  ];
  const CAPH = {};
  function magFont(m, px) {
    return (m.i ? 'italic ' : '') + (m.w || 400) + ' ' + px.toFixed(2) + 'px ' + (m.k ? ZTYPE.FONTS[m.k] : '"' + m.f + '"');
  }
  function capH(m) {
    const id = (m.k || m.f) + (m.w || '') + (m.i || '');
    if (CAPH[id] == null) {
      const v = measure(magFont(m, 100), 'H').actualBoundingBoxAscent;
      if (document.fonts.check(magFont(m, 100))) CAPH[id] = v || 70; else return v || 70;
    }
    return CAPH[id];
  }
  ZTYPE.ransom = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text);
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x2a2a), B = mulberry32(mix(seed, step, 9));
    /* deal the magazines so neighbours differ */
    const deck = MAGS.map((m, i) => i).sort((a, b) => h3(a, 3, seed) - h3(b, 3, seed));
    let di = 0;
    const chips = [];
    let top = 1e9, bot = -1e9, maxW = 0;
    const baseY = size * 0.95;
    const lineH = size * (o.lineHeight || 1.3);
    const wrapW = o.width || 1e9;
    let cx = 0, line = 0;
    String(text).split(/(\s+)/).forEach((wd) => {
      if (!wd) return;
      if (/^\s+$/.test(wd)) {
        if (/\n/.test(wd)) { line++; cx = 0; } else if (cx > 0) cx += size * rr(R, 0.28, 0.42);
        return;
      }
      const wc = [];
      let wx = 0;
      for (const ch0 of wd) {
        const m = MAGS[deck[di++ % deck.length]];
        let ch = ch0;
        if (m.u || R() < 0.55) ch = ch.toUpperCase(); else if (R() < 0.7) ch = ch.toLowerCase();
        const sc = rr(R, 0.78, 1.18) * (m.s || 1);
        const px = 100 * (size * 0.68 * sc) / capH(m);
        const font = magFont(m, px);
        const mt = measure(font, ch);
        const gl = -mt.actualBoundingBoxLeft, gr = mt.actualBoundingBoxRight;
        const ga = mt.actualBoundingBoxAscent, gd = mt.actualBoundingBoxDescent;
        const kindR = R();
        const kind = kindR < 0.3 ? 'inv' : kindR < 0.41 ? 'dots' : kindR < 0.47 ? 'dotsW' : 'plain';
        const pl = size * rr(R, 0.05, 0.17), pr = size * rr(R, 0.05, 0.17), pt = size * rr(R, 0.05, 0.16), pb = size * rr(R, 0.05, 0.16);
        const cw = gr - gl + pl + pr, chh = ga + gd + pt + pb;
        const dy = sg(R) * size * 0.08;
        const chip = {
          ch, font, kind, cw, chh,
          gx: pl - gl, gy: pt + ga,                         /* glyph origin inside chip */
          x: wx, y: baseY - ga - pt + dy,
          rot: sg(R) * 7 * DEG, poly: null, R2: mulberry32(mix(seed, chips.length + wc.length, 77)),
          spot: o.spot && kind === 'plain' && R() < 0.35 ? (R() < 0.5 ? ZTYPE.TEAL : ZTYPE.ORANGE) : null,
          tone: (() => { const q = R(); return q < 0.55 ? 0 : q < 0.8 ? 1 : q < 0.92 ? 2 : 3; })(),
        };
        chip.poly = cutQuad(cw, chh, chip.R2, { slant: 0.12, tilt: 0.06, jit: Math.max(0.8, size * 0.012), amp: Math.max(0.4, size * 0.01), seg: Math.max(5, size * 0.12), nick: 0.3 });
        wc.push(chip);
        wx += cw + size * rr(R, -0.06, 0.05);
      }
      if (cx > 0 && cx + wx > wrapW) { line++; cx = 0; }
      wc.forEach((c) => {
        c.x += cx; c.y += line * lineH;
        chips.push(c);
        top = Math.min(top, c.y); bot = Math.max(bot, c.y + c.chh);
      });
      cx += wx;
      maxW = Math.max(maxW, cx);
    });
    cx = maxW;
    const W = Math.max(1, cx), H = Math.max(1, bot - Math.min(0, top));
    const oy = Math.min(0, top);
    const grot = (o.rot == null ? sg(R) * 1.5 : o.rot) * DEG;
    const gcx = x + W / 2, gcy = y + H / 2;
    const paper = o.paper || ZTYPE.PAPER, ink = o.color || ZTYPE.INK;
    g.save();
    g.translate(gcx, gcy); g.rotate(grot); g.translate(-gcx, -gcy);
    chips.forEach((c, i) => {
      const Bc = mulberry32(mix(seed, step, 100 + i));
      const M = Math.ceil(size * 0.15 + 6);
      const bx = x + c.x + sg(Bc) * 1.1, by = y + c.y - oy + sg(Bc) * 1.1;
      const rot = c.rot + sg(Bc) * 0.35 * DEG;
      const chipCol = c.kind === 'inv' ? ink : c.spot || [paper, '#e4e1d8', '#d3d0c7', '#c4c1b8'][c.tone];
      /* chip */
      const px = layer('ztA', c.cw, c.chh, M, k);
      polyPath(px, c.poly); px.fill();
      copyPass(px.canvas, { seed: mix(seed, step, 200 + i), color: chipCol, blur: 0.6, rough: 0.3, cell1: 2, cell2: 1, grain: 0.2, holes: c.kind === 'inv' ? 0.04 : 0 });
      place(g, px.canvas, bx, by, c.cw, c.chh, rot);
      /* print */
      const tx = layer('ztA', c.cw, c.chh, M, k);
      tx.save(); polyPath(tx, c.poly); tx.clip();
      if (c.kind === 'dots' || c.kind === 'dotsW') {
        const ang = (45 + sg(c.R2) * 12) * DEG, cell = Math.max(3.5, size * rr(c.R2, 0.07, 0.11));
        const d0 = c.kind === 'dotsW' ? rr(c.R2, 0.55, 0.9) : rr(c.R2, 0.15, 0.4), d1 = d0 + sg(c.R2) * 0.3, dir = c.R2() < 0.5;
        halftone(tx, c.cw, c.chh, cell, ang, (u, v) => d0 + (d1 - d0) * (dir ? u : v));
      }
      tx.restore();
      tx.font = c.font; tx.textBaseline = 'alphabetic';
      if (c.kind === 'dots' || c.kind === 'dotsW') {
        /* knock a paper keyline round the letter; dotsW leaves the letter itself white */
        tx.globalCompositeOperation = 'destination-out';
        tx.lineWidth = size * (c.kind === 'dotsW' ? 0.07 : 0.05); tx.lineJoin = 'round';
        tx.strokeText(c.ch, c.gx, c.gy);
        tx.fillText(c.ch, c.gx, c.gy);
        tx.globalCompositeOperation = 'source-over';
      }
      if (c.kind === 'plain' || c.kind === 'dots') tx.fillText(c.ch, c.gx, c.gy);
      if (c.kind === 'plain' && !c.spot) edgeShadow(tx, c.poly, c.R2, Math.max(0.8, size * 0.016), 0.5, 0.2, 0.55);
      specks(tx, c.poly, Bc, 6, size * 0.08, Math.max(0.5, size * 0.02));
      copyPass(tx.canvas, { seed: mix(seed, step, 300 + i), color: ink, blur: 0.7, rough: 0.34, cell1: Math.max(1.5, size * 0.04), cell2: 1, grain: 0.26 });
      place(g, tx.canvas, bx, by, c.cw, c.chh, rot);
      if (c.kind === 'inv') {           /* white letter printed on the black chip */
        const wx = layer('ztA', c.cw, c.chh, M, k);
        wx.font = c.font; wx.textBaseline = 'alphabetic';
        wx.fillText(c.ch, c.gx, c.gy);
        copyPass(wx.canvas, { seed: mix(seed, step, 400 + i), color: paper, blur: 0.7, rough: 0.32, cell1: Math.max(1.5, size * 0.04), cell2: 1, grain: 0.24 });
        place(g, wx.canvas, bx, by, c.cw, c.chh, rot);
      }
    });
    g.restore();
    return { x: x, y: y, w: W, h: H };
  };

  /* ================================================================== stamp */
  ZTYPE.stamp = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text).toUpperCase();
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x57a3), B = mulberry32(mix(seed, step, 11));
    const fam = ZTYPE.FONTS[o.font || 'archivo'] || o.font;
    const font = size + 'px ' + fam;
    const track = size * (o.tracking == null ? 0.12 : o.tracking);
    const chars = [...text];
    const adv = chars.map((c) => measure(font, c).width);
    const tw = adv.reduce((a, b) => a + b, 0) + track * (chars.length - 1);
    const capHt = measure(font, 'H').actualBoundingBoxAscent || size * 0.72;
    const box = o.box !== false;
    const padX = box ? size * 0.42 : size * 0.08, padY = box ? size * 0.3 : size * 0.08;
    const w = tw + padX * 2, h = capHt + padY * 2;
    const M = Math.ceil(size * 0.35 + 8);
    const sx = layer('ztA', w, h, M, k);
    if (box) {
      const rr0 = size * 0.08;
      const rrect = (i, lw) => {
        sx.lineWidth = lw;
        sx.beginPath();
        if (sx.roundRect) sx.roundRect(i, i, w - 2 * i, h - 2 * i, Math.max(0, rr0 - i * 0.3)); else sx.rect(i, i, w - 2 * i, h - 2 * i);
        sx.stroke();
      };
      rrect(size * 0.05, size * 0.085);
      rrect(size * 0.17, size * 0.03);
    }
    sx.font = font; sx.textBaseline = 'alphabetic';
    let cx = padX;
    chars.forEach((c, i) => {
      sx.save();
      sx.translate(cx, padY + capHt + sg(R) * size * 0.025);
      sx.rotate(sg(R) * 0.012);
      sx.fillText(c, 0, 0);
      sx.restore();
      cx += adv[i] + track;
    });
    /* stray ink from the rubber's edge */
    for (let i = 0; i < 5; i++) {
      sx.globalAlpha = rr(B, 0.3, 0.7);
      const ex = rr(B, 0, w), ey = B() < 0.5 ? rr(B, -size * 0.05, size * 0.04) : h + rr(B, -size * 0.04, size * 0.05);
      sx.beginPath(); sx.ellipse(ex, ey, size * rr(B, 0.04, 0.25), size * rr(B, 0.01, 0.025), 0, 0, TAU); sx.fill();
    }
    sx.globalAlpha = 1;
    const ga = rr(R, 0, TAU);
    copyPass(sx.canvas, {
      seed: mix(seed, step, 12), color: o.color || ZTYPE.INK, blur: 1.1, rough: 0.6, always: true, /* broken ink is the stamp itself */
      cell1: Math.max(2, size * 0.05), cell2: Math.max(1, size * 0.012), grain: 0.34, th: 0.5, soft: 0.1,
      patch: size * 0.3, patchTh: 0.36, patchAmt: 1.6, holes: 0.05,
      grad: [Math.cos(ga) * 0.45, Math.sin(ga) * 0.45], alpha: o.alpha == null ? 0.94 : o.alpha,
    });
    const rot = (o.rot == null ? (R() < 0.5 ? -1 : 1) * rr(R, 3, 9) : o.rot) * DEG + sg(B) * 0.3 * DEG;
    place(g, sx.canvas, x + sg(B) * 1.5, y + sg(B) * 1.5, w, h, rot);
    return { x: x, y: y, w: w, h: h };
  };

  /* ================================================================== lettering */
  /* Trace a glyph's outline from a bitmap (marching squares), then cut it with straight
   * scissor strokes (Ramer-Douglas-Peucker). Cached per font and character. */
  const TRACE = {};
  const TS = 180;
  function traceGlyph(m, ch) {
    const font = magFont(m, TS);
    const id = font + '|' + ch;
    if (TRACE[id]) return TRACE[id];
    const mt = measure(font, ch);
    const W = Math.ceil(mt.width + TS * 0.8), H = Math.ceil(TS * 1.7);
    const ox = Math.round(TS * 0.4), oy = Math.round(TS * 1.2);
    const c = scratch('ztTrace', W, H, true), x = c._x;
    x.fillStyle = '#000'; x.font = font; x.textBaseline = 'alphabetic';
    x.fillText(ch, ox, oy);
    const d = x.getImageData(0, 0, W, H).data;
    const A = new Float32Array(W * H);
    for (let i = 0; i < W * H; i++) A[i] = d[i * 4 + 3] / 255;
    /* marching squares with linear interpolation, segments linked into loops */
    const NK = W * H * 2;
    const n1 = new Int32Array(NK).fill(-1), n2 = new Int32Array(NK).fill(-1);
    const PX = new Float32Array(NK), PY = new Float32Array(NK);
    const kH = (i, j) => (j * W + i) * 2, kV = (i, j) => (j * W + i) * 2 + 1;
    const lerp = (a, b) => (0.5 - a) / ((b - a) || 1e-6);
    const link = (a, b) => { if (n1[a] < 0) n1[a] = b; else n2[a] = b; if (n1[b] < 0) n1[b] = a; else n2[b] = a; };
    for (let j = 0; j < H - 1; j++) {
      for (let i = 0; i < W - 1; i++) {
        const tl = A[j * W + i], tr = A[j * W + i + 1], bl = A[(j + 1) * W + i], br = A[(j + 1) * W + i + 1];
        const idx = (tl >= 0.5 ? 8 : 0) | (tr >= 0.5 ? 4 : 0) | (br >= 0.5 ? 2 : 0) | (bl >= 0.5 ? 1 : 0);
        if (idx === 0 || idx === 15) continue;
        const T = kH(i, j), Bm = kH(i, j + 1), L = kV(i, j), Rt = kV(i + 1, j);
        PX[T] = i + lerp(tl, tr); PY[T] = j;
        PX[Bm] = i + lerp(bl, br); PY[Bm] = j + 1;
        PX[L] = i; PY[L] = j + lerp(tl, bl);
        PX[Rt] = i + 1; PY[Rt] = j + lerp(tr, br);
        switch (idx) {
          case 1: case 14: link(L, Bm); break;
          case 2: case 13: link(Bm, Rt); break;
          case 3: case 12: link(L, Rt); break;
          case 4: case 11: link(T, Rt); break;
          case 6: case 9: link(T, Bm); break;
          case 7: case 8: link(L, T); break;
          case 5: link(L, T); link(Bm, Rt); break;
          case 10: link(T, Rt); link(L, Bm); break;
        }
      }
    }
    const seen = new Uint8Array(NK);
    const loops = [];
    for (let s = 0; s < NK; s++) {
      if (n1[s] < 0 || seen[s]) continue;
      const loop = [];
      let prev = -1, cur = s, guard = 0;
      while (guard++ < NK) {
        seen[cur] = 1;
        loop.push([(PX[cur] - ox) / TS, (PY[cur] - oy) / TS]);
        const nx = n1[cur] !== prev ? n1[cur] : n2[cur];
        prev = cur; cur = nx;
        if (cur < 0 || cur === s) break;
      }
      if (loop.length > 8) loops.push(loop);
    }
    const res = { loops, adv: mt.width / TS };
    if (document.fonts.check(font)) TRACE[id] = res;
    return res;
  }
  function rdp(pts, eps) {
    if (pts.length < 3) return pts.slice();
    const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
    const st = [[0, pts.length - 1]];
    while (st.length) {
      const [a, b] = st.pop();
      const ax = pts[a][0], ay = pts[a][1], dx = pts[b][0] - ax, dy = pts[b][1] - ay, L = Math.hypot(dx, dy) || 1e-9;
      let md = 0, mi = -1;
      for (let i = a + 1; i < b; i++) {
        const dd = Math.abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L;
        if (dd > md) { md = dd; mi = i; }
      }
      if (md > eps && mi > 0) { keep[mi] = 1; st.push([a, mi], [mi, b]); }
    }
    return pts.filter((_, i) => keep[i]);
  }
  function cutLoop(loop, eps) {
    /* split the closed loop at its first point and the point farthest from it */
    let far = 0, fd = -1;
    for (let i = 0; i < loop.length; i++) { const d = Math.hypot(loop[i][0] - loop[0][0], loop[i][1] - loop[0][1]); if (d > fd) { fd = d; far = i; } }
    const a = rdp(loop.slice(0, far + 1), eps), b = rdp(loop.slice(far).concat([loop[0]]), eps);
    return a.slice(0, -1).concat(b.slice(0, -1));
  }
  const HEAVY = [{ k: 'archivo' }, { k: 'anton' }, { k: 'ultra' }, { k: 'alfa' }, { k: 'bowlby' }, { f: 'Inter', w: 900 }, { k: 'abril' }, { k: 'coustard' }];
  ZTYPE.lettering = function (g, text, x, y, size, o) {
    o = o || {};
    copyOpt(o);
    text = String(text);
    const seed = seedOf(o, text), step = stepOf(o), k = kOf(g);
    const R = mulberry32(seed ^ 0x1e77), B = mulberry32(mix(seed, step, 13));
    const one = o.font ? (typeof o.font === 'string' ? (ZTYPE.FONTS[o.font] ? { k: o.font } : { f: o.font, w: o.weight || 900 }) : o.font) : { k: 'archivo' };
    const letters = [];
    let cx = 0;
    const eps = o.cut == null ? 0.016 : o.cut;
    for (const ch of text) {
      if (/\s/.test(ch)) { cx += size * rr(R, 0.25, 0.36); continue; }
      const m = o.mixed ? HEAVY[(R() * HEAVY.length) | 0] : one;
      const tr = traceGlyph(m, ch);
      const sc = rr(R, 0.94, 1.07) * (o.mixed ? (m.k === 'anton' ? 1.05 : 0.95) : 1);
      const LR = mulberry32(mix(seed, letters.length, 31));
      const loops = tr.loops.map((lp) => cutLoop(lp, eps).map((p) => [p[0] + sg(LR) * 0.008, p[1] + sg(LR) * 0.008]));
      const L = { loops, x: cx, sc, rot: sg(R) * 4 * DEG, dy: sg(R) * size * 0.04, adv: tr.adv };
      letters.push(L);
      cx += tr.adv * size * sc + size * rr(R, 0.0, 0.07);
    }
    const w = Math.max(1, cx), h = size * 1.05;
    const M = Math.ceil(size * 0.35 + 8);
    const lx = layer('ztA', w, h, M, k);
    const base = size * 0.86;
    letters.forEach((L, i) => {
      const s = size * L.sc;
      lx.save();
      lx.translate(L.x + L.adv * s / 2 + sg(B) * 1.2, base + L.dy + sg(B) * 1.2);
      lx.rotate(L.rot + sg(B) * 0.5 * DEG);
      lx.translate(-L.adv * s / 2, 0);
      lx.beginPath();
      const j = 0.0025 + 0.5 / s;   /* the boil: corners re-cut by a hair */
      L.loops.forEach((lp) => {
        lp.forEach((p, n) => {
          const px = (p[0] + sg(B) * j) * s, py = (p[1] + sg(B) * j) * s;
          if (n === 0) lx.moveTo(px, py); else lx.lineTo(px, py);
        });
        lx.closePath();
      });
      lx.fill('evenodd');
      lx.restore();
    });
    areaSpecks(lx, w, h, B, Math.round(w * h / 6000), Math.max(0.6, size * 0.008));
    copyPass(lx.canvas, { seed: mix(seed, step, 14), color: o.color || (o.invert ? (o.paper || ZTYPE.PAPER) : ZTYPE.INK), blur: 0.8, rough: 0.28, cell1: Math.max(2, size * 0.012), cell2: 1.1, grain: 0.22, holes: o.invert ? 0 : 0.035 });
    const rot = (o.rot || 0) * DEG + sg(B) * 0.15 * DEG;
    place(g, lx.canvas, x + sg(B) * 1.2, y + sg(B) * 1.2, w, h, rot);
    return { x: x, y: y, w: w, h: h };
  };

  /* small utilities others may want */
  ZTYPE.rng = mulberry32;
  ZTYPE.hash = hstr;
  ZTYPE.step = (t) => Math.floor((t || 0) * 12 + 1e-6);

  root.ZTYPE = ZTYPE;
})(typeof window !== 'undefined' ? window : this);
