/* Q11 · END SCREEN (8 s after "See you in the next one.")
   The reception hall softened behind the right two-thirds (room for YouTube's end-screen elements), you small at the left with an idle
   loop (a breath, a nod, a glance), your cold plate of rice on a little table beside you. No text. */
(function () {
  'use strict';
  const from = FILM.Wend('one', { after: FILM.W('see you in the next') });
  FILM.seq({
    id: 'Q11', title: 'End screen', from,
    sound(S) { },
    shots: [
      { at: from, name: 'the end screen: the hall softened, you small at the left, idle; your cold rice', in: 'cut',
        draw(c) { FW.endScreen(c, { waveUntil: from + 0.8 }); } },
    ],
  });
})();
