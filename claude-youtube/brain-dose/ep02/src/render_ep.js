#!/usr/bin/env node
// The director's render tool for the Episode 02 act pages (adapted from ep01/src/render_ep.js). Reads design/acts.json (node src/sync.js acts). Run from anywhere.
// One Chromium page at a time: never run two of these at once.
//
//   node src/render_ep.js render act2 [act3 ...]      each act's frames [f0, f1) -> out/parts/ep02_act<n>.mkv
//                                                     (lossless RGB H.264, exactly f1 - f0 frames, t = frame / 24);
//                                                     refused if the page drew a stand-in (EP.standin)
//   node src/render_ep.js render act2 --from F --to F a preview span (episode frames [F, F')) -> out/preview/act2_F_F'.mkv
//   node src/render_ep.js concat [--preview]          parts in act order -> out/ep02_full_picture.mp4 (the delivery
//                                                     encode, once: bt709 matrix, tags, yuv420p, CRF 16). Refuses a
//                                                     missing or short part; --preview fills a missing act with black
//                                                     -> out/ep02_full_preview.mp4 (never for delivery)
//   node src/render_ep.js stills act2 F [F ...]       exact frames -> out/stills/act2/f<F>.png
//   node src/render_ep.js board [act1 act2 ...] [--out out/board/board.jpg] [--cols 6]
//                                                     each page's window.BOARD ([{id, t, label}], one per shot) ->
//                                                     out/board/act<n>/<id>.png and one labelled sheet (stand-ins allowed)
//   node src/render_ep.js hash act2 F0 F1 out.json    canvas RGBA hash per frame (frame-identity proofs)
//   node src/render_ep.js on2s video.mp4 cues.json [--from F] [--offset F]
//                                                     odd-frame changes outside the 1s windows and cuts (on-2s check);
//                                                     --offset = the episode frame of the video's first frame
//   node src/render_ep.js sheet video.mp4 out.jpg [--cols 5] [--offset F] "F|shot|label" ...
//                                                     contact sheet of exact frames from a video (labels under each)
// Delivery: Sound muxes the mix onto out/ep02_full_picture.mp4 -> out/ep02_full.mp4 (Sound owns the mix and the mux).
const fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const EP_DIR = path.resolve(__dirname, '..'), OUT = path.join(EP_DIR, 'out'), FPS = 24;
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { const k = argv[i].slice(2), v = argv[i + 1]; if (v == null || v.startsWith('--')) { opt[k] = true; argv.splice(i, 1); } else { opt[k] = v; argv.splice(i, 2); } i--; }
const [cmd, ...rest] = argv;
const actsDoc = () => JSON.parse(fs.readFileSync(path.join(EP_DIR, 'design', 'acts.json'), 'utf8'));
const actOf = name => { const a = actsDoc().acts.find(a => 'act' + a.act === name || String(a.act) === String(name)); if (!a) throw new Error('no act ' + name + ' in design/acts.json'); return a; };
const DELIVERY = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', '-movflags', '+faststart'];

async function withPage(page, fn) {
  const { chromium } = require('playwright');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  try {
    await p.goto('file://' + path.join(EP_DIR, page));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
    return await fn(p);
  } finally { await b.close(); if (errs.length) { console.log('page errors:', errs.slice(0, 5)); process.exitCode = 1; } }
}
const png = async (p, mode, f) => Buffer.from((await p.evaluate(([m, f]) => { window.draw(m, f / 24); return document.getElementById('c').toDataURL('image/png'); }, [mode, f])).split(',')[1], 'base64');
function frames(file) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', file], { encoding: 'utf8' });
  return parseInt(r.stdout, 10);
}

async function render(names) {
  for (const n of names) {
    const a = actOf(n), f0 = opt.from != null ? +opt.from : a.f0, f1 = opt.to != null ? +opt.to : a.f1;
    if (f0 < a.f0 || f1 > a.f1 || f1 <= f0) throw new Error(`act ${a.act}: span [${f0}, ${f1}) outside [${a.f0}, ${a.f1})`);
    const preview = opt.from != null || opt.to != null;
    const out = preview ? path.join(OUT, 'preview', `act${a.act}_${f0}_${f1}.mkv`) : path.join(OUT, 'parts', `ep02_act${a.act}.mkv`);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const tmp = out + '.tmp.mkv', t = Date.now();
    await withPage(a.page, async p => {
      const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', String(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', '-pix_fmt', 'bgr24', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let f = f0; f < f1; f++) {
        const buf = await png(p, a.mode, f);
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
        if ((f - f0) % 240 === 0) console.log(`act ${a.act}: frame ${f} (${f - f0}/${f1 - f0})`);
      }
      ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
      if (code) throw new Error('ffmpeg exited ' + code);
      const used = await p.evaluate(() => (window.EP && window.EP.standinsUsed) ? window.EP.standinsUsed() : []);
      if (used.length && !preview) { fs.rmSync(tmp, { force: true }); throw new Error(`act ${a.act}: stand-ins drawn (${used.join(', ')}): not a delivery part; render a --from/--to preview instead`); }
      if (used.length) console.log(`act ${a.act}: preview with stand-ins: ${used.join(', ')}`);
    });
    const n2 = frames(tmp);
    if (n2 !== f1 - f0) throw new Error(`act ${a.act}: ${n2} frames written, expected ${f1 - f0}`);
    fs.renameSync(tmp, out);
    console.log(`act ${a.act}: [${f0}, ${f1}) ${n2} frames -> ${path.relative(EP_DIR, out)} (${Math.round((Date.now() - t) / 1000)} s)`);
  }
}

