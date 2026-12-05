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
    madeD: W('made', { after: T.cloud }), songW: W('song', { after: T.lyria }), string: W('string', { after: T.lyria }), laterW: W('later', { after: T.later }), thirty: W('thirtytwo', { after: T.waits }) });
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
      { at: T.open, name: 'thirty recorded cuts stack like cards, I_bell v1 to film v32; the cut script beside them, its recipe lit (v32 = v31 + Q14)', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 700, y: 560 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const n = Math.floor(clamp((t - T.open - 0.4) / 3.2, 0, 1) * CUTS.length + 1e-6);
          for (let i = 0; i < n; i++) { const top = i === n - 1, x = 130 + i * 12, y = 330 + i * 11;
            MKB.rr(g, x, y, 560, 300, 18); MKB.ink(g, top ? '#FFFFFF' : (i % 2 ? '#F3EDE2' : '#E9E1D2'), 3.4);
            if (top) { MKB.text(g, CUTS[i], x + 280, y + 120, { px: 72, weight: 900, color: i === CUTS.length - 1 ? '#C0562A' : '#2D3340' }); MKB.text(g, 'script + edit list', x + 280, y + 210, { px: 48, weight: 800, color: '#6A7180' }); } }
          MKB.text(g, n + ' cuts', 500, 230, { px: 80, weight: 900, color: '#FFFFFF', outline: true, a: seg(t, T.open + 2.0, T.open + 2.3) });
          MK.term(g, 1110, 300, 750, 560, { title: 'the cut script · v32', px: 34, typed: (t - T.open - 0.8) * 44, lines: [{ text: 'Cut v32: cut v31, then Q14,', lit: true }, 'the fleet comes down, playing', 'whole; …', 'Editing only: every picture is', 'from takes the film already has.', '', 'the fleet comes down  take Q14B …', 'the ports             take Q14A …', 'the signal            take Q14E …'] });
          const rb = MKB.slide(t, T.rebuilt + 0.25, 0.4, 40); if (rb.on) { g.save(); g.globalAlpha *= rb.a; MK.chip(g, 'v32 = v31 + Q14', 1485, 930 + rb.d, { px: 56, color: '#C0562A' }); g.restore(); }   // the lit line, enlarged: how a version is rebuilt
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'Edit, grade and sound');
        } },
      { at: T.fixes, name: 'many fixes were free: the stray man painted out (Q03A take 2, before and after)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_paint_before', 90, 200, 820, 352, { rot: -1 }); MK.chip(g, 'AS GENERATED', 500, 640, { px: 48, color: '#5B616C' });
          const k = seg(t, T.stray + 0.2, T.stray + 0.6); if (k > 0) { g.save(); g.globalAlpha *= k; g.beginPath(); g.ellipse(385, 486, 60, 80, 0, 0, 7); g.lineWidth = 7; g.strokeStyle = '#D9443B'; g.stroke(); g.restore(); }
          const sl = MKB.slide(t, T.painted, 0.45, 60);
          MKB.photo(g, 'b_paint_after', 1010, 200 + sl.d, 820, 352, { rot: 1, a: sl.a }); if (sl.on) { g.save(); g.globalAlpha *= sl.a; MK.chip(g, 'PAINTED OUT', 1420, 640, { px: 48, color: '#4FA866' }); g.restore(); }
          const tg = MKB.slide(t, T.free, 0.4, 100); if (tg.on) MKB.tag(g, 960, 880 + tg.d, 0.95, '$0', 'fixed in code', { a: tg.a, rot: -2 });
        } },
      { at: T.cloud, name: 'a frozen cloud made to drift: the cloud bank behind the tower, before and after (picture only), its measured drift', in: 'cut',
        clips: [{ name: 'b_cloud_before_v', rect: [330, 110, 520, 638], srcIn: 0.0, audio: false }, { name: 'b_cloud_after_v', rect: [1070, 110, 520, 638], srcIn: 0.0, audio: false, from: T.madeD - T.cloud }],
        draw(c) {
          MKB.bg(c, BG2); const g = c.g;
          MKB.monitor(c, c.shot.clips[0], 'b_bank_before'); MK.chip(g, 'FROZEN · 0 px a second', 590, 840, { px: 48, color: '#5B616C' });
          if (c.t >= T.madeD) { MKB.monitor(c, c.shot.clips[1], 'b_bank_after'); MK.chip(g, 'DRIFTING · +4 px a second', 1330, 840, { px: 48, color: '#4FA866' });   // the cloud bank's drift, tracked (edit/film_v15.md); on "made to drift"
            MKB.text(g, '→', 960, 430, { px: 110, weight: 900, color: '#FFFFFF', outline: true }); }
        } },
      { at: T.grade, name: 'the grade: the same crop of her seal three times, one look each (Orison White, Bell Iron, Illuminated Vellum); on "code" each look\'s --look flag', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t; const PW = 540, PH = Math.round(540 * 432 / 496), PY = 120;
          LOOKS.forEach(([im, nm, flag], i) => { const x = 110 + i * (PW + 40), cx = x + PW / 2;
            const p = MKB.slide(t, [T.grade + 0.1, T.three, T.looksW][i], 0.4, 50); if (!p.on) return;
            MKB.photo(g, im, x, PY + p.d, PW, PH, { border: 10, a: p.a, crop: [250 / 992, 0, 496 / 992, 1] });   // the same crop (the seal) in each look
            nm.forEach((ln, j) => MKB.text(g, ln, cx, PY + PH + 70 + j * 62 + p.d, { px: 56, weight: 900, color: '#FFFFFF', outline: true, a: p.a }));
            const f = MKB.slide(t, T.codeW + i * 0.15, 0.35, 30); if (!f.on) return;
            g.save(); g.globalAlpha *= f.a; MKB.rr(g, cx - 230, 812 + f.d, 460, 86, 14); MKB.ink(g, '#1F232B', 3.4);
            MKB.text(g, flag, cx, 857 + f.d, { px: 48, weight: 700, color: '#F2C37A', font: "'DejaVu Sans Mono', monospace" }); g.restore(); });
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
      { at: T.asked, name: 'the author asks for effects made locally (a note on their chair); the 25 of cut v9 drop in as their waveforms; Stable Audio, $0', in: { type: 'slide', dir: 'up' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MK.chair(g, 200, 1012, 0.5, { note: seg(t, T.asked + 0.8, T.asked + 1.2) });   // the ask is the author's: their note lands on their chair
          SFX.forEach((s, i) => { const k = seg(t, T.effects + i * 0.07, T.effects + 0.3 + i * 0.07, 'outCubic'); if (k <= 0) return;
            const x = 390 + (i % 5) * 296, y = 210 + Math.floor(i / 5) * 150 - (1 - k) * 60;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 280, 130, 12); MKB.ink(g, '#14171C', 3); MKB.wave(g, 'b_wf_' + s, x + 10, y + 10, 260, 110); g.restore(); });
          const sa = MKB.slide(t, T.stable - 0.05, 0.4, -40); if (sa.on) { g.save(); g.globalAlpha *= sa.a; MK.chip(g, 'STABLE AUDIO · $0', 1122, 128 + sa.d, { px: 52, color: '#3A8594' }); g.restore(); }
        } },
      { at: T.made, name: '25, each checked by the ear model (22 pass, 3 fail); the bell landing lit: what was asked for (its prompt) and what the ear model heard it as', in: 'cut', push: { from: 1.0, to: 1.02, x: 1200, y: 480 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const FAIL = ['crows_burst', 'bell_ram_clang', 'applause_gloved_vast'], LIT = 'bell_landing_big';
          const lk = seg(t, T.made + 0.4, T.made + 0.7);
          SFX.forEach((sn, i) => { const x = 120 + (i % 5) * 160, y = 200 + Math.floor(i / 5) * 124, lit = sn === LIT;
            MKB.rr(g, x, y, 150, 100, 10); MKB.ink(g, '#14171C', 3); if (lit && lk > 0) { g.save(); g.globalAlpha *= lk; MKB.rr(g, x - 7, y - 7, 164, 114, 13); g.lineWidth = 8; g.strokeStyle = '#EC9547'; g.stroke(); g.restore(); }
            MKB.wave(g, 'b_wf_' + sn, x + 6, y + 8, 138, 84);
            const k = seg(t, T.checked + i * 0.02, T.checked + 0.25 + i * 0.02); if (k > 0) MKB.icon(g, FAIL.includes(sn) ? 'cross' : 'check', x + 138, y + 10, 0.5 * k); });
          MKB.text(g, '25', 515, 930, { px: 150, weight: 900, color: '#FFFFFF', outline: true, a: 1 - seg(t, T.checked, T.checked + 0.25) });
          const ok = seg(t, T.checked + 0.65, T.checked + 0.9); if (ok > 0) { g.save(); g.globalAlpha *= ok; MK.chip(g, '22 PASS · 3 FAIL', 515, 900, { px: 60, color: '#5B616C' }); g.restore(); }
          // what was asked for: the prompt, on a paper card (orange-edged, like the lit tile)
          const ak = MKB.slide(t, T.made + 0.5, 0.4, 50); if (ak.on) { g.save(); g.globalAlpha *= ak.a; const ax = 960, ay = 130 + ak.d, aw = 870, lines = MKB.wrap(g, ASKED, aw - 80, 48, 700), ah = 140 + lines.length * 62;
            MKB.rr(g, ax, ay, aw, ah, 18); MKB.ink(g, '#FFF6E6', 4.6); MKB.rr(g, ax, ay, aw, ah, 18); g.lineWidth = 5; g.strokeStyle = '#EC9547'; g.stroke();
            MKB.text(g, 'ASKED FOR', ax + 40, ay + 56, { px: 48, weight: 900, color: '#8A6A3C', align: 'left' });
            lines.forEach((ln, j) => MKB.text(g, ln, ax + 40, ay + 124 + j * 62, { px: 48, weight: 700, color: '#2D3340', align: 'left' })); g.restore(); }
          // what it was heard as: the ear model's own words, lit, in the terminal
          const ek = seg(t, T.earW - 0.1, T.earW + 0.15);
          if (ek > 0) MK.term(g, 960, 560, 870, 340, { k: ek, title: 'the ear model', px: 48, typed: (t - T.earW - 0.05) * 95, lines: [{ text: 'heard as:', color: '#9AA3B2' }, { text: 'a colossal weight landing', lit: true }, { text: '98 %  ·  pass', color: '#7CE38B' }] });
        } },
      { at: T.songW, name: 'the song and the string theme: silent sleeves, NOT CLEARED; the mix goes quiet', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          const a = MKB.slide(t, T.songW, 0.45, 80), b = MKB.slide(t, T.string, 0.45, 80);
          g.save(); g.globalAlpha *= a.a; MKB.sleeve(g, 520, 470 + a.d, 1.0, { label: 'THE SONG', rot: -0.04 }); g.restore();
          if (b.on) { g.save(); g.globalAlpha *= b.a; MKB.sleeve(g, 1300, 470 + b.d, 1.0, { label: 'STRING THEME', rot: 0.04, color: '#D7E3E8', disc: '#3A8594' }); g.restore(); }
          STAGE.stamp(c, 960, 880, T.cleared + 0.1, 'NOT CLEARED', { size: 90, rot: -0.06 });
        } },
      { at: T.toy, name: 'the cut so far runs into the toy wide (picture only); a cursor rises from the author\'s chair and pauses it: 5:15 of a planned 6:40',
        clips: [{ name: 'b_sofar_v', rect: [160, 80, 1500, 653], srcIn: 312.4, audio: false, to: T.paused - T.toy + 0.1 }],
        draw(c) {
          MKB.bg(c, DARK); const g = c.g, t = c.t; const MX = 160 + 750, MY = 80 + 326;   // the monitor's middle
          MKB.monitor(c, c.shot.clips[0], t > T.paused ? 'b_sofar' : 'b_v32end');
          MKB.progress(g, 160, 790, 1300, 315.2 / 400, { left: '5:15', right: '6:40', leftColor: '#FFFFFF' });
          // the author's chair, bottom right, in a warm pool of light (it reads against the dark room): the pause is theirs
          const glow = g.createRadialGradient(1755, 880, 20, 1755, 880, 300); glow.addColorStop(0, 'rgba(255,224,138,0.34)'); glow.addColorStop(1, 'rgba(255,224,138,0)'); g.fillStyle = glow; g.fillRect(1440, 560, 480, 520);
          const CH = MK.chair(g, 1755, 1022, 0.45, {});
          const st = FILM.pop(t, T.paused + 0.1, 0.3); if (st.on) GFX.at(g, MX, MY, st, q => MKB.icon(q, 'pause', 0, 0, 1.4));
          MK.cursorTap(g, MX + 50, MY + 50, t, T.paused, { lead: 0.9, hold: T.later - T.paused - 0.4, dx: CH.back[0] - MX - 50, dy: CH.back[1] - MY - 50, s: 1.2, color: '#FFE08A' });
        } },
      { at: T.later, name: 'the studio: on "later" the author\'s note lands on their chair; the reel goes into its can, the lid on, the can up onto the shelf (CUT 32 · 5:15); you look up at it', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 700, y: 100 },
        draw(c) {
          const g = c.g, t = c.t, up = seg(t, T.waits + 0.4, T.waits + 1.0, 'inOutCubic'), landed = up >= 1, CS = 0.42, SW = 730;
          const A = MK.studio(c, { shelf: { w: SW }, book: true, desk: true, chair: { note: seg(t, T.laterW, T.laterW + 0.4) }, shelfCan: landed ? { s: CS } : false });
          const lid = seg(t, T.waits + 0.05, T.waits + 0.4, 'inQuad'), drop = seg(t, T.later + 0.2, T.later + 0.9, 'outCubic');
          const cs = lerp(0.75, CS, up), cx = lerp(620, A.shelf.x + A.shelf.w - 18 - 268 * CS, up), base = lerp(A.desk.y, A.shelf.y, up) - Math.sin(up * Math.PI) * 120;
          if (!landed) MK.filmCan(g, cx, base, cs, { base: true, reel: 1, lid, label: lid > 0.9 ? undefined : null });
          if (lid < 0.05) { g.save(); g.translate(620, lerp(260, A.desk.y - 120, drop)); g.scale(0.75, 0.75 * lerp(1, 0.3, drop)); g.beginPath(); g.arc(0, 0, 170, 0, 7); MKB.ink(g, '#2D3340', 4.6);
            for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + t; g.beginPath(); g.arc(Math.cos(a) * 95, Math.sin(a) * 95, 36, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); } g.beginPath(); g.arc(0, 0, 26, 0, 7); g.fillStyle = '#B8BEC6'; g.fill(); g.restore(); }
          const lb = MKB.slide(t, T.thirty, 0.35, 30); if (lb.on) { g.save(); g.globalAlpha *= lb.a; MK.chip(g, 'CUT 32 · 5:15', A.shelf.x + A.shelf.w - 18 - 268 * CS, 372 + lb.d, { px: 56, color: '#5B616C' }); g.restore(); }   // the can's label, enlarged
          MKB.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: 'hands_clasped', expr: up > 0.5 ? 'hopeful' : 'polite', look: up > 0 ? [1, -0.7] : [1, 0.2], turn: 0.45 });
        } },
      { at: T.copy, name: 'Copy this: the stray man painted out again, small: the take as it came, and edited for nothing', in: 'cut',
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
