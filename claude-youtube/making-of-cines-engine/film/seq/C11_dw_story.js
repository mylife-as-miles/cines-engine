/* C11 · THE D-WORD: THE STORY ("The second film" to "if it's refused")
   The title art on the big screen with the chapter card; the floor of Hell during the announcement; four screens fill in
   turn (SOUL INTAKE rolls to 000, Stan at his corner, Karen off on her phone, his empty personal calendar); the treatment
   arrives and the six sheets land as one lineup; the forced laugh; Hell stays bright (the noodles, the treatment's own
   rule beside it); the org chart corrected (Karen down, Stan up to Level 9-B Manager); the author's sheet of Stan's corner
   pushes in to the nameplate; the line cards fan out and L47 gets its YES; L01-L04 stay grey while take 1's chatter plays
   (its own sound in the pause after "chatter"); L55 and what happens if it is refused, with the Copy-this card. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  MK.add({
    c_x01: DW + 'refs/X01_title-art.png', c_lineup: DW + 'refs/C00_lineup.png', c_e06: DW + 'refs/E06_stans-corner.png',
    c_floor: 'out/media/c/c_floor.jpg', c_counter: 'out/media/c/c_counter.jpg', c_corner: 'out/media/c/c_corner.jpg', c_karen: 'out/media/c/c_karen.jpg',
    c_cal: 'out/media/c/c_cal.jpg', c_laugh: 'out/media/c/c_laugh.jpg', c_noodles: 'out/media/c/c_noodles.jpg', c_chatter: 'out/media/c/c_chatter.jpg',
    c_face_stan: 'out/media/c/c_face_stan.jpg', c_face_karen: 'out/media/c/c_face_karen.jpg', c_face_gary: 'out/media/c/c_face_gary.jpg',
    c_face_chaz: 'out/media/c/c_face_chaz.jpg', c_face_piper: 'out/media/c/c_face_piper.jpg', c_face_ron: 'out/media/c/c_face_ron.jpg',
  });
  const FINAL = DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4';
  MK.addClips({ c_floor: { src: FINAL }, c_counter: { src: FINAL }, c_corner: { src: FINAL }, c_karen: { src: FINAL }, c_cal: { src: FINAL }, c_laugh: { src: FINAL }, c_noodles: { src: FINAL }, c_chatter: { src: FINAL } });
  const { W, Wend } = FILM.from(FILM.W('the second film'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('the second film'), dword: W('the d word'), hell: W('hell is an office'), nobody: W('nobody on earth'),
    work: W('so the work stops'), stops: Wend('so the work stops'), stan: W('and stan the manager'), finds: W('finds out everyone'), except: W('except him'),
    wrote: W('osita wrote the treatment'), screenplay: W('the screenplay'), sent: W('sent the sheets'), aim: W('the treatments aim'), laugh: W('laugh at stan'),
    bright: W('and hell stays bright'), lonely: W('stan is lonely'), fun: W('still having fun'),
    day: W('on day one'), boss: W('made stan the boss'), reason: W('ositas reason'), authority: W('authority'), nolife: W('he has no life'),
    line: W('a line claude proposes'), marked: W('marked proposed'), yes: W('says yes'), four: W('four never got'), chatter: W('wordless chatter'),
    chatterEnd: Wend('wordless chatter'), copy: W('copy this'), refused: W('refused'),
  };
  T.next = FILM.W('this film is drawn');
  const C = MKC.C, ROSE = '#EBCFC4', ROSE2 = '#F2DCCF', DARK = '#2B2F36';

  // the four screens of the montage, each filling at its word (2 x 2, 820 x 461)
  const GRID = [['c_counter', 93.5, [120, 64, 820, 461], 'work'], ['c_corner', 301.0, [980, 64, 820, 461], 'stan'], ['c_karen', 285.2, [120, 560, 820, 461], 'finds'], ['c_cal', 310.6, [980, 560, 820, 461], 'except']];
  // the org chart: positions of the cards (centre x, y) before and after the author's correction
  const ORG = { stan: [[330, 790], [820, 450]], karen: [[820, 450], [330, 790]] };

  FILM.seq({
    id: 'C11', title: 'The D-Word: the story', chapter: 'The D-Word: the story', from: T.open,
    sound(S) {
      S.cue('whoosh', T.open, { x: 700 });
      S.cue('card_land_1', T.work + 0.1, { x: 530 }); S.cue('card_land_2', T.stan + 0.1, { x: 1390 }); S.cue('card_land_1', T.finds + 0.1, { x: 530 }); S.cue('card_land_3', T.except + 0.1, { x: 1390 });
      S.cue('page_flip', T.wrote + 0.2, { x: 480 }); S.cue('card_land_2', T.sent + 0.2, { x: 1380 });
      S.cue('whoosh_2', T.boss, { x: 820 });
      S.cue('chalk_stroke', T.authority + 0.1, { x: 1100 });
      S.cue('flip', T.line + 0.1, { x: 820 }); S.cue('stamp_yes', T.yes + 0.18, { x: 1050 });
      S.cue('sad_note', T.four + 0.3, { x: 420 });
    },
    shots: [
      { at: T.open, name: 'the title art on the big screen; the chapter card; you look up at it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 760, y: 560 },
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          MKC.still(g, 'c_x01', 110, 300, 1240, 698, { frame: 'screen', zoom: 1 + 0.03 * seg(t, T.open, T.hell) });
          MKC.hero(c, { x: 1640, y: 1010, s: 0.62, face: -1, pose: 'stand', expr: 'happy', look: [1, -0.35], turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.1, 'The D-Word: the story', { x: 960, y: 160, scale: 0.6 });
        } },
      { at: T.hell, name: 'the floor of Hell during the announcement (final 1:46, picture only)', in: { type: 'cut' },
        clips: [{ name: 'c_floor', rect: [0, 0, 1920, 1080], srcIn: 106.0, audio: false }],
        draw(c) { MKC.bg(c, DARK); MKC.clip(c, { bezel: 'none' }); } },
      { at: T.work, name: 'four screens fill in turn: SOUL INTAKE to 000, Stan at his corner, Karen leaving on her phone, his empty calendar', in: { type: 'cut' },
        clips: GRID.map(([n, s, r, k]) => ({ name: n, rect: r, srcIn: s, from: T[k] - T.work, audio: false })),
        draw(c) {
          MKC.bg(c, DARK); const g = c.g, t = c.t;
          GRID.forEach(([n, s, r, k], i) => {
            const [x, y, w, h] = r;
            if (t >= T[k] - 1e-6) { MK.clipFrame(c, c.shot.clips[i], { bezel: 'frame' }); g.save(); c.screen(); MK.drawImg(g, MK.img[n], x, y, w, h, 'cover'); g.restore(); c.reset(); }
            else { g.save(); MKC.rr(g, x - 14, y - 14, w + 28, h + 28, 8); g.fillStyle = '#3A3F48'; g.fill(); g.setLineDash([18, 14]); g.lineWidth = 4; g.strokeStyle = '#5C6370'; g.stroke(); g.restore(); }
          });
        } },
      { at: T.wrote, name: 'the treatment arrives; the six sheets land as one lineup; you look from one to the other', push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.wrote, 0.55), b = MKC.slideIn(t, T.sent, 0.5);
          MKC.page(g, 100 - (1 - a) * 900, 120, 700, 860, { rot: -1.5, title: 'TREATMENT', titleColor: C.PLUM, rows: [
            { t: 'THE D-WORD', kind: 'h', px: 58 }, { t: 'Employee of Eternity', kind: 'q', gap: 26 },
            { t: 'The idea', kind: 'h' }, { t: 'Logline', kind: 'h' }, { t: 'Stan', kind: 'h' },
            { t: 'The screenplay', kind: 'h', lit: seg(t, T.screenplay - 0.1, T.screenplay + 0.3) * (1 - seg(t, T.sent, T.sent + 0.3)) },
            { t: 'Act I to Act VI', kind: 'b', indent: 30 }, { t: 'Visual storytelling rules', kind: 'h' }, { t: 'What to avoid', kind: 'h' } ] });
          if (t > T.sent - 0.05) MKC.still(g, 'c_lineup', 900, 150 + (1 - b) * -700, 900, 450, { frame: 'photo', rot: 1.5 });
          const lookUp = t > T.sent + 0.2;
          MKC.hero(c, { x: 1660, y: 1030, s: 0.52, face: -1, pose: lookUp ? 'point' : 'stand', expr: lookUp ? 'happy' : 'neutral', look: lookUp ? [0.6, -1] : [1, -0.2], turn: 0.4 });
        } },
      { at: T.aim, name: 'the forced laugh, Chaz and Ron frozen (final 2:41, picture only)', in: { type: 'cut' },
        clips: [{ name: 'c_laugh', rect: [0, 0, 1920, 1080], srcIn: 161.3, audio: false }],
        draw(c) { MKC.bg(c, DARK); MKC.clip(c, { bezel: 'none' }); } },
      { at: T.bright, name: 'Hell stays bright: the noodles (picture only), and the treatment\'s own rule beside it', in: { type: 'cut' },
        clips: [{ name: 'c_noodles', rect: [90, 150, 1120, 630], srcIn: 353.2, audio: false }],
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'frame' });
          const k = MKC.slideIn(t, T.lonely - 0.3, 0.5);
          MKC.note(g, 1290 + (1 - k) * 700, 230, 540, '"Don\'t desaturate or turn Hell depressing. Keep the colours bright."', { head: 'THE TREATMENT', px: 50, rot: 2, color: '#FFF1C9' });
        } },
      { at: T.day, name: 'the org chart corrected: Karen down, Stan up to Level 9-B Manager; you nod', push: { from: 1.0, to: 1.03, x: 820, y: 520 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const u = FILM.ease.inOutCubic(seg(t, T.boss, T.boss + 0.8));
          const P = k => [lerp(ORG[k][0][0], ORG[k][1][0], u), lerp(ORG[k][0][1], ORG[k][1][1], u)];
          const row = [['gary', 600], ['chaz', 870], ['piper', 1140], ['ron', 1410]];
          // the lines of the chart
          g.save(); g.lineWidth = 6; g.strokeStyle = '#8A6F7E'; g.lineCap = 'round';
          const s = P('stan'), kk = P('karen'), top = u > 0.5 ? s : kk;
          g.beginPath(); g.moveTo(820, 230); g.lineTo(top[0], top[1] - 130); g.stroke();
          g.beginPath(); g.moveTo(top[0], top[1] + 140); g.lineTo(top[0], 640); g.moveTo(330, 640); g.lineTo(1410, 640); [330, 600, 870, 1140, 1410].forEach(x => { g.moveTo(x, 640); g.lineTo(x, 680); }); g.stroke(); g.restore();
          STAGE.pill(c, 820, 190, 'UPPER MANAGEMENT', { size: 46 });
          row.forEach(([n, x]) => { MKC.still(g, 'c_face_' + n, x - 105, 690, 210, 210, { frame: 'photo' }); MK.chip(g, n.toUpperCase(), x, 950, { px: 40, color: C.PLUM }); });
          const card = (who, p, big) => { const sz = 230 + 30 * big; MKC.still(g, 'c_face_' + who, p[0] - sz / 2, p[1] - sz / 2 - 20, sz, sz, { frame: 'photo' }); MK.chip(g, who.toUpperCase(), p[0], p[1] + sz / 2 + 22, { px: 40, color: who === 'stan' ? '#B5483F' : C.PLUM }); };
          card('karen', kk, 1 - u); card('stan', s, u);
          if (u > 0.98) { const a = MKC.slideIn(t, T.boss + 0.8, 0.4); g.save(); g.globalAlpha *= a; MK.chip(g, 'LEVEL 9-B MANAGER', s[0] + 420 - (1 - a) * 60, s[1] - 20, { px: 50, color: '#B5483F' }); g.restore(); }
          MKC.hero(c, { x: 1700, y: 1020, s: 0.5, face: -1, pose: 'stand', expr: u > 0.9 ? 'happy' : 'neutral', look: [1, -0.4], turn: 0.4, nod: FILM.nod(t, [T.boss + 0.9]) * 0.4 });
        } },
      { at: T.reason, name: 'the author\'s sheet of Stan\'s corner pushes in to the STAN / MANAGER plate; you think', push: { from: 1.0, to: 1.06, x: 980, y: 380 },
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          const R = [110, 110, 1200, 800], o = { frame: 'photo', zoom: 1 + 0.5 * FILM.ease.inOutSine(seg(t, T.reason, T.line)), fx: 0.62, fy: 0.3 };
          MKC.still(g, 'c_e06', R[0], R[1], R[2], R[3], o);
          const p = MKC.at('c_e06', R[0], R[1], R[2], R[3], o, 0.674, 0.234);
          MKC.ring(g, p[0], p[1], 120 * o.zoom, 64 * o.zoom, seg(t, T.authority, T.authority + 0.6), { color: '#FFD04A' });
          MKC.hero(c, { x: 1640, y: 1020, s: 0.6, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.45], turn: 0.4 });
        } },
      { at: T.line, name: 'the line cards fan out; L47 is marked proposed; your YES lands on it', push: { from: 1.0, to: 1.03, x: 860, y: 520 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const fan = FILM.ease.outCubic(seg(t, T.line, T.line + 0.9)), nums = ['L05', 'L09', 'L14', 'L19', 'L26', 'L33', 'L40', 'L54', 'L58', 'L62'];
          nums.forEach((n, i) => { const a = lerp(0, (i - (nums.length - 1) / 2) * 0.13, fan); g.save(); g.translate(820, 1100); g.rotate(a); g.translate(0, -720);
            MKC.rr(g, -110, -70, 220, 150, 14); MKC.fs(g, '#FFFFFF', 4); MKC.rr(g, -110, -70, 220, 52, 14); g.save(); g.clip(); g.fillStyle = C.PLUM; g.fillRect(-110, -70, 220, 52); g.restore();
            MKC.text(g, n, -96, -44, { px: 34, weight: 900, color: '#FFFFFF' }); g.restore(); });
          const k = MKC.slideIn(t, T.marked - 0.3, 0.5);
          MKC.lineCard(g, 830, 560 + (1 - k) * 300, { n: 'L47', who: 'KAREN', proposed: true, line: '"No, I said the blue one."', w: 900, h: 230, px: 50, alpha: k, yes: seg(t, T.yes + 0.05, T.yes + 0.2) });
          const yes = t > T.yes;
          MKC.hero(c, { x: 1660, y: 1020, s: 0.58, face: -1, pose: yes ? 'thumbs_up' : 'stand', expr: yes ? 'happy' : 'neutral', look: [1, -0.15], turn: 0.4 });
        } },
      { at: T.four, name: 'L01-L04 stay proposed and grey; take 1 plays its wordless chatter (its own sound in the pause)', in: { type: 'cut' },
        clips: [{ name: 'c_chatter', rect: [940, 250, 880, 495], srcIn: 41.6, to: T.chatterEnd + 0.04 - T.four, audio: false },
          { name: 'c_chatter', rect: [940, 250, 880, 495], srcIn: 41.6 + (T.chatterEnd + 0.04 - T.four), from: T.chatterEnd + 0.04 - T.four, audio: true, gain: -3 }],
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          const L = [['L01', 'ANNOUNCER', '"Productivity pills are available at every dispenser."'], ['L02', 'GARY', '"Don\'t you dare jam on me."'], ['L03', 'PIPER', '"—and then he shows up to brunch in a cape."'], ['L04', 'KAREN', '"Intake reports by noon, people!"']];
          const grey = seg(t, T.four + 0.4, T.four + 1.4);
          L.forEach(([n, who, line], i) => MKC.lineCard(g, 490 + (i % 2 ? 16 : -16), 200 + i * 222, { n, who, line, proposed: true, w: 800, h: 196, px: 46, maxLines: 1, lineY: 124, dim: grey > 0.5, rot: i % 2 ? 1 : -1, k: seg(t, T.four + i * 0.12, T.four + i * 0.12 + 0.35) }));
          MKC.clip(c, { bezel: 'frame', label: 'TAKE 1' });
        } },
      { at: T.copy, name: 'L55 and what happens if it is refused; the Copy-this card', push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          MKC.lineCard(g, 820, 230, { n: 'L55', who: 'CHAZ', proposed: true, line: '"Oh, come on."', w: 1100, h: 230, px: 60, lineY: 128, k: seg(t, T.copy, T.copy + 0.35) });
          const k = MKC.slideIn(t, T.copy + 1.2, 0.5);
          if (k > 0) MKC.note(g, 300, 400 + (1 - k) * 60, 1060, 'Cut 3\'s line becomes "(Chaz\'s groan, no words)".', { head: 'IF NOT APPROVED', headPx: 40, px: 56, color: '#FFF1C9', rot: -1 });
          MKC.hero(c, { x: 1730, y: 1010, s: 0.52, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.3], turn: 0.4 });
          MK.copyCard(c, 'Every proposed line says what happens if it\'s refused.', T.copy, T.next);
        } },
    ],
  });
})();
