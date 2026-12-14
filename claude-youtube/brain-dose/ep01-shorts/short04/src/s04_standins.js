/*!
 * s04_standins.js: the Short 04 page's stand-ins (owner: the Short 04 director). Every piece here is a placeholder for
 * a teammate's kit piece (Cast: short04/kit/people.js, POPP.short04; Sets: short04/kit/world.js, POPW.short04) and
 * records itself with S04.standin(name) each time it draws, so the renderer lists what is still provisional and a board
 * panel prints its own stand-ins in the bottom chrome. The page calls these through ST.*; when a kit piece lands, the
 * page calls the kit instead and the stand-in stops being drawn.
 *
 * Loads after pop_world.js, pop_people.js, bd_research.js, s04_timing.js and s04_common.js. Page px, 1080 x 1920, in g's
 * current transform; lw passes through (2.75 px on screen: a page that pushes in passes 2.75 / k).
 * Deterministic: no Math.random, no clock; motion only from the arguments.
 *
 *   ST.C                         the colours (editorial; anger = terracotta #C4553D)
 *   ST.sphere(g, x, y, r, o)     the terracotta sphere (o.squash [sx, sy], o.outline, o.alpha)
 *   ST.sam(g, o) -> info         Sam through POPP.figure; o.hold {x, y, r} wraps his arms round a sphere (drawn between
 *                                his body and his near arm); o.outline = the memory look (cream line, no fill)
 *   ST.visitor(g, o), ST.person(g, who, o)   the visitor and the participants / passers-by (POPP variants)
 *   ST.face(g, x, y, r, mood)    a stimulus face: mood -1 angry .. 0 neutral .. 1 happy
 *   ST.teaRoom(g, o), ST.cup(g, x, y, s, o), ST.door(g, o), ST.table(g, o)
 *   ST.monitor, ST.desk, ST.pwBubble, ST.city, ST.conveyor, ST.heap, ST.memoryFrame, ST.handoffMini
 *   ST.label(g, lines, x, y, o), ST.year, ST.name, ST.splitLabel, ST.finding, ST.sourceCard(g, n, x, y, o) -> box
 *   ST.footer(g)                 the frame's stand-in list in the bottom chrome (y 1846-1900)
 */