function concat() {
  const doc = actsDoc(), list = [], dir = path.join(OUT, 'parts'), tmpd = path.join(OUT, 'parts', '.concat');
  fs.mkdirSync(tmpd, { recursive: true });
  for (const a of doc.acts) {
    const part = path.join(dir, `ep02_act${a.act}.mkv`);
    if (fs.existsSync(part)) {
      const n = frames(part);
      if (n !== a.frames) throw new Error(`act ${a.act}: part has ${n} frames, acts.json says ${a.frames} (re-render it)`);
      list.push(part);
    } else if (opt.preview) {
      const blk = path.join(tmpd, `black_act${a.act}.mkv`);
      spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', `color=c=black:s=1920x1080:r=${FPS}`, '-frames:v', String(a.frames), '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', '-pix_fmt', 'bgr24', blk], { stdio: 'inherit' });
      list.push(blk); console.log(`act ${a.act}: no part, ${a.frames} frames of black (preview)`);
    } else throw new Error(`act ${a.act}: ${path.relative(EP_DIR, part)} missing (render it, or concat --preview)`);
  }
  const lf = path.join(tmpd, 'list.txt');
  fs.writeFileSync(lf, list.map(f => `file '${f.replace(/'/g, "'\\''")}'`).join('\n') + '\n');
  const out = path.join(OUT, opt.preview ? 'ep02_full_preview.mp4' : 'ep02_full_picture.mp4');
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lf, ...DELIVERY, out], { stdio: 'inherit' });
  if (r.status) throw new Error('ffmpeg concat failed');
  const n = frames(out);
  if (n !== doc.frames) throw new Error(`concat: ${n} frames, expected ${doc.frames}`);
  console.log(`${path.relative(EP_DIR, out)}: ${n} frames = ${(n / FPS).toFixed(3)} s, acts at ` + doc.acts.map(a => a.f0).join(', '));
}

async function stills(name, fs_) {
  const a = actOf(name), dir = path.join(OUT, 'stills', 'act' + a.act); fs.mkdirSync(dir, { recursive: true });
  await withPage(a.page, async p => { for (const f of fs_.map(Number)) fs.writeFileSync(path.join(dir, `f${f}.png`), await png(p, a.mode, f)); });
  console.log(fs_.length, 'stills ->', path.relative(EP_DIR, dir));
}

async function hash(name, f0, f1, out) {
  const a = actOf(name);
  const res = await withPage(a.page, p => p.evaluate(([mode, f0, f1]) => {
    const c = document.getElementById('c'), g = c.getContext('2d'), o = {};
    for (let f = f0; f <= f1; f++) {
      window.draw(mode, f / 24);
      const d = new Uint32Array(g.getImageData(0, 0, c.width, c.height).data.buffer);
      let h1 = 0x811c9dc5, h2 = 0x9e3779b9;
      for (let i = 0; i < d.length; i++) { const v = d[i]; h1 = Math.imul(h1 ^ v, 0x01000193); h2 = Math.imul(h2 ^ (v + i), 0x85ebca6b) ^ (h2 >>> 13); }
      o[f] = (h1 >>> 0).toString(16).padStart(8, '0') + (h2 >>> 0).toString(16).padStart(8, '0');
    }
    return o;
  }, [a.mode, +f0, +f1]));
  fs.writeFileSync(out, JSON.stringify(res)); console.log(Object.keys(res).length, 'frames hashed ->', out);
}

