#!/usr/bin/env node
// Short 07's render tool (9:16, 1080x1920, 24 fps). Adapted from short06/tools/render_s06.js. Run from anywhere.
// Every command that opens Chromium runs under the team lock:
//   /tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh node tools/render_s07.js ...
//
//   node tools/render_s07.js render                 frames [0, N) -> out/short07_part.mkv (lossless RGB H.264, exactly N
//                                                   frames, t = frame / 24); N = window.CUES.frames. Prints the stand-ins
//                                                   the page drew (a delivery with stand-ins is marked provisional)
//   node tools/render_s07.js render --from F --to F a preview span -> out/preview/short07_F_F'.mkv
//   node tools/render_s07.js picture                out/short07_part.mkv -> out/short07_picture.mp4 (silent delivery encode:
//                                                   H.264 High, yuv420p, bt709 matrix + tags, CRF 16, faststart)
//   node tools/render_s07.js cues                   window.CUES -> design/cues.json
//   node tools/render_s07.js stills F [F ...]       exact frames -> out/stills/f<F>.png
//   node tools/render_s07.js board [out.jpg]        the board: window.BOARD key drawings -> out/board/*.png + a contact sheet
//                                                   (an entry may name its own mode, e.g. an alternate panel)
//   node tools/render_s07.js on2s video [--offset F] odd-frame changes outside the 1s windows and cuts (design/cues.json)
//   node tools/render_s07.js sheet video out.jpg [--cols 6] "F|shot|label" ...   contact sheet of exact frames
//   node tools/render_s07.js check [--step 3]       draw every 3rd frame in the page: page errors, stand-ins, and
//                                                   near-empty frames (flat picture) held longer than 1 s
//   node tools/render_s07.js same [video]           THE CORE DEVICE: md5 of each full-frame use of the clip
//                                                   (window.CLIPUSES) against frames 0-47, and the two stacked takes
//                                                   against each other, decoded from out/short07_part.mkv
// Delivery: Sound muxes the mix onto out/short07_picture.mp4.
const fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'out'), FPS = 24, WD = 1080, HT = 1920;
const PAGE = 'src/short07.html', MODE = 'short07';
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { const k = argv[i].slice(2), v = argv[i + 1]; if (v == null || v.startsWith('--')) { opt[k] = true; argv.splice(i, 1); } else { opt[k] = v; argv.splice(i, 2); } i--; }
const [cmd, ...rest] = argv;
const DELIVERY = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', '-movflags', '+faststart'];
const OPTIONAL = /short07\/kit\/(people|world)\.js|ERR_FILE_NOT_FOUND|Failed to load resource/;

async function withPage(fn) {
  const { chromium } = require('playwright');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: WD, height: HT } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !OPTIONAL.test(m.text())) errs.push(m.text()); });
  try {
    await p.goto('file://' + path.join(DIR, PAGE));
    await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
    return await fn(p);
  } finally { await b.close(); if (errs.length) { console.log('page errors:', errs.slice(0, 5)); process.exitCode = 1; } }
}
const png = async (p, f, mode) => Buffer.from((await p.evaluate(([m, f]) => { window.draw(m, f / 24); return document.getElementById('c').toDataURL('image/png'); }, [mode || MODE, f])).split(',')[1], 'base64');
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
    const out = preview ? path.join(OUT, 'preview', `short07_${f0}_${f1}.mkv`) : path.join(OUT, 'short07_part.mkv');
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const tmp = out + '.tmp.mkv';
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-r', String(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', '-pix_fmt', 'bgr24', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = f0; f < f1; f++) {
      const buf = await png(p, f);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((f - f0) % 240 === 0) console.log(`short07: frame ${f} (${f - f0}/${f1 - f0})`);
    }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code) throw new Error('ffmpeg exited ' + code);
    const used = await p.evaluate(() => window.S07.standinsUsed());
    const n2 = frames(tmp);
    if (n2 !== f1 - f0) throw new Error(`${n2} frames written, expected ${f1 - f0}`);
    fs.renameSync(tmp, out);
    if (used.length) { fs.writeFileSync(out.replace(/\.mkv$/, '.standins.txt'), used.join('\n') + '\n'); console.log(`stand-ins drawn (provisional picture): ${used.join(', ')}`); }
    else fs.rmSync(out.replace(/\.mkv$/, '.standins.txt'), { force: true });
    console.log(`short07: [${f0}, ${f1}) ${n2} frames -> ${path.relative(DIR, out)} (${Math.round((Date.now() - t) / 1000)} s)`);
  });
}

