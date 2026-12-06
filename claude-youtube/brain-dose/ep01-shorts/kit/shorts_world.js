/*!
 * shorts_world.js — POPW.shorts: World's props for Brain Dose Ep01 Short 01, "the specialness spiral" (9:16, 1080 x 1920).
 * Director: Look. Short 02's props live in short02/kit/world.js (another agent).
 *
 * LOAD after pop_world.js (Ep01 v2.1):
 *   <script src="../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../kit/shorts_world.js"></script>
 *   POPW.setPalette('editorial'); await POPW.loadEp01Fonts();   // Lato Black for the card captions
 * It ADDS ONE KEY to POPW, POPW.shorts. Nothing in POPW is replaced, wrapped or patched, so every Ep01 call draws
 * exactly as before (proof: world_sheet/proof_acts.js hashes Ep01 act frames before and after loading it: 0 differ).
 *
 * CONVENTIONS, as POPW props: POPW.shorts.<prop>(g, x, y, s = 1, opts) -> anchors in output px. opts: rot (rad),
 *   flip, lw (output px, default 2.5), t (s). Deterministic (no Math.random, no clock); motion on 2s (12 drawings a s).
 *   Colour: the editorial palette (POPW.C, read at draw time): forest #23432F, ochre #D8A84E, paper #FAF6EC,
 *   terracotta, moss (olive), slate (sky), cream, ink. No shoe yellow, lavender, salmon or glow anywhere here.
 *   Wordless except the three card captions (Lato Black).
 *
 * W1 form(g, x, y, s, {pose, lean, feed, ribbon, through, zip, left, stamped, t})   the clipboard and its endless form.
 *   Board 150 x 200 at s 1 (forest board, brass clip), paper #FAF6EC 130 x 168: two title bars, ruled rows with
 *   checkboxes, two comb rows, a signature line. Origin = the board's bottom centre.
 *   pose 'held' (upright) | 'standing' (its bottom edge on a surface, leaning back by lean deg: default 14).
 *   feed: px (page px) of paper fed up out of the clip along `ribbon`, the page-px path [[x, y], ...] it follows from
 *   the clip (the first point is snapped to the clip; past the last point it carries on straight). The ribbon keeps
 *   the paper's width (130 s); its rows scroll with feed; the free end curls over slightly (its last 100 s px turn 40 deg).
 *   The clip is drawn again over the ribbon's root, so the paper comes out from under it.
 *   through {x, y, w, h}: the window's glass rect (windowOpen(...).glass). Past the sill (above the rect's bottom) the
 *   ribbon is outside: drawn only inside that rect, so it shows through the opening and the panes and is gone above
 *   the head. Draw windowOpen 'front' after the form, so the raised sash sits over it.
 *   zip 0-1: the end, 3 drawings (0-.33, .33-.67, .67-1): the whole ribbon whips up the path and out, its tail
 *   22% then 70% of the way along (speed lines behind it), then it is gone; left 'sheet' (default: one sheet stays on
 *   the board) | 'empty' (applies at zip 1).
 *   stamped: a wordless terracotta double-rule mark on the sheet: true = down; a number 0-1 = the slam over 3 drawings
 *   (135%, 92%, 100%, as BDR.stamp), 1 = down.
 *   -> {clip, face {x, y, w, h} (the sheet on the board), bottom, gripL, gripR, ribbonEnd}
 * W2 windowOpen(g, layer, {open 0-1, x, y, scale, window, bg, ink, lw})   the portrait wardrobe's window (110-430 x
 *   420-770 at scale 1) with its lower sash raised by open (open 1 = fully up; open 0 draws nothing, so the window is
 *   the wardrobe's own; the sash's inner bead, tint and glare fade in by open .25). The raised sash veils what is
 *   behind it with the field at 30%, so the ribbon reads as outside, behind two panes. layer 'back' (draw right after
 *   POPW.wardrobe: clears the lower sash where it was) | 'front' (after the ribbon: the raised sash and frame bars).
 *   -> {opening {x, y, w, h}, glass {x, y, w, h} (pass to form as `through`), sash {x, y, w, h}}
 *   clearDish(g, {x, y, scale, bg})   paints out the wardrobe's key dish (x 326-378 on the dresser top, half behind the
 *   box) with the field. Call it after POPW.wardrobe({portrait: true}) and BEFORE its front() (which redraws the box).
 *   Optional: for the hood shots, where every hood's base would land on the dish (or C, x 104-384, takes it inside).
 * W3 glassHood(g, x, y, s, {w, h, glass, lock, key, impact, line, t})   a bottomless glass case: base frame, top frame,
 *   corner posts, the vitrine's back edges and two glare strokes, the museum's glass tint. Origin = bottom centre.
 *   Look's sizes: A 230 x 220 (lock: true), B 255 x 275, C 280 x 330 (default w 230, h 220). line = set ink (white).
 *   At x 244 on the portrait dresser (top slab x 98-402): A 129-359, B 116-372, C 104-384, all on the slab; the open
 *   box with its front() spans 160-352 and its lid tops out at y 1016, so A (top 970) clears it by 7 px right, 46 up.
 *   lock: a small brass plate and keyhole at the front, bottom right (w/2 - 29, -12). key 0-1: the key is in the lock,
 *   turned by key x 90 deg (its bow seen end-on). impact 0-1: the landing glint (the clink) in 2 drawings
 *   (< .5 big: star glints at the top corners, ticks at the base; < 1 small); outside that, none.
 *   -> {top, base, lock (plate centre), keyhole, w, h}
 * W4 key(g, x, y, s, {rot})   the guard's key: small, brass, 32 long at s 1 (30 at .93). Origin = the bow's centre (the
 *   pinch); the bit points +x (rot turns it). -> {bow, tip, grip}
 * stool(g, x, y, s, {lw (2.75), ink ('black')})   the guard's step stool, beat D: plain wood (warm browns), a top slab
 *   100 wide with a top face a few px deep (y -73 to -67) and a 10 px front edge, two splayed legs, a stretcher.
 *   Origin = bottom centre, on the floor. -> {top {x, y (70 above the floor: where his feet stand), w}, base, front}
 * W5 card(g, x, y, s, {kind, pose, rot})   the deal's cards, 600 x 300 at s 1, origin = centre; pose = a POPW.cardPass
 *   result (rot, sx, sy, skew), as inviteCard. Cream face, a scalloped border like 'wedding', one pictogram, one
 *   caption (the card's only words): Lato Black caps, 44 px at s 1 (shrunk only if it would not fit).
 *   kind 'royal' ROYAL / WEDDING: a crown over two linked rings. 'inauguration' INAUGURATION: a lectern under bunting.
 *   'planets' PLANETARY / ALIGNMENT: four planets on one straight line, one ringed. 'back': the plain patterned back.
 *   -> {centre, w, h, caption {x, y, w, h}}
 * W6 crownJewels(g, x, y, s, {cushion})   crown, sceptre and orb: muted ochre, brass, terracotta; gems terracotta,
 *   cream, forest. Origin = the cushion's top centre (= a vitrine's item point); cushion: true also draws POPW's
 *   velvet cushion under it. Fits the shoes' vitrine (196 cushion, 196 glass high).
 *   jewelsInCase(g, museumResult, {lw})   for POPW.museum({portrait: true, shoes: false, shoeGlass: 0, plaques: false}):
 *   puts the jewels on the shoes' cushion and lays that case's glass back over them (vitrineGlass). -> {jewels, glass}
 *   plaques: false matters: that case's plaque otherwise reads YELLOW SHOES under the jewels.
 *   Jewels 'crown cap' is deep terracotta #8F3B2B (TOK.terracottaDeep) so it parts from the terracotta cushion.
 *   vitrineGlass(g, x, top, s, {glassW, glassH, glass, line, lw})   the vitrine's glass exactly as POPW draws it (origin
 *   = the plinth top centre), for re-laying it over new contents. lw = the place's line width (default 2.75).
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW) throw new Error('shorts_world.js: load pop_world.js first');
  if (POPW.shorts) return;
  const C = POPW.C, col = POPW.col, TAU = Math.PI * 2, DEG = Math.PI / 180;
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);   // drawing index, on 2s at 24 fps
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const TOK = { forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', terracotta: '#C4553D', terracottaDeep: '#8F3B2B', brass: '#B8873A', brassDeep: '#8A6530', rule: '#8C8578' };

  // ------------------------------------------------------------------ helpers (local copies of POPW's conventions)
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  const matOf = (x, y, s, o) => new DOMMatrix().translate(x, y).rotate((o.rot || 0) / DEG).scale(o.flip ? -s : s, s);
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(o.flip ? -s : s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw || 2.5) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'black');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = matOf(x, y, s, o);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); if (p.w != null) r.w = p.w * s; if (p.h != null) r.h = p.h * s; return r; });
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  function poly(g, pts, fill, stroke) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); }
  const faint = (g, a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };
  const circ = (g, x, y, r, fill, stroke) => { g.beginPath(); g.arc(x, y, r, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); };
  const hexA = (hex, a) => { const h = hex.replace('#', ''), n = parseInt(h.length === 3 ? h.replace(/./g, m => m + m) : h.slice(0, 6), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };

  // ------------------------------------------------------------------ W1 the form
  const PAPER = { w: 130, h: 168, top: -186 };   // the sheet on the board, board-local (origin = the board's bottom centre)
  // one row of the form, drawn across a strip of half-width hw at local y = 0 (rows read top to bottom); k = row index
  function formRow(g, k, hw, lw) {
    const kind = k % 9 === 0 ? 'title' : k % 9 === 5 ? 'comb' : 'line';
    g.save(); g.lineWidth = lw * 0.75;
    if (kind === 'title') { g.save(); g.lineWidth = lw * 2.2; seg(g, -hw + 12, -6, -hw + 12 + hw * 0.8, -6); g.lineWidth = lw * 1.1; g.globalAlpha *= 0.7; seg(g, -hw + 12, 3, -hw + 12 + hw * 0.5, 3); g.restore(); }
    else if (kind === 'comb') { const n = 7, cw = (2 * hw - 30) / n; g.save(); g.globalAlpha *= 0.75; g.strokeRect(-hw + 12, -8, cw * n, 11); for (let i = 1; i < n; i++) seg(g, -hw + 12 + cw * i, -8, -hw + 12 + cw * i, 3); g.restore(); }
    else { g.save(); g.globalAlpha *= 0.85; g.strokeRect(-hw + 11, -7, 8, 8); g.restore(); faint(g, 0.42, () => { g.strokeStyle = TOK.rule; seg(g, -hw + 26, 2, hw - 11, 2); }); }
    g.restore();
  }
  function stampMark(g, x, y, k, lw) {   // the wordless terracotta double-rule mark
    g.save(); g.translate(x, y); g.rotate(-8 * DEG); g.scale(k, k); g.strokeStyle = C.tomato;
    g.lineWidth = lw * 1.5 / k; rr(g, -34, -16, 68, 32, 6); g.stroke(); g.lineWidth = lw * 0.7 / k; rr(g, -28, -10, 56, 20, 3); g.stroke();
    g.lineWidth = lw * 1.6 / k; g.globalAlpha *= 0.85; seg(g, -18, 0, 18, 0); g.restore();
  }
  function formClip(g, lw) {   // the clip: a brass plate and its lever (board-local, already leaned)
    rr(g, -30, -208, 60, 24, 5); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
    g.beginPath(); g.moveTo(-18, -208); g.quadraticCurveTo(0, -222, 18, -208); g.fillStyle = TOK.brass; g.fill(); g.stroke();
    faint(g, 0.6, () => { g.lineWidth = lw * 0.7; seg(g, -22, -191, 22, -191); });
  }
  function formBoard(g, o, lw) {
    const lean = o.pose === 'standing' ? (o.lean == null ? 14 : +o.lean) : 0, sy = Math.cos(lean * DEG);
    g.save(); g.scale(1, sy);
    if (lean) faint(g, 0.3, () => { g.fillStyle = C.black; g.beginPath(); g.ellipse(0, 2, 80, 4, 0, 0, TAU); g.fill(); });
    rr(g, -75, -200, 150, 200, 8); g.fillStyle = col(o.board, TOK.forest); g.fill(); g.stroke();
    const sheet = o.zip != null && cl01(o.zip) >= 1 && o.left === 'empty' ? false : true;
    if (sheet) {
      rr(g, -PAPER.w / 2, PAPER.top, PAPER.w, PAPER.h, 2); g.fillStyle = TOK.paper; g.fill(); g.stroke();
      g.save(); g.beginPath(); g.rect(-PAPER.w / 2, PAPER.top, PAPER.w, PAPER.h); g.clip();
      for (let k = 0, y = PAPER.top + 30; y < PAPER.top + PAPER.h - 30; k++, y += 15) { g.save(); g.translate(0, y); formRow(g, k, PAPER.w / 2, lw); g.restore(); }
      g.save(); g.lineWidth = lw * 0.9; seg(g, -6, PAPER.top + PAPER.h - 14, PAPER.w / 2 - 10, PAPER.top + PAPER.h - 14); g.lineWidth = lw * 0.7; seg(g, -12, PAPER.top + PAPER.h - 20, -6, PAPER.top + PAPER.h - 14); g.restore();   // the signature line
      if (o.stamped) { let k = 1, a = 1; if (typeof o.stamped === 'number' && o.stamped < 1) { const d = Math.max(0, Math.floor(o.stamped * 3 - 1e-6)); k = [1.35, 0.92, 1][d]; a = d === 0 ? 0.35 : 1; } faint(g, a, () => stampMark(g, 22, PAPER.top + PAPER.h - 46, k * 0.9, lw)); }
      g.restore();
    }
    formClip(g, lw);
    g.restore();
    return { clip: { x: 0, y: (PAPER.top - 2) * sy }, face: { x: -PAPER.w / 2, y: PAPER.top * sy, w: PAPER.w, h: PAPER.h * sy }, bottom: { x: 0, y: 0 }, gripL: { x: -75, y: -100 * sy }, gripR: { x: 75, y: -100 * sy } };
  }
  // the fed ribbon, in page px: centre line integrated from the path's tangents, a curl at the free end
  function ribbonLine(pts, from, len, step, curl) {
    const segs = []; let tot = 0;
    for (let i = 1; i < pts.length; i++) { const dx = pts[i][0] - pts[i - 1][0], dy = pts[i][1] - pts[i - 1][1], l = Math.hypot(dx, dy); if (l > 1e-6) { segs.push({ a: tot, l, ang: Math.atan2(dy, dx) }); tot += l; } }
    if (!segs.length) segs.push({ a: 0, l: 1, ang: -Math.PI / 2 });
    const angAt = a => { for (const sg of segs) if (a < sg.a + sg.l) return sg.ang; return segs[segs.length - 1].ang; };
    const out = []; let x = pts[0][0], y = pts[0][1];
    const pos = a => { // position of arc a on the (extended) path
      let px = pts[0][0], py = pts[0][1], acc = 0;
      for (const sg of segs) { const take = Math.min(sg.l, Math.max(0, a - acc)); px += Math.cos(sg.ang) * take; py += Math.sin(sg.ang) * take; acc += sg.l; if (a <= acc) return [px, py]; }
      const last = segs[segs.length - 1]; return [px + Math.cos(last.ang) * (a - acc), py + Math.sin(last.ang) * (a - acc)];
    };
    [x, y] = pos(from);
    const n = Math.max(1, Math.ceil(len / step));
    for (let i = 0; i <= n; i++) {
      const a = from + len * i / n, r = len - len * i / n;   // r = distance back from the free end
      let ang = angAt(a); if (curl > 0 && r < curl) { const u = 1 - r / curl; ang += 0.7 * u * u; }
      if (i) { x += Math.cos(ang) * len / n; y += Math.sin(ang) * len / n; }
      out.push([x, y, ang]);
    }
    return { line: out, total: tot };
  }
  function drawRibbon(g, line, hw, lw, rowsFrom, pitch, k) {
    const L = line.map(([x, y, a]) => [x - Math.sin(a) * hw, y + Math.cos(a) * hw]), R = line.map(([x, y, a]) => [x + Math.sin(a) * hw, y - Math.cos(a) * hw]);
    g.beginPath(); L.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = R.length - 1; i >= 0; i--) g.lineTo(R[i][0], R[i][1]); g.closePath();
    g.fillStyle = TOK.paper; g.fill(); g.lineWidth = lw; g.strokeStyle = C.black; g.stroke();
    // rows: fixed on the paper, so they scroll with the feed; row j sits rowsFrom + j * pitch along the line
    const step = line.length > 1 ? Math.hypot(line[1][0] - line[0][0], line[1][1] - line[0][1]) : 1, total = step * (line.length - 1);
    for (let j = 0; ; j++) {
      const a = rowsFrom.a0 + j * pitch; if (a > total - 6) break; if (a < 6) continue;
      const i = Math.min(line.length - 1, Math.round(a / step)), [x, y, ang] = line[i];
      g.save(); g.translate(x, y); g.rotate(ang + Math.PI / 2); g.scale(k, k); formRow(g, rowsFrom.k0 - j, hw / k, lw / k); g.restore();
    }
  }
  function form(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const res = prop(g, x, y, s, o, (g2, o2, lw) => formBoard(g2, o2, lw));
    const feed = Math.max(0, +o.feed || 0), zip = o.zip == null ? 0 : cl01(o.zip), zd = zip > 0 ? Math.min(3, Math.floor(zip * 3 - 1e-6) + 1) : 0;
    if (feed > 0 && zd < 3) {
      const c = res.clip, pts = (o.ribbon && o.ribbon.length ? o.ribbon.map(p => [p[0], p[1]]) : [[c.x, c.y], [c.x, c.y - 1]]);
      if (Math.hypot(pts[0][0] - c.x, pts[0][1] - c.y) < 40 * s) pts[0] = [c.x, c.y]; else pts.unshift([c.x, c.y]);
      if (pts.length < 2) pts.push([c.x, c.y - 1]);
      const pathLen = pts.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
      const shift = zd === 1 ? 0.22 * pathLen : zd === 2 ? 0.7 * pathLen : 0;   // the tail: off the clip, then in the opening
      const { line } = ribbonLine(pts, shift, feed, 6 * s, zd ? 0 : Math.min(100 * s, feed));
      const hw = PAPER.w / 2 * s * (zd ? 0.88 : 1), pitch = 15 * s, lwp = (o.lw || 2.5);
      // rows are counted from the free end, so they ride up with feed: row k0 at the free end side
      const lead = 26 * s, rowsFrom = { a0: (feed - lead) % pitch, k0: Math.floor((feed - lead) / pitch) };
      const paint = () => {
        drawRibbon(g, line, hw, lwp, rowsFrom, pitch, s);
        if (zd === 1 || zd === 2) faint(g, 0.6, () => { g.strokeStyle = C.black; g.lineWidth = lwp; const tail = line[0], ang = tail[2]; for (const d of [-0.7, 0, 0.7]) { const ox = -Math.sin(ang) * hw * d, oy = Math.cos(ang) * hw * d; seg(g, tail[0] + ox - Math.cos(ang) * 30 * s, tail[1] + oy - Math.sin(ang) * 30 * s, tail[0] + ox - Math.cos(ang) * (110 + 40 * Math.abs(d)) * s, tail[1] + oy - Math.sin(ang) * (110 + 40 * Math.abs(d)) * s); } });
      };
      g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
      const th = o.through;
      if (th) {
        const sill = th.y + th.h;
        g.save(); g.beginPath(); g.rect(-1e5, sill, 2e5, 2e5); g.clip(); paint(); g.restore();   // in the room
        g.save(); g.beginPath(); g.rect(th.x, th.y, th.w, th.h); g.clip(); paint(); g.restore();   // outside, seen through
      } else paint();
      g.restore();
      prop(g, x, y, s, o, (g2, o2, lw) => { const lean = o2.pose === 'standing' ? (o2.lean == null ? 14 : +o2.lean) : 0; g2.scale(1, Math.cos(lean * DEG)); formClip(g2, lw); });   // the clip holds the ribbon's root
      res.ribbonEnd = { x: line[line.length - 1][0], y: line[line.length - 1][1] };
    }
    return res;
  }

  // ------------------------------------------------------------------ W2 the window, lower sash raised
  const WIN = { x0: 110, x1: 430, y0: 420, y1: 770 };   // POPW.wardrobe({portrait: true}) at scale 1
  function windowOpen(g, layer, o) {
    o = o || {}; const k = o.scale || 1, ox = o.x || 0, oy = o.y || 0, w = o.window || WIN, open = cl01(o.open == null ? 1 : o.open), fa = Math.min(1, open * 4);
    const xi0 = w.x0 + 14, xi1 = w.x1 - 14, yi0 = w.y0 + 14, yi1 = w.y1 - 14, mid = (w.y0 + w.y1) / 2 + 20, dy = open * (mid - yi0);
    const lw = (o.lw != null ? o.lw : Math.max(1.15, 2.75 * k)) / k, bg = col(o.bg, 'sky'), ink = col(o.ink, 'white');
    g.save(); g.translate(ox, oy); g.scale(k, k); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = ink; g.lineWidth = lw;
    if (open <= 0) { /* shut: the wardrobe's own window, untouched */ }
    else if (layer === 'back') {   // clear the lower sash where it stood (its rail and lower mullion); the view through is the field
      g.fillStyle = bg; g.fillRect(xi0 + 1.5, mid - lw * 1.2, xi1 - xi0 - 3, yi1 - mid + lw * 1.2 - 1.5);
    } else {
      const sy0 = mid - dy, sy1 = yi1 - dy;
      g.save(); g.globalAlpha *= 0.3 * fa; g.fillStyle = bg; g.fillRect(xi0, sy0, xi1 - xi0, sy1 - sy0); g.restore(); g.save(); g.fillStyle = hexA(C.white, 0.06 * fa); g.fillRect(xi0, sy0, xi1 - xi0, sy1 - sy0); g.restore();
      g.strokeRect(xi0, sy0, xi1 - xi0, sy1 - sy0); faint(g, fa, () => g.strokeRect(xi0 + 8, sy0 + 8, xi1 - xi0 - 16, sy1 - sy0 - 16));
      seg(g, (xi0 + xi1) / 2, sy0, (xi0 + xi1) / 2, sy1);
      g.save(); g.lineWidth = lw * (1 + fa); seg(g, xi0, sy1, xi1, sy1); g.restore();   // the sash's bottom rail, now up
      faint(g, 0.55 * fa, () => { g.lineWidth = lw * 1.1; seg(g, xi0 + 20, sy1 - 18, xi0 + 20 + 40, sy0 + 22); });   // a glare stroke
      // the frame's head and jambs, over anything passing behind them
      seg(g, xi0, yi0, xi1, yi0); seg(g, xi0, yi0, xi0, yi1); seg(g, xi1, yi0, xi1, yi1);
    }
    g.restore();
    const P = (x, y) => ({ x: ox + x * k, y: oy + y * k });
    const op = P(xi0, yi1 - dy), gl = P(xi0, yi0), sa = P(xi0, mid - dy);
    return { opening: { x: op.x, y: op.y, w: (xi1 - xi0) * k, h: dy * k }, glass: { x: gl.x, y: gl.y, w: (xi1 - xi0) * k, h: (yi1 - yi0) * k }, sash: { x: sa.x, y: sa.y, w: (xi1 - xi0) * k, h: (yi1 - mid) * k } };
  }

  // the portrait wardrobe's key dish (x 326-378 on the dresser top, behind the box's right corner) painted out with the
  // field, for the glass-hood shots: every hood's right edge (A 359, B 372, C 384 at x 244) lands on it
  function clearDish(g, o) {
    o = o || {}; const k = o.scale || 1, ox = o.x || 0, oy = o.y || 0;
    g.save(); g.translate(ox, oy); g.scale(k, k); g.fillStyle = col(o.bg, 'sky'); g.fillRect(318, 1158, 68, 30.4); g.restore();
  }

  // ------------------------------------------------------------------ W3 the glass hood, W6's vitrine glass
  function glassHoodDraw(g, o, lw) {
    const w = (o.w || 230) / 2, h = o.h || 220, d = 14, a = o.glass === true || o.glass == null ? 1 : +o.glass, line = col(o.line, 'white');
    const out = { top: { x: 0, y: -h }, base: { x: 0, y: 0 }, w: 2 * w, h };
    if (a > 0) {
      g.save(); g.globalAlpha *= a; g.strokeStyle = line; g.lineWidth = lw;
      g.fillStyle = hexA(C.white, 0.07); g.fillRect(-w, -h, 2 * w, h);
      g.save(); g.globalAlpha *= 0.45; g.lineWidth = lw * 0.6; g.strokeRect(-w + d, -h - d * 0.6, 2 * w - 2 * d, h - d * 0.4);
      for (const [x1, y1, x2, y2] of [[-w, -h, -w + d, -h - d * 0.6], [w, -h, w - d, -h - d * 0.6]]) seg(g, x1, y1, x2, y2);
      g.restore();
      g.strokeRect(-w, -h, 2 * w, h);
      g.save(); g.lineWidth = lw * 1.6; seg(g, -w, -h, -w, 0); seg(g, w, -h, w, 0); g.restore();   // corner posts
      g.save(); g.lineWidth = lw * 2.2; seg(g, -w - 4, -h, w + 4, -h); g.restore();   // top frame
      g.save(); g.lineWidth = lw * 2.2; seg(g, -w - 3, 0, w + 3, 0); g.lineWidth = lw; seg(g, -w, -9, w, -9); g.restore();   // base frame
      g.save(); g.lineWidth = lw * 1.1; g.globalAlpha *= 0.55; g.beginPath(); g.moveTo(-w + 22, -h * 0.32); g.lineTo(-w + 22 + h * 0.3, -h + 24); g.moveTo(-w + 40, -h * 0.5); g.lineTo(-w + 40 + h * 0.16, -h + 30); g.stroke(); g.restore();
      g.restore();
    }
    if (o.lock) {
      const lx = w - 29, ly = -12; g.save(); g.strokeStyle = C.black; g.lineWidth = lw * 0.8;
      rr(g, lx - 10, ly - 13, 20, 24, 3); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
      if (o.key == null) { circ(g, lx, ly - 3, 2.6, C.black, false); poly(g, [[lx - 1.6, ly - 2], [lx + 1.6, ly - 2], [lx + 2.4, ly + 5], [lx - 2.4, ly + 5]], C.black, false); }
      else {   // the key in the lock, its bow end-on: a short brass bar that turns from upright to flat
        const r = cl01(o.key) * Math.PI / 2; g.save(); g.translate(lx, ly); g.rotate(r); rr(g, -2.6, -11, 5.2, 18, 2.4); g.fillStyle = TOK.brass; g.fill(); g.stroke(); circ(g, 0, -6, 1.3, C.black, false); g.restore();
      }
      g.restore(); out.lock = { x: lx, y: ly }; out.keyhole = { x: lx, y: ly - 2 };
    }
    if (o.impact != null && o.impact !== false && +o.impact < 1) {   // the clink: 2 drawings of glint
      const big = +o.impact < 0.5, r = big ? 16 : 8; g.save(); g.strokeStyle = line; g.lineWidth = lw * (big ? 1.4 : 1);
      for (const sx of [-1, 1]) { const cx = sx * (w - 6), cy = -h + 2; for (const [dx, dy] of [[1, 0], [0, 1]]) seg(g, cx - dx * r, cy - dy * r, cx + dx * r, cy + dy * r); if (big) for (const [dx, dy] of [[0.7, 0.7], [0.7, -0.7]]) seg(g, cx - dx * r * 0.45, cy - dy * r * 0.45, cx + dx * r * 0.45, cy + dy * r * 0.45); }
      if (big) for (const sx of [-1, 1]) for (const a of [-0.5, 0.1]) { const bx = sx * (w + 8); seg(g, bx, -4 + a * 10, bx + sx * 14, -8 + a * 22); }
      g.restore();
    }
    return out;
  }
  // POPW's vitrine glass (glassCase) call for call; origin = the plinth top centre
  function vitrineGlassDraw(g, o, lw) {
    const w = (o.glassW || 236) / 2, h = o.glassH || 196, d = 14, a = o.glass === true || o.glass == null ? 1 : +o.glass, top = 0;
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
    return { top: { x: 0, y: top - h }, base: { x: 0, y: 0 }, w: 2 * w, h };
  }

  // ------------------------------------------------------------------ W4 the key
  function keyDraw(g, o, lw) {
    g.save(); g.strokeStyle = C.black; g.lineWidth = lw * 0.8;
    poly(g, [[5, -1.9], [27, -1.9], [27, 3.6], [24, 3.6], [24, 1.9], [21, 1.9], [21, 4.2], [18, 4.2], [18, 1.9], [5, 1.9]], TOK.ochre);   // shaft and bit
    g.beginPath(); g.arc(0, 0, 7, 0, TAU); g.moveTo(2.6, 0); g.arc(0, 0, 2.6, 0, TAU, true); g.fillStyle = TOK.ochre; g.fill('evenodd'); g.stroke(); circ(g, 0, 0, 2.6, null);
    faint(g, 0.5, () => { g.strokeStyle = TOK.brassDeep; g.lineWidth = lw * 0.6; g.beginPath(); g.arc(0, 0, 4.8, 0.3, 1.6); g.stroke(); });
    g.restore();
    return { bow: { x: 0, y: 0 }, grip: { x: 0, y: 0 }, tip: { x: 27, y: 0 } };
  }

  // ------------------------------------------------------------------ the guard's step stool (beat D)
  function stoolDraw(g, o, lw) {
    const wood = '#A06E40', woodLt = '#C4915A', woodDk = '#7A5230', T0 = -73, T1 = -67, F1 = -57;   // top face -73..-67 (feet at -70), front edge to -57
    g.strokeStyle = col(o.ink, 'black'); g.lineWidth = lw;
    for (const sx of [-1, 1]) poly(g, [[sx * 28, F1], [sx * 40, F1], [sx * 50, 0], [sx * 36, 0]], wood);   // two splayed legs
    rr(g, -36, -30, 72, 8, 2); g.fillStyle = woodDk; g.fill(); g.stroke();   // the stretcher
    poly(g, [[-47, T0], [47, T0], [50, T1], [-50, T1]], woodLt);   // the top face, a few px deep
    rr(g, -50, T1, 100, F1 - T1, 2); g.fillStyle = wood; g.fill(); g.stroke();   // the slab's front edge
    faint(g, 0.35, () => { g.strokeStyle = woodDk; g.lineWidth = lw * 0.6; seg(g, -40, T1 + 4, -6, T1 + 4); seg(g, 8, T1 + 6, 38, T1 + 6); });   // grain
    return { top: { x: 0, y: -70, w: 100 }, base: { x: 0, y: 0 }, front: { x: 0, y: T1 } };
  }

  // ------------------------------------------------------------------ W5 the deal's cards
  const CARD = { w: 600, h: 300 };
  const CAPTION = { royal: ['ROYAL', 'WEDDING'], inauguration: ['INAUGURATION'], planets: ['PLANETARY', 'ALIGNMENT'] };
  function scallopBorder(g, hw, hh, inset, lw) {   // a scalloped line round a rounded rect, like 'wedding'
    const x0 = -hw + inset, y0 = -hh + inset, W = 2 * (hw - inset), H = 2 * (hh - inset), r = 18, n = 400, P = [];
    const per = 2 * (W + H) - 8 * r + TAU * r;
    const at = u => {   // point and outward normal at perimeter fraction u (clockwise from the top-left corner's end)
      let d = u * per; const sides = [[W - 2 * r, 'top'], [Math.PI / 2 * r, 'c1'], [H - 2 * r, 'right'], [Math.PI / 2 * r, 'c2'], [W - 2 * r, 'bottom'], [Math.PI / 2 * r, 'c3'], [H - 2 * r, 'left'], [Math.PI / 2 * r, 'c0']];
      for (const [l, k] of sides) { if (d <= l) {
        if (k === 'top') return [x0 + r + d, y0, 0, -1]; if (k === 'right') return [x0 + W, y0 + r + d, 1, 0]; if (k === 'bottom') return [x0 + W - r - d, y0 + H, 0, 1]; if (k === 'left') return [x0, y0 + H - r - d, -1, 0];
        const c = { c1: [x0 + W - r, y0 + r, -Math.PI / 2], c2: [x0 + W - r, y0 + H - r, 0], c3: [x0 + r, y0 + H - r, Math.PI / 2], c0: [x0 + r, y0 + r, Math.PI] }[k], a = c[2] + d / r;
        return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, Math.cos(a), Math.sin(a)]; } d -= l; }
      return [x0 + r, y0, 0, -1];
    };
    const bumps = Math.round(per / 26);
    for (let i = 0; i <= n; i++) { const u = i / n, [x, y, nx, ny] = at(u), b = 2.2 * Math.cos(u * bumps * TAU); P.push([x + nx * b, y + ny * b]); }
    faint(g, 0.6, () => { g.lineWidth = lw * 0.7; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.stroke(); });
  }
  function crownPicto(g, cx, cy, k, lw, cap) {   // a pictogram crown: band, terracotta cap, ochre arches, a cross on top
    g.save(); g.translate(cx, cy); g.scale(k, k); g.lineWidth = lw / k; g.strokeStyle = C.black;
    g.beginPath(); g.moveTo(-38, -14); g.bezierCurveTo(-40, -50, 40, -50, 38, -14); g.closePath(); g.fillStyle = cap || C.tomato; g.fill(); g.stroke();   // the cap
    for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(sx * 40, -10); g.bezierCurveTo(sx * 42, -50, sx * 8, -60, 0, -56); g.lineWidth = lw * 2.6 / k; g.strokeStyle = C.black; g.stroke(); g.lineWidth = lw * 1.4 / k; g.strokeStyle = TOK.ochre; g.stroke(); }
    g.strokeStyle = C.black; g.lineWidth = lw / k;
    rr(g, -44, -16, 88, 22, 4); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
    faint(g, 0.6, () => { g.fillStyle = TOK.brass; g.fillRect(-43, -1, 86, 6); });
    [[-28, C.tomato], [0, TOK.forest], [28, C.tomato]].forEach(([x, c]) => circ(g, x, -5, 4.2, c));
    for (const x of [-15, 15]) circ(g, x, -5, 2.4, C.cream);
    circ(g, 0, -62, 7, TOK.ochre); g.lineWidth = lw * 2.4 / k; seg(g, 0, -69, 0, -84); seg(g, -6, -78, 6, -78); g.lineWidth = lw * 1.2 / k; g.strokeStyle = TOK.ochre; seg(g, 0, -70, 0, -83); seg(g, -5, -78, 5, -78);
    g.restore();
  }
  function cardFace(g, kind, o, lw) {
    const hw = CARD.w / 2, hh = CARD.h / 2;
    if (kind === 'back') {
      rr(g, -hw, -hh, CARD.w, CARD.h, 12); g.fillStyle = TOK.forest; g.fill(); g.stroke();
      g.save(); rr(g, -hw + 22, -hh + 22, CARD.w - 44, CARD.h - 44, 8); g.clip(); g.strokeStyle = TOK.ochre; g.lineWidth = lw * 0.9; g.globalAlpha *= 0.75;
      for (let i = -20; i <= 20; i++) { seg(g, i * 34 - 200, -hh, i * 34 + 100, hh); seg(g, i * 34 + 100, -hh, i * 34 - 200, hh); } g.restore();
      g.save(); g.strokeStyle = C.cream; g.lineWidth = lw * 1.2; rr(g, -hw + 22, -hh + 22, CARD.w - 44, CARD.h - 44, 8); g.stroke(); g.lineWidth = lw * 0.7; rr(g, -hw + 30, -hh + 30, CARD.w - 60, CARD.h - 60, 6); g.stroke(); g.restore();
      return { caption: null };
    }
    rr(g, -hw, -hh, CARD.w, CARD.h, 12); g.fillStyle = col(o.colour, 'cream'); g.fill(); g.stroke();
    scallopBorder(g, hw, hh, 16, lw);
    // the pictogram, left; the caption, right
    const px = -hw + 140, py = 6;
    if (kind === 'royal') {
      crownPicto(g, px, py - 32, 1.05, lw);
      g.save(); for (const [stroke, w2] of [[C.black, 3.2], [TOK.ochre, 1.6]]) { g.strokeStyle = stroke; g.lineWidth = lw * w2; for (const dx of [-20, 20]) { g.beginPath(); g.arc(px + dx, py + 50, 30, 0, TAU); g.stroke(); } } g.restore();
    } else if (kind === 'inauguration') {
      // bunting: a sagging string of plain pennants (no flags, seals or emblems)
      const bx0 = px - 100, bx1 = px + 100, by = x => py - 104 + 14 * (1 - ((x - px) / 100) ** 2);
      g.save(); g.lineWidth = lw * 0.8; g.beginPath(); for (let x = bx0; x <= bx1; x += 4) { x === bx0 ? g.moveTo(x, by(x)) : g.lineTo(x, by(x)); } g.stroke(); g.restore();
      const pc = [C.tomato, TOK.ochre, TOK.forest, C.white, C.tomato, TOK.ochre, TOK.forest];
      pc.forEach((c, i) => { const x = bx0 + 14 + i * 28.6, y = by(x); poly(g, [[x - 11, y], [x + 11, y + 1], [x, y + 21]], c); });
      // the lectern: a slanted top on a tapered stand, a plain front panel, a microphone on a short stalk
      poly(g, [[px - 52, py - 14], [px + 52, py - 14], [px + 42, py + 2], [px - 42, py + 2]], TOK.ochre);
      poly(g, [[px - 36, py + 2], [px + 36, py + 2], [px + 30, py + 104], [px - 30, py + 104]], TOK.forest);
      rr(g, px - 46, py + 104, 92, 10, 3); g.fillStyle = TOK.forest; g.fill(); g.stroke();
      faint(g, 0.55, () => { g.strokeStyle = C.cream; g.lineWidth = lw * 0.9; rr(g, px - 20, py + 22, 40, 60, 4); g.stroke(); });
      g.save(); g.lineWidth = lw * 1.6; g.beginPath(); g.moveTo(px + 22, py - 14); g.quadraticCurveTo(px + 26, py - 30, px + 14, py - 38); g.stroke(); g.restore();
      g.save(); g.translate(px + 11, py - 41); g.rotate(-0.9); rr(g, -5, -9, 10, 16, 5); g.fillStyle = C.black; g.fill(); g.restore();
    } else if (kind === 'planets') {
      g.save(); g.lineWidth = lw * 0.9; g.globalAlpha *= 0.8; seg(g, px - 108, py, px + 108, py); g.restore();
      faint(g, 0.45, () => { for (const [sx, sy2] of [[-96, -74], [-34, -92], [52, -84], [98, -44], [-88, 66], [16, 88], [90, 72]]) circ(g, px + sx, py + sy2, 2.2, C.black, false); });
      const P = [[-78, 16, C.tomato], [-26, 22, C.olive], [28, 15, C.sky], [80, 19, TOK.forest]];
      P.forEach(([dx, r, c], i) => {
        const x = px + dx;
        if (i === 2) { g.save(); g.lineWidth = lw * 2.4; g.strokeStyle = C.black; g.beginPath(); g.ellipse(x, py, r * 1.75, r * 0.5, -0.22, Math.PI, TAU); g.stroke(); g.lineWidth = lw * 1.1; g.strokeStyle = TOK.ochre; g.stroke(); g.restore(); }
        circ(g, x, py, r, c);
        faint(g, 0.25, () => { g.fillStyle = C.white; g.beginPath(); g.arc(x - r * 0.3, py - r * 0.3, r * 0.42, 0, TAU); g.fill(); });
        if (i === 2) { g.save(); g.lineWidth = lw * 2.4; g.strokeStyle = C.black; g.beginPath(); g.ellipse(x, py, r * 1.75, r * 0.5, -0.22, 0, Math.PI); g.stroke(); g.lineWidth = lw * 1.1; g.strokeStyle = TOK.ochre; g.stroke(); g.restore(); }
      });
    }
    // the caption: Lato Black caps, 44 px at s 1 (shrunk only to fit), centred in the right part
    const lines = CAPTION[kind] || [], cx = (-hw + 260 + hw - 34) / 2, maxW = 2 * hw - 294;
    g.save(); g.fillStyle = C.black; g.textAlign = 'center'; g.textBaseline = 'middle';
    let size = 44; const setF = () => { g.font = `900 ${size}px "Lato", Arial, sans-serif`; if ('letterSpacing' in g) g.letterSpacing = (size * 0.03).toFixed(2) + 'px'; };
    setF(); const widest = Math.max(...lines.map(l => g.measureText(l).width)); if (widest > maxW) { size = Math.floor(44 * maxW / widest); setF(); }
    const lh = size * 1.12, y0 = -(lines.length - 1) * lh / 2;
    lines.forEach((l, i) => g.fillText(l, cx, y0 + i * lh + size * 0.04));
    if ('letterSpacing' in g) g.letterSpacing = '0px';
    g.restore();
    return { caption: { x: cx - maxW / 2, y: y0 - size * 0.6, w: maxW, h: lh * lines.length, size } };
  }
  function card(g, x, y, s, o) {
    o = o || {}; const p = o.pose, kind = ['royal', 'inauguration', 'planets', 'back'].includes(o.kind) ? o.kind : 'royal';
    const o2 = p ? Object.assign({}, o, { rot: (o.rot || 0) + (p.rot || 0) }) : o;
    return prop(g, x, y, s, o2, (g2, o3, lw) => {
      g2.save(); if (p && (p.sx != null || p.sy != null)) g2.scale(p.sx == null ? 1 : p.sx, p.sy == null ? 1 : p.sy); if (p && p.skew) g2.transform(1, p.skew, 0, 1, 0, 0);
      g2.strokeStyle = C.black; g2.lineWidth = lw;
      const ex = cardFace(g2, kind, o3, lw); g2.restore();
      return Object.assign({ centre: { x: 0, y: 0 }, w: CARD.w, h: CARD.h }, ex.caption ? { caption: ex.caption } : {});
    });
  }

  // ------------------------------------------------------------------ W6 the crown jewels
  function jewelsDraw(g, o, lw) {
    g.strokeStyle = C.black; g.lineWidth = lw;
    if (o.cushion) { const ch = (POPW.EP01 && POPW.EP01.CUSHION_H) || 24; POPW.velvetCushion(g, 0, ch, 1, { lw }); }
    // the orb, left
    const ox = -58, oy = -32, orr = 28;
    circ(g, ox, oy, orr, TOK.ochre);
    g.save(); g.beginPath(); g.arc(ox, oy, orr, 0, TAU); g.clip(); g.fillStyle = TOK.brass; g.globalAlpha *= 0.55; g.beginPath(); g.arc(ox + 10, oy + 12, orr, 0, TAU); g.fill(); g.restore();
    g.save(); g.lineWidth = lw * 2.6; seg(g, ox - orr + 2, oy + 2, ox + orr - 2, oy + 2); g.lineWidth = lw * 1.2; g.strokeStyle = TOK.brass; seg(g, ox - orr + 3, oy + 2, ox + orr - 3, oy + 2); g.restore();
    g.save(); g.lineWidth = lw * 2.6; g.beginPath(); g.arc(ox, oy + 2, orr - 2, Math.PI, TAU); g.stroke(); g.restore();
    circ(g, ox, oy + 2, 4.2, C.tomato); circ(g, ox - 16, oy + 2, 2.4, C.cream); circ(g, ox + 16, oy + 2, 2.4, C.cream);
    g.save(); g.lineWidth = lw * 3; seg(g, ox, oy - orr, ox, oy - orr - 22); seg(g, ox - 8, oy - orr - 14, ox + 8, oy - orr - 14); g.lineWidth = lw * 1.5; g.strokeStyle = TOK.ochre; seg(g, ox, oy - orr - 1, ox, oy - orr - 21); seg(g, ox - 7, oy - orr - 14, ox + 7, oy - orr - 14); g.restore();
    faint(g, 0.3, () => { g.fillStyle = C.white; g.beginPath(); g.arc(ox - 9, oy - 10, 7, 0, TAU); g.fill(); });
    // the crown, right of centre
    crownPicto(g, 30, -2, 1.0, lw, TOK.terracottaDeep);
    // the sceptre, lying across the front of the cushion
    g.save(); g.translate(-100, 12); g.rotate(-0.035);
    rr(g, 0, -4, 168, 8, 4); g.fillStyle = TOK.brass; g.fill(); g.stroke();
    for (const bx of [30, 100]) { rr(g, bx, -6, 10, 12, 2); g.fillStyle = TOK.ochre; g.fill(); g.stroke(); }
    circ(g, -2, 0, 6, TOK.ochre);
    poly(g, [[166, -9], [180, 0], [166, 9]], TOK.ochre); circ(g, 186, 0, 9, TOK.ochre); circ(g, 186, 0, 3.6, C.tomato);
    g.lineWidth = lw * 2.4; seg(g, 195, 0, 208, 0); seg(g, 202, -6, 202, 6); g.lineWidth = lw * 1.2; g.strokeStyle = TOK.ochre; seg(g, 196, 0, 207, 0); seg(g, 202, -5, 202, 5);
    g.restore();
    return { top: { x: 30, y: -86 }, crown: { x: 30, y: -40 }, orb: { x: ox, y: oy }, sceptre: { x: -2, y: 9 } };
  }
  function jewelsInCase(g, res, o) {
    o = o || {}; const a = res && res.anchors, v = a && a.vitrines && a.vitrines.find(q => q.item === 'shoes'); if (!v) return null;
    const ex = (a.shoeSpot && a.shoeSpot.scale) || 1, lw = o.lw != null ? o.lw : 2.75;
    const jewels = prop(g, v.x, v.y, ex, { lw }, (g2, o2, l) => jewelsDraw(g2, {}, l));
    const glass = prop(g, v.x, v.top, ex, { lw }, (g2, o2, l) => vitrineGlassDraw(g2, o, l));
    return { jewels, glass };
  }

  POPW.shorts = {
    TOK, WIN, CARD,
    form, windowOpen, clearDish,
    glassHood: (g, x, y, s, o) => prop(g, x, y, s, o, (g2, o2, lw) => glassHoodDraw(g2, o2, lw)),
    vitrineGlass: (g, x, y, s, o) => prop(g, x, y, s, Object.assign({ lw: 2.75 }, o), (g2, o2, lw) => vitrineGlassDraw(g2, o2, lw)),
    key: (g, x, y, s, o) => prop(g, x, y, s, o, (g2, o2, lw) => keyDraw(g2, o2, lw)),
    stool: (g, x, y, s, o) => prop(g, x, y, s, Object.assign({ lw: 2.75 }, o), (g2, o2, lw) => stoolDraw(g2, o2, lw)),
    card,
    crownJewels: (g, x, y, s, o) => prop(g, x, y, s, o, (g2, o2, lw) => jewelsDraw(g2, o2, lw)),
    jewelsInCase,
  };
})(typeof window !== 'undefined' ? window : globalThis);
