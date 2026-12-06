/*!
 * world.js — POPW.short03: the four sets and their props for Brain Dose Short 03, "Why Eye Contact Makes Your Mind Go
 * Blank" (standalone, 9:16, 1080 x 1920, 24 fps, drawings on 2s). Owner: Short 03 sets.
 *
 * LOAD after pop_world.js and bd_research.js:
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../../../kit/bd_research.js"></script>
 *   <script src="../kit/world.js"></script>
 *   await BDR.fonts();          // Lato, for "?" on the cards, the source cards, the tags and the term board
 * ADDS ONE KEY to POPW, POPW.short03. Nothing in POPW or BDR is replaced, wrapped or patched, and the palette is never
 * switched, so every existing call draws exactly as before (proof: short03/kit/world_sheet/proof_*: 0 px).
 *
 * CONVENTIONS
 *   Frame px of a 1080 x 1920 frame, camera at rest (the page applies pushes as a g transform). Line weight passes
 *   through: opts.lw (output px) defaults to 2.75 everywhere. Deterministic: no Math.random, no clock; motion only from
 *   opts.t (seconds) and state params, stepped on 2s (drawing d = floor(t * 12)).
 *   SETS  POPW.short03.<set>(g, opts) -> {name, bg, ink, anchors, front(g?), ...}: draws the field and the back layer;
 *         draw the cast, then res.front() for what stands in front of them. opts: x, y, scale (default 0, 0, 1), lw,
 *         field (fill colour; a token name or hex), ink (line colour, default cream line #F6EEDC), fill:false (lines
 *         only, no field), clip:false, wobble (pen bow, default 1). Sets are cream line art filled with the field so
 *         they occlude. Rects in anchors are {x, y, w, h} with x, y = TOP-LEFT; points are {x, y}.
 *   PROPS POPW.short03.<prop>(g, x, y, s = 1, opts) -> anchors in output px. opts: rot (rad), lw (default 2.75), t.
 *         Props are flat fills with an ink #1B1820 line.
 *   Colours (POPW.short03.TOK, fixed hexes, the editorial palette whatever POPW.palette is): fields plum #7B5E8C
 *   (conversation, pupil wall), slate #5F7FA0 (examiner), forest #23432F (office); line #F6EEDC; brass ochre #D8A84E;
 *   cards cream #F3E6C8; bubble paper #FAF6EC. Never #F8CC00 (any colour that resolves to it throws), no lavender, no
 *   salmon, no #86CFEA. Wordless: the only glyph on a prop is "?" on the question cards; the only words are the
 *   script's (source cards, tags, the GAZE AVERSION board).
 *
 * THE FOUR SETS
 *   conversation(g, {framing: 'two' | 'ecu', t})
 *     'ecu'  (0-7.5 s): the plain field, nothing else. anchors.eyes {L {x 275, y 820}, R {x 805, y 820}, r 230} (Cast's
 *            ecuEyes defaults), textAbove {540, 420}, textBelow {540, 1300} (room for "17 x 19": above 500 / below 1160).
 *     'two'  (the waist-up two-shot): sparse, a hanging lamp on the right (x 944, shade y 592-668) and a window behind
 *            Sam's back, lower left (x -30..196, y 772-1500, one flat cloud), a low wall rail (y 1360-1376). Kept empty
 *            of lines: the bubble zone x 160-720 / y 300-640, the lost-bubble strip x 0-220 / y 400-720, Sam's head zone
 *            x 250-470 and the partner's x 600-850 above y 1000. anchors: bubble {x 430, y 480, w 380, h 250} (centre),
 *            bubbleLost {x 90, y 560, rot -8 deg}, sam {x 330, y 1500} / partner {x 750, y 1500} (hips, Cast's marks),
 *            lamp, window (rect), keepClear [rects].
 *   pupilWall(g, {t})   plum; the horizon y 1250, full width; a thin brick wall x 300-820, y 1050-1250 (a coping course
 *            on top, six courses of outline bricks, one brick out of true), field-filled. Nothing above it.
 *            Layers: res (field + horizon) -> Cast's pupils -> res.front(g) (the wall). fill:false keeps what is under it.
 *            anchors: wallTop 1050, wallX0 300, wallX1 820, horizonY 1250, hideY 1050 (numbers, output px),
 *            left {300, 1050}, right {820, 1050}, peek [{450, 1050}, {668, 1050}], eye {540, 520} (the giant eye).
 *   examiner(g, {t})    slate; a window with half-down blinds (top right, x 746-986, y 300-640), a door frame behind Sam
 *            (x 30-200), two simple chairs (back layer). front() = the side-on table: top edge y 1230, x 120-960, a 24 px
 *            field-filled slab, two legs past the frame. Keeps x 60-700 / y 240-420 clear (source card [1] + tag).
 *            anchors: seats [{x 300, y 1330, facing 1} (Sam), {x 800, y 1330, facing -1} (the examiner)] (seat tops),
 *            table {x 120, y 1230, w 840, h 24}, piles {todo {900, 1228}, done {560, 1228}}, source {60, 252},
 *            tag {60, 372} (BDR.tag's y is its middle).
 *   office(g, {t, drawers: [16 x 0-1], rattle, inN, outN, hatch})   forest; inside Sam's head, a metaphor (no anatomy).
 *            A ceiling line y 340 with the hatch x 300-780, y 280-340 (dark shaft; opts.hatch {x0, x1, y0, y1} moves it
 *            and the ceiling line follows its y1); four filing cabinets x 80-1000,
 *            y 620-1180 (220 wide, 4 drawers each at a 140 px pitch: fronts 204 x 130, an ochre brass handle, a blank label
 *            slot); the floor line y 1180 and three floor seams to y 1500. drawers[i], i = cabinet * 4 + drawer (cabinets
 *            left to right, drawers top to bottom): 0 shut .. 1 pulled out (the front comes 120 px toward camera: it drops
 *            and grows, and the open top shows a row of cream card tops); or drawers: (c, d) => u.
 *            rattle: px of seeded jitter per drawing (with t), for the looming eyes. front() = the long low sorting table
 *            (top y 1380, x 160-760, legs to y 1500) with the in tray (x 260, terracotta, inN cards) and the out tray
 *            (x 640, slate, outN cards). res.hatchFront(g): covers everything above the ceiling line except the shaft,
 *            then redraws the lip: draw it after the eyes so they withdraw behind it (and before any label up there).
 *            Keeps x 60-700 / y 240-420 clear of everything but the hatch (the hatch spec overlaps it at x 300-700,
 *            y 280-340; resolved by the director's camera, which frames the set 150 px lower). anchors: cabinets [rects], drawers [{i, c, d, x, y (front centre), w, h, handle, pick}],
 *            eyes {x 80, y 620, w 920, h 560, cx, cy} (the bank the eyes cover; TOP-LEFT + centre), floorY 1180,
 *            table {x 160, y 1380, w 600}, trays {in {x, y, drop}, out {...}}, hatch (rect), board {510, 470},
 *            workers [{x, y}] (floor marks: at the cabinets and behind the table), source {60, 252}, tag {60, 372},
 *            sourceAlt {60, 366} / tagAlt {60, 470} (under the ceiling line, clear of the hatch, for an unshifted frame;
 *            the director frames the office 150 px lower and uses source / tag), ceilingY 340.
 *
 * PROPS
 *   speechBubble(g, x, y, w, h, {tail: [x, y], rot, squash: [sx, sy], lw, hold: [x, y], gripAngle, fill, ink})
 *            x, y = centre (Sam's: 380 x 250 at (430, 480); lost at (90, 560), rot -8 deg). A pillowy rounded bubble,
 *            paper #FAF6EC, ink line; tail = the tip in output px (stays put under squash/rot; default down-left).
 *            hold: [x, y] places it so its grip lands there (Cast's retrieve pose: pass info.handF); the grip is a point on
 *            the rim at gripAngle deg (default 14: the right side, a little low). squash scales about the centre.
 *            -> {centre, box {x, y, w, h, cx, cy, rot} (the inner text box: draw the contents in it), tail, tailBase,
 *                grip, rim {left, right, top, bottom}}
 *   questionCard(g, x, y, s, {level 0-4, rot, turn 0-1})  centre origin, 300 x 210, cream, ink marks only: 0 = one rule +
 *            one "?"; 1 = 2 rules + 1 "?"; 2 = 4 rules + small marks + 2 "?"; 3 = 6 rules + denser marks + 3 "?";
 *            4 = 9 tight rules + dense scribble + 5 "?". No letters, numbers, scores or ticks. turn foreshortens it
 *            about its vertical axis (0 face-on .. 1 edge-on). Rules break round each "?" and no mark touches one.
 *            -> {centre, grip (bottom edge), top, w, h}
 *   stack(g, x, y, s, {n 0-6, seed})  the cards lying flat on the table, seen edge-on (cream blocks 6 px each, an
 *            ink edge round each, seeded offsets);
 *            origin = the table top under the pile's centre. -> {top (where the next card lands), n}
 *   gazeScreen(g, x, y, s, {t, select: {direct 0-1, averted 0-1}})  centre origin, 820 x 1060 at s 1 (body 820 x 920 +
 *            the stand); a plain monitor, no brand. TOP panel = DIRECT gaze (the eyes look straight out), BOTTOM = AVERTED
 *            (the same face, the eyes look aside); each: a pictogram face (left 40%) and the same dense word-task card
 *            (right 60%: 8 rows of wordless "words" = rule segments, 3 "?"). select draws an ink loop round one word
 *            (row 4 word 2 on top, row 5 word 2 below) over 3 drawings (u .01-.33, .34-.66, .67-1).
 *            -> {topEyes {x, y, w}, bottomEyes, cardTop (rect), cardBottom, panelTop, panelBottom (rects),
 *                loopTop {x, y, w} (the circled word's centre and the loop's width), loopBottom}
 *   wordCard(g, x, y, s, {rot, lines 2-3})  centre origin, 70 x 50, cream, ruled lines only. -> {centre, top, w, h}
 *   tray(g, x, y, s, {n 0-12, colour})  a desk letter tray, 170 wide, origin = bottom centre on the table top.
 *            -> {drop (where a card goes in), top (the pile's top), front}
 *   gazeBoard(g, {t, x 510, y 470, cordY 340, cords [x0, x1], lw})  the term "GAZE AVERSION:" (Lato Black 64, caps)
 *            over "looking away" (Lato Bold 52, as written) on a cream board with an ink edge, forest type, hung on two
 *            cream cords from the hatch lip (cords default to inside the hatch: x0 + 36 .. x1 - 36, or the board's
 *            edges less 34, whichever is narrower). About 660 x 182; inside x 90-930, y 380-570. t = s since the cue: nothing before 0, then a
 *            3-drawing swing-in-and-settle (rot 7, -3, 1 deg; drop 24 px on the first), at rest from drawing 3;
 *            t null = at rest. -> {x, y, w, h (board rect), lines [{x, y}] (baselines' centres)}
 *   cup(g, x, y, s, {colour, steam, t})  a plain mug on a saucer, origin = the saucer's base (spare, for a table beat).
 *
 * TYPE (BDR's own look; needs bd_research.js)
 *   sourceCard(g, n, x, y, {t, align, pulse})  BDR.sourceCard with the script's text exactly:
 *            [1] Glenberg, Schroeder & Robertson (1998), Memory & Cognition / [2] Kajimura & Nomura (2016), Cognition.
 *            Title-safe at (60, 252). -> its box.
 *   tag(g, 'reconstruction' | 'metaphor', x, y, {t, colour, kind})  BDR.tag, outline (the "not real" device), cream:
 *            ILLUSTRATIVE RECONSTRUCTION / CONCEPTUAL METAPHOR. y = the tag's middle. -> its box.
 *   TEXT {reconstruction, metaphor, term: ['GAZE AVERSION:', 'looking away'], sources {1, 2}}
 *   SAFE {x0 60, x1 950, y0 240, y1 1500, railX 950, railY 1000}   guides(g, {alpha})  the sheet-07 safe areas
 *            (chrome bands, text-safe box, the button rail), for sheets and probes only.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW) throw new Error('short03/kit/world.js: load pop_world.js first');
  if (POPW.short03) return;
  const TAU = Math.PI * 2, FW = 1080, FH = 1920, DEG = Math.PI / 180;

  // ------------------------------------------------------------------ tokens
  const TOK = Object.freeze({
    plum: '#7B5E8C', slate: '#5F7FA0', forest: '#23432F', ochre: '#D8A84E', cream: '#F3E6C8', line: '#F6EEDC',
    paper: '#FAF6EC', ink: '#1B1820', terracotta: '#C4553D', burnt: '#D9783F', moss: '#8A8A45', rose: '#D9957F',
    blush: '#E8C2B4', soft: '#6B6470', screen: '#2F3B48', panel: '#3E4D5E', stand: '#2A2630',
  });
  const FIELD = { conversation: 'plum', pupilWall: 'plum', examiner: 'slate', office: 'forest' };
  const BANNED = /^#?f8cc00$/i;
  function col(c, d) {
    if (c == null || c === true) c = d;
    const v = (typeof c === 'string' && TOK[c]) ? TOK[c] : POPW.col(c);
    if (typeof v === 'string' && BANNED.test(v)) throw new Error('POPW.short03: #F8CC00 is reserved for the Episode 01 shoes');
    return v;
  }
  function mix(a, b, t) {
    const p = h => { const s = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
    const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('');
  }
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);                 // drawing index, on 2s at 24 fps
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const hash = (a, b) => { let h = Math.imul((a | 0) ^ 0x45d9f3b, 0x27d4eb2d) ^ Math.imul((b | 0) + 0x165667b1, 0x85ebca6b); return (h ^ (h >>> 15)) | 0; };
  const SANS = '"Lato", "Inter", Arial, sans-serif';

  // ------------------------------------------------------------------ helpers (local copies of POPW's own conventions)
  // the pen: straight lines bow very slightly, seeded (as POPW's place pen), so the line work feels drawn but stays put
  function mkPen(g, seed, wob) {
    const r = POPW.rng(seed), w = wob == null ? 1 : wob;
    const P = {
      to(x1, y1, x2, y2) {
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, b = (r() - 0.5) * 2 * Math.min(L * 0.006, 2.4) * w;
        g.quadraticCurveTo((x1 + x2) / 2 - dy / L * b, (y1 + y2) / 2 + dx / L * b, x2, y2);
      },
      line(x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); P.to(x1, y1, x2, y2); g.stroke(); },
      poly(pts, close, fill) {
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) P.to(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
        if (close) { const l = pts[pts.length - 1]; P.to(l[0], l[1], pts[0][0], pts[0][1]); g.closePath(); }
        if (fill) { g.fillStyle = fill; g.fill(); }
        g.stroke();
      },
      rect(x, y, w2, h, fill) { P.poly([[x, y], [x + w2, y], [x + w2, y + h], [x, y + h]], true, fill); },
    };
    return P;
  }
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  // props: translate, rotate, scale; anchors come back in output px (w, h scaled)
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw != null ? o.lw : 2.75) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'ink');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) / DEG).scale(s, s);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); if (p.w != null) r.w = p.w * s; if (p.h != null) r.h = p.h * s; return r; });
  }
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const faint = (g, a, fn) => { g.save(); g.globalAlpha *= a; fn(); g.restore(); };
  function qmark(g, x, y, size, c) {   // "?" in Lato Black, centred on (x, y)
    g.save(); g.font = `900 ${size}px ${SANS}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c || TOK.ink;
    if ('letterSpacing' in g) g.letterSpacing = '0px';
    g.fillText('?', x, y + size * 0.04); g.restore();
  }
  // a flat cloud: union of circles, stroked at 2x then filled with the field (POPW's blob technique)
  function puff(g, circles, ink, lw, fill) {
    const path = () => { g.beginPath(); for (const c of circles) { g.moveTo(c[0] + c[2], c[1]); g.arc(c[0], c[1], c[2], 0, TAU); } };
    g.save(); g.strokeStyle = ink; g.lineWidth = lw * 2; path(); g.stroke(); g.fillStyle = fill; path(); g.fill(); g.restore();
  }

  // ------------------------------------------------------------------ the set framework
  function makeSet(name, def) {
    return function (g, opts) {
      const o = Object.assign({}, opts || {});
      const k = o.scale || 1, x = o.x || 0, y = o.y || 0;
      const lwOut = o.lw != null ? o.lw : 2.75 * k;
      const bg = col(o.field != null ? o.field : o.bg, FIELD[name]), ink = col(o.ink, 'line');
      const F = { name, k, lw: lwOut / k, bg, ink, deep: mix(bg, TOK.ink, 0.32), t: o.t || 0, seed: (o.seed || 0) * 7919 };
      const enter = gg => {
        gg.save(); gg.translate(x, y); gg.scale(k, k);
        if (o.clip !== false) { gg.beginPath(); gg.rect(0, 0, FW, FH); gg.clip(); }
        gg.lineCap = 'round'; gg.lineJoin = 'round'; gg.lineWidth = F.lw; gg.strokeStyle = ink;
      };
      enter(g);
      if (o.fill !== false) { g.fillStyle = bg; g.fillRect(0, 0, FW, FH); }
      const A = def.back(g, o, F, mkPen(g, 303 + F.seed + name.length * 17, o.wobble)) || {};
      g.restore();
      const xf = p => { const q = Object.assign({}, p); q.x = x + p.x * k; q.y = y + p.y * k; if (q.w != null) q.w *= k; if (q.h != null) q.h *= k; if (q.r != null) q.r *= k; if (q.cx != null) q.cx = x + p.cx * k; if (q.cy != null) q.cy = y + p.cy * k; return q; };
      const res = { name, bg, ink, anchors: mapA(A.anchors || {}, xf), hasFront: !!def.front };
      for (const key in (A.ys || {})) res.anchors[key] = y + A.ys[key] * k;
      for (const key in (A.xs || {})) res.anchors[key] = x + A.xs[key] * k;
      res.front = function (g2) {
        if (!def.front) return; const gg = g2 || g;
        enter(gg); def.front(gg, o, F, mkPen(gg, 404 + F.seed + name.length * 17, o.wobble), A); gg.restore();
      };
      for (const key in (def.layers || {})) res[key] = function (g2) {
        const gg = g2 || g; enter(gg); def.layers[key](gg, o, F, mkPen(gg, 505 + F.seed + key.length * 17, o.wobble), A); gg.restore();
      };
      return res;
    };
  }

  // ================================================================== 1. CONVERSATION
  const CONV = {
    bubble: { x: 430, y: 480, w: 380, h: 250 }, bubbleLost: { x: 90, y: 560, rot: -8 * DEG },
    sam: { x: 330, y: 1500 }, partner: { x: 750, y: 1500 },
    lamp: { x: 944, cordTo: 592, shadeTo: 668 }, window: { x: -30, y: 772, w: 226, h: 728 }, rail: 1360,
    keepClear: [{ x: 160, y: 300, w: 560, h: 340 }, { x: 0, y: 400, w: 220, h: 320 }, { x: 250, y: 700, w: 220, h: 300 }, { x: 600, y: 700, w: 250, h: 300 }],
    ecuEyes: { L: { x: 275, y: 820 }, R: { x: 805, y: 820 }, r: 230 },
  };
  function conversationBack(g, o, F, P) {
    if (o.framing === 'ecu') {
      return { anchors: { eyes: { L: Object.assign({}, CONV.ecuEyes.L), R: Object.assign({}, CONV.ecuEyes.R), r: CONV.ecuEyes.r }, textAbove: { x: 540, y: 420 }, textBelow: { x: 540, y: 1300 } } };
    }
    const W = CONV.window, L = CONV.lamp;
    // the low wall rail (behind both bodies; seen between them and at the edges)
    P.line(-20, CONV.rail, FW + 20, CONV.rail); P.line(-20, CONV.rail + 16, FW + 20, CONV.rail + 16);
    // the window behind Sam's back: frame, inner frame, transom, sill, one flat cloud in the upper pane
    P.rect(W.x, W.y, W.w, W.h, F.bg);
    P.rect(W.x + 18, W.y + 18, W.w - 36, W.h - 36);
    P.line(W.x + 18, W.y + 310, W.x + W.w - 18, W.y + 310);
    P.line(W.x + 18 + (W.w - 36) / 2 + 14, W.y + 310, W.x + 18 + (W.w - 36) / 2 + 14, W.y + W.h - 18);
    P.line(W.x - 12, W.y + W.h + 2, W.x + W.w + 22, W.y + W.h + 2);
    g.save(); g.beginPath(); g.rect(W.x + 18, W.y + 18, W.w - 36, 292); g.clip();
    puff(g, [[104, 942, 34], [72, 956, 24], [138, 954, 26], [118, 924, 22]], F.ink, F.lw, F.bg);
    g.restore();
    // the hanging lamp, right, clear of the partner's head
    P.line(L.x, -20, L.x, L.cordTo);
    P.poly([[L.x - 20, L.cordTo], [L.x + 20, L.cordTo], [L.x + 70, L.shadeTo], [L.x - 70, L.shadeTo]], true, F.bg);
    g.beginPath(); g.arc(L.x, L.shadeTo, 17, 0, Math.PI); g.stroke();
    return {
      anchors: {
        bubble: Object.assign({}, CONV.bubble), bubbleLost: Object.assign({}, CONV.bubbleLost), sam: Object.assign({}, CONV.sam), partner: Object.assign({}, CONV.partner),
        lamp: { x: L.x, y: L.shadeTo }, window: Object.assign({}, W), keepClear: CONV.keepClear.map(r => Object.assign({}, r)),
      },
    };
  }

  // ================================================================== 2. PUPIL WALL (the surreal escape)
  const PWALL = { x0: 300, x1: 820, top: 1050, base: 1250, horizon: 1250, cap: 24, courses: 6, brick: 65, peek: [450, 668], eye: { x: 540, y: 520 } };
  function pupilWallBack(g, o, F, P) {
    P.line(-20, PWALL.horizon, FW + 20, PWALL.horizon);
    const A = PWALL;
    return {
      ys: { wallTop: A.top, hideY: A.top, horizonY: A.horizon }, xs: { wallX0: A.x0, wallX1: A.x1 },
      anchors: { left: { x: A.x0, y: A.top }, right: { x: A.x1, y: A.top }, peek: A.peek.map(px => ({ x: px, y: A.top })), eye: Object.assign({}, A.eye), base: { x: (A.x0 + A.x1) / 2, y: A.base } },
    };
  }
  function pupilWallFront(g, o, F, P) {
    const A = PWALL, ch = (A.base - A.top - A.cap) / A.courses, inset = 3.2, rad = 3;
    // the wall's body: one field-filled block so nothing shows through the mortar
    g.fillStyle = F.bg; g.fillRect(A.x0, A.top + A.cap, A.x1 - A.x0, A.base - A.top - A.cap);
    // bricks, outline only, staggered a half brick per course; one brick out of true (course 1, the 5th)
    let odd = null;
    for (let c = 0; c < A.courses; c++) {
      const y0 = A.top + A.cap + c * ch, off = c % 2 ? -A.brick / 2 : 0;
      for (let i = -1, n = 0; ; i++) {
        let bx0 = A.x0 + off + i * A.brick, bx1 = bx0 + A.brick;
        if (bx0 >= A.x1) break;
        bx0 = Math.max(A.x0, bx0); bx1 = Math.min(A.x1, bx1); if (bx1 - bx0 < 8) continue;
        if (c === 1 && n === 4) { odd = [bx0, y0, bx1 - bx0, ch]; n++; continue; }
        g.beginPath(); g.roundRect(bx0 + inset, y0 + inset, bx1 - bx0 - inset * 2, ch - inset * 2, rad); g.stroke(); n++;
      }
    }
    // the coping course on top: a slab overhanging 10 px each side
    P.rect(A.x0 - 10, A.top, A.x1 - A.x0 + 20, A.cap, F.bg);
    // the wall's own edges and its foot on the horizon
    P.line(A.x0, A.top + A.cap, A.x0, A.base); P.line(A.x1, A.top + A.cap, A.x1, A.base);
    if (odd) {   // nudged out of the course: turned 5 deg, standing proud of its neighbours
      const [bx, by, bw, bh] = odd; g.save(); g.translate(bx + bw / 2 + 3, by + bh / 2 - 2); g.rotate(-5 * DEG);
      g.fillStyle = F.bg; g.beginPath(); g.roundRect(-bw / 2 + inset - 2, -bh / 2 + inset - 1, bw - inset * 2 + 4, bh - inset * 2 + 2, rad); g.fill(); g.stroke(); g.restore();
    }
  }

  // ================================================================== 3. EXAMINER
  const EXAM = {
    table: { x0: 120, x1: 960, top: 1230, th: 24, legs: [146, 910], legW: 24 },
    seats: [{ x: 300, y: 1330, facing: 1 }, { x: 800, y: 1330, facing: -1 }],
    piles: { todo: { x: 900, y: 1228 }, done: { x: 560, y: 1228 } },
    window: { x: 746, y: 300, w: 240, h: 340 }, door: { x: 30, y: 560, w: 170 },
  };
  function chair(g, P, s, F) {   // a simple side-on chair; seat top at s.y, the back on the side away from facing
    const f = s.facing || 1, hw = 72, bx = s.x - f * (hw - 8), fx = s.x + f * (hw - 12), rk = -f * 14;
    P.line(bx, s.y + 14, bx, FH + 40);   // back leg
    P.line(fx, s.y + 14, fx, FH + 40);   // front leg
    P.line(Math.min(bx, fx), s.y + 190, Math.max(bx, fx), s.y + 190);   // stretcher
    P.poly([[bx - 7, s.y], [bx + 7, s.y], [bx + 7 + rk, s.y - 300], [bx - 7 + rk, s.y - 300]], true, F.bg);   // the back post, raked
    P.poly([[bx - 13 + rk * 0.62, s.y - 186], [bx + 13 + rk * 0.62, s.y - 186], [bx + 13 + rk * 0.97, s.y - 292], [bx - 13 + rk * 0.97, s.y - 292]], true, F.bg);   // the backrest, edge-on
    P.rect(s.x - hw, s.y, hw * 2, 14, F.bg);   // the seat
  }
  function examinerBack(g, o, F, P) {
    const Wn = EXAM.window, Dr = EXAM.door;
    // the door frame behind Sam's back
    P.line(Dr.x, FH + 40, Dr.x, Dr.y); P.line(Dr.x, Dr.y, Dr.x + Dr.w, Dr.y); P.line(Dr.x + Dr.w, Dr.y, Dr.x + Dr.w, FH + 40);
    P.line(Dr.x + 16, FH + 40, Dr.x + 16, Dr.y + 16); P.line(Dr.x + 16, Dr.y + 16, Dr.x + Dr.w - 16, Dr.y + 16); P.line(Dr.x + Dr.w - 16, Dr.y + 16, Dr.x + Dr.w - 16, FH + 40);
    g.beginPath(); g.arc(Dr.x + Dr.w - 40, 1160, 8, 0, TAU); g.stroke();
    // the window, top right, blinds half down
    P.rect(Wn.x, Wn.y, Wn.w, Wn.h, F.bg); P.rect(Wn.x + 16, Wn.y + 16, Wn.w - 32, Wn.h - 32);
    P.line(Wn.x - 14, Wn.y + Wn.h + 6, Wn.x + Wn.w + 14, Wn.y + Wn.h + 6);
    for (let yy = Wn.y + 40; yy <= Wn.y + 176; yy += 24) P.line(Wn.x + 24, yy, Wn.x + Wn.w - 24, yy);
    P.rect(Wn.x + 20, Wn.y + 190, Wn.w - 40, 12, F.bg);
    P.line(Wn.x + Wn.w - 44, Wn.y + 24, Wn.x + Wn.w - 44, Wn.y + 250); g.beginPath(); g.arc(Wn.x + Wn.w - 44, Wn.y + 258, 7, 0, TAU); g.stroke();
    // the two chairs (seat tops = the director's seat anchors)
    for (const s of EXAM.seats) chair(g, P, s, F);
    const T = EXAM.table;
    return {
      anchors: {
        seats: EXAM.seats.map(s => Object.assign({}, s)), table: { x: T.x0, y: T.top, w: T.x1 - T.x0, h: T.th },
        piles: { todo: Object.assign({}, EXAM.piles.todo), done: Object.assign({}, EXAM.piles.done) },
        source: { x: 60, y: 252 }, tag: { x: 60, y: 372 }, window: Object.assign({}, Wn),
      },
    };
  }
  function examinerFront(g, o, F, P) {
    const T = EXAM.table;
    for (const lx of T.legs) P.rect(lx, T.top + T.th, T.legW, FH + 40 - T.top, F.bg);
    P.rect(T.x0, T.top, T.x1 - T.x0, T.th, F.bg);
  }

  // ================================================================== 4. OFFICE (inside Sam's head: a metaphor)
  const OFF = {
    cab: { x0: 80, x1: 1000, top: 620, base: 1180, w: 220, n: 4, drawers: 4 }, floor: 1180, seams: [1240, 1320, 1424],
    ceiling: 340, hatch: { x0: 300, x1: 780, y0: 280, y1: 340 },
    table: { x0: 160, x1: 760, top: 1380, th: 22, legTo: 1500 }, trays: { in: 260, out: 640 }, board: { x: 510, y: 470 },
  };
  const cabX = c => OFF.cab.x0 + c * (OFF.cab.w + (OFF.cab.x1 - OFF.cab.x0 - OFF.cab.n * OFF.cab.w) / (OFF.cab.n - 1));
  function drawerU(o, c, d) {
    const v = o.drawers; if (!v) return 0;
    return cl01(typeof v === 'function' ? v(c, d) : v[c * OFF.cab.drawers + d]);
  }
  // one cabinet in place px (shared by the office and POPW.short03.cabinet): line art, field-filled fronts, ochre handles
  function cabinetLines(g, P, x0, top, w, h, n, uOf, F, o, ci) {
    const pitch = h / n, out = [], amp = +o.rattle || 0, d2 = D2(o.t);
    P.rect(x0, top, w, h, F.bg);
    const fr = d => {
      let jx = 0, jy = 0;
      if (amp) { const r = POPW.rng(hash(ci * 7 + d, d2 >> 1)); jx = (r() - 0.5) * 2 * amp; jy = (r() - 0.5) * amp; }
      return { fx: x0 + 8 + jx, fy: top + d * pitch + 5 + jy, fw: w - 16, fh: pitch - 10 };
    };
    const face = (cx, fy, fw, fh, k) => {   // the front: blank label slot, brass handle
      P.rect(cx - fw / 2, fy, fw, fh, F.bg);
      P.rect(cx - 27 * k, fy + 22 * k, 54 * k, 24 * k);
      g.save(); g.fillStyle = TOK.ochre; rr(g, cx - 36 * k, fy + fh * 0.56, 72 * k, 13 * k, 6.5 * k); g.fill(); g.restore();
      return { x: cx, y: fy + fh * 0.56 + 6.5 * k };
    };
    const opened = [];
    for (let d = 0; d < n; d++) {
      const u = uOf(d), f = fr(d), cx = f.fx + f.fw / 2;
      if (u > 0) { opened.push([d, u, f]); continue; }
      const handle = face(cx, f.fy, f.fw, f.fh, 1);
      out[d] = { x: cx, y: f.fy + f.fh / 2, w: f.fw, h: f.fh, handle, pick: { x: cx, y: f.fy + 8 } };
    }
    for (const [d, u, f] of opened) {   // pulled toward camera: the front drops and grows, the open top shows the cards
      const cx = f.fx + f.fw / 2, depth = u * 120, dy = depth * 0.4, k = 1 + depth * 0.0011, fw = f.fw * k, fh = f.fh * k, fy = f.fy + dy;
      P.rect(f.fx, f.fy, f.fw, f.fh, F.deep);   // the slot left in the cabinet
      const inner = [[f.fx + 5, f.fy + 5], [f.fx + f.fw - 5, f.fy + 5], [cx + fw / 2 - 5, fy], [cx - fw / 2 + 5, fy]];
      P.poly(inner, true, mix(F.deep, TOK.ink, 0.25));
      const m = Math.max(1, Math.round(dy / 8));
      g.save(); g.lineWidth = F.lw * 0.8; g.strokeStyle = TOK.ink;
      for (let j = 0; j < m; j++) {   // card tops, back to front, each with a tab
        const v = (j + 0.6) / (m + 0.4), yy = f.fy + 7 + (fy - f.fy - 9) * v, kk = 1 + (k - 1) * v, hw = (f.fw / 2 - 16) * kk, tab = ((j + ci + d) % 3 - 1) * hw * 0.55;
        g.fillStyle = TOK.cream; g.beginPath(); g.rect(cx - hw, yy - 3, hw * 2, 5); g.rect(cx + tab - 13, yy - 8, 26, 6); g.fill(); g.stroke();
      }
      g.restore();
      P.line(f.fx + 5, f.fy + 5, cx - fw / 2 + 5, fy); P.line(f.fx + f.fw - 5, f.fy + 5, cx + fw / 2 - 5, fy);
      const handle = face(cx, fy, fw, fh, k);
      out[d] = { x: cx, y: fy + fh / 2, w: fw, h: fh, handle, pick: { x: cx, y: (f.fy + fy) / 2 }, open: u };
    }
    return out;
  }
  function officeBack(g, o, F, P) {
    const Hc = Object.assign({}, OFF.hatch, o.hatch || {}), C = OFF.cab;
    // the ceiling line with the hatch's dark shaft
    P.line(-20, Hc.y1, Hc.x0, Hc.y1); P.line(Hc.x1, Hc.y1, FW + 20, Hc.y1);
    P.rect(Hc.x0, Hc.y0, Hc.x1 - Hc.x0, Hc.y1 - Hc.y0, F.deep);
    // the floor and three seams toward the front
    P.line(-20, OFF.floor, FW + 20, OFF.floor);
    for (const sy of OFF.seams) P.line(-20, sy, FW + 20, sy);
    // the bank of cabinets
    const cabinets = [], drawers = [];
    for (let c = 0; c < C.n; c++) {
      const x0 = cabX(c), list = cabinetLines(g, P, x0, C.top, C.w, C.base - C.top, C.drawers, d => drawerU(o, c, d), F, o, c);
      cabinets.push({ x: x0, y: C.top, w: C.w, h: C.base - C.top });
      list.forEach((a, d) => drawers.push(Object.assign({ i: c * C.drawers + d, c, d }, a)));
    }
    const T = OFF.table;
    return {
      ys: { floorY: OFF.floor, ceilingY: Hc.y1 },
      anchors: {
        cabinets, drawers, eyes: { x: C.x0, y: C.top, w: C.x1 - C.x0, h: C.base - C.top, cx: (C.x0 + C.x1) / 2, cy: (C.top + C.base) / 2 },
        table: { x: T.x0, y: T.top, w: T.x1 - T.x0 },
        trays: { in: { x: OFF.trays.in, y: T.top, drop: { x: OFF.trays.in, y: T.top - 58 } }, out: { x: OFF.trays.out, y: T.top, drop: { x: OFF.trays.out, y: T.top - 58 } } },
        hatch: { x: Hc.x0, y: Hc.y0, w: Hc.x1 - Hc.x0, h: Hc.y1 - Hc.y0 }, board: Object.assign({}, OFF.board),
        workers: [{ x: 190, y: 1200 }, { x: 520, y: 1196 }, { x: 860, y: 1200 }, { x: 330, y: 1350 }, { x: 600, y: 1350 }],
        source: { x: 60, y: 252 }, tag: { x: 60, y: 372 },   // the director's zone (crosses the hatch at x 300-700)
        sourceAlt: { x: 60, y: 366 }, tagAlt: { x: 60, y: 470 },   // just under the ceiling line, clear of the hatch
      },
    };
  }
  function officeFront(g, o, F, P) {
    const T = OFF.table;
    for (const lx of [T.x0 + 26, T.x1 - 46]) P.rect(lx, T.top + T.th, 20, T.legTo - T.top - T.th, F.bg);
    P.rect(T.x0, T.top, T.x1 - T.x0, T.th, F.bg);
    // (inside the place transform: lw in place units gives lwOut on the output)
    trayAt(g, OFF.trays.in, T.top, 1, { n: o.inN == null ? 4 : o.inN, colour: 'terracotta', lw: F.lw });
    trayAt(g, OFF.trays.out, T.top, 1, { n: o.outN == null ? 1 : o.outN, colour: 'slate', lw: F.lw, seed: 3 });
  }
  function officeHatchFront(g, o, F, P) {   // everything above the ceiling line except the shaft, then the lip again
    const Hc = Object.assign({}, OFF.hatch, o.hatch || {});
    g.save(); g.beginPath(); g.rect(-20, -20, FW + 40, Hc.y1 + 20); g.rect(Hc.x0, Hc.y0, Hc.x1 - Hc.x0, Hc.y1 - Hc.y0);
    g.fillStyle = F.bg; g.fill('evenodd'); g.restore();
    P.line(-20, Hc.y1, Hc.x0, Hc.y1); P.line(Hc.x1, Hc.y1, FW + 20, Hc.y1);
    P.line(Hc.x0, Hc.y0, Hc.x1, Hc.y0); P.line(Hc.x0, Hc.y0, Hc.x0, Hc.y1); P.line(Hc.x1, Hc.y0, Hc.x1, Hc.y1);
  }

  // ================================================================== PROPS
  // ---- the speech bubble: a superellipse body + a curved wedge tail, unioned (stroke 2x, then fill)
  function bubbleRim(w, h, th) { const n = 2.7, c = Math.cos(th), s = Math.sin(th); return [w / 2 * Math.sign(c) * Math.pow(Math.abs(c), 2 / n), h / 2 * Math.sign(s) * Math.pow(Math.abs(s), 2 / n)]; }
  function speechBubble(g, x, y, w, h, o) {
    o = o || {}; w = w || 380; h = h || 250;
    const rot = o.rot || 0, sq = o.squash || [1, 1], lw = o.lw != null ? o.lw : 2.75;
    const ga = (o.gripAngle == null ? 14 : o.gripAngle) * DEG, gripL = bubbleRim(w, h, ga);
    let cx = x, cy = y;
    const M = c => new DOMMatrix().translate(c[0], c[1]).rotate(rot / DEG).scale(sq[0], sq[1]);
    if (o.hold) { const q = M([0, 0]).transformPoint(new DOMPoint(gripL[0], gripL[1])); cx = o.hold[0] - q.x; cy = o.hold[1] - q.y; }
    const m = M([cx, cy]), inv = m.inverse();
    let tipL;
    if (o.tail) { const q = inv.transformPoint(new DOMPoint(o.tail[0], o.tail[1])); tipL = [q.x, q.y]; }
    else tipL = [-w * 0.2, h * 0.5 + h * 0.36];
    // the tail's base: two rim points either side of the direction of the tip
    const ta = Math.atan2(tipL[1] / (h / 2), tipL[0] / (w / 2)), dA = 0.22 * Math.min(1, 300 / Math.max(w, h)) + 0.1;
    const b1 = bubbleRim(w * 0.96, h * 0.96, ta - dA), b2 = bubbleRim(w * 0.96, h * 0.96, ta + dA), bm = [(b1[0] + b2[0]) / 2, (b1[1] + b2[1]) / 2];
    const bend = [(bm[0] + tipL[0]) / 2 + (tipL[1] - bm[1]) * 0.12, (bm[1] + tipL[1]) / 2 - (tipL[0] - bm[0]) * 0.12];
    const N = 72, body = () => { g.beginPath(); for (let i = 0; i <= N; i++) { const p = bubbleRim(w, h, i / N * TAU); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.closePath(); };
    const tail = () => { g.beginPath(); g.moveTo(b1[0], b1[1]); g.quadraticCurveTo(bend[0], bend[1], tipL[0], tipL[1]); g.quadraticCurveTo(bend[0] * 0.92 + bm[0] * 0.08, bend[1] * 0.92 + bm[1] * 0.08, b2[0], b2[1]); g.closePath(); };
    g.save(); g.setTransform(g.getTransform().multiply(m));
    const lwL = lw / Math.max(1e-6, Math.sqrt(Math.abs(sq[0] * sq[1])));
    g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = col(o.ink, 'ink'); g.lineWidth = lwL * 2;
    body(); g.stroke(); tail(); g.stroke();
    g.fillStyle = col(o.fill, 'paper'); body(); g.fill(); tail(); g.fill();
    g.restore();
    const P = (px, py) => { const q = m.transformPoint(new DOMPoint(px, py)); return { x: q.x, y: q.y }; };
    const bw = w * 0.72, bh = h * 0.6, c0 = P(0, 0);
    return {
      centre: c0, box: { x: c0.x - bw * sq[0] / 2, y: c0.y - bh * sq[1] / 2, w: bw * sq[0], h: bh * sq[1], cx: c0.x, cy: c0.y, rot },
      tail: P(tipL[0], tipL[1]), tailBase: P(bm[0], bm[1]), grip: P(gripL[0], gripL[1]),
      rim: { left: P(-w / 2, 0), right: P(w / 2, 0), top: P(0, -h / 2), bottom: P(0, h / 2) },
    };
  }

  // ---- question cards: density alone makes them harder ("?" is the only glyph)
  // per level: q [[x, y, size]], rules [[x0, y, x1]], boxes [[x, y, size]], dots [[x, y]], brackets [[x, y, h, dir]],
  // scribble [[x, y, w]] (looping strokes over a rule)
  const QLEV = [
    { q: [[0, -18, 104]], rules: [[-64, 64, 64]] },
    { q: [[-84, -6, 96]], rules: [[-22, -28, 112], [-22, 22, 84]] },
    { q: [[-98, -32, 70], [104, 62, 44]], rules: [[-52, -58, 118], [-52, -30, 96], [-52, -2, 118], [-118, 34, 70]], boxes: [[-110, 70, 16], [-84, 70, 16]], dots: [[-40, 70], [-24, 70], [-8, 70]] },
    { q: [[-104, -50, 54], [108, -2, 40], [36, 68, 38]], rules: [[-66, -70, 120], [-66, -46, 84], [-66, -22, 120], [-118, 2, 80], [-118, 26, 120], [-118, 50, 6]],
      boxes: [[-110, 72, 15], [-88, 72, 15], [-66, 72, 15]], dots: [[-30, 72], [-16, 72], [-2, 72], [64, 72], [78, 72]], brackets: [[124, 26, 52, -1]] },
    { q: [[-110, -58, 40], [114, -46, 32], [-20, 2, 30], [110, 36, 32], [-4, 72, 30]],
      rules: [[-80, -74, 120], [-80, -57, 92], [-80, -40, 124], [-124, -23, 64], [-124, -6, 98], [-124, 11, 114], [-124, 28, 58], [-124, 45, 90], [-124, 62, -30]],
      boxes: [[-116, 78, 12], [-98, 78, 12], [-80, 78, 12], [80, 78, 12], [96, 78, 12]], dots: [[-56, 78], [-44, 78], [-32, 78], [26, 78], [38, 78], [50, 78]],
      brackets: [[-132, -40, 40, 1], [128, 2, 46, -1]], scribble: [[-40, -57, 70], [10, 28, 64], [-60, 45, 50]] },
  ];
  function questionCardDraw(g, o, lw) {
    const W = 300, H = 210, lev = QLEV[Math.max(0, Math.min(4, Math.round(o.level || 0)))], turn = cl01(o.turn), kx = Math.max(0.04, Math.cos(turn * Math.PI / 2));
    g.save(); g.scale(kx, 1);
    rr(g, -W / 2, -H / 2, W, H, 14); g.fillStyle = col(o.colour, 'cream'); g.fill(); g.lineWidth = lw / kx > lw * 4 ? lw * 4 : lw; g.stroke();
    if (kx > 0.25) {
      g.lineWidth = lw * 0.72; g.strokeStyle = TOK.ink;
      // rules break where a "?" sits on them, so the glyphs never cross a line
      const cuts = (lev.q || []).map(([qx, qy, qs]) => [qx - qs * 0.38, qx + qs * 0.38, qy - qs * 0.52, qy + qs * 0.52]);
      for (const [a, yy, b] of lev.rules || []) {
        let parts = [[Math.min(a, b), Math.max(a, b)]];
        for (const [c0, c1, y0, y1] of cuts) if (yy > y0 && yy < y1) parts = parts.flatMap(([p0, p1]) => (c1 <= p0 || c0 >= p1) ? [[p0, p1]] : [[p0, c0], [c1, p1]].filter(([u, v]) => v - u > 4));
        for (const [p0, p1] of parts) seg(g, p0, yy, p1, yy);
      }
      for (const [bx, by, s] of lev.boxes || []) { g.beginPath(); g.rect(bx - s / 2, by - s / 2, s, s); g.stroke(); }
      g.fillStyle = TOK.ink; for (const [dx, dy] of lev.dots || []) { g.beginPath(); g.arc(dx, dy, 3.4, 0, TAU); g.fill(); }
      for (const [bx, by, bh, dir] of lev.brackets || []) { g.beginPath(); g.moveTo(bx - dir * 6, by - bh / 2); g.lineTo(bx, by - bh / 2); g.lineTo(bx, by + bh / 2); g.lineTo(bx - dir * 6, by + bh / 2); g.stroke(); }
      for (const [sx, sy, sw] of lev.scribble || []) {   // a looping scribble along a rule
        g.beginPath(); g.moveTo(sx, sy); const n = Math.round(sw / 11);
        for (let i = 0; i < n; i++) { const x0 = sx + i * 11; g.bezierCurveTo(x0 + 10, sy - 10, x0 + 2, sy - 13, x0 + 4, sy - 4); g.bezierCurveTo(x0 + 6, sy + 4, x0 + 9, sy + 3, x0 + 11, sy); }
        g.stroke();
      }
      for (const [qx, qy, qs] of lev.q || []) qmark(g, qx, qy, qs, TOK.ink);
    }
    g.restore();
    return { centre: { x: 0, y: 0 }, grip: { x: 0, y: H / 2 }, top: { x: 0, y: -H / 2 }, w: W * kx, h: H };
  }

  // ---- the piles on the table: cards flat, seen edge-on
  function stackDraw(g, o, lw) {   // one cream block per card (a slight seeded offset each), a single ink edge round each
    const n = Math.max(0, Math.min(6, Math.round(o.n == null ? 3 : o.n))), r = POPW.rng(77 + (o.seed || 0)), th = 6, W = 300;
    const dxs = []; for (let i = 0; i < n; i++) dxs.push(i ? (r() - 0.5) * 16 : 0);
    g.lineWidth = lw * 0.7;
    for (let i = 0; i < n; i++) { const y0 = -(i + 1) * th; g.beginPath(); g.roundRect(-W / 2 + dxs[i], y0, W, th, 2); g.fillStyle = TOK.cream; g.fill(); }
    for (let i = 0; i < n; i++) { const y0 = -(i + 1) * th; g.beginPath(); g.roundRect(-W / 2 + dxs[i], y0, W, th, 2); g.stroke(); }
    // re-fill the cards' faces inside their edges so the cream reads at phone size
    g.fillStyle = TOK.cream; for (let i = 0; i < n; i++) { const y0 = -(i + 1) * th; g.fillRect(-W / 2 + dxs[i] + lw * 0.6, y0 + lw * 0.45, W - lw * 1.2, th - lw * 0.9); }
    return { top: { x: 0, y: -n * th }, n };
  }

  // ---- the gaze screen: TOP = direct gaze, BOTTOM = averted; the same face, the same demanding word task
  const GS = { bw: 820, bh: 920, top: -530, bez: 24, panelGap: 20, margin: 14 };
  function gsFace(g, cx, cy, aside, lw) {   // a pictogram face; aside: 0 = eyes straight out, 1 = looking aside (to its left)
    g.save(); g.strokeStyle = TOK.ink; g.lineWidth = lw;
    // shoulders and neck
    g.fillStyle = TOK.moss; g.beginPath(); g.moveTo(cx - 128, cy + 214); g.bezierCurveTo(cx - 122, cy + 132, cx - 70, cy + 116, cx, cy + 116); g.bezierCurveTo(cx + 70, cy + 116, cx + 122, cy + 132, cx + 128, cy + 214); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = TOK.blush; rr(g, cx - 24, cy + 70, 48, 56, 10); g.fill(); g.stroke();
    // head, hair cap, ears
    g.fillStyle = TOK.blush; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 86, cy + 2, 14, 22, 0, 0, TAU); g.fill(); g.stroke(); }
    rr(g, cx - 86, cy - 112, 172, 214, [70, 70, 76, 76]); g.fill(); g.stroke();
    g.fillStyle = TOK.ink; g.beginPath(); g.moveTo(cx - 88, cy - 30); g.bezierCurveTo(cx - 96, cy - 120, cx - 40, cy - 132, cx + 6, cy - 128); g.bezierCurveTo(cx + 62, cy - 126, cx + 98, cy - 96, cx + 88, cy - 30);
    g.bezierCurveTo(cx + 74, cy - 70, cx + 30, cy - 80, cx - 10, cy - 76); g.bezierCurveTo(cx - 50, cy - 72, cx - 78, cy - 62, cx - 88, cy - 30); g.closePath(); g.fill();
    // eyes: flat white, ink pupils
    const ey = cy - 6, px = -aside * 14, py = aside * 3;
    for (const s of [-1, 1]) {
      g.fillStyle = TOK.paper; g.beginPath(); g.ellipse(cx + s * 38, ey, 26, 17, 0, 0, TAU); g.fill(); g.lineWidth = lw * 0.8; g.stroke(); g.lineWidth = lw;
      g.fillStyle = TOK.ink; g.beginPath(); g.arc(cx + s * 38 + px, ey + py, 10.5, 0, TAU); g.fill();
      g.lineWidth = lw * 1.1; seg(g, cx + s * 38 - 18, ey - 32 - (aside ? s * 2 : 0), cx + s * 38 + 18, ey - 34); g.lineWidth = lw;
    }
    g.beginPath(); g.moveTo(cx - 2 - aside * 3, ey + 18); g.quadraticCurveTo(cx - 12 - aside * 3, ey + 44, cx + 2 - aside * 3, ey + 48); g.stroke();   // nose
    seg(g, cx - 22, cy + 66, cx + 20, cy + 66);   // mouth
    g.restore();
    return { x: cx, y: ey, w: 128 };
  }
  // the dense word task: 7 rules, 3 "?" (the same card on both panels: both tasks are demanding)
  // each row: [x0, y, word lengths...]: wordless "words" are rule segments with gaps (no letters)
  const GS_ROWS = [[-150, -126, 92, 64, 110], [-150, -90, 58, 120, 40], [-104, -54, 74, 52, 96], [-150, -18, 128, 70, 62],
    [-150, 18, 44, 96, 86, 30], [-150, 54, 104, 58], [-150, 90, 66, 88, 50], [-150, 126, 40, 70]];
  const GS_PICK = { direct: [3, 1], averted: [4, 1] };   // [row, word] circled
  const GS_Q = [[-130, -54, 44], [118, 54, 40], [58, 126, 40]];
  function gsWords(row) { const [x0, y, ...ls] = row, out = []; let x = x0; for (const L of ls) { out.push([x, y, x + L]); x += L + 14; } return out; }
  function gsCard(g, cx, cy, lw, sel, which) {
    const W = 388, H = 318;
    g.save(); g.strokeStyle = TOK.ink;
    rr(g, cx - W / 2, cy - H / 2, W, H, 14); g.fillStyle = TOK.cream; g.fill(); g.lineWidth = lw; g.stroke();
    g.lineWidth = lw * 0.85; for (const row of GS_ROWS) for (const [a, yy, b] of gsWords(row)) seg(g, cx + a, cy + yy, cx + b, cy + yy);
    for (const [qx, qy, qs] of GS_Q) qmark(g, cx + qx, cy + qy, qs);
    // the chosen word: an ink loop round one word, in 3 drawings
    const [ri, wi] = GS_PICK[which === 'averted' ? 'averted' : 'direct'], [a, yy, b] = gsWords(GS_ROWS[ri])[wi];
    const lx = cx + (a + b) / 2, ly = cy + yy, rx = (b - a) / 2 + 16, ry = 19, u = cl01(sel);
    if (u > 0) {
      const steps = Math.min(3, Math.ceil(u * 3 - 1e-9)), frac = [0, 0.4, 0.76, 1.12][steps], a0 = Math.PI * 0.9;
      g.lineWidth = lw * 1.3; g.beginPath(); g.ellipse(lx, ly - 1, rx, ry, -4 * DEG, a0, a0 + TAU * frac); g.stroke();
    }
    g.restore();
    return { rect: { x: cx - W / 2, y: cy - H / 2, w: W, h: H }, loop: { x: lx, y: ly, w: (rx + 2) * 2 } };
  }
  function gazeScreenDraw(g, o, lw) {
    const G = GS, x0 = -G.bw / 2, y0 = G.top, sel = o.select || {};
    // the stand (behind the body): a neck and a foot, plain
    g.fillStyle = TOK.stand; rr(g, -48, y0 + G.bh - 30, 96, 130, 10); g.fill(); g.stroke();
    rr(g, -200, y0 + G.bh + 96, 400, 34, 17); g.fill(); g.stroke();
    // the body and the screen
    g.fillStyle = TOK.ink; rr(g, x0, y0, G.bw, G.bh, 28); g.fill(); g.stroke();
    const sx = x0 + G.bez, sy = y0 + G.bez, sw = G.bw - G.bez * 2, sh = G.bh - G.bez * 2 - 14;
    g.fillStyle = TOK.screen; rr(g, sx, sy, sw, sh, 10); g.fill();
    const ph = (sh - G.margin * 2 - G.panelGap) / 2, pw = sw - G.margin * 2, px = sx + G.margin;
    const panels = [{ y: sy + G.margin, which: 'direct', aside: 0 }, { y: sy + G.margin + ph + G.panelGap, which: 'averted', aside: 1 }];
    const out = {};
    panels.forEach((p, i) => {
      g.save(); rr(g, px, p.y, pw, ph, 8); g.fillStyle = TOK.panel; g.fill(); g.clip();
      const eyes = gsFace(g, px + pw * 0.2, p.y + ph * 0.42, p.aside, lw);
      g.restore();
      const card = gsCard(g, px + pw * 0.4 + pw * 0.3, p.y + ph / 2, lw, sel[p.which], p.which);
      const k = i ? 'Bottom' : 'Top';
      out[(i ? 'bottom' : 'top') + 'Eyes'] = eyes; out['card' + k] = card.rect; out['loop' + k] = card.loop; out['panel' + k] = { x: px, y: p.y, w: pw, h: ph };
    });
    return out;
  }

  // ---- the office's small things
  function wordCardDraw(g, o, lw) {
    const W = 70, H = 50, n = Math.max(2, Math.min(3, Math.round(o.lines || 3)));
    rr(g, -W / 2, -H / 2, W, H, 5); g.fillStyle = TOK.cream; g.fill(); g.stroke();
    g.lineWidth = lw * 0.6; const lens = [44, 30, 40];
    for (let i = 0; i < n; i++) { const yy = -H / 2 + 15 + i * (H - 26) / Math.max(1, n - 1) * (n === 2 ? 0.6 : 1); seg(g, -W / 2 + 11, yy, -W / 2 + 11 + lens[i], yy); }
    return { centre: { x: 0, y: 0 }, top: { x: 0, y: -H / 2 }, w: W, h: H };
  }
  function trayDraw(g, o, lw) {   // origin = bottom centre on the table top
    const W = 170, Hf = 40, back = 14, c = col(o.colour, 'terracotta'), n = Math.max(0, Math.min(12, Math.round(o.n || 0))), r = POPW.rng(31 + (o.seed || 0));
    g.beginPath(); g.moveTo(-W / 2 + 8, -Hf - back); g.lineTo(W / 2 - 8, -Hf - back); g.lineTo(W / 2, -Hf); g.lineTo(-W / 2, -Hf); g.closePath(); g.fillStyle = mix(c, TOK.ink, 0.35); g.fill(); g.stroke();
    for (let i = 0; i < n; i++) {   // cards inside, rising above the front lip
      const dx = (r() - 0.5) * 10, yy = -Hf - 6 - i * 3.6;
      g.beginPath(); g.rect(-W / 2 + 16 + dx, yy, W - 32, 5); g.fillStyle = TOK.cream; g.fill(); g.lineWidth = lw * 0.75; g.stroke(); g.lineWidth = lw;
    }
    g.beginPath(); g.moveTo(-W / 2, -Hf); g.lineTo(-18, -Hf); g.arc(0, -Hf, 18, Math.PI, 0, true); g.lineTo(W / 2, -Hf); g.lineTo(W / 2 - 2, 0); g.lineTo(-W / 2 + 2, 0); g.closePath();
    g.fillStyle = c; g.fill(); g.stroke();
    return { drop: { x: 0, y: -Hf - 14 }, top: { x: 0, y: -Hf - 6 - n * 3.6 }, front: { x: 0, y: -Hf / 2 } };
  }
  function trayAt(g, x, y, s, o) { return prop(g, x, y, s, o, (g, o2, lw) => trayDraw(g, o2, lw)); }
  function cupDraw(g, o, lw) {
    const c = col(o.colour, 'terracotta');
    g.beginPath(); g.ellipse(0, -4, 52, 7, 0, 0, TAU); g.fillStyle = TOK.cream; g.fill(); g.stroke();
    g.beginPath(); g.arc(30, -40, 15, -Math.PI / 2, Math.PI / 2); g.lineWidth = lw * 1.6; g.stroke(); g.lineWidth = lw;
    g.beginPath(); g.moveTo(-30, -66); g.lineTo(30, -66); g.lineTo(27, -18); g.quadraticCurveTo(26, -8, 14, -8); g.lineTo(-14, -8); g.quadraticCurveTo(-26, -8, -27, -18); g.closePath(); g.fillStyle = c; g.fill(); g.stroke();
    if (o.steam && o.t != null) {
      const d = D2(o.t) >> 1; g.save(); g.strokeStyle = TOK.line; g.lineWidth = lw * 0.9;
      for (const sx of [-10, 10]) { const ph = ((d + (sx > 0 ? 1 : 0)) % 2) * 6; g.beginPath(); g.moveTo(sx, -76); g.bezierCurveTo(sx - 9, -92 - ph, sx + 9, -104 + ph, sx, -122); g.stroke(); }
      g.restore();
    }
    return { top: { x: 0, y: -66 }, rim: { x: 0, y: -66 } };
  }
  function cabinetProp(g, x, y, s, o) {   // one cabinet on its own (origin = bottom centre), the office's drawing
    o = o || {}; const k = s || 1, w = o.w || 220, h = o.h || 560, n = o.drawers || 4;
    g.save(); g.translate(x, y); g.scale(k, k);
    g.lineCap = 'round'; g.lineJoin = 'round';
    const F = { lw: (o.lw != null ? o.lw : 2.75) / k, bg: col(o.fill, 'forest'), ink: col(o.ink, 'line') }; F.deep = mix(F.bg, TOK.ink, 0.32);
    g.lineWidth = F.lw; g.strokeStyle = F.ink;
    const list = cabinetLines(g, mkPen(g, 606 + (o.seed || 0), o.wobble), -w / 2, -h, w, h, n, d => cl01(Array.isArray(o.open) ? o.open[d] : 0), F, o, o.seed || 0);
    g.restore();
    return list.map(a => mapA(a, p => { const q = Object.assign({}, p); q.x = x + p.x * k; q.y = y + p.y * k; if (q.w != null) q.w *= k; if (q.h != null) q.h *= k; return q; }));
  }

  // ---- the GAZE AVERSION board, hung from the hatch on two cords
  const SWING = [[7, -24], [-3, 0], [1, 0]];
  function gazeBoard(g, o) {
    o = o || {};
    if (o.t != null && o.t < 0) return null;
    const cx = o.x == null ? OFF.board.x : o.x, cy = o.y == null ? OFF.board.y : o.y, lw = o.lw != null ? o.lw : 2.75, cordY = o.cordY == null ? OFF.ceiling : o.cordY;
    const d = o.t == null ? 99 : D2(o.t), sw = d < SWING.length ? SWING[d] : [0, 0];
    const l1 = 'GAZE AVERSION:', l2 = 'looking away', s1 = o.size1 || 64, s2 = o.size2 || 52;
    g.save();
    g.font = `900 ${s1}px ${SANS}`; if ('letterSpacing' in g) g.letterSpacing = (0.04 * s1).toFixed(2) + 'px';
    const w1 = g.measureText(l1).width - ('letterSpacing' in g ? 0.04 * s1 : 0);
    g.font = `700 ${s2}px ${SANS}`; if ('letterSpacing' in g) g.letterSpacing = '0px';
    const w2 = g.measureText(l2).width;
    const W = Math.min(840, Math.max(w1, w2) + 104), H = 182, top = cy - H / 2;
    // the cords hang from inside the hatch (its lip), hooked to eyelets on the board's top edge
    const cords = o.cords || [Math.max(cx - W / 2 + 34, OFF.hatch.x0 + 36), Math.min(cx + W / 2 - 34, OFF.hatch.x1 - 36)];
    const pv = { x: cx, y: cordY }, m = new DOMMatrix().translate(pv.x, pv.y).rotate(sw[0]).translate(-pv.x, -pv.y + sw[1]);
    const P = (px, py) => { const q = m.transformPoint(new DOMPoint(px, py)); return [q.x, q.y]; };
    // the cords: from the hatch lip to the board's eyelets (they stay hooked at the top while the board swings)
    g.lineCap = 'round'; g.strokeStyle = col(o.cord, 'line'); g.lineWidth = lw;
    const e1 = P(cords[0], top + 14), e2 = P(cords[1], top + 14);
    seg(g, cords[0], cordY, e1[0], e1[1]); seg(g, cords[1], cordY, e2[0], e2[1]);
    g.setTransform(g.getTransform().multiply(m));
    rr(g, cx - W / 2, top, W, H, 16); g.fillStyle = col(o.colour, 'cream'); g.fill(); g.strokeStyle = TOK.ink; g.lineWidth = lw; g.stroke();
    g.fillStyle = TOK.ochre; for (const ex of cords) { g.beginPath(); g.arc(ex, top + 14, 6, 0, TAU); g.fill(); g.stroke(); }
    g.fillStyle = col(o.type, 'forest'); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    const b1 = top + 28 + s1 * 0.73, b2 = b1 + 26 + s2 * 0.76;
    g.font = `900 ${s1}px ${SANS}`; if ('letterSpacing' in g) g.letterSpacing = (0.04 * s1).toFixed(2) + 'px'; g.fillText(l1, cx - w1 / 2, b1);
    g.font = `700 ${s2}px ${SANS}`; if ('letterSpacing' in g) g.letterSpacing = '0px'; g.fillText(l2, cx - w2 / 2, b2);
    g.restore();
    const c = P(cx, cy);
    return { x: cx - W / 2, y: top, w: W, h: H, centre: { x: c[0], y: c[1] }, lines: [{ x: cx, y: b1 }, { x: cx, y: b2 }], d };
  }

  // ================================================================== TYPE (BDR's look)
  const TEXT = Object.freeze({
    reconstruction: 'ILLUSTRATIVE RECONSTRUCTION', metaphor: 'CONCEPTUAL METAPHOR', term: Object.freeze(['GAZE AVERSION:', 'looking away']),
    sources: Object.freeze({
      1: Object.freeze({ n: 1, authors: 'Glenberg, Schroeder & Robertson', year: 1998, journal: 'Memory & Cognition' }),
      2: Object.freeze({ n: 2, authors: 'Kajimura & Nomura', year: 2016, journal: 'Cognition' }),
    }),
  });
  const needBDR = () => { if (!root.BDR) throw new Error('POPW.short03: load bd_research.js for the source cards and tags'); return root.BDR; };
  function sourceCard(g, n, x, y, o) { const s = TEXT.sources[n]; if (!s) throw new Error('POPW.short03.sourceCard: n is 1 or 2'); return needBDR().sourceCard(g, x == null ? 60 : x, y == null ? 252 : y, Object.assign({}, s, o || {}, { n: s.n, authors: s.authors, year: s.year, journal: s.journal })); }
  function tag(g, which, x, y, o) {
    const text = TEXT[which]; if (which !== 'reconstruction' && which !== 'metaphor') throw new Error('POPW.short03.tag: reconstruction | metaphor');
    return needBDR().tag(g, text, x == null ? 60 : x, y == null ? 372 : y, Object.assign({ kind: 'outline', colour: TOK.cream }, o || {}));
  }
  const SAFE = Object.freeze({ x0: 60, x1: 950, y0: 240, y1: 1500, railX: 950, railY: 1000, chromeTop: 240, chromeBottom: 1500 });
  function guides(g, o) {
    o = o || {}; const a = o.alpha == null ? 1 : o.alpha;
    g.save(); g.globalAlpha *= a;
    g.fillStyle = 'rgba(27,24,32,0.28)'; g.fillRect(0, 0, FW, SAFE.y0); g.fillRect(0, SAFE.y1 + 0, FW, FH - SAFE.y1); g.fillRect(SAFE.railX, SAFE.railY, FW - SAFE.railX, SAFE.y1 - SAFE.railY);
    g.lineWidth = 3; g.setLineDash([14, 10]); g.strokeStyle = '#F3E6C8'; g.strokeRect(SAFE.x0, SAFE.y0, SAFE.x1 - SAFE.x0, SAFE.y1 - SAFE.y0);
    g.strokeStyle = '#C4553D'; g.strokeRect(SAFE.railX, SAFE.railY, FW - SAFE.railX, FH - SAFE.railY);
    g.restore();
  }

  // ================================================================== export
  POPW.short03 = {
    TOK, FIELD, TEXT, SAFE, W: FW, H: FH,
    CONV, PWALL, EXAM, OFF,
    conversation: makeSet('conversation', { back: conversationBack }),
    pupilWall: makeSet('pupilWall', { back: pupilWallBack, front: pupilWallFront }),
    examiner: makeSet('examiner', { back: examinerBack, front: examinerFront }),
    office: makeSet('office', { back: officeBack, front: officeFront, layers: { hatchFront: officeHatchFront } }),
    speechBubble,
    questionCard: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => questionCardDraw(g, o2, lw)),
    stack: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => stackDraw(g, o2, lw)),
    gazeScreen: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => gazeScreenDraw(g, o2, lw)),
    wordCard: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => wordCardDraw(g, o2, lw)),
    tray: trayAt,
    cup: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o2, lw) => cupDraw(g, o2, lw)),
    cabinet: cabinetProp,
    gazeBoard, sourceCard, tag, guides,
  };
})(typeof window !== 'undefined' ? window : globalThis);
