// Brain Dose channel art: renders channel_art.html and writes every piece to ../out/ (PNG, the board as JPG).
// Usage: node render.js            (waits until no other chrome-headless-shell is running, then one page)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');

const busy = () => { try { return execFileSync('pgrep', ['-f', 'chrome-headless-shell'], { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim().length > 0; } catch (e) { return false; } };
(async () => {
  const t0 = Date.now();
  while (busy()) { if (Date.now() - t0 > 45 * 60e3) { console.log('another render is still running after 45 min; giving up'); process.exit(3); } await new Promise(r => setTimeout(r, 4000)); }
  const outDir = path.resolve(__dirname, '../out'); fs.mkdirSync(path.join(outDir, 'check'), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'channel_art.html'));
  await page.waitForFunction(() => window.FRAME_READY === true, null, { timeout: 180000 });
  const { OUT, CHECK } = await page.evaluate(() => ({ OUT: window.OUT, CHECK: window.CHECK }));
  await browser.close();
  for (const [name, url] of Object.entries(OUT)) {
    const buf = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'); fs.writeFileSync(path.join(outDir, name), buf);
    console.log(name.padEnd(48), (buf.length / 1024).toFixed(0).padStart(6), 'KB');
  }
  fs.writeFileSync(path.join(outDir, 'check', 'check.json'), JSON.stringify(CHECK, null, 1));
  if (CHECK.err) console.log('PAGE ERROR', CHECK.err);
  const bad = (CHECK.texts || []).filter(t => !t.inSafe); console.log('words:', (CHECK.texts || []).length, 'outside the safe area / circle:', bad.length ? JSON.stringify(bad) : 0);
  if (errs.length) console.log(errs.join('\n'));
})();
