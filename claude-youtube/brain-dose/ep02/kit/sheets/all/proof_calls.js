/* kit/sheets/all/proof_calls.js: the calls of the combined proof. Loaded by proof_page.js with every kit present.
 * Each call is PROOF.def(kit, fn, label, g => result, {bg, rec, ochre, full, det, keys, check, info}) and is run alone on
 * a fresh 1920 x 1080 canvas by PROOF.runSmoke: one call with the header's defaults for every exported name, then one
 * per documented value of each documented option (the others left at their defaults), then every e2_ pose of every
 * cast id at every drawing in both facings. Options and values are read from each kit file's header comment.
 *   bg      the ground under the call (a token: the place the piece belongs to)
 *   rec     'dot' (default for pieces that may show a record dot: only dots are expected) | 'any' | false (no rec at all)
 *   ochre   true = this piece is the machine or a ticket (ochre is expected); otherwise any ochre is reported
 *   full    a builder in its default full-frame layout: its words are checked against title safe and the caption band
 *   det     false = not run twice (the default is twice: section D)
 *   keys    anchors the header promises (a missing one is reported);  check(res) -> a string when something is off
 *   info    a call the headers do not document (a pose on somebody else's body): reported apart, never a failure
 * Then the frames where the five kits meet (PROOF.frames) and the meeting numbers (PROOF.meetings).
 */
