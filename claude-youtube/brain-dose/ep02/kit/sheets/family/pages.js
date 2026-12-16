/* kit/sheets/family/pages.js: the family sheets (kit/family.js). SHEET.run(n) draws sheet n on the 2560 x 1440 canvas.
   The sets here are the kit's plain stand-ins (the desk, the bunk, the table, the cake, the camera are other owners'). */
(function () {
  'use strict';
  const S = SHEET, G = S.G, TOK = S.TOK, C = S.C, K = POPW.ep02, A = C.SCALE.adult, OF = 8;
  const row = (x, y, cw, chh, gap, n, bg, draw, label, sub) => { for (let i = 0; i < n; i++) S.cell(x + i * (cw + gap), y, cw, chh, typeof bg === 'function' ? bg(i) : bg, label ? label(i) : '', (g, w, h) => draw(g, w, h, i), sub ? sub(i) : ''); };
  // a 1920 x 1080 frame shown 480 px wide
  const frame480 = (x, y, bg, label, draw) => S.cell(x, y, 480, 270, bg, label, (g, w, h) => { g.scale(.25, .25); draw(g, 1920, 1080); });
  const camOf = (set, name) => { const c = set.cams[name]; return { x: 960 - c.px * c.z, y: 540 - c.py * c.z, scale: c.z }; };
  const P = {};

  // ---------------------------------------------------------------- 1: the line-up
  P[1] = () => {
    S.head(1, OF, 'The line-up', 'Everyone on one floor at the figure scale ' + A + ' (shown x 1.3), Nora beside them (kit/nora.js) as the measure: the adult = Nora at 28. Ellie at six 0.60 of the adult, the boy 0.80, the class 0.75 to 0.85.');
    const Z = 1.3, sc = A * Z;
    function lineup(g, w, h, small) {
      const gy = h - 70, cols = [[0, 640, TOK.night], [640, 520, TOK.plum], [1160, w - 1160, TOK.moss]];
      for (const c of cols) { g.fillStyle = c[2]; g.fillRect(c[0], 0, c[1], h); }
      g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(0, gy, w, h - gy);
      const AH = C.familyLook().adultHeight * sc;
      g.save(); g.setLineDash([10, 10]); g.lineWidth = 1.5;
      for (const [f, name] of [[1, 'adult 1.00'], [.8, '0.80'], [.6, '0.60']]) { g.strokeStyle = TOK.line; g.globalAlpha = .55; g.beginPath(); g.moveTo(0, gy - AH * f); g.lineTo(w, gy - AH * f); g.stroke(); g.globalAlpha = 1;
        if (!small) { g.font = '700 17px Lato, sans-serif'; g.fillStyle = TOK.line; g.fillText(name, 12, gy - AH * f - 8); } }
      g.restore();
      const who = [['nora28', 170, 'Nora at 28 (reference)'], ['ellie', 450, 'Ellie, grown, with the baby'], ['nora10', 780, 'Nora at 10 (reference)'], ['ellie6', 1010, 'Ellie at six'], ['nora12', 1290, 'Nora at 12 (reference)'], ['boy', 1500, 'the boy'], [0, 1690, 'class 0'], [3, 1860, 'class 3'], [5, 2020, 'class 5'], [7, 2180, 'class 7'], [12, 2340, 'class 12']];
      for (const [id, x, name] of who) {
        if (typeof id === 'string' && !C.cast[id]) continue;
        const o = { x, y: gy, scale: sc, drawing: 0 };
        const info = typeof id === 'number' ? C.classKid(g, id, Object.assign({ stand: 1 }, o)) : C.figure(g, id, o);
        if (!small) { g.font = '700 18px Lato, sans-serif'; g.fillStyle = TOK.line; g.textAlign = 'center'; g.fillText(name, x, gy + 30);
          g.font = '400 15px Lato, sans-serif'; g.fillText(((gy - info.head[1]) / AH).toFixed(3) + ' of the adult', x, gy + 52); g.textAlign = 'left'; }
      }
    }
    S.cell(60, 220, 2440, 960, TOK.night, 'At the size of a close two-shot (the adult about 690 px tall). Fields: night (Ellie\'s kitchen), plum (the bunk room), moss (the classroom).', (g, w, h) => lineup(g, w, h));
    S.cell(60, 1226, 480, 189, TOK.night, '', (g, w, h) => { g.scale(480 / 2440, 480 / 2440); lineup(g, 2440, 960, true); });
    S.txt('The same, 480 px wide', 560, 1250, 18, { c: TOK.ink });
  };

  // ---------------------------------------------------------------- 2: Ellie, the sway and the two taps
  P[2] = () => {
    S.head(2, OF, 'Ellie in her kitchen: the sway, the two taps', 'figure(g, \'ellie\', {pose: \'e2_ellie_sway\', t, tap}) at scale ' + A + ' (the size in a full shot). 8 drawings, 10 frames each (3.3 s a sway). The baby rides her shoulder.');
    row(60, 215, 296, 640, 10, 8, TOK.night, (g, w, h, i) => { C.figure(g, 'ellie', { x: w * .47, y: h - 30, scale: A, pose: 'e2_ellie_sway', drawing: i }); }, i => 'sway ' + i);
    S.sec('The thumb taps twice (opts.tap = seconds since the pattern began; contacts at .25 s and .50 s, as the heel)', 928);
    const names = ['0 rest (4 f)', '1 lift (2 f)', '2 CONTACT (4 f)', '3 lift (2 f)', '4 CONTACT (4 f)', '5 rest'], ts = [0, 4.5 / 24, 6.5 / 24, 10.5 / 24, 12.5 / 24, 1];
    const M = document.createElement('canvas').getContext('2d');
    row(60, 960, 230, 250, 8, 6, TOK.night, (g, w, h, i) => { const o = { x: 0, y: 0, scale: A * 2.3, pose: 'e2_ellie_sway', drawing: 0, tap: ts[i] }, m = C.figure(M, 'ellie', o);
      g.translate(w * .46 - m.phone[0], h * .52 - m.phone[1]); C.figure(g, 'ellie', o); }, i => names[i]);
    S.cell(1500, 960, 220, 400, TOK.night, 'no phone, baby asleep', (g, w, h) => { C.figure(g, 'ellie', { x: w * .45, y: h - 16, scale: A * .68, pose: 'e2_ellie_sway', drawing: 2, phone: false, baby: 'asleep' }); });
    S.cell(1730, 960, 220, 400, TOK.night, 'facing -1, baby \'cry\'', (g, w, h) => { C.figure(g, 'ellie', { x: w * .55, y: h - 16, scale: A * .68, facing: -1, pose: 'e2_ellie_sway', drawing: 5, baby: 'cry', babyDrawing: 2 }); });
    frame480(1960, 960, TOK.night, '480 px wide: a 1920 frame, sway 0 2 4 and a tap', (g) => { for (let i = 0; i < 4; i++) C.figure(g, 'ellie', { x: 330 + i * 420, y: 960, scale: A, pose: 'e2_ellie_sway', drawing: i * 2, tap: i === 3 ? 6.5 / 24 : null }); });
  };

  // ---------------------------------------------------------------- 3: Ellie steadies the head; the baby
  P[3] = () => {
    S.head(3, OF, 'Ellie steadies the baby\'s head; the baby', 'pose e2_ellie_steady (one-shot, 7 drawings: 4 4 4 2 2 4 frames, then 12): the phone goes into the cardigan pocket, the free hand comes up and rests on the head. Then e2_ellie_hold (loop, 8 x 10 frames): the sway goes on, smaller, the hand on the head.');
    const fr = ['4 f', '4 f', '4 f', '2 f', '2 f', '4 f', 'held'];
    row(60, 215, 262, 640, 10, 8, TOK.night, (g, w, h, i) => { C.figure(g, 'ellie', i < 7 ? { x: w * .5, y: h - 30, scale: A, pose: 'e2_ellie_steady', drawing: i, baby: i > 4 ? 'asleep' : i > 2 ? 'settle' : 'awake', babyDrawing: i > 2 ? i - 3 : 0 }
      : { x: w * .5, y: h - 30, scale: A, pose: 'e2_ellie_hold', drawing: 4, baby: 'asleep' }); }, i => i < 7 ? 'steady ' + i + ' (' + fr[i] + ')' : 'e2_ellie_hold 4 (0 = steady 6)');
    S.cell(60 + 8 * 272, 215, 262, 640, TOK.night, 'steady 6, twice the size', (g, w, h) => { g.translate(-170, -80); C.figure(g, 'ellie', { x: 330, y: 1180, scale: A * 2, pose: 'e2_ellie_steady', drawing: 6, baby: 'asleep' }); });
    S.sec('The baby: figure(g, \'baby\', {x, y, scale, state, t}) or Ellie\'s opts.baby. Shown x 3.4', 928);
    const st = [['awake', 0, 'awake (very)'], ['cry', 0, 'cry 0'], ['cry', 1, 'cry 1'], ['cry', 2, 'cry 2'], ['settle', 0, 'settle 0'], ['settle', 1, 'settle 1'], ['settle', 2, 'settle 2'], ['settle', 3, 'settle 3'], ['asleep', 0, 'asleep']];
    row(60, 960, 214, 300, 8, 9, TOK.night, (g, w, h, i) => { C.figure(g, 'baby', { x: w * .46, y: 100, scale: 3.4 * .5, state: st[i][0], drawing: st[i][1] }); }, i => st[i][2]);
    frame480(2064, 960, TOK.night, '480 px wide: steady 0, 2, 5, 6 and a crying baby', (g) => { [0, 2, 5, 6].forEach((d, i) => C.figure(g, 'ellie', { x: 300 + i * 400, y: 960, scale: A, pose: 'e2_ellie_steady', drawing: d, baby: i === 0 ? 'cry' : i > 1 ? 'asleep' : 'awake', babyDrawing: 2 })); });
  };

  // ---------------------------------------------------------------- 4: the bottom bunk
  P[4] = () => {
    S.head(4, OF, 'Ellie at six in the bottom bunk', 'ellieBunk(g, {x, y, scale, slatY, pose, t | drawing | knock}) at scale ' + A + '. (x, y) = her hip on the mattress line; the sole goes to slatY (here 172 above it, as in kit/sets.js\'s bunk room). The bed is the kit\'s stand-in.');
    const cw = 480, chh = 250, gap = 10;
    const bunk = (o) => (g, w, h) => { const y = h - 44, x = w * .57, sc = (o.scale || A);
      if (o.far) { C.ellieBunk(g, { x, y, scale: sc, slatY: y - o.clear * sc, bed: true, pose: 'knock', drawing: 2, heelX: x + 60 * sc }); g.globalAlpha = .0; }
      const info = C.ellieBunk(g, Object.assign({ x, y, scale: sc, slatY: y - (o.clear || 172) * sc, bed: true }, o));
      if (info.heel && o.mark) { g.strokeStyle = TOK.line; g.lineWidth = 1.5; g.beginPath(); g.arc(info.heel[0], info.heel[1], 7, 0, 7); g.stroke(); } };
    const cells = [
      ['rest 0', { pose: 'rest', drawing: 0 }], ['rest 1 (toes)', { pose: 'rest', drawing: 1 }], ['knock 1 = 3: the heel off the slat', { pose: 'knock', drawing: 1, mark: 1 }], ['knock 2 = 4: CONTACT (info.heel circled)', { pose: 'knock', drawing: 2, mark: 1 }], ['knock 5: at rest', { pose: 'knock', drawing: 5 }],
      ['reach 0: a hand on a slat', { pose: 'reach', drawing: 0 }], ['reach 1: eyes heavy', { pose: 'reach', drawing: 1 }], ['slip 0', { pose: 'slip', drawing: 0 }], ['slip 1: the fingers loosen', { pose: 'slip', drawing: 1 }], ['slip 2: it slides off', { pose: 'slip', drawing: 2 }],
      ['slip 3: the arm falls', { pose: 'slip', drawing: 3 }], ['slip 4: lands', { pose: 'slip', drawing: 4 }], ['slip 5 = asleep 0', { pose: 'slip', drawing: 5 }], ['asleep 1', { pose: 'asleep', drawing: 1 }], ['facing -1, knock 2', { pose: 'knock', drawing: 2, facing: -1 }],
      ['slats low (120 above the mattress)', { pose: 'knock', drawing: 2, clear: 120 }], ['slats high (198): the knee straightens', { pose: 'knock', drawing: 2, clear: 198 }], ['slats at 189, heelX 60 footward of her hip', { pose: 'reach', drawing: 0, clear: 189, far: 1 }]];
    cells.forEach((c, i) => { const col = i % 5, r = (i / 5) | 0; S.cell(60 + col * (cw + gap), 215 + r * (chh + 38), cw, chh, TOK.plum, c[0], bunk(c[1])); });
    const fx = 60 + 3 * (cw + gap), fy = 215 + 3 * (chh + 38);
    frame480(fx, fy, TOK.plum, '480 px wide: a 1920 frame pushed in x 2 on the bunk', (g) => { g.translate(-700, -1180); g.scale(2, 2); C.ellieBunk(g, { x: 900, y: 1000, scale: A, slatY: 1000 - 172 * A, bed: true, pose: 'knock', drawing: 2 }); });
    frame480(fx + 490, fy, TOK.plum, '480 px wide, not pushed in (she is 300 px long)', (g) => { C.ellieBunk(g, { x: 1000, y: 760, scale: A, slatY: 760 - 172 * A, bed: true, pose: 'reach', drawing: 0 }); });
  };

  // ---------------------------------------------------------------- 5: the boy and the class
  P[5] = () => {
    S.head(5, OF, 'The boy in the second row; the class', 'classKid(g, i | \'boy\', {x, y, scale, laugh, look, t, desk}) at scale ' + A + '. Seated: (x, y) = the floor under the seat. The desk and chair here are the kit\'s stand-ins.');
    const kid = (i, o) => (g, w, h) => C.classKid(g, i, Object.assign({ x: w * .36, y: h - 22, scale: A, desk: true }, o));
    const fr = ['6 f', '4 f', '4 f', '4 f', '4 f', '8 f', 'held'];
    row(60, 215, 338, 400, 10, 7, TOK.moss, (g, w, h, i) => kid('boy', { laugh: 1, drawing: i })(g, w, h), i => 'boy laugh ' + i + ' (' + fr[i] + ')');
    const cells = [['class 2: look 0 (away: back)', 2, { look: 0 }], ['class 2: look .5', 2, { look: .5 }], ['class 2: look 1 (the front)', 2, { look: 1 }], ['class 1: look 0 (up), chin', 1, { look: 0 }], ['class 4: look 0 (down)', 4, { look: 0 }],
      ['class 0 laugh 0', 0, { laugh: 1, drawing: 0 }], ['class 0 laugh 1', 0, { laugh: 1, drawing: 1 }]];
    row(60, 665, 338, 400, 10, 6, TOK.moss, (g, w, h, i) => kid(cells[i][1], cells[i][2])(g, w, h), i => cells[i][0]);
    S.cell(60 + 6 * 348, 665, 338, 400, TOK.moss, typeof K.desk === 'function' ? 'class 9 at K.desk (kit/sets.js), facing -1' : 'class 0 laugh 1', (g, w, h) => {
      if (typeof K.desk !== 'function') return kid(0, { laugh: 1, drawing: 1 })(g, w, h);
      const dk = K.desk(g, w * .66, h - 22, 1, { part: 'back', facing: -1 }); C.classKid(g, 9, { desk: dk, part: 'body', look: 1 });
      K.desk(g, w * .66, h - 22, 1, { part: 'front', facing: -1 }); C.classKid(g, 9, { desk: dk, part: 'arms', look: 1 }); });
    // the class, small (about 150 px tall seated; in the classroom set they are 120 to 200)
    const strip = (o) => (g, w, h) => { for (let i = 0; i < 6; i++) { const id = i === 2 ? 'boy' : [0, 3, 0, 5, 7, 12][i]; C.classKid(g, id, Object.assign({ x: 40 + i * 128, y: h - 14, scale: .52, desk: true, t: o.t }, o.kid(id))); } };
    S.cell(60, 1115, 800, 300, TOK.moss, 'small, heads anywhere (look 0)', strip({ kid: () => ({ look: 0 }) }));
    S.cell(880, 1115, 800, 300, TOK.moss, 'heads turn to the front (look 1); the boy laughs (drawing 2)', strip({ kid: id => id === 'boy' ? { laugh: 1, drawing: 2 } : { look: 1 } }));
    S.cell(1700, 1115, 800, 300, TOK.moss, 'the laughing class (laugh: 1, t = .3 s): each on their own count', strip({ t: .3, kid: () => ({ laugh: 1 }) }));
  };

  // ---------------------------------------------------------------- 6: the choir, the family at a birthday
  P[6] = () => {
    S.head(6, OF, 'The choir photograph; the family at a birthday', 'crowd(g, {kind: \'choir\' | \'family\', x, y, w, h, t, variant}): flat, small, drawn into the rect the caller gives. The table is a stand-in; the cake, the ticket and the frame are Research\'s and Machine\'s when loaded.');
    S.cell(60, 215, 900, 540, TOK.cream, 'choir, 900 x 540: the gap in the second row (returned as info.gap, outlined here)', (g, w, h) => { const r = C.crowd(g, { kind: 'choir', x: 40, y: 30, w: w - 80, h: h - 60 }); g.setLineDash([6, 6]); g.strokeStyle = TOK.ink; g.lineWidth = 1.5; g.strokeRect(r.gap.x, r.gap.y, r.gap.w, r.gap.h); });
    S.cell(980, 215, 480, 288, TOK.cream, 'choir, 480 x 288, t = 0', (g, w, h) => { C.crowd(g, { kind: 'choir', x: 20, y: 14, w: w - 40, h: h - 28, t: 0 }); });
    S.cell(1480, 215, 480, 288, TOK.cream, 'choir, t = .25 s (the mouths move on their own counts)', (g, w, h) => { C.crowd(g, { kind: 'choir', x: 20, y: 14, w: w - 40, h: h - 28, t: .25 }); });
    const onTicket = typeof K.ticket === 'function' && typeof K.photoFrame === 'function';
    S.cell(1980, 215, 300, 180, TOK.forest, onTicket ? 'on the ticket\'s back (Machine, Research)' : 'choir, 260 x 156 in a frame', (g, w, h) => {
      if (onTicket) { K.ticket(g, 150, 90, .7, { flip: 1, photo: (gg, r) => K.photoFrame(gg, r, { photo: (g2, q) => C.crowd(g2, q) }) }); return; }
      g.fillStyle = TOK.plumPale; g.fillRect(10, 6, 280, 168); g.fillStyle = TOK.cream; g.fillRect(20, 14, 260, 152); C.crowd(g, { kind: 'choir', x: 24, y: 16, w: 252, h: 148, sing: false }); });
    S.cell(980, 545, 480, 210, TOK.cream, 'choir, gap: false, rows [5, 6]', (g, w, h) => { C.crowd(g, { kind: 'choir', x: 20, y: 10, w: w - 40, h: h - 20, gap: false, rows: [5, 6] }); });
    for (let v = 0; v < 3; v++) S.cell(60 + v * 820, 815, 800, 400, TOK.plum, 'family, variant ' + v + ' (800 x 400): info.spot, a free place by the cake, outlined', (g, w, h) => { const r = C.crowd(g, { kind: 'family', x: 60, y: 20, w: w - 120, h: h - 20, variant: v, table: true, cake: K.cake || true, t: v * .25 });
      g.setLineDash([6, 6]); g.strokeStyle = TOK.line; g.lineWidth = 1.5; g.strokeRect(r.spot.x - r.spot.h * .12, r.spot.y - r.spot.h, r.spot.h * .24, r.spot.h); });
    if (typeof K.familyKitchen === 'function') S.cell(1980, 440, 520, 292, TOK.plum, 'familyKitchen, cams.nora, 520 px wide:', (g) => { g.scale(520 / 1920, 520 / 1920);
      const c = camOf(K.familyKitchen, 'nora'), R = K.familyKitchen(g, Object.assign({ variant: 0 }, c)), gr = R.anchors.group;
      const f = C.crowd(g, { kind: 'family', x: gr.x, y: gr.y, w: gr.w, h: gr.h, floor: c.y + 900 * c.scale, variant: 0, t: 0 });
      if (R.front) R.front();
      if (K.cake) K.cake(g, { x: R.anchors.cake.x, y: R.anchors.cake.y, w: f.cakeW, candles: 3 });
      if (C.cast.nora12) C.figure(g, 'nora12', { x: R.anchors.nora.x, y: R.anchors.nora.y, scale: R.anchors.nora.s, facing: R.anchors.nora.facing });
      const hi = R.anchors.handIn; C.cameraHand(g, { x: hi.x + (hi.to.x - hi.x) * .7, y: hi.to.y, s: 46 * c.scale, from: 'left', camera: K.camera, arm: 12 }); }, 'cameraHand({from: \'left\'}) 0.7 of the way along anchors.handIn');
    for (let v = 0; v < 3; v++) S.cell(60 + v * 420, 1255, 400, 160, TOK.plum, v ? '' : 'family, 300 x 150 (people about 140 px tall)', (g, w, h) => { C.crowd(g, { kind: 'family', x: 50, y: 6, w: 300, h: 154, variant: v, table: true, cake: true, t: .5 }); });
    S.cell(1320, 1255, 400, 160, TOK.plum, 'ellie: false, sing: false, no table (legs and long dresses)', (g, w, h) => { C.crowd(g, { kind: 'family', x: 50, y: 6, w: 300, h: 154, variant: 0, ellie: false, sing: false }); });
  };

  // ---------------------------------------------------------------- 7: the close-ups
  P[7] = () => {
    S.head(7, OF, 'The close-ups: hands, the gap in the smile', 'Top two rows at full size (a hand 300 px wide: a third of a 1920 frame). babyHand at curl 1 and slatHand at slip 0 share (x, y, s): the match cut.');
    const cw = 600, chh = 410, gx = 13;
    const big = [
      ['babyHand, curl 1 (finger: true = a stand-in finger)', TOK.night, (g, w, h) => C.babyHand(g, { x: w / 2, y: 120, s: 300, curl: 1, finger: true })],
      ['slatHand, slip 0: the same place and width', TOK.plum, (g, w, h) => C.slatHand(g, { x: w / 2, y: 120, s: 300, slip: 0, slat: true })],
      ['the two over each other (the match)', TOK.paper, (g, w, h) => { g.globalAlpha = .55; C.slatHand(g, { x: w / 2, y: 120, s: 300, slip: 0 }); C.babyHand(g, { x: w / 2, y: 120, s: 300, curl: 1 }); g.globalAlpha = 1; }],
      ['slatHand, slip .42 (drawing 3): the fingers come back over the edge', TOK.plum, (g, w, h) => C.slatHand(g, { x: w / 2, y: 120, s: 300, drawing: 3, slat: true })],
      ['headHand, p 1: the same hand, grown', TOK.night, (g, w, h) => C.headHand(g, { x: w / 2 - 20, y: 215, s: 300, p: 1 })],
      [K.camera ? 'cameraHand (from: \'right\', camera: POPW.ep02.camera)' : 'cameraHand (from: \'right\'; the camera is a stand-in)', TOK.plum, (g, w, h) => C.cameraHand(g, { x: w * .36, y: h * .5, s: 230, camera: K.camera })],
      ['gapSmile, open 1, face: true (info.gap outlined)', TOK.moss, (g, w, h) => { const r = C.gapSmile(g, { x: w / 2, y: 150, w: 330, open: 1, face: true }); g.strokeStyle = TOK.burnt; g.lineWidth = 2; g.strokeRect(r.gap.x, r.gap.y, r.gap.w, r.gap.h); }],
      ['gapSmile, open .55, gap .4, no face', TOK.mossPale, (g, w, h) => C.gapSmile(g, { x: w / 2, y: 170, w: 420, open: .55, gap: .4 })]];
    big.forEach((c, i) => S.cell(60 + (i % 4) * (cw + gx), 215 + ((i / 4) | 0) * (chh + 40), cw, chh, c[1], c[0], c[2]));
    const y3 = 215 + 2 * (chh + 40), sw = 134, sh = 270;
    row(60, y3, sw, sh, 6, 5, TOK.night, (g, w, h, i) => C.babyHand(g, { x: w / 2, y: 86, s: 84, drawing: i, finger: true }), i => 'baby ' + i);
    row(60 + 5 * 140 + 10, y3, sw, sh, 6, 8, TOK.plum, (g, w, h, i) => C.slatHand(g, { x: w / 2, y: 60, s: 84, drawing: i, slat: true }), i => 'slat ' + i);
    row(60 + 13 * 140 + 20, y3, sw, sh, 6, 4, TOK.night, (g, w, h, i) => C.headHand(g, { x: w / 2 - 6, y: 96, s: 84, drawing: i }), i => 'head ' + i);
  };

  // ---------------------------------------------------------------- 8: in the sets (kit/sets.js, research.js when loaded)
  P[8] = () => {
    S.head(8, OF, 'In the sets', 'Six 1920 x 1080 frames, 760 px wide and again 480 px wide: the cast on the sets\' own anchors (kit/sets.js), with Research\'s cake. Figure scale = the mark\'s s (0.93 x the camera\'s scale).');
    const cam = camOf, who = (g, id, m, o) => { if (C.cast[id]) C.figure(g, id, Object.assign({ x: m.x, y: m.y, scale: m.s, facing: m.facing }, o)); };
    const frames = [
      [TOK.moss, 'classroom, cams.wide: sitter: classSitter({look: 1}); the boy laughs (drawing 2)', 'classroom', g => {
        const R = K.classroom(g, Object.assign(cam(K.classroom, 'wide'), { sitter: C.classSitter({ look: 1, each: (dk, id) => id === 'boy' ? { laugh: 1, drawing: 2 } : null }) }));
        who(g, 'nora12', R.anchors.front); }],
      [TOK.moss, 'classroom, cams.boy: the class laughs (laugh: 1, t .3)', 'classroom', g => {
        K.classroom(g, Object.assign(cam(K.classroom, 'boy'), { sitter: C.classSitter({ laugh: 1, t: .3, each: (dk, id) => id === 'boy' ? { drawing: 4 } : null }) })); }],
      [TOK.night, 'ellieKitchen, cams.ellie: figure \'ellie\' on marks.ellie', 'ellieKitchen', g => {
        const R = K.ellieKitchen(g, cam(K.ellieKitchen, 'ellie')); who(g, 'ellie', R.anchors.ellie, { pose: 'e2_ellie_sway', drawing: 0 }); if (R.front) R.front(); }],
      [TOK.plum, 'bunkRoom, cams.slats: ellieBunk({room: anchors}), knock 2; heel circled', 'bunkRoom', g => {
        const c = cam(K.bunkRoom, 'slats'), R = K.bunkRoom(g, c), i = C.ellieBunk(g, { room: R.anchors, scale: A * c.scale, pose: 'knock', drawing: 2 });
        if (R.front) R.front(); g.strokeStyle = TOK.line; g.lineWidth = 3; g.beginPath(); g.arc(i.heel[0], i.heel[1], 16, 0, 7); g.stroke(); }],
      [TOK.plum, 'bunkRoom, cams.wide: pose \'reach\' (the hand on anchors.hand\'s slat)', 'bunkRoom', g => {
        const c = cam(K.bunkRoom, 'wide'), R = K.bunkRoom(g, c); C.ellieBunk(g, { room: R.anchors, scale: A * c.scale, pose: 'reach', drawing: 0 }); if (R.front) R.front(); }],
      [TOK.plum, 'familyKitchen, cams.wide, variant 1: crowd({kind: \'family\', ...anchors.group}), front(), cake on cakeAt', 'familyKitchen', g => {
        const c = cam(K.familyKitchen, 'wide'), R = K.familyKitchen(g, Object.assign({ variant: 1 }, c));
        const f = C.crowd(g, Object.assign({ kind: 'family', variant: 1, t: .25 }, R.anchors.group));
        if (R.front) R.front();
        if (K.cake) K.cake(g, { x: f.cakeAt[0], y: f.cakeAt[1], w: f.cakeW, candles: 4 });
        who(g, 'nora12', R.anchors.nora); }]];
    const put = (x, y, fw, f, label) => S.cell(x, y, fw, Math.round(fw * 9 / 16), f[0], label ? f[1] : '', (g) => { if (typeof K[f[2]] !== 'function') { g.fillStyle = TOK.line; g.font = '700 22px Lato, sans-serif'; g.fillText('kit/sets.js is not loaded', 30, 60); return; } g.scale(fw / 1920, fw / 1920); f[3](g); });
    frames.forEach((f, i) => put(60 + (i % 3) * 780, 215 + ((i / 3) | 0) * 468, 760, f, true));
    [0, 1, 3, 4, 5].forEach((i, n) => put(60 + n * 492, 1158, 480, frames[i], false));
  };

  S.run = n => { try { P[n](); } catch (e) { G.fillStyle = '#000'; G.font = '700 26px Lato, sans-serif'; G.fillText('sheet ' + n + ': ' + (e.stack || e), 60, 300); console.error(e); } S.done(); };
})();
