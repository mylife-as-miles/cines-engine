/* Q05 · A QUICK PAUSE ("Quick pause" to "Okay, back to it")
   The slump freezes, drained of colour, under a big pause sign. "If your mum has ever sent you a glitter rose": the rose on the phone;
   "subscribe": a red SUBSCRIBE sticker (generic, no logo) pressed by your finger. "Then forward this video to her": a little video card
   flies across Mum's kitchen into her phone; she lights up. "Do not send it to ten people or you will have bad luck": you wink. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('quick pause'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    quick: W('quick pause'), ifYour: W('if your mum'), glitter: W('glitter rose'), six: W('six in the'), subscribe: W('subscribe'), then: W('then forward'), forward: W('forward'),
    video: W('video'), her: W('her', { after: W('video') }), doNot: W('do not send'), ten: W('ten people'), luck: W('bad luck'), luckEnd: Wend('luck'), next: FILM.W('okay back'),
  };

  FILM.seq({
    id: 'Q05', title: 'A quick pause', chapter: 'A quick pause', from: T.quick,
    sound(S) {
      S.bed('music_comedy_b', T.quick, T.next, { mood: 'the bed paused on the freeze, back in on "subscribe"' }); S.duck(T.quick, T.ifYour, -8); S.cue('freeze_frame', T.quick, { x: 960 }); S.cue('pause_click', T.quick + 0.15, { x: 960 });
      S.cue('sparkle', T.glitter, { x: 600 }); S.cue('sticker_pop', T.subscribe - 0.6, { x: 1350 }); S.cue('button_press', T.subscribe + 0.1, { x: 1350 }); S.cue('ding', T.subscribe + 0.2, { x: 1350 });
      S.cue('whoosh', T.forward, { x: 700 }); S.cue('notify', T.her, { x: 1300 });
      S.cue('wink_ting', T.luck, { x: 900 });
    },
    shots: [
      { at: T.quick, name: '"Quick pause": the slump freezes, drained, under a big pause sign', in: 'cut',
        draw(c) {
          const t = c.t, g = c.g; const fr = FILM.cache('q05|freeze', q => { FILM.drawShotTime(q, T.quick - 0.06); });
          g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.filter = 'grayscale(0.85) brightness(0.9)'; g.drawImage(fr, 0, 0); g.filter = 'none'; g.fillStyle = 'rgba(60,70,100,0.25)'; g.fillRect(0, 0, 1920, 1080); g.restore();
          const st = FILM.pop(t, T.quick + 0.1, 0.34); GFX.at(g, 960, 520, st, q => { GFX.rr(q, -190, -190, 380, 380, 190); GFX.inked(q, 'rgba(255,255,255,0.95)', 8); for (const sd of [-1, 1]) { GFX.rr(q, sd * 60 - 32, -100, 64, 200, 20); GFX.inked(q, '#1c1c1c', 0); } });
        } },
      { at: T.ifYour, name: '"If your mum has ever sent you a glitter rose": the rose on the phone; "subscribe": your finger presses the SUBSCRIBE sticker', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t; YC.ground(c, 'rose');
          MUM.phone(c, 'image', { x: 560, y: 540, scale: 1, bg: false, img: 'rose', imgText: 1, contact: 'Mum', when: 'today, 6:00', time: '6:00', t, rot: -0.03 });
          const press = seg(t, T.subscribe, T.subscribe + 0.15) * (1 - seg(t, T.subscribe + 0.2, T.subscribe + 0.4)), done = seg(t, T.subscribe + 0.25, T.subscribe + 0.3);
          MUM.card(c, 'subscribeButton', { x: 1400, y: 480, scale: 0.88, k: seg(t, T.subscribe - 0.7, T.subscribe - 0.3), press, done, time: t });
          MUM.finger(c.g, 1420, 520, seg(t, T.subscribe - 0.45, T.subscribe - 0.05) * (1 - seg(t, T.subscribe + 0.7, T.subscribe + 1.0)), press, 1.0);
        } },
      { at: T.then, name: '"Then forward this video to her": a little video card flies across Mum\'s kitchen into her phone; she lights up', in: { type: 'wipe', dir: 'left' },
        draw(c) {
          const t = c.t; c.camera({ x: 1100, y: 520, zoom: 1.3 }); MUM.kitchen(c, {});
          const got = t > T.her; const m = MUM.fig(c, 'mum', { x: 1300, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_far', expr: got ? 'delighted' : 'concentrate', turn: 0.3, look: [0.6, -0.3] });
          MUM.kitchenFront(c, {});
          const u = ease.inOutCubic(seg(t, T.forward, T.her)), hand = m.A ? m.A.handR : [1180, 470];
          if (u < 1 && t > T.then) { const x0 = 560, y0 = 600, x = lerp(x0, hand[0], u), y = lerp(y0, hand[1], u) - Math.sin(u * Math.PI) * 260, s = lerp(1, 0.25, u * u), g = c.g;
            if (u > 0) GFX.speed(g, x, y + 100 * s, 200 * s, 1, t);
            g.save(); g.translate(x, y); g.rotate(-0.1 + u * 0.3); MUM.image(g, 'video', -210 * s, -150 * s, 420 * s, 300 * s, { t }); g.restore();
            if (u < 0.15) { const st = FILM.pop(t, T.then, 0.3); GFX.at(g, x0, y0 + 230, st, q => { GFX.rr(q, -120, -50, 240, 100, 50); GFX.inked(q, '#3A8594', 5); q.beginPath(); q.moveTo(-50, -10); q.lineTo(20, -10); q.lineTo(20, -32); q.lineTo(58, 0); q.lineTo(20, 32); q.lineTo(20, 10); q.lineTo(-50, 10); q.closePath(); GFX.inked(q, '#FFFFFF', 4); }); } }
          if (got) { const st = FILM.pop(t, T.her, 0.3); GFX.at(c.g, hand[0] + 60, hand[1] - 120, st, q => { GFX.notify(q, 0, 0, 1.3); }); }
        } },
      { at: T.doNot, name: '"Do not send it to ten people or you will have bad luck": you wink', in: 'cut', push: { from: 1.0, to: 1.06, x: 860, y: 330 },
        draw(c) { const t = c.t; c.camera({ x: 860, y: 430, zoom: 2.0 }); MUM.sofa(c, { tod: 'evening' }, { expr: t > T.luck - 0.1 ? 'cheeky' : 'smug', turn: 0.0, look: [0, 0], pose: 'sit_sofa', hold: t > T.ten ? 'peace' : null, nod: FILM.nod(t, [T.luck]) * 0.5 }); } },
    ],
  });
})();
