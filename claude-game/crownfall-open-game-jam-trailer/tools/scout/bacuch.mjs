// The Bacúch edition of My Legacy: Crownfall's menu, then My Legacy opens ./bacuch/ (Bacúch 1565's own WebGL2 +
// WASM renderer with Crownfall's House Ealdholt interface, residents, market, fires and eagle flight).
// Build first: `npm run build:bacuch` (crownfall root), then serve main game/dist-bacuch on its own port, e.g.
//   (cd "/home/user/crownfall/main game" && npx vite preview --outDir dist-bacuch --port 4290 --host 127.0.0.1 --strictPort)
// Then, holding the lock:
//   SCOUT_URL=http://127.0.0.1:4290/ BACUCH_PROFILE=ultra flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/bacuch.mjs
// The renderer exposes its own capture seam, window.__sk: hold() stops the real-time loop, advance(n) draws n frames
// of 1/60 s, shot(i, hour) and view(pos, target, fov, hour) compose a picture and render until it settles. That is a
// deterministic virtual clock for video. Its profile is ?profil= or localStorage 'bacuch-nastavenia' {profil}; on
// SwiftShader it would pick 'mobil' by itself, so the profile is forced here.
import { resolve } from 'node:path';
import { launch, seedStorage, shot, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:4290/';
const PROFILE = process.env.BACUCH_PROFILE || 'ultra';
const BUDGET = +(process.env.SCOUT_BUDGET_S || 1080) * 1000; // stop well inside the 20-minute lock window
const VIEWS = (process.env.BACUCH_VIEWS || 'overview,churchyard,well,lakeside,riverside').split(',').filter(Boolean);
const SHOTS = (process.env.BACUCH_SHOTS || '9,4,6').split(',').filter(Boolean).map(Number);
const W = +(process.env.SCOUT_W || 1920), H = +(process.env.SCOUT_H || 1080);
const tag = `${PROFILE}-${W}`;
const log = newLog(`bacuch ${tag}`);
const t = clock();
const began = Date.now();
const left = () => BUDGET - (Date.now() - began);
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const browser = await launch();
const context = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
const page = await context.newPage();
page.setDefaultTimeout(120000);
watch(page, log);
await page.addInitScript(...seedStorage(undefined, { 'bacuch-nastavenia': JSON.stringify({ profil: PROFILE }) }));
try {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await page.locator('.menu-shell').waitFor({ state: 'attached' });
  await page.locator('.loading-screen').waitFor({ state: 'detached', timeout: 240000 });
  if ((await page.locator('.menu-shell').getAttribute('data-opening-film')) !== 'closed') {
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed');
  }
  await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
  event('Crownfall menu ready (Bacúch edition build)');
  await page.getByRole('tab', { name: 'Home', exact: true }).click();
  await page.locator('.home-tile[aria-label="My Legacy"]').click();
  await page.waitForURL('**/bacuch/**');
  const entered = Date.now();
  event('navigated to ' + page.url());
  for (const at of [4000, 30000]) {
    await sleep(Math.max(0, at - (Date.now() - entered)));
    if (await page.evaluate(() => !!window.ealdholt)) break;
    await shot(page, 'legacy', `bacuch-${tag}-01-loading-${at / 1000}s`, log, 'Bacúch edition loading screen');
  }
  // Poll with a log of the loading screen's own progress line, until the village is ready or the budget says stop.
  const readyBy = Date.now() + Math.max(60000, left() - +(process.env.SCOUT_RESERVE_S || 420) * 1000);
  let lastLine = '';
  for (;;) {
    const state = await page.evaluate(() => ({ ready: !!window.ealdholt || window.__sk?.ready === false,
      line: (document.querySelector('[class*="loading"] [role="progressbar"], [class*="loading"]')?.innerText || '').replace(/\s+/g, ' ').slice(-80) }))
      .catch(() => ({ ready: false, line: '(page busy)' }));
    if (state.ready) break;
    if (state.line !== lastLine) { event('loading: ' + state.line); lastLine = state.line; }
    if (Date.now() > readyBy) throw new Error('village not ready within the budget; last: ' + state.line);
    await sleep(15000);
  }
  const ready = await page.evaluate(() => ({ sk: window.__sk?.ready, errors: window.__sk?.errors, profile: window.SK?.PROFILE?.key,
    residents: window.ealdholt?.people?.length, homes: new Set(window.ealdholt?.households?.map((a) => a.home)).size, timings: window.__sk?.timings }));
  log.ready = ready;
  event(`village ready after ${((Date.now() - entered) / 1000).toFixed(1)}s: ${JSON.stringify({ ...ready, timings: undefined })}`);
  event('timings ' + JSON.stringify(ready.timings).slice(0, 600));
  // Real time first: what a player sees on arrival, interface included.
  await sleep(8000);
  await shot(page, 'legacy', `bacuch-${tag}-02-arrival-ui`, log, 'arrival: the village with the House Ealdholt interface (real time)');
  const hits = await questMentions(page); if (hits.length) { log.quest.push({ name: 'bacuch', hits }); console.log('QUEST/VR:', JSON.stringify(hits)); }
  log.stats = await page.evaluate(() => window.__sk?.stats?.());
  event('stats ' + JSON.stringify(log.stats).slice(0, 400));
  // Clean plates: hide Crownfall's React interface and Bacúch's own text, hold the loop and render each view until settled.
  await page.addStyleTag({ content: '#root * { visibility: hidden !important; } #root .ealdholt-world, #root .ealdholt-world * { visibility: visible !important; } #loader, #caption, #controls, #help, #keys, #foot, #shotName, #credits { visibility: hidden !important; }' });
  await page.evaluate(() => window.__sk.hold(true));
  for (const id of VIEWS) {
    if (left() < 150000) { event('budget: stop before view ' + id); break; }
    const t0 = Date.now();
    // Crownfall's own composed views (main game/src/bacuch/main.mjs), through the view the House interface drives.
    const ok = await page.evaluate(async (id) => {
      const btn = document.querySelector(`[data-ealdholt-view="${id}"]`);
      if (btn) { btn.click(); } else return false;
      window.__sk.advance(1); window.__sk.advance(24); return true;
    }, id).catch((e) => 'error ' + e.message);
    if (ok !== true) {
      // The view picker lives in a drawer: open it, choose, close.
      await page.evaluate(() => document.querySelector('[data-ealdholt-tool="views"]')?.click());
      await sleep(500);
      const has = await page.locator(`[data-ealdholt-view="${id}"]`).count();
      if (!has) { event(`view ${id} not found (${ok})`); continue; }
      await page.locator(`[data-ealdholt-view="${id}"]`).evaluate((el) => el.click());
      await page.evaluate(() => { window.__sk.advance(1); window.__sk.advance(24); });
    }
    await shot(page, 'legacy', `bacuch-${tag}-10-view-${id}`, log, `Crownfall view "${id}", held and settled (${((Date.now() - t0) / 1000).toFixed(0)}s to render)`);
  }
  for (const i of SHOTS) {
    if (left() < 150000) { event('budget: stop before shot ' + i); break; }
    const t0 = Date.now();
    const name = await page.evaluate(async (i) => { await window.__sk.shot(i); return window.SK.SHOTS[i - 1]?.name; }, i);
    await shot(page, 'legacy', `bacuch-${tag}-20-shot-${i}`, log, `Bacúch composed shot ${i} "${name}" (${((Date.now() - t0) / 1000).toFixed(0)}s to render)`);
  }
  log.timePerFrame = await page.evaluate(() => { const t0 = performance.now(); window.__sk.advance(2); return (performance.now() - t0) / 2; }).catch(() => null);
  event(`one held frame takes ${log.timePerFrame?.toFixed?.(0)} ms`);
} catch (error) {
  event('ERROR ' + error.message.split('\n')[0]);
  await shot(page, 'legacy', `bacuch-${tag}-99-error`, log, 'state at the error').catch(() => {});
} finally {
  await context.close();
  await browser.close();
  await saveLog(log, resolve(OUT, 'logs', `bacuch-${tag}.json`));
  console.log('errors:', log.errors.length, log.errors.slice(0, 15));
}
