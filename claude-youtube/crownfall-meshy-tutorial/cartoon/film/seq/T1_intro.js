/* T1 · CROWNFALL, THE ARMIES, STEP ONE (the reference), STEPS TWO AND THREE (image to 3D, smart topology)   L1 L2 L3
   The game running on the studio monitor; the three armies' lineups on three monitors; the step rail the hero walks;
   the ChatGPT lineup and the A-pose sheet; the sheet going into Meshy's image-to-3D and coming out as a wireframe, then
   the textured model with its settings card; the model in a phone. */
(function () {
  'use strict';
  const START = FILM.W('This is Crownfall');
  const { W } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const C = MKF.C, rr = MKD.rr, fs = MKD.fs, line = MKD.line, text = MKD.text, slideIn = MKD.slideIn;
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));

  MK.addClips({
    t1_game: { src: 'media/gp/four-kingdoms.mp4' },
    t1_kv_line: { src: 'media/tt/korvenia-lineup.mp4', loop: true },
    t1_sf_line: { src: 'media/tt/solforiz-lineup.mp4', loop: true },
    t1_kw_line: { src: 'media/tt/kwind09-lineup.mp4', loop: true },
    t1_wire: { src: 'media/tt/korvenia-k-wireframe.mp4', loop: true },
    t1_kv_turn: { src: 'media/tt/korvenia-k-turntable.mp4', loop: true },
    t1_sq_turn: { src: 'media/tt/solforiz-q-turntable.mp4', loop: true },
  });
  MK.add({ t1_game_st: 'media/st/four-kingdoms.jpg', t1_wire_st: 'media/st/korvenia-k-wireframe.jpg' });

  const T = {
    a: START, chess: W('chess where'), living: W('living army'), three: W('Three of its'), kv: W('Korvenia'), sf: W('Solforiz'),
    kw: W('Kwind-09'), meshy: W('built with Meshy'), here: W('Here is how'), step: W('step by step'),
    s1: W('Step one'), each: W('For each army'), chat: W('with ChatGPT'), acct: W('own account'), front: W('front-view'),
    apose: W('A-pose reference'), keeps: W('The A-pose keeps'), clear: W('clear for'), model3d: W('3D model'),
    s2: W('Steps two'), img: W('image to 3D'), smart: W('smart topology'), went: W('Each reference went'),
    t25: W('meshy-t2.5'), tri: W('fifteen thousand'), tex: W('textured by'), webp: W('WebP'), light: W('Light enough'), phone: W('phone browser'),
  };
  const STEPS = ['Reference', 'Image to 3D', 'Topology', 'Rig', 'Animate', 'Export', 'In the game'];

  // ---------------------------------------------------------------- local drawings
  function monitor(g, R, footY) {   // a stand under a dark monitor (MK.clipFrame draws the bezel)
    const [x, y, w, h] = R, cx = x + w / 2;
    MKD.poly(g, [cx - 40, y + h + 14, cx + 40, y + h + 14, cx + 56, footY - 16, cx - 56, footY - 16]); fs(g, '#4A4F59', 3.4);
    rr(g, cx - 150, footY - 24, 300, 26, 10); fs(g, '#3D414A', 3.4);
  }
  // a figure in A-pose (or T-pose) on a sheet: flat fill, ink outline
  function poseFig(g, cx, by, s, o) {
    o = o || {}; const col = o.color || '#8FA9C9', a = o.t ? 0 : (o.down ? 1.38 : 0.72);   // arm angle from horizontal (A-pose ~41 deg)
    g.save(); g.translate(cx, by); g.scale(s, s);
    const armL = 190, sh = -520, hip = -300;
    for (const sx of [-1, 1]) {   // legs apart
      g.beginPath(); g.moveTo(sx * 30, hip); g.lineTo(sx * 92, -6); g.lineWidth = 58; g.lineCap = 'round'; g.strokeStyle = '#1c1c1c'; g.stroke();
      g.lineWidth = 46; g.strokeStyle = col; g.stroke();
      const ex = sx * (70 + armL * Math.cos(a)), ey = sh + 10 + armL * Math.sin(a);
      g.beginPath(); g.moveTo(sx * 70, sh + 10); g.lineTo(ex, ey); g.lineWidth = 46; g.strokeStyle = '#1c1c1c'; g.stroke(); g.lineWidth = 34; g.strokeStyle = col; g.stroke();
    }
    rr(g, -86, sh - 10, 172, 250, 40); fs(g, col, 4.6);   // torso
    g.beginPath(); g.arc(0, sh - 80, 62, 0, Math.PI * 2); fs(g, col, 4.6);   // head
    g.restore();
  }
  function sheet(g, x, y, w, h, o) {
    o = o || {}; g.save(); rr(g, x + 10, y + 12, w, h, 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 10); fs(g, '#FFFDF6', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.strokeStyle = 'rgba(58,133,148,0.12)'; g.lineWidth = 2;
    for (let gx = x + 40; gx < x + w; gx += 40) line(g, gx, y, gx, y + h, 2, 'rgba(58,133,148,0.12)');
    for (let gy = y + 40; gy < y + h; gy += 40) line(g, x, gy, x + w, gy, 2, 'rgba(58,133,148,0.12)');
    g.restore();
    poseFig(g, x + w / 2, y + h - 40, (h - 80) / 640, o);
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + 50, { px: 40, color: o.labelColor || C.TEAL });
    g.restore();
  }
  function phone(g, R) {
    const [x, y, w, h] = R, b = 22;
    rr(g, x - b + 10, y - b * 2.6 + 12, w + 2 * b, h + b * 5.2, 44); g.fillStyle = 'rgba(28,28,28,0.25)'; g.fill();
    rr(g, x - b, y - b * 2.6, w + 2 * b, h + b * 5.2, 44); fs(g, '#23262D', 4.6);
    rr(g, x + w / 2 - 50, y - b * 1.7, 100, 16, 8); g.fillStyle = '#3B4049'; g.fill();
    g.fillStyle = '#0D0F13'; g.fillRect(x, y, w, h);
  }
  function rail(g, t, x0, x1, y, lit, k) {   // the seven steps on a rail
    const n = STEPS.length, gap = (x1 - x0) / (n - 1);
    line(g, x0, y, x0 + (x1 - x0) * k, y, 14, '#1c1c1c'); line(g, x0, y, x0 + (x1 - x0) * k, y, 7, C.TEAL);
    STEPS.forEach((s, i) => {
      const kk = clamp(k * (n - 1) - i + 1, 0, 1); if (kk <= 0) return;
      const x = x0 + i * gap, on = i < lit;
      g.save(); g.globalAlpha *= kk;
      g.beginPath(); g.arc(x, y, 40, 0, Math.PI * 2); fs(g, on ? C.ORANGE : '#FFFFFF', 4.6);
      text(g, String(i + 1), x, y + 2, { px: 44, weight: 900, color: on ? '#FFFFFF' : C.INK, align: 'center' });
      text(g, s, x, y + 90, { px: 36, weight: 800, color: C.INK, align: 'center' });
      g.restore();
    });
  }
  const chipIn = (g, t, t0, s, x, y, o) => slideIn(g, t, t0, (o && o.dx) || 0, 30, () => MK.chip(g, s, x, y, Object.assign({ px: 48 }, o || {})));

  // ---------------------------------------------------------------- layout
  const GAME_R = [150, 110, 1200, 675];
  const LINE_R = [[110, 260, 520, 292], [700, 260, 520, 292], [1290, 260, 520, 292]];
  const WIRE_R = [110, 150, 1040, 585];
  const PHONE_R = [1250, 230, 330, 586];

  FILM.seq({
    id: 'T1', title: 'Crownfall, the reference, image to 3D', chapter: 'How we made the armies', from: 0,
    shots: [
      // ---- L1: the game, running on the studio monitor
      { at: 0, name: 'the studio: Crownfall running on the monitor (gameplay, picture only); the hero watches', clips: [{ name: 't1_game', rect: GAME_R, srcIn: 0.5 }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          monitor(g, GAME_R, 1000);
          MKA.clipStill(c, c.shot.clips[0], 't1_game_st', { bezel: 'monitor' });
          chipIn(g, t, T.a + 0.3, 'CROWNFALL', GAME_R[0] + GAME_R[2] / 2, 60, { color: C.VIOLET, px: 52 });
          chipIn(g, t, T.chess, 'chess where every piece is a living army', GAME_R[0] + GAME_R[2] / 2, 906, { color: C.TEAL, px: 44 });
          hero(c, { x: 1620, y: 1040, s: 0.66, look: [-1, -0.3], turn: 0.45, expr: t > T.living ? 'happy' : 'neutral', pose: t > T.chess + 0.5 && t < T.three - 0.3 ? 'point' : 'stand', blinks: [T.a + 1.6, T.chess + 1.2] });
        } },
      // ---- three armies: three lineups on three monitors
      { at: T.three, name: 'three armies: Korvenia, Solforiz and Kwind-09, their lineups turning on three monitors; BUILT WITH MESHY',
        clips: LINE_R.map((R, i) => ({ name: ['t1_kv_line', 't1_sf_line', 't1_kw_line'][i], rect: R, srcIn: 0 })),
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#CFE3E6');
          text(g, 'Three armies', 960, 120, { px: 72, weight: 900, color: C.INK, align: 'center' });
          ['KORVENIA', 'SOLFORIZ', 'KWIND-09'].forEach((n, i) => {
            const R = LINE_R[i]; MK.clipFrame(c, c.shot.clips[i]);
            chipIn(g, t, [T.kv, T.sf, T.kw][i] - 0.1, n, R[0] + R[2] / 2, R[1] + R[3] + 74, { color: [C.RED, C.GOLD, C.VIOLET][i], upper: true });
          });
          const k = seg(t, T.meshy, T.meshy + 0.4, 'outBack');
          if (k > 0) { g.save(); g.translate(960, 820); g.scale(0.35 + 0.65 * k, 0.35 + 0.65 * k); g.globalAlpha *= clamp(k * 2, 0, 1);
            rr(g, -330, -62, 660, 124, 30); fs(g, C.ORANGE, 4.6); text(g, 'BUILT WITH MESHY', 0, 4, { px: 60, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore(); }
          hero(c, { x: 1700, y: 1070, s: 0.45, look: [-1, -0.4], turn: 0.5, expr: t > T.meshy ? 'happy' : 'neutral', pose: t > T.meshy + 0.2 ? 'arms_up' : 'stand', blinks: [T.three + 1.3] });
        } },
      // ---- step by step: the rail of seven steps, the hero walks it
      { at: T.here, name: 'the title and the rail of seven steps; the hero walks along it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 960, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          slideIn(g, t, T.here, 0, -30, () => {
            text(g, "HOW WE MADE CROWNFALL'S ARMIES", 960, 170, { px: 80, weight: 900, color: C.INK, align: 'center' });
            rr(g, 960 - 250, 232, 500, 96, 26); fs(g, C.ORANGE, 4.6); text(g, 'WITH MESHY', 960, 282, { px: 60, weight: 900, color: '#FFFFFF', align: 'center' });
          });
          rail(g, t, 220, 1700, 560, Math.floor(clamp((t - T.step) / 0.25, 0, 7)), seg(t, T.here + 0.3, T.step + 0.3, 'inOutCubic'));
          const wk = FILM.walk(t, T.step - 0.2, T.s1 - 0.1, 160, 400, { s: 0.5 });
          hero(c, { x: wk.x, y: 1040, s: 0.5, face: 1, pose: wk.moving ? 'walk' : 'stand', walk: wk.walk, expr: 'happy' });
        } },
      // ---- L2 step one: the reference. ChatGPT in the creator's own account draws a lineup
      { at: T.s1, name: 'step one: in the creator\'s own ChatGPT, a lineup; then one A-pose sheet per figure', in: { type: 'wipe', dir: 'right', color: C.TEAL },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E6DDF2');
          STAGE.chapterCard(c, T.s1 + 0.05, T.s1 + 1.8, 'Step 1 · The reference');
          const k = seg(t, T.each - 0.2, T.each + 0.3);
          MKA.card(g, 90, 300, 900, 560, { title: "ChatGPT · the creator's own account", color: '#4A4F59', k, titlePx: 40 }, (gg, x, y, w) => {
            const n = seg(t, T.each, T.chat + 0.8) * 2;
            MKA.rows(gg, x, y + 30, w, [
              { text: '> a lineup of the whole army', mono: true, px: 38 },
              { text: '  pawn · knight · bishop · rook · queen · king', px: 36 },
            ], { rh: 80, n });
            // the lineup: six small figures
            const lk = seg(t, T.chat + 0.4, T.acct + 0.4);
            for (let i = 0; i < 6; i++) { const kk = clamp(lk * 6 - i, 0, 1); if (kk <= 0) continue; gg.save(); gg.globalAlpha *= kk;
              poseFig(gg, x + 95 + i * 142, y + 440, (0.32 + i * 0.03) * 0.6, { color: ['#C76B5E', '#C76B5E', '#B98A44', '#7E8FA6', '#9C6FB5', '#D8B24C'][i] }); gg.restore(); }
          });
          // one A-pose sheet per figure, fanned
          for (let i = 0; i < 3; i++) slideIn(g, t, T.front + i * 0.25, 120, 0, () => {
            g.save(); g.translate(1340 + i * 120, 560); g.rotate(-0.06 + i * 0.06); g.translate(-1340 - i * 120, -560);
            sheet(g, 1110 + i * 120, 260, 360, 560, { color: ['#C76B5E', '#B98A44', '#7E8FA6'][i], label: i === 2 ? 'front view · A-pose' : null });
            g.restore(); });
          hero(c, { x: 1060, y: 1060, s: 0.42, face: 1, look: [1, -0.3], turn: 0.4, pose: t > T.front ? 'point' : 'stand', expr: 'neutral', blinks: [T.each + 1.0, T.front + 1.5] });
        } },
      { at: T.keeps, name: 'why the A-pose: arms and legs clear of the body (A-pose beside a T-pose and a relaxed pose)', in: { type: 'cut' }, push: { from: 1.0, to: 1.035, x: 760, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#CFE3E6');
          sheet(g, 160, 140, 520, 720, { color: '#8FA9C9', label: 'A-pose' });
          // the clear gaps, ringed
          const k = seg(t, T.clear - 0.4, T.clear + 0.2, 'outBack');
          if (k > 0) { g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); g.setLineDash([14, 10]); g.lineWidth = 6; g.strokeStyle = C.ORANGE;
            for (const [x, y, r] of [[300, 520, 70], [540, 520, 70], [420, 760, 60]]) { g.beginPath(); g.arc(x, y, r * (0.6 + 0.4 * k), 0, Math.PI * 2); g.stroke(); }
            g.restore(); chipIn(g, t, T.clear, 'arms and legs clear', 420, 960, { color: C.ORANGE }); }
          const d = seg(t, T.keeps + 0.5, T.keeps + 1.0);
          if (d > 0) { g.save(); g.globalAlpha *= d; sheet(g, 820, 300, 380, 520, { color: '#B9B0A2', label: 'arms down', labelColor: C.GREY, down: true });
            g.restore(); }
          MKA.card(g, 1260, 300, 520, 300, { title: 'for the 3D model', color: C.TEAL, k: seg(t, T.model3d - 0.6, T.model3d) }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 20, w, [{ text: 'no arm fused to the body' }, { text: 'no legs welded together' }], { rh: 90, px: 38 }); });
          hero(c, { x: 1540, y: 1060, s: 0.45, face: -1, look: [-1, -0.2], turn: 0.4, pose: 'explain', expr: 'happy', blinks: [T.keeps + 1.4] });
        } },
      // ---- L3 steps two and three: image to 3D with smart topology
      { at: T.s2, name: 'steps two and three: the A-pose sheet goes into Meshy image-to-3D; smart topology', in: { type: 'wipe', dir: 'right', color: C.ORANGE },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          STAGE.chapterCard(c, T.s2 + 0.05, T.s2 + 1.8, 'Steps 2 & 3 · Image to 3D');
          // the machine
          const mx = 760, my = 380, mw = 420, mh = 380;
          rr(g, mx + 12, my + 14, mw, mh, 30); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
          rr(g, mx, my, mw, mh, 30); fs(g, '#2E323A', 4.6);
          rr(g, mx + 40, my + 40, mw - 80, 90, 20); fs(g, C.ORANGE, 3.4); text(g, 'MESHY', mx + mw / 2, my + 88, { px: 56, weight: 900, color: '#FFFFFF', align: 'center' });
          text(g, 'image-to-3D', mx + mw / 2, my + 190, { px: 42, weight: 800, color: '#E8ECF2', align: 'center' });
          const sp = (t - T.s2) * 3; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(mx + 120 + i * 90, my + 290, 26, 0, Math.PI * 2); fs(g, i === Math.floor(sp) % 3 ? '#FFE08A' : '#4A4F59', 3.4); }
          // the sheet slides in from the left and into the slot
          const u = seg(t, T.img - 0.3, T.img + 0.8, 'inOutCubic');
          g.save(); g.globalAlpha *= 1 - seg(t, T.img + 0.6, T.img + 0.8); sheet(g, lerp(150, 560, u), 360, 280, 420, { color: '#C76B5E', label: u < 0.2 ? 'A-pose reference' : null }); g.restore();
          // out comes a wireframe print
          const o = seg(t, T.img + 0.9, T.smart + 0.2, 'outBack');
          if (o > 0) { g.save(); g.globalAlpha *= clamp(o * 2, 0, 1); MKF.pic(g, 't1_wire_st', lerp(1180, 1290, o), 360, 500, 282, { zoom: 1.2 }); g.restore(); }
          chipIn(g, t, T.smart, 'smart topology', 1440, 740, { color: C.TEAL });
          hero(c, { x: 1700, y: 1060, s: 0.42, face: -1, look: [-1, -0.2], turn: 0.4, pose: t > T.smart ? 'point' : 'think', expr: t > T.smart ? 'happy' : 'neutral', blinks: [T.s2 + 2.2] });
        } },
      { at: T.went, name: 'the wireframe turning on the monitor; the settings card fills: meshy-t2.5, ~15k triangles', clips: [{ name: 't1_wire', rect: WIRE_R, srcIn: 0 }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#CFE3E6');
          MK.clipFrame(c, c.shot.clips[0], { label: 'Meshy image-to-3D' });
          MKA.card(g, 1240, 150, 600, 470, { title: 'Settings', color: C.TEAL, k: seg(t, T.went, T.went + 0.4) }, (gg, x, y, w) => {
            const rows = [{ text: 'model  meshy-t2.5', mono: true, lit: t > T.t25 && t < T.tri }, { text: 'smart topology  on', mono: true }, { text: '~15,000 triangles', mono: true, lit: t > T.tri }];
            MKA.rows(gg, x, y + 20, w, rows, { rh: 96, px: 38, n: 1 + seg(t, T.t25 - 0.2, T.t25 + 0.2) + seg(t, T.tri - 0.3, T.tri) });
          });
          const k = seg(t, T.tri, T.tri + 0.5, 'outBack');
          if (k > 0) { g.save(); g.translate(1540, 790); g.scale(0.35 + 0.65 * k, 0.35 + 0.65 * k); text(g, '15k', 0, 0, { px: 150, weight: 900, color: C.ORANGE, align: 'center' }); text(g, 'triangles per figure', 0, 110, { px: 40, weight: 800, color: C.INK, align: 'center' }); g.restore(); }
        } },
      { at: T.tex, name: 'textured: the Korvenia king turning, meshy-n1, a 2K WebP base colour', clips: [{ name: 't1_kv_turn', rect: WIRE_R, srcIn: 0 }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#CFE3E6');
          MK.clipFrame(c, c.shot.clips[0], { label: 'textured · Korvenia king' });
          MKA.card(g, 1240, 150, 600, 470, { title: 'Texture', color: C.ORANGE }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 20, w, [{ text: 'meshy-n1', mono: true, lit: t < T.webp }, { text: '2K WebP', mono: true, lit: t > T.webp }, { text: 'base colour', mono: true }], { rh: 96, px: 40, n: 1 + 2 * seg(t, T.webp - 0.3, T.webp + 0.3) });
          });
          hero(c, { x: 1560, y: 1070, s: 0.42, face: -1, look: [-1, -0.4], turn: 0.45, pose: 'stand', expr: 'happy', blinks: [T.tex + 1.1] });
        } },
      { at: T.light, name: 'light enough for a phone browser: the Solforiz queen turning inside a phone', clips: [{ name: 't1_sq_turn', rect: PHONE_R, srcIn: 0 }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          phone(g, PHONE_R);
          slideIn(g, t, T.light, -60, 0, () => { text(g, 'Light enough for', 160, 400, { px: 76, weight: 900, color: C.INK }); text(g, 'a phone browser', 160, 500, { px: 76, weight: 900, color: C.ORANGE }); });
          chipIn(g, t, T.phone, '~15k triangles · 2K texture', 520, 640, { color: C.TEAL });
          hero(c, { x: 820, y: 1060, s: 0.42, face: 1, look: [1, -0.3], turn: 0.4, pose: 'point', expr: 'happy', blinks: [T.light + 0.9] });
        } },
    ],
  });
})();
