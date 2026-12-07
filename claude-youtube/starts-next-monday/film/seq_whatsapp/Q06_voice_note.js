/* Q06 · MESSAGE FOUR: THE VOICE NOTE ("Okay, back to it" to "Message five")
   "Okay, back to it": you sit up on the sofa, game face on. "the final boss is coming": the boss bar slams in, VOICE NOTE, 9:00, a long
   red health bar. MESSAGE 4: a 9:00 voice note lands in the thread. "Hello? Can you hear me? Hello?": Mum holds the phone flat in front of
   her face like a sandwich and shouts into it. "the first 40 seconds": the player crawls to 0:40. "Then there are sounds": her kitchen; a
   kettle whistles (steam), a door bangs shut (the frame jolts), Dad leans in through the door asking about rice (a rice-bowl bubble).
   "Then she talks": topic cards fly past her one by one (a wedding cake, a new car, a jacket, a sparkling tomato). "six topics, no breaks,
   one breath": the breath meter never dips. "Okay, bye bye bye bye bye": bye bubbles multiplying round her. "That alone is a minute": the
   player jumps a minute, the last minute ringed. "Anyway, call me": the Call me bubble bursts out again. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('okay back'));
  const { seg, ease, lerp, clamp } = FILM;
  const any = W('anyway');
  const T = {
    okay: W('okay back'), because: W('because the final'), final: W('final boss'), boss: W('boss'), coming: W('coming'), msg: W('message four'), voice: W('the voice note'), nine: W('nine minutes'),
    starts: W('it starts'), hello: W('hello'), helloEnd: Wend('hello'), can: W('can you hear'), canEnd: Wend('me', { after: W('can you hear') }), hello2: W('hello', 2), hello2End: Wend('hello', 2),
    first: W('that is the first'), forty: W('40'), seconds: W('seconds'), then: W('then there are'), sounds: W('sounds'), kettle: W('a kettle'), door: W('a door'), someone: W('someone in the'), asking: W('asking'), rice: W('rice'), riceEnd: Wend('rice'),
    then2: W('then she talks'), talks: W('talks'), cousin: W("your cousin's"), wedding: W('wedding'), neighbor: W("the neighbor's"), car: W('car'), why: W('why you should'), jacket: W('jacket'), tomato: W('a tomato'), still: W('still thinking'), about: Wend('about', { after: W('still thinking') }),
    six: W('six topics'), noBreaks: W('no breaks'), one: W('one breath'), breathEnd: Wend('breath'), ending: W('then the ending'), okay2: W('okay bye'),
    bye: [1, 2, 3, 4, 5].map(n => W('bye', n)), byeEnd: Wend('bye', 5), alone: W('that alone'), minute: W('a minute'), last: W('and the last line'), anyway: any, callme: W('call me', { after: any }), callEnd: Wend('me', { after: any }), next: FILM.W('message five'),
  };
  const TOPICS = [['cake', 'WEDDING', T.cousin], ['car', 'NEW CAR', T.neighbor], ['jacket', 'JACKET', T.why], ['tomato', 'TOMATO', T.tomato]];
  const DOOR = t => FILM.key(t, [[T.door - 0.3, 0.75], [T.door + 0.12, 0, 'inQuad'], [T.someone - 0.2, 0], [T.someone + 0.15, 0.85, 'outCubic']]);
  // shout lines from a point (a voice raised into the phone)
  function shout(g, hd, t, k) { if (k <= 0 || !hd) return; g.save(); g.lineCap = 'round'; g.globalAlpha = k; for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { const a = (sd > 0 ? 0 : Math.PI) + (i - 1) * 0.32 * sd + Math.sin(t * 20 + i) * 0.04, r0 = hd.r + 40, r1 = hd.r + 95 + 18 * Math.sin(t * 16 + i * 2), cy = hd.y + hd.r * 0.45; const p0 = [hd.x + Math.cos(a) * r0, cy + Math.sin(a) * r0 * 0.6], p1 = [hd.x + Math.cos(a) * r1, cy + Math.sin(a) * r1 * 0.6]; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.lineWidth = 9; g.strokeStyle = '#1c1c1c'; g.stroke(); g.lineWidth = 5; g.strokeStyle = '#FFFFFF'; g.stroke(); } g.restore(); }
  // the voice-note talk: her mouth moves through every topic (the narrator voices her)
  const TALK = [[T.then2, T.breathEnd]];

  FILM.seq({
    id: 'Q06', title: 'Message four: the voice note', chapter: 'Message four: the voice note', from: T.okay,
    sound(S) {
      S.bed('music_comedy_b', T.okay, T.next, { mood: 'the second comedy bed; a mock-epic boss sting, then back to bouncy' }); S.duck(T.then, T.then2, -8);
      S.cue('cushion_creak', T.okay + 0.2, { x: 840 }); S.cue('boss_slam', T.final, { x: 960 }); S.cue('boss_rumble', T.boss + 0.2, { x: 960 }); S.cue('boss_sting', T.coming, { x: 960 }); S.cue('gulp', T.coming + 0.5, { x: 840 });
      S.cue('msg_card', T.msg - 0.35 + 0.08, { x: 600 }); S.cue('msg_in', T.nine, { x: 1400 });
      S.cue('mic_bump', T.hello - 0.1, { x: 960 }); S.cue('mic_bump', T.hello2 - 0.1, { x: 960 }); S.cue('progress_tick', T.forty, { x: 960 });
      S.bed('kitchen_room', T.then, T.then2, { level: -28 }); S.cue('kettle_whistle', T.kettle + 0.15, { x: 400 }); S.cue('door_slam', T.door + 0.12, { x: 1700 }); S.cue('door_creak', T.someone - 0.2, { x: 1700 }); S.cue('rice_bubble', T.rice, { x: 1500 });
      TOPICS.forEach(([ic, l, tt]) => S.cue('card_whoosh', tt, { x: 1300 })); S.cue('sparkle', T.still, { x: 1300 });
      S.cue('meter_hold', T.six, { x: 1250 }); S.cue('tick', T.six + 0.1, { x: 1250 });
      T.bye.forEach(tb => S.cue('bye_pop', tb, { x: 1200 })); S.cue('chat_flurry', T.byeEnd + 0.1, { x: 960 });
      S.cue('fast_forward', T.minute, { x: 960 }); S.cue('alarm_short', T.callme, { x: 1400 });
    },
    shots: [
      { at: T.okay, name: '"Okay, back to it": you sit up on the sofa, game face on', in: 'cut', push: { from: 1.0, to: 1.06, x: 840, y: 360 },
        draw(c) { const t = c.t; c.camera({ x: 840, y: 470, zoom: 1.7 }); MUM.sofa(c, { tod: 'evening' }, { expr: 'firm', hold: 'phone_front', dy: -14 * seg(t, T.okay, T.okay + 0.3), turn: 0.05, look: [0.2, 0.5], nod: FILM.nod(t, [T.okay + 0.4]) * 0.5 }); } },
      { at: T.because, name: '"the final boss is coming": the boss bar slams in, VOICE NOTE, 9:00', in: { type: 'wipe', dir: 'down', color: '#E5534B' }, push: { from: 1.0, to: 1.08 },
        draw(c) {
          const t = c.t; c.camera({ x: 840, y: 520, zoom: 1.35 }); MUM.sofa(c, { tod: 'night' }, { hold: 'phone_front', expr: t > T.boss ? 'scared' : 'worried', turn: 0.1, look: [0.2, -0.9], tremble: t > T.coming ? 2.5 : 0, sweat: seg(t, T.boss, T.coming) }); c.reset(); const g = c.g; g.save(); g.globalCompositeOperation = 'screen'; for (let i = 0; i < 2; i++) { const gr = g.createRadialGradient(960, 1100, 50, 960, 1100, 900); gr.addColorStop(0, `rgba(229,83,75,${0.35 + 0.15 * Math.sin(t * 5)})`); gr.addColorStop(1, 'rgba(229,83,75,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); } g.restore();
          if (t > T.final) c.impact(T.final + 0.05, 0.35, 14); if (t > T.coming) c.impact(T.coming, 0.5, 8);
          MUM.card(c, 'bossBar', { x: 960, y: 170 + FILM.slide(t, T.final - 0.2, -500, 0.3, 'outBack'), scale: 0.92, label: 'VOICE NOTE', right: '9:00', hp: seg(t, T.final, T.coming + 0.4), k: t > T.final - 0.2 ? 1 : 0, time: t });
        } },
      { at: T.msg - 0.35, name: 'MESSAGE 4: a 9:00 voice note lands in the thread', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { MUM.msgShot(c, 4, { arrive: T.nine, clock: '7:30' }); } },
      { at: T.starts, name: '"Hello? Can you hear me? Hello?": Mum holds the phone flat like a sandwich and shouts into it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.08, x: 960, y: 380 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 450, zoom: 1.75 }); MUM.kitchen(c, {});
          const lines = [[T.hello, T.helloEnd], [T.can, T.canEnd], [T.hello2, T.hello2End]], on = lines.some(s => t >= s[0] && t < s[1] + 0.1);
          const m = MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: on ? 'shout' : null, expr: on ? 'concentrate' : 'neutral', turn: 0.05, look: [0, 0.5], talk: lines, nod: on ? 0.15 * Math.sin(t * 9) : 0 });
          MUM.kitchenFront(c, {});
          if (m.A) shout(c.g, MUM.head(m), t, on ? 1 : 0);
        } },
      { at: T.first, name: '"That is the first 40 seconds": the voice-note player crawls to 0:40 of 9:00', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; YC.ground(c, 'sky'); MUM.phone(c, 'voiceNote', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '7:31', t, durS: 540, progress: 40 / 540 * ease.inOutSine(seg(t, T.first, T.seconds + 0.2)) }); } },
      { at: T.then, name: '"Then there are sounds": Mum\'s kitchen, still talking into the phone', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; c.camera({ x: 1000, y: 540, zoom: 1.12 }); MUM.kitchen(c, { doorOpen: 0.75 }); MUM.fig(c, 'mum', { x: 1000, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_sandwich', vn: 'turn', expr: 'happy', look: [0, 0.5], talk: [[T.then, T.sounds + 0.4]] }); MUM.kitchenFront(c, {}); } },
      { at: T.kettle, name: '"A kettle": the kettle whistles, steam pouring from its spout', in: 'cut', push: { from: 1.0, to: 1.08, x: 700, y: 560 },
        draw(c) { const t = c.t, wk = seg(t, T.kettle + 0.1, T.kettle + 0.3); if (wk > 0) c.shake({ dx: Math.sin(t * 70) * 2 * wk, dy: 0 }); c.camera({ x: 520, y: 560, zoom: 2.5 }); const r = MUM.kitchen(c, { whistle: wk, t }); const k = r.anchors.kettle; if (!k.kit) MUM.steam(c.g, k.spout[0], k.spout[1], wk, t, 1.0); } },
      { at: T.door, name: '"a door": the kitchen door bangs shut, the frame jolts', in: 'cut',
        draw(c) { const t = c.t; if (t > T.door + 0.12) c.impact(T.door + 0.12, 0.35, 18); const d0 = MUM.KITCHEN.door; c.camera({ x: 1400, y: 520, zoom: 1.8 }); const kr = MUM.kitchen(c, { doorOpen: DOOR(t) }); const d = kr.anchors.door || d0;  } },
      { at: T.someone, name: '"someone in the background asking about rice": Dad leans in through the door, a rice-bowl bubble', in: 'cut', push: { from: 1.0, to: 1.05, x: 1400, y: 500 },
        draw(c) {
          const t = c.t; c.camera({ x: 1300, y: 520, zoom: 1.25 }); const r = MUM.kitchen(c, { doorOpen: DOOR(t) }); const d = r.anchors.door;
          const lean = ease.outCubic(seg(t, T.someone, T.someone + 0.5)), g = c.g;
          const pk = r.anchors.doorPeek; let dad;
          if (pk && MUM.povHas('pose', 'lean_in')) { const jamb = (r.anchors.door.x || 1431) + 121, DO = { y: pk.y, s: pk.s || 0.82, face: -1, pose: 'lean_in', expr: 'confused', look: [1, 0.1], talk: [T.asking, T.riceEnd] };
            const probe = MUM.fig(c, 'dad', Object.assign({ x: pk.x, alpha: 0, shadow: false }, DO)), fe = probe.A && probe.A.frameEdge ? probe.A.frameEdge[0] - pk.x : -50;
            dad = MUM.fig(c, 'dad', Object.assign({ x: jamb - fe + 120 * (1 - lean), frameX: jamb }, DO)); }
          else { g.save(); g.beginPath(); g.rect(1600, 100, 280 * (1 - 0.68 * DOOR(t)) + 2, 800); g.clip(); dad = MUM.fig(c, 'dad', { x: d.x + 60 - 90 * lean, y: d.y, s: d.s || 0.95, face: -1, pose: 'stand', rot: -0.16 * lean, expr: 'confused', turn: 0.4, look: [1, 0.1], talk: [T.asking, T.riceEnd] }); g.restore(); }
          MUM.fig(c, 'mum', { x: 1000, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: 'turn', expr: 'happy', turn: 0.3, look: [0.3, 0.4], talk: [[T.someone, T.riceEnd + 0.3]] }); MUM.kitchenFront(c, {});
          const st = FILM.pop(t, T.rice, 0.3); if (st.on && dad.A) { const hd = MUM.head(dad); GFX.at(g, hd.x + hd.r * 2.3, hd.y - hd.r * 1.0, { sx: st.sx * 0.75, sy: st.sy * 0.75, a: st.a, on: st.on }, q => { q.beginPath(); q.moveTo(-70, 50); q.lineTo(-hd.r * 1.7, hd.r * 0.8); q.lineTo(-110, 10); q.closePath(); GFX.inked(q, '#FFFFFF', 6); GFX.rr(q, -150, -110, 300, 220, 100); GFX.inked(q, '#FFFFFF', 6); GFX.ricePot ? (q.save(), q.translate(0, 20), q.beginPath(), q.ellipse(0, 10, 90, 54, 0, 0, Math.PI), q.closePath(), GFX.inked(q, '#E37F78', 5), q.beginPath(), q.ellipse(0, 6, 92, 26, 0, 0, Math.PI * 2), GFX.inked(q, '#FFFFFF', 5), [[-40, -10], [0, -18], [36, -8], [-14, -26], [20, -30]].forEach(p => { q.beginPath(); q.ellipse(p[0], p[1] + 10, 12, 8, 0.4, 0, Math.PI * 2); GFX.inked(q, '#FFFDF5', 3); }), q.restore()) : 0; GFX.text(q, '?', 110, -60, { size: 64, weight: 900, color: '#D9443B' }); }); }
        } },
      { at: T.then2, name: '"Then she talks": topic cards fly past her one by one: a wedding cake, a new car, a jacket, a sparkling tomato', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t; MUM.softKitchen(c, 0.3, 9);
          MUM.fig(c, 'mum', { x: 470, y: 1300, s: 1.45, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: t > T.tomato ? 'lean' : 'wave', phase: (t * 1.1) % 1, expr: t > T.tomato ? 'delighted' : 'happy', turn: 0.3, look: [0.6, 0.2], talk: TALK });
          TOPICS.forEach(([ic, label, tt], i) => { const nx = i + 1 < TOPICS.length ? TOPICS[i + 1][2] : T.next; const kin = seg(t, tt - 0.05, tt + 0.4), kout = i < 3 ? seg(t, nx - 0.15, nx + 0.25) : 0; if (kin <= 0 || kout >= 1) return;
            const x = lerp(2400, 1300, ease.outCubic(kin)) - 900 * ease.inCubic(kout), y = 500 - 420 * ease.inCubic(kout) + Math.sin(t * 2 + i) * 8, sc = (i === 3 ? 1.45 : 1.35) * (1 - 0.4 * kout);
            MUM.card(c, 'topicCard', { x, y, scale: sc, icon: ic, label, k: 1, rot: (i % 2 ? 0.05 : -0.05) + kout * 0.3, time: t }); });
        } },
      { at: T.six, name: '"six topics, no breaks, one breath": the breath meter never dips', in: 'cut', push: { from: 1.0, to: 1.05 },
        draw(c) { const t = c.t; MUM.softKitchen(c, 0.3, 9); MUM.fig(c, 'mum', { x: 430, y: 1360, s: 1.55, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: 'wave', phase: (t * 1.4) % 1, expr: 'delighted', turn: 0.3, look: [0.6, 0.2], talk: TALK }); MUM.card(c, 'breathMeter', { x: 1300, y: 560, scale: 1.0, level: 1, n: 1 + 5 * seg(t, T.six - 0.1, T.six + 0.5), k: seg(t, T.six - 0.05, T.six + 0.35), time: t }); } },
      { at: T.ending, name: '"Okay, bye, bye, bye, bye, bye": bye bubbles multiplying round her', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.06, x: 960, y: 420 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 470, zoom: 1.5 }); MUM.kitchen(c, {}); const m = MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: t > T.bye[0] - 0.2 ? 'bye' : null, phase: (t * 3.2) % 1, expr: 'delighted', turn: 0.1, look: [0, 0.4], talk: [[T.okay2, T.byeEnd]] }); MUM.kitchenFront(c, {});
          c.reset(); const R = FILM.rng('byes'), n = t < T.bye[0] ? 0 : Math.min(26, T.bye.filter(b => t >= b).length + Math.floor(Math.max(0, t - T.byeEnd) * 14));
          for (let i = 0; i < n; i++) { let x, y; do { x = 160 + R() * 1600; y = 120 + R() * 860; } while (Math.abs(x - 960) < 330 && y < 700); const tb = i < 5 ? T.bye[i] : T.byeEnd + (i - 5) / 14; const st = FILM.pop(t, tb, 0.25); GFX.at(c.g, x, y, st, q => MUM.word(q, 0, 0, 0.85 + (i % 3) * 0.15, 'bye', null, { fill: ['#FFFFFF', '#FFF0C2', '#FFE3E8'][i % 3] })); }
        } },
      { at: T.alone, name: '"That alone is a minute": the player jumps a minute, the last minute ringed', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; YC.ground(c, 'sky'); MUM.phone(c, 'voiceNote', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '7:39', t, durS: 540, progress: (lerp(472, 532, ease.outCubic(seg(t, T.minute, T.minute + 0.35))) + (t - T.alone) * 0.9) / 540, mark: [472 / 540, 532 / 540], markK: seg(t, T.minute + 0.2, T.minute + 0.6), markLabel: 'bye × 100' }); } },
      { at: T.last, name: '"And the last line? Anyway, call me.": Mum, phone held like a sandwich, signs off; the Call me bubble bursts out beside her', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.06, x: 900, y: 400 },
        draw(c) {
          const t = c.t; c.camera({ x: 1000, y: 450, zoom: 1.55 }); MUM.kitchen(c, {});
          const m = MUM.fig(c, 'mum', { x: 820, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_sandwich', vn: t > T.callme ? null : 'lean', expr: t > T.callme ? 'cheeky' : 'happy', turn: 0.15, look: [0.3, 0.3], talk: [T.anyway, T.callEnd], nod: FILM.nod(t, [T.anyway + 0.1]) * 0.4 });
          MUM.kitchenFront(c, {}); c.reset();
          const st = FILM.pop(t, T.callme, 0.34); if (st.on) { c.impact(T.callme, 0.3, 10); const hd = MUM.head(m), mx = (hd.x - 1000) * 1.55 + 960, my = (hd.y - 450) * 1.55 + 540; GFX.at(c.g, 1430, 330, st, q => { MUM.word(q, 0, 0, 1.7, 'Call me', [mx + hd.r * 1.55 + 40 - 1430, my - 1430 * 0 - 330 + 40], { fill: '#FFFFFF', color: '#D9443B' }); }); }
        } },
    ],
  });
})();
