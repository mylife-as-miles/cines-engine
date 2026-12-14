/* making-of staging helpers owned by team member D (chapters 17-21; see design/BUILD.md). Global MKD.
   Drawn in the kits' look (flat fills, an even ink outline, Nunito), from t, nothing random:
     MKD.bg(c, color)                      the plain wall of a chapter (the kit's plain set)
     MKD.studio(c, o)                      the film's one studio (MK.studio: A's room, the desk with the laptop (Claude), the earshot
                                           headphones, the author's chair, the shelf with the thumbnails and the film can); o.dim darkens it,
                                           o.laptopScreen(g, x, y, w, h) draws the laptop's screen, o.desk / o.onChair draw on them
     MKD.card(g, x, y, w, h, o)            a white card with a coloured title band (o.title, o.band), a soft shadow
     MKD.text(g, s, x, y, o)               one line of type (o.px, o.weight, o.color, o.align, o.mono, o.maxW shrinks it to fit)
     MKD.term(g, x, y, w, h, o)            a Claude Code terminal (MK.term's window) whose rows type themselves on the clock:
                                           o.rows [{cmd|out|text, at, color, lit}], o.t; a command types at o.cps, an output appears at `at`
     MKD.wave(g, name, x, y, w, h, o)      a real waveform (a transparent PNG from tools/media/d.sh), tinted o.color; o.reveal 0..1 draws it
                                           in from the left, o.window [a, b] lights a span, o.playhead 0..1
     MKD.envWave(g, t0, t1, x, y, w, h, o) the narration's own loudness (film/vo_env.js) from t0 to t1 as bars, lit up to o.now
     MKD.headphones, MKD.laptop, MKD.chair, MKD.book, MKD.filmCan, MKD.agent: thin calls to the film's one version in film/mk.js
                                           (MK.headphones, MK.laptop, MK.chair, MK.book, MK.filmCan, MK.agent; design/BUILD.md "Standards")
     MKD.notebook, MKD.receipt, MKD.meter, MKD.keyDial, MKD.drawer,
     MKD.goCard, MKD.picClip, MKD.bracket, MKD.note, MKD.bell, MKD.musicNote, MKD.ear, MKD.speaker, MKD.cross, MKD.tick, MKD.pause
     MKD.lessons                           the 274 lesson titles of The Weight of Heaven's LESSONS.md (first words), for C19
   Media names are prefixed d_ (registered by the sequences with MK.add). */
