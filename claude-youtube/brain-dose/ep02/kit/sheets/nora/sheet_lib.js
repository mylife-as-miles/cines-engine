// kit/sheets/nora/sheet_lib.js: helpers for Nora's sheets (review pages only; nothing here is used by the film).
// A sheet is one 2560 x 1440 canvas of labelled cells. A cell shows a window of "page px" (the film's own px), so a
// figure in a 1:1 cell is the size it has in the film, and a cell 480 px wide showing a 1920 px window is the film at
// 480 px wide.
'use strict';
window.SH = (function () {
  const CV = document.getElementById('c');
  let G = CV.getContext('2d');
  const TOK = POPW.ep02.TOK, GREY = TOK.soft;
  function sheet(w, h) { CV.width = w || 2560; CV.height = h || 1440; G = CV.getContext('2d'); G.fillStyle = TOK.paper; G.fillRect(0, 0, CV.width, CV.height); return G; }
  function txt(s, x, y, size, o) { o = o || {}; G.save(); G.font = `${o.w || 700} ${size}px Lato, sans-serif`; G.fillStyle = o.c || TOK.forest; G.textAlign = o.a || 'left'; G.fillText(s, x, y); G.restore(); }
  function head(n, total, title, sub) {
    BDR.wordmark(G, 60, 84, 46);
    txt('EPISODE 02 / NORA ' + n + ' OF ' + total, CV.width - 60, 84, 28, { w: 900, a: 'right' });
    txt(title, 420, 84, 40, { w: 900 });
    if (sub) txt(sub, 60, 128, 20, { w: 400, c: GREY });
  }
  function sec(s, y, sub) { txt(s, 60, y, 26, { w: 900 }); if (sub) txt(sub, CV.width - 60, y, 18, { w: 400, c: GREY, a: 'right' }); G.save(); G.fillStyle = TOK.forest; G.fillRect(60, y + 10, CV.width - 120, 3); G.restore(); }
  function dot(p, c, r) { if (!p) return; G.save(); G.fillStyle = c; G.strokeStyle = TOK.ink; G.lineWidth = 1.2; G.beginPath(); G.arc(p[0], p[1], r || 4, 0, 7); G.fill(); G.stroke(); G.restore(); }
  // cell(x, y, w, h, {bg, win: [cx, cy, width], label, sub, marks(info) -> [[pt, colour]]}, fn(g)): fn draws in page px
  function cell(x, y, w, h, o, fn) {
    G.save(); G.beginPath(); G.rect(x, y, w, h); G.clip();
    G.fillStyle = o.bg || TOK.paper; G.fillRect(x, y, w, h);
    const k = w / o.win[2]; G.translate(x + w / 2 - o.win[0] * k, y + h / 2 - o.win[1] * k); G.scale(k, k);
    let r; try { r = fn(G, k); } catch (e) { G.setTransform(1, 0, 0, 1, 0, 0); G.fillStyle = '#c00'; G.font = '18px sans-serif'; G.fillText(String(e.message).slice(0, 70), x + 8, y + 30); console.error(e.stack || e); }
    if (o.marks && r) { const M = G.getTransform(); G.setTransform(1, 0, 0, 1, 0, 0); for (const [p, c] of o.marks(r)) if (p) { const q = M.transformPoint(new DOMPoint(p[0], p[1])); dot([q.x, q.y], c); } }
    G.restore();
    G.save(); G.strokeStyle = o.frame || TOK.rule; G.lineWidth = 1.5; G.strokeRect(x, y, w, h); G.restore();
    if (o.label) txt(o.label, x + 2, y + h + 22, 18, { w: 800 });
    if (o.sub) txt(o.sub, x + 2, y + h + 43, 15, { w: 400, c: GREY });
    return r;
  }
  // a row of equal cells; items = [[label, sub, fn], ...]
  function row(y, items, o) {
    const n = items.length, gap = o.gap == null ? 14 : o.gap, x0 = o.x == null ? 60 : o.x, w = o.w || Math.floor((CV.width - 120 - gap * (n - 1)) / n), h = o.h;
    items.forEach((it, i) => cell(x0 + i * (w + gap), y, w, h, { bg: it[3] || o.bg, win: typeof o.win === 'function' ? o.win(i, it) : o.win, label: it[0], sub: it[1], marks: o.marks }, it[2]));
    return y + h + (o.pad == null ? 62 : o.pad);
  }
  // a floor line and a figure on it (the commonest cell body)
  function floor(g, y, col, x0, x1) { g.save(); g.strokeStyle = col || TOK.rule; g.lineWidth = 2; g.beginPath(); g.moveTo(x0 == null ? -4000 : x0, y); g.lineTo(x1 == null ? 4000 : x1, y); g.stroke(); g.restore(); }
  function boot(fn) {
    POPW.setPalette('editorial');
    const go = () => { try { fn(); } catch (e) { console.error(e.stack || e); } window.FRAME_READY = true; };
    BDR.fonts().then(go, go);
  }
  return { sheet, txt, head, sec, cell, row, floor, dot, boot, TOK, get g() { return G; } };
})();
