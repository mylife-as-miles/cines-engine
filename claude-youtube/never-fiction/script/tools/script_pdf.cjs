#!/usr/bin/env node
// The script as a PDF made for reading on a phone: one narrow page after another, big type, real voices set apart.
//   node script/tools/script_pdf.cjs script/script.json out/script/THE_SCRIPT.pdf [--png out/script/pages]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [, , src, out] = process.argv;
const png = process.argv.includes('--png') ? process.argv[process.argv.indexOf('--png') + 1] : null;
const ROOT = path.resolve(__dirname, '../..'), S = JSON.parse(fs.readFileSync(src, 'utf8'));
const esc = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\*(.+?)\*/g, '<i>$1</i>');
const font = (f) => 'data:font/ttf;base64,' + fs.readFileSync(path.join(ROOT, 'gfx/fonts', f)).toString('base64');
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
let t = 0, body = '', open = false;
for (const r of S.rows) {
  if (r.chapter_start) {
    body += `<h2><span>${clock(t)}</span>${esc(r.chapter_start)}</h2>`;
  }
  if (r.see) body += `<p class="see">${esc(r.see)}</p>`;
  if (r.kind === 'n') body += `<p class="n">${esc(r.say)}</p>`;
  if (r.kind === 'q') body += `<div class="q"><b>${esc(r.who)}</b><p>${esc(r.say)}</p></div>`;
  if (r.kind === 'v') body += `<div class="v"><b>${esc(r.who)}</b><p>${/^[(“]/.test(r.say) ? esc(r.say) : '“' + esc(r.say) + '”'}</p>${r.without ? `<p class="w">Without the recording: ${esc(r.without)}</p>` : ''}</div>`;
  if (r.kind === 't') body += `<div class="t">${esc(r.say)}</div>`;
  if (r.kind === 'b') body += `<p class="b">${esc(r.say)}</p>`;
  t += r.sec || 0;
}
const html = `<!doctype html><meta charset="utf8"><style>
@font-face{font-family:Serif;src:url(${font('stix/STIXTwoText[wght].ttf')});font-weight:400 700}
@font-face{font-family:Serif;font-style:italic;src:url(${font('stix/STIXTwoText-Italic[wght].ttf')});font-weight:400 700}
@font-face{font-family:Sans;src:url(${font(fs.readdirSync(path.join(ROOT, 'gfx/fonts/publicsans')).filter((f) => /\.ttf$/.test(f) && !/Italic/.test(f)).map((f) => 'publicsans/' + f)[0])});font-weight:300 800}
@page{size:390px 780px;margin:34px 26px 40px}
*{box-sizing:border-box} html{-webkit-print-color-adjust:exact} body{margin:0;background:#fff;color:#1d1916;font:400 20.5px/1.48 Serif}
h1{font:600 33px/1.12 Serif;margin:70px 0 10px} .by{font:500 14px/1.5 Sans;color:#6d6259;margin:0 0 26px}
.note{font:400 15px/1.5 Sans;color:#3d352f;border-top:1px solid #d9cfc2;padding-top:14px;margin:0 0 10px} .key{font:400 14px/1.5 Sans;color:#3d352f}
h2{font:600 25px/1.2 Serif;margin:0 0 16px;padding-top:6px;break-before:page;color:#1d1916} h2 span{display:block;font:600 13px/1.6 Sans;color:#9a6b1f;letter-spacing:.02em}
p{margin:0 0 13px;break-inside:avoid} .see{font:400 13px/1.45 Sans;color:#5f7077;margin:16px 0 6px;break-after:avoid}
.v,.q{break-inside:avoid;margin:16px 0 18px;padding:11px 14px 11px;border-left:5px solid #c58a2b;background:#faf3e6} .q{border-left-color:#8d99a0;background:#f2f4f5}
.v b,.q b{font:600 13.5px/1.4 Sans;color:#7d5514;display:block;margin-bottom:4px} .q b{color:#4c5a61} .v p,.q p{margin:0;font-size:19.5px;line-height:1.42} .v .w{font:400 13px/1.45 Sans;color:#6d6259;margin-top:8px}
.t{text-align:center;font:600 25px/1.2 Serif;margin:30px 0;padding:22px 0;border-top:1px solid #1d1916;border-bottom:1px solid #1d1916;break-inside:avoid} .b{font:italic 400 15px/1.5 Serif;color:#7b7068;text-align:center;margin:18px 0}
</style><h1>${esc(S.title)}</h1><p class="by">${esc(S.by)}</p>${(S.note || []).map((n) => `<p class="note">${esc(n)}</p>`).join('')}${body}`;
(async () => {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const b = await chromium.launch(), p = await b.newPage();
  await p.setContent(html, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
  await b.close();
  if (png) { fs.mkdirSync(png, { recursive: true }); require('child_process').execFileSync('pdftoppm', ['-r', '110', '-png', out, path.join(png, 'p')]); }
  console.log(out, clock(t));
})();
