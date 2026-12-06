// Compile the bible's sheets into one PDF, one 16:9 page per sheet, in order.
// Usage (from ep01/bible/): node build_pdf.js [out.pdf]
// Takes sheets/00_*.png to 09_*.png; lists any sheet that is missing and stops, so a PDF never ships short.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const here = __dirname;
  const out = path.resolve(process.argv[2] || path.join(here, 'Brain_Dose_Ep01_Production_Bible.pdf'));
  const files = fs.readdirSync(path.join(here, 'sheets')).filter(f => /^\d\d_.*\.png$/.test(f)).sort();
  const want = ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09'];
  const missing = want.filter(n => !files.some(f => f.startsWith(n + '_')));
  if (missing.length && !process.env.ALLOW_PARTIAL) { console.error('missing sheets: ' + missing.join(', ')); process.exit(2); }
  const pages = want.map(n => files.find(f => f.startsWith(n + '_'))).filter(Boolean);
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    @page { size: 2560px 1440px; margin: 0 }
    html, body { margin: 0; padding: 0 }
    img { display: block; width: 2560px; height: 1440px; page-break-after: always; break-after: page }
    img:last-child { page-break-after: auto; break-after: auto }
  </style></head><body>${pages.map(f => `<img src="file://${path.join(here, 'sheets', f)}">`).join('')}</body></html>`;
  const tmp = path.join(here, '.pdf_build.html');
  fs.writeFileSync(tmp, html);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + tmp, { waitUntil: 'load' });
  await page.pdf({ path: out, width: '2560px', height: '1440px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await browser.close();
  fs.unlinkSync(tmp);
  console.log(`ok ${out} (${pages.length} pages: ${pages.join(', ')})`);
})();
