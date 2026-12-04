/* HOW WE MAKE FILMS WITH CLAUDE · making-of graphics (global MK)
   The pieces the series kits lack, drawn in the kits' look (flat fills, an even ink outline, Nunito):
     MK.load(base)                         preload the real media (stills from the films, reference sheets) listed in MK.MEDIA
     MK.screen(g, name, x, y, w, h, o)     a monitor or cinema screen with a real still: o.bezel 'monitor'|'cinema'|'frame'|'none',
                                           o.label (caption chip under it), o.stand, o.k (0..1 pop-in), o.fit 'cover'|'contain',
                                           o.zoom (slow push inside the screen), o.dim
     MK.doc(g, x, y, w, h, o)              a paper document: o.title, o.rows [{text, sub}], o.lit (row index lit), o.done (rows ticked),
                                           o.typed (0..1 of the rows shown), o.mono
     MK.cork(g, x, y, w, h, o)             a corkboard: o.items [{img, x, y, w, h, rot, label, pin}], positions relative to the board
     MK.term(g, x, y, w, h, o)             a terminal window: o.title, o.lines (see THE TERMINAL below), o.typed (chars shown), o.cursor,
                                           o.claudeDefault (old '> ' strings are Claude's, not the author's)
     MK.chip(g, text, x, y, o)             a label chip (o.color, o.px, o.align, o.upper); MK.nameChip: the same, upper case by default
     MK.bigText(g, text, x, y, o)          a headline in the kit's font with an ink outline

   STANDARDS (round 2; design/BUILD.md "Standards (round 2)"): one version of each thing that recurs, for every chapter.
     MK.room(c, o)                         the studio's room (A's): cream panelled wall, dado rail, skirting, plank floor; o.wall, o.floor, o.floorY
     MK.studio(c, o)                       the studio staged in one call: the room plus, each on its option, the shelf (o.shelf, with the merged
                                           films' thumbnails; o.shelfCan the film can, from C10 on; o.book the handbook on it), the desk (o.desk),
                                           the laptop (o.laptop, D's size), the earshot headphones (o.phones), the author's chair (o.chair), o.dim.
                                           Returns the anchors: floorY, desk, laptop (screen rect), phones, chair (MK.chair's), shelf, can, book, hero
     MK.desk, MK.laptop, MK.shelf, MK.headphones   the studio's pieces on their own (A's drawings)
     MK.chair(g, x, y, s, o)               the author's chair (D's black director's chair; the author is never drawn): o.name lettered on the
                                           back ("OSITA MILES"), o.tick (sign-off, 0..1), o.note (a note lands on the seat, 0..1), o.stamp
                                           {text, k} (a YES on the back), o.dim. Returns anchors {seat, back, card, top, x, y, s}
     MK.cursorTap(g, x, y, t, t0, o)       a cursor glides in and taps at t0 with a ripple: the author's "Go", never the hero's hand
     MK.book(g, x, y, s, o)                the handbook (A's upright teal book with the star): o.pages (thicker as it grows), o.open, o.color,
                                           o.base (y is the surface it stands on). MK.bookGrow(g, x, y, s, pages, k) "one page thicker" (C04's beat)
     MK.filmCan(g, x, y, s, o)             the film can (B's): o.label (default "CUT 32 · 5:15"), o.lid (1 closed), o.reel, o.base
     MK.titleLockup(g, x, y, s, o)         the title (A's): capitals, WITH CLAUDE in yellow, the cines-engine chip; (x, y) its centre
     MK.agentFaces, MK.agent(g, who, x, y, r, role, o), MK.agentTable(c, o), MK.REVIEWERS, MK.reviewer(g, who, x, y, s, o)
                                           the cast of agents and reviewers (D's badge faces, teal role chips)

   THE TERMINAL (MK.term lines; MK.termRow draws one row): the mark says who is speaking.
     '>'  yellow, the whole line   words the AUTHOR typed                 {who: 'author', text}  or the string '> text'
     '●'  orange bullet, white     what CLAUDE does or says               {who: 'claude', text}  or '● text' / '• text'
     '$'  grey-green, white        a shell command                        {who: 'shell', text}   or '$ text'
     '└'  grey, indented           a command's output                     {who: 'out', text}
     a plain string or {text, color} is drawn as given (a continuation line, a file's contents).
   Old strings that start with '>' are the author's, except where the caller passes o.claudeDefault: true (then they are Claude's).
   An object's text may hold '\n': its next lines are indented and keep the speaker's colour. o.lit on an object lights the row.

   SCREENS: a moving clip plays on the dark-bezel monitor (MK.clipFrame default, o.style 'monitor'); a still, a sheet or a before/after
   pair is a cream-framed print (o.style 'print', i.e. MK.screen bezel 'frame'). MK.screen takes the same o.style.
   CHIPS: upper case for names of things (films, studios, agents' roles: MK.nameChip or o.upper: true); descriptions, numbers, code, file
   names and names their makers write in lower case (cines-engine, earshot) keep their case.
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
  // Real video (a clip from one of the films) plays inside a shot: declare it on the shot,
  //   { at, name, clips: [{ name: 'dw_finger', rect: [x, y, w, h], srcIn: 83.0, audio: true, gain: -6, from: 0, to: null }], draw(c) {...} }
  // and draw its frame in draw() with MK.clipFrame(c, c.shot.clips[0]) (bezel and a dark placeholder). The video itself is laid
  // in after the render by tools/inserts.js + tools/inserts.py (ffmpeg), on top of everything, for the shot's span (from/to
  // trim it, in seconds from the shot's start). So: no camera push and no transition on a shot that plays a clip, and keep
  // other graphics clear of its rect. Sources are named in MK.addClips({name: {src: 'path from the production folder'}}).
  MK.CLIPS = {};
  MK.addClips = function (map) { Object.assign(MK.CLIPS, map); };
  // The rule for screens: a moving clip plays on the dark-bezel monitor (the default, o.style 'monitor'); a still, a sheet or a
  // before/after pair sits in a cream-framed print (o.style 'print', the same as o.bezel 'frame'). o.bezel 'none' has no frame.
  MK.clipFrame = function (c, clip, o) {
    o = o || {}; if (o.style && !o.bezel) o = Object.assign({}, o, { bezel: o.style === 'print' ? 'frame' : 'monitor' });
    const g = c.g, [x, y, w, h] = clip.rect, b = o.bezel === 'none' ? 0 : (o.bezel === 'frame' ? 14 : 20);
    g.save(); if (c.screen) c.screen();
    if (b) { rr(g, x - b, y - b, w + 2 * b, h + 2 * b, o.bezel === 'frame' ? 8 : 24); fillStroke(g, o.bezel === 'frame' ? '#F3E3C8' : '#2E323A', 4.6); }
    g.fillStyle = '#0D0F13'; g.fillRect(x, y, w, h);
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + b + 44, { color: o.labelColor || TEAL, px: o.labelPx || 34 });
    g.restore();
  };

  // The recurring "Copy this" card that ends most chapters: an orange card with a star, the words COPY THIS and the one
  // takeaway. Slides up from below at t0 and stays until t1 (global seconds); the same look and motion every time.
  MK.copyCard = function (c, text, t0, t1, o) {
    o = o || {}; const g = c.g, t = c.t; if (t < t0 || (t1 != null && t > t1)) return;
    const k = FILM.clamp((t - t0) / 0.45, 0, 1), e = 1 - Math.pow(1 - k, 3), out = t1 != null ? FILM.clamp((t1 - t) / 0.3, 0, 1) : 1;
    const w = o.w || 1180, x = (o.x == null ? 960 : o.x) - w / 2, y = (o.y == null ? 830 : o.y) + (1 - e) * 260;
    g.save(); if (c.screen) c.screen(); g.globalAlpha *= Math.min(e * 1.6, 1) * out;
    g.font = '800 46px ' + FONT; const lines = []; let cur = '';
    for (const wd of text.split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (g.measureText(tr).width > w - 230) { lines.push(cur); cur = wd; } else cur = tr; }
    if (cur) lines.push(cur);
    const h = 92 + lines.length * 58;
    rr(g, x + 10, y + 12, w, h, 26); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, x, y, w, h, 26); fillStroke(g, '#FFF3E2', 4.6);
    rr(g, x, y, 170, h, 26); g.save(); g.clip(); g.fillStyle = ORANGE; g.fillRect(x, y, 170, h); g.restore();
    g.beginPath(); g.moveTo(x + 170, y); g.lineTo(x + 170, y + h); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    const cx = x + 85, cy = y + h / 2, R = 44, r = 19; g.beginPath();   // a five-point star
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rad = i % 2 ? r : R; g.lineTo(cx + rad * Math.cos(a), cy + rad * Math.sin(a)); }
    g.closePath(); fillStroke(g, '#FFE08A', 3.4);
    g.font = '900 34px ' + FONT; g.fillStyle = ORANGE; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText('COPY THIS', x + 206, y + 26);
    g.font = '800 46px ' + FONT; g.fillStyle = INK; lines.forEach((ln, i) => g.fillText(ln, x + 206, y + 70 + i * 58));
    g.restore();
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
    o = o || {}; if (o.upper) text = String(text).toUpperCase();
    const px = o.px || 40; g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + FONT;
    const w = g.measureText(text).width + px * 1.1, h = px * 1.55, ax = o.align === 'left' ? x : o.align === 'right' ? x - w : x - w / 2;
    rr(g, ax, y - h / 2, w, h, h / 2); fillStroke(g, o.color || TEAL, o.lw == null ? 3.4 : o.lw);
    g.fillStyle = o.ink || '#FFFFFF'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText(text, ax + w / 2, y + px * 0.04); g.restore();
    return { x: ax, y: y - h / 2, w, h };
  };
  // a chip that names a thing (a film, a studio, an agent's role): upper case unless o.upper is false
  MK.nameChip = function (g, text, x, y, o) { return MK.chip(g, text, x, y, Object.assign({ upper: true }, o || {})); };
  MK.bigText = function (g, text, x, y, o) {
    o = o || {}; const px = o.px || 96; g.save(); g.font = (o.weight || 900) + ' ' + px + 'px ' + FONT; g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic';
    g.lineJoin = 'round'; g.lineWidth = px * 0.16; g.strokeStyle = INK; g.strokeText(text, x, y); g.fillStyle = o.color || '#FFFFFF'; g.fillText(text, x, y); g.restore();
  };
  MK.screen = function (g, name, x, y, w, h, o) {
    o = o || {}; const s = pop(o.k); const bez = o.bezel || (o.style === 'print' ? 'frame' : 'monitor'), b = bez === 'none' ? 0 : bez === 'frame' ? 14 : 22;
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
      for (const R of MK.termRows(o.lines || [], o)) {
        if (left <= 0) break;
        const shown = R.s.slice(0, Math.max(0, Math.floor(left))); left -= R.s.length + 6;
        if (R.lit) { rr(g, x + 18, cy - 8, w - 36, lh + 2, 10); g.fillStyle = 'rgba(236,149,71,0.24)'; g.fill(); g.lineWidth = 3; g.strokeStyle = ORANGE; g.stroke(); }
        const sw = MK.termRow(g, R.kind, shown, cx, cy, { color: R.color });
        if (o.cursor && left <= 0) { g.fillStyle = '#F2C37A'; g.fillRect(cx + sw + 4, cy + 2, px * 0.55, px * 1.05); }
        cy += lh; if (cy > y + h - lh) break;
      }
    });
  };
  // THE TERMINAL's speakers (see the top of this file): the mark and its colours
  MK.TERM = { author: '#F2C37A', bullet: ORANGE, claude: '#E8ECF2', prompt: '#8DB596', shell: '#E8ECF2', out: '#B9C3D0', plain: '#E8ECF2',
    mark: { author: '> ', claude: '● ', shell: '$ ', out: '  └ ' } };
  // lines (strings or objects) -> rows {kind: 'author'|'claude'|'shell'|'plain', s (the text with its mark), color, lit}
  MK.termRows = function (lines, o) {
    o = o || {}; const T = MK.TERM, out = [];
    for (const ln of lines) {
      let who, text;
      if (typeof ln === 'string') {
        if (ln.startsWith('>')) { if (!o.claudeDefault) { out.push({ kind: 'author', s: ln }); continue; } who = 'claude'; text = ln.replace(/^>\s?/, ''); }
        else if (ln.startsWith('$ ')) { who = 'shell'; text = ln.slice(2); }
        else if (/^[●•] /.test(ln)) { who = 'claude'; text = ln.slice(2); }
        else { out.push({ kind: 'plain', s: ln }); continue; }
      } else if (ln && ln.who) { who = ln.who; text = String(ln.text == null ? '' : ln.text); }
      else { out.push({ kind: 'plain', s: String(ln.text), color: ln.color, lit: ln.lit }); continue; }
      const parts = text.split('\n'), color = ln.color, lit = ln.lit;
      parts.forEach((p, i) => {
        if (who === 'out') out.push({ kind: 'plain', s: (i ? '    ' : T.mark.out) + p, color: color || T.out, lit });
        else if (i) out.push({ kind: 'plain', s: '  ' + p, color: color || (who === 'author' ? T.author : T.claude), lit });
        else if (who === 'author') out.push({ kind: 'author', s: p.startsWith('>') ? p : T.mark.author + p, color, lit });
        else out.push({ kind: who === 'shell' ? 'shell' : 'claude', s: (who === 'shell' ? T.mark.shell : T.mark.claude) + p, color, lit });
      });
    }
    return out;
  };
  // one row at (x, y) in the current (mono) font: the mark in its colour, then the text; returns the row's width
  MK.termRow = function (g, kind, s, x, y, o) {
    o = o || {}; const T = MK.TERM;
    if ((kind === 'claude' || kind === 'shell') && s.length) {
      const cw = g.measureText('M').width, rest = s.slice(1);
      g.fillStyle = kind === 'claude' ? T.bullet : T.prompt; g.fillText(s.slice(0, 1), x, y);
      g.fillStyle = o.color || (kind === 'claude' ? T.claude : T.shell); g.fillText(rest, x + cw, y);
      return cw + g.measureText(rest).width;
    }
    g.fillStyle = o.color || (kind === 'author' ? T.author : T.plain); g.fillText(s, x, y); return g.measureText(s).width;
  };
  window.MK = MK;
})();
