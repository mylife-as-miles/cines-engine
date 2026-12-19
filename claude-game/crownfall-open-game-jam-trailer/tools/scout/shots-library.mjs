// Production shots of the Chronicles: the Library entrance push, the nave dolly, a book taken down, the Atlas opening.
// 1920x1080, 24 fps, PNG sequences in out/capture/chronicles/<shot>/f%05d.png (encode with tools/scout/encode.sh).
//
//   SHOTS=entrance FROM=0 TO=163 flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/shots-library.mjs
//   SHOTS=nave,book ...   SHOTS=atlas ...
//
// entrance  The designed "full" push through the doors (6.8 s), each frame held with the entrance's own capture seam
//           (.ent[data-hold] = ms): drawn once at full resolution, deterministic. Real time between frames does not
//           matter. Frame k is the moment k/24 s. Clean: everything but the entrance is hidden (black behind it).
// nave      The walk on a virtual clock (every frame is 1/24 s of the hall's time) with the visitor placed each frame
//           through the DEV seam window.__hallChecks + 'crownfall:library-place': a slow dolly down the nave.
// book      The arrival pose (aimed at a book): E takes it down, then one leaf turned (ArrowRight), on the clock.
// atlas     The Atlas closed with its own replay button in real time, then opened again on the virtual clock.
// Frames that already exist are kept (resume by frame number). A run stops before its budget (BUDGET_S) runs out.
import { mkdir, writeFile, access } from 'node:fs/promises';
import { resolve } from 'node:path';
import { launch, seedStorage, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:5405/';
const SHOTS = (process.env.SHOTS || 'entrance').split(',');
const FROM = +(process.env.FROM || 0), TO = +(process.env.TO || 1e9);
const BUDGET = +(process.env.BUDGET_S || 1110) * 1000;
const FPS = 24, STEP = 1000 / FPS;
const began = Date.now();
const left = () => BUDGET - (Date.now() - began);
const log = newLog('shots-library ' + SHOTS.join(','));
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const exists = (file) => access(file).then(() => true, () => false);
const frameFile = (shot, i) => resolve(OUT, 'chronicles', shot, `f${String(i).padStart(5, '0')}.png`);

function virtualClock() {
  const R = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), caf: window.cancelAnimationFrame.bind(window),
    st: window.setTimeout.bind(window), ct: window.clearTimeout.bind(window), si: window.setInterval.bind(window), ci: window.clearInterval.bind(window) };
  const C = window.__clock = { virtual: false, vt: 0, vt0: 0, rafs: [], timers: [], id: 1e7, R };
  performance.now = () => (C.virtual ? C.vt : R.now());
  window.requestAnimationFrame = (cb) => { if (!C.virtual) return R.raf(cb); const id = ++C.id; C.rafs.push({ id, cb }); return id; };
  window.cancelAnimationFrame = (id) => { C.rafs = C.rafs.filter((entry) => entry.id !== id); R.caf(id); };
  window.setTimeout = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.st(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(0, +ms || 0) }); return id; };
  window.setInterval = (cb, ms = 0, ...a) => { if (!C.virtual || typeof cb !== 'function') return R.si(cb, ms, ...a); const id = ++C.id; C.timers.push({ id, cb, a, due: C.vt + Math.max(1, +ms || 0), every: Math.max(1, +ms || 0) }); return id; };
  window.clearTimeout = window.clearInterval = (id) => { C.timers = C.timers.filter((entry) => entry.id !== id); R.ct(id); R.ci(id); };
  C.go = () => { C.vt = C.vt0 = R.now(); C.virtual = true; };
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
  window.__skipDraws = false;
  for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
    const original = WebGL2RenderingContext.prototype[name];
    if (original) WebGL2RenderingContext.prototype[name] = function (...args) { if (!window.__skipDraws) return original.apply(this, args); };
  }
}

const browser = await launch();
const context = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
const page = await context.newPage();
page.setDefaultTimeout(180000);
watch(page, log);
await page.addInitScript(...seedStorage());
await page.addInitScript(virtualClock);

