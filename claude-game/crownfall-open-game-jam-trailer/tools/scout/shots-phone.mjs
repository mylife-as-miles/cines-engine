// Production shots on a phone: Pixel 7 in landscape, at the device's own size and pixel ratio (Playwright's named
// device; deviceScaleFactor not overridden). The screenshot is the phone's whole screen, 2265x945.
//   1. pixel-7-menu-clean.png: the menu (Play), keyboard hints and focus outlines hidden, for a phone-frame composite.
//   2. mobile/phone-capture/f%05d.png: a Local Duel on Setting 1 Eclipse, 1. e4 d5 2. exd5, the capture filmed with
//      the match's interface on (that is the point of the shot), 24 fps on a virtual clock.
//
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/shots-phone.mjs
//
// On a phone the desktop game runs in a scaled iframe (MobileLandscape.tsx); its DEV hook window.__crownfallMatchEngine
// lives in that frame. The page clock there is the rig's (tools/capture/harness.mjs: timers, frames, performance.now,
// Date.now and the audio clock advance only when stepped). Each 1/24-s frame is three steps of 1/72 s, only the last
// drawn: the phone's dynamic resolution (shared/play/handheld-graphics.ts) aims at 60 fps and would cut the picture
// to 78% at a steady 24.
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { launch, devices, BEST_PREFERENCES, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';
import { initScript } from '../capture/harness.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:5405/';
const BUDGET = +(process.env.BUDGET_S || 1110) * 1000;
const FRAMES = +(process.env.FRAMES || 108), LEAD = +(process.env.LEAD || 8);
const MOVES = (process.env.MOVES || 'e2e4,d7d5').split(',');
const CAPTURE = process.env.CAPTURE || 'e4d5';
const SKIP_MENU = process.env.SKIP_MENU === '1';
const began = Date.now();
const left = () => BUDGET - (Date.now() - began);
const log = newLog('shots-phone');
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const deviceName = 'Pixel 7 landscape';
const device = devices[deviceName];
const browser = await launch();
const context = await browser.newContext({ ...device, reducedMotion: 'no-preference' });
const page = await context.newPage();
page.setDefaultTimeout(180000);
watch(page, log);
const prefs = { ...BEST_PREFERENCES, showHints: false, subtitles: true, violence: 'cinematic' };
await page.addInitScript(initScript, { prefs, gpuName: null, seed: 1858 });
const CLEAN = ':focus,:focus-visible{outline:none!important} *{cursor:none!important} .controller-hints,.shoulder-button{visibility:hidden!important}';

try {
  const start = Date.now();
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  const display = page.locator('iframe[data-crownfall-desktop]');
  await display.waitFor({ state: 'attached' });
  const game = await (await display.elementHandle()).contentFrame();
  await game.locator('.menu-shell').waitFor({ state: 'attached' });
  const tap = async (locator) => {
    await locator.waitFor();
    const { x, y } = await locator.evaluate((el) => {
      const rect = el.getBoundingClientRect(), frame = window.frameElement.getBoundingClientRect();
      return { x: frame.left + (rect.left + rect.width / 2) * frame.width / innerWidth, y: frame.top + (rect.top + rect.height / 2) * frame.height / innerHeight };
    });
    await page.touchscreen.tap(x, y);
    await unscroll();
  };
  const unscroll = async () => {
    for (const target of [page, game]) await target.evaluate(() => { if (scrollX || scrollY) window.scrollTo(0, 0); document.scrollingElement.scrollLeft = 0; for (const e of document.querySelectorAll('body *')) if (e.scrollLeft > 0) e.scrollLeft = 0; }).catch(() => {});
  };
  await game.locator('.loading-screen').waitFor({ state: 'detached', timeout: 300000 });
  const phase = await game.locator('.menu-shell').getAttribute('data-opening-film');
  if (phase && phase !== 'closed') { await page.keyboard.press('Escape'); await game.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed'); }
  await game.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
  event(`menu ready after ${((Date.now() - start) / 1000).toFixed(1)}s`);
  await game.addStyleTag({ content: CLEAN });
  await page.addStyleTag({ content: ':focus,:focus-visible{outline:none!important}' });
  await mkdir(resolve(OUT, 'mobile'), { recursive: true });
  if (!SKIP_MENU) {
    await sleep(9000);
    await unscroll();
    await page.screenshot({ path: resolve(OUT, 'mobile', 'pixel-7-menu-clean.png') });
    event('still: mobile/pixel-7-menu-clean.png');
    const hits = await questMentions(game); if (hits.length) { log.quest.push({ name: 'menu', hits }); console.log('QUEST/VR:', JSON.stringify(hits)); }
  }

  await tap(game.getByRole('button', { name: 'Local Duel', exact: true }));
  const setting = game.getByRole('button', { name: /Setting 1 Eclipse/ });
  await setting.waitFor();
  await sleep(1500);
  await tap(setting);
  const begin = Date.now();
  await tap(game.getByRole('button', { name: 'Start match', exact: true }));
  await game.waitForFunction(() => { const m = document.querySelector('.match-experience'); return m && (m.getAttribute('data-match-ready') === 'true' || (m.getAttribute('data-match-opening') ?? 'none') !== 'none'); }, undefined, { timeout: 900000, polling: 1000 });
  await game.evaluate(() => window.__crownfallMatchEngine?.skipMatchOpening?.());
  await game.locator('.match-experience[data-match-ready="true"]').waitFor({ timeout: 900000 });
  event(`match ready after ${((Date.now() - begin) / 1000).toFixed(1)}s`);
  await sleep(2000);
  const setup = await game.evaluate(() => {
    const e = window.__crownfallMatchEngine;
    e.autoAdjusted = true;
    e.darkFrameChecks = Math.max(e.darkFrameChecks ?? 0, 5);
    // Draws are skipped only inside the main view's own render while stepping between drawn frames.
    const gate = (owner) => { if (!owner || owner.__rigGate) return; const render = owner.render.bind(owner); owner.render = (...a) => { window.__inMain = true; try { return render(...a); } finally { window.__inMain = false; } }; owner.__rigGate = true; };
    gate(e.postfx); gate(e.battlefieldRenderer); if (!e.postfx && !e.battlefieldRenderer) gate(e.renderer);
    const proto = WebGL2RenderingContext.prototype;
    for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
      const hooked = proto[name];
      proto[name] = function (...args) { if (window.__skipDraws && !window.__inMain) { const s = window.__skipDraws; window.__skipDraws = false; try { return hooked.apply(this, args); } finally { window.__skipDraws = s; } } return hooked.apply(this, args); };
    }
    const canvas = document.querySelector('canvas[aria-label="Crownfall chessboard"]');
    return { preset: e.preset, look: !!e.battlefieldRenderer, setting: window.__crownfallLook?.setting ?? null, pixelRatio: e.renderer.getPixelRatio(), buffer: canvas ? [canvas.width, canvas.height] : null,
      safeMode: e.safeMode, fallbackStage: e.fallbackStage, mode: document.querySelector('.match-experience')?.dataset.matchMode };
  });
  log.setup = setup;
  event('match setup ' + JSON.stringify(setup));
  await game.evaluate(() => window.__clock.go());

  /** Steps the frame's clock: `count` output frames of 1/24 s, each 3 steps of 1/72 s, only the last drawn when `draw`. */
  const advance = (count, draw, stopAt = null) => game.evaluate(async ({ count, draw, stopAt }) => {
    const C = window.__clock, e = window.__crownfallMatchEngine;
    const flush = () => new Promise((r) => C.R.st(() => C.R.st(r, 0), 0));
    const read = () => { const s = e.controller.getSnapshot(); return { plies: s.sanList.length, busy: !!s.busy }; };
    const t0 = C.R.now();
    let done = 0;
    for (let i = 0; i < count; i++) {
      for (let k = 0; k < 3; k++) { window.__skipDraws = !(draw && k === 2); C.step(1000 / 72); await flush(); }
      done++;
      if (stopAt !== null) { const s = read(); if (s.plies >= stopAt && !s.busy) break; }
    }
    window.__skipDraws = false;
    return { done, ms: C.R.now() - t0, state: read(), vt: (C.vt - C.vt0) / 1000 };
  }, { count, draw, stopAt });
  const move = (uci) => game.evaluate((m) => { void window.__crownfallMatchEngine.controller.tryMove(m.slice(0, 2), m.slice(2, 4)); return true; }, uci);

  await advance(24, false);
  for (const [n, uci] of MOVES.entries()) {
    await move(uci);
    const r = await advance(24 * 40, false, n + 1);
    event(`ply ${n + 1} ${uci}: settled after ${(r.done / 24).toFixed(2)}s of game time (${(r.ms / 1000).toFixed(0)}s) ${JSON.stringify(r.state)}`);
    await advance(Math.round(0.8 * 24), false);
  }
  // The capture, filmed from LEAD frames before the move.
  const dir = resolve(OUT, 'mobile', 'phone-capture');
  await mkdir(dir, { recursive: true });
  const costs = [];
  for (let i = 0; i < FRAMES; i++) {
    const avg = costs.length ? costs.reduce((a, b) => a + b, 0) / costs.length : 10;
    if (left() < avg * 1000 + 20000) { event(`budget: stopped before frame ${i}`); log.stoppedAt = i; break; }
    if (i === LEAD) { await move(CAPTURE); event(`capture ${CAPTURE} played at frame ${i}`); }
    const r = await advance(1, true);
    await unscroll();
    const g0 = Date.now();
    await page.screenshot({ path: resolve(dir, `f${String(i).padStart(5, '0')}.png`) });
    const g = (Date.now() - g0) / 1000;
    costs.push(r.ms / 1000 + g);
    if (i % 12 === 0 || i === FRAMES - 1) {
      const cam = await game.evaluate(() => { const e = window.__crownfallMatchEngine, c = document.querySelector('canvas[aria-label="Crownfall chessboard"]'); return { buffer: c ? [c.width, c.height] : null, pos: e.camera.position.toArray().map((v) => +v.toFixed(2)), fov: +e.camera.fov.toFixed(1) }; });
      event(`capture f${i} draw ${(r.ms / 1000).toFixed(1)}s grab ${g.toFixed(1)}s game ${r.vt.toFixed(2)}s ${JSON.stringify(r.state)} ${JSON.stringify(cam)}`);
    }
  }
  log.secondsPerFrame = costs.length ? +(costs.reduce((a, b) => a + b, 0) / costs.length).toFixed(2) : null;
  log.frames = costs.length;
  const trace = await game.evaluate(() => (window.__crownfallCombatTrace ?? []).slice(-20));
  log.trace = trace;
  await writeFile(resolve(dir, 'trace.json'), JSON.stringify(trace, null, 1));
  event(`capture: ${costs.length} frames, ${log.secondsPerFrame}s per frame; trace ${JSON.stringify(trace).slice(0, 400)}`);
  const hits = await questMentions(game); if (hits.length) { log.quest.push({ name: 'match', hits }); console.log('QUEST/VR:', JSON.stringify(hits)); }
} catch (error) {
  event('ERROR ' + error.message.split('\n')[0]);
  await page.screenshot({ path: resolve(OUT, 'mobile', `phone-shots-error-${Date.now()}.png`) }).catch(() => {});
} finally {
  await context.close();
  await browser.close();
  await saveLog(log, resolve(OUT, 'logs', `shots-phone-${Date.now()}.json`));
  console.log('errors:', log.errors.length, log.errors.slice(0, 15));
}
