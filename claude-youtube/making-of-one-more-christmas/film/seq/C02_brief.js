/* C02 · THE BRIEF ("The contest gave everyone" to "Pacific time")
   1. The studio: the contest's trailer plays its last seconds on the dark monitor and ends on the snow cloud; the contest's name
      hangs on the wall as a poster ("Wanted: Gingerbread"); 30 s, 3D and TRAILER land on the desk's front as they are named; at
      "one job" an empty frame waits beside the monitor, and at "next" a "?" fills it.
   2. The corkboard: the trailer's last frame, then the author's screenplay pages and the visual bible's text pages pin up as they
      are named; the bible's logline uncovers word by word with the voice, "centerpiece" is ringed, and the platter sheet (the
      empty platter, the picture card) and the banquet hall pin under it.
   3. The author's chair: the dramatic question lands on it as a card: DESSERT? at "dessert", GUEST? at "guest".
   4. The rules card: CAPCUT VIDEO STUDIO, 30 s of NEW FOOTAGE, 11:59 PM PST (= 07:59 UTC), each at its words, numbered.
   Facts: ai-film/one-more-christmas/design/COMPETITION.md (the name "Wanted: Gingerbread"; "Watch the 30-second trailer, then show
   us what happens next."; "Made in CapCut Video Studio."; "At least 30 seconds of new footage."; "Submit by Sat, Dec 12 at 11:59 PM
   PST" = 07:59 UTC); the bible (One_More_Christmas_Screenplay_and_Visual_Bible.pdf, p. 2: the logline and "Is he a dessert or a
   guest?"); the trailer is 30.04 s and ends on the snow cloud (29.5 s is the hand-off frame). Stills: tools/media/c01_03.sh. */