/** Steps the virtual clock `count` frames of `ms`; with `draw`, every frame is drawn. Returns the wall time taken (s). */
async function steps(count, draw, ms = STEP) {
  const t0 = Date.now();
  await page.evaluate(async ({ count, draw, ms }) => {
    const settle = () => new Promise((done) => { const st = window.__clock.R.st; st(() => st(done, 0), 0); });
    window.__skipDraws = !draw;
    for (let i = 0; i < count; i += 1) { window.__clock.step(ms); await settle(); }
    window.__skipDraws = false;
  }, { count, draw, ms });
  return (Date.now() - t0) / 1000;
}
const place = (pose) => page.evaluate((pose) => window.dispatchEvent(new CustomEvent('crownfall:library-place', { detail: pose })), pose);
/** Hides everything on the page but `selector`'s subtree: its ancestors' other children, and a black ground behind it. */
const isolate = (selector) => page.evaluate((selector) => {
  const el = document.querySelector(selector);
  if (!el) return false;
  for (let node = el; node && node !== document.documentElement; node = node.parentElement) {
    const parent = node.parentElement;
    if (!parent) break;
    for (const sibling of parent.children) if (sibling !== node && !['SCRIPT', 'STYLE', 'LINK', 'META'].includes(sibling.tagName)) sibling.style.setProperty('visibility', 'hidden', 'important');
    if (parent !== document.documentElement) parent.style.setProperty('background', '#000', 'important');
  }
  document.documentElement.style.setProperty('background', '#000', 'important');
  return true;
}, selector);
const NO_CURSOR = '*{cursor:none!important} :focus,:focus-visible{outline:none!important;box-shadow:none!important}';
const frameCost = {};
async function grab(shot, i, note = '') {
  const file = frameFile(shot, i);
  const t0 = Date.now();
  await page.screenshot({ path: file, timeout: 180000 });
  return (Date.now() - t0) / 1000;
}

async function boot() {
  const start = Date.now();
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await page.locator('.loading-screen').waitFor({ state: 'detached', timeout: 240000 });
  const phase = await page.locator('.menu-shell').getAttribute('data-opening-film');
  if (phase && phase !== 'closed') { await page.keyboard.press('Escape'); await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed'); }
  await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
  event(`menu ready after ${((Date.now() - start) / 1000).toFixed(1)}s`);
  await page.addStyleTag({ content: NO_CURSOR });
  await page.getByRole('tab', { name: 'Home', exact: true }).click();
  await page.locator('.home-grid').waitFor();
  const entered = Date.now();
  await page.locator('.home-tile[aria-label="Chronicles"]').click();
  await page.waitForSelector('.chronicles-stage[data-book-state="open"]', { timeout: 240000 });
  event(`atlas open after ${((Date.now() - entered) / 1000).toFixed(1)}s`);
}
async function prepareHall() {
  const door = page.locator('.chronicles-encyclopedia-open');
  await door.hover();
  for (let i = 0; i < 150; i++) {
    const s = await page.evaluate(async () => (await import('/src/chronicles/library/hall/index.ts')).hallStatus()).catch(() => 'unknown');
    if (s === 'ready' || s === 'failed' || s === 'unknown') { event('hall status ' + s); break; }
    await sleep(2000);
  }
  await page.mouse.move(5, 5);
  return door;
}
/** Through the doors at once (the entrance skipped), into the walk, chrome hidden, on the virtual clock. */
async function intoWalk() {
  const door = await prepareHall();
  await door.click();
  await page.locator('.ent').waitFor({ state: 'attached' });
  await sleep(1500);
  await page.keyboard.press('Enter');
  const walked = await page.locator('.enc-room[data-walk]').waitFor({ timeout: 240000 }).then(() => true, () => false);
  event('walk reached: ' + walked);
  if (!walked) throw new Error('walk not reached');
  await sleep(3000);
  await page.addStyleTag({ content: '.enc-room[data-walk] > :not(.lib-walk){visibility:hidden!important} .lib-walk > :not(.lib-walk-view){visibility:hidden!important} .lib-walk-view ~ *, .lib-walk-reticle, .lib-walk-tip, .lib-walk-hints, .lib-walk-place{visibility:hidden!important}' });
  await page.evaluate(() => { window.__hallChecks = true; window.__clock.go(); });
  event(`warm-up (no draws): ${(await steps(150, false, 1000 / 60)).toFixed(1)}s for 150 frames of 1/60 s`);
}
const hallCanvas = () => page.evaluate(() => { const c = document.querySelector('.lib-walk-view canvas, .enc-room canvas'); return c ? [c.width, c.height] : null; });

// ---------------------------------------------------------------- the shots
async function entrance() {
  const shot = 'library-entrance';
  await mkdir(resolve(OUT, 'chronicles', shot), { recursive: true });
  const door = await prepareHall();
  await page.addStyleTag({ content: '.ent-skip{visibility:hidden!important}' });
  await page.evaluate(() => {
    const grab = () => { const ent = document.querySelector('.ent'); if (ent && ent.dataset.hold === undefined) ent.dataset.hold = '0'; return !!ent; };
    if (!grab()) { const o = new MutationObserver(() => { if (grab()) o.disconnect(); }); o.observe(document.body, { childList: true, subtree: true }); }
  });
  await door.click();
  const ent = page.locator('.ent');
  await ent.waitFor({ state: 'attached' });
  const info = await ent.evaluate((el) => ({ renderer: el.dataset.renderer, style: el.dataset.style, timing: el.dataset.timing, quality: el.dataset.quality }));
  event('entrance ' + JSON.stringify(info));
  log.entrance = info;
  if (info.renderer !== 'webgl') throw new Error('entrance is not the WebGL hall');
  const total = info.timing.split(',').map(Number).reduce((a, b) => a + b, 0);
  const last = Math.min(TO, Math.floor((total - 1) * FPS / 1000));
  event(`entrance ${total} ms: frames ${FROM}..${last}`);
  const costs = [];
  for (let i = FROM; i <= last; i++) {
    if (await exists(frameFile(shot, i))) continue;
    const avg = costs.length ? costs.reduce((a, b) => a + b, 0) / costs.length : 8;
    if (left() < avg * 1000 + 30000) { event(`budget: stopped before frame ${i}`); log.stoppedAt = i; break; }
    await isolate('.ent');
    // (Frame 0 is asked for at 1 microsecond: the hold already stands at 0 and a moment already drawn is not drawn again.)
    const ms = i === 0 ? 0.001 : +(i * STEP).toFixed(3);
    const t0 = Date.now();
    await ent.evaluate((el, ms) => { delete el.dataset.travel; el.dataset.hold = String(ms); }, ms);
    await page.waitForFunction(() => document.querySelector('.ent')?.dataset.travel !== undefined, null, { timeout: 120000 });
    await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
    const drawn = (Date.now() - t0) / 1000;
    const g = await grab(shot, i);
    costs.push(drawn + g);
    if (i === FROM || i % 12 === 0 || i === last) {
      const state = await ent.evaluate((el) => ({ phase: el.dataset.phase, swing: el.dataset.swing, lit: el.dataset.lit, travel: el.dataset.travel }));
      event(`entrance f${i} @${ms}ms drawn ${drawn.toFixed(1)}s grab ${g.toFixed(1)}s ${JSON.stringify(state)}`);
    }
  }
  frameCost.entrance = costs.length ? +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2) : null;
  log.frames = { ...(log.frames || {}), entrance: costs.length };
  event(`entrance: ${costs.length} frames, ${frameCost.entrance}s per frame`);
  await ent.evaluate((el) => { delete el.dataset.hold; });
}

