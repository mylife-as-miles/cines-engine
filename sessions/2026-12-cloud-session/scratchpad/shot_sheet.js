const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const html = require('fs').readFileSync(process.argv[2], 'utf8');
  const page = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + html + '</body></html>';
  for (const [w,h,name] of [[390,1600,'phone'],[1200,1000,'laptop']]) {
    const p = await b.newPage({viewport:{width:w,height:h}, deviceScaleFactor:1});
    const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
    await p.setContent(page, {waitUntil:'load'});
    await p.waitForTimeout(500);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    await p.screenshot({path:`sheet_${name}.png`});
    console.log(name, 'scrollWidth', sw, 'errors', JSON.stringify(errs));
  }
  await b.close();
})();
