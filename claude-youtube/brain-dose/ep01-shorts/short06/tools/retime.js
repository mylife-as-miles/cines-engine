#!/usr/bin/env node
// Short 06's word table: writes src/s06_timing.js (window.S06_VO), which the page hangs every beat on.
// Adapted from short04/tools/retime.js.
//
//   node tools/retime.js                    the provisional grid: the PDF's rows (00:00.0-00:02.5 ...), each sentence's
//                                           words spread over a span inside its row
//   node tools/retime.js --words FILE       Sound's words.json for Short 06 (default ../audio/vo/words.json): a list of
//                                           {w, t0, t1[, line]} (or {words: [...]}) -> the real table; the page re-times
//
// Sound's words are ALIGNED to the locked narration (script/Brain_Dose_Short_06_Voiceover.txt) token by token (an edit
// distance alignment), so the page's line ids (S6_1 .. S6_11, one per paragraph) hold whatever ids or tokenisation Sound
// uses ("ninety-seven" as one word or two, "1997" as digits). A script word Sound has no match for takes its time from its
// neighbours. Then: node tools/render_s06.js cues (design/cues.json) and a re-render. The page never hard-codes a
// narrated second.
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'src', 's06_timing.js');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }

// The locked voice-over, one id per paragraph. spans: one [t0, t1] per sentence, inside the PDF row (provisional).
const LINES = [
  { id: 'S6_1', row: '00:00.0-00:02.5', sentences: ['This made Sam want to paint.'], spans: [[0.25, 1.85]] },
  { id: 'S6_2', row: '00:02.5-00:05.5', sentences: ['Then he saw the artist was nineteen.'], spans: [[2.55, 4.75]] },
  { id: 'S6_3', row: '00:05.5-00:08.0', sentences: ['Now he’s doing maths.'], spans: [[5.60, 6.90]] },
  { id: 'S6_4', row: '00:08.0-00:10.5', sentences: ['That’s upward social comparison.'], spans: [[8.10, 9.95]] },
  { id: 'S6_5', row: '00:10.5-00:17.5', sentences: ['In nineteen ninety-seven, Penelope Lockwood and Ziva Kunda wrote a mock news story about an award-winning student.'], spans: [[10.65, 17.05]] },
  { id: 'S6_6', row: '00:17.5-00:23.5', sentences: ['Among first-years who read it, eighty-two percent expressed inspiration.', 'Among fourth-years?'], spans: [[17.60, 21.05], [21.40, 22.35]] },
  { id: 'S6_7', row: '00:17.5-00:23.5', sentences: ['Six percent.'], spans: [[22.75, 23.40]] },
  { id: 'S6_8', row: '00:23.5-00:28.5', sentences: ['One clue?', 'First-years still had time to match that record before graduation.'], spans: [[23.65, 24.35], [24.75, 28.20]] },
  { id: 'S6_9', row: '00:28.5-00:34.0', sentences: ['“I could do that” becomes “I should’ve done that by now.”'], spans: [[28.65, 33.20]] },
  { id: 'S6_10', row: '00:34.0-00:37.0', sentences: ['And the nineteen-year-old?'], spans: [[34.20, 35.85]] },
  { id: 'S6_11', row: '00:37.0-00:41.0', sentences: ['When did someone else’s birthday become your deadline?'], spans: [[37.10, 40.90]] },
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
  return { source: 'provisional: the PDF timecodes (Short 06 production script), words spread inside each row; re-time with --words', provisional: true, duration: 44.0, words };
}

// expand a spoken token into comparable pieces: "1997" -> nineteen ninety seven, hyphens split
const NUM = { '1997': ['nineteen', 'ninetyseven'], '82': ['eightytwo'], '6': ['six'], '19': ['nineteen'], '82%': ['eightytwo', 'percent'], '6%': ['six', 'percent'] };
function pieces(w) {
  const raw = String(w).replace(/[“”"]/g, '');
  if (NUM[raw.replace(/[^0-9%]/g, '')] && /\d/.test(raw)) return NUM[raw.replace(/[^0-9%]/g, '')];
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
const body = `// Short 06 word table (written by tools/retime.js; do not edit by hand). ${V.source}\n` +
  `window.S06_VO = ${JSON.stringify({ source: V.source, provisional: V.provisional, duration: V.duration, words: V.words })};\n`;
fs.writeFileSync(OUT, body);
console.log(`${path.relative(DIR, OUT)}: ${n} words, ${V.provisional ? 'provisional' : 'from ' + V.source}; last word ends ${V.words[n - 1].t1} s`);

// design/captions.json: resolve each segment's word anchors ('from'/'to': LINE.word[#nth][.end][+/-s]) into t0/t1
const CAP = path.join(DIR, 'design', 'captions.json');
if (fs.existsSync(CAP)) {
  const cfg = JSON.parse(fs.readFileSync(CAP, 'utf8'));
  const anchor = spec => {
    const m = spec.match(/^(S6_\d+)\.([^.#+\s]+?)(?:#(\d+))?(\.end)?([+-]\d*\.?\d+)?$/);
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
