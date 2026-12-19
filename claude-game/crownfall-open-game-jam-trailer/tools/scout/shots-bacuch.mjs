// Production shots of My Legacy, the Bacúch edition: slow camera moves over the village, 1920x1080, 24 fps.
// Serve the git-ignored build first (no lock needed for that):
//   (cd "/home/user/crownfall/main game" && npx vite preview --outDir dist-bacuch --port 4290 --host 127.0.0.1 --strictPort)
// Then, holding the lock:
//   MOVES=valley flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/shots-bacuch.mjs
//
// The clock. Bacúch's own time (smoke, water, the residents' animation) runs only when the scene is drawn: held
// (__sk.hold), each __sk.turn(dt) draws one picture dt seconds later. Crownfall's side (the village store, the House
// clock, the residents' routes, the eagle) runs on performance.now, Date.now, timers and requestAnimationFrame. Under
// a real clock that side ran ~77 times too fast while a picture took 3 s. Here every page clock is virtual (init
// script below): after boot, each frame steps Crownfall's clock by exactly 1/24 s and draws one Bacúch picture of
// 1/24 s, so both sides keep the same time. The residents' movement per frame is measured to check it.
//
// The engine's own size: ?p_out (the canvas: 1920x1080 needs 2.07e6) and ?p_px (pixels drawn; the temporal pass
// builds the canvas from them). PX_SIZES tries several drawn sizes once ready and the run takes the largest that fits
// the frames left in its budget. Clean frames: Crownfall's House interface and Bacúch's own text hidden.
import { mkdir, access } from 'node:fs/promises';
import { resolve } from 'node:path';
import { chromium, GL_ARGS, BEST_PREFERENCES, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:4290/';
const PROFILE = process.env.BACUCH_PROFILE || 'mobil';
const MOVES = (process.env.MOVES || 'valley').split(',').filter(Boolean);
const BUDGET = +(process.env.BUDGET_S || 1110) * 1000;
const PX = process.env.PX || '0.8e6';
const PX_SIZES = (process.env.PX_SIZES || '').split(',').filter(Boolean).map((s) => s.split('x').map(Number));
const PREROLL = +(process.env.PREROLL || 10);
const USER_DIR = process.env.USER_DIR || '/tmp/claude-0/s/367461839752/scratchpad/bacuch-profile';
const FPS = 24, DT = 1 / FPS;
const began = Date.now();
const left = () => BUDGET - (Date.now() - began);
const log = newLog('shots-bacuch ' + MOVES.join(','));
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const exists = (file) => access(file).then(() => true, () => false);

function virtualClock() {
  const R = { now: performance.now.bind(performance), date: Date.now.bind(Date), raf: window.requestAnimationFrame.bind(window), caf: window.cancelAnimationFrame.bind(window),
    st: window.setTimeout.bind(window), ct: window.clearTimeout.bind(window), si: window.setInterval.bind(window), ci: window.clearInterval.bind(window) };
  const C = window.__clock = { virtual: false, vt: 0, vt0: 0, d0: 0, rafs: [], timers: [], id: 1e7, R };
  performance.now = () => (C.virtual ? C.vt : R.now());
  Date.now = () => (C.virtual ? Math.round(C.d0 + (C.vt - C.vt0)) : R.date());      // whole milliseconds, as the village store requires
  window.requestAnimationFrame = (cb) => { if (!C.virtual) return R.raf(cb); const id = ++C.id; C.rafs.push({ id, cb }); return id; };
  window.cancelAnimationFrame = (id) => { C.rafs = C.rafs.filter((entry) => entry.id !== id); R.caf(id); };
  window.setTimeout = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.st(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(0, +ms || 0) }); return id; };
  window.setInterval = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.si(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(1, +ms || 0), every: Math.max(1, +ms || 0) }); return id; };
  window.clearTimeout = window.clearInterval = (id) => { C.timers = C.timers.filter((entry) => entry.id !== id); R.ct(id); R.ci(id); };
  C.go = () => { C.vt = C.vt0 = R.now(); C.d0 = R.date(); C.virtual = true; };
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
}
// A fresh village every run (the store keeps its own time in localStorage), best Crownfall preferences, the profile.
function seed({ prefs, profile }) {
  try {
    if (!sessionStorage.getItem('scout.seeded')) {
      localStorage.clear();
      localStorage.setItem('crownfall.main-game.preferences', JSON.stringify(prefs));
      localStorage.setItem('crownfall.opening.seen', 'true');
      localStorage.setItem('crownfall.legacy.ealdholt-opening.seen.v1', 'true');
      localStorage.setItem('bacuch-nastavenia', JSON.stringify({ profil: profile }));
      sessionStorage.setItem('scout.seeded', '1');
    }
  } catch {}
}

