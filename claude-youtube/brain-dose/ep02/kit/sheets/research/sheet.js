/* sheet.js: the frame every Research sheet page shares (kit/sheets/research/*.html). Not a kit file.
 * A page lists cells {label, note, t, draw(g)}: each is drawn on its own 1920 x 1080 canvas and set on the sheet at
 * 480 px wide (two clean halvings), so a cell is what the frame looks like on a phone. ?cell=N draws cell N alone at
 * 1920 x 1080 (shoot it at 1920 1080 to look at it full size). ?all=1 also loads the other four kit files.
 *   SHEET.run({title, sub, cols (5), cells: [...], after(G, layout)})   sets window.FRAME_READY when drawn
 *   SHEET.direct(G, x, y, w, h, label, note, fn(g))   a cell drawn straight on the sheet at 1:1 (props at their use size)
 */
(function () {
  'use strict';
  const Q = new URLSearchParams(location.search);
  const K = POPW.ep02, T = K.TOK, SW = 2560, SH = 1440, M = 40, GAP = 20;
  const txt = (g, s, x, y, px, o) => { o = o || {}; g.save(); g.font = `${o.w || 700} ${px}px Lato, sans-serif`; g.fillStyle = o.c || T.forest; g.textAlign = o.a || 'left'; g.textBaseline = 'alphabetic'; if ('letterSpacing' in g) g.letterSpacing = (o.sp || 0) + 'px'; g.fillText(s, x, y); g.restore(); };
  function half(src, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(src, 0, 0, w, h); return c; }
  function frameOf(cell) {
    const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d');
    g.fillStyle = cell.bg || T.cream; g.fillRect(0, 0, 1920, 1080);
    g.save(); cell.draw(g); g.restore();
    if (cell.guides) guides(g);
    return c;
  }
  // title safe 96 / 54 and the caption band x 480-1440, y 960-1026
  function guides(g) {
    g.save(); g.setLineDash([14, 10]); g.lineWidth = 3; g.strokeStyle = T.slate; g.strokeRect(96, 54, 1728, 972);
    g.strokeStyle = T.plum; g.strokeRect(480, 960, 960, 66); g.restore();
  }
  function header(G, spec) {
    G.fillStyle = T.paper; G.fillRect(0, 0, SW, SH);
    txt(G, spec.title, M, 62, 44, { w: 900 });
    txt(G, 'BRAIN DOSE EP02 / RESEARCH AND PROPS / kit/research.js', SW - M, 50, 22, { w: 900, a: 'right', sp: 2 });
    if (spec.sub) txt(G, spec.sub, M, 96, 21, { w: 400, c: T.soft });
    G.fillStyle = T.forest; G.fillRect(M, 110, SW - 2 * M, 3);
  }
  async function run(spec) {
    await BDR.fonts(); await document.fonts.ready;
    if (POPW.setPalette) POPW.setPalette('editorial');
    const cv = document.getElementById('c'), G = cv.getContext('2d');
    const one = Q.get('cell');
    if (one != null) {
      const cell = spec.cells[+one]; cv.width = 1920; cv.height = 1080; cv.style.width = '1920px';
      const f = frameOf(Object.assign({}, cell, { guides: Q.get('guides') === '1' || cell.guides })); G.drawImage(f, 0, 0);
      window.FRAME_READY = true; return;
    }
    cv.width = SW; cv.height = SH; header(G, spec);
    const cols = spec.cols || 5, cw = Math.floor((SW - 2 * M - (cols - 1) * GAP) / cols), ch = Math.round(cw * 9 / 16), y0 = spec.top || 132, rowH = ch + (spec.labelH || 50);
    const layout = [];
    spec.cells.forEach((cell, i) => {
      const col = i % cols, row = Math.floor(i / cols), x = M + col * (cw + GAP), y = y0 + row * rowH;
      const f = frameOf(cell); let im = f;
      if (cw <= 960) im = half(im, 960, 540); if (cw <= 480) im = half(im, 480, 270);
      G.imageSmoothingEnabled = true; G.imageSmoothingQuality = 'high'; G.drawImage(im, x, y, cw, ch);
      G.strokeStyle = T.ink; G.lineWidth = 1.5; G.strokeRect(x + 0.5, y + 0.5, cw - 1, ch - 1);
      txt(G, (i + 1) + '  ' + cell.label, x, y + ch + 21, 17, { w: 900 });
      if (cell.note) txt(G, cell.note, x, y + ch + 41, 14.5, { w: 400, c: T.soft });
      layout.push({ x, y, w: cw, h: ch });
    });
    if (spec.after) spec.after(G, { layout, cw, ch, y0, rowH, bottom: y0 + Math.ceil(spec.cells.length / cols) * rowH });
    window.FRAME_READY = true;
  }
  function direct(G, x, y, w, h, label, note, fn, bg) {
    G.save(); G.fillStyle = bg || T.cream; G.fillRect(x, y, w, h); G.beginPath(); G.rect(x, y, w, h); G.clip(); G.translate(x, y); fn(G); G.restore();
    G.strokeStyle = T.ink; G.lineWidth = 1.5; G.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
    if (label) txt(G, label, x, y + h + 21, 17, { w: 900 });
    if (note) txt(G, note, x, y + h + 41, 14.5, { w: 400, c: T.soft });
  }
  window.SHEET = { run, direct, txt, guides, header, Q, half, frameOf, W: SW, H: SH, M, GAP };
  window.addEventListener('error', e => { document.title = 'ERROR ' + e.message; });
})();
