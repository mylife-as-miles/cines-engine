/* Q07 · THE RESCUE PLAN ("Okay, pause the clock." to "That is the whole secret.")
   The frame freezes and drains; THE CLOCK swings in and a pause badge slams on at 1:00: PAUSED. The life ring drops in and you open
   your arms. Three step cards, and a 90 s timer. Step one: a tiny book, then a timer at 0:10. A week calendar with a day ringed. A split
   screen: a room leaning in to a story, a room yawning through a speech. Step two, and a lightbulb over your head. Ten bullet points
   collapse into one, and a big 1 stamps down. Step three: two name tags, and you sit down on a gold chair. The applause meter swings up to
   MAX over the clapping room, and you sit down at your table. A small gold key: the whole secret. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('okay pause'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    okay: W('okay pause'), pause: W('pause'), here: W('here is the rescue'), rescue: W('rescue plan'), three: W('three steps'), steps: W('steps'), ninety: W('90 seconds'),
    step1: W('step one'), tiny: W('tiny'), ten: W('10 seconds'), something: W('something real'), week: W('this week'), weekW: W('week'), stories: W('stories hold'), better: W('better than'),
    speeches: W('speeches'), step2: W('step two'), onePoint: W('one point'), what: W('what did'), teach: W('teach'), say: W('say it in'), not: W('not 10'), one: W('one', { after: W('not 10') }),
    step3: W('step three'), thank: W('thank them'), name: W('name'), sit: W('sit down'), end: W('end before'), crowd: W('crowd'), endW: W('end', { after: W('wants you') }),
    that: W('that is the whole'), secret: W('secret'), next: FILM.W('let me show you'),
  };
  const STEP = { 1: 'STORY', 2: 'ONE POINT', 3: 'THANKS' };
  const step = (c, n, o) => FW.card(c, 'stepCard', Object.assign({ n, title: STEP[n], time: c.t }, o));

  FILM.seq({
    id: 'Q07', title: 'The rescue plan', chapter: 'The rescue plan', from: T.okay,
    sound(S) {
      FW.clockCues(S, { t0: T.okay, run: [[T.okay + 0.1, T.pause]], pause: T.pause, what: 'paused at 1:00' });
      S.silence(T.okay + 0.1, T.here - 0.02);
      S.cue('ding', T.rescue + 0.2, { x: 1240, what: 'the life ring drops in' });
      S.cue('pop', T.steps, { x: 800, what: 'three step cards' });
      S.cue('ding', T.ninety, { x: 1640, what: 'the 90 s timer' });
      S.cue('pop', T.tiny, { x: 1180, what: 'a tiny book' });
      S.cue('ding', T.ten, { x: 1520, what: 'the timer: 0:10' });
      S.cue('marker_squeak', T.weekW, { x: 1250, what: 'a day ringed on the week calendar' });
      S.cue('whoosh', T.stories, { x: 500, what: 'the split screen: a room leaning in' });
      S.cue('yawn', T.speeches, { x: 1400, what: 'a room yawning through a speech' });
      S.cue('pop', T.step2, { x: 560, what: 'step card 2' });
      S.cue('bulb', T.teach, { x: 1350, what: 'a lightbulb over your head' });
      S.cue('whoosh', T.not, { x: 960, what: 'ten bullet points collapse into one' });
      S.cue('stamp', T.one, { x: 1380, what: 'a big 1' });
      S.cue('pop', T.step3, { x: 480, what: 'step card 3' });
      S.cue('pop', T.thank, { x: 960, what: 'two name tags' });
      S.cue('chair_scrape', T.sit + 0.1, { x: 960, what: 'you sit down on a gold chair' });
      S.cue('clap_crowd', T.end + 0.3, { x: 960, what: 'the applause meter climbs over the clapping room' });
      S.cue('ding', T.crowd, { x: 1450, what: 'the meter hits MAX' });
      S.cue('chair_scrape', T.endW, { x: 960, what: 'you sit down at your table' });
      S.cue('ding', T.secret, { x: 1150, what: 'a small gold key' });
    },
    shots: [
      { at: T.okay, name: '"Okay, pause the clock.": the frame freezes and drains; THE CLOCK swings in, PAUSED at 1:00', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.freeze(c, 'q07', T.okay - 0.06, seg(t, T.pause, T.pause + 0.25));
          FW.clock(c, { t0: T.okay, secs: FW.clockSecs(t, [[0, 60.7, 'stop'], [T.okay, 60.7, 'run'], [T.pause, 60, 'stop']]), red: 1, paused: seg(t, T.pause, T.pause + 0.3) });
        } },
      { at: T.here, name: '"Here is the rescue plan.": the life ring drops in; you open your arms', in: FW.WIPE,
        draw(c) {
          const t = c.t, drop = FILM.slide(t, T.rescue, -760, 0.5, 'outBack');
          YC.ground(c, 'sky');
          FW.card(c, 'lifeRing', { x: 1240, y: 480 + drop + 10 * Math.sin(t * 1.5), scale: 0.95, k: t >= T.rescue ? 1 : 0, time: t });
          FW.you(c, { x: 470, y: 1000, s: 0.9, face: 1, pose: t > T.rescue + 0.3 ? 'arms_wide' : 'stand', expr: t > T.rescue + 0.3 ? 'delighted' : 'hopeful', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
      { at: T.three, name: '"Three steps under 90 seconds.": three step cards, and a 90 s timer', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'cream');
          for (let n = 1; n <= 3; n++) step(c, n, { x: 300 + (n - 1) * 450, y: 535 + 6 * Math.sin(t * 1.6 + n), scale: 0.55, rot: (n - 2) * 0.03, k: seg(t, T.steps - 0.1 + (n - 1) * 0.12, T.steps + 0.25 + (n - 1) * 0.12) });
          FW.card(c, 'timer', { x: 1650, y: 545, scale: 0.42, secs: 90, total: 90, k: seg(t, T.ninety - 0.1, T.ninety + 0.25), time: t });
        } },
      { at: T.step1, name: '"Step one, a tiny story. 10 seconds.": step card 1; a tiny book; a timer at 0:10', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'peach');
          step(c, 1, { x: 520, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.95, k: seg(t, T.step1, T.step1 + 0.35) });
          if (t > T.tiny) { const p = FILM.pop(t, T.tiny); c.g.save(); c.g.globalAlpha = p.a; FW.prop(c.g, 'book', 1130, 600 - 6 * Math.sin(t * 2), 2.4 * p.s, { t, time: t }); c.g.restore(); }
          FW.card(c, 'timer', { x: 1530, y: 480, scale: 0.55, secs: Math.max(0, 10 - Math.max(0, t - T.ten - 0.4)), total: 10, k: seg(t, T.ten - 0.1, T.ten + 0.25), time: t });
        } },
      { at: T.something, name: '"Something real that happened to you this week.": you, thinking back; a week calendar with a day ringed', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'mint');
          FW.card(c, 'weekCalendar', { x: 1260, y: 520, scale: 0.95, k: seg(t, T.something, T.something + 0.35), mark: 'WED', circle: seg(t, T.weekW, T.weekW + 0.5), time: t });
          FW.you(c, { x: 470, y: 1000, s: 0.9, face: 1, pose: t > T.weekW ? 'point' : 'think', expr: t > T.weekW ? 'happy' : 'puzzled', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
      { at: T.stories, name: '"Stories hold a room better than speeches.": a split screen: a room leaning in to a story, a room yawning through a speech', in: FW.WIPE,
        draw(c) {
          const t = c.t, cam = { x: 960, y: 560, zoom: 1.15 };
          YC.ground(c, 'sand');
          FW.panel(c, [70, 110, 870, 640], cam, seg(t, T.stories, T.stories + 0.35), () => {
            FW.guests(c, { you: false, all: { pose: 'lean_forward', expr: 'rapt', look: [0, 0.2] }, who: { child: { pose: 'lean_forward', expr: 'rapt' } }, speaker: { pose: 'explain', phase: t } }); }, { rot: -0.015 });
          FW.panel(c, [980, 110, 870, 640], cam, seg(t, T.better, T.better + 0.35), () => {
            FW.guests(c, { you: false, all: (role, a, i) => (i % 3 === 0 ? { pose: 'check_watch', expr: 'tired', override: { armR: { hand: 'open' } } } : { pose: 'yawn', expr: 'tired', look: [0, 0.1] }), who: { child: { expr: 'asleep' } }, speaker: { pose: 'hold_mic' } }); }, { rot: 0.015 });
          c.screen();
          if (t > T.stories + 0.4) { const p = FILM.pop(t, T.stories + 0.4); FW.prop(c.g, 'book', 505, 900, 1.8 * p.s, { t, time: t }); }
          if (t > T.speeches) { const p = FILM.pop(t, T.speeches); FW.prop(c.g, 'scribbles', 1415, 900, 1.6 * p.s, { t, time: t }); }
          c.reset();
        } },
      { at: T.step2, name: '"Step two, one point. What did that story teach you?": step card 2; you think, and a lightbulb lights over your head', in: FW.WIPE,
        draw(c) {
          const t = c.t, lit = seg(t, T.teach, T.teach + 0.2);
          YC.ground(c, 'peach');
          step(c, 2, { x: 520, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.95, k: seg(t, T.step2, T.step2 + 0.35) });
          const f = FW.you(c, { x: 1360, y: 1000, s: 0.9, face: -1, pose: t > T.teach + 0.2 ? 'point' : t > T.what ? 'think' : 'stand', expr: t > T.teach + 0.2 ? 'delighted' : t > T.what ? 'puzzled' : 'happy', look: [-0.3, -0.4], phase: t });
          if (t > T.what && f && f.A) { const p = FILM.pop(t, T.what + 0.1); const H = f.A.head; FW.prop(c.g, 'bulb', H[0], H[1] - f.A.headR * 2.4, 1.2 * p.s, { on: lit, lit, k: lit, t, time: t }); if (lit > 0) FW.rings(c.g, H[0], H[1] - f.A.headR * 2.4, 70, t, lit); }
        } },
      { at: T.say, name: '"Say it in one sentence, not 10 points. One.": ten bullet points collapse into one; a big 1 stamps down', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.one, { from: 2.4, amp: 10 });
          YC.ground(c, 'cream');
          FW.card(c, 'bulletCollapse', { x: 900, y: 540, scale: 0.95, collapse: seg(t, T.not, T.not + 0.9), col: seg(t, T.not, T.not + 0.9), k: seg(t, T.say, T.say + 0.35), time: t });
          if (st.on) { const g = c.g; g.save(); g.globalAlpha = st.a; g.translate(1440 + st.dx, 330 + st.dy); g.rotate(0.12); g.scale(st.s, st.s); g.beginPath(); g.arc(0, 0, 170, 0, Math.PI * 2); GFX.inked(g, FW.C.teal, 8);
            GFX.text(g, '1', 0, 18, { size: 240, weight: 900, color: '#FFFFFF' }); g.restore(); }
          c.impact(T.one, 0.25, 8);
        } },
      { at: T.step3, name: '"Step three, thank them by name and sit down.": step card 3; two name tags; you sit down on a gold chair', in: FW.WIPE,
        draw(c) {
          const t = c.t, sit = seg(t, T.sit, T.sit + 0.45, 'inOutSine');
          YC.ground(c, 'sky');
          // the step card lifts away as the name tags arrive: the tags are the subject, drawn big (THANK YOU 44 px tall), you under them
          step(c, 3, { x: 470, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.9, k: seg(t, T.step3, T.step3 + 0.35) + seg(t, T.thank - 0.1, T.thank + 0.3) });
          FW.card(c, 'nameTags', { x: 960, y: 330 + 5 * Math.sin(t * 1.5), scale: 1.12, names: ['MAYA', 'LEO'], k: seg(t, T.thank, T.thank + 0.35), time: t });
          const x = 960, y = 1010, s = 0.64;
          FW.chair(c.g, x, y, s);
          if (sit < 0.5) FW.you(c, { x, y: y - 6, s, face: 1, pose: 'stand', expr: 'happy', look: [0, 0], phase: t });
          else FW.you(c, { x, y, s, face: 1, seated: 'front', seatAt: { x, y: y - 224 * s }, expr: 'happy', phase: t });
        } },
      { at: T.end, name: '"End before the crowd wants you to end.": the applause meter swings up to MAX over the clapping room', in: FW.WIPE,
        draw(c) {
          const t = c.t, lvl = seg(t, T.end, T.crowd + 0.2, 'outBack') * (1 - 0.06 * Math.abs(Math.sin(t * 9)));
          c.camera({ x: 760, y: 540, zoom: 1.25 });
          FW.guests(c, { you: false, all: { pose: 'clap', expr: 'delighted' }, speaker: null });   // no speaker: the meter would cut them at the frame's edge
          c.screen(); FW.card(c, 'applauseMeter', { x: 1300, y: 480, scale: 1.14, level: lvl, lvl, k: seg(t, T.end, T.end + 0.35), time: t }); c.reset();
        } },
      { at: T.endW, name: '"...to end.": you sit down at your table, the room still clapping', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 960, y: 470, zoom: 2.0 }, all: { pose: 'clap', expr: 'delighted' }, lookAt: FW.FACE.table, you: { rise: 1 - seg(t, T.endW, T.endW + 0.45, 'inOutSine'), expr: 'happy' } });
        } },
      { at: T.that, name: '"That is the whole secret.": a small gold key, turning, with a glint', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          YC.ground(c, 'peach');
          FW.you(c, { x: 460, y: 1000, s: 0.9, face: 1, pose: 'point', expr: 'cheeky', look: [0.6, -0.2], turn: 0.2, phase: t });
          FW.key(c.g, 1180, 500 + 10 * Math.sin(t * 1.4), 1.25, t, seg(t, T.that + 0.1, T.that + 0.5));
        } },
    ],
  });
})();