// The nave: from just inside the doors toward the rose window, under the chandeliers, rising a little.
const NAVE = { frames: +(process.env.NAVE_FRAMES || 108), from: { x: 0, z: -2.0, yaw: 0, pitch: 0.10, y: 0 }, to: { x: 0, z: -7.2, yaw: 0, pitch: 0.17, y: 0.3 } };
async function nave() {
  const shot = 'library-nave';
  await mkdir(resolve(OUT, 'chronicles', shot), { recursive: true });
  const N = NAVE.frames;
  const poseAt = (i) => { const u = N > 1 ? i / (N - 1) : 0; const o = {}; for (const k of Object.keys(NAVE.from)) o[k] = NAVE.from[k] + (NAVE.to[k] - NAVE.from[k]) * u; return o; };
  const first = Math.max(FROM, 0);
  // Pre-roll at the first pose: the eye's adaptation and the resolution settle (drawn frames at 1/24 s).
  await place(poseAt(first));
  await steps(48, false);
  const pre = await steps(3, true);
  event(`nave pre-roll: 3 drawn frames in ${pre.toFixed(1)}s, canvas ${JSON.stringify(await hallCanvas())}`);
  const costs = [];
  for (let i = first; i < Math.min(N, TO + 1); i++) {
    const avg = costs.length ? costs.reduce((a, b) => a + b, 0) / costs.length : 8;
    if (left() < avg * 1000 + 30000) { event(`budget: stopped before frame ${i}`); log.stoppedAt = i; break; }
    await place(poseAt(i));
    const drawn = await steps(1, true);
    const g = await grab(shot, i);
    costs.push(drawn + g);
    if (i === first || i % 12 === 0 || i === N - 1) event(`nave f${i} ${JSON.stringify(poseAt(i))} drawn ${drawn.toFixed(1)}s grab ${g.toFixed(1)}s canvas ${JSON.stringify(await hallCanvas())}`);
  }
  frameCost.nave = costs.length ? +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2) : null;
  log.frames = { ...(log.frames || {}), nave: costs.length };
  event(`nave: ${costs.length} frames, ${frameCost.nave}s per frame`);
}

