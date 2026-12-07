/* Q09 · BACK TO THE WEDDING ("Back to the wedding, zero seconds." to "but you were great.")
   You at the mic, steady; THE CLOCK swings in, still paused at 1:00, un-pauses and whirrs down to 0:00, and its bell rings. You say your
   three steps: one, two, three on your fingers. The room laughs. Uncle cheers, both fists up. The child, now waving. You walk back down
   the aisle, a heart thumping in your chest, and sit. One bite: the rice is cold, no steam, a frost sparkle; you chew. "but you were
   great": you smile, and across the hall the bride gives you a thumbs-up. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('back to the wedding'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    back: W('back to the wedding'), zero: W('zero seconds'), seconds: W('seconds'), youSay: W('you say your'), three: W('three steps'), steps: W('steps'), room: W('the room laughs'),
    laughs: W('laughs'), someone: W('someone cheers'), cheers: W('cheers'), child: W('a child waves'), waves: W('waves'), walk: W('you walk back'), heart: W('heart pounding'),
    sit: W('and sit'), sitW: W('sit'), take: W('you take one'), bite: W('bite'), rice: W('the rice is cold'), cold: W('cold'), but: W('but you were'), great: W('great'), next: FILM.W('now tell me'),
  };
  const FACE = FW.FACE.table;
  // review 1: 0:00 lands on "zero" and stays on screen 1.6 s (the first shot runs on past "You say"); the count starts on the cut
  const COUNT_AT = T.youSay + 0.2;
  const GEST = [COUNT_AT + 0.05, T.three, T.steps + 0.2];

  FILM.seq({
    id: 'Q09', title: 'Back to the wedding', chapter: 'Back to the wedding', from: T.back,
    sound(S) {
      FW.clockCues(S, { t0: T.back, run: [[T.back + 0.45, T.zero]], what: 'paused at 1:00, then whirring down to 0:00 on "zero"' });
      S.cue('pause_click', T.back + 0.45, { x: FW.CLOCK.x, what: 'the clock un-pauses' });
      S.cue('bell', T.zero + 0.05, { x: FW.CLOCK.x, what: '0:00 lands on "zero": the clock\'s soft bell (it rings on screen until the cut)' });
      S.cue('crowd_laugh', T.laughs, { x: 960, what: 'the room laughs' });
      S.cue('cheer', T.cheers, { x: 1390, what: 'Uncle cheers' });
      S.cue('tiny_hello', T.waves, { x: 600, what: 'the child waves' });
      S.cue('heartbeat', T.heart, { x: 500, what: 'you walk back, a heart thumping in your chest' });
      S.cue('chair_scrape', T.sitW + 0.2, { x: 960, what: 'you sit' });
      S.silence(T.rice - 0.08, T.but + 0.14);
      S.cue('sparkle', T.cold + 0.05, { x: 950, what: 'no steam: a burst of frost on the rice; you shiver' });
      S.cue('ding', T.great + 0.15, { x: 860, what: 'the bride\'s thumbs-up' });
    },
    shots: [
      { at: T.back, name: '"Back to the wedding, zero seconds.": you at the mic, steady; THE CLOCK un-pauses, whirrs down to 0:00 and its bell rings', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          // (the two seats at the frame's right edge, Uncle's and Mum's, are left empty here: the clock's bell rays would cross their faces)
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: 2.0 }, seats: { nearRB: false, frontRB: false }, you: { pose: 'hold_mic', micStand: true, expr: 'calm', look: [0.4, -0.2], phase: t } });
          FW.clock(c, { t0: T.back, secs: FW.clockSecs(t, [[0, 60, 'stop'], [T.back + 0.45, 60, 'fast'], [T.zero, 0, 'stop']]), red: 1,
            paused: 1 - seg(t, T.back + 0.45, T.back + 0.75), done: seg(t, T.zero, T.zero + 0.2), ring: 1 });
        } },
      { at: COUNT_AT, name: '"You say your three steps.": you at the mic, steady: one, two, three on your fingers', in: 'cut',
        draw(c) {
          const t = c.t, n = GEST.reduce((a, g) => a + (t >= g ? 1 : 0), 0);
          // the mic stays in the far hand (mic_talk, its stand under it) while the near hand counts: one, two, three
          const COUNT = { armR: { ik: null, bend: null, a: 2.05, e: 0.85, hand: ['one', 'peace', 'three'][Math.max(1, n) - 1], flip: 1, hrot: -0.1, hs: 1.08 } };
          FW.atMic(c, { cam: { x: 1130, y: 433, zoom: 2.1 }, you: n ? { pose: 'mic_talk', override: COUNT, micStand: true, expr: 'warm', look: [0, 0.05], nod: FILM.nod(t, GEST) * 0.3, phase: t } : { pose: 'hold_mic', micStand: true, expr: 'calm' } });
        } },
      { at: T.room, name: '"The room laughs.": the whole room laughs; you at the mic from behind', in: 'cut',
        draw(c) {
          const t = c.t;
          c.camera({ x: 960, y: 520, zoom: lerp(1.0, 1.08, seg(t, T.room, T.someone)) });
          FW.guests(c, { you: false, all: { pose: 'laugh', expr: 'delighted' }, who: { child: { expr: 'happy' } }, speaker: { pose: 'hold_mic', expr: 'happy' } });
        } },
      { at: T.someone, name: '"Someone cheers.": Uncle cheers, both fists up', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 1390, y: 470, zoom: lerp(2.0, 2.15, seg(t, T.someone, T.child)) }, you: false, all: { pose: 'laugh', expr: 'delighted' }, who: { uncle: { pose: t > T.cheers - 0.1 ? 'cheer' : 'laugh', expr: 'delighted' } } });
        } },
      { at: T.child, name: '"A child waves at you.": the child, now waving', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 560, y: 470, zoom: lerp(2.5, 2.7, seg(t, T.child, T.walk)) }, you: false, all: { pose: 'laugh', expr: 'happy' }, who: { child: { pose: t > T.waves - 0.2 ? 'wave' : 'sit', expr: 'happy', phase: t * 1.6, look: [0.35, -0.05] } } });
        } },
      { at: T.walk, name: '"You walk back, heart pounding,": you walk back down the aisle, a heart thumping in your chest', in: FW.WIPE,
        draw(c) {
          const t = c.t, u = 1 - seg(t, T.walk, T.sit + 0.2, 'inOutSine');
          c.camera({ x: 700, y: 560, zoom: 1.4 });
          // the kit's heart (any pose takes heart 0..1 and bpm): it thumps in your chest as you walk
          FW.front(c, { youAt: 'aisle', u, you: { face: -1, expr: 'relieved', walk: t * 1.6, heart: seg(t, T.heart - 0.1, T.heart + 0.15), bpm: 150 }, all: { pose: 'clap', expr: 'delighted' } });
        } },
      { at: T.sit, name: '"and sit. You take one bite. The rice is cold.": you sit at your table; one bite; the camera pushes in on the plate; on "cold" a burst of frost and you shiver', in: 'cut',
        draw(c) {
          const t = c.t, rise = 1 - seg(t, T.sitW, T.sitW + 0.45, 'inOutSine'), bite = seg(t, T.take, T.bite + 0.1, 'inOutSine') * (1 - seg(t, T.bite + 0.45, T.bite + 0.9, 'inOutSine'));
          const chew = t > T.bite + 0.45 ? 0.1 + 0.12 * Math.abs(Math.sin(t * 9)) : 0, push = seg(t, T.rice - 0.2, T.rice + 0.6, 'inOutCubic'), bump = seg(t, T.cold - 0.05, T.cold + 0.3, 'outCubic');
          // review 1: push in on the plate (your face over it), and on "cold" the kit's frost burst and a shiver (shiver marks, 'brr')
          const burst = seg(t, T.cold, T.cold + 0.45, 'outBack'), shiver = seg(t, T.cold, T.cold + 0.15) * (1 - 0.6 * seg(t, T.cold + 1.2, T.but));
          FW.atTable(c, { cam: { x: lerp(960, 951, push), y: lerp(470, 425, push), zoom: lerp(2.2, 3.5, push) + 0.25 * bump }, plate: { frost: burst, burst },
            all: { expr: 'happy' }, lookAt: FACE, you: rise > 0.02 ? { rise, expr: 'relieved' } : { pose: 'sit_eat', bite, mouth: chew, shiver, t, tremble: 2.5 * shiver, expr: t > T.cold ? 'brr' : 'calm_closed' } });
          if (shiver > 0) c.impact(T.cold, 0.25, 6);
        } },
      { at: T.but, name: '"but you were": you smile, chewing', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 951, y: 425, zoom: lerp(3.6, 3.7, seg(t, T.but, T.great)) }, plate: { frost: 1, burst: 1 }, all: { expr: 'happy' }, lookAt: FACE, you: { pose: 'sit', expr: 'proud', look: [0, 0], mouth: 0.08 + 0.08 * Math.abs(Math.sin(t * 8)) } });
        } },
      { at: T.great, name: '"great.": across the hall, the bride gives you a thumbs-up', in: 'cut',
        draw(c) {
          const t = c.t;
          c.camera({ x: 870, y: 390, zoom: lerp(2.6, 2.75, seg(t, T.great, T.next)) });
          FW.front(c, { youAt: false, who: { bride: { pose: t > T.great + 0.15 ? 'thumbs_up' : 'sit', expr: 'delighted', look: [-0.3, 0.2] }, groom: { expr: 'happy', look: [-0.3, 0.2] } } });
        } },
    ],
  });
})();
