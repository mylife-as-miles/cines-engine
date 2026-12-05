/* Owner G's helpers (F01, chapter 24 "Animated shorts made in code"), under the namespace MKG.
   Drawn in the kit's look (flat fills, an even ink outline, Nunito), from the shared pieces in film/mk.js. Everything from t;
   nothing random (the screenplay page's bar lengths come from a hash of each row's id).
     MKG.img(g, name, x, y, w, h, src, zoom)   a registered still, cropped to the source rect src [sx, sy, sw, sh] (cover)
     MKG.print(g, name, x, y, w, h, o)       a still as a cream-framed print with its shadow: o.src, o.zoom, o.rot, o.a, o.b (border)
     MKG.page(g, x, y, w, h, o)              a screenplay page drawn as bars (never real text but FADE IN:), its rows' ids as tags in
                                             the margin: o.tag(id) 0..1, o.lit(id) 0..1, o.strike {id, k}. Returns the rows' places
     MKG.reel(g, name, x, y, w, h, o)        a voice take on a tile: o.n (its number), o.lit 0..1, o.tint, o.dim, o.color
     MKG.father / radio / typeIcon / handset / muted (g, x, y, s, o)   small icons, no faces
     MKG.mouth(g, x, y, s, v)                a cartoon mouth (no face around it), v 0..3 how open
     MKG.mixer(g, x, y, w, h, chans)         a mixing desk: chans [{name, level 0..1, color}]
     MKG.calendar(g, x, y, s, a, b, k)       a desk calendar's page flips from day a to day b (k 0..1)
     MKG.strip(g, x, y, w, h, o)             a strip of film: sprocket holes, o.n frames, o.fill
     MKG.stamp(g, x, y, text, k, o)          a red rubber stamp landing (k 0..1), rotated
     MKG.rrPts(x, y, w, h, r) / MKG.trace(g, pts, k, o)   a thin line that draws itself along a closed path (k 0..1) */
