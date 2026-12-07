/* Q03 · MONDAY ARRIVES ("Monday arrives." to "Due to Monday.")
   The board drops in: NOW ARRIVING. The bedroom, dark: the alarm clock (with a face) rings at 5:00. A staring contest: you under the
   duvet, the clock, a slow push on each. "your brain very calmly says": the brain on the bedside table, sipping tea in the lamp light.
   He speaks (his mouth moves through "Let's do next Monday"): a calendar page MON with a small "(not real)"; the clock reads 5:01; he
   tucks the duvet over you. You both nod; then both in reading glasses, nodding wisely. The board drops in again: POSTPONED; the remark
   row DUE TO MONDAY, and a stamp. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('monday arrives'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    arrives: W('monday arrives'), alarm: W('the alarm rings'), rings: W('rings'), five: W('5'), look: W('you look at it'), looksAt: W('it looks at you'),
    brainSays: W('and your brain'), calmly: W('calmly'), says: W('says'), today: W('today is not'), real: W('real monday'), week: W('the week has'), badly: W('badly'),
    lets: W('lets do next monday'), agree: W('and you agree'), ofCourse: W('of course you agree'), mature: W('it sounds so mature'), thatIs: W('that is how'),
    postponed: W('postponed'), due: W('due to monday'), next: FILM.W('quick pause'),
  };
  const TALK = FILM.span('today is not', 'next monday', T.brainSays);
  const NIGHT = { tod: 'night', phone: false, clock: false, lamp: false };
  const LAMP = { tod: 'night', phone: false, clock: false, lamp: true };
  // you in bed (asleep, then awake and staring); the alarm clock on the bedside table; the brain beside it
  const clockAt = c => { const a = c.anchor('bedroom', 'phone', [349, 628, 1]); return { x: a.x + 40, y: a.y + 6 }; };
  const brainAt = c => { const a = c.anchor('bedroom', 'phone', [349, 628, 1]); return { x: a.x - 120, y: a.y + 6 }; };
  function room(c, so, fig, o) {
    o = o || {}; const t = c.t;
    const f = MON.bed(c, so, { fig, duvet: o.duvet, mid: o.mid });
    const ca = clockAt(c); MON.prop(c.g, 'alarmClock', ca.x, ca.y, 0.62, Object.assign({ t, time: '5:00', ring: 0, look: [0.8, 0.1] }, o.clock || {}));
    if (o.brain) { const ba = brainAt(c); MON.brain(c, Object.assign({ x: ba.x, y: ba.y, s: 0.42, face: 1, look: [0.8, 0.3], expr: 'calm' }, o.brain)); }
    return f;
  }

  FILM.seq({
    id: 'Q03', title: 'Monday arrives', chapter: 'Monday arrives', from: T.arrives,
    sound(S) {
      MON.boardCues(S, { t0: T.arrives });
      S.bed('room_night', T.alarm, T.thatIs, { mood: 'a dark bedroom before dawn: near silence, a far car' });
      S.cue('alarm_ring', T.rings, { x: 420, what: 'the alarm clock rings at 5:00 (until "You look at it")' });
      S.silence(T.look, T.brainSays); S.cue('stare_sting', T.looksAt, { x: 420, what: 'a tiny comic sting as the clock looks back' });
      S.bed('music_calm_brain', T.brainSays, T.thatIs, { mood: 'the calm brain: a soft, reasonable lullaby (a celesta, a warm pad), very slow' });
      S.cue('sip', T.calmly, { x: 300, what: 'the brain sips his tea' }); S.cue('ding', T.real, { x: 1300, what: 'the (not real) tag' });
      S.cue('clock_flip', T.week + 0.3, { x: 420, what: '5:00 becomes 5:01' }); S.cue('duvet', T.lets + 0.2, { x: 800, what: 'the duvet tucked over you' });
      S.cue('pillow_nod', T.agree + 0.3, { x: 800 }); S.cue('pillow_nod', T.ofCourse + 0.3, { x: 800 }); S.cue('hmm', T.mature + 0.3, { x: 700, what: 'a wise little hmm' });
      MON.boardCues(S, { t0: T.thatIs, tFlip: T.postponed, state: 'postponed', tReason: T.due, reason: 'DUE TO MONDAY' });
      S.cue('stamp', T.due + 0.75, { x: 1450, what: 'AGAIN stamped on the board' });
    },
    shots: [
      { at: T.arrives, name: '"Monday arrives.": the board drops in over the arrivals hall: NOW ARRIVING', in: MON.WIPE,
        draw(c) { MON.boardShot(c, { t0: T.arrives, state: 'arriving' }); } },
      { at: T.alarm, name: '"The alarm rings at 5": the bedroom, dark; the alarm clock with a face rings at 5:00; you asleep', in: 'cut', push: { from: 1.0, to: 1.04, x: 600, y: 560 },
        draw(c) {
          const t = c.t; c.camera({ x: 720, y: 560, zoom: 1.25 });
          room(c, NIGHT, { expr: t > T.rings + 0.4 ? 'tired' : 'asleep', look: [-1, -0.3] }, { clock: { ring: t > T.rings - 0.05 ? 1 : 0, look: [0.6, 0.2] } });
        } },
      { at: T.look, name: '"You look at it.": you, wide awake under the duvet, staring at the clock (a slow push)', in: 'cut', push: { from: 1.0, to: 1.08, x: 900, y: 560 },
        draw(c) {
          const t = c.t; c.camera({ x: 700, y: 590, zoom: 2.2 });
          room(c, NIGHT, { expr: 'deadpan', look: [-1, -0.2], blink: 0 }, { clock: { look: [0.9, 0.1], stare: 1 } });
        } },
      { at: T.looksAt, name: '"It looks at you.": the clock stares back (a slow push)', in: 'cut', push: { from: 1.0, to: 1.08, x: 400, y: 520 },
        draw(c) {
          const t = c.t; const ca = clockAt(c); c.camera({ x: ca.x + 120, y: ca.y - 120, zoom: 2.9 });
          room(c, NIGHT, { expr: 'deadpan', look: [-1, -0.2], blink: 0 }, { clock: { look: [1, 0.15], stare: 1 } });
        } },
      { at: T.brainSays, name: '"And your brain very calmly says": the brain on the bedside table, in his cardigan, sipping tea in the lamp light', in: 'cut', push: { from: 1.0, to: 1.05, x: 420, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 560, y: 520, zoom: 1.7 });
          room(c, LAMP, { expr: 'tired', look: [-1, -0.1] }, { clock: { look: [0.6, 0.1] }, brain: { hold: t > T.calmly - 0.2 && t < T.says + 0.3 ? 'sip' : 'mug', expr: 'calm', look: [0.7, 0.2] } });
        } },
      { at: T.today, name: '"today is not a real Monday": the brain speaks, kindly; a calendar page MON with a small (not real) tag', in: 'cut', push: { from: 1.0, to: 1.04, x: 600, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; c.camera({ x: 520, y: 520, zoom: 2.0 });
          room(c, LAMP, { expr: 'tired', look: [-1, -0.1] }, { clock: { look: [0.6, 0.1] }, brain: { hold: 'mug', talk: TALK, expr: 'calm', look: [0.8, 0.1] } });
          c.reset();
          if (MON.has('dayPage')) MON.card(c, 'dayPage', { x: 1560, y: 520, scale: 0.7, rot: 0.05, k: seg(t, T.today + 0.2, T.today + 0.55), day: 'MON', tag: '(not real)', tagK: seg(t, T.real, T.real + 0.3), time: t });
          else { const k = ease.outBack(seg(t, T.today + 0.2, T.today + 0.55), 1.6);
            if (k > 0) { g.save(); g.translate(1430, 470); g.rotate(0.06); g.scale(k, k);
              GFX.rr(g, -190, -220, 380, 420, 22); GFX.inked(g, '#FFFFFF', 6); GFX.rr(g, -190, -220, 380, 96, 22); GFX.inked(g, '#E5534B', 6);
              GFX.text(g, 'MON', 0, -170, { size: 64, weight: 900, color: '#FFFFFF', letter: 4 }); GFX.text(g, '13', 0, 10, { size: 170, weight: 900 });
              g.restore(); }
            MON.tag(c, 1450, 760, '(not real)', T.real, { size: 52, from: 140 }); }
        } },
      { at: T.week, name: '"The week has already started badly": the clock flips to 5:01; the brain shrugs kindly', in: 'cut', push: { from: 1.0, to: 1.05, x: 420, y: 520 },
        draw(c) {
          const t = c.t; const ca = clockAt(c); c.camera({ x: ca.x - 40, y: ca.y - 140, zoom: 2.4 });
          room(c, LAMP, { expr: 'tired', look: [-1, -0.1] }, { clock: { time: t > T.week + 0.3 ? '5:01' : '5:00', look: [-0.8, 0.1] }, brain: { pose: t > T.badly ? 'stand' : 'stand', hold: 'mug', talk: TALK, expr: 'calm', look: [0.4, -0.2] } });
        } },
      { at: T.lets, name: '"Let\'s do next Monday": the brain gently tucks the duvet over you; you sink in', in: 'cut', push: { from: 1.0, to: 1.04, x: 760, y: 560 },
        draw(c) {
          const t = c.t, tk = seg(t, T.lets + 0.1, T.lets + 0.9); c.camera({ x: 760, y: 580, zoom: 1.65 });
          const lie = c.anchor('bedroom', 'lie', [880, 672, 0.9]);
          room(c, LAMP, { expr: tk > 0.6 ? 'serene' : 'tired', look: [-1, -0.3] }, { duvet: 1, clock: { time: '5:01', look: [0.7, 0.2] },
            mid: () => {} });
          MON.brain(c, { x: lerp(lie.x - 330, lie.x - 240, ease.inOutSine(tk)), y: lie.y - 20, s: 0.42, face: 1, pose: 'tuck', talk: TALK, expr: 'calm', look: [0.6, 0.4] });
        } },
      { at: T.agree, name: '"And you agree. Of course you agree.": you nod on the pillow; the brain nods', in: 'cut',
        draw(c) {
          const t = c.t; c.camera({ x: 640, y: 560, zoom: 2.0 });
          const nods = [T.agree + 0.3, T.agree + 0.75, T.ofCourse + 0.3, T.ofCourse + 0.75];
          room(c, LAMP, { expr: 'serene', look: [-1, -0.2], nod: FILM.nod(t, nods) * 0.8 }, { clock: { time: '5:01', look: [0.7, 0.2] }, brain: { pose: 'nod', phase: FILM.nod(t, nods) * 0.5, hold: 'mug', expr: 'calm_closed' } });
        } },
      { at: T.mature, name: '"It sounds so mature": both in reading glasses, nodding wisely', in: 'cut', push: { from: 1.0, to: 1.05, x: 600, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 640, y: 560, zoom: 2.0 });
          const nods = [T.mature + 0.4, T.mature + 1.1, T.mature + 1.8];
          room(c, LAMP, { expr: 'serene', glasses: 'reading', look: [-0.3, 0.3], nod: FILM.nod(t, nods, 0.5) * 0.6 }, { clock: { time: '5:01', look: [0.7, 0.2] }, brain: { pose: 'nod', phase: FILM.nod(t, nods, 0.5) * 0.5, glasses: 'reading', hold: 'mug', expr: 'calm' } });
        } },
      { at: T.thatIs, name: '"That is how a Monday gets postponed. Due to Monday.": the board drops in: POSTPONED; the remark row DUE TO MONDAY; a stamp: AGAIN', in: 'cut',
        draw(c) {
          // review 1: the full board hid both faces here. A short board (MONDAY YOU and the remark row, the same width and entrance) hangs
          // high, the two sleepers framed low under it, so the faces stay on screen into the Quick pause freeze
          const t = c.t; c.camera({ x: 610, y: 470, zoom: 1.6 });
          room(c, LAMP, { expr: 'asleep', glasses: 'reading' }, { clock: { time: '5:01', look: [0.7, 0.2] }, brain: { hold: 'mug', glasses: 'reading', expr: 'calm_closed' } });
          c.screen(); c.g.fillStyle = `rgba(30,24,44,${0.22 * seg(t, T.thatIs, T.thatIs + 0.4)})`; c.g.fillRect(0, 0, 1920, 1080); c.reset();
          const r = MON.board(c, { t0: T.thatIs, state: 'postponed', prev: 'arriving', tFlip: T.postponed, reason: 'DUE TO MONDAY', tReason: T.due, rowsN: 1, y: 30 + 179 });
          // AGAIN lands at the board's lower right, under the remark row's end, clear of POSTPONED, DUE TO MONDAY and the faces
          c.screen(); const rs = r && r.reason;
          STAGE.stamp(c, rs ? Math.min(1640, rs.x + rs.w - 60) : 1560, rs ? rs.y + rs.h + 64 : 440, T.due + 0.75, 'AGAIN', { size: 92, rot: -0.12 });
          c.reset();
        } },
    ],
  });
})();
