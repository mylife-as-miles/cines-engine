/*!
 * ep02_common.js: what every Episode 02 act page shares. Owner: the director. An act page never patches it: ask.
 * Loads after the kits and src/vo_timing.js; also runs in node (sync.js acts). Adapted from ep01/src/ep01_common.js
 * (same clock, camera, rig helpers, cue sheet, stand-ins); the narration is addressed by line id and script row.
 *
 *   EP.clock     FPS, fl12 / fl24 (floor to the 2s / 1s grid), q12 / q24 (round), c12 (ceil), fr (frame), r3,
 *                clamp, lerp, smooth, easeOut, easeIn, D12 (drawing index on 2s), even(f), ev(t) (t on an even frame)
 *   narration    EP.W(line, word, nth)      one word of line 'N09b' (exact match first, then prefix) -> {w, t0, t1, line, row}
 *                EP.LINE(id)                -> {id, row, kind, t0, t1, gap, gapKind, prov}
 *                EP.row(n)                  script row n (1-36) -> {n, lines, words, t0, t1, provisional}
 *                EP.say(ref, phrase, nth)   a phrase inside a line ('N09b') or a row (9) -> {t0, t1, words}
 *                                           (case, punctuation and apostrophes ignored; the last word is prefix-matched)
 *                EP.hold(id)                the silence after line id -> {t0, t1, s} (speech end to next speech start)
 *                EP.mid(a, b)               a cut mid-way between two times, on an even frame
 *                EP.cutAfter(id)            a cut mid-way through the silence after line id, on an even frame
 *   acts         EP.ACTS, EP.acts(VO) -> [{act, rows, page, mode, f0, f1, t0, t1, frames}]  (frames [f0, f1))
 *                EP.act(n), EP.inAct(n, t)
 *                EP.take()                  the final take (no narration), page 8's timings on the episode clock:
 *                                           {t0 (= "Lit"), syll: [7 starts], me, home, homeEnd, send, ticket, wordmark, end}
 *                EP.SONG                    the boat song's score: beat, syllables, offsets (the six-note figures use it too)
 *   cues         EP.cueSheet({act}) -> {cue, cut, window1s, onesOf, at, export}  export() = design/cues_act<n>.json
 *                EP.onesClock(sheet) -> t => fl24(t) inside a 1s window, fl12(t) outside
 *   rig          EP.expo(pose), EP.frameOfDrawing(pose, d), EP.poseLen(pose), EP.slipOf(pose, t0)
 *                EP.perform(entries, base) -> t => figure opts   entries: EP.HOLD(t0, pose, drawing, mod) / EP.PLAY(t0, pose, modOf)
 *                EP.probe(who, opts)        a figure on a 4x4 canvas (marks, hands, tips) through POPP.ep02.figure when it exists
 *   camera       EP.frameIn(px, py, z) (kept inside the 1920x1080 set), EP.camAt(t, keys, o)
 *   boot         EP.boot({modes: {name: drawFn(t, g)}, cues: () => sheet.export(), board: [...], init})
 *                fonts, window.draw, CUES, BOARD, READY
 *   stand-ins    EP.standin(g, name, x, y, w, h)  a hatched magenta box for a kit piece not delivered yet; recorded, and
 *                render_ep.js refuses a delivery part that drew one (EP.standinsUsed())
 *
 * Conventions (all act pages):
 *   - t is the episode clock: seconds from the first frame of the episode = 0.000 s of audio/vo/vo.wav. A page
 *     draws only its own act's frames [f0, f1) (design/acts.json); the episode is a frame-exact concat.
 *   - Drawings on 2s: anything that moves steps on floor(t * 12); inside a declared 1s window it may step on
 *     floor(t * 24). The 12 fps grid is global, so a local clock starts on an even frame (q12 / c12 anchors).
 *   - Every beat hangs on a word (EP.W / EP.say) or on a hold (EP.hold); every sync point is a cue; every 1s window is declared.
 *   - Deterministic: no Math.random, no Date, no performance.now. Seeds are constants.
 */
