/* Q10 · END SCREEN (8 s after "See you in the next one")
   Your flat softened behind the right two-thirds; you small at the left with an idle loop, the wave settling; the notebook open on a side
   table beside you. The right two-thirds stay quiet for YouTube's end-screen elements. */
(function () {
  'use strict';
  const end = FILM.Wend('one', { after: FILM.W('next one', { after: FILM.W('see you') }) });
  const T = { end };
  FILM.seq({
    id: 'Q10', title: 'End screen', from: T.end,
    sound(S) { S.cue('page_turn', T.end + 3.0, { x: 630, what: 'a soft page turn in the notebook' }); },
    shots: [
      { at: T.end, name: 'end screen: the wave settles; you small at the left, the notebook open beside you', in: 'cut',
        draw(c) { MON.endScreen(c, { waveUntil: T.end + 1.4 }); } },
    ],
  });
})();
