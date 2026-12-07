#!/usr/bin/env node
// Short 02's render tool (9:16, 1080x1920, 24 fps). Owner: Look B. Adapted from ep01/src/render_ep.js by way of
// short01/tools/render_short.js. Run from anywhere. Every command that opens Chromium runs under the team lock:
//   /tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh node tools/render_s02.js ...
//
//   render                 frames [0, N) -> out/short02_part.mkv (lossless RGB H.264); refused if the page drew a
//                          stand-in (S02.standin)
//   render --from F --to F a preview span -> out/preview/short02_F_F'.mkv (stand-ins allowed)
//   picture [--preview]    out/short02_part.mkv -> out/short02_picture.mp4 (silent delivery encode: bt709, yuv420p,
//                          CRF 16, faststart); --preview encodes the newest preview to out/short02_preview.mp4
//   cues                   window.CUES -> design/cues.json
//   stills F [F ...]       exact frames -> out/stills/f<F>.png (prints the stand-ins each drew)
//   board out.jpg [--cols 4] "F|shot|label" ...   stills of those frames, then a contact sheet (the board)
//   on2s video cues.json   odd-frame changes outside the 1s windows and cuts
//   sheet video out.jpg [--cols 6] "F|shot|label" ...   contact sheet of exact frames of a video
//   sheetp out.jpg [--cols 6] "F|shot|label" ...        the same from out/stills PNGs
//   eval '<expr>'          evaluate an expression in the page (after READY) and print it as JSON
//   timing                 audio/vo/words.json + lines.json (Sound) -> src/s02_timing.js (no Chromium); then cues,
//                          render, picture
// Delivery: Sound muxes the mix onto out/short02_picture.mp4.
const fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'out'), FPS = 24, WD = 1080, HT = 1920;
const PAGE = 'src/short02.html', MODE = 'short02';
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { const k = argv[i].slice(2), v = argv[i + 1]; if (v == null || v.startsWith('--')) { opt[k] = true; argv.splice(i, 1); } else { opt[k] = v; argv.splice(i, 2); } i--; }
const [cmd, ...rest] = argv;
const DELIVERY = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', '-movflags', '+faststart'];
const OPTIONAL = /shorts_(people|world)\.js|kit\/world\.js|ERR_FILE_NOT_FOUND|Failed to load resource/;

async function withPage(fn) {
  const { chromium } = require('playwright');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: WD, height: HT } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !OPTIONAL.test(m.text())) errs.push(m.type() + ': ' + m.text()); });
  try {
    await p.goto('file://' + path.join(DIR, PAGE));
    await p.waitForFunction(() => window.READY === true || window.BOOT_ERROR, null, { timeout: 120000 });
    const be = await p.evaluate(() => window.BOOT_ERROR || null); if (be) throw new Error('boot: ' + be);
    return await fn(p);
  } finally { await b.close(); if (errs.length) { console.log('page messages:', errs.slice(0, 8)); if (errs.some(e => !e.startsWith('warning'))) process.exitCode = 1; } }
}
const png = async (p, f) => Buffer.from((await p.evaluate(([m, f]) => { window.draw(m, f / 24); return document.getElementById('c').toDataURL('image/png'); }, [MODE, f])).split(',')[1], 'base64');
function frames(file) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', file], { encoding: 'utf8' });
  return parseInt(r.stdout, 10);
}

async function render() {
  const t = Date.now();
  await withPage(async p => {
    const N = await p.evaluate(() => window.CUES.frames);
    const f0 = opt.from != null ? +opt.from : 0, f1 = opt.to != null ? Math.min(N, +opt.to) : N, preview = opt.from != null || opt.to != null;
    if (f1 <= f0) throw new Error(`span [${f0}, ${f1}) empty`);
    const out = preview ? path.join(OUT, 'preview', `short02_${f0}_${f1}.mkv`) : path.join(OUT, 'short02_part.mkv');
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const tmp = out + '.tmp.mkv';
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', String(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', '-pix_fmt', 'bgr24', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) {
      const buf = await png(p, f);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 240 === 0) console.log(`short02: frame ${f} (${f - f0}/${f1 - f0})`);
    }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code) throw new Error('ffmpeg exited ' + code);
    const used = await p.evaluate(() => window.S02.standinsUsed());
    if (used.length && !preview) { fs.rmSync(tmp, { force: true }); throw new Error(`stand-ins drawn (${used.join(', ')}): not a delivery part; render a --from/--to preview instead`); }
    if (used.length) console.log(`preview with stand-ins: ${used.join(', ')}`);
    const n2 = frames(tmp);
    if (n2 !== f1 - f0) throw new Error(`${n2} frames written, expected ${f1 - f0}`);
    fs.renameSync(tmp, out);
    console.log(`short02: [${f0}, ${f1}) ${n2} frames -> ${path.relative(DIR, out)} (${Math.round((Date.now() - t) / 1000)} s)`);
  });
}

