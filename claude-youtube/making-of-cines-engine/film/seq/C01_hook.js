/* C01 · THE HOOK ("Two films, one film-maker, and Claude." to "how to build your own.")
   The opening room (MKA.openingRoom, as C00's title left it): the title lifts and the two films drop in as posters; on "one
   film-maker" a light comes up on the author's empty chair (the author is never drawn) and you point to it; on "and Claude"
   the laptop wakes and you turn to it, surprised. Osita's two stories as title pages (the screenplay's, and the D-Word
   treatment's own header). A desk of Claude's real working files lands word by word: take 5's prompt, take 10's fix script,
   the D-Word's real mix lanes, a contact sheet. Each film's numbers roll up on a panel beside its poster; the council take
   plays (picture only) and a pause settles over it; the D-Word's last hold plays and a green tick lands beside it. The twist:
   the film on the laptop turns into what Claude gets, a grid of stills and a flat waveform; the camera pulls back from that
   laptop to the desk, where eyes, ears and a handbook drop in; then out of the window of the building with six doors.
   Numbers: research/01 §0, §5 "Costs in total" (36 takes, 489 s, $102.45 on fal, about 267 credits quoted); research/02 §8
   (14 takes, 174.26 credits, 8:44). */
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
  // the D-Word's real mix, 524.4 s (tools/media/a.sh: out/media/a/c01_mix.json): speech blocks on the dialogue bus, the music
  // as cut, the five stings where they were laid
  const MIX = {
    total: 524.4,
    dialogue: [[30,36.5],[38.5,39.8],[42,43.5],[45.5,46.2],[47.2,47.5],[48.2,51.5],[53,53.5],[56.2,59.5],[61,64.5],[65.5,66.5],[68,68.8],[75.8,76.2],[78.5,81.5],[85.5,88.2],[89,90],[92,93],[94.5,94.8],[96.5,98.5],[99.2,100.2],[101,103],[105,112.2],[113,113.2],[114,114.2],[116.5,120],[121,123.5],[125.5,130.5],[131.5,132.2],[133.2,136.8],[138.2,138.8],[139.8,140.2],[150,153.5],[154.2,155],[155.8,158],[159.8,164.8],[166.2,168.2],[169,170],[170.8,173.2],[175.8,179.8],[181.8,183],[184.8,187],[188,191.2],[192,192.8],[198,199],[201,201.2],[202.2,207],[207.8,208],[214.5,215],[216,219.2],[223,229],[232,232.2],[233.2,234.2],[235.2,235.5],[238.5,239],[242.8,243],[246,247.5],[248.2,249.5],[250.5,250.8],[251.5,252.8],[253.8,254.5],[256,257.2],[263.8,264.5],[265.2,266],[273.5,273.8],[274.8,277.5],[280.2,291],[300.2,302],[303,304],[305.2,305.5],[309.5,315.2],[318.8,319],[325,325.8],[326.5,328],[329.5,330.5],[332,333],[336,336.8],[339.5,339.8],[347,347.5],[350.5,357.2],[358,358.8],[360.5,363],[363.8,366],[373,373.8],[377,379.2],[380.5,381.8],[384.2,384.8],[389.2,390.5],[395.5,403],[404,406],[406.8,408.2],[412.8,416.8],[426.2,426.8],[428.5,429],[433.2,434.8],[436.2,437.5],[440.5,441],[446.2,447.8]],
    music: [[0,30],[266.3,390.5],[439,524.4]],
    stings: [[88.4,91.6],[119.5,121.1],[178.4,181.2],[208.8,211.8],[239.2,241.4]],
  };
  const T = {
    two: W('Two films'), films: W('films'), maker: W('one film-maker'), claude: W('and Claude'),
    osita: W('Osita Miles'), both: W('both stories'),
    wrote: W('Claude wrote the prompts'), wroteW: W('wrote the prompts'), built: W('built the tools'), cleaning: W('cleaning'), mixing: W('mixing'), checking: W('checking'),
    first: W('The first is live action'), live: W('live action'), six: W('six days'),
    some: W('Some scenes work'), hold: W('on hold'), holdEnd: Wend('on hold'),
    second: W('The second is a cartoon'), cartoon: W('cartoon comedy'), hours: W('twenty-nine hours'),
    finished: W("It's finished"), finW: W('finished'), twist: W("Here's the twist"),
    cant: W("Claude can't watch"), song: W('hear a song'), way: W('the way you do'),
    gave: W('So we gave it'), eyes: W('eyes'), ears: W('ears'), handbook: W('handbook'),
    how: W("Here's how all three"), own: W('build your own'),
    end: FILM.W('First the engine'),
  };
  const FS = "'Nunito', 'Inter', sans-serif", COURIER = "'Courier 10 Pitch', 'FreeMono', 'Liberation Mono', monospace";
  const { INK, PAPER, GREEN, TEAL } = MKA.C;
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
  // THE MIX: the D-Word's three lanes over its 8:44, from the real mix (MIX); the playhead sweeps once
  function mixLanes(g, x, y, w, h, t, t0) {
    MKA.card(g, x, y, w, h, { title: 'THE MIX', color: '#6E5893' }, (gg, bx, by, bw, bh) => {
      const lanes = [['dialogue', '#4E8FCF', MIX.dialogue], ['music', '#E89A3A', MIX.music], ['stings', '#D9443B', MIX.stings]], lh = (bh - 20) / 3;
      const x0 = bx + 250, x1 = bx + bw - 30, sx = v => x0 + (x1 - x0) * v / MIX.total;
      lanes.forEach(([nm, col, spans], i) => { const ly = by + 10 + i * lh; MKA.text(gg, nm, bx + 30, ly + lh / 2, { px: 48, w: 900, color: col });
        gg.fillStyle = '#F1EDE6'; gg.fillRect(x0, ly + 12, x1 - x0, lh - 24);
        gg.fillStyle = col; for (const [a, b] of spans) gg.fillRect(sx(a), ly + 20, Math.max(3, sx(b) - sx(a)), lh - 40);
      });
      const px = lerp(x0, x1, MKA.eio(seg(t, t0 + 0.3, t0 + 1.9))); gg.fillStyle = INK; gg.fillRect(px - 2, by + 6, 5, bh - 12);
    });
  }
  // the counters on a plain panel beside a poster (the panel keeps the wall's rail out from behind the numbers)
  function counterPanel(g, t, x, y, w, h, list, gap) {
    const a = seg(t, list[0].t0 - 0.2, list[0].t0); if (a <= 0) return;
    g.save(); g.globalAlpha *= a; MKA.shadow(g, x, y, w, h, 24, 0.16); MKA.rr(g, x, y, w, h, 24); MKA.fs(g, PAPER, 4.6); g.restore();
    list.forEach((cn, i) => MKA.counter(g, x + 50, y + gap * (i + 0.5) + (h - gap * list.length) / 2, Object.assign({ k: seg(t, cn.t0, cn.t0 + 0.5), px: 104 }, cn)));
  }
  // The twist is chapter 1's desk itself (MKA.deskScene), the camera close on its laptop so the 370 px screen fills LAP_RECT
  // (960 x 540 at 650, 244, where the clip plays); you stand in front of it at the left, drawn in frame space. "So we gave it" then
  // opens the same camera out to the whole desk, so the cut at 40.70 changes nothing.
  const LAP_RECT = [650, 244, 960, 540];
  function lapCam() {   // the camera that puts the desk laptop's screen on LAP_RECT (MK.laptop's geometry, from MKA.DESK)
    const D = MKA.DESK, sw = D.laptop.sw, sh = sw * 0.5625, b = Math.max(12, sw * 0.035), baseH = Math.max(18, sw * 0.05);
    const rx = D.laptop.cx - sw / 2, ry = D.y - baseH - (sh + 2 * b) + 4 + b, z = LAP_RECT[2] / sw;
    return { x: rx + (960 - LAP_RECT[0]) / z, y: ry + (540 - LAP_RECT[1]) / z, zoom: z };
  }
  const BIG_HERO = { x: 330, y: 1062, s: 0.9 };   // you, in front of the desk, in frame space
  function bigDesk(c, o) {
    const L = lapCam(); c.camera({ x: L.x, y: L.y, zoom: L.zoom });
    MKA.deskScene(c, { hero: false, screen: o.screen });
    c.reset(); c.fig('hero', Object.assign({ x: BIG_HERO.x, y: BIG_HERO.y, s: BIG_HERO.s, face: 1, pose: 'stand', expr: 'neutral', turn: 0.55, look: [1, 0.05] }, o.hero || {}));
  }
  // what Claude gets: the contact sheet's twelve tiles and a flat waveform (k: the film turning into them; wv: the wave). The
  // sheet's ground comes with the tiles, so the film is replaced tile by tile, never blacked out at once
  function whatClaudeGets(gg, r, k, wv) {
    if (k < 1) MK.drawImg(gg, MK.img.a_dw_058, r.x, r.y, r.w, r.h, 'cover');
    gg.fillStyle = `rgba(17,20,26,${k})`; gg.fillRect(r.x, r.y, r.w, r.h);
    MKA.sheet(gg, r.x, r.y, r.w, { tiles: 12 * k, bare: true, ground: k });
    if (wv > 0) { gg.save(); gg.beginPath(); gg.rect(r.x, r.y, r.w * wv, r.h); gg.clip(); MKA.wave(gg, r.x + r.w * 0.03, r.y + r.h * 0.885, r.w * 0.94, r.h * 0.15, { data: WAVE, color: '#8D97A8' }); gg.restore(); }
  }

  FILM.seq({
    id: 'C01', title: 'The hook', chapter: 'The hook', from: T.two,
    sound(S) {
      S.cue('whoosh', T.two, { x: 960 });
      S.cue('card_land_2', T.two + 0.45, { x: 510 }); S.cue('card_land_3', T.films + 0.6, { x: 1410 });
      S.cue('toggle_on', T.claude + 0.1, { x: 1550 });
      S.cue('page_flip', T.osita, { x: 560 }); S.cue('page_flip', T.both, { x: 1400 });
      S.cue('card_land_1', T.wroteW + 0.3, { x: 470 }); S.cue('card_land_2', T.built + 0.3, { x: 1390 }); S.cue('card_land_3', T.mixing + 0.3, { x: 500 }); S.cue('ding', T.checking + 0.3, { x: 1400 });
      S.cue('click', T.holdEnd - 0.1, { x: 960 });
      S.cue('ding', T.finished + 0.3, { x: 1640 });
      S.cue('glitch', T.cant + 0.1, { x: 1130 });
      S.cue('thud', T.eyes + 0.38, { x: 670 }); S.cue('thud', T.ears + 0.38, { x: 1100 }); S.cue('thud', T.handbook + 0.38, { x: 1345 });
      S.cue('whoosh_2', T.how, { x: 960 });
    },
    shots: [
      { at: T.two, name: 'the opening room: the title lifts, the two films drop in as posters, a light on the author\'s chair, Claude\'s laptop wakes', in: { type: 'cut' }, push: { from: 1.03, to: 1.0, x: 960, y: 480 },
        draw(c) {
          const t = c.t, g = c.g, L = MKA.OPEN;
          // you: look up at the posters as they land; on "one film-maker" turn and point to the chair; on "and Claude" the
          // laptop wakes and you turn to it, surprised
          const atLap = t > T.claude + 0.1, pt = t > T.maker && !atLap;
          MKA.openingRoom(c, { chairGlow: seg(t, T.maker, T.maker + 0.45), lap: seg(t, T.claude + 0.05, T.claude + 0.4),
            hero: { pose: pt ? 'point' : 'stand', expr: atLap ? (t > T.claude + 0.9 ? 'proud' : 'surprised') : 'neutral', turn: atLap ? 0.55 : pt ? 0.45 : 0.3,
              look: atLap ? [1, 0.05] : pt ? [1, 0.35] : [0.5, -0.9], blinks: [T.two + 0.8, T.maker + 1.0], nod: FILM.nod(t, [T.claude + 0.3]) * 0.3 } });
          MKA.title(c, -10, 1 - seg(t, T.two, T.two + 0.4));
          const P = L.posters;
          MKA.poster(g, 'a_poster_woh', P[0].x, P[0].y, P[0].w, P[0].h, { title: 'THE WEIGHT OF HEAVEN', titlePx: 48, dy: posterDrop(t, T.two + 0.05), a: t < T.two + 0.05 ? 0 : 1 });
          MKA.poster(g, 'a_poster_dw', P[1].x, P[1].y, P[1].w, P[1].h, { title: 'THE D-WORD', titlePx: 48, dy: posterDrop(t, T.films + 0.2), a: t < T.films + 0.2 ? 0 : 1 });
        } },
      { at: T.osita, name: 'Osita\'s two stories: the screenplay\'s title page, then the D-Word treatment\'s', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#BFD9D6' });
          // the title page, re-set at screen size: the page's own words, layout and typeface family; the name lit on the name
          const dx = MKA.slide(t, T.osita, -900, 0.5);
          g.save(); g.translate(dx, 0); g.translate(560, 540); g.rotate(-0.025); g.translate(-560, -540);
          MKA.shadow(g, 160, 100, 800, 860, 6, 0.22); MKA.rr(g, 160, 100, 800, 860, 6); MKA.fs(g, '#FFFFFF', 4.6);
          const hl = seg(t, T.osita, T.osita + 0.4);
          if (hl > 0) { g.fillStyle = 'rgba(255,214,90,0.75)'; g.fillRect(560 - 230, 560 - 40, 460 * hl, 80); }
          const txt = (s, y, px) => { g.font = `700 ${px}px ${COURIER}`; g.fillStyle = '#1c1c1c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 560, y); };
          txt('THE WEIGHT OF HEAVEN', 340, 58); txt('Written by', 470, 50); txt('Osita Miles', 560, 64);
          g.font = `700 48px ${COURIER}`; g.textAlign = 'right'; g.fillText('Third Draft', 920, 856); g.fillText('24 November 2026', 920, 910);
          g.restore();
          // the treatment, as its own title page: the title art, then its header's words ("THE D-WORD: EMPLOYEE OF ETERNITY —
          // the author's treatment"), the last lit on "both"
          const dx2 = MKA.slide(t, T.both, 1000, 0.5);
          g.save(); g.translate(dx2, 0); g.translate(1430, 540); g.rotate(0.02); g.translate(-1430, -540);
          MKA.shadow(g, 1040, 100, 780, 860, 6, 0.22); MKA.rr(g, 1040, 100, 780, 860, 6); MKA.fs(g, '#FFFFFF', 4.6);
          g.save(); g.beginPath(); g.rect(1080, 140, 700, 394); g.clip(); MK.drawImg(g, MK.img.a_poster_dw, 1080, 140, 700, 394, 'cover'); g.restore();
          g.beginPath(); g.rect(1080, 140, 700, 394); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
          MKA.text(g, 'THE D-WORD:', 1430, 600, { px: 64, w: 900, align: 'center' });
          MKA.text(g, 'EMPLOYEE OF ETERNITY', 1430, 680, { px: 56, w: 900, align: 'center', color: '#B23A30', maxW: 700 });
          const hl2 = seg(t, T.both, T.both + 0.4);
          if (hl2 > 0) { g.fillStyle = 'rgba(255,214,90,0.75)'; g.fillRect(1430 - 300, 800 - 40, 600 * hl2, 80); }
          MKA.text(g, "the author's treatment", 1430, 802, { px: 56, w: 800, align: 'center', color: '#2D3340' });
          g.restore();
        } },
      { at: T.wrote, name: 'a desk of Claude\'s real working files lands: take 5\'s prompt, take 10\'s fix script, the D-Word\'s mix, a contact sheet', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g; woodTop(c);
          placed(g, land(t, T.wroteW), 490, 325, -0.03, () => MKA.card(g, 100, 90, 780, 470, { title: 'AUTEUR VIDEO PROMPT' }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 6, w, [{ text: 'THE D-WORD — TAKE 5 · WHAT\'S FUNNY?', px: 42, color: '#B23A30' }, 'SCENE INTENT', 'GLOBAL LOCKS', 'COLOUR KEY', 'VOICE DNA'], { rh: 70, px: 48 }); }));
          // take 10's fix script, its real lines (ai-film/d-word/tools/fix_k10.py); the cleaning (the fill under the old words) lit on "cleaning"
          placed(g, land(t, T.built), 1370, 310, 0.025, () => MKA.code(g, 910, 100, 920, 420, { title: 'fix_k10.py', px: 34, lines: [
            { text: 'import cv2', color: '#9AA6B8' }, { text: 'def harmonic_fill(img, mask, iters=1500):', lit: t > T.cleaning, w: 800 }, 'def fix_clock_inbox(g, R, i):', 'def match(img, tpl, box, pad_x, pad_y):', 'def run_cel(inp, outp):'] }));
          placed(g, land(t, T.mixing), 520, 795, 0.02, () => mixLanes(g, 110, 610, 820, 380, t, T.mixing));
          const sk = land(t, T.checking);
          placed(g, sk, 1400, 790, -0.02, () => { const r = MKA.sheet(g, 1030, 640, 740, {}); for (let i = 0; i < 12; i++) MKA.tick(g, r.x + (i % 4 + 0.78) * r.w / 4, r.y + (Math.floor(i / 4) + 0.3) * r.h / 3, 0.8, seg(t, T.checking + 0.3 + i * 0.07, T.checking + 0.5 + i * 0.07)); });
        } },
      { at: T.first, name: 'The Weight of Heaven\'s numbers roll up on a panel beside its poster', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.poster(g, 'a_poster_woh', 150, 260, 700, 394, { title: 'THE WEIGHT OF HEAVEN', titlePx: 50 });
          const t0 = W('first') + 0.05;
          counterPanel(g, t, 910, 150, 880, 740, [
            { t0, value: 36, label: 'takes' },
            { t0: t0 + 0.4, value: 489, fmt: v => Math.round(v) + ' s', label: 'of video' },
            { t0: t0 + 0.8, value: 102, fmt: v => '$' + Math.round(v), label: 'on fal' },
            { t0: t0 + 1.2, value: 267, label: 'Higgsfield credits', sub: 'quoted' },
          ], 170);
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
      { at: T.second, name: 'The D-Word\'s numbers roll up on a panel beside its poster', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.poster(g, 'a_poster_dw', 1080, 260, 700, 394, { title: 'THE D-WORD', titlePx: 50 });
          const t0 = W('second') + 0.05;
          counterPanel(g, t, 130, 180, 880, 660, [
            { t0, value: 14, label: 'takes in CapCut', sub: 'on free credits' },
            { t0: t0 + 0.4, value: 174, label: 'Higgsfield credits' },
            { t0: t0 + 0.8, value: 524, fmt: v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0'), label: 'running time' },
          ], 200);
        } },
      { at: T.finished, name: '"It\'s finished": the D-Word\'s last hold, Stan typing (picture only); a green tick lands beside it', in: { type: 'cut' }, clips: [{ name: 'a_dw_final', rect: [120, 150, 1280, 720], srcIn: 446.0, audio: false }],
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); MKA.clipStill(c, c.shot.clips[0], 'a_stan_typing', { bezel: 'monitor' }); MK.chip(g, 'THE D-WORD', 760, 950, { px: 48, color: '#B23A30' });
          // the D-Word's answer to the pause: a tick, outside the picture (the video lands over the clip's rect)
          // it lands on "It's" and the tick draws in 0.2 s, so it holds whole (never a half-drawn V) until the cut
          const k = seg(t, T.finished, T.finished + 0.3); if (k > 0) {
            const e = MKA.eo(k), s = 0.6 + 0.4 * e; g.save(); g.translate(1650, 520); g.scale(s, s); g.globalAlpha *= clamp(k * 3, 0, 1);
            g.beginPath(); g.arc(0, 0, 150, 0, 7); MKA.fs(g, GREEN, 6); g.restore();
            MKA.tick(g, 1650, 524, 3.4, seg(t, T.finished + 0.1, T.finished + 0.3), '#FFFFFF');
          }
        } },
      { at: T.twist, name: 'the twist: the film plays on the laptop, you watch it', in: { type: 'cut' }, clips: [{ name: 'a_dw_final', rect: LAP_RECT, srcIn: 57.4, audio: false }],
        draw(c) { bigDesk(c, { screen: (gg, r) => MK.drawImg(gg, MK.img.a_dw_058, r.x, r.y, r.w, r.h, 'cover'), hero: { blinks: [T.twist + 0.9] } }); } },
      { at: T.cant, name: 'what Claude gets: the film turns into a grid of stills and a flat waveform', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 1130, y: 500 },
        draw(c) {
          const t = c.t;
          // surprised as the film breaks up; worried on "the way you do"
          bigDesk(c, { hero: { expr: t > T.way ? 'worried' : 'surprised', look: [1, 0.05], pose: t > T.way ? 'shrug' : 'stand', blinks: [T.song + 0.2] },
            screen: (gg, r) => whatClaudeGets(gg, r, seg(t, T.cant + 0.1, T.cant + 0.9), seg(t, T.song, T.song + 0.6)) });
        } },
      { at: T.gave, name: 'the camera opens out from that laptop to the whole desk (the same desk): eyes, ears and a handbook drop in', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g, f = t0 => seg(t, t0, t0 + 0.5), D = MKA.DESK;
          // the first frame is the last frame of the shot before: its camera on the laptop under its 1.05 push about (1130, 500)
          const L = lapCam(), P = 1.05, z0 = L.zoom * P, x0 = L.x - (960 - 1130) * (P - 1) / z0, y0 = L.y - (540 - 500) * (P - 1) / z0;
          const u = MKA.eio(seg(t, T.gave, T.gave + 0.9)), zEnd = 1 + 0.03 * seg(t, T.gave + 0.9, T.how);
          c.camera({ x: lerp(x0, 960, u), y: lerp(y0, 540, u), zoom: Math.exp(lerp(Math.log(z0), 0, u)) * zEnd });
          MKA.deskScene(c, { hero: false, sheet: f(T.eyes), phones: f(T.ears), book: f(T.handbook), screen: (gg, r) => whatClaudeGets(gg, r, 1, 1) });
          // an eye over the sheet, an ear over the headphones: what each one is for
          const glyph = (name, x, y, t0) => { const k = seg(t, t0 + 0.2, t0 + 0.55); if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); MKA.icon(g, name, x, y - 30 * (1 - MKA.eo(k)), 1.1); g.restore(); };
          glyph('look', D.sheet.x + D.sheet.w / 2, 430, T.eyes); glyph('ear', D.phones.x, 470, T.ears);
          // you: from where you stood in front of the laptop to your place beside the desk, as the camera opens (frame space; at the end
          // exactly where the desk's own figure stands under the camera, so the next shot's window holds you in the same place)
          c.reset();
          const lookX = t > T.handbook ? 0.9 : t > T.ears ? 0.6 : 0.3, early = t < T.gave + 0.35;
          const a = { x: (BIG_HERO.x - 1130) * P + 1130, y: (BIG_HERO.y - 500) * P + 500, s: BIG_HERO.s * P }, b = { x: (D.hero.x - 960) * zEnd + 960, y: (1012 - 540) * zEnd + 540, s: D.hero.s * zEnd };
          c.fig('hero', { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), s: lerp(a.s, b.s, u), face: 1,
            pose: early ? 'shrug' : t > T.handbook + 0.2 ? 'explain' : 'stand', expr: early ? 'worried' : t > T.handbook ? 'happy' : t > T.eyes ? 'proud' : 'neutral',
            turn: early ? 0.55 : 0.3 + lookX * 0.3, look: [1, early ? 0.05 : 0.1], blinks: [T.ears + 0.6] });
        } },
      { at: T.how, name: 'the camera pulls back: the desk sits in the window of a building with six doors', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g, D = MKA.DESK; const u = MKA.eio(seg(t, T.how + 0.1, T.how + 1.9));
          const s = 0.92, bx = (1920 - 1560 * s) / 2, by = 1040, win = MKA.buildingGeom(bx, by, s).win, k = win.w / 1920;
          // the first frame is the last of the shot before (the desk at 1.03 about the centre): the window's desk lies 1:1 on it, and
          // only the window's frame and the building come into view as the camera opens
          const z0 = 1.03 / k, x0 = win.x + 960 * k, y0 = win.y + 200 * k;
          const z = Math.exp(lerp(Math.log(z0), 0, u)) * (1 + 0.025 * seg(t, T.how + 1.9, T.end));
          c.camera({ x: lerp(x0, 960, u), y: lerp(y0, 540, u), zoom: z });
          MKA.sky(g);
          const room = (gg, r) => {
            const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k);
            MKA.deskScene(c, { sheet: 1, phones: 1, book: 1, screen: (q, rr) => whatClaudeGets(q, rr, 1, 1), hero: { pose: 'explain', expr: 'happy', turn: 0.57, look: [1, 0.1] } });
            gg.save(); gg.globalAlpha *= 1 - seg(t, T.how, T.how + 0.6); MKA.icon(gg, 'look', D.sheet.x + D.sheet.w / 2, 430, 1.1); MKA.icon(gg, 'ear', D.phones.x, 470, 1.1); gg.restore();
            gg.restore(); };
          MKA.building(g, bx, by, s, { window: room });
          // the window shows the room's lower part only; at the cut the rest of the room (its wall above, its floor below) still lies
          // round the window, so the frame is the last shot's frame, and it fades as the camera opens (0.5 s, while everything moves)
          const fadeK = 1 - seg(t, T.how + 0.1, T.how + 0.6);
          if (fadeK > 0) { const m = 14 * s + 3; g.save(); g.globalAlpha *= fadeK; g.beginPath(); g.rect(win.x - 400 * k, win.y - 400 * k, win.w + 800 * k, 1500 * k); g.rect(win.x - m, win.y - m, win.w + 2 * m, win.h + 2 * m); g.clip('evenodd'); room(g, win); g.restore(); }
        } },
    ],
  });
})();
