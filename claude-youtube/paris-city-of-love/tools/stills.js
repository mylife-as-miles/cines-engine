// Render style frames: node tools/stills.js out/looks  (writes <look>_<scene>.jpg and a board)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const out = process.argv[2] || 'out/looks'; fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const look of ['A', 'B', 'C']) for (const scene of ['hook', 'chimney', 'locks']) {
    await page.goto('file://' + path.resolve(__dirname, '../src/looks.html') + `?look=${look}&scene=${scene}`);
    await page.waitForFunction(() => document.title === 'ready');
    await page.locator('canvas').screenshot({ path: `${out}/${look}_${scene}.jpg`, type: 'jpeg', quality: 90 });
  }
  await b.close();
})();
