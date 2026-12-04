/* making-of staging helpers owned by team member b (see design/BUILD.md): C05-C10, The Weight of Heaven.
   Drawn in the kits' look (flat fills, an even ink outline, Nunito). Everything from t; nothing random.
     MKB.bg(c, color)                       the plain set in a colour
     MKB.hero(c, o)                         the hero ("you") with idle life (breath); o = c.fig's options
     MKB.photo(g, name, x, y, w, h, o)      a real still as a print: white border, shadow, o.rot (deg), o.a, o.fit, o.zoom, o.grey, o.dim
     MKB.clip(c, clip, still, o)            a clip's frame (bezel) with its first frame drawn under it (the video lands on top)
     MKB.text / MKB.fit                     plain text (shrunk to o.maxW), MKB.fit returns the px that fits
     MKB.chair(g, x, y, s, o)               an empty director's chair: o.icon 'camera' | 'book', o.name on the back
     MKB.icon(g, kind, x, y, s, o)          camera, book, lamp, eye, film, check, cross, thumbDown, pause, play, lock, coin, note
     MKB.diagram(g, kind, x, y, w, h, o)    the twelve composition diagrams (o.k draws it in), and 'vast' (a small figure in a huge frame)
     MKB.crane(g, x, y, s, k)               a ship's crane setting a load down on a quay (k 0..1, landing at 0.82)
     MKB.plan(g, x, y, s, k, o)             the plan view of the wheel wide: k 0 = as made (square on), 1 = depth (angled, a shoulder near)
     MKB.ticks(g, x, y, rows, t, o)         rows that slide in, each with a tick (rows [{text, t0, ok}]); o.drop drops them at o.dropT
     MKB.envelope, MKB.meter, MKB.plug, MKB.bin, MKB.shelf, MKB.padlock, MKB.can, MKB.sleeve, MKB.tag, MKB.page, MKB.options, MKB.wave
     MKB.equals (two bars), MKB.cursor (a pointer, o press), MKB.template (the auteur template, its lit row enlarged)
     MKB.withheld(g, x, y, w, h, o)         "not shown": a frosted card with a padlock (o.label beside it), for withheld frames
*/
(function () {
  'use strict';
  const MKB = {};
  const INK = '#1c1c1c', FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  const C = { teal: '#3A8594', tealD: '#28606C', orange: '#EC9547', cream: '#FFF6E6', paper: '#FFFFFF', red: '#D9443B', green: '#4FA866',
    grey: '#8A8F99', slate: '#2E323A', gold: '#C8A45A', yellow: '#FFE08A', wood: '#9A6B43', sky: '#DCE8EE', lilac: '#E8D6F2' };
  MKB.C = C; MKB.INK = INK; MKB.FONT = FONT; MKB.MONO = MONO;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, u) => a + (b - a) * u;
  const seg = (t, a, b, e) => FILM.seg(t, a, b, e);
  MKB.seg = seg;
  function rr(g, x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function ink(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw !== 0) { g.lineWidth = lw || 4.6; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  MKB.rr = rr; MKB.ink = ink;
  const shadow = (g, x, y, w, h, r) => { rr(g, x + 12, y + 14, w, h, r || 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); };

  // ------------------------------------------------------------ set and hero
  MKB.bg = (c, color) => c.set('plain', { color: color || '#F4C98E' });
  // the hero ("you"): breathing, blinking (automatic); o.x, o.y feet, o.s scale; any c.fig option passes through
  MKB.hero = function (c, o) {
    o = Object.assign({ s: 0.6, face: 1, pose: 'stand', expr: 'neutral' }, o || {});
    const idle = { dy: -FILM.breath(c.t, o.seed || 2) * o.s * 1.4 };
    if (o.turn == null) idle.turn = 0.08 * FILM.wob(c.t, 0.21, 41);
    return c.fig('hero', Object.assign(idle, o));
  };
  // a slow ease from a to b between t0 and t1 (for drifting objects)
  MKB.drift = (t, t0, t1, a, b, e) => lerp(a, b, seg(t, t0, t1, e || 'inOutSine'));
  // slide in: { k (0..1 eased), a (alpha), dy (px remaining) } from t0 over d s, from `from` px
  MKB.slide = function (t, t0, d, from) { const k = seg(t, t0, t0 + (d || 0.45), 'outCubic'); return { k, a: clamp(k * 2.2, 0, 1), d: (1 - k) * (from == null ? 80 : from), on: t >= t0 }; };
  MKB.fadeOut = (t, t1, d) => 1 - seg(t, t1 - (d || 0.3), t1);

  // ------------------------------------------------------------ text
  MKB.fit = function (g, text, px, maxW, weight, font) { g.save(); let p = px; g.font = (weight || 800) + ' ' + p + 'px ' + (font || FONT); while (maxW && p > 20 && g.measureText(text).width > maxW) { p -= 2; g.font = (weight || 800) + ' ' + p + 'px ' + (font || FONT); } g.restore(); return p; };
  MKB.text = function (g, text, x, y, o) {
    o = o || {}; const px = o.maxW ? MKB.fit(g, text, o.px || 48, o.maxW, o.weight, o.font) : (o.px || 48);
    g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + (o.font || FONT); g.textAlign = o.align || 'center'; g.textBaseline = o.base || 'middle';
    if (o.a != null) g.globalAlpha *= o.a;
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = px * 0.16; g.strokeStyle = INK; g.strokeText(text, x, y); }
    g.fillStyle = o.color || INK; g.fillText(text, x, y); g.restore(); return px;
  };
  MKB.wrap = function (g, text, maxW, px, weight, font) { g.save(); g.font = (weight || 700) + ' ' + px + 'px ' + (font || FONT); const lines = []; let cur = ''; for (const wd of text.split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (g.measureText(tr).width > maxW && cur) { lines.push(cur); cur = wd; } else cur = tr; } if (cur) lines.push(cur); g.restore(); return lines; };
  MKB.chip = (g, text, x, y, o) => MK.chip(g, text, x, y, Object.assign({ px: 40 }, o || {}));

  // ------------------------------------------------------------ real stills
  // a real still as a print (white border, shadow), centred transform for rotation; o.border 0 for a bare picture
  MKB.photo = function (g, name, x, y, w, h, o) {
    o = o || {}; const b = o.border == null ? 12 : o.border; if ((o.a == null ? 1 : o.a) <= 0.001) return;
    g.save(); g.globalAlpha *= o.a == null ? 1 : o.a; g.translate(x + w / 2, y + h / 2); if (o.rot) g.rotate(o.rot * Math.PI / 180); if (o.s) g.scale(o.s, o.s); g.translate(-w / 2, -h / 2);
    if (o.shadow !== false) shadow(g, -b, -b, w + 2 * b, h + 2 * b, 6);
    if (b) { rr(g, -b, -b, w + 2 * b, h + 2 * b, 6); ink(g, o.frame || C.paper, 3.4); }
    g.save(); g.beginPath(); g.rect(0, 0, w, h); g.clip(); if (o.grey) g.filter = 'grayscale(' + o.grey + ')';
    const im = MK.img[name];
    if (o.crop && im) { const [fx, fy, fw, fh] = o.crop; g.drawImage(im, fx * im.width, fy * im.height, fw * im.width, fh * im.height, 0, 0, w, h); }   // o.crop: a part of the image [x, y, w, h] in fractions
    else MK.drawImg(g, im, 0, 0, w, h, o.fit || 'cover', o.zoom);
    g.filter = 'none';
    if (o.dim) { g.fillStyle = 'rgba(12,14,20,' + o.dim + ')'; g.fillRect(0, 0, w, h); }
    g.restore(); g.beginPath(); g.rect(0, 0, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  };
  // an image drawn with its own aspect inside (x, y, w, h), centred; returns the rect it filled
  MKB.contain = function (g, name, x, y, w, h, o) {
    o = o || {}; const im = MK.img[name]; if (!im) { MKB.photo(g, name, x, y, w, h, o); return { x, y, w, h }; }
    const k = Math.min(w / im.width, h / im.height), dw = im.width * k, dh = im.height * k, r = { x: x + (w - dw) / 2, y: y + (h - dh) / 2, w: dw, h: dh };
    MKB.photo(g, name, r.x, r.y, r.w, r.h, Object.assign({}, o, { fit: 'cover' })); return r;
  };
  // a clip's frame and a still of it under the video (so the strip and the frames before/after the insert show the picture)
  MKB.clip = function (c, clip, still, o) {
    o = o || {}; const g = c.g, [x, y, w, h] = clip.rect; MK.clipFrame(c, clip, { bezel: o.bezel || 'frame' });
    g.save(); c.screen(); g.beginPath(); g.rect(x, y, w, h); g.clip(); if (still) MK.drawImg(g, MK.img[still], x, y, w, h, 'cover'); g.restore();
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + (o.bezel === 'none' ? 0 : 14) + 52, { px: o.labelPx || 48, color: o.labelColor || C.teal });
  };

  // ------------------------------------------------------------ icons
  MKB.icon = function (g, kind, x, y, s, o) {
    o = o || {}; s = s || 1; g.save(); g.translate(x, y); g.scale(s, s); if (o.a != null) g.globalAlpha *= o.a; if (o.rot) g.rotate(o.rot);
    const col = o.color;
    if (kind === 'camera') {
      rr(g, -60, -34, 96, 68, 10); ink(g, col || '#4A4F59', 4.6);
      g.beginPath(); g.moveTo(36, -14); g.lineTo(66, -30); g.lineTo(66, 30); g.lineTo(36, 14); g.closePath(); ink(g, '#3D414A', 4.6);
      g.beginPath(); g.arc(-36, -52, 18, 0, 7); ink(g, '#5B616C', 4); g.beginPath(); g.arc(4, -52, 18, 0, 7); ink(g, '#5B616C', 4);
      g.beginPath(); g.arc(-12, 0, 16, 0, 7); ink(g, '#9CC9CF', 3.4);
    } else if (kind === 'book') {
      g.beginPath(); g.moveTo(0, -30); g.quadraticCurveTo(-34, -46, -70, -36); g.lineTo(-70, 40); g.quadraticCurveTo(-34, 30, 0, 44); g.closePath(); ink(g, col || '#FFF6E6', 4.6);
      g.beginPath(); g.moveTo(0, -30); g.quadraticCurveTo(34, -46, 70, -36); g.lineTo(70, 40); g.quadraticCurveTo(34, 30, 0, 44); g.closePath(); ink(g, col || '#FFF6E6', 4.6);
      g.lineWidth = 3; g.strokeStyle = '#9AA0AA'; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-58, -18 + i * 14); g.lineTo(-12, -14 + i * 14); g.moveTo(12, -14 + i * 14); g.lineTo(58, -18 + i * 14); g.stroke(); }
    } else if (kind === 'check' || kind === 'cross') {
      g.beginPath(); g.arc(0, 0, 34, 0, 7); ink(g, col || (kind === 'check' ? C.green : C.red), 4.6);
      g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
      if (kind === 'check') { g.moveTo(-15, 1); g.lineTo(-4, 13); g.lineTo(17, -12); } else { g.moveTo(-12, -12); g.lineTo(12, 12); g.moveTo(12, -12); g.lineTo(-12, 12); }
      g.stroke();
    } else if (kind === 'thumbDown') {
      g.save(); g.rotate(Math.PI); g.translate(0, -6);
      rr(g, -46, -6, 26, 58, 6); ink(g, '#5B616C', 4.6);
      g.beginPath(); g.moveTo(-18, -2); g.lineTo(-4, -44); g.quadraticCurveTo(6, -62, 16, -48); g.lineTo(10, -14); g.lineTo(40, -14); g.quadraticCurveTo(54, -12, 50, 2); g.lineTo(40, 48); g.quadraticCurveTo(36, 54, 26, 54); g.lineTo(-18, 54); g.closePath(); ink(g, col || '#F6C7A0', 4.6);
      g.restore();
    } else if (kind === 'pause' || kind === 'play') {
      g.beginPath(); g.arc(0, 0, 70, 0, 7); ink(g, col || 'rgba(28,28,28,0.78)', 5);
      g.fillStyle = '#FFFFFF'; if (kind === 'pause') { rr(g, -26, -32, 18, 64, 4); g.fill(); rr(g, 8, -32, 18, 64, 4); g.fill(); } else { g.beginPath(); g.moveTo(-18, -34); g.lineTo(34, 0); g.lineTo(-18, 34); g.closePath(); g.fill(); }
    } else if (kind === 'lamp') {
      g.beginPath(); g.moveTo(-26, 30); g.lineTo(26, 30); g.lineTo(18, -4); g.lineTo(-18, -4); g.closePath(); ink(g, col || '#E0A050', 4.6);
      g.beginPath(); g.moveTo(-8, -4); g.quadraticCurveTo(-14, -30, 0, -44); g.quadraticCurveTo(14, -30, 8, -4); g.closePath(); ink(g, '#FFE08A', 3.4);
    } else if (kind === 'eye') {
      g.beginPath(); g.moveTo(-50, 0); g.quadraticCurveTo(0, -40, 50, 0); g.quadraticCurveTo(0, 40, -50, 0); g.closePath(); ink(g, '#FFFFFF', 4.6);
      g.beginPath(); g.arc(0, 0, 16, 0, 7); ink(g, INK, 0);
    } else if (kind === 'note') {
      g.beginPath(); g.ellipse(-14, 26, 16, 12, -0.4, 0, 7); ink(g, col || INK, 3); g.fillStyle = col || INK; g.fillRect(-2, -38, 6, 64); g.beginPath(); g.moveTo(4, -38); g.quadraticCurveTo(30, -26, 24, -6); g.lineWidth = 6; g.strokeStyle = col || INK; g.stroke();
    } else if (kind === 'mute') {
      g.beginPath(); g.moveTo(-44, -16); g.lineTo(-24, -16); g.lineTo(0, -40); g.lineTo(0, 40); g.lineTo(-24, 16); g.lineTo(-44, 16); g.closePath(); ink(g, col || '#FFFFFF', 4.6);
      g.lineWidth = 8; g.strokeStyle = C.red; g.lineCap = 'round'; g.beginPath(); g.moveTo(16, -18); g.lineTo(46, 18); g.moveTo(46, -18); g.lineTo(16, 18); g.stroke();
    } else if (kind === 'coin') {
      g.beginPath(); g.arc(0, 0, 30, 0, 7); ink(g, '#F2C14E', 4.6); g.beginPath(); g.arc(0, 0, 20, 0, 7); g.lineWidth = 3; g.strokeStyle = '#B8862B'; g.stroke();
      MKB.text(g, '$', 0, 2, { px: 30, weight: 900, color: '#8A6418' });
    }
    g.restore();
  };

  // ------------------------------------------------------------ the director's chair (the author is never drawn: an empty chair)
  MKB.chair = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); const wood = '#8B5E3C', cloth = o.cloth || C.teal;
    // back legs, then the crossed front legs, the seat, the arms, the back panel
    g.lineCap = 'round';
    const leg = (x1, y1, x2, y2) => { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 13; g.strokeStyle = wood; g.stroke(); };
    leg(-110, -430, -110, -200); leg(110, -430, 110, -200);
    leg(-120, 0, 120, -210); leg(120, 0, -120, -210);
    leg(-130, -200, -130, 0); leg(130, -200, 130, 0);
    rr(g, -150, -232, 300, 40, 8); ink(g, cloth, 4.6);   // seat
    rr(g, -170, -320, 50, 18, 6); ink(g, wood, 4); rr(g, 120, -320, 50, 18, 6); ink(g, wood, 4);   // arms
    leg(-145, -310, -145, -215); leg(145, -310, 145, -215);
    rr(g, -130, -440, 260, 96, 10); ink(g, cloth, 4.6);   // back
    if (o.icon) MKB.icon(g, o.icon, 0, -392, 0.62, { color: o.iconColor });
    if (o.name) MKB.text(g, o.name, 0, -392, { px: 40, weight: 900, color: '#FFFFFF', maxW: 230 });
    g.restore();
  };

  // the author's chair (the author is never drawn): the shared black chair when the film has one, else this file's chair in
  // black with the name on its back. o.name (default OSITA MILES); returns {x, y, s, seat: [x, y], back: [x, y]} for what lands on it
  MKB.authorChair = function (g, x, y, s, o) {
    o = o || {};   // o.name 'OSITA MILES' only where the film teaches whose chair it is (C05)
    if (MK.chair) { const r = MK.chair(g, x, y, s * 0.78, o); if (r) return r; }   // the shared chair: s 1 = 600 px tall (this file's chair: 440)
    else MKB.chair(g, x, y, s, { name: o.name, cloth: '#24272D' });
    return { x, y, s, seat: [x, y - 212 * s], back: [x, y - 392 * s] };
  };
  // a moving clip's frame: the dark-bezel monitor (the film's standard for clips) with a still of it under the video
  MKB.monitor = (c, clip, still, o) => MKB.clip(c, clip, still, Object.assign({ bezel: 'monitor' }, o || {}));

  // ------------------------------------------------------------ a tiny person (diagrams)
  MKB.person = function (g, x, y, h, col, o) {
    o = o || {}; const r = h * 0.16; g.save(); g.fillStyle = col || INK;
    g.beginPath(); g.arc(x, y - h + r, r, 0, 7); g.fill();
    rr(g, x - h * 0.17, y - h + r * 2.1, h * 0.34, h * 0.5, h * 0.12); g.fill();
    g.fillRect(x - h * 0.12, y - h * 0.42, h * 0.09, h * 0.42); g.fillRect(x + h * 0.03, y - h * 0.42, h * 0.09, h * 0.42);
    g.restore();
  };
  // ------------------------------------------------------------ the composition diagrams (drawn in the kit; no film frames)
  const DIA = { bg: '#F3E9D8', line: '#2D3340', fig: '#28606C', far: '#B9C3CC', dark: '#3D414A', acc: '#EC9547' };
  MKB.DIA_NAMES = { symmetry: 'SYMMETRY', leading: 'LEADING LINES', depth: 'DEPTH', thirds: 'THIRDS', negative: 'NEGATIVE SPACE', frame: 'FRAME IN A FRAME',
    shoulder: 'OVER THE SHOULDER', silhouette: 'SILHOUETTE', spiral: 'SPIRAL', diagonal: 'DIAGONAL', triangle: 'TRIANGLE', radial: 'RADIAL' };
  MKB.diagram = function (g, kind, x, y, w, h, o) {
    o = o || {}; const k = o.k == null ? 1 : o.k; g.save();
    rr(g, x, y, w, h, 10); ink(g, o.bg || DIA.bg, 4.6); g.save(); rr(g, x, y, w, h, 10); g.clip(); g.translate(x, y);
    const L = (pts, lw, col, dash) => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0] * w, p[1] * h) : g.moveTo(p[0] * w, p[1] * h)); g.lineWidth = lw || 4; g.strokeStyle = col || DIA.line; g.setLineDash(dash || []); g.stroke(); g.setLineDash([]); };
    const P = (fx, fy, fh, col) => MKB.person(g, fx * w, fy * h, fh * h, col || DIA.fig);
    const hz = 0.62;
    if (kind === 'symmetry') {
      L([[0.5, 0], [0.5, 1]], 3, DIA.acc, [10, 10]);
      for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { const cx = 0.5 + sd * (0.16 + i * 0.12); g.beginPath(); g.rect((cx - 0.035) * w, 0.12 * h, 0.07 * w, 0.76 * h); g.fillStyle = '#D9CBB2'; g.fill(); g.lineWidth = 3; g.strokeStyle = DIA.line; g.stroke(); }
      P(0.5, 0.86, 0.3 * k);
    } else if (kind === 'leading') {
      const vx = 0.66, vy = 0.42; for (const p of [[0, 1], [0, 0.72], [0.25, 1], [1, 1], [1, 0.8], [0, 0.1], [1, 0.05]]) L([p, [lerp(p[0], vx, k), lerp(p[1], vy, k)]], 3.4);
      P(vx, vy + 0.08, 0.14);
    } else if (kind === 'depth') {
      g.fillStyle = DIA.far; g.beginPath(); g.moveTo(0, hz * h); g.lineTo(0.3 * w, 0.32 * h); g.lineTo(0.55 * w, hz * h); g.lineTo(0.8 * w, 0.4 * h); g.lineTo(w, hz * h); g.lineTo(w, h); g.lineTo(0, h); g.fill();
      P(0.6, 0.8, 0.28); g.fillStyle = DIA.dark; g.beginPath(); g.ellipse(0.1 * w, 1.05 * h, 0.22 * w, 0.62 * h, 0, 0, 7); g.fill();
    } else if (kind === 'thirds') {
      for (const f of [1 / 3, 2 / 3]) { L([[f, 0], [f, 1]], 2.6, DIA.acc, [8, 8]); L([[0, f], [1, f]], 2.6, DIA.acc, [8, 8]); }
      P(2 / 3, 2 / 3 + 0.12, 0.3); L([[0, 0.74], [1, 0.74]], 3);
    } else if (kind === 'negative') {
      L([[0, 0.86], [1, 0.86]], 3); P(0.14, 0.86, 0.12);
    } else if (kind === 'frame') {
      g.fillStyle = DIA.dark; g.fillRect(0, 0, w, h); g.fillStyle = '#E9EEF2'; g.fillRect(0.34 * w, 0.18 * h, 0.32 * w, 0.82 * h); P(0.5, 0.86, 0.32);
    } else if (kind === 'shoulder') {
      P(0.66, 0.9, 0.5); g.fillStyle = DIA.dark; g.beginPath(); g.arc(0.2 * w, 0.42 * h, 0.17 * h * 1.2, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.16 * w, 1.0 * h, 0.26 * w, 0.42 * h, 0, 0, 7); g.fill();
    } else if (kind === 'silhouette') {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6E7E8E'); gr.addColorStop(0.7, '#F2C98E'); gr.addColorStop(1, '#F2C98E'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = INK; g.fillRect(0, 0.8 * h, w, 0.2 * h); [0.3, 0.42, 0.55, 0.7].forEach((fx, i) => P(fx, 0.82, 0.34 + (i % 2) * 0.04, INK));
    } else if (kind === 'spiral') {
      g.beginPath(); let a = 0, r = 0.02; const cx = 0.62 * w, cy = 0.42 * h; g.moveTo(cx, cy); for (let i = 0; i < 160 * k; i++) { a += 0.09; r *= 1.025; g.lineTo(cx + Math.cos(a) * r * w, cy + Math.sin(a) * r * h * 1.4); } g.lineWidth = 3.4; g.strokeStyle = DIA.acc; g.stroke();
      P(0.62, 0.52, 0.2);
    } else if (kind === 'diagonal') {
      g.fillStyle = '#D9CBB2'; g.beginPath(); g.moveTo(0, h); g.lineTo(w, 0.2 * h); g.lineTo(w, h); g.closePath(); g.fill(); L([[0, 1], [1, 0.2]], 3.4); P(0.35, 0.73, 0.18); P(0.7, 0.45, 0.14);
    } else if (kind === 'triangle') {
      L([[0.3, 0.86], [0.5, 0.32], [0.72, 0.86], [0.3, 0.86]], 2.6, DIA.acc, [8, 8]); P(0.5, 0.5, 0.2); P(0.3, 0.9, 0.26); P(0.72, 0.9, 0.26);
    } else if (kind === 'radial') {
      const cx = 0.5 * w, cy = 0.5 * h; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * w, cy + Math.sin(a) * w); g.lineWidth = 2.6; g.strokeStyle = DIA.acc; g.stroke(); }
      g.beginPath(); g.arc(cx, cy, 0.3 * h, 0, 7); g.lineWidth = 3.4; g.strokeStyle = DIA.line; g.stroke(); P(0.5, 0.62, 0.24);
    } else if (kind === 'vast') {   // a small figure in a huge frame: sky, a horizon, mist, one figure off centre
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#9AAAB8'); gr.addColorStop(0.62, '#E4E8EA'); gr.addColorStop(1, '#C9CDD0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = '#7D8791'; g.beginPath(); g.moveTo(0, 0.64 * h); g.lineTo(0.18 * w, 0.5 * h); g.lineTo(0.34 * w, 0.64 * h); g.lineTo(0.7 * w, 0.58 * h); g.lineTo(0.86 * w, 0.46 * h); g.lineTo(w, 0.62 * h); g.lineTo(w, h); g.lineTo(0, h); g.fill();
      g.fillStyle = '#5E6670'; g.fillRect(0, 0.78 * h, w, 0.22 * h);
      P(0.36, 0.8, 0.06 * (o.figScale || 1), INK);
    }
    g.restore(); rr(g, x, y, w, h, 10); ink(g, null, 4.6);
    if (o.label) MKB.text(g, o.label, x + w / 2, y + h + (o.labelGap || 40), { px: o.labelPx || 44, weight: 900, color: o.labelColor || INK, maxW: w + 20 });
    g.restore();
  };

  // ------------------------------------------------------------ a ship's crane setting a load on a quay (Cameron: real weight)
  MKB.crane = function (g, x, y, s, k) {
    g.save(); g.translate(x, y); g.scale(s, s);
    // water and the quay (y = 0 is the quay top)
    g.fillStyle = '#7BAFC9'; g.fillRect(-640, 40, 1280, 200); g.lineWidth = 3; g.strokeStyle = '#5A8DA8'; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-600 + i * 210, 90 + (i % 2) * 40); g.lineTo(-520 + i * 210, 90 + (i % 2) * 40); g.stroke(); }
    rr(g, -120, 0, 760, 240, 0); ink(g, '#B9A58A', 4.6); for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-120 + i * 160, 0); g.lineTo(-120 + i * 160, 240); g.lineWidth = 2.4; g.strokeStyle = '#8F7E66'; g.stroke(); }
    // the ship's hull at the left, the crane on its deck
    g.beginPath(); g.moveTo(-640, -40); g.lineTo(-160, -40); g.lineTo(-200, 90); g.lineTo(-640, 90); g.closePath(); ink(g, '#6B4A35', 4.6);
    rr(g, -470, -380, 40, 340, 4); ink(g, '#D9443B', 4.6);          // the mast
    g.beginPath(); g.moveTo(-450, -360); g.lineTo(250, -300); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 13; g.strokeStyle = '#F2B84B'; g.stroke();   // the jib
    g.beginPath(); g.moveTo(-450, -380); g.lineTo(250, -300); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    // the load: lowered to the quay, slowing at the end (ease), lands at k 0.82 with a small settle
    const u = clamp(k / 0.82, 0, 1), e = 1 - Math.pow(1 - u, 2.4), bob = k > 0.82 ? Math.sin((k - 0.82) * 40) * Math.exp(-(k - 0.82) * 20) * 6 : 0;
    const ly = lerp(-250, -110, e) + bob, slack = k > 0.82 ? Math.min(1, (k - 0.82) * 8) : 0;
    g.beginPath(); g.moveTo(240, -300); if (slack > 0) g.quadraticCurveTo(262 + 30 * slack, (-300 + ly) / 2, 240, ly - 26); else g.lineTo(240, ly - 26); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.moveTo(240, ly - 26); g.lineTo(170, ly); g.moveTo(240, ly - 26); g.lineTo(310, ly); g.lineWidth = 3.4; g.stroke();
    rr(g, 140, ly, 200, 110, 6); ink(g, '#C98E5A', 4.6); g.beginPath(); g.moveTo(140, ly); g.lineTo(340, ly + 110); g.moveTo(340, ly); g.lineTo(140, ly + 110); g.lineWidth = 3; g.strokeStyle = '#8F5E33'; g.stroke();
    if (k > 0.82) { const d = seg(k, 0.82, 1); g.globalAlpha *= 1 - d; g.fillStyle = '#E8DCC6'; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(140 + i * 50 + (i - 2) * 30 * d, -8 - 20 * d, 14 + 10 * d, 0, 7); g.fill(); } }
    g.restore();
  };

  // ------------------------------------------------------------ the plan view of the wheel wide (from above)
  // k 0: as designed (camera far back, square on, the wheel centred, the people in a row, nothing near the lens);
  // k 1: depth before symmetry (the camera angled, the wheel off centre, a shoulder near the lens, people at depths)
  MKB.plan = function (g, x, y, s, k, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    rr(g, -520, -400, 1040, 800, 16); ink(g, '#EFE6D6', 4.6);
    g.save(); rr(g, -520, -400, 1040, 800, 16); g.clip();
    g.lineWidth = 1.6; g.strokeStyle = 'rgba(45,51,64,0.12)'; for (let i = -500; i < 520; i += 60) { g.beginPath(); g.moveTo(i, -400); g.lineTo(i, 400); g.stroke(); g.beginPath(); g.moveTo(-520, i * 0.8); g.lineTo(520, i * 0.8); g.stroke(); }
    // the wall with its two arches across the top
    g.fillStyle = '#5E6670'; g.fillRect(-520, -400, 1040, 70); g.fillStyle = '#EFE6D6'; g.fillRect(-330, -340, 90, 12); g.fillRect(240, -340, 90, 12);
    const cam = { x: lerp(0, -300, k), y: lerp(330, 290, k), a: lerp(-Math.PI / 2, -Math.PI / 2 + 0.55, k) };
    const wheel = { x: lerp(0, 170, k), y: lerp(-250, -230, k) };
    // the view cone
    const half = lerp(0.36, 0.5, k); g.beginPath(); g.moveTo(cam.x, cam.y); g.lineTo(cam.x + Math.cos(cam.a - half) * 900, cam.y + Math.sin(cam.a - half) * 900); g.lineTo(cam.x + Math.cos(cam.a + half) * 900, cam.y + Math.sin(cam.a + half) * 900); g.closePath();
    g.fillStyle = 'rgba(236,149,71,0.18)'; g.fill(); g.lineWidth = 3; g.setLineDash([12, 10]); g.strokeStyle = '#EC9547'; g.stroke(); g.setLineDash([]);
    // the wheel, seen from above: a thick bar with its axle
    g.save(); g.translate(wheel.x, wheel.y); g.rotate(lerp(0, -0.25, k)); rr(g, -150, -16, 300, 32, 10); ink(g, '#8B5E3C', 4.6); g.beginPath(); g.arc(0, 0, 18, 0, 7); ink(g, '#5B616C', 4); g.restore();
    // the people: a row along the bottom of the wheel (k 0), spread in depth (k 1)
    for (let i = 0; i < 7; i++) {
      const a0 = { x: -150 + i * 50, y: -200 }, a1 = { x: 80 + [0, 60, 130, 190, -40, 240, 20][i], y: [-180, -150, -190, -120, -60, -170, 10][i] };
      g.beginPath(); g.arc(lerp(a0.x, a1.x, k), lerp(a0.y, a1.y, k), 16, 0, 7); ink(g, '#3A8594', 3.4);
    }
    // the shoulder near the lens (k 1)
    if (k > 0.01) { g.save(); g.globalAlpha *= clamp(k * 1.4, 0, 1); g.beginPath(); g.ellipse(cam.x + 120, cam.y - 110, 70, 44, -0.5, 0, 7); ink(g, '#28606C', 4.6); g.beginPath(); g.arc(cam.x + 120, cam.y - 110, 28, 0, 7); ink(g, '#3D414A', 3.4); g.restore(); }
    g.restore();
    // the camera
    g.save(); g.translate(cam.x, cam.y); g.rotate(cam.a + Math.PI / 2); MKB.icon(g, 'camera', 0, 0, 0.72); g.restore();
    rr(g, -520, -400, 1040, 800, 16); ink(g, null, 4.6);
    g.restore();
  };

  // ------------------------------------------------------------ rows with ticks that slide in (and can fall off)
  MKB.ticks = function (g, x, y, rows, t, o) {
    o = o || {}; const gap = o.gap || 104;
    rows.forEach((r, i) => {
      const sl = MKB.slide(t, r.t0, 0.4, 120); if (!sl.on) return;
      let dy = 0, rot = 0, a = sl.a;
      if (o.dropT != null && t > o.dropT + i * 0.08) { const u = t - o.dropT - i * 0.08; dy = 900 * u * u + 40 * u; rot = (i % 2 ? 1 : -1) * u * 1.6; a *= clamp(1 - u * 0.9, 0, 1); }
      g.save(); g.globalAlpha *= a; g.translate(x + sl.d, y + i * gap + dy); g.rotate(rot);
      g.font = '800 ' + (o.px || 48) + 'px ' + FONT; const tw = g.measureText(r.text).width;
      rr(g, -6, -42, tw + 130, 84, 42); ink(g, '#FFFFFF', 4);
      MKB.icon(g, r.ok === false ? 'cross' : 'check', 36, 0, 0.92);
      g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(r.text, 84, 2);
      g.restore();
    });
  };

  // ------------------------------------------------------------ objects
  // a sealed envelope (k 0 shut .. 1 flap open); o.label on its face
  MKB.envelope = function (g, x, y, w, h, k, o) {
    o = o || {}; g.save(); shadow(g, x, y, w, h, 12);
    rr(g, x, y, w, h, 12); ink(g, '#F3E3C8', 4.6);
    g.beginPath(); g.moveTo(x, y + h); g.lineTo(x + w / 2, y + h * 0.52); g.lineTo(x + w, y + h); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    const fy = lerp(y + h * 0.55, y - h * 0.5, k); g.beginPath(); g.moveTo(x, y); g.lineTo(x + w / 2, fy); g.lineTo(x + w, y); g.closePath(); ink(g, k > 0.5 ? '#E8D3AE' : '#F7EBD5', 4.6);
    if (k < 0.5) { g.beginPath(); g.arc(x + w / 2, lerp(y + h * 0.55, y, k * 2), 40, 0, 7); ink(g, C.orange, 4.6); MKB.icon(g, 'eye', x + w / 2, lerp(y + h * 0.55, y, k * 2), 0.42); }
    if (o.label) {   // the name on a white sticker in the lower third, clear of the flap and the seal
      g.save(); g.font = '900 48px ' + FONT; const tw = Math.min(w - 120, g.measureText(o.label).width + 60); g.restore();
      rr(g, x + w / 2 - tw / 2, y + h * 0.8 - 40, tw, 80, 10); ink(g, '#FFFFFF', 3.4);
      MKB.text(g, o.label, x + w / 2, y + h * 0.8 + 2, { px: 48, weight: 900, color: '#6B4A35', maxW: tw - 40 }); }
    g.restore();
  };
  // a price meter: a box with a big readout and a unit; o.label above, o.stopped greys it, o.color
  MKB.meter = function (g, x, y, w, value, o) {
    o = o || {}; g.save(); const h = o.h || 210; shadow(g, x, y, w, h, 20); rr(g, x, y, w, h, 20); ink(g, o.stopped ? '#5B616C' : C.slate, 4.6);
    rr(g, x + 24, y + 70, w - 48, h - 94, 12); ink(g, o.stopped ? '#3D414A' : '#10161C', 3.4);
    MKB.text(g, o.label || '', x + 30, y + 38, { px: 40, weight: 900, color: '#C9D1DC', align: 'left', maxW: w - 60 });
    MKB.text(g, value, x + w - 50, y + 70 + (h - 94) / 2 + 4, { px: o.px || 76, weight: 700, font: MONO, color: o.stopped ? '#9AA0AA' : (o.color || '#7CE38B'), align: 'right', maxW: w - 100 });
    g.restore();
  };
  // a wall socket and a plug sliding into it (k 0 out .. 1 in); o.label on the plug's cable tag
  MKB.plug = function (g, x, y, s, k, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    rr(g, -90, -110, 180, 220, 24); ink(g, '#FFFFFF', 4.6); rr(g, -56, -76, 112, 152, 18); ink(g, '#ECE7DF', 3.4);
    g.fillStyle = INK; rr(g, -26, -30, 12, 40, 4); g.fill(); rr(g, 14, -30, 12, 40, 4); g.fill();
    const px = lerp(-560, -100, k * k * (3 - 2 * k));
    g.beginPath(); g.moveTo(-1400, 60); g.bezierCurveTo(-1000, 140, -700, -40, px - 120, 0); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 13; g.strokeStyle = C.orange; g.stroke();
    rr(g, px - 140, -50, 150, 100, 18); ink(g, C.orange, 4.6); g.fillStyle = '#C9D1DC'; if (k < 0.98) { rr(g, px + 10, -26, 50, 12, 3); g.fill(); rr(g, px + 10, 14, 50, 12, 3); g.fill(); }
    if (o.label) MK.chip(g, o.label, px - 260, 120, { px: 44, color: C.teal });
    g.restore();
  };
  // a waste bin; lid 0 shut .. 1 open
  MKB.bin = function (g, x, y, s, lid) {
    g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.moveTo(-120, -260); g.lineTo(120, -260); g.lineTo(96, 0); g.lineTo(-96, 0); g.closePath(); ink(g, '#7E8794', 4.6);
    g.lineWidth = 4; g.strokeStyle = '#5B616C'; for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(i * 50, -220); g.lineTo(i * 40, -30); g.stroke(); }
    g.save(); g.translate(-130, -262); g.rotate(-1.2 * (lid || 0)); rr(g, 0, -26, 260, 26, 8); ink(g, '#5B616C', 4.6); rr(g, 100, -46, 60, 22, 8); ink(g, '#5B616C', 4); g.restore();
    g.restore();
  };
  // a library shelf of blank film stills (study only: no frames shown); o.sign, o.lock (0..1 padlock and chain)
  MKB.shelf = function (g, x, y, w, h, o) {
    o = o || {}; g.save(); rr(g, x, y, w, h, 14); ink(g, '#8B5E3C', 4.6);
    const rows = 3, rh = (h - 60) / rows;
    for (let r = 0; r < rows; r++) {
      const ry = y + 30 + r * rh; rr(g, x + 24, ry, w - 48, rh - 16, 6); ink(g, '#5E3E26', 3);
      for (let i = 0; i < 9; i++) { const fw = (w - 48 - 80) / 9 - 10, fx = x + 44 + i * (fw + 10 + 80 / 9), fy = ry + 18 + ((i * 7 + r * 3) % 4) * 3; rr(g, fx, fy, fw, rh - 52, 4); ink(g, ['#C7CCD3', '#AEB5BE', '#D5D9DE'][(i + r) % 3], 2.6); }
    }
    if (o.sign) MK.chip(g, o.sign, x + w / 2, y - 6, { px: 52, color: C.slate });
    if (o.lock > 0) {
      const k = o.lock; g.lineWidth = 16; g.lineCap = 'round';
      for (const d of [-1, 1]) { g.beginPath(); g.moveTo(x - 10, y + h / 2 + d * 120 * k); g.lineTo(x + w + 10, y + h / 2 - d * 120 * k); g.strokeStyle = INK; g.lineWidth = 20; g.stroke(); g.strokeStyle = '#B8BEC6'; g.lineWidth = 12; g.setLineDash([26, 10]); g.stroke(); g.setLineDash([]); }
      MKB.padlock(g, x + w / 2, y + h / 2, 1.2, o.lockShut == null ? 1 : o.lockShut, o.lockA);
    }
    g.restore();
  };
  MKB.padlock = function (g, x, y, s, shut, a) {
    g.save(); g.translate(x, y); g.scale(s, s); if (a != null) g.globalAlpha *= a;
    const lift = (1 - (shut == null ? 1 : shut)) * 34;
    g.beginPath(); g.moveTo(-42, -10 - lift); g.lineTo(-42, -60 - lift); g.arc(0, -60 - lift, 42, Math.PI, 0); g.lineTo(42, -10 - lift * 0.2); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#B8BEC6'; g.stroke();
    rr(g, -76, -20, 152, 120, 18); ink(g, '#F2B84B', 4.6); g.beginPath(); g.arc(0, 30, 14, 0, 7); g.fillStyle = INK; g.fill(); g.fillRect(-5, 30, 10, 34);
    g.restore();
  };
  // "not shown": withheld material (frames from other people's films) as a frosted card with a padlock, never grey blanks or
  // hatching (the whole-film review's standard, after C07's padlocked shelf). o.label (48 px) beside the lock; o.a; o.shut 0..1
  MKB.withheld = function (g, x, y, w, h, o) {
    o = o || {}; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    shadow(g, x, y, w, h, 16); rr(g, x, y, w, h, 16); ink(g, '#E4E9EF', 4.6);
    g.save(); rr(g, x, y, w, h, 16); g.clip();
    const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, 'rgba(255,255,255,0.85)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.2)'); gr.addColorStop(1, 'rgba(255,255,255,0.65)');
    g.fillStyle = gr; g.fillRect(x, y, w, h); g.restore();
    const ls = o.lockS || h / 300, lx = o.label ? x + 26 + 80 * ls : x + w / 2, ly = y + h / 2 + 22 * ls;
    MKB.padlock(g, lx, ly, ls, o.shut == null ? 1 : o.shut);
    if (o.label) MKB.text(g, o.label, lx + 80 * ls + 22, y + h / 2 + 2, { px: o.px || 48, weight: 900, align: 'left', color: '#3D424C', maxW: x + w - (lx + 80 * ls + 22) - 18 });
    g.restore();
  };  // shared by every chapter: the film's one "not shown" card and its padlock (whole-film review, round 3)
  MK.withheld = MKB.withheld; MK.padlock = MKB.padlock;

  // a round film can with a label; o.lid (0..1 the lid closing on)
  MKB.can = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.ellipse(0, 40, 260, 70, 0, 0, 7); ink(g, '#8E96A0', 4.6);
    g.fillStyle = '#8E96A0'; g.fillRect(-260, -10, 520, 50); g.beginPath(); g.moveTo(-260, -10); g.lineTo(-260, 40); g.moveTo(260, -10); g.lineTo(260, 40); g.lineWidth = 4.6; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.ellipse(0, -10, 260, 70, 0, 0, 7); ink(g, '#B8BEC6', 4.6);
    if (o.reel != null) { g.save(); g.globalAlpha *= 1 - (o.lid || 0); g.beginPath(); g.ellipse(0, -14, 180, 48, 0, 0, 7); ink(g, '#2D3340', 3.4); g.beginPath(); g.ellipse(0, -14, 40, 11, 0, 0, 7); ink(g, '#B8BEC6', 3); g.restore(); }
    if (o.lid > 0) { const ly = lerp(-260, -18, o.lid); g.beginPath(); g.ellipse(0, ly, 268, 72, 0, 0, 7); ink(g, '#C9D0D8', 4.6); g.beginPath(); g.ellipse(0, ly, 200, 52, 0, 0, 7); g.lineWidth = 2.6; g.strokeStyle = '#8E96A0'; g.stroke(); }
    if (o.label) { const ly = o.lid > 0 ? lerp(-260, -18, o.lid) : 40; rr(g, -190, ly - 34, 380, 68, 8); ink(g, '#FFF6E6', 3.4); MKB.text(g, o.label, 0, ly + 2, { px: 40, weight: 900, maxW: 350 }); }
    g.restore();
  };
  // a record sleeve with a disc half out and a mute sign; o.label
  MKB.sleeve = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); if (o.rot) g.rotate(o.rot);
    g.beginPath(); g.arc(130, 0, 200, 0, 7); ink(g, '#1F232B', 4.6); for (let r = 60; r < 196; r += 26) { g.beginPath(); g.arc(130, 0, r, 0, 7); g.lineWidth = 2; g.strokeStyle = '#3D414A'; g.stroke(); }
    g.beginPath(); g.arc(130, 0, 54, 0, 7); ink(g, o.disc || C.orange, 3.4);
    rr(g, -230, -230, 460, 460, 10); ink(g, o.color || '#E9D7B8', 4.6);
    g.beginPath(); g.arc(0, -30, 110, 0, 7); g.lineWidth = 6; g.strokeStyle = 'rgba(28,28,28,0.18)'; g.stroke();
    MKB.icon(g, 'mute', 10, -30, 1.4);
    if (o.label) MKB.text(g, o.label, 0, 150, { px: 54, weight: 900, maxW: 400 });
    g.restore();
  };
  // a price tag on a string: text big, sub smaller; o.color, o.rot
  MKB.tag = function (g, x, y, s, text, sub, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.rotate((o.rot || 0) * Math.PI / 180); if (o.a != null) g.globalAlpha *= o.a;
    const tpx = o.px || 64, spx = o.subPx || 50;   // the body grows to fit its two lines (the second at 50 px, so it reads at the tag's scale)
    g.save(); g.font = '900 ' + tpx + 'px ' + FONT; const tw = g.measureText(text).width; g.font = '800 ' + spx + 'px ' + FONT; const sw = sub ? g.measureText(sub).width : 0; g.restore();
    const R = Math.max(200, -170 + Math.max(tw, sw) + 70), cx = (R - 170) / 2;
    g.beginPath(); g.moveTo(-210, -50); g.quadraticCurveTo(-260, -120, -300, -150); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.moveTo(-210, -84); g.lineTo(R, -84); g.lineTo(R, 84); g.lineTo(-210, 84); g.lineTo(-260, 0); g.closePath(); ink(g, o.color || C.yellow, 4.6);
    g.beginPath(); g.arc(-206, 0, 14, 0, 7); ink(g, '#FFFFFF', 3.4);
    MKB.text(g, text, cx, sub ? -24 : 2, { px: tpx, weight: 900, color: o.ink || INK });
    if (sub) MKB.text(g, sub, cx, 44, { px: spx, weight: 800, color: '#3D424C' });
    if (o.strike) {   // only the price is struck
      const k = o.strike === true ? 1 : clamp(o.strike, 0, 1), hw = tw / 2 + 14;
      g.beginPath(); g.moveTo(cx - hw, -8); g.lineTo(cx - hw + 2 * hw * k, -8 - 34 * k); g.lineWidth = 9; g.strokeStyle = C.red; g.lineCap = 'round'; g.stroke(); }
    g.restore();
  };
  // a screenplay page (white, Courier): lines [{text, indent}] or strings; o.strike = {i0, i1, k} the red-pencil strike over lines i0..i1
  MKB.page = function (g, x, y, w, h, lines, o) {
    o = o || {}; g.save(); shadow(g, x, y, w, h, 6); rr(g, x, y, w, h, 6); ink(g, '#FFFFFF', 4.6);
    const px = o.px || 40, lh = px * 1.32, font = "'Courier New', 'DejaVu Sans Mono', monospace"; g.font = '700 ' + px + 'px ' + font; g.textAlign = 'left'; g.textBaseline = 'middle';
    const pos = [];
    lines.forEach((ln, i) => { const L = typeof ln === 'string' ? { text: ln } : ln; const ly = y + (o.top || 70) + i * lh, lx = x + 60 + (L.indent || 0) * px * 0.6; g.font = '700 ' + (L.px || px) + 'px ' + font; g.fillStyle = L.dim ? '#8A8F99' : '#1E2228'; g.fillText(L.text, lx, ly); pos.push({ x: lx, y: ly, w: g.measureText(L.text).width }); });
    if (o.strike && o.strike.k > 0) {
      const { i0, i1, k } = o.strike; const n = i1 - i0 + 1, per = 1 / n;
      for (let i = i0; i <= i1; i++) { const p = pos[i]; if (!p) continue; const u = clamp((k - (i - i0) * per) / per, 0, 1); if (u <= 0) continue;
        g.beginPath(); g.moveTo(p.x - 8, p.y + 2); g.lineTo(p.x - 8 + (p.w + 16) * u, p.y - 2 + Math.sin(i * 2.1) * 3); g.lineWidth = 9; g.strokeStyle = 'rgba(217,68,59,0.92)'; g.lineCap = 'round'; g.stroke(); }
    }
    g.restore(); return pos;
  };
  // Claude Code's choice list (the author taps one): items [string], sel (index lit), tap (0..1 the press)
  MKB.options = function (g, x, y, w, items, sel, tap, o) {
    o = o || {}; g.save(); const rh = 96;
    items.forEach((it, i) => {
      const ry = y + i * (rh + 18), lit = i === sel; const press = lit ? Math.sin(clamp(tap, 0, 1) * Math.PI) * 6 : 0;
      rr(g, x, ry + press, w, rh, 18); ink(g, lit && tap > 0.4 ? '#2F6B48' : '#262B33', 4.6);
      if (lit) { rr(g, x, ry + press, w, rh, 18); g.lineWidth = 6; g.strokeStyle = '#F2C37A'; g.stroke(); }
      MKB.text(g, (i + 1) + '. ' + it, x + 34, ry + press + rh / 2 + 2, { px: 46, weight: 800, align: 'left', color: lit ? '#FFFFFF' : '#C9D1DC', maxW: w - 70 });
    });
    g.restore();
  };
  // a waveform image (made by tools/media/b.sh), tinted grey by o.grey (0..1), alpha o.a
  MKB.wave = function (g, name, x, y, w, h, o) {
    o = o || {}; const im = MK.img[name]; if (!im) return; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    if (o.grey) g.filter = 'grayscale(' + o.grey + ') brightness(' + (1 - 0.35 * o.grey) + ')'; g.drawImage(im, x, y, w, h); g.filter = 'none'; g.restore();
  };
  // a progress bar of the cut: frac done, the marks labelled
  MKB.progress = function (g, x, y, w, frac, o) {
    o = o || {}; g.save(); rr(g, x, y, w, 46, 23); ink(g, '#3D414A', 4.6); rr(g, x, y, Math.max(46, w * frac), 46, 23); ink(g, o.color || C.orange, 4.6);
    if (o.left) MKB.text(g, o.left, x + w * frac, y + 100, { px: 48, weight: 900, color: o.leftColor || INK });
    if (o.right) MKB.text(g, o.right, x + w, y + 100, { px: 48, weight: 900, color: '#5B616C', align: 'right' });
    g.restore();
  };
  // an equals sign as two separate bars, each with the kit's ink line (it never fuses into an 8)
  MKB.equals = function (g, x, y, w, o) {
    o = o || {}; w = w || 110; const bh = Math.max(14, w * 0.2), gap = bh * 0.9; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    for (const d of [-1, 1]) { rr(g, x - w / 2, y + d * (gap / 2 + bh / 2) - bh / 2, w, bh, bh * 0.35); ink(g, o.color || '#FFFFFF', 4.6); }
    g.restore();
  };
  // a mouse pointer (used when no shared cursor exists); k 0..1 a press (it dips and a ring spreads)
  MKB.cursor = function (g, x, y, s, press) {
    s = s || 1; g.save(); g.translate(x, y); g.scale(s, s);
    if (press > 0 && press < 1) { g.beginPath(); g.arc(0, 0, 20 + 40 * press, 0, 7); g.lineWidth = 6; g.strokeStyle = 'rgba(242,195,122,' + (1 - press) + ')'; g.stroke(); }
    const d = press > 0 && press < 1 ? Math.sin(press * Math.PI) * 0.12 : 0; g.scale(1 - d, 1 - d);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 64); g.lineTo(16, 50); g.lineTo(28, 76); g.lineTo(40, 70); g.lineTo(28, 44); g.lineTo(48, 44); g.closePath(); ink(g, '#FFFFFF', 4.6);
    g.restore();
  };
  // the auteur template as a document: rows at 30 px, the lit row enlarged to 46 px on its own band (o.done: rows ticked;
  // o.out: 0..1 the lit row's band lifts out, so the heading can fly to the stage); returns the lit row's rect
  MKB.template = function (g, x, y, w, rows, lit, o) {
    o = o || {}; const rh = o.rh || 44, lh = o.lh || 70, top = 112; let litR = null;
    const h = top + (rows.length - 1) * rh + lh + 24;
    shadow(g, x, y, w, h, 18); rr(g, x, y, w, h, 18); ink(g, C.paper, 4.6);
    g.save(); rr(g, x, y, w, 92, 18); g.clip(); g.fillStyle = C.teal; g.fillRect(x, y, w, 92); g.restore();
    g.beginPath(); g.moveTo(x, y + 92); g.lineTo(x + w, y + 92); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    MKB.text(g, o.title || 'AUTEUR VIDEO PROMPT', x + 30, y + 48, { px: 44, weight: 900, color: '#FFFFFF', align: 'left', maxW: w - 60 });
    let ry = y + top;
    rows.forEach((r, i) => {
      const L = i === lit, hh = L ? lh : rh;
      if (L) { litR = { x: x + 14, y: ry - 4, w: w - 28, h: hh - 6 }; if (!(o.out > 0.98)) { rr(g, litR.x, litR.y, litR.w, litR.h, 12); g.fillStyle = '#FFE3B8'; g.fill(); g.lineWidth = 4; g.strokeStyle = C.orange; g.stroke(); } }
      if (!(L && o.out > 0.98)) MKB.text(g, r, x + 34, ry + hh / 2 - 4, { px: L ? 46 : 30, weight: L ? 900 : 800, align: 'left', color: L ? INK : (lit >= 0 ? '#5B616C' : '#2D3340'), maxW: w - (o.done ? 110 : 60) });
      if (o.done && o.done.includes(i)) MKB.icon(g, 'check', x + w - 44, ry + hh / 2 - 4, 0.5);
      ry += hh;
    });
    return litR;
  };
  window.MKB = MKB;
})();
