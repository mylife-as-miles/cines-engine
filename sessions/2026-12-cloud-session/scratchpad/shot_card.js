const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  await p.goto('file://' + process.argv[2]);
  const card = p.locator(':has(> .copybar)', { hasText: 'Witness, experience' }).first();
  await card.scrollIntoViewIfNeeded();
  await card.screenshot({ path: 'tx2_card.png' });
  console.log(await card.evaluate(e => e.className + ' ' + Math.round(e.getBoundingClientRect().height)));
  await p.locator('p.lede').nth(1).screenshot({ path: 'tx2_lede.png' });
  await b.close();
})();
