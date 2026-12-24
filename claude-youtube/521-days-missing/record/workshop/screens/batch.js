#!/usr/bin/env node
// Batch stills for the screens pages, one Chromium for the whole list (same contract as tools/page_render.js).
//   node batch.js jobs.json      jobs: [{page, mode, t, out, plan?, bg?}]; out .png (lossless) or .jpg (q 0.92)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  let cur = null;
  for (const j of jobs) {
    if (j.page !== cur) { await p.goto('file://' + path.resolve(j.page)); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 }); cur = j.page; }
    await p.evaluate(plan => { window.PLAN = plan || undefined; }, j.plan || null);
    if (j.bg) await p.evaluate(u => window.setBG ? window.setBG(u) : null, 'file://' + path.resolve(j.bg));
    else await p.evaluate(() => window.setBG ? window.setBG(null) : null);
    const jpg = /\.jpe?g$/i.test(j.out);
    const data = await p.evaluate(([m, t, jpg]) => { window.draw(m, t); const c = document.getElementById('c');
      if (!jpg) return c.toDataURL('image/png');
      const o = document.createElement('canvas'); o.width = c.width; o.height = c.height; const g = o.getContext('2d');
      g.fillStyle = '#000'; g.fillRect(0, 0, o.width, o.height); g.drawImage(c, 0, 0); return o.toDataURL('image/jpeg', 0.92); }, [j.mode, j.t, jpg]);
    fs.mkdirSync(path.dirname(j.out), { recursive: true });
    fs.writeFileSync(j.out, Buffer.from(data.split(',')[1], 'base64'));
    console.log('wrote', j.out);
  }
  if (errors.length) { console.error('page errors:', errors.slice(0, 8)); process.exitCode = 1; }
  await browser.close();
})();
