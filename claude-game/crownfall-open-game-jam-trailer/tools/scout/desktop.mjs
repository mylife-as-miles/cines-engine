// Desktop scouting stills, 1920x1080, best graphics (Extra High, automatic graphics off, render scale 100).
// Against the running Vite dev server (main game/, http://127.0.0.1:5405/ by default).
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/desktop.mjs [menu] [chronicles]
// SCOUT_URL overrides the address. Real time (no virtual clock): each still is what the page shows at that moment.
import { resolve } from 'node:path';
import { launch, seedStorage, shot, newLog, saveLog, watch, questMentions, sleep, clock, OUT } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:5405/';
const parts = process.argv.slice(2).length ? process.argv.slice(2) : ['menu', 'chronicles'];
const log = newLog('desktop ' + parts.join(' '));
const browser = await launch();
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };

async function open(extraQuery = '') {
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
  const page = await context.newPage();
  page.setDefaultTimeout(120000);
  watch(page, log);
  await page.addInitScript(...seedStorage());
  const start = Date.now();
  await page.goto(BASE + extraQuery, { waitUntil: 'domcontentloaded' });
  return { context, page, start };
}

async function bootToMenu(page, start, dir, shootLoading = false) {
  await page.locator('.menu-shell').waitFor({ state: 'attached' });
  if (shootLoading && await page.locator('.loading-screen').count()) {
    await sleep(2500);
    if (await page.locator('.loading-screen').count()) await shot(page, dir, 'desktop-00-loading', log, 'boot loading screen');
  }
  await page.locator('.loading-screen').waitFor({ state: 'detached', timeout: 240000 });
  event(`loading screen gone after ${((Date.now() - start) / 1000).toFixed(1)}s`);
  const phase = await page.locator('.menu-shell').getAttribute('data-opening-film');
  if (phase && phase !== 'closed') {
    event(`opening film phase ${phase}`);
    if (shootLoading) { await sleep(3000); await shot(page, dir, 'desktop-01-opening-titles', log, 'startup title sequence (film)'); }
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed');
  }
  await page.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
  event(`menu ready after ${((Date.now() - start) / 1000).toFixed(1)}s`);
}

async function quest(page, name) {
  const hits = await questMentions(page);
  if (hits.length) { log.quest.push({ name, hits }); console.log('QUEST/VR on screen:', name, JSON.stringify(hits)); }
}

if (parts.includes('menu')) {
  const { context, page, start } = await open();
  await bootToMenu(page, start, 'legacy', true);
  await sleep(12000); // the sorcerer streams in after the static cards
  await shot(page, 'legacy', 'desktop-02-menu-play', log, 'Play tab: cards and the sorcerer');
  await quest(page, 'menu-play');
  await page.getByRole('tab', { name: 'Home', exact: true }).click();
  await page.locator('.home-grid').waitFor();
  await sleep(6000);
  await shot(page, 'legacy', 'desktop-03-menu-home', log, 'Home tab: My Legacy and Chronicles tiles');
  await quest(page, 'menu-home');
  await context.close();
}

if (parts.includes('chronicles')) {
  const { context, page, start } = await open();
  await bootToMenu(page, start, 'chronicles');
  await page.getByRole('tab', { name: 'Home', exact: true }).click();
  await page.locator('.home-grid').waitFor();
  const entered = Date.now();
  await page.locator('.home-tile[aria-label="Chronicles"]').click();
  await page.locator('.chronicles-screen').waitFor();
  await page.waitForSelector('.chronicles-stage[data-book-state="open"]', { timeout: 240000 }).catch(() => event('atlas book not open in 240s'));
  event(`Chronicles atlas open after ${((Date.now() - entered) / 1000).toFixed(1)}s`);
  await sleep(3000);
  await shot(page, 'chronicles', 'desktop-20-chronicles-atlas', log, 'Chronicles: the Atlas (main screen)');
  await quest(page, 'chronicles-atlas');
  // Build the real-time library hall before the click (hover the doorway, as a player does).
  const door = page.locator('.chronicles-encyclopedia-open');
  await door.waitFor();
  await door.hover();
  const hallReady = Date.now();
  const status = async () => page.evaluate(async () => (await import('/src/chronicles/library/hall/index.ts')).hallStatus()).catch((e) => 'unknown: ' + e.message);
  for (let i = 0; i < 120; i++) { const s = await status(); if (s === 'ready' || s === 'failed' || String(s).startsWith('unknown')) { event('hall status ' + s); break; } await sleep(2000); }
  event(`hall prepared in ${((Date.now() - hallReady) / 1000).toFixed(1)}s`);
  await door.click();
  const clicked = Date.now();
  for (const at of [1200, 3000, 5000, 7500, 10000, 14000]) {
    await sleep(Math.max(0, at - (Date.now() - clicked)));
    await shot(page, 'chronicles', `desktop-22-library-entrance-${String(at).padStart(5, '0')}`, log, `library entrance, ${at} ms after the click (real time)`);
  }
  // The entrance hands the hall to the walk (Encyclopedia.tsx: .enc-room[data-walk]).
  const walked = await page.locator('.enc-room[data-walk]').waitFor({ timeout: 180000 }).then(() => true, () => false);
  event(`walk ${walked ? 'reached' : 'not reached'} ${((Date.now() - clicked) / 1000).toFixed(1)}s after the click`);
  await sleep(4000);
  await shot(page, 'chronicles', 'desktop-23-library-hall', log, 'the library hall: the walk begins');
  await quest(page, 'library');
  if (walked) {
    await page.mouse.move(960, 540);
    await page.keyboard.down('KeyW'); await sleep(3000); await page.keyboard.up('KeyW');
    await sleep(3000);
    await shot(page, 'chronicles', 'desktop-24-library-walk', log, 'walking the hall (W for 3 s, real time)');
    // A shelf from the list: the visitor goes to it (sectionPose), and the aimed book shows its card.
    const shelf = page.locator('.enc-shelf').first();
    if (await shelf.count()) { await shelf.click().catch(() => {}); await sleep(9000); }
    await shot(page, 'chronicles', 'desktop-25-library-shelf', log, 'at a shelf: the aimed book and its card');
    await page.keyboard.press('KeyE');
    const holding = await page.locator('.enc-room[data-holding]').waitFor({ timeout: 60000 }).then(() => true, () => false);
    event('book in hand: ' + holding);
    await sleep(7000);
    await shot(page, 'chronicles', 'desktop-26-library-book-in-hand', log, 'a book taken down and opened in the hall');
    await page.keyboard.press('ArrowRight');
    await sleep(5000);
    await shot(page, 'chronicles', 'desktop-27-library-book-page', log, 'a leaf turned in the hall');
    await page.keyboard.press('ArrowRight');
    await sleep(5000);
    await shot(page, 'chronicles', 'desktop-28-library-book-page2', log, 'another leaf');
  }
  await context.close();
}

await browser.close();
await saveLog(log, resolve(OUT, 'logs', `desktop-${parts.join('-')}.json`));
console.log('errors:', log.errors.length, log.errors.slice(0, 15));
