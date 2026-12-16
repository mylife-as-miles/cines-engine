// kit/sheets/family/proof.js: the additive proof for kit/family.js. Run from ep02/ under the team's Chromium lock:
//   .../scratchpad/chromium_turn.sh node kit/sheets/family/proof.js
// It opens proof.html?with=0 and ?with=1 (see the page), compares every test's RGBA between the two (must be 0
// differing px) and the serialised state before and after family.js loads, and writes proof.json.
const fs = require('fs'), path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const DIR = __dirname;
async function open(b, url) {
  const p = await b.newPage({ viewport: { width: 400, height: 300 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.join(DIR, url));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
  return { p, errs };
}
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), res = {};
  try {
    for (const w of ['0', '1']) {
      const { p, errs } = await open(b, 'proof.html?with=' + w);
      const state = await p.evaluate(() => window.STATE), names = await p.evaluate(() => window.TESTS_N), runs = [];
      for (let i = 0; i < names.length; i++) runs.push(await p.evaluate(i => window.run(i), i));
      res[w] = { state, runs, errs };
      await p.close();
    }
  } finally { await b.close(); }
  const s0 = res['0'].state, s1 = res['1'].state;
  const out = { page: 'kit/sheets/family/proof.html', note: 'with=0: pop_world.js, pop_people.js, bd_research.js, ep02_kit.js, nora.js. with=1: the same, then kit/family.js, with every call it offers exercised before the tests. Each test draws only calls that existed before family.js.',
    tests: [], state: {}, errors: { without: res['0'].errs, with: res['1'].errs } };
  let total = 0, drawErrs = 0;
  res['0'].runs.forEach((a, i) => {
    const bb = res['1'].runs[i], A = Buffer.from(a.rgba, 'base64'), B = Buffer.from(bb.rgba, 'base64');
    let diff = 0, maxd = 0, inked = 0;
    const bg = [A[0], A[1], A[2], A[3]];
    for (let k = 0; k < A.length; k += 4) {
      const d = Math.max(Math.abs(A[k] - B[k]), Math.abs(A[k + 1] - B[k + 1]), Math.abs(A[k + 2] - B[k + 2]), Math.abs(A[k + 3] - B[k + 3]));
      if (d) { diff++; maxd = Math.max(maxd, d); }
      if (A[k] !== bg[0] || A[k + 1] !== bg[1] || A[k + 2] !== bg[2]) inked++;
    }
    total += diff; if (a.err || bb.err) drawErrs++;
    out.tests.push({ name: a.name, size: a.w + 'x' + a.h, pixels: a.w * a.h, drawnPixels: inked, hashWithout: a.hash, hashWith: bb.hash, differing: diff, maxChannelDelta: maxd, bytesEqual: A.equals(B), error: a.err || bb.err || undefined });
  });
  out.totalDiffering = total;
  out.pixelsCompared = out.tests.reduce((s, t) => s + t.pixels, 0);
  out.drawnPixels = out.tests.reduce((s, t) => s + t.drawnPixels, 0);
  const stateSame = JSON.stringify(s0.before) === JSON.stringify(s0.after) && JSON.stringify(s1.before) === JSON.stringify(s1.after) && JSON.stringify(s0.after) === JSON.stringify(s1.after);
  out.state = { identical: stateSame, parts: Object.keys(s1.after).length, without: s0.after, with: s1.after, sharedPoses: s1.sharedPoses, sharedDrawings: s1.sharedDrawings, sharedCast: s1.sharedCast,
    addedByFamily: { poses: s1.posesAdded, cast: s1.castAdded, hooks: s1.hooksAdded }, addedWithout: { poses: s0.posesAdded, cast: s0.castAdded, hooks: s0.hooksAdded }, exercise: s1.exercise, exerciseError: s1.error || undefined };
  const ok = total === 0 && stateSame && s1.hasFamily && !s0.hasFamily && !s1.error && drawErrs === 0 && out.errors.with.length === 0 && out.errors.without.length === 0 && out.tests.every(t => t.hashWithout === t.hashWith && t.drawnPixels > 0);
  out.verdict = ok ? 'PASS: 0 px' : 'FAIL';
  fs.writeFileSync(path.join(DIR, 'proof.json'), JSON.stringify(out, null, 1));
  console.log(out.verdict + ': ' + out.tests.length + ' tests, ' + out.pixelsCompared + ' px compared (' + out.drawnPixels + ' drawn), ' + total + ' differing; state identical: ' + stateSame + ' (' + out.state.parts + ' parts); family.js added ' +
    s1.posesAdded.length + ' poses, ' + s1.castAdded.length + ' cast ids, ' + s1.hooksAdded.length + ' hooks; exercised ' + (s1.exercise ? s1.exercise.calls : 0) + ' family calls first');
  if (s1.error) console.log('exercise error: ' + s1.error);
  if (drawErrs) console.log('draw errors: ' + out.tests.filter(t => t.error).map(t => t.name + ': ' + t.error).join(' | '));
  if (out.errors.without.length || out.errors.with.length) console.log('page errors', JSON.stringify(out.errors));
  if (!ok) process.exitCode = 2;
})().catch(e => { console.error(e); process.exit(1); });
