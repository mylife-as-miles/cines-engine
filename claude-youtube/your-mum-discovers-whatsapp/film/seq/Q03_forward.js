/* Q03 · MESSAGE TWO: THE FORWARD ("Message two" to "Message 3")
   MESSAGE 2: the forward lands in Mum's thread, forwarded ×999. The forward card: a lemon with a halo and sparkles; "Share with
   everyone you love": hearts float up. "Everything?": you, deadpan on the sofa. "Everything.": Mum nods, very serious, her glass of
   lemon water in hand. Last week's forward (LAST WEEK, a stormy lemon) beside this week's (THIS WEEK, the haloed lemon); last week's is
   struck out. "Same mum, same phone, different forward": Mum serene, sipping lemon water, the camera punching in on each beat. "And at
   the bottom": the chain letter slides up, SEND THIS TO 10 PEOPLE or BAD LUCK, a little black cat opening its yellow eyes. "Mum, I am not
   scared of bad luck. I am scared of 10 people.": you shrink as ten contact bubbles pop up around you. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('message two'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    msg: W('message two'), forwarded: W('forwarded'), tip: W('health tip'), drinking: W('drinking'), cures: W('cures'), everything: W('everything'), share: W('share'), love: W('love'),
    ev2: W('everything', 2), ev2End: Wend('everything', 2), ev3: W('everything', 3), ev3End: Wend('everything', 3), last: W('last week'), destroys: W('destroys'), stomach: W('stomach'),
    thisWeek: W('this week'), cures2: W('cures', 2), same: W('same mum'), same2: W('same phone'), different: W('different'), bottom: W('and at the bottom'), send: W('send this'),
    ten: W('10 people'), bad: W('bad luck'), mumI: W('mum i am'), notScared: W('not scared'), scared2: W('i am scared'), ten2: W('10', 2), people2: W('people', 2), end: Wend('people', 2), next: FILM.W('message 3'),
  };
  // ten contact bubbles round a point: coloured circles with an initial, popping in a ring from t0
  const CONTACTS = [['A', '#E37F78'], ['B', '#7BAFE1'], ['C', '#77CC81'], ['D', '#F4BF54'], ['E', '#B78BD8'], ['F', '#F5A454'], ['G', '#5FB8B0'], ['H', '#E9A0C0'], ['J', '#9AA8E0'], ['K', '#C9A66B']];
  function crowd(g, cx, cy, t, t0, rad) {
    CONTACTS.forEach(([l, col], i) => { const st = FILM.pop(t, t0 + i * 0.06, 0.3); if (!st.on) return; const a = -Math.PI * 0.95 + i / 9 * Math.PI * 1.9, r = rad + (i % 2) * 70, x = cx + Math.cos(a) * r * 1.25, y = cy + Math.sin(a) * r * 0.82 - 40;
      GFX.at(g, x + Math.sin(t * 2 + i) * 6, y + Math.cos(t * 2.3 + i) * 6, st, q => { GFX.rr(q, -62, -62, 124, 124, 62); GFX.inked(q, col, 6); GFX.text(q, l, 0, 4, { size: 70, weight: 900, color: '#FFFFFF' }); q.beginPath(); q.moveTo(30, 50); q.lineTo(54, 78); q.lineTo(54, 44); q.closePath(); GFX.inked(q, col, 5); }); });
  }

  FILM.seq({
    id: 'Q03', title: 'Message two: the forward', chapter: 'Message two: the forward', from: T.msg,
    sound(S) {
      S.bed('music_comedy_b', T.msg, T.next, { mood: 'the second comedy bed: bouncy bass, light percussion' });
      S.cue('msg_card', T.msg + 0.08, { x: 600 }); S.cue('msg_in', T.forwarded, { x: 1400 }); S.cue('card_whoosh', T.drinking, { x: 960 });
      S.cue('angelic_chord', T.cures, { x: 960 }); S.cue('sparkle', T.everything, { x: 960 }); S.cue('hearts_float', T.share, { x: 960 });
      S.cue('blink_beat', T.ev2End, { x: 960 }); S.cue('nod', T.ev3 + 0.1, { x: 800 });
      S.cue('card_land', T.last, { x: 560 }); S.cue('thunder_small', T.destroys, { x: 560 }); S.cue('card_land', T.thisWeek, { x: 1360 }); S.cue('strike', T.cures2, { x: 560 });
      S.cue('sip', T.same2, { x: 900 }); S.cue('sip', T.different + 0.3, { x: 900 });
      S.cue('scroll', T.bottom, { x: 960 }); S.cue('ominous_sting', T.bad, { x: 960 }); S.cue('cat_hiss', T.bad + 0.3, { x: 1340 });
      S.cue('contacts_pop', T.ten2, { x: 960 }); S.cue('shrink', T.people2 + 0.1, { x: 960 });
    },
    shots: [
      { at: T.msg, name: 'MESSAGE 2: the forward lands in Mum\'s thread, forwarded ×999', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { MUM.msgShot(c, 2, { arrive: T.forwarded, clock: '7:12' }); } },
      { at: T.drinking, name: 'the forward card: a lemon with a halo and sparkles; "share with everyone you love": hearts float up', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.06 },
        draw(c) {
          const t = c.t; c.camera({ x: 900, y: 500, zoom: 1.25 }); MUM.kitchen(c, {});
          MUM.fig(c, 'mum', { x: 560, y: 985, s: 1, face: 1, pose: 'stand', hold: 'one_finger_type', phase: t < T.share ? (t * 1.5) % 1 : 0.5, expr: t > T.cures ? 'proud_mum' : 'concentrate', turn: 0.25 });
          MUM.kitchenFront(c, {}); c.reset();
          MUM.card(c, 'forwardCard', { x: 1290, y: 560, scale: 0.7, kind: 'cure', k: seg(t, T.drinking, T.drinking + 0.45), time: t });
          const hk = seg(t, T.share, T.share + 0.3); if (hk > 0) for (let i = 0; i < 7; i++) { const u = ((t - T.share) * 0.45 + i / 7) % 1, x = 1290 + (i % 2 ? 1 : -1) * (330 + (i * 37) % 100), y = 1000 - u * 900; c.g.save(); c.g.globalAlpha = hk * Math.sin(u * Math.PI); GFX.heart(c.g, x + Math.sin(t * 3 + i) * 20, y, 0.9 + (i % 3) * 0.2, '#E5534B'); c.g.restore(); }
        } },
      { at: T.ev2, name: '"Everything?": you on the sofa, deadpan, the phone in hand', in: 'cut', push: { from: 1.0, to: 1.04, x: 840, y: 330 },
        draw(c) { const t = c.t, up = t > T.ev2 + 0.45; c.camera({ x: 860, y: 450, zoom: 1.9 }); MUM.sofa(c, { tod: 'evening' }, Object.assign(up ? { hold: MUM.povHas('holding', 'phone_read') ? 'phone_read' : 'phone_front', expr: 'deadpan', turn: 0.05, look: [0, 0] } : MUM.read('puzzled'), { talk: [T.ev2, T.ev2End], blinks: [T.ev2 + 0.4] })); } },
      { at: T.ev3, name: '"Everything.": Mum nods, very serious, her glass of lemon water in hand', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 360 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 420, zoom: 1.9 }); MUM.kitchen(c, {}); MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: -1, pose: 'stand', hold: 'lemon_water', expr: 'firm', turn: 0.05, look: [0, 0], talk: [T.ev3, T.ev3End], nod: FILM.nod(t, [T.ev3 + 0.1, T.ev3 + 0.5]) }); MUM.kitchenFront(c, {}); } },
      { at: T.last, name: 'last week\'s forward (a stormy lemon) beside this week\'s (the haloed lemon); last week\'s is struck out', in: { type: 'wipe', dir: 'left' },
        draw(c) {
          const t = c.t; c.camera({ x: 1240, y: 520, zoom: 1.3 }); MUM.sofa(c, { tod: 'evening' }, MUM.read(t > T.thisWeek ? 'puzzled' : 'amused', { blinks: [T.last + 1.0, T.thisWeek + 0.4] })); c.reset();
          const mv = ease.inOutCubic(seg(t, T.thisWeek - 0.1, T.thisWeek + 0.4)), angry = t > T.destroys && t < T.thisWeek ? 1 : 0;
          const jx = angry * 7 * Math.sin(t * 47), jr = angry * 0.025 * Math.sin(t * 31) + (t > T.destroys ? 0 : 0);
          if (t > T.stomach) { const st = FILM.pop(t, T.stomach, 0.3); GFX.at(c.g, lerp(1500, 1180, mv), 330, st, g => { GFX.text(g, '!', 0, 0, { size: 150, weight: 900, color: '#D9443B', stroke: 14, strokeColor: '#FFFFFF' }); }); }
          MUM.card(c, 'forwardCard', { x: lerp(1300, 1080, mv) + jx, y: 590, minText: 34, scale: lerp(0.56, 0.48, mv), rot: jr, kind: 'destroy', label: 'LAST WEEK', k: seg(t, T.last, T.last + 0.45), strike: seg(t, T.cures2, T.cures2 + 0.45), time: t });
          MUM.card(c, 'forwardCard', { x: lerp(2100, 1580, mv), y: 590, minText: 34, scale: 0.48, kind: 'cure', label: 'THIS WEEK', k: seg(t, T.thisWeek, T.thisWeek + 0.45), time: t });
        } },
      { at: T.same, name: '"Same mum, same phone, different forward": Mum serene, sipping lemon water; a punch-in on each beat', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, z = FILM.punch(t, [T.same + 0.05, T.same2 + 0.05, T.different + 0.05], 0.14, 0.3); c.camera({ x: 900, y: 470, zoom: 1.25 * z });
          MUM.kitchen(c, {}); MUM.fig(c, 'mum', { x: 900, y: 985, s: 1, face: 1, pose: 'stand', hold: 'lemon_water', sip: t > T.same2 - 0.2, expr: 'serene', turn: 0.2, look: [0.3, 0] }); MUM.kitchenFront(c, {});
        } },
      { at: T.bottom, name: '"And at the bottom": the chain letter slides up, SEND THIS TO 10 PEOPLE or BAD LUCK, a black cat opens its eyes', in: { type: 'wipe', dir: 'up' }, push: { from: 1.0, to: 1.07 },
        draw(c) {
          const t = c.t; c.camera({ x: 1240, y: 520, zoom: 1.3 }); MUM.sofa(c, { tod: 'night' }, MUM.read(t > T.bad ? 'puzzled' : 'amused', { expr: t > T.bad ? 'scared' : 'neutral', tremble: t > T.bad ? 2 : 0 })); c.reset();
          const dy = FILM.slide(t, T.bottom, 900, 0.6, 'outCubic');
          MUM.card(c, 'chainCard', { x: 1250, y: 520 + dy, scale: 0.85, k: 1, luck: seg(t, T.bad, T.bad + 0.3), sent: 10 * seg(t, T.ten, T.ten + 0.6), time: t });
          if (t > T.bad) c.impact(T.bad, 0.3, 10);
        } },
      { at: T.mumI, name: '"Mum, I am not scared of bad luck. I am scared of 10 people": you shrink as ten contact bubbles pop up round you', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 560, zoom: 1.12 }); c.set('living', { tod: 'evening', table: false });
          const sh = ease.inOutCubic(seg(t, T.ten2, T.end + 0.3)), scared = t > T.ten2 + 0.1;
          const f = MUM.you(c, { x: 960, y: 990, s: lerp(1, 0.72, sh), face: 1, pose: scared ? 'hands_clasped' : 'shrug', expr: scared ? 'scared' : 'smug', turn: scared ? 0.25 : 0.1, look: scared ? [0.6, -0.2] : [0, 0], talk: [T.mumI, T.end], tremble: scared ? 3 : 0, sweat: scared ? 0.8 : 0, tint: ART.tintFor(c, 'living') });
          crowd(c.g, 960, 540, t, T.ten2 - 0.1, 380);
        } },
    ],
  });
})();
