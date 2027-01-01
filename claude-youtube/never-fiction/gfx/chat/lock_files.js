#!/usr/bin/env node
// The lock screen of her phone as two files for her_kitchen (shot 2.14b), 1170 wide: node gfx/chat/lock_files.js <folder>   (then gfx/chat/lock_round.py cuts the corners)
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 390, height: 865 }, deviceScaleFactor: 3 });
  await p.goto('file://' + path.join(__dirname, 'chat.html')); await p.waitForFunction(() => window.READY === true);
  for (const [m, f] of [['lock_her_empty', 'lock_empty'], ['lock_her', 'lock_card']]) { await p.evaluate(m => { window.CUE.msg = -8; window.draw(m, 0); }, m); await p.screenshot({ path: path.join(process.argv[2], f + '.png') }); }
  await b.close();
})();
