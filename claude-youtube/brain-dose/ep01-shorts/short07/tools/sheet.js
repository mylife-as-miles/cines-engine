#!/usr/bin/env node
// Look-development stills for short07/kit: node tools/sheet.js NAME [NAME ...] -> out/sheets/NAME.png (src/sheet07.html).
// Opens Chromium: run it through the team lock (chromium_turn.sh).
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..');
(async () => {
  const { chromium } = require('playwright');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 2160, height: 1920 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  try {
    await p.goto('file://' + path.join(DIR, 'src', 'sheet07.html'));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
    fs.mkdirSync(path.join(DIR, 'out', 'sheets'), { recursive: true });
    for (const n of process.argv.slice(2)) {
      const d = await p.evaluate(n => window.sheet(n), n);
      fs.writeFileSync(path.join(DIR, 'out', 'sheets', n + '.png'), Buffer.from(d.split(',')[1], 'base64'));
      console.log('out/sheets/' + n + '.png');
    }
  } finally { await b.close(); if (errs.length) { console.log('errors:', errs.slice(0, 5)); process.exitCode = 1; } }
})();
