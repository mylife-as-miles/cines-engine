/* HOW WE MAKE FILMS WITH CLAUDE · making-of graphics (global MK)
   The pieces the series kits lack, drawn in the kits' look (flat fills, an even ink outline, Nunito):
     MK.load(base)                         preload the real media (stills from the films, reference sheets) listed in MK.MEDIA
     MK.screen(g, name, x, y, w, h, o)     a monitor or cinema screen with a real still: o.bezel 'monitor'|'cinema'|'frame'|'none',
                                           o.label (caption chip under it), o.stand, o.k (0..1 pop-in), o.fit 'cover'|'contain',
                                           o.zoom (slow push inside the screen), o.dim
     MK.doc(g, x, y, w, h, o)              a paper document: o.title, o.rows [{text, sub}], o.lit (row index lit), o.done (rows ticked),
                                           o.typed (0..1 of the rows shown), o.mono
     MK.cork(g, x, y, w, h, o)             a corkboard: o.items [{img, x, y, w, h, rot, label, pin}], positions relative to the board
     MK.term(g, x, y, w, h, o)             a terminal window: o.title, o.lines [string], o.typed (chars shown), o.cursor
     MK.chip(g, text, x, y, o)             a label chip (o.color, o.px, o.align)
     MK.bigText(g, text, x, y, o)          a headline in the kit's font with an ink outline
   Everything from t; nothing random. */
