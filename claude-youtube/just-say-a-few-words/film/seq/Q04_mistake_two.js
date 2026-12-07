/* Q04 · MISTAKE TWO: A FEW WORDS ("Mistake 2." to "A few words is a trap with a microphone.")
   The MISTAKE 2 card stamps down. You, sure of yourself, beside a card: A FEW WORDS = 3. "It does not.": the 3 is struck out and an
   endless scroll unrolls down past the frame; your face falls. "a trap with a microphone": a wire cage trap baited with a hand mic,
   glinting; on "microphone" the door snaps shut. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('mistake 2'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    mistake: W('mistake 2'), two: W('2'), believe: W('you believe'), few: W('few words'), means: W('means'), doesAt: W('it does not'), not: W('not'),
    trapAt: W('a few words is'), trap: W('trap'), mic: W('microphone'), next: FILM.W('quick pause'),
  };

  FILM.seq({
    id: 'Q04', title: 'Mistake two: a few words', from: T.mistake,   // no chapter: it shares Q03's, "Mistakes one and two"
    sound(S) {
      S.cue('stamp', T.two, { x: 960, what: 'the MISTAKE 2 card stamps down' });
      S.cue('pop', T.few, { x: 1200, what: 'the card: A FEW WORDS = 3' });
      S.cue('pen_cross', T.not, { x: 1300, what: 'the 3 struck out' });
      S.cue('unroll', T.not + 0.25, { x: 1200, what: 'an endless scroll unrolls down past the frame' });
      S.cue('trap_snap', T.mic + 0.12, { x: 1130, what: 'the trap\'s door snaps shut over the mic; you jump' });
    },
    shots: [
      { at: T.mistake, name: '"Mistake 2.": the MISTAKE 2 card stamps down', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.two, { from: 2.3, amp: 12 });
          FW.softFront(c, 0.4, 14);
          if (st.on) { c.g.save(); c.g.globalAlpha = st.a; FW.card(c, 'mistakeCard', { n: 2, x: 960 + st.dx, y: 520 + st.dy + 8 * Math.sin(t * 1.6), scale: 1.0 * st.s, rot: 0.04, k: 1 }); c.g.restore(); }
          c.impact(T.two, 0.3, 10);
        } },
      { at: T.believe, name: '"You believe a few words means a few words. It does not.": A FEW WORDS = 3; the 3 struck out, an endless scroll unrolls', in: FW.WIPE,
        draw(c) {
          const t = c.t, cross = seg(t, T.not, T.not + 0.35), roll = seg(t, T.not + 0.25, T.trapAt - 0.1, 'inOutSine'), dn = t > T.not;
          YC.ground(c, 'sand');
          if (roll > 0) FW.card(c, 'endlessScroll', { x: 1200, y: 700, scale: 1.25, k: 1, unroll: roll, len: roll, time: t });   // the subject: PART n about 66 px tall
          FW.card(c, 'fewWords', { x: 1180, y: 330 + 6 * Math.sin(t * 1.7), scale: 0.86, k: seg(t, T.few, T.few + 0.35), cross });
          FW.you(c, { x: 330, y: 1010, s: 0.9, face: 1, pose: dn ? 'shrug' : t > T.few ? 'point' : 'stand', expr: dn ? 'confused' : 'smug', look: [0.6, -0.3], turn: 0.2, phase: t });
        } },
      { at: T.trapAt, name: '"A few words is a trap with a microphone.": a cage trap baited with a mic, you tiptoeing toward it; on "microphone" the door snaps shut and you jump', in: FW.WIPE,
        draw(c) {
          const t = c.t, snap = t > T.mic + 0.1;
          YC.ground(c, 'peach');
          FW.card(c, 'trap', { x: 1130, y: 560 + 6 * Math.sin(t * 1.3), scale: 0.92, k: 1, bait: 'mic', snap: seg(t, T.mic + 0.1, T.mic + 0.6), time: t });
          FW.you(c, { x: lerp(300, 380, seg(t, T.trapAt, T.mic)), y: 1010, s: 0.72, face: 1, pose: snap ? 'hand_mouth' : 'point', expr: snap ? 'scared' : 'hopeful', tremble: snap ? 2 : 0, dy: snap ? -22 * Math.sin(Math.PI * seg(t, T.mic + 0.1, T.mic + 0.45)) : 0, look: [0.6, -0.1], turn: 0.2, phase: t });
          c.impact(T.mic + 0.15, 0.3, 10);
        } },
    ],
  });
})();
