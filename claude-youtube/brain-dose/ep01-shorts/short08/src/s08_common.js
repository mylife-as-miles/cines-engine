/*!
 * s08_common.js: what the Short 08 page shares ("Why You Want to Do Everything but Do Nothing", 9:16, 1080x1920, 24 fps).
 * Owner: the Short 08 director. Adapted from short06/src/s06_common.js (itself from short03 and ep01_common.js).
 * Loads after the kits (POPW, POPP, BDR, short08/kit/*) and src/s08_timing.js; also runs in node (tools/retime.js).
 *
 *   clock      FPS, fl12 / fl24 (floor to the 2s / 1s grid), q12 / q24 (round), c12 (ceil), fr (frame), r3, clamp,
 *              lerp, smooth, easeOut, easeIn, D12 (drawing index on 2s), pt
 *   narration  S08.W(line, word, nth) -> {w, t0, t1, line}   a word of Sound's line ids (S8_1 .. S8_11)
 *              S08.LINE(id) -> {id, t0, t1}                  S08.VO() -> the table (src/s08_timing.js)
 *   rig        expo(pose), frameOfDrawing, poseLen, slipOf, probe(who, opts), HOLD / PLAY, perform(entries, base)
 *   camera     S08.camAt(t, keys) -> {k, px, py, fx, fy}: scene point (px, py) lands on frame point (fx, fy) at
 *              zoom k; keys [{t, k, px, py, fx?, fy?, ease}] stepped on 2s.  S08.applyCam(g, cam)
 *   cues       S08.cueSheet() -> {cue, cut, window1s, export}   export() = design/cues.json (tools/render_s08.js cues)
 *   stand-ins  S08.standin(name) records a piece drawn on the page in place of a teammate's kit piece
 *   boot       S08.boot({modes: {name: drawFn(t, g)}, cues: () => sheet})  fonts, window.draw, window.CUES, READY
 *
 * Conventions:
 *   - t is the Short's clock: seconds from its first frame (= 0.000 s of the Short's vo.wav once recorded).
 *   - Drawings on 2s: anything that moves steps on floor(t * 12); inside a declared 1s window it may step on
 *     floor(t * 24). Beats are snapped to the 12 fps grid (q12), so every local clock starts on an even frame.
 *   - Every beat hangs on a word (S08.W) in the page's T table; every sync point is a cue in design/cues.json.
 *   - Deterministic: no Math.random, no Date, no performance.now. Seeds are constants.
 */
