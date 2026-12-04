/* C20 · COST, AND WHAT WE'D KEEP ("What did it all cost?" to "teach the handbook.")
   In the studio: a printer on the wall, cabled to the laptop, prints the bill line by line on the voice, at the hero's eye level
   beside him, and he reads it. The Weight of Heaven (fal about $102.45, of it references $10.89; two Lyria pieces listed $0.08
   each; about 267 Higgsfield credits quoted; six days; on hold) is torn off and pinned to the wall; THE D-WORD prints under the
   same slot (CapCut on free credits; 174.26 Higgsfield credits in the voice's own groups: test 20, intro and title card 60,
   redraws of takes 2 and 3 76.5, re-voicing 17.76; the Lyria theme about $0.08; 29 hours; finished), and holds 1.5 s. Then what
   we'd keep, on a long shelf on the studio's wall, each arriving on its rule, no words: a go card; a picture with a paperclip
   and a struck-out film strip beside it; a code bracket with a $0 tag; the author's chair with the headphones; and the book,
   which grows three pages (9 to 12). */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C20'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    a: MKD.chapter('C20'), cost: W('cost'),
    woh: W('The Weight of Heaven'), generation: W('generation'),
    redraws: W('redraws'), voices: W('voices'), music: W('cents of music'),
    keep: W("What we'd keep"), nothing: W('nothing paid'), go: W('without a go'),
    image: W('Image references only'), free: W('Free fixes first'),
    ear: W("The author's ear"), last: W('last word'),
    after: W('And after every film'), teach: W('teach the handbook'),
  };
  // the money lines, anchored on plain words so a re-voice that spells a sum or a name another way cannot move them
  T.about = W('about', { after: T.woh }); T.higgs = W('Higgsfield', { after: T.woh }); T.credits = W('credits', { after: T.woh });
  T.dw = W('The', { after: T.credits });   // "The D-Word:", after "plus Higgsfield credits."
  T.capcut = W('free', { after: T.dw }); T.higgs2 = W('Higgsfield', { after: T.dw }); T.intro = W('intro', { after: T.dw });
  T.only = W('only', { after: T.image }); T.fixes = W('fixes', { after: T.free });
  T.authors = W("author's", { after: T.ear }); T.earW = W('ear', { after: T.ear }); T.handbook = W('handbook', { after: T.teach });
  T.keepW = W('keep', { after: T.keep });
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E', SUB = '#4A4F59';
  // the hero, open-eyed: o.mood takes a face from MKC.MOODS
  const hero = (c, o) => { const { mood, ...rest } = o; const s = rest.s || 0.6;
    return c.fig('hero', Object.assign({ s, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 5) * s * 1.4 }, mood ? MKC.MOODS[mood] : {}, rest)); };
  // research/01 §5 "Costs in total"; research/02 §8 "Numbers" (the D-Word's Higgsfield lines grouped as the voice says them:
  // test 20; intro 50 + title card 10; take 2 redraws 45 + take 3 wides 31.5, which the author asked for as a redraw; re-voicing 17.76)
  const R1 = [
    { l: 'THE WEIGHT OF HEAVEN', b: 1, at: T.woh, color: C.TEAL_D },
    { l: 'fal · generation', r: '≈ $102.45', at: T.about + 0.05 }, { l: '   of it, references', r: '$10.89', px: 48, color: SUB, at: T.about + 0.45 },
    { l: 'Lyria · 2 pieces', r: '$0.08 each', at: T.generation + 0.25 }, { l: 'Higgsfield (quoted)', r: '≈ 267 cr', at: T.higgs },
    { l: 'six days', r: 'on hold', b: 1, color: C.RED, at: T.credits + 0.3 },
  ];
  const R2 = [
    { l: 'THE D-WORD', b: 1, at: T.dw + 0.35, color: C.TEAL_D },
    { l: 'CapCut', r: 'free credits', at: T.capcut }, { l: 'Higgsfield', r: '174.26 cr', at: T.higgs2 },
    { l: '   test', r: '20', px: 48, color: SUB, at: T.higgs2 + 0.35 }, { l: '   intro, title card', r: '60', px: 48, color: SUB, at: T.intro },
    { l: '   redraws, takes 2 and 3', r: '76.5', px: 48, color: SUB, at: T.redraws }, { l: '   re-voicing', r: '17.76', px: 48, color: SUB, at: T.voices },
    { l: 'Lyria · the theme', r: '≈ $0.08', at: T.music }, { l: '29 hours', r: 'finished', b: 1, color: C.GREEN, at: T.music + 0.5 },
  ];
  const printed = (rows, t) => { let n = 0; rows.forEach((r, i) => { if (t >= r.at) n = i + clamp((t - r.at) / 0.3, 0, 1); }); return n; };
  // the printer on the wall (its slot at y 260, centred at x 1128, cabled to the laptop); R1 is torn off on "The D-Word" and
  // pinned up at the top right, small
  const PX = 1128, PY = 260, PW = 744, TEAR = T.dw - 0.1, PIN = { x: 1700, y: 104, s: 0.38 };

  FILM.seq({
    id: 'C20', title: "Cost, and what we'd keep", chapter: "Cost, and what we'd keep", from: T.a, bg: BG,
    sound(S) {
      S.cue('receipt', T.woh - 0.1, { x: PX });
      S.cue('page_flip', TEAR, { x: 1500 });
      S.cue('receipt', T.dw + 0.25, { x: PX });
      S.cue('card_land_1', T.nothing + 0.05, { x: 260 });
      S.cue('card_land_2', T.image + 0.05, { x: 610 });
      S.cue('card_land_3', T.free + 0.05, { x: 960 });
      S.cue('warm_chord', T.earW + 0.1, { x: 1310 });
      S.cue('page_flip', T.handbook + 0.05, { x: 1660 });
    },
    shots: [
      // ---------------------------------------------------------------- the receipts, in the studio
      { at: T.a, name: 'the studio: a wall printer cabled to the laptop prints The Weight of Heaven\'s bill at your eye level; it is torn off and pinned up; THE D-WORD\'s prints, item by item, and holds', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.012, x: 960, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          MKD.studio(c, { color: BG, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []),
            chairOpts: { x: 1712, s: 0.74 }, onChair: (q, ch) => MKD.headphones(q, ch.seat[0], ch.seat[1] - 150 * 0.4, 0.4, {}) });
          // the printer comes down on its cable once the chapter card has gone
          const dn = seg(t, T.a + 1.75, T.a + 2.15, 'outBack'), oy = (1 - dn) * -360;
          if (t > T.a + 1.75) {
            g.save(); g.beginPath(); g.moveTo(PX - PW / 2 - 30, PY - 40 + oy); g.bezierCurveTo(PX - PW / 2 - 120, PY + 20 + oy, 900, 250, 868, 345);   // the cable to the laptop
            g.lineWidth = 13; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#4A4F59'; g.stroke(); g.restore();
            // R1 on the slot until it is torn, then flying to its pin
            const fl = seg(t, TEAR, TEAR + 0.55, 'inOutCubic');
            if (fl <= 0) MKD.till(g, PX, PY + oy, PW, R1, { n: printed(R1, t), rh: 64 });
            else MKD.till(g, PX, PY + oy, PW, R2, { n: printed(R2, t), rh: 62 });
            if (fl > 0) { const s = lerp(1, PIN.s, fl), x = lerp(PX, PIN.x, fl), y = lerp(PY, PIN.y, fl) - Math.sin(fl * Math.PI) * 60;
              g.save(); g.translate(x, y); g.rotate(lerp(0, 0.05, fl) + Math.sin(fl * Math.PI) * 0.12); g.scale(s, s); MKD.till(g, 0, 0, PW, R1, { rh: 64, slot: false }); g.restore();
              if (fl >= 1) { g.beginPath(); g.arc(PIN.x, PIN.y - 2, 11, 0, 7); MKD.fs(g, C.RED, 3.4); } }
          }
          // you read it, beside the paper at your eye level; a laugh at eight cents of music
          const laugh = t > T.music && t < T.music + 0.9;
          hero(c, { x: 1592, y: 1012, s: 0.62, face: -1, pose: laugh ? 'hand_mouth' : 'stand', expr: laugh ? 'happy' : 'neutral',
            mood: laugh ? null : (t > T.music ? 'smile' : (t > T.credits + 0.3 && t < T.dw + 0.4 ? 'wry' : 'keen')), look: t < T.woh ? [1, -0.2] : [1, 0.15], turn: 0.35 });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.75, "Cost, and what we'd keep", { x: 1180, y: 190, scale: 0.55 });
        } },
      // ---------------------------------------------------------------- what we'd keep, on a shelf on the studio's wall
      { at: T.keep, name: 'what we\'d keep: on a shelf, each on its rule: a go card; a picture with a paperclip, a film strip struck out; a code bracket, $0; the author\'s chair with the headphones; the book grows', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) { keep(c); } },
    ],
  });

  // the five things on a long shelf (its top at y 470, above your head), each dropping on its word; you look up at each as it lands
  const SLOTS = [260, 610, 960, 1310, 1660], SY = 470;
  function filmStrip(g, x, y, w, h, rot) {   // a strip of three frames (a video), struck out
    g.save(); g.translate(x, y); g.rotate(rot); MKD.rr(g, -w / 2, -h / 2, w, h, 6); MKD.fs(g, '#2E323A', 4);
    for (let i = 0; i < 3; i++) { MKD.rr(g, -w / 2 + 14 + i * (w - 28) / 3, -h / 2 + 18, (w - 28) / 3 - 10, h - 36, 4); MKD.fs(g, '#9FB4C4', 2.4); }
    for (let i = 0; i < 8; i++) { const hx = -w / 2 + 12 + i * (w - 24) / 8; g.fillStyle = '#E8ECF2'; g.fillRect(hx, -h / 2 + 5, 9, 7); g.fillRect(hx, h / 2 - 12, 9, 7); }
    g.restore();
  }
  function keep(c) {
    const g = c.g, t = c.t; MK.room(c, {});
    MK.shelf(g, 100, SY, 1720);
    const drop = (t0, x, fn) => { if (t < t0) return 0; const k = seg(t, t0, t0 + 0.45, 'outBack');
      g.save(); g.globalAlpha *= clamp((t - t0) / 0.15, 0, 1); g.translate(0, (1 - k) * -300); fn(x); g.restore(); return k; };
    // nothing paid without a go: the go card, on "nothing paid"
    drop(T.nothing, SLOTS[0], x => MKD.goCard(g, x, SY - 112, 1.25));
    // image references only: a picture with a paperclip; on "only", a film strip beside it, struck out
    drop(T.image, SLOTS[1], x => MKD.picClip(g, x, SY - 132, 1.3, { img: 'ref_cathedral' }));
    drop(T.only - 0.05, SLOTS[1], x => { filmStrip(g, x + 100, SY - 44, 190, 74, -0.12);
      const k = seg(t, T.only + 0.15, T.only + 0.4); if (k > 0) MKD.line(g, x + 10, SY - 4, lerp(x + 10, x + 190, k), lerp(SY - 4, SY - 84, k), 12, C.RED); });
    // free fixes first: a code bracket, a $0 tag hung on it on "fixes"
    drop(T.free, SLOTS[2], x => MKD.bracket(g, x, SY - 150, 1.3));
    drop(T.fixes - 0.05, SLOTS[2], x => { g.save(); g.translate(x + 118, SY - 66); g.rotate(0.12);
      g.beginPath(); g.moveTo(-70, -96); g.quadraticCurveTo(-30, -60, -8, -34); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.moveTo(-34, -34); g.lineTo(80, -34); g.lineTo(80, 34); g.lineTo(-34, 34); g.lineTo(-64, 0); g.closePath(); MKD.fs(g, '#FFE08A', 4);
      g.beginPath(); g.arc(-40, 0, 8, 0, 7); MKD.fs(g, '#FFFFFF', 3); MKD.text(g, '$0', 22, 2, { px: 52, weight: 900, align: 'center' }); g.restore(); });
    // the author's ear has the last word: the author's chair on "author's", the headphones land on its seat on "ear"
    drop(T.authors, SLOTS[3], x => MK.chair(g, x, SY, 0.6, {}));
    drop(T.earW, SLOTS[3], x => MKD.headphones(g, x, SY - 300 * 0.6 - 150 * 0.4, 0.4, {}));
    // after every film, teach the handbook: the book on "teach", three pages more (9 to 12) on "handbook"
    drop(T.teach - 0.05, SLOTS[4], x => MK.bookGrow(g, x, SY, 0.62, 9, seg(t, T.handbook, T.handbook + 0.45), { base: true }));
    // you: turn to the shelf's left end on "keep", then look at each thing as it lands
    const at = [T.keepW, T.image, T.free, T.authors, T.teach - 0.05], i = Math.max(0, at.filter(x => t > x).length - 1);
    const lx = (SLOTS[i] - 960) / 700, face = lx < -0.05 ? -1 : 1;
    hero(c, { x: 960, y: 1000, s: 0.58, face, look: [Math.min(1, Math.abs(lx) + 0.2), -0.85], turn: 0.15 + Math.abs(lx) * 0.4,
      nod: FILM.nod(t, [T.nothing + 0.3, T.image + 0.3, T.fixes + 0.3, T.earW + 0.3, T.handbook + 0.3]) * 0.4, mood: t > T.handbook ? 'smile' : 'keen' });
  }
})();