// The moves. Positions are absolute; y given as [x, metres above the ground, z] and lifted on the land.
const lerp = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
const MOVE = {
  // (a) The whole valley with the castle: Bacúch's composed view 9, pushed in a tenth of the way and craned down.
  valley: { frames: 120, pose(u, land) {
    const p0 = [-10, land(-10, -120) + 70, -120], target = [-140, land(-140, -300), -300];
    const p = lerp(p0, target, 0.10 * u); p[1] -= 6 * u;
    return { pos: p, target, fov: 52 };
  } },
  // (b) Low through the market square (Crownfall's "lakeside" view): a slow truck along the fence, eye height.
  village: { frames: 96, pose(u, land) {
    const a = [-103.4, 1.8, -275.5], b = [-101.4, 1.8, -276.3], at = [-102.5, 1.35, -280];
    const e = lerp(a, b, u);
    return { pos: [e[0], land(e[0], e[2]) + e[1], e[2]], target: [at[0], land(at[0], at[2]) + at[1], at[2]], fov: 53 };
  } },
};

const context = await chromium.launchPersistentContext(USER_DIR, { headless: true, args: GL_ARGS, viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
const page = context.pages()[0] ?? await context.newPage();
page.setDefaultTimeout(180000);
watch(page, log);
await page.addInitScript(seed, { prefs: BEST_PREFERENCES, profile: PROFILE });
await page.addInitScript(virtualClock);

const HIDE = '#root * { visibility: hidden !important; } #root .ealdholt-world, #root .ealdholt-world * { visibility: visible !important; } #loader, #caption, #controls, #help, #keys, #foot, #shotName, #credits, #prof { visibility: hidden !important; } * { cursor: none !important; }';
/** One frame: Crownfall's clock 1/24 s on, the camera placed, one Bacúch picture of 1/24 s. */
const frame = (pose) => page.evaluate(({ pose, dt }) => {
  const C = window.__clock, R = C.R, t0 = R.now();
  C.step(dt * 1000);
  const cam = window.__sk.camera;
  if (pose) { cam.look(pose.pos, pose.target, pose.fov); cam.orbit = null; }
  window.__sk.turn(dt);
  return R.now() - t0;
}, { pose, dt: DT });
const settle = () => new Promise((r) => setTimeout(r, 30));
/** Where every resident stands ([x, z]) and Crownfall's hour, to see whether they keep the clock's pace. */
const residents = () => page.evaluate(() => ({ at: (window.ealdholt?.people ?? []).map((p) => p.state?.position ? [p.state.position[0], p.state.position[1]] : null), hour: window.SK?.clock?.time }));
function motion(a, b) {
  const d = [];
  for (let i = 0; i < Math.min(a.at.length, b.at.length); i++) if (a.at[i] && b.at[i]) d.push(Math.hypot(a.at[i][0] - b.at[i][0], a.at[i][1] - b.at[i][1]));
  const moving = d.filter((v) => v > 1e-4).sort((x, y) => x - y);
  return { moving: moving.length, median: moving.length ? +(moving[moving.length >> 1] * FPS).toFixed(2) : 0, max: moving.length ? +(moving[moving.length - 1] * FPS).toFixed(2) : 0 };
}

try {
  const url = `${BASE}bacuch/?p_out=2.2e6&p_px=${PX}`;
  const start = Date.now();
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  event('opened ' + url);
  let lastLine = '';
  for (;;) {
    const state = await page.evaluate(() => ({ ready: !!window.ealdholt || window.__sk?.ready === false,
      line: (document.querySelector('[class*="loading"]')?.innerText || '').replace(/\s+/g, ' ').slice(-60) })).catch(() => ({ ready: false, line: '(page busy)' }));
    if (state.ready) break;
    if (state.line !== lastLine) { event('loading: ' + state.line); lastLine = state.line; }
    if (left() < 300000) throw new Error('village not ready with 5 min of budget left; last: ' + state.line);
    await sleep(10000);
  }
  const ready = await page.evaluate(() => ({ sk: window.__sk?.ready, errors: window.__sk?.errors, profile: window.SK?.PROFILE?.key, px: window.SK?.PROFILE?.px, out: window.SK?.PROFILE?.out,
    residents: window.ealdholt?.people?.length, render: window.__sk?.engine?.size, canvas: [window.__sk?.ctx?.gl?.canvas?.width, window.__sk?.ctx?.gl?.canvas?.height] }));
  log.ready = { ...ready, seconds: (Date.now() - start) / 1000 };
  event(`village ready after ${((Date.now() - start) / 1000).toFixed(1)}s: ${JSON.stringify(ready)}`);
  await sleep(6000);
  await page.addStyleTag({ content: HIDE });
  await sleep(1500);
  await mkdir(resolve(OUT, 'legacy'), { recursive: true });
  await page.screenshot({ path: resolve(OUT, 'legacy', 'bacuch-clean-test.png') });
  event('clean-plate test still: out/capture/legacy/bacuch-clean-test.png (real time, interface hidden)');
  const hits = await questMentions(page); if (hits.length) { log.quest.push({ hits }); console.log('QUEST/VR:', JSON.stringify(hits)); }

  // From here on every clock is virtual and the scene is held: one picture per frame.
  await page.evaluate(() => { window.__sk.hold(true); window.__clock.go(); });
  /** The move's poses, computed in the page (the land's height is there). */
  const poses = async (name) => {
    const n = MOVE[name].frames;
    const src = MOVE[name].pose.toString();
    return page.evaluate(({ n, src, lerpSrc }) => {
      const lerp = eval(lerpSrc), land = (x, z) => window.SK.land.height(x, z);
      const pose = eval('(' + src.replace(/^pose/, 'function') + ')');
      return Array.from({ length: n }, (_, i) => pose(n > 1 ? i / (n - 1) : 0, land));
    }, { n, src, lerpSrc: lerp.toString() });
  };
  // What a picture costs at each drawn size (the canvas stays 1920x1080).
  const costAt = async (size) => {
    if (size) await page.evaluate(([w, h]) => { window.__sk.engine.resize(w, h); window.__sk.poke(true, true); }, size);
    await frame(null); const a = await frame(null); const b = await frame(null);
    return +((a + b) / 2000).toFixed(2);
  };
  log.cost = {};
  log.cost[JSON.stringify(ready.render)] = await costAt(null);
  for (const size of PX_SIZES) log.cost[JSON.stringify(size)] = await costAt(size);
  event('seconds per picture by drawn size: ' + JSON.stringify(log.cost));
  if (PX_SIZES.length) {
    // The largest size whose frames fit what is left (each frame also needs ~1.5 s to grab and save).
    const need = MOVES.reduce((n, m) => n + MOVE[m].frames + PREROLL, 0);
    const fits = Object.entries(log.cost).map(([k, s]) => [JSON.parse(k), s]).filter(([, s]) => (s + 1.6) * need * 1000 < left() - 60000).sort((a, b) => b[0][0] - a[0][0]);
    const chosen = fits[0]?.[0] ?? [...PX_SIZES].sort((a, b) => a[0] - b[0])[0];
    await page.evaluate(([w, h]) => { window.__sk.engine.resize(w, h); window.__sk.poke(true, true); }, chosen);
    log.chosen = chosen;
    event(`drawn size chosen: ${chosen.join('x')} for ${need} frames, ${(left() / 1000).toFixed(0)}s left`);
  }

  for (const name of MOVES) {
    const dir = resolve(OUT, 'legacy', `bacuch-${name}`);
    await mkdir(dir, { recursive: true });
    const list = await poses(name);
    // Pre-roll at the first pose: a cut (snap) then pictures until the light and the temporal pass settle.
    await page.evaluate((p) => { const cam = window.__sk.camera; cam.look(p.pos, p.target, p.fov); cam.orbit = null; window.__sk.poke(true, true); }, list[0]);
    const t0 = Date.now();
    for (let i = 0; i < PREROLL; i++) await frame(list[0]);
    event(`${name}: pre-roll ${PREROLL} pictures in ${((Date.now() - t0) / 1000).toFixed(0)}s; pose 0 ${JSON.stringify(list[0])}`);
    let before = await residents();
    const costs = [], motions = [];
    for (let i = 0; i < list.length; i++) {
      const file = resolve(dir, `f${String(i).padStart(5, '0')}.png`);
      const avg = costs.length ? costs.reduce((a, b) => a + b, 0) / costs.length : 6;
      if (left() < avg * 1000 + 20000) { event(`${name}: budget, stopped before frame ${i}`); log.stoppedAt = { name, i }; break; }
      const ms = await frame(list[i]);
      await settle();
      const g0 = Date.now();
      await page.screenshot({ path: file });
      const g = (Date.now() - g0) / 1000;
      costs.push(ms / 1000 + g);
      const now = await residents();
      const m = motion(before, now); motions.push(m); before = now;
      if (i % 12 === 0 || i === list.length - 1) event(`${name} f${i} picture ${(ms / 1000).toFixed(1)}s grab ${g.toFixed(1)}s residents ${JSON.stringify(m)} hour ${now.hour?.toFixed?.(4)}`);
    }
    const speeds = motions.map((m) => m.median).filter((v) => v > 0).sort((a, b) => a - b);
    log[name] = { frames: costs.length, secondsPerFrame: costs.length ? +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2) : null,
      residentsMedianSpeed: speeds[speeds.length >> 1] ?? 0, residentsMaxSpeed: Math.max(0, ...motions.map((m) => m.max)), movingResidents: motions[motions.length >> 1]?.moving };
    event(`${name}: ${JSON.stringify(log[name])}`);
  }
} catch (error) {
  event('ERROR ' + error.message.split('\n')[0]);
  await page.screenshot({ path: resolve(OUT, 'legacy', `bacuch-shots-error-${Date.now()}.png`) }).catch(() => {});
} finally {
  await context.close();
  await saveLog(log, resolve(OUT, 'logs', `shots-bacuch-${MOVES.join('-')}-${Date.now()}.json`));
  console.log('errors:', log.errors.length, log.errors.slice(0, 15));
}
