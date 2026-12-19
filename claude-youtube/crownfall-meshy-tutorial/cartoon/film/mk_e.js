/* making-of staging helpers owned by team member E (the added chapter B01, "A documentary built in Blender": how The Prize
   That Became a Prison is made; see design/BUILD.md and design/SCRIPT_C22.md). Global MKE.
   Drawn in the kits' look (flat fills, an even ink outline, Nunito), from t, nothing random (seeded where it varies):
     MKE.room(c, o)                        the dark screening room (wall, floor line, a glow under a screen): the chapter's one
                                           "big screen" beat; the studio itself is the film's MK.room / MK.studio
     MKE.frame(g, name, x, y, w, h, o)     a real render as a cream-framed print (the film's standard for stills; o.bezel another
                                           colour for the screening room's screen): o.src [sx, sy, sw, sh] (a crop of the file), o.zoom
                                           about o.fx, o.fy (0..1), o.ax / o.ay (which side a cover-crop keeps), o.over(g) drawn inside
     MKE.shell(g, x, y, w, h, t, rows, o)  Claude Code's window with shell commands typed in ('$', MK.termRow's shell mark)
     MKE.note(g, x, y, s, text, o)         the author's words as a note with a tail to their chair (o.tail [x, y]); MKE.tail a tail
     MKE.authorChair(g, x, y, s, turn, o)  MK.chair (no lettering) swinging round as turn runs 0 to 1; o goes on to MK.chair
     MKE.step(c, n, t0, t1)                the recipe's step number on a small clipboard, top left (the number drops in at t0, a
                                           tick lands on it just before t1)
     MKE.noise(c, x, y, w, h, a)           render noise over a frame (three seeded grains, one a frame), alpha a
     MKE.stopwatch, MKE.fileIcon, MKE.tag, MKE.ghostWindow, MKE.trolley, MKE.checkDesk, MKE.queuePost, MKE.mailbox,
     MKE.filmStrip (o.lock: frosted frames under a padlock, for the references we may not show), MKE.lock, MKE.withheld, MKE.ruler, MKE.cam, MKE.topFigure, MKE.dots (a dotted camera path), MKE.beat (the animated moments, as
     icons), MKE.gpu, MKE.chairSide, MKE.chart (the critics' scores), MKE.prints (a stack of frames)
   Media names are prefixed e_ (registered by the sequence with MK.add; made by tools/media/e.sh from git). */
