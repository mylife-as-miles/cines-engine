const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage();
  await p.goto('file://' + path.resolve('tools/type.html'));
  await p.waitForFunction(() => window.READY === true);
  const r = await p.evaluate(() => {
    const c = document.createElement('canvas').getContext('2d'); const out = {};
    for (const w of [200, 300, 400, 700, 800]) { c.font = `${w} 100px Archivo`; const m = c.measureText('H'); const d = c.measureText('0123456789'); const x = c.measureText('x');
      out[w] = { cap: m.actualBoundingBoxAscent, xh: x.actualBoundingBoxAscent, digits: [...'0123456789'].map(ch => +c.measureText(ch).width.toFixed(1)), fig: c.measureText('0').actualBoundingBoxAscent }; }
    c.font = '100px Archivo'; out.stretchSupported = 'fontStretch' in c; out.fvn = 'fontVariantNumeric' in c;
    return out; });
  console.log(JSON.stringify(r, null, 0)); await b.close(); })();
