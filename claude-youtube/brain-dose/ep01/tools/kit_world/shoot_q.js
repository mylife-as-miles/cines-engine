// node shoot_q.js "page.html?query" out.png [w h]
const { chromium } = require('playwright');
(async () => {
  const [url, out, w = '1920', h = '1080'] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); else if (process.env.LOG) console.log('log: ' + m.text()); });
  await p.goto('file://' + url);
  await p.waitForFunction(() => window.FRAME_READY === true, null, { timeout: 20000 });
  await p.screenshot({ path: out });
  await b.close();
  const logs=[];console.log(errs.length ? errs.join('\n') : 'ok ' + out);
})();
