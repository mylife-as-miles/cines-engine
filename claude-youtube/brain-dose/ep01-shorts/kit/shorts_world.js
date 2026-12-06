/*!
 * shorts_world.js — POPW.shorts: World's props for the Brain Dose Ep01 companion Shorts (9:16, 1080 x 1920).
 *
 * LOAD after pop_world.js (Ep01 v2.1):
 *   <script src="../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../kit/shorts_world.js"></script>
 *   POPW.setPalette('editorial'); await POPW.loadEp01Fonts();   // Lato for the card texts
 * ADDS ONE KEY to POPW, POPW.shorts. Nothing in POPW is replaced, wrapped or patched, so every Ep01 call draws exactly
 * as before (proof: world_sheet/proof: the Ep01 act frames with and without this file, 0 px).
 *
 * CONVENTIONS (as POPW props): POPW.shorts.<prop>(g, x, y, s = 1, opts) -> anchors in output px.
 *   opts: rot (rad), flip, lw (output px, default 2.5), t (s). s = 1 suits a cast member ~700 px tall (Sam at
 *   EP01.SAM_SCALE .93 ~ 650). Deterministic: no Math.random, no clock; motion steps on 2s (12 drawings a second).
 *   Colours: the editorial palette (POPW.C, read at draw time) + forest #23432F, ochre #D8A84E, paper #FAF6EC.
 *   Full-chroma shoe yellow is never used here; lavender only where Future Sam's world needs it; #86CFEA only on the
 *   phone notification. Everything is wordless except a card text the script names (passed in or built in below).
 *
 * SHORT 02 (Look B)
 *   stackItem(g, kind, x, y, s, {rot, view, ...})  POPW.stackItem plus three new kinds (old kinds are passed straight
 *            to POPW.stackItem, untouched). Origin = bottom centre, ~200 wide; -> {w, h, top} (top = where the next
 *            item's origin goes). view: 'stack' (default: lying on the pile, seen from ~37 deg above, like the Ep01
 *            kinds) | 'air' (the toss: face-on, for flying with rot).
 *     'gymbag'    a duffel, 240 x 100 body (+ handles), plum (colour), cream webbing, zip and pull; no logo.
 *                 stack: handles flopped on top; air: handles up (-> handle).
 *     'tickets'   two of POPW.mockTicket fanned (sky and terracotta bands; no words, numbers or codes).
 *     'paperwork' a loose sheaf of five sheets, ruled lines only.
 *   lapStack(g, x, y, s, {items, n, seed, rot})  POPW.lapStack's pile (same seeded scatter, call for call), able to take
 *            the new kinds. With only Ep01 kinds it draws exactly what POPW.lapStack draws. -> {top, items}
 *   book {open 0-1, view 'side' | 'threeQuarter', colour}  one plain hardback, no title. Origin = the spine's bottom.
 *            side: standing, front cover to camera, 124 x 170 at s 1 (s .725 = 90 wide in a calendar square); open
 *            swings the cover (with the first half of the pages) toward camera about the spine, to a flat spread
 *            248 wide at open 1, ruled pages. threeQuarter: the same book tipped back as if held to read (open 1 =
 *            the spread in his hands). Step open yourself (on 2s; .25 .5 .75 1 reads). -> {spine, centre, top,
 *            leftEdge, rightEdge (the hands), w, h}
 *   phoneFlat {face 'up' | 'down', turn 0-1, notif {u}, rings, buzz, shake, dir, t}  the phone lying down, seen side-on
 *            and a little (24 deg) from above: 96 long at s 1 (s 1.56 = 150 px). Origin = the middle of the face it
 *            lies on (the contact). dir 1 = its top end to the right (default), -1 left.
 *            face up: the screen #26323F; notif.u 0-.5 a white card (two grey bars, no app) slides in from the top
 *            end in 2 drawings, lands with a squash (.5-.6), holds; the #86CFEA flat glow: a crisp border round the
 *            card and rings round the phone (rings 0-3, default 3 once the card is in; they breathe on 2s); buzz = the
 *            café bell's ring lines, two arcs at each end (default while the card is in: out over 3 drawings on 2s,
 *            then 3 still; false = none; a number 0-1 = one burst in 6 drawings, step it). shake: true jitters it on
 *            the buzz drawings. face down: the dark back, no glow. turn 0-1 rolls it over about its long axis (to the
 *            other face): .33 tipped, .5 edge-on, .67, 1 (about 3 drawings). -> {centre, top, card, ends}
 *   cloud: move POPW.cloud's y yourself for the slow descent (its anchors follow the call); POPW.cloud {sink} for
 *            the merge, as act 4. No new state needed.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW) throw new Error('shorts_world.js: load pop_world.js first');
  if (POPW.shorts) return;
  const C = POPW.C, col = POPW.col, TAU = Math.PI * 2;
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);   // drawing index, on 2s at 24 fps
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const TOK = { forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', terracotta: '#C4553D', glow: '#86CFEA', screen: '#26323F',
    plum: '#7B5E8C', plumShade: '#5E4870', brass: '#B8873A', brassDeep: '#8A6530', page: '#FAF6EC', rule: '#8C8578' };
  const LAV = { lavender: '#B7A6E3', pale: '#E4DCF6', deep: '#8F7CC2' };

  // ------------------------------------------------------------------ helpers (local copies of POPW's own conventions)
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(o.flip ? -s : s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw || 2.5) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'black');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) * 180 / Math.PI).scale(o.flip ? -s : s, s);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); if (p.w != null) r.w = p.w * s; if (p.h != null) r.h = p.h * s; return r; });
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  function poly(g, pts, fill, stroke) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); }
  const faint = (g, a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };

  // ------------------------------------------------------------------ SHORT 02: new stack kinds
  // the duffel: lying along x, seen from a little above. stack: handles flopped onto the top; air: handles up.
  function gymBagDraw(g, o, lw) {
    const body = col(o.colour, TOK.plum), shade = o.shade ? col(o.shade) : TOK.plumShade, strap = col(o.strap, 'cream'), up = o.view === 'air';
    const top = -100, hy = up ? -150 : -112;
    const handle = (dx, a) => faint(g, a, () => { g.save(); g.lineWidth = lw * 1; g.strokeStyle = C.black; g.fillStyle = strap;
      g.beginPath(); g.moveTo(-46 + dx, top + 6); g.bezierCurveTo(-44 + dx, hy, 44 + dx, hy, 46 + dx, top + 6); g.lineTo(36 + dx, top + 6); g.bezierCurveTo(34 + dx, hy + 12, -34 + dx, hy + 12, -36 + dx, top + 6); g.closePath(); g.fill(); g.stroke(); g.restore(); });
    handle(8, 1);   // the far handle, behind the body
    rr(g, -116, top, 232, -top, 44); g.fillStyle = body; g.fill(); g.stroke();
    faint(g, 0.55, () => { g.save(); rr(g, -116, top, 232, -top, 44); g.clip(); g.fillStyle = shade; g.fillRect(-120, -30, 240, 34); g.restore(); });   // the underside in shade
    for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(sx * 100, top / 2, 16, -top / 2 - 4, 0, 0, TAU); g.fillStyle = shade; g.fill(); g.stroke(); }   // the round ends
    for (const sx of [-1, 1]) { g.save(); g.fillStyle = strap; g.beginPath(); g.rect(sx * 46 - 6, top + 2, 12, -top - 4); g.fill(); g.stroke(); g.restore(); }   // webbing round the body
    g.save(); g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(-82, top + 14); g.quadraticCurveTo(0, top + 4, 82, top + 14); g.stroke();
    g.setLineDash([3, 4]); g.globalAlpha *= 0.6; g.beginPath(); g.moveTo(-80, top + 19); g.quadraticCurveTo(0, top + 9, 80, top + 19); g.stroke(); g.restore();   // the zip
    g.save(); g.translate(62, top + 13); g.rotate(0.25); rr(g, -4, 0, 8, 18, 3); g.fillStyle = strap; g.fill(); g.stroke(); g.restore();   // the pull
    handle(0, 1);   // the near handle
    return { w: 240, h: -top, top: { x: 0, y: top + 2 }, handle: { x: 0, y: hy + 8 } };
  }
  // two mock tickets fanned; stack = lying (squashed .6 like the Ep01 cards), air = face-on
  function ticketsDraw(g, o, lw) {
    const k = o.view === 'air' ? 1 : 0.6, hh = 92 * k;
    g.save(); g.translate(0, -3 - hh / 2); g.scale(1.08, k); const l = lw / 1.08;
    POPW.mockTicket(g, -8, -6, 1, { rot: -0.1, lw: l, colour: o.colour || 'sky' });
    POPW.mockTicket(g, 10, 6, 1, { rot: 0.07, lw: l, colour: o.colour2 || 'tomato' });
    g.restore();
    if (k < 1) faint(g, 0.25, () => { g.fillStyle = C.black; g.fillRect(-96, -3, 192, 3); });
    return { w: 200, h: hh + 3, top: { x: 0, y: -3 - hh * 0.55 } };
  }
  // a loose sheaf: five sheets, each a little off, ruled lines only on the top one
  const SHEAF = [[-6, 4, -0.05], [7, 1, 0.04], [-3, -2, 0.02], [5, -4, -0.03], [0, -6, 0.01]];
  function paperworkDraw(g, o, lw) {
    const air = o.view === 'air', W = air ? 150 : 196, H = air ? 200 : 132, k = air ? 1 : 0.6, paper = col(o.paper, TOK.page);
    const n = Math.max(1, Math.min(5, o.n == null ? 5 : o.n)), lift = air ? 0 : 2.2;
    g.save(); g.translate(0, -4 - H * k / 2);
    for (let i = 0; i < n; i++) {
      const [dx, dy, r] = SHEAF[i]; g.save(); g.translate(dx, dy * k - i * lift); g.scale(1, k); g.rotate(r);
      g.lineWidth = lw * (air ? 1 : 0.9); rr(g, -W / 2, -H / 2, W, H, 3); g.fillStyle = paper; g.fill(); g.stroke();
      if (i === n - 1) faint(g, 0.42, () => { g.strokeStyle = TOK.rule; g.lineWidth = lw * 0.75; for (let yy = -H / 2 + 22; yy < H / 2 - 12; yy += air ? 15 : 13) seg(g, -W / 2 + 16, yy, W / 2 - 16, yy); seg(g, -W / 2 + 28, -H / 2 + 8, -W / 2 + 28, H / 2 - 8); });
      g.restore();
    }
    g.restore();
    const hTot = H * k + 4 + n * lift;
    return { w: W, h: hTot, top: { x: 0, y: -hTot + (air ? 0 : H * k * 0.45) } };
  }
  const NEW_KINDS = { gymbag: gymBagDraw, tickets: ticketsDraw, paperwork: paperworkDraw };
  function stackItem(g, kind, x, y, s, o) {
    o = o || {};
    if (!NEW_KINDS[kind]) return POPW.stackItem(g, kind, x, y, s, o);
    return prop(g, x, y, s, o, (g, o2, lw) => { g.strokeStyle = C.black; return NEW_KINDS[kind](g, o2, lw); });
  }
  // POPW.lapStack's pile, call for call (the same seeded scatter), with the new kinds allowed
  const LAP_DEFAULT = ['moving', 'invite_birthday', 'favour', 'books', 'invite_dinner', 'project', 'voucher', 'invite_wedding', 'shoebox'];
  function lapStack(g, x, y, s, o) {
    o = o || {}; s = s || 1; const items = o.items || LAP_DEFAULT;
    const n = Math.min(items.length, o.n == null ? items.length : Math.max(0, Math.floor(o.n))), r = POPW.rng(919 + (o.seed || 0)), out = [];
    let cx = x, cy = y;
    for (let i = 0; i < n; i++) { const rot = (r() - 0.5) * 0.12 + (o.rot || 0), dx = (r() - 0.5) * 22 * s, it = stackItem(g, items[i], cx + dx, cy, s, { rot }); out.push({ kind: items[i], x: cx + dx, y: cy, rot }); cx = it.top.x; cy = it.top.y; }
    return { top: { x: cx, y: cy }, items: out };
  }

  // ------------------------------------------------------------------ SHORT 02: the book
  function pageRules(g, x0, x1, y0, y1, lw) { faint(g, 0.38, () => { g.strokeStyle = TOK.rule; g.lineWidth = lw * 0.7; for (let y = y0; y < y1; y += 13) seg(g, x0, y, x1, y); }); }
  function bookDraw(g, o, lw) {
    const W = 124, H = 170, cover = col(o.colour, 'bottle'), inside = col(o.inside, 'cream'), paper = col(o.paper, TOK.page), u = cl01(o.open), phi = u * Math.PI;
    if (o.view === 'threeQuarter') g.transform(0.94, 0, -0.32, 0.7, 0, 0);   // tipped back, as held to read
    g.strokeStyle = C.black; g.lineWidth = lw;
    // the right half: the back board's edge, then its pages (seen once the cover lifts)
    rr(g, 0, -H, W, H, 4); g.fillStyle = cover; g.fill(); g.stroke();
    if (u > 0) { rr(g, 2, -H + 5, W - 7, H - 10, 2); g.fillStyle = paper; g.fill(); g.stroke(); pageRules(g, 16, W - 18, -H + 26, -18, lw); }
    else { faint(g, 0.9, () => { g.fillStyle = paper; g.beginPath(); g.rect(W - 1, -H + 6, 5, H - 12); g.fill(); g.stroke(); }); }   // a sliver of page edge
    // the moving half: the cover (and the first half of the pages) about the spine. Free edge at W cos(phi); the near
    // edge grows a little as it swings toward camera.
    const xe = W * Math.cos(phi), p = Math.sin(phi) * 12, out = Math.cos(phi) >= 0;
    if (u < 1 || true) {
      const pts = [[0, -H], [xe, -H - p], [xe, p], [0, 0]];
      if (out) { poly(g, pts, cover); faint(g, 0.5, () => { g.fillStyle = C.black; g.globalAlpha *= 0.35; poly(g, [[0, -H], [Math.min(xe, 14), -H - p * 14 / W], [Math.min(xe, 14), p * 14 / W], [0, 0]], C.black, false); }); }   // the spine's hinge band
      else {
        poly(g, pts, cover);   // the board's rim round the page
        const ins = 0.94, pq = [[-2, -H + 5], [xe * ins, -H - p + 5], [xe * ins, p - 5], [-2, -5]];
        poly(g, pq, u >= 0.99 ? paper : inside);
        if (u >= 0.75) pageRules(g, xe * ins + 16, -16, -H - p + 26, p - 18, lw);
      }
    }
    faint(g, 0.3, () => { g.lineWidth = lw * 1.4; seg(g, 0, -H + 4, 0, -4); });   // the gutter
    const left = Math.min(0, xe);
    return { spine: { x: 0, y: 0 }, centre: { x: (left + W) / 2, y: -H / 2 }, top: { x: (left + W) / 2, y: -H }, leftEdge: { x: left, y: -H / 2 }, rightEdge: { x: W, y: -H / 2 }, w: W - left, h: H };
  }

  // ------------------------------------------------------------------ SHORT 02: the phone lying down
  const PH = { L: 96, W: 48, D: 7, e: 24 * Math.PI / 180, r: 10 };
  const NOTIF_RING = [[3.5, 0], [9, 2.2], [15, 1.5]];
  function phoneFlatDraw(g, o, lw) {
    const { L, W, D, e } = PH, dir = o.dir === -1 ? -1 : 1, t = o.t || 0, d = D2(t);
    const total = (o.face === 'down' ? 1 : 0) + cl01(o.turn), a = Math.PI * total;
    const ce = Math.cos(e), se = Math.sin(e), cy = -(D / 2) * ce;   // the cross-section's centre above the contact
    const P = (yw, zd) => { const Y = yw * Math.cos(a) - zd * Math.sin(a), Z = yw * Math.sin(a) + zd * Math.cos(a); return cy - Z * ce - Y * se; };
    const cam = [-ce, se], vis = n => n[0] * cam[0] + n[1] * cam[1] > 1e-6;
    const rotN = (ny, nz) => [ny * Math.cos(a) - nz * Math.sin(a), ny * Math.sin(a) + nz * Math.cos(a)];
    // the four long faces: screen (z+), back (z-), near edge (y-), far edge (y+)
    const faces = [
      { k: 'screen', n: rotN(0, 1), y: [P(-W / 2, D / 2), P(W / 2, D / 2)] }, { k: 'back', n: rotN(0, -1), y: [P(-W / 2, -D / 2), P(W / 2, -D / 2)] },
      { k: 'edge', n: rotN(-1, 0), y: [P(-W / 2, -D / 2), P(-W / 2, D / 2)] }, { k: 'edge', n: rotN(1, 0), y: [P(W / 2, -D / 2), P(W / 2, D / 2)] }];
    const shake = o.shake && buzzOn(o, d) >= 0 ? [1.2, -1.2, 0.8][buzzOn(o, d)] || 0 : 0;
    g.save(); g.translate(shake, 0);
    let screenBand = null;
    // the glow rings first (behind), round the face-up silhouette
    const cardU = o.notif ? cl01(o.notif.u) : 0, cardIn = cardU > 0;
    const sv = faces[0], showScreen = vis(sv.n);
    if (showScreen) { const y0 = Math.min(...sv.y), y1 = Math.max(...sv.y); screenBand = [y0, y1]; }
    const nR = o.rings != null ? Math.max(0, Math.min(3, Math.round(o.rings))) : (cardIn && cardU >= 0.5 ? 3 : cardIn ? 1 : 0);
    if (showScreen && nR > 0 && o.halo !== false) {
      const pulse = [0, 1, 2, 1][Math.floor(d / 2) % 4], [y0, y1] = screenBand, k = (y1 - y0) / W;
      g.save(); g.strokeStyle = TOK.glow;
      for (let i = 0; i < nR; i++) { const [pad, w2] = NOTIF_RING[i], pp = pad + pulse * (i ? 1 : 0.4); g.lineWidth = i ? Math.max(w2 * lw / 2.5, 0.8) : 2 * pad * k + 1; rr(g, -L / 2 - pp, y0 - pp * Math.max(k, 0.35), L + 2 * pp, y1 - y0 + 2 * pp * Math.max(k, 0.35), [{ x: PH.r + pp, y: Math.max(2, (PH.r + pp) * k) }]); g.stroke(); }
      g.restore();
    }
    for (const f of faces) {
      if (!vis(f.n)) continue;
      const y0 = Math.min(...f.y), y1 = Math.max(...f.y), h = y1 - y0; if (h < 0.3) continue;
      const k = h / (f.k === 'edge' ? D : W), ry = Math.max(0.5, Math.min(h / 2, PH.r * k));
      rr(g, -L / 2, y0, L, h, [{ x: Math.min(PH.r, L / 2), y: ry }]);
      g.fillStyle = f.k === 'edge' ? '#3A3540' : C.black; g.fill(); g.lineWidth = lw * 0.8; g.strokeStyle = C.black; g.stroke();
      if (f.k === 'screen') {
        const ix = 4, iy = 3 * k; rr(g, -L / 2 + ix, y0 + iy, L - 2 * ix, h - 2 * iy, [{ x: 6, y: Math.max(0.5, Math.min((h - 2 * iy) / 2, 6 * k)) }]); g.fillStyle = TOK.screen; g.fill();
        const nx = dir * (L / 2 - 6); g.fillStyle = C.black; rr(g, nx - 2.5, y0 + h / 2 - 7 * k, 5, 14 * k, 2.5 * Math.min(1, k)); g.fill();   // the notch at the top end
        if (cardIn && h > 3) {
          const stage = cardU < 0.25 ? 0 : cardU < 0.5 ? 1 : cardU < 0.6 ? 2 : 3, cl = 18, cw = W - 12, sq = stage === 2 ? [0.9, 1.06] : [1, 1];
          const off = [0.62, 0.28, 0, 0][stage] * (cl + 6), cxm = dir * (L / 2 - 10 - cl / 2) + dir * off;
          g.save(); rr(g, -L / 2 + ix, y0 + iy, L - 2 * ix, h - 2 * iy, 4); g.clip();
          const cwP = cw * k * sq[1], clP = cl * sq[0], yc = y0 + h / 2;
          rr(g, cxm - clP / 2, yc - cwP / 2, clP, cwP, [{ x: 3, y: Math.max(0.5, 3 * k) }]); g.fillStyle = C.white; g.fill();
          g.strokeStyle = TOK.glow; g.lineWidth = Math.max(1.1, 2.4 * lw / 2.5); g.stroke();
          g.fillStyle = '#9A958C'; for (const [fx, fw] of [[-4, 0.7], [3, 0.45]]) { const bx = cxm + dir * fx; rr(g, bx - 1.6, yc - cwP * fw / 2, 3.2, cwP * fw, 1.4); g.fill(); }   // two grey bars, no app
          g.restore();
          screenBand.card = { x: cxm, y: yc, w: clP, h: cwP };
        }
      }
      if (f.k === 'back' && h > 4) { const bx = dir * (L / 2 - 16); g.fillStyle = '#34303A'; rr(g, bx - 9, y0 + h / 2 - 10 * k, 18, 20 * k, [{ x: 4, y: Math.max(0.5, 4 * k) }]); g.fill(); }   // the camera bump, plain
    }
    // the buzz: the café bell's ring lines, two arcs at each end
    const bd = buzzOn(o, d);
    if (showScreen && bd >= 0 && bd < 3) {
      const cyF = screenBand ? (screenBand[0] + screenBand[1]) / 2 : cy;
      g.save(); g.strokeStyle = o.lines ? col(o.lines) : TOK.glow; g.lineWidth = Math.max(lw * 1.2, 1.1); g.globalAlpha *= 1 - bd / 5;
      for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) { const R = L / 2 + 8 + bd * 5 + i * 9; g.beginPath(); g.ellipse(0, cyF, R, R * 0.55, 0, sd > 0 ? -0.42 : Math.PI - 0.42, sd > 0 ? 0.42 : Math.PI + 0.42); g.stroke(); }
      g.restore();
    }
    g.restore();
    const out = { centre: { x: 0, y: cy }, top: { x: 0, y: Math.min(...faces.map(f => Math.min(...f.y))) }, ends: [{ x: -L / 2, y: cy }, { x: L / 2, y: cy }] };
    if (screenBand && screenBand.card) out.card = screenBand.card;
    return out;
  }
  // which buzz drawing this is (0-5), or -1 for none: default = while the card is in, out over 3 drawings then 3 still
  function buzzOn(o, d) {
    if (o.buzz === false) return -1;
    if (typeof o.buzz === 'number') { const k = Math.floor(cl01(o.buzz) * 6 - 1e-6); return o.buzz > 0 && k < 6 ? Math.max(0, k) : -1; }
    if (!(o.notif && cl01(o.notif.u) >= 0.25) && o.buzz !== true) return -1;
    return Math.floor(d / 2) % 6;
  }

  POPW.shorts = {
    TOK, LAV,
    stackItem, lapStack, KINDS: Object.keys(NEW_KINDS),
    book: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => bookDraw(g, o2, lw)),
    phoneFlat: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => phoneFlatDraw(g, o2, lw)),
  };
})(typeof window !== 'undefined' ? window : globalThis);
