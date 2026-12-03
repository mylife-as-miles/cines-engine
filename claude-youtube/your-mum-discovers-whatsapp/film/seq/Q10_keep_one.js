/* Q10 · KEEP ONE ("So your mum discovered WhatsApp" to "See you in the next one")
   You on the sofa in the evening, smiling at your phone. "full of roses, lemons, and call me": a gallery of her messages pops in over
   the softened room. "you would not trade a single one": you hug the phone. "what is the funniest message your mum has ever sent you?":
   the comment jar, a sample comment, cards dropping in. "See you in the next one": a wave. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('so your mum'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    so: W('so your mum'), discovered: W('discovered'), your: W('your phone is'), full: W('full'), roses: W('roses'), lemons: W('lemons'), callMe: W('and call me'), and: W('and you would'), trade: W('trade'), single: W('single one'),
    now: W('now tell me'), funniest: W('funniest'), sent: W('sent you'), drop: W('drop it'), collecting: W('collecting'), see: W('see you'), nextOne: W('next one'), end: Wend('one', { after: W('next one') }),
  };
  const TILES = [['img', 'rose', T.roses], ['img', 'cat', T.roses + 0.15], ['img', 'lemon', T.lemons], ['text', 'Call me', T.callMe], ['voice', '9:00', T.callMe + 0.35], ['text', 'OK', T.callMe + 0.6]];

  FILM.seq({
    id: 'Q10', title: 'Keep one', chapter: 'Keep one', from: T.so,
    sound(S) {
      S.bed('music_close', T.so, FILM.TOTAL, { mood: 'the closing take: warm, gentle, ending on its own chord on the end screen' });
      TILES.forEach(([k, v, tt]) => S.cue('soft_pop', tt, { x: 960 }));
      S.cue('hug_rustle', T.and + 0.2, { x: 840 }); [0, 1, 2, 3, 4, 5].forEach(i => S.cue('card_flick', T.funniest + 0.3 + i * 0.62, { x: 700 + i * 120 })); S.cue('whoosh_soft', T.see, { x: 700 });
    },
    shots: [
      { at: T.so, name: 'held on her 9:00 note and its star (the Keep one push-in, continued)', in: 'cut',
        draw(c) { MUM.keepOne(c, MUM.KEEP); } },
      { at: T.discovered, name: 'back to you on the sofa in the evening, a soft smile at your phone', in: 'cut', push: { from: 1.0, to: 1.06, x: 840, y: 400 },
        draw(c) { const t = c.t; c.camera({ x: 840, y: 480, zoom: 1.45 }); MUM.sofa(c, { tod: 'evening' }, MUM.read('touched', { blinks: [T.discovered + 0.6] })); } },
      { at: T.your, name: '"full of roses, lemons, and call me": a gallery of her messages over the softened room', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) {
          const t = c.t, g = c.g; c.camera({ x: 1180, y: 500, zoom: 1.4 }); MUM.sofa(c, { tod: 'evening' }, MUM.read('amused', { expr: t > T.roses - 0.1 ? 'happy' : 'amused', nod: 0.4 + 0.1 * Math.sin(t * 9) * seg(t, T.roses, T.roses + 0.2) }));
          c.reset(); g.save(); g.fillStyle = 'rgba(255,240,222,0.55)'; GFX.rr(g, 1010, 110, 880, 860, 40); g.fill(); g.restore();
          TILES.forEach(([kind, v, tt], i) => { const st0 = FILM.pop(t, tt, 0.34), st = Object.assign({}, st0, { sx: st0.sx * 0.62, sy: st0.sy * 0.62 }); const x = 1170 + (i % 2) * 290 + (i % 2 ? 0 : 0) + (Math.floor(i / 2) % 2) * 120, y = 250 + Math.floor(i / 2) * 290; GFX.at(g, x, y + Math.sin(t * 1.2 + i) * 6, Object.assign({}, st, { rot: ((i * 37) % 7 - 3) * 0.02 }), q => {
            GFX.rr(q, -215, -170, 430, 340, 28); q.fillStyle = 'rgba(70,32,16,0.2)'; q.translate(10, 12); q.fill(); q.translate(-10, -12); GFX.rr(q, -215, -170, 430, 340, 28); GFX.inked(q, '#FFFFFF', 6);
            if (kind === 'img') MUM.image(q, v, -195, -150, 390, 300, { t, text: 1 });
            else if (kind === 'voice') { q.beginPath(); q.ellipse(-120, 0, 50, 50, 0, 0, Math.PI * 2); GFX.inked(q, '#3A8594', 5); q.beginPath(); q.moveTo(-136, -26); q.lineTo(-96, 0); q.lineTo(-136, 26); q.closePath(); q.fillStyle = '#FFFFFF'; q.fill(); MUM.wave(q, -50, 0, 160, 80, 10, 0, 4); GFX.text(q, v, 130, 0, { size: 64, weight: 900 }); }
            else GFX.text(q, v, 0, 4, { size: 92, weight: 900, color: v === 'Call me' ? '#D9443B' : '#1c1c1c' }); }); });
        } },
      { at: T.and, name: '"you would not trade a single one": you hug the phone', in: 'cut', push: { from: 1.0, to: 1.08, x: 860, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 860, y: 470, zoom: 1.7 }); MUM.sofa(c, { tod: 'evening' }, { expr: t > T.trade ? 'serene' : 'sweet', hold: 'phone_heart', turn: 0.05, look: [0, 0] }); } },
      { at: T.now, name: '"what is the funniest message your mum has ever sent you? Drop it below": comments fly from your phone into the jar', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04 },
        draw(c) {
          const t = c.t, g = c.g; MUM.softLiving(c, 'evening', 0.45, 12);
          const f = MUM.you(c, Object.assign(MUM.read('amused'), { x: 330, y: 1010, s: 0.8, face: 1, pose: 'stand' })); const ph = f.A && (f.A.phone || f.A.handR) || [380, 620];
          const flights = [0, 1, 2, 3, 4, 5].map(i => T.funniest + 0.3 + i * 0.62), landed = flights.filter(tf => t > tf + 0.7).length;
          MUM.card(c, 'commentJar', { x: 1150, y: 560, scale: 0.95, n: 2 + landed, comment: 'My mum signs every message "Love, Mum"', name: 'a viewer', label: "MUM'S\nMESSAGES", k: seg(t, T.now, T.now + 0.45), time: t });
          flights.forEach((tf, i) => { const u = seg(t, tf, tf + 0.7); if (u <= 0 || u >= 1) return; const e = ease.inOutCubic(u), x = lerp(ph[0] + 40, 1480, e), y = lerp(ph[1] - 40, 300, e) - Math.sin(u * Math.PI) * 220;
            g.save(); g.translate(x, y); g.rotate(-0.3 + u * 0.8); g.scale(1 - 0.35 * u, 1 - 0.35 * u); GFX.rr(g, -70, -40, 140, 80, 16); GFX.inked(g, ['#FFFFFF', '#FFF0C2', '#FFE3E8'][i % 3], 5); for (let k = 0; k < 2; k++) { GFX.rr(g, -48, -16 + k * 26, k ? 60 : 96, 10, 5); g.fillStyle = '#B9C0C8'; g.fill(); } g.restore(); });
        } },
      { at: T.see, name: '"See you in the next one": you wave, small at the left of the softened room (the end screen begins)', in: { type: 'wipe', dir: 'left', color: '#C9B8DD' },
        draw(c) { MUM.endScreen(c, { waveUntil: T.end + 1.4 }); } },
    ],
  });
})();
