/* C21 · END CARD ("Osita tells the stories. Claude keeps the handbook. Thanks for watching.") and the 8 s end screen after it
   The studio, warm: a screenplay settles on the empty director's chair (the author tells the stories); the book lands by the laptop
   (Claude keeps the handbook); you wave. Then the end card, held calm through the end screen: the title and "a film by Osita
   Miles" in the left third over the small studio, you idling beside it; the right two-thirds a soft, empty wall for YouTube's
   end-screen elements. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('Osita tells the stories'));
  const { seg, clamp, lerp } = FILM;
  const T = { a: W('Osita tells the stories'), stories: W('stories'), claude: W('Claude keeps'), handbook: W('handbook'), thanks: W('Thanks for watching'), watchingEnd: Wend('watching') };
  T.card = T.watchingEnd + 0.25;
  const C = MKD.C, INK = C.INK;
  const BG = '#F4C98E';
  FILM.seq({
    id: 'C21', title: 'End card', chapter: 'End card', from: T.a, bg: BG,
    sound(S) { S.cue('thud', T.handbook + 0.1, { x: 900 }); },
    shots: [
      { at: T.a, name: 'the studio: a screenplay settles on the director\'s chair; the book lands by the laptop; you wave', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t;
          const pk = seg(t, T.a + 0.1, T.stories + 0.3, 'outCubic'), bk = t > T.claude ? seg(t, T.claude, T.handbook + 0.2, 'outBack') : 0;
          MKD.studio(c, { color: BG, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []),
            desk: q => { if (bk > 0) { q.save(); q.translate(0, (1 - bk) * -300); MKD.book(q, 980, 770, 0.8, { thick: 60, title: 'cines-engine', w: 300, titlePx: 36 }); q.restore(); } },
            onChair: (q, ch) => { if (pk > 0) { q.save(); q.globalAlpha *= clamp(pk * 2, 0, 1); q.translate(ch.seat[0], ch.seat[1] - 20 - (1 - pk) * 240); q.rotate(-0.08 + 0.08 * pk); MKD.card(q, -110, -150, 220, 150, { r: 6 }); for (let i = 0; i < 3; i++) MKD.line(q, -70, -70 + i * 26, 70 - (i === 2 ? 40 : 0), -70 + i * 26, 5, 'rgba(28,28,28,0.45)'); q.restore(); } } });
          const lookChair = t < T.claude - 0.1, wave = t > T.thanks;
          c.fig('hero', { x: 1730, y: 1012, s: 0.66, face: wave ? 1 : -1, pose: wave ? 'wave' : 'stand', phase: t * 1.5, expr: 'happy', look: wave ? [0, 0] : lookChair ? [1, 0.3] : [1, 0.15], turn: wave ? 0 : 0.35, dy: -FILM.breath(t, 6) });
        } },
      { at: T.card, name: 'end card: the title and "a film by Osita Miles" in the left third over the small studio; the right two-thirds left quiet for YouTube', in: { type: 'fade', dur: 0.6 }, push: { from: 1.0, to: 1.02, x: 360, y: 540, ease: 'outCubic' },
        draw(c) {
          const g = c.g, t = c.t, lt = t - T.card;
          MKD.bg(c, '#F6DDB8', { vignette: 0.06 });
          // the left third: the title, the byline, and the small studio under them
          MK.bigText(g, 'How We Make', 90, 230, { px: 92, align: 'left' });
          MK.bigText(g, 'Films with', 90, 340, { px: 92, align: 'left' });
          MK.bigText(g, 'Claude', 90, 450, { px: 92, align: 'left', color: '#FFE3B8' });
          MKD.text(g, 'a film by Osita Miles', 94, 545, { px: 52, weight: 800, color: '#4A4F59' });
          // the small studio: the chair with the headphones and the book; you beside it, idling
          g.save(); g.translate(0, 0);
          const ch = MKD.chair(g, 230, 1000, 0.58, {}); MKD.headphones(g, ch.seat[0], ch.seat[1] - 150 * 0.48, 0.48, {});
          MKD.book(g, 470, 1000, 0.62, { thick: 56, title: 'cines-engine', w: 300, titlePx: 32 });
          MKD.line(g, 40, 1002, 720, 1002, 4.6, 'rgba(28,28,28,0.35)');
          g.restore();
          const glance = lt > 3.8 && lt < 5.4;
          c.fig('hero', { x: 640 + 6 * Math.sin(lt * 0.6), y: 1000, s: 0.42, face: 1, pose: lt > 1.0 && lt < 2.4 ? 'wave' : 'stand', phase: lt * 1.5, expr: 'happy', look: glance ? [1, -0.2] : [0.1, 0.2], turn: glance ? 0.45 : 0.05 * Math.sin(lt * 0.9), dy: -FILM.breath(t, 6), blinks: [T.card + 0.9, T.card + 3.4, T.card + 6.2, T.card + 6.45] });
        } },
    ],
  });
})();
