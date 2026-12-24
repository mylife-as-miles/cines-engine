const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const scheme of ['dark','light']) {
    const p = await b.newPage({ viewport: { width: 400, height: 900 }, colorScheme: scheme, deviceScaleFactor: 1 });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + process.argv[2]);
    const info = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cards: document.querySelectorAll('article.card').length,
      takes: [...document.querySelectorAll('figure.take img')].map(i => i.naturalWidth + 'x' + i.naturalHeight),
      logs: [...document.querySelectorAll('article.card')].map(a => a.querySelectorAll('figure.take ~ ul li, figure.take + h3 + ul li').length),
      stars: (document.body.innerText.match(/\*/g)||[]).length, h1: document.querySelector('h1').innerText }));
    console.log(scheme, JSON.stringify(info), 'errors', errs.length);
    if (scheme==='dark') { await p.screenshot({ path: process.argv[3] + '/top2.png' });
      const c = await p.$('article.card#e04'); if (c) await c.screenshot({ path: process.argv[3] + '/card4.png' }); }
  }
  await b.close();
})();
