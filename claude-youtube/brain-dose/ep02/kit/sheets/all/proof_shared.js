/* kit/sheets/all/proof_shared.js: section A's tests. Every test draws ONLY things that exist without Episode 02 (the
 * shared rig on its default figure 'sam' and the other shared cast, the shared world, BDR), so the page with every kit
 * loaded and the page with none must give the same pixels and the same returned values. Loaded by proof_page.js.
 * (These are the only drawings of 'sam' in this folder: he is the control, not a stand-in for anybody.)
 * Each test: P.test(name, (g, note) => ...): g is a fresh 1920 x 1080 canvas on paper; note(s) adds a returned value
 * (serialised) or a caught error to what is compared. Palettes: POPW 'editorial', POPP 'bright', as the act pages run.
 */
(function () {
  'use strict';
  const P = window.PROOF, W = 1920, H = 1080;
  const BG = { night: '#26334A', forest: '#23432F', cream: '#F3E6C8', paper: '#FAF6EC', slate: '#5F7FA0', moss: '#8A8A45', plum: '#7B5E8C' };
  const fill = (g, c) => { g.fillStyle = c; g.fillRect(0, 0, W, H); };
  const tryIt = (note, label, f) => { try { const r = f(); if (r !== undefined) note(label + ' = ' + P.ser(r)); return r; } catch (e) { note('ERR ' + label + ': ' + (e && e.message || e)); return null; } };
  const SHARED_POSES = Object.keys(POPP._POSES).filter(n => !/^e2_/.test(n));
  const seatOf = (pose, d) => (POPP._POSES[pose].keys[d] || {}).seat;

  // 1. every drawing of every shared pose on sam, facing right and facing left (scale .3, 40 to a canvas)
  const ALL = []; for (const p of SHARED_POSES) for (let d = 0; d < POPP._POSES[p].keys.length; d++) ALL.push([p, d]);
  const PER = 40;
  for (const facing of [1, -1]) for (let k = 0; k * PER < ALL.length; k++) {
    const part = ALL.slice(k * PER, (k + 1) * PER);
    P.test('poses on sam, facing ' + facing + ', ' + part[0][0] + '#' + part[0][1] + ' to ' + part[part.length - 1][0] + '#' + part[part.length - 1][1], (g, note) => {
      fill(g, k % 2 ? BG.night : BG.cream);
      part.forEach(([p, d], i) => { const x = (i % 10) * 192 + 96, y = Math.floor(i / 10) * 270 + 250;
        tryIt(note, p + '#' + d, () => { const r = POPP.figure(g, 'sam', Object.assign({ pose: p, drawing: d, x, y, scale: 0.3, facing }, seatOf(p, d) ? { seat: 48 } : null)); return r && [r.head, r.handF, r.handB, r.footF, r.footB]; }); });
    });
  }
  // 2. sam at the episode's size (.93), by time, both facings; three times
  const BIG = ['stand', 'walk', 'stand_v2', 'phone_v2', 'sit_phone', 'sit', 'reach_shoes', 'shrug', 'turnaround', 'look_up_v2'].filter(p => POPP._POSES[p]);
  for (const t0 of [0.4, 1.3, 2.75]) P.test('sam at scale .93, t ' + t0, (g, note) => {
    fill(g, BG.forest);
    BIG.forEach((p, i) => { const seated = seatOf(p, 0);
      tryIt(note, p, () => POPP.figure(g, 'sam', Object.assign({ pose: p, t: t0 + i * 0.31, x: 110 + i * 188, y: 1010, scale: 0.93, facing: i % 2 ? -1 : 1 }, seated ? { seat: 150, table: { h: 250 } } : null))); });
  });
  // 3. every shared cast id (aliases too): a strip of poses each, by time; the dogs on their own poses
  const STRIP = SHARED_POSES.filter((_, i) => i % 8 === 0).slice(0, 12);
  Object.keys(POPP.cast).forEach((id, n) => P.test('shared cast: ' + id, (g, note) => {
    fill(g, [BG.night, BG.moss, BG.plum, BG.forest][n % 4]);
    const dog = !!POPP.cast[id].dog, list = dog ? POPP.dogPoses : STRIP;
    list.forEach((p, i) => { const x = (i % 6) * 320 + 160, y = Math.floor(i / 6) * 520 + 480;
      tryIt(note, id + ' ' + p, () => { const r = POPP.figure(g, id, Object.assign({ pose: p, t: 1.25 + i * 0.37, x, y, scale: 0.55, facing: i % 2 ? -1 : 1 }, !dog && seatOf(p, 0) ? { seat: 90 } : null)); return r && r.head; }); });
  }));
  // 4. the rig's option paths
  P.test('rig options: seats, tables, aims, layers, mods, views, look, lw, a variant, hands, a board', (g, note) => {
    fill(g, BG.paper);
    const F = (label, who, o) => tryIt(note, label, () => { const r = POPP.figure(g, who, o); return r && [r.head, r.handF, r.handB]; });
    F('sit_table h', 'sam', { pose: 'sit_table', t: 0.5, x: 200, y: 900, scale: 0.8, seat: 300, table: { h: 380 } });
    F('sit_table anchor', 'sam', { pose: 'sit_table', drawing: 0, seat: { x: 420, y: 760, floor: 960 }, table: { top: 640 }, scale: 0.8 });
    F('aim', 'sam', { pose: 'stand_v2', drawing: 0, x: 640, y: 1000, scale: 0.7, mod: { aF: { at: 'aim', s: 'grip', b: 1 } }, aimF: [740, 500] });
    F('mod head', 'sam', { pose: 'stand_v2', drawing: 1, x: 860, y: 1000, scale: 0.6, facing: -1, mod: { head: { tilt: 12 } } });
    F('view front', 'sam', { pose: 'stand_v2', drawing: 0, x: 1060, y: 1000, scale: 0.6, view: 'front' });
    F('view back', 'sam', { pose: 'stand_v2', drawing: 0, x: 1150, y: 560, scale: 0.4, view: 'back' });
    F('look expr', 'sam', { pose: 'stand_v2', drawing: 1, x: 1240, y: 1000, scale: 0.6, look: 1, expr: 'blank' });
    for (const layer of ['back', 'body', 'arms']) F('layer ' + layer, 'sam', { pose: 'stand', t: 3.5, offset: 7, x: 1420, y: 1000, scale: 0.6, layer });
    F('variant lw', POPP.variant('sam', { id: 'proof_v', seed: 7, top: { color: '#D9783F' } }), { pose: 'walk', t: 0.75, x: 1620, y: 1000, scale: 0.6, lw: 4 });
    for (const st of POPP.shoeStates('sam')) F('shoes ' + st, 'sam', { pose: 'stand', drawing: 0, x: 100 + 150 * POPP.shoeStates('sam').indexOf(st), y: 420, scale: 0.35, shoes: st });
    POPP.HAND_SHAPES.forEach((s, i) => tryIt(note, 'hand ' + s, () => POPP.hand(g, 1500 + (i % 4) * 100, 80 + Math.floor(i / 4) * 100, s, { size: 70, angle: -30 + i * 9, skin: POPP.cast.sam.skin, facing: i % 2 ? -1 : 1, lw: 3 })));
    tryIt(note, 'board', () => POPP.board(g, 1760, 620, { scale: 0.5 }));
  });
  // 5. the diners from above, and the rig's numbers
  P.test('rig: topdown poses and its numbers', (g, note) => {
    fill(g, BG.forest);
    const ids = ['sam', 'friend', 'guard', 'dex', 'rosa', 'mo', 'lena'].filter(id => POPP.cast[id]);
    POPP.tdPoses.forEach((p, i) => ids.slice(0, 4).forEach((id, j) => tryIt(note, 'td ' + p + ' ' + id, () => POPP.topdown(g, id, { pose: p, t: 0.4 + j * 0.3, seat: { x: 140 + i * 260, y: 150 + j * 250, side: j % 2 ? 'top' : 'bottom', facing: j % 2 ? 1 : -1 }, scale: 0.6 }))));
    for (const p of SHARED_POSES) { note('exposure ' + p + ' ' + JSON.stringify(POPP.exposure(p))); note('drawingAt ' + p + ' ' + JSON.stringify([0, 0.3, 1.1, 2.6].map(t => POPP.drawingAt(p, t, 0)))); note('drawings ' + p + ' ' + POPP.drawings(p) + ' feet ' + JSON.stringify(POPP.feetAt(p, 0))); }
    for (const id of Object.keys(POPP.cast)) tryIt(note, 'stride ' + id, () => POPP.stride(id, 'walk', 0.93));
    note('mapColor ' + ['#ffffff', '#16121a', '#c98b62', '#ff9ac3', '#F3E6C8'].map(c => POPP.mapColor(c)).join(' ') + ' editorialOf ' + ['#ff9ac3', '#7fd0ff', '#f8483a'].map(c => POPP.editorialOf(c)).join(' '));
    note('lists ' + P.ser([POPP.ids, POPP.aliases, POPP.poses, POPP.dogPoses, POPP.tdPoses, POPP.v2, POPP.ep01, POPP.EP01, POPP.FORK, POPP.shoeYellow, POPP.palette]));
  });
  // 6. every shared place (the ones Episode 01 used and the rest): default options at two times, and pushed in
  POPW.PLACES.forEach((name, n) => P.test('place: ' + name, (g, note) => {
    fill(g, BG.paper);
    const half = (x, y, o) => { g.save(); g.translate(x, y); g.scale(0.5, 0.5); g.beginPath(); g.rect(0, 0, W, H); g.clip(); tryIt(note, name + ' ' + JSON.stringify(o), () => { const R = POPW[name](g, o); if (R && R.front) R.front(); return R && { floorY: R.floorY, anchors: R.anchors, bg: R.bg, ink: R.ink, hasFront: R.hasFront }; }); g.restore(); };
    half(0, 0, { t: 0.5 }); half(960, 0, { t: 3.25, seed: 3 });
    const f = POPW.frameOn(960, 620, 1.8); half(0, 540, { t: 1.5, x: f.x, y: f.y, scale: f.scale, lw: 2.75 * f.scale });
    g.save(); g.translate(960, 540); g.scale(0.5, 0.5); g.beginPath(); g.rect(0, 0, W, H); g.clip(); tryIt(note, name + ' via place()', () => { const R = POPW.place(name, g, { t: 0.5, wobble: 0, fill: false }); return R && R.floorY; }); g.restore();
  }));
  // 7. every shared prop: (g, x, y, s, opts) at two sizes and two times, twelve to a canvas
  const PROPS = POPW.PROPS.filter(n => typeof POPW[n] === 'function' && n !== 'bubble');
  for (let k = 0; k * 12 < PROPS.length; k++) {
    const part = PROPS.slice(k * 12, (k + 1) * 12);
    P.test('props: ' + part[0] + ' to ' + part[part.length - 1], (g, note) => {
      fill(g, k % 2 ? BG.forest : BG.cream);
      part.forEach((name, i) => { const x = (i % 4) * 480, y = Math.floor(i / 4) * 360;
        g.save(); g.beginPath(); g.rect(x, y, 480, 360); g.clip();
        tryIt(note, name, () => POPW[name](g, x + 150, y + 300, 0.5, { t: 0.5 }));
        tryIt(note, name + ' small, later', () => POPW[name](g, x + 380, y + 300, 0.25, { t: 2.25, seed: 5 }));
        g.restore(); });
    });
  }
  // 8. the pieces Episode 01 called with their own options (ep01/src/*.html), and the world's helpers
  P.test('world: Episode 01\'s own calls', (g, note) => {
    fill(g, BG.forest);
    const T = (label, f) => tryIt(note, label, f);
    ['birthday', 'friday', 'tuesday', 'wedding'].forEach((kind, i) => { T('inviteCard ' + kind, () => POPW.inviteCard(g, 140 + i * 230, 200, 0.6, { kind, lw: 2.6 })); T('inviteCard wordless ' + kind, () => POPW.inviteCard(g, 140 + i * 230, 420, 0.5, { kind, words: false, pose: { rot: 0.1, sx: 1, sy: 1, skew: 0 } })); });
    [0, 0.4, 1].forEach((fade, i) => T('voucher fade ' + fade, () => POPW.voucher(g, 1100 + i * 260, 160, 0.6, { rot: -0.08, fade, lw: 2.75 })));
    ['today', 'nextMonth'].forEach((when, i) => { T('movingCard ' + when, () => POPW.movingCard(g, 1100 + i * 300, 420, 0.7, { when, rot: 0.05 })); T('movingCard signed ' + when, () => POPW.movingCard(g, 1100 + i * 300, 620, 0.5, { when, signed: true, pose: { rot: 0, sy: 0.9 } })); });
    T('lapStack', () => POPW.lapStack(g, 200, 760, 0.42, { seed: 2 })); T('lapStack n', () => POPW.lapStack(g, 420, 760, 0.42, { n: 4, seed: 5 }));
    ['shoebox', 'book', 'folder'].forEach((kind, i) => T('stackItem ' + kind, () => POPW.stackItem(g, kind, 640 + i * 150, 760, 0.42, { rot: 0.05 })));
    for (const t of [0, 0.1, 0.25, 0.4, 0.8]) { note('boxSnap ' + t + ' ' + P.ser(POPW.boxSnap(t, { settle: true }))); note('popOpen ' + t + ' ' + P.ser(POPW.popOpen(t))); note('cardPass ' + t + ' ' + P.ser(tryIt(note, 'cardPass', () => POPW.cardPass(t, {})))); }
    note('cushionShape ' + P.ser(POPW.cushionShape(0.78)) + ' frameOn ' + P.ser(POPW.frameOn(960, 606.9, 2.4)) + ' sitAt ' + P.ser(tryIt(note, 'sitAt', () => POPW.sitAt({ x: 500, y: 600, h: 150, floor: 750, facing: 1 }, POPP.cast.sam, 0.93))));
    T('appointmentBlock', () => POPW.appointmentBlock(g, 1200, 1000, 230, 160, { lw: 2.5, skew: 0.1 }));
    T('floorPlan', () => { g.save(); g.translate(1450, 760); const r = POPW.floorPlan(g, 0, 0, 380, 280, { stage: 3, k: 1, first: 2, days: 30 }); g.restore(); return r; });
    T('foldPanels', () => { g.save(); g.translate(40, 820); g.scale(0.2, 0.2); const r = POPW.foldPanels(g, a => { a.fillStyle = BG.plum; a.fillRect(0, 0, W, H); }, b => { b.fillStyle = BG.moss; b.fillRect(0, 0, W, H); }, 0.45, { n: 2, gap: BG.forest, edge: 'white', stagger: 0.25 }); g.restore(); return r; });
    T('standIn', () => POPW.standIn(g, 900, 880, 160, 120, { label: 'x' }));
    for (const name of Object.keys(POPW.fx)) [1 / 12, 4 / 12].forEach((t, i) => T('fx.' + name + ' ' + i, () => POPW.fx[name](g, 1150 + Object.keys(POPW.fx).indexOf(name) * 105, 860 + i * 110, 0.8, t, { colour: 'white', bg: 'bottle', n: 3, seed: 4 })));
  });
  P.test('world: lettering, bubbles, the table from above, colour helpers', (g, note) => {
    fill(g, BG.cream);
    const T = (label, f) => tryIt(note, label, f);
    T('title', () => POPW.title(g, 'Pop Test', 300, 160, 110, { colour: 'tomato' })); T('label', () => POPW.label(g, 'LABEL', 700, 120, 44, { colour: 'bottle' }));
    T('handwrite', () => POPW.handwrite(g, 'by hand', 1000, 140, 60, { colour: 'black' })); T('bubble', () => POPW.bubble(g, 1400, 60, 360, 180, { tail: 'left', text: 'hello', t: 0.5 }));
    T('sign sans', () => POPW.sign(g, 'Tuesday', 300, 330, 64, { weight: 900, upper: true, spacing: 2, colour: 'black' })); T('sign plaque', () => POPW.sign(g, 'A Plaque', 800, 330, 56, { font: 'plaque', colour: 'bottle', align: 'center' }));
    T('cloudTree', () => POPW.cloudTree(g, 1300, 520, 160, { seed: 3 }));
    T('tableTop', () => POPW.tableTop(g, { x: 60, y: 420, w: 900, h: 600, t: 0.5, laid: true, seats: 4, phones: 'down' }));
    T('tableTop bare', () => POPW.tableTop(g, { x: 1000, y: 620, w: 600, h: 400, t: 1.5, seats: 6, cloth: true }));
    note('col ' + ['butter', 'pink', 'white', 'black', '#FF99C2', '#123456', null].map(c => POPW.col(c, 'sky')).join(' '));
    const r = POPW.rng(7); note('rng ' + [r(), r(), r()].join(' ') + ' F12 ' + [0.1, 0.5, 1.26].map(POPW.F12).join(' ') + ' S12 ' + [0.1, 0.5, 1.26].map(POPW.S12).join(' '));
    note('tables ' + P.ser([POPW.C, POPW.PALETTES, POPW.DEFAULTS, POPW.FONT, POPW.PLACES, POPW.PROPS, POPW.EP01, POPW.GLOW, POPW.SCRIPT_FONT, POPW.palette]));
    T('bg', () => { g.save(); g.beginPath(); g.rect(1650, 300, 200, 200); g.clip(); POPW.bg(g, 'mint'); g.restore(); });
  });
  // 9. BDR: the type pieces and the pictograms
  P.test('BDR: type pieces and pictograms', (g, note) => {
    fill(g, BG.cream);
    const T = (label, f) => tryIt(note, label, f);
    T('wordmark', () => BDR.wordmark(g, 96, 130, 72, {})); T('wordmark centre', () => BDR.wordmark(g, 960, 130, 48, { align: 'center', colour: BDR.T.plum, underline: false }));
    Object.keys(BDR.TYPE).forEach((role, i) => T('label ' + role, () => BDR.label(g, 'Label ' + role + ' 42%', 96 + (i % 3) * 600, 200 + Math.floor(i / 3) * 44, { role, colour: i % 2 ? BDR.T.forest : BDR.T.ink })));
    T('tag solid', () => BDR.tag(g, 'ACTUAL REDEMPTION', 96, 540, { kind: 'solid' })); T('tag outline', () => BDR.tag(g, 'IMAGINED SCENARIO', 640, 540, { kind: 'outline', t: 0.1 }));
    [null, 0, 1 / 12, 2 / 12, 1].forEach((t, i) => T('stamp t ' + t, () => BDR.stamp(g, 'EXPIRED', 180 + i * 330, 660, { size: 56, angle: -8 + i * 3, seed: 3, t })));
    T('plaque', () => BDR.plaque(g, 96, 760, { title: 'A Title', line: 'a line in italics', w: 520 })); T('plaque t', () => BDR.plaque(g, 700, 760, { title: 'Second', line: 'another', w: 460, t: 0.1 }));
    [null, 0, 1 / 12, 0.5].forEach((t, i) => T('sourceCard t ' + t, () => BDR.sourceCard(g, 96 + (i % 2) * 900, 900 + Math.floor(i / 2) * 80, { n: 4, authors: 'Zauberman & Lynch', year: 2005, journal: 'JEP: General', detail: 'Experiment 1, n = 76', t })));
    T('sourceCard stack right', () => BDR.sourceCard(g, 1824, 620, { n: 2, authors: 'Author & Author', year: 2011, journal: 'A Journal', stack: true, align: 'right', pulse: 1.1 }));
    T('calendar', () => BDR.calendar(g, 1250, 150, 520, 380, { title: 'March', blocks: [{ day: 5, colour: BDR.T.plum, h: 0.6 }, { day: 17, colour: BDR.T.burnt }], first: 2, days: 31, today: 12, t: 1 }));
    T('calendar bare', () => BDR.calendar(g, 1250, 680, 300, 200, { weekdays: false, numbers: false, shade: [{ col: 2, colour: BDR.T.moss, alpha: 0.4 }] }));
    for (let i = 0; i < 6; i++) T('person ' + i, () => BDR.person(g, 1600 + i * 40, 880, 120 + i * 6, i % 2 ? { fill: BDR.T.forest } : { outline: true, line: BDR.T.ink, lw: 3 }));
    T('bottle', () => BDR.bottle(g, 1560, 1050, 0.55, {})); T('cushion', () => BDR.cushion(g, 1760, 1010, 0.6, {}));
    note('numbers ' + P.ser([BDR.W, BDR.H, BDR.T, BDR.TYPE, BDR.SANS, BDR.PLAQUE, BDR.CUES, BDR.BUILD, BDR.D(1.26), BDR.prog(0.5, 0.25, 4), BDR.pct(3, 7), BDR.rng(5)()]));
    tryIt(note, 'within', () => BDR.within(g, { x: 1300, y: 560, w: 192, h: 108 }, () => { g.fillStyle = BDR.T.forest; g.fillRect(0, 0, 1920, 1080); BDR.label(g, 'WITHIN', 200, 600, { role: 'label', colour: BDR.T.cream, size: 300 }); }));
    note('font ' + [BDR.font(g, 'label'), g.font, BDR.font(g, 'note', 40), g.font].join(' | ')); if ('letterSpacing' in g) g.letterSpacing = '0px';
  });
  // 10. BDR's experiment builders: the finished build and four times each, full frame; and in a box
  const BUILDERS = {
    choice: { left: { label: 'NOW' }, right: { label: 'LATER' }, tag: 'IMAGINED SCENARIO' },
    conditions: { left: { label: 'EARLIER' }, right: { label: 'LATER' }, kicker: 'TWO CONDITIONS', caption: 'THE SAME LATER OCCASION', same: 'SAME LATER OCCASION', source: { n: 1, authors: 'Shu & Gneezy', year: 2010, journal: 'JMR' } },
    loop: { steps: ['WAIT', 'RARER', 'WORTHIER', 'WAIT LONGER'], term: 'A LOOP', kicker: 'THE SPIRAL', source: { n: 2 } },
    sample: { panel: { n: 12, label: 'PANEL' }, field: { n: 40, label: 'FIELD', groups: [{ n: 25, label: 'A' }, { n: 15, label: 'B' }] }, source: { n: 3 } },
    bars: { title: 'REDEEMED', bars: [{ label: 'SHORT', k: 31, n: 100 }, { label: 'LONG', k: 6, n: 100 }], caveat: 'ONE STUDY', source: { n: 1 } },
    scale: { title: 'EXPECTED SLACK GAIN', unit: 'MEAN RATING, 1-10 SCALE', min: 1, max: 10, mid: 5, items: [{ label: 'TIME', v: 7.6 }, { label: 'MONEY', v: 5.9 }], caption: 'A CAPTION', source: {} },
  };
  for (const name of Object.keys(BUILDERS)) {
    const end = Math.max(...[].concat(...Object.values(BDR.CUES[name] || {}).map(v => [].concat(v))).filter(v => typeof v === 'number'), 1);
    [null, 0.2, end * 0.4, end * 0.8, end + 1.5].forEach((t, i) => P.test('BDR.' + name + ' t ' + (t == null ? 'none' : t.toFixed(2)), (g, note) => {
      tryIt(note, name, () => BDR[name](g, i === 2 ? { x: 240, y: 135, w: 1440, h: 810 } : null, Object.assign({}, BUILDERS[name], t == null ? null : { t })));
      if (i === 0) tryIt(note, 'checkHolds ' + name, () => BDR.checkHolds(name, BDR.CUES[name], {}));
    }));
  }
  P.test('BDR: the edge guard and the text log', (g, note) => {
    fill(g, BG.cream);
    const log0 = BDR.textLog; BDR.textLog = []; BDR.setEdge(96);
    tryIt(note, 'label at the edge', () => BDR.label(g, 'NEAR THE EDGE', 20, 80, { role: 'label' })); tryIt(note, 'label inside', () => BDR.label(g, 'WELL INSIDE', 600, 300, { role: 'label' }));
    tryIt(note, 'edgeAlpha', () => BDR.edgeAlpha(g, 10, 10, 200, 40, 'x'));
    note('log ' + P.ser(BDR.textLog)); BDR.setEdge(0); BDR.textLog = log0;
  });
})();
