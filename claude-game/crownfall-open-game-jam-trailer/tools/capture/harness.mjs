// Page-side capture harness for Crownfall's desktop match, injected with page.addInitScript before the game loads.
//
// Copied from the game repository's own virtual clock (main game/scripts/verify-cinematic-replay.mjs) and the
// sound log of films/brutal-gambit/tools/harness.mjs (branch origin/films/brutal-gambit), with these additions:
//   - a GPU-name option: WEBGL_debug_renderer_info can report a named desktop card instead of SwiftShader, so the
//     game does not treat the software renderer as integrated graphics (which caps textures at 2048 px on High and
//     Extra High: shared/play/battlefield-graphics.ts textureSizeCap / integratedGraphics);
//   - a seeded Math.random (options.seed, seeded again when the clock starts), so takes repeat;
//   - the combat trace stamped with game time, and a rig camera (installRigCamera) that can hold a pose for a shot.
// Nothing else of the game is changed: no source file is edited, the page is driven through its DEV hook.
//
// The clock: timers, animation frames, performance.now, Date.now and the audio clock advance only when the rig steps
// them (window.__clock.step(ms)), so every captured frame is exactly 1/fps of game time after the last, however long
// SwiftShader takes to draw it. window.__skipDraws turns WebGL draw calls into no-ops while the rig fast-forwards.
export function initScript(options) {
  const { prefs, gpuName, seed = 1858 } = options;
  localStorage.setItem('crownfall.main-game.preferences', JSON.stringify(prefs));
  localStorage.setItem('crownfall.opening.seen', 'true');
  // The engine's own record of each capture (globalThis.__crownfallCombatTrace), each entry stamped with the game
  // time it was written at (vt, seconds since the rig started the clock), so the edit can find every blow.
  const trace = [];
  const push = trace.push;
  trace.push = function (...items) {
    for (const item of items) if (item && typeof item === 'object') item.vt = window.__clock?.virtual ? +((window.__clock.vt - window.__clock.vt0) / 1000).toFixed(3) : -1;
    return push.apply(this, items);
  };
  window.__crownfallCombatTrace = trace;

  if (gpuName) {
    // Only the unmasked strings are reported differently; every real capability stays SwiftShader's.
    for (const proto of [WebGLRenderingContext.prototype, WebGL2RenderingContext.prototype]) {
      const real = proto.getParameter;
      proto.getParameter = function (name) {
        if (name === 0x9246) return gpuName;                 // UNMASKED_RENDERER_WEBGL
        if (name === 0x9245) return gpuName.split(' ')[0];   // UNMASKED_VENDOR_WEBGL
        return real.call(this, name);
      };
    }
  }

  // ---- the virtual clock
  const R = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), caf: window.cancelAnimationFrame.bind(window),
    st: window.setTimeout.bind(window), ct: window.clearTimeout.bind(window), si: window.setInterval.bind(window), ci: window.clearInterval.bind(window) };
  const C = window.__clock = { virtual: false, vt: 0, vt0: 0, rafs: [], timers: [], id: 1e7, R };
  performance.now = () => (C.virtual ? C.vt : R.now());
  const realDate = Date.now.bind(Date);
  Date.now = () => (C.virtual ? Math.round(C.dateBase + (C.vt - C.vt0)) : realDate());
  window.requestAnimationFrame = (cb) => { if (!C.virtual) return R.raf(cb); const id = ++C.id; C.rafs.push({ id, cb }); return id; };
  window.cancelAnimationFrame = (id) => { C.rafs = C.rafs.filter((entry) => entry.id !== id); R.caf(id); };
  window.setTimeout = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.st(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(0, +ms || 0) }); return id; };
  window.setInterval = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.si(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(1, +ms || 0), every: Math.max(1, +ms || 0) }); return id; };
  window.clearTimeout = window.clearInterval = (id) => { C.timers = C.timers.filter((entry) => entry.id !== id); R.ct(id); R.ci(id); };
  // Math.random is seeded (the game's sparks, shards, blood and textures draw on it) and seeded again when the clock
  // starts, so a game and a plan give the same fight effects on every run.
  let state = seed >>> 0;
  Math.random = () => { state = (state + 0x6D2B79F5) >>> 0; let t = state; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  C.go = () => { C.vt = C.vt0 = R.now(); C.dateBase = realDate(); state = seed >>> 0; C.virtual = true; };
  C.step = (ms) => {
    C.vt += ms;
    for (let guard = 0; guard < 5000; guard += 1) {
      const due = C.timers.filter((entry) => entry.due <= C.vt).sort((a, b) => a.due - b.due)[0];
      if (!due) break;
      if (due.every) due.due += due.every; else C.timers = C.timers.filter((entry) => entry !== due);
      try { due.cb(...due.a); } catch (error) { console.error('timer', error); }
    }
    const frames = C.rafs; C.rafs = [];
    for (const entry of frames) { try { entry.cb(C.vt); } catch (error) { console.error('raf', error); } }
  };
  const realTime = Object.getOwnPropertyDescriptor(BaseAudioContext.prototype, 'currentTime').get;
  const bases = new WeakMap();
  const ctxTime = (ctx) => {
    if (!C.virtual) return realTime.call(ctx);
    const run = (C.vt - C.vt0) / 1000;
    if (!bases.has(ctx)) bases.set(ctx, realTime.call(ctx) - run);
    return bases.get(ctx) + run;
  };
  Object.defineProperty(BaseAudioContext.prototype, 'currentTime', { configurable: true, get() { return ctxTime(this); } });

  // ---- drawing: skipped while the rig fast-forwards
  window.__skipDraws = false;
  for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
    const original = WebGL2RenderingContext.prototype[name];
    if (original) WebGL2RenderingContext.prototype[name] = function (...args) { if (!window.__skipDraws) return original.apply(this, args); };
  }

  // ---- the sound log (films/brutal-gambit/tools/harness.mjs): which file each sound came from, when it started, how
  // fast, how loud and where, so the edit can rebuild the game's own soundtrack from the clips after a silent capture.
  const urlOf = new WeakMap();
  window.__soundLog = [];
  const realFetch = window.fetch.bind(window);
  const bodyUrl = new WeakMap();
  window.fetch = async (input, init) => {
    const response = await realFetch(input, init);
    const url = typeof input === 'string' ? input : input.url;
    const original = response.arrayBuffer.bind(response);
    response.arrayBuffer = async () => { const buffer = await original(); bodyUrl.set(buffer, url); return buffer; };
    return response;
  };
  const decode = BaseAudioContext.prototype.decodeAudioData;
  BaseAudioContext.prototype.decodeAudioData = function (data, ok, bad) {
    const url = bodyUrl.get(data);
    const promise = decode.call(this, data);
    return promise.then((buffer) => { if (url) urlOf.set(buffer, url); ok?.(buffer); return buffer; }, (error) => { bad?.(error); throw error; });
  };
  const outs = new WeakMap();
  const connect = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (target, ...rest) { if (target instanceof AudioNode) { const list = outs.get(this) ?? []; list.push(target); outs.set(this, list); } return connect.call(this, target, ...rest); };
  const level = (node, seen = new Set()) => {
    if (seen.has(node)) return { gain: 0, pan: 0 };
    seen.add(node);
    if (node instanceof AudioDestinationNode) return { gain: 1, pan: 0 };
    let best = { gain: 0, pan: 0 };
    for (const next of outs.get(node) ?? []) {
      const down = level(next, seen);
      const own = node instanceof GainNode ? node.gain.value : 1;
      const pan = node instanceof StereoPannerNode ? node.pan.value : down.pan;
      const g = own * down.gain;
      if (g > best.gain) best = { gain: g, pan };
    }
    return best;
  };
  const start = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function (when = 0, offset = 0, duration) {
    try {
      const now = ctxTime(this.context);
      const at = (C.virtual ? (C.vt - C.vt0) / 1000 : -1) + Math.max(0, (when || now) - now);
      const route = level(this);
      window.__soundLog.push({ at, url: this.buffer ? urlOf.get(this.buffer) ?? null : null, offset, duration: duration ?? null, rate: this.playbackRate.value,
        loop: this.loop, gain: route.gain, pan: route.pan, length: this.buffer?.duration ?? 0, virtual: C.virtual });
    } catch { /* logging never breaks a sound */ }
    return start.call(this, when, offset, duration);
  };
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function (...args) { window.__soundLog.push({ at: C.virtual ? (C.vt - C.vt0) / 1000 : -1, media: this.currentSrc || this.src, time: this.currentTime, volume: this.volume, loop: this.loop }); return play.apply(this, args); };
}

