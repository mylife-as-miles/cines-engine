/*!
 * bd_research.js: BDR, the Brain Dose research-graphics kit (reusable across episodes).
 * Canvas 2D. Every builder draws in a 1920×1080 design space inside the box you give it, so sizes below are
 * 1080p pixels whatever the box. Deterministic: no Math.random, no clock; time comes in as `t` seconds since
 * the graphic started and motion steps at 12 fps (d = floor(t * 12)), so everything is on 2s on a 24 fps clock.
 *
 * LOAD   <script src=".../brain-dose/kit/bd_research.js"></script>      await BDR.fonts();
 *        Registers Lato 2.015 (400, 400 italic, 700, 800 Heavy, 900 Black) and Marcellus from ./fonts/ next to
 *        this file (OFL; licences beside the files). Works without POPW/POPP.
 *
 * TOKENS BDR.T   editorial palette + the Ep01 reserved colours (shoe, lavender*, salmon*) + paper/rule/soft
 *        BDR.TYPE  the on-screen type scale at 1080p: {role: {family, weight, size, track, caps}}
 *        BDR.font(g, role [, size])   sets g.font + letter spacing for a TYPE role
 *
 * TYPE PIECES (x, y in the current transform; all return the box they drew {x, y, w, h})
 *   BDR.wordmark(g, x, y, size, {colour, underline, align})          forest BRAIN DOSE, ochre underline
 *   BDR.label(g, text, x, y, {role:'label'|'caption'|..., colour, align, size})   caps text
 *   BDR.tag(g, text, x, y, {kind:'solid'|'outline', colour, ink, align, size, t})  IMAGINED SCENARIO (outline:
 *        the absence device, "not real") / ACTUAL REDEMPTION (solid: "measured")
 *   BDR.stamp(g, text, x, y, {size, angle (deg), colour, seed, t})     rubber stamp; with t it slams in
 *        over 3 drawings (big, squash, settle); ink wear is seeded
 *   BDR.plaque(g, x, y, {title, line, w, t})                           museum plaque: Marcellus title + Lato italic
 *   BDR.sourceCard(g, x, y, {n, authors, year, journal, detail, t, align})  "[n] Author & Author (Year), Journal"
 *               stack: true (opt-in) puts the journal on its own second line, without the comma
 *   BDR.calendar(g, x, y, w, h, {title, fill, ink, line, blocks:[{day, colour, h}], first (0 = Monday),
 *        days, today, t, weekdays (false = no letters), numbers (false = no dates), shade [{col, colour, alpha}]})
 *        month grid, single-letter weekdays -> {x, y, w, h, cell(day) -> {cx, cy}, cw, chh, rows, top}
 *   BDR.person(g, x, y, h, {fill, line, outline, lw})                   one pictogram person (feet at x, y)
 *
 * EXPERIMENT BUILDERS  BDR.<name>(g, box, opts)   box = {x, y, w, h} (default the 1920×1080 frame)
 *   choice      {left, right, tag, t, cues, bg, scene(g, side, t)}    two choices that sway, IMAGINED SCENARIO
 *   conditions  {left, right, kicker, caption, same, source, t, cues (earlierR: the right half's earlier slot, default
 *               = earlier)} two conditions; one bracket over both
 *               later cards (SAME LATER OCCASION); no numbers
 *   loop        {steps[], term, kicker (false = none), source, t, cues, turns, token(g, x, y, t, {landing, step, more,
 *               scroll}), under(g, t, {scroll, more}) (on the background, under the stair; scrolls with it), more (false = stop at the last
 *               landing), moreEvery (3)}   spiral staircase: one landing per step; after cues.again it keeps climbing
 *   sample      {panel:{n, label}, field:{n, label, groups:[{n, label}]}, source, t, cues}  pictogram samples
 *               cue hop (optional): the panel's people hop in a ripple, left to right (no cue: unchanged)
 *   bars        {title, bars:[{label, k, n}], caveat, source, t, cues}  equal axis 0-100%, percent = k / n
 *   scale       {title, unit, min, max, mid, midLabel, items:[{label, v}], caption, source, t, cues}
 *   (added for Ep01 full production; without them every builder draws exactly as before)
 *   choice      sway(t, phase) -> radians: the cards swing as a pendulum from their string's anchor (a hold)
 *   conditions  cues cross, arrow, arrowR, wave, hop, pulse [..]; popHeads, popEarlier: one visible build per clause
 *   bars        beats {cat: [[i, cue]], value: [[i, cue]], bar: [[i, cue]], title: [cue], source: [cue]} (2-drawing
 *               pops on what is already there) and cues.gap (a dashed level line from bar 1's top to bar 2, a bracket)
 *   sourceCard  pulse: a scale for a beat (1 = none). While it wipes on (t, 2 drawings) the card wipes but its words
 *               appear whole, each once the wipe has passed it: never a partial word (done: unchanged)
 *   BDR.setEdge(margin) the edge guard: any BDR type whose box comes within margin px of the frame edge (through
 *               the current transform) fades out, gone before the edge reaches it: never a partial word. Off by default.
 *               BDR.textLog = [] records every guarded piece in device px (an edge sweep reads it).
 *   Every builder accepts cues: {stepName: seconds} to retime its build to the voice-over; the defaults
 *   (BDR.CUES[name]) already respect the script's holds. BDR.BUILD[name] lists the build order in words and
 *   BDR.checkHolds(name, cues, endT) returns the holds the cues would break ([] = fine).
 *
 * DATA RULES (Ep01, page 6 of the locked script): never invent numbers; percentages are computed from k / n
 *   and rounded; Rifkin & Berger get no data at all; ratings are ratings (never hours or dollars).
 */
