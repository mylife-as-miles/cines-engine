/* Q01 · MUM DISCOVERS THE APP (0 to "Message one")
   Mum in her kitchen, the new phone held at arm's length, reading glasses down, delighted; a tiny "Welcome!" screen beside it.
   "Your phone will never be the same again": your phone on the coffee table buzzes, then hops. "Stay with me": you flop onto the
   sofa. "the five messages every mum sends": five MESSAGE cards fan out; "the one that stops your heart": card 3 thumps red;
   "the one at the end that gets you": card 5 glows softly. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(0);
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    mum: W('your mum'), discovered: W('discovered'), app: W('whatsapp'), appEnd: Wend('whatsapp'), phone: W('your phone'), never: W('never'), same: W('same'), again: W('again'),
    stay: W('stay'), four: W('four'), see: W('you will see'), five: W('five'), messages: W('messages'), every: W('every mum'), sends: W('sends'),
    one: W('the one that'), stops: W('stops'), heart: W('heart'), and: W('and the one'), end: W('end'), gets: W('gets'), next: FILM.W('message one'),
  };

  FILM.seq({
    id: 'Q01', title: 'Mum discovers the app', chapter: 'Mum discovers the app', from: 0,
    sound(S) {
      S.bed('music_comedy_a', 0, T.next, { mood: 'warm, playful comedy bed: plucky strings, light shaker, a little marimba' });
      S.cue('app_welcome', T.discovered + 0.25, { x: 1500 });
      S.cue('buzz', T.phone + 0.1, { x: 1180 }); S.cue('phone_hop', T.never, { x: 1180 }); S.cue('phone_hop', T.same, { x: 1180 }); S.cue('notif_flood', T.same + 0.2, { x: 1180 });
      S.cue('sofa_flop', T.stay + 0.3, { x: 840 });
      S.cue('card_fan', T.five, { x: 960 }); S.cue('heartbeat', T.stops + 0.08, { x: 960 }); S.cue('heartbeat', T.stops + 0.62, { x: 960 }); S.cue('soft_glow', T.end, { x: 1350 });
    },
    shots: [
      { at: 0, name: 'Mum in her kitchen, the new phone at arm\'s length, delighted; a tiny Welcome! screen', push: { from: 1.0, to: 1.06, x: 960, y: 420 },
        draw(c) {
          const t = c.t; c.camera({ x: 1000, y: 500, zoom: 1.32 }); MUM.kitchen(c, {});
          const m = MUM.fig(c, 'mum', { x: 930, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_far', glassesDown: true, phoneScreen: (g, w, h) => { g.fillStyle = '#FFF4E3'; g.fillRect(-w, -h, 3 * w, 3 * h); if (SETS.chatIcon) SETS.chatIcon(g, w / 2, h * 0.4, Math.min(w, h) / 300, { t }); g.fillStyle = '#5B8FD9'; g.fillRect(w * 0.18, h * 0.72, w * 0.64, h * 0.1); }, expr: t > T.discovered ? 'delighted' : 'squint', turn: 0.25, look: [1, -0.4], nod: FILM.nod(t, [T.app]) * 0.3 });
          MUM.kitchenFront(c, {});
          c.reset();
          // the tiny screen beside the phone: a rounded screen card, its tail toward her hand
          const st = FILM.pop(t, T.discovered + 0.2, 0.36); if (st.on && m.A) {
            const ph = m.A.phone || m.A.handR, hx = ph[0], hy = ph[1]; const p = { x: (hx - 1000) * 1.32 + 960, y: (hy - 500) * 1.32 + 540 };
            GFX.at(c.g, 1560, 300, st, g => { const w = 470, h = 300; g.beginPath(); g.moveTo(-w / 2 + 30, h / 2 - 40); g.lineTo(p.x - 1560 + 26, p.y - 300 - 26); g.lineTo(-w / 2 + 120, h / 2 - 10); g.closePath(); GFX.inked(g, '#FFF4E3', 6);
              GFX.rr(g, -w / 2, -h / 2, w, h, 40); GFX.inked(g, '#FFF4E3', 6); GFX.text(g, 'Welcome!', 0, -24, { size: 92, weight: 900 }); GFX.text(g, 'Chat', 0, 70, { size: 56, weight: 800, color: '#3A8594' }); GFX.sparkles(g, 0, -10, 230, t, 6, '#F4BF54'); });
          }
        } },
      { at: T.phone, name: '"Your phone will never be the same again": your phone on the coffee table buzzes, then hops', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.08, x: 1180, y: 760 },
        draw(c) {
          const t = c.t; c.camera({ x: 1170, y: 740, zoom: 2.7 }); c.set('living', { tod: 'morning' }); c.setFront('living', { tod: 'morning' });
          const a = c.anchor('living', 'tablePhone'); const hop = t > T.never ? Math.abs(Math.sin((t - T.never) * 9)) * (t > T.same ? 46 : 26) : 0;
          const bz = t > T.phone ? 1 : 0, jx = bz ? Math.sin(t * 90) * 4 : 0;
          c.prop('phoneFlat', { x: a.x + jx, y: a.y - 6 - hop, s: 1.25, glow: 1 });
          if (bz) c.prop('buzz', { x: a.x, y: a.y - 14 - hop, rx: 95, t });
          // notifications popping up off it, faster and faster
          const n = t < T.never ? 0 : Math.floor((t - T.never) * 3.2 + (t > T.same ? (t - T.same) * 4 : 0));
          for (let i = 0; i < Math.min(n, 9); i++) { const R = FILM.rng('q01n' + i); const px = a.x - 150 + R() * 300, py = a.y - 90 - R() * 110; STAGE.notify(c, px, py, T.never + i * 0.28, ['chat', 'bell', 'chat', 'bell'][i % 4], { s: 0.8 }); }
        } },
      { at: T.stay, name: '"Stay with me for four minutes": you flop onto the sofa, settling in', in: 'cut', push: { from: 1.0, to: 1.05, x: 840, y: 520 },
        draw(c) {
          const t = c.t, u = seg(t, T.stay, T.stay + 0.36), drop = u < 1 ? -150 * (1 - ease.inQuad(u)) : 14 * Math.exp(-(t - T.stay - 0.36) * 9) * Math.sin((t - T.stay - 0.36) * 30);
          c.camera({ x: 820, y: 520, zoom: 1.55 });
          MUM.sofa(c, { tod: 'morning' }, { expr: t > T.stay + 0.4 ? 'happy' : 'surprised', dy: drop, turn: 0.15, look: [0.1, 0], nod: FILM.nod(t, [T.four]) * 0.4, hold: 'mug' });
        } },
      { at: T.see, name: 'you on the sofa at the left while the five MESSAGE cards fan out across the room; card 3 thumps ("stops your heart": you clutch your chest), card 5 blooms ("gets you": you soften)', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 700, y: 520 },
        draw(c) {
          const t = c.t, g = c.g; c.camera({ x: 1240, y: 520, zoom: 1.3 });
          const scared = t > T.stops && t < T.and, soft = t > T.end - 0.1;
          MUM.sofa(c, { tod: 'morning' }, { hold: t > T.stops ? 'phone_heart' : 'mug', expr: soft ? 'touched' : scared ? 'scared' : 'happy', turn: 0.35, look: [1, -0.35], tremble: scared && t < T.stops + 0.9 ? 2 : 0 });
          c.reset();
          for (let i = 0; i < 5; i++) {
            const k = seg(t, T.five + i * 0.16, T.five + i * 0.16 + 0.45), e = ease.outCubic(k), a = (i % 2 ? 0.035 : -0.035) * e;
            const glow = i === 4 ? seg(t, T.end - 0.1, T.end + 0.5) : 0, lift = -46 * ease.outBack(glow, 1.6);
            const x = lerp(1100, 900 + i * 195, e), y = lerp(300, 250 + i * 150, e) + lift;
            const th = i === 2 ? Math.max(t > T.stops + 0.08 ? Math.exp(-(t - T.stops - 0.08) * 7) : 0, t > T.stops + 0.62 ? Math.exp(-(t - T.stops - 0.62) * 7) : 0) : 0;
            if (glow > 0) { g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(x, y, 30, x, y, 380); gr.addColorStop(0, `rgba(255,214,120,${0.95 * glow})`); gr.addColorStop(0.45, `rgba(255,200,120,${0.45 * glow})`); gr.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = gr; g.fillRect(x - 400, y - 400, 800, 800); g.restore(); }
            g.save(); g.translate(x, y); g.rotate(a); g.scale(1 + 0.1 * th + 0.06 * glow, 1 + 0.1 * th + 0.06 * glow);
            MUM.raw(g, 'messageCard', { x: 0, y: 0, scale: 0.7, compact: true, n: i + 1, alarm: i === 2 && t > T.stops && t < T.stops + 1.3, thump: th, glow: i === 4 ? glow : 0, k, badgeK: 1, time: t }, t);
            g.restore();
            if (glow > 0) GFX.sparkles(g, x, y, 260, t, 9, '#FFFFFF');
          }
        } },
    ],
  });
})();
