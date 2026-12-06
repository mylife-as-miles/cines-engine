  // ================================================================== BRAIN DOSE EP01 (additions only)
  // The museum, the wardrobe and the yellow shoes. Sets are line art in the place ink (filled with the field so
  // they occlude); exhibits and props are flat fills with a thin black ink line. C.shoe is on the yellow shoes only.
  const EP_STACK = { plaque: '"Marcellus", Georgia, "Times New Roman", serif', sans: '"Lato", "Inter", "Helvetica Neue", Arial, sans-serif' };
  const epFontBase = (function () {
    try { const s = document.currentScript && document.currentScript.src; if (s) return new URL('../../brain-dose/kit/fonts/', s).href; } catch (e) { /* fall through */ }
    return '../../brain-dose/kit/fonts/';
  })();
  let epFontsP = null;
  // Lato 2.015 (400, 400 italic, 700, 800, 900) and Marcellus, the Ep01 on-screen faces (OFL, brain-dose/kit/fonts/)
  function loadEp01Fonts(base) {
    if (epFontsP && !base) return epFontsP;
    const b = base || epFontBase;
    const list = [['Lato', 'Lato-Regular.woff2', {}], ['Lato', 'Lato-Italic.woff2', { style: 'italic' }], ['Lato', 'Lato-Bold.woff2', { weight: '700' }],
      ['Lato', 'Lato-Heavy.woff2', { weight: '800' }], ['Lato', 'Lato-Black.woff2', { weight: '900' }], ['Marcellus', 'Marcellus-Regular.ttf', {}]];
    epFontsP = Promise.all(list.map(([fam, file, d]) => { const f = new FontFace(fam, `url("${b}${file}")`, d); document.fonts.add(f); return f.load(); })).then(() => true);
    return epFontsP;
  }
  // Ep01 lettering: font 'sans' = Lato (labels and stamps: weight 900, tracked), 'plaque' = Marcellus (plaque titles)
  function sign(g, text, x, y, size, o) {
    o = o || {};
    g.save();
    const plaque = o.font === 'plaque', s = o.upper || plaque ? String(text).toUpperCase() : String(text);
    g.font = `${o.italic ? 'italic ' : ''}${o.weight || (plaque ? 400 : 900)} ${size}px ${plaque ? EP_STACK.plaque : EP_STACK.sans}`;
    g.fillStyle = col(o.colour, 'black'); g.textAlign = 'left'; g.textBaseline = o.baseline || 'alphabetic';
    const sp = o.spacing == null ? (plaque ? size * 0.12 : 0) : o.spacing;
    if ('letterSpacing' in g) g.letterSpacing = sp + 'px';
    const w = g.measureText(s).width - ('letterSpacing' in g ? sp : 0);
    const a = o.align || 'left', x0 = a === 'center' ? x - w / 2 : a === 'right' ? x - w : x;
    g.fillText(s, x0, y); g.restore();
    return { width: w };
  }

  const EP_PATH = {};
  const pth = d => EP_PATH[d] || (EP_PATH[d] = new Path2D(d));
  function epShape(g, d, fill, stroke) { const p = pth(d); if (fill) { g.fillStyle = fill; g.fill(p); } if (stroke !== false) g.stroke(p); }
  function epStroke(g, d, o) { g.save(); if (o.colour) g.strokeStyle = o.colour; if (o.w) g.lineWidth = o.w; if (o.alpha != null) g.globalAlpha *= o.alpha; if (o.dash) g.setLineDash(o.dash); g.stroke(pth(d)); g.restore(); }
  function epPoly(g, pts, fill, stroke) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); }
  const bz = (p, t) => { const u = 1 - t; return [u * u * u * p[0] + 3 * u * u * t * p[2] + 3 * u * t * t * p[4] + t * t * t * p[6], u * u * u * p[1] + 3 * u * u * t * p[3] + 3 * u * t * t * p[5] + t * t * t * p[7]]; };
  const fx2 = v => Math.round(v * 100) / 100;
  const M2 = (a, b) => `M ${fx2(a[0])} ${fx2(a[1])} L ${fx2(b[0])} ${fx2(b[1])}`;
  function shade(g, a) { g.save(); g.globalAlpha *= a; g.fillStyle = C.black; g.fill(); g.restore(); }

  // ------------------------------------------------------------------ the shoe (one shoe, local px: 124 long at s = 1)
  // s = 1 is the on-feet size for an adult cast member at POPP scale 1 (POPP adult shoe ≈ 100-112 → ~120 px long).
  // views: side (toe +x), threeQuarter (toe toward camera-right), front, top (toe +x, from above), sole (underside)
  const SH_TQ_E1 = [-21, -48, -8, -42, 6, -36, 18, -31], SH_TQ_E2 = [-12, -56, -3, -50, 9, -43, 22, -37];
  const SHOE_V = {
    side: {
      sole: 'M -57 0 L 50 0 Q 61 -0.5 63.5 -6 L 64 -9 L -60 -9 Q -61 -4 -57 0 Z',
      up: 'M -60 -9 C -63 -22 -62 -34 -57 -42 Q -42 -41 -30 -35 Q -20 -33 -13 -37 L -9 -48 Q -4 -53 1 -49 C 10 -42 24 -31 40 -24 C 52 -20 62 -17 64 -9 Z',
      lining: 'M -57 -42 Q -42 -41 -30 -35 Q -41 -37.2 -55.6 -38.4 Z',
      seams: ['M -12 -38.5 C -2 -37 10 -31.5 22 -25.5 L 38 -18.5', 'M 41 -23.6 Q 43 -15 48.5 -9', 'M -46 -9 Q -42 -26 -52.5 -40.5'],
      stitch: ['M 44.5 -22.6 Q 46.3 -15 51.5 -9', 'M -49.3 -9 Q -45.6 -26 -55.4 -39.8', 'M -57 -12 L 46 -12'],
      laces: ['M 4 -42.6 L 8.5 -47.2', 'M 12.5 -36.3 L 17.2 -40.8', 'M 22.3 -29.8 L 26.6 -34'],
      eyelets: [[4, -42.6], [12.5, -36.3], [22.3, -29.8]],
      bow: { loops: [[-1.5, -53.5, 5, 2.2, -0.25], [-7.5, -45.5, 6.2, 2.8, 1.05]], ends: ['M -4 -50 Q -10 -44 -13 -38', 'M -4 -50 Q -2 -43 -3.5 -37'] },
      hl: 'M 46 -21.5 Q 53 -19.5 57.5 -16',
      scuff: [55.5, -13.5, 0.55],
      smudge: [57.2, -12.9, 5.6, 3.4, 0.12],
      a: { toe: [64, -9], heel: [-60, -9], ankle: [-33, -37], collar: [-36, -39], laces: [0, -46], top: [-4, -53] },
      worn: {
        sole: 'M -54 -2 Q -40 0 -20 0 L 50 0 Q 60 -0.5 62.5 -5.5 L 63.5 -9 L -60 -9 Q -60 -4.5 -54 -2 Z',
        up: 'M -60 -9 C -62.5 -21 -61.5 -30 -58.5 -36.5 Q -50 -34 -40 -35.5 Q -27 -33 -13 -36 L -9 -46.5 Q -4 -51.5 1 -47.5 C 10 -41 24 -31 40 -24.5 C 52 -20.5 61 -17 63.5 -9 Z',
        lining: 'M -58.5 -36.5 Q -50 -34 -40 -35.5 Q -27 -33 -14 -35.5 Q -30 -31.5 -42 -32.4 Q -52 -32 -57.6 -33.5 Z',
        creases: ['M 20 -31 Q 25 -24 23.5 -17', 'M 28.5 -27.5 Q 33 -21.5 31.5 -15.5', 'M 12 -35 Q 16 -30 15 -25', 'M -56 -30 Q -51 -27 -50 -20'],
        patches: [[54, -15, 5, 2.6, -0.3], [-56.5, -22, 2.4, 6.5, 0.1], [30, -13, 6, 1.8, 0]],
        lace: 'M -3 -47 C 4 -37 -3 -21 7 -7 Q 11 -1.5 20 -1.6',
      },
    },
    threeQuarter: {
      sole: 'M -50 -13 Q -51 -8 -45 -7 L 28 -1 Q 50 1 57 -3 Q 62 -7 60 -12 L 59 -18 Q 57 -12 48 -8.5 L 28 -9 L -45 -15 Q -50.5 -15.5 -51 -20 Z',
      up: 'M -51 -20 C -54 -32 -53 -42 -49 -50 Q -40 -55 -28 -52 L -22 -60 Q -16 -64 -11 -59 C -2 -50 14 -41 30 -33 C 44 -27 56 -24 59 -18 Q 57 -12 48 -8.5 L 28 -9 L -45 -15 Q -50.5 -15.5 -51 -20 Z',
      lining: 'M -49 -50 Q -40 -55 -28 -52 L -21 -48 Q -25 -43.5 -33 -43 Q -44 -44.5 -49 -50 Z',
      insole: 'M -45.5 -48.6 Q -38 -51.2 -29.5 -49.4',
      tongue: 'M -25 -47 L -22.5 -59 Q -17 -64.5 -11.5 -59.5 L -13 -50.5 Z',
      edges: ['M -21 -48 C -8 -42 6 -36 18 -31', 'M -12 -56 C -3 -50 9 -43 22 -37'],
      seams: ['M -24 -43 C -11 -37 3 -31 16 -26.5 L 30 -21', 'M 29 -9.2 C 30 -20 36 -28 46 -28.6 C 52 -28.6 56 -26 58 -21.5', 'M -40 -16.5 Q -36 -32 -43 -47.5'],
      stitch: ['M 32 -9.4 C 33 -19 38.5 -25.6 46.5 -26 C 51 -26 54.5 -24 56.5 -20.5', 'M -43 -17 Q -39.5 -32 -46 -47', 'M -47 -17.6 L 27 -11.6 L 46 -11.2'],
      laces: [0.12, 0.38, 0.64, 0.9].map(t => M2(bz(SH_TQ_E1, t), bz(SH_TQ_E2, t))),
      bow: { loops: [[-12, -59.5, 5, 2.2, -0.2], [-20, -51.5, 6.2, 2.8, 0.95]], ends: ['M -16 -55.5 Q -21 -49 -24 -42', 'M -16 -55.5 Q -12.5 -49 -13.5 -43'] },
      hl: 'M 45 -25.5 Q 51.5 -24.5 55.5 -21',
      scuff: [54.5, -14.5, 0.35],
      a: { toe: [60, -12], heel: [-51, -20], ankle: [-36, -48], collar: [-36, -48], laces: [0, -46], top: [-16, -63] },
      worn: {
        sole: 'M -49 -14 Q -48 -9 -42 -8 L 28 -1 Q 50 1 57 -3 Q 62 -7 60 -12 L 59 -18 Q 57 -12 48 -8.5 L 28 -9 L -45 -15 Q -50.5 -15.5 -51 -20 Z',
        up: 'M -51 -20 C -53.5 -30 -53 -38 -50 -45.5 Q -41 -49 -29 -47.5 L -22 -57.5 Q -16 -62 -11 -57 C -2 -49 14 -41 30 -33.5 C 44 -27.5 56 -24.5 59 -18 Q 57 -12 48 -8.5 L 28 -9 L -45 -15 Q -50.5 -15.5 -51 -20 Z',
        lining: 'M -50 -45.5 Q -41 -49 -29 -47.5 L -21.5 -46 Q -26 -42 -34 -41.5 Q -45 -42 -50 -45.5 Z',
        creases: ['M 22 -34 Q 27 -26 26 -17', 'M 31 -31 Q 35.5 -24 34.5 -16.5', 'M 14 -38 Q 18 -33 17.5 -27'],
        patches: [[53, -16, 5, 2.6, -0.4], [-50, -26, 2.2, 5.5, 0.1], [36, -12, 6, 1.6, 0.05]],
        lace: 'M -14 -55 C -8 -40 -16 -22 -6 -8 Q -2 -3 8 -3',
      },
    },
    front: {
      sole: 'M -25 -8 Q -27 0 -19 0 L 19 0 Q 27 0 25 -8 Q 0 -11.5 -25 -8 Z',
      up: 'M -25 -8 C -28.5 -20 -25 -33 -19 -41 L -18.5 -47 Q -10 -52.5 -5.5 -51.5 Q 0 -57.5 5.5 -51.5 Q 10 -52.5 18.5 -47 L 19 -41 C 25 -33 28.5 -20 25 -8 Q 0 -11.5 -25 -8 Z',
      lining: 'M -18.5 -47 Q 0 -54.5 18.5 -47 Q 0 -43.5 -18.5 -47 Z',
      tongue: 'M -7 -45.5 Q -8 -55 0 -56.5 Q 8 -55 7 -45.5 Z',
      edges: ['M -8.5 -45.5 C -8.5 -37 -7.5 -29 -5 -22', 'M 8.5 -45.5 C 8.5 -37 7.5 -29 5 -22'],
      seams: ['M -23 -10.5 Q 0 -30 23 -10.5'],
      stitch: ['M -20.5 -11.6 Q 0 -27.4 20.5 -11.6'],
      laces: [-41, -35.5, -30, -25].map(y => { const u = (y + 45.5) / 23.5, x = 8.5 - u * 3.2; return M2([-x, y], [x, y - 0.6]); }),
      bow: { loops: [[-6, -48.5, 5.5, 2.6, 0.25], [6, -48.5, 5.5, 2.6, -0.25]], ends: ['M 0 -46.5 Q -3 -40 -5 -35', 'M 0 -46.5 Q 2.5 -40 4 -36'] },
      hl: 'M -15 -15 Q -10 -19.5 -4 -20.5',
      scuff: [-13.5, -10.5, -0.2],
      a: { toe: [0, -8], heel: [0, -47], ankle: [0, -48], collar: [0, -48], laces: [0, -40], top: [0, -56] },
    },
    top: {
      sole: 'M -60 0 C -60 -12 -52 -16 -40 -16 C -16 -17 10 -23 34 -23 C 54 -23 66 -14 66 -2 C 66 12 56 20 38 22 C 14 24 -12 18 -40 17 C -52 17 -60 12 -60 0 Z',
      up: 'M -57.5 0 C -57.5 -10.5 -50.5 -13.8 -40 -13.8 C -16 -14.8 10 -20.6 34 -20.6 C 52 -20.6 63.5 -12.8 63.5 -2 C 63.5 10.6 54.5 17.8 38 19.6 C 14 21.6 -12 15.8 -40 14.8 C -50.5 14.8 -57.5 10.5 -57.5 0 Z',
      lining: 'M -54 0 C -54 -8 -48 -10.5 -38 -10.5 L -24 -10 C -18.5 -10 -16 -5.5 -16 0 C -16 5.5 -18.5 10 -24 10 L -38 10.5 C -48 10.5 -54 8 -54 0 Z',
      insole: 'M -50.5 -3 C -50.5 -7 -46 -8 -40 -8',
      tongue: 'M -22 -8.5 C -27 -8.5 -27 8.5 -22 8.5 L -13 8 L -13 -8 Z',
      edges: ['M -14 -9.5 C 0 -10.5 14 -9.5 27 -6.5', 'M -14 9.5 C 0 10.5 14 9.5 27 6.5'],
      seams: ['M 35 -20.4 C 28.5 -8 28.5 8 35 19.4', 'M -46 -13.9 C -50 -6 -50 6 -46 14.9'],
      stitch: ['M 38.5 -20.3 C 32.3 -8 32.3 8 38.5 19.3', 'M -43 -14.2 C -46.6 -6 -46.6 6 -43 15.2'],
      laces: (function () { const top = x => -(10 - (x + 14) / 41 * 3.4), out = []; for (const x of [-10, 0, 10]) { out.push(M2([x, top(x)], [x + 9, -top(x + 9)]), M2([x, -top(x)], [x + 9, top(x + 9)])); } return out; })(),
      bow: { loops: [[-18, -11.5, 3, 6, 0.45], [-18, 11.5, 3, 6, -0.45]], ends: ['M -14 0 Q -6 -4 -2 -14', 'M -14 0 Q -7 5 -4 13'] },
      hl: 'M 46 -15 Q 54 -12 57.5 -6',
      scuff: [60, -4, 1.45],
      a: { toe: [66, -2], heel: [-60, 0], ankle: [-36, 0], collar: [-36, 0], laces: [5, 0], top: [0, 0] },
    },
    sole: {
      sole: 'M -60 0 C -60 -12 -52 -16 -40 -16 C -16 -17 10 -23 34 -23 C 54 -23 66 -14 66 -2 C 66 12 56 20 38 22 C 14 24 -12 18 -40 17 C -52 17 -60 12 -60 0 Z',
      heelPad: 'M -55 0 C -55 -9.5 -49 -12.5 -40 -12.5 L -24 -12.5 L -24 12.5 L -40 12.5 C -49 12.5 -55 9.5 -55 0 Z',
      forePad: 'M -4 -15 C 14 -18.5 34 -20 48 -18 C 58.5 -14.5 62.5 -8 62.5 -2 C 62.5 8 57 15 43 18 C 24 20.5 8 19 -4 16 Z',
      a: { toe: [66, -2], heel: [-60, 0], ankle: [-36, 0], collar: [-36, 0], laces: [0, 0], top: [0, 0] },
    },
  };
  const SCUFF_D = [['M -5 -1 Q -1 -3.2 4.5 -1.8', 'M -2.5 1.6 L 2 0.9'], ['M -5 -1.6 Q 0 -2.6 5 -1', 'M -1.6 1.4 L 2.6 1.7']];
  function shoeCols(o) {
    const b = !!o.battered;
    return { up: col(o.colour, b ? 'worn' : 'shoe'), shade: col(o.shade, b ? 'wornShade' : 'shoeShade'), sole: col(o.sole, b ? 'wornSole' : 'shoeShade'), lace: col(o.lace, b ? 'wornSole' : 'black') };   // ink laces (Characters' 01: the pair on Sam's feet)
  }
  function epLace(g, d, c, lw) { g.save(); g.lineCap = 'round'; g.lineWidth = lw * 1.7; g.strokeStyle = C.black; g.stroke(pth(d)); g.lineWidth = lw * 0.75; g.strokeStyle = c; g.stroke(pth(d)); g.restore(); }
  // the scuff: a 2-drawing ink mark at 60%, about 10 px at s = 1 (Look's spec); frame alternates on twos with t
  // Ep01 v2.1 (opt-in, o.scuff 'smudge'): a small grey-brown smudge on the front of the toe cap, clear of the toe-cap
  // stitch and the highlight, in the battered pair's browns (wornShade, a wornSole core where it struck) with two short
  // ink drag marks. One drawing (a mark on the shoe does not boil). Side view only; [x, y, rx, ry, rot] in shoe px.
  // (Look B's patch, v2.1.)
  const SMUDGE_B = [[-1, .1], [-.62, -.78], [.08, -.96], [.74, -.62], [1, .04], [.62, .72], [-.08, .92], [-.72, .6]];
  function blobPath(pts, rx, ry, ox, oy) { const q = pts.map(p => [ox + p[0] * rx, oy + p[1] * ry]), n = q.length, m = i => [(q[i][0] + q[(i + 1) % n][0]) / 2, (q[i][1] + q[(i + 1) % n][1]) / 2]; const s = new Path2D(); const a = m(n - 1); s.moveTo(a[0], a[1]); for (let i = 0; i < n; i++) { const b = m(i); s.quadraticCurveTo(q[i][0], q[i][1], b[0], b[1]); } s.closePath(); return s; }
  function smudgeMark(g, S, lw) {
    const [x, y, rx, ry, rot] = S;
    g.save(); g.translate(x, y); g.rotate(rot);
    g.save(); g.globalAlpha *= 0.92; g.fillStyle = C.wornShade; g.fill(blobPath(SMUDGE_B, rx, ry, 0, 0)); g.restore();
    g.save(); g.globalAlpha *= 0.95; g.fillStyle = C.wornSole; g.fill(blobPath(SMUDGE_B, rx * .55, ry * .6, rx * .28, ry * .05)); g.restore();
    g.strokeStyle = C.black; g.globalAlpha *= 0.45; g.lineWidth = lw * 0.4; g.lineCap = 'round';
    g.beginPath(); g.moveTo(rx * .55, -ry * .25); g.lineTo(-rx * .45, -ry * .4); g.moveTo(rx * .45, ry * .35); g.lineTo(-rx * .2, ry * .3); g.stroke();
    g.restore();
  }
  function scuffMark(g, x, y, rot, frame, lw) {
    g.save(); g.translate(x, y); g.rotate(rot || 0); g.strokeStyle = C.black; g.globalAlpha *= 0.6; g.lineWidth = lw * 0.62; g.lineCap = 'round';
    for (const d of SCUFF_D[frame & 1]) g.stroke(pth(d));
    g.restore();
  }
  function drawShoe(g, view, o, lw) {
    const V = SHOE_V[view] || SHOE_V.side, cl = shoeCols(o), worn = o.battered && V.worn ? V.worn : null;
    g.lineWidth = lw; g.strokeStyle = C.black;
    if (view === 'sole') {
      epShape(g, V.sole, cl.sole);
      g.save(); g.clip(pth(V.forePad)); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.5; for (let x = -2; x < 64; x += 6.5) { g.beginPath(); g.moveTo(x, -22); g.quadraticCurveTo(x + 3, 0, x, 22); g.stroke(); } g.restore();
      g.save(); g.clip(pth(V.heelPad)); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.5; for (let x = -54; x < -24; x += 6.5) { g.beginPath(); g.moveTo(x, -14); g.lineTo(x, 14); g.stroke(); } g.restore();
      epStroke(g, V.heelPad, { w: lw * 0.7, alpha: 0.7 }); epStroke(g, V.forePad, { w: lw * 0.7, alpha: 0.7 });
      if (o.battered) { g.save(); g.globalAlpha *= 0.35; g.fillStyle = C.black; g.beginPath(); g.ellipse(-46, 3, 8, 7, 0, 0, TAU); g.ellipse(42, -6, 11, 6, 0.3, 0, TAU); g.fill(); g.restore(); }
      return V.a;
    }
    // the foot: sock + trouser stub (side view only), drawn behind the shoe
    if (o.foot && view === 'side') {
      epShape(g, 'M -55 -38 C -54 -62 -51 -84 -49 -104 L -15 -104 C -16 -82 -17 -58 -11 -36 Q -32 -31 -55 -38 Z', col(o.sock, '#CFC8BC'));   // Sam's oatmeal socks
    }
    epShape(g, worn ? worn.sole : V.sole, cl.sole);
    epShape(g, worn ? worn.up : V.up, cl.up);
    const clipD = worn ? worn.up : V.up;
    g.save(); g.clip(pth(clipD));
    if (worn && worn.patches) { g.save(); g.globalAlpha *= 0.5; g.fillStyle = cl.sole; for (const p of worn.patches) { g.beginPath(); g.ellipse(p[0], p[1], p[2], p[3], p[4], 0, TAU); g.fill(); } g.restore(); }
    const lin = worn && worn.lining ? worn.lining : V.lining;
    if (lin && !(o.foot && view === 'side')) { epShape(g, lin, cl.shade); if (V.insole) epStroke(g, V.insole, { w: lw * 0.6, alpha: 0.4 }); }
    if (V.tongue) epShape(g, V.tongue, cl.up);
    for (const d of V.seams || []) epStroke(g, d, { w: lw * 0.75 });
    for (const d of V.stitch || []) epStroke(g, d, { w: lw * 0.45, alpha: 0.55, dash: o.battered ? [2.2, 2.2, 0.8, 4] : [2.2, 2] });
    if (worn && worn.creases) for (const d of worn.creases) epStroke(g, d, { w: lw * 0.55, alpha: 0.75 });
    if (!o.battered && o.highlight !== false && V.hl) epStroke(g, V.hl, { colour: C.white, w: lw * 0.95, alpha: 0.9 });
    if (o.scuff === 'smudge' && V.smudge) smudgeMark(g, V.smudge, lw);   // Ep01 v2.1 (opt-in): the scuff that reads at phone size
    else if (o.scuff && V.scuff) { const fr = o.scuffFrame != null ? o.scuffFrame : Math.floor(F12(o.t || 0) / 2); scuffMark(g, V.scuff[0], V.scuff[1], V.scuff[2], fr, lw); }
    g.restore();
    if (V.edges) for (const d of V.edges) epStroke(g, d, { w: lw * 0.75 });
    if (V.eyelets) for (const e of V.eyelets) { g.beginPath(); g.arc(e[0], e[1], 1.3, 0, TAU); g.fillStyle = cl.shade; g.fill(); g.lineWidth = lw * 0.45; g.stroke(); g.lineWidth = lw; }
    for (const d of V.laces || []) epLace(g, d, cl.lace, lw);
    const lz = o.laces && o.laces !== 'tied' ? o.laces : null, lzS = lz && view === 'side';
    if (lzS) {   // §18 (side view): 'loose' = undone, both ends down the side and on the floor; 'loop' = one bunny ear made, the other end loose
      const E = SHOE_LZ;
      if (lz === 'loop') { const L = SHOE_V.side.bow.loops[0]; g.beginPath(); g.ellipse(L[0], L[1], L[2], L[3], L[4], 0, TAU); g.fillStyle = cl.up; g.fill(); g.save(); g.lineWidth = lw * 1.3; g.strokeStyle = cl.lace; g.stroke(); g.restore(); epLace(g, E.short, cl.lace, lw); epLace(g, E.b, cl.lace, lw); shoeAglet(g, E.tipB, cl.lace, lw); }
      else { epLace(g, E.a, cl.lace, lw); epLace(g, E.b, cl.lace, lw); shoeAglet(g, E.tipA, cl.lace, lw); shoeAglet(g, E.tipB, cl.lace, lw); }
    } else if (V.bow && o.bow !== false) {
      for (const L of V.bow.loops) { g.beginPath(); g.ellipse(L[0], L[1], L[2], L[3], L[4], 0, TAU); g.fillStyle = cl.up; g.fill(); g.save(); g.lineWidth = lw * 1.3; g.strokeStyle = cl.lace; g.stroke(); g.restore(); }   // lace loops: rings of ink
      if (worn && worn.lace) epLace(g, worn.lace, cl.lace, lw); else for (const d of V.bow.ends) epLace(g, d, cl.lace, lw);
    }
    if (o.foot && view === 'side') {
      epShape(g, 'M -61 -128 L -57 -84 Q -32 -78 -7 -84 L -3 -128 Z', col(o.trouser, '#3D3F45'));   // his charcoal trousers
      epStroke(g, 'M -56.6 -92 Q -32 -86.5 -7.4 -92', { w: lw * 0.55, alpha: 0.5 });
    }
    if (o.laces && view === 'side') return Object.assign({}, V.a, { knot: [-4, -50] }, lzS ? (lz === 'loop' ? { laceB: SHOE_LZ.tipB, loop: [-1.5, -53.5] } : { laceA: SHOE_LZ.tipA, laceB: SHOE_LZ.tipB }) : {});
    return V.a;
  }
  // undone laces (side view): from the knot over the upper, down the sides and out along the floor; aglet tips
  // (the floor in front of the shoe is a few px below its sole line, so the ends trail out past the heel and the toe)
  const SHOE_LZ = { a: 'M -4 -50 C -13 -45 -22 -34 -24 -19 Q -26 -3 -38 3.5 Q -52 7 -69 5.5', b: 'M -4 -50 C 6 -46 12 -36 11 -22 Q 10 -6 24 3.5 Q 40 8 73 6',
    short: 'M -4 -50 Q -10 -44 -13 -38', tipA: [-69, 5.5], tipB: [73, 6] };
  function shoeAglet(g, p, c, lw) { const d = p[0] < 0 ? 1 : -1; g.save(); g.lineCap = 'round'; g.strokeStyle = C.black; g.lineWidth = lw * 2.3; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[0] + d * 4.5, p[1] + 0.2); g.stroke(); g.restore(); }
  const ptA = (p, dx, dy, k, fy) => ({ x: dx + p[0] * k, y: dy + p[1] * k * (fy || 1) });
  function shoeAnchors(a, dx, dy, k, fy) { const out = {}; for (const n in a) out[n] = ptA(a[n], dx, dy, k, fy); return out; }
  // pair poses (origin = the near shoe's ground point); the LEFT shoe is the near one (the scuff goes on its toe)
  const PAIR = {
    display: { view: 'threeQuarter', far: [18, -20, 0.96] },
    box: { view: 'threeQuarter', far: [15, -17, 0.96] },
    side: { view: 'side', far: [-24, -12, 0.97] },
    top: { view: 'top', far: [0, -27, 1, -1], near: [0, 27] },
    sole: { view: 'sole', far: [0, -27, 1, -1], near: [0, 27] },
    kicked: { view: 'side', far: [-34, -9, 0.96, 1, 0, true], nearRot: 0 },
    resting: { view: 'side', far: [16, -9, 0.96] },   // set down side by side, the far one a little ahead (00:18, by the bench)
  };
  function drawPair(g, o, lw) {
    const P = PAIR[o.pose] || PAIR.display, f = P.far, nr = P.near || [0, 0];
    g.save(); g.translate(f[0], f[1]); if (f[4]) g.rotate(f[4]); g.scale(f[5] ? -f[2] : f[2], f[2] * (f[3] || 1));
    // toes point screen right, so we see the pair from his left: the near shoe is the LEFT one, and it takes the scuff
    // (POPP: leg F, his left when he walks screen right)
    const aFar = drawShoe(g, P.view, Object.assign({}, o, { scuff: false }), lw / f[2]); g.restore();
    g.save(); g.translate(nr[0], nr[1]); if (P.nearRot) g.rotate(P.nearRot);
    const aNear = drawShoe(g, P.view, Object.assign({}, o, { scuff: o.scuff, highlight: o.highlight }), lw); g.restore();
    return { left: shoeAnchors(aNear, nr[0], nr[1], 1), right: shoeAnchors(aFar, f[0], f[1], f[2], f[3]), scuff: (SHOE_V[P.view].scuff ? ptA(SHOE_V[P.view].scuff, nr[0], nr[1], 1) : null) };
  }

  // ------------------------------------------------------------------ the shoe box (no logo), oblique from front-right-above
  const BOX = { L: 166, Hh: 50, Dp: 84, kx: 0.3, ky: 0.34, tissue: 20 };
  const bp = (x, y, z) => [x + z * BOX.kx, -y - z * BOX.ky];
  const BOX_IN = (function () { const p = bp(-6, BOX.tissue, BOX.Dp * 0.46); return { x: p[0], y: p[1] }; })();   // where the pair stands inside
  function drawShoeBox(g, o, lw) {
    const L = BOX.L / 2, Hh = BOX.Hh, Dp = BOX.Dp, part = o.part || 'all';
    const body = col(o.colour, 'cream'), lidC = col(o.lidColour || o.colour, 'cream');
    const u = o.lid == null ? 0 : o.lid === true ? 1 : o.lid === false ? 0 : Math.max(0, Math.min(1, +o.lid));
    const th = u * 1.85, open = th > 0.02;
    const r = rng(431 + (o.seed || 0));
    g.lineWidth = lw; g.strokeStyle = C.black;
    // lid: a solid box x ±(L+2), y Hh-10..Hh+2, z -2..Dp+2, hinged on its back top edge
    const hy = Hh + 2, hz = Dp + 2, c = Math.cos(th), s = Math.sin(th);
    const LP = (x, y, z) => { const dy = y - hy, dz = z - hz; return bp(x, hy + dy * c - dz * s, hz + dy * s + dz * c); };
    const RN = (n) => [n[0], n[1] * c - n[2] * s, n[1] * s + n[2] * c];
    const vis = n => (-0.3 * n[0] - 0.34 * n[1] + n[2]) < 0;
    const lx0 = -L - 2, lx1 = L + 2, ly0 = Hh - 10, ly1 = Hh + 2, lz0 = -2, lz1 = Dp + 2;
    const lidFaces = [
      { n: [0, 1, 0], q: [[lx0, ly1, lz0], [lx1, ly1, lz0], [lx1, ly1, lz1], [lx0, ly1, lz1]], k: 'top' },
      { n: [0, -1, 0], q: [[lx0, ly0, lz0], [lx1, ly0, lz0], [lx1, ly0, lz1], [lx0, ly0, lz1]], k: 'inside' },
      { n: [0, 0, -1], q: [[lx0, ly0, lz0], [lx1, ly0, lz0], [lx1, ly1, lz0], [lx0, ly1, lz0]], k: 'rim' },
      { n: [0, 0, 1], q: [[lx0, ly0, lz1], [lx1, ly0, lz1], [lx1, ly1, lz1], [lx0, ly1, lz1]], k: 'rim' },
      { n: [1, 0, 0], q: [[lx1, ly0, lz0], [lx1, ly0, lz1], [lx1, ly1, lz1], [lx1, ly1, lz0]], k: 'rim' },
    ];
    const drawLid = () => {
      for (const F of lidFaces) {
        if (!vis(RN(F.n))) continue;
        const q = F.q.map(p => LP(p[0], p[1], p[2]));
        epPoly(g, q, lidC);
        if (F.k === 'inside') {
          g.save(); g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let i = 1; i < 4; i++) g.lineTo(q[i][0], q[i][1]); g.closePath(); shade(g, 0.13); g.restore();
          const ins = [[lx0 + 3, ly0, lz0 + 3], [lx1 - 3, ly0, lz0 + 3], [lx1 - 3, ly0, lz1 - 3], [lx0 + 3, ly0, lz1 - 3]].map(p => LP(p[0], p[1] + 9, p[2]));
          g.save(); g.lineWidth = lw * 0.6; g.globalAlpha *= 0.5; epPoly(g, ins, null); g.restore();
        }
        if (F.k === 'rim') { g.save(); g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let i = 1; i < 4; i++) g.lineTo(q[i][0], q[i][1]); g.closePath(); shade(g, F.n[0] ? 0.1 : 0.04); g.restore(); }
      }
    };
    const front = [bp(-L, 0, 0), bp(L, 0, 0), bp(L, Hh, 0), bp(-L, Hh, 0)];
    const right = [bp(L, 0, 0), bp(L, 0, Dp), bp(L, Hh, Dp), bp(L, Hh, 0)];
    const topQ = [bp(-L, Hh, 0), bp(L, Hh, 0), bp(L, Hh, Dp), bp(-L, Hh, Dp)];
    const lidBehind = th > 1.2;
    const backPart = () => {
      if (open && lidBehind) drawLid();
      // closing (lid in front): the tissue and the pair stay under the lid; clip them to the box-and-lid wedge
      const clipIn = open && !lidBehind;
      if (clipIn) {
        const pts = [bp(-L, 0, 0), bp(L, 0, 0), bp(L, 0, Dp), bp(-L, 0, Dp), LP(-L, ly0, lz0), LP(L, ly0, lz0), LP(L, ly0, lz1), LP(-L, ly0, lz1)].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
        const cr = (o2, a, b) => (a[0] - o2[0]) * (b[1] - o2[1]) - (a[1] - o2[1]) * (b[0] - o2[0]), lo = [], hi = [];
        for (const p2 of pts) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p2) <= 0) lo.pop(); lo.push(p2); }
        for (const p2 of pts.slice().reverse()) { while (hi.length >= 2 && cr(hi[hi.length - 2], hi[hi.length - 1], p2) <= 0) hi.pop(); hi.push(p2); }
        const hull = lo.slice(0, -1).concat(hi.slice(0, -1));
        g.save(); g.beginPath(); hull.forEach((p2, i) => i ? g.lineTo(p2[0], p2[1]) : g.moveTo(p2[0], p2[1])); g.closePath(); g.clip();
      }
      if (open) {
        epPoly(g, topQ, body, false);
        g.save(); g.beginPath(); topQ.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.clip();
        epPoly(g, [bp(-L, 0, Dp), bp(L, 0, Dp), bp(L, Hh, Dp), bp(-L, Hh, Dp)], body, false); g.save(); epPoly(g, [bp(-L, 0, Dp), bp(L, 0, Dp), bp(L, Hh, Dp), bp(-L, Hh, Dp)], null, false); shade(g, 0.2); g.restore();
        epPoly(g, [bp(-L, 0, 0), bp(-L, 0, Dp), bp(-L, Hh, Dp), bp(-L, Hh, 0)], body, false); g.save(); epPoly(g, [bp(-L, 0, 0), bp(-L, 0, Dp), bp(-L, Hh, Dp), bp(-L, Hh, 0)], null, false); shade(g, 0.12); g.restore();
        epPoly(g, [bp(-L, 0, 0), bp(L, 0, 0), bp(L, 0, Dp), bp(-L, 0, Dp)], body, false); g.save(); epPoly(g, [bp(-L, 0, 0), bp(L, 0, 0), bp(L, 0, Dp), bp(-L, 0, Dp)], null, false); shade(g, 0.07); g.restore();
        g.lineWidth = lw * 0.6; g.globalAlpha *= 0.6; g.beginPath(); g.moveTo(...bp(-L, 0, Dp)); g.lineTo(...bp(L, 0, Dp)); g.moveTo(...bp(-L, 0, Dp)); g.lineTo(...bp(-L, Hh, Dp)); g.stroke();
        g.restore();
        // tissue: a crumpled sheet filling the box, its peaks just over the rim
        if (o.tissue !== false) {
          const pts = []; const n = 14;
          for (let i = 0; i < n; i++) { const a = i / n; let x, z; if (a < 0.25) { x = -L + 6 + a * 4 * (2 * L - 12); z = 8; } else if (a < 0.5) { x = L - 6; z = 8 + (a - 0.25) * 4 * (Dp - 16); } else if (a < 0.75) { x = L - 6 - (a - 0.5) * 4 * (2 * L - 12); z = Dp - 8; } else { x = -L + 6; z = Dp - 8 - (a - 0.75) * 4 * (Dp - 16); } pts.push(bp(x + (r() - 0.5) * 8, Hh - 6 + r() * 12, z)); }
          g.save(); g.lineWidth = lw * 0.6; epPoly(g, pts, C.white); g.globalAlpha *= 0.4; for (let i = 0; i < 5; i++) { const p = pts[(i * 3) % n], q = bp((r() - 0.5) * L, Hh, Dp * (0.3 + r() * 0.4)); g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo((p[0] + q[0]) / 2 + 6, (p[1] + q[1]) / 2 - 4, q[0], q[1]); g.stroke(); } g.restore();
        }
      }
      // contents: the pair stands on the tissue
      let ca = null;
      if (open && o.contents !== false && o.contents !== 'empty') {
        g.save(); g.translate(BOX_IN.x, BOX_IN.y); const k = o.shoeScale || 1; g.scale(k, k);
        if (typeof o.contents === 'function') o.contents(g); else { g.translate(0, 3); ca = drawPair(g, { pose: 'display', battered: o.contents === 'battered', t: o.t, scuff: o.scuff, scuffFrame: o.scuffFrame }, lw / k); }   // the museum pose, 3 px into the tissue: the 06:47 cut lands on the same pixels
        g.restore();
      }
      if (clipIn) g.restore();
      return ca;
    };
    const frontPart = () => {
      epPoly(g, right, body); g.save(); epPoly(g, right, null, false); shade(g, 0.12); g.restore();
      epPoly(g, front, body);
      if (!open) { epPoly(g, topQ, body); }
      else { g.save(); g.lineWidth = lw * 0.9; g.beginPath(); g.moveTo(...topQ[0]); g.lineTo(...topQ[1]); g.lineTo(...topQ[2]); g.stroke(); g.restore(); }
      if (o.tissue !== false && open && u >= 0.2) { // one flap of tissue over the front rim (tucked in under a nearly shut lid)
        const a = bp(-L + 18, Hh, 0), b = bp(-L + 62, Hh, 0); g.save(); g.lineWidth = lw * 0.6; g.fillStyle = C.white;
        g.beginPath(); g.moveTo(a[0], a[1] - 5); g.quadraticCurveTo((a[0] + b[0]) / 2, a[1] - 9, b[0], b[1] - 4); g.quadraticCurveTo(b[0] - 4, b[1] + 8, (a[0] + b[0]) / 2 + 4, a[1] + 13); g.quadraticCurveTo(a[0] + 6, a[1] + 9, a[0], a[1] - 5); g.closePath(); g.fill(); g.stroke();
        g.globalAlpha *= 0.4; g.beginPath(); g.moveTo((a[0] + b[0]) / 2 - 6, a[1] - 3); g.quadraticCurveTo((a[0] + b[0]) / 2, a[1] + 4, (a[0] + b[0]) / 2 + 3, a[1] + 10); g.stroke(); g.restore();
      }
      if (!open || !lidBehind) drawLid();
    };
    let ca = null;
    if (part !== 'front') ca = backPart();
    if (part !== 'back') frontPart();
    const lf = LP(0, ly1, lz0);
    return { inside: { x: BOX_IN.x, y: BOX_IN.y }, lidFront: { x: lf[0], y: lf[1] }, gripL: { x: -L, y: -Hh / 2 }, gripR: { x: L + Dp * 0.3 * 0.5, y: -Hh / 2 - Dp * 0.34 * 0.5 },
      top: { x: Dp * 0.15, y: -Hh - 2 - Dp * 0.17 }, base: { x: 0, y: 0 }, pair: ca };
  }

  // lid states for the soft snap at the 00:45 cut: 'open' 1, 'closing' (mid-fall), 'shut' / 'closed' 0, or a number
  const BOX_LID = { open: 1, closing: 0.42, shut: 0, closed: 0, impact: 0, bounce: 0.07, settle: 0.02 };
  const BOX_HIT = { impact: 1, bounce: 0.5, settle: 0.25 };   // the accent each landing state carries by default
  const boxLid = v => (typeof v === 'string' && v in BOX_LID) ? BOX_LID[v] : v;
  // the soft snap: t = s since the lid starts to fall (before 0: open). On ones by default (a sudden move): it falls in
  // 5 drawings, lands (impact: true, draw the snap accent), gives one small bounce and settles. ones:false = on twos.
  const SNAP_LID = [1, 0.86, 0.62, 0.34, 0.1, 0, 0.035, 0];
  // settle: true (rev 2, to hold the wardrobe past the impact): impact (accent 1) > bounce (0.5) > settle (dust 0.25) >
  // shut, each a drawing on ones; impact is then a strength 0-1 (truthy on the impact drawing only, as before).
  const SNAP_SETTLE = [[1], [0.86], [0.62], [0.34], [0.1], [0, 'impact'], [0.07, 'bounce'], [0.02, 'settle'], [0, 'shut']];
  function boxSnap(t, o) {
    o = o || {}; const fps = o.ones === false ? 12 : 24, d = Math.floor((t || 0) * fps + 1e-6);
    if (t < 0 || d < 0) return { lid: 1, state: 'open', drawing: -1, impact: false, done: false };
    if (o.settle) {
      const k = SNAP_SETTLE[Math.min(d, SNAP_SETTLE.length - 1)], st = k[1] || (k[0] >= 1 ? 'open' : k[0] > 0 ? 'closing' : 'shut');
      return { lid: k[0], state: st, box: k[1] || k[0], drawing: d, impact: BOX_HIT[st] || 0, done: d >= SNAP_SETTLE.length - 1 };
    }
    const lid = d < SNAP_LID.length ? SNAP_LID[d] : 0;
    return { lid, state: lid >= 1 ? 'open' : lid > 0 ? 'closing' : 'shut', drawing: d, impact: d === 5, done: d >= SNAP_LID.length - 1 };
  }
  // the snap accent on the impact drawing: three short strokes off each top front corner (local box px, colour = set ink)
  // amt: true / 1 the impact (three strokes off each corner); 0.5 the bounce (two shorter strokes, further out);
  // 0.25 the settle (a small dust puff at each base corner)
  function boxImpact(g, colour, lw, amt) {
    const L = BOX.L / 2, Hh = BOX.Hh, c1 = bp(-L - 2, Hh + 2, -2), c2 = bp(L + 2, Hh + 2, BOX.Dp + 2);   // front-left and back-right top corners
    const a0 = amt == null || amt === true ? 1 : +amt; if (!(a0 > 0)) return;
    g.save(); g.strokeStyle = col(colour, 'white'); g.lineWidth = lw * 1.1; g.lineCap = 'round';
    if (a0 >= 0.75) for (const [p, sx] of [[c1, -1], [c2, 1]]) for (const a of [-0.45, -0.95, -1.45]) {
      const ux = Math.cos(a) * sx, uy = Math.sin(a); g.beginPath(); g.moveTo(p[0] + ux * 12, p[1] + uy * 12); g.lineTo(p[0] + ux * 30, p[1] + uy * 30); g.stroke();
    } else if (a0 >= 0.4) for (const [p, sx] of [[c1, -1], [c2, 1]]) for (const a of [-0.7, -1.2]) {
      const ux = Math.cos(a) * sx, uy = Math.sin(a); g.beginPath(); g.moveTo(p[0] + ux * 24, p[1] + uy * 24); g.lineTo(p[0] + ux * 36, p[1] + uy * 36); g.stroke();
    } else {   // dust: three small line-art bumps hugging each base corner
      g.lineWidth = lw * 0.9;
      for (const [p, sx] of [[bp(-L, 0, 0), -1], [bp(L, 0, BOX.Dp), 1]]) { g.beginPath(); for (let i = 0; i < 3; i++) { const cx = p[0] + sx * (6 + i * 9), cy = p[1] - 4 - (i === 1 ? 3 : 0); g.moveTo(cx + 5, cy); g.arc(cx, cy, 5 - i, 0, Math.PI, true); } g.stroke(); }
    }
    g.restore();
  }

  // ------------------------------------------------------------------ museum furniture (set line art) and exhibits
  function setLine(g, o, lw) { g.strokeStyle = col(o.line, 'white'); g.lineWidth = lw; return o.fill === false ? null : (o.fill ? col(o.fill) : null); }
  function velvetCushionDraw(g, o, lw) {
    const w = (o.w || 190) / 2, h = o.h || 24, c = col(o.colour, 'tomato');
    g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha;
    g.strokeStyle = C.black; g.lineWidth = lw;
    const d = `M ${-w} -4 Q ${-w - 6} ${-h * 0.5} ${-w + 4} ${-h + 2} Q ${-w * 0.5} ${-h - 7} 0 ${-h - 6} Q ${w * 0.5} ${-h - 7} ${w - 4} ${-h + 2} Q ${w + 6} ${-h * 0.5} ${w} -4 Q ${w * 0.5} 3 0 2 Q ${-w * 0.5} 3 ${-w} -4 Z`;
    epShape(g, d, c);
    g.save(); g.clip(pth(d)); g.globalAlpha *= 0.18; g.fillStyle = C.black; g.beginPath(); g.ellipse(0, 6, w * 1.05, h * 0.45, 0, 0, TAU); g.fill(); g.restore();
    epStroke(g, `M ${-w * 0.7} ${-h + 1} Q 0 ${-h - 5} ${w * 0.7} ${-h + 1}`, { colour: C.white, w: lw * 1.2, alpha: 0.35 });
    if (o.dent) { g.save(); g.globalAlpha *= 0.22; g.fillStyle = C.black; g.beginPath(); g.ellipse(-12, -h + 1, 46, 5, -0.05, 0, TAU); g.ellipse(14, -h - 5, 42, 4.2, -0.05, 0, TAU); g.fill(); g.restore(); }
    else { g.fillStyle = C.black; g.beginPath(); g.arc(0, -h * 0.58, 2.2, 0, TAU); g.fill(); }
    if (o.tassels !== false) for (const sx of [-1, 1]) { const x = sx * (w + 1), y = -h * 0.42; g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + sx * 7, y + 6, x + sx * 6, y + 16); g.stroke(); epPoly(g, [[x + sx * 3, y + 15], [x + sx * 9, y + 15], [x + sx * 10, y + 26], [x + sx * 2, y + 26]], col(o.tassel, 'butter')); }
    g.restore();
    return { top: { x: 0, y: -h - 3 } };
  }
  // museum plaque, Look's construction (sheet 07, as BDR.plaque): ochre brass edge, cream face, four screws, Marcellus
  // caps +10% (forest), Lato italic line (soft). size = title px: 34 is the on-screen read size at 1080p (line 22).
  function plaqueDraw(g, o, lw) {
    const ts = o.size || 34, e = ts / 34, title = String(o.title || '').toUpperCase(), line = o.line != null ? o.line : o.body;
    const tf = `400 ${ts}px ${EP_STACK.plaque}`, lf = `italic 400 ${ts * 0.65}px ${EP_STACK.sans}`, hasLS = 'letterSpacing' in g;
    g.save(); g.font = tf; if (hasLS) g.letterSpacing = (ts * 0.1) + 'px'; const w1 = g.measureText(title).width; g.font = lf; if (hasLS) g.letterSpacing = '0px'; const w2 = line ? g.measureText(line).width : 0; g.restore();
    const w = o.w || Math.max(w1, w2) + ts * 1.6, h = line ? ts * 2.9 : ts * 1.9, x = -w / 2, y = -h / 2;
    g.save();
    g.fillStyle = col(o.edge, 'butter'); rr(g, x - 4 * e, y - 4 * e, w + 8 * e, h + 8 * e, 8 * e); g.fill();
    g.fillStyle = col(o.colour, 'cream'); rr(g, x, y, w, h, 5 * e); g.fill();
    g.fillStyle = col(o.edge, 'butter'); for (const [a, b] of [[x + 12 * e, y + 12 * e], [x + w - 12 * e, y + 12 * e], [x + 12 * e, y + h - 12 * e], [x + w - 12 * e, y + h - 12 * e]]) { g.beginPath(); g.arc(a, b, 3.5 * e, 0, TAU); g.fill(); }
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = col(o.ink, 'bottle'); g.font = tf; if (hasLS) g.letterSpacing = (ts * 0.1) + 'px'; g.fillText(title, ts * 0.05, y + ts * 1.32);
    if (line) { g.font = lf; if (hasLS) g.letterSpacing = '0px'; g.fillStyle = o.lineInk || '#6B6470'; g.fillText(line, 0, y + ts * 2.3); }
    g.restore();
    return { centre: { x: 0, y: 0 }, w, h };
  }
  const PLAQUE_SET = 34 / 2.4;   // plaques in the sets are sized to read at 34 px in the close-ups (zoom 2.4, see EP01)
  function plinthDraw(g, o, lw) {   // classical plinth: base, shaft, cap; top surface at y = -h
    const h = o.h || 293, w = (o.w || 220) / 2, fill = setLine(g, o, lw);
    const capH = 18, baseH = 24;
    const pts = [[-w - 14, 0], [w + 14, 0], [w + 14, -baseH], [w, -baseH - 6], [w, -h + capH + 6], [w + 14, -h + capH], [w + 14, -h], [-w - 14, -h], [-w - 14, -h + capH], [-w, -h + capH + 6], [-w, -baseH - 6], [-w - 14, -baseH]];
    epPoly(g, pts, fill);
    g.beginPath(); g.moveTo(-w - 14, -baseH); g.lineTo(w + 14, -baseH); g.moveTo(-w, -baseH - 6); g.lineTo(w, -baseH - 6); g.moveTo(-w, -h + capH + 6); g.lineTo(w, -h + capH + 6); g.moveTo(-w - 14, -h + capH); g.lineTo(w + 14, -h + capH); g.stroke();
    if (o.panel !== false) { g.save(); g.globalAlpha *= 0.55; g.lineWidth = lw * 0.7; rr(g, -w + 16, -h + capH + 22, 2 * w - 32, h - capH - baseH - 50, 4); g.stroke(); g.restore(); }
    return { top: { x: 0, y: -h }, plaque: { x: 0, y: -h + capH + 6 + (h - capH - baseH - 12) * 0.34 } };
  }
  function glassCase(g, o, lw, top) {   // a glass case standing on `top`: frontal box, back edges seen through, glints
    const w = (o.glassW || 236) / 2, h = o.glassH || 196, d = 14, a = o.glass === true || o.glass == null ? 1 : +o.glass;
    if (a <= 0) return null;
    g.save(); g.globalAlpha *= a; g.strokeStyle = col(o.line, 'white'); g.lineWidth = lw;
    g.fillStyle = hexA(C.white, 0.07); g.fillRect(-w, top - h, 2 * w, h);
    g.save(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.6; g.strokeRect(-w + d, top - h - d * 0.6, 2 * w - 2 * d, h - d * 0.4);
    for (const [x1, y1, x2, y2] of [[-w, top - h, -w + d, top - h - d * 0.6], [w, top - h, w - d, top - h - d * 0.6]]) { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }
    g.restore();
    g.strokeRect(-w, top - h, 2 * w, h);
    g.lineWidth = lw * 2.2; g.beginPath(); g.moveTo(-w - 4, top - h); g.lineTo(w + 4, top - h); g.stroke();
    g.lineWidth = lw * 1.1; g.globalAlpha *= 0.55; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-w + 22, top - h * 0.32); g.lineTo(-w + 22 + h * 0.3, top - h + 24); g.moveTo(-w + 40, top - h * 0.5); g.lineTo(-w + 40 + h * 0.16, top - h + 30); g.stroke();
    g.restore();
    return { x: -w, y: top - h, w: 2 * w, h };
  }
  function vitrineDraw(g, o, lw) {
    const pl = plinthDraw(g, o, lw); let top = pl.top.y, item = top;
    if (o.cushion) item = top - EP01.CUSHION_H;
    if (o.cushion) { g.save(); g.translate(0, top); velvetCushionDraw(g, { w: o.cushionW || 196, dent: o.dent, colour: o.cushionColour, tassels: o.tassels }, lw); g.restore(); }
    let ca = null;
    if (o.contents) { g.save(); g.translate(0, item); g.strokeStyle = C.black; ca = o.contents(g, lw) || null; g.restore(); }
    const gl = glassCase(g, o, lw, top);
    let pq = null;
    if (o.plaque) { g.save(); g.translate(pl.plaque.x, pl.plaque.y); pq = plaqueDraw(g, Object.assign({ size: PLAQUE_SET }, o.plaque), lw); g.restore(); }
    return { top: { x: 0, y: top }, item: { x: 0, y: item }, glass: gl, plaque: { x: pl.plaque.x, y: pl.plaque.y }, contents: ca };
  }
  function pedestalDraw(g, o, lw) {   // a round-shouldered pedestal for the last shot: the velvet cushion, empty
    const h = o.h || 300, w = (o.w || 170) / 2, fill = setLine(g, o, lw);
    epPoly(g, [[-w - 26, 0], [w + 26, 0], [w + 26, -16], [w + 12, -28], [w + 12, -40], [w, -48], [w, -h + 54], [w + 12, -h + 44], [w + 12, -h + 30], [w + 26, -h + 18], [w + 26, -h], [-w - 26, -h], [-w - 26, -h + 18], [-w - 12, -h + 30], [-w - 12, -h + 44], [-w, -h + 54], [-w, -48], [-w - 12, -40], [-w - 12, -28], [-w - 26, -16]], fill);
    g.beginPath(); for (const y of [-16, -28, -40, -h + 30, -h + 44, -h + 18]) { const ww = y === -16 || y === -h + 18 ? w + 26 : w + 12; g.moveTo(-ww, y); g.lineTo(ww, y); } g.stroke();
    g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.7; for (const x of [-w * 0.45, 0, w * 0.45]) { g.beginPath(); g.moveTo(x, -h + 62); g.lineTo(x, -56); g.stroke(); } g.restore();
    let item = -h;
    if (o.cushion !== false) { g.save(); g.translate(0, -h); velvetCushionDraw(g, { w: o.cushionW || 196, dent: o.dent == null ? true : o.dent, colour: o.cushionColour }, lw); g.restore(); item = -h - 24; }
    if (o.contents) { g.save(); g.translate(0, item); g.strokeStyle = C.black; o.contents(g, lw); g.restore(); }
    let pq = null;
    if (o.plaque) { g.save(); g.translate(0, -h * 0.55); pq = plaqueDraw(g, Object.assign({ size: PLAQUE_SET }, o.plaque), lw); g.restore(); }
    return { top: { x: 0, y: -h }, item: { x: 0, y: item }, plaque: { x: 0, y: -h * 0.55 } };
  }
  // two (or more) stanchions and the rope between; rope 0..1 draws it hooking on. Build states (00:30, the guard
  // installs it): rope 'post' (the first post is down) | 'posts' (both down, no rope) | 'hooked' (rope hooked on the
  // first post; its free end at `end` {x, y} in local px, e.g. his hand, else hanging down the post to the floor) |
  // 'both' (= 1: hooked post to post). from 'left' (default) | 'right': the post that goes down first, hooked first.
  function velvetRopeDraw(g, o, lw) {
    const span = o.span || 340, n = Math.max(2, o.posts || 2), ph = o.postH || 168, sag = o.sag == null ? 30 : o.sag;
    const xs = []; for (let i = 0; i < n; i++) xs.push(i * span / (n - 1));
    const st = typeof o.rope === 'string' ? o.rope : null, first = o.from === 'right' ? n - 1 : 0;
    const amt = st ? (st === 'both' ? 1 : 0) : o.rope == null ? 1 : o.rope === true ? 1 : o.rope === false ? 0 : Math.max(0, Math.min(1, +o.rope));
    const post = col(o.postColour, 'butter'), rope = col(o.colour, 'tomato'), ink = C.black;
    g.strokeStyle = ink; g.lineWidth = lw;
    const posts = () => { for (let i = 0; i < n; i++) { if (st === 'post' && i !== first) continue; const x = xs[i];
      g.fillStyle = post; g.beginPath(); g.ellipse(x, -5, 26, 7, 0, 0, TAU); g.fill(); g.stroke();
      epPoly(g, [[x - 5, -8], [x + 5, -8], [x + 5, -ph], [x - 5, -ph]], post);
      g.beginPath(); g.arc(x, -ph - 9, 10, 0, TAU); g.fillStyle = post; g.fill(); g.stroke();
      g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.55; g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(x - 2, -16); g.lineTo(x - 2, -ph + 6); g.stroke(); g.beginPath(); g.arc(x - 3, -ph - 12, 4, Math.PI, Math.PI * 1.6); g.stroke(); g.restore();
    } };
    posts();
    if (amt > 0) for (let i = 0; i < n - 1; i++) {
      const x0 = xs[i] + 6, x1 = xs[i + 1] - 6, y = -ph + 16, cx = (x0 + x1) / 2, cy = y + sag * 2;
      const seg = (t1) => { g.beginPath(); g.moveTo(x0, y); const N = 24; for (let j = 1; j <= N; j++) { const t = j / N * t1, u = 1 - t; g.lineTo(u * u * x0 + 2 * u * t * cx + t * t * x1, u * u * y + 2 * u * t * cy + t * t * y); } };
      g.lineCap = 'round'; seg(amt); g.lineWidth = 13; g.strokeStyle = ink; g.stroke(); seg(amt); g.lineWidth = 8.6; g.strokeStyle = rope; g.stroke();
      seg(amt); g.save(); g.globalAlpha *= 0.3; g.strokeStyle = C.white; g.lineWidth = 2; g.translate(0, -2); g.stroke(); g.restore();
      g.lineWidth = lw; g.strokeStyle = ink;
    }
    let free = null;
    if (st === 'hooked') {   // one end on the first post's hook, the other free: in his hand or hanging to the floor
      const dir = first === 0 ? 1 : -1, hx = xs[first] + 6 * dir, hy = -ph + 16;
      const e = o.end ? { x: o.end.x, y: Math.min(o.end.y, -8) } : { x: xs[first] + 30 * dir, y: -8 };
      const d = Math.hypot(e.x - hx, e.y - hy), cx = o.end ? (hx + e.x) / 2 : hx + 14 * dir, cy = o.end ? Math.min(Math.max(hy, e.y) + Math.max(20, 0.28 * d), -10) : -ph * 0.3;
      const path = () => { g.beginPath(); g.moveTo(hx, hy); g.quadraticCurveTo(cx, cy, e.x, e.y); };
      g.lineCap = 'round'; path(); g.lineWidth = 13; g.strokeStyle = ink; g.stroke(); path(); g.lineWidth = 8.6; g.strokeStyle = rope; g.stroke();
      path(); g.save(); g.globalAlpha *= 0.3; g.strokeStyle = C.white; g.lineWidth = 2; g.translate(0, -2); g.stroke(); g.restore();
      g.lineWidth = lw; g.strokeStyle = ink; g.fillStyle = post;   // the brass snap clip on the free end
      g.beginPath(); g.arc(e.x, e.y, 6.5, 0, TAU); g.fill(); g.stroke();
      g.beginPath(); g.arc(e.x + 5 * dir, e.y - 5, 4.5, Math.PI * 0.9, Math.PI * 2.1); g.stroke();
      free = { x: e.x, y: e.y };
    }
    const res = { posts: xs.map(x => ({ x, y: 0 })), tops: xs.map(x => ({ x, y: -ph - 9 })), mid: { x: span / 2, y: -ph + 16 + sag } };
    if (free) res.free = free;
    return res;
  }
  function wineBottleDraw(g, o, lw) {
    const b = col(o.colour, 'black');
    epShape(g, 'M -21 0 L -21 -106 C -21 -126 -8 -130 -7 -146 L -7 -178 L 7 -178 L 7 -146 C 8 -130 21 -126 21 -106 L 21 0 Z', b);
    epShape(g, 'M -6 -190 L 6 -190 L 6 -176 L -6 -176 Z', col(o.cork, 'butter'));
    if (o.label !== false) { epShape(g, 'M -18 -88 L 18 -88 L 18 -36 L -18 -36 Z', col(o.labelColour, 'white')); epStroke(g, 'M -12 -80 L 12 -80 M -12 -44 L 12 -44', { w: lw * 0.5, alpha: 0.4 }); }
    epStroke(g, 'M -14 -10 L -14 -30 M -14 -94 L -14 -110 Q -14 -122 -6 -130', { colour: C.white, w: lw * 1.1, alpha: 0.55 });
    return { top: { x: 0, y: -190 }, neck: { x: 0, y: -160 }, label: { x: 0, y: -62 } };
  }
  function notebookDraw(g, o, lw) {   // open on a small cradle, pages blank
    const cover = col(o.colour, 'sky');
    g.save(); const fill = setLine(g, { line: o.line || 'white', fill: o.cradleFill }, lw); epPoly(g, [[-46, 0], [46, 0], [34, -14], [-34, -14]], fill); g.restore();
    g.strokeStyle = C.black; g.lineWidth = lw;
    epShape(g, 'M -82 -12 L -79 -116 Q -40 -125 0 -112 Q 40 -125 79 -116 L 82 -12 Q 40 -20 0 -9 Q -40 -20 -82 -12 Z', cover);
    epShape(g, 'M -75 -17 L -73 -109 Q -37 -117 -2 -106 L -2 -14 Q -37 -24 -75 -17 Z', col(o.page, 'white'));
    epShape(g, 'M 75 -17 L 73 -109 Q 37 -117 2 -106 L 2 -14 Q 37 -24 75 -17 Z', col(o.page, 'white'));
    if (o.ruled !== false) { g.save(); g.strokeStyle = col(o.ruleColour, 'sky'); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.45; for (let i = 0; i < 6; i++) { const y = -94 + i * 13; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 66, y + 1); g.quadraticCurveTo(s * 34, y - 6, s * 8, y + 3); g.stroke(); } } g.restore(); }
    epStroke(g, 'M 0 -9 L 0 -112', { w: lw * 0.8 });
    epShape(g, 'M -2 -12 L 3 -12 L 4 12 L 0.5 7 L -3 12 Z', col(o.ribbon, 'tomato'));
    return { top: { x: 0, y: -116 }, pages: { x: 0, y: -62 } };
  }
  function mockTicketDraw(g, o, lw) {   // illustrative only: no names, no numbers, no codes
    const band = col(o.colour, 'sky'), paper = col(o.paper, 'white');
    const d = 'M -84 -36 L 30 -36 A 7 7 0 0 0 44 -36 L 84 -36 L 84 36 L 44 36 A 7 7 0 0 0 30 36 L -84 36 Z';
    epShape(g, d, paper);
    g.save(); g.clip(pth(d)); g.fillStyle = band; g.fillRect(-84, -36, 34, 72); g.restore(); epStroke(g, d, {});
    epStroke(g, 'M -50 -36 L -50 36', { w: lw * 0.7 });
    g.save(); g.strokeStyle = C.white; g.fillStyle = C.white; g.lineWidth = lw * 0.8; g.beginPath(); g.arc(-62, -12, 6, 0, TAU); g.fill(); g.beginPath(); g.moveTo(-80, 14); g.lineTo(-70, 0); g.lineTo(-64, 7); g.lineTo(-58, -2); g.lineTo(-52, 14); g.stroke(); g.restore();
    epStroke(g, 'M 37 -30 L 37 30', { w: lw * 0.6, dash: [3, 3] });
    g.save(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.6; for (const [x0, y0, x1] of [[-40, -16, 22], [-40, -2, 6], [-40, 12, 14], [48, -16, 76], [48, -2, 70]]) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y0); g.stroke(); } g.strokeRect(-40, 20, 18, 10); g.strokeRect(-18, 20, 18, 10); g.restore();
    return { stub: { x: 60, y: 0 }, centre: { x: 0, y: 0 } };
  }
  function emptySeatsDraw(g, o, lw) {   // two empty chairs turned to each other, a small table between, nothing on it
    const fill = col(o.colour, 'white'), rug = col(o.rug, 'sky');
    g.save(); g.globalAlpha *= 0.45; g.fillStyle = rug; g.beginPath(); g.ellipse(0, -2, 168, 14, 0, 0, TAU); g.fill(); g.restore();
    g.strokeStyle = C.black; g.lineWidth = lw;
    for (const s of [-1, 1]) {   // chair facing the middle: back on the outside
      g.save(); g.translate(s * 96, 0); g.scale(-s, 1);
      epPoly(g, [[-28, 0], [-23, 0], [-23, -84], [-28, -84]], fill); epPoly(g, [[22, 0], [27, 0], [27, -84], [22, -84]], fill);
      epPoly(g, [[-34, -84], [34, -84], [34, -94], [-34, -94]], fill);
      epPoly(g, [[-31, -94], [-25, -94], [-29, -186], [-35, -186]], fill);
      epPoly(g, [[-35, -182], [-25, -180], [-26, -136], [-34, -138]], fill);
      g.save(); g.lineWidth = lw * 0.7; g.beginPath(); g.moveTo(-23, -40); g.lineTo(22, -40); g.stroke(); g.restore();
      g.restore();
    }
    epPoly(g, [[-3, 0], [3, 0], [3, -100], [-3, -100]], fill); epPoly(g, [[-20, 0], [20, 0], [12, -6], [-12, -6]], fill);
    g.fillStyle = fill; g.beginPath(); g.ellipse(0, -102, 32, 6, 0, 0, TAU); g.fill(); g.stroke();
    return { label: { x: 0, y: -226 }, seats: [{ x: -96, y: -94 }, { x: 96, y: -94 }], table: { x: 0, y: -102 } };
  }
  function hobbyDraw(g, o, lw) {   // unused hobby supplies: a blank canvas on a mini easel, a paint tin, brushes, wool
    const ink = C.black; g.strokeStyle = ink; g.lineWidth = lw;
    epShape(g, 'M -70 0 L -46 -150 M -10 0 L -34 -150 M -40 -150 L -40 -166', null);
    epShape(g, 'M -88 -132 L 8 -132 L 8 -60 L -88 -60 Z', col(o.canvas, 'white'));
    epShape(g, 'M -92 -60 L 12 -60 L 12 -54 L -92 -54 Z', col(o.wood, 'butter'));
    epShape(g, 'M 6 0 L 92 0 L 92 -20 L 6 -20 Z', col(o.tin, 'black'));
    const pans = ['tomato', 'sky', 'tangerine', 'bottle', 'cream', 'black'];
    for (let i = 0; i < 6; i++) { const x = 12 + (i % 3) * 26, y = -18 + Math.floor(i / 3) * 9; epShape(g, `M ${x} ${y} L ${x + 20} ${y} L ${x + 20} ${y + 7} L ${x} ${y + 7} Z`, col(pans[i]), false); }
    epShape(g, 'M 6 -20 L 92 -20 L 104 -58 L 18 -58 Z', col(o.tin, 'black'));
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.5; g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(26, -50); g.lineTo(90, -50); g.stroke(); g.restore();
    for (const [x, rot, c] of [[100, -0.5, 'tomato'], [112, -0.38, 'bottle']]) { g.save(); g.translate(x, -4); g.rotate(rot); epShape(g, 'M -2 0 L 2 0 L 2.6 -52 L -2.6 -52 Z', col(c)); epShape(g, 'M -2.8 -52 L 2.8 -52 L 2.4 -60 L -2.4 -60 Z', C.white); epShape(g, 'M -2.4 -60 Q -4 -68 0 -76 Q 4 -68 2.4 -60 Z', col('black')); g.restore(); }
    g.fillStyle = col(o.wool, 'tomato'); g.beginPath(); g.arc(-58, -28, 26, 0, TAU); g.fill(); g.stroke();
    g.save(); g.beginPath(); g.arc(-58, -28, 26, 0, TAU); g.clip(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.6; for (let i = -3; i <= 3; i++) { g.beginPath(); g.ellipse(-58 + i * 6, -28, 8, 26, 0.5, 0, TAU); g.stroke(); } g.restore();
    for (const [a, l] of [[-1.05, 74], [-0.78, 70]]) { g.save(); g.translate(-58, -28); g.rotate(a); epShape(g, `M -2 ${-l / 2} L 2 ${-l / 2} L 2 ${l / 2} L 0 ${l / 2 + 6} L -2 ${l / 2} Z`, col('white')); g.beginPath(); g.arc(0, -l / 2 - 3, 4, 0, TAU); g.fillStyle = col('black'); g.fill(); g.restore(); }
    return { canvas: { x: -40, y: -96 }, top: { x: 0, y: -166 } };
  }
  const INVITE = {
    birthday: (g, lw, i) => { epShape(g, 'M -18 6 L 18 6 L 18 -8 L -18 -8 Z', col('white')); epStroke(g, 'M -18 -2 Q -12 -6 -6 -2 Q 0 2 6 -2 Q 12 -6 18 -2', { w: lw * 0.7 }); epShape(g, 'M -1.6 -8 L 1.6 -8 L 1.6 -18 L -1.6 -18 Z', col('sky')); epShape(g, 'M 0 -27 Q 4 -21 0 -19 Q -4 -21 0 -27 Z', col('tomato')); },
    dinner: (g, lw) => { g.beginPath(); g.arc(0, -4, 12, 0, TAU); g.fillStyle = C.white; g.fill(); g.stroke(); epStroke(g, 'M -22 -16 L -22 8 M -25 -16 L -25 -8 Q -22 -4 -19 -8 L -19 -16 M 22 -16 Q 26 -6 22 -2 L 22 8', { w: lw * 0.8 }); },
    tuesday: (g, lw) => { epShape(g, 'M -18 -16 L 18 -16 L 18 12 L -18 12 Z', col('white')); epShape(g, 'M -18 -16 L 18 -16 L 18 -9 L -18 -9 Z', col('sky')); g.save(); g.lineWidth = lw * 0.45; g.globalAlpha *= 0.6; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(-18 + i * 9, -9); g.lineTo(-18 + i * 9, 12); g.stroke(); } g.beginPath(); g.moveTo(-18, 1.5); g.lineTo(18, 1.5); g.stroke(); g.restore(); epShape(g, 'M -9 -9 L 0 -9 L 0 1.5 L -9 1.5 Z', col('tomato')); },
    wedding: (g, lw) => { g.lineWidth = lw * 1.3; g.beginPath(); g.arc(-6, -2, 9, 0, TAU); g.stroke(); g.beginPath(); g.arc(6, -2, 9, 0, TAU); g.stroke(); epStroke(g, 'M 0 -21 C -3 -26 -9 -23 -6 -18 L 0 -13 L 6 -18 C 9 -23 3 -26 0 -21 Z', { w: lw * 0.6 }); },
  };
  function invitationDraw(g, o, lw) {   // pictogram only, no words: kind birthday | dinner | tuesday | wedding
    const kind = INVITE[o.kind] ? o.kind : 'birthday', band = col(o.colour, { birthday: 'tangerine', dinner: 'bottle', tuesday: 'sky', wedding: 'tomato' }[kind]);
    g.strokeStyle = C.black; g.lineWidth = lw;
    epPoly(g, [[-60, -42], [60, -42], [60, 42], [-60, 42]], col(o.paper, 'white'));
    g.fillStyle = band; g.fillRect(-60, -42, 120, 10); epPoly(g, [[-60, -42], [60, -42], [60, 42], [-60, 42]], null);
    g.save(); g.translate(0, 8); INVITE[kind](g, lw); g.restore();
    g.save(); g.globalAlpha *= 0.4; g.lineWidth = lw * 0.5; g.beginPath(); g.moveTo(-40, 34); g.lineTo(40, 34); g.stroke(); g.restore();
    let st = null; if (o.stamp) { g.save(); g.translate(8, 2); st = stampDraw(g, Object.assign({ text: 'NOT TODAY', size: 13, angle: -8, t: o.t }, o.stamp === true ? {} : o.stamp), lw); g.restore(); }
    return { centre: { x: 0, y: 0 }, stamp: { x: 8, y: 2 } };
  }
  // ------------------------------------------------------------------ PILOT (00:00-00:45) props
  // the light switch for a close-up insert (00:17). origin = plate centre; s = 1 is a 120 × 190 px plate. on (default
  // true): the rocker's top half is pressed in; on:false: the bottom half. t = s since the click: 2 drawings of click
  // accent on ones (accent colour = the wall's line ink, default white). -> {toggle (the pressed half: the fingertip),
  // plate, top}
  function lightSwitchDraw(g, o, lw) {
    const on = o.on !== false, plate = col(o.colour, 'white'), W2 = 60, H2 = 95, rw = 25, rh = 46;
    g.strokeStyle = C.black; g.lineWidth = lw;
    g.fillStyle = plate; rr(g, -W2, -H2, 2 * W2, 2 * H2, 12); g.fill(); g.stroke();
    g.save(); g.globalAlpha *= 0.3; g.lineWidth = lw * 0.6; rr(g, -W2 + 9, -H2 + 9, 2 * W2 - 18, 2 * H2 - 18, 7); g.stroke(); g.restore();
    for (const y of [-H2 + 21, H2 - 21]) { g.beginPath(); g.arc(0, y, 6, 0, TAU); g.fillStyle = plate; g.fill(); g.stroke(); g.beginPath(); g.moveTo(-3.6, y); g.lineTo(3.6, y); g.stroke(); }
    g.fillStyle = plate; rr(g, -rw - 7, -rh - 7, 2 * rw + 14, 2 * rh + 14, 7); g.fill(); g.stroke();
    g.save(); rr(g, -rw - 7, -rh - 7, 2 * rw + 14, 2 * rh + 14, 7); shade(g, 0.1); g.restore();
    rr(g, -rw, -rh, 2 * rw, 2 * rh, 5); g.fillStyle = plate; g.fill(); g.stroke();
    g.save(); g.beginPath(); g.rect(-rw - 1, on ? -rh - 1 : 0, 2 * rw + 2, rh + 1); g.clip(); rr(g, -rw, -rh, 2 * rw, 2 * rh, 5); shade(g, 0.24); g.restore();
    g.beginPath(); g.moveTo(-rw, 0); g.lineTo(rw, 0); g.stroke();
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.9; g.lineWidth = lw * 1.2; const hy = on ? rh * 0.55 : -rh * 0.55; g.beginPath(); g.moveTo(-rw * 0.5, hy); g.lineTo(rw * 0.5, hy); g.stroke(); g.restore();
    const py = on ? -rh * 0.5 : rh * 0.5;
    if (o.t != null && o.t >= 0 && Math.floor(o.t * 24 + 1e-6) < 2) {   // click: short strokes off the pressed side
      g.save(); g.strokeStyle = col(o.accent, 'white'); g.lineWidth = lw * 1.3; g.lineCap = 'round';
      for (const sx of [-1, 1]) for (const a of [-0.5, 0, 0.5]) { const ux = Math.cos(a) * sx, uy = Math.sin(a) + (on ? -0.35 : 0.35); g.beginPath(); g.moveTo(sx * (W2 + 10) + ux * 2, py + uy * 8); g.lineTo(sx * (W2 + 30) + ux * 6, py + uy * 22); g.stroke(); }
      g.restore();
    }
    return { toggle: { x: 0, y: py }, plate: { x: 0, y: 0 }, top: { x: 0, y: -H2 } };
  }

  // three invitation cards (00:18-00:45, one on each question). Flat, no brands, no names; the only word is TUESDAY
  // (Lato Black). origin = card centre; s = 1 reads at 1080p. sx, sy, skew: the flutter (from cardPass).
  //   birthday  tangerine greeting card: bunting, a two-tier cake, three candles, confetti   (300 × 210)
  //   friday    cream dinner invitation: forest band, plate and cutlery, a week strip with F ringed   (280 × 240)
  //   tuesday   a plain calendar slip: perforated top, TUESDAY, empty ruled lines   (240 × 270)
  const CARD_SIZE = { birthday: [300, 210], friday: [280, 240], tuesday: [240, 270], wedding: [220, 160], moving: [300, 210], favour: [300, 200], voucher: [300, 165] };
  function inviteCardDraw(g, o, lw) {
    const kind = CARD_SIZE[o.kind] ? o.kind : 'birthday', [cw, ch] = CARD_SIZE[kind], ink = C.black;
    g.save();
    if (o.sx != null || o.sy != null) g.scale(o.sx == null ? 1 : o.sx, o.sy == null ? 1 : o.sy);
    if (o.skew) g.transform(1, o.skew, 0, 1, 0, 0);
    g.strokeStyle = ink; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    const extra = inviteFace(g, kind, o, lw);
    g.restore();
    return Object.assign({ centre: { x: 0, y: 0 }, w: cw, h: ch }, extra);
  }
  // the card's front face, origin = card centre. words: false = wordless (rev 2): friday keeps the week as seven
  // empty cells with the fifth ringed; tuesday shows the week as seven squares with the second filled.
  function inviteFace(g, kind, o, lw) {
    const [cw, ch] = CARD_SIZE[kind], w = cw / 2, h = ch / 2;
    const r = rng(611 + (o.seed || 0) + kind.length);
    if (kind === 'birthday') {
      g.fillStyle = col(o.colour, 'tangerine'); rr(g, -w, -h, cw, ch, 6); g.fill(); g.stroke();
      // bunting
      const by = x => -h + 24 + 11 * (1 - (x / (w - 18)) ** 2);
      g.beginPath(); for (let x = -w + 18; x <= w - 18; x += 4) { const y = by(x); x === -w + 18 ? g.moveTo(x, y) : g.lineTo(x, y); } g.lineWidth = lw * 0.8; g.stroke(); g.lineWidth = lw;
      const pc = ['cream', 'bottle', 'white', 'sky'];
      for (let i = 0; i < 7; i++) { const x = -w + 44 + i * (cw - 88) / 6, y = by(x); epPoly(g, [[x - 12, y], [x + 12, y], [x, y + 20]], col(pc[i % pc.length])); }
      // cake: plate, two tiers with icing, candles and flames
      g.lineWidth = lw; g.fillStyle = col('white'); g.beginPath(); g.ellipse(0, h - 30, 86, 8, 0, 0, TAU); g.fill(); g.stroke();
      epPoly(g, [[-66, h - 32], [66, h - 32], [66, h - 76], [-66, h - 76]], col('cream'));
      epPoly(g, [[-44, h - 76], [44, h - 76], [44, h - 106], [-44, h - 106]], col('white'));
      const drip = (x0, x1, y) => { g.beginPath(); g.moveTo(x0, y); for (let x = x0; x < x1 - 1; x += 16) { g.quadraticCurveTo(x + 8, y + 13, Math.min(x + 16, x1), y); } g.stroke(); };
      g.save(); g.lineWidth = lw * 0.8; drip(-66, 66, h - 64); drip(-44, 44, h - 94); g.restore();
      for (const x of [-22, 0, 22]) { epPoly(g, [[x - 3.5, h - 106], [x + 3.5, h - 106], [x + 3.5, h - 126], [x - 3.5, h - 126]], col('sky')); epShape(g, `M ${x} ${h - 142} Q ${x + 6.5} ${h - 133} ${x} ${h - 129} Q ${x - 6.5} ${h - 133} ${x} ${h - 142} Z`, col('butter')); }
      // confetti
      const cc = ['cream', 'white', 'bottle', 'sky'];
      for (let i = 0; i < 16; i++) { const x = -w + 16 + r() * (cw - 32), y = -h + 64 + r() * (ch - 100); if (Math.abs(x) < 100 && y > -h + 70) continue; g.save(); g.translate(x, y); g.rotate(r() * TAU); g.fillStyle = col(cc[i % cc.length]); g.fillRect(-5, -2, 10, 4); g.restore(); }
    } else if (kind === 'friday') {
      g.fillStyle = col(o.colour, 'cream'); rr(g, -w, -h, cw, ch, 6); g.fill(); g.stroke();
      g.save(); rr(g, -w, -h, cw, ch, 6); g.clip(); g.fillStyle = col(o.band, 'bottle'); g.fillRect(-w, -h, cw, 34); g.restore();
      g.beginPath(); g.moveTo(-w, -h + 34); g.lineTo(w, -h + 34); g.stroke(); rr(g, -w, -h, cw, ch, 6); g.stroke();
      // plate, fork, knife
      const py = -h + 92;
      g.fillStyle = col('white'); g.beginPath(); g.arc(0, py, 44, 0, TAU); g.fill(); g.stroke();
      g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.7; g.beginPath(); g.arc(0, py, 30, 0, TAU); g.stroke(); g.restore();
      g.lineWidth = lw * 1.1;
      g.beginPath(); g.moveTo(-70, py - 38); g.lineTo(-70, py - 14); for (const dx of [-6, 6]) { g.moveTo(-70 + dx, py - 38); g.lineTo(-70 + dx, py - 18); } g.moveTo(-76, py - 18); g.quadraticCurveTo(-70, py - 8, -64, py - 18); g.moveTo(-70, py - 12); g.lineTo(-70, py + 40); g.stroke();
      g.beginPath(); g.moveTo(70, py + 40); g.lineTo(70, py - 38); g.quadraticCurveTo(79, py - 22, 74, py - 2); g.lineTo(70, py - 2); g.stroke();
      g.lineWidth = lw;
      // the week: M T W T F S S, Friday ringed
      const cw7 = 30, sx0 = -cw7 * 3.5, sy = h - 58;
      g.save(); g.lineWidth = lw * 0.7; g.globalAlpha *= 0.55; for (let i = 0; i <= 7; i++) { g.beginPath(); g.moveTo(sx0 + i * cw7, sy); g.lineTo(sx0 + i * cw7, sy + 34); g.stroke(); } g.beginPath(); g.moveTo(sx0, sy); g.lineTo(-sx0, sy); g.moveTo(sx0, sy + 34); g.lineTo(-sx0, sy + 34); g.stroke(); g.restore();
      if (o.words !== false) 'MTWTFSS'.split('').forEach((c, i) => sign(g, c, sx0 + (i + 0.5) * cw7, sy + 24, 18, { align: 'center', colour: 'bottle', spacing: 0 }));
      g.save(); g.strokeStyle = col(o.ring, 'tomato'); g.lineWidth = 3.6; g.beginPath(); g.ellipse(sx0 + 4.5 * cw7, sy + 17, 16, 22, -0.16, -0.4, TAU + 0.15); g.stroke(); g.restore();
    } else if (kind === 'wedding') {   // episode §7: tiny, wordless: two linked rings, a bow, a scalloped border
      g.fillStyle = col(o.colour, 'cream'); rr(g, -w, -h, cw, ch, 5); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; g.globalAlpha *= 0.6; g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU, ex = Math.cos(a) * (w - 14), ey = Math.sin(a) * (h - 14), rb = 1 + 0.03 * Math.cos(a * 16); i ? g.lineTo(ex * rb, ey * rb) : g.moveTo(ex * rb, ey * rb); } g.closePath(); g.stroke(); g.restore();
      g.save(); g.strokeStyle = C.black; g.lineWidth = lw * 3.2; for (const dx of [-16, 16]) { g.beginPath(); g.arc(dx, -10, 26, 0, TAU); g.stroke(); } g.strokeStyle = col(o.ring, 'butter'); g.lineWidth = lw * 1.6; for (const dx of [-16, 16]) { g.beginPath(); g.arc(dx, -10, 26, 0, TAU); g.stroke(); } g.restore();
      g.save(); g.translate(0, 38); for (const sx of [-1, 1]) epShape(g, `M 0 0 Q ${sx * 22} -14 ${sx * 26} 0 Q ${sx * 22} 12 0 0 Z`, col(o.bow, 'sky')); g.fillStyle = col(o.bow, 'sky'); g.beginPath(); g.arc(0, 0, 5, 0, TAU); g.fill(); g.stroke(); g.restore();
    } else if (kind === 'moving') {   // §12: wordless moving day: a taped box (this way up), a date tab, a signature line
      const next = o.when === 'nextMonth', tx = w - 96, ty = -h - 30;
      rr(g, tx, ty, 74, 46, 6); g.fillStyle = next ? LAV.pale : col('white'); g.fill(); g.stroke();   // the date tab, behind the card
      if (next) { g.save(); g.strokeStyle = LAV.deep; g.lineWidth = lw * 0.7; for (let c2 = 0; c2 <= 5; c2++) seg(g, tx + 9 + c2 * 11.2, ty + 7, tx + 9 + c2 * 11.2, ty + 29); for (let r2 = 0; r2 <= 3; r2++) seg(g, tx + 9, ty + 7 + r2 * 7.3, tx + 65, ty + 7 + r2 * 7.3); g.restore(); }
      else { g.save(); g.beginPath(); g.rect(tx + 4, ty + 4, 66, 26); g.clip(); g.fillStyle = col('butter'); g.beginPath(); g.arc(tx + 46, ty + 27, 10, 0, TAU); g.fill(); g.stroke(); g.restore(); g.save(); g.lineWidth = lw * 0.8; seg(g, tx + 8, ty + 27, tx + 66, ty + 27); g.restore(); }
      g.fillStyle = col(o.colour, 'white'); rr(g, -w, -h, cw, ch, 6); g.fill(); g.stroke();
      // the box: front, side and top, cream; burnt tape over the top and down the front; an up-arrow pair on the front
      const bx0 = -78, bx1 = 34, by0 = -48, by1 = 46, dx2 = 34, dy2 = -22, box = col(o.box, 'cream'), tape = col(o.tape, 'tangerine');
      epPoly(g, [[bx1, by1], [bx1 + dx2, by1 + dy2], [bx1 + dx2, by0 + dy2], [bx1, by0]], box); g.save(); g.globalAlpha *= 0.14; epPoly(g, [[bx1, by1], [bx1 + dx2, by1 + dy2], [bx1 + dx2, by0 + dy2], [bx1, by0]], C.black, false); g.restore();
      epPoly(g, [[bx0, by0], [bx1, by0], [bx1 + dx2, by0 + dy2], [bx0 + dx2, by0 + dy2]], box);
      epPoly(g, [[bx0, by1], [bx1, by1], [bx1, by0], [bx0, by0]], box);
      const mx = (bx0 + bx1) / 2; epPoly(g, [[mx - 9, by0], [mx + 9, by0], [mx + 9 + dx2, by0 + dy2], [mx - 9 + dx2, by0 + dy2]], tape); epPoly(g, [[mx - 9, by0], [mx + 9, by0], [mx + 9, by0 + 30], [mx - 9, by0 + 30]], tape);
      g.save(); g.lineWidth = lw * 1.1; for (const ax of [-62, -50]) { g.beginPath(); g.moveTo(ax, by1 - 10); g.lineTo(ax, by1 - 36); g.moveTo(ax - 5, by1 - 30); g.lineTo(ax, by1 - 36); g.lineTo(ax + 5, by1 - 30); g.stroke(); } seg(g, -67, by1 - 6, -45, by1 - 6); g.restore();
      // sign here
      g.save(); g.lineWidth = lw * 0.9; seg(g, -70, h - 24, w - 30, h - 24); g.restore();
      epPoly(g, [[-104, h - 28], [-92, h - 34], [-80, h - 28], [-92, h - 16]], col('sky'));
      const sg = Math.max(0, Math.min(1, +o.signed || 0));
      if (sg > 0) {   // the signature: a seeded loop-and-flourish squiggle, drawn on to sg
        const rs = rng(4711 + (o.seed || 0)), pts = []; let x = -60;
        for (let i = 0; i < 28; i++) { x += 6 + rs() * 2.4; pts.push([x, h - 36 + Math.sin(i * 1.25) * (8 + rs() * 7) - (i % 7 === 0 ? 9 : 0)]); }
        const m = Math.max(2, Math.round(sg * pts.length)); g.save(); g.lineWidth = lw * 1.1; g.strokeStyle = col(o.ink, 'black'); g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < m; i++) { const [ax, ay] = pts[i - 1], [bx, by] = pts[i]; g.quadraticCurveTo(ax, ay, (ax + bx) / 2, (ay + by) / 2); } g.stroke(); g.restore();
        const e = pts[m - 1]; return { pen: { x: e[0], y: e[1] }, tab: { x: tx + 37, y: ty + 18 } };
      }
      return { pen: { x: -60, y: h - 36 }, tab: { x: tx + 37, y: ty + 18 } };
    } else if (kind === 'favour') {   // §14: a favour asked: two clasped hands and a small heart
      g.fillStyle = col(o.colour, 'cream'); rr(g, -w, -h, cw, ch, 6); g.fill(); g.stroke();
      // a handshake from the side: two sleeves (sky, bottle), the far hand under, the near hand's fingers curling over it, the far thumb on top
      g.save(); g.translate(0, 16); const skin = col(o.skin, 'blush');
      for (const [sx, c2] of [[-1, 'sky'], [1, 'bottle']]) { g.save(); g.scale(sx, 1); epPoly(g, [[134, 18], [84, -4], [76, 42], [124, 64]], col(c2)); g.save(); g.lineWidth = lw * 0.8; seg(g, 92, 0, 86, 40); g.restore(); g.restore(); }
      epShape(g, 'M -80 0 L -20 -8 Q 14 -12 26 0 L 26 12 L -78 40 Z', skin);
      epShape(g, 'M 80 0 L 22 -10 Q -8 -14 -30 -4 Q -46 4 -40 14 Q -34 22 -24 18 Q -20 28 -10 25 Q -4 33 6 29 Q 12 35 22 29 L 78 40 Z', skin);
      g.save(); g.lineWidth = lw * 0.8; seg(g, -24, 18, -20, 8); seg(g, -10, 25, -6, 14); seg(g, 6, 29, 8, 18); g.restore();
      epShape(g, 'M -34 -3 Q -26 -22 -2 -20 Q 8 -17 1 -10 L -18 -3 Z', skin);
      g.restore();
      g.save(); g.translate(0, -44); epShape(g, 'M 0 14 Q -26 -4 -14 -16 Q -4 -24 0 -12 Q 4 -24 14 -16 Q 26 -4 0 14 Z', col('tomato')); g.restore();
    } else if (kind === 'voucher') {   // a voucher, cream (salmon is café-only): a stub, a cake slice and a cup
      g.fillStyle = col(o.colour, 'cream'); rr(g, -w, -h, cw, ch, 6); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.8; g.setLineDash([6, 6]); seg(g, -w + 74, -h + 8, -w + 74, h - 8); g.restore();
      for (const sy of [-1, 1]) { g.save(); g.fillStyle = C.black; g.globalAlpha *= 0.12; g.beginPath(); g.arc(-w + 74, sy * h, 9, 0, TAU); g.fill(); g.restore(); }
      g.save(); g.translate(-w + 37, 0); g.strokeStyle = C.black; g.lineWidth = lw * 0.9; for (const dy of [-30, 0, 30]) { g.beginPath(); g.arc(0, dy, 7, 0, TAU); g.stroke(); } g.restore();
      epPoly(g, [[-20, 34], [52, 34], [52, -4], [-20, 22]], col('white')); epPoly(g, [[-20, 22], [52, -4], [52, -16], [-20, 12]], col('cream'));
      g.save(); g.strokeStyle = col('tomato'); g.lineWidth = lw * 1.6; g.beginPath(); g.moveTo(-14, 16); g.lineTo(48, -8); g.stroke(); g.restore();
      g.fillStyle = col('tomato'); g.beginPath(); g.arc(40, -22, 7, 0, TAU); g.fill(); g.stroke();
      epShape(g, 'M 76 -6 L 116 -6 L 112 30 Q 96 38 80 30 Z', col('sky')); g.beginPath(); g.ellipse(120, 8, 8, 10, 0, -1.5, 1.5); g.stroke();
      g.save(); g.lineWidth = lw * 0.9; g.globalAlpha *= 0.6; for (const sx of [88, 102]) { g.beginPath(); g.moveTo(sx, -12); g.bezierCurveTo(sx + 6, -20, sx - 6, -26, sx, -34); g.stroke(); } g.restore();
    } else {
      g.fillStyle = col(o.colour, 'white'); rr(g, -w, -h, cw, ch, 4); g.fill(); g.stroke();
      g.save(); rr(g, -w, -h, cw, ch, 4); g.clip(); g.beginPath(); g.rect(-w, -h, cw, 30); shade(g, 0.08); g.restore();
      for (const x of [-56, 56]) { g.beginPath(); g.arc(x, -h + 15, 6.5, 0, TAU); g.fillStyle = col(o.field, 'sky'); g.fill(); g.stroke(); }
      g.save(); g.lineWidth = lw * 0.8; g.setLineDash([5, 5]); g.beginPath(); g.moveTo(-w + 6, -h + 30); g.lineTo(w - 6, -h + 30); g.stroke(); g.restore();
      if (o.words !== false) sign(g, 'TUESDAY', 0, -h + 92, 34, { align: 'center', colour: 'bottle', spacing: 34 * 0.08 });
      else { const q = 24, gp = 5, x0 = -(7 * q + 6 * gp) / 2, y0 = -h + 56; for (let i = 0; i < 7; i++) { g.beginPath(); g.roundRect(x0 + i * (q + gp), y0, q, q, 3); g.fillStyle = i === 1 ? col(o.mark, 'tomato') : col(o.colour, 'white'); g.fill(); g.save(); g.lineWidth = lw * (i === 1 ? 1 : 0.7); g.stroke(); g.restore(); } }
      g.save(); g.strokeStyle = col('sky'); g.globalAlpha *= 0.55; g.lineWidth = lw * 0.8; for (let i = 0; i < 4; i++) { const y = -h + 136 + i * 30; g.beginPath(); g.moveTo(-w + 28, y); g.lineTo(w - 28, y); g.stroke(); } g.restore();
    }
  }

  // the pass-by hook: where a card is at t (s since it enters). It slides x0 -> x1 over dur, slowing through the middle
  // (hold 0-0.95) while the line lands; it leans into the move (tilt, deg) and flutters with its airspeed (flutter 0-1,
  // hz). On twos (12 fps) by default; ones: true puts the whole pass on 1s; flutterOnes: true only the flutter.
  // -> {x, y, rot (rad), sx, sy, skew, on (inside 0..dur), u}. Draw: POPW.inviteCard(g, p.x, p.y, s, {kind, pose: p}).
  function cardPass(t, o) {
    o = o || {}; t = t || 0;
    const fs = o.ones ? 24 : 12, ff = o.ones || o.flutterOnes ? 24 : fs;
    const ts = Math.floor(t * fs + 1e-6) / fs, tf = Math.floor(t * ff + 1e-6) / ff;
    const dur = o.dur || 2, x0 = o.x0 == null ? -200 : o.x0, x1 = o.x1 == null ? 2120 : o.x1, y0 = o.y == null ? 500 : o.y;
    const hold = Math.max(0, Math.min(0.95, o.hold == null ? 0.7 : o.hold)), dir = x1 >= x0 ? 1 : -1;
    const u = Math.max(0, Math.min(1, ts / dur)), v = 2 * u - 1;
    const pos = (1 - hold) * v + hold * v * v * v, lean = hold ? v * v : 1;   // 0 mid-frame (slowest), 1 at the edges
    const fl = (o.flutter == null ? 1 : +o.flutter) * (0.35 + 0.65 * lean), ph = TAU * (o.hz || 2.2) * tf + (o.seed || 0) * 1.7;
    const deg = (o.angle || 0) + dir * (o.tilt == null ? 8 : o.tilt) * (hold ? v : 0) + fl * 4.5 * Math.sin(ph);   // nose up coming in, down going out
    return { x: (x0 + x1) / 2 + (x1 - x0) / 2 * pos, y: y0 - (o.arc == null ? 24 : o.arc) * (1 - v * v) + fl * 7 * Math.sin(ph * 0.5 + 0.7),
      rot: deg * Math.PI / 180, sx: 1 - fl * 0.16 * (0.5 + 0.5 * Math.sin(ph + 1.3)), sy: 1, skew: fl * 0.05 * Math.sin(ph + 2.1), on: t >= 0 && t <= dur, u };
  }

  // ------------------------------------------------------------------ POP-UP CARDS (pilot revision 2)
  // Each card pops open into its occasion. Seen square-on and a little from above: depth runs up the screen by
  // POP_K.ky and right by POP_K.kx per px. open 0 = the closed card exactly as inviteCard draws it (wordless face, same
  // origin = card centre, same size at the same s), so a card can pass with cardPass and then pop where it stops.
  // Opening on 2s (open .18 .38 .58: the panel swings), the pop on 1s (1.14 stretch, .95 squash, 1), folding flat on 2s.
  // popOpen(t, {fold}) gives that sequence from a clock; every pop prop also takes {drawing} (an index into it) or {open}.
  const POP_K = { kx: 0.1, ky: 0.36 };
  const POP_SEQ = [[0, 2], [0.18, 2], [0.38, 2], [0.58, 2], [1.14, 1], [0.95, 1], [1, 1]];   // [open, frames at 24 fps]
  const FOLD_SEQ = [[0.7, 2], [0.42, 2], [0.2, 2], [0, 2]];
  const POP_AT = 8 / 24;   // the pop drawing starts here (s after the card starts to open)
  function popOpen(t, o) {
    o = o || {}; t = t || 0;
    if (t < 0) return { open: 0, drawing: -1, ones: false, pop: -1, phase: 'closed', done: false };
    const pop = t >= POP_AT ? t - POP_AT : -1;
    if (o.fold != null && t >= o.fold) {
      const ff = Math.floor((t - o.fold) * 24 + 1e-6); let acc = 0;
      for (let i = 0; i < FOLD_SEQ.length; i++) { acc += FOLD_SEQ[i][1]; if (ff < acc) return { open: FOLD_SEQ[i][0], drawing: POP_SEQ.length + i, ones: false, pop, phase: 'fold', done: false }; }
      return { open: 0, drawing: POP_SEQ.length + FOLD_SEQ.length - 1, ones: false, pop, phase: 'flat', done: true };
    }
    const f = Math.floor(t * 24 + 1e-6); let acc = 0;
    for (let i = 0; i < POP_SEQ.length; i++) { acc += POP_SEQ[i][1]; if (f < acc || i === POP_SEQ.length - 1) return { open: POP_SEQ[i][0], drawing: i, ones: POP_SEQ[i][1] === 1, pop, phase: i < 4 ? 'opening' : i < 6 ? 'pop' : 'open', done: false }; }
  }
  const popAmount = o => o.drawing != null ? (POP_SEQ.concat(FOLD_SEQ)[Math.max(0, Math.min(POP_SEQ.length + FOLD_SEQ.length - 1, o.drawing | 0))][0]) : Math.max(0, +o.open || 0);
  // the opening angle (2s) and the rise of the pop-up pieces (1s, > 1 = stretched on the pop drawing)
  const popPhi = open => Math.PI / 2 * Math.max(0, Math.min(1, open / 0.6));
  const popRise = open => Math.max(0, (open - 0.45) / 0.55);
  // stand a flat cut-out at (x, y) on screen, rising: r = height scale (squash/stretch keeps its area)
  function cutout(g, x, y, r, fn) {
    if (r <= 0.02) return;
    const sx = r > 1 ? 1 / Math.sqrt(r) : r < 1 && r > 0.85 ? 1 + (1 - r) * 0.6 : 1;
    g.save(); g.translate(x, y); g.scale(sx, r); fn(); g.restore();
  }

  // a pop prop takes a cardPass pose like inviteCard (pose: p merges rot, sx, sy, skew; anchors ignore sx/sy/skew)
  const popProp = fn => (g, x, y, s, o) => {
    const p = o && o.pose;
    return prop(g, x, y, s, p ? Object.assign({}, o, { rot: (o.rot || 0) + p.rot, sx: p.sx, sy: p.sy, skew: p.skew }) : o, (g, o, lw) => {
      g.save(); if (o.sx != null || o.sy != null) g.scale(o.sx == null ? 1 : o.sx, o.sy == null ? 1 : o.sy); if (o.skew) g.transform(1, o.skew, 0, 1, 0, 0);
      const a = fn(g, o, lw); g.restore(); return a;
    });
  };

  // ---- birthday: the cover swings down into a floor; bunting, the cake and two party hats pop up; a confetti puff
  // 300 × 210 at s = 1 (inviteCard birthday). Open, the party stands on the hinge line (the closed card's bottom
  // edge, y = +105): bunting poles 150 tall, the floor runs 76 px down-screen from the hinge.
  // pop = s since the pop drawing (popOpen().pop) drives the confetti; confetti: false for none.
  function birthdayPopDraw(g, o, lw) {
    const [W, H] = CARD_SIZE.birthday, hw = W / 2, hy = H / 2, open = popAmount(o), phi = popPhi(open), rise = popRise(open);
    const s = Math.sin(phi), c = Math.cos(phi), d = c - POP_K.ky * s, ink = C.black, orange = col(o.colour, 'tangerine');
    g.strokeStyle = ink; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    const onCover = (u, v) => [u - v * POP_K.kx * s, hy - v * c + v * POP_K.ky * s];   // a point v px from the hinge along the cover
    const coverM = () => g.transform(1, 0, POP_K.kx * s, d, -hy * POP_K.kx * s, hy + hy * (POP_K.ky * s - c));
    const back = () => {   // the back panel's inside: cream, a thin inner rule, a few printed dots
      g.fillStyle = col('cream'); rr(g, -hw, -hy, W, H, 6); g.fill(); g.stroke();
      g.save(); g.globalAlpha *= 0.35; g.lineWidth = lw * 0.6; rr(g, -hw + 10, -hy + 10, W - 20, H - 20, 4); g.stroke(); g.restore();
      const r = rng(733); for (let i = 0; i < 9; i++) { g.fillStyle = col(['sky', 'tangerine', 'bottle'][i % 3]); g.beginPath(); g.arc(-hw + 24 + r() * (W - 48), -hy + 22 + r() * (H * 0.55), 3, 0, TAU); g.fill(); }
    };
    const coverInside = () => { g.save(); coverM(); g.fillStyle = col('cream'); rr(g, -hw, -hy, W, H, 6); g.fill(); g.stroke(); g.save(); g.globalAlpha *= 0.35; g.lineWidth = lw * 0.6; rr(g, -hw + 10, -hy + 10, W - 20, H - 20, 4); g.stroke(); g.restore(); g.restore(); };
    const coverOutside = () => { g.save(); coverM(); inviteFace(g, 'birthday', Object.assign({}, o, { colour: o.colour }), lw); g.restore(); };
    const out = { hinge: { x: 0, y: hy }, centre: { x: 0, y: 0 }, w: W, h: H };
    if (d > 0) {   // cover still facing us: the back panel shows above it as it drops
      if (phi > 0.01) back();
      if (rise > 0) layers();
      coverOutside();
    } else { coverInside(); back(); layers(); }
    function layers() {
      // bunting: two poles and a sagging string, 38 px in front of the back panel
      const [bx, by] = onCover(0, 38), ph = 150;
      cutout(g, bx, by, rise, () => {
        for (const x of [-hw + 22, hw - 22]) { epPoly(g, [[x - 3, 0], [x + 3, 0], [x + 3, -ph], [x - 3, -ph]], col('bottle')); g.beginPath(); g.arc(x, -ph - 4, 5, 0, TAU); g.fillStyle = col('white'); g.fill(); g.stroke(); }
        const sy = x => -ph + 8 + 26 * (1 - (x / (hw - 22)) ** 2);
        g.beginPath(); for (let x = -hw + 22; x <= hw - 22; x += 4) { x === -hw + 22 ? g.moveTo(x, sy(x)) : g.lineTo(x, sy(x)); } g.save(); g.lineWidth = lw * 0.8; g.stroke(); g.restore();
        const pc = ['bottle', 'white', 'sky', 'tangerine'];
        for (let i = 0; i < 8; i++) { const x = -hw + 44 + i * (W - 88) / 7, y = sy(x); epPoly(g, [[x - 11, y], [x + 11, y], [x, y + 20]], col(pc[i % pc.length])); }
      });
      // the cake: a stand, an orange tier and a white one, three candles
      const [cx, cy] = onCover(0, 92);
      cutout(g, cx, cy, rise, () => {
        epPoly(g, [[-14, 0], [14, 0], [8, -10], [-8, -10]], col('white')); epPoly(g, [[-62, -10], [62, -10], [62, -16], [-62, -16]], col('white'));
        epPoly(g, [[-52, -16], [52, -16], [52, -54], [-52, -54]], orange);
        epPoly(g, [[-34, -54], [34, -54], [34, -80], [-34, -80]], col('white'));
        const drip = (x0, x1, y, colr) => { g.beginPath(); g.moveTo(x0, y); for (let x = x0; x < x1 - 1; x += 13) g.quadraticCurveTo(x + 6.5, y + 10, Math.min(x + 13, x1), y); g.lineTo(x1, y - 4); g.lineTo(x0, y - 4); g.closePath(); g.fillStyle = colr; g.fill(); g.stroke(); };
        drip(-52, 52, -50, col('white')); drip(-34, 34, -76, orange);
        for (const x of [-18, 0, 18]) { epPoly(g, [[x - 3, -80], [x + 3, -80], [x + 3, -98], [x - 3, -98]], col('sky')); epShape(g, `M ${x} ${-113} Q ${x + 6} ${-105} ${x} ${-101} Q ${x - 6} ${-105} ${x} ${-113} Z`, col('butter')); }
      });
      out.cake = { x: cx, y: cy - 113 * Math.max(rise, 0) }; out.party = { x: cx, y: cy - 50 * Math.max(rise, 0) };
      // party hats: two cones near the front edge
      for (const [u, v, tilt, body, stripe] of [[-0.31 * W, 150, -0.14, 'bottle', 'white'], [0.3 * W, 160, 0.18, 'sky', 'white']]) {
        const [hx, hyy] = onCover(u, v);
        cutout(g, hx, hyy, rise, () => {
          g.rotate(tilt); const cone = [[-20, 0], [20, 0], [0, -54]];
          epPoly(g, cone, col(body));
          g.save(); g.beginPath(); g.moveTo(-20, 0); g.lineTo(20, 0); g.lineTo(0, -54); g.closePath(); g.clip(); g.strokeStyle = col(stripe); g.lineWidth = 5; for (const y of [-12, -28, -44]) { g.beginPath(); g.moveTo(-24, y + 6); g.lineTo(24, y - 6); g.stroke(); } g.restore();
          epPoly(g, cone, null); g.beginPath(); g.arc(0, -57, 6, 0, TAU); g.fillStyle = col('white'); g.fill(); g.stroke();
        });
      }
    }
    // the confetti puff: a ring of puffs on the pop's first two drawings, then the bits fly up and fall (on 1s for the
    // pop's three drawings, then on 2s)
    const pop = o.pop == null ? -1 : +o.pop;
    if (o.confetti !== false && pop >= 0 && rise > 0) {
      const tq = pop < 3 / 24 ? Math.floor(pop * 24 + 1e-6) / 24 : Math.floor(pop * 12 + 1e-6) / 12;
      const [ox, oy0] = onCover(0, 38), oy = oy0 - 158 * Math.min(rise, 1);   // just above the bunting's middle
      out.puff = { x: ox, y: oy };
      if (tq < 2 / 24) { const k = tq * 24, rad = 30 + k * 26; g.save(); g.fillStyle = col(o.puff, 'white'); g.lineWidth = lw * 0.8; for (let i = 0; i < 7; i++) { const a = -Math.PI * (0.06 + 0.88 * i / 6); g.beginPath(); g.arc(ox + Math.cos(a) * rad, oy + Math.sin(a) * rad * 0.75, 12 - k * 4, 0, TAU); g.fill(); g.stroke(); } g.restore(); }
      const r = rng(4242 + (o.seed || 0)), cc = ['bottle', 'sky', 'tangerine', 'tomato'];
      for (let i = 0; i < 28; i++) {
        const a = -Math.PI * (0.1 + 0.8 * r()), v = 260 + r() * 260, life = 0.8 + r() * 0.6, spin = (r() - 0.5) * 16, sz = 4 + r() * 4, kind = r() < 0.6;
        if (tq > life) continue;
        const x = ox + Math.cos(a) * v * tq, y = oy + Math.sin(a) * v * tq + 0.5 * 900 * tq * tq;
        if (y > hy + 40) continue;
        g.save(); g.translate(x, y); g.rotate(spin * tq + i); g.fillStyle = col(cc[i % cc.length]);
        if (kind) g.fillRect(-sz, -sz * 0.4, sz * 2, sz * 0.8); else { g.beginPath(); g.arc(0, 0, sz * 0.55, 0, TAU); g.fill(); }
        g.restore();
      }
    }
    out.floor = { x: onCover(0, H)[0], y: onCover(0, H)[1] };
    out.top = { x: 0, y: rise > 0 ? onCover(0, 38)[1] - 154 * rise : -hy };
    return out;
  }

  // ---- friday: the card tips back into a tabletop (its face turns into the cloth: forest hem, two plates), then on
  // the pop the candle stands up, the cloth drops over the front edge and the legs unfold. One piece: move x to slide
  // it (Sam's fingertip on edgeL / edgeR); skid -1..1 trails the legs and the flame behind a slide.
  // 280 × 240 at s = 1 (inviteCard friday, wordless). Open: tabletop 280 wide, 86 deep on screen, front edge on the
  // hinge line (y = +120), legs 96 down from it.
  function dinnerPopDraw(g, o, lw) {
    const [W, H] = CARD_SIZE.friday, hw = W / 2, hy = H / 2, open = popAmount(o), phi = popPhi(open), rise = popRise(open);
    const s = Math.sin(phi), c = Math.cos(phi), d = c + POP_K.ky * s, ink = C.black, skid = Math.max(-1, Math.min(1, +o.skid || 0));
    g.strokeStyle = ink; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    const onTop = (u, v) => [u + v * POP_K.kx * s, hy - v * c - v * POP_K.ky * s];   // v px from the front edge, back along the top
    const topM = () => g.transform(1, 0, -POP_K.kx * s, d, hy * POP_K.kx * s, hy - hy * d);
    const legL = 96 * Math.min(rise, 1.15), legs = () => {   // the front pair (the back pair stays behind the drape)
      if (legL <= 1) return;
      for (const sx of [-1, 1]) {
        const [lx, ly] = onTop(sx * (hw - 26), 0);
        const fx = lx - skid * 22, fy = ly + legL;
        g.beginPath(); g.moveTo(lx - 5, ly); g.lineTo(lx + 5, ly); g.lineTo(fx + 4, fy); g.lineTo(fx - 4, fy); g.closePath(); g.fillStyle = col('bottle'); g.fill(); g.stroke();
        g.beginPath(); g.ellipse(fx, fy, 8, 3, 0, 0, TAU); g.fillStyle = col('bottle'); g.fill(); g.stroke();
      }
    };
    const cloth = () => {   // the top face as a tablecloth (face coords: y -hy = the far edge)
      g.fillStyle = col('cream'); rr(g, -hw, -hy, W, H, 6); g.fill(); g.stroke();
      g.save(); rr(g, -hw, -hy, W, H, 6); g.clip(); g.fillStyle = col(o.band, 'bottle'); g.fillRect(-hw, -hy, W, 34); g.restore();
      g.beginPath(); g.moveTo(-hw, -hy + 34); g.lineTo(hw, -hy + 34); g.stroke(); rr(g, -hw, -hy, W, H, 6); g.stroke();
      for (const sx of [-1, 1]) {
        const px = sx * 74, py = 22;
        g.fillStyle = col('white'); g.beginPath(); g.arc(px, py, 46, 0, TAU); g.fill(); g.stroke();
        g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.7; g.beginPath(); g.arc(px, py, 31, 0, TAU); g.stroke(); g.restore();
        g.save(); g.lineWidth = lw * 1.1; const fx = px + sx * 58; g.beginPath(); g.moveTo(fx, py - 34); g.lineTo(fx, py + 34); g.stroke(); g.restore();
      }
      g.save(); g.fillStyle = col('white'); g.beginPath(); g.arc(0, -12, 13, 0, TAU); g.fill(); g.stroke(); g.restore();
    };
    const out = { hinge: { x: 0, y: hy }, centre: { x: 0, y: 0 }, w: W, h: H };
    if (phi < 0.01) inviteFace(g, 'friday', Object.assign({}, o, { words: false }), lw);
    else {
      // the top, then the front legs and the drape over the front edge
      g.save(); topM(); if (phi < Math.PI / 4) inviteFace(g, 'friday', Object.assign({}, o, { words: false }), lw); else cloth(); g.restore();
      if (rise > 0) {
        legs();
        const dh = 30 * Math.min(rise, 1.1), [x0, y0] = onTop(-hw, 0), [x1] = onTop(hw, 0);
        g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y0); g.lineTo(x1, y0 + dh);
        for (let x = x1; x > x0 + 1; x -= 20) g.quadraticCurveTo(x - 10, y0 + dh + 7 * Math.min(rise, 1), Math.max(x - 20, x0), y0 + dh);
        g.closePath(); g.fillStyle = col('cream'); g.fill(); g.stroke();
        g.save(); g.strokeStyle = col(o.band, 'bottle'); g.lineWidth = lw * 1.6; g.beginPath(); g.moveTo(x0 + 3, y0 + dh - 5); g.lineTo(x1 - 3, y0 + dh - 5); g.stroke(); g.restore();
        // the candle stands up on the pop, its flame trailing a slide
        const [kx, ky] = onTop(0, H / 2 + 12);
        cutout(g, kx, ky, rise, () => {
          epPoly(g, [[-11, 0], [11, 0], [7, -6], [-7, -6]], col('white'));
          epPoly(g, [[-5, -6], [5, -6], [5, -44], [-5, -44]], col('white'));
          g.save(); g.translate(0, -46); g.rotate(skid * 0.5); epShape(g, 'M 0 -17 Q 7 -8 0 -1 Q -7 -8 0 -17 Z', col('butter')); g.restore();
        });
        out.candle = { x: kx, y: ky - 63 * rise };
      }
    }
    const mid = onTop(0, H / 2), eL = onTop(-hw, H / 2), eR = onTop(hw, H / 2);
    Object.assign(out, { top: { x: mid[0], y: mid[1] }, edgeL: { x: eL[0], y: eL[1] }, edgeR: { x: eR[0], y: eR[1] }, front: { x: 0, y: hy }, feet: { x: -skid * 22, y: hy + legL } });
    return out;
  }

  // ---- tuesday: a plain calendar page: the wordless tuesday card (binding, the week as seven squares with the second
  // filled, ruled lines). 240 × 270 at s = 1, origin = page centre, the same as inviteCard tuesday. Grow it with s
  // (s 4-5 fills the frame); the line grows with it (lw default 2.5 · max(1, 0.6 s)) so it reads as coming closer.
  // loom 0..1 (or open / drawing, the popOpen sequence): the top swells toward the lens and leans toward dir
  // (1 = screen right, -1 = left): it towers over him. zip: 1 draws the zip-off smear drawing instead (one drawing,
  // on 1s), stretched toward zipDir 'left' | 'right' | 'up' (zipLen 3.2 = page lengths).
  const PAGE = CARD_SIZE.tuesday;
  const tuesdayFace = (g, o, lw) => inviteFace(g, 'tuesday', Object.assign({}, o, { words: false }), lw);
  function tuesdayPageDraw(g, o, lw) {
    const [W, H] = PAGE, w = W / 2, h = H / 2, loom = Math.max(0, Math.min(1.2, o.loom != null ? +o.loom || 0 : o.open != null || o.drawing != null ? popAmount(o) : 0)), dir = o.dir === -1 || o.dir === 'left' ? -1 : 1;
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    if (o.zip) {   // the smear: the page dragged into a long rounded streak, its tail split into strands, speed lines
      const up = o.zipDir === 'up', sx = up ? 0 : (o.zipDir === 'left' ? -1 : 1), L = (o.zipLen || 3.2);
      g.save(); if (up) g.rotate(-Math.PI / 2); else if (sx < 0) g.scale(-1, 1);
      const A = up ? H : W, B = (up ? W : H) * 0.62, tail = -A / 2, lead = A / 2 + A * (L - 1);
      g.fillStyle = col(o.colour, 'white');
      g.beginPath(); g.moveTo(tail + A * 0.5, -B / 2); g.lineTo(lead - B * 0.5, -B / 2 + B * 0.06); g.quadraticCurveTo(lead, 0, lead - B * 0.5, B / 2 - B * 0.06); g.lineTo(tail + A * 0.5, B / 2);
      for (let i = 0; i < 4; i++) { const y1 = B / 2 - (i + 0.5) * B / 4, y2 = B / 2 - (i + 1) * B / 4; g.lineTo(tail + A * (0.1 + 0.12 * ((i * 7) % 3)), (y1 + B / 2 - i * B / 4) / 2); g.lineTo(tail + A * 0.5, y2); }
      g.closePath(); g.fill(); g.stroke();
      g.save(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.8; for (const yy of [-0.22, 0.05, 0.3]) { g.beginPath(); g.moveTo(tail + A * 0.7, yy * B); g.lineTo(lead - B * 0.7, yy * B); g.stroke(); } g.restore();
      g.save(); g.fillStyle = col(o.mark, 'tomato'); g.fillRect(lead - B * 0.5 - A * 1.2, -B * 0.36, A * 1.05, B * 0.1); g.restore();   // the filled day, smeared
      g.lineWidth = lw * 1.2; for (const [yy, l] of [[-0.62, 0.9], [0.66, 0.7], [-0.8, 0.45]]) { g.beginPath(); g.moveTo(tail - A * 0.1, yy * B); g.lineTo(tail - A * (0.1 + l), yy * B); g.stroke(); }
      g.restore();
      return { centre: { x: 0, y: 0 }, lead: up ? { x: 0, y: -(A / 2 + A * (L - 1)) } : { x: sx * (A / 2 + A * (L - 1)), y: 0 } };
    }
    if (!loom) { tuesdayFace(g, o, lw); return { centre: { x: 0, y: 0 }, top: { x: 0, y: -h }, bottom: { x: 0, y: h }, w: W, h: H }; }
    // loom: draw the face offscreen at device scale, then row by row: the top rows wider and shifted toward dir
    const m = g.getTransform(), sc = Math.max(1, Math.hypot(m.a, m.b)), pad = 6;
    const bw = Math.ceil((W + pad * 2) * sc), bh = Math.ceil((H + pad * 2) * sc), buf = epBuf(2, bw, bh), q = buf._g;
    q.setTransform(sc, 0, 0, sc, (w + pad) * sc, (h + pad) * sc); q.strokeStyle = C.black; q.lineWidth = lw; q.lineJoin = 'round'; q.lineCap = 'round';
    tuesdayFace(q, o, lw);
    // strips about 1.5 device px tall, each overlapping the next by ~1.2 device px so no background shows between them
    const dsc = Math.max(1e-3, Math.hypot(m.a, m.b)), ov = 1.2 / dsc;
    const rows = Math.max(24, Math.min(1600, Math.ceil((H + pad * 2) * dsc / 1.5))), grow = 0.55 * loom, lean = 40 * loom * dir;
    for (let i = 0; i < rows; i++) {
      const v0 = i / rows, v1 = (i + 1) / rows, yy0 = -h - pad + v0 * (H + pad * 2), yy1 = -h - pad + v1 * (H + pad * 2);
      const u = 1 - (v0 + v1) / 2, k = 1 + grow * u, cx = lean * u, ww = (W + pad * 2) * k;
      const ty0 = yy0 - grow * 0.22 * H * (1 - v0), ty1 = yy1 - grow * 0.22 * H * (1 - v1), last = i === rows - 1;
      g.drawImage(buf, 0, v0 * bh, bw, (v1 - v0) * bh + (last ? 0 : ov * sc), cx - ww / 2, ty0, ww, ty1 - ty0 + (last ? 0 : ov));
    }
    return { centre: { x: 0, y: 0 }, top: { x: lean, y: -h - grow * 0.22 * H }, bottom: { x: 0, y: h }, w: W * (1 + grow), h: H * (1 + grow * 0.22) };
  }

  // ------------------------------------------------------------------ EPISODE: §3-4 THE OVERHEAD DINNER
  // The wine bottle as a solid of revolution (wineBottle's profile: body r 21 to 106, shoulder to r 7 at 146, neck to
  // 178, cork r 6 to 190; s = 1 is wineBottle's size). u 0 = seen from the side, 1 = from straight above; the camera
  // tilts over it, so the side silhouette foreshortens into the top view. Origin = the base centre (at u 1 the whole
  // bottle sits on it). silhouette: true = one flat fill (the cork-and-bottle silhouette), else ink-lined colours.
  const BOT_R = z => z <= 106 ? 21 : z <= 146 ? 21 - 14 * (t => t * t * (3 - 2 * t))((z - 106) / 40) : 7;
  function bottleTurnDraw(g, o, lw) {
    const u = Math.max(0, Math.min(1, +o.u || 0)), th = u * Math.PI / 2, cs = Math.cos(th), sn = Math.sin(th);
    const corkIn = o.cork !== 'out' && o.cork !== false, top = corkIn ? 190 : 178, sil = !!o.silhouette;
    const body = col(o.colour, 'black'), cork = col(o.corkColour, 'butter'), ink = C.black;
    // one solid: an ellipse per slice plus the trapezoid between each pair of slices (so the side view is closed too)
    const band = (z0, z1, rf, grow) => {
      g.beginPath(); const st = 1.5;
      for (let z = z0; z <= z1 + 0.01; z += st) { const r = rf(z) + grow; g.moveTo(r, -z * cs); g.ellipse(0, -z * cs, r, Math.max(0.01, r * sn + grow), 0, 0, TAU); }
      for (let z = z0; z < z1 - 0.01; z += st) { const z2 = Math.min(z1, z + st), r1 = rf(z) + grow, r2 = rf(z2) + grow, e = grow * cs;
        g.moveTo(-r1, -z * cs + e); g.lineTo(-r2, -z2 * cs - (z2 >= z1 ? e : 0)); g.lineTo(r2, -z2 * cs - (z2 >= z1 ? e : 0)); g.lineTo(r1, -z * cs + e); g.closePath(); }
    };
    if (!sil) { band(0, top, z => z > 176 && corkIn ? 6 : BOT_R(z), lw / 2); g.fillStyle = ink; g.fill(); }
    band(0, corkIn ? 178 : 178, BOT_R, 0); g.fillStyle = sil ? col(o.fill, 'black') : body; g.fill();
    if (corkIn) { band(176, 190, () => 6, 0); g.fillStyle = sil ? col(o.fill, 'black') : cork; g.fill(); }
    if (!sil && sn > 0.5) {   // from above: the shoulder catches the light, the neck ring, the cork end (or the open neck)
      const a = Math.min(1, (sn - 0.5) / 0.4), yt = -top * cs;
      g.save(); g.globalAlpha *= a;
      g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.55; g.lineWidth = lw * 1.2; g.beginPath(); g.ellipse(0, -126 * cs, 14, 14 * sn, 0, Math.PI * 1.05, Math.PI * 1.55); g.stroke(); g.restore();
      g.beginPath(); g.ellipse(0, -178 * cs, 7, 7 * sn, 0, 0, TAU); g.stroke();
      if (corkIn) { g.fillStyle = cork; g.beginPath(); g.ellipse(0, yt, 6, 6 * sn, 0, 0, TAU); g.fill(); g.stroke(); g.save(); g.globalAlpha *= 0.35; g.fillStyle = ink; for (const [dx, dy] of [[-2, -1.5], [2, 1], [0.5, 2.6]]) { g.beginPath(); g.arc(dx, yt + dy * sn, 0.8, 0, TAU); g.fill(); } g.restore(); }
      else { g.fillStyle = ink; g.beginPath(); g.ellipse(0, yt, 4.5, 4.5 * sn, 0, 0, TAU); g.fill(); }
      g.restore();
    }
    return { base: { x: 0, y: 0 }, top: { x: 0, y: -top * cs }, neck: { x: 0, y: -160 * cs }, centre: { x: 0, y: -95 * cs } };
  }
  // the cork on its own: side view (pulled, lying) or end-on; length 30, r 6 at s = 1. lie: on the table from above.
  function corkDraw(g, o, lw) {
    g.fillStyle = col(o.colour, 'butter');
    if (o.end) { g.beginPath(); g.arc(0, 0, 6.5, 0, TAU); g.fill(); g.stroke(); return { centre: { x: 0, y: 0 } }; }
    rr(g, -15, -6.5, 30, 13, 3); g.fill(); g.stroke();
    g.save(); g.globalAlpha *= 0.4; g.fillStyle = C.black; for (const [dx, dy] of [[-8, -2], [-2, 2], [5, -1.5], [10, 2.5]]) { g.beginPath(); g.arc(dx, dy, 0.9, 0, TAU); g.fill(); } g.restore();
    g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.7; seg(g, 9, -6.5, 9, 6.5); g.restore();   // the wine-stained end
    return { centre: { x: 0, y: 0 }, end: { x: 15, y: 0 } };
  }
  // a candle from above: holder, wax, the flame end-on with a glow ring that breathes on 2s (t)
  function candleTopDraw(g, o, lw) {
    const f = Math.floor((o.t || 0) * 12 + 1e-6), fl = o.lit === false ? 0 : 1, br = [0, 1, 0.5, 1.4][f % 4];
    if (fl) { g.save(); g.globalAlpha *= 0.32; g.fillStyle = col(o.glow, 'cream'); g.beginPath(); g.arc(0, 0, 46 + br * 3, 0, TAU); g.fill(); g.globalAlpha *= 0.7; g.beginPath(); g.arc(0, 0, 30 + br * 2, 0, TAU); g.fill(); g.restore(); }
    g.fillStyle = col(o.holder, 'butter'); g.beginPath(); g.arc(0, 0, 21, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = col(o.colour, 'white'); g.beginPath(); g.arc(0, 0, 12, 0, TAU); g.fill(); g.stroke();
    if (fl) { g.save(); g.translate(1, -1); g.rotate((f % 3 - 1) * 0.25); epShape(g, 'M 0 -7 Q 5 0 0 5 Q -5 0 0 -7 Z', col(o.flame, 'butter')); g.restore(); }
    else { g.fillStyle = C.black; g.beginPath(); g.arc(0, 0, 1.6, 0, TAU); g.fill(); }
    return { centre: { x: 0, y: 0 } };
  }
  // a bud vase from above with one daisy and two leaves
  function flowerTopDraw(g, o, lw) {
    for (const [a, l] of [[2.3, 44], [-0.5, 38]]) { g.save(); g.rotate(a); epShape(g, `M 0 0 Q ${l * 0.5} -12 ${l} 0 Q ${l * 0.5} 12 0 0 Z`, col(o.leaf, 'olive')); g.restore(); }
    g.fillStyle = col(o.vase, 'sky'); g.beginPath(); g.arc(0, 0, 15, 0, TAU); g.fill(); g.stroke();
    const n = 9; for (let i = 0; i < n; i++) { g.save(); g.rotate(i / n * TAU + 0.2); epShape(g, 'M 0 -7 Q 6 -17 0 -27 Q -6 -17 0 -7 Z', col(o.petal, 'white')); g.restore(); }
    g.fillStyle = col(o.centre, 'butter'); g.beginPath(); g.arc(0, 0, 8, 0, TAU); g.fill(); g.stroke();
    return { centre: { x: 0, y: 0 } };
  }
  // the velvet cushion from above (150 square, puffed sides, a button dimple, corner tassels); alpha for "barely there"
  function cushionTopDraw(g, o, lw) {
    const w = (o.w || 150) / 2, p = w * 0.12, c = col(o.colour, 'tomato');
    g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha;
    const d = `M ${-w} ${-w} Q 0 ${-w - p} ${w} ${-w} Q ${w + p} 0 ${w} ${w} Q 0 ${w + p} ${-w} ${w} Q ${-w - p} 0 ${-w} ${-w} Z`;
    if (o.tassels !== false) for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.fillStyle = col(o.tassel, 'butter'); g.beginPath(); g.ellipse(sx * (w + 7), sy * (w + 7), 9, 5, sx * sy * Math.PI / 4, 0, TAU); g.fill(); g.stroke(); }
    epShape(g, d, c);
    g.save(); g.clip(pth(d)); g.globalAlpha *= 0.16; g.fillStyle = C.black; g.beginPath(); g.arc(w * 0.35, w * 0.35, w * 1.1, 0, TAU); g.fill(); g.restore();
    g.save(); g.globalAlpha *= 0.3; g.lineWidth = lw * 0.7; for (const [x1, y1] of [[-w, -w], [w, -w], [w, w], [-w, w]]) seg(g, x1 * 0.18, y1 * 0.18, x1 * 0.8, y1 * 0.8); g.restore();
    g.fillStyle = c; g.beginPath(); g.arc(0, 0, 6, 0, TAU); g.fill(); g.stroke();
    g.restore();
    return { centre: { x: 0, y: 0 }, w: w * 2 };
  }
  // ---- The overhead dinner for two (Look's spec). POPW.dinnerTop(g, x, y, s, o): origin = the table centre; at s = 1 the
  // scene fills a 960 × 720 box around it (the floor bleeds to the box edge; nothing else leaves it). The friend sits
  // on the far side (top; the chair is left empty for Characters' top-down friend), you on the near side (bottom).
  // variant 'plain' | 'nicer' (a better cloth, a runner, a candle and a flower; the bottle identical, same place).
  // bottle 'corked' (centre right) | 'open' (cork out, lying beside it; both glasses poured) | 'aside' (corked, on a
  // side table in the top-right corner) | false (none). cushion 0-1: the velvet cushion under the bottle (0.2 a sliver
  // round the base, 1 clearly under it). t: background life on 2s (candle, steam off the food, a napkin corner).
  // floor (colour name, default 'sky'), seed. -> anchors bottle, cork, glassL, glassR, friendSeat {x, y, s, rot},
  // youSeat, cushion, plates [far, near], candle, flower, table {x, y, w, h}.
  const DT = { W: 960, H: 720, tw: 580, th: 330, ps: 0.8, cs: 0.72, bs: 0.95, bottle: [196, -22], aside: [372, -262], glassL: [-134, -14], glassR: [134, 14],
    plateF: [0, -92], plateN: [0, 92], candle: [-200, 18], flower: [0, 0], corkOut: [236, 34] };
  // bleed: the box grown to cover the whole canvas (local coords), so the floor runs to the frame edge
  function dtBounds(g, o) {
    const hw = DT.W / 2, hh = DT.H / 2, B = { x0: -hw, y0: -hh, x1: hw, y1: hh };
    if (!o.bleed || !g.canvas) return B;
    const iv = g.getTransform().inverse(), W2 = g.canvas.width, H2 = g.canvas.height;
    for (const [px, py] of [[0, 0], [W2, 0], [0, H2], [W2, H2]]) { const q = iv.transformPoint(new DOMPoint(px, py)); B.x0 = Math.min(B.x0, q.x - 2); B.x1 = Math.max(B.x1, q.x + 2); B.y0 = Math.min(B.y0, q.y - 2); B.y1 = Math.max(B.y1, q.y + 2); }
    return B;
  }
  function dinnerTopDraw(g, o, lw) {
    const nicer = o.variant === 'nicer', bot = o.bottle == null ? 'corked' : o.bottle, t = o.t || 0, f = Math.floor(t * 12 + 1e-6), r = rng(97 + (o.seed || 0));
    const hw = DT.W / 2, hh = DT.H / 2, tw = DT.tw / 2, th = DT.th / 2, ink = C.black, place = col(o.ink, 'white');
    const sub = (name, x, y, s2, oo) => PROPS[name](g, x, y, s2, Object.assign({ lw }, oo));
    const BB = dtBounds(g, o);
    g.save(); g.beginPath(); g.rect(BB.x0, BB.y0, BB.x1 - BB.x0, BB.y1 - BB.y0); g.clip();
    // the floor: boards seen from above, place-ink lines
    g.fillStyle = col(o.floor, 'sky'); g.fillRect(BB.x0, BB.y0, BB.x1 - BB.x0, BB.y1 - BB.y0);
    g.save(); g.strokeStyle = place; g.globalAlpha *= 0.28; g.lineWidth = lw * 0.8;
    for (let x = -hw + 64; x < hw; x += 96) { seg(g, x, -hh, x, hh); const yj = -hh + ((x * 7 + 300) % 410); seg(g, x, yj, x + 96, yj); }
    if (o.bleed) {   // the same boards beyond the box (the box itself is untouched)
      const inBox = x => x >= -hw + 64 && x < hw;
      for (let x = -hw + 64 - 96 * Math.ceil((-hw + 64 - BB.x0) / 96); x < BB.x1; x += 96) {
        const yj = -hh + ((x * 7 + 300) % 410), own = inBox(x);
        if (own) { if (BB.y0 < -hh) seg(g, x, BB.y0, x, -hh); if (BB.y1 > hh) seg(g, x, hh, x, BB.y1); } else seg(g, x, BB.y0, x, BB.y1);
        for (let k = Math.floor((BB.y0 - yj) / 410); yj + k * 410 <= BB.y1; k++) { const yy = yj + k * 410; if (own && yy >= -hh && yy <= hh) continue; seg(g, x, yy, x + 96, yy); }
      }
    }
    g.restore();
    // a rug (nicer only) and the chairs (backs beyond the table edge)
    if (o.rug) { g.save(); g.fillStyle = col(o.rug, 'olive'); g.strokeStyle = place; g.lineWidth = lw; rr(g, -tw - 70, -th - 120, DT.tw + 140, DT.th + 240, 10); g.fill(); g.stroke(); g.globalAlpha *= 0.5; rr(g, -tw - 56, -th - 106, DT.tw + 112, DT.th + 212, 6); g.stroke(); g.restore(); }
    const chair = (cy, dir) => {   // dir -1 = far side (back above), 1 = near side (back below)
      g.save(); g.translate(0, cy); g.strokeStyle = place; g.lineWidth = lw; g.fillStyle = col(o.floor, 'sky');
      rr(g, -78, dir < 0 ? -96 : -20, 156, 116, 16); g.fill(); g.stroke();
      const yb = dir < 0 ? -96 : 96; g.beginPath(); g.moveTo(-84, yb); g.quadraticCurveTo(0, yb + dir * 30, 84, yb); g.lineTo(82, yb + dir * 20); g.quadraticCurveTo(0, yb + dir * 50, -82, yb + dir * 20); g.closePath(); g.fill(); g.stroke();
      g.restore();
    };
    chair(-th, -1); chair(th, 1);
    // the table: plain = a bare top with a little grain; nicer = a cloth with a scalloped drape and a hem stripe
    g.strokeStyle = ink; g.lineWidth = lw;
    if (nicer) {
      const d = 18; g.fillStyle = col(o.cloth, 'white'); g.beginPath();
      const sc = (x0, y0, x1, y1, n) => { for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, mx = x0 + (x1 - x0) * (a + b) / 2, my = y0 + (y1 - y0) * (a + b) / 2, nx = (y1 - y0) / Math.hypot(x1 - x0, y1 - y0), ny = -(x1 - x0) / Math.hypot(x1 - x0, y1 - y0); g.quadraticCurveTo(mx + nx * 9, my + ny * 9, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b); } };
      g.moveTo(-tw - d, -th - d); sc(-tw - d, -th - d, tw + d, -th - d, 12); sc(tw + d, -th - d, tw + d, th + d, 7); sc(tw + d, th + d, -tw - d, th + d, 12); sc(-tw - d, th + d, -tw - d, -th - d, 7); g.closePath(); g.fill(); g.stroke();
      g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.8; rr(g, -tw, -th, DT.tw, DT.th, 8); g.stroke(); g.restore();
      if (o.runner !== false) { g.fillStyle = col(o.runner, 'bottle'); g.fillRect(-tw - d, -52, DT.tw + 2 * d, 104); g.beginPath(); g.moveTo(-tw - d, -52); g.lineTo(tw + d, -52); g.moveTo(-tw - d, 52); g.lineTo(tw + d, 52); g.stroke(); g.save(); g.strokeStyle = col('cream'); g.lineWidth = lw * 0.8; g.setLineDash([6, 6]); g.beginPath(); g.moveTo(-tw - d, -42); g.lineTo(tw + d, -42); g.moveTo(-tw - d, 42); g.lineTo(tw + d, 42); g.stroke(); g.restore(); }
    } else {
      g.fillStyle = col(o.top, 'cream'); rr(g, -tw, -th, DT.tw, DT.th, 12); g.fill(); g.stroke();
      g.save(); g.globalAlpha *= 0.22; g.lineWidth = lw * 0.7; for (const [y0, x0, x1] of [[-th + 70, -tw + 40, -40], [-24, 60, tw - 30], [th - 60, -tw + 120, 120]]) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo((x0 + x1) / 2, y0 - 6, x1, y0); g.stroke(); } g.restore();
    }
    // the two settings (the far one turned round); napkins on the nicer table; steam off the food on 2s
    const out = { table: { x: 0, y: 0, w: DT.tw, h: DT.th } }, plates = [];
    for (const [pp, rot, sgn] of [[DT.plateF, Math.PI, -1], [DT.plateN, 0, 1]]) {
      const [px, py] = pp, k = DT.ps;
      if (nicer) {   // the napkin under the fork, its free corner lifting now and then
        const nx = px - sgn * 100, lift = [0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 1, 0][(f + (sgn > 0 ? 0 : 5)) % 12];
        sub('napkinTop', nx, py, DT.cs, { rot, colour: o.napkin || 'sky', stripe: 'cream' });
        if (lift) { g.save(); g.translate(nx + sgn * 23, py + sgn * 42); g.rotate(rot); epPoly(g, [[0, 0], [-12 - 6 * lift, 0], [0, -10 - 7 * lift]], col(o.napkin, 'sky')); g.restore(); }
      }
      if (!(sgn < 0 && o.forkF === false)) sub('forkTop', px - sgn * 100, py, DT.cs, { rot });   // forkF: false = the far (friend's) fork left out
      sub('knifeTop', px + sgn * 100, py, DT.cs, { rot });
      plates.push(sub('plateTop', px, py, k, { rot: rot + r() * 0.6, rim: nicer ? 'sky' : null, food: nicer ? ['greens', 'potato', 'potato'] : ['potato', 'greens'] }));
      if (o.steam !== false) {   // two wisps rising off the plate, drifting, on 2s
        g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 1.1; g.globalAlpha *= 0.5;
        for (let i = 0; i < 2; i++) { const ph = (f + i * 3 + (sgn > 0 ? 0 : 2)) % 6, a = 1 - ph / 6, x0 = px + (i ? 18 : -14), y0 = py - 6 - ph * 5; g.globalAlpha = 0.5 * a; g.beginPath(); g.moveTo(x0, y0); g.bezierCurveTo(x0 + 10, y0 - 8, x0 - 10, y0 - 16, x0 + 2, y0 - 26); g.stroke(); }
        g.restore();
      }
    }
    out.plates = [{ x: DT.plateF[0], y: DT.plateF[1] }, { x: DT.plateN[0], y: DT.plateN[1] }];
    const pour = bot === 'open' ? (o.pour == null ? 0.55 : o.pour) : (o.pour || 0);
    { const hide = o.glassL === false; if (hide) { g.save(); g.globalAlpha = 0; } out.glassL = sub('glassTop', DT.glassL[0], DT.glassL[1], DT.ps, { fill: pour, drink: col(o.wine, 'violet') }).centre; if (hide) g.restore(); }   // glassL: false = lifted away (its spot still returned)
    out.glassR = sub('glassTop', DT.glassR[0], DT.glassR[1], DT.ps, { fill: pour, drink: col(o.wine, 'violet') }).centre;
    if (nicer) { out.candle = sub('candleTop', DT.candle[0], DT.candle[1], DT.ps, { t }).centre; out.flower = sub('flowerTop', DT.flower[0], DT.flower[1], 1, { rot: 0.4 }).centre; }
    // the bottle (and the cushion under it)
    const [bx, by] = bot === 'aside' ? DT.aside : DT.bottle;
    if (bot === 'aside') { g.save(); g.fillStyle = col(o.top, 'cream'); g.strokeStyle = ink; g.lineWidth = lw; g.beginPath(); g.arc(bx, by, 58, 0, TAU); g.fill(); g.stroke(); g.restore(); }
    const cu = Math.max(0, Math.min(1, +o.cushion || 0));
    if (cu > 0) { const w = 46 + 78 * Math.pow(cu, 1.5); out.cushion = sub('cushionTop', bx, by, DT.bs, { w, tassels: cu > 0.45 }).centre; }
    else out.cushion = { x: bx, y: by };
    if (bot !== false) sub('bottleTurn', bx, by, DT.bs, { u: 1, cork: bot === 'open' ? 'out' : 'in' });
    out.bottle = { x: bx, y: by };
    out.cork = bot === 'open' ? { x: DT.corkOut[0], y: DT.corkOut[1] } : { x: bx, y: by };
    if (bot === 'open') sub('cork', DT.corkOut[0], DT.corkOut[1], DT.bs, { rot: -0.55 });
    out.friendSeat = { x: 0, y: -th - 40, rot: Math.PI, chairW: 156 };
    out.youSeat = { x: 0, y: th + 40, rot: 0, chairW: 156 };
    g.restore();
    return out;
  }
  const seatScale = (a, s, o) => { for (const k of ['friendSeat', 'youSeat']) if (a[k]) { a[k].s = s || 1; a[k].rot += (o && o.rot) || 0; a[k].chairW *= s || 1; } return a; };
  // The cork-and-bottle silhouette becoming the overhead dinner, same box and origin as dinnerTop. u 0: the museum's
  // wine bottle side-on in silhouette, so close that the neck and cork fill the upper half of the box; the camera
  // tilts over it (done by u .7) while it shrinks onto its place in the dinner; from u .45 the dinner opens out round
  // it as a widening circle. u >= 1 is exactly dinnerTop({variant: 'plain', bottle: 'corked', cushion: 0}).
  // field (behind the silhouette; default the floor colour), fill (the silhouette; default ink).
  function corkToTableDraw(g, o, lw) {
    const u = Math.max(0, +o.u || 0), base = { variant: 'plain', bottle: 'corked', cushion: 0, t: o.t, seed: o.seed, floor: o.floor, bleed: o.bleed, forkF: o.forkF, glassL: o.glassL };
    if (u >= 1) return dinnerTopDraw(g, base, lw);
    const hw = DT.W / 2, hh = DT.H / 2, ez = x => x * x * (3 - 2 * x), BB = dtBounds(g, o);
    g.save(); g.beginPath(); g.rect(BB.x0, BB.y0, BB.x1 - BB.x0, BB.y1 - BB.y0); g.clip();
    g.fillStyle = col(o.field, o.floor || 'sky'); g.fillRect(BB.x0, BB.y0, BB.x1 - BB.x0, BB.y1 - BB.y0);
    const a = ez(Math.min(1, u / 0.7)), B0 = 4.7, b = B0 * Math.pow(DT.bs / B0, a);
    const x0 = 0, y0 = 565, [x1, y1] = DT.bottle, bx = x0 + (x1 - x0) * a, by = y0 + (y1 - y0) * a;
    let out = {};
    if (u > 0.45) {   // the dinner opens out round the bottle
      const R = ez((u - 0.45) / 0.55) * (o.bleed ? Math.max(...[[BB.x0, BB.y0], [BB.x1, BB.y0], [BB.x0, BB.y1], [BB.x1, BB.y1]].map(([cx, cy]) => Math.hypot(cx - x1, cy - y1))) : Math.hypot(hw + x1, hh + Math.abs(y1))) * 1.02;
      g.save(); g.beginPath(); g.arc(x1, y1, Math.max(0.01, R), 0, TAU); g.clip(); out = dinnerTopDraw(g, Object.assign({}, base, { bottle: a >= 1 ? 'corked' : false }), lw); g.restore();
      g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.6; g.lineWidth = lw * 1.4; g.beginPath(); g.arc(x1, y1, Math.max(0.01, R), 0, TAU); g.stroke(); g.restore();
    }
    if (a < 1) {
      const sil = Math.max(0, Math.min(1, (a - 0.55) / 0.35));   // silhouette until 55 % of the tilt, then the colours come in
      PROPS.bottleTurn(g, bx, by, b, { u: a, silhouette: true, fill: o.fill, lw: lw * b / b });
      if (sil > 0) { g.save(); g.globalAlpha *= sil; PROPS.bottleTurn(g, bx, by, b, { u: a, cork: 'in', lw }); g.restore(); }
    }
    g.restore();
    return Object.assign(out, { bottle: { x: bx, y: by }, s: b });
  }

  // §6: the velvet cushion in a 3/4 view (~25° above) for Look's cushion-to-staircase morph (BDR.loop).
  // POPW.cushionShape(s, {w}) -> the outline in local px at scale s, origin = the front of the base (the point of the
  // base ellipse nearest the camera): top {cx, cy, rx, ry} (the top-face ellipse), base {cx, cy, rx, ry}, front
  // [[x, y]...] (the front face: the top ellipse's near arc, then the base's near arc back), outline [[x, y]...] (the
  // whole silhouette), tassels [[x, y], [x, y]], colours {velvet, shade, sheen, tassel, ink} (resolved in the current
  // palette). velvetCushion {view: 'threeQuarter'} draws exactly that shape (w 190 at s = 1).
  function cushionShape(s, o) {
    o = o || {}; s = s || 1; const rx = (o.w || 190) / 2 * s, ry = rx * Math.sin(25 * Math.PI / 180) * 0.86, hf = (o.h || 24) * Math.cos(25 * Math.PI / 180) * s;
    const top = { cx: 0, cy: -ry - hf, rx: rx * 1.02, ry: ry * 1.04 }, base = { cx: 0, cy: -ry, rx, ry }, n = 18;
    const arc = (e, a0, a1) => { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([e.cx + Math.cos(a) * e.rx, e.cy + Math.sin(a) * e.ry]); } return p; };
    const front = arc(top, Math.PI, 0).concat(arc(base, 0, Math.PI));
    const outline = arc(top, Math.PI, 2 * Math.PI).concat(arc(base, 0, Math.PI)).map(p => [Math.round(p[0] * 100) / 100, Math.round(p[1] * 100) / 100]);
    return { top, base, front: front.map(p => [Math.round(p[0] * 100) / 100, Math.round(p[1] * 100) / 100]), outline, tassels: [[-rx * 1.02, top.cy + hf * 0.5], [rx * 1.02, top.cy + hf * 0.5]],
      colours: { velvet: col(o.colour, 'tomato'), shade: C.black + '', shadeAlpha: 0.22, sheen: C.white, sheenAlpha: 0.35, tassel: col(o.tassel, 'butter'), ink: C.black } };
  }
  function velvetCushion34(g, o, lw) {
    const S = cushionShape(1, o), c = S.colours, poly = pts => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); };
    g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha; g.strokeStyle = c.ink; g.lineWidth = lw;
    poly(S.outline); g.fillStyle = c.velvet; g.fill();
    g.save(); poly(S.front); g.clip(); g.globalAlpha *= c.shadeAlpha; g.fillStyle = c.shade; g.fillRect(-S.base.rx - 10, S.top.cy - 10, S.base.rx * 2 + 20, -S.top.cy + 20); g.restore();
    g.beginPath(); g.ellipse(S.top.cx, S.top.cy, S.top.rx, S.top.ry, 0, Math.PI, 0); g.stroke();   // the near edge of the top face
    poly(S.outline); g.stroke();
    g.save(); g.strokeStyle = c.sheen; g.globalAlpha *= c.sheenAlpha; g.lineWidth = lw * 1.2; g.beginPath(); g.ellipse(S.top.cx, S.top.cy, S.top.rx * 0.72, S.top.ry * 0.62, 0, Math.PI * 1.1, Math.PI * 1.75); g.stroke(); g.restore();
    g.save(); g.globalAlpha *= 0.25; g.fillStyle = c.shade; g.beginPath(); g.ellipse(S.top.cx, S.top.cy, 9, 4, 0, 0, TAU); g.fill(); g.restore();
    for (const [tx, ty] of S.tassels) {   // as the side view: a cord from the corner, a little flared tassel
      const sx = Math.sign(tx), bx = tx + sx * 10, by = S.base.cy + S.base.ry * 0.2 + 18;
      g.beginPath(); g.moveTo(tx, ty); g.quadraticCurveTo(tx + sx * 12, ty + 6, bx, by); g.stroke();
      epPoly(g, [[bx - 4, by], [bx + 4, by], [bx + 5.5, by + 16], [bx - 5.5, by + 16]], c.tassel);
    }
    g.restore();
    return { top: { x: S.top.cx, y: S.top.cy }, base: { x: 0, y: 0 }, w: S.base.rx * 2 };
  }

  // ------------------------------------------------------------------ EPISODE: §12-14 PRESENT SAM'S CHORES, FUTURE SAM'S CLOUD
  // (Look B's spec) Sizes are 1080p px at s = 1 beside POPP Sam at SAM_SCALE (~610 px tall). Chores are side-on,
  // oversized so they wedge him; origin = the ground point; each returns {top, left, right} (contact edges).
  // Look's reserved lavender (Future Sam / next month only): his cloud, his things, the NEXT MONTH tab.
  const LAV = { lavender: '#B7A6E3', pale: '#E4DCF6', deep: '#8F7CC2' };
  const HEAP_C = ['white', 'olive', 'violet', 'bottle', 'cream', 'tomato', 'blush'];
  // laundryHeap: a woven basket (300 wide, 170 tall) and a heap of clothes to ~380, a sleeve and a sock over the rim
  function laundryHeapDraw(g, o, lw) {
    const hw = 150, h = 170, top = o.h || 380, r = rng(311 + (o.seed || 0)), c = col(o.colour, 'cream');
    // the heap as a mound: rows of soft folds, wide at the rim, narrowing to a peak (drawn back row first)
    const rows = [[4, 0, 1], [4, 1, 0.9], [3, 2, 0.75], [2, 3, 0.55], [1, 4, 0.4]], blobs = [], H2 = top - h - 20; let ci = 0;
    for (const [m, ri, wf] of rows) for (let j = 0; j < m; j++) { const x = (m === 1 ? 0 : (j / (m - 1) - 0.5) * 2 * (hw - 50) * wf) + (r() - 0.5) * 20, y = -h + 6 - ri * H2 / 4.6 - r() * 10; blobs.push([x, y, (70 - ri * 6) * (0.85 + r() * 0.3), 30 + r() * 8, (r() - 0.5) * 0.5, HEAP_C[ci++ % HEAP_C.length]]); }
    epShape(g, `M ${hw - 70} ${-h - 4} Q ${hw + 20} ${-h + 4} ${hw + 26} ${-h + 120} L ${hw + 2} ${-h + 126} Q ${hw - 6} ${-h + 40} ${hw - 96} ${-h + 18} Z`, col('bottle'));   // a trouser leg over the side
    for (const [x, y, rx, ry, a, k] of blobs) { g.fillStyle = col(k); g.beginPath(); g.ellipse(x, y, rx, ry, a, Math.PI * 0.95, Math.PI * 2.05); g.closePath(); g.fill(); g.stroke(); g.save(); g.globalAlpha *= 0.4; g.lineWidth = lw * 0.7; g.beginPath(); g.moveTo(x - rx * 0.55, y - ry * 0.45); g.quadraticCurveTo(x - rx * 0.1, y - ry * 0.05, x + rx * 0.4, y - ry * 0.55); g.stroke(); g.restore(); }
    epShape(g, `M ${-hw + 30} ${-h - 8} Q ${-hw - 30} ${-h + 20} ${-hw - 22} ${-h + 96} L ${-hw + 2} ${-h + 100} Q ${-hw - 6} ${-h + 40} ${-hw + 54} ${-h - 2} Z`, col('violet'));   // a sleeve
    epPoly(g, [[-hw, -h], [hw, -h], [hw - 18, 0], [-hw + 18, 0]], c);
    g.save(); g.beginPath(); g.moveTo(-hw, -h); g.lineTo(hw, -h); g.lineTo(hw - 18, 0); g.lineTo(-hw + 18, 0); g.closePath(); g.clip();
    g.globalAlpha *= 0.42; g.lineWidth = lw * 0.8; for (let y = -h + 26; y < 0; y += 26) seg(g, -hw, y, hw, y); for (let x = -hw + 24; x < hw; x += 26) seg(g, x, -h, x * 0.9, 0); g.restore();
    rr(g, -hw - 6, -h - 10, 2 * hw + 12, 18, 9); g.fillStyle = c; g.fill(); g.stroke();
    for (const sx of [-1, 1]) { g.save(); g.lineWidth = lw * 1.8; g.beginPath(); g.ellipse(sx * (hw - 44), -h + 34, 20, 10, 0, 0, TAU); g.stroke(); g.restore(); }
    epShape(g, `M ${hw - 56} ${-h - 8} Q ${hw - 48} ${-h + 40} ${hw - 30} ${-h + 62} Q ${hw - 8} ${-h + 70} ${hw - 6} ${-h + 54} Q ${hw - 20} ${-h + 40} ${hw - 30} ${-h - 6} Z`, col('white'));   // a sock
    const pk = blobs[blobs.length - 1]; return { base: { x: 0, y: 0 }, top: { x: pk[0], y: pk[1] - pk[3] }, left: { x: -hw - 24, y: -h + 60 }, right: { x: hw + 26, y: -h + 60 }, rim: { x: 0, y: -h - 10 } };
  }
  // groceryBags: two paper bags (the back one taller), a leek, a round loaf and a bunch of celery poking out
  function groceryBagsDraw(g, o, lw) {
    const c = col(o.colour, 'cream'), bag = (x, w, h) => {
      const zz = [[x - w / 2, 0], [x + w / 2, 0], [x + w / 2, -h]]; for (let i = 1; i < 12; i++) zz.push([x + w / 2 - i * w / 12, -h - (i % 2 ? 7 : 0)]); zz.push([x - w / 2, -h]);
      epPoly(g, zz, c);
      g.save(); g.globalAlpha *= 0.4; g.lineWidth = lw * 0.8; seg(g, x - w / 2 + 16, -h + 20, x - w / 2 + 16, -8); seg(g, x + w / 2 - 16, -h + 20, x + w / 2 - 16, -8); g.restore();
      g.save(); g.beginPath(); g.rect(x - w / 2, -h, w, 20); g.fillStyle = C.black; g.globalAlpha *= 0.1; g.fill(); g.restore(); seg(g, x - w / 2, -h + 20, x + w / 2, -h + 20);
    };
    // back bag: the leek and the celery
    epPoly(g, [[24, -214], [42, -214], [60, -330], [46, -336]], col('white'));
    g.save(); g.translate(53, -333); for (const a of [-0.55, -0.05, 0.4]) { g.save(); g.rotate(a); epShape(g, 'M -6 0 Q -9 -50 0 -78 Q 9 -50 6 0 Z', col('olive')); g.restore(); } g.restore();
    for (const [x, a] of [[78, 0.12], [92, 0.3], [66, -0.05]]) { g.save(); g.translate(x, -214); g.rotate(a); epPoly(g, [[-5, 0], [5, 0], [4, -70], [-4, -70]], col('olive')); g.translate(0, -70); for (const b of [-0.6, 0, 0.6]) { g.save(); g.rotate(b); epShape(g, 'M -7 0 Q -10 -16 0 -26 Q 10 -16 7 0 Z', col('bottle')); g.restore(); } g.restore(); }
    bag(52, 140, 224);
    // front bag: the loaf
    g.fillStyle = col('butter'); g.beginPath(); g.ellipse(-56, -184, 52, 36, -0.12, 0, TAU); g.fill(); g.stroke();
    g.save(); g.lineWidth = lw * 0.9; for (const dx of [-26, -8, 10]) { g.beginPath(); g.moveTo(-56 + dx - 6, -206); g.quadraticCurveTo(-56 + dx, -196, -56 + dx + 8, -192); g.stroke(); } g.restore();
    bag(-48, 144, 190);
    return { base: { x: 0, y: 0 }, top: { x: 53, y: -336 }, left: { x: -120, y: -120 }, right: { x: 122, y: -150 } };
  }
  // emailStack: n envelopes lying flat (1-30; 14 px each, the top one shows its face), lean (deg) tips the stack over
  function emailStackDraw(g, o, lw) {
    const n = Math.max(1, Math.min(30, Math.round(o.n == null ? 12 : o.n))), lean = (o.lean || 0) * Math.PI / 180, r = rng(701 + (o.seed || 0)), th = 14, ew = 180;
    let px = 0, py = 0, a = 0, last = null;
    for (let i = 0; i < n; i++) {
      const dx = (r() - 0.5) * 22, da = (r() - 0.5) * 0.05, fc = col(['white', 'cream', 'blush', 'white'][i % 4]), stamp = r() < 0.35;
      a = lean * (0.25 + 0.75 * (i + 1) / n);
      g.save(); g.translate(px + dx * Math.cos(a), py); g.rotate(a + da);
      if (i < n - 1) { rr(g, -ew / 2, -th, ew, th - 1, 3); g.fillStyle = fc; g.fill(); g.stroke(); g.save(); g.globalAlpha *= 0.35; g.lineWidth = lw * 0.7; seg(g, -ew / 2 + 10, -th / 2, -ew / 2 + 40, -th / 2); g.restore(); if (stamp) { g.fillStyle = col('tomato'); g.fillRect(ew / 2 - 16, -th + 3, 9, th - 7); } }
      else {   // the top one: its face, foreshortened, flap V, a stamp
        epPoly(g, [[-ew / 2, 0], [ew / 2, 0], [ew / 2 - 10, -40], [-ew / 2 + 10, -40]], fc);
        g.beginPath(); g.moveTo(-ew / 2 + 10, -40); g.lineTo(0, -14); g.lineTo(ew / 2 - 10, -40); g.stroke();
        g.fillStyle = col('tomato'); g.fillRect(ew / 2 - 38, -34, 18, 12); g.strokeRect(ew / 2 - 38, -34, 18, 12);
      }
      g.restore();
      last = { x: px, y: py, a };
      px += Math.sin(a) * th; py -= Math.cos(a) * th;
    }
    const tx = last.x + Math.sin(last.a) * 40, ty = last.y - Math.cos(last.a) * 40;
    return { base: { x: 0, y: 0 }, top: { x: tx, y: ty }, left: { x: Math.min(0, px) - ew / 2, y: py / 2 }, right: { x: Math.max(0, px) + ew / 2, y: py / 2 }, h: -py + 40 };
  }
  // emptyPlate: a plate seen a little from above with a fork across it (170 wide); view 'edge' = the thin edge-on ellipse
  function emptyPlateDraw(g, o, lw) {
    const rx = 85, c = col(o.colour, 'white');
    if (o.view === 'edge') { g.fillStyle = c; g.beginPath(); g.ellipse(0, -6, rx, 6, 0, 0, TAU); g.fill(); g.stroke(); g.save(); g.globalAlpha *= 0.3; g.lineWidth = lw * 0.8; seg(g, -rx + 12, -3, rx - 12, -3); g.restore(); return { base: { x: 0, y: 0 }, top: { x: 0, y: -12 }, left: { x: -rx, y: -6 }, right: { x: rx, y: -6 } }; }
    const ry = 30; g.fillStyle = c; g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, Math.PI); g.lineTo(-rx, -ry - 4); g.fill();
    g.beginPath(); g.ellipse(0, -ry, rx * 0.86, 4, 0, 0, Math.PI); g.stroke();
    g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, TAU); g.fill(); g.stroke();
    g.save(); g.lineWidth = lw * 0.7; g.globalAlpha *= 0.55; g.beginPath(); g.ellipse(0, -ry - 4, rx * 0.62, ry * 0.6, 0, 0, TAU); g.stroke(); g.restore();
    g.save(); g.translate(8, -ry - 6); g.rotate(-0.22); g.fillStyle = col('white'); rr(g, -70, -3, 96, 6, 3); g.fill(); g.stroke(); for (const dy of [-6, -2, 2, 6]) { g.beginPath(); g.moveTo(26, dy * 0.6); g.lineTo(56, dy); g.stroke(); } g.restore();
    for (const [x, y] of [[-30, -26], [22, -42], [36, -24]]) { g.fillStyle = col('butter'); g.beginPath(); g.arc(x, y, 2.2, 0, TAU); g.fill(); }   // crumbs
    return { base: { x: 0, y: 0 }, top: { x: 0, y: -2 * ry - 4 }, left: { x: -rx, y: -ry - 4 }, right: { x: rx, y: -ry - 4 } };
  }
  // the lavender cloud (the bible's construction), origin = the middle of its top line; 1000 x 300 at s = 1, spotless.
  // t: bobs 4 px over 24 drawings (on 2s). sink 0-1 (§15): it sinks and thins into separate puffs over 4 stepped
  // drawings (sink .25 .5 .75 1), lavender only. -> {seat {x, y, floor}, calendar {x, y, w, h} (the stand's top: draw
  // BDR.calendar there), saucer, top, left, right, bob}. stand: false / saucer: false leave those out.
  const CLOUD_SINK = [[0, 1, 0, 1], [36, 0.86, 0.07, 1], [92, 0.68, 0.17, 1], [160, 0.48, 0.3, 0.85], [250, 0.28, 0.46, 0.6]];
  function lavenderCloudDraw(g, o, lw) {
    const w = o.w || 1000, h = o.h || 300, d = Math.floor((o.t || 0) * 12 + 1e-6) % 24, bob = 2 * (1 - Math.cos(TAU * d / 24));
    const st = Math.max(0, Math.min(4, Math.ceil((+o.sink || 0) * 4 - 1e-6))), [drop, shr, spread, al] = CLOUD_SINK[st];
    const y = bob + drop, n = 7, circ = [];
    for (let i = 0; i < n; i++) { const tt = i / (n - 1), r = h * (0.36 + 0.14 * Math.sin(tt * Math.PI)); circ.push([-w / 2 + r * 0.8 + tt * (w - r * 1.6), h * 0.5 - r * 0.7 + (i % 2) * h * 0.06, r]); }
    circ.push([-w * 0.22, h * 0.62, h * 0.38], [w * 0.2, h * 0.64, h * 0.38], [0, h * 0.7, h * 0.4]);
    const C2 = circ.map(([cx, cy, r]) => [cx * (1 + spread), y + cy + (cy - h * 0.5) * spread * 0.5, r * shr]);
    if (st >= 2) C2.slice().forEach(([cx, cy, r]) => C2.push([cx - r * 0.72, cy + r * 0.28, r * 0.62], [cx + r * 0.72, cy + r * 0.28, r * 0.62]));   // apart, each puff its own little cloud
    const paint = q => { const path = () => { q.beginPath(); C2.forEach(c => { q.moveTo(c[0] + c[2], c[1]); q.arc(c[0], c[1], c[2], 0, TAU); }); }; path(); q.strokeStyle = col(o.line, LAV.deep); q.lineWidth = lw * 2.4; q.stroke(); path(); q.fillStyle = col(o.fill, LAV.pale); q.fill(); };
    if (al >= 1) { g.save(); paint(g); g.restore(); }
    else {   // fading puffs: painted whole offscreen, then laid down at al, so the outline under the fill never shows through
      const m = g.getTransform(), sc = Math.max(1, Math.hypot(m.a, m.b)), pd = lw * 2 + 4;
      const x0 = Math.min(...C2.map(c => c[0] - c[2])) - pd, x1 = Math.max(...C2.map(c => c[0] + c[2])) + pd, y0 = Math.min(...C2.map(c => c[1] - c[2])) - pd, y1 = Math.max(...C2.map(c => c[1] + c[2])) + pd;
      const bw = Math.ceil((x1 - x0) * sc), bh = Math.ceil((y1 - y0) * sc), buf = epBuf(3, bw, bh), q = buf._g;
      q.setTransform(sc, 0, 0, sc, -x0 * sc, -y0 * sc); paint(q);
      g.save(); g.globalAlpha *= al; g.drawImage(buf, x0, y0, bw / sc, bh / sc); g.restore();
    }
    const topAt = x => { let t2 = Infinity; for (const c of C2) if (Math.abs(x - c[0]) < c[2]) t2 = Math.min(t2, c[1] - Math.sqrt(c[2] * c[2] - (x - c[0]) ** 2)); return t2 === Infinity ? y + h * 0.5 : t2; };
    const sx = -150, kx = 300, sy = topAt(sx), ky = topAt(kx), ux = 40, uy = topAt(ux), out = {};
    if (st <= 1 && o.stand !== false) {   // the calendar's little stand: two splayed legs and a ledge, lavender deep
      g.save(); g.globalAlpha *= al; g.strokeStyle = col(o.line, LAV.deep); g.lineWidth = lw * 1.6;
      seg(g, kx - 110, ky + 4, kx - 60, ky - 40); seg(g, kx + 110, ky + 4, kx + 60, ky - 40);
      g.fillStyle = col(o.line, LAV.deep); rr(g, kx - 160, ky - 52, 320, 14, 5); g.fill(); g.restore();
    }
    if (st <= 1 && o.saucer !== false) { g.fillStyle = col('white'); g.beginPath(); g.ellipse(ux, uy - 4, 34, 8, 0, 0, TAU); g.fill(); g.stroke(); g.save(); g.strokeStyle = col(LAV.lavender); g.lineWidth = lw * 1.4; g.beginPath(); g.ellipse(ux, uy - 5, 24, 5, 0, 0, TAU); g.stroke(); g.restore(); }
    Object.assign(out, { seat: { x: sx, y: sy, floorDy: h * 1.25 }, calendar: { x: kx - 150, y: ky - 52 - 260, w: 300, h: 260 }, saucer: { x: ux, y: uy - 8 }, top: { x: 0, y: topAt(0) }, left: { x: C2[0][0] - C2[0][2], y: C2[0][1] }, right: { x: C2[6][0] + C2[6][2], y: C2[6][1] }, bob: { x: 0, y: bob } });
    return out;
  }
  // the stack in Future Sam's lap, one item at a time (each ~200 wide, origin = its bottom centre, cards seen from
  // ~37° above so their faces read). POPW.stackItem(g, kind, x, y, s, {rot, when, signed}) -> {w, h, top} (top = where
  // the next item's origin goes). POPW.lapStack(g, x, y, s, {items: [kinds], n, seed}) piles them with a little
  // seeded scatter -> {top, items: [{kind, x, y, rot}]}.
  const STACK_SQ = 0.6;
  function stackCard(g, lw, kind, oo) {   // a card face, 200 wide, foreshortened, with its edge
    const [cw, ch] = CARD_SIZE[kind], k = 200 / cw, hh = ch * k * STACK_SQ;
    g.save(); g.translate(0, -3 - hh / 2); g.scale(k, k * STACK_SQ); g.strokeStyle = C.black; g.lineWidth = lw / k;
    const ex = inviteFace(g, kind, Object.assign({ words: false }, oo), lw / k); g.restore();
    g.save(); g.fillStyle = C.black; g.globalAlpha *= 0.25; g.fillRect(-100, -3, 200, 3); g.restore();
    return { w: 200, h: hh + 3, top: { x: 0, y: -3 - hh * 0.55 }, ex };
  }
  function stackItemDraw(g, kind, o, lw) {
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    if (kind === 'moving') return stackCard(g, lw, 'moving', { signed: o.signed == null ? 1 : o.signed, when: o.when || 'nextMonth' });
    if (kind === 'invite_birthday') return stackCard(g, lw, 'birthday', {});
    if (kind === 'invite_dinner') return stackCard(g, lw, 'friday', {});
    if (kind === 'invite_wedding') return stackCard(g, lw, 'wedding', {});
    if (kind === 'favour' || kind === 'voucher') return stackCard(g, lw, kind, {});
    if (kind === 'books') {   // three hardbacks, blank spines toward us
      let y = 0; [[196, 'bottle'], [184, 'violet'], [200, 'sky']].forEach(([bw, c], i) => { const dx = [0, 6, -4][i]; rr(g, dx - bw / 2, y - 28, bw, 28, 4); g.fillStyle = col(c); g.fill(); g.stroke(); g.save(); g.strokeStyle = col('cream'); g.lineWidth = lw * 1.2; g.globalAlpha *= 0.7; seg(g, dx - bw / 2 + 18, y - 22, dx - bw / 2 + 18, y - 6); seg(g, dx + bw / 2 - 18, y - 22, dx + bw / 2 - 18, y - 6); g.restore(); y -= 28; });
      return { w: 200, h: 84, top: { x: 0, y: -84 } };
    }
    if (kind === 'project') {   // a flat-pack box with an assembly pictogram, a hammer on top
      epPoly(g, [[-100, 0], [100, 0], [100, -46], [-100, -46]], col('butter'));
      epPoly(g, [[-100, -46], [100, -46], [86, -68], [-86, -68]], col('butter')); g.save(); g.globalAlpha *= 0.15; epPoly(g, [[-100, -46], [100, -46], [86, -68], [-86, -68]], C.black, false); g.restore();
      g.save(); g.lineWidth = lw * 0.9; g.strokeRect(-70, -38, 40, 30); seg(g, -70, -23, -30, -23); g.setLineDash([4, 4]); g.beginPath(); g.moveTo(-20, -23); g.lineTo(14, -23); g.stroke(); g.setLineDash([]); g.beginPath(); g.moveTo(8, -28); g.lineTo(16, -23); g.lineTo(8, -18); g.stroke(); g.restore();
      g.save(); g.lineWidth = lw * 1.4; g.beginPath(); g.moveTo(30, -12); g.lineTo(52, -34); g.lineTo(58, -30); g.stroke(); g.restore();   // an allen key
      g.save(); g.translate(0, -62); g.rotate(-0.08); rr(g, -60, -6, 110, 12, 5); g.fillStyle = col('cream'); g.fill(); g.stroke(); rr(g, 46, -16, 22, 32, 4); g.fillStyle = col('black'); g.fill(); g.stroke(); g.restore();
      return { w: 200, h: 80, top: { x: 0, y: -72 } };
    }
    if (kind === 'shoebox') {   // the closed box, its lid a few degrees ajar: a sliver of the yellow inside
      const k = 200 / 192; g.save(); g.translate(-12 * k, 0); g.scale(k, k); const a = drawShoeBox(g, { lid: o.lid == null ? 0.13 : o.lid, seed: o.seed }, lw / k); g.restore();
      return { w: 200, h: 90, top: { x: 0, y: -84 }, box: a };
    }
    return stackCard(g, lw, 'birthday', {});
  }

  function stackItem(g, kind, x, y, s, o) { o = o || {}; return prop(g, x, y, s, o, (g, o2, lw) => stackItemDraw(g, kind, o2, lw)); }
  function lapStack(g, x, y, s, o) {
    o = o || {}; s = s || 1; const items = o.items || ['moving', 'invite_birthday', 'favour', 'books', 'invite_dinner', 'project', 'voucher', 'invite_wedding', 'shoebox'];
    const n = Math.min(items.length, o.n == null ? items.length : Math.max(0, Math.floor(o.n))), r = rng(919 + (o.seed || 0)), out = [];
    let cx = x, cy = y;
    for (let i = 0; i < n; i++) { const rot = (r() - 0.5) * 0.12 + (o.rot || 0), dx = (r() - 0.5) * 22 * s, it = stackItem(g, items[i], cx + dx, cy, s, { rot }); out.push({ kind: items[i], x: cx + dx, y: cy, rot }); cx = it.top.x; cy = it.top.y; }
    return { top: { x: cx, y: cy }, items: out };
  }
  // ------------------------------------------------------------------ EPISODE: §7-8 THE WING, THE CAKE, THE CAFÉ
  const SAL = { salmon: '#EC9A7F', deep: '#D27B63' };   // café-only
  const cl01 = v => Math.max(0, Math.min(1, +v || 0)), ez01 = v => { v = cl01(v); return v * v * (3 - 2 * v); };
  // a column drum carried on a shoulder (§7): the wing's set line art (place ink on the field), lying along x, 150 x 64.
  // origin = the shoulder contact under its middle. -> {gripF, gripB, left, right, top}
  function columnCarryDraw(g, o, lw) {
    const L = 75, r = 32, fill = col(o.fill, 'bottle'), line = col(o.line, 'white');
    g.strokeStyle = line; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-L, -2 * r); g.lineTo(L, -2 * r); g.lineTo(L, 0); g.lineTo(-L, 0); g.ellipse(-L, -r, 13, r, 0, Math.PI / 2, Math.PI * 1.5); g.closePath(); g.fillStyle = fill; g.fill(); g.stroke();
    g.save(); g.globalAlpha *= 0.55; g.lineWidth = lw * 0.8; for (const d of [-22, -11, 0, 11, 22]) seg(g, -L - 6 * Math.cos(d / r * 1.4), -r + d, L - 4, -r + d); g.restore();
    g.beginPath(); g.ellipse(L, -r, 13, r, 0, 0, TAU); g.fillStyle = fill; g.fill(); g.stroke();
    g.save(); g.globalAlpha *= 0.55; g.lineWidth = lw * 0.7; g.beginPath(); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; g.moveTo(L + Math.cos(a) * 9, -r + Math.sin(a) * 26); g.arc(L + Math.cos(a) * 10.5, -r + Math.sin(a) * 28, 1.6, 0, TAU); } g.stroke(); g.restore();
    return { contact: { x: 0, y: 0 }, gripF: { x: 40, y: -62 }, gripB: { x: -48, y: -60 }, left: { x: -L - 13, y: -r }, right: { x: L + 13, y: -r }, top: { x: 0, y: -2 * r } };
  }
  // the drill on the wing's floor (§7), origin = its ground point. t (s): a 1 s rattle in 6 drawings (hops and twitches,
  // the bit a blur, dust puffs off the tip, rattle marks); outside 0..1 it lies still exactly as before.
  const DRILL_J = [[1.5, -2, 0.035], [-1.5, 0, -0.03], [1, -2.5, 0.025], [-2, -0.5, -0.035], [2, -1.5, 0.03], [-1, 0, -0.02]];
  function drillDraw(g, o, lw) {
    const t = o.t, on = t != null && t >= 0 && t < 1, d = on ? Math.min(5, Math.floor(t * 6 + 1e-6)) : -1;
    if (on) { const J = DRILL_J[d]; g.translate(J[0], J[1]); g.rotate(J[2]); }
    epPoly(g, [[-40, -6], [10, -6], [10, -34], [-40, -34]], col(o.colour, 'olive')); epPoly(g, [[-30, -6], [-14, -6], [-18, 0], [-30, 0]], col('black'));
    epPoly(g, [[10, -26], [26, -26], [26, -14], [10, -14]], col('black'));
    if (!on) { g.beginPath(); g.moveTo(26, -20); g.lineTo(52, -20); g.stroke(); }
    else {
      g.save(); g.fillStyle = C.white; g.globalAlpha *= 0.4; g.beginPath(); g.moveTo(26, -25); g.lineTo(55, -24); g.lineTo(55, -16); g.lineTo(26, -15); g.closePath(); g.fill(); g.restore();
      g.save(); g.lineWidth = lw * 0.7; const sg = d % 2 ? 1 : -1; for (const dy of [-3, 0, 3]) seg(g, 26, -20 + dy * 0.6 * sg, 54, -20 + dy); g.restore();
      for (let i = 0; i < 3; i++) { const a = ((d + i * 2) % 6) / 6, px = 60 + a * 30 + i * 5, py = -18 - a * 24 - i * 4, pr = 4 + a * 9; g.save(); g.globalAlpha *= 0.85 * (1 - a * 0.55); g.fillStyle = col(o.dust, 'cream'); g.beginPath(); g.arc(px, py, pr, 0, TAU); g.fill(); g.restore(); }
      g.save(); g.strokeStyle = col(o.marks, 'white'); g.lineWidth = lw * 0.9; const sm = d % 2 ? 1 : -1; for (const mx of [-30, -8]) { g.beginPath(); g.moveTo(mx, -42); g.lineTo(mx + 5 * sm, -49); g.lineTo(mx - 3 * sm, -57); g.stroke(); } g.restore();
    }
    return { bit: { x: 52, y: -20 }, grip: { x: -22, y: -3 } };
  }
  // the two-tier cake (§8), origin = the middle of its board. sag 0 fresh .. 1 slumped: the tiers bulge and sink, the top
  // tier slides and tilts, the drips run down and pool on the board. -> {top, w}
  function cakeDraw(g, o, lw) {
    const a = cl01(o.sag), r = rng(613 + (o.seed || 0)), ice = col(o.icing, 'white'), sponge = col(o.sponge, 'butter');
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    let y0 = 0;
    if (o.board !== false) { g.fillStyle = col(o.board, 'white'); g.beginPath(); g.ellipse(0, -5, 100, 9, 0, 0, TAU); g.fill(); g.stroke(); y0 = -8; }
    if (a > 0) { g.fillStyle = ice; g.beginPath(); g.ellipse(6 + a * 6, y0 + 1, 76 + a * 18, 2 + a * 4, 0, 0, TAU); g.fill(); g.stroke(); }
    const l1 = [], l2 = []; for (let i = 0; i < 9; i++) l1.push([5 + r() * 7, r()]); for (let i = 0; i < 6; i++) l2.push([5 + r() * 6, r()]);
    const tier = (w, h, b, lens, cap) => {
      g.beginPath(); g.moveTo(-w / 2 - b, 0); g.quadraticCurveTo(-w / 2 - b * 1.7, -h * 0.5, -w / 2, -h); g.lineTo(w / 2, -h); g.quadraticCurveTo(w / 2 + b * 1.7, -h * 0.5, w / 2 + b, 0); g.closePath(); g.fillStyle = sponge; g.fill(); g.stroke();
      g.save(); g.strokeStyle = col(o.jam, 'tomato'); g.lineWidth = lw * 1.5; seg(g, -w / 2 - b * 1.2 + 3, -h * 0.4, w / 2 + b * 1.2 - 3, -h * 0.4); g.restore();
      const n = lens.length, x0 = -w / 2 - 3, dw = (w + 6) / n, yc = -h + cap;
      g.beginPath(); g.moveTo(x0, -h - 4); g.quadraticCurveTo(0, -h - 9, -x0, -h - 4); g.lineTo(-x0, yc);
      for (let i = n - 1; i >= 0; i--) { const xa = x0 + i * dw, Ld = Math.min(h - cap - 3, lens[i][0] + a * (10 + lens[i][1] * 36)); g.lineTo(xa + dw * 0.86, yc); g.lineTo(xa + dw * 0.86, yc + Ld - dw * 0.3); g.quadraticCurveTo(xa + dw * 0.5, yc + Ld + dw * 0.4, xa + dw * 0.14, yc + Ld - dw * 0.3); g.lineTo(xa + dw * 0.14, yc); }
      g.lineTo(x0, yc); g.closePath(); g.fillStyle = ice; g.fill(); g.stroke();
    };
    const h1 = 66 * (1 - 0.16 * a), h2 = 54 * (1 - 0.18 * a);
    g.save(); g.translate(0, y0); tier(156, h1, 12 * a, l1, 14); g.restore();
    g.save(); g.translate(a * 16, y0 - h1 + 1); g.rotate(a * 0.2); tier(104, h2, 8 * a, l2, 12);
    for (const [bx, by] of [[-24, -h2 - 7], [0, -h2 - 10], [24, -h2 - 7]]) { g.fillStyle = col(o.berry, 'tomato'); g.beginPath(); g.arc(bx + a * 6, by + 1, 8, 0, TAU); g.fill(); g.stroke(); }
    epShape(g, `M 4 ${-h2 - 18} Q 14 ${-h2 - 30} 22 ${-h2 - 22} Q 14 ${-h2 - 16} 4 ${-h2 - 18} Z`, col('olive'));
    g.restore();
    return { top: { x: a * 16, y: y0 - h1 - h2 - 20 }, w: 200 };
  }
  // a glass dome (cloche), origin = the rim's centre, 216 x 200 + knob. line: the glass edge colour (place ink in the sets).
  function glassDomeDraw(g, o, lw) {
    const w = (o.w || 216) / 2, h = o.h || 200, line = col(o.line, 'white'), f = Math.floor((o.t || 0) * 12 + 1e-6);
    const bell = () => { g.beginPath(); g.moveTo(-w, 0); g.lineTo(-w, -h * 0.42); g.bezierCurveTo(-w, -h * 0.92, -w * 0.5, -h, 0, -h); g.bezierCurveTo(w * 0.5, -h, w, -h * 0.92, w, -h * 0.42); g.lineTo(w, 0); };
    g.save(); g.strokeStyle = line; g.lineWidth = lw;
    bell(); g.closePath(); g.fillStyle = hexA(C.white, 0.1); g.fill(); bell(); g.stroke();
    g.save(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.7; g.beginPath(); g.ellipse(0, 0, w, 7, 0, Math.PI, TAU); g.stroke(); g.restore();
    g.beginPath(); g.ellipse(0, 0, w, 7, 0, 0, Math.PI); g.stroke();
    g.fillStyle = line; g.beginPath(); g.moveTo(-5, -h + 1); g.lineTo(-4, -h - 5); g.lineTo(4, -h - 5); g.lineTo(5, -h + 1); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, -h - 11, 11, 8, 0, 0, TAU); g.fill(); g.stroke();
    g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 1.4; g.globalAlpha *= 0.5 + 0.12 * Math.sin(TAU * (f % 24) / 24); g.beginPath(); g.moveTo(-w + 18, -h * 0.28); g.quadraticCurveTo(-w + 16, -h * 0.78, -w * 0.42, -h * 0.93); g.stroke(); g.beginPath(); g.moveTo(-w + 34, -h * 0.36); g.lineTo(-w + 33, -h * 0.5); g.stroke(); g.restore();
    g.restore();
    return { rim: { x: 0, y: 0 }, knob: { x: 0, y: -h - 11 }, top: { x: 0, y: -h - 19 } };
  }
  // the cake's display in the wing (§8): a plinth like the shoes' case (set line art), the cake, and its glass dome.
  // origin = the floor under the plinth. dome 0 (held up 320 px) .. 1 (down on the plinth), false = none; sag 0-1 in 6
  // steps. -> {top, cake, dome, domeKnob}
  function cakeDisplayDraw(g, o, lw) {
    const pl = plinthDraw(g, { h: EP01.PLINTH_H, w: 220, line: o.line, fill: o.fill == null ? 'bottle' : o.fill, panel: o.panel }, lw), top = pl.top.y;
    const sag = Math.ceil(cl01(o.sag) * 6 - 1e-6) / 6;
    g.save(); g.translate(0, top); const ck = cakeDraw(g, { sag, seed: o.seed }, lw); g.restore();
    const out = { top: { x: 0, y: top }, cake: { x: ck.top.x, y: top + ck.top.y } };
    if (o.dome !== false) { const dm = o.dome == null || o.dome === true ? 1 : cl01(o.dome), dy = top - (1 - dm) * 320; g.save(); g.translate(0, dy); const d = glassDomeDraw(g, { line: o.line, t: o.t }, lw); g.restore(); out.dome = { x: 0, y: dy }; out.domeKnob = { x: 0, y: dy + d.knob.y }; }
    if (o.plaque) { g.save(); g.translate(pl.plaque.x, pl.plaque.y); plaqueDraw(g, Object.assign({ size: PLAQUE_SET }, o.plaque), lw); g.restore(); out.plaque = { x: pl.plaque.x, y: pl.plaque.y }; }
    return out;
  }
  // the cake trolley (§8), origin = the ground centre, handle at the back (left; flip to push left). t: wheels turn on 2s
  // (wheels: revs/s, default 1; false = still). -> {handleF, handleB, top (the shelf), cake, front}
  function cakeTrolleyDraw(g, o, lw) {
    const f = Math.floor((o.t || 0) * 12 + 1e-6), rps = o.wheels === false ? 0 : (typeof o.wheels === 'number' ? o.wheels : 1), ang = f / 12 * TAU * rps;
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    const frame = col(o.frame, 'white'), shelf = col(o.shelf, 'cream'), sT = -262, sB = -112, L = 150;
    for (const x of [-140, 140]) epPoly(g, [[x - 5, -40], [x + 5, -40], [x + 5, sT], [x - 5, sT]], frame);
    g.save(); g.lineWidth = lw * 4.4; g.beginPath(); g.moveTo(-140, sT + 6); g.quadraticCurveTo(-146, sT - 40, -172, sT - 56); g.stroke(); g.lineWidth = lw * 2.4; g.strokeStyle = frame; g.stroke(); g.restore();
    g.fillStyle = frame; g.beginPath(); g.arc(-174, sT - 58, 11, 0, TAU); g.fill(); g.stroke();
    for (const y of [sB, sT]) { rr(g, -L, y - 7, 2 * L, 14, 4); g.fillStyle = shelf; g.fill(); g.stroke(); }
    for (const x of [-124, 124]) {
      epPoly(g, [[x - 7, -40], [x + 7, -40], [x + 5, -26], [x - 5, -26]], frame);
      g.fillStyle = C.black; g.beginPath(); g.arc(x, -22, 22, 0, TAU); g.fill(); g.stroke();
      g.save(); g.strokeStyle = frame; g.lineWidth = lw * 0.9; for (let i = 0; i < 3; i++) { const a2 = ang + i * TAU / 3; seg(g, x, -22, x + Math.cos(a2) * 16, -22 + Math.sin(a2) * 16); } g.restore();
      g.fillStyle = frame; g.beginPath(); g.arc(x, -22, 5, 0, TAU); g.fill(); g.stroke();
    }
    let ck = null; if (o.cake !== false) { g.save(); g.translate(8, sT - 7); ck = cakeDraw(g, { sag: o.sag || 0, seed: o.seed }, lw); g.restore(); }
    return { handleF: { x: -176, y: sT - 58 }, handleB: { x: -168, y: sT - 62 }, top: { x: 8, y: sT - 7 }, cake: ck ? { x: 8 + ck.top.x, y: sT - 7 + ck.top.y } : null, front: { x: L, y: -22 } };
  }
  // the voucher (§8, §11): wordless, cream, a perforated stub, a cake slice and a cup; 360 x 198, origin = its centre.
  // fade 0-1 washes it grey and away (expiry). Every call draws the same card. -> {centre, stub, stamp, w, h}
  function voucherDraw(g, o, lw) {
    const k = 1.2, f = cl01(o.fade), [cw, ch] = CARD_SIZE.voucher;
    const paint = q => { q.save(); q.scale(k, k); q.strokeStyle = C.black; inviteCardDraw(q, { kind: 'voucher' }, lw / k); q.restore(); };
    if (f <= 0) paint(g);
    else if (f < 1) {
      const m = g.getTransform(), sc = Math.max(1, Math.hypot(m.a, m.b)), pd = 8 + lw * 2, W2 = cw * k / 2 + pd, H2 = ch * k / 2 + pd;
      const bw = Math.ceil(2 * W2 * sc), bh = Math.ceil(2 * H2 * sc), buf = epBuf(4, bw, bh), q = buf._g;
      q.setTransform(sc, 0, 0, sc, W2 * sc, H2 * sc); q.lineCap = 'round'; q.lineJoin = 'round'; paint(q);
      g.save(); g.globalAlpha *= 1 - f; if ('filter' in g) g.filter = `grayscale(${Math.min(1, f * 1.6).toFixed(3)})`; g.drawImage(buf, -W2, -H2, 2 * W2, 2 * H2); g.restore();
    }
    return { centre: { x: 0, y: 0 }, stub: { x: (-cw / 2 + 37) * k, y: 0 }, stamp: { x: 40 * k, y: 0 }, w: cw * k, h: ch * k };
  }
  // the counter bell (§8-11), origin = the base's bottom centre, 124 wide. ring 0-1 = one ring in 6 drawings (the
  // plunger down, the dome wobbling, two ring lines each side going out and fading); outside 0..1 it sits. -> {top, dome, base, lines}
  function bellDraw(g, o, lw) {
    const rg = o.ring, on = rg != null && rg >= 0 && rg < 1, d = on ? Math.min(5, Math.floor(rg * 6 + 1e-6)) : -1;
    const brass = col(o.colour, 'butter'), base = col(o.base, 'black'), press = d === 0 ? 5 : d === 1 ? 2 : 0, wob = on ? [-0.09, 0.075, -0.055, 0.035, -0.018, 0.006][d] : 0;
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    rr(g, -62, -18, 124, 18, 7); g.fillStyle = base; g.fill(); g.stroke();
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.35; g.lineWidth = lw * 0.8; seg(g, -50, -12, 40, -12); g.restore();
    g.save(); g.translate(0, -18); g.rotate(wob);
    g.beginPath(); g.ellipse(0, 0, 52, 48, 0, Math.PI, TAU); g.closePath(); g.fillStyle = brass; g.fill(); g.stroke();
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.55; g.lineWidth = lw * 1.4; g.beginPath(); g.ellipse(0, 0, 38, 36, 0, Math.PI * 1.17, Math.PI * 1.42); g.stroke(); g.restore();
    rr(g, -3.5, -60 + press, 7, 13, 2); g.fillStyle = brass; g.fill(); g.stroke();
    g.beginPath(); g.ellipse(0, -61 + press, 11, 4.5, 0, 0, TAU); g.fill(); g.stroke();
    g.restore();
    const lines = [];
    if (on) {
      g.save(); g.strokeStyle = col(o.lines, 'black'); g.lineWidth = lw * 1.2; g.globalAlpha *= 1 - d / 7;
      for (const c of [-0.62, -Math.PI + 0.62]) for (let i = 0; i < 2; i++) { const R = 66 + d * 11 + i * 16; g.beginPath(); g.arc(0, -40, R, c - 0.2, c + 0.2); g.stroke(); lines.push({ x: Math.cos(c) * R, y: -40 + Math.sin(c) * R }); }
      g.restore();
    }
    return { top: { x: 0, y: -66 + press }, dome: { x: 0, y: -66 }, base: { x: 0, y: 0 }, lines };
  }
  // a plate with a slice of cake, a little from above (the café counter; the fork's spot is above it). -> {fork, top}
  function slicePlateDraw(g, o, lw) {
    const rx = 85, ry = 30;
    g.fillStyle = col('white'); g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, Math.PI); g.lineTo(-rx, -ry - 4); g.fill();
    g.beginPath(); g.ellipse(0, -ry, rx * 0.86, 4, 0, 0, Math.PI); g.stroke();
    g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, TAU); g.fill(); g.stroke();
    g.save(); g.lineWidth = lw * 0.7; g.globalAlpha *= 0.55; g.beginPath(); g.ellipse(0, -ry - 4, rx * 0.62, ry * 0.6, 0, 0, TAU); g.stroke(); g.restore();
    epPoly(g, [[-48, -36], [44, -36], [44, -86], [-48, -52]], col('butter'));
    g.save(); g.strokeStyle = col('tomato'); g.lineWidth = lw * 1.5; seg(g, -44, -45, 42, -62); g.restore();
    epPoly(g, [[-48, -52], [44, -86], [56, -92], [-40, -60]], col('white'));
    epPoly(g, [[44, -36], [56, -42], [56, -92], [44, -86]], col('cream'));
    g.fillStyle = col('tomato'); g.beginPath(); g.arc(30, -96, 8, 0, TAU); g.fill(); g.stroke();
    return { fork: { x: 0, y: -128 }, top: { x: 0, y: -104 } };
  }
  // shelf goods, wordless and plain (nothing French): a bun, a stack of cookies, a muffin, a round loaf. origin = shelf top
  function pastryDraw(g, kind, lw) {
    g.strokeStyle = C.black; g.lineWidth = lw;
    if (kind === 'bun') { g.beginPath(); g.ellipse(0, 0, 24, 20, 0, Math.PI, TAU); g.closePath(); g.fillStyle = col('butter'); g.fill(); g.stroke(); g.save(); g.strokeStyle = col('white'); g.lineWidth = lw * 1.4; g.globalAlpha *= 0.8; g.beginPath(); g.ellipse(0, -2, 15, 11, 0, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); g.restore(); }
    else if (kind === 'cookies') { for (let i = 0; i < 3; i++) { rr(g, -22, -9 - i * 9, 44, 9, 4); g.fillStyle = col('cream'); g.fill(); g.stroke(); } g.fillStyle = col('black'); for (const [dx, dy] of [[-10, -22], [4, -23], [13, -21]]) { g.beginPath(); g.arc(dx, dy, 1.6, 0, TAU); g.fill(); } }
    else if (kind === 'muffin') { epPoly(g, [[-16, 0], [16, 0], [20, -26], [-20, -26]], col('white')); g.save(); g.globalAlpha *= 0.5; g.lineWidth = lw * 0.7; for (const dx of [-10, -3, 4, 11]) seg(g, dx, -3, dx * 1.2, -23); g.restore(); g.beginPath(); g.moveTo(-23, -26); g.bezierCurveTo(-26, -52, 26, -52, 23, -26); g.closePath(); g.fillStyle = col('butter'); g.fill(); g.stroke(); g.fillStyle = col('violet'); for (const [dx, dy] of [[-9, -34], [6, -39], [12, -30], [-2, -30]]) { g.beginPath(); g.arc(dx, dy, 2.6, 0, TAU); g.fill(); } }
    else { g.beginPath(); g.moveTo(-44, 0); g.lineTo(44, 0); g.bezierCurveTo(52, -8, 46, -38, 26, -40); g.lineTo(-26, -40); g.bezierCurveTo(-46, -38, -52, -8, -44, 0); g.closePath(); g.fillStyle = col('butter'); g.fill(); g.stroke(); g.save(); g.lineWidth = lw * 0.9; for (const dx of [-20, 0, 20]) seg(g, dx - 7, -16, dx + 7, -32); g.restore(); }
  }

  // ------------------------------------------------------------------ §9-11 (Look): fork, bell -> phone, plate under glass,
  // the appointment block, and the phone's notification
  const NOTIF = { body: '#1B1820', screen: '#26323F', glow: '#86CFEA', tape: '#D9783F', bar: '#B8B0A4' };   // glow: this notification only
  const lerpHex = (a, b, t) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
  function devScale(g) { const m = g.getTransform(); return Math.max(1e-6, Math.hypot(m.a, m.b)); }
  // a soft glow: the path filled in the glow colour through a blur sized in local units (falls back to plain alpha)
  function softGlow(g, path, r, a, c) {
    if (a <= 0) return; g.save(); g.globalAlpha *= a; g.fillStyle = c || NOTIF.glow;
    if ('filter' in g) g.filter = `blur(${(r * devScale(g)).toFixed(2)}px)`;
    g.fill(path); g.restore();
  }
  const rrPath = (x, y, w, h, r) => { const p = new Path2D(); p.moveTo(x + r, y); p.arcTo(x + w, y, x + w, y + h, r); p.arcTo(x + w, y + h, x, y + h, r); p.arcTo(x, y + h, x, y, r); p.arcTo(x, y, x + w, y, r); p.closePath(); return p; };
  // the moving-box pictogram (wordless): a cream carton, flaps shut, burnt tape over the top and down the front.
  // origin = its centre, sz = its width
  function boxPicto(g, sz, lw) {
    const k = sz / 100; g.save(); g.scale(k, k); g.lineWidth = lw / k; g.strokeStyle = C.black; g.lineJoin = 'round';
    epPoly(g, [[-46, -14], [46, -14], [46, 44], [-46, 44]], col('cream'));
    epPoly(g, [[-46, -14], [-30, -40], [62, -40], [46, -14]], col('cream')); epPoly(g, [[46, -14], [62, -40], [62, 20], [46, 44]], col('cream'));
    g.save(); g.globalAlpha *= 0.16; g.fillStyle = C.black; g.beginPath(); g.moveTo(46, -14); g.lineTo(62, -40); g.lineTo(62, 20); g.lineTo(46, 44); g.closePath(); g.fill(); g.restore();
    epPoly(g, [[3, -40], [17, -40], [7, -14], [-7, -14]], NOTIF.tape); epPoly(g, [[-7, -14], [7, -14], [7, 12], [-7, 12]], NOTIF.tape);
    g.restore();
  }
  // the phone, front view, with a notification (Look, §11; the design of Look B's A1 screen): the base phone's body,
  // screen and notch exactly (48 x 96 at s = 1, screen 40 x 82, ink #1B1820), the screen dark slate #26323F. notif.u
  // 0-.5: a white card (33 x 21, the moving-box pictogram: a cream carton, burnt tape; two grey bars) slides down from
  // under the notch in 2 drawings and lands with a squash (the 3rd), then holds; the #86CFEA glow comes up round the card,
  // the screen edge and the phone (halo: false drops the outer halo), breathing on t. notif.u 0 = the dark screen,
  // no card. v2: the glow is flat by default (crisp rings + buzz lines, below); soft: true = the v1 soft glow, where
  // bloom = alpha of a wide soft glow behind it (Look B's glow(): centre 32 above the phone's, r 104; .42 at A1).
  // -> {screen, notif {x, y, w, h, d}, pictogram, grip}
  const NOTIF_CARD = { y: -23.5, w: 33, h: 21, r: 5 }, NOTIF_D = [[-15, 0.97, 1.07, 0.45], [-4, 0.98, 1.04, 0.75], [1.4, 1.07, 0.86, 1], [0, 1, 1, 1]];
  // the flat glow (v2 default): [pad, stroke width] round the body (local units, scale with the phone); width 0 = a flat
  // band hugging the body. Buzz lines: the café bell's ring lines (two arcs a side, stepping out and fading), round the phone.
  const NOTIF_RING = [[3.5, 0], [9, 2.2], [15, 1.5]], NOTIF_BUZZ = { cy: -22, r: 50, step: 7, gap: 12 };
  const notifRingPath = pad => rrPath(-24 - pad, -48 - pad, 48 + 2 * pad, 96 + 2 * pad, 10 + pad);
  function notifPhoneDraw(g, o, lw) {
    const n = o.notif || {}, u = typeof n === 'object' ? +(n.u == null ? 1 : n.u) : 1, d = u <= 0 ? -1 : u < 1 / 6 ? 0 : u < 2 / 6 ? 1 : u < 0.5 ? 2 : 3;
    const f = F12(o.t || 0), br = d === 3 ? [1, 0.93, 0.86, 0.93][Math.floor(f / 2) % 4] : 1, gl = Math.max(d < 0 ? 0 : NOTIF_D[d][3] * br, o._glow || 0), soft = !!o.soft;
    if (soft && o.bloom > 0) { const gr = g.createRadialGradient(0, -32, 0, 0, -32, 104); gr.addColorStop(0, hexA(NOTIF.glow, Math.min(1, o.bloom))); gr.addColorStop(1, hexA(NOTIF.glow, 0)); g.fillStyle = gr; g.beginPath(); g.arc(0, -32, 104, 0, TAU); g.fill(); }
    const body = rrPath(-24, -48, 48, 96, 10), scr = rrPath(-20, -41, 40, 82, 6);
    if (o.halo !== false && soft) softGlow(g, rrPath(-27, -51, 54, 102, 13), 11, 0.9 * gl);   // the halo round the phone
    const nRo = o.rings == null ? null : Math.max(0, Math.min(3, Math.floor(+o.rings || 0)));
    if (o.halo !== false && !soft && (nRo == null ? gl > 0 : nRo > 0)) {   // flat: 1-3 crisp rings (one per card drawing; all three once it lands; rings: n sets it), breathing on 2s
      const nR = nRo != null ? nRo : o._glow ? 3 : Math.min(3, d + 1), p = d === 3 || nRo != null ? [0, 1, 2, 1][Math.floor(f / 2) % 4] : 0;
      g.save(); g.fillStyle = g.strokeStyle = NOTIF.glow;
      for (let i = 0; i < nR; i++) { const [pad, w] = NOTIF_RING[i], path = notifRingPath(pad + p * 0.6 * i); if (w) { g.lineWidth = w; g.stroke(path); } else g.fill(path); }
      g.restore();
    }
    g.fillStyle = col(o.colour, 'black'); g.fill(body);
    g.save(); g.clip(scr); g.globalAlpha *= o._screen == null ? 1 : o._screen;
    g.fillStyle = NOTIF.screen; g.fillRect(-20, -41, 40, 82);
    if (o.tiles) { g.save(); g.globalAlpha *= 0.1; g.fillStyle = C.white; for (let j = 0; j < 4; j++) for (let i = 0; i < 3; i++) g.fill(rrPath(-14 + i * 11, -2 + j * 11, 7, 7, 2)); g.restore(); }
    if (gl > 0 && soft) { g.save(); g.globalAlpha *= 0.85 * gl; g.strokeStyle = NOTIF.glow; g.lineWidth = 3.2; if ('filter' in g) g.filter = `blur(${(2.2 * devScale(g)).toFixed(2)}px)`; g.stroke(scr); g.restore(); }   // the screen edge
    if (gl > 0 && !soft) { g.save(); g.strokeStyle = NOTIF.glow; g.lineWidth = 2.4; g.stroke(scr); g.restore(); }   // flat: a crisp inner edge
    let card = null;
    if (d >= 0) {
      const [dy, sx, sy] = NOTIF_D[d], cy = NOTIF_CARD.y + dy, w = NOTIF_CARD.w, h = NOTIF_CARD.h;
      g.save(); g.translate(0, cy); g.scale(sx, sy);
      if (soft) {
        g.save(); g.globalAlpha *= 0.55 * gl; g.fillStyle = NOTIF.glow; g.fill(rrPath(-w / 2 - 2, -h / 2 - 2, w + 4, h + 4, NOTIF_CARD.r + 1)); g.restore();
        softGlow(g, rrPath(-w / 2 - 2, -h / 2 - 2, w + 4, h + 4, NOTIF_CARD.r + 2), 3, gl);
      } else { g.fillStyle = NOTIF.glow; g.fill(rrPath(-w / 2 - 2, -h / 2 - 2, w + 4, h + 4, NOTIF_CARD.r + 1)); }   // flat: a crisp glow border
      const cp = rrPath(-w / 2, -h / 2, w, h, NOTIF_CARD.r); g.fillStyle = col('white'); g.fill(cp);
      g.save(); g.translate(-8.5, 0.6); boxPicto(g, 12.5, Math.max(lw * 0.55, 0.6)); g.restore();
      g.fillStyle = 'rgba(27,24,32,.22)'; g.fill(rrPath(1, -4.5, 12, 3, 1.5)); g.fill(rrPath(1, 1.5, 9, 3, 1.5));
      g.restore();
      card = { x: 0, y: cy, w: w * sx, h: h * sy, d };
    }
    g.restore();
    g.fillStyle = col(o.colour, 'black'); rr(g, -7, -41, 14, 5, 2.5); g.fill();
    // flat: buzz lines. buzz (default) = while the card is in (from its landing), out over 3 steps on 2s then 3 still;
    // buzz 0-1 = one buzz in 6 drawings, the café bell's ring timing (step it yourself); false = none
    const bz = o.buzz; let bd = -1;
    if (!soft) { if (typeof bz === 'number') bd = bz >= 0 && bz < 1 ? Math.min(5, Math.floor(bz * 6 + 1e-6)) : -1; else if (bz !== false && d >= 2) { const st = Math.floor(f / 2) % 6; bd = st < 3 ? st * 2 : -1; } }
    if (bd >= 0) {
      const B = NOTIF_BUZZ; g.save(); g.strokeStyle = col(o.lines, NOTIF.glow); g.lineWidth = Math.max(lw * 1.2, 1.1); g.lineCap = 'round'; g.globalAlpha *= 1 - bd / 7;
      for (const c of [-0.62, -Math.PI + 0.62]) for (let i = 0; i < 2; i++) { const R = B.r + bd * B.step + i * B.gap; g.beginPath(); g.arc(0, B.cy, R, c - 0.2, c + 0.2); g.stroke(); }
      g.restore();
    }
    const out = { screen: { x: 0, y: 0, w: 40, h: 82 }, grip: { x: 0, y: 30 } };
    if (card) { out.notif = card; out.pictogram = { x: -8.5 * card.w / NOTIF_CARD.w, y: card.y }; }
    return out;
  }
  // the café bell becomes the phone (§11), origin = the bell's base bottom (as counterBell). to: {x, y, s, rot} = where
  // the phone ends (page px; default {x, y: y - 60 s, s: 1.25 s}). u 0 = counterBell(g, x, y, s, {}); u 1 =
  // phone(g, to.x, to.y, to.s, {notif: {u: 1}, rot: to.rot, t, bloom, halo}), call for call. With the ring (default):
  // .0-.2 the bell rings once; .2-.38 the dome flattens onto its base into a brass slab; .38-.62 the slab rises, travels
  // and grows into the phone's body (brass to ink, the base melting away) while the ring lines draw in round it, turn
  // glow-blue and become the halo; .62 the screen lights; then the card slides in and lands by .92. ring: false (it has
  // rung already): flatten .0-.22, rise .22-.5, card lands by .8. Step u yourself (on 2s; 8 drawings work).
  const B2P = { y: -60, k: 1.25 };
  function outlinePts(segs, n) {   // resample a polyline (dense) to n points by arclength
    const L = [0]; for (let i = 1; i < segs.length; i++) L.push(L[i - 1] + Math.hypot(segs[i][0] - segs[i - 1][0], segs[i][1] - segs[i - 1][1]));
    const T = L[L.length - 1], out = []; let j = 1;
    for (let i = 0; i < n; i++) { const s0 = T * i / n; while (j < L.length - 1 && L[j] < s0) j++; const a = segs[j - 1], b = segs[j], t = (s0 - L[j - 1]) / Math.max(1e-9, L[j] - L[j - 1]); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    return out;
  }
  function arcPts(cx, cy, rx, ry, a0, a1, m) { const o = []; for (let i = 0; i <= m; i++) { const a = a0 + (a1 - a0) * i / m; o.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return o; }
  const rrPts = (x0, y0, x1, y1, r) => outlinePts([[(x0 + x1) / 2, y1], [x0 + r, y1]].concat(arcPts(x0 + r, y1 - r, r, r, Math.PI / 2, Math.PI, 8), arcPts(x0 + r, y0 + r, r, r, Math.PI, Math.PI * 1.5, 8), arcPts(x1 - r, y0 + r, r, r, -Math.PI / 2, 0, 8), arcPts(x1 - r, y1 - r, r, r, 0, Math.PI / 2, 8), [[(x0 + x1) / 2, y1]]), 120);
  const B2P_DOME = outlinePts([[0, -18], [-52, -18]].concat(arcPts(0, -18, 52, 48, Math.PI, TAU, 60), [[0, -18]]), 120), B2P_SLAB = [-58, -36, 58, -14, 11];
  function bellToPhoneDraw(g, o, lw) {
    const u = cl01(o.u), P = o._P || [0, B2P.y], k = o._k || B2P.k, rot = o._rot || 0, brass = col(o.colour, 'butter'), rg = o.ring !== false;
    const T = rg ? { r: 0.2, f: 0.38, p: 0.62 } : { r: 0, f: 0.22, p: 0.5 };
    if (u < T.r) return bellDraw(g, { ring: u / T.r, colour: o.colour }, lw);
    if (u < T.p) {
      const e1 = ez01((u - T.r) / (T.f - T.r)), e2 = ez01((u - T.f) / (T.p - T.f)), eAll = ez01((u - T.r) / (T.p - T.r));
      const S = B2P_SLAB, Pb = [P[0] - 24 * k, P[1] - 48 * k, P[0] + 24 * k, P[1] + 48 * k, 10 * k], R5 = S.map((v, i) => v + (Pb[i] - v) * e2);
      let pts; if (u < T.f) { const sl = rrPts(...S); pts = B2P_DOME.map((p, i) => [p[0] + (sl[i][0] - p[0]) * e1, p[1] + (sl[i][1] - p[1]) * e1]); } else pts = rrPts(...R5);
      const cx = (R5[0] + R5[2]) / 2, cy = u < T.f ? -40 + 15 * e1 : (R5[1] + R5[3]) / 2, hw = (R5[2] - R5[0]) / 2, hh = u < T.f ? 30 : (R5[3] - R5[1]) / 2, kk = 1 + (k - 1) * e2;
      if (e2 < 0.45) { g.save(); g.globalAlpha *= 1 - e2 / 0.45; rr(g, -62, -18, 124, 18, 7); g.fillStyle = col(o.base, 'black'); g.fill(); g.strokeStyle = C.black; g.lineWidth = lw; g.stroke(); g.restore(); }   // the base melts away
      g.save(); if (rot && e2 > 0) { g.translate(cx, cy); g.rotate(rot * e2); g.translate(-cx, -cy); }
      const shape = new Path2D(); pts.forEach((p, i) => i ? shape.lineTo(p[0], p[1]) : shape.moveTo(p[0], p[1])); shape.closePath();
      if (o.soft) softGlow(g, shape, 11 * k * e2, 0.9 * e2);
      else if (e2 > 0) { g.save(); g.strokeStyle = NOTIF.glow; g.lineJoin = 'round'; g.lineWidth = 2 * NOTIF_RING[0][0] * kk * e2; g.stroke(shape); g.restore(); }   // flat: the band grows round it
      g.fillStyle = lerpHex(brass, NOTIF.body, e2); g.fill(shape); g.strokeStyle = C.black; g.lineWidth = lw * (1 - 0.6 * e2); g.stroke(shape);
      if (e1 < 1) { g.save(); g.globalAlpha *= 0.55 * (1 - e1); g.strokeStyle = C.white; g.lineWidth = lw * 1.4; g.beginPath(); g.ellipse(0, -18, 38, 36 * (1 - 0.6 * e1), 0, Math.PI * 1.17, Math.PI * 1.42); g.stroke(); g.restore(); }   // the brass glint goes
      if (e1 < 1) { const ty = -66 + 34 * e1; g.save(); g.globalAlpha *= 1 - e1; rr(g, -3.5, ty + 6, 7, 13 * (1 - e1) + 1, 2); g.fillStyle = brass; g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, ty + 5, 11, 4.5, 0, 0, TAU); g.fill(); g.stroke(); g.restore(); }   // the plunger presses in
      // the ring lines: drawn back in round the shape, black -> glow, thicker, then dissolved into the halo
      g.save(); g.lineCap = 'round'; g.strokeStyle = lerpHex('#1B1820', NOTIF.glow, Math.min(1, eAll * 1.5)); g.lineWidth = lw * (1.2 + eAll * 1.4) * kk; const ra = Math.min(1, eAll * 4) * (1 - ez01((eAll - 0.7) / 0.3)); g.globalAlpha *= o.soft ? ra : ra >= 0.5 ? 1 : 0;   // flat: on or off, no fading ghost
      for (const c of [-0.62, -Math.PI + 0.62]) for (let i = 0; i < 2; i++) { const pad = (26 - 12 * eAll + i * (13 - 5 * eAll)) * kk, sp = 0.3 + eAll * 0.45; g.beginPath(); g.ellipse(cx, cy, hw + pad, hh + pad, 0, c - sp, c + sp); g.stroke(); }
      g.restore(); g.restore();
      return { top: { x: cx, y: R5[1] }, centre: { x: cx, y: cy } };
    }
    g.save(); g.translate(P[0], P[1]); if (rot) g.rotate(rot); g.scale(k, k);
    const a = notifPhoneDraw(g, { notif: { u: (u - T.p) / 0.6 }, t: o.t, colour: o.phoneColour, halo: o.halo, bloom: o.bloom, soft: o.soft, buzz: o.buzz, lines: o.lines, rings: o.rings, _glow: 1, _screen: u < T.p + 0.05 ? 0.55 : 1 }, lw / k);
    g.restore();
    const cs = Math.cos(rot), sn = Math.sin(rot), m = p => p && Object.assign({}, p, { x: P[0] + (p.x * cs - p.y * sn) * k, y: P[1] + (p.x * sn + p.y * cs) * k, w: p.w != null ? p.w * k : undefined, h: p.h != null ? p.h * k : undefined });
    return { screen: m(a.screen), notif: m(a.notif), pictogram: m(a.pictogram), grip: m(a.grip), centre: { x: P[0], y: P[1] } };
  }
  // a dessert fork in 3/4 (§9), hovering: origin = the tines' tips; the handle goes up and right (tilt, rad, added to
  // rot; default .45). t: a hover bob (the tips 0-4 px above the origin over 2 s, on 2s) with a small hesitant wobble;
  // tap 0-1: one tap in 4 drawings (up 12, down 4, contact: the tips on the origin, rebound 7; no bob while tapping);
  // dip 0-1 sinks it 34 px below (into a slice). 152 long at s = 1. -> {tines (where the tips are now), grip, end}
  function forkHoverDraw(g, o, lw) {
    const tp = o.tap != null && o.tap >= 0 && o.tap < 1 ? [-12, -4, 0, -7][Math.min(3, Math.floor(o.tap * 4 + 1e-6))] : null;
    const f = F12(o.t || 0), ph = Math.floor(f / 2) / 12 * TAU, bob = o.t == null || tp != null ? 0 : -2 - 2 * Math.cos(ph), dip = cl01(o.dip) * 34, wob = o.t == null || tp != null ? 0 : 0.035 * Math.sin(ph * 2 + 0.7);
    const tilt = (o.tilt == null ? 0.45 : o.tilt) + wob + (tp === 0 ? 0.03 : 0), ty = bob + dip + (tp || 0);
    g.save(); g.translate(0, ty); g.rotate(tilt); g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    const metal = col(o.colour, 'white');
    const handle = 'M -3 -58 C -3.2 -80 -6.6 -120 -6.8 -140 Q -6.8 -153 0 -153 Q 6.8 -153 6.8 -140 C 6.6 -120 3.2 -80 3 -58 Z';
    const head = 'M -3 -58 L -3 -46 C -5 -42 -9.6 -38 -9.8 -31 L -9.8 -6 Q -9.8 0 -7.2 0 Q -5.3 0 -5.3 -4 L -5.3 -27 L -2.3 -27 L -2.3 -2 Q -2.3 1 0 1 Q 2.3 1 2.3 -2 L 2.3 -27 L 5.3 -27 L 5.3 -4 Q 5.3 0 7.2 0 Q 9.8 0 9.8 -6 L 9.8 -31 C 9.6 -38 5 -42 3 -46 L 3 -58 Z';
    g.save(); g.translate(1.9, -0.9); epShape(g, handle, metal); epShape(g, head, metal); g.restore();   // the edge: the thickness seen in 3/4
    g.save(); g.translate(1.9, -0.9); g.fillStyle = C.black; g.globalAlpha *= 0.22; g.fill(pth(handle)); g.fill(pth(head)); g.restore();
    epShape(g, handle, metal); epShape(g, head, metal);
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.85; g.lineWidth = lw * 0.9; g.beginPath(); g.moveTo(-3.6, -128); g.quadraticCurveTo(-4.2, -100, -1.8, -74); g.stroke(); g.beginPath(); g.moveTo(-7, -26); g.lineTo(-7, -9); g.stroke(); g.restore();
    g.save(); g.globalAlpha *= 0.4; g.lineWidth = lw * 0.6; g.beginPath(); g.moveTo(-6.5, -34); g.quadraticCurveTo(0, -37, 6.5, -34); g.stroke(); g.restore();   // the head's curve
    g.restore();
    const R = (x, y) => ({ x: x * Math.cos(tilt) - y * Math.sin(tilt), y: ty + x * Math.sin(tilt) + y * Math.cos(tilt) });
    return { tines: R(0, 0), grip: R(0, -118), end: R(0, -153) };
  }
  // an empty plate under glass (§11). origin = the surface the plate stands on (a floor tile); dome 0 (held domeFrom,
  // default 320, up) .. 1 (down) | false; crumbs: true leaves three; line = the dome's edge (default white). At s = 1 the
  // plate is 170 wide and the dome 216 (s .7 = a 150 dome). plinth: true stands it on the cake's plinth instead (origin
  // = the floor; fill/line/panel/plaque as cakeDisplay). -> {top, plate, dome, domeKnob, plaque}
  function emptyPlateTopDraw(g, o, lw) {   // a plate a little from above, origin = its foot
    const rx = 85, ry = 30;
    g.fillStyle = col(o.plate, 'white'); g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, Math.PI); g.lineTo(-rx, -ry - 4); g.fill();
    g.beginPath(); g.ellipse(0, -ry, rx * 0.86, 4, 0, 0, Math.PI); g.stroke();
    g.beginPath(); g.ellipse(0, -ry - 4, rx, ry, 0, 0, TAU); g.fill(); g.stroke();
    g.save(); g.lineWidth = lw * 0.7; g.globalAlpha *= 0.55; g.beginPath(); g.ellipse(0, -ry - 4, rx * 0.62, ry * 0.6, 0, 0, TAU); g.stroke(); g.restore();
    g.save(); g.strokeStyle = C.white; g.globalAlpha *= 0.8; g.lineWidth = lw * 1.2; g.beginPath(); g.ellipse(0, -ry - 4, rx * 0.8, ry * 0.76, 0, Math.PI * 1.1, Math.PI * 1.35); g.stroke(); g.restore();
    if (o.crumbs) { g.fillStyle = col('butter'); for (const [cx, cy, r] of [[14, -30, 2.6], [22, -27, 1.8], [-8, -26, 2]]) { g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fill(); g.lineWidth = lw * 0.5; g.stroke(); } g.lineWidth = lw; }
    return { centre: { x: 0, y: -ry - 4 } };
  }
  function plateUnderGlassDraw(g, o, lw) {
    const pl = o.plinth ? plinthDraw(g, { h: EP01.PLINTH_H, w: 220, line: o.line, fill: o.fill == null ? 'bottle' : o.fill, panel: o.panel }, lw) : { top: { x: 0, y: 0 } }, top = pl.top.y;
    g.save(); g.translate(0, top); g.strokeStyle = C.black; g.lineWidth = lw; const p = emptyPlateTopDraw(g, o, lw); g.restore();
    const out = { top: { x: 0, y: top }, plate: { x: 0, y: top + p.centre.y } };
    if (o.dome !== false) { const dm = o.dome == null || o.dome === true ? 1 : cl01(o.dome), dy = top - (1 - dm) * (o.domeFrom == null ? 320 : +o.domeFrom); g.save(); g.translate(0, dy); const d = glassDomeDraw(g, { line: o.line, t: o.t }, lw); g.restore(); out.dome = { x: 0, y: dy }; out.domeKnob = { x: 0, y: dy + d.knob.y }; }
    if (o.plaque && pl.plaque) { g.save(); g.translate(pl.plaque.x, pl.plaque.y); plaqueDraw(g, Object.assign({ size: PLAQUE_SET }, o.plaque), lw); g.restore(); out.plaque = { x: pl.plaque.x, y: pl.plaque.y }; }
    return out;
  }
  // a slice of cake, wordless (the appointment's pictogram): a wedge side-on, origin = its centre, ~100 wide
  function slicePicto(g, lw) {
    g.strokeStyle = C.black; g.lineWidth = lw; g.lineJoin = 'round';
    epPoly(g, [[-46, 26], [42, 26], [42, -20], [-46, 4]], col('butter'));
    g.save(); g.strokeStyle = col('tomato'); g.lineWidth = lw * 1.8; seg(g, -42, 16, 38, 1); g.restore();
    epPoly(g, [[-46, 4], [42, -20], [50, -26], [-38, -4]], col('white'));
    epPoly(g, [[42, 26], [50, 20], [50, -26], [42, -20]], col('cream'));
    g.fillStyle = col('tomato'); g.beginPath(); g.arc(28, -34, 9, 0, TAU); g.fill(); g.stroke();
    epShape(g, 'M 30 -42 Q 36 -54 44 -50', null);
  }
  // the calendar appointment (§11): a salmon block (café salmon: it's the voucher's visit), a salmonDeep lip along the
  // bottom, a slice-of-cake pictogram. POPW.appointmentBlock(g, x, y, w, h, {lift 0-1 (picked up: a shadow drops,
  // it grows 4%), skew (rad, the lean while it's pushed), rot, alpha, lw}); x, y = its BOTTOM CENTRE (on the floor, or
  // a calendar cell's bottom middle). 230 x 160 on the floor, ~155 x 95 in a cell. -> {centre, x, y (bottom centre),
  // w, h, left (where a finger pushes), right, top (top centre: a mini voucher's bottom goes here)}
  function appointmentBlock(g, x0, y0, w, h, o) {
    o = o || {}; const x = x0 - w / 2, y = y0 - h, lw = o.lw || 2.5, lift = cl01(o.lift), cx = x0, cy = y + h / 2, r = Math.min(w, h) * 0.14;
    g.save(); g.globalAlpha *= o.alpha == null ? 1 : cl01(o.alpha); g.lineJoin = 'round'; g.lineCap = 'round';
    if (lift > 0) { g.save(); g.globalAlpha *= 0.22 * lift; g.fillStyle = C.black; rr(g, x + 6 * lift, y + 9 * lift, w, h, r); g.fill(); g.restore(); }
    g.translate(cx, y + h); if (o.rot) g.rotate(o.rot); if (o.skew) g.transform(1, 0, -Math.tan(o.skew), 1, 0, 0); const sc = 1 + 0.04 * lift; g.scale(sc, sc); g.translate(0, -lift * 6);
    g.strokeStyle = C.black; g.lineWidth = lw;
    rr(g, -w / 2, -h, w, h, r); g.fillStyle = SAL.salmon; g.fill();
    g.save(); rr(g, -w / 2, -h, w, h, r); g.clip(); g.fillStyle = SAL.deep; g.fillRect(-w / 2, -Math.max(5, h * 0.1), w, h); g.restore();
    rr(g, -w / 2, -h, w, h, r); g.stroke();
    const k = Math.min(w * 0.62, h * 0.62 * 1.25) / 100; g.save(); g.translate(0, -h * 0.53); g.scale(k, k); slicePicto(g, lw * 0.85 / k); g.restore();
    g.restore();
    return { centre: { x: cx, y: cy }, x: x0, y: y0, w, h, left: { x, y: cy }, right: { x: x + w, y: cy }, top: { x: cx, y: y - lift * 6 } };
  }

  // rubber stamp, Look's construction (sheet 07, as BDR.stamp): terracotta double rule, Lato Black caps +8%, seeded
  // wear cut out of the ink; with t (s since it lands) it slams in over 3 drawings (135% faint, 92%, 100%) and holds.
  // size = cap px: 56 is the on-screen read size at 1080p. rot (rad) or angle (deg, keep within -10..+6).
  function stampDraw(g, o, lw) {
    const text = String(o.text || 'NOT TODAY').toUpperCase(), s = o.size || 56, c = col(o.colour, 'tomato');
    const ang = o.rot != null ? o.rot : (o.angle == null ? -6 : o.angle) * Math.PI / 180;
    let sc = 1, a = 1; if (o.t != null) { const d = F12(o.t); if (o.t < 0 || d < 0) return null; sc = [1.35, 0.92, 1][Math.min(2, d)]; a = d === 0 ? 0.35 : 1; }
    const fnt = k => `900 ${s * k}px ${EP_STACK.sans}`, hasLS = 'letterSpacing' in g;
    g.save(); g.font = fnt(1); if (hasLS) g.letterSpacing = (0.08 * s) + 'px'; const w = g.measureText(text).width; g.restore();
    const bw = w + s * 1.1, bh = s * 1.55;
    g.save(); g.rotate(ang); g.scale(sc, sc); g.globalAlpha *= a;
    const cw = Math.ceil(bw + 20), ch = Math.ceil(bh + 20);
    const paint = (q, k) => {
      q.strokeStyle = c; q.fillStyle = c; q.lineWidth = s * 0.075 * k;
      rr(q, (-bw / 2) * k, (-bh / 2) * k, bw * k, bh * k, s * 0.18 * k); q.stroke();
      q.lineWidth = s * 0.035 * k; rr(q, (-bw / 2 + s * 0.13) * k, (-bh / 2 + s * 0.13) * k, (bw - s * 0.26) * k, (bh - s * 0.26) * k, s * 0.1 * k); q.stroke();
      q.font = fnt(k); if ('letterSpacing' in q) q.letterSpacing = (0.08 * s * k).toFixed(2) + 'px';
      q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(text, s * 0.04 * k, s * 0.05 * k);
    };
    if (typeof OffscreenCanvas !== 'undefined') {
      const off = new OffscreenCanvas(cw * 2, ch * 2), q = off.getContext('2d'); q.translate(cw, ch); paint(q, 2);
      const r = rng(o.seed == null ? text.length * 7919 : o.seed); q.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 70; i++) { q.globalAlpha = 0.35 + r() * 0.6; q.beginPath(); q.arc((r() - 0.5) * bw * 2, (r() - 0.5) * bh * 2, 0.8 + r() * 3.2, 0, TAU); q.fill(); }
      q.globalAlpha = 0.28; q.lineWidth = 5; q.lineCap = 'round';
      for (let i = 0; i < 2; i++) { const yy = (r() - 0.5) * bh * 1.4; q.beginPath(); q.moveTo(-bw, yy); q.lineTo(bw, yy + (r() - 0.5) * 20); q.stroke(); }
      g.drawImage(off, -cw / 2, -ch / 2, cw, ch);
    } else paint(g, 1);
    g.restore();
    return { w: bw, h: bh };
  }

  // ------------------------------------------------------------------ props: registered like the others (s, rot, flip, lw)
  const EP_PROPS = {
    shoe: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {   // anchors as {x, y} (page px), plus where the scuff goes
      const v = o.view || 'side', a = drawShoe(g, v, o, lw), out = {};
      for (const n in a) out[n] = { x: a[n][0], y: a[n][1] };
      const sc = SHOE_V[v] && SHOE_V[v].scuff; if (sc) out.scuff = { x: sc[0], y: sc[1] };
      return out;
    }),
    shoes: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => drawPair(g, Object.assign({ pose: o.battered ? 'kicked' : 'display' }, o), lw)),
    batteredShoes: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => drawPair(g, Object.assign({ pose: 'kicked' }, o, { battered: true }), lw)),
    shoeBox: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => { const a = drawShoeBox(g, typeof o.lid === 'string' ? Object.assign({}, o, { lid: boxLid(o.lid) }) : o, lw); const hit = o.impact != null ? o.impact : BOX_HIT[o.lid]; if (hit) boxImpact(g, o.impactColour, lw, hit); return a; }),
    vitrine: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => vitrineDraw(g, o, lw)),
    plinth: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => plinthDraw(g, o, lw)),
    pedestal: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => pedestalDraw(g, o, lw)),
    velvetCushion: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => o.view === 'threeQuarter' ? velvetCushion34(g, o, lw) : velvetCushionDraw(g, o, lw)),
    velvetRope: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => velvetRopeDraw(g, o, lw)),
    plaque: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => plaqueDraw(g, o, lw)),
    wineBottle: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => wineBottleDraw(g, o, lw)),
    notebook: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => notebookDraw(g, o, lw)),
    mockTicket: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => mockTicketDraw(g, o, lw)),
    emptySeats: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => emptySeatsDraw(g, o, lw)),
    hobbySupplies: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => hobbyDraw(g, o, lw)),
    invitation: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => invitationDraw(g, o, lw)),
    stamp: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => stampDraw(g, o, lw)),
    lightSwitch: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => lightSwitchDraw(g, o, lw)),
    inviteCard: (g, x, y, s, o) => { const p = o && o.pose; return prop(g, x, y, s, p ? Object.assign({}, o, { rot: (o.rot || 0) + p.rot, sx: p.sx, sy: p.sy, skew: p.skew }) : o, (g, o, lw) => inviteCardDraw(g, o, lw)); },
    birthdayPop: popProp(birthdayPopDraw),
    dinnerPop: popProp(dinnerPopDraw),
    bottleTurn: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => bottleTurnDraw(g, o, lw)),
    cork: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => corkDraw(g, o, lw)),
    candleTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => candleTopDraw(g, o, lw)),
    flowerTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => flowerTopDraw(g, o, lw)),
    cushionTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => cushionTopDraw(g, o, lw)),
    dinnerTop: (g, x, y, s, o) => seatScale(prop(g, x, y, s, o, (g, o, lw) => dinnerTopDraw(g, o, lw)), s, o),
    corkToTable: (g, x, y, s, o) => seatScale(prop(g, x, y, s, o, (g, o, lw) => corkToTableDraw(g, o, lw)), s, o),
    laundryHeap: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => laundryHeapDraw(g, o, lw)),
    groceryBags: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => groceryBagsDraw(g, o, lw)),
    emailStack: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => emailStackDraw(g, o, lw)),
    emptyPlate: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => emptyPlateDraw(g, o, lw)),
    movingCard: (g, x, y, s, o) => { const p = o && o.pose; return prop(g, x, y, s, Object.assign({}, p ? Object.assign({}, o, { rot: (o.rot || 0) + p.rot, sx: p.sx, sy: p.sy, skew: p.skew }) : o, { kind: 'moving' }), (g, o, lw) => inviteCardDraw(g, o, lw)); },
    cloud: (g, x, y, s, o) => { const a = prop(g, x, y, s, o, (g, o, lw) => lavenderCloudDraw(g, o, lw)); a.seat.floor = a.seat.y + a.seat.floorDy * (s || 1); delete a.seat.floorDy; return a; },
    columnCarry: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => columnCarryDraw(g, o, lw)),
    drill: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => drillDraw(g, o, lw)),
    cake: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => cakeDraw(g, o, lw)),
    glassDome: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => glassDomeDraw(g, o, lw)),
    cakeDisplay: (g, x, y, s, o) => prop(g, x, y, s, Object.assign({ lw: 2.75 }, o), (g, o, lw) => cakeDisplayDraw(g, o, lw)),
    cakeTrolley: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => cakeTrolleyDraw(g, o, lw)),
    voucher: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => voucherDraw(g, o, lw)),
    counterBell: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => bellDraw(g, o, lw)),
    slicePlate: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => slicePlateDraw(g, o, lw)),
    pastry: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => { pastryDraw(g, o.kind || 'bun', lw); return { top: { x: 0, y: -40 } }; }),
    forkHover: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => forkHoverDraw(g, o, lw)),
    bellToPhone: (g, x, y, s, o) => { o = o || {}; s = s || 1; const u = cl01(o.u), to = Object.assign({ x, y: y + B2P.y * s, s: B2P.k * s, rot: 0 }, o.to);
      if (u <= 0) return PROPS.counterBell(g, x, y, s, Object.assign({}, o, { ring: undefined }));
      if (u >= 1) return PROPS.phone(g, to.x, to.y, to.s, Object.assign({}, o, { notif: { u: 1 }, rot: to.rot, colour: o.phoneColour }));
      return prop(g, x, y, s, Object.assign({}, o, { _P: [(to.x - x) / s, (to.y - y) / s], _k: to.s / s, _rot: (to.rot || 0) - (o.rot || 0) }), (g, o, lw) => bellToPhoneDraw(g, o, lw)); },
    plateUnderGlass: (g, x, y, s, o) => prop(g, x, y, s, Object.assign({ lw: 2.75 }, o), (g, o, lw) => plateUnderGlassDraw(g, o, lw)),
    appointmentBlock,
    tuesdayPage: (g, x, y, s, o) => popProp(tuesdayPageDraw)(g, x, y, s, o && o.lw == null ? Object.assign({}, o, { lw: 2.5 * Math.max(1, 0.6 * (s || 1)) }) : o),
  };
  Object.assign(PROPS, EP_PROPS);
  // phone {notif: {u}, t, colour}: the §11 notification phone (see notifPhoneDraw); without notif, the base phone, untouched
  { const basePhone = PROPS.phone; PROPS.phone = (g, x, y, s, o) => (o && o.notif) ? prop(g, x, y, s, o, (g, o, lw) => notifPhoneDraw(g, o, lw)) : basePhone(g, x, y, s, o); }

  // ------------------------------------------------------------------ staging marker (until POPP has Sam and the guard)
  // h = height in px; kind 'sam' | 'guard' (peaked cap; hatTilt in rad) | 'worker' (hard hat). Dashed, see-through.
  function standIn(g, x, y, h, o) {
    o = o || {}; const k = h / 100, c = col(o.colour, 'white'), kind = o.kind || 'sam', f = o.facing || 1;
    g.save(); g.translate(x, y); g.scale(k * f, k);
    g.strokeStyle = c; g.fillStyle = hexA(c, o.alpha == null ? 0.16 : o.alpha); g.lineWidth = (o.lw || 2) / k; g.lineJoin = 'round'; g.lineCap = 'round';
    if (o.dash !== false) g.setLineDash([5 / k, 4 / k]);
    const guard = kind === 'guard', hr = guard ? 10.5 : 8, by = guard ? -78 : -83, ly = guard ? -36 : -45, bw = guard ? 17 : 13;
    const shape = (fn) => { g.beginPath(); fn(); g.fill(); g.stroke(); };
    shape(() => g.arc(0, by - hr - 2, hr, 0, TAU));
    shape(() => g.roundRect(-bw, by, bw * 2, ly - by + 2, 6));
    shape(() => { g.roundRect(-bw + 1, ly, bw - 2, -ly - 4, 3); g.roundRect(1, ly, bw - 2, -ly - 4, 3); });
    shape(() => { g.ellipse(-bw * 0.45, -2, bw * 0.62, 3.2, 0, 0, TAU); g.ellipse(bw * 0.62, -2, bw * 0.66, 3.2, 0, 0, TAU); });
    if (guard) { g.save(); g.translate(0, by - hr * 2 + 1); g.rotate(o.hatTilt || 0); g.setLineDash([]); g.fillStyle = c; g.beginPath(); g.roundRect(-hr * 0.95, -hr * 0.75, hr * 1.9, hr * 0.8, 2); g.fill(); g.beginPath(); g.ellipse(hr * 0.5 * 1, 0.5, hr * 1.05, 2.2, 0, 0, TAU); g.fill(); g.restore(); }
    if (kind === 'worker') { g.save(); g.setLineDash([]); g.fillStyle = c; g.beginPath(); g.ellipse(0, by - hr * 2 + 2, hr * 1.2, hr * 0.8, 0, Math.PI, 0); g.fill(); g.restore(); }
    g.restore();
    if (o.label) { label(g, o.label, x, y + 18, Math.max(10, h * 0.05), { colour: c, align: 'center', weight: 700, spacing: 1, upper: true }); }
    return { head: { x, y: y + (by - hr * 2) * k }, hand: { x: x + f * bw * k, y: y + (by + 30) * k } };
  }

  // ------------------------------------------------------------------ EP01 constants
  // SHOE_SPOT: where the pair's ground point sits in every set that holds it, at s = 1 (museum cushion, the box in
  // the wardrobe master, the wing). Match cuts frame on it with frameOn(SHOE_SPOT.x, SHOE_SPOT.y, zoom).
  // SAM_SCALE: POPP scale for Sam (and the guard) in the 1080p sets, where his feet match the prop pair at s = 1
  // (POPP Sam's shoe at scale 1 is ~130 px of yellow; the prop's is 121, 124 heel to toe). SAM_SHOE = prop s per POPP scale.
  const EP01 = { DRESSER_TOP: 640, FLOOR: 930, CUSHION_H: 24, MATCH_ZOOM: 2.4, SAM_SCALE: 0.93, SAM_SHOE: 1.07 };
  EP01.SHOE_SPOT = { x: 960, y: Math.round((EP01.DRESSER_TOP + BOX_IN.y) * 10) / 10 };
  EP01.PLINTH_H = EP01.FLOOR - EP01.SHOE_SPOT.y - EP01.CUSHION_H;
  EP01.BOX_AT = { x: EP01.SHOE_SPOT.x - BOX_IN.x, y: EP01.DRESSER_TOP };   // shoeBox origin on the dresser (s = 1)
  function frameOn(px, py, zoom, cx, cy) { const z = zoom || 1; return { x: (cx == null ? 960 : cx) - px * z, y: (cy == null ? 540 : cy) - py * z, scale: z }; }

  // marble veining: seeded wandering hairlines inside a rect
  function veins(g, P, x0, y0, x1, y1, seed, n) {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      let x = x0 + (x1 - x0) * (0.1 + r() * 0.5), y = y0 + (y1 - y0) * r() * 0.35; const pts = [[x, y]];
      const dx = (x1 - x0) * (0.08 + r() * 0.1) * (r() < 0.5 ? 1 : -0.4), steps = 5 + Math.floor(r() * 3);
      for (let j = 0; j < steps; j++) { x += dx * (0.4 + r() * 0.8); y += (y1 - y0) * (0.07 + r() * 0.07); x = Math.max(x0 + 6, Math.min(x1 - 6, x)); if (y > y1 - 8) break; pts.push([x, y]); }
      if (pts.length > 2) { P.curve(pts); if (r() < 0.6) { const b = pts[1 + Math.floor(r() * (pts.length - 2))]; P.curve([b, [b[0] + (r() - 0.5) * 60, b[1] + 30 + r() * 40], [b[0] + (r() - 0.5) * 90, b[1] + 70 + r() * 50]]); } }
    }
  }

  // ------------------------------------------------------------------ MUSEUM: the opening gallery
  const PLAQUES = {
    shoes: { title: 'Yellow Shoes', line: 'Saved for a special occasion' },
    bottle: { title: 'Wine, Twelve Dollars', line: 'Saved for a better evening' },
    notebook: { title: 'A Notebook', line: 'Containing absolutely nothing' },
  };
  function museumLayout(o) {
    if (o.portrait) return { PW: 1080, PH: 1920, floorY: 1480, ex: 1.32, cornice: 200, panelTop: 560, panelBot: 1440,
      panels: [[170, 910]], vit: [{ x: 520, item: 'shoes' }], rope: { x0: 300, x1: 740, y: 1560 }, guard: { x: 800, y: 1520 }, sw: { x: 62, y: 960 }, arch: { cx: 540, r: 370, y: 190 } };
    return { PW: 1920, PH: 1080, floorY: 930, ex: 1, cornice: 92, panelTop: 148, panelBot: 884,
      panels: [[24, 360], [408, 744], [792, 1128], [1176, 1512], [1560, 1896]], vit: [{ x: 576, item: 'bottle' }, { x: 960, item: 'shoes' }, { x: 1344, item: 'notebook' }],
      rope: { x0: 790, x1: 1130, y: 1002 }, guard: { x: 1590, y: 990 }, sw: { x: 1836, y: 560 } };
  }
  function exhibitContents(item, o) {
    if (item === 'shoes') return o.shoes === false ? null : (g, lw) => { g.translate(0, 3); return drawPair(g, { pose: 'display', t: o.t }, lw); };
    if (item === 'bottle') return (g, lw) => { g.translate(0, -2); g.scale(0.84, 0.84); epPoly(g, [[-30, 0], [30, 0], [30, -6], [-30, -6]], C.white); g.translate(0, -6); return wineBottleDraw(g, {}, lw / 0.84); };
    if (item === 'notebook') return (g, lw) => notebookDraw(g, { line: 'black', cradleFill: C.white }, lw);
    return null;
  }
  // pan (the gallery track): the camera trucks right by `pan` px; the wall plane (panels, cases, spots, switch) moves
  // by -pan, the floor lines keep their vanishing point on screen, and the rope and the guard's mark, nearer the lens,
  // move by -pan × museumPar(y). The line art runs MUS_EXT px past both frame edges whenever pan is given.
  const MUS_EXT = 600;
  const museumPar = (L, y) => { const yv = (1.9 * L.floorY - L.PH) / 0.9; return (y - yv) / (L.floorY - yv); };
  function museumPanels(L) {   // the layout's panels, plus two more each side for the track: [x0, x1, vein index]
    const out = L.panels.map(([a, b], i) => [a, b, i]), n = L.panels.length, pitch = n > 1 ? L.panels[1][0] - L.panels[0][0] : 880;
    for (let j = 1; j <= 2; j++) { const [a, b] = L.panels[0], [c, d] = L.panels[n - 1]; out.unshift([a - pitch * j, b - pitch * j, -j]); out.push([c + pitch * j, d + pitch * j, n - 1 + j]); }
    return out;
  }
  function epShiftX(n, dx) {   // move every {x, y} point in an anchor tree by dx
    if (n == null || typeof n !== 'object') return n;
    if (Array.isArray(n)) return n.map(v => epShiftX(v, dx));
    const out = Object.assign({}, n); if (typeof n.x === 'number' && typeof n.y === 'number') out.x = n.x + dx;
    for (const k in out) if (out[k] && typeof out[k] === 'object') out[k] = epShiftX(n[k], dx);
    return out;
  }
  const museumBack = function (g, o, F, P) {
    const L = museumLayout(o), lw = F.lw, ink = F.ink, ex = L.ex;
    const track = o.pan != null, pan = track ? (+o.pan || 0) : 0, X0 = track ? -MUS_EXT : 0, X1 = track ? L.PW + MUS_EXT : L.PW;
    if (pan) g.translate(-pan, 0);
    const wallBot = L.floorY - 28 * ex;
    // cornice + frieze ticks
    P.line(X0, L.cornice, X1, L.cornice); P.line(X0, L.cornice + 14, X1, L.cornice + 14);
    g.save(); g.globalAlpha *= 0.6; for (let x = 12 - (track ? 30 * Math.ceil(MUS_EXT / 30) : 0); x < X1; x += 30) P.line(x, L.cornice + 14, x, L.cornice + 26); g.restore();
    // marble panels: an inset line and seeded veining
    (track ? museumPanels(L) : L.panels.map(([a, b], i) => [a, b, i])).forEach(([x0, x1, i]) => {
      P.rect(x0, L.panelTop, x1 - x0, L.panelBot - L.panelTop);
      g.save(); g.globalAlpha *= 0.7; P.rrect(x0 + 20, L.panelTop + 20, x1 - x0 - 40, L.panelBot - L.panelTop - 40, 6); g.restore();
      g.save(); g.globalAlpha *= 0.3; g.lineWidth = lw * 0.6; veins(g, P, x0 + 26, L.panelTop + 26, x1 - 26, L.panelBot - 26, 300 + i * 17 + (o.seed || 0), 3); g.restore();
    });
    if (L.arch) { const a = L.arch; g.beginPath(); g.arc(a.cx, a.y + a.r, a.r, Math.PI, 0); g.stroke(); g.save(); g.globalAlpha *= 0.6; g.beginPath(); g.arc(a.cx, a.y + a.r, a.r - 20, Math.PI, 0); g.stroke(); g.restore(); }
    // skirting + floor
    P.line(X0, wallBot, X1, wallBot); P.line(X0, L.floorY, X1, L.floorY);
    g.save(); g.globalAlpha *= 0.55;
    const vx = L.PW / 2 + pan, fxs = o.portrait ? [180, 540, 900] : [192, 576, 960, 1344, 1728];
    if (track) { const st = fxs[1] - fxs[0]; for (let j = 1; j <= 2; j++) { fxs.unshift(fxs[0] - st); fxs.push(fxs[fxs.length - 1] + st); } }
    for (const fx0 of fxs) P.line(fx0, L.floorY, vx + (fx0 - vx) * 1.9, L.floorY + (L.PH - L.floorY));
    g.restore();
    // ceiling spots: soft cones onto each case
    const lights = o.lights !== false;
    const vits = [];
    for (const v of L.vit) {
      const topY = L.floorY - (EP01.PLINTH_H) * ex;
      if (lights) { g.save(); g.fillStyle = hexA(C.white, v.item === 'shoes' ? 0.075 : 0.05); g.beginPath(); g.moveTo(v.x - 22, L.cornice + 28); g.lineTo(v.x + 22, L.cornice + 28); g.lineTo(v.x + 170 * ex, topY); g.lineTo(v.x - 170 * ex, topY); g.closePath(); g.fill(); g.restore(); }
      P.line(v.x - 18, L.cornice + 26, v.x + 18, L.cornice + 26);
      vits.push(v);
    }
    // switch plate (00:17)
    { const s = L.sw; g.save(); g.fillStyle = C.white; rr(g, s.x - 13, s.y - 20, 26, 40, 4); g.fill(); g.strokeStyle = C.black; g.lineWidth = lw * 0.6; rr(g, s.x - 4, s.y - (lights ? 12 : -2), 8, 10, 2); g.stroke(); g.restore(); }
    // the exhibits
    const vAnch = [];
    for (const v of vits) {
      const showing = o.exhibits !== false;
      g.save(); g.translate(v.x, L.floorY); g.scale(ex, ex);
      const a = vitrineDraw(g, { h: EP01.PLINTH_H, w: 220, line: 'white', fill: F.bg, cushion: v.item === 'shoes', dent: v.item === 'shoes' && o.shoes === false,
        glass: v.item === 'shoes' && o.shoeGlass != null ? o.shoeGlass : (o.glass == null ? 1 : o.glass), contents: showing ? exhibitContents(v.item, o) : null, plaque: o.plaques === false ? null : (o.plaqueText && o.plaqueText[v.item]) || PLAQUES[v.item] }, lw / ex);
      g.restore();
      vAnch.push({ x: v.x, y: L.floorY + a.item.y * ex, item: v.item, top: L.floorY + a.top.y * ex, plaque: { x: v.x, y: L.floorY + a.plaque.y * ex } });
    }
    const sv = vAnch.find(v => v.item === 'shoes');
    const anchors = { vitrines: vAnch, shoeSpot: sv ? { x: sv.x, y: sv.y, scale: ex } : null, rope: { x: L.rope.x0, y: L.rope.y, w: L.rope.x1 - L.rope.x0, scale: ex }, guard: { x: L.guard.x, y: L.guard.y, scale: ex },
      switch: { x: L.sw.x, y: L.sw.y }, panels: L.panels.map(([a, b]) => ({ x: a, y: L.panelTop, w: b - a, h: L.panelBot - L.panelTop })) };
    if (pan) {   // anchors in frame px: wall plane by -pan, the rope and the guard's mark by their parallax
      const near = { rope: epShiftX(anchors.rope, -pan * museumPar(L, L.rope.y)), guard: epShiftX(anchors.guard, -pan * museumPar(L, L.guard.y)) };
      return { floorY: L.floorY, anchors: Object.assign(epShiftX(anchors, -pan), near), L, pan };
    }
    return { floorY: L.floorY, anchors, L };
  };
  // the room going dark (00:17): a flat multiply over the frame, in front() so the rope and anyone drawn between
  // back and front go dark with it. dark 0..1 (1 = lights out); with lights:false the spots are out and the switch is down.
  const EP_DARK = '#5E6878';
  function roomDark(g, amt, PW, PH) {
    const a = Math.max(0, Math.min(1, +amt || 0)); if (!a) return;
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = a; g.fillStyle = EP_DARK; g.fillRect(0, 0, PW, PH); g.restore();
  }
  // a page-px point (POPP info.handF) to the rope's local px (rope origin ox, oy in place px, scale e)
  const ropeLocal = (o, p, ox, oy, e) => { if (!p) return null; const k = o.scale || 1, px = Array.isArray(p) ? p[0] : p.x, py = Array.isArray(p) ? p[1] : p.y; return { x: ((px - (o.x || 0)) / k - ox) / e, y: ((py - (o.y || 0)) / k - oy) / e }; };   // {x, y} or POPP [x, y]
  const museumFront = function (g, o, F, P, A) {
    const L = A.L;
    if (o.rope !== false) {
      const ox = L.rope.x0 - (A.pan || 0) * museumPar(L, L.rope.y);
      g.save(); g.translate(ox, L.rope.y); g.scale(L.ex, L.ex); velvetRopeDraw(g, { span: (L.rope.x1 - L.rope.x0) / L.ex, rope: o.rope === true || o.rope == null ? 1 : o.rope, from: o.ropeFrom, end: ropeLocal(o, o.ropeEnd, ox, L.rope.y, L.ex) }, F.lw / L.ex); g.restore();
    }
    if (o.dark) roomDark(g, o.dark, L.PW, L.PH);
  };

  // ------------------------------------------------------------------ MUSEUM WING (02:22): the neoclassical wing in 4 stages
  const wingBack = function (g, o, F, P) {
    const stage = Math.max(0, Math.min(3, Math.floor(o.stage == null ? 3 : o.stage))), lw = F.lw, fl = 930, bg = F.bg;
    if (o.cafe != null && +o.cafe > 0) return wingCafe(g, o, F, P, Math.min(1, +o.cafe));
    const cols = [606, 760, 1160, 1314], colTop = 330, archY = 300, entTop = 196, pedTop = 74, x0 = 520, x1 = 1400;
    // pop (0-1, 2 drawings): this stage's new pieces squash in (< .5), overshoot (< 1), then sit; null / >= 1 = as before
    const pk = o.pop == null || !(+o.pop >= 0) || +o.pop >= 1 ? null : (+o.pop < 0.5 ? [1.1, 0.72] : [0.96, 1.07]);
    const popped = (isNew, ax, ay, fn) => { if (!pk || !isNew) return fn(); g.save(); g.translate(ax, ay); g.scale(pk[0], pk[1]); g.translate(-ax, -ay); fn(); g.restore(); };
    P.line(0, fl, 1920, fl); P.line(0, fl - 28, 1920, fl - 28);
    g.save(); g.globalAlpha *= 0.5; for (const fx0 of [192, 576, 1344, 1728]) P.line(fx0, fl, 960 + (fx0 - 960) * 1.9, 1080); g.restore();
    const dashed = (fn) => { g.save(); g.setLineDash([10, 9]); g.globalAlpha *= 0.65; fn(); g.restore(); };
    // setting out (stage 1-2): dashed construction lines for what is still to come
    if (stage >= 1 && stage < 3) dashed(() => {
      if (stage < 3) { P.poly([[x0 - 20, entTop], [960, pedTop], [x1 + 20, entTop]]); P.rect(x0 - 20, entTop, x1 - x0 + 40, archY - entTop); }
      if (stage < 2) for (const cx of cols) P.line(cx, fl - 30, cx, colTop);
    });
    // stylobate
    if (stage >= 1) popped(stage === 1, 960, fl, () => { P.rect(x0 - 40, fl - 28, x1 - x0 + 80, 28); P.rect(x0 - 20, fl - 52, x1 - x0 + 40, 24); });
    const colBase = (cx) => {
      g.fillStyle = bg;
      const bw = 44, base = fl - 52;
      P.poly([[cx - bw, base], [cx + bw, base], [cx + bw, base - 14], [cx + bw - 8, base - 22], [cx - bw + 8, base - 22], [cx - bw, base - 14]], true, bg);
    };
    const colShaft = (cx) => {
      const base = fl - 52;
      P.poly([[cx - 32, base - 22], [cx + 32, base - 22], [cx + 28, colTop + 22], [cx - 28, colTop + 22]], true, bg);
      g.save(); g.globalAlpha *= 0.55; for (const d of [-14, 0, 14]) P.line(cx + d, base - 30, cx + d * 0.88, colTop + 30); g.restore();
      P.poly([[cx - 40, colTop + 22], [cx + 40, colTop + 22], [cx + 46, colTop + 6], [cx + 46, colTop], [cx - 46, colTop], [cx - 46, colTop + 6]], true, bg);
      for (const s of [-1, 1]) { g.beginPath(); g.arc(cx + s * 38, colTop + 14, 9, 0, TAU); g.stroke(); }
    };
    if (stage >= 1) for (const cx of cols) { popped(stage === 1, cx, fl - 52, () => colBase(cx)); if (stage >= 2) popped(stage === 2, cx, fl - 74, () => colShaft(cx)); }
    if (stage >= 2) popped(stage === 2, 960, fl - 74, () => P.rect(x0 - 20, archY, x1 - x0 + 40, colTop - archY));
    if (stage >= 3) popped(stage === 3, 960, archY, () => {
      P.rect(x0 - 20, entTop + 20, x1 - x0 + 40, archY - entTop - 20); P.rect(x0 - 34, entTop, x1 - x0 + 68, 20);
      g.save(); g.globalAlpha *= 0.6; for (let x = x0 - 4; x < x1 + 10; x += 26) P.line(x, entTop + 20, x, entTop + 30); g.restore();
      P.poly([[x0 - 40, entTop], [960, pedTop], [x1 + 40, entTop]], true, bg); P.poly([[x0 + 10, entTop - 8], [960, pedTop + 26], [x1 - 10, entTop - 8]], true);
      for (const [ax, ay] of [[x0 - 40, entTop], [960, pedTop], [x1 + 40, entTop]]) P.poly([[ax - 12, ay], [ax, ay - 22], [ax + 12, ay]], true, bg);
    });
    // scaffolds, tools (stages 1-2)
    const scaffold = (sx, w) => { g.save(); g.globalAlpha *= 0.85; P.line(sx, fl, sx, 250); P.line(sx + w, fl, sx + w, 250); for (let y = fl - 120; y > 260; y -= 150) { P.line(sx - 10, y, sx + w + 10, y); P.line(sx, y + 150 > fl ? fl : y + 150, sx + w, y); } g.restore(); };
    if (stage === 1) popped(true, 462, fl, () => scaffold(430, 64));
    if (stage === 2) { scaffold(430, 64); popped(true, 1458, fl, () => scaffold(1426, 64)); }
    let drill = null;
    if (stage === 1 || stage === 2) {
      const dx = stage === 1 ? 1560 : 1500, dy = fl - 2; drill = { x: dx, y: dy };
      popped(stage === 1, dx, fl, () => { g.save(); g.translate(dx, dy); g.strokeStyle = C.black; g.lineWidth = lw; const da = drillDraw(g, { t: o.drillT }, lw); g.restore(); drill.bit = { x: dx + da.bit.x, y: dy + da.bit.y }; });
      popped(stage === 1, 1700, fl, () => { g.save(); g.translate(1700, fl); g.strokeStyle = C.black; g.lineWidth = lw; epPoly(g, [[-26, 0], [26, 0], [32, -52], [-32, -52]], col('olive')); g.beginPath(); g.ellipse(0, -52, 32, 6, 0, 0, TAU); g.fillStyle = col('olive'); g.fill(); g.stroke(); g.restore(); });
    }
    // the exhibit at the centre, untouched by all of it
    const lw2 = lw;
    g.save(); g.translate(960, fl); const a = vitrineDraw(g, { h: EP01.PLINTH_H, w: 220, line: 'white', fill: bg, cushion: true, glass: o.glass == null ? 1 : o.glass, contents: exhibitContents('shoes', o), plaque: o.plaques === false ? null : PLAQUES.shoes }, lw2); g.restore();
    // §7: the tiny wordless wedding invitation, on a small lectern beside the case (invite: true)
    let invite = null;
    // invite: 'empty' = the lectern alone (before the card lands; it pops in with stage 3's pop), the same anchors
    if (o.invite) { const lx = o.inviteX || 1180, empty = o.invite === 'empty'; popped(empty && stage === 3, lx, fl, () => { invite = wingLectern(g, lx, fl, F, lw, o.inviteTop, !empty); }); }
    const anchors = { shoeSpot: { x: 960, y: fl + a.item.y }, drill, workers: stage === 1 || stage === 2 ? [{ x: 470, y: fl }, { x: 1440, y: fl }] : [], guard: { x: 1240, y: fl + 40 }, rope: { x: 790, y: 1002, w: 340 }, stage,
      pediment: { x: 960, y: pedTop }, columns: cols.map(cx => ({ x: cx, y: fl - 52 })) };
    if (invite) anchors.invite = invite;
    if (o.cafe != null) Object.assign(anchors, cafeAnchors(0, o));   // museumToCafe at u 0
    return { floorY: fl, anchors };
  };
  const wingFront = function (g, o, F) {
    const st = Math.floor(o.stage == null ? 3 : o.stage), cu = o.cafe != null && +o.cafe > 0 ? cl01(+o.cafe / 0.3) : 0;
    if (st >= 3 && o.rope !== false && cu < 1) { g.save(); if (cu) g.globalAlpha *= 1 - cu; g.translate(790, 1002); velvetRopeDraw(g, { span: 340 }, F.lw); g.restore(); }
  };
  // the lectern (set line art, place ink on the field) with the wedding card standing on its lip, leaning on the board
  function wingLectern(g, lx, fl, F, lw, top, card) {
    const hh0 = CARD_SIZE.wedding[1] * 0.5 * 0.92, bt = top == null ? fl - 252 : Math.min(fl - 24, top + 8 + hh0);   // the board's front edge (inviteTop: the card's top, lectern shortened to suit)
    g.save(); g.strokeStyle = F.ink; g.lineWidth = lw;
    epPoly(g, [[lx - 50, fl], [lx + 50, fl], [lx + 38, fl - 14], [lx - 38, fl - 14]], F.bg);
    epPoly(g, [[lx - 10, fl - 14], [lx + 10, fl - 14], [lx + 8, bt], [lx - 8, bt]], F.bg);
    epPoly(g, [[lx - 70, bt], [lx + 70, bt], [lx + 60, bt - 40], [lx - 60, bt - 40]], F.bg);
    epPoly(g, [[lx - 74, bt - 8], [lx + 74, bt - 8], [lx + 74, bt + 3], [lx - 74, bt + 3]], F.bg);
    g.restore();
    const ks = 0.5, sq = 0.92, [cw, ch] = CARD_SIZE.wedding, hh = ch * ks * sq, cy = bt - 8 - hh / 2;
    if (card !== false) { g.save(); g.translate(lx, cy); g.scale(ks, ks * sq); inviteCardDraw(g, { kind: 'wedding' }, lw / ks); g.restore(); }
    return { x: lx, y: cy - hh / 2, centre: { x: lx, y: cy }, w: cw * ks, h: hh, lectern: { x: lx, y: bt - 40 } };
  }

  // the morph (§8): the wing sags like the icing into the café. u 0-1; see museumToCafe.
  const CAFE = { L: 400, R: 1640, top: 612, slab: 22, awnY: 150, awnB: 250, awn0: 384, awn1: 1656, nSc: 22, shelves: [404, 514], shX: [586, 1334], cake: 1380, bell: 1180, plate: 520, vouch: [720, 960] };
  const CAFE_GOODS = [[404, 'bun', 652], [404, 'bun', 712], [404, 'cookies', 820], [404, 'cookies', 874], [404, 'loaf', 990], [404, 'muffin', 1080], [404, 'muffin', 1124], [404, 'muffin', 1212], [404, 'muffin', 1262],
    [514, 'muffin', 655], [514, 'muffin', 707], [514, 'loaf', 840], [514, 'cookies', 950], [514, 'bun', 1060], [514, 'bun', 1112], [514, 'loaf', 1237]];
  function cafeAnchors(u, o) {
    const kC = ez01((u - 0.2) / 0.6), plTop = 930 - EP01.PLINTH_H, cx = o.cakeX || CAFE.cake, top = plTop + (CAFE.top - plTop) * kC;
    const cl = cx - 124 + (CAFE.L - 16 - (cx - 124)) * kC, cr = cx + 124 + (CAFE.R + 16 - (cx + 124)) * kC;
    return { counterTop: { x: cl, y: top, w: cr - cl }, bell: { x: CAFE.bell, y: top }, dome: { x: cx, y: top }, cake: { x: cx, y: top },
      voucherSpots: CAFE.vouch.map(x => ({ x, y: top })), fork: { x: CAFE.plate, y: top - 128 }, plate: { x: CAFE.plate, y: top }, floor: { x: 960, y: 930 } };
  }
  function wingCafe(g, o, F, P, u) {
    const fl = 930, cols = [606, 760, 1160, 1314], colTop = 330, archY = 300, entTop = 196, pedTop = 74, x0 = 520, x1 = 1400, lw = F.lw;
    const lerp = (a, b, t) => a + (b - a) * t, bump = t => Math.sin(Math.PI * cl01(t));
    const kS = ez01(u / 0.6), kC = ez01((u - 0.2) / 0.6), kV = ez01((u - 0.45) / 0.35);
    const cx = o.cakeX || CAFE.cake, ph = EP01.PLINTH_H, plTop = fl - ph, top = lerp(plTop, CAFE.top, kC);
    const fx = cx, fy = plTop - 70, Rmax = Math.max(...[[0, 0], [1920, 0], [0, 1080], [1920, 1080]].map(([a, b]) => Math.hypot(a - fx, b - fy))) + 60, R = ez01((u - 0.04) / 0.8) * Rmax;
    const MUS = { line: F.ink, fill: F.bg, post: F.bg, cafe: false }, CAF = { line: SAL.deep, fill: col('cream'), post: SAL.salmon, cafe: true };
    const pw = 110, L = CAFE.L, Rr = CAFE.R, T = CAFE.top, S = CAFE.slab;
    const plPts = [[-pw - 14, 0], [pw + 14, 0], [pw + 14, -24], [pw, -30], [pw, -ph + 24], [pw + 14, -ph + 18], [pw + 14, -ph], [-pw - 14, -ph], [-pw - 14, -ph + 18], [-pw, -ph + 24], [-pw, -30], [-pw - 14, -24]].map(([a, b]) => [cx + a, fl + b]);
    const coPts = [[L + 12, fl], [Rr - 12, fl], [Rr - 12, fl - 24], [Rr, fl - 30], [Rr, T + S + 6], [Rr + 16, T + S], [Rr + 16, T], [L - 16, T], [L - 16, T + S], [L, T + S + 6], [L, fl - 30], [L + 12, fl - 24]];
    const ctr = plPts.map((p, i) => [lerp(p[0], coPts[i][0], kC), lerp(p[1], coPts[i][1], kC)]);
    const scene = (pal, Pn) => {
      g.save(); g.strokeStyle = pal.line; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
      if (pal.cafe) { g.fillStyle = pal.fill; g.fillRect(-20, -20, 1960, fl + 20); g.fillStyle = SAL.salmon; g.fillRect(-20, fl, 1960, 200); }
      Pn.line(0, fl, 1920, fl); Pn.line(0, fl - 28, 1920, fl - 28);
      g.save(); g.globalAlpha *= 0.5; for (const fx0 of [192, 576, 1344, 1728]) Pn.line(fx0, fl, 960 + (fx0 - 960) * 1.9, 1080); g.restore();
      Pn.rect(x0 - 40, fl - 28, x1 - x0 + 80, 28); Pn.rect(x0 - 20, fl - 52, x1 - x0 + 40, 24);
      // the columns soften into shelf uprights (they slump as they go)
      for (const c of cols) {
        const base = fl - 52, bw = lerp(44, 16, kS), sl = bump(kS) * 12, n8 = 8 * (1 - kS);
        Pn.poly([[c - bw, base], [c + bw, base], [c + bw, base - 14], [c + bw - n8, base - 22], [c - bw + n8, base - 22], [c - bw, base - 14]], true, pal.post);
        const tY = lerp(colTop + 22, CAFE.awnB, kS), wb = lerp(32, 9, kS), wt = lerp(28, 9, kS), my = lerp(base - 22, tY, 0.62);
        Pn.poly([[c - wb - sl, base - 22], [c + wb + sl, base - 22], [c + (wb + wt) / 2 + sl * 0.5, my], [c + wt, tY], [c - wt, tY], [c - (wb + wt) / 2 - sl * 0.5, my]], true, pal.post);
        g.save(); g.globalAlpha *= 0.55 * (1 - kS); for (const d of [-14, 0, 14]) Pn.line(c + d * (1 - kS), base - 30, c + d * 0.88 * (1 - kS), tY + 8); g.restore();
        const cT = lerp(colTop, CAFE.awnB - 4, kS), c1 = lerp(40, 12, kS), c2 = lerp(46, 14, kS), cH = lerp(22, 10, kS);
        Pn.poly([[c - c1, cT + cH], [c + c1, cT + cH], [c + c2, cT + cH * 0.27], [c + c2, cT], [c - c2, cT], [c - c2, cT + cH * 0.27]], true, pal.post);
        g.save(); g.globalAlpha *= 1 - kS; for (const sd of [-1, 1]) { g.beginPath(); g.arc(c + sd * 38 * (1 - kS * 0.6), cT + 14 + bump(kS) * 14, Math.max(0.1, 9 * (1 - kS)), 0, TAU); g.stroke(); } g.restore();
      }
      // the pastry shelves
      const ws = ez01((kS - 0.45) / 0.55);
      g.save(); g.globalAlpha *= pal.cafe ? ws : 0; for (const sy of CAFE.shelves) Pn.rect(CAFE.shX[0], sy + (1 - ws) * 18, CAFE.shX[1] - CAFE.shX[0], 12, pal.post); g.restore();   // café only: they fade in, settling
      // the entablature sags into a scalloped awning; the pediment droops onto its rail
      const aT = lerp(entTop, CAFE.awnY, kS), aS = lerp(entTop + 20, CAFE.awnY + 16, kS), aB = lerp(colTop, CAFE.awnB, kS);
      const aL = lerp(x0 - 34, CAFE.awn0, kS), aR = lerp(x1 + 34, CAFE.awn1, kS), aL2 = lerp(x0 - 20, CAFE.awn0, kS), aR2 = lerp(x1 + 20, CAFE.awn1, kS), amp = 26 * kS, dr = bump(kS) * 34, N = CAFE.nSc * 6;
      const edge = []; for (let j = 0; j <= N; j++) { const fr = j / N; edge.push([lerp(aR2, aL2, fr), aB + amp * Math.sin(Math.PI * (j % 6) / 6) + dr * Math.sin(Math.PI * fr)]); }
      const band = [[aL, aT], [aR, aT], [aR, aS], [aR2, aS]].concat(edge, [[aL2, aS], [aL, aS]]);
      if (pal.cafe) {
        g.save(); g.beginPath(); band.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = col('white'); g.fill(); g.clip();
        const sw = (aR2 - aL2) / CAFE.nSc; g.fillStyle = SAL.salmon; for (let i = 0; i < CAFE.nSc; i += 2) g.fillRect(aL2 + i * sw, aS, sw, 420);
        g.fillStyle = SAL.deep; g.fillRect(aL - 6, aT - 6, aR - aL + 12, aS - aT + 6); g.restore();
        Pn.poly(band, true, null);
      } else Pn.poly(band, true, pal.fill);
      Pn.line(aL2, aS, aR2, aS);
      g.save(); g.globalAlpha *= 1 - kS; const yA = lerp(archY, CAFE.awnB - 20, kS); Pn.line(aL2, yA, aR2, yA); g.restore();
      g.save(); g.globalAlpha *= 0.6 * (1 - kS); for (let x = x0 - 4; x < x1 + 10; x += 26) Pn.line(lerp(x, 960 + (x - 960) * (aR2 - aL2) / (x1 - x0 + 40), kS), aS, lerp(x, 960 + (x - 960) * (aR2 - aL2) / (x1 - x0 + 40), kS), aS + 10); g.restore();
      const apY = lerp(pedTop, CAFE.awnY, kS), pL = [lerp(x0 - 40, CAFE.awn0, kS), aT], pR = [lerp(x1 + 40, CAFE.awn1, kS), aT], sgP = bump(kS) * 30;
      Pn.poly([pL, [lerp(pL[0], 960, 0.5), lerp(aT, apY, 0.5) + sgP], [960, apY], [lerp(pR[0], 960, 0.5), lerp(aT, apY, 0.5) + sgP], pR], true, pal.fill);
      g.save(); g.globalAlpha *= 1 - kS; Pn.poly([[lerp(x0 + 10, CAFE.awn0 + 40, kS), aT - 8 * (1 - kS)], [960, lerp(pedTop + 26, CAFE.awnY - 2, kS) + sgP * 0.6], [lerp(x1 - 10, CAFE.awn1 - 40, kS), aT - 8 * (1 - kS)]], true); g.restore();
      g.save(); g.globalAlpha *= 1 - kS; const s1 = 1 - kS; for (const [ax, ay] of [pL, [960, apY], pR]) Pn.poly([[ax - 12 * s1, ay], [ax, ay - 22 * s1 + 0.01], [ax + 12 * s1, ay]], true, pal.fill); g.restore();
      // the shoes' case sinks into the counter once the counter has reached it
      g.save(); g.beginPath(); g.rect(-20, -20, 1960, fl + 20); g.clip(); g.translate(960, fl + kV * 470);
      vitrineDraw(g, { h: EP01.PLINTH_H, w: 220, line: pal.line, fill: pal.cafe ? SAL.salmon : pal.fill, cushion: true, glass: o.glass == null ? 1 : o.glass, contents: exhibitContents('shoes', o), plaque: o.plaques === false ? null : PLAQUES.shoes }, lw);
      g.restore();
      // the display plinth becomes the counter (plinth outline -> counter outline, point for point)
      g.save(); g.strokeStyle = pal.line; g.lineWidth = lw;
      epPoly(g, ctr, pal.cafe ? SAL.deep : pal.fill);
      if (pal.cafe) { epPoly(g, [ctr[7], ctr[6], ctr[5], ctr[8]], SAL.salmon); g.save(); epPoly(g, [ctr[0], ctr[1], ctr[2], ctr[11]], null, false); shade(g, 0.18); g.restore(); }
      g.beginPath(); for (const [i, j] of [[2, 11], [3, 10], [4, 9], [5, 8]]) { g.moveTo(ctr[i][0], ctr[i][1]); g.lineTo(ctr[j][0], ctr[j][1]); } g.stroke();
      const ix = lerp(cx - pw + 16, L + 24, kC), iy = lerp(plTop + 40, T + S + 26, kC), iw = lerp(2 * pw - 32, Rr - L - 48, kC), ih = lerp(ph - 92, fl - 30 - 22 - (T + S + 26), kC);
      g.save(); g.globalAlpha *= 0.55; g.lineWidth = lw * 0.7; if (pal.cafe) { g.strokeStyle = SAL.salmon; g.globalAlpha = 0.9; } rr(g, ix, iy, iw, ih, 4); g.stroke();
      g.globalAlpha *= kC; for (let i = 1; i < 8; i++) seg(g, ix + iw * i / 8, iy, ix + iw * i / 8, iy + ih); g.restore();
      g.restore();
      g.restore();
    };
    const covered = R - 22 > Rmax - 60;
    if (!covered) scene(MUS, P);
    if (R > 0) {
      const wavy = (rad) => { g.beginPath(); for (let i = 0; i <= 120; i++) { const a = i / 120 * TAU, q = rad + Math.sin(a * 9 + rad * 0.013) * 9; i ? g.lineTo(fx + Math.cos(a) * q, fy + Math.sin(a) * q) : g.moveTo(fx + Math.cos(a) * q, fy + Math.sin(a) * q); } g.closePath(); };
      g.save(); if (!covered) { wavy(Math.max(0.1, R - 22)); g.clip(); } scene(CAF, mkPen(g, 101 + F.seed + 'museumWing'.length * 13, o.wobble)); g.restore();
      if (!covered) { g.save(); g.strokeStyle = SAL.salmon; g.lineWidth = 44; wavy(R); g.stroke(); g.restore(); }
    }
    // the café's things: goods on the shelves, a plate with a slice (the fork's spot), the bell; then the cake and its dome
    const popIn = (u0, x, y, fn) => { if (u < u0) return; const pp = (u - u0) < 0.025 ? [1.12, 0.7] : (u - u0) < 0.05 ? [0.95, 1.08] : null; g.save(); g.translate(x, y); if (pp && u < 1) g.scale(pp[0], pp[1]); g.strokeStyle = C.black; g.lineWidth = lw; fn(); g.restore(); };
    CAFE_GOODS.forEach(([sy, kind, gx], i) => popIn(0.7 + i * 0.012, gx, sy, () => pastryDraw(g, kind, lw)));
    popIn(0.78, CAFE.plate, top, () => slicePlateDraw(g, {}, lw));
    popIn(0.86, CAFE.bell, top, () => bellDraw(g, {}, lw));
    const sag0 = o.sag == null ? 1 : +o.sag, sagNow = Math.ceil(sag0 * (o.keepSag ? 1 : 1 - ez01((u - 0.5) / 0.4)) * 6 - 1e-6) / 6;   // the icing sets again as the café arrives
    g.save(); g.translate(cx, top); g.strokeStyle = C.black; g.lineWidth = lw; cakeDraw(g, { sag: sagNow }, lw); g.restore();
    if (o.dome !== false) { const dm = o.dome == null ? 1 : cl01(o.dome === true ? 1 : o.dome), dy = top - (1 - dm) * 320; g.save(); g.translate(cx, dy); glassDomeDraw(g, { line: R > 130 ? SAL.deep : F.ink, t: o.t }, lw); g.restore(); }
    return { floorY: fl, anchors: Object.assign({ guard: { x: 1240, y: fl + 40 } }, cafeAnchors(u, o)) };
  }

  // ------------------------------------------------------------------ MUSEUM HALL (06:19 / 06:47): enormous, mostly empty
  const HALL = { f: 900, cx: 960, hz: 520, camH: 300, half: 1600, spring: 1800, zFar: 12000, bays: [2000, 3600, 5200, 6800, 8400, 10000] };
  const hp = (X, Y, Z) => [HALL.cx + X * HALL.f / Z, HALL.hz - (Y - HALL.camH) * HALL.f / Z];
  const HALL_EX = [
    { name: 'notebook', X: -1040, Z: 1750, plaque: { title: 'A Notebook', line: 'For ideas, once things calm down' } },
    { name: 'ticket', X: 1040, Z: 2500, plaque: { title: 'A Trip', line: 'Dates to be confirmed' } },
    { name: 'conversation', X: -980, Z: 3500, plaque: { title: 'The Conversation', line: 'For when things are less complicated' } },
    { name: 'hobby', X: 1000, Z: 4700, plaque: { title: 'A Hobby', line: 'Supplies, still sealed' } },
    { name: 'empty', X: -1060, Z: 6200, plaque: { title: 'Someday', line: 'Details to follow' } },
    { name: 'empty', X: 1060, Z: 7600, plaque: { title: 'Later', line: 'When there is time' } },
    { name: 'empty', X: -1060, Z: 9000, plaque: { title: 'Next Year', line: 'Probably' } },
  ];
  const hallBack = function (g, o, F, P) {
    const lw = F.lw, bg = F.bg, z0 = 380, zF = HALL.zFar, hf = HALL.half, sp = HALL.spring;
    const camX = o.cam && o.cam.x ? +o.cam.x : 0;   // §? Look B: the camera trucks sideways (hall units); everything parallaxes by depth
    const hp = (X, Y, Z) => [HALL.cx + (X - camX) * HALL.f / Z, HALL.hz - (Y - HALL.camH) * HALL.f / Z];
    const L = (a, b) => P.line(a[0], a[1], b[0], b[1]);
    const thin = (a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };
    // floor joints, springing lines, crown
    for (const s of [-1, 1]) { L(hp(s * hf, 0, z0), hp(s * hf, 0, zF)); L(hp(s * hf, sp, z0 * 1.6), hp(s * hf, sp, zF)); }
    thin(0.45, () => { for (const X of [-900, -300, 300, 900]) L(hp(X, 0, z0), hp(X, 0, zF)); L(hp(0, sp + hf, 1800), hp(0, sp + hf, zF)); });
    // the vault: transverse arches over each bay, pilasters under them
    for (const Z of HALL.bays) {
      for (const s of [-1, 1]) { const a = hp(s * hf, 0, Z), b = hp(s * hf, sp, Z); L(a, b); thin(0.55, () => { const c = hp(s * (hf - 60), 0, Z), d = hp(s * (hf - 60), sp, Z); L(c, d); }); }
      g.beginPath(); for (let i = 0; i <= 48; i++) { const t = Math.PI * i / 48, p = hp(Math.cos(t) * hf, sp + Math.sin(t) * hf, Z); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke();
      thin(0.4, () => { L(hp(-hf, 0, Z), hp(hf, 0, Z)); });
    }
    // the far wall and its doorway
    { const fl = hp(-hf, 0, zF), fr = hp(hf, 0, zF), sl = hp(-hf, sp, zF);
      g.fillStyle = bg; g.beginPath(); g.moveTo(fl[0], fl[1]); g.lineTo(sl[0], sl[1]); for (let i = 0; i <= 32; i++) { const t = Math.PI - Math.PI * i / 32, p = hp(Math.cos(t) * hf, sp + Math.sin(t) * hf, zF); g.lineTo(p[0], p[1]); } g.lineTo(fr[0], fr[1]); g.closePath(); g.fill();
      if (typeof o.farWall === 'function') {   // the caller paints the far wall (clipped to it); no doorway, no far vitrine
        const wall = new Path2D(); wall.moveTo(fl[0], fl[1]); wall.lineTo(sl[0], sl[1]); for (let i = 0; i <= 32; i++) { const t = Math.PI - Math.PI * i / 32, p = hp(Math.cos(t) * hf, sp + Math.sin(t) * hf, zF); wall.lineTo(p[0], p[1]); } wall.lineTo(fr[0], fr[1]); wall.closePath();
        const ac = hp(0, sp, zF);
        g.save(); g.clip(wall); o.farWall(g, { x: fl[0], y: sl[1], w: fr[0] - fl[0], h: fl[1] - sl[1], k: HALL.f / zF, arch: { x: ac[0], y: ac[1], r: hf * HALL.f / zF } }); g.restore();
        g.stroke(wall);   // the outline in the place's line, over the caller's paint
      } else { g.stroke();
      g.beginPath(); const d0 = hp(-520, 0, zF); g.moveTo(d0[0], d0[1]); const d1 = hp(-520, 1300, zF); g.lineTo(d1[0], d1[1]); for (let i = 0; i <= 24; i++) { const t = Math.PI - Math.PI * i / 24, p = hp(Math.cos(t) * 520, 1300 + Math.sin(t) * 520, zF); g.lineTo(p[0], p[1]); } const d2 = hp(520, 0, zF); g.lineTo(d2[0], d2[1]); g.stroke(); } }
    // exhibits along the walls: scaled by depth; most cases hold nothing
    const sAt = Z => HALL.f / Z;
    const ex = [];
    const show = o.exhibits !== false;
    for (const E of (o.items || HALL_EX)) {
      const p = hp(E.X, 0, E.Z), k = sAt(E.Z);
      thin(0.06, () => { g.fillStyle = C.white; g.beginPath(); g.ellipse(p[0], p[1], 210 * k, 26 * k, 0, 0, TAU); g.fill(); });
      g.save(); g.translate(p[0], p[1]); g.scale(k, k);
      let contents = null;
      if (show) {
        if (E.name === 'notebook') contents = (g2, l2) => notebookDraw(g2, { line: 'black', cradleFill: C.white }, l2);
        if (E.name === 'ticket') contents = (g2, l2) => { g2.translate(0, -44); g2.rotate(-0.08); mockTicketDraw(g2, {}, l2); };
        if (E.name === 'hobby') contents = (g2, l2) => hobbyDraw(g2, {}, l2);
      }
      let a;
      if (E.name === 'conversation') {
        g.strokeStyle = C.black; a = show ? emptySeatsDraw(g, {}, lw / k) : { label: { x: 0, y: -226 } };
        g.save(); g.translate(0, a.label.y - 40); if (o.plaques !== false) plaqueDraw(g, Object.assign({ size: PLAQUE_SET }, E.plaque), lw / k); g.restore();
        a = { item: { x: 0, y: -100 }, plaque: { x: 0, y: a.label.y - 40 } };
      } else {
        a = vitrineDraw(g, { h: EP01.PLINTH_H, w: 220, line: 'white', fill: bg, glass: E.name === 'empty' ? 0 : 1, contents, plaque: o.plaques === false ? null : E.plaque }, lw / k);
      }
      g.restore();
      ex.push({ name: E.name, x: p[0], y: p[1], scale: k, item: { x: p[0] + a.item.x * k, y: p[1] + a.item.y * k }, plaque: { x: p[0] + a.plaque.x * k, y: p[1] + a.plaque.y * k } });
    }
    // the shoes, far away at the end of the hall: the one spot of yellow
    const sp0 = hp(0, 0, 11300), ks = sAt(11300);
    let sa = { item: { y: 0 } };
    if (typeof o.farWall !== 'function') {
      g.save(); g.translate(sp0[0], sp0[1]); g.scale(ks, ks);
      sa = vitrineDraw(g, { h: EP01.PLINTH_H, w: 220, line: 'white', fill: bg, cushion: true, contents: o.shoes === false ? null : exhibitContents('shoes', o), plaque: null }, lw / ks);
      g.restore();
    }
    const gz = 3000, gp = hp(260, 0, gz);   // mid-aisle, alone on the floor: about 95 px tall at 1080p
    return { floorY: hp(0, 0, z0)[1], anchors: { exhibits: ex, shoes: { x: sp0[0], y: sp0[1] + sa.item.y * ks, scale: ks }, guard: { x: gp[0], y: gp[1], scale: sAt(gz) },
      vp: { x: HALL.cx, y: HALL.hz }, floorAt: [hp(0, 0, 900), hp(0, 0, 2000), hp(0, 0, 4000)].map(p => ({ x: p[0], y: p[1] })) } };
  };

  // ------------------------------------------------------------------ WARDROBE (00:18 and 07:05, the locked master)
  function wardrobeLayout(o) {
    // 9:16 re-staged (not a crop): window over the dresser on the left, the wardrobe behind Sam on the right
    if (o.portrait) return { PW: 1080, PH: 1920, floorY: 1480, ward: { x0: 600, x1: 1120, top: 700 }, doorL: { free: 492 }, doorR: null,
      dresser: { x0: 110, x1: 390, top: 1190 }, window: { x0: 110, x1: 430, y0: 420, y1: 770 }, sw: { x: 62, y: 960 }, mark: { x: 812, y: 1480 },
      bench: { x0: 640, x1: 1000, seat: 1330 }, battered: { x: 520, y: 1480 }, rest: { x: 540, y: 1480 }, rope: { x0: 90, x1: 410, y: 1490 }, guard: { x: 547, y: 1490 }, cards: { y: 980 }, keys: { x: 352, y: 1190 } };
    // guard = where the guard stands to hook the rope on the right post at 00:30 (POPP pose 'rope', facing -1, SAM_SCALE)
    // mark = Sam's root for the 00:18 reach (POPP reach_shoes drawing 2, facing -1, EP01.SAM_SCALE): his hand stops 55 px short of the box
    return { PW: 1920, PH: 1080, floorY: 930, ward: { x0: 170, x1: 690, top: 150 }, doorL: { free: 62 }, doorR: { free: 800 },
      dresser: { x0: 820, x1: 1100, top: EP01.DRESSER_TOP }, window: { x0: 1340, x1: 1660, y0: 170, y1: 520 }, sw: { x: 1836, y: 560 }, mark: { x: 1520, y: 930 },
      bench: { x0: 1310, x1: 1690, seat: 780 }, battered: { x: 1220, y: 930 }, rest: { x: 1736, y: 930 }, rope: { x0: 800, x1: 1120, y: 956 }, guard: { x: 1256, y: 956 }, cards: { y: 500 }, keys: { x: 1062, y: EP01.DRESSER_TOP } };
  }
  function garment(g, P, x, y, len, kind, r) {
    // hanger + a line-art garment: shirt, jacket, sweater, trousers
    g.beginPath(); g.arc(x, y - 6, 6, Math.PI * 1.1, Math.PI * 2.05); g.stroke();
    P.poly([[x - 34, y + 14], [x, y], [x + 34, y + 14]]);
    const w = kind === 'jacket' ? 46 : kind === 'trousers' ? 30 : 40, sl = kind === 'trousers' ? 0 : len * 0.55;
    if (kind === 'trousers') { P.poly([[x - w, y + 14], [x + w, y + 14], [x + w + 4, y + len], [x + 4, y + len], [x, y + 60], [x - 4, y + len], [x - w - 4, y + len]], true); return; }
    P.poly([[x - 14, y + 8], [x - w, y + 18], [x - w - 10, y + 18 + sl], [x - w + 4, y + 22 + sl], [x - w + 6, y + 50], [x - w + 4, y + len], [x + w - 4, y + len], [x + w - 6, y + 50], [x + w - 4, y + 22 + sl], [x + w + 10, y + 18 + sl], [x + w, y + 18], [x + 14, y + 8]], true);
    if (kind === 'shirt' || kind === 'jacket') P.line(x, y + 12, x, y + len);
    if (kind === 'jacket') { P.line(x - 14, y + 8, x - 4, y + 60); P.line(x + 14, y + 8, x + 4, y + 60); }
    if (kind === 'sweater') { g.save(); g.globalAlpha *= 0.6; P.line(x - w + 4, y + len - 14, x + w - 4, y + len - 14); g.restore(); }
    void r;
  }
  const wardrobeBack = function (g, o, F, P) {
    const L = wardrobeLayout(o), lw = F.lw, bg = F.bg, fl = L.floorY, W0 = L.ward;
    const r = rng(733 + (o.seed || 0));
    // room: skirting, floor
    P.line(0, fl - 18, L.PW, fl - 18); P.line(0, fl, L.PW, fl);
    // window: double frame, sash bars, one flat unremarkable cloud
    { const w = L.window; P.rect(w.x0, w.y0, w.x1 - w.x0, w.y1 - w.y0); P.rect(w.x0 + 14, w.y0 + 14, w.x1 - w.x0 - 28, w.y1 - w.y0 - 28); P.line((w.x0 + w.x1) / 2, w.y0 + 14, (w.x0 + w.x1) / 2, w.y1 - 14); P.line(w.x0 + 14, (w.y0 + w.y1) / 2 + 20, w.x1 - 14, (w.y0 + w.y1) / 2 + 20); P.line(w.x0 - 16, w.y1 + 12, w.x1 + 16, w.y1 + 12);
      g.save(); g.beginPath(); g.rect(w.x0 + 16, w.y0 + 16, w.x1 - w.x0 - 32, w.y1 - w.y0 - 32); g.clip(); blob(g, [[w.x0 + 110, w.y0 + 120, 34], [w.x0 + 150, w.y0 + 104, 42], [w.x0 + 196, w.y0 + 118, 32], [w.x0 + 140, w.y0 + 132, 30]], F.ink, lw, bg); g.restore(); }
    // switch (00:17: the click)
    { const s = L.sw; P.rrect(s.x - 13, s.y - 20, 26, 40, 4); P.rrect(s.x - 4, s.y - (o.lights === false ? -2 : 12), 8, 10, 2); }
    // the wardrobe: carcass, rail, hat shelf, garments, plinth; doors swung open toward camera
    const x0 = W0.x0, x1 = W0.x1, top = W0.top, base = fl - 30;
    g.fillStyle = bg; P.rect(x0, top, x1 - x0, fl - top, bg);
    P.rect(x0 + 16, top + 16, x1 - x0 - 32, base - top - 16);
    P.line(x0, base, x1, base);
    P.line(x0 + 16, top + 76, x1 - 16, top + 76);
    g.save(); g.globalAlpha *= 0.85; for (let i = 0; i < 3; i++) { const sx = x0 + 40 + i * 70; if (sx + 60 > x1 - 20) break; P.rrect(sx, top + 76 - 22 - (i % 2) * 6, 60, 22 + (i % 2) * 6, 5); } g.restore();
    const railY = top + 110; P.line(x0 + 16, railY, x1 - 16, railY);
    const kinds = ['jacket', 'shirt', 'sweater', 'shirt', 'trousers', 'jacket', 'shirt'];
    const gw = 74, n = Math.max(2, Math.floor((x1 - x0 - 60) / gw));
    for (let i = 0; i < n; i++) { const gx = x0 + 52 + i * ((x1 - x0 - 104) / Math.max(1, n - 1)); if (gx < 0) continue; garment(g, P, gx, railY + 8, 300 + r() * 170, kinds[i % kinds.length], r); }
    // doors, open, inner faces: an inset panel; a mirror on the right door
    const door = (hx, fx, mirror) => {
      const q = [[hx, top], [fx, top - 34], [fx, fl + 6], [hx, base + 4]];
      P.poly(q, true, bg);
      const ins = (u, v) => [hx + (fx - hx) * u, top + (base - top) * v + (-34 * (1 - v) + 6 * v) * u * (1 - 0) - 0];
      const i0 = ins(0.18, 0.05), i1 = ins(0.82, 0.05), i2 = ins(0.82, 0.95), i3 = ins(0.18, 0.95);
      g.save(); g.globalAlpha *= 0.75; P.poly([i0, i1, i2, i3], true); if (mirror) { g.globalAlpha *= 0.6; P.line(i0[0] + (i1[0] - i0[0]) * 0.2, i0[1] + 60, i0[0] + (i1[0] - i0[0]) * 0.7, i0[1] + 10); P.line(i0[0] + (i1[0] - i0[0]) * 0.25, i0[1] + 110, i0[0] + (i1[0] - i0[0]) * 0.8, i0[1] + 50); } g.restore();
    };
    if (L.doorL) door(x0, L.doorL.free, false);
    if (L.doorR) door(x1, L.doorR.free, true);
    // dresser (the shoes' plinth in this world)
    { const d = L.dresser; const dt = d.top, db = fl - 20;
      P.rect(d.x0 - 12, dt, d.x1 - d.x0 + 24, 14, bg); P.rect(d.x0, dt + 14, d.x1 - d.x0, db - dt - 14, bg);
      const hh = (db - dt - 14) / 3; for (let i = 1; i < 3; i++) P.line(d.x0, dt + 14 + hh * i, d.x1, dt + 14 + hh * i);
      for (let i = 0; i < 3; i++) for (const u of [0.3, 0.7]) P.circle(d.x0 + (d.x1 - d.x0) * u, dt + 14 + hh * (i + 0.5), 5);
      P.line(d.x0 + 14, db, d.x0 + 14, fl); P.line(d.x1 - 14, db, d.x1 - 14, fl); }
    // present-day dressing on the dresser: a key dish and a coiled charger cable (same in 00:18 and 07:05)
    { const k = L.keys; g.save(); g.translate(k.x, k.y); P.poly([[-20, 0], [20, 0], [26, -10], [-26, -10]], true); P.circle(-6, -16, 6); P.circle(4, -18, 4); P.line(-2, -15, 8, -12); g.restore(); }
    // bench (or stool in 9:16)
    { const b = L.bench; P.rect(b.x0, b.seat, b.x1 - b.x0, 22, bg); for (const lx of [b.x0 + 24, b.x1 - 24]) P.line(lx, b.seat + 22, lx + (lx < (b.x0 + b.x1) / 2 ? -8 : 8), fl); if (!b.stool) for (const lx of [b.x0 + 60, b.x1 - 60]) P.line(lx, b.seat + 22, lx, fl - 12); P.line(b.x0 + 20, fl - 60, b.x1 - 20, fl - 60); }
    // props: the box on the dresser (open at 00:18, closed at 07:05), the battered pair under the bench
    const boxAt = { x: (L.dresser.x0 + L.dresser.x1) / 2 + (EP01.BOX_AT.x - 960), y: L.dresser.top };
    const boxState = o.box == null ? 'open' : o.box;
    let boxA = null;
    if (boxState !== false) { g.save(); g.translate(boxAt.x, boxAt.y); g.lineCap = 'round'; g.lineJoin = 'round'; boxA = drawShoeBox(g, { lid: boxLid(boxState), contents: o.contents == null ? 'shoes' : o.contents, part: 'back', t: o.t }, lw); g.restore(); }
    let rest = null;
    if (o.battered === 'resting') {   // 00:18 (rev 2): Sam starts in socks; the pair rests by the bench, toes to screen left (his facing)
      g.save(); g.translate(L.rest.x, L.rest.y); g.scale(-1, 1); const a = drawPair(g, { pose: 'resting', battered: true }, lw); g.restore();
      const fl2 = p2 => ({ x: L.rest.x - p2.x, y: L.rest.y + p2.y }), sh = side => { const o2 = {}; for (const k in a[side]) o2[k] = fl2(a[side][k]); return o2; };
      rest = { near: sh('left'), far: sh('right') };
    } else if (o.battered) { g.save(); g.translate(L.battered.x, L.battered.y); drawPair(g, { pose: 'kicked', battered: true }, lw); g.restore(); }   // 07:05: kicked off
    const shoeSpot = { x: boxAt.x + BOX_IN.x, y: boxAt.y + BOX_IN.y };
    return { floorY: fl, L, boxAt, boxState, anchors: {
      mark: { x: L.mark.x, y: L.mark.y }, seat: { x: (L.bench.x0 + L.bench.x1) / 2, y: L.bench.seat, w: L.bench.x1 - L.bench.x0, h: fl - L.bench.seat },
      box: { x: boxAt.x, y: boxAt.y, lidFront: boxA ? { x: boxAt.x + boxA.lidFront.x, y: boxAt.y + boxA.lidFront.y } : null, gripL: boxA ? { x: boxAt.x + boxA.gripL.x, y: boxAt.y + boxA.gripL.y } : null, gripR: boxA ? { x: boxAt.x + boxA.gripR.x, y: boxAt.y + boxA.gripR.y } : null },
      shoeSpot, battered: { x: L.battered.x, y: L.battered.y }, batteredRest: Object.assign({ x: L.rest.x, y: L.rest.y }, rest ? { near: rest.near, far: rest.far } : {}), guard: { x: L.guard.x, y: L.guard.y }, rope: { x: L.rope.x0, y: L.rope.y, w: L.rope.x1 - L.rope.x0 }, cards: { x: -140, y: L.cards.y, w: L.PW + 280 },
      switch: { x: L.sw.x, y: L.sw.y }, dresser: { x: L.dresser.x0, y: L.dresser.top, w: L.dresser.x1 - L.dresser.x0, h: fl - L.dresser.top },
      wardrobe: { x: x0, y: top, w: x1 - x0, h: fl - top }, rail: { x: x0 + 16, y: railY, w: x1 - x0 - 32 }, window: { x: L.window.x0, y: L.window.y0, w: L.window.x1 - L.window.x0, h: L.window.y1 - L.window.y0 } } };
  };
  const wardrobeFront = function (g, o, F, P, A) {
    if (A.boxState !== false) { g.save(); g.translate(A.boxAt.x, A.boxAt.y); g.lineCap = 'round'; g.lineJoin = 'round'; drawShoeBox(g, { lid: boxLid(A.boxState), part: 'front' }, F.lw); const hit = o.boxImpact != null ? o.boxImpact : BOX_HIT[A.boxState]; if (hit) boxImpact(g, F.ink, F.lw, hit); g.restore(); }
    if (o.rope) { const L = A.L; g.save(); g.translate(L.rope.x0, L.rope.y); velvetRopeDraw(g, { span: L.rope.x1 - L.rope.x0, rope: o.rope === true ? 1 : o.rope, from: o.ropeFrom, end: ropeLocal(o, o.ropeEnd, L.rope.x0, L.rope.y, 1) }, F.lw); g.restore(); }
  };

  // ------------------------------------------------------------------ THE FOLD (00:18): panels turn on their centre hinges
  // drawA / drawB: (g) => {} draw the whole frame (output px, w × h) for the face (museum) and the back (wardrobe).
  // u 0..1 (step it at 12 fps: S12(t) / duration). Panels turn outside-in, so the centre (the shoes) turns last.
  const EP_BUF = [];
  function epBuf(i, w, h) {
    let c = EP_BUF[i];
    if (!c || c.width !== w || c.height !== h) { c = (typeof OffscreenCanvas !== 'undefined') ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }); c._g = c.getContext('2d'); EP_BUF[i] = c; }
    c._g.setTransform(1, 0, 0, 1, 0, 0); c._g.clearRect(0, 0, w, h); return c;
  }
  function foldPanels(g, drawA, drawB, u, o) {
    o = o || {};
    const x = o.x || 0, y = o.y || 0, w = Math.round(o.w || W), h = Math.round(o.h || H), n = o.n || 5;
    const f = o.persp || w * 1.25, stag = o.stagger == null ? 0.45 : o.stagger, gap = col(o.gap, 'black'), edge = col(o.edge, 'white');
    const A = epBuf(0, w, h), B = epBuf(1, w, h);
    drawA(A._g); drawB(B._g);
    const pw = w / n, mid = (n - 1) / 2, maxR = Math.ceil(mid), out = [];
    g.save(); g.translate(x, y); g.beginPath(); g.rect(0, 0, w, h); g.clip();
    g.fillStyle = gap; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) {
      const rank = maxR - Math.round(Math.abs(i - mid) - (n % 2 ? 0 : 0.5));   // outside first
      const start = maxR ? (rank / maxR) * stag : 0, p = Math.max(0, Math.min(1, (u - start) / (1 - stag)));
      const th = Math.PI * (0.5 - 0.5 * Math.cos(Math.PI * p)), c = Math.cos(th), s = Math.sin(th), face = c >= 0 ? A : B, ac = Math.abs(c);
      const xc = (i + 0.5) * pw, sgn = i < mid ? 1 : -1;
      out.push({ x: i * pw, w: pw, p, theta: th });
      if (ac < 0.02) { g.fillStyle = edge; g.fillRect(xc - 2, h * 0.02, 4, h * 0.96); continue; }
      const strips = o.strips || Math.max(24, Math.ceil(pw * ac / 2));   // ~2 px columns: smooth edges and lines
      for (let j = 0; j < strips; j++) {
        const sx0 = i * pw + j * pw / strips, sx1 = sx0 + pw / strips, dm = (sx0 + sx1) / 2 - xc;
        const z0 = -(sx0 - xc) * s * sgn * (c >= 0 ? 1 : -1), z1 = -(sx1 - xc) * s * sgn * (c >= 0 ? 1 : -1), zm = -dm * s * sgn * (c >= 0 ? 1 : -1);
        const k0 = f / (f + z0), k1 = f / (f + z1), km = f / (f + zm);
        const dx0 = xc + (sx0 - xc) * ac * k0, dx1 = xc + (sx1 - xc) * ac * k1;
        const dh = h * km, dy = h / 2 - dh / 2;
        g.drawImage(face, sx0, 0, sx1 - sx0, h, Math.min(dx0, dx1), dy, Math.abs(dx1 - dx0) + 0.6, dh);
      }
      if (th > 0.01 && th < Math.PI - 0.01) { // turning: shade it and line its edges
        const e0 = xc - pw / 2 * ac * (f / (f + pw / 2 * s * sgn * (c >= 0 ? 1 : -1))), e1 = xc + pw / 2 * ac * (f / (f - pw / 2 * s * sgn * (c >= 0 ? 1 : -1)));
        g.save(); g.globalAlpha = 0.28 * s; g.fillStyle = C.black; g.fillRect(Math.min(e0, e1), 0, Math.abs(e1 - e0), h); g.restore();
        g.save(); g.strokeStyle = edge; g.lineWidth = Math.max(1.5, w / 960); for (const e of [e0, e1]) { g.beginPath(); g.moveTo(e, 0); g.lineTo(e, h); g.stroke(); } g.restore();
      }
    }
    g.restore();
    return { panels: out };
  }

  // ------------------------------------------------------------------ CALENDAR → FLOOR PLAN (06:04), in a box (output px)
  // Stage 0 is Look's month grid (BDR.calendar: line paper, forest ink, single-letter weekdays Lato Black, dates Lato
  // Bold, textless chore blocks); 1 blocks, dates and weekdays drain away and the wall lines thicken; 2 the other lines
  // go, rooms merge, doors open; 3 the plan (cases, the pedestal with the one spot of shoe yellow, the rope, the way in).
  // k = type scale (1 = Look's 1080p sizes; default from the box). first = weekday of day 1 (0 = Monday), days.
  function floorPlan(g, x, y, w, h, o) {
    o = o || {}; const st = Math.max(0, Math.min(3, Math.floor(o.stage || 0))), ink = col(o.ink, 'bottle'), paper = col(o.paper, 'white');
    const k = o.k || Math.min(w / 1000, h / 760), first = o.first == null ? 2 : o.first, days = o.days || 30, cols = 7, rows = Math.ceil((first + days) / 7);
    const headH = 74 * k, dayH = 40 * k, gx0 = x, gy0 = y + headH + dayH, cw = w / cols, ch = (h - headH - dayH) / rows;
    const gx = i => gx0 + i * cw, gy = j => gy0 + j * ch, thin = 1.5 * k, wall = (st === 0 ? 1.5 : st === 1 ? 4 : 6) * k, r = rng(907 + (o.seed || 0));
    g.save();
    g.fillStyle = paper; rr(g, x, y, w, h, 10 * k); g.fill(); g.strokeStyle = ink; g.lineWidth = 2.5 * k; rr(g, x, y, w, h, 10 * k); g.stroke();
    if (st < 2) { g.fillStyle = ink; for (let i = 0; i < 2; i++) { const rx = x + w * (0.3 + i * 0.4); rr(g, rx - 6 * k, y - 14 * k, 12 * k, 30 * k, 6 * k); g.fill(); } }
    const cell = dd => { const i = first + dd - 1; return { cx: gx(i % 7), cy: gy(Math.floor(i / 7)) }; };
    if (st === 0) {
      const bc = (o.blockColours || ['tomato', 'sky', 'tangerine']).map(c2 => col(c2));
      for (let dd = 1; dd <= days; dd++) { if (r() < 0.32) continue; const c = cell(dd), bh = (0.3 + r() * 0.28) * ch; g.fillStyle = bc[Math.floor(r() * bc.length)]; rr(g, c.cx + 8 * k, c.cy + ch - bh - 8 * k, cw - 16 * k, bh, 6 * k); g.fill(); }
      g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      g.font = `900 ${24 * k}px ${EP_STACK.sans}`; if ('letterSpacing' in g) g.letterSpacing = (2.4 * k) + 'px';
      'MTWTFSS'.split('').forEach((c2, i) => g.fillText(c2, x + cw * (i + 0.5), y + headH + 28 * k));
      g.font = `700 ${24 * k}px ${EP_STACK.sans}`; if ('letterSpacing' in g) g.letterSpacing = '0px'; g.textAlign = 'left';
      for (let dd = 1; dd <= days; dd++) { const c = cell(dd); g.fillText(String(dd), c.cx + 14 * k, c.cy + 32 * k); }
    }
    // the walls the plan keeps (grid line indices), its doors
    const wallV = i => i === 0 || i === cols || i === 2 || i === 5;
    const wallH = (i, j) => j === 0 || j === rows || (j === 3 && i < 2) || (j === 2 && i >= 5);
    const doorV = (i, j) => (i === 2 && j === 2) || (i === 5 && (j === 1 || j === 3));
    const doorH = (i, j) => (j === rows && i === 3) || (j === 3 && i === 0) || (j === 2 && i === 6);
    g.lineCap = 'round'; g.strokeStyle = ink;
    const segLine = (x1, y1, x2, y2, isWall, isDoor, vert) => {
      if (st >= 2 && !isWall) return;
      g.lineWidth = isWall ? wall : thin; g.globalAlpha = isWall && st >= 1 ? 1 : 0.5;
      if (st >= 2 && isDoor) {
        const m = vert ? (y1 + y2) / 2 : (x1 + x2) / 2, d = (vert ? ch : cw) * 0.24;
        g.beginPath(); if (vert) { g.moveTo(x1, y1); g.lineTo(x1, m - d); g.moveTo(x1, m + d); g.lineTo(x1, y2); } else { g.moveTo(x1, y1); g.lineTo(m - d, y1); g.moveTo(m + d, y1); g.lineTo(x2, y1); } g.stroke();
        g.lineWidth = thin; g.globalAlpha = 0.8; g.beginPath(); if (vert) { g.moveTo(x1, m - d); g.lineTo(x1 + 2 * d, m - d); g.arc(x1, m - d, 2 * d, 0, Math.PI / 2); } else { g.moveTo(m - d, y1); g.lineTo(m - d, y1 - 2 * d); g.arc(m - d, y1, 2 * d, -Math.PI / 2, 0); } g.stroke();
        return;
      }
      g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    };
    for (let i = 0; i <= cols; i++) for (let j = 0; j < rows; j++) { if ((i === 0 || i === cols) && st === 0) continue; segLine(gx(i), gy(j), gx(i), gy(j + 1), st >= 1 && wallV(i), doorV(i, j), true); }
    for (let j = 0; j <= rows; j++) for (let i = 0; i < cols; i++) { if (j === rows && st === 0) continue; segLine(gx(i), gy(j), gx(i + 1), gy(j), st >= 1 && wallH(i, j), doorH(i, j), false); }
    g.globalAlpha = 1;
    if (st === 3) {
      const u = Math.min(cw, ch), P2 = (i, j) => [gx(i), gy(j)], sq = (i, j) => { const [px, py] = P2(i, j); g.lineWidth = thin * 1.3; g.strokeRect(px - u * 0.15, py - u * 0.15, u * 0.3, u * 0.3); };
      const [cx, cy] = P2(3.5, 2.4), ss = o.shoeScale || 1; g.lineWidth = thin * 1.3; g.beginPath(); g.arc(cx, cy, u * 0.3 * ss, 0, TAU); g.stroke();   // shoeScale: the mark (ring + pair) grows about its centre
      g.fillStyle = C.shoe; g.strokeStyle = C.black; for (const s2 of [-1, 1]) { g.beginPath(); g.ellipse(cx + s2 * u * 0.08 * ss, cy, u * 0.06 * ss, u * 0.15 * ss, 0, 0, TAU); g.fill(); g.lineWidth = thin * 0.8; g.stroke(); }
      g.strokeStyle = ink;
      g.save(); g.strokeStyle = col('tomato'); g.lineWidth = thin * 2; g.setLineDash([u * 0.08, u * 0.06]); g.beginPath(); g.moveTo(gx(3), gy(3.2)); g.lineTo(gx(4), gy(3.2)); g.stroke(); g.restore();
      for (const [i, j] of [[2.45, 0.5], [4.55, 0.5], [2.45, 1.6], [4.55, 1.6], [2.45, 4.25], [4.55, 4.25], [0.5, 0.6], [1.5, 1.6], [0.5, 2.4], [1.4, 4.25], [5.7, 3.6], [6.4, 4.4]]) sq(i, j);
      for (const s2 of [-1, 1]) { const [px, py] = P2(6 + s2 * 0.3, 1); g.strokeRect(px - u * 0.12, py - u * 0.12, u * 0.24, u * 0.24); }
      const [ex0, ey0] = P2(3.5, rows); g.fillStyle = ink; g.beginPath(); g.moveTo(ex0, ey0 - ch * 0.08); g.lineTo(ex0 - u * 0.12, ey0 - ch * 0.3); g.lineTo(ex0 + u * 0.12, ey0 - ch * 0.3); g.closePath(); g.fill();
    }
    if ('letterSpacing' in g) g.letterSpacing = '0px';
    g.restore();
    return { shoes: { x: gx(3.5), y: gy(2.4) }, entrance: { x: gx(3.5), y: gy(rows) }, cell: { w: cw, h: ch }, grid: { x: gx0, y: gy0, w, h: rows * ch } };
  }

  // places: registered with the others (POPW.museum(g, opts) etc.); portrait:true re-stages museum and wardrobe for 9:16
  Object.assign(DEFAULTS, {
    museum: { bg: 'bottle', ink: 'white', accent: 'tomato' }, museumWing: { bg: 'bottle', ink: 'white', accent: 'tomato' }, museumHall: { bg: 'bottle', ink: 'white', accent: 'tomato' },
    wardrobe: { bg: 'sky', ink: 'white', accent: 'cream' }, home: { bg: 'sky', ink: 'white', accent: 'cream' }, pavement: { bg: 'sky', ink: 'white', accent: 'cream' }, bedroomToday: { bg: 'sky', ink: 'white', accent: 'cream' },
  });
  // makePlace maps an anchor point to page px but not the points nested inside it (a case's item and plaque, the
  // box's grips); the Ep01 places map those too, so every anchor they return is in page px.
  function epPlace(name, def) {
    const fn = makePlace(name, def);
    return function (g, opts) {
      const res = fn(g, opts), o = opts || {}, k = o.scale || 1, x = o.x || 0, y = o.y || 0;
      const map = p => { const q = Object.assign({}, p); q.x = x + p.x * k; q.y = y + p.y * k; if (q.w != null) q.w *= k; if (q.h != null) q.h *= k; if (q.scale != null) q.scale *= k; if (q.top != null) q.top = y + p.top * k; return q; };
      const walk = (n, inside) => {
        if (n == null || typeof n !== 'object') return n;
        if (Array.isArray(n)) return n.map(v => walk(v, inside));
        const pt = typeof n.x === 'number' && typeof n.y === 'number', out = inside && pt ? map(n) : Object.assign({}, n);
        for (const kk in out) if (out[kk] && typeof out[kk] === 'object') out[kk] = walk(n[kk], inside || pt);
        return out;
      };
      res.anchors = walk(res.anchors, false);
      return res;
    };
  }
  // §12 home: slate, line art only in the lower-left third (Look B: the chores fill the rest). Floor y 930, skirting
  // y 912, a doorway x 80-300, a coat hook; the lines fade out by x ~760. -> anchors door, hook, floor.
  const homeBack = function (g, o, F, P) {
    const fl = 930, sk = 912, d0 = 80, d1 = 300, top = 236, fade = (x0, x1, y) => { const n = 6; for (let i = 0; i < n; i++) { g.save(); g.globalAlpha *= 1 - i / n; P.line(x0 + (x1 - x0) * i / n, y, x0 + (x1 - x0) * (i + 1) / n, y); g.restore(); } };
    P.line(0, fl, 640, fl); fade(640, 780, fl);
    P.line(0, sk, d0 - 16, sk); P.line(d1 + 16, sk, 600, sk); fade(600, 740, sk);
    P.line(d0 - 16, fl, d0 - 16, top - 16); P.line(d0 - 16, top - 16, d1 + 16, top - 16); P.line(d1 + 16, top - 16, d1 + 16, fl);   // architrave
    P.line(d0, fl, d0, top); P.line(d0, top, d1, top); P.line(d1, top, d1, fl);   // the opening
    g.save(); g.globalAlpha *= 0.5; P.line(d0 + 10, fl - 6, d1 - 10, fl - 6); g.restore();   // threshold
    const hx = 400, hy = 520; P.rect(hx - 40, hy - 8, 80, 16);   // the coat hook: a little rail, two hooks, a scarf
    for (const dx of [-20, 20]) { g.beginPath(); g.moveTo(hx + dx, hy + 8); g.quadraticCurveTo(hx + dx, hy + 30, hx + dx + 12, hy + 26); g.stroke(); }
    P.poly([[hx - 26, hy + 24], [hx - 14, hy + 24], [hx - 8, hy + 170], [hx - 22, hy + 176], [hx - 30, hy + 120]], true);
    return { floorY: fl, anchors: { door: { x: (d0 + d1) / 2, y: fl }, doorTop: { x: (d0 + d1) / 2, y: top }, hook: { x: hx + 20, y: hy + 26 }, floor: { x: 960, y: fl } } };
  };
  // §19 pavement (Look B): side-on line art on slate. A one-point pavement (eye level y 430): back edge 880, the walking
  // line y 930 (feet), kerb 960, road 1002. Slabs 120 long in two rows, kerb stones 240, a low railing on the back edge
  // (top rail ~686, posts every 240). scroll = camera x (+ follows right); at y 930, screen x = world x - scroll, and
  // nearer/farther lines move faster/slower (parallax). Every piece has its own pen seeded by its world index, so the
  // scroll is seamless and the lines don't swim. lip: world x of a front-row joint (snapped to 120; default 2400;
  // false = none) where the next slab is lifted lipH (default 9) at the joint, tilting back to flush.
  // -> anchors floor, kerb, railing, lip {x, y (top of the raised edge on the walking line), h, ground, wx, scroll (the
  // scroll that puts it at x 960)}.
  const PAVE = { vpy: 430, d: 500, fb: 0.9, fj: 0.96, fk: 1.06, fk2: 1.08, kh: 30, slab: 120, kerb: 240, post: 240, bal: 40, rh: 215 };
  const pavementBack = function (g, o, F, P0) {
    const s = o.scroll || 0, Q = PAVE, lw = F.lw, seed = 7001 + F.seed;
    const X = (wx, f) => 960 + (wx - s - 960) * f, Y = (f, h) => Q.vpy + (Q.d - (h || 0)) * f, pt = (wx, f, h) => [X(wx, f), Y(f, h)];
    const pen = i => mkPen(g, seed + i * 31, o.wobble), L = (P, a, b) => P.line(a[0], a[1], b[0], b[1]);
    const thin = (a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };
    const range = (step, f, off) => { const a = Math.floor((s + 960 - (960 + 80) / f - off) / step), b = Math.ceil((s + 960 + (960 + 80) / f - off) / step); const out = []; for (let n = a; n <= b; n++) out.push(n); return out; };
    const lipOn = o.lip !== false, lipW = Math.round((o.lip == null ? 2400 : +o.lip) / Q.slab) * Q.slab, lh = o.lipH == null ? 9 : +o.lipH;
    // the railing (behind): balusters, then rails, then posts over them
    const fr = Q.fb, rt = Q.rh, rb = 34;
    g.save(); g.lineWidth = lw * 0.8;
    for (const n of range(Q.bal, fr, 0)) { if (((n * Q.bal) % Q.post + Q.post) % Q.post === 0) continue; L(pen(n * 7 + 1), pt(n * Q.bal, fr, rb), pt(n * Q.bal, fr, rt - 12)); }
    g.restore();
    for (const n of range(Q.post, fr, 0)) {
      const x0 = n * Q.post, P = pen(n * 7 + 2);
      for (const h of [rt, rt - 12, rb + 10, rb]) L(P, pt(x0, fr, h), pt(x0 + Q.post, fr, h));
    }
    for (const n of range(Q.post, fr, 0)) {
      const x0 = n * Q.post, P = pen(n * 7 + 3), a = pt(x0 - 9, fr, 0), b = pt(x0 + 9, fr, rt + 14);
      P.rect(a[0], b[1], b[0] - a[0], a[1] - b[1], F.bg);
      const c = pt(x0, fr, rt + 28); P.circle(c[0], c[1], 12 * fr, F.bg);   // ball finial
      L(P, pt(x0 - 13, fr, rt + 14), pt(x0 + 13, fr, rt + 14));
    }
    // the pavement: back edge, the long joint, the kerb edge (drawn slab by slab), cross joints (back row staggered)
    for (const n of range(Q.slab, Q.fj, 0)) {
      const x0 = n * Q.slab, P = pen(n * 7 + 4);
      L(P, pt(x0, fr, 0), pt(x0 + Q.slab, fr, 0));
      thin(0.8, () => { L(P, pt(x0, Q.fj, 0), pt(x0 + Q.slab, Q.fj, 0)); L(P, pt(x0 + Q.slab / 2, fr, 0), pt(x0 + Q.slab / 2, Q.fj, 0)); L(P, pt(x0, Q.fj, 0), pt(x0, Q.fk, 0)); });
      L(P, pt(x0, Q.fk, 0), pt(x0 + Q.slab, Q.fk, 0));
      const r = rng(seed + n * 131), k = r();   // a speck or a hairline crack on some slabs, for the close-ups
      if (k < 0.3) thin(0.45, () => { const u = 0.2 + r() * 0.6, f = Q.fj + 0.015 + r() * 0.07, a = pt(x0 + u * Q.slab, f, 0); g.save(); g.lineWidth = lw * 0.6; P.curve([a, [a[0] + 9, a[1] - 2], [a[0] + 16, a[1] + 3], [a[0] + 26, a[1] + 1]]); g.restore(); });
      else if (k < 0.55) thin(0.5, () => { const a = pt(x0 + (0.2 + r() * 0.6) * Q.slab, Q.fj + 0.02 + r() * 0.06, 0); g.fillStyle = F.ink; g.beginPath(); g.arc(a[0], a[1], lw * 0.6, 0, TAU); g.arc(a[0] + 7, a[1] + 2, lw * 0.45, 0, TAU); g.fill(); });
    }
    // the kerb: a narrow top, the face, the gutter line; stones every 240
    for (const n of range(Q.kerb, Q.fk2, 60)) {
      const x0 = n * Q.kerb + 60, P = pen(n * 7 + 5), x1 = x0 + Q.kerb;
      L(P, pt(x0, Q.fk2, 0), pt(x1, Q.fk2, 0)); L(P, pt(x0, Q.fk2, -Q.kh), pt(x1, Q.fk2, -Q.kh));
      thin(0.8, () => { L(P, pt(x0, Q.fk, 0), pt(x0, Q.fk2, 0)); L(P, pt(x0, Q.fk2, 0), pt(x0, Q.fk2, -Q.kh)); });
      thin(0.35, () => L(P, pt(x0, Q.fk2 + 0.03, -Q.kh), pt(x1, Q.fk2 + 0.03, -Q.kh)));   // the gutter
    }
    // the lip: the front-row slab after the joint, lifted lh at the joint and tilting back to flush
    let lip = null;
    if (lipOn) {
      const P = pen(99991), x0 = lipW, x1 = lipW + Q.slab, poly = (pts, a) => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); if (a) shade(g, a); };
      const face = [pt(x0, Q.fj, 0), pt(x0, Q.fk, 0), pt(x0, Q.fk, lh), pt(x0, Q.fj, lh)], wedge = [pt(x0, Q.fk, 0), pt(x0, Q.fk, lh), pt(x1, Q.fk, 0)];
      const top = [pt(x0, Q.fj, lh), pt(x0, Q.fk, lh), pt(x1, Q.fk, 0), pt(x1, Q.fj, 0)];
      poly(face); g.fillStyle = F.bg; g.fill(); shade(g, 0.42); g.stroke();
      poly(top); g.fillStyle = F.bg; g.fill(); g.stroke();
      poly(wedge); g.fillStyle = F.bg; g.fill(); shade(g, 0.3); g.stroke();
      thin(0.55, () => { g.save(); g.lineWidth = lw * 0.6; const a = pt(x0 + 14, Q.fj + 0.035, lh * 0.88); P.curve([a, [a[0] + 10, a[1] + 3], [a[0] + 18, a[1] - 1], [a[0] + 30, a[1] + 2], [a[0] + 37, a[1] + 7]]); g.restore(); });   // a hairline crack
      thin(0.6, () => { g.fillStyle = F.ink; for (const [u, f, r0] of [[-5, 0.985, 0.7], [-9, 1.02, 0.5], [-4, 1.045, 0.55]]) { const a = pt(x0 + u, f, 0); g.beginPath(); g.arc(a[0], a[1], lw * r0, 0, TAU); g.fill(); } });   // grit at the step
      const e = pt(x0, 1, lh), gr = pt(x0, 1, 0);
      lip = { x: e[0], y: e[1], h: lh, ground: { x: gr[0], y: gr[1] }, wx: lipW, scroll: lipW - 960 };
    }
    const top = Y(fr, rt);
    return { floorY: 930, anchors: { floor: { x: 960, y: 930 }, kerb: { x: 960, y: Y(Q.fk, 0) }, railing: { x: 960, y: top }, lip, vp: { x: 960, y: Q.vpy } } };
  };
  const pavePlace = epPlace('pavement', { back: pavementBack });
  const wardrobePlace = epPlace('wardrobe', { back: wardrobeBack, front: wardrobeFront, portrait: true });
  Object.assign(places, {
    museum: epPlace('museum', { back: museumBack, front: museumFront, portrait: true }),
    museumWing: epPlace('museumWing', { back: wingBack, front: wingFront }),
    museumHall: epPlace('museumHall', { back: hallBack }),
    home: epPlace('home', { back: homeBack }),
    // below: place px of road drawn under the 1080 frame (default 400 when scale > 1, else 0), so a zoomed framing
    // with the walking line mid-frame never runs off the place's bottom edge
    pavement: function (g, opts) {
      const o = Object.assign({}, opts || {}), k = o.scale || 1, below = o.below != null ? +o.below : (k > 1 ? 400 : 0);
      if (!(below > 0) || o.clip === false) return pavePlace(g, o);
      const x = o.x || 0, y = o.y || 0; g.save(); g.beginPath(); g.rect(x, y, 1920 * k, (1080 + below) * k); g.clip();
      if (o.fill !== false) { g.fillStyle = col(o.bg, DEFAULTS.pavement.bg); g.fillRect(x, y, 1920 * k, (1080 + below) * k); }
      const res = pavePlace(g, Object.assign({}, o, { clip: false, fill: false })); g.restore(); return res;
    },
    // §8: the wing (stage 3) and the cake display sag into the café. u 0 = museumWing({stage: 3}) + cakeDisplay(1380, 930,
    // {dome: 1, sag: 1}); u 1 = cafe(). Anchors: counterTop {x, y, w}, bell, dome, cake, voucherSpots [2], fork, plate.
    museumToCafe: function (g, opts) {
      const o = Object.assign({}, opts || {}), u = cl01(o.u), k = o.scale || 1, x = o.x || 0, y = o.y || 0;
      const res = places.museumWing(g, Object.assign({}, o, { stage: 3, cafe: u, pop: null, invite: u > 0 ? false : o.invite }));
      if (u <= 0) PROPS.cakeDisplay(g, x + (o.cakeX || CAFE.cake) * k, y + 930 * k, k, { dome: o.dome == null ? 1 : o.dome, sag: o.sag == null ? 1 : o.sag, t: o.t, lw: o.lw != null ? o.lw : Math.max(1.15, 2.75 * k), fill: o.bg });
      res.name = 'museumToCafe'; return res;
    },
    cafe: function (g, opts) { const res = places.museumToCafe(g, Object.assign({}, opts || {}, { u: 1 })); res.name = 'cafe'; return res; },
    wardrobe: wardrobePlace,
    // the 06:47 match cut: the wardrobe set framed close on SHOE_SPOT (same zoom as the museum hold), box open
    bedroomToday: function (g, opts) {
      const o = Object.assign({ box: 'open' }, opts || {}), z = o.zoom || EP01.MATCH_ZOOM, k = o.scale || 1, fr = frameOn(EP01.SHOE_SPOT.x, EP01.SHOE_SPOT.y, z);
      const res = wardrobePlace(g, Object.assign({}, o, { x: (o.x || 0) + fr.x * k, y: (o.y || 0) + fr.y * k, scale: fr.scale * k, lw: o.lw != null ? o.lw : Math.max(1.15, 2.75 * k) * 1.25 }));
      res.name = 'bedroomToday'; return res;
    },
  });
