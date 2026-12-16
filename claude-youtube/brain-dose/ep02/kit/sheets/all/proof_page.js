/* kit/sheets/all/proof_page.js: the page side of the combined proof (proof.html loads only this; proof.js drives it).
 * It loads the shared files and then the Episode 02 files ONE AT A TIME in the act template's order, looking at the
 * shared objects and at the episode's names between two files, and then offers window.PROOF to the runner:
 *   PROOF.ready, .order, .errors, .loads (what each file added), .snaps (the shared objects, serialised and hashed)
 *   PROOF.runA(i)            section A: one test of the shared rig / world / BDR (proof_shared.js) -> {name, hash, drawn}
 *   PROOF.runSmoke(a, b)     sections C, D, E, G: the calls of proof_calls.js, one at a time on the 1920 x 1080 canvas
 *   PROOF.smokeSummary()     the colour census, the words drawn, the coverage of every exported name
 *   PROOF.guard()            section F
 * Nothing here patches POPW, POPP, BDR or a kit. During the smoke the canvas prototype's save / restore / clip /
 * fillText / strokeText / reset / setTransform are wrapped with pass-through counters and unwrapped afterwards.
 * Deterministic: no random numbers and no clock anywhere in this file.
 */
(function () {
  'use strict';
  const Q = new URLSearchParams(location.search);
  const WITH = Q.get('with') === '1', SPY = Q.get('spy') === '1', ONLY = Q.get('only'), REVERSE = Q.get('reverse') === '1';
  const UP = '../../../';                                   // kit/sheets/all/ -> ep02/
  const SHARED = ['../../pop-test/kit/pop_world.js', '../../pop-test/kit/pop_people.js', '../kit/bd_research.js'];
  const BASE = 'kit/ep02_kit.js';
  let KITS = ['kit/nora.js', 'kit/family.js', 'kit/sets.js', 'kit/machine.js', 'kit/research.js'];
  const TAIL = ['src/vo_timing.js', 'src/ep02_common.js'];
  if (ONLY != null) KITS = KITS.filter(k => ONLY.split(',').includes(k.replace(/^kit\/|\.js$/g, '')));
  if (REVERSE) KITS = KITS.slice().reverse();
  const W = 1920, H = 1080;
  const P = window.PROOF = { with: WITH, spy: SPY, only: ONLY, reverse: REVERSE, order: [], errors: [], loads: [], snaps: {}, ready: false, spies: null };

  window.addEventListener('error', e => { P.errors.push({ at: String(e.filename || '').split('/').slice(-2).join('/') + ':' + e.lineno, msg: String(e.message) }); });
  window.addEventListener('unhandledrejection', e => { P.errors.push({ at: 'promise', msg: String((e.reason && e.reason.message) || e.reason) }); });

  // ------------------------------------------------------------------ hashing and serialising
  const hex8 = n => (n >>> 0).toString(16).padStart(8, '0');
  function fnvStr(s) { let h = 0x811c9dc5 | 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return hex8(h); }
  function hashPx(u32) { let a = 0x811c9dc5 | 0, b = 0x1b873593 | 0; for (let i = 0, n = u32.length; i < n; i++) { const v = u32[i]; a = Math.imul(a ^ v, 0x01000193); b = (Math.imul(b, 31) + (v ^ i)) | 0; } return hex8(a) + hex8(b); }
  const fnSrc = f => Function.prototype.toString.call(f);
  // every own enumerable key and value, in order; a function is its source's hash (+ its own keys); cycles are numbered
  function ser(v, skip) {
    const seen = new Map(); let n = 0;
    const obj = (x, path) => { const ks = Object.keys(x).filter(k => !(skip && skip(path, k))); return (Object.isFrozen(x) ? '!' : '') + '{' + ks.map(k => JSON.stringify(k) + ':' + go(x[k], path + '.' + k)).join(',') + '}'; };
    const go = (x, path) => {
      if (x === null) return 'null';
      const t = typeof x;
      if (t === 'undefined') return 'undefined';
      if (t === 'number') return Object.is(x, -0) ? '-0' : String(x);
      if (t === 'string') return JSON.stringify(x);
      if (t === 'boolean' || t === 'bigint' || t === 'symbol') return String(x);
      if (seen.has(x)) return '@' + seen.get(x);
      seen.set(x, n++);
      if (t === 'function') { const own = Object.keys(x); return 'fn<' + fnvStr(fnSrc(x)) + ':' + x.length + (own.length ? ' ' + obj(x, path) : '') + '>'; }
      if (typeof Promise !== 'undefined' && x instanceof Promise) return 'Promise';
      if (Array.isArray(x)) return (Object.isFrozen(x) ? '!' : '') + '[' + x.map((e, i) => go(e, path + '[' + i + ']')).join(',') + ']';
      if (x instanceof Set) return 'Set[' + [...x].map((e, i) => go(e, path + '[' + i + ']')).join(',') + ']';
      if (x instanceof Map) return 'Map[' + [...x].map(([k, e]) => go(k, path) + '=>' + go(e, path)).join(',') + ']';
      return obj(x, path);
    };
    return go(v, '');
  }
  P.ser = ser; P.fnvStr = fnvStr; P.hashPx = hashPx;

  // ------------------------------------------------------------------ the shared objects, part by part
  const E2 = /^e2_/;
  // pop_people.js writes `_ones` (true | false) onto a pose table the first time that pose is played by time (its own
  // hasOnes() cache, in both pages alike). It is left out of every comparison and counted apart: PROOF.onesCache().
  const noCache = (path, k) => k === '_ones';
  P.onesCache = () => { const sh = [], e2 = []; for (const n of Object.keys(POPP._POSES)) if ('_ones' in POPP._POSES[n]) (E2.test(n) ? e2 : sh).push(n); return { shared: sh, e2 }; };
  function parts() {
    const out = {}, put = (name, v, skip) => { const s = ser(v, skip); out[name] = fnvStr(s) + ':' + s.length; };
    for (const [nm, o] of [['POPW', window.POPW], ['POPP', window.POPP], ['BDR', window.BDR]]) {
      if (!o) { out[nm] = 'missing'; continue; }
      put(nm + ' (own keys)', Object.keys(o).filter(k => k !== 'ep02'));
      for (const k of Object.keys(o)) {
        if (k === 'ep02') continue;
        if (nm === 'POPP' && k === '_POSES') {
          const names = Object.keys(o._POSES).filter(p => !E2.test(p));
          put('POPP._POSES (names not e2_)', names);
          for (const p of names) put('POPP._POSES.' + p, o._POSES[p], noCache);
          continue;
        }
        put(nm + '.' + k, o[k]);
      }
    }
    return out;
  }
  // every function reachable from the shared objects (three levels), by reference: a wrapped or replaced one shows
  function refs() {
    const m = new Map(), walk = (o, path, d) => { for (const k of Object.keys(o)) { if (k === 'ep02') continue; let v; try { v = o[k]; } catch (e) { continue; } if (typeof v === 'function') m.set(path + '.' + k, v); if (v && (typeof v === 'object' || typeof v === 'function') && d < 3 && !(v instanceof Promise) && !(path === 'POPP' && k === '_POSES')) walk(v, path + '.' + k, d + 1); } };
    for (const [nm, o] of [['POPW', window.POPW], ['POPP', window.POPP], ['BDR', window.BDR]]) if (o) walk(o, nm, 0);
    return m;
  }
  let REFS0 = null;
  function sameRefs() { const now = refs(); let same = 0, changed = [], gone = [], added = []; for (const [k, f] of REFS0) { if (!now.has(k)) gone.push(k); else if (now.get(k) === f) same++; else changed.push(k); } for (const k of now.keys()) if (!REFS0.has(k)) added.push(k); return { functions: REFS0.size, same, changed, gone, added }; }
  // the state as every act page runs it (POPW 'editorial', POPP untouched = 'bright'), and with both back at 'bright'
  function snap(name) {
    const cur = { popw: POPW.palette, popp: POPP.palette };
    POPW.setPalette('editorial'); const ed = parts();
    POPW.setPalette('bright'); POPP.setPalette('bright'); const br = parts();
    POPW.setPalette(cur.popw); POPP.setPalette(cur.popp);
    const e2 = Object.keys(POPP._POSES).filter(p => E2.test(p));
    P.snaps[name] = { palette: cur, editorial: ed, bright: br, refs: sameRefs(), e2Poses: e2.length, sharedPoses: Object.keys(POPP._POSES).length - e2.length,
      ep02Keys: { POPW: 'ep02' in POPW, POPP: 'ep02' in POPP, BDR: 'ep02' in (window.BDR || {}) }, textLog: window.BDR ? ser(BDR.textLog) : null };
    return P.snaps[name];
  }
  P.snap = snap;

  // ------------------------------------------------------------------ loading, one file at a time
  function load(src) { return new Promise(res => { const s = document.createElement('script'); s.src = src; s.async = false; s.onload = () => res(true); s.onerror = () => { P.errors.push({ at: src, msg: 'cannot load' }); res(false); }; document.head.appendChild(s); }); }
  const HOLD = new Map();      // 'kind:name' -> {owner, ref, sig}
  const SHARED_POSES = 'pop-test/kit/pop_people.js (shared, read-only)';
  const GROW = new Set(['world:sets', 'world:props', 'world:graphics', 'people:cast', 'people:poses', 'people:hooks', 'people:_draw']);
  let GLOBALS = null;
  function names() {
    const K = POPW.ep02, C = POPP.ep02, out = [];
    for (const k of Object.keys(K)) out.push(['world:' + k, K[k]]);
    for (const k of Object.keys(C)) out.push(['people:' + k, C[k]]);
    for (const k of Object.keys(C.cast)) out.push(['cast:' + k, C.cast[k]]);
    for (const k of Object.keys(C._draw)) out.push(['draw:' + k, C._draw[k]]);
    for (const k of Object.keys(POPP._POSES)) out.push(['pose:' + k, POPP._POSES[k]]);
    return out;
  }
  function track(file) {
    const rec = { file, added: [], changed: [], removed: [], globals: [], errors: P.errors.length };
    const now = names(), have = new Set(now.map(n => n[0]));
    for (const [key, v] of now) {
      const h = HOLD.get(key), sig = GROW.has(key) ? '' : ser(v, noCache);
      if (!h) { HOLD.set(key, { owner: file, ref: v, sig }); rec.added.push(key); }
      else if (h.ref !== v || h.sig !== sig) { rec.changed.push({ name: key, owner: h.owner, by: file, how: h.ref !== v ? 'replaced' : 'its contents changed' }); h.ref = v; h.sig = sig; }
    }
    for (const key of HOLD.keys()) if (!have.has(key)) rec.removed.push({ name: key, owner: HOLD.get(key).owner, by: file });
    const gl = Object.getOwnPropertyNames(window); rec.globals = gl.filter(k => !GLOBALS.has(k)); GLOBALS = new Set(gl);
    P.loads.push(rec);
  }
  P.owners = () => { const o = {}; for (const [k, h] of HOLD) o[k] = h.owner; return o; };
  // nothing a file added may change afterwards: called again after the smoke
  P.holdCheck = () => { const out = []; for (const [key, v] of names()) { const h = HOLD.get(key); if (!h) out.push({ name: key, how: 'new' }); else if (h.ref !== v) out.push({ name: key, how: 'replaced' }); else if (!GROW.has(key) && ser(v, noCache) !== h.sig) out.push({ name: key, how: 'its contents changed', owner: h.owner }); } return out; };

  // ------------------------------------------------------------------ the spies (only with ?spy=1): pass-through
  function installSpies() {
    const S = P.spies = { figure: [], random: 0, dateNow: 0, dateNew: 0, perfNow: 0, during: {} };
    const shared = new Set(Object.keys(POPP.cast)), specs = new Map(Object.keys(POPP.cast).map(id => [POPP.cast[id], id]));
    const orig = POPP.figure;
    POPP.figure = function (g, who, o) {
      const id = typeof who === 'string' ? (shared.has(who) ? who : null) : specs.has(who) ? specs.get(who) : (who && shared.has(who.id) ? who.id + ' (a variant)' : null);
      if (id) S.figure.push({ id, call: P.currentCall || '(outside a call)' });
      return orig.apply(this, arguments);
    };
    const note = k => { S[k]++; const c = P.currentCall || '(outside a call)'; S.during[c] = (S.during[c] || 0) + 1; };
    const r0 = Math.random; Math.random = function () { note('random'); return r0.apply(this, arguments); };
    const D0 = window.Date; window.Date = new Proxy(D0, { construct(t, a) { if (!a.length) note('dateNew'); return new t(...a); }, get(t, k) { if (k === 'now') return function () { note('dateNow'); return t.now(); }; const v = t[k]; return typeof v === 'function' ? v.bind(t) : v; } });
    const p0 = performance.now.bind(performance); performance.now = function () { note('perfNow'); return p0(); };
  }

  // ------------------------------------------------------------------ the canvas and its counters
  const cvs = document.getElementById('c'), SG = cvs.getContext('2d', { willReadFrequently: true });
  P.canvas = '2d, willReadFrequently (software raster), 1920 x 1080';
  const CP = CanvasRenderingContext2D.prototype, ORIG = {}, TR = { depth: 0, under: 0, clip0: 0, resets: 0, absT: 0, mine: false, on: false };
  let CUR = null;   // the call being run: {texts: []}
  const STATE_KEYS = ['globalAlpha', 'globalCompositeOperation', 'lineWidth', 'lineCap', 'lineJoin', 'miterLimit', 'lineDashOffset', 'fillStyle', 'strokeStyle', 'font', 'textAlign', 'textBaseline',
    'direction', 'letterSpacing', 'wordSpacing', 'fontKerning', 'fontStretch', 'fontVariantCaps', 'textRendering', 'shadowBlur', 'shadowColor', 'shadowOffsetX', 'shadowOffsetY', 'filter', 'imageSmoothingEnabled', 'imageSmoothingQuality'];
  const r6 = v => Math.round(v * 1e6) / 1e6;
  function stateOf(g) { const s = {}; for (const k of STATE_KEYS) if (k in g) s[k] = String(g[k]); const t = g.getTransform(); s.transform = [t.a, t.b, t.c, t.d, t.e, t.f].map(r6).join(','); s.lineDash = g.getLineDash().join(','); return s; }
  function logText(ctx, kind, s, x, y) {
    if (!CUR) return;
    const m = /(\d+(?:\.\d+)?)px/.exec(ctx.font), t = ctx.getTransform(), k = Math.sqrt(Math.abs(t.a * t.d - t.b * t.c)), mt = ctx.measureText(s);
    const L = x - mt.actualBoundingBoxLeft, R = x + mt.actualBoundingBoxRight, T = y - mt.actualBoundingBoxAscent, B = y + mt.actualBoundingBoxDescent;
    const q = [[L, T], [R, T], [R, B], [L, B]].map(([a, b]) => [t.a * a + t.c * b + t.e, t.b * a + t.d * b + t.f]);
    CUR.texts.push({ s: String(s), kind, px: (m ? +m[1] : 0) * k, x0: Math.min(...q.map(p => p[0])), y0: Math.min(...q.map(p => p[1])), x1: Math.max(...q.map(p => p[0])), y1: Math.max(...q.map(p => p[1])),
      alpha: ctx.globalAlpha, colour: String(kind === 'fill' ? ctx.fillStyle : ctx.strokeStyle), font: ctx.font, main: ctx === SG, turned: Math.abs(t.b) > 1e-6 });
  }
  function instrument(on) {
    if (on === TR.on) return; TR.on = on;
    const names = ['save', 'restore', 'clip', 'fillText', 'strokeText', 'reset', 'setTransform', 'resetTransform'];
    if (!on) { for (const m of names) CP[m] = ORIG[m]; return; }
    for (const m of names) ORIG[m] = CP[m];
    CP.save = function () { if (this === SG) TR.depth++; return ORIG.save.apply(this, arguments); };
    CP.restore = function () { if (this === SG) { if (TR.depth === 0) TR.under++; else TR.depth--; } return ORIG.restore.apply(this, arguments); };
    CP.clip = function () { if (this === SG && TR.depth === 0) TR.clip0++; return ORIG.clip.apply(this, arguments); };
    CP.fillText = function (s, x, y) { logText(this, 'fill', s, x, y); return ORIG.fillText.apply(this, arguments); };
    CP.strokeText = function (s, x, y) { logText(this, 'stroke', s, x, y); return ORIG.strokeText.apply(this, arguments); };
    CP.reset = function () { if (this === SG && !TR.mine) TR.resets++; return ORIG.reset.apply(this, arguments); };
    CP.setTransform = function () { if (this === SG && !TR.mine) TR.absT++; return ORIG.setTransform.apply(this, arguments); };
    CP.resetTransform = function () { if (this === SG && !TR.mine) TR.absT++; return ORIG.resetTransform.apply(this, arguments); };
  }
  function fresh(g, bg) { TR.mine = true; g.reset(); TR.mine = false; g.fillStyle = bg; g.fillRect(0, 0, W, H); }
  const pixels = g => new Uint32Array(g.getImageData(0, 0, W, H).data.buffer);

  // ------------------------------------------------------------------ what a call returned: NaN, undefined coordinates
  const COORD = new Set(['x', 'y', 'w', 'h', 'r', 'x0', 'x1', 'y0', 'y1', 'cx', 'cy', 'rx', 'ry', 'top', 'bottom', 'left', 'right', 'floor', 'floorY', 's', 'rot', 'scale']);
  function scanResult(v) {
    const bad = [], seen = new Set(); let numbers = 0, nulls = 0;
    const go = (x, path, d, key) => {
      if (typeof x === 'number') { numbers++; if (!Number.isFinite(x)) bad.push((path || 'result') + ' = ' + x); return; }
      if (x === undefined) { if (COORD.has(key) || typeof key === 'number') bad.push((path || 'result') + ' = undefined'); return; }
      if (x === null) { nulls++; return; }
      if (typeof x !== 'object' || seen.has(x) || d > 8) return;
      seen.add(x);
      if ((typeof Node !== 'undefined' && x instanceof Node) || x instanceof CanvasRenderingContext2D) return;
      if (Array.isArray(x)) { for (let i = 0; i < x.length; i++) go(x[i], path + '[' + i + ']', d + 1, i); for (const k of Object.keys(x)) if (!/^\d+$/.test(k)) go(x[k], path + '.' + k, d + 1, k); return; }
      for (const k of Object.keys(x)) go(x[k], path ? path + '.' + k : k, d + 1, k);
    };
    go(v, '', 0, '');
    return { bad: bad.slice(0, 8), badCount: bad.length, numbers, nulls };
  }

  // ------------------------------------------------------------------ the colour census (section E)
  const rgbOf = v => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255], hexOf = v => { const c = rgbOf(v); return '#' + c.map(x => x.toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const u32Of = h => { const n = parseInt(h.slice(1), 16); return (0xff000000 | ((n & 255) << 16) | (((n >> 8) & 255) << 8) | (n >> 16)) >>> 0; };
  const COL = { tokens: {}, rig: {}, rigdraw: {}, off: {}, tint: {}, ghost: { colours: {}, px: 0, calls: {} }, banned: { exactPx: 0, exact: {}, flat: {}, fringePx: 0, fringeColours: 0, fringeBy: {} }, blendPx: 0, fringePx: 0, edgePx: 0, edgeColours: 0, totalPx: 0, images: 0, rec: {}, ochre: {}, recBad: [], ochreBad: [], worstFringe: [] };
  let ALLRGB = null;  // every allowed colour, in the picture or not: [r, g, b, name]
  const RESERVED = [['shoe yellow', '#F8CC00'], ['shoe yellow shade', '#E0B000'], ['lavender', '#B7A6E3'], ['pale lavender', '#E4DCF6'], ['deep lavender', '#8F7CC2'], ['notification glow', '#86CFEA'], ['pale glow', '#CDEFFA'], ['stand-in magenta', '#FF2BD6']];
  const reservedExact = c => { for (const [nm, h] of RESERVED) { const n = parseInt(h.slice(1), 16), r = n >> 16, g2 = (n >> 8) & 255, b2 = n & 255; if (Math.abs(c[0] - r) <= 3 && Math.abs(c[1] - g2) <= 3 && Math.abs(c[2] - b2) <= 3) return nm; } return null; };
  const BANMEMO = new Map();
  const bannedName = v => { let r = BANMEMO.get(v); if (r === undefined) { r = POPW.ep02.banned(hexOf(v)) || null; BANMEMO.set(v, r); } return r; };
  let ALLOW = null;   // u32 -> {name, kind: 'token' | 'rig'}
  function buildAllow() {
    ALLOW = new Map(); const TOK = POPW.ep02.TOK;
    for (const k of Object.keys(TOK)) ALLOW.set(u32Of(TOK[k]), { name: k, kind: 'token' });
    // the shared rig's own skin and hair tones: every skin and hair colour of every shared cast spec, in both palettes
    const tones = new Set(), walk = (v, key, inHair) => { if (typeof v === 'string') { if (/^#[0-9a-f]{6}$/i.test(v) && (key === 'skin' || inHair || key === 'beard' || key === 'brow')) tones.add(v.toUpperCase()); } else if (v && typeof v === 'object') for (const k in v) walk(v[k], k, inHair || k === 'hair'); };
    const pal = POPP.palette; for (const p of ['bright', 'editorial']) { POPP.setPalette(p); for (const id of Object.keys(POPP.cast)) walk(POPP.cast[id], '', false); } POPP.setPalette(pal);
    P.rigTones = [...tones].sort();
    // the shared rig's own drawing colours (its line, and the two written into its drawing code: whites, the inside of a mouth)
    const ink = String((POPP.PAL && POPP.PAL.ink) || '#16121a').toUpperCase();
    P.rigDraw = [ink, '#FFFFFF', '#5B1020'];
    for (const h of P.rigDraw) if (!ALLOW.has(u32Of(h))) ALLOW.set(u32Of(h), { name: h, kind: 'rigdraw' });
    for (const h of tones) if (!ALLOW.has(u32Of(h))) ALLOW.set(u32Of(h), { name: h, kind: 'rig' });
    ALLRGB = [...ALLOW].map(([v, a]) => rgbOf(v).concat([a.name]));
  }
  function blendOf(c, anchors, tol) {      // is c on the line between two of the anchors (an antialiased edge, a tint by alpha)?
    for (let i = 0; i < anchors.length; i++) for (let j = i + 1; j < anchors.length; j++) {
      const a = anchors[i], b = anchors[j], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], n = dx * dx + dy * dy + dz * dz; if (!n) continue;
      let u = ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy + (c[2] - a[2]) * dz) / n; u = u < 0 ? 0 : u > 1 ? 1 : u;
      if (Math.abs(a[0] + u * dx - c[0]) <= tol && Math.abs(a[1] + u * dy - c[1]) <= tol && Math.abs(a[2] + u * dz - c[2]) <= tol) return [i, j, u];
    }
    return null;
  }
  // clusters of one exact colour: [{x0, y0, x1, y1, px, dot}]
  function clusters(u32, target) {
    const CS = 8, gw = Math.ceil(W / CS), gh = Math.ceil(H / CS), cell = new Map();
    for (let y = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, i++) if (u32[i] === target) { const k = ((y / CS) | 0) * gw + ((x / CS) | 0); let c = cell.get(k); if (!c) cell.set(k, c = [x, y, x, y, 0]); if (x < c[0]) c[0] = x; if (y < c[1]) c[1] = y; if (x > c[2]) c[2] = x; if (y > c[3]) c[3] = y; c[4]++; }
    const out = [], done = new Set();
    for (const k0 of cell.keys()) {
      if (done.has(k0)) continue; const q = [k0]; done.add(k0); const b = [1e9, 1e9, -1, -1, 0];
      while (q.length) { const k = q.pop(), c = cell.get(k); b[0] = Math.min(b[0], c[0]); b[1] = Math.min(b[1], c[1]); b[2] = Math.max(b[2], c[2]); b[3] = Math.max(b[3], c[3]); b[4] += c[4];
        const cx = k % gw, cy = (k / gw) | 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const nx = cx + dx, ny = cy + dy; if (nx < 0 || ny < 0 || nx >= gw || ny >= gh) continue; const nk = ny * gw + nx; if (cell.has(nk) && !done.has(nk)) { done.add(nk); q.push(nk); } } }
      const w = b[2] - b[0] + 1, h = b[3] - b[1] + 1, fill = b[4] / (w * h);
      out.push({ x0: b[0], y0: b[1], x1: b[2], y1: b[3], w, h, px: b[4], dot: (Math.max(w, h) <= 6) || (Math.abs(w - h) <= Math.max(2, 0.22 * Math.max(w, h)) && fill > 0.55 && fill < 0.92) });
    }
    return out.sort((a, b) => b.px - a.px);
  }
  const squarest = cl => cl.slice().sort((a, b) => Math.min(b.w, b.h) - Math.min(a.w, a.h) || b.px - a.px)[0];
  // how many pixels of one colour have that colour on all four sides (a flat area has some; an antialiased edge row has none)
  function interior(u32, v, cap) { let n = 0; for (let y = 1; y < H - 1; y++) { const r = y * W; for (let x = 1; x < W - 1; x++) { const i = r + x; if (u32[i] === v && u32[i - 1] === v && u32[i + 1] === v && u32[i - W] === v && u32[i + W] === v) { if (++n >= cap) return n; } } } return n; }
  function census(u32, e, rec, res) {
    if (!ALLOW) buildAllow();
    const TOK = POPW.ep02.TOK, hist = new Map();
    let prev = u32[0], run = 0;
    const flush = () => { let h = hist.get(prev); if (!h) hist.set(prev, h = [0, 0]); h[0] += run; if (run > h[1]) h[1] = run; };
    for (let i = 0, n = u32.length; i < n; i++) { const v = u32[i]; if (v === prev) run++; else { flush(); prev = v; run = 1; } }
    flush();
    const anchors = [], offs = [], rest = [], who = e.kit + '.' + e.fn;
    COL.images++; COL.totalPx += u32.length;
    for (const [v, h] of hist) {
      const a = ALLOW.get(v);
      if (a) { anchors.push(rgbOf(v)); const T = a.kind === 'token' ? COL.tokens : a.kind === 'rigdraw' ? COL.rigdraw : COL.rig, t = T[a.name] || (T[a.name] = { px: 0, images: 0, by: {} }); t.px += h[0]; t.images++; t.by[who] = (t.by[who] || 0) + h[0]; }
      else rest.push([v, h]);
    }
    // a colour that is not allowed and lies flat (a run of 6 px, 24 px in all) is its own colour unless two allowed ones blend to it
    const later = [];
    // (a colour whose pixels are single rows or columns is an antialiased edge, however long the row: COL.edgePx)
    for (const [v, h] of rest) { const c = rgbOf(v); if (h[1] >= 6 && h[0] >= 24 && !blendOf(c, anchors, 2)) { if (interior(u32, v, 4) >= 4) { h.isFlat = true; offs.push([v, h, c]); } else { COL.edgePx += h[0]; COL.edgeColours++; } } else later.push([v, h, c]); }
    const all = anchors.concat(offs.map(o => o[2]));
    let fringe = 0, blend = 0;
    for (const [v, h, c] of later) { if (blendOf(c, all, 3)) blend += h[0]; else fringe += h[0]; }
    COL.blendPx += blend; COL.fringePx += fringe;
    if (fringe > 0) { COL.worstFringe.push({ call: e.label, px: fringe }); COL.worstFringe.sort((a, b) => b.px - a.px); COL.worstFringe.length = Math.min(COL.worstFringe.length, 12); }
    // a flat colour that two allowed colours of THIS picture do not blend to: is it on the line between any two allowed
    // colours at all (a piece ghosted by a documented alpha, a fade half way)? then a tint; else an off colour
    for (const [v, h, c] of offs) {
      const k = hexOf(v), t2 = blendOf(c, ALLRGB, 1.5);
      if (e.ghost) { COL.ghost.px += h[0]; COL.ghost.colours[k] = (COL.ghost.colours[k] || 0) + h[0]; COL.ghost.calls[e.label] = (COL.ghost.calls[e.label] || 0) + 1; continue; }
      const T = t2 ? COL.tint : COL.off;
      let o = T[k]; if (!o) { const cl = squarest(clusters(u32, v)); o = T[k] = { px: 0, images: 0, maxRun: 0, by: {}, first: e.label, firstIndex: rec.i, at: [cl.x0, cl.y0, cl.w, cl.h] }; if (t2) o.between = ALLRGB[t2[0]][3] + ' ' + Math.round((1 - t2[2]) * 100) + '% + ' + ALLRGB[t2[1]][3] + ' ' + Math.round(t2[2] * 100) + '%'; }
      o.px += h[0]; o.images++; o.maxRun = Math.max(o.maxRun, h[1]); o.by[who] = (o.by[who] || 0) + h[0];
    }
    // Episode 01's reserved colours. exact = within 3 a channel of a reserved hex, anywhere. flat = a flat colour (a
    // run of 6 px, 24 px in all) that the base's own banned() names (its tolerance is 28 to 40 a channel). fringe =
    // single antialiasing pixels inside that tolerance (counted, not listed)
    const B = COL.banned;
    for (const [v, h] of hist) {
      if (ALLOW.has(v)) continue;
      const c = rgbOf(v), ex = reservedExact(c);
      if (ex) { B.exactPx += h[0]; const k = hexOf(v), x = B.exact[k] || (B.exact[k] = { name: ex, px: 0, first: e.label, firstIndex: rec.i }); x.px += h[0]; }
      const nm = bannedName(v); if (!nm) continue;
      if (h[1] >= 6 && h[0] >= 24 && (h.isFlat || interior(u32, v, 4) >= 4)) { const k = hexOf(v); let f = B.flat[k]; if (!f) { const cl = squarest(clusters(u32, v)), t1 = blendOf(c, anchors, 2), t2 = t1 ? null : blendOf(c, ALLRGB, 1.5);
          f = B.flat[k] = { name: nm, px: 0, images: 0, maxRun: 0, by: {}, first: e.label, firstIndex: rec.i, at: [cl.x0, cl.y0, cl.w, cl.h], ghost: !!e.ghost,
            blendOf: t1 ? 'two colours of the picture, ' + Math.round(t1[2] * 100) + '% of the second' : t2 ? ALLRGB[t2[0]][3] + ' ' + Math.round((1 - t2[2]) * 100) + '% + ' + ALLRGB[t2[1]][3] + ' ' + Math.round(t2[2] * 100) + '%' : null }; }
        f.px += h[0]; f.images++; f.maxRun = Math.max(f.maxRun, h[1]); f.by[who] = (f.by[who] || 0) + h[0]; }
      else { B.fringePx += h[0]; B.fringeBy[who] = (B.fringeBy[who] || 0) + h[0]; }
    }
    // rec: where, and is it a dot. ochres: where
    const recV = u32Of(TOK.rec), rh = hist.get(recV);
    if (rh) { const cl = clusters(u32, recV), t = COL.rec[who] || (COL.rec[who] = { px: 0, images: 0, clusters: 0, notDots: 0, largest: 0, first: e.label, firstIndex: rec.i }); t.px += rh[0]; t.images++; t.clusters += cl.length; t.notDots += cl.filter(c => !c.dot).length; t.largest = Math.max(t.largest, cl[0].px);
      rec.rec = cl.slice(0, 4).map(c => [c.x0, c.y0, c.w, c.h, c.px, c.dot ? 1 : 0]);
      // 'button': the one red button on Nora's uniform at twelve: inside the `button` anchor the figure returned
      const bt = e.rec === 'button' && res && res.button ? res.button : null, bx = bt ? (bt.x != null ? bt.x : bt[0]) : 0, by = bt ? (bt.y != null ? bt.y : bt[1]) : 0, br = bt ? (bt.r || 0) + 2.5 : 0;
      const inButton = c => bt && c.x0 >= bx - br && c.x1 <= bx + br && c.y0 >= by - br && c.y1 <= by + br;
      if (bt) { t.button = (t.button || 0) + cl.filter(inButton).length; }
      if (e.rec === false || (e.rec !== 'any' && cl.some(c => !c.dot && !inButton(c)))) COL.recBad.push({ i: rec.i, call: e.label, expected: e.rec === false ? 'no rec here' : 'dots only', clusters: cl.slice(0, 4).map(c => ({ x: c.x0, y: c.y0, w: c.w, h: c.h, px: c.px, dot: c.dot })) }); }
    let och = 0; const which = [];
    for (const nm of ['ochre', 'ochreDeep', 'ticket']) { const v = u32Of(TOK[nm]), h = hist.get(v); if (h) { och += h[0]; which.push([nm, v, h[0]]); } }
    if (och) { const t = COL.ochre[who] || (COL.ochre[who] = { px: 0, images: 0, allowed: !!e.ochre, first: e.label, firstIndex: rec.i }); t.px += och; t.images++; if (!e.ochre) t.allowed = false;
      if (!e.ochre) { const big = which.sort((a, b) => b[2] - a[2])[0], cl = clusters(u32, big[1]); COL.ochreBad.push({ i: rec.i, call: e.label, px: och, tokens: which.map(w => w[0] + ' ' + w[2]), clusters: cl.slice(0, 4).map(c => ({ x: c.x0, y: c.y0, w: c.w, h: c.h, px: c.px })) }); } }
    rec.colours = hist.size;
  }

  // ------------------------------------------------------------------ the smoke: one call at a time (sections C, D, E, G)
  const CALLS = [], COVER = {}, TEXTS = new Map(), LEAK = {};
  P.def = (kit, fn, label, run, o) => { CALLS.push(Object.assign({ kit, fn, label: kit + '.' + label, run, bg: POPW.ep02.TOK.cream }, o || {})); };
  P.calls = () => CALLS.length;
  P.callList = () => CALLS.map((e, i) => [i, e.label]);
  function runOne(e, i, light) {
    const g = SG, rec = { i, label: e.label };
    P.currentCall = e.label;
    fresh(g, e.bg);
    TR.depth = 0; TR.under = 0; TR.clip0 = 0; TR.resets = 0; TR.absT = 0;
    CUR = { texts: [] };
    const before = stateOf(g);
    let res, err = null;
    try { res = e.run(g); } catch (x) { err = x; }
    const after = stateOf(g), depth = TR.depth, texts = CUR.texts; CUR = null;
    for (let k = 0; k < depth; k++) ORIG.restore.call(g);
    if (err) rec.threw = String(err && err.message || err).slice(0, 300) + (err && err.stack ? ' @ ' + String(err.stack).split('\n').slice(1, 3).map(s => s.trim().replace(/^at /, '').replace(/file:\/\/.*\/(kit|src|pop-test)\//, '$1/')).join(' < ') : '');
    const leaks = [];
    if (depth > 0) leaks.push('save without restore x' + depth);
    if (TR.under > 0) leaks.push('restore without save x' + TR.under);
    if (TR.clip0 > 0) leaks.push('clip outside save/restore x' + TR.clip0);
    if (TR.resets > 0) leaks.push('reset() x' + TR.resets);
    for (const k of Object.keys(before)) if (before[k] !== after[k]) leaks.push(k + ': ' + before[k] + ' -> ' + after[k]);
    if (leaks.length) rec.leaks = leaks;
    if (TR.absT > 0) rec.absT = TR.absT;
    const sc = scanResult(res); if (sc.badCount) { rec.bad = sc.bad; rec.badCount = sc.badCount; }
    if (e.keys && !err) { const miss = e.keys.filter(k => { let v = res; for (const p of k.split('.')) v = v == null ? undefined : v[p]; return v === undefined; }); if (miss.length) rec.missing = miss; }
    if (e.check && !err) { try { const c = e.check(res); if (c) rec.check = String(c); } catch (x) { rec.check = 'check threw: ' + x.message; } }
    const u32 = pixels(g); rec.hash = hashPx(u32);
    if (!light) {
      const bgV = u32Of(e.bg); let drawn = 0; for (let k = 0; k < u32.length; k += 7) if (u32[k] !== bgV) drawn++;
      rec.drawn = drawn * 7;
      if (e.scan !== false) census(u32, e, rec, res);
      // the words
      for (const t of texts) {
        const key = t.s; let T = TEXTS.get(key); if (!T) TEXTS.set(key, T = { s: key, n: 0, minPx: 1e9, maxPx: 0, by: {}, fonts: {}, band: [], unsafe: [], small: [], offMain: 0, colours: {} });
        T.n++; if (t.alpha > 0.02) { T.minPx = Math.min(T.minPx, t.px); T.maxPx = Math.max(T.maxPx, t.px); }
        { const who = e.kit + '.' + e.fn, B = T.by[who] || (T.by[who] = { n: 0, minPx: 1e9, at: '' }); B.n++; if (t.alpha > 0.02 && t.px < B.minPx) { B.minPx = t.px; B.at = e.label; } if (e.full && t.main && t.alpha > 0.02) T.minFull = Math.min(T.minFull == null ? 1e9 : T.minFull, t.px); }
        T.fonts[t.font.replace(/\s*\d+(\.\d+)?px/, '')] = 1; T.colours[t.colour] = 1;
        if (!t.main) T.offMain++;
        if (t.main && t.alpha > 0.02 && t.px < 21.95 && T.small.length < 6) T.small.push({ call: e.label, px: +t.px.toFixed(2) });
        if (e.full && t.main && t.alpha > 0.02) {
          const box = [Math.round(t.x0), Math.round(t.y0), Math.round(t.x1), Math.round(t.y1)];
          if (t.x1 > 480 && t.x0 < 1440 && t.y1 > 960 && t.y0 < 1026 && T.band.length < 4) T.band.push({ call: e.label, box });
          if ((t.x0 < 96 - 0.5 || t.x1 > 1824 + 0.5 || t.y0 < 54 - 0.5 || t.y1 > 1026 + 0.5) && T.unsafe.length < 4) T.unsafe.push({ call: e.label, box });
        }
      }
      rec.texts = texts.length;
      const cv = COVER[e.kit + '.' + e.fn] || (COVER[e.kit + '.' + e.fn] = { calls: 0, threw: 0, drew: 0 }); cv.calls++; if (err) cv.threw++; if (rec.drawn > 0) cv.drew++;
      for (const l of leaks) { const k = l.replace(/: .*/, '').replace(/ x\d+$/, ''), L = LEAK[k] || (LEAK[k] = { calls: 0, by: {}, example: e.label + ' (' + l + ')' }); L.calls++; L.by[e.kit + '.' + e.fn] = (L.by[e.kit + '.' + e.fn] || 0) + 1; }
    }
    P.currentCall = null;
    return { rec, res };
  }
  P.runSmoke = (a, b) => {
    instrument(true); const out = [];
    try {
      for (let i = a; i < Math.min(b, CALLS.length); i++) {
        const e = CALLS[i], r = runOne(e, i, false).rec;
        if (e.det || i % 5 === 0) {   // the calls marked for it (the time-driven ones among them) and every fifth call of the catalogue, so all five kits
          const r2 = runOne(e, i, true).rec; r.det = r2.hash === r.hash ? 1 : 0; if (!r.det) r.hash2 = r2.hash; }
        if (e.info) r.info = 1; if (e.blank) r.blank = 1; if (e.sweep) r.sweep = 1; if (e.staging) r.staging = 1; r.kit = e.kit; r.fn = e.fn;
        out.push(r);
      }
    } finally { instrument(false); }
    return out;
  };
  // a crop of one call's picture, for eyes (PNG data URL)
  P.shot = (i, x, y, w, h, k) => { instrument(true); try { runOne(CALLS[i], i, true); } finally { instrument(false); } const c = document.createElement('canvas'); k = k || 1; c.width = Math.round(w * k); c.height = Math.round(h * k); const g = c.getContext('2d'); g.imageSmoothingEnabled = k < 1; g.imageSmoothingQuality = 'high'; g.drawImage(cvs, x, y, w, h, 0, 0, c.width, c.height); return c.toDataURL('image/png'); };
  P.smokeSummary = () => {
    const K = POPW.ep02, C = POPP.ep02, exported = [];
    for (const n of K.sets.concat(K.props, K.graphics)) exported.push('world:' + n);
    for (const n of C.hooks) exported.push('people:' + n);
    for (const n of Object.keys(C.cast)) exported.push('cast:' + n);
    return { colours: COL, cover: COVER, leaks: LEAK, texts: [...TEXTS.values()].map(t => Object.assign({}, t, { minPx: t.minPx > 1e8 ? null : +t.minPx.toFixed(2), maxPx: +t.maxPx.toFixed(2), by: Object.keys(t.by).map(k => ({ fn: k, n: t.by[k].n, minPx: t.by[k].minPx > 1e8 ? null : +t.by[k].minPx.toFixed(2), at: t.by[k].at })), minFull: t.minFull == null ? null : +t.minFull.toFixed(2), fonts: Object.keys(t.fonts), colours: Object.keys(t.colours) })), exported, rigTones: P.rigTones, rigDraw: P.rigDraw };
  };

  // ------------------------------------------------------------------ section A's runner (the tests are proof_shared.js's)
  const TESTS = [];
  P.test = (name, run) => TESTS.push({ name, run });
  P.aNames = () => TESTS.map(t => t.name);
  P.runA = (i, raw) => {
    const t = TESTS[i], g = SG, notes = [];
    POPW.setPalette('editorial'); if (POPP.palette !== 'bright') POPP.setPalette('bright');
    fresh(g, '#FAF6EC');
    let err = null; try { t.run(g, s => notes.push(String(s))); } catch (x) { err = String(x && x.message || x); }
    POPW.setPalette('editorial'); if (POPP.palette !== 'bright') POPP.setPalette('bright');
    const u32 = pixels(g), bg = u32Of('#FAF6EC'); let drawn = 0; for (let k = 0; k < u32.length; k++) if (u32[k] !== bg) drawn++;
    const out = { name: t.name, hash: hashPx(u32), drawn, px: W * H, notes: fnvStr(notes.join('\n')) + ':' + notes.length, err, caught: notes.filter(n => /^ERR /.test(n)).length };
    if (raw === 'notes') out.noteList = notes;
    if (raw === 'rgba') { const b = new Uint8Array(u32.buffer); let s = ''; for (let k = 0; k < b.length; k += 0x8000) s += String.fromCharCode.apply(null, b.subarray(k, k + 0x8000)); out.rgba = btoa(s); }
    return out;
  };
  P.png = (k) => { const c = document.createElement('canvas'); k = k || 1; c.width = Math.round(W * k); c.height = Math.round(H * k); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(cvs, 0, 0, c.width, c.height); return c.toDataURL('image/png'); };
  P.env = { W, H, SG, cvs, fresh, pixels, stateOf, instrument, TR, runOne, CALLS, scanResult, u32Of, hexOf, clusters };

  // ------------------------------------------------------------------ section F: the base still refuses
  P.guard = () => {
    const K = POPW.ep02, C = POPP.ep02, out = [], fn = () => {};
    const t = (what, f, wantThrow) => { let threw = null; try { f(); } catch (e) { threw = String(e.message); } out.push({ what, wanted: wantThrow ? 'throws' : 'no throw', got: threw ? 'threw: ' + threw : 'no throw', ok: wantThrow ? !!threw : !threw }); };
    const before = { world: Object.keys(K).length, people: Object.keys(C).length, cast: Object.keys(C.cast).length, poses: Object.keys(POPP._POSES).length };
    for (const n of K.sets.concat(K.props, K.graphics)) t('POPW.ep02.add: a second "' + n + '"', () => K.add('prop', n, fn), true);
    for (const n of ['TOK', 'LW', 'add', 'guard', 'banned', 'has', 'sets', 'props', 'graphics']) t('POPW.ep02.add: the base\'s own "' + n + '"', () => K.add('graphic', n, fn), true);
    t('POPW.ep02.add: a kind that is not set | prop | graphic', () => K.add('thing', 'zz_proof_kind', fn), true);
    t('POPW.ep02.add: not a function', () => K.add('prop', 'zz_proof_nofn', {}), true);
    for (const n of C.hooks) t('POPP.ep02.add: a second "' + n + '"', () => C.add(n, fn), true);
    for (const n of ['cast', 'figure', 'addCast', 'addPoses', 'add', 'SCALE', 'poses', 'hooks', '_draw']) t('POPP.ep02.add: the base\'s own "' + n + '"', () => C.add(n, fn), true);
    for (const id of Object.keys(C.cast)) t('POPP.ep02.addCast: a second "' + id + '"', () => C.addCast(id, {}), true);
    for (const id of Object.keys(POPP.cast)) t('POPP.ep02.addCast: the shared id "' + id + '"', () => C.addCast(id, {}), true);
    const BAN = ['#F8CC00', '#E0B000', '#B7A6E3', '#E4DCF6', '#8F7CC2', '#86CFEA', '#CDEFFA', '#FF2BD6', '#f8cc00', '#fc0', '#FFD21F', '#B8A8E0', '#80D0F0'];
    for (const c of BAN) {
      t('guard: ' + c, () => K.guard(c, 'proof'), true);
      t('guard: ' + c + ' nested in a spec', () => K.guard({ top: { color: c } }, 'proof'), true);
      t('addCast: a spec with ' + c, () => C.addCast('zz_proof_' + c.slice(1), { top: { color: c } }), true);
    }
    for (const k of Object.keys(K.TOK)) t('guard: the token ' + k + ' ' + K.TOK[k], () => K.guard(K.TOK[k], 'proof'), false);
    for (const c of P.rigTones || []) t('guard: the rig tone ' + c, () => K.guard(c, 'proof'), false);
    t('addPoses: a name without e2_', () => C.addPoses({ zz_proof_pose: { keys: [] } }), true);
    t('addPoses: a name without e2_ beside a good one (nothing is added)', () => C.addPoses({ e2_zz_proof_ok: { keys: [] }, proof_bad: { keys: [] } }), true);
    for (const n of C.poses.slice(0, 3).concat(C.poses.slice(-3))) t('addPoses: a second "' + n + '"', () => C.addPoses({ [n]: { keys: [] } }), true);
    for (const n of ['stand', 'walk', 'sit']) t('addPoses: the shared pose "' + n + '"', () => C.addPoses({ [n]: { keys: [] } }), true);
    t('POPW.ep02.has("phone") and not has("zz_proof")', () => { if (!K.has('phone') || K.has('zz_proof')) throw new Error('has() is wrong'); }, false);
    const after = { world: Object.keys(K).length, people: Object.keys(C).length, cast: Object.keys(C.cast).length, poses: Object.keys(POPP._POSES).length };
    const left = Object.keys(K).concat(Object.keys(C), Object.keys(C.cast), Object.keys(POPP._POSES)).filter(k => /zz_proof|proof_bad/.test(k));
    return { tests: out.length, failed: out.filter(o => !o.ok), nothingAdded: JSON.stringify(before) === JSON.stringify(after) && !left.length, left, before, after, list: out.map(o => o.what + ' -> ' + o.got) };
  };

  // ------------------------------------------------------------------ go
  (async function main() {
    for (const f of SHARED) { P.order.push(f); await load(UP + f); }
    GLOBALS = new Set(Object.getOwnPropertyNames(window));
    REFS0 = refs();
    // the shared rig's own pose names are the shared rig's: held before the base loads, so that no kit file is named as their owner
    for (const k of Object.keys(POPP._POSES)) HOLD.set('pose:' + k, { owner: SHARED_POSES, ref: POPP._POSES[k], sig: ser(POPP._POSES[k], noCache) });
    P.snaps.pristine = { palette: { popw: POPW.palette, popp: POPP.palette }, raw: parts(), functions: REFS0.size };
    if (WITH) {
      if (SPY) installSpies();
      P.order.push(BASE); await load(UP + BASE);
      if (!POPW.ep02 || !POPP.ep02) { P.errors.push({ at: BASE, msg: 'POPW.ep02 / POPP.ep02 missing' }); P.ready = true; return; }
      P.baseRefs = { add: POPW.ep02.add, guard: POPW.ep02.guard, banned: POPW.ep02.banned, has: POPW.ep02.has, addCast: POPP.ep02.addCast, addPoses: POPP.ep02.addPoses, padd: POPP.ep02.add, figure: POPP.ep02.figure, TOK: POPW.ep02.TOK, SCALE: POPP.ep02.SCALE };
      P.baseSig = ser([POPW.ep02.TOK, POPW.ep02.LW, POPP.ep02.SCALE, POPW.ep02.add, POPW.ep02.guard, POPW.ep02.banned, POPP.ep02.addCast, POPP.ep02.addPoses, POPP.ep02.add, POPP.ep02.figure]);
      track(BASE);
      for (const k of KITS) { P.order.push(k); await load(UP + k); track(k); }
      for (const f of TAIL) { P.order.push(f); await load(UP + f); track(f); }
    }
    try { await POPW.ready; await POPW.loadEp01Fonts(); await BDR.fonts(); await document.fonts.ready; } catch (e) { P.errors.push({ at: 'fonts', msg: String(e.message || e) }); }
    P.fonts = [...document.fonts].map(f => f.family.replace(/"/g, '') + ' ' + f.weight + ' ' + f.style + ' ' + f.status).sort();
    POPW.setPalette('editorial');                            // as every act page does; POPP's palette is left alone
    snap('loaded');
    await load('proof_shared.js');
    if (WITH && ONLY == null && !REVERSE) await load('proof_calls.js');
    P.baseSame = () => WITH ? { refs: Object.keys(P.baseRefs).filter(k => ({ add: POPW.ep02.add, guard: POPW.ep02.guard, banned: POPW.ep02.banned, has: POPW.ep02.has, addCast: POPP.ep02.addCast, addPoses: POPP.ep02.addPoses, padd: POPP.ep02.add, figure: POPP.ep02.figure, TOK: POPW.ep02.TOK, SCALE: POPP.ep02.SCALE })[k] !== P.baseRefs[k]),
      sig: ser([POPW.ep02.TOK, POPW.ep02.LW, POPP.ep02.SCALE, POPW.ep02.add, POPW.ep02.guard, POPW.ep02.banned, POPP.ep02.addCast, POPP.ep02.addPoses, POPP.ep02.add, POPP.ep02.figure]) === P.baseSig } : null;
    P.ready = true;
  })();
})();
