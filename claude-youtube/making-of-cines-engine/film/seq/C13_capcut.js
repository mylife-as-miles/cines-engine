/* C13 · TAKES IN CAPCUT ("Who pressed the button?" to "into the next prompt")
   The studio: the button on the desk, Claude Code on the left, the author's chair beside the desk; you look from one to the
   other, and on "Osita did" the author's cursor presses it (with the chapter card); the fourteen takes as they came back, a
   package going out from Claude on "from Claude's packages" and a file coming back (1280 x 720, 24 fps, 30.04 s); take 5's
   thirty seconds with its ten cuts, a playhead running through all ten; take 5's package: the eight lines word for word, then
   the seven images in their numbered order; Claude's choices to overrule, and the earlier faults named one by one; the
   filter risk, two short lines; take 5 plays on the monitor (picture only) as eight numbered dots light; Stan's "Fuck you
   both." with its own sound in the pause; take 3's two faults move from its log into take 4's [NEGATIVE] list. */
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
    who: W('who pressed the button'), button: W('button'), story: W('for the story takes'), did: W('osita did'), all: W('all fourteen'), capcut: W('made in capcut'), free: W('free credits'), packages: W('from claudes packages'),
    each: W('each take is one'), gen: W('generation'), cuts: W('with its own cuts'), whole: W('a scene plays whole'),
    pkg: W('a package holds'), dialogue: W('the dialogue'), images: W('and the images'), numbered: W('numbered order'),
    lists: W('it lists claudes choices'), overrule: W('to overrule'), names: W('and names every'), fault: W('earlier fault'),
    flags: W('it even flags'), filter: W('content filter'), refuse: W('might refuse'),
    five: W('in take five'), eight: W('all eight lines'), wfw: W('came back word for word'), order: W('in order once'), eachEnd: Wend('once each'),
    copy: W('copy this'), mistakes: W('mistakes'), into: W('into the next prompt'), next2: W('next prompt'),
  };
  T.next = FILM.W('every take came back');
  // Stan's "Fuck you both." (final 175.64-176.32, a soft tail to 176.38) on its own sound, from 712.71, clear of "each."'s last
  // syllable (712.69). The line is 0.68 s and the pause to "Copy" (713.34) 0.63 s, so its last 0.03 s and the tail's fade run
  // under the start of "Copy" (said in design/FIXES_round2_c.md)
  T.fyb = T.eachEnd - 0.02;                // the picture (silent) from here
  T.fybOn = T.eachEnd + 0.17;              // its sound from here: the line's onset (src 175.66)
  T.fybOff = T.fybOn + 0.66;               // to the end of "both" (src 176.32)
  T.copyShot = Math.max(T.copy, T.fybOff);
  const C = MKC.C, SAND = '#F2D4A8', SAND2 = '#F6E0BE', DARK = '#2B2F36', ORANGE = '#EC9547';
  // take 5's ten cuts (the take log): starts in seconds
  const CUTS = [0, 3.3, 4.9, 8.0, 9.6, 14.4, 17.5, 22.0, 24.5, 26.5];
  // the eight lines of take 5, in order (prompts/K05_whats-funny.md)
  const LINES = [['STAN', 'What\'s funny?'], ['CHAZ', 'Nothing. Just this idiot.'], ['CHAZ', 'Dude, you\'re scaring me.'], ['STAN', 'What?'], ['RON', 'Are we getting fired?'], ['STAN', 'Why would you be getting fired?'], ['RON', 'You\'re laughing.'], ['STAN', 'Fuck you both.']];
  const REFS = [['c_c01', 'C01'], ['c_c03', 'C03'], ['c_c02', 'C02'], ['c_c08', 'C08'], ['c_e03', 'E03'], ['c_p01', 'P01'], ['c_p05', 'P05']];
  // the studio of the first shot: the button on the desk, the author's chair, you
  const BTN = [900, 660];

  FILM.seq({
    id: 'C13', title: 'Takes in CapCut', chapter: 'Takes in CapCut', from: T.who,
    sound(S) {
      S.cue('click', T.did + 0.05, { x: 820 });
      S.cue('paper_flurry', T.all + 0.1, { x: 960 });
      S.cue('send', T.packages + 0.1, { x: 500 }); S.cue('receive', T.packages + 1.1, { x: 1400 });
      S.cue('whoosh', T.cuts, { x: 960 });
      S.cue('typing', T.dialogue, { x: 500 }); S.cue('card_land_1', T.images + 0.2, { x: 1300 });
      S.cue('page_flip', T.names, { x: 1300 });
      S.cue('wrong', T.filter + 0.2, { x: 700 });
      S.cue('whoosh_2', T.mistakes, { x: 960 }); S.cue('card_land_2', T.into + 0.3, { x: 1400 });
    },
    shots: [
      { at: T.who, name: 'the studio: the button on the desk, Claude Code beside it, the author\'s chair; you look from one to the other; the author\'s cursor presses it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 640 },
        draw(c) {
          const g = c.g, t = c.t;
          const press = seg(t, T.did, T.did + 0.08) * (1 - seg(t, T.did + 0.45, T.did + 0.65));
          const A = MKC.studio(c, { shelf: true, book: true, shelfCan: true, desk: true, chair: { name: 'OSITA MILES' }, laptop: { cx: 400, sw: 520, sh: 325, screen: (q, r) =>
            MK.term(q, r.x - 4, r.y - 4, r.w + 8, r.h + 8, { title: 'Claude Code', px: 30, lines: [{ who: 'claude', text: 'package for take 5' }, { text: '  K05_whats-funny.md', color: '#C9D1DC' }] }) } });
          MKC.icon(g, 'button', BTN[0], 770 - 90 * 1.25, 1.25, { press });
          MKC.cursorTap(c, BTN[0] + 10, BTN[1] - 30, T.did, { lead: 0.8, hold: 0.9, s: 1.3, dx: 420, dy: -60 });
          // eyeline: the terminal on "Who pressed", the button on "button", the chair on "the story takes", the button on "did"
          const look = t < T.button ? [1, -0.25] : t < T.story ? [1, 0.15] : t < T.did - 0.2 ? [0.9, 0.3] : [1, 0.15];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: 'stand', mood: t > T.did + 0.3 ? 'smile' : (t > T.button ? 'doubt' : 'keen'), look, turn: 0.4 });
          STAGE.chapterCard(c, T.who + 0.05, T.who + 2.1, 'Takes in CapCut', { x: 1250, y: 130, scale: 0.6 });
        } },
      { at: T.all, name: 'the fourteen takes as they came back; a package goes out from Claude, a file comes back: 1280 x 720, 24 fps, 30.04 s', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          for (let i = 0; i < 14; i++) { const k = seg(t, T.all + 0.05 + i * 0.07, T.all + 0.35 + i * 0.07); if (k <= 0) continue;
            const x = 110 + (i % 7) * 245, y = 90 + Math.floor(i / 7) * 168;
            MKC.still(g, 'c_th' + String(i + 1).padStart(2, '0'), x, y + (1 - MKC.slideIn(t, T.all + 0.05 + i * 0.07, 0.3)) * 40, 225, 127, { frame: 'photo', alpha: Math.min(1, k * 2) });
            MK.chip(g, 'K' + String(i + 1).padStart(2, '0'), x + 48, y + 26, { px: 34, color: C.DARK }); }
          const cc = MKC.slideIn(t, T.capcut, 0.4), f = MKC.slideIn(t, T.free, 0.4);
          if (f > 0) { g.save(); g.globalAlpha *= f; MK.chip(g, 'CAPCUT · FREE CREDITS', 1290, 480, { px: 50, color: '#B5483F' }); g.restore(); }
          // Claude's package goes out on "from Claude's packages", the file comes back
          const go = seg(t, T.packages - 0.1, T.packages + 0.6, 'inOutCubic'), back = seg(t, T.packages + 0.6, T.packages + 1.2, 'inOutCubic');
          MK.term(g, 120, 600, 560, 280, { title: 'Claude Code', px: 40, lines: [{ who: 'claude', text: 'package' }, { text: '  K05_whats-funny.md', color: '#C9D1DC' }] });
          if (t > T.packages - 0.15 && go < 1) MKC.icon(g, 'package', lerp(520, 1180, go), 900 - Math.sin(go * Math.PI) * 140, 0.9);
          if (cc > 0) { g.save(); g.globalAlpha *= Math.min(1, cc * 2); MKC.rr(g, 1180, 620 + (1 - cc) * 40, 220, 240, 26); MKC.fs(g, '#FFFFFF', 4.6); MKC.text(g, 'CapCut', 1290, 740 + (1 - cc) * 40, { px: 48, weight: 900, color: C.DARK, align: 'center' }); g.restore(); }
          if (back > 0) { MKC.icon(g, 'file', lerp(1420, 1640, back), 740, 0.9);
            const a = seg(t, T.packages + 1.0, T.packages + 1.4); g.save(); g.globalAlpha *= a; MKC.text(g, '1280 × 720', 1640, 880, { px: 48, weight: 900, color: C.INK, align: 'center' }); MKC.text(g, '24 fps · 30.04 s', 1640, 940, { px: 48, weight: 800, color: C.PLUM, align: 'center' }); g.restore(); }
        } },
      { at: T.each, name: 'take 5: one thirty-second generation, ten cuts marked on its strip, a playhead running through all ten', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const ph = 30 * seg(t, T.each + 0.3, T.pkg - 0.3);   // the playhead in take seconds: all ten cuts pass by "whole"
          let ci = 0; CUTS.forEach((s, i) => { if (ph >= s) ci = i; });
          MKC.still(g, 'c_k5c' + String(ci + 1).padStart(2, '0'), 520, 70, 880, 495, { frame: 'photo' });
          MK.chip(g, 'TAKE 5 · CUT ' + (ci + 1) + ' OF 10', 960, 628, { px: 44, color: C.PLUM });
          const X = s => 130 + (s / 30) * 1660, Y = 700;
          // the strip: each cut's frame across its span
          CUTS.forEach((s, i) => { const e = i + 1 < CUTS.length ? CUTS[i + 1] : 30, x0 = X(s), x1 = X(e); const k = seg(t, T.cuts + i * 0.08, T.cuts + 0.3 + i * 0.08);
            g.save(); g.beginPath(); g.rect(x0, Y, x1 - x0, 150); g.clip(); const im = MK.img['c_k5c' + String(i + 1).padStart(2, '0')]; if (im) g.drawImage(im, x0 + (x1 - x0) / 2 - 133, Y, 267, 150);
            if (i === ci) { g.fillStyle = 'rgba(255,224,138,0.28)'; g.fillRect(x0, Y, x1 - x0, 150); } g.restore();
            g.beginPath(); g.rect(x0, Y, x1 - x0, 150); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke();
            if (k > 0 && i > 0) { g.save(); g.globalAlpha *= k; g.beginPath(); g.moveTo(x0, Y - 30); g.lineTo(x0, Y + 180); g.lineWidth = 7; g.strokeStyle = '#D14A44'; g.stroke(); g.restore(); } });
          MKC.rr(g, X(0), Y, X(30) - X(0), 150, 6); MKC.fs(g, null, 4.6);
          [0, 10, 20, 30].forEach(s => MKC.text(g, s + ' s', X(s), Y + 214, { px: 44, weight: 800, color: C.DARK, align: 'center' }));
          g.save(); g.beginPath(); g.moveTo(X(ph), Y - 40); g.lineTo(X(ph), Y + 190); g.lineWidth = 8; g.strokeStyle = '#FFFFFF'; g.stroke(); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke(); g.restore();
          const a = MKC.slideIn(t, T.gen, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'ONE GENERATION', 300, 300, { px: 44, color: '#B5483F' }); g.restore(); }
          const b = MKC.slideIn(t, T.cuts + 0.6, 0.4); if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, '10 CUTS', 1640, 300, { px: 48, color: '#D14A44' }); g.restore(); }
        } },
      { at: T.pkg, name: 'take 5\'s package: the eight lines word for word, then the seven images in their numbered order', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          MKC.page(g, 90, 80, 910, 900, { title: 'THE DIALOGUE, WORD FOR WORD', titlePx: 44, titleColor: C.PLUM, rowGap: 12, px: 48, typed: seg(t, T.pkg, T.dialogue + 1.4),
            rows: LINES.map(([who, l], i) => ({ t: who + ': "' + l + '"', kind: 'b', px: 48 })) });
          REFS.forEach(([k, n], i) => { const t0 = T.images + 0.15 + i * 0.16, kk = MKC.slideIn(t, t0, 0.35); if (kk <= 0) return;
            const w = 320, h = 160, x = i === 6 ? 1250 : 1070 + (i % 2) * 370, y = 90 + Math.floor(i / 2) * 180 + (1 - kk) * 60;
            MKC.still(g, k, x, y, w, h, { frame: 'photo', fit: 'contain', matte: '#EDE3D6', alpha: kk });
            g.save(); g.globalAlpha *= kk; MK.chip(g, '@Image ' + (i + 1), x + 8, y + 30, { px: 34, color: C.PLUM, align: 'left' }); g.restore(); });
        } },
      { at: T.lists, name: 'Claude\'s choices for the author to overrule; then the earlier faults, each marked as it is named', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.lists, 0.45), b = MKC.slideIn(t, T.names - 0.2, 0.45);
          MKC.page(g, 100 - (1 - a) * 700, 80, 820, 880, { title: 'CHOICES OF MINE', titleColor: C.PLUM, rowGap: 22, rows: [
            { t: 'for the author to overrule', kind: 'q', px: 44, gap: 30, lit: seg(t, T.overrule - 0.2, T.overrule + 0.2), litColor: '#FFE3B8' }, { t: '• the chair video, seen once in an insert' }, { t: '• Stan keeps the forced grin through "What?"' }, { t: '• he walks off at the left; cut on their laugh' }] });
          const fl = i => seg(t, T.fault - 0.3 + i * 0.22, T.fault - 0.1 + i * 0.22);
          if (b > 0) MKC.page(g, 1000 + (1 - b) * 900, 130, 820, 860, { title: 'WHAT CAPCUT GOT WRONG BEFORE', titlePx: 40, titleColor: '#B5483F', rowGap: 14, rot: 1, rows: [
            { t: '• Chaz with headphones on his head', lit: fl(0), litColor: '#F8D2CC' }, { t: '• Ron with an animal muzzle', lit: fl(1), litColor: '#F8D2CC' }, { t: '• a Stan-Gary mix', lit: fl(2), litColor: '#F8D2CC' },
            { t: '• long black nails on Stan', lit: fl(3), litColor: '#F8D2CC' }, { t: '• characters drawn twice', lit: fl(4), litColor: '#F8D2CC' }] });
        } },
      { at: T.flags, name: 'the filter risk, flagged before generating: the strong word (take 5) and the finger (take 2); you raise an eyebrow', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 800, y: 480 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.flags + 0.1, 0.4);
          MKC.icon(g, 'warn', 300, 380, 1.3, { alpha: seg(t, T.flags, T.flags + 0.3) });
          MKC.page(g, 520, 170 + (1 - a) * 60, 1000, 480, { title: 'FILTER RISK', titleColor: '#B5483F', titlePx: 56, rowGap: 30, typed: t < T.flags + 0.4 ? 0 : t < T.filter ? 0.5 : 1, rows: [
            { t: '"Fuck you both."', px: 60, sub: 'TAKE 5', subColor: '#B5483F', subPx: 44 },
            { t: 'the finger', px: 60, sub: 'TAKE 2', subColor: '#B5483F', subPx: 44 }] });
          MKC.hero(c, { x: 1720, y: 1012, s: 0.56, face: -1, pose: 'stand', mood: t > T.filter ? 'wry' : 'keen', look: [1, -0.35], turn: 0.4 });
        } },
      { at: T.five, name: 'take 5 plays on the monitor (picture only) as eight numbered dots light: word for word, in order, once each', in: { type: 'cut' },
        clips: [{ name: 'c_k5play', rect: [350, 90, 1220, 686], srcIn: 160.2, audio: false }],
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor' });
          LINES.forEach(([who], i) => { const x = 960 + (i - 3.5) * 150, y = 880, k = seg(t, T.eight + 0.3 + i * 0.42, T.eight + 0.6 + i * 0.42);
            g.beginPath(); g.arc(x, y, 46, 0, 7); MKC.fs(g, k > 0.5 ? '#5BAE6A' : '#FFFDF8', 4.6);
            MKC.text(g, String(i + 1), x, y + 2, { px: 48, weight: 900, color: k > 0.5 ? '#FFFFFF' : C.DARK, align: 'center' });
            if (i < 7) { g.beginPath(); g.moveTo(x + 52, y); g.lineTo(x + 98, y); g.lineWidth = 5; g.strokeStyle = k > 0.5 ? '#5BAE6A' : '#C9B79C'; g.stroke(); } });
          const n = LINES.filter((_, i) => t > T.eight + 0.45 + i * 0.42).length;
          if (n > 0) MK.chip(g, n + ' OF 8', 1720, 880, { px: 44, color: n === 8 ? '#2F8F4E' : C.DARK });
        } },
      { at: T.fyb, name: 'Stan on the monitor: "Fuck you both." with its own sound, in the pause before the Copy-this line', in: { type: 'cut' },
        clips: [{ name: 'c_fyb', rect: [240, 90, 1440, 810], srcIn: 175.66 - (T.fybOn - T.fyb), to: T.fybOn - T.fyb, audio: false },
          { name: 'c_fyb', rect: [240, 90, 1440, 810], srcIn: 175.66, from: T.fybOn - T.fyb, audio: true, gain: -1 }],
        draw(c) { MKC.bg(c, SAND2); MKC.clip(c, { bezel: 'monitor' }); } },
      { at: T.copyShot, name: 'take 3\'s two faults move from its log into take 4\'s [NEGATIVE] list; Copy this', push: { from: 1.0, to: 1.02, x: 960, y: 420 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          const u1 = FILM.ease.inOutCubic(seg(t, T.mistakes, T.into + 0.3)), u2 = FILM.ease.inOutCubic(seg(t, T.into + 0.1, T.next2 + 0.4));
          MKC.page(g, 110, 80, 720, 640, { title: 'TAKE 3 · LOG', titleColor: '#5A6472', rows: [{ t: 'Wrong:', kind: 'h' },
            { t: '(1) Karen twice in the announcement wide', lit: 1 - seg(t, T.mistakes, T.mistakes + 0.3), dim: u1 > 0.2 },
            { t: '(2) the Stan-Gary mix: glasses, teal horn tips, a tail', lit: seg(t, T.mistakes, T.mistakes + 0.3) * (1 - seg(t, T.into + 0.1, T.into + 0.4)), dim: u2 > 0.2 },
            { t: '(3) the counter counting up', dim: true }] });
          MKC.page(g, 1090, 80, 720, 640, { title: 'TAKE 4 · PROMPT', titleColor: C.PLUM, rows: [{ t: '[NEGATIVE]', kind: 'h' }, { t: 'a look out at the viewer', dim: true },
            { t: 'a character drawn twice in one layout', lit: seg(t, T.into + 0.2, T.into + 0.5) },
            { t: 'Stan with glasses, teal horn tips, a tail…', lit: seg(t, T.next2 + 0.3, T.next2 + 0.6) }, { t: 'music', dim: true }] });
          if (u1 > 0 && u1 < 1) MKC.note(g, lerp(170, 1140, u1), 330 - Math.sin(u1 * Math.PI) * 170, 520, 'Karen twice', { px: 50, color: '#FFE08A', rot: -3 + 6 * u1 });
          if (u2 > 0 && u2 < 1) MKC.note(g, lerp(170, 1140, u2), 450 - Math.sin(u2 * Math.PI) * 170, 520, 'the Stan-Gary mix', { px: 50, color: '#FFE08A', rot: -3 + 6 * u2 });
          MKC.arrow(g, 840, 380, 1080, 430, seg(t, T.mistakes - 0.2, T.mistakes + 0.4), { color: '#FFD04A', bend: -0.25 });
          MK.copyCard(c, 'Write the last take\'s mistakes into the next prompt.', T.copy, T.next);
        } },
    ],
  });
})();
