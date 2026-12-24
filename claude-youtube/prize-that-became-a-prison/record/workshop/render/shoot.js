// Renders saved HTML copies offline at 1920x1080: one shot of the page top,
// one shot with the key passage centred. Network requests are blocked, so
// only what is in the saved file is drawn.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path');

const dir = process.argv[2];
const jobs = JSON.parse(process.argv[3]);

(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, javaScriptEnabled: false });
  for (const [name, phrase] of jobs) {
    const page = await ctx.newPage();
    await page.route('**/*', r => {
      const u = r.request().url();
      return (u.startsWith('file:') || u.startsWith('data:')) ? r.continue() : r.abort();
    });
    const file = 'file://' + path.join(dir, name + '.html');
    try {
      await page.goto(file, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.screenshot({ path: path.join(dir, name + '.top.png') });
      const found = await page.evaluate((p) => {
        const sel = window.getSelection();
        sel.removeAllRanges();
        if (!window.find(p, true, false, true)) return false;
        const rect = sel.getRangeAt(0).getBoundingClientRect();
        window.scrollBy(0, rect.top - window.innerHeight / 2);
        sel.removeAllRanges();
        return true;
      }, phrase);
      if (found) await page.screenshot({ path: path.join(dir, name + '.passage.png') });
      console.log(name, 'top ok', found ? 'passage ok' : 'PASSAGE NOT FOUND');
    } catch (e) {
      console.log(name, 'ERROR', e.message.split('\n')[0]);
    }
    await page.close();
  }
  await browser.close();
})();
