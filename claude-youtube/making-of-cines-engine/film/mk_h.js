/* Owner H's helpers (Y01, chapter 25 "A narrated story series"), under the namespace MKH. Drawn in the kits' look (flat fills,
   an even ink outline, Nunito), everything from t, nothing random:
     MKH.print(g, img, x, y, w, h, o)       a still in a cream print frame (the film's rule for stills), o.rot, o.zoom, o.a, o.shadow
     MKH.badge(g, text, x, y, o)            a video's length on a dark badge, its bottom-right corner at (x, y) (48 px)
     MKH.audioFile(g, x, y, s, o)           an audio file: a page with a folded corner and a waveform glyph (no name on it)
     MKH.clock(g, x, y, r, a, o)            a small clock face, its hand at angle a (the waveform is the clock)
     MKH.tag(g, word, x, y, o)              a word tag: a white rounded label (48 px) on a tick line down (or up) to (o.tickX, o.tickY)
     MKH.speaker(g, x, y, s, o)             a sound icon: a speaker with two waves
     MKH.codeMap(g, x, y, w, h, lens, o)    a code file as a minimap: one bar per line (its real length), o.lit lines lit, o.top a loupe
     MKH.icon(g, kind, x, y, s)             the kit's three drawers' icons: 'face', 'pose', 'set'
     MKH.cabinet(g, x, floorY, w, h, o)     a kit cabinet with three drawers (face, pose, set), each with its count (o.n), o.glow
     MKH.scissors(g, x, y, s, k)            scissors, k 0..1 the blades closing
   Media names are prefixed h_ (registered by film/seq/Y01_series.js with MK.add). */