(function () {
  'use strict';
  const P = window.PROOF, K = POPW.ep02, C = POPP.ep02, TOK = K.TOK, def = P.def, W = 1920, H = 1080;
  const show = v => typeof v === 'function' ? 'fn' : v === undefined ? 'undefined' : JSON.stringify(v);
  const A = (...o) => Object.assign({}, ...o);
  // a page's own callback, well behaved: whatever it sets stays inside (PROOF.fences tests what happens when it is not)
  const cb = f => function (g) { g.save(); try { return f.apply(this, arguments); } finally { g.restore(); } };
  const T = n => TOK[n];                                        // a colour VALUE (nora, family, sets and research take values)
  // one call with the defaults, then one per value of each option; a value may be [label, value]
  function vary(variants, one) {
    one('defaults', {});
    for (const k of Object.keys(variants)) for (const v of variants[k]) { const lab = v && v._pair ? v : null; one(k + ' ' + (lab ? lab[0] : show(v)), { [k]: lab ? lab[1] : v }); }
  }
  const L = (label, value) => { const a = [label, value]; a._pair = true; return a; };   // a labelled value for vary()
  const camOf = (set, name) => { const c = K[set].cams[name]; return EP.frameIn(c.px, c.py, c.z); };

  // ====================================================================================== SETS (kit/sets.js)
  const SETKEYS = {
    bedroom: ['floorY', 'anchors.chair', 'anchors.chairBack', 'anchors.stand', 'anchors.standPhone', 'anchors.pillowPhone', 'anchors.pillow', 'anchors.bedSeat', 'anchors.bedTop', 'anchors.bedside', 'anchors.window', 'anchors.blind', 'anchors.slats', 'anchors.slatGap', 'anchors.slatEnds', 'anchors.slatPair', 'anchors.underBed', 'anchors.fan', 'anchors.shelf', 'anchors.empty', 'anchors.deskSlots', 'anchors.desks', 'anchors.marks.nora', 'anchors.marks.bed', 'anchors.marks.up', 'anchors.marks.byBed', 'anchors.marks.room', 'anchors.marks.row26', 'cams.wide', 'front'],
    classroom: ['floorY', 'anchors.front', 'anchors.desks', 'anchors.boy', 'anchors.boy.seat', 'anchors.boy.top', 'anchors.list', 'anchors.board', 'anchors.marks.front', 'anchors.marks.nora12', 'anchors.marks.door', 'anchors.marks.row26', 'front'],
    ellieKitchen: ['floorY', 'anchors.ellie', 'anchors.pool', 'anchors.lamp', 'anchors.counter', 'anchors.window', 'anchors.fridge', 'anchors.marks.ellie', 'front'],
    bunkRoom: ['floorY', 'anchors.top', 'anchors.top.head', 'anchors.bottom', 'anchors.bottom.head', 'anchors.slats', 'anchors.slatLine', 'anchors.heel', 'anchors.heelSlat', 'anchors.hand', 'anchors.handSlat', 'anchors.topPillow', 'anchors.bottomPillow', 'anchors.gap', 'anchors.ladder', 'anchors.boat', 'anchors.marks.nora10', 'anchors.marks.ellie6', 'anchors.marks.floor', 'front'],
    familyKitchen: ['floorY', 'anchors.table', 'anchors.tableTop', 'anchors.cake', 'anchors.group', 'anchors.nora', 'anchors.steps', 'anchors.tickets', 'anchors.handIn', 'anchors.handIn.to', 'anchors.door', 'anchors.window', 'anchors.marks.nora', 'anchors.marks.aside', 'anchors.marks.door', 'anchors.marks.row26', 'front'],
    machineSpace: ['floorY', 'anchors.counter', 'anchors.machine', 'anchors.aside', 'anchors.console', 'anchors.beside', 'anchors.lip', 'anchors.slot', 'anchors.slotAside', 'anchors.niche', 'anchors.us', 'anchors.underCounter', 'anchors.underCounterAside', 'front'],
  };
  const sitterOf = o => (g, d) => { const boy = !!d.boy; C.classKid(g, boy ? 'boy' : d.i, A({ desk: d }, o)); };
  const SETVAR = {
    bedroom: { desks: [0, 1, 1.5, 4, true, [1, 0.5, 0, 0, 1, 0, 0, 0.25, 0]], retract: [L('0.25 with all desks', 0.25), L('0.6 with all desks', 0.6), L('1 with all desks', 1)],
      sitter: [L('classKid on each desk (the header\'s example)', (g, d) => { C.classKid(g, d.boy ? 'boy' : d.i, { seat: d.seat, table: { top: d.top.y }, scale: d.fs, facing: d.seat.facing }); }), L('Family\'s classSitter({look: 1})', 'CLASSSITTER')],
      bus: [0, 0.2, 0.5, 0.8, 1, null], busFloor: [L('false with bus .5', false)], fan: [false], phone: ['stand', 'pillow', false],
      phoneOpts: [L('{screen: "message"}', { screen: 'message' }), L('{state: "stopped"}', { state: 'stopped' })], phoneFn: [L('a callback', cb((g, a) => { g.fillStyle = TOK.ink; g.fillRect(a.x - 20, a.y - 40, 40, 80); }))], rug: [false] },
    classroom: { desks: [0, 1, 6.5, true, [1, 1, 0, 0.5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]],
      sitter: [L('classSitter({look: 1})', 'CLASSSITTER'), L('classSitter({look: 0})', 'CLASSSITTER0'), L('classSitter, the room laughs', 'CLASSLAUGH'), L('classSitter each: the boy alone', 'CLASSBOY')] },
    ellieKitchen: {}, bunkRoom: { view: ['below'] }, familyKitchen: { variant: [0, 1, 2], year: [1, 2] }, machineSpace: { niche: [false] },
  };
  const SITTERS = { CLASSSITTER: () => C.classSitter({ look: 1 }), CLASSSITTER0: () => C.classSitter({ look: 0 }), CLASSLAUGH: () => C.classSitter({ laugh: 1, t: 0.5 }), CLASSBOY: () => C.classSitter({ look: 1, each: (d, id) => id === 'boy' ? { laugh: 1, t: 0.4 } : false }) };
  const setOpts = o => { o = A(o); if (typeof o.sitter === 'string') o.sitter = SITTERS[o.sitter](); if ('retract' in o && !('desks' in o)) o.desks = true; if ('busFloor' in o) o.bus = 0.5; return o; };
  const setRun = (s, o, noFront) => g => { const R = K[s](g, setOpts(o)); if (!noFront && R.front) R.front(); return R; };
  for (const s of K.sets) {
    const o0 = { bg: K[s].field, rec: s === 'bedroom' ? 'dot' : false };
    vary(A({ t: [0, 0.5, 1.25, 3.0], seed: [5], wobble: [0], fill: [false], lw: [5], clip: [L('false, at x 240 y 135 scale .75', false)] }, SETVAR[s]), (label, o) => {
      const oo = 'clip' in o ? { clip: false, x: 240, y: 135, scale: 0.75 } : o;
      def('sets', s, s + ' ' + label, setRun(s, oo), A(o0, label === 'defaults' ? { keys: SETKEYS[s] } : null));
    });
    for (const cn of Object.keys(K[s].cams)) def('sets', s, s + ' cams.' + cn, setRun(s, A(camOf(s, cn), { lw: K.LW * camOf(s, cn).scale, t: 0.5 }, s === 'bunkRoom' && cn === 'under' ? { view: 'below' } : null)), o0);
    def('sets', s, s + ' front(g) given the context', g => { const R = K[s](g, {}); R.front(g); return R; }, o0);
    def('sets', s, s + ' draw: false (anchors only)', g => K[s](g, { draw: false }), A(o0, { check: () => null, blank: true }));
    def('sets', s, s + '.at({}) and its statics', g => { const R = K[s].at({}); return { at: R, cams: K[s].cams, floorY: K[s].floorY, field: K[s].field, ink: K[s].ink }; },
      A(o0, { blank: true, check: r => { const D = K[s](document.createElement('canvas').getContext('2d'), {}); return P.ser(D.anchors) === P.ser(r.at.anchors) ? null : '.at() anchors differ from the drawn set\'s'; } }));
    def('sets', 'setGuides', 'setGuides over ' + s, g => { const R = K[s](g, {}); R.front(); return K.setGuides(g, R, {}); }, A(o0, { staging: true, ghost: true, rec: s === 'bedroom' ? 'dot' : false }));
  }
  for (const [label, o] of [['labels: false', { labels: false }], ['band: false', { band: false }], ['safe: false', { safe: false }], ['size 22', { size: 22 }]])
    def('sets', 'setGuides', 'setGuides ' + label, g => { const R = K.classroom(g, {}); R.front(); return K.setGuides(g, R, o); }, { bg: TOK.moss, staging: true, ghost: true, rec: false });
  vary({ part: ['all', 'back', 'front'], chair: [false], facing: [1, -1], lw: [5], seed: [3] }, (label, o) => def('sets', 'desk', 'desk ' + label, g => K.desk(g, 900, 800, 2.5, o), { bg: TOK.night, rec: false, keys: label === 'defaults' ? ['seat', 'top', 'topNear', 'topFront', 'back', 'under', 'x0', 'x1', 'floor', 's', 'fs'] : null }));
  for (const s of [1, 0.93, 0.86, 0.4]) def('sets', 'desk', 'desk s ' + s, g => K.desk(g, 900, 800, s, {}), { bg: TOK.moss, rec: false });
  def('sets', 'desk', 'desk with g null (anchors only) and DIM', () => ({ a: K.desk(null, 900, 800, 1, {}), dim: K.desk.DIM }), { blank: true, rec: false });
  for (const t of [0, 0.25, 0.75, 1.5, 7.3]) def('sets', 'fanTick', 'fanTick(' + t + ')', () => K.fanTick(t), { blank: true, keys: ['d', 'a', 'tick', 'period'] });
  def('sets', 'fanTick', 'fanTick(0.75, false)', () => K.fanTick(0.75, false), { blank: true });

  // ====================================================================================== MACHINE AND PHONE (kit/machine.js)
  const MK = ['base', 'slot', 'tray', 'feed', 'feedTop', 'top', 'tip', 'wrist', 'elbow', 'shoulder', 'reach', 'holding', 'ticket', 'hatch', 'yaw', 'facing', 'box'];
  const mach = (label, o, extra) => def('machine', 'machine', 'machine ' + label, g => K.machine(g, 960, 880, 5, o), A({ bg: TOK.forest, ochre: true, rec: false }, extra));
  mach('defaults', {}, { keys: MK });
  for (const turn of [0, 0.5, 1, 1.5, 2, -0.55, -0.25]) mach('turn ' + turn, { turn });
  for (const yaw of [0, 45, 90, 180]) mach('yaw ' + yaw, { yaw });
  mach('facing -1', { facing: -1 }); mach('facing -1 turn 1', { facing: -1, turn: 1 });
  for (const arm of ['rest', 'take', 'offer', 'offerUs', 'tuck', 'rise', 'wait']) for (const u of [0, 0.5, 1]) mach('arm ' + arm + ' u ' + u, A({ arm, u }, arm === 'offerUs' ? { turn: 1 } : null, arm === 'tuck' ? { to: { x: 1360, y: 1040 } } : null), arm !== 'rest' && u === 1 ? { keys: ['tip', 'ticket'].concat(arm === 'take' ? [] : ['ticketPrint', 'ticketFree']) } : null);
  for (const from of ['take', 'offer', 'rise', 'tuck']) mach('arm wait from ' + from + ' u .4', { arm: 'wait', from, u: 0.4 });
  for (const u of [0.25, 0.5, 0.75]) mach('arm offer from take u ' + u + ' (the ticket turns up off the tray)', { arm: 'offer', from: 'take', u, print: 1 });
  mach('arm offer to a point', { arm: 'offer', u: 1, to: { x: 1500, y: 420 } }); mach('arm offer to a point, facing -1', { arm: 'offer', u: 1, facing: -1, to: { x: 420, y: 420 } });
  for (const t of [0, 1.25, 2.5, 2.6, 5.05]) mach('arm wait t ' + t, { arm: 'wait', u: 1, t });
  mach('arm offer hold: false', { arm: 'offer', u: 1, hold: false }); mach('arm rest hold: true', { arm: 'rest', hold: true });
  for (const grip of [0, 0.5, 1]) mach('arm offer grip ' + grip, { arm: 'offer', u: 1, grip });
  mach('arm offer ticket {seal 1, edge}', { arm: 'offer', u: 1, ticket: { seal: 1, edge: 'NEGATIVE REINFORCEMENT' } }); mach('arm offerUs ticket {text: null}', { arm: 'offerUs', u: 1, turn: 1, ticket: { text: null } });
  for (const print of [0, 0.3, 0.7, 1]) mach('print ' + print, { print });
  for (const feed of [0, 0.4, 0.8, 1]) mach('feed ' + feed, { feed }); mach('feed .4 feedLen 120', { feed: 0.4, feedLen: 120 }); mach('feed .4 feedWave', { feed: 0.4, feedWave: q => Math.sin(q * 20) });
  mach('gear: true t 0', { gear: true, t: 0 }); mach('gear: true t .5', { gear: true, t: 0.5 }); mach('gear 3 (steps)', { gear: 3 }); mach('gear seen side on (turn -.55)', { gear: true, t: 0.25, turn: -0.55 }, { keys: ['gearWindow'] });
  for (const casing of [0, 0.5, 1]) mach('casing ' + casing, { casing, turn: -0.3 });
  for (const tension of [0, 0.5, 1]) mach('tension ' + tension + ' (casing open)', { casing: 1, tension, turn: -0.3 }); mach('posture -1', { posture: -1 }); mach('posture 1', { posture: 1 });
  for (const hatch of [0, 0.5, 1]) mach('hatch ' + hatch + ' (its back)', { hatch, turn: 2 }, hatch === 1 ? { keys: ['hatch', 'button'] } : null);
  mach('hatch 1 button {press 1}', { hatch: 1, turn: 2, button: { press: 1 } }); mach('hatch 1 button {colour: burnt}', { hatch: 1, turn: 2, button: { colour: 'burnt' } }); mach('hatch 1 button {side: slate} (the colour of its side)', { hatch: 1, turn: 2, button: { side: 'slate' } });
  for (const stamp of [0, 0.5, 1]) mach('stamp ' + stamp, { stamp, print: 1, ticket: { seal: stamp >= 1 ? 1 : 0 } }, { keys: ['die'] });
  for (const shuffle of [0, 0.5, 1, 1.5, 2]) mach('shuffle ' + shuffle, { shuffle }); mach('shuffle 1.5 dir -1', { shuffle: 1.5, dir: -1 });
  for (const at of [undefined, 'elbow', 'shoulder', 'wrist', 'hatch', 'feet']) for (const sq of at === undefined ? [0.3, 0.7, 1] : [0.5]) mach('squeak ' + sq + ' at ' + at, A({ squeak: sq }, at ? { squeakAt: at } : null, at === 'hatch' ? { hatch: 0.5, turn: 2 } : null, at === 'feet' ? { shuffle: 0.5 } : null));
  mach('lean .1', { lean: 0.1 }); mach('squash .9', { squash: 0.9 }); mach('lw 6', { lw: 6 }); mach('ink, line, enamel, enamelShade, dark by token name', { ink: 'ink', line: 'line', enamel: 'forest', enamelShade: 'forestDeep', dark: 'nightDeep' });
  for (const s of [1.15, 1.25, 3.6, 6]) def('machine', 'machine', 'machine s ' + s + ' (arm offer)', g => K.machine(g, 960, 800, s, { arm: 'offer', u: 1, t: 0.5, gear: true }), { bg: s < 2 ? TOK.night : TOK.forest, ochre: true, rec: false });
  for (const [u, n, st] of [[0, 3, 20], [0.5, 3, 20], [1, 3, 20], [0.3, 5, undefined]]) def('machine', 'machine', 'machine.walk(' + [u, n, st] + ')', () => K.machine.walk(u, n, st), { blank: true, keys: ['dx', 'shuffle'] });

  const tick = (label, o, s, extra) => def('machine', 'ticket', 'ticket ' + label, g => K.ticket(g, 960, 500, s || 3, o), A({ bg: TOK.forest, ochre: true, rec: false }, extra));
  tick('defaults', {}, 3, { keys: ['centre', 'rect', 'corners', 'ends.L', 'ends.R', 'print', 'admit', 'stub', 'seal', 'bottom', 'top', 's', 'rot'] });
  tick('text null', { text: null }); tick('admit false', { admit: false }); tick('ticks false', { ticks: false });
  tick('edge NEGATIVE REINFORCEMENT', { edge: 'NEGATIVE REINFORCEMENT' }, 3, { keys: ['edge'] }); for (const edgeU of [0, 0.3, 0.6, 1]) tick('edge, edgeU ' + edgeU, { edge: 'NEGATIVE REINFORCEMENT', edgeU });
  for (const seal of [0, 0.3, 0.7, 1]) tick('seal ' + seal, { seal }); for (const price of [0, 0.3, 0.7, 1]) tick('price ' + price, { price }, 3, price === 1 ? { keys: ['price'] } : null);
  for (const flip of [0, 0.25, 0.5, 0.75, 1]) tick('flip ' + flip, { flip }); tick('flip 1 with a photo callback', { flip: 1, photo: cb((g, r) => { g.fillStyle = TOK.moss; g.fillRect(r.x, r.y, r.w, r.h); }) }, 3, { keys: ['photo', 'back'] });
  for (const rot of [0.2, -0.4, Math.PI / 2]) tick('rot ' + rot.toFixed(2), { rot });
  tick('mask callback', { mask: cb((g, a) => { g.fillStyle = TOK.slate; g.beginPath(); g.arc(a.print.x, a.print.y, 40, 0, 7); g.fill(); }) });
  tick('colour, print, ink by token name', { colour: 'ticket', print: 'ink', ink: 'ink' }); tick('lw 6', { lw: 6 });
  tick('everything: edge, seal, price', { edge: 'NEGATIVE REINFORCEMENT', seal: 1, price: 1 });
  for (const s of [1, 2, 4.5, 0.5, 0.109]) tick('s ' + s, { edge: 'NEGATIVE REINFORCEMENT', price: 1, seal: 1 }, s);
  const bars = (label, o, extra) => def('machine', 'ticketBars', 'ticketBars ' + label, g => K.ticketBars(g, A({ xs: [300, 520, 740, 960, 1180, 1400, 1620], top: 120, floorY: 930 }, o)), A({ bg: TOK.night, ochre: true, rec: false, keys: label === 'defaults' ? ['bars', 'gaps', 'w'] : null }, extra));
  bars('defaults', {}); bars('floorAt(x, i)', { floorY: undefined, floorAt: (x, i) => 900 + (i % 2) * 30 }); for (const u of [0, 0.3, 0.7, 1]) bars('u ' + u, { u }, u === 0 ? { blank: true } : null); bars('us[]', { us: [1, 0.8, 0.6, 0.4, 0.2, 0, 1] });
  bars('w 90', { w: 90 }); bars('text null', { text: null }); bars('feet false', { feet: false }); bars('wobble 1', { wobble: 1 }); bars('wobble 0', { wobble: 0 }); bars('lw 5', { lw: 5 }); bars('colour, print, ink by token name', { colour: 'ticket', print: 'ink', ink: 'ink' });
  vary({ teeth: [8, 16], a: [0.3], step: [1, 2, 3], depth: [0.2], holes: [0, 3], colour: ['ochreDeep'], shade: ['ochre'], ink: ['line'], lw: [6] }, (label, o) => def('machine', 'gear', 'gear ' + label, g => K.gear(g, 960, 540, 380, o), { bg: TOK.forest, ochre: true, rec: false, keys: label === 'defaults' ? ['centre', 'r', 'root', 'teeth', 'pitch', 'tooth', 'tip'] : null, check: r => { const p = r.tip(0); return p && isFinite(p.x) && isFinite(p.y) ? null : 'tip(0) is not a point'; } }));
  for (const r of [40, 120]) def('machine', 'gear', 'gear r ' + r, g => K.gear(g, 960, 540, r, {}), { bg: TOK.forest, ochre: true, rec: false });

  const PHK = ['centre', 'body', 'screen', 'top', 'bottom', 'left', 'right', 'corners', 's', 'rot'];
  const phone = (label, o, s, extra) => def('machine', 'phone', 'phone ' + label, g => K.phone(g, 960, 540, s || 10, o), A({ bg: TOK.night, rec: 'dot' }, extra));
  phone('defaults (recorder)', {}, 10, { keys: PHK.concat(['dot', 'trace', 'bin', 'del', 'send']) });
  for (const state of ['recording', 'stopped', 'deleted']) { phone('recorder state ' + state, { state }); for (const t of [0, 0.5, 1.1]) phone('recorder state ' + state + ' t ' + t, { state, t }); }
  for (const u of [0, 0.4, 1]) phone('recorder u ' + u, { u }); phone('recorder trace(q, i)', { trace: (q, i) => 0.5 + 0.5 * Math.sin(q * 30) });
  for (const pulse of [0, 0.5, 1]) phone('recorder pulse ' + pulse, { pulse }); for (const press of ['del', 'send']) phone('recorder press ' + press, { press });
  phone('recorder dot: true (stopped)', { state: 'stopped', dot: true }); phone('recorder dot: false (recording)', { state: 'recording', dot: false }, 10);
  phone('message defaults', { screen: 'message' }, 10, { keys: PHK.concat(['dot', 'text', 'bubble', 'play', 'send']) });
  for (const dot of [0, 0.5, 1]) phone('message dot ' + dot, { screen: 'message', dot }); for (const t of [0, 0.4, 0.8]) phone('message dot 1 dotBlink t ' + t, { screen: 'message', dot: 1, dotBlink: true, t });
  phone('message text: false', { screen: 'message', text: false }); phone('message voice: false', { screen: 'message', voice: false });
  phone('message playing: true u .4', { screen: 'message', playing: true, u: 0.4 }); phone('message playing: false u 1', { screen: 'message', playing: false, u: 1 });
  for (const tr of [0, 0.3, 0.6, 1]) phone('message transcript ' + tr, { screen: 'message', transcript: tr }, 10, tr === 1 ? { keys: ['transcript'] } : null);
  for (const reply of ['none', 'empty', 'sent']) phone('message reply ' + reply, { screen: 'message', reply }, 10, reply === 'none' ? null : { keys: ['reply'] });
  for (const compose of ['idle', 'recording', 'stopped']) phone('message compose ' + compose, { screen: 'message', compose }, 10, compose === 'recording' ? { keys: ['recDot'] } : null);
  phone('message press send', { screen: 'message', press: 'send' });
  phone('draft defaults', { screen: 'draft' }, 10, { keys: PHK.concat(['cursor', 'field', 'send']) });
  phone('draft lines 6', { screen: 'draft', lines: 6 }); for (const typed of [0, 0.5, 1]) phone('draft typed ' + typed, { screen: 'draft', typed });
  phone('draft cursor: true', { screen: 'draft', cursor: true }); phone('draft cursor: false', { screen: 'draft', cursor: false }); for (const t of [0, 0.3, 0.6]) phone('draft cursor blinking t ' + t, { screen: 'draft', t });
  for (const close of [0, 0.3, 0.7, 1]) phone('draft close ' + close, { screen: 'draft', close }); phone('draft press send', { screen: 'draft', press: 'send' });
  phone('screen off', { screen: 'off' });
  for (const rot of [0.3, -0.3, Math.PI / 2]) phone('rot ' + rot.toFixed(2), { rot }, 8);
  phone('body, rim, paper, ink by token name', { body: 'ink', rim: 'soft', paper: 'paper', ink: 'ink' }); phone('lw 6', { lw: 6 });
  for (const s of [8, 6, 5, 4, 3, 2.9, 2.5, 2, 1.6, 1.2, 0.9]) for (const screen of ['recorder', 'message', 'draft']) phone(screen + ' s ' + s, { screen, t: 0.2, dot: screen === 'message' ? 1 : undefined, transcript: screen === 'message' ? 1 : undefined }, s);
  vary({ layer: ['all', 'back', 'front'], lean: [0.2], phone: [0.9, 2], colour: ['soft'], shade: ['nightDeep'], ink: ['line'] }, (label, o) => def('machine', 'phoneStand', 'phoneStand ' + label, g => K.phoneStand(g, 960, 900, 3, o), { bg: TOK.night, rec: false, keys: label === 'defaults' ? ['base', 'seat', 'phone', 'phoneAt', 'rot', 'top'] : null, check: r => { const p = r.phoneAt(0.9); return p && isFinite(p.x) && isFinite(p.y) ? null : 'phoneAt(.9) is not a point'; } }));
  def('machine', 'phoneStand', 'phoneStand back, the phone, front (the header\'s order)', g => { const S = K.phoneStand(g, 960, 900, 3, { layer: 'back' }); K.phone(g, S.phone.x, S.phone.y, 3, { rot: S.rot }); return K.phoneStand(g, 960, 900, 3, { layer: 'front' }); }, { bg: TOK.night, rec: 'dot' });
  vary({ on: [true, false, 0, 0.3, 0.7, 1], ring: [0.2, 0.6, 1], socket: [true, 'nightDeep'], off: [L('false with on: false', false)] }, (label, o) => def('machine', 'recLight', 'recLight ' + label, g => K.recLight(g, 960, 540, 120, 'off' in o ? { on: false, off: false } : o), { bg: TOK.night, rec: 'any', blank: 'off' in o, keys: label === 'defaults' ? ['x', 'y', 'r', 'on'] : null }));
  for (const t of [0, 0.5, 0.7, 0.9]) def('machine', 'recLight', 'recLight blink t ' + t, g => K.recLight(g, 960, 540, 120, { blink: true, t }), { bg: TOK.night, rec: 'any' });
  for (const r of [8, 20, 300]) def('machine', 'recLight', 'recLight r ' + r, g => K.recLight(g, 960, 540, r, {}), { bg: TOK.night, rec: 'any' });
  const wave = (label, o, extra) => def('machine', 'wavePaper', 'wavePaper ' + label, g => K.wavePaper(g, 10, 540, 1, o), A({ bg: TOK.night, rec: false }, extra));
  wave('defaults', {}, { keys: ['left', 'right', 'rect', 'flat', 'flat.a', 'flat.b', 'peak', 'pen', 'at', 'h'], check: r => { const p = r.at(1000); return p && isFinite(p.x) && isFinite(p.y) ? null : 'at(1000) is not a point'; } });
  wave('w 900', { w: 900 }); for (const scroll of [300, 900, 1400]) wave('scroll ' + scroll + ' w 900', { scroll, w: 900 }); for (const drawn of [0, 0.3, 0.7, 1]) wave('drawn ' + drawn, { drawn });
  for (const bus of [0, 0.3, 0.6, 1]) wave('bus ' + bus, { bus }, bus === 0.6 ? { keys: ['bus'] } : null); for (const fan of [0, 0.5, 1]) wave('fan ' + fan, { fan }, fan === 1 ? { keys: ['fan'] } : null); for (const t of [0, 0.25, 0.5, 0.75]) wave('fan 1 t ' + t, { fan: 1, t });
  wave('rot 90 degrees (hung)', { rot: Math.PI / 2, w: 900 }); wave('colour, trace, ink by token name; traceW 6; lw 5', { colour: 'paper', trace: 'ink', ink: 'ink', traceW: 6, lw: 5 }); wave('at: its own places', { at: { bus: 400, fan: 800, flat: [1000, 1300] } });
  for (const s of [0.5, 2]) def('machine', 'wavePaper', 'wavePaper s ' + s, g => K.wavePaper(g, 10, 540, s, { bus: 0.5, fan: 1, t: 0.3 }), { bg: TOK.night, rec: false });
  def('machine', 'wavePaper', 'wavePaper.AT and .level', () => ({ AT: K.wavePaper.AT, level: [0, 560, 980, 1400].map(x => K.wavePaper.level(x)) }), { blank: true });
  const PATH = [{ x: 200, y: 800 }, { x: 600, y: 400 }, { x: 1000, y: 700 }, { x: 1400, y: 300 }, { x: 1750, y: 600 }];
  vary({ u: [0, 0.3, 0.7, 1], w: [40], r: [140], side: [1, -1], spool: [L('a point', { x: 300, y: 300 }), false], empties: [0, 0.5], colour: ['soft', 'ink'], reel: ['slate'], ink: ['line'], lw: [5] }, (label, o) =>
    def('machine', 'tape', 'tape ' + label, g => K.tape(g, A({ path: PATH, u: 0.6 }, o)), { bg: TOK.moss, rec: false, keys: label === 'defaults' ? ['head', 'spool', 'start', 'length', 'at'] : null, check: r => { const p = r.at(0.5); return p && isFinite(p.x) && isFinite(p.y) && isFinite(p.ang) ? null : 'at(.5) is not a point'; } }));
  const notes = (label, o, extra) => def('machine', 'sixNotes', 'sixNotes ' + label, g => K.sixNotes(g, 400, 600, 2, o), A({ bg: TOK.forest, ochre: true, rec: 'dot' }, extra));
  notes('defaults', {}, { keys: ['marks', 'slot', 'me', 'line', 'top', 'w', 'h'] });
  for (const u of [-1, 0, 1, 2.5, 3, 4, 5, 5.5, 6, 6.5]) notes('u ' + u, { u }, u === 3 ? { keys: ['dot'] } : null);
  for (const stamp of [0, 0.5, 1]) notes('u 5 stamp ' + stamp, { u: 5, stamp }, stamp === 1 ? { keys: ['die'] } : null); for (const seal of [0, 0.5, 1]) notes('u 5 seal ' + seal, { u: 5, seal }); for (const cut of [0, 0.5, 1]) notes('u 5 cut ' + cut, { u: 5, cut });
  for (const sh of [0, 0.3, 0.6, 1]) notes('show ' + sh, { show: sh }); notes('w 800 stepH 44', { w: 800, stepH: 44 }); notes('ink, hollow, dotColour, sealColour by token name; lw 5', { u: 2, seal: 1, ink: 'line', hollow: 'forest', dotColour: 'rec', sealColour: 'ochre', lw: 5 });
  notes('dotColour line', { u: 2, dotColour: 'line' });
  for (const s of [1, 3]) def('machine', 'sixNotes', 'sixNotes s ' + s, g => K.sixNotes(g, 200, 600, s, { u: 2 }), { bg: TOK.forest, ochre: true, rec: 'dot' });
  def('machine', 'sixNotes', 'sixNotes.uAt', () => [0, 0.42, 1, 2.5, 3.4, 5].map(s => K.sixNotes.uAt(s)), { blank: true });

  // ====================================================================================== RESEARCH AND PROPS (kit/research.js)
  const lastCue = c => Math.max(...[].concat(...Object.values(c).map(v => [].concat(v))).filter(v => typeof v === 'number'));
  const board = (fn, label, o, box, extra) => def('research', fn, fn + ' ' + label, g => K[fn](g, box || null, o), A({ bg: TOK.cream, rec: false, full: !box }, extra));
  const BOARDKEYS = { studyD: ['question', 'scale', 'finding', 'source'], studyBSquare: ['square', 'slot', 'button', 'finger'], studyBScreens: ['desk', 'screens', 'buttons', 'loose'], studyB: ['rows', 'learn', 'source', 'square'], studyA: ['people', 'count', 'card', 'most', 'tie', 'memory', 'source'] };
  for (const fn of ['studyA', 'studyBSquare', 'studyBScreens', 'studyB', 'studyD']) {
    board(fn, 'defaults (t omitted: the finished build)', {}, null, { keys: BOARDKEYS[fn] });
    const end = lastCue(K[fn].CUES) + 2.5;
    for (let t = 0; t <= end + 1e-6; t += 0.5) board(fn, 't ' + t.toFixed(1), { t }, null, { det: Math.round(t * 2) % 4 === 0, blank: t === 0 });
    board(fn, 'in a box 1440 x 810', { t: end * 0.6 }, { x: 240, y: 135, w: 1440, h: 810 }); board(fn, 'in a box 960 x 540 (the card is under 22 px there: the header says so)', {}, { x: 480, y: 270, w: 960, h: 540 }, { smallBox: true });
    board(fn, 'bg: false', { bg: false }); board(fn, 'bg night, ink line', { bg: TOK.night, ink: TOK.line }); board(fn, 'lw 5', { lw: 5 }); board(fn, 'source: false', { source: false }); board(fn, 'sourcePulse 1.1', { sourcePulse: 1.1 }); board(fn, 'cardScale 1.2', { cardScale: 1.2 });
    board(fn, 'drift: false t 9', { t: 9, drift: false }); board(fn, 'drift 1.03 (the zoom itself) t 9', { t: 9, drift: 1.03 }); board(fn, 'drift {t0, t1, max} t 9', { t: 9, drift: { t0: 2, t1: 12, max: 0.03 } });
    const first = Object.keys(K[fn].CUES)[1], was = K[fn].CUES[first], later = Array.isArray(was) ? was.map(v => v + 1) : was + 1;
    board(fn, 'cues {' + first + ': null}', { cues: { [first]: null } }); board(fn, 'cues {' + first + ': ' + JSON.stringify(later) + '} (one second later), t ' + (Array.isArray(was) ? was[0] : was) + ' + .5', { t: (Array.isArray(was) ? was[0] : was) + 0.5, cues: { [first]: later } });
    def('research', fn, fn + '.CUES and .BUILD', () => ({ CUES: K[fn].CUES, BUILD: K[fn].BUILD }), { blank: true });
  }
  board('studyD', 'cues {close: null} (the finished chart)', { cues: { close: null } }, null, { keys: ['panel', 'axis', 'zero', 'bars', 'note', 'source'] });
  for (const open of [0, 0.3, 0.7, 1]) board('studyD', 'open ' + open + ' from the console\'s screen', { open, from: { x: 800, y: 420, w: 220, h: 140 } }, null, { full: false, bg: TOK.forest });
  for (const t of [0, 0.1, 0.25, 0.4]) board('studyD', 'from a screen rect, t ' + t, { t, from: { x: 800, y: 420, w: 220, h: 140 } }, null, { full: false, bg: TOK.forest });
  board('studyD', 'title: false', { title: false, cues: { close: null } }); board('studyD', 'note: false', { note: false, cues: { close: null } }); board('studyD', 'marks: true', { marks: true });
  board('studyD', 'beats', { t: 16, beats: { excited: [15.9], none: [15.9], anxious: [16] } }); board('studyD', 'barColour slate', { barColour: T('slate'), cues: { close: null } }); board('studyD', 'cues {labels: 3} t 2', { t: 2, cues: { labels: 3 } }); board('studyD', 'edge 96', { edge: 96, cues: { close: null } });
  vary({ t: [0, 0.3, 0.8, 3.1, 4], marks: [true], card: [false], scale: [false], cues: [L('{finding: 1}', { finding: 1 })] }, (label, o) => def('research', 'anxietyCard', 'anxietyCard ' + label, g => K.anxietyCard(g, 960, 540, 1, o), { bg: TOK.forest, rec: false, keys: label === 'defaults' ? ['card', 'question', 'scale', 'finding'] : null }));
  for (const s of [0.43, 0.7, 1.3]) def('research', 'anxietyCard', 'anxietyCard s ' + s, g => K.anxietyCard(g, 960, 540, s, {}), { bg: TOK.forest, rec: false });
  for (const which of ['A', 'B', 'D']) {
    vary({ t: [0, 1 / 12, 2 / 12, 0.5, 3], scale: [1.3, 0.85], pulse: [1.1], mark: [false], bar: [L('plum', T('plum'))], fill: [L('cream', T('cream'))], ink: [L('soft', T('soft'))], reveal: [L('a time for each unit, t 2', 'REVEAL')] }, (label, o) =>
      def('research', 'sourceCard', 'sourceCard ' + which + ' ' + label, g => K.sourceCard(g, which, 96, 54, o.reveal ? { t: 2, reveal: K.sourceCard.UNITS[which].map((_, i) => 0.5 + i * 0.6) } : o), { bg: TOK.cream, rec: false, full: !('scale' in o), keys: label === 'defaults' ? ['x', 'y', 'w', 'h', 'shown', 'text'] : null }));
    def('research', 'sourceCard', 'sourceCard ' + which + ' with x, y left to their defaults', g => K.sourceCard(g, which), { bg: TOK.cream, rec: false, full: true, check: r => r.x === 96 && r.y === 54 ? null : 'not at (96, 54): ' + r.x + ', ' + r.y });
  }
  board('studyBSquare', 'dark: true on forest', { dark: true, t: 9.5 }, null, { bg: TOK.forest }); for (const colour of ['slate', 'moss', 'plum', 'burnt']) board('studyBSquare', 'colour ' + colour, { colour });
  board('studyBSquare', 'buttonColour, buttonShade, fingerColour', { buttonColour: T('slatePale'), buttonShade: T('slate'), fingerColour: T('ink') });
  for (const loose of [0, 1]) board('studyBScreens', 'loose ' + loose + ' t 3', { loose, t: 3 }); board('studyBScreens', 'colour plum', { colour: 'plum' });
  for (const fold of [0, 0.3, 0.6, 1]) board('studyB', 'fold ' + fold + ' to a target', { fold, target: { x: 1300, y: 700, w: 196, h: 228 }, targetR: 30 }, null, fold === 1 ? { keys: ['fold', 'foldRect'], check: r => { const f = r.foldRect || r.fold; return f && Math.abs(f.x - 1300) < 0.5 && Math.abs(f.y - 700) < 0.5 && Math.abs(f.w - 196) < 0.5 && Math.abs(f.h - 228) < 0.5 ? null : 'fold 1 did not land on the target: ' + JSON.stringify(r.foldRect); } } : null);
  for (const clear of [0.5, 1]) board('studyB', 'fold 1 clear ' + clear, { fold: 1, clear, target: { x: 1300, y: 700, w: 196, h: 228 } }, null, { ghost: clear < 1 }); board('studyB', 'shocks [moss, burnt] follow burnt', { shocks: ['moss', 'burnt'], follow: 'burnt' }); board('studyB', 'follow plum', { follow: 'plum', shocks: ['plum'] }); board('studyB', 'cardBig 1', { t: 3, cardBig: 1 });
  board('studyA', 'every 1 t 7', { t: 7, every: 1 }); board('studyA', 'every 3 t 7', { t: 7, every: 3 }); board('studyA', 'pick 12', { pick: 12 }); board('studyA', 'room: false t 13', { t: 13, room: false });
  vary({ colour: ['slate', 'moss', 'plum', 'burnt'], lit: [0, 0.5, 1], k: [0.5, 1.1], rays: [1, 2], alpha: [0.4], ghost: [true] }, (label, o) => def('research', 'labSquare', 'labSquare ' + label, g => K.labSquare(g, 960, 540, 300, o), { rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['x', 'y', 'w', 'h'] : null }));
  vary({ ghost: [true], k: [0.5, 1.1], rot: [0.4], alpha: [0.4], weight: [2] }, (label, o) => def('research', 'shockMark', 'shockMark ' + label, g => K.shockMark(g, 960, 540, 5, o), { rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['x', 'y', 'w', 'h'] : null }));
  vary({ press: [0, 0.5, 1], ghost: [true], alpha: [0.4], colour: [L('slatePale', T('slatePale'))], shade: [L('slate', T('slate'))] }, (label, o) => def('research', 'labButton', 'labButton ' + label, g => K.labButton(g, 960, 800, 3, o), { rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['top', 'cap', 'base', 'rest', 'w', 'h'] : null }));
  vary({ rot: [0.3, -0.3], halo: [L('cream (the ground\'s colour)', T('cream'))], alpha: [0.4], colour: [L('ink', T('ink'))] }, (label, o) => def('research', 'labFinger', 'labFinger ' + label, g => K.labFinger(g, 960, 300, 2.2, o), { rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['tip', 'wrist'] : null }));
  vary({ turn: [0, 0.25, 0.5, 0.75, 1], cable: [L('in (turned round)', 'in'), L('loose (turned round)', 'loose')], wob: [1], square: ['burnt', 'slate', false], squareSize: [120], lit: [0, 1], k: [0.6], rays: [2], standTo: [900], bezel: ['slate'] }, (label, o) =>
    def('research', 'labScreen', 'labScreen ' + label, g => K.labScreen(g, 960, 480, 640, 420, 'cable' in o ? { cable: o.cable, turn: 1 } : 'wob' in o ? { cable: 'loose', turn: 1, wob: 1 } : o), { rec: false, keys: label === 'defaults' ? ['rect', 'centre', 'foot', 'back', 'plug', 'socket'] : null }));
  vary({ to: [L('a point', { x: 400, y: 950 })], k: [0.5, 1.1], puffs: [0, 1, 2, 3], fill: [L('line', T('line'))] }, (label, o) => def('research', 'thoughtBubble', 'thoughtBubble ' + label, g => K.thoughtBubble(g, 960, 440, 700, 420, o), { rec: false, keys: label === 'defaults' ? ['x', 'y', 'w', 'h'] : null }));
  for (const u of [0, 0.25, 0.5, 0.75, 1]) def('research', 'foldSquare', 'foldSquare u ' + u, g => K.foldSquare(g, { x: 300, y: 240, w: 400, h: 400 }, { x: 1300, y: 700, w: 196, h: 228 }, u, {}), { rec: false, keys: ['x', 'y', 'w', 'h'], check: r => u === 1 && (Math.abs(r.x - 1300) > 0.5 || Math.abs(r.w - 196) > 0.5) ? 'u 1 is not the target rect: ' + JSON.stringify(r) : null });
  def('research', 'foldSquare', 'foldSquare colour slate, back cream, r 30', g => K.foldSquare(g, { x: 300, y: 240, w: 400, h: 400 }, { x: 1300, y: 700, w: 196, h: 228 }, 0.5, { colour: 'slate', back: T('slatePale'), r: 30 }), { rec: false });
  for (let i = 0; i < 22; i++) def('research', 'outline', 'outline i ' + i, g => K.outline(g, 960, 980, 820, i, {}), { rec: false, keys: i === 0 ? ['head', 'top', 'chest', 'w', 'h', 'rect'] : null, det: i % 4 === 0 });
  for (const [label, o] of [['k .5', { k: 0.5 }], ['alpha .4', { alpha: 0.4 }], ['fill slatePale', { fill: T('slatePale') }]]) def('research', 'outline', 'outline ' + label, g => K.outline(g, 960, 980, 820, 3, o), { rec: false, ghost: 'alpha' in o });
  def('research', 'outline', 'outline at the board\'s size (h 150), all 22', g => { let r; for (let i = 0; i < 22; i++) r = K.outline(g, 120 + (i % 11) * 160, 400 + Math.floor(i / 11) * 300, 150, i, {}); return r; }, { rec: false });
  vary({ rot: [0.1], deck: [0, 1, 3, 5], alpha: [0.5], paper: [L('line', T('line'))], pencil: [L('ink', T('ink'))] }, (label, o) => def('research', 'selfPortrait', 'selfPortrait ' + label, g => K.selfPortrait(g, 960, 540, 2.4, o), { bg: TOK.moss, rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['rect', 'centre', 'left', 'right', 'top', 'bottom'] : null }));
  for (let i = 0; i < 22; i += 3) def('research', 'imageCard', 'imageCard i ' + i, g => K.imageCard(g, 960, 540, 520, i, {}), { rec: false, keys: i === 0 ? ['x', 'y', 'w', 'h'] : null });
  def('research', 'imageCard', 'imageCard k .5', g => K.imageCard(g, 960, 540, 520, 2, { k: 0.5 }), { rec: false }); def('research', 'imageCard', 'imageCard alpha .4', g => K.imageCard(g, 960, 540, 520, 2, { alpha: 0.4 }), { rec: false, ghost: true });
  for (const n of [0, 1, 2]) def('research', 'plainRoom', 'plainRoom n ' + n, g => K.plainRoom(g, { x: 260, y: 140, w: 1400, h: 800 }, n), { rec: false, keys: ['x', 'y', 'w', 'h'] });
  for (const k of [0, 0.5, 1]) def('research', 'tie', 'tie k ' + k, g => K.tie(g, { x: 400, y: 540 }, { x: 1500, y: 620 }, k), { rec: false, blank: k === 0 });
  def('research', 'tie', 'tie with k left out', g => K.tie(g, { x: 400, y: 540 }, { x: 1500, y: 620 }), { rec: false });
  for (const k of [undefined, 0.5, 1]) def('research', 'memoryFrame', 'memoryFrame k ' + k, g => K.memoryFrame(g, { x: 660, y: 300, w: 600, h: 480 }, k === undefined ? {} : { k }), { rec: false, keys: ['x', 'y', 'w', 'h'] });
  vary({ n: [1, 2], u: [0, 0.3, 0.7, 1], lay: ['flat', 'stand'], place: ['beside', 'on'], slide: [400], rot: [0.05], lw: [5] }, (label, o) => def('research', 'books', 'books ' + label, g => K.books(g, 200, 700, 1, 'place' in o && o.place === 'on' ? { place: 'on', u: 0.7 } : o), { bg: TOK.moss, rec: false, keys: label === 'defaults' ? ['first', 'second', 'secondNow', 'top', 'right'] : null }));
  for (const s of [0.74, 0.5, 1.4]) def('research', 'books', 'books s ' + s, g => K.books(g, 200, 700, s, {}), { bg: TOK.moss, rec: false });
  def('research', 'books', 'books lay stand place on u .5', g => K.books(g, 800, 900, 1, { lay: 'stand', place: 'on', u: 0.5 }), { bg: TOK.moss, rec: false });
  vary({ rot: [0.2], seal: [false], figure: ['lato'], alpha: [0.5], lw: [5] }, (label, o) => def('research', 'envelope', 'envelope ' + label, g => K.envelope(g, 960, 540, 3, o), { bg: TOK.moss, rec: false, ghost: 'alpha' in o, keys: label === 'defaults' ? ['rect', 'centre', 'top', 'bottom', 'words'] : null }));
  for (const s of [1, 0.78, 0.5]) def('research', 'envelope', 'envelope s ' + s, g => K.envelope(g, 960, 540, s, {}), { bg: TOK.moss, rec: false });
  vary({ open: [0, 0.5, 1], latch: [0, 0.5, 1], layer: ['all', 'back', 'front'], colour: [L('night', T('night'))], inside: [L('ink', T('ink'))], lid: [L('nightLit', T('nightLit'))], metal: [L('line', T('line'))], lw: [5] }, (label, o) => def('research', 'latchBox', 'latchBox ' + label, g => K.latchBox(g, 960, 800, 2.2, o), { bg: TOK.moss, rec: false, keys: label === 'defaults' ? ['rect', 'mouth', 'inside', 'latch', 'top', 'base'] : null }));
  vary({ t: [0, 0.2, 0.45, 0.7, 1.0, 1.2, 1.5, 2.5], from: [L('a point', { x: 500, y: 200 })], envScale: [0.5], figure: ['lato'], envelope: [false], cues: [L('{drop: .5}, t .4', { drop: 0.5 })] }, (label, o) =>
    def('research', 'takeDrop', 'takeDrop ' + label, g => K.takeDrop(g, 960, 860, 1.6, 'cues' in o ? { t: 0.4, cues: o.cues } : o), { bg: TOK.moss, rec: false, keys: label === 'defaults' ? ['box', 'mouth', 'latch', 'envelope', 'shut', 'latched', 'landed'] : null }));
  vary({ dir: [1, -1], colour: [L('soft', T('soft'))], top: [L('rule', T('rule'))], rot: [0.2], lw: [5] }, (label, o) => def('research', 'camera', 'camera ' + label, g => K.camera(g, 960, 540, 3, o), { bg: TOK.plum, rec: false, keys: label === 'defaults' ? ['rect', 'lens', 'button', 'grip', 'centre'] : null }));
  def('research', 'camera', 'camera(g, {x, y, w, h, dir}) (as Family\'s cameraHand calls it)', g => K.camera(g, { x: 960, y: 540, w: 480, h: 304, dir: -1 }), { bg: TOK.plum, rec: false }); def('research', 'camera', 'camera s .41 (98 px: in her hands)', g => K.camera(g, 960, 540, 0.41, {}), { bg: TOK.plum, rec: false });
  vary({ rot: [0.15], paper: [L('line', T('line'))], trim: [L('slate', T('slate'))], lw: [5] }, (label, o) => def('research', 'invitation', 'invitation ' + label, g => K.invitation(g, 960, 540, 3, o), { bg: TOK.plum, rec: false, keys: label === 'defaults' ? ['rect', 'centre', 'note'] : null }));
  vary({ rot: [0.1], paper: [L('cream', T('cream'))], lw: [5] }, (label, o) => def('research', 'choirPoster', 'choirPoster ' + label, g => K.choirPoster(g, 960, 540, 2.2, o), { bg: TOK.plum, rec: false, keys: label === 'defaults' ? ['rect', 'centre', 'top'] : null }));
  vary({ flag: [false], ink: [L('line', T('line'))] }, (label, o) => def('research', 'noteMark', 'noteMark ' + label, g => K.noteMark(g, 900, 700, 500, o), { bg: TOK.plum, rec: false }));
  vary({ candles: [1, 6], variant: [0, 1, 2], lit: [false], t: [0, 0.25, 0.5], lw: [5] }, (label, o) => def('research', 'cake', 'cake ' + label, g => K.cake(g, 960, 850, 2.6, o), { bg: TOK.plum, rec: false, keys: label === 'defaults' ? ['rect', 'top', 'flames', 'candles', 'plate'] : null }));
  def('research', 'cake', 'cake(g, {x, y, w, candles}) (as Family\'s crowd calls it)', g => K.cake(g, { x: 960, y: 850, w: 500, candles: 4 }), { bg: TOK.plum, rec: false });
  vary({ photo: [L('a callback', cb((g, r) => { g.fillStyle = TOK.slate; g.fillRect(r.x, r.y, r.w, r.h); })), L('Family\'s crowd', (g, r) => C.crowd(g, r))], wall: [L('plum', T('plum'))], floor: [L('mossDeep', T('mossDeep'))], edge: [0.1] }, (label, o) =>
    def('research', 'photoFrame', 'photoFrame ' + label, g => K.photoFrame(g, { x: 360, y: 190, w: 1200, h: 700 }, o), { bg: TOK.forest, rec: false, keys: label === 'defaults' ? ['rect', 'inner', 'gap'] : null }));
  vary({ t: [0, 0.5, 1.3], screen: ['idle', 'off', 'score'] }, (label, o) => def('research', 'karaoke', 'karaoke ' + label, g => K.karaoke(g, 900, 900, 2, o), { bg: TOK.forest, rec: false, keys: label === 'defaults' ? ['base', 'top', 'screen', 'mic', 'hook', 'body', 'left', 'right', 'footprint'] : null }));
  def('research', 'karaoke', 'karaoke s 1', g => K.karaoke(g, 900, 900, 1, {}), { bg: TOK.forest, rec: false });
  def('research', 'researchText', 'researchText()', () => K.researchText(), { blank: true, check: r => Object.isFrozen(r) ? null : 'not frozen' });

  // ====================================================================================== NORA (kit/nora.js)
  const CHAIR = f => ({ x: 860, y: 770, floor: 930, facing: f == null ? 1 : f }), BED = f => ({ x: 1686, y: 656, floor: 862, facing: f == null ? -1 : f });
  const NBG = { nora28: TOK.night, nora12: TOK.moss, nora10: TOK.plum, ellie: TOK.night, ellie6: TOK.plum, boy: TOK.moss, baby: TOK.night };
  const NKEYS = ['mouth', 'eye', 'head', 'top', 'headH', 'face', 'hip', 'chest', 'handF', 'handB', 'footF', 'footB', 'shoulderB', 'shoulderF', 'headView', 'facing', 'pose'];
  const fig = (kit, id, label, o, extra) => def(kit, 'figure:' + id, id + ' ' + label, g => C.figure(g, id, A({ x: 960, y: 950, scale: 0.93 * 1.4 }, o)), A({ bg: NBG[id], rec: id === 'nora12' ? 'button' : id.startsWith('nora') ? 'dot' : false }, extra));
  for (const id of ['nora28', 'nora12', 'nora10']) {
    fig('nora', id, 'defaults', {}, { keys: NKEYS.concat(id === 'nora12' ? ['button', 'button.r'] : []) });
    for (const sing of [0, 1, 2, 3, 4, 5, 6, 'breath', 'rest', 'smile']) fig('nora', id, 'sing ' + sing, { sing });
    for (const expr of ['neutral', 'calm', 'polite', 'smile', 'happy', 'relief', 'held', 'worry', 'hurt', 'startle', 'firm', 'sleep', 'sleepsmile']) fig('nora', id, 'expr ' + expr, { expr });
    for (const eyes of ['ahead', 'back', 'down', 'up', 'phone', [0.2, -0.1], 'dot', 'wide', 'half', 'arc', 'closed', 'shut']) fig('nora', id, 'eyes ' + show(eyes), { eyes });
    for (const mouth of [0, 3, 6, 'breath', 'rest', 'soft', 'smile', 'tight']) fig('nora', id, 'mouth ' + mouth, { mouth });
    fig('nora', id, 'blink true', { blink: true }); fig('nora', id, 'blink false t 3.6', { blink: false, t: 3.6 }); for (const t of [0, 1.1, 3.6, 3.65, 7.2]) fig('nora', id, 't ' + t, { t });
    for (const look of [0, 0.3, 0.6, 1]) fig('nora', id, 'look ' + look, { look }); fig('nora', id, 'facing -1', { facing: -1 }); fig('nora', id, 'lw 5', { lw: 5 }); fig('nora', id, 'scale .93 (the set\'s)', { scale: 0.93 }); fig('nora', id, 'drawing 1 offset 3', { drawing: 1 }); fig('nora', id, 't 1 offset 5', { t: 1, offset: 5 });
    fig('nora', id, 'mod {head: {tilt: 8}}', { mod: { head: { tilt: 8 } } });
  }
  fig('nora', 'nora28', 'wear day', { wear: 'day' }); fig('nora', 'nora28', 'wear day, pose e2_n28_day', { wear: 'day', pose: 'e2_n28_day' });
  // each pose as its header stages it (the seat, the aim), by time
  const N28 = { e2_n28_stand: {}, e2_n28_day: { wear: 'day' }, e2_n28_chair: { seat: CHAIR() }, e2_n28_chair_sing: { seat: CHAIR(), sing: 2 }, e2_n28_chair_laugh: { seat: CHAIR() }, e2_n28_chair_take: { seat: CHAIR(), aimF: { x: 1150, y: 551 } }, e2_n28_chair_put: { seat: CHAIR(), aimF: { x: 1150, y: 551 } },
    e2_n28_chair_phone: { seat: CHAIR() }, e2_n28_chair_tap: { seat: CHAIR() }, e2_n28_chair_drop: { seat: CHAIR() }, e2_n28_chair_low: { seat: CHAIR() }, e2_n28_chair_ticket: { seat: CHAIR(), aimF: { x: 1205, y: 500 } }, e2_n28_chair_pocket: { seat: CHAIR() }, e2_n28_chair_shake: { seat: CHAIR() },
    e2_n28_rise: { seat: CHAIR() }, e2_n28_fetch: { x: 980, y: 930, aimF: { x: 1150, y: 551 } }, e2_n28_carry: { x: 1200, y: 930 }, e2_n28_bed_place: { x: 1580, y: 880, facing: -1, aimF: { x: 1442.7, y: 583, s: 0.9, rot: -0.3 } }, e2_n28_bed_sit: { seat: BED() }, e2_n28_bed: { seat: BED() }, e2_n28_bed_sing: { seat: BED(), sing: 5 },
    e2_n28_bed_flinch: { seat: BED(), sing: 5 }, e2_n28_bed_tap: { seat: BED(), aimF: { x: 1450, y: 600 } }, e2_n28_bed_shake: { seat: BED(), aimF: { x: 1450, y: 600 } }, e2_n28_bed_stay: { seat: BED() }, e2_n28_aside: { wear: 'day' }, e2_n28_relief: { wear: 'day' },
    e2_n28_camera_take: { wear: 'day', aimF: { x: 1200, y: 560 } }, e2_n28_camera_up: { wear: 'day' }, e2_n28_camera_smile: { wear: 'day' }, e2_n_bust: {} };
  const stage = (pose, o) => A({ scale: 0.93, x: 960, y: 930 }, N28[pose], o);
  for (const pose of Object.keys(N28)) for (const t of [0, 0.3, 0.8, 2.0]) def('nora', 'figure:nora28', 'nora28 ' + pose + ' as its header stages it, t ' + t, g => C.figure(g, 'nora28', stage(pose, { pose, t })), { bg: TOK.night, rec: 'dot', ochre: /ticket|pocket/.test(pose), keys: /phone|tap|drop|take$|put|fetch|carry|bed_place/.test(pose) && t === 0 && !/camera|bed_tap/.test(pose) ? ['phone'] : null });
  for (const pose of ['e2_n12_stand', 'e2_n12_freeze']) for (const t of [0, 0.2, 0.8, 2.0]) def('nora', 'figure:nora12', 'nora12 ' + pose + ' t ' + t, g => C.figure(g, 'nora12', { x: 960, y: 930, scale: 0.93, facing: -1, pose, t, sing: pose === 'e2_n12_stand' ? 3 : undefined }), { bg: TOK.moss, rec: 'button', keys: ['button'] });
  for (const t of [0, 1.2]) def('nora', 'figure:nora10', 'nora10 e2_n10_stand t ' + t, g => C.figure(g, 'nora10', { x: 960, y: 930, scale: 0.93, pose: 'e2_n10_stand', t }), { bg: TOK.plum, rec: 'dot' });
  // what she holds: the owner's own piece, a callback, nothing
  const HOLD = { phone: ['e2_n28_chair_phone', 'e2_n28_chair_tap', 'e2_n28_chair_drop', 'e2_n28_fetch', 'e2_n28_carry'], ticket: ['e2_n28_chair_ticket', 'e2_n28_chair_pocket'], camera: ['e2_n28_camera_take', 'e2_n28_camera_up', 'e2_n28_camera_smile'] };
  for (const thing of Object.keys(HOLD)) for (const pose of HOLD[thing]) {
    const d = POPP._POSES[pose].keys.length - 1, base = stage(pose, { pose, drawing: thing === 'ticket' && pose === 'e2_n28_chair_pocket' ? 0 : d });
    const o0 = { bg: TOK.night, rec: 'dot', ochre: thing === 'ticket', keys: [thing] };
    def('nora', 'figure:nora28', 'nora28 ' + pose + ' holds the ' + thing + ': the owner\'s piece', g => C.figure(g, 'nora28', base), o0);
    def('nora', 'figure:nora28', 'nora28 ' + pose + ' ' + thing + ': a callback', g => { let got = null; const r = C.figure(g, 'nora28', A(base, { [thing]: cb((g2, a) => { got = a; g2.fillStyle = TOK.slatePale; g2.fillRect(a.x - (a.w || 40) / 2, a.y - (a.h || 40) / 2, a.w || 40, a.h || 40); }) })); r.callbackGot = got; return r; }, A(o0, { ochre: false, check: r => r.callbackGot && isFinite(r.callbackGot.x) && isFinite(r.callbackGot.y) ? null : 'the callback was not called with a place' }));
    def('nora', 'figure:nora28', 'nora28 ' + pose + ' ' + thing + ': false', g => C.figure(g, 'nora28', A(base, { [thing]: false })), A(o0, { ochre: false, rec: false }));
    def('nora', 'figure:nora28', 'nora28 ' + pose + ' ' + thing + 'Scale 1.3', g => C.figure(g, 'nora28', A(base, { [thing + 'Scale']: 1.3 })), o0);
  }
  def('nora', 'figure:nora28', 'nora28 e2_n28_chair_phone phoneOpts {screen: "message", dot: 1}', g => C.figure(g, 'nora28', stage('e2_n28_chair_phone', { pose: 'e2_n28_chair_phone', drawing: 0, phoneOpts: { screen: 'message', dot: 1 } })), { bg: TOK.night, rec: 'dot' });
  def('nora', 'figure:nora28', 'nora28 e2_n28_chair_ticket ticketOpts {seal: 1} ticketRot .3', g => C.figure(g, 'nora28', stage('e2_n28_chair_ticket', { pose: 'e2_n28_chair_ticket', drawing: 3, ticketOpts: { seal: 1 }, ticketRot: 0.3 })), { bg: TOK.night, rec: 'dot', ochre: true });
  for (const age of [28, 12, 10]) {
    const o0 = { bg: age === 28 ? TOK.night : age === 12 ? TOK.moss : TOK.plum, rec: age === 12 ? 'button' : false };
    const face = (label, o, extra) => def('nora', 'noraFace', 'noraFace age ' + age + ' ' + label, g => C.noraFace(g, A({ age, x: 960, y: 620, scale: 1.2 }, o)), A(o0, extra));
    face('defaults', {}, { keys: ['mouth', 'eye', 'head', 'shoulderB', 'shoulderF'].concat(age === 12 ? ['button', 'button.r'] : []), check: r => Math.abs(r.mouth.x - 960) < 0.01 && Math.abs(r.mouth.y - 620) < 0.01 ? null : 'the mouth is not at (x, y): ' + r.mouth.x + ', ' + r.mouth.y });
    for (const sing of [0, 1, 2, 3, 4, 5, 6, 'breath', 'rest', 'smile']) face('sing ' + sing, { sing });
    for (const expr of ['neutral', 'calm', 'polite', 'smile', 'happy', 'relief', 'held', 'worry', 'hurt', 'startle', 'firm', 'sleep', 'sleepsmile']) face('expr ' + expr, { expr });
    for (const look of [0, 1, 'back', 'down', 'up', 'phone', [0.2, 0.1]]) face('look ' + show(look), { look }); for (const eyes of ['ahead', 'back', 'dot', 'wide', 'half', 'arc', 'closed', 'shut']) face('eyes ' + eyes, { eyes });
    face('blink true', { blink: true }); face('blink false', { blink: false }); for (const t of [0, 3.6, 3.65]) face('t ' + t, { t }); face('drawing 1', { drawing: 1 }); face('facing -1', { facing: -1 }); face('lw 5', { lw: 5 }); face('scale .5', { scale: 0.5 }); face('scale 1 (a head 540 px tall)', { scale: 1 });
  }
  const hand = (label, o, extra) => def('nora', 'noraHand', 'noraHand ' + label, g => C.noraHand(g, A({ x: 960, y: 540, scale: 8 }, o)), A({ bg: TOK.night, rec: false }, extra));
  hand('defaults', {}, { keys: ['phone', 'thumb', 'press', 'shake'] });
  for (const layer of ['back', 'front']) { hand('layer ' + layer, { layer }); for (const press of [0, 0.5, 1]) hand('layer ' + layer + ' press ' + press, { layer, press }); for (const d of [0, 1]) hand('layer ' + layer + ' shake 8 drawing ' + d, { layer, shake: 8, drawing: d }); hand('layer ' + layer + ' shake 8 t .1', { layer, shake: 8, t: 0.1 });
    hand('layer ' + layer + ' thumb to a point', { layer, thumb: { x: 1100, y: 800 } }); hand('layer ' + layer + ' hold: false rot -.3', { layer, hold: false, rot: -0.3 }, layer === 'back' ? { blank: true } : null); hand('layer ' + layer + ' hand left', { layer, hand: 'left' }); hand('layer ' + layer + ' rot .2', { layer, rot: 0.2 }); hand('layer ' + layer + ' lw 5', { layer, lw: 5 }); hand('layer ' + layer + ' w, h given', { layer, scale: undefined, w: 400, h: 800 }); }
  def('nora', 'noraHand', 'noraHand back, Machine\'s phone, front (the header\'s order), thumb on del', g => { const h = C.noraHand(g, { layer: 'back', x: 960, y: 540, scale: 8 }); const ph = K.phone(g, 960, 540, 8, {}); return C.noraHand(g, { layer: 'front', x: 960, y: 540, scale: 8, thumb: ph.del, press: 1 }); }, { bg: TOK.night, rec: 'dot' });
  const bunk = (label, o, extra) => def('nora', 'noraBunk', 'noraBunk ' + label, g => C.noraBunk(g, A({ x: 500, y: 600, scale: 0.93 * 2.4 }, o)), A({ bg: TOK.plum, rec: false }, extra));
  bunk('defaults', {}, { keys: ['drawing', 'drawings', 'head', 'eye', 'mouth', 'feet'] }); for (const d of [0, 1, 2, 3]) bunk('drawing ' + d, { drawing: d }); for (const t of [0, 0.9, 1.1, 1.3, 2.5, 4]) bunk('t ' + t, { t });
  bunk('facing -1', { facing: -1, x: 1400 }); bunk('blanket slate, pillow cream', { blanket: TOK.slate, pillow: TOK.cream }); bunk('lw 5', { lw: 5 }); bunk('scale .93 (the set\'s)', { scale: 0.93 });
  for (const t of [-1, -0.2, 0, 0.3, 0.9, 1.7, 2.3, 2.6, 3.4, 6.5]) def('nora', 'noraSing', 'noraSing(' + t + ')', () => C.noraSing(t), { blank: true, keys: ['sing'] });
  def('nora', 'noraSing', 'noraSing(1, EP.SONG) and with its own song', () => [C.noraSing(1, EP.SONG), C.noraSing(1, { at: [0, 1, 2], len: [0.5, 0.5, 0.5], breath: 0.2 })], { blank: true });

  // ====================================================================================== FAMILY (kit/family.js)
  const FKEYS = ['head', 'face', 'mouth', 'chest', 'hip', 'handB', 'handF', 'footB', 'footF', 'drawing', 'drawings'];
  fig('family', 'ellie', 'defaults', {}, { keys: FKEYS.concat(['baby', 'babyR', 'phone']) });
  for (const baby of ['awake', 'cry', 'settle', 'asleep', false]) { fig('family', 'ellie', 'baby ' + baby, { baby }); if (baby === 'cry' || baby === 'settle') for (let d = 0; d < (baby === 'cry' ? 3 : 4); d++) fig('family', 'ellie', 'baby ' + baby + ' babyDrawing ' + d, { baby, babyDrawing: d }); }
  for (const babyT of [0, 0.5, 1.2]) fig('family', 'ellie', 'baby settle babyT ' + babyT, { baby: 'settle', babyT, t: 2 });
  for (const tap of [0, 0.1, 0.25, 0.4, 0.5, 0.8]) fig('family', 'ellie', 'tap ' + tap, { tap }, tap === 0.25 ? { keys: ['tap'] } : null); fig('family', 'ellie', 'tap .6 tapGap .4', { tap: 0.6, tapGap: 0.4 });
  fig('family', 'ellie', 'phone: false', { phone: false }); fig('family', 'ellie', 'tired: false', { tired: false }); fig('family', 'ellie', 'mark slatePale (baby cry)', { baby: 'cry', mark: TOK.slatePale });
  for (const pose of ['e2_ellie_sway', 'e2_ellie_steady', 'e2_ellie_hold']) for (const t of [0, 0.4, 0.9, 1.4, 2.5]) fig('family', 'ellie', pose + ' t ' + t, { pose, t });
  fig('family', 'ellie', 'facing -1', { facing: -1 }); fig('family', 'ellie', 'expr smile', { expr: 'smile' }); fig('family', 'ellie', 'lw 5', { lw: 5 }); fig('family', 'ellie', 'scale .93', { scale: 0.93 }); fig('family', 'ellie', 'offset 3 t 1', { t: 1, offset: 3 });
  fig('family', 'ellie', 'look 1 (the rig draws her alone)', { look: 1 }); fig('family', 'ellie', 'view front', { view: 'front' }); fig('family', 'ellie', 'mod {head: {tilt: 6}}', { mod: { head: { tilt: 6 } } });
  const baby = (label, o, extra) => def('family', 'figure:baby', 'baby ' + label, g => C.figure(g, 'baby', A({ x: 960, y: 420, scale: 0.93 * 4 }, o)), A({ bg: TOK.night, rec: false }, extra));
  baby('defaults', {}, { keys: ['head', 'r', 'drawing', 'drawings'] }); for (const state of ['awake', 'cry', 'settle', 'asleep']) { baby('state ' + state, { state }); for (const t of [0, 0.2, 0.6, 1.5]) baby('state ' + state + ' t ' + t, { state, t }); }
  for (let d = 0; d < 3; d++) baby('cry drawing ' + d, { state: 'cry', drawing: d }); for (let d = 0; d < 4; d++) baby('settle drawing ' + d, { state: 'settle', drawing: d });
  baby('rot 40', { rot: 40 }); baby('facing -1', { facing: -1 }); baby('mark slatePale (cry)', { state: 'cry', mark: TOK.slatePale }); baby('scale .93', { scale: 0.93 });
  for (const id of ['ellie6', 'boy']) { fig('family', id, 'defaults', {}, { keys: FKEYS }); for (const t of [0, 0.9, 1.7]) fig('family', id, 'e2_kid_stand t ' + t, { pose: 'e2_kid_stand', t }); fig('family', id, 'facing -1', { facing: -1 }); fig('family', id, 'expr smile', { expr: 'smile' }); fig('family', id, 'scale .93', { scale: 0.93 }); fig('family', id, 'lw 5', { lw: 5 }); }
  const kid = (i, label, o, extra) => def('family', 'classKid', 'classKid ' + i + ' ' + label, g => C.classKid(g, i, A({ x: 800, y: 950, scale: 0.93 * 2.2, desk: true }, o)), A({ bg: TOK.moss, rec: false }, extra));
  for (let i = 0; i < 16; i++) kid(i, 'with a desk (look 1)', {}, { keys: i === 0 ? FKEYS : null, det: i % 3 === 0 }); kid('boy', 'with a desk', {}); kid(17, '(wraps to 1)', {});
  for (const i of [0, 5, 'boy']) { for (const look of [0, 0.5, 1]) kid(i, 'look ' + look, { look }); for (const t of [0, 0.2, 0.5, 1.2, 1.9]) kid(i, 'laugh 1 t ' + t, { laugh: 1, t }); kid(i, 'front: true', { front: true }); kid(i, 'stand: true', { stand: true, desk: false });
    kid(i, 'desk: its own callback', { desk: cb((g, a) => { g.fillStyle = TOK.mossPale; g.fillRect(a.x + (a.dx || 40), a.y - 300, 200, 20); }) }); kid(i, 'no desk', { desk: false }); kid(i, 'part body', { part: 'body' }); kid(i, 'part arms', { part: 'arms' }); kid(i, 'facing -1', { facing: -1 }); kid(i, 'lw 5', { lw: 5 }); kid(i, 'expr smile', { expr: 'smile' }); kid(i, 'scale .93', { scale: 0.93 }); }
  def('family', 'classKid', 'classKid on a desk anchor of kit/sets.js (desk: K.desk(...))', g => { const d = K.desk(g, 800, 950, 2.2, { part: 'back' }); const r = C.classKid(g, 'boy', { desk: d, part: 'body' }); K.desk(g, 800, 950, 2.2, { part: 'front' }); C.classKid(g, 'boy', { desk: d, part: 'arms' }); return r; }, { bg: TOK.moss, rec: false });
  def('family', 'classKid', 'classKid with K.desk drawn by its `desk` callback (the sets header\'s example)', g => C.classKid(g, 3, { x: 800, y: 950, scale: 0.93 * 2.2, desk: (g2, a) => K.desk(g2, a.x, a.y, 2.2, { part: 'front' }) }), { bg: TOK.moss, rec: false });
  for (const [label, o] of [['{}', {}], ['{look: 1}', { look: 1 }], ['{look: 0}', { look: 0 }], ['{laugh: 1, t: .3}', { laugh: 1, t: 0.3 }], ['each: the boy laughs', { look: 1, each: (d, id) => id === 'boy' ? { laugh: 1, t: 0.5 } : null }], ['each: false for the back rows', { each: d => d.row > 1 ? false : null }]])
    def('family', 'classSitter', 'classSitter(' + label + ') in the classroom', g => { const R = K.classroom(g, { sitter: C.classSitter(o) }); R.front(); return R; }, { bg: TOK.moss, rec: false });
  const ebunk = (label, o, extra) => def('family', 'ellieBunk', 'ellieBunk ' + label, g => C.ellieBunk(g, A({ x: 900, y: 800, scale: 0.93 * 2, bed: true }, o)), A({ bg: TOK.plum, rec: false }, extra));
  ebunk('defaults', {}, { keys: FKEYS.concat(['slatY', 'mattressY', 'reach']) });
  for (const pose of ['rest', 'knock', 'reach', 'slip', 'asleep']) { ebunk('pose ' + pose, { pose }, pose === 'reach' ? { keys: ['slatHand'] } : pose === 'rest' ? { keys: ['heel', 'sole'] } : null); for (let d = 0; d < POPP._POSES['e2_bunk_' + pose].keys.length; d++) ebunk('pose ' + pose + ' drawing ' + d, { pose, drawing: d }); for (const t of [0.3, 1.1]) ebunk('pose ' + pose + ' t ' + t, { pose, t }); }
  for (const knock of [0, 0.1, 0.25, 0.4, 0.5, 0.7, 1.2]) ebunk('knock ' + knock, { knock }, knock === 0.25 ? { keys: ['knock', 'heel'], check: r => r.contact && r.hit ? null : 'no contact / hit on .25 s' } : null); ebunk('knock .65 knockGap .4', { knock: 0.65, knockGap: 0.4 });
  ebunk('headX in place of x', { x: undefined, headX: 600 }); ebunk('facing -1', { facing: -1 }); ebunk('slatY 520', { slatY: 520 }); ebunk('heelX 1000', { heelX: 1000 }); ebunk('slatX 700 pose reach', { slatX: 700, pose: 'reach' }); ebunk('bed: false', { bed: false }); ebunk('expr smile', { expr: 'smile' }); ebunk('lw 5', { lw: 5 }); ebunk('scale .93', { scale: 0.93 });
  for (const pose of ['rest', 'knock', 'reach', 'slip', 'asleep']) def('family', 'ellieBunk', 'ellieBunk room: kit/sets.js\'s bunkRoom anchors, pose ' + pose, g => { const R = K.bunkRoom(g, {}); return C.ellieBunk(g, { room: R.anchors, pose, drawing: pose === 'knock' ? 2 : 0 }); }, { bg: TOK.plum, rec: false });
  vary({ open: [0, 0.3, 0.6, 1], gap: [0, 0.24, 0.5], face: [true], skin: ['#8a573a'], lw: [5] }, (label, o) => def('family', 'gapSmile', 'gapSmile ' + label, g => C.gapSmile(g, A({ x: 960, y: 540, w: 900 }, o)), { bg: TOK.moss, rec: false, keys: label === 'defaults' ? ['gap', 'gap.w', 'mouth', 'teeth'] : null }));
  for (const w of [120, 400]) def('family', 'gapSmile', 'gapSmile w ' + w + ' open 1', g => C.gapSmile(g, { x: 960, y: 540, w, open: 1 }), { bg: TOK.moss, rec: false });
  const RECT = { x: 260, y: 140, w: 1400, h: 800 };
  const crowd = (label, o, extra) => def('family', 'crowd', 'crowd ' + label, g => C.crowd(g, A(RECT, o)), A({ bg: TOK.moss, rec: false }, extra));
  crowd('defaults (no kind: the choir)', {}, { keys: ['people', 'gap', 'spot'] }); crowd('kind choir', { kind: 'choir' }); crowd('choir rows [5, 6]', { kind: 'choir', rows: [5, 6] }); crowd('choir gap [0, 2]', { kind: 'choir', gap: [0, 2] }); crowd('choir gap false', { kind: 'choir', gap: false });
  for (const t of [0, 0.3, 0.9]) crowd('choir t ' + t, { kind: 'choir', t }); crowd('choir sing: false', { kind: 'choir', sing: false }); crowd('choir sway: false t .5', { kind: 'choir', sway: false, t: 0.5 }); crowd('choir lw 5', { kind: 'choir', lw: 5 });
  crowd('kind family', { kind: 'family' }, { bg: TOK.plum, keys: ['people', 'table', 'cakeAt', 'cakeW', 'floor', 'adult', 'spot'] });
  for (const variant of [0, 1, 2]) { crowd('family variant ' + variant, { kind: 'family', variant }, { bg: TOK.plum }); for (const t of [0.3, 0.9]) crowd('family variant ' + variant + ' t ' + t, { kind: 'family', variant, t }, { bg: TOK.plum }); }
  for (const [label, o] of [['sing: false', { sing: false }], ['sway: false t .5', { sway: false, t: 0.5 }], ['arms: false', { arms: false }], ['ellie: false', { ellie: false }], ['floor 900', { floor: 900 }], ['tableY 600', { tableY: 600 }], ['table: true', { table: true }], ['cake: true', { cake: true }], ['table: true, cake: true', { table: true, cake: true }],
    ['cake: K.cake (Research\'s)', { cake: (g, a) => K.cake(g, a) }], ['cake: true candles 6', { cake: true, candles: 6 }], ['lw 5', { lw: 5 }]]) crowd('family ' + label, A({ kind: 'family' }, o), { bg: TOK.plum });
  def('family', 'crowd', 'crowd small (a ticket\'s back: 300 x 170)', g => C.crowd(g, { x: 800, y: 450, w: 300, h: 170 }), { bg: TOK.moss, rec: false });
  const HANDS = { babyHand: { d: 'curl', n: 5, v: [0, 0.5, 1], extra: { finger: [true, L('a callback', cb((g, r) => { g.fillStyle = TOK.slatePale; g.fillRect(r.x, r.y, r.w, r.h); }))] }, keys: ['curl', 'edge', 'knuckles'] },
    slatHand: { d: 'slip', n: 8, v: [0, 0.3, 0.6, 1], extra: { slat: [true, L('a callback', cb((g, r) => { g.fillStyle = TOK.plumPale; g.fillRect(r.x, r.y, r.w, r.h); }))], age: ['six', 'grown', 'baby'] }, keys: ['slip', 'edge', 'knuckles', 'off', 'gone'] },
    headHand: { d: 'p', n: 4, v: [0, 0.5, 1], extra: { head: [false], babySkin: ['#f1c7a3'] }, keys: ['p', 'head', 'r', 'knuckles'] } };
  for (const fn of Object.keys(HANDS)) {
    const S = HANDS[fn], one = (label, o, extra) => def('family', fn, fn + ' ' + label, g => C[fn](g, A({ x: 960, y: 560, s: 300 }, o)), A({ bg: fn === 'slatHand' ? TOK.plum : TOK.night, rec: false }, extra));
    one('defaults', {}, { keys: S.keys }); for (const v of S.v) one(S.d + ' ' + v, { [S.d]: v }); for (let d = 0; d < S.n; d++) one('drawing ' + d, { drawing: d });
    vary(A({ sleeve: [L('slate', T('slate')), null], rot: [0.3], flip: [true], arm: [1, 4], skin: ['#8a573a'], lw: [5] }, S.extra), (label, o) => { if (label !== 'defaults') one(label, o); });
    for (const s of [80, 160]) one('s ' + s, { s });
  }
  def('family', 'babyHand', 'the match cut: babyHand curl 1 and slatHand slip 0 at the same x, y, s', g => { const b = C.babyHand(g, { x: 600, y: 560, s: 240, curl: 1 }), s = C.slatHand(g, { x: 1300, y: 560, s: 240, slip: 0 }); return { baby: b.knuckles, slat: s.knuckles }; },
    { bg: TOK.plum, rec: false, check: r => { const b = r.baby, s = r.slat; return Math.abs((b[0] - 600) - (s[0] - 1300)) < 1.5 && Math.abs(b[1] - s[1]) < 1.5 ? null : 'the knuckles are not in the same place: baby ' + [b[0] - 600, b[1]].map(v => v.toFixed(1)) + ', slat ' + [s[0] - 1300, s[1]].map(v => v.toFixed(1)); } });
  vary({ from: ['right', 'left'], camera: [L('Research\'s K.camera', (g, a) => K.camera(g, a)), L('K.camera itself', 'KCAMERA')], sleeve: [L('slate', T('slate')), null], arm: [1, 5], skin: ['#8a573a'], lw: [5] }, (label, o) =>
    def('family', 'cameraHand', 'cameraHand ' + label, g => C.cameraHand(g, A({ x: 960, y: 540, s: 260 }, o.camera === 'KCAMERA' ? { camera: K.camera } : o)), { bg: TOK.plum, rec: false, keys: label === 'defaults' ? ['camera', 'lens', 'dir', 'button'] : null }));
  for (const s of [60, 120]) def('family', 'cameraHand', 'cameraHand s ' + s, g => C.cameraHand(g, { x: 960, y: 540, s, camera: K.camera }), { bg: TOK.plum, rec: false });
  for (const t of [0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 1.5]) def('family', 'twoTaps', 'twoTaps(' + t + ')', () => C.twoTaps(t), { blank: true, keys: ['drawing', 'contact', 'hit', 'done'], check: r => (t === 0.25 || t === 0.5) && !r.contact ? 'no contact on ' + t + ' s' : null });
  def('family', 'twoTaps', 'twoTaps(.25 + 10/24, 10/24) (a gap of ten whole frames)', () => C.twoTaps(0.25 + 10 / 24, 10 / 24), { blank: true, check: r => r.contact && r.hit ? null : 'no contact on .25 + gap' });
  def('family', 'twoTaps', 'twoTaps(.65, .4) (.4 s is 9.6 frames: the gap is rounded to 10, the contact is on .667 s)', () => [C.twoTaps(0.65, 0.4), C.twoTaps(0.667, 0.4)], { blank: true, check: r => !r[0].contact && r[1].contact ? null : 'not as the rounding says: ' + JSON.stringify(r) });
  def('family', 'twoTaps', 'twoTaps(null) and twoTaps(-1)', () => [C.twoTaps(null), C.twoTaps(-1)], { blank: true });
  def('family', 'familyLook', 'familyLook()', () => C.familyLook(), { blank: true, keys: ['skin', 'hair', 'nose', 'adultHeight', 'seat', 'seat.h', 'seat.desk', 'seat.dx', 'bunk', 'kids', 'slip'] });
  def('family', 'familyLook', 'familyLook({followNora: false, hair: ...}) and back: it changes the look for the PAGE', g => { const a = P.ser(C.familyLook()); const b = C.familyLook({ followNora: false, hair: '#3b2a22' }); C.figure(g, 'ellie', { x: 960, y: 950, scale: 1.3 }); const back = C.familyLook({ followNora: true }); return { changed: P.ser(b) !== a, restored: P.ser(C.familyLook()) === a, back }; },
    { bg: TOK.night, rec: false, check: r => r.restored ? null : 'familyLook({followNora: true}) did not restore the look: the setting is page state' });

  // ====================================================================================== every pose, every drawing, both facings, every cast id
  const DOC = { nora28: /^e2_n28_|^e2_n_bust$/, nora12: /^e2_n12_|^e2_n_bust$/, nora10: /^e2_n10_|^e2_n_bust$/, ellie: /^e2_ellie_/, ellie6: /^e2_kid_stand$/, boy: /^e2_kid_stand$/, baby: /^$/ };
  let sweepN = 0;
  for (const id of Object.keys(C.cast)) for (const pose of C.poses) {
    const def0 = POPP._POSES[pose], doc = DOC[id] ? DOC[id].test(pose) : false, kit = /^nora/.test(id) ? 'nora' : 'family';
    for (let d = 0; d < def0.keys.length; d++) for (const facing of [1, -1]) {
      const seated = !!def0.keys[d].seat, bed = /_bed/.test(pose), st = N28[pose] || {};
      const o = A({ x: 960, y: 930, scale: 0.93, pose, drawing: d, facing }, st.wear ? { wear: st.wear } : null, st.sing != null ? { sing: st.sing } : null,
        seated ? { seat: bed ? { x: 960, y: 656, floor: 862, facing } : { x: 960, y: 770, floor: 930, facing } } : null, pose === 'e2_n28_rise' ? { seat: { x: 960, y: 770, floor: 930, facing } } : null,
        st.aimF ? { aimF: { x: 960 + 290 * facing * (bed ? 0.8 : 1), y: st.aimF.y } } : null, id === 'baby' ? { x: 960, y: 500, scale: 0.93 * 3 } : null);
      def(kit, 'figure:' + id, id + ' ' + pose + ' #' + d + ' facing ' + facing, g => C.figure(g, id, o), { bg: NBG[id], rec: id === 'nora12' ? 'button' : /^nora/.test(id) ? 'dot' : false, ochre: /ticket|pocket/.test(pose) && /^nora/.test(id), det: sweepN++ % 6 === 0, info: !doc, scan: doc && facing === 1, sweep: true });
    }
  }
  // the bunk poses go only through ellieBunk: every drawing, both facings
  for (const pose of ['rest', 'knock', 'reach', 'slip', 'asleep']) for (let d = 0; d < POPP._POSES['e2_bunk_' + pose].keys.length; d++) for (const facing of [1, -1])
    def('family', 'ellieBunk', 'ellieBunk e2_bunk_' + pose + ' #' + d + ' facing ' + facing, g => C.ellieBunk(g, { x: 960, y: 800, scale: 0.93 * 1.6, bed: true, pose, drawing: d, facing }), { bg: TOK.plum, rec: false, det: d === 0, sweep: true });
  // the class poses go through classKid: every drawing, both facings, the boy and two others
  for (const i of ['boy', 2, 9]) for (const pose of ['e2_kid_sit', 'e2_kid_laugh', 'e2_boy_laugh']) for (let d = 0; d < POPP._POSES[pose].keys.length; d++) for (const facing of [1, -1])
    def('family', 'classKid', 'classKid ' + i + ' ' + pose + ' #' + d + ' facing ' + facing, g => C.classKid(g, i, { x: 960, y: 950, scale: 0.93 * 1.8, desk: true, pose, drawing: d, facing }), { bg: TOK.moss, rec: false, det: d === 0, sweep: true, info: pose === 'e2_boy_laugh' && i !== 'boy' });

  // ====================================================================================== where the five kits meet: whole frames
  // Each frame is a list of steps, drawn in order as an act page would. PROOF.frames() draws every frame twice: plainly,
  // and with every step fenced (save, every style back to its default, the step, restore). The two must be the same
  // picture: then no step of one kit depends on what a step of another left on the context.
  const FR = [];
  const frame = (name, bg, steps) => FR.push({ name, bg, steps });
  frame('row 11: the bedroom wide, the boy\'s desk in the room, the machine offers its ticket', TOK.night, ctx => [
    g => { ctx.R = K.bedroom(g, { t: 1, phone: false, desks: 1, sitter: C.classSitter({ look: 1 }), bus: 0.4 }); },
    g => { const b = ctx.R.anchors.bedside; ctx.M = K.machine(g, b.x, b.y, 1.15, { facing: -1, arm: 'offer', u: 1, to: { x: 1205, y: 500 }, t: 1, gear: true }); },
    g => { const a = ctx.R.anchors; ctx.N = C.figure(g, 'nora28', { seat: a.chair, scale: a.chair.s, pose: 'e2_n28_chair_ticket', drawing: 1, aimF: ctx.M.ticketFree, phone: false }); },
    g => { ctx.R.front(); }]);
  frame('rows 3, 10: cams.nora, she holds the phone, her thumb over the bin', TOK.night, ctx => { const c = camOf('bedroom', 'nora'); return [
    g => { ctx.R = K.bedroom(g, A(c, { lw: K.LW * c.scale, t: 0.5, phone: false })); },
    g => { const a = ctx.R.anchors; ctx.N = C.figure(g, 'nora28', { seat: a.chair, scale: a.chair.s, pose: 'e2_n28_chair_phone', drawing: 0, phoneOpts: { state: 'stopped', u: 1 } }); },
    g => { const b = ctx.R.anchors.bedside; ctx.M = K.machine(g, b.x, b.y, 1.15 * c.scale, { facing: -1 }); },
    g => { ctx.R.front(); }]; });
  frame('row 1: the classroom, the class at their desks, Nora at twelve sings, the boy laughs', TOK.moss, ctx => [
    g => { ctx.R = K.classroom(g, { sitter: C.classSitter({ look: 1, each: (d, id) => id === 'boy' ? { laugh: 1, t: 0.5 } : null }) }); },
    g => { const m = ctx.R.anchors.front; ctx.N = C.figure(g, 'nora12', { x: m.x, y: m.y, scale: m.s, facing: m.facing, pose: 'e2_n12_stand', sing: 2 }); },
    g => { ctx.L = K.recLight(g, 1700, 140, 26, { on: true }); },
    g => { ctx.R.front(); }]);
  frame('rows 4, 32: Ellie\'s kitchen, cams.ellie, the baby on her shoulder, two taps', TOK.night, ctx => { const c = camOf('ellieKitchen', 'ellie'); return [
    g => { ctx.R = K.ellieKitchen(g, A(c, { lw: K.LW * c.scale })); },
    g => { const m = ctx.R.anchors.ellie; ctx.E = C.figure(g, 'ellie', { x: m.x, y: m.y, scale: m.s, facing: m.facing, pose: 'e2_ellie_sway', t: 1.2, tap: 0.25, baby: 'cry' }); },
    g => { ctx.R.front(); }]; });
  frame('rows 31-32: the bunk room, cams.wide, Nora at ten above, Ellie at six knocks the slats', TOK.plum, ctx => { const c = camOf('bunkRoom', 'wide'); return [
    g => { ctx.R = K.bunkRoom(g, A(c, { lw: K.LW * c.scale })); },
    g => { const a = ctx.R.anchors; ctx.N = C.noraBunk(g, { x: a.top.head.x, y: a.top.head.y, scale: 0.93 * ctx.R.scale, drawing: 2 }); },
    g => { ctx.E = C.ellieBunk(g, { room: ctx.R.anchors, pose: 'knock', drawing: 2 }); },
    g => { ctx.R.front(); }]; });
  frame('rows 24-25: the family kitchen, the family round Research\'s cake, a hand with Research\'s camera, a ticket beside her', TOK.plum, ctx => [
    g => { ctx.R = K.familyKitchen(g, { variant: 1 }); },
    g => { ctx.F = C.crowd(g, A({ kind: 'family', variant: 1, t: 0.4, cake: (g2, a) => K.cake(g2, a) }, ctx.R.anchors.group)); },
    g => { const m = ctx.R.anchors.nora; ctx.N = C.figure(g, 'nora28', { x: m.x, y: m.y, scale: m.s, facing: m.facing, wear: 'day', pose: 'e2_n28_aside', drawing: 1 }); },
    g => { ctx.R.front(); },
    g => { const t = ctx.R.anchors.tickets[0]; ctx.B = K.ticketBars(g, { xs: [t.x], top: 330, floorY: ctx.R.floorY }); },
    g => { const h = ctx.R.anchors.handIn; ctx.H = C.cameraHand(g, { x: h.x, y: h.y, s: 70, from: 'left', camera: K.camera }); }]);
  frame('rows 27-29: the machine\'s space, the machine tucks its ticket under the counter, the karaoke console beside it', TOK.forest, ctx => [
    g => { ctx.R = K.machineSpace(g, {}); },
    g => { const a = ctx.R.anchors; ctx.M = K.machine(g, a.aside.x, a.aside.y, 3.6, { turn: 0.6, arm: 'tuck', u: 1, to: a.underCounterAside, t: 1 }); },
    g => { ctx.R.front(); },
    g => { const a = ctx.R.anchors; ctx.Kk = K.karaoke(g, a.console.x, a.console.y, 1.3, { screen: 'score', t: 0.5 }); }]);
  frame('row 27: study D opens out of the console\'s screen', TOK.forest, ctx => [
    g => { ctx.R = K.machineSpace(g, {}); },
    g => { const a = ctx.R.anchors; ctx.Kk = K.karaoke(g, a.console.x, a.console.y, 1.3, { screen: 'score' }); },
    g => { ctx.D = K.studyD(g, null, { t: 0.2, from: ctx.Kk.screen }); }]);
  frame('row 28: study D, the finished chart (cues {close: null})', TOK.cream, ctx => [g => { ctx.D = K.studyD(g, null, { cues: { close: null } }); }]);
  frame('rows 3, 35: the phone close, Nora\'s hand behind it and her thumb on SEND', TOK.night, ctx => [
    g => { ctx.Hb = C.noraHand(g, { layer: 'back', x: 960, y: 560, scale: 9 }); },
    g => { ctx.Ph = K.phone(g, 960, 560, 9, { screen: 'message', dot: 1, transcript: 1, reply: 'empty', compose: 'stopped' }); },
    g => { ctx.Hf = C.noraHand(g, { layer: 'front', x: 960, y: 560, scale: 9, thumb: ctx.Ph.send, press: 1 }); }]);
  frame('row 23: the ticket flips to the choir photograph (Machine\'s ticket, Research\'s frame, Family\'s choir)', TOK.forest, ctx => [
    g => { ctx.T = K.ticket(g, 960, 540, 4, { flip: 1, photo: (g2, r) => K.photoFrame(g2, r, { photo: (g3, q) => C.crowd(g3, q) }) }); }]);
  frame('the final take: cams.bed, she sings to the phone on the pillow, the machine waits', TOK.night, ctx => { const c = camOf('bedroom', 'bed'); return [
    g => { ctx.R = K.bedroom(g, A(c, { lw: K.LW * c.scale, t: 2, phone: 'pillow', phoneOpts: { screen: 'message', compose: 'recording', dot: 1 } })); },
    g => { const b = ctx.R.anchors.bedside; ctx.M = K.machine(g, b.x, b.y, 1.15 * c.scale, { facing: 1, arm: 'wait', u: 1, t: 2 }); },
    g => { const a = ctx.R.anchors; ctx.N = C.figure(g, 'nora28', { seat: a.bedSeat, scale: a.bedSeat.s, pose: 'e2_n28_bed_sing', t: 2, sing: 5 }); },
    g => { ctx.R.front(); }]; });
  frame('rows 8, 12: cams.desk, the books on the boy\'s desk, the envelope drops into the latch box', TOK.night, ctx => { const c = camOf('bedroom', 'desk'); return [
    g => { ctx.R = K.bedroom(g, A(c, { lw: K.LW * c.scale, desks: 1 })); },
    g => { ctx.R.front(); },
    g => { const d = ctx.R.anchors.desks[0]; ctx.Bk = K.books(g, d.top.x - d.top.w * 0.45, d.top.y, 0.74 * 0.5, { u: 0.6 }); },
    g => { ctx.Dr = K.takeDrop(g, 1500, 1000, 1.2, { t: 0.3, from: { x: 1300, y: 300 } }); }]; });
  frame('row 26: the ticket bars on the classroom floor at cams.row26', TOK.moss, ctx => { const c = camOf('classroom', 'row26'); return [
    g => { ctx.R = K.classroom(g, A(c, { lw: K.LW * c.scale, sitter: C.classSitter({ laugh: 1, t: 0.3 }) })); },
    g => { const m = ctx.R.anchors.marks.row26; ctx.N = C.figure(g, 'nora28', { x: m.x, y: m.y, scale: m.s, facing: m.facing, wear: 'day', pose: 'e2_n28_camera_smile', drawing: 1 }); },
    g => { ctx.R.front(); },
    g => { ctx.B = K.ticketBars(g, { xs: [200, 420, 640, 860, 1080, 1300, 1520, 1740], top: 60, floorY: ctx.R.floorY }); }]; });
  frame('row 21: study B, the square folds into the phone\'s delete button (the phone\'s rect is by its centre)', TOK.cream, ctx => [
    g => { ctx.B = K.studyB(g, null, { t: 38.5 + 4 / 12 }); },
    g => { ctx.Ph = K.phone(g, 1560, 600, 6, { state: 'stopped', u: 1 }); },
    g => { const d = ctx.Ph.del; ctx.F = K.studyB(g, null, { bg: false, clear: 1, fold: 1, target: { x: d.x - d.w / 2, y: d.y - d.h / 2, w: d.w, h: d.h }, targetR: 30 * 6 / 10 }); }]);
  frame('row 13-14: the six notes over the machine, the dot on "me", the stamp', TOK.forest, ctx => [
    g => { ctx.R = K.machineSpace(g, {}); },
    g => { const a = ctx.R.anchors; ctx.M = K.machine(g, a.machine.x, a.machine.y, 3.6, { turn: 1, stamp: 0.6, print: 1 }); },
    g => { ctx.S = K.sixNotes(g, 200, 300, 1.6, { u: 5, stamp: 1, seal: 1 }); },
    g => { ctx.Wv = K.wavePaper(g, 1100, 300, 0.4, { w: 1900, bus: 0.6, fan: 1, t: 0.3 }); }]);
  P.frameNames = () => FR.map(f => f.name);
  // the frames as one picture: 4 x 4 cells of 480 x 270 (each frame as it looks 480 px wide), for eyes
  P.sheet = () => {
    const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high';
    for (let i = 0; i < FR.length && i < 16; i++) { P.runFrame(i, false); g.drawImage(P.env.cvs, 0, 0, 1920, 1080, (i % 4) * 480, Math.floor(i / 4) * 270, 480, 270); }
    return c.toDataURL('image/png');
  };
  const DEFAULTS = { globalAlpha: 1, globalCompositeOperation: 'source-over', lineWidth: 1, lineCap: 'butt', lineJoin: 'miter', miterLimit: 10, lineDashOffset: 0, fillStyle: '#000000', strokeStyle: '#000000', font: '10px sans-serif', textAlign: 'start', textBaseline: 'alphabetic', letterSpacing: '0px', shadowBlur: 0, shadowColor: 'rgba(0, 0, 0, 0)' };
  P.runFrame = (i, fenced) => {
    const f = FR[i], g = P.env.SG, ctx = {}; P.env.fresh(g, f.bg);
    let err = null, n = 0;
    try { for (const step of f.steps(ctx)) { n++; if (fenced) { g.save(); for (const k of Object.keys(DEFAULTS)) g[k] = DEFAULTS[k]; g.setLineDash([]); step(g); g.restore(); } else step(g); } } catch (e) { err = 'step ' + n + ': ' + (e && e.message || e); }
    const st = P.env.stateOf(g), u32 = P.env.pixels(g);
    return { name: f.name, fenced: !!fenced, steps: n, hash: P.hashPx(u32), err, alpha: st.globalAlpha, transform: st.transform };
  };

  // ====================================================================================== the meeting numbers
  // What one kit's header promises another kit's piece, measured with both loaded. -> [{what, a, b, ok, note}]
  P.meetings = () => {
    const out = [], g = document.createElement('canvas').getContext('2d'), n1 = v => Math.round(v * 10) / 10;
    const m = (what, f) => { try { const r = f(); out.push(Object.assign({ what }, r)); } catch (e) { out.push({ what, ok: false, note: 'threw: ' + (e && e.message || e) }); } };
    const BR = K.bedroom.at({}), A0 = BR.anchors;
    m('Nora\'s phone in her hand is Machine\'s phone at the set\'s size (s .9)', () => { const r = C.figure(g, 'nora28', { seat: A0.chair, scale: A0.chair.s, pose: 'e2_n28_chair_phone', drawing: 0, phone: false }), ph = K.phone(g, 0, 0, r.phone.s, {}); return { a: 'nora ' + n1(r.phone.w) + ' x ' + n1(r.phone.h) + ' s ' + r.phone.s, b: 'machine ' + n1(ph.body ? ph.body.w : 50 * r.phone.s) + ' x ' + n1(ph.body ? ph.body.h : 100 * r.phone.s) + '; sets standPhone s ' + A0.standPhone.s, ok: Math.abs(r.phone.s - A0.standPhone.s) < 1e-6 && Math.abs(r.phone.w - 50 * r.phone.s) < 0.6 }; });
    m('Nora takes the phone exactly where the set stands it (e2_n28_chair_take drawing 0, aimF = anchors.standPhone)', () => { const r = C.figure(g, 'nora28', { seat: A0.chair, scale: A0.chair.s, pose: 'e2_n28_chair_take', drawing: 0, aimF: A0.standPhone, phone: false }); return { a: 'nora phone ' + n1(r.phone.x) + ', ' + n1(r.phone.y) + ' rot ' + n1(r.phone.rot), b: 'sets standPhone ' + A0.standPhone.x + ', ' + A0.standPhone.y + ' rot ' + A0.standPhone.rot, ok: Math.abs(r.phone.x - A0.standPhone.x) < 1 && Math.abs(r.phone.y - A0.standPhone.y) < 1 }; });
    m('Nora sets the phone exactly where the set lays it on the pillow (e2_n28_bed_place drawing 0, aimF = anchors.pillowPhone)', () => { const mk = A0.marks.byBed, r = C.figure(g, 'nora28', { x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing, pose: 'e2_n28_bed_place', drawing: 0, aimF: A0.pillowPhone, phone: false }); return { a: 'nora phone ' + n1(r.phone.x) + ', ' + n1(r.phone.y) + ' rot ' + n1(r.phone.rot), b: 'sets pillowPhone ' + A0.pillowPhone.x + ', ' + A0.pillowPhone.y + ' rot ' + A0.pillowPhone.rot, ok: Math.abs(r.phone.x - A0.pillowPhone.x) < 1.5 && Math.abs(r.phone.y - A0.pillowPhone.y) < 1.5 && Math.abs(r.phone.rot - A0.pillowPhone.rot) < 0.02 }; });
    m('the machine on the bedside table (s 1.15, facing -1, arm offer) holds its ticket where Nora\'s hand reaches from the chair', () => { const M = K.machine(g, A0.bedside.x, A0.bedside.y, 1.15, { facing: -1, arm: 'offer', u: 1, to: { x: 1205, y: 500 } }), r = C.figure(g, 'nora28', { seat: A0.chair, scale: A0.chair.s, pose: 'e2_n28_chair_ticket', drawing: 2, aimF: M.ticketFree, ticket: false, ticketRot: M.ticket.rot });
      const hand = r.ticket ? r.ticket : r.handF, d = Math.hypot((r.thumb ? r.thumb.x : hand.x) - M.ticketFree.x, (r.thumb ? r.thumb.y : hand.y) - M.ticketFree.y); return { a: 'machine ticketFree ' + n1(M.ticketFree.x) + ', ' + n1(M.ticketFree.y) + '; its ticket ' + n1(M.ticket.w) + ' x ' + n1(M.ticket.h), b: 'nora ticket ' + (r.ticket ? n1(r.ticket.x) + ', ' + n1(r.ticket.y) + ' ' + n1(r.ticket.w) + ' x ' + n1(r.ticket.h) : 'none') + '; thumb ' + (r.thumb ? n1(r.thumb.x) + ', ' + n1(r.thumb.y) : 'none') + ' (' + n1(d) + ' px from ticketFree)', ok: !!r.ticket && Math.abs(r.ticket.w - M.ticket.w) < 1.5 && Math.abs(r.ticket.h - M.ticket.h) < 1.5 && d < 60 }; });
    m('Nora\'s ticket in hand (.109 x the set\'s scale) is the machine\'s held ticket at s 1.15', () => { const M = K.machine(g, 0, 0, 1.15, { arm: 'offer', u: 1 }), T = K.ticket(g, 0, 0, 0.109, {}); return { a: 'machine holds ' + n1(M.ticket.w) + ' x ' + n1(M.ticket.h), b: 'ticket at s .109: ' + n1(T.rect ? T.rect.w : 43.6) + ' x ' + n1(T.rect ? T.rect.h : 21.8), ok: Math.abs(M.ticket.w - 43.6) < 1.5 && Math.abs(M.ticket.h - 21.8) < 1.5 }; });
    m('Sets\' desk is sized to Family\'s seated child (familyLook().seat x .93)', () => { const s = C.familyLook().seat, D = K.desk.DIM; return { a: 'family seat ' + n1(s.h * 0.93) + ', lid ' + n1(s.desk * 0.93) + ', near edge ' + n1(s.dx * 0.93), b: 'sets seat ' + -D.seat.y + ', lid ' + -D.top.y + ' (topNear ' + -D.topNear.y + '), near edge ' + D.topNear.x, ok: Math.abs(s.h * 0.93 + D.seat.y) < 2 && Math.abs(s.desk * 0.93 + D.topNear.y) < 5 && Math.abs(s.dx * 0.93 - D.topNear.x) < 2 }; });
    m('the boy sits at the desk the classroom marks `boy` (classSitter)', () => { const seen = []; const R = K.classroom(g, { sitter: C.classSitter({ each: (d, id) => { seen.push([id, d.row, d.lane, !!d.boy]); return null; } }) }); const boys = seen.filter(s => s[0] === 'boy'); return { a: 'classSitter seats ' + seen.length + ' children; "boy" at ' + JSON.stringify(boys.map(b => [b[1], b[2]])), b: 'sets anchors.boy row ' + R.anchors.boy.row + ' lane ' + R.anchors.boy.lane + ' of ' + R.anchors.list.length + ' desks', ok: boys.length === 1 && boys[0][3] === true && seen.length === R.anchors.list.length }; });
    m('Ellie\'s heel lands on the slat the bunk room marks `heel` (ellieBunk room: anchors, knock, a contact drawing)', () => { const R = K.bunkRoom.at({}), E = C.ellieBunk(g, { room: R.anchors, pose: 'knock', drawing: 2 }); return { a: 'family heel ' + n1(E.heel[0]) + ', ' + n1(E.heel[1]) + ' contact ' + E.contact + ' reach ' + E.reach, b: 'sets heel ' + R.anchors.heel.x + ', ' + R.anchors.heel.y + ' slatLine ' + R.anchors.slatLine.y, ok: E.contact === true && E.reach !== false && Math.abs(E.heel[1] - R.anchors.slatLine.y) < 1.5 && Math.abs(E.heel[0] - R.anchors.heel.x) < 12 }; });
    m('Ellie\'s hand holds the slat the bunk room marks `hand` (pose reach)', () => { const R = K.bunkRoom.at({}), E = C.ellieBunk(g, { room: R.anchors, pose: 'reach', drawing: 0 }); return { a: 'family slatHand ' + (E.slatHand ? n1(E.slatHand[0]) + ', ' + n1(E.slatHand[1]) : 'none'), b: 'sets hand ' + R.anchors.hand.x + ', ' + R.anchors.hand.y, ok: !!E.slatHand && Math.abs(E.slatHand[0] - R.anchors.hand.x) < 14 && Math.abs(E.slatHand[1] - R.anchors.hand.y) < 24 }; });
    m('Nora at ten fits the top bunk (noraBunk at anchors.top.head: her feet inside the mattress line)', () => { const R = K.bunkRoom.at({}), N = C.noraBunk(g, { x: R.anchors.top.head.x, y: R.anchors.top.head.y, scale: 0.93 * R.scale, drawing: 0 }); return { a: 'nora feet x ' + n1(N.feet.x != null ? N.feet.x : N.feet[0]), b: 'sets top mattress x ' + R.anchors.top.x0 + ' to ' + R.anchors.top.x1, ok: (N.feet.x != null ? N.feet.x : N.feet[0]) <= R.anchors.top.x1 + 1 }; });
    m('the family\'s cake point and table line are the kitchen\'s (crowd family in anchors.group)', () => { const R = K.familyKitchen.at({}), F = C.crowd(g, Object.assign({ kind: 'family' }, R.anchors.group)); return { a: 'family cakeAt ' + n1(F.cakeAt[0]) + ', ' + n1(F.cakeAt[1]) + ' floor ' + n1(F.floor), b: 'sets cake ' + R.anchors.cake.x + ', ' + R.anchors.cake.y + ' tableTop y ' + R.anchors.tableTop.y, ok: Math.abs(F.cakeAt[0] - R.anchors.cake.x) < 2 && Math.abs(F.cakeAt[1] - R.anchors.cake.y) < 2 }; });
    m('Research\'s cake stands where Family\'s crowd asks for it (cake: K.cake)', () => { let got = null; const R = K.familyKitchen.at({}); C.crowd(g, Object.assign({ kind: 'family', cake: (g2, a) => { got = a; return K.cake(g2, a); } }, R.anchors.group)); const k = got && K.cake(g, got); return { a: 'family asks ' + JSON.stringify(got && { x: n1(got.x), y: n1(got.y), w: n1(got.w), candles: got.candles }), b: 'research cake rect ' + JSON.stringify(k && k.rect && { x: n1(k.rect.x), y: n1(k.rect.y), w: n1(k.rect.w), h: n1(k.rect.h) }), ok: !!got && !!k && !!k.rect && Math.abs(k.rect.y + k.rect.h - got.y) < 3 }; });
    m('Research\'s camera is the size Nora holds it (98 x 62 px) and Family\'s cameraHand passes it a place it can draw', () => { const r = C.figure(g, 'nora28', { x: 0, y: 0, scale: 0.93, wear: 'day', pose: 'e2_n28_camera_up', drawing: 1, camera: false }); let got = null; C.cameraHand(g, { x: 500, y: 500, s: 70, camera: (g2, a) => { got = a; return K.camera(g2, a); } }); return { a: 'nora camera ' + n1(r.camera.w) + ' x ' + n1(r.camera.h), b: 'family hands K.camera ' + JSON.stringify(got && { w: n1(got.w), h: n1(got.h), dir: got.dir }) + '; research camera is 240 x 152 at s 1 (ratio ' + (240 / 152).toFixed(3) + ')', ok: !!got && Math.abs(r.camera.w / r.camera.h - 240 / 152) < 0.03 && Math.abs(got.w / got.h - 240 / 152) < 0.03 }; });
    m('the machine reaches the point the machine\'s space gives it for `tuck` (s 3.6 at anchors.machine)', () => { const R = K.machineSpace.at({}), a = R.anchors, M = K.machine(g, a.machine.x, a.machine.y, 3.6, { arm: 'tuck', u: 1, to: a.underCounter }); const d = Math.hypot(M.tip.x - a.underCounter.x, M.tip.y - a.underCounter.y); return { a: 'machine tip ' + n1(M.tip.x) + ', ' + n1(M.tip.y) + ' reach ' + JSON.stringify(M.reach), b: 'sets underCounter ' + a.underCounter.x + ', ' + a.underCounter.y + ' (' + n1(d) + ' px away)', ok: d < 40 }; });
    m('the karaoke console fits the niche of the machine\'s space (336 x 384 at s 1)', () => { const R = K.machineSpace.at({}), a = R.anchors, k = K.karaoke(g, a.console.x, a.console.y, 1, {}); const f = k.footprint || k.body; return { a: 'research console footprint ' + JSON.stringify(f && { x: n1(f.x), w: n1(f.w) }) + ' top y ' + n1(k.top.y != null ? k.top.y : k.top), b: 'sets niche x ' + a.niche.x + ' to ' + (a.niche.x + a.niche.w) + ', y from ' + a.niche.y, ok: !!f && f.x >= a.niche.x && f.x + f.w <= a.niche.x + a.niche.w }; });
    m('the phone\'s delete button as study B\'s fold target: Machine gives a rect by its CENTRE, Research takes one by its top-left corner', () => { const ph = K.phone(g, 1560, 600, 6, { state: 'stopped' }), d = ph.del, asIs = K.studyB(g, null, { fold: 1, target: d }), conv = K.studyB(g, null, { fold: 1, target: { x: d.x - d.w / 2, y: d.y - d.h / 2, w: d.w, h: d.h } }); const f = asIs.foldRect, c = conv.foldRect;
      return { a: 'phone del centre ' + n1(d.x) + ', ' + n1(d.y) + ' ' + n1(d.w) + ' x ' + n1(d.h), b: 'studyB given it as it is lands its top-left at ' + n1(f.x) + ', ' + n1(f.y) + ' (off by ' + n1(f.x - (d.x - d.w / 2)) + ', ' + n1(f.y - (d.y - d.h / 2)) + ' px); converted it lands at ' + n1(c.x) + ', ' + n1(c.y), ok: Math.abs(f.x - (d.x - d.w / 2)) < 1 && Math.abs(f.y - (d.y - d.h / 2)) < 1, note: 'the act page must pass {x: del.x - del.w / 2, y: del.y - del.h / 2, w: del.w, h: del.h}' }; });
    m('study D opens out of the console\'s screen rect (studyD from = karaoke(...).screen)', () => { const k = K.karaoke(g, 960, 770, 1.3, { screen: 'score' }), D = K.studyD(g, null, { open: 0.001, from: k.screen }); const p = D.panel; return { a: 'karaoke screen ' + JSON.stringify({ x: n1(k.screen.x), y: n1(k.screen.y), w: n1(k.screen.w), h: n1(k.screen.h) }), b: 'studyD panel at open ~0 ' + JSON.stringify(p && { x: n1(p.x), y: n1(p.y), w: n1(p.w), h: n1(p.h) }), ok: !!p && Math.abs(p.x - k.screen.x) < 12 && Math.abs(p.y - k.screen.y) < 12 }; });
    m('the choir\'s empty place is inside the ticket\'s photograph (ticket flip 1, photoFrame, crowd)', () => { let gap = null, inner = null; const T = K.ticket(g, 960, 540, 4, { flip: 1, photo: (g2, r) => { const F = K.photoFrame(g2, r, { photo: (g3, q) => { inner = q; const c = C.crowd(g3, q); gap = c.gap; return c; } }); return F; } }); return { a: 'choir gap ' + JSON.stringify(gap && { x: n1(gap.x), y: n1(gap.y), w: n1(gap.w), h: n1(gap.h) }), b: 'photo inner ' + JSON.stringify(inner && { x: n1(inner.x), y: n1(inner.y), w: n1(inner.w), h: n1(inner.h) }), ok: !!gap && !!inner && gap.x >= inner.x && gap.x + gap.w <= inner.x + inner.w && gap.y >= inner.y && gap.y + gap.h <= inner.y + inner.h }; });
    m('the gap in the boy\'s teeth and the gap between two slats can be matched (both are rects with a width and a height)', () => { const G = C.gapSmile(g, { x: 960, y: 540, w: 900, open: 1 }), c = camOf('bedroom', 'gap'), R = K.bedroom.at(A(c)), s = R.anchors.slatGap; return { a: 'family gap ' + n1(G.gap.w) + ' x ' + n1(G.gap.h) + ' at w 900 (ratio ' + (G.gap.h / G.gap.w).toFixed(2) + ')', b: 'sets slatGap at cams.gap ' + n1(s.w) + ' x ' + n1(s.h) + ' (ratio ' + (s.h / s.w).toFixed(2) + '); slatPair ' + n1(R.anchors.slatPair.w) + ' x ' + n1(R.anchors.slatPair.h), ok: G.gap.w > 0 && G.gap.h > 0 && s.w > 0 }; });
    m('Ellie stands in the pool of light at the scale the kitchen gives (marks.ellie.s)', () => { const R = K.ellieKitchen.at({}), mk = R.anchors.ellie, E = C.figure(g, 'ellie', { x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing }); return { a: 'family Ellie ' + n1(mk.y - (E.head[1] != null ? E.head[1] : E.head.y)) + ' px tall at s ' + mk.s, b: 'sets sized the room for ' + mk.h + ' px', ok: Math.abs((mk.y - (E.head[1] != null ? E.head[1] : E.head.y)) - mk.h) < 40 }; });
    m('heights at the sets\' scale: nora28, nora12, nora10, ellie6, boy against POPP.ep02.SCALE x the adult', () => { const hOf = id => { const r = C.figure(g, id, { x: 0, y: 0, scale: 0.93 }); const top = r.top != null ? r.top : (r.head[1] != null ? r.head[1] : r.head.y); return -top; }; const a = hOf('nora28'), S = C.SCALE, got = { nora12: hOf('nora12') / a, nora10: hOf('nora10') / a, ellie6: hOf('ellie6') / a, boy: hOf('boy') / a };
      return { a: 'nora28 ' + n1(a) + ' px; ratios ' + Object.keys(got).map(k => k + ' ' + got[k].toFixed(3)).join(', '), b: 'SCALE ' + JSON.stringify(S), ok: Object.keys(got).every(k => Math.abs(got[k] - S[k]) < 0.03) }; });
    // the words on the phone's screen against the fingertips Nora's hand lays over it (the header's order: back, phone, front)
    m('the words on Machine\'s phone under the fingertips of Nora\'s hand (noraHand front layer over phone {screen: message, transcript: 1}; the thumb kept on the bottom bezel)', () => {
      const G = P.env.SG, sc = 9, texts = [], ft = G.fillText;
      P.env.fresh(G, TOK.night);
      G.fillText = function (s, x, y) { const M = G.getTransform(), w = G.measureText(s).width, px = parseFloat((G.font.match(/([\d.]+)px/) || [0, 0])[1]), al = G.textAlign, x0 = al === 'center' ? x - w / 2 : al === 'right' || al === 'end' ? x - w : x;
        const a = M.transformPoint(new DOMPoint(x0, y - px * 0.75)), b = M.transformPoint(new DOMPoint(x0 + w, y + px * 0.2)); texts.push({ s: String(s), x0: Math.min(a.x, b.x), y0: Math.min(a.y, b.y), x1: Math.max(a.x, b.x), y1: Math.max(a.y, b.y) }); return ft.apply(this, arguments); };
      let ph; try { ph = K.phone(G, 960, 560, sc, { screen: 'message', dot: 1, transcript: 1, reply: 'empty', compose: 'stopped' }); } finally { G.fillText = ft; }
      P.env.fresh(G, '#000000'); C.noraHand(G, { layer: 'front', x: 960, y: 560, scale: sc, thumb: { x: 960 + 21 * sc, y: 560 + 48 * sc }, press: 0, hover: 0 });   // the thumb on the bottom bezel (hover 0: the default hover lifts it above its target): only the four fingertips are over the screen
      const u = P.env.pixels(G), bg = P.env.u32Of('#000000');
      const cover = t => { let n = 0, tot = 0; for (let y = Math.max(0, Math.floor(t.y0)); y < Math.min(1080, Math.ceil(t.y1)); y++) for (let x = Math.max(0, Math.floor(t.x0)); x < Math.min(1920, Math.ceil(t.x1)); x++) { tot++; if (u[y * 1920 + x] !== bg) n++; } return tot ? Math.round(n / tot * 100) : 0; };
      const left = 960 - 25 * sc; let reach = 0; for (let y = 0; y < 560 + 8 * sc; y++) for (let x = Math.round(left); x < 960; x++)   /* the rows of the upper fingers, clear of the thumb */ if (u[y * 1920 + x] !== bg && x - left > reach) reach = x - left;
      const hid = texts.map(t => [t.s, cover(t)]).filter(t => t[1] >= 5 && !/^(SEND|DELETE)$/.test(t[0]));
      return { a: 'nora: the fingertips reach ' + Math.round(reach) + ' px in from the phone\'s left edge (' + Math.round(reach / (50 * sc) * 100) + '% of its ' + 50 * sc + ' px width, phone s ' + sc + ')', b: 'machine: ' + texts.length + ' strings on the screen; covered by the front layer: ' + (hid.length ? hid.map(t => '"' + t[0] + '" ' + t[1] + '%').join(', ') : 'none'), ok: hid.length === 0,
        note: 'the message\'s third line and the transcript line begin under her fingers: the words lose their first letters. Either the phone keeps its words out of the left ' + Math.round(reach / (50 * sc) * 100) + '% between the fingers\' rows when it is held, or the fingertips stop at the bezel' };
    });
    return out;
  };

  // ====================================================================================== the two palettes of the shared rig
  // The act template switches POPW to 'editorial' and leaves POPP alone. Does an Episode 02 figure change if a page also
  // switches POPP? -> [{who, same}]
  P.paletteCheck = () => {
    const g = P.env.SG, out = [];
    const shot = f => { P.env.fresh(g, TOK.night); f(g); return P.hashPx(P.env.pixels(g)); };
    const list = [['nora28', g2 => C.figure(g2, 'nora28', { x: 960, y: 950, scale: 1.3 })], ['nora12', g2 => C.figure(g2, 'nora12', { x: 960, y: 950, scale: 1.3 })], ['nora10', g2 => C.figure(g2, 'nora10', { x: 960, y: 950, scale: 1.3 })], ['ellie', g2 => C.figure(g2, 'ellie', { x: 960, y: 950, scale: 1.3 })],
      ['ellie6', g2 => C.figure(g2, 'ellie6', { x: 960, y: 950, scale: 1.3 })], ['boy', g2 => C.figure(g2, 'boy', { x: 960, y: 950, scale: 1.3 })], ['baby', g2 => C.figure(g2, 'baby', { x: 960, y: 500, scale: 3 })], ['classKid 4', g2 => C.classKid(g2, 4, { x: 800, y: 950, scale: 2, desk: true })],
      ['noraFace 28', g2 => C.noraFace(g2, { age: 28, x: 960, y: 620, scale: 1 })], ['crowd family', g2 => C.crowd(g2, { kind: 'family', x: 260, y: 140, w: 1400, h: 800 })], ['ellieBunk', g2 => C.ellieBunk(g2, { x: 900, y: 800, scale: 1.8, bed: true })], ['noraBunk', g2 => C.noraBunk(g2, { x: 500, y: 600, scale: 2 })]];
    for (const [who, f] of list) { const a = shot(f); POPP.setPalette('editorial'); let b; try { b = shot(f); } finally { POPP.setPalette('bright'); } out.push({ who, same: a === b }); }
    return out;
  };
  // ====================================================================================== a page's callback that is NOT well behaved
  // Each piece that takes a drawing callback is given one that changes the context and does not put it back. `left` is
  // what is still changed when the piece returns: [] = the piece fences its callback.
  P.fences = () => {
    const out = [], g = P.env.SG;
    const dirty = g2 => { g2.globalAlpha = 0.5; g2.fillStyle = TOK.slate; g2.strokeStyle = TOK.burnt; g2.lineWidth = 7; g2.translate(3, 4); };
    const test = (api, run) => {
      // first with a callback that touches nothing: what the function leaves by itself (its own leak, reported by the smoke)
      P.env.fresh(g, TOK.cream); const b0 = P.env.stateOf(g); let own = [];
      try { run(g, () => {}); const a0 = P.env.stateOf(g); own = Object.keys(b0).filter(k => b0[k] !== a0[k]); } catch (e) { }
      P.env.fresh(g, TOK.cream); const before = P.env.stateOf(g); let called = 0, err = null;
      try { run(g, g2 => { called++; dirty(g2); }); } catch (e) { err = String(e && e.message || e); }
      const after = P.env.stateOf(g); out.push({ api, called, left: Object.keys(before).filter(k => before[k] !== after[k] && !own.includes(k)), leftWithACleanCallback: own, err });
    };
    test('sets  K.bedroom {phoneFn}', (g, d) => K.bedroom(g, { phoneFn: g2 => d(g2) }));
    test('sets  K.bedroom {desks: 1, sitter}', (g, d) => K.bedroom(g, { desks: 1, sitter: g2 => d(g2) }));
    test('sets  K.classroom {sitter}', (g, d) => K.classroom(g, { sitter: g2 => d(g2) }));
    test('machine  K.ticket {flip: 1, photo}', (g, d) => K.ticket(g, 960, 540, 3, { flip: 1, photo: g2 => d(g2) }));
    test('machine  K.ticket {mask}', (g, d) => K.ticket(g, 960, 540, 3, { mask: g2 => d(g2) }));
    test('research  K.photoFrame {photo}', (g, d) => K.photoFrame(g, { x: 360, y: 190, w: 1200, h: 700 }, { photo: g2 => d(g2) }));
    test('nora  C.figure nora28 e2_n28_chair_phone {phone}', (g, d) => C.figure(g, 'nora28', { x: 960, y: 930, scale: 0.93, seat: CHAIR(), pose: 'e2_n28_chair_phone', phone: g2 => d(g2) }));
    test('nora  C.figure nora28 e2_n28_chair_ticket #3 {ticket}', (g, d) => C.figure(g, 'nora28', { x: 960, y: 930, scale: 0.93, seat: CHAIR(), pose: 'e2_n28_chair_ticket', drawing: 3, ticket: g2 => d(g2) }));
    test('nora  C.figure nora28 e2_n28_camera_up {camera}', (g, d) => C.figure(g, 'nora28', { x: 960, y: 930, scale: 0.93, wear: 'day', pose: 'e2_n28_camera_up', camera: g2 => d(g2) }));
    test('family  C.classKid {desk}', (g, d) => C.classKid(g, 0, { x: 800, y: 950, scale: 2, desk: g2 => d(g2) }));
    test('family  C.babyHand {finger}', (g, d) => C.babyHand(g, { x: 960, y: 560, s: 300, finger: g2 => d(g2) }));
    test('family  C.slatHand {slat}', (g, d) => C.slatHand(g, { x: 960, y: 560, s: 300, slat: g2 => d(g2) }));
    test('family  C.cameraHand {camera}', (g, d) => C.cameraHand(g, { x: 960, y: 540, s: 260, camera: g2 => d(g2) }));
    test('family  C.crowd {kind: family, cake}', (g, d) => C.crowd(g, { kind: 'family', x: 260, y: 140, w: 1400, h: 800, cake: g2 => d(g2) }));
    return out;
  };

  // ====================================================================================== what a colour option does with a colour that is not a token
  // Each colour option is given: a token NAME that is also a CSS colour ('plum': CSS plum is #DDA0DD, the token is
  // #7B5E8C), a hex that is no token (#123456), and one of Episode 01's reserved colours (#F8CC00). -> for each, 'refused'
  // (it threw), 'token' (the name was read as the token), or the px of the wrong colour it drew.
  P.colourOptions = () => {
    const out = [], g = P.env.SG, V = P.env.u32Of;
    const count = hex => { const u = P.env.pixels(g), v = V(hex); let n = 0; for (let i = 0; i < u.length; i++) if (u[i] === v) n++; return n; };
    const probe = (kit, api, opt, run) => {
      const r = { kit, api, option: opt };
      for (const [what, value, drawn] of [['name', 'plum', '#DDA0DD'], ['hex', '#123456', '#123456'], ['reserved', '#F8CC00', '#F8CC00']]) {
        P.env.fresh(g, TOK.cream);
        try { run(g, value); const n = count(drawn), tok = what === 'name' ? count(TOK.plum) : 0; r[what] = n > 0 ? n + ' px of ' + drawn : tok > 0 ? 'token' : 'nothing of it drawn'; }
        catch (e) { r[what] = 'refused'; }
      }
      out.push(r);
    };
    probe('machine', 'K.gear', 'colour', (g, c) => K.gear(g, 960, 540, 300, { colour: c }));
    probe('machine', 'K.ticket', 'colour', (g, c) => K.ticket(g, 960, 540, 3, { colour: c }));
    probe('machine', 'K.phone', 'body', (g, c) => K.phone(g, 960, 540, 8, { body: c }));
    probe('machine', 'K.machine', 'enamel', (g, c) => K.machine(g, 960, 880, 5, { enamel: c }));
    probe('machine', 'K.tape', 'colour', (g, c) => K.tape(g, { path: PATH, u: 0.6, colour: c }));
    probe('machine', 'K.sixNotes', 'dotColour', (g, c) => K.sixNotes(g, 400, 600, 2, { u: 2, dotColour: c }));
    probe('machine', 'K.recLight', 'socket', (g, c) => K.recLight(g, 960, 540, 120, { socket: c }));
    probe('machine', 'K.wavePaper', 'colour', (g, c) => K.wavePaper(g, 10, 540, 1, { colour: c }));
    probe('machine', 'K.ticketBars', 'colour', (g, c) => K.ticketBars(g, { xs: [600, 960], top: 120, floorY: 930, colour: c }));
    probe('machine', 'K.phoneStand', 'colour', (g, c) => K.phoneStand(g, 960, 900, 3, { colour: c }));
    probe('sets', 'K.setGuides', 'colour', (g, c) => { const R = K.classroom(g, {}); K.setGuides(g, R, { colour: c }); });
    probe('research', 'K.sourceCard', 'bar', (g, c) => K.sourceCard(g, 'A', 96, 54, { bar: c }));
    probe('research', 'K.sourceCard', 'fill', (g, c) => K.sourceCard(g, 'A', 96, 54, { fill: c }));
    probe('research', 'K.studyD', 'barColour', (g, c) => K.studyD(g, null, { barColour: c, cues: { close: null } }));
    probe('research', 'K.studyD', 'bg', (g, c) => K.studyD(g, null, { bg: c }));
    probe('research', 'K.studyB', 'ink', (g, c) => K.studyB(g, null, { ink: c }));
    probe('research', 'K.labSquare', 'colour', (g, c) => K.labSquare(g, 960, 540, 300, { colour: c }));
    probe('research', 'K.labButton', 'colour', (g, c) => K.labButton(g, 960, 800, 3, { colour: c }));
    probe('research', 'K.labFinger', 'colour', (g, c) => K.labFinger(g, 960, 300, 2.2, { colour: c }));
    probe('research', 'K.thoughtBubble', 'fill', (g, c) => K.thoughtBubble(g, 960, 440, 700, 420, { fill: c }));
    probe('research', 'K.foldSquare', 'back', (g, c) => K.foldSquare(g, { x: 300, y: 240, w: 400, h: 400 }, { x: 1300, y: 700, w: 196, h: 228 }, 0.75, { back: c }));
    probe('research', 'K.outline', 'fill', (g, c) => K.outline(g, 960, 980, 820, 3, { fill: c }));
    probe('research', 'K.selfPortrait', 'paper', (g, c) => K.selfPortrait(g, 960, 540, 2.4, { paper: c }));
    probe('research', 'K.latchBox', 'colour', (g, c) => K.latchBox(g, 960, 800, 2.2, { colour: c }));
    probe('research', 'K.camera', 'colour', (g, c) => K.camera(g, 960, 540, 3, { colour: c }));
    probe('research', 'K.invitation', 'paper', (g, c) => K.invitation(g, 960, 540, 3, { paper: c }));
    probe('research', 'K.choirPoster', 'paper', (g, c) => K.choirPoster(g, 960, 540, 2.2, { paper: c }));
    probe('research', 'K.noteMark', 'ink', (g, c) => K.noteMark(g, 900, 700, 500, { ink: c }));
    probe('research', 'K.photoFrame', 'wall', (g, c) => K.photoFrame(g, { x: 360, y: 190, w: 1200, h: 700 }, { wall: c }));
    probe('nora', 'C.noraBunk', 'blanket', (g, c) => C.noraBunk(g, { x: 500, y: 600, scale: 2.2, blanket: c }));
    probe('nora', 'C.noraBunk', 'pillow', (g, c) => C.noraBunk(g, { x: 500, y: 600, scale: 2.2, drawing: 2, pillow: c }));
    probe('family', 'C.babyHand', 'sleeve', (g, c) => C.babyHand(g, { x: 960, y: 560, s: 300, sleeve: c }));
    probe('family', 'C.slatHand', 'sleeve', (g, c) => C.slatHand(g, { x: 960, y: 560, s: 300, sleeve: c }));
    probe('family', 'C.headHand', 'babySkin', (g, c) => C.headHand(g, { x: 960, y: 560, s: 300, babySkin: c }));
    probe('family', 'C.cameraHand', 'sleeve', (g, c) => C.cameraHand(g, { x: 960, y: 540, s: 260, sleeve: c }));
    probe('family', 'C.gapSmile', 'skin (face: true)', (g, c) => C.gapSmile(g, { x: 960, y: 540, w: 900, face: true, skin: c }));
    probe('family', 'C.figure baby', 'mark', (g, c) => C.figure(g, 'baby', { x: 960, y: 420, scale: 3.7, state: 'cry', mark: c }));
    probe('family', 'C.familyLook', 'hair (then Ellie is drawn)', (g, c) => { const was = C.familyLook().hair; try { C.familyLook({ followNora: false, hair: c }); C.figure(g, 'ellie', { x: 960, y: 950, scale: 1.3 }); } finally { C.familyLook({ followNora: true, hair: was }); } });
    return out;
  };

  // ====================================================================================== the shared rig's own state: the base line for a leak
  // Every shared pose on the shared figure, drawing 0, through the same counters as the smoke. -> the calls that leave
  // something changed (a leak an Episode 02 figure shares with these is the shared rig's, not a kit's).
  P.rigLeaks = () => {
    const out = { calls: 0, leaking: [] };
    P.env.instrument(true);
    try {
      for (const pose of Object.keys(POPP._POSES).filter(n => !/^e2_/.test(n))) {
        const seat = (POPP._POSES[pose].keys[0] || {}).seat;
        const r = P.env.runOne({ kit: 'shared', fn: 'figure', label: 'shared ' + pose, bg: TOK.paper, scan: false, run: g => POPP.figure(g, 'sam', Object.assign({ pose, drawing: 0, x: 960, y: 930, scale: 0.93 }, seat ? { seat: 48 } : null)) }, -1, true).rec;
        out.calls++; if (r.leaks || r.threw) out.leaking.push({ pose, leaks: r.leaks || null, threw: r.threw || null });
      }
    } finally { P.env.instrument(false); }
    return out;
  };
})();
