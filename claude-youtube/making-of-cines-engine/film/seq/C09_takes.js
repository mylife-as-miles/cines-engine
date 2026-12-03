/* C09 · GENERATING THE TAKES ("Nothing is generated before" to "before paying for the whole scene")
   A sealed package waits on the desk; it opens: the Q14 animatic (picture only), the reference board in @Image order, the prompt,
   the settings, the quoted price; an independent reviewer's verdict; the author's tap on "Go (Recommended)"; one take at draft
   size inside the greyed 1080p frame; the takes roll past a fal meter at $0.2205 a second until fal answers "Exhausted
   balance"; the Higgsfield plug goes in and the meter counts credits; MAGI-2 moves the approved still (the gunports open,
   about twice the movement asked); the block-out beside the take that copied it; the block-out goes in the bin; two price
   tags: the hand alone, $1.10, against $4.63 inside the scene's take. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  const FAL = ['Q01_t1', 'Q02_t1', 'Q02A_t1', 'Q02A_t2', 'Q02B_t1', 'Q03A_t1', 'Q03A_t2', 'Q03B_t1', 'Q04_t1', 'Q05_t1', 'Q06_t1', 'Q07_t1', 'Q07P_t1', 'Q07R_t1',
    'Q08A_t1', 'Q08A_t2', 'Q08B_t1', 'Q08B_t2', 'Q09_t1', 'Q10_t1', 'Q10_t2', 'Q11_t1', 'Q11H_t1', 'Q12A_t1', 'Q12B_t1'];   // the 25 Seedance takes on fal
  const media = { b_q14anim: 'out/media/b/q14_animatic.jpg', b_q14refs: 'out/media/b/q14a_refs.jpg', b_q14still: 'out/media/b/q14a_still.jpg', b_q14first: 'out/media/b/q14a_first.jpg',
    b_q14last: 'out/media/b/q14a_last.jpg', b_q04: 'out/media/b/q04.jpg', b_block: 'out/media/b/q03a_block.jpg', b_q03a_t1: 'out/media/b/q03a_t1.jpg', b_q11h: 'out/media/b/q11h.jpg', b_q11: 'out/media/b/q11.jpg' };
  FAL.forEach(n => { media['b_t_' + n] = 'out/media/b/takes/' + n + '.jpg'; });
  MK.add(media);
  MK.addClips({ b_q14anim_v: { src: F + 'out/review/Q14_animatic.mp4' }, b_q14a_t1: { src: F + 'out/takes/Q14A_t1.mp4' },
    b_q03a_block_v: { src: F + 'refs/blockout/Q03A_blockout.mp4' }, b_q03a_t1_v: { src: F + 'out/takes/Q03A_t1.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('nothing is generated before'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('nothing is generated'), seen: W('has seen it'), pack: W('claude builds a package'), board: W('storyboard'), images: W('images in order'), prompt: W('exact prompt'),
    settings: W('settings and price'), price: W('price'), reviewer: W('an independent reviewer'), cold: W('reads it cold'), says: W('then osita says'), go: W('go or'),
    one: W('one take each'), draft: W('draft size'), ruled: W('osita ruled out'), top: W('top resolution'), early: W('the early takes'), sea: W('sea dance'), second: W('paid by the second'), cents: W('twentytwo cents'),
    mid: W('then mid'), exhausted: W('exhausted balance'), moved: W('osita moved the work'), higgs: W('higgs field'), maji: W('maji 2'),
    animates: W('it animates a still'), twice: W('gives about twice'), block: W('one early take had'), copied: W('the model copied'), osita: W('osita its not'),
    only: W('only use image'), copy: W('copy this'), alone: W('anything new alone'), whole: W('the whole scene'),
  };
  T.next = FILM.W('every cut is a script');
  const BG = '#F2D9B0', BG2 = '#F6E4C4', DARK = '#262A31';
  const desk = (g) => { g.fillStyle = '#B98A5E'; g.fillRect(0, 860, 1920, 220); g.beginPath(); g.moveTo(0, 860); g.lineTo(1920, 860); g.lineWidth = 4.6; g.strokeStyle = MKB.INK; g.stroke(); };

  FILM.seq({
    id: 'C09', title: 'Generating the takes', chapter: 'Generating the takes', from: T.open,
    sound(S) {
      S.cue('paper_tear', T.pack + 0.1, { x: 960 }); S.cue('card_land_1', T.board, { x: 450 }); S.cue('card_land_2', T.images, { x: 1300 }); S.cue('card_land_3', T.prompt, { x: 600 });
      S.cue('click', T.settings, { x: 1400 }); S.cue('ka_ching', T.price + 0.1, { x: 1500 }); S.cue('page_flip', T.reviewer + 0.2, { x: 1200 }); S.cue('click', T.go + 0.05, { x: 900 });
      S.cue('meter_1', T.early + 0.5, { x: 1500 }); S.cue('meter_2', T.second, { x: 1500 }); S.cue('power_down', T.exhausted, { x: 1500 }); S.cue('wrong', T.exhausted + 0.1, { x: 900 });
      S.cue('toggle_on', T.higgs + 0.2, { x: 1300 }); S.cue('meter_3', T.maji, { x: 1500 }); S.cue('lid_creak', T.only, { x: 1300 }); S.cue('thud', T.only + 0.6, { x: 1300 });
    },
    shots: [
      { at: T.open, name: 'a sealed package on the desk, waiting; you wait beside it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 900, y: 640 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t; desk(g);
          MKB.envelope(g, 560, 470, 760, 430, 0, { label: 'Q14 · THE PACKAGE' });
          MKB.hero(c, { x: 1560, y: 1040, s: 0.62, face: -1, pose: 'arms_folded', expr: 'neutral', look: [1, 0.4], turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Generating the takes', { x: 960, y: 200, scale: 0.6 });
        } },
      { at: T.pack, name: 'the package opens: the animatic (picture only), the images in @Image order, the prompt, the settings, the price',
        clips: [{ name: 'b_q14anim_v', rect: [70, 80, 800, 450], srcIn: 1.0, audio: false, from: T.board - T.pack }],
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; desk(g);
          MKB.envelope(g, 760, 700, 400, 230, seg(t, T.pack, T.pack + 0.5), {});
          if (t >= T.board - 0.05) { MKB.clip(c, c.shot.clips[0], 'b_q14anim', { bezel: 'frame' }); MK.chip(g, 'STORYBOARD', 470, 600, { px: 46, color: '#3A8594' }); }
          const a = MKB.slide(t, T.images - 0.1, 0.4, 80); if (a.on) { MKB.photo(g, 'b_q14refs', 1000, 80 + a.d, 820, 450, { a: a.a, rot: 1 }); g.save(); g.globalAlpha *= a.a; MK.chip(g, 'IMAGES IN ORDER', 1410, 600, { px: 46, color: '#3A8594' }); g.restore(); }
          const p = MKB.slide(t, T.prompt - 0.1, 0.4, 80); if (p.on) { g.save(); g.globalAlpha *= p.a; g.translate(0, p.d); MK.doc(g, 110, 650, 520, 380, { title: 'Q14A PROMPT', rows: ['SCENE INTENT', 'GLOBAL LOCKS', 'MOVIE COLOR', 'SHOT-BY-SHOT', '...'], rowH: 50 }); g.restore(); }
          const s = MKB.slide(t, T.settings - 0.1, 0.4, 60); if (s.on) { g.save(); g.globalAlpha *= s.a; ['magi_2', '5 s', '21:9', '1080p'].forEach((x, i) => MK.chip(g, x, 1270 + (i % 2) * 260, 690 + Math.floor(i / 2) * 90 + s.d, { px: 48, color: '#2D3340' })); g.restore(); }
          const pr = MKB.slide(t, T.price - 0.05, 0.4, 100); if (pr.on) MKB.tag(g, 1530, 960 + pr.d, 0.8, '12.5 credits', 'quoted', { a: pr.a, rot: -3 });
        } },
      { at: T.reviewer, name: 'an independent reviewer reads it cold: the verdict', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 1100, y: 500 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          c.fig('coworker', { x: 400, y: 1030, s: 0.62, face: 1, pose: 'hold_clipboard', expr: 'firm', look: [1, -0.2], turn: 0.3, dy: -FILM.breath(t, 5) });
          const sl = MKB.slide(t, T.reviewer + 0.2, 0.45, 80);
          g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d);
          MKB.rr(g, 760, 140, 1080, 640, 22); MKB.ink(g, '#FFFFFF', 4.6); MKB.rr(g, 760, 140, 1080, 100, 22); MKB.ink(g, '#2D3340', 4.6);
          MKB.text(g, 'PROMPT REVIEW · read cold', 800, 192, { px: 50, weight: 900, color: '#FFFFFF', align: 'left' });
          MKB.text(g, 'Verdict:', 810, 320, { px: 50, weight: 900, align: 'left' });
          MKB.text(g, 'do not send as it stands.', 810, 395, { px: 54, weight: 900, align: 'left', color: '#D9443B' });
          MKB.text(g, 'Send after findings 1 to 7.', 810, 490, { px: 48, weight: 700, align: 'left', color: '#2D3340' });
          [0, 1, 2].forEach(i => { g.fillStyle = '#C9D1DC'; MKB.rr(g, 810, 570 + i * 54, 860 - i * 140, 22, 8); g.fill(); });
          MK.chip(g, 'Q09 · 12 FINDINGS', 1620, 740, { px: 36, color: '#6A7180' });
          g.restore();
        } },
      { at: T.says, name: 'the author says go: the tap on "Go (Recommended)"', in: 'cut', push: { from: 1.0, to: 1.05, x: 900, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.rr(g, 180, 170, 1200, 560, 20); MKB.ink(g, '#1F232B', 4.6);
          MKB.text(g, 'Q14A: send the take?', 240, 260, { px: 50, weight: 800, align: 'left', color: '#F2C37A' });
          const tap = seg(t, T.go - 0.05, T.go + 0.35);
          MKB.options(g, 240, 340, 1080, ['Go (Recommended)'], 0, tap);
          [0, 1].forEach(i => { MKB.rr(g, 240, 454 + i * 114, 1080, 96, 18); MKB.ink(g, '#262B33', 4.6); g.fillStyle = '#4A505B'; MKB.rr(g, 290, 490 + i * 114, 420 - i * 90, 24, 8); g.fill(); });
          const st = FILM.pop(t, T.go + 0.05, 0.3); if (st.on) GFX.at(g, 1240, 388, st, q => MKB.icon(q, 'check', 0, 0, 1.2));
          MKB.hero(c, { x: 1640, y: 1030, s: 0.62, face: -1, pose: t > T.says ? 'point' : 'think', expr: t > T.go ? 'happy' : 'neutral', look: [1, -0.3], turn: 0.4 });
        } },
      { at: T.one, name: 'one take each, at draft size: 992 x 432 inside the greyed 1080p frame', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 760, y: 560 },
        draw(c) {
          MKB.bg(c, '#E4E9EE'); const g = c.g, t = c.t;
          const big = { x: 140, y: 120, w: 1640, h: 703 }, gk = seg(t, T.ruled, T.top + 0.3);
          g.save(); g.setLineDash([22, 14]); MKB.rr(g, big.x, big.y, big.w, big.h, 10); g.lineWidth = 6; g.strokeStyle = gk > 0 ? '#9AA0AA' : '#2D3340'; g.stroke(); g.setLineDash([]); g.restore();
          if (gk > 0) { g.save(); g.globalAlpha *= gk; g.fillStyle = 'rgba(120,126,136,0.25)'; MKB.rr(g, big.x, big.y, big.w, big.h, 10); g.fill(); g.restore(); }
          MK.chip(g, '1080p', big.x + big.w - 120, big.y + 60, { px: 48, color: gk > 0.5 ? '#9AA0AA' : '#2D3340' });
          if (gk > 0.5) MKB.icon(g, 'cross', big.x + big.w - 260, big.y + 60, 1.0);
          const s = 992 / 2520, w = big.w * s, h = w * 432 / 992, sl = MKB.slide(t, T.one + 0.2, 0.4, 60);
          MKB.photo(g, 'b_q04', big.x + 80, big.y + big.h - h - 80 + sl.d, w, h, { border: 0, a: sl.a });
          g.save(); g.globalAlpha *= sl.a; g.lineWidth = 6; g.strokeStyle = '#EC9547'; g.strokeRect(big.x + 80, big.y + big.h - h - 80 + sl.d, w, h); g.restore();
          if (t > T.draft) MK.chip(g, '480p · 992 × 432', big.x + 80 + w / 2, big.y + big.h + 60, { px: 46, color: '#EC9547' });
          const one = MKB.slide(t, T.one + 0.6, 0.35, 40); if (one.on) { g.save(); g.globalAlpha *= one.a; MKB.text(g, '× 1', big.x + 80 + w + 120, big.y + big.h - h / 2 - 80, { px: 110, weight: 900, color: '#FFFFFF', outline: true }); g.restore(); }
        } },
      { at: T.early, name: 'the fal takes roll past (25 of them) and the meter counts $0.2205 a second; fal answers "Exhausted balance"', in: { type: 'slide', dir: 'up' },
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          const stop = T.exhausted, run = Math.min(t, stop), u = seg(run, T.early, stop);
          // a film strip of the takes sliding left
          g.fillStyle = '#14171C'; g.fillRect(0, 150, 1920, 300); g.fillStyle = '#E8ECF2'; for (let i = -1; i < 40; i++) { const hx = ((i * 60 - (run - T.early) * 240) % 2400 + 2400) % 2400 - 60; MKB.rr(g, hx, 166, 30, 22, 4); g.fill(); MKB.rr(g, hx, 412, 30, 22, 4); g.fill(); }
          FAL.forEach((n, i) => { const x = 500 + i * 236 - (run - T.early) * 640; if (x < -240 || x > 1960) return; MKB.photo(g, 'b_t_' + n, x, 228, 216, 144, { border: 0, shadow: false, grey: t > stop ? 0.8 : 0 }); });
          MKB.text(g, '25 takes on fal', 960, 500, { px: 48, weight: 900, color: '#C9D1DC' });
          MKB.meter(g, 120, 600, 760, '$' + (102.45 * u).toFixed(2), { label: 'fal · Seedance', stopped: t > stop + 0.1, px: 90 });
          MKB.text(g, '$0.2205 a second at 480p', 1000, 690, { px: 52, weight: 900, color: '#FFE08A', align: 'left', a: seg(t, T.second - 0.2, T.second + 0.2) });
          if (t > stop - 0.4) MK.term(g, 960, 600, 900, 300, { title: 'fal · 29 Nov', px: 38, typed: (t - stop + 0.4) * 60, lines: [{ text: 'HTTP 403', color: '#E5675C' }, { text: 'User is locked. Reason:', color: '#E8ECF2' }, { text: 'Exhausted balance.', color: '#E5675C' }] });
        } },
      { at: T.moved, name: 'the Higgsfield plug goes into the wall; the meter counts credits; MAGI-2', in: 'cut', push: { from: 1.0, to: 1.04, x: 1300, y: 500 },
        draw(c) {
          MKB.bg(c, '#E4E9EE'); const g = c.g, t = c.t;
          g.fillStyle = '#D5DCE3'; g.fillRect(1100, 0, 820, 1080);
          MKB.plug(g, 1460, 470, 1.0, seg(t, T.higgs - 0.3, T.higgs + 0.3), { label: 'HIGGSFIELD' });
          const on = seg(t, T.higgs + 0.3, T.higgs + 0.6);
          MKB.meter(g, 120, 700, 760, on > 0 ? (Math.min(267, (t - T.higgs - 0.3) * 60)).toFixed(1) + ' cr' : '—', { label: 'Higgsfield · credits', color: '#7BC8F6', px: 90 });
          const m = MKB.slide(t, T.maji - 0.1, 0.4, 60); if (m.on) { g.save(); g.globalAlpha *= m.a; MK.chip(g, 'MAGI-2', 1460, 860 + m.d, { px: 64, color: '#EC9547' }); g.restore(); }
        } },
      { at: T.animates, name: 'MAGI-2 animates the approved still: the gunports open (Q14A; picture only); about twice the movement asked',
        clips: [{ name: 'b_q14a_t1', rect: [110, 120, 1180, 506], srcIn: 0.0, audio: false, from: T.twice - T.animates - 0.2 }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_q14still', { bezel: 'frame' });
          if (t < T.twice - 0.2) { MKB.icon(g, 'check', 1240, 170, 1.0); MK.chip(g, 'THE APPROVED STILL', 700, 700, { px: 48, color: '#4FA866' }); }
          else MK.chip(g, 'MAGI-2 MOVES IT', 700, 700, { px: 48, color: '#EC9547' });
          const k = seg(t, T.twice, T.twice + 1.0, 'outCubic');
          MKB.text(g, 'ASKED', 1380, 230, { px: 48, weight: 900, color: '#C9D1DC', align: 'left' }); MKB.rr(g, 1380, 270, 220, 60, 12); MKB.ink(g, '#7BC8F6', 4);
          MKB.text(g, 'GOT', 1380, 420, { px: 48, weight: 900, color: '#C9D1DC', align: 'left', a: k }); if (k > 0) { MKB.rr(g, 1380, 460, 440 * k, 60, 12); MKB.ink(g, '#EC9547', 4); }
          if (k > 0.9) MKB.text(g, '× 2', 1600, 620, { px: 90, weight: 900, color: '#FFFFFF', outline: true });
        } },
      { at: T.block, name: 'a rough block-out video attached (left) and the take that copied its flat, centred frames (right); picture only',
        clips: [{ name: 'b_q03a_block_v', rect: [70, 230, 870, 372], srcIn: 0.5, audio: false }, { name: 'b_q03a_t1_v', rect: [980, 230, 870, 379], srcIn: 0.5, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.clip(c, c.shot.clips[0], 'b_block', { label: 'THE BLOCK-OUT' }); MKB.clip(c, c.shot.clips[1], 'b_q03a_t1', { label: 'TAKE 1 · Q03A' });
          const k = MKB.slide(t, T.copied + 0.2, 0.4, 40); if (k.on) { g.save(); g.globalAlpha *= k.a; MKB.text(g, '=', 960, 415, { px: 110, weight: 900, color: '#FFE08A', outline: true }); g.restore(); }
          if (t > T.copied + 0.6) { g.save(); g.globalAlpha *= seg(t, T.copied + 0.6, T.copied + 1.0); MK.chip(g, 'FLAT · CENTRED', 960, 820, { px: 50, color: '#D9443B' }); g.restore(); }
        } },
      { at: T.osita, name: 'not cinematic: the block-out goes into the bin; images only', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 600 },
        draw(c) {
          MKB.bg(c, '#3A3F48'); const g = c.g, t = c.t;
          const u = seg(t, T.only - 0.2, T.only + 0.6, 'inCubic');
          MKB.bin(g, 1260, 1020, 1.1, seg(t, T.only - 0.5, T.only) - seg(t, T.only + 0.7, T.only + 1.0));
          if (u < 0.98) MKB.photo(g, 'b_block', lerp(300, 1100, u), lerp(260, 700, u) - Math.sin(u * Math.PI) * 220, 640, 274, { s: lerp(1, 0.25, u), rot: lerp(-3, 40, u), border: 8 });
          const im = MKB.slide(t, T.only + 0.8, 0.4, 60); if (im.on) { g.save(); g.globalAlpha *= im.a; MK.chip(g, 'IMAGES ONLY', 560, 760 + im.d, { px: 60, color: '#4FA866' }); g.restore(); }
          MKB.hero(c, { x: 1680, y: 1030, s: 0.6, face: -1, pose: t > T.osita + 0.4 ? 'no' : 'stand', expr: 'firm', look: [1, 0.2], turn: 0.4 });
        } },
      { at: T.copy, name: 'Copy this: the hand alone, 5 s, $1.10; inside the scene\'s take it would have been $4.63', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q11h', 120, 120, 760, 331, { rot: -1.5 }); MKB.tag(g, 520, 640, 0.95, '$1.10', 'the hand alone · 5 s', { rot: -3 });
          const sl = MKB.slide(t, T.alone + 0.3, 0.45, 60);
          MKB.photo(g, 'b_q11', 1040, 120 + sl.d, 760, 331, { rot: 1.5, a: sl.a, grey: 0.7 }); if (sl.on) MKB.tag(g, 1440, 640 + sl.d, 0.95, '$4.63', 'inside the scene\'s take', { rot: 2, a: sl.a, color: '#E7E2D8', strike: t > T.whole });
          MK.copyCard(c, 'Try anything new alone, in a short take, first.', T.copy, T.next);
        } },
    ],
  });
})();