function picture() {
  const src = path.join(OUT, 'short07_part.mkv');
  if (!fs.existsSync(src)) throw new Error(path.relative(DIR, src) + ' missing (render it)');
  const C = JSON.parse(fs.readFileSync(path.join(DIR, 'design', 'cues.json'), 'utf8')), n0 = frames(src);
  if (n0 !== C.frames) throw new Error(`part has ${n0} frames, cues.json says ${C.frames} (re-render it, or re-run cues)`);
  const out = path.join(OUT, 'short07_picture.mp4');
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', src, ...DELIVERY, out], { stdio: 'inherit' });
  if (r.status) throw new Error('ffmpeg failed');
  const n = frames(out);
  console.log(`${path.relative(DIR, out)}: ${n} frames = ${(n / FPS).toFixed(3)} s`);
}

async function cues() {
  const C = await withPage(p => p.evaluate(() => window.CUES));
  fs.mkdirSync(path.join(DIR, 'design'), { recursive: true });
  fs.writeFileSync(path.join(DIR, 'design', 'cues.json'), JSON.stringify(C, null, 1) + '\n');
  console.log(`design/cues.json: ${C.cues.length} cues, ${C.cuts.length} cuts, ${C.ones.length} 1s windows, ${C.frames} frames (${C.duration} s), vo: ${C.vo}`);
}

async function stills(fs_) {
  const dir = path.join(OUT, 'stills'); fs.mkdirSync(dir, { recursive: true });
  await withPage(async p => { for (const f of fs_.map(Number)) fs.writeFileSync(path.join(dir, `f${f}.png`), await png(p, f)); });
  console.log(fs_.length, 'stills ->', path.relative(DIR, dir));
}

async function board(outJpg) {
  const dir = path.join(OUT, 'board'); fs.mkdirSync(dir, { recursive: true });
  const rows = await withPage(async p => {
    const B = await p.evaluate(() => window.BOARD);
    for (const b of B) { const f = Math.round(b.t * 24); b.f = f; fs.writeFileSync(path.join(dir, `b${b.id}.png`), await png(p, f, b.mode)); }
    return B;
  });
  const out = outJpg || path.join(OUT, 'short07_board.jpg');
  contact(rows.map(r => ({ file: path.join(dir, `b${r.id}.png`), head: `${r.id}  ${(r.f / 24).toFixed(2)} s  f${r.f}`, label: r.label })), out, +(opt.cols || 5));
}

// contact sheet from PNGs (9:16 thumbnails, labels under each)
function contact(items, out, cols) {
  const py = `
import sys, json
from PIL import Image, ImageDraw, ImageFont
out, cols, rows = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3])
TW, TH, LH, PAD = 324, 576, 62, 8
R = (len(rows) + cols - 1) // cols
sh = Image.new('RGB', (cols * (TW + PAD) + PAD, R * (TH + LH + PAD) + PAD), (24, 24, 28))
try:
    f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception:
    f1 = f2 = ImageFont.load_default()
dr = ImageDraw.Draw(sh)
for i, r in enumerate(rows):
    im = Image.open(r['file']).convert('RGB').resize((TW, TH), Image.LANCZOS)
    x, y = PAD + (i % cols) * (TW + PAD), PAD + (i // cols) * (TH + LH + PAD)
    sh.paste(im, (x, y))
    dr.text((x + 4, y + TH + 4), r['head'], font=f1, fill=(240, 220, 120))
    words, lines, cur = r['label'].split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > 50 and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    for k, ln in enumerate(lines[:3]): dr.text((x + 4, y + TH + 22 + k * 13), ln, font=f2, fill=(230, 230, 230))
sh.save(out, quality=88)
print(out, sh.size)
`;
  const r = spawnSync('python3', ['-c', py, out, String(cols), JSON.stringify(items)], { stdio: 'inherit' });
  if (r.status) throw new Error('sheet failed');
}

