/* C13 · TAKES IN CAPCUT ("Who pressed the button?" to "into the next prompt")
   A big button with the chapter card, and you press it; the fourteen takes as they came back, and a package going out and a
   file coming back (1280 x 720, 24 fps, 30.04 s); take 5's thirty seconds with its ten cuts, a playhead running through;
   take 5's package: the eight lines word for word, then the seven images in their numbered order; Claude's choices to
   overrule and the earlier faults named; the filter-risk notes; take 5 plays (picture only) as its eight lines tick off;
   Stan's "Fuck you both." with its own sound in the pause; a fault from take 3's log moves into take 6's [NEGATIVE] list. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  const M = {};
  for (let i = 1; i <= 14; i++) M['c_th' + String(i).padStart(2, '0')] = 'out/media/c/c_th' + String(i).padStart(2, '0') + '.jpg';
  for (let i = 1; i <= 10; i++) M['c_k5c' + String(i).padStart(2, '0')] = 'out/media/c/c_k5c' + String(i).padStart(2, '0') + '.jpg';
  Object.assign(M, {
    c_k5play: 'out/media/c/c_k5play.jpg', c_fyb: 'out/media/c/c_fyb.jpg',
    c_c01: DW + 'refs/C01_stan_sheet.png', c_c02: DW + 'refs/C02_ron_sheet.png', c_c03: DW + 'refs/C03_chaz_sheet.png', c_c08: DW + 'refs/C08_stan_acting-poses.png',
    c_e03: DW + 'refs/E03_break-room.png', c_p01: DW + 'refs/P01_break-room-dressing.png', c_p05: DW + 'refs/P05_the-extended-break.png',
  });
  MK.add(M);
  const FINAL = DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4';
  MK.addClips({ c_k5play: { src: FINAL }, c_fyb: { src: FINAL } });
  const { W, Wend } = FILM.from(FILM.W('who pressed the button'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    who: W('who pressed the button'), did: W('osita did'), all: W('all fourteen'), capcut: W('made in capcut'), free: W('free credits'), packages: W('from claudes packages'),
    each: W('each take is one'), gen: W('generation'), cuts: W('with its own cuts'), whole: W('a scene plays whole'),
    pkg: W('a package holds'), dialogue: W('the dialogue'), images: W('and the images'), numbered: W('numbered order'),
    lists: W('it lists claudes choices'), overrule: W('to overrule'), names: W('and names every'), fault: W('earlier fault'),
    flags: W('it even flags'), filter: W('content filter'), refuse: W('might refuse'),
    five: W('in take five'), eight: W('all eight lines'), wfw: W('came back word for word'), order: W('in order once'), eachEnd: Wend('once each'),
    copy: W('copy this'), mistakes: W('mistakes'), into: W('into the next prompt'),
  };
  T.next = FILM.W('every take came back');
  T.fyb = T.eachEnd - 0.02;   // Stan's line starts 0.04 s after the clip's first frame (final 175.62 s), ends by "Copy"
  const C = MKC.C, SAND = '#F2D4A8', SAND2 = '#F6E0BE', DARK = '#2B2F36';
  // take 5's ten cuts (the take log): starts in seconds
  const CUTS = [0, 3.3, 4.9, 8.0, 9.6, 14.4, 17.5, 22.0, 24.5, 26.5];
  // the eight lines of take 5, in order (prompts/K05_whats-funny.md)
  const LINES = [['STAN', 'What\'s funny?'], ['CHAZ', 'Nothing. Just this idiot.'], ['CHAZ', 'Dude, you\'re scaring me.'], ['STAN', 'What?'], ['RON', 'Are we getting fired?'], ['STAN', 'Why would you be getting fired?'], ['RON', 'You\'re laughing.'], ['STAN', 'Fuck you both.']];
  const REFS = [['c_c01', 'C01'], ['c_c03', 'C03'], ['c_c02', 'C02'], ['c_c08', 'C08'], ['c_e03', 'E03'], ['c_p01', 'P01'], ['c_p05', 'P05']];

  FILM.seq({
    id: 'C13', title: 'Takes in CapCut', chapter: 'Takes in CapCut', from: T.who,
    sound(S) {
      S.cue('click', T.did + 0.22, { x: 900 });
      S.cue('paper_flurry', T.all + 0.1, { x: 960 });
      S.cue('send', T.packages + 0.1, { x: 500 }); S.cue('receive', T.packages + 1.1, { x: 1400 });
      S.cue('whoosh', T.cuts, { x: 960 });
      S.cue('typing', T.dialogue, { x: 500 }); S.cue('card_land_1', T.images + 0.2, { x: 1300 });
      S.cue('page_flip', T.names, { x: 1300 });
      S.cue('wrong', T.filter + 0.2, { x: 700 });
      S.cue('whoosh_2', T.mistakes, { x: 960 }); S.cue('card_land_2', T.into + 0.3, { x: 1400 });
    },
    shots: [
      { at: T.who, name: 'a big button with the chapter card; you walk up and press it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 960, y: 640 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const press = seg(t, T.did + 0.1, T.did + 0.22) * (1 - seg(t, T.did + 0.5, T.did + 0.7));
          MKC.icon(g, 'button', 860, 830, 1.9, { press });
          const wk = FILM.walk(t, T.who + 0.6, T.did - 0.15, 1700, 1180, { s: 0.68 });
          MKC.hero(c, { x: wk.x, y: 1020, s: 0.68, face: -1, pose: wk.moving ? 'walk' : (t > T.did - 0.1 ? 'point' : 'stand'), walk: wk.walk, expr: t > T.did + 0.2 ? 'happy' : 'neutral', look: [1, 0.5], turn: 0.3 });
          STAGE.chapterCard(c, T.who + 0.05, T.who + 2.1, 'Takes in CapCut', { x: 960, y: 170, scale: 0.6 });
        } },
      { at: T.all, name: 'the fourteen takes as they came back; a package goes out, a file comes back: 1280 x 720, 24 fps, 30.04 s', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          for (let i = 0; i < 14; i++) { const k = seg(t, T.all + 0.05 + i * 0.07, T.all + 0.35 + i * 0.07); if (k <= 0) continue;
            const x = 70 + (i % 7) * 258, y = 70 + Math.floor(i / 7) * 172;
            MKC.still(g, 'c_th' + String(i + 1).padStart(2, '0'), x, y + (1 - MKC.slideIn(t, T.all + 0.05 + i * 0.07, 0.3)) * 40, 236, 133, { frame: 'photo', alpha: Math.min(1, k * 2) });
            MK.chip(g, 'K' + String(i + 1).padStart(2, '0'), x + 46, y + 22, { px: 30, color: C.DARK }); }
          const f = MKC.slideIn(t, T.free - 0.1, 0.4); if (f > 0) { g.save(); g.globalAlpha *= f; MK.chip(g, 'CAPCUT · FREE CREDITS', 960, 470, { px: 50, color: '#B5483F' }); g.restore(); }
          // the package goes out from Claude, the file comes back
          const go = seg(t, T.packages, T.packages + 0.8, 'inOutCubic'), back = seg(t, T.packages + 1.0, T.packages + 1.7, 'inOutCubic');
          MK.term(g, 70, 590, 520, 300, { title: 'Claude Code', px: 40, lines: [{ text: '> package', color: '#F2C37A' }, 'K05_whats-funny.md'] });
          if (t > T.packages - 0.05) MKC.icon(g, 'package', lerp(420, 1180, go), 900 - Math.sin(go * Math.PI) * 120, 0.9, { alpha: go < 1 ? 1 : 1 - seg(t, T.packages + 0.8, T.packages + 1.0) });
          MKC.rr(g, 1180, 620, 220, 240, 26); MKC.fs(g, '#FFFFFF', 4.6); MKC.text(g, 'CapCut', 1290, 740, { px: 48, weight: 900, color: C.DARK, align: 'center' });
          if (back > 0) { MKC.icon(g, 'file', lerp(1290, 1640, back), 740, 0.9);
            const a = seg(t, T.packages + 1.5, T.packages + 1.9); g.save(); g.globalAlpha *= a; MKC.text(g, '1280 × 720', 1640, 870, { px: 48, weight: 900, color: C.INK, align: 'center' }); MKC.text(g, '24 fps · 30.04 s', 1640, 930, { px: 48, weight: 800, color: C.PLUM, align: 'center' }); g.restore(); }
        } },
      { at: T.each, name: 'take 5: one thirty-second generation, ten cuts marked on its strip, a playhead running through', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const ph = 30 * seg(t, T.each + 0.3, T.next - 0.4);   // the playhead in take seconds
          let ci = 0; CUTS.forEach((s, i) => { if (ph >= s) ci = i; });
          MKC.still(g, 'c_k5c' + String(ci + 1).padStart(2, '0'), 520, 60, 880, 495, { frame: 'photo' });
          MK.chip(g, 'TAKE 5 · CUT ' + (ci + 1) + ' OF 10', 960, 618, { px: 44, color: C.PLUM });
          const X = s => 80 + (s / 30) * 1760, Y = 700;
          // the strip: each cut's frame across its span
          CUTS.forEach((s, i) => { const e = i + 1 < CUTS.length ? CUTS[i + 1] : 30, x0 = X(s), x1 = X(e); const k = seg(t, T.cuts + i * 0.08, T.cuts + 0.3 + i * 0.08);
            g.save(); g.beginPath(); g.rect(x0, Y, x1 - x0, 150); g.clip(); const im = MK.img['c_k5c' + String(i + 1).padStart(2, '0')]; if (im) g.drawImage(im, x0 + (x1 - x0) / 2 - 133, Y, 267, 150); g.restore();
            g.beginPath(); g.rect(x0, Y, x1 - x0, 150); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke();
            if (k > 0 && i > 0) { g.save(); g.globalAlpha *= k; g.beginPath(); g.moveTo(x0, Y - 30); g.lineTo(x0, Y + 180); g.lineWidth = 7; g.strokeStyle = '#D14A44'; g.stroke(); g.restore(); } });
          MKC.rr(g, X(0), Y, X(30) - X(0), 150, 6); MKC.fs(g, null, 4.6);
          [0, 10, 20, 30].forEach(s => MKC.text(g, s + ' s', X(s), Y + 214, { px: 44, weight: 800, color: C.DARK, align: 'center' }));
          g.save(); g.beginPath(); g.moveTo(X(ph), Y - 40); g.lineTo(X(ph), Y + 190); g.lineWidth = 8; g.strokeStyle = '#FFFFFF'; g.stroke(); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke(); g.restore();
          const a = MKC.slideIn(t, T.gen, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'ONE GENERATION', 260, 300, { px: 48, color: '#B5483F' }); g.restore(); }
          const b = MKC.slideIn(t, T.cuts + 0.6, 0.4); if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, '10 CUTS', 1660, 300, { px: 48, color: '#D14A44' }); g.restore(); }
        } },
      { at: T.pkg, name: 'take 5\'s package: the eight lines word for word, then the seven images in their numbered order', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          MKC.page(g, 70, 70, 900, 940, { title: 'THE DIALOGUE, WORD FOR WORD', titlePx: 46, titleColor: C.PLUM, rowGap: 8, px: 46, typed: seg(t, T.dialogue - 0.2, T.dialogue + 1.6),
            rows: LINES.map(([who, l], i) => ({ t: who + ': "' + l + '"', kind: 'b', px: 44 })) });
          REFS.forEach(([k, n], i) => { const t0 = T.images + 0.15 + i * 0.16, kk = MKC.slideIn(t, t0, 0.35); if (kk <= 0) return;
            const x = 1030 + (i % 2) * 420, y = 80 + Math.floor(i / 2) * 236 + (1 - kk) * 60, w = 380, h = 190;
            if (i === 6) { MKC.still(g, k, 1240, y, w, h, { frame: 'photo', fit: 'contain', matte: '#EDE3D6', alpha: kk }); MK.chip(g, '@Image ' + (i + 1) + ' · ' + n, 1430, y + h + 4, { px: 36, color: C.PLUM }); return; }
            MKC.still(g, k, x, y, w, h, { frame: 'photo', fit: 'contain', matte: '#EDE3D6', alpha: kk }); MK.chip(g, '@Image ' + (i + 1) + ' · ' + n, x + w / 2, y + h + 4, { px: 36, color: C.PLUM }); });
        } },
      { at: T.lists, name: 'Claude\'s choices for the author to overrule; then the earlier faults, named; you read', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 760, y: 520 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.lists, 0.45), b = MKC.slideIn(t, T.names - 0.1, 0.45);
          MKC.page(g, 70 - (1 - a) * 700, 80, 760, 860, { title: 'CHOICES OF MINE', titleColor: C.PLUM, rowGap: 22, rows: [
            { t: 'for the author to overrule', kind: 'q', px: 44, gap: 30 }, { t: '• the chair video, seen once in an insert' }, { t: '• Stan keeps the forced grin through "What?"' }, { t: '• he walks off at the left; cut on their laugh' }] });
          if (b > 0) MKC.page(g, 880 + (1 - b) * 900, 140, 760, 860, { title: 'WHAT CAPCUT GOT WRONG BEFORE', titlePx: 40, titleColor: '#B5483F', rowGap: 14, rot: 1, rows: [
            { t: '• Chaz with headphones on his head', done: seg(t, T.fault, T.fault + 0.3) }, { t: '• Ron with an animal muzzle', done: seg(t, T.fault + 0.2, T.fault + 0.5) }, { t: '• a Stan-Gary mix', done: seg(t, T.fault + 0.4, T.fault + 0.7) },
            { t: '• long black nails on Stan', done: seg(t, T.fault + 0.6, T.fault + 0.9) }, { t: '• characters drawn twice', done: seg(t, T.fault + 0.8, T.fault + 1.1) }] });
          MKC.hero(c, { x: 1760, y: 1040, s: 0.46, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.3], turn: 0.4 });
        } },
      { at: T.flags, name: 'the filter-risk notes: the strong word and the finger, flagged before generating', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.flags + 0.1, 0.4), b = MKC.slideIn(t, T.filter, 0.4);
          MKC.icon(g, 'warn', 300, 330, 1.3 * MKC.pop(seg(t, T.flags, T.flags + 0.35)));
          if (a > 0) MKC.note(g, 520, 150 + (1 - a) * 60, 1200, '"Fuck you both." is the second strong word. The line is the author\'s and is not changed without them.', { head: 'FILTER RISK · TAKE 5', headPx: 44, px: 52, color: '#FFF1C9', headColor: '#B5483F' });
          if (b > 0) MKC.note(g, 520, 640 + (1 - b) * 60, 1200, 'Stan gives Chaz the finger without looking up.', { head: 'FILTER RISK · TAKE 2', headPx: 44, px: 52, color: '#FFF1C9', headColor: '#B5483F', rot: -1 });
        } },
      { at: T.five, name: 'take 5 plays (picture only) as its eight lines tick off: word for word, in order, once each', in: { type: 'cut' },
        clips: [{ name: 'c_k5play', rect: [70, 230, 980, 551], srcIn: 160.2, audio: false }],
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'frame', label: 'TAKE 5' });
          MKC.page(g, 1100, 70, 760, 940, { title: 'TAKE LOG · THE EIGHT LINES', titlePx: 40, titleColor: C.PLUM, rowGap: 4, px: 42,
            rows: LINES.map(([who, l], i) => ({ t: l, kind: 'b', px: 42, done: seg(t, T.eight + 0.3 + i * 0.42, T.eight + 0.6 + i * 0.42), nowrap: true })) });
        } },
      { at: T.fyb, name: 'Stan: "Fuck you both." with its own sound, in the pause before the Copy-this line', in: { type: 'cut' },
        clips: [{ name: 'c_fyb', rect: [0, 0, 1920, 1080], srcIn: 175.58, audio: true, gain: -1 }],
        draw(c) { MKC.bg(c, DARK); MKC.clip(c, { bezel: 'none' }); } },
      { at: T.copy, name: 'a fault from take 3\'s log ("Karen twice") moves into take 6\'s [NEGATIVE] list; Copy this', push: { from: 1.0, to: 1.03, x: 960, y: 420 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          MKC.page(g, 90, 80, 700, 640, { title: 'TAKE 3 · LOG', titleColor: '#5A6472', rows: [{ t: 'Wrong:', kind: 'h' }, { t: '(1) Karen twice in the announcement wide', lit: 1 - seg(t, T.mistakes, T.mistakes + 0.3), dim: t > T.mistakes + 0.3 }, { t: '(2) the Stan-Gary mix' }, { t: '(3) the counter counting up' }] });
          MKC.page(g, 1110, 80, 720, 640, { title: 'TAKE 6 · PROMPT', titleColor: C.PLUM, rows: [{ t: '[NEGATIVE]', kind: 'h' }, { t: 'a look out at the viewer', dim: true }, { t: 'a character drawn twice', lit: seg(t, T.into + 0.4, T.into + 0.7) }, { t: 'anyone else in the room', dim: true }] });
          const u = FILM.ease.inOutCubic(seg(t, T.mistakes, T.into + 0.4));
          if (u > 0 && u < 1) MKC.note(g, lerp(160, 1160, u), 330 - Math.sin(u * Math.PI) * 160, 560, 'Karen twice', { px: 50, color: '#FFE08A', rot: -3 + 6 * u });
          MKC.arrow(g, 800, 360, 1100, 420, seg(t, T.mistakes - 0.2, T.mistakes + 0.4), { color: '#FFD04A', bend: -0.25 });
          MK.copyCard(c, 'Write the last take\'s mistakes into the next prompt.', T.copy, T.next);
        } },
    ],
  });
})();
