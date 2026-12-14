#!/usr/bin/env node
// Short 04's word table: writes src/s04_timing.js (window.S04_VO) that the page hangs every beat on.
//
//   node tools/retime.js                    the provisional grid: the PDF's rows (00:00-00:07 ...), each line's words
//                                           spread over a span inside its row at about 2.6 words a second
//   node tools/retime.js --words FILE       Sound's words.json for Short 04 ([{w, t0, t1, line}], line ids S4_1 .. S4_14,
//                                           default ../audio/vo/words.json) -> the real table; the page re-times itself
//
// Then: node tools/render_s04.js cues (design/cues.json) and a re-render. The page never hard-codes a narrated second.
const fs = require('fs'), path = require('path');
const DIR = path.resolve(__dirname, '..'), OUT = path.join(DIR, 'src', 's04_timing.js');
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }

// The locked clean voice-over (script/Brain_Dose_Short_04_Expanded_Research_Voiceover.txt), one id per paragraph
// (proposed to Sound in design/REQUESTS.md). spans: one [t0, t1] per sentence, inside the PDF row (provisional).
const LINES = [
  { id: 'S4_1', row: '00:00-00:07', text: 'Someone walks in angry.', spans: [[0.35, 1.75]] },
  { id: 'S4_2', row: '00:00-00:07', text: "They don't say a word.", spans: [[2.35, 3.75]] },
  { id: 'S4_3', row: '00:00-00:07', text: 'So why are you angry too?', spans: [[4.40, 6.15]] },
  { id: 'S4_4', row: '00:07-00:18', text: 'In one experiment, people watched faces turn angry or happy. Those who saw angry faces felt angrier, even during a demanding memory task.', spans: [[7.30, 11.00], [11.55, 16.60]] },
  { id: 'S4_5', row: '00:18-00:25', text: "That's emotional contagion.", spans: [[18.30, 19.90]] },
  { id: 'S4_6', row: '00:18-00:25', text: "But why can the anger stay long after the person's gone?", spans: [[20.50, 24.30]] },
  { id: 'S4_7', row: '00:25-00:33', text: 'Sometimes, you keep replaying what happened. That\'s anger rumination. Each replay can give the feeling a second life.', spans: [[25.30, 27.60], [28.05, 29.55], [30.00, 32.75]] },
  { id: 'S4_8', row: '00:33-00:45', text: 'In 2008, researchers Rebecca Ray, Frank Wilhelm and James Gross conducted two studies in which participants recalled an experience that had recently made them angry.', spans: [[33.30, 44.40]] },
  { id: 'S4_9', row: '00:45-00:54', text: 'Some were instructed to dwell on the experience, while others were asked to reinterpret it from a different perspective.', spans: [[45.30, 53.20]] },
  { id: 'S4_10', row: '00:54-01:08', text: 'The researchers found that those who dwelled on the experience felt angrier, continued thinking about it more persistently, and showed greater physiological signs of stress than those who reinterpreted it.', spans: [[54.30, 67.00]] },
  { id: 'S4_11', row: '01:08-01:16', text: "That's cognitive reappraisal.", spans: [[68.30, 70.00]] },
  { id: 'S4_12', row: '01:08-01:16', text: 'Try asking: what would this look like to someone outside the argument?', spans: [[70.60, 74.90]] },
  { id: 'S4_13', row: '01:16-01:23', text: 'You can still disagree.', spans: [[76.30, 77.70]] },
  { id: 'S4_14', row: '01:16-01:23', text: "You just don't have to inherit their mood.", spans: [[78.30, 80.95]] },
];
// a word's spoken weight: syllable-ish, so "physiological" takes longer than "of"
const SPOKEN = { '2008': 'two thousand eight' };
function weight(w) {
  const s = (SPOKEN[w.replace(/[^0-9a-z]/gi, '')] || w).toLowerCase().replace(/[^a-z ]/g, '');
  const syl = (s.match(/[aeiouy]+/g) || []).length || 1;
  return 0.55 + syl * 0.45 + (/[,.?:]$/.test(w) ? 0.35 : 0);
}
function provisional() {
  const words = [];
  for (const L of LINES) {
    const sentences = L.text.match(/[^.?]+[.?]/g).map(s => s.trim());
    if (sentences.length !== L.spans.length) throw new Error(L.id + ': ' + sentences.length + ' sentences, ' + L.spans.length + ' spans');
    sentences.forEach((s, i) => {
      const ws = s.split(/\s+/), wt = ws.map(weight), tot = wt.reduce((a, b) => a + b, 0), [a, b] = L.spans[i];
      let t = a;
      ws.forEach((w, j) => { const d = (b - a) * wt[j] / tot; words.push({ w, t0: +t.toFixed(3), t1: +(t + d * 0.92).toFixed(3), line: L.id }); t += d; });
    });
  }
  return { source: 'provisional: the PDF timecodes (expanded research revision, 14 Dec 2026), words spread inside each row; re-time with --words', provisional: true, duration: 83.0, words };
}
function fromSound(file) {
  const ws = JSON.parse(fs.readFileSync(file, 'utf8'));
  const list = Array.isArray(ws) ? ws : ws.words;
  const words = list.filter(w => /^S4_/.test(w.line)).map(w => ({ w: w.w, t0: w.t0, t1: w.t1, line: w.line }));
  for (const L of LINES) if (!words.some(w => w.line === L.id)) throw new Error('words.json has no line ' + L.id);
  let duration = null;
  const lf = path.join(path.dirname(file), 'lines.json');
  if (fs.existsSync(lf)) { try { duration = JSON.parse(fs.readFileSync(lf, 'utf8')).duration || null; } catch (e) { /* none */ } }
  return { source: path.relative(DIR, file), provisional: false, duration, words };
}
const V = opt.words ? fromSound(opt.words === true ? path.join(DIR, 'audio', 'vo', 'words.json') : path.resolve(opt.words)) : provisional();
const n = V.words.length;
const body = `// Short 04 word table (written by tools/retime.js; do not edit by hand). ${V.source}\n` +
  `window.S04_VO = ${JSON.stringify({ source: V.source, provisional: V.provisional, duration: V.duration, words: V.words })};\n`;
fs.writeFileSync(OUT, body);
console.log(`${path.relative(DIR, OUT)}: ${n} words, ${V.provisional ? 'provisional' : 'from ' + V.source}; last word ends ${V.words[n - 1].t1} s`);

// design/captions.json: resolve each segment's word anchors ('from'/'to': LINE.word[#nth][.end][+/-s]) into t0/t1
const CAP = path.join(DIR, 'design', 'captions.json');
if (fs.existsSync(CAP)) {
  const cfg = JSON.parse(fs.readFileSync(CAP, 'utf8'));
  const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');   // apostrophes either way (That's / That’s)
  const anchor = spec => {
    const m = spec.match(/^(S4_\d+)\.([^.#+\s]+?)(?:#(\d+))?(\.end)?([+-]\d*\.?\d+)?$/);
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
