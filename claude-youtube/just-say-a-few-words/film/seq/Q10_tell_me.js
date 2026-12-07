/* Q10 · TELL ME ("Now tell me, what is the worst just say a few words moment you have ever had?" to "See you in the next one.")
   You, over the softened hall, asking; a comment bubble types itself in beside you: I said 'happy birthday' at a wedding. "Drop it
   below, I am collecting them.": comment cards drop into a glass jar. "See you in the next one.": the end screen's layout, you waving. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('now tell me'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    now: W('now tell me'), tell: W('tell me'), what: W('what is the worst'), worst: W('worst'), moment: W('moment'), had: W('had'), drop: W('drop it'), below: W('below'),
    collecting: W('collecting'), see: W('see you'), next: FILM.Wend('one', { after: FILM.W('see you in the next') }),
  };

  FILM.seq({
    id: 'Q10', title: 'Tell me', chapter: 'Tell me', from: T.now,
    sound(S) {
      S.cue('pop', T.what, { x: 1200, what: 'a comment bubble pops up beside you' });
      S.cue('typing', T.what + 0.4, { x: 1200, what: 'the comment types itself in' });
      S.cue('card_drop', T.below, { x: 1200, what: 'comment cards drop into the jar' });
      S.cue('card_drop', T.collecting, { x: 1200 });
      S.cue('whoosh', T.see, { x: 960, what: 'into the end screen: you wave' });
    },
    shots: [
      { at: T.now, name: '"Now tell me, what is the worst just say a few words moment you have ever had?": you ask; a comment bubble types itself in', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          FW.softHall(c, 0.45, 14);
          FW.you(c, { x: 400, y: 1010, s: 0.9, face: 1, pose: t > T.what ? 'explain' : 'wave', expr: t > T.worst ? 'cheeky' : 'happy', look: [0.5, -0.1], turn: 0.2, phase: t });
          FW.comment(c.g, 1220, 440 + 6 * Math.sin(t * 1.4), 1.0, { k: seg(t, T.what, T.what + 0.4), type: seg(t, T.what + 0.4, T.had, 'linear'), lines: ['I said ‘happy', 'birthday’ at a wedding'] });
        } },
      { at: T.drop, name: '"Drop it below, I am collecting them.": comment cards drop into a glass jar', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'peach');
          FW.you(c, { x: 400, y: 1010, s: 0.9, face: 1, pose: 'point', expr: 'happy', look: [0.6, 0.1], turn: 0.2, phase: t });
          FW.card(c, 'commentJar', { x: 1200, y: 540, scale: 0.82, label: 'YOUR\nMOMENTS', n: lerp(2, 6, seg(t, T.drop + 0.2, T.see - 0.2)), k: seg(t, T.drop, T.drop + 0.35), time: t });
        } },
      { at: T.see, name: '"See you in the next one.": the end screen\'s layout, you waving', in: FW.WIPE,
        draw(c) { FW.endScreen(c, { waveUntil: T.next + 0.8 }); } },
    ],
  });
})();
