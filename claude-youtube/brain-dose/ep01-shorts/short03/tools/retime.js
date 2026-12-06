#!/usr/bin/env node
// Short 03's word table: writes src/s03_timing.js (window.S03_VO) that the page hangs every beat on.
//
//   node tools/retime.js                    the provisional grid: the PDF's rows (00:00-00:08 ...), each line's words
//                                           spread over a span inside its row at about 2.7 words a second
//   node tools/retime.js --words FILE       Sound's words.json for Short 03 ([{w, t0, t1, line}], line ids S3_1 .. S3_9,
//                                           default ../audio/vo/words.json) -> the real table; the page re-times itself
//
// Then: node tools/render_s03.js cues (design/cues.json) and a re-render. The page never hard-codes a narrated second.
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'src', 's03_timing.js');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }

// The locked clean voice-over (script/Brain_Dose_Short_03_Gaze_Aversion_Locked.txt, page 2), by Sound's line ids.
const LINES = [
  { id: 'S3_1', row: '00:00-00:08', text: "Stare straight into these eyes. Don't look away.", spans: [[0.40, 1.95], [2.25, 3.05]] },
  { id: 'S3_2', row: '00:00-00:08', text: 'What is seventeen times nineteen?', spans: [[3.40, 5.45]] },
  { id: 'S3_3', row: '00:08-00:14', text: 'Did your eyes just try to escape?', spans: [[7.55, 9.20]] },
  { id: 'S3_4', row: '00:08-00:14', text: 'Eye contact can make thinking harder.', spans: [[9.75, 12.05]] },
  { id: 'S3_5', row: '00:14-00:24', text: 'Across five experiments, people looked away more often as questions got harder. In some of those tests, looking away even improved their performance.', spans: [[14.20, 18.95], [19.45, 23.40]] },
  { id: 'S3_6', row: '00:24-00:33', text: 'In a 2016 study, direct gaze slowed people down, but only when finding and choosing the right word were both difficult.', spans: [[24.20, 32.30]] },
  { id: 'S3_7', row: '00:33-00:38', text: 'That looking away is called gaze aversion. It can help reduce distractions.', spans: [[33.10, 35.55], [36.00, 37.70]] },
  { id: 'S3_8', row: '00:38-00:45', text: "So the next time someone looks away while answering you, don't assume they're nervous, lying, or bored.", spans: [[38.30, 44.55]] },
  { id: 'S3_9', row: '00:45-00:48', text: "Sometimes, they're just thinking.", spans: [[45.10, 46.75]] },
];
// a word's spoken weight: syllable-ish, so "seventeen" takes longer than "is"
const SPOKEN = { '2016': 'twenty sixteen' };
function weight(w) {
  const s = (SPOKEN[w.replace(/[^0-9a-z]/gi, '')] || w).toLowerCase().replace(/[^a-z ]/g, '');
  const syl = (s.match(/[aeiouy]+/g) || []).length || 1;
  return 0.55 + syl * 0.45 + (/[,.?]$/.test(w) ? 0.35 : 0);
}
function provisional() {
  const words = [];
  for (const L of LINES) {
    const sentences = L.text.match(/[^.?]+[.?]/g).map(s => s.trim());
    if (sentences.length !== L.spans.length) throw new Error(L.id + ': sentences and spans differ');
    sentences.forEach((s, i) => {
      const ws = s.split(/\s+/), wt = ws.map(weight), tot = wt.reduce((a, b) => a + b, 0), [a, b] = L.spans[i];
      let t = a;
      ws.forEach((w, j) => { const d = (b - a) * wt[j] / tot; words.push({ w, t0: +t.toFixed(3), t1: +(t + d * 0.92).toFixed(3), line: L.id }); t += d; });
    });
  }
  return { source: 'provisional: the PDF timecodes (locked revision, 06 Dec 2026), words spread inside each row; re-time with --words', provisional: true, duration: 48.0, words };
}
function fromSound(file) {
  const ws = JSON.parse(fs.readFileSync(file, 'utf8'));
  const list = Array.isArray(ws) ? ws : ws.words;
  const words = list.filter(w => /^S3_/.test(w.line)).map(w => ({ w: w.w, t0: w.t0, t1: w.t1, line: w.line }));
  for (const L of LINES) if (!words.some(w => w.line === L.id)) throw new Error('words.json has no line ' + L.id);
  let duration = null;
  const lf = path.join(path.dirname(file), 'lines.json');
  if (fs.existsSync(lf)) { try { duration = JSON.parse(fs.readFileSync(lf, 'utf8')).duration || null; } catch (e) { /* none */ } }
  return { source: path.relative(DIR, file), provisional: false, duration, words };
}
const V = opt.words ? fromSound(opt.words === true ? path.join(DIR, 'audio', 'vo', 'words.json') : path.resolve(opt.words)) : provisional();
const body = `// Short 03 word table (written by tools/retime.js; do not edit by hand). ${V.source}\n` +
  `window.S03_VO = ${JSON.stringify({ source: V.source, provisional: V.provisional, duration: V.duration, words: V.words })};\n`;
fs.writeFileSync(OUT, body);
console.log(`${path.relative(DIR, OUT)}: ${V.words.length} words, ${V.provisional ? 'provisional' : 'from ' + V.source}; last word ends ${V.words[V.words.length - 1].t1} s`);
