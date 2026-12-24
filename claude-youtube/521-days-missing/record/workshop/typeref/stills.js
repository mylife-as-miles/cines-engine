// batch stills: node stills.js jobs.json  (one browser; jobs: [{page, hash, mode, t, bg, out}])
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  let n = 0;
  for (const j of jobs) {
    await p.goto('file://' + path.resolve(j.page) + '?v=' + (n++) + '#' + (j.hash || ''));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
    if (j.bg) await p.evaluate(u => window.setBG(u), 'file://' + path.resolve(j.bg));
    const ts = Array.isArray(j.t) ? j.t : [j.t];
    for (let k = 0; k < ts.length; k++) {
      const out = ts.length > 1 ? j.out.replace(/(\.\w+)$/, `_${String(ts[k]).replace('.', 'p')}$1`) : j.out;
      const jpg = out.endsWith('.jpg');
      const data = await p.evaluate(([m, t, jpg]) => { window.draw(m, t); return document.getElementById('c').toDataURL(jpg ? 'image/jpeg' : 'image/png', 0.9); }, [j.mode, ts[k], jpg]);
      fs.writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
    }
  }
  if (errors.length) console.error('page errors:', errors.slice(0, 8));
  console.log('stills', jobs.length);
  await b.close();
})();