// The book: E at frame 6, the leaf turned 1.1 s after the book is in the hands, 1.4 s more after that.
async function book() {
  const shot = 'library-book';
  await mkdir(resolve(OUT, 'chronicles', shot), { recursive: true });
  const arrival = await page.evaluate(() => null);
  await steps(48, false);
  await steps(3, true);
  const costs = [];
  let i = 0, holdingAt = -1, turnedAt = -1, end = 110;
  for (; i < end; i++) {
    const avg = costs.length ? costs.reduce((a, b) => a + b, 0) / costs.length : 8;
    if (left() < avg * 1000 + 20000) { event(`budget: stopped at frame ${i}`); log.stoppedAt = i; break; }
    if (i === 6) { await page.keyboard.press('KeyE'); event('book: E'); }
    if (holdingAt < 0 && i > 6 && await page.locator('.enc-room[data-holding]').count()) { holdingAt = i; event(`book: in the hands at frame ${i}`); }
    if (holdingAt >= 0 && turnedAt < 0 && i >= holdingAt + Math.round(1.1 * FPS)) { await page.keyboard.press('ArrowRight'); turnedAt = i; end = Math.min(end, i + Math.round(1.4 * FPS)); event(`book: leaf turned at frame ${i}`); }
    const drawn = await steps(1, true);
    const g = await grab(shot, i);
    costs.push(drawn + g);
    if (i % 12 === 0) event(`book f${i} drawn ${drawn.toFixed(1)}s grab ${g.toFixed(1)}s`);
  }
  frameCost.book = costs.length ? +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2) : null;
  log.frames = { ...(log.frames || {}), book: costs.length };
  log.book = { holdingAt, turnedAt, frames: i };
  event(`book: ${costs.length} frames, ${frameCost.book}s per frame, holding at ${holdingAt}, turned at ${turnedAt}`);
}

async function atlas() {
  const shot = 'chronicles-atlas';
  await mkdir(resolve(OUT, 'chronicles', shot), { recursive: true });
  // Close the book (real time), then hide everything but the Atlas's canvas.
  await page.evaluate(() => document.querySelector('.chronicles-book-replay')?.click());
  const closed = await page.waitForFunction(() => document.querySelector('.chronicles-stage')?.dataset.bookState === 'closed', null, { timeout: 180000 }).then(() => true, () => false);
  event('atlas closed: ' + closed);
  const canvasSel = '.chronicles-stage canvas';
  const box = await page.evaluate((sel) => { const c = document.querySelector(sel); const r = c?.getBoundingClientRect(); return c ? { w: c.width, h: c.height, box: [r.x, r.y, r.width, r.height] } : null; }, canvasSel);
  event('atlas canvas ' + JSON.stringify(box));
  await isolate(canvasSel);
  await page.evaluate(() => window.__clock.go());
  const pre = await steps(4, true);
  event(`atlas pre-roll 4 drawn frames ${pre.toFixed(1)}s`);
  const costs = [];
  let openAt = -1;
  const tail = Math.round(0.6 * FPS);
  for (let i = 0; i < 150; i++) {
    if (i === 3) { await page.evaluate(() => document.querySelector('.chronicles-book-replay')?.click()); event('atlas: opening'); }
    const drawn = await steps(1, true);
    const g = await grab(shot, i);
    costs.push(drawn + g);
    const state = await page.evaluate(() => { const s = document.querySelector('.chronicles-stage'); return { book: s?.dataset.bookState, progress: s?.dataset.bookProgress, settled: s?.dataset.cameraSettled }; });
    if (i % 12 === 0) event(`atlas f${i} drawn ${drawn.toFixed(1)}s grab ${g.toFixed(1)}s ${JSON.stringify(state)}`);
    if (i > 3 && openAt < 0 && state.book === 'open' && state.settled === 'true') { openAt = i; event(`atlas open and settled at frame ${i}`); }
    if (openAt >= 0 && i >= openAt + tail) break;
    if (left() < 30000) { event('budget: atlas stopped'); break; }
  }
  frameCost.atlas = +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2);
  log.frames = { ...(log.frames || {}), atlas: costs.length };
  event(`atlas: ${costs.length} frames, ${frameCost.atlas}s per frame, open at ${openAt}`);
}

try {
  await boot();
  for (const name of SHOTS) {
    if (name === 'entrance') await entrance();
    else if (name === 'atlas') await atlas();
    else if (name === 'nave' || name === 'book') {
      if (!(await page.evaluate(() => window.__hallChecks === true))) await intoWalk();
      if (name === 'nave') await nave(); else await book();
    }
  }
  const hits = await questMentions(page);
  if (hits.length) { log.quest.push({ hits }); console.log('QUEST/VR on screen:', JSON.stringify(hits)); }
} catch (error) {
  event('ERROR ' + error.message.slice(0, 300));
  await page.screenshot({ path: resolve(OUT, 'chronicles', `shots-error-${Date.now()}.png`) }).catch(() => {});
}
log.frameCost = frameCost;
await context.close();
await browser.close();
await saveLog(log, resolve(OUT, 'logs', `shots-library-${SHOTS.join('-')}-${Date.now()}.json`));
console.log('frame cost', JSON.stringify(frameCost));
console.log('errors:', log.errors.length, log.errors.slice(0, 15));
