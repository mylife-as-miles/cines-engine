/* =====================================================================================
   Short 05 sets and props: "Would You Still Love It If AI Made It?"       short05/kit/world.js
   =====================================================================================
   Owner: the Short 05 director. A plain script. Load it AFTER pop-test/kit/pop_world.js. It ADDS ONE KEY, POPW.short05;
   nothing in POPW is replaced, wrapped or patched (every Ep01 call draws exactly as before).
   Frame: 1080 x 1920 page px, camera at rest; lines 2.75 px (opts.lw: a page pushed in by k passes 2.75 / k).
   Deterministic: seeded (mulberry32 on constants); t in seconds, motion on 2s. Editorial palette: forest #23432F, ochre
   #D8A84E, paper #FAF6EC. Refuses banned colours at load: #F8CC00 (shoe yellow), the lavenders, glow blue #86CFEA.
   Fonts: Lato (labels, the card) and Marcellus (plaques): POPW.loadEp01Fonts() or BDR.fonts().

   ---- API ------------------------------------------------------------------------------------------------
   K = POPW.short05
   K.G                         the gallery marks (page px): painting box, plaque stand, rope posts A/B, guard, Sam, floor
   K.gallery(g, {lw, spot})    the bay: forest wall, cornice, marble panel, ceiling spot, floor; -> {floor}
   K.painting(g, x, y, w, h, {lw, frame (true), glow})  THE painting: a fishing boat at dusk, one crooked ochre line
                               carrying its reflection across the water. (x, y) = the outer frame's top left.
                               -> {canvas {x, y, w, h}, line [[x, y] ...] (page px, the ochre line's centre), at(u) -> [x, y]}
   K.lineAt(box, u)            a point on the line, u 0 (under the boat) .. 1 (the near end), for a painting drawn in box
   K.thumb(g, i, x, y, w, h, {lw})   grid image i (0-29); i === K.HERO is THE painting. Centre (x, y). The other 29 are
                               plain made-up pictures (sea, hills, still life, trees, roofs, a figure, abstracts): no text
   K.frameBack(g, x, y, w, h, {lw, tag: 'AI'})   the back of a frame: kraft board, stretcher, a paper sticker (Lato)
   K.plaque(g, x, y, w, h, {text, lw, size, sy})  a brass-edged cream plaque, Marcellus caps, centre (x, y); sy = flip squash
   K.plaqueStand(g, {x, y, lw, text, flip})       the tiny plaque on its stand; flip {u 0-1, from, to}: the plaque turns
                               over on its horizontal axis (u .5 = edge-on); -> {plaque {x, y, w, h}, base}
   K.post(g, x, y, s, {lw})    a rope stanchion (brass), base centre (x, y); -> {hook [x, y]}
   K.rope(g, a, b, {sag, lw})  the velvet rope from hook a to b (or to a free end b, hanging)
   K.magnifier(g, x, y, r, {rot, lw, lens(g, cx, cy, r)})  brass ring, wooden handle (rot: the handle's angle, rad);
                               lens draws what it magnifies, clipped to the glass; -> {grip [x, y]}
   K.scrap(g, x, y, s, {u, crumple, lw, rot})  scrap paper with a practice curve drawn u of the way; crumple 0-1
   K.sourceCard(g, x, y, {t, lw})  "Lucas Bellaiche et al. (2023) / Study 1" (the script's card, exact); x, y top left
   K.board(g, text, x, y, {t, size, lw})  a term board (RATE THIS 1–10, ANTI-AI BIAS): cream, ink Lato Black caps,
                               ochre underline; centre (x, y); t = s since it started (3-drawing drop-in)
   K.word(g, text, x, y, {u, size, chevron})  a paper tab that unfolds (u 0-1) with Lato Black caps (BEAUTY ...)
   K.TOK                       the colours
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPW = W.POPW;
  if (!POPW) throw new Error('short05 world.js: load pop-test/kit/pop_world.js first');
  const TOK = {
    forest: '#23432F', forestDeep: '#1B3424', forestLine: '#F6EEDC', ochre: '#D8A84E', ochreDeep: '#A97B2C', ochreLite: '#EAC77E',
    paper: '#FAF6EC', cream: '#F3E6C8', ink: '#1B1820', terracotta: '#C4553D', burnt: '#D9783F', slate: '#5F7FA0',
    moss: '#8A8A45', rose: '#D9957F', kraft: '#B8946A', kraftDeep: '#9A7752', brass: '#D8A84E', brassDeep: '#9C7430',
    dusk1: '#2E3A52', dusk2: '#6E4048', dusk3: '#C4553D', dusk4: '#D9783F', sea1: '#2A3946', sea2: '#1E2A35', ripple: '#4B5F70',
    teal: '#3F6E6A', plumInk: '#4A3A44',
  };
  // banned colours (load-time check)
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const dist = (a, b) => Math.hypot(...hex(a).map((v, i) => v - hex(b)[i]));
  for (const [k, v] of Object.entries(TOK)) {
    if (dist(v, '#F8CC00') < 40 || dist(v, '#86CFEA') < 28 || ['#B7A6E3', '#E4DCF6', '#8F7CC2'].some(b => dist(v, b) < 28)) throw new Error('short05 world.js: banned colour ' + k + ' ' + v);
  }
  const LW = 2.75;
  const SANS = '"Lato", "Inter", "Helvetica Neue", Arial, sans-serif', SERIF = '"Marcellus", Georgia, serif';
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const track = (g, px) => { if ('letterSpacing' in g) g.letterSpacing = px + 'px'; };
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  // Catmull-Rom through points -> a dense polyline
  function spline(P, n) {
    const out = [];
    for (let i = 0; i < P.length - 1; i++) {
      const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map(j => .5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
      }
    }
    out.push(P[P.length - 1].slice());
    return out;
  }
  function along(pts, u) {
    const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const s = clamp(u, 0, 1) * L[L.length - 1];
    for (let i = 1; i < pts.length; i++) if (L[i] >= s) { const k = (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]); return [lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)]; }
    return pts[pts.length - 1].slice();
  }

  // ------------------------------------------------------------------ marks (page px at rest)
  const G = {
    floor: 1400,                                   // wall base
    painting: { x: 200, y: 520, w: 600, h: 450 },  // the outer frame
    plaque: { x: 196, y: 1152, w: 196, h: 72, base: 1412 },
    postA: { x: 86, y: 1428 }, postB: { x: 610, y: 1428 }, postB2: { x: 318, y: 1428 },   // B2: where the guard plants B
    guard: { x: 330, y: 1470, scale: 1.1 },
    sam: { x: 812, y: 1500, scale: 1.15 },
    rate: { x: 500, y: 424 },
  };

  // ------------------------------------------------------------------ the gallery bay
  function gallery(g, o) {
    o = o || {}; const lw = o.lw || LW, ink = TOK.forestLine;
    g.save();
    g.fillStyle = TOK.forest; g.fillRect(-1200, -1200, 3480, 4320);
    g.strokeStyle = ink; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    // cornice
    for (const y of [214, 232, 262]) { g.beginPath(); g.moveTo(-1200, y); g.lineTo(2280, y); g.stroke(); }
    g.save(); g.globalAlpha = .55; for (let x = -1180; x < 2280; x += 36) { g.beginPath(); g.moveTo(x, 232); g.lineTo(x, 262); g.stroke(); } g.restore();
    // marble panels (the middle one behind the painting) and their veins
    const panels = [[-560, 330, 560, 1010], [130, 330, 740, 1010], [890, 330, 560, 1010]];
    const R = rng(505);
    for (const [x, y, w, h] of panels) {
      g.strokeRect(x, y, w, h); g.strokeRect(x + 18, y + 18, w - 36, h - 36);
      g.save(); g.globalAlpha = .28; g.lineWidth = lw * .8;
      for (let v = 0; v < 4; v++) {
        let px = x + 40 + R() * (w - 80), py = y + 40 + R() * 200; g.beginPath(); g.moveTo(px, py);
        for (let s = 0; s < 6; s++) { px += (R() - .5) * 90; py += 60 + R() * 90; if (py > y + h - 30) break; g.lineTo(clamp(px, x + 24, x + w - 24), py); }
        g.stroke();
      }
      g.restore();
    }
    // ceiling spot over the painting
    if (o.spot !== false) {
      const P = G.painting, cx = P.x + P.w / 2;
      g.save(); g.globalAlpha = .07; g.fillStyle = TOK.paper; g.beginPath(); g.moveTo(cx - 34, 262); g.lineTo(cx + 34, 262); g.lineTo(P.x + P.w + 70, P.y + P.h + 120); g.lineTo(P.x - 70, P.y + P.h + 120); g.closePath(); g.fill(); g.restore();
      g.beginPath(); g.moveTo(cx - 26, 262); g.lineTo(cx - 18, 286); g.lineTo(cx + 18, 286); g.lineTo(cx + 26, 262); g.stroke();
    }
    // skirting and floor
    g.fillStyle = TOK.forestDeep; g.fillRect(-1200, G.floor, 3480, 2400);
    g.beginPath(); g.moveTo(-1200, G.floor - 26); g.lineTo(2280, G.floor - 26); g.moveTo(-1200, G.floor); g.lineTo(2280, G.floor); g.stroke();
    g.save(); g.globalAlpha = .5; const vp = [540, 900];
    for (let i = -8; i <= 8; i++) { const xb = 540 + i * 300; g.beginPath(); g.moveTo(lerp(vp[0], xb, (G.floor - vp[1]) / (1920 - vp[1])), G.floor); g.lineTo(xb, 1920); g.stroke(); }
    for (const y of [1470, 1580, 1760]) { g.beginPath(); g.moveTo(-1200, y); g.lineTo(2280, y); g.stroke(); }
    g.restore();
    g.restore();
    return { floor: G.floor };
  }

  // ------------------------------------------------------------------ THE painting (design box 600 x 450)
  const LINE_D = [[226, 262], [252, 284], [246, 306], [292, 326], [281, 350], [338, 372], [326, 398], [392, 418], [384, 436], [446, 452]];
  const LINE_PTS = spline(LINE_D, 8);
  function paintScene(g, lw) {
    // sky
    const sky = g.createLinearGradient(0, 0, 0, 250);
    sky.addColorStop(0, TOK.dusk1); sky.addColorStop(.45, TOK.dusk2); sky.addColorStop(.78, TOK.dusk3); sky.addColorStop(1, TOK.dusk4);
    g.fillStyle = sky; g.fillRect(0, 0, 600, 252);
    // brushy cloud bands
    g.save(); g.globalAlpha = .35; g.fillStyle = TOK.rose;
    for (const [x, y, w, h] of [[40, 120, 230, 10], [300, 92, 210, 8], [120, 168, 300, 9], [380, 150, 180, 7]]) { rr(g, x, y, w, h, h / 2); g.fill(); }
    g.restore();
    // sun on the horizon
    g.fillStyle = TOK.ochreLite; g.beginPath(); g.arc(452, 252, 30, Math.PI, 0); g.fill();
    // far shore
    g.fillStyle = TOK.forestDeep; g.beginPath(); g.moveTo(0, 252); g.lineTo(0, 222); g.quadraticCurveTo(60, 206, 120, 226); g.quadraticCurveTo(170, 214, 214, 238); g.lineTo(232, 252); g.closePath(); g.fill();
    // water
    const sea = g.createLinearGradient(0, 252, 0, 450); sea.addColorStop(0, TOK.sea1); sea.addColorStop(1, TOK.sea2);
    g.fillStyle = sea; g.fillRect(0, 252, 600, 198);
    // the sun's own glints (pale, broken: the crooked line is the boat's)
    g.save(); g.globalAlpha = .55; g.strokeStyle = TOK.ochreLite; g.lineCap = 'round'; g.lineWidth = 4;
    for (const [x, y, w] of [[436, 262, 34], [444, 274, 22], [430, 288, 30], [448, 302, 16]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke(); }
    g.restore();
    g.save(); g.globalAlpha = .7; g.strokeStyle = TOK.ripple; g.lineCap = 'round'; g.lineWidth = 3;
    const R = rng(77);
    for (let i = 0; i < 26; i++) { const y = 262 + R() * 180, x = R() * 560, w = 18 + R() * 50; if (Math.abs(x - 330) < 120 && y > 290) continue; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke(); }
    g.restore();
    // the boat (a small fishing boat, side-on, in silhouette)
    g.fillStyle = TOK.ink; g.strokeStyle = TOK.ink; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(168, 236); g.lineTo(292, 236); g.quadraticCurveTo(286, 254, 268, 258); g.lineTo(188, 258); g.quadraticCurveTo(174, 252, 168, 236); g.fill();
    g.fillRect(232, 218, 30, 18);                                       // wheelhouse
    g.fillStyle = TOK.dusk4; g.fillRect(238, 223, 9, 7); g.fillStyle = TOK.ink;
    g.lineWidth = 3; g.beginPath(); g.moveTo(206, 236); g.lineTo(206, 166); g.stroke();   // mast
    g.lineWidth = 2; g.beginPath(); g.moveTo(206, 172); g.lineTo(282, 230); g.moveTo(206, 176); g.lineTo(176, 232); g.stroke();   // rigging
    g.fillStyle = TOK.terracotta; g.fillRect(170, 240, 120, 4);         // the hull stripe
    // the crooked ochre line: its reflection carried across the water (a thick painted stroke, a lighter core)
    g.lineCap = 'round'; g.lineJoin = 'round';
    const path = () => { g.beginPath(); LINE_PTS.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); };
    path(); g.strokeStyle = TOK.ochreDeep; g.lineWidth = 11; g.stroke();
    path(); g.strokeStyle = TOK.ochre; g.lineWidth = 8; g.stroke();
    g.save(); g.translate(-1.5, -1.5); path(); g.strokeStyle = TOK.ochreLite; g.lineWidth = 2.5; g.stroke(); g.restore();
  }
  function frameDraw(g, x, y, w, h, lw, k) {
    // gilt frame: ochre moulding, a deep inner bevel, ink lines; k = moulding width
    g.fillStyle = TOK.ochre; g.fillRect(x, y, w, h);
    g.fillStyle = TOK.ochreDeep; g.fillRect(x + k * .62, y + k * .62, w - k * 1.24, h - k * 1.24);
    g.strokeStyle = TOK.ink; g.lineWidth = lw; g.lineJoin = 'miter';
    g.strokeRect(x, y, w, h); g.strokeRect(x + k, y + k, w - 2 * k, h - 2 * k);
    g.save(); g.lineWidth = lw * .7; g.globalAlpha = .7;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + k, y + k); g.moveTo(x + w, y); g.lineTo(x + w - k, y + k); g.moveTo(x, y + h); g.lineTo(x + k, y + h - k); g.moveTo(x + w, y + h); g.lineTo(x + w - k, y + h - k); g.stroke();
    g.strokeStyle = TOK.ochreLite; g.globalAlpha = .9; g.beginPath(); g.moveTo(x + 4, y + h - 4); g.lineTo(x + 4, y + 4); g.lineTo(x + w - 4, y + 4); g.stroke();
    g.restore();
  }
  function painting(g, x, y, w, h, o) {
    o = o || {}; const lw = o.lw || LW, k = o.frame === false ? 0 : Math.max(6, w * .043);
    if (o.frame !== false) frameDraw(g, x, y, w, h, lw, k);
    const cx = x + k, cy = y + k, cw = w - 2 * k, ch = h - 2 * k;
    g.save(); g.beginPath(); g.rect(cx, cy, cw, ch); g.clip(); g.translate(cx, cy); g.scale(cw / 600, ch / 450); paintScene(g, lw); g.restore();
    if (o.frame !== false) { g.strokeStyle = TOK.ink; g.lineWidth = lw; g.strokeRect(cx, cy, cw, ch); }
    const box = { x: cx, y: cy, w: cw, h: ch };
    const line = LINE_PTS.map(p => [cx + p[0] * cw / 600, cy + p[1] * ch / 450]);
    return { canvas: box, line, at: u => along(line, u) };
  }
  // the line's points for a painting whose OUTER frame is box {x, y, w, h}
  function lineAt(box, u) { const k = Math.max(6, box.w * .043), cw = box.w - 2 * k, ch = box.h - 2 * k; const p = along(LINE_PTS, u); return [box.x + k + p[0] * cw / 600, box.y + k + p[1] * ch / 450]; }
  // the painting's scene alone in a canvas box (the magnifier's lens; x, y, w, h = the canvas box)
  function scene(g, x, y, w, h, lw) { g.save(); g.translate(x, y); g.scale(w / 600, h / 450); paintScene(g, lw || LW); g.restore(); }

  // ------------------------------------------------------------------ the other 29 pictures (grid)
  const HERO = 12;
  const PALS = [
    ['#2E3A52', '#C4553D', '#D8A84E', '#1E2A35'], ['#8A8A45', '#F3E6C8', '#23432F', '#D9783F'], ['#5F7FA0', '#FAF6EC', '#2A3946', '#D8A84E'],
    ['#3F6E6A', '#EAC77E', '#1B3424', '#C4553D'], ['#D9957F', '#F3E6C8', '#4A3A44', '#8A8A45'], ['#23432F', '#D8A84E', '#F6EEDC', '#9A7752'],
    ['#6E4048', '#D9783F', '#F3E6C8', '#1B1820'], ['#B8946A', '#2E3A52', '#FAF6EC', '#C4553D'],
  ];
  function thumbScene(g, i) {
    const R = rng(1000 + i * 37), P = PALS[i % PALS.length], kind = ['sea', 'hills', 'still', 'abstract', 'tree', 'roofs', 'figure', 'moon', 'field', 'blocks'][(i * 7) % 10];
    g.fillStyle = P[0]; g.fillRect(0, 0, 600, 450);
    g.lineJoin = 'round'; g.lineCap = 'round';
    if (kind === 'sea') {
      g.fillStyle = P[2]; g.beginPath(); g.arc(150 + R() * 300, 200, 40 + R() * 30, 0, Math.PI * 2); g.fill();
      g.fillStyle = P[3]; g.fillRect(0, 230, 600, 220);
      g.strokeStyle = P[1]; g.lineWidth = 8; for (let k = 0; k < 6; k++) { const y = 260 + k * 30; g.beginPath(); g.moveTo(60 + R() * 200, y); g.lineTo(300 + R() * 240, y); g.stroke(); }
    } else if (kind === 'hills' || kind === 'field') {
      for (let k = 0; k < 4; k++) { g.fillStyle = P[(k + 1) % 4]; g.beginPath(); g.moveTo(0, 450); let y0 = 180 + k * 65; g.lineTo(0, y0); for (let x = 0; x <= 600; x += 100) g.quadraticCurveTo(x + 50, y0 - 40 - R() * 50, x + 100, y0 + (R() - .5) * 30); g.lineTo(600, 450); g.closePath(); g.fill(); }
      if (kind === 'field') { g.strokeStyle = P[1]; g.lineWidth = 5; for (let k = 0; k < 9; k++) { g.beginPath(); g.moveTo(300, 260); g.lineTo(k * 75, 450); g.stroke(); } }
    } else if (kind === 'still') {
      g.fillStyle = P[1]; g.fillRect(0, 300, 600, 150);
      g.fillStyle = P[3]; g.beginPath(); g.moveTo(250, 300); g.quadraticCurveTo(210, 220, 260, 170); g.lineTo(340, 170); g.quadraticCurveTo(390, 220, 350, 300); g.closePath(); g.fill();
      for (let k = 0; k < 5; k++) { g.fillStyle = P[(k % 2) ? 2 : 0] === P[0] ? '#D9957F' : P[2]; g.beginPath(); g.arc(240 + k * 30, 130 - (k % 2) * 30, 26, 0, Math.PI * 2); g.fill(); }
      g.fillStyle = P[2]; g.beginPath(); g.arc(440, 290, 34, 0, Math.PI * 2); g.fill();
    } else if (kind === 'abstract' || kind === 'blocks') {
      for (let k = 0; k < 7; k++) { g.fillStyle = P[k % 4]; const x = R() * 480, y = R() * 340; if (kind === 'blocks') g.fillRect(x, y, 80 + R() * 160, 60 + R() * 140); else { g.beginPath(); g.arc(x + 60, y + 60, 30 + R() * 90, 0, Math.PI * 2); g.fill(); } }
    } else if (kind === 'tree') {
      g.fillStyle = P[1]; g.fillRect(0, 330, 600, 120);
      g.fillStyle = P[3]; g.fillRect(286, 210, 28, 130);
      g.fillStyle = P[2]; g.beginPath(); g.arc(300, 180, 110, 0, Math.PI * 2); g.fill();
      g.fillStyle = P[0]; g.globalAlpha = .4; g.beginPath(); g.arc(260, 150, 40, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
    } else if (kind === 'roofs') {
      for (let k = 0; k < 6; k++) { const x = k * 100 + (R() - .5) * 20, h = 120 + R() * 140; g.fillStyle = P[1 + (k % 3)]; g.fillRect(x, 450 - h, 100, h); g.beginPath(); g.moveTo(x - 6, 450 - h); g.lineTo(x + 50, 450 - h - 50); g.lineTo(x + 106, 450 - h); g.closePath(); g.fill(); }
    } else if (kind === 'figure') {
      g.fillStyle = P[1]; g.fillRect(0, 0, 600, 450); g.fillStyle = P[3]; g.beginPath(); g.arc(300, 170, 70, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.moveTo(170, 450); g.quadraticCurveTo(300, 210, 430, 450); g.closePath(); g.fill();
    } else {   // moon
      g.fillStyle = P[1]; g.beginPath(); g.arc(380, 140, 60, 0, Math.PI * 2); g.fill();
      g.fillStyle = P[3]; g.beginPath(); g.moveTo(0, 450); g.lineTo(0, 330); g.lineTo(140, 260); g.lineTo(260, 340); g.lineTo(420, 240); g.lineTo(600, 330); g.lineTo(600, 450); g.closePath(); g.fill();
    }
  }
  function thumb(g, i, x, y, w, h, o) {
    o = o || {}; const lw = o.lw || LW * .8;
    if (i === HERO) return painting(g, x - w / 2, y - h / 2, w, h, { lw });
    const k = Math.max(5, w * .043);
    frameDraw(g, x - w / 2, y - h / 2, w, h, lw, k);
    const cx = x - w / 2 + k, cy = y - h / 2 + k, cw = w - 2 * k, ch = h - 2 * k;
    g.save(); g.beginPath(); g.rect(cx, cy, cw, ch); g.clip(); g.translate(cx, cy); g.scale(cw / 600, ch / 450); thumbScene(g, i); g.restore();
    g.strokeStyle = TOK.ink; g.lineWidth = lw; g.strokeRect(cx, cy, cw, ch);
    return { canvas: { x: cx, y: cy, w: cw, h: ch } };
  }
  function frameBack(g, x, y, w, h, o) {
    o = o || {}; const lw = o.lw || LW * .8;
    g.fillStyle = TOK.kraft; g.fillRect(x - w / 2, y - h / 2, w, h);
    g.strokeStyle = TOK.ink; g.lineWidth = lw; g.strokeRect(x - w / 2, y - h / 2, w, h);
    const k = Math.max(5, w * .06);
    g.save(); g.strokeStyle = TOK.kraftDeep; g.lineWidth = lw * 1.2; g.strokeRect(x - w / 2 + k, y - h / 2 + k, w - 2 * k, h - 2 * k); g.restore();
    // hanging wire
    g.save(); g.strokeStyle = TOK.ink; g.lineWidth = lw * .7; g.beginPath(); g.moveTo(x - w * .32, y - h * .22); g.quadraticCurveTo(x, y - h * .42, x + w * .32, y - h * .22); g.stroke(); g.restore();
    if (o.tag !== false) {
      const sw = w * .44, sh = h * .3;
      g.fillStyle = TOK.paper; rr(g, x - sw / 2, y - sh / 2 + h * .08, sw, sh, 3); g.fill(); g.lineWidth = lw * .8; g.stroke();
      g.fillStyle = TOK.ink; g.font = `900 ${Math.round(sh * .62)}px ${SANS}`; g.textAlign = 'center'; g.textBaseline = 'middle'; track(g, sh * .06);
      g.fillText(o.tag || 'AI', x, y + h * .08 + sh * .04); track(g, 0);
    }
  }

  // ------------------------------------------------------------------ plaques, the stand, the rope
  function plaque(g, x, y, w, h, o) {
    o = o || {}; const lw = o.lw || LW, sy = o.sy == null ? 1 : o.sy;
    g.save(); g.translate(x, y); g.scale(1, Math.max(.02, Math.abs(sy)));
    g.fillStyle = TOK.brass; rr(g, -w / 2, -h / 2, w, h, 5); g.fill(); g.strokeStyle = TOK.ink; g.lineWidth = lw; g.stroke();
    g.fillStyle = TOK.cream; rr(g, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 3); g.fill();
    g.save(); g.lineWidth = lw * .6; g.stroke(); g.restore();
    g.fillStyle = TOK.brassDeep; for (const [sx, sy2] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { g.beginPath(); g.arc(sx * (w / 2 - 3.2), sy2 * (h / 2 - 3.2), 1.6, 0, Math.PI * 2); g.fill(); }
    if (o.text) {
      const size = o.size || h * .5; g.fillStyle = TOK.ink; g.font = `400 ${size}px ${SERIF}`; g.textAlign = 'center'; g.textBaseline = 'middle'; track(g, size * .14);
      let s = size; while (g.measureText(o.text).width > w - 22 && s > 6) { s -= 1; g.font = `400 ${s}px ${SERIF}`; }
      g.fillText(o.text, 0, size * .05); track(g, 0);
    }
    g.restore();
    return { x, y, w, h };
  }
  function plaqueStand(g, o) {
    o = o || {}; const lw = o.lw || LW, P = Object.assign({}, G.plaque, o.at || {}), ink = TOK.ink;
    // post and foot
    g.fillStyle = TOK.brass; g.strokeStyle = ink; g.lineWidth = lw;
    g.beginPath(); g.ellipse(P.x, P.base, 36, 8, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillRect(P.x - 6, P.y + 10, 12, P.base - P.y - 12); g.strokeRect(P.x - 6, P.y + 10, 12, P.base - P.y - 12);
    // the plaque: tilted desk-top, flip on its horizontal axis
    const f = o.flip; let text = o.text || 'HUMAN', sy = 1;
    if (f) { const u = clamp(f.u, 0, 1); const a = u * Math.PI; sy = Math.cos(a); text = u < .5 ? f.from : f.to; }
    g.fillStyle = TOK.brassDeep; g.fillRect(P.x - 16, P.y + 6, 32, 8); g.strokeRect(P.x - 16, P.y + 6, 32, 8);
    plaque(g, P.x, P.y - 6, P.w, P.h, { text, lw, sy, size: P.h * .46 });
    if (f && f.u > .05 && f.u < .95) {   // the edge flash
      g.save(); g.strokeStyle = TOK.ochreLite; g.lineWidth = lw; g.globalAlpha = .9;
      for (const s of [-1, 1]) { g.beginPath(); g.moveTo(P.x + s * (P.w / 2 + 10), P.y - 6); g.lineTo(P.x + s * (P.w / 2 + 26), P.y - 6 - 12); g.stroke(); }
      g.restore();
    }
    return { plaque: { x: P.x, y: P.y - 6, w: P.w, h: P.h }, base: [P.x, P.base] };
  }
  function post(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW, H = 196 * s;
    g.save(); g.fillStyle = TOK.brass; g.strokeStyle = TOK.ink; g.lineWidth = lw; g.lineJoin = 'round';
    if (o.tilt) { g.translate(x, y); g.rotate(o.tilt); g.translate(-x, -y); }
    g.beginPath(); g.ellipse(x, y - 6 * s, 30 * s, 9 * s, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.beginPath(); g.rect(x - 6 * s, y - H, 12 * s, H - 8 * s); g.fill(); g.stroke();
    g.beginPath(); g.arc(x, y - H - 9 * s, 12 * s, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = TOK.brassDeep; g.fillRect(x - 9 * s, y - H + 10 * s, 18 * s, 7 * s); g.strokeRect(x - 9 * s, y - H + 10 * s, 18 * s, 7 * s);
    g.restore();
    const a = o.tilt || 0, hx = x + Math.sin(a) * (H - 14 * s), hy = y - Math.cos(a) * (H - 14 * s);
    return { hook: [hx, hy], top: [x + Math.sin(a) * (H + 20 * s), y - Math.cos(a) * (H + 20 * s)] };
  }
  function rope(g, a, b, o) {
    o = o || {}; const sag = o.sag == null ? 70 : o.sag;
    const mx = (a[0] + b[0]) / 2, my = Math.max(a[1], b[1]) + sag;
    const pathF = () => { g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(mx, my, b[0], b[1]); };
    g.save(); g.lineCap = 'round';
    pathF(); g.lineWidth = 13; g.strokeStyle = TOK.ink; g.stroke();
    pathF(); g.lineWidth = 8.6; g.strokeStyle = TOK.terracotta; g.stroke();
    for (const p of [a, b]) if (!o.free || p === a) { g.fillStyle = TOK.brass; g.strokeStyle = TOK.ink; g.lineWidth = 2; g.beginPath(); g.arc(p[0], p[1], 6, 0, Math.PI * 2); g.fill(); g.stroke(); }
    if (o.free) { g.fillStyle = TOK.brass; g.strokeStyle = TOK.ink; g.lineWidth = 2; g.fillRect(b[0] - 5, b[1] - 3, 10, 12); g.strokeRect(b[0] - 5, b[1] - 3, 10, 12); }
    g.restore();
  }
  // a rope hanging from a hook down to the floor (unhooked end on the floor at end)
  function ropeHang(g, a, end, o) {
    o = o || {}; g.save(); g.lineCap = 'round';
    const pathF = () => { g.beginPath(); g.moveTo(a[0], a[1]); g.bezierCurveTo(a[0] + (end[0] - a[0]) * .1, a[1] + (end[1] - a[1]) * .8, end[0] - (end[0] - a[0]) * .5, end[1] + 4, end[0], end[1]); };
    pathF(); g.lineWidth = 13; g.strokeStyle = TOK.ink; g.stroke(); pathF(); g.lineWidth = 8.6; g.strokeStyle = TOK.terracotta; g.stroke();
    g.fillStyle = TOK.brass; g.strokeStyle = TOK.ink; g.lineWidth = 2; g.fillRect(end[0] - 5, end[1] - 6, 10, 12); g.strokeRect(end[0] - 5, end[1] - 6, 10, 12);
    g.restore();
  }

  // ------------------------------------------------------------------ the magnifying glass, the scrap paper
  function magnifier(g, x, y, r, o) {
    o = o || {}; const lw = o.lw || LW, rot = o.rot == null ? Math.PI * .7 : o.rot;
    const hx = x + Math.cos(rot) * r, hy = y + Math.sin(rot) * r, L = r * 1.15;
    // handle
    g.save(); g.translate(hx, hy); g.rotate(rot);
    g.fillStyle = TOK.brassDeep; g.strokeStyle = TOK.ink; g.lineWidth = lw; g.fillRect(0, -r * .09, r * .3, r * .18); g.strokeRect(0, -r * .09, r * .3, r * .18);
    g.fillStyle = '#6B4A33'; rr(g, r * .28, -r * .13, L, r * .26, r * .12); g.fill(); g.stroke();
    g.restore();
    // lens
    g.save(); g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.clip();
    if (o.lens) o.lens(g, x, y, r); else { g.fillStyle = 'rgba(250,246,236,.15)'; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    g.fillStyle = 'rgba(250,246,236,.10)'; g.fillRect(x - r, y - r, 2 * r, 2 * r);
    g.strokeStyle = 'rgba(250,246,236,.7)'; g.lineWidth = r * .07; g.lineCap = 'round';
    g.beginPath(); g.arc(x, y, r * .72, Math.PI * 1.08, Math.PI * 1.38); g.stroke();
    g.restore();
    g.strokeStyle = TOK.ink; g.lineWidth = lw; g.fillStyle = TOK.brass;
    g.beginPath(); g.arc(x, y, r + r * .1, 0, Math.PI * 2); g.arc(x, y, r, 0, Math.PI * 2, true); g.fill('evenodd');
    g.beginPath(); g.arc(x, y, r + r * .1, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.stroke();
    return { grip: [x + Math.cos(rot) * (r * 1.28 + L * .55), y + Math.sin(rot) * (r * 1.28 + L * .55)] };
  }
  const PRACTICE = spline([[-60, -30], [-34, -8], [-40, 10], [-4, 22], [-12, 40], [30, 54], [22, 70], [62, 80]], 6);
  function scrap(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW, cr = clamp(o.crumple || 0, 0, 1);
    g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s);
    if (cr > .5) {   // a crumpled ball
      const R = rng(o.seed || 9); g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = lw / s;
      g.beginPath(); for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2, rr2 = 34 * (1 - (cr - .5) * .6) * (.8 + R() * .35); k ? g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2) : g.moveTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } g.closePath(); g.fill(); g.stroke();
      g.lineWidth = lw * .6 / s; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo((R() - .5) * 40, (R() - .5) * 40); g.lineTo((R() - .5) * 40, (R() - .5) * 40); g.stroke(); }
      g.restore(); return;
    }
    const sq = 1 - cr * .5;
    g.scale(sq, 1 - cr * .3);
    g.fillStyle = TOK.paper; g.strokeStyle = TOK.ink; g.lineWidth = lw / s; g.fillRect(-100, -80, 200, 180); g.strokeRect(-100, -80, 200, 180);
    g.save(); g.globalAlpha = .25; g.lineWidth = lw * .5 / s; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(-86, -56 + k * 28); g.lineTo(86, -56 + k * 28); g.stroke(); } g.restore();
    const u = clamp(o.u == null ? 1 : o.u, 0, 1), n = Math.max(1, Math.round(u * (PRACTICE.length - 1)));
    if (u > 0) {
      const off = o.wob || 0;
      g.beginPath(); for (let k = 0; k <= n; k++) { const p = PRACTICE[k]; const py = p[1] + Math.sin(k * 1.7 + off) * 3 * (o.wobble || 0); k ? g.lineTo(p[0], py) : g.moveTo(p[0], py); }
      g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = TOK.ochreDeep; g.lineWidth = 9; g.stroke(); g.strokeStyle = TOK.ochre; g.lineWidth = 6.5; g.stroke();
    }
    g.restore();
    const tip = PRACTICE[n] || PRACTICE[0];
    const c = Math.cos(o.rot || 0), sn = Math.sin(o.rot || 0);
    return { tip: [x + (tip[0] * c - tip[1] * sn) * s * sq, y + (tip[0] * sn + tip[1] * c) * s * (1 - cr * .3)] };
  }

  // ------------------------------------------------------------------ type: the source card, boards, words
  function sourceCard(g, x, y, o) {
    o = o || {}; const lw = o.lw || LW;
    const wipe = o.t == null ? 1 : clamp((Math.floor(o.t * 12 + 1e-6) + 1) / 3, 0, 1);
    if (wipe <= 0) return { x, y, w: 0, h: 0 };
    const a = 'Lucas Bellaiche et al. (2023)', b = ' / Study 1', size = 34;
    g.save();
    g.font = `900 ${size}px ${SANS}`; const wa = g.measureText(a).width; g.font = `700 ${size}px ${SANS}`; const wb = g.measureText(b).width;
    const w = wa + wb + 48, h = 64;
    g.beginPath(); g.rect(x - 4, y - 4, (w + 8) * wipe, h + 8); g.clip();
    g.fillStyle = TOK.paper; g.fillRect(x, y, w, h); g.strokeStyle = TOK.ink; g.lineWidth = lw * .6; g.strokeRect(x, y, w, h);
    g.fillStyle = TOK.ochre; g.fillRect(x, y, 8, h);
    g.restore();
    g.save();
    if (wipe >= 1) {
      g.fillStyle = TOK.ink; g.textBaseline = 'middle'; g.textAlign = 'left';
      g.font = `900 ${size}px ${SANS}`; g.fillText(a, x + 26, y + h / 2 + 1);
      g.fillStyle = '#4A4550'; g.font = `700 ${size}px ${SANS}`; g.fillText(b, x + 26 + wa, y + h / 2 + 1);
    }
    g.restore();
    return { x, y, w, h };
  }
  function board(g, text, x, y, o) {
    o = o || {}; const lw = o.lw || LW, size = o.size || 60;
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6);
    if (d < 0) return null;
    const sc = d === 0 ? 1.18 : d === 1 ? .95 : 1, dy = d === 0 ? -14 : 0;
    g.save(); g.translate(x, y + dy); g.scale(sc, sc); if (o.rot) g.rotate(o.rot);
    g.font = `900 ${size}px ${SANS}`; track(g, size * .06);
    const tw = g.measureText(text).width, w = tw + size * 1.0, h = size * 1.55;
    g.fillStyle = TOK.cream; g.fillRect(-w / 2, -h / 2, w, h); g.strokeStyle = TOK.ink; g.lineWidth = lw; g.strokeRect(-w / 2, -h / 2, w, h);
    g.fillStyle = TOK.ochre; g.fillRect(-tw / 2, h / 2 - size * .3, tw * Math.min(1, (d + 1) / 3), size * .1);
    g.fillStyle = TOK.forest; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, size * .03, -size * .06);
    track(g, 0); g.restore();
    return { x: x - w * sc / 2, y: y + dy - h * sc / 2, w: w * sc, h: h * sc };
  }
  function word(g, text, x, y, o) {
    o = o || {}; const lw = o.lw || LW, size = o.size || 46, u = clamp(o.u == null ? 1 : o.u, 0, 1);
    if (u <= 0) return;
    g.save(); g.font = `900 ${size}px ${SANS}`; track(g, size * .08);
    const tw = g.measureText(text).width, ch = o.chevron ? size * 1.05 : 0, w = tw + size * .9 + ch, h = size * 1.4;
    // unfolds downward from its top edge: the lower half swings down (scaleY), then it lies flat
    const top = y - h / 2;
    g.translate(x, top); g.scale(1, u);
    g.fillStyle = TOK.paper; g.fillRect(-w / 2, 0, w, h); g.strokeStyle = TOK.ink; g.lineWidth = lw; g.strokeRect(-w / 2, 0, w, h);
    if (u < 1) { g.save(); g.globalAlpha = .18 * (1 - u) + .06; g.fillStyle = TOK.ink; g.fillRect(-w / 2, h / 2, w, h / 2); g.restore(); }
    g.save(); g.globalAlpha = .35; g.beginPath(); g.moveTo(-w / 2, h / 2); g.lineTo(w / 2, h / 2); g.lineWidth = lw * .5; g.stroke(); g.restore();
    if (o.chevron) {
      const cx = -w / 2 + size * .42 + size * .36, cy = h / 2;
      g.fillStyle = TOK.forest; g.beginPath(); g.arc(cx, cy, size * .36, 0, Math.PI * 2); g.fill();
      g.strokeStyle = TOK.paper; g.lineWidth = size * .09; g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath(); g.moveTo(cx - size * .16, cy + size * .07); g.lineTo(cx, cy - size * .1); g.lineTo(cx + size * .16, cy + size * .07); g.stroke();
    }
    g.fillStyle = TOK.ink; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, -w / 2 + size * .45 + ch + tw / 2, h / 2 + size * .02);
    track(g, 0); g.restore();
  }

  POPW.short05 = { G, TOK, HERO, gallery, painting, lineAt, scene, thumb, frameBack, plaque, plaqueStand, post, rope, ropeHang, magnifier, scrap, sourceCard, board, word, spline, along, rng, version: '2026-12-16' };
})(typeof window !== 'undefined' ? window : globalThis);
