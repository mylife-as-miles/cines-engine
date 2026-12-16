/* kit/sheets/all/proof.js: the combined proof of the five Episode 02 kits (sections A to H), run in Chromium.
 *
 * THE ONE COMMAND, from the ep02 folder (through the team's lock: one browser at a time on this machine):
 *
 *   /tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh node kit/sheets/all/proof.js
 *
 * It writes kit/sheets/all/proof.json (no dates, no durations: two runs of the same files give the same file) and
 * kit/sheets/all/proof_frames.png (sixteen frames in which the five kits meet, each 480 px wide), prints a summary and
 * exits 0 when every section passed, 1 when a section has a failure, 2 when the proof itself could not run.
 * About five minutes. Options: --quick (skips the second, spied page load and the load-order pages: sections D and H
 * are then partly "not checked"), --no-png.
 *
 * What it does (the page side is proof.html + proof_page.js; the tests are proof_shared.js and proof_calls.js):
 *   A  two pages, ?with=0 (only pop_world.js, pop_people.js, bd_research.js) and ?with=1 (the act template's order):
 *      115 pictures of the shared rig, the shared world and BDR are drawn on both and compared pixel for pixel, twice
 *      (before and after everything else has run on the ?with=1 page); the shared objects' keys, values and functions
 *      are serialised on both pages and compared part by part.
 *   B  the names each file adds, looked at between two script loads; nothing a file added may change afterwards; the
 *      five kits loaded alone and in reverse order add the same names.
 *   C  every exported function with its defaults and each documented option value; every e2_ pose of every cast id at
 *      every drawing in both facings; throws, NaN / undefined coordinates, context state before and after each call.
 *   D  calls run twice on the page, every call again on a second page load, and a scan for clocks and random numbers.
 *   E  every pixel of every picture of the smoke: tokens, the shared rig's tones, blends, rec, the ochres, Episode 01.
 *   F  kit/ep02_kit.js still refuses.          G  every string drawn, against design/STORY.md; sizes; safe areas.
 *   H  every place under kit/ that names a shared cast id (static), and every POPP.figure call with one (at run time).
 * Nothing outside kit/sheets/all/ is written. No network. No clock or random number decides anything in the proof.
 */
'use strict';
const fs = require('fs'), path = require('path');
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const ALL = __dirname, EP = path.resolve(ALL, '../../..'), KIT = path.join(EP, 'kit');
const ARGS = process.argv.slice(2), QUICK = ARGS.includes('--quick'), NOPNG = ARGS.includes('--no-png');
const COMMAND = '/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh node kit/sheets/all/proof.js';
const W = 1920, H = 1080, PX = W * H;
const KITS = ['nora', 'family', 'sets', 'machine', 'research'];
const rel = p => path.relative(EP, p).split(path.sep).join('/');
const say = (...a) => console.log(...a);
const fnv = s => { let h = 0x811c9dc5 | 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(16).padStart(8, '0'); };
const group = (list, key) => { const m = {}; for (const x of list) { const k = key(x); (m[k] = m[k] || []).push(x); } return m; };

