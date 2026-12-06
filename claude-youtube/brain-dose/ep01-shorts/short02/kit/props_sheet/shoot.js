// Render a sheet page's canvas #c to a PNG. Usage (one Chromium at a time, through the team's chromium_turn.sh):
//   node shoot.js page.html[?query] out.png
// The page sets window.READY = true when it has drawn (and window.ERRORS = [] for anything it wants reported).
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [page, out] = process.argv.slice(2);
  const [file, q] = page.split('?');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1200, height: 900 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(file) + (q ? '?' + q : ''));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  const url = await p.evaluate(() => document.getElementById('c').toDataURL('image/png'));
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64'));
  const info = await p.evaluate(() => window.INFO || null);
  if (info) console.log(JSON.stringify(info, null, 1));
  if (errs.length) { console.log('page errors:', errs.slice(0, 8)); process.exitCode = 1; }
  await b.close();
  console.log('wrote', out);
})();
