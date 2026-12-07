/* Q05 · A QUICK PAUSE ("Quick pause." to "Okay, back to the clock.")
   The trap's frame freezes and drains; THE CLOCK swings in and a pause badge slams on: PAUSED. "If you have ever been caught with a
   microphone and no plan": you at the mic, sweating; the series' subscribe sticker, pressed by a finger on "subscribe". "Then you will
   know when the next rescue plan is coming": a bell card rings beside the life ring. "Okay, back to the clock.": THE CLOCK swings in,
   still paused, and on "clock" it un-pauses and whirrs down to 1:30. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('quick pause'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    quick: W('quick pause'), pause: W('pause'), ifYou: W('if you have ever'), caught: W('caught'), mic: W('microphone'), plan: W('no plan'), subscribe: W('subscribe'),
    then: W('then you will know'), know: W('know'), rescue: W('rescue plan'), coming: W('coming'), okay: W('okay back'), back: W('back to the clock'), clock: W('clock'),
    next: FILM.W('one minute 30'),
  };
  const HELD = 112;   // the readout the pause holds (1:52)

  FILM.seq({
    id: 'Q05', title: 'A quick pause', chapter: 'A quick pause', from: T.quick,
    sound(S) {
      FW.clockCues(S, { t0: T.quick, pause: T.pause + 0.05, what: 'frozen: the pause badge' });
      S.silence(T.quick - 0.06, T.ifYou + 0.1);
      S.cue('subscribe_press', T.subscribe + 0.1, { x: 1360, what: 'the subscribe sticker pressed' });
      S.cue('ding', T.subscribe + 0.3, { x: 1360 });
      S.cue('bell', T.know, { x: 700, what: 'the bell card rings' });
      S.cue('pop', T.rescue, { x: 1180, what: 'a small life ring hangs on the bell card' });
      FW.clockCues(S, { t0: T.okay, run: [[T.clock, T.next + 1.2]], what: 'still paused, then running again on "clock"' });
      S.cue('pause_click', T.clock, { x: FW.CLOCK.x, what: 'the clock un-pauses' });
    },
    shots: [
      { at: T.quick, name: '"Quick pause.": the frame freezes and drains; THE CLOCK swings in and a pause badge slams on', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.freeze(c, 'q05', T.quick - 0.06, seg(t, T.quick, T.quick + 0.25));
          FW.clock(c, { t0: T.quick, secs: HELD, paused: seg(t, T.pause + 0.05, T.pause + 0.35) });
        } },
      { at: T.ifYou, name: '"If you have ever been caught with a microphone and no plan, subscribe.": you at the mic, sweating; the subscribe sticker, pressed', in: FW.WIPE,
        draw(c) {
          const t = c.t, press = seg(t, T.subscribe, T.subscribe + 0.15) * (1 - seg(t, T.subscribe + 0.2, T.subscribe + 0.4)), done = seg(t, T.subscribe + 0.25, T.subscribe + 0.3);
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: 2.0 }, you: { pose: 'hold_mic', expr: t > T.plan ? 'scared' : 'worried', sweat: 1, tremble: 1.2, look: [0.3, 0] } });
          c.screen();
          FW.card(c, 'subscribeButton', { x: 1370, y: 520, scale: 0.85, k: seg(t, T.caught - 0.1, T.caught + 0.3), press, done, time: t });
          MUM.finger(c.g, 1390, 560, seg(t, T.subscribe - 0.45, T.subscribe - 0.05) * (1 - seg(t, T.subscribe + 0.7, T.subscribe + 1.0)), press, 1.0);
          c.reset();
        } },
      { at: T.then, name: '"Then you will know when the next rescue plan is coming.": a bell card rings beside the life ring', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'sky');
          FW.card(c, 'bellRing', { x: 1180, y: 520, scale: 1.05, k: seg(t, T.then, T.then + 0.35), ring: seg(t, T.know - 0.1, T.know + 0.2) * (1 - seg(t, T.coming + 0.6, T.coming + 1.2)), buoy: t > T.rescue, time: t });
          FW.you(c, { x: 480, y: 1000, s: 0.9, face: 1, pose: t > T.rescue ? 'thumbs_up' : 'point', expr: t > T.rescue ? 'happy' : 'hopeful', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
      { at: T.okay, name: '"Okay, back to the clock.": THE CLOCK swings in, still paused; on "clock" it un-pauses and whirrs down to 1:30', in: FW.WIPE,
        draw(c) {
          const t = c.t, run = t > T.clock;
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: 2.0 }, you: { pose: 'hold_mic', expr: run ? 'scared' : 'worried', sweat: 1, tremble: run ? 1.5 : 0.8, look: [0.4, -0.2] } });
          FW.clock(c, { t0: T.okay, secs: FW.clockSecs(t, [[0, HELD, 'stop'], [T.clock, HELD, 'fast'], [T.next - 0.04, 90, 'stop']]), paused: 1 - seg(t, T.clock, T.clock + 0.3) });
        } },
    ],
  });
})();
