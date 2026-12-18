#!/usr/bin/env node
// Short 08's word table: writes src/s08_timing.js (window.S08_VO), which the page hangs every beat on.
// Adapted from short06/tools/retime.js.
//
//   node tools/retime.js                    the provisional grid: the PDF's rows (00:00.0-00:02.8 ...), each sentence's
//                                           words spread over a span inside its row
//   node tools/retime.js --words [FILE]     Sound's words.json for Short 08 (default ../audio/vo/words.json): a list of
//                                           {w, t0, t1[, line]} (or {words: [...]}) -> the real table; the page re-times
//
// Sound's words are ALIGNED to the locked narration (script/Brain_Dose_Short_08_Voiceover.txt) token by token (an edit
// distance alignment), so the page's line ids (S8_1 .. S8_11, one per paragraph) hold whatever ids or tokenisation Sound
// uses ("two thousand four" as words or "2004", "a hundred" or "100"). A script word Sound has no match for takes its time
// from its neighbours. Then: node tools/render_s08.js cues (design/cues.json) and a re-render. The page never hard-codes
// a narrated second.
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'src', 's08_timing.js');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }

// The locked voice-over, one id per paragraph. spans: one [t0, t1] per sentence, inside the PDF row (provisional).
// The PDF: "Give the viewer half a beat after each offer"; "Let the camera pull back before you say hallway".
const LINES = [
  { id: 'S8_1', row: '00:00.0-00:02.8', sentences: ['One free hour.', 'Pick a door.'], spans: [[0.30, 1.15], [1.50, 2.35]] },
  { id: 'S8_2', row: '00:02.8-00:05.8', sentences: ['Start that novel.', 'Play piano.', 'Bake bread.'], spans: [[2.85, 3.70], [4.05, 4.70], [5.00, 5.60]] },
  { id: 'S8_3', row: '00:05.8-00:08.5', sentences: ['Quick.', 'The other two are shrinking.'], spans: [[5.85, 6.25], [6.65, 8.10]] },
  { id: 'S8_4', row: '00:08.5-00:13.0', sentences: ['Would you give up a minute to keep one open?'], spans: [[8.60, 11.30]] },
  { id: 'S8_5', row: '00:13.0-00:14.8', sentences: ['How about another?'], spans: [[13.05, 14.10]] },
  { id: 'S8_6', row: '00:14.8-00:22.8', sentences: ['In their two thousand four study, Keeping Doors Open, Jiwoong Shin and Dan Ariely gave players a hundred clicks.'], spans: [[14.90, 22.30]] },
  { id: 'S8_7', row: '00:22.8-00:28.2', sentences: ['Three rooms.', 'Clicks inside could earn money.', 'Each switch cost a click.'], spans: [[22.85, 23.65], [24.05, 25.75], [26.15, 27.80]] },
  { id: 'S8_8', row: '00:28.2-00:34.8', sentences: ['With fixed doors, players averaged just over seven switches.', 'With shrinking doors?', 'Nearly seventeen.'], spans: [[28.25, 31.45], [31.85, 32.95], [33.40, 34.40]] },
  { id: 'S8_9', row: '00:34.8-00:38.7', sentences: ['And every room offered the same average payout.'], spans: [[34.85, 37.90]] },
  { id: 'S8_10', row: '00:38.7-00:41.6', sentences: ['She did it.', 'Every door’s open.'], spans: [[38.75, 39.55], [39.95, 41.10]] },
  { id: 'S8_11', row: '00:41.6-00:46.0', sentences: ['And she spent her whole hour in the hallway.'], spans: [[41.65, 44.20]] },
];
const norm = w => String(w).toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]/g, '');
function weight(w) {
  const s = w.toLowerCase().replace(/[^a-z ]/g, '');
  const syl = (s.match(/[aeiouy]+/g) || []).length || 1;
  return 0.55 + syl * 0.45 + (/[,.?:”]$/.test(w) ? 0.35 : 0);
}
// the script's tokens, in order, with their line ids
const SCRIPT = [];
for (const L of LINES) L.sentences.forEach((s, i) => s.split(/\s+/).forEach(w => SCRIPT.push({ w, line: L.id, sent: i })));

function provisional() {
  const words = [];
  for (const L of LINES) {
    L.sentences.forEach((s, i) => {
      const ws = s.split(/\s+/), wt = ws.map(weight), tot = wt.reduce((a, b) => a + b, 0), [a, b] = L.spans[i];
      let t = a;
      ws.forEach((w, j) => { const d = (b - a) * wt[j] / tot; words.push({ w, t0: +t.toFixed(3), t1: +(t + d * 0.92).toFixed(3), line: L.id }); t += d; });
    });
  }
  return { source: 'provisional: the PDF timecodes (Short 08 production script), words spread inside each row; re-time with --words', provisional: true, duration: 46.0, words };
}

