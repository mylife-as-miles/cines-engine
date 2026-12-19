// Crownfall chess capture rig: the real desktop match, played from a scripted game, filmed on a virtual clock.
//
//   flock /tmp/claude-0/s/367461839752/scratchpad/webgl.lock \
//     node tools/capture/rig.mjs --game tools/capture/games/opera.json --plan tools/capture/plans/stills.json \
//       --out out/capture/chess/stills
//
// It opens the game served by a running Vite dev server (DEV build: the match exposes window.__crownfallMatchEngine),
// starts a Local Duel on Setting 1 Eclipse with the game's armies, at 1920x1080, Extra High ("ultra") with automatic
// graphics off and 100% render scale, and plays the game's moves through the match's own controller. The page clock is
// virtual (harness.mjs): every step is exactly 1/fps of game time, so footage plays at real speed and the same game and
// plan give the same frames. Frames that no shot needs are stepped with the main view's draw calls skipped.
//
// Options
//   --game <file>        the scripted game (games/*.json): armies, moves (UCI), holds between moves
//   --plan <file>        the shots (plans/*.json): when (ply, seconds after that move), how many frames, framing, camera
//   --out <dir>          where frames and logs go (default out/capture/chess/run)
//   --url <url>          the dev server (default http://127.0.0.1:5405)
//   --size 1920x1080     viewport and drawing-buffer size (device pixel ratio 1)
//   --fps 30             frames per second of game time
//   --quality ultra      low | medium | high | ultra (ultra is the menu's "Extra High")
//   --violence cinematic minimal | cinematic | full
//   --gpu-name <name>    report this renderer to the game instead of SwiftShader (default: a desktop card, so the
//                        game does not cap textures as for integrated graphics); --gpu-name none keeps SwiftShader's
//   --rotate             let a Local Duel swing the view to the side to move (the game's default); off by default
//   --grab cdp|canvas    how clean frames are read: CDP Page.captureScreenshot (default) or canvas.toDataURL;
//                        ui frames always use CDP
//   --jpeg <q>           write clip frames (shots of more than one frame) as JPEG at this quality instead of PNG
//   --preroll <n>        frames drawn (not kept) before each shot's first frame (default 1)
//   --only a,b           take only the named shots
//   --profile            time every WebGL call and the clock's steps while fast-forwarding; printed with each ply
//   --lean-ff            while fast-forwarding, also skip the main view's clears and MSAA resolves (nothing of it is shown)
//   --lean-ff-from <ply> the same from that ply on (to compare the two in one run)
//   --no-coalesce        do not hold back texture re-uploads while fast-forwarding (see coalesceUploads)
//   --setting 1|2        the arena: 1 Eclipse (scene-01, default) or 2 Violet Night (scene-02)
//   --angle <backend>    Chromium's GL backend: swiftshader (default, software, this machine has no GPU); on a
//                        machine with a GPU try gl, vulkan, d3d11 or metal, or "default" for Chromium's own choice
//                        (untested here), and --gpu-name none
//   --seed <n>           the seed for the page's Math.random (default 1858); the game's random choices (which way a
//                        fight's camera looks, sparks, shards, blood) follow it, so another seed gives another take
//
// Writes <out>/<shot>.png (one frame) or <out>/<shot>/f0000.png... (several), take.json (settings, per-shot game
// time, ply, camera, the engine's history and steel stats, timings), trace.json (the engine's record of each capture)
// and sounds.json (every sound the game started, with its game time, to rebuild the soundtrack).
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import os from 'node:os';
import { initScript, installRigCamera } from './harness.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const HERE = dirname(fileURLToPath(import.meta.url));
const PROD = resolve(HERE, '../..');
const GAME_REPO = process.env.CROWNFALL_REPO || '/home/user/crownfall';
const { waitForBootReady } = await import(join(GAME_REPO, 'main game/scripts/boot-helpers.mjs'));

const arg = (name, fallback) => { const i = process.argv.indexOf(`--${name}`); return i > 0 && process.argv[i + 1] !== undefined && !process.argv[i + 1].startsWith('--') ? process.argv[i + 1] : fallback; };
const flag = (name) => process.argv.includes(`--${name}`);
const BASE = arg('url', 'http://127.0.0.1:5405');
const [W, H] = arg('size', '1920x1080').split('x').map(Number);
const FPS = +arg('fps', '30'), STEP = 1000 / FPS;
const QUALITY = arg('quality', 'ultra');
const VIOLENCE = arg('violence', 'cinematic');
const GPU_NAME = arg('gpu-name', 'ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Direct3D11 vs_5_0 ps_5_0, D3D11)');
const GRAB = arg('grab', 'cdp');
const JPEG = arg('jpeg', null);
const PREROLL = +arg('preroll', '1');
const ONLY = arg('only', null)?.split(',');
const ROTATE = flag('rotate');
const SEED = +arg('seed', '1858');
const ANGLE = arg('angle', 'swiftshader');
const SETTING = arg('setting', '1');
const PROFILE = flag('profile');
const LEAN_FROM = arg('lean-ff-from', null) ?? (flag('lean-ff') ? '0' : null);
const COALESCE = !flag('no-coalesce');
const SETTING_NAME = { 1: 'Setting 1 Eclipse (scene-01)', 2: 'Setting 2 Violet Night (scene-02)' }[SETTING];
const GAME = JSON.parse(await readFile(resolve(arg('game', join(HERE, 'games/opera.json'))), 'utf8'));
const PLAN = JSON.parse(await readFile(resolve(arg('plan', join(HERE, 'plans/stills.json'))), 'utf8'));
const OUT = resolve(arg('out', join(PROD, 'out/capture/chess/run')));
const CANVAS = 'canvas[aria-label="Crownfall chessboard"]';
await mkdir(OUT, { recursive: true });