(function (root) {
  'use strict';
  const TAU = Math.PI * 2, W = 1920, H = 1080;

  // ------------------------------------------------------------------ tokens
  const T = {
    ink: '#1B1820', forest: '#23432F', plum: '#7B5E8C', ochre: '#D8A84E', cream: '#F3E6C8', white: '#F6EEDC',
    terracotta: '#C4553D', burnt: '#D9783F', moss: '#8A8A45', slate: '#5F7FA0', rose: '#D9957F', blush: '#E8C2B4',
    paper: '#FAF6EC', rule: '#D9D1BF', soft: '#6B6470', grid: '#D6CBB0', glow: '#CDEFFA', glow2: '#86CFEA',
    // Ep01 reserved
    shoe: '#F8CC00', shoeShade: '#E0B000',
    lavender: '#B7A6E3', lavenderPale: '#E4DCF6', lavenderDeep: '#8F7CC2',
    salmon: '#EC9A7F', salmonDeep: '#D27B63',
  };
  const SANS = 'Lato', PLAQUE = 'Marcellus';
  // On-screen type scale, 1080p px. track = letter spacing in em.
  const TYPE = {
    wordmark: { family: SANS, weight: 800, size: 72, track: 0.02, caps: true },
    label:    { family: SANS, weight: 900, size: 44, track: 0.06, caps: true },   // OPEN TONIGHT, PRIOR PASS, TODAY
    tag:      { family: SANS, weight: 900, size: 28, track: 0.12, caps: true },   // IMAGINED SCENARIO, ACTUAL REDEMPTION
    caption:  { family: SANS, weight: 700, size: 30, track: 0.04, caps: true },   // HYPOTHETICAL CHOICES / ...
    kicker:   { family: SANS, weight: 900, size: 24, track: 0.14, caps: true },
    value:    { family: SANS, weight: 900, size: 64, track: 0, caps: false },     // 31%
    cat:      { family: SANS, weight: 900, size: 34, track: 0.06, caps: true },   // 3 WEEKS
    count:    { family: SANS, weight: 700, size: 28, track: 0, caps: false },     // 10 of 32
    tick:     { family: SANS, weight: 700, size: 24, track: 0.02, caps: false },  // 0%, 50%, 100%
    note:     { family: SANS, weight: 400, size: 28, track: 0, caps: false, italic: true }, // the caveat
    source:   { family: SANS, weight: 700, size: 26, track: 0, caps: false },     // [3] Shu & Gneezy (2010),
    sourceJ:  { family: SANS, weight: 400, size: 26, track: 0, caps: false },     // Journal of Marketing Research
    detail:   { family: SANS, weight: 400, size: 22, track: 0.01, caps: false },  // Experiment 4, p. 940, Fig. 5
    stamp:    { family: SANS, weight: 900, size: 56, track: 0.08, caps: true },
    plaque:   { family: PLAQUE, weight: 400, size: 34, track: 0.1, caps: true },
    plaqueL:  { family: SANS, weight: 400, size: 22, track: 0, caps: false, italic: true },
    calHead:  { family: SANS, weight: 900, size: 40, track: 0.06, caps: true },
    calDay:   { family: SANS, weight: 900, size: 24, track: 0.1, caps: true },
    calNum:   { family: SANS, weight: 700, size: 24, track: 0, caps: false },
    landing:  { family: SANS, weight: 900, size: 30, track: 0.05, caps: true },
  };

  // ------------------------------------------------------------------ fonts
  const fontBase = (function () {
    try { const s = document.currentScript && document.currentScript.src; if (s) return new URL('./fonts/', s).href; } catch (e) { /* fall through */ }
    return './fonts/';
  })();
  let fontsP = null;
  function fonts(base) {
    if (fontsP && !base) return fontsP;
    const b = base || fontBase;
    const list = [
      [SANS, 'Lato-Regular.woff2', { weight: '400' }], [SANS, 'Lato-Italic.woff2', { weight: '400', style: 'italic' }],
      [SANS, 'Lato-Bold.woff2', { weight: '700' }], [SANS, 'Lato-Heavy.woff2', { weight: '800' }],
      [SANS, 'Lato-Black.woff2', { weight: '900' }], [PLAQUE, 'Marcellus-Regular.ttf', { weight: '400' }],
    ];
    fontsP = Promise.all(list.map(([fam, file, d]) => { const f = new FontFace(fam, `url("${b}${file}")`, d); document.fonts.add(f); return f.load(); }))
      .then(() => true);
    return fontsP;
  }

  // ------------------------------------------------------------------ helpers
  const D = t => Math.floor((t || 0) * 12 + 1e-6);            // drawing index (12 fps)
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  // progress of a move that starts at cue c (s) and lasts n drawings; stepped, eased out
  function prog(t, c, n) { const k = D(t) - D(c); if (k < 0) return 0; if (k >= n) return 1; const u = (k + 1) / (n + 1); return 1 - (1 - u) * (1 - u); }
  const on = (t, c) => c != null && D(t) >= D(c);
  function rng(seed) {
    let a = (seed | 0) ^ 0x9E3779B9;
    return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function ls(g, px) { if ('letterSpacing' in g) g.letterSpacing = px + 'px'; }
  function font(g, role, size) {
    const r = TYPE[role] || TYPE.label, s = size || r.size;
    g.font = `${r.italic ? 'italic ' : ''}${r.weight} ${s}px "${r.family}", Lato, Inter, Arial, sans-serif`;
    ls(g, +(r.track * s).toFixed(2));
    return s;
  }
  const up = (role, s) => (TYPE[role] && TYPE[role].caps ? String(s).toUpperCase() : String(s));
  function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
  function within(g, box, fn) {
    box = box || { x: 0, y: 0, w: W, h: H };
    g.save(); g.translate(box.x, box.y); g.scale(box.w / W, box.h / H);
    g.beginPath(); g.rect(0, 0, W, H); g.clip();
    try { fn(); } finally { g.restore(); }
  }
  // text width including letter spacing (canvas measureText already includes it in Chromium)
  function tw(g, s) { return g.measureText(s).width; }
  // The edge guard (opt-in: BDR.setEdge(margin)). Never a partial word: a piece of type whose box (in device px,
  // through the current transform) comes within `margin` 1080p px of the frame edge fades out, and it is gone before
  // the edge reaches it. Off (0) by default: every page that does not turn it on draws exactly as before.
  // BDR.textLog = [] records every guarded piece {s, x0, y0, x1, y1 (device px), a (its alpha)} for an edge sweep.
  let EDGE = 0;
  function edgeAlpha(g, x, y, w, h, s) {
    if ((!EDGE && !api.textLog) || !g.getTransform || !g.canvas) return 1;
    const m = g.getTransform(), cw = g.canvas.width, ch = g.canvas.height;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const [px, py] of [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]) {
      const X = m.a * px + m.c * py + m.e, Y = m.b * px + m.d * py + m.f;
      x0 = Math.min(x0, X); y0 = Math.min(y0, Y); x1 = Math.max(x1, X); y1 = Math.max(y1, Y);
    }
    const d = Math.min(x0, y0, cw - x1, ch - y1), a = EDGE ? clamp(d / (EDGE * cw / W), 0, 1) : 1;
    if (api.textLog && cw >= 64) api.textLog.push({ s: String(s || ''), x0, y0, x1, y1, a: a * g.globalAlpha });
    return a;
  }
  function cues(name, o) { return Object.assign({}, CUES[name], (o && o.cues) || {}); }

  // ------------------------------------------------------------------ type pieces
  function wordmark(g, x, y, size, o) {
    o = o || {}; size = size || TYPE.wordmark.size;
    g.save(); font(g, 'wordmark', size); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    const s = 'BRAIN DOSE', w = tw(g, s), x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
    g.fillStyle = o.colour || T.forest; g.fillText(s, x0, y);
    if (o.underline !== false) { g.fillStyle = o.underlineColour || T.ochre; g.fillRect(x0 + size * 0.02, y + size * 0.3, w * 0.58, Math.max(2, size * 0.17)); }
    ls(g, 0); g.restore();
    return { x: x0, y: y - size * 0.74, w, h: size * 1.2 };
  }

  function label(g, text, x, y, o) {
    o = o || {}; const role = o.role || 'label';
    g.save(); const s = font(g, role, o.size); g.textBaseline = 'alphabetic'; g.textAlign = o.align || 'left';
    const str = up(role, text), w = tw(g, str), x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
    const ea = edgeAlpha(g, x0, y - s * 0.75, w, s, str);
    if (ea > 0) { g.globalAlpha *= ea; g.fillStyle = o.colour || T.forest; g.fillText(str, x, y); }
    ls(g, 0); g.restore();
    return { x: x0, y: y - s * 0.75, w, h: s };
  }

  function tag(g, text, x, y, o) {
    o = o || {}; const kind = o.kind || 'solid', col = o.colour || T.forest;
    g.save(); const s = font(g, 'tag', o.size); const str = up('tag', text), w = tw(g, str);
    const padX = s * 0.7, bh = s * 1.75, bw = w + padX * 2 - s * 0.12;
    const x0 = o.align === 'center' ? x - bw / 2 : o.align === 'right' ? x - bw : x, y0 = y - bh / 2;
    const k = o.t == null ? 1 : prog(o.t, 0, 2), sc = o.t == null ? 1 : [0.9, 1.06, 1][Math.min(2, D(o.t))];
    if (k <= 0) { ls(g, 0); g.restore(); return { x: x0, y: y0, w: bw, h: bh }; }
    g.translate(x0 + bw / 2, y); g.scale(sc, sc); g.translate(-(x0 + bw / 2), -y);
    const ea = edgeAlpha(g, x0, y0, bw, bh, str); if (ea <= 0) { ls(g, 0); g.restore(); return { x: x0, y: y0, w: bw, h: bh }; }
    g.globalAlpha *= ea;
    if (kind === 'solid') { g.fillStyle = col; rr(g, x0, y0, bw, bh, bh / 2); g.fill(); g.fillStyle = o.ink || T.white; }
    else { g.strokeStyle = col; g.lineWidth = Math.max(2, s * 0.1); rr(g, x0 + 1.5, y0 + 1.5, bw - 3, bh - 3, bh / 2); g.stroke(); g.fillStyle = o.ink || col; }
    g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(str, x0 + padX, y + s * 0.04);
    ls(g, 0); g.restore();
    return { x: x0, y: y0, w: bw, h: bh };
  }

  // Rubber stamp: double rule round-rect, heavy caps, seeded ink wear. With t it slams in: drawing 0 is 135%
  // and faint, 1 squashes to 92%, 2 settles. Holds after that (no boil: a stamp is dry).
  function stamp(g, text, x, y, o) {
    o = o || {}; const col = o.colour || T.terracotta, ang = (o.angle == null ? -6 : o.angle) * Math.PI / 180;
    g.save(); const s = font(g, 'stamp', o.size); const str = up('stamp', text), w = tw(g, str);
    const bw = w + s * 1.1, bh = s * 1.55;
    let sc = 1, a = 1;
    if (o.t != null) { const d = D(o.t); if (d < 0) { ls(g, 0); g.restore(); return null; } sc = [1.35, 0.92, 1][Math.min(2, d)]; a = d === 0 ? 0.35 : 1; }
    g.translate(x, y); g.rotate(ang); g.scale(sc, sc);
    const ea = edgeAlpha(g, -bw / 2, -bh / 2, bw, bh, str); if (ea <= 0) { ls(g, 0); g.restore(); return { x: x - bw / 2, y: y - bh / 2, w: bw, h: bh }; }
    g.globalAlpha = EDGE ? g.globalAlpha * a * ea : a;   // (guard off: as before, the slam's own alpha)
    // draw ink into an offscreen layer so the wear can knock it back
    const cw = Math.ceil(bw + 20), ch = Math.ceil(bh + 20), off = (typeof OffscreenCanvas !== 'undefined') ? new OffscreenCanvas(cw * 2, ch * 2) : null;
    const paint = (q, k) => {
      q.strokeStyle = col; q.fillStyle = col; q.lineWidth = s * 0.075 * k;
      rr(q, (-bw / 2) * k, (-bh / 2) * k, bw * k, bh * k, s * 0.18 * k); q.stroke();
      q.lineWidth = s * 0.035 * k; rr(q, (-bw / 2 + s * 0.13) * k, (-bh / 2 + s * 0.13) * k, (bw - s * 0.26) * k, (bh - s * 0.26) * k, s * 0.1 * k); q.stroke();
      q.font = `900 ${s * k}px "${SANS}", Lato, Arial, sans-serif`; if ('letterSpacing' in q) q.letterSpacing = (TYPE.stamp.track * s * k).toFixed(2) + 'px';
      q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(str, s * 0.04 * k, s * 0.05 * k);
    };
    if (off) {
      const q = off.getContext('2d'); q.translate(cw, ch); paint(q, 2);
      // wear: seeded specks and two dry streaks, cut out of the ink
      const r = rng(o.seed == null ? str.length * 7919 : o.seed); q.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 70; i++) { q.globalAlpha = 0.35 + r() * 0.6; q.beginPath(); q.arc((r() - 0.5) * bw * 2, (r() - 0.5) * bh * 2, 0.8 + r() * 3.2, 0, TAU); q.fill(); }
      q.globalAlpha = 0.28; q.lineWidth = 5; q.lineCap = 'round';
      for (let i = 0; i < 2; i++) { const yy = (r() - 0.5) * bh * 1.4; q.beginPath(); q.moveTo(-bw, yy); q.lineTo(bw, yy + (r() - 0.5) * 20); q.stroke(); }
      g.drawImage(off, -cw / 2, -ch / 2, cw, ch);
    } else paint(g, 1);
    g.globalAlpha = 1; ls(g, 0); g.restore();
    return { x: x - bw / 2, y: y - bh / 2, w: bw, h: bh };
  }

  // Museum plaque: small brass-edged card, engraved Marcellus caps, an italic line underneath.
  function plaque(g, x, y, o) {
    o = o || {};
    g.save();
    const ts = font(g, 'plaque', o.size); const title = up('plaque', o.title || ''), w1 = tw(g, title);
    font(g, 'plaqueL', o.size ? o.size * 0.65 : null); const w2 = o.line ? tw(g, o.line) : 0;
    const w = o.w || Math.max(w1, w2) + ts * 1.6, h = o.line ? ts * 2.9 : ts * 1.9;
    if (o.t != null && D(o.t) < 0) { ls(g, 0); g.restore(); return null; }
    const ea = edgeAlpha(g, x - 4, y - 4, w + 8, h + 8, title); if (ea <= 0) { ls(g, 0); g.restore(); return { x, y, w, h }; }
    g.globalAlpha *= ea;
    g.fillStyle = o.edge || T.ochre; rr(g, x - 4, y - 4, w + 8, h + 8, 8); g.fill();
    g.fillStyle = o.fill || T.cream; rr(g, x, y, w, h, 5); g.fill();
    g.fillStyle = o.edge || T.ochre; [[x + 12, y + 12], [x + w - 12, y + 12], [x + 12, y + h - 12], [x + w - 12, y + h - 12]].forEach(([a, b]) => { g.beginPath(); g.arc(a, b, 3.5, 0, TAU); g.fill(); });
    g.fillStyle = o.ink || T.forest; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    font(g, 'plaque', o.size); g.fillText(title, x + w / 2 + ts * 0.05, y + ts * 1.32);
    if (o.line) { font(g, 'plaqueL', o.size ? o.size * 0.65 : null); g.fillStyle = o.lineInk || T.soft; g.fillText(o.line, x + w / 2, y + ts * 2.3); }
    ls(g, 0); g.restore();
    return { x, y, w, h };
  }

  // Source card. Format (team rule): "[n] Author & Author (Year), Journal"; optional detail line.
  // With t it wipes in from the left over 2 drawings and holds (no bounce).
  function sourceCard(g, x, y, o) {
    o = o || {};
    if (o.t != null && D(o.t) < 0) return null;
    g.save();
    // o.stack (the Shorts, opt-in): the journal on its own second line, no comma after the year; nothing else changes
    const stack = !!o.stack, nStr = o.n != null ? `[${o.n}]` : '', a = `${o.authors} (${o.year})` + (stack ? '' : ','), j = o.journal || '';   // n null: no [n] tag (the Shorts)
    font(g, 'source'); const wN = nStr ? tw(g, nStr) : -12, wA = tw(g, a); font(g, 'sourceJ'); const wJ = tw(g, j);
    font(g, 'detail'); const wD = o.detail ? tw(g, o.detail) : 0;
    const pad = 22, gap = 10, line1 = wN + 12 + wA + (stack ? 0 : gap + wJ), w = Math.max(line1, stack ? wJ : 0, wD) + pad * 2 + 8, h = (o.detail ? 92 : 62) + (stack ? 34 : 0);
    const x0 = o.align === 'right' ? x - w : x;
    const k = o.t == null ? 1 : prog(o.t, 0, 2);
    const ea = edgeAlpha(g, x0, y, w, h, nStr + ' ' + a); if (ea <= 0) { ls(g, 0); g.restore(); return { x: x0, y, w, h }; }
    g.globalAlpha *= ea;
    if (o.pulse && o.pulse !== 1) { const p = o.pulse; g.translate(x0, y + h / 2); g.scale(p, p); g.translate(-x0, -(y + h / 2)); }   // a beat: grows from its left edge
    g.beginPath(); g.rect(x0 - 2, y - 2, (w + 4) * k, h + 4); g.clip();
    g.fillStyle = o.fill || T.white; rr(g, x0, y, w, h, 6); g.fill();
    g.fillStyle = o.bar || T.ochre; g.fillRect(x0, y, 8, h);
    g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    // never a partial word: while the card wipes on (k < 1) a word shows only once the wipe has passed its right end
    // (the [n] tag is one unit); at k = 1 every string draws whole, exactly as before
    const edge = x0 - 2 + (w + 4) * k - 2;
    const put = (s, px, py, unit) => {
      if (k >= 1) { g.fillText(s, px, py); return; }
      if (unit) { if (px + tw(g, s) <= edge) g.fillText(s, px, py); return; }
      let i = 0; s.split(' ').forEach(wd => { const wx = px + tw(g, s.slice(0, i)); if (wd && wx + tw(g, wd) <= edge) g.fillText(wd, wx, py); i += wd.length + 1; });
    };
    let cx = x0 + 8 + pad; const by = y + 41;
    font(g, 'source'); g.fillStyle = T.plum; if (nStr) put(nStr, cx, by, true); cx += wN + 12;
    g.fillStyle = o.ink || T.ink; put(a, cx, by); cx += wA + gap;
    font(g, 'sourceJ'); if (stack) put(j, x0 + 8 + pad, by + 34); else put(j, cx, by);
    if (o.detail) { font(g, 'detail'); g.fillStyle = T.soft; put(o.detail, x0 + 8 + pad, y + 74 + (stack ? 34 : 0)); }
    ls(g, 0); g.restore();
    return { x: x0, y, w, h };
  }

  // One pictogram person (feet at x, y; h tall). outline:true = line only (the absence device).
  function person(g, x, y, h, o) {
    o = o || {}; const hr = h * 0.17, bw = h * 0.5, bh = h * 0.56, lw = o.lw || Math.max(1.5, h * 0.06);
    g.save();
    const body = () => { g.beginPath(); g.moveTo(x - bw / 2, y); g.lineTo(x - bw / 2, y - bh + bw * 0.42); g.arc(x, y - bh + bw * 0.5, bw / 2, Math.PI, 0); g.lineTo(x + bw / 2, y); g.closePath(); };
    const head = () => { g.beginPath(); g.arc(x, y - bh - hr * 1.25, hr, 0, TAU); };
    if (o.outline) { g.strokeStyle = o.line || T.forest; g.lineWidth = lw; body(); g.stroke(); head(); g.stroke(); }
    else { g.fillStyle = o.fill || T.forest; body(); g.fill(); head(); g.fill(); }
    g.restore();
  }

  // Month grid: single-letter weekdays (international), date numerals, textless blocks.
  function calendar(g, x, y, w, h, o) {
    o = o || {}; const first = o.first || 0, days = o.days || 30, cols = 7, rows = Math.ceil((first + days) / 7);
    const ink = o.ink || T.forest, line = o.line || ink, headH = 74, dayH = 40, cw = w / cols, chh = (h - headH - dayH) / rows;
    g.save();
    g.fillStyle = o.fill || T.white; rr(g, x, y, w, h, 10); g.fill();
    g.strokeStyle = line; g.lineWidth = 2.5; rr(g, x, y, w, h, 10); g.stroke();
    // binding rings
    g.fillStyle = ink; for (let i = 0; i < 2; i++) { const rx = x + w * (0.3 + i * 0.4); rr(g, rx - 6, y - 14, 12, 30, 6); g.fill(); }
    if (o.title) { font(g, 'calHead'); g.fillStyle = ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(up('calHead', o.title), x + 26, y + 54); }
    (o.shade || []).forEach(sh => { g.save(); g.globalAlpha = sh.alpha == null ? 0.35 : sh.alpha; g.fillStyle = sh.colour || T.ochre; g.fillRect(x + sh.col * cw + 4, y + headH + dayH + 4, cw - 8, rows * chh - 12); g.restore(); });
    font(g, 'calDay'); g.textAlign = 'center'; g.fillStyle = ink;
    if (o.weekdays !== false) 'MTWTFSS'.split('').forEach((c, i) => g.fillText(c, x + cw * (i + 0.5), y + headH + 28));
    g.globalAlpha = 0.5; g.lineWidth = 1.5; g.strokeStyle = line;
    for (let r = 0; r <= rows; r++) { const yy = y + headH + dayH + r * chh; g.beginPath(); g.moveTo(x + 10, yy); g.lineTo(x + w - 10, yy); g.stroke(); }
    for (let c = 1; c < cols; c++) { const xx = x + c * cw; g.beginPath(); g.moveTo(xx, y + headH + dayH); g.lineTo(xx, y + h - 10); g.stroke(); }
    g.globalAlpha = 1;
    const cell = dd => { const i = first + dd - 1; return { cx: x + (i % 7) * cw, cy: y + headH + dayH + Math.floor(i / 7) * chh }; };
    (o.blocks || []).forEach(b => {
      if (b.t != null && o.t != null && D(o.t) < D(b.t)) return;
      const c = cell(b.day), bh = (b.h || 0.42) * chh;
      g.fillStyle = b.colour || T.terracotta; rr(g, c.cx + 8, c.cy + chh - bh - 8, cw - 16, bh, 6); g.fill();
    });
    if (o.today) { const c = cell(o.today); g.strokeStyle = o.todayColour || T.terracotta; g.lineWidth = 4; g.beginPath(); g.arc(c.cx + 26, c.cy + 24, 19, 0, TAU); g.stroke(); }
    font(g, 'calNum'); g.textAlign = 'left'; g.fillStyle = ink;
    if (o.numbers !== false) for (let dd = 1; dd <= days; dd++) { const c = cell(dd); g.fillText(String(dd), c.cx + 14, c.cy + 32); }
    ls(g, 0); g.restore();
    return { x, y, w, h, cell, cw, chh, rows, top: y + headH + dayH };
  }

  // ------------------------------------------------------------------ props the builders need (kept simple;
  // World owns the real props: these are chart icons)
  function bottle(g, x, y, s, o) {     // origin = base centre
    o = o || {}; const h = 230 * s, w = 62 * s;
    g.save(); g.translate(x, y);
    const shape = () => { g.beginPath(); g.moveTo(-w / 2, 0); g.lineTo(-w / 2, -h * 0.58); g.quadraticCurveTo(-w / 2, -h * 0.7, -w * 0.18, -h * 0.76); g.lineTo(-w * 0.18, -h * 0.97); g.lineTo(w * 0.18, -h * 0.97); g.lineTo(w * 0.18, -h * 0.76); g.quadraticCurveTo(w / 2, -h * 0.7, w / 2, -h * 0.58); g.lineTo(w / 2, 0); g.closePath(); };
    if (o.outline) { g.strokeStyle = o.line || T.forest; g.lineWidth = o.lw || 3; shape(); g.stroke(); }
    else {
      g.fillStyle = o.colour || T.forest; shape(); g.fill();
      g.fillStyle = o.label || T.white; g.fillRect(-w / 2 + 6 * s, -h * 0.42, w - 12 * s, h * 0.2);
      g.strokeStyle = o.line || T.ink; g.lineWidth = 2.5; shape(); g.stroke();
    }
    if (!o.open) { g.fillStyle = o.cork || T.ochre; g.fillRect(-w * 0.15, -h * 1.05, w * 0.3, h * 0.1); }
    g.restore();
  }
  function cushion(g, x, y, s, o) {    // origin = top centre where things sit
    o = o || {}; g.save(); g.translate(x, y);
    g.fillStyle = o.colour || T.terracotta; g.beginPath(); g.ellipse(0, 10 * s, 92 * s, 24 * s, 0, 0, TAU); g.fill();
    g.fillStyle = o.tassel || T.ochre; [-1, 1].forEach(k => { g.beginPath(); g.arc(k * 90 * s, 14 * s, 6 * s, 0, TAU); g.fill(); });
    g.restore();
  }

  // ------------------------------------------------------------------ cues (defaults respect the script)
  const CUES = {
    choice:     { split: 0, left: 0.25, right: 0.42, tag: 0.67, out: 2.75 },             // hold >= 1.5 s with both up
    conditions: { split: 0, left: 0.25, right: 0.42, earlier: 0.9, later: 1.6, same: 2.1, caption: 2.6, source: 0.25 },
    loop:       { stair: 0, term: 0.5, source: 0.5, steps: [1.2, 3.0, 4.8, 6.6], again: 8.4 },
    sample:     { panel: 0.0, field: 1.5, split: 2.5, labels: 3.0, source: 0.25 },
    bars:       { axis: 0, title: 0.17, bar1: 0.6, bar2: 2.4, caveat: 4.4, source: 0.17 },  // both up >= 4 s
    scale:      { caption: 0, axis: 0.5, mid: 0.9, a: 1.6, b: 2.6, source: 0.17 },
  };
  const BUILD = {
    choice: ['Divider wipes down the middle (3 drawings).', 'Left choice card pops (2-drawing squash), then the right one 2 drawings later.',
      'IMAGINED SCENARIO tag (outline = imagined) lands under them.', 'HOLD at least 1.5 s with both choices up: cards sway in counter-phase, ±1.2°, on 2s; the dinner keeps moving.',
      'Out: cards are pulled up on their strings over 3 drawings. The same layout returns at 01:10 with the cushion; again hold 1.5 s.'],
    conditions: ['Split in, PRIOR PASS then NO PRIOR PASS headings.', 'Earlier occasion: a passed bottle (outline) on the left only; an empty slot on the right.',
      'Later opportunity: the identical bottle drops into both halves at once; then one bracket grows over both later cards, labelled SAME LATER OCCASION (never an "=", which would read as "same result").', 'Caption HYPOTHETICAL CHOICES / LOWER INTENDED USE AFTER A PRIOR PASS. No numbers, no bars, ever.',
      'Source card [1, 2] stays for the whole beat.'],
    loop: ['Staircase draws up from the cushion (the match from the dinner).', 'Term SPECIALNESS SPIRAL and source [1, 2] land.',
      'Token climbs one landing per plucked note; each landing card fills as the token arrives and stays.', 'After SAVE IT AGAIN the stair keeps going (it is a loop); match cut to the shoes.'],
    sample: ['PREDICTION PANEL, n = 80, appears alone, in outline (they only predicted).', 'FIELD EXPERIMENT, n = 64, appears filled (real vouchers), separated by a rule.',
      'The 64 split into two groups of 32 over 4 drawings; stamps 3 WEEKS / 2 MONTHS land on each group.', 'Hold the prediction question 1.5–2 s before the field experiment comes in. Source [3], Experiment 4.'],
    bars: ['Axis 0–100% and hairline grid draw; ACTUAL REDEMPTION tag.', '3 WEEKS bar grows (4 drawings, no overshoot); 31% lands on the café bell; 10 of 32 under the label.',
      '2 MONTHS bar grows; 6% and 2 of 32 land on the bell.', 'HOLD both results at least 4 s. Caveat "Small study, not a universal rate" joins during the hold.',
      'Source [3], p. 940, Fig. 5 from the first drawing.'],
    scale: ['Caption RESOURCE SLACK = PERCEIVED SPARE CAPACITY.', '1–10 rating axes with every integer; midpoint 5.5 = NO DIFFERENCE.',
      'TIME dot travels from the midpoint to 8.2, then MONEY to 7.0; values are ratings, never hours or dollars.', 'Hold; source [4] with Experiment 1, n = 76.'],
    source: ['Wipes in from the left over 2 drawings, holds while the example is on screen, cuts out with it.',
      'Format: [n] Author & Author (Year), Journal; a detail line for experiment, page or figure.'],
  };
  function checkHolds(name, c, end) {
    c = Object.assign({}, CUES[name], c || {}); const bad = [];
    if (name === 'choice' && c.out - Math.max(c.right, c.tag) < 1.5) bad.push('choice: both choices up for ' + (c.out - Math.max(c.right, c.tag)).toFixed(2) + ' s (< 1.5)');
    if (name === 'bars' && end != null && end - (c.bar2 + 0.5) < 4) bad.push('bars: both results visible ' + (end - c.bar2 - 0.5).toFixed(2) + ' s (< 4)');
    return bad;
  }

  // ------------------------------------------------------------------ builders
  function divider(g, t, c0, colour, bottom) {
    const k = t == null ? 1 : prog(t, c0, 3); if (k <= 0) return;
    g.fillStyle = colour || T.white; g.fillRect(W / 2 - 4, 0, 8, (bottom || H) * k);
  }
  function choiceCard(g, text, cx, cy, t, c0, phase, o) {
    if (t != null && !on(t, c0)) return;
    const d = t == null ? 99 : D(t) - D(c0);
    const sc = d === 0 ? 1.12 : d === 1 ? 0.96 : 1;
    // o.sway(t, phase) -> radians overrides the default counter-phase sway (e.g. a pendulum through a hold)
    const sway = t == null ? 0 : o.sway ? o.sway(t, phase) : (Math.floor(D(t) / 8) % 2 ? 1 : -1) * (phase ? -1 : 1) * 1.2 * Math.PI / 180;
    g.save();
    if (o.sway) { g.translate(cx, -40); g.rotate(sway); g.translate(0, cy - 20); g.scale(sc, sc); g.translate(0, 60); }   // a pendulum from the string's anchor
    else { g.translate(cx, cy - 60); g.rotate(sway); g.scale(sc, sc); g.translate(0, 60); }
    font(g, 'label'); const s = up('label', text), w = tw(g, s) + 76, h = 92;
    const ea = edgeAlpha(g, -w / 2 + 38, -h / 2 + 24, w - 76, h - 48, s); if (ea <= 0) { ls(g, 0); g.restore(); return; }
    g.globalAlpha *= ea;
    g.fillStyle = o.card || T.white; rr(g, -w / 2, -h / 2, w, h, 14); g.fill();
    g.fillStyle = o.cardInk || T.forest; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 3, 3);
    g.strokeStyle = o.string || T.white; g.lineWidth = 3; g.beginPath(); g.moveTo(0, -h / 2); g.lineTo(0, -cy - 40); g.stroke();
    ls(g, 0); g.restore();
  }

  function choice(g, box, o) {
    o = o || {}; const c = cues('choice', o), t = o.t;
    within(g, box, () => {
      if (o.bg !== false) { g.fillStyle = o.bg || T.plum; g.fillRect(0, 0, W, H); }
      if (o.scene) { o.scene(g, 'left', t); o.scene(g, 'right', t); }
      else {
        bottle(g, W * 0.25, 800, 1.2, { open: true, colour: T.forest });
        g.fillStyle = T.ochre; g.save(); g.translate(W * 0.25 + 110, 790); g.rotate(0.5); g.fillRect(-11, -26, 22, 52); g.restore();
        bottle(g, W * 0.75, 800, 1.2, { colour: T.forest });
        if (o.cushion) cushion(g, W * 0.75, 800, 1.1, { colour: T.terracotta });
      }
      divider(g, t, c.split, o.line);
      const out = t != null && on(t, c.out) ? prog(t, c.out, 3) : 0;
      g.save(); g.translate(0, -out * 420);   // exit: pulled up on their strings
      choiceCard(g, o.left || 'OPEN TONIGHT', W * 0.25, 230, t, c.left, 0, o);
      choiceCard(g, o.right || 'SAVE IT', W * 0.75, 230, t, c.right, 1, o);
      g.restore();
      if (o.tag !== false && (t == null || on(t, c.tag))) { g.fillStyle = o.bg || T.plum; rr(g, W / 2 - 230, 898, 460, 64, 32); g.fill(); tag(g, o.tag || 'IMAGINED SCENARIO', W / 2, 930, { kind: 'outline', colour: T.white, align: 'center', t: t == null ? null : t - c.tag }); }
    });
  }

  // conditions: optional finer cues (each defaults to the old behaviour): cross (the X over the passed bottle; default
  // earlier), arrow / arrowR (the earlier -> later arrow in each half; default earlier / earlierR), wave (the people hop
  // in a ripple, one beat), hop (the left group hops: "the people who had imagined passing it up"), pulse ([cues]: the
  // X re-strikes). With t, a heading pops in (2 drawings).
  function conditions(g, box, o) {
    o = o || {}; const c = cues('conditions', o), t = o.t;
    const pop = cc => t == null || cc == null ? 1 : [1.12, 0.97, 1][Math.min(2, D(t) - D(cc))];
    within(g, box, () => {
      g.fillStyle = o.bg || T.cream; g.fillRect(0, 0, W, H);
      divider(g, t, c.split, T.forest, 840);
      const heads = [[o.left || 'PRIOR PASS', W * 0.25, c.left], [o.right || 'NO PRIOR PASS', W * 0.75, c.right]];
      heads.forEach(([s, x, cc]) => { if (t == null || on(t, cc)) { const k = o.popHeads ? pop(cc) : 1; g.save(); g.translate(x, 155); g.scale(k, k); g.translate(-x, -155); label(g, s, x, 170, { align: 'center', colour: T.forest }); g.restore(); } });
      [W * 0.25, W * 0.75].forEach((cx, i) => {
        // earlier occasion (left only) -> later opportunity (both, identical)
        const ex = cx - 230, lx = cx + 170, by = 640;
        g.strokeStyle = T.forest; g.lineWidth = 3; g.globalAlpha = 0.6;
        g.beginPath(); g.moveTo(ex - 120, by + 4); g.lineTo(ex + 120, by + 4); g.moveTo(lx - 130, by + 4); g.lineTo(lx + 130, by + 4); g.stroke(); g.globalAlpha = 1;
        const ce = i === 0 ? c.earlier : (c.earlierR != null ? c.earlierR : c.earlier);
        if (t == null || on(t, ce)) {
          if (i === 0) {
            const k = o.popEarlier ? pop(ce) : 1; g.save(); g.translate(ex, by); g.scale(k, k); g.translate(-ex, -by);
            bottle(g, ex, by, 0.95, { outline: true, line: T.forest }); g.restore();
            const cc = c.cross != null ? c.cross : c.earlier;
            if (t == null || on(t, cc)) {   // the X: one stroke, then the other (with t), and it re-strikes on each pulse
              const n = t == null || c.cross == null ? 2 : Math.min(2, D(t) - D(cc) + 1);
              let pk = 1; (c.pulse || []).forEach(pc => { if (t != null && on(t, pc) && D(t) - D(pc) < 2) pk = [1.18, 1.05][D(t) - D(pc)]; });
              g.save(); g.translate(ex, by - 120); g.scale(pk, pk); g.translate(-ex, -(by - 120));
              g.strokeStyle = T.terracotta; g.lineWidth = 7; g.lineCap = 'round';
              g.beginPath(); g.moveTo(ex - 52, by - 200); g.lineTo(ex + 52, by - 40); if (n >= 2) { g.moveTo(ex + 52, by - 200); g.lineTo(ex - 52, by - 40); } g.stroke(); g.restore();
            }
          } else { g.strokeStyle = T.forest; g.globalAlpha = 0.35; g.lineWidth = 3; rr(g, ex - 60, by - 230, 120, 230, 14); g.stroke(); g.globalAlpha = 1; }
        }
        const ca = i === 0 ? (c.arrow != null ? c.arrow : c.earlier) : (c.arrowR != null ? c.arrowR : ce);
        if (t == null || on(t, ca)) {   // the arrow, earlier -> later (with t it grows over 2 drawings)
          const k = t == null || (c.arrow == null && c.arrowR == null) ? 1 : prog(t, ca, 2);
          g.fillStyle = T.forest; g.save(); if (k < 1) { g.beginPath(); g.rect(cx - 122, by - 130, 90 * k, 40); g.clip(); }
          g.beginPath(); g.moveTo(cx - 36, by - 110); g.lineTo(cx - 66, by - 126); g.lineTo(cx - 66, by - 94); g.closePath(); g.fill();
          g.fillRect(cx - 120, by - 114, 56, 8); g.restore();
        }
        if (t == null || on(t, c.later)) {
          const k = t == null ? 1 : prog(t, c.later, 3);
          g.fillStyle = T.white; rr(g, lx - 120, by - 300 + (1 - k) * -40, 240, 300, 18); g.fill();
          bottle(g, lx, by - 18 + (1 - k) * -40, 1.05, { colour: T.forest });
        }
        // a small group (no counts: this study gets no numbers); wave: a ripple hop; hop: the left group hops twice
        for (let p = 0; p < 7; p++) {
          let dy = 0;
          if (t != null && c.wave != null && on(t, c.wave)) { const d = D(t) - D(c.wave) - Math.floor((i * 7 + p) / 2); if (d >= 0 && d < 3) dy = [-14, -8, 0][d]; }
          if (t != null && i === 0 && c.hop != null && on(t, c.hop)) { const d = D(t) - D(c.hop) - (p % 2); if (d >= 0 && d < 6) dy = [-22, -10, 0, -16, -6, 0][d]; }
          person(g, cx - 210 + p * 70, 810 + dy, 92, { fill: T.forest, outline: false });
        }
      });
      if (t == null || on(t, c.same)) {
        // One bracket over BOTH later cards: both groups face the same later occasion. (Not an "=",
        // which reads as "same result".) It grows out from its label over 3 drawings.
        // Ends drop onto the centre of each later card; the label sits on the divider, joining the halves.
        const k = t == null ? 1 : prog(t, c.same, 3), y = 292, xa = W * 0.25 + 170, xb = W * 0.75 + 170;
        g.save(); g.strokeStyle = T.forest; g.lineWidth = 4; g.lineCap = 'round'; g.lineJoin = 'round';
        g.beginPath(); g.moveTo(W / 2 - (W / 2 - xa) * k, y); g.lineTo(W / 2 + (xb - W / 2) * k, y);
        if (k >= 1) { g.moveTo(xa, y); g.lineTo(xa, y + 34); g.moveTo(xb, y); g.lineTo(xb, y + 34); }
        g.stroke();
        font(g, 'kicker', o.sameSize || 26); const s = up('kicker', o.same || 'SAME LATER OCCASION'), w = tw(g, s);
        g.fillStyle = o.bg || T.cream; g.fillRect(W / 2 - w / 2 - 22, y - 26, w + 44, 52);
        const ea = edgeAlpha(g, W / 2 - w / 2, y - 12, w, 26, s); g.globalAlpha *= ea;
        g.fillStyle = T.forest; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; if (ea > 0) g.fillText(s, W / 2, y + 9);
        ls(g, 0); g.restore();
      }
      if (t == null || on(t, c.caption)) {
        label(g, o.kicker || 'HYPOTHETICAL CHOICES', W / 2, 896, { role: 'kicker', align: 'center', colour: T.plum });
        label(g, o.caption || 'LOWER INTENDED USE AFTER A PRIOR PASS', W / 2, 944, { role: 'caption', align: 'center', colour: T.forest });
      }
      if (o.source !== false) sourceCard(g, 96, 54, Object.assign({ n: '1, 2', authors: 'Rifkin & Berger', year: 2021, journal: 'JACR' }, o.source || {}, { t: t == null ? null : t - c.source }));
    });
  }

  // Spiral staircase: a helix of wedge steps round a column, back half first; a landing per step.
  function loop(g, box, o) {
    o = o || {}; const c = cues('loop', o), t = o.t, steps = o.steps || ['SAVE IT', 'FEELS MORE SPECIAL', 'FEWER OCCASIONS FEEL RIGHT', 'SAVE IT AGAIN'];
    const n = steps.length, turns = o.turns || 1.75, cx = o.cx || 980, baseY = 990, R = 300, r = 46, ry = 0.3, rise = 640 / (turns * TAU);
    within(g, box, () => {
      g.fillStyle = o.bg || T.cream; g.fillRect(0, 0, W, H);
      const grow = t == null ? 1 : prog(t, c.stair, 8);
      const per = 16, total = Math.round(turns * per), built = Math.round(total * grow);
      // after `again` the stair keeps going (it is a loop): one more step every o.moreEvery drawings (3), and the view
      // scrolls down by the rise so the top stays in frame; the token keeps climbing on the newest step
      const more = t != null && o.more !== false && c.again != null && on(t, c.again) ? Math.floor((D(t) - D(c.again)) / (o.moreEvery || 3)) + 1 : 0;
      const shown = built + more, scroll = more * TAU / per * rise;
      g.save(); g.translate(0, scroll);
      if (o.under) { g.save(); o.under(g, t, { scroll, more }); g.restore(); }   // on the background, scrolling with the stair
      const landAt = steps.map((s, i) => Math.round((i + 0.6) * total / (n + 0.25)));
      const P = (th, rad, lift) => [cx + Math.cos(th) * rad, baseY - th * rise - lift + Math.sin(th) * rad * ry];
      const items = [];
      for (let k = 0; k < shown; k++) {
        const isLand = landAt.indexOf(k) >= 0, a0 = k * TAU / per - Math.PI / 2, a1 = a0 + TAU / per * (isLand ? 1.6 : 1);
        items.push({ k, a0, a1, isLand, depth: Math.sin((a0 + a1) / 2) });
      }
      const drawStep = it => {
        const p1 = P(it.a0, r, 0), p2 = P(it.a0, R, 0), p3 = P(it.a1, R, 0), p4 = P(it.a1, r, 0), th = 20;
        g.fillStyle = it.isLand ? T.white : (o.step || T.cream); g.strokeStyle = T.forest; g.lineWidth = 3; g.lineJoin = 'round';
        // riser (front face) when facing us
        if (it.depth > -0.2) { g.beginPath(); g.moveTo(p2[0], p2[1]); g.lineTo(p3[0], p3[1]); g.lineTo(p3[0], p3[1] + th); g.lineTo(p2[0], p2[1] + th); g.closePath(); g.fillStyle = T.grid; g.fill(); g.stroke(); g.fillStyle = it.isLand ? T.white : (o.step || T.cream); }
        g.beginPath(); g.moveTo(p1[0], p1[1]); g.lineTo(p2[0], p2[1]);
        for (let s = 1; s <= 6; s++) { const a = it.a0 + (it.a1 - it.a0) * s / 6; const q = P(a, R, 0); g.lineTo(q[0], q[1]); }
        g.lineTo(p4[0], p4[1]); g.closePath(); g.fill(); g.stroke();
      };
      items.filter(i => i.depth < 0).forEach(drawStep);
      // column
      const topY = baseY - shown / per * TAU * rise - 30;
      g.fillStyle = T.white; g.strokeStyle = T.forest; g.lineWidth = 3; g.fillRect(cx - r * 0.7, topY, r * 1.4, baseY - topY + 10); g.strokeRect(cx - r * 0.7, topY, r * 1.4, baseY - topY + 10);
      items.filter(i => i.depth >= 0).forEach(drawStep);
      // landing labels + token
      const arrived = t == null ? n : c.steps.filter(s => on(t, s)).length;
      steps.forEach((s, i) => {
        if (landAt[i] >= shown) return;
        const it = items[landAt[i]], mid = (it.a0 + it.a1) / 2, p = P(mid, R + 20, 0), right = Math.cos(mid) >= 0;
        const lx = right ? Math.max(p[0] + 60, cx + R + 80) : Math.min(p[0] - 60, cx - R - 80);
        g.strokeStyle = T.forest; g.lineWidth = 2; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(lx, p[1]); g.stroke();
        font(g, 'landing'); const str = up('landing', s), w = tw(g, str) + 40, h = 56, x0 = right ? lx : lx - w;
        const hot = i < arrived, ea = edgeAlpha(g, x0, p[1] - h / 2, w, h, str);
        g.save(); g.globalAlpha *= ea;
        g.fillStyle = hot ? T.forest : T.white; rr(g, x0, p[1] - h / 2, w, h, 10); g.fill();
        g.strokeStyle = T.forest; g.lineWidth = 2.5; rr(g, x0, p[1] - h / 2, w, h, 10); g.stroke();
        g.fillStyle = hot ? T.white : T.forest; g.globalAlpha = (hot ? 1 : 0.45) * ea; g.textAlign = 'left'; g.textBaseline = 'middle'; if (ea > 0) g.fillText(str, x0 + 20, p[1] + 2); g.restore(); g.globalAlpha = 1; ls(g, 0);
      });
      if (more > 0) {   // climbing on past the last landing: the newest step, a small hop each time
        const it = items[shown - 1], mid = (it.a0 + it.a1) / 2, p = P(mid, (R + r) / 2 + 30, 0);
        const hop = [-14, 0, 0][Math.min(2, (D(t) - D(c.again)) % (o.moreEvery || 3))];
        if (o.token) o.token(g, p[0], p[1] + hop, t, { landing: n - 1, step: shown - 1, more, scroll }); else { cushion(g, p[0], p[1] + hop - 8, 0.55); bottle(g, p[0], p[1] + hop - 6, 0.42, { colour: T.forest }); }
      } else if (arrived > 0 && landAt[Math.min(arrived, n) - 1] < shown) {
        const it = items[landAt[arrived - 1]], mid = (it.a0 + it.a1) / 2, p = P(mid, (R + r) / 2 + 30, 0);
        const hop = t == null ? 0 : [-26, -10, 0][Math.min(2, D(t) - D(c.steps[arrived - 1]))];
        if (o.token) o.token(g, p[0], p[1] + hop, t, { landing: arrived - 1, step: landAt[arrived - 1], more: 0, scroll }); else { cushion(g, p[0], p[1] + hop - 8, 0.55); bottle(g, p[0], p[1] + hop - 6, 0.42, { colour: T.forest }); }
      }
      g.restore();   // end of the scrolled stair
      if (t == null || on(t, c.term)) {
        if (o.kicker !== false) label(g, o.kicker || 'THE', 120, 190, { role: 'kicker', colour: T.plum });
        label(g, o.term || 'SPECIALNESS SPIRAL', 120, 250, { role: 'label', colour: T.forest, size: 56 });
      }
      if (o.source !== false && (t == null || on(t, c.source))) sourceCard(g, 120, 290, Object.assign({ n: '1, 2', authors: 'Rifkin & Berger', year: 2021, journal: 'JACR' }, o.source || {}, { t: t == null ? null : t - c.source }));
    });
  }

  function grid(n, cols, x, y, dx, dy) { const out = []; for (let i = 0; i < n; i++) out.push([x + (i % cols) * dx, y + Math.floor(i / cols) * dy]); return out; }

  function sample(g, box, o) {
    o = o || {}; const c = cues('sample', o), t = o.t;
    const panel = Object.assign({ n: 80, label: 'PREDICTION PANEL' }, o.panel || {});
    const field = Object.assign({ n: 64, label: 'FIELD EXPERIMENT', groups: [{ n: 32, label: '3 WEEKS' }, { n: 32, label: '2 MONTHS' }] }, o.field || {});
    within(g, box, () => {
      g.fillStyle = o.bg || T.cream; g.fillRect(0, 0, W, H);
      const ph = 46;
      // panel: outline people (they predicted; they were not given vouchers)
      if (t == null || on(t, c.panel)) {
        label(g, panel.label, 330, 236, { role: 'kicker', align: 'center', colour: T.plum });
        label(g, `n = ${panel.n}`, 330, 300, { role: 'value', align: 'center', colour: T.forest, size: 52 });
        grid(panel.n, 10, 330 - 4.5 * 52, 410, 52, 62).forEach(([x, y], i) => {
          let dy = 0;   // hop (optional cue): a ripple across the panel, column by column, one drawing apart
          if (t != null && c.hop != null && on(t, c.hop)) { const d = D(t) - D(c.hop) - (i % 10); if (d >= 0 && d < 3) dy = [-14, -8, 0][d]; }
          person(g, x, y + dy, ph, { outline: true, line: T.forest, lw: 2.5 });
        });
      }
      g.fillStyle = T.forest; g.globalAlpha = 0.35; g.fillRect(650, 190, 3, 800); g.globalAlpha = 1;
      if (t == null || on(t, c.field)) {
        const k = t == null ? 1 : prog(t, c.split, 4);
        label(g, field.label, 1290, 236, { role: 'kicker', align: 'center', colour: T.plum });
        label(g, `n = ${field.n}`, 1290, 300, { role: 'value', align: 'center', colour: T.forest, size: 52 });
        const crowd = grid(field.n, 16, 1290 - 7.5 * 58, 410, 58, 62);
        const gs = field.groups, left = grid(gs[0].n, 4, 920, 410, 66, 62), right = grid(gs[1].n, 4, 1460, 410, 66, 62);
        const dest = left.concat(right);
        crowd.forEach((p, i) => {
          const d = dest[i] || p, x = p[0] + (d[0] - p[0]) * k, y = p[1] + (d[1] - p[1]) * k;
          person(g, x, y, ph, { fill: T.forest });
        });
        if (t == null || on(t, c.labels)) {
          stamp(g, gs[0].label, 920 + 1.5 * 66, 922, { size: 40, angle: -5, colour: T.terracotta, seed: 3, t: t == null ? null : t - c.labels });
          stamp(g, gs[1].label, 1460 + 1.5 * 66, 922, { size: 40, angle: 4, colour: T.terracotta, seed: 5, t: t == null ? null : t - c.labels - 1 / 6 });
          label(g, `${gs[0].n}`, 920 + 1.5 * 66, 352, { role: 'value', align: 'center', colour: T.forest, size: 44 });
          label(g, `${gs[1].n}`, 1460 + 1.5 * 66, 352, { role: 'value', align: 'center', colour: T.forest, size: 44 });
        }
      }
      if (o.source !== false) sourceCard(g, 96, 54, Object.assign({ n: 3, authors: 'Shu & Gneezy', year: 2010, journal: 'Journal of Marketing Research', detail: 'Experiment 4' }, o.source || {}, { t: t == null ? null : t - c.source }));
    });
  }

  // a beat on something already up: 2 drawings of pop after each cue in the list (1 otherwise)
  function beatK(t, list, ks) { let k = 1; if (t == null || !list) return k; ks = ks || [1.14, 0.96]; for (const cc of [].concat(list)) { const d = D(t) - D(cc); if (cc != null && d >= 0 && d < ks.length) k = ks[d]; } return k; }
  function scaleAbout(g, x, y, kx, ky) { g.translate(x, y); g.scale(kx, ky == null ? kx : ky); g.translate(-x, -y); }
  // bars: o.beats {cat: [[i, cue], ...], value: [[i, cue]], bar: [[i, cue]], title: [cue]} = 2-drawing pops on what is
  // already there (no new data); cues.gap: a dashed level line from the first bar's top across to the second, and a
  // bracket on the gap (no number on it). Without them it draws as before.
  function bars(g, box, o) {
    o = o || {}; const c = cues('bars', o), t = o.t, B = o.beats || {};
    const beatsOf = (kind, i) => (B[kind] || []).filter(e => e[0] === i).map(e => e[1]);
    const data = o.bars || [{ label: '3 WEEKS', k: 10, n: 32 }, { label: '2 MONTHS', k: 2, n: 32 }];
    within(g, box, () => {
      g.fillStyle = o.bg || T.cream; g.fillRect(0, 0, W, H);
      const x0 = 640, x1 = 1460, y0 = 770, y1 = 240, pct = v => y0 - (y0 - y1) * v / 100;
      const ka = t == null ? 1 : prog(t, c.axis, 4);
      // hairline grid + ticks, 0 to 100 %
      [0, 25, 50, 75, 100].forEach(v => {
        const y = pct(v); g.fillStyle = v === 0 ? T.forest : T.grid; g.fillRect(x0, y - (v === 0 ? 1.5 : 0.75), (x1 - x0) * ka, v === 0 ? 3 : 1.5);
        if (ka >= 1) { font(g, 'tick'); g.fillStyle = T.soft; g.textAlign = 'right'; g.textBaseline = 'middle'; const tw_ = tw(g, v + '%'), ea = edgeAlpha(g, x0 - 18 - tw_, y - 12, tw_, 24, v + '%'); if (ea > 0) { g.save(); g.globalAlpha *= ea; g.fillText(v + '%', x0 - 18, y); g.restore(); } ls(g, 0); }
      });
      const bw = 150, slots = data.length, step = (x1 - x0) / slots;
      data.forEach((b, i) => {
        const cue = i === 0 ? c.bar1 : i === 1 ? c.bar2 : c.bar2 + (i - 1) * 1.8;
        const p = Math.round(100 * b.k / b.n), cx = x0 + step * (i + 0.5);
        if (t == null || on(t, cue)) {
          const k = t == null ? 1 : prog(t, cue, 4), top = pct(p * k), r = Math.min(10, (y0 - top) / 2);
          const bk = beatK(t, beatsOf('bar', i), [0.86, 1.08]), bx = bk === 1 ? 1 : bk < 1 ? 1.08 : 0.97;
          g.save(); if (bk !== 1) scaleAbout(g, cx, y0, bx, bk);
          g.fillStyle = o.barColour || T.forest;
          g.beginPath(); g.moveTo(cx - bw / 2, y0); g.lineTo(cx - bw / 2, top + r); g.quadraticCurveTo(cx - bw / 2, top, cx - bw / 2 + r, top);
          g.lineTo(cx + bw / 2 - r, top); g.quadraticCurveTo(cx + bw / 2, top, cx + bw / 2, top + r); g.lineTo(cx + bw / 2, y0); g.closePath(); g.fill();
          g.restore();
          const vk = beatK(t, beatsOf('value', i)), vy = y0 - (y0 - top) * bk;
          if (k >= 1) { g.save(); if (vk !== 1) scaleAbout(g, cx, vy - 46, vk); label(g, p + '%', cx, vy - 22, { role: 'value', align: 'center', colour: T.ink }); g.restore(); }
          label(g, `${b.k} of ${b.n}`, cx, y0 + 96, { role: 'count', align: 'center', colour: T.soft });
        }
        { const ck = beatK(t, beatsOf('cat', i)); g.save(); if (ck !== 1) scaleAbout(g, cx, y0 + 42, ck); label(g, b.label, cx, y0 + 54, { role: 'cat', align: 'center', colour: T.forest }); g.restore(); }
      });
      if (c.gap != null && t != null && on(t, c.gap) && data.length >= 2) {   // the gap: level line from bar 1's top, a bracket at bar 2
        const p0 = Math.round(100 * data[0].k / data[0].n), p1 = Math.round(100 * data[1].k / data[1].n), ya = pct(p0), yb = pct(p1);
        const xa = x0 + step * 0.5 + bw / 2 + 6, xe = x0 + step * 1.5 + bw / 2, xb = x0 + step * 1.5 - bw / 2 - 24, kL = prog(t, c.gap, 3), kB = prog(t, c.gap + 3 / 12, 2);
        g.save(); g.strokeStyle = T.terracotta; g.lineWidth = 4; g.lineCap = 'round'; g.setLineDash([14, 12]);
        g.beginPath(); g.moveTo(xa, ya); g.lineTo(xa + (xe - xa) * kL, ya); g.stroke(); g.setLineDash([]);
        if (on(t, c.gap + 3 / 12)) { const ym = ya + (yb - ya) * kB; g.lineWidth = 5; g.beginPath(); g.moveTo(xb, ya); g.lineTo(xb, ym); if (kB >= 1) g.lineTo(xb + 14, yb); g.stroke(); }
        g.restore();
      }
      if (t == null || on(t, c.title)) { const tk = beatK(t, B.title); g.save(); if (tk !== 1) scaleAbout(g, 1050, 150, tk); tag(g, o.title || 'ACTUAL REDEMPTION', 1050, 150, { kind: 'solid', colour: T.forest, align: 'center', t: t == null ? null : t - c.title }); g.restore(); }
      if (o.caveat !== false && (t == null || on(t, c.caveat))) label(g, o.caveat || 'Small study, not a universal rate', 1050, 944, { role: 'note', align: 'center', colour: T.ink });
      if (o.source !== false) sourceCard(g, 96, 54, Object.assign({ n: 3, authors: 'Shu & Gneezy', year: 2010, journal: 'Journal of Marketing Research', detail: 'p. 940, Fig. 5' }, o.source || {}, { t: t == null ? null : t - c.source, pulse: beatK(t, B.source, [1.05, 1.015]) }));
    });
  }

  function scale(g, box, o) {
    o = o || {}; const c = cues('scale', o), t = o.t;
    const min = o.min == null ? 1 : o.min, max = o.max == null ? 10 : o.max, mid = o.mid == null ? 5.5 : o.mid;
    const items = o.items || [{ label: 'TIME', v: 8.2 }, { label: 'MONEY', v: 7.0 }];
    within(g, box, () => {
      g.fillStyle = o.bg || T.cream; g.fillRect(0, 0, W, H);
      const x0 = 560, x1 = 1640, X = v => x0 + (x1 - x0) * (v - min) / (max - min);
      if (t == null || on(t, c.caption)) label(g, o.caption || 'RESOURCE SLACK = PERCEIVED SPARE CAPACITY', W / 2, 250, { role: 'caption', align: 'center', colour: T.forest, size: 36 });
      if (t == null || on(t, c.axis)) {
        label(g, o.title || 'EXPECTED SLACK GAIN', x0, 380, { role: 'kicker', colour: T.plum });
        label(g, o.unit || 'MEAN RATING, 1–10 SCALE', x1, 380, { role: 'kicker', colour: T.soft, align: 'right' });
      }
      items.forEach((it, i) => {
        const y = 520 + i * 200;
        if (t == null || on(t, c.axis)) {
          label(g, it.label, x0 - 60, y + 12, { role: 'cat', align: 'right', colour: T.forest });
          g.fillStyle = T.grid; g.fillRect(x0, y - 1, x1 - x0, 3);
          for (let v = min; v <= max; v++) { g.fillStyle = T.soft; g.fillRect(X(v) - 1, y - 10, 2, 20); if (i === items.length - 1) { font(g, 'tick'); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(String(v), X(v), y + 62); ls(g, 0); } }
        }
        const cue = i === 0 ? c.a : c.b + (i - 1) * 1.0;
        if (t == null || on(t, cue)) {
          const k = t == null ? 1 : prog(t, cue, 4), v = mid + (it.v - mid) * k;
          g.fillStyle = o.colour || T.forest; g.fillRect(Math.min(X(mid), X(v)), y - 5, Math.abs(X(v) - X(mid)), 10);
          g.fillStyle = T.cream; g.beginPath(); g.arc(X(v), y, 20, 0, TAU); g.fill();
          g.fillStyle = o.colour || T.forest; g.beginPath(); g.arc(X(v), y, 16, 0, TAU); g.fill();
          if (k >= 1) label(g, it.v.toFixed(1), X(v), y - 40, { role: 'value', align: 'center', colour: T.ink, size: 52 });
        }
      });
      if (t == null || on(t, c.mid)) {
        const xm = X(mid); g.fillStyle = T.soft; g.fillRect(xm - 1.5, 440, 3, 120 + 200 * (items.length - 1) + 30);
        label(g, o.midLabel || `${mid} = NO DIFFERENCE`, xm, 900, { role: 'kicker', align: 'center', colour: T.soft });
      }
      if (o.source !== false) sourceCard(g, 96, 54, Object.assign({ n: 4, authors: 'Zauberman & Lynch', year: 2005, journal: 'JEP: General', detail: 'Experiment 1, n = 76' }, o.source || {}, { t: t == null ? null : t - c.source }));
    });
  }

  const api = root.BDR = {
    W, H, T, TYPE, SANS, PLAQUE, fonts, font, D, prog, rng, within,
    wordmark, label, tag, stamp, plaque, sourceCard, calendar, person, bottle, cushion, edgeAlpha,
    setEdge: m => { EDGE = +m || 0; }, textLog: null,
    choice, conditions, loop, sample, bars, scale, CUES, BUILD, checkHolds,
    pct: (k, n) => Math.round(100 * k / n),
  };
})(typeof window !== 'undefined' ? window : globalThis);
