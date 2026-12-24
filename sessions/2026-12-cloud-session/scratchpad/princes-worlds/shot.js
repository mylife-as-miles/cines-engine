const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const scheme of ['dark','light']) {
    const p = await b.newPage({ viewport: { width: 400, height: 900 }, colorScheme: scheme, deviceScaleFactor: 2 });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + process.argv[2]);
    const info = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cards: document.querySelectorAll('article.card').length,
      svgs: document.querySelectorAll('svg.sketch').length, stars: (document.body.innerText.match(/\*/g)||[]).length,
      h1: document.querySelector('h1').innerText, chars: [...document.querySelectorAll('summary span')].map(s=>s.innerText) }));
    console.log(scheme, JSON.stringify(info), 'errors', errs.length);
    if (scheme==='dark') { const els = await p.$$('svg.sketch'); let i=0; for (const e of els) { await e.screenshot({ path: `diag_${++i}.png` }); } 
      await p.screenshot({ path: 'top_dark.png' }); }
  }
  await b.close();
})();
