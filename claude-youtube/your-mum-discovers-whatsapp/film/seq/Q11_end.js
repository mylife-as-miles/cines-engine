/* Q11 · END SCREEN (8 s after "See you in the next one")
   Your living room softened behind the right two-thirds; you small at the left with an idle loop, your phone in hand; a final rose pings
   in on it (a small notification with the rose) and you smile. The right two-thirds stay quiet for YouTube's end-screen elements. */
(function () {
  'use strict';
  const end = FILM.Wend('one', { after: FILM.W('next one', { after: FILM.W('see you') }) });
  const T = { end, ping: end + 2.6 };
  FILM.seq({
    id: 'Q11', title: 'End screen', from: T.end,
    sound(S) { S.cue('msg_in', T.ping, { x: 420 }); },
    shots: [
      { at: T.end, name: 'end screen: the living room softened, you small at the left; a final rose pings in on your phone', in: { type: 'wipe', dir: 'left', color: '#C9B8DD' },
        draw(c) {
          const t = c.t, g = c.g; MUM.softLiving(c, 'evening', 0.5, 14);
          const lt = t - T.end, idle = { dy: -FILM.breath(t, 1) * 0.8, nod: 0.08 * FILM.wob(t, 0.3, 23), turn: 0.08 + 0.08 * FILM.wob(t, 0.15, 29) };
          const got = t > T.ping + 0.3;
          const f = MUM.you(c, Object.assign({ x: 360, y: 1000, s: 0.78, face: 1, pose: 'stand', hold: 'phone_front', expr: got ? 'happy' : 'sweet', look: got ? [0.2, 0.6] : [0.3, 0.3], phoneGlow: got ? 1 : 0.3 }, idle));
          const st = FILM.pop(t, T.ping, 0.32), hand = f.A ? f.A.handR : [420, 640];
          GFX.at(g, hand[0] + 150, hand[1] - 200, st, q => { GFX.rr(q, -120, -100, 240, 200, 30); GFX.inked(q, '#FFFFFF', 6); MUM.image(q, 'rose', -100, -80, 200, 160, { t, text: 0 }); q.beginPath(); q.moveTo(-60, 98); q.lineTo(-110, 150); q.lineTo(-10, 98); q.closePath(); GFX.inked(q, '#FFFFFF', 6); q.beginPath(); q.rect(-58, 90, 46, 14); q.fillStyle = '#FFFFFF'; q.fill(); });
        } },
    ],
  });
})();
