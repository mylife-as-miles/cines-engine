/*!
 * short07/kit/world.js: POPW.short07, the sets and props of Brain Dose Short 07, "Can You Really Read Someone's Face?"
 * (9:16, 1080 x 1920). Owner: the Short 07 director.
 *
 * LOAD after pop-test/kit/pop_world.js and short07/kit/people.js (the screens draw the friend's photo through a callback
 * the page passes; the kit itself never draws a person). It ADDS ONE KEY to POPW, POPW.short07; nothing in POPW is
 * replaced, wrapped or patched, so every earlier call draws exactly as before.
 *
 * CONVENTIONS: page px at camera rest (1080 x 1920); opts.lw in the call's px (a page zoomed by k passes 2.75 / k).
 * Deterministic: no Math.random, no clock. Editorial colours; no #F8CC00, no lavender, no glow blue (refused at load).
 * No real apps, brands or logos: the phone is a plain slab, its screens are generic cards with placeholder bars. The
 * only words are the script's ("You got the job!", NO REPEATS, KULESHOV EFFECT, Mobbs et al. (2006)) and the two field
 * names it implies ("Finalists", "Referred by"), passed in by the page.
 *
 *   C                                      the colours
 *   wall(g, {x0, y0, x1, y1, lw, wain})    the café wall: dusty rose, a wainscot, the window with its plant, the pendant
 *                                          lamp and a print (the wide set; page px at k 1). -> {floor}
 *   cuBack(g)                              the close-up's background: the same wall, near: a soft lamp light, the window's
 *                                          edge (screen left), the print's corner (screen right). Full frame.
 *   table(g, y, {lw})                      the café table top from y down (warm wood, an ink front edge)
 *   cup(g, x, y, s, {lw, steam, t})        a cappuccino cup on its saucer, seen from a little above; origin = the saucer's
 *                                          centre. -> {rim [x, y], handle [x, y]}
 *   phone(g, x, y, s, {lw, rot, squash, screen(g, w, h)})  the phone lying on the table, origin = its centre; the screen
 *                                          is 300 x 620 at s 1, drawn in screen px (0,0 top left), clipped. -> {screen}
 *   screenOffer(g, w, h, {fold 0-1, under(g, w, h)})   the offer card: "You got the job!"; fold folds it back over its top
 *                                          edge (the finalists card is drawn under it by under()).
 *   screenFinalists(g, w, h, {photoA(g, r), photoB(g, r), ring 0-1})   "Finalists": two photo tiles side by side.
 *                                          -> {A, B} the tiles' rects (screen px)
 *   screenForm(g, w, h, {scroll, photo(g, r) | null, pop})   the application form; scroll moves the content up (px);
 *                                          the "Referred by" field's photo slot. -> {slot} its rect (screen px)
 *   FIN / FORM                             the screens' layout constants (screen px)
 *   film(g, r, {lw, holes, bg})            a film frame round rect r = {x, y, w, h}: forest stock with cream sprocket
 *                                          holes down both sides (the script art's frames). -> the stock's rect
 *   board(g, text, x, y, {size, t, lw, w}) a label board (cream, ink Lato Black caps, ochre underline), centre (x, y);
 *                                          t = s since it started (a 3-drawing drop-in). -> its box
 *   sourceCard(g, x, y, {t, lw, size})    "Mobbs et al. (2006)", exactly as the script gives it; (x, y) top left; Lato Black 48
 *   park(g, d) / dusk(g, d)               the two dog clips' backgrounds, full frame (d = drawing, for a small drift)
 */
