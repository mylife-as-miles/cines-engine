/* C01 · THE HOOK ("Ninety seconds" to "make your own")
   The studio: the finished film plays on the dark monitor on the wall; a wall clock reads 05:08, and the deadline, 07:59, hangs
   under it as the voice names it. The counts land on the wall as they are named (12 sheets, 2 prompts, 2 x 45 s, the score in
   code), and the things they count drop onto the desk under the monitor: the twelve clean sheets fan out, the two prompt pages
   (K04, K05), the two takes as reels, Seedance 2.5 4K and CapCut on the desk's front, notes for the score. Then the first cut's
   old ending plays on the monitor (he turns his back and walks to the gate) while the clock spins to 07:36; a reviewer's window
   slides in and FAIL lands on it ("Verdict: FAIL as it stands", ai-film/one-more-christmas/design/REVIEWS.md); the deadline is
   ringed at "twenty minutes to go". Then the title lands on the studio wall, as at the end of the cold open.
   Times: 05:08 is the first commit (05:08:29), 07:36 the recut after the picture review (07:36:20), 07:59 the deadline (11:59 PM
   PST): research/01_one_more_christmas.md sections 0, 7 and 9. The old ending: beat 1 before the recut from 42.0 s; he turns at
   about 43.75 s and walks to the gate (read off its frames). Stills: tools/media/c01_03.sh. */
