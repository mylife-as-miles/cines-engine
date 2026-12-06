// World's proof that shorts_world.js changes nothing in Ep01: for each act page, hash N frames, load shorts_world.js
// into the same page (after pop_world.js, as the Shorts do), check POPW gained only `shorts` (every other key the same
// value, ===), then hash the same frames again. Prints one line per act: frames, differing frames, keys.
// Usage (one Chromium at a time): chromium_turn.sh node proof_acts.js [framesPerAct=24]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const EP = path.resolve(__dirname, '../../../ep01'), KIT = path.resolve(__dirname, '../shorts_world.js');
const N = +(process.argv[2] || 24);
(async () => {
  const acts = JSON.parse(fs.readFileSync(path.join(EP, 'design/acts.json'), 'utf8')).acts;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  let bad = 0;
  for (const a of acts) {
    const p = await b.newPage({ viewport: { width: 480, height: 270 } });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + path.join(EP, a.page));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
    const frames = []; for (let i = 0; i < N; i++) frames.push(Math.round(a.f0 + (a.f1 - 1 - a.f0) * i / (N - 1)));
    const hash = (fr, mode) => p.evaluate(([fr, mode]) => {
      const cv = document.getElementById('c'), g = cv.getContext('2d'), out = [];
      for (const f of fr) { window.draw(mode, f / 24); const d = g.getImageData(0, 0, cv.width, cv.height).data, u = new Uint32Array(d.buffer); let h = 2166136261 >>> 0; for (let i = 0; i < u.length; i++) { h ^= u[i]; h = Math.imul(h, 16777619) >>> 0; } out.push(h); }
      return out;
    }, [fr, mode]);
    const before = await hash(frames, a.mode);
    await p.evaluate(() => { window.__K0 = Object.keys(POPW); window.__V0 = window.__K0.map(k => POPW[k]); });
    await p.addScriptTag({ path: KIT });
    const keys = await p.evaluate(() => { const k1 = Object.keys(POPW), added = k1.filter(k => !window.__K0.includes(k)), changed = window.__K0.filter((k, i) => POPW[k] !== window.__V0[i]); return { added, changed, hasShorts: !!POPW.shorts }; });
    const after = await hash(frames, a.mode);
    const diff = frames.filter((f, i) => before[i] !== after[i]);
    if (diff.length || keys.changed.length || keys.added.join() !== 'shorts' || errs.length) bad++;
    console.log(`act${a.act} ${a.mode} frames ${frames.length} [${frames[0]}..${frames[frames.length - 1]}] differing ${diff.length}${diff.length ? ' ' + diff.join(',') : ''} | POPW added [${keys.added}] changed [${keys.changed}]${errs.length ? ' | ERR ' + errs.slice(0, 2).join(' / ') : ''}`);
    await p.close();
  }
  await b.close();
  console.log(bad ? 'FAIL' : 'OK: shorts_world.js leaves every Ep01 act frame identical');
})();
