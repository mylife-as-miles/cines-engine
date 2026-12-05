/* Owner I's helpers (M01, chapter 26 "Motion graphics"), under the namespace MKI. Drawn in the kits' look (flat fills, an even
   ink outline, Nunito), everything from t, nothing random (seeded where it varies):
     MKI.text(g, s, x, y, o)               one line of type: o {px (48), weight, color, align, base, mono, maxW (never under 48 px)}
     MKI.slideIn(g, t, t0, dx, dy, fn, d)  a slide-and-fade in from (dx, dy) px away (small things slide, drop or fade in)
     MKI.ground(g, x, y, w, h)             the template's test ground: the dark slate gradient its stills were laid over
     MKI.checker(g, x, y, w, h, o)         a transparency checkerboard (o.cell, o.a): "see-through"
     MKI.print(g, img, x, y, w, h, o)      a still in a cream print frame (the film's rule for stills): o.a, o.rot, o.zoom, o.fit
     MKI.layer(g, img, x, y, w, h, o)      an alpha layer drawn over the checkerboard (o.ground 0..1 swaps the checker for the ground)
     MKI.browser(g, x, y, w, h, o)         a web page in a browser window: o.tab (its file's name), returns the page rect
     MKI.wave(g, x, y, w, h, o)            a take's waveform as bars (seeded): silence, then speech from o.s0 to o.s1 (0..1 of w), o.k draws it
     MKI.tag(g, word, x, y, o)             a word tag on a tick down to (o.tickX, o.tickY)
     MKI.upscaler(g, x, y, s, o)           the upscaler: a box with an in-slot and an out-slot and its name; o.busy 0..1 (its lights run)
     MKI.phone(g, cx, cy, sw, o)           a phone held sideways, its screen sw wide (16:9); o.content(g, r); returns the screen rect
     MKI.dataCard(g, x, y, w, h, o)        a data card in the template's style (dark translucent box, teal accent): o.number, o.source (0..1)
     MKI.ppm(g, x, y, o)                   the handbook's upscale example as type: o.bad 0..1 swaps "1,000 ppm" for "1.000 ppn", o.flash
   Media names are prefixed i_ (made by tools/media/i.sh, registered by film/seq/M01_motion.js). */
