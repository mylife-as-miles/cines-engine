/* M01 · MOTION GRAPHICS ("The last of the six studios" to "upscale first, words last."; design/SCRIPT_C26.md)
   The sixth studio. Outside the building of chapter 3 five doors are lit already; the Motion Graphics door lights last and
   opens on the template's dark ground, and the camera goes in. The words on the picture: the template's five modes (rendered
   here from its own page and example plan: placeholder copy, not the ad), each lit as it is named. Honestly: on main, one
   README on the floor of an empty room, and the handbook open at its page (106 lines). The ad it was learned from stays
   behind the frosted card ("one ad · 84 s"; nothing of it is in the repository, so nothing of it is shown). One plan file
   (the handbook's example plan, typed; the words and the timings lit), read by a graphics page and the mix. Voice first: a
   take's speech span is bracketed and the caption bar snaps to it, not to the line's slot; the template's real caption and
   its super "Representative flowline" land with their word. A web page: window.draw(mode, t), the supers layer scrubbed back
   and forth (its real frames), the dark ground giving way to the checkerboard. The renderer and ffmpeg's overlay, typed;
   the see-through frames laid over the ground frame for frame; split forks to _subtitled and _clean. A data card in the
   template's style with its source line (placeholder words); the template's notice card, approved by a cursor from the
   author's chair (the chair's tick), and locked. The upscaler turns 1,000 ppm into 1.000 ppn (the handbook's own example);
   then the clean picture goes through alone and the words drop on last. Its only use: the documentary's route map (its own
   page, rendered from its branch: no person, no name) on a branch that has not joined main. Eight reviewers as Claude Code
   windows; their eight scores (reels 2 to 9) rise under the dashed 8.5 bar; the 7.7 lights. Make your own: the clipboard
   of chapter 4 ticks five rows; the composite shrinks to a phone. Copy this over the crisp 1,000 ppm.
   The author is never drawn (the approval is the cursor from their chair and the chair's tick); the hero ("you") watches,
   points and reacts. Cuts inside the chapter (the orange wipe only into its card). Facts: research/10_motion_graphics.md and
   origin/main, read again; the stills are made by tools/media/i.sh. */
