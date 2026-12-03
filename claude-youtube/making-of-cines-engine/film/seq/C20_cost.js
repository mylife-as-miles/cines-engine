/* C20 · COST, AND WHAT WE'D KEEP ("What did it all cost?" to "teach the handbook.")
   Two receipts print, line by line on the voice: The Weight of Heaven (fal about $102.45, of it references $10.89; two Lyria pieces
   listed $0.08 each; about 267 Higgsfield credits quoted; six days; on hold) and THE D-WORD (CapCut on free credits; 174.26
   Higgsfield credits, item by item; the Lyria theme about $0.08; 29 hours; finished). You read them between the printers. Then what
   we'd keep, five drawn icons, no words, one on each rule: a go card, a picture with a paperclip, a code bracket, the headphones on
   the director's chair, and the book, which turns one page thicker. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C20'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    a: MKD.chapter('C20'), cost: W('cost'),
    woh: W('The Weight of Heaven'), generation: W('generation'),
    higgs2: W('for the intro'), intro: Wend('for the intro'), redraws: W('redraws'), voices: W('voices'), music: W('cents of music'), musicEnd: Wend('of music'),
    keep: W("What we'd keep"), nothing: W('nothing paid'), go: W('without a go'),
    image: W('Image references only'), free: W('Free fixes first'),
    ear: W("The author's ear"), last: W('last word'),
    after: W('And after every film'), teach: W('teach the handbook'),
  };
  // the money lines, anchored on plain words so a re-voice that spells a sum or a name another way cannot move them
  T.about = W('about', { after: T.woh }); T.higgs = W('plus', { after: T.woh });
  T.dw = W('The', { after: W('credits', { after: T.woh }) });   // "The D-Word:", after "plus Higgsfield credits."
  T.capcut = W('free', { after: T.dw }); T.handbook = W('handbook', { after: T.teach });
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#E8D6F2';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.5, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 5) }, o));
  // research/01 §5 "Costs in total"; research/02 §8 "Numbers"
  const R1 = [
    { l: 'THE WEIGHT OF HEAVEN', b: 1, at: T.woh, color: C.TEAL_D },
    { l: 'fal · generation', r: '≈ $102.45', at: T.about }, { l: '   of it, references', r: '$10.89', px: 46, color: '#4A4F59', at: T.about + 0.35 },
    { l: 'Lyria · 2 pieces', r: '$0.08 each', at: T.generation + 0.3 }, { l: 'Higgsfield (quoted)', r: '≈ 267 cr', at: T.higgs + 0.2 },
    { l: 'six days', r: 'on hold', b: 1, color: C.RED, at: T.higgs + 0.8 },
  ];
  const R2 = [
    { l: 'THE D-WORD', b: 1, at: T.dw, color: C.TEAL_D },
    { l: 'CapCut · 14 takes', r: 'free credits', at: T.capcut }, { l: 'Higgsfield', r: '174.26 cr', at: T.higgs2 },
    { l: '   test', r: '20', px: 46, color: '#4A4F59', at: T.higgs2 + 0.4 }, { l: '   intro', r: '50', px: 46, color: '#4A4F59', at: T.intro }, { l: '   title card', r: '10', px: 46, color: '#4A4F59', at: T.intro + 0.4 },
    { l: '   take 2 redraws', r: '45', px: 46, color: '#4A4F59', at: T.redraws }, { l: '   take 3 wides', r: '31.5', px: 46, color: '#4A4F59', at: T.redraws + 0.3 }, { l: '   re-voicing', r: '17.76', px: 46, color: '#4A4F59', at: T.voices },
    { l: 'Lyria · the theme', r: '≈ $0.08', at: T.music }, { l: '29 hours', r: 'finished', b: 1, color: C.GREEN, at: T.musicEnd + 0.2 },
  ];
  const printed = (rows, t) => { let n = 0; rows.forEach((r, i) => { if (t >= r.at) n = i + 1 + clamp((t - r.at) / 0.25, 0, 1) - 1; }); return n; };
  const receipts = (c) => {
    const g = c.g, t = c.t, rh = 76, top = 40;
    [[R1, 480], [R2, 1440]].forEach(([rows, x]) => {
      const n = printed(rows, t), full = top + rows.length * rh + 50, k = n <= 0 ? 0.02 : clamp((top + n * rh + (n >= rows.length ? 50 : 0)) / full, 0, 1);
      MKD.receipt(g, x, 50, 840, rows.map(r => r.rule ? { rule: 1 } : r), { k, rh, px: 52 });
    });
  };

  FILM.seq({
    id: 'C20', title: "Cost, and what we'd keep", chapter: "Cost, and what we'd keep", from: T.a, bg: BG,
    sound(S) {
      S.cue('receipt', T.woh - 0.1, { x: 470 });
      S.cue('receipt', T.dw - 0.1, { x: 1450 });
      S.cue('card_land_1', T.go - 0.05, { x: 260 });
      S.cue('card_land_2', T.image + 0.05, { x: 610 });
      S.cue('card_land_3', T.free + 0.05, { x: 960 });
      S.cue('warm_chord', T.ear + 0.1, { x: 1310 });
      S.cue('page_flip', T.teach + 0.1, { x: 1660 });
    },
    shots: [
      // ---------------------------------------------------------------- the receipts
      { at: T.a, name: 'two receipts print: The Weight of Heaven, line by line', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 600, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          receipts(c);
          hero(c, { x: 960, y: 1060, s: 0.44, look: t > T.woh ? [-1, -0.6] : [0, -0.4], turn: t > T.woh ? -0.4 : 0, blinks: [T.a + 0.9, T.generation + 0.2] });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.75, "Cost, and what we'd keep", { x: 960, y: 520, scale: 0.55 });
        } },
      { at: T.dw, name: 'the second receipt: THE D-WORD, item by item', in: 'cut', push: { from: 1.0, to: 1.04, x: 1440, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          receipts(c);
          hero(c, { x: 960, y: 1035, s: 0.44, look: [1, -0.6], turn: 0.4, expr: t > T.musicEnd ? 'happy' : 'neutral', blinks: [T.dw + 1.2, T.redraws + 0.3] });
        } },
      // ---------------------------------------------------------------- what we'd keep: five icons, no words
      { at: T.keep, name: 'what we\'d keep: a go card, a picture with a paperclip, a code bracket drop in one by one', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 960, y: 420 },
        draw(c) { icons(c); } },
      { at: T.ear, name: 'the headphones land on the director\'s chair', in: 'cut', push: { from: 1.01, to: 1.05, x: 1300, y: 450 },
        draw(c) { icons(c); } },
      { at: T.after, name: 'the book turns one page thicker', in: 'cut', push: { from: 1.0, to: 1.03, x: 1400, y: 450 },
        draw(c) { icons(c); } },
    ],
  });
  // the five icons in a row, each dropping in on its rule; you look at each as it lands
  const SLOTS = [230, 595, 960, 1325, 1690];
  function icons(c) {
    const g = c.g, t = c.t; MKD.bg(c, '#D9C6E8');
    const drop = (t0, i, fn) => { if (t < t0) return; const k = seg(t, t0, t0 + 0.45, 'outBack'); g.save(); g.globalAlpha *= clamp((t - t0) / 0.15, 0, 1); g.translate(0, (1 - k) * -260); fn(SLOTS[i], 360); g.restore(); };
    // a soft round plate under each slot
    SLOTS.forEach(x => { g.beginPath(); g.ellipse(x, 600, 165, 38, 0, 0, 7); g.fillStyle = 'rgba(90,60,120,0.16)'; g.fill(); });
    drop(T.go - 0.1, 0, (x, y) => MKD.goCard(g, x, y + 40, 1.35));
    drop(T.image, 1, (x, y) => MKD.picClip(g, x, y + 40, 1.3, { img: 'ref_cathedral' }));
    drop(T.free, 2, (x, y) => MKD.bracket(g, x, y + 40, 1.3));
    drop(T.ear, 3, (x, y) => { const ch = MKD.chair(g, x, y + 235, 0.72, {}); MKD.headphones(g, ch.seat[0], ch.seat[1] - 196 * 0.66 + 8, 0.66, {}); });
    drop(T.teach - 0.6, 4, (x, y) => { const pg = seg(t, T.teach, T.handbook + 0.4, 'outBack'); MKD.book(g, x, y + 200, 1.15, { thick: 60 + 22 * pg, title: 'cines-engine', w: 260, titlePx: 34 });
      const fl = t > T.teach ? 1 - seg(t, T.teach + 0.3, T.teach + 1.4) : 0; if (fl > 0) { g.save(); g.globalAlpha *= fl; const ty = y + 200 - (60 + 22 * pg) * 1.15; MKD.rr(g, x - 150, ty - 4, 300, 26, 6); g.fillStyle = 'rgba(236,149,71,0.7)'; g.fill(); g.restore(); } });
    const lit = [T.go, T.image, T.free, T.ear, T.teach].filter(x => t > x - 0.1).length - 1;
    const lx = lit < 0 ? 0 : (SLOTS[lit] - 960) / 700;
    hero(c, { x: 960, y: 1060, s: 0.5, look: [Math.min(1, Math.abs(lx)), -0.9], turn: Math.abs(lx) * 0.5, face: lx < -0.05 ? -1 : 1, nod: FILM.nod(t, [T.go + 0.2, T.image + 0.2, T.free + 0.2, T.last, T.handbook + 0.2]) * 0.4, expr: t > T.teach ? 'happy' : 'neutral' });
  }
})();
