/* C21 · END CARD ("Osita tells the stories. Claude keeps the handbook. Thanks for watching.") and the 8 s end screen after it
   The studio, warm: a screenplay settles on the empty director's chair (the author tells the stories); the book lands by the laptop
   (Claude keeps the handbook); you look at each, eyes open, and wave on "Thanks". Then the end card, held calm through the end
   screen: the opening's title lock-up and "a film by Osita Miles" in the left third (ending by x = 640) over the small studio (the
   author's chair with the headphones, the book at 12 pages, you), on the opening's wall; the right two-thirds left quiet for
   YouTube's end-screen elements. A slow linear drift about x = 640 keeps the card alive without moving anything past that line;
   you wave, wave again smaller at +3.8 s, glance right towards the end screen, nod. The eyes close only in the waves. */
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
  FILM.seq({
    id: 'C21', title: 'End card', chapter: 'End card', from: T.a, bg: BG,
    sound(S) { S.cue('thud', T.handbook + 0.1, { x: 900 }); },
    shots: [
      { at: T.a, name: 'the studio: a screenplay settles on the director\'s chair; the book lands by the laptop; you wave', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.012, x: 960, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          const pk = seg(t, T.a + 0.1, T.stories + 0.3, 'outCubic'), bk = t > T.claude ? seg(t, T.claude, T.handbook + 0.2, 'outBack') : 0;
          MKD.studio(c, { color: BG, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []),
            desk: q => { if (bk > 0) { q.save(); q.translate(0, (1 - bk) * -300); MK.book(q, 1000, 770, 0.5, { base: true, pages: 12 }); q.restore(); } },   // the handbook, as thick as at the end of chapter 20
            onChair: (q, ch) => { if (pk > 0) { q.save(); q.globalAlpha *= clamp(pk * 2, 0, 1); q.translate(ch.seat[0], ch.seat[1] - 20 - (1 - pk) * 240); q.rotate(-0.08 + 0.08 * pk); MKD.card(q, -110, -150, 220, 150, { r: 6 }); for (let i = 0; i < 3; i++) MKD.line(q, -70, -70 + i * 26, 70 - (i === 2 ? 40 : 0), -70 + i * 26, 5, 'rgba(28,28,28,0.45)'); q.restore(); } } });
          const lookChair = t < T.claude - 0.1, wave = t > T.thanks;
          c.fig('hero', Object.assign({ x: 1730, y: 1012, s: 0.66, face: -1, pose: wave ? 'wave' : 'stand', phase: t * 1.5, look: wave ? [0, 0] : lookChair ? [1, 0.3] : [1, 0.15], turn: wave ? 0 : 0.35,
            nod: FILM.nod(t, [T.stories + 0.2, T.handbook + 0.3]) * 0.4, dy: -FILM.breath(t, 6) }, face(wave)));
        } },
      { at: T.card, name: 'end card: the title and "a film by Osita Miles" in the left third over the small studio; the right two-thirds left quiet for YouTube', in: { type: 'fade', dur: 0.6 }, push: { from: 1.0, to: 1.03, x: 640, y: 720, ease: 'linear' },
        draw(c) {
          const g = c.g, t = c.t, lt = t - T.card;
          MK.room(c);   // the same wall as the opening title
          // the left third: the title lock-up of the opening (MK.titleLockup), scaled to end by x = 640, the byline, the small studio
          const ts = Math.min(0.5, (640 - 90) / (2 * MK.titleLockup.halfW(g))), tx = 90 + MK.titleLockup.halfW(g) * ts;
          MK.titleLockup(g, tx, 270, ts);
          MKD.text(g, 'a film by Osita Miles', tx, 500, { px: 52, weight: 800, color: '#4A4F59', align: 'center' });
          // the small studio, from x 92 (under the title's left edge) to the hero's raised hand short of x 640: the author's chair
          // with the headphones, the book, you
          const ch = MK.chair(g, 192, 1000, 0.58, {}); MKD.headphones(g, ch.seat[0], ch.seat[1] - 150 * 0.48, 0.48, {});
          MK.book(g, 384, 1000, 0.42, { base: true, pages: 12 });
          // a wave as the card comes up, a second smaller one at +3.8 s, a glance right towards the end screen, a nod back to you
          const wave = (lt > 1.0 && lt < 2.4) || (lt > 3.8 && lt < 4.8), glance = lt > 5.6 && lt < 7.2;
          c.fig('hero', Object.assign({ x: 548 + 4 * Math.sin(lt * 0.6), y: 1000, s: 0.42, face: 1, pose: wave ? 'wave' : 'stand', phase: lt * (lt > 3.8 ? 1.1 : 1.5),
            look: glance ? [1, -0.1] : [0.1, 0.2], turn: glance ? 0.45 : 0.05 * Math.sin(lt * 0.9), nod: FILM.nod(lt, [7.7]) * 0.5, dy: -FILM.breath(t, 6),
            blinks: [T.card + 0.6, T.card + 3.2, T.card + 5.3, T.card + 8.4] }, face(wave)));
        } },
    ],
  });
})();
