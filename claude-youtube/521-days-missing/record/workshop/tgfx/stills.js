#!/usr/bin/env node
// Time-group stills: one Chromium, many stills. node stills.js jobs.json (run from the film folder)
// jobs: [{page, hash?, items: [{mode, t, plan?, bg?, out}]}]; bg: an image path or "#rrggbb" (a layer is drawn over it,
// scaled to 1920x1080); without bg the page's canvas is written as is. JPEG (q 0.92).
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs'), path = require('path');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  let bad = 0;
  for (const job of jobs) {
    const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    await p.goto('file://' + path.resolve(job.page) + (job.hash ? '#' + job.hash : ''));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
    for (const it of job.items) {
      const bg = it.bg && !it.bg.startsWith('#') ? 'file://' + path.resolve(it.bg) : it.bg || null;
      const url = await p.evaluate(async ([m, t, plan, bg]) => {
        window.PLAN = plan || {};
        window.draw(m, t);
        const c = document.getElementById('c');
        if (!bg) return c.toDataURL('image/jpeg', 0.92);
        const o = document.createElement('canvas'); o.width = 1920; o.height = 1080; const g = o.getContext('2d');
        if (bg.startsWith('#')) { g.fillStyle = bg; g.fillRect(0, 0, 1920, 1080); }
        else { const im = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = bg; });
          if (im) g.drawImage(im, 0, 0, 1920, 1080); }
        g.drawImage(c, 0, 0, 1920, 1080); return o.toDataURL('image/jpeg', 0.92);
      }, [it.mode, +it.t, it.plan, bg]);
      fs.mkdirSync(path.dirname(it.out), { recursive: true });
      fs.writeFileSync(it.out, Buffer.from(url.split(',')[1], 'base64'));
    }
    if (errors.length) { bad++; console.error(job.page, 'errors:', errors.slice(0, 5)); }
    console.log(job.page, job.items.length, 'stills');
    await p.close();
  }
  await browser.close();
  process.exitCode = bad ? 1 : 0;
})();
