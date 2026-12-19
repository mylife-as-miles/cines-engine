// Mobile scouting stills: a landscape phone at the device's real size (Playwright's named device, its own
// deviceScaleFactor). On a phone the page holds the whole desktop game in one scaled iframe
// (iframe[data-crownfall-desktop], main game/src/MobileLandscape.tsx): every menu control lives in that frame,
// which is why page.getByRole('button', {name: 'Local Duel'}) never matches on the page itself.
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/mobile.mjs ["Pixel 7 landscape"] [menu] [match] [chronicles] [legacy]
// SCOUT_URL overrides the address (default: the Vite dev server on 5405). SCOUT_QUALITY sets the saved quality.
import { resolve } from 'node:path';
import { launch, devices, seedStorage, shot, newLog, saveLog, watch, questMentions, sleep, clock, OUT, BEST_PREFERENCES } from './lib.mjs';

const BASE = process.env.SCOUT_URL || 'http://127.0.0.1:5405/';
const args = process.argv.slice(2);
const deviceName = args.find((a) => devices[a]) || 'Pixel 7 landscape';
const parts = args.filter((a) => !devices[a]);
if (!parts.length) parts.push('menu', 'match', 'chronicles');
const slug = deviceName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/-landscape$/, '');
const quality = process.env.SCOUT_QUALITY || 'ultra';
const log = newLog(`mobile ${deviceName} ${parts.join(' ')}`);
const t = clock();
const event = (what) => { const e = `${t()}s ${what}`; log.events.push(e); console.log(e); };
const device = devices[deviceName];
log.device = { name: deviceName, ...device, quality };
const browser = await launch();
const context = await browser.newContext({ ...device, reducedMotion: 'no-preference' });
const page = await context.newPage();
page.setDefaultTimeout(180000);
watch(page, log);
await page.addInitScript(...seedStorage({ ...BEST_PREFERENCES, quality }));
const start = Date.now();
await page.goto(BASE, { waitUntil: 'domcontentloaded' });

// The desktop game inside its scaled frame.
const display = page.locator('iframe[data-crownfall-desktop]');
await display.waitFor({ state: 'attached' });
const game = await (await display.elementHandle()).contentFrame();
await game.locator('.menu-shell').waitFor({ state: 'attached' });
await display.focus();
const frameBox = await display.evaluate((el) => ({ style: el.getAttribute('style'), rect: el.getBoundingClientRect().toJSON(), inner: [el.contentWindow.innerWidth, el.contentWindow.innerHeight] }));
event('desktop frame ' + JSON.stringify(frameBox));
log.frame = frameBox;
const insets = await page.evaluate(() => {
  const probe = document.createElement('div');
  probe.style.cssText = 'position:fixed;inset:0;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);visibility:hidden';
  document.body.append(probe);
  const s = getComputedStyle(probe); const r = [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft];
  probe.remove();
  return { safeArea: r, inner: [innerWidth, innerHeight], screen: [screen.width, screen.height], dpr: devicePixelRatio };
});
event('page metrics ' + JSON.stringify(insets));
log.metrics = insets;

/** A real touch on a control in the scaled frame (aimed through the displayed bounds, as boot-helpers.mjs does).
 * No scrollIntoView: the frame is a 1726-px layout box shown at scale 0.5, so a scroll inside it also scrolls the
 * page itself sideways (overflow: hidden still scrolls programmatically), which pushed the frame half off screen. */
async function tap(locator) {
  await locator.waitFor();
  const { x, y } = await locator.evaluate((el) => {
    const rect = el.getBoundingClientRect();
    const frame = window.frameElement.getBoundingClientRect();
    return { x: frame.left + (rect.left + rect.width / 2) * frame.width / innerWidth, y: frame.top + (rect.top + rect.height / 2) * frame.height / innerHeight };
  });
  await page.touchscreen.tap(x, y);
  await unscroll('after a tap');
}
/** Scroll, of the page and of the game's own document in the frame: logged and put back to 0 if anything moved it.
 * The desktop document inside the frame can scroll sideways when a control is brought into view (its content can be
 * wider than the frame), which would push the picture half out of the phone's screen. */
async function unscroll(when) {
  const read = () => ({ x: scrollX, y: scrollY, sw: document.scrollingElement.scrollWidth, cw: document.scrollingElement.clientWidth,
    inner: [...document.querySelectorAll('body *')].filter((e) => e.scrollLeft > 0).slice(0, 4).map((e) => `${e.tagName}.${String(e.className).split(' ')[0]}:${e.scrollLeft}`) });
  for (const [name, target] of [['page', page], ['game', game]]) {
    const at = await target.evaluate(read).catch(() => null);
    if (at && (at.x || at.y || at.inner.length)) {
      event(`${name} scrolled ${JSON.stringify(at)} ${when}: reset`);
      log.scrolled = [...(log.scrolled || []), { name, when, at }];
      await target.evaluate(() => { window.scrollTo(0, 0); document.scrollingElement.scrollLeft = 0; for (const e of document.querySelectorAll('body *')) if (e.scrollLeft > 0) e.scrollLeft = 0; });
    }
  }
}

