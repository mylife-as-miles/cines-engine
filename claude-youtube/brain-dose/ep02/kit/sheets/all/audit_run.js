// Usage (from the ep02 folder, through the team lock):
//   chromium_turn.sh node kit/sheets/all/audit_run.js <result.json> [sheet.png] [view]      (view 2 = the second sheet)
// Opens kit/sheets/all/audit_requests.html, waits for window.READY, writes window.RESULT as JSON and, if asked,
// the evidence canvas as a PNG. Reads only.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [out, png, view] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'audit_requests.html') + (view ? '?view=' + view : ''));
  try { await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 }); } catch (e) { errs.push('READY not set within 120 s'); }
  const res = await page.evaluate(() => ({ RESULT: window.RESULT || null, EVIDENCE: window.EVIDENCE || null }));
  res.pageErrors = errs;
  if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
  if (png) await page.screenshot({ path: png });
  await browser.close();
  console.log((errs.length ? errs.join('\n') + '\n' : '') + 'keys: ' + Object.keys(res.RESULT || {}).join(', '));
})();