/**
 * Installed once the match engine exists (window.__crownfallMatchEngine, set in DEV by MatchExperience.tsx): a camera
 * the rig can hold for a shot. The engine's own cameras (the duel shot, the claim, a summon's beats, the checkmate)
 * run exactly as in play; when window.__rigCam is set, its pose is written over theirs after the orbit controls
 * update, each frame, and the hall confinement is skipped for that frame. Nothing about the fight's timing changes:
 * the engine still believes its own camera is in charge. Pass a pose { position, target, fov?, focus?, shake? }.
 */
export function installRigCamera() {
  const e = window.__crownfallMatchEngine;
  if (!e || e.__rigCamera) return !!e;
  const controls = e.controls, camera = e.camera;
  const update = controls.update.bind(controls);
  controls.update = function (...args) {
    const result = update(...args);
    const c = window.__rigCam;
    if (c) {
      camera.position.set(c.position[0], c.position[1], c.position[2]);
      controls.target.set(c.target[0], c.target[1], c.target[2]);
      camera.up.set(0, 1, 0);
      camera.lookAt(controls.target);
      if (c.fov && Math.abs(camera.fov - c.fov) > 1e-4) { camera.fov = c.fov; camera.updateProjectionMatrix(); }
      if (c.focus) e.postfx?.setCinematic?.(true, c.focus);
      if (c.shake === false) e.shake?.offset?.set?.(0, 0, 0);
    }
    return result;
  };
  const confine = e.confineCamera.bind(e);
  e.confineCamera = function () { if (!window.__rigCam) confine(); };
  e.__rigCamera = true;
  return true;
}