(function (root) {
  'use strict';
  const FPS = 24, WIDTH = 1080, HEIGHT = 1920;

  // ------------------------------------------------------------------ clock
  const fl12 = t => Math.floor(t * 12 + 1e-6) / 12, fl24 = t => Math.floor(t * 24 + 1e-6) / 24;
  const q12 = t => Math.round(t * 12) / 12, q24 = t => Math.round(t * 24) / 24, c12 = t => Math.ceil(t * 12 - 1e-6) / 12;
  const fr = t => Math.round(t * FPS), r3 = t => Math.round(t * 1000) / 1000;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const easeOut = u => { u = clamp(u, 0, 1); return 1 - (1 - u) * (1 - u); }, easeIn = u => { u = clamp(u, 0, 1); return u * u; };
  const D12 = t => Math.floor(t * 12 + 1e-6);
  const pt = v => v ? (Array.isArray(v) ? { x: v[0], y: v[1] } : { x: v.x, y: v.y }) : null;

  // ------------------------------------------------------------------ narration (src/s08_timing.js -> window.S08_VO)
  let VOX = null;
  const VO = () => { const V = VOX || root.S08_VO; if (!V) throw new Error('S08: src/s08_timing.js missing (node tools/retime.js)'); return V; };
  const norm = s => String(s).toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]/g, '');
  function W(line, word, nth) {
    let k = 0;
    for (const w of VO().words) if (w.line === line && norm(w.w) === norm(word) && ++k === (nth || 1)) return w;
    k = 0;
    for (const w of VO().words) if (w.line === line && norm(w.w).startsWith(norm(word)) && ++k === (nth || 1)) return w;
    throw new Error('S08: no word "' + word + '" in ' + line);
  }
  function LINE(id) {
    const ws = VO().words.filter(w => w.line === id);
    if (!ws.length) throw new Error('S08: no line ' + id);
    return { id, t0: ws[0].t0, t1: ws[ws.length - 1].t1, words: ws };
  }

  // ------------------------------------------------------------------ rig (POPP) helpers, as Ep01's
  const EXPO = {};
  const expo = pose => EXPO[pose] || (EXPO[pose] = root.POPP.exposure(pose));
  const frameOfDrawing = (pose, d) => expo(pose).slice(0, d).reduce((a, e) => a + e.frames, 0);
  const poseLen = pose => expo(pose).reduce((a, e) => a + e.frames, 0);
  const slipOf = (pose, t0) => {
    const f0 = Math.round(t0 * FPS); let f = 0, run = null;
    for (const e of expo(pose)) { if (e.ones) run = f + e.frames; else if (run != null) return (f0 + run) % 2 ? run : null; f += e.frames; }
    return null;
  };
  let probeCtx = null;
  const ctx4 = () => probeCtx || (probeCtx = (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(4, 4) : Object.assign(document.createElement('canvas'), { width: 4, height: 4 })).getContext('2d'));
  const probe = (who, o) => root.POPP.figure(ctx4(), who, o);
  const HOLD = (t0, pose, drawing, mod) => ({ t0, pose, drawing: drawing || 0, mod: mod || null });
  const PLAY = (t0, pose, modOf) => ({ t0, pose, modOf: modOf || null, play: true });
  function perform(entries, base) {
    entries.forEach(e => { if (e.play) e.slip = slipOf(e.pose, e.t0); });
    return t => {
      let e = entries[0]; for (const x of entries) if (t >= x.t0 - 1e-6) e = x;
      const o = Object.assign({}, base || {});
      if (!e.play) return Object.assign(o, { pose: e.pose, drawing: e.drawing, mod: e.mod || undefined, follow: false, t });
      const tl = t - e.t0, sl = e.slip != null && tl >= e.slip / FPS - 1e-6;
      const d = root.POPP.drawingAt(e.pose, sl ? tl - 1 / FPS : tl).drawing, m = e.modOf ? e.modOf(d) : null;
      return Object.assign(o, { pose: e.pose, t: tl, mod: m || undefined }, e.slip != null ? { drawing: d } : {});
    };
  }

  // ------------------------------------------------------------------ camera
  // A camera puts scene point (px, py) on frame point (fx, fy) (default the frame centre) at zoom k.
  // keys: [{t, k, px, py, fx, fy, ease: 'smooth'|'out'|'in'|'linear'|'cut'}]; a key's ease shapes the move INTO it.
  // The camera steps on 2s (o.ones: on 1s) and holds before the first and after the last key.
  function camAt(t, keys, o) {
    o = o || {}; const tq = o.ones ? fl24(t) : fl12(t);
    const full = c => ({ k: c.k, px: c.px, py: c.py, fx: c.fx == null ? WIDTH / 2 : c.fx, fy: c.fy == null ? HEIGHT / 2 : c.fy });
    let a = keys[0], b = null;
    for (let i = 0; i < keys.length; i++) { if (tq >= keys[i].t - 1e-6) { a = keys[i]; b = keys[i + 1] || null; } }
    if (tq < keys[0].t || !b || b.ease === 'cut') return full(a);
    const A = full(a), B = full(b), u = (tq - a.t) / (b.t - a.t);
    const e = b.ease === 'out' ? easeOut(u) : b.ease === 'in' ? easeIn(u) : b.ease === 'linear' ? clamp(u, 0, 1) : smooth(u);
    // zoom interpolates in log space so a push feels even
    return { k: Math.exp(lerp(Math.log(A.k), Math.log(B.k), e)), px: lerp(A.px, B.px, e), py: lerp(A.py, B.py, e), fx: lerp(A.fx, B.fx, e), fy: lerp(A.fy, B.fy, e) };
  }
  const applyCam = (g, c) => { g.translate(c.fx, c.fy); g.scale(c.k, c.k); g.translate(-c.px, -c.py); };
  const toFrame = (c, x, y) => [c.fx + (x - c.px) * c.k, c.fy + (y - c.py) * c.k];

  // ------------------------------------------------------------------ cues (design/cues.json for Sound)
  function cueSheet(o) {
    o = o || {};
    const cues = [], ones = [], cuts = [];
    const cue = (id, t, kind, what, x) => cues.push(Object.assign({ id: 's08.' + id, t: r3(t), frame: fr(t), kind, what }, x || {}));
    const cut = (shot, t, what, x) => { cuts.push(Object.assign({ shot, t: r3(t), frame: fr(t), what }, x || {})); cue('cut.' + shot, t, 'cut', what); };
    const window1s = (label, a, b) => ones.push({ label, t0: r3(a), t1: r3(b), f0: fr(a), f1: fr(b) });
    function exportSheet(extra) {
      const V = VO();
      return Object.assign({
        short: 'short08', title: 'Why You Want to Do Everything but Do Nothing', fps: FPS, width: WIDTH, height: HEIGHT,
        frames: o.frames, duration: r3(o.frames / FPS), vo: V.source, provisional: !!V.provisional,
        clock: 'Short clock: t = 0 is the first frame = 0.000 s of short08 vo.wav; drawings on 2s (floor(t*12)), on 1s inside a ones window (floor(t*24))',
        note: 'frame = round(t*24). kind: cut = picture edit; foley = a sound to sync; sync = an action on a word; text = on-screen text in; music = a hit point. x = screen x of the source (0-1080) for panning. anchor = the word it hangs on.',
        cuts: cuts.slice().sort((a, b) => a.frame - b.frame),
        ones: ones.slice().sort((a, b) => a.f0 - b.f0),
        cues: cues.slice().sort((a, b) => a.t - b.t || a.id.localeCompare(b.id)),
      }, extra || {});
    }
    return { cue, cut, window1s, export: exportSheet, cues, cuts, ones };
  }
  const onesClock = W1 => t => { const f = Math.floor(t * FPS + 1e-6); return W1.some(w => f >= w.f0 && f < w.f1) ? fl24(t) : fl12(t); };

  // ------------------------------------------------------------------ stand-ins
  // A piece the page draws itself while a teammate's kit piece has not landed. Recorded; the renderer reports them.
  // standin(name) also returns true, so a page can write `KW.x ? KW.x(...) : (S08.standin('x'), drawMine(...))`.
  // frameStandins() lists the ones drawn in the current frame (the page prints them in the bottom chrome, so a board
  // panel says which of its pieces are not the kit's yet); clearFrame() starts a frame.
  const STANDINS = new Set(); let FRAME = new Set();
  const standin = name => { STANDINS.add(name); FRAME.add(name); return true; };
  const standinsUsed = () => [...STANDINS].sort();
  const frameStandins = () => [...FRAME];
  const clearFrame = () => { FRAME = new Set(); };

  // ------------------------------------------------------------------ boot
  function boot(o) {
    const canvas = document.getElementById('c'), g = canvas.getContext('2d');
    root.draw = function (mode, t) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#000'; g.fillRect(0, 0, WIDTH, HEIGHT);
      const fn = o.modes[mode]; if (!fn) throw new Error('S08: no mode ' + mode);
      clearFrame();
      g.save(); try { fn(fl24(+t || 0), g); } finally { g.restore(); }
    };
    (async () => {
      try { if (root.POPW && root.POPW.loadEp01Fonts) await root.POPW.loadEp01Fonts(); } catch (e) { console.warn('Ep01 fonts', e); }
      try { if (root.BDR) await root.BDR.fonts(); } catch (e) { console.warn('BDR fonts', e); }
      if (typeof document !== 'undefined') await document.fonts.ready;
      if (o.init) o.init();
      if (o.cues) root.CUES = o.cues();
      root.READY = true;
    })();
    return g;
  }

  const S08 = {
    FPS, WIDTH, HEIGHT, fl12, fl24, q12, q24, c12, fr, r3, clamp, lerp, smooth, easeOut, easeIn, D12, pt,
    VO, W, LINE, norm, useVO: V => { VOX = V; },
    expo, frameOfDrawing, poseLen, slipOf, probe, HOLD, PLAY, perform,
    camAt, applyCam, toFrame, cueSheet, onesClock, boot, standin, standinsUsed, frameStandins, clearFrame,
  };
  root.S08 = S08;
  if (typeof module !== 'undefined' && module.exports) module.exports = S08;
})(typeof window !== 'undefined' ? window : globalThis);
