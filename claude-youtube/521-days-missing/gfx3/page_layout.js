#!/usr/bin/env node
// The page world's type, laid out by gfx/articles.html itself, so the sheets of paper carry exactly the words, line
// breaks and redaction bars the 2D page draws (data from gfx/data/articles.json).
//   node gfx3/page_layout.js out.json
// Writes per card: its height, date line, photo slot and every atom: {x, y (baseline), w, st, text | mask, mark}.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const out = process.argv[2];
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + path.resolve(__dirname, '../gfx/articles.html'));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  const res = await p.evaluate(() => {
    const name = st => (st === ST.date ? 'date' : st === ST.head ? 'head' : 'body');
    const cards = {};
    for (const id of Object.keys(DATA.cards)) {
      const L = layoutCard(id);
      cards[id] = { h: L.h, date: L.date, dateAt: L.dateAt, photo: L.photo,
        items: L.items.map(it => ({ x: it.x, y: it.y, w: it.w, st: name(it.st), ...(it.mask ? { mask: it.mask } : { text: it.text }), ...(it.mark ? { mark: it.mark } : {}) })) };
    }
    return { CW, PAD, ST, MASKW, cards };
  });
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
  console.log('wrote', out, Object.keys(res.cards).join(' '));
  await browser.close();
})();
