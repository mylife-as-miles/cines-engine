/* S02: shared helpers for Brain Dose Ep01 companion Short 02 ("The Illusion of Future You").
 * Owner: Look B. Adapted from short01/src/s01_common.js (itself from ep01/src/ep01_common.js) for a 1080x1920 frame.
 *
 * Conventions:
 *   - t is the Short's clock: seconds from its first frame (= 0.000 s of the Short's narration, once recorded).
 *   - Drawings on 2s: anything that moves steps on floor(t * 12); inside a declared 1s window it may step on
 *     floor(t * 24). Local clocks start on even frames (q12).
 *   - Every beat hangs on a phrase of the narration through S02.say(lineId, phrase): the timing table is
 *     window.S02_TIMING (src/s02_timing.js), provisional = the PDF's timecodes at ~152 WPM; once Sound's words.json
 *     exists the same table is rebuilt from it, and every beat, cue and cut moves with it.
 *   - Deterministic: no Math.random, no Date, no performance.now. Seeds are constants.
 *   - Stand-ins (S02.standin) are never allowed in a delivery render (tools/render_s02.js refuses them).
 */
(function (root) {
  'use strict';
  const FPS = 24, WIDTH = 1080, HEIGHT = 1920;
  const fl12 = t => Math.floor(t * 12 + 1e-6) / 12, fl24 = t => Math.floor(t * 24 + 1e-6) / 24;
  const q12 = t => Math.round(t * 12) / 12, q24 = t => Math.round(t * 24) / 24;
  const fr = t => Math.round(t * FPS), r3 = t => Math.round(t * 1000) / 1000;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const easeOut = u => { u = clamp(u, 0, 1); return 1 - (1 - u) * (1 - u); }, easeIn = u => { u = clamp(u, 0, 1); return u * u; };
  const dr = (t, t0) => Math.floor((t - t0) * 12 + 1e-6);   // drawings (on 2s) since t0
  const pt = v => v ? (Array.isArray(v) ? { x: v[0], y: v[1] } : { x: v.x, y: v.y }) : null;

  // ------------------------------------------------------------------ the narration: say(line, phrase [, k])
  const norm = w => w.toLowerCase().replace(/[‘’']/g, '').replace(/[^a-z0-9]/g, '');
  function say(id, phrase, k) {
    const T = root.S02_TIMING, ws = T.words.filter(w => w.line === id);
    if (!ws.length) throw new Error('S02.say: no line ' + id);
    if (phrase == null) return { t0: ws[0].t0, t1: ws[ws.length - 1].t1, words: ws };
    const p = phrase.split(/\s+/).map(norm).filter(Boolean); let hit = 0;
    for (let i = 0; i + p.length <= ws.length; i++) {
      if (p.every((x, j) => norm(ws[i + j].w) === x) && hit++ === (k || 0)) { const s = ws.slice(i, i + p.length); return { t0: s[0].t0, t1: s[s.length - 1].t1, words: s }; }
    }
    throw new Error(`S02.say: "${phrase}" not in ${id}`);
  }
  const line = id => { const l = root.S02_TIMING.lines.find(x => x.id === id); if (!l) throw new Error('S02.line: ' + id); return l; };

  // ------------------------------------------------------------------ rig (POPP) helpers
  const EXPO = {};
  const expo = pose => EXPO[pose] || (EXPO[pose] = root.POPP.exposure(pose));
  const frameOfDrawing = (pose, d) => expo(pose).slice(0, d).reduce((a, e) => a + e.frames, 0);
  const poseLen = pose => expo(pose).reduce((a, e) => a + e.frames, 0);
  const hasPose = name => !!(root.POPP && root.POPP._POSES && root.POPP._POSES[name]);
  let probeCtx = null;
  const ctx4 = () => probeCtx || (probeCtx = Object.assign(document.createElement('canvas'), { width: 4, height: 4 }).getContext('2d'));
  const probe = (who, o) => root.POPP.figure(ctx4(), who, o);
  // the drawing of a pose t s after it starts, on its own exposures (drawing index; holds the last)
  function drawingAt(pose, t) {
    const F = Math.floor(t * FPS + 1e-6); if (F < 0) return 0; let f = 0; const X = expo(pose);
    for (let i = 0; i < X.length; i++) { f += X[i].frames; if (F < f) return i; }
    return X.length - 1;
  }

  // ------------------------------------------------------------------ cues (design/cues.json for Sound)
  function cueSheet(o) {
    const cues = [], ones = [], cuts = [];
    const cue = (id, t, kind, what, x) => cues.push(Object.assign({ id: 's02.' + id, t: r3(t), frame: fr(t), kind, what }, x || {}));
    const cut = (shot, t, what) => { cuts.push({ shot, t: r3(t), frame: fr(t), what }); cue('cut.' + shot, t, 'cut', what); };
    const window1s = (label, a, b) => ones.push({ label, f0: fr(a), f1: fr(b) });
    function exportSheet(extra) {
      const W1 = ones.slice().sort((a, b) => a.f0 - b.f0), merged = [];
      for (const w of W1) { const L = merged[merged.length - 1]; if (L && w.f0 <= L.f1) { L.f1 = Math.max(L.f1, w.f1); if (!L.label.includes(w.label)) L.label += ' + ' + w.label; } else merged.push(Object.assign({}, w)); }
      const n = o.frames, inSpan = f => f >= 0 && f < n;
      const bad = cues.filter(c => !inSpan(c.frame)).map(c => c.id);
      if (bad.length) console.warn('S02: cues outside the Short', bad);
      return Object.assign({
        short: 'ep01-short02', title: 'The Illusion of Future You', page: 'src/short02.html', mode: 'short02', fps: FPS,
        width: WIDTH, height: HEIGHT, f0: 0, f1: n, frames: n, t1: r3(n / FPS), timing: o.timing,
        clock: 'Short clock: t = 0 is the first frame (= 0.000 s of the Short\'s narration once recorded); drawings on 2s (floor(t*12)), on 1s inside a ones window (floor(t*24))',
        note: 'frames = round(t*24). kind foley = a sound to sync; sync = an action on a word; amb = an ambience in/out; cut = picture edit. Every time comes from the narration timing (src/s02_timing.js) through the beats, so the whole sheet re-times with words.json.',
        cuts: cuts.slice().sort((a, b) => a.frame - b.frame),
        ones: merged.map(w => ({ label: w.label, t0: r3(w.f0 / FPS), t1: r3(w.f1 / FPS), f0: w.f0, f1: w.f1 })),
        cues: cues.filter(c => inSpan(c.frame)).sort((a, b) => a.t - b.t || a.id.localeCompare(b.id)),
      }, extra || {});
    }
    return { cue, cut, window1s, export: exportSheet };
  }

  // ------------------------------------------------------------------ stand-ins (never in a final render)
  // A stand-in is drawn as a rough version of the thing (so the board reads) with a magenta outline round it; the name
  // is recorded and a delivery render refuses the part.
  const STANDINS = new Set();
  function standin(g, name, x, y, w, h) {
    STANDINS.add(name);
    g.save(); g.strokeStyle = '#FF2BD6'; g.lineWidth = 3; g.setLineDash([10, 7]); g.strokeRect(x, y, w, h); g.restore();
  }
  const standinsUsed = () => [...STANDINS].sort();
  const standinsReset = () => STANDINS.clear();

  // ------------------------------------------------------------------ boot
  function boot(o) {
    const canvas = document.getElementById('c'), g = canvas.getContext('2d');
    root.draw = function (mode, t) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#000'; g.fillRect(0, 0, WIDTH, HEIGHT);
      const fn = o.modes[mode]; if (!fn) throw new Error('S02: no mode ' + mode);
      g.save(); try { fn(fl24(+t || 0), g); } finally { g.restore(); }
    };
    (async () => {
      try { if (root.POPW && root.POPW.loadEp01Fonts) await root.POPW.loadEp01Fonts(); } catch (e) { console.warn('Ep01 fonts', e); }
      try { if (root.BDR) await root.BDR.fonts(); } catch (e) { console.warn('BDR fonts', e); }
      await document.fonts.ready;
      if (o.init) o.init();
      if (o.cues) root.CUES = o.cues();
      root.READY = true;
    })();
    return g;
  }

  root.S02 = {
    FPS, WIDTH, HEIGHT, fl12, fl24, q12, q24, fr, r3, clamp, lerp, smooth, easeOut, easeIn, dr, pt, say, line,
    expo, frameOfDrawing, poseLen, hasPose, probe, ctx4, drawingAt, cueSheet, boot, standin, standinsUsed, standinsReset,
  };
})(typeof window !== 'undefined' ? window : globalThis);
