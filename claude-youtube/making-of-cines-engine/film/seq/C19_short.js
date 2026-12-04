/* C19 · WHERE IT FALLS SHORT ("So where does it fall short?" to "And that film is on hold.")
   The studio dims. You laugh at the D-Word on the big screen; the laptop gets what Claude gets: a contact sheet and a flat waveform
   with numbers. The voice experiment's two meters (42 of 42 words, speaker match 0.86 to 0.90) beside the before/after reel, and
   the ear that said no; the Q15 wide, small, passing its own checks (square on, symmetry, radial balance), a toy key turning in it.
   Q08's two refused rounds (about $10.67), dimmed. fal's "Exhausted balance" and the Gemini key's monthly cap; the money gauge on
   empty. The handbook on four branches, four thicknesses (lines of the skill on each). The Weight of Heaven's 274 lessons scroll
   past outside the book. The film can on the shelf, paused. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C19'));
  const { seg, clamp, lerp } = FILM;
  MK.add({ d_q15a: 'out/media/d/d_q15a.jpg', d_q08a_t1: 'out/media/d/d_q08a_t1.jpg', d_q08a_t2: 'out/media/d/d_q08a_t2.jpg', d_q08b_t1: 'out/media/d/d_q08b_t1.jpg', d_q08b_t2: 'out/media/d/d_q08b_t2.jpg',
    d_wf_dw_final: 'out/media/d/d_wf_dw_final.png', d_wf_voices_ba: 'out/media/d/d_wf_voices_ba.png', d_dw_contact: 'out/media/d/d_dw_contact.jpg' });
  const T = {
    a: MKD.chapter('C19'), short: W('fall short'),
    cant: W("Claude can't watch"), way: W('the way you do'), measures: W('It measures'),
    voices: W('The new voices'), better: W('measured better'), worse: W('sounded worse'),
    toy: W('The toy wide'), passed: W('passed every number'), number: W('number'),
    paid: W('Paid takes'), two: W('rounds of one scene'), refused: W('both refused'),
    money: W('The money ran out'), film: Wend('money ran out'), gemini: W('Gemini key'), cap: W('monthly cap'),
    drifted: W('The handbook has drifted'), branches: W('across branches'),
    lessons: W('lessons from The Weight'), yet: W("aren't in it yet"),
    hold: W('And that film is on hold'),
  };
  T.ten = W('about', { after: T.two });   // "about $10" (the number itself may be spelt either way)
  T.holdW = W('on hold', { after: T.hold });
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E', DIM = '#C8B49C';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.62, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 4) }, o));

  FILM.seq({
    id: 'C19', title: 'Where it falls short', chapter: 'Where it falls short', from: T.a, bg: DIM,
    sound(S) {
      S.cue('dim', T.a + 0.1, { x: 960 });
      S.cue('wrong', T.worse + 0.1, { x: 600 });
      S.cue('key_turn', T.toy + 0.2, { x: 1300 });
      S.cue('power_down', T.money + 0.3, { x: 1400 });
      S.cue('page_flip', T.lessons, { x: 900 });
    },
    shots: [
      // ---------------------------------------------------------------- the studio dims
      { at: T.a, name: 'the studio dims', in: { type: 'wipe', dir: 'right', color: '#7B7AA6' }, push: { from: 1.0, to: 1.05, x: 900, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; const d = seg(t, T.a + 0.2, T.short + 0.6, 'inOutSine');
          MKD.studio(c, { color: BG, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []), desk: q => MKD.headphones(q, 1010, 658, 0.52, { label: 'earshot' }) });
          hero(c, { x: 1730, y: 1012, s: 0.66, face: -1, look: [1, 0.1 - 0.3 * d], turn: 0.3, expr: d > 0.6 ? 'sad' : 'neutral', blinks: [T.a + 1.4] });
          MKD.dim(c, 0.42 * d);
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.85, 'Where it falls short', { x: 1200, y: 200, scale: 0.55 });
        } },
      // ---------------------------------------------------------------- you watch; Claude measures
      { at: T.cant, name: 'you laugh at the film on the big screen; the laptop gets a contact sheet and a flat waveform', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          MK.screen(g, 'dw_stan', 90, 110, 960, 540, { bezel: 'cinema', zoom: 1 + 0.04 * seg(t, T.cant, T.voices) });
          hero(c, { x: 560, y: 1075, s: 0.47, face: 1, pose: t > T.cant + 0.5 && t < T.measures ? 'hand_mouth' : 'stand', expr: t < T.measures ? 'happy' : 'neutral', look: [0.3, -1], turn: 0.1, blinks: [T.way + 0.3] });
          // what Claude gets
          const k = seg(t, T.measures - 0.3, T.measures + 0.3, 'outCubic');
          MKD.laptop(g, 1500, 1000, 640, 400, { screen: (q, sx, sy, sw, sh) => {
            MK.drawImg(q, MK.img.d_dw_contact, sx, sy, sw, sh * 0.68, 'cover');
            q.fillStyle = '#1F232B'; q.fillRect(sx, sy + sh * 0.68, sw, sh * 0.32); MKD.wave(q, 'd_wf_dw_final', sx + 16, sy + sh * 0.7, sw - 32, sh * 0.28, { color: '#7FC3CF' });
          } });
          if (k > 0) { g.save(); g.globalAlpha *= k; MK.chip(g, '24 stills', 1500, 180, { px: 48, color: C.TEAL_D }); MK.chip(g, '−15.3 LUFS · LRA 13.9', 1500, 290, { px: 48, color: C.TEAL_D }); g.restore(); }
        } },
      // ---------------------------------------------------------------- measured better, sounded worse
      { at: T.voices, name: 'the voice experiment: every meter up (42 of 42 words, 0.86 to 0.90); the author\'s ear says no', in: { type: 'wipe', dir: 'right', color: '#7B7AA6' }, push: { from: 1.0, to: 1.04, x: 800, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          MKD.card(g, 80, 80, 1240, 330, { title: 'old, then new · 13 lines', band: '#6A7180', bandH: 80, titlePx: 44 });
          MKD.wave(g, 'd_wf_voices_ba', 120, 190, 1160, 190, { color: C.TEAL_D });
          const mk = seg(t, T.better - 0.2, T.better + 0.4, 'outCubic');
          [['words read', '42 / 42'], ['speaker match', '0.86 → 0.90']].forEach(([n, v], i) => {
            const x = 80 + i * 640; g.save(); g.globalAlpha *= mk; MKD.card(g, x, 470, 600, 250, {});
            MKD.text(g, n, x + 40, 540, { px: 48, weight: 800, color: '#4A4F59' }); MKD.text(g, v, x + 40, 640, { px: 72, weight: 900 }); MKD.tick(g, x + 530, 630, 34); g.restore();
          });
          // the ear that decides
          MKD.popAt(g, t, T.worse, 1600, 470, () => { g.beginPath(); g.arc(1600, 470, 190, 0, 7); MKD.fs(g, '#FFFFFF', 4.6); MKD.ear(g, 1560, 480, 1.5, {}); MKD.cross(g, 1690, 380, 46); });
          hero(c, { x: 1600, y: 1080, s: 0.42, face: -1, pose: t > T.worse + 0.2 ? 'no' : 'stand', expr: t > T.worse ? 'firm' : 'neutral', look: [1, -0.4], turn: 0.3 });
        } },
      { at: T.toy, name: 'the Q15 wide, small: it passed its own checks (square on, symmetry, radial balance); a toy key turns in its side', in: 'cut', push: { from: 1.0, to: 1.05, x: 700, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          const sk = seg(t, T.toy, T.number + 0.4, 'inOutCubic'), w = lerp(1380, 900, sk), h = w * 946 / 2206;
          const x = 100, y = 110 + (1 - sk) * 40;
          MK.screen(g, 'd_q15a', x, y, w, h, { bezel: 'frame' });
          // the toy key in its side
          const kx = x + w + 14, ky = y + h / 2, rot = t * 3;
          if (sk > 0.2) { g.save(); g.globalAlpha *= seg(sk, 0.2, 0.5); g.translate(kx, ky); MKD.rr(g, 0, -14, 70, 28, 8); MKD.fs(g, '#C9A26B', 4); g.translate(80, 0); g.scale(Math.cos(rot) * 0.9 + 0.1 * Math.sign(Math.cos(rot) || 1), 1); g.beginPath(); g.ellipse(0, -52, 34, 46, 0, 0, 7); g.ellipse(0, 52, 34, 46, 0, 0, 7); MKD.fs(g, '#C9A26B', 4.6); g.restore(); }
          // Claude's own checks, all ticked (prompts/Q15.md: square on, symmetry, radial balance)
          ['square on', 'symmetry', 'radial balance'].forEach((n, i) => {
            const tt = T.passed + i * 0.25; if (t < tt) return; const yy = 140 + i * 130;
            MKD.slideIn(g, t, tt, 60, 0, () => { MK.chip(g, n, 1580, yy, { px: 48, color: C.TEAL }); MKD.tick(g, 1830, yy, 26); });
          });
          hero(c, { x: 1700, y: 1060, s: 0.5, face: -1, pose: 'think', expr: 'confused', look: [1, -0.5], turn: 0.3, blinks: [T.toy + 0.6] });
        } },
      // ---------------------------------------------------------------- paid takes refused
      { at: T.paid, name: 'Q08: two rounds of takes (A and B), about $10.67, both refused, dimmed', in: { type: 'wipe', dir: 'right', color: '#7B7AA6' }, push: { from: 1.0, to: 1.04, x: 900, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          const ims = [['d_q08a_t1', 0], ['d_q08a_t2', 0], ['d_q08b_t1', 1], ['d_q08b_t2', 1]];
          const off = seg(t, T.refused, T.refused + 0.6);
          ims.forEach(([n, r], i) => {
            const x = 90 + (i % 2) * 700, y = 110 + Math.floor(i / 2) * 400, w = 660, h = w * 432 / 992; const tin = T.paid + 0.1 + i * 0.12; if (t < tin) return;
            g.save(); g.globalAlpha *= seg(t, tin, tin + 0.3); MK.screen(g, n, x, y, w, h, { bezel: 'frame', dim: 0.62 * off }); g.restore();
            if (off > 0 && i % 2 === 1) { /* one cross per round */ }
          });
          ['round 1', 'round 2'].forEach((n, r) => { if (t < T.two + r * 0.35) return; MK.chip(g, n, 1650, 250 + r * 400, { px: 48, color: '#6A7180' }); if (off > 0) MKD.slideIn(g, t, T.refused + r * 0.2, 0, -30, () => MKD.cross(g, 1650, 350 + r * 400, 40)); });
          MKD.slideIn(g, t, T.ten - 0.1, 0, 40, () => { MKD.card(g, 560, 880, 400, 150, { fill: '#FFF3C4' }); MKD.text(g, '$10.67', 760, 955, { px: 76, weight: 900, align: 'center' }); });
          hero(c, { x: 1650, y: 1080, s: 0.36, face: -1, pose: t > T.refused ? 'hand_mouth' : 'stand', expr: t > T.refused ? 'sad' : 'neutral', look: [1, -0.3], turn: 0.3 });
        } },
      // ---------------------------------------------------------------- the money and the cap
      { at: T.money, name: 'fal: "Exhausted balance"; the Gemini key at its monthly cap; the money gauge on empty', in: 'cut', push: { from: 1.0, to: 1.04, x: 800, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          MKD.term(g, 80, 90, 1200, 520, { t, px: 40, rows: [
            { cmd: 'fal · Q13C take', at: T.money + 0.1, cps: 30 }, { out: 'Exhausted balance', at: T.film, color: '#F08C80', lit: t > T.film },
            { cmd: 'Gemini · a listening check', at: T.gemini - 0.2, cps: 40 }, { out: '429 · monthly spending cap', at: T.cap, color: '#F08C80', lit: t > T.cap } ] });
          // the gauge: full to empty
          const v = lerp(0.85, 0.0, seg(t, T.money + 0.2, T.film + 0.5, 'inOutCubic'));
          MKD.meter(g, 1560, 560, 280, { min: 0, max: 1, value: v, ticks: [{ v: 0, label: 'E' }, { v: 0.5 }, { v: 1, label: 'F' }], tickPx: 56, color: C.RED });
          MKD.text(g, '$', 1560, 680, { px: 72, weight: 900, align: 'center', color: '#4A4F59' });
          hero(c, { x: 560, y: 1080, s: 0.4, face: 1, pose: t > T.cap ? 'shrug' : 'stand', expr: t > T.film ? 'sad' : 'neutral', look: [0.5, -1], turn: 0.2 });
        } },
      // ---------------------------------------------------------------- the handbook on four branches
      { at: T.drifted, name: 'the handbook on four branches, four thicknesses (lines of the skill on each)', in: { type: 'wipe', dir: 'right', color: '#7B7AA6' }, push: { from: 1.0, to: 1.04, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#C9D3CF');
          // research/04 §2.2: main 4,224 lines; the AI-film branch 4,213; Oren's 4,898; the branch of The Prize That Became a Prison
          // (the Dawn Hunt documentary, ccr-1ecbd2a4) 4,065, plus the Tripo skill. Each row: the branch's name on a chip, its line
          // count under it, its book (thickness by lines) in the right column.
          const B = [['main', 4224, C.TEAL], ['the AI films', 4213, C.ORANGE], ['Oren', 4898, '#7D6BA8'], ['The Prize That Became a Prison', 4065, '#C2584F']];
          const gx = 120, gy = 300, ex = 560;
          line(g, gx, gy, gx + 200, gy, 12, INK); line(g, gx, gy, gx + 200, gy, 6, '#6A7180'); g.beginPath(); g.arc(gx, gy, 20, 0, 7); MKD.fs(g, '#FFFFFF', 4.6);
          B.forEach(([n, lines, col], i) => {
            const k = seg(t, T.drifted + 0.15 + i * 0.25, T.drifted + 0.75 + i * 0.25, 'outCubic'); if (k <= 0) return;
            const by = 200 + i * 220;
            g.beginPath(); g.moveTo(gx + 200, gy); g.bezierCurveTo(gx + 380, gy, gx + 340, by, lerp(gx + 200, ex, k), by); g.lineWidth = 12; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = col; g.stroke();
            if (k > 0.6) { g.save(); g.globalAlpha *= seg(k, 0.6, 1);
              MK.chip(g, n, ex + 10, by, { px: i >= 2 ? 40 : 44, color: col, align: 'left', upper: i >= 2 });   // a production's name in capitals; the branch and the group as written
              MKD.text(g, lines.toLocaleString('en-GB') + ' lines', ex + 22, by + 76, { px: 48, weight: 900 });
              MK.book(g, 1640, by + 100, 0.42, { base: true, pages: 9 + (lines - 4224) / 100, color: col });   // main as thick as the book on the shelf
              g.restore(); }
          });
        } },
      // ---------------------------------------------------------------- 274 lessons outside the book
      { at: T.lessons, name: 'The Weight of Heaven\'s 274 lessons scroll past, outside the book', in: 'cut', push: { from: 1.0, to: 1.03, x: 700, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#C9D3CF');
          const u = seg(t, T.lessons, T.hold - 0.1, 'inOutSine'), n = MKD.lessons.length, rowH = 62, x = 90, y = 90, w = 1120, h = 900;
          MKD.card(g, x, y, w, h, { title: 'LESSONS · The Weight of Heaven', band: '#5A5F6B', bandH: 84, titlePx: 44 });
          g.save(); MKD.rr(g, x + 8, y + 92, w - 16, h - 100, 14); g.clip();
          const top = u * (n * rowH - (h - 120));
          const i0 = Math.max(0, Math.floor(top / rowH) - 1), i1 = Math.min(n, i0 + Math.ceil(h / rowH) + 2);
          for (let i = i0; i < i1; i++) { const ry = y + 130 + i * rowH - top; MKD.text(g, String(i + 1), x + 90, ry, { px: 40, weight: 900, align: 'right', color: C.TEAL_D }); MKD.text(g, MKD.lessons[i], x + 120, ry, { px: 40, weight: 800, maxW: w - 160 }); }
          g.restore();
          const count = Math.min(n, Math.max(1, Math.round(u * n * 1.02 + 1)));
          MKD.text(g, String(count), 1560, 300, { px: 170, weight: 900, align: 'center', color: '#FFFFFF', outline: 18 });
          MKD.text(g, 'lessons', 1560, 410, { px: 56, weight: 900, align: 'center' });
          // the book, closed, beside them
          MK.book(g, 1560, 960, 0.75, { base: true, pages: 9 });
          if (t > T.yet) MKD.slideIn(g, t, T.yet, 0, -30, () => MKD.cross(g, 1720, 650, 34));
        } },
      // ---------------------------------------------------------------- on hold
      { at: T.hold, name: 'the film can on the shelf, The Weight of Heaven, paused', in: { type: 'fade', dur: 0.5 }, push: { from: 1.0, to: 1.08 },
        draw(c) {
          const g = c.g, t = c.t; c.camera({ x: 470, y: 238, zoom: 3.0 });   // close on the can at the shelf's end
          const S = MKD.studio(c, { color: BG, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []) });
          MKD.dim(c, 0.42);
          // the can (on the shelf since chapter 10) lit in the dim room, the pause over it
          const cn = S.can, cx = cn.x, cy = cn.y;
          g.save(); const gr = g.createRadialGradient(cx, cy, 10, cx, cy, 190); gr.addColorStop(0, 'rgba(255,236,200,0.55)'); gr.addColorStop(1, 'rgba(255,236,200,0)'); g.fillStyle = gr; g.fillRect(cx - 220, cy - 220, 440, 440); g.restore();
          MK.filmCan(g, cx, cy, cn.s); MKD.slideIn(g, t, T.hold + 0.3, 0, 14, () => MK.nameChip(g, 'The Weight of Heaven', cx - 10, S.shelf.y + 52, { px: 24, color: '#5A5F6B' }));
          MKD.popAt(g, t, T.holdW, cx + 30, cy - 62, () => MKD.pause(g, cx + 30, cy - 62, 24));
        } },
    ],
  });
})();
