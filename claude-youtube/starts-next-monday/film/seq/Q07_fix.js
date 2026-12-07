/* Q07 · THE FIX: THREE STEPS ("So here is the fix" to "nothing exploded")
   Fix round (review 1: no person for 9 s and 13 s, cards on plain ground, titles before their words). You act every step in your own
   flat; the three steps are a small tracker in the corner (numbers first, each title on its spoken word, done steps ticked).
   "So here is the fix": your desk in the evening, you at the laptop. "Three steps. Today.": the numbers slide into the corner; TODAY.
   "One. Shrink it to 10 minutes.": SHRINK IT; the 10:00 timer lands on the desk and ticks. "Not write the book": the huge WRITE THE BOOK
   block looms on the desk, you lean away; it shrinks to a small 10 MIN cube. "Write one terrible sentence": you lean in and type; "It was
   a Tuesday." types itself in the corner. "Not get fit. Put your shoes on and walk to the gate.": your front garden; you walk to the gate
   and touch it. "Two, start ugly.": night; you shuffle in in your pajamas with the scruffy notebook (START UGLY). "Tonight, in your
   pajamas.": at the desk, you scribble in it. "Ugly and started beats perfect and imaginary.": you beside the scales; STARTED drops, you
   cheer. "Three, make tomorrow start itself.": you by the desk with the notebook (SET UP TOMORROW). "Leave the notebook open on the desk,
   put the shoes by the door.": you lay it open on the desk; at the door you crouch and set your trainers on the mat. "Make the next step
   easy.": morning, the garden path: you step up onto a low step stone. "See, you just started and nothing exploded.": by the gate you
   brace for a blast; nothing; one leaf drifts down. Quiet. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('so here is the fix'));
  const { seg, ease, lerp, clamp } = FILM;
  const { rr, inked, text } = GFX;
  const T = {
    fix: W('so here is the fix'), three: W('three steps'), today: W('today'), one: W('one', { after: W('today') }), shrink: W('shrink'), ten: W('10 minutes'),
    notWrite: W('not write the book'), book: W('book'), writeOne: W('write one terrible'), sentence: W('sentence'), notFit: W('not get fit'), shoesOn: W('put your shoes on'),
    walk: W('walk to the gate'), gate: W('gate'), two: W('two start ugly'), startUgly: W('start ugly'), tonight: W('tonight'), pj: W('pajamas'), uglyStarted: W('ugly and started'),
    beats: W('beats'), perfect: W('perfect and imaginary'), imaginary: W('imaginary'), threeStep: W('three make'), make: W('make tomorrow'), itself: W('itself'),
    leave: W('leave the notebook'), desk: W('desk'), putShoes: W('put the shoes'), door: W('door'), easy: W('make the next step easy'), easyWord: W('easy'),
    see: W('see you just'), started: W('you just started'), nothing: W('nothing exploded'), exploded: W('exploded'), next: FILM.W('now monday you'),
  };
  const SENT = 'It was a Tuesday.';
  // the shrink and the typing run in one desk shot (review 1: the block shrank for 0.5 s)
  const SHRINK0 = T.book + 0.05, SHRINK1 = T.book + 1.0, TYPE0 = T.writeOne + 0.45, TYPE1 = T.sentence + 0.6;
  // the trainers set on the mat (the kit desk's o.shoes) as your hands come down
  const SHOES0 = T.door - 0.3, SHOES1 = T.door + 0.05;

  // ---- the three steps: a tracker in a corner over the shot (screen space). Numbers slide in on "Three steps"; the current step is lit
  // and a little bigger; its title sits in a pill under the numbers from the word it is spoken on; done steps get a tick.
  const STEPS = [{ title: 'SHRINK IT', col: '#3FA7A0', lit: T.one, word: T.shrink }, { title: 'START UGLY', col: '#E5933B', lit: T.two, word: T.startUgly },
    { title: 'SET UP TOMORROW', col: '#7A6BC2', lit: T.threeStep, word: T.make }];
  const curStep = t => (t >= T.threeStep ? 3 : t >= T.two ? 2 : t >= T.one ? 1 : 0);
  function tracker(c, o) {
    o = o || {}; const t = c.t, g = c.g, right = o.corner === 'tr', out = seg(t, T.see - 0.35, T.see); if (out >= 1) return;
    c.screen(); g.save(); g.globalAlpha *= 1 - out; g.lineJoin = 'round'; g.lineCap = 'round';
    const R = 44, gap = 108, x0 = right ? 1920 - 56 - R - 2 * gap : 56 + R, y0 = 60 + R, cur = curStep(t);
    for (let i = 0; i < 3; i++) {
      const kin = ease.outBack(seg(t, T.three + 0.1 + i * 0.15, T.three + 0.45 + i * 0.15), 1.6); if (kin <= 0) continue;
      const st = STEPS[i], n = i + 1, lit = cur === n, done = cur > n, pop = lit ? 1 + 0.16 * ease.outBack(seg(t, st.lit, st.lit + 0.35), 2) : 1;
      const x = x0 + i * gap, y = y0 - (1 - kin) * 140;
      g.save(); g.translate(x, y); g.scale(pop, pop);
      g.beginPath(); g.arc(4, 6, R, 0, Math.PI * 2); g.fillStyle = 'rgba(40,24,16,0.25)'; g.fill();
      g.beginPath(); g.arc(0, 0, R, 0, Math.PI * 2); inked(g, lit || done ? st.col : '#FFF1D6', 6);
      if (done) { g.beginPath(); g.moveTo(-18, 2); g.lineTo(-5, 16); g.lineTo(20, -14); g.lineWidth = 10; g.strokeStyle = '#FFFFFF'; g.stroke(); }
      else text(g, String(n), 0, 3, { size: 60, weight: 900, color: lit ? '#FFFFFF' : '#2B2A33' });
      g.restore();
    }
    // TODAY beside the numbers on "Today", gone when step one lights
    if (t >= T.today && t < T.one) { const k = ease.outCubic(seg(t, T.today, T.today + 0.35)), kout = seg(t, T.one - 0.3, T.one);
      g.save(); g.globalAlpha *= clamp(k * 2, 0, 1) * (1 - kout); const tx = right ? x0 - 150 : x0 + 2 * gap + R + 140; g.translate(tx + (1 - k) * (right ? -120 : 120), y0);
      rr(g, -118, -46, 236, 92, 46); inked(g, '#E5534B', 6); text(g, 'TODAY', 0, 3, { size: 60, weight: 900, color: '#FFFFFF', letter: 3 }); g.restore(); }
    // the current title, from its word until the next step lights
    if (cur > 0) { const st = STEPS[cur - 1], k = ease.outCubic(seg(t, st.word, st.word + 0.35));
      if (k > 0) { g.save(); g.font = `900 60px ${GFX.FONT || 'sans-serif'}`; const tw = g.measureText(st.title).width + 84, px = right ? 1920 - 56 - tw : 56, py = y0 + R + 26;
        g.globalAlpha *= clamp(k * 2, 0, 1); g.translate((1 - k) * (right ? 160 : -160), 0);
        rr(g, px + 6, py + 8, tw, 96, 26); g.fillStyle = 'rgba(40,24,16,0.25)'; g.fill(); rr(g, px, py, tw, 96, 26); inked(g, '#FFF1D6', 6);
        rr(g, px, py, 22, 96, 11); g.fillStyle = st.col; g.fill(); text(g, st.title, px + 22 + (tw - 22) / 2, py + 50, { size: 60, weight: 900, color: '#2B2A33' });
        g.restore(); } }
    g.restore(); c.reset();
  }

  // ---- you at the desk (seated behind it, the desk's front drawn over the knees); so: the desk options, fo: the figure options
  const seatFig = (c, so, fo) => { MON.desk(c, so); const a = MON.anchor(c, 'desk', 'seat');
    const f = MON.you(c, Object.assign({ x: a.x, y: 985, s: a.s || 1, seatAt: { x: a.x, y: a.y }, face: -1, pose: 'sit', view: 'side', expr: 'serene', look: [-0.3, 0.2], turn: 0.3 }, fo || {}));
    MON.deskFront(c, Object.assign({ parts: ['desk'] }, so)); return f; };
  // a seated "explaining" pose: the near hand up, counting
  const sitTalk = (fingerUp) => o => { const P = POV.POSES.sit(Object.assign({}, o, { view: 'side', turn: 0 }));
    return Object.assign(P, { head: { tilt: -0.04 }, armL: { a: -0.9 + (fingerUp ? -0.5 : 0), e: -1.6, hand: fingerUp ? 'point' : 'open', flip: -1, hrot: fingerUp ? -0.4 : 0.3 } }); };
  // seated, leaning back away from something
  const sitBack = o => Object.assign(POV.POSES.sit(Object.assign({}, o, { view: 'side', turn: 0 })), { lean: -0.12, head: { tilt: -0.08 } });
  const notebookOpen = (g, x, y, s, t, o) => { if (MON.has('notebookProp')) SETS.notebookProp(g, x, y, s, Object.assign({ open: true, time: t }, o || {})); else MON.prop(g, 'notebook', x, y - 60 * s, s, {}); };
  const dkS = y => (y - 400) / 565;
  // a body-space reach for a figure at (x, y) scale s, facing f, toward world (wx, wy); hipY: the pelvis height above the feet (body units)
  const reachTo = (x, y, s, f, wx, wy, hipY) => [(wx - x) * f / s, (wy - (y - (hipY == null ? 330 : hipY) * s)) / s];

  FILM.seq({
    id: 'Q07', title: 'The fix: three steps', chapter: 'The fix: three steps', from: T.fix,
    sound(S) {
      S.bed('music_sincere', T.fix, T.see, { mood: 'the music steadies: warm, sincere, a gentle pulse (piano and soft strings), a step forward on each number' });
      S.cue('whoosh', T.three, { x: 300 }); for (let i = 0; i < 3; i++) S.cue('card_slide', T.three + 0.1 + i * 0.15, { x: 100 + i * 108, what: 'a step number slides into the corner' }); S.cue('ding', T.today, { x: 560, what: 'TODAY' });
      S.cue('pop', T.one, { x: 100, what: 'step one lights in the corner' }); S.cue('tick', T.ten + 0.1, { x: 660, what: 'the timer lands on the desk and starts ticking (ticks under the next beats)' });
      S.cue('shrink_zip', SHRINK0, { x: 760, what: 'the huge block on the desk shrinks to a cube' }); S.cue('type_keys', TYPE0, { x: 960, what: 'you type one sentence' });
      S.cue('door_latch', T.notFit + 0.2, { x: 400 }); S.bed('footsteps', T.shoesOn, T.gate, { x: 900, what: 'trainers on the garden path' }); S.cue('gate_tap', T.gate + 0.25, { x: 1250, what: 'a hand on the gate' });
      S.cue('pop', T.two, { x: 200, what: 'step two lights in the corner' }); S.bed('room_night', T.two, T.uglyStarted, { mood: 'night at home: a lamp hum' }); S.cue('page_turn', T.pj + 0.2, { x: 800, what: 'you scribble in the scruffy notebook' });
      S.cue('scale_clunk', T.beats, { x: 1300, what: 'STARTED drops, the scales tip' });
      S.cue('pop', T.threeStep, { x: 310, what: 'step three lights in the corner' }); S.cue('notebook_set', T.desk, { x: 900, what: 'you lay the notebook open on the desk' }); S.cue('shoes_set', T.door + 0.1, { x: 1500, what: 'you set the trainers down on the mat' });
      S.cue('step_tap', T.easyWord + 0.2, { x: 960, what: 'one easy step up' });
      S.cue('tension_riser', T.started, { x: 960, what: 'a short braced riser that cuts to nothing' }); S.silence(T.nothing, T.next);
      S.cue('leaf_rustle', T.exploded + 0.2, { x: 1100, what: 'one leaf drifting down, in the quiet' });
    },
    shots: [
      { at: T.fix, name: '"So here is the fix": the music steadies; your desk in the evening, you at the laptop; you turn to us', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 900, y: 460 },
        draw(c) { const t = c.t; c.camera({ x: 860, y: 520, zoom: 1.15 });
          const look = seg(t, T.fix + 0.5, T.fix + 0.9);
          seatFig(c, { tod: 'evening', laptop: 'open', screen: 'blank', time: t }, { pose: look > 0.5 ? 'sit' : 'type_desk', phase: t, expr: 'serene', look: [lerp(-0.6, 0.1, look), lerp(0.3, 0, look)], turn: lerp(0.1, 0.35, look) });
          tracker(c); } },
      { at: T.three, name: '"Three steps. Today. One. Shrink it to 10 minutes.": closer at the desk; the three numbers slide into the corner, TODAY; step one lights, SHRINK IT on its word; the 10:00 timer lands on the desk and ticks', in: 'cut', push: { from: 1.0, to: 1.06, x: 1060, y: 420 },
        draw(c) { const t = c.t; c.camera({ x: 930, y: 470, zoom: 1.5 });
          const count = t > T.one && t < T.ten + 0.2;
          seatFig(c, { tod: 'evening', laptop: 'open', screen: 'blank', time: t }, { pose: sitTalk(count), expr: t > T.today ? (t > T.ten + 0.3 ? 'happy' : 'firm') : 'hopeful', look: t > T.ten + 0.3 ? [-0.8, 0.2] : [0.1, -0.1], turn: t > T.ten + 0.3 ? 0.1 : 0.4, nod: FILM.nod(t, [T.today + 0.1, T.one + 0.1]) * 0.5 });
          // the timer on the desk (left of the laptop), ticking from the moment it lands
          const lk = seg(t, T.ten, T.ten + 0.35); if (lk > 0) MON.card(c, 'timer', { x: 668, y: 470, scale: 0.36, k: lk, secs: 600 - Math.max(0, t - (T.ten + 0.35)), time: t, minText: 0 });
          tracker(c); } },
      { at: T.notWrite, name: '"Not write the book. Write one terrible sentence.": the huge WRITE THE BOOK block looms on the desk, you lean away; it shrinks to a small 10 MIN cube; you lean in and type; "It was a Tuesday." types itself in the corner', in: 'cut', push: { from: 1.0, to: 1.08, x: 1000, y: 470 },
        draw(c) { const t = c.t, g = c.g; c.camera({ x: 880, y: 470, zoom: 1.32 });
          const typing = t > T.writeOne + 0.2, k = seg(t, SHRINK0, SHRINK1);
          MON.desk(c, { tod: 'evening', laptop: 'open', typeK: seg(t, TYPE0, TYPE1), time: t });
          // the block sits on the desk's left end, big enough to loom over you, then shrinks to a cube
          MON.card(c, 'bigBlock', { x: 690, y: 610 - 410 * 0.62, scale: 0.62, k: seg(t, T.notWrite - 0.05, T.notWrite + 0.25), shrink: k, minText: 0 });
          const a = MON.anchor(c, 'desk', 'seat');
          MON.you(c, { x: a.x, y: 985, s: a.s || 1, seatAt: { x: a.x, y: a.y }, face: -1, pose: typing ? 'type_desk' : sitBack, view: 'side', phase: t,
            expr: typing ? 'concentrate' : (k > 0.6 ? 'amused' : 'worried'), look: typing ? [-0.6, 0.4] : [-0.8, -0.4], turn: typing ? 0.15 : 0.3 });
          MON.deskFront(c, { tod: 'evening', parts: ['desk'], laptop: 'open', typeK: seg(t, TYPE0, TYPE1), time: t });
          const tk = seg(t, T.writeOne + 0.1, T.writeOne + 0.4); if (tk > 0) { c.screen(); MON.card(c, 'typedLine', { x: 1490, y: 190, scale: 0.56, k: tk, text: SENT, type: seg(t, TYPE0, TYPE1), time: t, minText: 0 }); c.reset(); }
          tracker(c); } },
      { at: T.notFit, name: '"Not get fit. Put your shoes on and walk to the gate.": your front garden; you walk to the gate and touch it', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 1100, y: 560 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 560, zoom: 1.1 });
          MON.street(c, {});
          const wk = FILM.walk(t, T.shoesOn + 0.2, T.gate - 0.1, 0, 1000, { s: 0.85 }), p = MON.gatePath(c, 0.05 + 0.77 * wk.u);
          const touch = t > T.gate;
          MON.you(c, { x: p.x, y: p.y, s: p.s, face: 1, pose: wk.moving ? 'walk' : touch ? 'touch_gate' : 'stand', walk: wk.walk, expr: touch ? 'proud' : 'firm', look: [0.6, 0], turn: 0.2 });
          c.setFront('street', { gate: true });
          tracker(c, { corner: 'tr' });
        } },
      { at: T.two, name: '"Two, start ugly.": night; you shuffle in in your pajamas with the scruffy notebook; step two lights, START UGLY on its word', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 1100, y: 520 },
        draw(c) { const t = c.t; c.camera({ x: 1000, y: 540, zoom: 1.12 });
          MON.desk(c, { tod: 'night', time: t });
          const wk = FILM.walk(t, T.two + 0.1, T.startUgly + 1.0, 1640, 1230, { s: dkS(985) }), y = 985;
          MON.you(c, { x: wk.x, y, s: dkS(y), face: -1, pose: wk.moving ? 'walk' : 'stand', walk: wk.walk * 0.8, outfit: 'pajamas', hold: 'notebook', expr: t > T.startUgly + 0.4 ? 'cheeky' : 'tired', look: t > T.startUgly + 0.4 ? [0.3, -0.1] : [-0.5, 0.3], turn: t > T.startUgly + 0.4 ? 0.45 : 0.2 });
          tracker(c); } },
      { at: T.tonight, name: '"Tonight, in your pajamas.": at the desk at night, in your pajamas, you scribble in the scruffy notebook', in: 'cut', push: { from: 1.0, to: 1.06, x: 900, y: 520 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 520, zoom: 1.5 });
          const a = MON.anchor(c, 'desk', 'seat'), so = { tod: 'night', notebook: 'open', notebookKind: 'scruffy', lines: 0.25 + 0.75 * seg(t, T.pj, T.uglyStarted), time: t };
          seatFig(c, so, { pose: 'type_desk', phase: t * 0.6, reach: [228, -150], outfit: 'pajamas', expr: t > T.pj ? 'concentrate' : 'tired', look: [-0.9, 0.6], turn: 0.1 });
          tracker(c); } },
      { at: T.uglyStarted, name: '"Ugly and started beats perfect and imaginary.": you beside the scales in the night room; STARTED drops, the scales tip; you gasp, then cheer', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 900, y: 520 },
        draw(c) { const t = c.t, g = c.g;
          MON.soften(c, 'desk|night', q => { if (MON.has('desk')) SETS.desk(q, { tod: 'night' }); else { q.fillStyle = '#4A4466'; q.fillRect(0, 0, 1920, 1080); } }, 8, 0.08);
          const tip = ease.outBack(seg(t, T.beats - 0.1, T.beats + 0.5), 1.6);
          MON.card(c, 'scales', { x: 1290, y: 560, scale: 0.92, k: seg(t, T.uglyStarted - 0.1, T.uglyStarted + 0.25), tilt: -0.85 * tip, left: 'STARTED', right: 'IMAGINARY', leftItem: 'scruffy', rightItem: 'imaginary', time: t, minText: 0 });
          const gasp = t > T.beats && t < T.beats + 0.7, cheer = t >= T.beats + 0.7;
          MON.you(c, { x: 400, y: 1010, s: 0.86, face: 1, outfit: 'pajamas', pose: cheer ? (t > T.imaginary + 0.2 ? 'thumbs_up' : 'clap') : gasp ? 'hand_mouth' : 'think', phase: t * 1.5,
            expr: cheer ? 'delighted' : gasp ? 'surprised' : 'puzzled', look: [0.8, -0.1], turn: 0.3, nod: FILM.nod(t, [T.imaginary + 0.3]) * 0.4 });
          tracker(c); } },
      { at: T.threeStep, name: '"Three, make tomorrow start itself.": by the desk at night, you hold the notebook and look to the door; step three lights, SET UP TOMORROW on its word', in: MON.WIPE, push: { from: 1.0, to: 1.06, x: 1150, y: 500 },
        draw(c) { const t = c.t; c.camera({ x: 1080, y: 540, zoom: 1.2 });
          MON.desk(c, { tod: 'night', time: t });
          const toDoor = t > T.make + 0.2 && t < T.itself + 0.6;
          MON.you(c, { x: 1150, y: 985, s: dkS(985), face: toDoor ? 1 : -1, outfit: 'pajamas', pose: 'stand', hold: 'notebook', expr: t > T.itself ? 'firm' : 'hopeful', look: toDoor ? [0.8, -0.1] : [-0.4, 0.4], turn: 0.3, nod: FILM.nod(t, [T.itself + 0.1]) * 0.5 });
          tracker(c); } },
      { at: T.leave, name: '"Leave the notebook open on the desk,": you lay the notebook open on the desk with both hands', in: 'cut', push: { from: 1.0, to: 1.05, x: 900, y: 560 },
        draw(c) { const t = c.t, g = c.g; c.camera({ x: 930, y: 600, zoom: 1.4 });
          const placed = t >= T.desk;
          MON.desk(c, { tod: 'night', notebook: placed ? 'open' : false, notebookKind: 'scruffy', lines: 1, time: t });
          const x = lerp(1110, 1020, ease.inOutSine(seg(t, T.leave, T.leave + 0.8))), y = 985, s = dkS(y), nb = { x: 850, y: 606 };
          const rk = ease.inOutSine(seg(t, T.desk - 0.55, T.desk)) * (1 - ease.inOutSine(seg(t, T.desk + 0.15, T.desk + 0.6)));
          const reach = reachTo(x, y, s, -1, nb.x + 30, nb.y - 18);
          const f = MON.you(c, { x, y, s, face: -1, outfit: 'pajamas', pose: 'place_down', reach, reachK: 0.08 + 0.92 * rk, expr: placed ? 'proud' : 'concentrate', look: placed ? [0.2, 0] : [-0.6, 0.6], turn: placed ? 0.4 : 0.2 });
          // the notebook in your hands until it lies on the desk
          if (!placed && f && f.A && f.A.handL && f.A.handR) { const hx = (f.A.handL[0] + f.A.handR[0]) / 2, hy = (f.A.handL[1] + f.A.handR[1]) / 2;
            notebookOpen(g, lerp(hx - 40, nb.x, rk), lerp(hy + 20, nb.y, rk), 0.58, t, { kind: 'scruffy', lines: 1 }); }
          tracker(c); } },
      { at: T.putShoes, name: '"put the shoes by the door.": at the door you crouch and set your trainers on the mat', in: 'cut', push: { from: 1.0, to: 1.05, x: 1500, y: 640 },
        draw(c) { const t = c.t; c.camera({ x: 1440, y: 620, zoom: 1.45 });
          MON.desk(c, { tod: 'night', notebook: 'open', notebookKind: 'scruffy', lines: 1, shoes: ease.outCubic(seg(t, SHOES0 + 0.05, SHOES1)), time: t });
          const wk = FILM.walk(t, T.putShoes, SHOES0 - 0.35, 1270, 1420, { s: dkS(935) }), y = lerp(985, 935, wk.u), s = dkS(y);
          const ck = ease.inOutSine(seg(t, SHOES0 - 0.35, SHOES0)) * (1 - ease.inOutSine(seg(t, SHOES1 + 0.2, SHOES1 + 0.6)));
          const set = t >= SHOES0 + 0.05;
          MON.you(c, { x: wk.x, y, s, face: 1, outfit: 'pajamas', pose: wk.moving ? 'walk' : 'crouch_set', walk: wk.walk, reachK: ck, hold: set ? null : 'trainers',
            expr: t > SHOES1 + 0.3 ? 'proud' : 'concentrate', look: t > SHOES1 + 0.3 ? [-0.2, -0.2] : [0.6, 0.6], turn: t > SHOES1 + 0.3 ? 0.4 : 0.2 });
          tracker(c, { corner: 'tl' }); } },
      { at: T.easy, name: '"Make the next step easy.": morning, your garden path; you step up onto a low step stone, easily', in: MON.WIPE, push: { from: 1.0, to: 1.05, x: 960, y: 600 },
        draw(c) { const t = c.t; c.camera({ x: 900, y: 600, zoom: 1.25 });
          MON.street(c, {});
          const p0 = MON.gatePath(c, 0.12), p1 = MON.gatePath(c, 0.5), sx = p1.x + 60, sy = p1.y + 10, ss = p1.s * 0.42;
          MON.card(c, 'stepStone', { x: sx, y: sy, scale: ss, k: 1, minText: 0 });
          const wk = FILM.walk(t, T.easy + 0.1, T.easyWord, p0.x, p1.x - 170 * p1.s, { s: p1.s }), st = ease.inOutSine(seg(t, T.easyWord, T.easyWord + 0.55));
          const x = lerp(wk.x, sx, st), y = lerp(lerp(p0.y, p1.y, wk.u), sy - 30 * ss, st) - Math.sin(st * Math.PI) * 40 * p1.s;
          MON.you(c, { x, y, s: lerp(p0.s, p1.s, wk.u), face: 1, pose: wk.moving || (st > 0 && st < 1) ? 'walk' : (st >= 1 ? 'thumbs_up' : 'stand'), walk: wk.walk + st * 1.2, expr: st >= 1 ? 'proud' : 'happy', look: st >= 1 ? [-0.1, -0.1] : [0.5, 0.4], turn: 0.25 });
          c.setFront('street', { gate: true });
          tracker(c, { corner: 'tr' }); } },
      { at: T.see, name: '"See, you just started and nothing exploded.": by the gate you brace for a blast; nothing; one leaf drifts down', in: 'cut', push: { from: 1.0, to: 1.05, x: 1100, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 1120, y: 540, zoom: 1.2 });
          MON.street(c, {}); const p = MON.gatePath(c, 0.82);
          const brace = t > T.started - 0.1 && t < T.exploded + 0.6;
          MON.you(c, { x: p.x, y: p.y, s: p.s, face: 1, pose: brace ? 'brace' : 'stand', expr: brace ? 'squeeze' : t > T.exploded ? 'puzzled' : 'neutral', look: t > T.exploded + 0.6 ? [0.3, -0.8] : [0, 0], tremble: brace ? 1.2 : 0 });
          c.setFront('street', { gate: true });
          const lu = seg(t, T.exploded, T.next); if (lu > 0) MON.prop(c.g, 'leaf', p.x + 60 + Math.sin(lu * 9) * 90, lerp(240, p.y - 40, lu), 0.9, { a: Math.sin(lu * 9) * 0.8 });
          tracker(c, { corner: 'tr' });
        } },
    ],
  });
})();
