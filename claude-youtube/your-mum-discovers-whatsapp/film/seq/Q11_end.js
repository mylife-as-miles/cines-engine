/* Q11 · END SCREEN (8 s after "See you in the next one")
   Your living room softened behind the right two-thirds; you small at the left with an idle loop, your phone in hand; a final rose pings
   in on it (a small notification with the rose) and you smile. The right two-thirds stay quiet for YouTube's end-screen elements. */
(function () {
  'use strict';
  const end = FILM.Wend('one', { after: FILM.W('next one', { after: FILM.W('see you') }) });
  const T = { end, ping: end + 3.0 };
  FILM.seq({
    id: 'Q11', title: 'End screen', from: T.end,
    sound(S) { S.cue('msg_in', T.ping, { x: 420 }); },
    shots: [
      { at: T.end, name: 'end screen: the wave settles; your phone in hand, a final rose pings in', in: 'cut',
        draw(c) { MUM.endScreen(c, { waveUntil: T.end + 1.4, ping: T.ping }); } },
    ],
  });
})();
