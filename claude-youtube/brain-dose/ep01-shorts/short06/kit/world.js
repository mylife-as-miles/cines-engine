/*!
 * short06/kit/world.js: POPW.short06, the props of Brain Dose Short 06, "Why You Suddenly Feel Behind in Life"
 * (9:16, 1080 x 1920). Owner: the Short 06 director.
 *
 * LOAD after pop-test/kit/pop_world.js (and brain-dose/kit/bd_research.js for the fonts):
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../kit/world.js"></script>
 * It ADDS ONE KEY to POPW, POPW.short06. Nothing in POPW is replaced, wrapped or patched, so every earlier call draws
 * exactly as before.
 *
 * CONVENTIONS, as POPW props: POPW.short06.<prop>(g, x, y, s = 1, opts) -> anchors in the call's px. opts.lw is in the
 * call's px (a page zoomed by k passes 2.75 / k). Deterministic: no Math.random, no clock. Colour: forest, ochre, paper
 * and the editorial family (bible 07); no #F8CC00, no lavender, no glow blue (refused at load). Wordless, except the
 * plaques (Marcellus caps: only the script's own words, passed in by the page).
 *
 *   C                                  the colours
 *   artFrame(g, x, y, s, {w, h, part 'all'|'back'|'rail', paint(g, inner), tint, lw})   a gilt picture frame; origin =
 *                                      its centre. part 'back' = moulding + painting; 'rail' = the bottom rail alone (draw
 *                                      it again over a figure that stands behind it). -> {outer, inner, sill, top}
 *   plaque(g, x, y, s, {title, size, lw})   a museum plaque, centred on x, top at y: ochre edge, cream face, four pins,
 *                                      Marcellus caps (size = title px at s 1, default 46). -> {x, y, w, h}
 *   clock(g, x, y, r, {hour, min, sec, lw, squash [sx, sy]})   a big wall clock (angles in turns, 0 = 12 o'clock)
 *   sketchbook(g, x, y, s, {open 0-1, rot, page(g, r), lw})   top-bound spiral sketchbook, origin = its centre;
 *                                      300 x 400 at s 1; open lifts the terracotta cover over the rings (3 drawings).
 *                                      page(g, r) draws on the open page (r = {x, y, w, h}, unrotated book px). -> {page}
 *   pencil(g, x, y, s, {rot, click 0-1, lw})   a mechanical pencil, origin = the lead's tip; rot = the angle from the tip
 *                                      to the cap (rad). click: the cap pressed (the lead steps out). -> {cap, grip}
 *   strokes(g, x, y, size, text, {u 0-1, lw, colour})   hand-drawn marks: '1' '9' '-' '=' '?' and '~' (a scrawled,
 *                                      unreadable number); u draws them pen-first in order. -> {end [x, y], w}
 *   stair(g, x, y, steps, w, h, {u 0-1, lw, colour})   a stair line rising right from (x, y): u draws it in order.
 *   campusPaper(g, x, y, s, {lw, turn 0-1})   a folded campus paper, 300 x 420 at s 1, origin = its centre: a wordless
 *                                      masthead bar, headline bars, the profile photo (a student with a medal), columns.
 *                                      turn: a soft page turn (the right half lifts over, 3 drawings).
 *   flipCalendar(g, x, y, s, {left, flipped, flip 0-1, unfold 0-1, lw, perPage, cross, label, ring})   a wall flip
 *                                      calendar, origin = the binding's centre; page 360 x 280 at s 1, no numbers.
 *                                      left = pages still to come (the stack's depth, perPage px each at s 1),
 *                                      flipped = pages turned over the top, flip = one page mid-turn (outlined, shadowed),
 *                                      cross = days crossed off in muted terracotta (of 35), label = a word on the header
 *                                      band (the last page: GRADUATION), ring = the last day circled.
 */
