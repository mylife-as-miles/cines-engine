#!/usr/bin/env node
// Batch stills of a canvas page in one Chromium: node type_stills.js <page.html> <jobs.json> [--only substr]
// jobs: [{out, mode, t, hash, bg, plan}] ; writes JPEG (q 0.9) over bg (an image) or over a flat dark ground.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [page, jobsFile, flag, only] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8')).filter(j => !(flag === '--only' && only) || j.out.includes(only));
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-gpu', '--disk-cache-size=1'] });
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  for (const j of jobs) {
    await p.goto('about:blank');
    await p.goto('file://' + path.resolve(page) + '#' + (j.hash || ''));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
    if (j.plan) await p.evaluate(plan => { window.PLAN = plan; }, j.plan);
    if (j.bg) await p.evaluate(u => window.setBG(u), 'file://' + path.resolve(j.bg));
    const data = await p.evaluate(([m, t, hasBg]) => {
      window.draw(m, t);
      const c = document.getElementById('c'), o = document.createElement('canvas'); o.width = c.width; o.height = c.height;
      const x = o.getContext('2d'); if (!hasBg) { x.fillStyle = '#0b0d11'; x.fillRect(0, 0, o.width, o.height); }
      x.drawImage(c, 0, 0); return o.toDataURL('image/jpeg', 0.9);
    }, [j.mode, +j.t, !!j.bg]);
    fs.writeFileSync(j.out, Buffer.from(data.split(',')[1], 'base64'));
    console.log('wrote', j.out);
  }
  if (errors.length) { console.error('page errors:', errors.slice(0, 5)); process.exitCode = 1; }
  await browser.close();
})();
