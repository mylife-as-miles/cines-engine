/* making-of staging helpers owned by team member a (see design/BUILD.md): C00 cold open, C01 hook, C02 what you'll get,
   C03 what cines-engine is, C04 build your own. Global MKA. Drawn in the kits' look (flat fills, an even ink outline,
   Nunito); everything from t, nothing random (seeded where it varies).
     MKA.studio, MKA.desk, MKA.laptop, MKA.headphones, MKA.book, MKA.shelf, MKA.star, MKA.title: the film's one version of each now
                                         lives in film/mk.js (MK.room, MK.desk, MK.laptop, MK.headphones, MK.book, MK.shelf, MK.star,
                                         MK.titleLockup; design/BUILD.md "Standards (round 2)"); these names call them, unchanged
     MKA.studio(c, o)                    the studio room (wall, skirting, floor), cached; o.wall, o.floor, o.floorY
     MKA.desk(g, x, y, w, floorY)        a desk seen from the front, top at y
     MKA.laptop(g, cx, deskY, sw, o)     an open laptop on a desk; returns its screen rect; o.content(g, r), o.term (Claude Code)
     MKA.poster(g, img, x, y, w, h, o)   a framed poster with a name plate; o.title, o.dy, o.a
     MKA.counter(g, x, y, o)             a rolling number with its label (o.value, o.k, o.fmt, o.label)
     MKA.building(g, x, y, s, o)         the repository as a building: six studio doors, the commit strip, the studio window
     MKA.book(g, x, y, s, o)             the handbook (closed, or open on its contents)
     MKA.code(g, x, y, w, h, o)          a dark code panel; a line '$ ...' is a shell command (MK.term's grey-green mark)
     MKA.headphones, MKA.sheet, MKA.wave, MKA.pause, MKA.tick, MKA.icon, MKA.card, MKA.list, MKA.code, MKA.git,
     MKA.clipboard, MKA.question, MKA.machine, MKA.plug, MKA.lockbox, MKA.clipStill, MKA.copyMark (C02), MKA.ghost (a dimmed
     drawing laid down as one opaque layer)
   Times are global seconds (narration clock). */