function sheet(video, out, items) {
  const cols = +(opt.cols || 6), off = +(opt.offset || 0), dir = path.join(OUT, 'stills', '.sheet'); fs.mkdirSync(dir, { recursive: true });
  const rows = items.map(s => { const [f, shot, label] = s.split('|'); return { f: +f, shot: shot || '', label: label || '' }; });
  for (const r of rows) spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', video, '-vf', `select=eq(n\\,${r.f - off})`, '-frames:v', '1', path.join(dir, `f${r.f}.png`)], { stdio: 'inherit' });
  contact(rows.map(r => ({ file: path.join(dir, `f${r.f}.png`), head: `${r.shot}  ${(r.f / 24).toFixed(2)} s  f${r.f}`, label: r.label })), out, cols);
}

function on2s(video) {
  const C = JSON.parse(fs.readFileSync(path.join(DIR, 'design', 'cues.json'), 'utf8')), off = +(opt.offset || 0), Wd = 135, Hd = 240;
  const raw = spawnSync('ffmpeg', ['-loglevel', 'error', '-i', video, '-vf', `scale=${Wd}:${Hd}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], { maxBuffer: 2 ** 33 }).stdout;
  const n = raw.length / (Wd * Hd), ones = (C.ones || []).map(o => [o.f0, o.f1]);
  const cuts = new Set((C.cuts || []).map(c => c.frame)), bad = [];
  for (let i = 1; i < n; i++) {
    const f = i + off; if (f % 2 === 0 || cuts.has(f) || ones.some(([a, b]) => f >= a && f <= b)) continue;
    let s = 0; const A = (i - 1) * Wd * Hd, B = i * Wd * Hd;
    for (let k = 0; k < Wd * Hd; k++) s += Math.abs(raw[B + k] - raw[A + k]);
    const m = s / (Wd * Hd); if (m > 0.05) bad.push([f, +(f / 24).toFixed(3), +m.toFixed(3)]);
  }
  console.log(n + ' frames; ' + bad.length + ' odd-frame changes outside 1s windows and cuts');
  bad.slice(0, 60).forEach(b => console.log(b.join('  ')));
}

async function check() {
  const step = +(opt.step || 3);
  const res = await withPage(async p => p.evaluate(step => {
    const N = window.CUES.frames, small = document.createElement('canvas'); small.width = 54; small.height = 96;
    const sg = small.getContext('2d', { willReadFrequently: true }), out = { n: 0, standins: [], flat: [], errors: [] };
    for (let f = 0; f < N; f += step) {
      try { window.draw('short07', f / 24); } catch (e) { out.errors.push(f + ': ' + e.message); continue; }
      out.n++;
      const st = window.S07.frameStandins(); if (st.length) out.standins.push(f + ': ' + st.join(','));
      sg.drawImage(document.getElementById('c'), 0, 0, 54, 96);
      const d = sg.getImageData(0, 0, 54, 96).data; let s = 0, s2 = 0;
      for (let i = 0; i < d.length; i += 4) { const y = .2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]; s += y; s2 += y * y; }
      const m = s / (54 * 96), sd = Math.sqrt(Math.max(0, s2 / (54 * 96) - m * m));
      if (sd < 6) out.flat.push(f);
    }
    return out;
  }, step));
  // flat runs: consecutive sampled frames
  const runs = []; let a = null, b = null;
  for (const f of res.flat) { if (b != null && f === b + step) b = f; else { if (a != null) runs.push([a, b]); a = b = f; } }
  if (a != null) runs.push([a, b]);
  const long = runs.filter(([x, y]) => y - x + step > 24);
  console.log(`check: ${res.n} frames drawn (every ${step}); errors ${res.errors.length}; stand-ins ${res.standins.length}; near-empty frames ${res.flat.length}, held > 1 s: ${long.length}`);
  res.errors.slice(0, 10).forEach(e => console.log('  error', e));
  res.standins.slice(0, 10).forEach(e => console.log('  stand-in', e));
  long.forEach(([x, y]) => console.log(`  near-empty ${x}-${y} (${((y - x + step) / 24).toFixed(2)} s)`));
  if (res.errors.length || res.standins.length || long.length) process.exitCode = 1;
}

function md5s(video, f0, n, crop) {
  const vf = (crop ? `crop=${crop},` : '') + `select=between(n\\,${f0}\\,${f0 + n - 1})`;
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', video, '-vf', vf, '-vsync', '0', '-f', 'framemd5', '-'], { encoding: 'utf8', maxBuffer: 2 ** 26 });
  return r.stdout.split('\n').filter(l => l && !l.startsWith('#')).map(l => l.split(',').pop().trim());
}
function same(video) {
  video = video || path.join(OUT, 'short07_part.mkv');
  const C = JSON.parse(fs.readFileSync(path.join(DIR, 'design', 'cues.json'), 'utf8'));
  const uses = C.clipUses, ref = md5s(video, 0, 48);
  if (ref.length !== 48) throw new Error('could not read frames 0-47 of ' + video);
  let bad = 0;
  for (const u of uses) {
    const h = md5s(video, u.f0, 48), diff = h.map((x, i) => x === ref[i] ? null : i).filter(i => i != null);
    console.log(`  ${u.id.padEnd(7)} frames ${u.f0}-${u.f0 + 47}: ${h.length === 48 && !diff.length ? 'IDENTICAL to frames 0-47' : 'DIFFERENT at ' + diff.slice(0, 8).join(',')}`);
    if (h.length !== 48 || diff.length) bad++;
  }
  // the stack: the upper take against the lower take, frame by frame, before they slide together
  const fS = Math.round(C.T.stack * 24), fM = Math.round(C.T.merge * 24), n = fM - fS;
  const Bd = C.layout.band, cr = y => `${Bd.w}:${Bd.h}:${Bd.x}:${y}`;
  const A = md5s(video, fS, n, cr(Bd.yA)), B = md5s(video, fS, n, cr(Bd.yB));
  // (the 3 drawings of the ochre registration line at the click draw over both takes, differently: left out)
  const fC = Math.round(C.T.click * 24) - fS, skip = i => i >= fC && i < fC + 6;
  const sd = A.map((x, i) => x === B[i] || skip(i) ? null : i).filter(i => i != null);
  console.log(`  stack   frames ${fS}-${fM - 1}: upper take vs lower take ${A.length === n && !sd.length ? 'IDENTICAL' : 'DIFFERENT at ' + sd.slice(0, 8).join(',')} (${n - 6} frames compared; ${fS + fC}-${fS + fC + 5} carry the registration line; lids shut together at ${fS + fC})`);
  if (A.length !== n || sd.length) bad++;
  // the two portraits of the demonstration: left against right
  const fP = Math.round(C.T.pair * 24), fB = Math.round(C.T.back * 24), nP = fB - fP;
  const cp = r => `${r.w}:${r.h}:${r.x}:${r.y}`, PL = md5s(video, fP, nP, cp(C.layout.pairL)), PR = md5s(video, fP, nP, cp(C.layout.pairR));
  const pd = PL.map((x, i) => x === PR[i] ? null : i).filter(i => i != null);
  console.log(`  pair    frames ${fP}-${fB - 1}: left portrait vs right portrait ${PL.length === nP && !pd.length ? 'IDENTICAL' : 'DIFFERENT at ' + pd.slice(0, 8).join(',')} (${nP} frames)`);
  if (PL.length !== nP || pd.length) bad++;
  console.log(bad ? `same: ${bad} use(s) differ` : 'same: every use of the clip is identical');
  if (bad) process.exitCode = 1;
}

(async () => {
  if (cmd === 'check') await check();
  else if (cmd === 'same') same(rest[0]);
  else if (cmd === 'render') await render();
  else if (cmd === 'picture') picture();
  else if (cmd === 'cues') await cues();
  else if (cmd === 'stills') await stills(rest);
  else if (cmd === 'board') await board(rest[0]);
  else if (cmd === 'sheet') sheet(rest[0], rest[1], rest.slice(2));
  else if (cmd === 'on2s') on2s(rest[0]);
  else { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 24).join('\n')); process.exitCode = 1; }
})().catch(e => { console.error(e.message); process.exit(1); });
