#!/usr/bin/env node
// Short 03 cast: the cast sheets and the 0 px proof. Run under the team's Chromium lock:
//   .../scratchpad/chromium_turn.sh node brain-dose/ep01-shorts/short03/kit/cast_sheet/shoot.js sheet|proof|all
// sheet -> short03_cast_1_conversation.png, _2_gag.png, _3_examiner.png, _4_office.png
// proof -> proof.json: every test's differing-pixel count between proof.html?with=0 and ?with=1 (must be 0), the state
//          check (every pre-existing pose, cast spec, export, palette: identical), plus proof_with_*.jpg samples.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const DIR = __dirname, what = process.argv[2] || 'all';
async function page(b, w, h, url) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
  await p.goto('file://' + path.join(DIR, url));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  return { p, errs };
}
async function sheet(b) {
  const { p, errs } = await page(b, 2160, 1200, 'sheet.html'), audit = {};
  for (const [n, out] of [['conversation', 'short03_cast_1_conversation.png'], ['gag', 'short03_cast_2_gag.png'], ['examiner', 'short03_cast_3_examiner.png'], ['office', 'short03_cast_4_office.png']]) {
    const d = await p.evaluate(n => { window.render(n); return document.getElementById('c').toDataURL('image/png'); }, n);
    fs.writeFileSync(path.join(DIR, out), Buffer.from(d.split(',')[1], 'base64'));
    audit[out] = await p.evaluate(() => window.audit());
    console.log('ok ' + out, JSON.stringify(audit[out]));
  }
  fs.writeFileSync(path.join(DIR, 'sheet_audit.json'), JSON.stringify({ note: 'shoe yellow #F8CC00 on the cast sheets: exact count and pixels within 40 per channel (both must be 0)', sheets: audit }, null, 1));
  if (errs.length) console.log('ERRORS ' + errs.join(' | '));
  await p.close();
}
async function proof(b) {
  const res = {};
  for (const w of ['0', '1']) {
    const { p, errs } = await page(b, 400, 300, 'proof.html?with=' + w);
    const state = await p.evaluate(() => window.STATE), names = await p.evaluate(() => window.TESTS);
    if (!names) throw new Error('proof.html?with=' + w + ' failed: ' + errs.join(' | '));
    const runs = [];
    for (let i = 0; i < names.length; i++) runs.push(await p.evaluate(i => window.run(i), i));
    res[w] = { state, runs, errs };
    await p.close();
  }
  const out = { date: new Date().toISOString().slice(0, 10), page: 'proof.html', note: 'with=1 loads short03/kit/people.js after pop_world.js + pop_people.js and exercises every POPP.short03 call (every drawing of every s03 pose on both palettes, the hooks, giantEyes, pupilBug, card) before the tests', tests: [], state: { without: res['0'].state, with: res['1'].state }, errors: { without: res['0'].errs, with: res['1'].errs } };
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
    out.tests.push({ name: a.name, size: `${a.w}x${a.h}`, pixels: a.w * a.h, differing: diff, maxChannelDelta: maxd, bytesEqual: A.equals(B) });
    if (bb.png) fs.writeFileSync(path.join(DIR, 'proof_png', `${a.name}_with.jpg`), Buffer.from(bb.png.split(',')[1], 'base64'));
  });
  out.totalDiffering = total;
  out.pixelsCompared = out.tests.reduce((s, t) => s + t.pixels, 0);
  out.verdict = total === 0 && res['1'].state.same && res['0'].state.same && res['1'].state.hasShort03 && !res['0'].state.hasShort03 ? 'PASS: 0 px' : 'FAIL';
  fs.writeFileSync(path.join(DIR, 'proof.json'), JSON.stringify(out, null, 1));
  console.log(out.verdict, `${out.tests.length} tests, ${out.pixelsCompared} px compared, ${total} differing`);
  if (out.errors.without.length || out.errors.with.length) console.log('page errors', out.errors);
}
(async () => {
  fs.mkdirSync(path.join(DIR, 'proof_png'), { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  try {
    if (what === 'sheet' || what === 'all') await sheet(b);
    if (what === 'proof' || what === 'all') await proof(b);
  } finally { await b.close(); }
})().catch(e => { console.error(e); process.exit(1); });
