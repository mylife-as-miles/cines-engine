/* C01 · THE HOOK ("Ninety seconds" to "make your own")
   The studio: the finished film plays on the dark monitor on the wall; the counts land on the wall beside it as the voice names
   them (12 sheets, 2 prompts, 2 x 45 s, 1 score); you watch. Then the clock and the failed ending; then the title. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('Ninety seconds'));
  const { seg } = FILM;
  const T = {
    open: W('Ninety seconds'), sheets: W('Twelve reference sheets'), prompts: W('Two prompts'), takes: W('Two takes'),
    score: W('And a score'), first: W('The first finished cut'),
  };
  const MON = [130, 100, 880, 495];   // the wall monitor, clear of the chair at right
  // the counts on the wall at right: [label, the word that names it]
  const COUNTS = [['12 SHEETS', T.sheets], ['2 PROMPTS', T.prompts], ['2 × 45 s', T.takes], ['1 SCORE IN CODE', T.score]];
  FILM.seq({
    id: 'C01', title: 'The hook', chapter: 'The hook', from: T.open,
    sound(S) { COUNTS.forEach(([, t], i) => S.cue('card_land_' + (1 + i % 3), t + 0.1, { x: 1500 })); },
    shots: [
      { at: T.open, name: 'the studio: the film on the dark monitor; the counts land on the wall as they are named; you watch', in: { type: 'cut' },
        clips: [{ name: 'omc_full', rect: MON, srcIn: 17.0, audio: false, poster: 'omc_face' }],
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { desk: true, chair: true });
          MKC.clip(c, { bezel: 'monitor' });
          COUNTS.forEach(([label, at], i) => {
            const k = seg(t, at, at + 0.35); if (k <= 0) return;
            g.save(); g.globalAlpha *= Math.min(1, k * 3); const y = 118 + i * 96;
            MK.chip(g, label, 1460, y + (1 - k) * -30, { px: 52, color: i === 3 ? MK.C.ORANGE : MK.C.TEAL }); g.restore();
          });
          const lookAt = t < T.sheets ? [-1, -0.5] : [0.3, -1];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.sheets ? 'keen' : 'smile', look: lookAt, turn: 0.35 });
        } },
    ],
  });
})();
