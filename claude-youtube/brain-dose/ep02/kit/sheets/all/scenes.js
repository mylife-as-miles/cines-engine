/*
 * kit/sheets/all/scenes.js: the cross-kit scenes (see scenes.html). One function per moment; each uses only the kits'
 * documented calls, the sets' anchors, marks and cams, and EP.camAt (src/ep02_common.js) for the camera, exactly as an
 * act page would. Where a call needed a workaround, the line is tagged WORKAROUND and explained.
 * Reads only. Deterministic. window.MEASURE holds each scene's numbers (page px unless a key says "set").
 */
(function () {
  'use strict';
  const K = POPW.ep02, C = POPP.ep02, TOK = K.TOK, EPX = window.EP;
  POPW.setPalette('editorial');
  const W = 1920, H = 1080, TAU = Math.PI * 2;
  const Q = new URLSearchParams(location.search);
  const dryC = document.createElement('canvas'); dryC.width = W; dryC.height = H;
  const dry = dryC.getContext('2d', { willReadFrequently: true });

  // ------------------------------------------------------------------ helpers
  const r1 = v => (typeof v === 'number' ? Math.round(v * 10) / 10 : v);
  const P = p => (p == null ? null : Array.isArray(p) ? { x: p[0], y: p[1] } : { x: p.x, y: p.y });
  const pt = p => { p = P(p); return p ? { x: r1(p.x), y: r1(p.y) } : null; };
  const d2 = (a, b) => { a = P(a); b = P(b); return a && b ? { dx: r1(a.x - b.x), dy: r1(a.y - b.y), d: r1(Math.hypot(a.x - b.x, a.y - b.y)) } : null; };
  const rc = r => (r ? { x: r1(r.x), y: r1(r.y), w: r1(r.w), h: r1(r.h) } : null);
  const tl = r => ({ x: r.x - r.w / 2, y: r.y - r.h / 2, w: r.w, h: r.h });          // a centre rect (Machine's) as a top-left rect
  // the pixel box of what fn draws, on a cleared scratch frame in the same page coordinates (clipped to the frame)
  function box(fn) {
    dry.setTransform(1, 0, 0, 1, 0, 0); dry.clearRect(0, 0, W, H); dry.save(); try { fn(dry); } finally { dry.restore(); }
    const d = dry.getImageData(0, 0, W, H).data; let x0 = W, y0 = H, x1 = -1, y1 = -1;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (d[(y * W + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    dry.clearRect(0, 0, W, H);
    return x1 < 0 ? null : { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1, x1, y1 };
  }
  // the act pages' camera: a set's named cam through EP.camAt (one key = a held framing, kept inside the set)
  const camOf = (set, c) => { const k = typeof c === 'string' ? K[set].cams[c] : c; if (!k) throw new Error('no cam ' + c + ' in ' + set); return EPX.camAt(0, [{ t: 0, px: k.px, py: k.py, z: k.z }]); };
  // the line under a camera: K.LW x the camera's scale, as the act template passes it. LWP (an exponent) is only for the three comparison frames 04j, 07c, 08i.
  let LWP = null; const lwOf = cam => K.LW * (LWP ? Math.pow(cam.scale, LWP) : cam.scale);
  const room = (g, set, cam, o) => K[set](g, Object.assign({ x: cam.x, y: cam.y, scale: cam.scale, lw: lwOf(cam), t: 0 }, o));
  const at = (cam, x, y) => ({ x: cam.x + x * cam.scale, y: cam.y + y * cam.scale });   // a master (set px) point on the page
  const field = (g, c) => { g.fillStyle = c; g.fillRect(0, 0, W, H); };
  // marks (only drawn with ?marks=1): what was measured, shown over the frame
  let MARKS = [];
  const mark = (p, c) => { p = P(p); if (p) MARKS.push([p.x, p.y, c || TOK.burnt]); return p; };
  function drawMarks(g) {
    g.save();
    for (const [x, y, c] of MARKS) { g.strokeStyle = TOK.ink; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 12, y); g.lineTo(x + 12, y); g.moveTo(x, y - 12); g.lineTo(x, y + 12); g.stroke(); g.strokeStyle = c; g.lineWidth = 2; g.stroke(); }
    g.restore();
  }
  // a figure's feet, seat and head against a floor or seat (page px)
  function fig(info, o) {
    o = o || {}; const out = { headTop: r1(info.top != null ? info.top : P(info.head).y), hip: pt(info.hip), footF: pt(info.footF), footB: pt(info.footB), handF: pt(info.handF), handB: pt(info.handB) };
    if (o.floor != null) { out.floor = r1(o.floor); out.footF_minus_floor = r1(P(info.footF).y - o.floor); out.footB_minus_floor = r1(P(info.footB).y - o.floor); out.heightAboveFloor = r1(o.floor - out.headTop); }
    if (o.seat) { out.seatY = r1(o.seat.y); out.hip_minus_seat = r1(P(info.hip).y - o.seat.y); }
    return out;
  }
  const standing = {};   // drawn heights at scale .93 (the pixel box of the standing figure)
  function heights() {
    if (standing.done) return standing;
    const A = C.SCALE.adult;
    for (const [who, pose, ex] of [['nora28', 'e2_n28_stand', {}], ['nora12', 'e2_n12_stand', {}], ['nora10', 'e2_n10_stand', {}], ['ellie', 'e2_ellie_sway', {}], ['ellie6', 'e2_kid_stand', {}], ['boy', 'e2_kid_stand', {}]]) {
      const b = box(g => C.figure(g, who, Object.assign({ x: 960, y: 1000, scale: A, pose, drawing: 0 }, ex)));
      standing[who] = b ? b.h : null;
    }
    standing.done = true; return standing;
  }

  const SCENES = [];
  const S = (n, name, what, draw) => SCENES.push({ n, name, id: n + '_' + name, what, draw });

  // ================================================================== 1-4, 17: the bedroom
  // the bedroom, the machine on the bedside table, Nora on the chair; o: {cam, pose, d, nora (opts), set (opts), machine (opts | false), phone}
  function bedroomShot(g, M, o) {
    const cam = camOf('bedroom', o.cam || 'wide'), t = o.t == null ? 0.5 : o.t;
    const R = room(g, 'bedroom', cam, Object.assign({ t, phoneOpts: { screen: 'recorder', state: 'recording', t } }, o.set)), a = R.anchors;
    let m = null;
    if (o.machine !== false) {
      const ms = 1.15 * cam.scale;
      m = K.machine(g, a.bedside.x, a.bedside.y, ms, Object.assign({ facing: -1, arm: 'rest', t, lw: lwOf(cam) }, o.machine));
      M.machine = { s: r1(ms), base: pt(m.base), bedsideTop: pt(a.bedside), box: rc(box(gg => K.machine(gg, a.bedside.x, a.bedside.y, ms, Object.assign({ facing: -1, arm: 'rest', t, lw: lwOf(cam) }, o.machine)))) };
    }
    let n = null;
    if (o.pose) {
      const seat = o.seat === 'bed' ? a.bedSeat : a.chair;
      const no = Object.assign({ seat, scale: seat.s, pose: o.pose, drawing: o.d || 0 }, typeof o.nora === 'function' ? o.nora(R, m, cam) : o.nora);
      if (no.x != null) delete no.seat;
      n = C.figure(g, 'nora28', no);
      M.nora = fig(n, no.seat ? { seat, floor: seat.floor } : { floor: no.y });
      M.nora.scale = r1(no.scale);
    }
    R.front();
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.floorY = r1(R.floorY);
    return { cam, R, a, m, n };
  }

  S('01', 'bedroom_master', 'ROW 2/11 the master, wide: nora28 e2_n28_chair 0 on anchors.chair; phone on its stand recording; machine s 1.15 on anchors.bedside (arm rest); fan; window', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'wide', pose: 'e2_n28_chair', d: 0 });
    const a = r.a, st = heights();
    M.standingHeights_at_scale_093 = Object.assign({}, st);
    M.phone = { centre: pt(a.standPhone), box: rc(box(gg => K.phone(gg, a.standPhone.x, a.standPhone.y, a.standPhone.s, { screen: 'recorder', state: 'recording', t: .5 }))) };
    M.noraSeatedBox = rc(box(gg => C.figure(gg, 'nora28', { seat: a.chair, scale: a.chair.s, pose: 'e2_n28_chair', drawing: 0 })));
    M.eye = pt(r.n.eye); M.eye_minus_phoneCentreY = r1(P(r.n.eye).y - a.standPhone.y);
    M.chairSeat_to_bedside_dx = r1(a.bedside.x - a.chair.x);
    M.fan = a.fan; M.window = rc(a.window);
  });
  S('02a', 'bedroom_sing_me', 'ROW 2 cams.nora: e2_n28_chair_sing 1 with sing 5 ("me"); no machine yet (it first appears in row 11)', (g, M) => {
    bedroomShot(g, M, { cam: 'nora', pose: 'e2_n28_chair_sing', d: 1, nora: { sing: 5 }, machine: false });
  });
  S('02b', 'bedroom_laugh_lands', 'ROW 2 cams.nora: e2_n28_chair_laugh 1: the laugh has landed, her eyes go to the room behind her (no sing passed)', (g, M) => {
    bedroomShot(g, M, { cam: 'nora', pose: 'e2_n28_chair_laugh', d: 1, machine: false });
  });
  S('02c', 'bedroom_close_sing', 'ROW 2 cams.close (z 3): e2_n28_chair_sing 0 with sing 2 ("boat"): line weights of set, figure and phone in one close frame', (g, M) => {
    bedroomShot(g, M, { cam: 'close', pose: 'e2_n28_chair_sing', d: 0, nora: { sing: 2 }, machine: false });
  });
  S('03a', 'phone_in_hand_hover', 'ROW 3 cams.behind: bedroom {phone: false, desks: 1}; e2_n28_chair_phone 0 (phoneOpts recorder, stopped): thumb hovering', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'behind', pose: 'e2_n28_chair_phone', d: 0, nora: { phoneOpts: { screen: 'recorder', state: 'stopped' } }, set: { phone: false, desks: 1 }, machine: false });
    M.phoneInHand = r.n.phone ? { x: r1(r.n.phone.x), y: r1(r.n.phone.y), s: r1(r.n.phone.s), rot: r1(r.n.phone.rot * 57.3) + ' deg' } : null; M.thumb = pt(r.n.thumb);
    mark(r.n.thumb); M.desk0 = r.a.desks[0] ? { seat: pt(r.a.desks[0].seat), top: pt(r.a.desks[0].top) } : null;
  });
  S('03b', 'phone_tap_delete', 'ROW 10 cams.nora: bedroom {phone: false, desks: all}; e2_n28_chair_tap 1 (pressed), phoneOpts press del', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'nora', pose: 'e2_n28_chair_tap', d: 1, nora: { phoneOpts: { screen: 'recorder', state: 'stopped', press: 'del' } }, set: { phone: false, desks: true }, machine: false });
    // where is DELETE on the phone she holds? the same phone, dry, at her hand's place
    const ph = r.n.phone, an = ph ? K.phone(dry, ph.x, ph.y, ph.s, { rot: ph.rot, screen: 'recorder', state: 'stopped' }) : null;
    M.thumb = pt(r.n.thumb); M.del = an && an.del ? pt(an.del) : null; M.thumb_to_del = an && an.del ? d2(r.n.thumb, an.del) : null; M.phoneScale = ph ? r1(ph.s) : null;
    mark(r.n.thumb); if (an && an.del) mark(an.del, TOK.line);
  });
  S('03c', 'shoulders_drop', 'ROW 10-11 master, wide: e2_n28_chair_drop 3 (settled); desks retract .5; phone deleted; the cream tick = her shoulder before (drawing 0)', (g, M) => {
    const cam = camOf('bedroom', 'wide');
    const R0 = K.bedroom.at({ x: cam.x, y: cam.y, scale: cam.scale });
    const b0 = C.figure(dry, 'nora28', { seat: R0.anchors.chair, scale: R0.anchors.chair.s, pose: 'e2_n28_chair_drop', drawing: 0 }).shoulderB;
    const r = bedroomShot(g, M, { cam: 'wide', pose: 'e2_n28_chair_drop', d: 3, nora: { phoneOpts: { screen: 'recorder', state: 'deleted' } }, set: { phone: false, desks: true, retract: .5 }, machine: false });
    g.save(); g.strokeStyle = TOK.line; g.lineWidth = 3; g.beginPath(); g.moveTo(b0[0] - 30, b0[1]); g.lineTo(b0[0] - 10, b0[1]); g.stroke(); g.restore();   // the act page's pencil tick (no kit piece)
    M.shoulderBefore = pt(b0); M.shoulderAfter = pt(r.n.shoulderB); M.drop_px = r1(r.n.shoulderB[1] - b0[1]); M.drop_at_480 = r1((r.n.shoulderB[1] - b0[1]) / 4);
  });
  S('03d', 'class_behind_her', 'ROW 10a master, wide: bedroom {desks: all, sitter: C.classSitter({look: 1})}: the class at the desks, looking at her back; e2_n28_chair_phone', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'wide', pose: 'e2_n28_chair_phone', d: 0, nora: { phoneOpts: { screen: 'recorder', state: 'stopped' } }, set: { phone: false, desks: true, sitter: C.classSitter({ look: 1, t: .2 }) }, machine: false });
    M.desks = r.a.desks.length; M.deskScales = r.a.desks.map(d => r1(d.fs));
  });
  S('03e', 'playback_bus_blind', 'ROW 5 cams.behind: bedroom {phone: false, bus: .5}; e2_n28_chair_phone 0, phoneOpts {recorder, state playing, head .45}: the play mark and the playhead are the recorder\'s own (S9)', (g, M) => {
    const po = { screen: 'recorder', state: 'playing', head: .45 };
    const r = bedroomShot(g, M, { cam: 'behind', pose: 'e2_n28_chair_phone', d: 0, nora: { phoneOpts: po }, set: { phone: false, bus: .5 }, machine: false });
    const ph = r.n.phone, an = ph ? K.phone(dry, ph.x, ph.y, ph.s, Object.assign({ rot: ph.rot }, po)) : null;
    if (an && an.trace) { M.trace = rc(an.trace); M.trace_w_over_phone_s = r1(an.trace.w / ph.s); M.head = pt(an.head); M.play = an.play ? Object.assign(pt(an.play), { r: r1(an.play.r) }) : null; }
    M.phoneInHand = ph ? { x: r1(ph.x), y: r1(ph.y), s: r1(ph.s), rot: r1(ph.rot * 57.3) + ' deg' } : null; M.thumb = pt(r.n.thumb);
    M.window = rc(r.a.window); M.state = r.R.state; M.phoneAnchors = an ? Object.keys(an).filter(k => typeof an[k] === 'object').join(' ') : null;
  });

  // the hand-over (D6): the machine's arm aimed at {1216, 500} in the master (R20: D6's "about {1205, 500}", moved 11 px
  // right so the ticket clears the phone's top corner), above the phone
  function handover(g, M, camName, d, to) {
    to = to || { x: 1216, y: 500 };
    const r = bedroomShot(g, M, {
      cam: camName, pose: 'e2_n28_chair_ticket', d,
      set: { phoneOpts: { screen: 'recorder', state: 'deleted' } },
      machine: d >= 3 ? { arm: 'rest' } : Object.assign({ arm: 'offer', to: at(camOf('bedroom', camName), to.x, to.y) }, d >= 2 ? { hold: false, grip: 1 } : null),
      nora: (R, m, cam) => {
        // S11: with hold: false the machine still returns ticket and ticketFree (held: false), so one call does; only the
        // rest pose (drawing 3) has no offer, and its numbers are measured against a dry offer
        const m0 = m && m.ticketFree ? m : K.machine(dry, R.anchors.bedside.x, R.anchors.bedside.y, 1.15 * cam.scale, { facing: -1, arm: 'offer', to: at(cam, to.x, to.y), t: .5 });
        M.m0 = m0; return { aimF: m0.ticketFree, ticketRot: m0.ticket.rot };
      } });
    const m0 = M.m0; delete M.m0;
    const a = r.a, k = r.cam.scale, inv = p => ({ x: r1((p.x - r.cam.x) / k), y: r1((p.y - r.cam.y) / k) });
    M.to_master = { x: to.x, y: to.y }; M.ticketFree_master = inv(m0.ticketFree); M.ticketCentre_master = inv(m0.ticket); M.ticket_px = { w: r1(m0.ticket.w), h: r1(m0.ticket.h), rot_deg: r1(m0.ticket.rot * 57.3) };
    M.handF_master = inv(P(r.n.handF)); M.handB_master = inv(P(r.n.handB));
    const hf = d2(r.n.handF, m0.ticketFree), hb = d2(r.n.handB, m0.ticketFree);
    M.nearHand_to_ticketFree = hf.d < hb.d ? Object.assign({ hand: 'F' }, hf) : Object.assign({ hand: 'B' }, hb);
    M.nearHand_to_ticketFree_master_px = r1(M.nearHand_to_ticketFree.d / k);
    if (r.n.ticket) { M.herTicket_master = inv(r.n.ticket); M.herTicket_px = { w: r1(r.n.ticket.w), h: r1(r.n.ticket.h), rot_deg: r1((r.n.ticket.rot || 0) * 57.3) }; M.herTicket_to_machineTicket = d2(r.n.ticket, m0.ticket); }
    if (r.n.thumb) M.thumb_master = inv(P(r.n.thumb));
    // does the held ticket cross the phone on its stand? boxes of each, alone
    const tb = box(gg => { const c = Math.cos(m0.ticket.rot), s = Math.sin(m0.ticket.rot), w = m0.ticket.w / 2, h = m0.ticket.h / 2; gg.beginPath(); for (const [u, v] of [[-w, -h], [w, -h], [w, h], [-w, h]]) gg.lineTo(m0.ticket.x + u * c - v * s, m0.ticket.y + u * s + v * c); gg.closePath(); gg.fill(); });
    const pb = box(gg => K.phone(gg, a.standPhone.x, a.standPhone.y, a.standPhone.s, {}));
    if (tb && pb) { M.ticketBox = rc(tb); M.phoneBox = rc(pb); M.ticket_bottom_above_phone_top_px = r1(pb.y - tb.y1); M.ticket_left_minus_phone_right_px = r1(tb.x - pb.x1); M.overlapX = Math.max(0, Math.min(tb.x1, pb.x1) - Math.max(tb.x, pb.x)); M.overlapY = Math.max(0, Math.min(tb.y1, pb.y1) - Math.max(tb.y, pb.y)); }
    mark(m0.ticketFree, TOK.burnt); mark(r.n.handF, TOK.line); mark(r.n.handB, TOK.slatePale);
    return r;
  }
  S('04a', 'handover_wide_reach', 'ROW 11 master, wide: machine {facing -1, arm offer, to {1216, 500}}; e2_n28_chair_ticket 1 (her hand goes out), aimF = machine().ticketFree', (g, M) => { handover(g, M, 'wide', 1); });
  S('04b', 'handover_nora_reach', 'ROW 11 cams.nora (z 1.7): the same, drawing 1', (g, M) => { handover(g, M, 'nora', 1); });
  S('04c', 'handover_nora_has_it', 'ROW 11 cams.nora: e2_n28_chair_ticket 2 (she has it by its free end; machine hold: false, grip 1; ticketRot = machine().ticket.rot)', (g, M) => { handover(g, M, 'nora', 2); });
  S('04d', 'handover_close_has_it', 'ROW 11 a closer framing {px 1130, py 560, z 3}: drawing 2', (g, M) => { handover(g, M, { px: 1130, py: 560, z: 3 }, 2); });
  S('04e', 'handover_thumb_over_print', 'ROW 11 cams.nora: e2_n28_chair_ticket 3 (held in front of her, thumb over the print); machine arm rest', (g, M) => { handover(g, M, 'nora', 3); });
  S('04f', 'handover_bedside_cam', 'ROW 11 cams.bedside (z 3.2): the offer, drawing 1: the machine, its ticket and the phone', (g, M) => { handover(g, M, 'bedside', 1); });
  S('04h', 'handover_clear_bedside_to_1216_492', 'ROW 11 cams.bedside, drawing 1, the arm aimed at {1216, 492} instead: 11 px right and 8 px up, the smallest move that takes the ticket off the phone', (g, M) => { handover(g, M, 'bedside', 1, { x: 1216, y: 492 }); });
  S('04i', 'handover_clear_nora_has_it_1216_492', 'ROW 11 cams.nora, drawing 2 with the arm at {1216, 492}: does her hand still reach the free end?', (g, M) => { handover(g, M, 'nora', 2, { x: 1216, y: 492 }); });
  S('04j', 'handover_bedside_lines_pow06', 'LINE WEIGHTS, a comparison with 04f: the same frame with the set and the machine given lw = K.LW x z^0.6 (the curve the rig figures follow) instead of K.LW x z', (g, M) => { LWP = .6; try { handover(g, M, 'bedside', 1); } finally { LWP = null; } M.lw = { set_and_props: r1(K.LW * Math.pow(3.2, .6) * 100) / 100, as_template: r1(K.LW * 3.2 * 100) / 100 }; });
  S('04g', 'pocket_unread', 'ROW 22 cams.nora: e2_n28_chair_pocket 1 (half in, eyes ahead); machine arm rest', (g, M) => {
    bedroomShot(g, M, { cam: 'nora', pose: 'e2_n28_chair_pocket', d: 1, set: { phoneOpts: { screen: 'recorder', state: 'deleted' } } });
  });

  // ================================================================== 5: the close-up, her hand round Machine's phone
  function handPhone(g, M, s, mode, po, bg) {
    field(g, bg || TOK.night);
    const x = 960, y = 545; po = po || { screen: 'recorder', state: 'stopped' };
    const o = { x, y, scale: s };
    const b = C.noraHand(g, Object.assign({ layer: 'back' }, o));
    const pressName = { del: 'del', send: 'send' }[mode];
    const ph = K.phone(g, b.phone.x, b.phone.y, b.phone.s, Object.assign({ rot: b.phone.rot }, po, pressName ? { press: pressName } : null));
    const mid = ph.del && ph.send ? { x: (ph.del.x + ph.send.x) / 2, y: (ph.del.y + ph.send.y) / 2 - 2 * s } : null;
    const target = { hover: ph.del, del: ph.del, cross: mid, send: ph.send, bin: ph.bin, play: ph.play }[mode];
    const f = C.noraHand(g, Object.assign({ layer: 'front', thumb: target, press: mode === 'del' || mode === 'send' ? 1 : 0 }, o));
    M.phone = { x, y, s, body: rc(ph.body && ph.body.w ? tl(ph.body) : null) }; M.target = mode; M.targetPoint = pt(target); M.thumbTip = pt(f.thumb); M.thumb_to_target = d2(f.thumb, target);
    for (const k of ['del', 'send', 'bin', 'play', 'dot']) if (ph[k]) M[k] = Object.assign(pt(ph[k]), ph[k].w ? { w: r1(ph[k].w), h: r1(ph[k].h) } : ph[k].r ? { r: r1(ph[k].r) } : null);
    mark(f.thumb, TOK.burnt); mark(target, TOK.slatePale);
    return { ph, f, b };
  }
  S('05a', 'hand_phone_s10_over_delete', 'ROW 10 close: noraHand back / K.phone s 10 recorder stopped / noraHand front, thumb = phone().del, press 0 (hovering)', (g, M) => { handPhone(g, M, 10, 'hover'); });
  S('05b', 'hand_phone_s10_on_delete', 'ROW 10 close: the same, press 1, phone press del', (g, M) => { handPhone(g, M, 10, 'del'); });
  S('05c', 'hand_phone_s10_crossing', 'TAKE send: the thumb crossing the screen, half-way from del to send, press 0', (g, M) => { handPhone(g, M, 10, 'cross'); });
  S('05d', 'hand_phone_s10_on_send', 'TAKE send: thumb = phone().send, press 1, phone press send', (g, M) => { handPhone(g, M, 10, 'send'); });
  S('05e', 'hand_phone_s6_over_bin', 'ROW 3 close at phone scale 6: thumb = phone().bin ("Hold her thumb over the bin icon"), press 0', (g, M) => { handPhone(g, M, 6, 'bin'); });
  S('05f', 'hand_phone_s6_on_send', 'phone scale 6: thumb on send, press 1', (g, M) => { handPhone(g, M, 6, 'send'); });
  S('05g', 'hand_phone_message_play', 'ROW 4 close, phone s 10, screen message: thumb = phone().play ("her thumb comes to the play mark"), press 0', (g, M) => { handPhone(g, M, 10, 'play', { screen: 'message', voice: true, playing: false, u: 0 }); });
  S('05h', 'studyB_fold_half', 'ROW 21-22: K.studyB(g, null, {target: phone().del as it is (a centre rect), fold .5}): the top square on its way to DELETE', (g, M) => {
    const ph = K.phone(dry, 960, 545, 10, { screen: 'recorder', state: 'stopped' });
    const target = tl(ph.del);   // for the numbers only: studyB takes Machine's centre rect {x, y, w, h, rot} as it is (R17)
    const B = K.studyB(g, null, { target: ph.del, fold: .5 });
    M.target = rc(target); M.foldRect = rc(B.foldRect); M.fold = B.fold; M.square = rc(B.square);
  });
  S('05i', 'studyB_fold_done_over_phone', 'ROW 22 the cut: studyB {target, fold 1, clear 1} and, over it at 45%, the phone s 10 of the next shot: does the folded square sit on DELETE?', (g, M) => {
    const ph0 = K.phone(dry, 960, 545, 10, { screen: 'recorder', state: 'stopped' });
    const target = tl(ph0.del);
    const B = K.studyB(g, null, { target: ph0.del, fold: 1, clear: 1 });
    g.save(); g.globalAlpha = .45; const ph = K.phone(g, 960, 545, 10, { screen: 'recorder', state: 'stopped' }); g.restore();
    M.target = rc(target); M.foldRect = rc(B.foldRect); M.fold = B.fold;
    M.foldRect_minus_target = B.foldRect ? { dx: r1(B.foldRect.x - target.x), dy: r1(B.foldRect.y - target.y), dw: r1(B.foldRect.w - target.w), dh: r1(B.foldRect.h - target.h) } : null;
    M.del = Object.assign(pt(ph.del), { w: r1(ph.del.w), h: r1(ph.del.h) });
  });

  // ================================================================== 6-7: the classroom
  function classShot(g, M, o) {
    const cam = camOf('classroom', o.cam || 'wide');
    const R = room(g, 'classroom', cam, { sitter: C.classSitter(Object.assign({ look: 1, t: .2 }, o.sitter)) }), a = R.anchors;
    let n = null;
    if (o.nora !== false) {
      const mk = a.front;
      n = C.figure(g, 'nora12', Object.assign({ x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing }, o.nora));
      M.nora12 = fig(n, { floor: mk.y }); M.nora12.markH = r1(mk.h); M.nora12.button = n.button ? Object.assign(pt(n.button), { r: r1(n.button.r) }) : null;
      M.nora12.box = rc(box(gg => C.figure(gg, 'nora12', Object.assign({ x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing }, o.nora))));
    }
    R.front();
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.floorY = r1(R.floorY); M.boyDesk = { seat: pt(a.boy.seat), top: pt(a.boy.top), fs: r1(a.boy.fs) };
    return { cam, R, a, n };
  }
  S('06a', 'classroom_sings', 'ROW 1 classroom wide: sitter: C.classSitter({look: 1}); nora12 at anchors.front (facing -1) e2_n12_stand 1, sing 5', (g, M) => {
    const r = classShot(g, M, { nora: { pose: 'e2_n12_stand', drawing: 1, sing: 5 } });
    // one sitter alone: is the seat under the child, the head how high?
    const d = r.a.boy, b = box(gg => C.classKid(gg, 'boy', { desk: d, look: 1, drawing: 0 }));
    M.boyBox = rc(b); M.boy_top_above_floor = b ? r1(d.seat.floor - b.y) : null; M.boySeatY = r1(d.seat.y);
    M.standingHeights_at_scale_093 = Object.assign({}, heights());
  });
  S('06b', 'classroom_boy_laughs_freeze', 'ROW 1 classroom wide: the boy alone laughs (each: boy -> {laugh: 1, drawing: 3}); nora12 e2_n12_freeze 1 (no sing passed)', (g, M) => {
    classShot(g, M, { sitter: { each: (d, id) => (id === 'boy' ? { laugh: 1, drawing: 3 } : null) }, nora: { pose: 'e2_n12_freeze', drawing: 1 } });
  });
  S('06c', 'classroom_class_laughs', 'ROW 26 state, classroom wide: classSitter({laugh: 1, t .3}); nora12 e2_n12_freeze 2', (g, M) => {
    classShot(g, M, { sitter: { laugh: 1, t: .3, each: (d, id) => (id === 'boy' ? { drawing: 3 } : null) }, nora: { pose: 'e2_n12_freeze', drawing: 2 } });
  });
  S('06d', 'classroom_front_cam', 'ROW 1 cams.front (z 2): nora12 e2_n12_stand 0 sing 2, the front desks: line weights at a push', (g, M) => {
    classShot(g, M, { cam: 'front', nora: { pose: 'e2_n12_stand', drawing: 0, sing: 2 } });
  });
  S('07a', 'boy_close_laugh', 'ROW 1/7 cams.boy (z 2.8): the boy plays e2_boy_laugh, drawing 3 (ha); the others look at the front', (g, M) => {
    const r = classShot(g, M, { cam: 'boy', nora: false, sitter: { each: (d, id) => (id === 'boy' ? { laugh: 1, drawing: 3 } : null) } });
    const d = r.a.boy, i = C.classKid(dry, 'boy', { desk: d, laugh: 1, drawing: 3 }); M.boy = { mouth: pt(i.mouth), head: pt(i.head), hip: pt(i.hip), hip_minus_seat: r1(P(i.hip).y - d.seat.y), handF: pt(i.handF), deskTopY: r1(d.top.y) };
  });
  S('07b', 'boy_close_hand_over_mouth', 'ROW 1 cams.boy: e2_boy_laugh drawing 5 (a hand over his mouth)', (g, M) => {
    const r = classShot(g, M, { cam: 'boy', nora: false, sitter: { each: (d, id) => (id === 'boy' ? { laugh: 1, drawing: 5 } : null) } });
    const d = r.a.boy, i = C.classKid(dry, 'boy', { desk: d, laugh: 1, drawing: 5 }); M.hand_to_mouth = d2(i.handF, i.mouth); M.handB_to_mouth = d2(i.handB, i.mouth);
  });

  S('07c', 'boy_close_lines_pow06', 'LINE WEIGHTS, a comparison with 07a: cams.boy (z 2.8) with the set given lw = K.LW x z^0.6', (g, M) => {
    LWP = .6; try { classShot(g, M, { cam: 'boy', nora: false, sitter: { each: (d, id) => (id === 'boy' ? { laugh: 1, drawing: 3 } : null) } }); } finally { LWP = null; }
    M.lw = { set: r1(K.LW * Math.pow(2.8, .6) * 100) / 100, as_template: r1(K.LW * 2.8 * 100) / 100 };
  });
  // ================================================================== 8: the bunk room
  function bunkShot(g, M, o) {
    const cam = camOf('bunkRoom', o.cam || 'wide');
    const R = room(g, 'bunkRoom', cam, {}), a = R.anchors;
    const nb = C.noraBunk(g, Object.assign({ x: a.top.head.x, y: a.top.head.y, scale: a.top.s, drawing: 0 }, o.nora));
    const eo = Object.assign({ room: a }, o.ellie), e = C.ellieBunk(g, eo);
    R.front();
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale };
    M.heelAnchor = pt(a.heel); M.slatLineY = r1(a.slatLine.y != null ? a.slatLine.y : a.slatLine); M.handAnchor = pt(a.hand);
    M.heel = pt(e.heel); M.contact = !!e.contact; M.reach = e.reach;
    if (e.heel) { M.heel_minus_anchor = d2(e.heel, a.heel); M.heel_minus_slatLine_dy = r1(P(e.heel).y - M.slatLineY); mark(e.heel, TOK.burnt); mark(a.heel, TOK.line); }
    if (e.slatHand) { M.slatHand = pt(e.slatHand); M.slatHand_minus_handAnchor = d2(e.slatHand, a.hand); mark(e.slatHand, TOK.burnt); mark(a.hand, TOK.line); }
    const k = cam.scale;
    M.nora10 = { head: pt(nb.head), feet: pt(nb.feet), mattressY: r1(a.top.y), box: rc(box(gg => C.noraBunk(gg, Object.assign({ x: a.top.head.x, y: a.top.head.y, scale: a.top.s, drawing: 0 }, o.nora)))) };
    if (M.nora10.box) { M.nora10.lowest_minus_mattress = r1(M.nora10.box.y1 - a.top.y); M.nora10.length_set_px = r1(M.nora10.box.w / k); M.nora10.height_set_px = r1(M.nora10.box.h / k); }
    const eb = box(gg => C.ellieBunk(gg, eo));
    M.ellie6 = { box: rc(eb), mattressY: r1(a.bottom.y), length_set_px: eb ? r1(eb.w / k) : null, lowest_minus_mattress: eb ? r1(eb.y1 - a.bottom.y) : null, head: pt(e.head) };
    return { cam, R, a, e, nb };
  }
  S('08a', 'bunk_wide_rest', 'ROW 32 bunkRoom cams.wide: noraBunk 0 on anchors.top.head; ellieBunk {room: anchors, pose rest}: the sole flat on the slats', (g, M) => { bunkShot(g, M, { ellie: { pose: 'rest', drawing: 0 } }); });
  S('08b', 'bunk_wide_knock', 'ROW 32 cams.wide: ellieBunk {room, pose knock, drawing 2 (CONTACT)}; noraBunk 2 (smiling into her pillow)', (g, M) => { bunkShot(g, M, { ellie: { pose: 'knock', drawing: 2 }, nora: { drawing: 2 } }); });
  S('08c', 'bunk_slats_knock', 'ROW 32 cams.slats (z 3): knock drawing 2, the heel on the slat', (g, M) => { bunkShot(g, M, { cam: 'slats', ellie: { pose: 'knock', drawing: 2 } }); });
  S('08d', 'bunk_slats_lift', 'ROW 32 cams.slats: knock drawing 1 (the foot lifted off): the gap the knock closes', (g, M) => { bunkShot(g, M, { cam: 'slats', ellie: { pose: 'knock', drawing: 1 } }); });
  S('08e', 'bunk_wide_reach', 'ROW 34 cams.wide: ellieBunk {room, pose reach}: her hand on the slat at anchors.hand; noraBunk 3 (one eye open)', (g, M) => { bunkShot(g, M, { ellie: { pose: 'reach', drawing: 0 }, nora: { drawing: 3 } }); });
  S('08f', 'bunk_slats_reach', 'ROW 34 cams.slats: the hand on the slat', (g, M) => { bunkShot(g, M, { cam: 'slats', ellie: { pose: 'reach', drawing: 0 } }); });
  S('08g', 'bunk_heel_cam', 'ROW 32 the cut in: cams.heel (z 6): "a small heel resting against wood": ellieBunk rest', (g, M) => { bunkShot(g, M, { cam: 'heel', ellie: { pose: 'rest', drawing: 0 } }); });
  S('08i', 'bunk_heel_cam_lines_pow06', 'LINE WEIGHTS, a comparison with 08g: cams.heel (z 6) with the set given lw = K.LW x z^0.6', (g, M) => { LWP = .6; try { bunkShot(g, M, { cam: 'heel', ellie: { pose: 'rest', drawing: 0 } }); } finally { LWP = null; } M.lw = { set: r1(K.LW * Math.pow(6, .6) * 100) / 100, as_template: r1(K.LW * 6 * 100) / 100 }; });
  S('08h', 'bunk_hand_cam_slip', 'ROW 34 cams.hand (z 6): ellieBunk slip drawing 2: the little hand slipping', (g, M) => { bunkShot(g, M, { cam: 'hand', ellie: { pose: 'slip', drawing: 2 } }); });

  // ================================================================== 9: the match cuts
  const HAND = { x: 960, y: 470, s: 330 };
  S('09a', 'match_baby_hand', 'ROW 33: C.babyHand {x 960, y 470, s 330, curl 1, finger: true} on night (Ellie\'s kitchen)', (g, M) => {
    field(g, TOK.night); const r = C.babyHand(g, Object.assign({ curl: 1, finger: true }, HAND)); M.knuckles = pt(r.knuckles); M.edge = r.edge; mark(r.knuckles);
  });
  S('09b', 'match_slat_hand', 'ROW 33: C.slatHand with the SAME x, y, s, slip 0, slat: true, on plum (the bunk room)', (g, M) => {
    field(g, TOK.plum); const r = C.slatHand(g, Object.assign({ slip: 0, slat: true }, HAND)); M.knuckles = pt(r.knuckles); M.edge = r.edge; mark(r.knuckles);
    const b = C.babyHand(dry, Object.assign({ curl: 1, finger: true }, HAND)); M.baby_minus_slat_knuckles = d2(b.knuckles, r.knuckles);
    M.babyBox = rc(box(gg => C.babyHand(gg, Object.assign({ curl: 1 }, HAND)))); M.slatBox = rc(box(gg => C.slatHand(gg, Object.assign({ slip: 0 }, HAND))));
  });
  S('09c', 'match_hands_overlay', 'ROW 33 the cut, checked: slatHand at 100% and babyHand over it at 50% (same x, y, s); staging only', (g, M) => {
    field(g, TOK.plum); C.slatHand(g, Object.assign({ slip: 0, slat: true }, HAND)); g.save(); g.globalAlpha = .5; C.babyHand(g, Object.assign({ curl: 1, finger: true }, HAND)); g.restore();
  });
  S('09d', 'match_slat_in_set', 'ROW 33-34 in the set: bunkRoom at cams.hand (z 6) with C.slatHand on anchors.handSlat (its upper edge, centre), s = 6 x the hand in the wide', (g, M) => {
    const cam = camOf('bunkRoom', 'hand'), R = room(g, 'bunkRoom', cam, {}), a = R.anchors, hs = a.handSlat;
    const e = C.ellieBunk(dry, { room: K.bunkRoom.at({ x: 0, y: 0, scale: 1 }).anchors, pose: 'reach', drawing: 0 });
    R.front();
    const x = hs.x + hs.w / 2, y = hs.y; const r = C.slatHand(g, { x, y, s: 150, slip: 0 });
    M.handSlat = rc(hs); M.slatHandAt = { x: r1(x), y: r1(y), s: 150 }; M.knuckles = pt(r.knuckles);
  });
  S('09e', 'match_slip_to_head_hand', 'ROW 34 the cut, checked: slatHand slip .6 (plum) and, over it at 50%, C.headHand p 1 with the same s, placed knuckles on knuckles', (g, M) => {
    field(g, TOK.plum); const a = C.slatHand(g, Object.assign({ slip: .6, slat: true }, HAND));
    const h0 = C.headHand(dry, { x: 960, y: 540, s: HAND.s, p: 1 });
    const dx = P(a.knuckles).x - P(h0.knuckles).x, dy = P(a.knuckles).y - P(h0.knuckles).y;
    g.save(); g.globalAlpha = .5; const h = C.headHand(g, { x: 960 + dx, y: 540 + dy, s: HAND.s, p: 1 }); g.restore();
    M.slat_knuckles = pt(a.knuckles); M.headHand_knuckles = pt(h.knuckles); M.headHand_centre_for_match = { x: r1(960 + dx), y: r1(540 + dy) };
    M.headHand_knuckles_minus_its_xy = { dx: r1(P(h0.knuckles).x - 960), dy: r1(P(h0.knuckles).y - 540) }; M.babyHead_r = r1(h.r);
  });
  S('09f', 'match_head_hand', 'ROW 34: C.headHand {p 1} alone on night, at the place the slat hand left (knuckles on knuckles)', (g, M) => {
    field(g, TOK.night); const a = C.slatHand(dry, Object.assign({ slip: .6 }, HAND)), h0 = C.headHand(dry, { x: 960, y: 540, s: HAND.s, p: 1 });
    const h = C.headHand(g, { x: 960 + P(a.knuckles).x - P(h0.knuckles).x, y: 540 + P(a.knuckles).y - P(h0.knuckles).y, s: HAND.s, p: 1 }); M.knuckles = pt(h.knuckles); M.head = pt(h.head); M.r = r1(h.r);
  });
  const FACE = { x: 960, y: 640, scale: 1.25 };
  S('09g', 'match_face_12', 'ROW 1b: C.noraFace {age 12, x 960, y 640, scale 1.25, sing 5, eyes down} on moss: stopped on the "me" mouth', (g, M) => {
    field(g, TOK.moss); const f = C.noraFace(g, Object.assign({ age: 12, sing: 5, eyes: 'down' }, FACE)); M.mouth = pt(f.mouth); M.button = f.button ? Object.assign(pt(f.button), { r: r1(f.button.r) }) : null; M.headTop = r1(P(f.head).y); M.eye = pt(f.eye);
  });
  S('09h', 'match_face_28', 'ROW 2: C.noraFace {age 28, same x, y, scale, sing 5} on night: the mouth on the same point', (g, M) => {
    field(g, TOK.night); const f = C.noraFace(g, Object.assign({ age: 28, sing: 5 }, FACE)); M.mouth = pt(f.mouth); M.headTop = r1(P(f.head).y); M.eye = pt(f.eye);
    const f12 = C.noraFace(dry, Object.assign({ age: 12, sing: 5, eyes: 'down' }, FACE)); M.mouth12_minus_mouth28 = d2(f12.mouth, f.mouth); M.eye12_minus_eye28 = d2(f12.eye, f.eye); M.headTop12_minus_28 = r1(P(f12.head).y - P(f.head).y);
    // the mouths' pixel boxes: draw each face, then keep only a window round the mouth
    const mb = age => box(gg => { gg.beginPath(); gg.rect(FACE.x - 110, FACE.y - 75, 220, 150); gg.clip(); gg.fillStyle = '#000'; C.noraFace(gg, Object.assign({ age, sing: 5 }, FACE)); });
    M.note = 'mouth windows are full of face, so the pixel boxes are not the mouths: the overlay frame 09i is the check';
  });
  S('09i', 'match_faces_overlay', 'ROW 1b to 2 the cut, checked: noraFace 28 at 100% and noraFace 12 over it at 50% (same x, y, scale, sing 5); staging only', (g, M) => {
    field(g, TOK.night); C.noraFace(g, Object.assign({ age: 28, sing: 5 }, FACE)); g.save(); g.globalAlpha = .5; C.noraFace(g, Object.assign({ age: 12, sing: 5 }, FACE)); g.restore();
  });
  S('09j', 'match_reclight_button', 'ROW 1: K.recLight {x 960, y 540, r 130} at 55% over C.noraFace 12 scaled and placed so its red button has the same centre and radius', (g, M) => {
    field(g, TOK.moss);
    // S20: noraFace placed by its button: at 'button', buttonR (the dry call is for the numbers only)
    const f0 = C.noraFace(dry, { age: 12, x: 0, y: 0, scale: 1 }), r0 = f0.button.r, k = 130 / r0;
    const f = C.noraFace(g, { age: 12, at: 'button', x: 960, y: 540, buttonR: 130 });
    g.save(); g.globalAlpha = .55; const L = K.recLight(g, 960, 540, 130, { on: true }); g.restore();
    M.button = Object.assign(pt(f.button), { r: r1(f.button.r) }); M.recLight = { x: L.x, y: L.y, r: L.r }; M.faceScale = r1(k); M.button_minus_light = d2(f.button, L);
    M.button_r_at_scale1 = r1(r0); M.button_minus_mouth_at_scale1 = { dx: r1(f0.button.x), dy: r1(f0.button.y) };
  });
  S('09k', 'match_button_figure_pullback', 'ROW 1 the pull back: classroom cams.front; the figure nora12\'s info.button against a K.recLight ring of the same r: how small the button is in the set', (g, M) => {
    const r = classShot(g, M, { cam: 'front', nora: { pose: 'e2_n12_stand', drawing: 0 } });
    M.button = M.nora12.button; if (r.n.button) mark(r.n.button, TOK.line);
  });
  // ROW 1 the pull back, its first drawings: the classroom camera centred on nora12's button at the z that makes the
  // button the record light's size (r 130 at 09j), and a step on the way out. Set lines as the act template passes them.
  function buttonCam(g, M, z) {
    const mk = K.classroom.at({ x: 0, y: 0, scale: 1 }).anchors.front;
    const b = C.figure(dry, 'nora12', { x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing, pose: 'e2_n12_stand', drawing: 0 }).button;
    const r = classShot(g, M, { cam: { px: b.x, py: b.y, z }, nora: { pose: 'e2_n12_stand', drawing: 0 } });
    M.button_master = Object.assign(pt(b), { r: r1(b.r) }); M.button = M.nora12.button; M.button_minus_frameCentre = r.n.button ? d2(r.n.button, { x: 960, y: 540 }) : null;
    M.setLine_px = r1(lwOf(r.cam)); M.z = z;
  }
  S('09t', 'pullback_button_z26', 'ROW 1 the pull back, drawing 1: classroom at {px, py = nora12\'s button, z 26}: the button at r 130, the size of the record light it cuts from', (g, M) => { buttonCam(g, M, 26); });
  S('09u', 'pullback_button_z8', 'ROW 1 the pull back on the way out: the same centre at z 8 (button r 40): the uniform, the collar, the set behind', (g, M) => { buttonCam(g, M, 8); });
  S('09l', 'match_gap_smile', 'ROW 7a: C.gapSmile {x 960, y 500, w 900, open 1, face: true} alone on moss; the gap rect is returned', (g, M) => {
    field(g, TOK.moss); const s = C.gapSmile(g, { x: 960, y: 500, w: 900, open: 1, face: true }); M.gap = rc(s.gap); M.mouth = rc(s.mouth); M.teeth = r1(s.teeth); M.gap_over_w = r1(s.gap.w / 900 * 1000) / 1000;
  });
  S('09m', 'match_gap_slats', 'ROW 7b: the bedroom at the cam that puts anchors.slatGap exactly on the smile\'s gap rect (same x, w; the slat ends at its lower edge)', (g, M) => {
    const s = C.gapSmile(dry, { x: 960, y: 500, w: 900, open: 1, face: true }), G0 = K.bedroom.at({ x: 0, y: 0, scale: 1 }).anchors, sg = G0.slatGap, se = G0.slatEnds;
    const z = s.gap.w / sg.w, x = s.gap.x - sg.x * z, y = s.gap.y + s.gap.h - se.y * z;   // free camera: not EP.frameIn (it would clamp); the frame stays inside the set here?
    const R = K.bedroom(g, { x, y, scale: z, lw: K.LW * z, t: 0 }); R.front();
    M.z = r1(z); M.cam = { x: r1(x), y: r1(y) }; M.inside_set = x <= 0 && y <= 0 && x + W * z >= W && y + H * z >= H; M.slatGap_page = rc(R.anchors.slatGap); M.smileGap = rc(s.gap);
    M.cams_gap = K.bedroom.cams.gap; M.slatGap_w_at_cams_gap = r1(sg.w * K.bedroom.cams.gap.z); M.slatPair_set = rc(G0.slatPair);
  });
  S('09n', 'match_gap_overlay', 'ROW 7 the cut, checked: bedroom at cams.gap (z 10) and, over it at 50%, gapSmile scaled so its gap = the slat gap there', (g, M) => {
    const cam = camOf('bedroom', 'gap'), R = room(g, 'bedroom', cam, {}); R.front();
    const sg = R.anchors.slatGap, s0 = C.gapSmile(dry, { x: 0, y: 0, w: 1000, open: 1, face: true }), w = 1000 * sg.w / s0.gap.w;
    const cx = sg.x + sg.w / 2 - (s0.gap.x + s0.gap.w / 2) * w / 1000, cy = R.anchors.slatEnds.y - (s0.gap.y + s0.gap.h) * w / 1000;
    g.save(); g.globalAlpha = .5; const s = C.gapSmile(g, { x: cx, y: cy, w, open: 1, face: true }); g.restore();
    M.slatGap_page = rc(sg); M.smile_w_needed = r1(w); M.smileGap = rc(s.gap); M.mouth = rc(s.mouth);
  });

  S('09o', 'match_faces_front_overlay', 'ROW 1b to 2 with look: 1 (front on): noraFace 28 at 100% and noraFace 12 over it at 50%: does the match hold when she is not in profile?', (g, M) => {
    field(g, TOK.night); const a = C.noraFace(g, Object.assign({ age: 28, sing: 5, look: 1 }, FACE)); g.save(); g.globalAlpha = .5; const b = C.noraFace(g, Object.assign({ age: 12, sing: 5, look: 1 }, FACE)); g.restore();
    M.mouth12_minus_mouth28 = d2(b.mouth, a.mouth); M.headView = a.headView;
  });
  S('09p', 'match_face_12_facing_left', 'ROW 1b as she stands in the classroom (anchors.front faces -1): noraFace {age 12, facing -1}; the bedroom chair faces +1, so one of the two cuts flips her', (g, M) => {
    field(g, TOK.moss); const f = C.noraFace(g, Object.assign({ age: 12, sing: 5, eyes: 'down', facing: -1 }, FACE)); M.mouth = pt(f.mouth); M.button = f.button ? pt(f.button) : null; M.facing = f.facing;
    M.classroom_front_facing = K.classroom.at({ x: 0, y: 0, scale: 1 }).anchors.front.facing; M.bedroom_chair_facing = K.bedroom.at({ x: 0, y: 0, scale: 1 }).anchors.chair.facing;
  });
  S('09q', 'bedroom_cams_slats', 'ROW 7b bedroom at cams.slats (z 5), as it is: the blind, the one wide gap', (g, M) => { const cam = camOf('bedroom', 'slats'), R = room(g, 'bedroom', cam, {}); R.front(); M.slatGap = rc(R.anchors.slatGap); M.slatPair = rc(R.anchors.slatPair); });
  S('09r', 'bedroom_cams_gap', 'ROW 7b bedroom at cams.gap (z 10), as it is: two slat ends and the dark between: the frame the tooth gap must cut to', (g, M) => { const cam = camOf('bedroom', 'gap'), R = room(g, 'bedroom', cam, {}); R.front(); M.slatGap = rc(R.anchors.slatGap); M.slatPair = rc(R.anchors.slatPair); M.slatEnds = pt(R.anchors.slatEnds); });
  S('09s', 'gap_smile_matched_to_cams_gap', 'ROW 7a: C.gapSmile {gap: .6 tooth widths, open .55} sized so its gap rect = slatGap at cams.gap (190 px wide) and its two front teeth = the two slat ends', (g, M) => {
    field(g, TOK.moss); const R = K.bedroom.at(Object.assign({}, (() => { const c = camOf('bedroom', 'gap'); return { x: c.x, y: c.y, scale: c.scale }; })())), sg = R.anchors.slatGap;
    const s0 = C.gapSmile(dry, { x: 0, y: 0, w: 1000, open: .55, gap: .6 }), w = 1000 * sg.w / s0.gap.w;
    const cx = sg.x + sg.w / 2 - (s0.gap.x + s0.gap.w / 2) * w / 1000, cy = R.anchors.slatEnds.y - (s0.gap.y + s0.gap.h) * w / 1000;
    const sm = C.gapSmile(g, { x: cx, y: cy, w, open: .55, gap: .6, face: true });
    M.slatGap_page = rc(sg); M.smile_w = r1(w); M.smileGap = rc(sm.gap); M.gap_minus_slatGap = { dx: r1(sm.gap.x - sg.x), dw: r1(sm.gap.w - sg.w), bottom: r1(sm.gap.y + sm.gap.h - R.anchors.slatEnds.y) }; M.mouth = rc(sm.mouth);
  });

  // ================================================================== 10: Ellie's kitchen
  function ellieShot(g, M, o) {
    const cam = camOf('ellieKitchen', o.cam || 'wide');
    const R = room(g, 'ellieKitchen', cam, {}), a = R.anchors, mk = a.ellie;
    const eo = Object.assign({ x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing }, o.ellie);
    const e = C.figure(g, 'ellie', eo);
    R.front();
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.ellie = fig(e, { floor: mk.y }); M.ellie.box = rc(box(gg => C.figure(gg, 'ellie', eo)));
    M.ellie.heightSet = M.ellie.box ? r1((mk.y - M.ellie.box.y) / cam.scale) : null; M.baby = pt(e.baby); M.babyR = r1(e.babyR); M.phone = pt(e.phone); M.pool = a.pool ? { x: r1(a.pool.x), y: r1(a.pool.y), rx: r1(a.pool.rx) } : null;
    return { cam, R, e };
  }
  S('10a', 'ellie_wide_sway_awake', 'ROW 4 ellieKitchen wide: figure ellie on anchors.ellie (facing -1), e2_ellie_sway 0, baby awake', (g, M) => { ellieShot(g, M, { ellie: { pose: 'e2_ellie_sway', drawing: 0, baby: 'awake' } }); M.standingHeights_at_scale_093 = Object.assign({}, heights()); });
  S('10b', 'ellie_cam_tap_cry', 'ROW 4 cams.ellie (z 1.9): tap .25 (the thumb\'s first contact), baby cry (babyDrawing 1)', (g, M) => { const r = ellieShot(g, M, { cam: 'ellie', ellie: { pose: 'e2_ellie_sway', drawing: 2, baby: 'cry', babyDrawing: 1, tap: .25 } }); M.tap = r.e.tap ? { drawing: r.e.tap.drawing, contact: r.e.tap.contact } : null; });
  S('10c', 'ellie_close_settle', 'ROW 32-33 cams.close (z 3.2): baby settle (babyDrawing 1), sway 4', (g, M) => { ellieShot(g, M, { cam: 'close', ellie: { pose: 'e2_ellie_sway', drawing: 4, baby: 'settle', babyDrawing: 1 } }); });
  S('10d', 'ellie_cam_steady', 'ROW 34 cams.ellie: e2_ellie_steady 6 (her free hand on the baby\'s head), baby asleep', (g, M) => { const r = ellieShot(g, M, { cam: 'ellie', ellie: { pose: 'e2_ellie_steady', drawing: 6, baby: 'asleep' } }); M.handF_to_babyHead = d2(r.e.handF, r.e.baby); M.handB_to_babyHead = d2(r.e.handB, r.e.baby); });
  S('10e', 'ellie_close_hold', 'ROW 34 cams.close: e2_ellie_hold 0, baby asleep', (g, M) => { ellieShot(g, M, { cam: 'close', ellie: { pose: 'e2_ellie_hold', drawing: 0, baby: 'asleep' } }); });
  S('10f', 'ellie_hands_cam_tap', 'ROW 32c cams.hands (z 4): tap .5 (second contact) on the phone in her hand', (g, M) => { ellieShot(g, M, { cam: 'hands', ellie: { pose: 'e2_ellie_sway', drawing: 0, baby: 'awake', tap: .5 } }); });

  // ================================================================== 11: the family kitchen
  // o: {cam, variant, step (index into anchors.steps), nora (opts), hand (0-1 along handIn -> handIn.to, or null), plain: true (crowd(g, {kind, ...group}) with nothing added)}
  function familyShot(g, M, o) {
    const cam = camOf('familyKitchen', o.cam || 'wide'), v = o.variant || 0;
    const R = room(g, 'familyKitchen', cam, { variant: v }), a = R.anchors;
    const F = C.crowd(g, Object.assign({ kind: 'family', variant: v, t: .25 }, a.group, o.group, { cake: false }));   // the cake is Research's, drawn after the table
    R.front();
    const ck = K.cake(g, a.cake.x, a.cake.y, o.cakeS != null ? o.cakeS * cam.scale : F.cakeW / 300, { variant: v, t: .25, lw: K.LW * cam.scale });
    const st = a.steps[o.step || 0];
    const no = Object.assign({ x: st.x, y: st.y, scale: st.s, facing: st.facing, wear: 'day', pose: 'e2_n28_day', drawing: 0 }, typeof o.nora === 'function' ? o.nora(a, cam) : o.nora);
    let hand = null;
    const drawHand = () => { if (o.hand == null) return; const hi = a.handIn, u = o.hand, x = hi.x + (hi.to.x - hi.x) * u, y = hi.y + (hi.to.y - hi.y) * u;
      hand = C.cameraHand(g, { x, y, s: 65 * cam.scale, from: 'left', camera: K.camera }); };
    if (o.handFirst) drawHand();
    const n = C.figure(g, 'nora28', no);
    if (!o.handFirst) drawHand();
    const k = cam.scale;
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: k }; M.floorY = r1(R.floorY);
    M.crowd = { adult_px: r1(F.adult), adult_set_px: r1(F.adult / k), floor: r1(F.floor), tableLine: F.table ? r1(F.table.y) : null, cakeAt: pt(F.cakeAt), cakeW: r1(F.cakeW), people: F.people.length };
    M.set = { tableTopY: r1(a.tableTop.y), cake: pt(a.cake), group: rc(a.group), crowdFloor_minus_setFloor: r1(F.floor - R.floorY), tableLine_minus_tableTop: F.table ? r1(F.table.y - a.tableTop.y) : null, cakeAt_minus_cake: d2(F.cakeAt, a.cake) };
    M.cake = { rect: rc(ck.rect), base_minus_tableTop: r1(ck.rect.y + ck.rect.h - a.tableTop.y), plate: ck.plate ? rc(ck.plate) : null };
    M.nora = fig(n, { floor: st.y }); const nb = box(gg => C.figure(gg, 'nora28', no)); M.nora.box = rc(nb); M.nora.height_set_px = nb ? r1((st.y - nb.y) / k) : null; M.nora.x_set = r1((st.x - cam.x) / k);
    // the tallest crowd adult, measured from the people it returns
    const tall = F.people.reduce((m, p) => Math.max(m, p.h || 0), 0); M.crowd.tallest_h_px = r1(tall); M.crowd.tallest_set_px = r1(tall / k);
    if (hand) { M.hand = { camera: rc(hand.camera), lens: pt(hand.lens), at: o.hand }; if (n.camera) M.noraCamera = { x: r1(n.camera.x), y: r1(n.camera.y), w: r1(n.camera.w), h: r1(n.camera.h) }; M.handF_to_cameraCentre = d2(n.handF, { x: hand.camera.x + hand.camera.w / 2, y: hand.camera.y + hand.camera.h / 2 }); M.handB_to_cameraCentre = d2(n.handB, { x: hand.camera.x + hand.camera.w / 2, y: hand.camera.y + hand.camera.h / 2 }); }
    else if (n.camera) M.noraCamera = { x: r1(n.camera.x), y: r1(n.camera.y), w: r1(n.camera.w), h: r1(n.camera.h) };
    return { cam, R, a, F, n, hand };
  }
  S('11a', 'family_v0_wide', 'ROW 24b familyKitchen wide, variant 0: C.crowd(g, {kind: family, variant, ...anchors.group}); front(); K.cake on anchors.cake; nora28 wear day, e2_n28_day at steps[0]', (g, M) => { familyShot(g, M, { variant: 0, step: 0 }); M.standingHeights_at_scale_093 = Object.assign({}, heights()); });
  S('11b', 'family_v1_wide_aside', 'ROW 24b wide, variant 1: nora e2_n28_aside 1 (the step, a small open hand) from steps[0]', (g, M) => { const r = familyShot(g, M, { variant: 1, step: 0, nora: { pose: 'e2_n28_aside', drawing: 1 } }); M.next = pt(r.n.next); M.steps_set = K.familyKitchen.at({ x: 0, y: 0, scale: 1 }).anchors.steps.map(s => s.x); });
  S('11c', 'family_v2_wide_step3', 'ROW 24b wide, variant 2: nora e2_n28_aside 3 at steps[2] (after two steps), a ticket slipped in on anchors.tickets[2]', (g, M) => {
    const r = familyShot(g, M, { variant: 2, step: 2, nora: { pose: 'e2_n28_aside', drawing: 3 } });
    const tk = r.a.tickets[2], bars = K.ticketBars(g, { xs: [tk.x], top: tk.y - 470 * r.cam.scale, floorY: tk.y, w: 64 * r.cam.scale });
    M.ticketSlot = pt(tk); M.bar = bars.bars[0] ? rc(bars.bars[0].rect) : null; M.aside_px_per_play_set = r1(.2 * 312 * C.SCALE.adult); M.steps_gap_set = 92;
  });
  S('11d', 'family_hand_reaches_in', 'ROW 25 cams.nora (z 2.2): C.cameraHand {from left, s 65 x z, camera: K.camera} .7 of the way from anchors.handIn to handIn.to; nora e2_n28_camera_take 0 (she sees it)', (g, M) => {
    familyShot(g, M, { cam: 'nora', variant: 1, step: 0, hand: .7, nora: { pose: 'e2_n28_camera_take', drawing: 0 } });
  });
  S('11e', 'family_hands_go_out', 'ROW 25 cams.nora: e2_n28_camera_take 1 (both hands go out), aimF = the centre given to cameraHand', (g, M) => {
    familyShot(g, M, { cam: 'nora', variant: 1, step: 0, hand: .7, handFirst: true, nora: (a) => ({ pose: 'e2_n28_camera_take', drawing: 1, aimF: { x: a.handIn.x + (a.handIn.to.x - a.handIn.x) * .7, y: a.handIn.y + (a.handIn.to.y - a.handIn.y) * .7 } }) });
  });
  S('11f', 'family_has_camera', 'ROW 25 cams.nora: e2_n28_camera_take 2 (she has it at her chest); the hand gone', (g, M) => { familyShot(g, M, { cam: 'nora', variant: 1, step: 0, nora: { pose: 'e2_n28_camera_take', drawing: 2 } }); });
  S('11g', 'family_camera_up', 'ROW 24b/25 cams.aside (z 1.6): e2_n28_camera_up 1 (up at her chin, the relieved smile), the family behind', (g, M) => { familyShot(g, M, { cam: 'aside', variant: 0, step: 0, nora: { pose: 'e2_n28_camera_up', drawing: 1 } }); });
  S('11h', 'family_camera_smile', 'ROW 25 cams.nora: e2_n28_camera_smile 1 (the eyes have stopped smiling)', (g, M) => { familyShot(g, M, { cam: 'nora', variant: 2, step: 0, nora: { pose: 'e2_n28_camera_smile', drawing: 1 } }); });
  S('11i', 'family_table_cam', 'ROW 24b cams.table (z 1.7), variant 0: the family, the table and the cake: where the crowd meets the set', (g, M) => { familyShot(g, M, { cam: 'table', variant: 0, step: 0 }); });
  S('11j', 'solo_invitation_ticket', 'ROW 24a (no set is named: a plum field): nora28 day e2_n28_aside 1; C.cameraHand holding K.invitation in place of the camera; K.ticket slipping in between', (g, M) => {
    field(g, TOK.plum); g.save(); g.strokeStyle = TOK.line; g.lineWidth = K.LW; g.beginPath(); g.moveTo(0, 950); g.lineTo(W, 950); g.stroke(); g.restore();   // a floor line: the page's own
    const A = C.SCALE.adult, n = C.figure(g, 'nora28', { x: 1180, y: 950, scale: A, facing: -1, wear: 'day', pose: 'e2_n28_aside', drawing: 1 });
    // Family's cameraHand holds any prop out (its header: camera = ANY held prop), so it carries Research's card
    const h = C.cameraHand(g, { x: 700, y: 560, s: 110, from: 'left', camera: (gg, c) => K.invitation(gg, c.x, c.y, c.w / 280) });
    const t = K.ticket(g, 930, 640, .55, { rot: Math.PI / 2 - .06 });
    M.nora = fig(n, { floor: 950 }); M.invitation = rc(h.camera); M.ticket = { w: r1(400 * .55), h: r1(200 * .55) };
  });
  S('11k', 'choir_poster_ticket', 'ROW 24a: nora28 day e2_n28_aside 3 beside K.choirPoster (s 1.6) on a plum field, a ticket bar between', (g, M) => {
    field(g, TOK.plum); g.save(); g.strokeStyle = TOK.line; g.lineWidth = K.LW; g.beginPath(); g.moveTo(0, 950); g.lineTo(W, 950); g.stroke(); g.restore();
    const p = K.choirPoster(g, 620, 470, 1.6, {}); const n = C.figure(g, 'nora28', { x: 1240, y: 950, scale: C.SCALE.adult, facing: -1, wear: 'day', pose: 'e2_n28_aside', drawing: 3 });
    K.ticketBars(g, { xs: [960], top: 120, floorY: 950, w: 64 });
    M.poster = rc(p.rect); M.nora = fig(n, { floor: 950 });
  });

  // D1: the camera's body. Three thirds of one frame (cams.nora, the strip x 330-970): the default (paper, since D1), the
  // earlier slate body (look: 'slate'), a nightDeep body
  function tri(g, M, shot) {
    const ROI = 330, names = ['default (paper)', "look: 'slate' (the earlier default)", 'nightDeep'], cols = [null, { look: 'slate' }, { colour: 'nightDeep', top: 'soft' }];
    for (let i = 0; i < 3; i++) {
      g.save(); g.beginPath(); g.rect(i * 640, 0, 640, H); g.clip(); g.translate(i * 640 - ROI, 0);
      const cam = cols[i] ? (gg, c) => K.camera(gg, c, cols[i]) : K.camera;
      shot(g, cam, {}); g.restore();
      g.save(); g.fillStyle = TOK.ink; g.fillRect(i * 640, 0, 2, H); g.restore();
    }
    M.thirds = names; M.note = 'left: K.camera as the kit draws it now (D1: paper body, slatePale top, shutter and grip, rule rim, nightDeep barrel, ink glass); middle: {look: slate}, the body before D1; right: {colour: nightDeep, top: soft} with the default lens.';
    const px = (x, y) => { const d = g.getImageData(Math.round(x), Math.round(y), 1, 1).data; return '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(); };
    return px;
  }
  function familyCam(g, camFn, o) {   // familyShot's picture with the camera drawn by camFn
    const cam = camOf('familyKitchen', 'nora'), R = room(g, 'familyKitchen', cam, { variant: 1 }), a = R.anchors;
    C.crowd(g, Object.assign({ kind: 'family', variant: 1, t: .25 }, a.group, { cake: false })); R.front();
    const st = a.steps[0], hx = a.handIn.x + (a.handIn.to.x - a.handIn.x) * .7, hy = a.handIn.y + (a.handIn.to.y - a.handIn.y) * .7;
    let h = null; if (o.hand) h = C.cameraHand(g, { x: hx, y: hy, s: 65 * cam.scale, from: 'left', camera: camFn });
    const n = C.figure(g, 'nora28', Object.assign({ x: st.x, y: st.y, scale: st.s, facing: st.facing, wear: 'day', camera: (gg, A) => camFn(gg, A) }, o.nora, o.hand ? { aimF: { x: hx, y: hy } } : null));
    return { n, h };
  }
  S('11l', 'D1_camera_in_hand_three_bodies', 'D1 cams.nora, three thirds: Family\'s cameraHand (sleeve nightDeep) holding K.camera: default (paper) | look slate | nightDeep body; nora e2_n28_camera_take 1', (g, M) => {
    let last = null; const px = tri(g, M, (gg, cam) => { last = familyCam(gg, cam, { hand: true, nora: { pose: 'e2_n28_camera_take', drawing: 1 } }); });
    M.camera_default_body_pixel = last && last.h ? px(last.h.camera.x + last.h.camera.w * .12 - 330, last.h.camera.y + last.h.camera.h * .75) : null; M.slate = TOK.slate;
  });
  S('11m', 'D1_camera_at_chest_three_bodies', 'D1 cams.nora, three thirds: nora28 day e2_n28_camera_take 2 (the camera at her slate cardigan): default (paper) | look slate | nightDeep', (g, M) => {
    tri(g, M, (gg, cam) => { familyCam(gg, cam, { nora: { pose: 'e2_n28_camera_take', drawing: 2 } }); });
  });
  S('11n', 'D1_camera_up_three_bodies', 'D1 cams.nora, three thirds: e2_n28_camera_up 1 (up at her chin): default (paper) | look slate | nightDeep', (g, M) => {
    tri(g, M, (gg, cam) => { familyCam(gg, cam, { nora: { pose: 'e2_n28_camera_up', drawing: 1 } }); });
  });

  S('11o', 'D2_crowd_group_after', 'D2 after: familyKitchen wide, variant 0, C.crowd(g, {kind: family, ...anchors.group, y: 350, h: 567, tableY: 716}): the adults against nora28 (before = 11a)', (g, M) => {
    const r = familyShot(g, M, { variant: 0, step: 0, group: { y: 350, h: 567, tableY: 716 } });
    M.D2 = { passed: { x: 409, y: 350, w: 783, h: 567, tableY: 716 }, before_adult_set_px: 572.3, after_adult_set_px: M.crowd.adult_set_px, nora_rig_height: M.nora.heightAboveFloor, nora_pixel_height: M.nora.height_set_px };
    const pb = box(gg => C.crowd(gg, Object.assign({ kind: 'family', variant: 0, t: .25 }, r.a.group, { y: 350, h: 567, tableY: 716 }, { cake: false, table: false }))); M.D2.crowd_pixel_box = rc(pb); M.D2.crowd_pixel_height_above_its_floor = pb ? r1(917 - pb.y) : null;
    const pb0 = box(gg => C.crowd(gg, Object.assign({ kind: 'family', variant: 0, t: .25 }, r.a.group, { cake: false, table: false }))); M.D2.before_crowd_pixel_box = rc(pb0); M.D2.before_crowd_pixel_height = pb0 ? r1(917 - pb0.y) : null;
  });
  // D2, the plain call exactly as the brief writes it: crowd(g, {kind: 'family', ...anchors.group}) and nothing added, then front()
  function plainFamily(g, M, group, extra) {
    const cam = camOf('familyKitchen', 'wide'), R = room(g, 'familyKitchen', cam, { variant: 0 }), a = R.anchors;
    const opts = Object.assign({ kind: 'family' }, a.group, group, extra);
    const plain = box(gg => C.crowd(gg, Object.assign({}, opts))), bare = box(gg => C.crowd(gg, Object.assign({}, opts, { table: false, cake: false })));
    const F = C.crowd(g, opts); R.front();
    const st = a.steps[0], n = C.figure(g, 'nora28', { x: st.x, y: st.y, scale: st.s, facing: st.facing, wear: 'day', pose: 'e2_n28_day', drawing: 0 });
    const nb = box(gg => C.figure(gg, 'nora28', { x: st.x, y: st.y, scale: st.s, facing: st.facing, wear: 'day', pose: 'e2_n28_day', drawing: 0 }));
    const tall = F.people.reduce((m, p) => Math.max(m, p.h || 0), 0);
    M.group_passed = rc(Object.assign({}, a.group, group)); M.tableY_passed = (group && group.tableY) || null;
    M.crowd = { adult_px: r1(F.adult), tallest_px: r1(tall), floor: r1(F.floor), tableLine: r1(F.table.y), cakeAt: pt(F.cakeAt), cakeW: r1(F.cakeW) };
    M.set = { floor: r1(R.floorY), tableTop: r1(a.tableTop.y), cake: pt(a.cake) };
    M.tableLine_minus_tableTop = r1(F.table.y - a.tableTop.y); M.cakeAt_minus_cake = d2(F.cakeAt, a.cake);
    M.nora_pixel_height = nb ? r1(st.y - nb.y) : null; M.nora_rig_height = r1(st.y - (n.top != null ? n.top : P(n.head).y));
    M.crowd_box_plain = rc(plain); M.crowd_box_no_table_no_cake = rc(bare); M.plain_draws_extra = !!(plain && bare && (plain.w !== bare.w || plain.h !== bare.h || plain.y !== bare.y));
    return { R, a, F, n, cam };
  }
  S('11p', 'D2_plain_crowd_call_now', 'D2: familyKitchen wide v0, C.crowd(g, {kind: family, ...anchors.group}) with NOTHING else passed, then front(); nora28 day at steps[0]: what the plain call gives today', (g, M) => {
    plainFamily(g, M, null, null);
  });
  S('11q', 'D2_plain_call_fixed_group_cake', 'D2 proposed: anchors.group as Sets would return it {x 409, y 350, w 783, h 567, tableY 716}, the plain call plus cake: K.cake (Research\'s documented form), then front()', (g, M) => {
    const r = plainFamily(g, M, { y: 350, h: 567, tableY: 716 }, { cake: K.cake });
    // the cake Family hands K.cake: {x, y, w} = cakeAt, tableY, cakeW; where its base lands against the set's table top
    const ck = K.cake(dry, { x: r.F.cakeAt[0], y: r.F.table.y, w: r.F.cakeW, candles: 3 });
    M.cake = { rect: rc(ck.rect), base_minus_tableTop: r1(ck.rect.y + ck.rect.h - r.a.tableTop.y), plate: ck.plate ? rc(ck.plate) : null };
  });
  // D1 as decided: K.camera's own default (paper body, slatePale top, shutter and grip, rule rim, nightDeep barrel, ink glass)
  const d1Camera = (gg, c) => K.camera(gg, c);
  S('11r', 'D1_proposed_camera_three_poses', 'D1 the default camera in the three moments, cams.nora thirds: cameraHand holding it (take 1) | at her chest (take 2) | up at her chin (camera_up 1): K.camera with no colour options', (g, M) => {
    const ROI = 330, shots = [{ hand: true, nora: { pose: 'e2_n28_camera_take', drawing: 1 } }, { nora: { pose: 'e2_n28_camera_take', drawing: 2 } }, { nora: { pose: 'e2_n28_camera_up', drawing: 1 } }];
    const got = [];
    for (let i = 0; i < 3; i++) {
      g.save(); g.beginPath(); g.rect(i * 640, 0, 640, H); g.clip(); g.translate(i * 640 - ROI, 0);
      const r = familyCam(g, d1Camera, shots[i]); got.push(r); g.restore();
      g.save(); g.fillStyle = TOK.ink; g.fillRect(i * 640, 0, 2, H); g.restore();
    }
    M.thirds = ['cameraHand (sleeve nightDeep), take 1', 'take 2, at the slate cardigan', 'camera_up 1'];
    M.camera_in_hand = got[0].h ? rc(got[0].h.camera) : null; M.camera_at_chest = got[1].n.camera ? rc(got[1].n.camera) : null; M.camera_up = got[2].n.camera ? rc(got[2].n.camera) : null;
  });
  // ================================================================== 12-13, 16: the machine's own space
  function mspace(g, M, o) {
    const cam = camOf('machineSpace', o.cam || 'wide');
    const R = room(g, 'machineSpace', cam, o.set), a = R.anchors;
    const at0 = o.at ? a[o.at] : a.machine, s = (o.s || 4.8) * cam.scale;
    const mo = Object.assign({ lw: K.LW * cam.scale }, typeof o.machine === 'function' ? o.machine(a, cam) : o.machine);
    if (o.before) o.before(g, R, cam);
    const m = o.machine === false ? null : K.machine(g, at0.x, at0.y, s, mo);
    if (o.front) R.front();
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.counterY = r1(a.counter.y != null ? a.counter.y : a.counter); M.niche = rc(a.niche);
    if (m) { const b = box(gg => K.machine(gg, at0.x, at0.y, s, mo)); M.machine = { s: r1(s), base: pt(m.base), box: rc(b), top_minus_nicheTop: b && a.niche ? r1(b.y - a.niche.y) : null, lowest_minus_counter: b ? r1(b.y1 - M.counterY) : null, tip: pt(m.tip), ticket: m.ticket ? Object.assign(pt(m.ticket), { w: r1(m.ticket.w), h: r1(m.ticket.h), rot_deg: r1((m.ticket.rot || 0) * 57.3) }) : null }; }
    return { cam, R, a, m, s };
  }
  S('12a', 'machine_turn0_rest', 'ROW 11/13 machineSpace wide: K.machine s 4.8 on anchors.machine, turn 0, arm rest, gear', (g, M) => { mspace(g, M, { machine: { turn: 0, arm: 'rest', gear: 3 } }); });
  S('12b', 'machine_turn1_offerUs', 'ROW 13/30 wide: turn 1 (facing us), arm offerUs: the held ticket as the machine draws it', (g, M) => { mspace(g, M, { machine: { turn: 1, arm: 'offerUs' } }); });
  S('12c', 'machine_turn2_hatch', 'ROW 16 wide: turn 2 (its back), hatch 1: the one square button', (g, M) => { const r = mspace(g, M, { machine: { turn: 2, hatch: 1 } }); M.button = r.m.button ? rc(r.m.button) : null; M.hatch = r.m.hatch ? rc(r.m.hatch) : null; });
  S('12d', 'machine_offer', 'ROW 29 wide: turn 0, arm offer {to: 420 px right of the base, 330 above the counter}', (g, M) => { const r = mspace(g, M, { machine: (a) => ({ turn: 0, arm: 'offer', to: { x: a.machine.x + 420, y: a.machine.y - 330 } }) }); M.ticketFree = pt(r.m.ticketFree); });
  S('12e', 'machine_tuck_front', 'ROW 29 wide: arm tuck {to: anchors.underCounter}, then front(): the hand and the ticket behind the counter\'s edge (s 4.8)', (g, M) => {
    const r = mspace(g, M, { machine: (a) => ({ turn: 0, arm: 'tuck', to: a.underCounter }), front: true }); M.underCounter = pt(r.a.underCounter); M.tip = pt(r.m.tip); M.tip_to_underCounter = d2(r.m.tip, r.a.underCounter); M.reach = r1(r.m.reach); M.shoulder = pt(r.m.shoulder);
    M.shoulder_to_underCounter = d2(r.m.shoulder, r.a.underCounter); mark(r.a.underCounter, TOK.line); mark(r.m.tip, TOK.burnt);
  });
  S('12f', 'machine_tuck_s36_front', 'ROW 29 wide: the same at s 3.6 (the size Sets placed underCounter for), then front()', (g, M) => {
    const r = mspace(g, M, { s: 3.6, machine: (a) => ({ turn: 0, arm: 'tuck', to: a.underCounter }), front: true }); M.underCounter = pt(r.a.underCounter); M.tip = pt(r.m.tip); M.tip_to_underCounter = d2(r.m.tip, r.a.underCounter); M.reach = r1(r.m.reach);
    mark(r.a.underCounter, TOK.line); mark(r.m.tip, TOK.burnt);
  });
  S('12g', 'machine_rest_front', 'ROW 29 wide: arm rest with front() called (D11: every frame of the shot or none): what front() does to the plinth\'s feet', (g, M) => { mspace(g, M, { machine: { turn: 0, arm: 'rest' }, front: true }); });
  S('12h', 'machine_aside_console', 'ROW 27 wide: the machine on anchors.aside (s 3.6, shuffle 2, squeak .5); K.karaoke s 1.5 on anchors.console (the niche), screen idle', (g, M) => {
    const r = mspace(g, M, { at: 'aside', s: 3.6, machine: { turn: 0, arm: 'rest', shuffle: 2, squeak: .5, squeakAt: 'feet' } });
    const kb = r.a.console, ks = 1.5, k = K.karaoke(g, kb.x, kb.y, ks, { t: .5, screen: 'idle' });
    const b = box(gg => K.karaoke(gg, kb.x, kb.y, ks, { t: .5, screen: 'idle' }));
    M.console = { s: ks, box: rc(b), screen: rc(k.screen), right: k.right != null ? r1(k.right.x != null ? k.right.x : k.right) : null, niche: rc(r.a.niche), top_minus_nicheTop: b ? r1(b.y - r.a.niche.y) : null, right_minus_nicheRight: b ? r1(b.x1 - (r.a.niche.x + r.a.niche.w)) : null, left_minus_nicheLeft: b ? r1(b.x - r.a.niche.x) : null, lowest_minus_counter: b ? r1(b.y1 - M.counterY) : null };
    M.gap_machine_console = M.machine.box && b ? r1(b.x - M.machine.box.x1) : null;
  });
  S('12n', 'machine_aside_console_s125', 'ROW 27 wide, the console at the size that fits the niche: K.karaoke s 1.25 on anchors.console (12h is s 1.5: its top corners and the microphone stand outside the arch)', (g, M) => {
    const r = mspace(g, M, { at: 'aside', s: 3.6, machine: { turn: 0, arm: 'rest', shuffle: 2, squeak: .5, squeakAt: 'feet' } });
    const kb = r.a.console, ks = 1.25, k = K.karaoke(g, kb.x, kb.y, ks, { t: .5, screen: 'idle' });
    const b = box(gg => K.karaoke(gg, kb.x, kb.y, ks, { t: .5, screen: 'idle' }));
    M.console = { s: ks, box: rc(b), screen: rc(k.screen), niche: rc(r.a.niche), top_minus_nicheTop: b ? r1(b.y - r.a.niche.y) : null, right_minus_nicheRight: b ? r1(b.x1 - (r.a.niche.x + r.a.niche.w)) : null };
    M.gap_machine_console = M.machine.box && b ? r1(b.x - M.machine.box.x1) : null;
  });
  S('12i', 'machine_console_beside', 'ROW 27 wide, the other staging: the machine stays on anchors.machine (s 4.8); K.karaoke s 1.3 on anchors.beside', (g, M) => {
    const r = mspace(g, M, { machine: { turn: 0, arm: 'rest' } });
    const kb = r.a.beside, ks = 1.3, k = K.karaoke(g, kb.x, kb.y, ks, { t: .5, screen: 'idle' }), b = box(gg => K.karaoke(gg, kb.x, kb.y, ks, { t: .5, screen: 'idle' }));
    M.console = { s: ks, box: rc(b), screen: rc(k.screen), right_edge_minus_frame: b ? r1(b.x1 - W) : null }; M.gap_machine_console = M.machine.box && b ? r1(b.x - M.machine.box.x1) : null;
  });
  S('12j', 'console_studyD_opening', 'ROW 28a: machineSpace wide, console s 1.5 in the niche; K.studyD(g, null, {from: karaoke().screen, open .4, bg: false}) over it: the display opening out of the screen', (g, M) => {
    const r = mspace(g, M, { at: 'aside', s: 3.6, machine: { turn: 0, arm: 'rest' } });
    const kb = r.a.console, k = K.karaoke(g, kb.x, kb.y, 1.5, { t: .5, screen: 'score' });
    const D = K.studyD(g, null, { from: k.screen, open: .4, bg: false });
    M.screen = rc(k.screen); M.panel = D.panel ? rc(D.panel) : null; M.open = D.open;
  });
  S('12k', 'studyD_open_full', 'ROW 28a the next drawing: K.studyD(g, null, {from, t: 2}) on its own cream ground (the page cuts to cream): source card D, the axis, MEAN ACCURACY (D5)', (g, M) => {
    const a = K.machineSpace.at({ x: 0, y: 0, scale: 1 }).anchors, k = K.karaoke(dry, a.console.x, a.console.y, 1.5, { screen: 'score' });
    const D = K.studyD(g, null, { from: k.screen, t: 2 }); M.panel = D.panel ? rc(D.panel) : null; M.axis = D.axis ? rc(D.axis) : null; M.source = D.source ? rc(D.source) : null;
  });
  S('12l', 'machine_casing_tap_inset', 'ROW 15a cams.machine (z 1.5): casing 1, tension .8; an inset at the frame edge: noraHand round K.phone s 3.2, thumb on del', (g, M) => {
    const r = mspace(g, M, { cam: 'machine', s: 3.4, machine: { turn: 0, arm: 'rest', casing: 1, tension: .8 } });
    // the inset: the page's own frame (no kit piece), the phone and the hand inside it
    const ix = 1500, iy = 250, iw = 360, ih = 560; g.save(); g.fillStyle = TOK.night; g.strokeStyle = TOK.line; g.lineWidth = K.LW; g.beginPath(); g.rect(ix, iy, iw, ih); g.fill(); g.stroke(); g.clip();
    const o = { x: ix + iw / 2 - 10, y: iy + ih / 2 - 20, scale: 3.2 }, b = C.noraHand(g, Object.assign({ layer: 'back' }, o)), ph = K.phone(g, b.phone.x, b.phone.y, b.phone.s, { rot: b.phone.rot, screen: 'recorder', state: 'stopped', press: 'del' });
    const f = C.noraHand(g, Object.assign({ layer: 'front', thumb: P(ph.del), press: 1 }, o)); g.restore();
    M.inset = { x: ix, y: iy, w: iw, h: ih }; M.thumb_to_del = d2(f.thumb, ph.del);
  });
  S('12m', 'hatch_button_to_lab_button', 'ROW 16-17 the cut on the push. Left: machine turn 2, hatch 1, s 9, its button in the middle. Right: K.labButton s 1.6 on cream (Study B). Are they one button?', (g, M) => {
    field(g, TOK.forest); const m0 = K.machine(dry, 480, 900, 9, { turn: 2, hatch: 1 }), by = m0.button ? m0.button.y : 600;
    g.save(); g.beginPath(); g.rect(0, 0, 960, H); g.clip(); const m = K.machine(g, 480 - ((m0.button ? m0.button.x : 480) - 480), 900 + 560 - by, 9, { turn: 2, hatch: 1 }); g.restore();
    g.fillStyle = TOK.cream; g.fillRect(960, 0, 960, H); const b = K.labButton(g, 1440, 640, 1.6, {});
    M.hatchButton = m.button ? rc(m.button) : null; M.labButton = { top: pt(b.top), w: r1(b.w), h: r1(b.h) };
    const px = (x, y) => { const d = g.getImageData(Math.round(x), Math.round(y), 1, 1).data; return '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(); };
    if (m.button) M.hatchButton_colour = px(m.button.x + (m.button.w ? 0 : 0), m.button.y); M.labButton_cap_colour = px(b.top.x, b.top.y + 12);
  });

  S('13a', 'ticket_large_on_machine', 'ROW 14/30 machineSpace wide: turn 1, arm offerUs; K.ticket drawn by the page on machine().ticket (same centre, rot, width): RELIEF', (g, M) => {
    const r = mspace(g, M, { machine: { turn: 1, arm: 'offerUs' } }), t = r.m.ticket, s = t.w / 400;
    const tk = K.ticket(g, t.x, t.y, s, { rot: t.rot, text: 'RELIEF' });
    M.ticketOnMachine = { x: r1(t.x), y: r1(t.y), w: r1(t.w), h: r1(t.h), s: r1(s * 1000) / 1000, RELIEF_px: r1(60 * s), small_words_px: r1(22 * s) };
  });
  S('13b', 'ticket_large_cam_machine', 'ROW 14 cams.machine (z 1.5): the same; machine s 4.8 x 1.5: how large RELIEF gets when the camera pushes', (g, M) => {
    const r = mspace(g, M, { cam: 'machine', machine: { turn: 1, arm: 'offerUs' } }), t = r.m.ticket, s = t.w / 400;
    K.ticket(g, t.x, t.y, s, { rot: t.rot, text: 'RELIEF', lw: K.LW * r.cam.scale });
    M.ticketOnMachine = { x: r1(t.x), y: r1(t.y), w: r1(t.w), h: r1(t.h), s: r1(s * 1000) / 1000, RELIEF_px: r1(60 * s), small_words_px: r1(22 * s) };
  });
  S('13c', 'ticket_at_us', 'ROW 14 wide: the ticket slid towards us to anchors.us {960, 1010}, face up, K.ticket s 1.6 (no front())', (g, M) => {
    const r = mspace(g, M, { machine: { turn: 1, arm: 'rest' } }), u = r.a.us, tk = K.ticket(g, u.x, u.y, 1.6, { text: 'RELIEF' });
    M.us = pt(u); M.ticketRect = { x: r1(u.x - 320), y: r1(u.y - 160), w: 640, h: 320 }; M.bottom_minus_frame = r1(u.y + 160 - H); M.captionBand = { x0: 480, x1: 1440, y0: 960, y1: 1026 };
  });
  S('13d', 'ticket_large_alone', 'ROW 14 hold: K.ticket s 3.6 on forest (a plain field): RELIEF, ONE ADMISSION, NO. 002', (g, M) => {
    room(g, 'machineSpace', camOf('machineSpace', 'wide'), { niche: false }); const tk = K.ticket(g, 960, 470, 3.6, { text: 'RELIEF' }); M.print = tk.print ? rc(tl(tk.print)) : null;
  });
  S('13e', 'ticket_back_choir', 'ROW 23b: K.ticket s 3.6 {flip 1, photo: K.photoFrame(.., {photo: C.crowd})}: the choir photograph, a gap in the second row', (g, M) => {
    room(g, 'machineSpace', camOf('machineSpace', 'wide'), { niche: false });
    let gap = null, inner = null;
    const tk = K.ticket(g, 960, 470, 3.6, { flip: 1, photo: (gg, r) => { const f = K.photoFrame(gg, r, { photo: (g3, q) => { const c = C.crowd(g3, q); gap = c.gap; inner = q; return c; } }); return f; } });
    M.photo = tk.photo ? rc(tk.photo) : null; M.gap_ticket_units = rc(gap); M.inner_ticket_units = rc(inner); M.gap_px = gap ? { w: r1(gap.w * 3.6), h: r1(gap.h * 3.6) } : null;
  });
  S('13f', 'ticket_back_half_flip', 'ROW 23b: the same ticket at flip .5 (edge on) and, right, at flip 1 with s 1.5 (Family: the gap wants s 1.5 or more)', (g, M) => {
    room(g, 'machineSpace', camOf('machineSpace', 'wide'), { niche: false });
    const ph = (gg, r) => K.photoFrame(gg, r, { photo: (g3, q) => C.crowd(g3, q) });
    K.ticket(g, 560, 470, 2.2, { flip: .35, photo: ph }); K.ticket(g, 1400, 470, 1.5, { flip: 1, photo: ph });
  });

  // ================================================================== 14: row 26, three rooms behind the same bars
  const BARS = { xs: [85, 335, 585, 835, 1085, 1335, 1585, 1835], top: 60, w: 64 };
  function row26(g, M, set, o) {
    const cam = camOf(set, 'row26');
    const R = room(g, set, cam, o.set), a = R.anchors, mk = a.marks.row26;
    if (o.back) o.back(g, R, cam);
    R.front();                                             // D11: the bars after any front()
    if (o.after) o.after(g, R, cam);
    const no = Object.assign({ x: mk.x, y: mk.y, scale: mk.s, facing: mk.facing }, o.nora);
    const n = C.figure(g, o.who || 'nora28', no);
    const B = K.ticketBars(g, { xs: BARS.xs, top: BARS.top, floorY: R.floorY, w: BARS.w, lw: K.LW * cam.scale });
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.floorY_set = K[set].floorY; M.floorY_page = r1(R.floorY); M.mark = { x: r1(mk.x), y: r1(mk.y), s: r1(mk.s), h: r1(mk.h) };
    M.bars = B.bars.map(b => (b ? { x: r1(b.x), top: r1(b.top), floor: r1(b.floor) } : null)); M.barTop = BARS.top; M.barXs = BARS.xs;
    M.nora = fig(n, { floor: mk.y }); const nb = box(gg => C.figure(gg, o.who || 'nora28', no)); M.nora.box = rc(nb); M.nora.height_page = nb ? r1(mk.y - nb.y) : null; M.nora.foot_minus_barFoot = r1(mk.y - R.floorY);
    M.nora.gapLeft = nb ? r1(nb.x - (BARS.xs[4] + BARS.w / 2)) : null; M.nora.gapRight = nb ? r1((BARS.xs[5] - BARS.w / 2) - nb.x1) : null;
    return { cam, R, a, n };
  }
  S('14a', 'row26_classroom', 'ROW 26 classroom at cams.row26: the laughing class (classSitter laugh 1); nora28 day on marks.row26 (h 568: sized for the adult); K.ticketBars {xs, top 60, floorY}', (g, M) => {
    row26(g, M, 'classroom', { set: { sitter: C.classSitter({ laugh: 1, t: .3, each: (d, id) => (id === 'boy' ? { drawing: 3 } : null) }) }, nora: { wear: 'day', pose: 'e2_n28_camera_smile', drawing: 2 } });
  });
  S('14b', 'row26_family_kitchen', 'ROW 26 familyKitchen at cams.row26: crowd family variant 2, front(), cake; nora28 day on marks.row26; the same bars', (g, M) => {
    row26(g, M, 'familyKitchen', { set: { variant: 2 }, back: (gg, R) => { M.F = C.crowd(gg, Object.assign({ kind: 'family', variant: 2, t: .25 }, R.anchors.group, { cake: false })); },
      after: (gg, R, cam) => { K.cake(gg, R.anchors.cake.x, R.anchors.cake.y, M.F.cakeW / 300, { variant: 2, lw: K.LW * cam.scale }); delete M.F; }, nora: { wear: 'day', pose: 'e2_n28_camera_smile', drawing: 2 } });
  });
  S('14c', 'row26_bedroom', 'ROW 26 bedroom at cams.row26: the empty bedroom (phone on its stand, no machine); nora28 day on marks.row26; the same bars', (g, M) => {
    row26(g, M, 'bedroom', { set: { t: .5, phoneOpts: { screen: 'recorder', state: 'stopped' } }, nora: { wear: 'day', pose: 'e2_n28_camera_smile', drawing: 2 } });
  });
  S('14g', 'row26_bedroom_nora28_at_home', 'ROW 26 bedroom, the other reading: nora28 as she is at home tonight (e2_n28_stand 0, no wear passed) on marks.row26; the same bars', (g, M) => {
    row26(g, M, 'bedroom', { set: { t: .5, phoneOpts: { screen: 'recorder', state: 'stopped' } }, nora: { pose: 'e2_n28_stand', drawing: 0 } });
  });
  S('14d', 'row26_classroom_nora12', 'ROW 26 classroom, the other reading: nora12 (e2_n12_freeze 2) on the same mark: the child against bars sized for the adult', (g, M) => {
    row26(g, M, 'classroom', { who: 'nora12', set: { sitter: C.classSitter({ laugh: 1, t: .3, each: (d, id) => (id === 'boy' ? { drawing: 3 } : null) }) }, nora: { pose: 'e2_n12_freeze', drawing: 2 } });
  });
  S('14e', 'row25_bars_family_wide', 'ROW 25 the pull out, familyKitchen wide: nora28 e2_n28_camera_smile 2 on steps[3] (= marks.aside); bars on anchors.tickets[0..3] and on across the room at the same 92 px', (g, M) => {
    const r = familyShot(g, M, { variant: 1, step: 3, nora: { pose: 'e2_n28_camera_smile', drawing: 2 } });
    const t0 = r.a.tickets[0].x, xs = []; for (let i = -12; i < 4; i++) xs.push(t0 + i * 92 * r.cam.scale);
    const B = K.ticketBars(g, { xs, top: 60, floorY: r.R.floorY, w: 64 }); M.barXs = xs.map(r1); M.tickets_set = r.a.tickets.map(t => r1(t.x)); M.noraX = r1(r.a.steps[3].x); M.barW = 64; M.gap_between_bars = 92 - 64;
    M.lastBar_right_edge = r1(r.a.tickets[3].x + 32); M.nora_left_edge = M.nora.box ? M.nora.box.x : null; M.nora_overlaps_last_bar_px = M.nora.box ? r1(r.a.tickets[3].x + 32 - M.nora.box.x) : null;
  });
  S('14f', 'row25_bars_family_wide_w40', 'ROW 25 the same with bars 40 wide: do four tickets 92 px apart read as four?', (g, M) => {
    const r = familyShot(g, M, { variant: 1, step: 3, nora: { pose: 'e2_n28_camera_smile', drawing: 2 } });
    const xs = r.a.tickets.map(t => t.x), B = K.ticketBars(g, { xs, top: 60, floorY: r.R.floorY, w: 40 }); M.nora_overlaps_last_bar_px = M.nora.box ? r1(r.a.tickets[3].x + 20 - M.nora.box.x) : null;
  });

  // ================================================================== 15: tape, books, the envelope
  S('15a', 'tape_to_desk_book', 'ROW 8 bedroom cams.behind: desks all; K.tape along the floor from her chair back to the boy\'s desk (slot 0); K.books {n 1, lay stand} on its top; nora28 e2_n28_chair', (g, M) => {
    const cam = camOf('bedroom', 'behind'), R = room(g, 'bedroom', cam, { t: .5, desks: true, phoneOpts: { screen: 'recorder', state: 'stopped' } }), a = R.anchors, d = a.deskSlots[0], k = cam.scale;
    const n = C.figure(g, 'nora28', { seat: a.chair, scale: a.chair.s, pose: 'e2_n28_chair', drawing: 0 });
    R.front();
    const fy = R.floorY - 14 * k, path = [{ x: a.chair.x + 40 * k, y: fy }, { x: a.chair.x - 150 * k, y: fy + 26 * k }, { x: d.top.x + 230 * k, y: fy + 4 * k }, { x: d.top.x + 120 * k, y: fy - 4 * k }];
    const tp = K.tape(g, { path, u: .85, w: 18 * k * .5, r: 78 * k * .5, lw: K.LW * k });
    const bs = .74 * k / 3.2, bk = K.books(g, d.top.x - 30 * k, d.top.y, bs, { n: 1, lay: 'stand', lw: K.LW * k });
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: k }; M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.book = { s: r1(bs * 100) / 100, first: rc(bk.first), spine_px: r1(92 * bs), type_px: r1(30 * bs) }; M.tapeHead = pt(tp.head); M.spool = tp.spool ? { x: r1(tp.spool.x), y: r1(tp.spool.y), r: r1(tp.spool.r) } : null;
    M.book_base_minus_deskTop = bk.first ? r1(bk.first.y + bk.first.h - d.top.y) : null;
  });
  S('15b', 'desk_close_books', 'ROW 8/12a bedroom cams.desk (z 3.2): desks 1; K.books {n 2, u .55, lay flat} at s .74 (22 px type) on anchors.desks[0].top: ADLER sliding in beside FREUD', (g, M) => {
    const cam = camOf('bedroom', 'desk'), R = room(g, 'bedroom', cam, { t: .5, desks: 1 }), a = R.anchors, d = a.desks[0];
    R.front();
    const bk = K.books(g, d.top.x - d.top.w * .05, d.top.y, .74, { n: 2, u: .55, lay: 'flat', lw: K.LW * cam.scale });
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.first = rc(bk.first); M.second = rc(bk.second); M.secondNow = rc(bk.secondNow);
    M.first_w_over_deskTop_w = bk.first ? r1(bk.first.w / d.top.w * 100) / 100 : null; M.base_minus_deskTop = bk.first ? r1(bk.first.y + bk.first.h - d.top.y) : null; M.right_edge = bk.right != null ? r1(bk.right.x != null ? bk.right.x : bk.right) : null;
  });
  S('15c', 'desk_close_books_stand', 'ROW 8 "a book stands on the desk": bedroom cams.desk: K.books {n 2, u 1, lay stand} at s .74 on the desk top', (g, M) => {
    const cam = camOf('bedroom', 'desk'), R = room(g, 'bedroom', cam, { t: .5, desks: 1 }), a = R.anchors, d = a.desks[0];
    R.front();
    const bk = K.books(g, d.top.x, d.top.y, .74, { n: 2, u: 1, lay: 'stand', lw: K.LW * cam.scale });
    M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.first = rc(bk.first); M.second = rc(bk.second); M.top = bk.top != null ? r1(bk.top.y != null ? bk.top.y : bk.top) : null;
    M.both_w = bk.first && bk.second ? r1(bk.second.x + bk.second.w - bk.first.x) : null; M.base_minus_deskTop = bk.first ? r1(bk.first.y + bk.first.h - d.top.y) : null;
  });
  S('15d', 'desk_on_moss_books', 'ROW 8 "a close shot of the desk and the book, on moss": K.desk s 3 on a moss field; K.books {n 1, lay flat, s .74} on desk().top', (g, M) => {
    field(g, TOK.moss); const d = K.desk(g, 700, 1000, 3, { lw: K.LW * 1.6 }); const bk = K.books(g, d.top.x - 20, d.top.y, .74, { n: 1, lay: 'flat' });
    M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.first = rc(bk.first); M.first_w_over_deskTop_w = bk.first ? r1(bk.first.w / d.top.w * 100) / 100 : null;
  });
  S('15i', 'desk_z2_books_stand', 'ROW 8/12a a wider desk shot that holds two standing books: bedroom at {px 400, py 640, z 2} (cams.desk is z 3.2), desks 1; K.books {n 2, u 1, lay stand} at s .74 (22 px type)', (g, M) => {
    const cam = camOf('bedroom', { px: 400, py: 640, z: 2 }), R = room(g, 'bedroom', cam, { t: .5, desks: 1 }), a = R.anchors, d = a.desks[0];
    R.front();
    const bk = K.books(g, d.top.x + d.top.w * .2, d.top.y, .74, { n: 2, u: 1, lay: 'stand', lw: K.LW * cam.scale });
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: cam.scale }; M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.first = rc(bk.first); M.second = rc(bk.second);
    M.top = bk.first ? r1(bk.first.y) : null; M.both_w = bk.first && bk.second ? r1(bk.second.x + bk.second.w - bk.first.x) : null; M.deskHeight_px = r1(R.floorY - d.top.y);
  });
  S('15j', 'desk_s2_on_moss_book_stands', 'ROW 8 "a close shot of the desk and the book, on moss": K.desk s 2 on a moss field, K.books {n 1, lay stand, s .74} on desk().top: the largest desk that keeps the standing book in frame', (g, M) => {
    field(g, TOK.moss); const d = K.desk(g, 820, 1010, 2, { lw: K.LW * 1.4 }); const bk = K.books(g, d.top.x + d.top.w * .3, d.top.y, .74, { n: 1, lay: 'stand' });
    M.deskTop = { x: r1(d.top.x), y: r1(d.top.y), w: r1(d.top.w) }; M.first = rc(bk.first); M.top = bk.first ? r1(bk.first.y) : null;
  });
  S('15k', 'take_drop_classroom_ink_line', 'ROW 12b cams.row2: K.takeDrop with {ink: TOK.ink}: the box and the envelope in the classroom\'s own ink line (15f is the default cream line, made for the night rooms)', (g, M) => {
    const r = classShot(g, M, { cam: 'row2', nora: false }), d = r.a.boy;
    const from = { x: d.topFront.x + 100, y: d.top.y - 70 }, bx = d.topFront.x + 270, by = r.R.floorY;
    const T = K.takeDrop(g, bx, by, .8, { t: 0, from, figure: 'lato', ink: TOK.ink, lw: K.LW * r.cam.scale }); M.landed = T.landed;
  });
  S('15e', 'envelope_boy_desk', 'ROW 12b classroom cams.row2 (z 2): the boy at his desk; K.envelope s .55, NO figure passed (D4: the default must be the Lato 1), just past the far edge of his lid; K.latchBox s .8 open on the floor ahead', (g, M) => {
    const r = classShot(g, M, { cam: 'row2', nora: false }), d = r.a.boy, k = r.cam.scale;
    const ex = d.topFront.x + 100, ey = d.top.y - 70, bx = d.topFront.x + 270, by = r.R.floorY;
    K.latchBox(g, bx, by, .8, { open: 1, layer: 'back', lw: K.LW * k }); const box1 = K.latchBox(g, bx, by, .8, { open: 1, layer: 'front', lw: K.LW * k });
    const e = K.envelope(g, ex, ey, .55, { rot: -.08, lw: K.LW * k });
    const i = C.classKid(dry, 'boy', { desk: d, look: 1, drawing: 0 });
    M.envelope = rc(e.rect); M.words = e.words ? rc(e.words) : null; M.type_px = r1(44 * .55); M.boyHandF = pt(i.handF); M.boyHandB = pt(i.handB); M.boyHand_to_envelopeEdge_dx = e.rect ? r1(e.rect.x - Math.max(P(i.handF).x, P(i.handB).x)) : null; M.box = rc(box1.rect); M.box_base_minus_floor = box1.rect ? r1(box1.rect.y + box1.rect.h - r.R.floorY) : null;
    M.deskTopFront = pt(d.topFront);
  });
  S('15f', 'take_drop_classroom', 'ROW 12b cams.row2: K.takeDrop(g, box x, floor, s .8, {t .35, from: the envelope\'s place, figure: lato}): the envelope falling into the box', (g, M) => {
    const r = classShot(g, M, { cam: 'row2', nora: false }), d = r.a.boy;
    const from = { x: d.topFront.x + 100, y: d.top.y - 70 }, bx = d.topFront.x + 270, by = r.R.floorY;
    const T = K.takeDrop(g, bx, by, .8, { t: .35, from, figure: 'lato', lw: K.LW * r.cam.scale });
    M.box = rc(T.box && T.box.rect ? T.box.rect : T.box); M.envelope = T.envelope ? rc(T.envelope.rect || T.envelope) : null; M.landed = T.landed; M.envScale = .78; M.TAKE1_px = r1(44 * .8 * .78);
  });
  S('15h', 'take_drop_latched', 'ROW 12b cams.row2: K.takeDrop at t 1.7: the lid down, the latch shut', (g, M) => {
    const r = classShot(g, M, { cam: 'row2', nora: false }), d = r.a.boy;
    const T = K.takeDrop(g, d.topFront.x + 270, r.R.floorY, .8, { t: 1.7, from: { x: d.topFront.x + 100, y: d.top.y - 70 }, figure: 'lato', lw: K.LW * r.cam.scale }); M.shut = T.shut; M.latched = T.latched;
  });
  S('15g', 'take_drop_by_bed', 'ROW 12b the other staging (Sets\' cams.desk is tagged rows 8, 12): bedroom cams.behind, desks 1: the envelope past the desk\'s reach, K.takeDrop into a box on the floor by her chair', (g, M) => {
    const cam = camOf('bedroom', 'behind'), R = room(g, 'bedroom', cam, { t: .5, desks: 1, phoneOpts: { screen: 'recorder', state: 'deleted' } }), a = R.anchors, d = a.desks[0], k = cam.scale;
    const n = C.figure(g, 'nora28', { seat: a.chair, scale: a.chair.s, pose: 'e2_n28_chair_low', drawing: 0, phone: false });
    R.front();
    const from = { x: d.topFront.x + 60 * k, y: d.top.y - 40 * k }, T = K.takeDrop(g, d.topFront.x + 130 * k, R.floorY + 10 * k, .62, { t: 0, from, lw: K.LW * k });
    M.cam = { x: r1(cam.x), y: r1(cam.y), scale: k }; M.envelope = T.envelope ? rc(T.envelope.rect || T.envelope) : null; M.TAKE1_px = r1(44 * .62 * .78); M.box = rc(T.box && T.box.rect ? T.box.rect : T.box);
  });

  // ================================================================== 16: the six notes, the paper waveform
  const NOTES = { x: 187, y: 600, s: 2.2 };   // the widest that keeps the line and the seventh slot inside title safe (96 px): the figure is 754 units wide, slot included
  function notes(g, M, o) {
    const cam = camOf('machineSpace', 'wide'); room(g, 'machineSpace', cam, { niche: false });
    const N = K.sixNotes(g, NOTES.x, NOTES.y, NOTES.s, o);
    M.line = N.line ? { a: pt(N.line.a), b: pt(N.line.b) } : null; M.marks = N.marks.map(pt); M.slot = rc(N.slot); M.dot = N.dot ? pt(N.dot) : null; M.w = r1(N.w); M.h = r1(N.h); M.counterY = 770; M.lowest_mark_y = r1(Math.max.apply(null, N.marks.map(m => m.y)));
    return N;
  }
  S('16a', 'six_notes_dot_default', 'ROW 13 machineSpace {niche: false}: K.sixNotes s 2.2, u 2.4, NO dotColour passed: the dot\'s default colour (D3: it must be line, not rec)', (g, M) => {
    const N = notes(g, M, { u: 2.4 });
    const d = N.dot, px = g.getImageData(Math.round(d.x), Math.round(d.y), 1, 1).data; M.dot_pixel = '#' + [px[0], px[1], px[2]].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(); M.rec = TOK.rec; M.line_colour = TOK.line;
  });
  S('16b', 'six_notes_dot_line_slot', 'ROW 13 hold: K.sixNotes {u 6, dotColour: line}: the dot waiting in the empty seventh place', (g, M) => { notes(g, M, { u: 6, dotColour: 'line' }); });
  S('16c', 'six_notes_stamp', 'ROW 23a: K.sixNotes {u 5, dotColour: line, stamp 1, seal 1}: the seal comes down on "me" and cuts the figure off', (g, M) => { const N = notes(g, M, { u: 5, dotColour: 'line', stamp: 1, seal: 1 }); M.die = N.die ? pt(N.die) : null; M.me = N.me ? pt(N.me) : null; });
  S('16d', 'wave_paper_bus', 'ROW 6: K.wavePaper s 2.2 on a night field, scroll 330, bus .5: the tiny bus on the first peak', (g, M) => {
    field(g, TOK.night); const w = K.wavePaper(g, 0, 540, 2.2, { scroll: 330, w: W / 2.2, bus: .5, drawn: 1 }); M.rect = w.rect ? rc(tl(w.rect)) : null; M.bus = w.bus ? pt(w.bus) : null; M.h = r1(w.h);
  });
  S('16e', 'wave_paper_fan_flat', 'ROW 6: K.wavePaper s 2.2, scroll 860, fan 1, t .5: the fan peak, then the flat stretch where the laugh should be', (g, M) => {
    field(g, TOK.night); const w = K.wavePaper(g, 0, 540, 2.2, { scroll: 860, w: W / 2.2, fan: 1, t: .5, drawn: 1 }); M.flat = w.flat ? { a: pt(w.flat.a), b: pt(w.flat.b), w: r1(w.flat.w) } : null; M.fan = w.fan ? { x: r1(w.fan.x), y: r1(w.fan.y), r: r1(w.fan.r) } : null;
  });
  S('16f', 'wave_paper_into_machine', 'ROW 11 machineSpace wide: machine s 4.2 {feed .3, gear, print .6}; K.wavePaper hung above it (rot 90), its lower end brought to machine().feedTop', (g, M) => {
    const r = mspace(g, M, { s: 4.2, machine: { turn: 0, arm: 'rest', feed: .3, gear: 4, print: .6 } }), m = r.m;
    // the strip above the machine's own paper: the paper the machine draws is 23 x s wide (kit/machine.js header, S32);
    // the strip's 150-unit height is scaled to it
    M.feed = pt(m.feed); M.feedTop = pt(m.feedTop);
    const ws = 23 * r.s / 150, len = m.feedTop.y + 40;
    const wp = K.wavePaper(g, m.feedTop.x, m.feedTop.y - len, ws, { rot: Math.PI / 2, w: len / ws, scroll: 1250 - len / ws, drawn: 1 });
    M.strip = { s: r1(ws * 100) / 100, right: pt(wp.right), right_minus_feedTop: d2(wp.right, m.feedTop) };
  });

  // ================================================================== 17: the final take
  function takeShot(g, M, o) {
    const set = Object.assign({ phone: 'pillow', phoneOpts: Object.assign({ screen: 'message', dot: 1, compose: 'recording', t: .5 }, o.phoneOpts) }, o.set);
    // S34: the set draws the phone and returns its own anchors (send, recDot, ...) at anchors.phone (and anchors.pillowPhone)
    const r = bedroomShot(g, M, { cam: o.cam || 'bed', pose: o.pose, d: o.d, seat: 'bed', set, machine: o.machine,
      nora: (R) => { const Q = R.anchors.phone; return Object.assign({}, o.nora, o.aim && Q && Q[o.aim] ? { aimF: P(Q[o.aim]) } : null); } });
    const PH = r.a.phone;
    M.pillowPhone = { centre: pt(r.a.pillowPhone), s: r1(r.a.pillowPhone.s), rot_deg: r1(r.a.pillowPhone.rot * 57.3) };
    if (PH) { M.phoneAnchors = Object.keys(PH).filter(k => PH[k] && typeof PH[k] === 'object' && PH[k].x != null).join(' '); if (o.aim) { M.aim = o.aim; M.aimPoint = pt(PH[o.aim]); const hf = d2(r.n.handF, PH[o.aim]), hb = d2(r.n.handB, PH[o.aim]); M.nearHand_to_aim = hf && hb ? (hf.d < hb.d ? Object.assign({ hand: 'F' }, hf) : Object.assign({ hand: 'B' }, hb)) : null; mark(PH[o.aim], TOK.line); mark(r.n.handF, TOK.burnt); mark(r.n.handB, TOK.slatePale); } }
    M.bedSeat = pt(r.a.bedSeat);
    return r;
  }
  const RISE = { arm: 'rise' }, OFFER = c => ({ arm: 'wait', to: at(c, 1340, 520) });
  S('17a', 'take_master_bed_sit', 'ROW 35-36 the master, wide: bedroom {phone: pillow}; nora28 e2_n28_bed_sit 1 on anchors.bedSeat; machine arm rise', (g, M) => { takeShot(g, M, { cam: 'wide', pose: 'e2_n28_bed_sit', d: 1, machine: RISE }); });
  S('17b', 'take_bed_sing', 'TAKE cams.bed (z 1.9): e2_n28_bed_sing 1, sing 3 ("car"); machine arm rise', (g, M) => { takeShot(g, M, { pose: 'e2_n28_bed_sing', d: 1, nora: { sing: 3 }, machine: RISE }); });
  S('17c', 'take_bed_flinch_offer', 'TAKE me: e2_n28_bed_flinch 0, sing 5 (her eyes flick; she does not stop); machine arm wait {to: master {1340, 520}}: it offers RELIEF', (g, M) => {
    const r = takeShot(g, M, { pose: 'e2_n28_bed_flinch', d: 0, nora: { sing: 5 }, machine: OFFER(camOf('bedroom', 'bed')) }); M.ticketFree = pt(r.m.ticketFree); M.ticket = r.m.ticket ? { w: r1(r.m.ticket.w), h: r1(r.m.ticket.h) } : null;
    M.ticketFree_to_pillowPhone = d2(r.m.ticketFree, r.a.pillowPhone);
  });
  S('17d', 'take_bed_tap_send', 'TAKE send: e2_n28_bed_tap 1 (pressed), aimF = anchors.phone.send of the phone on the pillow; machine arm wait', (g, M) => { takeShot(g, M, { pose: 'e2_n28_bed_tap', d: 1, aim: 'send', phoneOpts: { compose: 'stopped', press: 'send' }, machine: OFFER(camOf('bedroom', 'bed')) }); });
  S('17e', 'take_bed_stay_ticket', 'TAKE ticket: e2_n28_bed_stay 2 (she stays); the arm waits with its ticket; phone reply sent', (g, M) => { takeShot(g, M, { pose: 'e2_n28_bed_stay', d: 2, phoneOpts: { compose: 'idle', reply: 'sent', dot: 0 }, machine: OFFER(camOf('bedroom', 'bed')) }); });
  S('17f', 'take_master_ticket_hold', 'TAKE ticket, the master wide: the same hold: is the offered ticket seen at all in the wide?', (g, M) => { takeShot(g, M, { cam: 'wide', pose: 'e2_n28_bed_stay', d: 2, phoneOpts: { compose: 'idle', reply: 'sent', dot: 0 }, machine: OFFER(camOf('bedroom', 'wide')) }); });
  S('17g', 'take_fetch_phone', 'ROW 35 wide: e2_n28_fetch 0 at marks.up, aimF = anchors.standPhone; bedroom {phone: false}', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'wide', pose: 'e2_n28_fetch', d: 0, set: { phone: false }, nora: (R) => ({ x: R.anchors.marks.up.x, y: R.anchors.marks.up.y, scale: R.anchors.marks.up.s, aimF: R.anchors.standPhone, phoneOpts: { screen: 'message', dot: 0 } }) });
    M.standPhone = pt(r.a.standPhone); M.herPhone = r.n.phone ? pt(r.n.phone) : null; M.herPhone_minus_standPhone = r.n.phone ? d2(r.n.phone, r.a.standPhone) : null; M.handF_to_standPhone = d2(r.n.handF, r.a.standPhone); M.handB_to_standPhone = d2(r.n.handB, r.a.standPhone);
  });
  S('17h', 'take_place_on_pillow', 'ROW 35 wide: e2_n28_bed_place 0 at marks.byBed (facing -1), aimF = anchors.pillowPhone; bedroom {phone: false}', (g, M) => {
    const r = bedroomShot(g, M, { cam: 'wide', pose: 'e2_n28_bed_place', d: 0, set: { phone: false }, nora: (R) => ({ x: R.anchors.marks.byBed.x, y: R.anchors.marks.byBed.y, scale: R.anchors.marks.byBed.s, facing: -1, aimF: R.anchors.pillowPhone, phoneOpts: { screen: 'message', dot: 0 } }) });
    M.pillowPhone = pt(r.a.pillowPhone); M.herPhone = r.n.phone ? Object.assign(pt(r.n.phone), { rot_deg: r1((r.n.phone.rot || 0) * 57.3) }) : null; M.herPhone_minus_pillowPhone = r.n.phone ? d2(r.n.phone, r.a.pillowPhone) : null;
  });
  S('17i', 'take_close_thumb_send', 'TAKE send, close: K.phone s 10 lying as on the pillow (rot -.3), message screen; noraHand {hold: false}: the thumb alone over send, press 1', (g, M) => {
    field(g, TOK.nightLit); const x = 960, y = 560, s = 9, rot = -.3;
    const ph = K.phone(g, x, y, s, { rot, screen: 'message', dot: 1, compose: 'stopped', press: 'send' });
    const f = C.noraHand(g, { layer: 'front', x, y, scale: s, rot, hold: false, thumb: P(ph.send), press: 1 });
    M.send = pt(ph.send); M.thumb = pt(f.thumb); M.thumb_to_send = d2(f.thumb, ph.send); mark(ph.send, TOK.line); mark(f.thumb, TOK.burnt);
  });
  S('17j', 'take_chair_shake', 'ROW 36 cams.nora: e2_n28_chair_shake 0 ("her hand, shaking"), phone still on its stand; machine arm rise', (g, M) => {
    bedroomShot(g, M, { cam: 'nora', pose: 'e2_n28_chair_shake', d: 0, set: { phoneOpts: { screen: 'message', dot: 1 } }, machine: RISE });
  });

  // ================================================================== the pages
  const cv = document.getElementById('c'), G = cv.getContext('2d');
  const find = name => SCENES.find(s => s.id === name || s.name === name || s.n === name);
  function drawScene(sc, g, withMarks) {
    const M = { scene: sc.id, what: sc.what }; MARKS = [];
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
    try { sc.draw(g, M); } catch (e) { M.ERROR = String(e && e.stack || e).slice(0, 600); console.error(sc.id, e); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = TOK.ink; g.font = '700 30px Lato, Arial'; g.fillText('ERROR ' + sc.id + ': ' + String(e && e.message || e).slice(0, 110), 40, 80); }
    g.restore();
    if (withMarks) drawMarks(g);
    return M;
  }

  // ---- the contact sheet: every scene, drawn at 1920 x 1080 and placed 496 px wide with its name
  function sheet(part, parts, colsQ) {
    parts = parts || 1; const cols = colsQ || (part ? 5 : 8), cw = Math.floor((2560 - 40 - (cols - 1) * 12) / cols), ch = Math.round(cw * 9 / 16), gx = 12, lab = cols > 5 ? 26 : 46, top = 84;
    const per = Math.ceil(SCENES.length / parts / cols) * cols, list = part ? SCENES.slice((part - 1) * per, part * per) : SCENES;
    const rows = Math.ceil(list.length / cols); cv.width = 2560; cv.height = top + rows * (ch + lab) + 16;
    G.fillStyle = TOK.paper; G.fillRect(0, 0, cv.width, cv.height);
    G.fillStyle = TOK.ink; G.font = '900 30px Lato, Arial'; G.fillText('EP02 CROSS-KIT SCENES' + (part ? ' ' + part + '/' + parts : '') + ': every piece is the kits\' own, on the sets\' anchors and cams', 20, 44);
    G.font = '400 17px Lato, Arial'; G.fillStyle = TOK.soft; G.fillText('each frame is 1920 x 1080 shown ' + cw + ' px wide' + (cw > 470 ? ' (about the film at 480 px)' : '') + '. kit/sheets/all/scenes.html?scene=<name>. "overlay" and "checked" frames are staging aids, not shots.', 20, 70);
    const oc = document.createElement('canvas'); oc.width = W; oc.height = H; const og = oc.getContext('2d', { willReadFrequently: true });
    const all = {};
    list.forEach((sc, i) => {
      const x = 20 + (i % cols) * (cw + gx), y = top + Math.floor(i / cols) * (ch + lab);
      all[sc.id] = drawScene(sc, og, false);
      G.imageSmoothingQuality = 'high'; G.drawImage(oc, x, y, cw, ch);
      G.strokeStyle = TOK.ink; G.lineWidth = 1; G.strokeRect(x + .5, y + .5, cw - 1, ch - 1);
      G.fillStyle = TOK.ink; G.font = '700 ' + (cols > 5 ? 15 : 17) + 'px Lato, Arial'; G.fillText(sc.id, x + 2, y + ch + (cols > 5 ? 17 : 19));
      if (cols <= 5) { G.fillStyle = TOK.soft; G.font = '400 13px Lato, Arial'; let s = sc.what; while (G.measureText(s).width > cw - 4 && s.length > 10) s = s.slice(0, -2); G.fillText(s === sc.what ? s : s + '…', x + 2, y + ch + 37); }
    });
    window.MEASURE = all;
  }

  // ---- every e2_n28 / e2_n12 / e2_n10 pose at facing -1 that Nora's sheets do not show (they show only bed_* and bed_place facing left)
  function leftSheet() {
    const A = C.SCALE.adult, k = .62;
    const list = [];
    const add = (who, pose, n, ex, tag) => { for (let d = 0; d < n; d++) list.push({ who, pose, d, ex: ex || {}, tag: tag || '' }); };
    add('nora28', 'e2_n28_stand', 2); add('nora28', 'e2_n28_day', 2, { wear: 'day' }); add('nora12', 'e2_n12_stand', 2, { sing: 2 }, 'sing 2'); add('nora12', 'e2_n12_freeze', 3); add('nora10', 'e2_n10_stand', 2);
    add('nora28', 'e2_n28_chair', 2, { seat: 1 }); add('nora28', 'e2_n28_chair_sing', 2, { seat: 1, sing: 5 }, 'sing 5'); add('nora28', 'e2_n28_chair_laugh', 4, { seat: 1 });
    add('nora28', 'e2_n28_chair_take', 3, { seat: 1, aim: 'stand' }); add('nora28', 'e2_n28_chair_put', 3, { seat: 1, aim: 'stand' }); add('nora28', 'e2_n28_chair_phone', 2, { seat: 1 }); add('nora28', 'e2_n28_chair_tap', 3, { seat: 1 });
    add('nora28', 'e2_n28_chair_drop', 4, { seat: 1 }); add('nora28', 'e2_n28_chair_low', 2, { seat: 1 }); add('nora28', 'e2_n28_chair_ticket', 4, { seat: 1, aim: 'ticket' }); add('nora28', 'e2_n28_chair_pocket', 4, { seat: 1 }); add('nora28', 'e2_n28_chair_shake', 2, { seat: 1 });
    add('nora28', 'e2_n28_rise', 3, { seat: 1 }); add('nora28', 'e2_n28_fetch', 2, { aim: 'stand' }); add('nora28', 'e2_n28_carry', 4);
    add('nora28', 'e2_n28_aside', 4, { wear: 'day' }); add('nora28', 'e2_n28_relief', 3, { wear: 'day' }); add('nora28', 'e2_n28_camera_take', 3, { wear: 'day', aim: 'camera' }); add('nora28', 'e2_n28_camera_up', 2, { wear: 'day' }); add('nora28', 'e2_n28_camera_smile', 3, { wear: 'day' });
    [28, 12, 10].forEach(age => list.push({ who: 'nora' + age, pose: 'noraFace', d: 0, ex: { face: age }, tag: 'noraFace, sing 5' }));
    const cols = 10, cw = 248, chh = 420, top = 96, rows = Math.ceil(list.length / cols);
    cv.width = 2560; cv.height = top + rows * (chh + 44) + 10;
    G.fillStyle = TOK.paper; G.fillRect(0, 0, cv.width, cv.height);
    G.fillStyle = TOK.ink; G.font = '900 30px Lato, Arial'; G.fillText('EP02 NORA FACING LEFT (facing -1): every e2_n28 / e2_n12 / e2_n10 drawing her own sheets show only facing right', 20, 44);
    G.font = '400 17px Lato, Arial'; G.fillStyle = TOK.soft; G.fillText('drawn at scale .93 and shown at ' + k + '. Seated: seat {facing: -1}. aimF mirrored about her. The phone, ticket and camera are the owners\' own (Machine, Research). The film uses facing -1 at classroom front, familyKitchen steps and every row26 mark.', 20, 70);
    const out = [];
    list.forEach((it, i) => {
      const x = 20 + (i % cols) * (cw + 4), y = top + Math.floor(i / cols) * (chh + 44);
      const night = it.who === 'nora28' && !it.ex.wear && !it.ex.face, bg = it.who === 'nora12' ? TOK.moss : it.who === 'nora10' ? TOK.plum : night ? TOK.night : TOK.plum;
      G.save(); G.beginPath(); G.rect(x, y, cw, chh); G.clip(); G.fillStyle = bg; G.fillRect(x, y, cw, chh);
      const fx = x + cw / 2 + (it.ex.seat ? 30 : 10), fy = y + chh - 28;
      G.translate(fx, fy); G.scale(k, k);
      G.strokeStyle = bg === TOK.moss ? TOK.ink : TOK.line; G.lineWidth = 2; G.beginPath(); G.moveTo(-400, 0); G.lineTo(400, 0); G.stroke();
      const o = { scale: A, facing: -1, pose: it.pose, drawing: it.d };
      if (it.ex.wear) o.wear = it.ex.wear; if (it.ex.sing != null) o.sing = it.ex.sing;
      if (it.ex.seat) { o.seat = { x: 0, y: -160, floor: 0, facing: -1 }; G.beginPath(); G.moveTo(-60, -160); G.lineTo(70, -160); G.stroke(); } else { o.x = 0; o.y = 0; }
      // the mirrored aims: the stand's phone is 290 px ahead of the chair seat and 219 above it in the master; the ticket's free end at {1170, 495}; the camera 215 ahead, 330 up
      if (it.ex.aim === 'stand') o.aimF = it.ex.seat ? { x: -290, y: -160 - 219, s: .9, rot: 0 } : { x: -170, y: -379, s: .9, rot: 0 };
      if (it.ex.aim === 'ticket') { o.aimF = { x: -310, y: -160 - 275 }; o.ticketRot = 0; }
      if (it.ex.aim === 'camera') o.aimF = { x: -215, y: -330 };
      let info = null; try { info = it.ex.face ? C.noraFace(G, { age: it.ex.face, x: 0, y: -300, scale: .62, sing: 5, facing: -1 }) : C.figure(G, it.who, o); } catch (e) { G.fillStyle = TOK.ink; G.font = '700 24px Lato'; G.fillText(String(e.message).slice(0, 30), -180, -300); console.error(it.pose, it.d, e); out.push({ pose: it.pose, d: it.d, ERROR: String(e.message) }); }
      G.restore();
      G.strokeStyle = TOK.ink; G.lineWidth = 1; G.strokeRect(x + .5, y + .5, cw - 1, chh - 1);
      G.fillStyle = TOK.ink; G.font = '700 16px Lato, Arial'; G.fillText(it.pose.replace('e2_n28_', '').replace('e2_', '') + ' ' + it.d, x + 2, y + chh + 18);
      if (it.tag || it.ex.wear) { G.fillStyle = TOK.soft; G.font = '400 13px Lato, Arial'; G.fillText([it.who, it.ex.wear ? 'wear day' : '', it.tag].filter(Boolean).join(', '), x + 2, y + chh + 34); }
      if (info) out.push({ who: it.who, pose: it.pose, d: it.d, facing: info.facing, headView: info.headView });
    });
    window.MEASURE = { left: out, cells: list.length };
  }

  window.SCENE_LIST = SCENES.map(s => ({ id: s.id, n: s.n, name: s.name, what: s.what }));
  (async function () {
    try {
      try { if (POPW.loadEp01Fonts) await POPW.loadEp01Fonts(); } catch (e) { console.warn('series fonts', e); }
      try { await BDR.fonts(); } catch (e) { console.warn('BDR fonts', e); }
      await document.fonts.ready;
      if (Q.get('sheet')) sheet(+Q.get('part') || 0, +Q.get('parts') || 0, +Q.get('cols') || 0);
      else if (Q.get('left')) leftSheet();
      else {
        const sc = find(Q.get('scene') || SCENES[0].id);
        if (!sc) throw new Error('no scene "' + Q.get('scene') + '"');
        window.MEASURE = drawScene(sc, G, !!Q.get('marks'));
        if (window.MEASURE.ERROR) window.SCENE_ERROR = window.MEASURE.ERROR;
      }
    } catch (e) { console.error(e); window.SCENE_ERROR = String(e && e.stack || e); G.fillStyle = TOK.ink; G.font = '30px monospace'; G.fillText('ERROR ' + (e && e.message || e), 40, 120); }
    window.FRAME_READY = true;
  })();
})();
