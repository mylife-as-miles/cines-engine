/* Q09 · TELL ME ("Now tell me" to "See you in the next one")
   Your flat, softened: you ask; a comment bubble with a sample ("learning guitar"). "Drop it below, I am collecting them": comment cards
   drop into the jar labelled NEXT MONDAY. "See you in the next one": you wave. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('now tell me'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    tell: W('now tell me'), what: W('what is the one thing'), keep: W('keep starting'), monday: W('monday', { after: W('keep starting') }), drop: W('drop it below'),
    collecting: W('i am collecting'), see: W('see you in the next one'), end: Wend('one', { after: W('next one', { after: W('see you') }) }),
  };

  FILM.seq({
    id: 'Q09', title: 'Tell me', chapter: 'Tell me', from: T.tell,
    sound(S) {
      S.bed('music_close', T.tell, T.end + 8, { mood: 'a warm, light closing theme, carrying on under the end screen' });
      S.cue('pop', T.what + 0.3, { x: 1200, what: 'the comment bubble' }); S.cue('type_keys', T.what + 0.6, { x: 1200, what: 'the sample typed' });
      S.cue('whoosh', T.drop, { x: 1200 }); for (let i = 0; i < 4; i++) S.cue('card_drop_glass', T.drop + 0.4 + i * 0.6, { x: 1250, what: 'a comment card drops into the jar' });
      S.cue('whoosh', T.see, { x: 900 });
    },
    shots: [
      { at: T.tell, name: '"Now tell me, what is the one thing you keep starting next Monday?": you ask; a comment bubble with a sample', in: MON.WIPE,
        draw(c) {
          const t = c.t; MON.softLiving(c, 'evening', 0.45, 12);
          MON.you(c, { x: 520, y: 1000, s: 0.95, face: 1, pose: 'explain', expr: t > T.keep ? 'hopeful' : 'happy', look: [0.5, -0.2], turn: 0.25 });
          MON.comment(c.g, 1220, 440, 1.0, { k: seg(t, T.what + 0.3, T.what + 0.7), name: 'viewer', text: 'learning guitar', type: seg(t, T.what + 0.6, T.keep + 0.4) });
        } },
      { at: T.drop, name: '"Drop it below, I am collecting them": comment cards drop into the jar labelled NEXT MONDAY', in: MON.WIPE,
        draw(c) {
          const t = c.t; MON.softLiving(c, 'evening', 0.45, 12);
          MON.card(c, 'commentJar', { x: 1150, y: 560, scale: 0.85, k: seg(t, T.drop, T.drop + 0.3), n: clamp((t - T.drop - 0.3) / 0.6, 0, 4), label: 'NEXT\nMONDAY', comment: 'learning guitar', name: 'viewer', time: t });
          MON.you(c, { x: 300, y: 1000, s: 0.92, face: 1, pose: t > T.collecting ? 'thumbs_up' : 'point', expr: 'happy', look: [0.6, -0.1], turn: 0.25 });
        } },
      { at: T.see, name: '"See you in the next one": you wave', in: 'cut',
        draw(c) {
          const t = c.t; MON.softLiving(c, 'evening', 0.5, 14);
          MON.you(c, { x: 820, y: 1000, s: 0.95, face: 1, pose: 'wave', expr: 'happy', look: [0, 0], turn: 0, phase: t * 1.4 });
        } },
    ],
  });
})();
