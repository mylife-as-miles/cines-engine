// Usage (from the ep02 folder, through the team lock; one browser for the whole run):
//   chromium_turn.sh node kit/sheets/all/scenes_run.js [--json out.json] [--marks dir] [--dry] all | sheet | left | <scene id or name> ...
//     all      every scene of kit/sheets/all/scenes.html -> kit/sheets/all/scene_<nn>_<name>.png (1920 x 1080)
//     sheet    the contact sheet, every scene, 8 across -> kit/sheets/all/scenes_sheet.png (2560 wide)
//     sheetKofN  part K of N, 5 across (each frame about 480 px wide) -> kit/sheets/all/scenes_sheet_K.png
//     left     Nora facing left -> kit/sheets/all/nora_left.png (2560 wide)
//     --json   also write every scene's window.MEASURE (the numbers) to that file
//     --marks  also shoot each scene with ?marks=1 (the measured points) into that folder (staging only)
//     --dry    no PNGs of scenes: numbers only
// Reads the kits, writes only PNGs here and the JSON you name. Deterministic pages; no network.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const argv = process.argv.slice(2); let json = null, marks = null, dry = false; const want = [];
  for (let i = 0; i < argv.length; i++) { if (argv[i] === '--json') json = argv[++i]; else if (argv[i] === '--marks') marks = argv[++i]; else if (argv[i] === '--dry') dry = true; else want.push(argv[i]); }
  const dir = __dirname, url = 'file://' + path.join(dir, 'scenes.html');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  let errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 400)); });
  const open = async q => { errs = []; await page.goto(url + q); try { await page.waitForFunction(() => window.FRAME_READY === true, null, { timeout: 120000 }); } catch (e) { errs.push('FRAME_READY not set within 120 s'); } await page.waitForTimeout(150); return errs.slice(); };
  await open('?scene=none');
  const list = await page.evaluate(() => window.SCENE_LIST || []);
  const out = {}, log = [];
  const shootCanvas = async file => { const size = await page.evaluate(() => { const c = document.getElementById('c'); return [c.width, c.height]; }); await page.setViewportSize({ width: size[0], height: size[1] }); await page.waitForTimeout(100); await page.screenshot({ path: file, clip: { x: 0, y: 0, width: size[0], height: size[1] } }); return size; };
  for (const w of want) {
    const sm = /^sheet(?:(\d+)of(\d+))?$/.exec(w);
    if (sm) {   // sheet = all on one page (8 across); sheet2of4 = part 2 of 4 (5 across, each frame about 480 px wide)
      const part = sm[1] ? '&part=' + sm[1] + '&parts=' + sm[2] : '', file = path.join(dir, 'scenes_sheet' + (sm[1] ? '_' + sm[1] : '') + '.png');
      const e = await open('?sheet=1' + part), size = await shootCanvas(file); log.push((e.length ? 'ERR ' : 'ok  ') + file + ' ' + size.join('x') + (e.length ? '\n    ' + e.join('\n    ') : ''));
      await page.setViewportSize({ width: 1920, height: 1080 }); continue;
    }
    if (w === 'left') {
      const file = path.join(dir, 'nora_left.png'), e = await open('?left=1'), size = await shootCanvas(file); out.left = await page.evaluate(() => window.MEASURE || null);
      log.push((e.length ? 'ERR ' : 'ok  ') + file + ' ' + size.join('x') + (e.length ? '\n    ' + e.join('\n    ') : '')); await page.setViewportSize({ width: 1920, height: 1080 }); continue;
    }
    const pick = w === 'all' ? list : list.filter(s => s.id === w || s.name === w || s.n === w || s.n.replace(/[a-z]+$/, '') === w);
    if (!pick.length) { log.push('??  no scene ' + w); continue; }
    for (const s of pick) {
      const e = await open('?scene=' + s.id), file = path.join(dir, 'scene_' + s.id + '.png');
      if (!dry) await page.screenshot({ path: file });
      out[s.id] = await page.evaluate(() => window.MEASURE || null);
      if (marks) { await open('?scene=' + s.id + '&marks=1'); await page.screenshot({ path: path.join(marks, 'marks_' + s.id + '.png') }); }
      log.push((e.length || (out[s.id] && out[s.id].ERROR) ? 'ERR ' : 'ok  ') + s.id + (e.length ? '\n    ' + e.join('\n    ') : ''));
    }
  }
  await browser.close();
  if (json) fs.writeFileSync(json, JSON.stringify(out, null, 1));
  console.log(log.join('\n'));
})();
