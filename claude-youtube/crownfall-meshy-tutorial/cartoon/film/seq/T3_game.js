/* T3 · THE FIX, IN THE GAME, THE END (L7 87.50 to L9 132.04 on the film clock)
   L7 "One fix mattered...": a before/after diagram on the board: the hip joint 1–6 cm off its rest spot → reset to the rig's
   rest pose (then the clean attack turntable on the monitor); a T-pose crossed out → the baked still pose.
   L8 "Step seven, in the game...": the step card; three.js binding clip bones to figure bones by name; the armies fighting on
   the board (real gameplay); the credits card (Korvenia 201, Solforiz 174) beside a duel; the honest card (the wyvern and the
   phoenix are not Meshy) beside the phoenix summon.
   L9 "Crownfall is free to play...": a browser window playing the trailer; desktop and phone side by side (real captures);
   the end card. The hero (you, the teal hoodie) presents; the author is never drawn.
   Times: word anchors when the narration's words are there, else the line table's seconds (A() below). Deterministic. */
(function () {
  'use strict';
  const { seg, clamp, lerp } = FILM;
  const C = MK.C, INK = C.INK, TEAL = C.TEAL, ORANGE = C.ORANGE;
  const RED = '#D9534F', GREEN = '#4E9B5E', VIOLET = '#7A5BB5', GOLD = '#FFE08A';
  const BG = '#F4C98E', LAV = '#D9C6E8', MINT = '#BFD9D6', DARK = '#262A31';
  const text = MKD.text, rr = MKD.rr, fs = MKD.fs, line = MKD.line, slideIn = MKD.slideIn;

  // a word anchor near its expected time (within 4 s), else the expected time: never a false match, never a warning
  function A(phrase, fb) {
    try {
      const parts = String(phrase).trim().split(/\s+/).map(FILM.normWord).filter(Boolean), ws = FILM.words || [];
      for (let i = 0; i + parts.length <= ws.length; i++) {
        if (ws[i].t0 < fb - 4 || ws[i].t0 > fb + 4) continue;
        let ok = true; for (let j = 0; j < parts.length; j++) if (FILM.normWord(ws[i + j].w) !== parts[j]) { ok = false; break; }
        if (ok) return ws[i].t0;
      }
    } catch (e) { }
    return fb;
  }

  const G = '/home/user/cines-engine/claude-game/crownfall-open-game-jam-trailer/out/';
  MK.add({ t3_attack: 'out/media/t3/t3_attack.jpg', t3_violet: 'out/media/t3/t3_violet.jpg', t3_duel: 'out/media/t3/t3_duel.jpg', t3_phoenix: 'out/media/t3/t3_phoenix.jpg',
    t3_trailer: 'out/media/t3/t3_trailer.jpg', t3_violet2: 'out/media/t3/t3_violet2.jpg', t3_phone: 'out/media/t3/t3_phone.jpg' });
  MK.addClips({
    t3_attack_v: { src: 'media/tt/korvenia-k-attack.mp4' },
    t3_violet_v: { src: 'media/gp/violet-night-match.mp4' }, t3_duel_v: { src: 'media/gp/downfall-duel.mp4' },
    t3_phoenix_v: { src: 'media/gp/phoenix-summon.mp4' }, t3_trailer_v: { src: 'media/trailer.mp4' },
    t3_phone_v: { src: 'media/phone-capture.mp4' },
  });

  const T = {
    a: A('One fix mattered', 87.50), retarget: A('retarget', 89.6), hip: A('hip joints', 90.6), off: A('centimetres off', 92.4),
    reset: A('were reset', 95.2), rest: A('rest pose', 96.8), fails: A('And if a rig fails', 98.8), baked: A('baked still pose', 99.8), tpose: A('never stands', 101.5),
    step: A('Step seven', 103.42), binds: A('binds each clip', 105.6), bone: A('bone name', 107.8), armies: A('the armies fight', 109.0),
    korv: A('Korvenia cost', 111.3), sol: A('Solforiz cost', 114.0), wyvern: A('The wyvern and the phoenix', 116.2), cc: A('Creative Commons', 119.2), credited: A('credited in the game', 121.4),
    free: A('Crownfall is free', 123.04), desktop: A('on desktop', 125.7), made: A('Made with Meshy', 128.2), end: 132.04,
  };
  // the end card comes up with "Made with Meshy"; never later than the line table's guess
  T.card = Math.max(T.made + 0.3, T.desktop + 2.0);   // the desktop and the phone get 2 s; @MeshyAI is on the card as it comes up

  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));

  // ---------------------------------------------------------------- a flat mannequin (the rig, drawn plain): pose 'stand' | 'tpose' | 'still'
  // (x, y) the feet, s the scale (1 = 520 px tall); o.hip [dx, dy] moves the hip joint off its rest spot; o.col the body colour
  function rig(g, x, y, s, pose, o) {
    o = o || {}; const col = o.col || '#E8DCC8', hx = (o.hip ? o.hip[0] : 0), hy = (o.hip ? o.hip[1] : 0);
    g.save(); g.translate(x, y); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round';
    const hip = [hx, -250 + hy], neck = [0, -420], head = [0, -470];
    let armL, armR, legL, legR;
    if (pose === 'tpose') { armL = [[-90, -410], [-180, -410]]; armR = [[90, -410], [180, -410]]; legL = [[-34, -125], [-44, 0]]; legR = [[34, -125], [44, 0]]; }
    else if (pose === 'still') { armL = [[-70, -340], [-40, -270]]; armR = [[80, -470], [120, -540]]; legL = [[-70, -130], [-120, 0]]; legR = [[56, -120], [90, 0]]; }
    else { armL = [[-50, -330], [-56, -250]]; armR = [[50, -330], [56, -250]]; legL = [[-30, -125], [-34, 0]]; legR = [[30, -125], [34, 0]]; }
    const limb = (a, b, cc) => { for (const [lw, k] of [[30, INK], [20, cc]]) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineWidth = lw; g.strokeStyle = k; g.stroke(); } };
    const chain = (p0, pts) => { let p = p0; for (const q of pts) { limb(p, q, col); p = q; } };
    chain(hip, legL); chain(hip, legR); limb(neck, hip, col);
    chain([0, -410], armL); chain([0, -410], armR);
    if (pose === 'still') {   // a sword raised in the right hand
      const h = armR[1]; for (const [lw, k] of [[16, INK], [8, '#C9CED6']]) { g.beginPath(); g.moveTo(h[0], h[1]); g.lineTo(h[0] + 70, h[1] - 150); g.lineWidth = lw; g.strokeStyle = k; g.stroke(); }
    }
    g.beginPath(); g.arc(head[0], head[1], 46, 0, 7); fs(g, col, 4.6);
    // the hip joint: a coloured dot
    g.beginPath(); g.arc(hip[0], hip[1], 20, 0, 7); fs(g, o.hipCol || ORANGE, 4.6);
    g.restore();
    return { hip: [x + hip[0] * s, y + hip[1] * s] };
  }
  // a cream print board (a before/after panel) with a label band
  function board(g, x, y, w, h, title, band) { MKD.card(g, x, y, w, h, { fill: '#FFFDF6', title, band: band || TEAL, bandH: 84, titlePx: 44 }); }
  function check(g, x, y, r) { for (const [lw, col] of [[r * 0.42, INK], [r * 0.26, GREEN]]) { g.beginPath(); g.moveTo(x - r, y); g.lineTo(x - r * 0.3, y + r * 0.7); g.lineTo(x + r, y - r * 0.7); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); } }

  // a browser window round a rect (the clip plays inside): a title bar with three dots and the address
  function browser(g, R, addr) {
    const [x, y, w, h] = R, bar = 64;
    rr(g, x - 14 + 12, y - bar - 14 + 14, w + 28, h + bar + 28, 20); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    rr(g, x - 14, y - bar - 14, w + 28, h + bar + 28, 20); fs(g, '#E9ECF1', 4.6);
    [RED, GOLD, GREEN].forEach((col, i) => { g.beginPath(); g.arc(x + 22 + i * 40, y - bar / 2 - 7, 12, 0, 7); fs(g, col, 3); });
    rr(g, x + 150, y - bar + 4, w - 180, 44, 22); fs(g, '#FFFFFF', 3);
    text(g, addr, x + 178, y - bar + 27, { px: 30, weight: 700, color: '#4A4F59', mono: true, maxW: w - 240 });
  }
  // a phone held landscape round a rect
  function phone(g, R) {
    const [x, y, w, h] = R, b = 22;
    rr(g, x - b + 10, y - b + 12, w + 2 * b, h + 2 * b, 40); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fill();
    rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 40); fs(g, '#1F232B', 4.6);
    g.beginPath(); g.arc(x - b / 2, y + h / 2, 5, 0, 7); g.fillStyle = '#555B66'; g.fill();
  }
  // a tag under a screen
  const tag = (g, t, t0, s, x, y, col) => slideIn(g, t, t0, 0, 24, () => MK.chip(g, s, x, y, { px: 44, color: col || TEAL }));

  FILM.seq({
    id: 'T3', title: 'The fix, in the game, the end', chapter: 'Step 7: in the game', from: T.a, bg: BG,
    sound(S) {
      S.cue('click', T.off + 0.1, { x: 700 }); S.cue('ding', T.rest + 0.1, { x: 1300 });
      S.cue('wrong', T.tpose - 0.1, { x: 600 }); S.cue('ding', T.tpose + 0.6, { x: 1300 });
      S.cue('whoosh_2', T.step, { x: 960 }); S.cue('page_flip', T.korv, { x: 500 }); S.cue('page_flip', T.wyvern, { x: 500 });
      S.cue('found', T.card + 0.1, { x: 700 });
    },
    shots: [
      // ---------------------------------------------------------------- L7 · the fix: hips off by 1–6 cm → reset to the rest pose
      { at: T.a, name: 'the fix, before: the retargeted hip joint sits 1–6 cm off its rest spot (a ghost of the rest spot, a red measure); you point', in: { type: 'wipe', dir: 'right' },
        push: { from: 1.0, to: 1.035, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          MK.nameChip(g, 'one fix mattered', 760, 110, { px: 52, color: VIOLET });
          board(g, 150, 190, 1220, 780, 'BEFORE · Meshy\'s retarget', RED);
          // the rest spot (a dashed ghost) and the hip drifting off it
          const k = seg(t, T.hip - 0.2, T.hip + 0.6, 'outCubic'), wob = 6 * Math.sin(t * 3.1);
          const r = rig(g, 560, 930, 1.05, 'stand', { hip: [lerp(0, 46, k) + wob * k, lerp(0, 22, k)], hipCol: RED });
          const rx = 560, ry = 930 - 250 * 1.05;
          g.save(); g.setLineDash([10, 10]); g.beginPath(); g.arc(rx, ry, 24, 0, 7); g.lineWidth = 5; g.strokeStyle = '#6A7180'; g.stroke(); g.restore();
          if (k > 0.3) {
            const ex = r.hip[0], ey = r.hip[1]; line(g, rx, ry + 70, ex, ry + 70, 6, RED); line(g, rx, ry + 56, rx, ry + 84, 6, RED); line(g, ex, ry + 56, ex, ry + 84, 6, RED);
            slideIn(g, t, T.off - 0.1, 40, 0, () => { MKD.card(g, 790, 420, 520, 210, { fill: '#FFF1F0' });
              text(g, '1–6 cm', 820, 500, { px: 96, weight: 900, color: RED }); text(g, 'off, at the hips', 824, 584, { px: 48, weight: 800, color: '#4A4F59' }); });
            slideIn(g, t, T.off + 0.6, 40, 0, () => { text(g, 'every clip', 820, 720, { px: 48, weight: 800 }); text(g, 'slides and floats', 820, 790, { px: 48, weight: 800, color: RED }); });
          }
          text(g, 'rest spot', rx - 250, ry - 6, { px: 34, weight: 800, color: '#6A7180' });
          hero(c, { x: 1660, y: 1030, s: 0.62, face: -1, pose: t > T.hip ? 'point' : 'stand', look: [1, -0.2], turn: 0.4, expr: t > T.off ? 'confused' : 'neutral', blinks: [T.a + 1.2, T.off + 0.8] });
        } },
      { at: T.reset, name: 'the fix, after: every clip\'s limb translations reset to the rig\'s rest pose (the hip snaps home, a green tick), beside the clean attack turntable on the monitor (clip)',
        in: 'cut', clips: [{ name: 't3_attack_v', rect: [1000, 170, 800, 450], srcIn: 0.5, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          board(g, 110, 150, 760, 820, 'AFTER · reset to rest', GREEN);
          const k = seg(t, T.reset + 0.2, T.reset + 0.9, 'outBack');
          rig(g, 490, 920, 1.0, 'stand', { hip: [lerp(46, 0, k), lerp(22, 0, k)], hipCol: k >= 1 ? GREEN : RED });
          if (t > T.rest) { const p = FILM.pop(t, T.rest, 0.35); g.save(); g.globalAlpha *= p.a; check(g, 720, 330, 60 * p.s); g.restore(); }
          slideIn(g, t, T.reset + 0.3, -30, 0, () => { text(g, 'limb translations', 150, 270, { px: 40, weight: 800, color: '#4A4F59' }); text(g, '= the rig\'s rest pose', 150, 322, { px: 40, weight: 900, color: GREEN }); });
          MKA.clipStill(c, c.shot.clips[0], 't3_attack', { bezel: 'monitor' });
          tag(g, t, T.reset + 0.5, 'a Meshy clip, after the fix', 1400, 690, TEAL);
          hero(c, { x: 1760, y: 1050, s: 0.36, face: -1, pose: 'stand', look: [1, -0.6], turn: 0.4, expr: t > T.rest ? 'happy' : 'neutral', blinks: [T.reset + 1.4] });
        } },
      // ---------------------------------------------------------------- L7 · a rig fails: never a T-pose, the baked still pose
      { at: T.fails, name: 'if a rig fails: a T-pose crossed out → the baked still pose (a tick); you nod', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MK.chip(g, 'if a rig fails', 960, 110, { px: 52, color: RED });
          board(g, 120, 190, 680, 790, 'NEVER', RED);
          rig(g, 460, 920, 1.0, 'tpose', { col: '#D8D2C8', hipCol: '#B9B3A8' });
          slideIn(g, t, T.fails + 0.1, 0, 20, () => text(g, 'T-pose', 460, 300, { px: 56, weight: 900, color: '#6A7180', align: 'center' }));
          if (t > T.tpose - 0.15) { const p = FILM.pop(t, T.tpose - 0.15, 0.3); g.save(); g.globalAlpha *= p.a; MKD.cross(g, 460, 620, 210 * p.s, { color: RED }); g.restore(); }
          MKD.arrow(g, 830, 590, 1070, 590, { color: ORANGE, lw: 14, head: 40 });
          const sk = seg(t, T.baked - 0.2, T.baked + 0.4, 'outCubic');
          if (sk > 0) { g.save(); g.globalAlpha *= sk; board(g, 1110, 190, 680, 790, 'THE BAKED STILL POSE', GREEN);
            rig(g, 1440, 920, 0.95, 'still', { col: '#C9B48A', hipCol: GREEN }); g.restore(); }
          if (t > T.tpose + 0.6) { const p = FILM.pop(t, T.tpose + 0.6, 0.35); g.save(); g.globalAlpha *= p.a; check(g, 1690, 330, 56 * p.s); g.restore(); }
          hero(c, { x: 960, y: 1060, s: 0.36, face: t > T.baked ? 1 : -1, look: [1, -0.4], turn: 0.4, nod: FILM.nod(t, [T.tpose + 0.7]) * 0.5, expr: t > T.tpose ? 'happy' : 'neutral', blinks: [T.fails + 1.1] });
        } },
      // ---------------------------------------------------------------- L8 · step seven, in the game
      { at: T.step, name: 'the step card: STEP 7 · in the game, over the studio; you present', in: { type: 'wipe', dir: 'right', color: ORANGE },
        push: { from: 1.0, to: 1.03, x: 760, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          slideIn(g, t, T.step + 0.05, 0, 40, () => { MK.chip(g, 'STEP 7', 760, 330, { px: 64, color: ORANGE }); MK.bigText(g, 'In the game', 760, 520, { px: 130, color: '#FFFFFF' });
            text(g, 'three.js · the browser', 760, 620, { px: 52, weight: 800, color: '#4A4F59', align: 'center' }); });
          hero(c, { x: 1560, y: 1012, s: 0.66, face: -1, pose: t > T.step + 0.4 ? 'point' : 'stand', look: [1, -0.3], turn: 0.4, expr: 'happy', blinks: [T.step + 1.0] });
        } },
      { at: T.binds, name: 'three.js binds each clip onto its figure by bone name: the clip\'s tracks and the figure\'s bones, matched row by row', in: 'cut', push: { from: 1.0, to: 1.03, x: 860, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          const L = ['Hips', 'Spine', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg'];
          MKD.card(g, 110, 150, 560, 820, { title: 'CLIP · attack', band: VIOLET });
          MKD.card(g, 1050, 150, 560, 820, { title: 'FIGURE · bones', band: TEAL });
          L.forEach((n, i) => {
            const y = 300 + i * 110, at = T.binds + 0.3 + i * 0.32, k = seg(t, at, at + 0.3, 'outCubic');
            text(g, n + '.quaternion', 140, y, { px: 34, weight: 700, mono: true, color: '#3A2F55', maxW: 500 });
            text(g, n, 1090, y, { px: 40, weight: 800, mono: true, color: '#1E4C55' });
            if (k > 0) { MKD.arrow(g, 680, y, lerp(680, 1040, k), y, { color: ORANGE, lw: 8, head: 26 }); }
          });
          slideIn(g, t, T.bone - 0.1, 0, 30, () => MK.chip(g, 'matched by bone name', 860, 1010, { px: 46, color: ORANGE }));
          hero(c, { x: 1780, y: 1040, s: 0.46, face: -1, pose: 'stand', look: [1, -0.2], turn: 0.4, expr: 'neutral', blinks: [T.binds + 1.3] });
        } },
      { at: T.armies, name: 'the armies fight on the board: a match in play on the big monitor (clip, real gameplay); you watch', in: 'cut',
        clips: [{ name: 't3_violet_v', rect: [100, 80, 1360, 765], srcIn: 30, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          MKA.clipStill(c, c.shot.clips[0], 't3_violet', { bezel: 'monitor' });
          tag(g, t, T.armies + 0.3, 'Crownfall · the armies on the board', 780, 950, VIOLET);
          hero(c, { x: 1720, y: 1012, s: 0.6, face: -1, look: [1, -0.4], turn: 0.4, expr: 'happy', blinks: [T.armies + 0.9] });
        } },
      // ---------------------------------------------------------------- L8 · the credits card, beside a duel
      { at: T.korv, name: 'the credits card: Korvenia 201 Meshy credits, Solforiz 174, beside a duel on the monitor (clip)', in: 'cut',
        clips: [{ name: 't3_duel_v', rect: [880, 110, 940, 529], srcIn: 2, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MKD.card(g, 90, 110, 700, 660, { title: 'MESHY CREDITS', band: TEAL });
          const rows = [['KORVENIA', 201, T.korv + 0.2, '#B23A3A'], ['SOLFORIZ', 174, Math.min(T.sol + 0.1, T.korv + 1.7), '#D99A2B']];   // Solforiz in by +1.7 s at the latest: the card holds both before the cut
          rows.forEach(([n, v, at, col], i) => {
            if (t < at) return; const y = 300 + i * 230, k = seg(t, at, at + 0.7, 'outCubic');
            slideIn(g, t, at, -40, 0, () => { MK.chip(g, n, 130, y, { px: 44, color: col, align: 'left' });
              text(g, String(Math.round(v * k)), 760, y + 4, { px: 120, weight: 900, color: INK, align: 'right' });
              text(g, 'credits', 140, y + 90, { px: 40, weight: 800, color: '#4A4F59' }); });
          });
          MKA.clipStill(c, c.shot.clips[0], 't3_duel', { bezel: 'monitor' });
          tag(g, t, T.korv + 0.4, 'their armies, in play', 1350, 730, VIOLET);
          hero(c, { x: 1350, y: 1060, s: 0.36, face: -1, pose: t > T.korv + 0.3 ? 'point' : 'stand', look: [1, -0.3], turn: 0.4, expr: 'happy', blinks: [T.korv + 1.4, T.sol + 0.8] });
        } },
      // ---------------------------------------------------------------- L8 · the honest card, beside the phoenix
      { at: T.wyvern, name: 'the honest card: Not Meshy: the wyvern and the phoenix (CC BY, other artists), credited in the game; the phoenix summon on the monitor (clip)', in: 'cut',
        clips: [{ name: 't3_phoenix_v', rect: [880, 110, 940, 529], srcIn: 3, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          slideIn(g, t, T.wyvern + 0.05, -40, 0, () => {
            MKD.card(g, 90, 110, 700, 700, { title: 'NOT MESHY', band: '#6A7180' });
            text(g, 'the wyvern', 130, 290, { px: 60, weight: 900 }); text(g, 'and the phoenix', 130, 370, { px: 60, weight: 900 });
          });
          slideIn(g, t, T.cc - 0.1, -40, 0, () => { MK.chip(g, 'CC BY', 130, 500, { px: 52, color: GREEN, align: 'left' }); text(g, 'models by other artists', 130, 600, { px: 46, weight: 800, color: '#4A4F59' }); });
          slideIn(g, t, T.credited - 0.1, -40, 0, () => { MK.star(g, 160, 712, 34); text(g, 'credited in the game', 214, 714, { px: 46, weight: 900, color: TEAL }); });
          MKA.clipStill(c, c.shot.clips[0], 't3_phoenix', { bezel: 'monitor' });
          tag(g, t, T.wyvern + 0.4, 'the phoenix · not Meshy', 1350, 730, '#6A7180');
          hero(c, { x: 1350, y: 1060, s: 0.36, face: -1, look: [1, -0.3], turn: 0.4, nod: FILM.nod(t, [T.credited + 0.4]) * 0.5, expr: 'neutral', blinks: [T.wyvern + 1.2, T.cc + 1.0] });
        } },
      // ---------------------------------------------------------------- L9 · free in the browser
      { at: T.free, name: 'free to play in the browser: a browser window playing the trailer (clip)', in: 'cut',
        clips: [{ name: 't3_trailer_v', rect: [150, 170, 1200, 675], srcIn: 60, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          browser(g, [150, 170, 1200, 675], 'crownfall · play free');
          MKA.clipStill(c, c.shot.clips[0], 't3_trailer', { bezel: 'none' });
          tag(g, t, T.free + 0.4, 'free · in the browser', 750, 960, ORANGE);
          hero(c, { x: 1660, y: 1030, s: 0.6, face: -1, pose: t > T.free + 0.5 ? 'point' : 'stand', look: [1, -0.3], turn: 0.4, expr: 'happy', blinks: [T.free + 1.1] });
        } },
      { at: T.desktop, name: 'on desktop and on mobile: a match on the desktop monitor, the phone capture beside it (two clips; the phone ends before its frame 72)', in: 'cut',
        clips: [{ name: 't3_violet_v', rect: [90, 120, 1040, 585], srcIn: 50, audio: false },
                { name: 't3_phone_v', rect: [1250, 300, 580, 242], srcIn: 0, audio: false, from: 0 }],
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          MKA.clipStill(c, c.shot.clips[0], 't3_violet2', { bezel: 'monitor' });
          phone(g, c.shot.clips[1].rect);
          MKA.clipStill(c, c.shot.clips[1], 't3_phone', { bezel: 'none' });
          tag(g, t, T.desktop + 0.1, 'desktop', 610, 790, TEAL);
          tag(g, t, T.desktop + 0.9, 'mobile', 1540, 604, TEAL);
          hero(c, { x: 1560, y: 1050, s: 0.38, face: -1, look: [1, -0.4], turn: 0.4, expr: 'happy', blinks: [T.desktop + 0.8] });
        } },
      // ---------------------------------------------------------------- L9 · the end card
      { at: T.card, name: 'end card: CROWNFALL · free in the browser · desktop & mobile · @MeshyAI · a film by Osita Miles; you wave', in: 'cut',
        push: { from: 1.0, to: 1.012, x: 960, y: 560, ease: 'linear' },
        draw(c) {
          const g = c.g, t = c.t, lt = t - T.card; MK.room(c);
          const X = 700;
          slideIn(g, t, T.card, 0, 30, () => MK.bigText(g, 'CROWNFALL', X, 300, { px: 150, color: GOLD }));
          slideIn(g, t, T.card + 0.3, 0, 24, () => text(g, 'free in the browser · desktop & mobile', X, 400, { px: 52, weight: 800, color: '#3A3F48', align: 'center' }));
          slideIn(g, t, T.card + 0.1, 0, 24, () => { text(g, 'Made with', X - 30, 520, { px: 56, weight: 900, color: INK, align: 'right' }); MK.chip(g, '@MeshyAI', X + 150, 522, { px: 56, color: VIOLET }); });
          slideIn(g, t, T.card + 0.9, 0, 24, () => text(g, 'a film by Osita Miles', X, 640, { px: 52, weight: 800, color: '#4A4F59', align: 'center' }));
          const wave = (lt > 0.4 && lt < 1.8) || (lt > 2.6 && lt < 3.4);
          hero(c, { x: 1560, y: 1012, s: 0.62, face: -1, pose: wave ? 'wave' : 'stand', phase: lt * 1.5, look: wave ? [0, 0] : [1, -0.2], turn: wave ? 0 : 0.3, expr: 'happy', blinks: [T.card + 2.2] });
        } },
    ],
  });
})();
