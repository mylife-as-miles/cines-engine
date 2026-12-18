/*!
 * short08/kit/world.js: POPW.short08, the sets and props of Brain Dose Short 08, "Why You Want to Do Everything but Do
 * Nothing" (The Hallway; 9:16, 1080 x 1920). Owner: the Short 08 director.
 *
 * LOAD after pop-test/kit/pop_world.js (and brain-dose/kit/bd_research.js for the fonts):
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../kit/world.js"></script>
 * It ADDS ONE KEY to POPW, POPW.short08. Nothing in POPW is replaced, wrapped or patched, so every earlier call draws
 * exactly as before.
 *
 * CONVENTIONS, as POPW props: opts.lw is in the call's px (a page zoomed by k passes 2.75 / k). Deterministic: no
 * Math.random, no clock. Colour: forest, ochre, paper and the editorial family (bible 07); no #F8CC00, no lavender, no
 * glow blue (refused at load). Wordless, except the study screen's counter and tags (the page passes the script's words).
 *
 * THE HALL (world px: the wide frames it 1:1; the back wall's base, where the thresholds are, is y BASE = 1330; the eye
 * level is y EYE = 960; the floor is a plane in front of the wall, z = depth toward the camera, 0 at the wall)
 *   C, BASE, EYE, DOORS [{x, room, colour, hinge}]   the three doors: desk (slate), piano (terracotta), bread (moss)
 *   floorPt(X, z) -> [x, y]                          a point on the hall floor (perspective; F = 1 / (1 - z / 1000))
 *   floorScale(z) -> F                               the scale of a thing standing at depth z (1 at the wall)
 *   wall(g, {lw, x0, x1, top})                       the back wall: ceiling, cornice, picture rail, dado, wainscot,
 *                                                    skirting, three sconces; from x0 to x1 (default -1600 to 2700)
 *   carpet(g, {lw, worn 0-1, skid 0-1, skidX})       the wall-to-wall carpet with its pile; worn: the path worn
 *                                                    between the thresholds by her feet (WORN: the six TRACKS'
 *                                                    wide lanes, three uneven trips each, stray strands, a turning
 *                                                    patch with scuffs at each door, faint shoe prints on the main
 *                                                    line; it stops at every threshold);
 *                                                    skid: the two trainer streaks of the cold open, drawn to skidX
 *   door(g, i, {open 0-1, ajar 0-1, lit 0-1, s, handle 0-1, lw}) -> {handle [x, y], s, rect}   door i (0 1 2) in the
 *                                                    wall: casing, a leaf with a glazed upper panel, lever handle,
 *                                                    threshold, and the lit room behind (desk + typewriter, upright
 *                                                    piano, loaf on a board). lit: the offer lights up in the window
 *                                                    (0 dark glass). ajar: unlatched (14 deg, a sliver of the room).
 *                                                    open: the leaf swings in (1 = 74 deg: the whole room). s: the
 *                                                    shrink (1 full size; the frame pinches in, anchored on its
 *                                                    threshold). handle: the lever turned down (0-1).
 *   clock(g, x, y, r, {hour, min, sec, lw, ring 0-1})   the hall clock (angles in turns, 0 = 12); ring: the chime's
 *                                                    shiver (two strike marks each side)
 * THE STUDY SCREEN (flat, screen px)
 *   flatDoor(g, x, base, w, h, {colour, symbol 'circle'|'triangle'|'square', open 0-1, hover, s, lw}) -> {cx, cy,
 *                                                    inside [x, y]}   a door stripped to a flat colour and a symbol
 *   symbol(g, kind, x, y, r, colour)
 *   cursor(g, x, y, s, {press 0|1, lw})              the mouse pointer, its tip at (x, y)
 *   coin(g, x, y, r, {lw})   coinPile(g, x, y, n, {lw}) -> top y
 *   sourceCard(g, x, y, {main, part, t, pulse, fill, lw})   the study's source card, at Short 05's size (Lato 34 px)
 */