(function () {
  'use strict';
  const M = 'out/media/omc/c01_03/', SH = 'out/media/omc/sheets/';
  const SHEETS = ['C00_lineup', 'C01_gingerbread_sheet', 'C02_reindeer-officers_sheet', 'C03_reindeer-child_sheet', 'E01_village-side-street', 'E02_bakery-window',
    'E03_gate-and-hall-exterior', 'E04_banquet-hall-interior', 'P01_platter-and-picture-card', 'P02_red-gift', 'P03_chair', 'P04_cookies-and-bite'];
  const media = { a_old_42: M + 'old_42.jpg', a_old_last: M + 'old_last.jpg' };
  SHEETS.forEach(s => { media['a_sh_' + s] = SH + s + '.jpg'; });
  MK.add(media);
  MK.addClips({ omc_old_cut: { src: 'out/media/film/OMC_beat1_before_recut.mp4' } });   // also named in C07 (same source)
  const { W, Wend } = FILM.from(FILM.W('Ninety seconds'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('Ninety seconds'), morning: W('early morning'), deadline: W('deadline'), sheets: W('Twelve reference sheets'), sheetsW: W('sheets'), prompts: W('Two prompts'), promptsW: W('prompts'), takes: W('Two takes'),
    seedance: W('Seedance'), capcut: W('CapCut'), score: W('score'), code: W('code'), fortyfive: W('forty-five'), fourk: W('4K'), cut: W('cut'), first: W('The first finished cut'), wrong: W('wrong way'),
    reviewer: W('reviewer'), caught: W('caught it'), twenty: W('twenty minutes'), here: W("Here's how it was made"), own: W('make your own'),
  };
  const MON = [100, 100, 800, 450];   // the wall monitor (16:9), clear of the clock, the chair and the desk's things
  const CLK = [1095, 168];           // the wall clock's centre
  // the counts on the wall at right: [label, the word that names it]
  const COUNTS = [['12 SHEETS', T.sheetsW], ['2 PROMPTS', T.promptsW], ['2 × 45 s', T.fortyfive], ['SCORE IN CODE', T.code]];
  const CX = 1565, CY = [124, 216, 308, 400];
  const INK = MK.C.INK, RED = '#D9443B';

  // ---- local pieces (this chapter's only)
  const hm = m => { m = Math.floor(m); return String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
  // the wall clock: a dark digital clock, minutes since midnight
  function wallClock(g, x, y, mins, o) {
    o = o || {}; const w = 320, h = 132;
    g.save();
    MK.line(g, x, y - h / 2 - 30, x, y - h / 2, 5, INK); g.beginPath(); g.arc(x, y - h / 2 - 32, 7, 0, 7); MK.fs(g, '#8E96A0', 3);
    MK.rr(g, x - w / 2 + 8, y - h / 2 + 10, w, h, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, x - w / 2, y - h / 2, w, h, 22); MK.fs(g, '#2E323A', 4.6);
    MK.rr(g, x - w / 2 + 16, y - h / 2 + 14, w - 32, h - 28, 12); MK.fs(g, '#12151B', 2.6);
    if (o.glow > 0) { g.save(); g.globalAlpha *= o.glow; MK.rr(g, x - w / 2 + 16, y - h / 2 + 14, w - 32, h - 28, 12); g.fillStyle = 'rgba(255,200,97,0.18)'; g.fill(); g.restore(); }
    MK.text(g, hm(mins), x, y + 4, { px: 88, mono: true, w: 700, align: 'center', color: '#FFC861' });
    g.restore();
  }
  // the deadline: a red tag hanging under the clock, dropping in (k 0..1)
  function deadlineTag(g, x, y, k) {
    if (k <= 0) return; const e = FILM.ease.outBack(clamp(k, 0, 1), 1.4), sw = Math.sin(clamp(k, 0, 1) * 9) * (1 - clamp(k, 0, 1)) * 0.12;
    const w = 280, h = 150;
    g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(x, y - (1 - e) * 60); g.rotate(sw);
    MK.line(g, -70, -h / 2 - 34, -70, -h / 2, 4, INK); MK.line(g, 70, -h / 2 - 34, 70, -h / 2, 4, INK);
    MK.rr(g, -w / 2 + 8, -h / 2 + 10, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 18); MK.fs(g, RED, 4.6);
    MK.text(g, 'DEADLINE', 0, -h / 2 + 42, { px: 48, w: 900, align: 'center', color: '#FFFFFF' });
    MK.text(g, '07:59', 0, h / 2 - 44, { px: 60, mono: true, w: 700, align: 'center', color: '#FFE08A' });
    g.restore();
  }
  // a small print of a sheet (thin cream border), centred at (x, y), turned by a
  function miniPrint(g, key, x, y, w, h, a) {
    g.save(); g.translate(x, y); g.rotate(a);
    MK.rr(g, -w / 2 - 6 + 4, -h / 2 - 6 + 5, w + 12, h + 12, 4); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -w / 2 - 6, -h / 2 - 6, w + 12, h + 12, 4); MK.fs(g, '#F3E3C8', 3);
    MK.drawImg(g, MK.img[key], -w / 2, -h / 2, w, h, 'cover');
    g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.lineWidth = 2; g.strokeStyle = INK; g.stroke();
    g.restore();
  }
  // the twelve sheets fan out from a stack (k 0..1), standing on the desk at (cx, base)
  function fan(g, cx, base, k) {
    if (k <= 0) return; const e = FILM.ease.outCubic(clamp(k, 0, 1)), R = 330, pw = 132, ph = 74;
    g.save(); g.globalAlpha *= clamp(k * 4, 0, 1);
    SHEETS.forEach((s, i) => { const a = (i - 5.5) / 5.5 * 0.42 * e; miniPrint(g, 'a_sh_' + s, cx + Math.sin(a) * R, base - ph / 2 - 6 - Math.cos(a) * R + R, pw, ph, a); });
    g.restore();
  }
  // a prompt page standing on the desk (bottom at base), its name in the title band
  function page(g, x, base, name, rot, k) {
    if (k <= 0) return; const e = FILM.ease.outCubic(clamp(k, 0, 1)), w = 132, h = 172;
    g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(x, base - (1 - e) * 120); g.rotate(rot);
    MK.rr(g, -w / 2 + 6, -h + 7, w, h, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -w / 2, -h, w, h, 8); MK.fs(g, '#FFFFFF', 3.4);
    g.save(); MK.rr(g, -w / 2, -h, w, 62, 8); g.clip(); g.fillStyle = MK.C.TEAL; g.fillRect(-w / 2, -h, w, 62); g.restore();
    MK.line(g, -w / 2, -h + 62, w / 2, -h + 62, 3, INK);
    MK.text(g, name, 0, -h + 33, { px: 48, w: 900, align: 'center', color: '#FFFFFF' });
    for (let i = 0; i < 4; i++) MK.line(g, -w / 2 + 18, -h + 86 + i * 20, w / 2 - 18 - (i === 3 ? 40 : 0), -h + 86 + i * 20, 5, '#C9CED6');
    g.restore();
  }
  // a film reel standing on the desk (bottom at base), turning slowly once it lands
  function reel(g, x, base, k, t, spin) {
    if (k <= 0) return; const e = FILM.ease.outCubic(clamp(k, 0, 1)), r = 70;
    g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(x, base - r - (1 - e) * 120); g.rotate(spin * (t - 0) * 0.6);
    g.beginPath(); g.arc(0, 0, r, 0, 7); MK.fs(g, '#4A4F59', 4.6);
    g.beginPath(); g.arc(0, 0, r * 0.82, 0, 7); MK.fs(g, '#2B2F36', 2.6);
    for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5; g.beginPath(); g.arc(Math.cos(a) * r * 0.48, Math.sin(a) * r * 0.48, r * 0.2, 0, 7); MK.fs(g, '#8E96A0', 2.6); }
    g.beginPath(); g.arc(0, 0, r * 0.14, 0, 7); MK.fs(g, '#B8BEC6', 2.6);
    g.restore();
  }
  // an eighth note (a drawn shape, not a glyph), bobbing
  function note(g, x, y, s, k) {
    if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(x, y - (1 - FILM.ease.outCubic(clamp(k, 0, 1))) * 40); g.scale(s, s);
    g.beginPath(); g.ellipse(0, 0, 22, 16, -0.4, 0, 7); MK.fs(g, MK.C.ORANGE, 4);
    MK.line(g, 19, -6, 19, -86, 6, INK); g.beginPath(); g.moveTo(19, -86); g.quadraticCurveTo(46, -70, 40, -40); g.lineWidth = 6; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke();
    g.restore();
  }
  // a rubber stamp lands (as C07's): big and faint to its size, tilted
  function stamp(g, text, x, y, k, col) {
    if (k <= 0) return; const e = 1 - Math.pow(1 - Math.min(1, k), 3), s = 1 + 0.7 * (1 - e);
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.rotate(-0.14); g.scale(s, s);
    g.font = "900 84px 'Nunito', 'Inter', sans-serif"; const w = g.measureText(text).width + 70;
    g.beginPath(); g.roundRect(-w / 2, -58, w, 116, 16); g.fillStyle = 'rgba(255,255,255,0.92)'; g.fill(); g.lineWidth = 10; g.strokeStyle = col; g.stroke();
    g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 6); g.restore();
  }
  // a count chip drops onto the wall (as the style frame's)
  function countChip(g, label, x, y, k, color) {
    if (k <= 0) return; g.save(); g.globalAlpha *= Math.min(1, k * 3);
    MK.chip(g, label, x, y + (1 - k) * -30, { px: 52, color }); g.restore();
  }
  // the counted things on the desk (each drops in at its word; all there after)
  function deskThings(q, t) {
    const base = 770;   // the desk's top
    fan(q, 300, base, seg(t, T.sheets, T.sheets + 0.8));
    page(q, 560, base, 'K04', -0.05, seg(t, T.prompts, T.prompts + 0.4));
    page(q, 700, base, 'K05', 0.05, seg(t, T.prompts + 0.18, T.prompts + 0.58));
    reel(q, 860, base, seg(t, T.takes, T.takes + 0.4), t, 1); reel(q, 1020, base, seg(t, T.takes + 0.18, T.takes + 0.58), t, -1);
  }
  const clockAt = t => t < T.first ? 308 : lerp(308, 456, FILM.ease.inOutCubic(seg(t, T.first + 0.1, T.first + 1.7)));   // 05:08 -> 07:36

  FILM.seq({
    id: 'C01', title: 'The hook', chapter: 'The hook', from: T.open,
    sound(S) {
      S.cue('clock_tick', T.open + 0.4, { x: CLK[0] });
      COUNTS.forEach(([, t], i) => S.cue('card_land_' + (1 + i % 3), t + 0.1, { x: 1500 }));
      S.cue('clock_spin', T.first + 0.1, { x: CLK[0] });
      S.cue('stamp', T.caught + 0.05, { x: 1560 });
      S.cue('card_land_2', T.here + 0.12, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the studio: the film on the dark monitor, the clock at 05:08 and the deadline; the counts land on the wall and their things drop onto the desk; you watch', in: { type: 'cut' },
        clips: [{ name: 'omc_full', rect: MON, srcIn: 17.0, audio: false, poster: 'omc_face' }],
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { desk: true, chair: true, onDesk: (q) => deskThings(q, t) });
          MKC.clip(c, { bezel: 'monitor' });
          wallClock(g, CLK[0], CLK[1], clockAt(t), { glow: Math.max(1 - seg(t, T.open + 0.4, T.open + 1.2), seg(t, T.morning, T.morning + 0.2) * (1 - seg(t, T.morning + 0.8, T.morning + 1.4))) });   // it glows again at "early morning"
          deadlineTag(g, CLK[0], CLK[1] + 172, seg(t, T.deadline, T.deadline + 0.6));
          // Seedance 2.5 4K and CapCut on the desk's front, under the takes
          const sd = MKC.slideIn(t, T.fourk, 0.35), cc = MKC.slideIn(t, T.capcut, 0.35);
          if (sd > 0) { g.save(); g.globalAlpha *= Math.min(1, sd * 2); MK.chip(g, 'Seedance 2.5 4K', 556, 841 + (1 - sd) * 30, { px: 48, color: '#2B2F36' }); g.restore(); }
          if (cc > 0) { g.save(); g.globalAlpha *= Math.min(1, cc * 2); MK.chip(g, 'CapCut', 935, 841 + (1 - cc) * 30, { px: 48, color: '#2B2F36' }); g.restore(); }
          // the score: notes rise over the reels
          [[1080, 640, 0.8, 0], [1030, 560, 0.65, 0.15], [1100, 500, 0.55, 0.3]].forEach(([x, y, s, d], i) => note(g, x, y + FILM.wob(t, 0.5, 7 + i) * 6, s, seg(t, T.score + d, T.score + 0.4 + d)));
          COUNTS.forEach(([label, at], i) => countChip(g, label, CX, CY[i], seg(t, at, at + 0.35), i === 3 ? MK.C.ORANGE : MK.C.TEAL));
          const look = t < T.sheets ? [-1, -0.45] : t < T.score ? [-1, 0.25] : [-0.2, -1];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.sheets ? 'keen' : 'smile', look, turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'The hook', { x: 1560, y: 330 });
        } },
      { at: T.first, name: 'the first cut\'s old ending on the monitor (he turns his back and walks to the gate); the clock spins to 07:36; a reviewer\'s window, FAIL; the deadline ringed', in: { type: 'cut' },
        clips: [{ name: 'omc_old_cut', rect: MON, srcIn: 42.0, to: 3.08, audio: false, poster: 'a_old_42', hold: 'a_old_last' }],
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { desk: true, chair: true });   // the desk cleared: the label sits where the prompt pages stood
          MKC.clip(c, { bezel: 'monitor' });
          const lk = seg(t, T.cut, T.cut + 0.3);   // the monitor's label lands at "cut"
          if (lk > 0) { g.save(); g.globalAlpha *= lk; MK.chip(g, 'THE FIRST CUT', MON[0] + MON[2] / 2, MON[1] + MON[3] + 20 + 44 + (1 - lk) * 16, { px: 48, color: '#2B2F36' }); g.restore(); }
          const spin = seg(t, T.first + 0.1, T.first + 1.7);
          wallClock(g, CLK[0], CLK[1], clockAt(t), { glow: spin > 0 && spin < 1 ? 1 : 1 - seg(t, T.first + 1.7, T.first + 2.4) });
          deadlineTag(g, CLK[0], CLK[1] + 172, 1);
          MKC.ring(g, CLK[0], CLK[1] + 172, 190, 105, seg(t, T.twenty, T.twenty + 0.5), { color: '#FFD04A', lw: 10 });
          // the reviewer: a fresh Claude's window (never a face) slides in at "A reviewer"; FAIL lands on it at "caught it"
          const rk = seg(t, T.reviewer, T.reviewer + 0.45); if (rk > 0) {
            const e = 1 - Math.pow(1 - rk, 3);
            g.save(); g.globalAlpha *= Math.min(1, rk * 2.5); g.translate((1 - e) * 460, 0);
            MK.reviewer(g, 'r0', 1565, 214, 1.3, { role: 'REVIEWER', px: 48 }); g.restore();
          }
          stamp(g, 'FAIL', 1565, 206, seg(t, T.caught, T.caught + 0.22), RED);
          const mood = t < T.wrong ? 'keen' : t < T.caught ? 'doubt' : t < T.twenty ? 'wince' : 'oops';
          const look = t < T.reviewer ? [-1, -0.45] : t < T.twenty ? [-0.4, -1] : [-0.8, -1];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood, look, turn: 0.35 });
        } },
      { at: T.here, name: 'the title lands on the studio wall (the chair, the desk, you); you turn to us at "make your own"', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          const t = c.t;
          MKA.openingRoom(c, { hero: { look: t < T.own ? [0.5, -0.9] : [0.15, 0.05], turn: t < T.own ? 0.3 : 0.05, expr: t < T.own ? 'neutral' : 'happy', blinks: [T.here + 1.4] } });
          MKA.title(c, T.here, 1);
        } },
    ],
  });
})();
