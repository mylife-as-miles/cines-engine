/* Q08 · LET ME TRANSLATE ("But now" to "So, here is what to do")
   The TRANSLATE card: MUM to ENGLISH. "a second language hiding in all of this": Mum's thread scrolling, small hearts rising from every
   bubble. Then the flip bubbles, each turning on "means", Mum in her kitchen beside them (the glitter rose, the lemon water, call me, the
   nine-minute voice note). "She is learning a whole new world, at her age, just to reach you": Mum at her kitchen table at night, glasses
   on, her notebook of hand-written steps, practising with one finger; then her notebook close. "Every glittery, confusing, delightful
   message says the same thing": the messages gather into one heart; "I am thinking about you": it glows. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('but now'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    but: W('but now'), let: W('let me translate'), translate: W('translate'), because: W('because there is'), second: W('second language'), hiding: W('hiding'),
    rose: W('the glitter rose'), means1: W('means'), lemon: W('the lemon water'), means2: W('means', 2), callMe: W('call me with'), means3: W('means', 3), nine: W('and the 9'), means4: W('means', 4), weekend: Wend('weekend'),
    she: W('she is learning'), world: W('world'), age: W('at her age'), reach: W('reach you'), every: W('every glittery'), confusing: W('confusing'), delightful: W('delightful'), same: W('same thing'),
    iam: W('i am thinking'), am2: W('am thinking'), aboutYou: Wend('you', { after: W('i am thinking') }), next: FILM.W('so here is'),
  };
  // Mum in her kitchen at the left, a flip bubble at the right: a (her message) turns into b (what it means) at tf
  function flipShot(c, o) {
    const t = c.t, L = o.side === -1, cam = { x: o.camX || (L ? 760 : 1180), y: 470, zoom: o.zoom || 1.32 }; c.camera(cam); MUM.kitchen(c, { night: o.night || 0 });
    const m = MUM.fig(c, 'mum', Object.assign({ x: L ? 1170 : 760, y: 985, s: 1, face: L ? -1 : 1, pose: 'stand', expr: t > o.tf ? 'sweet' : 'happy', turn: 0.3, look: [0.7, -0.1] }, o.fig || {}));
    MUM.kitchenFront(c, { night: o.night || 0 }); c.reset();
    const sp = p => [(p[0] - cam.x) * cam.zoom + 960, (p[1] - cam.y) * cam.zoom + 540]; const mouth = m.A ? sp(m.A.mouth) : [500, 400];
    const bx = L ? 590 : 1330, by = 400, st = FILM.pop(t, c.shot.at + 0.15, 0.36);
    const hd = m.A ? MUM.head(m) : null, side = bx > mouth[0] ? 1 : -1, tip = hd ? [(hd.x - cam.x) * cam.zoom + 960 + side * hd.r * cam.zoom * 1.55, (hd.y - cam.y) * cam.zoom + 540 + hd.r * cam.zoom * 0.35] : mouth;
    GFX.at(c.g, bx, by, { s: st.s, a: st.a, on: st.on }, g => GFX.flipBubble(g, 0, 0, 900, 400, o.a, o.b, seg(t, o.tf, o.tf + 0.3), { size: o.size || 64, tailTo: [tip[0] - bx, tip[1] - by], fromFill: '#FFFFFF', toFill: '#FFE3E8', hearts: true }));
  }

  FILM.seq({
    id: 'Q08', title: 'Let me translate', chapter: 'Let me translate', from: T.but,
    sound(S) {
      S.bed('music_turn', T.but, T.next, { mood: 'the comedy bed thins to warm guitar and soft keys: the turn toward sincere' });
      S.cue('card_land', T.translate, { x: 960 }); S.cue('soft_chimes', T.hiding, { x: 960 });
      [T.means1, T.means2, T.means3, T.means4].forEach(tm => S.cue('flip', tm, { x: 1330 }));
      S.cue('pen_scratch', T.age, { x: 960 }); S.cue('tap', T.world, { x: 960 }); S.cue('tap', T.reach, { x: 960 });
      S.cue('gather_whoosh', T.every, { x: 960 }); S.cue('heart_glow', T.same, { x: 960 }); S.cue('heart_float', T.iam + 0.3, { x: 1040 });
    },
    shots: [
      { at: T.but, name: '"But now": Mum\'s screen, the paragraph gone, OK typed in its place', in: 'cut',
        draw(c) { MUM.deleteShot(c, MUM.DEL); } },
      { at: T.let, name: '"let me translate": the TRANSLATE card, MUM to ENGLISH', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05 },
        draw(c) { const t = c.t; MUM.softKitchen(c, 0.45, 12); MUM.card(c, 'translateCard', { x: 960, y: 540, scale: 1.0, from: 'MUM', to: 'ENGLISH', k: seg(t, T.translate - 0.2, T.translate + 0.3), time: t }); } },
      { at: T.because, name: '"a second language hiding in all of this": Mum\'s thread scrolling, small hearts rising from every bubble', in: 'cut',
        draw(c) {
          const t = c.t; c.camera({ x: 1120, y: 480, zoom: 1.5 }); MUM.sofa(c, { tod: 'night' }, MUM.read('touched', { blinks: [T.because + 1.2] })); c.reset();
          MUM.phone(c, 'thread', { x: 1340, y: 540, scale: 1, bg: false, contact: 'Mum', time: '21:45', t, messages: MUM.thread(5), scroll: 2400 * (1 - ease.inOutSine(seg(t, T.because + 0.3, T.rose - 0.3))) });
          const hk = seg(t, T.hiding, T.hiding + 0.6); if (hk > 0) for (let i = 0; i < 9; i++) { const u = ((t - T.hiding) * 0.5 + i / 9) % 1, x = 1100 + (i * 97) % 480, y = 900 - u * 800; c.g.save(); c.g.globalAlpha = hk * Math.sin(u * Math.PI); GFX.heart(c.g, x, y, 0.5 + (i % 3) * 0.12, '#E5534B'); c.g.restore(); }
        } },
      { at: T.rose, name: 'flip: "Good morning! Have a blessed day" means "I thought of you this morning"', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04 },
        draw(c) { flipShot(c, { a: 'Good morning! Have a blessed day', b: 'I thought of you this morning.', tf: T.means1, fig: { hold: 'phone_far' } }); } },
      { at: T.lemon, name: 'flip: "Warm lemon water cures everything" means "Please stay alive"', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { flipShot(c, { a: 'Warm lemon water cures EVERYTHING', b: 'Please stay alive.', tf: T.means2, side: -1, zoom: 1.45, size: 70, fig: { hold: 'lemon_water' } }); } },
      { at: T.callMe, name: 'flip: "Call me" means "I miss you and I don\'t know how to say it"', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { flipShot(c, { a: 'Call me', b: "I miss you and I don't know how to say it.", tf: T.means3, camX: 1200, zoom: 1.28, size: 72, fig: { hold: 'phone_ear', turn: 0.4 } }); } },
      { at: T.nine, name: 'flip: the nine-minute voice note means "I wanted you to hear my voice. I couldn\'t wait for the weekend."', in: 'cut', push: { from: 1.0, to: 1.05 },
        draw(c) { flipShot(c, { a: 'Voice note  9:00', b: "I wanted you to hear my voice. I couldn't wait for the weekend.", tf: T.means4, side: -1, zoom: 1.38, size: 60, fig: { hold: 'phone_sandwich' } }); } },
      { at: T.she, name: '"She is learning a whole new world": Mum at her kitchen table at night, glasses on, practising with one finger, her notebook beside her', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.06, x: 960, y: 450 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 540, zoom: 1.55 }); const KO = { night: 1, table: true, lamp: { x: 960, y: 520 } }; const r = MUM.kitchen(c, KO); const tb = r.anchors.table, seat = r.anchors.tableSeat;
          if (seat) MUM.fig(c, 'mum', { x: seat.x, y: seat.y + 224, s: 1, seatAt: { x: seat.x, y: seat.y }, face: 1, pose: 'sit', hold: 'one_finger_type', phase: (t * 1.3) % 1, glassesDown: true, expr: 'concentrate', turn: 0.15, tint: r.tint });
          else MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'sit', seat: 96, hold: 'one_finger_type', phase: (t * 1.3) % 1, glassesDown: true, expr: 'concentrate', turn: 0.15, look: [0.3, 0.9], tint: '#D8D2F0', nod: 0.2 });
          MUM.kitchenFront(c, KO);
          // the notebook open on the table at her right hand (placed, not floating)
          const g = c.g; g.save(); g.translate(1190, tb.y - 6); g.transform(1, 0, -0.35, 0.42, 0, 0); GFX.rr(g, -150, -150, 300, 200, 10); GFX.inked(g, '#FFFDF4', 5); g.beginPath(); g.moveTo(0, -150); g.lineTo(0, 50); g.lineWidth = 4; g.strokeStyle = '#1c1c1c'; g.stroke(); for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-130, -110 + i * 40); g.lineTo(-20 - (i % 2) * 30, -110 + i * 40); g.moveTo(20, -110 + i * 40); g.lineTo(120 - (i % 3) * 25, -110 + i * 40); g.lineWidth = 5; g.strokeStyle = '#3E5E9E'; g.stroke(); } g.restore();
        } },
      { at: T.age, name: '"at her age, just to reach you": her notebook close, the steps in her handwriting, her finger on the phone', in: 'cut', push: { from: 1.0, to: 1.06, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; g.fillStyle = '#5B4334'; g.fillRect(0, 0, 1920, 1080); for (let y = 0; y < 1080; y += 90) { g.beginPath(); g.moveTo(0, y + 20); g.lineTo(1920, y); g.lineWidth = 3; g.strokeStyle = '#4C382B'; g.stroke(); }
          g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(900, 420, 40, 900, 420, 900); gr.addColorStop(0, 'rgba(255,200,120,0.5)'); gr.addColorStop(1, 'rgba(255,200,120,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); g.restore();
          MUM.card(c, 'notebook', { x: 960, y: 540, scale: 1.0, rot: -0.03, k: 1, page: 0.35 + 0.65 * seg(t, T.age, T.every - 0.3), lines: ['1. press the mic', '2. hold and talk', '3. let go = SENT', '4. heart = I love you'], time: t });
        } },
      { at: T.every, name: '"Every glittery, confusing, delightful message": the messages gather into one heart; "I am thinking about you": it glows', in: { type: 'wipe', dir: 'up' },
        draw(c) {
          const t = c.t, g = c.g; YC.ground(c, 'rose'); const u = ease.inOutCubic(seg(t, T.every, T.same + 0.3)), glow = seg(t, T.same - 0.1, T.same + 0.6);
          const heartPt = a => [960 + 16 * Math.pow(Math.sin(a), 3) * 26, 520 - (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * 26];
          if (glow > 0) { g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(960, 520, 50, 960, 520, 700); gr.addColorStop(0, `rgba(255,214,200,${0.8 * glow})`); gr.addColorStop(1, 'rgba(255,214,200,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); g.restore(); const st = 0.35 + 0.65 * ease.outBack(glow, 1.8), pul = 1 + 0.04 * Math.sin(t * 4), hs = 6.2 * st * pul; g.save(); g.translate(960, 470); g.beginPath(); g.moveTo(0, 34 * hs); g.bezierCurveTo(-62 * hs, -6 * hs, -40 * hs, -62 * hs, 0, -28 * hs); g.bezierCurveTo(40 * hs, -62 * hs, 62 * hs, -6 * hs, 0, 34 * hs); g.closePath(); GFX.inked(g, '#F06C9B', 6); g.restore(); }
          const ITEMS = [['img', 'rose'], ['img', 'lemon'], ['text', 'Call me'], ['voice', '9:00'], ['img', 'cat'], ['text', 'OK']], R = FILM.rng('gather');
          for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, end = heartPt(a), sx = R() * 1920, sy = R() * 1080, x = lerp(sx, end[0], u), y = lerp(sy, end[1], u); const it = ITEMS[i % ITEMS.length];
            g.save(); g.translate(x, y); g.rotate((1 - u) * (R() - 0.5) * 2); const s = lerp(0.9, 0.55, u) * (glow > 0 ? 1 - 0.3 * glow : 1); g.scale(s, s);
            if (it[0] === 'img') MUM.image(g, it[1], -70, -60, 140, 120, { t, text: 0 }); else if (it[0] === 'voice') { GFX.rr(g, -90, -40, 180, 80, 40); GFX.inked(g, '#FFFFFF', 5); GFX.text(g, '▶ 9:00', 0, 2, { size: 40, weight: 900, color: '#3A8594' }); } else { GFX.rr(g, -100, -40, 200, 80, 40); GFX.inked(g, '#FFFFFF', 5); GFX.text(g, it[1], 0, 2, { size: 44, weight: 900 }); }
            g.restore(); }
        } },
      { at: T.iam, name: '"I am thinking about you": Mum at her night table, smiling at her phone, a heart rising from it', in: { type: 'wipe', dir: 'right', color: '#C9B8DD' }, push: { from: 1.0, to: 1.07, x: 960, y: 450 },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 540, zoom: 1.55 }); const KO = { night: 1, table: true }; const r = MUM.kitchen(c, KO), seat = r.anchors.tableSeat;
          const m = seat ? MUM.fig(c, 'mum', { x: seat.x, y: seat.y + 224, s: 1, seatAt: { x: seat.x, y: seat.y }, face: 1, pose: 'sit', hold: 'phone_heart', expr: 'touched', tint: r.tint }) : null;
          MUM.kitchenFront(c, KO);
          const hk = seg(t, T.iam + 0.3, T.iam + 1.6), g = c.g; if (hk > 0) { g.save(); g.globalAlpha = Math.sin(hk * Math.PI); GFX.heart(g, 1180 + 30 * Math.sin(hk * 6), 600 - 260 * hk, 0.9 + 0.3 * hk, '#E5534B'); g.restore(); }
        } },
    ],
  });
})();
