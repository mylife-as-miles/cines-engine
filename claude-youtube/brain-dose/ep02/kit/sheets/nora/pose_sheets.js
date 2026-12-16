// kit/sheets/nora/pose_sheets.js: Nora's pose sheets 2-7 (review pages only). Each page sets window.NORA_SHEET and
// loads this file after sheet_lib.js. Every drawing of every pose is shown at film size (1:1: set scale 1, figure
// scale 0.93) in the set it is played in when kit/sets.js is loaded (a plain stand-in with the same anchors when it
// is not), with Machine's phone, ticket and machine and Research's camera when their files are loaded, and the key
// drawings again in the 1920-wide master at 480 px wide. Sheet heights: see H below (shoot each page at 2560 x H).
'use strict';
(function () {
  const C = POPP.ep02, K = POPW.ep02, TOK = K.TOK, A = C.SCALE.adult;
  const H = { chair_a: 1700, chair_b: 2240, bed_a: 2480, bed_b: 1800, day: 1800, close: 1700 };
  const has = n => typeof K[n] === 'function';
  const NIGHT = { bg: TOK.night, ink: TOK.line }, PAPER = { bg: TOK.paper, ink: TOK.rule };
  const frames = (pose, d) => { const k = POPP._POSES[pose].keys[d], h = POPP._POSES[pose].hold; return (k.fr || h || 1) * 2; };
  const cross = (g, p, c, r) => { if (!p) return; g.save(); g.strokeStyle = c || TOK.rec; g.lineWidth = 2; r = r || 7; g.beginPath(); g.moveTo(p[0] - r, p[1]); g.lineTo(p[0] + r, p[1]); g.moveTo(p[0], p[1] - r); g.lineTo(p[0], p[1] + r); g.stroke(); g.restore(); };
  const XY = a => (a ? (Array.isArray(a) ? a : [a.x, a.y]) : null);

  // ---- the bedroom (Sets') or a stand-in with the same anchors
  const BR0 = { chair: { x: 860, y: 770, floor: 930, facing: 1 }, stand: { x: 1150, y: 596 }, standPhone: { x: 1150, y: 551, s: .9, rot: 0 }, pillowPhone: { x: 1442.7, y: 583, s: .9, rot: -0.3 },
    bedSeat: { x: 1686, y: 656, floor: 862, facing: -1 }, bedside: { x: 1271, y: 646 }, marks: { up: { x: 980, y: 930 }, byBed: { x: 1580, y: 880 } } };
  function bedroom(g, o) {
    if (has('bedroom')) return K.bedroom(g, Object.assign({ x: 0, y: 0, scale: 1 }, o));
    g.save(); g.fillStyle = TOK.night; g.fillRect(0, 0, 1920, 1080); g.strokeStyle = TOK.line; g.lineWidth = 2.75;
    g.beginPath(); g.moveTo(0, 930); g.lineTo(1920, 930); g.moveTo(790, 770); g.lineTo(900, 770); g.moveTo(1394, 664); g.lineTo(1920, 664); g.stroke();
    if (o.phone !== false) { const p = o.phone === 'pillow' ? BR0.pillowPhone : BR0.standPhone; g.translate(p.x, p.y); g.rotate(p.rot || 0); g.fillStyle = TOK.ink; g.fillRect(-22.5, -45, 45, 90); g.strokeRect(-22.5, -45, 45, 90); }
    g.restore();
    return { anchors: BR0, front() {} };
  }
  // one drawing in the bedroom: it = {pose, d, seat: 'chair' | 'bedSeat', mark, dx, facing, phone, aim, machine, opts, tick}
  // aim: 'stand' | 'pillow' (the set's phone place) | 'send' (a point low on the phone on the pillow) | 'ticket' (the
  // free end of the ticket Machine's arm holds out) | {x, y}
  function inBedroom(g, it) {
    const P = bedroom(g, { phone: it.phone === undefined ? 'stand' : it.phone, t: 0 }), an = P.anchors;
    const o = Object.assign({ scale: A, pose: it.pose, drawing: it.d }, it.opts);
    if (it.seat) o.seat = an[it.seat];
    if (it.mark) { const m = (an.marks || BR0.marks)[it.mark] || BR0.marks[it.mark]; o.x = m.x + (it.dx || 0); o.y = m.y; if (it.facing) o.facing = it.facing; }
    let aim = it.aim === 'stand' ? an.standPhone || BR0.standPhone : it.aim === 'pillow' ? an.pillowPhone : it.aim;
    if (it.aim === 'send') { const p = an.pillowPhone, c = Math.cos(p.rot), s = Math.sin(p.rot); aim = { x: p.x + 8 * c - 26 * s, y: p.y + 8 * s + 26 * c }; }
    if (it.machine) {   // the machine on the bedside table, its arm out over the phone (the Director's hand-over)
      const b = an.bedside || BR0.bedside; let m = null;
      if (has('machine')) m = K.machine(g, b.x, b.y, 1.15, Object.assign({ facing: -1, arm: 'offer', to: { x: 1205, y: 500 } }, it.machine));
      if (it.aim === 'ticket') aim = m && m.ticketFree ? m.ticketFree : { x: 1161, y: 500 };
      if (m && m.ticket && it.d === 2) o.ticketRot = m.ticket.rot;
      if (m && m.ticket && !inBedroom.said) { inBedroom.said = 1; inBedroom.note = 'machine s 1.15: held ticket ' + m.ticket.w.toFixed(1) + ' x ' + m.ticket.h.toFixed(1) + ' px, rot ' + (m.ticket.rot * 57.3).toFixed(1) + ' deg, free end (' + m.ticketFree.x.toFixed(0) + ', ' + m.ticketFree.y.toFixed(0) + ')'; }
    }
    if (aim) o.aimF = aim;
    const r = C.figure(g, 'nora28', o);
    if (P.front) P.front();
    if (aim && it.showAim !== false) cross(g, XY(aim), TOK.rec);
    if (it.tick) { g.save(); g.strokeStyle = TOK.line; g.lineWidth = 3; g.beginPath(); g.moveTo(it.tick[0] - 26, it.tick[1]); g.lineTo(it.tick[0] - 8, it.tick[1]); g.stroke(); g.restore(); }
    return r;
  }
  // rows of drawings of one or more poses at 1:1; list = [[pose, [drawings], extra]]
  function strip(y, list, o) {
    const cells = []; for (const [pose, ds, ex] of list) for (const d of ds) cells.push(Object.assign({ pose, d }, o.base, ex, typeof o.each === 'function' ? o.each(pose, d) : null));
    const n = o.cols || cells.length, gap = 12, w = Math.floor((2440 - gap * (n - 1)) / n), h = o.h;
    cells.forEach((it, i) => {
      const win = it.win || o.win;
      SH.cell(60 + (i % n) * (w + gap), y + Math.floor(i / n) * (h + 56), w, h, { bg: (o.field || NIGHT).bg, win: [win[0], win[1], w / (it.k || o.k || 1)], label: it.pose.replace('e2_n28_', '').replace('e2_', '') + ' ' + it.d, sub: (it.note || '') + (it.note ? ', ' : '') + frames(it.pose, it.d) + ' fr' + (it.k ? ', shown at ' + it.k : ''),
        marks: o.marks }, g => (o.draw || inBedroom)(g, it));
    });
    return y + Math.ceil(cells.length / n) * (h + 56) + 8;
  }
  // the master at 480 px wide
  function masters(y, list, x0) {
    list.forEach((it, i) => SH.cell((x0 || 60) + i * 492, y, 480, 270, { bg: TOK.night, win: [960, 540, 1920], label: it.label, sub: it.sub || 'the 1920 master at 480 px wide' }, g => inBedroom(g, Object.assign({ showAim: false }, it))));
    return y + 270 + 60;
  }
  const SEAT = (pose, d, ex) => Object.assign({ pose, d, seat: 'chair' }, ex);

  const SHEETS = {
    chair_a() {
      SH.head(2, 7, 'On the chair: singing, the laugh, the phone, the drop', 'nora28 seated on the bedroom chair (seat = the set\'s chair anchor), every drawing at 1:1. Red dot = info.shoulderB.');
      const win = [922, 700], base = { seat: 'chair' };
      let y = 190;
      SH.sec('IDLE, SINGING (with sing: \'breath\', 2 and 5), THE LAUGH LANDS', y - 14);
      y = strip(y + 10, [['e2_n28_chair', [0, 1]], ['e2_n28_chair_sing', [0], { opts: { sing: 'breath' }, note: 'sing breath' }], ['e2_n28_chair_sing', [0], { opts: { sing: 2 }, note: 'sing 2 boat' }], ['e2_n28_chair_sing', [1], { opts: { sing: 5 }, note: 'sing 5 me' }],
        ['e2_n28_chair_laugh', [0, 1, 2, 3]]], { h: 470, win, base, marks: r => [[r.shoulderB, TOK.rec]] });
      SH.sec('THE PHONE IN HER HAND, THE TAP, AND HER SHOULDERS DROP A GOOD TWO INCHES (the cream tick = the old height, from drawing 0)', y + 6);
      // the old height of her shoulder, for the tick
      const dry = document.createElement('canvas').getContext('2d'); const b0 = inBedroom(dry, SEAT('e2_n28_chair_drop', 0, { phone: false })).shoulderB;
      y = strip(y + 30, [['e2_n28_chair_phone', [0], { phone: false }], ['e2_n28_chair_tap', [0, 1, 2], { phone: false }], ['e2_n28_chair_drop', [0, 1, 2, 3], { phone: false }], ['e2_n28_chair_low', [0], { phone: false }]],
        { h: 470, cols: 9, win, base, each: (p, d) => (p !== 'e2_n28_chair_tap' && !(p === 'e2_n28_chair_drop' && d === 0) ? { tick: [b0[0], b0[1]] } : null), marks: r => [[r.shoulderB, TOK.rec]] });
      const b3 = inBedroom(dry, SEAT('e2_n28_chair_drop', 3, { phone: false })).shoulderB;
      SH.txt('shoulder (info.shoulderB.y): before ' + b0[1].toFixed(1) + ', after ' + b3[1].toFixed(1) + ' = a drop of ' + (b3[1] - b0[1]).toFixed(1) + ' px in the master (about ' + ((b3[1] - b0[1]) / 550 * 65).toFixed(1) + ' in on her 5 ft 5); ' + ((b3[1] - b0[1]) / 4).toFixed(1) + ' px at 480 wide', 60, y + 4, 18, { w: 700, c: TOK.soft });
      masters(y + 44, [SEAT('e2_n28_chair', 0, { label: 'idle' }), SEAT('e2_n28_chair_sing', 1, { opts: { sing: 5 }, label: 'singing "me"' }), SEAT('e2_n28_chair_laugh', 3, { label: 'the laugh has landed' }),
        SEAT('e2_n28_chair_drop', 0, { phone: false, label: 'BEFORE: thumb over delete' }), SEAT('e2_n28_chair_drop', 3, { phone: false, label: 'AFTER: shoulders down', tick: [b0[0], b0[1]] })]);
    },
    chair_b() {
      SH.head(3, 7, 'On the chair: the phone off its stand, the ticket, the pocket, the shake', 'Red cross = opts.aimF: the set\'s anchors.standPhone; for the ticket, machine(...).ticketFree (Machine\'s arm, on the bedside table, `to` (1205, 500)).');
      const base = { seat: 'chair' }, win = [985, 700];
      let y = 190;
      SH.sec('THE PHONE OFF ITS STAND AND BACK (the set drawn with phone: false) / THE OFFERED TICKET, HER THUMB OVER THE PRINT / POCKETED WITHOUT A LOOK / HER HAND, SHAKING', y - 14);
      const MT = { machine: {}, aim: 'ticket', win: [1068, 640], k: .75 };
      y = strip(y + 10, [['e2_n28_chair_take', [0, 1, 2], { phone: false, aim: 'stand' }], ['e2_n28_chair_put', [0, 1], { phone: false, aim: 'stand' }], ['e2_n28_chair_put', [2]],
        ['e2_n28_chair_ticket', [0, 1], MT], ['e2_n28_chair_ticket', [2], Object.assign({}, MT, { machine: { hold: false, grip: 1 } })], ['e2_n28_chair_ticket', [3], { machine: { arm: 'rest' }, win: [1068, 640], k: .75 }], ['e2_n28_chair_pocket', [0, 1]],
        ['e2_n28_chair_pocket', [2, 3]], ['e2_n28_chair_shake', [0, 1], { aim: { x: 1128, y: 560 }, showAim: false }]], { h: 480, cols: 6, win, base });
      if (inBedroom.note) SH.txt(inBedroom.note, 60 + 4 * 408, y - 300, 16, { w: 700, c: TOK.soft });
      masters(y + 20, [SEAT('e2_n28_chair_take', 0, { phone: false, aim: 'stand', label: 'takes the phone' }), SEAT('e2_n28_chair_ticket', 2, Object.assign({}, MT, { machine: { hold: false, grip: 1 }, label: 'takes the ticket' })), SEAT('e2_n28_chair_ticket', 3, { machine: { arm: 'rest' }, label: 'thumb over the print' }),
        SEAT('e2_n28_chair_pocket', 1, { label: 'pocketing it' }), SEAT('e2_n28_chair_shake', 0, { label: 'her hand, shaking' })]);
    },
    bed_a() {
      SH.head(4, 7, 'The phone from the stand to the pillow', 'She stands up, takes the phone, walks, sets it on the pillow and sits on the bed turned to it. 1:1 in the bedroom. Red cross = opts.aimF (anchors.standPhone, anchors.pillowPhone).');
      let y = 190;
      SH.sec('UP FROM THE CHAIR (seat = anchors.chair) / FETCH (at info.next of the rise = marks.up, aimF = anchors.standPhone) / CARRY (four drawings to two steps, .145 leg a drawing)', y - 14);
      y = strip(y + 10, [['e2_n28_rise', [0, 1, 2], { seat: 'chair', win: [925, 660] }], ['e2_n28_fetch', [0, 1], { mark: 'up', aim: 'stand', phone: false, win: [1047, 660] }],
        ['e2_n28_carry', [0, 1, 2, 3], { mark: 'up', phone: false }]], { h: 610, base: {}, each: (p, d) => (p === 'e2_n28_carry' ? { dx: d * .145 * 312 * A, win: [1010 + d * .145 * 312 * A, 660] } : null) });
      SH.sec('PLACE (at marks.byBed, facing -1, aimF = anchors.pillowPhone) / SITS ON THE BED BESIDE IT (seat = anchors.bedSeat) / IDLE / SINGING TO THE PHONE', y + 6);
      y = strip(y + 30, [['e2_n28_bed_place', [0], { mark: 'byBed', facing: -1, aim: 'pillow', phone: false }], ['e2_n28_bed_place', [1], { mark: 'byBed', facing: -1, phone: 'pillow' }],
        ['e2_n28_bed_sit', [0, 1]], ['e2_n28_bed', [0, 1]], ['e2_n28_bed_sing', [0], { opts: { sing: 'breath' }, note: 'sing breath' }], ['e2_n28_bed_sing', [0], { opts: { sing: 0 }, note: 'sing 0 Lit' }], ['e2_n28_bed_sing', [1], { opts: { sing: 3 }, note: 'sing 3 car' }], ['e2_n28_bed_sing', [1], { opts: { sing: 6 }, note: 'sing 6 home' }]],
        { h: 560, cols: 6, win: [1570, 610], base: { seat: 'bedSeat', phone: 'pillow' }, each: p => (p === 'e2_n28_bed_place' ? { seat: null } : null) });
      masters(y + 20, [{ pose: 'e2_n28_rise', d: 1, seat: 'chair', label: 'up from the chair' }, { pose: 'e2_n28_fetch', d: 0, mark: 'up', aim: 'stand', phone: false, label: 'takes it from the stand' }, { pose: 'e2_n28_carry', d: 0, mark: 'up', dx: 200, phone: false, label: 'the walk' },
        { pose: 'e2_n28_bed_place', d: 0, mark: 'byBed', facing: -1, aim: 'pillow', phone: false, label: 'sets it on the pillow' }, { pose: 'e2_n28_bed_sing', d: 1, seat: 'bedSeat', phone: 'pillow', opts: { sing: 3 }, label: 'sings to it' }]);
    },
    bed_b() {
      SH.head(5, 7, 'On the bed: the laugh comes back, the tap, the shake, she stays', 'seat = anchors.bedSeat (facing the pillow). Red cross = opts.aimF, a point low on the screen of the phone on the pillow (Machine\'s phone(...).send / .del).');
      const base = { seat: 'bedSeat', phone: 'pillow' };
      let y = 190;
      SH.sec('ON "ME" HER EYES FLICK AND SHE KEEPS GOING (sing passed throughout) / A FINGER TO THE PHONE: STOP, THEN SEND / HER HAND, SHAKING / SENT. SHE STAYS.', y - 14);
      y = strip(y + 10, [['e2_n28_bed_flinch', [0], { opts: { sing: 5 }, note: 'sing 5' }], ['e2_n28_bed_flinch', [1], { opts: { sing: 5 }, note: 'sing 5' }], ['e2_n28_bed_flinch', [2], { opts: { sing: 6 }, note: 'sing 6' }],
        ['e2_n28_bed_tap', [0, 1, 2], { aim: 'send' }], ['e2_n28_bed_shake', [0, 1], { aim: 'send' }], ['e2_n28_bed_stay', [0, 1, 2]]], { h: 560, cols: 6, win: [1570, 610], base });
      const B = (pose, d, ex) => Object.assign({ pose, d }, base, ex);
      masters(y + 20, [B('e2_n28_bed', 0, { label: 'on the bed by her pillow' }), B('e2_n28_bed_sing', 1, { opts: { sing: 6 }, label: 'singing "home"' }), B('e2_n28_bed_flinch', 0, { opts: { sing: 5 }, label: 'the laugh: her eyes flick' }),
        B('e2_n28_bed_tap', 1, { aim: 'send', label: 'send' }), B('e2_n28_bed_stay', 2, { label: 'she stays' })]);
    },
    day() {
      SH.head(6, 7, 'Daytime, standing (wear: day)', 'nora28 with wear: \'day\' at 1:1 on paper. The aside step is played three times: each play starts at the last one\'s info.next.');
      const draw = (g, it) => { SH.floor(g, 0, TOK.rule); const r = C.figure(g, 'nora28', Object.assign({ x: it.x || 0, y: 0, scale: A, wear: 'day', pose: it.pose, drawing: it.d }, it.opts)); if (it.opts && it.opts.aimF) cross(g, XY(it.opts.aimF)); return r; };
      let y = 190;
      SH.sec('IDLE / ONE SMALL POLITE STEP ASIDE (x 3) / THE RELIEVED SMILE', y - 14);
      y = strip(y + 10, [['e2_n28_day', [0, 1]], ['e2_n28_aside', [0, 1, 2, 3]], ['e2_n28_relief', [0, 1, 2]]], { h: 590, cols: 10, win: [-10, -285], field: PAPER, draw });
      // the three steps in one frame
      SH.cell(60 + 9 * 245, 200, 233, 590, { win: [20, -285, 466], label: 'aside x 3, half size', sub: 'start, and after each play' }, g => {
        SH.floor(g, 0, TOK.rule); let x = 130;
        for (let i = 0; i < 4; i++) { const r = C.figure(g, 'nora28', { x, y: 0, scale: A, wear: 'day', pose: i ? 'e2_n28_aside' : 'e2_n28_day', drawing: i ? 3 : 0 }); if (i) x = r.next[0]; }
      });
      SH.sec('A HAND GIVES HER THE CAMERA (aimF = where it is held out) / SHE HOLDS IT UP / THE SMILE, HELD A BEAT TOO LONG', y + 6);
      const hand = { x: 215, y: -330 };
      y = strip(y + 30, [['e2_n28_camera_take', [0]], ['e2_n28_camera_take', [1], { opts: { aimF: hand } }], ['e2_n28_camera_take', [2]], ['e2_n28_camera_up', [0, 1]], ['e2_n28_camera_smile', [0, 1, 2]]], { h: 590, cols: 8, win: [50, -285], field: PAPER, draw });
      // every drawing again at a quarter: the figure as it is with the frame at 480 px wide (and twelve's, from sheet 7)
      const all = [];
      for (const [pose, n] of [['e2_n28_day', 2], ['e2_n28_aside', 4], ['e2_n28_relief', 3], ['e2_n28_camera_take', 3], ['e2_n28_camera_up', 2], ['e2_n28_camera_smile', 3]]) for (let d = 0; d < n; d++) all.push(['nora28', pose, d, { wear: 'day' }]);
      for (const [pose, n, ex] of [['e2_n12_stand', 2, { sing: 2 }], ['e2_n12_freeze', 3, {}]]) for (let d = 0; d < n; d++) all.push(['nora12', pose, d, ex]);
      SH.cell(60, y + 30, 2440, 170, { win: [(all.length - 1) * 210, -290, 9760], label: 'the same drawings at a quarter, as with the frame at 480 px wide: nora28 day, aside, relief, camera_take, camera_up, camera_smile; then nora12 stand (sing 2) and freeze', sub: null }, g => {
        SH.floor(g, 0, TOK.rule);
        all.forEach((a, i) => C.figure(g, a[0], Object.assign({ x: i * 420, y: 0, scale: A, pose: a[1], drawing: a[2] }, a[3], a[1] === 'e2_n28_camera_take' && a[2] === 1 ? { aimF: { x: i * 420 + 215, y: -330 } } : null)));
      });
    },
    close() {
      SH.head(7, 7, 'Close-ups, the song, twelve at the front of the class, ten in the top bunk', 'noraFace (scale 1 = a 540 px head; shown at 0.25), noraHand (round Machine\'s phone when machine.js is loaded), noraBunk, noraSing.');
      let y = 186;
      SH.sec('THE SEVEN SUNG MOUTHS + REST / BREATH / SMILE, AT 12 AND AT 28: THE SAME SHAPES, THE MOUTH ON THE SAME POINT', y - 12);
      const SY = ['Lit', 'tle', 'boat', 'car', 'ry', 'me', 'home'], mouths = [0, 1, 2, 3, 4, 5, 6, 'rest', 'breath', 'smile'];
      for (const [r, age] of [[0, 12], [1, 28]]) mouths.forEach((m, i) => SH.cell(60 + i * 245, y + 6 + r * 236, 234, 196, { bg: age === 12 ? TOK.moss : TOK.night, win: [30, -40, 936], label: r ? (typeof m === 'number' ? 'sing ' + m + ' "' + SY[m] + '"' : 'sing \'' + m + '\'') : null, sub: null }, g => {
        const f = C.noraFace(g, { age, x: 60, y: 60, scale: 1, sing: m }); cross(g, [60, 60], TOK.rec, 14); return f; }));
      y += 236 * 2 + 44;
      SH.sec('noraHand: TWO LAYERS ROUND THE PHONE / TWELVE: SINGS, HANDS CLASPED, AND FREEZES / THE BUNK', y);
      // the hand round the phone: back layer, the phone (Machine's, or a plain one), front layer; the thumb to the phone's own anchors
      const S6 = 6, plain = (g, x, y, s, rot) => { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); g.lineWidth = .8; g.beginPath(); g.roundRect(-25, -50, 50, 100, 6); g.fillStyle = TOK.ink; g.fill(); g.strokeStyle = TOK.line; g.stroke(); g.beginPath(); g.roundRect(-20, -44, 40, 80, 4); g.fillStyle = TOK.paper; g.fill(); g.restore(); return {}; };
      const dry = document.createElement('canvas').getContext('2d'), an0 = has('phone') ? K.phone(dry, 0, 0, S6, { screen: 'recorder', state: 'stopped' }) : {};
      const pt = (a, fb) => (a && a.x != null ? { x: a.x, y: a.y } : fb);
      const del = pt(an0.del || an0.bin, { x: -40, y: 190 }), send = pt(an0.send, { x: 80, y: 200 });
      const hands = [['over delete, press 0', { thumb: del }, {}], ['delete, press 1', { thumb: del, press: 1 }, { press: 'del' }], ['crossing to send', { thumb: { x: (del.x + send.x) / 2, y: (del.y + send.y) / 2 - 20 }, press: 0 }, {}], ['send, press 1', { thumb: send, press: 1 }, { press: 'send' }], ['shake 6, drawing 0', { shake: 6, drawing: 0 }, {}], ['shake 6, drawing 1', { shake: 6, drawing: 1 }, {}], ['hold: false, on send', { hold: false, rot: -.3, thumb: send, press: 1 }, { press: 'send' }]];
      hands.forEach((h, i) => SH.cell(60 + i * 177, y + 22, 168, 330, { bg: TOK.night, win: [40, 30, 640], label: h[0], sub: 'phone scale 6, at 0.26' }, g => {
        const o = Object.assign({ x: 0, y: 0, scale: S6 }, h[1]);
        const b = C.noraHand(g, Object.assign({ layer: 'back' }, o));
        if (has('phone')) K.phone(g, b.phone.x, b.phone.y, b.phone.s, Object.assign({ rot: b.phone.rot, screen: 'recorder', state: 'stopped' }, h[2])); else plain(g, b.phone.x, b.phone.y, b.phone.s, b.phone.rot);
        if (o.rot && o.thumb) { const c = Math.cos(o.rot), s = Math.sin(o.rot), t = o.thumb; o.thumb = { x: t.x * c - t.y * s, y: t.x * s + t.y * c }; }   // the button, on the leaning phone
        const f = C.noraHand(g, Object.assign({ layer: 'front' }, o)); if (o.thumb) cross(g, [o.thumb.x, o.thumb.y], TOK.rec, 12); return f; }));
      // twelve
      const tw = [['e2_n12_stand', 0, {}], ['e2_n12_stand', 1, { sing: 2 }], ['e2_n12_stand', 0, { sing: 5 }], ['e2_n12_freeze', 0, {}], ['e2_n12_freeze', 1, {}], ['e2_n12_freeze', 2, {}]];
      tw.forEach((t, i) => SH.cell(1300 + i * 204, y + 22, 194, 470, { bg: TOK.moss, win: [0, -225, 194], label: t[0].replace('e2_n12_', '') + ' ' + t[1] + (t[2].sing != null ? ', sing ' + t[2].sing : ''), sub: '1:1' }, g => { SH.floor(g, 0, TOK.ink); return C.figure(g, 'nora12', Object.assign({ x: 0, y: 0, scale: A, pose: t[0], drawing: t[1] }, t[2])); }));
      // the bunk
      const bunkAt = (g, d) => {
        let an = { top: { head: { x: 700, y: 512 } } };
        if (has('bunkRoom')) an = K.bunkRoom(g, { x: 0, y: 0, scale: 1 }).anchors;
        else { g.fillStyle = TOK.plum; g.fillRect(0, 0, 1920, 1080); g.strokeStyle = TOK.line; g.lineWidth = 2.75; g.strokeRect(626, 512, 668, 44); }
        return C.noraBunk(g, { x: an.top.head.x, y: an.top.head.y, scale: A, drawing: d });
      };
      const by = y + 22 + 330 + 64;
      ['0 asleep on her side', '1 rolling over', '2 smiling into her pillow', '3 one eye open'].forEach((l, d) => SH.cell(60 + d * 306, by, 296, 150, { bg: TOK.plum, win: [800, 468, 296], label: 'noraBunk ' + l, sub: 'in bunkRoom, 1:1' }, g => bunkAt(g, d)));
      const by2 = by + 150 + 62;
      [0, 2, 3].forEach((d, i) => SH.cell(60 + i * 408, by2, 398, 224, { bg: TOK.plum, win: [960, 540, 1920], label: 'noraBunk ' + d + ', the room at ' + 398 + ' px wide', sub: null }, g => bunkAt(g, d)));
      SH.cell(1300, by2 - 20, 600, 244, { bg: TOK.plum, win: [790, 460, 300], label: 'noraBunk 2 at 2x', sub: null }, g => bunkAt(g, 2));
      SH.cell(1912, by2 - 20, 588, 244, { bg: TOK.plum, win: [790, 460, 294], label: 'noraBunk 3 at 2x', sub: null }, g => bunkAt(g, 3));
      // the song
      const s = [-.3, 0, .45, .9, 1.7, 2.1, 2.6, 3.4, 5.6, 6.0].map(t => t.toFixed(2) + 's: ' + JSON.stringify(C.noraSing(t).sing)).join('   ');
      SH.txt('noraSing(t): ' + s, 60, by2 + 224 + 70, 16, { w: 700, c: TOK.soft });
    }
  };
  SH.boot(() => { SH.sheet(2560, H[window.NORA_SHEET] || 1700); SHEETS[window.NORA_SHEET](); });
})();