(function () {
  'use strict';
  const MKA = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const RED = '#D9443B', GREEN = '#5BAA62', GOLD = '#FFD47E', GREY = '#8A909C', DARK = '#23272F';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKA.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, RED, GREEN, GOLD, GREY, DARK, WALL: '#F5E2C2', FLOOR: '#D99A5E' };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const seg = (t, a, b) => clamp((t - a) / ((b - a) || 1e-6), 0, 1);
  const eo = u => 1 - Math.pow(1 - u, 3);
  const eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  const back = (u, s) => { s = s == null ? 1.7 : s; return 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2); };
  MKA.seg = seg; MKA.eo = eo; MKA.eio = eio; MKA.lerp = lerp;


  // a word anchor that may not exist yet (a line still being written): the phrase's start at or after `after`, or null, with no
  // warning (FILM.W warns on a miss). Use it only to guard a beat that waits for new narration.
  MKA.findW = function (phrase, after) {
    const parts = String(phrase).trim().split(/\s+/).map(FILM.normWord).filter(Boolean), W = FILM.words; after = after || 0;
    for (let i = 0; i + parts.length <= W.length; i++) { if (W[i].t0 < after - 1e-6) continue; let ok = true;
      for (let j = 0; j < parts.length; j++) if (FILM.normWord(W[i + j].w) !== parts[j]) { ok = false; break; } if (ok) return W[i].t0; }
    return null;
  };

  // ------------------------------------------------------------ primitives
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function shadow(g, x, y, w, h, r, a) { rr(g, x + 12, y + 14, w, h, r); g.fillStyle = `rgba(28,28,28,${a == null ? 0.2 : a})`; g.fill(); }
  MKA.rr = rr; MKA.fs = fs; MKA.shadow = shadow;
  // text: o {px, w (weight), color, align, base, mono, maxW (shrinks to fit), outline (ink outline width)}
  MKA.text = function (g, s, x, y, o) {
    o = o || {}; let px = o.px || 48; const fam = o.mono ? MONO : FONT, wt = o.w || (o.mono ? 600 : 800);
    g.save(); g.font = `${wt} ${px}px ${fam}`;
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { px = px * o.maxW / m; g.font = `${wt} ${px}px ${fam}`; } }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  };
  MKA.measure = function (g, s, px, wt, mono) { g.save(); g.font = `${wt || 800} ${px}px ${mono ? MONO : FONT}`; const w = g.measureText(s).width; g.restore(); return w; };
  // a drop-in (from above, a small bounce): {dy, a, on}; a slide-in from an offset: the offset left
  MKA.drop = function (t, t0, d, from) {
    d = d || 0.5; if (t < t0) return { dy: -(from || 700), a: 0, on: false };
    const u = clamp((t - t0) / d, 0, 1); const y = u < 0.7 ? 1 - Math.pow(1 - u / 0.7, 2) : 1 + Math.sin((u - 0.7) / 0.3 * Math.PI) * 0.04;
    return { dy: -(from || 700) * (1 - y), a: clamp(u * 4, 0, 1), on: true };
  };
  MKA.slide = (t, t0, from, d) => t < t0 ? from : from * (1 - back(clamp((t - t0) / (d || 0.45), 0, 1), 1.2));
  MKA.fade = (t, t0, d) => clamp((t - t0) / (d || 0.3), 0, 1);
  // characters typed at cps from t0
  MKA.typed = (t, t0, cps) => t < t0 ? 0 : Math.floor((t - t0) * (cps || 40));
  // a hand-drawn tick (k 0..1 draws it)
  MKA.tick = function (g, x, y, s, k, col) {
    if (k <= 0) return; s = s || 1; const p = [[-24, 2], [-6, 20], [28, -22]], L1 = Math.hypot(18, 18), L2 = Math.hypot(34, 42), u = clamp(k, 0, 1) * (L1 + L2);
    g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(p[0][0], p[0][1]);
    if (u <= L1) g.lineTo(lerp(p[0][0], p[1][0], u / L1), lerp(p[0][1], p[1][1], u / L1));
    else { g.lineTo(p[1][0], p[1][1]); const v = (u - L1) / L2; g.lineTo(lerp(p[1][0], p[2][0], v), lerp(p[1][1], p[2][1], v)); }
    g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = 15; g.strokeStyle = INK; g.stroke(); g.lineWidth = 8; g.strokeStyle = col || GREEN; g.stroke(); g.restore();
  };
  // the orange "Copy this" star (as on MK.copyCard), so the viewer learns it
  MKA.star = (g, x, y, R, o) => MK.star(g, x, y, R, o);   // shared: film/mk.js

  // ------------------------------------------------------------ the studio room
  // the room (wall, a dado rail, skirting, a plank floor) is the film's one studio: MK.room / MK.studio in film/mk.js
  MKA.studio = (c, o) => MK.room(c, o);
  // a long desk seen from the front: top at y, legs to the floor
  MKA.desk = (g, x, y, w, floorY, o) => MK.desk(g, x, y, w, floorY, o);
  // an open laptop on a desk, screen facing us: cx centre, deskY the desk top, sw the screen width; returns the screen rect
  MKA.laptop = (g, cx, deskY, sw, o) => MK.laptop(g, cx, deskY, sw, o);
  // a framed poster with a name plate under it; o.title, o.dy (drop offset), o.a (alpha), o.rot
  MKA.poster = function (g, img, x, y, w, h, o) {
    o = o || {}; if (o.a === 0) return; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    const cx = x + w / 2, cy = y + h / 2 + (o.dy || 0); g.translate(cx, cy); if (o.rot) g.rotate(o.rot); g.translate(-cx, -cy + (o.dy || 0));
    // the string to its nail
    g.beginPath(); g.moveTo(x + w * 0.22, y); g.lineTo(cx, y - 60); g.lineTo(x + w * 0.78, y); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.arc(cx, y - 60, 9, 0, 7); fs(g, '#8A6A4A', 3);
    shadow(g, x - 18, y - 18, w + 36, h + 36, 10, 0.22);
    rr(g, x - 18, y - 18, w + 36, h + 36, 10); fs(g, o.frame || '#3B2F2A', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[img], x, y, w, h, 'cover', o.zoom || 1); g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    if (o.title) { const px = o.titlePx || 52, tw = MKA.measure(g, o.title, px, 900) + px * 1.2, ph = px * 1.6, py = y + h + 34;
      rr(g, cx - tw / 2, py, tw, ph, 12); fs(g, o.plate || CREAM, 4); MKA.text(g, o.title, cx, py + ph / 2 + 2, { px, w: 900, align: 'center', color: INK }); }
    g.restore();
  };
  // a rolling number: o.value, o.k (0..1 of the roll), o.fmt(v), o.label, o.px; left aligned at (x, y) (the number's middle)
  MKA.counter = function (g, x, y, o) {
    o = o || {}; if (o.k == null || o.k <= 0) return; const k = eo(clamp(o.k, 0, 1)), v = (o.value || 0) * k, px = o.px || 92;
    const s = o.fmt ? o.fmt(v, k >= 1) : String(Math.round(v)); const a = clamp(o.k * 5, 0, 1); g.save(); g.globalAlpha *= a;
    g.font = `900 ${px}px ${FONT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = px * 0.16; g.strokeStyle = INK;
    const dx = (1 - eo(clamp(o.k * 2, 0, 1))) * -40; g.strokeText(s, x + dx, y); g.fillStyle = o.color || ORANGE; g.fillText(s, x + dx, y);
    const nw = o.numW || g.measureText(o.fmt ? o.fmt(o.value || 0, true) : String(o.value || 0)).width; const ly = y + px * 0.08 - (o.sub ? 28 : 0);
    if (o.label) MKA.text(g, o.label, x + dx + nw + 26, ly, { px: o.labelPx || 54, w: 800, color: o.labelColor || INK });
    if (o.sub) MKA.text(g, o.sub, x + dx + nw + 26, ly + 58, { px: 48, w: 700, color: '#6A7180' });
    g.restore();
  };
  // a pause icon in a dark disc, settling (k 0..1)
  MKA.pause = function (g, x, y, s, k) {
    if (k <= 0) return; const e = back(clamp(k, 0, 1), 2); g.save(); g.translate(x, y); g.scale(s * (0.6 + 0.4 * e), s * (0.6 + 0.4 * e)); g.globalAlpha *= clamp(k * 3, 0, 1);
    g.beginPath(); g.arc(0, 0, 120, 0, 7); g.fillStyle = 'rgba(20,22,28,0.72)'; g.fill(); g.lineWidth = 7; g.strokeStyle = '#FFF6E6'; g.stroke();
    rr(g, -48, -58, 32, 116, 8); fs(g, '#FFF6E6', 0); rr(g, 16, -58, 32, 116, 8); fs(g, '#FFF6E6', 0); g.restore();
  };
  // headphones lying on a desk, with a label plate on the band
  MKA.headphones = (g, x, y, s, o) => MK.headphones(g, x, y, s, o);
  // the contact sheet as a printed page: the real sheet image (4 x 3 tiles); o.tiles shows the first n tiles only
  MKA.sheet = function (g, x, y, w, o) {
    o = o || {}; const im = MK.img[o.img || 'a_sheet'], ar = im ? im.height / im.width : 810 / 1920, h = w * ar, m = w * 0.04;
    g.save(); if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-x - w / 2, -y - h / 2); }
    if (!o.bare) { shadow(g, x - m, y - m, w + 2 * m, h + 2 * m, 8, 0.2); rr(g, x - m, y - m, w + 2 * m, h + 2 * m, 8); fs(g, PAPER, 4); }
    // the sheet's dark ground; o.ground 0..1 fades it (C01: the film shows under the tiles until they replace it)
    if (o.ground == null || o.ground > 0) { g.save(); g.globalAlpha *= o.ground == null ? 1 : clamp(o.ground, 0, 1); g.fillStyle = '#1A1C22'; g.fillRect(x, y, w, h); g.restore(); }
    const n = o.tiles == null ? 12 : o.tiles, cols = o.cols || 4, rows = o.rows || 3, tw = w / cols, th = h / rows;
    if (im) for (let i = 0; i < Math.min(12, Math.ceil(n)); i++) {
      const cx = i % cols, cy = Math.floor(i / cols), a = clamp(n - i, 0, 1);
      g.save(); g.globalAlpha *= a; const sc = 0.7 + 0.3 * eo(a); const tx = x + cx * tw + tw / 2, ty = y + cy * th + th / 2;
      g.translate(tx, ty); g.scale(sc, sc); g.drawImage(im, cx * im.width / cols, cy * im.height / rows, im.width / cols, im.height / rows, -tw / 2, -th / 2, tw, th); g.restore();
    }
    if (o.ground == null || o.ground > 0) { g.save(); g.globalAlpha *= o.ground == null ? 1 : clamp(o.ground, 0, 1); g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.4; g.strokeStyle = INK; g.stroke(); g.restore(); }
    g.restore(); return { x, y, w, h };
  };
  // a flat waveform from real peak values (o.data 0..1), drawn as bars; o.color
  MKA.wave = function (g, x, y, w, h, o) {
    o = o || {}; const d = o.data || [], n = d.length || 1, bw = w / n; g.save(); g.fillStyle = o.color || '#9AA3B2';
    for (let i = 0; i < d.length; i++) { const v = Math.max(0.02, Math.min(1, d[i] * (o.gain || 1.6))) * h / 2; g.fillRect(x + i * bw + bw * 0.15, y - v, bw * 0.7, v * 2); }
    g.fillRect(x, y - 1.5, w, 3); g.restore();
  };

  // ------------------------------------------------------------ the handbook
  // the handbook is the film's one book: MK.book in film/mk.js (closed, or open on its contents; o.pages adds thickness)
  MKA.book = (g, x, y, s, o) => MK.book(g, x, y, s, o);

  // ------------------------------------------------------------ cards, lists, code
  // a paper card with a coloured title band; o.title, o.color, o.k (pop scale), o.rot; body(g, x, y, w, h) draws inside
  MKA.card = function (g, x, y, w, h, o, body) {
    o = o || {}; const k = o.k == null ? 1 : o.k; if (k <= 0) return; g.save();
    if (k < 1) { g.translate(0, (1 - eo(clamp(k, 0, 1))) * 60); g.globalAlpha *= clamp(k * 2.5, 0, 1); }   // slides up and fades in (no pop)
    if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-x - w / 2, -y - h / 2); }
    shadow(g, x, y, w, h, 18); rr(g, x, y, w, h, 18); fs(g, o.fill || PAPER, 4.6);
    let top = y;
    if (o.title) { const bh = o.bandH || 92; g.save(); rr(g, x, y, w, bh, 18); g.clip(); g.fillStyle = o.color || TEAL; g.fillRect(x, y, w, bh); g.restore();
      g.beginPath(); g.moveTo(x, y + bh); g.lineTo(x + w, y + bh); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
      MKA.text(g, o.title, x + 34, y + bh / 2 + 2, { px: o.titlePx || 48, w: 900, color: '#FFFFFF', mono: o.titleMono, maxW: w - 68 }); top = y + bh; }
    if (body) { g.save(); g.beginPath(); g.rect(x + 4, top + 2, w - 8, y + h - top - 6); g.clip(); body(g, x, top, w, y + h - top); g.restore(); }
    g.restore();
  };
  // rows of text inside a card: rows [{text, sub, color, mono, px, lit, grey, icon:'folder'|'file'}], o.y0, o.rh, o.n (shown), o.subPx
  MKA.rows = function (g, x, y, w, rows, o) {
    o = o || {}; const rh = o.rh || 70, n = o.n == null ? rows.length : o.n;
    rows.forEach((r0, i) => {
      if (i >= n) return; const r = typeof r0 === 'string' ? { text: r0 } : r0, ry = y + i * rh, a = clamp(n - i, 0, 1);
      g.save(); g.globalAlpha *= a;
      if (r.lit) { rr(g, x + 14, ry + 6, w - 28, rh - 12, 12); g.fillStyle = r.litFill || '#FFE3B8'; g.fill(); g.lineWidth = 3.4; g.strokeStyle = ORANGE; g.stroke(); }
      let tx = x + 34;
      if (r.icon) { MKA.fileIcon(g, tx + 18, ry + rh / 2, r.icon, r.grey); tx += 58; }
      const px = r.px || o.px || 44;
      MKA.text(g, r.text, tx, ry + rh / 2 + 2, { px, mono: r.mono == null ? o.mono : r.mono, w: r.lit ? 800 : (o.mono || r.mono ? 600 : 700), color: r.grey ? '#A3A8B2' : (r.color || '#2D3340'), maxW: x + w - tx - (r.sub ? 200 : 30) });
      if (r.sub) MKA.text(g, r.sub, x + w - 34, ry + rh / 2 + 2, { px: o.subPx || Math.round(px * 0.8), align: 'right', color: '#6A7180', w: 700 });
      if (r.tick) MKA.tick(g, x + w - 60, ry + rh / 2, 0.9, r.tick);
      g.restore();
    });
  };
  // a small folder or file icon
  MKA.fileIcon = function (g, x, y, kind, grey) {
    g.save(); g.translate(x, y);
    if (kind === 'folder') { g.beginPath(); g.moveTo(-20, -14); g.lineTo(-6, -14); g.lineTo(0, -8); g.lineTo(20, -8); g.lineTo(20, 16); g.lineTo(-20, 16); g.closePath(); fs(g, grey ? '#D9DCE2' : '#F2C46B', 3); }
    else { g.beginPath(); g.moveTo(-15, -20); g.lineTo(6, -20); g.lineTo(15, -11); g.lineTo(15, 20); g.lineTo(-15, 20); g.closePath(); fs(g, grey ? '#ECEEF2' : '#FFFFFF', 3);
      for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-8, -4 + i * 8); g.lineTo(8, -4 + i * 8); g.lineWidth = 2.2; g.strokeStyle = '#9AA0AA'; g.stroke(); } }
    g.restore();
  };
  // a dark code panel (an editor or terminal without the Claude Code title): lines [{text, color, lit, px}], o.typed chars, o.px, o.titlePx
  MKA.code = function (g, x, y, w, h, o) {
    o = o || {}; const px = o.px || 34, lh = px * 1.5; g.save();
    shadow(g, x, y, w, h, 18); rr(g, x, y, w, h, 18); fs(g, '#1F232B', 4.6);
    let top = y + 30;
    if (o.title != null) { g.save(); rr(g, x, y, w, 64, 18); g.clip(); g.fillStyle = '#343A45'; g.fillRect(x, y, w, 64); g.restore();
      g.beginPath(); g.moveTo(x, y + 64); g.lineTo(x + w, y + 64); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
      ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { g.beginPath(); g.arc(x + 40 + i * 40, y + 32, 12, 0, 7); g.fillStyle = cc; g.fill(); });
      MKA.text(g, o.title, x + w / 2, y + 33, { px: o.titlePx || 30, w: 800, align: 'center', color: '#C9D1DC', maxW: w - 300 }); top = y + 96; }
    let left = o.typed == null ? 1e9 : o.typed; g.save(); g.beginPath(); g.rect(x + 6, top - 10, w - 12, y + h - top + 4); g.clip();
    let cy = top + (o.scroll || 0);
    for (const ln0 of o.lines || []) {
      const ln = typeof ln0 === 'string' ? { text: ln0 } : ln0, lpx = ln.px || px, llh = ln.px ? ln.px * 1.5 : lh;
      if (left <= 0) break; const shown = ln.text.slice(0, Math.max(0, Math.floor(left))); left -= ln.text.length + (ln.pause || 8);
      if (ln.lit) { rr(g, x + 16, cy - 6, w - 32, llh + 4, 10); g.fillStyle = 'rgba(236,149,71,0.28)'; g.fill(); g.lineWidth = 3; g.strokeStyle = ORANGE; g.stroke(); }
      g.font = `${ln.w || 600} ${lpx}px ${MONO}`; g.textAlign = 'left'; g.textBaseline = 'top';
      // the terminal's marks (film/mk.js THE TERMINAL): '$ ' a shell command (grey-green mark), '>' the author's words (yellow)
      const kind = ln.color ? 'plain' : ln.text.startsWith('$ ') ? 'shell' : ln.text.startsWith('>') ? 'author' : 'plain';
      const cw = MK.termRow(g, kind, shown, x + 36, cy + (llh - lpx) / 2 - 2, { color: ln.color });
      if (o.cursor && left <= 0) { g.fillStyle = '#F2C37A'; g.fillRect(x + 40 + cw, cy + (llh - lpx) / 2, lpx * 0.55, lpx * 1.05); }
      cy += llh;
    }
    g.restore(); g.restore();
  };
  // Claude Code's terminal (the shared MK.term look), bigger text by default
  MKA.term = function (g, x, y, w, h, o) { MK.term(g, x, y, w, h, Object.assign({ px: 36 }, o || {})); };

  // ------------------------------------------------------------ git
  // a git graph: o.lanes [{y, color, name, x0, x1, k}], o.commits [{x, y, color, label, sub, k, big}], o.links [{x0,y0,x1,y1,k,color}]
  MKA.git = function (g, o) {
    o = o || {}; g.save();
    for (const L of o.lanes || []) { const k = L.k == null ? 1 : L.k; if (k <= 0) continue; const x1 = lerp(L.x0, L.x1, eo(clamp(k, 0, 1)));
      g.beginPath(); g.moveTo(L.x0, L.y); g.lineTo(x1, L.y); g.lineCap = 'round'; g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = L.color || TEAL; g.stroke();
      if (L.name) MK.chip(g, L.name, L.x0 + (L.nameDx || 0), L.y - 66, { px: L.px || 42, color: L.color || TEAL, align: 'left' }); }
    for (const l of o.links || []) { const k = l.k == null ? 1 : l.k; if (k <= 0) continue; const u = eo(clamp(k, 0, 1));
      const mx = lerp(l.x0, l.x1, u), my = lerp(l.y0, l.y1, u); g.beginPath(); g.moveTo(l.x0, l.y0);
      g.bezierCurveTo(l.x0 + (l.x1 - l.x0) * 0.5 * u, l.y0, mx - (l.x1 - l.x0) * 0.5 * u, my, mx, my); g.lineCap = 'round'; g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 12; g.strokeStyle = l.color || TEAL; g.stroke(); }
    for (const cm of o.commits || []) { const k = cm.k == null ? 1 : cm.k; if (k <= 0) continue; const e = back(clamp(k, 0, 1), 2), R = (cm.big ? 30 : 22) * (0.4 + 0.6 * e);
      g.beginPath(); g.arc(cm.x, cm.y, R, 0, 7); fs(g, cm.color || '#FFFFFF', 4.6);
      if (cm.label || cm.sub) { g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); const dir = cm.below ? 1 : -1, y1 = cm.y + dir * (R + 38);
        if (cm.label) MKA.text(g, cm.label, cm.x, y1, { px: cm.px || 40, mono: true, w: 700, align: 'center', color: cm.labelColor || INK });
        if (cm.sub) MKA.text(g, cm.sub, cm.x, cm.label ? y1 + dir * 56 : y1, { px: cm.subPx || 46, w: 800, align: 'center', color: cm.subColor || TEAL_D, maxW: cm.subMax });
        g.restore(); } }
    g.restore();
  };

  // ------------------------------------------------------------ the repository as a building
  // (x, y): the ground under its left corner; s scale (1 = 1560 px wide, 880 tall). Returns geometry in world px.
  // o: names (two-line plates), lit (door index lit), open {i: 0..1}, inside {i: fn(g, rect)}, window(g, rect) (the studio upstairs),
  //    strip 0..1 (the commit strip fills bottom to top; stripA its opacity), days [{label, n}], plates 0..1 (the name plates light in order, 6 = all)
  MKA.STUDIOS = [['Claude', 'Film'], ['Claude', 'Game'], ['Claude', 'YouTube'], ['Motion', 'Graphics'], ['AI', 'Film'], ['Claude', 'Blender']];
  MKA.STUDIO_COL = ['#E46F5E', '#8C6BC2', '#D9443B', '#4E8FCF', '#3E9C72', '#E89A3A'];
  MKA.buildingGeom = function (x, y, s) {
    const W = 1560 * s, H = 880 * s, gf = 440 * s, bay = W / 6, doors = [];
    for (let i = 0; i < 6; i++) { const cx = x + bay * (i + 0.5), dw = 150 * s, dh = 250 * s; doors.push({ cx, x: cx - dw / 2, y: y - dh, w: dw, h: dh, plate: { x: cx - 118 * s, y: y - dh - 150 * s, w: 236 * s, h: 128 * s } }); }
    return { x, y, W, H, top: y - H, gf, doors, win: { x: x + 300 * s, y: y - gf - 350 * s, w: 960 * s, h: 340 * s }, strip: { x: x + W + 24 * s, y: y - H + 40 * s, w: 150 * s, h: H - 40 * s } };
  };
  MKA.building = function (g, x, y, s, o) {
    o = o || {}; const G = MKA.buildingGeom(x, y, s), { W, H } = G;
    g.save();
    // the body: upper storey, cornice, ground floor
    shadow(g, x, y - H, W, H, 8, 0.18);
    rr(g, x, y - H, W, H, 8 * s); fs(g, '#EFD7B5', 4.6 * Math.max(0.6, s));
    g.fillStyle = '#E2C49B'; g.fillRect(x + 3, y - G.gf, W - 6, G.gf - 3);
    g.beginPath(); g.moveTo(x, y - G.gf); g.lineTo(x + W, y - G.gf); g.lineWidth = 4 * s; g.strokeStyle = INK; g.stroke();
    rr(g, x - 30 * s, y - H - 34 * s, W + 60 * s, 60 * s, 10 * s); fs(g, '#C7865A', 4.6 * Math.max(0.6, s));   // the cornice
    // the sign on the roof
    const sw = 760 * s, sh = 130 * s, sx = x + W / 2 - sw / 2, sy = y - H - 34 * s - sh - 26 * s;
    for (const px of [sx + 80 * s, sx + sw - 80 * s]) { g.fillStyle = INK; g.fillRect(px - 5 * s, sy + sh, 10 * s, 30 * s); }
    rr(g, sx, sy, sw, sh, 24 * s); fs(g, TEAL, 4.6 * Math.max(0.6, s));
    MKA.text(g, 'cines-engine', x + W / 2, sy + sh / 2 + 4 * s, { px: 92 * s, w: 900, align: 'center', color: '#FFF8EC' });
    // the studio window upstairs (the desk lives here) and two small windows
    const wr = G.win; rr(g, wr.x - 14 * s, wr.y - 14 * s, wr.w + 28 * s, wr.h + 28 * s, 12 * s); fs(g, '#FFF3DE', 4 * s);
    g.save(); rr(g, wr.x, wr.y, wr.w, wr.h, 6 * s); g.clip(); g.fillStyle = '#F5E2C2'; g.fillRect(wr.x, wr.y, wr.w, wr.h); if (o.window) o.window(g, wr); g.restore();
    rr(g, wr.x, wr.y, wr.w, wr.h, 6 * s); fs(g, null, 3.4 * s);
    for (const wx of [x + 90 * s, x + W - 210 * s]) { rr(g, wx, wr.y + 60 * s, 120 * s, 170 * s, 8 * s); fs(g, '#BFE0EA', 3.4 * s); g.beginPath(); g.moveTo(wx + 60 * s, wr.y + 60 * s); g.lineTo(wx + 60 * s, wr.y + 230 * s); g.moveTo(wx, wr.y + 145 * s); g.lineTo(wx + 120 * s, wr.y + 145 * s); g.lineWidth = 3 * s; g.stroke(); }
    // the six doors
    const nLit = o.plates == null ? 6 : o.plates;
    G.doors.forEach((d, i) => {
      const lit = o.lit === i || (Array.isArray(o.lit) && o.lit.includes(i)), pa = clamp(nLit - i, 0, 1);
      // the doorway: inside first
      rr(g, d.x - 12 * s, d.y - 12 * s, d.w + 24 * s, d.h + 12 * s, 10 * s); fs(g, '#FFF3DE', 3.4 * s);
      g.save(); g.beginPath(); g.rect(d.x, d.y, d.w, d.h); g.clip(); g.fillStyle = '#2A2420'; g.fillRect(d.x, d.y, d.w, d.h);
      const op = o.open && o.open[i] || 0; if (op > 0 && o.inside && o.inside[i]) { g.globalAlpha *= clamp(op * 2, 0, 1); o.inside[i](g, d); g.globalAlpha = 1; }
      g.restore();
      // the door leaf, swinging open (it narrows toward its hinge)
      const lw = d.w * (1 - 0.86 * eo(clamp(op, 0, 1)));
      g.beginPath(); g.moveTo(d.x, d.y); g.lineTo(d.x + lw, d.y + (d.w - lw) * 0.12); g.lineTo(d.x + lw, d.y + d.h - (d.w - lw) * 0.12); g.lineTo(d.x, d.y + d.h); g.closePath();
      fs(g, MKA.STUDIO_COL[i], 3.4 * s);
      if (op < 0.5) { g.beginPath(); g.arc(d.x + lw - 22 * s, d.y + d.h * 0.55, 8 * s, 0, 7); fs(g, GOLD, 2.4 * s); }
      g.beginPath(); g.rect(d.x, d.y, d.w, d.h); g.lineWidth = 3.4 * s; g.strokeStyle = INK; g.stroke();
      // the name plate
      const p = d.plate; g.save(); g.globalAlpha *= 0.35 + 0.65 * pa;
      if (lit) { rr(g, p.x - 10 * s, p.y - 10 * s, p.w + 20 * s, p.h + 20 * s, 18 * s); g.fillStyle = 'rgba(255,224,138,0.9)'; g.fill(); }
      rr(g, p.x, p.y, p.w, p.h, 14 * s); fs(g, pa >= 1 ? '#FFFDF6' : '#F3E9D8', 3.4 * s);
      const nm = (o.names || MKA.STUDIOS)[i]; MKA.text(g, nm[0], d.cx, p.y + 38 * s, { px: 46 * s, w: 900, align: 'center', color: MKA.STUDIO_COL[i], maxW: p.w - 16 * s }); MKA.text(g, nm[1], d.cx, p.y + 92 * s, { px: 46 * s, w: 900, align: 'center', color: INK, maxW: p.w - 16 * s });
      g.restore();
    });
    // the step and the pavement line
    g.fillStyle = '#C9B18E'; g.fillRect(x - 40 * s, y, W + 80 * s, 16 * s); g.beginPath(); g.rect(x - 40 * s, y, W + 80 * s, 16 * s); g.lineWidth = 3.4 * s; g.strokeStyle = INK; g.stroke();
    // the commit strip up the side: one row a day, 5 Nov at the bottom to 3 Dec at the top
    if (o.strip != null && o.strip > 0 && o.days && (o.stripA == null || o.stripA > 0)) {
      const st = G.strip, n = o.days.length, rh = st.h / n, max = Math.max(...o.days.map(d => d.n));
      g.save(); g.globalAlpha *= o.stripA == null ? 1 : o.stripA;
      rr(g, st.x, st.y, st.w, st.h, 10 * s); fs(g, '#FFFDF6', 3.4 * s);
      for (let i = 0; i < n; i++) { const u = clamp(o.strip * n - i, 0, 1); if (u <= 0) break; const d = o.days[i]; if (!d.n) continue;
        const bw = Math.max(6 * s, (st.w - 20 * s) * Math.sqrt(d.n / max)) * eo(u), by = st.y + st.h - (i + 1) * rh;
        g.fillStyle = d.n >= 300 ? ORANGE : TEAL; g.fillRect(st.x + 10 * s, by + rh * 0.18, bw, rh * 0.64); }
      g.restore();
    }
    g.restore(); return G;
  };

  // ------------------------------------------------------------ the recipe's clipboard
  // twelve numbered lines; o.items [{text, show}], o.done (ticked count, fractional animates the last tick), o.lit (index), o.glow
  // (0..1 on o.lit); o.cols 2 sets the lines in two columns (the finished recipe, read on a phone); o.slim draws each told line as a
  // bar instead of its text (the recipe as a progress column beside a step: the step's own window names the file); o.px the text.
  // o.bigLit (on by default in slim mode): the lit line's number is set large on an orange disc (o.litR, 40 px), so the step being
  // told reads on a phone. o.glyph(g, i, cx, cy, r): a small picture of what step i showed, drawn before its text (o.glyphR, 30)
  MKA.clipboard = function (g, x, y, w, h, o) {
    o = o || {}; const items = o.items || [], n = items.length || 12, cols = o.cols || 1, per = Math.ceil(n / cols); g.save();
    shadow(g, x, y, w, h, 22, 0.22); rr(g, x, y, w, h, 22); fs(g, '#9A6B43', 4.6);
    rr(g, x + 26, y + 54, w - 52, h - 80, 10); fs(g, PAPER, 3.4);
    rr(g, x + w / 2 - 110, y - 22, 220, 80, 18); fs(g, '#B9BEC6', 4.6); rr(g, x + w / 2 - 60, y - 4, 120, 26, 10); fs(g, '#8D939D', 3);
    const top = y + 90, rh = (h - 130) / per, cw = (w - 52) / cols, dr = Math.min(rh * 0.32, 34);
    if (cols > 1) for (let k = 1; k < cols; k++) { g.beginPath(); g.moveTo(x + 26 + k * cw, top); g.lineTo(x + 26 + k * cw, top + per * rh); g.lineWidth = 3; g.strokeStyle = '#E4DED3'; g.stroke(); }
    for (let i = 0; i < n; i++) {
      const col = Math.floor(i / per), x0 = x + 26 + col * cw, ry = top + (i % per) * rh, it = items[i] || {}, lit = o.lit === i, done = clamp((o.done || 0) - i, 0, 1);
      const dx = x0 + 14 + dr + 8, gr = o.glyph ? (o.glyphR || 30) : 0, tx = dx + dr + 22 + (gr ? 2 * gr + 14 : 0), tickX = x0 + cw - 18 - dr * 1.4;
      if (gr) { g.save(); g.globalAlpha *= it.show == null ? 1 : clamp(it.show, 0, 1); o.glyph(g, i, dx + dr + 22 + gr, ry + rh / 2, gr); g.restore(); }
      if (lit) { const gl = o.glow || 0; rr(g, x0 + 14, ry + 4, cw - 28, rh - 8, 12); g.fillStyle = gl > 0 ? `rgba(255,214,120,${0.6 + 0.4 * gl})` : '#FFE3B8'; g.fill(); g.lineWidth = 3.4 + 3 * gl; g.strokeStyle = ORANGE; g.stroke(); }
      g.beginPath(); g.arc(dx, ry + rh / 2, dr, 0, 7); fs(g, done >= 1 ? TEAL : (lit ? ORANGE : '#E9E2D6'), 3);
      MKA.text(g, String(i + 1), dx, ry + rh / 2 + 2, { px: Math.round(dr * 1.3), w: 900, align: 'center', color: done >= 1 || lit ? '#FFFFFF' : '#8B8172' });
      const shown = it.text && (it.show == null || it.show > 0), sa = it.show == null ? 1 : clamp(it.show, 0, 1);
      if (shown && !o.slim) { g.save(); g.globalAlpha *= sa;
        const px = o.px || Math.round(rh * 0.5);
        MKA.text(g, it.text, tx, ry + rh / 2 + 2, { px: lit ? Math.round(px * 1.08) : px, mono: true, w: lit ? 700 : 600, color: lit ? INK : '#4A5160', maxW: tickX - dr - 14 - tx }); g.restore(); }
      else { const x1 = tickX - dr - 16; g.beginPath(); g.moveTo(tx, ry + rh / 2); g.lineTo(x1, ry + rh / 2); g.lineWidth = 4; g.strokeStyle = '#E4DED3'; g.stroke();
        if (shown) { g.save(); g.globalAlpha *= sa; g.beginPath(); g.moveTo(tx, ry + rh / 2); g.lineTo(tx + (x1 - tx) * (0.55 + 0.4 * ((i * 37) % 10) / 10), ry + rh / 2); g.lineWidth = 9; g.lineCap = 'round'; g.strokeStyle = lit ? ORANGE : '#8B8172'; g.stroke(); g.restore(); } }
      if (done > 0) MKA.tick(g, tickX, ry + rh / 2, dr / 22, done);
    }
    // the step being told: its number large, over its row
    if (o.lit != null && o.lit >= 0 && o.lit < n && (o.bigLit != null ? o.bigLit : o.slim)) {
      // (over its own small disc, and no taller than the gap to the next rows' discs, so 11 and 1 stay clear of 12 and 2)
      const i = o.lit, col = Math.floor(i / per), x0 = x + 26 + col * cw, cy = top + (i % per) * rh + rh / 2, R = o.litR || Math.min(40, Math.max(dr + 8, rh - dr - 2)), cx = x0 + 14 + dr + 8 + 18;
      g.beginPath(); g.arc(cx + 5, cy + 6, R, 0, 7); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
      g.beginPath(); g.arc(cx, cy, R, 0, 7); fs(g, ORANGE, 4.6);
      MKA.text(g, String(i + 1), cx, cy + 3, { px: Math.round(R * 1.36), w: 900, align: 'center', color: '#FFFFFF', outline: 7 });
    }
    g.restore();
  };

  // ------------------------------------------------------------ the way-of-working icons (no words)
  MKA.icon = function (g, name, x, y, s, o) {
    o = o || {}; const col = o.color || TEAL; g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
    const lw = 5; const disc = () => { g.beginPath(); g.arc(0, 0, 70, 0, 7); fs(g, o.lit ? '#FFE3B8' : '#FFFDF6', lw); };
    disc();
    if (name === 'brief') { rr(g, -40, -34, 80, 54, 14); fs(g, col, lw); g.beginPath(); g.moveTo(-14, 20); g.lineTo(-24, 40); g.lineTo(4, 20); fs(g, col, lw); for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(-18 + i * 18, -7, 5, 0, 7); g.fillStyle = '#fff'; g.fill(); } }
    else if (name === 'decisions') { rr(g, -38, -42, 76, 84, 8); fs(g, PAPER, lw); g.beginPath(); g.moveTo(-38, -16); g.lineTo(38, -16); g.moveTo(-6, -42); g.lineTo(-6, 42); for (let i = 0; i < 3; i++) { g.moveTo(-38, 6 + i * 14); g.lineTo(38, 6 + i * 14); } g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke(); g.fillStyle = col; g.fillRect(-36, -40, 72, 22); }
    else if (name === 'branch') { g.beginPath(); g.moveTo(-26, 40); g.lineTo(-26, -40); g.moveTo(-26, 16); g.bezierCurveTo(-26, -6, 26, 0, 26, -28); g.lineWidth = 14; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = col; g.stroke(); for (const p of [[-26, 40], [-26, -40], [26, -30]]) { g.beginPath(); g.arc(p[0], p[1], 11, 0, 7); fs(g, '#fff', 4); } }
    else if (name === 'look') { g.beginPath(); g.moveTo(-46, 0); g.quadraticCurveTo(0, -46, 46, 0); g.quadraticCurveTo(0, 46, -46, 0); fs(g, PAPER, lw); g.beginPath(); g.arc(0, 0, 18, 0, 7); fs(g, col, 4); g.beginPath(); g.arc(0, 0, 7, 0, 7); g.fillStyle = INK; g.fill(); }
    else if (name === 'build') { g.save(); g.rotate(-0.7); rr(g, -8, -10, 16, 62, 6); fs(g, '#B9874F', 4); rr(g, -32, -40, 64, 32, 8); fs(g, '#7D8590', 4); g.restore(); }
    else if (name === 'check') { g.beginPath(); g.arc(-8, -8, 28, 0, 7); fs(g, '#DDF1F4', lw); g.beginPath(); g.moveTo(12, 12); g.lineTo(38, 38); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 8; g.strokeStyle = col; g.stroke(); }
    else if (name === 'sound') { g.beginPath(); g.moveTo(-40, -14); g.lineTo(-22, -14); g.lineTo(0, -34); g.lineTo(0, 34); g.lineTo(-22, 14); g.lineTo(-40, 14); g.closePath(); fs(g, col, 4); for (const r of [18, 34]) { g.beginPath(); g.arc(6, 0, r, -0.8, 0.8); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); } }
    else if (name === 'deliver') { rr(g, -38, -26, 76, 60, 6); fs(g, '#D8AC74', lw); g.beginPath(); g.moveTo(-38, -10); g.lineTo(38, -10); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.moveTo(0, -48); g.lineTo(0, -16); g.moveTo(-12, -28); g.lineTo(0, -16); g.lineTo(12, -28); g.lineWidth = 6; g.stroke(); }
    else if (name === 'merge') { g.beginPath(); g.moveTo(-30, -40); g.bezierCurveTo(-30, 0, 0, 0, 0, 40); g.moveTo(30, -40); g.bezierCurveTo(30, 0, 0, 0, 0, 40); g.lineWidth = 14; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = col; g.stroke(); g.beginPath(); g.arc(0, 40, 11, 0, 7); fs(g, '#fff', 4); }
    else if (name === 'ear') { g.beginPath(); g.moveTo(-4, 46); g.bezierCurveTo(-26, 46, -30, 22, -22, 8); g.bezierCurveTo(-36, -12, -28, -50, 6, -50); g.bezierCurveTo(38, -50, 46, -16, 32, 8);
      g.bezierCurveTo(22, 24, 14, 30, 10, 40); g.bezierCurveTo(6, 50, 0, 48, -4, 46); fs(g, '#F6CFA9', lw);
      g.beginPath(); g.moveTo(-10, 14); g.bezierCurveTo(-16, -6, -6, -28, 10, -26); g.bezierCurveTo(24, -24, 24, -6, 12, 4); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); }
    else if (name === 'teach') { g.beginPath(); g.moveTo(0, -26); g.lineTo(-44, -36); g.lineTo(-44, 30); g.lineTo(0, 40); g.lineTo(44, 30); g.lineTo(44, -36); g.closePath(); fs(g, PAPER, lw); g.beginPath(); g.moveTo(0, -26); g.lineTo(0, 40); g.lineWidth = 3.4; g.stroke(); MKA.star(g, 22, 2, 14); }
    g.restore();
  };

  // ------------------------------------------------------------ the question card (a choice put to the author), the quote slip
  // o.q (the question), o.options [{text}], o.pick (index), o.tap (0..1 the tap ripple), o.optPx (the options' size, 44)
  MKA.question = function (g, x, y, w, o) {
    o = o || {}; const opts = o.options || [], oh = 86, h = 150 + opts.length * (oh + 18); g.save();
    shadow(g, x, y, w, h, 22); rr(g, x, y, w, h, 22); fs(g, '#FFFDF6', 4.6);
    MKA.text(g, o.q || '', x + 40, y + 70, { px: o.qPx || 46, w: 900, maxW: w - 80 });
    opts.forEach((op, i) => { const oy = y + 130 + i * (oh + 18), pk = o.pick === i;
      rr(g, x + 34, oy, w - 68, oh, 18); fs(g, pk ? '#DDF1F4' : '#FFFFFF', 3.4); if (pk) { g.lineWidth = 6; g.strokeStyle = TEAL; g.stroke(); }
      MKA.text(g, op.text || op, x + 70, oy + oh / 2 + 2, { px: o.optPx || 44, w: pk ? 900 : 700, color: pk ? TEAL_D : '#2D3340', maxW: w - 150 });
      if (pk && o.tap > 0 && o.tap < 1) { g.beginPath(); g.arc(x + w - 120, oy + oh / 2, 20 + 70 * o.tap, 0, 7); g.lineWidth = 6; g.strokeStyle = `rgba(58,133,148,${1 - o.tap})`; g.stroke(); }
    });
    g.restore(); return { h };
  };

  // ------------------------------------------------------------ the machine (C04_17): a small box, a fan, an empty card slot
  // o.t, o.busy (the cores flicker), o.coresLit (0..1 all four cores light together), o.hlCores, o.hlRam, o.hlSlot (0..1 outlines)
  MKA.machine = function (g, x, y, s, o) {
    o = o || {}; const t = o.t || 0; g.save(); g.translate(x, y); g.scale(s, s);
    shadow(g, -330, -260, 660, 520, 30); rr(g, -330, -260, 660, 520, 30); fs(g, '#8E96A3', 5);
    rr(g, -300, -230, 600, 460, 20); fs(g, '#2E333C', 4);
    // four cores
    rr(g, -260, -190, 200, 200, 14); fs(g, '#5B6472', 4);
    const hl = (k) => { if (k > 0) { g.save(); g.globalAlpha *= k; g.lineWidth = 12; g.strokeStyle = '#FFE08A'; g.stroke(); g.restore(); } };
    rr(g, -270, -200, 220, 220, 18); hl(o.hlCores || 0);
    for (let i = 0; i < 4; i++) { const cx = -210 + (i % 2) * 100, cy = -140 + Math.floor(i / 2) * 100; rr(g, cx - 34, cy - 34, 68, 68, 8); fs(g, (o.busy && Math.sin(t * 9 + i * 1.7) > 0) ? ORANGE : '#C9D1DC', 3.4);
      if (o.coresLit > 0) { g.save(); g.globalAlpha *= clamp(o.coresLit, 0, 1); rr(g, cx - 34, cy - 34, 68, 68, 8); fs(g, '#FFE08A', 3.4); g.restore(); } }   // o.coresLit: all four at once
    rr(g, -34, -212, 136, 254, 14); hl(o.hlRam || 0);
    // memory sticks
    for (let i = 0; i < 2; i++) { rr(g, -20 + i * 70, -200, 40, 230, 6); fs(g, '#4E8F6B', 3.4); for (let j = 0; j < 5; j++) { g.fillStyle = '#1E2A22'; g.fillRect(-12 + i * 70, -180 + j * 42, 24, 22); } }
    // the fan
    g.save(); g.translate(170, -90); g.beginPath(); g.arc(0, 0, 98, 0, 7); fs(g, '#4A515C', 4); g.rotate(t * 7);
    for (let i = 0; i < 5; i++) { g.save(); g.rotate(i * Math.PI * 2 / 5); g.beginPath(); g.ellipse(0, -46, 22, 44, 0.4, 0, 7); fs(g, '#AEB6C2', 3); g.restore(); }
    g.beginPath(); g.arc(0, 0, 20, 0, 7); fs(g, '#6C7480', 3); g.restore();
    // the empty graphics slot
    g.save(); rr(g, -260, 70, 520, 110, 12); g.setLineDash([18, 14]); g.lineWidth = 5 + 5 * (o.hlSlot || 0); g.strokeStyle = '#E6B35A'; g.stroke(); g.setLineDash([]);
    g.fillStyle = `rgba(230,179,90,${0.12 + 0.25 * (o.hlSlot || 0)})`; g.fill(); g.restore();
    g.restore();
  };
  // a wall socket with a plug and a cable, and the service's name tag; o.k (0..1 plugged in)
  MKA.plug = function (g, x, y, name, o) {
    o = o || {}; const k = clamp(o.k == null ? 1 : o.k, 0, 1), col = o.color || TEAL; g.save();
    rr(g, x - 60, y - 60, 120, 120, 18); fs(g, '#FFFDF6', 4); for (const dx of [-18, 18]) { rr(g, x + dx - 7, y - 20, 14, 40, 5); fs(g, '#555', 0); }
    // the plug comes from below along its cable
    const py = y + (1 - eo(k)) * 260 + 6; g.beginPath(); g.moveTo(x, py + 40); g.bezierCurveTo(x, py + 160, x + (o.dx || 0), 980, x + (o.dx || 0), 1100); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 8; g.strokeStyle = col; g.stroke();
    rr(g, x - 40, py - 24, 80, 70, 14); fs(g, col, 4);
    if (o.label !== false) MK.chip(g, name, x, y - 108, { px: o.px || 44, color: col });
    g.restore();
  };
  // a locked box (the keys, outside the building)
  MKA.lockbox = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.arc(0, -120, 54, Math.PI, 0); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#A9AEB6'; g.stroke();
    rr(g, -130, -120, 260, 200, 22); fs(g, '#6E5893', 5); rr(g, -32, -64, 64, 84, 14); fs(g, GOLD, 4); g.beginPath(); g.arc(0, -36, 11, 0, 7); g.fillStyle = INK; g.fill(); g.fillRect(-4, -36, 8, 30);
    g.restore();
  };

  // ------------------------------------------------------------ clips
  // under a clip (the real video lands on top after the render): the frame and the clip's first frame as a still, so a strip
  // and any frame show what plays there. o.bezel as MK.clipFrame; o.img the still; o.black (letterbox the rest of the frame)
  MKA.clipStill = function (c, clip, img, o) {
    o = o || {}; const g = c.g, [x, y, w, h] = clip.rect;
    if (o.black) { g.save(); c.screen(); g.fillStyle = '#000'; g.fillRect(0, 0, 1920, 1080); g.restore(); }
    if (o.bezel !== 'none' || !o.black) MK.clipFrame(c, clip, { bezel: o.bezel || 'none' });
    g.save(); c.screen(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[img], x, y, w, h, 'cover'); g.restore();
  };



  // the sky and the street outside the building (world space): a soft blue, two clouds, a pavement from y 1040
  MKA.sky = function (g, o) {
    o = o || {}; const gr = g.createLinearGradient(0, -600, 0, 1080); gr.addColorStop(0, '#8CCBE2'); gr.addColorStop(1, '#DDF0F2'); g.fillStyle = gr; g.fillRect(-1200, -1400, 4320, 2880);
    for (const [cx, cy, s] of [[260, 170, 1], [1650, 120, 0.8], [1180, 300, 0.6], [520, -250, 0.9], [1450, -170, 1.1], [-150, -60, 0.8]]) { g.save(); g.translate(cx, cy); g.scale(s, s); g.beginPath(); g.arc(-70, 10, 50, 0, 7); g.arc(0, -10, 70, 0, 7); g.arc(80, 12, 48, 0, 7); g.rect(-120, 10, 250, 50); g.fillStyle = '#FFFFFF'; g.fill(); g.restore(); }
    g.fillStyle = '#B9C7A0'; g.fillRect(-1200, 1040, 4320, 1200); g.fillStyle = '#D8CDB8'; g.fillRect(-1200, 1040, 4320, 26);
  };


  // an arrow from (x0, y0) to (x1, y1), drawn to k (0..1), ink-outlined
  MKA.arrow = function (g, x0, y0, x1, y1, k, o) {
    o = o || {}; if (k <= 0) return; const u = MKA.eo(clamp(k, 0, 1)), x = lerp(x0, x1, u), y = lerp(y0, y1, u), a = Math.atan2(y1 - y0, x1 - x0), L = o.head || 30;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    for (const [lw, col] of [[o.w ? o.w + 9 : 19, INK], [o.w || 10, o.color || ORANGE]]) {
      g.beginPath(); g.moveTo(x0, y0); g.lineTo(x - Math.cos(a) * L * 0.5, y - Math.sin(a) * L * 0.5); g.lineWidth = lw; g.strokeStyle = col; g.stroke();
      g.beginPath(); g.moveTo(x, y); g.lineTo(x - Math.cos(a - 0.5) * L, y - Math.sin(a - 0.5) * L); g.lineTo(x - Math.cos(a + 0.5) * L, y - Math.sin(a + 0.5) * L); g.closePath();
      if (col === INK) { g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); } else { g.fillStyle = col; g.fill(); }
    }
    g.restore();
  };
  // a wall shelf (plank and two brackets), top at y
  MKA.shelf = (g, x, y, w) => MK.shelf(g, x, y, w);

  // ------------------------------------------------------------ the desk of chapter 1 (and chapter 4): the laptop, the three gifts
  // world coordinates on the studio; o.sheet / o.phones / o.book: drop progress 0..1 (or null to leave out), o.hero (fig options
  // merged over the default, or false), o.screen(g, r) the laptop's content (default: Claude Code's terminal, waiting)
  // (the laptop sits 255 px in from the right edge, so a slow push keeps it 60 px clear and C01 can frame its screen full size
  // without leaving the room; the sheet, the headphones and the book stand apart, none touching the laptop)
  MKA.DESK = { x: 330, y: 790, w: 1700, floor: 990, laptop: { cx: 1600, sw: 370 }, sheet: { x: 370, y: 545, w: 520 }, phones: { x: 1040, y: 732, s: 0.72 }, book: { x: 1265, y: 658, s: 0.62 }, hero: { x: 180, s: 0.78 } };
  MKA.deskScene = function (c, o) {
    o = o || {}; const g = c.g, D = MKA.DESK, t = c.t;
    MKA.studio(c);
    if (o.hero !== false) c.fig('hero', Object.assign({ x: D.hero.x, y: 1012, s: D.hero.s, face: 1, pose: 'stand', expr: 'happy', turn: 0.4, look: [1, 0.2] }, o.hero || {}));
    MKA.desk(g, D.x, D.y, D.w, D.floor);
    MKA.laptop(g, D.laptop.cx, D.y, D.laptop.sw, { content: o.screen || ((gg, r) => MKA.miniTerm(gg, r, t)) });
    const fall = (k, fn) => { if (k == null || k <= 0) return; const u = Math.min(1, k), y = u < 0.75 ? -(1 - Math.pow(u / 0.75, 2)) * 620 : Math.sin((u - 0.75) / 0.25 * Math.PI) * -14; g.save(); g.translate(0, y); g.globalAlpha *= Math.min(1, u * 4); fn(); g.restore(); };
    fall(o.sheet, () => MKA.sheet(g, D.sheet.x, D.sheet.y, D.sheet.w, { rot: -0.02 }));
    fall(o.phones, () => MKA.headphones(g, D.phones.x, D.phones.y, D.phones.s, { label: 'earshot', px: 84 }));
    fall(o.book, () => MKA.book(g, D.book.x, D.book.y, D.book.s, { pages: o.pages || 0 }));
  };
  // a tiny Claude Code window filling a laptop screen (decor: the title bar and a cursor)
  MKA.miniTerm = function (g, r, t) {
    g.fillStyle = '#1F232B'; g.fillRect(r.x, r.y, r.w, r.h); const bh = r.h * 0.16; g.fillStyle = '#343A45'; g.fillRect(r.x, r.y, r.w, bh);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { g.beginPath(); g.arc(r.x + bh * 0.6 + i * bh * 0.6, r.y + bh / 2, bh * 0.18, 0, 7); g.fillStyle = cc; g.fill(); });
    MKA.text(g, 'Claude Code', r.x + r.w / 2, r.y + bh / 2 + 1, { px: bh * 0.55, w: 800, align: 'center', color: '#C9D1DC' });
    const px = r.h * 0.085; for (let i = 0; i < 4; i++) { g.fillStyle = i === 0 ? '#F2C37A' : '#5D6675'; g.fillRect(r.x + r.w * 0.06, r.y + bh + px * (1.2 + i * 1.6), r.w * [0.3, 0.7, 0.55, 0.62][i], px * 0.7); }
    if (Math.floor((t || 0) * 2) % 2 === 0) { g.fillStyle = '#F2C37A'; g.fillRect(r.x + r.w * 0.06, r.y + bh + px * 7.6, px * 0.6, px); }
  };

  // ------------------------------------------------------------ the opening room (C00's title shot and C01's first shot)
  // One staging for both, so the cut from the title into chapter 1 changes nothing but the title and the posters: the studio
  // room, the author's empty chair in the middle (the author is never drawn; their place is the chair), the desk with Claude's
  // laptop at right, you at left. o.chairGlow 0..1 (a warm light on the chair: "one film-maker"), o.lap 0..1 (the laptop wakes:
  // "and Claude"), o.hero (fig options merged over the default, or false). World coordinates; returns the anchors.
  MKA.OPEN = { posters: [{ x: 220, y: 140, w: 580, h: 326 }, { x: 1120, y: 140, w: 580, h: 326 }], chair: { x: 960, y: 1000, s: 0.5 },
    desk: { x: 1360, y: 800, w: 380, floor: 990 }, laptop: { cx: 1550, sw: 250 }, hero: { x: 250, y: 1012, s: 0.5 } };
  MKA.openingRoom = function (c, o) {
    o = o || {}; const g = c.g, t = c.t, L = MKA.OPEN; MK.room(c);
    const gl = clamp(o.chairGlow || 0, 0, 1);
    if (gl > 0) {   // a spotlight from above: a cone of warm light down to the chair, a pool on the floor, the wall behind it lit
      g.save(); g.globalAlpha *= gl;
      const cx = L.chair.x, fy = L.chair.y;
      g.fillStyle = 'rgba(40,30,20,0.10)'; g.fillRect(0, 0, 1920, 1080);   // the rest of the room dims a little
      const cg = g.createLinearGradient(0, 0, 0, fy); cg.addColorStop(0, 'rgba(255,238,170,0.0)'); cg.addColorStop(0.25, 'rgba(255,238,170,0.55)'); cg.addColorStop(1, 'rgba(255,238,170,0.7)');
      g.beginPath(); g.moveTo(cx - 70, 0); g.lineTo(cx + 70, 0); g.lineTo(cx + 260, fy + 10); g.lineTo(cx - 260, fy + 10); g.closePath(); g.fillStyle = cg; g.fill();
      const rg = g.createRadialGradient(cx, 760, 40, cx, 760, 380); rg.addColorStop(0, 'rgba(255,240,180,0.85)'); rg.addColorStop(1, 'rgba(255,240,180,0)');
      g.fillStyle = rg; g.fillRect(cx - 400, 380, 800, 640);
      g.beginPath(); g.ellipse(cx, fy + 6, 270, 40, 0, 0, 7); g.fillStyle = 'rgba(255,244,200,0.85)'; g.fill(); g.restore();
    }
    // the chair rises a touch as its light comes up (a small lift and settle), so "one film-maker" lands on it
    const lift = gl > 0 && gl < 1 ? Math.sin(gl * Math.PI) * 0.06 : 0;
    g.save(); g.translate(L.chair.x, L.chair.y); g.scale(1 + lift, 1 + lift); g.translate(-L.chair.x, -L.chair.y);
    const A = { chair: MK.chair(g, L.chair.x, L.chair.y, L.chair.s, {}) }; g.restore();
    if (o.hero !== false) A.hero = c.fig('hero', Object.assign({ x: L.hero.x, y: L.hero.y, s: L.hero.s, face: 1, pose: 'stand', expr: 'neutral', turn: 0.35, look: [0.6, -0.5] }, o.hero || {}));
    MK.desk(g, L.desk.x, L.desk.y, L.desk.w, L.desk.floor);
    const lit = clamp(o.lap || 0, 0, 1);
    A.laptop = MK.laptop(g, L.laptop.cx, L.desk.y, L.laptop.sw, { content: (gg, r) => { if (lit > 0) { gg.save(); gg.globalAlpha *= lit; MKA.miniTerm(gg, r, t); gg.restore(); } } });
    if (lit > 0) { g.save(); g.globalAlpha *= lit; MK.chip(g, 'Claude Code', L.laptop.cx, 872 + 16 * (1 - lit), { px: 48, color: DARK }); g.restore(); }
    return A;
  };

  // ------------------------------------------------------------ small marks
  // the Copy-this mark: a miniature of MK.copyCard's orange tile with its star (C02: one beside each chapter that ends on the card);
  // (x, y) its centre, size its side; k 0..1 drops it in (a small settle)
  MKA.copyMark = function (g, x, y, size, k) {
    k = k == null ? 1 : clamp(k, 0, 1); if (k <= 0) return; const e = back(k, 1.6), s = size * (0.5 + 0.5 * e) / 2;
    g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(x, y - (1 - eo(k)) * 26);
    rr(g, -s + 4, -s + 5, 2 * s, 2 * s, s * 0.3); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, -s, -s, 2 * s, 2 * s, s * 0.3); fs(g, ORANGE, 3.4);
    MK.star(g, 0, 1, s * 0.62, { fill: '#FFE08A', lw: 2.6 });
    g.restore();
  };
  // a dimmed drawing that stays solid: fn(q) is drawn into an offscreen layer, washed toward the colour wash by 1 - a (only where it
  // drew), and laid down opaque, so nothing behind it shows through (C04's chair: the wall's rail never shows through its back).
  // Without wash the layer is laid down at alpha a (one layer, so its own parts do not show through each other). (x, y, w, h): the
  // area fn draws in, in the current transform's units; the layer is made at the transform's scale, so it stays sharp under a push
  const GHOST = {};
  MKA.ghost = function (g, x, y, w, h, a, fn, wash) {
    if (a >= 0.999) { fn(g); return; }
    const m = g.getTransform(), sc = Math.max(1, Math.hypot(m.a, m.b)), W = Math.ceil(w * sc), H = Math.ceil(h * sc), key = W + 'x' + H;
    let cv = GHOST[key]; if (!cv) { cv = GHOST[key] = document.createElement('canvas'); cv.width = W; cv.height = H; }
    const q = cv.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, W, H);
    q.scale(sc, sc); q.translate(-x, -y); fn(q);
    if (wash) { q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-atop'; q.globalAlpha = clamp(1 - a, 0, 1); q.fillStyle = wash; q.fillRect(0, 0, W, H); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; }
    g.save(); if (!wash) g.globalAlpha *= a; g.drawImage(cv, x, y, w, h); g.restore();
  };

  // ------------------------------------------------------------ the title (C00's last beat, lifted away in C01)
  // the video's title on the studio wall: lands at t0 (a quick drop and settle); k 1..0 lifts it away (chapter 1's first beat)
  MKA.title = function (c, t0, k) {
    const g = c.g, t = c.t; if (k <= 0) return; const u = MKA.seg(t, t0, t0 + 0.32), e = MKA.eo(u), s = 1.25 - 0.25 * e;
    g.save(); g.globalAlpha *= Math.min(1, u * 3) * Math.min(1, k * 1.5); g.translate(960, 350 - (1 - k) * 520); g.scale(s, s);
    MK.titleLockup(g, 0, 0, 1);   // the one title lock-up (film/mk.js)
    g.restore();
  };

  window.MKA = MKA;
})();
