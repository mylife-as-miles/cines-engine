/* Q01 · YOUR LIFE STARTS MONDAY ("It is Tuesday" to "starts the thing, today")
   Your flat, evening: the wall calendar with TUE ringed; you on the sofa among laundry and takeaway boxes. "your life changes on Monday":
   your hand circles MON in red, little rays burst round it. "Not today, today is too messy": a pan over the mess. "Monday, Monday is
   clean": MON glows; a dream bubble shows the same flat, sparkling. "Stay with me for four minutes": you sit up and look at us. "why
   Monday never arrives": the ARRIVALS board drops in (EXPECTED · MON 05:00). "the lie your brain tells you": the brain on the coffee table,
   mug in hand, a tiny innocent wave. "a ten minute trick that starts the thing, today": the 10:00 timer starts ticking. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(0);
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    is: W('it is tuesday'), tuesday: W('tuesday'), decided: W('decided'), changes: W('changes'), monday: W('monday'), notToday: W('not today'), messy: W('messy'),
    monday2: W('monday monday'), clean: W('clean'), stay: W('stay with me'), four: W('four minutes'), see: W('you will see why'), board: W('monday never arrives'), never: W('never'),
    lie: W('the lie'), brain: W('brain'), tells: W('tells'), ten: W('ten minute'), trick: W('trick'), starts: W('starts the thing'), today: W('today', { after: W('starts the thing') }),
    next: FILM.W('let me introduce'),
  };
  const EVE = { tod: 'evening', mess: 1 };
  // the calendar on the wall: TUE ringed from the start, MON circled on "Monday", rays, then the glow
  const calOpts = t => ({ ring: seg(t, T.is + 0.3, T.tuesday + 0.7), circle: seg(t, T.monday - 0.45, T.monday + 0.55), rays: seg(t, T.monday + 0.45, T.monday + 0.85), glow: seg(t, T.monday2, T.monday2 + 0.5) });

  FILM.seq({
    id: 'Q01', title: 'Your life starts Monday', chapter: 'Your life starts Monday', from: 0,
    sound(S) {
      S.bed('room_evening', 0, T.next, { mood: 'a quiet flat in the evening: a fridge hum, a far street' });
      S.bed('music_comedy_a', T.changes - 0.3, T.next, { mood: 'warm, playful comedy bed: plucky strings, light shaker, a little marimba; it starts on the circle' });
      S.cue('marker_squeak', T.monday - 0.45, { x: 1050, what: 'the red marker circles MON' }); S.cue('pop', T.monday + 0.45, { x: 1050, what: 'little rays burst round MON' });
      S.cue('whoosh', T.notToday, { x: 700, what: 'the pan over the mess' });
      S.cue('sparkle', T.monday2, { x: 1050, what: 'MON glows' }); S.cue('pop', T.clean - 0.45, { x: 900, what: 'the dream bubble grows' });
      S.cue('cushion', T.stay, { x: 860, what: 'you sit up on the sofa' });
      MON.boardCues(S, { t0: T.board - 0.15 });
      S.cue('pop', T.brain - 0.1, { x: 1080, what: 'the brain appears on the coffee table' }); S.cue('ding', T.brain + 0.3, { x: 1080, what: 'the tiny innocent wave' });
      S.cue('whoosh', T.ten, { x: 960 }); S.cue('tick', T.ten + 0.45, { x: 1180, what: 'the timer starts ticking as it lands (ticks on until the cut)' }); S.cue('ding', T.today, { x: 1180, what: 'today' });
    },
    shots: [
      { at: 0, name: '"It is Tuesday": your flat in the evening, TUE ringed on the calendar; you on the sofa among laundry and takeaway boxes', in: 'cut', push: { from: 1.0, to: 1.05, x: 900, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 900, y: 540, zoom: 1.08 });
          MON.sofa(c, Object.assign({ cal: calOpts(t) }, EVE), { expr: t < T.decided ? 'tired' : 'hopeful', look: t < T.decided ? [0.5, 0.3] : [0.7, -0.5], turn: t < T.decided ? 0.15 : 0.3 });
        } },
      { at: T.changes - 0.3, name: '"your life changes on Monday": your hand circles MON in red marker; little rays burst round it', in: 'cut', push: { from: 1.0, to: 1.04, x: 1000, y: 380 },
        draw(c) {
          const t = c.t, g = c.g, cal = MON.calCentre(); c.camera({ x: cal.x, y: cal.y, zoom: 2.4 });
          MON.living(c, Object.assign({ cal: calOpts(t) }, EVE));
          // the hand with the marker follows the loop's end, then lifts away
          const ck = seg(t, T.monday - 0.45, T.monday + 0.55), p = MON.calLoop(ck), mx = p.x, my = p.y;
          const inK = ease.outCubic(seg(t, T.changes - 0.2, T.monday - 0.45)), outK = ease.inCubic(seg(t, T.monday + 0.7, T.monday + 1.1));
          if (inK > 0 && outK < 1) MON.hand(g, mx + 40 * (1 - inK), my + 420 * (1 - inK) + 420 * outK, 0.6, { a: -0.35 });
        } },
      { at: T.notToday, name: '"Not today, today is too messy": a pan over the mess, laundry to dishes to cables', in: 'cut',
        draw(c) {
          const t = c.t, u = ease.inOutSine(seg(t, T.notToday, T.monday2 - 0.1));
          c.camera({ x: lerp(300, 1500, u), y: 840, zoom: 2.2 });
          MON.sofa(c, Object.assign({ cal: calOpts(t) }, EVE), { expr: 'guilty', look: [0.6, 0.6], turn: 0.2 });
        } },
      { at: T.monday2, name: '"Monday, Monday is clean": MON glows; a dream bubble over you shows the same flat, sparkling in the morning', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 420 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 520, zoom: 1.1 });
          const f = MON.sofa(c, Object.assign({ cal: calOpts(t) }, EVE), { expr: 'hopeful', look: [-0.6, -0.8], turn: -0.2 });
          const hd = f.A ? f.A.head : [860, 420], k = seg(t, T.clean - 0.45, T.clean + 0.25);
          MON.dream(c, 470, 330, 235, k, (g, R) => MON.cleanFlat(g, 470 - R * 1.15, 330 - R * 0.85, R * 2.3, R * 1.7, t), [hd[0] - 70, hd[1] - 80]);
        } },
      { at: T.stay, name: '"Stay with me for four minutes": you sit up and look at us', in: 'cut', push: { from: 1.0, to: 1.06, x: 840, y: 420 },
        draw(c) {
          const t = c.t, up = ease.outBack(seg(t, T.stay, T.stay + 0.4), 1.6); c.camera({ x: 860, y: 520, zoom: 1.7 });
          MON.sofa(c, Object.assign({ cal: calOpts(t) }, EVE), { expr: t > T.four ? 'cheeky' : 'firm', look: [0, 0], turn: lerp(0.3, 0, up), dy: -10 * up, nod: FILM.nod(t, [T.four + 0.1]) * 0.4 });
        } },
      // review 1: the board hid your face here; it now drops in as its own shot over the softened flat (2 s, no face hidden)
      { at: T.board - 0.15, name: '"why Monday never arrives": the ARRIVALS board drops in, its own shot over the softened flat: EXPECTED · MON 05:00', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 420 },
        draw(c) {
          const t = c.t; MON.softLiving(c, 'evening', 0.2, 8);
          c.screen(); c.g.fillStyle = `rgba(40,30,50,${0.25 * seg(t, T.board - 0.15, T.board + 0.4)})`; c.g.fillRect(0, 0, 1920, 1080); c.reset();
          MON.board(c, { t0: T.board - 0.15, state: 'expected', dy: 60 });
        } },
      { at: T.lie, name: '"the lie your brain tells you": the brain on the coffee table, mug in hand, gives a tiny innocent wave; you surprised at the edge', in: MON.WIPE,
        draw(c) {
          const t = c.t; c.camera({ x: 1000, y: 600, zoom: 1.35 });   // review 1: the top of the frame cut your head
          MON.living(c, Object.assign({ cal: calOpts(t) }, EVE));
          const a = c.anchor('living', 'sofa_seat_r');
          MON.you(c, { x: a.x, y: 990, s: a.s, seatAt: { x: a.x, y: a.y }, face: 1, pose: 'sit_sofa', expr: 'surprised', look: [1, 0.3], turn: 0.35, tint: ART.tintFor(c, 'living') });
          MON.livingFront(c, EVE);
          const tb = c.anchor('living', 'table'), pk = ease.outBack(seg(t, T.brain - 0.15, T.brain + 0.2), 1.8);
          if (pk > 0) MON.brain(c, { x: tb.x + 40, y: tb.y - 46 - 30 * (1 - pk), s: 0.62 * pk, face: -1, pose: t > T.brain + 0.2 && t < T.tells + 0.5 ? 'wave' : 'stand', hold: t > T.brain + 0.2 && t < T.tells + 0.5 ? null : 'mug', expr: 'calm', look: [-0.2, 0.1], phase: t * 1.6 });
        } },
      { at: T.ten, name: '"and a ten minute trick that starts the thing, today": the 10:00 timer starts ticking; you point at it', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          const secs = 600 - Math.max(0, t - (T.ten + 0.45));   // it ticks from the moment it lands
          MON.card(c, 'timer', { x: 1180, y: 500, scale: 0.95, k: seg(t, T.ten, T.ten + 0.45), secs, time: t, pulse: seg(t, T.today, T.today + 0.3) });
          MON.you(c, { x: 470, y: 985, s: 0.92, face: 1, pose: t > T.trick ? 'point' : 'explain', expr: t > T.today - 0.1 ? 'proud' : 'happy', look: [0.6, -0.2], turn: 0.25 });
        } },
    ],
  });
})();
