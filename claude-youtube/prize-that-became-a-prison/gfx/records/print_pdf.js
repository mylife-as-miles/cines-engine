// node print_pdf.js : every *.html here to a one-page Letter PDF (Chromium's print, text kept as text for pdftotext)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const f of fs.readdirSync(__dirname).filter(f => f.endsWith('.html'))) {
    await p.goto('file://' + path.join(__dirname, f));
    await p.pdf({ path: path.join(__dirname, f.replace('.html', '.pdf')), format: 'Letter', printBackground: true,
                  margin: { top: '0.9in', bottom: '0.9in', left: '1.1in', right: '1.1in' } });
    console.log(f);
  }
  await b.close();
})();
