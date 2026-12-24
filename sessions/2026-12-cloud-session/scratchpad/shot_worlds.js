const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const scheme of ['dark', 'light']) {
    const p = await b.newPage({ viewport: { width: 400, height: 860 }, deviceScaleFactor: 1, colorScheme: scheme });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + process.argv[2] + '/princes-worlds/index.html');
    await p.waitForTimeout(700);
    const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cards: document.querySelectorAll('.card').length,
      sk: document.querySelectorAll('svg.sketch').length, pre: [...document.querySelectorAll('pre')].map(x => x.textContent.length),
      stars: (document.body.innerText.match(/\*/g) || []).length }));
    console.log(scheme, JSON.stringify(m), 'errors:', errs.length);
    if (scheme === 'dark') {
      await p.screenshot({ path: 'worlds_top.png' });
      for (const id of ['e01', 'e02', 'e03', 'e04']) {
        const el = await p.$('#' + id + ' .look'); await el.screenshot({ path: 'worlds_' + id + '.png' });
      }
    }
    await p.close();
  }
  await b.close();
})();