(function () {
  'use strict';
  const MKD = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const RED = '#D9443B', GREEN = '#4E9A5B', GOLD = '#F2C37A', WOOD = '#B9814E', WOOD_D = '#8E5E37', SLATE = '#2E323A';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKD.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, RED, GREEN, GOLD, WOOD, WOOD_D, SLATE };
  MKD.FONT = FONT; MKD.MONO = MONO;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const seg = (t, a, b, e) => FILM.seg(t, a, b, e);

  // ------------------------------------------------------------ small drawing helpers
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function poly(g, pts) { g.beginPath(); g.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]); g.closePath(); }
  function line(g, x0, y0, x1, y1, lw, col) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw || 4.6; g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); }
  function shadow(g, x, y, w, h, r, a) { rr(g, x + 12, y + 14, w, h, r); g.fillStyle = `rgba(28,28,28,${a == null ? 0.2 : a})`; g.fill(); }
  MKD.rr = rr; MKD.fs = fs; MKD.poly = poly; MKD.line = line;
  // scale about a point (for pops)
  MKD.around = function (g, x, y, s, fn) { g.save(); g.translate(x, y); g.scale(s, s); g.translate(-x, -y); fn(); g.restore(); };
  // a pop-in at t0 (FILM.pop) applied around (x, y); returns false before t0
  MKD.popAt = function (g, t, t0, x, y, fn, d) { const p = FILM.pop(t, t0, d || 0.32); if (!p.on) return false; g.save(); g.globalAlpha *= p.a; g.translate(x, y); g.scale(p.sx, p.sy); g.translate(-x, -y); fn(); g.restore(); return true; };
  // a slide-and-fade in at t0 from (dx, dy) px away
  MKD.slideIn = function (g, t, t0, dx, dy, fn, d) { if (t < t0) return false; const k = seg(t, t0, t0 + (d || 0.45), 'outCubic'); g.save(); g.globalAlpha *= clamp(k * 1.8, 0, 1); g.translate((1 - k) * dx, (1 - k) * dy); fn(); g.restore(); return true; };
  // a fade in at t0 (and out at t1)
  MKD.fade = (t, t0, t1, d) => (t0 == null ? 1 : seg(t, t0, t0 + (d || 0.3))) * (t1 == null ? 1 : 1 - seg(t, t1 - (d || 0.3), t1));

  MKD.text = function (g, s, x, y, o) {
    o = o || {}; const px = o.px || 48; g.save();
    g.font = (o.weight || 800) + ' ' + px + 'px ' + (o.mono ? MONO : FONT);
    if (o.maxW) { const w = g.measureText(s).width; if (w > o.maxW) g.font = (o.weight || 800) + ' ' + Math.floor(px * o.maxW / w) + 'px ' + (o.mono ? MONO : FONT); }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  };
  MKD.card = function (g, x, y, w, h, o) {
    o = o || {}; const r = o.r == null ? 22 : o.r;
    if (o.shadow !== false) shadow(g, x, y, w, h, r);
    rr(g, x, y, w, h, r); fs(g, o.fill || PAPER, o.lw == null ? 4.6 : o.lw);
    if (o.title) {
      const bh = o.bandH || 92; g.save(); rr(g, x, y, w, h, r); g.clip(); g.fillStyle = o.band || TEAL; g.fillRect(x, y, w, bh); g.restore();
      line(g, x, y + bh, x + w, y + bh, 3.4);
      MKD.text(g, o.title, o.titleAlign === 'center' ? x + w / 2 : x + 34, y + bh / 2 + 2, { px: o.titlePx || 48, weight: 900, color: o.titleColor || '#FFFFFF', align: o.titleAlign || 'left', maxW: w - 68 });
      rr(g, x, y, w, h, r); fs(g, null, o.lw == null ? 4.6 : o.lw);
    }
  };

  // ------------------------------------------------------------ the wall
  MKD.bg = function (c, color, o) { c.set('plain', Object.assign({ color: color || '#F4C98E' }, o || {})); };
  // a dimming veil over the whole frame (C19 "the studio dims")
  MKD.dim = function (c, a, col) { if (!(a > 0)) return; const g = c.g; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = col || `rgba(24,22,40,${a})`; if (col) g.globalAlpha *= a; g.fillRect(0, 0, 1920, 1080); g.restore(); };

  // ------------------------------------------------------------ terminal rows on the clock
  // rows: {cmd: 'text', at} types from `at` at o.cps chars a second (the orange bullet: Claude running a command);
  //       {out: 'text', at} appears at `at` (indented, under a corner), {text, at, color} a plain line; {lit: true} lights a row;
  //       {who: 'author'|'claude'|'shell', text, at} types like a command with the speaker's mark (film/mk.js THE TERMINAL:
  //       '>' the author's words in yellow, '●' Claude, '$' a shell command)
  MKD.term = function (g, x, y, w, h, o) {
    o = o || {}; const t = o.t, px = o.px || 34, lh = px * 1.42;
    MK.term(g, x, y, w, h, { title: o.title || 'Claude Code', lines: [], k: o.k });
    g.save(); rr(g, x + 8, y + 70, w - 16, h - 78, 14); g.clip();
    g.font = '600 ' + px + 'px ' + MONO; const cw = g.measureText('M').width, cols = Math.max(8, Math.floor((w - 80) / cw));
    let cy = y + 96 + (o.dy || 0); const lines = [];
    for (const r of o.rows || []) {
      if (r.at != null && t < r.at) continue;
      const who = r.cmd != null ? 'claude' : (r.who === 'author' || r.who === 'claude' || r.who === 'shell') ? r.who : null, isCmd = who != null;
      const raw = r.cmd != null ? r.cmd : r.out != null ? r.out : r.text;
      const lead = isCmd ? MK.TERM.mark[who] : r.out != null ? '  └ ' : '', ind = r.out != null ? '    ' : isCmd ? '  ' : '';
      // wrap at the window's width, continuation lines indented
      const words = String(raw).split(' '); const wrapped = []; let cur = lead;
      for (const wd of words) { const tr = cur.length > lead.length ? cur + ' ' + wd : cur + wd; if (tr.length > cols && cur.length > lead.length) { wrapped.push(cur); cur = ind + wd; } else cur = tr; }
      wrapped.push(cur);
      let shown = 1e9; if (isCmd && r.at != null) { const cps = r.cps || o.cps || Math.max(34, raw.length / 1.3); shown = Math.floor((t - r.at) * cps) + lead.length; }
      const a = r.out != null || r.text != null ? (r.at == null ? 1 : clamp((t - r.at) / 0.18, 0, 1)) : 1;
      let left = shown;
      for (let i = 0; i < wrapped.length; i++) { const s = wrapped[i]; if (left <= 0) break; lines.push({ s: s.slice(0, Math.max(0, left)), full: s, isCmd, who, r, a, first: i === 0, cursor: isCmd && left < s.length && left > 0 }); left -= s.length; }
    }
    // keep the newest lines in view
    const maxL = Math.floor((h - 110) / lh); const vis = lines.slice(Math.max(0, lines.length - maxL));
    for (const L of vis) {
      g.globalAlpha = L.a;
      if (L.r.lit) { rr(g, x + 22, cy - 8, w - 44, lh, 10); g.fillStyle = 'rgba(242,195,122,0.22)'; g.fill(); g.lineWidth = 2.5; g.strokeStyle = GOLD; g.stroke(); }
      g.textAlign = 'left'; g.textBaseline = 'top';
      if (L.isCmd && L.first) MK.termRow(g, L.who, L.s, x + 36, cy, { color: L.r.color });   // the speaker's mark, then the words
      else { g.fillStyle = L.r.color || (L.who === 'author' ? MK.TERM.author : L.isCmd ? '#E8ECF2' : '#B9C3D0'); g.fillText(L.s, x + 36, cy); }
      if (L.cursor || (o.cursor && L === vis[vis.length - 1] && L.isCmd)) { const cwid = g.measureText(L.s).width; if (Math.floor(t * 2.4) % 2 === 0 || L.cursor) { g.fillStyle = GOLD; g.fillRect(x + 40 + cwid, cy + 2, px * 0.55, px * 1.05); } }
      cy += lh;
    }
    g.restore();
  };

  // ------------------------------------------------------------ waveforms
  function tinted(name, col) {
    const im = MK.img[name]; if (!im) return null;
    return FILM.cache('mkd_wave|' + name + '|' + col, (cg, cv) => { cg.drawImage(im, 0, 0, cv.width, cv.height); cg.globalCompositeOperation = 'source-in'; cg.fillStyle = col; cg.fillRect(0, 0, cv.width, cv.height); }, im.width, im.height);
  }
  MKD.wave = function (g, name, x, y, w, h, o) {
    o = o || {}; const col = o.color || INK, rev = o.reveal == null ? 1 : clamp(o.reveal, 0, 1);
    const base = tinted(name, col); if (!base) { line(g, x, y + h / 2, x + w * rev, y + h / 2, 4, col); return; }
    g.save(); g.beginPath(); g.rect(x - 2, y - 4, w * rev + 4, h + 8); g.clip();
    if (o.window) {
      const [a, b] = o.window; const dimC = tinted(name, o.dimColor || 'rgba(28,28,28,0.28)');
      g.drawImage(dimC, x, y, w, h);
      rr(g, x + a * w, y - 14, (b - a) * w, h + 28, 14); g.fillStyle = o.windowFill || 'rgba(236,149,71,0.28)'; g.fill(); g.lineWidth = 4.6; g.strokeStyle = o.windowStroke || ORANGE; g.stroke();
      g.save(); g.beginPath(); g.rect(x + a * w, y - 4, (b - a) * w, h + 8); g.clip(); g.drawImage(base, x, y, w, h); g.restore();
    } else g.drawImage(base, x, y, w, h);
    g.restore();
    if (o.playhead != null) { const px = x + w * clamp(o.playhead, 0, 1); line(g, px, y - 18, px, y + h + 18, 5, o.headColor || RED); g.beginPath(); g.arc(px, y - 18, 10, 0, 7); fs(g, o.headColor || RED, 3); }
  };
  // the narration's own loudness (film/vo_env.js, 48 values a second) between t0 and t1, as bars; lit up to o.now
  MKD.envWave = function (g, t0, t1, x, y, w, h, o) {
    o = o || {}; const E = window.FILM_VOENV; const n = Math.floor(w / (o.step || 9)), bw = (o.step || 9) * 0.62;
    for (let i = 0; i < n; i++) {
      const tt = t0 + (t1 - t0) * (i + 0.5) / n; let v = 0;
      if (E) { const j = Math.floor(tt * E.hz); v = j >= 0 && j < E.data.length ? (E.data.charCodeAt(j) - 48) / 61 : 0; }
      const a = Math.max(0.03, (v - 0.25) / 0.75); const bh = Math.max(4, a * h);
      const lit = o.now == null || tt <= o.now; const bx = x + i * (w / n);
      g.fillStyle = lit ? (o.color || TEAL) : (o.dimColor || 'rgba(28,28,28,0.16)'); rr(g, bx, y + (h - bh) / 2, bw, bh, bw / 2); g.fill();
    }
    if (o.now != null && o.now >= t0 && o.now <= t1) { const px = x + w * (o.now - t0) / (t1 - t0); line(g, px, y - 16, px, y + h + 16, 5, o.headColor || RED); g.beginPath(); g.arc(px, y - 16, 10, 0, 7); fs(g, o.headColor || RED, 3); }
  };

  // ------------------------------------------------------------ props
  // the earshot headphones (MK.headphones, chapter 1's pair): the band's top at (x, y); s as before (MK's drawing at 0.84 of it);
  // o.label above the band; o.rot; o.cable [x, y] (a cord from the left cup)
  MKD.headphones = function (g, x, y, s, o) { o = o || {}; return MK.headphones(g, x, y, s * 0.84, { anchor: 'top', labelAt: 'above', label: o.label, labelPx: o.labelPx, labelColor: o.labelColor, rot: o.rot, cable: o.cable }); };
  // a laptop (MK.laptop, the studio's): the base's front edge centred at (x, y), screen w x h; o.screen(g, sx, sy, sw, sh) draws the
  // screen (dark by default)
  MKD.laptop = function (g, x, y, w, h, o) { o = o || {}; return MK.laptop(g, x, y, w, { sh: h, bg: '#1F232B', content: o.screen ? (q, r) => o.screen(q, r.x, r.y, r.w, r.h) : null }); };
  // the author's chair (MK.chair, the film's one): feet at (x, y); returns its anchors (seat, back, card, top)
  MKD.chair = (g, x, y, s, o) => MK.chair(g, x, y, s, o);
  // the handbook (MK.book, the film's one: upright, teal, the star), standing on (x, y); o.pages its thickness, o.color
  MKD.book = (g, x, y, s, o) => MK.book(g, x, y, s, Object.assign({ base: true }, o || {}));
  // the film can (MK.filmCan, B's, labelled CUT 32 · 5:15), standing on (x, y)
  MKD.filmCan = (g, x, y, s, o) => MK.filmCan(g, x, y, s, Object.assign({ base: true }, o || {}));
  // an open notebook seen from above, centre (x, y); o.k 0..1 how many ruled lines carry pen strokes (no words, only marks);
  // o.pen thickens the strokes
  MKD.notebook = function (g, x, y, s, o) {
    o = o || {}; const w = 300 * s, h = 380 * s, t = o.t || 0;
    shadow(g, x - w, y - h / 2, 2 * w, h, 16 * s, 0.18);
    for (const sx of [-1, 1]) { rr(g, sx < 0 ? x - w : x, y - h / 2, w, h, 14 * s); fs(g, '#FFFDF6', 4.6); }
    line(g, x, y - h / 2, x, y + h / 2, 4.6);
    const rows = 9, k = clamp(o.k || 0, 0, 1);
    for (let i = 0; i < rows; i++) for (const sx of [-1, 1]) {
      const ly = y - h / 2 + 60 * s + i * 34 * s, x0 = sx < 0 ? x - w + 30 * s : x + 30 * s, x1 = x0 + w - 60 * s;
      line(g, x0, ly, x1, ly, 2, 'rgba(58,133,148,0.4)');
      const idx = (sx < 0 ? 0 : rows) + i, u = clamp(k * rows * 2 - idx, 0, 1); if (u <= 0) continue;
      g.beginPath(); const len = (x1 - x0) * (0.55 + 0.4 * ((idx * 37) % 10) / 10) * u;
      for (let j = 0; j <= 40; j++) { const xx = x0 + len * j / 40; g.lineTo(xx, ly - 9 * s + 5 * s * Math.sin(j * 1.7 + idx)); }
      g.lineWidth = 3.2 * s * (o.pen || 1); g.strokeStyle = '#2D3340'; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
    }
  };
  // a receipt: the printer's slot at (x, y) (centre), paper w wide; rows [{l, r, b (bold), color}] printed down to o.k (0..1)
  MKD.receipt = function (g, x, y, w, rows, o) {
    o = o || {}; const rh = o.rh || 66, top = 40, n = rows.length, full = top + n * rh + 50, k = clamp(o.k == null ? 1 : o.k, 0, 1), hh = full * k;
    g.save(); g.beginPath(); g.rect(x - w / 2 - 30, y, w + 60, hh + 40); g.clip();
    const py = y;   // the paper unrolls down from the slot as it prints
    g.beginPath(); g.moveTo(x - w / 2, py); g.lineTo(x + w / 2, py); g.lineTo(x + w / 2, py + full);
    for (let i = 0; i <= 24; i++) g.lineTo(x + w / 2 - (w * i / 24), py + full + (i % 2 ? 16 : 0));
    g.closePath(); g.fillStyle = 'rgba(28,28,28,0.14)'; g.save(); g.translate(10, 12); g.fill(); g.restore(); fs(g, '#FFFEF8', 4);
    rows.forEach((r, i) => {
      const ry = py + top + i * rh + rh / 2; if (r.rule) { g.setLineDash([10, 10]); line(g, x - w / 2 + 30, ry, x + w / 2 - 30, ry, 3, 'rgba(28,28,28,0.45)'); g.setLineDash([]); return; }
      MKD.text(g, r.l, x - w / 2 + 34, ry, { px: r.px || o.px || 46, weight: r.b ? 900 : 700, color: r.color || INK, maxW: r.r ? w * 0.6 : w - 68 });
      if (r.r) MKD.text(g, r.r, x + w / 2 - 34, ry, { px: r.px || o.px || 46, weight: 900, color: r.color || INK, align: 'right', maxW: w * 0.36 });
    });
    g.restore();
    rr(g, x - w / 2 - 34, y - 26, w + 68, 40, 14); fs(g, '#3D414A', 4.6); line(g, x - w / 2 - 6, y, x + w / 2 + 6, y, 5, '#14161A');   // the slot
  };
  // a receipt hanging from a wall printer whose slot runs along y: o.n rows printed so far (a float; the paper unrolls down as
  // each row comes out); rows {l, r, b (bold), px, color}; o.rh row height, o.px text size; the right column is measured so the
  // left one keeps its size. o.slot false draws the paper alone, torn off (both ends torn), hanging from y.
  MKD.till = function (g, x, y, w, rows, o) {
    o = o || {}; const rh = o.rh || 62, pad = 34, endPad = 26, N = rows.length, n = clamp(o.n == null ? N : o.n, 0, N);
    const hh = pad + n * rh + endPad * clamp(n - (N - 1), 0, 1), L = x - w / 2, R = x + w / 2, torn = o.slot === false, bot = y + hh;
    g.save(); g.beginPath(); g.rect(L - 30, y - (torn ? 20 : 0), w + 60, hh + 40); g.clip();
    const edge = (yy, d, rev) => { for (let i = 0; i <= 24; i++) { const j = rev ? 24 - i : i; g.lineTo(L + w * j / 24, yy + (j % 2 ? d : 0)); } };
    g.beginPath(); g.moveTo(L, y); if (torn) edge(y, -10, false); else g.lineTo(R, y); g.lineTo(R, bot); edge(bot, 14, true); g.closePath();
    g.save(); g.translate(10, 12); g.fillStyle = 'rgba(28,28,28,0.14)'; g.fill(); g.restore(); fs(g, '#FFFEF8', 4);
    g.clip();   // a row still coming out shows only as far as the paper has
    for (let i = 0; i < Math.ceil(n - 1e-6); i++) {
      const r = rows[i], ry = y + pad + i * rh + rh / 2, px = r.px || o.px || 50;
      let rw = 0; if (r.r) { g.save(); g.font = '900 ' + px + 'px ' + FONT; rw = g.measureText(r.r).width; g.restore(); MKD.text(g, r.r, R - 34, ry, { px, weight: 900, color: r.color || INK, align: 'right' }); }
      MKD.text(g, r.l, L + 34, ry, { px, weight: r.b ? 900 : 700, color: r.color || INK, maxW: w - 68 - (r.r ? rw + 24 : 0) });
    }
    g.restore();
    if (!torn) {   // the printer: a box on the wall, the slot along its bottom, a green light
      rr(g, L - 40, y - 66, w + 80, 76, 16); fs(g, '#3D414A', 4.6); line(g, L - 6, y, R + 6, y, 6, '#14161A');
      g.beginPath(); g.arc(R + 6, y - 30, 9, 0, 7); fs(g, '#6CC072', 3);
    }
  };
  // a semicircle dial: centre (x, y), radius r; o.min, o.max, o.value, o.ticks [{v, label}], o.target (v), o.color
  MKD.meter = function (g, x, y, r, o) {
    o = o || {}; const a = v => Math.PI + Math.PI * clamp((v - o.min) / (o.max - o.min), 0, 1);
    g.beginPath(); g.arc(x, y, r, Math.PI, 0); g.lineTo(x + r, y + 30); g.lineTo(x - r, y + 30); g.closePath(); fs(g, PAPER, 4.6);
    if (o.band) { g.beginPath(); g.arc(x, y, r * 0.86, a(o.band[0]), a(o.band[1])); g.lineWidth = r * 0.12; g.strokeStyle = o.bandColor || 'rgba(78,154,91,0.5)'; g.stroke(); }
    for (const tk of o.ticks || []) { const an = a(tk.v); line(g, x + Math.cos(an) * r * 0.78, y + Math.sin(an) * r * 0.78, x + Math.cos(an) * r * 0.93, y + Math.sin(an) * r * 0.93, 4); if (tk.label) MKD.text(g, tk.label, x + Math.cos(an) * r * 0.62, y + Math.sin(an) * r * 0.62, { px: o.tickPx || 42, weight: 800, align: 'center', color: '#4A4F59' }); }
    if (o.target != null) { const an = a(o.target); line(g, x + Math.cos(an) * r * 0.7, y + Math.sin(an) * r * 0.7, x + Math.cos(an) * (r + 18), y + Math.sin(an) * (r + 18), 8, o.targetColor || ORANGE); }
    const an = a(o.value == null ? o.min : o.value); line(g, x, y, x + Math.cos(an) * r * 0.86, y + Math.sin(an) * r * 0.86, 10, INK); line(g, x, y, x + Math.cos(an) * r * 0.86, y + Math.sin(an) * r * 0.86, 5, o.color || RED);
    g.beginPath(); g.arc(x, y, 18, 0, 7); fs(g, INK);
  };
  // the twelve keys round a dial; o.at (index, float; 0 = C) points the needle; o.lit index rings that key; o.from index (faint)
  MKD.KEYS = ['C', 'D♭', 'D', 'E♭', 'E', 'F', 'G♭', 'G', 'A♭', 'A', 'B♭', 'B'];
  MKD.keyDial = function (g, x, y, r, o) {
    o = o || {}; g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, PAPER, 4.6);
    MKD.KEYS.forEach((k, i) => { const an = -Math.PI / 2 + i * Math.PI / 6, kx = x + Math.cos(an) * r * 0.78, ky = y + Math.sin(an) * r * 0.78;
      if (o.lit === i) { g.beginPath(); g.arc(kx, ky, r * 0.17, 0, 7); fs(g, o.litColor || ORANGE, 3.4); }
      if (o.from === i) { g.beginPath(); g.arc(kx, ky, r * 0.17, 0, 7); g.lineWidth = 4; g.setLineDash([8, 7]); g.strokeStyle = '#6A7180'; g.stroke(); g.setLineDash([]); }
      MKD.text(g, k, kx, ky + 2, { px: Math.round(r * 0.15), weight: 900, align: 'center', color: o.lit === i ? '#FFFFFF' : INK }); });
    const an = -Math.PI / 2 + (o.at || 0) * Math.PI / 6;
    line(g, x, y, x + Math.cos(an) * r * 0.56, y + Math.sin(an) * r * 0.56, 12, INK); line(g, x, y, x + Math.cos(an) * r * 0.56, y + Math.sin(an) * r * 0.56, 6, o.color || RED);
    g.beginPath(); g.arc(x, y, r * 0.09, 0, 7); fs(g, INK);
  };
  // a drawer of recordings pulled out by o.k (0..1): front face at (x, y) w x h; o.files labels on little cards inside
  MKD.drawer = function (g, x, y, w, h, o) {
    o = o || {}; const k = clamp(o.k || 0, 0, 1), depth = 260 * k;
    rr(g, x - 30, y - 40, w + 60, h + 80, 14); fs(g, WOOD_D, 4.6);     // the cabinet
    rr(g, x - 8, y - 14, w + 16, h + 28, 8); fs(g, '#5A3C24', 3.4);   // the opening
    if (k > 0) {   // the drawer's box, seen from above as it slides toward us
      const bx = x, by = y - depth, bw = w; poly(g, [bx, by + h * 0.25, bx + bw, by + h * 0.25, bx + bw, y + h * 0.3, bx, y + h * 0.3]); fs(g, '#D7A774', 4.6);
      const files = o.files || []; const cols = 4; files.forEach((f, i) => { const cx = bx + 30 + (i % cols) * (bw - 60) / cols, cy = by + h * 0.25 + 18 + Math.floor(i / cols) * 74; if (cy + 60 > y + h * 0.3) return; rr(g, cx, cy, (bw - 60) / cols - 14, 58, 8); fs(g, f.lit ? GOLD : CREAM, 3); MKD.text(g, f.name, cx + ((bw - 60) / cols - 14) / 2, cy + 31, { px: 36, weight: 800, align: 'center', maxW: (bw - 60) / cols - 30, mono: true }); });
    }
    rr(g, x, y + (k > 0 ? 0 : 0), w, h, 8); fs(g, WOOD, 4.6); rr(g, x + w / 2 - 70, y + h / 2 - 12, 140, 24, 12); fs(g, '#E8D2A6', 3.4);
    if (o.label) MKD.text(g, o.label, x + w / 2, y + h - 30, { px: 44, weight: 900, align: 'center', color: '#5A3C24' });
  };
  // the go card: a green card with a big tick
  MKD.goCard = function (g, x, y, s, o) { o = o || {}; const w = 240 * s, h = 170 * s; shadow(g, x - w / 2, y - h / 2, w, h, 20 * s); rr(g, x - w / 2, y - h / 2, w, h, 20 * s); fs(g, o.color || GREEN, 4.6); MKD.text(g, 'GO', x, y + 6 * s, { px: Math.round(96 * s), weight: 900, color: '#FFFFFF', align: 'center', outline: 10 * s }); };
  // a picture with a paperclip (an image reference)
  MKD.picClip = function (g, x, y, s, o) {
    o = o || {}; const w = 250 * s, h = 190 * s; g.save(); g.translate(x, y); g.rotate(-0.06);
    shadow(g, -w / 2, -h / 2, w, h, 6 * s); rr(g, -w / 2, -h / 2, w, h, 6 * s); fs(g, PAPER, 4.6);
    g.save(); rr(g, -w / 2 + 16 * s, -h / 2 + 16 * s, w - 32 * s, h - 32 * s, 4 * s); g.clip();
    if (o.img && MK.img[o.img]) MK.drawImg(g, MK.img[o.img], -w / 2 + 16 * s, -h / 2 + 16 * s, w - 32 * s, h - 32 * s, 'cover');
    else { g.fillStyle = '#9FD0DE'; g.fillRect(-w, -h, 2 * w, 2 * h); g.beginPath(); g.moveTo(-w / 2, h / 2); g.lineTo(-w * 0.15, -h * 0.05); g.lineTo(w * 0.05, h * 0.2); g.lineTo(w * 0.25, -h * 0.02); g.lineTo(w / 2, h / 2); fs(g, '#5C8F5A', 3.4); g.beginPath(); g.arc(w * 0.22, -h * 0.22, 22 * s, 0, 7); fs(g, '#F2C14E', 3); }
    g.restore(); rr(g, -w / 2 + 16 * s, -h / 2 + 16 * s, w - 32 * s, h - 32 * s, 4 * s); fs(g, null, 3);
    g.beginPath(); g.moveTo(w * 0.28, -h / 2 + 40 * s); g.lineTo(w * 0.28, -h / 2 - 34 * s); g.arc(w * 0.34, -h / 2 - 34 * s, 6 * s * 1.0 + 4 * s, Math.PI, 0); g.lineTo(w * 0.40 , -h / 2 + 56 * s); g.arc(w * 0.335, -h / 2 + 56 * s, 6.5 * s, 0, Math.PI); g.lineTo(w * 0.27 + 0 , -h / 2 - 10 * s);
    g.lineWidth = 10 * s; g.strokeStyle = INK; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.lineWidth = 5 * s; g.strokeStyle = '#C9CED6'; g.stroke();
    g.restore();
  };
  // a code bracket in a round badge: "</>" drawn as strokes (free fixes, made in code)
  MKD.bracket = function (g, x, y, s, o) {
    o = o || {}; g.beginPath(); g.arc(x, y, 110 * s, 0, 7); fs(g, o.color || TEAL, 4.6);
    const st = (pts) => { g.beginPath(); g.moveTo(x + pts[0] * s, y + pts[1] * s); for (let i = 2; i < pts.length; i += 2) g.lineTo(x + pts[i] * s, y + pts[i + 1] * s); g.lineWidth = 26 * s; g.strokeStyle = INK; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.lineWidth = 15 * s; g.strokeStyle = '#FFFFFF'; g.stroke(); };
    st([-30, -44, -70, 0, -30, 44]); st([30, -44, 70, 0, 30, 44]); st([12, -52, -12, 52]);
  };
  // a note card (a folded paper slip) at (x, y), rotation o.rot; lines of marks only
  MKD.note = function (g, x, y, s, o) { o = o || {}; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s); shadow(g, -110, -70, 220, 140, 8); rr(g, -110, -70, 220, 140, 8); fs(g, o.color || '#FFF1B8', 4.6); for (let i = 0; i < 3; i++) line(g, -80, -30 + i * 30, 80 - (i === 2 ? 60 : 0), -30 + i * 30, 6, 'rgba(28,28,28,0.55)'); g.restore(); };
  // a bell (the House Ealdholt church bell)
  MKD.bell = function (g, x, y, s, o) { o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-60, 40); g.bezierCurveTo(-56, -10, -44, -64, 0, -66); g.bezierCurveTo(44, -64, 56, -10, 60, 40); g.lineTo(76, 58); g.lineTo(-76, 58); g.closePath(); fs(g, o.color || '#D9A441', 4.6); g.beginPath(); g.arc(0, 66, 14, 0, 7); fs(g, o.color || '#D9A441', 4); rr(g, -12, -84, 24, 22, 6); fs(g, o.color || '#D9A441', 4); g.restore(); };
  // a doorbell push (a small round button on a plate)
  MKD.doorbell = function (g, x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); rr(g, -40, -60, 80, 120, 16); fs(g, '#E8ECF2', 4.6); g.beginPath(); g.arc(0, 0, 24, 0, 7); fs(g, GOLD, 4); g.restore(); };
  // a music note (o.color)
  MKD.musicNote = function (g, x, y, s, o) { o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.ellipse(-22, 30, 26, 19, -0.4, 0, 7); fs(g, o.color || INK, 4); g.beginPath(); g.ellipse(48, 14, 26, 19, -0.4, 0, 7); fs(g, o.color || INK, 4); line(g, 2, 26, 2, -60, 8, INK); line(g, 72, 10, 72, -76, 8, INK); poly(g, [0, -64, 74, -82, 74, -58, 0, -40]); fs(g, o.color || INK, 4); g.restore(); };
  // an ear (Claude's ear model is earshot; the author's ear decides)
  MKD.ear = function (g, x, y, s, o) { o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-10, 70); g.bezierCurveTo(-60, 60, -62, -70, 6, -76); g.bezierCurveTo(66, -80, 70, -10, 30, 20); g.bezierCurveTo(10, 36, 22, 66, -10, 70); fs(g, o.color || '#F2C9A5', 4.6); g.beginPath(); g.moveTo(-8, 30); g.bezierCurveTo(-30, 10, -24, -40, 8, -42); g.bezierCurveTo(34, -42, 36, -12, 14, 0); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore(); };
  // a speaker icon with waves
  MKD.speaker = function (g, x, y, s, o) { o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); poly(g, [-60, -22, -30, -22, 4, -56, 4, 56, -30, 22, -60, 22]); fs(g, o.color || INK, 4); for (let i = 1; i <= (o.waves == null ? 2 : o.waves); i++) { g.beginPath(); g.arc(4, 0, 22 + i * 20, -0.8, 0.8); g.lineWidth = 8; g.strokeStyle = o.color || INK; g.lineCap = 'round'; g.stroke(); } g.restore(); };
  // an arrow from (x0, y0) to (x1, y1), bent by o.bend (px, sideways); ink outline, o.color fill
  MKD.arrow = function (g, x0, y0, x1, y1, o) {
    o = o || {}; const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, b = o.bend || 0;
    const cx = mx - dy / L * b, cy = my + dx / L * b, an = Math.atan2(y1 - cy, x1 - cx), hl = o.head || 34;
    const ex = x1 - Math.cos(an) * hl * 0.6, ey = y1 - Math.sin(an) * hl * 0.6;
    for (const [lw, col] of [[o.lw ? o.lw + 7 : 17, INK], [o.lw || 10, o.color || RED]]) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(cx, cy, ex, ey); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); }
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x1 - Math.cos(an - 0.5) * hl, y1 - Math.sin(an - 0.5) * hl); g.lineTo(x1 - Math.cos(an + 0.5) * hl, y1 - Math.sin(an + 0.5) * hl); g.closePath(); fs(g, o.color || RED, 4);
  };
  MKD.cross = function (g, x, y, r, o) { o = o || {}; for (const lw of [r * 0.36, r * 0.22]) { g.beginPath(); g.moveTo(x - r, y - r); g.lineTo(x + r, y + r); g.moveTo(x + r, y - r); g.lineTo(x - r, y + r); g.lineWidth = lw; g.strokeStyle = lw > r * 0.3 ? INK : (o.color || RED); g.lineCap = 'round'; g.stroke(); } };
  MKD.tick = function (g, x, y, r, o) { o = o || {}; for (const lw of [r * 0.36, r * 0.22]) { g.beginPath(); g.moveTo(x - r, y); g.lineTo(x - r * 0.3, y + r * 0.7); g.lineTo(x + r, y - r * 0.8); g.lineWidth = lw; g.strokeStyle = lw > r * 0.3 ? INK : (o.color || GREEN); g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); } };
  // a stamp landing on the author's chair's back (MK.chair's own stamp, its box sized to the word: MK.chair's box is 240 wide, so a
  // word longer than YES or NO overflows it). ch: MK.chair's anchors; k 0..1 (big and faint to its size, as MK.chair does).
  MKD.chairStamp = function (g, ch, text, k, o) {
    o = o || {}; if (!(k > 0)) return; k = clamp(k, 0, 1); const e = 1 - Math.pow(1 - k, 3), s = ch.s * (1 + 0.6 * (1 - e)), col = o.color || RED, px = o.px || 70;
    g.save(); g.font = '900 ' + px + 'px ' + FONT; const w = Math.max(240, g.measureText(text).width + 70); g.restore();
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(ch.back[0], ch.back[1]); g.rotate(o.rot == null ? -0.12 : o.rot); g.scale(s, s);
    rr(g, -w / 2, -50, w, 100, 16); g.fillStyle = 'rgba(255,255,255,0.9)'; g.fill(); g.lineWidth = 9; g.strokeStyle = col; g.stroke();
    MKD.text(g, text, 0, 4, { px, weight: 900, align: 'center', color: col }); g.restore();
  };
  MKD.pause = function (g, x, y, r, o) { o = o || {}; g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, o.color || 'rgba(255,255,255,0.92)', 4.6); rr(g, x - r * 0.36, y - r * 0.42, r * 0.24, r * 0.84, 4); fs(g, INK); rr(g, x + r * 0.12, y - r * 0.42, r * 0.24, r * 0.84, 4); fs(g, INK); };
  // a kit face in a round slot with its job on a chip under it: the film's cast of agents and reviewers (MK.agent)
  MKD.agent = (c, who, x, y, r, role, o) => MK.agent(c, who, x, y, r, role, o);

  // ------------------------------------------------------------ where my chapters start, chained
  // Each chapter's first phrase is searched after the previous chapter's start, so a phrase that also occurs in an earlier
  // chapter (new ones are being added before C17) can never move a sequence. Words chosen to survive a re-voice (no numbers,
  // no names Whisper spells two ways).
  const CH = { C17: [null, 'Mostly Claude listens'], C18: ['C17', 'The handbook has changed'], C19: ['C18', 'So where does it fall short'],
    C20: ['C19', 'What did it all cost'], C21: ['C20', 'tells the stories', 1] };   // C21: the word before (the author's name)
  MKD.START = {};
  MKD.chapter = function (id) {
    if (MKD.START[id] != null) return MKD.START[id];
    const [prev, phrase, back] = CH[id]; let t = FILM.W(phrase, { after: prev ? MKD.chapter(prev) : 0 });
    if (back) { const i = FILM.words.findIndex(w => w.t0 >= t - 1e-6); if (i > 0) t = FILM.words[i - back].t0; }
    return (MKD.START[id] = t);
  };

  // ------------------------------------------------------------ prose with lit spans
  // MKD.prose(g, text, x, y, w, o): wraps the words in w px at o.px (line height o.lh); o.spans [{from, to, color, k, label, strike}]
  // light word ranges (indices into the words) with a marker behind them, drawn in by k (0..1); a label chip under the span's
  // first line. Returns the word boxes.
  MKD.prose = function (g, text, x, y, w, o) {
    o = o || {}; const px = o.px || 60, lh = o.lh || px * 1.5, words = String(text).split(' ');
    g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + (o.mono ? MONO : FONT); const sp = g.measureText(' ').width;
    const boxes = []; let cx = x, cy = y;
    for (const wd of words) { const ww = g.measureText(wd).width; if (cx > x && cx + ww > x + w) { cx = x; cy += lh; } boxes.push({ w: wd, x: cx, y: cy, ww }); cx += ww + sp; }
    for (const s of o.spans || []) {
      const k = clamp(s.k == null ? 1 : s.k, 0, 1); if (k <= 0) continue;
      const bs = boxes.slice(s.from, s.to + 1); const rowsY = [...new Set(bs.map(b => b.y))];
      let total = 0; const rowsW = rowsY.map(ry => { const rb = bs.filter(b => b.y === ry); const x0 = rb[0].x - 10, x1 = rb[rb.length - 1].x + rb[rb.length - 1].ww + 10; total += x1 - x0; return [ry, x0, x1]; });
      let left = total * k;
      for (const [ry, x0, x1] of rowsW) { const ww = Math.min(x1 - x0, left); if (ww <= 0) break; rr(g, x0, ry - px * 0.62, ww, px * 1.24, 12); g.fillStyle = s.color || GOLD; g.globalAlpha = s.alpha == null ? 0.55 : s.alpha; g.fill(); g.globalAlpha = 1; left -= x1 - x0; }
    }
    g.textAlign = 'left'; g.textBaseline = 'middle';
    boxes.forEach((b, i) => { const sp2 = (o.spans || []).find(s => i >= s.from && i <= s.to && (s.k == null || s.k > 0)); g.fillStyle = sp2 && sp2.ink ? sp2.ink : (o.color || INK); g.globalAlpha = sp2 && sp2.fadeK != null ? 1 - 0.75 * sp2.fadeK : 1; g.fillText(b.w, b.x, b.y); g.globalAlpha = 1; });
    for (const s of o.spans || []) {
      const bs = boxes.slice(s.from, s.to + 1); if (!bs.length) continue;
      if (s.strike) { const k = clamp(s.strike, 0, 1); const x0 = bs[0].x - 6, x1 = bs[bs.length - 1].x + bs[bs.length - 1].ww + 6; line(g, x0, bs[0].y + 2, x0 + (x1 - x0) * k, bs[0].y + 2, 9, s.strikeColor || RED); }
      if (s.label && (s.k == null || s.k > 0.3)) { const fb = bs[0], lb = bs.filter(b => b.y === fb.y).pop(); const lx = (fb.x + lb.x + lb.ww) / 2; g.save(); g.globalAlpha = clamp(((s.k == null ? 1 : s.k) - 0.3) / 0.4, 0, 1); MK.chip(g, s.label, lx, fb.y + px * 0.62 + (s.labelPx || 36) * 0.95, { px: s.labelPx || 36, color: s.labelColor || s.chip || TEAL }); g.restore(); }
    }
    g.restore(); return boxes;
  };

  // ------------------------------------------------------------ the studio
  // The film's one studio (MK.studio: A's room with the desk and laptop (Claude), the earshot headphones, the author's empty chair
  // and the shelf with the merged films' thumbnails and the film can, on it since chapter 10). o.laptopScreen(g, x, y, w, h) draws
  // the laptop's screen, o.desk(g, A) draws on the desk, o.onChair(g, chair) on the chair, o.chair false leaves it out, o.chairS,
  // o.chairOpts MK.chair's options (name, tick, note, stamp), o.shelf false (or a function drawing on it), o.canLabel, o.book the handbook's
  // pages on the shelf (9 by default; false leaves it off), o.laptop false leaves the laptop off (a close shot of the shelf), o.deskW a
  // shorter desk and o.laptopX the laptop's centre (C20 makes room for the printer), o.dim (o.color,
  // the old plain wall, is no longer used: one room).
  // Returns MK.studio's anchors (A.laptop the screen rect, A.chair, A.can, A.shelf, A.hero).
  MKD.STUDIO = { deskY: MK.STUDIO.desk.y, laptop: [MK.STUDIO.laptop.cx, MK.STUDIO.desk.y], chair: [MK.STUDIO.chair.x, MK.STUDIO.chair.y], hero: [MK.STUDIO.hero.x, MK.STUDIO.hero.y],
    shelf: [MK.STUDIO.shelf.x, MK.STUDIO.shelf.y, MK.STUDIO.shelf.w] };
  MKD.studio = function (c, o) {
    o = o || {};
    return MK.studio(c, { wall: o.wall, shelf: o.shelf === false ? false : (typeof o.shelf === 'function' ? (g, S) => o.shelf(g, S.x, S.y, S.w) : true), shelfCan: o.shelf !== false && o.can !== false, canLabel: o.canLabel,
      book: o.shelf === false || o.book === false ? null : { pages: typeof o.book === 'number' ? o.book : 9 },
      desk: o.deskW ? { w: o.deskW } : true, laptop: o.laptop === false ? false : Object.assign({ sw: o.lw || 600, sh: o.lh || 375, screen: o.laptopScreen ? (q, r) => o.laptopScreen(q, r.x, r.y, r.w, r.h) : null }, o.laptopX ? { cx: o.laptopX } : {}),
      onDesk: o.desk ? (g, A) => o.desk(g, A) : null, chair: o.chair === false ? false : Object.assign({ s: o.chairS || 1.0 }, o.chairOpts || {}), onChair: o.onChair, dim: o.dim });
  };
  // the title lock-up (MK.titleLockup's type: capitals, the ink outline, WITH CLAUDE in yellow) set in three lines so it reads at 64 px
  // or more inside the end card's left third: HOW WE MAKE / FILMS / WITH CLAUDE, centred on x, the first baseline at y; s 1 = 132 px.
  // Returns the last line's baseline. (A three-line option for MK.titleLockup itself is asked for in design/FIXES_round3_c17_c21.md.)
  MKD.titleLines = function (g, x, y, s) {
    const px = 132 * s, lh = 156 * s * 0.92;
    MK.bigText(g, 'HOW WE MAKE', x, y, { px, color: '#FFFFFF' });
    MK.bigText(g, 'FILMS', x, y + lh, { px, color: '#FFFFFF' });
    MK.bigText(g, 'WITH CLAUDE', x, y + 2 * lh, { px, color: '#FFE08A' });
    return y + 2 * lh;
  };
  // the laptop screen's default: a small Claude Code window with a few rows
  MKD.miniTerm = function (g, sx, sy, sw, sh, rows, o) {
    o = o || {}; g.fillStyle = '#1F232B'; g.fillRect(sx, sy, sw, sh); g.fillStyle = '#343A45'; g.fillRect(sx, sy, sw, 44);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { g.beginPath(); g.arc(sx + 26 + i * 26, sy + 22, 8, 0, 7); g.fillStyle = cc; g.fill(); });
    MKD.text(g, 'Claude Code', sx + sw / 2, sy + 23, { px: 24, weight: 800, color: '#C9D1DC', align: 'center' });
    (rows || []).forEach((r, i) => MKD.text(g, r, sx + 24, sy + 76 + i * 38, { px: 26, weight: 600, mono: true, color: i === 0 ? GOLD : '#E8ECF2', maxW: sw - 48 }));
  };

  // ------------------------------------------------------------ data: The Weight of Heaven's LESSONS.md, the lesson titles (first words)
  MKD.lessons = ["An action needs its own time.", "A reference image fixes an object's scale and kind.", "The last shot gets squeezed.", "Wordless openings run long", "\"A slow drift\" alone gets a locked-off shot.", "The model chose its own reverse angle, and it worked.", "Name where the crowd is.", "Music slips in under \"No music\"", "No 1080p", "The author sees everything before anything is generated:", "An opening on a start frame holds long, every time.", "For scale, the reference beats the words (a second time).", "A face next to a page looks at the page.", "Wax confuses it.", "Two shots with the same framing merge.", "The last shot is still squeezed.", "Words alone do not direct.", "A block-out gives blocking, paths, timing, camera and cuts, …", "Keep the block-out clean and simple.", "Scale comes from people in the frame.", "Never re-open on the last shot of the previous sequence.", "Shorter generations.", "With a video reference the bill changes", "A clean block-out is obeyed.", "Sound is always on.", "The block-out is obeyed, so its physics must be right.", "The author's budget is limited: every generation must count.", "The block-out is staging, not motion", "Every block in the block-out must be mapped, and built in …", "Edit before paying for a pickup.", "Put a cut in front of independent reviewers before calling …", "Finish in this order:", "On a white film, whole-frame statistics mislead.", "In the mix, hierarchy is measured, not assumed.", "Tool notes for the next sound job.", "Check a delegated build within minutes, and build the …", "Run the cold-viewer test on every take before the author …", "Never attach the previs to a generation.", "Send the author's auteur prompt, not my own format.", "\"The story reads\" is not \"the picture is good\".", "The model takes its light from the plate.", "What makes Villeneuve's overcast exteriors look like cinema", "Look at the frames before citing the film.", "Images and the full auteur prompt hold the shots; the plate …", "A person described twice is drawn twice.", "Say where the sky is in every shot.", "A small static fault in a locked-off shot is an edit, not a …", "\"Mirror\" is an instruction.", "What a locked-off take lets the edit repair, free:", "A model's drone comes out with a ruler, not an equaliser.", "An opening-frame reference is obeyed, faults and all.", "\"A slab\" is a block; and with a ceiling in the frame, rock …", "A face running at the camera carries a disaster.", "A wrong event in a locked-off shot can be re-authored from …", "Never cut a new film out of an old mix.", "Check a join at the scale of a fault.", "Music does not wait for the picture.", "Removing a fault is not designing its absence.", "A struck bell needs its first second.", "Ask a panel before calling a mix done, and brief it with …", "A sound that passes alone can fail in company.", "Test a sound on its own world's layers when another world's …", "What enters beside a sound changes what it is.", "Hold a layer at its own ceiling.", "When every item fails a check, suspect the check.", "The local model makes textures better than voices.", "Quiet needs a floor.", "Check a cut-out along its whole edge, top included.", "In a round room an arch faces outward.", "Time lines from the model's own speech.", "Give the hard word to the listener.", "A voice paragraph describes a sound, not a habit.", "Words for ripples are not words for jewellery.", "A cue is something seen, not a second.", "Have a prompt reviewed cold before it is paid for.", "A checked package comes back as boarded.", "An off-screen line over a listener's back lands where it is …", "\"Trembling\" gives almost nothing.", "The model lays a drone under a scene whatever the prompt says", "A voice paragraph does not set pitch.", "Separate a person from a background by warmth, not by …", "The film's grade can be learned from the film.", "For a sound with a name, generate it; do not synthesize it.", "A short window of a sound is another sound.", "A listening model asked about a drone will find one.", "Join scenes through the image they share, not through black.", "A super goes on the picture that needs it.", "A first-frame reference is matched in look, not to the pixel.", "Check a fix against the take at full size, side by side, …", "Change a background without cutting the person out.", "Do not regrade faces on the strength of a match made …", "A slowed voice is another voice.", "\"Transition together\" meant a cut.", "A frame of an earlier take brings a set-up back.", "A listener's mouth stays shut when the prompt says whose …", "A pause asked for in words is taken at length.", "Two voices of one sex come back as one voice.", "\"It does not move\" is a measurement to make over the whole …", "A matte that is not on a real edge needs a wide soft edge, …", "Add the change, not the layer, and only its shapes.", "A shot made of two takes gets one clock and two plates.", "Before promising \"the other shots\", measure their cameras.", "The frames are studied before the board is drawn, for every …", "StillsLab from this container:", "A set-up frame is copied whole, whatever the prompt says to …", "A line laid over a silent man held.", "A line over the take's first frame starts at once.", "A figure \"beside the door\" goes into the doorway.", "An invented name can come back mispronounced.", "A shot that repeats an earlier one can simply go, and say …", "Open every environment reference at full size and list what …", "A \"Go\" given before the package is final does not cover …", "In a reel, the last shot pays for every overrun before it.", "With no one to speak, the model read the sound notes aloud.", "A reference cropped to what the shot needs comes back as …", "A half-second locked-off landscape can be made into a shot.", "Animals are the local sound model's weak place; a …", "A master reference makes a plain shot; a shot needs a plate …", "A plate made for the shot comes back as the shot, at once.", "Before calling a reel finished, ask two critics who have …", "A laid-in layer must travel; one that fades up or swells in …", "Editing mends exposure, length, fog, a root or a pair of …", "A fix leaves its own mark; have the fixed copy judged by …", "Put the thing that moves into the plate, from its sheet.", "With the subject already in the plate, ask the take only to …", "A sheet's own view can stand in for a far-off subject; and …", "Before removing what a critic calls a fault, open the …", "Look at what a mask or a tracker found before believing its …", "A line's length is counted, not guessed; and board, plan …", "A site of film frames is read one frame at a time.", "Three habits that failed more than once in one day.", "An image model fills every opening with a view, and puts …", "When colour cannot tell a figure from what is behind it, …", "A still landscape frame comes back still.", "People from plates held, first try; what came back larger …", "A made-up first frame replaces the author's references, and …", "From the approved references the take wore the film's light …", "A line cut from the script can leave the line that answers …", "The screenplay is not a shot list; cut what will look bad …", "A free stand-in of a different kind is not what was asked …", "A music montage in Arcane's sense is a scene designed for …", "Nothing from an earlier scene goes into a later one unless …", "\"A music montage\" meant the scenes at their own pace with …", "Two short sentences split by a turn of the head, in the …", "A change of light inside a shot can be had: name each …", "Several untried things in one long take is a bet of the …", "The faults the critics found were in my prompts, not only …", "A patch script and the build it feeds are one command …", "A locked wide can be held longer for nothing by motion …", "A grade through soft windows, set in stops, brings …", "Before re-cutting a scene, look through every take of it …", "A shot made to open on another's last frame still has to be …", "One critic's fix can be the next critic's fault; measure …", "Test the built file, not the script, and do not rebuild a …", "A held frame is mended by putting a made frame into the …", "A room-tone loop shorter than the scene will be heard.", "\"Before the knee folds\" was not early enough: a fall shows …", "A sound laid under a picture is tested like any other …", "Stretching makes a held tone of anything: right for the one …", "A new sound idea goes to the author as a second version, …", "A scene plays whole. The critics' \"free re-cut\" made a …", "When the author says they prefer \"the old version\", put it …", "The same five lines that a 25 s take lost came back word …", "An independent \"do not send\" before the author sees a …", "Of the things counted as untried, four held in one take: …", "\"No drone, no boom\" did not stop the model's drone or its …", "Music under talk is set by test, not by rule of thumb: far …", "A scene can be reached without anyone walking to it: open …", "The speaker on camera, when a take of him speaking exists.", "The untried thing, bought alone, cost $1.10 to learn; …", "A thing that something rests on must be told how tall it …", "Compare what came back with what was asked for left and …", "A take that is right up to a moment can be mended in the …", "A hand at rest beside a locked camera may be held about a …", "A watching model's verdict counts only where it tells the …", "Measure whether a light plays on a surface before carrying …", "Count the frames of a file after sound is added.", "Talk built from set-ups the model has already returned came …", "Measure which side each reference face is lit from before …", "\"Do the voices differ?\" asked freely is not a measurement.", "The model checks are paid for too, on the author's Gemini …", "Words can be checked here, free: a speech model runs in the …", "Name each shot's composition in its package.", "I bundled the untried thing into the long take again, with …", "\"The view of @Image N\" must be written from the image, not …", "A trimmed line can leave a later line with a word nobody …", "A set-up that lost its words as the last shot of a long …", "Saying what is heard, instead of \"no drone\", did not remove …", "Eight phrases bought as two takes of four came back whole, …", "Check the finished mix with the speech model, not only the …", "Know where the music ends before the scenes that need it …", "Measure a piece of music's key before building on the key …", "When the small speech model hears a word differently in the …", "The author names the route; the package's route is a proposal.", "The model keeps its own clock at a cut.", "A prop sheet is cropped to one view before it is attached, …", "Count what an approved reference shows before a line …", "Words of the lines hide in the template.", "An animatic for a scene of returned set-ups is made from …", "The account's balance is not the tally.", "The same model on another service took the same prompt and …", "A quote is not the charge until a take has shown it.", "A hand that takes a thing away forgave what a hand that …", "Both talk takes came back word for word on the new route, …", "A row cut off by the edge of its reference came back whole.", "Naming a lamp's light brought a lamp, and not the film's.", "The balance is a poor meter: it runs above the quote and …", "After a restart, look before sending.", "A new model does not retire the lessons about method.", "A sheet's views can be two different ships.", "An action's time is counted in frames.", "A still for the camera made the ship real at the first try.", "The state a reference shows wins over the words, capitals …", "Asked to change one thing in a still, the image model …", "Between two frames with the same sky, the sky cannot be …", "MAGI-2, given a first and a last frame that differ in one …", "MAGI-2 returns 25 frames a second and its own size.", "A take run between two frames with the same sky has a dead …", "Thin things left in a moving plate leave a sliding ghost.", "Measure a cloud's travel by finding its shapes again, not …", "\"Reference mode\" does not mean the raw sheets.", "A first frame without a last frame holds the picture and …", "Asked to level two ships, the image model levelled them and …", "From one first frame and no last frame, MAGI-2 moved the …", "The join the author asked about needed the join shot, not …", "Asked \"can you fix it in the edit\", answer shot by shot: …", "To cut a rigid thing out of a moving shot, hold the picture …", "A ship that comes down shows less of its underside: one …", "A match on the plain picture follows the cloud, not the …", "Fill sky along its bands, from as near as possible, and …", "Paint only what is ship.", "Grain borrowed with its columns shuffled is not grain.", "When one fault is found in a take, look for its twin.", "A reference picture carries one job, and whatever else it …", "The smallest thing that can be recognised sets the scale of …", "The edit mode did one thing at a time; asked for four it …", "A paid edit that fails still pays for a cut-out.", "Look at the mend at four times size before it is shown, …", "Haze is how far away looks, and it is a grade.", "The balance moves by more than the quotes and when nothing …", "From a first frame with two people near the camera, MAGI-2 …", "What the reviewer asked for in the action's wording is what …", "A first frame is checked for what the action will do to it, …", "To move a thin thing in a still: take a clean copy of it …", "MAGI-2 gives about twice the movement asked, early.", "People near the camera, from behind, do what a far crowd …", "A light that must flash on cue is laid in afterwards, not …", "Cut a thing out by its outline, not by its brightness.", "A hole in a sky is filled as one surface that meets the …", "A ship at the camera's own height sits on the horizon, and …", "When the balance has moved and nothing was sent, look at …", "MAGI-2 keeps clock times in order but not to the second, …", "Lay a spiky sound by its peak, or tame it first; and close …", "Ask the ear model what it hears before asking it to choose.", "No local model here gives a chalk stroke the ear model can …", "Time an action by the frames in which it happens, looked …", "Told that a wheel is forty feet and that hands are on its …", "A handover written from memory is checked against the …", "People straining at a thing that must stay still: write …", "MAGI-2 does not always open exactly on the still.", "Design a turn so that twice as much is still right.", "The service's answer to a submission is not the record of …", "Cut a place reference at the size the place will have in …", "A crop is looked at before it is attached, whoever chose it.", "A new voice wants two spare seconds.", "Asked for a back half-turned and a head over the shoulder, …", "\"Planted\" was a slow creep on this take.", "Lesson 263 again, within the hour: what is behind a head is …", "A dim face is put beside the bright thing, not in front of it.", "Tie the camera to something in the picture and it holds.", "A speech model's pass over a whole scene can invent a …", "A frame can pass every measurement and be a toy.", "Watch the take at speed before describing it; a measurement …", "A template drifts one hollow section at a time."];
  window.MKD = MKD;
})();