// expand a spoken token into comparable pieces: "2004" -> two thousand four, "100" -> hundred, hyphens split
const NUM = { '2004': ['two', 'thousand', 'four'], '100': ['hundred'], '7': ['seven'], '17': ['seventeen'], '747': ['seven'], '1670': ['seventeen'] };
function pieces(w) {
  const raw = String(w).replace(/[“”"]/g, '');
  const d = raw.replace(/[^0-9]/g, '');
  if (d && NUM[d]) return NUM[d];
  return raw.split(/-/).map(norm).filter(Boolean);
}
function fromSound(file) {
  const js = JSON.parse(fs.readFileSync(file, 'utf8'));
  const list = (Array.isArray(js) ? js : js.words).filter(w => w && w.t0 != null).slice().sort((a, b) => a.t0 - b.t0);
  // flatten both sides into pieces, keeping the owner index
  const A = [], B = [];
  SCRIPT.forEach((s, i) => s.w.split(/-/).map(norm).filter(Boolean).forEach(p => A.push({ p, i })));
  list.forEach((s, j) => pieces(s.w).forEach(p => B.push({ p, j })));
  // edit-distance alignment (match 0, substitute 1, gap 1)
  const n = A.length, m = B.length, D = [...Array(n + 1)].map(() => new Int32Array(m + 1));
  for (let i = 0; i <= n; i++) D[i][0] = i; for (let j = 0; j <= m; j++) D[0][j] = j;
  for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) D[i][j] = Math.min(D[i - 1][j - 1] + (A[i - 1].p === B[j - 1].p ? 0 : 1), D[i - 1][j] + 1, D[i][j - 1] + 1);
  const hit = new Map(); let i = n, j = m, matched = 0;
  while (i > 0 && j > 0) {
    if (D[i][j] === D[i - 1][j - 1] + (A[i - 1].p === B[j - 1].p ? 0 : 1)) { if (A[i - 1].p === B[j - 1].p) { matched++; const si = A[i - 1].i; const r = hit.get(si) || []; r.push(B[j - 1].j); hit.set(si, r); } i--; j--; }
    else if (D[i][j] === D[i - 1][j] + 1) i--; else j--;
  }
  const words = SCRIPT.map((s, k) => {
    const js2 = hit.get(k);
    if (js2 && js2.length) { const ws = js2.map(x => list[x]); return { w: s.w, t0: Math.min(...ws.map(x => x.t0)), t1: Math.max(...ws.map(x => x.t1)), line: s.line }; }
    return { w: s.w, t0: null, t1: null, line: s.line };
  });
  // fill gaps from neighbours
  for (let k = 0; k < words.length; k++) if (words[k].t0 == null) {
    let a = k - 1; while (a >= 0 && words[a].t0 == null) a--;
    let b = k + 1; while (b < words.length && words[b].t0 == null) b++;
    const t0 = a >= 0 ? words[a].t1 : 0, t1 = b < words.length ? words[b].t0 : t0 + 0.3;
    const nGap = b - a - 1, idx = k - a;
    words[k].t0 = +(t0 + (t1 - t0) * (idx - 1) / nGap).toFixed(3); words[k].t1 = +(t0 + (t1 - t0) * idx / nGap).toFixed(3); words[k].filled = true;
  }
  const filled = words.filter(w => w.filled).map(w => w.w);
  console.log(`aligned ${matched}/${A.length} script pieces to ${list.length} spoken words` + (filled.length ? `; filled from neighbours: ${filled.join(' ')}` : ''));
  let duration = js.duration || null;
  const lf = path.join(path.dirname(file), 'lines.json');
  if (!duration && fs.existsSync(lf)) { try { duration = JSON.parse(fs.readFileSync(lf, 'utf8')).duration || null; } catch (e) { /* none */ } }
  return { source: path.relative(DIR, file), provisional: false, duration, words };
}
const V = opt.words ? fromSound(opt.words === true ? path.join(DIR, 'audio', 'vo', 'words.json') : path.resolve(opt.words)) : provisional();
const n = V.words.length;
const body = `// Short 08 word table (written by tools/retime.js; do not edit by hand). ${V.source}\n` +
  `window.S08_VO = ${JSON.stringify({ source: V.source, provisional: V.provisional, duration: V.duration, words: V.words })};\n`;
fs.writeFileSync(OUT, body);
console.log(`${path.relative(DIR, OUT)}: ${n} words, ${V.provisional ? 'provisional' : 'from ' + V.source}; last word ends ${V.words[n - 1].t1} s`);

// design/captions.json: resolve each segment's word anchors ('from'/'to': LINE.word[#nth][.end][+/-s]) into t0/t1
const CAP = path.join(DIR, 'design', 'captions.json');
if (fs.existsSync(CAP)) {
  const cfg = JSON.parse(fs.readFileSync(CAP, 'utf8'));
  const anchor = spec => {
    const m = spec.match(/^(S8_\d+)\.([^.#+\s]+?)(?:#(\d+))?(\.end)?([+-]\d*\.?\d+)?$/);
    if (!m) throw new Error('captions.json: bad anchor ' + spec);
    const hits = V.words.filter(w => w.line === m[1] && norm(w.w) === norm(m[2]));
    const w = hits[(+m[3] || 1) - 1];
    if (!w) throw new Error('captions.json: no word ' + spec);
    return +((m[4] ? w.t1 : w.t0) + (+m[5] || 0)).toFixed(3);
  };
  for (const sg of cfg.segments || []) { if (sg.from) sg.t0 = anchor(sg.from); if (sg.to) sg.t1 = anchor(sg.to); }
  cfg.segments.sort((a, b) => a.t0 - b.t0);
  fs.writeFileSync(CAP, JSON.stringify(cfg, null, 2) + '\n');
  console.log(`${path.relative(DIR, CAP)}: ${cfg.segments.length} segments re-timed`);
}
