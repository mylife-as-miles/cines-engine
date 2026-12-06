/* S02_TIMING: the narration timing for Short 02 (Look B). Same shape as Ep01's vo_timing.js:
 *   {source, lines: [{id, row, t0, t1, prov, text}], words: [{w, line, t0, t1}]}
 * PROVISIONAL: there is no recorded narration yet. Each line (Sound's audio/vo/script.json ids S2_1..S2_8, the text
 * verbatim) is laid into its PDF row (00:00-00:05 ...) from 0.10 s after the row starts, at ~152 WPM (2.53 words a
 * second; word length weighted by letters), with 0.30 s after a full stop, colon or question mark and 0.12 s after a
 * comma; a line that would overrun its row (less a 0.15 s tail) is compressed to fit. Re-time: replace this file with
 * one built from Sound's words.json (same shape, prov false); the page takes every beat from S02.say(line, phrase).
 */
(function (root) {
  'use strict';
  const LINES = [
    ['S2_1', 0, 5, "There's someone you've been exploiting your entire life. And unfortunately, it's you."],
    ['S2_2', 5, 13, "You'll work out next week. Read that book next month. Take that trip when things finally settle down."],
    ['S2_3', 13, 22, 'Across seven experiments, researchers Zauberman and Lynch found that we tend to expect more spare time in the future than we have today.'],
    ['S2_4', 22, 27, "This is explained by something called resource slack. But here's the problem."],
    ['S2_5', 27, 33, 'Before postponing something, ask yourself one question: what will actually be different then?'],
    ['S2_6', 33, 43, 'If nothing is changing, make room for it now. Move another commitment, start smaller, or give it a realistic place in your calendar.'],
    ['S2_7', 43, 49, "Because tomorrow isn't inhabited by a more organized, less exhausted version of you."],
    ['S2_8', 49, 54, "It's just you. With another day's worth of problems."],
  ];
  const WPS = 152 / 60, LEAD = 0.10, TAIL = 0.15, STOP = 0.30, COMMA = 0.12;
  const r3 = x => Math.round(x * 1000) / 1000;
  const lines = [], words = [];
  for (const [id, a, b, text] of LINES) {
    const ws = text.split(/\s+/);
    const wt = ws.map(w => 0.55 + 0.45 * Math.min(2, w.replace(/[^A-Za-z]/g, '').length / 5));   // relative length
    const sum = wt.reduce((s, x) => s + x, 0), base = ws.length / WPS;
    const gaps = ws.map((w, i) => i === ws.length - 1 ? 0 : /[.:?!]$/.test(w) ? STOP : /[,—]$/.test(w) ? COMMA : 0);
    const natural = base + gaps.reduce((s, x) => s + x, 0), room = b - a - LEAD - TAIL, k = Math.min(1, room / natural);
    let t = a + LEAD;
    const t0 = t;
    ws.forEach((w, i) => { const d = base * wt[i] / sum * k; words.push({ w: w.replace(/[^A-Za-z0-9'’-]/g, ''), line: id, t0: r3(t), t1: r3(t + d) }); t += d + gaps[i] * k; });
    lines.push({ id, row: `${a}-${b}`, t0: r3(t0), t1: r3(t), prov: true, text });
  }
  root.S02_TIMING = {
    source: 'provisional: the PDF rows at ~152 WPM (src/s02_timing.js); to be rebuilt from Sound\'s words.json',
    prov: true, lines, words,
  };
})(typeof window !== 'undefined' ? window : globalThis);