function on2s(video, cuesFile) {
  const C = JSON.parse(fs.readFileSync(cuesFile, 'utf8')), off = +(opt.offset || 0), from = +(opt.from || 0), Wd = 240, Hd = 135;
  const raw = spawnSync('ffmpeg', ['-loglevel', 'error', '-i', video, '-vf', `scale=${Wd}:${Hd}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], { maxBuffer: 2 ** 33 }).stdout;
  const n = raw.length / (Wd * Hd), ones = (C.ones || []).map(o => [o.f0 != null ? o.f0 : Math.round(o.t0 * 24), o.f1 != null ? o.f1 : Math.round(o.t1 * 24)]);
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

function sheet(video, out, items) {
  const cols = +(opt.cols || 5), off = +(opt.offset || 0), dir = path.join(OUT, 'stills', '.sheet'); fs.mkdirSync(dir, { recursive: true });
  const rows = items.map(s => { const [f, shot, label] = s.split('|'); return { f: +f, shot: shot || '', label: label || '', file: path.join(dir, `f${+f}.png`) }; });
  for (const r of rows) spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', video, '-vf', `select=eq(n\\,${r.f - off})`, '-frames:v', '1', r.file], { stdio: 'inherit' });
  sheetOf(rows, out, cols);
}
function sheetOf(rows, out, cols) {   // rows: [{f, file, shot, label}] -> a labelled sheet of 480x270 cells (+ a 640 px wide copy)
  const py = `
import sys, json
from PIL import Image, ImageDraw, ImageFont
out, cols, rows = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3])
TW, TH, LH, PAD = 480, 270, 40, 6
R = (len(rows) + cols - 1) // cols
sh = Image.new('RGB', (cols * (TW + PAD) + PAD, R * (TH + LH + PAD) + PAD), (24, 24, 28))
try:
    f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception:
    f1 = f2 = ImageFont.load_default()
dr = ImageDraw.Draw(sh)
for i, r in enumerate(rows):
    im = Image.open(r['file']).convert('RGB').resize((TW, TH), Image.LANCZOS)
    x, y = PAD + (i % cols) * (TW + PAD), PAD + (i // cols) * (TH + LH + PAD)
    sh.paste(im, (x, y))
    m, s = divmod(r['f'] / 24, 60)
    dr.text((x + 4, y + TH + 3), f"{r['shot']}  {int(m):02d}:{s:05.2f}  f{r['f']}", font=f1, fill=(240, 220, 120))
    dr.text((x + 4, y + TH + 21), r['label'][:64], font=f2, fill=(230, 230, 230))
sh.save(out, quality=88)
sh.resize((640, round(sh.size[1] * 640 / sh.size[0])), Image.LANCZOS).save(out.rsplit('.', 1)[0] + '_640.jpg', quality=90)
print(out, sh.size)
`;
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const r = spawnSync('python3', ['-c', py, out, String(cols), JSON.stringify(rows)], { stdio: 'inherit' });
  if (r.status) throw new Error('sheet failed');
}

async function board(names) {
  const doc = actsDoc(), list = names.length ? names.map(actOf) : doc.acts, rows = [];
  for (const a of list) {
    if (!fs.existsSync(path.join(EP_DIR, a.page))) { console.log(`act ${a.act}: ${a.page} not written yet, skipped`); continue; }
    const dir = path.join(OUT, 'board', 'act' + a.act); fs.mkdirSync(dir, { recursive: true });
    await withPage(a.page, async p => {
      const B = await p.evaluate(() => window.BOARD || []);
      if (!B.length) console.log(`act ${a.act}: the page declares no BOARD`);
      for (const b of B) {
        const f = Math.round(b.t * FPS), file = path.join(dir, String(b.id).replace(/[^A-Za-z0-9_.-]/g, '_') + '.png');
        fs.writeFileSync(file, await png(p, a.mode, f));
        rows.push({ f, file, shot: 'a' + a.act + ' ' + b.id, label: b.label || '' });
      }
      const used = await p.evaluate(() => (window.EP && window.EP.standinsUsed) ? window.EP.standinsUsed() : []);
      if (used.length) console.log(`act ${a.act}: stand-ins on the board: ${used.join(', ')}`);
    });
  }
  if (!rows.length) throw new Error('board: nothing to draw');
  const out = path.resolve(opt.out || path.join(OUT, 'board', 'board.jpg'));
  sheetOf(rows, out, +(opt.cols || 6));
}

(async () => {
  if (cmd === 'render') await render(rest);
  else if (cmd === 'concat') concat();
  else if (cmd === 'stills') await stills(rest[0], rest.slice(1));
  else if (cmd === 'board') await board(rest);
  else if (cmd === 'hash') await hash(...rest);
  else if (cmd === 'on2s') on2s(rest[0], rest[1]);
  else if (cmd === 'sheet') sheet(rest[0], rest[1], rest.slice(2));
  else { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 26).join('\n')); process.exitCode = 1; }
})().catch(e => { console.error(e.message); process.exit(1); });
