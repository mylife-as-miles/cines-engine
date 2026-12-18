/*!
 * short07/kit/world.js: POPW.short07, the sets and props of Brain Dose Short 07, "Can You Really Read Someone's Face?"
 * (9:16, 1080 x 1920). Owner: the Short 07 director.
 *
 * LOAD after pop-test/kit/pop_world.js (and short07/kit/people.js). It ADDS ONE KEY to POPW, POPW.short07; nothing in
 * POPW is replaced, wrapped or patched, so every earlier call draws exactly as before.
 *
 * THE HOUSE LOOK (Shorts 01-06, Episodes 01-02): sets are cream line art on a deep field (the café: forest; the night
 * clip: navy; the day clip: ochre), filled with the field so they occlude; light is a flat shape; props are flat fills
 * with thin ink. People and dogs are the POPP rig (short07/kit/people.js). Research cards are cream with forest Lato
 * Black type and an ochre underline.
 *
 * CONVENTIONS: page px at camera rest (1080 x 1920); opts.lw in the call's px (a page zoomed by k passes lw / k).
 * Deterministic: no Math.random, no clock. Editorial colours; no #F8CC00, no lavender, no glow blue (refused at load).
 * No real apps, brands or logos: the phone is a plain slab, its screens are generic cards with placeholder bars. The
 * only words are the script's ("You got the job!", NO REPEATS, KULESHOV EFFECT, Mobbs et al. (2006)) and the two field
 * names it implies ("Finalists", "Referred by").
 *
 *   C                                      the colours
 *   CAFE                                   the café's marks (page px at k 1): back (the table's far edge, where her
 *                                          forearms rest), front (the rig's table anchor), seat {x, y, floor, facing},
 *                                          scale (hers), window, lamp, her cup, your cup
 *   cafe(g, {lw})                          the room behind her: forest wall, the window (three panes by two), the
 *                                          pendant lamp and its flat light, her chair's back. Draw before her figure.
 *   tableTop(g, {lw})                      the table top from CAFE.back down (forest deep, a cream far edge, a lamp
 *                                          pool). Draw after her figure and before her forearms (POPP layer 'table').
 *   cup(g, x, y, s, {lw})                  a cup on its saucer, a touch from above; origin = the saucer's centre
 *                                          -> {rim [x, y]}
 *   phone(g, x, y, s, {lw, rot, squash, screen(g, w, h)})  the phone lying on the table, origin = its centre; the screen
 *                                          is 300 x 620 at s 1, drawn in screen px (0,0 top left), clipped. -> {screen}
 *   screenOffer / screenFinalists / screenForm   the phone's generic screens (cream, paper cards, forest type, ochre)
 *   FIN / OFFER / FORM                     the screens' layout constants (screen px)
 *   film(g, r, {lw, holes, bg})            a film frame round rect r: forest stock with cream sprocket holes
 *   board(g, text, x, y, {size, t, lw, w}) a label board (cream, ink outline, forest Lato Black caps, ochre underline)
 *   sourceCard(g, x, y, {t, lw, size})     "Mobbs et al. (2006)", exactly as the script gives it; (x, y) top left
 *   park(g, {lw, d}) / night(g, {lw, d})   the two dog clips' sets, full frame: day (ochre field, cream line art: a
 *                                          tree, a bench, the grass line, a ball) and night (navy, a picket fence, a
 *                                          street lamp and its pool of light). -> {ground (the dog's feet line), ball}
 */
