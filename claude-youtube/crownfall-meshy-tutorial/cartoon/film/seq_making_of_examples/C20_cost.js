/* C20 · COST, AND WHAT WE'D KEEP ("What did it all cost?" to "teach the handbook.")
   1. The studio (the chapter card at the standard size first): a printer on the wall, cabled to the laptop, prints The Weight of
      Heaven's bill (fal about $102.45, of it references $10.89; two Lyria pieces $0.08 each; about 267 Higgsfield credits quoted;
      six days; on hold) line by line on the voice, while Claude's ledger on the laptop lights the same line; you stand to the bill's
      right and read it (brows up at the $102, wry at "on hold"); the author's chair, headphones on its seat, stands clear at the right.
   2. A cut on "The D-Word" to the wall, closer: The Weight of Heaven's bill pinned at the left at full size (readable for ten
      seconds), the printer at the right printing THE D-WORD's beside it (CapCut on free credits; 174.26 Higgsfield credits in the
      voice's own groups: test 20, intro and title card 60, redraws of takes 2 and 3 76.5, re-voicing 17.76; the Lyria theme about
      $0.08; 29 hours; finished); you between them, relieved at "free", laughing at eight cents, then looking back at the first.
   3. A cut to what we'd keep, on a long shelf on the studio's wall, each arriving on its rule, no words: a go card, grey until the
      author's cursor taps it on "go." (MK.cursorTap); a picture with a paperclip and a struck-out film strip beside it; a code
      bracket with a $0 tag; the author's chair with the headphones; and the book, which grows three pages (9 to 12). */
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
  T.keepW = W('keep', { after: T.keep }); T.go = W('go', { after: T.nothing });
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E', SUB = '#4A4F59';
  // the hero, open-eyed: o.mood takes a face from MKC.MOODS
  const hero = (c, o) => { const { mood, ...rest } = o; const s = rest.s || 0.6; for (const k in rest) if (rest[k] === undefined) delete rest[k];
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
  // Claude's ledger on the laptop: one row per printed line, the newest lit (the bill on the wall is the 50 px copy)
  const LEDGER = ['  fal, generation   $102.45', '    references        $10.89', '  Lyria x 2       $0.08 each', '  Higgsfield, quoted ~267 cr', '  six days          on hold'];
  function ledger(q, sx, sy, sw, sh, t) {
    MKD.miniTerm(q, sx, sy, sw, sh, []);
    if (t < T.cost) return;
    const n = printed(R1, t);
    q.save(); q.font = '600 27px ' + MKD.MONO; q.textBaseline = 'middle';
    MK.termRow(q, 'claude', n > 0 ? '● costs: The Weight of Heaven' : '● costs', sx + 18, sy + 74);
    for (let i = 1; i < Math.ceil(n - 1e-6); i++) { const lit = i === Math.ceil(n - 1e-6) - 1;
      if (lit) { q.fillStyle = 'rgba(255,224,138,0.16)'; q.fillRect(sx + 8, sy + 74 + i * 40 - 19, sw - 16, 38); }
      MK.termRow(q, 'plain', LEDGER[i - 1], sx + 18, sy + 74 + i * 40, { color: lit ? '#FFE08A' : '#C9D1DC' }); }
    q.restore();
  }
  // shot 1 (the studio, to "The D-Word"): a shorter desk and laptop at the left, the wall printer beside it (cabled to it), you to
  // the bill's right, the author's chair clear of you at the right. Shot 2 (from "The D-Word"): the wall, closer: The Weight of
  // Heaven's bill pinned at the left at full size, the printer at the right printing THE D-WORD's beside it; you between them.
  const PX = 1140, PY = 270, PW = 744, CH = { x: 1766, s: 0.62 };
  const PX2 = 1378, PY2 = 200, PIN = { x: 452, y: 196 };

  FILM.seq({
    id: 'C20', title: "Cost, and what we'd keep", chapter: "Cost, and what we'd keep", from: T.a, bg: BG,
    sound(S) {
      S.cue('receipt', T.woh - 0.1, { x: PX });
      S.cue('page_flip', T.dw, { x: 450 });
      S.cue('receipt', T.dw + 0.25, { x: PX2 });
      S.cue('card_land_1', T.nothing + 0.05, { x: 260 });
      S.cue('click', T.go, { x: 300 });
      S.cue('card_land_2', T.image + 0.05, { x: 610 });
      S.cue('card_land_3', T.free + 0.05, { x: 960 });
      S.cue('warm_chord', T.earW + 0.1, { x: 1310 });
      S.cue('page_flip', T.handbook + 0.05, { x: 1660 });
    },
    shots: [
      // ---------------------------------------------------------------- The Weight of Heaven's bill, in the studio
      { at: T.a, name: 'the studio: the wall printer, cabled to the laptop, prints The Weight of Heaven\'s bill while Claude\'s ledger lights each line on the laptop; you read it, the author\'s chair clear at the right', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.012, x: 960, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          MKD.studio(c, { book: 9, deskW: 800, laptopX: 440, lw: 520, lh: 325, laptopScreen: (q, sx, sy, sw, sh) => ledger(q, sx, sy, sw, sh, t),
            chairOpts: { x: CH.x, s: CH.s }, onChair: (q, ch) => MKD.headphones(q, ch.seat[0], ch.seat[1] - 150 * 0.36, 0.36, {}) });
          // the printer comes down on its cable once the chapter card has gone
          const dn = seg(t, T.a + 1.75, T.a + 2.15, 'outBack'), oy = (1 - dn) * -380;
          if (t > T.a + 1.75) {
            g.save(); g.beginPath(); g.moveTo(PX - PW / 2 - 30, PY - 30 + oy); g.bezierCurveTo(PX - PW / 2 - 90, PY + 60 + oy, 760, 380, 706, 470);   // the cable to the laptop
            g.lineWidth = 13; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#4A4F59'; g.stroke(); g.restore();
            MKD.till(g, PX, PY + oy, PW, R1, { n: printed(R1, t), rh: 62 });
          }
          // you read it at your eye level: brows up at the $102, a wry look at "on hold"
          const mood = t < T.about ? 'keen' : t < T.generation + 0.3 ? null : t < T.credits + 0.3 ? 'keen' : 'wry';
          hero(c, { x: 1584, y: 1012, s: 0.56, face: -1, look: [1, -0.25 + 0.3 * clamp(printed(R1, t) / 6, 0, 1)], turn: 0.35, mood,
            expr: mood ? undefined : 'surprised', nod: FILM.nod(t, [T.credits + 0.5]) * 0.4 });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.75, "Cost, and what we'd keep");
        } },
      // ---------------------------------------------------------------- THE D-WORD's, printed beside it
      { at: T.dw, name: 'the wall, closer: The Weight of Heaven\'s bill pinned at full size on the left; the printer on the right prints THE D-WORD\'s beside it, item by item; you between them, relieved at "free", laughing at the cents', in: { type: 'cut' }, push: { from: 1.0, to: 1.015, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t;
          MK.room(c, {});
          // the cable runs from the printer's left end down to the floor (to the laptop, off to the left)
          g.save(); g.beginPath(); g.moveTo(PX2 - PW / 2 - 30, PY2 - 30); g.bezierCurveTo(PX2 - PW / 2 - 44, PY2 + 160, 972, 700, 978, 1090);
          g.lineWidth = 13; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#4A4F59'; g.stroke(); g.restore();
          // The Weight of Heaven's bill, torn off and pinned (a small settle as the pin goes in), full size: it stays readable to the end
          const pk = seg(t, T.dw, T.dw + 0.35, 'outCubic');
          g.save(); g.translate(PIN.x, PIN.y); g.rotate(-0.015 + (1 - pk) * 0.05); g.scale(1 + (1 - pk) * 0.04, 1 + (1 - pk) * 0.04); MKD.till(g, 0, 0, PW, R1, { rh: 62, slot: false }); g.restore();
          if (pk > 0.6) { g.beginPath(); g.arc(PIN.x, PIN.y + 6, 12, 0, 7); MKD.fs(g, C.RED, 3.4); }
          MKD.till(g, PX2, PY2, PW, R2, { n: printed(R2, t), rh: 62 });
          // you, between them: eyes on the new bill as it prints; relief at the free credits, a laugh at eight cents, then a look back
          const laugh = t > T.music && t < T.music + 0.9, back = t > T.music + 1.3;
          const mood = laugh ? null : t > T.music ? 'smile' : t > T.capcut && t < T.higgs2 + 0.2 ? 'smile' : 'keen';
          hero(c, { x: 880, y: 1012, s: 0.5, face: back ? -1 : 1, pose: laugh ? 'hand_mouth' : 'stand', expr: laugh ? 'happy' : undefined, mood,
            look: back ? [1, -0.45] : [1, -0.5 + 0.45 * clamp(printed(R2, t) / 9, 0, 1)], turn: 0.3, nod: FILM.nod(t, [T.capcut + 0.3]) * 0.5 });
        } },
      // ---------------------------------------------------------------- what we'd keep, on a shelf on the studio's wall
      { at: T.keep, name: 'what we\'d keep: on a shelf, each on its rule: a go card (tapped on "go"); a picture with a paperclip, a film strip struck out; a code bracket, $0; the author\'s chair with the headphones; the book grows', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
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
    drop(T.nothing, SLOTS[0], x => MKD.goCard(g, x, SY - 112, 1.25, { color: t >= T.go ? C.GREEN : '#A3A8B0' }));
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
    // the author's Go: the cursor taps the card on "go." and it turns green
    MK.cursorTap(g, SLOTS[0] + 40, SY - 100, t, T.go, {});
    // you: turn to the shelf's left end on "keep", then look at each thing as it lands
    const at = [T.keepW, T.image, T.free, T.authors, T.teach - 0.05], i = Math.max(0, at.filter(x => t > x).length - 1);
    const lx = (SLOTS[i] - 960) / 700, face = lx < -0.05 ? -1 : 1;
    hero(c, { x: 960, y: 1000, s: 0.58, face, look: [Math.min(1, Math.abs(lx) + 0.2), -0.85], turn: 0.15 + Math.abs(lx) * 0.4,
      nod: FILM.nod(t, [T.nothing + 0.3, T.image + 0.3, T.fixes + 0.3, T.earW + 0.3, T.handbook + 0.3]) * 0.4, mood: t > T.handbook ? 'smile' : 'keen' });
  }
})();
