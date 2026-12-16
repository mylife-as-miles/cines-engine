// Sheet helpers for kit/sheets/machine/*.html (Machine and phone). Each cell is drawn 1:1 on its own canvas (so
// the kit's level of detail is the film's) and then placed on the sheet at the size the label states.
'use strict';
const K = POPW.ep02, T = K.TOK, LW = K.LW;
POPW.setPalette('editorial');
const SH = {
  cv: null, G: null,
  start(w, h, title, sub) {
    const cv = document.getElementById('c'); cv.width = w; cv.height = h; const G = cv.getContext('2d');
    SH.cv = cv; SH.G = G;
    G.fillStyle = T.paper; G.fillRect(0, 0, w, h);
    SH.txt('BRAIN DOSE', 40, 52, 30, { w: 900, sp: 1.5 }); G.fillStyle = T.ochre; G.fillRect(40, 62, 150, 5);
    SH.txt(title, 40, 104, 34, { w: 900 }); if (sub) SH.txt(sub, 40, 136, 20, { w: 400, c: T.soft });
    SH.txt('EP 02 / MACHINE AND PHONE', w - 40, 52, 20, { w: 900, a: 'right', sp: 2 });
  },
  txt(s, x, y, size, o) { o = o || {}; const g = o.g || SH.G; g.save(); g.font = `${o.w || 700} ${size}px Lato, sans-serif`; g.fillStyle = o.c || T.forest; g.textAlign = o.a || 'left'; if ('letterSpacing' in g) g.letterSpacing = (o.sp || 0) + 'px'; g.fillText(s, x, y); g.restore(); },
  head(s, x, y) { SH.txt(s, x, y, 22, { w: 900, c: T.plum, sp: 1 }); },
  // a cell: fn(g, w, h) draws on a w x h canvas at 1:1; shown at scale k at (x, y); label under it
  cell(x, y, w, h, k, bg, label, fn) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
    let res; try { res = fn(g, w, h); } catch (e) { g.fillStyle = '#000'; g.font = '20px monospace'; g.fillText(String(e.message).slice(0, 80), 10, 30); console.error(label, e); }
    SH.G.imageSmoothingQuality = 'high'; SH.G.drawImage(c, x, y, w * k, h * k);
    SH.G.strokeStyle = T.rule; SH.G.lineWidth = 1; SH.G.strokeRect(x + 0.5, y + 0.5, w * k - 1, h * k - 1);
    if (label) SH.txt(label, x + 4, y + h * k + 20, 17, { w: 700, c: T.ink });
    return res;
  },
  dot(g, p, c, r) { if (!p) return; g.save(); g.fillStyle = c || T.rec; g.strokeStyle = T.paper; g.lineWidth = 1.5; g.beginPath(); g.arc(p.x, p.y, r || 6, 0, 7); g.fill(); g.stroke(); g.restore(); },
  surface(g, y, w, c) { g.save(); g.strokeStyle = c || T.line; g.lineWidth = LW; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); g.restore(); },
  async ready() { await BDR.fonts(); await document.fonts.ready; },
};
