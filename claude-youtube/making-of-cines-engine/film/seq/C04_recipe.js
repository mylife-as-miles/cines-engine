/* C04 · BUILD YOUR OWN ("Want your own? Here's the recipe." to "make the handbook better.")
   The recipe as a clipboard of twelve numbered lines with no titles: each line ticks as it is told and shows only the real file
   to copy, while the frame beside it shows that file (the root README's six studios, SKILL.md's description and routing table,
   the references' sections, the three scripts). contact_sheet.py runs on the D-Word and its sheet builds tile by tile, then lands
   on chapter 1's desk by the headphones. Ten icons for the way of working (the Autopilot look board flashes up at "look");
   FILM.renderAt(t); two renders of one seeded frame and a difference of zero; the sound tools' install lines; the paid services
   plugged into the studio wall, the keys locked outside; a quote and the author's "Go (Recommended)"; three fresh reviewers'
   scores against the bar; the agent team and its note; git show cf8ede1a --stat; the small machine (no numbers on screen);
   step 12 glows and the book gets one page thicker. Facts: research/03 §1.5, §2, §3.3, §4.1, §6; the files named. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('Want your own'));
  const { seg, clamp, lerp } = FILM;
  MK.add({ a_sheet: 'out/media/a/c01_dw_sheet.jpg', a_autopilot: 'out/media/a/c04_autopilot_looks.jpg',
    a_th_ld: 'out/media/a/c03_thumb_long-distance.jpg', a_th_7d: 'out/media/a/c03_thumb_seven-days-of-no.jpg', a_th_tp: 'out/media/a/c03_thumb_i-told-one-person.jpg' });
  const T = {
    want: W('Want your own'), recipe: W("Here's the recipe"),
    s1: W('Start with one repository'), sorted: W('sorted by kind'), perProd: W('one folder per production'),
    s2: W('Write a skill whose'), desc: W('description makes it'), anyReq: W('load on any video request'),
    s3: W('Write one reference per studio'), finished: W('only from finished work'), exact: W('exact commands'),
    s4: W('Ship a few small scripts'), useful: W('The most useful one'), page: W('single page of frames'),
    looks: W("That's how Claude looks"),
    s5: W('Write the way of working'), decide: W('decide'), look: W('look', { after: W('Write the way of working') }), build: W('build', { after: W('Write the way of working') }), check: W('check', { after: W('Write the way of working') }),
    s6: W('Build the picture in code'), seed: W('Seed every random number'), repeats: W('repeats exactly'),
    s7: W('Install the sound tools'), ears: W('has ears'),
    s8: W('Connect the paid services'), keys: W('keep every key'),
    quote: W('Quote the cost first'), nothing: W('Nothing paid runs'), go: Wend("author's go"),
    s10: W('Have fresh reviewers'), sees: W('author sees it'),
    s11: W('Split big jobs'), owning: W('each owning'),
    s12: W('And when a film is done'), deliver: W('deliver it'), document: W('document it'), merge: W('merge it'), teach: W('teach the skill'),
    machine: W("Claude's machine is small"), cores: W('four cores'), gb: W('fifteen gigabytes'), gpu: W('no graphics card'),
    ifCopy: W('If you copy one step'), last: W('copy the last'), every: W('Every film should'),
    end: FILM.W('Now the first film'),
  };
  // the clipboard: twelve lines, each the real file to copy
  const FILES = ['README.md + studios', 'SKILL.md', 'references/*.md', 'scripts/', 'SKILL.md: the way', 'film/FILM.md', 'sound.md §1', 'SKILL.md: Keys',
    'design/DECISIONS.md', 'design/REVIEW_*.md', 'claude-youtube.md §3', 'git show cf8ede1a'];
  const STEP_T = () => [T.s1, T.s2, T.s3, T.s4, T.s5, T.s6, T.s7, T.s8, T.s10 - 0.2, T.s10 + 0.6, T.s11, T.s12];
  const TICK_T = () => [T.perProd + 0.9, T.anyReq + 0.9, T.exact + 0.8, T.useful - 0.3, T.check + 0.6, T.seed - 0.3, T.ears + 0.6, T.go + 0.3, T.s10 + 0.4, T.sees + 0.4, T.owning + 0.9, T.teach + 0.6];
  function board(c, lit, o) {
    o = o || {}; const t = c.t, st = STEP_T(), tk = TICK_T();
    const done = tk.reduce((a, t0) => a + seg(t, t0, t0 + 0.35), 0);
    const items = FILES.map((f, i) => ({ text: f, show: seg(t, st[i] + 0.15, st[i] + 0.5) }));
    MKA.clipboard(c.g, o.x == null ? 60 : o.x, o.y == null ? 60 : o.y, o.w || 760, o.h || 960, { items, done, lit, glow: o.glow });
  }
  // two renders of one seeded frame: confetti placed by FILM.rng(42), the hero among it
  function seeded(c, x, y, w, h) {
    const g = c.g, R = FILM.rng(42); g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = '#F4C98E'; g.fillRect(x, y, w, h);
    const cols = ['#E46F5E', '#3A8594', '#FFE08A', '#8C6BC2', '#5BAA62'];
    for (let i = 0; i < 46; i++) { const px = x + R() * w, py = y + R() * h, r = 8 + R() * 14; g.beginPath(); g.arc(px, py, r, 0, 7); g.fillStyle = cols[Math.floor(R() * 5)]; g.fill(); g.lineWidth = 3; g.strokeStyle = '#1c1c1c'; g.stroke(); }
    c.fig('hero', { x: x + w / 2, y: y + h + 6, s: h / 900, face: 1, pose: 'arms_up', expr: 'happy', blink: 0, turn: 0, look: [0, 0] });
    g.restore(); MKA.rr(g, x, y, w, h, 6); MKA.fs(g, null, 4.6);
  }
  const AGENTS = [['Characters', 'friend'], ['Sets', 'coworker'], ['Engine', 'boss'], ['Sound', 'fb_auntie2'], ['Packaging', 'stranger'], ['Thumbnails', 'fb_uncle1']];
  const REVIEW = [['friend', 7.2], ['coworker', 7.0], ['boss', 7.4]];

  FILM.seq({
    id: 'C04', title: 'Build your own', chapter: 'Build your own', from: T.want,
    sound(S) {
      S.cue('card_land_2', T.recipe + 0.1, { x: 760 });
      TICK_T().forEach(t0 => S.cue('silent_click', t0 + 0.1, { x: 520 }));
      S.cue('typing', T.useful + 0.1, { x: 960 });
      S.cue('whoosh', T.look + 0.05, { x: 960 }); S.cue('thud', T.looks + 0.4, { x: 660 });
      S.cue('ding', T.repeats + 0.2, { x: 1500 });
      S.cue('typing', T.s7 + 0.2, { x: 960 }); S.cue('thud', T.ears + 0.3, { x: 1500 });
      S.cue('click', T.s8 + 0.7, { x: 300 }); S.cue('click', T.s8 + 1.1, { x: 700 }); S.cue('lock', T.keys + 0.6, { x: 1650 });
      S.cue('receipt', T.quote + 0.1, { x: 600 }); S.cue('click', T.go, { x: 1400 });
      S.cue('typing', T.s12 + 0.2, { x: 960 });
      S.cue('engine_idle', T.machine + 0.3, { x: 760 });
      S.cue('page_flip', T.every + 0.2, { x: 1500 });
    },
    shots: [
      { at: T.want, name: 'the chapter card; the recipe arrives as a clipboard of twelve blank, numbered lines', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const d = MKA.drop(t, T.recipe - 0.1, 0.55, 900); if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a; board(c, null, { x: 520, y: 70, w: 760, h: 940 }); g.restore(); }
          c.fig('hero', { x: 1540, y: 1040, s: 0.74, face: -1, pose: t > T.recipe ? 'point' : 'explain', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.want + 1.8] });
          STAGE.chapterCard(c, T.want, T.want + 1.7, 'Build your own', { y: 230 });
        } },
      { at: T.s1, name: 'step 1: one repository, sorted by kind of video (the root README\'s six studios), one folder per production', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1300, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 0);
          MKA.card(g, 860, 70, 1000, 650, { title: 'README.md', titleMono: true }, (gg, x, y, w) => MKA.rows(gg, x, y + 10, w,
            MKA.STUDIOS.map((s, i) => ({ text: s.join(' '), sub: ['claude-film/', 'claude-game/', 'claude-youtube/', 'motion-graphics/', 'ai-film/', 'claude-blender/'][i], color: MKA.STUDIO_COL[i] })), { rh: 88, px: 48, n: 6 * seg(t, T.sorted - 0.2, T.sorted + 1.2) }));
          [['ai-film/d-word/', 900], ['claude-youtube/firstborn/', 1300]].forEach(([p, x], i) => { const u = seg(t, T.perProd + i * 0.3, T.perProd + 0.4 + i * 0.3); if (u > 0) { g.save(); g.globalAlpha *= u; g.translate(0, (1 - MKA.eo(u)) * 40); MK.chip(g, p, x, 830 + i * 110, { px: 44, color: '#E89A3A', align: 'left' }); g.restore(); } });
        } },
      { at: T.s2, name: 'step 2: SKILL.md, its description and routing table', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1300, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 1); const ld = t > T.desc - 0.1 && t < T.anyReq + 0.3, lr = t >= T.anyReq + 0.3;
          MKA.code(g, 860, 60, 1000, 960, { title: 'SKILL.md', px: 34, lines: [
            { text: '---', color: '#7E8796' }, { text: 'name: cines-engine', color: '#9FE0A8' }, { text: 'description: Production', lit: ld }, { text: '  handbook ... Use it for', lit: ld }, { text: '  any video job ...', lit: ld, color: ld ? '#FFE08A' : null }, { text: '---', color: '#7E8796' },
            { text: '## Pick the studio, then', color: '#F2C37A' }, { text: '   read its reference', color: '#F2C37A' },
            { text: 'claude-film/   claude-film.md', lit: lr }, { text: 'claude-game/   claude-game.md', lit: lr }, { text: 'claude-youtube/ ...', lit: lr }, { text: 'ai-film/       ai-film.md', lit: lr }] });
        } },
      { at: T.s3, name: 'step 3: one reference per studio, from finished work, with exact commands', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1300, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 2);
          MKA.card(g, 860, 70, 1000, 420, { title: 'references/claude-film.md', titleMono: true, titlePx: 40, k: seg(t, T.s3 + 0.2, T.s3 + 0.55) }, (gg, x, y, w) => MKA.rows(gg, x, y + 10, w,
            [{ text: '4. Sound in depth' }, { text: '6. QA practice, lessons and gotchas' }, { text: '7. Start a new Claude Film: checklist', lit: t > T.finished }], { rh: 96, px: 48 }));
          MKA.card(g, 860, 560, 1000, 420, { title: 'references/sound.md', titleMono: true, titlePx: 40, color: '#6E5893', k: seg(t, T.finished + 0.3, T.finished + 0.65) }, (gg, x, y, w) => MKA.rows(gg, x, y + 10, w,
            [{ text: '1. Tool setup', lit: t > T.exact }, { text: '4. earshot: how Claude listens' }, { text: '8. Mix and loudness' }], { rh: 96, px: 48 }));
        } },
      { at: T.s4, name: 'step 4: three small scripts', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1300, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 3);
          MKA.card(g, 860, 150, 1000, 520, { title: 'scripts/', titleMono: true, color: '#E89A3A', k: seg(t, T.s4, T.s4 + 0.35) }, (gg, x, y, w) => MKA.rows(gg, x, y + 20, w,
            [{ text: 'new_production.py', icon: 'file', mono: true, sub: '62 lines' }, { text: 'contact_sheet.py', icon: 'file', mono: true, sub: '53 lines' }, { text: 'canvas_render.js', icon: 'file', mono: true, sub: '45 lines' }], { rh: 120, px: 48, n: 3 * seg(t, T.s4 + 0.3, T.s4 + 1.4) }));
        } },
      { at: T.useful, name: 'contact_sheet.py runs on the D-Word; the sheet builds tile by tile', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 640 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#2B2F36' });
          MKA.code(g, 80, 50, 1760, 300, { title: 'contact_sheet.py', px: 36, typed: MKA.typed(t, T.useful + 0.1, 60), lines: [
            '$ python3 contact_sheet.py \\', '    D-WORD_final_v4_old-voices.mp4 sheet.jpg', { text: '12 frames -> sheet.jpg (1920x810)', color: '#9FE0A8', pause: 30 }] });
          MKA.sheet(g, 250, 420, 1420, { tiles: 12 * seg(t, T.useful + 1.6, T.page + 1.2), bare: true });
        } },
      { at: T.looks, name: 'that\'s how Claude looks at a film: the sheet lands on chapter 1\'s desk, by the headphones', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 800, y: 620 },
        draw(c) { const t = c.t; MKA.deskScene(c, { sheet: seg(t, T.looks, T.looks + 0.5), phones: 1, book: 1, hero: { turn: 0.5, look: [1, 0.3], expr: 'happy', nod: FILM.nod(t, [T.looks + 0.8]) * 0.4 } }); } },
      { at: T.s5, name: 'step 5: the way of working as ten icons; the Autopilot look board flashes up at "look"', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const names = ['brief', 'decisions', 'branch', 'look', 'build', 'check', 'sound', 'deliver', 'merge', 'teach'];
          const litAt = { brief: T.decide, decisions: T.decide, look: T.look, build: T.build, check: T.check };
          const fl = seg(t, T.look, T.look + 0.25) * (1 - seg(t, T.build + 0.2, T.build + 0.6));
          // the order: two rows of five, a dotted path through each, drawn as they arrive
          const pos = i => ({ x: 260 + (i % 5) * 320, y: i < 5 ? 270 : 590 });
          [0, 1].forEach(r => { const k = seg(t, T.s5 + 0.1 + r * 0.6, T.s5 + 0.9 + r * 0.6); g.save(); g.setLineDash([4, 30]); g.lineCap = 'round'; g.lineWidth = 14; g.strokeStyle = '#C9A57A';
            g.beginPath(); g.moveTo(260, pos(r * 5).y); g.lineTo(260 + 1280 * k, pos(r * 5).y); g.stroke(); g.restore(); });
          names.forEach((n, i) => { const u = seg(t, T.s5 + 0.15 + i * 0.12, T.s5 + 0.45 + i * 0.12); if (u <= 0) return; const p = pos(i), lit = litAt[n] != null && t > litAt[n];
            g.save(); g.globalAlpha *= u; MKA.icon(g, n, p.x, p.y + (1 - MKA.eo(u)) * -60 + (lit ? -12 : 0), lit ? 1.62 : 1.45, { lit }); g.restore(); });
          if (fl > 0) { const s = 0.7 + 0.3 * MKA.eo(fl); g.save(); g.globalAlpha *= Math.min(1, fl * 2); g.translate(960, 740); g.scale(s, s);
            MKA.rr(g, -400, -310, 800, 600, 10); MKA.fs(g, '#2E323A', 4.6); MK.drawImg(g, MK.img.a_autopilot, -380, -290, 760, 570, 'cover'); g.restore(); }
          c.fig('hero', { x: 1795, y: 1062, s: 0.62, face: -1, pose: t > T.check ? 'arms_up' : 'explain', expr: 'happy', turn: 0.4, look: [1, -0.5], blinks: [T.s5 + 1.2] });
        } },
      { at: T.s6, name: 'step 6: the picture built in code: FILM.renderAt(t)', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1300, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 5);
          MKA.code(g, 860, 90, 1000, 460, { title: 'claude-film/autopilot/film/FILM.md', px: 34, lines: ['Autopilot, a film by Osita Miles,', 'is code. FILM.renderAt(t) draws', 'any instant: the player scrubs,', 'and the exporter steps frames', 'at 24 fps.'] });
          const u = seg(t, T.s6 + 0.6, T.s6 + 1.0); if (u > 0) { g.save(); g.globalAlpha *= u; g.translate(0, (1 - MKA.eo(u)) * 30); MK.chip(g, 'FILM.renderAt(t)', 1360, 720, { px: 72, color: MKA.C.DARK, ink: '#FFE08A' }); g.restore(); }
        } },
      { at: T.seed, name: 'seed every random number: two renders of one frame, a difference of zero', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#CFE3E8' });
          MK.chip(g, 'FILM.rng(42)', 960, 110, { px: 56, color: MKA.C.DARK, ink: '#9FE0A8' });
          const a = seg(t, T.seed + 0.3, T.seed + 0.6), b = seg(t, T.seed + 0.9, T.seed + 1.2), d = seg(t, T.repeats - 0.1, T.repeats + 0.3);
          if (a > 0) { g.save(); g.globalAlpha *= a; seeded(c, 120, 200, 780, 440); MK.chip(g, 'render 1', 510, 700, { px: 48, color: MKA.C.TEAL }); g.restore(); }
          if (b > 0) { g.save(); g.globalAlpha *= b; seeded(c, 1020, 200, 780, 440); MK.chip(g, 'render 2', 1410, 700, { px: 48, color: MKA.C.TEAL }); g.restore(); }
          if (d > 0) { g.save(); g.globalAlpha *= d; MKA.rr(g, 660, 780, 600, 230, 16); MKA.fs(g, '#0D0F13', 4.6); MKA.text(g, 'difference', 960, 840, { px: 48, w: 800, align: 'center', color: '#9AA3B2' });
            MK.bigText(g, '0 pixels', 960, 968, { px: 92, color: '#9FE0A8' }); g.restore(); }
        } },
      { at: T.s7, name: 'step 7: the sound tools\' install lines, so Claude has ears', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.code(g, 70, 60, 1780, 560, { title: 'references/sound.md §1: tool setup', px: 34, typed: MKA.typed(t, T.s7 + 0.2, 110), lines: [
            '$ git clone https://github.com/Leonxlnx/earshot', '$ git clone https://github.com/0xShug0/audio.cpp', '$ git clone https://github.com/HamSanders/soundbox', '$ git clone https://github.com/Bodila51/opus-sound-layer'] });
          const u = seg(t, T.ears - 0.2, T.ears + 0.35); if (u > 0) { g.save(); g.translate(0, (1 - MKA.eo(u)) * -500); g.globalAlpha *= Math.min(1, u * 3); MKA.headphones(g, 1360, 860, 0.95, { label: 'earshot', px: 60 }); g.restore(); }
          c.fig('hero', { x: 430, y: 1070, s: 0.56, face: 1, pose: t > T.ears ? 'explain' : 'stand', expr: 'happy', turn: 0.45, look: [1, t > T.ears ? 0.1 : -0.6], blinks: [T.s7 + 0.9] });
        } },
      { at: T.s8, name: 'step 8: the paid services plugged into the studio wall; the keys locked in a box outside', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          // outside the building: the wall's edge, the sky and the grass, the locked box with the keys
          g.save(); g.beginPath(); g.rect(1420, 0, 500, 1080); g.clip(); MKA.sky(g); g.restore();
          g.fillStyle = '#E2C49B'; g.fillRect(1380, 0, 60, 1080); g.lineWidth = 4.6; g.strokeStyle = MKA.C.INK; g.beginPath(); g.moveTo(1380, 0); g.lineTo(1380, 1080); g.moveTo(1440, 0); g.lineTo(1440, 1080); g.stroke();
          const P = [['Higgsfield', 260, 300, '#3E9C72'], ['Gemini', 700, 300, '#4E8FCF'], ['ElevenLabs', 1130, 300, '#6E5893'], ['FrameThrower', 450, 640, '#E46F5E'], ['Google Drive', 930, 640, '#E89A3A']];
          P.forEach(([n, x, y, col], i) => MKA.plug(g, x, y, n, { k: seg(t, T.s8 + 0.4 + i * 0.3, T.s8 + 0.8 + i * 0.3), color: col, px: 48, dx: (i - 2) * 40 }));
          const lk = MKA.drop(t, T.keys + 0.2, 0.5, 700); if (lk.on) { g.save(); g.translate(0, lk.dy); g.globalAlpha *= lk.a; MKA.lockbox(g, 1665, 900, 0.9); MK.chip(g, 'keys', 1665, 690, { px: 48, color: '#6E5893' }); g.restore(); }
          c.fig('hero', { x: 1180, y: 1060, s: 0.5, face: 1, pose: t > T.keys ? 'point' : 'stand', expr: 'happy', turn: 0.4, look: [1, t > T.keys ? 0.1 : -0.7], blinks: [T.s8 + 1.4] });
        } },
      { at: T.quote, name: 'quote the cost first: Q15\'s quote; nothing paid runs without the author\'s go', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const u = seg(t, T.quote, T.quote + 0.4);
          g.save(); g.translate(0, (1 - MKA.eo(u)) * 600); g.translate(480, 440); g.rotate(-0.04); g.translate(-480, -440);
          MKA.card(g, 140, 120, 700, 640, { title: 'Q15 · the cost', color: '#E89A3A' }, (gg, x, y, w) => {
            MKA.text(gg, 'quoted', x + 50, y + 80, { px: 48, w: 800, color: '#6A7180' });
            MK.bigText(gg, '62.5', x + 50, y + 230, { px: 150, color: '#FFE08A', align: 'left' }); MKA.text(gg, 'credits', x + 400, y + 190, { px: 52, w: 900 });
            MKA.text(gg, 'in four steps:', x + 50, y + 330, { px: 44, w: 700, color: '#6A7180' });
            MKA.text(gg, '2.5 · 15 · 30 · 15', x + 50, y + 400, { px: 52, mono: true, w: 700 });
          }); g.restore();
          const q = seg(t, T.nothing - 0.1, T.nothing + 0.3);
          if (q > 0) { g.save(); g.globalAlpha *= Math.min(1, q * 3); g.translate((1 - MKA.eo(q)) * 500, 0);
            MKA.question(g, 960, 260, 820, { q: "Q15: the wide's take?", qPx: 48, options: [{ text: 'Go, 6 s (Recommended)' }], pick: t > T.go - 0.2 ? 0 : null, tap: seg(t, T.go - 0.2, T.go + 0.4) }); g.restore(); }
          c.fig('hero', { x: 1560, y: 1080, s: 0.5, face: -1, pose: t > T.go - 0.3 ? 'point' : 'think', expr: 'happy', turn: 0.4, look: [1, -0.8], blinks: [T.quote + 1.2] });
        } },
      { at: T.s10, name: 'steps 9 and 10: fresh reviewers score the work against the bar before the author sees it', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 600 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.card(g, 560, 50, 800, 200, { title: 'REVIEW_preview2.md', titleMono: true, titlePx: 40, k: seg(t, T.s10, T.s10 + 0.35) }, (gg, x, y, w) => MKA.text(gg, 'the bar: 7.5', x + w / 2, y + 56, { px: 48, w: 900, align: 'center', color: '#B23A30' }));
          REVIEW.forEach(([who, sc], i) => { const x = 420 + i * 540, u = seg(t, T.s10 + 0.6 + i * 0.5, T.s10 + 1.0 + i * 0.5);
            c.fig(who, { x, y: 1060, s: 0.62, face: i === 0 ? 1 : i === 2 ? -1 : 1, pose: u > 0 ? 'hold_card' : 'stand', expr: 'neutral', turn: 0.2, look: [0, 0], blinks: [T.s10 + 1.3 + i * 0.4] });
            if (u > 0) { g.save(); g.globalAlpha *= Math.min(1, u * 3); MK.chip(g, sc.toFixed(1), x, 420 - (1 - MKA.eo(u)) * 30, { px: 72, color: sc >= 7.5 ? MKA.C.GREEN : '#E89A3A' }); g.restore(); } });
        } },
      { at: T.s11, name: 'step 11: a team of agents, each owning its own files, guided by one team note', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.card(g, 510, 40, 900, 400, { title: 'team note', titleMono: true, k: seg(t, T.s11, T.s11 + 0.35) }, (gg, x, y, w) => MKA.rows(gg, x, y + 14, w, [{ text: 'paths' }, { text: 'rules' }, { text: 'who owns what', lit: t > T.owning }], { rh: 92, px: 50 }));
          AGENTS.forEach(([role, who], i) => { const x = 210 + i * 300, u = seg(t, T.s11 + 0.8 + i * 0.18, T.s11 + 1.1 + i * 0.18); if (u <= 0) return;
            c.fig(who, { x, y: 1060 + (1 - MKA.eo(u)) * 400, s: 0.48, face: i < 3 ? 1 : -1, pose: t > T.owning + i * 0.15 ? 'hold_card' : 'stand', expr: 'happy', turn: 0.2, look: [0, -0.4], blinks: [T.s11 + 2 + i * 0.3] });
            g.save(); g.globalAlpha *= u; MK.chip(g, role, x, 600, { px: 42, color: MKA.STUDIO_COL[i] }); g.restore(); });
        } },
      { at: T.s12, name: 'step 12: deliver, document, merge, teach: git show cf8ede1a --stat, the skill\'s files light', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          [['deliver', T.deliver], ['decisions', T.document], ['merge', T.merge], ['teach', T.teach]].forEach(([n, t0], i) => { const u = seg(t, t0 - 0.1, t0 + 0.2);
            g.save(); g.globalAlpha *= 0.35 + 0.65 * u; MKA.icon(g, n, 420 + i * 360, 160 - 8 * MKA.eo(u), 1.0, { lit: u > 0 }); g.restore(); });
          const lit = t > T.teach - 0.05;
          MKA.code(g, 80, 300, 1760, 640, { title: 'Claude Code', px: 34, typed: MKA.typed(t, T.s12 + 0.2, 70), lines: [
            '$ git show cf8ede1a --stat', { text: 'Skill: what Seven Days of No taught', color: '#F2C37A' },
            { text: ' .../cines-engine/references/claude-youtube.md | 37 +++', lit, color: lit ? '#FFE08A' : null }, { text: ' .claude/skills/cines-engine/references/sound.md | 11 +', lit, color: lit ? '#FFE08A' : null },
            ' claude-youtube/seven-days-of-no/README.md       |  2 +-', { text: ' 3 files changed, 49 insertions(+), 1 deletion(-)', color: '#9FE0A8' }] });
        } },
      { at: T.machine, name: 'Claude\'s machine is small: four cores, memory, a fan, an empty graphics slot (no numbers on screen)', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 800, y: 520 },
        draw(c) {
          const t = c.t; c.set('plain', { color: '#DCE3EA' });
          const pul = t0 => seg(t, t0, t0 + 0.3) * (0.75 + 0.25 * Math.sin((t - t0) * 8));
          MKA.machine(c.g, 760, 540, 1.25, { t, busy: t > T.cores, hlCores: t > T.cores && t < T.gb + 0.2 ? pul(T.cores) : 0, hlRam: t > T.gb && t < T.gpu ? pul(T.gb) : 0, hlSlot: t > T.gpu ? pul(T.gpu) : 0 });
          c.fig('hero', { x: 1560, y: 1060, s: 0.74, face: -1, pose: t > T.gpu + 0.3 ? 'think' : 'point', expr: t > T.gpu + 0.3 ? 'neutral' : 'happy', turn: 0.45, look: [1, 0.1], blinks: [T.machine + 1.5, T.gpu + 0.9] });
        } },
      { at: T.ifCopy, name: 'Copy this: step 12 glows; the book on the shelf gets one page thicker', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 900, y: 420 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          board(c, 11, { x: 70, y: 30, w: 760, h: 760, glow: 0.5 + 0.5 * Math.sin(t * 5) * seg(t, T.last, T.last + 0.3) });
          MKA.shelf(g, 960, 560, 880);
          [['a_th_ld', 975], ['a_th_7d', 1140], ['a_th_tp', 1570]].forEach(([im, x]) => { MKA.rr(g, x - 6, 448, 176, 112, 6); MKA.fs(g, '#FFFFFF', 3.4); MK.drawImg(g, MK.img[im], x, 454, 164, 100, 'cover'); });
          const pg = seg(t, T.every + 0.2, T.every + 0.6), bounce = Math.sin(pg * Math.PI) * 0.06;
          MKA.book(g, 1410, 560 - 200 * 0.7 - 8, 0.7 * (1 + bounce), { pages: 6 + Math.round(pg * 3) });
          if (pg > 0 && pg < 1) { g.save(); g.globalAlpha *= 1 - pg; MKA.star(g, 1520, 300 - pg * 120, 40); g.restore(); }
          MK.copyCard(c, 'After every film, teach the handbook.', T.last + 0.2, T.end);
        } },
    ],
  });
})();
