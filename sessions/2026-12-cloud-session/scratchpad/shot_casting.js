const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 400, height: 900 }, deviceScaleFactor: 1 });
  const html = require('fs').readFileSync(process.argv[2], 'utf8');
  await p.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + html + '</body></html>');
  await p.waitForTimeout(800);
  const w = await p.evaluate(() => document.documentElement.scrollWidth);
  console.log('scrollWidth', w);
  await p.screenshot({ path: process.argv[3], clip: { x: 0, y: 0, width: 400, height: 2600 }, fullPage: true });
  await b.close();
})();
