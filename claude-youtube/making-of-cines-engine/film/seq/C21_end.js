/* C21 · END CARD ("Osita tells the stories. Claude keeps the handbook. Thanks for watching.") and the 8 s end screen after it
   The studio, warm: a screenplay (lettered SCREENPLAY) settles on the empty director's chair, the earshot headphones (on its seat in
   chapter 20) now hung on its back (the author tells the stories); the handbook on the shelf, 12 pages, gets its star while
   the laptop's Claude Code window says so (Claude keeps the handbook); you look at each, eyes open, and wave on "Thanks". Then a
   straight cut (round 3: no dissolve that shows two of everything) to the end card, held calm through the end screen: the title
   in three lines at 68 px (MKD.titleLines, the lock-up's type), the cines-engine chip at 48 px and "a film by Osita Miles", all in
   the left third (x 60 to 640), over the small studio (the same chair, headphones on its back and the screenplay on its seat, the
   book at 12 pages, you) on the opening's wall; the right two-thirds left quiet for YouTube's end-screen elements. A slow linear
   push keeps the card alive without moving anything past x 640 or into the 60 px margin; you wave, wave again smaller at +3.8 s,
   glance right towards the end screen, nod. The eyes close only in the waves. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C21'));
  const { seg, clamp, lerp } = FILM;
  const T = { a: MKD.chapter('C21'), stories: W('stories'), claude: W('Claude keeps'), handbook: W('handbook'), thanks: W('Thanks for watching'), watchingEnd: Wend('watching') };
  T.card = T.watchingEnd + 0.25;
  const C = MKD.C, INK = C.INK;
  const BG = '#F4C98E';
  // the hero's face: the open-eyed smile (MKC.MOODS.smile), the closed-eye laugh ('happy') only while waving
  const face = waving => (waving ? { expr: 'happy' } : MKC.MOODS.smile);
  // the chair's two props, the same in both shots: the earshot headphones hung on the back's right post, the screenplay on the seat
  // (k 0..1 drops it in). s is the chair's scale.
  function chairProps(q, ch, k) {
    const s = ch.s;
    MKD.headphones(q, ch.top[0] + 176 * s, ch.top[1] - 8 * s, 0.46 * s, { rot: 0.22 });   // hung on the back's right post, clear of the canvas
    if (!(k > 0)) return;
    // the screenplay stands on the seat, below the back canvas (which keeps its own line): SCREENPLAY at 50 px at the chair's full size
    q.save(); q.globalAlpha *= clamp(k * 2, 0, 1); q.translate(ch.seat[0], ch.seat[1] + 4 * s - (1 - k) * 240 * s); q.rotate(-0.06 + 0.06 * k); q.scale(s, s);
    MKD.card(q, -180, -148, 360, 148, { r: 6 });
    MKD.text(q, 'SCREENPLAY', 0, -108, { px: 50, weight: 900, align: 'center', maxW: 330 });
    for (let i = 0; i < 2; i++) MKD.line(q, -130, -60 + i * 30, 130 - (i === 1 ? 70 : 0), -60 + i * 30, 6, 'rgba(28,28,28,0.45)');
    q.restore();
  }
  FILM.seq({
    id: 'C21', title: 'End card', chapter: 'End card', from: T.a, bg: BG,
    sound(S) { S.cue('page_flip', T.a + 0.5, { x: 1330 }); S.cue('ding', T.handbook + 0.1, { x: 500 }); },
    shots: [
      { at: T.a, name: 'the studio: a screenplay settles on the director\'s chair (the headphones on its back); the handbook on the shelf gets its star and the laptop says so; you wave', in: 'cut',   // round 3: the orange wipe goes only into chapter cards, and C21 has none
        push: { from: 1.0, to: 1.012, x: 960, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          const pk = seg(t, T.a + 0.1, T.stories + 0.3, 'outCubic'), bk = seg(t, T.claude, T.handbook + 0.25, 'outBack');
          const S = MKD.studio(c, { color: BG, book: 12,
            laptopScreen: (q, sx, sy, sw, sh) => { MKD.miniTerm(q, sx, sy, sw, sh, []);
              if (t > T.claude) { q.save(); q.globalAlpha *= seg(t, T.claude, T.claude + 0.25); q.font = '600 54px ' + MKD.MONO; q.textBaseline = 'middle';
                MK.termRow(q, 'claude', '● handbook', sx + 40, sy + 136); MK.termRow(q, 'plain', '  12 pages', sx + 40, sy + 212, { color: '#FFE08A' }); q.restore(); } },
            onChair: (q, ch) => chairProps(q, ch, pk) });
          // the book on the shelf (12 pages since chapter 20) gets its star on "handbook"
          if (bk > 0 && S.book) { const p = FILM.pop(t, T.handbook, 0.4); g.save(); g.globalAlpha *= clamp(bk * 2, 0, 1) * (p.on ? p.a : 1);
            MK.star(g, S.book.right + 34, S.book.top + 70 - 20 * bk, 34 * (p.on ? p.s : 1), { rot: 0.2 * (1 - bk) }); g.restore(); }
          const lookChair = t < T.claude - 0.1, wave = t > T.thanks;
          c.fig('hero', Object.assign({ x: 1730, y: 1012, s: 0.66, face: -1, pose: wave ? 'wave' : 'stand', phase: t * 1.5, look: wave ? [0, 0] : lookChair ? [1, 0.3] : [1, -0.5], turn: wave ? 0 : 0.4,
            nod: FILM.nod(t, [T.stories + 0.2, T.handbook + 0.3]) * 0.4, dy: -FILM.breath(t, 6) }, face(wave)));
        } },
      { at: T.card, name: 'end card: the title in three lines, the cines-engine chip and "a film by Osita Miles" in the left third over the small studio; the right two-thirds left quiet for YouTube', in: { type: 'cut' }, push: { from: 1.0, to: 1.012, x: 348, y: 560, ease: 'linear' },
        draw(c) {
          const g = c.g, t = c.t, lt = t - T.card;
          MK.room(c);   // the same wall as the opening title
          // the left third: the lock-up's type in three lines (68 px; its widest line 549 px, centred on x 348, so 74..622 with the
          // outline), the cines-engine chip at 48 px, the byline
          const X = 348, last = MKD.titleLines(g, X, 168, 0.52);
          MK.chip(g, 'cines-engine', X, last + 82, { px: 48, color: C.TEAL });
          MKD.text(g, 'a film by Osita Miles', X, last + 178, { px: 52, weight: 800, color: '#4A4F59', align: 'center' });
          // the small studio, from x 92 to the hero's raised hand short of x 640: the author's chair with the same two props, the book, you
          const ch = MK.chair(g, 196, 1000, 0.62, {}); chairProps(g, ch, 1);
          MK.book(g, 396, 1000, 0.42, { base: true, pages: 12 });
          // a wave as the card comes up, a second smaller one at +3.8 s, a glance right towards the end screen, a nod back to you
          const wave = (lt > 1.0 && lt < 2.4) || (lt > 3.8 && lt < 4.8), glance = lt > 5.6 && lt < 7.2;
          c.fig('hero', Object.assign({ x: 556 + 4 * Math.sin(lt * 0.6), y: 1000, s: 0.42, face: 1, pose: wave ? 'wave' : 'stand', phase: lt * (lt > 3.8 ? 1.1 : 1.5),
            look: glance ? [1, -0.1] : [0.1, 0.2], turn: glance ? 0.45 : 0.05 * Math.sin(lt * 0.9), nod: FILM.nod(lt, [7.7]) * 0.5, dy: -FILM.breath(t, 6),
            blinks: [T.card + 0.6, T.card + 3.2, T.card + 5.3, T.card + 8.4] }, face(wave)));
        } },
    ],
  });
})();
