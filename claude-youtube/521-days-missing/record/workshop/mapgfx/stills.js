// batch stills: node stills.js <page.html> <outdir> <prefix> mode:t[,t...] [mode:t ...] [--plan json] [--png]
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
const a = process.argv.slice(2); let plan = null, png = false;
for (let i = 0; i < a.length; i++) { if (a[i] === '--plan') { plan = JSON.parse(a[i + 1]); a.splice(i, 2); i--; } else if (a[i] === '--png') { png = true; a.splice(i, 1); i--; } }
const [page, out, prefix, ...jobs] = a;
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(page));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  if (plan) await p.evaluate(pl => { window.PLAN = pl; }, plan);
  for (const j of jobs) { const [mode, ts] = j.split(':');
    for (const t of ts.split(',')) {
      const t0 = Date.now();
      const d = await p.evaluate(([m, t, png]) => { window.draw(m, t); return document.getElementById('c').toDataURL(png ? 'image/png' : 'image/jpeg', 0.9); }, [mode, +t, png]);
      const f = path.join(out, `${prefix}${mode}_${t}.${png ? 'png' : 'jpg'}`); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64'));
      console.log(f, Date.now() - t0, 'ms'); } }
  if (errs.length) console.error('page errors:', errs.slice(0, 8));
  await b.close();
})();