await game.locator('.loading-screen').waitFor({ state: 'detached', timeout: 300000 });
const phase = await game.locator('.menu-shell').getAttribute('data-opening-film');
if (phase && phase !== 'closed') { await page.keyboard.press('Escape'); await game.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-opening-film') === 'closed'); }
await game.waitForFunction(() => document.querySelector('.menu-shell')?.getAttribute('data-boot-state') === 'ready');
event(`menu ready after ${((Date.now() - start) / 1000).toFixed(1)}s`);
const quest = async (name) => { const hits = await questMentions(game); if (hits.length) { log.quest.push({ name, hits }); console.log('QUEST/VR on screen:', name, JSON.stringify(hits)); } };

if (parts.includes('menu')) {
  await sleep(10000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-01-menu-play`, log, `${deviceName}: Play tab`);
  await quest('menu-play');
  await tap(game.getByRole('tab', { name: 'Home', exact: true }));
  await sleep(4000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-02-menu-home`, log, `${deviceName}: Home tab`);
  await quest('menu-home');
}

if (parts.includes('chronicles')) {
  await tap(game.getByRole('tab', { name: 'Home', exact: true }));
  await tap(game.locator('.home-tile[aria-label="Chronicles"]'));
  const entered = Date.now();
  await game.locator('.chronicles-screen').waitFor();
  await game.waitForSelector('.chronicles-stage[data-book-state="open"]', { timeout: 240000 }).catch(() => event('atlas not open in 240s'));
  event(`Chronicles atlas after ${((Date.now() - entered) / 1000).toFixed(1)}s`);
  await sleep(3000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-10-chronicles-atlas`, log, `${deviceName}: Chronicles Atlas`);
  await quest('chronicles');
  const door = game.locator('.chronicles-encyclopedia-open');
  await door.evaluate((el) => { el.dispatchEvent(new PointerEvent('pointerenter', { bubbles: false })); el.dispatchEvent(new PointerEvent('pointerover', { bubbles: true })); el.focus({ preventScroll: true }); });
  await unscroll('after preparing the hall');
  await sleep(8000); // the hall is prepared while the doorway is hovered, as on the desktop
  const clicked = Date.now();
  await tap(door);
  await sleep(6000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-11-chronicles-entrance`, log, `${deviceName}: the library entrance (real time)`);
  const walked = await game.locator('.enc-room[data-walk]').waitFor({ timeout: 240000 }).then(() => true, () => false);
  const room = await game.locator('.enc-room').count();
  event(`library: walk ${walked}, room ${room}, ${((Date.now() - clicked) / 1000).toFixed(1)}s after the tap`);
  await sleep(4000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-12-chronicles-library`, log, `${deviceName}: the Chronicles Library (${walked ? 'walk' : 'no walk'})`);
  await quest('library');
  await page.keyboard.press('Escape'); await sleep(1500);
  await page.keyboard.press('Escape'); await sleep(1500);
  await page.keyboard.press('Escape'); await sleep(2000);
}

if (parts.includes('legacy')) {
  await tap(game.getByRole('tab', { name: 'Home', exact: true }));
  await tap(game.locator('.home-tile[aria-label="My Legacy"]'));
  const entered = Date.now();
  await game.locator('.legacy-layer.is-active').waitFor();
  await game.locator('.legacy-screen[data-environment-ready="true"]').waitFor({ timeout: 240000 }).catch(() => event('legacy environment not ready'));
  event(`My Legacy after ${((Date.now() - entered) / 1000).toFixed(1)}s`);
  await sleep(4000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-20-legacy`, log, `${deviceName}: My Legacy`);
  await quest('legacy');
  await page.keyboard.press('Escape'); await sleep(2000);
}

if (parts.includes('match')) {
  await tap(game.getByRole('tab', { name: 'Play', exact: true }));
  await tap(game.getByRole('button', { name: 'Local Duel', exact: true }));
  const setting = game.getByRole('button', { name: /Setting 1 Eclipse/ });
  await setting.waitFor();
  await sleep(2000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-30-match-setup`, log, `${deviceName}: Local Duel setup`);
  await quest('match-setup');
  await tap(setting);
  const begin = Date.now();
  await tap(game.getByRole('button', { name: 'Start match', exact: true }));
  const match = game.locator('.match-experience');
  await match.waitFor();
  // The match opening (arena, kingdoms, versus): one still of it, then skip to the board.
  await game.locator('.match-experience .match-opening').waitFor({ timeout: 300000 }).then(async () => {
    await sleep(2500);
    await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-31-match-opening`, log, `${deviceName}: the match opening`);
    await page.keyboard.press('Escape');
  }).catch(() => event('no match opening seen'));
  await game.locator('.match-experience[data-match-ready="true"]').waitFor({ timeout: 360000 });
  event(`match ready after ${((Date.now() - begin) / 1000).toFixed(1)}s`);
  await sleep(4000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-32-match-board`, log, `${deviceName}: Local Duel, the board at the start`);
  await quest('match');
  const board = match.locator('canvas[aria-label="Crownfall chessboard"]');
  await board.focus();
  // White e2-e4, Black e7-e5 (the cursor steps away from each player), then White Ng1-f3.
  for (const [n, keys] of [[1, ['Enter', 'ArrowUp', 'ArrowUp', 'Enter']], [2, ['Enter', 'ArrowUp', 'ArrowUp', 'Enter']]]) {
    for (const key of keys) { await page.keyboard.press(key); await sleep(250); }
    await game.locator(`.match-experience[data-match-plies="${n}"][data-match-busy="false"]`).waitFor({ timeout: 120000 }).catch(() => event(`ply ${n} not confirmed`));
    await sleep(1500);
  }
  await sleep(3000);
  await unscroll('before a shot'); await shot(page, 'mobile', `${slug}-33-match-in-play`, log, `${deviceName}: Local Duel after 1. e4 e5`);
  await quest('match-in-play');
}

await context.close();
await browser.close();
await saveLog(log, resolve(OUT, 'logs', `mobile-${slug}-${parts.join('-')}.json`));
console.log('errors:', log.errors.length, log.errors.slice(0, 15));