window.MKI = window.MKI || {};
(function () {
  'use strict';
  const MKI = window.MKI;
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const ACCENT = '#46ADB1';   // the template's accent (gfx_template.html)
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  const SANS = "'Inter', 'DejaVu Sans', sans-serif";   // the template's sans (it falls back the same way the template did)
  MKI.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, ACCENT, GOLD: '#FFE08A', RED: '#D9443B', GREEN: '#4E9A5B', SLATE: '#2E323A', FRAME: '#F3E3C8',
    G0: '#1d3b4a', G1: '#0b1218', WALL: '#F5E2C2', LAV: '#E6E0F2', MINT: '#DCEBE4', SKY: '#CFE3E8' };
  MKI.FONT = FONT; MKI.MONO = MONO; MKI.SANS = SANS;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function line(g, x0, y0, x1, y1, lw, col) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw || 4.6; g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); }
  MKI.rr = rr; MKI.fs = fs; MKI.line = line;

  MKI.text = function (g, s, x, y, o) {
    o = o || {}; let px = o.px || 48; const fam = o.font || (o.mono ? MONO : FONT), wt = o.weight || (o.mono ? 600 : 800);
    g.save(); g.font = `${o.italic ? 'italic ' : ''}${wt} ${px}px ${fam}`;
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { px = Math.max(o.minPx || 48, px * o.maxW / m); g.font = `${o.italic ? 'italic ' : ''}${wt} ${px}px ${fam}`; } }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  };
  MKI.measure = function (g, s, px, wt, fam) { g.save(); g.font = `${wt || 800} ${px}px ${fam || FONT}`; const w = g.measureText(s).width; g.restore(); return w; };
  MKI.slideIn = function (g, t, t0, dx, dy, fn, d) { if (t < t0) return false; const k = FILM.seg(t, t0, t0 + (d || 0.45), 'outCubic'); g.save(); g.globalAlpha *= clamp(k * 1.8, 0, 1); g.translate((1 - k) * dx, (1 - k) * dy); fn(k); g.restore(); return true; };

  // ------------------------------------------------------------ the template's world
  MKI.ground = function (g, x, y, w, h) {
    const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, MKI.C.G0); gr.addColorStop(1, MKI.C.G1); g.fillStyle = gr; g.fillRect(x, y, w, h);
  };
  MKI.checker = function (g, x, y, w, h, o) {
    o = o || {}; const c = o.cell || 28; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    if (o.a != null) g.globalAlpha *= o.a;
    g.fillStyle = '#9B9FA6'; g.fillRect(x, y, w, h); g.fillStyle = '#6E737B';
    for (let j = 0; j * c < h; j++) for (let i = (j % 2); i * c < w; i += 2) g.fillRect(x + i * c, y + j * c, c, c);
    g.restore();
  };
  MKI.print = function (g, img, x, y, w, h, o) {
    o = o || {}; const b = o.b == null ? 14 : o.b; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-(x + w / 2), -(y + h / 2)); }
    if (o.shadow !== false) { rr(g, x - b + 12, y - b + 14, w + 2 * b, h + 2 * b, 8); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill(); }
    rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 8); fs(g, o.frame || MKI.C.FRAME, 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[img], x, y, w, h, o.fit || 'cover', o.zoom); if (o.inside) o.inside(g); g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  };
  // an alpha layer: the checkerboard (see-through) under it, or with o.ground 1 the dark ground (laid over the footage)
  MKI.layer = function (g, img, x, y, w, h, o) {
    o = o || {}; const gk = clamp(o.ground || 0, 0, 1);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    if (gk < 1) MKI.checker(g, x, y, w, h, { cell: o.cell || Math.max(12, Math.round(w / 40)) });
    if (gk > 0) { g.save(); g.globalAlpha *= gk; MKI.ground(g, x, y, w, h); g.restore(); }
    const im = MK.img[img]; if (im) g.drawImage(im, x, y, w, h);
    g.restore();
    if (o.frame !== false) { g.beginPath(); g.rect(x, y, w, h); g.lineWidth = o.lw || 3.4; g.strokeStyle = INK; g.stroke(); }
  };
  // a browser window: the title bar with its three dots and a tab (o.tab, mono), the page below; returns the page rect
  MKI.browser = function (g, x, y, w, h, o) {
    o = o || {}; const bar = 78;
    rr(g, x + 12, y + 14, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 18); fs(g, '#E7E9EE', 4.6);
    g.save(); rr(g, x, y, w, bar, 18); g.clip(); g.fillStyle = '#C9CDD5'; g.fillRect(x, y, w, bar); g.restore();
    line(g, x, y + bar, x + w, y + bar, 3.4);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((c, i) => { g.beginPath(); g.arc(x + 40 + i * 38, y + bar / 2, 12, 0, 7); g.fillStyle = c; g.fill(); });
    if (o.tab) { const tw = MKI.measure(g, o.tab, 48, 600, MONO) + 56; rr(g, x + 170, y + 10, tw, bar - 10, 12); fs(g, '#F7F8FA', 3);
      MKI.text(g, o.tab, x + 170 + 28, y + bar / 2 + 6, { px: 48, mono: true, color: '#2D3340' }); }
    return { x: x + 16, y: y + bar + 14, w: w - 32, h: h - bar - 30 };
  };

  // ------------------------------------------------------------ sound and words
  // a take: bars every o.bw px; quiet before s0 and after s1 (fractions of w), speech between with a seeded, word-shaped envelope
  MKI.wave = function (g, x, y, w, h, o) {
    o = o || {}; const bw = o.bw || 12, n = Math.floor(w / bw), k = o.k == null ? 1 : clamp(o.k, 0, 1), s0 = o.s0 || 0.2, s1 = o.s1 || 0.8, seed = o.seed || 7;
    g.save(); g.fillStyle = o.color || TEAL_D;
    for (let i = 0; i < n * k; i++) {
      const u = (i + 0.5) / n, sp = u > s0 && u < s1;
      let a = 0.035 + 0.02 * FILM.noise1(i * 0.9, seed + 3);
      if (sp) { const wu = (u - s0) / (s1 - s0) * (o.words || 7), wf = wu - Math.floor(wu); a = (0.25 + 0.75 * FILM.noise1(i * 0.45, seed)) * Math.pow(Math.sin(Math.PI * clamp(wf * 1.1, 0, 1)), 0.6) * (0.55 + 0.45 * FILM.noise1(Math.floor(wu), seed + 9)); a = Math.max(a, 0.05); }
      const bh = Math.max(4, a * h); rr(g, x + i * bw + bw * 0.18, y - bh / 2, bw * 0.64, bh, bw * 0.3); g.fill();
    }
    g.restore();
  };
  MKI.tag = function (g, word, x, y, o) {
    o = o || {}; const px = o.px || 48, w = MKI.measure(g, word, px, 900) + 30, h = px * 1.34, tx = o.tickX == null ? x : o.tickX;
    if (o.tickY != null) { const ey = o.tickY > y ? y + h / 2 : y - h / 2; line(g, x, ey, tx, o.tickY, 5, o.tickColor || INK); g.beginPath(); g.arc(tx, o.tickY, 8, 0, 7); fs(g, o.tickColor || INK); }
    rr(g, x - w / 2 + 6, y - h / 2 + 7, w, h, h / 2); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x - w / 2, y - h / 2, w, h, h / 2); fs(g, o.fill || PAPER, 3.4);
    MKI.text(g, word, x, y + 2, { px, weight: 900, align: 'center', color: o.color || INK });
  };

  // ------------------------------------------------------------ machines and screens
  // the upscaler: a steel box, (x, y) its centre, s 1 = 420 x 460; the in-slot at its left, the out-slot at its right, its name on
  // a plate; o.busy 0..1 runs a row of lights; returns the slots' centres
  MKI.upscaler = function (g, x, y, s, o) {
    o = o || {}; const W = 420, H = 460; g.save(); g.translate(x, y); g.scale(s, s);
    rr(g, -W / 2 + 14, -H / 2 + 16, W, H, 30); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, -W / 2, -H / 2, W, H, 30); fs(g, '#8E96A3', 5);
    rr(g, -W / 2 + 28, -H / 2 + 28, W - 56, 120, 18); fs(g, '#2E333C', 4);
    MKI.text(g, 'UPSCALER', 0, -H / 2 + 88, { px: 58, weight: 900, align: 'center', color: '#FFE08A' });
    // the two slots (dark mouths, the size of a frame passing through)
    for (const sx of [-1, 1]) { rr(g, sx * W / 2 - 22, -40, 44, 240, 12); fs(g, '#1B1E24', 4); }
    // the lights
    for (let i = 0; i < 5; i++) { const on = o.busy > 0 && Math.sin((o.t || 0) * 12 - i * 1.3) > 0; g.beginPath(); g.arc(-120 + i * 60, H / 2 - 70, 18, 0, 7); fs(g, on ? '#7BE08E' : '#4A515C', 3.4); }
    g.restore();
    return { inX: x - W / 2 * s, outX: x + W / 2 * s, y: y + 80 * s };
  };
  MKI.phone = function (g, cx, cy, sw, o) {
    o = o || {}; const sh = sw * 9 / 16, b = sw * 0.06, w = sw + 2 * b + sw * 0.05, h = sh + 2 * b;
    const x = cx - w / 2, y = cy - h / 2;
    rr(g, x + 12, y + 14, w, h, h * 0.16); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, x, y, w, h, h * 0.16); fs(g, '#2B2F37', 4.6);
    const r = { x: x + b, y: y + b, w: sw, h: sh };
    g.save(); rr(g, r.x, r.y, r.w, r.h, 10); g.clip(); g.fillStyle = '#0D0F13'; g.fillRect(r.x, r.y, r.w, r.h); if (o.content) o.content(g, r); g.restore();
    rr(g, r.x, r.y, r.w, r.h, 10); fs(g, null, 2.6);
    g.beginPath(); g.arc(x + w - b * 0.9, cy, b * 0.28, 0, 7); g.fillStyle = '#5A606B'; g.fill();
    return r;
  };
  // a data card as the template would draw it (its number is a true one: the Motion Graphics page's 106 lines, from shot 3): a dark translucent box, the teal accent bar, the heading in the mono accent,
  // the number large and, under it on the same card, its source line (o.source 0..1 slides it in, lit while it lands)
  MKI.dataCard = function (g, x, y, w, h, o) {
    o = o || {}; const src = clamp(o.source || 0, 0, 1);
    rr(g, x + 12, y + 14, w, h, 14); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, x, y, w, h, 14); fs(g, 'rgba(16,20,22,0.92)', 4.6);
    g.fillStyle = ACCENT; g.fillRect(x + 44, y + 52, 10, h - 104);
    MKI.text(g, o.heading || 'LINES ON THE PAGE', x + 84, y + 92, { px: 48, mono: true, weight: 600, color: ACCENT });
    MKI.text(g, o.number || '106', x + 80, y + 230, { px: 150, weight: 700, font: SANS, color: '#FFFFFF' });
    if (src > 0) { g.save(); g.globalAlpha *= clamp(src * 2, 0, 1); g.translate(0, (1 - FILM.ease.outCubic(src)) * 30);
      if (o.lit > 0) { rr(g, x + 66, y + h - 128, w - 110, 82, 12); g.fillStyle = `rgba(236,149,71,${0.35 * o.lit})`; g.fill(); g.lineWidth = 3.4; g.strokeStyle = ORANGE; g.stroke(); }
      // the source line's place on the card, as the template lays it out: the word, then the line the client's source fills
      // (no real source is written here: the author's videos carry no source credits on screen)
      if (o.sourceText) MKI.text(g, o.sourceText, x + 84, y + h - 86, { px: 48, weight: 600, font: SANS, color: '#C9D6D8', maxW: w - 130 });
      else { MKI.text(g, 'Source:', x + 84, y + h - 86, { px: 48, weight: 600, font: SANS, color: '#C9D6D8' }); rr(g, x + 280, y + h - 98, w - 380, 22, 11); g.fillStyle = 'rgba(201,214,216,0.45)'; g.fill(); }
      g.restore(); }
  };
  // "1,000 ppm" set large on its own (centre x, y), in the template's sans; o.bad 0..1 shows the upscaler's "1.000 ppn"; o.flash 0..1 the
  // two characters it rewrote (the separator and the unit's last letter) lit red, in boxes; o.px, o.color
  MKI.ppm = function (g, x, y, o) {
    o = o || {}; const px = o.px || 120, bad = (o.bad || 0) >= 0.5, s = bad ? ['1', '.', '000 pp', 'n'] : ['1', ',', '000 pp', 'm'];
    g.save(); g.font = `700 ${px}px ${SANS}`; const ws = s.map(q => g.measureText(q).width), W = ws.reduce((a, b) => a + b, 0) + px * 0.06; g.restore();
    let cx = x - W / 2;
    s.forEach((q, i) => {
      const wrong = bad && (i === 1 || i === 3), fl = wrong ? clamp(o.flash || 0, 0, 1) : 0;
      if (fl > 0) { const pad = px * 0.08, bx = cx - pad, bwid = ws[i] + 2 * pad, top = y - px * 0.62, bh = px * 0.86;
        g.save(); g.globalAlpha *= fl; rr(g, bx, top, bwid, bh + (i === 1 ? px * 0.14 : 0), 10); g.fillStyle = 'rgba(217,68,59,0.25)'; g.fill(); g.lineWidth = 6; g.strokeStyle = MKI.C.RED; g.stroke(); g.restore(); }
      MKI.text(g, q, cx, y, { px, weight: 700, font: SANS, color: wrong && fl > 0 ? '#FF8A7E' : (o.color || '#FFFFFF'), base: 'alphabetic' });
      cx += ws[i] + (i === 2 ? 0 : 0);
    });
    return { w: W };
  };
  // a wrong mark: a red disc with a white cross (the tick's opposite), centre (x, y), radius r
  MKI.cross = function (g, x, y, r) {
    g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, MKI.C.RED, Math.max(3, r * 0.1));
    const k = r * 0.42; g.beginPath(); g.moveTo(x - k, y - k); g.lineTo(x + k, y + k); g.moveTo(x + k, y - k); g.lineTo(x - k, y + k);
    g.lineWidth = r * 0.22; g.lineCap = 'round'; g.strokeStyle = '#FFFFFF'; g.stroke(); g.restore();
  };
})();
