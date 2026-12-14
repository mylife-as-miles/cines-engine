/* C03 · FROM 3D TO 2D ("The bible's biggest choice" to "never their look")
   1. Two prints side by side: the 3D trailer at left (him in the street, then the snow cloud filling the frame, the hand-off at
      29.5 s); at "becomes 2D" the film's first 2D frame (painted snow strokes) wipes in at right, then the strokes part.
   2. The D-Word's title card (the author's earlier 2D film; no frames); the 2D words land (CUT, [LAYOUT], HELD), then the camera
      words (SHOT, [CAM], CAMERA MOVE, LENS) land and are struck out.
   3. Four cards, each at its words: the clean brown line (#2B1B17), flat colour with one shadow tone (cookie #B77745, shadow
      #875039), painted backgrounds (night #16283F, snow #E1E7EC), drawn on twos (a second's 24 frames, 12 drawings).
   4. The film's warm window in the blue night: COLD, WARM.
   5. The rule in every prompt (K04, K05): the trailer's hot-pink glow gets NEVER PINK; the film's police red beside it, ticked.
   6. Klaus, The Snowman, Wolfwalkers as "not shown" cards (no images), what each lends under it; the locks shut at "never their
      look".
   Facts: research/01_one_more_christmas.md section 2; the bible's colour script (Night #16283F, Snow #E1E7EC, Cookie #B77745,
   Shadow #875039, Police red #C64B58, Amber #F2CB8A); the line #2B1B17 from prompts/refs/README.md (the sheets' line colour);
   the trailer's pink on snow #953063 (read off its frame at 24.5 s); K04 and K05 ("Animated on twos, about 12 drawings a second";
   "[LAYOUT] ... background held"; "No camera moves, no depth of field, no lens effects"; "Never pink, never magenta"; the
   influences and their purposes); the 2D words from the handbook's 2D auteur template (shots become cuts, [CAM] becomes
   [LAYOUT]). Stills: tools/media/c01_03.sh. */
