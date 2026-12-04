/* Owner J's helpers (V01, chapter 27 "Teach Claude a style from a video"), under the namespace MKJ.
   Drawn in the kit's look (flat fills, an even ink outline, Nunito), on the shared primitives of film/mk.js (MK.rr, MK.fs,
   MK.line, MK.text). Nothing here shows a reference: the frames are blank by design, stamped with the times the handbook's
   contact_sheet.py prints; the frames of other people's films are frosted, with a padlock.
     MKJ.TIMES                          the sixteen labels contact_sheet.py prints for a 45.0 s video, --n 16
     MKJ.blank(g, x, y, w, h, o)        one blank frame (no picture): o.stamp (yellow, as the script prints it), o.px, o.lit, o.k
     MKJ.sheet(g, x, y, w, o)           a page of 16 blank frames, 4 x 4 on a dark ground: o.n (cells shown), o.stamps (stamped), o.lit
     MKJ.fileCard(g, cx, cy, s, o)      the video file: a grey card with a play disc (no picture); o.label, o.a, o.rot
     MKJ.cloud(g, cx, cy, w, h, o)      a cloud (the cloud machine's outline)
     MKJ.linkChip(g, x, y, text, o)     a link chip with a chain glyph (no logo)
     MKJ.wave(g, x, y, w, h, o)         a drawn waveform (a diagram, seeded): o.reveal, o.color, o.ticks (word ticks under it)
     MKJ.swatch(g, x, y, r, color, k)   a colour swatch: empty (dashed) at k 0, filled at k 1
     MKJ.dropper(g, x, y, s, o)         an eyedropper, its tip at (x, y); o.drop (the colour in its tube)
     MKJ.strip(g, x, y, w, h, n, o)     a strip of n blank frames between sprocket rows; o.cuts (0..1 the cut marks)
     MKJ.frameCard(g, cx, cy, w, h, o)  a frame from someone else's film: a film-strip edge round a frosted blank with a padlock
     MKJ.page(g, x, y, w, h, o)         a written page: a title band, rows {text, tag, tagK, k, strike, tick, lit, px}; returns rows
     MKJ.thread(g, x0, y0, x1, y1, k)   a pinned thread from a tag to a frame, drawn to k
     MKJ.box(g, x, y, w, h, o)          a machine box with a slot (the repository, the image generator): o.icon, o.label, o.bar
     MKJ.drawer(g, x, y, w, h, o)       a drawer cabinet: o.open (the top drawer out), o.label on its plate
     MKJ.painting(g, x, y, w, h, o)     a soft golden-hour painting, drawn (no outline inside it), in a cream print frame
     MKJ.glow(g, x, y, w, h, k)         a warm halo round a rect
     MKJ.lapCam()                       the camera that puts chapter 1's desk laptop on the 960 x 540 rect at (650, 244) (C01's) */
