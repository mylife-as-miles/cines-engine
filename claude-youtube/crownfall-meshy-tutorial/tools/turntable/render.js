// Deterministic turntable renderer: node render.js <job-name> [<job-name> ...]
// Frames are rendered one by one from the frame number and piped to ffmpeg (H.264, yuv420p).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');

const HERE = __dirname;
const THREE_DIR = '/home/user/crownfall/main game/node_modules/three';
const MODELS = '/home/user/crownfall/main game/public/models';
const OUT = '/home/user/cines-engine/claude-youtube/crownfall-meshy-tutorial/out/turntables';
const M = (a, f) => `/models/${a}/${f}`;

const JOBS = {
  'korvenia-k-turntable': { type: 'turn', file: M('korvenia', 'k-still.glb') },
  'solforiz-k-turntable': { type: 'turn', file: M('solforiz', 'k-still.glb') },
  'kwind09-k-turntable': { type: 'turn', file: M('kwind09', 'k-still.glb') },
  'korvenia-k-wireframe': { type: 'wire', file: M('korvenia', 'k-still.glb') },
  'korvenia-lineup': { type: 'lineup', files: ['r', 'n', 'b', 'q', 'k', 'p'].map(k => M('korvenia', `${k}-still.glb`)), start: 0 },
  'korvenia-k-attack': { type: 'anim', rig: M('korvenia', 'k-rigged.glb'), clip: M('korvenia', 'k-attack.glb') },
  'solforiz-q-turntable': { type: 'turn', file: M('solforiz', 'q-still.glb') },
  'kwind09-n-turntable': { type: 'turn', file: M('kwind09', 'n-still.glb') },
  'solforiz-lineup': { type: 'lineup', files: ['r', 'n', 'b', 'q', 'k', 'p'].map(k => M('solforiz', `${k}-still.glb`)), start: 0 },
  'kwind09-lineup': { type: 'lineup', files: ['r', 'n', 'b', 'q', 'k', 'p'].map(k => M('kwind09', `${k}-still.glb`)), start: 0 },
  'solforiz-k-wireframe': { type: 'wire', file: M('solforiz', 'k-still.glb') },
  'kwind09-k-wireframe': { type: 'wire', file: M('kwind09', 'k-still.glb') },
  'kwind09-n-attack': { type: 'anim', rig: M('kwind09', 'n-rigged.glb'), clip: M('kwind09', 'n-attack.glb') },
};

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary', '.json': 'application/json' };

(async () => {
  const names = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.route('http://tt.local/**', async (route) => {
    const p = decodeURIComponent(new URL(route.request().url()).pathname);
    let file;
    if (p === '/' || p === '/page.html') file = path.join(HERE, 'page.html');
    else if (p.startsWith('/three/')) file = path.join(THREE_DIR, p.slice(7));
    else if (p.startsWith('/models/')) file = path.join(MODELS, p.slice(8));
    if (!file || !fs.existsSync(file)) return route.fulfill({ status: 404, body: 'nf' });
    route.fulfill({ status: 200, contentType: MIME[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
  });
  for (const name of names) {
    const job = JOBS[name];
    if (!job) { console.log('unknown job', name); continue; }
    await page.goto('http://tt.local/page.html');
    await page.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
    const t0 = Date.now();
    const info = await page.evaluate((j) => window.setup(j), job);
    console.log(name, 'setup', JSON.stringify(info));
    const N = job.type === 'anim' ? Math.round(info.dur * 24) : 72;
    const outFile = path.join(OUT, `${name}.mp4`);
    const tmp = outFile + '.part.mp4';
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '24', '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-r', '24', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < N; f++) {
      const url = await page.evaluate(([f, N]) => window.renderFrame(f, N), [f, N]);
      const buf = Buffer.from(url.split(',')[1], 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f === 0) fs.writeFileSync(path.join(HERE, `${name}-f0.jpg`), buf);
      if (f === 36) fs.writeFileSync(path.join(HERE, `${name}-f36.jpg`), buf);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    fs.renameSync(tmp, outFile);
    console.log(name, 'done', ((Date.now() - t0) / 1000).toFixed(1) + 's', outFile);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
