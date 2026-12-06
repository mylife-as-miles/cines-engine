#!/usr/bin/env node
// Look's sync tool for Ep01 (the act pages in src/).
//   node src/sync.js vo            audio/vo/words.json + lines.json -> src/vo_timing.js (window.VO; the pages read it)
//   node src/sync.js acts          src/ep01_common.js rules + the narration -> design/acts.json (the concat's cut points)
//   node src/sync.js cues          the pilot: loads EP01.html (mode pilot), window.CUES -> design/cues.json (Sound's pilot sheet)
//   node src/sync.js cues act2     one act page -> design/cues_act2.json
//   node src/sync.js cues episode  every act page that exists -> design/cues_act<n>.json + design/cues_ep01.json (merged)
//   node src/sync.js               vo, acts, then the pilot cues
// Run from anywhere: paths resolve from this file. Deterministic; no network. One Chromium page at a time.
//
// Narration not recorded yet: every section (script paragraph P<n>, n = 3..18) that lines.json does not have yet gets
// PROVISIONAL words from the locked voice-over text, laid out at the pilot's speaking rate, paragraphs 1.2 s apart plus the script's holds (lines S<n>.<k>, prov: true). Pages hang beats on EP.say(section, phrase), so they conform automatically
// when Sound's real words.json lands: re-run `node src/sync.js` (vo, acts, pilot cues), then each act's cues.
const fs = require('fs'), path = require('path');
const EP_DIR = path.resolve(__dirname, '..'), VO_DIR = path.join(EP_DIR, 'audio', 'vo'), DESIGN = path.join(EP_DIR, 'design');
const VO_TXT = path.join(EP_DIR, 'script', 'Brain_Dose_Episode_01_Draft_02_Locked_Voiceover.txt');
const [what = 'all', arg] = process.argv.slice(2);
const r3 = t => Math.round(t * 1000) / 1000;

// the script's target timecodes per section (s, for reference: the provisional layout is compact, paragraphs PARA_GAP apart,
// as Sound paces the pilot) and the holds the script builds into the narration as silence
const PARA_GAP = 1.2;
const TARGET = { 3: [45, 70], 4: [70, 90], 5: [90, 118], 6: [118, 142], 7: [142, 156], 8: [156, 186], 9: [186, 216], 10: [216, 246],
  11: [246, 276], 12: [276, 306], 13: [306, 342], 14: [342, 364], 15: [364, 379], 16: [379, 407], 17: [407, 425], 18: [425, 447] };
const HOLD_AFTER = [   // [section, sentence start (normalised prefix), seconds of silence after that sentence]
  [3, 'would you open it', 1.5], [4, 'are you more inclined', 1.5],
  [7, 'nothing about sams shoes', 1.5], [7, 'not the material', 1.5], [7, 'not the stitching', 1.5],
  [7, 'not even the price', 2.4],   // + PARA_GAP = 3.6 s: the usher, the invitation and the NOT TODAY stamp (Look's ask to Sound)
  [9, 'which group do you think', 1.75], [14, 'hes doing remarkably well', 1.5],
];
const norm = s => String(s).toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9 ]/g, '').replace(/\s+/g, ' ').trim();

