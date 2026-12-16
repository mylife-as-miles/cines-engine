#!/usr/bin/env node
// Short 05's word table: writes src/s05_timing.js (window.S05_VO) that the page hangs every beat on.
//
//   node tools/retime.js                    the provisional grid: the PDF's rows (00:00.0-00:02.5 ...), each line's words
//                                           spread over a span inside its row
//   node tools/retime.js --words FILE       Sound's words.json for Short 05 ([{w, t0, t1, line}], line ids S5_1 .. S5_12,
//                                           default ../audio/vo/words.json) -> the real table; the page re-times itself
//
// Then: node tools/render_s05.js cues (design/cues.json) and a re-render. The page never hard-codes a narrated second.
// The length: the last word's end + TAIL (3.0 s, the script's silent guard beat), on the 24 fps grid.
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'src', 's05_timing.js');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }
const TAIL = 3.0;

// The locked clean voice-over (script/Brain_Dose_Short_05_Voiceover.txt), one id per paragraph (proposed to Sound in
// design/REQUESTS.md). spans: one [t0, t1] per sentence, inside the PDF row (provisional).
const LINES = [
  { id: 'S5_1', row: '00:00.0-00:02.5', text: 'Rate this painting out of ten.', spans: [[0.25, 2.25]] },
  { id: 'S5_2', row: '00:02.5-00:04.5', text: 'Still the same number?', spans: [[2.80, 4.15]] },
  { id: 'S5_3', row: '00:04.5-00:08.5', text: 'Sam thought that crooked line took hours to perfect.', spans: [[4.80, 8.05]] },
  { id: 'S5_4', row: '00:08.5-00:11.5', text: 'Two letters later, it’s a glitch.', spans: [[8.80, 10.90]] },
  { id: 'S5_5', row: '00:11.5-00:16.5', text: 'In twenty twenty-three, Lucas Bellaiche and his team showed people thirty paintings.', spans: [[11.80, 16.15]] },
  { id: 'S5_6', row: '00:16.5-00:22.5', text: 'They picked the labels at random. You see “human.” I see “AI.” Same painting.', spans: [[16.80, 18.75], [19.15, 19.95], [20.35, 21.05], [21.45, 22.25]] },
  { id: 'S5_7', row: '00:22.5-00:27.5', text: 'On average, paintings labelled “human” scored higher for beauty, depth, and value.', spans: [[22.80, 27.10]] },
  { id: 'S5_8', row: '00:27.5-00:31.5', text: 'How many did AI actually make?', spans: [[27.80, 29.55]] },
  { id: 'S5_9', row: '00:27.5-00:31.5', text: 'All thirty.', spans: [[30.10, 30.95]] },
  { id: 'S5_10', row: '00:31.5-00:34.5', text: 'The researchers called it anti-AI bias.', spans: [[31.80, 34.05]] },
  { id: 'S5_11', row: '00:34.5-00:39.0', text: 'The painting hasn’t changed.', spans: [[34.80, 36.30]] },
  { id: 'S5_12', row: '00:34.5-00:39.0', text: 'So what exactly were you admiring?', spans: [[36.75, 38.95]] },
];
// a word's spoken weight: syllable-ish, so "researchers" takes longer than "it"
function weight(w) {
  const s = w.toLowerCase().replace(/[^a-z ]/g, '');
  const syl = (s.match(/[aeiouy]+/g) || []).length || 1;
  return 0.55 + syl * 0.45 + (/[,.?:]["”’]?$/.test(w) ? 0.35 : 0);
}
function provisional() {
  const words = [];
  for (const L of LINES) {
    const sentences = L.text.match(/[^.?]+[.?]["”’]?/g).map(s => s.trim());
    if (sentences.length !== L.spans.length) throw new Error(L.id + ': ' + sentences.length + ' sentences, ' + L.spans.length + ' spans');
    sentences.forEach((s, i) => {
      const ws = s.split(/\s+/), wt = ws.map(weight), tot = wt.reduce((a, b) => a + b, 0), [a, b] = L.spans[i];
      let t = a;
      ws.forEach((w, j) => { const d = (b - a) * wt[j] / tot; words.push({ w, t0: +t.toFixed(3), t1: +(t + d * 0.92).toFixed(3), line: L.id }); t += d; });
    });
  }
  return { source: 'provisional: the PDF timecodes (Shorts 05 & 06 production scripts, page 1), words spread inside each row; re-time with --words', provisional: true, words };
}
function fromSound(file) {
  const ws = JSON.parse(fs.readFileSync(file, 'utf8'));
  const list = Array.isArray(ws) ? ws : ws.words;
  const words = list.filter(w => /^S5_/.test(w.line)).map(w => ({ w: w.w, t0: w.t0, t1: w.t1, line: w.line }));
  for (const L of LINES) if (!words.some(w => w.line === L.id)) throw new Error('words.json has no line ' + L.id);
  return { source: path.relative(DIR, file), provisional: false, words };
}
const V = opt.words ? fromSound(opt.words === true ? path.join(DIR, 'audio', 'vo', 'words.json') : path.resolve(opt.words)) : provisional();
const n = V.words.length, last = V.words[n - 1].t1;
V.lastWord = last; V.tail = TAIL;
V.duration = Math.round((last + TAIL) * 24) / 24;
const body = `// Short 05 word table (written by tools/retime.js; do not edit by hand). ${V.source}\n` +
  `window.S05_VO = ${JSON.stringify({ source: V.source, provisional: V.provisional, lastWord: V.lastWord, tail: V.tail, duration: V.duration, words: V.words })};\n`;
fs.writeFileSync(OUT, body);
console.log(`${path.relative(DIR, OUT)}: ${n} words, ${V.provisional ? 'provisional' : 'from ' + V.source}; last word ends ${last} s; length ${V.duration} s = ${Math.round(V.duration * 24)} frames`);

// design/captions.json: resolve each segment's word anchors ('from'/'to': LINE.word[#nth][.end][+/-s]) into t0/t1
const CAP = path.join(DIR, 'design', 'captions.json');
if (fs.existsSync(CAP)) {
  const cfg = JSON.parse(fs.readFileSync(CAP, 'utf8'));
  const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
  const anchor = spec => {
    const m = spec.match(/^(S5_\d+)\.([^.#+\s]+?)(?:#(\d+))?(\.end)?([+-]\d*\.?\d+)?$/);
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
