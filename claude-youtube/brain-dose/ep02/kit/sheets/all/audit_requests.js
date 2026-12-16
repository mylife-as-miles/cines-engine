/*
 * kit/sheets/all/audit_requests.js: the requests audit. Calls the real kit functions on a scratch canvas and writes
 * what they return and what they draw (pixel boxes) to window.RESULT; then draws the D1 / D2 evidence frames on #c.
 * Reads only. Deterministic. Every measure is wrapped: a throw is recorded as {ERROR} and the rest still runs.
 */
(function () {
  'use strict';
  const K = POPW.ep02, C = POPP.ep02, TOK = K.TOK, TAU = Math.PI * 2;
  POPW.setPalette('editorial');
  const W = 1920, H = 1080;
  const sc = document.createElement('canvas'); sc.width = W; sc.height = H;
  const g = sc.getContext('2d', { willReadFrequently: true });
  const R = {};

  // ------------------------------------------------------------------ helpers
  const r1 = v => Math.round(v * 10) / 10;
  function rd(o, depth) {
    depth = depth == null ? 6 : depth;
    if (o == null) return o === undefined ? '(undefined)' : null;
    if (typeof o === 'number') return isFinite(o) ? Math.round(o * 100) / 100 : String(o);
    if (typeof o === 'function') return '(function)';
    if (typeof o !== 'object') return o;
    if (depth <= 0) return '(...)';
    if (Array.isArray(o)) { const a = o.slice(0, 40).map(v => rd(v, depth - 1)); for (const k of ['x', 'y', 'r']) if (typeof o[k] === 'number') a.push(k + '=' + r1(o[k])); return a; }
    const out = {}; for (const k in o) out[k] = rd(o[k], depth - 1); return out;
  }
  const keys = o => (o && typeof o === 'object') ? Object.keys(o) : String(o);
  const full = a => a ? rd(Object.assign({}, a)) : rd(a);   // an [x, y] point that also carries named fields
  const listOf = x => Array.isArray(x) ? x.slice() : (x && typeof x === 'object') ? Object.keys(x) : x;
  const P = p => p == null ? null : Array.isArray(p) ? { x: p[0], y: p[1] } : { x: p.x, y: p.y };
  const dist = (a, b) => { a = P(a); b = P(b); return (a && b) ? r1(Math.hypot(a.x - b.x, a.y - b.y)) : null; };
  function clear() { if (g.reset) g.reset(); else { g.setTransform(1, 0, 0, 1, 0, 0); } g.clearRect(0, 0, W, H); }
  const data = () => g.getImageData(0, 0, W, H).data;
  function boxOf(d, test, y0c, y1c) {
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, n = 0;
    for (let y = (y0c || 0); y < (y1c == null ? H : y1c); y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4;
      if (test ? test(d[i], d[i + 1], d[i + 2], d[i + 3]) : d[i + 3] > 24) { n++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    return n ? { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, x1, y1, n } : null;
  }
  const bbox = (test, y0, y1) => boxOf(data(), test, y0, y1);
  const rgb = hex => [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];
  const isCol = hex => { const c = rgb(hex); return (r, gg, b, a) => a > 200 && Math.abs(r - c[0]) < 3 && Math.abs(gg - c[1]) < 3 && Math.abs(b - c[2]) < 3; };
  function diffBox(a, b) {
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1, n = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4;
      if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) + Math.abs(a[i + 3] - b[i + 3]) > 24) { n++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    return n ? { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, x1, y1, n } : null;
  }
  // every string drawn, with its size on the page (font px x the transform's scale)
  const TL = []; let TLon = false;
  for (const fn of ['fillText', 'strokeText']) {
    const f0 = CanvasRenderingContext2D.prototype[fn];
    CanvasRenderingContext2D.prototype[fn] = function (s, x, y, mw) {
      if (TLon) { const m = this.getTransform(), k = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), p = /(\d+(?:\.\d+)?)px/.exec(this.font); TL.push({ s: String(s), px: p ? r1(parseFloat(p[1]) * k) : null, font: this.font.replace(/"/g, '') }); }
      return mw === undefined ? f0.call(this, s, x, y) : f0.call(this, s, x, y, mw);
    };
  }
  function texts(fn) {
    TL.length = 0; TLon = true; let ret; try { ret = fn(); } finally { TLon = false; }
    const seen = {}, out = []; for (const t of TL) { const k = t.s + '|' + t.px + '|' + t.font; if (!seen[k]) { seen[k] = 1; out.push(t); } }
    return { ret, texts: out };
  }
  function M(key, fn) { try { clear(); R[key] = fn(); } catch (e) { R[key] = { ERROR: String(e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : e) }; } }
  const frame = c => EP.frameIn(c.px, c.py, c.z);
  const setAt = (name, f, more) => K[name](g, Object.assign({ x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale }, more));
  const FIG = (id, o) => C.figure(g, id, o);

  function run() {
    // ================================================================ 1. names
    M('names', () => {
      const lists = { sets: listOf(K.sets), props: listOf(K.props), graphics: listOf(K.graphics) };
      const all = [].concat(lists.sets, lists.props, lists.graphics), statics = {};
      for (const n of all) { const ks = typeof K[n] === 'function' ? Object.keys(K[n]) : null; if (ks && ks.length) statics[n] = ks; }
      const dup = all.filter((n, i) => all.indexOf(n) !== i);
      const poses = Object.keys(POPP._POSES).filter(n => /^e2_/.test(n)), table = {};
      for (const n of poses) { const d = POPP._POSES[n]; table[n] = { n: d.keys ? d.keys.length : null, loop: d.loop, hold: d.hold, holds: d.holds || d.h || null, other: Object.keys(d).filter(k => !/^(keys|loop|hold|holds)$/.test(k)) }; }
      return { K_keys: Object.keys(K), lists, duplicatesAcrossLists: dup, statics, C_keys: Object.keys(C), cast: listOf(C.cast), hooks: listOf(C.hooks), C_poses: listOf(C.poses), SCALE: C.SCALE,
        e2_poses: table, e2_notPrefixed: listOf(C.poses) && Array.isArray(listOf(C.poses)) ? listOf(C.poses).filter(n => !/^e2_/.test(n)) : null,
        sharedCastIds: POPP.ids ? POPP.ids.slice(0, 60) : Object.keys(POPP.cast || {}), castSpecs: Object.fromEntries(listOf(C.cast).map(id => [id, Object.keys(C.cast[id] || {})])),
        BDR_wordmark: typeof BDR.wordmark, EP_keys: Object.keys(EP), EP_SONG: rd(EP.SONG), EP_take: (() => { try { return rd(EP.take()); } catch (e) { return String(e); } })() };
    });

    // ================================================================ 2. the bedroom, the phone, the stand (L8, L13, L11, L34)
    let BED = null;
    M('bedroom', () => {
      const r = K.bedroom(g, { x: 0, y: 0, scale: 1 }); BED = r; const A = r.anchors;
      return { resultKeys: keys(r), topLevelMarks: r.marks === undefined ? '(no result.marks)' : keys(r.marks), anchorKeys: keys(A), standPhone: rd(A.standPhone), pillowPhone: rd(A.pillowPhone), stand: rd(A.stand), phone: rd(A.phone),
        bedside: rd(A.bedside), chair: rd(A.chair), bedSeat: rd(A.bedSeat), pillow: rd(A.pillow), slatGap: rd(A.slatGap), slatPair: rd(A.slatPair), slatEnds: rd(A.slatEnds), empty: rd(A.empty), marks: rd(A.marks), state: rd(r.state), floorY: r.floorY,
        hasFront: r.hasFront, staticKeys: Object.keys(K.bedroom), cams: rd(K.bedroom.cams), deskSlot0: rd(A.deskSlots && A.deskSlots[0]), desksNow: A.desks ? A.desks.length : null, chairToBedside: A.bedside.x - A.chair.x };
    });
    M('bedroom_phone_pixels', () => {
      clear(); K.bedroom(g, { x: 0, y: 0, scale: 1, phone: false }); const a = data();
      clear(); K.bedroom(g, { x: 0, y: 0, scale: 1 }); const b = data();
      clear(); K.bedroom(g, { x: 0, y: 0, scale: 1, phone: 'pillow' }); const c = data();
      return { standMinusNone: diffBox(a, b), pillowMinusNone: diffBox(a, c) };
    });
    M('phoneStand', () => {
      const s = K.phoneStand(g, 1150, 606.8, 0.9, { layer: 'back' });
      return { keys: keys(s), phone: rd(s.phone), seat: rd(s.seat), base: rd(s.base), top: rd(s.top), rot: s.rot, phoneAt09: rd(typeof s.phoneAt === 'function' ? s.phoneAt(0.9) : s.phoneAt), s: s.s };
    });
    M('phone', () => {
      const out = {};
      clear(); const p1 = K.phone(g, 500, 500, 1, {}); out.s1 = { body: rd(p1.body), screen: rd(p1.screen), pixels: bbox(), keys: keys(p1) };
      clear(); const p9 = K.phone(g, 1150, 551, 0.9, {}); out.s09 = { body: rd(p9.body), pixels: bbox(), bottom: rd(p9.bottom) };
      clear(); const rc = K.phone(g, 960, 540, 10, { screen: 'recorder', state: 'stopped' }); out.recorder10 = { keys: keys(rc), body: rd(rc.body), screen: rd(rc.screen), del: rd(rc.del), send: rd(rc.send), bin: rd(rc.bin), dot: rd(rc.dot), trace: rd(rc.trace) };
      clear(); const ms = K.phone(g, 960, 540, 10, { screen: 'message', transcript: 1, reply: 'empty', dot: 1 }); out.message10 = { keys: keys(ms), dot: rd(ms.dot), recDot: rd(ms.recDot), send: rd(ms.send), del: rd(ms.del), bin: rd(ms.bin), play: rd(ms.play), bubble: rd(ms.bubble), text: rd(ms.text), transcript: rd(ms.transcript), reply: rd(ms.reply) };
      clear(); const mc = K.phone(g, 960, 540, 10, { screen: 'message', compose: 'recording' }); out.messageRecording = { keys: keys(mc), recDot: rd(mc.recDot), send: rd(mc.send), recPixels: (bbox(isCol(TOK.rec)) || {}).n || 0 };
      clear(); const dr = K.phone(g, 960, 540, 10, { screen: 'draft' }); out.draft10 = { keys: keys(dr), cursor: rd(dr.cursor), field: rd(dr.field), send: rd(dr.send) };
      clear(); const rot = K.phone(g, 960, 540, 10, { screen: 'recorder', rot: -0.3 }); out.rotated = { del: rd(rot.del), send: rd(rot.send) };
      // what is written, and how large, at s 6 and s 10 and at the bedside size
      for (const s of [0.9, 1.53, 6, 10]) { clear(); const t = texts(() => K.phone(g, 960, 540, s, { screen: 'message', transcript: 1 })); out['message_text_s' + s] = t.texts.map(x => x.s + ' @' + x.px).slice(0, 14); }
      for (const s of [6, 10]) { clear(); const t = texts(() => K.phone(g, 960, 540, s, { screen: 'recorder' })); out['recorder_text_s' + s] = t.texts.map(x => x.s + ' @' + x.px).slice(0, 10); }
      clear(); const t3 = texts(() => K.phone(g, 960, 540, 10, { screen: 'draft' })); out.draft_text_s10 = t3.texts.map(x => x.s + ' @' + x.px);
      // options the rows ask for
      out.accepts = {};
      for (const [nm, o] of [['recorder pulse', { pulse: 1 }], ['recorder deleted', { state: 'deleted' }], ['recorder press del', { press: 'del' }], ['message playing', { screen: 'message', playing: true, u: 0.4 }], ['draft close', { screen: 'draft', close: 1 }], ['off', { screen: 'off' }]]) { try { clear(); K.phone(g, 960, 540, 10, o); out.accepts[nm] = 'ok'; } catch (e) { out.accepts[nm] = String(e.message); } }
      return out;
    });

    // ================================================================ 3. the machine at the bedside and in its space (L9, L13, L14, L25, L27, L35)
    M('machine_bedside', () => {
      const out = {};
      for (const [nm, o] of [['rest', { facing: -1 }], ['offer_1214_586', { facing: -1, arm: 'offer', to: { x: 1214, y: 586 } }], ['wait_1214_586', { facing: -1, arm: 'wait', to: { x: 1214, y: 586 } }],
        ['offer_1205_500', { facing: -1, arm: 'offer', to: { x: 1205, y: 500 } }], ['wait_1205_500', { facing: -1, arm: 'wait', to: { x: 1205, y: 500 } }], ['offer_1205_500_holdFalse', { facing: -1, arm: 'offer', to: { x: 1205, y: 500 }, hold: false }],
        ['rise', { facing: -1, arm: 'rise' }]]) {
        clear(); const a = K.machine(g, 1271, 646, 1.15, o), px = bbox();
        out[nm] = { ticketFree: rd(a.ticketFree), ticket: rd(a.ticket), ticketPrint: rd(a.ticketPrint), tip: rd(a.tip), shoulder: rd(a.shoulder), reach: rd(a.reach), holding: a.holding, base: rd(a.base), box: rd(a.box), pixels: px, baseRowPixels: bbox(null, 632, 652) };
        if (nm === 'rest') out.keys = keys(a);
      }
      const A = BED.anchors; out.bedsideTop = rd(A.bedside); out.standPhoneTopEdge = A.standPhone.y - 45; out.standPhoneRightEdge = A.standPhone.x + 22.5;
      return out;
    });
    M('machine_large', () => {
      const out = {};
      for (const s of [4.8, 5]) for (const arm of ['rest', 'rise', 'offerUs', 'tuck']) {
        clear(); const a = K.machine(g, 960, 770, s, { arm, turn: arm === 'offerUs' ? 1 : 0 }), px = bbox();
        out[arm + '_s' + s] = { top: px.y, height: 770 - px.y, left: px.x, right: px.x1, bottom: px.y1, anchorTop: rd(a.top), box: rd(a.box) };
      }
      clear(); const b = K.machine(g, 960, 770, 5, { arm: 'rest', turn: 0 }); const body = bbox(null, 0, 1080);
      out.note = 'height = 770 - the topmost drawn pixel';
      const opts = {};
      for (const [nm, o] of [['turn 1', { turn: 1 }], ['turn 2 hatch 1', { turn: 2, hatch: 1 }], ['casing 1 tension 1', { turn: -0.55, casing: 1, tension: 1 }], ['print 1', { print: 1 }], ['feed .5', { feed: 0.5 }], ['stamp 1', { stamp: 1, ticket: { seal: 1 } }], ['shuffle 1', { shuffle: 1 }], ['squeak', { squeak: 0.5 }], ['gear true', { gear: true, t: 1 }], ['arm take', { arm: 'take', u: 1, print: 1 }], ['offer from take', { arm: 'offer', from: 'take', u: 0.3 }], ['tuck from offer u .5', { arm: 'tuck', from: 'offer', u: 0.5 }]]) {
        try { clear(); const a = K.machine(g, 960, 770, 5, o); opts[nm] = { hatch: rd(a.hatch), button: rd(a.button), gearWindow: rd(a.gearWindow), ticket: rd(a.ticket), feed: rd(a.feed), feedTop: rd(a.feedTop), die: rd(a.die), slot: rd(a.slot), tray: rd(a.tray) }; } catch (e) { opts[nm] = String(e.message); }
      }
      out.options = opts; out.walk = rd(K.machine.walk ? K.machine.walk(0.5, 4, 120) : null);
      return out;
    });
    M('machineSpace', () => {
      const r = K.machineSpace(g, { x: 0, y: 0, scale: 1 }), A = r.anchors, out = { resultKeys: keys(r), anchorKeys: keys(A), anchors: rd(A), floorY: r.floorY, hasFront: r.hasFront, cams: rd(K.machineSpace.cams) };
      const before = data();
      out.tuck = {};
      for (const s of [3, 3.6, 4.8]) {
        clear(); K.machineSpace(g, { x: 0, y: 0, scale: 1 }); const a = K.machine(g, A.machine.x, A.machine.y, s, { arm: 'tuck', to: A.underCounter });
        const d0 = K.machine(g, A.machine.x, A.machine.y, s, { arm: 'tuck' });
        out.tuck['s' + s] = { tip: rd(a.tip), ticket: rd(a.ticket), tipToUnderCounter: dist(a.tip, A.underCounter), defaultTip: rd(d0.tip), reach: rd(a.reach), shoulderToTarget: dist(a.shoulder, A.underCounter) };
      }
      clear(); K.machineSpace(g, { x: 0, y: 0, scale: 1 }); K.machine(g, A.machine.x, A.machine.y, 3.6, { arm: 'tuck', to: A.underCounter }); const m1 = data(); const rr2 = K.machineSpace(g, { x: 0, y: 0, scale: 1, draw: false });
      // front() over the machine: where does it change the picture?
      clear(); const r3 = K.machineSpace(g, { x: 0, y: 0, scale: 1 }); K.machine(g, A.machine.x, A.machine.y, 3.6, { arm: 'tuck', to: A.underCounter }); const m2 = data(); r3.front(); const m3 = data();
      out.frontChanges = diffBox(m2, m3); out.frontType = typeof r3.front; out.drawFalseKeys = keys(rr2);
      // the niche against the prop
      out.niche = rd(A.niche);
      return out;
    });

    // ================================================================ 4. the desk, the class, the bunk (L10, L28, L29, L32)
    let CLS = null, BUNK = null;
    M('desk_and_class', () => {
      const out = { DIM: rd(K.desk.DIM), deskAt0: rd(K.desk(null, 0, 0, 1, {})), look: rd(C.familyLook(), 3) };
      clear(); const r = K.classroom(g, { x: 0, y: 0, scale: 1 }); CLS = r; const A = r.anchors;
      out.classroom = { resultKeys: keys(r), anchorKeys: keys(A), front: rd(A.front), boy: rd(A.boy), rows: A.desks ? A.desks.map(row => row.length) : null, list: A.list ? A.list.length : null, board: rd(A.board), marks: rd(A.marks), floorY: r.floorY, cams: rd(K.classroom.cams), boyIsRow1Lane0: A.desks && A.desks[1] && A.boy === A.desks[1][0] || (A.desks && A.desks[1] && A.boy && A.desks[1][0] && A.boy.x === A.desks[1][0].x && A.boy.seat.y === A.desks[1][0].seat.y) };
      const d = A.boy;
      clear(); const i1 = C.classKid(g, 'boy', { desk: d }); const px = bbox();
      out.boyOnDesk = { hip: rd(i1.hip), head: rd(i1.head), footF: rd(i1.footF), footB: rd(i1.footB), handF: rd(i1.handF), handB: rd(i1.handB), seat: rd(d.seat), topNear: rd(d.topNear), top: rd(d.top), fs: d.fs, pixels: px, hipAboveSeat: r1(d.seat.y - P(i1.hip).y), feetVsFloor: r1(d.seat.floor - Math.max(P(i1.footF).y, P(i1.footB).y)) };
      // the whole class through classSitter, and the same in the bedroom (row 10)
      clear(); K.classroom(g, { x: 0, y: 0, scale: 1 }); const c0 = data(); clear(); K.classroom(g, { x: 0, y: 0, scale: 1, sitter: C.classSitter({ look: 1, each: (dk, id) => id === 'boy' ? { laugh: 1, t: 0.4 } : null }) }); out.classSitterDraws = !!diffBox(c0, data());
      clear(); K.bedroom(g, { x: 0, y: 0, scale: 1, desks: true }); const b0 = data(); clear(); const rb = K.bedroom(g, { x: 0, y: 0, scale: 1, desks: true, sitter: C.classSitter({ look: 1 }) }); out.bedroomSitter = { draws: diffBox(b0, data()), desks: rb.anchors.desks.length };
      clear(); const rr = K.bedroom(g, { x: 0, y: 0, scale: 1, desks: true, retract: 0.5 }); out.bedroomRetract = { desks: rr.anchors.desks.length, state: rd(rr.state) };
      // heights at .93 without the SCALE factors
      const hs = {};
      for (const id of ['nora28', 'nora12', 'nora10', 'ellie', 'ellie6', 'boy']) { clear(); const i = FIG(id, { x: 960, y: 950, scale: 0.93, drawing: 0 }), b = bbox(); hs[id] = { infoHead: r1(950 - P(i.head).y), pixelsTop: 950 - b.y, pixelsBottom: b.y1 - 950, pose: i.pose, baby: rd(i.baby), phone: rd(i.phone) }; }
      const cls = []; for (let k = 0; k < 16; k++) { clear(); const i = C.classKid(g, k, { x: 960, y: 950, scale: 0.93, stand: true }); cls.push(r1(950 - P(i.head).y)); }
      hs.classStanding = cls; hs.classMin = Math.min.apply(null, cls); hs.classMax = Math.max.apply(null, cls);
      clear(); const eb = FIG('ellie', { x: 960, y: 950, scale: 0.93, baby: false, phone: false, drawing: 0 }); hs.ellieAlone = r1(950 - P(eb.head).y);
      out.heights = hs;
      return out;
    });
    M('bunk', () => {
      const r = K.bunkRoom(g, { x: 0, y: 0, scale: 1 }); BUNK = r; const A = r.anchors, out = { resultKeys: keys(r), anchorKeys: keys(A), top: rd(A.top), bottom: rd(A.bottom), slatLine: rd(A.slatLine), heel: rd(A.heel), hand: rd(A.hand), slatsX: A.slats.map(s => s.x), slat0: rd(A.slats[0]), topPillow: rd(A.topPillow), bottomPillow: rd(A.bottomPillow), gap: rd(A.gap), marks: rd(A.marks), floorY: r.floorY, cams: rd(K.bunkRoom.cams) };
      clear(); const rb = K.bunkRoom(g, { x: 0, y: 0, scale: 1, view: 'below' }); out.below = { anchorKeys: keys(rb.anchors), heel: rd(rb.anchors.heel), hand: rd(rb.anchors.hand), slats: rd(rb.anchors.slats) };
      out.ellie = {};
      for (const [nm, o] of [['rest0', { pose: 'rest', drawing: 0 }], ['knock2', { pose: 'knock', drawing: 2 }], ['reach0', { pose: 'reach', drawing: 0 }], ['slip5', { pose: 'slip', drawing: 5 }], ['asleep0', { pose: 'asleep', drawing: 0 }]]) {
        clear(); const i = C.ellieBunk(g, Object.assign({ room: A }, o)), px = bbox();
        out.ellie[nm] = { heel: rd(i.heel), contact: i.contact, hit: i.hit, reach: i.reach, slatHand: rd(i.slatHand), slatY: rd(i.slatY), mattressY: rd(i.mattressY), head: rd(i.head), hip: rd(i.hip), pixels: px, keys: nm === 'rest0' ? keys(i) : undefined };
      }
      out.heelVsAnchor = dist(out.ellie.knock2.heel, A.heel); out.handVsAnchor = dist(out.ellie.reach0.slatHand, A.hand);
      out.slatSweep = [600, 640, 672, 712, 737, 784, 809, 827, 856, 881, 953].map(sx => { clear(); const i = C.ellieBunk(g, { room: A, pose: 'reach', drawing: 0, slatX: sx }); return { slatX: sx, hand: rd(i.slatHand), miss: i.slatHand ? dist(i.slatHand, { x: sx, y: A.slatLine.y }) : null }; });
      // the two taps: the thumb and the heel, frame by frame (24 fps)
      const tl = [];
      for (let f = 0; f <= 20; f++) { const t = f / 24; clear(); const b = C.ellieBunk(g, { room: A, knock: t }); const e = FIG('ellie', { x: 400, y: 950, scale: 0.93, tap: t }); const w = C.twoTaps(t); const b32 = C.ellieBunk(g, { room: A, knock: t, knockGap: 0.32 }); const w32 = C.twoTaps(t, 0.32);
        tl.push([f, w.drawing, w.contact ? 1 : 0, w.hit ? 1 : 0, b.contact ? 1 : 0, b.hit ? 1 : 0, e.tap && e.tap.contact ? 1 : 0, w32.contact ? 1 : 0, b32.contact ? 1 : 0]); }
      out.twoTapsCols = 'frame, twoTaps.drawing, twoTaps.contact, twoTaps.hit, ellieBunk.contact, ellieBunk.hit, ellie.tap.contact, twoTaps(t,.32).contact, ellieBunk{knockGap:.32}.contact'; out.twoTaps = tl.map(r => r.join(' '));
      clear(); const e32 = FIG('ellie', { x: 400, y: 950, scale: 0.93, tap: 0.58, tapGap: 0.32 }); out.ellieTapGapOption = rd(e32.tap);
      // Nora at ten above
      out.noraBunk = {};
      for (let d = 0; d < 4; d++) { clear(); const i = C.noraBunk(g, { x: A.top.head.x, y: A.top.head.y, scale: A.top.s, drawing: d }), px = bbox(); out.noraBunk['d' + d] = { pixels: px, long: px.x1 - A.top.head.x, high: A.top.y - px.y, head: rd(i.head), hand: rd(i.hand), feet: rd(i.feet), keys: d === 0 ? keys(i) : undefined, drawings: i.drawings }; }
      out.topS = A.top.s; out.guardRail = 'y 450-464 (header)';
      return out;
    });

    // ================================================================ 5. the family kitchen and the crowd (L10, L28, L33, D2)
    let KIT = null;
    M('family_crowd', () => {
      const r = K.familyKitchen(g, { x: 0, y: 0, scale: 1 }); KIT = r; const A = r.anchors, out = { resultKeys: keys(r), anchorKeys: keys(A), group: rd(A.group), table: rd(A.table), tableTop: rd(A.tableTop), cake: rd(A.cake), nora: rd(A.nora), steps: rd(A.steps), tickets: rd(A.tickets), handIn: rd(A.handIn), marks: rd(A.marks), floorY: r.floorY, cams: rd(K.familyKitchen.cams) };
      const sum = c => ({ adult: r1(c.adult), floor: r1(c.floor), table: rd(c.table), cakeAt: rd(c.cakeAt), cakeW: r1(c.cakeW), spot: rd(c.spot), people: c.people.map(p => [r1(p.x), r1(p.y), r1(p.h)].join('/')), tallest: r1(Math.max.apply(null, c.people.map(p => p.h))), keys: keys(c) });
      for (const v of [0, 1, 2]) { clear(); const c = C.crowd(g, Object.assign({ kind: 'family', variant: v }, A.group)), px = bbox(); out['before_v' + v] = Object.assign(sum(c), { pixelsTop: px.y, pixelsBottom: px.y1, tallestPixels: 917 - px.y }); }
      for (const v of [0, 1, 2]) { clear(); const c = C.crowd(g, Object.assign({ kind: 'family', variant: v }, A.group, { y: 350, h: 567, tableY: 716 })), px = bbox(); out['after_v' + v] = Object.assign(sum(c), { pixelsTop: px.y, pixelsBottom: px.y1 }); }
      clear(); const c2 = C.crowd(g, Object.assign({ kind: 'family', variant: 0 }, A.group, { y: 350, h: 567 })); out.after_withoutTableY = { table: rd(c2.table), cakeAt: rd(c2.cakeAt) };
      clear(); const c3 = C.crowd(g, Object.assign({ kind: 'family', variant: 0, cake: K.cake }, A.group)); out.cakeCallback = 'ok: ' + keys(c3).join(',');
      // the same through a camera: what the anchors carry at cams.table and cams.nora
      for (const cn of ['table', 'nora', 'row26']) { const f = frame(K.familyKitchen.cams[cn]); clear(); const rc = setAt('familyKitchen', f); const G = rc.anchors.group, c = C.crowd(g, Object.assign({ kind: 'family', variant: 0 }, G));
        out['cam_' + cn] = { frame: rd(f), group: rd(G), tableY_anchor: r1(rc.anchors.table.y), cake_anchor: rd(rc.anchors.cake), crowdTable: r1(c.table.y), crowdCake: rd(c.cakeAt), adult: r1(c.adult), aNumberNamedTableYWouldMapTo: 716 + ' (unscaled: mapA passes unknown keys through)', shouldBe: r1(f.y + 716 * f.scale), noraMark: rd(rc.anchors.nora), handIn: rd(rc.anchors.handIn) }; }
      // rig figures beside the crowd
      clear(); const n = FIG('nora28', { x: A.nora.x, y: A.nora.y, scale: A.nora.s, facing: -1, wear: 'day', drawing: 0 }); out.noraAtMark = { head: rd(n.head), height: r1(A.nora.y - P(n.head).y), s: A.nora.s };
      // choir, and the ticket's back
      clear(); const ch = C.crowd(g, { x: 200, y: 200, w: 900, h: 560 }); out.choir = { keys: keys(ch), gap: rd(ch.gap), spot: rd(ch.spot), people: ch.people.length };
      return out;
    });

    // ================================================================ 6. Nora (L11, L15, L34-L39, D6)
    M('nora', () => {
      const A = BED.anchors, out = {}, s = A.chair.s;
      const fig = (o) => { clear(); const i = FIG('nora28', Object.assign({ scale: s }, o)); return i; };
      // the seats
      let i = fig({ seat: A.chair, pose: 'e2_n28_chair', drawing: 0 }); let px = bbox();
      out.chair = { hip: rd(i.hip), footF: rd(i.footF), footB: rd(i.footB), head: rd(i.head), mouth: rd(i.mouth), eye: rd(i.eye), shoulderB: rd(i.shoulderB), pixels: px, seat: rd(A.chair), infoKeys: keys(i) };
      i = fig({ seat: A.bedSeat, pose: 'e2_n28_bed', drawing: 0 }); px = bbox(); out.bed = { hip: rd(i.hip), footF: rd(i.footF), footB: rd(i.footB), head: rd(i.head), pixels: px, seat: rd(A.bedSeat), facing: i.facing };
      i = fig({ x: 500, y: 930, pose: 'e2_n28_chair', drawing: 0 }); out.ownSeatHeight = { hipY: rd(P(i.hip).y), footFY: rd(P(i.footF).y), note: 'no seat given: y 930 = the floor' };
      // the shoulder drop (D6)
      const d0 = fig({ seat: A.chair, pose: 'e2_n28_chair_drop', drawing: 0 }), d3 = fig({ seat: A.chair, pose: 'e2_n28_chair_drop', drawing: 3 });
      out.shoulderDrop = { before: rd(d0.shoulderB), after: rd(d3.shoulderB), dropB: r1(P(d3.shoulderB).y - P(d0.shoulderB).y), dropF: r1(P(d3.shoulderF).y - P(d0.shoulderF).y), at480: r1((P(d3.shoulderB).y - P(d0.shoulderB).y) / 4), phoneBefore: rd(d0.phone), phoneAfter: rd(d3.phone) };
      // the phone in her hand, off the stand, back on it
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_phone', drawing: 0 }); out.chairPhone = { phone: rd(i.phone), thumb: rd(i.thumb) };
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_take', drawing: 0, aimF: A.standPhone }); out.take0 = { phone: rd(i.phone), standPhone: rd(A.standPhone), off: dist(i.phone, A.standPhone), handF: rd(i.handF) };
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_put', drawing: 1, aimF: A.standPhone }); out.put1 = { phone: rd(i.phone), off: dist(i.phone, A.standPhone) };
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_tap', drawing: 1 }); out.tap1 = { phone: rd(i.phone), thumb: rd(i.thumb) };
      // the ticket hand-over (D6): the machine aims above the phone
      for (const to of [{ x: 1205, y: 500 }, { x: 1214, y: 586 }]) {
        clear(); const m = K.machine(g, A.bedside.x, A.bedside.y, 1.15, { facing: -1, arm: 'offer', to });
        const o = { to, ticketFree: rd(m.ticketFree), machineTicket: rd(m.ticket), draw: [] };
        for (let d = 0; d < 4; d++) { const j = fig({ seat: A.chair, pose: 'e2_n28_chair_ticket', drawing: d, aimF: m.ticketFree, ticketRot: m.ticket.rot }); o.draw.push({ d, handF: rd(j.handF), handToFree: dist(j.handF, m.ticketFree), ticket: rd(j.ticket), thumb: rd(j.thumb), ticketVsMachine: j.ticket ? dist(j.ticket, m.ticket) : null, head: rd(j.head) }); }
        out['ticket_to_' + to.x + '_' + to.y] = o;
      }
      // her own ticket and phone sizes, drawn by the owners' pieces
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_ticket', drawing: 3, aimF: { x: 1164, y: 500 } }); out.ticketHeld = rd(i.ticket);
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_pocket', drawing: 0 }); out.pocket0 = { ticket: rd(i.ticket) };
      // the phone to the pillow
      i = fig({ seat: A.chair, pose: 'e2_n28_rise', drawing: 2 }); out.rise = { next: rd(i.next), marksUp: rd(A.marks.up), footF: rd(i.footF), footB: rd(i.footB) };
      i = fig({ x: A.marks.up.x, y: A.marks.up.y, pose: 'e2_n28_fetch', drawing: 0, aimF: A.standPhone }); out.fetch0 = { phone: rd(i.phone), off: dist(i.phone, A.standPhone) };
      i = fig({ x: A.marks.up.x, y: A.marks.up.y, pose: 'e2_n28_carry', drawing: 0 }); out.carry = { next: rd(i.next), step: i.next != null ? r1((typeof i.next === 'number' ? i.next : P(i.next).x) - A.marks.up.x) : null, drawingsToByBed: i.next != null ? r1((A.marks.byBed.x - A.marks.up.x) / ((typeof i.next === 'number' ? i.next : P(i.next).x) - A.marks.up.x)) : null, phone: rd(i.phone) };
      i = fig({ x: A.marks.byBed.x, y: A.marks.byBed.y, facing: -1, pose: 'e2_n28_bed_place', drawing: 0, aimF: A.pillowPhone }); out.bedPlace0 = { phone: rd(i.phone), pillowPhone: rd(A.pillowPhone), off: dist(i.phone, A.pillowPhone) };
      // one finger to the phone on the pillow
      clear(); const pp = K.phone(g, A.pillowPhone.x, A.pillowPhone.y, A.pillowPhone.s, { rot: A.pillowPhone.rot, screen: 'message', compose: 'recording' });
      const pr = K.phone(g, A.pillowPhone.x, A.pillowPhone.y, A.pillowPhone.s, { rot: A.pillowPhone.rot, screen: 'recorder' });
      out.bedTap = { messageAnchors: { del: rd(pp.del), send: rd(pp.send), recDot: rd(pp.recDot) }, recorderAnchors: { del: rd(pr.del), send: rd(pr.send) } };
      for (const [nm, aim] of [['send_message', pp.send], ['recDot_message', pp.recDot], ['del_recorder', pr.del], ['undefined_del_on_message', pp.del]]) { try { const j = fig({ seat: A.bedSeat, pose: 'e2_n28_bed_tap', drawing: 1, aimF: aim }); out.bedTap[nm] = { handF: rd(j.handF), off: aim ? dist(j.handF, aim) : '(no aim)' }; } catch (e) { out.bedTap[nm] = 'THROWS ' + e.message; } }
      // daytime: the camera, the steps aside
      const KA = KIT.anchors, ks = KA.nora.s;
      const day = (o) => { clear(); return FIG('nora28', Object.assign({ scale: ks, wear: 'day', facing: -1, x: KA.nora.x, y: KA.nora.y }, o)); };
      out.camera = [];
      for (const [pose, n] of [['e2_n28_camera_take', 3], ['e2_n28_camera_up', 2], ['e2_n28_camera_smile', 3]]) for (let d = 0; d < n; d++) { const j = day({ pose, drawing: d, aimF: { x: 1190, y: 620 } }); out.camera.push({ pose, d, camera: rd(j.camera), handF: rd(j.handF), handB: rd(j.handB), handFtoAim: dist(j.handF, { x: 1190, y: 620 }) }); }
      let x = KA.nora.x; out.aside = { steps: KA.steps.map(q => q.x), tickets: KA.tickets.map(q => q.x), plays: [] };
      for (let k = 0; k < 3; k++) { const j = day({ pose: 'e2_n28_aside', drawing: 3, x }); const nx = typeof j.next === 'number' ? j.next : (j.next ? P(j.next).x : null); out.aside.plays.push({ from: r1(x), next: r1(nx), moved: r1(nx - x) }); x = nx; }
      // heights and marks
      out.heightsAtMarks = {};
      clear(); const n12 = FIG('nora12', { x: CLS.anchors.front.x, y: CLS.anchors.front.y, scale: CLS.anchors.front.s, facing: -1, drawing: 0 }); out.heightsAtMarks.nora12 = { h: r1(CLS.anchors.front.y - P(n12.head).y), markH: CLS.anchors.front.h, button: rd(n12.button), s: CLS.anchors.front.s };
      // the close-ups
      clear(); const f12 = C.noraFace(g, { age: 12, x: 960, y: 620, scale: 1, sing: 5 }), f28 = C.noraFace(g, { age: 28, x: 960, y: 620, scale: 1, sing: 5 }); out.noraFace = { mouth12: rd(f12.mouth), mouth28: rd(f28.mouth), button12: rd(f12.button), keys: keys(f12), head12: rd(f12.head), head28: rd(f28.head) };
      clear(); const rl = K.recLight(g, 960, 540, P(f12.button).r || f12.button.r || 37, { on: true }); out.recLight = { keys: keys(rl), r: rd(rl.r), buttonR: rd(f12.button && f12.button.r) };
      clear(); const ph = K.phone(g, 960, 540, 6, { screen: 'recorder', state: 'stopped' });
      const hb = C.noraHand(g, { layer: 'back', x: 960, y: 540, scale: 6, thumb: ph.bin, press: 0 }), hf = C.noraHand(g, { layer: 'front', x: 960, y: 540, scale: 6, thumb: ph.bin, press: 1 });
      out.noraHand = { keys: keys(hf), thumb: rd(hf.thumb), bin: rd(ph.bin), off: dist(hf.thumb, ph.bin), phone: rd(hf.phone), backKeys: keys(hb) };
      const hd = C.noraHand(g, { layer: 'front', x: 960, y: 540, scale: 6, thumb: ph.del, press: 1 }); out.noraHand.delOff = dist(hd.thumb, ph.del);
      const hh = C.noraHand(g, { layer: 'front', x: 960, y: 540, scale: 6, rot: -0.3, hold: false, thumb: ph.send, press: 1 }); out.noraHand.holdFalse = { thumb: rd(hh.thumb), off: dist(hh.thumb, ph.send) };
      const hs = C.noraHand(g, { layer: 'front', x: 960, y: 540, scale: 6, shake: 8, drawing: 1 }); out.noraHand.shake = rd(hs.shake);
      out.noraSing = [-0.5, -0.2, 0, 0.3, 0.5, 0.9, 1.7, 2.1, 2.6, 3.4, 4.0, 6.5].map(t => { const q = C.noraSing(t); return t + ':' + q.sing + '/' + q.syllable; });
      return out;
    });

    // ================================================================ 7. tickets, bars, six notes, paper (L15, L16, L17, L19, L20, L31, D3, D9)
    M('ticket', () => {
      const out = {}; const calls = [];
      clear(); const a = K.ticket(g, 960, 540, 1, { flip: 1, photo: (g2, r) => { calls.push(rd(r)); } }); out.back = { photoRectGiven: calls, keys: keys(a), rect: rd(a.rect), back: a.back, photo: rd(a.photo), pixels: bbox() };
      clear(); let maskArgs = null; const b = K.ticket(g, 960, 540, 1, { mask: (g2, an) => { maskArgs = { keys: keys(an), print: rd(an.print) }; } }); out.front = { rect: rd(b.rect), print: rd(b.print), ends: rd(b.ends), maskCalledWith: maskArgs, pixels: bbox() };
      clear(); let pf = null, cr = null; K.ticket(g, 960, 540, 1.5, { flip: 1, photo: (g2, r) => { pf = K.photoFrame(g2, r, { photo: (g3, q) => (cr = C.crowd(g3, q)) }); return pf; } }); out.photoFrame = { keys: keys(pf), inner: rd(pf && pf.inner), gap: rd(pf && pf.gap), crowdGap: rd(cr && cr.gap) };
      clear(); const t1 = texts(() => K.ticket(g, 960, 540, 1, { edge: 'NEGATIVE REINFORCEMENT', edgeU: 1, seal: 1, price: 1 })); out.words_s1 = t1.texts.map(x => x.s + ' @' + x.px); out.wordAnchors = { edge: rd(t1.ret.edge), price: rd(t1.ret.price), seal: rd(t1.ret.seal) };
      clear(); const t2 = texts(() => K.ticket(g, 960, 540, 1, { edge: 'NEGATIVE REINFORCEMENT', edgeU: 0.5 })); out.edgeHalf = t2.texts.filter(x => /NEG|REIN|[A-Z]/.test(x.s)).map(x => x.s).slice(0, 30);
      clear(); const t3 = texts(() => K.ticket(g, 960, 540, 0.109 * 1.7, {})); out.words_at_nora_medium = t3.texts.map(x => x.s + ' @' + x.px);
      // the held ticket, redrawn large on machine().ticket (L19)
      clear(); const m = K.machine(g, 960, 770, 5, { arm: 'offerUs', turn: 1 }); out.heldTicket = { ticket: rd(m.ticket), scaleFor400: m.ticket ? r1(m.ticket.w / 400 * 100) / 100 : null };
      clear(); const tm = texts(() => K.machine(g, 1271, 646, 1.15 * 1.7, { facing: -1, arm: 'offer', to: { x: 1205, y: 500 } })); out.machineWordsAtMedium = tm.texts.map(x => x.s + ' @' + x.px);
      return out;
    });
    M('row26', () => {
      const out = {};
      for (const set of ['classroom', 'familyKitchen', 'bedroom']) {
        const cam = K[set].cams.row26, f = frame(cam); clear(); const r = setAt(set, f); const mk = r.anchors.marks.row26;
        const tb = K.ticketBars(g, { xs: [520, 700, 880, 1060], top: 250, floorY: r.floorY, u: 1 });
        clear(); const n = FIG('nora28', { x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing, wear: 'day', drawing: 0 });
        out[set] = { cam: rd(cam), frame: rd(f), staticFloorY: K[set].floorY, pageFloorY: r1(r.floorY), mark: rd(mk), bars: tb.bars.map(b => [r1(b.x), r1(b.top), r1(b.floor), rd(b.foot)]), barKeys: keys(tb.bars[0]), retKeys: keys(tb), noraFeet: [rd(n.footF), rd(n.footB)], noraHead: rd(n.head) };
      }
      clear(); const g2 = K.ticketBars(g, { xs: [520, 700], top: 250, floorAt: (x, i) => 900 + i * 30, us: [0.5, 1] }); out.floorAt = g2.bars.map(b => b ? [r1(b.top), r1(b.floor)] : null);
      return out;
    });
    M('sixNotes_paper_tape', () => {
      const out = {};
      clear(); const a = K.sixNotes(g, 600, 540, 1, { u: 2 }); out.default = { recPixels: (bbox(isCol(TOK.rec)) || { n: 0 }).n, dot: rd(a.dot), keys: keys(a), slot: rd(a.slot), me: rd(a.me) };
      clear(); K.sixNotes(g, 600, 540, 1, { u: 2, dotColour: 'line' }); out.line = { recPixels: (bbox(isCol(TOK.rec)) || { n: 0 }).n };
      clear(); K.sixNotes(g, 600, 540, 1, { u: 2, dotColour: 'rec' }); out.recByName = { recPixels: (bbox(isCol(TOK.rec)) || { n: 0 }).n };
      clear(); const s6 = K.sixNotes(g, 600, 540, 1, { u: 6 }); out.seventh = { dot: rd(s6.dot), slot: rd(s6.slot) };
      clear(); const st = K.sixNotes(g, 600, 540, 1, { u: 5, stamp: 1, seal: 1 }); out.stamp = { die: rd(st.die), ochrePixels: (bbox(isCol(TOK.ochre)) || { n: 0 }).n };
      out.uAt = [0, 0.4167, 0.8333, 1.6667, 2.0833, 2.5, 3.3333, 4.4].map(t => t + ':' + r1(K.sixNotes.uAt(t)));
      clear(); const wp = K.wavePaper(g, 100, 540, 0.9, { bus: 1, fan: 1, t: 0.5 }); out.wavePaper = { keys: keys(wp), flat: rd(wp.flat), bus: rd(wp.bus), fan: rd(wp.fan), AT: rd(K.wavePaper.AT) };
      clear(); const tp = K.tape(g, { path: [{ x: 200, y: 900 }, { x: 900, y: 880 }, { x: 1500, y: 930 }], u: 0.6 }); out.tape = { keys: keys(tp), head: rd(tp.head) };
      clear(); const ge = K.gear(g, 960, 540, 300, {}); out.gear = keys(ge);
      clear(); const rl = K.recLight(g, 960, 540, 200, { on: true, ring: 0.5 }); out.recLight = rd(rl);
      return out;
    });

    // ================================================================ 8. research and props (L21-L24, L26, L36, D1, D4, D5)
    M('research', () => {
      const out = {}; const ret = (nm, fn) => { try { clear(); const v = fn(); out.returns[nm] = v && typeof v === 'object' ? Object.keys(v).join(', ') : String(v); return v; } catch (e) { out.returns[nm] = 'THROWS ' + e.message; return null; } };
      out.returns = {}; out.text = rd(K.researchText());
      // the envelope's figure (D4)
      const fam = t => t.texts.map(x => x.s + ' [' + (/Marcellus/i.test(x.font) ? 'Marcellus' : /Lato/i.test(x.font) ? 'Lato' : x.font) + ' ' + x.px + ']');
      clear(); out.envelopeDefault = fam(texts(() => K.envelope(g, 960, 540, 1, {})));
      clear(); out.envelopeLato = fam(texts(() => K.envelope(g, 960, 540, 1, { figure: 'lato' })));
      clear(); out.takeDropDefault = fam(texts(() => K.takeDrop(g, 1180, 900, 1.3, { t: -0.1, from: { x: 820, y: 250 } })));
      clear(); out.takeDropLato = fam(texts(() => K.takeDrop(g, 1180, 900, 1.3, { t: -0.1, from: { x: 820, y: 250 }, figure: 'lato' })));
      // Study D (D5): the tag, the labels, from the console's screen
      clear(); const kk = K.karaoke(g, 960, 770, 1, { screen: 'idle' }); out.karaoke = { keys: keys(kk), screen: rd(kk.screen), base: rd(kk.base), top: rd(kk.top), pixels: bbox() };
      clear(); const dT = texts(() => K.studyD(g, null, { t: 20, from: kk.screen })); out.studyD_t20 = { words: dT.texts.map(x => x.s + ' @' + x.px), keys: keys(dT.ret) };
      clear(); const dN = texts(() => K.studyD(g, null, { t: 20, from: kk.screen, title: false })); out.studyD_titleFalse = dN.texts.map(x => x.s);
      clear(); const dO = K.studyD(g, null, { t: 0.1, from: kk.screen }); out.studyD_opening = rd(dO, 2);
      clear(); const dL = texts(() => K.studyD(g, null, { t: 9, from: kk.screen })); out.studyD_t9 = dL.texts.map(x => x.s);
      clear(); const dL2 = texts(() => K.studyD(g, null, { t: 5, cues: { labels: 2 } })); out.studyD_t5_labels2 = dL2.texts.map(x => x.s);
      out.studyD_CUES = rd(K.studyD.CUES); out.statics = { studyD: Object.keys(K.studyD), studyB: Object.keys(K.studyB), studyA: Object.keys(K.studyA), sourceCard: Object.keys(K.sourceCard), takeDrop: Object.keys(K.takeDrop) };
      clear(); const dQ = texts(() => K.studyD(g, null, {})); out.studyD_final = dQ.texts.map(x => x.s + ' @' + x.px);
      // Study B's fold onto the phone's delete button (L24)
      clear(); const ph = K.phone(g, 1400, 560, 6, { screen: 'recorder', state: 'stopped' }); const del = ph.del;
      clear(); const sb = K.studyB(g, null, { fold: 1, target: del, clear: 1 }); const burnt = bbox(isCol(TOK.burnt));
      out.studyB_fold = { del_centreRect: rd(del), buttonTrueTopLeft: rd({ x: del.x - del.w / 2, y: del.y - del.h / 2, w: del.w, h: del.h }), foldRect: rd(sb.foldRect), burntPixels: burnt, keys: keys(sb), fold: sb.fold };
      clear(); const sb2 = K.studyB(g, null, { fold: 1, target: { x: del.x - del.w / 2, y: del.y - del.h / 2, w: del.w, h: del.h }, clear: 1 }); out.studyB_fold_topLeftGiven = { foldRect: rd(sb2.foldRect), burntPixels: bbox(isCol(TOK.burnt)) };
      out.studyB_CUES = rd(K.studyB.CUES);
      clear(); const sbl = K.studyB(g, null, { t: 12 }); out.studyB_learn = rd(sbl.learn, 2);
      // the camera (D1): the two call forms, and what the hand gives it
      clear(); const c1 = K.camera(g, 960, 540, 0.41, { dir: -1 }); const cpx = bbox(); out.camera_scalar = { rect: rd(c1.rect), lens: rd(c1.lens), pixels: cpx, slatePixels: (bbox(isCol(TOK.slate)) || { n: 0 }).n };
      clear(); const c2 = K.camera(g, { x: 960, y: 540, w: 98.4, h: 62.3, dir: -1 }); out.camera_object = { rect: rd(c2.rect), lens: rd(c2.lens), button: rd(c2.button), grip: rd(c2.grip), keys: keys(c2) };
      clear(); const c3 = K.camera(g, { x: 960, y: 540, w: 98.4, h: 62.3, dir: -1 }, { colour: TOK.paper }); out.camera_object_colourOpt = { slatePixels: (bbox(isCol(TOK.slate)) || { n: 0 }).n, paperPixels: (bbox(isCol(TOK.paper)) || { n: 0 }).n };
      clear(); const hi = KIT.anchors.handIn, hx = hi.x + 0.7 * (hi.to.x - hi.x), hy = hi.y + 0.7 * (hi.to.y - hi.y);
      const chd = C.cameraHand(g, { x: hx, y: hy, s: 65, from: 'left', camera: K.camera }), chp = bbox(), kc = K.camera(g, { x: hx, y: hy, w: 97.5, h: 61.75, dir: 1 });
      out.cameraHand = { at: [r1(hx), r1(hy)], ret: rd(chd), keys: keys(chd), researchLensForThatRect: rd(kc.lens), lensOff: dist(chd.lens, kc.lens), pixels: chp, nightDeepPixels: (bbox(isCol(TOK.nightDeep)) || { n: 0 }).n };
      clear(); const chd2 = C.cameraHand(g, { x: 960, y: 540, s: 65, camera: K.camera }), kc2 = K.camera(g, { x: 960, y: 540, w: 97.5, h: 61.75, dir: -1 }); out.cameraHand_fromRight = { lens: rd(chd2.lens), researchLens: rd(kc2.lens), dir: chd2.dir, button: rd(chd2.button), researchButton: rd(kc2.button) };
      // cake and photo callbacks
      clear(); const ck = K.cake(g, { x: 800, y: 716, w: 156.6, candles: 4 }); out.cake_object = { keys: keys(ck), rect: rd(ck.rect), pixels: bbox() };
      // the books on the desk (rows 8, 12)
      clear(); const b1 = K.books(g, 200, 700, 1, { n: 1 }); out.books_s1 = { first: rd(b1.first), keys: keys(b1) };
      clear(); const b2 = K.books(g, 200, 700, 1, {}); out.books_two_beside = { first: rd(b2.first), second: rd(b2.second), right: rd(b2.right) };
      clear(); const b3 = K.books(g, 200, 700, 1, { place: 'on' }); out.books_two_on = { first: rd(b3.first), second: rd(b3.second), top: rd(b3.top) };
      clear(); const b4 = K.books(g, 200, 900, 1, { lay: 'stand' }); out.books_stand = { first: rd(b4.first), second: rd(b4.second) };
      const dk = K.bedroom.cams.desk, f = frame(dk); clear(); const rb = setAt('bedroom', f, { desks: 1 }); const d0 = rb.anchors.desks[0]; out.deskAtCamDesk = { cam: rd(dk), frame: rd(f), top: rd(d0.top), topNear: rd(d0.topNear), topFront: rd(d0.topFront), s: d0.s };
      const bk = K.classroom.cams.boy, f2 = frame(bk); clear(); const rc = setAt('classroom', f2); out.boyDeskAtCamBoy = { cam: rd(bk), top: rd(rc.anchors.boy.top), topFront: rd(rc.anchors.boy.topFront) };
      // every other builder: does it run, what does it return
      ret('sourceCard A', () => K.sourceCard(g, 'A', 96, 54, {})); ret('anxietyCard', () => K.anxietyCard(g, 960, 540, 1, {})); ret('studyBSquare', () => K.studyBSquare(g, null, {})); ret('studyBSquare dark', () => K.studyBSquare(g, null, { dark: true }));
      ret('studyBScreens', () => K.studyBScreens(g, null, {})); ret('studyB', () => K.studyB(g, null, {})); ret('studyA', () => K.studyA(g, null, {})); ret('studyD finished chart', () => K.studyD(g, null, { cues: { close: null } }));
      ret('labSquare', () => K.labSquare(g, 500, 500, 200, {})); ret('shockMark', () => K.shockMark(g, 500, 500, 1, {})); ret('labButton', () => K.labButton(g, 500, 500, 1, {})); ret('labFinger', () => K.labFinger(g, 500, 500, 1, {}));
      ret('labScreen', () => K.labScreen(g, 500, 500, 400, 300, {})); ret('thoughtBubble', () => K.thoughtBubble(g, 500, 400, 300, 200, { to: { x: 400, y: 700 } })); ret('foldSquare', () => K.foldSquare(g, { x: 100, y: 100, w: 200, h: 200 }, { x: 900, y: 500, w: 100, h: 120 }, 1, {}));
      ret('outline', () => K.outline(g, 500, 800, 300, 3, {})); ret('selfPortrait', () => K.selfPortrait(g, 960, 540, 1, {})); ret('imageCard', () => K.imageCard(g, 500, 500, 80, 2, {})); ret('plainRoom', () => K.plainRoom(g, { x: 0, y: 0, w: 1920, h: 1080 }, 1));
      ret('tie', () => K.tie(g, { x: 100, y: 100 }, { x: 500, y: 300 }, 1)); ret('memoryFrame', () => K.memoryFrame(g, { x: 900, y: 300, w: 400, h: 300 }, {})); ret('books', () => K.books(g, 200, 700, 1, {})); ret('envelope', () => K.envelope(g, 960, 540, 1, {}));
      ret('latchBox', () => K.latchBox(g, 960, 800, 1, {})); ret('takeDrop', () => K.takeDrop(g, 960, 900, 1, { t: 3 })); ret('camera', () => K.camera(g, 960, 540, 1, {})); ret('invitation', () => K.invitation(g, 960, 540, 1, {})); ret('choirPoster', () => K.choirPoster(g, 960, 540, 1, {}));
      ret('noteMark', () => K.noteMark(g, 960, 540, 80, {})); ret('cake', () => K.cake(g, 960, 800, 1, {})); ret('photoFrame', () => K.photoFrame(g, { x: 200, y: 200, w: 800, h: 500 }, {})); ret('karaoke score', () => K.karaoke(g, 960, 770, 1, { screen: 'score' }));
      return out;
    });

    // ================================================================ 9. Family's hooks and the other returns (headers)
    M('family_hooks', () => {
      const out = {};
      clear(); const b = C.babyHand(g, { x: 960, y: 540, s: 300, curl: 1 }), s = C.slatHand(g, { x: 960, y: 540, s: 300, slip: 0 }); out.matchCut = { babyKnuckles: rd(b.knuckles), slatKnuckles: rd(s.knuckles), off: dist(b.knuckles, s.knuckles), babyKeys: keys(b), slatKeys: keys(s) };
      clear(); C.babyHand(g, { x: 960, y: 540, s: 300, curl: 1 }); const bp = bbox(); clear(); C.slatHand(g, { x: 960, y: 540, s: 300, slip: 0 }); const sp = bbox(); out.matchCut.babyPixels = bp; out.matchCut.slatPixels = sp;
      clear(); const hh = C.headHand(g, { x: 960, y: 540, s: 300, p: 1 }); out.headHand = keys(hh);
      clear(); const gs = C.gapSmile(g, { x: 960, y: 540, w: 600, open: 1 }); out.gapSmile = { keys: keys(gs), gap: rd(gs.gap), mouth: rd(gs.mouth) };
      const sg = BED.anchors.slatGap, sp2 = BED.anchors.slatPair; out.slatGap = { slatGap: rd(sg), slatPair: rd(sp2), gapCam: rd(K.bedroom.cams.gap), gapAtCam: rd(frame(K.bedroom.cams.gap)), gapWidthOnPage: sg.w * K.bedroom.cams.gap.z, smileGapWtoH: gs.gap ? r1(gs.gap.w / gs.gap.h * 100) / 100 : null };
      out.twoTaps = keys(C.twoTaps(0.3)); out.familyLook = keys(C.familyLook());
      // Ellie in her kitchen
      clear(); const ek = K.ellieKitchen(g, { x: 0, y: 0, scale: 1 }); const E = ek.anchors.ellie;
      const e = FIG('ellie', { x: E.x, y: E.y, scale: E.s, facing: E.facing, baby: 'cry', t: 0.5, tap: 0.26 }); out.ellieKitchen = { anchorKeys: keys(ek.anchors), ellie: rd(E), infoKeys: keys(e), baby: rd(e.baby), phone: rd(e.phone), tap: rd(e.tap), cams: rd(K.ellieKitchen.cams), hasFront: ek.hasFront };
      const poses = {}; for (const p of ['e2_ellie_sway', 'e2_ellie_steady', 'e2_ellie_hold']) { clear(); const q = FIG('ellie', { x: E.x, y: E.y, scale: E.s, facing: E.facing, pose: p, t: 5 }); poses[p] = { drawing: q.drawing, drawings: q.drawings }; }
      out.elliePoses = poses;
      clear(); const bl = C.classKid(g, 'boy', { x: 600, y: 900, scale: 0.93, desk: true, laugh: 1, t: 5 }); out.boyLaughAt5s = { drawing: bl.drawing, drawings: bl.drawings };
      clear(); const kid = FIG('baby', { x: 500, y: 500, scale: 0.93, state: 'cry', drawing: 1 }); out.baby = keys(kid);
      clear(); const sgd = K.setGuides ? (K.setGuides(g, BED, {}), 'ok') : 'missing'; out.setGuides = sgd; out.fanTick = rd(K.fanTick(0.75, true));
      return out;
    });

    // ================================================================ 10. second pass: what the first pass left open
    M('more', () => {
      const A = BED.anchors, out = {}, s = A.chair.s;
      const fig = (o) => { clear(); return FIG('nora28', Object.assign({ scale: s }, o)); };
      // the held things, with every field
      let i = fig({ seat: A.chair, pose: 'e2_n28_chair_phone', drawing: 0 }); out.heldPhone = full(i.phone);
      i = fig({ seat: A.chair, pose: 'e2_n28_chair_ticket', drawing: 3 }); out.heldTicket = full(i.ticket);
      const KA = KIT.anchors; out.heldCamera = [];
      for (const [pose, n] of [['e2_n28_camera_take', 3], ['e2_n28_camera_up', 2], ['e2_n28_camera_smile', 3]]) for (let d = 0; d < n; d++) { clear(); const j = FIG('nora28', { scale: KA.nora.s, wear: 'day', facing: -1, x: KA.nora.x, y: KA.nora.y, pose, drawing: d }); if (j.camera) out.heldCamera.push(pose + ' ' + d + ': ' + JSON.stringify(full(j.camera))); }
      // the ticket against the phone on its stand (D6): corners of the held ticket for a few aims
      const phoneBox = { x0: A.standPhone.x - 22.5, x1: A.standPhone.x + 22.5, y0: A.standPhone.y - 45, y1: A.standPhone.y + 45 };
      out.phoneBox = phoneBox; out.aims = [];
      for (const to of [{ x: 1205, y: 500 }, { x: 1205, y: 492 }, { x: 1210, y: 500 }, { x: 1214, y: 500 }, { x: 1216, y: 500 }, { x: 1218, y: 498 }, { x: 1222, y: 500 }, { x: 1214, y: 586 }]) {
        clear(); const m = K.machine(g, A.bedside.x, A.bedside.y, 1.15, { facing: -1, arm: 'offer', to }), t = m.ticket, c = Math.cos(t.rot), sn = Math.sin(t.rot);
        const cs = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => ({ x: t.x + a * t.w / 2 * c - b * t.h / 2 * sn, y: t.y + a * t.w / 2 * sn + b * t.h / 2 * c }));
        const inside = cs.filter(p => p.x > phoneBox.x0 && p.x < phoneBox.x1 && p.y > phoneBox.y0 && p.y < phoneBox.y1);
        clear(); K.phone(g, A.standPhone.x, A.standPhone.y, 0.9, {}); const ph = data(); K.machine(g, A.bedside.x, A.bedside.y, 1.15, { facing: -1, arm: 'offer', to }); const both = data();
        clear(); K.machine(g, A.bedside.x, A.bedside.y, 1.15, { facing: -1, arm: 'offer', to }); const mo = data(); let ov = 0, ox0 = 1e9, ox1 = -1, oy0 = 1e9, oy1 = -1;
        for (let y = 480; y < 620; y++) for (let x = 1100; x < 1200; x++) { const k = (y * W + x) * 4; if (ph[k + 3] > 128 && mo[k + 3] > 128) { ov++; ox0 = Math.min(ox0, x); ox1 = Math.max(ox1, x); oy0 = Math.min(oy0, y); oy1 = Math.max(oy1, y); } }
        const j = fig({ seat: A.chair, pose: 'e2_n28_chair_ticket', drawing: 2, aimF: m.ticketFree, ticketRot: m.ticket.rot });
        out.aims.push({ to, ticketFree: rd(m.ticketFree), corners: cs.map(p => [r1(p.x), r1(p.y)]), cornersInsidePhone: inside.length, overlapPixels: ov, overlapBox: ov ? [ox0, oy0, ox1, oy1] : null, noraTicketVsMachine: dist(j.ticket, m.ticket), noraHandToFree: dist(j.handF, m.ticketFree) });
      }
      // what the machine draws below its base, and anchors without drawing
      clear(); K.machine(g, 1271, 646, 1.15, { facing: -1 }); out.belowBase_s115 = bbox(null, 647, 760);
      clear(); K.machine(g, 960, 770, 5, {}); out.belowBase_s5 = bbox(null, 771, 1000); clear(); K.machine(g, 960, 770, 5, { turn: 1 }); out.belowBase_s5_turn1 = bbox(null, 771, 1000);
      try { const z = K.machine(null, 1271, 646, 1.15, { facing: -1, arm: 'offer', to: { x: 1205, y: 500 } }); out.machineWithNullG = 'returns ' + keys(z).length + ' anchors'; } catch (e) { out.machineWithNullG = 'THROWS: ' + e.message; }
      clear(); const hf = K.machine(g, 1271, 646, 1.15, { facing: -1, arm: 'offer', to: { x: 1205, y: 500 }, hold: false }); out.holdFalse = { ticketFree: rd(hf.ticketFree), ticket: rd(hf.ticket), tip: rd(hf.tip) };
      // the final take: the machine turned to the bed
      out.take = {}; const pb = { x0: 1408, x1: 1476, y0: 534, y1: 631 };
      for (const [nm, o] of [['offer default', { facing: 1, arm: 'offer' }], ['wait default', { facing: 1, arm: 'wait', t: 0 }], ['rise', { facing: 1, arm: 'rise' }], ['offer to 1390,520', { facing: 1, arm: 'offer', to: { x: 1390, y: 520 } }]]) {
        clear(); const m = K.machine(g, A.bedside.x, A.bedside.y, 1.15, o), px = bbox(); out.take[nm] = { ticketFree: rd(m.ticketFree), ticket: rd(m.ticket), tip: rd(m.tip), pixels: [px.x, px.y, px.x1, px.y1], reachesIntoPillowPhoneBox: px.x1 > pb.x0 && px.y1 > pb.y0 }; }
      i = fig({ seat: A.bedSeat, pose: 'e2_n28_bed_sing', drawing: 0, sing: 5 }); out.bedSing = { head: rd(i.head), handF: rd(i.handF), mouth: rd(i.mouth) };
      out.shelf = rd(A.shelf); out.fan = rd(A.fan); out.headOnBed = [];
      for (const [pose, n] of [['e2_n28_bed_sit', 2], ['e2_n28_bed', 2], ['e2_n28_bed_sing', 2], ['e2_n28_bed_flinch', 3], ['e2_n28_bed_tap', 3], ['e2_n28_bed_stay', 3]]) for (let d = 0; d < n; d++) { const j = fig({ seat: A.bedSeat, pose, drawing: d, sing: pose === 'e2_n28_bed_sing' ? 2 : undefined }), px = bbox(); out.headOnBed.push(pose.replace('e2_n28_', '') + ' ' + d + ': skull top ' + r1(P(j.head).x) + ',' + r1(P(j.head).y) + '  hair top (pixels) y ' + px.y + '  headH ' + r1(j.headH || 0)); }
      const sp = fig({ x: A.marks.byBed.x, y: A.marks.byBed.y, facing: -1, pose: 'e2_n28_bed_place', drawing: 0, aimF: A.pillowPhone }); out.headPlacing = rd(sp.head);
      // Study D's last state, the desk's anchors, the board's keys
      clear(); const dq = K.studyD(g, null, {}); out.studyD_finalKeys = keys(dq); out.studyD_final = rd(dq, 2);
      clear(); const ax = K.anxietyCard(g, 960, 540, 1, {}); out.anxietyCard = rd(ax, 2);
      // the rig's line beside the props' (cams.nora, z 2.2)
      out.lineWeights = { noraFigureAt205: r1(2.6 * Math.pow(0.93 * 2.2, 0.6)), noraFigureAt093: r1(2.6 * Math.pow(0.93, 0.6)), researchPropDefault: K.LW, setLwAtZ22: r1(K.LW * 2.2) };
      return out;
    });
  }

  // ------------------------------------------------------------------ the evidence frames (D1, D2), on the visible canvas
  function camMock(c, a, Pal) {   // Research's camera, drawn here with another palette: a trial, not kit code
    const s = (a.w || 240) / 240, d = a.dir === -1 ? -1 : 1, lw = 2.75 / s;
    const rr = (x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
    const paint = (col, stroke) => { c.fillStyle = col; c.fill(); if (stroke !== false) c.stroke(); };
    c.save(); c.translate(a.x, a.y); c.scale(s, s); c.lineCap = c.lineJoin = 'round'; c.lineWidth = lw; c.strokeStyle = TOK.ink; c.scale(d, 1);
    rr(-87, -89, 30, 16, 5); paint(Pal.btn); rr(40, -85, 46, 12, 4); paint(Pal.dial);
    rr(-120, -76, 240, 152, 16); paint(Pal.body);
    c.save(); rr(-120, -76, 240, 152, 16); c.clip(); c.fillStyle = Pal.top; c.fillRect(-120, -76, 240, 34); c.restore();
    c.save(); c.lineWidth = lw * 0.8; c.beginPath(); c.moveTo(-120, -42); c.lineTo(120, -42); c.stroke(); c.restore(); rr(-120, -76, 240, 152, 16); c.stroke();
    rr(-112, -30, 44, 98, 10); paint(Pal.grip); rr(58, -68, 44, 20, 4); paint(Pal.flash); rr(-8, -68, 26, 20, 4); paint(Pal.finder);
    c.beginPath(); c.arc(30, 18, 52, 0, TAU); paint(Pal.ring); c.beginPath(); c.arc(30, 18, 40, 0, TAU); paint(Pal.glass);
    c.beginPath(); c.arc(30, 18, 26, 0, TAU); paint(Pal.eye, false); c.save(); c.strokeStyle = Pal.glint; c.lineWidth = 4; c.beginPath(); c.arc(30, 18, 17, Math.PI * 1.08, Math.PI * 1.5); c.stroke(); c.restore();
    c.restore();
  }
  const PAL = {
    paper: { body: TOK.paper, top: TOK.slatePale, btn: TOK.slatePale, dial: TOK.soft, grip: TOK.slatePale, flash: TOK.rule, finder: TOK.nightDeep, ring: TOK.nightDeep, glass: TOK.ink, eye: TOK.nightDeep, glint: TOK.slatePale },
    night: { body: TOK.nightDeep, top: TOK.slatePale, btn: TOK.rule, dial: TOK.soft, grip: TOK.soft, flash: TOK.line, finder: TOK.ink, ring: TOK.rule, glass: TOK.ink, eye: TOK.nightDeep, glint: TOK.slatePale },
  };
  const camOf = v => v === 'slate' ? ((c, a) => K.camera(c, { x: a.x, y: a.y, w: a.w, h: a.h, dir: a.dir })) : ((c, a) => camMock(c, a, PAL[v]));

  function evidence() {
    const view = document.getElementById('c'), V = view.getContext('2d');
    V.fillStyle = TOK.ink; V.fillRect(0, 0, W, H);
    const fr = document.createElement('canvas'); fr.width = W; fr.height = H; const c = fr.getContext('2d');
    const info = {};
    const kitchen = (cam, variant, crowdOver, noraFn, extra) => {
      const f = frame(cam); if (c.reset) c.reset(); c.clearRect(0, 0, W, H);
      const r = K.familyKitchen(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale, variant: 0 }), A = r.anchors;
      C.crowd(c, Object.assign({ kind: 'family', variant: 0, cake: K.cake, lw: K.LW * f.scale }, A.group, crowdOver ? crowdOver(f) : null));
      r.front();
      const out = noraFn ? noraFn(A, f) : null; if (extra) extra(A, f);
      return { A, f, out };
    };
    const label = (x, y, s) => { V.save(); V.font = '600 17px sans-serif'; V.fillStyle = TOK.ink; V.fillRect(x, y, V.measureText(s).width + 14, 24); V.fillStyle = TOK.line; V.fillText(s, x + 7, y + 17); V.restore(); };
    const cells = ['slate', 'paper', 'night'], names = { slate: 'A  today: slate body', paper: 'B  paper body, nightDeep barrel, slatePale details', night: 'C  nightDeep body' };
    const cam = K.familyKitchen.cams.nora;
    cells.forEach((v, i) => {
      // she has it, in both hands at her chest (camera_take, drawing 2)
      const k = kitchen(cam, 0, null, (A) => C.figure(c, 'nora28', { x: A.nora.x, y: A.nora.y, scale: A.nora.s, facing: -1, wear: 'day', pose: 'e2_n28_camera_take', drawing: 2, camera: camOf(v) }));
      V.drawImage(fr, 0, 0, W, H, i * 480, 0, 480, 270); label(i * 480 + 4, 4, names[v] + '  (480 wide)');
      const cc = k.out.camera; info[v] = { camera: rd(cc) };
      const sx = Math.max(0, Math.min(W - 640, Math.round(cc.x - 320))), sy = Math.max(0, Math.min(H - 540, Math.round(cc.y - 270)));
      V.drawImage(fr, sx, sy, 640, 540, i * 640, 540, 640, 540); label(i * 640 + 4, 544, names[v] + '  (film size, 1:1)');
      // the hand reaches in with it (row 25), she has not moved
      kitchen(cam, 0, null, (A, f) => { const hi = A.handIn, hx = hi.x + 0.7 * (hi.to.x - hi.x), hy = hi.y + 0.7 * (hi.to.y - hi.y);
        C.figure(c, 'nora28', { x: A.nora.x, y: A.nora.y, scale: A.nora.s, facing: -1, wear: 'day', pose: 'e2_n28_camera_take', drawing: 0, aimF: { x: hx, y: hy }, camera: false });
        C.cameraHand(c, { x: hx, y: hy, s: 65 * f.scale, from: 'left', lw: K.LW * f.scale, camera: camOf(v) }); });
      V.drawImage(fr, 0, 0, W, H, i * 480, 270, 480, 270); label(i * 480 + 4, 274, names[v] + ': cameraHand, sleeve nightDeep');
    });
    // D2: the crowd before and after, the wide, with Nora at her mark
    const wide = K.familyKitchen.cams.wide;
    const nora = (A) => C.figure(c, 'nora28', { x: A.nora.x, y: A.nora.y, scale: A.nora.s, facing: -1, wear: 'day', drawing: 0, camera: false });
    kitchen(wide, 0, null, nora); V.drawImage(fr, 0, 0, W, H, 1440, 0, 480, 270); label(1444, 4, 'D2 before: group rect as it is (adults 572)');
    kitchen(wide, 0, f => ({ y: f.y + 350 * f.scale, h: 567 * f.scale, tableY: f.y + 716 * f.scale }), nora); V.drawImage(fr, 0, 0, W, H, 1440, 270, 480, 270); label(1444, 274, 'D2 after: y 350, h 567, tableY 716 (adults 550)');
    window.EVIDENCE = info;
  }


  // ------------------------------------------------------------------ the second sheet (?view=2): D6, D9, D11 and two rooms, as frames
  function evidence2() {
    const view = document.getElementById('c'), V = view.getContext('2d');
    V.fillStyle = TOK.ink; V.fillRect(0, 0, W, H);
    const fr = document.createElement('canvas'); fr.width = W; fr.height = H; const c = fr.getContext('2d');
    const label = (x, y, s) => { V.save(); V.font = '600 16px sans-serif'; V.fillStyle = TOK.ink; V.fillRect(x, y, V.measureText(s).width + 14, 23); V.fillStyle = TOK.line; V.fillText(s, x + 7, y + 16); V.restore(); };
    const begin = () => { if (c.reset) c.reset(); c.clearRect(0, 0, W, H); };
    const put = (i, j, s) => { V.drawImage(fr, 0, 0, W, H, i * 640, j * 360, 640, 360); label(i * 640 + 4, j * 360 + 4, s); };
    const crop = (i, cx, cy, s) => { const sx = Math.max(0, Math.min(W - 640, Math.round(cx - 320))), sy = Math.max(0, Math.min(H - 360, Math.round(cy - 180))); V.drawImage(fr, sx, sy, 640, 360, i * 640, 720, 640, 360); label(i * 640 + 4, 724, s); };
    const pg = (f, p) => ({ x: f.x + p.x * f.scale, y: f.y + p.y * f.scale });
    // 1, 2: the hand-over, cams.nora, the arm aimed above the phone (D6)
    const handOver = (d, to0) => {
      const f = frame(K.bedroom.cams.nora); begin();
      const r = K.bedroom(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale, t: 0, phoneOpts: { state: 'stopped' } }), A = r.anchors, to = pg(f, to0);
      clear(); const m0 = K.machine(g, A.bedside.x, A.bedside.y, 1.15 * f.scale, { facing: -1, arm: 'offer', to });   // the anchors, from the scratch canvas
      K.machine(c, A.bedside.x, A.bedside.y, 1.15 * f.scale, { facing: -1, arm: 'offer', to, hold: d < 2 });
      C.figure(c, 'nora28', { seat: A.chair, scale: A.chair.s, pose: 'e2_n28_chair_ticket', drawing: d, aimF: m0.ticketFree, ticketRot: m0.ticket.rot });
      r.front(); return { f, A, m0 };
    };
    let h = handOver(1, { x: 1205, y: 500 }); put(0, 0, 'D6 hand-over, cams.nora, to {1205, 500}: her drawing 1'); crop(0, h.m0.ticketFree.x, h.m0.ticketFree.y + 40, 'film size: the ticket and the phone, to {1205, 500}');
    h = handOver(2, { x: 1205, y: 500 }); put(1, 0, 'the same, her drawing 2 (machine hold: false)');
    h = handOver(1, { x: 1216, y: 500 }); crop(1, h.m0.ticketFree.x, h.m0.ticketFree.y + 40, 'film size: to {1216, 500}');
    // 3: the final take, cams.bed
    { const f = frame(K.bedroom.cams.bed); begin();
      const r = K.bedroom(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale, t: 0, phone: 'pillow', phoneOpts: { screen: 'message', compose: 'recording' } }), A = r.anchors;
      K.machine(c, A.bedside.x, A.bedside.y, 1.15 * f.scale, { facing: 1, arm: 'wait', t: 0 });
      const nb = C.figure(c, 'nora28', { seat: A.bedSeat, scale: A.bedSeat.s, pose: 'e2_n28_bed_sing', drawing: 0, sing: 5 }); r.front(); put(2, 0, 'the take, cams.bed: machine facing 1, arm wait (default to)'); crop(2, nb.head[0], nb.head[1] + 60, 'film size: her head, the shelf and the fan (the take, cams.bed)'); }
    // 4: row 26, the family kitchen behind the bars (D9, D11)
    { const f = frame(K.familyKitchen.cams.row26); begin();
      const r = K.familyKitchen(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale }), A = r.anchors;
      C.crowd(c, Object.assign({ kind: 'family', variant: 0, cake: K.cake, lw: K.LW * f.scale }, A.group)); r.front();
      const mk = A.marks.row26; C.figure(c, 'nora28', { x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing, wear: 'day', drawing: 0 });
      K.ticketBars(c, { xs: [330, 560, 790, 1020, 1480, 1710], top: 150, floorY: r.floorY, u: 1, lw: K.LW * f.scale });
      put(0, 1, 'row 26, family kitchen, cams.row26: bars after front(), floor ' + r1(r.floorY)); }
    // 5: the tuck behind the counter, front() (D11)
    { const f = frame(K.machineSpace.cams.machine); begin();
      const r = K.machineSpace(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale }), A = r.anchors;
      K.machine(c, A.machine.x, A.machine.y, 3.6 * f.scale, { arm: 'tuck', to: A.underCounter }); r.front(); put(1, 1, 'machineSpace, cams.machine: tuck to underCounter, then front()'); }
    // 6: the bunk room
    { const f = frame(K.bunkRoom.cams.wide); begin();
      const r = K.bunkRoom(c, { x: f.x, y: f.y, scale: f.scale, lw: K.LW * f.scale }), A = r.anchors;
      C.noraBunk(c, { x: A.top.head.x, y: A.top.head.y, scale: A.top.s, drawing: 2 }); C.ellieBunk(c, { room: A, pose: 'knock', drawing: 2 }); if (r.hasFront) r.front(); put(2, 1, 'bunkRoom, cams.wide: ellieBunk {room}, knock 2; noraBunk on top.head, 2'); }
  }

  (async () => {
    try { if (POPW.loadEp01Fonts) await POPW.loadEp01Fonts(); } catch (e) { console.warn('series fonts', e); }
    try { await BDR.fonts(); } catch (e) { console.warn('BDR fonts', e); }
    await document.fonts.ready;
    try { run(); } catch (e) { R.RUN_ERROR = String(e && e.stack || e); }
    const view = new URLSearchParams(location.search).get('view');
    try { if (view === '2') evidence2(); else evidence(); } catch (e) { R.EVIDENCE_ERROR = String(e && e.stack || e); }
    window.RESULT = R; window.READY = true; window.FRAME_READY = true;
  })();
})();
