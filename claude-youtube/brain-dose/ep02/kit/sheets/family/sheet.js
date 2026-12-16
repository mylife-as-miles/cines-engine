/* kit/sheets/family/sheet.js: what the family sheets share (the page, labelled cells). Each sheet is one 2560 x 1440 canvas. */
(function () {
  'use strict';
  POPW.setPalette('editorial');
  const TOK = POPW.ep02.TOK, CV = document.getElementById('c'), G = CV.getContext('2d');
  const S = { G, CV, TOK, W: CV.width, H: CV.height, C: POPP.ep02, K: POPW.ep02 };
  S.txt = (s, x, y, size, o) => { o = o || {}; G.save(); G.font = `${o.w || 700} ${size}px Lato, sans-serif`; G.fillStyle = o.c || TOK.forest; G.textAlign = o.a || 'left'; G.fillText(s, x, y); G.restore(); };
  S.head = (n, of, title, sub) => {
    G.fillStyle = TOK.paper; G.fillRect(0, 0, CV.width, CV.height);
    if (window.BDR && BDR.wordmark) BDR.wordmark(G, 60, 86, 46);
    S.txt('EPISODE 02 / FAMILY ' + n + ' OF ' + of, CV.width - 60, 86, 28, { w: 900, a: 'right' });
    S.txt(title, 60, 152, 46, { w: 900 });
    if (sub) S.txt(sub, 60, 190, 20, { w: 400, c: TOK.soft });
  };
  // a cell: bg field, the drawing clipped inside (draw(g, w, h) in the cell's own coordinates), a frame, a label under
  S.cell = (x, y, w, h, bg, label, draw, sub) => {
    G.save(); G.beginPath(); G.rect(x, y, w, h); G.clip(); G.fillStyle = bg; G.fillRect(x, y, w, h); G.translate(x, y);
    try { draw(G, w, h); } catch (e) { G.setTransform(1, 0, 0, 1, 0, 0); G.fillStyle = '#000'; G.font = '700 18px Lato'; G.fillText(String(e.message || e).slice(0, 90), x + 8, y + 24); console.error(e); }
    G.restore();
    G.save(); G.strokeStyle = TOK.ink; G.lineWidth = 1.5; G.strokeRect(x + .75, y + .75, w - 1.5, h - 1.5); G.restore();
    if (label) S.txt(label, x + 2, y + h + 24, 18, { w: 700, c: TOK.ink });
    if (sub) S.txt(sub, x + 2, y + h + 46, 15, { w: 400, c: TOK.soft });
  };
  S.sec = (s, y, sub) => { S.txt(s, 60, y, 26, { w: 900 }); if (sub) S.txt(sub, CV.width - 60, y, 18, { w: 400, c: TOK.soft, a: 'right' }); G.save(); G.fillStyle = TOK.forest; G.fillRect(60, y + 10, CV.width - 120, 3); G.restore(); };
  S.done = () => { window.FRAME_READY = true; };
  window.SHEET = S;
})();
