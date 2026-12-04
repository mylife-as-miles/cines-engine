/* C11 · THE D-WORD: THE STORY ("The second film" to "if it's refused")
   The title art on the studio's screen with the chapter card, you looking up at it; the floor of Hell during the
   announcement on the monitor; four screens fill in turn (SOUL INTAKE rolls to 000, Stan at his corner, Karen off on her
   phone, his empty personal calendar); the treatment arrives and the six sheets land as one lineup; the forced laugh on the
   monitor (you smile, then not); Hell stays bright (the corridor, Stan alone, the noodles; the treatment's own rule
   beside it); the org chart corrected (Karen down, Stan up to Level 9-B Manager); the author's sheet of Stan's corner
   pushes in until the STAN / MANAGER plate reads, then pulls back to the bare corner; the line cards fan out, L47 waits
   marked proposed and the author's YES comes from the author's chair; L01-L04 stay proposed, grey and struck while take 1's
   chatter plays (its own sound in the pause after "chatter"); L55 and what happens if it is refused, with the Copy-this card. */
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
    wrote: W('osita wrote the treatment'), screenplay: W('the screenplay'), sent: W('sent the sheets'), aim: W('the treatments aim'), laugh: W('laugh at stan'), under: W('understanding him'),
    bright: W('and hell stays bright'), lonely: W('stan is lonely'), fun: W('still having fun'),
    day: W('on day one'), made: W('osita made stan'), boss: W('made stan the boss'), reason: W('ositas reason'), authority: W('authority'), nolife: W('he has no life'),
    line: W('a line claude proposes'), marked: W('marked proposed'), says: W('osita says yes'), yes: W('says yes'), four: W('four never got'), chatter: W('wordless chatter'),
    chatterEnd: Wend('wordless chatter'), copy: W('copy this'), refused: W('refused'),
  };
  T.next = FILM.W('this film is drawn');
  T.chatterOn = T.chatterEnd + 0.30;   // take 1's own sound from here, clear of "chatter"'s last syllable, until "Copy"
  const CHAT_END = 46.08;              // the clip ends here in the source (its next shot starts at 46.108): Piper's giggle (45.55-) ends it
  const C = MKC.C, ROSE = '#EBCFC4', ROSE2 = '#F2DCCF', DARK = '#2B2F36';

  // the four screens of the montage, each filling at its word (2 x 2, 800 x 450)
  const GRID = [['c_counter', 93.5, [170, 90, 760, 428], 'work'], ['c_corner', 301.0, [990, 90, 760, 428], 'stan'], ['c_karen', 285.2, [170, 560, 760, 428], 'finds'], ['c_cal', 310.6, [990, 560, 760, 428], 'except']];
  // the org chart: card centres at the bottom row (210 px, as the row) and at the top (260 px)
  const ROW_Y = 795, TOP = [820, 430];
  // the plate on E06 (image px 990-1065 x 218-267 of 1536 x 1024)
  const PLATE = { u: 0.669, v: 0.2375, u0: 0.6445, u1: 0.6934 };

  FILM.seq({
    id: 'C11', title: 'The D-Word: the story', chapter: 'The D-Word: the story', from: T.open,
    sound(S) {
      S.cue('whoosh', T.open, { x: 700 });
      S.cue('card_land_1', T.work + 0.1, { x: 530 }); S.cue('card_land_2', T.stan + 0.1, { x: 1390 }); S.cue('card_land_1', T.finds + 0.1, { x: 530 }); S.cue('card_land_3', T.except + 0.1, { x: 1390 });
      S.cue('page_flip', T.wrote + 0.2, { x: 480 }); S.cue('card_land_2', T.sent + 0.2, { x: 1380 });
      S.cue('whoosh_2', T.made, { x: 820 });
      S.cue('chalk_stroke', T.authority + 0.1, { x: 960 });
      S.cue('flip', T.line + 0.1, { x: 820 }); S.cue('stamp_yes', T.yes + 0.18, { x: 1050 });
      S.cue('sad_note', T.four + 0.3, { x: 420 });
    },
    shots: [
      { at: T.open, name: 'the studio: the title art on Claude\'s laptop, the author\'s chair beside the desk; the chapter card; you look at it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t;
          const A = MKC.studio(c, { shelf: { x: 64, w: 360 }, desk: true, chair: {}, laptop: { screen: (q, r) => MKC.still(q, 'c_x01', r.x, r.y, r.w, r.h, { frame: 'none', zoom: 1 + 0.04 * seg(t, T.open, T.hell) }) } });
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: 'stand', mood: t > T.dword ? 'smile' : 'keen', look: [1, 0.1], turn: 0.4 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.1, 'The D-Word: the story');
        } },
      { at: T.hell, name: 'the floor of Hell during the announcement on the monitor (final 1:46, picture only); you watch', in: { type: 'cut' },
        clips: [{ name: 'c_floor', rect: [150, 140, 1240, 698], srcIn: 106.0, audio: false }],
        draw(c) {
          MKC.bg(c, ROSE); MKC.clip(c, { bezel: 'monitor', stand: true });
          MKC.hero(c, { x: 1680, y: 1012, s: 0.6, face: -1, pose: 'stand', mood: c.t > T.nobody ? 'wry' : 'keen', look: [1, -0.15], turn: 0.4 });
        } },
      { at: T.work, name: 'four screens fill in turn: SOUL INTAKE to 000, Stan at his corner, Karen leaving on her phone, his empty calendar', in: { type: 'cut' },
        clips: GRID.map(([n, s, r, k]) => ({ name: n, rect: r, srcIn: s, from: T[k] - T.work, audio: false })),
        draw(c) {
          MKC.bg(c, DARK); const g = c.g, t = c.t;
          GRID.forEach(([n, s, r, k], i) => {
            const [x, y, w, h] = r;
            // each screen arrives into empty space at its word (no placeholder before it)
            if (t >= T[k] - 1e-6) { MK.clipFrame(c, c.shot.clips[i], { bezel: 'monitor' }); g.save(); c.screen(); MK.drawImg(g, MK.img[n], x, y, w, h, 'cover'); g.restore(); c.reset(); }
          });
        } },
      { at: T.wrote, name: 'the treatment arrives; the six sheets land as one lineup; you look from one to the other', push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.wrote, 0.55), b = MKC.slideIn(t, T.sent, 0.5);
          MKC.page(g, 100 - (1 - a) * 900, 120, 700, 860, { rot: -1.5, title: 'Treatment', titleColor: C.PLUM, rows: [
            { t: 'THE D-WORD', kind: 'h', px: 58 }, { t: 'Employee of Eternity', kind: 'q', gap: 26 },
            { t: 'The idea', kind: 'h' }, { t: 'Logline', kind: 'h' }, { t: 'Stan', kind: 'h' },
            { t: 'The screenplay', kind: 'h', lit: seg(t, T.screenplay - 0.1, T.screenplay + 0.3) * (1 - seg(t, T.sent, T.sent + 0.3)) },
            { t: 'Act I to Act VI', kind: 'b', indent: 30 }, { t: 'Visual storytelling rules', kind: 'h' }, { t: 'What to avoid', kind: 'h' } ] });
          if (t > T.sent - 0.05) MKC.still(g, 'c_lineup', 880, 100 + (1 - b) * -700, 860, 430, { frame: 'photo', rot: 1.5 });
          const up = t > T.sent + 0.2;
          MKC.hero(c, { x: 1700, y: 1030, s: 0.52, face: -1, pose: 'stand', mood: up ? 'smile' : 'keen', look: up ? [0.5, -1] : [1, -0.2], turn: up ? 0.2 : 0.5 });
        } },
      { at: T.aim, name: 'the forced laugh on the monitor, Chaz and Ron frozen (final 2:41, picture only); you smile, then you stop', in: { type: 'cut' },
        clips: [{ name: 'c_laugh', rect: [150, 140, 1240, 698], srcIn: 161.3, audio: false }],
        draw(c) {
          MKC.bg(c, ROSE); MKC.clip(c, { bezel: 'monitor', stand: true });
          const t = c.t, und = t > T.under + 0.2;
          MKC.hero(c, { x: 1680, y: 1012, s: 0.6, face: -1, pose: und ? 'hand_mouth' : 'stand', mood: und ? 'oops' : (t > T.laugh ? 'smile' : 'keen'), look: [1, -0.15], turn: 0.4 });
        } },
      { at: T.bright, name: 'Hell stays bright on the monitor: the corridor, Stan alone, the noodles (picture only); the treatment\'s own rule beside it', in: { type: 'cut' },
        clips: [{ name: 'c_noodles', rect: [110, 170, 1120, 630], srcIn: 350.3, audio: false }],
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor' });
          const k = MKC.slideIn(t, T.lonely - 0.3, 0.5);
          MKC.note(g, 1300 + (1 - k) * 700, 230, 520, '"Don\'t desaturate or turn Hell depressing. Keep the colours bright…"', { head: 'The treatment', headPx: 48, px: 50, rot: 2, color: '#FFF1C9' });
        } },
      { at: T.day, name: 'the org chart corrected: Karen down, Stan up to Level 9-B Manager; you nod', push: { from: 1.0, to: 1.03, x: 820, y: 520 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const u = FILM.ease.inOutCubic(seg(t, T.made, T.made + 0.5));
          const row = [['gary', 600], ['chaz', 870], ['piper', 1140], ['ron', 1410]];
          // a card moving between the row (330, ROW_Y; 210 px) and the top (TOP; 260 px): k = 1 at the top
          const at = k => [lerp(330, TOP[0], k), lerp(ROW_Y, TOP[1], k), lerp(210, 260, k)];
          const S = at(u), K = at(1 - u), top = u > 0.5 ? S : K;
          g.save(); g.lineWidth = 6; g.strokeStyle = '#8A6F7E'; g.lineCap = 'round';
          g.beginPath(); g.moveTo(820, 230); g.lineTo(top[0], top[1] - top[2] / 2); g.stroke();
          g.beginPath(); g.moveTo(top[0], top[1] + top[2] / 2 + 46); g.lineTo(top[0], 640); g.moveTo(330, 640); g.lineTo(1410, 640); [330, 600, 870, 1140, 1410].forEach(x => { g.moveTo(x, 640); g.lineTo(x, 690); }); g.stroke(); g.restore();
          STAGE.pill(c, 820, 190, 'UPPER MANAGEMENT', { size: 52 });
          row.forEach(([n, x]) => { MKC.still(g, 'c_face_' + n, x - 105, ROW_Y - 105, 210, 210, { frame: 'photo' }); MK.nameChip(g, n, x, ROW_Y + 160, { px: 48, color: C.PLUM }); });
          const card = (who, p, k) => { MKC.still(g, 'c_face_' + who, p[0] - p[2] / 2, p[1] - p[2] / 2, p[2], p[2], { frame: 'photo' }); MK.nameChip(g, who, p[0], p[1] + p[2] / 2 + lerp(55, 45, k), { px: 48, color: who === 'stan' ? '#B5483F' : C.PLUM }); };
          card('karen', K, 1 - u); card('stan', S, u);
          const a = MKC.slideIn(t, T.made + 0.2, 0.45); if (a > 0) { g.save(); g.globalAlpha *= Math.min(1, a * 1.5); MK.chip(g, 'LEVEL 9-B MANAGER', S[0] + 180 + 230 * a, S[1] - 20, { px: 50, color: '#B5483F' }); g.restore(); }
          MKC.hero(c, { x: 1700, y: 1020, s: 0.5, face: -1, pose: 'stand', mood: u > 0.9 ? 'smile' : 'keen', look: [1, -0.4], turn: 0.4, nod: FILM.nod(t, [T.boss + 0.2]) * 0.4 });
        } },
      { at: T.reason, name: 'the author\'s sheet of Stan\'s corner pushes in until the STAN / MANAGER plate reads; on "no life" it pulls back to the bare corner', push: { from: 1.0, to: 1.02, x: 710, y: 510 },
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          const R = [110, 110, 1200, 800];
          const kin = FILM.ease.inOutSine(seg(t, T.reason + 0.2, T.authority + 0.1)), kout = FILM.ease.inOutSine(seg(t, T.nolife - 0.1, T.nolife + 0.9));
          const zoom = lerp(lerp(1, 4.2, kin), 1.25, kout), fx = lerp(lerp(0.5, PLATE.u, kin), 0.42, kout), fy = lerp(lerp(0.5, PLATE.v, kin), 0.55, kout);
          const o = { frame: 'photo', zoom, fx, fy };
          MKC.still(g, 'c_e06', R[0], R[1], R[2], R[3], o);
          const p = MKC.at('c_e06', R[0], R[1], R[2], R[3], o, PLATE.u, PLATE.v), q0 = MKC.at('c_e06', R[0], R[1], R[2], R[3], o, PLATE.u0, PLATE.v), q1 = MKC.at('c_e06', R[0], R[1], R[2], R[3], o, PLATE.u1, PLATE.v);
          const rx = (q1[0] - q0[0]) * 0.72;
          g.save(); g.beginPath(); g.rect(R[0], R[1], R[2], R[3]); g.clip();
          MKC.ring(g, p[0], p[1], rx, rx * 0.62, seg(t, T.authority, T.authority + 0.5) * (1 - seg(t, T.nolife - 0.1, T.nolife + 0.2)), { color: '#FFD04A', lw: 12 });
          g.restore();
          MKC.hero(c, { x: 1640, y: 1020, s: 0.6, face: -1, pose: t > T.nolife ? 'think' : 'stand', mood: t > T.nolife ? 'sober' : 'keen', look: [1, -0.4], turn: 0.4 });
        } },
      { at: T.line, name: 'the line cards fan out; L47 waits, marked proposed; the author\'s YES comes from the author\'s chair; you watch it land', push: { from: 1.0, to: 1.03, x: 860, y: 520 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          const fan = FILM.ease.outCubic(seg(t, T.line, T.line + 0.9)), nums = ['L05', 'L09', 'L14', 'L19', 'L26', 'L33', 'L40', 'L54', 'L58', 'L62'];
          nums.forEach((n, i) => { const a = lerp(0, (i - (nums.length - 1) / 2) * 0.15, fan); g.save(); g.translate(760, 1010); g.rotate(a); g.translate(0, -660);
            MKC.rr(g, -100, -70, 200, 160, 14); MKC.fs(g, '#FFFFFF', 4); MKC.rr(g, -100, -70, 200, 60, 14); g.save(); g.clip(); g.fillStyle = C.PLUM; g.fillRect(-100, -70, 200, 60); g.restore();
            MKC.text(g, n, -88, -40, { px: 48, weight: 900, color: '#FFFFFF' }); g.restore(); });
          const k = MKC.slideIn(t, T.line + 0.4, 0.5);
          MKC.lineCard(g, 760, 560 + (1 - k) * 300, { n: 'L47', who: 'KAREN', proposed: true, approved: seg(t, T.yes + 0.35, T.yes + 0.7), line: '"No, I said the blue one."', w: 900, h: 230, px: 50, alpha: k });
          // the author's chair: the YES lands on it on "says yes"; then the card is approved
          MKC.authorChair(c, 1500, 1012, 0.78, { stamp: { text: 'YES', k: seg(t, T.yes + 0.05, T.yes + 0.3), color: '#2F8F4E' } });
          const ln = seg(t, T.yes + 0.3, T.yes + 0.7); if (ln > 0) { g.save(); g.setLineDash([14, 12]); g.lineWidth = 6; g.strokeStyle = '#2F8F4E'; g.lineCap = 'round'; g.beginPath(); g.moveTo(1420, 560); g.quadraticCurveTo(1330, 470, lerp(1420, 1215, ln), lerp(560, 450, ln)); g.stroke(); g.restore(); }
          MKC.hero(c, { x: 1790, y: 1020, s: 0.5, face: -1, pose: 'stand', mood: t > T.yes + 0.5 ? 'smile' : 'keen', look: t > T.says - 0.3 && t < T.yes + 0.5 ? [0.8, 0.1] : [1, -0.3], turn: 0.4, nod: FILM.nod(t, [T.yes + 0.8]) * 0.4 });
        } },
      { at: T.four, name: 'L01-L04 stay proposed, grey and struck through; take 1 plays its wordless chatter on the monitor (its own sound in the pause)', in: { type: 'cut' },
        clips: [{ name: 'c_chatter', rect: [1010, 300, 820, 461], srcIn: CHAT_END - 0.55 - (T.chatterOn - T.four), to: T.chatterOn - T.four, audio: false },
          { name: 'c_chatter', rect: [1010, 300, 820, 461], srcIn: CHAT_END - 0.55, from: T.chatterOn - T.four, to: T.chatterOn + 0.55 - T.four, audio: true, gain: -3, fade: [0.04, 0.08] }],   // 0.55 s, ending at src 46.08, with air on both sides
        draw(c) {
          MKC.bg(c, ROSE); const g = c.g, t = c.t;
          const L = [['L01', 'ANNOUNCER', '"Productivity pills are available at every dispenser. Side effects may include eternity."'], ['L02', 'GARY', '"Don\'t you dare. Don\'t you dare jam on me."'],
            ['L03', 'PIPER', '"—and then he shows up to brunch in a cape."'], ['L04', 'KAREN', '"Intake reports by noon, people!"']];
          L.forEach(([n, who, line], i) => { const t0 = T.four + i * 0.12, gr = seg(t, T.chatter - 0.3 + i * 0.15, T.chatter + 0.3 + i * 0.15);
            MKC.lineCard(g, 500 + (i % 2 ? 10 : -10), 175 + i * 224, { n, who, line, proposed: true, w: 840, h: 210, px: 48, maxLines: 2, lineY: 112, dim: gr > 0.5, strike: gr, rot: i % 2 ? 0.8 : -0.8, k: seg(t, t0, t0 + 0.35) }); });
          MKC.clip(c, { bezel: 'monitor', label: 'take 1', stand: true });
        } },
      { at: T.copy, name: 'L55 and what happens if it is refused; the Copy-this card; you think it over', push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, ROSE2); const g = c.g, t = c.t;
          MKC.lineCard(g, 820, 230, { n: 'L55', who: 'CHAZ', proposed: true, line: '"Oh, come on."', w: 1100, h: 230, px: 60, lineY: 128, k: seg(t, T.copy, T.copy + 0.35) });
          const k = MKC.slideIn(t, T.copy + 1.2, 0.5);
          if (k > 0) MKC.note(g, 300, 400 + (1 - k) * 60, 1060, 'Cut 3\'s line becomes "(Chaz\'s groan, no words)".', { head: 'If not approved', headPx: 48, px: 56, color: '#FFF1C9', rot: -1 });
          MKC.hero(c, { x: 1730, y: 1010, s: 0.52, face: -1, pose: 'think', mood: t > T.refused ? 'keen' : 'sober', look: [1, -0.3], turn: 0.4 });
          MK.copyCard(c, 'Every proposed line says what happens if it\'s refused.', T.copy, T.next);
        } },
    ],
  });
})();
