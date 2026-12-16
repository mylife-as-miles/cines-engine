'use strict';
window.SHEET = function (S) {
  const { panel, person, page, text, g, K, TOK } = S;
  page('EP02 SETS 5/5: ROW 26, THREE ROOMS AT ONE CAMERA, floorY ACROSS THE FRAME', 'Nora by day (kit/nora.js) on marks.row26 (x 1380 in each room); the bars are plain stand-ins for Machine\'s ticketBars');
  const X = [40, 870, 1700], W = 820, rooms = ['classroom', 'familyKitchen', 'bedroom'];
  const row = (Y, cam, label) => rooms.forEach((name, i) => {
    panel(X[i], Y, W, { set: name, cam, opts: name === 'bedroom' ? { phone: 'stand' } : {}, title: name + label,
      cast: (gg, r) => {
        const k = r.scale, m = r.anchors.marks.row26, c = S.camOf(K[name].cams[cam]);
        // stand-in bars: fixed tops, feet on this room's floor
        gg.save(); gg.fillStyle = TOK.paper; gg.strokeStyle = TOK.ink; gg.lineWidth = 2 * k;
        for (const bx of [1040, 1200, 1560, 1720]) { const px = c.x + bx * k, top = c.y + 300 * k; gg.fillRect(px - 22 * k, top, 44 * k, r.floorY - top); gg.strokeRect(px - 22 * k, top, 44 * k, r.floorY - top); }
        gg.restore();
        person(m, { extra: { wear: 'day' } });
      },
      over: (gg, r) => {
        gg.save(); gg.strokeStyle = TOK.burnt; gg.lineWidth = 4; gg.setLineDash([18, 10]); gg.beginPath(); gg.moveTo(0, r.floorY); gg.lineTo(1920, r.floorY); gg.stroke(); gg.setLineDash([]);
        gg.font = '700 34px Lato, Arial'; gg.fillStyle = TOK.burnt; const s = 'floorY ' + K[name].floorY + ' (set px)  =  frame y ' + Math.round(r.floorY);
        const tw = gg.measureText(s).width; gg.fillStyle = 'rgba(27,24,32,0.8)'; gg.fillRect(20, r.floorY + 12, tw + 20, 44); gg.fillStyle = TOK.burnt; gg.fillText(s, 30, r.floorY + 46); gg.restore();
      } });
  });
  row(96, 'row26', ' at cams.row26');
  row(650, 'wide', ' at cams.wide');
  text('The three floors differ on purpose (script: "the feet adjust to each floor"): classroom 900, familyKitchen 950, bedroom 930 in set px.', 40, 1210, 22, TOK.ink, 700);
  text('To hold one floor line instead, draw a set with y: cam.y + (line - K.<set>.floorY) * cam.scale (the static K.<set>.floorY needs no draw).', 40, 1246, 20, TOK.soft, 400);
};
