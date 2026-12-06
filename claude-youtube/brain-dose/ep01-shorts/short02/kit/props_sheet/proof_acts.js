// Short 02 props' proof that short02/kit/world.js changes nothing in Ep01 (adapted from World's kit/world_sheet/proof_acts.js).
// For each Ep01 act page: hash N frames (canvas RGBA, FNV-1a), load world.js into the same page (after pop_world.js, as
// Short 02 does), check POPW gained only `short02` (every other key the same value, ===), hash the same frames again.
// Then, on act 4's page (Future Sam's lap stack), check POPW.short02.lapStack / stackItem with Ep01 kinds only draw exactly
// what POPW.lapStack / POPW.stackItem draw (pixel compare on a 1920x1080 canvas).
// Usage (one Chromium at a time): chromium_turn.sh node proof_acts.js [framesPerAct=24]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const EP = path.resolve(__dirname, '../../../../ep01'), KIT = path.resolve(__dirname, '../world.js');
const N = +(process.argv[2] || 24);
(async () => {
  const acts = JSON.parse(fs.readFileSync(path.join(EP, 'design/acts.json'), 'utf8')).acts;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  let bad = 0, total = 0;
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
    await p.evaluate(() => { window.__K0 = Object.keys(POPW); window.__V0 = window.__K0.map(k => POPW[k]); window.__C0 = JSON.stringify(POPW.C); });
    await p.addScriptTag({ path: KIT });
    const keys = await p.evaluate(() => { const k1 = Object.keys(POPW), added = k1.filter(k => !window.__K0.includes(k)), changed = window.__K0.filter((k, i) => POPW[k] !== window.__V0[i]); return { added, changed, colours: JSON.stringify(POPW.C) === window.__C0 }; });
    const after = await hash(frames, a.mode);
    const diff = frames.filter((f, i) => before[i] !== after[i]);
    total += frames.length;
    if (diff.length || keys.changed.length || keys.added.join() !== 'short02' || !keys.colours || errs.length) bad++;
    console.log(`act${a.act} ${a.mode} frames ${frames.length} [${frames[0]}..${frames[frames.length - 1]}] differing ${diff.length}${diff.length ? ' ' + diff.join(',') : ''} | POPW added [${keys.added}] changed [${keys.changed}] colours ${keys.colours ? 'same' : 'CHANGED'}${errs.length ? ' | ERR ' + errs.slice(0, 2).join(' / ') : ''}`);
    if (a.act === 4) {   // the pass-through: Ep01 kinds through POPW.short02 draw exactly POPW's pixels
      const eq = await p.evaluate(() => {
        const mk = () => { const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; return c.getContext('2d'); };
        const same = (fa, fb) => { const A = mk(), B = mk(); fa(A); fb(B); const a = A.getImageData(0, 0, 1920, 1080).data, b = B.getImageData(0, 0, 1920, 1080).data; let n = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
        const res = {};
        for (const pal of ['editorial', 'bright']) {
          POPW.setPalette(pal);
          for (const seed of [0, 2, 5]) for (const s of [0.42, 0.6, 1]) {
            res[`lapStack ${pal} seed ${seed} s ${s}`] = same(g => POPW.lapStack(g, 900, 1000, s, { seed }), g => POPW.short02.lapStack(g, 900, 1000, s, { seed }));
            res[`lapStack n 4 rot .1 ${pal} seed ${seed} s ${s}`] = same(g => POPW.lapStack(g, 900, 1000, s, { seed, n: 4, rot: 0.1 }), g => POPW.short02.lapStack(g, 900, 1000, s, { seed, n: 4, rot: 0.1 }));
          }
          for (const k of ['moving', 'favour', 'project', 'books', 'voucher', 'shoebox', 'invite_birthday', 'invite_dinner', 'invite_wedding'])
            res[`stackItem ${k} ${pal}`] = same(g => POPW.stackItem(g, k, 900, 900, 1, { rot: 0.05 }), g => POPW.short02.stackItem(g, k, 900, 900, 1, { rot: 0.05 }));
        }
        POPW.setPalette('editorial');
        return res;
      });
      const nz = Object.entries(eq).filter(([, v]) => v !== 0);
      if (nz.length) bad++;
      console.log(`pass-through: ${Object.keys(eq).length} comparisons (lapStack 3 seeds x 3 scales x full / n 4 rot .1, stackItem x 9 kinds; both palettes), differing ${nz.length}${nz.length ? ' ' + nz.map(([k, v]) => k + ' ' + v).join('; ') : ''}`);
    }
    await p.close();
  }
  await b.close();
  console.log(bad ? 'FAIL' : `OK: short02/kit/world.js leaves every Ep01 act frame identical (${total} frames, 0 px) and POPW gains only short02`);
})();
