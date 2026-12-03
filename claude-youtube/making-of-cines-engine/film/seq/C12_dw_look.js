/* C12 · A 2D LOOK, AND THE REFERENCES ("This film is drawn" to "not what was planned")
   Stan chewing his pen in the intro (picture only) with the chapter card; the author's note in the terminal, the camera on
   the desk swapped for an animator's light box; the live-action template's headings fly across into the 2D template's,
   same sections, same order; take 5's cut 2 with its [LAYOUT] line, and the live-action [CAM] line struck out; the
   author's open-office sheet with its key and rim ringed; the StillsLab study list tallying up (no frames shown); the
   pick's note beside the D-Word's own grin; the author's "flame throwers" message; the FrameThrower titles, Hozuki's
   Coolheadedness lit (no frames shown); the study table stamped NEVER ATTACHED and the seven attached images in order;
   take 9's last frame pinned to the board, its mark gone, now E07; E06 against E07 under the Copy-this card. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  MK.add({
    c_pen: 'out/media/c/c_pen.jpg', c_k5cut2: 'out/media/c/c_k5cut2.jpg', c_grin: 'out/media/c/c_grin.jpg', c_k9last: 'out/media/c/c_k9last.jpg',
    c_e01: DW + 'refs/E01_open-office.png', c_e03: DW + 'refs/E03_break-room.png', c_e06: DW + 'refs/E06_stans-corner.png', c_e07: DW + 'refs/E07_stans-corner.png',
    c_c01: DW + 'refs/C01_stan_sheet.png', c_c02: DW + 'refs/C02_ron_sheet.png', c_c03: DW + 'refs/C03_chaz_sheet.png', c_c08: DW + 'refs/C08_stan_acting-poses.png',
    c_p01: DW + 'refs/P01_break-room-dressing.png', c_p05: DW + 'refs/P05_the-extended-break.png', c_lineup: DW + 'refs/C00_lineup.png',
  });
  MK.addClips({ c_pen: { src: DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('this film is drawn'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    drawn: W('this film is drawn'), cel: W('2d cel animation'), stopped: W('osita stopped claude'), camera: W('no camera words'), not3d: W('this is not 3d'),
    rewrote: W('so claude rewrote'), same: W('same sections'), order: W('same order'), shot: W('a shot is described'), fills: W('what fills the frame'), lens: W('not by a lens'),
    light: W('one painted light plan'), cream: W('cream ceiling light'), lava: W('lava glowing'), study: W('for study'), three: W('nearly three thousand'), lab: W('stills lab'),
    pick: W('each pick says'), grin: W('a grin held too long'), forced: W('stans forced laugh'), ft: W('osita also connected'), words: W('in their words'), flame: W('flamethrowers'),
    anime: W('it found an anime'), bureau: W('bureaucracy'), none: W('none of these is ever attached'), attached: W('attached'), only: W('only the films own pictures'), model: W('go to the model'),
    once: W('and once the model'), last: W('its last frame'), becomes: W('becomes the next'), copy: W('copy this'),
  };
  T.next = FILM.W('who pressed the button');
  const C = MKC.C, LIL = '#E3D3EC', LIL2 = '#EADFF0', DARK = '#2B2F36';
  // the live-action template's headings and the 2D template's (.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt-2d.md)
  const SWAP = [['MOVIE COLOR', 'COLOUR KEY'], ['Camera package', 'Layout and timing'], ['FIRST-FRAME ANCHOR', 'OPENING LAYOUT'], ['SHOT-BY-SHOT', 'CUT-BY-CUT'], ['[CAM]', '[LAYOUT]'], ['PHYSICS LOCKS', 'ANIMATION LOCKS']];
  // REFERENCES_STILLSLAB.md: frames looked at per gallery
  const LAB = [['Paperman', 58, '58'], ['Fantastic Mr. Fox', 263, '263'], ['Into the Spider-Verse', 385, '385'], ['Across the Spider-Verse', 478, '478'], ['My Neighbor Totoro', 244, '244'], ['Perfect Blue', 88, '88'], ['Arcane', 890, '890 of 1,825'], ['Your Name', 359, '359']];
  // take 5's references in their numbered order (prompts/K05_whats-funny.md)
  const REFS = [['c_c01', 'C01'], ['c_c03', 'C03'], ['c_c02', 'C02'], ['c_c08', 'C08'], ['c_e03', 'E03'], ['c_p01', 'P01'], ['c_p05', 'P05']];

  FILM.seq({
    id: 'C12', title: 'A 2D look, and the references', chapter: 'A 2D look, and the references', from: T.drawn,
    sound(S) {
      S.cue('whoosh_2', T.camera + 0.1, { x: 980 }); S.cue('card_land_2', T.not3d + 0.2, { x: 980 });
      [0, 1, 2, 3, 4, 5].forEach(i => S.cue('flip', T.rewrote + 0.4 + i * 0.55, { x: 960 }));
      S.cue('chalk_stroke', T.lens + 0.1, { x: 1500 });
      S.cue('chalk_stroke', T.cream, { x: 900 }); S.cue('chalk_stroke', T.lava, { x: 1100 });
      S.cue('meter_1', T.study + 0.3, { x: 1500 });
      S.cue('page_flip', T.pick, { x: 500 });
      S.cue('typing', T.ft + 0.3, { x: 600 }); S.cue('pop', T.flame + 0.05, { x: 1300 });
      S.cue('stamp', T.attached + 0.25, { x: 900 }); S.cue('card_land_1', T.only + 0.2, { x: 960 });
      S.cue('card_land_3', T.last + 0.3, { x: 1200 }); S.cue('fade_shimmer', T.becomes, { x: 1200 });
    },
    shots: [
      { at: T.drawn, name: 'Stan chewing his pen in the intro (picture only); the chapter card; you watch', in: { type: 'cut' },
        clips: [{ name: 'c_pen', rect: [100, 290, 1180, 664], srcIn: 5.6, audio: false }],
        draw(c) {
          MKC.bg(c, LIL); MKC.clip(c, { bezel: 'frame' });
          MKC.hero(c, { x: 1640, y: 1010, s: 0.62, face: -1, pose: 'stand', expr: 'happy', look: [1, -0.1], turn: 0.4 });
          STAGE.chapterCard(c, T.drawn + 0.05, T.drawn + 2.1, 'A 2D look, and the references', { x: 960, y: 150, scale: 0.6 });
        } },
      { at: T.stopped, name: 'the author\'s note in the terminal; the camera on the desk is swapped for an animator\'s light box', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 600 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          MK.term(g, 90, 90, 1060, 380, { title: 'Claude Code', px: 40, typed: (t - T.stopped) * 60, lines: [{ text: '> Osita', color: '#F2C37A' }, 'we will use 2D terms,', 'not 3D terms, not 3D or', { text: 'camera and film terms', color: '#FFD98A' }] });
          // the desk
          g.save(); MKC.rr(g, -40, 780, 2000, 60, 10); MKC.fs(g, '#B98C5E', 5); g.fillStyle = '#9C7148'; g.fillRect(-40, 840, 2000, 260); g.restore();
          const out = seg(t, T.camera + 0.15, T.camera + 0.65, 'inCubic'), inn = MKC.slideIn(t, T.not3d + 0.1, 0.5);
          if (out < 1) MKC.icon(g, 'camera', 640 - out * 900, 690 - Math.sin(out * Math.PI) * 120, 1.5, { rot: -out * 1.5 });
          if (t > T.camera && t < T.camera + 0.6) MKC.icon(g, 'cross', 640, 600, 1.6 * MKC.pop(seg(t, T.camera, T.camera + 0.3)));
          if (inn > 0) MKC.icon(g, 'lightbox', 640 + (1 - inn) * 1400, 690, 1.6);
          MKC.hero(c, { x: 1560, y: 1040, s: 0.68, face: -1, pose: t > T.not3d ? 'point' : 'stand', expr: t > T.not3d ? 'happy' : 'neutral', look: [1, 0.3], turn: 0.45 });
        } },
      { at: T.rewrote, name: 'the live-action headings fly across into the 2D template; same sections, same order', push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, LIL); const g = c.g, t = c.t;
          const ROW0 = 250, RH = 104;
          MKC.page(g, 80, 90, 720, 900, { title: 'LIVE ACTION', titleColor: '#5A6472', rows: [] });
          MKC.page(g, 1120, 90, 720, 900, { title: '2D CEL', titleColor: C.PLUM, rows: [] });
          SWAP.forEach(([a, b], i) => {
            const t0 = T.rewrote + 0.4 + i * 0.55, u = FILM.ease.inOutCubic(seg(t, t0, t0 + 0.5)), y = ROW0 + i * RH;
            MKC.text(g, String(i + 1), 128, y, { px: 44, weight: 900, color: '#9AA0AA' }); MKC.text(g, String(i + 1), 1168, y, { px: 44, weight: 900, color: '#C4A8BC' });
            MKC.text(g, a, 180, y, { px: 48, weight: 800, color: u > 0 ? '#B3B8C0' : '#2D3340' });
            if (u > 0 && u < 1) { const x = lerp(180, 1220, u); MKC.text(g, u < 0.5 ? a : b, x, y - Math.sin(u * Math.PI) * 50, { px: 48, weight: 900, color: C.PLUM }); }
            if (u >= 1) MKC.text(g, b, 1220, y, { px: 48, weight: 900, color: C.PLUM });
          });
          const k = seg(t, T.same, T.same + 0.5);
          if (k > 0) SWAP.forEach((_, i) => { const y = ROW0 + i * RH; g.save(); g.globalAlpha *= k; g.setLineDash([14, 12]); g.beginPath(); g.moveTo(820, y); g.lineTo(820 + 280 * Math.min(1, k * 1.2), y); g.lineWidth = 5; g.strokeStyle = '#8A6F7E'; g.stroke(); g.restore(); });
          if (t > T.order) SWAP.forEach((_, i) => { const p = 1 + 0.25 * Math.sin(seg(t, T.order + i * 0.06, T.order + i * 0.06 + 0.3) * Math.PI); [128, 1168].forEach(x => MKC.text(g, String(i + 1), x, ROW0 + i * RH, { px: 44 * p, weight: 900, color: '#B5483F' })); });
        } },
      { at: T.shot, name: 'take 5, cut 2 with its [LAYOUT] line; the live-action [CAM] line with a lens is struck out', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 600, y: 500 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          const R = [80, 120, 1060, 596];
          MKC.still(g, 'c_k5cut2', R[0], R[1], R[2], R[3], { frame: 'photo', label: 'TAKE 5 · CUT 2' });
          const k1 = seg(t, T.fills - 0.2, T.fills + 0.5), k2 = seg(t, T.fills + 0.4, T.fills + 1.1);
          MKC.ring(g, R[0] + R[2] * 0.3, R[1] + R[3] * 0.55, 230, 300, k1, { color: '#FFD04A' });
          MKC.ring(g, R[0] + R[2] * 0.78, R[1] + R[3] * 0.68, 210, 190, k2, { color: '#7FD3E0' });
          const a = MKC.slideIn(t, T.shot + 0.3, 0.5);
          MKC.note(g, 1200 + (1 - a) * 500, 120, 640, 'Stan from the waist up at the left, the couch and the two below him at the right', { head: '[LAYOUT]', headPx: 44, px: 48, color: '#FFFFFF', headColor: C.PLUM });
          const b = MKC.slideIn(t, T.lens - 0.6, 0.45);
          if (b > 0) { MKC.note(g, 1200 + (1 - b) * 500, 690, 640, 'medium-wide, 40 mm, eye height', { head: '[CAM] · LIVE ACTION', headPx: 40, px: 48, color: '#E9ECF0', headColor: '#5A6472',
            stamp: (q, w, h) => { const s = seg(t, T.lens + 0.05, T.lens + 0.4); if (s <= 0) return; q.save(); q.lineCap = 'round'; q.lineWidth = 12; q.strokeStyle = '#D14A44'; q.beginPath(); q.moveTo(24, h * 0.62); q.lineTo(24 + (w - 48) * s, h * 0.62); q.stroke(); q.restore(); } }); }
        } },
      { at: T.light, name: 'the author\'s open-office sheet: the ceiling panels ringed as the key, the lava windows as the rim', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 960, y: 420 },
        draw(c) {
          MKC.bg(c, LIL); const g = c.g, t = c.t;
          const R = [190, 70, 1540, 866], o = { frame: 'photo' };
          MKC.still(g, 'c_e01', R[0], R[1], R[2], R[3], o);
          const P = (u, v) => MKC.at('c_e01', R[0], R[1], R[2], R[3], o, u, v);
          [[0.44, 0.05, 150, 46], [0.507, 0.155, 110, 36], [0.15, 0.07, 120, 40], [0.81, 0.032, 150, 40]].forEach(([u, v, rx, ry], i) => { const p = P(u, v); MKC.ring(g, p[0], p[1], rx, ry, seg(t, T.cream + i * 0.15, T.cream + i * 0.15 + 0.4), { color: '#FFE9A8' }); });
          const p = P(0.66, 0.41); MKC.ring(g, p[0], p[1], 560, 70, seg(t, T.lava, T.lava + 0.6), { color: '#FF7A45' });
          const a = MKC.slideIn(t, T.cream + 0.5, 0.4), b = MKC.slideIn(t, T.lava + 0.5, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'KEY · THE CEILING', 760, 290, { px: 48, color: '#B07A2A' }); g.restore(); }
          if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, 'RIM · THE FURNACE', 1240, 560, { px: 48, color: '#C2432F' }); g.restore(); }
        } },
      { at: T.study, name: 'the StillsLab study list tallies up, frame counts only, no frames; you read along', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 700, y: 520 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          const tick = i => T.study + 0.5 + i * 0.42;
          MKC.page(g, 90, 70, 1060, 940, { title: 'STILLSLAB · STUDY ONLY', titleColor: C.PLUM, rowGap: 14, rows: LAB.map(([n, v, s], i) => ({ t: n, sub: s, kind: 'b', px: 50, lit: t > tick(i) && t < tick(i) + 0.42 ? 1 : 0, dim: t < tick(i) })) });
          let sum = 0; LAB.forEach(([n, v], i) => { sum += v * seg(t, tick(i), tick(i) + 0.35); });
          MKC.text(g, Math.round(sum).toLocaleString('en-US'), 1500, 290, { px: 150, weight: 900, color: '#FFFFFF', align: 'center', outline: true });
          MKC.text(g, 'frames looked at', 1500, 410, { px: 52, weight: 800, color: C.PLUM, align: 'center' });
          MKC.hero(c, { x: 1560, y: 1030, s: 0.5, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.2], turn: 0.4 });
        } },
      { at: T.pick, name: 'the pick\'s note: Fantastic Mr. Fox, frame 17, "a toothy grin held too long"; the D-Word\'s own grin beside it', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 1300, y: 500 },
        draw(c) {
          MKC.bg(c, LIL); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.pick, 0.45);
          MKC.note(g, 80 - (1 - a) * 600, 250, 720, 'a toothy grin held too long, the eyes not joining in', { head: 'FANTASTIC MR. FOX · FRAME 17', headPx: 40, px: 54, color: '#FFF1C9', rot: -2 });
          MKC.arrow(g, 820, 430, 940, 470, seg(t, T.forced - 0.3, T.forced + 0.2), { color: '#FFD04A' });
          const b = MKC.slideIn(t, T.grin, 0.5);
          if (b > 0) MKC.still(g, 'c_grin', 960, 160 + (1 - b) * 80, 880, 495, { frame: 'photo', alpha: Math.min(1, b * 2), zoom: 1.6, fx: 0.47, fy: 0.42, label: 'THE D-WORD · TAKE 5' });
        } },
      { at: T.ft, name: 'the author\'s message: "i have flame throwers connected"; a flame pops; you laugh', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 700, y: 400 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          MK.term(g, 90, 160, 1160, 330, { title: 'Claude Code', px: 48, typed: (t - T.ft) * 40, cursor: true, lines: [{ text: '> Osita', color: '#F2C37A' }, { text: 'i have flame throwers', color: '#FFD98A' }, { text: 'connected', color: '#FFD98A' }] });
          const st = FILM.pop(t, T.flame, 0.4); if (st.on) MKC.icon(g, 'flame', 670, 700, 1.4 * st.s);
          MKC.hero(c, { x: 1560, y: 1030, s: 0.66, face: -1, pose: t > T.flame ? 'clap' : 'stand', expr: t > T.flame ? 'happy' : 'neutral', look: [1, -0.1], turn: 0.4 });
        } },
      { at: T.anime, name: 'the FrameThrower titles (no frames): Hozuki\'s Coolheadedness lit, Hell as a bureaucracy', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 800, y: 500 },
        draw(c) {
          MKC.bg(c, LIL); const g = c.g, t = c.t;
          const lit = seg(t, T.bureau - 0.3, T.bureau + 0.2);
          MKC.page(g, 100, 140, 1260, 720, { title: 'FRAMETHROWER · ANIMATION LIBRARY', titleColor: '#C2432F', rowGap: 26, rows: [
            { t: 'Hozuki\'s Coolheadedness', kind: 'h', px: 58, lit }, { t: 'demons running Hell as a bureaucracy', kind: 'q', px: 48, indent: 30, gap: 40 },
            { t: 'Heaven\'s Design Team', kind: 'h', px: 54, dim: lit > 0.5 }, { t: 'Zom 100: Bucket List of the Dead', kind: 'h', px: 54, dim: lit > 0.5 }] });
          MKC.hero(c, { x: 1640, y: 1020, s: 0.6, face: -1, pose: t > T.bureau ? 'point' : 'stand', expr: t > T.bureau ? 'happy' : 'neutral', look: [1, -0.25], turn: 0.4 });
        } },
      { at: T.none, name: 'take 5\'s study table stamped NEVER ATTACHED; the seven attached images take their numbers', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          const up = FILM.ease.inOutCubic(seg(t, T.only - 0.2, T.only + 0.5));
          MKC.page(g, 330, 70 - up * 30, 1260, 470, { title: 'Inspiration for each cut (study only, never attached)', titlePx: 44, titleColor: '#5A6472', alpha: 1, rows: [
            { t: 'Cuts 1-2 · Into the Spider-Verse 267', kind: 'b', dim: true }, { t: 'Cuts 4-5 · Fantastic Mr. Fox 17, 11, 296', kind: 'b', dim: true }, { t: 'Cuts 9-10 · Perfect Blue 71', kind: 'b', dim: true }] });
          STAGE.stamp(c, 1300, 360 - up * 30, T.attached + 0.25, 'NEVER ATTACHED', { size: 74, color: '#D14A44', rot: -0.12 });
          REFS.forEach(([k, n], i) => { const kk = seg(t, T.only + 0.1 + i * 0.12, T.only + 0.4 + i * 0.12); if (kk <= 0) return;
            const x = 70 + i * 260, y = 650 + (1 - MKC.slideIn(t, T.only + 0.1 + i * 0.12, 0.35)) * 300;
            MKC.still(g, k, x, y, 220, 150, { frame: 'photo', fit: 'contain', matte: '#EDE3D6' }); MK.chip(g, '@' + (i + 1) + ' ' + n, x + 110, y + 210, { px: 40, color: C.PLUM }); });
        } },
      { at: T.once, name: 'take 9\'s last frame, with its mark, is pinned to the board; the mark goes and it becomes E07', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 1200, y: 500 },
        draw(c) {
          MKC.bg(c, LIL); const g = c.g, t = c.t;
          MK.cork(g, 90, 80, 1740, 900, { items: [
            { img: 'c_e01', x: 40, y: 60, w: 430, h: 242, rot: -2, label: 'E01' }, { img: 'c_e03', x: 40, y: 440, w: 430, h: 242, rot: 1.5, label: 'E03' },
            { img: 'c_e06', x: 540, y: 70, w: 390, h: 260, rot: 1, label: 'E06', pin: '#3A8594' } ] });
          const a = MKC.slideIn(t, T.last - 0.1, 0.55), b = seg(t, T.becomes, T.becomes + 0.6);
          const x = 1080 + (1 - a) * 900, y = 300, w = 680, h = 382;
          if (a > 0) {
            g.save(); g.translate(x + w / 2, y + h / 2); g.rotate(-0.02); g.translate(-w / 2, -h / 2);
            MKC.still(g, 'c_k9last', 0, 0, w, h, { frame: 'photo', alpha: 1 - b });
            if (b > 0) MKC.still(g, 'c_e07', 0, 0, w, h, { frame: 'photo', alpha: b });
            g.beginPath(); g.arc(w / 2, -2, 16, 0, 7); MKC.fs(g, '#D14A44', 3.4);
            // the corner where the mark was, enlarged
            const m = MKC.slideIn(t, T.last + 0.5, 0.4); if (m > 0) { g.save(); g.globalAlpha *= m; g.beginPath(); g.arc(-40, 40, 110, 0, 7); g.save(); g.clip();
              const im = MK.img[b > 0.5 ? 'c_e07' : 'c_k9last']; if (im) g.drawImage(im, 0, 0, im.width * 0.17, im.height * 0.09, -150, -30, 330, im.height * 0.09 / (im.width * 0.17) * 330); g.restore(); g.lineWidth = 6; g.strokeStyle = C.INK; g.stroke(); g.restore(); }
            g.restore();
            const lab = seg(t, T.becomes + 0.4, T.becomes + 0.8); if (lab > 0) { g.save(); g.globalAlpha *= lab; MK.chip(g, 'E07 · STAN\'S CORNER, AS DRAWN', x + w / 2, y + h + 70, { px: 44, color: C.PLUM }); g.restore(); }
            else MK.chip(g, 'TAKE 9 · LAST FRAME', x + w / 2, y + h + 70, { px: 44, color: '#5A6472' });
          }
        } },
      { at: T.copy, name: 'E06, the author\'s sheet, against E07, the corner as the film drew it; E07 stays; Copy this', push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, LIL2); const g = c.g, t = c.t;
          const go = FILM.ease.inOutCubic(seg(t, T.copy + 1.6, T.copy + 2.3));
          MKC.still(g, 'c_e06', 110, 110, 780, 520, { frame: 'photo', rot: -1.5, alpha: 1 - 0.65 * go, label: 'E06 · PLANNED', labelColor: '#5A6472' });
          MKC.still(g, 'c_e07', 1010 - go * 80, 110 - go * 10, 800 + go * 60, 450 + go * 34, { frame: 'photo', rot: 1, label: 'E07 · DRAWN', labelColor: C.PLUM });
          MK.copyCard(c, 'Match what was drawn, not what was planned.', T.copy, T.next);
        } },
    ],
  });
})();