window.MKJ = window.MKJ || {};
(function () {
  'use strict';
  const MKJ = window.MKJ;
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const RED = '#D9443B', GREEN = '#5BAA62', GOLD = '#FFE08A', GREY = '#6A7180', SLATE = '#2B3038', STAMP = '#FFE600';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKJ.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, RED, GREEN, GOLD, GREY, SLATE, STAMP, AIFILM: '#3E9C72', COOL: '#E4ECF1', WALL: '#F5E2C2' };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, u) => a + (b - a) * u, eo = u => 1 - Math.pow(1 - clamp(u, 0, 1), 3);
  const rr = (g, x, y, w, h, r) => MK.rr(g, x, y, w, h, r), fs = (g, f, lw) => MK.fs(g, f, lw), line = (g, a, b, c, d, lw, col) => MK.line(g, a, b, c, d, lw, col);
  const text = (g, s, x, y, o) => MK.text(g, s, x, y, o);
  function shadow(g, x, y, w, h, r, a) { rr(g, x + 10, y + 12, w, h, r); g.fillStyle = `rgba(28,28,28,${a == null ? 0.18 : a})`; g.fill(); }
  MKJ.shadow = shadow; MKJ.clamp = clamp; MKJ.eo = eo;

  // the sixteen labels contact_sheet.py prints for a 45.0 s video, --n 16: f'{int(t//60)}:{t%60:05.2f}', t = d * (i + 0.5) / n
  MKJ.TIMES = ['0:01.41', '0:04.22', '0:07.03', '0:09.84', '0:12.66', '0:15.47', '0:18.28', '0:21.09', '0:23.91', '0:26.72', '0:29.53', '0:32.34', '0:35.16', '0:37.97', '0:40.78', '0:43.59'];

  // a slide-and-fade in at t0 (from dx, dy), drawn by fn
  MKJ.slideIn = function (g, t, t0, dx, dy, fn, d) { if (t < t0) return false; const k = eo((t - t0) / (d || 0.45)); g.save(); g.globalAlpha *= clamp(k * 1.8, 0, 1); g.translate((1 - k) * dx, (1 - k) * dy); fn(k); g.restore(); return true; };

  // ------------------------------------------------------------ the blank frames
  MKJ.blank = function (g, x, y, w, h, o) {
    o = o || {}; const k = o.k == null ? 1 : clamp(o.k, 0, 1); if (k <= 0) return;
    g.save(); g.globalAlpha *= clamp(k * 2.5, 0, 1);
    if (k < 1) { const s = 0.75 + 0.25 * eo(k); g.translate(x + w / 2, y + h / 2); g.scale(s, s); g.translate(-x - w / 2, -y - h / 2); }
    g.fillStyle = o.fill || '#454D5A'; g.fillRect(x, y, w, h);
    // no picture: a soft lighter middle and a faint horizon, so it reads as a frame of a film and nothing in it
    const gr = g.createRadialGradient(x + w / 2, y + h * 0.55, 4, x + w / 2, y + h * 0.55, w * 0.62); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(x, y, w, h);
    g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(x, y + h * 0.62, w, h * 0.38);
    g.lineWidth = 2.4; g.strokeStyle = INK; g.strokeRect(x, y, w, h);
    if (o.lit) { g.lineWidth = 7; g.strokeStyle = ORANGE; g.strokeRect(x + 3.5, y + 3.5, w - 7, h - 7); }
    if (o.stamp && (o.stampK == null || o.stampK > 0)) {   // the time, top left, yellow, as the script draws it
      g.save(); g.globalAlpha *= o.stampK == null ? 1 : clamp(o.stampK * 3, 0, 1);
      text(g, o.stamp, x + 12, y + 10, { px: o.px || 48, mono: true, w: 700, color: STAMP, base: 'top', maxW: w - 20 }); g.restore();
    }
    g.restore();
  };
  // a page of 16 blank frames (4 x 4, 16:9 cells) on the sheet's dark ground; returns the cells [{x, y, w, h}]
  MKJ.sheet = function (g, x, y, w, o) {
    o = o || {}; const cols = 4, rows = 4, gap = o.gap == null ? 6 : o.gap, cw = (w - gap * (cols + 1)) / cols, ch = cw * 9 / 16, h = rows * ch + gap * (rows + 1);
    const n = o.n == null ? 16 : o.n, st = o.stamps == null ? 16 : o.stamps, times = o.times || MKJ.TIMES, cells = [];
    g.save();
    // the ground comes in with the frames, a row at a time (never a black block before them)
    const ga = o.n == null ? 1 : clamp(o.n * 1.5, 0, 1), gh = o.n == null ? h : Math.min(h, gap + clamp(o.n / 4 + 0.75, 1, 4) * (ch + gap));
    if (o.ground !== false && ga > 0) { g.save(); g.globalAlpha *= ga; shadow(g, x, y, w, gh, 10, 0.2); rr(g, x, y, w, gh, 10); fs(g, '#16181D', 4.6); g.restore(); }
    for (let i = 0; i < 16; i++) {
      const cx = x + gap + (i % cols) * (cw + gap), cy = y + gap + Math.floor(i / cols) * (ch + gap); cells.push({ x: cx, y: cy, w: cw, h: ch });
      const k = clamp(n - i, 0, 1); if (k <= 0) continue;
      MKJ.blank(g, cx, cy, cw, ch, { k, stamp: times[i], stampK: clamp(st - i, 0, 1), px: o.px, lit: o.lit && o.lit.includes(i) });
    }
    g.restore(); return { x, y, w, h, cells };
  };
  MKJ.sheetH = w => { const gap = 6, cw = (w - gap * 5) / 4; return 4 * cw * 9 / 16 + gap * 5; };

  // ------------------------------------------------------------ the file, the cloud, the link
  MKJ.fileCard = function (g, cx, cy, s, o) {
    o = o || {}; const a = o.a == null ? 1 : o.a; if (a <= 0) return; const W = 300, H = 200;
    g.save(); g.globalAlpha *= a; g.translate(cx, cy); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    shadow(g, -W / 2, -H / 2, W, H, 22, 0.2); rr(g, -W / 2, -H / 2, W, H, 22); fs(g, '#8E96A3', 4.6);
    rr(g, -W / 2 + 16, -H / 2 + 16, W - 32, H - 32, 12); fs(g, '#A9B0BB', 0);   // a picture area, empty
    g.beginPath(); g.arc(0, 0, 52, 0, 7); fs(g, '#FFFFFF', 4.6);
    g.beginPath(); g.moveTo(-16, -26); g.lineTo(28, 0); g.lineTo(-16, 26); g.closePath(); fs(g, INK, 0);
    // the corner fold of a file
    g.beginPath(); g.moveTo(W / 2 - 46, -H / 2); g.lineTo(W / 2, -H / 2 + 46); g.lineTo(W / 2 - 46, -H / 2 + 46); g.closePath(); fs(g, '#C9CED6', 3.4);
    if (o.label) text(g, o.label, 0, H / 2 + 52, { px: o.px || 48, mono: true, w: 700, align: 'center', color: o.labelColor || INK });
    g.restore();
  };
  MKJ.cloud = function (g, cx, cy, w, h, o) {
    o = o || {}; const puffs = [[-0.34, 0.12, 0.25], [-0.13, -0.12, 0.32], [0.16, -0.18, 0.3], [0.36, 0.06, 0.24], [0, 0.2, 0.3], [-0.42, 0.28, 0.14], [0.44, 0.3, 0.14]];
    const P = puffs.map(([dx, dy, r]) => [cx + dx * w, cy + dy * h, r * Math.min(w, h * 1.6)]);
    const base = () => { g.beginPath(); for (const [x, y, r] of P) { g.moveTo(x + r, y); g.arc(x, y, r, 0, 7); } g.rect(cx - w * 0.44, cy + h * 0.05, w * 0.88, h * 0.4); };
    g.save(); g.translate(10, 14); base(); g.fillStyle = 'rgba(28,28,28,0.14)'; g.fill(); g.restore();
    base(); g.lineWidth = 10; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); base(); g.fillStyle = o.fill || '#FFFFFF'; g.fill();
  };
  MKJ.linkChip = function (g, x, y, label, o) {
    o = o || {}; const px = o.px || 48; g.save(); g.font = `800 ${px}px ${FONT}`; const tw = g.measureText(label).width, w = tw + px * 2.6, h = px * 1.6, x0 = x - w / 2;
    rr(g, x0, y - h / 2, w, h, h / 2); fs(g, o.color || '#E46F5E', 3.4);
    // the chain glyph: two links
    g.save(); g.translate(x0 + px * 0.95, y); g.rotate(-0.7); g.lineWidth = px * 0.13; g.strokeStyle = '#FFFFFF';
    rr(g, -px * 0.52, -px * 0.17, px * 0.6, px * 0.34, px * 0.17); g.stroke(); rr(g, -px * 0.08, -px * 0.17, px * 0.6, px * 0.34, px * 0.17); g.stroke(); g.restore();
    text(g, label, x0 + px * 1.75, y + 2, { px, w: 800, color: '#FFFFFF' });
    g.restore(); return { x: x0, w, h };
  };

  // ------------------------------------------------------------ the three layers: frames, sound, colour
  MKJ.strip = function (g, x, y, w, h, n, o) {
    o = o || {}; const band = h * 0.16, fh = h - 2 * band, gap = 14, fw = (w - gap * (n + 1)) / n, cells = [];
    rr(g, x, y, w, h, 10); fs(g, '#1A1C22', 4.6);
    for (const yy of [y + band * 0.5, y + h - band * 0.5]) for (let sx = x + 18; sx < x + w - 20; sx += 34) { rr(g, sx, yy - band * 0.22, 16, band * 0.44, 3); fs(g, '#E8ECF2', 0); }
    for (let i = 0; i < n; i++) { const fx = x + gap + i * (fw + gap); cells.push({ x: fx, y: y + band, w: fw, h: fh }); MKJ.blank(g, fx, y + band, fw, fh, { fill: '#4A5260', k: o.k == null ? 1 : clamp(o.k * n - i, 0, 1) }); }
    // the cut marks between frames (counted): a red tick at each join
    if (o.cuts > 0) for (let i = 1; i < n; i++) { const u = clamp(o.cuts * (n - 1) - (i - 1), 0, 1); if (u <= 0) continue; const cx = x + i * (fw + gap) + gap / 2;
      g.save(); g.globalAlpha *= clamp(u * 3, 0, 1); line(g, cx, y - 18 + (1 - eo(u)) * -20, cx, y + h + 18, 9, INK); line(g, cx, y - 18 + (1 - eo(u)) * -20, cx, y + h + 18, 5, RED); g.restore(); }
    return cells;
  };
  // a drawn waveform: a speech-like envelope from seeded noise (a diagram of a soundtrack, not anyone's sound)
  MKJ.wave = function (g, x, y, w, h, o) {
    o = o || {}; const n = o.n || 96, bw = w / n, rev = o.reveal == null ? 1 : o.reveal, seed = o.seed || 7;
    g.save(); g.beginPath(); g.rect(x - 4, y - h / 2 - 4, w * rev + 8, h + 8); g.clip();
    g.fillStyle = o.color || '#4E8FCF';
    for (let i = 0; i < n; i++) {
      const env = 0.25 + 0.75 * Math.pow(FILM.noise1(i * 0.11, seed), 1.4), gapK = FILM.noise1(i * 0.07, seed + 5) > 0.72 ? 0.12 : 1;   // phrases and pauses
      const v = Math.max(0.05, env * gapK * (0.45 + 0.55 * FILM.noise1(i * 0.9, seed + 2))) * h / 2;
      g.fillRect(x + i * bw + bw * 0.18, y - v, bw * 0.64, v * 2);
    }
    g.fillRect(x, y - 1.5, w * rev, 3);
    g.restore();
    if (o.ticks > 0) {   // the words, timed: a tick under each phrase start
      const N = 14; for (let i = 0; i < N; i++) { const u = clamp(o.ticks * N - i, 0, 1); if (u <= 0) continue; const tx = x + (i + 0.5) * w / N;
        g.save(); g.globalAlpha *= clamp(u * 3, 0, 1); line(g, tx, y + h / 2 + 12, tx, y + h / 2 + 12 + 30 * eo(u), 7, INK); line(g, tx, y + h / 2 + 12, tx, y + h / 2 + 12 + 30 * eo(u), 3.5, GOLD); g.restore(); }
    }
  };
  MKJ.swatch = function (g, x, y, r, color, k) {
    k = clamp(k || 0, 0, 1);
    g.save(); g.setLineDash([12, 10]); rr(g, x - r, y - r, 2 * r, 2 * r, r * 0.3); g.fillStyle = 'rgba(255,255,255,0.55)'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#9AA3B2'; g.stroke(); g.restore();
    if (k > 0) { const s = 0.4 + 0.6 * eo(k) + Math.sin(k * Math.PI) * 0.08; g.save(); g.translate(x, y); g.scale(s, s); rr(g, -r, -r, 2 * r, 2 * r, r * 0.3); fs(g, color, 4.6); g.restore(); }
  };
  // an eyedropper, its tip at (x, y), leaning right; o.drop a colour in its glass, o.s scale
  MKJ.dropper = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.rotate(o.rot == null ? 0.65 : o.rot); g.scale(s, s);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(-9, -40); g.lineTo(9, -40); g.closePath(); fs(g, '#D8E4EA', 3.4);
    rr(g, -16, -150, 32, 112, 10); fs(g, '#E8F1F4', 4);
    if (o.drop) { rr(g, -12, -84, 24, 42, 6); fs(g, o.drop, 0); }
    rr(g, -24, -170, 48, 26, 8); fs(g, '#7D8590', 4);
    g.beginPath(); g.ellipse(0, -212, 26, 44, 0, 0, 7); fs(g, '#2D3340', 4.6);
    g.restore();
  };

  // ------------------------------------------------------------ frames from other people's films: never shown
  MKJ.frameCard = function (g, cx, cy, w, h, o) {
    o = o || {}; const a = o.a == null ? 1 : o.a; if (a <= 0) return;
    g.save(); g.globalAlpha *= a; g.translate(cx, cy); if (o.rot) g.rotate(o.rot); const x = -w / 2, y = -h / 2, band = h * 0.17;
    shadow(g, x, y, w, h, 10, 0.2); rr(g, x, y, w, h, 10); fs(g, '#1A1C22', 4.6);
    for (const yy of [y + band * 0.5, y + h - band * 0.5]) for (let sx = x + 16; sx < x + w - 18; sx += 30) { rr(g, sx, yy - band * 0.22, 14, band * 0.44, 3); fs(g, '#E8ECF2', 0); }
    const ix = x + 14, iy = y + band, iw = w - 28, ih = h - 2 * band;
    rr(g, ix, iy, iw, ih, 6); fs(g, '#E4E9EF', 2.4);
    const gr = g.createLinearGradient(ix, iy, ix + iw, iy + ih); gr.addColorStop(0, 'rgba(255,255,255,0.85)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(255,255,255,0.7)');
    g.fillStyle = gr; g.fillRect(ix, iy, iw, ih);
    MK.padlock(g, 0, 8 * ih / 140, ih / 300, 1);
    g.restore();
  };

  // ------------------------------------------------------------ the written page
  // rows: {text, tag, tagK (0..1), k (0..1 shown), strike (0..1 a red line through it), tick (0..1), lit, px, color}
  MKJ.page = function (g, x, y, w, h, o) {
    o = o || {}; const rows = o.rows || [], bh = o.title ? 96 : 0, rh = o.rowH || 96, px0 = o.px || 52, out = [];
    shadow(g, x, y, w, h, 18, 0.2); rr(g, x, y, w, h, 18); fs(g, '#FFFDF6', 4.6);
    for (let ly = y + bh + 30 + rh - 14; ly < y + h - 10; ly += rh) line(g, x + 30, ly, x + w - 30, ly, 2, 'rgba(58,133,148,0.16)');   // ruled lines
    if (o.title) { g.save(); rr(g, x, y, w, bh, 18); g.clip(); g.fillStyle = o.band || TEAL; g.fillRect(x, y, w, bh); g.restore(); line(g, x, y + bh, x + w, y + bh, 3.4);
      text(g, o.title, x + 36, y + bh / 2 + 2, { px: 50, w: 900, color: '#FFFFFF', maxW: w - 72 }); }
    rows.forEach((r, i) => {
      const ry = y + bh + 30 + i * rh, cy = ry + rh / 2 - 10, k = r.k == null ? 1 : clamp(r.k, 0, 1), px = r.px || px0;
      const R = { x: x + 40, y: ry, cy, h: rh, tw: 0 }; out.push(R); if (k <= 0) return;
      g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); const dx = (1 - eo(k)) * -40;
      if (r.lit) { rr(g, x + 22, ry + 4, w - 44, rh - 26, 12); g.fillStyle = r.litFill || '#FFE3B8'; g.fill(); g.lineWidth = 3.4; g.strokeStyle = ORANGE; g.stroke(); }
      R.tw = text(g, r.text, x + 40 + dx, cy, { px, w: r.lit ? 900 : 800, color: r.color || '#2D3340', mono: r.mono, maxW: w - 80 - (r.tag ? 190 : 0) - (r.tick != null ? 70 : 0) });
      if (r.strike > 0) { const s = eo(r.strike), x0 = x + 30, x1 = x + 50 + R.tw; g.save(); g.lineCap = 'round';
        g.beginPath(); g.moveTo(x0, cy + 4); g.lineTo(lerp(x0, x1, s), cy - 2 + 6 * Math.sin(s * 3)); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = RED; g.stroke(); g.restore(); }
      if (r.tick > 0) MKA.tick(g, x + w - 70, cy, 1.1, r.tick);
      if (r.tag && (r.tagK == null || r.tagK > 0)) {   // the frame it is pinned to
        const tk = r.tagK == null ? 1 : clamp(r.tagK, 0, 1); g.save(); g.globalAlpha *= clamp(tk * 3, 0, 1);
        g.font = `800 48px ${MONO}`; const cw = g.measureText(r.tag).width + 40, cx = x + w - 40 - cw;
        rr(g, cx, cy - 36, cw, 72, 14); fs(g, ORANGE, 3.4); text(g, r.tag, cx + cw / 2, cy + 2, { px: 48, mono: true, w: 800, align: 'center', color: '#FFFFFF' });
        R.tag = { x: cx, y: cy - 36, w: cw, h: 72, rx: cx + cw, cy }; g.restore();
      }
      g.restore();
    });
    return out;
  };
  // a pinned thread: a curve from (x0, y0) to (x1, y1) drawn to k, a pin at its end
  MKJ.thread = function (g, x0, y0, x1, y1, k, o) {
    o = o || {}; if (!(k > 0)) return; const u = eo(k), mx = (x0 + x1) / 2, my = Math.max(y0, y1) + (o.sag == null ? 40 : o.sag);
    const N = 30, pts = []; for (let i = 0; i <= N * u; i++) { const s = i / N; pts.push([(1 - s) * (1 - s) * x0 + 2 * (1 - s) * s * mx + s * s * x1, (1 - s) * (1 - s) * y0 + 2 * (1 - s) * s * my + s * s * y1]); }
    if (pts.length < 2) return;
    for (const [lw, col] of [[9, INK], [4.5, o.color || ORANGE]]) { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
    if (k >= 1) { g.beginPath(); g.arc(x1, y1, 13, 0, 7); fs(g, o.pin || RED, 3.4); }
  };

  // ------------------------------------------------------------ the repository, the generator, the drawer
  // a box with a slot on its left side; o.icon(g, cx, cy) draws its face; o.label (a chip under it, 48 px); o.bar 0..1 a barrier
  // swings down across the slot; o.color
  MKJ.box = function (g, x, y, w, h, o) {
    o = o || {}; shadow(g, x, y, w, h, 22, 0.2); rr(g, x, y, w, h, 22); fs(g, o.color || '#6E7C8F', 4.6);
    rr(g, x + 18, y + 18, w - 36, h - 36, 14); fs(g, o.face || '#5B6878', 3.4);
    const sy = y + h * 0.5; rr(g, x - 16, sy - 70, 30, 140, 8); fs(g, '#16181D', 3.4);   // the slot
    if (o.icon) o.icon(g, x + w / 2 + 6, y + h / 2);
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + 56, { px: 48, color: o.labelColor || '#44506A' });
    if (o.bar > 0) {   // a striped boom arm, hinged above the slot, swinging down across it
      // up and to the left when open (k 0); swung down the outside, round the left, to lie across the slot (k 1)
      const k = eo(o.bar), px = x - 40, py = sy - 150, ang = lerp(-Math.PI / 2 - 0.35, Math.atan2(150, 40) - 2 * Math.PI, k);
      g.save(); g.translate(px, py); g.rotate(ang); const L = 260, T = 34;
      rr(g, -10, -T / 2, L, T, 10); fs(g, '#FFFFFF', 4.6); g.save(); rr(g, -10, -T / 2, L, T, 10); g.clip();
      for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(i * 44, -T); g.lineTo(i * 44 + 22, -T); g.lineTo(i * 44 + 2, T); g.lineTo(i * 44 - 20, T); g.closePath(); g.fillStyle = RED; g.fill(); }
      g.restore(); rr(g, -10, -T / 2, L, T, 10); fs(g, null, 4.6); g.restore();
      g.beginPath(); g.arc(px, py, 20, 0, 7); fs(g, '#4A515C', 4);
    }
  };
  MKJ.drawer = function (g, x, y, w, h, o) {
    o = o || {}; const op = clamp(o.open || 0, 0, 1), dh = h * 0.46;
    shadow(g, x, y, w, h, 12, 0.2); rr(g, x, y, w, h, 12); fs(g, '#8E96A0', 4.6);
    rr(g, x + 16, y + h - dh - 16, w - 32, dh, 8); fs(g, '#A9B0B8', 3.4);   // the lower drawer, shut
    // the top drawer slides out toward us (down and a little bigger)
    const oy = op * dh * 0.55, s = 1 + op * 0.06, tx = x + 16 - (w - 32) * (s - 1) / 2, tw = (w - 32) * s;
    if (op > 0) { rr(g, tx + 10, y + 16 + oy - dh * 0.4 * op, tw - 20, dh * 0.4 * op + 10, 4); fs(g, '#3D434D', 3.4); }
    rr(g, tx, y + 16 + oy, tw, dh, 8); fs(g, '#BFC5CC', 4);
    rr(g, x + w / 2 - 60, y + 16 + oy + dh * 0.55, 120, 22, 10); fs(g, '#6E7680', 3);
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + 56, { px: 48, color: o.labelColor || '#44506A' });
    return { slot: [x + w / 2, y + 16 + oy] };
  };
  // the golden-hour painting: soft, warm, low contrast, no outlines inside the frame (drawn here; nothing a generator made)
  MKJ.painting = function (g, x, y, w, h, o) {
    o = o || {}; const b = 16;
    shadow(g, x - b, y - b, w + 2 * b, h + 2 * b, 8, 0.2); rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 8); fs(g, '#F3E3C8', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    const sky = g.createLinearGradient(0, y, 0, y + h); sky.addColorStop(0, '#F3D9B1'); sky.addColorStop(0.55, '#F2C394'); sky.addColorStop(1, '#E7B48E'); g.fillStyle = sky; g.fillRect(x, y, w, h);
    const sx = x + w * 0.64, sy = y + h * 0.52, sun = g.createRadialGradient(sx, sy, 6, sx, sy, w * 0.36); sun.addColorStop(0, 'rgba(255,244,214,0.95)'); sun.addColorStop(0.18, 'rgba(255,236,196,0.75)'); sun.addColorStop(1, 'rgba(255,236,196,0)');
    g.fillStyle = sun; g.fillRect(x, y, w, h);
    const hill = (yy, amp, col, ph) => { g.beginPath(); g.moveTo(x, y + h); for (let i = 0; i <= 40; i++) { const u = i / 40; g.lineTo(x + u * w, y + h * yy - amp * h * (0.5 + 0.5 * Math.sin(u * 5.2 + ph))); } g.lineTo(x + w, y + h); g.closePath(); g.fillStyle = col; g.fill(); };
    hill(0.66, 0.07, 'rgba(214,170,150,0.85)', 0.6); hill(0.76, 0.06, 'rgba(196,160,140,0.9)', 2.1); hill(0.88, 0.05, 'rgba(178,146,128,0.95)', 4.0);
    const haze = g.createLinearGradient(0, y + h * 0.45, 0, y + h); haze.addColorStop(0, 'rgba(255,236,210,0.35)'); haze.addColorStop(1, 'rgba(255,236,210,0)'); g.fillStyle = haze; g.fillRect(x, y, w, h);
    g.restore(); g.lineWidth = 2.6; g.strokeStyle = INK; g.strokeRect(x, y, w, h);
  };
  // a warm halo round the rect (outside it only, so what it lights keeps its colours)
  MKJ.glow = function (g, x, y, w, h, k, o) {
    if (!(k > 0)) return; o = o || {}; const r = o.r || 70; g.save(); g.globalAlpha *= clamp(k, 0, 1);
    g.beginPath(); g.rect(x - 4 * r, y - 4 * r, w + 8 * r, h + 8 * r); g.rect(x, y, w, h); g.clip('evenodd');
    for (let i = 4; i >= 1; i--) { rr(g, x - r * i / 4, y - r * i / 4, w + r * i / 2, h + r * i / 2, 20 + r * i / 4); g.fillStyle = 'rgba(255,206,90,0.2)'; g.fill(); }
    rr(g, x - 8, y - 8, w + 16, h + 16, 14); g.lineWidth = 8; g.strokeStyle = 'rgba(255,224,138,0.95)'; g.stroke();
    g.restore();
  };
  // a warm round halo (the headphones)
  MKJ.halo = function (g, x, y, r, k) {
    if (!(k > 0)) return; g.save(); g.globalAlpha *= clamp(k, 0, 1);
    const gr = g.createRadialGradient(x, y, r * 0.35, x, y, r); gr.addColorStop(0, 'rgba(255,214,110,0.55)'); gr.addColorStop(1, 'rgba(255,214,110,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.restore();
  };

  // ------------------------------------------------------------ chapter 1's desk, its laptop framed full size (C01's lapCam)
  MKJ.LAP_RECT = [650, 244, 960, 540];
  MKJ.lapCam = function () {
    const D = MKA.DESK, sw = D.laptop.sw, sh = sw * 0.5625, b = Math.max(12, sw * 0.035), baseH = Math.max(18, sw * 0.05), R = MKJ.LAP_RECT;
    const rx = D.laptop.cx - sw / 2, ry = D.y - baseH - (sh + 2 * b) + 4 + b, z = R[2] / sw;
    return { x: rx + (960 - R[0]) / z, y: ry + (540 - R[1]) / z, zoom: z, rect: { x: rx, y: ry, w: sw, h: sh } };
  };
})();