const shots = PLAN.shots.filter((shot) => !ONLY || ONLY.includes(shot.name)).map((shot) => ({ frames: 1, framing: 'clean', camera: 'game', t: 0, ...shot }));
const t0 = Date.now();
const lap = (message) => console.log(`${((Date.now() - t0) / 1000).toFixed(1).padStart(7)}s  ${message}`);

// ---------------------------------------------------------------- the browser
const browser = await chromium.launch({
  headless: true,
  args: ['--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', '--mute-audio',
    ...(ANGLE === 'swiftshader' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ANGLE === 'default' ? [] : [`--use-angle=${ANGLE}`])],
});
const context = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
const page = await context.newPage();
page.setDefaultTimeout(30 * 60 * 1000);
const cdp = await context.newCDPSession(page);
const errors = [];
page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`));
page.on('console', (message) => { if (['error', 'warning'].includes(message.type())) errors.push(`${message.type()}: ${message.text().slice(0, 300)}`); });
const prefs = { quality: QUALITY, automaticGraphics: false, renderScale: 100, frameLimit: 0, motion: true, volume: 65, violence: VIOLENCE, fullscreen: false, subtitles: true };
await page.addInitScript(initScript, { prefs, gpuName: GPU_NAME === 'none' ? null : GPU_NAME, seed: SEED });
if (COALESCE) await page.addInitScript(coalesceUploads);

// ---------------------------------------------------------------- page-side helpers
/** Steps the clock frame by frame. Each frame: the camera pose for it, its draws on or off, one step of 1/fps, then
 *  (canvas grab) the drawing buffer read before the browser presents it, then a real-time flush so React and promises
 *  settle. Stops early, after the frame on which `stop` holds. */
const ff = { frames: 0, ms: 0, stepMs: 0 };
async function advance({ count, draw = false, poses = null, grab = false, stop = null, jpeg = null }) {
  const r = await page.evaluate(async ({ count, draw, poses, grab, stop, step, jpeg, canvas }) => {
    const C = window.__clock, e = window.__crownfallMatchEngine;
    const flush = () => new Promise((resolve) => C.R.st(() => C.R.st(resolve, 0), 0));
    const read = () => { const s = e.controller.getSnapshot(); return { plies: s.sanList.length, busy: !!s.busy, status: s.status, vt: (C.vt - C.vt0) / 1000 }; };
    let done = 0, image = null, stepMs = 0;
    const started = C.R.now();
    if (draw) window.__flushUploads?.();
    for (let i = 0; i < count; i += 1) {
      window.__rigCam = poses ? poses[Math.min(i, poses.length - 1)] : null;
      window.__skipDraws = !draw;
      const s0 = C.R.now();
      C.step(step);
      stepMs += C.R.now() - s0;
      if (grab && i === count - 1) image = document.querySelector(canvas).toDataURL(jpeg ? 'image/jpeg' : 'image/png', jpeg ? jpeg / 100 : undefined);
      done += 1;
      await flush();
      if (stop) { const s = read(); if (s.plies >= stop.plies && !s.busy) break; }
    }
    window.__skipDraws = false;
    return { done, state: read(), ms: C.R.now() - started, stepMs, image };
  }, { count, draw, poses, grab, stop, step: STEP, jpeg, canvas: CANVAS });
  if (!draw) { ff.frames += r.done; ff.ms += r.ms; ff.stepMs += r.stepMs; }
  return r;
}
/** The fast-forward's cost since the last call: real ms per skipped frame, how much of it the clock's step (the game's
 *  frame) took, and with --profile the WebGL calls that took longest. */
async function ffReport() {
  const out = ff.frames ? `ff ${ff.frames} frames ${(ff.ms / ff.frames).toFixed(0)} ms/frame (step ${(ff.stepMs / ff.frames).toFixed(0)})` : 'ff 0';
  let gl = '';
  if (COALESCE) { const u = await page.evaluate(() => { const S = window.__uploads; const r = { held: S.held, sent: S.sent, flushes: S.flushes }; S.held = S.sent = S.flushes = 0; return r; }); gl += ` uploads held ${u.held} sent ${u.sent} flushes ${u.flushes}`; }
  if (PROFILE) {
    const top = await page.evaluate(() => { const p = window.__glProfile ?? {}; window.__glProfile = {}; return Object.entries(p).sort((a, b) => b[1][0] - a[1][0]).slice(0, 8); });
    gl = ' gl ' + top.map(([name, [ms, n]]) => `${name} ${(ms / Math.max(1, ff.frames)).toFixed(1)}ms/f x${(n / Math.max(1, ff.frames)).toFixed(0)}`).join(', ');
  }
  ff.frames = ff.ms = ff.stepMs = 0;
  return out + gl;
}
const setFraming = (framing, crests) => page.evaluate(({ framing, crests, canvas }) => {
  let style = document.getElementById('rig-clean');
  if (framing === 'clean' && !style) {
    style = document.createElement('style'); style.id = 'rig-clean';
    style.textContent = `body * { visibility: hidden !important; } ${canvas} { visibility: visible !important; } * { cursor: none !important; }`;
    document.head.appendChild(style);
  }
  if (framing !== 'clean' && style) style.remove();
  window.__crownfallMatchEngine?.setRankBadges(crests);
}, { framing, crests, canvas: CANVAS });
/**
 * While the rig fast-forwards, the game still re-uploads some small textures every frame (a skinned figure's bone
 * matrices, the lava emitters: about 36 full-size texSubImage2D calls a frame). Their draws are skipped, so ANGLE
 * keeps every upload staged until the texture is next drawn with, and the first drawn frame after a long
 * fast-forward then replays them all on SwiftShader's single queue thread: the sun spell's first frame took 12.7 min
 * after 766 skipped frames. Only the last full upload of a texture matters, so while fast-forwarding a full-size
 * upload is held back (its data copied) and replaced by the next; held uploads are sent, in order and with their
 * unpack state, before anything really draws, before any other upload to that texture and before every drawn frame.
 * Partial uploads and uploads from buffers or images pass straight through. --no-coalesce turns it off.
 */
function coalesceUploads() {
  const proto = WebGL2RenderingContext.prototype, PIXEL_UNPACK = 0x88EC, TEX2D = 0x0DE1;
  const original = Object.fromEntries(['activeTexture', 'bindTexture', 'pixelStorei', 'bindBuffer', 'texStorage2D', 'texImage2D', 'texSubImage2D', 'deleteTexture', 'generateMipmap',
    'copyTexSubImage2D', 'drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements'].map((name) => [name, proto[name]]));
  // Bindings and unpack state are tracked per context from the page's start (installed as an init script), so a held
  // upload is sent to the right texture and every binding is put back as the game's renderer left it.
  const contexts = new WeakMap();
  const of = (gl) => { let c = contexts.get(gl); if (!c) contexts.set(gl, c = { unit: 0x84C0, bound: new Map(), unpack: new Map(), pbo: null }); return c; };
  const S = window.__uploads = { pending: new Map(), sizes: new WeakMap(), held: 0, sent: 0, flushes: 0 };
  const DEFAULTS = new Map([[0x0CF5, 4], [0x9243, 0x9244]]);   // UNPACK_ALIGNMENT, UNPACK_COLORSPACE_CONVERSION_WEBGL
  const send = (gl, tex, p) => {
    const c = of(gl), previous = c.bound.get(`${c.unit}:${p.args[0]}`) ?? null, before = new Map(c.unpack);
    if (c.pbo) original.bindBuffer.call(gl, PIXEL_UNPACK, null);
    for (const [k, v] of p.unpack) if (before.get(k) !== v) original.pixelStorei.call(gl, k, v);
    original.bindTexture.call(gl, p.args[0], tex);
    original.texSubImage2D.apply(gl, p.args);
    original.bindTexture.call(gl, p.args[0], previous);
    for (const [k, v] of p.unpack) if (before.get(k) !== v) original.pixelStorei.call(gl, k, before.has(k) ? before.get(k) : DEFAULTS.get(k) ?? 0);
    if (c.pbo) original.bindBuffer.call(gl, PIXEL_UNPACK, c.pbo);
    S.sent += 1;
  };
  const sendTex = (gl, tex) => { const p = tex && S.pending.get(tex); if (p) { S.pending.delete(tex); send(gl, tex, p); } };
  window.__flushUploads = () => { if (!S.pending.size) return; const all = [...S.pending]; S.pending.clear(); for (const [tex, p] of all) send(p.gl, tex, p); S.flushes += 1; };
  const boundTex = (gl, target) => { const c = of(gl); return c.bound.get(`${c.unit}:${target}`); };
  proto.activeTexture = function (unit) { of(this).unit = unit; return original.activeTexture.call(this, unit); };
  proto.bindTexture = function (target, tex) { const c = of(this); c.bound.set(`${c.unit}:${target}`, tex); return original.bindTexture.call(this, target, tex); };
  proto.pixelStorei = function (name, value) { of(this).unpack.set(name, value); return original.pixelStorei.call(this, name, value); };
  proto.bindBuffer = function (target, buffer) { if (target === PIXEL_UNPACK) of(this).pbo = buffer; return original.bindBuffer.call(this, target, buffer); };
  proto.texStorage2D = function (target, levels, format, width, height) { const tex = boundTex(this, target); if (tex) { sendTex(this, tex); S.sizes.set(tex, [width, height]); } return original.texStorage2D.call(this, target, levels, format, width, height); };
  proto.texImage2D = function (...a) { const tex = boundTex(this, a[0]); if (tex) { sendTex(this, tex); if (a.length >= 9 && a[1] === 0) S.sizes.set(tex, [a[3], a[4]]); else if (a[1] === 0) S.sizes.delete(tex); } return original.texImage2D.apply(this, a); };
  proto.texSubImage2D = function (...a) {
    const [target, level, x, y, width, height, , , source] = a;
    const tex = boundTex(this, target), size = tex && S.sizes.get(tex);
    if (window.__skipDraws && size && target === TEX2D && level === 0 && x === 0 && y === 0 && width === size[0] && height === size[1] && !of(this).pbo && ArrayBuffer.isView(source) && !(source instanceof DataView) && a.length <= 10) {
      const args = a.slice(); args[8] = new source.constructor(source);
      S.pending.set(tex, { gl: this, args, unpack: new Map(of(this).unpack) });
      S.held += 1;
      return undefined;
    }
    sendTex(this, tex);
    return original.texSubImage2D.apply(this, a);
  };
  proto.generateMipmap = function (target) { sendTex(this, boundTex(this, target)); return original.generateMipmap.call(this, target); };
  proto.copyTexSubImage2D = function (...a) { sendTex(this, boundTex(this, a[0])); return original.copyTexSubImage2D.apply(this, a); };
  proto.deleteTexture = function (tex) { S.pending.delete(tex); return original.deleteTexture.call(this, tex); };
  for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
    proto[name] = function (...a) { if (S.pending.size && !(window.__skipDraws && window.__inMain)) window.__flushUploads(); return original[name].apply(this, a); };
  }
}
/** Whether the match runs the battlefield look (main game/public/gameport-look): the engine's look pipeline, the look's
 *  DEV hook (its setting and quality knobs), and the stats the look reports into the HUD (board model, pixels). */
const lookState = () => page.evaluate(() => {
  const e = window.__crownfallMatchEngine, hook = window.__crownfallLook, node = document.querySelector('[data-battlefield-stats]');
  return { active: !!e?.battlefieldRenderer, setting: hook?.setting ?? null, knobs: hook?.Q ? { ...hook.Q } : null,
    stats: node ? { ...node.dataset, text: node.textContent } : null };
});
const stats = () => page.evaluate(() => {
  const e = window.__crownfallMatchEngine, call = (name) => { try { return e[name]?.(); } catch (error) { return `error: ${error.message}`; } };
  const history = call('getHistoryStats'), equipment = call('getEquipmentStats');
  return {
    history: history && { residue: history.residue, sigils: history.sigils, kinds: history.kinds, cap: history.cap },
    equipment: equipment && { props: equipment.props, cap: equipment.cap, byKind: equipment.byKind },
    trays: (e.captured ?? []).map((p) => `${p.color}${p.kind}${p.ghost ? '~' : ''}`).join(' '),
    preset: e.preset, postfxBypassed: e.postfx?.isBypassed, safeMode: e.safeMode, fallbackStage: e.fallbackStage,
    camera: { position: e.camera.position.toArray().map((v) => +v.toFixed(3)), target: e.controls.target.toArray().map((v) => +v.toFixed(3)), fov: +e.camera.fov.toFixed(2) },
  };
});

// ---------------------------------------------------------------- camera keys
const lerp = (a, b, u) => a.map((v, i) => v + (b[i] - v) * u);
const EASE = { linear: (u) => u, in: (u) => u * u, out: (u) => 1 - (1 - u) * (1 - u), 'in-out': (u) => (u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u)) };
/** A scripted camera's pose at u (0..1 over the shot): a straight move, or an orbit round the target (angle and
 *  radius and height interpolated), with its own lens and depth of field. */
function poseAt(camera, u) {
  if (camera.position) return { position: camera.position, target: camera.target, fov: camera.fov, focus: camera.focus, shake: camera.shake };
  const k = (EASE[camera.ease ?? 'in-out'] ?? EASE['in-out'])(u), a = camera.from, b = camera.to ?? camera.from;
  const target = lerp(a.target, b.target, k), fov = (a.fov ?? 40) + ((b.fov ?? a.fov ?? 40) - (a.fov ?? 40)) * k;
  let position;
  if (camera.path === 'orbit') {
    const polar = (p, c) => ({ angle: Math.atan2(p[0] - c[0], p[2] - c[2]), radius: Math.hypot(p[0] - c[0], p[2] - c[2]), y: p[1] });
    const pa = polar(a.position, a.target), pb = polar(b.position, b.target);
    let d = pb.angle - pa.angle; if (camera.turn !== undefined) d = camera.turn * Math.PI / 180; else if (d > Math.PI) d -= 2 * Math.PI; else if (d < -Math.PI) d += 2 * Math.PI;
    const angle = pa.angle + d * k, radius = pa.radius + (pb.radius - pa.radius) * k, y = pa.y + (pb.y - pa.y) * k;
    position = [target[0] + Math.sin(angle) * radius, y, target[2] + Math.cos(angle) * radius];
  } else position = lerp(a.position, b.position, k);
  const focus = a.focus === undefined ? camera.focus : a.focus + ((b.focus ?? a.focus) - a.focus) * k;
  return { position, target, fov, focus, shake: camera.shake };
}

// ---------------------------------------------------------------- run
let failure = null;
const take = { game: GAME.title, white: GAME.white, black: GAME.black, setting: SETTING_NAME, size: `${W}x${H}`, fps: FPS, quality: QUALITY,
  automaticGraphics: false, renderScale: 100, violence: VIOLENCE, gpuName: GPU_NAME, angle: ANGLE, seed: SEED, rotate: ROTATE, grab: GRAB, shots: [], timings: {} };
const frameTimes = [], grabTimes = [];
try {
  lap(`boot ${BASE} ${W}x${H} ${QUALITY} violence=${VIOLENCE}`);
  await page.goto(`${BASE}/?model=none`);
  await waitForBootReady(page, { continueOnFailure: true, timeout: 600000 });
  lap('menu');
  await page.getByRole('button', { name: 'Local Duel', exact: true }).click();
  await page.getByRole('button', { name: new RegExp(`Setting ${SETTING} `) }).click();
  // One army per side: a kingdom the other side holds is disabled, so a swap goes by way of a third kingdom.
  const army = (side, name) => page.locator(`input[name="match-army-${side}"][aria-label="${name}"]`);
  if (!(await army('w', GAME.white).isEnabled())) {
    const spare = ['Korvenia', 'Kwind-09', 'Aethelgard', 'Solforiz'].find((name) => name !== GAME.white && name !== GAME.black);
    await army('b', spare).check();
  }
  await army('w', GAME.white).check();
  await army('b', GAME.black).check();
  for (const [side, name] of [['w', GAME.white], ['b', GAME.black]]) if (!(await army(side, name).isChecked())) throw new Error(`${name} is not fielded for ${side}`);
  lap(`armies ${GAME.white} (White) v ${GAME.black} (Black)`);
  await page.getByRole('button', { name: 'Start match', exact: true }).click();
  // The match's own opening plays as the battlefield comes up, in real time (slowly here): it is cut short as soon as
  // it is on stage. The rig can stage the engine's opening camera itself (camera.type "opening").
  await page.waitForFunction(() => { const m = document.querySelector('.match-experience'); return m && (m.getAttribute('data-match-ready') === 'true' || (m.getAttribute('data-match-opening') ?? 'none') !== 'none'); }, undefined, { timeout: 1800000, polling: 500 });
  await page.evaluate(() => window.__crownfallMatchEngine?.skipMatchOpening());
  await page.locator('.match-experience[data-match-ready="true"][data-match-mode="hotseat"]').waitFor({ timeout: 1800000 });
  await page.evaluate(() => document.querySelector('.match-experience')?.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })));
  await page.waitForTimeout(3000);
  take.timings.loadSeconds = (Date.now() - t0) / 1000;
  lap('match ready');
  const setup = await page.evaluate(({ rotate }) => {
    const e = window.__crownfallMatchEngine;
    e.autoAdjusted = true;          // no automatic step down from Extra High when the frame rate is low (sampleFps)
    e.setRotateBoard(rotate);       // Local Duel turns the view to the side to move; held on White's side unless --rotate
    // The black-screen watchdog samples the canvas at 2, 3.4, 4.8, 6.2 and 8 s of match time and drops a layer of the
    // look for each black sample (post chain, reflections, then safe mode). Under the look a frame takes seconds, so the
    // samples fall in the rig's fast-forward, where the main view's draws are skipped and the canvas is black on purpose:
    // it would put the match into safe mode. The rig's own first frames show the picture is there; stand it down as the
    // game does once it has seen one ("a picture is on screen").
    const darkChecksBefore = e.darkFrameChecks;
    e.darkFrameChecks = Math.max(e.darkFrameChecks ?? 0, 5);
    const gl = e.renderer.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const canvas = document.querySelector('canvas[aria-label="Crownfall chessboard"]'), box = canvas.getBoundingClientRect();
    // Draws are skipped only inside the main view's own render, so the pictures the game paints over time (the
    // battlefield history, the wound masks) are still painted while the rig fast-forwards.
    const gate = (owner) => { if (!owner || owner.__rigGate) return; const render = owner.render.bind(owner); owner.render = (...a) => { window.__inMain = true; try { return render(...a); } finally { window.__inMain = false; } }; owner.__rigGate = true; };
    gate(e.postfx); gate(e.battlefieldRenderer);
    return { renderer: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), real: gl.getParameter(gl.RENDERER), preset: e.preset,
      textureCap: e.getTextureSizeCap(), pixelRatio: e.renderer.getPixelRatio(), buffer: [canvas.width, canvas.height], box: [box.width, box.height],
      look: !!e.battlefieldRenderer, darkChecks: darkChecksBefore, darkChecksStoodDown: true, fallbackStage: e.fallbackStage, safeMode: e.safeMode, bypassed: e.postfx?.isBypassed,
      history: !!e.battleHistory, equipment: !!e.equipment };
  }, { rotate: ROTATE });
  await page.evaluate(installRigCamera);
  // Gate the GL hook to the main view (harness skips every draw while __skipDraws; here only those inside it).
  await page.evaluate(() => {
    const proto = WebGL2RenderingContext.prototype;
    for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
      const hooked = proto[name];
      proto[name] = function (...args) { if (window.__skipDraws && !window.__inMain) { const s = window.__skipDraws; window.__skipDraws = false; try { return hooked.apply(this, args); } finally { window.__skipDraws = s; } } return hooked.apply(this, args); };
    }
  });
  if (LEAN_FROM !== null) await page.evaluate((now) => {
    window.__leanFF = now;
    // Nothing the main view draws while fast-forwarding is shown, so its clears and MSAA resolves can go too. Mipmaps
    // and uploads still run: a texture first used in a skipped frame must be whole when it is drawn.
    const proto = WebGL2RenderingContext.prototype;
    for (const name of ['clear', 'clearBufferfv', 'clearBufferiv', 'clearBufferuiv', 'clearBufferfi', 'blitFramebuffer']) {
      const hooked = proto[name];
      proto[name] = function (...args) { if (window.__leanFF && window.__skipDraws && window.__inMain) return; return hooked.apply(this, args); };
    }
  }, LEAN_FROM === '0');
  if (PROFILE) await page.evaluate(() => {
    const R = window.__clock.R, proto = WebGL2RenderingContext.prototype, prof = window.__glProfile = {};
    for (const name of Object.getOwnPropertyNames(proto)) {
      const d = Object.getOwnPropertyDescriptor(proto, name);
      if (!d || typeof d.value !== 'function' || name === 'constructor') continue;
      const f = d.value;
      proto[name] = function (...a) { if (!window.__skipDraws) return f.apply(this, a); const t = R.now(); try { return f.apply(this, a); } finally { const p = (window.__glProfile[name] ??= [0, 0]); p[0] += R.now() - t; p[1] += 1; } };
    }
  });
  take.setup = setup;
  take.fastForward = { leanFromPly: LEAN_FROM === null ? null : +LEAN_FROM, coalesceUploads: COALESCE };
  take.look = { ...(await lookState()), unavailableWarning: errors.some((e) => /battlefield look unavailable/.test(e)) };
  lap(`look ${JSON.stringify(take.look)}`);
  if (!take.look.active || take.look.unavailableWarning) console.warn('WARNING: the battlefield look is not running: the baked arena is staged instead');
  lap(`setup ${JSON.stringify(setup)}`);
  if (setup.preset !== QUALITY || (setup.bypassed && !setup.look) || setup.safeMode || setup.fallbackStage) console.warn('WARNING: the match is not at the asked quality or has fallen back', setup);
  await page.evaluate(() => window.__clock.go());

  // The timeline: one frame at a time on the virtual clock. Move n is played at moveFrame[n]; a shot of ply n starts
  // round(t * fps) frames after it.
  let frame = 0;
  const plies = GAME.moves.length;
  const pending = [...shots];
  const lastPly = Math.max(0, ...pending.map((shot) => shot.ply));
  let ply = 0;
  let nextMoveAt = Math.round((PLAN.firstMoveAfter ?? GAME.firstMoveAfter ?? 1.0) * FPS);   // ply 0: the board at rest before the first move
  const plyStart = { 0: 0 };
  let current = 'clean', crests = null;

  async function shoot(shot, startFrame) {
    // Fast-forward to the frame before the shot (and its pre-roll), drawing nothing.
    const first = startFrame - PREROLL;
    if (first > frame) { const r = await advance({ count: first - frame }); frame += r.done; }
    const wantCrests = shot.crests ?? (shot.framing === 'ui');
    if (shot.framing !== current || wantCrests !== crests) { await setFraming(shot.framing, wantCrests); current = shot.framing; crests = wantCrests; }
    const scripted = shot.camera && shot.camera !== 'game' && shot.camera.type !== 'opening';
    // The game's camera is where the player left it (the fights start from it and come back to it): a rig camera
    // must hand it back exactly as it found it, or every later fight is framed from the rig's last pose. A shot with
    // "keep": true leaves the game's camera at the rig's last pose on purpose, to steer the next fights' cameras (the
    // first full-size take, out/capture/chess/stills-v1, shows the effect). Before the first move the game puts its
    // camera back on its seat by itself, so keep only holds after the first move.
    const saved = scripted && !shot.keep ? await page.evaluate(() => { const e = window.__crownfallMatchEngine, p = e.postfx;
      return { position: e.camera.position.toArray(), quaternion: e.camera.quaternion.toArray(), target: e.controls.target.toArray(), fov: e.camera.fov, cinematic: !!p?.isCinematic, focus: p?.focus }; }) : null;
    if (shot.camera?.type === 'opening') {
      await page.evaluate((shots) => { const e = window.__crownfallMatchEngine; void e.playMatchOpening(shots, 'white'); }, shot.camera.shots);
    }
    const p0 = Date.now();
    for (let p = Math.max(0, frame - startFrame + PREROLL); frame < startFrame; p += 1) {
      const pose = scripted ? poseAt(shot.camera, 0) : null;
      const r = await advance({ count: 1, draw: true, poses: pose ? [pose] : null }); frame += r.done;
    }
    // The first drawn frame of a new effect can cost minutes under SwiftShader (the sun spell's: 12.7 min at Extra
    // High); it lands in the pre-roll, so it is logged apart from the shot's own frames.
    const prerollSeconds = (Date.now() - p0) / 1000;
    if (PREROLL) lap(`  ${shot.name} pre-roll ${PREROLL} frame(s) ${prerollSeconds.toFixed(1)}s`);
    const multi = shot.frames > 1, dir = multi ? join(OUT, shot.name) : OUT;
    if (multi) await mkdir(dir, { recursive: true });
    const before = await stats();
    for (let i = 0; i < shot.frames; i += 1) {
      const u = shot.frames > 1 ? i / (shot.frames - 1) : 0;
      const pose = scripted ? poseAt(shot.camera, u) : null;
      const canvasGrab = GRAB === 'canvas' && shot.framing === 'clean';
      const jpeg = multi && JPEG ? +JPEG : null;
      const r = await advance({ count: 1, draw: true, poses: pose ? [pose] : null, grab: canvasGrab, jpeg });
      frame += r.done; frameTimes.push(r.ms);
      const g0 = Date.now();
      let bytes;
      if (canvasGrab) bytes = Buffer.from(r.image.split(',')[1], 'base64');
      else { const { data } = await cdp.send('Page.captureScreenshot', jpeg ? { format: 'jpeg', quality: jpeg } : { format: 'png' }); bytes = Buffer.from(data, 'base64'); }
      const file = multi ? join(dir, `f${String(i).padStart(4, '0')}.${jpeg ? 'jpg' : 'png'}`) : join(dir, `${shot.name}.png`);
      await writeFile(file, bytes);
      grabTimes.push(Date.now() - g0);
      if (i === 0 || i === shot.frames - 1) lap(`  ${shot.name} frame ${i + 1}/${shot.frames} game ${r.state.vt.toFixed(2)}s draw ${r.ms.toFixed(0)}ms grab ${Date.now() - g0}ms`);
    }
    if (shot.camera?.type === 'opening') await page.evaluate(() => window.__crownfallMatchEngine.skipMatchOpening());
    if (scripted && !saved) await page.evaluate(() => { const e = window.__crownfallMatchEngine; window.__rigCam = null; e.postfx?.setCinematic?.(false); e.camera.fov = e.lensFov; e.camera.updateProjectionMatrix(); });
    if (scripted && saved) await page.evaluate((saved) => { const e = window.__crownfallMatchEngine; window.__rigCam = null;
      e.camera.position.fromArray(saved.position); e.camera.quaternion.fromArray(saved.quaternion); e.controls.target.fromArray(saved.target);
      e.camera.fov = saved.fov; e.camera.updateProjectionMatrix(); e.postfx?.setCinematic?.(saved.cinematic, saved.focus ?? 11); }, saved);
    take.shots.push({ name: shot.name, ply: shot.ply, t: shot.t, frames: shot.frames, framing: shot.framing, camera: shot.camera, startFrame, gameSeconds: +(startFrame / FPS).toFixed(3), note: shot.note, prerollSeconds, stats: before });
  }

  while (pending.length) {
    // Shots due before the next move (or at the end of the game) are taken in order of their start frame.
    const due = pending.filter((shot) => shot.ply === ply).map((shot) => ({ shot, at: plyStart[ply] + Math.round(shot.t * FPS) })).sort((a, b) => a.at - b.at);
    // A shot is taken before the next move is played; the last ply's shots may run as long as they like.
    const before = due.filter((d) => ply >= plies || ply >= lastPly || d.at < nextMoveAt);
    if (before.length) { const { shot, at } = before[0]; pending.splice(pending.indexOf(shot), 1); lap(`shot ${shot.name} (ply ${ply} +${shot.t}s, frame ${at})`); await shoot(shot, at); continue; }
    if (ply >= plies || ply >= lastPly) { if (due.length === 0 && pending.length) { console.warn('unreachable shots', pending.map((s) => s.name)); } break; }
    // Play the next move at its frame.
    if (nextMoveAt > frame) { const r = await advance({ count: nextMoveAt - frame }); frame += r.done; }
    const move = GAME.moves[ply];
    const ok = await page.evaluate(([from, to, promo]) => { const e = window.__crownfallMatchEngine; void e.controller.tryMove(from, to, promo || undefined); return true; }, [move.slice(0, 2), move.slice(2, 4), move[4]]);
    ply += 1; plyStart[ply] = frame;
    if (LEAN_FROM !== null && ply === +LEAN_FROM) await page.evaluate(() => { window.__leanFF = true; });
    // Then run until the board is free again (shots of this ply that fall inside are taken on the way).
    let settled = null;
    const inside = () => pending.filter((shot) => shot.ply === ply).map((shot) => plyStart[ply] + Math.round(shot.t * FPS)).sort((a, b) => a - b);
    for (;;) {
      const next = inside()[0];
      if (next !== undefined && frame >= next - PREROLL) {
        const shot = pending.find((s) => s.ply === ply && plyStart[ply] + Math.round(s.t * FPS) === next);
        pending.splice(pending.indexOf(shot), 1);
        lap(`shot ${shot.name} (ply ${ply} +${shot.t}s, frame ${next}, during the move)`);
        await shoot(shot, next);
        const s = await page.evaluate(() => { const s = window.__crownfallMatchEngine.controller.getSnapshot(); return { plies: s.sanList.length, busy: !!s.busy }; });
        if (s.plies >= ply && !s.busy) { settled = s; break; }
        continue;
      }
      const r = await advance({ count: next !== undefined ? next - PREROLL - frame : 60, stop: { plies: ply } });
      frame += r.done;
      if (r.state.plies >= ply && !r.state.busy) { settled = r.state; break; }
      if (frame - plyStart[ply] > 90 * FPS) throw new Error(`move ${ply} ${move} did not settle in 90 s of game time`);
    }
    const san = GAME.san?.[ply - 1] ?? move;
    const hold = GAME.holds?.[ply] ?? (/x/.test(san) ? GAME.hold?.capture ?? 2.5 : GAME.hold?.quiet ?? 1.2);
    nextMoveAt = frame + Math.round(hold * FPS);
    lap(`ply ${String(ply).padStart(2)} ${san.padEnd(7)} settled at ${(frame / FPS).toFixed(2)}s (took ${((frame - plyStart[ply]) / FPS).toFixed(2)}s)${ok ? '' : ' REFUSED'}  ${await ffReport()}`);
    take.plies = { ...(take.plies ?? {}), [ply]: { san, start: +(plyStart[ply] / FPS).toFixed(3), settled: +(frame / FPS).toFixed(3) } };
  }
  take.lookEnd = await lookState();
  const [trace, sounds] = await page.evaluate(() => [window.__crownfallCombatTrace, window.__soundLog]);
  await writeFile(join(OUT, 'trace.json'), JSON.stringify(trace));
  await writeFile(join(OUT, 'sounds.json'), JSON.stringify(sounds));
} catch (error) {
  failure = error;
  console.error(error);
  await page.screenshot({ path: join(OUT, 'failure.png') }).catch(() => undefined);
} finally {
  const mean = (list) => list.length ? +(list.reduce((a, b) => a + b, 0) / list.length / 1000).toFixed(3) : null;
  take.timings = { ...take.timings, wallSeconds: (Date.now() - t0) / 1000, drawnFrames: frameTimes.length, secondsPerFrameDraw: mean(frameTimes), secondsPerFrameGrab: mean(grabTimes),
    secondsPerFrameTotal: frameTimes.length ? +((mean(frameTimes) + mean(grabTimes))).toFixed(3) : null };
  take.machine = { platform: process.platform, cpus: os.cpus().length, model: os.cpus()[0]?.model, memGB: +(os.totalmem() / 2 ** 30).toFixed(1) };
  take.browser = browser.version();
  take.errors = errors.filter((e) => !/GL Driver Message|THREE\.Clock|performance warning|KHR_parallel_shader_compile/i.test(e)).slice(0, 80);
  take.failure = failure ? String(failure.stack ?? failure) : null;
  await writeFile(join(OUT, 'take.json'), JSON.stringify(take, null, 1));
  lap(`${failure ? 'FAILED' : 'done'}: ${frameTimes.length} frames, ${JSON.stringify(take.timings)}`);
  await browser.close();
  if (failure) process.exitCode = 1;
}
