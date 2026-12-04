/* C10 · EDIT, GRADE AND SOUND ("Every cut is a script" to "before you pay for another take")
   Thirty recorded cuts stack like cards, I_bell v1 to film v32, beside the cut script (v32 = v31 + Q14 lit); the stray man
   painted out (before and after); the frozen cloud and the drifting one (picture only); the grade: the same crop of her seal three
   times, one look each, each with its --look flag; a take's own waveform greys to a guide; the author's note on the chair, then the
   25 locally made effects of cut v9 drop in as their real waveforms; each with the ear model's verdict: what was asked for (the
   prompt) and what it was heard as, two rows; the song and the string theme as silent sleeves, NOT CLEARED (the mix goes quiet
   here); the cut so far runs into the toy wide and a cursor from the chair pauses it at 5:15 of 6:40; the author's note "later"
   on the chair, the reel goes into its can, the can onto the shelf (CUT 32 · 5:15); the stray man before and after again, small. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  const SFX = ['wind_vale_field', 'wind_vale_farmland', 'wind_altitude_arches', 'rockfall_boom', 'rockfall_body_a', 'rockfall_body_b', 'rockfall_crack', 'ox_snort', 'crows_burst',
    'bowl_on_stone', 'hoe_chop', 'run_boots_mud', 'run_breath', 'child_steps_mud', 'boots_away_mud', 'bowl_taken', 'grab_run_up', 'bowl_slop', 'wax_press_soft', 'wax_peel',
    'bell_landing_big', 'chains_heavy', 'bell_ram_clang', 'applause_gloved_vast', 'bowl_buzz_on_stone'];   // audio/sfx/v9/manifest.json, the 25 of cut v9
  const media = { b_paint_before: 'out/media/b/paint_before.jpg', b_paint_after: 'out/media/b/paint_after.jpg', b_cloud_before: 'out/media/b/cloud_before.jpg',
    b_cloud_after: 'out/media/b/cloud_after2.jpg', b_q04b: 'out/media/b/q04.jpg', b_wf_take: 'out/media/b/wf/take_Q04.png',
    b_sofar: 'out/media/b/sofar_q15.jpg', b_v32end: 'out/media/b/sofar_start.jpg', b_bank_before: 'out/media/b/cloud_before_bank.jpg', b_bank_after: 'out/media/b/cloud_after_bank.jpg',
    b_seal_or: F + 'grade/board/3_seal__3_orison.jpg', b_seal_bi: F + 'grade/board/3_seal__4_belliron.jpg', b_seal_ve: F + 'grade/board/3_seal__5_vellum.jpg' };
  SFX.forEach(n => { media['b_wf_' + n] = 'out/media/b/wf/' + n + '.png'; });
  MK.add(media);
  MK.addClips({ b_cloud_before_v: { src: 'out/media/b/cloud_before_bank.mp4' }, b_cloud_after_v: { src: 'out/media/b/cloud_after_bank.mp4' },   // the cloud bank behind the tower, cropped (tools/media/b.sh)
    b_sofar_v: { src: F + 'out/review/film_so_far_with_Q15.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('every cut is a script'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('every cut is a script'), rebuilt: W('can be rebuilt'), fixes: W('many fixes were free'), stray: W('a stray man'), cloud: W('a frozen cloud'), drift: W('made to drift'),
    grade: W('the grade is three looks'), code: W('built in code'), matched: W('no other films frames'), sound: W('the video models own sound'), guide: W('only a guide'),
    asked: W('osita asked for effects'), stable: W('stable audio'), made: W('claude made twentyfive'), ear: W('an ear model'), lyria: W('its lyria song'), cleared: W('arent cleared'), hear: W('wont hear them'),
    toy: W('then the toy wide'), paused: W('paused the film'), later: W('osita said wed continue'), waits: W('it waits at'), copy: W('copy this'), edit: W('edit before you pay'),
  };
  T.next = FILM.W('the second film');
  Object.assign(T, { free: W('free', { after: T.fixes }), painted: W('painted', { after: T.stray }), three: W('three', { after: T.grade }), looksW: W('looks', { after: T.grade }),
    codeW: W('code', { after: T.code }), effects: W('effects', { after: T.asked }), checked: W('checked', { after: T.made }), earW: W('ear', { after: T.ear }),
    songW: W('song', { after: T.lyria }), string: W('string', { after: T.lyria }), laterW: W('later', { after: T.later }), thirty: W('thirtytwo', { after: T.waits }) });
  const ASKED = 'An enormous bronze bell weighing many tons dropping onto a massive oak beam …';   // bell_landing_big's prompt (audio/sfx/v9/check.json), cut short
  const LOOKS = [['b_seal_or', ['ORISON WHITE'], '--look orison'], ['b_seal_bi', ['BELL IRON'], '--look belliron'], ['b_seal_ve', ['ILLUMINATED', 'VELLUM'], '--look vellum']];   // tools/grade_bell.py's three looks
  const BG = '#D6E5C9', BG2 = '#E2EDD8', DARK = '#262A31';   // DARK: one beat, the toy wide that paused the film
  const CUTS = ['I_bell v1', 'v4', 'v5', 'v6', 'v7', 'v8', 'v9'].concat(Array.from({ length: 23 }, (_, i) => 'film v' + (i + 10)));

  FILM.seq({
    id: 'C10', title: 'Edit, grade and sound', chapter: 'Edit, grade and sound', from: T.open,
    sound(S) {
      S.cue('card_land_1', T.open + 0.5, { x: 600 }); S.cue('card_land_2', T.rebuilt, { x: 600 }); S.cue('mirror_shimmer', T.stray + 0.4, { x: 1300 });
      S.cue('cloud', T.cloud, { x: 960 }); S.cue('page_flip', T.grade + 0.2, { x: 960 }); S.cue('dim', T.guide, { x: 960 });
      S.cue('card_land_1', T.stable, { x: 960 }); S.cue('typing', T.ear - 0.4, { x: 1300 }); S.cue('stamp', T.cleared, { x: 960 });
      S.silence(T.lyria, T.toy - 0.3);   // "so you won't hear them here": the bed drops out under this line
      S.cue('silent_click', T.paused, { x: 960 }); S.cue('lid_creak', T.later + 0.6, { x: 900 }); S.cue('vault_clunk', T.waits + 0.4, { x: 900 });
    },
    shots: [
      { at: T.open, name: 'thirty recorded cuts stack like cards, I_bell v1 to film v32; the cut script beside them', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 700, y: 560 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const n = Math.floor(clamp((t - T.open - 0.4) / 3.2, 0, 1) * CUTS.length + 1e-6);
          for (let i = 0; i < n; i++) { const top = i === n - 1, x = 130 + i * 12, y = 330 + i * 11;
            MKB.rr(g, x, y, 560, 300, 18); MKB.ink(g, top ? '#FFFFFF' : (i % 2 ? '#F3EDE2' : '#E9E1D2'), 3.4);
            if (top) { MKB.text(g, CUTS[i], x + 280, y + 120, { px: 72, weight: 900, color: i === CUTS.length - 1 ? '#C0562A' : '#2D3340' }); MKB.text(g, 'script + edit list', x + 280, y + 210, { px: 40, weight: 800, color: '#6A7180' }); } }
          MKB.text(g, n + ' cuts', 500, 230, { px: 80, weight: 900, color: '#FFFFFF', outline: true, a: seg(t, T.open + 2.0, T.open + 2.3) });
          MK.term(g, 1110, 250, 750, 600, { title: 'the cut script · v32', px: 32, typed: (t - T.open - 0.8) * 44, lines: ['Cut v32: cut v31, then Q14,', 'the fleet comes down, playing', 'whole; …', 'Editing only: every picture is', 'from takes the film already has.', '', 'the fleet comes down  take Q14B …', 'the ports             take Q14A …', 'the signal            take Q14E …', 'the gunners at the port  …'] });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Edit, grade and sound', { x: 960, y: 140, scale: 0.6 });
        } },
      { at: T.fixes, name: 'many fixes were free: the stray man painted out (Q03A take 2, before and after)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_paint_before', 90, 200, 820, 352, { rot: -1 }); MK.chip(g, 'AS GENERATED', 500, 640, { px: 48, color: '#5B616C' });
          const k = seg(t, T.stray + 0.2, T.stray + 0.6); if (k > 0) { g.save(); g.globalAlpha *= k; g.beginPath(); g.ellipse(385, 486, 60, 80, 0, 0, 7); g.lineWidth = 7; g.strokeStyle = '#D9443B'; g.stroke(); g.restore(); }
          const sl = MKB.slide(t, T.stray + 0.6, 0.45, 60);
          MKB.photo(g, 'b_paint_after', 1010, 200 + sl.d, 820, 352, { rot: 1, a: sl.a }); if (sl.on) { g.save(); g.globalAlpha *= sl.a; MK.chip(g, 'PAINTED OUT', 1420, 640, { px: 48, color: '#4FA866' }); g.restore(); }
          const tg = MKB.slide(t, T.fixes + 0.3, 0.4, 100); if (tg.on) MKB.tag(g, 960, 880 + tg.d, 0.95, '$0', 'fixed in code', { a: tg.a, rot: -2 });
        } },
      { at: T.cloud, name: 'a frozen cloud made to drift: the cloud bank behind the tower, before and after (picture only), its measured drift', in: 'cut',
        clips: [{ name: 'b_cloud_before_v', rect: [330, 110, 520, 638], srcIn: 0.0, audio: false }, { name: 'b_cloud_after_v', rect: [1070, 110, 520, 638], srcIn: 0.0, audio: false }],
        draw(c) {
          MKB.bg(c, BG2); const g = c.g;
          MKB.monitor(c, c.shot.clips[0], 'b_bank_before'); MKB.monitor(c, c.shot.clips[1], 'b_bank_after');
          MK.chip(g, 'FROZEN · 0 px a second', 590, 840, { px: 48, color: '#5B616C' }); MK.chip(g, 'DRIFTING · +4 px a second', 1330, 840, { px: 48, color: '#4FA866' });   // the cloud bank's drift, tracked (edit/film_v15.md)
          MKB.text(g, '→', 960, 430, { px: 110, weight: 900, color: '#FFFFFF', outline: true });
        } },
      { at: T.grade, name: 'the grade: the board, then one frame (her seal) in three bands, one look each; built in code; no other film\'s frames', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const sw = seg(t, T.grade + 1.0, T.grade + 1.5, 'inOutCubic'), fx = 202, fy = 150, fw = 1516, fh = 660;
          if (sw < 1) MKB.photo(g, 'b_look', 120, 160, 1680, 1680 * 954 / 2000, { border: 12, a: 1 - sw });
          if (sw > 0) { g.save(); g.globalAlpha *= sw;
            MKB.rr(g, fx - 14 + 10, fy - 14 + 12, fw + 28, fh + 28, 6); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); MKB.rr(g, fx - 14, fy - 14, fw + 28, fh + 28, 6); MKB.ink(g, '#FFFFFF', 3.4);
            ['b_seal_or', 'b_seal_bi', 'b_seal_ve'].forEach((n, i) => { const im = MK.img[n]; if (!im) return; g.drawImage(im, im.width * i / 3, 0, im.width / 3, im.height, fx + fw * i / 3, fy, fw / 3, fh); });
            g.fillStyle = '#FFFFFF'; [1, 2].forEach(i => { g.fillRect(fx + fw * i / 3 - 4, fy, 8, fh); });
            g.strokeStyle = MKB.INK; g.lineWidth = 2.6; g.strokeRect(fx, fy, fw, fh); g.restore(); }
          [['ORISON WHITE'], ['BELL IRON'], ['ILLUMINATED', 'VELLUM']].forEach((nm, i) => { const k = MKB.slide(t, T.grade + 1.3 + i * 0.3, 0.35, 40); if (!k.on) return;
            nm.forEach((ln, j) => MKB.text(g, ln, fx + fw * (i + 0.5) / 3, 878 + j * 62 + k.d, { px: 56, weight: 900, color: '#FFFFFF', outline: true, a: k.a })); });
          const cd = MKB.slide(t, T.code - 0.1, 0.4, -40); if (cd.on) { g.save(); g.globalAlpha *= cd.a; MK.chip(g, 'BUILT IN CODE', 520, 150 + cd.d, { px: 48, color: '#3A8594' }); g.restore(); }
          const m = MKB.slide(t, T.matched, 0.4, -40); if (m.on) { g.save(); g.globalAlpha *= m.a; const r = MK.chip(g, 'NO OTHER FILM\'S FRAMES', 1400, 150 + m.d, { px: 48, color: '#5B616C' }); MKB.icon(g, 'cross', r.x - 6, 150 + m.d, 0.85); g.restore(); }
        } },
      { at: T.sound, name: 'the video model\'s own sound (a take\'s waveform) greys to a guide', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 640 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q04b', 560, 100, 800, 348, { border: 8 });
          const gr = seg(t, T.guide - 0.1, T.guide + 0.5);
          MKB.rr(g, 160, 530, 1600, 250, 18); MKB.ink(g, '#14171C', 4.6); MKB.wave(g, 'b_wf_take', 160, 545, 1600, 220, { grey: gr, a: 1 - 0.4 * gr });
          MK.chip(g, 'THE TAKE\'S OWN SOUND', 960, 840, { px: 48, color: '#5B616C' });
          if (gr > 0.5) { g.save(); g.globalAlpha *= seg(t, T.guide + 0.2, T.guide + 0.5); MK.chip(g, 'GUIDE', 960, 655, { px: 64, color: '#EC9547' }); g.restore(); }
        } },
      { at: T.asked, name: 'effects made locally with Stable Audio: the 25 of cut v9 drop in as their waveforms', in: { type: 'slide', dir: 'up' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; let n = 0;
          SFX.forEach((s, i) => { const k = seg(t, T.asked + 0.4 + i * 0.12, T.asked + 0.7 + i * 0.12, 'outCubic'); if (k <= 0) return; n++;
            const x = 70 + (i % 5) * 360, y = 220 + Math.floor(i / 5) * 150 - (1 - k) * 60;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 340, 130, 12); MKB.ink(g, '#14171C', 3); MKB.wave(g, 'b_wf_' + s, x + 10, y + 10, 320, 110); g.restore(); });
          const sa = MKB.slide(t, T.stable - 0.05, 0.4, -40); if (sa.on) { g.save(); g.globalAlpha *= sa.a; MK.chip(g, 'STABLE AUDIO · LOCAL · FREE', 960, 125 + sa.d, { px: 48, color: '#3A8594' }); g.restore(); }
        } },
      { at: T.made, name: '25, each with the ear model\'s verdict (22 pass, 3 fail); the bell landing lit and its verdict typed', in: 'cut', push: { from: 1.0, to: 1.04, x: 1200, y: 480 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const FAIL = ['crows_burst', 'bell_ram_clang', 'applause_gloved_vast'], LIT = 'bell_landing_big';
          SFX.forEach((sn, i) => { const x = 80 + (i % 5) * 160, y = 200 + Math.floor(i / 5) * 124, lit = sn === LIT;
            MKB.rr(g, x, y, 150, 100, 10); MKB.ink(g, '#14171C', lit ? 0 : 3); if (lit) { MKB.rr(g, x - 6, y - 6, 162, 112, 12); g.lineWidth = 7; g.strokeStyle = '#EC9547'; g.stroke(); }
            MKB.wave(g, 'b_wf_' + sn, x + 6, y + 8, 138, 84);
            const k = seg(t, T.ear + i * 0.03, T.ear + 0.25 + i * 0.03); if (k > 0) MKB.icon(g, FAIL.includes(sn) ? 'cross' : 'check', x + 138, y + 10, 0.5 * k); });
          const ok = seg(t, T.ear + 0.9, T.ear + 1.2); if (ok > 0) { g.save(); g.globalAlpha *= ok; MK.chip(g, '22 PASS · 3 FAIL', 470, 870, { px: 48, color: '#5B616C' }); g.restore(); }
          MKB.text(g, '25', 470, 930 - 140 * ok, { px: 150, weight: 900, color: '#FFFFFF', outline: true, a: 1 - ok });
          MK.term(g, 940, 190, 920, 600, { title: 'the ear model', px: 40, typed: (t - T.made - 0.1) * 80, lines: ['the bell landing:', '', '"An enormous bronze bell', ' weighing many tons dropping', ' onto a massive oak beam …"', '', { text: '98 %   pass', color: '#7CE38B' }] });
        } },
      { at: T.lyria, name: 'the song and the string theme: silent sleeves, NOT CLEARED; the mix goes quiet', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          const a = MKB.slide(t, T.lyria + 0.1, 0.45, 80), b = MKB.slide(t, T.lyria + 1.0, 0.45, 80);
          g.save(); g.globalAlpha *= a.a; MKB.sleeve(g, 520, 470 + a.d, 1.0, { label: 'THE SONG', rot: -0.04 }); g.restore();
          if (b.on) { g.save(); g.globalAlpha *= b.a; MKB.sleeve(g, 1300, 470 + b.d, 1.0, { label: 'STRING THEME', rot: 0.04, color: '#D7E3E8', disc: '#3A8594' }); g.restore(); }
          STAGE.stamp(c, 960, 880, T.cleared + 0.1, 'NOT CLEARED', { size: 90, rot: -0.06 });
        } },
      { at: T.toy, name: 'the cut so far runs into the toy wide (picture only) and pauses: 5:15 of a planned 6:40',
        clips: [{ name: 'b_sofar_v', rect: [160, 90, 1600, 697], srcIn: 312.4, audio: false, to: T.paused - T.toy + 0.1 }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.monitor(c, c.shot.clips[0], t > T.paused ? 'b_sofar' : 'b_v32end');
          MKB.progress(g, 160, 860, 1600, 315.2 / 400, { left: '5:15', right: '6:40', leftColor: '#FFFFFF' });
          const st = FILM.pop(t, T.paused + 0.1, 0.3); if (st.on) GFX.at(g, 960, 438, st, q => MKB.icon(q, 'pause', 0, 0, 1.4));
        } },
      { at: T.later, name: 'the studio: the reel goes into its can on the desk, the lid on (cut 32); the can goes up onto the shelf; you watch', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t, up = seg(t, T.waits + 1.15, T.waits + 1.85, 'inOutCubic'), landed = up >= 1;
          const A = MK.studio(c, { shelf: true, desk: true, chair: true, shelfCan: landed });
          const lid = seg(t, T.waits + 0.1, T.waits + 0.5, 'inQuad'), drop = seg(t, T.later + 0.2, T.later + 0.9, 'outCubic');
          const cs = lerp(0.75, 0.2, up), cx = lerp(620, A.shelf.x + A.shelf.w - 18 - 268 * 0.2, up), base = lerp(A.desk.y, A.shelf.y, up) - Math.sin(up * Math.PI) * 120;
          if (!landed) MK.filmCan(g, cx, base, cs, { base: true, reel: 1, lid, label: lid > 0.9 ? undefined : null });
          if (lid < 0.05) { g.save(); g.translate(620, lerp(260, A.desk.y - 120, drop)); g.scale(0.75, 0.75 * lerp(1, 0.3, drop)); g.beginPath(); g.arc(0, 0, 170, 0, 7); MKB.ink(g, '#2D3340', 4.6);
            for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + t; g.beginPath(); g.arc(Math.cos(a) * 95, Math.sin(a) * 95, 36, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); } g.beginPath(); g.arc(0, 0, 26, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); g.restore(); }
          MKB.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: up > 0 ? 'point' : 'stand', expr: up > 0.5 ? 'hopeful' : 'polite', look: up > 0 ? [1, -0.6] : [1, 0.2], turn: 0.45 });
        } },
      { at: T.copy, name: 'Copy this: the stray man painted out again, small: the take as it came, and edited for nothing', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g;
          MKB.photo(g, 'b_paint_before', 220, 170, 680, 292, { rot: -1.5 }); MK.chip(g, 'TAKE AS IT CAME', 560, 545, { px: 48, color: '#5B616C' });
          g.save(); g.beginPath(); g.ellipse(220 + 295 * 680 / 820, 170 + 286 * 292 / 352, 50, 66, 0, 0, 7); g.lineWidth = 7; g.strokeStyle = '#D9443B'; g.stroke(); g.restore();
          MKB.photo(g, 'b_paint_after', 1020, 170, 680, 292, { rot: 1.5 }); MK.chip(g, 'EDITED · $0', 1360, 545, { px: 48, color: '#4FA866' });
          MKB.text(g, '→', 960, 320, { px: 110, weight: 900, color: '#FFFFFF', outline: true });
          MK.copyCard(c, 'An edit is free. Another take is not.', T.copy, T.next);
        } },
    ],
  });
})();