(function (W) {
  'use strict';
  const POPW = W.POPW;
  if (!POPW) throw new Error('short06 world.js: load pop-test/kit/pop_world.js first');
  const TAU = Math.PI * 2;
  const C = {
    forest: '#23432F', forestDeep: '#1A3324', forestMid: '#2D5540', ochre: '#D8A84E', ochreDeep: '#A9813A', ochreLight: '#E8C77E',
    paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC', ink: '#1B1820', terracotta: '#C4553D', terraDeep: '#9E4231',
    slate: '#5F7FA0', moss: '#8A8A45', teal: '#3E6B6A', rule: '#D9D1BF', soft: '#6B6470', graphite: '#55505A', steel: '#B9B3AA', rose: '#D9957F',
  };
  // banned: #F8CC00 (within 40), lavenders (within 28), glow blue #86CFEA (within 28)
  const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const far = (a, b, d) => { const p = hexRGB(a), q = hexRGB(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > d; };
  for (const k in C) {
    if (!far(C[k], '#F8CC00', 40) || !far(C[k], '#86CFEA', 28) || !far(C[k], '#B7A6E3', 28) || !far(C[k], '#E4DCF6', 28) || !far(C[k], '#8F7CC2', 28))
      throw new Error('short06 world.js: banned colour ' + k + ' ' + C[k]);
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const LW = 2.75;

  // ------------------------------------------------------------------ the picture frame
  function artFrame(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const w = (o.w || 520) * s, h = (o.h || 640) * s, m = (o.m || 38) * s, lw = o.lw || LW;
    const X0 = x - w / 2, Y0 = y - h / 2, inner = { x: X0 + m, y: Y0 + m, w: w - 2 * m, h: h - 2 * m };
    const part = o.part || 'all';
    g.save(); g.lineJoin = 'round'; g.strokeStyle = C.ink; g.lineWidth = lw;
    const moulding = (clipRail) => {
      g.save();
      if (clipRail) { g.beginPath(); g.rect(X0 - lw * 2, inner.y + inner.h, w + lw * 4, m + lw * 2); g.clip(); }
      g.fillStyle = C.ochre; rr(g, X0, Y0, w, h, 4 * s); g.fill();
      // the bevel: darker inner lip, lighter outer bead
      g.fillStyle = C.ochreDeep; g.beginPath(); g.rect(X0 + m * .62, Y0 + m * .62, w - m * 1.24, h - m * 1.24); g.rect(inner.x, inner.y, inner.w, inner.h); g.fill('evenodd');
      g.strokeStyle = C.ochreLight; g.lineWidth = lw * .8; g.strokeRect(X0 + m * .28, Y0 + m * .28, w - m * .56, h - m * .56);
      g.strokeStyle = C.ink; g.lineWidth = lw;
      rr(g, X0, Y0, w, h, 4 * s); g.stroke(); g.strokeRect(inner.x, inner.y, inner.w, inner.h);
      // mitres
      g.lineWidth = lw * .6; g.beginPath();
      g.moveTo(X0, Y0); g.lineTo(inner.x, inner.y); g.moveTo(X0 + w, Y0); g.lineTo(inner.x + inner.w, inner.y);
      g.moveTo(X0, Y0 + h); g.lineTo(inner.x, inner.y + inner.h); g.moveTo(X0 + w, Y0 + h); g.lineTo(inner.x + inner.w, inner.y + inner.h); g.stroke();
      g.restore();
    };
    if (part === 'all' || part === 'back') {
      moulding(false);
      g.save(); g.beginPath(); g.rect(inner.x, inner.y, inner.w, inner.h); g.clip();
      g.fillStyle = o.tint || C.cream; g.fillRect(inner.x, inner.y, inner.w, inner.h);
      if (o.paint) o.paint(g, inner);
      g.restore();
      g.strokeStyle = C.ink; g.lineWidth = lw; g.strokeRect(inner.x, inner.y, inner.w, inner.h);
    }
    if (part === 'rail') moulding(true);
    g.restore();
    return { outer: { x: X0, y: Y0, w, h }, inner, sill: inner.y + inner.h, top: Y0, bottom: Y0 + h, m };
  }
  // the studio painted inside a frame: a wall field, a window block and a small easel (no words)
  function studio(g, r, o) {
    o = o || {};
    const k = r.w / 444;
    g.fillStyle = o.wall || C.cream; g.fillRect(r.x, r.y, r.w, r.h);
    g.fillStyle = o.block || C.terracotta; g.globalAlpha = .9; g.fillRect(r.x + r.w * .56, r.y + r.h * .08, r.w * .34, r.h * .3); g.globalAlpha = 1;
    g.fillStyle = o.floor || C.ochreLight; g.fillRect(r.x, r.y + r.h * .78, r.w, r.h * .22);
    g.strokeStyle = C.ink; g.lineWidth = (o.lw || LW) * .8;
    g.beginPath(); g.moveTo(r.x, r.y + r.h * .78); g.lineTo(r.x + r.w, r.y + r.h * .78); g.stroke();
    // the easel and its canvas (a few strokes of colour on it)
    const ex = r.x + r.w * (o.easelX == null ? .8 : o.easelX), ey = r.y + r.h * .52;
    g.beginPath(); g.moveTo(ex - 40 * k, r.y + r.h * .92); g.lineTo(ex, ey - 60 * k); g.lineTo(ex + 40 * k, r.y + r.h * .92); g.stroke();
    g.fillStyle = C.paper; g.fillRect(ex - 52 * k, ey - 70 * k, 104 * k, 84 * k); g.strokeRect(ex - 52 * k, ey - 70 * k, 104 * k, 84 * k);
    g.fillStyle = o.daub || C.forest; g.fillRect(ex - 40 * k, ey - 12 * k, 80 * k, 16 * k);
    g.fillStyle = C.ochre; g.beginPath(); g.arc(ex + 18 * k, ey - 40 * k, 12 * k, 0, TAU); g.fill();
  }

  // ------------------------------------------------------------------ plaque
  function plaque(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const size = (o.size || 46) * s, title = String(o.title || '').toUpperCase(), lw = o.lw || LW;
    const kick = o.kicker ? String(o.kicker).toUpperCase() : '', ks = size * .46, kh = kick ? ks * 1.25 : 0;
    g.save();
    let kw = 0;
    if (kick) { g.font = `400 ${ks}px Marcellus`; if ('letterSpacing' in g) g.letterSpacing = (ks * .16) + 'px'; kw = g.measureText(kick).width; }
    g.font = `400 ${size}px Marcellus`; if ('letterSpacing' in g) g.letterSpacing = (size * .1) + 'px';
    const tw = Math.max(g.measureText(title).width, kw), w = tw + size * 1.7, h = size * 1.95 + kh, x0 = x - w / 2;
    const e = Math.max(2, 5 * s);
    g.fillStyle = C.ochre; rr(g, x0 - e, y - e, w + 2 * e, h + 2 * e, 8 * s); g.fill();
    g.strokeStyle = C.ink; g.lineWidth = lw * .8; g.stroke();
    g.fillStyle = C.cream; rr(g, x0, y, w, h, 5 * s); g.fill();
    g.fillStyle = C.ochreDeep;
    [[x0 + 12 * s, y + 12 * s], [x0 + w - 12 * s, y + 12 * s], [x0 + 12 * s, y + h - 12 * s], [x0 + w - 12 * s, y + h - 12 * s]].forEach(([a, b]) => { g.beginPath(); g.arc(a, b, 3.5 * s, 0, TAU); g.fill(); });
    g.fillStyle = C.forest; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillText(title, x + size * .05, y + kh + size * 1.33);
    if (kick) { g.font = `400 ${ks}px Marcellus`; if ('letterSpacing' in g) g.letterSpacing = (ks * .16) + 'px'; g.fillStyle = C.soft; g.fillText(kick, x + ks * .08, y + ks * 1.55); }
    if ('letterSpacing' in g) g.letterSpacing = '0px';
    g.restore();
    return { x: x0, y, w, h };
  }

  // ------------------------------------------------------------------ the clock
  function clock(g, x, y, r, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y); if (o.squash) g.scale(o.squash[0], o.squash[1]);
    g.lineWidth = lw; g.strokeStyle = C.ink;
    g.fillStyle = C.forestDeep; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = C.ochre; g.beginPath(); g.arc(0, 0, r * .93, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = C.paper; g.beginPath(); g.arc(0, 0, r * .84, 0, TAU); g.fill(); g.stroke();
    for (let i = 0; i < 60; i++) {
      const a = i / 60 * TAU, big = i % 5 === 0, r1 = r * .78, r0 = big ? r * .66 : r * .74;
      g.lineWidth = big ? Math.max(lw * 1.6, r * .028) : lw * .7;
      g.beginPath(); g.moveTo(Math.sin(a) * r0, -Math.cos(a) * r0); g.lineTo(Math.sin(a) * r1, -Math.cos(a) * r1); g.stroke();
    }
    const hand = (turns, len, wid, col) => {
      const a = turns * TAU; g.save(); g.rotate(a);
      g.fillStyle = col; g.beginPath(); g.moveTo(-wid / 2, len * .12); g.lineTo(-wid * .3, -len); g.lineTo(wid * .3, -len); g.lineTo(wid / 2, len * .12); g.closePath(); g.fill();
      g.lineWidth = lw * .7; g.strokeStyle = C.ink; g.stroke(); g.restore();
    };
    hand(o.hour == null ? .30 : o.hour, r * .42, r * .07, C.ink);
    hand(o.min == null ? .0 : o.min, r * .62, r * .05, C.ink);
    if (o.sec != null) { g.save(); g.rotate(o.sec * TAU); g.strokeStyle = C.terracotta; g.lineWidth = Math.max(lw, r * .014); g.beginPath(); g.moveTo(0, r * .14); g.lineTo(0, -r * .72); g.stroke(); g.restore(); }
    g.fillStyle = C.terracotta; g.beginPath(); g.arc(0, 0, r * .04, 0, TAU); g.fill(); g.lineWidth = lw * .6; g.stroke();
    g.restore();
  }

  // ------------------------------------------------------------------ sketchbook
  function sketchbook(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW;
    const w = 300 * s, h = 400 * s, open = o.open == null ? 1 : o.open;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
    const page = { x: -w / 2, y: -h / 2, w, h };
    g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round';
    // the back board and page block
    g.fillStyle = C.terraDeep; rr(g, -w / 2 - 4 * s, -h / 2, w + 8 * s, h + 7 * s, 6 * s); g.fill(); g.stroke();
    g.fillStyle = C.paper; g.fillRect(-w / 2, -h / 2, w, h); g.strokeRect(-w / 2, -h / 2, w, h);
    if (open > .5 && o.page) { g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); o.page(g, page); g.restore(); }
    // the cover: closed (0) covers the page; it flips up over the rings: its visible height shrinks, then it sits above
    if (open < 1) {
      const u = open, ch = u < .5 ? h * (1 - u * 2) : h * .18 * (u - .5) * 2;
      g.fillStyle = C.terracotta;
      if (u < .5) { g.fillRect(-w / 2, -h / 2, w, ch); g.strokeRect(-w / 2, -h / 2, w, ch); }
      else { g.fillRect(-w / 2, -h / 2 - ch, w, ch); g.strokeRect(-w / 2, -h / 2 - ch, w, ch); }
    } else if (o.cover !== false) {
      g.fillStyle = C.terracotta; g.fillRect(-w / 2, -h / 2 - h * .18, w, h * .18); g.strokeRect(-w / 2, -h / 2 - h * .18, w, h * .18);
    }
    // the rings
    g.strokeStyle = C.graphite; g.lineWidth = Math.max(lw, 4 * s);
    for (let i = 0; i < 9; i++) { const rx = -w / 2 + w * (i + .5) / 9; g.beginPath(); g.ellipse(rx, -h / 2, 7 * s, 13 * s, 0, 0, TAU); g.stroke(); }
    g.restore();
    return { page };
  }

  // ------------------------------------------------------------------ pencil
  function pencil(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW, rot = o.rot == null ? -Math.PI / 4 : o.rot;
    const L = 190 * s, wd = 14 * s, lead = (o.click ? 4 : 7) * s;
    g.save(); g.translate(x, y); g.rotate(rot); g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round';
    // along +x from the tip
    g.fillStyle = C.graphite; g.fillRect(0, -1.6 * s, lead, 3.2 * s);
    g.fillStyle = C.steel; g.beginPath(); g.moveTo(lead, -2 * s); g.lineTo(lead + 26 * s, -wd / 2); g.lineTo(lead + 26 * s, wd / 2); g.lineTo(lead, 2 * s); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = C.forestMid; g.fillRect(lead + 26 * s, -wd / 2, 34 * s, wd); g.strokeRect(lead + 26 * s, -wd / 2, 34 * s, wd);   // the grip
    g.fillStyle = C.ochre; g.fillRect(lead + 60 * s, -wd / 2, L - 60 * s - lead, wd); g.strokeRect(lead + 60 * s, -wd / 2, L - 60 * s - lead, wd);
    const cap = L + (o.click ? -5 * s : 0);
    g.fillStyle = C.steel; g.fillRect(L, -wd * .4, 18 * s + (cap - L), wd * .8); g.strokeRect(L, -wd * .4, 18 * s + (cap - L), wd * .8);
    g.fillStyle = C.forest; g.fillRect(L - 54 * s, -wd / 2 - 5 * s, 46 * s, 5 * s); g.strokeRect(L - 54 * s, -wd / 2 - 5 * s, 46 * s, 5 * s);   // the clip
    g.restore();
    const c = Math.cos(rot), sn = Math.sin(rot);
    return { cap: [x + c * (L + 18 * s), y + sn * (L + 18 * s)], grip: [x + c * 40 * s, y + sn * 40 * s] };
  }

  // ------------------------------------------------------------------ hand-drawn marks
  const circ = (cx, cy, r, a0, a1, n) => { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; };
  const GLYPH = {
    '1': { w: .5, s: [[[.08, .22], [.32, .02], [.30, 1.0]]] },
    '9': { w: .66, s: [circ(.30, .30, .26, -.2, TAU - .2, 18).concat([[.56, .32], [.52, .7], [.40, 1.0]])] },
    '-': { w: .62, s: [[[.06, .56], [.54, .54]]] },
    '=': { w: .62, s: [[[.06, .42], [.54, .40]], [[.06, .68], [.54, .66]]] },
    '?': { w: .55, s: [circ(.27, .28, .22, Math.PI * 1.1, Math.PI * 2.3, 10).concat([[.28, .66]]), [[.28, .9], [.29, .96]]] },
    // a scrawled two-digit number: loops and a slash nobody can read
    '~': { w: 1.25, s: [
      [[.06, .25], [.22, .04], [.30, .45], [.10, .96], [.34, .9]],                                   // a first digit, half formed
      circ(.68, .34, .22, -1.2, TAU - 1.6, 12).concat([[.58, .62], [.78, .98], [.96, .7]]),           // a second one
      [[.0, .55], [.16, .3], [.26, .7], [.42, .28], [.52, .74], [.68, .3], [.80, .72], [.94, .34], [1.06, .7], [1.16, .4]]] },   // scribbled over
    '2': { w: .62, s: [circ(.30, .30, .24, Math.PI * 1.08, Math.PI * 2.22, 12).concat([[.08, .98], [.60, .97]])] },
    '8': { w: .62, s: [circ(.31, .27, .2, Math.PI * .5, Math.PI * 2.5, 14), circ(.31, .72, .25, -Math.PI * .5, Math.PI * 1.5, 16)] },
    // the scratch-out: a hard zigzag over a two-digit number (drawn at the number's own origin)
    '%': { w: 1.4, s: [[[-.06, .5], [.12, .18], [.2, .86], [.38, .14], [.46, .88], [.66, .12], [.74, .86], [.94, .16], [1.02, .84], [1.22, .22], [1.34, .62]]] },
    ' ': { w: .3, s: [] },
  };
  function strokes(g, x, y, size, text, o) {
    o = o || {}; const u = o.u == null ? 1 : o.u, lw = o.lw || 5;
    const all = []; let cx = x;
    for (const ch of String(text)) { const G = GLYPH[ch] || GLYPH[' ']; for (const st of G.s) all.push(st.map(p => [cx + p[0] * size, y + p[1] * size])); cx += (G.w + .12) * size; }
    const lens = all.map(p => p.reduce((a, q, i) => i ? a + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0)), tot = lens.reduce((a, b) => a + b, 0) || 1;
    let left = u * tot, end = [x, y];
    g.save(); g.strokeStyle = o.colour || C.graphite; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    all.forEach((p, i) => {
      if (left <= 0) return;
      g.beginPath(); g.moveTo(p[0][0], p[0][1]); end = p[0];
      for (let j = 1; j < p.length && left > 0; j++) {
        const d = Math.hypot(p[j][0] - p[j - 1][0], p[j][1] - p[j - 1][1]);
        if (d <= left) { g.lineTo(p[j][0], p[j][1]); left -= d; end = p[j]; }
        else { const f = left / d; end = [p[j - 1][0] + (p[j][0] - p[j - 1][0]) * f, p[j - 1][1] + (p[j][1] - p[j - 1][1]) * f]; g.lineTo(end[0], end[1]); left = 0; }
      }
      g.stroke();
    });
    g.restore();
    return { end, w: cx - x };
  }

  // ------------------------------------------------------------------ stair
  function stair(g, x, y, steps, w, h, o) {
    o = o || {}; const u = o.u == null ? 1 : o.u;
    const p = [[x, y]]; for (let i = 0; i < steps; i++) { const a = p[p.length - 1]; p.push([a[0] + w, a[1]]); p.push([a[0] + w, a[1] - h]); }
    const segs = p.length - 1, n = u * segs;
    g.save(); g.strokeStyle = o.colour || C.graphite; g.lineWidth = o.lw || 5; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(p[0][0], p[0][1]);
    let end = p[0];
    for (let i = 1; i <= segs; i++) {
      if (i <= n) { g.lineTo(p[i][0], p[i][1]); end = p[i]; }
      else { const f = n - (i - 1); if (f > 0) { end = [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * f, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * f]; g.lineTo(end[0], end[1]); } break; }
    }
    g.stroke(); g.restore();
    return { end, points: p };
  }

  // ------------------------------------------------------------------ campus paper
  function campusPaper(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW, w = 300 * s, h = 420 * s;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
    g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round';
    g.fillStyle = C.paper; g.fillRect(-w / 2, -h / 2, w, h); g.strokeRect(-w / 2, -h / 2, w, h);
    const X = -w / 2 + 18 * s, IW = w - 36 * s;
    g.fillStyle = C.ink; g.fillRect(X, -h / 2 + 18 * s, IW, 30 * s);                 // the masthead (wordless)
    g.fillStyle = C.ochre; g.fillRect(X, -h / 2 + 54 * s, IW, 5 * s);
    g.fillStyle = C.graphite; g.fillRect(X, -h / 2 + 74 * s, IW * .9, 16 * s); g.fillRect(X, -h / 2 + 98 * s, IW * .62, 16 * s);   // the headline
    // the profile: a photo box with the award-winning student (a medal on a ribbon), a star
    const px = X, py = -h / 2 + 130 * s, pw = IW * .56, ph = 150 * s;
    g.fillStyle = C.cream; g.fillRect(px, py, pw, ph); g.strokeRect(px, py, pw, ph);
    g.fillStyle = C.forest; g.beginPath(); g.arc(px + pw / 2, py + 48 * s, 22 * s, 0, TAU); g.fill();
    g.beginPath(); g.moveTo(px + pw / 2 - 46 * s, py + ph); g.quadraticCurveTo(px + pw / 2, py + 62 * s, px + pw / 2 + 46 * s, py + ph); g.fill();
    g.strokeStyle = C.terracotta; g.lineWidth = 5 * s; g.beginPath(); g.moveTo(px + pw / 2 - 14 * s, py + 80 * s); g.lineTo(px + pw / 2, py + 108 * s); g.lineTo(px + pw / 2 + 14 * s, py + 80 * s); g.stroke();
    g.fillStyle = C.ochre; g.beginPath(); g.arc(px + pw / 2, py + 116 * s, 11 * s, 0, TAU); g.fill(); g.strokeStyle = C.ink; g.lineWidth = lw * .7; g.stroke();
    g.lineWidth = lw;
    // the columns
    g.fillStyle = C.rule;
    for (let i = 0; i < 7; i++) g.fillRect(px + pw + 14 * s, py + 6 * s + i * 21 * s, IW - pw - 14 * s, 8 * s);
    for (let i = 0; i < 6; i++) g.fillRect(X, py + ph + 18 * s + i * 21 * s, i === 5 ? IW * .6 : IW, 8 * s);
    // a soft page turn: the right half lifts over to the left
    if (o.turn && o.turn > 0 && o.turn < 1) {
      const u = o.turn, fw = (w / 2) * Math.cos(u * Math.PI);
      g.fillStyle = C.cream; g.strokeStyle = C.ink;
      g.beginPath(); g.rect(0, -h / 2, fw, h); g.fill(); g.stroke();
    }
    g.restore();
    return { w, h };
  }

  // ------------------------------------------------------------------ flip calendar
  // one month's face: a header band (optionally a word on it) and a 7 x 5 grid, days crossed off, the last ringed
  function monthFace(g, w, h, s, o) {
    const lw = o.lw || LW, bh = (o.label ? 64 : 40) * s;
    g.fillStyle = C.ochre; g.fillRect(-w / 2 + 3, 3, w - 6, bh);
    if (o.label) {
      g.save(); g.fillStyle = C.forest; g.font = '900 ' + (44 * s) + 'px Lato'; g.textAlign = 'center'; g.textBaseline = 'middle';
      if ('letterSpacing' in g) g.letterSpacing = (2 * s) + 'px';
      g.fillText(o.label, 0, 3 + bh / 2 + 1 * s); g.restore();
    }
    g.strokeStyle = C.rule; g.lineWidth = lw * .7;
    const gx = -w / 2 + 16 * s, gy = bh + 18 * s, gw = w - 32 * s, gh = h - bh - 34 * s;
    for (let c = 0; c <= 7; c++) { g.beginPath(); g.moveTo(gx + gw * c / 7, gy); g.lineTo(gx + gw * c / 7, gy + gh); g.stroke(); }
    for (let r = 0; r <= 5; r++) { g.beginPath(); g.moveTo(gx, gy + gh * r / 5); g.lineTo(gx + gw, gy + gh * r / 5); g.stroke(); }
    const cw = gw / 7, ch = gh / 5;
    if (o.cross) {
      g.save(); g.strokeStyle = C.terracotta; g.globalAlpha = .62; g.lineWidth = 4 * s; g.lineCap = 'round';
      for (let i = 0; i < Math.min(35, o.cross); i++) {
        const cx = gx + cw * (i % 7), cy = gy + ch * Math.floor(i / 7), m = 6 * s;
        g.beginPath(); g.moveTo(cx + m, cy + m); g.lineTo(cx + cw - m, cy + ch - m); g.moveTo(cx + cw - m, cy + m); g.lineTo(cx + m, cy + ch - m); g.stroke();
      }
      g.restore();
    }
    if (o.ring) {
      g.save(); g.strokeStyle = C.terracotta; g.lineWidth = 5 * s;
      g.beginPath(); g.ellipse(gx + cw * 6.5, gy + ch * 4.5, cw * .62, ch * .62, -.2, 0, TAU); g.stroke(); g.restore();
    }
  }
  function flipCalendar(g, x, y, s, o) {
    o = o || {}; s = s || 1; const lw = o.lw || LW, w = 360 * s, h = 280 * s;
    const unfold = o.unfold == null ? 1 : o.unfold, left = Math.max(1, o.left == null ? 1 : o.left), flipped = o.flipped || 0;
    const shade = 'rgba(26,51,36,.22)';
    g.save(); g.translate(x, y); g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round';
    // turned pages hang over the top, behind the binding
    if (flipped > 0) {
      const t = Math.min(34, 3 + flipped * .62) * s;
      g.fillStyle = C.rule; g.fillRect(-w / 2 + 6 * s, -t - 8 * s, w - 12 * s, t); g.strokeRect(-w / 2 + 6 * s, -t - 8 * s, w - 12 * s, t);
    }
    const ph = h * unfold;
    if (ph > 1) {
      // the stack below the top page: its depth is the pages still to come
      const depth = left > 1 ? Math.min(48, left) * (o.perPage || 1.15) * s * unfold : 0;
      g.fillStyle = shade; g.fillRect(-w / 2 + 12 * s, 12 * s, w, ph + depth);                  // a soft drop shadow
      if (left > 1) {
        g.fillStyle = C.cream; g.fillRect(-w / 2, 0, w, ph + depth); g.strokeRect(-w / 2, 0, w, ph + depth);
        const n = Math.min(24, left);
        g.strokeStyle = C.ochreDeep; g.lineWidth = lw * .5;
        for (let i = 1; i < n; i++) { const yy = ph + depth * i / n; g.beginPath(); g.moveTo(-w / 2 + 3, yy); g.lineTo(w / 2 - 3, yy); g.stroke(); }
        g.strokeStyle = C.ink; g.lineWidth = lw;
      }
      g.fillStyle = C.paper; g.fillRect(-w / 2, 0, w, ph); g.strokeRect(-w / 2, 0, w, ph);
      g.save(); g.beginPath(); g.rect(-w / 2, 0, w, ph); g.clip();
      monthFace(g, w, h, s, { lw, cross: o.cross, label: o.label, ring: o.ring });
      g.restore();
    }
    // one page mid-turn: it rises over the binding (foreshortened), outlined and shadowed so it reads on the cream
    if (o.flip && o.flip > 0 && o.flip < 1) {
      const u = o.flip, fh = h * Math.cos(u * Math.PI), y0 = Math.min(0, fh), hh = Math.abs(fh);
      g.fillStyle = shade; g.fillRect(-w / 2 + 10 * s, y0 + (u < .5 ? 10 : -10) * s, w, hh);
      g.fillStyle = u < .5 ? C.paper : C.cream; g.fillRect(-w / 2, y0, w, hh);
      if (u < .5) { g.save(); g.beginPath(); g.rect(-w / 2, y0, w, hh); g.clip(); g.translate(0, 0); g.scale(1, hh / h); monthFace(g, w, h, s, { lw, cross: o.flipCross }); g.restore(); }
      g.lineWidth = lw * 1.6; g.strokeStyle = C.ink; g.strokeRect(-w / 2, y0, w, hh); g.lineWidth = lw;
    }
    // the binding bar and rings
    g.fillStyle = C.forestDeep; rr(g, -w / 2 - 8 * s, -12 * s, w + 16 * s, 20 * s, 5 * s); g.fill(); g.stroke();
    g.strokeStyle = C.steel; g.lineWidth = Math.max(lw, 5 * s);
    for (const rx of [-w * .3, 0, w * .3]) { g.beginPath(); g.ellipse(rx, -4 * s, 6 * s, 14 * s, 0, 0, TAU); g.stroke(); }
    g.restore();
    return { w, h, bottom: y + ph };
  }

  POPW.short06 = { C, artFrame, studio, plaque, clock, sketchbook, pencil, strokes, stair, campusPaper, flipCalendar };
})(typeof window !== 'undefined' ? window : globalThis);
