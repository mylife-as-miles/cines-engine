/* HOW WE MAKE FILMS WITH CLAUDE · making-of graphics (global MK)
   The pieces the series kits lack, drawn in the kits' look (flat fills, an even ink outline, Nunito):
     MK.load(base)                         preload the real media (stills from the films, reference sheets) listed in MK.MEDIA
     MK.screen(g, name, x, y, w, h, o)     a monitor or cinema screen with a real still: o.bezel 'monitor'|'cinema'|'frame'|'none',
                                           o.label (caption chip under it), o.stand, o.k (0..1 pop-in), o.fit 'cover'|'contain',
                                           o.zoom (slow push inside the screen), o.dim
     MK.doc(g, x, y, w, h, o)              a paper document: o.title, o.rows [{text, sub}], o.lit (row index lit), o.done (rows ticked),
                                           o.typed (0..1 of the rows shown), o.mono
     MK.cork(g, x, y, w, h, o)             a corkboard: o.items [{img, x, y, w, h, rot, label, pin}], positions relative to the board
     MK.term(g, x, y, w, h, o)             a terminal window: o.title ('' for none; o.titlePx, default 30), o.lines (see THE TERMINAL below), o.typed (chars shown), o.cursor,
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
     MK.withheld(g, x, y, w, h, o), MK.padlock  the "not shown" card: frosted, a padlock, o.label at 48 px (defined in film/mk_b.js, shared)
     MK.agentFaces, MK.agent(g, who, x, y, r, role, o), MK.REVIEWERS, MK.reviewer(g, who, x, y, s, o)
                                           agents and reviewers: small Claude Code windows (never faces or bodies), teal role chips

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
    const w = o.w || 1180, x = (o.x == null ? 960 : o.x) - w / 2;
    g.save(); if (c.screen) c.screen();
    g.font = '800 48px ' + FONT; const lines = []; let cur = '';
    for (const wd of text.split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (g.measureText(tr).width > w - 230) { lines.push(cur); cur = wd; } else cur = tr; }
    if (cur) lines.push(cur);
    const h = 104 + lines.length * 60;
    // the card's bottom stays 60 px clear of the frame: a two-line card sits higher than a one-line card
    const y = Math.min(o.y == null ? 830 : o.y, 1080 - 60 - h - 12) + (1 - e) * 260;
    g.globalAlpha *= Math.min(e * 1.6, 1) * out;
    rr(g, x + 10, y + 12, w, h, 26); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, x, y, w, h, 26); fillStroke(g, '#FFF3E2', 4.6);
    rr(g, x, y, 170, h, 26); g.save(); g.clip(); g.fillStyle = ORANGE; g.fillRect(x, y, 170, h); g.restore();
    g.beginPath(); g.moveTo(x + 170, y); g.lineTo(x + 170, y + h); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    const cx = x + 85, cy = y + h / 2, R = 44, r = 19; g.beginPath();   // a five-point star
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rad = i % 2 ? r : R; g.lineTo(cx + rad * Math.cos(a), cy + rad * Math.sin(a)); }
    g.closePath(); fillStroke(g, '#FFE08A', 3.4);
    g.font = '900 48px ' + FONT; g.fillStyle = ORANGE; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText('COPY THIS', x + 206, y + 22);
    g.font = '800 48px ' + FONT; g.fillStyle = INK; lines.forEach((ln, i) => g.fillText(ln, x + 206, y + 82 + i * 60));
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
      if (o.title !== '') { g.font = '800 ' + (o.titlePx || 30) + 'px ' + FONT; g.fillStyle = '#C9D1DC'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.title || 'Claude Code', x + w / 2, y + 33); }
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

  // ============================================================ STANDARDS (round 2): one version of each recurring thing
  // A's primitives (the radius clamped, round caps and joins), so the pieces moved here from film/mk_a.js draw exactly as before
  function rrc(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fsA(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
  function lineA(g, x0, y0, x1, y1, lw, col) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw || 4.6; g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); }
  // one line of type: o {px, w (weight), color, align, base, mono, maxW (shrinks to fit), outline}
  function txt(g, s, x, y, o) {
    o = o || {}; let px = o.px || 48; const fam = o.mono ? MONO : FONT, wt = o.w || (o.mono ? 600 : 800);
    g.save(); g.font = `${wt} ${px}px ${fam}`;
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { px = px * o.maxW / m; g.font = `${wt} ${px}px ${fam}`; } }
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = o.outline; g.strokeStyle = INK; g.strokeText(s, x, y); }
    g.fillStyle = o.color || INK; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
  }
  const clamp01 = v => Math.max(0, Math.min(1, v)), eo3 = u => 1 - Math.pow(1 - u, 3), lerpA = (a, b, u) => a + (b - a) * u;
  MK.rr = rrc; MK.fs = fsA; MK.line = lineA; MK.text = txt;

  // the "Copy this" star (as on MK.copyCard)
  MK.star = function (g, x, y, R, o) {
    o = o || {}; const r = R * 0.43; g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.beginPath();
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rad = i % 2 ? r : R; g.lineTo(rad * Math.cos(a), rad * Math.sin(a)); }
    g.closePath(); fsA(g, o.fill || '#FFE08A', o.lw || Math.max(2.4, R * 0.08)); g.restore();
  };

  // ------------------------------------------------------------ the studio (A's room; D's furniture as options)
  // the room: wall, a dado rail, skirting and a plank floor; world coordinates; cached per colour
  MK.ROOM = { WALL: '#F5E2C2', FLOOR: '#D99A5E', floorY: 905 };
  MK.room = function (c, o) {
    o = o || {}; const wall = o.wall || MK.ROOM.WALL, floor = o.floor || MK.ROOM.FLOOR, fy = o.floorY || MK.ROOM.floorY;
    const cv = c.cache('mka_studio|' + wall + '|' + floor + '|' + fy, (g) => {
      g.fillStyle = wall; g.fillRect(0, 0, 1920, 1080);
      const gr = g.createRadialGradient(960, 380, 200, 960, 480, 1300); gr.addColorStop(0, 'rgba(255,255,255,0.22)'); gr.addColorStop(1, 'rgba(120,70,30,0.16)'); g.fillStyle = gr; g.fillRect(0, 0, 1920, fy);
      g.fillStyle = 'rgba(160,100,50,0.10)'; g.fillRect(0, fy - 230, 1920, 230);   // the lower wall, a shade darker
      g.fillStyle = '#FFF1DA'; g.fillRect(0, fy - 242, 1920, 16); g.lineWidth = 3.4; g.strokeStyle = INK; g.beginPath(); g.moveTo(0, fy - 242); g.lineTo(1920, fy - 242); g.moveTo(0, fy - 226); g.lineTo(1920, fy - 226); g.stroke();
      g.fillStyle = '#FFF3DE'; g.fillRect(0, fy - 30, 1920, 30); g.beginPath(); g.moveTo(0, fy - 30); g.lineTo(1920, fy - 30); g.stroke();
      g.fillStyle = floor; g.fillRect(0, fy, 1920, 1080 - fy);
      g.strokeStyle = 'rgba(120,70,30,0.35)'; g.lineWidth = 3; let y = fy, h = 24, i = 0;
      while (y < 1080) { g.beginPath(); g.moveTo(0, y); g.lineTo(1920, y); g.stroke(); for (let x = (i * 337) % 520 + 60; x < 1920; x += 520) { g.beginPath(); g.moveTo(x, y); g.lineTo(x - 8, y + h); g.stroke(); } y += h; h *= 1.25; i++; }
      g.lineWidth = 4.6; g.strokeStyle = INK; g.beginPath(); g.moveTo(0, fy); g.lineTo(1920, fy); g.stroke();
    });
    c.g.drawImage(cv, 0, 0);
    return { floorY: fy };
  };
  // a long desk seen from the front: top at y, legs to the floor
  MK.desk = function (g, x, y, w, floorY, o) {
    o = o || {}; const th = 34, col = o.color || '#C98A55', sh = o.shade || '#A96D3F';
    g.save(); g.fillStyle = 'rgba(28,28,28,0.16)'; g.beginPath(); g.ellipse(x + w / 2, floorY + 6, w * 0.52, 16, 0, 0, Math.PI * 2); g.fill();
    for (const lx of [x + 30, x + w - 66]) { rrc(g, lx, y + th - 4, 36, floorY - y - th + 4, 6); fsA(g, sh, 4); }
    rrc(g, x + 40, y + th, w - 80, 70, 6); fsA(g, sh, 4);   // the apron (a drawer rail)
    rrc(g, x, y, w, th, 10); fsA(g, col, 4.6);
    g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(x + 14, y + 6, w - 28, 6);
    g.restore();
  };
  // an open laptop on a desk, screen facing us: cx centre, deskY the desk top, sw the screen width (o.sh its height, 16:9 by
  // default); o.content(g, r) draws the screen, o.bg its colour. Returns the screen rect
  MK.laptop = function (g, cx, deskY, sw, o) {
    o = o || {}; const sh = o.sh || sw * 0.5625, b = Math.max(12, sw * 0.035), lidH = sh + 2 * b, baseH = Math.max(18, sw * 0.05);
    const x = cx - sw / 2, y = deskY - baseH - lidH + 4;
    g.save();
    // the base (keyboard deck seen edge-on)
    g.beginPath(); g.moveTo(cx - sw / 2 - b * 2.2, deskY); g.lineTo(cx + sw / 2 + b * 2.2, deskY); g.lineTo(cx + sw / 2 + b * 1.2, deskY - baseH); g.lineTo(cx - sw / 2 - b * 1.2, deskY - baseH); g.closePath(); fsA(g, '#C1C1C5', 4);
    g.beginPath(); g.moveTo(cx - sw * 0.12, deskY - 2); g.lineTo(cx + sw * 0.12, deskY - 2); g.lineWidth = 3; g.strokeStyle = '#8E8E95'; g.stroke();
    // the lid
    rrc(g, x - b, y, sw + 2 * b, lidH, b * 0.9); fsA(g, '#3A3E47', 4.6);
    const r = { x, y: y + b, w: sw, h: sh };
    g.save(); rrc(g, r.x, r.y, r.w, r.h, 6); g.clip(); g.fillStyle = o.bg || '#11141A'; g.fillRect(r.x, r.y, r.w, r.h);
    if (o.content) o.content(g, r);
    const gl = g.createLinearGradient(r.x, r.y, r.x + r.w * 0.6, r.y + r.h); gl.addColorStop(0, 'rgba(255,255,255,0.10)'); gl.addColorStop(0.4, 'rgba(255,255,255,0)'); g.fillStyle = gl; g.fillRect(r.x, r.y, r.w, r.h);
    g.restore(); rrc(g, r.x, r.y, r.w, r.h, 6); fsA(g, null, 2.6);
    g.beginPath(); g.arc(cx, y + b * 0.5, 3, 0, 7); g.fillStyle = '#666'; g.fill();
    g.restore(); return r;
  };
  // a wall shelf (plank and two brackets), top at y
  MK.shelf = function (g, x, y, w) {
    for (const bx of [x + 60, x + w - 90]) { g.beginPath(); g.moveTo(bx, y + 26); g.lineTo(bx + 30, y + 26); g.lineTo(bx + 30, y + 100); g.closePath(); fsA(g, '#8E5E3A', 3.4); }
    rrc(g, x, y, w, 28, 6); fsA(g, '#B97A4B', 4.6);
  };
  // a merged film's thumbnail standing on a shelf (top at shelfY) in a white frame: the picture's left edge at x, w x h
  MK.thumb = function (g, img, x, shelfY, w, h) {
    rrc(g, x - 6, shelfY - h - 12, w + 12, h + 12, 6); fsA(g, '#FFFFFF', 3.4); drawImg(g, MK.img[img], x, shelfY - h - 6, w, h, 'cover');
  };
  // the earshot headphones (A's, from chapter 1): (x, y) the middle of the band's arc (A's anchor), or with o.anchor 'top' the top
  // of the band; o.label on the band (o.px), or with o.labelAt 'above' a chip above the band (o.labelPx); o.rot; o.cable [x, y] a cord
  // from the left cup to that point (world px)
  MK.headphones = function (g, x, y, s, o) {
    o = o || {}; const top = o.anchor === 'top'; g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s); if (top) g.translate(0, 159);
    if (o.cable) { const lx = (o.cable[0] - x) / s, ly = (o.cable[1] - y) / s - (top ? 159 : 0);
      g.beginPath(); g.moveTo(-150, 96); g.bezierCurveTo(-170, 210, lx - 50, ly + 70, lx, ly); g.lineCap = 'round'; g.lineWidth = 15; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = '#4A4F59'; g.stroke(); }
    g.beginPath(); g.arc(0, 10, 150, Math.PI * 1.08, Math.PI * 1.92); g.lineWidth = 38; g.strokeStyle = INK; g.stroke(); g.lineWidth = 28; g.strokeStyle = '#3B4150'; g.stroke();
    for (const sd of [-1, 1]) { g.save(); g.translate(sd * 140, 40); rrc(g, -46, -62, 92, 124, 40); fsA(g, '#3B4150', 4.6); rrc(g, -30, -44, 60, 88, 26); fsA(g, TEAL, 3.4); g.restore(); }
    if (o.label && o.labelAt !== 'above') MK.chip(g, o.label, 0, -150, { px: o.px || 52, color: ORANGE });
    g.restore();
    const ty = top ? y : y - 159 * s;
    if (o.label && o.labelAt === 'above') MK.chip(g, o.label, x, ty - 16 * s, { px: o.labelPx || 34, color: o.labelColor || ORANGE });
    return { x, top: ty, bottom: ty + 261 * s, w: 372 * s };
  };

  // ------------------------------------------------------------ the handbook (A's upright teal book with the star)
  // a hardback seen from the front, closed (o.open 0) or open on its contents (o.open 1, o.left / o.right draw the pages); o.pages adds
  // thickness (the page block at its side, about 5 px a page at s 1); (x, y) the cover's centre, or with o.base the surface it stands on
  MK.book = function (g, x, y, s, o) {
    o = o || {}; if (o.base) y = y - 208 * s; const op = clamp01(o.open || 0); g.save(); g.translate(x, y); g.scale(s, s);
    const W = 300, H = 400, pg = 18 + (o.pages || 0) * 10;
    if (op < 0.5) {   // closed, standing: the cover with the title
      const k = 1 - op * 2; g.save(); g.scale(Math.max(0.05, k), 1);
      rrc(g, -W / 2 + pg * 0.5, -H / 2 + 8, W, H, 14); fsA(g, '#FFF8EC', 4);   // the page block peeking at the side
      for (let i = 1; i <= Math.min(6, 2 + (o.pages || 0)); i++) { g.beginPath(); g.moveTo(W / 2 + pg * 0.5 - 4, -H / 2 + 8 + i * 8); g.lineTo(W / 2 + pg * 0.5 - 4, H / 2 + 8 - i * 6); g.lineWidth = 2; g.strokeStyle = '#C9B79A'; g.stroke(); }
      rrc(g, -W / 2, -H / 2, W, H, 14); fsA(g, o.color || TEAL, 4.6);
      g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(-W / 2 + 4, -H / 2 + 4, 34, H - 8);
      rrc(g, -W / 2 + 54, -H / 2 + 70, W - 96, 150, 10); fsA(g, CREAM, 3.4);
      txt(g, 'cines-', 18, -H / 2 + 118, { px: 50, w: 900, align: 'center', color: TEAL_D });
      txt(g, 'engine', 18, -H / 2 + 172, { px: 50, w: 900, align: 'center', color: TEAL_D });
      MK.star(g, 18, H / 2 - 92, 40);
      g.restore();
    } else {   // open flat, pages facing us: the contents on the right page
      const k = (op - 0.5) * 2, PW = W * 1.9 * k + W * 0.1;
      rrc(g, -PW - 10, -H / 2 - 10, PW * 2 + 20, H + 26, 18); fsA(g, o.color || TEAL, 4.6);
      rrc(g, -PW, -H / 2, PW, H, 10); fsA(g, '#FFF8EC', 3.4); rrc(g, 0, -H / 2, PW, H, 10); fsA(g, '#FFFDF6', 3.4);
      if (k > 0.8 && o.left) o.left(g, -PW, -H / 2, PW, H);
      if (k > 0.8 && o.right) o.right(g, 0, -H / 2, PW, H);
    }
    g.restore();
    return { x, y, s, top: y - 200 * s, bottom: y + 208 * s, left: x - 150 * s, right: x + (150 + 9 + 5 * (o.pages || 0)) * s };
  };
  // "one page thicker" (chapter 4's beat): k 0..1 adds three pages with a small bounce while a star rises from the book
  MK.bookGrow = function (g, x, y, s, pages, k, o) {
    o = o || {}; k = clamp01(k); const bounce = Math.sin(k * Math.PI) * 0.06, by = o.base ? y - 208 * s : y;
    const B = MK.book(g, x, by, s * (1 + bounce), Object.assign({}, o, { base: false, pages: pages + Math.round(k * 3) }));
    if (k > 0 && k < 1) { g.save(); g.globalAlpha *= 1 - k; MK.star(g, x + 157 * s, by - 160 * s - k * 171 * s, 57 * s); g.restore(); }
    return B;
  };

  // ------------------------------------------------------------ the film can (B's, labelled; on the studio shelf from C10 on)
  // (x, y) the middle of its body, or with o.base the surface it stands on; o.label (default "CUT 32 · 5:15"; null for none),
  // o.lid 0..1 (1 closed, the default), o.reel (the reel shows while the lid is off)
  MK.filmCan = function (g, x, y, s, o) {
    o = o || {}; const lid = o.lid == null ? 1 : o.lid, label = o.label === undefined ? 'CUT 32 · 5:15' : o.label;
    const ink = (fill, lw) => { if (fill) { g.fillStyle = fill; g.fill(); } if (lw !== 0) { g.lineWidth = lw || 4.6; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } };
    if (o.base) y = y - 110 * s;
    g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); g.ellipse(0, 40, 260, 70, 0, 0, 7); ink('#8E96A0', 4.6);
    g.fillStyle = '#8E96A0'; g.fillRect(-260, -10, 520, 50); g.beginPath(); g.moveTo(-260, -10); g.lineTo(-260, 40); g.moveTo(260, -10); g.lineTo(260, 40); g.lineWidth = 4.6; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.ellipse(0, -10, 260, 70, 0, 0, 7); ink('#B8BEC6', 4.6);
    if (o.reel != null) { g.save(); g.globalAlpha *= 1 - lid; g.beginPath(); g.ellipse(0, -14, 180, 48, 0, 0, 7); ink('#2D3340', 3.4); g.beginPath(); g.ellipse(0, -14, 40, 11, 0, 0, 7); ink('#B8BEC6', 3); g.restore(); }
    if (lid > 0) { const ly = lerpA(-260, -18, lid); g.beginPath(); g.ellipse(0, ly, 268, 72, 0, 0, 7); ink('#C9D0D8', 4.6); g.beginPath(); g.ellipse(0, ly, 200, 52, 0, 0, 7); g.lineWidth = 2.6; g.strokeStyle = '#8E96A0'; g.stroke(); }
    if (label) { const ly = lid > 0 ? lerpA(-260, -18, lid) : 40; rrc(g, -190, ly - 34, 380, 68, 8); ink('#FFF6E6', 3.4); txt(g, label, 0, ly + 2, { px: 40, w: 900, align: 'center', maxW: 350 }); }
    g.restore();
    return { x, y, s, top: y - 90 * s, bottom: y + 110 * s, w: 536 * s };
  };

  // ------------------------------------------------------------ the author's chair (D's black director's chair)
  // The author is never drawn: their decisions land on this chair (the YES stamp, a note, the sign-off; a Go is a cursor's tap,
  // MK.cursorTap). Feet at (x, y); s 1 = 600 px tall. o.name lettered on the back ("OSITA MILES"); o.tick 0..1 a tick pops onto the
  // back (the sign-off); o.stamp {text: 'YES', k} lands on the back; o.note 0..1 a note slip drops onto the seat; o.dim 0..1 washes it toward the wall (solid; o.dimWash);
  // o.wood, o.back colours. Returns the anchors: seat (top of the seat), back (the back's middle), card (where a card lands on the
  // seat), top (the top of the back), x, y, s.
  // draw fn(q) off screen and lay it down washed toward a colour (a 0..1: 1 = as drawn): a solid, faded thing, never see-through.
  // (x, y, w, h) bounds the drawing in g's units. Without wash it is simply drawn at alpha a. (A's MKA.ghost, shared.)
  const GHOST = {};
  MK.ghost = function (g, x, y, w, h, a, fn, wash) {
    if (a >= 0.999) { fn(g); return; }
    const m = g.getTransform(), sc = Math.max(1, Math.hypot(m.a, m.b)), Wd = Math.ceil(w * sc), Hd = Math.ceil(h * sc), key = Wd + 'x' + Hd;
    let cv = GHOST[key]; if (!cv) { cv = GHOST[key] = document.createElement('canvas'); cv.width = Wd; cv.height = Hd; }
    const q = cv.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, Wd, Hd);
    q.scale(sc, sc); q.translate(-x, -y); fn(q);
    if (wash) { q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-atop'; q.globalAlpha = Math.max(0, Math.min(1, 1 - a)); q.fillStyle = wash; q.fillRect(0, 0, Wd, Hd); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; }
    g.save(); if (!wash) g.globalAlpha *= a; g.drawImage(cv, x, y, w, h); g.restore();
  };
  MK.chair = function (g, x, y, s, o) {
    o = o || {};
    if (o.dim > 0) {   // dimmed: solid, washed toward the wall (o.dimWash, default the room's wall), never see-through
      let A; const d = clamp01(o.dim);
      MK.ghost(g, x - 440 * s, y - 740 * s, 880 * s, 790 * s, 1 - 0.6 * d, q => { A = MK.chair(q, x, y, s, Object.assign({}, o, { dim: 0 })); }, o.dimWash || MK.ROOM.WALL);
      return A;
    }
    const WOOD = '#B9814E', SLATE = '#2E323A', W = 300, seatY = -300, wood = o.wood || WOOD, back = o.back || SLATE;
    const A = { x, y, s, seat: [x, y + seatY * s], back: [x, y + (seatY - 211) * s], card: [x, y + (seatY - 40) * s], top: [x, y + (seatY - 262) * s] };
    g.save();
    g.save(); g.translate(x, y); g.scale(s, s);
    for (const sx of [-1, 1]) { lineA(g, sx * W / 2, 0, -sx * W / 2 * 0.85, seatY, 16, INK); lineA(g, sx * W / 2, 0, -sx * W / 2 * 0.85, seatY, 9, wood); }
    // the back posts run up behind the back canvas (it hangs between them)
    lineA(g, -W / 2 - 6, seatY - 250, -W / 2 - 6, seatY + 40, 16, INK); lineA(g, W / 2 + 6, seatY - 250, W / 2 + 6, seatY + 40, 16, INK);
    lineA(g, -W / 2 - 6, seatY - 250, -W / 2 - 6, seatY + 40, 9, wood); lineA(g, W / 2 + 6, seatY - 250, W / 2 + 6, seatY + 40, 9, wood);
    rrc(g, -W / 2 - 20, seatY - 8, W + 40, 30, 8); fsA(g, wood, 4.6);   // arm rails
    rrc(g, -W / 2 + 6, seatY - 2, W - 12, 42, 6); fsA(g, back, 4.6);   // seat canvas
    rrc(g, -W / 2 - 18, seatY - 260, W + 36, 98, 10); fsA(g, back, 4.6);   // back canvas
    const ticked = o.tick > 0;   // with a tick the name moves left to make room for it at the back's right end
    if (o.name) txt(g, o.name, ticked ? -44 : 0, seatY - 208, { px: o.namePx || 46, w: 900, align: 'center', color: '#FFFFFF', maxW: ticked ? W - 96 : W - 4 });
    else lineA(g, -W / 2 + 10, seatY - 214, W / 2 - 10, seatY - 214, 3, 'rgba(255,255,255,0.12)');
    g.restore();
    if (o.stamp && (o.stamp.k == null || o.stamp.k > 0)) {   // a stamp lands on the back: big and faint to its size
      const k = clamp01(o.stamp.k == null ? 1 : o.stamp.k), ss = s * (1 + 0.6 * (1 - eo3(k))), col = o.stamp.color || '#D9443B';
      g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(A.back[0] + (o.name ? 0 : 0), A.back[1]); g.rotate(-0.12); g.scale(ss, ss);
      g.font = '900 70px ' + FONT; const sw = Math.max(240, g.measureText(o.stamp.text || 'YES').width + 70);   // the box fits its word
      rrc(g, -sw / 2, -50, sw, 100, 16); g.fillStyle = 'rgba(255,255,255,0.9)'; g.fill(); g.lineWidth = 9; g.strokeStyle = col; g.stroke();
      txt(g, o.stamp.text || 'YES', 0, 4, { px: 70, w: 900, align: 'center', color: col }); g.restore();
    }
    if (o.tick > 0) {   // the sign-off: a tick pops onto the back (at its right end when the name is there)
      const k = clamp01(o.tick), ps = pop(k), tx = A.back[0] + (o.name ? 128 * s : 0), ty = A.back[1] + 6 * s, r = (o.name ? 36 : 46) * s * ps;
      g.save(); g.globalAlpha *= Math.min(1, k * 3); MK.tickMark(g, tx, ty, r); g.restore();
    }
    if (o.note > 0) {   // a note slip drops onto the seat
      const k = clamp01(o.note), e = eo3(k); g.save(); g.globalAlpha *= Math.min(1, k * 4);
      g.translate(A.card[0], A.card[1] - (1 - e) * 220 * s); g.rotate(lerpA(-0.4, 0.05, e)); g.scale(0.8 * s, 0.8 * s);
      rrc(g, -110 + 12, -70 + 14, 220, 140, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rrc(g, -110, -70, 220, 140, 8); fsA(g, '#FFF1B8', 4.6);
      for (let i = 0; i < 3; i++) lineA(g, -80, -30 + i * 30, 80 - (i === 2 ? 60 : 0), -30 + i * 30, 6, 'rgba(28,28,28,0.55)');
      g.restore();
    }
    g.restore();
    return A;
  };
  // a tick mark (D's): ink under a green stroke, r its half-width
  MK.tickMark = function (g, x, y, r, o) { o = o || {}; for (const lw of [r * 0.36, r * 0.22]) { g.beginPath(); g.moveTo(x - r, y); g.lineTo(x - r * 0.3, y + r * 0.7); g.lineTo(x + r, y - r * 0.8); g.lineWidth = lw; g.strokeStyle = lw > r * 0.3 ? INK : (o.color || '#4E9A5B'); g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); } };
  // the author's "Go": a cursor glides in from the lower right (from t0 - o.lead, default 0.7 s), taps at t0 (a press and a ripple),
  // rests, and leaves after o.hold s (default 1.4). The tip of the arrow at (x, y); o.s its size; o.color the ripple. Never the hero's hand.
  MK.cursorTap = function (g, x, y, t, t0, o) {
    o = o || {}; const lead = o.lead || 0.7, hold = o.hold == null ? 1.4 : o.hold, tin = t0 - lead;
    if (t < tin - 0.2 || t > t0 + hold + 0.3) return { tapped: t >= t0, k: t >= t0 ? 1 : 0 };
    const u = eo3(clamp01((t - tin) / Math.max(0.1, lead - 0.1))), a = clamp01((t - tin + 0.2) / 0.2) * clamp01((t0 + hold + 0.3 - t) / 0.3);
    const px = x + (1 - u) * (o.dx == null ? 170 : o.dx), py = y + (1 - u) * (o.dy == null ? 130 : o.dy), sc = (o.s || 1) * (t >= t0 && t < t0 + 0.14 ? 0.86 : 1);
    const rk = clamp01((t - t0) / 0.5);
    if (t >= t0 && rk < 1) { g.save(); g.globalAlpha *= (1 - rk) * a; g.beginPath(); g.arc(x, y, (16 + 64 * rk) * (o.s || 1), 0, 7); g.lineWidth = 7; g.strokeStyle = o.color || TEAL; g.stroke(); g.restore(); }
    g.save(); g.globalAlpha *= a; g.translate(px, py); g.scale(sc, sc);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 66); g.lineTo(16, 52); g.lineTo(28, 78); g.lineTo(41, 72); g.lineTo(29, 46); g.lineTo(50, 46); g.closePath(); fsA(g, '#FFFFFF', 4.6);
    g.restore(); return { tapped: t >= t0, k: rk };
  };

  // ------------------------------------------------------------ the title lock-up (A's opening title)
  // capitals on two lines, WITH CLAUDE in yellow, the cines-engine chip under them; (x, y) the lock-up's centre (the middle of the
  // first line's baseline-to-second-line gap); s its scale (1 = the opening's 132 px). o.chip false leaves the chip out.
  MK.titleLockup = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); if (s !== 1) g.scale(s, s);
    MK.bigText(g, 'HOW WE MAKE FILMS', 0, -40, { px: 132, color: '#FFFFFF' });
    MK.bigText(g, 'WITH CLAUDE', 0, 116, { px: 132, color: '#FFE08A' });
    if (o.chip !== false) MK.chip(g, 'cines-engine', 0, 236, { px: 56, color: TEAL });
    g.restore();
  };
  // the lock-up's half-width at s 1 (its widest line with the ink outline), to place it: its right edge is x + halfW * s
  MK.titleLockup.halfW = function (g) { g.save(); g.font = '900 132px ' + FONT; const w = g.measureText('HOW WE MAKE FILMS').width; g.restore(); return w / 2 + 132 * 0.08; };

  // ------------------------------------------------------------ the agents and reviewers (each a small Claude Code window)
  // the six agents of Seven Days of No (its README), each a small Claude Code window with its job on a teal chip; who only keys the
  // window's rows (kept from the old badge faces so every caller still passes it)
  MK.agentFaces = [{ who: 'friend', role: 'characters' }, { who: 'coworker', role: 'sets' }, { who: 'boss', role: 'engine' },
    { who: 'stranger', role: 'sound' }, { who: 'fb_cousin1', role: 'packaging' }, { who: 'fb_auntie', role: 'thumbnails' }];
  MK.AGENT_CHIP = TEAL;
  // the fresh reviewers (three, one a round): keys no agent uses. Draw them with MK.reviewer (a window), never as kit figures
  MK.REVIEWERS = ['fb_cousin2', 'fb_uncle2', 'fb_auntie3'];
  // one badge: Claude's agents are Claude, so each is a small Claude Code window (never a face or a body): a dark window about 2.2r
  // wide and 1.8r high centred on (x, y), its title bar with the three dots, and inside it Claude's orange ● rows (their lengths
  // differ by who, so two agents are not identical); its role on a chip under it (upper case: it names the agent; o.upper false keeps
  // the case). g may be the frame's c. o.titleBar (title-bar colour), o.px, o.color, o.chipS; o.work 0..1 types the rows in (default 1).
  MK.agent = function (g, who, x, y, r, role, o) {
    o = o || {}; if (g && g.g) g = g.g;
    const W = 2.2 * r, H = 1.8 * r, x0 = x - W / 2, y0 = y - H / 2 - 0.02 * r, tb = 0.36 * r, rad = 0.16 * r;
    let h = 7; for (const ch of String(who || '')) h = (h * 31 + ch.charCodeAt(0)) % 9973;
    g.save();
    rr(g, x0 + 0.08 * r, y0 + 0.1 * r, W, H, rad); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x0, y0, W, H, rad); fillStroke(g, '#1F232B', Math.max(3, 0.05 * r));
    g.save(); rr(g, x0, y0, W, tb, rad); g.clip(); g.fillStyle = o.titleBar || '#343A45'; g.fillRect(x0, y0, W, tb); g.restore();
    g.beginPath(); g.moveTo(x0, y0 + tb); g.lineTo(x0 + W, y0 + tb); g.lineWidth = Math.max(2, 0.035 * r); g.strokeStyle = INK; g.stroke();
    ['#E5675C', '#EDB549', '#6CC072'].forEach((c, i) => { g.beginPath(); g.arc(x0 + 0.24 * r + i * 0.2 * r, y0 + tb / 2, 0.065 * r, 0, 7); g.fillStyle = c; g.fill(); });
    const work = o.work == null ? 1 : Math.max(0, Math.min(1, o.work));
    const rows = [[ORANGE, 0.55 + (h % 5) * 0.07, 0], ['#7E8896', 0.4 + (h % 7) * 0.05, 0.28 * r], [ORANGE, 0.35 + ((h >> 3) % 5) * 0.08, 0]];
    rows.forEach(([mark, len, ind], i) => {
      const u = Math.max(0, Math.min(1, work * 3 - i)); if (u <= 0) return;
      const ry = y0 + tb + 0.36 * r + i * 0.4 * r, rx = x0 + 0.24 * r + ind;
      if (mark === ORANGE) { g.beginPath(); g.arc(rx, ry, 0.075 * r, 0, 7); g.fillStyle = ORANGE; g.fill(); }
      else { g.beginPath(); g.moveTo(rx - 0.04 * r, ry - 0.12 * r); g.lineTo(rx - 0.04 * r, ry); g.lineTo(rx + 0.08 * r, ry); g.lineWidth = 0.04 * r; g.strokeStyle = mark; g.lineCap = 'round'; g.stroke(); }
      const bx = rx + 0.18 * r, bw = (x0 + W - 0.22 * r - bx) * len * u;
      rr(g, bx, ry - 0.06 * r, Math.max(0.12 * r, bw), 0.12 * r, 0.06 * r); g.fillStyle = mark === ORANGE ? '#E8ECF2' : '#B9C3D0'; g.fill();
    });
    g.restore();
    if (role) MK.chip(g, role, x, y + r + 40 * (o.chipS || 1), { px: o.px || 38, color: o.color || MK.AGENT_CHIP, upper: o.upper !== false });
  };
  // a reviewer's badge (s 1 = a window for radius 92; a violet title bar: a fresh Claude that has not seen the work) with o.score on a chip above it (green at or over o.bar, default 7.5; orange under)
  MK.reviewer = function (g, who, x, y, s, o) {
    o = o || {}; if (g && g.g) g = g.g; const r = 92 * s;
    MK.agent(g, who, x, y, r, o.role || null, Object.assign({ titleBar: '#5A4A78', px: 38 * s, chipS: s }, o));
    if (o.score != null) { const bar = o.bar == null ? 7.5 : o.bar; MK.chip(g, typeof o.score === 'number' ? o.score.toFixed(1) : String(o.score), x, y - r - 50 * s, { px: (o.scorePx || 60) * s, color: +o.score >= bar ? '#5BAA62' : '#E89A3A' }); }
  };

  // ------------------------------------------------------------ the studio, staged in one call
  // The layout (D's furniture in A's room): the desk with the laptop at left, the earshot headphones on the desk, the author's chair,
  // the hero standing at right; the shelf with the merged films' thumbnails up at the top left (clear of the chapter cards at the top
  // right). Each piece is an option: true for its place here, an object to move or change it, false or absent to leave it out.
  MK.STUDIO = {
    desk: { x: 80, y: 770, w: 1060, floor: 975 }, laptop: { cx: 560, sw: 600, sh: 375 }, phones: { x: 1010, y: 658, s: 0.44 },
    chair: { x: 1330, y: 1012, s: 1 }, hero: { x: 1730, y: 1012, s: 0.66 },
    shelf: { x: 100, y: 232, w: 450, tw: 136, th: 80 }, thumbs: ['a_th_ld', 'a_th_7d'], can: { s: 0.2 }, book: { s: 0.4, pages: 9 },
  };
  // the merged films' thumbnails (A's stills; also registered by C03/C04)
  MK.add({ a_th_ld: 'out/media/a/c03_thumb_long-distance.jpg', a_th_7d: 'out/media/a/c03_thumb_seven-days-of-no.jpg', a_th_fb: 'out/media/a/c03_thumb_firstborn.jpg',
    a_th_yc: 'out/media/a/c03_thumb_youve-changed.jpg', a_th_tp: 'out/media/a/c03_thumb_i-told-one-person.jpg' });
  // o: wall, floor, floorY (the room); shelf (o.shelf.thumbs, tw, th; a function draws more on it: fn(g, shelf)), shelfCan (the film
  // can on the shelf, chapters 10 on; o.canLabel), book (the handbook on the shelf: true or {pages, s}); desk; laptop ({sw, sh, screen
  // (g, r), bg}); phones ({x, y, s, label, cable, rot}); chair (MK.chair's options: name, tick, note, stamp, dim; and x, y, s);
  // onDesk(g, A), onChair(g, chairAnchors) draw on them; dim 0..1 darkens the whole frame (a veil in screen space).
  MK.studio = function (c, o) {
    o = o || {}; const g = c.g, L = MK.STUDIO, A = MK.room(c, o);
    const opt = (v, d) => v === true || typeof v === 'function' ? Object.assign({}, d) : v ? Object.assign({}, d, v) : null;
    const sh = opt(o.shelf, L.shelf);
    if (sh) {
      // left to right: the thumbnails, the book, the can (at the shelf's right end); the shelf grows to hold them all
      const thumbs = sh.thumbs || L.thumbs, b = o.book ? Object.assign({}, L.book, o.book === true ? {} : o.book) : null, cs = o.shelfCan ? (o.shelfCan.s || L.can.s) : 0;
      const tEnd = sh.x + 24 + thumbs.length * (sh.tw + 20) - 14, bEnd = b ? tEnd + 12 + (309 + 5 * b.pages) * b.s + 8 : tEnd;
      const w = Math.max(sh.w, (cs ? bEnd + 536 * cs + 18 : bEnd + 24) - sh.x);
      MK.shelf(g, sh.x, sh.y, w); let tx = sh.x + 24;
      for (const im of thumbs) { MK.thumb(g, im, tx, sh.y, sh.tw, sh.th); tx += sh.tw + 20; }
      A.shelf = { x: sh.x, y: sh.y, w };
      if (b) A.book = MK.book(g, tEnd + 12 + 150 * b.s, sh.y, b.s, { base: true, pages: b.pages });
      if (cs) A.can = MK.filmCan(g, sh.x + w - 18 - 268 * cs, sh.y, cs, { base: true, label: o.canLabel });
      if (typeof o.shelf === 'function') o.shelf(g, A.shelf);
    }
    const dk = opt(o.desk, L.desk);
    if (dk) { MK.desk(g, dk.x, dk.y, dk.w, dk.floor); A.desk = dk; }
    const lp = opt(o.laptop, L.laptop);
    if (lp) A.laptop = MK.laptop(g, lp.cx, lp.deskY || (dk ? dk.y : L.desk.y), lp.sw, { sh: lp.sh, bg: lp.bg || '#1F232B', content: lp.screen });
    const ph = opt(o.phones, L.phones);
    if (ph) A.phones = MK.headphones(g, ph.x, ph.y, ph.s, { anchor: 'top', label: ph.label === undefined ? 'earshot' : ph.label, labelAt: 'above', cable: ph.cable, rot: ph.rot });
    if (o.onDesk) o.onDesk(g, A);
    const ch = opt(o.chair, L.chair);
    if (ch) { A.chair = MK.chair(g, ch.x, ch.y, ch.s, ch); if (o.onChair) o.onChair(g, A.chair); }
    A.hero = Object.assign({}, L.hero);
    if (o.dim > 0) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = `rgba(24,22,40,${o.dim})`; g.fillRect(0, 0, 1920, 1080); g.restore(); }
    return A;
  };
  window.MK = MK;
})();