(function () {
  const MK = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MK.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER };

  // ------------------------------------------------------------ media
  // Paths relative to the production folder. Stills from the films live in out/media (made by tools/media.py, not in git);
  // reference sheets are read where they are committed.
  MK.MEDIA = {
    woh_cathedral: 'out/media/woh_5.jpg', woh_girl: 'out/media/woh_50.jpg', woh_council: 'out/media/woh_120.jpg',
    woh_door: 'out/media/woh_170.jpg', woh_fleet: 'out/media/woh_290.jpg', woh_chalk: 'out/media/woh_305.jpg',
    dw_finger: 'out/media/dw_83.jpg', dw_depressing: 'out/media/dw_264.jpg', dw_dontknow: 'out/media/dw_440.5.jpg',
    dw_chazron: 'out/media/dw_120.jpg', dw_stan: 'out/media/dw_200.jpg',
    ref_stan: '../../ai-film/d-word/refs/C01_stan_sheet.png', ref_karen: '../../ai-film/d-word/refs/C05_karen_sheet.png',
    ref_office: '../../ai-film/d-word/refs/E01_open-office.png', ref_terminal: '../../ai-film/d-word/refs/P06_soul-intake-terminal.png',
    ref_serath: '../../ai-film/the-weight-of-heaven/refs/CHAR_C01_serath.jpg', ref_cathedral: '../../ai-film/the-weight-of-heaven/refs/ENV_E01_cathedral.jpg',
    ref_bell: '../../ai-film/the-weight-of-heaven/refs/PROP_P01_marriage-bell.jpg', ref_flagship: '../../ai-film/the-weight-of-heaven/refs/SHIP_V01_flagship.jpg',
  };
  MK.img = {};
  MK.add = function (map) { Object.assign(MK.MEDIA, map); };   // a sequence registers its own media at load time
  // Real video plays where a sequence calls MK.clip: the engine draws the screen's frame and records the insert; the
  // video itself is laid in afterwards by tools/inserts.py (ffmpeg), so the picture stays deterministic and fast.
  MK.CLIPS = {};          // name -> {src: path, in: seconds into the source}
  MK.inserts = [];        // filled by tools/inserts.js: [{name, t0, t1, rect:[x,y,w,h], srcIn, audio}]
  MK.clipAt = {};         // per frame: what was drawn where (read by tools/inserts.js)
  MK.addClips = function (map) { Object.assign(MK.CLIPS, map); };
  MK.clip = function (c, name, x, y, w, h, o) {
    o = o || {};   // a clip window: o.t0 (when the clip starts, global s), o.srcIn (s into the source), o.audio (play its sound), o.bezel
    const b = o.bezel === 'none' ? 0 : 18;
    const g = c.g;
    if (b) { rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 22); fillStroke(g, '#2E323A', 4.6); }
    g.fillStyle = '#0D0F13'; g.fillRect(x, y, w, h);
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + b + 44, { color: o.labelColor || TEAL, px: o.labelPx || 34 });
    MK.clipAt[name + '@' + (o.t0 || 0).toFixed(3)] = { name, t0: o.t0 || 0, srcIn: o.srcIn || 0, audio: !!o.audio, gain: o.gain == null ? 0 : o.gain, rect: [x, y, w, h], t: c.t };
  };
  MK.load = function (base) {
    base = base || '';
    return Promise.all(Object.entries(MK.MEDIA).map(([k, p]) => new Promise((res) => {
      const im = new Image(); im.onload = () => { MK.img[k] = im; res(true); }; im.onerror = () => { console.warn('[mk] missing media ' + k + ' ' + p); res(false); }; im.src = base + p;
    })));
  };

  // ------------------------------------------------------------ helpers
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fillStroke(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); } }
  function pop(k) { if (k == null || k >= 1) return 1; const e = Math.max(0, Math.min(1, k)); const s = 0.35 + 0.65 * (1 + 2.2 * Math.pow(e - 1, 3) + 1.2 * Math.pow(e - 1, 2)); return Math.max(0.35, s); }
  function around(g, x, y, s, fn) { g.save(); g.translate(x, y); g.scale(s, s); g.translate(-x, -y); fn(); g.restore(); }
  function drawImg(g, im, x, y, w, h, fit, zoom) {
    if (!im) { g.fillStyle = '#556'; g.fillRect(x, y, w, h); return; }
    const ir = im.width / im.height, r = w / h; let sw, sh;
    if ((fit || 'cover') === 'cover' ? ir > r : ir < r) { sh = im.height; sw = sh * r; } else { sw = im.width; sh = sw / r; }
    if (fit === 'contain') { const k = Math.min(w / im.width, h / im.height); const dw = im.width * k, dh = im.height * k; g.fillStyle = '#14161A'; g.fillRect(x, y, w, h); g.drawImage(im, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh); return; }
    const z = zoom || 1; sw /= z; sh /= z;
    g.drawImage(im, (im.width - sw) / 2, (im.height - sh) / 2, sw, sh, x, y, w, h);
  }
  MK.drawImg = drawImg;

  // ------------------------------------------------------------ the pieces
  MK.chip = function (g, text, x, y, o) {
    o = o || {}; const px = o.px || 40; g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + FONT;
    const w = g.measureText(text).width + px * 1.1, h = px * 1.55, ax = o.align === 'left' ? x : o.align === 'right' ? x - w : x - w / 2;
    rr(g, ax, y - h / 2, w, h, h / 2); fillStroke(g, o.color || TEAL, o.lw == null ? 3.4 : o.lw);
    g.fillStyle = o.ink || '#FFFFFF'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText(text, ax + w / 2, y + px * 0.04); g.restore();
    return { x: ax, y: y - h / 2, w, h };
  };
  MK.bigText = function (g, text, x, y, o) {
    o = o || {}; const px = o.px || 96; g.save(); g.font = (o.weight || 900) + ' ' + px + 'px ' + FONT; g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic';
    g.lineJoin = 'round'; g.lineWidth = px * 0.16; g.strokeStyle = INK; g.strokeText(text, x, y); g.fillStyle = o.color || '#FFFFFF'; g.fillText(text, x, y); g.restore();
  };
  MK.screen = function (g, name, x, y, w, h, o) {
    o = o || {}; const s = pop(o.k); const bez = o.bezel || 'monitor', b = bez === 'none' ? 0 : bez === 'frame' ? 14 : 22;
    around(g, x + w / 2, y + h / 2, s, () => {
      if (o.k != null && o.k < 1) g.globalAlpha *= Math.min(1, o.k * 3);
      if (o.stand && bez === 'monitor') {   // a stand under the monitor
        g.beginPath(); g.moveTo(x + w / 2 - 40, y + h + b); g.lineTo(x + w / 2 + 40, y + h + b); g.lineTo(x + w / 2 + 56, y + h + b + 70); g.lineTo(x + w / 2 - 56, y + h + b + 70); g.closePath(); fillStroke(g, '#4A4F59', 3.4);
        rr(g, x + w / 2 - 150, y + h + b + 62, 300, 22, 10); fillStroke(g, '#3D414A', 3.4);
      }
      if (b) { rr(g, x - b, y - b, w + 2 * b, h + 2 * b, bez === 'frame' ? 8 : 26); fillStroke(g, bez === 'frame' ? '#F3E3C8' : '#2E323A', 4.6); }
      g.save(); rr(g, x, y, w, h, bez === 'none' ? 18 : 8); g.clip(); drawImg(g, MK.img[name], x, y, w, h, o.fit, o.zoom);
      if (o.dim) { g.fillStyle = 'rgba(10,12,18,' + o.dim + ')'; g.fillRect(x, y, w, h); }
      // a soft glass glint
      const gr = g.createLinearGradient(x, y, x + w * 0.6, y + h); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(0.35, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x, y, w, h);
      g.restore();
      rr(g, x, y, w, h, bez === 'none' ? 18 : 8); fillStroke(g, null, bez === 'none' ? 4.6 : 2.8);
      if (o.label) MK.chip(g, o.label, x + w / 2, y + h + b + (o.stand ? 120 : 44), { color: o.labelColor || TEAL, px: o.labelPx || 34 });
    });
  };
  MK.doc = function (g, x, y, w, h, o) {
    o = o || {}; const s = pop(o.k); const rows = o.rows || [], n = o.typed == null ? rows.length : Math.floor(rows.length * o.typed + 1e-6);
    around(g, x + w / 2, y + h / 2, s, () => {
      rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
      rr(g, x, y, w, h, 18); fillStroke(g, PAPER, 4.6);
      if (o.title) {
        g.save(); rr(g, x, y, w, 96, 18); g.clip(); g.fillStyle = o.titleColor || TEAL; g.fillRect(x, y, w, 96); g.restore();
        g.beginPath(); g.moveTo(x, y + 96); g.lineTo(x + w, y + 96); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
        g.font = '900 46px ' + FONT; g.fillStyle = '#FFFFFF'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(o.title, x + 34, y + 50);
      }
      const top = y + (o.title ? 128 : 36), rh = o.rowH || Math.min(64, (h - (top - y) - 24) / Math.max(1, rows.length));
      for (let i = 0; i < n; i++) {
        const r = typeof rows[i] === 'string' ? { text: rows[i] } : rows[i], ry = top + i * rh;
        if (o.lit === i) { rr(g, x + 18, ry - 6, w - 36, rh - 4, 12); g.fillStyle = '#FFE3B8'; g.fill(); g.lineWidth = 3; g.strokeStyle = ORANGE; g.stroke(); }
        const px = Math.min(44, rh * 0.62);
        g.font = (o.lit === i ? 900 : 800) + ' ' + px + 'px ' + (o.mono ? MONO : FONT); g.fillStyle = o.lit === i ? INK : '#2D3340'; g.textBaseline = 'middle'; g.textAlign = 'left';
        g.fillText(r.text, x + 40, ry + rh / 2 - 2);
        if (r.sub) { g.font = '700 ' + Math.round(px * 0.72) + 'px ' + FONT; g.fillStyle = '#6A7180'; g.textAlign = 'right'; g.fillText(r.sub, x + w - 40, ry + rh / 2 - 2); }
        if (o.done && o.done.includes(i)) { g.font = '900 ' + px + 'px ' + FONT; g.fillStyle = TEAL; g.textAlign = 'right'; g.fillText('✓', x + w - 36, ry + rh / 2); }
      }
    });
  };
  MK.cork = function (g, x, y, w, h, o) {
    o = o || {};
    rr(g, x - 26, y - 26, w + 52, h + 52, 20); fillStroke(g, '#9A6B43', 4.6);
    rr(g, x, y, w, h, 8); fillStroke(g, '#D2A26B', 3.4);
    g.save(); rr(g, x, y, w, h, 8); g.clip(); g.fillStyle = 'rgba(150,104,60,0.35)';   // cork flecks, seeded
    let s = 12345; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 420; i++) { g.beginPath(); g.arc(x + rnd() * w, y + rnd() * h, 2 + rnd() * 3, 0, 7); g.fill(); }
    g.restore();
    for (const it of o.items || []) {
      const k = pop(it.k); g.save(); g.translate(x + it.x + it.w / 2, y + it.y + it.h / 2); g.rotate((it.rot || 0) * Math.PI / 180); g.scale(k, k);
      g.fillStyle = 'rgba(28,28,28,0.22)'; g.fillRect(-it.w / 2 + 10, -it.h / 2 + 12, it.w, it.h);
      rr(g, -it.w / 2 - 10, -it.h / 2 - 10, it.w + 20, it.h + 20, 4); fillStroke(g, PAPER, 3.4);
      g.save(); g.beginPath(); g.rect(-it.w / 2, -it.h / 2, it.w, it.h); g.clip(); drawImg(g, MK.img[it.img], -it.w / 2, -it.h / 2, it.w, it.h, it.fit || 'cover'); g.restore();
      g.beginPath(); g.rect(-it.w / 2, -it.h / 2, it.w, it.h); g.lineWidth = 2.3; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.arc(0, -it.h / 2 - 2, 14, 0, 7); fillStroke(g, it.pin || '#D14A44', 3.4);
      if (it.label) { g.rotate(-(it.rot || 0) * Math.PI / 180); MK.chip(g, it.label, 0, it.h / 2 + 46, { px: 30, color: it.labelColor || TEAL }); }
      g.restore();
    }
  };
  MK.term = function (g, x, y, w, h, o) {
    o = o || {}; const s = pop(o.k);
    around(g, x + w / 2, y + h / 2, s, () => {
      rr(g, x, y, w, h, 20); fillStroke(g, '#1F232B', 4.6);
      g.save(); rr(g, x, y, w, 64, 20); g.clip(); g.fillStyle = '#343A45'; g.fillRect(x, y, w, 64); g.restore();
      g.beginPath(); g.moveTo(x, y + 64); g.lineTo(x + w, y + 64); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
      ['#E5675C', '#EDB549', '#6CC072'].forEach((c, i) => { g.beginPath(); g.arc(x + 40 + i * 40, y + 32, 12, 0, 7); g.fillStyle = c; g.fill(); });
      g.font = '800 30px ' + FONT; g.fillStyle = '#C9D1DC'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.title || 'Claude Code', x + w / 2, y + 33);
      let left = o.typed == null ? 1e9 : o.typed; const px = o.px || 34, lh = px * 1.45; g.font = '600 ' + px + 'px ' + MONO; g.textAlign = 'left'; g.textBaseline = 'top';
      let cy = y + 96, cx = x + 36;
      for (const ln of o.lines || []) {
        if (left <= 0) break; const str = typeof ln === 'string' ? ln : ln.text, col = typeof ln === 'string' ? (str.startsWith('>') ? '#F2C37A' : '#E8ECF2') : ln.color;
        const shown = str.slice(0, Math.max(0, Math.floor(left))); left -= str.length + 6; g.fillStyle = col || '#E8ECF2'; g.fillText(shown, cx, cy);
        if (o.cursor && left <= 0) { const cw = g.measureText(shown).width; g.fillStyle = '#F2C37A'; g.fillRect(cx + cw + 4, cy + 2, px * 0.55, px * 1.05); }
        cy += lh; if (cy > y + h - lh) break;
      }
    });
  };
  window.MK = MK;
})();