window.MKH = window.MKH || {};
(function () {
  'use strict';
  const MKH = window.MKH;
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKH.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, GOLD: '#F2C37A', RED: '#D9443B', GREEN: '#4E9A5B', SLATE: '#2E323A', FRAME: '#F3E3C8' };
  MKH.FONT = FONT; MKH.MONO = MONO;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function line(g, x0, y0, x1, y1, lw, col) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw || 4.6; g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); }
  MKH.rr = rr; MKH.fs = fs; MKH.line = line;
  // one line of type: o {px, weight, color, align, base, mono, maxW (never under 48 px: it shrinks only text set larger), outline}
  MKH.text = function (g, s, x, y, o) {
    o = o || {}; let px = o.px || 48; const fam = o.mono ? MONO : FONT, wt = o.weight || (o.mono ? 600 : 800);
    g.save(); g.font = `${wt} ${px}px ${fam}`;
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { px = Math.max(o.minPx || 48, px * o.maxW / m); g.font = `${wt} ${px}px ${fam}`; } }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  };
  MKH.measure = function (g, s, px, wt, mono) { g.save(); g.font = `${wt || 800} ${px}px ${mono ? MONO : FONT}`; const w = g.measureText(s).width; g.restore(); return w; };
  // a slide-and-fade in at t0 from (dx, dy) px away (small things slide, drop or fade in)
  MKH.slideIn = function (g, t, t0, dx, dy, fn, d) { if (t < t0) return false; const k = FILM.seg(t, t0, t0 + (d || 0.45), 'outCubic'); g.save(); g.globalAlpha *= clamp(k * 1.8, 0, 1); g.translate((1 - k) * dx, (1 - k) * dy); fn(k); g.restore(); return true; };

  // ------------------------------------------------------------ stills
  MKH.print = function (g, img, x, y, w, h, o) {
    o = o || {}; const b = o.b == null ? 14 : o.b; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-(x + w / 2), -(y + h / 2)); }
    if (o.shadow !== false) { rr(g, x - b + 12, y - b + 14, w + 2 * b, h + 2 * b, 8); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill(); }
    rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 8); fs(g, o.frame || MKH.C.FRAME, 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[img], x, y, w, h, o.fit || 'cover', o.zoom); if (o.inside) o.inside(g); g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  };
  // a video's length on a dark badge (the way a video's length sits on its picture), bottom-right corner at (x, y)
  MKH.badge = function (g, text, x, y, o) {
    o = o || {}; const px = o.px || 48, w = MKH.measure(g, text, px, 900) + 28, h = px * 1.3;
    rr(g, x - w, y - h, w, h, 10); g.fillStyle = 'rgba(20,22,26,0.9)'; g.fill();
    MKH.text(g, text, x - w / 2, y - h / 2 + 2, { px, weight: 900, color: '#FFFFFF', align: 'center' });
  };

  // ------------------------------------------------------------ sound and time
  // an audio file (no name, no face): a page with a folded corner, a waveform glyph on it; (x, y) its centre; s 1 = 150 x 190
  MKH.audioFile = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); if (o.rot) g.rotate(o.rot);
    const w = 150, h = 190, f = 42;
    g.beginPath(); g.moveTo(-w / 2, -h / 2); g.lineTo(w / 2 - f, -h / 2); g.lineTo(w / 2, -h / 2 + f); g.lineTo(w / 2, h / 2); g.lineTo(-w / 2, h / 2); g.closePath();
    g.fillStyle = 'rgba(28,28,28,0.2)'; g.save(); g.translate(8, 10); g.fill(); g.restore(); fs(g, PAPER, 4.6);
    g.beginPath(); g.moveTo(w / 2 - f, -h / 2); g.lineTo(w / 2 - f, -h / 2 + f); g.lineTo(w / 2, -h / 2 + f); fs(g, '#E9E2D4', 3.4);
    const bars = [0.3, 0.6, 1, 0.75, 0.45, 0.85, 0.55, 0.3, 0.65, 0.4];
    bars.forEach((b, i) => { const bx = -52 + i * 11.5, bh = 70 * b; rr(g, bx, 18 - bh / 2, 6, bh, 3); g.fillStyle = o.color || TEAL; g.fill(); });
    g.restore();
  };
  MKH.clock = function (g, x, y, r, a, o) {
    o = o || {}; g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, o.fill || PAPER, Math.max(3, r * 0.1));
    for (let i = 0; i < 12; i++) { const q = i * Math.PI / 6; line(g, x + Math.cos(q) * r * 0.72, y + Math.sin(q) * r * 0.72, x + Math.cos(q) * r * 0.84, y + Math.sin(q) * r * 0.84, Math.max(2, r * 0.06), '#5A606B'); }
    line(g, x, y, x + Math.cos(a - Math.PI / 2) * r * 0.66, y + Math.sin(a - Math.PI / 2) * r * 0.66, Math.max(3, r * 0.1), o.hand || MKH.C.RED);
    line(g, x, y, x + Math.cos(a / 12 - Math.PI / 2) * r * 0.42, y + Math.sin(a / 12 - Math.PI / 2) * r * 0.42, Math.max(3, r * 0.12), INK);
    g.beginPath(); g.arc(x, y, r * 0.1, 0, 7); g.fillStyle = INK; g.fill(); g.restore();
  };
  // a word tag on its own tick: the label centred at (x, y); a tick from the label's edge to tickY (above or below)
  MKH.tag = function (g, word, x, y, o) {
    o = o || {}; const px = o.px || 48, w = MKH.measure(g, word, px, 900) + 26, h = px * 1.34, tx = o.tickX == null ? x : o.tickX;
    if (o.tickY != null) { const ey = o.tickY > y ? y + h / 2 : y - h / 2; line(g, x, ey, tx, o.tickY, 4, o.tickColor || INK); g.beginPath(); g.arc(tx, o.tickY, 7, 0, 7); fs(g, o.tickColor || INK); }
    rr(g, x - w / 2 + 6, y - h / 2 + 7, w, h, h / 2); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x - w / 2, y - h / 2, w, h, h / 2); fs(g, o.fill || PAPER, 3.4);
    MKH.text(g, word, x, y + 2, { px, weight: 900, color: o.color || INK, align: 'center' });
    return { w, h };
  };
  MKH.speaker = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    rr(g, -60, -58, 120, 116, 22); fs(g, o.bg || PAPER, 4.6);
    g.beginPath(); g.moveTo(-34, -14); g.lineTo(-18, -14); g.lineTo(4, -34); g.lineTo(4, 34); g.lineTo(-18, 14); g.lineTo(-34, 14); g.closePath(); fs(g, o.color || ORANGE, 3.4);
    for (const r of [16, 30]) { g.beginPath(); g.arc(8, 0, r, -0.8, 0.8); g.lineWidth = 6; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); }
    g.restore();
  };
  MKH.scissors = function (g, x, y, s, k) {
    g.save(); g.translate(x, y); g.scale(s, s); const a = 0.42 * (1 - clamp(k, 0, 1)) + 0.04;
    for (const sd of [-1, 1]) {
      g.save(); g.rotate(sd * a);
      g.beginPath(); g.moveTo(0, 0); g.lineTo(-12, -110); g.lineTo(10, -100); g.closePath(); fs(g, '#D7DCE2', 3.4);
      g.beginPath(); g.ellipse(-sd * 4, 52, 20, 30, sd * 0.3, 0, 7); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = ORANGE; g.stroke();
      g.restore();
    }
    g.beginPath(); g.arc(0, 0, 7, 0, 7); fs(g, '#8E96A0', 2.4); g.restore();
  };

  // ------------------------------------------------------------ code as a minimap
  // one bar a line, its width from the line's real length (lens, characters); o.lit {line number (1-based): colour}; o.k 0..1
  // draws the lines in from the top; o.max the length that fills the width
  MKH.codeMap = function (g, x, y, w, h, lens, o) {
    o = o || {}; const n = lens.length, max = o.max || 120, k = o.k == null ? 1 : o.k;
    // o.top {n, h}: the file's first n lines get h px (a loupe on the head, where the copies differ); the rest share what is left
    const tn = o.top ? o.top.n : 0, th = o.top ? o.top.h : 0, lhTop = tn ? th / tn : 0, lh = (h - th) / (n - tn);
    const yOf = i => i < tn ? y + i * lhTop : y + th + (i - tn) * lh, hOf = i => i < tn ? lhTop : lh;
    rr(g, x - 18, y - 18, w + 36, h + 36, 14); fs(g, '#1F232B', 4.6);
    g.save(); g.beginPath(); g.rect(x - 4, y - 4, w + 8, h + 8); g.clip();
    for (let i = 0; i < n * k; i++) {
      const L = lens[i]; if (!L) continue; if (o.lit && o.lit[i + 1]) continue;
      g.fillStyle = '#7E8896'; g.fillRect(x, yOf(i), Math.min(w, w * L / max), Math.max(1, hOf(i) * 0.62));
    }
    if (o.lit) for (const [ln, col] of Object.entries(o.lit)) { const i = +ln - 1; if (i >= n * k) continue; const bh = Math.max(12, hOf(i) * 3);
      rr(g, x - 4, yOf(i) + hOf(i) / 2 - bh / 2, w + 8, bh, 3); g.fillStyle = col; g.fill(); }
    g.restore();
    return { yOf: ln => yOf(ln - 1) + hOf(ln - 1) / 2 };
  };

  // ------------------------------------------------------------ the kit's cabinet
  // three drawer icons: a face (expressions), a posed figure (poses), a little house (set drawings); (x, y) centre, s 1 = 64 px
  MKH.icon = function (g, kind, x, y, s) {
    g.save(); g.translate(x, y); g.scale(s, s);
    if (kind === 'face') {
      g.beginPath(); g.arc(0, 0, 30, 0, 7); fs(g, '#FCEBCB', 4);
      g.beginPath(); g.arc(-10, -6, 3.6, 0, 7); g.arc(10, -6, 3.6, 0, 7); g.fillStyle = INK; g.fill();
      g.beginPath(); g.arc(0, 4, 13, 0.2, Math.PI - 0.2); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
    } else if (kind === 'pose') {
      g.beginPath(); g.arc(0, -22, 11, 0, 7); fs(g, '#FCEBCB', 3.4);
      line(g, 0, -10, 0, 12, 7, TEAL); line(g, 0, -6, -18, -22, 6, TEAL); line(g, 0, -6, 18, 4, 6, TEAL);
      line(g, 0, 12, -12, 32, 6, INK); line(g, 0, 12, 14, 30, 6, INK);
    } else {
      g.beginPath(); g.moveTo(-30, -2); g.lineTo(0, -30); g.lineTo(30, -2); g.closePath(); fs(g, '#D14A44', 3.4);
      rr(g, -23, -4, 46, 34, 3); fs(g, '#F5E2C2', 3.4); rr(g, -7, 10, 14, 20, 2); fs(g, '#8E5E3A', 2.4);
    }
    g.restore();
  };
  // a cabinet standing on floorY, w x h, three drawers (face, pose, set) with their counts o.n [a, b, c] (numbers; fractional
  // values count up as integers); o.pull [0..1 x3] slides a drawer out; o.glow 0..1 lights the drawer fronts; o.color the body
  MKH.cabinet = function (g, x, floorY, w, h, o) {
    o = o || {}; const y = floorY - h, n = o.n || [0, 0, 0], kinds = ['face', 'pose', 'set'], body = o.color || '#C98A55';
    g.save(); g.fillStyle = 'rgba(28,28,28,0.16)'; g.beginPath(); g.ellipse(x + w / 2, floorY + 4, w * 0.56, 12, 0, 0, 7); g.fill();
    rr(g, x, y, w, h, 12); fs(g, body, 4.6);
    rr(g, x - 10, y - 6, w + 20, 22, 8); fs(g, '#B5773F', 4);   // the top
    const pad = 16, dh = (h - 22 - pad * 4) / 3;
    for (let i = 0; i < 3; i++) {
      const dy = y + 22 + pad + i * (dh + pad), pull = (o.pull && o.pull[i]) || 0, ox = pull * 0, oy = pull * 10;
      rr(g, x + pad + ox, dy + oy, w - 2 * pad, dh, 10); fs(g, o.glow > 0 && o.glowRow === i ? '#FFF0CF' : '#E7B98A', 4);
      if (o.glow > 0 && (o.glowRow == null || o.glowRow === i)) { g.save(); g.globalAlpha *= o.glow; rr(g, x + pad, dy + oy, w - 2 * pad, dh, 10); g.fillStyle = 'rgba(255,224,138,0.75)'; g.fill(); g.restore(); }
      const iy = dy + oy + dh / 2, isz = Math.min(1.15, dh / 76);
      rr(g, x + w / 2 - 34, dy + oy + 8, 68, 10, 5); g.fillStyle = '#8E5E3A'; g.fill();   // the handle
      MKH.icon(g, kinds[i], x + pad + 22 + 34 * isz, iy + 6, isz);
      MKH.text(g, String(Math.round(n[i])), x + w - pad - 26, iy + 8, { px: o.px || 64, weight: 900, align: 'right', color: INK });
    }
    g.restore();
    return { x, y, w, h, top: y - 6 };
  };
})();
