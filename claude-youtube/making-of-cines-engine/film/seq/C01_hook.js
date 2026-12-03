/* C01 · THE HOOK ("Two films, one film-maker, and Claude." to "how to build your own.")
   The studio wall: the title lifts away and the two films drop in as posters; you look up at them, point, and the laptop on the desk
   wakes (Claude Code). Osita's two stories as pages (the screenplay's title page, re-set big; the D-Word treatment's logline).
   A desk of Claude's real working files lands word by word: take 5's prompt, take 10's fix script, the mix, a contact sheet.
   Each film's numbers roll up beside its poster; the council take plays (picture only) and a pause settles over it; the
   D-Word's last hold plays. The twist: the film on the laptop turns into what Claude gets, a grid of stills and a flat
   waveform; eyes, ears and a handbook drop onto the desk; the camera pulls back out of the window of the building with six
   doors (chapter 3). Numbers: research/01 §0, §5 "Costs in total" (36 takes, 489 s, $102.45 on fal, about 267 credits quoted);
   research/02 §8 (14 takes, 174.26 credits, 8:44). */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('Two films'));
  const { seg, clamp, lerp } = FILM;
  MK.add({
    a_poster_woh: 'out/media/a/c01_poster_woh.jpg', a_poster_dw: 'out/media/a/c01_poster_dw.jpg', a_sheet: 'out/media/a/c01_dw_sheet.jpg',
    a_council_a: 'out/media/a/c01_council_a.jpg', a_council: 'out/media/a/c01_council.jpg', a_stan_typing: 'out/media/a/c01_stan_typing.jpg', a_dw_058: 'out/media/a/c01_dw_058.jpg',
  });
  MK.addClips({ a_dw_final: { src: '../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4' }, a_woh_q05: { src: '../../ai-film/the-weight-of-heaven/out/takes/Q05_t1.mp4' } });
  // the D-Word's sound at 0:56-1:00 (Stan's first line), 160 peaks: made by tools/media/a.sh (out/media/a/c01_wave.txt)
  const WAVE = [0.061,0.063,0.068,0.068,0.055,0.077,0.057,0.064,0.06,0.046,0.322,0.569,0.545,0.459,0.402,0.39,0.447,0.767,0.79,0.663,0.295,0.067,0.134,0.46,0.399,0.104,0.072,0.037,0.029,0.029,0.089,0.181,0.206,0.301,0.478,0.431,0.285,0.059,0.062,0.053,0.13,0.206,0.04,0.032,0.055,0.076,0.245,0.242,0.247,0.244,0.103,0.031,0.404,0.526,0.418,0.333,0.343,0.363,0.337,0.328,0.312,0.309,0.248,0.227,0.159,0.104,0.091,0.041,0.035,0.033,0.025,0.032,0.034,0.027,0.034,0.044,0.031,0.057,0.238,0.295,0.32,0.276,0.255,0.225,0.285,0.287,0.206,0.102,0.086,0.094,0.331,0.518,0.654,0.714,0.6,0.546,0.485,0.263,0.099,0.05,0.046,0.033,0.025,0.086,0.067,0.038,0.04,0.082,0.111,0.111,0.192,0.452,0.432,0.376,0.276,0.2,0.08,0.069,0.035,0.054,0.059,0.331,0.26,0.283,0.272,0.274,0.407,0.436,0.355,0.36,0.276,0.103,0.074,0.186,0.214,0.258,0.218,0.23,0.226,0.156,0.088,0.028,0.229,0.296,0.244,0.179,0.075,0.057,0.035,0.028,0.053,0.036,0.052,0.05,0.069,0.059,0.067,0.089,0.099,0.087];
  const T = {
    two: W('Two films'), films: W('films'), maker: W('one film-maker'), claude: W('and Claude'),
    osita: W('Osita Miles'), both: W('both stories'),
    wrote: W('Claude wrote the prompts'), prompts: W('prompts'), tools: W('tools'), cleaning: W('cleaning'), mixing: W('mixing'), checking: W('checking'),
    first: W('The first is live action'), live: W('live action'), six: W('six days'),
    some: W('Some scenes work'), hold: W('on hold'), holdEnd: Wend('on hold'),
    second: W('The second is a cartoon'), cartoon: W('cartoon comedy'), hours: W('twenty-nine hours'),
    finished: W("It's finished"), twist: W("Here's the twist"),
    cant: W("Claude can't watch"), song: W('hear a song'), way: W('the way you do'),
    gave: W('So we gave it'), eyes: W('eyes'), ears: W('ears'), handbook: W('handbook'),
    how: W("Here's how all three"), own: W('build your own'),
    end: FILM.W('First the engine'),
  };
  const FS = "'Nunito', 'Inter', sans-serif", COURIER = "'Courier 10 Pitch', 'FreeMono', 'Liberation Mono', monospace";
  // the wall of posters (shot 1, and the two numbers shots framed on one of them)
  const P_WOH = { x: 80, y: 100, w: 680, h: 383 }, P_DW = { x: 860, y: 100, w: 680, h: 383 };
  const posterDrop = (t, t0) => { const u = seg(t, t0, t0 + 0.5); return u < 0.75 ? -(1 - Math.pow(u / 0.75, 2)) * 700 : Math.sin((u - 0.75) / 0.25 * Math.PI) * -12; };
  // a top-down desk of real working files (shot 3)
  function woodTop(c) {
    const cv = c.cache('mka_woodtop', (g) => { g.fillStyle = '#C98A55'; g.fillRect(0, 0, 1920, 1080); g.strokeStyle = 'rgba(120,70,30,0.22)'; g.lineWidth = 4;
      for (let i = 0; i < 26; i++) { const y = 20 + i * 42; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 1920; x += 80) g.lineTo(x, y + 6 * Math.sin(x * 0.004 + i * 1.7)); g.stroke(); }
      g.strokeStyle = 'rgba(90,50,20,0.35)'; g.lineWidth = 5; for (const y of [270, 540, 810]) { g.beginPath(); g.moveTo(0, y); g.lineTo(1920, y); g.stroke(); } });
    c.g.drawImage(cv, 0, 0);
  }
  const land = (t, t0) => { const u = seg(t, t0, t0 + 0.38); return { k: u, dy: (1 - MKA.eo(u)) * -90, s: 1.08 - 0.08 * MKA.eo(u), a: clamp(u * 3, 0, 1) }; };
  function placed(g, L, cx, cy, rot, fn) { if (L.k <= 0) return; g.save(); g.globalAlpha *= L.a; g.translate(cx, cy + L.dy); g.rotate(rot); g.scale(L.s, L.s); g.translate(-cx, -cy); fn(); g.restore(); }
  // a mix's lanes, drawn as in the D-Word's final mix: the dialogue bus, the music bus ducked under the speech, the stings
  function mixLanes(g, x, y, w, h, t, k) {
    MKA.card(g, x, y, w, h, { title: 'THE MIX', color: '#6E5893' }, (gg, bx, by, bw, bh) => {
      const lanes = [['dialogue', '#4E8FCF'], ['music', '#E89A3A'], ['stings', '#D9443B']], lh = (bh - 20) / 3;
      lanes.forEach(([nm, col], i) => { const ly = by + 10 + i * lh; MKA.text(gg, nm, bx + 30, ly + lh / 2, { px: 46, w: 900, color: col });
        const x0 = bx + 260, x1 = bx + bw - 30; gg.fillStyle = '#F1EDE6'; gg.fillRect(x0, ly + 12, x1 - x0, lh - 24);
        const R = FILM.rng('mixlane' + i); let xx = x0 + 10;
        while (xx < x1 - 30) { const ww = i === 1 ? x1 - x0 - 20 : 40 + R() * 120; if (i === 1) { gg.fillStyle = col; gg.globalAlpha = 0.5; gg.fillRect(xx, ly + 22, ww, lh - 44); gg.globalAlpha = 1;
            gg.beginPath(); for (let q = 0; q <= 60; q++) { const px = xx + ww * q / 60, duck = Math.sin(q * 0.55) > 0.1 ? 0.75 : 0.25; q ? gg.lineTo(px, ly + 18 + (lh - 36) * duck) : gg.moveTo(px, ly + 18 + (lh - 36) * duck); } gg.lineWidth = 5; gg.strokeStyle = INKc; gg.stroke(); break; }
          if (i === 2 && R() < 0.55) { xx += 90 + R() * 120; continue; } gg.fillStyle = col; MKA.rr(gg, xx, ly + 20, Math.min(ww, x1 - 10 - xx), lh - 40, 8); gg.fill(); xx += ww + 24 + R() * 40; }
      });
      const px = bx + 260 + (bw - 290) * ((t * 0.12) % 1); gg.fillStyle = '#1c1c1c'; gg.fillRect(px - 2, by + 6, 5, bh - 12);
    });
  }
  const INKc = '#1c1c1c';
  // the counters beside a poster
  function counters(g, t, x, y0, gap, list) { list.forEach((cn, i) => MKA.counter(g, x, y0 + i * gap, Object.assign({ k: seg(t, cn.t0, cn.t0 + 0.9), px: 96, numW: cn.numW }, cn))); }
  const LAP = { cx: 1130, deskY: 860, sw: 960 };   // the big laptop of the twist (its screen: x 650, y 243.6, 960 x 540)
  const LAP_RECT = [650, 244, 960, 540];
  function bigDesk(c, o) {
    const g = c.g; MKA.studio(c);
    c.fig('hero', Object.assign({ x: 330, y: 1062, s: 0.9, face: 1, pose: 'stand', expr: 'happy', turn: 0.55, look: [1, 0.05] }, o.hero || {}));
    MKA.desk(g, 520, LAP.deskY, 1240, 1080 + 60);
    return MKA.laptop(g, LAP.cx, LAP.deskY, LAP.sw, { content: o.screen });
  }

  FILM.seq({
    id: 'C01', title: 'The hook', chapter: 'The hook', from: T.two,
    sound(S) {
      S.cue('whoosh', T.two, { x: 960 });
      S.cue('card_land_2', T.two + 0.45, { x: 410 }); S.cue('card_land_3', T.films + 0.6, { x: 1120 });
      S.cue('toggle_on', T.claude + 0.1, { x: 1680 });
      S.cue('page_flip', T.osita - 0.05, { x: 520 }); S.cue('page_flip', T.both, { x: 1400 });
      S.cue('card_land_1', T.prompts - 0.05, { x: 500 }); S.cue('card_land_2', T.tools - 0.05, { x: 1420 }); S.cue('card_land_3', T.mixing - 0.05, { x: 500 }); S.cue('ding', T.checking + 0.3, { x: 1400 });
      S.cue('click', T.holdEnd - 0.1, { x: 960 });
      S.cue('glitch', T.cant + 0.1, { x: 1130 });
      S.cue('thud', T.eyes + 0.1, { x: 660 }); S.cue('thud', T.ears + 0.1, { x: 1010 }); S.cue('thud', T.handbook + 0.1, { x: 1250 });
      S.cue('whoosh_2', T.how, { x: 960 });
    },
    shots: [
      { at: T.two, name: 'the studio wall: the title lifts, the two films drop in as posters, you point at them, Claude\'s laptop wakes', in: { type: 'cut' }, push: { from: 1.03, to: 1.06, x: 960, y: 420 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.title(c, -10, 1 - seg(t, T.two, T.two + 0.4));
          MKA.poster(g, 'a_poster_woh', P_WOH.x, P_WOH.y, P_WOH.w, P_WOH.h, { title: 'THE WEIGHT OF HEAVEN', titlePx: 48, dy: posterDrop(t, T.two + 0.05), a: t < T.two + 0.05 ? 0 : 1 });
          MKA.poster(g, 'a_poster_dw', P_DW.x, P_DW.y, P_DW.w, P_DW.h, { title: 'THE D-WORD', titlePx: 48, dy: posterDrop(t, T.films + 0.2), a: t < T.films + 0.2 ? 0 : 1 });
          // you, under the posters: look up as they land, point to them on "one film-maker", turn to the laptop on "and Claude"
          const atLap = t > T.claude, pt = t > T.maker - 0.1 && !atLap;
          c.fig('hero', { x: 1470, y: 1012, s: 0.56, face: atLap ? 1 : -1, pose: pt ? 'point' : (atLap ? 'explain' : 'stand'), expr: 'happy',
            turn: atLap ? 0.5 : 0.35, look: atLap ? [1, 0.25] : [1, -0.75], dip: atLap ? 0 : 0.05, blinks: [T.two + 0.7, T.maker + 0.9], nod: FILM.nod(t, [T.claude + 0.3]) * 0.3 });
          MKA.desk(g, 1590, 780, 280, 992);
          const lit = seg(t, T.claude + 0.05, T.claude + 0.4);
          MKA.laptop(g, 1730, 780, 230, { content: (gg, r) => { if (lit > 0) { gg.save(); gg.globalAlpha *= lit; MKA.miniTerm(gg, r, t); gg.restore(); } } });
          if (lit > 0) { g.save(); g.globalAlpha *= lit; MK.chip(g, 'Claude Code', 1660, 512 - 20 * (1 - lit), { px: 48, color: MKA.C.DARK }); g.restore(); }
        } },
      { at: T.osita, name: 'Osita\'s two stories: the screenplay\'s title page, then the D-Word treatment', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#BFD9D6' });
          // the title page, re-set at screen size: the page's own words, layout and typeface family
          const dx = MKA.slide(t, T.osita - 0.1, -900, 0.5);
          g.save(); g.translate(dx, 0); g.translate(560, 540); g.rotate(-0.025); g.translate(-560, -540);
          MKA.shadow(g, 160, 70, 800, 980, 6, 0.22); MKA.rr(g, 160, 70, 800, 980, 6); MKA.fs(g, '#FFFFFF', 4.6);
          const hl = seg(t, T.osita + 0.35, T.osita + 0.8);
          if (hl > 0) { g.fillStyle = 'rgba(255,214,90,0.75)'; g.fillRect(560 - 230, 560 - 40, 460 * hl, 80); }
          const txt = (s, y, px) => { g.font = `700 ${px}px ${COURIER}`; g.fillStyle = '#1c1c1c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 560, y); };
          txt('THE WEIGHT OF HEAVEN', 340, 58); txt('Written by', 470, 50); txt('Osita Miles', 560, 64);
          g.font = `700 38px ${COURIER}`; g.textAlign = 'right'; g.fillText('Third Draft', 900, 940); g.fillText('24 November 2026', 900, 990);
          g.restore();
          // the treatment's logline, beside it
          const dx2 = MKA.slide(t, T.both - 0.1, 1000, 0.5);
          g.save(); g.translate(dx2, 0);
          MKA.card(g, 1040, 110, 780, 900, { title: 'THE D-WORD', color: '#B23A30', rot: 0.02 }, (gg, x, y, w) => {
            MKA.text(gg, "the author's treatment", x + 36, y + 56, { px: 46, w: 800, color: '#B23A30' });
            MKA.text(gg, 'Logline.', x + 36, y + 136, { px: 46, w: 900 });
            const words = 'When an unprecedented interruption in human mortality brings Hell\'s corporate operations to a standstill, a perpetually disgruntled employee attempts to enjoy his newfound freedom, only to discover that everyone around him has a life beyond work except him.'.split(' ');
            gg.font = `700 46px ${FS}`; let line = '', ly = y + 200; const out = [];
            for (const wd of words) { const tr = line ? line + ' ' + wd : wd; if (gg.measureText(tr).width > w - 80) { out.push(line); line = wd; } else line = tr; } out.push(line);
            out.forEach((ln, i) => MKA.text(gg, ln, x + 36, ly + i * 62, { px: 46, w: 700, color: '#2D3340' }));
          });
          g.restore();
        } },
      { at: T.wrote, name: 'a desk of Claude\'s real working files lands: take 5\'s prompt, take 10\'s fix script, the mix, a contact sheet', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; woodTop(c);
          placed(g, land(t, T.prompts - 0.12), 500, 300, -0.03, () => MKA.card(g, 80, 50, 840, 500, { title: 'AUTEUR VIDEO PROMPT' }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 6, w, [{ text: 'THE D-WORD — TAKE 5 · WHAT\'S FUNNY?', px: 42, color: '#B23A30' }, 'SCENE INTENT', 'GLOBAL LOCKS', 'COLOUR KEY', 'VOICE DNA', 'CUT-BY-CUT BREAKDOWN'], { rh: 66, px: 46 }); }));
          const litFn = t > T.cleaning - 0.1 ? 0 : -1;
          placed(g, land(t, T.tools - 0.12), 1420, 300, 0.025, () => MKA.code(g, 990, 90, 860, 430, { title: 'fix_k10.py', px: 34, lines: [
            { text: 'import cv2', color: '#9AA6B8' }, { text: 'def harmonic_fill(img, mask):', lit: litFn === 0 }, 'def fix_clock_inbox(g, R, i):', 'def fix_word(g, tpl, box, ...):', 'def run_cel(inp, outp):'] }));
          placed(g, land(t, T.mixing - 0.12), 500, 790, 0.02, () => mixLanes(g, 90, 600, 840, 400, t));
          const sk = land(t, T.checking - 0.12);
          placed(g, sk, 1410, 790, -0.02, () => { const r = MKA.sheet(g, 1030, 640, 760, {}); for (let i = 0; i < 12; i++) MKA.tick(g, r.x + (i % 4 + 0.78) * r.w / 4, r.y + (Math.floor(i / 4) + 0.3) * r.h / 3, 0.8, seg(t, T.checking + 0.15 + i * 0.07, T.checking + 0.35 + i * 0.07)); });
        } },
      { at: T.first, name: 'The Weight of Heaven\'s numbers roll up beside its poster', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 600, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.poster(g, 'a_poster_woh', 90, 230, 760, 428, { title: 'THE WEIGHT OF HEAVEN', titlePx: 50 });
          counters(g, t, 950, 230, 180, [
            { t0: T.live + 0.1, value: 36, label: 'takes', px: 112 },
            { t0: T.live + 0.6, value: 489, fmt: v => Math.round(v) + ' s', label: 'of video', px: 112 },
            { t0: T.live + 1.1, value: 102, fmt: v => '$' + Math.round(v), label: 'on fal', px: 112 },
            { t0: T.live + 1.6, value: 267, label: 'Higgsfield credits', px: 112, sub: 'quoted' },
          ]);
        } },
      { at: T.some, name: 'the council take plays (picture only); on "hold" a pause settles over it', in: { type: 'cut' }, clips: [{ name: 'a_woh_q05', rect: [270, 170, 1380, 600], srcIn: 6.2, audio: false, to: T.hold - T.some }],
        draw(c) {
          const t = c.t, g = c.g, cl = c.shot.clips[0]; MKA.studio(c); MK.clipFrame(c, cl, {});
          const playing = t < T.hold; c.screen(); g.save(); g.beginPath(); g.rect(270, 170, 1380, 600); g.clip();
          MK.drawImg(g, MK.img[playing ? 'a_council_a' : 'a_council'], 270, 170, 1380, 600, 'cover');
          if (!playing) { g.fillStyle = `rgba(16,18,24,${0.4 * seg(t, T.hold, T.hold + 0.4)})`; g.fillRect(270, 170, 1380, 600); }
          g.restore(); MKA.pause(g, 960, 470, 1, seg(t, T.hold + 0.05, T.hold + 0.45));
          MK.chip(g, 'THE WEIGHT OF HEAVEN', 960, 870, { px: 48, color: MKA.C.TEAL });
        } },
      { at: T.second, name: 'The D-Word\'s numbers roll up beside its poster', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 1320, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.poster(g, 'a_poster_dw', 1070, 230, 760, 428, { title: 'THE D-WORD', titlePx: 50 });
          counters(g, t, 80, 260, 210, [
            { t0: T.cartoon + 0.1, value: 14, label: 'takes in CapCut', px: 112, sub: 'on free credits' },
            { t0: T.cartoon + 0.7, value: 174, label: 'Higgsfield credits', px: 112 },
            { t0: T.cartoon + 1.3, value: 524, fmt: v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0'), label: 'running time', px: 112 },
          ]);
        } },
      { at: T.finished, name: '"It\'s finished": the D-Word\'s last hold, Stan typing (picture only)', in: { type: 'cut' }, clips: [{ name: 'a_dw_final', rect: [240, 90, 1440, 810], srcIn: 446.0, audio: false }],
        draw(c) { MKA.studio(c); MKA.clipStill(c, c.shot.clips[0], 'a_stan_typing', { bezel: 'monitor' }); MK.chip(c.g, 'THE D-WORD', 960, 970, { px: 48, color: '#B23A30' }); } },
      { at: T.twist, name: 'the twist: the film plays on the laptop, you watch it', in: { type: 'cut' }, clips: [{ name: 'a_dw_final', rect: LAP_RECT, srcIn: 57.4, audio: false }],
        draw(c) { bigDesk(c, { screen: (gg, r) => MK.drawImg(gg, MK.img.a_dw_058, r.x, r.y, r.w, r.h, 'cover'), hero: { blinks: [T.twist + 0.9] } }); } },
      { at: T.cant, name: 'what Claude gets: the film turns into a grid of stills and a flat waveform', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 1130, y: 500 },
        draw(c) {
          const t = c.t;
          bigDesk(c, { hero: { expr: t > T.way ? 'happy' : 'neutral', look: [1, 0.05], nod: FILM.nod(t, [T.way + 0.2]) * 0.4 }, screen: (gg, r) => {
            const k = seg(t, T.cant + 0.1, T.cant + 0.9);
            if (k < 1) MK.drawImg(gg, MK.img.a_dw_058, r.x, r.y, r.w, r.h, 'cover');
            gg.fillStyle = `rgba(17,20,26,${k})`; gg.fillRect(r.x, r.y, r.w, r.h);
            MKA.sheet(gg, r.x, r.y, r.w, { tiles: 12 * k, bare: true });
            const wv = seg(t, T.song - 0.1, T.song + 0.5);
            if (wv > 0) { gg.save(); gg.beginPath(); gg.rect(r.x, r.y, r.w * wv, r.h); gg.clip(); MKA.wave(gg, r.x + 30, r.y + r.h - 62, r.w - 60, 80, { data: WAVE, color: '#8D97A8' }); gg.restore(); }
          } });
        } },
      { at: T.gave, name: 'eyes, ears and a handbook drop onto the desk', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 900, y: 620 },
        draw(c) {
          const t = c.t, g = c.g, f = t0 => seg(t, t0, t0 + 0.5);
          const lookX = t > T.handbook ? 0.9 : t > T.ears ? 0.6 : 0.3;
          MKA.deskScene(c, { sheet: f(T.eyes - 0.3), phones: f(T.ears - 0.3), book: f(T.handbook - 0.3),
            hero: { pose: t > T.handbook + 0.2 ? 'explain' : 'stand', expr: t > T.handbook ? 'proud' : 'happy', turn: 0.3 + lookX * 0.3, look: [1, 0.25], blinks: [T.ears + 0.6] } });
          const bk = seg(t, T.handbook + 0.15, T.handbook + 0.45);
          if (bk > 0) { g.save(); g.globalAlpha *= bk; MK.chip(g, 'cines-engine', MKA.DESK.book.x, 445 - 20 * (1 - bk), { px: 48, color: MKA.C.TEAL }); g.restore(); }
        } },
      { at: T.how, name: 'the camera pulls back: the desk sits in the window of a building with six doors', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g; const u = MKA.eio(seg(t, T.how + 0.1, T.how + 1.9));
          const z = lerp(2.17, 1.0, u) * (1 + 0.025 * seg(t, T.how + 1.9, T.end));
          c.camera({ x: lerp(959, 960, u), y: lerp(470, 540, u), zoom: z });
          MKA.sky(g); const s = 0.92, bx = (1920 - 1560 * s) / 2, by = 1040;
          MKA.building(g, bx, by, s, { window: (gg, r) => {
            const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k);
            MKA.deskScene(c, { sheet: 1, phones: 1, book: 1, hero: { expr: 'happy', turn: 0.5, look: [1, 0.2] } });
            gg.restore(); } });
        } },
    ],
  });
})();
