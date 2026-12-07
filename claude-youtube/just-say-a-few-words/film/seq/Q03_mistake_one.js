/* Q03 · MISTAKE ONE: COPYING ("Mistake 1." to "...they are mouthing it with you.")
   The red MISTAKE 1 card stamps down over the softened hall. A photocopier spits out identical speeches onto a growing stack. You at the
   mic: "The previous speaker said everything I wanted to say." (your mouth moves). The four earlier speakers in a row, each under the
   same speech bubble, ticked one, two, three, four. "You are the fifth": a #5 tag swings onto you. The guests mouth along in unison,
   bored, a karaoke bar lighting up under them, while you speak at the mic, seen from behind. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('mistake 1'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    mistake: W('mistake 1'), one: W('1'), copying: W('copying'), previous: W('the previous speaker'), say: W('to say'), wow: W('wow'), four: W('four speakers'),
    speakers: W('speakers', { after: W('four') }), already: W('already'), said: W('said that'), tonight: W('tonight'), fifthAt: W('you are the fifth'), fifth: W('fifth'),
    crowd: W('the crowd has heard'), times: W('times'), mouthing: W('mouthing'), withYou: W('with you'), next: FILM.W('mistake 2'),
  };
  const YOU_LINE = FILM.span('the previous speaker', 'say', T.previous);
  const TICKS = [T.four, T.speakers, T.already, T.said];
  const FOUR = [['friend', 405], ['aunt', 775], ['cousin', 1145], ['mum', 1515]];   // under the kit row's bubbles (gap 430 at scale 0.86)

  FILM.seq({
    id: 'Q03', title: 'Mistake one: copying', chapter: 'Mistakes one and two', from: T.mistake,
    sound(S) {
      S.cue('stamp', T.one, { x: 960, what: 'the MISTAKE 1 card stamps down' });
      S.cue('photocopier', T.copying, { x: 1130, what: 'a photocopier spitting out identical speeches' });
      TICKS.forEach((tt, i) => S.cue('tick', tt + 0.05, { x: FOUR[i][1], what: 'speaker ' + (i + 1) + ' of 4 ticked' }));
      S.cue('pop', T.fifth, { x: 1250, what: 'the #5 tag swings onto you' });
      S.cue('karaoke', T.mouthing, { x: 960, what: 'the crowd mouths along, the karaoke bar lights up' });
    },
    shots: [
      { at: T.mistake, name: '"Mistake 1.": the red MISTAKE 1 card stamps down over the softened hall', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.one, { from: 2.3, amp: 12 });
          FW.softFront(c, 0.4, 14);
          if (st.on) { c.g.save(); c.g.globalAlpha = st.a; FW.card(c, 'mistakeCard', { n: 1, x: 960 + st.dx, y: 520 + st.dy + 8 * Math.sin(t * 1.6), scale: 1.0 * st.s, rot: -0.04, k: 1 }); c.g.restore(); }
          c.impact(T.one, 0.3, 10);
        } },
      { at: T.copying, name: '"Copying the person before you.": a photocopier spits out identical speeches onto a growing stack; you, small beside it, scratch your head', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'cream');
          FW.card(c, 'photocopier', { x: 1150, y: 540, scale: 1.22, k: 1, copies: Math.max(0, (t - T.copying - 0.2) * 2.4), time: t });
          FW.you(c, { x: 245, y: 1010, s: 0.62, face: 1, pose: t > T.copying + 0.9 ? 'head_scratch' : 'point', expr: 'sheepish', look: [0.6, -0.1], turn: 0.2, phase: t });
        } },
      { at: T.previous, name: '"The previous speaker said everything I wanted to say.": you at the mic (your mouth moves)', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1150, y: 440, zoom: lerp(2.3, 2.5, seg(t, T.previous, T.wow)) }, you: { pose: 'mic_talk', talk: YOU_LINE, expr: 'sheepish', sweat: 0.5, look: [0.1, 0.05] } });
        } },
      { at: T.wow, name: '"Wow, four speakers have already said that tonight.": the four earlier speakers in a row under the same speech bubble, ticked one by one', in: FW.WIPE,
        draw(c) {
          const t = c.t, tk = TICKS.reduce((a, tt) => a + seg(t, tt, tt + 0.25), 0);
          FW.softFront(c, 0.45, 14);
          FOUR.forEach(([role, x], i) => FW.fig(c, role, { x, y: 1010, s: 0.6, face: i < 2 ? 1 : -1, pose: 'hold_mic', expr: 'happy', phase: t + i, nod: 0.12 * Math.sin(t * 2.4 + i * 1.3) }));
          FW.card(c, 'speechBubbleRow', { x: 960, y: 300, scale: 0.86, ticked: tk, k: seg(t, T.wow, T.wow + 0.35), time: t });
        } },
      { at: T.fifthAt, name: '"You are the fifth.": a #5 tag swings onto you at the mic', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1100, y: 462, zoom: 2.2 }, you: { pose: 'hold_mic', expr: 'sheepish', sweat: 0.6, look: [0.3, 0] } });
          if (t > T.fifth) { c.screen(); FW.card(c, 'numberTag', { n: 5, x: 1250, y: 610 + FILM.slide(t, T.fifth, -500, 0.45), scale: 0.9, k: 1, time: t }); c.reset(); }
        } },
      { at: T.crowd, name: '"The crowd has heard it so many times, they are mouthing it with you.": the guests mouth along in unison under a karaoke bar; you at the mic from behind', in: 'cut',
        draw(c) {
          const t = c.t, m = 0.15 + 0.55 * Math.abs(Math.sin(t * 7.5)), along = t > T.crowd + 0.6;
          c.camera({ x: 960, y: 520, zoom: lerp(1.0, 1.1, seg(t, T.crowd, T.next)) });
          FW.guests(c, { you: false, all: { expr: along ? 'flat' : 'deadpan', mouth: along ? m : 0, look: [0, 0.05] }, who: { child: { expr: 'flat', mouth: along ? m : 0 } }, speaker: { pose: 'hold_mic' } });
          c.screen(); FW.card(c, 'lyricBar', { x: 900, y: 930, scale: 0.84, k: seg(t, T.crowd + 0.3, T.crowd + 0.7), sung: seg(t, T.mouthing - 0.3, T.next - 0.3), time: t }); c.reset();
        } },
    ],
  });
})();