(function (W) {
  'use strict';
  const POPW = W.POPW;
  if (!POPW) throw new Error('short07 world.js: load pop-test/kit/pop_world.js first');
  const TAU = Math.PI * 2;
  const C = {
    ink: '#1B1820', paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC', forest: '#23432F', forestDeep: '#1B3424', forestLit: '#2B5039',
    ochre: '#D8A84E', ochreDeep: '#A97B2C', terracotta: '#C4553D', slate: '#5F7FA0', moss: '#8A8A45', teal: '#3E6B6A', plum: '#7B5E8C',
    rose: '#D9957F', umber: '#7A5A44', rule: '#D9D1BF', soft: '#6B6470', bar: '#D9D1BF', barDark: '#B8AE9C',
    night: '#26334A', nightLit: '#36486A', nightDeep: '#1B2536', ochreLit: '#E2B964', ochreDark: '#C49440',
    coffee: '#5E3B26', crema: '#B98A5E', slab: '#1B1820',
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
  // a pen whose straight lines bow a little (seeded, so it never swims): the sets' drawn line, as Episode 02's
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function pen(g, seed) {
    const r = rng(seed);
    const to = (x1, y1, x2, y2) => { const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, b = (r() - .5) * 2 * Math.min(L * .006, 2.4); g.quadraticCurveTo((x1 + x2) / 2 - dy / L * b, (y1 + y2) / 2 + dx / L * b, x2, y2); };
    const P = {
      line(x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); to(x1, y1, x2, y2); g.stroke(); },
      poly(pts, close, fill) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) to(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
        if (close) { const l = pts[pts.length - 1]; to(l[0], l[1], pts[0][0], pts[0][1]); g.closePath(); } if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); },
      rect(x, y, w, h, fill) { P.poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], true, fill); },
    };
    return P;
  }
  const flatLight = (g, pts, col, a) => { g.save(); g.globalAlpha = a; g.fillStyle = col; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fill(); g.restore(); };

  // ------------------------------------------------------------------ the café (the wide set; page px at k 1)
  const CAFE = {
    back: 1150, front: 1300, seat: { x: 470, y: 1260, floor: 1700, facing: 1 }, scale: 3,
    window: { x: 120, y: 250, w: 840, h: 800, mx: [400, 680], ty: 760 },
    lamp: { x: 840, y: 330 },
    cup: { x: 676, y: 1236, s: .5 }, mine: { x: 150, y: 1830, s: 1.15 },
  };
  function cafe(g, o) {
    o = o || {}; const lw = o.lw || LW, Wd = CAFE.window, L = CAFE.lamp, P = pen(g, 707);
    g.save();
    g.fillStyle = C.forest; g.fillRect(-2000, -2000, 5080, 5920);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    // a picture rail high on the wall
    P.line(-2000, 214, 3080, 214); P.line(-2000, 226, 3080, 226);
    // the window: the outer frame (two lines), panes lit a touch, the mullions, the transom, the sill
    g.fillStyle = C.forestLit; g.fillRect(Wd.x, Wd.y, Wd.w, Wd.h);
    // across the street, faint: roof lines and windows (line art at 35%)
    g.save(); g.globalAlpha = .35; g.beginPath(); g.rect(Wd.x, Wd.y, Wd.w, Wd.h); g.clip();
    P.poly([[Wd.x, 700], [Wd.x + 120, 640], [Wd.x + 260, 640], [Wd.x + 330, 600], [Wd.x + 470, 600], [Wd.x + 520, 660], [Wd.x + 700, 660], [Wd.x + 760, 620], [Wd.x + Wd.w, 620]], false);
    for (const [x, y] of [[180, 720], [300, 700], [520, 680], [600, 680], [800, 690], [880, 690]]) P.rect(x, y, 46, 70);
    g.restore();
    P.rect(Wd.x, Wd.y, Wd.w, Wd.h); P.rect(Wd.x - 18, Wd.y - 18, Wd.w + 36, Wd.h + 36);
    for (const mx of Wd.mx) { P.line(mx - 6, Wd.y, mx - 6, Wd.y + Wd.h); P.line(mx + 6, Wd.y, mx + 6, Wd.y + Wd.h); }
    P.line(Wd.x, Wd.ty - 6, Wd.x + Wd.w, Wd.ty - 6); P.line(Wd.x, Wd.ty + 6, Wd.x + Wd.w, Wd.ty + 6);
    // glare: two short diagonal strokes in three panes
    g.save(); g.globalAlpha = .45;
    for (const [x, y] of [[170, 330], [470, 320], [740, 600]]) { P.line(x, y + 60, x + 60, y); P.line(x + 26, y + 80, x + 86, y + 20); }
    g.restore();
    g.fillStyle = C.forest; P.rect(Wd.x - 40, Wd.y + Wd.h + 18, Wd.w + 80, 26, C.forest);
    // the lamp's light: a flat cone to the table (drawn first: the shade sits on it)
    flatLight(g, [[L.x - 70, L.y + 90], [L.x + 70, L.y + 90], [L.x + 330, CAFE.back], [L.x - 330, CAFE.back]], C.paper, .07);
    // the pendant lamp: the cord, a dome shade (cream line, field fill), the bulb
    P.line(L.x, -2000, L.x, L.y);
    g.fillStyle = C.forest; g.beginPath(); g.moveTo(L.x - 12, L.y); g.lineTo(L.x + 12, L.y); g.bezierCurveTo(L.x + 40, L.y + 8, L.x + 70, L.y + 40, L.x + 80, L.y + 90);
    g.lineTo(L.x - 80, L.y + 90); g.bezierCurveTo(L.x - 70, L.y + 40, L.x - 40, L.y + 8, L.x - 12, L.y); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = C.paper; g.beginPath(); g.ellipse(L.x, L.y + 92, 30, 14, 0, 0, Math.PI); g.fill(); g.stroke();
    // her chair's back: two posts and a bent top rail (her body hides the middle)
    const S = CAFE.seat, cx = S.x + 70;
    g.fillStyle = C.forest;
    g.beginPath(); g.moveTo(cx - 190, CAFE.back); g.lineTo(cx - 182, 905); g.quadraticCurveTo(cx, 860, cx + 182, 905); g.lineTo(cx + 190, CAFE.back); g.stroke();
    g.beginPath(); g.moveTo(cx - 168, CAFE.back); g.lineTo(cx - 162, 930); g.quadraticCurveTo(cx, 890, cx + 162, 930); g.lineTo(cx + 168, CAFE.back); g.stroke();
    g.restore();
  }
  function tableTop(g, o) {
    o = o || {}; const lw = o.lw || LW, L = CAFE.lamp, P = pen(g, 708);
    g.save();
    g.fillStyle = C.forestDeep; g.fillRect(-2000, CAFE.back, 5080, 4000);
    // the lamp's pool on the table, flat
    flatLight(g, [[L.x - 330, CAFE.back], [L.x + 330, CAFE.back], [L.x + 470, CAFE.back + 420], [L.x - 470, CAFE.back + 420]], C.paper, .05);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineCap = 'round';
    P.line(-2000, CAFE.back, 3080, CAFE.back);
    g.save(); g.globalAlpha = .18; for (const [x, y, l] of [[60, 1330, 260], [620, 1420, 300], [300, 1600, 340], [780, 1720, 220], [-40, 1880, 300]]) P.line(x, y, x + l, y); g.restore();
    g.restore();
  }
  // a cup on its saucer (flat fills, thin ink), a touch from above; origin = the saucer's centre
  function cup(g, x, y, s, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
    g.strokeStyle = C.ink; g.lineWidth = lw / s;
    g.fillStyle = C.cream; g.beginPath(); g.ellipse(0, 4, 128, 38, 0, 0, TAU); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(0, 2, 84, 22, 0, 0, TAU); g.save(); g.globalAlpha = .5; g.stroke(); g.restore();
    // the handle
    g.beginPath(); g.ellipse(86, -64, 30, 24, 0, -1.3, 1.9); g.lineWidth = 16; g.stroke(); g.lineWidth = 16 - 2 * lw / s; g.strokeStyle = C.paper; g.stroke();
    g.strokeStyle = C.ink; g.lineWidth = lw / s;
    // the body, a terracotta band, the rim, the coffee
    g.fillStyle = C.paper; g.beginPath(); g.moveTo(-84, -116); g.bezierCurveTo(-84, -40, -62, -4, 0, -2); g.bezierCurveTo(62, -4, 84, -40, 84, -116); g.closePath(); g.fill(); g.stroke();
    g.save(); g.clip(); g.fillStyle = C.terracotta; g.fillRect(-90, -84, 180, 16); g.restore();
    g.fillStyle = C.paper; g.beginPath(); g.ellipse(0, -116, 84, 24, 0, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = C.coffee; g.beginPath(); g.ellipse(0, -114, 70, 17, 0, 0, TAU); g.fill();
    g.fillStyle = C.crema; g.beginPath(); g.ellipse(-6, -114, 30, 7, 0, 0, TAU); g.fill();
    g.restore();
    return { rim: [x, y - 116 * s] };
  }

  // ------------------------------------------------------------------ the phone and its screens (generic, wordless but the script's words)
  const PW = 300, PH = 620;
  function phone(g, x, y, s, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s * (o.squash == null ? 1 : o.squash));
    const L = lw / s, bw = PW + 28, bh = PH + 40;
    // a soft shadow on the table
    g.fillStyle = 'rgba(10,20,14,.35)'; rr(g, -bw / 2 + 10, -bh / 2 + 14, bw, bh, 38); g.fill();
    g.fillStyle = C.slab; rr(g, -bw / 2, -bh / 2, bw, bh, 38); g.fill(); g.strokeStyle = C.ink; g.lineWidth = L; g.stroke();
    g.save(); rr(g, -PW / 2, -PH / 2, PW, PH, 24); g.clip(); g.translate(-PW / 2, -PH / 2);
    g.fillStyle = C.cream; g.fillRect(0, 0, PW, PH);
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

  // the finalists card: two photo tiles side by side, each 9:16 (her photo is the close-up's own frame, uncropped)
  const FIN = { card: { x: 16, y: 64, w: 268, h: 400 }, A: { x: 34, y: 128, w: 108, h: 192 }, B: { x: 158, y: 128, w: 108, h: 192 } };
  function screenFinalists(g, w, h, o) {
    o = o || {};
    chrome(g, w);
    const c = FIN.card;
    g.fillStyle = C.paper; rr(g, c.x, c.y, c.w, c.h, 16); g.fill(); g.strokeStyle = C.rule; g.lineWidth = 2; g.stroke();
    font(g, 22, 800); g.fillStyle = C.forest; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; track(g, 1); g.fillText('Finalists', c.x + 14, c.y + 40); track(g, 0);
    g.fillStyle = C.ochre; g.fillRect(c.x + 14, c.y + 48, 46, 4);
    for (const k of ['A', 'B']) {
      const r = FIN[k];
      g.save(); rr(g, r.x, r.y, r.w, r.h, 10); g.clip();
      g.fillStyle = C.rule; g.fillRect(r.x, r.y, r.w, r.h);
      const fn = k === 'A' ? o.photoA : o.photoB; if (fn) fn(g, r);
      g.restore();
      rr(g, r.x, r.y, r.w, r.h, 10); g.strokeStyle = C.ink; g.lineWidth = 2; g.stroke();
      bars(g, r.x + 6, r.y + r.h + 14, [r.w * .78, r.w * .52], 10, 9);
    }
    if (o.ring > 0) { const r = FIN.B; g.save(); g.globalAlpha = clamp(o.ring, 0, 1); rr(g, r.x - 7, r.y - 7, r.w + 14, r.h + 14, 14); g.strokeStyle = C.ochre; g.lineWidth = 5; g.stroke(); g.restore(); }
    bars(g, c.x + 14, c.y + 336, [c.w - 28, c.w * .6], 12, 12);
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
    g.fillStyle = k >= 0 ? C.paper : '#EFE7D8'; rr(g, c.x, c.y, c.w, c.h, 16); g.fill(); g.strokeStyle = C.rule; g.lineWidth = 2; g.stroke();
    if (k >= 0) {
      // an envelope glyph, the headline, placeholder lines
      const ex = c.x + 22, ey = c.y + 26;
      g.fillStyle = C.forest; rr(g, ex, ey, 54, 38, 6); g.fill();
      g.strokeStyle = C.paper; g.lineWidth = 3; g.beginPath(); g.moveTo(ex + 6, ey + 7); g.lineTo(ex + 27, ey + 22); g.lineTo(ex + 48, ey + 7); g.stroke();
      bars(g, ex + 70, ey + 4, [110, 70], 10, 9);
      font(g, 38, 900); g.fillStyle = C.forest; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
      g.fillText('You got', c.x + 22, c.y + 128); g.fillText('the job!', c.x + 22, c.y + 172);
      g.fillStyle = C.ochre; g.fillRect(c.x + 22, c.y + 186, 120, 6);
      bars(g, c.x + 22, c.y + 214, [c.w - 44, c.w - 70, c.w * .5], 11, 11);
    } else {
      bars(g, c.x + 22, c.y + 40, [c.w - 44, c.w - 90], 10, 10, '#E2D8C6');
    }
    g.restore();
  }
  // the application form, scrolled; the "Referred by" field's photo slot
  // the referral photo slot is 9:16 (81 x 144), the close-up's own shape; the box takes rows 6-7, the rows below move down 24
  const FORM = { top: 64, rowH: 92, slotRow: 6, slot: { dx: 12, dy: 34, w: 81, h: 144 } };
  function screenForm(g, w, h, o) {
    o = o || {};
    const sc = o.scroll || 0;
    g.save(); g.translate(0, -sc);
    // header block
    g.fillStyle = C.forest; rr(g, 16, FORM.top, w - 32, 70, 14); g.fill();
    bars(g, 34, FORM.top + 20, [150, 90], 11, 9, '#4E6E5A');
    // fields: a label bar over an input box
    for (let i = 0; i < 9; i++) {
      const y = FORM.top + 100 + i * FORM.rowH + (i > FORM.slotRow + 1 ? 24 : 0);
      if (i === FORM.slotRow || i === FORM.slotRow + 1) continue;
      bars(g, 22, y, [70 + (i * 37) % 60], 10, 0, C.barDark);
      g.strokeStyle = C.rule; g.lineWidth = 2; rr(g, 22, y + 20, w - 44, 50, 10); g.fillStyle = C.paper; g.fill(); g.stroke();
      bars(g, 36, y + 40, [60 + (i * 53) % 110], 10, 0);
    }
    // the referral field: its name, a tall box, the photo slot and a name bar
    const y = FORM.top + 100 + FORM.slotRow * FORM.rowH;
    font(g, 19, 800); g.fillStyle = C.forest; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText('Referred by', 22, y + 12);
    const box = { x: 22, y: y + 22, w: w - 44, h: FORM.slot.h + 24 };
    g.fillStyle = C.paper; rr(g, box.x, box.y, box.w, box.h, 12); g.fill(); g.strokeStyle = C.ochre; g.lineWidth = 3; g.stroke();
    const slot = { x: box.x + FORM.slot.dx, y: y + FORM.slot.dy, w: FORM.slot.w, h: FORM.slot.h };
    g.save(); rr(g, slot.x, slot.y, slot.w, slot.h, 10); g.clip(); g.fillStyle = C.rule; g.fillRect(slot.x, slot.y, slot.w, slot.h);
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

  // ------------------------------------------------------------------ the dog clips' sets (full frame)
  // the day: an ochre field, cream line art (a tree, a bench, the grass line, tufts), a ball. The dog stands on GROUND.
  const GROUND = 1360;
  function park(g, o) {
    o = o || {}; const lw = o.lw || LW, d = o.d || 0, P = pen(g, 709);
    g.save();
    g.fillStyle = C.ochre; g.fillRect(0, 0, 1080, 1920);
    g.fillStyle = C.ochreDark; g.fillRect(0, GROUND - 40, 1080, 1920);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    // the sun, a flat disc of lighter ochre with a line
    g.fillStyle = C.ochreLit; g.beginPath(); g.arc(230, 360, 100, 0, TAU); g.fill(); g.stroke();
    // a cloud (line), drifting a little on 2s
    const cx = 760 + (d % 24) * 1.5;
    g.beginPath(); g.moveTo(cx - 120, 520); g.lineTo(cx + 130, 520); g.arc(cx + 80, 486, 42, .5, -2.2, true); g.arc(cx, 470, 60, -.3, -2.9, true); g.arc(cx - 80, 492, 34, -.9, -3.3, true); g.stroke();
    if (POPW.cloudTree) { POPW.cloudTree(g, 120, GROUND - 40, 190, { ink: C.line, fill: C.ochre, lw, seed: 7 }); POPW.cloudTree(g, 1010, GROUND - 40, 150, { ink: C.line, fill: C.ochre, lw, seed: 3 }); }
    // the grass line and tufts
    P.line(-20, GROUND - 40, 1100, GROUND - 40);
    for (const [x, y] of [[300, 1420], [760, 1480], [140, 1600], [900, 1650], [520, 1720]]) { g.beginPath(); g.moveTo(x - 14, y); g.lineTo(x - 6, y - 22); g.moveTo(x, y); g.lineTo(x + 2, y - 28); g.moveTo(x + 14, y); g.lineTo(x + 10, y - 20); g.stroke(); }
    // a bench, far, line art
    P.line(420, GROUND - 120, 660, GROUND - 120); P.line(420, GROUND - 150, 660, GROUND - 150); P.line(440, GROUND - 120, 440, GROUND - 40); P.line(640, GROUND - 120, 640, GROUND - 40);
    g.restore();
    return { ground: GROUND };
  }
  // the ball (cream, a terracotta seam), page px; d = drawing: it hangs in the air above the dog's nose
  function ball(g, x, y, r, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.fillStyle = C.cream; g.strokeStyle = C.ink; g.lineWidth = lw; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.stroke();
    g.strokeStyle = C.terracotta; g.lineWidth = lw * 1.6; g.beginPath(); g.arc(x - r * .9, y, r * .8, -.9, .9); g.stroke(); g.beginPath(); g.arc(x + r * .9, y, r * .8, Math.PI - .9, Math.PI + .9); g.stroke();
    g.restore();
  }
  // the night: navy, a picket fence (cream line, filled navy), a street lamp, a flat pool of light on the pavement
  function night(g, o) {
    o = o || {}; const lw = o.lw || LW, P = pen(g, 710), lx = 860;
    g.save();
    g.fillStyle = C.night; g.fillRect(0, 0, 1080, 1920);
    g.fillStyle = C.nightDeep; g.fillRect(0, GROUND - 40, 1080, 1920);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    // the lamp's cone and its pool (flat)
    flatLight(g, [[lx - 40, 470], [lx + 40, 470], [lx + 380, GROUND - 40], [lx - 640, GROUND - 40]], C.paper, .07);
    g.save(); g.fillStyle = C.nightLit; g.beginPath(); g.ellipse(lx - 220, GROUND + 60, 560, 120, 0, 0, TAU); g.fill(); g.restore();
    // the fence: pickets, two rails
    g.fillStyle = C.night;
    for (let i = 0; i < 10; i++) { const x = -40 + i * 118; P.poly([[x, GROUND - 40], [x, 820], [x + 36, 780], [x + 72, 820], [x + 72, GROUND - 40]], true, C.night); }
    P.line(-20, 900, 1100, 900); P.line(-20, 1110, 1100, 1110);
    // the street lamp: post, arm, head (field-filled), the bulb
    g.fillStyle = C.night; P.rect(lx - 12, 470, 24, GROUND - 40 - 470, C.night);
    g.beginPath(); g.moveTo(lx - 70, 470); g.lineTo(lx + 70, 470); g.lineTo(lx + 44, 400); g.lineTo(lx - 44, 400); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = C.paper; g.beginPath(); g.ellipse(lx, 474, 40, 12, 0, 0, Math.PI); g.fill(); g.stroke();
    // a crescent moon, line
    g.beginPath(); g.arc(200, 380, 60, -2.2, 1.9); g.arc(226, 368, 50, 1.75, -2.05, true); g.closePath(); g.stroke();
    P.line(-20, GROUND - 40, 1100, GROUND - 40);
    g.restore();
    return { ground: GROUND };
  }

  POPW.short07 = { C, CAFE, GROUND, cafe, tableTop, cup, phone, PW, PH, screenOffer, screenFinalists, screenForm, FIN, OFFER, FORM, film, board, sourceCard, park, ball, night, rr, pen, version: '2026-12-18c' };
})(typeof window !== 'undefined' ? window : globalThis);
