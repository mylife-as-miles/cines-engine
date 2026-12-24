// full-page screenshot of a local HTML file, cut into pieces of at most MAXH px (as JPGs)
const { chromium } = require('playwright');
const [,, html, outPrefix, maxh] = process.argv;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1170, height: 900 }, deviceScaleFactor: 1.5 });
  await p.goto('file://' + html); await p.waitForTimeout(400);
  const H = await p.evaluate(() => document.documentElement.scrollHeight); const M = +(maxh || 2200); let n = 0;
  for (let y = 0; y < H; y += M) { n++; await p.screenshot({ path: `${outPrefix}_${String(n).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 82, fullPage: true, clip: { x: 0, y, width: 1170, height: Math.min(M, H - y) } }); }
  console.log(outPrefix, H, n); await b.close();
})();
