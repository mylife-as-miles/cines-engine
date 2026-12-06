/* S01: shared helpers for Brain Dose Ep01 companion Short 01 ("Stop Saving the Good Stuff for Later").
 * Owner: the Short 01 director (Look). Adapted from ep01/src/ep01_common.js for a 1080x1920 9:16 frame.
 *
 * Conventions:
 *   - t is the Short's clock: seconds from its first frame (= 0.000 s of the Short's narration, when recorded).
 *   - Drawings on 2s: anything that moves steps on floor(t * 12); inside a declared 1s window it may step on
 *     floor(t * 24). Local clocks start on even frames (q12).
 *   - Every beat is a named time in the timing table (src/s01_timing.js, window.S01_TIMING): provisional = the PDF's
 *     timecodes; re-timed to Sound's words.json once the narration exists (tools/retime.js). Cues are data.
 *   - Deterministic: no Math.random, no Date, no performance.now. Seeds are constants.
 *   - Stand-ins (S01.standin) are never allowed in a delivery render (tools/render_short.js refuses them).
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
  const D12 = t => Math.floor(t * 12 + 1e-6);
  const pt = v => v ? (Array.isArray(v) ? { x: v[0], y: v[1] } : { x: v.x, y: v.y }) : null;

  // ------------------------------------------------------------------ rig (POPP) helpers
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
  const ctx4 = () => probeCtx || (probeCtx = Object.assign(document.createElement('canvas'), { width: 4, height: 4 }).getContext('2d'));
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

  // ------------------------------------------------------------------ cues (design/cues.json for Sound)
  function cueSheet(o) {
    const cues = [], ones = [], cuts = [];
    const cue = (id, t, kind, what, x) => cues.push(Object.assign({ id: 's01.' + id, t: r3(t), frame: fr(t), kind, what }, x || {}));
    const cut = (shot, t, what) => { cuts.push({ shot, t: r3(t), frame: fr(t), what }); cue('cut.' + shot, t, 'cut', what); };
    const window1s = (label, a, b, run) => ones.push({ label, a, b, run });
    const onesOf = (pose, t0, label) => {
      const slip = slipOf(pose, t0); let f = 0, run = null;
      for (const e of expo(pose)) {
        const a = f + (slip != null && f >= slip ? 1 : 0), b = a + e.frames + (slip != null && f + e.frames === slip ? 1 : 0);
        if (e.ones) { if (run && run.f1 === a) run.f1 = b; else { run = { f0: a, f1: b }; window1s(label, t0 + a / FPS, null, run); } }
        f += e.frames;
      }
    };
    const at = (pose, t0, d) => t0 + frameOfDrawing(pose, d) / FPS;
    function exportSheet(extra) {
      const W1 = ones.map(w => { const f0 = fr(w.a), f1 = w.run ? fr(w.a) + (w.run.f1 - w.run.f0) : fr(w.b); return { label: w.label, f0, f1 }; }).sort((a, b) => a.f0 - b.f0);
      const merged = [];
      for (const w of W1) { const L = merged[merged.length - 1]; if (L && w.f0 <= L.f1) { L.f1 = Math.max(L.f1, w.f1); if (!L.label.includes(w.label)) L.label += ' + ' + w.label; } else merged.push(Object.assign({}, w)); }
      const n = o.frames, inSpan = f => f >= 0 && f < n;
      const bad = cues.filter(c => !inSpan(c.frame)).map(c => c.id);
      if (bad.length) console.warn('S01: cues outside the Short', bad);
      return Object.assign({
        short: 'ep01-short01', title: 'Stop Saving the Good Stuff for Later', page: 'src/short01.html', mode: 'short01', fps: FPS,
        width: WIDTH, height: HEIGHT, f0: 0, f1: n, frames: n, t1: r3(n / FPS), timing: o.timing,
        clock: 'Short clock: t = 0 is the first frame (= 0.000 s of the Short\'s narration once recorded); drawings on 2s (floor(t*12)), on 1s inside a ones window (floor(t*24))',
        note: 'frames = round(t*24). kind foley = a sound to sync; sync = an action on a word; cut = picture edit. Every time comes from the timing table (beats), so the whole sheet re-times with the narration.',
        cuts: cuts.slice().sort((a, b) => a.frame - b.frame),
        ones: merged.map(w => ({ label: w.label, t0: r3(w.f0 / FPS), t1: r3(w.f1 / FPS), f0: w.f0, f1: w.f1 })),
        cues: cues.filter(c => inSpan(c.frame)).sort((a, b) => a.t - b.t || a.id.localeCompare(b.id)),
      }, extra || {});
    }
    return { cue, cut, window1s, onesOf, at, export: exportSheet };
  }
  function onesClock(exported) {
    const W1 = exported.ones || [];
    return t => { const f = Math.floor(t * FPS + 1e-6); return W1.some(w => f >= w.f0 && f < w.f1) ? fl24(t) : fl12(t); };
  }

  // ------------------------------------------------------------------ stand-ins (never in a final render)
  const STANDINS = new Set();
  function standin(g, name, x, y, w, h) {
    STANDINS.add(name);
    g.save(); g.strokeStyle = '#FF2BD6'; g.lineWidth = 4; g.setLineDash([]); g.strokeRect(x, y, w, h);
    g.beginPath(); g.rect(x, y, w, h); g.clip(); g.globalAlpha = 0.35; g.lineWidth = 3;
    for (let k = -h; k < w; k += 28) { g.moveTo(x + k, y + h); g.lineTo(x + k + h, y); }
    g.stroke(); g.restore();
  }
  const standinsUsed = () => [...STANDINS].sort();

  // ------------------------------------------------------------------ boot
  function boot(o) {
    const canvas = document.getElementById('c'), g = canvas.getContext('2d');
    root.draw = function (mode, t) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#000'; g.fillRect(0, 0, WIDTH, HEIGHT);
      const fn = o.modes[mode]; if (!fn) throw new Error('S01: no mode ' + mode);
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

  root.S01 = {
    FPS, WIDTH, HEIGHT, fl12, fl24, q12, q24, fr, r3, clamp, lerp, smooth, easeOut, easeIn, D12, pt,
    expo, frameOfDrawing, poseLen, slipOf, probe, ctx4, HOLD, PLAY, perform, cueSheet, onesClock, boot, standin, standinsUsed,
  };
})(typeof window !== 'undefined' ? window : globalThis);