(function (root) {
  'use strict';
  const S04 = root.S04, POPP = root.POPP;
  const LW = 2.75;
  const C = {
    forest: '#23432F', forestDeep: '#1C3626', forestLine: '#2E5640', ochre: '#D8A84E', ochreDeep: '#B98C3A',
    paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC', ink: '#1B1820', soft: '#6B6470', rule: '#D9D1BF',
    terra: '#C4553D', terraDeep: '#A2442F', terraHi: '#CF6449', slate: '#5F7FA0', slateDeep: '#4D6A88',
    plum: '#7B5E8C', moss: '#8A8A45', burnt: '#D9783F', charcoal: '#3D3F45', skin: '#C98B62',
  };
  const mark = n => S04.standin(n);
  const TAU = Math.PI * 2;

  // ------------------------------------------------------------------ the sphere (Sets: POPW.short04.sphere)
  function sphere(g, x, y, r, o) {
    o = o || {}; mark('sphere (Sets)');
    const lw = o.lw || LW, sq = o.squash || [1, 1];
    g.save(); g.translate(x, y); g.scale(sq[0], sq[1]);
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    g.beginPath(); g.arc(0, 0, r, 0, TAU);
    if (o.outline) { if (o.fill) { g.fillStyle = o.fill; g.fill(); } g.strokeStyle = o.ink || C.line; g.lineWidth = lw / Math.min(sq[0], sq[1]); g.setLineDash([lw * 4, lw * 3]); g.stroke(); g.restore(); return { x, y, r }; }
    g.fillStyle = C.terraDeep; g.fill();
    g.save(); g.clip();
    g.fillStyle = C.terra; g.beginPath(); g.arc(-r * .1, -r * .12, r * .97, 0, TAU); g.fill();
    g.fillStyle = C.terraHi; g.beginPath(); g.ellipse(-r * .42, -r * .44, r * .2, r * .12, -.7, 0, TAU); g.fill();
    g.restore();
    g.beginPath(); g.arc(0, 0, r, 0, TAU); g.strokeStyle = C.ink; g.lineWidth = lw / Math.min(sq[0], sq[1]); g.stroke();
    g.restore();
    return { x, y, r };
  }

  // ------------------------------------------------------------------ people (Cast: POPP.short04)
  const VARIANTS = {};
  function spec(who) {
    if (VARIANTS[who]) return VARIANTS[who];
    const V = (id, ch) => POPP.variant(id, ch);
    const plainB = c => ({ color: c || C.charcoal, lines: '#25272b', stripe: undefined });
    const s = {
      visitor: V('dex', { hat: { type: 'none' }, top: { type: 'cardigan', color: C.moss, inner: C.cream, buttons: C.cream }, bottom: plainB(), expr: 'disgust' }),
      pA: V('lena', { top: { color: C.slate }, bottom: plainB(), socks: { color: C.cream }, shoes: { color: C.ink, sole: C.ink, stripe: C.ink } }),
      pB: V('mo', { top: { color: C.ochre, print: C.cream }, bottom: plainB(C.charcoal), socks: { color: C.cream } }),
      pC: V('bo', { top: { color: C.plum, stripe: C.cream }, bottom: plainB(), socks: { color: C.cream } }),
      pD: V('dex', { hat: { type: 'none' }, top: { color: C.burnt, inner: C.cream, buttons: C.cream }, bottom: plainB() }),
    };
    s.pE = V('mo', { top: { color: C.slate, print: C.cream }, bottom: plainB(C.charcoal), socks: { color: C.cream } });
    s.passer1 = s.pB; s.passer2 = s.pA; s.passer3 = s.pD; s.passer4 = s.pC; s.passer5 = s.pE;
    Object.assign(VARIANTS, s);
    return VARIANTS[who];
  }
  // a figure with an optional sphere held in its arms: back layer, body, the sphere, the near arm
  function holdFigure(g, who, o, tag) {
    mark(tag);
    const lw = o.lw || LW;
    const base = Object.assign({ lw }, o);
    delete base.hold; delete base.outline; delete base.alpha; delete base.reach; delete base.fill;
    // the memory look: cream line; o.fill (the field colour) keeps it opaque, so outlines that overlap stay readable
    if (o.outline) Object.assign(base, { absent: true, absentColor: C.line }, o.fill ? { absentFill: o.fill } : {});
    g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha;
    try { return holdInner(g, who, o, base, lw); } finally { g.restore(); }
  }
  function holdInner(g, who, o, base, lw) {
    if (!o.hold) return POPP.figure(g, who, base);
    const h = o.hold, f = o.facing || 1;
    // cradle: the near hand under the front of the sphere, the far hand round its far top (hidden by it)
    const reach = { reachF: [h.x + f * h.r * .30, h.y + h.r * .78], reachB: [h.x + f * h.r * .62, h.y - h.r * .40] };
    const oo = Object.assign({}, base, reach, o.reach || {});
    POPP.figure(g, who, Object.assign({}, oo, { layer: 'back' }));
    POPP.figure(g, who, Object.assign({}, oo, { layer: 'body' }));
    sphere(g, h.x, h.y, h.r, { lw, outline: h.outline, fill: h.outline ? o.fill : null, squash: h.squash });
    return POPP.figure(g, who, Object.assign({}, oo, { layer: 'arms' }));
  }
  const sam = (g, o) => holdFigure(g, 'sam', o, 'Sam s04 poses (Cast)');
  const visitor = (g, o) => holdFigure(g, spec('visitor'), o, 'visitor (Cast)');
  const person = (g, who, o) => holdFigure(g, spec(who), o, (/^passer/.test(who) ? 'passers-by' : 'participants') + ' (Cast)');

  // ------------------------------------------------------------------ the stimulus face (Cast: POPP.short04.face)
  function face(g, x, y, r, mood, o) {
    o = o || {}; mark('stimulus faces (Cast)');
    const lw = o.lw || LW, m = mood || 0, ang = Math.max(0, -m), hap = Math.max(0, m);
    g.save(); g.translate(x, y);
    // hair cap and head
    g.fillStyle = ang > .5 ? C.terra : C.skin; g.strokeStyle = C.ink; g.lineWidth = lw;
    g.beginPath(); g.ellipse(0, 0, r * .86, r, 0, 0, TAU); g.fill(); g.stroke();
    g.fillStyle = '#3B2A22'; g.beginPath(); g.ellipse(0, -r * .55, r * .84, r * .5, 0, Math.PI, TAU); g.fill();
    // eyes
    g.fillStyle = C.ink;
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * r * .32, -r * .05, r * .075, r * .1, 0, 0, TAU); g.fill(); }
    // brows: angry down and in; happy up
    g.lineWidth = lw * 2.2; g.lineCap = 'round';
    for (const s of [-1, 1]) {
      g.beginPath();
      const yo = -r * .28 - hap * r * .08, tilt = ang * r * .16 - hap * r * .04;
      g.moveTo(s * r * .5, yo - tilt); g.lineTo(s * r * .16, yo + tilt); g.stroke();
    }
    // mouth: angry a hard flat line down at the corners, happy a smile
    g.lineWidth = lw * 1.8; g.beginPath();
    const my = r * .45, mw = r * .3;
    if (hap > 0) { g.moveTo(-mw, my - hap * r * .08); g.quadraticCurveTo(0, my + hap * r * .26, mw, my - hap * r * .08); }
    else { g.moveTo(-mw, my + ang * r * .1); g.quadraticCurveTo(0, my - ang * r * .14, mw, my + ang * r * .1); }
    g.stroke();
    g.restore();
  }

  // ------------------------------------------------------------------ the tea room (Sets: POPW.short04.teaRoom)
  // forest field, cream line art; table top y 1190, x 360-960; cup at x 600; a door on the right x 850-1050, y 520-1560;
  // floor y 1560; a lamp over the table. Returns anchors + front().
  const TEA = { tableTop: 1190, tableX0: 360, tableX1: 960, cupX: 600, ped: 715, floor: 1560, door: { x0: 850, x1: 1050, y0: 520, y1: 1560 }, seat: { x: 250, y: 1345 } };
  function teaRoom(g, o) {
    o = o || {}; mark('tea room (Sets)');
    const lw = o.lw || LW;
    g.save(); g.fillStyle = C.forest; g.fillRect(-400, -400, 1880, 2720);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    // skirting and floor
    g.beginPath(); g.moveTo(-400, TEA.floor); g.lineTo(1480, TEA.floor); g.stroke();
    g.beginPath(); g.moveTo(-400, TEA.floor - 46); g.lineTo(TEA.door.x0 - 6, TEA.floor - 46); g.stroke();
    // a picture frame on the wall (empty: no text), left
    g.strokeRect(70, 520, 210, 260); g.strokeRect(92, 542, 166, 216);
    g.beginPath(); g.moveTo(106, 740); g.lineTo(160, 660); g.lineTo(196, 704); g.lineTo(222, 676); g.lineTo(244, 740); g.stroke();
    // the hanging lamp over the table
    g.beginPath(); g.moveTo(660, -400); g.lineTo(660, 700); g.stroke();
    g.fillStyle = C.forest; g.beginPath(); g.moveTo(606, 780); g.lineTo(632, 700); g.lineTo(688, 700); g.lineTo(714, 780); g.closePath(); g.fill(); g.stroke();
    // the door (on the right wall): frame, then the leaf swung open (door 1) toward the room, hinge on the right
    door(g, o.door == null ? 0 : o.door, lw);
    g.restore();
    return {
      anchors: TEA,
      front(gg) { table(gg || g, { lw, cupJostle: o.cupJostle || 0, steam: o.steam, t: o.t, cupClink: o.cupClink }); },
    };
  }
  function door(g, open, lw) {
    const D = TEA.door, w = D.x1 - D.x0;
    g.save(); g.strokeStyle = C.line; g.lineWidth = lw;
    // the opening (dark when open) and the frame
    g.fillStyle = C.forestDeep; g.fillRect(D.x0, D.y0, w, D.y1 - D.y0);
    g.fillStyle = '#16291D'; if (open > 0) g.fillRect(D.x0, D.y0, w, D.y1 - D.y0);
    g.strokeRect(D.x0 - 16, D.y0 - 16, w + 32, D.y1 - D.y0 + 16);
    // the leaf: shut = flat in the frame; open = foreshortened toward the left, hinge at x1
    const lw2 = w * Math.cos(open * 1.25);
    g.fillStyle = C.forestLine;
    g.beginPath(); g.moveTo(D.x1, D.y0); g.lineTo(D.x1 - lw2, D.y0 + open * 30); g.lineTo(D.x1 - lw2, D.y1 + open * 10); g.lineTo(D.x1, D.y1); g.closePath(); g.fill(); g.stroke();
    // panels and the handle (ochre brass)
    if (lw2 > 40) {
      const px = t => D.x1 - lw2 * t;
      g.beginPath(); g.moveTo(px(.18), D.y0 + 70 + open * 26); g.lineTo(px(.82), D.y0 + 70 + open * 26); g.lineTo(px(.82), D.y0 + 470 + open * 22); g.lineTo(px(.18), D.y0 + 470 + open * 22); g.closePath(); g.stroke();
      g.fillStyle = C.ochre; g.beginPath(); g.arc(px(.86), D.y0 + 560 + open * 20, 11, 0, TAU); g.fill(); g.stroke();
    }
    g.restore();
  }
  function table(g, o) {
    o = o || {}; const lw = o.lw || LW, y = TEA.tableTop;
    g.save(); g.strokeStyle = C.ink; g.lineWidth = lw; g.lineJoin = 'round';
    // a café table seen side-on: a paper top slab, one pedestal, a foot
    g.fillStyle = C.paper; g.beginPath(); g.rect(TEA.tableX0, y, TEA.tableX1 - TEA.tableX0, 26); g.fill(); g.stroke();
    g.fillStyle = C.ochreDeep; g.beginPath(); g.rect(TEA.ped - 15, y + 26, 30, TEA.floor - 18 - y - 26); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(TEA.ped, TEA.floor - 10, 120, 12, 0, 0, TAU); g.fill(); g.stroke();
    g.restore();
    cup(g, TEA.cupX, y, 1.15, { lw, jostle: o.cupJostle || 0, steam: o.steam, t: o.t });
  }
  // the cup on its saucer; origin = the saucer's base on the table top. jostle: a drawing index of the rattle (1..), 0 still
  function cup(g, x, y, s, o) {
    o = o || {}; mark('cup and saucer (Sets)');
    const lw = o.lw || LW, j = o.jostle || 0;
    const dx = [0, 7, -6, 4, -2, 1][j % 6] || 0, rot = [0, .09, -.07, .05, -.02, .01][j % 6] || 0, lift = [0, 8, 2, 5, 0, 1][j % 6] || 0;
    g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = C.ink; g.lineWidth = lw / s; g.lineJoin = 'round';
    // saucer
    g.fillStyle = C.paper; g.beginPath(); g.ellipse(0, -5, 74, 9, 0, 0, TAU); g.fill(); g.stroke();
    // cup (slate with a cream band), handle on Sam's side (left)
    g.translate(dx, -10 - lift); g.rotate(rot);
    g.fillStyle = C.slate; g.beginPath(); g.moveTo(-46, -78); g.lineTo(46, -78); g.quadraticCurveTo(44, -8, 26, 0); g.lineTo(-26, 0); g.quadraticCurveTo(-44, -8, -46, -78); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = C.cream; g.beginPath(); g.rect(-45, -62, 90, 12); g.fill();
    g.beginPath(); g.moveTo(-46, -78); g.lineTo(46, -78); g.stroke();
    g.beginPath(); g.ellipse(-56, -46, 16, 20, 0, Math.PI * .5, Math.PI * 1.5); g.lineWidth = lw * 2.4 / s; g.strokeStyle = C.slate; g.stroke();
    g.lineWidth = lw / s; g.strokeStyle = C.ink; g.beginPath(); g.ellipse(-56, -46, 24, 27, 0, Math.PI * .5, Math.PI * 1.5); g.stroke();
    // tea surface tilt (a slosh line) when jostled
    if (j) { g.strokeStyle = C.ink; g.beginPath(); g.moveTo(-36, -70 + dx); g.lineTo(36, -70 - dx); g.stroke(); }
    g.restore();
    // steam: three cream wisps, stepped on 2s from o.t
    if (o.steam) {
      const d = Math.floor((o.t || 0) * 12 + 1e-6) % 6;
      g.save(); g.translate(x, y - 105 * s); g.strokeStyle = C.line; g.lineWidth = lw * 1.2; g.lineCap = 'round';
      for (let i = 0; i < 3; i++) {
        const ox = (i - 1) * 22, ph = (d + i * 2) % 6;
        g.globalAlpha = .85; g.beginPath();
        for (let k = 0; k <= 8; k++) { const yy = -k * 12 - ph * 3, xx = ox + Math.sin(k * .9 + ph) * 7; if (!k) g.moveTo(xx, yy); else g.lineTo(xx, yy); }
        g.stroke();
      }
      g.restore();
    }
  }

  // ------------------------------------------------------------------ research canvases (Sets)
  function canvasField(g) { g.save(); g.fillStyle = C.cream; g.fillRect(-400, -1000, 1880, 4000); g.restore(); }
  function monitor(g, x, y, w, h, o) {
    o = o || {}; mark('research canvas (Sets)');
    const lw = o.lw || LW;
    g.save(); g.strokeStyle = C.ink; g.lineWidth = lw; g.lineJoin = 'round';
    g.fillStyle = C.ink; g.beginPath(); g.roundRect(x - w / 2 - 14, y - h / 2 - 14, w + 28, h + 28, 14); g.fill();
    g.fillStyle = C.paper; g.fillRect(x - w / 2, y - h / 2, w, h);
    g.fillStyle = C.ink; g.fillRect(x - 12, y + h / 2 + 14, 24, 56); g.fillRect(x - 70, y + h / 2 + 66, 140, 14);
    g.restore();
  }
  function desk(g, x0, x1, y, o) {
    const lw = (o && o.lw) || LW;
    g.save(); g.strokeStyle = C.ink; g.lineWidth = lw; g.fillStyle = C.ochre;
    g.beginPath(); g.rect(x0, y, x1 - x0, 18); g.fill(); g.stroke();
    g.fillStyle = C.ochreDeep; g.fillRect(x1 - 40, y + 18, 16, 260); g.strokeRect(x1 - 40, y + 18, 16, 260);
    g.restore();
  }
  // the password: masked dots only (no letters or digits), n of them filled, in a thought bubble
  function pwBubble(g, x, y, s, o) {
    o = o || {}; mark('password bubble (Sets)');
    const lw = o.lw || LW, n = o.n == null ? 6 : o.n, w = 250 * s, h = 92 * s;
    g.save(); g.strokeStyle = C.ink; g.lineWidth = lw; g.fillStyle = C.paper;
    g.beginPath(); g.roundRect(x - w / 2, y - h / 2, w, h, h / 2); g.fill(); g.stroke();
    // the trail of little circles toward the head (o.to)
    if (o.to) { for (let i = 1; i <= 2; i++) { const u = i / 3, px = x + (o.to[0] - x) * u * .9, py = y + h / 2 + (o.to[1] - y - h / 2) * u; g.beginPath(); g.arc(px, py, (9 - i * 3) * s + 2, 0, TAU); g.fill(); g.stroke(); } }
    // a padlock and the masked field
    g.fillStyle = C.ink; g.fillRect(x - w / 2 + 26 * s, y - 4 * s, 30 * s, 26 * s);
    g.beginPath(); g.arc(x - w / 2 + 41 * s, y - 6 * s, 10 * s, Math.PI, TAU); g.lineWidth = lw * 1.4; g.stroke(); g.lineWidth = lw;
    for (let i = 0; i < 6; i++) {
      const cx = x - w / 2 + 84 * s + i * 27 * s;
      g.beginPath(); g.arc(cx, y + 2 * s, 8.5 * s, 0, TAU);
      if (i < n) { g.fillStyle = o.hot ? C.terra : C.ink; g.fill(); } else { g.strokeStyle = C.rule; g.stroke(); g.strokeStyle = C.ink; }
    }
    g.restore();
  }

  // ------------------------------------------------------------------ the city (Sets)
  function city(g, o) {
    o = o || {}; mark('city (Sets)');
    const lw = o.lw || LW, G = o.ground || 1420;
    g.save(); g.fillStyle = C.ochre; g.fillRect(-400, -400, 1880, 2720);
    g.strokeStyle = C.forest; g.lineWidth = lw; g.lineJoin = 'round';
    // far skyline (flat forest line), windows as plain rectangles; no signs, no text
    const B = [[-20, 640, 230], [210, 520, 170], [380, 700, 200], [580, 560, 190], [770, 660, 160], [930, 590, 190]];
    for (const [x, top, w] of B) {
      g.fillStyle = '#C99A45'; g.fillRect(x, top, w, G - 300 - top); g.strokeRect(x, top, w, G - 300 - top);
      for (let yy = top + 40; yy < G - 360; yy += 70) for (let xx = x + 24; xx < x + w - 40; xx += 52) g.strokeRect(xx, yy, 26, 36);
    }
    // the far pavement and the near pavement
    g.beginPath(); g.moveTo(-400, G - 300); g.lineTo(1480, G - 300); g.stroke();
    g.fillStyle = '#C99A45'; g.fillRect(-400, G - 300, 1880, 26); g.strokeRect(-400, G - 300, 1880, 26);
    g.beginPath(); g.moveTo(-400, G); g.lineTo(1480, G); g.stroke();
    for (let x = -60; x < 1200; x += 180) { g.beginPath(); g.moveTo(x, G + 40); g.lineTo(x + 90, G + 40); g.stroke(); }
    g.restore();
    return { ground: G, far: G - 300 };
  }

  // ------------------------------------------------------------------ the replay machine (Sets: the conveyor)
  const BELT = { y: 1300, x0: 90, x1: 990, r: 74 };
  function conveyor(g, o) {
    o = o || {}; mark('conveyor (Sets)');
    const lw = o.lw || LW, ph = o.phase || 0;
    g.save(); g.fillStyle = C.slate; g.fillRect(-400, -400, 1880, 2720);
    g.strokeStyle = C.line; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
    // the floor in front of the machine
    g.beginPath(); g.moveTo(-400, 1490); g.lineTo(1480, 1490); g.stroke();
    // what stands behind the machine (the heap): o.behind(g), drawn before the belt so the belt hides its base
    if (o.behind) { g.save(); o.behind(g); g.restore(); }
    // legs and frame
    for (const x of [200, 540, 880]) { g.beginPath(); g.moveTo(x, BELT.y + 2 * BELT.r); g.lineTo(x, 1490); g.stroke(); }
    // the belt: top run and bottom run between the drums, slats moving left by phase
    g.fillStyle = C.slateDeep;
    g.beginPath(); g.moveTo(BELT.x0, BELT.y); g.lineTo(BELT.x1, BELT.y); g.arc(BELT.x1, BELT.y + BELT.r, BELT.r, -Math.PI / 2, Math.PI / 2); g.lineTo(BELT.x0, BELT.y + 2 * BELT.r); g.arc(BELT.x0, BELT.y + BELT.r, BELT.r, Math.PI / 2, Math.PI * 1.5); g.closePath(); g.fill(); g.stroke();
    g.save(); g.beginPath(); g.rect(BELT.x0, BELT.y - 2, BELT.x1 - BELT.x0, 26); g.clip();
    const sp = 60, off = ((ph * sp / 3) % sp + sp) % sp;   // one click = a third of a slat
    for (let x = BELT.x1 - off + sp; x > BELT.x0 - sp; x -= sp) { g.beginPath(); g.moveTo(x, BELT.y); g.lineTo(x, BELT.y + 22); g.stroke(); }
    g.restore();
    g.beginPath(); g.moveTo(BELT.x0, BELT.y + 22); g.lineTo(BELT.x1, BELT.y + 22); g.stroke();
    // drums with spokes that turn with the phase; the ratchet (ochre brass) on the right drum
    for (const x of [BELT.x0, BELT.x1]) {
      g.fillStyle = C.slate; g.beginPath(); g.arc(x, BELT.y + BELT.r, BELT.r - 18, 0, TAU); g.fill(); g.stroke();
      for (let k = 0; k < 4; k++) { const a = -ph * .27 + k * Math.PI / 2; g.beginPath(); g.moveTo(x, BELT.y + BELT.r); g.lineTo(x + Math.cos(a) * (BELT.r - 22), BELT.y + BELT.r + Math.sin(a) * (BELT.r - 22)); g.stroke(); }
    }
    g.fillStyle = C.ochre; g.strokeStyle = C.ink;
    g.beginPath(); const rx = BELT.x1, ry = BELT.y + BELT.r;
    for (let k = 0; k < 12; k++) { const a = -ph * TAU / 12 + k * TAU / 12; g.lineTo(rx + Math.cos(a) * 34, ry + Math.sin(a) * 34); g.lineTo(rx + Math.cos(a + .26) * 24, ry + Math.sin(a + .26) * 24); }
    g.closePath(); g.fill(); g.stroke();
    // the pawl
    g.beginPath(); g.moveTo(rx - 70, ry - 60); g.lineTo(rx - 22, ry - 30); g.lineWidth = lw * 2; g.stroke();
    g.restore();
    return { belt: BELT };
  }
  // the heap of produced spheres behind the belt, growing up from its base (y) round x: a mound, widest at the bottom
  function heap(g, x, y, n, o) {
    o = o || {}; mark('heap of spheres (Sets)'); const r = o.r || 46, P = [];
    const rows = [5, 4, 4, 3, 2, 1];
    let k = 0;
    for (let row = 0; row < rows.length && k < n; row++) { const m = rows[row]; for (let i = 0; i < m && k < n; i++, k++) P.push([x + (i - (m - 1) / 2) * r * 1.9 + (row % 2) * r * .3, y - r - row * r * 1.6]); }
    for (const p of P) sphere(g, p[0], p[1], r, { lw: o.lw });
  }

  // ------------------------------------------------------------------ the memory frame (Sets) and the handoff in it
  function handoffMini(g, x, y, s, o) {
    o = o || {};
    // a tiny line drawing of the incident: a figure hands a terracotta sphere to a seated figure at a table
    g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = C.ink; g.lineWidth = (o.lw || LW) / s; g.lineCap = 'round'; g.lineJoin = 'round';
    const u = o.u == null ? 1 : o.u;   // 0 = held by the visitor, 1 = in the seated figure's arms
    // table
    g.beginPath(); g.moveTo(-30, 40); g.lineTo(80, 40); g.moveTo(25, 40); g.lineTo(25, 90); g.stroke();
    // seated figure (left)
    g.beginPath(); g.arc(-70, -40, 16, 0, TAU); g.stroke();
    g.beginPath(); g.moveTo(-70, -24); g.lineTo(-76, 40); g.lineTo(-40, 44); g.lineTo(-40, 90); g.stroke();
    // standing figure (right), the visitor
    g.beginPath(); g.arc(110, -80, 16, 0, TAU); g.stroke();
    g.beginPath(); g.moveTo(110, -64); g.lineTo(112, 30); g.lineTo(100, 90); g.moveTo(112, 30); g.lineTo(124, 90); g.stroke();
    const sx = 72 + (-38 - 72) * u, sy = -10 + (-6 + 10) * u;
    g.beginPath(); g.moveTo(110, -50); g.lineTo(sx + 18, sy); g.moveTo(-70, -10); g.lineTo(sx - 16, sy + 8); g.stroke();
    g.restore();
    sphere(g, x + sx * s, y + sy * s, 24 * s, { lw: o.lw });
  }
  function memoryFrame(g, x, y, w, h, o) {
    o = o || {}; mark('memory frame (Sets)');
    const lw = o.lw || LW, open = o.open || 0;
    g.save(); g.strokeStyle = C.ink; g.lineWidth = lw;
    const half = (side) => {
      g.save();
      const sx = side * open * (w * .3);
      g.translate(sx, 0);
      g.beginPath(); g.rect(side < 0 ? x - w / 2 : x, y - h / 2, w / 2, h); g.clip();
      g.fillStyle = o.edge || C.ochre; g.fillRect(x - w / 2 - 20, y - h / 2 - 20, w + 40, h + 40);
      g.fillStyle = C.paper; g.fillRect(x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32);
      if (o.content) o.content(g, x, y, w - 32, h - 32);
      g.restore();
    };
    if (open > 0) { half(-1); half(1); }
    else {
      g.fillStyle = o.edge || C.ochre; g.fillRect(x - w / 2, y - h / 2, w, h);
      g.fillStyle = C.paper; g.fillRect(x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32);
      if (o.content) { g.save(); g.beginPath(); g.rect(x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32); g.clip(); o.content(g, x, y, w - 32, h - 32); g.restore(); }
      g.strokeRect(x - w / 2, y - h / 2, w, h); g.strokeRect(x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32);
    }
    g.restore();
  }

  // ------------------------------------------------------------------ type (Sets: labels, names, findings, cards)
  function font(g, w, px, fam) { g.font = `${w} ${px}px ${fam || 'Lato'}, sans-serif`; }
  function track(g, em) { if ('letterSpacing' in g) g.letterSpacing = em + 'em'; }
  // a term board: cream, ink edge, forest caps; t = s since the cue (3-drawing drop-in), null = at rest
  function label(g, lines, x, y, o) {
    o = o || {}; mark('labels (Sets)');
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6);
    if (d < 0) return null;
    const px = o.size || 64, lh = px * 1.08, pad = 26;
    g.save(); font(g, 900, px); track(g, .04);
    const w = Math.max(...lines.map(s => g.measureText(s).width)) + pad * 2, h = lines.length * lh + pad * 1.2;
    const drop = [-36, 10, -3][d] || 0, rot = [.05, -.02, .006][d] || 0, sc = [1.06, .98, 1][d] || 1;
    g.translate(x, y + drop); g.rotate(rot); g.scale(sc, sc);
    g.fillStyle = C.cream; g.strokeStyle = C.ink; g.lineWidth = LW;
    g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.fill(); g.stroke();
    g.fillStyle = C.ochre; g.fillRect(-w / 2 + pad, h / 2 - 14, w * .38, 6);
    g.fillStyle = C.forest; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    lines.forEach((s, i) => g.fillText(s, 0, -h / 2 + pad * .55 + lh * (i + .8)));
    g.restore();
    return { x: x - w / 2, y: y - h / 2, w, h };
  }
  function year(g, text, x, y, o) {
    o = o || {}; mark('names and 2008 (Sets)');
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6); if (d < 0) return;
    g.save(); font(g, 900, o.size || 150); track(g, .02); g.textAlign = o.align || 'center'; g.fillStyle = o.colour || C.forest;
    const sc = [1.18, .96, 1][d] || 1; g.translate(x, y); g.scale(sc, sc); g.fillText(text, 0, 0); g.restore();
  }
  function name(g, text, x, y, o) {
    o = o || {}; mark('names and 2008 (Sets)');
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6); if (d < 0) return;
    g.save(); font(g, 800, o.size || 58); g.textAlign = o.align || 'center'; g.fillStyle = C.ink;
    g.globalAlpha = d === 0 ? .5 : 1; g.translate(x, y + (d === 0 ? 10 : 0)); g.fillText(text, 0, 0);
    if (d >= 1) { const w = g.measureText(text).width; g.fillStyle = C.ochre; g.fillRect(-w / 2, 14, w * Math.min(1, (d) / 3), 6); }
    g.restore();
  }
  function splitLabel(g, text, x, y, o) {
    o = o || {}; mark('split and labels (Sets)');
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6); if (d < 0) return;
    g.save(); font(g, 900, o.size || 44); track(g, .06); g.textAlign = 'center'; g.fillStyle = o.colour || C.forest;
    g.globalAlpha = d === 0 ? .5 : 1; g.fillText(text, x, y);
    const w = g.measureText(text).width; g.fillStyle = o.rule || C.ochre; g.fillRect(x - w / 2, y + 14, w, 6);
    g.restore();
  }
  // a finding: an up chevron in a terracotta disc + the text (wrapped to maxW); t = s since its cue
  function finding(g, icon, text, x, y, maxW, o) {
    o = o || {}; mark('results (Sets)');
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6); if (d < 0) return 0;
    const px = o.size || 38, lh = px * 1.12;
    g.save(); g.globalAlpha = d === 0 ? .45 : 1;
    const sc = [1.12, .97, 1][d] || 1; g.translate(x, y); g.scale(sc, sc);
    sphere(g, 30, 0, 30, {});
    g.strokeStyle = C.paper; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(17, 8); g.lineTo(30, -6); g.lineTo(43, 8); g.stroke();
    font(g, 900, px); g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'middle';
    const words = text.split(' '), L = []; let cur = '';
    for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > maxW - 80 && cur) { L.push(cur); cur = w; } else cur = tt; }
    if (cur) L.push(cur);
    L.forEach((s, i) => g.fillText(s, 80, (i - (L.length - 1) / 2) * lh));
    g.restore();
    return L.length * lh;
  }
  // the source cards, the full references exactly as page 2 gives them (Sets: BDR look). Returns the box.
  const REFS = {
    1: [['[1] ', 'tag'], ['Kelly, J. R., Iannone, N. E., & McCarty, M. K. (2016). ', 'b'], ['Emotional contagion of anger is automatic: An evolutionary explanation. ', 'r'], ['British Journal of Social Psychology, 55', 'i'], ['(1), 182–191. doi:10.1111/bjso.12134', 'r']],
    2: [['[2] ', 'tag'], ['Ray, R. D., Wilhelm, F. H., & Gross, J. J. (2008). ', 'b'], ['All in the mind’s eye? Anger rumination and reappraisal. ', 'r'], ['Journal of Personality and Social Psychology, 94', 'i'], ['(1), 133–145. doi:10.1037/0022-3514.94.1.133', 'r']],
  };
  function sourceCard(g, n, x, y, o) {
    o = o || {}; mark('source cards (Sets)');
    const px = o.size || 24, lh = Math.round(px * 1.3), W = o.w || 890, pad = 18, bar = 7, maxW = W - pad * 2 - bar;
    const fonts = { tag: `700 ${px}px Lato, sans-serif`, b: `700 ${px}px Lato, sans-serif`, r: `400 ${px}px Lato, sans-serif`, i: `italic 400 ${px}px Lato, sans-serif` };
    // lay out word by word
    const lines = [[]]; let lx = 0;
    g.save(); if ('letterSpacing' in g) g.letterSpacing = '0px';
    for (const [text, st] of REFS[n]) {
      g.font = fonts[st];
      for (const word of text.split(/(?<= )/)) {
        const w = g.measureText(word).width;
        if (lx + w > maxW && lx > 0 && word.trim()) { lines.push([]); lx = 0; }
        lines[lines.length - 1].push({ word, st, x: lx }); lx += w;
      }
    }
    const H = lines.length * lh + pad * 1.4;
    const d = o.t == null ? 9 : Math.floor(o.t * 12 + 1e-6);
    if (d >= 0) {
      const wipe = d >= 2 ? 1 : (d + 1) / 3;
      g.beginPath(); g.rect(x, y, W * wipe + 2, H + 2); g.clip();
      g.fillStyle = C.paper; g.strokeStyle = C.rule; g.lineWidth = 2; g.fillRect(x, y, W, H); g.strokeRect(x, y, W, H);
      g.fillStyle = C.ochre; g.fillRect(x, y, bar, H);
      g.textBaseline = 'alphabetic';
      lines.forEach((L, i) => L.forEach(w => { g.font = fonts[w.st]; g.fillStyle = w.st === 'tag' ? C.plum : C.ink; g.fillText(w.word, x + bar + pad + w.x, y + pad * .7 + lh * (i + .78)); }));
    }
    g.restore();
    return { x, y, w: W, h: H };
  }

  // ------------------------------------------------------------------ the frame's stand-in list (bottom chrome)
  function footer(g) {
    const L = S04.frameStandins(); if (!L.length) return;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = 'rgba(27,24,32,.78)'; g.fillRect(0, 1838, 1080, 82);
    g.font = '700 22px Lato, sans-serif'; g.fillStyle = C.ochre; g.textBaseline = 'alphabetic'; if ('letterSpacing' in g) g.letterSpacing = '0px';
    g.fillText('STAND-INS', 24, 1870);
    g.font = '400 20px Lato, sans-serif'; g.fillStyle = C.line;
    const words = L.join(' · ').split(' '); let cur = '', row = 0;
    for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > 900 && cur) { g.fillText(cur, 150, 1870 + row * 26); row++; cur = w; } else cur = tt; }
    if (cur) g.fillText(cur, 150, 1870 + row * 26);
    g.restore();
  }

  root.ST = { C, LW, TEA, BELT, sphere, sam, visitor, person, face, teaRoom, door, table, cup, canvasField, monitor, desk, pwBubble,
    city, conveyor, heap, handoffMini, memoryFrame, label, year, name, splitLabel, finding, sourceCard, footer, REFS };
})(typeof window !== 'undefined' ? window : globalThis);