(function (W) {
  'use strict';
  const POPW = W.POPW;
  if (!POPW) throw new Error('short07 world.js: load pop-test/kit/pop_world.js first');
  const TAU = Math.PI * 2;
  const C = {
    ink: '#1E1A22', paper: '#FAF6EC', cream: '#F3E6C8', forest: '#23432F', forestDeep: '#1B3424', ochre: '#D8A84E',
    ochreDeep: '#A97B2C', terracotta: '#C4553D', slate: '#5F7FA0', moss: '#8A8A45', teal: '#3E6B6A', rule: '#D9D1BF', soft: '#6B6470',
    wall: '#E6CFCD', wallDeep: '#D8BAB7', wallLine: '#C9A7A4', light: '#F2E2DA',
    wood: '#B9875A', woodTop: '#C8976A', woodEdge: '#8E6440', woodGrain: '#AD7C51',
    cup: '#F6EFE2', cupShade: '#E2D6C2', coffee: '#7A4E33', crema: '#C99B6C',
    slab: '#24202A', screen: '#FAF6EC', bar: '#D9D1BF', barDark: '#B8AE9C',
    sky: '#F3E6C8', sun: '#E9B95C', grass: '#8A8A45', grassDeep: '#727235', tree: '#3E6B4A',
    dusk: '#3B4657', duskDeep: '#2C3544', fence: '#252C38', lampGlow: '#58627A',
  };
  // banned colours (load-time check)
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const dist = (a, b) => Math.hypot(...hex(a).map((v, i) => v - hex(b)[i]));
  for (const [k, v] of Object.entries(C)) {
    if (dist(v, '#F8CC00') < 40 || dist(v, '#86CFEA') < 28 || ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => dist(v, b) < 28)) throw new Error('short07 world.js: banned colour ' + k + ' ' + v);
  }
  const LW = 2.75, SANS = '"Lato", "Inter", "Helvetica Neue", Arial, sans-serif';
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
  const track = (g, px) => { if ('letterSpacing' in g) g.letterSpacing = px + 'px'; };
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

  // ------------------------------------------------------------------ the café wall (the wide set)
  function wall(g, o) {
    o = o || {}; const lw = o.lw || LW;
    const x0 = o.x0 == null ? -600 : o.x0, x1 = o.x1 == null ? 1680 : o.x1, y0 = o.y0 == null ? -600 : o.y0, y1 = o.y1 == null ? 1300 : o.y1;
    g.save();
    g.fillStyle = C.wall; g.fillRect(x0, y0, x1 - x0, y1 - y0);
    // the wainscot
    const wn = o.wain == null ? 860 : o.wain;
    g.fillStyle = C.wallDeep; g.fillRect(x0, wn, x1 - x0, y1 - wn);
    g.strokeStyle = C.wallLine; g.lineWidth = lw * 2; g.beginPath(); g.moveTo(x0, wn); g.lineTo(x1, wn); g.stroke();
    g.lineWidth = lw; for (let x = -560; x < x1; x += 190) { g.beginPath(); g.moveTo(x, wn + 20); g.lineTo(x, y1); g.stroke(); }
    // the window, screen left: cream light, a mullion, a plant on the sill
    const wx = -60, wy = 110, ww = 300, wh = 640;
    g.fillStyle = C.light; g.fillRect(wx, wy, ww, wh);
    g.fillStyle = '#EADBCB'; g.beginPath(); g.moveTo(wx, wy + wh); g.lineTo(wx + ww, wy + wh * .55); g.lineTo(wx + ww, wy + wh); g.closePath(); g.fill();
    g.strokeStyle = C.ink; g.lineWidth = lw; g.strokeRect(wx, wy, ww, wh);
    g.fillStyle = C.cream; g.fillRect(wx - 14, wy + wh, ww + 40, 26); g.strokeRect(wx - 14, wy + wh, ww + 40, 26);
    g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); g.moveTo(wx, wy + wh * .45); g.lineTo(wx + ww, wy + wh * .45); g.lineWidth = lw * 2.4; g.strokeStyle = C.cream; g.stroke(); g.lineWidth = lw * .8; g.strokeStyle = C.ink; g.stroke();
    // the plant: a pot and a few leaves
    const px = wx + 210, py = wy + wh;
    g.fillStyle = C.terracotta; g.beginPath(); g.moveTo(px - 46, py - 80); g.lineTo(px + 46, py - 80); g.lineTo(px + 34, py); g.lineTo(px - 34, py); g.closePath(); g.fill(); g.lineWidth = lw; g.stroke();
    g.fillStyle = C.moss;
    for (const [a, l] of [[-2.2, 150], [-1.8, 190], [-1.4, 170], [-1.0, 140], [-2.6, 110]]) {
      const tx = px + Math.cos(a) * l, ty = py - 80 + Math.sin(a) * l;
      g.beginPath(); g.moveTo(px, py - 80); g.quadraticCurveTo((px + tx) / 2 + Math.sin(a) * 30, (py - 80 + ty) / 2 - Math.cos(a) * 30, tx, ty); g.quadraticCurveTo((px + tx) / 2 - Math.sin(a) * 30, (py - 80 + ty) / 2 + Math.cos(a) * 30, px, py - 80); g.fill(); g.stroke();
    }
    // a print on the wall, screen right
    g.fillStyle = C.cream; g.fillRect(830, 330, 230, 290); g.strokeRect(830, 330, 230, 290);
    g.fillStyle = C.paper; g.fillRect(852, 352, 186, 246);
    g.fillStyle = C.ochre; g.beginPath(); g.arc(945, 430, 46, 0, TAU); g.fill();
    g.fillStyle = C.teal; g.beginPath(); g.moveTo(852, 598); g.quadraticCurveTo(920, 470, 1038, 540); g.lineTo(1038, 598); g.closePath(); g.fill();
    // the pendant lamp
    g.strokeStyle = C.ink; g.lineWidth = lw; g.beginPath(); g.moveTo(760, y0); g.lineTo(760, 150); g.stroke();
    g.save(); g.globalAlpha = .35; g.fillStyle = '#F7E9C9'; g.beginPath(); g.moveTo(700, 236); g.lineTo(820, 236); g.lineTo(940, 620); g.lineTo(580, 620); g.closePath(); g.fill(); g.restore();
    g.fillStyle = C.forest; g.beginPath(); g.moveTo(760, 150); g.bezierCurveTo(690, 158, 676, 210, 672, 236); g.lineTo(848, 236); g.bezierCurveTo(844, 210, 830, 158, 760, 150); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#F7E9C9'; g.beginPath(); g.ellipse(760, 240, 34, 14, 0, 0, Math.PI); g.fill(); g.stroke();
    g.restore();
    return { floor: wn };
  }

  // the close-up's background: the same wall, near (window edge left, lamp light, the print's corner right)
  function cuBack(g) {
    g.save();
    g.fillStyle = C.wall; g.fillRect(0, 0, 1080, 1920);
    // the lamp's light, a soft flat pool behind her head
    g.fillStyle = '#EDD9D5'; g.beginPath(); g.ellipse(600, 620, 520, 560, 0, 0, TAU); g.fill();
    g.fillStyle = '#F1E0DC'; g.beginPath(); g.ellipse(620, 600, 330, 360, 0, 0, TAU); g.fill();
    // the window's edge, screen left
    g.fillStyle = C.light; g.fillRect(-20, 150, 160, 1100);
    g.strokeStyle = C.ink; g.lineWidth = 3.5; g.strokeRect(-20, 150, 160, 1100);
    g.fillStyle = C.cream; g.fillRect(-20, 640, 160, 30); g.strokeRect(-20, 640, 160, 30);
    g.fillStyle = C.moss; g.beginPath(); g.moveTo(-20, 1250); g.quadraticCurveTo(60, 1020, 150, 980); g.quadraticCurveTo(80, 1100, 40, 1250); g.closePath(); g.fill(); g.stroke();
    // the print's corner, screen right
    g.fillStyle = C.cream; g.fillRect(930, 260, 200, 330); g.strokeRect(930, 260, 200, 330);
    g.fillStyle = C.paper; g.fillRect(956, 286, 160, 278);
    g.fillStyle = C.ochre; g.beginPath(); g.arc(1040, 380, 52, 0, TAU); g.fill();
    g.fillStyle = C.teal; g.beginPath(); g.moveTo(956, 564); g.quadraticCurveTo(1010, 470, 1100, 510); g.lineTo(1100, 564); g.closePath(); g.fill();
    // the wainscot, low behind her shoulders
    g.fillStyle = C.wallDeep; g.fillRect(0, 1460, 1080, 460);
    g.strokeStyle = C.wallLine; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 1460); g.lineTo(1080, 1460); g.stroke();
    g.restore();
  }

  // ------------------------------------------------------------------ the table and the cups
  function table(g, y, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save();
    g.fillStyle = C.woodTop; g.fillRect(-2000, y, 5000, 4000);
    g.strokeStyle = C.woodGrain; g.lineWidth = lw * 1.3;
    for (const [x, yy, l] of [[60, 70, 300], [420, 150, 380], [760, 60, 260], [180, 330, 420], [640, 420, 300], [90, 560, 260], [520, 700, 380], [860, 620, 240]]) {
      g.beginPath(); g.moveTo(x, y + yy); g.bezierCurveTo(x + l * .3, y + yy - 10, x + l * .6, y + yy + 12, x + l, y + yy); g.stroke();
    }
    g.fillStyle = C.wood; g.fillRect(-2000, y - 14, 5000, 14);
    g.strokeStyle = C.ink; g.lineWidth = lw; g.beginPath(); g.moveTo(-2000, y - 14); g.lineTo(3000, y - 14); g.stroke();
    g.restore();
  }
  function cup(g, x, y, s, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round';
    const L = lw / s;
    // the saucer
    g.fillStyle = C.cupShade; g.beginPath(); g.ellipse(0, 6, 128, 40, 0, 0, TAU); g.fill(); g.strokeStyle = C.ink; g.lineWidth = L; g.stroke();
    g.fillStyle = C.cup; g.beginPath(); g.ellipse(0, 0, 118, 34, 0, 0, TAU); g.fill(); g.stroke();
    // the handle
    g.beginPath(); g.ellipse(84, -66, 30, 24, 0, -1.2, 1.9); g.lineWidth = 15; g.strokeStyle = C.ink; g.stroke(); g.lineWidth = 15 - 2 * L; g.strokeStyle = C.cup; g.stroke();
    // the body
    g.fillStyle = C.cup; g.beginPath(); g.moveTo(-82, -118); g.bezierCurveTo(-82, -40, -60, -4, 0, -2); g.bezierCurveTo(60, -4, 82, -40, 82, -118); g.closePath(); g.fill(); g.lineWidth = L; g.strokeStyle = C.ink; g.stroke();
    g.fillStyle = C.cupShade; g.beginPath(); g.moveTo(40, -110); g.bezierCurveTo(46, -50, 30, -12, 4, -6); g.bezierCurveTo(50, -10, 76, -40, 78, -110); g.closePath(); g.fill();
    // the rim and the coffee
    g.fillStyle = C.cup; g.beginPath(); g.ellipse(0, -118, 82, 24, 0, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = C.coffee; g.beginPath(); g.ellipse(0, -116, 70, 18, 0, 0, TAU); g.fill();
    g.fillStyle = C.crema; g.beginPath(); g.ellipse(-4, -116, 34, 9, 0, 0, TAU); g.fill();
    g.restore();
    return { rim: [x, y - 118 * s], handle: [x + 84 * s, y - 66 * s] };
  }

  // ------------------------------------------------------------------ the phone and its screens (generic, wordless but the script's words)
  const PW = 300, PH = 620;
  function phone(g, x, y, s, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s * (o.squash == null ? 1 : o.squash));
    const L = lw / s, bw = PW + 28, bh = PH + 40;
    // a soft shadow on the table
    g.fillStyle = 'rgba(60,35,20,.22)'; rr(g, -bw / 2 + 10, -bh / 2 + 14, bw, bh, 38); g.fill();
    g.fillStyle = C.slab; rr(g, -bw / 2, -bh / 2, bw, bh, 38); g.fill(); g.strokeStyle = C.ink; g.lineWidth = L; g.stroke();
    g.save(); rr(g, -PW / 2, -PH / 2, PW, PH, 24); g.clip(); g.translate(-PW / 2, -PH / 2);
    g.fillStyle = C.screen; g.fillRect(0, 0, PW, PH);
    if (o.screen) o.screen(g, PW, PH);
    g.restore();
    g.restore();
    return { screen: { x: x - PW * s / 2, y: y - PH * s * (o.squash == null ? 1 : o.squash) / 2, w: PW * s, h: PH * s * (o.squash == null ? 1 : o.squash) } };
  }
  // the status strip and a plain header (no app, no logo)
  function chrome(g, w) {
    g.fillStyle = C.ink; g.beginPath(); g.arc(w / 2, 14, 6, 0, TAU); g.fill();
    g.fillStyle = C.barDark; g.fillRect(18, 10, 34, 8); g.fillRect(w - 52, 10, 34, 8);
  }
  function bars(g, x, y, ws, h, gap, col) { g.fillStyle = col || C.bar; ws.forEach((bw, i) => { rr(g, x, y + i * (h + gap), bw, h, h / 2); g.fill(); }); }
  function font(g, px, weight) { g.font = `${weight || 900} ${px}px ${SANS}`; }

  // the finalists card: two photo tiles side by side
  const FIN = { card: { x: 16, y: 64, w: 268, h: 360 }, A: { x: 30, y: 128, w: 114, h: 142 }, B: { x: 156, y: 128, w: 114, h: 142 } };
  function screenFinalists(g, w, h, o) {
    o = o || {};
    chrome(g, w);
    const c = FIN.card;
    g.fillStyle = '#FFFFFF'; rr(g, c.x, c.y, c.w, c.h, 16); g.fill(); g.strokeStyle = C.rule; g.lineWidth = 2; g.stroke();
    font(g, 22, 800); g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; track(g, 1); g.fillText('Finalists', c.x + 14, c.y + 40); track(g, 0);
    g.fillStyle = C.ochre; g.fillRect(c.x + 14, c.y + 48, 46, 4);
    for (const k of ['A', 'B']) {
      const r = FIN[k];
      g.save(); rr(g, r.x, r.y, r.w, r.h, 10); g.clip();
      g.fillStyle = '#E3DCCB'; g.fillRect(r.x, r.y, r.w, r.h);
      const fn = k === 'A' ? o.photoA : o.photoB; if (fn) fn(g, r);
      g.restore();
      rr(g, r.x, r.y, r.w, r.h, 10); g.strokeStyle = C.ink; g.lineWidth = 2; g.stroke();
      bars(g, r.x + 6, r.y + r.h + 14, [r.w * .78, r.w * .52], 10, 9);
    }
    if (o.ring > 0) { const r = FIN.B; g.save(); g.globalAlpha = clamp(o.ring, 0, 1); rr(g, r.x - 7, r.y - 7, r.w + 14, r.h + 14, 14); g.strokeStyle = C.ochre; g.lineWidth = 5; g.stroke(); g.restore(); }
    bars(g, c.x + 14, c.y + 300, [c.w - 28, c.w * .6], 12, 12);
    return { A: FIN.A, B: FIN.B };
  }
  // the offer card ("You got the job!"); fold 0-1 folds it back over its top edge, showing the finalists card under it
  const OFFER = { x: 16, y: 64, w: 268, h: 300 };
  function screenOffer(g, w, h, o) {
    o = o || {};
    const f = clamp(o.fold || 0, 0, 1);
    if (f > 0 && o.under) o.under(g, w, h); else chrome(g, w);
    if (f >= 1) return;
    const c = OFFER;
    g.save();
    // fold: the card hinges on its top edge; it shortens, then shows its back as it passes edge-on
    const k = Math.cos(f * Math.PI), sy = Math.abs(k);
    g.translate(0, c.y); g.scale(1, Math.max(.02, sy)); if (k < 0) { g.scale(1, -1); } g.translate(0, -c.y);
    g.fillStyle = 'rgba(60,40,30,.12)'; rr(g, c.x + 4, c.y + 8, c.w, c.h, 16); g.fill();
    g.fillStyle = k >= 0 ? '#FFFFFF' : '#EFE7D8'; rr(g, c.x, c.y, c.w, c.h, 16); g.fill(); g.strokeStyle = C.rule; g.lineWidth = 2; g.stroke();
    if (k >= 0) {
      // an envelope glyph, the headline, placeholder lines
      const ex = c.x + 22, ey = c.y + 26;
      g.fillStyle = C.forest; rr(g, ex, ey, 54, 38, 6); g.fill();
      g.strokeStyle = C.paper; g.lineWidth = 3; g.beginPath(); g.moveTo(ex + 6, ey + 7); g.lineTo(ex + 27, ey + 22); g.lineTo(ex + 48, ey + 7); g.stroke();
      bars(g, ex + 70, ey + 4, [110, 70], 10, 9);
      font(g, 38, 900); g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
      g.fillText('You got', c.x + 22, c.y + 128); g.fillText('the job!', c.x + 22, c.y + 172);
      g.fillStyle = C.ochre; g.fillRect(c.x + 22, c.y + 186, 120, 6);
      bars(g, c.x + 22, c.y + 214, [c.w - 44, c.w - 70, c.w * .5], 11, 11);
    } else {
      bars(g, c.x + 22, c.y + 40, [c.w - 44, c.w - 90], 10, 10, '#E2D8C6');
    }
    g.restore();
  }
  // the application form, scrolled; the "Referred by" field's photo slot
  const FORM = { top: 64, rowH: 92, slotRow: 6 };
  function screenForm(g, w, h, o) {
    o = o || {};
    const sc = o.scroll || 0;
    g.save(); g.translate(0, -sc);
    // header block
    g.fillStyle = C.forest; rr(g, 16, FORM.top, w - 32, 70, 14); g.fill();
    bars(g, 34, FORM.top + 20, [150, 90], 11, 9, '#4E6E5A');
    // fields: a label bar over an input box
    for (let i = 0; i < 9; i++) {
      const y = FORM.top + 100 + i * FORM.rowH;
      if (i === FORM.slotRow) continue;
      bars(g, 22, y, [70 + (i * 37) % 60], 10, 0, C.barDark);
      g.strokeStyle = C.rule; g.lineWidth = 2; rr(g, 22, y + 20, w - 44, 50, 10); g.fillStyle = '#FFFFFF'; g.fill(); g.stroke();
      bars(g, 36, y + 40, [60 + (i * 53) % 110], 10, 0);
    }
    // the referral field: its name, a tall box, the photo slot and a name bar
    const y = FORM.top + 100 + FORM.slotRow * FORM.rowH;
    font(g, 19, 800); g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText('Referred by', 22, y + 12);
    const box = { x: 22, y: y + 22, w: w - 44, h: 149 };
    g.fillStyle = '#FFFFFF'; rr(g, box.x, box.y, box.w, box.h, 12); g.fill(); g.strokeStyle = C.ochre; g.lineWidth = 3; g.stroke();
    const slot = { x: box.x + 12, y: box.y + 12, w: 100, h: 125 };
    g.save(); rr(g, slot.x, slot.y, slot.w, slot.h, 10); g.clip(); g.fillStyle = '#E3DCCB'; g.fillRect(slot.x, slot.y, slot.w, slot.h);
    if (o.photo) { const p = o.pop || 1; g.translate(slot.x + slot.w / 2, slot.y + slot.h / 2); g.scale(p, p); g.translate(-(slot.x + slot.w / 2), -(slot.y + slot.h / 2)); o.photo(g, slot); }
    g.restore();
    rr(g, slot.x, slot.y, slot.w, slot.h, 10); g.strokeStyle = C.ink; g.lineWidth = 2; g.stroke();
    bars(g, slot.x + slot.w + 16, slot.y + 30, [120, 80], 12, 12, o.photo ? C.barDark : C.bar);
    g.restore();
    return { slot: { x: slot.x, y: slot.y - sc, w: slot.w, h: slot.h } };
  }

  // ------------------------------------------------------------------ film, boards, the source card
  function film(g, r, o) {
    o = o || {}; const lw = o.lw || LW, m = o.margin || Math.max(22, r.w * .07), mv = o.mv == null ? m * .5 : o.mv;
    const s = { x: r.x - m, y: r.y - mv, w: r.w + 2 * m, h: r.h + 2 * mv };
    g.save();
    g.fillStyle = o.stock || C.forest; rr(g, s.x, s.y, s.w, s.h, Math.min(10, m * .3)); g.fill();
    if (o.holes !== false) {
      const hw = m * .46, hh = m * .34, n = Math.max(2, Math.round(s.h / (m * .9)));
      g.fillStyle = o.hole || C.paper;
      for (let i = 0; i < n; i++) { const yy = s.y + (i + .5) * s.h / n - hh / 2; for (const xx of [s.x + (m - hw) / 2, s.x + s.w - m + (m - hw) / 2]) { rr(g, xx, yy, hw, hh, hh * .3); g.fill(); } }
    }
    if (o.bg) { g.fillStyle = o.bg; g.fillRect(r.x, r.y, r.w, r.h); }
    g.restore();
    return s;
  }
  function board(g, text, x, y, o) {
    o = o || {}; const lw = o.lw || LW, size = o.size || 72;
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6);
    if (d < 0) return null;
    const sc = d === 0 ? 1.14 : d === 1 ? .96 : 1, dy = d === 0 ? -12 : 0;
    g.save(); g.translate(x, y + dy); g.scale(sc, sc);
    font(g, size, 900); track(g, size * .06);
    const tw = g.measureText(text).width, w = o.w || tw + size * 1.1, h = size * 1.6;
    g.fillStyle = 'rgba(40,25,20,.15)'; g.fillRect(-w / 2 + 8, -h / 2 + 10, w, h);
    g.fillStyle = C.cream; g.fillRect(-w / 2, -h / 2, w, h); g.strokeStyle = C.ink; g.lineWidth = lw; g.strokeRect(-w / 2, -h / 2, w, h);
    g.fillStyle = C.ochre; g.fillRect(-tw / 2, h / 2 - size * .3, tw * Math.min(1, (d + 1) / 3), size * .1);
    g.fillStyle = C.forest; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, size * .03, -size * .06);
    track(g, 0); g.restore();
    return { x: x - w * sc / 2, y: y + dy - h * sc / 2, w: w * sc, h: h * sc };
  }
  function sourceCard(g, x, y, o) {
    o = o || {}; const lw = o.lw || LW;
    const wipe = o.t == null ? 1 : clamp((Math.floor(o.t * 12 + 1e-6) + 1) / 3, 0, 1);
    if (wipe <= 0) return { x, y, w: 0, h: 0 };
    // sized to read on a phone like Shorts 05/06's longer cards (their area, not their 34 px: this one has 19 characters)
    const a = 'Mobbs et al. (2006)', size = o.size || 48;
    g.save();
    font(g, size, 900); const wa = g.measureText(a).width;
    const w = wa + 60, h = Math.round(size * 1.8);
    g.beginPath(); g.rect(x - 4, y - 4, (w + 8) * wipe, h + 8); g.clip();
    g.fillStyle = C.paper; g.fillRect(x, y, w, h); g.strokeStyle = C.ink; g.lineWidth = lw * .6; g.strokeRect(x, y, w, h);
    g.fillStyle = C.ochre; g.fillRect(x, y, 10, h);
    if (wipe >= 1) { g.fillStyle = C.ink; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(a, x + 32, y + h / 2 + 2); }
    g.restore();
    return { x, y, w, h };
  }

  // ------------------------------------------------------------------ the dog clips' backgrounds
  function park(g, d) {
    g.save();
    g.fillStyle = C.sky; g.fillRect(0, 0, 1080, 1920);
    g.fillStyle = C.sun; g.beginPath(); g.arc(860, 330, 120, 0, TAU); g.fill();
    g.fillStyle = '#F7ECD6'; for (const [x, y, w] of [[160 + (d % 4) * 3, 260, 220], [560 - (d % 4) * 2, 470, 180]]) { g.beginPath(); g.ellipse(x, y, w / 2, 34, 0, 0, TAU); g.ellipse(x + w * .2, y - 24, w * .28, 30, 0, 0, TAU); g.fill(); }
    g.fillStyle = C.tree; g.beginPath(); g.arc(120, 900, 230, 0, TAU); g.arc(-40, 760, 200, 0, TAU); g.fill();
    g.fillStyle = C.grass; g.fillRect(0, 1120, 1080, 800);
    g.fillStyle = C.grassDeep; g.beginPath(); g.moveTo(0, 1120); g.quadraticCurveTo(540, 1060, 1080, 1130); g.lineTo(1080, 1150); g.quadraticCurveTo(540, 1090, 0, 1150); g.closePath(); g.fill();
    // a ball in the grass
    g.fillStyle = '#D8A84E'; g.beginPath(); g.arc(880, 1300, 46, 0, TAU); g.fill(); g.strokeStyle = C.ink; g.lineWidth = 3; g.stroke();
    g.beginPath(); g.arc(840, 1300, 46, -.9, .9); g.stroke();
    g.restore();
  }
  function dusk(g, d) {
    g.save();
    g.fillStyle = C.dusk; g.fillRect(0, 0, 1080, 1920);
    g.fillStyle = C.lampGlow; g.beginPath(); g.ellipse(880, 260, 260, 260, 0, 0, TAU); g.fill();
    g.fillStyle = '#C9C2B0'; g.beginPath(); g.arc(880, 260, 34, 0, TAU); g.fill();
    // a fence of plain slats
    g.fillStyle = C.fence;
    for (let i = 0; i < 9; i++) { const x = -20 + i * 130; g.beginPath(); g.moveTo(x, 1500); g.lineTo(x, 640); g.lineTo(x + 50, 600); g.lineTo(x + 100, 640); g.lineTo(x + 100, 1500); g.closePath(); g.fill(); }
    g.fillRect(-20, 760, 1120, 34); g.fillRect(-20, 1180, 1120, 34);
    g.fillStyle = C.duskDeep; g.fillRect(0, 1400, 1080, 520);
    g.restore();
  }

  POPW.short07 = { C, wall, cuBack, table, cup, phone, PW, PH, screenOffer, screenFinalists, screenForm, FIN, OFFER, FORM, film, board, sourceCard, park, dusk, rr, version: '2026-12-18' };
})(typeof window !== 'undefined' ? window : globalThis);