(function (root) {
  'use strict';
  const FPS = 24, WIDTH = 1920, HEIGHT = 1080;

  // ------------------------------------------------------------------ clock
  const fl12 = t => Math.floor(t * 12 + 1e-6) / 12, fl24 = t => Math.floor(t * 24 + 1e-6) / 24;
  const q12 = t => Math.round(t * 12) / 12, q24 = t => Math.round(t * 24) / 24, c12 = t => Math.ceil(t * 12 - 1e-6) / 12;
  const fr = t => Math.round(t * FPS), r3 = t => Math.round(t * 1000) / 1000, even = f => f - (((f % 2) + 2) % 2);
  const ev = t => even(Math.round(t * FPS)) / FPS;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const easeOut = u => { u = clamp(u, 0, 1); return 1 - (1 - u) * (1 - u); }, easeIn = u => { u = clamp(u, 0, 1); return u * u; };
  const D12 = t => Math.floor(t * 12 + 1e-6);
  const pt = v => v ? (Array.isArray(v) ? { x: v[0], y: v[1] } : { x: v.x, y: v.y }) : null;

  // ------------------------------------------------------------------ narration (src/vo_timing.js -> window.VO)
  let VOX = null;
  const vo = () => { const V = VOX || root.VO; if (!V) throw new Error('EP: src/vo_timing.js missing (node src/sync.js vo)'); return V; };
  const norm = s => String(s).toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]/g, '');
  function W(line, word, nth) {
    const ws = vo().words.filter(w => w.line === line), want = norm(word), n = nth || 1;
    if (!ws.length) throw new Error('EP: no line ' + line);
    const exact = ws.filter(w => norm(w.w) === want);
    if (exact.length >= n) return exact[n - 1];
    const pre = ws.filter(w => norm(w.w).startsWith(want));
    if (pre.length >= n) return pre[n - 1];
    throw new Error('EP: no word "' + word + '"' + (n > 1 ? ' (#' + n + ')' : '') + ' in ' + line);
  }
  const LINE = id => { const l = vo().lines.find(l => l.id === id); if (!l) throw new Error('EP: no line ' + id); return l; };
  const rowCache = {};
  function row(n) {
    const V = vo(), key = (V.source || '') + '|' + n;
    if (rowCache[key]) return rowCache[key];
    const lines = V.lines.filter(l => l.row === n), ids = new Set(lines.map(l => l.id));
    if (!lines.length) throw new Error('EP: row ' + n + ' has no narration in vo_timing.js');
    const words = V.words.filter(w => ids.has(w.line));
    return (rowCache[key] = { n, lines, words, t0: lines[0].t0, t1: lines[lines.length - 1].t1, provisional: lines.some(l => l.prov) });
  }
  function say(ref, phrase, nth) {
    const ws = typeof ref === 'number' ? row(ref).words : vo().words.filter(w => w.line === ref);
    if (!ws.length) throw new Error('EP: no narration for ' + ref);
    const want = String(phrase).split(/\s+/).map(norm).filter(Boolean);
    let k = 0;
    for (let i = 0; i + want.length <= ws.length; i++) {
      let ok = true;
      for (let j = 0; j < want.length && ok; j++) { const w = norm(ws[i + j].w); ok = j === want.length - 1 ? w.startsWith(want[j]) : w === want[j]; }
      if (ok && ++k === (nth || 1)) { const run = ws.slice(i, i + want.length); return { t0: run[0].t0, t1: run[run.length - 1].t1, words: run }; }
    }
    throw new Error('EP: no phrase "' + phrase + '" in ' + ref);
  }
  function hold(id) {
    const L = vo().lines, i = L.findIndex(l => l.id === id);
    if (i < 0) throw new Error('EP: no line ' + id);
    const t0 = L[i].t1, t1 = i + 1 < L.length ? L[i + 1].t0 : take().t0;
    return { t0, t1, s: r3(t1 - t0) };
  }
  const mid = (a, b) => even(Math.round(((a + b) / 2) * FPS)) / FPS;
  const cutAfter = id => { const h = hold(id); return mid(h.t0, h.t1); };

  // ------------------------------------------------------------------ the boat song and the final take
  // Score (script page 8): D major, 72 BPM. Offsets in beats from "Lit"; one beat = 60 / 72 s.
  const BEAT = 60 / 72;
  const SONG = {
    bpm: 72, beat: BEAT,
    syll: ['Lit', 'tle', 'boat', 'car', 'ry', 'me', 'home'],
    note: ['D4', 'E4', 'G4', 'A4', 'G4', 'E4', 'D4'],
    step: [0, 1, 3, 4, 3, 1, 0],                       // scale steps above D4, for a note's height on screen
    at: [0, 0.5, 1, 2, 2.5, 3, 4].map(b => b * BEAT),   // each syllable's start after "Lit" (s)
    len: [0.5, 0.5, 1, 0.5, 0.5, 1, 3].map(b => b * BEAT),
    six: 4 * BEAT,                                      // "Lit-tle boat, car-ry me" = 3.33 s; the seventh note is "home"
  };
  // The final take has no narration. It starts 1.6 s after the last narrated word (v4 retention cut: the old 08:07.0
  // floor would leave dead air once the narration was tightened).
  const TAKE_AT = 0, TAKE_LEN = 16.0;
  function take() {
    const L = vo().lines, last = L[L.length - 1];
    const t0 = ev(Math.max(TAKE_AT, last.t1 + 1.6));
    return { t0, syll: SONG.at.map(a => r3(t0 + a)), me: r3(t0 + 2.5), home: r3(t0 + SONG.at[6]), homeEnd: r3(t0 + SONG.at[6] + 2.5),
      send: t0 + 6.0, ticket: t0 + 9.0, wordmark: t0 + 14.0, end: t0 + TAKE_LEN, length: TAKE_LEN };
  }

  // ------------------------------------------------------------------ acts (design/acts.json is written from this)
  // A boundary between rows a and b sits mid-way through the silence between them, on an even frame. The last act
  // ends with the final take.
  const ACTS = [
    { act: 1, rows: [1, 2, 3, 4, 5, 6, 7], page: 'src/ep02_act1.html', mode: 'act1', end: { between: [7, 8] } },
    { act: 2, rows: [8, 9, 10, 11, 12], page: 'src/ep02_act2.html', mode: 'act2', end: { between: [12, 13] } },
    { act: 3, rows: [13, 14, 15, 16, 17, 18, 19, 20, 21], page: 'src/ep02_act3.html', mode: 'act3', end: { between: [21, 22] } },
    { act: 4, rows: [22, 23, 24, 25, 26, 27, 28, 29, 30, 31], page: 'src/ep02_act4.html', mode: 'act4', end: { between: [31, 32] } },
    { act: 5, rows: [32, 33, 34, 35, 36], page: 'src/ep02_act5.html', mode: 'act5', end: { take: true } },
  ];
  function boundaryF(rule) {
    if (rule.frame != null) return rule.frame;
    if (rule.between) { const a = row(rule.between[0]), b = row(rule.between[1]); return even(Math.round(((a.t1 + b.t0) / 2) * FPS)); }
    if (rule.take) return even(Math.round(take().end * FPS));
    throw new Error('EP: bad act rule');
  }
  function acts(V) {
    if (V) VOX = V;
    try {
      let f0 = 0; const out = [];
      for (const a of ACTS) { const f1 = boundaryF(a.end); out.push(Object.assign({}, a, { f0, f1, t0: r3(f0 / FPS), t1: r3(f1 / FPS), frames: f1 - f0 })); f0 = f1; }
      out.provisional = !!vo().provisional;
      out.take = take();
      return out;
    } finally { if (V) VOX = null; }
  }
  const act = n => { const a = acts().find(x => x.act === n); if (!a) throw new Error('EP: no act ' + n); return a; };
  const inAct = (n, t) => { const a = act(n), f = Math.floor(t * FPS + 1e-6); return f >= a.f0 && f < a.f1; };

  // ------------------------------------------------------------------ rig (POPP) helpers
  const EXPO = {};
  const expo = pose => EXPO[pose] || (EXPO[pose] = root.POPP.exposure(pose));
  const frameOfDrawing = (pose, d) => expo(pose).slice(0, d).reduce((a, e) => a + e.frames, 0);
  const poseLen = pose => expo(pose).reduce((a, e) => a + e.frames, 0);
  // After a pose's run of 1s, its next 2s drawing must start on an even frame. When the run is odd-length (e.g. one
  // o1 smear), the run's last drawing is held one frame more: returns that local frame (or null).
  const slipOf = (pose, t0) => {
    const f0 = Math.round(t0 * FPS); let f = 0, run = null;
    for (const e of expo(pose)) { if (e.ones) run = f + e.frames; else if (run != null) return (f0 + run) % 2 ? run : null; f += e.frames; }
    return null;
  };
  let probeCtx = null;
  const probe = (who, o) => {
    if (!probeCtx) probeCtx = (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(4, 4) : Object.assign(document.createElement('canvas'), { width: 4, height: 4 })).getContext('2d');
    const P = root.POPP;
    return (P.ep02 && P.ep02.figure ? P.ep02.figure : P.figure)(probeCtx, who, o);
  };
  // A performance: a list of holds and plays in time order. HOLD shows one drawing (follow-through off); PLAY runs a
  // pose from t0 on its own exposure (modOf(d) -> mod per drawing), with the parity slip above.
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
  // frameOn(px, py, z) centres set point (px, py) at zoom z; frameIn also keeps the frame inside the 1920x1080 set
  function frameIn(px, py, z) {
    const f = root.POPW && root.POPW.frameOn ? root.POPW.frameOn(px, py, z) : { x: WIDTH / 2 - px * z, y: HEIGHT / 2 - py * z, scale: z };
    return { x: clamp(f.x, WIDTH * (1 - z), 0), y: clamp(f.y, HEIGHT * (1 - z), 0), scale: z };
  }
  // keys: [{t, px, py, z, ease: 'smooth'|'out'|'in'|'linear'|'cut'}] (a key's ease shapes the move INTO it). The camera
  // steps on 2s (o.ones: on 1s) and holds before the first and after the last key.
  function camAt(t, keys, o) {
    o = o || {}; const tq = o.ones ? fl24(t) : fl12(t);
    let a = keys[0], b = null;
    for (let i = 0; i < keys.length; i++) { if (tq >= keys[i].t - 1e-6) { a = keys[i]; b = keys[i + 1] || null; } }
    if (tq < keys[0].t || !b || b.ease === 'cut') return frameIn(a.px, a.py, a.z);
    const u = (tq - a.t) / (b.t - a.t), e = b.ease === 'out' ? easeOut(u) : b.ease === 'in' ? easeIn(u) : b.ease === 'linear' ? clamp(u, 0, 1) : smooth(u);
    return frameIn(lerp(a.px, b.px, e), lerp(a.py, b.py, e), lerp(a.z, b.z, e));
  }

  // ------------------------------------------------------------------ cues (design/cues_act<n>.json for Sound)
  // cue(id, t, kind, what, extra): kind foley | sync | cut | camera | song. extra may carry x (screen x, for panning)
  // and anchor (the word or hold the beat hangs on). Ids are stable: a re-time moves a cue, a rename orphans its sound.
  function cueSheet(o) {
    const A = act(o.act), pre = 'a' + o.act + '.', cues = [], ones = [], cuts = [];
    const cue = (id, t, kind, what, x) => cues.push(Object.assign({ id: pre + id, t: r3(t), frame: fr(t), kind, what }, x || {}));
    const cut = (shot, t, what) => { cuts.push({ shot, t: r3(t), frame: fr(t), what }); cue('cut.' + shot, t, 'cut', what); };
    const window1s = (label, a, b, run) => ones.push({ label, a, b, run });
    const onesOf = (pose, t0, label) => {   // the runs of 1s keys in a performance, as EP.perform plays them (slip included)
      const slip = slipOf(pose, t0); let f = 0, run = null;
      for (const e of expo(pose)) {
        const a = f + (slip != null && f >= slip ? 1 : 0), b = a + e.frames + (slip != null && f + e.frames === slip ? 1 : 0);
        if (e.ones) { if (run && run.f1 === a) run.f1 = b; else { run = { f0: a, f1: b }; window1s(label, t0 + a / FPS, null, run); } }
        f += e.frames;
      }
    };
    const at = (pose, t0, d) => t0 + frameOfDrawing(pose, d) / FPS;
    function exportSheet(extra) {
      const W1 = ones.map(o => { const f0 = fr(o.a), f1 = o.run ? fr(o.a) + (o.run.f1 - o.run.f0) : fr(o.b); return { label: o.label, f0, f1 }; }).sort((a, b) => a.f0 - b.f0);
      const merged = [];
      for (const w of W1) { const L = merged[merged.length - 1]; if (L && w.f0 <= L.f1) { L.f1 = Math.max(L.f1, w.f1); if (!L.label.includes(w.label)) L.label += ' + ' + w.label; } else merged.push(Object.assign({}, w)); }
      const inSpan = f => f >= A.f0 && f < A.f1;
      const bad = cues.filter(c => !inSpan(c.frame)).map(c => c.id);
      if (bad.length) console.warn('EP: cues outside act ' + o.act + ' span', bad);
      const seen = new Set(), dup = [];
      for (const c of cues) { if (seen.has(c.id)) dup.push(c.id); seen.add(c.id); }
      if (dup.length) console.warn('EP: duplicate cue ids in act ' + o.act, dup);
      return Object.assign({
        episode: 'ep02', act: o.act, rows: A.rows, page: A.page, mode: A.mode, fps: FPS,
        f0: A.f0, f1: A.f1, t0: A.t0, t1: A.t1, frames: A.frames, vo: vo().source, provisional: !!vo().provisional,
        clock: 'episode clock: t = 0 is the first frame of the episode = 0.000 s of vo.wav; drawings on 2s (floor(t*12)), on 1s inside a ones window (floor(t*24))',
        note: 'frames are episode frames (round(t*24)); this act renders [f0, f1). kind foley = a sound to sync; sync = an action on a word; cut = picture edit; song = a sung or toned note; camera = a camera move.',
        cuts: cuts.slice().sort((a, b) => a.frame - b.frame),
        ones: merged.filter(w => w.f1 > A.f0 && w.f0 < A.f1).map(w => ({ label: w.label, t0: r3(w.f0 / FPS), t1: r3(w.f1 / FPS), f0: w.f0, f1: w.f1 })),
        cues: cues.filter(c => inSpan(c.frame)).sort((a, b) => a.t - b.t || a.id.localeCompare(b.id)),
      }, extra || {});
    }
    return { act: A, cue, cut, window1s, onesOf, at, export: exportSheet, _ones: ones };
  }
  // t -> the drawing time: on 1s inside a declared window, else on 2s (frames f with f0 <= f < f1)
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
  // o.board: [[id, t | () => t, label]] the act's board frames (one per shot, at its key drawing): window.BOARD
  function boot(o) {
    const canvas = document.getElementById('c'), g = canvas.getContext('2d');
    root.draw = function (mode, t) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#000'; g.fillRect(0, 0, WIDTH, HEIGHT);
      const fn = o.modes[mode]; if (!fn) throw new Error('EP: no mode ' + mode);
      g.save(); try { fn(fl24(+t || 0), g); } finally { g.restore(); }
    };
    (async () => {
      try { if (root.POPW && root.POPW.loadEp01Fonts) await root.POPW.loadEp01Fonts(); } catch (e) { console.warn('series fonts', e); }
      try { if (root.BDR) await root.BDR.fonts(); } catch (e) { console.warn('BDR fonts', e); }
      if (typeof document !== 'undefined') await document.fonts.ready;
      if (o.init) o.init();
      if (o.cues) root.CUES = o.cues();
      const B = typeof o.board === 'function' ? o.board() : o.board;
      if (B) root.BOARD = B.map(b => ({ id: b[0], t: r3(fl24(typeof b[1] === 'function' ? b[1]() : b[1])), label: b[2] || '' }));
      root.READY = true;
    })();
    return g;
  }

  const EP = {
    FPS, WIDTH, HEIGHT, fl12, fl24, q12, q24, c12, fr, r3, even, ev, clamp, lerp, smooth, easeOut, easeIn, D12, pt,
    W, LINE, row, say, hold, mid, cutAfter, norm, SONG, take,
    ACTS, acts, act, inAct,
    expo, frameOfDrawing, poseLen, slipOf, probe, HOLD, PLAY, perform,
    frameIn, camAt, cueSheet, onesClock, boot, standin, standinsUsed,
  };
  root.EP = EP;
  if (typeof module !== 'undefined' && module.exports) module.exports = EP;
})(typeof window !== 'undefined' ? window : globalThis);