(function () {
  'use strict';
  const M = 'out/media/omc/c01_03/';
  MK.add({ a_tr_2850: M + 'tr_2850.jpg', a_tr_2950: M + 'tr_2950.jpg', a_tr_pink: M + 'tr_pink.jpg', a_fm_0000: M + 'fm_0000.jpg', a_fm_0050: M + 'fm_0050.jpg',
    a_fm_red: M + 'fm_red.jpg', a_crop_line: M + 'crop_line.jpg', a_crop_flat: M + 'crop_flat.jpg', a_crop_bg: M + 'crop_bg.jpg' });
  const { W, Wend } = FILM.from(FILM.W("The bible's biggest choice"));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W("The bible's biggest choice"), trailer: W("trailer's"), fills: W('fills'), becomes: W('becomes 2D'), cel: W('cel'), anim: W('animation'),
    made: W("It's made"), dword: W('D-Word'), words2d: W('words'), camera: W('camera words'), cwords: W('camera words') + 0.32,   // "words." (its end runs on to the next shot)
    line: W('A clean brown line'), clean: W('clean'), brown: W('brown'), lineW: W('line'), flat: W('Flat colour'), colour: W('colour with'),
    shadow: W('shadow tone'), tone: W('tone'), painted: W('Painted backgrounds'), backgrounds: W('backgrounds'), drawn: W('Drawn on twos'), twos: W('twos'),
    cold: W('Cold outside'), warm: W('warm inside'),
    rule: W('And one rule'), every: W('prompt'), pink: W('never pink'), pinkW: W('pink'),
    klaus: W('Klaus'), snowman: W('The Snowman'), wolf: W('Wolfwalkers'), grammar: W('grammar'), look: W('never their look'),
  };
  const INK = MK.C.INK, TEAL = MK.C.TEAL, ORANGE = MK.C.ORANGE, RED = '#D9443B', DARK = '#2B2F36', MONO = "'DejaVu Sans Mono', 'Menlo', monospace";

  // ---- local pieces (this chapter's only)
  const fadeIn = (g, k) => { g.globalAlpha *= clamp(k * 3, 0, 1); };
  const rise = k => (1 - FILM.ease.outCubic(clamp(k, 0, 1))) * 24;   // things that settle in (no pop): a short rise
  function dropChip(g, text, x, y, k, color, o) {
    if (k <= 0) return; o = o || {}; g.save(); fadeIn(g, k); MK.chip(g, text, x, y - (1 - FILM.ease.outCubic(clamp(k, 0, 1))) * 26, Object.assign({ px: 48, color }, o)); g.restore();
  }
  // a cream print (the still's frame): key, a second key crossfading in at x2 (0..1), the image wiped in from the left to rv (0..1)
  function print(g, x, y, w, h, o) {
    o = o || {}; const k = o.k == null ? 1 : o.k; if (k <= 0) return; const s = MKC.pop(k);
    g.save(); fadeIn(g, k); g.translate(x + w / 2, y + h / 2); if (o.rot) g.rotate(o.rot * Math.PI / 180); g.scale(s, s); g.translate(-w / 2, -h / 2);
    MK.rr(g, -14 + 10, -14 + 12, w + 28, h + 28, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -14, -14, w + 28, h + 28, 8); MK.fs(g, '#F3E3C8', 4.6);
    g.fillStyle = '#FFFDF7'; g.fillRect(0, 0, w, h);
    const rv = o.reveal == null ? 1 : clamp(o.reveal, 0, 1);
    if (rv > 0) {
      g.save(); g.beginPath(); g.rect(0, 0, w * rv, h); g.clip();
      if (o.key) MK.drawImg(g, MK.img[o.key], 0, 0, w, h, 'cover');
      if (o.key2 && o.x2 > 0) { g.save(); g.globalAlpha *= clamp(o.x2, 0, 1); MK.drawImg(g, MK.img[o.key2], 0, 0, w, h, 'cover'); g.restore(); }
      g.restore();
      if (rv < 1) { MK.line(g, w * rv, 0, w * rv, h, 6, ORANGE); }
    } else { g.save(); g.setLineDash([18, 14]); g.lineWidth = 4; g.strokeStyle = '#B8BEC6'; g.strokeRect(16, 16, w - 32, h - 32); g.restore(); }
    g.beginPath(); g.rect(0, 0, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    g.restore();
  }
  // a colour swatch and its hex, the hex in mono at 48 px
  function swatch(g, col, hex, x, y, k) {
    if (k <= 0) return; g.save(); fadeIn(g, k);
    g.save(); g.translate(x + 32, y); MK.rr(g, -32, -32, 64, 64, 10); MK.fs(g, col, 4); g.restore();
    MK.text(g, hex, x + 84, y + 2, { px: 48, mono: true, w: 700, color: DARK });
    g.restore();
  }
  // a word card: a title band, then rows (mono), each landing at its k and struck out at its strike (0..1)
  function wordCard(g, x, y, w, h, title, color, tk, rows, titleK) {
    if (tk <= 0) return; const s = MKC.pop(tk);
    g.save(); fadeIn(g, tk); g.translate(x + w / 2, y + h / 2); g.scale(s, s); g.translate(-x - w / 2, -y - h / 2);
    MK.rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    MK.rr(g, x, y, w, h, 18); MK.fs(g, '#FFFFFF', 4.6);
    const th = 104; g.save(); MK.rr(g, x, y, w, th, 18); g.clip(); g.fillStyle = color; g.fillRect(x, y, w, th); g.restore();
    MK.line(g, x, y + th, x + w, y + th, 3.4, INK);
    const tlk = titleK == null ? 1 : titleK; if (tlk > 0) { g.save(); g.globalAlpha *= clamp(tlk * 3, 0, 1); MK.text(g, title, x + w / 2, y + th / 2 + 2, { px: 56, w: 900, align: 'center', color: '#FFFFFF' }); g.restore(); }
    rows.forEach((r, i) => {
      if (r.k <= 0) return; const cy = y + th + 82 + i * 108;
      g.save(); fadeIn(g, r.k); g.translate(0, (1 - FILM.ease.outCubic(clamp(r.k, 0, 1))) * 18);
      const ww = MK.text(g, r.t, x + w / 2, cy, { px: 60, mono: true, w: 700, align: 'center', color: r.strike > 0 ? '#8E96A0' : DARK }) || 0;
      if (r.strike > 0) {
        g.font = '700 60px ' + MONO; const tw = g.measureText(r.t).width, x0 = x + w / 2 - tw / 2 - 14, k = clamp(r.strike, 0, 1);
        g.lineWidth = 9; g.strokeStyle = RED; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, cy + 2); g.lineTo(x0 + (tw + 28) * k, cy - 4 * k); g.stroke();
      }
      g.restore();
    });
    g.restore();
  }
  // the D-Word's title card (the author's earlier 2D film: its name only)
  function titleCard(g, x, y, k) {
    if (k <= 0) return; const s = MKC.pop(k), w = 620, h = 150;
    g.save(); fadeIn(g, k); g.translate(x, y); g.scale(s, s);
    MK.rr(g, -w / 2 + 10, -h / 2 + 12, w, h, 16); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 16); MK.fs(g, '#23262D', 4.6);
    MK.rr(g, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 10); g.lineWidth = 3; g.strokeStyle = '#F2CB8A'; g.stroke();
    MK.text(g, 'THE D-WORD', 0, 4, { px: 72, w: 900, align: 'center', color: '#FFFFFF' });
    g.restore();
  }
  // a look card: an image square at left, its name and swatches at right
  function lookCard(g, x, y, w, h, k, drawImage, lines, sw) {
    if (k <= 0) return;
    g.save(); fadeIn(g, k); g.translate(0, -rise(k));
    MK.rr(g, x + 12, y + 14, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    MK.rr(g, x, y, w, h, 18); MK.fs(g, '#FFFFFF', 4.6);
    const iw = 300, ih = h - 60; drawImage(g, x + 30, y + 30, iw, ih);
    const tx = x + 30 + iw + 34;
    lines.forEach(([txt, lk, col], i) => { if (lk <= 0) return; g.save(); fadeIn(g, lk); MK.text(g, txt, tx, y + 72 + i * 64, { px: 48, w: 900, color: col || DARK }); g.restore(); });
    sw.forEach(([col, hex, sk], i) => swatch(g, col, hex, tx, y + h - 64 - (sw.length - 1 - i) * 84, sk));
    g.restore();
  }
  const imgSquare = key => (g, x, y, w, h) => {
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[key], x, y, w, h, 'cover'); g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
  };
  // a second of film on twos: 24 frames (4 rows of 6), a new drawing on every other frame (a dot), held on the next (a dash);
  // the playhead walks the frames at 24 a second from the card's landing
  const twosChart = t0 => (g, x, y, w, h) => {
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.fillStyle = '#FFF6E6'; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    const cw = (w - 32) / 4, ch = (h - 32) / 6, f = Math.max(0, Math.floor((g.__t - t0) * 24)) % 24;
    for (let i = 0; i < 24; i++) {
      const cx = x + 16 + (i % 4) * cw, cy = y + 16 + Math.floor(i / 4) * ch, on = i === f;
      MK.rr(g, cx + 4, cy + 4, cw - 8, ch - 8, 8); MK.fs(g, on ? '#FFD98A' : '#FFFFFF', 2.6);
      if (i % 2 === 0) { g.beginPath(); g.arc(cx + cw / 2, cy + ch / 2, 12, 0, 7); MK.fs(g, '#B77745', 2.6); }
      else MK.line(g, cx + cw / 2 - 14, cy + ch / 2, cx + cw / 2 + 14, cy + ch / 2, 5, '#8E96A0');
    }
    g.restore();
  };
  // a prompt page (the K04 / K05 prompts), small, its name in the title band
  function promptPage(g, x, y, name, rot, k) {
    if (k <= 0) return; const w = 150, h = 190;
    g.save(); fadeIn(g, k); g.translate(x, y - rise(k)); g.rotate(rot);
    MK.rr(g, -w / 2 + 8, -h / 2 + 9, w, h, 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 10); MK.fs(g, '#FFFFFF', 3.4);
    g.save(); MK.rr(g, -w / 2, -h / 2, w, 66, 10); g.clip(); g.fillStyle = TEAL; g.fillRect(-w / 2, -h / 2, w, 66); g.restore();
    MK.line(g, -w / 2, -h / 2 + 66, w / 2, -h / 2 + 66, 3, INK);
    MK.text(g, name, 0, -h / 2 + 35, { px: 48, w: 900, align: 'center', color: '#FFFFFF' });
    for (let i = 0; i < 4; i++) MK.line(g, -w / 2 + 20, -h / 2 + 92 + i * 22, w / 2 - 20 - (i === 3 ? 44 : 0), -h / 2 + 92 + i * 22, 5, '#C9CED6');
    g.restore();
  }
  function stamp(g, text, x, y, k, col) {   // a rubber stamp lands (as C07's): big and faint to its size, tilted
    if (k <= 0) return; const e = 1 - Math.pow(1 - Math.min(1, k), 3), s = 1 + 0.7 * (1 - e);
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.rotate(-0.14); g.scale(s, s);
    g.font = "900 84px 'Nunito', 'Inter', sans-serif"; const w = g.measureText(text).width + 70;
    g.beginPath(); g.roundRect(-w / 2, -58, w, 116, 16); g.fillStyle = 'rgba(255,255,255,0.92)'; g.fill(); g.lineWidth = 10; g.strokeStyle = col; g.stroke();
    g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 6); g.restore();
  }
  const INFL = [['KLAUS', 'WINTER LIGHT', 'klaus'], ['THE SNOWMAN', 'WORDLESS WONDER', 'snowman'], ['WOLFWALKERS', 'CHASE MOVEMENT', 'wolf']];

  FILM.seq({
    id: 'C03', title: 'From 3D to 2D', chapter: 'From 3D to 2D', from: T.open,
    sound(S) {
      S.cue('whoosh', T.becomes + 0.05, { x: 1420 });
      S.cue('card_land_1', T.dword + 0.08, { x: 830 });
      S.cue('pen_cross', T.cwords + 0.05, { x: 1240 });
      S.cue('chalk_stroke', T.clean + 0.05, { x: 500 });
      S.cue('stamp', T.pinkW + 0.05, { x: 480 });
      S.cue('check', T.pinkW + 0.75, { x: 1440 });
      S.cue('lock', T.look + 0.1, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'two prints: the 3D trailer at left ends on the snow cloud; at "becomes 2D" the film\'s first 2D frame wipes in at right', in: 'wipe', push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#CFE0EC');
          print(g, 100, 310, 800, 450, { key: 'a_tr_2850', key2: 'a_tr_2950', x2: seg(t, T.fills, T.fills + 0.8), rot: -0.6 });
          print(g, 1020, 310, 800, 450, { key: 'a_fm_0000', key2: 'a_fm_0050', x2: seg(t, T.anim, T.anim + 0.9), reveal: FILM.ease.inOutCubic(seg(t, T.becomes, T.becomes + 0.5)), rot: 0.6 });
          MKC.arrow(g, 918, 535, 1002, 535, seg(t, T.becomes, T.becomes + 0.3), { color: ORANGE });
          dropChip(g, '3D TRAILER', 500, 840, seg(t, T.trailer, T.trailer + 0.3), DARK);
          dropChip(g, '2D CEL', 1420, 840, seg(t, T.cel, T.cel + 0.3), ORANGE);
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'From 3D to 2D');
        } },
      { at: T.made, name: 'the film\'s 2D frame and the D-Word\'s title card (an arrow: made the same way); the 2D words land (CUT, [LAYOUT], HELD); the camera words land and are struck out', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, {});
          // it (the film's first 2D frame, as it lands) is made the way The D-Word was made
          print(g, 290, 100, 368, 207, { key: 'a_fm_0050', k: seg(t, T.made, T.made + 0.3), rot: -1 });
          titleCard(g, 1150, 212, seg(t, T.dword, T.dword + 0.35));
          MKC.arrow(g, 830, 204, 690, 204, seg(t, T.dword + 0.3, T.dword + 0.6), { color: ORANGE });
          wordCard(g, 150, 340, 680, 580, '2D WORDS', TEAL, seg(t, T.words2d, T.words2d + 0.3),
            ['CUT', '[LAYOUT]', 'HELD'].map((w, i) => ({ t: w, k: seg(t, T.words2d + 0.12 * i, T.words2d + 0.12 * i + 0.3) })));
          wordCard(g, 900, 340, 680, 580, 'CAMERA WORDS', RED, seg(t, T.camera, T.camera + 0.3),
            ['SHOT', '[CAM]', 'CAMERA MOVE', 'LENS'].map((w, i) => ({ t: w, k: seg(t, T.camera + 0.08 * i, T.camera + 0.08 * i + 0.25), strike: seg(t, T.cwords + 0.12 * i, T.cwords + 0.12 * i + 0.25) })), seg(t, T.cwords, T.cwords + 0.25));
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.cwords ? 'keen' : 'wry', look: t < T.words2d ? [-1, -0.6] : [-1, -0.2], turn: 0.35 });
        } },
      { at: T.line, name: 'four cards at their words: the clean brown line, flat colour with one shadow tone, painted backgrounds, drawn on twos', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; g.__t = t;
          MKB.bg(c, '#F3DDB6');
          const X = [90, 990], Y = [95, 565], CW = 840, CH = 420;
          lookCard(g, X[0], Y[0], CW, CH, seg(t, T.line, T.line + 0.3), imgSquare('a_crop_line'),
            [['CLEAN', seg(t, T.clean, T.clean + 0.25)], ['BROWN LINE', seg(t, T.lineW, T.lineW + 0.25), '#5A3A22']], [['#2B1B17', '#2B1B17', seg(t, T.lineW, T.lineW + 0.3)]]);
          lookCard(g, X[1], Y[0], CW, CH, seg(t, T.flat, T.flat + 0.3), imgSquare('a_crop_flat'),
            [['FLAT COLOUR', seg(t, T.colour, T.colour + 0.25)], ['1 SHADOW TONE', seg(t, T.tone, T.tone + 0.25), '#875039']],
            [['#B77745', '#B77745', seg(t, T.colour, T.colour + 0.3)], ['#875039', '#875039', seg(t, T.tone, T.tone + 0.3)]]);
          lookCard(g, X[0], Y[1], CW, CH, seg(t, T.painted, T.painted + 0.3), imgSquare('a_crop_bg'),
            [['PAINTED', seg(t, T.painted, T.painted + 0.25)], ['BACKGROUNDS', seg(t, T.backgrounds, T.backgrounds + 0.25), '#435A76']],
            [['#16283F', '#16283F', seg(t, T.backgrounds, T.backgrounds + 0.3)], ['#E1E7EC', '#E1E7EC', seg(t, T.backgrounds + 0.15, T.backgrounds + 0.45)]]);
          lookCard(g, X[1], Y[1], CW, CH, seg(t, T.drawn, T.drawn + 0.3), twosChart(T.drawn),
            [['DRAWN', seg(t, T.drawn, T.drawn + 0.25)], ['ON TWOS', seg(t, T.twos, T.twos + 0.25), ORANGE]], []);
          // the count under "ON TWOS": a second, 12 drawings
          const ck = seg(t, T.twos + 0.2, T.twos + 0.5); if (ck > 0) { g.save(); fadeIn(g, ck); MK.text(g, '12 / s', X[1] + 30 + 300 + 34, Y[1] + CH - 64, { px: 56, mono: true, w: 700, color: DARK }); g.restore(); }
        } },
      { at: T.cold, name: 'the film\'s warm window in the blue night: COLD, then WARM', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 520 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#CFE0EC');
          print(g, 320, 150, 1280, 720, { key: 'omc_window' });
          dropChip(g, 'COLD', 500, 300, seg(t, T.cold, T.cold + 0.3), '#16283F', { px: 64 });
          dropChip(g, 'WARM', 960, 812, seg(t, T.warm, T.warm + 0.3), '#F2CB8A', { px: 64, ink: '#2B1B17' });
        } },
      { at: T.rule, name: 'the rule in every prompt (K04, K05): the trailer\'s hot-pink glow gets NEVER PINK; the film\'s police red beside it, ticked', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#E9E4F0');
          print(g, 120, 330, 720, 405, { key: 'a_tr_pink', rot: -0.6 });
          promptPage(g, 880, 180, 'K04', -0.05, seg(t, T.every, T.every + 0.3));
          promptPage(g, 1040, 180, 'K05', 0.05, seg(t, T.every + 0.15, T.every + 0.45));
          stamp(g, 'NEVER PINK', 480, 532, seg(t, T.pinkW, T.pinkW + 0.22), RED);
          swatch(g, '#953063', '#953063', 140, 810, seg(t, T.pinkW, T.pinkW + 0.3));
          dropChip(g, '3D TRAILER', 840, 810, seg(t, T.rule, T.rule + 0.3), DARK, { align: 'right' });
          const rk = seg(t, T.pinkW + 0.4, T.pinkW + 0.7);
          print(g, 1080, 330, 720, 405, { key: 'a_fm_red', rot: 0.6, k: rk });
          if (rk > 0) { const tk = seg(t, T.pinkW + 0.75, T.pinkW + 1.05); if (tk > 0) { g.save(); fadeIn(g, tk); g.beginPath(); g.arc(1720, 400, 58 * MKC.pop(tk), 0, 7); MK.fs(g, '#FFFFFF', 4.6); MK.tickMark(g, 1720, 404, 36 * MKC.pop(tk)); g.restore(); } }
          swatch(g, '#C64B58', '#C64B58', 1100, 810, rk);
          dropChip(g, 'THE FILM', 1800, 810, rk, ORANGE, { align: 'right' });
        } },
      { at: T.klaus, name: 'Klaus, The Snowman, Wolfwalkers: "not shown" cards at their names, what each lends under it; the locks shut at "never their look"', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          INFL.forEach(([name, purpose, key], i) => {
            const at = T[key], k = seg(t, at, at + 0.3); if (k <= 0) return; const x = 80 + i * 600, y = 250, w = 560, h = 330;
            g.save(); fadeIn(g, k); g.translate(0, -rise(k));
            MK.withheld(g, x, y - 20, w, h, { lockS: 0.72, shut: seg(t, T.look + 0.1 * i, T.look + 0.1 * i + 0.3) });
            MK.text(g, name, x + w / 2, y + h - 66, { px: 52, w: 900, align: 'center', color: '#3D424C' });
            g.restore();
            dropChip(g, purpose, x + w / 2, y + h + 110, seg(t, T.grammar + 0.12 * i, T.grammar + 0.12 * i + 0.3), TEAL);
          });
        } },
    ],
  });
})();
