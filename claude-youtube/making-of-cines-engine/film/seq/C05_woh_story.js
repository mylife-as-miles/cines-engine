/* C05 · THE WEIGHT OF HEAVEN: THE STORY ("Now the first film" to "before you pay for it")
   The film's opening plays on a big screen; the underside of Orison sinks; Serath's face from her sheet and from the cut;
   an empty director's chair with the screenplay pages and the visual bible; Claude breaks the script into 42 beats in eight
   rows (one lifts: B06, a beat is one change) and 26 generations; the 14:05 timeline shrinks to 6:40; the two refused
   rounds of the yard (Q08) play, are stamped and binned; the action line with the fall is struck in red pencil; the yard
   montage cut from those takes plays under the Copy-this card. Clips play picture only (the cut carries the Lyria song). */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  MK.add({
    b_nave: 'out/media/b/v_nave.jpg', b_underside: 'out/media/b/v_125.jpg', b_serath_face: 'out/media/b/serath_face.jpg', b_collar: 'out/media/b/v_collar.jpg',
    b_bible1: 'out/media/b/bible-01.jpg', b_script1: 'out/media/b/script-01.jpg', b_script2: 'out/media/b/script-02.jpg', b_script3: 'out/media/b/script-03.jpg', b_script4: 'out/media/b/script-04.jpg',
    b_q08a: 'out/media/b/q08a_t1.jpg', b_q08a_in: 'out/media/b/q08a_t1_in.jpg', b_q08b: 'out/media/b/q08b_t2.jpg', b_vale: 'out/media/b/v_135.jpg',
  });
  MK.addClips({
    b_v32: { src: F + 'out/review/film_v32a_full.mp4' },
    b_q08a_t1: { src: F + 'out/takes/Q08A_t1.mp4' }, b_q08b_t2: { src: F + 'out/takes/Q08B_t2.mp4' },
  });
  const { W, Wend } = FILM.from(FILM.W('now the first film'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('now the first film'), kingdom: W('a floating kingdom'), admiral: W('the admiral sent'), down: W('brings it down'),
    wrote: W('osita wrote the screenplay'), bible: W('the visual bible'), beats: W('claude broke the script'), change: W('a beat is one change'),
    shots: W('then into shots'), paid: W('one paid generation'), pace: W('at the bibles pace'), fourteen: W('fourteen minutes'), cut: W('osita cut it'), forty: W('six minutes forty'),
    rounds: W('two paid rounds'), written: W('staged just as written'), wrong: W('came back wrong'), note: W('ositas note'), remove: W('remove what is not good'),
    trip: W('the screenplay may have'), tripping: W('tripping'), removeThat: W('but remove that'), copy: W('copy this'), law: W('is not law'), cutWhat: W('cut what'),
  };
  T.next = FILM.W('ositas bible sets');
  const BG = '#F4C98E', BG2 = '#F2D7A7', DARK = '#2B2F36';
  // the eight movements of BEATS.md and their beats (42)
  const MOVES = [['I', 7], ['II', 4], ['III', 4], ['IV', 7], ['V', 6], ['VI', 5], ['VII', 4], ['VIII', 5]];

  FILM.seq({
    id: 'C05', title: 'The Weight of Heaven: the story', chapter: 'The Weight of Heaven: the story', from: T.open,
    sound(S) {
      S.cue('whoosh', T.kingdom - 0.1, { x: 960 });
      S.cue('page_flip', T.wrote + 0.3, { x: 1100 }); S.cue('page_flip', T.bible + 0.1, { x: 1300 });
      S.cue('typing', T.beats, { x: 400 }); S.cue('card_land_1', T.change + 0.2, { x: 960 });
      S.cue('card_land_2', T.shots + 0.2, { x: 960 }); S.cue('paper_tear', T.forty, { x: 960 });
      S.cue('stamp', T.wrong + 0.1, { x: 960 }); S.cue('crumple', T.remove, { x: 960 }); S.cue('lid_creak', T.remove + 0.6, { x: 960 });
      S.cue('chalk_stroke', T.tripping, { x: 700 }); S.cue('chalk_stroke', T.removeThat, { x: 700 });
    },
    shots: [
      { at: T.open, name: 'the film opens on a big screen: the cathedral (picture only); the chapter card; you look up', in: { type: 'wipe', dir: 'right' },
        clips: [{ name: 'b_v32', rect: [150, 330, 1150, 501], srcIn: 4.2, audio: false }],
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_nave', { bezel: 'frame', label: 'THE WEIGHT OF HEAVEN' });
          MKB.hero(c, { x: 1610, y: 1010, s: 0.62, face: -1, pose: 'stand', expr: 'happy', look: [1, -0.35], turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'The Weight of Heaven', { x: 960, y: 175, scale: 0.6 });
        } },
      { at: T.kingdom, name: 'the underside of Orison with its chain (cut v32, 2:05; picture only)',
        clips: [{ name: 'b_v32', rect: [130, 150, 1660, 723], srcIn: 125.2, audio: false }],
        draw(c) { MKB.bg(c, DARK); MKB.clip(c, c.shot.clips[0], 'b_underside', { bezel: 'frame' }); } },
      { at: T.admiral, name: 'the admiral: her face from the sheet, then in the cut', push: { from: 1.0, to: 1.05, x: 960, y: 520 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const a = MKB.slide(t, T.admiral, 0.5, 60), b = MKB.slide(t, T.admiral + 1.4, 0.5, 60);
          MKB.photo(g, 'b_serath_face', 170, 150 + a.d, 430, 720, { rot: -2, a: a.a, border: 14 });
          MK.chip(g, 'SERATH · HER SHEET', 385, 940, { px: 40, color: '#3A8594' });
          MKB.photo(g, 'b_collar', 700, 230 + b.d, 1080, 470, { rot: 1.2, a: b.a, zoom: lerp(1.0, 1.08, seg(t, T.admiral, T.wrote)) });
          if (t > T.admiral + 1.4) MK.chip(g, 'IN THE FILM', 1240, 790, { px: 40, color: '#EC9547' });
        } },
      { at: T.wrote, name: 'an empty director\'s chair; the screenplay\'s pages fan out and the visual bible lands beside it', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.chair(g, 400, 1000, 1.25, { name: 'OSITA MILES', cloth: '#3A8594' });
          ['b_script1', 'b_script4', 'b_script3', 'b_script2'].forEach((n, i) => {   // the title page under, a page of scene 1 on top
            const k = seg(t, T.wrote + 0.3 + (3 - i) * 0.18, T.wrote + 0.9 + (3 - i) * 0.18, 'outCubic');
            MKB.photo(g, n, 830 + k * (3 - i) * 70, 170 + (1 - k) * 60, 440, 570, { rot: lerp(0, -9 + (3 - i) * 5, k), a: clamp(k * 3, 0, 1), border: 4 });
          });
          const b = MKB.slide(t, T.bible - 0.1, 0.5, -120);
          MKB.photo(g, 'b_bible1', 1380, 200 + b.d, 410, 530, { rot: 3, a: b.a, border: 4 });
          if (t > T.wrote + 0.6) MK.chip(g, 'SCREENPLAY · 3RD DRAFT', 1010, 860, { px: 38, color: '#3A8594' });
          if (t > T.bible) MK.chip(g, 'VISUAL BIBLE', 1585, 860, { px: 38, color: '#EC9547' });
        } },
      { at: T.beats, name: 'Claude breaks the script into 42 beats: eight rows, one per movement; B06 lifts out: a beat is one change', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          const lift = seg(t, T.change, T.change + 0.6, 'outCubic');
          MK.term(g, 60, 120, 500, 400, { title: 'Claude Code', px: 36, typed: (t - T.beats) * 40, lines: ['> into beats', 'BEATS.md', '42 beats', '8 movements'] });
          let n = 0; const x0 = 640, y0 = 100, cw = 152, ch = 92, rg = 112;
          MOVES.forEach(([m, cnt], r) => {
            const ry = y0 + r * rg; MKB.text(g, m, x0 - 20, ry + ch / 2, { px: 44, weight: 900, align: 'right', color: '#6B4A35' });
            for (let i = 0; i < cnt; i++) {
              n++; const id = 'B' + String(n).padStart(2, '0'); const k = seg(t, T.beats + 0.25 + n * 0.035, T.beats + 0.55 + n * 0.035, 'outCubic'); if (k <= 0) continue;
              const cx = x0 + i * (cw + 14), cy = ry + (1 - k) * 40;
              const hot = id === 'B06'; if (hot && lift > 0) continue;
              g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, cx, cy, cw, ch, 10); MKB.ink(g, hot ? '#FFE3B8' : '#FFFFFF', 3.4);
              MKB.text(g, id, cx + cw / 2, cy + ch / 2 + 2, { px: 40, weight: 900, color: '#2D3340' }); g.restore();
            }
          });
          if (lift > 0) {   // B06 comes forward: one change (BEATS.md's own words)
            const w = lerp(152, 1100, lift), h = lerp(92, 420, lift), x = lerp(x0 + 5 * 166, 400, lift), y = lerp(y0, 520, lift);
            g.save(); MKB.rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill(); MKB.rr(g, x, y, w, h, 18); MKB.ink(g, '#FFE3B8', 4.6);
            if (lift > 0.8) { const a = seg(t, T.change + 0.45, T.change + 0.8);
              MKB.text(g, 'B06 · THE BARGE LETS GO', x + 50, y + 90, { px: 64, weight: 900, align: 'left', a, maxW: w - 100 });
              MKB.text(g, 'the bell settles; the hammer swings back', x + 50, y + 200, { px: 46, weight: 700, align: 'left', color: '#4A4F59', a, maxW: w - 100 });
              MKB.text(g, 'THE TURN:  the weight is added.', x + 50, y + 320, { px: 52, weight: 900, align: 'left', color: '#C0562A', a, maxW: w - 100 }); }
            g.restore();
          }
        } },
      { at: T.shots, name: '26 generations, Q01 to Q26: one card, one paid take each', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.04, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          MK.term(g, 60, 120, 500, 330, { title: 'Claude Code', px: 36, typed: (t - T.shots) * 40, lines: ['> into shots', 'SHOTS.md', '26 generations'] });
          const ids = Array.from({ length: 26 }, (_, i) => 'Q' + String(i + 1).padStart(2, '0'));   // SHOTS.md as planned (the A/B splits came later)
          ids.forEach((id, i) => {
            const col = i % 6, row = Math.floor(i / 6), k = seg(t, T.shots + 0.15 + i * 0.04, T.shots + 0.45 + i * 0.04, 'outCubic'); if (k <= 0) return;
            const x = 640 + col * 200, y = 100 + row * 178 + (1 - k) * 50;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 180, 150, 12); MKB.ink(g, '#FFFFFF', 3.4);
            MKB.text(g, id, x + 90, y + 52, { px: 44, weight: 900, color: '#2D3340' });
            const coin = seg(t, T.paid + i * 0.03, T.paid + 0.25 + i * 0.03); if (coin > 0) MKB.icon(g, 'coin', x + 90, y + 110, 0.8 * coin);
            g.restore();
          });
        } },
      { at: T.pace, name: 'the timeline: 14:05 at the bible\'s pace (about 140 shots), cut to 6:40; you watch it shrink', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 420 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const k = seg(t, T.cut + 0.2, T.forty + 0.5, 'inOutCubic'), full = 1680, w = lerp(full, full * 400 / 845, k), x = 120, y = 300;
          MKB.rr(g, x, y, w, 120, 20); MKB.ink(g, k > 0.5 ? '#3A8594' : '#D9734E', 4.6);
          g.save(); MKB.rr(g, x, y, w, 120, 20); g.clip(); const n = Math.round(lerp(140, 66, k)); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.55)';
          for (let i = 1; i < n; i++) { const lx = x + i * w / n; g.beginPath(); g.moveTo(lx, y + 18); g.lineTo(lx, y + 102); g.stroke(); } g.restore();
          if (k > 0 && k < 1) { g.save(); g.globalAlpha *= 0.4; MKB.rr(g, x + w, y, full - w, 120, 20); g.setLineDash([14, 12]); MKB.ink(g, null, 3.4); g.setLineDash([]); g.restore(); }
          const a1 = 1 - seg(t, T.cut, T.cut + 0.3), a2 = seg(t, T.forty - 0.1, T.forty + 0.3);
          MKB.text(g, '14:05', x + 10, y - 90, { px: 120, weight: 900, align: 'left', color: '#FFFFFF', outline: true, a: Math.max(a1, 0) });
          MKB.text(g, 'about 140 shots', x + 380, y - 82, { px: 52, weight: 800, align: 'left', color: '#6B4A35', a: Math.max(a1, 0) });
          MKB.text(g, '6:40', x + 10, y - 90, { px: 120, weight: 900, align: 'left', color: '#FFE08A', outline: true, a: a2 });
          MKB.hero(c, { x: 1450, y: 1010, s: 0.6, face: -1, pose: t > T.cut + 0.2 ? 'point' : 'think', expr: t > T.forty ? 'happy' : 'neutral', look: [1, -0.5], turn: 0.4 });
        } },
      { at: T.rounds, name: 'two paid rounds of the yard, staged as written (Q08A take 1, Q08B take 2; picture only); stamped REFUSED',
        clips: [{ name: 'b_q08a_t1', rect: [90, 170, 840, 366], srcIn: 1.0, audio: false }, { name: 'b_q08b_t2', rect: [990, 170, 840, 366], srcIn: 0.2, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_q08a_in', { label: 'ROUND 1' }); MKB.clip(c, c.shot.clips[1], 'b_q08b', { label: 'ROUND 2' });
          const tg = MKB.slide(t, T.written, 0.45, 160); if (tg.on) MKB.tag(g, 700, 830 + tg.d, 0.95, '≈ $10.67', 'two rounds', { a: tg.a, rot: -3 });
          STAGE.stamp(c, 1300, 820, T.wrong + 0.1, 'REFUSED', { size: 96, rot: -0.1 });
        } },
      { at: T.note, name: 'the two takes fold away into the bin', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          MKB.bg(c, '#3A3F48'); const g = c.g, t = c.t;
          const u = seg(t, T.remove - 0.1, T.remove + 1.1, 'inCubic');
          [['b_q08a', 90, -1], ['b_q08b', 990, 1]].forEach(([n, x, sd], i) => {
            const uu = clamp(u * 1.15 - i * 0.12, 0, 1), s = lerp(1, 0.18, uu), cx = lerp(x + 420, 960 + sd * 20, uu), cy = lerp(353, 760, uu);
            if (uu < 0.98) MKB.photo(g, n, cx - 420, cy - 183, 840, 366, { s, rot: sd * 25 * uu, border: 0, grey: 0.6 * uu });
          });
          MKB.bin(g, 960, 1010, 1.05, seg(t, T.remove - 0.3, T.remove + 0.2) - seg(t, T.remove + 1.2, T.remove + 1.5));
          MKB.hero(c, { x: 1560, y: 1010, s: 0.58, face: -1, pose: t > T.remove - 0.2 ? 'no' : 'stand', expr: 'firm', look: [1, 0.3], turn: 0.3 });
        } },
      { at: T.trip, name: 'the screenplay, scene 6: the stumble and the fall struck through in red pencil; the take that staged it', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.04, x: 700, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const k = seg(t, T.tripping, T.removeThat + 0.6, 'inOutSine');
          MKB.page(g, 80, 110, 1250, 760, [
            { text: '6   EXT. THE TREATY HOUSE - COURTYARD - DAY', px: 38 }, '', { text: 'Serath steps from the cutter onto' }, { text: 'the ground.' },
            { text: 'Her knees almost go.' }, { text: 'Behind her the aide falls outright.' },
            { text: 'The gold collar drags at her neck' }, { text: 'like a hand. Surface soldiers watch' }, { text: 'the sky people learn to stand.' },
          ], { px: 48, top: 90, strike: { i0: 4, i1: 5, k } });
          const sl = MKB.slide(t, T.tripping - 0.3, 0.5, 120);
          MKB.photo(g, 'b_q08a', 1390, 330 + sl.d, 450, 196, { rot: 2.5, a: sl.a });
          if (k > 0.3) { g.save(); g.globalAlpha *= seg(t, T.tripping + 0.3, T.tripping + 0.6); g.beginPath(); g.ellipse(1690, 455 + sl.d, 64, 46, 0, 0, 7); g.lineWidth = 7; g.strokeStyle = '#D9443B'; g.stroke(); g.restore(); }
          if (sl.on) MK.chip(g, 'AS WRITTEN', 1615, 610, { px: 40, color: '#D9443B' });
        } },
      { at: T.copy, name: 'Copy this: the yard montage cut from those same takes (cut v32, 2:17; picture only)',
        clips: [{ name: 'b_v32', rect: [250, 70, 1420, 618], srcIn: 137.2, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); MKB.clip(c, c.shot.clips[0], 'b_vale', { bezel: 'frame' });
          MK.copyCard(c, 'The screenplay is not law: cut what won\'t work before you pay for it.', T.copy, T.next);
        } },
    ],
  });
})();
