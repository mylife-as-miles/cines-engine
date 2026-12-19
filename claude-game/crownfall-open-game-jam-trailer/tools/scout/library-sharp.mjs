// Sharp stills of the Chronicles Library hall: tests the two capture seams a trailer recording would use.
//   1. The entrance, held moment by moment (.ent[data-hold] = ms): each held frame is drawn once at full resolution.
//   2. The walk, on a virtual clock (copied from main game/scripts/verify-cinematic-replay.mjs): every frame "takes"
//      16.7 ms, so the hall's dynamic resolution climbs back to full instead of sinking to 0.35 on software WebGL;
//      the visitor is stood at chosen poses with the DEV seam window.__hallChecks + 'crownfall:library-place'.
// Clean plates: the entrance hint and the walk's bar, lists, reticle and key hints are hidden with CSS.
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/library-sharp.mjs
import { resolve } from 'node:path';
import { launch, seedStorage, shot, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:5405/';
const log = newLog('library-sharp');
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const STEP = 1000 / 60;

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

/** Steps the virtual clock `count` frames; with `draw`, every frame is drawn. Returns the wall time taken. */
async function steps(count, draw) {
  const began = Date.now();
  await page.evaluate(async ({ count, draw, step }) => {
    const settle = () => new Promise((done) => { const st = window.__clock.R.st; st(() => st(done, 0), 0); });
    window.__skipDraws = !draw;
    for (let i = 0; i < count; i += 1) { window.__clock.step(step); await settle(); }
    window.__skipDraws = false;
  }, { count, draw, step: STEP });
  return (Date.now() - began) / 1000;
}
const place = (pose) => page.evaluate((pose) => window.dispatchEvent(new CustomEvent('crownfall:library-place', { detail: pose })), pose);

try {
  const start = Date.now();
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await page.locator('.loading-screen').waitFor({ state: 'detached', timeout: 240000 });
  const phase = await page.locator('.menu-shell').getAttribute('data-opening-film');
  if (phase && phase !== 'closed') { await page.keyboard.press('Escape'); await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed'); }
  await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
  event(`menu ready after ${((Date.now() - start) / 1000).toFixed(1)}s`);
  await page.getByRole('tab', { name: 'Home', exact: true }).click();
  await page.locator('.home-grid').waitFor();
  const entered = Date.now();
  await page.locator('.home-tile[aria-label="Chronicles"]').click();
  await page.waitForSelector('.chronicles-stage[data-book-state="open"]', { timeout: 240000 });
  event(`atlas open after ${((Date.now() - entered) / 1000).toFixed(1)}s`);

  // The hall, prepared as a player's hover prepares it.
  const door = page.locator('.chronicles-encyclopedia-open');
  await door.hover();
  for (let i = 0; i < 120; i++) {
    const s = await page.evaluate(async () => (await import('/src/chronicles/library/hall/index.ts')).hallStatus()).catch((e) => 'unknown');
    if (s === 'ready' || s === 'failed' || s === 'unknown') { event('hall status ' + s); break; }
    await sleep(2000);
  }
  await page.addStyleTag({ content: '.ent-skip{visibility:hidden!important}' });
  // Hold the entrance from its first frame.
  await page.evaluate(() => {
    const grab = () => { const ent = document.querySelector('.ent'); if (ent && ent.dataset.hold === undefined) ent.dataset.hold = '0'; return !!ent; };
    if (!grab()) { const o = new MutationObserver(() => { if (grab()) o.disconnect(); }); o.observe(document.body, { childList: true, subtree: true }); }
  });
  await door.click();
  const ent = page.locator('.ent');
  await ent.waitFor({ state: 'attached' });
  const info = await ent.evaluate((el) => ({ renderer: el.dataset.renderer, style: el.dataset.style, timing: el.dataset.timing }));
  event('entrance ' + JSON.stringify(info));
  log.entrance = info;
  const phases = (info.timing || '700,1100,1500,700').split(',').map(Number);
  const total = phases.reduce((a, b) => a + b, 0);
  const holds = process.env.SHARP_ENTRANCE === '0' ? [] : [0.04, 0.2, 0.32, 0.45, 0.58, 0.72, 0.86, 0.97].map((f) => Math.round(f * total));
  for (const ms of info.renderer === 'webgl' ? holds : []) {
    const began = Date.now();
    await ent.evaluate((el, ms) => { delete el.dataset.travel; el.dataset.hold = String(ms); }, ms);
    await page.waitForFunction(() => document.querySelector('.ent')?.dataset.travel !== undefined, null, { timeout: 120000 });
    await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
    const drawn = (Date.now() - began) / 1000;
    const state = await ent.evaluate((el) => ({ swing: el.dataset.swing, lit: el.dataset.lit, travel: el.dataset.travel, frameMs: el.dataset.frameMs }));
    await shot(page, 'chronicles', `sharp-22-entrance-held-${String(ms).padStart(4, '0')}`, log, `entrance held at ${ms} of ${total} ms, full resolution (drawn in ${drawn.toFixed(1)}s) ${JSON.stringify(state)}`);
  }
  // Let it finish in real time and hand over to the walk (or go straight in: any key skips the entrance).
  await ent.evaluate((el) => { delete el.dataset.hold; });
  if (!holds.length) { await sleep(1500); await page.keyboard.press('Enter'); }
  const walked = await page.locator('.enc-room[data-walk]').waitFor({ timeout: 240000 }).then(() => true, () => false);
  event('walk reached: ' + walked);
  if (!walked) throw new Error('walk not reached');
  await sleep(3000);

  // The walk on the virtual clock, without its chrome.
  await page.addStyleTag({ content: '.enc-room[data-walk] > :not(.lib-walk){visibility:hidden!important} .lib-walk > :not(.lib-walk-view){visibility:hidden!important} .lib-walk-view ~ *, .lib-walk-reticle, .lib-walk-tip, .lib-walk-hints, .lib-walk-place{visibility:hidden!important}' });
  await page.evaluate(() => { window.__hallChecks = true; window.__clock.go(); });
  event(`warm-up (no draws): ${(await steps(150, false)).toFixed(1)}s for 150 frames`);
  // A book taken down first: the arrival pose aims at one (its card reads E TAKE THE BOOK).
  if (process.env.SHARP_BOOK !== '0') {
    await page.keyboard.press('KeyE');
    let holding = false;
    for (let i = 0; i < 20 && !holding; i++) { await steps(15, false); holding = await page.locator('.enc-room[data-holding]').count() > 0; }
    event('book in hand: ' + holding);
    if (holding) {
      await steps(150, false);
      await steps(4, true);
      await shot(page, 'chronicles', 'sharp-26-book-in-hand', log, 'virtual clock: a book taken down, full resolution');
      await page.keyboard.press('ArrowRight');
      await steps(120, false);
      await steps(4, true);
      await shot(page, 'chronicles', 'sharp-27-book-page', log, 'virtual clock: a leaf turned');
      await page.keyboard.press('Escape');
      await steps(120, false);
      event('book put back: ' + !(await page.locator('.enc-room[data-holding]').count()));
    }
  }
  if (process.env.SHARP_VISTAS !== '0') {
  const vistas = [
      ['nave-from-doors', { x: 0, z: -1.8, yaw: 0, pitch: 0.06 }],
      ['nave-chandeliers', { x: 0, z: -5.5, yaw: 0, pitch: 0.3 }],
      ['bay-three-quarter', { x: -2.6, z: -6.0, yaw: -0.75, pitch: 0.12 }],
      ['back-to-the-doors', { x: 0, z: -24.5, yaw: Math.PI, pitch: 0.05 }],
    ];
    for (const [name, pose] of vistas) {
      await place(pose);
      const quiet = await steps(40, false);
      const drawn = await steps(4, true);
      await shot(page, 'chronicles', `sharp-23-hall-${name}`, log, `virtual clock, pose ${JSON.stringify(pose)}, 4 drawn frames in ${drawn.toFixed(1)}s (40 undrawn in ${quiet.toFixed(1)}s)`);
      log.events.push(`frame cost ${name}: ${(drawn / 4).toFixed(2)}s per drawn frame`);
    }
    await quest(page);
  }
} catch (error) {
  event('ERROR ' + error.message.slice(0, 300));
  await shot(page, 'chronicles', 'sharp-99-error', log, 'error state').catch(() => {});
}

async function quest() {
  const hits = await questMentions(page);
  if (hits.length) { log.quest.push({ name: 'library', hits }); console.log('QUEST/VR on screen:', JSON.stringify(hits)); }
}

await context.close();
await browser.close();
await saveLog(log, resolve(OUT, 'logs', 'library-sharp.json'));
console.log('events:', log.events.filter((e) => e.startsWith('frame cost')).join(' | '));
console.log('errors:', log.errors.length, log.errors.slice(0, 15));
