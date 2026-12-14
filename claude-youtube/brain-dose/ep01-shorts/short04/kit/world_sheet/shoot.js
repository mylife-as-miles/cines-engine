#!/usr/bin/env node
// Short 04 sets: the set sheet, the props sheet and the 0 px proof. Run under the team's Chromium lock:
//   .../scratchpad/chromium_turn.sh node brain-dose/ep01-shorts/short04/kit/world_sheet/shoot.js sheet|proof|all
// sheet  -> short04_sets_sheet.png, short04_sets_guides.png (safe areas), short04_props_sheet.png
// cast   -> short04_sets_cast.png: the sheet with Cast's kit loaded (the screens show POPP.short04.face)
// proof  -> proof.json: every test's differing-pixel count between proof.html?with=0 and ?with=1 (must be 0)
// frames [outDir] -> each setup alone at 1:1 (sheet.html?frame=0..11), plain and with the safe areas (default ./frames)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const DIR = __dirname, what = process.argv[2] || 'all';

async function page(b, w, h, url, readyFlag) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.join(DIR, url));
  await p.waitForFunction(f => window[f] === true, readyFlag, { timeout: 60000 });
  return { p, errs };
}
async function shot(b, url, out, w, h) {
  const { p, errs } = await page(b, w, h, url, 'FRAME_READY');
  const dims = await p.evaluate(() => [document.getElementById('c').width, document.getElementById('c').height]);
  await p.setViewportSize({ width: dims[0], height: dims[1] });
  await p.screenshot({ path: path.join(DIR, out) });
  const cards = await p.evaluate(() => window.CARDS || null);
  console.log((errs.length ? 'ERRORS ' + errs.join(' | ') + ' ' : 'ok ') + out + (cards ? ' cards ' + JSON.stringify(cards) : ''));
  await p.close();
}
async function sheet(b) {
  await shot(b, 'sheet.html', 'short04_sets_sheet.png', 2840, 2100);
  await shot(b, 'sheet.html?guides=1', 'short04_sets_guides.png', 2840, 2100);
  await shot(b, 'sheet.html?part=props', 'short04_props_sheet.png', 2840, 5040);
}
const FRAMES = ['tea_wide', 'tea_close', 'alone', 'faces', 'means', 'city', 'machine', 'machine_stopped', 'names', 'recall', 'split', 'results'];
async function frames(b, outDir) {
  fs.mkdirSync(outDir, { recursive: true });
  for (let i = 0; i < FRAMES.length; i++) for (const gd of ['', '&guides=1']) {
    await shot(b, `sheet.html?frame=${i}${gd}`, path.relative(DIR, path.join(outDir, `short04_${i}_${FRAMES[i]}${gd ? '_guides' : ''}.png`)), 1080, 1920);
  }
}
async function proof(b) {
  const res = {};
  for (const w of ['0', '1']) {
    const { p, errs } = await page(b, 400, 300, 'proof.html?with=' + w, 'READY');
    const state = await p.evaluate(() => window.STATE), names = await p.evaluate(() => window.TESTS);
    const runs = [];
    for (let i = 0; i < names.length; i++) runs.push(await p.evaluate(i => window.run(i), i));
    res[w] = { state, runs, errs };
    await p.close();
  }
  const out = { page: 'proof.html', note: 'with=1 loads short04/kit/world.js after pop_world.js + bd_research.js and exercises every POPW.short04 call before the tests', tests: [], state: { without: res['0'].state, with: res['1'].state }, errors: { without: res['0'].errs, with: res['1'].errs } };
  let total = 0;
  res['0'].runs.forEach((a, i) => {
    const bb = res['1'].runs[i], A = Buffer.from(a.rgba, 'base64'), B = Buffer.from(bb.rgba, 'base64');
    let diff = 0;
    for (let k = 0; k < A.length; k += 4) if (A[k] !== B[k] || A[k + 1] !== B[k + 1] || A[k + 2] !== B[k + 2] || A[k + 3] !== B[k + 3]) diff++;
    total += diff;
    out.tests.push({ name: a.name, size: `${a.w}x${a.h}`, differing: diff, bytesEqual: A.equals(B) });
  });
  out.totalDiffering = total;
  out.verdict = total === 0 && res['1'].state.same && res['1'].state.hasShort04 && !res['0'].state.hasShort04 && res['1'].state.repeatable ? 'PASS: 0 px' : 'FAIL';
  fs.writeFileSync(path.join(DIR, 'proof.json'), JSON.stringify(out, null, 1));
  console.log(out.verdict, out.tests.map(t => `${t.name}: ${t.differing} px`).join(', '));
  if (out.errors.without.length || out.errors.with.length) console.log('page errors', out.errors);
}
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  try {
    if (what === 'sheet' || what === 'all') await sheet(b);
    if (what === 'cast') await shot(b, 'sheet.html?cast=1', 'short04_sets_cast.png', 2840, 2100);
    if (what === 'proof' || what === 'all') await proof(b);
    if (what === 'frames') await frames(b, path.resolve(process.argv[3] || path.join(DIR, 'frames')));
  }
  finally { await b.close(); }
})().catch(e => { console.error(e); process.exit(1); });
