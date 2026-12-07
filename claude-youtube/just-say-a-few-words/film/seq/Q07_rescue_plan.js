/* Q07 · THE RESCUE PLAN ("Okay, pause the clock." to "That is the whole secret.")
   Every card shot is over the softened hall with a small hero in frame (review 1). The frame freezes and drains; THE CLOCK swings in,
   small and high, and a pause badge slams on at 1:00: PAUSED. The life ring drops in and you open
   your arms. Three step cards, and a 90 s timer. Step one: a tiny book, then a timer at 0:10. A week calendar with a day ringed. A split
   screen: a room leaning in to a story, a room yawning through a speech. Step two, and a lightbulb over your head. Ten bullet points (on "not")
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
  // review 1: every card shot over the softened hall (as the MISTAKE cards are), with you small in frame
  const soft = c => FW.softFront(c, 0.45, 14);
  // the freeze's clock hangs over the empty wall between the windows, above your empty seat (not over you at the mic)
  const CLK = { x: 955, y: 196, scale: 0.52, minText: 0 };
  // the split: the same room twice, through the same lens, each panel close on the couple and the mic spot
  const SPLIT = { x: 1060, y: 470, zoom: 2.55 };

  FILM.seq({
    id: 'Q07', title: 'The rescue plan', chapter: 'The rescue plan', from: T.okay,
    sound(S) {
      FW.clockCues(S, { t0: T.okay, run: [[T.okay + 0.1, T.pause]], pause: T.pause, x: CLK.x, what: 'paused at 1:00' });
      S.silence(T.okay + 0.1, T.here - 0.02);
      S.cue('ding', T.rescue + 0.2, { x: 1240, what: 'the life ring drops in' });
      S.cue('pop', T.steps, { x: 720, what: 'three step cards' });
      S.cue('ding', T.ninety, { x: 1640, what: 'the 90 s timer' });
      S.cue('pop', T.tiny, { x: 940, what: 'a tiny book in your hand' });
      S.cue('ding', T.ten, { x: 1490, what: 'the timer: 0:10' });
      S.cue('marker_squeak', T.weekW, { x: 1250, what: 'a day ringed on the week calendar' });
      S.cue('whoosh', T.stories, { x: 500, what: 'the split screen: a room leaning in' });
      S.cue('yawn', T.speeches, { x: 1400, what: 'a room yawning through a speech' });
      S.cue('pop', T.step2, { x: 560, what: 'step card 2' });
      S.cue('bulb', T.teach, { x: 1350, what: 'a lightbulb over your head' });
      S.cue('pop', T.not, { x: 1130, what: 'the 10 POINTS card pops in on "not"' });
      S.cue('whoosh', T.not + 0.6, { x: 1130, what: 'ten bullet points collapse into one' });
      S.cue('stamp', T.one, { x: 1640, what: 'a big 1' });
      S.cue('pop', T.step3, { x: 470, what: 'step card 3' });
      S.cue('pop', T.thank, { x: 900, what: 'two name tags' });
      S.cue('chair_scrape', T.sit + 0.1, { x: 1560, what: 'you sit down on a gold chair' });
      S.cue('clap_crowd', T.end + 0.3, { x: 600, what: 'the applause meter climbs over the clapping room' });
      S.cue('ding', T.crowd, { x: 1400, what: 'the meter hits MAX' });
      S.cue('chair_scrape', T.endW, { x: 960, what: 'you sit down at your table' });
      S.cue('ding', T.secret, { x: 1150, what: 'a small gold key' });
    },
    shots: [
      { at: T.okay, name: '"Okay, pause the clock.": the frame freezes and drains; THE CLOCK swings in, PAUSED at 1:00', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.freeze(c, 'q07', T.okay - 0.06, seg(t, T.pause, T.pause + 0.25));
          FW.clock(c, Object.assign({ t0: T.okay, secs: FW.clockSecs(t, [[0, 60.7, 'stop'], [T.okay, 60.7, 'run'], [T.pause, 60, 'stop']]), red: 1, paused: seg(t, T.pause, T.pause + 0.3) }, CLK));
        } },
      { at: T.here, name: '"Here is the rescue plan.": the life ring drops in; you open your arms', in: FW.WIPE,
        draw(c) {
          const t = c.t, drop = FILM.slide(t, T.rescue, -760, 0.5, 'outBack');
          soft(c);
          FW.card(c, 'lifeRing', { x: 1240, y: 480 + drop + 10 * Math.sin(t * 1.5), scale: 0.95, k: t >= T.rescue ? 1 : 0, time: t });
          FW.you(c, { x: 470, y: 1000, s: 0.9, face: 1, pose: t > T.rescue + 0.3 ? 'arms_wide' : 'stand', expr: t > T.rescue + 0.3 ? 'delighted' : 'hopeful', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
      { at: T.three, name: '"Three steps under 90 seconds.": three step cards fanned over the softened hall, a 90 s timer, and you under it, pointing', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          soft(c);
          for (let n = 1; n <= 3; n++) step(c, n, { x: 330 + (n - 1) * 390, y: 520 + 6 * Math.sin(t * 1.6 + n), scale: 0.9, rot: (n - 2) * 0.05, k: seg(t, T.steps - 0.1 + (n - 1) * 0.12, T.steps + 0.25 + (n - 1) * 0.12) });
          FW.card(c, 'timer', { x: 1640, y: 375, scale: 0.66, secs: 90, total: 90, k: seg(t, T.ninety - 0.1, T.ninety + 0.25), time: t });
          FW.you(c, { x: 1640, y: 1040, s: 0.5, face: -1, pose: t > T.ninety - 0.2 ? 'point' : 'stand', expr: 'happy', look: [-0.3, -0.5], phase: t });
        } },
      { at: T.step1, name: '"Step one, a tiny story. 10 seconds.": step card 1; you hold up a tiny book; a big timer at 0:10', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          soft(c);
          step(c, 1, { x: 400, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.95, k: seg(t, T.step1, T.step1 + 0.35) });
          FW.you(c, { x: 920, y: 1020, s: 0.74, face: 1, pose: t > T.tiny - 0.1 ? 'stand' : 'point', hold: t > T.tiny - 0.1 ? 'book' : undefined, expr: t > T.tiny ? 'delighted' : 'happy', look: [0.2, 0.3], phase: t });
          FW.card(c, 'timer', { x: 1470, y: 500, scale: 1.1, secs: Math.max(0, 10 - Math.max(0, t - T.ten - 0.4)), total: 10, k: seg(t, T.ten - 0.1, T.ten + 0.25), time: t });   // the subject on "10 seconds": its 0:10 about 65 px tall
        } },
      { at: T.something, name: '"Something real that happened to you this week.": you, thinking back; a week calendar with a day ringed', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          soft(c);
          FW.card(c, 'weekCalendar', { x: 1260, y: 520, scale: 0.95, k: seg(t, T.something, T.something + 0.35), mark: 'WED', circle: seg(t, T.weekW, T.weekW + 0.5), time: t });
          FW.you(c, { x: 470, y: 1000, s: 0.9, face: 1, pose: t > T.weekW ? 'point' : 'think', expr: t > T.weekW ? 'happy' : 'puzzled', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
      { at: T.stories, name: '"Stories hold a room better than speeches.": a split screen: left, a warm room leaning in to your story; right, the same room greyed, yawning at a podium speech', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          soft(c);
          // left: you tell a story at the mic, the couple lean in, delighted, the room glowing warm
          FW.panel(c, [70, 110, 870, 640], SPLIT, seg(t, T.stories, T.stories + 0.35), () => {
            FW.front(c, { youAt: 'mic', you: { x: 1268, pose: 'explain', expr: 'delighted', phase: t, look: [-0.4, 0.1], micStand: false }, stand: false, all: { pose: 'lean_forward', expr: 'rapt', look: [0.3, 0.1] },
              who: { bride: { pose: 'sit', hold: 'laugh_lean', toward: 1, expr: 'laugh' }, groom: { pose: 'lean_forward', expr: 'rapt', look: [0.5, 0.1] } } });
            const g = c.g; g.save(); g.globalCompositeOperation = 'soft-light'; g.fillStyle = 'rgba(255,170,70,0.55)'; g.fillRect(-500, -500, 3000, 2200); g.restore(); }, { rot: -0.015, border: '#E5933B' });
          // right: the podium, a thick speech, the couple yawning, the room drained grey
          FW.panel(c, [980, 110, 870, 640], SPLIT, seg(t, T.better, T.better + 0.35), () => {
            FW.front(c, { youAt: 'mic', you: { pose: 'stand', expr: 'tired', look: [0, 0.4], micStand: false }, stand: false, set: { podium: 1 }, all: { pose: 'sit', hold: 'yawn', expr: 'yawn' },
              who: { bride: { pose: 'sit', hold: 'yawn', expr: 'yawn' }, groom: { pose: 'sit', hold: undefined, expr: 'asleep', nod: 0.3 } } });
            if (FW.SK('podiumWash')) FW.SK('podiumWash')(c.g, 1); }, { rot: 0.015, border: '#5D6670' });
          c.screen();
          if (t > T.stories + 0.4) { const p = FILM.pop(t, T.stories + 0.4); FW.prop(c.g, 'book', 505, 880, 1.3 * p.s, { t, time: t }); }
          // the right-hand room nodding off: three Zs rising from the sleeping groom
          if (t > T.speeches) for (let i = 0; i < 3; i++) { const p = FILM.pop(t, T.speeches + i * 0.18); if (p.a <= 0) continue; c.g.save(); c.g.globalAlpha = p.a; c.g.translate(1450 + i * 62, 168 - i * 52 + 6 * Math.sin(t * 2 + i)); c.g.rotate(-0.15); c.g.scale(p.s, p.s);
            GFX.text(c.g, 'Z', 0, 0, { size: 58 + i * 16, weight: 900, color: '#FFFFFF', stroke: 10, strokeColor: '#2F4F5E' }); c.g.restore(); }
          c.reset();
        } },
      { at: T.step2, name: '"Step two, one point. What did that story teach you?": step card 2; you think, and a lightbulb lights over your head', in: FW.WIPE,
        draw(c) {
          const t = c.t, lit = seg(t, T.teach, T.teach + 0.2);
          soft(c);
          step(c, 2, { x: 520, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.95, k: seg(t, T.step2, T.step2 + 0.35) });
          const f = FW.you(c, { x: 1360, y: 1000, s: 0.9, face: -1, pose: t > T.teach + 0.2 ? 'point' : t > T.what ? 'think' : 'stand', expr: t > T.teach + 0.2 ? 'delighted' : t > T.what ? 'puzzled' : 'happy', look: [-0.3, -0.4], phase: t });
          if (t > T.what && f && f.A) { const p = FILM.pop(t, T.what + 0.1); const H = f.A.head; FW.prop(c.g, 'bulb', H[0], H[1] - f.A.headR * 2.4, 1.2 * p.s, { on: lit, lit, k: lit, t, time: t }); if (lit > 0) FW.rings(c.g, H[0], H[1] - f.A.headR * 2.4, 70, t, lit); }
        } },
      { at: T.say, name: '"Say it in one sentence, not 10 points. One.": you hold up one finger; on "not" the 10 POINTS card pops in and collapses into one; a big 1 stamps down', in: FW.WIPE,
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.one, { from: 2.4, amp: 10 }), kc = seg(t, T.not - 0.12, T.not + 0.25), col = seg(t, T.not + 0.6, T.one - 0.1);
          soft(c);
          FW.you(c, { x: 400, y: 1015, s: 0.84, face: 1, pose: 'three_steps', n: 1, expr: t > T.one - 0.1 ? 'delighted' : 'warm', talk: [T.say, T.not - 0.1], look: [0.5, -0.2], turn: 0.2, phase: t });
          if (kc > 0) FW.card(c, 'bulletCollapse', { x: 1130, y: 540, scale: 0.95, collapse: col, col, k: kc, time: t });   // (review 1: anchored to "not")
          if (st.on) { const g = c.g; g.save(); g.globalAlpha = st.a; g.translate(1650 + st.dx, 330 + st.dy); g.rotate(0.12); g.scale(st.s, st.s); g.beginPath(); g.arc(0, 0, 170, 0, Math.PI * 2); GFX.inked(g, FW.C.teal, 8);
            GFX.text(g, '1', 0, 18, { size: 240, weight: 900, color: '#FFFFFF' }); g.restore(); }
          c.impact(T.one, 0.25, 8);
        } },
      { at: T.step3, name: '"Step three, thank them by name and sit down.": step card 3 (a chair on it); two name tags; you sit down on a gold chair, seen from the side', in: FW.WIPE,
        draw(c) {
          const t = c.t, sit = seg(t, T.sit - 0.05, T.sit + 0.5, 'inOutSine');
          soft(c);
          // the step card lifts away as the name tags arrive: the tags are the subject, drawn big; you beside them, by your chair
          step(c, 3, { x: 470, y: 520 + 6 * Math.sin(t * 1.4), scale: 0.9, k: seg(t, T.step3, T.step3 + 0.35) + seg(t, T.thank - 0.1, T.thank + 0.3) });
          FW.card(c, 'nameTags', { x: 880, y: 330 + 5 * Math.sin(t * 1.5), scale: 1.12, names: ['MAYA', 'LEO'], k: seg(t, T.thank, T.thank + 0.35), time: t });
          // the kit's side-view sit (thighs level, knees bent, feet planted) on its side-view chair: (x, y) the floor under the seat
          const x = 1590, y = 1020, s = 0.74;
          FW.prop(c.g, 'chair', x, y, s, { view: 'side', facing: 1, seat: 200 });
          FW.you(c, { x, y, s, face: 1, pose: 'sit_down', k: sit, seat: 200, expr: sit > 0.8 ? 'proud' : 'happy', look: [-0.3, -0.2], phase: t });
        } },
      { at: T.end, name: '"End before the crowd wants you to end.": the applause meter swings up to MAX over the clapping room', in: FW.WIPE,
        draw(c) {
          const t = c.t, lvl = seg(t, T.end, T.crowd + 0.2, 'outBack') * (1 - 0.06 * Math.abs(Math.sin(t * 9)));
          // the clapping room fills the left; the meter hangs over your table's empty side of the room (its seats left empty, so it covers
          // no one; no speaker: the meter would cut them at the frame's edge)
          c.camera({ x: 686, y: 560, zoom: 1.4 });
          FW.guests(c, { you: false, all: { pose: 'clap', expr: 'delighted' }, speaker: null, seats: { yoursL: false, yoursR: false, farRB: false, farRR: false, nearRB: false } });
          c.screen(); FW.card(c, 'applauseMeter', { x: 1400, y: 500, scale: 1.0, level: lvl, lvl, k: seg(t, T.end, T.end + 0.35), time: t }); c.reset();
        } },
      { at: T.endW, name: '"...to end.": you sit down at your table, the room still clapping', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atTable(c, { cam: { x: 960, y: 470, zoom: 2.0 }, all: { pose: 'clap', expr: 'delighted' }, lookAt: FW.FACE.table, you: { rise: 1 - seg(t, T.endW, T.endW + 0.45, 'inOutSine'), expr: 'happy' } });
        } },
      { at: T.that, name: '"That is the whole secret.": a small gold key, turning, with a glint', in: FW.WIPE,
        draw(c) {
          const t = c.t;
          soft(c);
          FW.you(c, { x: 460, y: 1000, s: 0.9, face: 1, pose: 'point', expr: 'cheeky', look: [0.6, -0.2], turn: 0.2, phase: t });
          FW.key(c.g, 1180, 500 + 10 * Math.sin(t * 1.4), 1.25, t, seg(t, T.that + 0.1, T.that + 0.5));
        } },
    ],
  });
})();
