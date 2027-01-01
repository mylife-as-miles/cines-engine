#!/usr/bin/env node
// Render a canvas page (window.draw(mode, t), window.READY; the contract of the skill's canvas_render.js) to an alpha
// layer or stills. Adds what tools/assemble.py needs: a URL hash for parameters and a plan (window.PLAN).
//   node tools/page_render.js <page.html> seq <mode> <t0> <t1> <out.mov> [--hash a=1&b=2] [--plan plan.json] [--fps 24] [--size 1920x1080]
//   node tools/page_render.js <page.html> still <mode> <t> <out.png> [--hash ...] [--bg plate.png]
// The .mov is QuickTime RLE (RGB with alpha): no YUV matrix is involved; the assembler converts to BT.709 itself.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1]; argv.splice(i, 2); i--; }
const [page, cmd, ...rest] = argv;
const fps = +(opt.fps || 24), [W, H] = (opt.size || '1920x1080').split('x').map(Number);

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await p.goto('file://' + path.resolve(page) + (opt.hash ? '#' + opt.hash : ''));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  if (opt.plan) await p.evaluate(plan => { window.PLAN = plan; }, JSON.parse(fs.readFileSync(opt.plan, 'utf8')));
  if (opt.bg) await p.evaluate(u => window.setBG ? window.setBG(u) : null, 'file://' + path.resolve(opt.bg));
  const shot = async (mode, t) => Buffer.from((await p.evaluate(([m, t]) => { window.draw(m, t); return document.getElementById('c').toDataURL('image/png'); }, [mode, t])).split(',')[1], 'base64');
  if (cmd === 'still') {
    const [mode, t, out] = rest; fs.writeFileSync(out, await shot(mode, +t)); console.log('wrote', out);
  } else if (cmd === 'seq') {
    const [mode, t0, t1, out] = rest, n = Math.round((+t1 - +t0) * fps);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', String(fps), '-i', '-', '-c:v', 'qtrle', '-threads', '2', out],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { const b = await shot(mode, +t0 + i / fps); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code) { console.error('ffmpeg exited', code); process.exitCode = 1; }
    console.log(mode, n, 'frames ->', out);
  } else { console.error(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 6).join('\n')); process.exitCode = 2; }
  if (errors.length) { console.error('page errors:', errors.slice(0, 5)); process.exitCode = 1; }
  await browser.close();
})();
