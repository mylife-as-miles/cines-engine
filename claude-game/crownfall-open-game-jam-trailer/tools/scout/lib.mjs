// Shared helpers for the scouting captures (My Legacy, Chronicles, mobile).
// Every run of a script that imports this must hold the shared WebGL lock:
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock node tools/scout/<script>.mjs
// Nothing here sends frames anywhere: screenshots are written to out/capture/ only.
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
export const { chromium, devices } = require('playwright');

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
export const OUT = resolve(ROOT, 'out/capture');

// Software WebGL2 (SwiftShader through ANGLE): no GPU on this machine.
export const GL_ARGS = [
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
  '--autoplay-policy=no-user-gesture-required', '--disable-gpu-watchdog',
];

export async function launch() {
  return chromium.launch({ headless: true, args: GL_ARGS });
}

/** The desktop game's saved preferences: best graphics, no automatic downgrade, full render scale, no frame cap. */
export const BEST_PREFERENCES = {
  quality: 'ultra', automaticGraphics: false, renderScale: 100, frameLimit: 0,
  fullscreen: false, motion: true, showHints: true, volume: 0, music: false, soundEffects: false,
};

/** Init script: preferences and the "seen" flags, so the films do not cover the screens we scout. */
export function seedStorage(prefs = BEST_PREFERENCES, extra = {}) {
  return [({ prefs, extra }) => {
    try {
      if (!sessionStorage.getItem('scout.seeded')) {
        localStorage.setItem('crownfall.main-game.preferences', JSON.stringify(prefs));
        localStorage.setItem('crownfall.opening.seen', 'true');
        localStorage.setItem('crownfall.legacy.ealdholt-opening.seen.v1', 'true');
        for (const [key, value] of Object.entries(extra)) localStorage.setItem(key, value);
        sessionStorage.setItem('scout.seeded', '1');
      }
    } catch {}
  }, { prefs, extra }];
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function clock() {
  const t0 = Date.now();
  return () => ((Date.now() - t0) / 1000).toFixed(1);
}

/** A screenshot with a generous timeout (software WebGL frames are slow). */
export async function shot(page, dir, name, log, note = '') {
  await mkdir(resolve(OUT, dir), { recursive: true });
  const path = resolve(OUT, dir, name + '.png');
  const t = Date.now();
  await page.screenshot({ path, timeout: 180000, caret: 'initial' });
  const entry = { name, path, note, took: ((Date.now() - t) / 1000).toFixed(1) };
  log.shots.push(entry);
  console.log(`SHOT ${dir}/${name}.png (${entry.took}s) ${note}`);
  return path;
}

export function newLog(name) {
  return { name, started: new Date().toISOString(), shots: [], events: [], errors: [], quest: [] };
}

export async function saveLog(log, file) {
  await mkdir(dirname(file), { recursive: true });
  log.finished = new Date().toISOString();
  await writeFile(file, JSON.stringify(log, null, 2));
}

/** Records page errors and failed requests; also flags any visible Quest/VR wording on screen. */
export function watch(page, log, label = '') {
  page.on('pageerror', (e) => log.errors.push(`${label}pageerror: ${e.message.slice(0, 300)}`));
  page.on('console', (m) => { if (m.type() === 'error') log.errors.push(`${label}console: ${m.text().slice(0, 300)}`); });
  page.on('response', (r) => { if (r.status() >= 400) log.errors.push(`${label}${r.status()} ${new URL(r.url()).pathname}`); });
}

/** Visible text on the page (or frame) that mentions Quest, VR or a headset: to frame around it later. */
export async function questMentions(target) {
  return target.evaluate(() => {
    const hits = [];
    const re = /\b(quest|vr|headset|meta|immersive|xr)\b/i;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const text = node.textContent.trim();
      if (!text || !re.test(text)) continue;
      const el = node.parentElement;
      if (!el) continue;
      const rect = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      if (rect.width < 1 || rect.height < 1 || style.visibility === 'hidden' || style.display === 'none' || +style.opacity === 0) continue;
      if (el.closest('[inert],[aria-hidden="true"]')) continue;
      hits.push({ text: text.slice(0, 120), x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) });
    }
    for (const el of document.querySelectorAll('[aria-label]')) {
      const label = el.getAttribute('aria-label');
      if (!re.test(label)) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width < 1 || rect.height < 1 || el.closest('[inert],[aria-hidden="true"]')) continue;
      hits.push({ label, x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) });
    }
    return hits.slice(0, 20);
  });
}

/** Waits until the canvas looks settled: n animation frames have run in the page. */
export async function frames(target, n = 3, timeout = 120000) {
  await target.evaluate((n) => new Promise((done) => {
    let left = n; const tick = () => (--left <= 0 ? done() : requestAnimationFrame(tick)); requestAnimationFrame(tick);
  }), n).catch(() => {});
}