function picture() {
  let src = path.join(OUT, 'short02_part.mkv');
  if (opt.preview) { const d = path.join(OUT, 'preview'); const fsx = fs.readdirSync(d).filter(f => f.endsWith('.mkv')).map(f => path.join(d, f)).sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs); src = fsx[0]; }
  if (!fs.existsSync(src)) throw new Error(path.relative(DIR, src) + ' missing (render it)');
  const C = JSON.parse(fs.readFileSync(path.join(DIR, 'design', 'cues.json'), 'utf8')), n0 = frames(src);
  if (!opt.preview && n0 !== C.frames) throw new Error(`part has ${n0} frames, cues.json says ${C.frames} (re-render it)`);
  const out = path.join(OUT, opt.preview ? 'short02_preview.mp4' : 'short02_picture.mp4');
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', src, ...DELIVERY, out], { stdio: 'inherit' });
  if (r.status) throw new Error('ffmpeg failed');
  console.log(`${path.relative(DIR, out)}: ${frames(out)} frames = ${(frames(out) / FPS).toFixed(3)} s`);
}

async function cues() {
  const C = await withPage(p => p.evaluate(() => window.CUES));
  fs.mkdirSync(path.join(DIR, 'design'), { recursive: true });
  fs.writeFileSync(path.join(DIR, 'design', 'cues.json'), JSON.stringify(C, null, 1) + '\n');
  console.log(`design/cues.json: ${C.cues.length} cues, ${C.cuts.length} cuts, ${C.ones.length} ones windows, ${C.frames} frames`);
}

async function stills(fs_, p0) {
  const dir = path.join(OUT, 'stills'); fs.mkdirSync(dir, { recursive: true });
  const go = async p => { for (const f of fs_.map(Number)) {
    await p.evaluate(() => window.S02.standinsReset());
    fs.writeFileSync(path.join(dir, `f${f}.png`), await png(p, f));
    const u = await p.evaluate(() => window.S02.standinsUsed()); if (u.length) console.log(`f${f} stand-ins: ${u.join(', ')}`);
  } };
  if (p0) await go(p0); else await withPage(go);
  console.log(fs_.length, 'stills ->', path.relative(DIR, dir));
}