function provisional(n, text, from) {   // -> {lines, words, end}
  const sentences = text.match(/[^.?!]+[.?!]+["”]?|[^.?!]+$/g).map(s => s.trim()).filter(Boolean);
  let t = from; const lines = [], words = [];
  sentences.forEach((s, k) => {
    const id = 'S' + n + '.' + (k + 1), t0 = t;
    for (const w of s.split(/\s+/)) {
      const letters = w.replace(/[^A-Za-z0-9]/g, '').length, d = 0.08 + 0.055 * Math.max(1, letters);
      words.push({ w, t0: r3(t), t1: r3(t + d), line: id }); t += d;
      if (/[,;:—–-]$/.test(w)) t += 0.25;
    }
    const t1 = t; lines.push({ id, para: 'P' + n, t0: r3(t0), t1: r3(t1), beat: null, prov: true });
    const h = HOLD_AFTER.find(([sn, pre]) => sn === n && norm(s).startsWith(pre));
    t += h ? h[2] : (/\?$/.test(s) ? 0.8 : 0.6);
  });
  return { lines, words, end: t };
}

function buildVO() {
  const words = JSON.parse(fs.readFileSync(path.join(VO_DIR, 'words.json'), 'utf8'));
  const L = JSON.parse(fs.readFileSync(path.join(VO_DIR, 'lines.json'), 'utf8'));
  const out = {
    source: 'audio/vo/words.json + lines.json (' + L.file + ', ' + L.duration + ' s)', duration: L.duration,
    words: words.map(w => ({ w: w.w, t0: w.t0, t1: w.t1, line: w.line })),
    lines: L.lines.map(l => ({ id: l.id, para: l.para, t0: l.speech_t0, t1: l.speech_t1, beat: l.beat ? [l.beat.question_t1, l.beat.answer_t0] : null })),
    provisional: [],
  };
  const paras = fs.readFileSync(VO_TXT, 'utf8').split(/\n\s*\n/).map(p => p.replace(/\s+/g, ' ').trim()).filter(Boolean);
  const have = new Set(out.lines.map(l => l.para));
  let end = Math.max(...out.lines.map(l => l.t1));
  for (let n = 3; n <= 18; n++) {
    if (have.has('P' + n)) { end = Math.max(end, ...out.lines.filter(l => l.para === 'P' + n).map(l => l.t1)); continue; }
    const p = provisional(n, paras[n - 1], Math.max(end + PARA_GAP, L.duration + 0.35));   // compact, as Sound paces it; never inside the recorded audio
    out.lines.push(...p.lines); out.words.push(...p.words); out.provisional.push(n); end = p.end;
  }
  if (out.provisional.length) out.provisional_note = 'sections ' + out.provisional.join(',') + ' are PROVISIONAL: the locked script text laid out at the pilot rate from the target timecodes, not Sound\'s narration';
  return out;
}

function vo() {
  const out = buildVO();
  const js = '// generated by src/sync.js from audio/vo/words.json + lines.json (+ provisional sections): do not edit by hand\nwindow.VO = ' + JSON.stringify(out) + ';\n';
  fs.writeFileSync(path.join(__dirname, 'vo_timing.js'), js);
  console.log('vo_timing.js:', out.words.length, 'words,', out.lines.length, 'lines', out.provisional.length ? '(provisional sections ' + out.provisional.join(',') + ')' : '(all narration recorded)');
}

function acts() {
  const EP = require('./ep01_common.js'), V = buildVO(), A = EP.acts(V);
  const last = A[A.length - 1];
  const doc = {
    episode: 'ep01', fps: 24, frames: last.f1, duration: r3(last.f1 / 24),
    vo: V.source, provisional_sections: A.provisional,
    rule: 'frames [f0, f1) on the episode clock (t = 0 = first frame = 0.000 s of vo.wav). Act 1 ends on the lid snap cut (EP01.html T.black, frame 1144) and cuts straight into §3. A boundary between sections a and b sits mid-way through the silence between them on an even frame; the last act ends after §18 plus its silent lacing (gap) plus the 12 s of §19. Rules live in src/ep01_common.js (EP.ACTS); regenerate with node src/sync.js acts.',
    acts: A.map(a => ({ act: a.act, sections: a.sections, owner: a.owner, page: a.page, mode: a.mode, f0: a.f0, f1: a.f1, t0: a.t0, t1: a.t1, frames: a.frames, part: 'out/parts/ep01_act' + a.act + '.mkv' })),
  };
  fs.mkdirSync(DESIGN, { recursive: true });
  fs.writeFileSync(path.join(DESIGN, 'acts.json'), JSON.stringify(doc, null, 2) + '\n');
  console.log('acts.json:', doc.acts.map(a => 'act ' + a.act + ' [' + a.f0 + ', ' + a.f1 + ')').join('  '), '| ' + doc.frames + ' frames, ' + doc.duration + ' s', A.provisional.length ? '(PROVISIONAL)' : '');
  return doc;
}

async function pageCues(page) {
  const { chromium } = require('playwright');
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(EP_DIR, page));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 90000 });
  const C = await p.evaluate(() => ({ cues: window.CUES, T: window.T ? { black: window.T.black } : null }));
  await b.close();
  if (errs.length) { console.error(errs.join('\n')); process.exit(1); }
  return C;
}
function writeSheet(file, C) {   // one cue per line keeps the file diffable
  const rows = k => '[\n' + (C[k] || []).map(c => '    ' + JSON.stringify(c)).join(',\n') + '\n  ]';
  const head = Object.assign({}, C); delete head.cues; delete head.ones; delete head.cuts;
  let s = JSON.stringify(head, null, 2).replace(/\n}$/, '');
  s += ',\n  "cuts": ' + rows('cuts') + ',\n  "ones": ' + rows('ones') + ',\n  "cues": ' + rows('cues') + '\n}\n';
  JSON.parse(s);
  fs.mkdirSync(DESIGN, { recursive: true }); fs.writeFileSync(path.join(DESIGN, file), s);
  console.log(file + ':', C.cues.length, 'cues,', C.cuts.length, 'cuts,', C.ones.length, 'ones windows,', C.frames, 'frames');
}
async function cues(which) {
  if (!which) { const C = await pageCues('src/EP01.html'); writeSheet('cues.json', C.cues); return; }
  const doc = JSON.parse(fs.readFileSync(path.join(DESIGN, 'acts.json'), 'utf8'));
  const list = which === 'episode' ? doc.acts : doc.acts.filter(a => 'act' + a.act === which);
  if (!list.length) throw new Error('sync: no act ' + which);
  const sheets = [];
  for (const a of list) {
    if (!fs.existsSync(path.join(EP_DIR, a.page))) { console.log('act ' + a.act + ': ' + a.page + ' not written yet, skipped'); continue; }
    const got = await pageCues(a.page);
    let C = got.cues;
    if (a.act === 1) {   // the pilot page: keep its ids; in the episode it ends on the lid snap's cut (no black)
      if (!got.T || Math.round(got.T.black * 24) !== a.f1) throw new Error('sync: act 1 should end at frame ' + a.f1 + ' (EP01 T.black = ' + (got.T && got.T.black) + ')');
      const inS = f => f >= a.f0 && f < a.f1;
      C = Object.assign({}, C, { act: 1, sections: a.sections, page: a.page, mode: a.mode, f0: a.f0, f1: a.f1, t0: a.t0, t1: a.t1, frames: a.frames, duration: undefined,
        section: 'Act 1 (§1-2): the pilot to the lid snap; in the episode the snap cuts straight into §3 (no black)',
        cuts: C.cuts.filter(c => inS(c.frame)), ones: C.ones.filter(w => w.f0 < a.f1).map(w => Object.assign({}, w, { f1: Math.min(w.f1, a.f1), t1: r3(Math.min(w.f1, a.f1) / 24) })),
        cues: C.cues.filter(c => inS(c.frame)) });
    }
    writeSheet('cues_act' + a.act + '.json', C); sheets.push(C);
  }
  if (which === 'episode' && sheets.length) {
    const M = { episode: 'ep01', fps: 24, frames: doc.frames, duration: doc.duration, vo: doc.vo, provisional_sections: doc.provisional_sections,
      acts: sheets.map(s => ({ act: s.act, page: s.page, f0: s.f0, f1: s.f1 })),
      note: 'all acts on the episode clock; act 1 keeps its pilot cue ids, later acts prefix theirs a<n>.',
      cuts: [].concat(...sheets.map(s => s.cuts.map(c => Object.assign({ act: s.act }, c)))),
      ones: [].concat(...sheets.map(s => s.ones.map(w => Object.assign({ act: s.act }, w)))),
      cues: [].concat(...sheets.map(s => s.cues.map(c => Object.assign({ act: s.act }, c)))) };
    writeSheet('cues_ep01.json', M);
  }
}

(async () => {
  if (what === 'vo' || what === 'all') vo();
  if (what === 'acts' || what === 'all') acts();
  if (what === 'cues' || what === 'all') await cues(what === 'cues' ? arg : undefined);
})().catch(e => { console.error(e.message); process.exit(1); });
