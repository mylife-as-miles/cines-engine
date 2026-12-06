/*!
 * short02/kit/world.js — POPW.short02: the props for Brain Dose Ep01 companion Short 02, "The Illusion of Future You"
 * (9:16, 1080 x 1920, 24 fps, drawings on 2s). Owner: Short 02 props. Director: Look B. Started from World's draft.
 *
 * LOAD after pop_world.js (Ep01 v2.1), from short02/src/:
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../kit/world.js"></script>
 *   POPW.setPalette('editorial');
 * ADDS ONE KEY to POPW, POPW.short02. Nothing in POPW is replaced, wrapped or patched, so every Ep01 call draws exactly as
 * before (proof: props_sheet/proof_acts.js hashes the five Ep01 acts with and without this file: 0 px).
 *
 * CONVENTIONS (as POPW props): POPW.short02.<prop>(g, x, y, s = 1, opts) -> anchors in output px.
 *   opts: rot (rad), flip, lw (output px, default 2.5: the line stays 2.5 px whatever s), ink, t (s).
 *   s = 1 suits a cast member ~700 px tall; Look B's set has both Sams at POPP scale .76.
 *   Deterministic: no Math.random, no clock; motion steps on 2s (12 drawings a second).
 *   Colours: the editorial palette (POPW.C, read at draw time) and Ep01's forest #23432F, ochre #D8A84E, paper #FAF6EC.
 *   No shoe yellow, no salmon, no plum; lavender only on Future Sam's note card; #86CFEA only on the phone's notification.
 *   Wordless: no brands, logos, apps, words or numbers anywhere, except the note card's script text.
 *
 * STACK ITEMS
 *   stackItem(g, kind, x, y, s, {rot, flip, lay, sx, sy, colour})  -> {w, h, top}   origin = bottom centre, ~200-240 wide
 *            at s 1; top = where the next item's origin goes; sx, sy squash about the origin (the landing). Four new kinds; every other kind (moving, favour, project, books,
 *            voucher, shoebox, invite_*) goes straight to POPW.stackItem, untouched.
 *            lay: 1 = lying on the pile (default; seen from ~37 deg above, like Ep01's lap stack), 0 = in the air (the toss:
 *            face-on, for flying with rot). Anything between eases one into the other (the toss's landing drawing).
 *            view: 'stack' = lay 1, 'air' = lay 0 (World's draft names; still accepted).
 *     'gymbag'     a duffel, 240 x 104 body, handles up to 130 (stack: flopped over the top) or 150 (air: standing).
 *                  colour 'terracotta' (default, #C4553D) | 'forest' | 'slate' (a second bag); cream webbing, a zip; no
 *                  logo. Never plum: in Ep01 and its Shorts plum is the wine scenario's only.
 *                  -> + handle (the handles' top)
 *     'tickets'    two of POPW.mockTicket fanned (slate and terracotta bands; no words, numbers or codes). colour, colour2.
 *     'paperwork'  a loose sheaf, 196 x 140 sheets, ruled lines on the top one only. n (1-8 sheets, default 5).
 *     'hardbacks'  Short 02's books: three plain hardbacks lying flat, blank spines toward us, Ep01's 'books' shape (200 x 84)
 *                  in forest, ochre and terracotta (Ep01's own 'books' has a plum middle book: don't use it in Short 02).
 *                  n 1-3 (from the bottom), colours [3] to override.
 *   Short 02's pile is the script's items only: paperwork, gymbag, hardbacks, tickets. Ep01's other kinds still pass
 *   through, but 'shoebox' shows a sliver of the shoe yellow and 'books' a plum book: keep them out of Short 02.
 *   lapStack(g, x, y, s, {items, n, seed, rot})  POPW.lapStack's pile (the same seeded scatter, call for call), able to
 *            take the new kinds. With only Ep01 kinds it draws exactly what POPW.lapStack draws. -> {top, items [{kind, x, y,
 *            rot}]} (each item's origin: draw the newest yourself with stackItem to drop it in).
 *   toss(t, {from, to, n, apex, spin, rot0, rot, lay}) -> {x, y, rot, lay, sx, sy, d, flying, landed}  where a tossed item
 *            is t s after it leaves the hands, on 2s: from {x, y} (the hands) to {x, y} (its place on the pile, e.g. a
 *            lapStack item's origin) in n drawings (default 10) along a parabola whose top is apex px (default 300) above
 *            the higher end (apex 0 = a plain drop from the higher end, e.g. the paperwork from the top of frame). It turns
 *            spin whole turns (default 1; clockwise when it travels right) from rot0 (in the hands, default 0) to rot (the
 *            pile's). lay is 0 in the air and 1 from the landing drawing (n); the landing squashes (sx 1.08, sy .9), then
 *            1.02/.98, then settles. Pass the pose on:
 *            stackItem(g, kind, p.x, p.y, s, {rot: p.rot, lay: p.lay, sx: p.sx, sy: p.sy}) (sx, sy about the origin).
 *            Before t 0 it returns null.
 *
 * THE BOOK
 *   book(g, x, y, s, {open 0-1, view 'side' | 'threeQuarter', colour, inside, paper, bands})  one plain hardback, no
 *            title. Origin = the spine's bottom. Closed: the front cover to camera, 124 x 170 at s 1, spine on the left, the
 *            fore-edge (pages) a 9 px strip on the right. open swings the cover about the spine toward camera and over to
 *            the left: .25 (the cover foreshortened, lifting), .5 (edge-on), .75 (its inside, landing), 1 = the spread,
 *            248 + 9 wide, ruled pages. Step open on 2s. threeQuarter = the same book tipped back as held to read
 *            (heights x .72). colour 'bottle' (forest, default) | any name or hex.
 *            -> {spine, centre, top, leftEdge, rightEdge, gripL, gripR (the outer bottom corners: the hands), w, h}
 *
 * THE NOTE CARD (0:27-0:29.6)
 *   noteCard(g, x, y, s, {pose {rot, sx, sy, skew}, text: false, lines})  Future Sam's card: 260 x 180 at s 1, lavender
 *            pale #E4DCF6 edged in his line #5E4F8F, corners 9; WHAT WILL BE / DIFFERENT / THEN? in Lato Black, forest,
 *            three lines auto-fit (28 px at s 1 when Lato is loaded: await POPW.loadEp01Fonts()). No other marks.
 *            Origin = the centre. pose: a noteDrop result (or rot / sx / sy / skew of your own), applied about the centre.
 *            -> {centre, w, h, corners [4], top, bottom}
 *   noteDrop(t, {from {x, y}, to {x, y}, dur 1.6, swing 64, period 9, tip .32, phase}) -> {x, y, rot, sx, sy, skew, d,
 *            n, u, landed}  the card t s after it leaves his fingers, on 2s: a calm falling-leaf drift (two slow sways,
 *            tipping toward each turn, a little foreshortening) that dies away, so it arrives face-on at `to` on drawing
 *            n = dur x 12 and holds there. Null before t 0. noteCard(g, p.x, p.y, s, {pose: p}).
 *
 * THE PHONE LYING DOWN
 *   phoneFlat(g, x, y, s, {face 'up' | 'down', turn 0-1, away, notif {u}, rings, buzz, shake, dir, t, colour})  seen
 *            side-on and 24 deg from above. 96 long at s 1 (Look B: s 1.2). Origin = where it touches the surface (the
 *            middle of its lower face). dir 1 = its top end to the right (default), -1 left.
 *            face up: the screen #26323F; notif.u 0-.5 a white card (two grey bars, no app) slides in from the top end in
 *            2 drawings, lands with a squash (.5-.6), holds. The #86CFEA glow, flat as in Ep01: a crisp border round the
 *            card and, lying still, rings round the phone (rings 0-3, default 3 once the card has landed; they breathe on
 *            2s). buzz = the café bell's ring lines, two arcs at each end (default while the card is in: out over 3
 *            drawings on 2s, then 3 still; false = none; 0-1 = one burst in 6 drawings, step it yourself). shake: true
 *            jitters it on the buzz drawings.
 *            face down: the dark back, a plain camera bump, no glow.
 *            turn 0-1 rolls it over about its long axis to the other face: about 3 drawings, .33 .5 (on its edge) .67 1.
 *            away (default true): the near edge lifts and it goes over away from camera; away: false = toward camera.
 *            -> {centre, top, ends [2], card (while the card shows), grip (the lifting edge's middle: aim the hand there;
 *               at rest the near edge), contact}
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW) throw new Error('short02/kit/world.js: load pop_world.js first');
  if (POPW.short02) return;
  const C = POPW.C, col = POPW.col, TAU = Math.PI * 2;
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);   // drawing index, on 2s at 24 fps
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const lerp = (a, b, u) => a + (b - a) * u;
  const TOK = { forest: '#23432F', forestShade: '#162B1E', ochre: '#D8A84E', paper: '#FAF6EC', terracotta: '#C4553D', terracottaShade: '#9C4231',
    slate: '#5F7FA0', slateShade: '#486480', glow: '#86CFEA', screen: '#26323F', rule: '#8C8578', cream: '#F3E6C8',
    edge: '#3A3540', bump: '#34303A', bar: '#9A958C' };
  // no plum anywhere: in Ep01 and its Shorts plum belongs to the wine scenario only
  const BAG = { terracotta: [TOK.terracotta, TOK.terracottaShade], forest: [TOK.forest, TOK.forestShade], slate: [TOK.slate, TOK.slateShade] };

  // ------------------------------------------------------------------ helpers (POPW's own conventions)
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  // as POPW's prop(): translate, rotate, scale (flip), line in output px; plus sx / sy (a squash about the origin)
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1; const sx = o.sx || 1, sy = o.sy || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -s : s) * sx, s * sy);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw || 2.5) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'black');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) * 180 / Math.PI).scale((o.flip ? -s : s) * sx, s * sy);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); if (p.w != null) r.w = p.w * s; if (p.h != null) r.h = p.h * s; return r; });
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  function poly(g, pts, fill, stroke) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); }
  // a polygon with rounded corners (r clamped to each corner's room), so mapped quads keep soft corners
  function rpoly(g, pts, r) {
    const n = pts.length; g.beginPath();
    for (let i = 0; i < n; i++) {
      const a = pts[(i + n - 1) % n], b = pts[i], c = pts[(i + 1) % n];
      const rr2 = Math.max(0, Math.min(r, Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 - 0.01, Math.hypot(c[0] - b[0], c[1] - b[1]) / 2 - 0.01));
      if (i === 0) g.moveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      g.arcTo(b[0], b[1], c[0], c[1], rr2);
    }
    g.closePath();
  }
  const faint = (g, a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };
  const bagCols = o => { const c = o.colour == null ? 'terracotta' : o.colour; if (BAG[c]) return BAG[c]; return [col(c), o.shade ? col(o.shade) : 'rgba(27,24,32,.28)']; };
  const layOf = o => o.lay != null ? cl01(o.lay) : o.view === 'air' ? 0 : 1;

  // ------------------------------------------------------------------ new stack kinds
  // the duffel, lying along x, seen from a little above: barrel body, round end panels, webbing, a zip; handles standing
  // (lay 0) or flopped over the top (lay 1)
  function gymBagDraw(g, o, lw) {
    const [body, shade] = bagCols(o), strap = col(o.strap, 'cream'), lay = layOf(o);
    const top = -104, hy = lerp(-150, -130, lay), lean = lerp(0, 16, lay);   // flopped: lower, leaning to the right
    const handle = (dx, front) => { g.save(); g.lineWidth = lw; g.strokeStyle = C.black; g.fillStyle = front ? strap : col(o.strap2 || o.strap, 'cream');
      const L = -44 + dx, R = 44 + dx;
      g.beginPath(); g.moveTo(L, top + 8); g.bezierCurveTo(L - 2 + lean * 0.3, hy, R + 2 + lean, hy + lean * 0.4, R, top + 8);
      g.lineTo(R - 11, top + 8); g.bezierCurveTo(R - 9 + lean * 0.8, hy + 13 + lean * 0.3, L + 9 + lean * 0.2, hy + 13, L + 11, top + 8); g.closePath(); g.fill(); g.stroke(); g.restore(); };
    handle(10, false);   // the far handle, behind the body
    rr(g, -120, top, 240, -top, 46); g.fillStyle = body; g.fill(); g.stroke();
    g.save(); rr(g, -120, top, 240, -top, 46); g.clip(); g.fillStyle = shade; g.globalAlpha *= 0.5; g.fillRect(-124, -32, 248, 34); g.restore();   // the underside in shade
    for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(sx * 103, top / 2, 15, -top / 2 - 6, 0, 0, TAU); g.fillStyle = shade; g.fill(); g.stroke(); }   // the round ends
    for (const sx of [-1, 1]) { g.fillStyle = strap; g.beginPath(); g.rect(sx * 50 - 6, top + 1, 12, -top - 2); g.fill(); g.stroke(); }   // webbing round the body
    g.save(); g.lineWidth = lw * 0.85; g.beginPath(); g.moveTo(-84, top + 15); g.quadraticCurveTo(0, top + 4, 84, top + 15); g.stroke();
    g.setLineDash([3, 4]); g.globalAlpha *= 0.55; g.beginPath(); g.moveTo(-82, top + 21); g.quadraticCurveTo(0, top + 10, 82, top + 21); g.stroke(); g.restore();   // the zip
    g.save(); g.translate(66, top + 14); g.rotate(0.25); rr(g, -4.5, 0, 9, 19, 3); g.fillStyle = strap; g.fill(); g.stroke(); g.restore();   // the pull
    handle(0, true);   // the near handle
    return { w: 240, h: -top, top: { x: 0, y: top + 4 }, handle: { x: lean * 0.5, y: hy + 6 } };
  }
  // two mock tickets fanned; lying (squashed .6 like Ep01's cards) or face-on in the air
  function ticketsDraw(g, o, lw) {
    const lay = layOf(o), k = lerp(1, 0.6, lay), hh = 92 * k;
    g.save(); g.translate(0, -3 - hh / 2); g.scale(1.08, k); const l = lw / 1.08;
    POPW.mockTicket(g, -8, -6, 1, { rot: -0.1, lw: l, colour: o.colour || 'sky' });
    POPW.mockTicket(g, 10, 6, 1, { rot: 0.07, lw: l, colour: o.colour2 || 'tomato' });
    g.restore();
    if (lay > 0) faint(g, 0.25 * lay, () => { g.fillStyle = C.black; g.fillRect(-96, -3, 192, 3); });   // its edge on the pile
    return { w: 200, h: hh + 3, top: { x: 0, y: -3 - hh * 0.55 } };
  }
  // a loose sheaf: up to eight sheets, each a little off, ruled lines on the top one only
  const SHEAF = [[-6, 4, -0.05], [7, 1, 0.04], [-3, -2, 0.02], [5, -4, -0.03], [0, -6, 0.01], [-7, -1, 0.035], [4, 3, -0.02], [-2, -5, 0.015]];
  function paperworkDraw(g, o, lw) {
    const lay = layOf(o), W = 196, H = 140, k = lerp(1, 0.6, lay), paper = col(o.paper, TOK.paper);
    const n = Math.max(1, Math.min(8, Math.round(o.n == null ? 5 : o.n))), lift = 2.2 * lay;
    g.save(); g.translate(0, -4 - H * k / 2);
    for (let i = 0; i < n; i++) {
      const [dx, dy, r] = SHEAF[i]; g.save(); g.translate(dx, dy * k - i * lift); g.scale(1, k); g.rotate(r);
      g.lineWidth = lw * lerp(1, 0.9, lay); rr(g, -W / 2, -H / 2, W, H, 3); g.fillStyle = paper; g.fill(); g.stroke();
      if (i === n - 1) faint(g, 0.45, () => { g.strokeStyle = TOK.rule; g.lineWidth = lw * 0.75; for (let yy = -H / 2 + 24; yy < H / 2 - 12; yy += 14) seg(g, -W / 2 + 18, yy, W / 2 - 18, yy); seg(g, -W / 2 + 30, -H / 2 + 9, -W / 2 + 30, H / 2 - 9); });
      g.restore();
    }
    g.restore();
    const hTot = H * k + 4 + n * lift;
    return { w: W, h: hTot, top: { x: 0, y: -hTot + H * k * 0.45 * lay } };
  }
  // three plain hardbacks lying flat, blank spines toward us: Ep01's 'books' geometry (196 / 184 / 200 x 28, the same
  // offsets) in Short 02's colours (Ep01's middle book is editorial violet = plum, the wine scenario's colour). n 1-3.
  const HARDBACKS = [[196, TOK.forest], [184, TOK.ochre], [200, TOK.terracotta]];
  function hardbacksDraw(g, o, lw) {
    const n = Math.max(1, Math.min(3, Math.round(o.n == null ? 3 : o.n))), cs = o.colours || [];
    let y = 0;
    for (let i = 0; i < n; i++) {
      const [bw, c0] = HARDBACKS[i], dx = [0, 6, -4][i];
      rr(g, dx - bw / 2, y - 28, bw, 28, 4); g.fillStyle = cs[i] ? col(cs[i]) : c0; g.fill(); g.stroke();
      g.save(); g.strokeStyle = TOK.cream; g.lineWidth = lw * 1.2; g.globalAlpha *= 0.7; seg(g, dx - bw / 2 + 18, y - 22, dx - bw / 2 + 18, y - 6); seg(g, dx + bw / 2 - 18, y - 22, dx + bw / 2 - 18, y - 6); g.restore();
      y -= 28;
    }
    return { w: 200, h: -y, top: { x: 0, y } };
  }
  const NEW_KINDS = { gymbag: gymBagDraw, tickets: ticketsDraw, paperwork: paperworkDraw, hardbacks: hardbacksDraw };
  function stackItem(g, kind, x, y, s, o) {
    o = o || {};
    if (!NEW_KINDS[kind]) {   // an Ep01 kind: POPW draws it (a squash goes round it)
      if ((o.sx || 1) === 1 && (o.sy || 1) === 1) return POPW.stackItem(g, kind, x, y, s, o);
      g.save(); g.translate(x, y); g.scale(o.sx || 1, o.sy || 1); g.translate(-x, -y); const a = POPW.stackItem(g, kind, x, y, s, o); g.restore(); return a;
    }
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
  // the toss: a parabola on 2s from the hands to the item's place on the pile, turning as it flies; lay 1 from the landing
  const LAND = [[1.08, 0.9], [1.02, 0.98]];
  function toss(t, o) {
    o = o || {}; if (t == null || t < -1e-6) return null;
    const a = o.from || { x: 0, y: 0 }, b = o.to || { x: 0, y: 0 }, n = Math.max(2, Math.round(o.n || 10)), d = D2(t);
    const apex = o.apex == null ? 300 : Math.max(0, o.apex), rot0 = o.rot0 || 0, rot1 = o.rot || 0, spin = o.spin == null ? 1 : o.spin;
    if (d >= n) { const k = LAND[d - n] || [1, 1]; return { x: b.x, y: b.y, rot: rot1, lay: o.lay == null ? 1 : o.lay, sx: k[0], sy: k[1], d, flying: false, landed: true }; }
    const u = d / n, top = Math.min(a.y, b.y) - apex;
    // a parabola through a and b with its vertex at height top (apex 0: a plain drop, accelerating from the higher end)
    const ya = a.y - top, yb = b.y - top, uv = ya + yb > 0 ? Math.sqrt(ya) / (Math.sqrt(ya) + Math.sqrt(yb)) : 0;
    const y = u <= uv ? (uv > 0 ? top + ya * Math.pow((uv - u) / uv, 2) : top) : top + yb * Math.pow((u - uv) / (1 - uv), 2);
    // it turns `spin` whole turns the way it travels (clockwise moving right), from rot0 (in the hands) to the pile's rot
    const way = b.x >= a.x ? 1 : -1;
    return { x: lerp(a.x, b.x, u), y, rot: rot0 + (rot1 - rot0 + way * spin * TAU) * u, lay: 0, sx: 1, sy: 1, d, flying: true, landed: false };
  }

  // ------------------------------------------------------------------ the book
  const BK = { W: 124, H: 170, E: 9 };
  function bookDraw(g, o, lw) {
    const { W, H, E } = BK, u = cl01(o.open), phi = u * Math.PI, tq = o.view === 'threeQuarter', ky = tq ? 0.72 : 1;
    const cover = col(o.colour, 'bottle'), inside = col(o.inside, 'cream'), paper = col(o.paper, TOK.paper);
    const M = ([x, y]) => [x, y * ky];   // the view: heights squashed when tipped back to read
    const Q = pts => pts.map(M);
    const rules = (x0, x1, yTop, yBot, k) => faint(g, 0.42, () => { g.strokeStyle = TOK.rule; g.lineWidth = lw * 0.7; const step = 13; for (let y = yTop + 22; y < yBot - 14; y += step) { const p0 = M([lerp(x0, x1, 0) , y]), p1 = M([x1, y]); seg(g, p0[0], p0[1], p1[0], p1[1]); } void k; });
    g.strokeStyle = C.black; g.lineWidth = lw;
    // the back block: back board, the fore-edge (pages) on the right
    rpoly(g, Q([[0, -H], [W + E, -H], [W + E, 0], [0, 0]]), 4); g.fillStyle = cover; g.fill(); g.stroke();
    rpoly(g, Q([[W - 2, -H + 4], [W + E - 3, -H + 4], [W + E - 3, -4], [W - 2, -4]]), 1.5); g.fillStyle = paper; g.fill(); g.stroke();
    faint(g, 0.5, () => { g.lineWidth = lw * 0.5; for (const xx of [W + 1.5, W + 4]) { const a = M([xx, -H + 9]), b = M([xx, -9]); seg(g, a[0], a[1], b[0], b[1]); } });
    if (u > 0) {   // the first page under the lifting cover
      rpoly(g, Q([[2, -H + 4], [W - 2, -H + 4], [W - 2, -4], [2, -4]]), 2); g.fillStyle = paper; g.fill(); g.stroke();
      rules(16, W - 14, -H + 4, -4);
    }
    // the cover about the spine: its free edge at W cos(phi); the free edge grows a little as it swings toward camera
    const xe = W * Math.cos(phi), p = Math.sin(phi) * 14, outside = Math.cos(phi) >= 0;
    const coverQ = Q([[0, -H], [xe, -H - p], [xe, p], [0, 0]]);
    if (Math.abs(xe) < 3) {   // edge-on: a thick board seen end-on, toward camera
      rpoly(g, Q([[-3, -H - p], [3, -H - p], [3, p], [-3, 0]]), 1.5); g.fillStyle = cover; g.fill(); g.stroke();
    } else if (outside) {
      rpoly(g, coverQ, Math.min(4, xe / 3)); g.fillStyle = cover; g.fill(); g.stroke();
      const k = xe / W;   // the outside: a darker hinge band by the spine, two cream bands across (wordless)
      faint(g, 0.28, () => { poly(g, Q([[0, -H], [14 * k, -H - p * 14 / W], [14 * k, p * 14 / W], [0, 0]]), C.black, false); });
      if (o.bands !== false) faint(g, 0.75, () => { g.strokeStyle = col('cream'); g.lineWidth = lw * 1.1; for (const yy of [-H + 26, -30]) { const f = (yy + H) / H, a = M([22 * k, yy - p * (22 / W) * (1 - f) + p * (22 / W) * f]), b = M([xe - 12 * k, yy - p * (1 - 12 / W) * (1 - f) + p * (1 - 12 / W) * f]); seg(g, a[0], a[1], b[0], b[1]); } });
    } else {
      rpoly(g, coverQ, Math.min(4, -xe / 3)); g.fillStyle = cover; g.fill(); g.stroke();   // the board's rim round the page
      const ins = 0.95, pq = Q([[-2, -H + 4], [xe * ins, -H - p + 4], [xe * ins, p - 4], [-2, -4]]);
      rpoly(g, pq, 2); g.fillStyle = u >= 0.99 ? paper : lerp(0, 1, u) >= 0.7 ? paper : inside; g.fill(); g.stroke();
      if (u >= 0.7) rules(xe * ins + 14, -14, -H - p + 4, p - 4);
    }
    faint(g, 0.35, () => { g.lineWidth = lw * 1.3; const a = M([0, -H + 4]), b = M([0, -4]); seg(g, a[0], a[1], b[0], b[1]); });   // the gutter / spine
    const left = Math.min(0, xe - (outside ? 0 : 0)), right = W + E, h = H * ky;
    return { spine: { x: 0, y: 0 }, centre: { x: (left + right) / 2, y: -h / 2 }, top: { x: (left + right) / 2, y: -h - p * ky }, leftEdge: { x: left, y: -h / 2 }, rightEdge: { x: right, y: -h / 2 },
      gripL: { x: left + 12, y: -h * 0.28 }, gripR: { x: right - 12, y: -h * 0.28 }, w: right - left, h };
  }

  // ------------------------------------------------------------------ the phone lying down
  const PH = { L: 96, W: 48, D: 7, e: 24 * Math.PI / 180, r: 10 };
  const NOTIF_RING = [[3.5, 0], [9, 2.2], [15, 1.5]];   // Ep01's flat glow: [pad, stroke] (0 = a band hugging the body)
  // which buzz drawing this is (0-5), or -1 for none: default = while the card is in, out over 3 drawings then 3 still
  function buzzOn(o, d) {
    if (o.buzz === false) return -1;
    if (typeof o.buzz === 'number') { if (!(o.buzz > 0) || o.buzz >= 1) return -1; return Math.min(5, Math.floor(o.buzz * 6 + 1e-6)); }
    if (!(o.notif && cl01(o.notif.u) >= 0.25) && o.buzz !== true) return -1;
    const st = Math.floor(d / 2) % 6; return st < 3 ? st : -1;
  }
  function phoneFlatDraw(g, o, lw) {
    const { L, W, D, e } = PH, dir = o.dir === -1 ? -1 : 1, t = o.t || 0, d = D2(t);
    const turn = cl01(o.turn), sgn = o.away === false ? 1 : -1, a = sgn * Math.PI * ((o.face === 'down' ? 1 : 0) + turn);
    const ce = Math.cos(e), se = Math.sin(e), ca = Math.cos(a), sa = Math.sin(a);
    const lift = (W / 2) * Math.abs(sa) + (D / 2) * Math.abs(ca);   // its centre's height: the lowest edge stays on the surface
    // cross-section (yw across, zd through) -> rotated (Y into the scene, Z up) -> screen y
    const P = (yw, zd) => { const Y = yw * ca - zd * sa, Z = lift + yw * sa + zd * ca; return -Z * ce - Y * se; };
    const rotN = (ny, nz) => [ny * ca - nz * sa, ny * sa + nz * ca], cam = [-ce, se], vis = n => n[0] * cam[0] + n[1] * cam[1] > 1e-6;
    const faces = [
      { k: 'screen', n: rotN(0, 1), y: [P(-W / 2, D / 2), P(W / 2, D / 2)] }, { k: 'back', n: rotN(0, -1), y: [P(-W / 2, -D / 2), P(W / 2, -D / 2)] },
      { k: 'edge', n: rotN(-1, 0), y: [P(-W / 2, -D / 2), P(-W / 2, D / 2)] }, { k: 'edge', n: rotN(1, 0), y: [P(W / 2, -D / 2), P(W / 2, D / 2)] }];
    const bd = buzzOn(o, d), shake = o.shake && bd >= 0 ? [1.3, -1.3, 0.8][bd] || 0 : 0;
    g.save(); g.translate(shake, 0);
    const cardU = o.notif ? cl01(o.notif.u) : 0, cardIn = cardU > 0, sv = faces[0], showScreen = vis(sv.n);
    const band = showScreen ? [Math.min(...sv.y), Math.max(...sv.y)] : null;
    // the glow rings, behind, round the face-up silhouette (lying still only)
    const nR = o.rings != null ? Math.max(0, Math.min(3, Math.round(o.rings))) : (cardIn && cardU >= 0.5 ? 3 : cardIn ? 1 : 0);
    if (showScreen && turn === 0 && nR > 0 && o.halo !== false) {
      const pulse = [0, 1, 2, 1][Math.floor(d / 2) % 4], [y0, y1] = band, k = (y1 - y0) / W;
      g.save(); g.strokeStyle = g.fillStyle = TOK.glow;
      for (let i = 0; i < nR; i++) {
        const [pad, w2] = NOTIF_RING[i], pp = pad + pulse * 0.6 * i, ky = Math.max(k, 0.4);
        rr(g, -L / 2 - pp, y0 - pp * ky, L + 2 * pp, y1 - y0 + 2 * pp * ky, [{ x: PH.r + pp, y: Math.max(2, (PH.r + pp) * ky) }]);
        if (w2) { g.lineWidth = w2 * lw / 2.5; g.stroke(); } else g.fill();
      }
      g.restore();
    }
    let card = null;
    for (const f of faces) {
      if (!vis(f.n)) continue;
      const y0 = Math.min(...f.y), y1 = Math.max(...f.y), h = y1 - y0; if (h < 0.3) continue;
      const k = h / (f.k === 'edge' ? D : W), ry = Math.max(0.5, Math.min(h / 2, PH.r * k));
      rr(g, -L / 2, y0, L, h, [{ x: Math.min(PH.r, L / 2), y: ry }]);
      g.fillStyle = f.k === 'edge' ? TOK.edge : col(o.colour, 'black'); g.fill(); g.lineWidth = lw * 0.8; g.strokeStyle = C.black; g.stroke();
      if (f.k === 'screen' && h > 2) {
        const ix = 4, iy = 3 * k, sh = h - 2 * iy; rr(g, -L / 2 + ix, y0 + iy, L - 2 * ix, sh, [{ x: 6, y: Math.max(0.5, Math.min(sh / 2, 6 * k)) }]); g.fillStyle = TOK.screen; g.fill();
        if (cardIn && turn < 0.5) { g.save(); g.strokeStyle = TOK.glow; g.lineWidth = Math.max(1.1, 2.4 * lw / 2.5); g.stroke(); g.restore(); }   // the screen's inner edge, lit
        const nx = dir * (L / 2 - 6); g.fillStyle = C.black; rr(g, nx - 2.5, y0 + h / 2 - 7 * k, 5, 14 * k, Math.max(0.5, Math.min(2.5, 7 * k))); g.fill();   // the notch at the top end
        if (cardIn && sh > 3) {
          const stage = cardU < 0.25 ? 0 : cardU < 0.5 ? 1 : cardU < 0.6 ? 2 : 3, cl = 18, cw = W - 14, sq = stage === 2 ? [0.9, 1.06] : [1, 1];
          const off = [0.62, 0.28, 0, 0][stage] * (cl + 6), cxm = dir * (L / 2 - 12 - cl / 2) + dir * off;
          g.save(); rr(g, -L / 2 + ix, y0 + iy, L - 2 * ix, sh, 4); g.clip();
          const cwP = cw * k * sq[1], clP = cl * sq[0], yc = y0 + h / 2;
          g.fillStyle = TOK.glow; rr(g, cxm - clP / 2 - 2, yc - cwP / 2 - 2 * Math.max(k, 0.4), clP + 4, cwP + 4 * Math.max(k, 0.4), [{ x: 4, y: Math.max(0.5, 4 * k) }]); g.fill();   // the crisp glow border
          rr(g, cxm - clP / 2, yc - cwP / 2, clP, cwP, [{ x: 3, y: Math.max(0.5, 3 * k) }]); g.fillStyle = C.white; g.fill();
          g.fillStyle = TOK.bar; for (const [fx, fw] of [[-4, 0.68], [3.5, 0.44]]) { const bx = cxm + dir * fx; rr(g, bx - 1.6, yc - cwP * fw / 2, 3.2, cwP * fw, Math.min(1.4, cwP * fw / 2)); g.fill(); }   // two grey bars, no app
          g.restore();
          card = { x: cxm, y: yc, w: clP, h: cwP };
        }
      }
      if (f.k === 'back' && h > 4) { const bx = dir * (L / 2 - 16); g.fillStyle = TOK.bump; rr(g, bx - 9, y0 + h / 2 - 10 * k, 18, 20 * k, [{ x: 4, y: Math.max(0.5, Math.min(4, 10 * k)) }]); g.fill(); }   // the camera bump, plain
    }
    // the buzz: the café bell's ring lines, two arcs at each end
    if (showScreen && turn === 0 && bd >= 0 && bd < 3) {
      const cyF = (band[0] + band[1]) / 2;
      g.save(); g.strokeStyle = o.lines ? col(o.lines) : TOK.glow; g.lineWidth = Math.max(lw * 1.2, 1.1); g.lineCap = 'round'; g.globalAlpha *= 1 - bd / 5;
      for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) { const R = L / 2 + 8 + bd * 5 + i * 9; g.beginPath(); g.ellipse(0, cyF, R, R * 0.55, 0, sd > 0 ? -0.42 : Math.PI - 0.42, sd > 0 ? 0.42 : Math.PI + 0.42); g.stroke(); }
      g.restore();
    }
    g.restore();
    // the grip: the middle of the edge that lifts (the near edge for away, the far one toward camera), on the top face
    const ge = sgn < 0 ? -W / 2 : W / 2, gz = (o.face === 'down' ? -1 : 1) * D / 2;
    const out = { centre: { x: 0, y: -lift * ce }, top: { x: 0, y: Math.min(...faces.map(f => Math.min(...f.y))) }, ends: [{ x: -L / 2, y: -lift * ce }, { x: L / 2, y: -lift * ce }],
      grip: { x: 0, y: P(ge, gz) }, contact: { x: 0, y: 0 } };
    if (card) out.card = card;
    return out;
  }

  // ------------------------------------------------------------------ the note card (0:27): Future Sam's question
  const NOTE = { w: 260, h: 180, r: 9, pad: 22, max: 28, lines: ['WHAT WILL BE', 'DIFFERENT', 'THEN?'], fill: '#E4DCF6', line: '#5E4F8F', ink: '#23432F', track: 0.06 };
  const noteFont = px => `900 ${px.toFixed(2)}px Lato, "Lato", Arial, sans-serif`;
  const setTrack = (g, px) => { if ('letterSpacing' in g) g.letterSpacing = px.toFixed(2) + 'px'; };
  function noteFit(g, lines, maxW, maxH) {   // the largest size (<= NOTE.max) at which every line fits the card's inner box
    let size = NOTE.max;
    g.save();
    for (let i = 0; i < 40; i++) {
      g.font = noteFont(size); setTrack(g, NOTE.track * size);
      const w = Math.max(...lines.map(l => g.measureText(l).width - NOTE.track * size));   // the trailing track doesn't count
      if (w <= maxW && size * 1.22 * lines.length <= maxH) break;
      size -= 0.5;
    }
    g.restore(); return size;
  }
  function noteCardDraw(g, o, lw) {
    const w = NOTE.w, h = NOTE.h, ps = o.pose || {}, lines = o.lines || NOTE.lines;
    if (ps.rot) g.rotate(ps.rot);
    if (ps.skew) g.transform(1, 0, Math.tan(ps.skew), 1, 0, 0);
    g.scale(ps.sx == null ? 1 : ps.sx, ps.sy == null ? 1 : ps.sy);
    rr(g, -w / 2, -h / 2, w, h, NOTE.r); g.fillStyle = col(o.fill, NOTE.fill); g.fill(); g.strokeStyle = col(o.line, NOTE.line); g.lineWidth = lw; g.stroke();
    if (o.text !== false) {
      const size = noteFit(g, lines, w - 2 * NOTE.pad, h - 2 * NOTE.pad * 0.8), lh = size * 1.18;
      g.save(); g.font = noteFont(size); setTrack(g, NOTE.track * size); g.fillStyle = col(o.ink, NOTE.ink); g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      const y0 = -lh * (lines.length - 1) / 2 + size * 0.36;   // cap-height centring for Lato Black
      lines.forEach((l, i) => g.fillText(l, NOTE.track * size / 2, y0 + i * lh));
      g.restore();
    }
    const m = new DOMMatrix().rotate((ps.rot || 0) * 180 / Math.PI).multiply(new DOMMatrix([1, 0, Math.tan(ps.skew || 0), 1, 0, 0])).scale(ps.sx == null ? 1 : ps.sx, ps.sy == null ? 1 : ps.sy);
    const at = (x, y) => { const q = m.transformPoint(new DOMPoint(x, y)); return { x: q.x, y: q.y }; };
    return { centre: { x: 0, y: 0 }, w, h, corners: [at(-w / 2, -h / 2), at(w / 2, -h / 2), at(w / 2, h / 2), at(-w / 2, h / 2)], top: at(0, -h / 2), bottom: at(0, h / 2) };
  }
  // the drop: a calm falling-leaf drift on 2s from `from` to `to` over dur s (default 1.6). It sways side to side, tipping
  // toward each turn and foreshortening a little as it rocks; the sway dies away so the last drawings arrive face-on.
  // -> {x, y, rot, sx, sy, skew, d, n, u, landed}   (landed: from drawing n on, held at `to`, face-on)
  function noteDrop(t, o) {
    o = o || {}; if (t == null || t < -1e-6) return null;
    const a = o.from || { x: 600, y: 600 }, b = o.to || { x: 420, y: 1180 }, n = Math.max(4, Math.round((o.dur || 1.6) * 12)), d = D2(t);
    if (d >= n) return { x: b.x, y: b.y, rot: 0, sx: 1, sy: 1, skew: 0, d, n, u: 1, landed: true };
    const u = d / n, amp = o.swing == null ? 64 : o.swing, per = o.period || 9;   // px, drawings per swing (one way)
    // the sway grows over the first 3 drawings (drawing 0 = the card as it left his fingers, face-on) and dies by the end
    const decay = Math.pow(1 - u, 1.3) * Math.min(1, d / 3), ph = Math.PI * d / per + (o.phase || 0), s = Math.sin(ph), c = Math.cos(ph);
    const fall = u < 0.12 ? u * u / 0.24 : u > 0.85 ? 1 - (1 - u) * (1 - u) / 0.3 : (u - 0.06) / 0.79;   // eased in and out, steady between
    const yu = Math.max(0, Math.min(1, fall));
    return { x: lerp(a.x, b.x, u) + amp * s * decay, y: lerp(a.y, b.y, yu) - 10 * Math.abs(s) * decay, rot: (o.tip == null ? 0.32 : o.tip) * c * decay,
      sx: 1 - 0.1 * Math.abs(c) * decay, sy: 1 - 0.22 * Math.abs(s) * decay, skew: -0.16 * c * decay, d, n, u, landed: false };
  }

  POPW.short02 = {
    TOK, KINDS: Object.keys(NEW_KINDS),
    stackItem, lapStack, toss, noteDrop, NOTE,
    noteCard: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => noteCardDraw(g, o2, lw)),
    book: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => bookDraw(g, o2, lw)),
    phoneFlat: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => phoneFlatDraw(g, o2, lw)),
  };
})(typeof window !== 'undefined' ? window : globalThis);
