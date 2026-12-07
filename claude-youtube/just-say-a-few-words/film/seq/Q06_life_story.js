/* Q06 · MISTAKE THREE: THE LIFE STORY ("One minute 30." to "...not you.")
   THE CLOCK reaches 1:30 and its rim turns red. The MISTAKE 3 card stamps down. You at the mic, misty-eyed: "Let me take you back to the
   year 2009." (your mouth moves), and a sepia frame pops up beside you: 2009. "Why? Nobody asked.": the whole room, blank, in silence.
   The couple's polite smiles; the cake, with a face, unimpressed. The 2009 classroom in sepia: the teacher at the board, small you at a
   desk. Uncle taps his watch; a phone lights up a face at the next table. A waiter crosses with a tray and every head follows him, like a
   tennis crowd. "the rice is getting cold": your plate, alone at your empty seat, its steam thinning to one wisp while the guests' eyes
   slide to it; "not you": the camera pulls back to you at the mic, ignored. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('one minute 30'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    one: W('one minute'), thirty: W('30'), mistake: W('mistake 3'), three: W('3'), life: W('the life story'), story: W('story'), letMe: W('let me take'), year: W('the year'), y2009: W('2009'),
    why: W('why'), nobody: W('nobody'), couple: W('the couple did'), cake: W('the cake'), talking: W('you are now talking'), school: W('school'), teacher: W('teacher'),
    uncle: W('uncle checks'), watch: W('watch'), phone: W('someones phone'), lights: W('lights up'), waiter: W('a waiter'), tray: W('tray'), attention: W('attention'),
    saddest: W('and the saddest'), rice: W('rice is getting'), cold: W('cold'), everyone: W('everyone is watching'), watching: W('watching'), notYou: W('not you'), next: FILM.W('okay pause'),
  };
  const YOU_LINE = FILM.span('let me take', '2009', T.letMe);
  const OKAY = FILM.W('okay back');   // Q05's clock entrance: this shot carries on from it, so the clock does not swing in again
  const PLATE = FW.FACE.plate;
  const WATCH_TAP = { armR: { hand: 'open' } };   // the tapping hand flat, so a raised forefinger can never read as a rude gesture

  FILM.seq({
    id: 'Q06', title: 'Mistake three: the life story', chapter: 'Mistake three: the life story', from: T.one,
    sound(S) {
      S.cue('ding', T.thirty + 0.05, { x: FW.CLOCK.x, what: 'the clock reaches 1:30: its rim turns red' });
      S.cue('whoosh', T.mistake - 0.45, { x: FW.CLOCK.x, what: 'the clock rises away' });
      S.cue('stamp', T.three, { x: 960, what: 'the MISTAKE 3 card stamps down' });
      S.cue('pop', T.y2009, { x: 1380, what: 'a sepia frame pops up: 2009' });
      S.silence(T.why - 0.02, T.couple - 0.02);
      S.cue('tick', T.watch, { x: 1400, what: 'Uncle taps his watch' });
      S.cue('phone_buzz', T.lights, { x: 1600, what: 'a phone lights up a face at the next table' });
      S.cue('waiter', T.waiter + 0.2, { x: 700, what: 'a waiter crosses with a tray; every head follows him' });
      S.cue('rice_bubble', T.rice, { x: 960, what: 'your plate, its steam thinning' });
    },
    shots: [
      { at: T.one, name: '"One minute 30.": THE CLOCK reaches 1:30, its rim turning red', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: 2.0 }, you: { pose: 'hold_mic', expr: 'scared', sweat: 1, tremble: 1.5, look: [0.4, -0.2] }, who: { uncle: { expr: 'bored' } } });
          FW.clock(c, { t0: OKAY, out: T.mistake - 0.45, secs: FW.clockSecs(t, [[0, 90, 'stop'], [T.thirty, 90, 'run']]), red: seg(t, T.thirty, T.thirty + 0.3) });
        } },
      { at: T.mistake, name: '"Mistake 3. The life story.": the MISTAKE 3 card stamps down', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.three, { from: 2.3, amp: 12 });
          FW.softFront(c, 0.4, 14);
          if (st.on) { c.g.save(); c.g.globalAlpha = st.a; FW.card(c, 'mistakeCard', { n: 3, x: 960 + st.dx, y: 520 + st.dy + 8 * Math.sin(t * 1.6), scale: 1.0 * st.s, rot: -0.03, k: 1 }); c.g.restore(); }
          c.impact(T.three, 0.3, 10);
        } },
      { at: T.letMe, name: '"Let me take you back to the year 2009.": you at the mic, misty-eyed (your mouth moves); a sepia frame pops up: 2009', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: lerp(2.0, 2.1, seg(t, T.letMe, T.why)) }, you: { pose: 'mic_talk', talk: YOU_LINE, expr: 'serene', look: [0.3, -0.45], phase: t }, who: { uncle: { expr: 'bored' } } });
          c.screen(); FW.card(c, 'flashbackFrame', { x: 1390, y: 450, scale: 0.8, year: 2009, k: seg(t, T.y2009, T.y2009 + 0.35), time: t }); c.reset();
        } },
      { at: T.why, name: '"Why? Nobody asked.": the whole room, blank, in silence; you at the mic from behind', in: 'cut',
        draw(c) {
          const t = c.t;
          c.camera({ x: 960, y: 500, zoom: lerp(1.0, 1.12, seg(t, T.why, T.couple, 'inOutSine')) });
          FW.guests(c, { you: false, all: { expr: 'deadpan', look: [0, 0.08] }, who: { child: { expr: 'flat' } }, speaker: { pose: 'mic_talk', phase: t } });
        } },
      { at: T.couple, name: '"The couple did not ask, the cake did not ask.": the couple\'s strained polite smiles, you still talking at the mic; the camera slides to the cake, unimpressed', in: 'cut',
        draw(c) {
          const t = c.t, p = seg(t, T.cake - 0.25, T.cake + 0.35, 'inOutCubic');
          c.camera({ x: lerp(960, 470, p), y: lerp(400, 420, p), zoom: lerp(2.4, 2.7, p) });
          FW.front(c, { youAt: 'mic', you: { pose: 'mic_talk', talk: [T.couple - 0.5, T.talking + 1], expr: 'serene', look: [-0.2, -0.3], phase: t }, set: { cakeFace: 'unimpressed', cakeLook: [0.4, 0.1] },
            who: { bride: { expr: 'tight_smile', look: [0.45, 0.05] }, groom: { expr: 'tight_smile', look: [0.5, 0.05] } } });
        } },
      { at: T.talking, name: '"You are now talking about your primary school teacher.": the 2009 classroom in sepia, the teacher at the board, small you at a desk', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          c.camera({ x: 960, y: 560, zoom: lerp(1.0, 1.08, seg(t, T.talking, T.uncle)) });
          const r = FW.school(c, {}); const A = (r && r.anchorsSet) || {};
          const Tc = A.teacher || { x: 700, y: 975, s: 1 }, D = A.desk1 || A.desk2, ks = D ? D.s * 0.88 : 1;   // the back desk: small you sits clear of the frame's edge, legs behind the near desk
          FW.fig(c, 'teacher', { x: Tc.x, y: Tc.y, s: Tc.s, face: 1, pose: 'whiteboard', expr: 'happy', phase: t });
          if (D) FW.you(c, { x: D.x, y: D.y + 224 * ks, s: ks, face: -1, age: 'kid', seated: 'side', seatAt: { x: D.x, y: D.y }, expr: 'happy', look: [-0.4, -0.2], nod: 0.15 * Math.sin(t * 2.2) });
          c.setFront('school', { view: 'class', sepia: true });
          FW.sepia(c, 1);
        } },
      { at: T.uncle, name: '"Uncle checks his watch, someone\'s phone lights up.": Uncle taps his watch; a phone lights up a face at the next table', in: FW.WIPE,
        draw(c) {
          const t = c.t, glow = seg(t, T.lights - 0.1, T.lights + 0.2), p = seg(t, T.phone - 0.2, T.phone + 0.5, 'inOutCubic');
          c.camera({ x: lerp(1380, 1560, p), y: lerp(500, 470, p), zoom: lerp(2.0, 2.3, p) });
          FW.guests(c, { you: false, all: { expr: 'tired', look: [0, 0.08] }, who: { uncle: { pose: 'check_watch', expr: 'flat', look: [-0.15, 0.9], override: WATCH_TAP }, cousin: { pose: 'hold_phone', expr: glow > 0 ? 'happy' : 'flat', look: [0, 0.4], phoneGlow: glow } } });
          if (glow > 0) { const M = FW.an(c, 'midRB', 'guests'); const g = c.g; g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(M.x, M.y - 300 * M.s, 10, M.x, M.y - 300 * M.s, 170 * M.s * 2);
            gr.addColorStop(0, `rgba(150,210,255,${0.55 * glow})`); gr.addColorStop(1, 'rgba(150,210,255,0)'); g.fillStyle = gr; g.fillRect(M.x - 400, M.y - 700, 800, 800); g.restore(); }
        } },
      { at: T.waiter, name: '"A waiter walks past with a tray and gets more attention than you.": every head follows the waiter, like a tennis crowd', in: 'cut',
        draw(c) {
          const t = c.t, u = seg(t, T.waiter, T.saddest - 0.1), L = FW.HALL.guests.waiterL, R = FW.HALL.guests.waiterR, wx = lerp(L.x, R.x, u), WH = [wx, L.y - 380 * L.s];
          c.camera({ x: 960, y: 540, zoom: 1.0 });
          FW.guests(c, { you: false, waiter: { u }, lookAt: WH, all: { expr: 'delighted' }, who: { child: { expr: 'stare' } }, speaker: { pose: 'mic_talk', phase: t } });
        } },
      { at: T.saddest, name: '"the rice is getting cold and everyone is watching the rice, not you.": your plate at your empty seat, its steam thinning; every eye on it; then the camera pulls back to you at the mic', in: FW.WIPE,
        draw(c) {
          const t = c.t, back = seg(t, T.notYou - 0.15, T.notYou + 0.55, 'inOutCubic'), eyes = t > T.everyone + 0.1;
          c.camera({ x: lerp(950, 960, back), y: lerp(450, 540, back), zoom: lerp(lerp(2.9, 3.3, seg(t, T.saddest, T.notYou)), 1.0, back) });
          FW.guests(c, { you: false, lookAt: eyes ? PLATE : null, all: { expr: eyes ? 'surprised' : 'tired' }, who: { child: { expr: eyes ? 'stare' : 'flat' } }, speaker: back > 0 ? { pose: 'hold_mic', tremble: 0.6 } : null });
        } },
    ],
  });
})();
