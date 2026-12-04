/* C06 · LOOK AND CAMERA ("Osita's bible sets the look" to "a person near the lens")
   The bible's own page "Light above, heavy below"; the white cathedral above the dark valley; five accents, each with its
   owner from the film; two empty director's chairs (a camera, a book) and an empty frame between them: the method, never a
   frame; a small figure in a huge frame; a ship's crane setting a load on a quay; twelve compositions drawn in the kit; the
   Q14 board, one composition a shot and a person in each; the hall plays; three critics, 240 frames each, all thumbs down;
   the standard (one light, no look into the lens); the wheel wide designed square on, ticked, then a toy on a table; its plan
   view; the toy beside the film's own deep frame; the plan redrawn with a shoulder near the lens.
   No frame from any other film appears: every reference to Villeneuve and Cameron is a diagram in the kit. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  MK.add({
    b_bible2: 'out/media/b/bible-02.jpg', b_bible2t: 'out/media/b/bible-02_title.jpg', b_q01: 'out/media/b/q01_in.jpg', b_vale_relit: 'out/media/b/vale_relit.jpg',
    b_collar2: 'out/media/b/v_collar.jpg', b_seal: 'out/media/b/v_seal.jpg', b_vale2: 'out/media/b/v_vale.jpg', b_lamp: 'out/media/b/v_lamp.jpg', b_dusk: 'out/media/b/v_dusk.jpg',
    b_q14board: F + 'design/boards/Q14_board.jpg', b_hall: 'out/media/b/v_181.jpg', b_q15a: 'out/media/b/q15a.jpg', b_q15a_in: 'out/media/b/q15a_in.jpg', b_depth: 'out/media/b/v_depth.jpg',
  });
  MK.addClips({ b_v32: { src: F + 'out/review/film_v32a_full.mp4' }, b_q01_t1: { src: F + 'out/takes/Q01_t1.mp4' }, b_q15a_t1: { src: F + 'out/takes/Q15A_t1.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('ositas bible sets'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('ositas bible sets'), light: W('light above'), heavy: W('heavy below'), accent: W('each accent colour'),
    camera: W('for the camera'), denis: W('denis villeneuve'), story: W('for the storytelling'), cameron: W('james cameron'), borrow: W('borrow the method'), never: W('never copy a frame'),
    small: W('from one a small figure'), weight: W('from the other'), real: W('real weight'), reels: W('composition reels'), since: W('since then'), names: W('names one composition'),
    person: W('and every shot has a person'), reason: W('written reason'), midway: W('midway'), pass: W('does this pass'),
    critics: W('three independent critics'), frames: W('of his frames'), said: W('all three said no'), rules: W('their rules became'), onelight: W('one light plan'), nobody: W('nobody looks into'),
    end: W('at the very end'), square: W('square on'), measure: W('it passed every measurement'), osaid: W('osita said it looked'), toy: W('it looked like a toy'), toyW: W('toy'), nothing: W('nothing stood in front'), front: W('in front of anything'),
    copy: W('copy this'), depth: W('depth before symmetry'), fore: W('a foreground'), angle: W('an angle'), near: W('a person near the lens'),
  };
  T.next = FILM.W('ositas order');
  const BG = '#C9D6E3', BG2 = '#D7E2EA', STAGEBG = '#E9DCC4', DARK = '#2B2F36';
  // the five accents (design/DECISIONS.md), each with the thing in the film it belongs to
  const ACCENTS = [['#C8A45A', 'GOLD', 'COLLAR · CUP', 'b_collar2'], ['#9E2A22', 'SEAL RED', 'HER SEAL', 'b_seal'], ['#5D7A4A', 'VALE GREEN', 'SARN VALE', 'b_vale2'],
    ['#E0A050', 'LAMP AMBER', 'THE LAMP', 'b_lamp'], ['#D98A3D', 'DUSK AMBER', 'THE DUSK', 'b_dusk']];
  const COMPS = ['symmetry', 'leading', 'depth', 'thirds', 'negative', 'frame', 'shoulder', 'silhouette', 'spiral', 'diagonal', 'triangle', 'radial'];
  // the Q14 board (1980 x 910) drawn at x 60, y 110, 1800 wide: its five panels, the composition each names, where its people are
  const QB = { x: 60, y: 110, s: 1800 / 1980 };
  const QP = [[16, 86, 640, 271, 'SYMMETRY', [336, 318, 260, 40]], [670, 86, 640, 252, 'LEADING LINES', null], [1324, 86, 640, 271, 'DEPTH · OVER THE SHOULDER', [1560, 250, 110, 110]],
    [16, 490, 640, 272, 'FRAME IN A FRAME', [335, 640, 120, 90]], [670, 490, 640, 272, 'SILHOUETTE', [990, 675, 300, 60]]];
  const qb = (x, y) => [QB.x + x * QB.s, QB.y + y * QB.s];

  FILM.seq({
    id: 'C06', title: 'Look and camera', chapter: 'Look and camera', from: T.open,
    sound(S) {
      S.cue('page_flip', T.open + 0.2, { x: 700 });
      S.cue('card_land_1', T.camera + 0.1, { x: 600 }); S.cue('card_land_2', T.story + 0.1, { x: 1300 }); S.cue('wrong', T.never + 0.2, { x: 960 });
      S.cue('thud', T.real + 0.2, { x: 1100 }); S.cue('chalk_x', T.reason, { x: 1500 });
      S.cue('wrong', T.said + 0.05, { x: 960 }); S.cue('typing', T.end + 0.4, { x: 1500 });
      S.cue('ding', T.measure + 0.3, { x: 1500 }); S.cue('ding', T.measure + 0.65, { x: 1500 }); S.cue('ding', T.measure + 1.0, { x: 1500 });
      S.cue('boing', T.toyW, { x: 960 }); S.cue('whoosh', T.depth, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the bible\'s own page, "Light above, heavy below"; you read it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 700, y: 520 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t; const sl = MKB.slide(t, T.open + 0.1, 0.5, 120);
          MKB.photo(g, 'b_bible2', 120, 330 + sl.d, 520, 673, { rot: -3, a: sl.a, border: 6 });
          const s2 = MKB.slide(t, T.open + 0.7, 0.5, 80);
          MKB.photo(g, 'b_bible2t', 560, 380 + s2.d, 1000, 233, { rot: 1, a: s2.a, border: 8 });
          MKB.hero(c, { x: 1640, y: 1020, s: 0.6, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.2], turn: 0.45 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Look and camera', { x: 960, y: 175, scale: 0.6 });
        } },
      { at: T.light, name: 'light above (Q01, the cathedral; picture only), heavy below (the valley under the mass, relit)', in: 'cut',
        clips: [{ name: 'b_q01_t1', rect: [430, 64, 1060, 462], srcIn: 0.5, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_q01', { bezel: 'none' });
          const sl = MKB.slide(t, T.heavy - 0.15, 0.4, 90);
          MKB.photo(g, 'b_vale_relit', 430, 546 + sl.d, 1060, 455, { border: 0, a: sl.a, zoom: lerp(1.0, 1.05, seg(t, T.heavy, T.accent)) });
        } },
      { at: T.accent, name: 'five accents, each with the one thing it belongs to', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          ACCENTS.forEach(([hex, nm, owner, img], i) => {
            const sl = MKB.slide(t, T.accent + 0.15 + i * 0.45, 0.45, 120); if (!sl.on) return; const x = 90 + i * 356, y = 210 + sl.d;
            g.save(); g.globalAlpha *= sl.a;
            MKB.photo(g, img, x, y, 320, 140, { border: 8 });
            MKB.rr(g, x, y + 190, 320, 300, 22); MKB.ink(g, hex, 4.6);
            MKB.text(g, nm, x + 160, y + 300, { px: 44, weight: 900, color: '#FFFFFF', outline: true, maxW: 290 });
            MKB.text(g, hex, x + 160, y + 380, { px: 38, weight: 700, font: MKB.MONO, color: '#FFFFFF', maxW: 290 });
            MKB.text(g, owner, x + 160, y + 570, { px: 46, weight: 900, color: '#2D3340', maxW: 330 });
            g.restore();
          });
        } },
      { at: T.camera, name: 'two empty director\'s chairs: a camera on one back, a book on the other; an empty frame between them', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.06, x: 960, y: 560 },
        draw(c) {
          MKB.bg(c, STAGEBG); const g = c.g, t = c.t;
          g.fillStyle = '#D2BE9C'; g.fillRect(0, 880, 1920, 200); g.beginPath(); g.moveTo(0, 880); g.lineTo(1920, 880); g.lineWidth = 4.6; g.strokeStyle = MKB.INK; g.stroke();
          const a = MKB.slide(t, T.camera, 0.5, -200), b = MKB.slide(t, T.story, 0.5, 200);
          g.save(); g.globalAlpha *= a.a; MKB.chair(g, 380 + a.d, 960, 1.2, { icon: 'camera', cloth: '#3A8594' }); g.restore();
          if (b.on) { g.save(); g.globalAlpha *= b.a; MKB.chair(g, 1540 + b.d, 960, 1.2, { icon: 'book', cloth: '#EC9547' }); g.restore(); }
          const f = seg(t, T.borrow - 0.1, T.borrow + 0.4, 'outCubic');
          if (f > 0) { g.save(); g.globalAlpha *= f; MKB.rr(g, 660, 300, 600, 261, 10); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fill(); g.setLineDash([22, 16]); g.lineWidth = 7; g.strokeStyle = '#2D3340'; g.stroke(); g.setLineDash([]);
            MKB.text(g, 'the method', 960, 640, { px: 56, weight: 900, color: '#2D3340' }); g.restore(); }
          const x = seg(t, T.never + 0.1, T.never + 0.4); if (x > 0) MKB.icon(g, 'cross', 960, 430, 2.2 * (0.6 + 0.4 * x), { a: x });
        } },
      { at: T.small, name: 'from one: a small figure in a huge frame (a diagram)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.12, x: 740, y: 650 },
        draw(c) {
          MKB.bg(c, '#DDE5EA'); const g = c.g;
          MKB.diagram(g, 'vast', 120, 160, 1680, 731, { figScale: 1.4 });
          MKB.chair(g, 1660, 1040, 0.32, { icon: 'camera', cloth: '#3A8594' });
        } },
      { at: T.weight, name: 'from the other: real weight, a ship\'s crane setting a load down on a quay', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 1100, y: 600 },
        draw(c) {
          MKB.bg(c, '#E4EEF2'); const g = c.g, t = c.t;
          const k = seg(t, T.weight + 0.1, T.reels - 0.1);
          MKB.crane(g, 860, 700, 1.0, k);
          MKB.chair(g, 1720, 1040, 0.32, { icon: 'book', cloth: '#EC9547' });
        } },
      { at: T.reels, name: 'twelve compositions, drawn in the kit (from the reels the author sent)', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          COMPS.forEach((kd, i) => {
            const col = i % 4, row = Math.floor(i / 4), k = seg(t, T.reels + 0.1 + i * 0.08, T.reels + 0.45 + i * 0.08, 'outCubic'); if (k <= 0) return;
            const x = 80 + col * 445, y = 70 + row * 330 + (1 - k) * 40;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.diagram(g, kd, x, y, 400, 220, { label: MKB.DIA_NAMES[kd], labelPx: 42, labelGap: 46 }); g.restore();
          });
        } },
      { at: T.since, name: 'the Q14 board: five shots, one composition each; then the person in each frame circled, shot 2\'s reason boxed', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          MKB.bg(c, '#1C1F25'); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q14board', QB.x, QB.y, 1800, 827, { border: 0 });
          QP.forEach(([px, py, pw, ph, name, fig], i) => {
            const k = seg(t, T.since + 0.5 + i * 0.45, T.since + 0.85 + i * 0.45, 'outCubic'); if (k > 0) {
              const [x, y] = qb(px, py); g.save(); g.globalAlpha *= k; MK.chip(g, name, x + 16, y + 40, { px: 38, align: 'left', color: '#EC9547' }); g.restore(); }
            const f = seg(t, T.person + 0.2 + i * 0.35, T.person + 0.5 + i * 0.35); if (f > 0 && fig) {
              const [cx, cy] = qb(fig[0], fig[1]); g.save(); g.globalAlpha *= f; g.beginPath(); g.ellipse(cx, cy, fig[2] * QB.s * 0.6 + 14, fig[3] * QB.s * 0.6 + 14, 0, 0, Math.PI * 2 * f); g.lineWidth = 8; g.strokeStyle = '#7CE38B'; g.stroke(); g.restore(); }
          });
          const r = seg(t, T.reason - 0.1, T.reason + 0.3); if (r > 0) { const [x, y] = qb(1326, 506); g.save(); g.globalAlpha *= r; MKB.rr(g, x, y, 350 * QB.s, 100 * QB.s, 10); g.lineWidth = 7; g.strokeStyle = '#FFE08A'; g.stroke(); g.restore(); }
        } },
      { at: T.midway, name: 'the hall plays (cut v32, 3:01; picture only); you wonder: does it pass?',
        clips: [{ name: 'b_v32', rect: [90, 150, 1300, 566], srcIn: 181.0, audio: false }],
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_hall', { bezel: 'frame', label: 'THE HALL' });
          MKB.hero(c, { x: 1660, y: 1010, s: 0.6, face: -1, pose: 'think', expr: 'confused', look: [1, -0.1], turn: 0.4 });
          if (t > T.pass) { const k = seg(t, T.pass, T.pass + 0.4, 'outCubic'); MKB.text(g, '?', 1660, 330 - 30 * k, { px: 150, weight: 900, color: '#FFE08A', outline: true, a: k }); }
        } },
      { at: T.critics, name: 'three critics (light, frame, cut), about 240 of his frames each (grey: never shown); their scores; all three thumbs down', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const CR = [['LIGHT', 'friend', '4.5', '5'], ['FRAME', 'boss', '5', '4'], ['CUT', 'coworker', '4.5', '3.5']];
          CR.forEach(([nm, who, hall, yard], i) => {
            const cx = 360 + i * 600, sl = MKB.slide(t, T.critics + 0.15 + i * 0.3, 0.45, 100); if (!sl.on) return;
            g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d);
            MKB.rr(g, cx - 230, 70, 460, 470, 22); MKB.ink(g, '#FFFFFF', 4.6);
            MKB.rr(g, cx - 230, 70, 460, 92, 22); MKB.ink(g, '#2D3340', 4.6);
            MKB.text(g, nm, cx, 118, { px: 60, weight: 900, color: '#FFFFFF' });
            for (let j = 0; j < 8; j++) { const fx = cx - 200 + (j % 4) * 102, fy = 186 + Math.floor(j / 4) * 58; MKB.rr(g, fx, fy, 92, 46, 4); MKB.ink(g, ['#B9BFC7', '#A7AEB7', '#C7CCD2'][j % 3], 2.4); }
            MKB.text(g, '× 240', cx + 150, 330, { px: 44, weight: 900, color: '#6A7180', align: 'right' });
            MKB.text(g, 'HALL', cx - 190, 410, { px: 48, weight: 800, align: 'left', color: '#4A4F59' }); MKB.text(g, hall, cx + 190, 410, { px: 60, weight: 900, align: 'right' });
            MKB.text(g, 'YARD', cx - 190, 488, { px: 48, weight: 800, align: 'left', color: '#4A4F59' }); MKB.text(g, yard, cx + 190, 488, { px: 60, weight: 900, align: 'right' });
            g.restore();
            const no = t > T.said;
            c.fig(who, { x: cx, y: 1040 + sl.d, s: 0.5, face: i === 2 ? -1 : 1, pose: no ? 'no' : 'hold_clipboard', expr: no ? 'firm' : 'neutral', look: [0, -0.6], turn: 0.1 });
            const st = FILM.pop(t, T.said + 0.1 + i * 0.18, 0.3); if (st.on) GFX.at(g, cx + 170, 470, st, q => MKB.icon(q, 'thumbDown', 0, 0, 1.25));
          });
          if (t > T.frames - 0.3) { g.save(); g.globalAlpha *= seg(t, T.frames - 0.3, T.frames + 0.1); MK.chip(g, 'his frames: never shown here', 960, 600, { px: 46, color: '#6A7180' }); g.restore(); }
        } },
      { at: T.rules, name: 'the standard: one light plan per scene; nobody looks into the lens (diagrams)', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          MKB.text(g, 'THE STANDARD', 960, 110, { px: 72, weight: 900, color: '#FFFFFF', outline: true });
          // left: one lamp, the light from one side
          const a = MKB.slide(t, T.rules + 0.5, 0.45, 80);
          if (a.on) { g.save(); g.globalAlpha *= a.a; g.translate(0, a.d);
            MKB.rr(g, 90, 190, 820, 600, 22); MKB.ink(g, '#3D414A', 4.6);
            g.save(); MKB.rr(g, 90, 190, 820, 600, 22); g.clip(); const gr = g.createRadialGradient(170, 330, 20, 170, 330, 760); gr.addColorStop(0, 'rgba(255,224,138,0.75)'); gr.addColorStop(1, 'rgba(255,224,138,0)'); g.fillStyle = gr; g.fillRect(90, 190, 820, 600); g.restore();
            MKB.icon(g, 'lamp', 170, 340, 1.3);
            c.fig('friend', { x: 560, y: 760, s: 0.42, face: -1, pose: 'stand', expr: 'neutral', look: [1, 0], turn: 0.5 });
            MK.chip(g, 'ONE LIGHT', 500, 830, { px: 46, color: '#EC9547' }); g.restore(); }
          // right: two people look at each other; the camera is never looked at
          const b = MKB.slide(t, T.onelight + 0.6, 0.45, 80);
          if (b.on) { g.save(); g.globalAlpha *= b.a; g.translate(0, b.d);
            MKB.rr(g, 1010, 190, 820, 600, 22); MKB.ink(g, '#F7F0E2', 4.6);
            c.fig('hero', { x: 1210, y: 650, s: 0.4, face: 1, pose: 'stand', expr: 'neutral', look: [1, 0], turn: 0.6 });
            c.fig('coworker', { x: 1630, y: 650, s: 0.4, face: -1, pose: 'stand', expr: 'neutral', look: [1, 0], turn: 0.6 });
            g.setLineDash([16, 12]); g.lineWidth = 6; g.strokeStyle = '#4FA866'; g.beginPath(); g.moveTo(1280, 425); g.lineTo(1560, 425); g.stroke();
            const xk = seg(t, T.nobody + 0.6, T.nobody + 1.2); g.strokeStyle = '#D9443B'; g.beginPath(); g.moveTo(1240, 450); g.lineTo(lerp(1240, 1420, xk), lerp(450, 700, xk)); g.stroke(); g.setLineDash([]);
            MKB.icon(g, 'camera', 1420, 730, 0.9, { rot: -Math.PI / 2 });
            if (xk > 0.9) MKB.icon(g, 'cross', 1350, 610, 0.9);
            MK.chip(g, 'NO LENS LOOKS', 1420, 830, { px: 48, color: '#D9443B' }); g.restore(); }
        } },
      { at: T.end, name: 'at the very end: the wheel wide Claude designed (Q15A, MAGI-2; picture only) and the design words it was built on', in: 'cut',
        clips: [{ name: 'b_q15a_t1', rect: [80, 210, 1180, 506], srcIn: 0.0, audio: false }],
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_q15a_in', { bezel: 'frame', label: 'Q15 · THE WHEEL · THE LAST WIDE' });
          MK.term(g, 1320, 210, 530, 506, { title: 'Claude Code', px: 38, typed: (t - T.end - 0.4) * 22, lines: ['> design the wide', 'square on', 'radial balance', 'symmetry', 'centred'] });
        } },
      { at: T.measure, name: 'it passed every measurement: ticks slide in; "a toy": they fall off and the frame shrinks onto a table like a model', in: 'cut',
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          const k = seg(t, T.toy + 0.2, T.toy + 1.4, 'inOutCubic');
          if (k > 0) { // the table and you, bent to look at the model
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); g.fillStyle = '#8B5E3C'; MKB.rr(g, 380, 860 - 0, 1160, 60, 10); MKB.ink(g, '#9A6B43', 4.6); g.fillRect(460, 920, 40, 160); g.fillRect(1420, 920, 40, 160); g.restore();
            MKB.hero(c, { x: 1650, y: 1030, s: 0.62, face: -1, pose: 'think', expr: 'confused', look: [1, 0.5], turn: 0.4, alpha: k });
          }
          const s = lerp(1, 0.5, k), w = 1180 * s, h = 506 * s, x = lerp(80, 960 - w / 2, k), y = lerp(210, 860 - h - 40, k);
          if (k > 0) { g.save(); g.beginPath(); g.moveTo(x - 20, y + h + 20); g.lineTo(x + w + 20, y + h + 20); g.lineTo(x + w + 60, y + h + 40); g.lineTo(x - 60, y + h + 40); g.closePath(); g.globalAlpha *= k; MKB.ink(g, '#B9A58A', 4); g.restore(); }
          MKB.photo(g, 'b_q15a', x, y, w, h, { border: lerp(0, 12, k), frame: '#F3E3C8' });
          MKB.ticks(g, 1300, 300, [{ text: 'camera still', t0: T.measure + 0.2 }, { text: 'prop steady', t0: T.measure + 0.55 }, { text: 'actions on time', t0: T.measure + 0.9 }], t, { dropT: T.toy + 0.1, px: 46 });
        } },
      { at: T.nothing, name: 'the plan view of that wide: camera far back, the wheel centred, people in a row, nothing near the lens', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.04, x: 960, y: 700 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.plan(g, 960, 520, 1.05, 0);
          const k = seg(t, T.nothing + 0.6, T.nothing + 1.0); if (k > 0) { g.save(); g.globalAlpha *= k; g.setLineDash([14, 12]); g.beginPath(); g.ellipse(960, 640, 200, 110, 0, 0, 7); g.lineWidth = 6; g.strokeStyle = '#D9443B'; g.stroke(); g.setLineDash([]); g.restore();
            MK.chip(g, 'EMPTY', 960, 640, { px: 48, color: '#D9443B' }); }
        } },
      { at: T.copy, name: 'Copy this: the toy wide beside the film\'s own deep frame (Q14 shot 3: a shoulder near the lens, the signalman, the far ship)', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q15a', 90, 190, 640, 275, { rot: -2, grey: 0.3 });
          MKB.icon(g, 'cross', 690, 210, 1.1); MK.chip(g, 'SQUARE ON', 410, 560, { px: 48, color: '#D9443B' });
          const sl = MKB.slide(t, T.depth - 0.2, 0.5, 80);
          MKB.photo(g, 'b_depth', 860, 110 + sl.d, 970, 422, { rot: 1, a: sl.a });
          const L = [['NEAR', 980, 400, T.depth + 0.4], ['MID', 1420, 300, T.depth + 0.8], ['FAR', 1700, 230, T.depth + 1.2]];
          L.forEach(([nm, x, y, t0]) => { const k = seg(t, t0, t0 + 0.3); if (k > 0) { g.save(); g.globalAlpha *= k; MK.chip(g, nm, x, y + sl.d, { px: 42, color: '#4FA866' }); g.restore(); } });
          if (sl.on) MKB.icon(g, 'check', 1800, 130 + sl.d, 1.1);
          MK.copyCard(c, 'Depth before symmetry: put something near the lens.', T.copy, T.next);
        } },
      { at: T.fore, name: 'the plan redrawn: the camera angled, the wheel off centre, a shoulder near the lens', in: 'cut', push: { from: 1.0, to: 1.03, x: 760, y: 420 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.plan(g, 700, 420, 0.82, seg(t, T.fore + 0.1, T.near + 0.4, 'inOutCubic'));
          MKB.photo(g, 'b_depth', 1230, 210, 600, 261, { rot: 1 });
          MK.chip(g, 'THE FILM\'S OWN', 1530, 560, { px: 46, color: '#4FA866' });
          MK.copyCard(c, 'Depth before symmetry: put something near the lens.', T.copy, T.next);
        } },
    ],
  });
})();
