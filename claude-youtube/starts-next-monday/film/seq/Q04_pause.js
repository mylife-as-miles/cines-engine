/* Q04 · A QUICK PAUSE ("Quick pause." to "Right now.")
   The board freezes, drained, under a big pause sign. "If you have ever started something next Monday, subscribe": the series'
   subscribe sticker, pressed by your finger. "I will remind you": a bell card, REMINDER: MON. "Not on Monday": MON crossed out.
   "Right now": it flips over to NOW, and you give a thumbs up. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('quick pause'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    quick: W('quick pause'), ifYou: W('if you have ever'), started: W('started something'), subscribe: W('subscribe'), remind: W('i will remind you'),
    notOn: W('not on monday'), monday: W('monday', { after: W('not on') }), rightNow: W('right now'), next: FILM.W('now the preparation trap'),
  };

  FILM.seq({
    id: 'Q04', title: 'A quick pause', chapter: 'A quick pause', from: T.quick,
    sound(S) {
      S.bed('music_comedy_b', T.ifYou, T.next, { mood: 'the comedy bed back in after the freeze, light' });
      S.cue('freeze_frame', T.quick, { x: 960 }); S.cue('pause_click', T.quick + 0.12, { x: 960 }); S.silence(T.quick, T.ifYou);
      S.cue('sticker_pop', T.started, { x: 1300 }); S.cue('button_press', T.subscribe + 0.1, { x: 1300 }); S.cue('ding', T.subscribe + 0.25, { x: 1300 });
      S.cue('whoosh', T.remind, { x: 1150 }); S.cue('bell', T.remind + 0.35, { x: 900, what: 'the reminder bell rings' });
      S.cue('marker_squeak', T.monday, { x: 1260, what: 'MON crossed out' }); S.cue('card_flip', T.rightNow, { x: 1260, what: 'MON flips over to NOW' }); S.cue('ding', T.rightNow + 0.3, { x: 1260 });
    },
    shots: [
      { at: T.quick, name: '"Quick pause.": the board frozen, drained, under a big pause sign', in: 'cut',
        draw(c) {
          const t = c.t; MON.freeze(c, 'q04', T.quick - 0.06, 1);
          // the pause sign over the bedside table, between the brain and you (review 1: no face hidden)
          c.screen(); MON.card(c, 'pauseIcon', { x: 690, y: 700, scale: 1, k: seg(t, T.quick + 0.08, T.quick + 0.4) }); c.reset();
        } },
      { at: T.ifYou, name: '"If you have ever started something next Monday, subscribe": the subscribe sticker, pressed by your finger', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'peach');
          MON.you(c, { x: 450, y: 990, s: 0.95, face: 1, pose: t > T.subscribe - 0.6 ? 'point' : 'explain', expr: t > T.subscribe + 0.2 ? 'happy' : 'hopeful', look: [0.6, -0.1], turn: 0.25 });
          const press = seg(t, T.subscribe, T.subscribe + 0.15) * (1 - seg(t, T.subscribe + 0.2, T.subscribe + 0.4)), done = seg(t, T.subscribe + 0.25, T.subscribe + 0.3);
          MON.card(c, 'subscribeButton', { x: 1300, y: 480, scale: 0.9, k: seg(t, T.started - 0.1, T.started + 0.3), press, done, time: t });
          MUM.finger(c.g, 1320, 520, seg(t, T.subscribe - 0.45, T.subscribe - 0.05) * (1 - seg(t, T.subscribe + 0.7, T.subscribe + 1.0)), press, 1.0);
        } },
      { at: T.remind, name: '"I will remind you. Not on Monday. Right now.": a REMINDER bell card, MON crossed out, flips to NOW; your thumbs up', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'sky');
          MON.card(c, 'reminder', { x: 1200, y: 520, scale: 0.95, k: seg(t, T.remind, T.remind + 0.35), when: 'MON', strike: seg(t, T.monday, T.monday + 0.4), flip: seg(t, T.rightNow, T.rightNow + 0.35), time: t });
          MON.you(c, { x: 450, y: 990, s: 0.95, face: 1, pose: t > T.rightNow + 0.2 ? 'thumbs_up' : t > T.notOn ? 'no' : 'stand', expr: t > T.rightNow + 0.2 ? 'cheeky' : t > T.notOn ? 'firm' : 'happy', look: [0.5, -0.1], turn: 0.2 });
        } },
    ],
  });
})();
