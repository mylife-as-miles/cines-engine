/* C04 · BUILD YOUR OWN ("Want your own? Here's the recipe." to "make the handbook better.")
   The recipe is a clipboard of twelve numbered lines. It arrives blank; beside every step (1 to 12) it stands at the left as a slim
   progress column, the step being told lit with its number large on an orange disc (the told lines as bars, ticks as they are
   done), while the step's own window fills x 470 to 1840 with the real file to copy; at the end it is read whole, in two columns of
   48 px, a small picture of each step before its line, and step 12 glows. The steps: the root README's six studios and a folder per
   production; the handbook itself (SKILL.md is the book: it opens on its description, and requests in the description's own words
   fly into it); the six references as tabs in the studio colours, claude-film.md lit with the two finished films it was written from
   and one of its exact commands, large; the three scripts; contact_sheet.py on the D-Word, its sheet landing on chapter 1's desk;
   the way of working as ten icons in two rows, the Autopilot look board held two seconds beside them; Autopilot's FILM.md
   (FILM.renderAt(t)) over a print of the film that a playhead scrubs through three of its frames; its seeding line (OTM.rng(seed))
   and two renders of one frame, a difference of zero; the sound tools' install lines, the headphones landing on the terminal; the
   paid services plugged into the studio wall (Higgsfield, fal, Gemini, ElevenLabs, FrameThrower), the keys locked outside; Q15's
   quote and the author's Go: a cursor rises from the author's chair and taps it, you only watch; three fresh reviewers (Claude Code
   windows with violet bars, MK.reviewer) whose bars rise and stop under the 7.5 line, the author's chair dim beyond (laid down as one
   layer, so the wall never shows through it); the six agents (MK.agent windows with teal role chips, as chapter 18) each taking their
   own folder, under one team note; git show cf8ede1a --stat with its two lessons lit; the small machine beside the outline of a big
   one, its four cores lit together (no numbers); the handbook on the shelf of five films grows one page thicker. Straight cuts
   inside the chapter (the orange wipe is only for chapter cards). Facts: research/03 §1.5, §2, §3.3, §4.1, §6; the files named. */
