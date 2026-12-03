/* Q04 · MESSAGE THREE: CALL ME ("Message 3" to "Quick pause")
   MESSAGE 3 in red, beacons spinning; "Call me" lands in the thread. "Two words, call me": the phone, one bubble. "No question mark, no
   reason, no hi": three chips beside it struck out one by one. "your brain does the maths": you at the office, sums orbiting your head;
   four thought bubbles pop (a thermometer, a house on fire, a calendar, two gossips). "Your heart rate is now a sport": the heart
   monitor racing, BPM climbing, LIVE. The split call: you frantic at the office, Mum at her stove; her phone rings and shakes on the
   counter, she picks up, cheerful: "have you eaten?". "That was the emergency": you slump onto the desk. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('message 3'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    msg: W('message 3'), msg0: W('message', 1) - 0.35, dangerous: W('dangerous'), two: W('two words'), call: W('call me'), q: W('question mark'), reason: W('reason'), hi: W('high'), just: W('just call me'),
    brain: W('your brain'), maths: W('maths'), sick: W('someone sick'), house: W('the house on fire'), forget: W('did i forget'), tell: W('did someone tell'),
    heart: W('your heart rate'), sport: W('sport'), youCall: W('you call'), she: W('she picks'), picks: W('picks up'), says: W('she says'), have: W('have you eaten'), eaten: Wend('eaten'),
    that: W('that was it'), was2: W('that was the'), emergency: W('emergency'), next: FILM.W('quick pause'),
  };
  const SUMS = ['x²', '÷', '?!', 'π', '+', '%', '√', '=?'];
  function chip(g, x, y, label, k, strike) {
    if (k <= 0) return; g.save(); g.translate(x, y); const e = 0.35 + 0.65 * ease.outBack(clamp(k, 0, 1), 2.2); g.scale(e, e); g.globalAlpha *= clamp(k * 4, 0, 1);
    GFX.rr(g, -190, -78, 380, 156, 78); GFX.inked(g, '#FFFFFF', 6); GFX.text(g, label, 0, 4, { size: 84, weight: 900, color: strike > 0.5 ? '#6B7480' : '#1c1c1c' });
    if (strike > 0) { g.lineCap = 'round'; g.beginPath(); g.moveTo(-160, 40); g.lineTo(-160 + 320 * ease.outCubic(strike), 40 - 80 * ease.outCubic(strike)); g.lineWidth = 16; g.strokeStyle = '#1c1c1c'; g.stroke(); g.lineWidth = 8; g.strokeStyle = '#D9443B'; g.stroke(); }
    g.restore();
  }

  FILM.seq({
    id: 'Q04', title: 'Message three: call me', chapter: 'Message three: call me', from: T.msg0,
    sound(S) {
      S.bed('music_comedy_a', T.msg, T.next, { mood: 'the comedy bed with tension: a ticking pulse under the panic; stop-down on "have you eaten"' }); S.duck(T.have - 0.1, T.emergency + 0.6, -10);
      S.cue('msg_card', T.msg0 + 0.08, { x: 600 }); S.cue('alarm', T.msg + 0.3, { x: 600 }); S.cue('msg_in', T.dangerous, { x: 1400 });
      S.cue('msg_in', T.two, { x: 760 }); S.cue('strike', T.q + 0.3, { x: 1450 }); S.cue('strike', T.reason + 0.3, { x: 1450 }); S.cue('strike', T.hi + 0.25, { x: 1450 }); S.cue('thump', T.just + 0.3, { x: 760 });
      S.cue('thinking_whirr', T.brain, { x: 560 }); ['sick', 'house', 'forget', 'tell'].forEach((k, i) => S.cue('thought_pop', T[k], { x: [1150, 1600, 1150, 1600][i] }));
      S.cue('monitor_beeps', T.heart, { x: 960, n: 10 }); S.cue('referee_whistle', T.sport, { x: 960 }); S.cue('crowd_cheer', T.sport + 0.2, { x: 960 });
      S.cue('dial', T.youCall, { x: 480 }); S.cue('mobile_ring', T.youCall + 0.25, { x: 1440 }); S.cue('pickup', T.picks, { x: 1440 });
      S.cue('deflate', T.that, { x: 1300 }); S.cue('thud', T.emergency + 0.2, { x: 1300 });
    },
    shots: [
      { at: T.msg0, name: 'MESSAGE 3 in red, beacons spinning; "Call me" lands in the thread', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { MUM.msgShot(c, 3, { arrive: T.dangerous, clock: '11:04' }); } },
      { at: T.two, name: '"Two words, call me": one bubble; "no question mark, no reason, no hi": three chips struck out', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t; const pul = t > T.just ? 1 + 0.04 * Math.sin((t - T.just) * 14) * Math.exp(-(t - T.just) * 1.5) : 1;
          c.camera({ x: 760, y: 525, zoom: 1.5 }); c.set('office', { clock: '11:04' });
          MUM.you(c, Object.assign(MUM.read('puzzled'), { x: 373, y: 962, s: 1, face: 1, pose: 'stand', expr: t > T.hi ? 'worried' : 'confused', sweat: seg(t, T.just, T.just + 0.6) }));
          c.reset(); const g = c.g; g.save(); g.fillStyle = 'rgba(255,236,214,0.35)'; g.fillRect(700, 0, 1220, 1080); g.restore();
          MUM.phone(c, 'thread', { x: 1090, y: 540, scale: pul, bg: false, contact: 'Mum', time: '11:04', t, size: 96, messages: [{ who: 'mum', text: 'Call me', k: seg(t, T.call - 0.1, T.call + 0.3) }] });
          [['?', T.q], ['why', T.reason], ['hi', T.hi]].forEach(([l, tt], i) => chip(c.g, 1680, 290 + i * 250, l, seg(t, tt - 0.05, tt + 0.3), seg(t, tt + 0.3, tt + 0.6)));
        } },
      { at: T.brain, name: 'you at the office, sums orbiting your head; four thought bubbles pop: sick, the house on fire, a calendar, gossip', in: { type: 'wipe', dir: 'left' },
        draw(c) {
          const t = c.t, pull = ease.inOutCubic(seg(t, T.sick - 0.4, T.sick + 0.1));
          c.camera({ x: lerp(560, 900, pull), y: lerp(470, 530, pull), zoom: lerp(1.6, 1.2, pull) }); c.set('office', { clock: '11:05' });
          const f = MUM.you(c, { x: 520, y: 962, s: 1, face: 1, pose: 'stand', hold: 'phone_front', expr: t > T.sick ? 'scared' : 'worried', sweat: seg(t, T.sick, T.tell + 0.5), turn: 0.2, look: t > T.sick ? [0.8, -0.5] : [0.5, 0.6], tremble: t > T.house ? 2 : 0 });
          const hd = MUM.head(f), g = c.g, sk = 1 - seg(t, T.sick - 0.3, T.sick + 0.2);
          if (sk > 0 && t > T.brain) SUMS.forEach((s, i) => { const a = t * 1.6 + i / SUMS.length * Math.PI * 2, x = hd.x + Math.cos(a) * hd.r * 2.2, y = hd.y - hd.r * 0.15 + Math.sin(a) * hd.r * 0.75; if (Math.sin(a) > 0.2 && Math.abs(Math.cos(a)) < 0.5) return;
            g.save(); g.globalAlpha = sk * clamp((t - T.brain) * 3 - i * 0.2, 0, 1); GFX.text(g, s, x, y, { size: 64, weight: 900, color: '#3A8594', stroke: 10, strokeColor: '#FFFFFF' }); g.restore(); });
          c.reset(); const icons = [['thermometer', T.sick, 1180, 300], ['fire', T.house, 1620, 300], ['calendar', T.forget, 1180, 760], ['gossip', T.tell, 1620, 760]];
          icons.forEach(([ic, tt, x, y]) => { const k = seg(tt - 0.05, tt - 0.05, tt + 0.35) ; MUM.card(c, 'thoughtBubble', { x, y, scale: 0.78, icon: ic, k: seg(t, tt - 0.05, tt + 0.35), tail: [-(x - 640) * 0.35, (420 - y) * 0.35], time: t }); });
        } },
      { at: T.heart, name: '"Your heart rate is now a sport": the heart monitor racing, BPM climbing, LIVE', in: 'cut', push: { from: 1.0, to: 1.06 },
        draw(c) { const t = c.t; YC.ground(c, 'night'); MUM.card(c, 'heartMonitor', { x: 960, y: 560, scale: 1.12, bpm: lerp(84, 192, ease.outCubic(seg(t, T.heart, T.sport + 0.4))), scoreboard: t > T.sport - 0.05, record: seg(t, T.sport + 0.3, T.sport + 0.7), k: seg(t, T.heart, T.heart + 0.3), time: t }); if (t > T.sport) c.impact(T.sport, 0.35, 12); } },
      { at: T.youCall, name: 'the split call: you frantic at the office; Mum\'s phone rings on the counter, she picks up, cheerful: "have you eaten?"', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, up = t > T.picks;
          STAGE.call(c, (cc, r) => {
            STAGE.fit(cc, r, { x: 640, y: 500, zoom: 1.35 }); cc.set('office', { clock: '11:06' });
            MUM.you(cc, { x: 620, y: 962, s: 1, face: 1, pose: 'stand', hold: 'phone_ear', expr: up ? 'worried' : 'scared', sweat: 1, tremble: up ? 1.5 : 3.5, turn: 0.35, look: [1, 0] });
          }, (cc, r) => {
            STAGE.fit(cc, r, { x: 980, y: 520, zoom: 1.3 }); const kr = MUM.kitchen(cc, { stove: true, steam: 1 }); const sa = kr.anchors.stove || { x: 1000, y: 985 };
            const ring = !up && t > T.youCall + 0.25;
            MUM.fig(cc, 'mum', { x: sa.x, y: 985, s: 1, face: -1, pose: 'stand', hold: up ? 'phone_ear' : null, expr: up ? 'delighted' : 'neutral', turn: up ? 0.35 : 0.1, look: up ? [1, 0] : [0.6, 0.4], talk: [T.have, T.eaten] });
            MUM.kitchenFront(cc, { stove: true, steam: 1 });
            if (!up) { const px = sa.x + 230, py = 612, jx = ring ? Math.sin(t * 80) * 6 : 0; cc.prop('phoneFlat', { x: px + jx, y: py, s: 1.2, glow: ring ? 1 : 0 }); if (ring) { cc.prop('buzz', { x: px, y: py - 10, rx: 90, t }); const g = cc.g; g.save(); g.lineCap = 'round'; for (let i = 0; i < 3; i++) { const u = ((t * 2) + i / 3) % 1; g.globalAlpha = 1 - u; g.beginPath(); g.arc(px, py - 20, 60 + u * 120, -2.5, -0.6); g.lineWidth = 8; g.strokeStyle = '#1c1c1c'; g.stroke(); } g.restore(); } }
          }, { k: seg(t, T.youCall, T.youCall + 0.5) });
        } },
      { at: T.that, name: '"That was it. That was the emergency.": you slump down in your office chair', in: 'cut', push: { from: 1.0, to: 1.05, x: 1300, y: 560 },
        draw(c) {
          const t = c.t; c.camera({ x: 1280, y: 545, zoom: 1.2 }); c.set('office', { clock: '11:07', chair: true });
          const st = STAGE.sitAt(c, 'office', 'chair'), sl = ease.inOutCubic(seg(t, T.emergency - 0.1, T.emergency + 0.35));
          const ch = c.anchor('office', 'chair'), slump = sl > 0.5 && MUM.povHas('pose', 'slump_chair');
          MUM.you(c, slump ? { x: ch.x - 40, y: 962, s: 1, face: -1, seatAt: { x: ch.x - 40, y: ch.y }, pose: 'slump_chair', hold: 'phone_front', expr: 'tired_closed' } : Object.assign({}, st, { face: -1, pose: 'sit', expr: sl > 0.5 ? 'tired_closed' : 'deadpan', hold: 'phone_front', turn: 0.1, look: [0, 0.4], blinks: [T.that + 0.5] }));
          c.setFront('office', { chair: true });
          if (t > T.emergency + 0.25) c.impact(T.emergency + 0.25, 0.25, 8);
        } },
    ],
  });
})();
