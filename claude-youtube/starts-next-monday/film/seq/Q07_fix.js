/* Q07 · THE FIX: THREE STEPS ("So here is the fix" to "nothing exploded")
   The music steadies; you at your desk corner. "Three steps. Today.": three step cards fan out, TODAY. "One. Shrink it to 10 minutes.":
   step 1 and the 10:00 timer. "Not write the book": the huge WRITE THE BOOK block shrinks to a small cube. "Write one terrible
   sentence": the screen types "It was a Tuesday." "Not get fit. Put your shoes on and walk to the gate.": the street; you walk to the
   front gate and touch it. "Two, start ugly.": step 2. "Tonight, in your pajamas.": the desk at night, you in pajamas, the notebook open.
   "Ugly and started beats perfect and imaginary.": the scales, STARTED outweighs IMAGINARY. "Three, make tomorrow start itself.": step 3.
   "Leave the notebook open on the desk, put the shoes by the door.": the notebook open on the desk; the shoes set by the door. "Make the
   next step easy.": a low step stone you step onto. "See, you just started and nothing exploded.": by the gate you brace for a blast;
   nothing; one leaf drifts down. Quiet. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('so here is the fix'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    fix: W('so here is the fix'), three: W('three steps'), today: W('today'), one: W('one', { after: W('today') }), shrink: W('shrink'), ten: W('10 minutes'),
    notWrite: W('not write the book'), book: W('book'), writeOne: W('write one terrible'), sentence: W('sentence'), notFit: W('not get fit'), shoesOn: W('put your shoes on'),
    walk: W('walk to the gate'), gate: W('gate'), two: W('two start ugly'), ugly: W('ugly'), tonight: W('tonight'), pj: W('pajamas'), uglyStarted: W('ugly and started'),
    beats: W('beats'), perfect: W('perfect and imaginary'), imaginary: W('imaginary'), threeStep: W('three make'), make: W('make tomorrow'), itself: W('itself'),
    leave: W('leave the notebook'), desk: W('desk'), putShoes: W('put the shoes'), door: W('door'), easy: W('make the next step easy'), easyWord: W('easy'),
    see: W('see you just'), started: W('you just started'), nothing: W('nothing exploded'), exploded: W('exploded'), next: FILM.W('now monday you'),
  };
  const STEPS = [{ n: 1, title: 'SHRINK IT', icon: 'typing' }, { n: 2, title: 'START UGLY', icon: 'moon' }, { n: 3, title: 'SET UP\nTOMORROW', icon: 'forward' }];
  const SENT = 'It was a Tuesday.';
  // you at the desk (seated behind it; the desk's front drawn after you)
  function atDesk(c, so, fo, mid) {
    MON.desk(c, so); const a = MON.anchor(c, 'desk', 'seat');
    // the kit's chair is at the desk's right end: the sitter faces left, toward the desk; the desk is drawn again over the knees
    const f = MON.you(c, Object.assign({ x: a.x, y: 985, s: a.s || 1, seatAt: { x: a.x, y: a.y }, face: -1, pose: 'sit', expr: 'serene', look: [0.3, 0.3], turn: 0.4 }, fo || {}));
    MON.deskFront(c, Object.assign({ parts: ['desk'] }, so)); if (mid) mid(f); return f;
  }
  const notebookOpen = (g, x, y, s, t, o) => { if (MON.has('notebookProp')) SETS.notebookProp(g, x, y, s, Object.assign({ open: true, time: t }, o || {})); else MON.prop(g, 'notebook', x, y - 60 * s, s, {}); };

  FILM.seq({
    id: 'Q07', title: 'The fix: three steps', chapter: 'The fix: three steps', from: T.fix,
    sound(S) {
      S.bed('music_sincere', T.fix, T.see, { mood: 'the music steadies: warm, sincere, a gentle pulse (piano and soft strings), a step forward on each number' });
      S.cue('whoosh', T.three, { x: 960 }); for (let i = 0; i < 3; i++) S.cue('card_slide', T.three + 0.1 + i * 0.15, { x: 600 + i * 360, what: 'a step card fans out' }); S.cue('ding', T.today, { x: 960, what: 'TODAY' });
      S.cue('pop', T.one, { x: 560 }); S.cue('tick', T.ten + 0.1, { x: 1350, what: 'the timer starts (ticks under the next beats)' });
      S.cue('shrink_zip', T.notWrite + 0.3, { x: 960, what: 'the huge block shrinks to a cube' }); S.cue('type_keys', T.writeOne + 0.5, { x: 960, what: 'one sentence typed' });
      S.cue('door_latch', T.notFit + 0.2, { x: 400 }); S.bed('footsteps', T.shoesOn, T.gate, { x: 900, what: 'trainers on the pavement' }); S.cue('gate_tap', T.gate + 0.25, { x: 1250, what: 'a hand on the gate' });
      S.cue('pop', T.two, { x: 560 }); S.bed('room_night', T.tonight, T.uglyStarted, { mood: 'night at home: a lamp hum' }); S.cue('page_turn', T.pj + 0.2, { x: 700 });
      S.cue('scale_clunk', T.beats, { x: 760, what: 'STARTED drops, the scales tip' });
      S.cue('pop', T.threeStep, { x: 560 }); S.cue('notebook_set', T.desk, { x: 640, what: 'the notebook laid open' }); S.cue('shoes_set', T.door + 0.1, { x: 1390, what: 'the shoes set down by the door' });
      S.cue('step_tap', T.easyWord + 0.2, { x: 960, what: 'one easy step up' });
      S.duck(T.see, T.next, -12); S.cue('tension_riser', T.started, { x: 960, what: 'a short braced riser that cuts to nothing' }); S.silence(T.nothing, T.next);
      S.cue('leaf_rustle', T.exploded + 0.2, { x: 1100, what: 'one leaf drifting down, in the quiet' });
    },
    shots: [
      { at: T.fix, name: '"So here is the fix": the music steadies; you at your desk corner, calm', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 760, y: 460 },
        draw(c) { const t = c.t; c.camera({ x: 860, y: 540, zoom: 1.15 }); atDesk(c, { tod: 'evening' }, { expr: 'serene', look: [-0.2, 0.1], turn: 0.1 }); } },
      { at: T.three, name: '"Three steps. Today.": three step cards fan out; TODAY', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          STEPS.forEach((st, i) => { const k = ease.outBack(seg(t, T.three + 0.1 + i * 0.15, T.three + 0.5 + i * 0.15), 1.4); if (k <= 0) return; const a = (i - 1) * 0.12 * k;
            c.g.save(); c.g.translate(960 + (i - 1) * 480 * k, 560 + Math.abs(i - 1) * 40 * k); c.g.rotate(a); MON.card(c, 'stepCard', Object.assign({ x: 0, y: 0, scale: 0.62, k: 1, time: t }, st)); c.g.restore(); });
          MON.tag(c, 960, 140, 'TODAY', T.today, { size: 72, fill: '#E5534B', color: '#FFFFFF' });
        } },
      { at: T.one, name: '"One. Shrink it to 10 minutes.": step 1; the 10:00 timer starts', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          MON.card(c, 'stepCard', Object.assign({ x: 560, y: 540, scale: 0.78, k: seg(t, T.one, T.one + 0.3), lit: 1, time: t }, STEPS[0]));
          MON.card(c, 'timer', { x: 1350, y: 520, scale: 1, k: seg(t, T.ten - 0.1, T.ten + 0.3), secs: 600 - Math.max(0, t - T.ten - 0.2), time: t });
        } },
      { at: T.notWrite, name: '"Not write the book": the huge WRITE THE BOOK block shrinks to a small cube', in: 'cut',
        draw(c) { const t = c.t; YC.ground(c, 'sand'); MON.card(c, 'bigBlock', { x: 920, y: 560, scale: 1.0, k: 1, shrink: seg(t, T.book + 0.3, T.book + 1.3) }); } },
      { at: T.writeOne, name: '"Write one terrible sentence": the screen types it: "It was a Tuesday."', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 520 },
        draw(c) { const t = c.t; YC.ground(c, 'sky'); MON.card(c, 'typedLine', { x: 960, y: 520, scale: 1.05, k: 1, text: SENT, type: seg(t, T.writeOne + 0.5, T.sentence + 0.5), time: t }); } },
      { at: T.notFit, name: '"Not get fit. Put your shoes on and walk to the gate.": the street; you walk to the front gate and touch it', in: MON.WIPE,
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 560, zoom: 1.1 });
          MON.street(c, {});
          // out of the front door and along the garden path to the gate (the kit's path; the stand-in walks straight)
          const wk = FILM.walk(t, T.shoesOn + 0.2, T.gate - 0.1, 0, 1000, { s: 0.85 }), p = MON.gatePath(c, 0.05 + 0.77 * wk.u);
          const touch = t > T.gate;
          MON.you(c, { x: p.x, y: p.y, s: p.s, face: 1, pose: wk.moving ? 'walk' : touch ? 'touch_gate' : 'stand', walk: wk.walk, expr: touch ? 'proud' : 'firm', look: [0.6, 0], turn: 0.2 });
          c.setFront('street', { gate: true });
        } },
      { at: T.two, name: '"Two, start ugly.": step 2', in: MON.WIPE,
        draw(c) { const t = c.t; YC.ground(c, 'mint'); MON.card(c, 'stepCard', Object.assign({ x: 960, y: 540, scale: 0.8, k: seg(t, T.two, T.two + 0.3), lit: 1, time: t }, STEPS[1])); } },
      { at: T.tonight, name: '"Tonight, in your pajamas.": the desk at night, you in pajamas, the notebook open', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 760, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 820, y: 520, zoom: 1.4 });
          atDesk(c, { tod: 'night' }, { outfit: 'pajamas', expr: t > T.pj ? 'concentrate' : 'tired', look: [0.5, 0.8], turn: 0.4, pose: 'sit' }, () => {
            const a = MON.anchor(c, 'desk', 'notebook'); notebookOpen(c.g, a.x + 40, a.y + 4, 1.0, t, { kind: 'scruffy', lines: seg(t, T.pj, T.uglyStarted) });
          });
        } },
      { at: T.uglyStarted, name: '"Ugly and started beats perfect and imaginary.": the scales: STARTED outweighs IMAGINARY', in: MON.WIPE,
        draw(c) { const t = c.t; YC.ground(c, 'cream'); MON.card(c, 'scales', { x: 960, y: 560, scale: 1, k: 1, tilt: -0.85 * ease.outBack(seg(t, T.beats - 0.1, T.beats + 0.5), 1.6), left: 'STARTED', right: 'IMAGINARY', leftItem: 'scruffy', rightItem: 'imaginary', time: t }); } },
      { at: T.threeStep, name: '"Three, make tomorrow start itself.": step 3', in: MON.WIPE,
        draw(c) { const t = c.t; YC.ground(c, 'mint'); MON.card(c, 'stepCard', Object.assign({ x: 960, y: 540, scale: 0.8, k: seg(t, T.threeStep, T.threeStep + 0.3), lit: 1, time: t }, STEPS[2])); } },
      { at: T.leave, name: '"Leave the notebook open on the desk, put the shoes by the door.": the notebook laid open; the camera pans; the shoes set by the door', in: MON.WIPE,
        draw(c) {
          const t = c.t, u = ease.inOutSine(seg(t, T.putShoes - 0.5, T.putShoes + 0.3));
          c.camera({ x: lerp(760, 1380, u), y: 620, zoom: 1.55 });
          // your teal trainers are the kit's (o.shoes: set down on the mat); the notebook drops open onto the desk
          const sk = ease.outCubic(seg(t, T.door - 0.4, T.door + 0.1)), kitShoes = MON.setOptHas('desk', 'shoes', 1, { tod: 'evening' });
          MON.desk(c, { tod: 'evening', shoes: kitShoes ? sk : 0 }); MON.deskFront(c, { tod: 'evening' });
          const nb = MON.anchor(c, 'desk', 'notebook'), sh = MON.anchor(c, 'desk', 'shoes');
          const nk = ease.outCubic(seg(t, T.desk - 0.5, T.desk)); if (nk > 0) notebookOpen(c.g, nb.x + 40, nb.y + 4 - 40 * (1 - nk), 1.0, t, { kind: 'new', text: SENT });
          if (!kitShoes && sk > 0) MON.prop(c.g, 'trainers', sh.x, sh.y - 60 * (1 - sk), 0.75, {});
          if (t > T.door - 0.6 && t < T.door + 0.6) MUM.finger(c.g, sh.x + 40, sh.y - 120, seg(t, T.door - 0.6, T.door - 0.3) * (1 - seg(t, T.door + 0.2, T.door + 0.6)), 0, 0.8);
        } },
      { at: T.easy, name: '"Make the next step easy.": a low step stone; you step onto it, easily', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          MON.card(c, 'stepStone', { x: 1100, y: 900, scale: 1, k: 1 });
          const st = ease.inOutSine(seg(t, T.easyWord, T.easyWord + 0.6));
          MON.you(c, { x: lerp(620, 1040, st), y: 985 - 70 * st - Math.sin(st * Math.PI) * 30, s: 0.95, face: 1, pose: st > 0 && st < 1 ? 'walk' : 'stand', walk: st * 2.4, expr: 'happy', look: [0.4, 0.3], turn: 0.2 });
        } },
      { at: T.see, name: '"See, you just started and nothing exploded.": by the gate you brace for a blast; nothing; one leaf drifts down', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 1120, y: 540, zoom: 1.2 });
          MON.street(c, {}); const p = MON.gatePath(c, 0.82);
          const brace = t > T.started - 0.1 && t < T.exploded + 0.6;
          MON.you(c, { x: p.x, y: p.y, s: p.s, face: 1, pose: brace ? 'brace' : 'stand', expr: brace ? 'squeeze' : t > T.exploded ? 'puzzled' : 'neutral', look: t > T.exploded + 0.6 ? [0.3, -0.8] : [0, 0], tremble: brace ? 1.2 : 0 });
          c.setFront('street', { gate: true });
          const lu = seg(t, T.exploded, T.next); if (lu > 0) MON.prop(c.g, 'leaf', p.x + 60 + Math.sin(lu * 9) * 90, lerp(240, p.y - 40, lu), 0.9, { a: Math.sin(lu * 9) * 0.8 });
        } },
    ],
  });
})();