(function (W) {
  'use strict';
  const POPW = W.POPW;
  if (!POPW) throw new Error('short08 world.js: load pop-test/kit/pop_world.js first');
  const TAU = Math.PI * 2;
  const C = {
    forest: '#23432F', forestDeep: '#1A3324', forestMid: '#2D5540', wainscot: '#1E3A29', ochre: '#D8A84E', ochreDeep: '#A9813A',
    ochreLight: '#E8C77E', paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC', ink: '#1B1820', terracotta: '#C4553D', terraDeep: '#9E4231',
    slate: '#5F7FA0', slateDeep: '#4A6683', moss: '#8A8A45', mossDeep: '#6E6E35', teal: '#3E6B6A', rule: '#D9D1BF', soft: '#6B6470',
    umber: '#7A5A44', umberDeep: '#5E4434', burnt: '#D9783F', rose: '#D9957F',
    carpet: '#7A3A2C', carpetDeep: '#66301F', carpetPile: '#5C2A1D', worn: '#B07A5E', wornEdge: '#5E2A1E', wornLight: '#C99A7C',
    roomWall: '#F3E6C8', roomFloor: '#D9C49A', pianoBody: '#2E2428',
  };
  // banned: #F8CC00 (within 40), lavenders (within 28), glow blue #86CFEA (within 28)
  const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const far = (a, b, d) => { const p = hexRGB(a), q = hexRGB(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > d; };
  for (const k in C) {
    if (!far(C[k], '#F8CC00', 40) || !far(C[k], '#86CFEA', 28) || !far(C[k], '#B7A6E3', 28) || !far(C[k], '#E4DCF6', 28) || !far(C[k], '#8F7CC2', 28))
      throw new Error('short08 world.js: banned colour ' + k + ' ' + C[k]);
  }
  const LW = 2.75, BASE = 1330, EYE = 960, DEPTH = 1000;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const lerp = (a, b, u) => a + (b - a) * u, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const mix = (a, b, u) => { const p = hexRGB(a), q = hexRGB(b); return '#' + p.map((v, i) => Math.round(lerp(v, q[i], u)).toString(16).padStart(2, '0')).join(''); };

  // ------------------------------------------------------------------ the floor's perspective
  const floorScale = z => 1 / (1 - z / DEPTH);
  const floorPt = (X, z) => { const F = floorScale(z); return [540 + (X - 540) * F, EYE + (BASE - EYE) * F]; };

  // ------------------------------------------------------------------ the doors
  const DW = 232, DH = 540, CAS = 26;
  const DOORS = [
    { x: 190, room: 'desk', colour: C.slate, deep: C.slateDeep, hinge: -1, symbol: 'circle' },
    { x: 540, room: 'piano', colour: C.terracotta, deep: C.terraDeep, hinge: -1, symbol: 'triangle' },
    { x: 890, room: 'bread', colour: C.moss, deep: C.mossDeep, hinge: 1, symbol: 'square' },
  ];

  // the rooms behind the doors: drawn in the opening's local px (threshold centre at 0, 0; the opening x -DW/2..DW/2,
  // y -DH..0). The visible part is away from the hinge (the leaf swings in on the hinge side).
  function room(g, kind, hinge, lw) {
    const x0 = -DW / 2, w = DW, fy = -DH * .3;
    g.fillStyle = C.roomWall; g.fillRect(x0, -DH, w, DH);
    // the room's far floor and a skirting line; a window of light on the far wall
    g.fillStyle = C.roomFloor; g.fillRect(x0, fy, w, -fy);
    g.strokeStyle = C.ink; g.lineWidth = lw * .8;
    g.beginPath(); g.moveTo(x0, fy); g.lineTo(x0 + w, fy); g.stroke();
    const cx = -hinge * DW * .14;   // the free side
    g.save(); g.lineWidth = lw;
    if (kind === 'desk') {
      // a desk (umber), a typewriter on it with a sheet up, a chair back
      g.fillStyle = C.ochreLight; g.globalAlpha = .55; g.fillRect(cx - 60, -DH * .86, 120, 120); g.globalAlpha = 1;   // the window's light
      g.strokeRect(cx - 60, -DH * .86, 120, 120);
      g.beginPath(); g.moveTo(cx, -DH * .86); g.lineTo(cx, -DH * .86 + 120); g.moveTo(cx - 60, -DH * .86 + 60); g.lineTo(cx + 60, -DH * .86 + 60); g.stroke();
      const dy = fy + 40, top = dy - 92;
      g.fillStyle = C.umber; g.fillRect(cx - 78, top, 156, 16); g.strokeRect(cx - 78, top, 156, 16);
      g.fillStyle = C.umberDeep; g.fillRect(cx - 72, top + 16, 12, 92); g.strokeRect(cx - 72, top + 16, 12, 92); g.fillRect(cx + 60, top + 16, 12, 92); g.strokeRect(cx + 60, top + 16, 12, 92);
      g.fillStyle = C.umber; g.fillRect(cx + 10, top + 16, 50, 36); g.strokeRect(cx + 10, top + 16, 50, 36);   // a drawer
      // the typewriter
      const tx = cx - 6, ty = top;
      g.fillStyle = C.paper; g.fillRect(tx - 24, ty - 70, 48, 44); g.strokeRect(tx - 24, ty - 70, 48, 44);   // the sheet
      g.strokeStyle = C.soft; g.lineWidth = lw * .6; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(tx - 16, ty - 60 + i * 9); g.lineTo(tx + (i === 2 ? 2 : 16), ty - 60 + i * 9); g.stroke(); }
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.forestMid; g.beginPath(); g.moveTo(tx - 42, ty); g.lineTo(tx - 34, ty - 30); g.lineTo(tx + 34, ty - 30); g.lineTo(tx + 42, ty); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = C.ink; g.fillRect(tx - 38, ty - 36, 76, 8);   // the platen
      g.fillStyle = C.cream; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(tx - 24 + i * 12, ty - 9, 3.4, 0, TAU); g.fill(); }
    } else if (kind === 'piano') {
      // an upright piano, its lid up, a candle-holder, keys in cream
      g.fillStyle = C.ochreLight; g.globalAlpha = .45; g.beginPath(); g.arc(cx, -DH * .78, 62, 0, TAU); g.fill(); g.globalAlpha = 1;   // a lamp's pool
      const by = fy + 44, w2 = 82, top = by - 196;
      g.fillStyle = C.pianoBody; g.fillRect(cx - w2, top, w2 * 2, 196); g.strokeRect(cx - w2, top, w2 * 2, 196);
      g.fillStyle = '#3d3136'; g.fillRect(cx - w2 + 12, top + 14, w2 * 2 - 24, 70); g.strokeRect(cx - w2 + 12, top + 14, w2 * 2 - 24, 70);   // the front panel
      g.fillStyle = C.cream; g.fillRect(cx - w2 - 6, top + 96, w2 * 2 + 12, 24); g.strokeRect(cx - w2 - 6, top + 96, w2 * 2 + 12, 24);   // the keys
      g.fillStyle = C.ink; for (let i = 0; i < 11; i++) { if (i % 7 === 2 || i % 7 === 6) continue; g.fillRect(cx - w2 + 2 + i * 14.5, top + 96, 7, 13); }
      g.lineWidth = lw * .6; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(cx - w2 - 6 + i * 14.5 + 7, top + 109); g.lineTo(cx - w2 - 6 + i * 14.5 + 7, top + 120); g.stroke(); }
      g.lineWidth = lw;
      g.fillStyle = C.paper; g.fillRect(cx - 26, top + 30, 52, 40); g.strokeRect(cx - 26, top + 30, 52, 40);   // music on the stand
      g.strokeStyle = C.soft; g.lineWidth = lw * .5; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(cx - 20, top + 38 + i * 8); g.lineTo(cx + 20, top + 38 + i * 8); g.stroke(); }
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.umberDeep; g.fillRect(cx - 48, by - 46, 96, 14); g.strokeRect(cx - 48, by - 46, 96, 14);   // the stool
      g.fillRect(cx - 42, by - 32, 8, 32); g.fillRect(cx + 34, by - 32, 8, 32);
    } else {
      // a loaf on a board on a small table; a jar
      g.fillStyle = C.ochreLight; g.globalAlpha = .5; g.fillRect(cx - 50, -DH * .84, 100, 130); g.globalAlpha = 1; g.strokeRect(cx - 50, -DH * .84, 100, 130);
      g.beginPath(); g.moveTo(cx, -DH * .84); g.lineTo(cx, -DH * .84 + 130); g.stroke();
      const ty = fy + 40 - 92;
      g.fillStyle = C.umber; g.fillRect(cx - 70, ty, 140, 14); g.strokeRect(cx - 70, ty, 140, 14);
      g.fillStyle = C.umberDeep; g.fillRect(cx - 62, ty + 14, 10, 92); g.strokeRect(cx - 62, ty + 14, 10, 92); g.fillRect(cx + 52, ty + 14, 10, 92); g.strokeRect(cx + 52, ty + 14, 10, 92);
      g.fillStyle = C.ochreDeep; g.fillRect(cx - 56, ty - 8, 112, 8); g.strokeRect(cx - 56, ty - 8, 112, 8);   // the board
      // the loaf: a domed crust with three scores
      g.fillStyle = C.burnt; g.beginPath(); g.moveTo(cx - 46, ty - 8); g.bezierCurveTo(cx - 50, ty - 58, cx + 50, ty - 58, cx + 46, ty - 8); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = C.ochreLight; g.lineWidth = lw * 1.2;
      for (const d of [-22, 0, 22]) { g.beginPath(); g.moveTo(cx + d - 9, ty - 24); g.quadraticCurveTo(cx + d, ty - 40, cx + d + 9, ty - 34); g.stroke(); }
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.cream; g.fillRect(cx + 54 - 20, ty - 34, 22, 26); g.strokeRect(cx + 54 - 20, ty - 34, 22, 26);   // a jar
    }
    g.restore();
  }

  // what each room offers, seen through its door's window: drawn in a W0 x H0 box (the window's own px)
  const W0 = 167, H0 = 205;
  function vignette(g, kind, lw) {
    g.fillStyle = C.roomWall; g.fillRect(0, 0, W0, H0);
    g.save(); g.lineWidth = lw; g.strokeStyle = C.ink; g.lineJoin = 'round';
    if (kind === 'desk') {
      g.fillStyle = C.ochreLight; g.globalAlpha = .5; g.fillRect(18, 16, 56, 62); g.globalAlpha = 1; g.strokeRect(18, 16, 56, 62);   // a window behind
      g.fillStyle = C.umber; g.fillRect(-4, 150, W0 + 8, 18); g.strokeRect(-4, 150, W0 + 8, 18);   // the desk top
      g.fillStyle = C.umberDeep; g.fillRect(10, 168, 14, 40); g.strokeRect(10, 168, 14, 40); g.fillRect(W0 - 24, 168, 14, 40); g.strokeRect(W0 - 24, 168, 14, 40);
      const tx = 92, ty = 150;
      g.fillStyle = C.paper; g.fillRect(tx - 30, ty - 98, 60, 56); g.strokeRect(tx - 30, ty - 98, 60, 56);   // the sheet in it
      g.strokeStyle = C.soft; g.lineWidth = lw * .6; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(tx - 20, ty - 86 + i * 11); g.lineTo(tx + (i === 2 ? 0 : 20), ty - 86 + i * 11); g.stroke(); }
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.forestMid; g.beginPath(); g.moveTo(tx - 54, ty); g.lineTo(tx - 44, ty - 40); g.lineTo(tx + 44, ty - 40); g.lineTo(tx + 54, ty); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = C.ink; g.fillRect(tx - 50, ty - 48, 100, 10);   // the platen
      g.fillStyle = C.cream; for (let r = 0; r < 2; r++) for (let i = 0; i < 6 - r; i++) { g.beginPath(); g.arc(tx - 30 + i * 12 + r * 6, ty - 22 + r * 11, 3.8, 0, TAU); g.fill(); }
    } else if (kind === 'piano') {
      g.fillStyle = C.ochreLight; g.globalAlpha = .45; g.beginPath(); g.arc(120, 40, 34, 0, TAU); g.fill(); g.globalAlpha = 1;   // a lamp's pool
      g.fillStyle = C.pianoBody; g.fillRect(6, 64, W0 - 12, H0 - 60); g.strokeRect(6, 64, W0 - 12, H0 - 60);
      g.fillStyle = '#3d3136'; g.fillRect(18, 76, W0 - 36, 52); g.strokeRect(18, 76, W0 - 36, 52);
      g.fillStyle = C.paper; g.fillRect(W0 / 2 - 30, 84, 60, 38); g.strokeRect(W0 / 2 - 30, 84, 60, 38);   // the music
      g.strokeStyle = C.soft; g.lineWidth = lw * .5; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(W0 / 2 - 24, 92 + i * 8); g.lineTo(W0 / 2 + 24, 92 + i * 8); g.stroke(); }
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.cream; g.fillRect(0, 140, W0, 30); g.strokeRect(0, 140, W0, 30);   // the keys
      g.fillStyle = C.ink; for (let i = 0; i < 11; i++) { if (i % 7 === 2 || i % 7 === 6) continue; g.fillRect(10 + i * 15, 140, 8, 17); }
      g.lineWidth = lw * .6; for (let i = 1; i < 11; i++) { g.beginPath(); g.moveTo(i * 15 + 3, 157); g.lineTo(i * 15 + 3, 170); g.stroke(); }
    } else {
      g.fillStyle = C.ochreLight; g.globalAlpha = .5; g.fillRect(92, 14, 56, 62); g.globalAlpha = 1; g.strokeRect(92, 14, 56, 62);
      g.fillStyle = C.umber; g.fillRect(-4, 156, W0 + 8, 18); g.strokeRect(-4, 156, W0 + 8, 18);   // the table
      g.fillStyle = C.ochreDeep; g.fillRect(22, 144, 124, 12); g.strokeRect(22, 144, 124, 12);     // the board
      const cx = 84, ty = 144;
      g.fillStyle = C.burnt; g.beginPath(); g.moveTo(cx - 56, ty); g.bezierCurveTo(cx - 62, ty - 72, cx + 62, ty - 72, cx + 56, ty); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = C.ochreLight; g.lineWidth = lw * 1.3;
      for (const d of [-26, 0, 26]) { g.beginPath(); g.moveTo(cx + d - 11, ty - 30); g.quadraticCurveTo(cx + d, ty - 50, cx + d + 11, ty - 42); g.stroke(); }
      g.strokeStyle = C.paper; g.lineWidth = lw * 1.1; g.globalAlpha = .8;   // warm from the oven
      for (const d of [-20, 6, 30]) { g.beginPath(); g.moveTo(cx + d, ty - 70); g.bezierCurveTo(cx + d - 10, ty - 84, cx + d + 10, ty - 92, cx + d, ty - 106); g.stroke(); }
      g.globalAlpha = 1; g.strokeStyle = C.ink;
    }
    g.restore();
  }

  // the leaf: a panelled door with a glazed upper panel; open u (0-1 -> 0-74 deg) swings it in on the hinge side (the
  // free edge recedes). lit 0 = dark glass; 1 = the room's offer seen through it; between = the flash as it lights.
  function leafQuad(hinge, ang) {
    const xh = hinge * DW / 2, dir = -hinge, c = Math.cos(ang), p = Math.sin(ang) * .2, eye = EYE - BASE;
    const xf = xh + dir * DW * c, top = -DH + (eye + DH) * p, bot = eye * p;
    return { h0: [xh, -DH], h1: [xh, 0], f0: [xf, top], f1: [xf, bot] };
  }
  const qpt = (q, u, v) => { const a = [lerp(q.h0[0], q.f0[0], u), lerp(q.h0[1], q.f0[1], u)], b = [lerp(q.h1[0], q.f1[0], u), lerp(q.h1[1], q.f1[1], u)]; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v)]; };
  const WIN = [.14, .07, .86, .45];
  function leaf(g, D, ang, handleTurn, lw, lit) {
    const q = leafQuad(D.hinge, ang), shade = Math.sin(ang) * .32;
    const col = mix(D.colour, C.ink, shade), deep = mix(D.deep, C.ink, shade);
    g.save(); g.lineJoin = 'round'; g.strokeStyle = C.ink; g.lineWidth = lw;
    const poly = pts => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); };
    g.fillStyle = col; poly([q.h0, q.f0, q.f1, q.h1]); g.fill(); g.stroke();
    // the lower recessed panel
    const [u0, v0, u1, v1] = [.14, .53, .86, .93];
    g.fillStyle = deep; poly([qpt(q, u0, v0), qpt(q, u1, v0), qpt(q, u1, v1), qpt(q, u0, v1)]); g.fill(); g.lineWidth = lw * .7; g.stroke();
    g.strokeStyle = mix(col, C.line, .35); g.lineWidth = lw * .6; poly([qpt(q, u0 + .05, v0 + .025), qpt(q, u1 - .05, v0 + .025), qpt(q, u1 - .05, v1 - .025), qpt(q, u0 + .05, v1 - .025)]); g.stroke();
    // the window: dark glass, or the offer behind it
    const w = WIN, p00 = qpt(q, w[0], w[1]), p10 = qpt(q, w[2], w[1]), p01 = qpt(q, w[0], w[3]), p11 = qpt(q, w[2], w[3]);
    g.save(); poly([p00, p10, p11, p01]); g.clip();
    if (lit > 0 && ang < .6) {
      g.save(); g.transform((p10[0] - p00[0]) / W0, (p10[1] - p00[1]) / W0, (p01[0] - p00[0]) / H0, (p01[1] - p00[1]) / H0, p00[0], p00[1]);
      vignette(g, D.room, lw * W0 / Math.max(1, Math.hypot(p10[0] - p00[0], p10[1] - p00[1])));
      g.restore();
      if (lit < 1) { g.globalAlpha = 1 - lit; g.fillStyle = C.paper; g.fillRect(-DW, -DH * 2, DW * 2, DH * 3); g.globalAlpha = 1; }
    } else {
      g.fillStyle = lit > 0 ? C.roomWall : '#2C4A3A'; g.fillRect(-DW, -DH * 2, DW * 2, DH * 3);
      g.strokeStyle = C.line; g.globalAlpha = .22; g.lineWidth = lw * 3;
      const a = qpt(q, w[0] + .1, w[3] - .05), b = qpt(q, w[2] - .3, w[1] + .04), c2 = qpt(q, w[0] + .35, w[3] - .02), d2 = qpt(q, w[2] - .05, w[1] + .2);
      g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.moveTo(c2[0], c2[1]); g.lineTo(d2[0], d2[1]); g.stroke(); g.globalAlpha = 1;
    }
    g.restore();
    g.strokeStyle = C.ink; g.lineWidth = lw; poly([p00, p10, p11, p01]); g.stroke();
    g.strokeStyle = mix(col, C.line, .35); g.lineWidth = lw * .6; poly([qpt(q, w[0] - .03, w[1] - .015), qpt(q, w[2] + .03, w[1] - .015), qpt(q, w[2] + .03, w[3] + .015), qpt(q, w[0] - .03, w[3] + .015)]); g.stroke();
    g.strokeStyle = C.ink;
    // the lever handle near the free edge: a brass rose and a lever pointing to the hinge; turned = rotated down
    const H = qpt(q, .87, .515), k = Math.cos(ang) * .7 + .3;
    g.lineWidth = lw;
    g.fillStyle = C.ochre; g.beginPath(); g.ellipse(H[0], H[1], 12 * k, 14, 0, 0, TAU); g.fill(); g.stroke();
    const la = (D.hinge < 0 ? Math.PI : 0) + (D.hinge < 0 ? -1 : 1) * handleTurn * .7, L = 46 * k;
    g.save(); g.translate(H[0], H[1]); g.rotate(la);
    rr(g, -6, -7, L + 6, 14, 7); g.fillStyle = C.ochre; g.fill(); g.stroke();
    g.fillStyle = C.ochreLight; g.fillRect(4, -4, L - 10, 3);
    g.restore();
    g.restore();
    return { handle: H, q };
  }

  // door i in the wall. o.s = the shrink (frame pinches in: x by s, y by s^.75, anchored on the threshold).
  function door(g, i, o) {
    o = o || {}; const D = DOORS[i], lw = o.lw || LW, s = o.s == null ? 1 : o.s, sx = s, sy = Math.pow(s, .75);
    const open = clamp(o.open || 0, 0, 1), ajar = o.ajar || 0, ang = Math.max(open * 74, ajar * 14) * Math.PI / 180;
    g.save(); g.translate(D.x, BASE); g.scale(sx, sy);
    const l2 = lw / Math.sqrt(sx * sy);
    // the room (only where the leaf has moved)
    g.save(); g.beginPath(); g.rect(-DW / 2, -DH, DW, DH); g.clip();
    if (ang > .001) room(g, D.room, D.hinge, l2);
    const lf = leaf(g, D, ang, o.handle || 0, l2, o.lit || 0);
    g.restore();
    // the casing (cream, in the wall plane, over the leaf's edges) and the head moulding
    g.lineWidth = l2; g.strokeStyle = C.ink; g.lineJoin = 'round';
    g.fillStyle = C.cream;
    g.beginPath(); g.rect(-DW / 2 - CAS, -DH - CAS, DW + CAS * 2, DH + CAS); g.rect(-DW / 2, -DH, DW, DH); g.fill('evenodd');
    g.strokeRect(-DW / 2 - CAS, -DH - CAS, DW + CAS * 2, DH + CAS); g.strokeRect(-DW / 2, -DH, DW, DH);
    g.strokeStyle = C.rule; g.lineWidth = l2 * .7; g.strokeRect(-DW / 2 - CAS * .55, -DH - CAS * .55, DW + CAS * 1.1, DH + CAS * .55);
    g.strokeStyle = C.ink; g.lineWidth = l2;
    g.fillStyle = C.cream; g.fillRect(-DW / 2 - CAS - 10, -DH - CAS - 16, DW + CAS * 2 + 20, 18); g.strokeRect(-DW / 2 - CAS - 10, -DH - CAS - 16, DW + CAS * 2 + 20, 18);
    // the threshold: a brass strip across the opening
    g.fillStyle = C.ochreDeep; g.fillRect(-DW / 2 - 4, -4, DW + 8, 12); g.strokeRect(-DW / 2 - 4, -4, DW + 8, 12);
    g.restore();
    const H = [D.x + lf.handle[0] * sx, BASE + lf.handle[1] * sy];
    return { handle: H, s, rect: { x: D.x - (DW / 2 + CAS) * sx, y: BASE - (DH + CAS) * sy, w: (DW + 2 * CAS) * sx, h: (DH + CAS) * sy } };
  }
  // where door i's handle is at shrink s (shut leaf), without drawing
  const handleAt = (i, s) => { const D = DOORS[i], sx = s, sy = Math.pow(s, .75), q = leafQuad(D.hinge, 0), H = qpt(q, .87, .515); return [D.x + H[0] * sx, BASE + H[1] * sy]; };

  // ------------------------------------------------------------------ the wall
  function wall(g, o) {
    o = o || {}; const lw = o.lw || LW, x0 = o.x0 == null ? -1600 : o.x0, x1 = o.x1 == null ? 2700 : o.x1, top = o.top == null ? -1400 : o.top;
    g.save();
    g.fillStyle = C.forest; g.fillRect(x0, top, x1 - x0, BASE - top);
    // the ceiling above the cornice
    g.fillStyle = C.forestDeep; g.fillRect(x0, top, x1 - x0, 140 - top);
    g.fillStyle = C.wainscot; g.fillRect(x0, 1012, x1 - x0, BASE - 1012);
    g.strokeStyle = C.line; g.lineWidth = lw; g.globalAlpha = .55;
    const hl = y => { g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); };
    hl(140); hl(156); hl(176);       // the cornice
    hl(330);                         // the picture rail
    hl(1000); hl(1012);              // the dado rail
    hl(1298); hl(BASE);              // the skirting
    // wainscot panels between the doors
    g.globalAlpha = .3;
    for (const [a, b] of [[-1500, 18], [342, 368], [712, 738], [1062, 2600]]) {
      for (let x = a; x + 10 < b; x += 300) { const w = Math.min(260, b - x - 20); if (w < 20) continue; g.strokeRect(x + 10, 1040, w, 230); }
    }
    g.globalAlpha = 1;
    // sconces: between the doors and beyond them
    for (const sx of [-320, 365, 715, 1400]) {
      g.strokeStyle = C.ink; g.lineWidth = lw;
      g.fillStyle = C.ochre; rr(g, sx - 8, 690, 16, 40, 4); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(sx, 710); g.lineTo(sx, 660); g.stroke();
      g.fillStyle = C.cream; g.beginPath(); g.moveTo(sx - 26, 664); g.lineTo(sx - 16, 620); g.lineTo(sx + 16, 620); g.lineTo(sx + 26, 664); g.closePath(); g.fill(); g.stroke();
      g.save(); g.globalAlpha = .08; g.fillStyle = '#FFFFFF'; g.beginPath(); g.moveTo(sx - 16, 620); g.lineTo(sx + 16, 620); g.lineTo(sx + 90, 360); g.lineTo(sx - 90, 360); g.closePath(); g.fill(); g.restore();
    }
    g.restore();
  }

  // ------------------------------------------------------------------ the carpet and the worn path
  // the worn path: stations on the thresholds (X, z = 0: the door centres) and loops between them. Each track is a
  // quadratic in floor coords given by its ends and its APEX (the deepest point, toward the camera), so the loops come
  // forward into the hall: the shallow ones read in the wide, the deep ones only once the camera pulls back.
  const STN = { d0: [190, 0], d1: [540, 0], d2: [890, 0] };
  const TRACKS = [
    { a: 'd0', b: 'd1', apex: [362, 150], w: 1 }, { a: 'd1', b: 'd2', apex: [716, 140], w: 1 },
    { a: 'd0', b: 'd1', apex: [350, 330], w: .85 }, { a: 'd1', b: 'd2', apex: [728, 310], w: .85 },
    { a: 'd0', b: 'd2', apex: [536, 470], w: .8 }, { a: 'd2', b: 'd0', apex: [548, 640], w: .7 },
  ];
  const viaOf = T => { const A = STN[T.a], B = STN[T.b]; return T.via || [2 * T.apex[0] - (A[0] + B[0]) / 2, 2 * T.apex[1] - (A[1] + B[1]) / 2]; };
  // (TRACKS: the first design's six loops. Their footprint, reach and contrast are kept: WORN, below, roughens them.)

  // WORN (revision, 18 Dec 2026, second pass): the first design's path, as wide, as light and reaching as far down the
  // carpet, made irregular the way feet make it. Built once from a fixed seed (no Math.random: the same carpet every
  // frame). Laid as before: each pass drawn opaque on a layer and put down at its alpha, so the wear is one surface.
  //   paths    three trips along each TRACK, none concentric: each starts and ends at its own spot on the threshold
  //            (+-60), its deepest point moved (+-16 to 44 in X, more for the deep loops), wobbling (two sines), its
  //            width varying along it (a slow swell and a little roughness, so the edges are not clean)
  //   strands  a few stray scuffs: narrow worn strands peeling off the lanes (six)
  //   patches  a worn patch in front of each door, ragged ellipses where she turned to tap it
  //   scuffs   pivot arcs (light) and drag marks (dark) on the patches
  //   prints   faint shoe prints (ball and heel, dark: the pile pressed flat) along the main line, the two shallow
  //            lanes desk door -> piano door -> bread door, both ways (they read in the close part of the pullback)
  const WORN = (function () {
    let s = 8008 >>> 0;
    const R = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const r = (a, b) => a + (b - a) * R();
    const paths = [], strands = [], patches = [], scuffs = [], prints = [];
    const JIT = [[16, 12, 1], [44, 30, .8], [38, 34, .86]];     // apex jitter in X and z, width
    for (const T of TRACKS) JIT.forEach(([jx, jz, ww], v) => {
      const A = STN[T.a], B = STN[T.b], depthK = .6 + T.apex[1] / 400;
      const a = [A[0] + r(-60, 60), r(-6, 8)], b = [B[0] + r(-60, 60), r(-6, 8)];
      const apex = [T.apex[0] + r(-jx, jx) * depthK, T.apex[1] + r(-jz, jz) * depthK];
      const via = [2 * apex[0] - (a[0] + b[0]) / 2, 2 * apex[1] - (a[1] + b[1]) / 2];
      const pts = quadPts(a, via, b, 40);
      const f1 = r(1.2, 2.6), f2 = r(4, 8), p1 = r(0, TAU), p2 = r(0, TAU), ax = r(4, 9) * depthK, az = r(3, 8) * depthK;
      const f3 = r(1.5, 4), p3 = r(0, TAU), f4 = r(2, 4), p4 = r(0, TAU), base = .75 + .25 * T.w * ww, w = [], lit = [];
      pts.forEach((p, i) => {
        const u = i / (pts.length - 1), taper = Math.min(1, u * 6, (1 - u) * 6);
        p[0] += ax * (Math.sin(u * f1 * TAU + p1) * .7 + Math.sin(u * f2 * TAU + p2) * .3) * taper;
        p[1] += az * (Math.sin(u * f1 * TAU + p2) * .6 + Math.sin(u * f2 * TAU + p1) * .4) * taper;
        w.push(base * (1 + .22 * Math.sin(u * f3 * TAU + p3)) * r(.88, 1.12));
        lit.push(v < 2 && Math.sin(u * f4 * TAU + p4) > -.75);  // the most-trodden line, broken here and there
      });
      paths.push({ pts, w, lit, main: v === 0 && T.apex[1] < 200 });
    });
    // stray strands: narrow worn scuffs peeling off the lanes
    for (let k = 0; k < 6; k++) {
      const P = paths[Math.floor(R() * 12)], i = 6 + Math.floor(R() * 28), p = P.pts[i], q = P.pts[i + 1];
      let ang = Math.atan2(q[1] - p[1], q[0] - p[0]) + (R() < .5 ? 1 : -1) * r(.18, .4);
      const len = r(60, 130), bend = r(-.004, .004), pts = [], w = [];
      let x = p[0], z = p[1];
      for (let j = 0; j <= 12; j++) { pts.push([x, z]); w.push(r(.2, .3) * Math.min(1, (12 - j) / 4 + .25)); x += Math.cos(ang) * len / 12; z += Math.sin(ang) * len / 12; ang += bend * len / 12; }
      strands.push({ pts, w });
    }
    // where she turned: a worn patch in front of each door, with pivot scuffs and drags
    [190, 540, 890].forEach(X => {
      for (let k = 0; k < 4; k++) patches.push({ X: X + r(-80, 80), z: r(16, 48), rx: r(70, 115), rz: r(24, 42), rot: r(-.25, .25), wob: r(.12, .24), ph: r(0, TAU) });
      for (let k = 0; k < 5; k++) {                          // pivot arcs: a shoe turning on the spot
        const cx = X + r(-70, 70), cz = r(18, 70), rad = r(18, 40), a0 = r(0, TAU), sp = r(.9, 2.1), pts = [];
        for (let j = 0; j <= 10; j++) { const u = a0 + sp * j / 10; pts.push([cx + Math.cos(u) * rad, cz + Math.sin(u) * rad * .8]); }
        scuffs.push({ pts, w: r(4, 6), alpha: r(.3, .45), dark: false });
      }
      for (let k = 0; k < 4; k++) {                          // drag marks: the toe dragged as she pushed off
        const cx = X + r(-90, 90), cz = r(20, 80), ang = r(-.5, .5) + (R() < .5 ? 0 : Math.PI), len = r(30, 60), bend = r(-7, 7), pts = [];
        for (let j = 0; j <= 6; j++) { const u = j / 6; pts.push([cx + Math.cos(ang) * len * u - Math.sin(ang) * bend * Math.sin(u * Math.PI), cz + Math.sin(ang) * len * u * .6 + Math.cos(ang) * bend * Math.sin(u * Math.PI)]); }
        scuffs.push({ pts, w: r(3.5, 5.5), alpha: r(.24, .36), dark: true });
      }
    });
    // shoe prints along the main line (the two shallow lanes' first trips), both ways, left and right
    for (const P of paths.filter(P => P.main)) {
      const L = P.pts, len = []; let acc = 0;
      L.forEach((p, i) => { if (i) acc += Math.hypot(p[0] - L[i - 1][0], p[1] - L[i - 1][1]); len.push(acc); });
      const at = d => { let i = 1; while (i < L.length - 1 && len[i] < d) i++; const u = (d - len[i - 1]) / ((len[i] - len[i - 1]) || 1), p = L[i - 1], q = L[i]; return { X: p[0] + (q[0] - p[0]) * u, z: p[1] + (q[1] - p[1]) * u, a: Math.atan2(q[1] - p[1], q[0] - p[0]) }; };
      for (const way of [1, -1]) for (let d = way > 0 ? 40 : 72, n = 0; d < acc - 40; d += r(58, 72), n++) {
        if (R() < .18) continue;                             // a print scuffed out
        const Q = at(d), side = (n % 2 ? 1 : -1), off = side * 12 + way * 13, a = Q.a + (way < 0 ? Math.PI : 0) + r(-.16, .16) + side * .08;
        const nx = -Math.sin(Q.a), nz = Math.cos(Q.a), cx = Q.X + nx * off, cz = Q.z + nz * off, ca = Math.cos(a), sa = Math.sin(a);
        prints.push({ alpha: r(.34, .5), parts: [
          { X: cx + ca * 14, z: cz + sa * 14, rx: 15, rz: 11, rot: a, wob: .05, ph: d },           // the ball and toe
          { X: cx - ca * 17, z: cz - sa * 17, rx: 9.5, rz: 8.5, rot: a, wob: .05, ph: d + 1 }] });  // the heel, a gap between
      }
    }
    return { paths, strands, patches, scuffs, prints };
  })();
  // draw(L) on an offscreen layer with g's transform, then lay it on g at alpha (g's clip applies)
  let LAYER = null;
  function layer(g, draw, alpha) {
    const cv = g.canvas;
    if (!LAYER || LAYER.width !== cv.width || LAYER.height !== cv.height) { LAYER = document.createElement('canvas'); LAYER.width = cv.width; LAYER.height = cv.height; }
    const L = LAYER.getContext('2d');
    L.setTransform(1, 0, 0, 1, 0, 0); L.clearRect(0, 0, LAYER.width, LAYER.height);
    L.setTransform(g.getTransform()); draw(L);
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = alpha; g.drawImage(LAYER, 0, 0); g.restore();
  }
  function quadPts(a, v, b, n) { const r = []; for (let i = 0; i <= n; i++) { const u = i / n, m = 1 - u; r.push([m * m * a[0] + 2 * m * u * v[0] + u * u * b[0], m * m * a[1] + 2 * m * u * v[1] + u * u * b[1]]); } return r; }
  function band(g, pts, width, on) {
    // a worn band along floor points, its width in floor units (one number, or one a point) in perspective; on: which
    // points it is drawn at (optional)
    for (let i = 1; i < pts.length; i++) {
      if (on && !(on[i] && on[i - 1])) continue;
      const p0 = floorPt(pts[i - 1][0], pts[i - 1][1]), p1 = floorPt(pts[i][0], pts[i][1]), F = floorScale((pts[i][1] + pts[i - 1][1]) / 2);
      const w = typeof width === 'number' ? width : (width[i] + width[i - 1]) / 2;
      g.lineWidth = w * F; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke();
    }
  }
  function carpet(g, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save();
    g.beginPath(); g.rect(-20000, BASE, 40000, 40000); g.clip();   // the floor only: nothing crosses a threshold
    g.fillStyle = C.carpet; g.fillRect(-20000, BASE, 40000, 40000);
    // the pile: short strokes on a floor grid, sparser far away
    g.strokeStyle = C.carpetPile; g.lineCap = 'round';
    for (let zi = 0; zi < 34; zi++) {
      const z = 12 + zi * 24 - (zi > 20 ? (zi - 20) * 6 : 0);
      if (z > 900) break;
      for (let xi = -60; xi < 120; xi++) {
        const X = xi * 46 + ((zi * 7) % 3) * 15, [x, y] = floorPt(X, z), F = floorScale(z);
        if (x < -2600 || x > 3700) continue;
        g.lineWidth = 2.2 * F; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 3 * F, y - 5 * F); g.stroke();
      }
    }
    // the border: an ochre double line just in front of the wall
    g.strokeStyle = C.ochreDeep; g.globalAlpha = .7;
    for (const z of [22, 30]) { const a = floorPt(-3000, z), b = floorPt(4000, z); g.lineWidth = 2.6 * floorScale(z); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    g.globalAlpha = 1;
    // the skid streaks (the cold open): two trainer streaks along z 96 and 116, from the left to skidX
    if (o.skid > 0) {
      const xe = o.skidX == null ? STN.mark[0] : o.skidX;
      g.strokeStyle = C.worn; g.globalAlpha = .55 * o.skid;
      for (const z of [92, 116]) band(g, [[-1400, z], [xe - 300, z], [xe - 40, z]], 10);
      g.globalAlpha = 1;
    }
    // the worn path (revision, 18 Dec 2026): the first design's wide light lanes, door to door and far down the carpet,
    // roughened (WORN): three passes as before, each laid opaque on a layer and put down at its alpha: the soft outer
    // edge (66), the worn lane (40) with the patches at the doors, the most-trodden line (18, broken up); then the
    // pivot scuffs, the drag marks and the shoe prints on top. Everything stops on its threshold (the clip).
    if (o.worn > 0) {
      const A = o.worn, W = (P, k) => P.w.map(m => m * k);
      const pass = (col, k, alpha, extra) => layer(g, L => {
        L.strokeStyle = col; L.fillStyle = col; L.lineCap = 'round'; L.lineJoin = 'round';
        for (const P of WORN.paths) band(L, P.pts, W(P, k));
        extra(L);
      }, alpha * A);
      pass(C.worn, 66, .2, L => {
        for (const S of WORN.strands) band(L, S.pts, W(S, 66 * .8));
        for (const B of WORN.patches) { floorBlob(L, Object.assign({}, B, { rx: B.rx * 1.25, rz: B.rz * 1.3 })); L.fill(); }
      });
      pass(C.worn, 40, .5, L => {
        for (const S of WORN.strands) band(L, S.pts, W(S, 40));
        for (const B of WORN.patches) { floorBlob(L, B); L.fill(); }
      });
      layer(g, L => {
        L.strokeStyle = C.wornLight; L.fillStyle = C.wornLight; L.lineCap = 'round'; L.lineJoin = 'round';
        for (const P of WORN.paths) band(L, P.pts, W(P, 18), P.lit);
        for (const B of WORN.patches) { floorBlob(L, Object.assign({}, B, { rx: B.rx * .45, rz: B.rz * .45 })); L.fill(); }
      }, .22 * A);
      g.lineCap = 'round'; g.lineJoin = 'round';
      for (const S of WORN.scuffs) {
        g.strokeStyle = S.dark ? C.wornEdge : C.wornLight; g.globalAlpha = S.alpha * A;
        const pts = S.pts.map(p => floorPt(p[0], p[1])), F = floorScale(S.pts[0][1]);
        g.lineWidth = S.w * F; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
      }
      for (const S of WORN.prints) {
        g.fillStyle = C.wornEdge; g.globalAlpha = S.alpha * A;
        for (const e of S.parts) { floorBlob(g, e); g.fill(); }
      }
      g.globalAlpha = 1;
    }
    g.restore();
  }
  // an ellipse on the floor {X, z, rx, rz, rot, wob?, ph?}, its edge a little ragged (wob), in perspective
  function floorBlob(g, e) {
    g.beginPath();
    for (let i = 0; i <= 28; i++) {
      const u = i / 28 * TAU, k = 1 + (e.wob || 0) * (Math.sin(u * 3 + (e.ph || 0)) * .6 + Math.sin(u * 5 + (e.ph || 0) * 1.7) * .4);
      const x = Math.cos(u) * e.rx * k, z = Math.sin(u) * e.rz * k, c = Math.cos(e.rot || 0), s = Math.sin(e.rot || 0);
      const p = floorPt(e.X + x * c - z * s, e.z + x * s + z * c);
      i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]);
    }
    g.closePath();
  }

  // ------------------------------------------------------------------ the clock
  function clock(g, x, y, r, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.translate(x, y);
    if (o.ring) { const a = (o.ring > .5 ? 1 : -1) * .025; g.rotate(a); }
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
      g.save(); g.rotate(turns * TAU);
      g.fillStyle = col; g.beginPath(); g.moveTo(-wid / 2, len * .12); g.lineTo(-wid * .3, -len); g.lineTo(wid * .3, -len); g.lineTo(wid / 2, len * .12); g.closePath(); g.fill();
      g.lineWidth = lw * .7; g.strokeStyle = C.ink; g.stroke(); g.restore();
    };
    hand(o.hour == null ? 7 / 12 : o.hour, r * .42, r * .075, C.ink);
    hand(o.min == null ? 0 : o.min, r * .62, r * .05, C.ink);
    if (o.sec != null) { g.save(); g.rotate(o.sec * TAU); g.strokeStyle = C.terracotta; g.lineWidth = Math.max(lw, r * .016); g.beginPath(); g.moveTo(0, r * .14); g.lineTo(0, -r * .72); g.stroke(); g.restore(); }
    g.fillStyle = C.terracotta; g.beginPath(); g.arc(0, 0, r * .045, 0, TAU); g.fill(); g.lineWidth = lw * .6; g.stroke();
    g.restore();
    // the chime's strike marks, outside the case
    if (o.ring) {
      g.save(); g.strokeStyle = C.line; g.lineCap = 'round'; g.lineWidth = Math.max(4, r * .035);
      for (const sd of [-1, 1]) for (let j = 0; j < 3; j++) {
        const a = (sd < 0 ? Math.PI : 0) + (j - 1) * .42, r0 = r * 1.14, r1 = r * (1.3 + (j === 1 ? .1 : 0));
        g.beginPath(); g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.stroke();
      }
      g.restore();
    }
  }

  // ------------------------------------------------------------------ the study screen
  function symbol(g, kind, x, y, r, col) {
    if (!kind) return;
    g.save(); g.fillStyle = col; g.beginPath();
    if (kind === 'circle') g.arc(x, y, r, 0, TAU);
    else if (kind === 'triangle') { g.moveTo(x, y - r * 1.08); g.lineTo(x + r * 1.06, y + r * .78); g.lineTo(x - r * 1.06, y + r * .78); g.closePath(); }
    else { g.rect(x - r * .86, y - r * .86, r * 1.72, r * 1.72); }
    g.fill(); g.restore();
  }
  function flatDoor(g, x, base, w, h, o) {
    o = o || {}; const lw = o.lw || LW, col = o.colour || C.slate, open = clamp(o.open || 0, 0, 1), s = o.s == null ? 1 : o.s;
    g.save(); g.translate(x, base); g.scale(s, s);
    const X0 = -w / 2, Y0 = -h;
    // the inside of the room: the colour, lightened; its symbol small, where the cursor clicks
    if (open > 0) {
      g.fillStyle = mix(col, C.paper, .68); rr(g, X0, Y0, w, h, 14); g.fill();
      symbol(g, o.symbol, 0, -h * .5, w * .13, mix(col, C.paper, .25));
    }
    // the door: narrows to its hinge (the left edge) as it opens
    const dw = w * (1 - open * .82);
    g.fillStyle = col; rr(g, X0, Y0, dw, h, 14); g.fill();
    if (open < .5) symbol(g, o.symbol, X0 + dw / 2, -h * .62, Math.min(w * .17, dw * .3), C.paper);
    g.lineWidth = lw; g.strokeStyle = C.ink;
    if (open > 0) { rr(g, X0, Y0, w, h, 14); g.stroke(); }
    rr(g, X0, Y0, dw, h, 14); g.stroke();
    if (o.hover) { g.strokeStyle = C.ink; g.lineWidth = lw * 2.2; rr(g, X0 - 12, Y0 - 12, w + 24, h + 24, 22); g.stroke(); }
    g.restore();
    return { cx: x, cy: base - h * s / 2, inside: [x + w * .12 * s, base - h * .5 * s] };
  }
  function cursor(g, x, y, s, o) {
    o = o || {}; const lw = o.lw || LW, k = s * (o.press ? .86 : 1);
    g.save(); g.translate(x, y); g.scale(k, k); g.rotate(-.08);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 64); g.lineTo(15, 50); g.lineTo(27, 76); g.lineTo(38, 71); g.lineTo(26, 46); g.lineTo(46, 46); g.closePath();
    g.fillStyle = C.paper; g.fill(); g.lineJoin = 'round'; g.lineWidth = lw * 1.6 / k; g.strokeStyle = C.ink; g.stroke();
    g.restore();
    if (o.press) {
      g.save(); g.strokeStyle = C.ink; g.lineWidth = lw * 1.4; g.lineCap = 'round';
      for (const a of [-2.4, -1.7, -1.0]) { g.beginPath(); g.moveTo(x + Math.cos(a) * 22 * s, y + Math.sin(a) * 22 * s); g.lineTo(x + Math.cos(a) * 40 * s, y + Math.sin(a) * 40 * s); g.stroke(); }
      g.restore();
    }
  }
  function coin(g, x, y, r, o) {
    o = o || {}; const lw = o.lw || LW;
    g.save(); g.lineWidth = lw; g.strokeStyle = C.ink;
    g.fillStyle = C.ochreDeep; g.beginPath(); g.ellipse(x, y + r * .16, r, r * .42, 0, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = C.ochre; g.beginPath(); g.ellipse(x, y, r, r * .42, 0, 0, TAU); g.fill(); g.stroke();
    g.strokeStyle = C.ochreLight; g.lineWidth = lw * .8; g.beginPath(); g.ellipse(x, y, r * .66, r * .26, 0, 0, TAU); g.stroke();
    g.restore();
  }
  // a pile of n coins: a stack and a few beside it (fixed layout, seeded by position)
  const PILE = [[0, 0], [-34, 6], [32, 8], [-2, -14], [-30, -8], [30, -6], [0, -28], [-16, -22], [18, -22], [0, -42]];
  function coinPile(g, x, y, n, o) {
    o = o || {}; const r = o.r || 30; let top = y;
    for (let i = 0; i < Math.min(n, PILE.length); i++) { coin(g, x + PILE[i][0] * r / 30, y + PILE[i][1] * r / 30, r, o); top = Math.min(top, y + PILE[i][1] * r / 30); }
    return top;
  }

  // ------------------------------------------------------------------ type: the source card
  // At the size of Short 05's card (Lato 34 px, one line, 64 px tall; x, y top left): the authors and year in 900, the
  // part in 700 after a slash. o.t (s since it starts): it wipes on over 3 drawings, its words appear whole once it is
  // done (never a partial word). o.pulse: a scale for a beat, from its left edge. o.fill: the card (default cream).
  function sourceCard(g, x, y, o) {
    o = o || {}; const lw = o.lw || LW, SANS = '"Lato", "Inter", "Helvetica Neue", Arial, sans-serif';
    const wipe = o.t == null ? 1 : clamp((Math.floor(o.t * 12 + 1e-6) + 1) / 3, 0, 1);
    if (wipe <= 0) return { x, y, w: 0, h: 0 };
    const a = o.main || '', b = o.part ? ' / ' + o.part : '', size = 34;
    g.save();
    if (o.pulse && o.pulse !== 1) { g.translate(x, y + 32); g.scale(o.pulse, o.pulse); g.translate(-x, -(y + 32)); }
    g.font = `900 ${size}px ${SANS}`; const wa = g.measureText(a).width; g.font = `700 ${size}px ${SANS}`; const wb = g.measureText(b).width;
    const w = wa + wb + 48, h = 64;
    g.save(); g.beginPath(); g.rect(x - 4, y - 4, (w + 8) * wipe, h + 8); g.clip();
    g.fillStyle = o.fill || C.cream; g.fillRect(x, y, w, h); g.strokeStyle = C.ink; g.lineWidth = lw * .6; g.strokeRect(x, y, w, h);
    g.fillStyle = C.ochre; g.fillRect(x, y, 8, h);
    g.restore();
    if (wipe >= 1) {
      g.fillStyle = C.ink; g.textBaseline = 'middle'; g.textAlign = 'left';
      g.font = `900 ${size}px ${SANS}`; g.fillText(a, x + 26, y + h / 2 + 1);
      g.fillStyle = '#4A4550'; g.font = `700 ${size}px ${SANS}`; g.fillText(b, x + 26 + wa, y + h / 2 + 1);
    }
    g.restore();
    return { x, y, w, h };
  }

  POPW.short08 = { C, BASE, EYE, DW, DH, CAS, DOORS, STN, TRACKS, WORN, viaOf, sourceCard, floorPt, floorScale, wall, carpet, door, handleAt, clock, symbol, flatDoor, cursor, coin, coinPile, mix };
})(typeof window !== 'undefined' ? window : globalThis);