(function () {
  'use strict';
  const MKE = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const RED = '#D9443B', GREEN = '#4E9A5B', GOLD = '#F2C37A', SLATE = '#2E323A', NIGHT = '#20242B', STONE = '#AEB4BE', WOOD = '#B9814E', WOOD_D = '#8E5E37';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKE.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, RED, GREEN, GOLD, SLATE, NIGHT, STONE, WALL: '#DCE3EA', WARM: '#F4E3C3' };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const seg = (t, a, b, e) => FILM.seg(t, a, b, e);

  // ------------------------------------------------------------ small drawing helpers
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function poly(g, pts) { g.beginPath(); g.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]); g.closePath(); }
  function line(g, x0, y0, x1, y1, lw, col) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw || 4.6; g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); }
  function text(g, s, x, y, o) {
    o = o || {}; let px = o.px || 48; const fam = o.mono ? MONO : FONT, wt = o.weight || (o.mono ? 600 : 800);
    g.save(); g.font = wt + ' ' + px + 'px ' + fam;
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { px = px * o.maxW / m; g.font = wt + ' ' + px + 'px ' + fam; } }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  }
  MKE.rr = rr; MKE.fs = fs; MKE.poly = poly; MKE.line = line; MKE.text = text;
  // a slide-and-fade in at t0 from (dx, dy) px away (no squash pop); returns false before t0
  // "not shown" (the whole-film review's standard, after C07's padlocked shelf): withheld frames are frosted, with a padlock,
  // never grey blanks or hatching. MKE.lock is the film's padlock (MKB.padlock) with a drawing of its own as a stand-in;
  // MKE.withheld(g, x, y, w, h, o) a frosted card with the padlock (MKB.withheld when present; o.shut, o.a, o.lockS);
  // MKE.frostCard(g, x, y, w, h, r) the frosted card alone (the caller places a small padlock on it)
  function frost(g, x, y, w, h) {
    g.save(); g.clip(); g.fillStyle = '#E4E9EF'; g.fillRect(x, y, w, h);
    const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, 'rgba(255,255,255,0.85)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.2)'); gr.addColorStop(1, 'rgba(255,255,255,0.65)');
    g.fillStyle = gr; g.fillRect(x, y, w, h); g.restore();
  }
  MKE.lock = function (g, x, y, s, shut, a) {
    if (window.MKB && MKB.padlock) return MKB.padlock(g, x, y, s, shut, a);
    g.save(); g.translate(x, y); g.scale(s, s); if (a != null) g.globalAlpha *= a; const lift = (1 - (shut == null ? 1 : shut)) * 34;
    g.beginPath(); g.moveTo(-42, -10 - lift); g.lineTo(-42, -60 - lift); g.arc(0, -60 - lift, 42, Math.PI, 0); g.lineTo(42, -10 - lift * 0.2); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#B8BEC6'; g.stroke();
    rr(g, -76, -20, 152, 120, 18); fs(g, '#F2B84B', 4.6); g.beginPath(); g.arc(0, 30, 14, 0, 7); g.fillStyle = INK; g.fill(); g.fillRect(-5, 30, 10, 34); g.restore();
  };
  MKE.frostCard = function (g, x, y, w, h, r) { r = r == null ? 12 : r; rr(g, x + 7, y + 9, w, h, r); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill(); rr(g, x, y, w, h, r); frost(g, x, y, w, h); rr(g, x, y, w, h, r); fs(g, null, 4.6); };
  MKE.withheld = function (g, x, y, w, h, o) {
    o = o || {}; if (window.MKB && MKB.withheld) return MKB.withheld(g, x, y, w, h, o);
    g.save(); if (o.a != null) g.globalAlpha *= o.a; rr(g, x + 8, y + 10, w, h, 16); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x, y, w, h, 16); frost(g, x, y, w, h); rr(g, x, y, w, h, 16); fs(g, null, 4.6);
    const ls = o.lockS || h / 300; MKE.lock(g, x + w / 2, y + h / 2 + 22 * ls, ls, o.shut == null ? 1 : o.shut); g.restore();
  };
  MKE.slideIn = function (g, t, t0, dx, dy, fn, d) { if (t < t0) return false; const k = seg(t, t0, t0 + (d || 0.4), 'outCubic'); g.save(); g.globalAlpha *= clamp(k * 1.8, 0, 1); g.translate((1 - k) * dx, (1 - k) * dy); fn(k); g.restore(); return true; };
  // wrap a sentence into lines of at most maxW px at the given font
  MKE.wrap = function (g, s, px, maxW, o) {
    o = o || {}; g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + (o.mono ? MONO : FONT); const out = []; let cur = '';
    for (const wd of String(s).split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (cur && g.measureText(tr).width > maxW) { out.push(cur); cur = wd; } else cur = tr; }
    if (cur) out.push(cur); g.restore(); return out;
  };
  // a dark code chip: mono type, gold ink (a function, a setting)
  MKE.codeChip = function (g, s, x, y, o) { o = o || {}; return MK.chip(g, s, x, y, { px: o.px || 44, color: o.color || '#23272F', ink: o.ink || '#FFE08A', align: o.align, weight: 700 }); };

  // ------------------------------------------------------------ the screening room
  // a dark room: the kit's plain wall in a night colour, a floor line; o.glow [x, y, w, h] a screen's light on the wall
  MKE.room = function (c, o) {
    o = o || {}; const g = c.g; c.set('plain', { color: o.color || '#252A33', vignette: 0.22 });
    if (o.glow) { const [x, y, w, h] = o.glow, cx = x + w / 2, cy = y + h / 2; const gr = g.createRadialGradient(cx, cy, h * 0.4, cx, cy, w * 0.95); gr.addColorStop(0, 'rgba(150,175,215,' + (o.glowA == null ? 0.2 : o.glowA) + ')'); gr.addColorStop(1, 'rgba(150,175,215,0)'); g.fillStyle = gr; g.fillRect(-200, -200, 2400, 1500); }
    const fy = o.floorY || 940; g.fillStyle = 'rgba(8,10,14,0.38)'; g.fillRect(-200, fy, 2400, 400); line(g, -200, fy, 2200, fy, 4.6);
  };

  // ------------------------------------------------------------ a real render in a thin frame
  MKE.frame = function (g, name, x, y, w, h, o) {
    o = o || {}; const b = o.b == null ? 14 : o.b, im = MK.img[name];
    g.save(); if (o.a != null) g.globalAlpha *= clamp(o.a, 0, 1);
    if (b && o.shadow !== false) { rr(g, x - b + 12, y - b + 14, w + 2 * b, h + 2 * b, 10); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fill(); }
    if (b) { rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 10); fs(g, o.bezel || '#F3E3C8', 4.6); }
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    if (!im) { g.fillStyle = '#556'; g.fillRect(x, y, w, h); }
    else {
      let [sx, sy, sw, sh] = o.src || [0, 0, im.width, im.height]; const r = w / h;
      if (sw / sh > r) { const nw = sh * r; sx += (sw - nw) * (o.ax == null ? 0.5 : o.ax); sw = nw; } else { const nh = sw / r; sy += (sh - nh) * (o.ay == null ? 0.5 : o.ay); sh = nh; }
      const z = o.zoom || 1; if (z !== 1) { const nw = sw / z, nh = sh / z; sx += (sw - nw) * (o.fx == null ? 0.5 : o.fx); sy += (sh - nh) * (o.fy == null ? 0.5 : o.fy); sw = nw; sh = nh; }
      g.imageSmoothingQuality = 'high'; g.drawImage(im, sx, sy, sw, sh, x, y, w, h);
    }
    if (o.over) o.over(g);
    if (o.dim) { g.fillStyle = 'rgba(14,16,22,' + o.dim + ')'; g.fillRect(x, y, w, h); }
    g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  };
  // a stack of prints (the sets, as frames): names top-last; each a little turned
  MKE.prints = function (g, names, x, y, w, h, o) {
    o = o || {}; names.forEach((n, i) => { const k = names.length - 1 - i, rot = ((i * 37) % 9 - 4) * 0.012 * (k ? 1 : 0.3);
      g.save(); g.translate(x + w / 2 + k * 10, y + h / 2 - k * 14); g.rotate(rot); rr(g, -w / 2 - 8, -h / 2 - 8, w + 16, h + 16, 4); fs(g, PAPER, 3.4);
      g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); MK.drawImg(g, MK.img[n], -w / 2, -h / 2, w, h, 'cover'); g.restore(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.lineWidth = 2.3; g.strokeStyle = INK; g.stroke(); g.restore(); });
  };

  // ------------------------------------------------------------ the step badge
  // The recipe's clipboard, small, top left, in screen space: the step's number drops onto the paper at t0 and a tick lands on
  // it just before t1 (the clipboard of the "Here's how you make one" shot, carried through the chapter).
  MKE.step = function (c, n, t0, t1) {
    const g = c.g, t = c.t, x = 64, y = 74, w = 132, h = 160; g.save(); c.screen();
    rr(g, x + 8, y + 10, w, h, 16); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    rr(g, x, y, w, h, 16); fs(g, '#9A6B43', 4.6);
    rr(g, x + 12, y + 28, w - 24, h - 42, 8); fs(g, PAPER, 3.4);
    rr(g, x + w / 2 - 34, y - 12, 68, 34, 10); fs(g, '#B9BEC6', 4); rr(g, x + w / 2 - 18, y - 4, 36, 12, 5); fs(g, '#8D939D', 2.5);
    g.save(); g.beginPath(); g.rect(x + 13, y + 29, w - 26, h - 44); g.clip();
    const k = t0 == null ? 1 : seg(t, t0, t0 + 0.32, 'outBack');
    if (t0 != null && k < 1 && n > 1) text(g, String(n - 1), x + w / 2, y + 96 + k * 130, { px: 84, weight: 900, color: '#9AA3AE', align: 'center' });
    text(g, String(n), x + w / 2, y + 96 - (1 - k) * 130, { px: n > 9 ? 76 : 84, weight: 900, color: TEAL_D, align: 'center' });
    g.restore();
    if (t1 != null && t > t1 - 0.5 && window.MKA) MKA.tick(g, x + w - 26, y + h - 30, 0.95, seg(t, t1 - 0.5, t1 - 0.22));
    g.restore(); c.reset();
  };

  // ------------------------------------------------------------ render noise (a Cycles frame clearing)
  function grain(i) {
    return FILM.cache('mke_grain|' + i, (cg, cv) => { const R = FILM.rng(7411 + i * 97), id = cg.createImageData(cv.width, cv.height), d = id.data;
      for (let p = 0; p < d.length; p += 4) { const v = R(), hot = R() > 0.9; const l = hot ? 200 + R() * 55 : v * 170; d[p] = l; d[p + 1] = l * (0.92 + R() * 0.1); d[p + 2] = l * (0.95 + R() * 0.12); d[p + 3] = hot ? 255 : 120 + v * 135; }
      cg.putImageData(id, 0, 0); }, 320, 180);
  }
  MKE.noise = function (c, x, y, w, h, a) {
    if (!(a > 0.004)) return; const g = c.g, cv = grain(c.frame % 3); g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    g.globalAlpha *= clamp(a, 0, 1); g.imageSmoothingEnabled = false; g.drawImage(cv, x, y, w, h); g.restore();
  };
  // a stopwatch: one turn is four minutes; the band from 1 to 3 is lit; o.min the hand (minutes)
  MKE.stopwatch = function (g, x, y, r, o) {
    o = o || {}; const A = m => -Math.PI / 2 + m * Math.PI / 2;
    rr(g, x - r * 0.14, y - r * 1.3, r * 0.28, r * 0.34, 5); fs(g, '#8D939D', 4);
    g.beginPath(); g.arc(x + 5, y + 7, r, 0, 7); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fill();
    g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, PAPER, 4.6);
    g.beginPath(); g.arc(x, y, r * 0.8, A(1), A(3)); g.lineWidth = r * 0.2; g.strokeStyle = 'rgba(78,154,91,0.5)'; g.lineCap = 'butt'; g.stroke();
    for (let m = 0; m < 4; m++) { const a = A(m); line(g, x + Math.cos(a) * r * 0.86, y + Math.sin(a) * r * 0.86, x + Math.cos(a) * r * 0.98, y + Math.sin(a) * r * 0.98, 4);
      if (m) text(g, String(m), x + Math.cos(a) * r * 0.56, y + Math.sin(a) * r * 0.56 + 2, { px: Math.round(r * 0.4), weight: 900, align: 'center', color: '#2D3340' }); }
    const a = A(o.min || 0); line(g, x, y, x + Math.cos(a) * r * 0.78, y + Math.sin(a) * r * 0.78, 9, INK); line(g, x, y, x + Math.cos(a) * r * 0.78, y + Math.sin(a) * r * 0.78, 4.5, RED);
    g.beginPath(); g.arc(x, y, r * 0.1, 0, 7); fs(g, INK);
    text(g, 'min', x, y - r * 0.5, { px: Math.round(r * 0.28), weight: 800, align: 'center', color: '#6A7180' });
  };

  // ------------------------------------------------------------ small props
  // a file with a folded corner and its extension on it; centre (x, y)
  MKE.fileIcon = function (g, x, y, s, label, o) {
    o = o || {}; g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    poly(g, [-74 + 8, -90 + 10, 40 + 8, -90 + 10, 74 + 8, -56 + 10, 74 + 8, 90 + 10, -74 + 8, 90 + 10]); g.fillStyle = 'rgba(0,0,0,0.22)'; g.fill();
    poly(g, [-74, -90, 40, -90, 74, -56, 74, 90, -74, 90]); fs(g, o.color || '#F6A04D', 4.6);
    poly(g, [40, -90, 40, -56, 74, -56]); fs(g, o.fold || '#FFD9A8', 3.4);
    rr(g, -58, 4, 116, 62, 10); fs(g, '#FFFDF6', 3); text(g, label, 0, 37, { px: 34, mono: true, weight: 700, align: 'center', maxW: 104 });
    g.restore();
  };
  // a caption tag (the label the film never wears). With no label (null or '') it is drawn blank, a lower-third bar with
  // no word on it: o.w its width (default 480), o.tab the colour of its left block (default teal)
  MKE.tag = function (g, x, y, s, label, o) {
    o = o || {}; const blank = !label; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s); g.font = '900 46px ' + FONT;
    const w = blank ? (o.w || 480) : g.measureText(label).width + 70, h = 84;
    rr(g, -w / 2 + 8, -h / 2 + 10, w, h, 12); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 12); fs(g, o.color || '#FFFDF6', 4.6);
    if (blank) { g.save(); rr(g, -w / 2, -h / 2, w, h, 12); g.clip(); g.fillStyle = o.tab || TEAL; g.fillRect(-w / 2, -h / 2, 64, h); line(g, -w / 2 + 64, -h / 2, -w / 2 + 64, h / 2, 4.6); g.restore(); rr(g, -w / 2, -h / 2, w, h, 12); fs(g, null, 4.6); }
    else text(g, label, 0, 3, { px: 46, weight: 900, align: 'center', color: o.ink || INK });
    g.restore(); return w * s;
  };
  // the author's words as a note that comes from the author's chair: a card centred at (x, y), o.tail [x, y] the point its tail
  // reaches (the chair), o.color the border, o.px, o.rot; s scales it. Returns its width.
  MKE.note = function (g, x, y, s, label, o) {
    o = o || {}; const px = o.px || 64; g.save(); g.font = '900 ' + px + 'px ' + FONT; const w = g.measureText(label).width + px * 1.3, h = px * 1.9;
    if (o.tail) { const [tx, ty] = o.tail, a = Math.atan2(ty - y, tx - x), bx = Math.cos(a + Math.PI / 2) * 30 * s, by = Math.sin(a + Math.PI / 2) * 30 * s;
      poly(g, [x + bx, y + by, tx, ty, x - bx, y - by]); fs(g, o.fill || '#E3F2E1', 4.6); }
    g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s);
    rr(g, -w / 2 + 8, -h / 2 + 10, w, h, 18); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 18); fs(g, o.fill || '#E3F2E1', 0); g.lineWidth = 8; g.strokeStyle = o.color || GREEN; g.stroke(); rr(g, -w / 2, -h / 2, w, h, 18); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    text(g, label, 0, 4, { px, weight: 900, color: o.ink || o.color || GREEN, align: 'center' });
    g.restore(); return w * s;
  };
  // a speech tail from a card's edge (x0, y0) to (x1, y1), w wide at its root, in the card's fill
  MKE.tail = function (g, x0, y0, x1, y1, w, fill) {
    const a = Math.atan2(y1 - y0, x1 - x0), bx = Math.cos(a + Math.PI / 2) * w / 2, by = Math.sin(a + Math.PI / 2) * w / 2;
    poly(g, [x0 + bx, y0 + by, x1, y1, x0 - bx, y0 - by]); fs(g, fill || PAPER, 4.6);
  };
  // an application window that never opens: a dashed outline, struck through
  MKE.ghostWindow = function (g, x, y, w, h, k) {
    if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 2, 0, 1);
    rr(g, x, y, w, h, 18); g.setLineDash([20, 14]); g.lineWidth = 6; g.strokeStyle = '#7C8695'; g.stroke();
    g.beginPath(); g.moveTo(x, y + 58); g.lineTo(x + w, y + 58); g.stroke(); g.setLineDash([]);
    for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(x + 36 + i * 36, y + 30, 10, 0, 7); g.lineWidth = 4; g.strokeStyle = '#7C8695'; g.stroke(); }
    const u = clamp((k - 0.4) / 0.6, 0, 1); if (u > 0 && window.MKD) { const cx = x + w / 2, cy = y + (h + 58) / 2; g.save(); g.translate(cx, cy); g.scale(0.5 + 0.5 * u, 0.5 + 0.5 * u); MKD.cross(g, 0, 0, Math.min(w, h) * 0.2); g.restore(); }
    g.restore();
  };
  // a luggage trolley, drawn (the prop of prompt 9): on a turntable, o.turn swings it a little
  MKE.trolley = function (g, x, y, s, o) {
    o = o || {}; const sk = (o.turn || 0) * 0.35; g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.ellipse(0, 86, 170, 34, 0, 0, 7); fs(g, '#C9D1DC', 4); g.beginPath(); g.ellipse(0, 80, 170, 34, 0, 0, 7); fs(g, '#EEF2F6', 4);
    g.transform(1, 0, sk, 1, 0, 0);
    const steel = '#AEB6C2';
    poly(g, [-110, 40, 90, 40, 120, 64, -80, 64]); fs(g, steel, 4.6);                    // the base platform
    for (let i = 1; i < 6; i++) line(g, -110 + i * 34, 41, -80 + i * 34, 63, 2.5, 'rgba(28,28,28,0.5)');
    line(g, -100, 44, -100, -96, 13, INK); line(g, -100, 44, -100, -96, 7, steel);          // the back frame
    line(g, -60, 44, -60, -96, 13, INK); line(g, -60, 44, -60, -96, 7, steel);
    line(g, -112, -96, -48, -96, 15, INK); line(g, -112, -96, -48, -96, 8, '#3D414A');      // the handle
    line(g, -100, -30, -60, -30, 9, INK); line(g, -100, -30, -60, -30, 4.5, steel);
    for (const wx of [-78, 92]) { g.beginPath(); g.arc(wx, 74, 15, 0, 7); fs(g, '#22252C', 4); g.beginPath(); g.arc(wx, 74, 5, 0, 7); fs(g, '#8D939D'); }
    g.restore();
  };
  // a check-in desk as the model came back: one object at k 0, loose parts on the floor at k 1 (a box, a belt, a scale
  // plate, a post); origin on the floor under its middle. The parts stay close (about -390 to +340 at s 1) so a large desk
  // still fits the frame when it falls apart
  MKE.checkDesk = function (g, x, y, s, k) {
    k = clamp(k, 0, 1); const e = 1 - Math.pow(1 - k, 3), bo = k > 0 && k < 1 ? Math.sin(k * Math.PI) * 26 : 0;
    const piece = (px, py, dx, dy, rot, fn, lag) => { const u = clamp((e - (lag || 0)) / (1 - (lag || 0)), 0, 1); g.save(); g.translate(px + dx * u, py + dy * u - bo * (1 - u) * 0.6); g.rotate(rot * u); g.translate(-px, -py); fn(); g.restore(); };
    g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.ellipse(20, 6, 330 + 150 * e, 22, 0, 0, 7); g.fillStyle = 'rgba(28,28,28,0.14)'; g.fill();
    piece(150, 0, 60, 0, 0.06, () => { rr(g, 40, -58, 240, 58, 10); fs(g, '#565C68', 4.6); for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(70 + i * 45, -12, 9, 0, 7); fs(g, '#8D939D', 2.5); } }, 0.05);   // the belt
    piece(150, -64, 40, 52, -0.42, () => { rr(g, 76, -72, 150, 16, 4); fs(g, '#C9CED6', 4); }, 0.1);                                             // the scale plate
    piece(-170, 0, -60, 0, -1.5708, () => { rr(g, -170, -160, 200, 160, 8); fs(g, '#30343C', 4.6); rr(g, -150, -140, 160, 50, 6); fs(g, '#3D434D', 3); }, 0);   // the black box
    piece(-70, -168, 50, 152, 0.22, () => { rr(g, -190, -178, 240, 20, 6); fs(g, '#8D949E', 4.6); }, 0.15);                                          // the counter top
    piece(296, 0, -10, 0, -1.42, () => { line(g, 296, 0, 296, -210, 13, INK); line(g, 296, 0, 296, -210, 7, '#8D939D'); rr(g, 268, -252, 56, 46, 6); fs(g, '#3D434D', 4); rr(g, 276, -244, 40, 30, 3); fs(g, '#BFD9E8', 2.5); }, 0.2);   // the post with its screen, falling back across the belt
    g.restore();
  };
  // a queue post that came back with no belt: a post with a box head; the missing belt dashed, with a cross (to its right, or
  // to its left with o.flip)
  MKE.queuePost = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(o.flip ? -s : s, s);
    g.beginPath(); g.ellipse(0, 4, 80, 14, 0, 0, 7); g.fillStyle = 'rgba(28,28,28,0.14)'; g.fill();
    g.beginPath(); g.ellipse(0, -8, 58, 16, 0, 0, 7); fs(g, '#565C68', 4.6);
    line(g, 0, -12, 0, -250, 16, INK); line(g, 0, -12, 0, -250, 9, '#AEB6C2');
    rr(g, -30, -306, 60, 60, 8); fs(g, '#3D434D', 4.6);
    const k = o.missing == null ? 1 : o.missing; if (k > 0) { g.save(); g.globalAlpha *= k; g.setLineDash([16, 14]); g.beginPath(); g.moveTo(34, -276); g.quadraticCurveTo(100, -250, 170, -276); g.lineWidth = 8; g.strokeStyle = RED; g.stroke(); g.setLineDash([]); if (window.MKD) MKD.cross(g, 102, -222, 24); g.restore(); }
    g.restore();
  };
  // a mailbox file: a card with a letter slot and the file's name; o.mail 0..1 an envelope sliding into the slot
  MKE.mailbox = function (g, x, y, w, h, name, o) {
    o = o || {}; rr(g, x + 10, y + 12, w, h, 16); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 16); fs(g, o.color || '#FFF3DC', 4.6);
    if (o.lit) { rr(g, x, y, w, h, 16); g.lineWidth = 9; g.strokeStyle = ORANGE; g.stroke(); rr(g, x, y, w, h, 16); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); }
    rr(g, x + w * 0.14, y + 22, w * 0.72, 16, 8); fs(g, '#3D414A', 3);
    text(g, name, x + w / 2, y + h * 0.62, { px: o.px || 48, mono: true, weight: 700, align: 'center', maxW: w - 40 });
  };
  // a strip of film: o.n frames (blank grey; frosted under a padlock with o.lock 0..1, o.shut, o.lockS), o.k unrolls it from the
  // left, o.numbers numbers them from o.from, o.play a play mark
  MKE.filmStrip = function (g, x, y, w, h, o) {
    o = o || {}; const n = o.n || 8, k = o.k == null ? 1 : clamp(o.k, 0, 1); if (k <= 0) return;
    g.save(); g.beginPath(); g.rect(x - 8, y - 8, (w + 16) * k, h + 40); g.clip();
    rr(g, x + 8, y + 10, w, h, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 8); fs(g, '#23262D', 4.6);
    const m = h * 0.17, fw = (w - 16) / n;
    for (let i = 0; i < n; i++) { const fx = x + 8 + i * fw;
      rr(g, fx + 5, y + m, fw - 10, h - 2 * m, 4); if (o.lock != null) frost(g, fx + 5, y + m, fw - 10, h - 2 * m); else { g.fillStyle = o.frame || '#8E949E'; g.fill(); }
      for (let j = 0; j < 3; j++) { const hx = fx + fw * (j + 0.5) / 3 - 6; g.fillStyle = '#E8ECF2'; rr(g, hx, y + m * 0.28, 12, m * 0.44, 2); g.fill(); rr(g, hx, y + h - m * 0.72, 12, m * 0.44, 2); g.fill(); }
      if (o.numbers) text(g, String((o.from || 1) + i), fx + fw / 2, y + h / 2 + 2, { px: Math.round(Math.min(fw * 0.4, (h - 2 * m) * 0.5)), weight: 900, align: 'center', color: '#4A4F59' }); }
    if (o.lock > 0) MKE.lock(g, x + w / 2, y + h / 2 + 4, o.lockS || h / 250, o.shut == null ? 1 : o.shut, o.lock);
    if (o.play) { const cx = x + w / 2, cy = y + h / 2, r = (h - 2 * m) * 0.42; g.beginPath(); g.arc(cx, cy, r, 0, 7); fs(g, '#FFFDF6', 4); poly(g, [cx - r * 0.3, cy - r * 0.48, cx + r * 0.52, cy, cx - r * 0.3, cy + r * 0.48]); fs(g, RED, 3); }
    g.restore();
  };
  // a ruler lying along a strip: k slides it out from the left; a tick every o.step px, a long one every fifth
  MKE.ruler = function (g, x, y, w, h, k, o) {
    o = o || {}; k = clamp(k == null ? 1 : k, 0, 1); if (k <= 0) return; const st = o.step || 24;
    g.save(); g.beginPath(); g.rect(x - 6, y - 6, (w + 12) * k, h + 20); g.clip();
    rr(g, x + 6, y + 8, w, h, 6); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 6); fs(g, o.color || '#F7CF5E', 4);
    for (let i = 1, tx = x + st; tx < x + w - 6; i++, tx += st) line(g, tx, y + 2, tx, y + (i % 5 ? h * 0.36 : h * 0.62), i % 5 ? 2.6 : 3.6, 'rgba(28,28,28,0.75)');
    g.restore();
  };
  // a film camera seen from the side (or from above): centre (x, y), the lens toward rot; o.cone a view cone of that length
  MKE.cam = function (g, x, y, s, rot, o) {
    o = o || {}; g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s);
    if (o.cone) { poly(g, [58, 0, 58 + o.cone, -o.cone * 0.42, 58 + o.cone, o.cone * 0.42]); g.fillStyle = 'rgba(255,224,138,' + (o.coneA == null ? 0.3 : o.coneA) + ')'; g.fill(); }
    if (!o.top) for (const rx of [-18, 20]) { g.beginPath(); g.arc(rx, -40, 22, 0, 7); fs(g, '#4A515C', 4.6); g.beginPath(); g.arc(rx, -40, 7, 0, 7); fs(g, '#AEB6C2', 2); }
    rr(g, -42, -28, 78, 56, 10); fs(g, o.color || '#3D414A', 4.6);
    poly(g, [36, -15, 62, -24, 62, 24, 36, 15]); fs(g, '#7D8590', 4.6);
    g.beginPath(); g.arc(-22, -8, 6, 0, 7); fs(g, RED);
    g.restore();
  };
  // a posed figure seen from above (a statue): shoulders, head, arms a little forward; facing rot
  MKE.topFigure = function (g, x, y, s, rot) {
    g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s);
    g.beginPath(); g.ellipse(6, 10, 96, 50, 0, 0, 7); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill();
    for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(sx * 70, 0); g.quadraticCurveTo(sx * 84, -50, sx * 50, -82); g.lineWidth = 34; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 25; g.strokeStyle = STONE; g.stroke(); }
    g.beginPath(); g.ellipse(0, 0, 88, 42, 0, 0, 7); fs(g, STONE, 4.6);
    g.beginPath(); g.arc(0, -8, 36, 0, 7); fs(g, '#C9CED6', 4.6);
    g.restore();
  };
  // a quadratic path: the point at u, and the path drawn as dots up to k
  MKE.qpt = function (P, u) { const a = (1 - u) * (1 - u), b = 2 * u * (1 - u), d = u * u; return { x: a * P[0] + b * P[2] + d * P[4], y: a * P[1] + b * P[3] + d * P[5], ang: Math.atan2(2 * (1 - u) * (P[3] - P[1]) + 2 * u * (P[5] - P[3]), 2 * (1 - u) * (P[2] - P[0]) + 2 * u * (P[4] - P[2])) }; };
  MKE.dots = function (g, P, k, o) {
    o = o || {}; const n = o.n || 26; for (let i = 0; i <= n; i++) { const u = i / n; if (u > k) break; const p = MKE.qpt(P, u); g.beginPath(); g.arc(p.x, p.y, o.r || 9, 0, 7); g.fillStyle = INK; g.fill(); g.beginPath(); g.arc(p.x, p.y, (o.r || 9) - 3.2, 0, 7); g.fillStyle = o.color || '#FFE08A'; g.fill(); }
  };

  // ------------------------------------------------------------ the animated moments, as icons (no words)
  // name: 'typing' | 'rain' | 'dust' | 'belt' | 'door'; centre (x, y), disc radius r, lt seconds since it arrived
  MKE.beat = function (g, name, x, y, r, lt) {
    const s = r / 120; g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.arc(8, 10, 120, 0, 7); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    const bg = { typing: '#E8EEF2', rain: '#2F3B4C', dust: '#3A3F48', belt: '#E4DCCB', door: '#C9D1DC' }[name];
    g.beginPath(); g.arc(0, 0, 120, 0, 7); fs(g, bg, 0); g.save(); g.beginPath(); g.arc(0, 0, 118, 0, 7); g.clip();
    if (name === 'typing') {
      const hit = Math.floor(lt * 9) % 10;
      rr(g, -92, 6, 184, 84, 12); fs(g, '#3D414A', 4.6);
      for (let i = 0; i < 10; i++) { const kx = -80 + (i % 5) * 33, ky = 18 + Math.floor(i / 5) * 33; rr(g, kx, ky + (i === hit ? 4 : 0), 27, 25, 5); fs(g, i === hit ? GOLD : '#C9D1DC', 2.5); }
      for (const sx of [-1, 1]) { const mine = (hit % 5 < 2.5) === (sx < 0), dy = mine ? 9 : 0; g.save(); g.translate(sx * 44, -34 + dy); g.rotate(sx * 0.12);
        for (let f = 0; f < 4; f++) { rr(g, -30 + f * 16, 8, 13, 34 + (f === 1 || f === 2 ? 6 : 0), 6); fs(g, STONE, 3.4); }
        rr(g, -34, -30, 70, 48, 16); fs(g, STONE, 4.6); g.restore(); }
    } else if (name === 'rain') {
      g.beginPath(); g.ellipse(0, 86, 84, 16, 0, 0, 7); fs(g, '#5C7C99', 3.4);
      for (let i = 0; i < 3; i++) { const p = (lt * 1.3 + i / 3) % 1; g.beginPath(); g.ellipse(-30 + i * 34, 86, 10 + 34 * p, 3 + 8 * p, 0, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(232,240,248,' + (1 - p) + ')'; g.stroke(); }
      for (let i = 0; i < 16; i++) { const px = -118 + (i * 53) % 236, p = (lt * 1.9 + i * 0.37) % 1, py = -150 + p * 250; line(g, px + 12, py - 20, px, py + 22, 6, '#BFD9E8'); }
    } else if (name === 'dust') {
      poly(g, [-130, 130, 130, 130, 26, -8, -26, -8]); fs(g, '#565C68', 3.4);
      poly(g, [-130, 130, -26, -8, -26, -70, -130, -130]); fs(g, '#474C56', 3.4); poly(g, [130, 130, 26, -8, 26, -70, 130, -130]); fs(g, '#474C56', 3.4);
      rr(g, -18, -62, 36, 54, 3); fs(g, '#E9C98B', 3.4);
      poly(g, [-10, -130, 10, -130, 70, 130, -70, 130]); g.fillStyle = 'rgba(255,240,205,0.16)'; g.fill();
      for (let i = 0; i < 11; i++) { const bx = -52 + (i * 41) % 104, by = -80 + (i * 67) % 170; g.beginPath(); g.arc(bx + 14 * Math.sin(lt * 0.9 + i * 1.3), by + 10 * Math.cos(lt * 0.7 + i * 2.1) - lt * 4, 4 + (i % 3) * 1.6, 0, 7); g.fillStyle = 'rgba(255,243,209,0.85)'; g.fill(); }
    } else if (name === 'belt') {
      rr(g, -150, 34, 300, 40, 20); fs(g, '#4A4F59', 4.6);
      for (let i = 0; i < 9; i++) { const rx = -150 + ((i * 38 + lt * 70) % 300); g.beginPath(); g.arc(rx, 54, 7, 0, 7); fs(g, '#8D939D', 2); }
      for (let i = 0; i < 2; i++) { const bx = -190 + ((lt * 70 + i * 190) % 380), col = i ? '#B26A4E' : TEAL; g.beginPath(); g.arc(bx, -22, 18, Math.PI, 0); g.lineWidth = 11; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5; g.strokeStyle = col; g.stroke(); rr(g, bx - 38, -22, 76, 56, 10); fs(g, col, 4.6); line(g, bx - 38, -2, bx + 38, -2, 3, 'rgba(28,28,28,0.5)'); }
    } else if (name === 'door') {
      const u = seg(lt, 0.75, 1.15, 'inCubic'), f = lerp(0.3, 1, u);
      rr(g, -62, -96, 124, 196, 4); fs(g, '#23262D', 4.6);
      const wd = 112 * f, sl = (1 - f) * 16; poly(g, [-56, -90, -56 + wd, -90 + sl, -56 + wd, 94 - sl, -56, 94]); fs(g, '#7D8590', 4.6);
      poly(g, [-56 + wd * 0.3, -62 + sl * 0.3, -56 + wd * 0.74, -62 + sl * 0.74, -56 + wd * 0.74, -14, -56 + wd * 0.3, -14]); fs(g, '#23262D', 3);
      for (let i = 1; i < 3; i++) line(g, -56 + wd * (0.3 + 0.147 * i), -60 + sl * 0.5, -56 + wd * (0.3 + 0.147 * i), -15, 3.4, '#AEB6C2');
      if (lt > 1.15 && lt < 1.6) { const q = (lt - 1.15) / 0.45; g.save(); g.globalAlpha *= 1 - q; for (const a of [-0.5, 0, 0.5]) line(g, 68 + q * 10, a * 120, 86 + q * 26, a * 150, 5, INK); g.restore(); }
    }
    g.restore(); g.beginPath(); g.arc(0, 0, 120, 0, 7); g.lineWidth = 4.6 / Math.max(0.6, s); g.strokeStyle = INK; g.stroke();
    g.restore();
  };

  // ------------------------------------------------------------ a graphics card (rented): top-left (x, y), w x h; o.t spins the fans
  MKE.gpu = function (g, x, y, w, h, o) {
    o = o || {}; const t = o.t || 0; g.save(); g.translate(x, y);
    rr(g, 10, 12, w, h * 0.9, 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, w * 0.2, h * 0.84, w * 0.42, h * 0.2, 4); fs(g, '#E6B35A', 3.4); for (let i = 1; i < 12; i++) line(g, w * 0.2 + i * w * 0.035, h * 0.9, w * 0.2 + i * w * 0.035, h * 1.02, 2, 'rgba(28,28,28,0.5)');
    rr(g, 0, 0, w, h * 0.9, 10); fs(g, '#2E7A5B', 4.6);
    rr(g, w * 0.06, h * 0.08, w * 0.9, h * 0.72, 14); fs(g, '#23262D', 4);
    for (const fx of [0.3, 0.72]) { const cx = w * fx, cy = h * 0.44, r = h * 0.3; g.beginPath(); g.arc(cx, cy, r, 0, 7); fs(g, '#4A515C', 3.4);
      g.save(); g.translate(cx, cy); g.rotate(t * (o.spin == null ? 9 : o.spin)); for (let i = 0; i < 5; i++) { g.save(); g.rotate(i * Math.PI * 2 / 5); g.beginPath(); g.ellipse(0, -r * 0.5, r * 0.22, r * 0.44, 0.4, 0, 7); fs(g, '#AEB6C2', 2.5); g.restore(); } g.restore();
      g.beginPath(); g.arc(cx, cy, r * 0.2, 0, 7); fs(g, '#6C7480', 2.5); }
    rr(g, -16, -10, 20, h + 14, 4); fs(g, '#C9CED6', 4);
    g.restore();
  };

  // ------------------------------------------------------------ a shell in Claude Code's window
  // rows [{text, at, cps}] typed from their times, each after the film's shell mark '$' (design/BUILD.md: '>' only for the
  // author's typed words, an orange bullet for Claude, '$' a shell command); wrapped at the window's width, continuation
  // lines indented under the command. o.px, o.title; a row's lit (true or 0..1) lights it
  MKE.SHELL_MARK = '#9CC5A1';
  MKE.shell = function (g, x, y, w, h, t, rows, o) {
    o = o || {}; const px = o.px || 38, lh = px * 1.42;
    MK.term(g, x, y, w, h, { title: o.title || 'Claude Code', lines: [] });
    g.save(); rr(g, x + 8, y + 70, w - 16, h - 78, 14); g.clip();
    g.font = '600 ' + px + 'px ' + MONO; g.textAlign = 'left'; g.textBaseline = 'top';
    const cw = g.measureText('M').width, cols = Math.max(8, Math.floor((w - 80) / cw) - 2); let cy = y + 92;
    for (const r of rows) {
      if (t < r.at) break;
      const wrapped = []; let cur = '';
      for (const wd of r.text.split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (cur && tr.length > cols) { wrapped.push(cur); cur = wd; } else cur = tr; }
      wrapped.push(cur);
      // r.lit (true or 0..1): the row the voice is on is lit like MK.term's lit rows, over all its wrapped lines
      const lit = r.lit === true ? 1 : +r.lit || 0;
      if (lit > 0) { g.save(); g.globalAlpha *= clamp(lit, 0, 1); rr(g, x + 18, cy - 9, w - 36, wrapped.length * lh + 2, 10); g.fillStyle = 'rgba(236,149,71,0.24)'; g.fill(); g.lineWidth = 3; g.strokeStyle = ORANGE; g.stroke(); g.restore(); }
      let left = Math.floor((t - r.at) * (r.cps || 40));
      for (let i = 0; i < wrapped.length; i++) {
        const s = wrapped[i].slice(0, Math.max(0, left)), typing = left < wrapped[i].length;
        let w;   // the first line carries the shell mark (MK.termRow: the film's standard '$'), the rest sit under the command
        if (i === 0 && MK.termRow) w = MK.termRow(g, 'shell', '$ ' + s, x + 36, cy) - cw * 2;
        else { if (i === 0) { g.fillStyle = MKE.SHELL_MARK; g.fillText('$', x + 36, cy); } g.fillStyle = '#E8ECF2'; g.fillText(s, x + 36 + cw * 2, cy); w = g.measureText(s).width; }
        if (typing) { g.fillStyle = GOLD; g.fillRect(x + 40 + cw * 2 + w, cy + 2, px * 0.55, px * 1.05); }
        left -= wrapped[i].length + 1; cy += lh; if (typing) break;
      }
    }
    g.restore();
  };

  // ------------------------------------------------------------ the author's chair, turning its back on a screen
  // The author is never drawn: their verdict lands on their chair (MK.chair, the film's standard, D's black director's chair).
  // As turn runs 0 to 1 it swings round (a squash through edge-on). No lettering: BUILD.md keeps "OSITA MILES" for C05 and
  // C17's opening. B01 no longer calls it (its step 8 lands a note on MK.chair's seat instead); kept for other callers.
  // (x, y) the feet, s MK.chair's scale; o is passed on to MK.chair (note, tick, stamp). Returns MK.chair's anchors.
  MKE.authorChair = function (g, x, y, s, turn, o) {
    const u = clamp(turn || 0, 0, 1), sx = Math.max(0.04, Math.abs(Math.cos(u * Math.PI))), dx = 50 * s * u;
    if (!MK.chair) { MKE.chairSide(g, x + dx, y, s * 1.55, lerp(1, -1, u)); return { back: [x + dx, y - 511 * s], seat: [x + dx, y - 300 * s] }; }
    g.save(); g.translate(x + dx, 0); g.scale(sx, 1); g.translate(-(x + dx), 0);
    const A = MK.chair(g, x + dx, y, s, Object.assign({}, o, { name: null }));
    g.restore(); return A;
  };

  // ------------------------------------------------------------ the director's chair from the side
  // feet at (x, y); dir 1 faces left (toward the screen), -1 faces right (turned away); between, it turns
  MKE.chairSide = function (g, x, y, s, dir) {
    const d = Math.abs(dir) < 0.1 ? (dir < 0 ? -0.1 : 0.1) : dir; g.save(); g.translate(x, y);
    g.beginPath(); g.ellipse(0, 6, 150 * s, 18 * s, 0, 0, 7); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    g.scale(s * d, s);
    const post = (x0, y0, x1, y1) => { line(g, x0, y0, x1, y1, 18, INK); line(g, x0, y0, x1, y1, 10, WOOD); };
    post(-96, 0, -70, -214); post(96, 0, 84, -470);                                // the front leg, the back leg and back post
    post(-100, -214, 96, -214);                                                    // the seat rail
    post(-108, -318, 92, -318); post(-78, -214, -78, -318);                        // the arm rail and its upright
    rr(g, -92, -238, 184, 34, 8); fs(g, SLATE, 4.6);                               // the seat canvas
    rr(g, 70, -474, 30, 150, 8); fs(g, SLATE, 4.6);                                // the back canvas, edge on
    g.restore();
  };

  // ------------------------------------------------------------ the critics' scores
  // One line per set (the mean of eight scores, in the order the critiques were saved), unlabelled, under the bar. The first
  // series is the best-scored set. o.k reveals left to right; o.peak lights its highest point; o.fall draws its last critique.
  MKE.chart = function (g, x, y, w, h, o) {
    o = o || {}; const S = o.series || [], lo = 4.2, hi = 7.9, L = x + 120, R = x + w - 70, T = y + 70, B = y + h - 70;
    const X = i => L + i * (R - L) / 10, Y = v => B - (v - lo) / (hi - lo) * (B - T);
    for (const v of [5, 6, 7]) { line(g, L - 16, Y(v), R, Y(v), 2.5, 'rgba(28,28,28,0.14)'); text(g, String(v), L - 34, Y(v) + 2, { px: 48, weight: 800, align: 'right', color: '#6A7180' }); }
    line(g, L - 16, T - 30, L - 16, B + 10, 4.6); line(g, L - 16, B + 10, R, B + 10, 4.6);
    const k = o.k == null ? 1 : o.k; g.save(); g.beginPath(); g.rect(L - 14, T - 60, (R - L + 40) * k, B - T + 80); g.clip();
    S.forEach((d, si) => { if (!si) return; g.beginPath(); d.forEach((v, i) => i ? g.lineTo(X(i), Y(v)) : g.moveTo(X(i), Y(v))); g.lineWidth = 5; g.strokeStyle = 'rgba(92,116,146,0.8)'; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke();
      d.forEach((v, i) => { g.beginPath(); g.arc(X(i), Y(v), d.length === 1 ? 9 : 6, 0, 7); g.fillStyle = '#5C7492'; g.fill(); }); });
    const d0 = S[0] || [], n0 = d0.length - 1, fall = clamp(o.fall || 0, 0, 1);
    for (const [lw, col] of [[14, INK], [8, ORANGE]]) { g.beginPath(); for (let i = 0; i < n0; i++) i ? g.lineTo(X(i), Y(d0[i])) : g.moveTo(X(i), Y(d0[i]));
      if (fall > 0) g.lineTo(lerp(X(n0 - 1), X(n0), fall), lerp(Y(d0[n0 - 1]), Y(d0[n0]), fall)); g.lineWidth = lw; g.strokeStyle = col; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); }
    for (let i = 0; i < n0; i++) { g.beginPath(); g.arc(X(i), Y(d0[i]), 10, 0, 7); fs(g, ORANGE, 3.4); }
    g.restore();
    // the bar
    g.save(); g.setLineDash([26, 16]); line(g, L - 16, Y(o.bar || 7.5), R + 30, Y(o.bar || 7.5), 7 + 4 * (o.barPulse || 0), RED); g.restore();
    return { X, Y, L, R, T, B, peak: [X(n0 - 1), Y(d0[n0 - 1])], last: [X(n0), Y(d0[n0])] };
  };

  window.MKE = MKE;
})();
