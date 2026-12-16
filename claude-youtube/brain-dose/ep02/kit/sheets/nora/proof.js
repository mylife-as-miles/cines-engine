#!/usr/bin/env node
// kit/sheets/nora/proof.js: the additive proof for kit/nora.js. Run under the team's Chromium lock:
//   .../scratchpad/chromium_turn.sh node kit/sheets/nora/proof.js
// proof.html?with=0 and ?with=1 draw the same existing poses of the shared rig on 'sam'; with=1 loads kit/nora.js first
// and exercises every drawing of every pose of hers and every hook. The pixel hashes must be identical, every
// pre-existing pose definition, export and palette unchanged, and the only poses added named e2_n... -> proof.json
const fs = require('fs'), path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), res = {};
  try {
    for (const w of ['0', '1']) {
      const p = await b.newPage({ viewport: { width: 400, height: 300 }, deviceScaleFactor: 1 }), errs = [];
      p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
      await p.goto('file://' + path.join(__dirname, 'proof.html') + '?with=' + w);
      await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 }).catch(() => errs.push('READY not set'));
      const state = await p.evaluate(() => window.STATE), n = await p.evaluate(() => (window.TESTS || []).length), runs = [];
      for (let i = 0; i < n; i++) runs.push(await p.evaluate(i => window.run(i), i));
      res[w] = { state, runs, errs }; await p.close();
    }
  } finally { await b.close(); }
  const A = res['0'], B = res['1'], tests = A.runs.map((a, i) => ({ name: a.name, without: a.hash, with: B.runs[i] && B.runs[i].hash, same: !!B.runs[i] && a.hash === B.runs[i].hash, px: a.px }));
  const differing = tests.filter(t => !t.same).length, px = tests.reduce((s, t) => s + t.px, 0), s0 = A.state, s1 = B.state;
  const ok = differing === 0 && tests.length > 0 && s1.samePoses && s1.sameExports && s1.sameTok && s1.samePal && s1.sameCast && s1.addedAllE2N && s0.added === 0 && !A.errs.length && !B.errs.length;
  const out = { page: 'kit/sheets/nora/proof.html', verdict: ok ? 'PASS: identical' : 'FAIL', tests: tests.length, pixelsCompared: px, differingTests: differing,
    state: { without: Object.assign({}, s0, { facts: undefined }), with: Object.assign({}, s1, { facts: undefined }) }, facts: s1.facts, errors: { without: A.errs, with: B.errs }, hashes: tests };
  fs.writeFileSync(path.join(__dirname, 'proof.json'), JSON.stringify(out, null, 1));
  console.log(out.verdict + ': ' + tests.length + ' existing poses on sam (3 drawings each), ' + px + ' px hashed, ' + differing + ' differ; pre-existing poses ' + s1.preExistingPoses + ' unchanged: ' + s1.samePoses +
    '; exports same: ' + s1.sameExports + '; TOK same: ' + s1.sameTok + '; palette same: ' + s1.samePal + '; poses added: ' + s1.added + ' (all e2_n: ' + s1.addedAllE2N + '); ep02 hooks added: ' + s1.ep02People.join(', ') + '; ep02 cast: ' + s1.ep02Cast.join(', '));
  console.log('facts ' + JSON.stringify(s1.facts && Object.assign({}, s1.facts, { added: undefined })));
  if (A.errs.length || B.errs.length) console.log('page errors', JSON.stringify(out.errors));
  if (!ok) process.exitCode = 1;
})().catch(e => { console.error(e); process.exit(1); });