(function () {
  'use strict';
  const MKG = window.MKG = window.MKG || {};
  const INK = '#1c1c1c', FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  const C = MKG.C = {
    INK, CORAL: '#E46F5E', TEAL: '#3A8594', TEAL_D: '#28606C', ORANGE: '#EC9547', GOLD: '#F2C37A', YELLOW: '#FFE08A', RED: '#D9443B',
    GREEN: '#5BAA62', VIOLET: '#6B58A0', DARK: '#23262D', SLATE: '#44506A', MUTED: '#6F8296', PAPER: '#FFFDF6', CREAM: '#FFF6E6',
    WALL: '#F5E2C2', PEACH: '#F6D9C2', MINT: '#DCEBDD', SAND: '#EFE3CC', MIST: '#DDE4EA',
  };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, u) => a + (b - a) * u, eo = u => 1 - Math.pow(1 - clamp(u, 0, 1), 3);
  const rr = (g, x, y, w, h, r) => MK.rr(g, x, y, w, h, r), fs = (g, f, lw) => MK.fs(g, f, lw);
  const line = (g, x0, y0, x1, y1, lw, col) => MK.line(g, x0, y0, x1, y1, lw, col), text = (g, s, x, y, o) => MK.text(g, s, x, y, o);
  MKG.FONT = FONT; MKG.MONO = MONO;
  const hash = s => { let h = 7; for (const ch of String(s)) h = (h * 31 + ch.charCodeAt(0)) % 9973; return h; };

  // ------------------------------------------------------------ stills
  MKG.img = function (g, name, x, y, w, h, src, zoom) {
    const im = MK.img[name]; if (!im) return;
    let [sx, sy, sw, sh] = src || [0, 0, im.width, im.height]; const r = w / h;
    if (sw / sh > r) { const nw = sh * r; sx += (sw - nw) / 2; sw = nw; } else { const nh = sw / r; sy += (sh - nh) / 2; sh = nh; }
    const z = zoom || 1; if (z !== 1) { const nw = sw / z, nh = sh / z; sx += (sw - nw) / 2; sy += (sh - nh) / 2; sw = nw; sh = nh; }
    g.drawImage(im, sx, sy, sw, sh, x, y, w, h);
  };
  MKG.print = function (g, name, x, y, w, h, o) {
    o = o || {}; const b = o.b == null ? 14 : o.b;
    g.save(); if (o.a != null) g.globalAlpha *= clamp(o.a, 0, 1);
    if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-(x + w / 2), -(y + h / 2)); }
    rr(g, x - b + 12, y - b + 14, w + 2 * b, h + 2 * b, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    if (b) { rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 8); fs(g, o.frame || '#F3E3C8', 4.6); }
    MKG.img(g, name, x, y, w, h, o.src, o.zoom);
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  };

  // ------------------------------------------------------------ the screenplay page (bars, not words)
  // the rows of a screenplay's opening as its parser numbers them: S scene headings, A action, L lines of dialogue (a cue above)
  MKG.PAGE_ROWS = [{ id: 'S01', kind: 'scene' }, { id: 'A001', kind: 'action', n: 2 }, { id: 'A002', kind: 'action', n: 1 }, { id: 'A003', kind: 'action', n: 2 },
    { id: 'L001', kind: 'dial', n: 2 }, { id: 'L002', kind: 'dial', n: 1 }];
  MKG.page = function (g, x, y, w, h, o) {
    o = o || {}; const rows = o.rows || MKG.PAGE_ROWS, LH = o.lh || 40, GAP = o.gap || 30, M = 186;
    g.save();
    rr(g, x + 14, y + 16, w, h, 12); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x, y, w, h, 12); fs(g, C.PAPER, 4.6);
    line(g, x + M - 18, y + 24, x + M - 18, y + h - 24, 2.4, 'rgba(217,68,59,0.35)');   // the margin rule
    const x0 = x + M, cw = w - M - 44;
    text(g, 'FADE IN:', x0, y + 70, { px: 48, mono: true, w: 700, color: INK });
    let cy = y + 70 + 40 + GAP; const out = [];
    for (const r of rows) {
      const n = r.kind === 'scene' ? 1 : r.kind === 'dial' ? r.n + 1 : r.n, y0 = cy, hh = n * LH, hv = hash(r.id);
      const lit = o.lit ? clamp(o.lit(r.id), 0, 1) : 0;
      if (lit > 0) { g.save(); g.globalAlpha *= lit; rr(g, x0 - 14, y0 - 8, cw + 28, hh + 4, 10); g.fillStyle = '#FFE3B8'; g.fill(); g.lineWidth = 3; g.strokeStyle = C.ORANGE; g.stroke(); g.restore(); }
      for (let i = 0; i < n; i++) {
        const ly = y0 + i * LH + LH / 2 - 4;
        if (r.kind === 'scene') line(g, x0, ly, x0 + cw * (0.62 + (hv % 5) * 0.05), ly, 16, '#3A3F4A');
        else if (r.kind === 'action') line(g, x0, ly, x0 + cw * (i === n - 1 && n > 1 ? 0.45 + (hv % 4) * 0.08 : 0.9 + (hv % 3) * 0.03), ly, 12, '#9AA1AC');
        else if (i === 0) line(g, x0 + cw * 0.38, ly, x0 + cw * 0.62, ly, 14, '#3A3F4A');   // the character cue
        else { const ww = cw * (i === n - 1 && n > 2 ? 0.34 + (hv % 3) * 0.06 : 0.56); line(g, x0 + cw * 0.22, ly, x0 + cw * 0.22 + ww, ly, 12, '#6E7684'); }
      }
      const tk = o.tag ? clamp(o.tag(r.id), 0, 1) : 0;
      if (tk > 0) {
        g.save(); g.globalAlpha *= Math.min(1, tk * 2); const tx = x + 22 + (1 - eo(tk)) * -30, ty = y0 + hh / 2 - 6, col = r.id[0] === 'S' ? C.CORAL : r.id[0] === 'A' ? C.TEAL : C.VIOLET;
        g.font = '700 46px ' + MONO; const tw = g.measureText(r.id).width + 22;
        rr(g, tx, ty - 30, tw, 60, 12); fs(g, col, 3); text(g, r.id, tx + 11, ty + 1, { px: 46, mono: true, w: 700, color: '#FFFFFF' });
        g.restore();
      }
      if (o.strike && o.strike.id === r.id && o.strike.k > 0) {   // the author's cut: a red line through the row, drawn left to right
        const k = eo(o.strike.k); for (let i = 0; i < n; i++) { const ly = y0 + i * LH + LH / 2 - 4; line(g, x0 - 10, ly, x0 - 10 + (cw + 20) * k, ly, 7, C.RED); }
      }
      out.push({ id: r.id, y0, y1: y0 + hh, cy: y0 + hh / 2 - 4 }); cy += hh + GAP;
    }
    g.restore();
    return { rows: out, x0, cw };
  };

  // ------------------------------------------------------------ a voice take on a tile
  MKG.reel = function (g, name, x, y, w, h, o) {
    o = o || {}; const lit = clamp(o.lit || 0, 0, 1);
    g.save(); if (o.a != null) g.globalAlpha *= clamp(o.a, 0, 1);
    rr(g, x + 8, y + 10, w, h, 16); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill();
    rr(g, x, y, w, h, 16); fs(g, lit > 0.5 ? '#FFE9CF' : (o.fill || C.PAPER), 4);
    if (o.tint) { g.save(); rr(g, x, y, w, h, 16); g.clip(); g.fillStyle = o.tint; g.fillRect(x, y, w, h); g.restore(); rr(g, x, y, w, h, 16); fs(g, null, 4); }
    let wx = x + 22;
    if (o.n != null) { g.beginPath(); g.arc(x + 46, y + h / 2, 30, 0, 7); fs(g, lit > 0.5 ? C.ORANGE : (o.numFill || '#5D6878'), 3); text(g, String(o.n), x + 46, y + h / 2 + 2, { px: 48, w: 900, align: 'center', color: '#FFFFFF' }); wx = x + 90; }
    MKD.wave(g, name, wx, y + 14, x + w - 18 - wx, h - 28, { color: lit > 0.5 ? '#C8641E' : (o.color || C.TEAL_D) });
    if (lit > 0) { g.save(); g.globalAlpha *= lit; rr(g, x - 8, y - 8, w + 16, h + 16, 22); g.lineWidth = 8; g.strokeStyle = C.ORANGE; g.stroke(); g.restore(); }
    if (o.dim > 0) { rr(g, x, y, w, h, 16); g.fillStyle = 'rgba(245,226,194,' + clamp(o.dim, 0, 1) * 0.6 + ')'; g.fill(); }
    g.restore();
  };

  // ------------------------------------------------------------ small icons (no faces)
  MKG.father = function (g, x, y, s, o) {   // a grown-up's head and shoulders, one flat colour: who speaks, not a portrait
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); const col = o.color || '#5D6E82';
    g.beginPath(); g.moveTo(-70, 60); g.bezierCurveTo(-70, -6, -40, -18, 0, -18); g.bezierCurveTo(40, -18, 70, -6, 70, 60); g.closePath(); fs(g, col, 4.6);
    g.beginPath(); g.arc(0, -58, 36, 0, 7); fs(g, col, 4.6);
    g.restore();
  };
  MKG.radio = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); const col = o.color || '#7A8C9E';
    line(g, 30, -36, 70, -92, 6, INK); g.beginPath(); g.arc(70, -92, 8, 0, 7); fs(g, '#B8BEC6', 3);
    rr(g, -76, -40, 152, 100, 16); fs(g, col, 4.6);
    g.beginPath(); g.arc(-30, 10, 30, 0, 7); fs(g, '#3D4652', 3.4);
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (i * i + j * j <= 5) { g.beginPath(); g.arc(-30 + i * 10, 10 + j * 10, 2.6, 0, 7); g.fillStyle = '#9AA6B4'; g.fill(); }
    rr(g, 16, -16, 46, 26, 6); fs(g, '#E8E2D0', 3); line(g, 26, -3, 50, -3, 3, C.RED);
    g.beginPath(); g.arc(40, 36, 11, 0, 7); fs(g, '#3D4652', 3);
    g.restore();
  };
  MKG.typeIcon = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s);
    rr(g, -66, -50, 132, 100, 14); fs(g, o.fill || C.YELLOW, 4.6); text(g, 'Aa', 0, 4, { px: 60, w: 900, align: 'center', color: INK });
    g.restore();
  };
  MKG.handset = function (g, x, y, s, o) {   // an old telephone receiver
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.rotate(-0.5);
    g.beginPath(); g.moveTo(-70, -30); g.quadraticCurveTo(0, -70, 70, -30); g.lineTo(76, -6); g.quadraticCurveTo(0, -38, -76, -6); g.closePath(); fs(g, o.color || '#E8ECF2', 4.6);
    rr(g, -96, -18, 52, 40, 12); fs(g, o.color || '#E8ECF2', 4.6); rr(g, 44, -18, 52, 40, 12); fs(g, o.color || '#E8ECF2', 4.6);
    g.restore();
  };
  MKG.muted = function (g, x, y, s) {   // a speaker with a line through it: not voiced
    g.save(); g.translate(x, y); g.scale(s, s);
    g.beginPath(); [[-50, -18], [-24, -18], [4, -46], [4, 46], [-24, 18], [-50, 18]].forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.closePath(); fs(g, '#E8ECF2', 4);
    line(g, -62, 44, 40, -48, 12, INK); line(g, -62, 44, 40, -48, 6, C.RED);
    g.restore();
  };

  // ------------------------------------------------------------ a cartoon mouth (no face around it); v 0..3
  MKG.mouth = function (g, x, y, s, v) {
    v = clamp(v, 0, 3); const W = 120, open = v * 24, U = 24, L = 30;
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round';
    // the lips: a cupid's bow over a full lower lip; the lower lip drops as the mouth opens
    g.beginPath(); g.moveTo(-W, 0);
    g.bezierCurveTo(-W * 0.55, -U * 1.5, -W * 0.18, -U * 1.35, 0, -U * 0.8); g.bezierCurveTo(W * 0.18, -U * 1.35, W * 0.55, -U * 1.5, W, 0);
    g.bezierCurveTo(W * 0.6, L * 1.6 + open * 1.25, -W * 0.6, L * 1.6 + open * 1.25, -W, 0); g.closePath(); fs(g, '#D9707A', 4.6);
    if (open < 2) { g.beginPath(); g.moveTo(-W * 0.86, 2); g.quadraticCurveTo(0, 12, W * 0.86, 2); g.lineWidth = 5; g.strokeStyle = '#6E2A36'; g.lineCap = 'round'; g.stroke(); }
    else {   // the opening: dark, the top teeth, the tongue when wide
      const inner = () => { g.beginPath(); g.moveTo(-W * 0.82, 2); g.bezierCurveTo(-W * 0.4, -open * 0.35, W * 0.4, -open * 0.35, W * 0.82, 2); g.bezierCurveTo(W * 0.45, open * 1.15 + 6, -W * 0.45, open * 1.15 + 6, -W * 0.82, 2); g.closePath(); };
      inner(); fs(g, '#4A1A24', 0); g.save(); inner(); g.clip();
      g.fillStyle = '#FFFFFF'; g.fillRect(-W * 0.6, -open * 0.4 - 4, W * 1.2, Math.min(16, 4 + open * 0.3));
      if (v > 1.5) { g.beginPath(); g.ellipse(0, open * 0.95 + 4, W * 0.42, open * 0.38, 0, 0, 7); g.fillStyle = '#C9505C'; g.fill(); }
      g.restore(); inner(); fs(g, null, 3.4);
    }
    g.beginPath(); g.ellipse(-W * 0.3, L * 0.9 + open * 0.75, W * 0.18, 5, 0, 0, 7); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fill();   // a glint on the lower lip
    g.restore();
  };

  // ------------------------------------------------------------ the mixing desk
  MKG.mixer = function (g, x, y, w, h, chans, o) {
    o = o || {}; g.save();
    rr(g, x + 12, y + 14, w, h, 24); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 24); fs(g, '#2E323A', 4.6);
    const n = chans.length, cw = w / n, top = y + 60, bot = y + h - 120;
    chans.forEach((ch, i) => {
      const cx = x + cw * (i + 0.5), lv = clamp(ch.level, 0, 1);
      for (let k = 0; k <= 8; k++) { const ty = lerp(bot, top, k / 8); line(g, cx - 54, ty, cx - 34, ty, 3, '#6A7280'); line(g, cx + 34, ty, cx + 54, ty, 3, '#6A7280'); }
      rr(g, cx - 10, top - 10, 20, bot - top + 20, 10); fs(g, '#14171C', 3);
      const ky = lerp(bot, top, lv);
      rr(g, cx - 40, ky - 24, 80, 48, 10); fs(g, ch.color || '#C9D0D8', 4); line(g, cx - 28, ky, cx + 28, ky, 4, INK);
      text(g, ch.name, cx, y + h - 60, { px: 48, w: 900, align: 'center', color: ch.labelColor || '#E8ECF2', maxW: cw - 16 });
    });
    g.restore();
  };

  // ------------------------------------------------------------ the desk calendar (one page a day)
  MKG.calendar = function (g, x, y, s, a, b, k, o) {
    o = o || {}; k = clamp(k, 0, 1); g.save(); g.translate(x, y); g.scale(s, s);
    const W = 300, H = 330;
    rr(g, -W / 2 + 12, -H / 2 + 16, W, H, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    const page = (day) => {
      rr(g, -W / 2, -H / 2, W, H, 22); fs(g, C.PAPER, 4.6);
      g.save(); rr(g, -W / 2, -H / 2, W, 96, 22); g.clip(); g.fillStyle = C.RED; g.fillRect(-W / 2, -H / 2, W, 96); g.restore();
      line(g, -W / 2, -H / 2 + 96, W / 2, -H / 2 + 96, 3.4, INK);
      text(g, o.month || 'NOV', 0, -H / 2 + 52, { px: 56, w: 900, align: 'center', color: '#FFFFFF' });
      text(g, String(day), 0, 56, { px: 150, w: 900, align: 'center', color: INK });
    };
    page(b);
    if (k < 1) {   // the old page lifts away over the top
      const sy = Math.cos(k * Math.PI * 0.5);
      g.save(); g.translate(0, -H / 2); g.scale(1, Math.max(0.02, sy)); g.translate(0, H / 2); g.globalAlpha *= clamp((1 - k) * 2.5, 0, 1); page(a);
      if (k > 0) { rr(g, -W / 2, -H / 2, W, H, 22); g.fillStyle = 'rgba(28,28,28,' + 0.25 * k + ')'; g.fill(); }
      g.restore();
    }
    for (const rx of [-80, 80]) { rr(g, rx - 10, -H / 2 - 26, 20, 50, 10); fs(g, '#B8BEC6', 3.4); }
    g.restore();
  };

  // ------------------------------------------------------------ a strip of film
  MKG.strip = function (g, x, y, w, h, o) {
    o = o || {}; const n = o.n || 6, hole = h * 0.16, pad = h * 0.07;
    g.save();
    rr(g, x + 10, y + 12, w, h, 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 10); fs(g, '#2A2D33', 4.6);
    for (let hx = x + 22; hx < x + w - 30; hx += 52) { for (const hy of [y + pad, y + h - pad - hole]) { rr(g, hx, hy, 26, hole, 5); g.fillStyle = '#E8E2D6'; g.fill(); } }
    const fy = y + pad * 2 + hole, fh = h - 2 * (pad * 2 + hole), fw = (w - 40 - (n - 1) * 18) / n;
    for (let i = 0; i < n; i++) { const fx = x + 20 + i * (fw + 18); rr(g, fx, fy, fw, fh, 6); fs(g, o.fills ? o.fills[i % o.fills.length] : (o.fill || '#5B6B7E'), 3); }
    g.restore();
    return { fy, fh };
  };

  // ------------------------------------------------------------ a rubber stamp landing (k 0..1): big and faint to its size
  MKG.stamp = function (g, x, y, s, k, o) {
    o = o || {}; if (!(k > 0)) return; k = clamp(k, 0, 1); const e = eo(k), sc = 1 + 0.7 * (1 - e), px = o.px || 56, col = o.color || C.RED;
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.rotate(o.rot == null ? -0.1 : o.rot); g.scale(sc, sc);
    g.font = '900 ' + px + 'px ' + FONT; const w = g.measureText(s).width + px * 1.3, h = px * 1.75;
    rr(g, -w / 2, -h / 2, w, h, 14); g.fillStyle = 'rgba(255,255,255,0.92)'; g.fill(); g.lineWidth = 8; g.strokeStyle = col; g.stroke();
    rr(g, -w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 9); g.lineWidth = 2.4; g.stroke();
    text(g, s, 0, 3, { px, w: 900, align: 'center', color: col });
    g.restore();
  };

  // ------------------------------------------------------------ a line that draws itself along a path
  // rrPts: a rounded rectangle as points, starting at its bottom-left corner's end and running clockwise (closed by the caller)
  MKG.rrPts = function (x, y, w, h, r, seg) {
    seg = seg || 8; r = Math.min(r, w / 2, h / 2); const P = [];
    const arc = (cx, cy, a0, a1) => { for (let i = 0; i <= seg; i++) { const a = a0 + (a1 - a0) * i / seg; P.push(cx + r * Math.cos(a), cy + r * Math.sin(a)); } };
    arc(x + r, y + h - r, Math.PI / 2, Math.PI); arc(x + r, y + r, Math.PI, Math.PI * 1.5); arc(x + w - r, y + r, -Math.PI / 2, 0); arc(x + w - r, y + h - r, 0, Math.PI / 2);
    P.push(P[0], P[1]); return P;
  };
  MKG.trace = function (g, pts, k, o) {
    o = o || {}; k = clamp(k, 0, 1); if (k <= 0) return; const lw = o.lw || 6;
    let L = 0; const seg = []; for (let i = 2; i < pts.length; i += 2) { const d = Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]); seg.push(d); L += d; }
    let left = L * k, hx = pts[0], hy = pts[1];
    const path = () => { g.beginPath(); g.moveTo(pts[0], pts[1]); let rem = left; for (let i = 2, j = 0; i < pts.length && rem > 0; i += 2, j++) { const u = Math.min(1, rem / (seg[j] || 1)); hx = lerp(pts[i - 2], pts[i], u); hy = lerp(pts[i - 1], pts[i + 1], u); g.lineTo(hx, hy); rem -= seg[j]; } };
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    path(); g.lineWidth = lw + (o.edge == null ? 5 : o.edge); g.strokeStyle = o.edgeColor || 'rgba(28,28,28,0.55)'; g.stroke();
    path(); g.lineWidth = lw; g.strokeStyle = o.color || C.YELLOW; g.stroke();
    if (k < 1) { g.beginPath(); g.arc(hx, hy, lw * 1.6, 0, 7); g.fillStyle = o.color || C.YELLOW; g.fill(); g.lineWidth = 2; g.strokeStyle = INK; g.stroke(); }
    g.restore();
  };
})();