(function () {
  'use strict';
  const START = FILM.W('The last of the six studios');
  const { W, Wend } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const C = MKI.C, text = MKI.text, rr = MKI.rr, fs = MKI.fs, line = MKI.line, slideIn = MKI.slideIn;
  const SUP_N = 36;   // the supers layer, 0 to 3 s, 12 frames a second (i_sup_00 .. i_sup_35)
  const media = {
    i_mode_supers: 'out/media/i/i_mode_supers.jpg', i_mode_subs: 'out/media/i/i_mode_subs.jpg', i_mode_title: 'out/media/i/i_mode_title.jpg',
    i_mode_endcard: 'out/media/i/i_mode_endcard.jpg', i_mode_notice: 'out/media/i/i_mode_notice.jpg', i_comp: 'out/media/i/i_comp.jpg',
    i_super_chip: 'out/media/i/i_super_chip.png', i_caption: 'out/media/i/i_caption.png', i_route: 'out/media/i/i_route.jpg',
  };
  for (let i = 0; i < SUP_N; i++) media['i_sup_' + String(i).padStart(2, '0')] = 'out/media/i/i_sup_' + String(i).padStart(2, '0') + '.png';
  MK.add(media);
  const sup = i => 'i_sup_' + String(clamp(Math.round(i), 0, SUP_N - 1)).padStart(2, '0');

  const T = {
    a: START, mg: W('is Motion Graphics'), makes: W('It makes the words'), words: W('words on the picture'),
    labels: W('labels'), captions: W('captions', { after: W('It makes the words') }), data: W('data cards'), endc: W('end cards'), small: W('small print'),
    honestly: W('Honestly'), mainline: W('mainline'), readme: W('read me'), plus: W('plus a method'), handbook: W('in the handbook'),
    that: W('That method was learned'), learned: W('learned from'), ad84: W('84 second'), isnt: W("which isn't"),
    plan: W('One plan file'), holds: W('holds every word'), word: W('every word'), timing: W('every timing'),
    voice: W('Voice first'), timed: W('captions are timed'), measured: W('measured speech'), label: W('a label lands'), lands: W('lands with'), itsWord: W('with its word'),
    webpage: W('A webpage draws'), anyFrame: W('any frame'), moment: W('at any moment'), see: W('see through background'),
    renderer: W('The renderer keeps'), see2: W('see through', { after: W('The renderer keeps') }), laid: W('laid over'), ffr: W('frame for frame'),
    every: W('Every number on screen'), source: W('carries its source'), notice: W('A notice card'), exactly: W('exactly as approved'), approved: W('approved', { after: W('exactly as') }),
    lesson: W('One lesson from that ad'), upscaler: W('an upscaler rewrote'), rewrote: W('rewrote'), textOn: W('the text on screen'),
    soUp: W('So upscale first'), putWords: W('put the words on last'),
    sofar: W('So far its only use'), blender: W('Blender documentarys graphics'), graphics: W('graphics', { after: W('Blender documentarys') }), branch: W('on a branch'),
    eight: W('Eight fresh reviewers'), scored: W('scored eight reels'), best: W('The best got'), s77: W('got 7 7'), bar: W('the bar was'), s85: W('was 8 5'),
    make: W('To make your own'), write: W('write the plan'), record: W('record the voice'), time: W('time the captions'),
    draw: W('Draw each frame'), check: W('check it at phone size'), phone: W('phone size'), real: W('over the real footage'),
    copy: W('Copy this'), upFirst: W('upscale first', { after: W('Copy this') }), wordsLast: W('words last', { after: W('Copy this') }),
  };
  T.last = Wend('on last', { after: T.putWords });
  T.lastWord = Wend('words last', { after: T.copy });
  T.next = FILM.W('Can you hand Claude', { after: START });

  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.5, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  const bg = (c, color) => c.set('plain', { color });
  // a pop about a centre (FILM.pop: a squash from 35 %), for the few story beats
  const popAt = (g, t, t0, x, y, fn, d) => { const p = FILM.pop(t, t0, d || 0.4); if (!p.on) return; g.save(); g.globalAlpha *= p.a; g.translate(x, y); g.scale(p.sx, p.sy); g.translate(-x, -y); fn(); g.restore(); };

  // ---- shot 1: the building of chapter 3 (the same place and size); door 3 is Motion Graphics, the five others already lit
  const BS = 0.88, BX = 70, BY = 1040, G = MKA.buildingGeom(BX, BY, BS), D3 = G.doors[3];
  const OPEN_Z = 1.17, OPEN_X = 756, OPEN_Y = 745;   // chapter 3's framing of the six plates: all six doors in frame, the roof sign above it
  const inside = (g, d) => { MKI.ground(g, d.x, d.y, d.w, d.h); g.fillStyle = C.ACCENT; g.fillRect(d.x + d.w * 0.18, d.y + d.h * 0.2, d.w * 0.04, d.h * 0.18); };

  // ---- shot 2: the template's five modes, each lit as it is named (the template's own names for them)
  const MODES = [['supers', 'i_mode_supers', () => T.labels], ['subs', 'i_mode_subs', () => T.captions], ['title', 'i_mode_title', () => T.data],
    ['endcard', 'i_mode_endcard', () => T.endc], ['notice', 'i_mode_notice', () => T.small]];

  // ---- shot 5: the handbook's example plan, as written (its first keys; "…" stands for the rest)
  const PLAN = [
    { text: '{ "fps": 24, "total": 84.375,', time: true }, { text: '  "vo": [{ "take": "L01",' }, { text: '    "speech": [3.12, 6.83] }],', time: true },
    { text: '  "supers": [[12.6, 23.9,', time: true }, { text: '    "Representative flowline"]],', word: true }, { text: '  "route": { … },' }, { text: '  "cards": { … } }' }];

  // ---- shots 10, 11, 16: a picture (drawn: the template's dark ground, hills and a moon), with or without the words on it
  function picture(g, x, y, w, h, o) {
    o = o || {}; g.save(); rr(g, x + 10, y + 12, w, h, 10); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    g.beginPath(); g.rect(x, y, w, h); g.save(); g.clip(); MKI.ground(g, x, y, w, h);
    g.beginPath(); g.arc(x + w * 0.78, y + h * 0.28, h * 0.09, 0, 7); g.fillStyle = 'rgba(232,240,236,0.85)'; g.fill();
    g.beginPath(); g.moveTo(x, y + h); g.lineTo(x, y + h * 0.72); g.quadraticCurveTo(x + w * 0.25, y + h * 0.52, x + w * 0.5, y + h * 0.7); g.quadraticCurveTo(x + w * 0.75, y + h * 0.86, x + w, y + h * 0.62); g.lineTo(x + w, y + h); g.closePath(); g.fillStyle = '#16303B'; g.fill();
    if (o.soft) { g.fillStyle = `rgba(29,59,74,${0.35 * o.soft})`; g.fillRect(x, y, w, h); }
    if (o.words) { g.save(); g.globalAlpha *= o.wordsA == null ? 1 : o.wordsA; MKI.ppm(g, x + w / 2, y + h * 0.5 + (o.px || 96) * 0.36, { px: o.px || 96, bad: o.bad, flash: o.flash }); g.restore(); }
    g.restore(); g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 4; g.strokeStyle = C.INK; g.stroke(); g.restore();
  }

  // ---- shot 13: the eight scores, reels 2 to 9 (P/design/reviews/GFX_REVIEW_01.md on the prize branch: the numbers only)
  const SCORES = [6.4, 7.0, 7.5, 7.2, 7.2, 7.7, 7.5, 7.3], BEST = 5;
  const sy = s => 770 - (s - 6) * 200;   // a score's height on the chart

  // ---- shots 14, 15: the make-your-own rows on chapter 4's clipboard
  const ROWS = ['plan.json', 'voice first', 'captions from speech', 'draw(mode, t)', 'check at phone size'];
  const rowAt = () => [T.write, T.record, T.time, T.draw + 0.3, T.phone];
  function board(g, t, x, y, w, h, o) {
    const at = rowAt(), done = at.reduce((n, a) => n + seg(t, a + 0.25, a + 0.55), 0);
    const cur = at.reduce((n, a, i) => t >= a - 0.1 ? i : n, -1);
    MKA.clipboard(g, x, y, w, h, { items: ROWS.map((s, i) => ({ text: s, show: seg(t, at[i] - 0.15, at[i] + 0.2) })), done, lit: cur >= 0 && done < cur + 1 ? cur : null, px: o.px || 52 });
  }

  FILM.seq({
    id: 'M01', title: 'Motion graphics', chapter: 'Motion graphics', from: T.a, bg: C.G0,
    sound(S) {
      S.cue('door', T.mg + 0.35, { x: 870 });
      S.cue('page_flip', T.plus + 0.4, { x: 1250 });
      S.cue('lock', T.isnt + 0.25, { x: 900 });
      S.cue('typing', T.renderer + 0.05, { x: 700 });
      S.cue('click', T.approved + 0.12, { x: 1320 });
      S.cue('wrong', T.textOn + 0.05, { x: 1540 });
      S.cue('card_land_1', T.putWords + 0.45, { x: 1540 });
      S.cue('sad_note', T.s85 + 0.35, { x: 960 });
      S.cue('thud', T.copy + 0.3, { x: 960 });
    },
    shots: [
      // ---------------------------------------------------------------- C26_01 the sixth door
      { at: T.a, name: 'outside the building: five doors lit; the Motion Graphics door lights last and opens on the template\'s dark ground; the camera goes in', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t;
          const zu = seg(t, T.mg + 0.5, T.makes, 'inCubic'), cu = seg(t, T.mg + 0.5, T.makes - 0.2, 'inOutCubic');
          c.camera({ x: lerp(OPEN_X, D3.cx, cu), y: lerp(OPEN_Y, D3.y + D3.h * 0.5, cu), zoom: OPEN_Z * Math.pow(17 / OPEN_Z, zu) + 0.02 * seg(t, T.a, T.mg), free: true });
          MKA.sky(g);
          const on = t > T.mg - 0.05, op = seg(t, T.mg + 0.3, T.mg + 0.8, 'outCubic');
          MKA.building(g, BX, BY, BS, { open: { 3: op }, lit: on ? [0, 1, 2, 3, 4, 5] : [0, 1, 2, 4, 5], inside: { 3: inside },
            window: (gg, r) => { const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k); MK.room(c); gg.restore(); } });
          // the last plate's light: a warm ring opens out from it as it lights
          const rk = seg(t, T.mg - 0.05, T.mg + 0.6);
          if (rk > 0 && rk < 1) { const p = D3.plate; g.save(); g.globalAlpha *= (1 - rk) * 0.9; rr(g, p.x - 10 - 40 * rk, p.y - 10 - 40 * rk, p.w + 20 + 80 * rk, p.h + 20 + 80 * rk, 22); g.lineWidth = 10; g.strokeStyle = C.GOLD; g.stroke(); g.restore(); }
          // you, on the pavement: look up at the last door, point, and walk in
          const wk = FILM.walk(t, T.mg + 0.45, T.makes - 0.3, 1040, D3.cx + 18, { s: 0.27 }), inn = seg(t, T.makes - 0.55, T.makes - 0.3);
          if (inn < 1) c.fig('hero', { x: wk.x, y: BY + 14, s: 0.27, face: -1, pose: wk.moving ? 'walk' : (t > T.mg - 0.1 ? 'point' : 'stand'), walk: wk.walk, expr: on ? 'happy' : 'neutral', look: [1, -0.6], turn: 0.3, alpha: 1 - inn, blinks: [T.a + 1.3] });
          c.reset(); STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'Motion graphics');
        } },
      // ---------------------------------------------------------------- C26_02 the words on the picture: the template's five modes
      { at: T.makes, name: 'the words on the picture: the template\'s render (supers and a caption), then its five modes, each lit as it is named', in: 'cut', push: { from: 1.0, to: 1.03, x: 700, y: 460 },
        draw(c) {
          const g = c.g, t = c.t; MKI.ground(g, -40, -40, 2000, 1160);
          const PX = 110, PY = 160, PW = 1100, PH = 619;
          slideIn(g, t, T.makes + 0.1, 0, 70, () => {
            let cur = 'i_comp', prev = null, k = 1;
            MODES.forEach(([, img, at]) => { const a = at() - 0.08; if (t >= a) { prev = cur; cur = img; k = seg(t, a, a + 0.16); } });
            MKI.print(g, prev && k < 1 ? prev : cur, PX, PY, PW, PH, {});
            if (prev && k < 1) { g.save(); g.globalAlpha *= k; g.beginPath(); g.rect(PX, PY, PW, PH); g.clip(); MK.drawImg(g, MK.img[cur], PX, PY, PW, PH, 'cover'); g.restore(); }
          });
          // the five modes, by the template's own names, lit in turn
          MODES.forEach(([name, , at], i) => {
            const a = at(), y = 250 + i * 128, lit = t >= a - 0.08 && (i === 4 || t < MODES[i + 1][2]() - 0.08), done = t >= a - 0.08;
            slideIn(g, t, T.labels - 0.7 + i * 0.07, 90, 0, () => {
              const s = lit ? 1 + 0.08 * Math.sin(Math.PI * seg(t, a - 0.08, a + 0.25)) + 0.04 : 1, w = MKI.measure(g, name, 54, 700, MKI.MONO) + 70, x = 1330;
              g.save(); g.translate(x, y); g.scale(s, s);
              rr(g, 0, -44, w, 88, 44); fs(g, lit ? C.ORANGE : done ? C.TEAL : '#2C3A44', 4);
              text(g, name, w / 2, 2, { px: 54, mono: true, weight: 700, align: 'center', color: lit || done ? '#FFFFFF' : '#9FB0BA' });
              g.restore();
            });
          });
        } },
      // ---------------------------------------------------------------- C26_03 honestly: one README, and the handbook's page
      { at: T.honestly, name: 'behind the door, an empty room: one README on the floor ("Motion Graphics"); the handbook opens at its page, 106 lines', in: 'cut', push: { from: 1.0, to: 1.03, x: 800, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          // the README: a single sheet standing on the floor against the wall
          g.save(); g.translate(500, 905); g.rotate(-0.035);
          rr(g, -260 + 12, -640 + 14, 520, 640, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
          rr(g, -260, -640, 520, 640, 8); fs(g, C.PAPER, 4.6);
          text(g, 'Motion Graphics', -224, -548, { px: 64, weight: 900, color: C.INK, maxW: 450, minPx: 56 });
          line(g, -224, -500, 224, -500, 3, '#C9C2B6');
          [0.92, 0.86, 0.95, 0.7, 0, 0.9, 0.82, 0.93, 0.6].forEach((u, i) => { if (u) { rr(g, -224, -448 + i * 44, 448 * u, 14, 7); g.fillStyle = '#D9D3C9'; g.fill(); } });
          g.restore();
          slideIn(g, t, T.mainline - 0.1, 0, -30, () => { MK.chip(g, 'main', 300, 236, { px: 48, color: C.TEAL }); MK.chip(g, 'README.md', 560, 236, { px: 44, color: '#44506A' }); });
          // the handbook on a lectern, opening at the studio's page
          slideIn(g, t, T.plus - 0.15, 320, 0, () => {
            const bx = 1210, by = 470, op = seg(t, T.plus + 0.3, T.plus + 0.9, 'inOutCubic');
            line(g, bx, 600, bx, 900, 22, C.INK); line(g, bx, 600, bx, 900, 13, '#8E5E3A'); rr(g, bx - 120, 892, 240, 22, 10); fs(g, '#8E5E3A', 4);
            MK.book(g, bx, by, 0.62, { open: op, pages: 9,
              left: (gg, x, y, w, h) => { text(gg, 'Motion', x + w / 2, y + 140, { px: 92, weight: 900, align: 'center', color: C.TEAL_D }); text(gg, 'Graphics', x + w / 2, y + 245, { px: 92, weight: 900, align: 'center', color: C.TEAL_D }); },
              right: (gg, x, y, w, h) => { text(gg, '106', x + w / 2, y + 160, { px: 160, weight: 900, align: 'center', color: C.INK }); text(gg, 'lines', x + w / 2, y + 285, { px: 84, weight: 800, align: 'center', color: '#6A7180' }); } });
          });
          const atBook = t > T.plus + 0.2;
          hero(c, { x: 1740, y: 1012, s: 0.56, pose: t > T.readme && !atBook ? 'point' : 'stand', expr: t > T.honestly + 0.4 && !atBook ? 'confused' : 'neutral', look: atBook ? [1, -0.3] : [1, -0.1], turn: 0.4, blinks: [T.honestly + 1.4, T.plus + 1.1] });
        } },
      // ---------------------------------------------------------------- C26_04 the ad: not shown
      { at: T.that, name: 'the method was learned from one ad (84 s): a frosted card with a padlock; nothing of it is in the repository, so the lock shuts', in: 'cut', push: { from: 1.0, to: 1.03, x: 1000, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          MK.book(g, 430, 905, 0.85, { base: true, pages: 9 });
          MKA.arrow(g, 820, 520, 640, 640, seg(t, T.learned, T.learned + 0.45), { color: C.ORANGE });
          popAt(g, t, T.that + 0.12, 1290, 380, () => MK.withheld(g, 840, 250, 900, 260, { label: 'one ad · 84 s', px: 56, lockS: 0.95, shut: seg(t, T.isnt + 0.1, T.isnt + 0.4) }));
          hero(c, { x: 1730, y: 1012, s: 0.48, pose: t > T.ad84 ? 'think' : 'stand', expr: 'neutral', look: [1, -0.7], turn: 0.4, blinks: [T.that + 1.6, T.isnt + 0.8] });
        } },
      // ---------------------------------------------------------------- C26_05 one plan file
      { at: T.plan, name: 'one plan file: the handbook\'s example plan typed; every word lit, every timing lit; it feeds a graphics page and the mix', in: 'cut', push: { from: 1.0, to: 1.03, x: 760, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, C.SKY);
          const wl = t > T.word - 0.05, tl = t > T.timing - 0.05;
          MKA.code(g, 100, 130, 1180, 720, { title: 'plan.json', titlePx: 44, px: 46, typed: MKA.typed(t, T.plan + 0.15, 95),
            lines: PLAN.map(r => ({ text: r.text, lit: (r.word && wl && !tl) || (r.time && tl), color: (r.word && wl && !tl) || (r.time && tl) ? '#FFE08A' : '#E8ECF2', w: (r.word && wl) || (r.time && tl) ? 700 : 600 })) });
          // read by a graphics page and by the mix (one change, made once)
          const k1 = seg(t, T.timing + 0.45, T.timing + 0.9), k2 = seg(t, T.timing + 0.75, T.timing + 1.2);
          MKA.arrow(g, 1300, 380, 1420, 300, k1, { color: C.TEAL }); MKA.arrow(g, 1300, 620, 1420, 700, k2, { color: C.TEAL });
          slideIn(g, t, T.timing + 0.7, 60, 0, () => {
            const r = MKI.browser(g, 1440, 160, 400, 250, {});
            MKI.ground(g, r.x, r.y, r.w, r.h); g.fillStyle = 'rgba(16,20,22,0.7)'; rr(g, r.x + 18, r.y + 18, 200, 34, 4); g.fill(); g.fillStyle = C.ACCENT; g.fillRect(r.x + 26, r.y + 24, 5, 22);
            MK.chip(g, 'graphics', 1640, 466, { px: 48, color: C.TEAL_D });
          });
          slideIn(g, t, T.timing + 1.0, 60, 0, () => {
            rr(g, 1450, 600, 380, 220, 18); fs(g, '#2E323A', 4.6);
            [0.35, 0.6, 0.25].forEach((u, i) => { const fx = 1530 + i * 110; line(g, fx, 630, fx, 790, 8, '#5A606B'); rr(g, fx - 30, 630 + 160 * u - 16, 60, 32, 8); fs(g, i === 0 ? C.ORANGE : '#C9D1DC', 3); });
            MK.chip(g, 'mix', 1640, 876, { px: 48, color: C.TEAL_D });
          });
        } },
      // ---------------------------------------------------------------- C26_06 voice first
      { at: T.voice, name: 'voice first: a take; its speech bracketed; the caption bar snaps from the line\'s slot to the speech; the template\'s caption; its super lands at its word', in: 'cut', push: { from: 1.0, to: 1.03, x: 860, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, '#EADCC8');
          const CX = 110, CY = 320, CW = 1420, CH = 450, WX = 150, WW = 1340, WY = 548, S0 = 0.26, S1 = 0.8;
          const sx0 = WX + WW * S0, sx1 = WX + WW * S1, slot = [240, 1420], tick = WX + WW * 0.69;
          rr(g, CX + 12, CY + 14, CW, CH, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, CX, CY, CW, CH, 18); fs(g, C.PAPER, 4.6);
          MKI.wave(g, WX, WY, WW, 210, { k: seg(t, T.voice + 0.1, T.voice + 0.9), s0: S0, s1: S1, words: 8, seed: 26 });
          // the line's slot (dashed), then the measured speech (orange brackets)
          const bk = seg(t, T.measured, T.measured + 0.35);
          g.save(); g.setLineDash([16, 12]); rr(g, slot[0], 678, slot[1] - slot[0], 72, 14); g.lineWidth = 4; g.strokeStyle = '#9A9285'; g.stroke(); g.restore();
          if (bk > 0) { g.save(); g.globalAlpha *= bk; for (const [x, d] of [[sx0, 1], [sx1, -1]]) { g.beginPath(); g.moveTo(x + d * 26, 418); g.lineTo(x, 418); g.lineTo(x, 678); g.lineTo(x + d * 26, 678); g.lineWidth = 9; g.strokeStyle = C.ORANGE; g.lineJoin = 'round'; g.stroke(); }
            MK.chip(g, 'speech', (sx0 + sx1) / 2 - 150, 370, { px: 48, color: C.ORANGE }); g.restore(); }
          // the caption bar: on the line's slot first, then it snaps to the speech
          const ck = seg(t, T.timed, T.timed + 0.3), sn = seg(t, T.measured + 0.35, T.measured + 0.75, 'outBack');
          if (ck > 0) { const x0 = lerp(slot[0], sx0, sn), x1 = lerp(slot[1], sx1, sn); g.save(); g.globalAlpha *= ck; rr(g, x0, 682, x1 - x0, 64, 32); fs(g, C.TEAL, 4);
            text(g, 'caption', (x0 + x1) / 2, 716, { px: 48, weight: 900, align: 'center', color: '#FFFFFF' }); g.restore(); }
          // the template's caption itself, as rendered
          slideIn(g, t, T.measured + 0.6, 0, 30, () => { const im = MK.img.i_caption; if (im) g.drawImage(im, 140, 80, 1060 * 0.8, 182 * 0.8); });
          // a label lands with its word: a word on the take, then the template's super drops at it
          if (t > T.label - 0.1) { const k = seg(t, T.label - 0.1, T.label + 0.25, 'outBack'); g.save(); g.globalAlpha *= clamp(k * 2, 0, 1);
            line(g, tick, 430, tick, 668, 6, C.ORANGE); MKI.tag(g, 'flowline', tick + 20, 370 - (1 - k) * 30, { tickX: tick, tickY: 430, tickColor: C.ORANGE, fill: '#FFE3B8' }); g.restore(); }
          const dk = seg(t, T.lands - 0.05, T.lands + 0.35, 'outCubic');
          if (dk > 0) { const im = MK.img.i_super_chip, y = lerp(-120, 150, dk); g.save(); g.globalAlpha *= clamp(dk * 3, 0, 1); if (im) g.drawImage(im, tick - 8, y, 540, 96); g.restore();
            if (dk >= 1) { g.save(); g.setLineDash([10, 10]); line(g, tick, 250, tick, 330, 4, C.ORANGE); g.restore(); } }
          hero(c, { x: 1730, y: 1012, s: 0.5, pose: t > T.measured + 0.3 ? 'point' : 'stand', expr: t > T.lands ? 'happy' : 'neutral', look: [1, t > T.lands ? -0.6 : 0.1], turn: 0.45, blinks: [T.voice + 1.2, T.lands + 0.9] });
        } },
      // ---------------------------------------------------------------- C26_07 a web page draws any frame
      { at: T.webpage, name: 'a web page: window.draw(mode, t); the supers layer scrubbed back and forth (its real frames); the dark ground gives way to the checkerboard', in: 'cut', push: { from: 1.0, to: 1.02, x: 760, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, '#2E323A');
          // the code line, lit
          slideIn(g, t, T.webpage + 0.05, -60, 0, () => { rr(g, 120, 52, 820, 92, 16); fs(g, '#1F232B', 4); rr(g, 128, 60, 804, 76, 12); g.lineWidth = 3; g.strokeStyle = C.ORANGE; g.stroke();
            text(g, 'window.draw(mode, t)', 160, 100, { px: 56, mono: true, weight: 700, color: '#FFE08A' }); });
          const r = MKI.browser(g, 120, 190, 1156, 740, { tab: 'gfx_template.html' });
          // the scrub: t runs forward, back, forward, settles
          const K = [[T.anyFrame - 0.25, 0], [T.anyFrame + 0.45, 1.75], [T.moment + 0.25, 0.55], [T.moment + 0.85, 1.45], [T.see - 0.35, 0.95], [T.see + 0.25, 1.75]];
          let tt = 0; for (let i = 0; i < K.length - 1; i++) if (t >= K[i][0]) tt = lerp(K[i][1], K[i + 1][1], seg(t, K[i][0], K[i + 1][0], 'inOutSine'));
          const gk = 1 - seg(t, T.see - 0.15, T.see + 0.3);
          MKI.layer(g, sup(tt * 12), r.x, r.y, r.w, r.h, { ground: gk, frame: false, cell: 30 });
          // the time slider under the page
          const SX = 160, SW = 1080, SYY = 985, kx = SX + SW * tt / 3;
          line(g, SX, SYY, SX + SW, SYY, 10, '#5A606B'); line(g, SX, SYY, kx, SYY, 10, C.ACCENT);
          g.beginPath(); g.arc(kx, SYY, 20, 0, 7); fs(g, '#FFFFFF', 4);
          text(g, 't = ' + tt.toFixed(2) + ' s', 1310, 260, { px: 56, mono: true, weight: 700, color: '#FFE08A' });
          hero(c, { x: 1680, y: 1012, s: 0.55, pose: t > T.moment ? 'point' : 'think', expr: t > T.see ? 'happy' : 'neutral', look: [1, -0.2], turn: 0.45, blinks: [T.webpage + 1.3, T.see + 0.7] });
        } },
      // ---------------------------------------------------------------- C26_08 the renderer and the overlay
      { at: T.renderer, name: 'the renderer and ffmpeg\'s overlay, typed; the see-through frames laid over the ground frame for frame; split forks to _subtitled and _clean', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, C.SKY);
          const n1 = 'node canvas_render.js gfx.html seq supers 0 3 supers.mov', n2 = 'ffmpeg … overlay=format=auto:eof_action=pass,split[c][s]';
          const typed = Math.min(MKA.typed(t, T.renderer + 0.05, 70), n1.length + 8) + MKA.typed(t, T.laid - 0.35, 80);
          MK.term(g, 90, 50, 1740, 250, { px: 40, typed, cursor: true, lines: [{ who: 'shell', text: n1, lit: t < T.laid - 0.35 }, { who: 'shell', text: n2, lit: t >= T.laid - 0.35 }] });
          const FW = 400, FH = 225, FY = 690, X0 = 110, GAP = 40, xs = [0, 1, 2].map(i => X0 + i * (FW + GAP)), frames = [11, 16, 24];
          const dk = seg(t, T.laid + 0.05, T.laid + 0.6, 'inOutCubic'), topY = lerp(340, FY, dk), landed = seg(t, T.laid + 0.55, T.laid + 0.8);
          // the footage frames (the ground), then the see-through layer frames over them
          slideIn(g, t, T.renderer + 0.3, -80, 0, () => xs.forEach(x => { MKI.ground(g, x, FY, FW, FH); g.beginPath(); g.rect(x, FY, FW, FH); g.lineWidth = 3.4; g.strokeStyle = C.INK; g.stroke(); }));
          if (dk > 0 && dk < 1) { g.save(); g.setLineDash([10, 10]); xs.forEach(x => line(g, x + FW / 2, topY + FH + 6, x + FW / 2, FY - 6, 4, '#5A6A78')); g.restore(); }
          slideIn(g, t, T.renderer + 0.6, -80, 0, () => xs.forEach((x, i) => MKI.layer(g, frames[i] && 'i_sup_' + frames[i], x, topY, FW, FH, { ground: landed, cell: 14 })));
          // frame for frame: each pair ticks
          xs.forEach((x, i) => { const k = seg(t, T.ffr + i * 0.12, T.ffr + i * 0.12 + 0.25); if (k > 0) { g.save(); g.globalAlpha *= k; MK.tickMark(g, x + FW - 36, FY + FH + 50, 32 * (0.6 + 0.4 * k)); g.restore(); } });
          // split: two files from one graph
          const fk = seg(t, T.ffr + 0.55, T.ffr + 0.9);
          MKA.arrow(g, 1420, 802, 1500, 690, fk, { color: C.TEAL }); MKA.arrow(g, 1420, 802, 1500, 910, seg(t, T.ffr + 0.7, T.ffr + 1.05), { color: C.TEAL });
          slideIn(g, t, T.ffr + 0.75, 40, 0, () => MK.chip(g, '_subtitled', 1690, 660, { px: 48, color: C.TEAL_D }));
          slideIn(g, t, T.ffr + 0.9, 40, 0, () => MK.chip(g, '_clean', 1640, 930, { px: 48, color: C.TEAL_D }));
        } },
      // ---------------------------------------------------------------- C26_09 claims and the notice card
      { at: T.every, name: 'a data card in the template\'s style: the number and its source line on the same card; the notice card, approved by a cursor from the author\'s chair, and locked', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 460 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          slideIn(g, t, T.every + 0.05, -80, 0, () => MKI.dataCard(g, 110, 150, 760, 470, { source: seg(t, T.source + 0.1, T.source + 0.5), lit: seg(t, T.source + 0.1, T.source + 0.4) * (1 - seg(t, T.notice - 0.2, T.notice + 0.2)) }));
          const NX = 960, NY = 160, NW = 730, NH = 411, tap = T.approved + 0.12;
          slideIn(g, t, T.notice - 0.05, 120, 0, () => MKI.print(g, 'i_mode_notice', NX, NY, NW, NH, {}));
          const CH = { x: 1740, y: 1012, s: 0.5 };
          MK.chair(g, CH.x, CH.y, CH.s, { tick: seg(t, tap + 0.2, tap + 0.6) });
          MK.cursorTap(g, NX + NW / 2, NY + NH / 2, t, tap, { lead: 0.7, hold: 0.7, dx: CH.x - (NX + NW / 2), dy: CH.y - 562 * CH.s - 30 - (NY + NH / 2), s: 1.1, color: C.TEAL });
          // the wording locks: a padlock on the notice's corner
          popAt(g, t, tap + 0.3, NX + NW - 20, NY + 20, () => { MK.padlock(g, NX + NW - 20, NY + 40, 0.85, seg(t, tap + 0.45, tap + 0.75)); });
          hero(c, { x: 330, y: 1012, s: 0.42, face: 1, pose: t > tap ? 'point' : 'stand', expr: t > tap + 0.3 ? 'happy' : 'neutral', look: [1, -0.5], turn: 0.4, blinks: [T.every + 1.5, T.notice + 1.0] });
        } },
      // ---------------------------------------------------------------- C26_10 the upscaler rewrote the text
      { at: T.lesson, name: 'the lesson: a picture with 1,000 ppm on it goes through the upscaler and comes out bigger, reading 1.000 ppn; the two wrong characters flash', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, '#F4C98E');
          const mv = seg(t, T.upscaler - 0.1, T.upscaler + 0.6, 'inCubic'), out = seg(t, T.rewrote - 0.25, T.rewrote + 0.35, 'outCubic');
          const busy = t > T.upscaler && t < T.rewrote + 0.4;
          // in: the picture with its words stays at the left; a copy slides into the in-slot (behind the box)
          picture(g, 100, 130, 520, 293, { words: true, px: 84 });
          if (mv > 0 && mv < 1) picture(g, lerp(100, 760, mv), lerp(130, 330, mv), lerp(520, 560, mv), lerp(293, 315, mv), { words: true, px: lerp(84, 90, mv) });
          if (out > 0) { const fl = seg(t, T.textOn, T.textOn + 0.15) * (0.75 + 0.25 * Math.cos((t - T.textOn) * 12)); picture(g, lerp(530, 1220, out), 320, 640, 360, { words: true, px: 104, bad: 1, flash: t > T.textOn ? fl : 0 }); }
          MKI.upscaler(g, 960, 520, 1, { busy: busy ? 1 : 0, t });
          // what came out is wrong (a pop: a story beat)
          popAt(g, t, T.textOn + 0.05, 1540, 770, () => MKI.cross(g, 1540, 770, 46));
          hero(c, { x: 250, y: 1012, s: 0.42, face: 1, pose: t > T.textOn ? 'point' : 'stand', expr: t > T.textOn ? 'surprised' : 'neutral', look: [1, -0.4], turn: 0.4, blinks: [T.lesson + 1.2] });
        } },
      // ---------------------------------------------------------------- C26_11 upscale first, words last
      { at: T.soUp, name: 'upscale first, words last: the clean picture goes through alone and comes out bigger; then the words drop on, crisp: 1,000 ppm', in: 'cut', push: { from: 1.0, to: 1.03, x: 1200, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, '#F4C98E');
          const mv = seg(t, T.soUp + 0.05, T.soUp + 0.65, 'inCubic'), out = seg(t, T.soUp + 0.6, T.soUp + 1.1, 'outCubic');
          picture(g, 100, 130, 520, 293, {}); MK.chip(g, 'picture', 360, 492, { px: 48, color: C.TEAL_D });
          if (mv > 0 && mv < 1) picture(g, lerp(100, 760, mv), lerp(130, 330, mv), lerp(520, 560, mv), lerp(293, 315, mv), {});
          const OX = 1220, OY = 320, OW = 640, OH = 360;
          if (out > 0) picture(g, lerp(530, OX, out), OY, OW, OH, {});
          MKI.upscaler(g, 960, 520, 1, { busy: t > T.soUp && t < T.soUp + 1.2 ? 1 : 0, t });
          // the words: a see-through layer that drops onto the upscaled picture
          const dk = seg(t, T.putWords, T.putWords + 0.45, 'outCubic');
          if (t > T.putWords - 0.4) {
            const y = lerp(-OH - 20, OY, dk), on = dk >= 1;
            g.save(); g.globalAlpha *= clamp((t - T.putWords + 0.4) * 3, 0, 1);
            if (!on) { g.save(); g.globalAlpha *= 0.45; MKI.checker(g, OX, y, OW, OH, { cell: 20 }); g.restore(); g.beginPath(); g.rect(OX, y, OW, OH); g.lineWidth = 3.4; g.strokeStyle = C.INK; g.setLineDash([12, 10]); g.stroke(); g.setLineDash([]); }
            MKI.ppm(g, OX + OW / 2, y + OH * 0.5 + 104 * 0.36, { px: 104 });
            if (!on) MK.chip(g, 'words', OX + OW / 2, y + OH + 50, { px: 48, color: C.ORANGE });
            g.restore();
          }
          popAt(g, t, T.last + 0.1, OX + OW - 40, OY + OH + 60, () => MK.tickMark(g, OX + OW - 40, OY + OH + 60, 44));
          hero(c, { x: 250, y: 1012, s: 0.42, face: 1, pose: t > T.last ? 'thumbs_up' : 'stand', expr: t > T.last ? 'happy' : 'neutral', look: [1, -0.4], turn: 0.4, blinks: [T.soUp + 1.4] });
        } },
      // ---------------------------------------------------------------- C26_12 its only use, on a branch
      { at: T.sofar, name: 'its only use: the documentary\'s route map (its own page, rendered from its branch) on a branch that has not joined main', in: 'cut', push: { from: 1.0, to: 1.03, x: 860, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, C.MINT);
          const gk = seg(t, T.sofar + 0.15, T.sofar + 0.9);
          MKA.git(g, { lanes: [{ y: 860, x0: 130, x1: 1460, color: C.TEAL }], links: [{ x0: 300, y0: 860, x1: 430, y1: 580, k: seg(gk, 0, 0.5), color: '#E89A3A' }],
            commits: [{ x: 300, y: 860 }, { x: 760, y: 860 }, { x: 1200, y: 860 }] });
          MK.chip(g, 'main', 150, 790, { px: 48, color: C.TEAL, align: 'left' });
          MKA.git(g, { lanes: [{ y: 580, x0: 430, x1: 1240, color: '#E89A3A', k: seg(gk, 0.4, 1) }],
            commits: [{ x: 520, y: 580, color: '#FFE08A', k: seg(gk, 0.5, 0.7) }, { x: 880, y: 580, color: '#FFE08A', k: seg(gk, 0.7, 0.9) }, { x: 1240, y: 580, big: true, color: '#FFE08A', k: seg(gk, 0.85, 1) }] });
          // the route map, pinned to its commit on the branch
          slideIn(g, t, T.blender - 0.1, 0, -60, () => { line(g, 880, 470, 880, 560, 5, C.INK); MKI.print(g, 'i_route', 540, 80, 680, 383, {}); });
          slideIn(g, t, T.graphics - 0.05, 0, 20, () => MK.chip(g, 'graphics', 880, 478, { px: 48, color: '#44506A' }));
          // the way back to main, dashed, stopping short of it
          slideIn(g, t, T.branch, 0, 20, () => { g.save(); g.setLineDash([14, 12]); g.beginPath(); g.moveTo(1272, 600); g.quadraticCurveTo(1350, 640, 1360, 780); g.lineWidth = 7; g.strokeStyle = '#9AA3AE'; g.stroke(); g.restore(); });
          popAt(g, t, T.branch + 0.2, 1230, 700, () => MK.chip(g, 'not merged', 1230, 700, { px: 48, color: C.RED }));
          hero(c, { x: 1700, y: 1012, s: 0.5, pose: t > T.blender ? 'point' : 'stand', expr: 'neutral', look: [1, -0.8], turn: 0.4, blinks: [T.sofar + 1.2, T.branch + 0.5] });
        } },
      // ---------------------------------------------------------------- C26_13 eight fresh reviewers
      { at: T.eight, name: 'eight fresh reviewers (Claude Code windows); their scores rise under the dashed 8.5 bar: 6.4 7.0 7.5 7.2 7.2 7.7 7.5 7.3; the 7.7 lights; none passes', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; bg(c, C.LAV);
          const xs = SCORES.map((_, i) => 232 + i * 208), WY = 868;
          // the bar
          const ba = 0.35 + 0.65 * seg(t, T.bar, T.bar + 0.3), pulse = Math.sin(Math.PI * seg(t, T.s85, T.s85 + 0.6));
          g.save(); g.globalAlpha *= ba; g.setLineDash([22, 16]); line(g, 120, sy(8.5), 1800, sy(8.5), 7 + 4 * pulse, C.RED); g.restore();
          slideIn(g, t, T.s85 - 0.05, 40, 0, () => MK.chip(g, '8.5', 1740, sy(8.5) - 58, { px: 56, color: C.RED }));
          // the line through the scores
          const pts = SCORES.map((s, i) => { const k = seg(t, T.scored + i * 0.14, T.scored + i * 0.14 + 0.45, 'outCubic'); return { x: xs[i], y: lerp(WY - 80, sy(s), k), k }; });
          g.save(); g.beginPath(); let started = false; pts.forEach(p => { if (p.k <= 0) return; if (!started) { g.moveTo(p.x, p.y); started = true; } else g.lineTo(p.x, p.y); }); g.lineWidth = 6; g.strokeStyle = C.TEAL; g.lineJoin = 'round'; g.stroke(); g.restore();
          SCORES.forEach((s, i) => {
            const wk = seg(t, T.eight + i * 0.11, T.eight + i * 0.11 + 0.35, 'outCubic');
            if (wk > 0) { g.save(); g.globalAlpha *= clamp(wk * 2, 0, 1); g.translate(0, (1 - wk) * 60); MK.reviewer(g, 'r' + i, xs[i], WY, 0.8, { work: seg(t, T.scored, T.scored + 0.8) }); g.restore(); }
            const p = pts[i]; if (p.k <= 0) return;
            const lit = i === BEST && t > T.s77 - 0.05;
            if (lit) popAt(g, t, T.s77 - 0.05, p.x, p.y, () => { g.save(); g.beginPath(); g.arc(p.x, p.y, 74, 0, 7); g.fillStyle = 'rgba(255,224,138,0.75)'; g.fill(); g.restore(); MK.chip(g, s.toFixed(1), p.x, p.y, { px: 64, color: '#E89A3A' }); }, 0.45);
            else { g.save(); g.globalAlpha *= clamp(p.k * 2.5, 0, 1); MK.chip(g, s.toFixed(1), p.x, p.y, { px: 50, color: '#E89A3A' }); g.restore(); }
          });
        } },
      // ---------------------------------------------------------------- C26_14 make your own: the first three rows
      { at: T.make, name: 'to make your own: chapter 4\'s clipboard; plan.json, voice first, captions from speech tick', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const d = MKA.drop(t, T.make + 0.05, 0.5, 900); if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a; board(g, t, 390, 150, 1060, 720, { px: 50 }); g.restore(); }
          hero(c, { x: 1700, y: 1012, s: 0.62, pose: t > T.write ? 'point' : 'stand', expr: 'happy', look: [1, -0.1], turn: 0.45, blinks: [T.make + 1.2, T.time + 0.6] });
        } },
      // ---------------------------------------------------------------- C26_15 draw each frame; check at phone size
      { at: T.draw, name: 'draw(mode, t) and the phone-size check tick; the supers and caption composite shrinks into a phone and stays readable', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          board(g, t, 60, 150, 900, 720, { px: 48 });
          const pk = seg(t, T.phone - 0.1, T.phone + 0.6, 'inOutCubic'), PCX = 1390, PCY = 420, PSW = 600, PSH = PSW * 9 / 16;
          const R0 = [1000, 170, 840, 473], R1 = [PCX - PSW / 2 - 15, PCY - PSH / 2, PSW, PSH];   // the phone's screen sits a touch left of its body's centre
          if (pk > 0) { g.save(); g.globalAlpha *= clamp(pk * 1.6, 0, 1); MKI.phone(g, PCX, PCY, PSW, {}); g.restore(); }
          const r = R0.map((v, i) => lerp(v, R1[i], pk));
          slideIn(g, t, T.draw + 0.1, 80, 0, () => { if (pk < 1) MKI.print(g, 'i_comp', r[0], r[1], r[2], r[3], { b: 14 * (1 - pk), shadow: pk < 0.5 }); else { g.save(); g.beginPath(); g.rect(r[0], r[1], r[2], r[3]); g.clip(); MK.drawImg(g, MK.img.i_comp, r[0], r[1], r[2], r[3], 'cover'); g.restore(); } });
          const tk = seg(t, T.real + 0.2, T.real + 0.55); if (tk > 0) { g.save(); g.globalAlpha *= tk; MK.tickMark(g, PCX + 380, PCY - 200, 44 * (0.6 + 0.4 * tk)); g.restore(); }
          hero(c, { x: 1770, y: 1012, s: 0.42, pose: t > T.phone ? 'point' : 'stand', expr: t > T.real ? 'happy' : 'neutral', look: [1, -0.6], turn: 0.45, blinks: [T.draw + 1.0, T.real + 0.8] });
        } },
      // ---------------------------------------------------------------- C26_16 copy this
      { at: T.copy, name: 'Copy this: upscale first, words last, over the crisp 1,000 ppm', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          picture(g, 560, 110, 800, 450, { words: true, px: 120 });
          MK.tickMark(g, 1300, 610, 40);
          hero(c, { x: 260, y: 1012, s: 0.55, face: 1, pose: t > T.copy + 0.6 ? 'thumbs_up' : 'stand', expr: 'happy', look: [1, -0.5], turn: 0.4, blinks: [T.copy + 1.4] });
          MK.copyCard(c, 'Upscale first. Words last.', T.copy + 0.3, T.next - 0.05);
        } },
    ],
  });
})();
