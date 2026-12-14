/* C09 · WHAT WE'D KEEP ("What we'd keep:" to "He was welcomed as a guest." and the silence after it)
   A checklist fills, a row as the voice names it: references (the 12 sheets), locks ("Exactly three buttons."), fresh eyes (the
   three reviewers), music on the clock (the cues on the real cuts); you nod at each tick. What fell short: the 4K frame is the
   1080p frame made bigger (an upscale); the line-up sheet's small officer beside the take's tall one at 6.95 s; the clock at the
   last commit, 07:46:43, twelve minutes before the 07:59 deadline. Then the studio: "wanted", the platter and its picture card hung
   as a print where the monitor stands; "welcomed", the monitor plays the golden window. SILENCE 2 (4 s after "guest."): the window
   with its own score, the theme's last notes and the snow's F chord, the painted snow filling the frame; it ends at C10's line. */
(function () {
  'use strict';
  const M = 'out/media/omc/c08_10/';
  MK.add({ d_officer: M + 'd_officer.jpg', d_platter: M + 'd_platter.jpg', d_win_a: M + 'd_win_a.jpg', d_win_b: M + 'd_win_b.jpg', d_win_snow: M + 'd_win_snow.jpg',
    d_sheet_c01: 'out/media/omc/sheets/C01_gingerbread_sheet.jpg', d_sheet_officers: 'out/media/omc/sheets/C02_reindeer-officers_sheet.jpg' });
  MK.addClips({ omc_full: { src: 'out/media/film/OMC_full_90s.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('What we\'d keep'));
  const { seg, clamp } = FILM;
  const T = { open: W('What we\'d keep'), refs: W('references'), locks: W('Locks'), fresh: W('Fresh eyes'), music: W('Music on the'),
    short: W('What fell short'), k4: W('4K'), upscale: W('upscale'), p1080: W('1080p'), officer: W('one officer'), officerW: W('officer'),
    still: W('still runs'), tall: W('too tall'), commit: W('The last commit'), twelve: W('twelve minutes'), deadline: W('deadline'),
    wanted: W('He was wanted'), wantedW: W('wanted'), welcomed: W('He was welcomed'), welcomedW: W('welcomed'), guestEnd: Wend('guest') };
  T.next = FILM.W('One More Christmas', { after: T.open });
  // SILENCE 2: the window's own sound from q0 (after "guest.") to q1 (before C10's "One More Christmas"), its picture from "welcomed"
  T.q0 = T.guestEnd + 0.35; T.q1 = T.next - 0.25;
  const P = 84.9;                         // the film's second at q0: the theme's fifth note (85.37) next, the snow's F chord at 88.2
  const MON = [110, 90, 1088, 612];
  const MINT = '#DDEBDD', COOL = '#E4E9EF', WARM = '#EFE3D3', TEAL = '#3A8594', RED = '#D14A44', GREEN = '#2F8F4E', DARK = '#2B2F36', GREY = '#5A6472';
  const ROWS = [   // [label, the example, icon, at]
    ['REFERENCES', '12 sheets', 'sheet', T.refs], ['LOCKS', '“Exactly three buttons.”', 'lock', T.locks],
    ['FRESH EYES', '3 reviewers', 'review', T.fresh], ['MUSIC ON THE CLOCK', 'cues on the real cuts', 'clock', T.music]];
  const RY = [330, 490, 650, 810];
  function icon(g, kind, x, y) {
    if (kind === 'sheet') MKC.still(g, 'd_sheet_c01', x - 80, y - 45, 160, 90, { frame: 'photo' });
    else if (kind === 'lock') MKB.padlock(g, x, y + 14, 0.5, 1);
    else if (kind === 'review') MK.reviewer(g, 'fresh', x, y, 0.62, {});
    else if (kind === 'clock') MKF.clockFace(g, x, y, 52, { a: 7.75 });
  }
  function checkbox(g, x, y, k) {
    MKC.rr(g, x - 38, y - 38, 76, 76, 14); MKC.fs(g, '#FFFFFF', 4.6);
    if (k > 0) { g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); const u = clamp(k, 0, 1);
      const p = [[x - 22, y + 2], [x - 6, y + 20], [x + 26, y - 22]], L1 = 0.4;
      g.moveTo(p[0][0], p[0][1]);
      if (u < L1) g.lineTo(p[0][0] + (p[1][0] - p[0][0]) * u / L1, p[0][1] + (p[1][1] - p[0][1]) * u / L1);
      else { g.lineTo(p[1][0], p[1][1]); const v = (u - L1) / (1 - L1); g.lineTo(p[1][0] + (p[2][0] - p[1][0]) * v, p[1][1] + (p[2][1] - p[1][1]) * v); }
      g.lineWidth = 14; g.strokeStyle = GREEN; g.stroke(); g.restore(); }
  }
  // a chip landing at t0: a pop (MKC's: from 35%, settling), or with o.rise a quiet rise into place (to keep the pops few)
  function popChip(g, t, t0, text, x, y, o) {
    const k = seg(t, t0, t0 + (o.rise ? 0.4 : 0.32)); if (k <= 0) return null; const s = o.rise ? 1 : MKC.pop(k);
    g.save(); g.globalAlpha *= clamp(k * (o.rise ? 2 : 3), 0, 1); g.translate(x, y + (o.rise ? (1 - FILM.ease.outCubic(k)) * (y > 700 ? -26 : 26) : 0)); g.scale(s, s); const r = MK.chip(g, text, 0, 0, o); g.restore(); return r;
  }
  // the header over both shortfall shots: "What fell short" (t0 < 0: already there, no pop)
  const AMBER = '#C9761F';
  function shortHead(g, t, t0) { if (t0 < 0) MK.chip(g, 'WHAT FELL SHORT', 410, 118, { px: 56, color: AMBER }); else popChip(g, t, t0, 'WHAT FELL SHORT', 410, 118, { px: 56, color: AMBER }); }
  function popText(g, t, t0, text, x, y, o) {
    const k = seg(t, t0, t0 + 0.3); if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); g.translate(0, (1 - FILM.ease.outCubic(k)) * 24);
    MKC.text(g, text, x, y, o); g.restore();
  }
  // the studio for the film's two last sentences: the desk without the laptop, the author's chair (empty), you at the right
  function studio(c) { return MK.studio(c, { desk: { x: 80, y: 790, w: 1180 }, chair: { x: 1440, s: 0.9 } }); }

  FILM.seq({
    id: 'C09', title: 'What we\'d keep', chapter: 'What we\'d keep', from: T.open,
    sound(S) {
      ROWS.forEach(r => S.cue('check', r[3] + 0.4, { x: 150 }));
      S.cue('card_land_2', T.k4 + 0.05, { x: 1330 });
      S.cue('card_land_3', T.officerW + 0.05, { x: 1300 });
      S.cue('clock_tick', T.commit + 0.1, { x: 560 });
    },
    shots: [
      { at: T.open, name: 'the chapter card; the checklist fills a row a phrase: references (12 sheets), locks, fresh eyes (3 reviewers), music on the clock; you nod at each tick', in: { type: 'wipe', dir: 'right' },
        push: { from: 1.0, to: 1.02, x: 760, y: 600 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          ROWS.forEach(([label, ex, kind, at], i) => {
            const y = RY[i], k = MKC.slideIn(t, at, 0.4); if (k <= 0) { checkbox(g, 150, y, 0); return; }
            checkbox(g, 150, y, seg(t, at + 0.35, at + 0.6));
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); g.translate((1 - k) * -60, 0);
            icon(g, kind, 330, y);
            MKC.text(g, label, 460, y - 28, { px: 56, weight: 900, color: DARK });
            MKC.text(g, ex, 460, y + 36, { px: 48, weight: 700, color: GREY });
            g.restore();
          });
          MKC.hero(c, { x: 1640, y: 1010, s: 0.6, mood: 'smile', look: [1, 0.1], turn: 0.3, nod: 0.5 * FILM.nod(t, ROWS.map(r => r[3] + 0.45)) });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'What we\'d keep');
        } },
      { at: T.short, name: 'what fell short: the 4K frame is the 1080p frame made bigger, an upscale (3840×2160 from 1920×1080); you doubt it', in: { type: 'cut' },
        push: { from: 1.0, to: 1.02, x: 1100, y: 480 },
        draw(c) {
          MKC.bg(c, COOL); const g = c.g, t = c.t;
          // the same picture, only bigger: a lanczos upscale adds no detail (and the frame is drawn without blur, so it is not shown worse than it is)
          MKC.still(g, 'omc_bakery', 850, 170, 960, 540, { frame: 'photo' });
          shortHead(g, t, T.short);
          popChip(g, t, T.k4, '4K', 1330, 778, { px: 60, color: AMBER });   // amber: a shortfall, not a win
          popText(g, t, T.k4 + 0.15, '3840 × 2160', 1330, 868, { px: 48, weight: 800, color: GREY, align: 'center' });
          const sk = seg(t, T.upscale - 0.1, T.upscale + 0.25);
          if (sk > 0) MKC.still(g, 'omc_bakery', 110, 328, 400, 225, { frame: 'photo', k: sk });
          MKC.arrow(g, 540, 440, 820, 440, seg(t, T.upscale, T.upscale + 0.5, 'outCubic'), { color: '#FFD04A', bend: 0 });
          popChip(g, t, T.upscale + 0.1, 'UPSCALE', 680, 350, { px: 52, color: DARK, rise: true });
          popChip(g, t, T.p1080, '1080p', 310, 622, { px: 60, color: TEAL, rise: true });
          popText(g, t, T.p1080 + 0.15, '1920 × 1080', 310, 712, { px: 48, weight: 800, color: GREY, align: 'center' });
          MKC.hero(c, { x: 640, y: 1012, s: 0.5, face: 1, mood: t > T.upscale ? 'doubt' : 'keen', look: [1, -0.2], turn: 0.3 });
        } },
      { at: T.officer, name: 'the officers\' sheet (small, chubby) beside the take at 6.95 s: one officer runs past, too tall', in: { type: 'cut' },
        push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          MKC.bg(c, COOL); const g = c.g, t = c.t;
          const SH = [110, 300, 560, 317], TK = [760, 130, 1030, 579];
          MKC.still(g, 'd_sheet_officers', SH[0], SH[1], SH[2], SH[3], { frame: 'photo' });
          MKC.still(g, 'd_officer', TK[0], TK[1], TK[2], TK[3], { frame: 'photo' });
          const [tx, ty] = MKC.at('d_officer', TK[0], TK[1], TK[2], TK[3], {}, 0.765, 0.41);
          MKC.ring(g, tx, ty, 180, 242, seg(t, T.officerW, T.officerW + 0.45), { color: RED, lw: 9 });
          popChip(g, t, T.officerW, 'THE TAKE', TK[0] + TK[2] / 2, TK[1] + TK[3] + 60, { px: 52, color: DARK, rise: true });
          const [sx, sy] = MKC.at('d_sheet_officers', SH[0], SH[1], SH[2], SH[3], {}, 0.088, 0.475);
          MKC.ring(g, sx, sy, 52, 88, seg(t, T.still, T.still + 0.4), { color: '#5BAE6A', lw: 8 });
          popChip(g, t, T.still, 'THE SHEET', SH[0] + SH[2] / 2, SH[1] + SH[3] + 60, { px: 52, color: DARK, rise: true });
          popChip(g, t, T.tall, 'TOO TALL', 1560, 890, { px: 64, color: RED });
          shortHead(g, t, -1);
          MKC.hero(c, { x: 640, y: 1012, s: 0.42, face: 1, mood: t > T.tall ? 'oops' : 'keen', look: [1, -0.4], turn: 0.3 });
        } },
      { at: T.commit, name: 'the clock: the last commit at 07:46:43, twelve minutes swept red to the 07:59 deadline', in: { type: 'cut' },
        push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, COOL); const g = c.g, t = c.t, CX = 560, CY = 560, R = 300, a0 = 7 + 46.717 / 60, a1 = 7 + 59 / 60;
          MKF.clockFace(g, CX, CY, R, { a: a0, color: TEAL });
          const w = seg(t, T.twelve, T.deadline + 0.2, 'inOutCubic');
          if (w > 0) { const A = u => (u % 1) * Math.PI * 2 - Math.PI / 2; g.save(); g.beginPath(); g.moveTo(CX, CY); g.arc(CX, CY, R * 0.86, A(a0), A(a0 + (a1 - a0) * w)); g.closePath();
            g.fillStyle = 'rgba(209,74,68,0.35)'; g.fill(); g.lineWidth = 4; g.strokeStyle = RED; g.stroke(); g.restore(); }
          // the hands over the wedge (as MKF.clockFace draws them): the hour hand, the minute hand at the commit
          const ha = a0 / 12 * Math.PI * 2, ma = a0 * Math.PI * 2;
          MK.line(g, CX, CY, CX + Math.sin(ha) * R * 0.42, CY - Math.cos(ha) * R * 0.42, 14, '#1c1c1c');
          MK.line(g, CX, CY, CX + Math.sin(ma) * R * 0.68, CY - Math.cos(ma) * R * 0.68, 9, TEAL);
          g.beginPath(); g.arc(CX, CY, R * 0.08, 0, 7); g.fillStyle = '#1c1c1c'; g.fill();
          popChip(g, t, T.commit + 0.1, 'LAST COMMIT', 1380, 220, { px: 52, color: TEAL, rise: true });
          popText(g, t, T.commit + 0.3, '07:46:43', 1380, 345, { px: 110, weight: 900, color: DARK, align: 'center' });
          popChip(g, t, T.twelve, '12 MIN', 1380, 530, { px: 64, color: RED });
          popChip(g, t, T.deadline, 'DEADLINE', 1380, 715, { px: 52, color: DARK, rise: true });
          popText(g, t, T.deadline + 0.15, '07:59', 1380, 840, { px: 110, weight: 900, color: DARK, align: 'center' });
        } },
      { at: T.wanted, name: '"wanted": the studio, the platter and its picture card hung as a print where the monitor stands; WANTED', in: { type: 'cut' },
        push: { from: 1.0, to: 1.02, x: 900, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; studio(c);
          MKC.still(g, 'd_platter', MON[0], MON[1], MON[2], MON[3], { frame: 'photo' });
          popChip(g, t, T.wantedW, 'WANTED', 1530, 300, { px: 64, color: '#B5483F' });
          MKC.hero(c, { x: 1720, y: 1012, s: 0.62, mood: 'sober', look: [1, -0.2], turn: 0.35 });
        } },
      { at: T.welcomed, name: '"welcomed": the monitor plays the golden window; SILENCE 2: its own score, the theme\'s last notes, the snow\'s F chord', in: { type: 'cut' },
        clips: [{ name: 'omc_full', rect: MON, srcIn: P - (T.q0 - T.welcomed), to: T.q0 - T.welcomed, audio: false, poster: 'd_win_a' },
          { name: 'omc_full', rect: MON, srcIn: P, from: T.q0 - T.welcomed, to: T.q1 - T.welcomed, audio: true, gain: -2, fade: [0.3, 0.45], poster: 'd_win_b', hold: 'd_win_snow' }],
        draw(c) {
          const g = c.g, t = c.t; studio(c);
          MKC.clip(c, { bezel: 'monitor', stand: true });
          popChip(g, t, T.welcomedW, 'WELCOMED', 1530, 300, { px: 64, color: GREEN });
          MKC.hero(c, { x: 1720, y: 1012, s: 0.62, mood: 'smile', look: [1, -0.2], turn: 0.35, nod: 0.4 * FILM.nod(t, [T.welcomedW + 0.3, T.q0 + 2.2]) });
        } },
    ],
  });
})();
