/* Q08 · HOW IT SOUNDS ("Let me show you how it sounds." to "...because you ended early.")
   The demo. You at the mic, calm, in a spotlight; "Good evening." (your mouth moves through the whole speech, 'Good evening' to 'enjoy the
   rice', whenever you are on screen, and in a small framed inset over the flashbacks). The kitchen: your phone drops into the sink, a
   splash; you, aghast. A basket shaped like a phone, full of app-icon eggs. The bride and groom laugh and lean together. You raise a glass;
   the guests laugh, and your rice steams at your empty seat. A word counter (48 WORDS) and a stopwatch at 0:20. The room claps, and an
   EARLY badge stamps on. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('let me show you'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    letMe: W('let me show you'), show: W('show'), good: W('good evening'), last: W('last week'), phone: W('phone'), water: W('water'), thought: W('and i thought'), over: W('over'),
    turned: W('it turned out'), everything: W('everything'), place: W('one place'), so: W('so to the couple'), couple: W('couple'), build: W('build'), backup: W('backup'),
    congrats: W('congratulations'), please: W('please'), enjoy: W('enjoy'), rice: W('rice'), that: W('that is under'), fifty: W('50'), about: W('about 20'), twenty: W('20'),
    clap: W('and they will clap'), clapW: W('clap'), early: W('early'), next: FILM.W('back to the wedding'),
  };
  const SPEECH = FILM.span('good evening', 'rice', T.good);
  const talking = t => ({ talk: SPEECH });
  // the inset over the flashbacks: you at the mic, talking (top left)
  const inset = (c, k) => FW.panel(c, [90, 80, 520, 293], { x: 960, y: 400, zoom: 2.4 }, k, () => { FW.front(c, { youAt: 'mic', you: { pose: 'mic_talk', talk: SPEECH, expr: 'warm', phase: c.t } }); }, { rot: -0.02 });

  FILM.seq({
    id: 'Q08', title: 'How it sounds', chapter: 'How it sounds', from: T.letMe,
    sound(S) {
      S.cue('spotlight', T.show, { x: 960, what: 'the spotlight on you at the mic' });
      S.cue('splash', T.water, { x: 930, what: 'the phone drops into the sink' });
      S.cue('pop', T.everything, { x: 1350, what: 'the basket of app-icon eggs' });
      S.cue('crowd_laugh', T.backup, { x: 960, what: 'the bride and groom laugh and lean together' });
      S.cue('clink', T.congrats + 0.3, { x: 1000, what: 'you raise a glass' });
      S.cue('crowd_laugh', T.rice + 0.1, { x: 960, what: 'the guests laugh; your rice steams' });
      S.cue('pop', T.fifty, { x: 640, what: 'a word counter: 48 WORDS' });
      S.cue('ding', T.twenty, { x: 1320, what: 'a stopwatch at 0:20' });
      S.cue('clap_crowd', T.clapW, { x: 960, what: 'the room claps' });
      S.cue('stamp', T.early, { x: 640, what: 'the EARLY badge' });
    },
    shots: [
      { at: T.letMe, name: '"Let me show you how it sounds.": back at the mic, calm, and a spotlight comes on', in: FW.WIPE,
        draw(c) {
          const t = c.t, sp = seg(t, T.show, T.show + 0.4);
          FW.atMic(c, { cam: { x: 960, y: 470, zoom: lerp(1.6, 1.8, seg(t, T.letMe, T.good)) }, you: { pose: 'hold_mic', micStand: true, expr: 'calm', phase: t, look: [0, 0.05] } });
          FW.spot(c, 960, 690, sp, { dark: 0.35, w0: 60, w1: 190, top: 60 });
        } },
      { at: T.good, name: '"Good evening.": you speak, steady, into the mic', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 960, y: 420, zoom: lerp(2.4, 2.55, seg(t, T.good, T.last)) }, you: Object.assign({ pose: 'hold_mic', expr: 'warm', look: [0, 0.05] }, talking(t)) });
          FW.spot(c, 960, 690, 1, { dark: 0.3, w0: 60, w1: 190, top: 60 });
        } },
      { at: T.last, name: '"Last week my phone fell into water and I thought my life was over.": the kitchen: your phone drops into the sink, a splash; you, aghast', in: FW.WIPE,
        draw(c) {
          const t = c.t, sp = clamp((t - (T.water - 0.48)) / 1.5, 0, 1), aghast = t > T.thought - 0.1;
          c.camera({ x: 960, y: 560, zoom: lerp(1.0, 1.08, seg(t, T.last, T.turned)) });
          const r = FW.kitchen(c, {}); const A = (r && r.anchorsSet) || {}, Y = A.you || { x: 1040, y: 1000, s: 1, facing: -1 };
          FW.you(c, { x: Y.x, y: Y.y, s: Y.s, face: -1, pose: aghast ? 'hand_mouth' : sp > 0.05 ? 'shrug' : 'hold_phone', hold: sp > 0.02 ? null : undefined, expr: aghast ? 'aghast' : sp > 0.2 ? 'surprised' : 'happy', look: [-0.3, 0.4], tremble: aghast ? 1.5 : 0, phase: t });
          c.setFront('kitchen', { sink: true, splash: sp, phone: sp > 0, time: t });
          inset(c, 1);
        } },
      { at: T.turned, name: '"It turned out the real problem was that I had everything in one place.": you at the mic; a basket shaped like a phone, full of app-icon eggs', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1240, y: 450, zoom: 2.0 }, you: Object.assign({ pose: 'mic_talk', expr: 'warm', phase: t, look: [0.3, 0] }, talking(t)) });
          c.screen(); FW.card(c, 'basketPhone', { x: 1380, y: 560, scale: 0.85, k: seg(t, T.everything, T.everything + 0.35), time: t }); c.reset();
        } },
      { at: T.so, name: '"So to the couple, build a marriage with more than one backup.": you at the mic; behind you the bride and groom laugh and lean together', in: 'cut',
        draw(c) {
          const t = c.t, lean = seg(t, T.build, T.backup);
          c.camera({ x: 960, y: 430, zoom: lerp(1.9, 2.05, seg(t, T.so, T.congrats)) });
          FW.front(c, { youAt: 'mic', you: Object.assign({ pose: 'mic_talk', expr: 'happy', phase: t, look: [0, 0.05] }, talking(t)),
            who: { bride: { pose: t > T.backup - 0.2 ? 'laugh' : 'sit', expr: t > T.backup - 0.2 ? 'delighted' : 'happy', look: [0.5, 0], dx: 14 * lean }, groom: { pose: t > T.backup - 0.2 ? 'laugh' : 'sit', expr: t > T.backup - 0.2 ? 'delighted' : 'happy', look: [-0.5, 0], dx: -14 * lean } } });
        } },
      { at: T.congrats, name: '"Congratulations, and please, enjoy the rice.": you raise a glass at the mic', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 960, y: 433, zoom: 2.1 }, you: Object.assign({ pose: 'raise_glass', expr: 'proud', phase: t, look: [0.1, -0.1] }, talking(t)) });
          FW.spot(c, 960, 690, 1, { dark: 0.2, w0: 60, w1: 190, top: 60 });
        } },
      { at: T.rice, name: '"rice.": the guests laugh, glasses up; your rice steams at your empty seat', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 960, y: 480, zoom: lerp(1.7, 1.85, seg(t, T.rice, T.that)) }, you: false, plate: { steam: 1 }, all: { pose: 'laugh', expr: 'delighted' }, who: { uncle: { pose: 'raise_glass', expr: 'delighted' }, child: { pose: 'clap', expr: 'delighted' } } });
        } },
      { at: T.that, name: '"That is under 50 words, about 20 seconds": a word counter, 48 WORDS, and a stopwatch at 0:20', in: FW.WIPE,
        draw(c) {
          const t = c.t, n = Math.round(lerp(0, 48, seg(t, T.fifty - 0.2, T.fifty + 0.4, 'outCubic')));
          FW.softFront(c, 0.4, 14);
          FW.card(c, 'wordCounter', { x: 640, y: 500 + 6 * Math.sin(t * 1.5), scale: 0.95, n: FW.has('wordCounter') ? 48 : n, count: n / 48, k: seg(t, T.fifty - 0.25, T.fifty + 0.1), time: t });
          FW.card(c, 'stopwatch', { x: 1320, y: 520 + 6 * Math.sin(t * 1.3 + 1), scale: 0.9, secs: Math.min(20, lerp(0, 20, seg(t, T.twenty - 0.3, T.twenty + 0.3))), k: seg(t, T.about - 0.1, T.about + 0.25) });
        } },
      { at: T.clap, name: '"and they will clap because you ended early.": the room claps; an EARLY badge stamps on', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.early, { from: 2.2, amp: 10 });
          c.camera({ x: 900, y: 540, zoom: 1.15 });
          FW.guests(c, { you: false, all: { pose: t > T.clapW ? 'clap' : 'sit', expr: 'delighted' }, speaker: { pose: 'wave', expr: 'happy', phase: t } });
          if (st.on) { c.screen(); c.g.save(); c.g.globalAlpha = st.a; FW.card(c, 'earlyBadge', { x: 640 + st.dx, y: 330 + st.dy, scale: 0.85 * st.s, k: 1, time: t }); c.g.restore(); c.reset(); }
        } },
    ],
  });
})();