(function () {
  'use strict';
  const { W } = FILM.from(FILM.W('Want your own'));
  const { seg, clamp, lerp } = FILM;
  const eo = MKA.eo;
  MK.add({ a_sheet: 'out/media/a/c01_dw_sheet.jpg', a_autopilot: 'out/media/a/c04_autopilot_looks.jpg', a_otm_cast: 'out/media/a/c03_otm_cast.jpg',
    a_ap1: 'out/media/a/c04_ap_A1_counter.jpg', a_ap2: 'out/media/a/c04_ap_A2_mirror.jpg', a_ap3: 'out/media/a/c04_ap_A3_door.jpg' });
  const T = {
    want: W('Want your own'), recipe: W("Here's the recipe"),
    s1: W('Start with one repository'), sorted: W('sorted by kind'), perProd: W('one folder per production'),
    s2: W('Write a skill whose'), desc: W('description makes it'), anyReq: W('load on any video request'),
    s3: W('Write one reference per studio'), ref: W('reference per studio'), finished: W('only from finished work'), fin: W('finished work'), exact: W('exact commands'),
    s4: W('Ship a few small scripts'), useful: W('The most useful one'), page: W('single page of frames'),
    looks: W("That's how Claude looks"),
    s5: W('Write the way of working'), decide: W('decide'), look: W('look', { after: W('Write the way of working') }), build: W('build', { after: W('Write the way of working') }), check: W('check', { after: W('Write the way of working') }),
    s6: W('Build the picture in code'), code: W('code wherever'), seed: W('Seed every random number'), everyFrame: W('every frame repeats'), repeats: W('repeats exactly'), exactly: W('exactly', { after: W('repeats exactly') }),
    s7: W('Install the sound tools'), ears: W('has ears'),
    s8: W('Connect the paid services'), keys: W('keep every key'),
    quote: W('Quote the cost first'), nothing: W('Nothing paid runs'),
    s10: W('Have fresh reviewers'), judge: W('judge the work'), sees: W('author sees it'),
    s11: W('Split big jobs'), team: W('team of agents'), owning: W('each owning'),
    s12: W('And when a film is done'), deliver: W('deliver it'), document: W('document it'), merge: W('merge it'), teach: W('teach the skill'),
    machine: W("Claude's machine is small"), cores: W('four cores'), gb: W('fifteen gigabytes'), gpu: W('no graphics card'),
    ifCopy: W('If you copy one step'), last: W('copy the last'), every: W('Every film should'), handbook: W('handbook better'),
    end: FILM.W('Now the first film'),
  };
  T.goW = W('go', { after: T.nothing });   // the word "go" itself: the author's Go lands on it
  T.small = W('small', { after: T.machine });
  T.reqs = [W('any video request'), W('video request'), W('request', { after: T.anyReq })];

  // ---------------------------------------------------------------- the recipe's clipboard
  // twelve lines, each the real file to copy (read whole only in the last shot)
  const FILES = ['README.md + studios', 'SKILL.md', 'references/*.md', 'scripts/', 'SKILL.md: the way', 'film/FILM.md', 'sound.md',
    'SKILL.md: Keys', 'design/DECISIONS.md', 'design/REVIEW_*.md', 'claude-youtube.md', 'git show cf8ede1a'];
  const STEP_T = () => [T.s1, T.s2, T.s3, T.s4, T.s5, T.s6, T.s7, T.s8, T.quote, T.s10, T.s11, T.s12];
  const TICK_T = () => [T.perProd + 0.9, T.anyReq + 0.9, T.exact + 0.8, T.useful - 0.3, T.check + 0.6, T.seed - 0.3, T.ears + 0.6, T.keys + 0.9, T.goW + 0.5, T.sees + 0.4, T.owning + 0.9, T.teach + 0.6];
  const BOARD = { x: 80, y: 96, w: 340, h: 910 };   // the progress column beside a step (the step's window fills x 470 to 1840)
  function board(c, lit, o) {
    o = o || {}; const t = c.t, st = STEP_T(), tk = TICK_T();
    const done = tk.reduce((a, t0) => a + seg(t, t0, t0 + 0.35), 0);
    const items = FILES.map((f, i) => ({ text: f, show: seg(t, st[i] + 0.15, st[i] + 0.5) }));
    const B = Object.assign({}, BOARD, o);
    MKA.clipboard(c.g, B.x, B.y, B.w, B.h, { items, done, lit, glow: o.glow, slim: o.slim !== false && !o.cols, cols: o.cols, px: o.px, glyph: o.glyph, glyphR: o.glyphR });
  }
  // a window or card arriving: slides up 40 px and fades in over d s from t0
  const rise = (g, t, t0, d, fn) => { const u = seg(t, t0, t0 + (d || 0.35)); if (u <= 0) return; g.save(); g.globalAlpha *= Math.min(1, u * 2); g.translate(0, (1 - eo(u)) * 40); fn(u); g.restore(); };

  // two renders of one seeded frame: confetti placed by a seeded generator, you among it, eyes open
  function seeded(c, x, y, w, h) {
    const g = c.g, R = FILM.rng('confetti'); g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = '#F4C98E'; g.fillRect(x, y, w, h);
    const cols = ['#E46F5E', '#3A8594', '#FFE08A', '#8C6BC2', '#5BAA62'];
    for (let i = 0; i < 46; i++) { const px = x + R() * w, py = y + R() * h, r = 8 + R() * 14; g.beginPath(); g.arc(px, py, r, 0, 7); g.fillStyle = cols[Math.floor(R() * 5)]; g.fill(); g.lineWidth = 3; g.strokeStyle = '#1c1c1c'; g.stroke(); }
    c.fig('hero', { x: x + w / 2, y: y + h + 6, s: h / 900, face: 1, pose: 'arms_up', expr: 'proud', blink: 0, turn: 0, look: [0, -0.3] });
    g.restore(); MKA.rr(g, x, y, w, h, 6); MKA.fs(g, null, 4.6);
  }
  // the outline of a big machine (a tower with a large graphics card), dashed, for scale beside Claude's small one; k draws it in
  function bigTower(g, x, y, w, h, k) {
    if (k <= 0) return; g.save(); g.globalAlpha *= Math.min(1, k * 1.5); g.setLineDash([22, 16]); g.lineDashOffset = (1 - k) * 200; g.lineWidth = 6; g.strokeStyle = '#8E96A3';
    MKA.rr(g, x, y, w, h, 26); g.stroke();
    for (let i = 0; i < 3; i++) { MKA.rr(g, x + 50, y + 60 + i * 80, w - 100, 54, 8); g.stroke(); }   // drive bays
    MKA.rr(g, x + 40, y + h * 0.52, w - 80, 150, 12); g.stroke();   // a big graphics card
    for (let i = 0; i < 2; i++) { g.beginPath(); g.arc(x + 40 + (w - 80) * (0.3 + i * 0.4), y + h * 0.52 + 75, 52, 0, 7); g.stroke(); }
    g.restore();
  }
  const REV = [[MK.REVIEWERS[0], 7.2, 'firm'], [MK.REVIEWERS[1], 7.0, 'flat'], [MK.REVIEWERS[2], 7.4, 'neutral']];   // REVIEW_preview2.md: three rounds under 7.5
  const REFS = ['claude-film.md', 'claude-game.md', 'claude-youtube.md', 'motion-graphics.md', 'ai-film.md', 'claude-blender.md'];
  // a print of a film frame: a cream mount with a shadow (the film's own frames are prints in this film, never dark monitors)
  function print(g, im, x, y, w, h) {
    MKA.shadow(g, x - 14, y - 14, w + 28, h + 28, 10, 0.2); MKA.rr(g, x - 14, y - 14, w + 28, h + 28, 10); MKA.fs(g, '#F3E3C8', 4.6);
    MK.drawImg(g, MK.img[im], x, y, w, h, 'cover'); g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.4; g.strokeStyle = MKA.C.INK; g.stroke();
  }
  // the finished recipe's small pictures: what each step showed (g, step i, centre, radius)
  function stepGlyph(g, i, x, y, r) {
    const k = r / 70, icon = n => MKA.icon(g, n, x, y, k);
    if (i === 0) { g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); MKA.fs(g, '#FFFDF6', 2.4); g.translate(x, y + 2); g.scale(r / 30, r / 30); MKA.fileIcon(g, 0, 0, 'folder'); g.restore(); }
    else if (i === 1) icon('teach');
    else if (i === 2) { g.beginPath(); g.arc(x, y, r, 0, 7); MKA.fs(g, '#FFFDF6', 2.4); for (let j = 0; j < 3; j++) { MKA.rr(g, x - r * 0.55, y - r * 0.5 + j * r * 0.36, r * 1.1, r * 0.28, 3); MKA.fs(g, MKA.STUDIO_COL[j * 2], 1.6); } }
    else if (i === 3) { g.beginPath(); g.arc(x, y, r, 0, 7); MKA.fs(g, '#FFFDF6', 2.4); MKA.rr(g, x - r * 0.62, y - r * 0.4, r * 1.24, r * 0.8, 3); MKA.fs(g, '#1A1C22', 1.6);
      for (let j = 0; j < 12; j++) { g.fillStyle = ['#C9785A', '#8A5A4A', '#B48C5E'][j % 3]; g.fillRect(x - r * 0.56 + (j % 4) * r * 0.29, y - r * 0.34 + Math.floor(j / 4) * r * 0.24, r * 0.25, r * 0.2); } }
    else if (i === 7) { g.beginPath(); g.arc(x, y, r, 0, 7); MKA.fs(g, '#FFFDF6', 2.4); MKA.lockbox(g, x, y + r * 0.3, r / 210); }
    else if (i === 10) { g.beginPath(); g.arc(x, y, r, 0, 7); MKA.fs(g, '#FFFDF6', 2.4); [-1, 0, 1].forEach(j => { MKA.rr(g, x + j * r * 0.5 - r * 0.24, y - r * 0.2 + Math.abs(j) * r * 0.12, r * 0.48, r * 0.4, 3); MKA.fs(g, '#1F232B', 1.4); }); }
    else icon(['', '', '', '', 'look', 'build', 'sound', '', 'decisions', 'check', '', 'merge'][i]);
  }

  FILM.seq({
    id: 'C04', title: 'Build your own', chapter: 'Build your own', from: T.want,
    sound(S) {
      S.cue('card_land_2', T.recipe + 0.1, { x: 900 });
      TICK_T().forEach(t0 => S.cue('silent_click', t0 + 0.1, { x: 250 }));
      S.cue('whoosh', T.s2 + 0.05, { x: 1150 }); S.cue('page_flip', T.desc + 0.05, { x: 1150 });
      T.reqs.forEach((t0, i) => S.cue('pop', t0 + 0.02, { x: 690 + i * 465 }));
      REFS.forEach((_, i) => S.cue('silent_click', T.ref + i * 0.13, { x: 800 + (i % 2) * 700 }));
      S.cue('ding', T.exact + 0.05, { x: 1400 });
      S.cue('typing', T.useful + 0.1, { x: 960 });
      S.cue('thud', T.looks + 0.4, { x: 660 });
      S.cue('whoosh', T.look + 0.05, { x: 1080 });
      S.cue('ding', T.repeats + 0.2, { x: 960 });
      S.cue('typing', T.s7 + 0.2, { x: 800 }); S.cue('thud', T.ears + 0.35, { x: 1300 });
      S.cue('click', T.s8 + 0.7, { x: 300 }); S.cue('click', T.s8 + 1.1, { x: 700 }); S.cue('lock', T.keys + 0.6, { x: 1650 });
      S.cue('receipt', T.quote + 0.1, { x: 500 }); S.cue('click', T.goW, { x: 1560 });
      S.cue('footsteps', T.s10 + 0.1, { x: 700, n: 3 });
      S.cue('typing', T.s12 + 0.2, { x: 960 });
      S.cue('engine_idle', T.machine + 0.3, { x: 800 });
      S.cue('page_flip', T.handbook + 0.05, { x: 1430 });
    },
    shots: [
      { at: T.want, name: 'the chapter card; the recipe arrives as a clipboard of twelve blank, numbered lines', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const d = MKA.drop(t, T.recipe, 0.55, 900); if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a; board(c, null, { x: 520, y: 110, w: 760, h: 860, slim: true }); g.restore(); }
          c.fig('hero', { x: 1540, y: 1012, s: 0.74, face: -1, pose: t > T.recipe + 0.2 ? 'point' : 'explain', expr: t > T.recipe + 0.2 ? 'proud' : 'neutral', turn: 0.45, look: [1, 0], blinks: [T.want + 1.8] });
          STAGE.chapterCard(c, T.want, T.want + 1.7, 'Build your own', { y: 230 });
        } },
      { at: T.s1, name: 'step 1: one repository, sorted by kind of video (the root README\'s six studios), one folder per production', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 0);
          const folders = ['claude-film/', 'claude-game/', 'claude-youtube/', 'motion-graphics/', 'ai-film/', 'claude-blender/'], n = 6 * seg(t, T.sorted, T.sorted + 1.2);
          rise(g, t, T.s1 + 0.1, 0.35, () => MKA.card(g, 470, 80, 1340, 650, { title: 'README.md', titleMono: true, titlePx: 52 }, (gg, x, y, w) => {
            MKA.STUDIOS.forEach((st, i) => { const a = clamp(n - i, 0, 1); if (a <= 0) return; const ry = y + 22 + i * 88;
              gg.save(); gg.globalAlpha *= a; MKA.rr(gg, x + 34, ry + 18, 22, 52, 6); MKA.fs(gg, MKA.STUDIO_COL[i], 3);
              MKA.text(gg, st.join(' '), x + 80, ry + 46, { px: 48, w: 800, color: '#2D3340' });
              MKA.text(gg, folders[i], x + w - 40, ry + 46, { px: 48, mono: true, align: 'right', color: MKA.STUDIO_COL[i] === '#FFE08A' ? '#6A7180' : '#4A5160' }); gg.restore(); });
          }));
          [['ai-film/d-word/', 520], ['claude-youtube/firstborn/', 1010]].forEach(([p, x], i) => rise(g, t, T.perProd + i * 0.3, 0.4, () => {
            MKA.fileIcon(g, x - 26, 850, 'folder'); MK.chip(g, p, x, 850, { px: 48, color: '#E89A3A', align: 'left' }); }));
        } },
      { at: T.s2, name: 'step 2: the handbook itself: SKILL.md is the book; it opens on its description; requests in its own words fly in', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 1);
          const d = MKA.drop(t, T.s2, 0.5, 700), op = seg(t, T.desc, T.desc + 0.45), lit = t > T.desc + 0.45;
          // each request lands in the book: a small pulse
          const pulse = T.reqs.reduce((a, t0) => a + Math.sin(clamp((t - t0 - 0.55) / 0.3, 0, 1) * Math.PI) * 0.035, 0);
          if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a;
            MK.book(g, 1155, 450, lerp(1.0, 0.78, eo(op)) * (1 + pulse), { open: op,
              left: (gg, x, y, w, h) => { MKA.text(gg, 'SKILL.md', x + w / 2, y + 92, { px: 82, mono: true, w: 700, align: 'center', color: '#2D3340' });
                MKA.text(gg, '---', x + 60, y + 190, { px: 50, mono: true, color: '#9AA3B2' }); MKA.text(gg, 'name: cines-engine', x + 60, y + 262, { px: 50, mono: true, color: '#3E7E5A', maxW: w - 100 }); },
              right: (gg, x, y, w, h) => { MKA.text(gg, 'description:', x + 50, y + 84, { px: 50, mono: true, color: '#6A7180' });
                if (lit) { MKA.rr(gg, x + 30, y + 146, w - 60, 196, 14); gg.fillStyle = '#FFE3B8'; gg.fill(); gg.lineWidth = 4; gg.strokeStyle = MKA.C.ORANGE; gg.stroke(); }
                MKA.text(gg, 'Use it for any', x + 56, y + 200, { px: 68, w: 900, color: '#2D3340', maxW: w - 100 }); MKA.text(gg, 'video job ...', x + 56, y + 288, { px: 68, w: 900, color: '#2D3340', maxW: w - 100 }); } });
            g.restore(); }
          // requests, in the description's own words, fly up into the book
          ['a trailer', 'a YouTube Short', 'an ad'].forEach((q, i) => { const t0 = T.reqs[i], a = seg(t, t0, t0 + 0.2), f = seg(t, t0 + 0.55, t0 + 0.95); if (a <= 0 || f >= 1) return;
            const x0 = 690 + i * 465, x = lerp(x0, 1155, eo(f)), y = lerp(880, 470, eo(f)); g.save(); g.globalAlpha *= a * (1 - f * f); g.translate(x, y); g.scale(1 - 0.5 * f, 1 - 0.5 * f);
            MK.chip(g, q, 0, 0, { px: 48, color: MKA.C.TEAL }); g.restore(); });
        } },
      { at: T.s3, name: 'step 3: one reference per studio (six tabs in the door colours), written from finished films, with exact commands', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 2);
          const fin = seg(t, T.finished, T.finished + 0.35);
          REFS.forEach((n, i) => { const x = 470 + (i % 2) * 680, y = 80 + Math.floor(i / 2) * 112, lit = i === 0 && fin > 0;
            rise(g, t, T.ref + i * 0.13, 0.3, () => { g.save(); if (i > 0) g.globalAlpha *= 1 - 0.55 * fin;
              MKA.shadow(g, x, y, 660, 96, 14, 0.16); MKA.rr(g, x, y, 660, 96, 14); MKA.fs(g, lit ? '#FFE3B8' : MKA.C.PAPER, lit ? 0 : 4);
              if (lit) { g.lineWidth = 7; g.strokeStyle = MKA.C.ORANGE; g.stroke(); }
              g.save(); MKA.rr(g, x, y, 660, 96, 14); g.clip(); g.fillStyle = MKA.STUDIO_COL[i]; g.fillRect(x, y, 34, 96); g.restore();
              MKA.text(g, n, x + 66, y + 50, { px: 48, w: 800, color: '#2D3340', maxW: 580 }); g.restore(); }); });
          // the finished films it was written from (Autopilot, One Too Many), each with its tick
          [['a_autopilot', 430], ['a_otm_cast', 722]].forEach(([im, y], i) => rise(g, t, T.finished + 0.1 + i * 0.2, 0.35, () => {
            MK.screen(g, im, 480, y, 410, 230, { bezel: 'frame', fit: 'cover' });
            const tk = seg(t, T.fin + i * 0.15, T.fin + 0.3 + i * 0.15); if (tk > 0) { g.beginPath(); g.arc(862, y + 18, 38, 0, 7); MKA.fs(g, '#FFFFFF', 4); MK.tickMark(g, 862, y + 22, 24 * Math.min(1, tk * 1.4)); } }));
          MKA.arrow(g, 910, 720, 948, 720, seg(t, T.fin + 0.3, T.fin + 0.6), { head: 22, w: 8 });
          // claude-film.md open on its tools: one exact command, lit and large
          const ex = seg(t, T.exact, T.exact + 0.35), e = eo(ex);
          rise(g, t, T.finished + 0.5, 0.35, () => MKA.code(g, 960, 430, 850, 440, { title: 'references/claude-film.md', titlePx: 38, px: 34, lines: [
            { text: '## 3. Every tool', color: '#F2C37A' }, { text: 'strip.js: contact sheet of a sequence', color: '#9AA3B2' },
            { text: 'node tools/strip.js Q05 1', px: lerp(34, 48, e), lit: ex > 0, color: ex > 0 ? '#FFE08A' : '#E8ECF2', w: 700 },
            { text: 'frame.js: one full-resolution frame', color: '#9AA3B2' }, { text: 'node tools/frame.js Q05 45.6', color: '#E8ECF2' }] }));
        } },
      { at: T.s4, name: 'step 4: three small scripts', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 3);
          MKA.card(g, 470, 170, 1340, 520, { title: 'scripts/', titleMono: true, titlePx: 52, color: '#E89A3A', k: seg(t, T.s4, T.s4 + 0.35) }, (gg, x, y, w) => MKA.rows(gg, x, y + 20, w,
            [{ text: 'new_production.py', icon: 'file', mono: true, sub: '62 lines' }, { text: 'contact_sheet.py', icon: 'file', mono: true, sub: '53 lines' }, { text: 'canvas_render.js', icon: 'file', mono: true, sub: '45 lines' }], { rh: 120, px: 52, subPx: 48, n: 3 * seg(t, T.s4 + 0.3, T.s4 + 1.4) }));
        } },
      { at: T.useful, name: 'contact_sheet.py runs on the D-Word; the sheet builds tile by tile', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#2B2F36' });
          MKA.code(g, 110, 80, 1700, 300, { title: 'contact_sheet.py', titlePx: 38, px: 48, typed: MKA.typed(t, T.useful + 0.1, 60), lines: [
            '$ python3 contact_sheet.py \\', '    D-WORD_final_v4_old-voices.mp4 sheet.jpg', { text: '12 frames -> sheet.jpg (1920x810)', color: '#9FE0A8', px: 40, pause: 30 }] });
          MKA.sheet(g, 310, 420, 1300, { tiles: 12 * seg(t, T.useful + 1.6, T.page + 1.2), bare: true });
        } },
      { at: T.looks, name: 'that\'s how Claude looks at a film: the sheet lands on chapter 1\'s desk, by the headphones', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 900, y: 620 },
        draw(c) { const t = c.t; MKA.deskScene(c, { sheet: seg(t, T.looks, T.looks + 0.5), phones: 1, book: 1, hero: { x: 240, turn: 0.5, look: [1, 0.4], expr: t > T.looks + 0.6 ? 'proud' : 'neutral', nod: FILM.nod(t, [T.looks + 0.8]) * 0.4, blinks: [T.looks + 1.6] } }); } },
      { at: T.s5, name: 'step 5: the way of working in order, ten icons in a row; the Autopilot look board held under "look"', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const names = ['brief', 'decisions', 'branch', 'look', 'build', 'check', 'sound', 'deliver', 'merge', 'teach'];
          const litAt = { brief: T.decide, decisions: T.decide, look: T.look, build: T.build, check: T.check };
          const X = i => 168 + i * 176, Y = 240;
          const k = seg(t, T.s5 + 0.1, T.s5 + 1.2); g.save(); g.setLineDash([4, 30]); g.lineCap = 'round'; g.lineWidth = 14; g.strokeStyle = '#C9A57A';
          g.beginPath(); g.moveTo(X(0), Y); g.lineTo(X(0) + (X(9) - X(0)) * k, Y); g.stroke(); g.restore();
          names.forEach((n, i) => { const u = seg(t, T.s5 + 0.15 + i * 0.1, T.s5 + 0.45 + i * 0.1); if (u <= 0) return; const lu = litAt[n] != null ? seg(t, litAt[n], litAt[n] + 0.25) : 0;
            g.save(); g.globalAlpha *= u; MKA.icon(g, n, X(i), Y + (1 - eo(u)) * -60 - 10 * lu, 1.0 + 0.15 * lu, { lit: lu > 0 }); g.restore(); });
          // the Autopilot look board: up on "look", held two seconds, below the row (it covers no icon)
          const fl = seg(t, T.look, T.look + 0.3) * (1 - seg(t, T.look + 2.0, T.look + 2.3));
          if (fl > 0) { const s = 0.8 + 0.2 * eo(fl); g.save(); g.globalAlpha *= Math.min(1, fl * 2); g.translate(1080, 690); g.scale(s, s);
            MKA.arrow(g, -330, -340, -330, -268, 1, { head: 20, w: 8 });
            MKA.rr(g, -380, -260, 760, 560, 10); MKA.fs(g, '#2E323A', 4.6); MK.drawImg(g, MK.img.a_autopilot, -362, -242, 724, 524, 'cover'); g.restore(); }
          const pz = t > T.check ? 'thumbs_up' : t > T.look ? 'point' : 'explain';
          c.fig('hero', { x: 330, y: 1012, s: 0.62, face: 1, pose: pz, expr: t > T.check + 0.1 ? 'proud' : t > T.look ? 'surprised' : 'neutral', turn: 0.4, look: t > T.look && t < T.check ? [1, 0.1] : [0.5, -0.9], blinks: [T.s5 + 1.2, T.decide + 0.4] });
        } },
      { at: T.s6, name: 'step 6: the picture built in code: Autopilot\'s FILM.md, FILM.renderAt(t)', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); board(c, 5);
          MKA.code(g, 470, 100, 1340, 420, { title: 'claude-film/autopilot/film/FILM.md', titlePx: 38, px: 34, lines: [{ text: 'Autopilot, a film by Osita Miles, is code.', color: '#C9D1DC' },
            { text: 'FILM.renderAt(t) draws any instant:', px: 48, lit: t > T.code, color: '#FFE08A', w: 700 }, { text: 'the player scrubs, and the exporter', color: '#C9D1DC' }, { text: 'steps frames at 24 fps.', color: '#C9D1DC' }] });
          rise(g, t, T.code, 0.4, () => MK.chip(g, 'FILM.renderAt(t)', 1140, 760, { px: 72, color: MKA.C.DARK, ink: '#FFE08A' }));
        } },
      { at: T.seed, name: 'seed every random number: Autopilot\'s own line (OTM.rng(seed)); two renders of one frame, a difference of zero', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#CFE3E8' });
          MKA.code(g, 460, 82, 1000, 210, { px: 40, lines: [{ text: 'never use Math.random or Date.', color: '#9AA3B2' }, { text: 'Use OTM.rng(seed)', px: 60, lit: true, color: '#9FE0A8', w: 700 }] });
          const a = seg(t, T.seed + 0.3, T.seed + 0.6), b = seg(t, T.everyFrame, T.everyFrame + 0.3), q = seg(t, T.repeats, T.repeats + 0.3), d = seg(t, T.exactly, T.exactly + 0.35);
          if (a > 0) { g.save(); g.globalAlpha *= a; seeded(c, 120, 330, 780, 420); g.restore(); }
          if (b > 0) { g.save(); g.globalAlpha *= b; seeded(c, 1020, 330, 780, 420); g.restore(); }
          if (q > 0) { g.save(); g.globalAlpha *= q; [-22, 22].forEach(dy => { MKA.rr(g, 925, 540 + dy - 11, 70, 22, 8); MKA.fs(g, '#FFFFFF', 4.6); }); g.restore(); }
          if (d > 0) { g.save(); g.globalAlpha *= d; g.translate(0, (1 - eo(d)) * 30); MKA.rr(g, 660, 800, 600, 200, 16); MKA.fs(g, '#0D0F13', 4.6); MKA.text(g, 'difference', 960, 850, { px: 48, w: 800, align: 'center', color: '#9AA3B2' });
            MK.bigText(g, '0 pixels', 960, 950, { px: 84, color: '#9FE0A8' }); g.restore(); }
        } },
      { at: T.s7, name: 'step 7: the sound tools\' install lines, so Claude has ears; the headphones land on the terminal', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.code(g, 80, 340, 1440, 350, { title: 'references/sound.md: tool setup', titlePx: 38, px: 34, typed: MKA.typed(t, T.s7 + 0.2, 110), lines: [
            { text: '$ git clone https://github.com/Leonxlnx/earshot', px: 46, lit: t > T.ears, w: 700 }, '$ git clone https://github.com/0xShug0/audio.cpp', '$ git clone https://github.com/HamSanders/soundbox', '$ git clone https://github.com/Bodila51/opus-sound-layer'] });
          const u = seg(t, T.ears, T.ears + 0.45); if (u > 0) { const y = u < 0.75 ? -(1 - Math.pow(u / 0.75, 2)) * 520 : Math.sin((u - 0.75) / 0.25 * Math.PI) * -12;
            g.save(); g.translate(0, y); g.globalAlpha *= Math.min(1, u * 4); MK.headphones(g, 1300, 183, 0.6, { anchor: 'top' }); g.restore();
            g.save(); g.globalAlpha *= seg(t, T.ears + 0.4, T.ears + 0.7); MK.chip(g, 'earshot', 1300, 126, { px: 48, color: MKA.C.ORANGE }); g.restore(); }
          c.fig('hero', { x: 1710, y: 1012, s: 0.6, face: -1, pose: t > T.ears + 0.4 ? 'explain' : 'stand', expr: t > T.ears + 0.4 ? 'proud' : 'neutral', turn: 0.45, look: t > T.ears ? [1, -0.5] : [1, -0.2], blinks: [T.s7 + 0.9] });
        } },
      { at: T.s8, name: 'step 8: the paid services plugged into the studio wall; the keys locked in a box outside', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          // outside the building: the wall's edge, the sky and the grass, the locked box with the keys
          g.save(); g.beginPath(); g.rect(1420, 0, 500, 1080); g.clip(); MKA.sky(g); g.restore();
          g.fillStyle = '#E2C49B'; g.fillRect(1380, 0, 60, 1080); g.lineWidth = 4.6; g.strokeStyle = MKA.C.INK; g.beginPath(); g.moveTo(1380, 0); g.lineTo(1380, 1080); g.moveTo(1440, 0); g.lineTo(1440, 1080); g.stroke();
          // research/03 §3.3: the services that cost money (Google Drive, used for sharing, is not one)
          const P = [['Higgsfield', 260, 300, '#3E9C72'], ['fal', 660, 300, '#8C6BC2'], ['Gemini', 1060, 300, '#4E8FCF'], ['ElevenLabs', 460, 640, '#6E5893'], ['FrameThrower', 860, 640, '#E46F5E']];
          P.forEach(([n, x, y, col], i) => MKA.plug(g, x, y, n, { k: seg(t, T.s8 + 0.4 + i * 0.3, T.s8 + 0.8 + i * 0.3), color: col, px: 48, dx: (i - 2) * 40 }));
          const lk = MKA.drop(t, T.keys + 0.2, 0.5, 700); if (lk.on) { g.save(); g.translate(0, lk.dy); g.globalAlpha *= lk.a; MKA.lockbox(g, 1665, 900, 0.9); MK.chip(g, 'keys', 1665, 690, { px: 48, color: '#6E5893' }); g.restore(); }
          c.fig('hero', { x: 1250, y: 1012, s: 0.5, face: 1, pose: t > T.keys + 0.3 ? 'point' : 'stand', expr: t > T.keys + 0.3 ? 'proud' : 'neutral', turn: 0.4, look: t > T.keys ? [1, 0.1] : [-0.6, -0.7], blinks: [T.s8 + 1.4] });
        } },
      { at: T.quote, name: 'quote the cost first: Q15\'s quote; the author\'s Go is a cursor from their chair, on "go"; you watch', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const u = seg(t, T.quote, T.quote + 0.4);
          g.save(); g.translate(0, (1 - eo(u)) * 600); g.translate(480, 440); g.rotate(-0.04); g.translate(-480, -440);
          MKA.card(g, 140, 120, 700, 640, { title: 'Q15 · the cost', color: '#E89A3A' }, (gg, x, y, w) => {
            MKA.text(gg, 'quoted', x + 50, y + 80, { px: 48, w: 800, color: '#6A7180' });
            MK.bigText(gg, '62.5', x + 50, y + 230, { px: 150, color: '#FFE08A', align: 'left' }); MKA.text(gg, 'credits', x + 400, y + 190, { px: 52, w: 900 });
            MKA.text(gg, 'in four steps:', x + 50, y + 330, { px: 48, w: 700, color: '#6A7180' });
            MKA.text(gg, '2.5 · 15 · 30 · 15', x + 50, y + 410, { px: 52, mono: true, w: 700 });
          }); g.restore();
          // the author's chair, empty; the question waits above it until their Go
          MK.chair(g, 1560, 990, 0.62, {});
          const q = seg(t, T.nothing, T.nothing + 0.35), picked = t >= T.goW;
          if (q > 0) { g.save(); g.globalAlpha *= Math.min(1, q * 3); g.translate((1 - eo(q)) * 500, 0);
            MKA.question(g, 960, 200, 820, { q: "Q15: the wide's take?", qPx: 48, options: [{ text: 'Go, 6 s (Recommended)' }], pick: picked ? 0 : null, tap: seg(t, T.goW, T.goW + 0.5) }); g.restore(); }
          MK.cursorTap(g, 1600, 378, t, T.goW, { lead: 0.8, hold: 0.55, dx: -40, dy: 290, s: 1.1, color: MKA.C.TEAL });
          c.fig('hero', { x: 1130, y: 1012, s: 0.52, face: 1, pose: t > T.goW + 0.2 ? 'stand' : 'think', expr: t > T.goW + 0.2 ? 'proud' : 'neutral', turn: 0.4, look: [0.7, -0.8], nod: FILM.nod(t, [T.goW + 0.25]) * 0.5, blinks: [T.quote + 1.2] });
        } },
      { at: T.s10, name: 'step 10: three fresh reviewers (the film\'s faces) judge first: their bars rise and stop under the 7.5 line; the author\'s chair waits, dim', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 600 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const X0 = 160, X1 = 1160, Y0 = 740, yv = v => Y0 - (v - 6) * 300;
          const ax = seg(t, T.s10 + 0.2, T.s10 + 0.6); g.save(); g.globalAlpha *= ax; g.beginPath(); g.moveTo(X0, Y0); g.lineTo(X1, Y0); g.lineWidth = 4.6; g.strokeStyle = MKA.C.INK; g.stroke(); g.restore();
          const bl = seg(t, T.judge, T.judge + 0.4);
          if (bl > 0) { g.save(); g.globalAlpha *= bl; g.setLineDash([26, 16]); g.beginPath(); g.moveTo(X0, yv(7.5)); g.lineTo(X0 + (X1 - X0) * eo(bl), yv(7.5)); g.lineWidth = 8; g.strokeStyle = '#4E9A5B'; g.stroke(); g.setLineDash([]);
            MKA.text(g, 'pass 7.5', X0 + 10, yv(7.5) - 46, { px: 48, w: 900, color: '#3E7E4A' }); g.restore(); }
          REV.forEach(([who, v, ex], i) => { const x = 330 + i * 340, ap = seg(t, T.s10 + 0.25 + i * 0.2, T.s10 + 0.6 + i * 0.2);
            const k = seg(t, T.judge + 0.15 + i * 0.3, T.judge + 0.75 + i * 0.3); if (k > 0) { const top = lerp(Y0, yv(v), eo(k));
              MKA.rr(g, x - 85, top, 170, Y0 - top, 10); MKA.fs(g, '#E9A46A', 4.6);
              if (k > 0.6) { g.save(); g.globalAlpha *= seg(k, 0.6, 1); MKA.text(g, v.toFixed(1), x, top + 50, { px: 56, w: 900, align: 'center', color: '#FFFFFF', outline: 9 }); g.restore(); } }
            if (ap > 0) { g.save(); g.globalAlpha *= ap; g.translate(0, (1 - eo(ap)) * 40); MK.reviewer(g, who, x, 886, 1.0, { expr: t > T.judge + 0.75 + i * 0.3 ? ex : 'neutral', look: [0, -0.7] }); g.restore(); } });
          // beyond: the author's chair, dim: they have not seen it yet
          MK.chair(g, 1560, 990, 0.85, { dim: 0.6 });
        } },
      { at: T.s11, name: 'step 11: a team of agents (the film\'s six, as chapter 18), each taking its own folder, guided by one team note', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.card(g, 100, 120, 580, 470, { title: 'team note', k: seg(t, T.s11, T.s11 + 0.35) }, (gg, x, y, w) => MKA.rows(gg, x, y + 20, w, [{ text: 'paths' }, { text: 'rules' }, { text: 'who owns what', lit: t > T.owning }], { rh: 110, px: 52 }));
          MK.agentFaces.forEach((a, i) => { const x = 950 + (i % 3) * 360, y = 300 + Math.floor(i / 3) * 400, u = seg(t, T.team + i * 0.16, T.team + 0.35 + i * 0.16); if (u <= 0) return;
            g.save(); g.globalAlpha *= Math.min(1, u * 2); g.translate(0, (1 - eo(u)) * 40);
            MK.agent(g, a.who, x, y, 90, a.role, { px: 46, look: [(420 - x) / 1400, 0], expr: 'neutral' });
            const f = seg(t, T.owning + i * 0.1, T.owning + 0.3 + i * 0.1); if (f > 0) { g.save(); g.globalAlpha *= f; g.translate(x + 112, y - 70 - (1 - eo(f)) * 30); g.scale(2, 2); MKA.fileIcon(g, 0, 0, 'folder'); g.restore(); }
            g.restore(); });
          c.fig('hero', { x: 390, y: 1012, s: 0.45, face: 1, pose: t > T.owning ? 'explain' : 'stand', expr: t > T.owning + 0.3 ? 'proud' : 'neutral', turn: 0.45, look: [1, -0.4], blinks: [T.s11 + 1.5] });
        } },
      { at: T.s12, name: 'step 12: deliver, document, merge, teach: git show cf8ede1a --stat, the skill\'s two lessons lit', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          [['deliver', T.deliver], ['decisions', T.document], ['merge', T.merge], ['teach', T.teach]].forEach(([n, t0], i) => { const u = seg(t, t0, t0 + 0.25);
            g.save(); g.globalAlpha *= 0.35 + 0.65 * u; MKA.icon(g, n, 420 + i * 360, 170 - 8 * eo(u), 1.0, { lit: u > 0 }); g.restore(); });
          const lit = t > T.teach;
          MKA.code(g, 100, 300, 1720, 640, { title: 'Claude Code', titlePx: 38, px: 34, typed: MKA.typed(t, T.s12 + 0.2, 70), lines: [
            '$ git show cf8ede1a --stat', { text: 'Skill: what Seven Days of No taught', color: '#F2C37A' },
            { text: ' .../cines-engine/references/claude-youtube.md | 37 +++', px: 44, lit, color: lit ? '#FFE08A' : null, w: 700 }, { text: ' .claude/skills/cines-engine/references/sound.md | 11 +', px: 44, lit, color: lit ? '#FFE08A' : null, w: 700 },
            ' claude-youtube/seven-days-of-no/README.md       |  2 +-', { text: ' 3 files changed, 49 insertions(+), 1 deletion(-)', color: '#9FE0A8' }] });
        } },
      { at: T.machine, name: 'Claude\'s machine is small: it shrinks beside the outline of a big one; four cores light together, the memory, the empty graphics slot (no numbers)', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 900, y: 560 },
        draw(c) {
          const t = c.t; c.set('plain', { color: '#DCE3EA' });
          const sm = eo(seg(t, T.small, T.small + 0.6)), pul = t0 => seg(t, t0, t0 + 0.3) * (0.75 + 0.25 * Math.sin((t - t0) * 8));
          bigTower(c.g, 1170, 130, 470, 870, seg(t, T.small, T.small + 0.7));
          MKA.machine(c.g, lerp(900, 760, sm), lerp(560, 760, sm), lerp(1.0, 0.6, sm), { t, coresLit: seg(t, T.cores, T.cores + 0.25), hlRam: t > T.gb && t < T.gpu ? pul(T.gb) : 0, hlSlot: t > T.gpu ? pul(T.gpu) : 0 });
          c.fig('hero', { x: 270, y: 1012, s: 0.7, face: 1, pose: t > T.gpu + 0.3 ? 'shrug' : t > T.small ? 'point' : 'stand', expr: t > T.gpu + 0.3 ? 'worried' : t > T.small ? 'surprised' : 'neutral', turn: 0.45, look: [1, 0.1], blinks: [T.machine + 1.0, T.gb + 0.6] });
        } },
      { at: T.ifCopy, name: 'Copy this: the whole recipe, read in two columns; step 12 glows', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 400 },
        draw(c) {
          const t = c.t; MKA.studio(c);
          board(c, 11, { x: 100, y: 100, w: 1720, h: 700, cols: 2, px: 48, glow: 0.5 + 0.5 * Math.sin(t * 5) * seg(t, T.last, T.last + 0.3) });
          MK.copyCard(c, 'After every film, teach the handbook.', T.last + 0.2, T.end);
        } },
      { at: T.every, name: 'every film makes the handbook better: on the shelf of the five finished films, the book grows one page thicker', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MK.shelf(g, 130, 640, 1500);
          ['a_th_ld', 'a_th_7d', 'a_th_fb', 'a_th_yc', 'a_th_tp'].forEach((im, i) => MK.thumb(g, im, 170 + i * 240, 640, 220, 124));
          MK.bookGrow(g, 1480, 640, 0.75, 6, seg(t, T.handbook, T.handbook + 0.6), { base: true });
          c.fig('hero', { x: 1745, y: 1012, s: 0.62, face: -1, pose: t > T.handbook + 0.5 ? 'thumbs_up' : 'stand', expr: t > T.handbook + 0.5 ? 'happy' : 'neutral', turn: 0.45, look: [1, -0.5], blinks: [T.every + 0.7] });
          MK.copyCard(c, 'After every film, teach the handbook.', T.last + 0.2, T.end);
        } },
    ],
  });
})();