// ------------------------------------------------------------------------------------------------ files under kit/
function walk(dir, out) { for (const n of fs.readdirSync(dir).sort()) { const p = path.join(dir, n), st = fs.statSync(p); if (st.isDirectory()) walk(p, out); else if (/\.(js|html)$/.test(n)) out.push(p); } return out; }
const FILES = walk(KIT, []);
const isSheet = p => rel(p).startsWith('kit/sheets/');
const mine = p => /^kit\/sheets\/all\/proof/.test(rel(p));
// is column c of this line inside a comment? (// to the end of the line; lines of a block comment)
function commentState(lines) { const out = []; let block = false; for (const ln of lines) { let from = -1; if (block) { from = 0; const e = ln.indexOf('*/'); if (e >= 0) block = false; out.push({ all: e < 0, from: 0, to: e < 0 ? ln.length : e + 2 }); continue; }
    const b = ln.indexOf('/*'); const s = ln.search(/(^|[^:'"`\\])\/\//); if (b >= 0 && (s < 0 || b < s)) { const e = ln.indexOf('*/', b + 2); if (e < 0) block = true; out.push({ all: false, from: b, to: e < 0 ? ln.length : e + 2 }); } else if (s >= 0) out.push({ all: false, from: s + (ln[s] === '/' ? 0 : 1), to: ln.length }); else out.push(null); } return out; }

// H (static): every line under kit/ that names a shared cast id as a string or through POPP.cast
function scanStandIns(ids) {
  const hits = [], alt = ids.slice().sort((a, b) => b.length - a.length).join('|');
  const reQ = new RegExp('([\'"`])(' + alt + ')\\1', 'g'), reC = new RegExp('\\bcast\\s*(?:\\.\\s*(' + alt + ')\\b|\\[\\s*[\'"](' + alt + ')[\'"]\\s*\\])', 'g');
  for (const f of FILES) {
    const lines = fs.readFileSync(f, 'utf8').split('\n'), cs = commentState(lines);
    lines.forEach((ln, i) => {
      const found = []; let m;
      reQ.lastIndex = 0; while ((m = reQ.exec(ln))) found.push([m[2], m.index]);
      reC.lastIndex = 0; while ((m = reC.exec(ln))) found.push([m[1] || m[2], m.index]);
      // a loop over every id of the shared cast table that draws each (no id is written out)
      const c2 = cs[i], at2 = ln.search(/Object\s*\.\s*keys\s*\(\s*POPP\s*\.\s*cast\s*\)/);
      if (at2 >= 0 && !(c2 && at2 >= c2.from && at2 < c2.to) && lines.slice(i, i + 5).some(l => /\bfigure\s*\(/.test(l)))
        hits.push({ file: rel(f), line: i + 1, ids: ['every id of POPP.cast'], kind: 'draws', where: mine(f) ? 'the proof (its control)' : isSheet(f) ? 'sheet code' : 'kit code', text: ln.trim().slice(0, 200) });
      if (!found.length) return;
      const c = cs[i], code = found.filter(([, at]) => !(c && at >= c.from && at < c.to));
      const idsHere = [...new Set(found.map(x => x[0]))];
      const draws = /\bfigure\s*\(|\bvariant\s*\(|\btopdown\s*\(|\bcast\s*[.[]|\bfigureOn\b|who\s*[:=]|id\s*[:=]/.test(ln);
      hits.push({ file: rel(f), line: i + 1, ids: idsHere, kind: !code.length ? 'comment' : draws ? 'draws' : 'names', where: mine(f) ? 'the proof (its control)' : isSheet(f) ? 'sheet code' : 'kit code', text: ln.trim().slice(0, 200) });
    });
  }
  // a local helper that draws a shared id (the sets sheets' sam()): every place that calls it draws that id too
  const strip = l => l.replace(/(['"`])(?:\\.|(?!\1).)*\1/g, '""');
  for (const h of hits.filter(h => h.kind === 'draws' && !/proof \(its control\)/.test(h.where))) {
    const lines = fs.readFileSync(path.join(EP, h.file), 'utf8').split('\n');
    let name = null, defLine = 0;
    for (let j = h.line - 1; j >= Math.max(0, h.line - 13) && !name; j--) {
      const m = /\bfunction\s+([A-Za-z_$][\w$]*)\s*\(/.exec(lines[j]); if (!m) continue;
      let depth = 0, open = true; for (let k = j; k < h.line - 1 && open; k++) { for (const ch of strip(lines[k])) { if (ch === '{') depth++; else if (ch === '}') depth--; } if (depth <= 0) open = false; }
      if (open) { name = m[1]; defLine = j + 1; }
    }
    if (!name) continue;
    const dir = path.dirname(path.join(EP, h.file)), reCall = new RegExp('(?<![\\w$.])' + name.replace(/\$/g, '\\$') + '\\s*\\(');
    for (const f2 of FILES.filter(q => path.dirname(q) === dir)) {
      const l2 = fs.readFileSync(f2, 'utf8').split('\n'), cs2 = commentState(l2);
      l2.forEach((ln, i) => { if (f2 === path.join(EP, h.file) && i + 1 === defLine) return; const m = reCall.exec(ln); if (!m) return; const c = cs2[i]; if (c && m.index >= c.from && m.index < c.to) return;
        if (hits.some(x => x.file === rel(f2) && x.line === i + 1 && x.kind === 'draws')) return;
        hits.push({ file: rel(f2), line: i + 1, ids: h.ids, kind: 'draws', via: name + '() of ' + h.file + ':' + defLine, where: mine(f2) ? 'the proof (its control)' : isSheet(f2) ? 'sheet code' : 'kit code', text: ln.trim().slice(0, 200) }); });
    }
  }
  hits.sort((a, b) => a.file < b.file ? -1 : a.file > b.file ? 1 : a.line - b.line);
  return hits;
}
// D (static): clocks and random numbers in code (comments left out)
function scanClocks() {
  const hits = [], re = /Math\s*\.\s*random|\bDate\s*\.\s*now|\bnew\s+Date\b|\bDate\s*\(|performance\s*\.\s*now|requestAnimationFrame|setTimeout|setInterval|crypto\s*\.\s*getRandomValues/g;
  for (const f of FILES) { const lines = fs.readFileSync(f, 'utf8').split('\n'), cs = commentState(lines);
    lines.forEach((ln, i) => { let m; re.lastIndex = 0; while ((m = re.exec(ln))) { const c = cs[i]; if (c && m.index >= c.from && m.index < c.to) continue; hits.push({ file: rel(f), line: i + 1, what: m[0], where: mine(f) ? 'the proof' : isSheet(f) ? 'sheet code' : 'kit code', text: ln.trim().slice(0, 160) }); } }); }
  return hits;
}
// E (static): hex colours written into the kit files
function scanHex(tokens, rigTones, rigDraw) {
  const tokV = new Map(Object.entries(tokens).map(([k, v]) => [v.toUpperCase(), k])), rig = new Set(rigTones), rd = new Set(rigDraw), out = {};
  const long = h => (h.length === 4 ? '#' + h[1] + h[1] + h[2] + h[2] + h[3] + h[3] : h).toUpperCase();
  for (const f of FILES.filter(p => !isSheet(p))) { const lines = fs.readFileSync(f, 'utf8').split('\n'), cs = commentState(lines), r = { token: 0, rigTone: {}, rigDraw: {}, other: {}, inComments: 0 };
    lines.forEach((ln, i) => { let m; const re = /#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/g; while ((m = re.exec(ln))) { const c = cs[i]; if (c && m.index >= c.from && m.index < c.to) { r.inComments++; continue; } const h = long(m[0]);
      if (tokV.has(h)) r.token++; else { const T = rig.has(h) ? r.rigTone : rd.has(h) ? r.rigDraw : r.other; (T[h] = T[h] || []).push(i + 1); } } });
    out[rel(f)] = { tokenHexes: r.token, rigTones: Object.keys(r.rigTone).sort(), rigDraw: Object.keys(r.rigDraw).sort(), other: Object.fromEntries(Object.entries(r.other).map(([h, ls]) => [h, 'line ' + ls.slice(0, 6).join(', ')])), inComments: r.inComments }; }
  return out;
}
// G: the strings design/STORY.md allows
function storyWords() {
  const txt = fs.readFileSync(path.join(EP, 'design/STORY.md'), 'utf8').split('\n'), a = txt.findIndex(l => /^##\s+Every word on screen/.test(l));
  if (a < 0) return null; let b = txt.findIndex((l, i) => i > a && /^##\s/.test(l)); if (b < 0) b = txt.length;
  const sec = txt.slice(a + 1, b).join('\n'), list = []; let m; const re = /`([^`]+)`/g; while ((m = re.exec(sec))) list.push(m[1]);
  const q = /without quote marks:\s*([^\n]+?\?)/.exec(sec); const plain = q ? [q[1].trim()] : [];
  return { lines: [a + 1, b], backticked: list, plain, prose: sec };
}
function classify(s, story) {
  const t = s.trim(); if (!t) return { cls: 'empty' };
  if (/^[\d.,%\s]+$/.test(t)) return { cls: 'number' };
  const all = story.backticked.concat(story.plain);
  if (all.includes(t)) return { cls: 'exact', of: t };
  for (const a of all) { const i = a.indexOf(t); if (i < 0) continue; const before = i === 0 || /[\s•·]/.test(a[i - 1]) || /^[\s•·]/.test(s), after = i + t.length === a.length || /[\s•·]/.test(a[i + t.length]) || /[\s•·]$/.test(s);
    if (before && after) return { cls: 'part', of: a }; if (i === 0 || before) return { cls: 'typed on', of: a }; }
  if (/^[•·\s]+$/.test(t)) return { cls: 'part', of: '(a separator of a listed string)' };
  return { cls: 'not in STORY' };
}

const REC_MEANING = {
  'machine.recLight': 'the record light',
  'machine.phone': 'the recorder\'s dot and the dot beside Ellie\'s name, on the phone',
  'machine.phoneStand': 'the recorder\'s dot, on the phone on its stand',
  'sets.bedroom': 'the recorder\'s dot, on the phone the set stands or lays (Machine\'s phone)',
  'sets.setGuides': 'the recorder\'s dot of the set under the guides',
  'nora.figure:nora28': 'the recorder\'s dot, on the phone in her hand',
  'nora.noraHand': 'the recorder\'s dot, on the phone in her hand',
  'nora.figure:nora12': 'the one red button on her uniform',
  'nora.noraFace': 'the one red button on her uniform (age 12)'
};
// ------------------------------------------------------------------------------------------------ the run
(async () => {
  const OUT = { proof: 'Brain Dose Ep02: the combined proof of the five kits', command: COMMAND, quick: QUICK, canvas: null, order: null, sections: {}, problems: [] };
  const problem = (section, severity, what, detail) => { OUT.problems.push({ section, severity, what, detail: detail === undefined ? null : detail }); };
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const open = async query => {
    const page = await browser.newPage({ viewport: { width: 400, height: 300 }, deviceScaleFactor: 1 }); page.__errs = [];
    page.on('pageerror', e => page.__errs.push('pageerror: ' + e.message)); page.on('console', m => { if (m.type() === 'error') page.__errs.push('console: ' + m.text().slice(0, 300)); });
    await page.goto('file://' + path.join(ALL, 'proof.html') + query);
    await page.waitForFunction(() => window.PROOF && window.PROOF.ready === true, null, { timeout: 180000 });
    return page;
  };
  const errsOf = async page => (await page.evaluate(() => PROOF.errors)).map(e => e.at + ': ' + e.msg).concat(page.__errs);

  // ============================================================================================ the two pages
  say('loading ?with=0 and ?with=1 ...');
  const p0 = await open('?with=0'), p1 = await open('?with=1');
  const e0 = await errsOf(p0), e1 = await errsOf(p1);
  OUT.canvas = await p1.evaluate(() => PROOF.canvas); OUT.order = await p1.evaluate(() => PROOF.order); OUT.fonts = await p1.evaluate(() => PROOF.fonts);
  if (e0.length || e1.length) { problem('load', 'blocker', 'a page reported an error while loading', { with0: e0, with1: e1 }); }
  // the act template's order
  const tpl = fs.readFileSync(path.join(EP, 'src/ep02_act_template.html'), 'utf8'), tplOrder = []; { let m; const re = /<script[^>]*\bsrc\s*=\s*["']([^"']+)["']/g; while ((m = re.exec(tpl))) tplOrder.push(path.posix.normalize(path.posix.join('src', m[1]))); }
  const myOrder = OUT.order.map(f => path.posix.normalize(f));
  OUT.template = { file: 'src/ep02_act_template.html', scripts: tplOrder, sameOrderAsTheProof: JSON.stringify(tplOrder.map(f => path.posix.normalize(path.posix.join('.', f)))) === JSON.stringify(myOrder) };
  if (!OUT.template.sameOrderAsTheProof) problem('load', 'should_fix', 'the proof does not load the files in the act template\'s order', { template: tplOrder, proof: myOrder });

  // ============================================================================================ A, first pass
  const names = await p0.evaluate(() => PROOF.aNames()), names1 = await p1.evaluate(() => PROOF.aNames());
  const A = { tests: names.length, sameTestList: JSON.stringify(names) === JSON.stringify(names1), passes: [], different: [], caughtErrors: 0, pixelsCompared: 0, drawnPixels: 0, valuesCompared: 0 };
  const ref = [];
  const passA = async (label) => {
    const pass = { when: label, same: 0, different: 0 };
    for (let i = 0; i < names.length; i++) {
      if (!ref[i]) { ref[i] = await p0.evaluate(i => PROOF.runA(i), i); A.caughtErrors += ref[i].caught + (ref[i].err ? 1 : 0); A.drawnPixels += ref[i].drawn; A.valuesCompared += +ref[i].notes.split(':')[1]; }
      const r = await p1.evaluate(i => PROOF.runA(i), i); A.pixelsCompared += PX;
      if (r.hash === ref[i].hash && r.notes === ref[i].notes && r.err === ref[i].err) { pass.same++; continue; }
      pass.different++;
      const d = { test: names[i], when: label, pixels: null, hash: [ref[i].hash, r.hash], values: r.notes === ref[i].notes ? 'same' : 'different', err: [ref[i].err, r.err] };
      if (r.hash !== ref[i].hash) { const a = Buffer.from((await p0.evaluate(i => PROOF.runA(i, 'rgba'), i)).rgba, 'base64'), b = Buffer.from((await p1.evaluate(i => PROOF.runA(i, 'rgba'), i)).rgba, 'base64'); let n = 0, x0 = W, y0 = H, x1 = -1, y1 = -1; for (let k = 0; k < a.length; k += 4) if (a[k] !== b[k] || a[k + 1] !== b[k + 1] || a[k + 2] !== b[k + 2] || a[k + 3] !== b[k + 3]) { n++; const q = k / 4, x = q % W, y = (q / W) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } d.pixels = n; d.box = [x0, y0, x1, y1]; }
      if (r.notes !== ref[i].notes) { const a = (await p0.evaluate(i => PROOF.runA(i, 'notes'), i)).noteList, b = (await p1.evaluate(i => PROOF.runA(i, 'notes'), i)).noteList; d.firstDifferentValue = a.map((s, k) => [s, b[k]]).filter(x => x[0] !== x[1]).slice(0, 3).map(x => ({ without: String(x[0]).slice(0, 200), with: String(x[1]).slice(0, 200) })); }
      A.different.push(d);
    }
    A.passes.push(pass); return pass;
  };
  say('A: ' + names.length + ' pictures of the shared rig, world and BDR, without and with the kits ...');
  await passA('straight after loading');

  // the shared objects, part by part
  const s0 = await p0.evaluate(() => PROOF.snaps), s1 = await p1.evaluate(() => PROOF.snaps);
  const cmpParts = (a, b) => { const diff = []; for (const k of new Set(Object.keys(a).concat(Object.keys(b)))) if (a[k] !== b[k]) diff.push(k + (a[k] === undefined ? ' (only with the kits)' : b[k] === undefined ? ' (only without)' : '')); return { parts: Object.keys(a).length, bytes: Object.values(a).reduce((n, v) => n + +String(v).split(':')[1] || n, 0), different: diff }; };
  A.sharedObjects = {
    beforeAnyKit: cmpParts(s0.pristine.raw, s1.pristine.raw),
    editorial: cmpParts(s0.loaded.editorial, s1.loaded.editorial),
    bright: cmpParts(s0.loaded.bright, s1.loaded.bright),
    functions: s1.loaded.refs, palette: s1.loaded.palette, ep02Key: s1.loaded.ep02Keys, sharedPoses: [s0.loaded.sharedPoses, s1.loaded.sharedPoses], e2Poses: s1.loaded.e2Poses,
  };

  // ============================================================================================ B
  say('B: who added which name ...');
  const loads = await p1.evaluate(() => PROOF.loads), owners = await p1.evaluate(() => PROOF.owners());
  const B = { files: loads.map(l => ({ file: l.file, added: l.added.length, changed: l.changed, removed: l.removed, newGlobals: l.globals })), names: Object.values(owners).filter(f => !/shared/.test(f)).length, sharedPoseNamesHeld: Object.values(owners).filter(f => /shared/.test(f)).length, owners: {}, changedAfterLoad: null, alone: null, reversed: null };
  for (const [n, f] of Object.entries(owners)) (B.owners[f] = B.owners[f] || []).push(n);
  B.shadows = await p1.evaluate(() => { const K = POPW.ep02, C = POPP.ep02, out = []; for (const n of K.sets.concat(K.props, K.graphics)) { const w = []; if (n in POPW) w.push('POPW.' + n); if (POPW.PLACES && n in POPW.PLACES) w.push('POPW.PLACES.' + n); if (POPW.PROPS && n in POPW.PROPS) w.push('POPW.PROPS.' + n); if (window.BDR && n in BDR) w.push('BDR.' + n); if (w.length) out.push('POPW.ep02.' + n + ' beside ' + w.join(', ')); }
    for (const n of C.hooks) if (n in POPP) out.push('POPP.ep02.' + n + ' beside POPP.' + n); for (const n of Object.keys(C.cast)) if (n in POPP.cast) out.push('cast ' + n + ' is also a shared id'); return out; });
  for (const l of loads) { if (l.changed.length) problem('B', 'blocker', l.file + ' changed a name another file had added', l.changed); if (l.removed.length) problem('B', 'blocker', l.file + ' removed a name another file had added', l.removed); }

  // ============================================================================================ C, D, E, G: the smoke
  const total = await p1.evaluate(() => PROOF.calls());
  say('C D E G: ' + total + ' calls, one at a time on a 1920 x 1080 canvas ...');
  const recs = [];
  for (let a = 0; a < total; a += 60) { for (const r of await p1.evaluate(([a, b]) => PROOF.runSmoke(a, b), [a, Math.min(a + 60, total)])) recs.push(r); if ((a / 60) % 12 === 0) say('   ' + Math.min(a + 60, total) + ' / ' + total); }
  const S = await p1.evaluate(() => PROOF.smokeSummary());
  const frames = [], frameNames = await p1.evaluate(() => PROOF.frameNames());
  for (let i = 0; i < frameNames.length; i++) { const a = await p1.evaluate(i => PROOF.runFrame(i, false), i), f = await p1.evaluate(i => PROOF.runFrame(i, true), i), a2 = await p1.evaluate(i => PROOF.runFrame(i, false), i); frames.push({ name: a.name, steps: a.steps, err: a.err || f.err, sameWhenEveryStepIsFenced: a.hash === f.hash, sameTwice: a.hash === a2.hash, hash: a.hash }); }
  const meetings = await p1.evaluate(() => PROOF.meetings()), palette = await p1.evaluate(() => PROOF.paletteCheck()), fences = await p1.evaluate(() => PROOF.fences()), colourOpts = await p1.evaluate(() => PROOF.colourOptions()), rigLeaks = await p1.evaluate(() => PROOF.rigLeaks());
  if (!NOPNG) { const png = Buffer.from((await p1.evaluate(() => PROOF.sheet())).split(',')[1], 'base64'); fs.writeFileSync(path.join(ALL, 'proof_frames.png'), png); OUT.framesSheet = { file: 'kit/sheets/all/proof_frames.png', bytes: png.length, under1200000: png.length < 1200000 }; if (png.length >= 1200000) problem('C', 'minor', 'proof_frames.png is over 1.2 MB', png.length); }

  // ---- C
  const doc = recs.filter(r => !r.info), info = recs.filter(r => r.info);
  const short = r => r.label + (r.threw ? ': ' + r.threw : '');
  const byFn = list => Object.fromEntries(Object.entries(group(list, r => r.kit + '.' + r.fn)).map(([k, v]) => [k, v.length]));
  const C = {
    calls: recs.length, documented: doc.length, crossCombinations: info.length, sweep: recs.filter(r => r.sweep).length,
    perKit: Object.fromEntries(KITS.map(k => [k, recs.filter(r => r.kit === k).length])),
    exportedNames: S.exported.length, notCalled: S.exported.filter(e => { const n = e.split(':')[1]; return !Object.keys(S.cover).some(k => { const f = k.slice(k.indexOf('.') + 1); return f === n || f === 'figure:' + n; }); }),
    threw: doc.filter(r => r.threw).map(short), threwByFn: byFn(doc.filter(r => r.threw)),
    crossThrew: info.filter(r => r.threw).map(short),
    badCoordinates: Object.entries(group(doc.filter(r => r.bad), r => r.kit + '.' + r.fn + ': ' + r.bad.map(b => b.replace(/ = .*/, '')).join(', '))).map(([k, v]) => ({ what: k, value: v[0].bad[0].replace(/.* = /, ''), calls: v.length, first: v[0].label })),
    crossBadCoordinates: Object.entries(group(info.filter(r => r.bad), r => r.kit + '.' + r.fn + ': ' + r.bad.map(b => b.replace(/ = .*/, '')).join(', '))).map(([k, v]) => ({ what: k, value: v[0].bad[0].replace(/.* = /, ''), calls: v.length, first: v[0].label })),
    missingAnchors: doc.filter(r => r.missing).map(r => ({ call: r.label, missing: r.missing })),
    checks: doc.filter(r => r.check).map(r => ({ call: r.label, says: r.check })),
    leaks: Object.entries(group(recs.filter(r => r.leaks && !r.threw), r => r.kit + '.' + r.fn + ' | ' + r.leaks.map(l => l.replace(/: .*/, '')).join(', '))).map(([k, v]) => ({ fn: k.split(' | ')[0], left: k.split(' | ')[1], calls: v.length, documentedCalls: v.filter(r => !r.info).length, example: v[0].label + ' (' + v[0].leaks.join('; ').slice(0, 260) + ')', all: v.filter(r => !r.info).map(r => r.label.replace(/^\w+\./, '')).slice(0, 40) })),
    leaksAfterAThrow: recs.filter(r => r.leaks && r.threw).length,
    drewNothing: doc.filter(r => r.drawn === 0 && !r.blank && !r.threw).map(r => r.label),
    usesSetTransform: Object.entries(byFn(recs.filter(r => r.absT))).map(([k, v]) => k + ' x' + v),
    sharedRigBaseline: rigLeaks, callbacks: fences, colourOptions: colourOpts,
    frames, meetings, paletteOfTheSharedRig: palette,
  };
  for (const [fn, n] of Object.entries(C.threwByFn)) problem('C', 'blocker', fn + ' threw on ' + n + ' documented call' + (n > 1 ? 's' : ''), doc.filter(r => r.threw && r.kit + '.' + r.fn === fn).map(short).slice(0, 8));
  for (const b of C.badCoordinates) problem('C', 'should_fix', 'a returned anchor has a coordinate that is ' + b.value + ': ' + b.what + ' (' + b.calls + ' calls)', b.first);
  for (const l of C.leaks) if (l.documentedCalls) problem('C', 'should_fix', l.fn + ' leaves the context changed: ' + l.left + ' (' + l.documentedCalls + ' documented calls)', l.example);
  for (const m of C.missingAnchors) problem('C', 'minor', 'a documented anchor is missing: ' + m.missing.join(', '), m.call);
  for (const c of C.checks) problem('C', 'should_fix', c.says, c.call);
  if (C.notCalled.length) problem('C', 'blocker', 'exported names the smoke never called', C.notCalled);
  for (const f of frames) { if (f.err) problem('C', 'blocker', 'a frame of all five kits threw', f); else if (!f.sameWhenEveryStepIsFenced) problem('C', 'should_fix', 'a frame changes when each step is fenced: a step depends on what an earlier one left on the context', f.name); }
  for (const m of meetings) if (!m.ok) problem('C', 'should_fix', 'where two kits meet: ' + m.what, m);
  for (const f of fences) if (f.left.length || f.err) problem('C', 'minor', 'a page\'s callback is not fenced: ' + f.api.replace(/\s+/g, ' '), f.err || f.left.join(', '));
  if (C.drewNothing.length) problem('C', 'minor', C.drewNothing.length + ' calls drew nothing', C.drewNothing.slice(0, 10));

  // ---- D (first half: twice on one page)
  const det = recs.filter(r => r.det !== undefined), timed = det.filter(r => /\bt -?[\d.]+|\bT\b|twoTaps|fanTick|noraSing/.test(r.label));
  const D = { calledTwice: det.length, identical: det.filter(r => r.det === 1).length, different: det.filter(r => r.det === 0).map(r => r.label), perKit: Object.fromEntries(KITS.map(k => [k, det.filter(r => r.kit === k).length])), timeDriven: timed.length, pixelsCompared: det.length * PX,
    framesTwice: frames.filter(f => f.sameTwice).length + ' of ' + frames.length, secondPageLoad: null, clocksInCode: null, clocksAtRunTime: null };
  for (const l of D.different) problem('D', 'blocker', 'the same call twice gave different pixels', l);

  // ---- E
  const col = S.colours, tok = await p1.evaluate(() => POPW.ep02.TOK);
  const E = {
    pictures: col.images, pixels: col.totalPx,
    tokens: Object.fromEntries(Object.entries(col.tokens).map(([k, v]) => [k, { px: v.px, pictures: v.images }])), tokensNeverDrawn: Object.keys(tok).filter(k => !col.tokens[k]),
    sharedRigTones: Object.fromEntries(Object.entries(col.rig).map(([k, v]) => [k, { px: v.px, pictures: v.images, by: Object.keys(v.by) }])),
    sharedRigDrawingColours: Object.fromEntries(Object.entries(col.rigdraw).map(([k, v]) => [k, { px: v.px, pictures: v.images, by: Object.keys(v.by) }])),
    antialiasedBlendPx: col.blendPx, edgeRowPx: col.edgePx, edgeRowColours: col.edgeColours, unexplainedFringePx: col.fringePx, worstFringe: col.worstFringe.slice(0, 6),
    offColours: Object.entries(col.off).sort((a, b) => b[1].px - a[1].px).map(([k, v]) => ({ colour: k, px: v.px, pictures: v.images, longestRun: v.maxRun, firstAt: v.at, first: v.first, by: Object.keys(v.by) })),
    tints: Object.entries(col.tint).sort((a, b) => b[1].px - a[1].px).map(([k, v]) => ({ colour: k, px: v.px, pictures: v.images, between: v.between, firstAt: v.at, first: v.first, by: Object.keys(v.by) })),
    ghosted: { px: col.ghost.px, colours: Object.keys(col.ghost.colours).length, calls: Object.keys(col.ghost.calls) },
    rec: Object.fromEntries(Object.entries(col.rec).map(([k, v]) => [k, { px: v.px, pictures: v.images, clusters: v.clusters, notDots: v.notDots, inTheUniformButton: v.button || 0, largestPx: v.largest }])),
    // design/LOOK.md: rec is the record light, the one red button on Nora's uniform, the red dot beside Ellie's name and the
    // recorder's dot. Each function that draws rec, by which of those it is (read from the function, not from the pixels)
    recByMeaning: Object.fromEntries(Object.keys(col.rec).map(k => [k, REC_MEANING[k] || 'NOT IN LOOK.md\'s LIST'])),
    recOutsideItsMeaning: col.recBad.filter(b => b.expected === 'no rec here').map(b => ({ call: b.call, expected: b.expected, clusters: b.clusters })),
    recShapesThatAreNoDot: col.recBad.filter(b => b.expected !== 'no rec here').map(b => ({ call: b.call, clusters: b.clusters })),
    ochre: Object.fromEntries(Object.entries(col.ochre).map(([k, v]) => [k, { px: v.px, pictures: v.images, expected: v.allowed }])),
    ochreOutsideTheMachine: col.ochreBad.map(b => ({ call: b.call, px: b.px, tokens: b.tokens, clusters: b.clusters })),
    episode01: { exactPx: col.banned.exactPx, exact: col.banned.exact, flatInsideTheGuardsTolerance: Object.entries(col.banned.flat).map(([k, v]) => ({ colour: k, guardCallsIt: v.name, px: v.px, pictures: v.images, firstAt: v.at, blendOf: v.blendOf, ghosted: v.ghost, first: v.first, by: Object.keys(v.by) })), fringePxInsideTheGuardsTolerance: col.banned.fringePx },
    hexesInKitFiles: scanHex(tok, S.rigTones, S.rigDraw),
  };
  for (const o of E.offColours) problem('E', 'should_fix', 'a flat colour that is no token, no shared tone and no blend of two: ' + o.colour + ' (' + o.px + ' px in ' + o.pictures + ' pictures)', o.first);
  for (const b of E.recOutsideItsMeaning) problem('E', 'should_fix', 'rec where no record light, dot or uniform button is expected', b);
  for (const b of E.recShapesThatAreNoDot) problem('E', 'minor', 'rec drawn as a shape that is no filled dot (a ring: the record control when it is not recording): ' + b.call, b.clusters);
  for (const [k, v] of Object.entries(E.recByMeaning)) if (/NOT IN LOOK/.test(v)) problem('E', 'minor', k + ' draws rec (' + E.rec[k].px + ' px in ' + E.rec[k].pictures + ' pictures) and design/LOOK.md\'s list of what rec may be does not name it', E.rec[k]);
  for (const b of E.ochreOutsideTheMachine) problem('E', 'should_fix', 'ochre outside the machine and its tickets', b);
  if (col.banned.exactPx) problem('E', 'blocker', 'one of Episode 01\'s reserved colours is drawn', col.banned.exact);
  for (const f of E.episode01.flatInsideTheGuardsTolerance) if (!f.ghosted) problem('E', 'minor', 'a flat blend that the base guard would call "' + f.guardCallsIt + '": ' + f.colour + ' (' + f.px + ' px, ' + f.blendOf + ')', f.first);
  const loose = colourOpts.filter(c => /px of/.test(c.reserved) || /px of/.test(c.name));
  if (loose.length) problem('E', 'should_fix', loose.length + ' colour options draw whatever they are given (a token name read as a CSS colour, a hex that is no token, a reserved colour)', loose.map(c => c.kit + ' ' + c.api + ' {' + c.option + '}'));

  // ---- G
  const story = storyWords(), G = { story: story ? { lines: story.lines, strings: story.backticked.concat(story.plain) } : null, strings: [], notInStory: [], staging: [], smallestInFullFrameBuilders: null, under22: [], inCaptionBand: [], outsideTitleSafe: [], offCanvasTexts: 0, storyStringsNoKitDraws: [] };
  if (!story) problem('G', 'blocker', 'design/STORY.md has no "Every word on screen" list', null);
  else {
    const seen = new Set(); let minFull = null;
    for (const t of S.texts) {
      const c = classify(t.s, story), onlyStaging = t.by.every(b => b.fn === 'sets.setGuides');
      if (c.cls === 'empty') continue;
      const row = { s: t.s, cls: c.cls, of: c.of || null, drawn: t.n, minPx: t.minPx, maxPx: t.maxPx, by: t.by.map(b => b.fn + ' (from ' + b.minPx + ' px)') };
      if (onlyStaging) { G.staging.push(t.s); continue; }
      G.strings.push(row); if (c.of) seen.add(c.of);
      if (c.cls === 'not in STORY') G.notInStory.push(row);
      if (t.minFull != null && (minFull == null || t.minFull < minFull.px)) minFull = { px: t.minFull, s: t.s };
      for (const b of t.by) if (b.minPx != null && b.minPx < 21.95 && b.fn !== 'sets.setGuides') G.under22.push({ s: t.s, fn: b.fn, px: b.minPx, at: b.at });
      for (const b of t.band) G.inCaptionBand.push({ s: t.s, call: b.call, box: b.box });
      for (const u of t.unsafe) G.outsideTitleSafe.push({ s: t.s, call: u.call, box: u.box });
      G.offCanvasTexts += t.offMain;
    }
    G.smallestInFullFrameBuilders = minFull; G.stagingStrings = G.staging.length; G.staging = G.staging.slice(0, 12);
    G.storyStringsNoKitDraws = story.backticked.concat(story.plain).filter(s => !seen.has(s));
    G.under22ByFn = Object.entries(group(G.under22, u => u.fn)).map(([fn, v]) => ({ fn, strings: [...new Set(v.map(x => x.s))].length, smallestPx: Math.min(...v.map(x => x.px)), at: v.slice().sort((a, b) => a.px - b.px)[0].at })).sort((a, b) => a.smallestPx - b.smallestPx);
    G.smallestAnywhere = G.under22.length ? G.under22.slice().sort((a, b) => a.px - b.px)[0] : null; G.under22 = G.under22.length;
    for (const r of G.notInStory) problem('G', 'should_fix', 'a string the kits draw that is not in STORY.md\'s list: "' + r.s + '"', r.by);
    for (const b of G.inCaptionBand) problem('G', 'should_fix', 'text inside the caption band in a full-frame builder: "' + b.s + '"', b);
    for (const b of G.outsideTitleSafe) problem('G', 'should_fix', 'text outside title safe in a full-frame builder: "' + b.s + '"', b);
    if (minFull && minFull.px < 21.95) problem('G', 'should_fix', 'a full-frame builder draws type under 22 px', minFull);
    for (const u of G.under22ByFn) problem('G', 'minor', u.fn + ' draws ' + u.strings + ' string' + (u.strings > 1 ? 's' : '') + ' under 22 px at some documented size (smallest ' + u.smallestPx + ' px)', u.at);
  }

  // ============================================================================================ the state afterwards: B, A again, then F
  const hold = await p1.evaluate(() => PROOF.holdCheck()), baseSame = await p1.evaluate(() => PROOF.baseSame());
  B.changedAfterLoad = hold; B.baseUnchanged = baseSame;
  if (hold.length) problem('B', 'blocker', 'a name changed after its file had loaded (during the calls)', hold.slice(0, 10));
  if (baseSame && (baseSame.refs.length || !baseSame.sig)) problem('B', 'blocker', 'the base (kit/ep02_kit.js) was changed by a kit', baseSame);
  const sAfter = await p1.evaluate(() => PROOF.snap('after'));
  A.sharedObjects.afterAllTheCalls = { editorial: cmpParts(s1.loaded.editorial, sAfter.editorial), bright: cmpParts(s1.loaded.bright, sAfter.bright), functions: sAfter.refs, palette: sAfter.palette };
  say('A again, after ' + recs.length + ' calls ...');
  await passA('after every call of the smoke');
  const so = A.sharedObjects, soBad = [so.beforeAnyKit, so.editorial, so.bright, so.afterAllTheCalls.editorial, so.afterAllTheCalls.bright].some(x => x.different.length) || [so.functions, so.afterAllTheCalls.functions].some(f => f.changed.length || f.gone.length || f.added.length);
  A.ok = A.sameTestList && !A.different.length && !soBad && A.caughtErrors === 0;
  for (const d of A.different) problem('A', 'blocker', 'a shared picture differs with the kits loaded: ' + d.test + ' (' + d.when + ')', d);
  if (soBad) problem('A', 'blocker', 'a shared object differs with the kits loaded', so);
  if (A.caughtErrors) problem('A', 'should_fix', A.caughtErrors + ' of the shared control calls threw (on both pages alike)', null);

  say('F: the guard ...');
  const F = await p1.evaluate(() => PROOF.guard()); const holdF = await p1.evaluate(() => PROOF.holdCheck());
  F.namesUnchangedAfterwards = holdF.length === 0; F.ok = F.failed.length === 0 && F.nothingAdded && F.namesUnchangedAfterwards;
  for (const f of F.failed) problem('F', 'blocker', 'the base guard: ' + f.what + ' (wanted: ' + f.wanted + ', got: ' + f.got + ')', null);
  if (!F.nothingAdded) problem('F', 'blocker', 'a refused add left something behind', F.left);
  const guardList = F.list; delete F.list; F.kinds = Object.fromEntries(Object.entries(group(guardList, t => t.split(' -> ')[0].split(':')[0])).map(([k, v]) => [k, v.length]));
  const lateErrs = (await errsOf(p1)).filter(e => !e1.includes(e)); if (lateErrs.length) problem('load', 'should_fix', 'the page reported errors during the proof', lateErrs.slice(0, 8));

  // ============================================================================================ H (static) and D (static)
  const sharedIds = await p0.evaluate(() => Object.keys(POPP.cast));
  const standIns = scanStandIns(sharedIds), clocks = scanClocks();
  const Hs = { sharedIds, files: FILES.length, places: standIns.filter(h => h.kind !== 'comment'), inComments: standIns.filter(h => h.kind === 'comment').length, atRunTime: null };
  Hs.byFile = Object.entries(group(Hs.places, h => h.file)).map(([f, v]) => ({ file: f, where: v[0].where, lines: v.map(h => h.line), ids: [...new Set(v.flatMap(h => h.ids))] }));
  Hs.inKitCode = Hs.places.filter(h => h.where === 'kit code');
  // sheet pages (pictures of the kits) and the kits' own additive proofs (controls: the shared rig drawn to compare it)
  Hs.inSheetPages = Hs.places.filter(h => h.where === 'sheet code' && h.kind === 'draws' && !/\/proof\.(html|js)$/.test(h.file)).map(h => ({ at: h.file + ':' + h.line, ids: h.ids, via: h.via || null }));
  Hs.inAKitsOwnAdditiveProof = Hs.places.filter(h => h.where === 'sheet code' && /\/proof\.(html|js)$/.test(h.file)).map(h => ({ at: h.file + ':' + h.line, ids: h.ids, kind: h.kind }));
  if (Hs.inSheetPages.length) problem('H', 'blocker', 'sheet pages draw a shared cast id as a stand-in: ' + Hs.inSheetPages.length + ' places in ' + [...new Set(Hs.inSheetPages.map(h => h.at.replace(/:\d+$/, '')))].join(', '), Hs.inSheetPages.map(h => h.at + (h.via ? ' (through ' + h.via + ')' : '')));
  D.clocksInCode = { files: FILES.length, kitCode: clocks.filter(c => c.where === 'kit code'), sheetCode: clocks.filter(c => c.where === 'sheet code').map(c => c.file + ':' + c.line + ' ' + c.what), theProof: clocks.filter(c => c.where === 'the proof').map(c => c.file + ':' + c.line + ' ' + c.what) };
  for (const c of D.clocksInCode.kitCode) problem('D', 'blocker', 'a clock or a random number in kit code: ' + c.what, c.file + ':' + c.line);
  for (const h of Hs.inKitCode) if (h.kind === 'draws') problem('H', 'blocker', 'kit code draws a shared cast id: ' + h.ids.join(', '), h.file + ':' + h.line + '  ' + h.text);

  // ============================================================================================ the second page load (spied), and the load orders
  if (!QUICK) {
    say('D H: every call again on a second page load, with a spy on POPP.figure, Math.random, Date and performance.now ...');
    await p0.close();
    const p2 = await open('?with=1&spy=1'), e2 = await errsOf(p2); if (e2.length) problem('load', 'blocker', 'the spied page reported an error', e2);
    const recs2 = []; const total2 = await p2.evaluate(() => PROOF.calls());
    for (let a = 0; a < total2; a += 60) for (const r of await p2.evaluate(([a, b]) => PROOF.runSmoke(a, b), [a, Math.min(a + 60, total2)])) recs2.push(r);
    const diff = []; for (let i = 0; i < Math.max(recs.length, recs2.length); i++) if (!recs[i] || !recs2[i] || recs[i].hash !== recs2[i].hash || recs[i].label !== recs2[i].label) diff.push((recs[i] || recs2[i]).label);
    D.secondPageLoad = { calls: recs2.length, identical: recs2.length - diff.length, different: diff.slice(0, 20), pixelsCompared: recs2.length * PX };
    for (const l of diff.slice(0, 10)) problem('D', 'blocker', 'the same call on a second page load gave different pixels', l);
    for (let i = 0; i < frameNames.length; i++) await p2.evaluate(i => { PROOF.currentCall = 'frame ' + i; PROOF.runFrame(i, false); PROOF.currentCall = null; }, i);
    const spies = await p2.evaluate(() => PROOF.spies), during = Object.entries(spies.during).filter(([k]) => k !== '(outside a call)');
    D.clocksAtRunTime = { callsWatched: recs2.length + frameNames.length, mathRandom: spies.random, dateNow: spies.dateNow, newDate: spies.dateNew, performanceNow: spies.perfNow, duringACall: Object.fromEntries(during.slice(0, 20)), note: 'counts outside a call are the browser driver\'s own' };
    if (during.length) problem('D', 'blocker', 'a clock or a random number was read while a kit call ran', during.slice(0, 10));
    const fig = spies.figure.filter(f => f.call !== '(outside a call)');
    Hs.atRunTime = { callsWatched: recs2.length + frameNames.length, sharedFigureCalls: fig.length, by: Object.entries(group(fig, f => f.id + ' in ' + f.call.replace(/ .*/, ''))).map(([k, v]) => k + ' x' + v.length).slice(0, 30) };
    if (fig.length) problem('H', 'blocker', 'a kit call drew a shared cast id at run time', Hs.atRunTime.by);
    await p2.close();

    say('B: each kit alone, and the five in reverse order ...');
    B.alone = [];
    const addedBy = f => new Set(loads.find(l => l.file === f).added);
    for (const k of KITS) { const p = await open('?with=1&only=' + k), er = await errsOf(p), ls = await p.evaluate(() => PROOF.loads), mine = ls.find(l => l.file === 'kit/' + k + '.js'), want = addedBy('kit/' + k + '.js');
      const same = mine && mine.added.length === want.size && mine.added.every(n => want.has(n)); B.alone.push({ kit: k, errors: er, added: mine ? mine.added.length : 0, sameNamesAsInTheFullOrder: !!same });
      if (er.length) problem('B', 'should_fix', 'kit/' + k + '.js alone (after the base) reports an error: it needs another kit at load time', er); else if (!same) problem('B', 'should_fix', 'kit/' + k + '.js alone adds other names than in the full order', null);
      await p.close(); }
    { const p = await open('?with=1&reverse=1'), er = await errsOf(p), ls = await p.evaluate(() => PROOF.loads), ord = await p.evaluate(() => PROOF.order);
      const same = KITS.every(k => { const m = ls.find(l => l.file === 'kit/' + k + '.js'), want = addedBy('kit/' + k + '.js'); return m && m.added.length === want.size && m.added.every(n => want.has(n)) && !m.changed.length && !m.removed.length; });
      B.reversed = { order: ord.filter(f => /^kit\/(?!ep02_kit)/.test(f)), errors: er, sameNamesPerFile: same };
      if (er.length || !same) problem('B', 'should_fix', 'the kits loaded in reverse order do not add the same names', er);
      await p.close(); }
  } else { await p0.close(); }
  B.ok = !OUT.problems.some(p => p.section === 'B');
  D.ok = !OUT.problems.some(p => p.section === 'D') && (QUICK || (D.secondPageLoad && D.secondPageLoad.identical === D.secondPageLoad.calls));
  C.ok = !OUT.problems.some(p => p.section === 'C' && p.severity !== 'minor');
  E.ok = !OUT.problems.some(p => p.section === 'E' && p.severity !== 'minor');
  G.ok = !OUT.problems.some(p => p.section === 'G' && p.severity !== 'minor');
  Hs.ok = !OUT.problems.some(p => p.section === 'H');
  await browser.close();

  OUT.sections = { A, B, C, D, E, F, G, H: Hs };
  OUT.callsDigest = fnv(recs.map(r => r.label + r.hash).join('|')) + ':' + recs.length;
  OUT.ok = Object.values(OUT.sections).every(s => s.ok) && !OUT.problems.some(p => p.section === 'load');
  fs.writeFileSync(path.join(ALL, 'proof.json'), JSON.stringify(OUT, null, 1) + '\n');

  // ------------------------------------------------------------------------------------------------ the summary
  const mark = s => (s.ok ? 'ok  ' : 'FAIL');
  say('');
  say(mark(A) + ' A additive      ' + A.tests + ' pictures x ' + A.passes.length + ' passes, ' + A.pixelsCompared + ' px compared, ' + A.different.length + ' different; ' + A.valuesCompared + ' returned values; shared objects: ' + (so.editorial.parts + so.bright.parts) + ' parts, ' + so.functions.functions + ' functions, ' + (soBad ? 'DIFFERENT' : 'the same'));
  say(mark(B) + ' B collisions    ' + B.names + ' names from ' + B.files.length + ' files, ' + B.files.reduce((n, f) => n + f.changed.length + f.removed.length, 0) + ' overwritten, ' + hold.length + ' changed afterwards' + (B.alone ? '; alone: ' + B.alone.filter(a => a.sameNamesAsInTheFullOrder && !a.errors.length).length + ' of 5; reversed: ' + (B.reversed.sameNamesPerFile ? 'same' : 'DIFFERENT') : ''));
  say(mark(C) + ' C smoke         ' + C.calls + ' calls (' + C.documented + ' documented, ' + C.crossCombinations + ' cross combinations), ' + C.threw.length + ' threw, ' + C.badCoordinates.reduce((n, b) => n + b.calls, 0) + ' with a bad coordinate, ' + C.leaks.reduce((n, l) => n + l.documentedCalls, 0) + ' leak state; ' + frames.length + ' frames, ' + meetings.filter(m => !m.ok).length + ' of ' + meetings.length + ' meetings off');
  say(mark(D) + ' D determinism   ' + D.identical + ' of ' + D.calledTwice + ' calls identical twice (' + D.timeDriven + ' time-driven)' + (D.secondPageLoad ? '; second page load: ' + D.secondPageLoad.identical + ' of ' + D.secondPageLoad.calls : '; second page load not checked (--quick)') + '; clocks in kit code: ' + D.clocksInCode.kitCode.length);
  say(mark(E) + ' E colour        ' + E.pictures + ' pictures, ' + E.pixels + ' px; off colours: ' + E.offColours.length + ', tints: ' + E.tints.length + ', rec misuse: ' + E.recOutsideItsMeaning.length + ', rec shapes that are no dot: ' + E.recShapesThatAreNoDot.length + ', rec outside LOOK\'s list: ' + Object.values(E.recByMeaning).filter(v => /NOT IN LOOK/.test(v)).length + ', ochre misuse: ' + E.ochreOutsideTheMachine.length + ', Episode 01 exact px: ' + col.banned.exactPx);
  say(mark(F) + ' F guard         ' + F.tests + ' tests, ' + F.failed.length + ' failed, nothing added: ' + F.nothingAdded);
  say(mark(G) + ' G text          ' + G.strings.length + ' strings (+' + (G.stagingStrings || 0) + ' staging labels), not in STORY: ' + G.notInStory.map(r => JSON.stringify(r.s)).join(', ') + '; smallest in a full-frame builder: ' + (G.smallestInFullFrameBuilders ? G.smallestInFullFrameBuilders.px + ' px' : 'n/a') + '; smallest anywhere: ' + (G.smallestAnywhere ? G.smallestAnywhere.px + ' px (' + G.smallestAnywhere.fn + ')' : 'n/a') + '; caption band: ' + G.inCaptionBand.length + ', outside title safe: ' + G.outsideTitleSafe.length);
  say(mark(Hs) + ' H stand-ins     ' + Hs.places.length + ' places in ' + Hs.byFile.length + ' files (' + Hs.inKitCode.length + ' in kit code, ' + Hs.inSheetPages.length + ' in sheet pages, ' + Hs.inAKitsOwnAdditiveProof.length + ' in a kit\'s own additive proof)' + (Hs.atRunTime ? '; at run time: ' + Hs.atRunTime.sharedFigureCalls + ' shared figures in ' + Hs.atRunTime.callsWatched + ' calls' : ''));
  say('');
  for (const p of OUT.problems) say('  [' + p.section + ' ' + p.severity + '] ' + p.what);
  say('\nwrote ' + rel(path.join(ALL, 'proof.json')) + (NOPNG ? '' : ' and ' + rel(path.join(ALL, 'proof_frames.png'))));
  process.exit(OUT.ok ? 0 : 1);
})().catch(e => { console.error('the proof could not run:', e); process.exit(2); });
