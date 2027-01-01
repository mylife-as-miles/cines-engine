#!/usr/bin/env node
// The chat's screen as pictures, 1179x2535 (three device pixels to one of the page).
//   node gfx/chat/render.js still <keys|days> <t> <out.png>
//   node gfx/chat/render.js seq <keys|days> <frames> <out folder> [--cue dots=.12,msg=.95] [--fps 24]     # 00000.png ...
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const a = process.argv.slice(2), opt = {}; for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) { opt[a[i].slice(2)] = a[i + 1]; a.splice(i, 2); i--; }
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 393, height: 845 }, deviceScaleFactor: 3 });
  await p.goto('file://' + path.join(__dirname, 'chat.html')); await p.waitForFunction(() => window.READY === true);
  if (opt.cue) await p.evaluate(c => Object.assign(window.CUE, c), Object.fromEntries(opt.cue.split(',').map(q => [q.split('=')[0], +q.split('=')[1]])));
  const [cmd, mode, n, out] = a, shot = async (t, f) => { await p.evaluate(([m, t]) => window.draw(m, t), [mode, t]); await p.screenshot({ path: f }); };
  if (cmd === 'still') await shot(+n, out);
  else { fs.mkdirSync(out, { recursive: true }); for (let i = 0; i < +n; i++) await shot(i / (+(opt.fps || 24)), path.join(out, String(i).padStart(5, '0') + '.png')); }
  await b.close(); console.log(cmd, mode, 'done');
})();
