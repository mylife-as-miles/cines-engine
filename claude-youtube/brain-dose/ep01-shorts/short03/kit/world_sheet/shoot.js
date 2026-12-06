#!/usr/bin/env node
// Short 03 sets: the set sheet and the 0 px proof. Run under the team's Chromium lock:
//   .../scratchpad/chromium_turn.sh node brain-dose/ep01-shorts/short03/kit/world_sheet/shoot.js sheet|proof|all
// sheet -> short03_sets_sheet.png, short03_sets_guides.png (safe areas)
// proof -> proof.json: every test's differing-pixel count between proof.html?with=0 and ?with=1 (must be 0),
//          plus proof_png/*_with.png, the with-file renders.
// frames [outDir] -> each setup alone at 1:1 (sheet.html?frame=0..6), plain and with the safe areas (default ./frames)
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
async function sheet(b) {
  for (const [q, out] of [['', 'short03_sets_sheet.png'], ['?guides=1', 'short03_sets_guides.png']]) {
    const { p, errs } = await page(b, 2840, 2700, 'sheet.html' + q, 'FRAME_READY');
    await p.screenshot({ path: path.join(DIR, out) });
    console.log((errs.length ? 'ERRORS ' + errs.join(' | ') + ' ' : 'ok ') + out);
    await p.close();
  }
}
const FRAMES = ['ecu', 'two_shot', 'pupil_wall', 'examiner', 'office_loom', 'office_board', 'gaze_screen'];
async function frames(b, outDir) {   // each setup alone at 1:1 (sheet.html?frame=i), plus the same with the safe areas
  fs.mkdirSync(outDir, { recursive: true });
  for (let i = 0; i < FRAMES.length; i++) for (const gd of ['', '&guides=1']) {
    const { p, errs } = await page(b, 1080, 1920, `sheet.html?frame=${i}${gd}`, 'FRAME_READY'), out = `short03_${i}_${FRAMES[i]}${gd ? '_guides' : ''}.png`;
    await p.screenshot({ path: path.join(outDir, out) });
    console.log((errs.length ? 'ERRORS ' + errs.join(' | ') + ' ' : 'ok ') + out);
    await p.close();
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
  const out = { date: new Date().toISOString().slice(0, 10), page: 'proof.html', note: 'with=1 loads short03/kit/world.js after pop_world.js + bd_research.js and exercises every POPW.short03 call before the tests', tests: [], state: { without: res['0'].state, with: res['1'].state }, errors: { without: res['0'].errs, with: res['1'].errs } };
  let total = 0;
  res['0'].runs.forEach((a, i) => {
    const bb = res['1'].runs[i], A = Buffer.from(a.rgba, 'base64'), B = Buffer.from(bb.rgba, 'base64');
    let diff = 0, maxd = 0, painted = 0;
    for (let k = 0; k < A.length; k += 4) {
      const d = Math.max(Math.abs(A[k] - B[k]), Math.abs(A[k + 1] - B[k + 1]), Math.abs(A[k + 2] - B[k + 2]), Math.abs(A[k + 3] - B[k + 3]));
      if (d) { diff++; maxd = Math.max(maxd, d); }
      if (A[k + 3]) painted++;
    }
    total += diff;
    out.tests.push({ name: a.name, size: `${a.w}x${a.h}`, pixels: a.w * a.h, painted, differing: diff, maxChannelDelta: maxd, bytesEqual: A.equals(B) });
    fs.writeFileSync(path.join(DIR, 'proof_png', `${a.name}_with.png`), Buffer.from(bb.png.split(',')[1], 'base64'));
  });
  out.totalDiffering = total;
  out.verdict = total === 0 && res['1'].state.same && res['1'].state.hasShort03 && !res['0'].state.hasShort03 ? 'PASS: 0 px' : 'FAIL';
  fs.writeFileSync(path.join(DIR, 'proof.json'), JSON.stringify(out, null, 1));
  console.log(out.verdict, out.tests.map(t => `${t.name}: ${t.differing} px`).join(', '));
  if (out.errors.without.length || out.errors.with.length) console.log('page errors', out.errors);
}
(async () => {
  fs.mkdirSync(path.join(DIR, 'proof_png'), { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  try {
    if (what === 'sheet' || what === 'all') await sheet(b);
    if (what === 'proof' || what === 'all') await proof(b);
    if (what === 'frames') await frames(b, path.resolve(process.argv[3] || path.join(DIR, 'frames')));
  }
  finally { await b.close(); }
})().catch(e => { console.error(e); process.exit(1); });
