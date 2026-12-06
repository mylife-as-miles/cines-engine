/* CHARS: shared helpers for the three character sheets (01 Sam, 02 guard, 03 Future Sam).
 * Load after the kits, sheet.js and bd_research.js. The characters come from POPP (pop-test/kit/pop_people.js);
 * the props drawn here are plain stand-ins for staging and scale only. World draws the real props.
 *
 *   CH.C                      sheet tokens + the Ep01 colours
 *   CH.measure(who, o)        POPP.figure info without drawing on the sheet
 *   CH.head(g, who, cx, cy, scale, o)   a figure placed so its head sits at (cx, cy)
 *   CH.clip(g, x, y, w, h, fn, fill)    run fn clipped to a box (rounded)
 *   CH.hline(g, x0, x1, y, text, o)     a dashed height line with a small label at x0
 *   CH.cap(g, text, x, y, o)            centred caption lines (Inter)
 *   CH.chip(g, x, y, hex, name, sub)    a small colour chip with name and value
 *   CH.thumb(g, x, y, h, fn, o)         a 9:16 thumbnail; fn draws in a 1080 x 1920 space; app chrome shaded
 *   props: shoeBox shoes pedestal vitrine post rope cake trolley card plate cloud calendar basket bag laptop bench
 */
(function (root) {
  'use strict';
  const TAU = Math.PI * 2;
  const S = SHEET.T, E = POPP.EP01;
  const C = Object.assign({}, S, {
    white: '#F6EEDC', terracotta: '#C4553D', slate: '#5F7FA0', burnt: '#D9783F', moss: '#8A8A45',
    standIn: '#ECE4D2', standLine: '#9C927F', glass: '#DCE6EA',
    shoe: E.shoe, shoeShade: E.shoeShade, lavender: E.lavender, lavenderPale: E.lavenderPale, lavenderDeep: E.lavenderDeep,
  });
  const INTER = (size, w) => `${w || 400} ${size}px Inter, "Helvetica Neue", Arial, sans-serif`;
  const yellow = () => { const y = POPP.shoeYellow(); return { c: y.c, d: y.d }; };

  // ------------------------------------------------------------------ layout helpers
  const scratch = (typeof document !== 'undefined') ? document.createElement('canvas') : null;
  if (scratch) { scratch.width = 8; scratch.height = 8; }
  function measure(who, o) { return POPP.figure(scratch.getContext('2d'), who, Object.assign({ x: 0, y: 0 }, o)); }
  function headCentre(info) { return [info.face[0] * 0.55 + info.head[0] * 0.45, (info.top + info.mouth[1]) / 2 + 4]; }
  function head(g, who, cx, cy, scale, o) {
    const q = Object.assign({}, o, { scale });
    const m = measure(who, q), c = headCentre(m);
    return POPP.figure(g, who, Object.assign(q, { x: cx - c[0], y: cy - c[1] }));
  }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r || 0); }
  function clip(g, x, y, w, h, fn, fill, r) {
    g.save(); rr(g, x, y, w, h, r == null ? 10 : r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    g.clip(); try { fn(); } finally { g.restore(); }
  }
  function hline(g, x0, x1, y, text, o) {
    o = o || {};
    g.save(); g.strokeStyle = o.colour || S.soft; g.globalAlpha = o.alpha || 0.55; g.lineWidth = o.lw || 1.5; g.setLineDash(o.dash || [8, 7]);
    g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
    if (text) {
      g.fillStyle = o.textColour || S.soft; g.font = INTER(o.size || 15, 700); if ('letterSpacing' in g) g.letterSpacing = '1px';
      g.textAlign = o.align || 'left'; g.textBaseline = 'alphabetic'; g.fillText(String(text).toUpperCase(), o.tx == null ? x0 : o.tx, o.below ? y + 18 : y - 6);
      if ('letterSpacing' in g) g.letterSpacing = '0px';
    }
    g.restore();
  }
  function cap(g, text, x, y, o) {
    o = o || {};
    const lines = Array.isArray(text) ? text : [text], size = o.size || 17, lh = o.lh || Math.round(size * 1.3);
    g.save(); g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic';
    lines.forEach((l, i) => {
      const first = i === 0 && o.head !== false;
      g.font = INTER(first ? size : size - 1, first ? (o.weight || 700) : 400); g.fillStyle = first ? (o.colour || S.ink) : (o.sub || S.soft);
      g.fillText(l, x, y + i * lh);
    });
    g.restore(); return y + lines.length * lh;
  }
  function chip(g, x, y, hex, name, sub, o) {
    o = o || {}; const s = o.s || 40;
    g.save();
    if (Array.isArray(hex)) { hex.forEach((h, i) => { g.fillStyle = h; g.fillRect(x + i * s / hex.length, y, s / hex.length + 0.5, s); }); }
    else { g.fillStyle = hex; g.fillRect(x, y, s, s); }
    g.strokeStyle = 'rgba(27,24,32,0.25)'; g.lineWidth = 1; g.strokeRect(x + 0.5, y + 0.5, s - 1, s - 1);
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    g.font = INTER(o.size || 17, 700); g.fillStyle = S.ink; g.fillText(name, x + s + 12, y + s * 0.45);
    g.font = INTER((o.size || 17) - 2, 500); g.fillStyle = S.soft; g.fillText(sub, x + s + 12, y + s * 0.45 + 19);
    g.restore();
  }
  // 9:16 thumbnail at height h. fn(g) draws in a 1080 x 1920 space. The app chrome (sheet 07) is shaded:
  // top 240 and bottom 420 px, and the right 130 px rail from y 1000; the dashed box is text safe (x 60-950, y 240-1500).
  function thumb(g, x, y, h, fn, o) {
    o = o || {}; const w = Math.round(h * 9 / 16), k = h / 1920;
    g.save(); rr(g, x, y, w, h, 6); g.fillStyle = o.bg || C.slate; g.fill(); g.clip();
    g.translate(x, y); g.scale(k, k);
    try { fn(g); } finally { /* keep going */ }
    if (o.chrome !== false) {
      g.fillStyle = 'rgba(27,24,32,0.16)'; g.fillRect(0, 0, 1080, 240); g.fillRect(0, 1500, 1080, 420); g.fillRect(950, 1000, 130, 500);
      g.strokeStyle = 'rgba(246,238,220,0.9)'; g.lineWidth = 4; g.setLineDash([22, 16]); g.strokeRect(60, 240, 890, 1260); g.setLineDash([]);
    }
    g.restore();
    g.save(); g.strokeStyle = S.ink; g.lineWidth = 2; rr(g, x, y, w, h, 6); g.stroke(); g.restore();
    return { x, y, w, h, k };
  }

  // ------------------------------------------------------------------ stand-in props (staging and scale only)
  function inkStroke(g, lw) { g.strokeStyle = S.ink; g.lineWidth = lw || 3; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); }
  // one low lace-up, side view, heel at x, ground at y, toe toward +facing
  function shoe(g, x, y, L, col, shade, facing, o) {
    o = o || {};
    g.save(); g.translate(x, y); g.scale(facing || 1, 1);
    const h = L * 0.36, so = L * 0.075;
    g.beginPath(); g.moveTo(L * 0.02, -so); g.lineTo(L * 0.02, -h * 0.86); g.quadraticCurveTo(L * 0.05, -h, L * 0.14, -h);
    g.quadraticCurveTo(L * 0.26, -h * 0.9, L * 0.36, -h * 0.94); g.quadraticCurveTo(L * 0.58, -h * 0.62, L * 0.82, -h * 0.46);
    g.quadraticCurveTo(L * 1.0, -h * 0.40, L * 0.99, -so); g.closePath();
    g.fillStyle = col; g.fill(); inkStroke(g, o.lw || 2.5);
    rr(g, 0, -so, L, so, so * 0.45); g.fillStyle = shade; g.fill(); inkStroke(g, o.lw || 2.5);
    g.beginPath(); g.ellipse(L * 0.25, -h * 0.93, L * 0.11, h * 0.07, 0, 0, TAU); g.fillStyle = shade; g.fill(); inkStroke(g, (o.lw || 2.5) * 0.8);
    g.strokeStyle = S.ink; g.lineWidth = (o.lw || 2.5) * 0.8;
    for (let i = 0; i < 3; i++) { const t = 0.42 + i * 0.1, yy = -h * (0.86 - i * 0.12); g.beginPath(); g.moveTo(L * t - L * 0.03, yy - h * 0.06); g.lineTo(L * t + L * 0.04, yy + h * 0.06); g.stroke(); }
    g.restore();
  }
  function shoes(g, x, y, s, o) {      // a pair, side by side, base centre (x, y); s = 1: 120 px long
    o = o || {}; const y0 = yellow(), col = o.col || y0.c, sh = o.shade || y0.d, L = 120 * s;
    shoe(g, x - L * 0.62, y - 6 * s, L, col, sh, 1, o); shoe(g, x - L * 0.42, y, L, col, sh, 1, o);
  }
  function shoeBox(g, x, y, s, o) {    // base centre; o.open: lid leaning behind, the pair inside
    o = o || {}; const w = 230 * s, h = 92 * s;
    g.save();
    if (o.open) {
      g.save(); g.translate(x + w * 0.46, y - h); g.rotate(-0.32); rr(g, -w * 0.04, -h * 0.9, w * 0.08 + 6 * s, h * 0.9, 4 * s); g.fillStyle = o.lid || C.white; g.fill(); inkStroke(g); g.restore();
      if (o.shoes !== false) shoes(g, x + 14 * s, y - h * 0.62, s * 0.86, o);
    }
    rr(g, x - w / 2, y - h, w, h, 4 * s); g.fillStyle = o.fill || C.white; g.fill(); inkStroke(g);
    if (!o.open) { rr(g, x - w / 2 - 6 * s, y - h - 4 * s, w + 12 * s, 30 * s, 4 * s); g.fillStyle = o.lid || C.white; g.fill(); inkStroke(g); }
    g.restore();
  }
  function pedestal(g, x, y, w, h, o) {   // base centre; velvet top; returns the top y
    o = o || {};
    g.save();
    rr(g, x - w / 2 - 10, y - 18, w + 20, 18, 3); g.fillStyle = o.fill || C.white; g.fill(); inkStroke(g, 2.5);
    rr(g, x - w / 2, y - h + 22, w, h - 40, 2); g.fillStyle = o.fill || C.white; g.fill(); inkStroke(g, 2.5);
    rr(g, x - w / 2 - 10, y - h + 4, w + 20, 18, 3); g.fillStyle = o.fill || C.white; g.fill(); inkStroke(g, 2.5);
    if (o.velvet !== false) { g.beginPath(); g.ellipse(x, y - h + 2, w * 0.42, 9, 0, Math.PI, TAU); g.closePath(); g.fillStyle = o.velvetCol || C.terracotta; g.fill(); inkStroke(g, 2); }
    g.restore(); return y - h + 4;
  }
  function vitrine(g, x, y, w, h) {       // a glass case standing on y (bottom centre)
    g.save(); g.fillStyle = 'rgba(220,230,234,0.35)'; g.fillRect(x - w / 2, y - h, w, h);
    g.strokeStyle = S.ink; g.globalAlpha = 0.55; g.lineWidth = 2; g.strokeRect(x - w / 2, y - h, w, h);
    g.globalAlpha = 0.9; g.strokeStyle = '#ffffff'; g.lineWidth = 5; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x - w / 2 + 16, y - h + 26); g.lineTo(x - w / 2 + 44, y - h + 70); g.stroke();
    g.beginPath(); g.moveTo(x - w / 2 + 16, y - h + 70); g.lineTo(x - w / 2 + 28, y - h + 90); g.stroke();
    g.restore();
  }
  function post(g, x, y, h) {             // velvet-rope stanchion, base centre
    g.save();
    g.beginPath(); g.ellipse(x, y - 4, h * 0.2, 6, 0, 0, TAU); g.fillStyle = S.ink; g.fill();
    rr(g, x - 4, y - h, 8, h, 3); g.fillStyle = S.ink; g.fill();
    g.beginPath(); g.arc(x, y - h - 6, 9, 0, TAU); g.fillStyle = S.ochre; g.fill(); inkStroke(g, 2);
    g.restore(); return [x, y - h + 6];
  }
  function rope(g, a, b, sag) {
    g.save(); g.strokeStyle = S.ink; g.lineWidth = 11; g.lineCap = 'round';
    const m = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + (sag || 30)];
    g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(m[0], m[1], b[0], b[1]); g.stroke();
    g.strokeStyle = C.terracotta; g.lineWidth = 7; g.stroke(); g.restore();
  }
  function cake(g, x, y, s) {             // two tiers, base centre
    g.save();
    rr(g, x - 70 * s, y - 56 * s, 140 * s, 56 * s, 8 * s); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5);
    rr(g, x - 46 * s, y - 100 * s, 92 * s, 46 * s, 8 * s); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5);
    g.strokeStyle = C.burnt; g.lineWidth = 5 * s; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x - 66 * s, y - 40 * s); for (let i = 0; i <= 8; i++) g.lineTo(x - 66 * s + i * 16.5 * s, y - (i % 2 ? 46 : 38) * s); g.stroke();
    g.beginPath(); g.arc(x, y - 108 * s, 9 * s, 0, TAU); g.fillStyle = C.terracotta; g.fill(); inkStroke(g, 2);
    g.restore();
  }
  function trolley(g, x, y, s) {          // base centre; returns the top y
    g.save();
    rr(g, x - 90 * s, y - 92 * s, 180 * s, 12 * s, 3); g.fillStyle = S.ink; g.fill();
    rr(g, x - 90 * s, y - 40 * s, 180 * s, 10 * s, 3); g.fill();
    g.fillRect(x - 86 * s, y - 92 * s, 6 * s, 70 * s); g.fillRect(x + 80 * s, y - 92 * s, 6 * s, 70 * s);
    [-70, 70].forEach(d => { g.beginPath(); g.arc(x + d * s, y - 11 * s, 11 * s, 0, TAU); g.fillStyle = C.white; g.fill(); inkStroke(g, 3); });
    g.restore(); return y - 92 * s;
  }
  function card(g, x, y, w, h, ang, icon, o) {   // centre; icon 'rings' | 'box'
    o = o || {};
    g.save(); g.translate(x, y); g.rotate((ang || 0) * Math.PI / 180);
    rr(g, -w / 2, -h / 2, w, h, 3); g.fillStyle = o.fill || C.white; g.fill(); inkStroke(g, o.lw || 2);
    g.strokeStyle = o.ink || S.ink; g.lineWidth = Math.max(1.5, w * 0.03);
    const iy = (o.iconY == null ? -0.05 : o.iconY) * h;
    if (icon === 'rings') { const r = h * 0.16; [-r * 0.6, r * 0.6].forEach(d => { g.beginPath(); g.arc(d, iy, r, 0, TAU); g.stroke(); }); }
    if (icon === 'box') { const b = h * 0.3; g.strokeRect(-b / 2, -h * 0.18, b, b * 0.8); g.beginPath(); g.moveTo(-b / 2, -h * 0.18); g.lineTo(0, -h * 0.32); g.lineTo(b / 2, -h * 0.18); g.stroke(); }
    if (icon && !o.noLines) { g.globalAlpha = 0.5; g.lineWidth = Math.max(1, w * 0.02); [0.26, 0.36].forEach(t => { g.beginPath(); g.moveTo(-w * 0.28, h * t); g.lineTo(w * 0.28, h * t); g.stroke(); }); }
    g.restore();
  }
  function plate(g, x, y, s) { g.save(); g.beginPath(); g.ellipse(x, y, 60 * s, 13 * s, 0, 0, TAU); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5); g.beginPath(); g.ellipse(x, y - 1, 38 * s, 7 * s, 0, 0, TAU); g.lineWidth = 1.5; g.stroke(); g.restore(); }
  // a scalloped cloud (union of circles): lavender pale fill, lavender-deep line; seat top at (x, y)
  function cloud(g, x, y, w, h, o) {
    o = o || {}; const n = 7, circ = [];
    for (let i = 0; i < n; i++) { const t = i / (n - 1), r = h * (0.36 + 0.14 * Math.sin(t * Math.PI)); circ.push([x - w / 2 + r * 0.8 + t * (w - r * 1.6), y + h * 0.5 - r * 0.7 + (i % 2) * h * 0.06, r]); }
    circ.push([x - w * 0.22, y + h * 0.62, h * 0.38], [x + w * 0.2, y + h * 0.64, h * 0.38], [x, y + h * 0.7, h * 0.4]);
    const path = () => { g.beginPath(); circ.forEach(c => { g.moveTo(c[0] + c[2], c[1]); g.arc(c[0], c[1], c[2], 0, TAU); }); };
    g.save(); path(); g.strokeStyle = o.line || C.lavenderDeep; g.lineWidth = (o.lw || 3) * 2; g.stroke();
    path(); g.fillStyle = o.fill || C.lavenderPale; g.fill(); g.restore();
  }
  // a month grid via BDR.calendar, drawn at 1080p type sizes then scaled to w
  function calendar(g, x, y, w, h, o) {
    o = o || {}; const k = o.k || 0.42;
    g.save(); g.translate(x, y); g.scale(k, k);
    const r = BDR.calendar(g, 0, 0, w / k, h / k, Object.assign({ fill: C.white, ink: S.forest }, o));
    g.restore(); return { cell: d => { const c = r.cell(d); return { cx: x + c.cx * k, cy: y + c.cy * k }; }, k, cw: w / 7 };
  }
  function basket(g, x, y, s) {          // laundry basket with a sleeve hanging out, base centre
    g.save();
    g.beginPath(); g.moveTo(x - 80 * s, y - 100 * s); g.lineTo(x + 80 * s, y - 100 * s); g.lineTo(x + 66 * s, y); g.lineTo(x - 66 * s, y); g.closePath(); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5);
    g.strokeStyle = S.ink; g.lineWidth = 2; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(x - 80 * s + i * 2.8 * s, y - 100 * s + i * 25 * s); g.lineTo(x + 80 * s - i * 2.8 * s, y - 100 * s + i * 25 * s); g.stroke(); }
    g.beginPath(); g.moveTo(x - 50 * s, y - 100 * s); g.quadraticCurveTo(x - 20 * s, y - 140 * s, x + 30 * s, y - 104 * s); g.lineTo(x - 50 * s, y - 100 * s); g.fillStyle = C.slate; g.fill(); inkStroke(g, 2);
    g.beginPath(); g.moveTo(x + 50 * s, y - 100 * s); g.quadraticCurveTo(x + 96 * s, y - 92 * s, x + 92 * s, y - 40 * s); g.lineTo(x + 76 * s, y - 42 * s); g.quadraticCurveTo(x + 80 * s, y - 84 * s, x + 40 * s, y - 98 * s); g.fillStyle = C.terracotta; g.fill(); inkStroke(g, 2);
    g.restore();
  }
  function bag(g, x, y, s) {             // paper grocery bag, base centre
    g.save();
    g.beginPath(); g.moveTo(x - 30 * s, y - 150 * s); g.quadraticCurveTo(x - 10 * s, y - 190 * s, x + 14 * s, y - 152 * s); g.lineWidth = 14 * s; g.strokeStyle = S.forest; g.stroke();
    g.beginPath(); g.arc(x + 28 * s, y - 154 * s, 22 * s, 0, TAU); g.fillStyle = C.terracotta; g.fill(); inkStroke(g, 2);
    rr(g, x - 62 * s, y - 150 * s, 124 * s, 150 * s, 4 * s); g.fillStyle = '#C9B38F'; g.fill(); inkStroke(g, 2.5);
    g.beginPath(); g.moveTo(x - 62 * s, y - 136 * s); g.lineTo(x + 62 * s, y - 136 * s); g.strokeStyle = S.ink; g.lineWidth = 2; g.stroke();
    g.restore();
  }
  function laptop(g, x, y, s, ang) {     // open laptop, hinge at (x, y)
    g.save(); g.translate(x, y); g.rotate((ang || 0) * Math.PI / 180);
    rr(g, -90 * s, -8 * s, 180 * s, 12 * s, 3); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5);
    rr(g, -80 * s, -112 * s, 160 * s, 104 * s, 6 * s); g.fillStyle = S.ink; g.fill();
    rr(g, -70 * s, -102 * s, 140 * s, 84 * s, 3 * s); g.fillStyle = C.white; g.fill();
    g.fillStyle = C.slate; for (let i = 0; i < 4; i++) g.fillRect(-58 * s, (-92 + i * 18) * s, (i % 2 ? 80 : 110) * s, 8 * s);
    g.restore();
  }
  function bench(g, x, y, w, h) {        // a plain bench / bed edge, base centre; returns the seat-top y
    g.save(); rr(g, x - w / 2, y - h, w, 26, 4); g.fillStyle = C.white; g.fill(); inkStroke(g, 2.5);
    g.fillStyle = S.ink; g.fillRect(x - w / 2 + 12, y - h + 26, 10, h - 26); g.fillRect(x + w / 2 - 22, y - h + 26, 10, h - 26);
    g.restore(); return y - h;
  }
  function floor(g, x0, x1, y, o) { o = o || {}; g.save(); g.strokeStyle = o.colour || S.rule; g.lineWidth = o.lw || 3; g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); g.restore(); }
  function ring(g, x, y, r, o) { o = o || {}; g.save(); g.strokeStyle = o.colour || C.terracotta; g.lineWidth = o.lw || 3; g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); g.restore(); }
  function cross(g, x, y, r, o) { o = o || {}; g.save(); g.strokeStyle = o.colour || C.terracotta; g.lineWidth = o.lw || 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - r, y - r); g.lineTo(x + r, y + r); g.moveTo(x + r, y - r); g.lineTo(x - r, y + r); g.stroke(); g.restore(); }
  function tick(g, x, y, r, o) { o = o || {}; g.save(); g.strokeStyle = o.colour || S.forest; g.lineWidth = o.lw || 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - r, y); g.lineTo(x - r * 0.3, y + r * 0.7); g.lineTo(x + r, y - r * 0.8); g.stroke(); g.restore(); }

  root.CH = { C, INTER, measure, head, headCentre, clip, rr, hline, cap, chip, thumb, yellow,
    shoe, shoes, shoeBox, pedestal, vitrine, post, rope, cake, trolley, card, plate, cloud, calendar, basket, bag, laptop, bench, floor, ring, cross, tick };
})(typeof window !== 'undefined' ? window : globalThis);