(function () {
  'use strict';
  const M = 'out/media/omc/c01_03/', SH = 'out/media/omc/sheets/';
  const SCRIPT_PAGES = ['p03', 'p04', 'p05'], BIBLE_PAGES = ['p02', 'p09', 'p10', 'p11'];
  const media = { a_tr_2250: M + 'tr_2250.jpg', a_tr_last: M + 'tr_last.jpg', a_bible_p02_top: M + 'bible_p02_top.jpg',
    a_sh_P01: SH + 'P01_platter-and-picture-card.jpg', a_sh_E04: SH + 'E04_banquet-hall-interior.jpg' };
  SCRIPT_PAGES.concat(BIBLE_PAGES).forEach(p => { media['a_bible_' + p] = M + 'bible_' + p + '.jpg'; });
  MK.add(media);
  MK.addClips({ a_trailer: { src: '../../ai-film/one-more-christmas/source/trailer.mp4' } });   // the contest's 30 s 3D trailer
  const { W, Wend } = FILM.from(FILM.W('The contest gave everyone'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('The contest gave everyone'), contest: W('contest'), thirty: W('thirty-second'), threeD: W('3D trailer'), trailer: W('trailer'),
    job: W('one job'), next: W('next'),
    osita: W('Osita answered'), screenplay: W('screenplay'), bible: W('visual bible'), bibleW: W('bible'),
    a: W('a gingerbread man'), ginger: W('gingerbread'), man: W('man who'), who: W('who finds'), hes: W("he's the"), the: W('the centrepiece'),
    centre: W('centrepiece'), of: W('of a Christmas'), a2: W('a Christmas'), christmas: W('Christmas feast'), feast: W('feast'),
    isHe: W('Is he dessert'), dessert: W('dessert'), guest: W('guest'),
    rules: W('The rules'), rulesW: W('rules'), capcut: W('CapCut Video Studio'), video: W('Video Studio'), studio: W('Studio'), thirtyS: W('thirty seconds'), footage: W('footage'),
    oneMin: W('one minute to midnight'), pacific: W('Pacific time'),
  };
  const INK = MK.C.INK, TEAL = MK.C.TEAL, ORANGE = MK.C.ORANGE, RED = '#D9443B', DARK = '#2B2F36';
  const COOKIE = '#B77745';   // the bible's cookie colour
  const MON = [100, 150, 1024, 576];   // the wall monitor (16:9) over the desk

  // ---- local pieces (this chapter's only)
  const fadeIn = (g, k) => { g.globalAlpha *= clamp(k * 3, 0, 1); };
  const rise = k => (1 - FILM.ease.outCubic(clamp(k, 0, 1))) * 24;   // things that settle in (no pop): a short rise
  // a chip that drops in at its word (k 0..1)
  function dropChip(g, text, x, y, k, color, px) {
    if (k <= 0) return; g.save(); fadeIn(g, k); MK.chip(g, text, x, y - (1 - FILM.ease.outCubic(clamp(k, 0, 1))) * 26, { px: px || 48, color }); g.restore();
  }
  // the contest's name as a paper poster on the wall (k 0..1 swings in)
  function poster(g, x, y, k, t) {
    if (k <= 0) return; const e = FILM.ease.outBack(clamp(k, 0, 1), 1.3), w = 440, h = 236, sw = Math.sin(clamp(k, 0, 1) * 8) * (1 - clamp(k, 0, 1)) * 0.1;
    g.save(); fadeIn(g, k); g.translate(x, y - h / 2 - 10); g.rotate(-0.02 + sw + 0.004 * FILM.wob(t, 0.3, 5)); g.scale(e, e);
    MK.rr(g, -w / 2 + 10, 22, w, h, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -w / 2, 10, w, h, 8); MK.fs(g, '#F6E7C6', 4.6);
    MK.rr(g, -w / 2 + 14, 24, w - 28, h - 28, 4); g.lineWidth = 3; g.strokeStyle = '#B07A4A'; g.stroke();
    g.beginPath(); g.arc(0, 0, 13, 0, 7); MK.fs(g, '#D14A44', 3.4);
    MK.text(g, 'WANTED:', 0, 10 + 82, { px: 72, w: 900, align: 'center', color: '#B5372F' });
    MK.text(g, 'GINGERBREAD', 0, 10 + 170, { px: 52, w: 900, align: 'center', color: '#5A3A22' });
    g.restore();
  }
  // the empty frame beside the monitor: what happens next ("?" fills it at q)
  function nextFrame(g, x, y, w, h, k, q) {
    if (k <= 0) return; const s = MKC.pop(k);
    g.save(); fadeIn(g, k); g.translate(x + w / 2, y + h / 2); g.scale(s, s); g.translate(-w / 2, -h / 2);
    MK.rr(g, -14 + 8, -14 + 10, w + 28, h + 28, 8); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, -14, -14, w + 28, h + 28, 8); MK.fs(g, '#F3E3C8', 4.6);
    g.fillStyle = '#FFFDF7'; g.fillRect(0, 0, w, h);
    g.save(); g.setLineDash([18, 14]); g.lineWidth = 4; g.strokeStyle = '#B8BEC6'; g.strokeRect(16, 16, w - 32, h - 32); g.restore();
    g.beginPath(); g.rect(0, 0, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    if (q > 0) { const qs = MKC.pop(q); g.save(); fadeIn(g, q); g.translate(w / 2, h / 2 - 22); g.scale(qs, qs); MK.text(g, '?', 0, 0, { px: 150, w: 900, align: 'center', color: ORANGE }); g.restore(); }
    g.restore();
  }
  // a pinned print on the corkboard (white border, a pin), image or a part of it (crop [x, y, w, h] in fractions)
  function pinned(g, key, x, y, w, h, rot, k, o) {
    if (k <= 0) return; o = o || {}; const im = MK.img[key];
    g.save(); fadeIn(g, k); g.translate(x + w / 2, y + h / 2 - rise(k)); g.rotate(rot * Math.PI / 180);
    g.fillStyle = 'rgba(28,28,28,0.22)'; g.fillRect(-w / 2 + 10, -h / 2 + 12, w, h);
    MK.rr(g, -w / 2 - 10, -h / 2 - 10, w + 20, h + 20, 4); MK.fs(g, '#FFFFFF', 3.4);
    g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip();
    if (im && o.crop) { const [fx, fy, fw, fh] = o.crop; g.drawImage(im, fx * im.width, fy * im.height, fw * im.width, fh * im.height, -w / 2, -h / 2, w, h); }
    else MK.drawImg(g, im, -w / 2, -h / 2, w, h, 'cover');
    g.restore();
    g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.lineWidth = 2.3; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.arc(0, -h / 2 - 2, 14, 0, 7); MK.fs(g, o.pin || '#D14A44', 3.4);
    g.restore();
  }
  // the logline (the bible, p. 2), set as live text at 58 px (the page's own type came out at 41 px), uncovered word by word with
  // the voice; the voice paraphrases it, so each spoken word uncovers the words of the line it stands for
  const LL = { x: 150, y: 448, w: 1620, h: 250, tx: 205, px: 58, lines: [578, 656] };
  const LLFONT = "700 58px 'Nunito', 'Inter', 'DejaVu Sans', sans-serif";
  const LLW = [[['A', 'living'], T.a], [['gingerbread'], T.ginger], [['man'], T.man], [['discovers'], T.who], [['he', 'is'], T.hes],
    [['the', 'missing'], T.the], [['centerpiece'], T.centre, 1], [['of'], T.of, 1], [['a'], T.a2, 1], [['Christmas'], T.christmas, 1], [['feast.'], T.feast, 1]];
  let LLPOS = null;   // each word's x, line and width, measured once
  function llLayout(g) {
    if (LLPOS) return LLPOS; g.save(); g.font = LLFONT; const sp = g.measureText(' ').width, xs = [LL.tx, LL.tx]; LLPOS = [];
    for (const [ws, at, line] of LLW) for (const w of ws) { const L = line || 0, wd = g.measureText(w).width; LLPOS.push({ w, at, L, x: xs[L], wd }); xs[L] += wd + sp + (w === 'centerpiece' ? 40 : 0); }   // room for its ring
    const shift = xs.map(e => LL.x + LL.w / 2 - (e - sp - LL.tx) / 2 - LL.tx);   // the two lines centred on the card
    LLPOS.forEach(p => { p.x += shift[p.L]; }); g.restore(); return LLPOS;
  }
  function logline(g, t, k) {
    if (k <= 0) return; const { x, y, w, h } = LL;
    g.save(); fadeIn(g, k);
    g.fillStyle = 'rgba(28,28,28,0.22)'; g.fillRect(x + 14, y + 16, w, h);
    MK.rr(g, x, y, w, h, 6); MK.fs(g, '#F8F4EB', 3.4);
    MKC.text(g, 'LOGLINE', LL.tx, y + 52, { px: 48, weight: 900, color: COOKIE });
    for (const p of llLayout(g)) {
      const e = seg(t, p.at, p.at + 0.16); if (e <= 0) continue;
      g.save(); g.globalAlpha *= e; MKC.text(g, p.w, p.x, LL.lines[p.L] + (1 - FILM.ease.outCubic(e)) * 14, { px: LL.px, weight: 700, color: INK }); g.restore();
    }
    g.beginPath(); g.arc(x + w / 2 + 160, y - 2, 14, 0, 7); MK.fs(g, TEAL, 3.4);   // the pin, clear of the chips above
    g.restore();
  }
  const llWord = word => (LLPOS || []).find(p => p.w === word);   // a word of the logline, on screen (after the first draw)
  // the question card on the author's chair (drops onto the seat at k; its two words at their own words)
  function questionCard(g, x, y, k, kd, kg) {
    if (k <= 0) return; const e = FILM.ease.outCubic(clamp(k, 0, 1)), w = 600, h = 300;
    g.save(); fadeIn(g, k); g.translate(x, y - (1 - e) * 200); g.rotate(lerp(-0.25, -0.03, e));
    MK.rr(g, -w / 2 + 12, -h / 2 + 14, w, h, 14); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 14); MK.fs(g, '#FFFDF7', 4.6);
    g.save(); MK.rr(g, -w / 2, -h / 2, w, 26, 14); g.clip(); g.fillStyle = TEAL; g.fillRect(-w / 2, -h / 2, w, 26); g.restore();
    if (kd > 0) { g.save(); fadeIn(g, kd); const s = MKC.pop(kd); g.translate(0, -50); g.scale(s, s); MK.text(g, 'DESSERT?', 0, 0, { px: 76, w: 900, align: 'center', color: COOKIE }); g.restore(); }
    if (kg > 0) { g.save(); fadeIn(g, kg); const s = MKC.pop(kg); g.translate(0, 70); g.scale(s, s); MK.text(g, 'GUEST?', 0, 0, { px: 76, w: 900, align: 'center', color: TEAL }); g.restore(); }
    g.restore();
  }
  // the rules card: a numbered list, each row landing at its words
  function rulesCard(g, t, x, y, w, h, k) {
    if (k <= 0) return; const s = MKC.pop(k);
    g.save(); fadeIn(g, k); g.translate(x + w / 2, y + h / 2); g.scale(s, s); g.translate(-x - w / 2, -y - h / 2);
    MK.rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    MK.rr(g, x, y, w, h, 18); MK.fs(g, '#FFFFFF', 4.6);
    const th = 120; g.save(); MK.rr(g, x, y, w, th, 18); g.clip(); g.fillStyle = TEAL; g.fillRect(x, y, w, th); g.restore();
    MK.line(g, x, y + th, x + w, y + th, 3.4, INK);
    const tk = seg(t, T.rulesW, T.rulesW + 0.25); if (tk > 0) { g.save(); fadeIn(g, tk); MK.text(g, 'THE RULES', x + 44, y + th / 2 + 2, { px: 64, w: 900, color: '#FFFFFF' }); g.restore(); }
    const rows = [
      [T.capcut, [['CAPCUT', T.capcut, DARK], [' VIDEO', T.video, DARK], [' STUDIO', T.studio, DARK]]],
      [T.thirtyS, [['≥ 30 s', T.thirtyS, ORANGE], [' NEW FOOTAGE', T.footage, DARK]]],
      [T.oneMin, [['11:59 PM', T.oneMin, RED], [' PST', T.pacific, RED]]],
    ];
    rows.forEach(([at, parts], i) => {
      const rk = seg(t, at, at + 0.3); if (rk <= 0) return; const cy = y + th + 110 + i * 170;
      g.save(); fadeIn(g, rk);
      g.save(); g.translate(x + 92, cy); g.beginPath(); g.arc(0, 0, 46, 0, 7); MK.fs(g, TEAL, 4); MK.text(g, String(i + 1), 0, 3, { px: 56, w: 900, align: 'center', color: '#FFFFFF' }); g.restore();
      let cx = x + 170;
      parts.forEach(([txt, pt, col]) => { const pk = seg(t, pt, pt + 0.25); g.save(); g.font = "900 64px 'Nunito', 'Inter', sans-serif"; const ww = g.measureText(txt).width; g.restore(); if (pk > 0) { g.save(); fadeIn(g, pk); MK.text(g, txt, cx, cy + 2, { px: 64, w: 900, color: col }); g.restore(); } cx += ww; });
      g.restore();
    });
    g.restore();
  }

  FILM.seq({
    id: 'C02', title: 'The brief', chapter: 'The brief', from: T.open,
    sound(S) {
      S.cue('card_land_1', T.contest + 0.1, { x: 1410 });
      S.cue('pop', T.next + 0.05, { x: 1410 });
      S.cue('papers', T.screenplay + 0.1, { x: 800 });
      S.cue('paper_flurry', T.bible + 0.1, { x: 1430 });
      S.cue('chalk_stroke', T.centre + 0.05, { x: 1230 });
      S.cue('card_land_2', T.isHe + 0.12, { x: 1000 });
      S.cue('tick', T.capcut + 0.05, { x: 700 });
      S.cue('clock_tick', T.oneMin + 0.1, { x: 700 });
    },
    shots: [
      { at: T.open, name: 'the studio: the trailer plays its last seconds on the dark monitor and ends on the snow cloud; the contest\'s name on the wall; 30 s, 3D, TRAILER on the desk; an empty frame waits for what happens next', in: { type: 'cut' },
        clips: [{ name: 'a_trailer', rect: MON, srcIn: 22.5, to: 7.5, audio: false, poster: 'a_tr_2250', hold: 'a_tr_last' }],
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { desk: true });
          MKC.clip(c, { bezel: 'monitor' });
          // the trailer, named on the desk's front as the voice says it: 30 s, 3D, TRAILER
          dropChip(g, '30 s', 300, 841, seg(t, T.thirty, T.thirty + 0.3), TEAL);
          dropChip(g, '3D', 470, 841, seg(t, T.threeD, T.threeD + 0.3), ORANGE);
          dropChip(g, 'TRAILER', 700, 841, seg(t, T.trailer, T.trailer + 0.3), DARK);
          poster(g, 1395, 528, seg(t, T.contest, T.contest + 0.5), t);
          nextFrame(g, 1200, 100, 420, 236, seg(t, T.job, T.job + 0.35), seg(t, T.next, T.next + 0.3));
          const look = t < T.contest ? [-1, -0.3] : t < T.job ? [-1, -0.45] : [-0.6, -1];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.next ? 'keen' : 'wry', look, turn: 0.35 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'The brief', { x: 1440, y: 200 });
        } },
      { at: T.osita, name: 'the corkboard: the trailer\'s last frame; the screenplay and the visual bible pin up as they are named; the logline uncovers word by word, "centerpiece" ringed; the platter and the banquet hall pin under it', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#BFD9D6');
          MK.cork(g, 120, 66, 1680, 940, {});
          pinned(g, 'a_tr_last', 170, 140, 320, 180, -1.5, seg(t, T.osita, T.osita + 0.3), { pin: '#3A8594' });
          dropChip(g, 'TRAILER', 330, 398, seg(t, T.osita, T.osita + 0.3), DARK);
          SCRIPT_PAGES.forEach((p, i) => { const at = T.screenplay + 0.12 * i; pinned(g, 'a_bible_' + p, 565 + i * 165, 120, 150, 212, [-1.6, 0.8, -0.6][i], seg(t, at, at + 0.3), { pin: '#EC9547' }); });
          dropChip(g, 'SCREENPLAY', 805, 398, seg(t, T.screenplay, T.screenplay + 0.3), ORANGE);
          BIBLE_PAGES.forEach((p, i) => { const at = T.bible + 0.12 * i; pinned(g, 'a_bible_' + p, 1110 + i * 165, 120, 150, 212, [1.2, -0.8, 0.6, -1.1][i], seg(t, at, at + 0.3), { pin: '#3A8594' }); });
          dropChip(g, 'VISUAL BIBLE', 1432, 398, seg(t, T.bibleW, T.bibleW + 0.3), TEAL);
          logline(g, t, seg(t, T.a, T.a + 0.25));
          const cw = llWord('centerpiece');   // the ring holds "centerpiece" alone
          if (cw) MKC.ring(g, cw.x + cw.wd / 2, LL.lines[1] - 2, cw.wd / 2 + 32, 40, seg(t, T.centre, T.centre + 0.45), { color: ORANGE, lw: 8 });
          // the missing centrepiece: the empty platter with its picture card (P01's first drawing), then the feast's hall (E04)
          pinned(g, 'a_sh_P01', 430, 728, 448, 252, -1.2, seg(t, T.centre + 0.3, T.centre + 0.6), { crop: [0.03, 0.03, 0.5, 0.5], pin: '#EC9547' });
          pinned(g, 'a_sh_E04', 1040, 728, 448, 252, 1.0, seg(t, T.feast, T.feast + 0.3), { pin: '#D14A44' });
        } },
      { at: T.isHe, name: 'the author\'s chair: the dramatic question lands on it as a card, DESSERT? and GUEST? at their words; you, in doubt', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1000, y: 560 },
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { chair: { x: 1000, s: 1.1 } });
          questionCard(g, 1000, A.chair.seat[1] - 168, seg(t, T.isHe, T.isHe + 0.35), seg(t, T.dessert, T.dessert + 0.3), seg(t, T.guest, T.guest + 0.3));
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: 'doubt', look: t < T.guest ? [-1, -0.5] : [-1, -0.2], turn: 0.35 });
        } },
      { at: T.rules, name: 'the rules card: CAPCUT VIDEO STUDIO, 30 s of NEW FOOTAGE, 11:59 PM PST (= 07:59 UTC), each at its words', in: { type: 'cut' }, push: { from: 1.0, to: 1.035, x: 800, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, {});
          rulesCard(g, t, 170, 120, 1160, 700, seg(t, T.rules, T.rules + 0.3));
          // Pacific time, on the hook's clock: 07:59 UTC
          dropChip(g, '= 07:59 UTC', 1050, 120 + 120 + 110 + 2 * 170, seg(t, T.pacific + 0.15, T.pacific + 0.45), RED, 52);
          const mood = t < T.oneMin ? 'keen' : 'wince';
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood, look: [-1, -0.35], turn: 0.35 });
        } },
    ],
  });
})();
