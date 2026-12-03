/* C10 · EDIT, GRADE AND SOUND ("Every cut is a script" to "before you pay for another take")
   Thirty recorded cuts stack like cards, I_bell v1 to film v32, beside the cut script; the stray man painted out (before and
   after); the frozen cloud and the drifting one (picture only); the grade board with its three looks; a take's own waveform
   greys to a guide; the 25 locally made effects of cut v9 drop in as their real waveforms; the ear model's verdict on the
   gunport lid; the song and the string theme as silent sleeves, NOT CLEARED (the mix goes quiet here); the cut so far runs into
   the toy wide and pauses at 5:15 of 6:40; the reel goes into its can on the shelf; the cloud before and after again, small. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  const SFX = ['wind_vale_field', 'wind_vale_farmland', 'wind_altitude_arches', 'rockfall_boom', 'rockfall_body_a', 'rockfall_body_b', 'rockfall_crack', 'ox_snort', 'crows_burst',
    'bowl_on_stone', 'hoe_chop', 'run_boots_mud', 'run_breath', 'child_steps_mud', 'boots_away_mud', 'bowl_taken', 'grab_run_up', 'bowl_slop', 'wax_press_soft', 'wax_peel',
    'bell_landing_big', 'chains_heavy', 'bell_ram_clang', 'applause_gloved_vast', 'bowl_buzz_on_stone'];   // audio/sfx/v9/manifest.json, the 25 of cut v9
  const media = { b_paint_before: 'out/media/b/paint_before.jpg', b_paint_after: 'out/media/b/paint_after.jpg', b_cloud_before: 'out/media/b/cloud_before.jpg',
    b_cloud_after: 'out/media/b/cloud_after2.jpg', b_look: 'out/media/b/look_board.jpg', b_q04b: 'out/media/b/q04.jpg', b_wf_take: 'out/media/b/wf/take_Q04.png',
    b_sofar: 'out/media/b/sofar_q15.jpg', b_v32end: 'out/media/b/sofar_start.jpg' };
  SFX.forEach(n => { media['b_wf_' + n] = 'out/media/b/wf/' + n + '.png'; });
  MK.add(media);
  MK.addClips({ b_cloud_before_v: { src: F + 'out/review/cloud_test_before.mp4' }, b_cloud_after_v: { src: F + 'out/review/cloud_test_after.mp4' },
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
  const BG = '#D6E5C9', BG2 = '#E2EDD8', DARK = '#262A31';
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
          for (let i = 0; i < n; i++) { const top = i === n - 1, x = 150 + i * 14, y = 330 + i * 12;
            MKB.rr(g, x, y, 560, 300, 18); MKB.ink(g, top ? '#FFFFFF' : (i % 2 ? '#F3EDE2' : '#E9E1D2'), 3.4);
            if (top) { MKB.text(g, CUTS[i], x + 280, y + 120, { px: 72, weight: 900, color: i === CUTS.length - 1 ? '#C0562A' : '#2D3340' }); MKB.text(g, 'script + edit list', x + 280, y + 210, { px: 40, weight: 800, color: '#6A7180' }); } }
          MKB.text(g, n + ' cuts', 520, 230, { px: 80, weight: 900, color: '#FFFFFF', outline: true, a: seg(t, T.open + 2.0, T.open + 2.3) });
          MK.term(g, 1080, 260, 780, 560, { title: 'the cut script · v32', px: 32, typed: (t - T.open - 0.8) * 40, lines: ['Cut v32: cut v31, then Q14,', 'the fleet comes down, whole.', 'Editing only: every picture', 'is from takes the film has.', '', 'the fleet comes down  Q14B', 'the ports             Q14A', 'the signal            Q14E', 'the gunners           Q14C', 'the armies look up    Q14D'] });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Edit, grade and sound', { x: 960, y: 140, scale: 0.6 });
        } },
      { at: T.fixes, name: 'many fixes were free: the stray man painted out (Q03A take 2, before and after)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_paint_before', 90, 200, 820, 352, { rot: -1 }); MK.chip(g, 'AS GENERATED', 500, 640, { px: 44, color: '#5B616C' });
          const k = seg(t, T.stray + 0.2, T.stray + 0.6); if (k > 0) { g.save(); g.globalAlpha *= k; g.beginPath(); g.ellipse(385, 486, 60, 80, 0, 0, 7); g.lineWidth = 7; g.strokeStyle = '#D9443B'; g.stroke(); g.restore(); }
          const sl = MKB.slide(t, T.stray + 0.6, 0.45, 60);
          MKB.photo(g, 'b_paint_after', 1010, 200 + sl.d, 820, 352, { rot: 1, a: sl.a }); if (sl.on) { g.save(); g.globalAlpha *= sl.a; MK.chip(g, 'PAINTED OUT', 1420, 640, { px: 44, color: '#4FA866' }); g.restore(); }
          const tg = MKB.slide(t, T.fixes + 0.3, 0.4, 100); if (tg.on) MKB.tag(g, 960, 880 + tg.d, 0.9, '$0', 'fixed in code', { a: tg.a, rot: -2 });
        } },
      { at: T.cloud, name: 'a frozen cloud made to drift: before and after (picture only)', in: 'cut',
        clips: [{ name: 'b_cloud_before_v', rect: [70, 260, 860, 374], srcIn: 0.0, audio: false }, { name: 'b_cloud_after_v', rect: [990, 260, 860, 374], srcIn: 0.0, audio: false }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g;
          MKB.clip(c, c.shot.clips[0], 'b_cloud_before', { label: 'FROZEN' }); MKB.clip(c, c.shot.clips[1], 'b_cloud_after', { label: 'DRIFTING', labelColor: '#4FA866' });
        } },
      { at: T.grade, name: 'the grade board: source, matched, and the three looks built in code; no reference still matched', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 1300, y: 500 },
        draw(c) {
          MKB.bg(c, '#1C1F25'); const g = c.g, t = c.t;
          const x0 = 90, y0 = 190, w = 1740, h = 954 * 1740 / 2000; MKB.photo(g, 'b_look', x0, y0, w, h, { border: 0 });
          g.fillStyle = '#1C1F25'; g.fillRect(x0, y0, w, 78 * w / 2000);   // the board's own small headers, covered by legible chips
          const COL = [['SOURCE', '#5B616C'], ['MATCHED', '#5B616C'], ['ORISON WHITE', '#EC9547'], ['BELL IRON', '#EC9547'], ['ILLUMINATED VELLUM', '#EC9547']];
          COL.forEach(([nm, col], i) => { const k = seg(t, T.grade + 0.3 + (i > 1 ? (i - 1) * 0.35 : 0), T.grade + 0.6 + (i > 1 ? (i - 1) * 0.35 : 0)); if (k <= 0) return;
            g.save(); g.globalAlpha *= k; MK.chip(g, nm, i === 4 ? x0 + w - 10 : x0 + (i + 0.5) * w / 5 + 8, y0 + 30, { px: 32, align: i === 4 ? 'right' : 'center', color: col }); g.restore(); });
          const cd = MKB.slide(t, T.code - 0.1, 0.4, -60); if (cd.on) { g.save(); g.globalAlpha *= cd.a; MK.chip(g, 'BUILT IN CODE · ASC CDL → 3D LUT', 1360, 130 + cd.d, { px: 42, color: '#3A8594' }); g.restore(); }
          const m = MKB.slide(t, T.matched, 0.4, -60); if (m.on) { g.save(); g.globalAlpha *= m.a; MKB.rr(g, 120, 70 + m.d, 200, 100, 8); g.setLineDash([12, 8]); g.lineWidth = 5; g.strokeStyle = '#9AA0AA'; g.stroke(); g.setLineDash([]);
            MKB.icon(g, 'cross', 220, 120 + m.d, 0.9); MKB.text(g, 'no film matched', 350, 122 + m.d, { px: 46, weight: 900, color: '#FFFFFF', align: 'left' }); g.restore(); }
        } },
      { at: T.sound, name: 'the video model\'s own sound (a take\'s waveform) greys to a guide', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 640 },
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          MKB.photo(g, 'b_q04b', 560, 100, 800, 348, { border: 8 });
          const gr = seg(t, T.guide - 0.1, T.guide + 0.5);
          MKB.rr(g, 160, 530, 1600, 250, 18); MKB.ink(g, '#14171C', 4.6); MKB.wave(g, 'b_wf_take', 160, 545, 1600, 220, { grey: gr, a: 1 - 0.4 * gr });
          MK.chip(g, 'THE TAKE\'S OWN SOUND', 960, 840, { px: 44, color: '#5B616C' });
          if (gr > 0.5) { g.save(); g.globalAlpha *= seg(t, T.guide + 0.2, T.guide + 0.5); MK.chip(g, 'A GUIDE ONLY', 960, 655, { px: 64, color: '#EC9547' }); g.restore(); }
        } },
      { at: T.asked, name: 'effects made locally with Stable Audio: the 25 of cut v9 drop in as their waveforms', in: { type: 'slide', dir: 'up' },
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t; let n = 0;
          SFX.forEach((s, i) => { const k = seg(t, T.asked + 0.4 + i * 0.12, T.asked + 0.7 + i * 0.12, 'outCubic'); if (k <= 0) return; n++;
            const x = 70 + (i % 5) * 360, y = 220 + Math.floor(i / 5) * 150 - (1 - k) * 60;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 340, 130, 12); MKB.ink(g, '#14171C', 3); MKB.wave(g, 'b_wf_' + s, x + 10, y + 10, 320, 110); g.restore(); });
          MK.chip(g, 'STABLE AUDIO · LOCAL · FREE', 960, 120, { px: 48, color: '#3A8594' });
        } },
      { at: T.made, name: '25, and the ear model\'s verdict on the gunport lid', in: 'cut', push: { from: 1.0, to: 1.04, x: 1200, y: 480 },
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t;
          SFX.forEach((s, i) => { const x = 70 + (i % 5) * 160, y = 230 + Math.floor(i / 5) * 120; MKB.rr(g, x, y, 150, 100, 10); MKB.ink(g, '#14171C', 3); MKB.wave(g, 'b_wf_' + s, x + 6, y + 8, 138, 84); });
          MKB.text(g, '25', 470, 900, { px: 150, weight: 900, color: '#FFFFFF', outline: true });
          MK.term(g, 950, 200, 900, 560, { title: 'the ear model', px: 40, typed: (t - T.made - 0.3) * 50, lines: ['the gunport lid:', '', '"a heavy wooden hatch', ' or door thudding open"', '', { text: '82 %   pass', color: '#7CE38B' }] });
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
          MKB.clip(c, c.shot.clips[0], t > T.paused ? 'b_sofar' : 'b_v32end', { bezel: 'frame' });
          MKB.progress(g, 160, 860, 1600, 315.2 / 400, { left: '5:15', right: '6:40', leftColor: '#FFFFFF' });
          const st = FILM.pop(t, T.paused + 0.1, 0.3); if (st.on) GFX.at(g, 960, 438, st, q => MKB.icon(q, 'pause', 0, 0, 1.4));
        } },
      { at: T.later, name: 'the reel goes into its can on the shelf: cut 32', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.05, x: 900, y: 560 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          g.fillStyle = '#8B5E3C'; MKB.rr(g, 200, 760, 1400, 50, 8); MKB.ink(g, '#8B5E3C', 4.6);
          const lid = seg(t, T.waits + 0.1, T.waits + 0.5, 'inQuad'), drop = seg(t, T.later + 0.2, T.later + 0.9, 'outCubic');
          MKB.can(g, 900, 700, 1.05, { reel: 1, lid, label: lid > 0.9 ? 'CUT 32 · 5:15' : null });
          if (lid < 0.05) { g.save(); g.translate(900, lerp(250, 650, drop)); g.scale(1, lerp(1, 0.3, drop)); g.beginPath(); g.arc(0, 0, 170, 0, 7); MKB.ink(g, '#2D3340', 4.6);
            for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + t; g.beginPath(); g.arc(Math.cos(a) * 95, Math.sin(a) * 95, 36, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); } g.beginPath(); g.arc(0, 0, 26, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); g.restore(); }
          MKB.hero(c, { x: 1660, y: 1030, s: 0.6, face: -1, pose: 'stand', expr: 'neutral', look: [1, 0.2], turn: 0.4 });
        } },
      { at: T.copy, name: 'Copy this: the cloud before and after again, small', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g;
          MKB.photo(g, 'b_cloud_before', 220, 170, 680, 296, { rot: -1.5 }); MK.chip(g, 'TAKE AS IT CAME', 560, 545, { px: 40, color: '#5B616C' });
          MKB.photo(g, 'b_cloud_after', 1020, 170, 680, 296, { rot: 1.5 }); MK.chip(g, 'EDITED · $0', 1360, 545, { px: 40, color: '#4FA866' });
          MKB.text(g, '→', 960, 320, { px: 110, weight: 900, color: '#FFFFFF', outline: true });
          MK.copyCard(c, 'Edit before you pay for another take.', T.copy, T.next);
        } },
    ],
  });
})();