function on2s(video, cuesFile) {
  const C = JSON.parse(fs.readFileSync(cuesFile, 'utf8')), off = +(opt.offset || 0), from = +(opt.from || 0), Wd = 135, Hd = 240;
  const raw = spawnSync('ffmpeg', ['-loglevel', 'error', '-i', video, '-vf', `scale=${Wd}:${Hd}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], { maxBuffer: 2 ** 33 }).stdout;
  const n = raw.length / (Wd * Hd), ones = (C.ones || []).map(o => [o.f0, o.f1]);
  const cuts = new Set((C.cuts || []).map(c => c.frame)), bad = [];
  for (let i = 1; i < n; i++) {
    const f = i + off; if (f % 2 === 0 || f < from || cuts.has(f) || ones.some(([a, b]) => f >= a && f <= b)) continue;
    let s = 0; const A = (i - 1) * Wd * Hd, B = i * Wd * Hd;
    for (let k = 0; k < Wd * Hd; k++) s += Math.abs(raw[B + k] - raw[A + k]);
    const m = s / (Wd * Hd); if (m > 0.05) bad.push([f, +(f / 24).toFixed(3), +m.toFixed(3)]);
  }
  console.log(n + ' frames; ' + bad.length + ' odd-frame changes outside 1s windows and cuts' + (bad.length ? ' (last ' + bad[bad.length - 1][0] + ')' : ''));
  bad.slice(0, 60).forEach(b => console.log(b.join('  ')));
}

const SHEET_PY = `
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
d, out, cols, rows, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), json.loads(sys.argv[4]), int(sys.argv[5])
TW, TH, LH, PAD = tw, tw * 16 // 9, 58, 10
R = (len(rows) + cols - 1) // cols
sh = Image.new('RGB', (cols * (TW + PAD) + PAD, R * (TH + LH + PAD) + PAD), (24, 24, 28))
try:
    f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception:
    f1 = f2 = ImageFont.load_default()
dr = ImageDraw.Draw(sh)
for i, r in enumerate(rows):
    im = Image.open(os.path.join(d, 'f%d.png' % r['f'])).convert('RGB').resize((TW, TH), Image.LANCZOS)
    x, y = PAD + (i % cols) * (TW + PAD), PAD + (i // cols) * (TH + LH + PAD)
    sh.paste(im, (x, y))
    dr.text((x + 4, y + TH + 4), "%s  %.2f s  f%d" % (r['shot'], r['f'] / 24, r['f']), font=f1, fill=(240, 220, 120))
    words, line, ly = r['label'].split(' '), '', y + TH + 25
    for w in words:
        if dr.textlength(line + ' ' + w, font=f2) > TW - 8 and line:
            dr.text((x + 4, ly), line, font=f2, fill=(230, 230, 230)); ly += 15; line = w
        else:
            line = (line + ' ' + w).strip()
    dr.text((x + 4, ly), line, font=f2, fill=(230, 230, 230))
sh.save(out, quality=90)
print(out, sh.size)
`;
function sheetFrom(dir, out, items) {
  const rows = items.map(s => { const [f, shot, label] = s.split('|'); return { f: +f, shot: shot || '', label: label || '' }; });
  const r = spawnSync('python3', ['-c', SHEET_PY, dir, out, String(+(opt.cols || 6)), JSON.stringify(rows), String(+(opt.tile || 300))], { stdio: 'inherit' });
  if (r.status) throw new Error('sheet failed');
}
function sheet(video, out, items) {
  const dir = path.join(OUT, 'stills', '.sheet'); fs.mkdirSync(dir, { recursive: true });
  for (const s of items) { const f = +s.split('|')[0]; spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', video, '-vf', `select=eq(n\\,${f - +(opt.offset || 0)})`, '-frames:v', '1', path.join(dir, `f${f}.png`)], { stdio: 'inherit' }); }
  sheetFrom(dir, out, items);
}
async function board(out, items) {
  await stills(items.map(s => s.split('|')[0]));
  sheetFrom(path.join(OUT, 'stills'), path.resolve(out), items);
}
function timing() {   // Sound's word timings -> the page's S02_TIMING (same shape as the provisional table, prov false)
  const vo = path.join(DIR, 'audio', 'vo'), wf = path.join(vo, 'words.json'), lf = path.join(vo, 'lines.json');
  const raw = fs.readFileSync(wf), W = JSON.parse(raw), L = JSON.parse(fs.readFileSync(lf, 'utf8'));
  const r3 = x => Math.round(x * 1000) / 1000, md5 = require('crypto').createHash('md5').update(raw).digest('hex');
  const words = W.map(w => ({ w: String(w.w).replace(/[^A-Za-z0-9'’-]/g, ''), line: w.line, t0: r3(w.t0), t1: r3(w.t1) }));
  const lines = L.lines.map(l => { const ws = words.filter(w => w.line === l.id); if (!ws.length) throw new Error('no words for ' + l.id); return { id: l.id, row: l.row, t0: ws[0].t0, t1: ws[ws.length - 1].t1, prov: false, text: l.text }; });
  const T = { source: `Sound's narration: audio/vo/words.json (md5 ${md5}; vo.wav ${L.duration} s, ${words.length} words)`, prov: false, vo: { file: 'audio/vo/vo.wav', duration: L.duration, wordsMd5: md5 }, lines, words };
  const out = path.join(DIR, 'src', 's02_timing.js');
  fs.writeFileSync(out, `/* S02_TIMING: Short 02's narration timing, GENERATED by tools/render_s02.js timing from Sound's audio/vo/words.json
 * and lines.json: do not edit by hand (re-run the command when the narration changes). Shape as Ep01's vo_timing.js:
 *   {source, lines: [{id, row, t0, t1, prov, text}], words: [{w, line, t0, t1}]}; times on the Short's clock (s).
 * The page takes every beat from S02.say(line, phrase), so every cue, cut and drawing moves with these words.
 */
(function (root) {
  'use strict';
  root.S02_TIMING = ${JSON.stringify(T)};
})(typeof window !== 'undefined' ? window : globalThis);
`);
  console.log(`${path.relative(DIR, out)}: ${lines.length} lines, ${words.length} words, last word ends ${lines[lines.length - 1].t1} s (vo.wav ${L.duration} s)`);
}
async function evalExpr(expr) {
  const r = await withPage(p => p.evaluate(e => { const v = (0, eval)(e); return JSON.stringify(v, (k, x) => typeof x === 'number' ? Math.round(x * 100) / 100 : x); }, expr));
  console.log(r);
}

(async () => {
  if (cmd === 'render') await render();
  else if (cmd === 'picture') picture();
  else if (cmd === 'cues') await cues();
  else if (cmd === 'stills') await stills(rest);
  else if (cmd === 'board') await board(rest[0], rest.slice(1));
  else if (cmd === 'on2s') on2s(rest[0], rest[1]);
  else if (cmd === 'sheet') sheet(rest[0], rest[1], rest.slice(2));
  else if (cmd === 'sheetp') sheetFrom(path.join(OUT, 'stills'), rest[0], rest.slice(1));
  else if (cmd === 'eval') await evalExpr(rest.join(' '));
  else if (cmd === 'timing') timing();
  else { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 21).join('\n')); process.exitCode = 1; }
})().catch(e => { console.error(e.message); process.exit(1); });
