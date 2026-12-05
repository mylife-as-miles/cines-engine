/* C09 · GENERATING THE TAKES ("Nothing is generated before" to "before paying for the whole scene")
   A sealed package waits on the desk; it opens there: the Q14 animatic (picture only), the reference board in @Image order, the
   prompt, the settings, the quoted price; an independent reviewer (a reviewer window) and its verdict; the author's tap on "Go
   (Recommended)"; one take at draft size inside the 1080p frame the author's pointer greys out; the takes roll past a fal meter
   at $0.2205 a second until fal answers "Exhausted balance"; the author's pointer pushes the Higgsfield plug in and the meter
   counts credits; MAGI-2 moves the still the author ticked (the gunports open,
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
  T.out = W('out', { after: T.ruled }); T.approvedW = W('approved', { after: T.animates });
  const BG = '#F2D9B0', BG2 = '#F6E4C4', DARK = '#262A31';   // DARK: two beats only, the fal meter running out and the block-out's copy
  function review(g, x, y, k) {   // the prompt review of the Q14 package (prompts/Q14.md, "What the independent review changed")
    g.save(); g.translate(x, y); g.scale(k, k);
    MKB.rr(g, 0, 0, 1080, 640, 22); MKB.ink(g, '#FFFFFF', 4.6); MKB.rr(g, 0, 0, 1080, 100, 22); MKB.ink(g, '#2D3340', 4.6);
    MKB.text(g, 'PROMPT REVIEW · read cold', 40, 52, { px: 50, weight: 900, color: '#FFFFFF', align: 'left' });
    MKB.text(g, 'Verdict:', 50, 166, { px: 48, weight: 900, align: 'left' });
    MKB.text(g, 'Send after changes.', 270, 166, { px: 64, weight: 900, align: 'left', color: '#C0562A' });
    // three of its ten findings, in short (each: what was wrong → what changed)
    [['Full-face picture', 'from the collar down'], ['A clashing reference', 'the plain from the air'], ['Metres for the camera', 'fractions of the frame']].forEach(([a, b], i) => {
      const y = 262 + i * 88; MKB.text(g, a, 50, y, { px: 42, weight: 800, align: 'left', color: '#5B616C' });
      g.save(); g.font = '800 42px ' + MKB.FONT; const aw = g.measureText(a).width; g.restore();
      MKB.text(g, '→ ' + b, 50 + aw + 18, y, { px: 42, weight: 900, align: 'left', color: '#2D3340', maxW: 1000 - aw - 68 }); });
    MK.chip(g, '10 FINDINGS', 1040, 565, { px: 52, align: 'right', color: '#5B616C' }); g.restore();
  }

  FILM.seq({
    id: 'C09', title: 'Generating the takes', chapter: 'Generating the takes', from: T.open,
    sound(S) {
      S.cue('paper_tear', T.pack + 0.1, { x: 960 }); S.cue('card_land_1', T.board, { x: 450 }); S.cue('card_land_2', T.images, { x: 1300 }); S.cue('card_land_3', T.prompt, { x: 600 });
      S.cue('click', T.settings, { x: 1400 }); S.cue('ka_ching', T.price + 0.1, { x: 1500 }); S.cue('page_flip', T.reviewer + 0.2, { x: 1200 }); S.cue('click', T.go + 0.05, { x: 900 });
      S.cue('meter_1', T.early + 0.5, { x: 1500 }); S.cue('meter_2', T.second, { x: 1500 }); S.cue('power_down', T.exhausted, { x: 1500 }); S.cue('wrong', T.exhausted + 0.1, { x: 900 });
      S.cue('toggle_on', T.higgs + 0.2, { x: 1300 }); S.cue('meter_3', T.maji, { x: 1500 }); S.cue('lid_creak', T.only, { x: 1300 }); S.cue('thud', T.only + 0.6, { x: 1300 });
    },
    shots: [
      { at: T.open, name: 'the studio: a sealed package on the desk, waiting for the author\'s eye; you wait beside it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 900, y: 640 },
        draw(c) {
          const g = c.g, t = c.t; const A = MK.studio(c, { shelf: { x: 64, w: 360 }, desk: true, chair: true });   // the studio: the package on the desk (the shelf without the book, clear of the chapter card)
          MKB.envelope(g, 290, 360, 720, 400, 0, { label: 'Q14 · THE PACKAGE' });
          MKB.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: 'hands_clasped', expr: 'neutral', look: [1, 0.3], turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Generating the takes');
        } },
      { at: T.pack, name: 'the package opens: the animatic (picture only), the images in @Image order, the prompt, the settings, the price; you look it over',
        clips: [{ name: 'b_q14anim_v', rect: [70, 80, 800, 450], srcIn: 1.0, audio: false, from: T.board - T.pack }],
        draw(c) {
          const g = c.g, t = c.t, out = seg(t, T.board - 0.05, T.board + 0.35, 'outCubic');
          const A = MK.studio(c, { shelf: { x: 64, w: 360 }, desk: true, chair: true, dim: 0.5 * out });   // still the studio; it dims as the package spreads out
          // the envelope on the desk (where the open shot left it) opens on "package", then shrinks away as its contents come out
          if (out < 1) { const es = lerp(1, 0.4, out); g.save(); g.globalAlpha *= 1 - out; g.translate(650, 560); g.scale(es, es); g.translate(-650, -560); MKB.envelope(g, 290, 360, 720, 400, seg(t, T.pack, T.pack + 0.5), { label: 'Q14 · THE PACKAGE' }); g.restore(); }
          const from = (k, x, y, w, h) => [lerp(650 - w * 0.15, x, k), lerp(560 - h * 0.15, y, k), lerp(w * 0.3, w, k), lerp(h * 0.3, h, k)];   // out of the envelope's mouth
          if (t >= T.board - 0.05) { MKB.monitor(c, c.shot.clips[0], 'b_q14anim'); MK.chip(g, 'STORYBOARD', 470, 600, { px: 48, color: '#3A8594' }); }
          const a = seg(t, T.images - 0.1, T.images + 0.35, 'outCubic'); if (a > 0) { const [x, y, w, h] = from(a, 1000, 80, 820, 450); MKB.photo(g, 'b_q14refs', x, y, w, h, { a: clamp(a * 3, 0, 1), rot: a }); g.save(); g.globalAlpha *= clamp(a * 2 - 1, 0, 1); MK.chip(g, 'THE REFERENCES', 1410, 600, { px: 48, color: '#3A8594' }); g.restore(); }
          const p = seg(t, T.prompt - 0.1, T.prompt + 0.35, 'outCubic'); if (p > 0) { const [x, y, w, h] = from(p, 110, 660, 520, 340); g.save(); g.globalAlpha *= clamp(p * 3, 0, 1); g.translate(x, y); g.scale(w / 520, h / 340); MK.doc(g, 0, 0, 520, 340, { title: 'Q14A PROMPT', rows: ['SCENE INTENT', 'GLOBAL LOCKS', 'SHOT-BY-SHOT', '…'], rowH: 50 }); g.restore(); }
          const s = MKB.slide(t, T.settings - 0.1, 0.4, 60); if (s.on) { g.save(); g.globalAlpha *= s.a; [['5 s', 1130, 700], ['21:9', 1320, 700], ['one take', 1210, 795]].forEach(([x, cx, cy]) => MK.chip(g, x, cx, cy + s.d, { px: 48, color: '#2D3340' })); g.restore(); }
          const pr = MKB.slide(t, T.price - 0.05, 0.4, 100); if (pr.on) MKB.tag(g, 1400, 918 + pr.d, 0.9, '12.5 credits', 'quoted', { a: pr.a, rot: -3 });
          MKB.hero(c, { x: A.hero.x + 40, y: A.hero.y + 20, s: 0.56, face: -1, pose: t > T.price ? 'hand_mouth' : 'hands_clasped', expr: t > T.price ? 'surprised' : 'hopeful', look: t > T.price ? [1, 0.4] : [1, -0.6], turn: 0.5 });
        } },
      { at: T.reviewer, name: 'an independent reviewer (a fresh Claude: a reviewer window) reads it cold: the verdict on the Q14 package', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 1100, y: 500 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MK.reviewer(g, MK.REVIEWERS[1], 390, 470, 1.7, { role: 'REVIEWER', px: 52, work: seg(t, T.reviewer + 0.1, T.cold + 0.6) });
          const sl = MKB.slide(t, T.reviewer + 0.2, 0.45, 80);
          g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d); review(g, 760, 190, 1);
          g.restore();
        } },
      { at: T.says, name: 'the author says go: a tap on "Go (Recommended)" from the author\'s chair; the review beside it; you watch', in: 'cut', push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          review(g, 70, 90, 0.5);
          MKB.rr(g, 640, 150, 1000, 470, 20); MKB.ink(g, '#1F232B', 4.6);
          MKB.text(g, 'Q14A: send the take?', 690, 230, { px: 50, weight: 800, align: 'left', color: '#F2C37A' });
          const tap = seg(t, T.go - 0.05, T.go + 0.35);
          MKB.options(g, 690, 300, 900, ['Go (Recommended)'], 0, tap);
          [0, 1].forEach(i => { MKB.rr(g, 690, 414 + i * 100, 900, 84, 18); MKB.ink(g, '#262B33', 4.6); g.fillStyle = '#4A505B'; MKB.rr(g, 740, 446 + i * 100, 380 - i * 90, 22, 8); g.fill(); });
          const st = FILM.pop(t, T.go + 0.05, 0.3); if (st.on) GFX.at(g, 1530, 348, st, q => MKB.icon(q, 'check', 0, 0, 1.1));
          MKB.authorChair(g, 300, 1010, 0.9);
          // the author's tap: a pointer rises from the chair to the Go row and presses it on "go"
          MK.cursorTap(g, 1010, 355, t, T.go, { lead: T.go - T.says - 0.2, hold: 2.0, dx: -680, dy: 260, s: 1.2, color: '#F2C37A' });
          const went = t > T.go + 0.1;
          MKB.hero(c, { x: 1740, y: 1030, s: 0.6, face: -1, pose: went ? 'hands_clasped' : 'stand', expr: went ? 'hopeful' : 'neutral', look: [1, -0.35], turn: 0.45 });
        } },
      { at: T.one, name: 'one take each, at draft size: 992 x 432 inside the greyed 1080p frame; the author rules out the top resolution (a pointer from their chair crosses its price)', in: 'cut', push: { from: 1.0, to: 1.03, x: 1000, y: 420 },
        draw(c) {
          MKB.bg(c, '#E4E9EE'); const g = c.g, t = c.t;
          const big = { x: 400, y: 90, w: 1400, h: 600 }, gk = seg(t, T.out, T.out + 0.5);
          g.save(); g.setLineDash([22, 14]); MKB.rr(g, big.x, big.y, big.w, big.h, 10); g.lineWidth = 6; g.strokeStyle = gk > 0 ? '#9AA0AA' : '#2D3340'; g.stroke(); g.setLineDash([]); g.restore();
          if (gk > 0) { g.save(); g.globalAlpha *= gk; g.fillStyle = 'rgba(120,126,136,0.25)'; MKB.rr(g, big.x, big.y, big.w, big.h, 10); g.fill(); g.restore(); }
          MK.chip(g, '1080p · $1.164 a second', big.x + big.w - 30, big.y + 66, { px: 48, align: 'right', color: gk > 0.5 ? '#9AA0AA' : '#2D3340' });
          const CH = MK.chair(g, 200, 1012, 0.55, {});   // the author's chair, bottom left: the ruling comes from it
          MK.cursorTap(g, big.x + big.w - 300, big.y + 70, t, T.out, { lead: 0.9, hold: 1.4, dx: CH.back[0] - (big.x + big.w - 300), dy: CH.back[1] - (big.y + 70), s: 1.1, color: '#D9443B' });
          g.save(); g.font = '900 48px ' + MKB.FONT; const cw = g.measureText('1080p · $1.164 a second').width; g.restore();
          if (t > T.out) MKB.icon(g, 'cross', big.x + big.w - 30 - cw - 115, big.y + 66, 1.0 * (0.6 + 0.4 * seg(t, T.out, T.out + 0.25)));   // left of the price chip
          const s = 992 / 2520, w = big.w * s, h = w * 432 / 992, sl = MKB.slide(t, T.one + 0.2, 0.4, 60);
          MKB.photo(g, 'b_q04', big.x + 70, big.y + big.h - h - 70 + sl.d, w, h, { border: 0, a: sl.a });
          g.save(); g.globalAlpha *= sl.a; g.lineWidth = 6; g.strokeStyle = '#EC9547'; g.strokeRect(big.x + 70, big.y + big.h - h - 70 + sl.d, w, h); g.restore();
          if (t > T.draft) MK.chip(g, '480p · 992 × 432', big.x + 70 + w / 2, big.y + big.h + 60, { px: 48, color: '#EC9547' });
          const one = MKB.slide(t, T.one + 0.6, 0.35, 40); if (one.on) { g.save(); g.globalAlpha *= one.a; MKB.text(g, '× 1', big.x + 70 + w + 120, big.y + big.h - h / 2 - 70, { px: 110, weight: 900, color: '#FFFFFF', outline: true }); g.restore(); }
        } },
      { at: T.early, name: 'the fal takes roll past (25 of them) and the meter counts $0.2205 a second; fal answers "Exhausted balance"', in: { type: 'slide', dir: 'up' },
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          const stop = T.exhausted, run = Math.min(t, stop), u = seg(run, T.early, stop);
          // a film strip of the takes sliding left
          g.fillStyle = '#14171C'; g.fillRect(0, 150, 1920, 300); g.fillStyle = '#E8ECF2'; for (let i = -1; i < 40; i++) { const hx = ((i * 60 - (run - T.early) * 240) % 2400 + 2400) % 2400 - 60; MKB.rr(g, hx, 166, 30, 22, 4); g.fill(); MKB.rr(g, hx, 412, 30, 22, 4); g.fill(); }
          FAL.forEach((n, i) => { const x = 500 + i * 236 - (run - T.early) * 640; if (x < -240 || x > 1960) return; MKB.photo(g, 'b_t_' + n, x, 228, 216, 144, { border: 0, shadow: false, grey: t > stop ? 0.8 : 0 }); });
          MKB.text(g, '25 takes on fal', 960, 500, { px: 48, weight: 900, color: '#C9D1DC' });
          MKB.meter(g, 120, 600, 760, (u >= 1 ? '≈ $' : '$') + (91.56 * u).toFixed(2), { label: 'fal · the 25 takes', stopped: t > stop + 0.1, px: 90 });   // $102.45 on fal in all, less $10.89 of reference stills
          MKB.text(g, '$0.2205 a second at 480p', 1000, 690, { px: 52, weight: 900, color: '#FFE08A', align: 'left', a: seg(t, T.second - 0.2, T.second + 0.2) });
          if (t > stop - 0.4) MK.term(g, 960, 570, 900, 340, { title: 'fal · 29 Nov', px: 48, typed: (t - stop + 0.4) * 60, lines: [{ text: 'HTTP 403', color: '#E5675C' }, { text: 'User is locked. Reason:', color: '#E8ECF2' }, { text: 'Exhausted balance.', color: '#FF8A80', lit: true }] });
        } },
      { at: T.moved, name: 'the author\'s pointer, from their chair, pushes the Higgsfield plug into the wall; the meter counts credits; MAGI-2', in: 'cut', push: { from: 1.0, to: 1.03, x: 1100, y: 540 },
        draw(c) {
          MKB.bg(c, '#E4E9EE'); const g = c.g, t = c.t;
          g.fillStyle = '#D5DCE3'; g.fillRect(1100, 0, 820, 1080);
          const pk = seg(t, T.higgs - 0.3, T.higgs + 0.3), PS = 1.3, SX = 1440, SY = 360;
          MKB.plug(g, SX, SY, PS, pk, { label: 'HIGGSFIELD' });
          const CH = MK.chair(g, 1760, 1012, 0.5, {});   // the author's chair: the move is theirs, their pointer pushes the plug home
          const ppx = SX + (lerp(-560, -100, pk * pk * (3 - 2 * pk)) - 70) * PS;
          MK.cursorTap(g, ppx, SY + 10, t, T.higgs - 0.35, { lead: 0.8, hold: 0.9, dx: CH.back[0] - ppx, dy: CH.back[1] - SY - 10, s: 1.2, color: '#7BC8F6' });
          const on = seg(t, T.higgs + 0.3, T.higgs + 0.6);
          const cr = Math.min(267, (t - T.higgs - 0.3) * 95);   // settles on the film's recorded total: about 267 credits quoted in all
          MKB.meter(g, 140, 640, 940, on > 0 ? (cr >= 267 ? '≈ 267 cr' : cr.toFixed(0) + ' cr') : '—', { label: 'Higgsfield · quoted in all', color: '#7BC8F6', px: 120, h: 270 });
          const m = MKB.slide(t, T.maji - 0.1, 0.4, 60); if (m.on) { g.save(); g.globalAlpha *= m.a; MK.chip(g, 'MAGI-2', 1400, 775 + m.d, { px: 72, color: '#EC9547' }); g.restore(); }
        } },
      { at: T.animates, name: 'MAGI-2 animates the approved still: the gunports open (Q14A; picture only); about twice the movement asked',
        clips: [{ name: 'b_q14a_t1', rect: [110, 110, 1100, 472], srcIn: 0.0, audio: false, from: T.twice - T.animates - 0.2 }],
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.monitor(c, c.shot.clips[0], 'b_q14still');
          MK.chair(g, 1600, 1012, 0.55, { tick: seg(t, T.approvedW, T.approvedW + 0.35) });   // the still is approved: the author's tick on their chair
          if (t < T.twice - 0.2) MK.chip(g, 'THE APPROVED STILL', 1560, 240, { px: 48, color: '#4FA866' });
          else MK.chip(g, 'MAGI-2 MOVES IT', 1560, 240, { px: 48, color: '#EC9547' });
          // the movement asked for, then what came back: two bars under the picture
          const k = seg(t, T.twice, T.twice + 1.0, 'outCubic');
          MKB.text(g, 'ASKED', 110, 790, { px: 52, weight: 900, color: '#4A4F59', align: 'left' }); MKB.rr(g, 330, 760, 400, 64, 12); MKB.ink(g, '#7BC8F6', 4);
          MKB.text(g, 'GOT', 110, 900, { px: 52, weight: 900, color: '#4A4F59', align: 'left', a: Math.max(0.35, k) }); if (k > 0) { MKB.rr(g, 330, 870, 800 * k, 64, 12); MKB.ink(g, '#EC9547', 4); }
          if (k > 0.9) MKB.text(g, '× 2', 1170, 902, { px: 90, weight: 900, color: '#FFFFFF', outline: true, align: 'left' });
        } },
      { at: T.block, name: 'a rough block-out video attached (left) and the take that copied its flat, centred frames (right); picture only',
        clips: [{ name: 'b_q03a_block_v', rect: [90, 250, 820, 351], srcIn: 0.5, audio: false }, { name: 'b_q03a_t1_v', rect: [1030, 250, 820, 357], srcIn: 0.5, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.monitor(c, c.shot.clips[0], 'b_block', { label: 'THE BLOCK-OUT' }); MKB.monitor(c, c.shot.clips[1], 'b_q03a_t1', { label: 'TAKE 1 · Q03A' });
          const k = MKB.slide(t, T.copied + 0.2, 0.4, 40); if (k.on) MKB.equals(g, 970, 428, 56, { a: k.a, color: '#FFE08A' });
          if (t > T.copied + 0.6) { g.save(); g.globalAlpha *= seg(t, T.copied + 0.6, T.copied + 1.0); MK.chip(g, 'FLAT · CENTRED', 960, 820, { px: 50, color: '#D9443B' }); g.restore(); }
        } },
      { at: T.osita, name: 'not cinematic: the author\'s note lands on their chair; the block-out is dragged into the bin; images only; you watch', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 600 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.authorChair(g, 280, 1010, 0.95);
          const nt = MKB.slide(t, T.osita + 0.1, 0.45, 70);   // the author's own words, from the chair
          if (nt.on) { g.save(); g.globalAlpha *= nt.a; g.translate(300, 360 + nt.d); g.rotate(-0.04); MKB.rr(g, -240, -120, 480, 240, 14); MKB.ink(g, '#FFF3C4', 4.6);
            MKB.text(g, 'Only use image', 0, -38, { px: 56, weight: 900, color: '#2D3340' }); MKB.text(g, 'references.', 0, 36, { px: 56, weight: 900, color: '#2D3340' }); g.restore(); }
          // the block-out: picked up by the author's pointer and dropped into the bin
          const grab = W('only', { after: T.osita }) - 0.6, u = seg(t, grab + 0.3, T.only + 0.7, 'inOutCubic');
          const bx = lerp(900, 1260, u), by = lerp(330, 760, u) - Math.sin(u * Math.PI) * 160, bs = lerp(1, 0.3, seg(u, 0.6, 1));
          MKB.bin(g, 1260, 1020, 1.1, seg(t, T.only - 0.2, T.only + 0.2) - seg(t, T.only + 0.9, T.only + 1.2));
          if (u < 0.98) MKB.photo(g, 'b_block', bx - 320, by - 137, 640, 274, { s: bs, rot: lerp(-2, 30, seg(u, 0.5, 1)), border: 8 });
          if (u < 0.98) MK.cursorTap(g, bx + 30, by + 10, t, grab + 0.3, { lead: 0.8, hold: T.only + 0.7 - grab - 0.3, dx: -560, dy: 200, s: 1.2, color: '#F2C37A' });
          MKB.hero(c, { x: 1700, y: 1030, s: 0.6, face: -1, pose: t > T.only + 0.7 ? 'shrug' : 'stand', expr: t > T.only + 0.7 ? 'polite' : 'worried', look: [1, t > T.only ? 0.4 : -0.1], turn: 0.45 });
        } },
      { at: T.copy, name: 'Copy this: the hand alone, 5 s, $1.10; inside the scene\'s take it would have been $4.63', in: 'cut',
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q11h', 120, 120, 760, 331, { rot: -1.5 }); MKB.tag(g, 520, 640, 0.95, '$1.10', 'the hand alone · 5 s', { rot: -3 });
          const sl = MKB.slide(t, T.alone + 0.3, 0.45, 60);
          MKB.photo(g, 'b_q11', 1040, 120 + sl.d, 760, 331, { rot: 1.5, a: sl.a, grey: 0.7 }); if (sl.on) MKB.tag(g, 1380, 640 + sl.d, 0.95, '$4.63', 'inside the scene\'s take', { rot: 2, a: sl.a, color: '#E7E2D8', strike: seg(t, T.whole, T.whole + 0.3) || false });
          MK.copyCard(c, 'Try anything new alone, in a short take, first.', T.copy, T.next);
        } },
    ],
  });
})();
