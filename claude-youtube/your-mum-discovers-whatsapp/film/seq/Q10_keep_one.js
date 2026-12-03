/* Q10 · KEEP ONE ("So your mum discovered WhatsApp" to "See you in the next one")
   You on the sofa in the evening, smiling at your phone. "full of roses, lemons, and call me": a gallery of her messages pops in over
   the softened room. "you would not trade a single one": you hug the phone. "what is the funniest message your mum has ever sent you?":
   the comment jar, a sample comment, cards dropping in. "See you in the next one": a wave. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('so your mum'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    so: W('so your mum'), your: W('your phone is'), full: W('full'), roses: W('roses'), lemons: W('lemons'), callMe: W('and call me'), and: W('and you would'), trade: W('trade'), single: W('single one'),
    now: W('now tell me'), funniest: W('funniest'), sent: W('sent you'), drop: W('drop it'), collecting: W('collecting'), see: W('see you'), nextOne: W('next one'), end: Wend('one', { after: W('next one') }),
  };
  const TILES = [['img', 'rose', T.roses], ['img', 'cat', T.roses + 0.15], ['img', 'lemon', T.lemons], ['text', 'Call me', T.callMe], ['voice', '9:00', T.callMe + 0.35], ['text', 'Okay', T.callMe + 0.6]];

  FILM.seq({
    id: 'Q10', title: 'Keep one', chapter: 'Keep one', from: T.so,
    sound(S) {
      S.bed('music_close', T.so, FILM.TOTAL, { mood: 'the closing take: warm, gentle, ending on its own chord on the end screen' });
      TILES.forEach(([k, v, tt]) => S.cue('soft_pop', tt, { x: 960 }));
      S.cue('hug_rustle', T.and + 0.2, { x: 840 }); S.cue('card_drop', T.drop, { x: 1300 }); S.cue('card_drop', T.collecting, { x: 1300 }); S.cue('whoosh_soft', T.see, { x: 700 });
    },
    shots: [
      { at: T.so, name: 'you on the sofa in the evening, smiling at your phone', in: { type: 'wipe', dir: 'right', color: '#C9B8DD' }, push: { from: 1.0, to: 1.07, x: 840, y: 400 },
        draw(c) { const t = c.t; c.camera({ x: 840, y: 480, zoom: 1.45 }); MUM.sofa(c, { tod: 'evening' }, { expr: 'happy', hold: 'phone_front', turn: 0.05, look: [0.2, 0.7], phoneGlow: 1 }); } },
      { at: T.your, name: '"full of roses, lemons, and call me": a gallery of her messages over the softened room', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) {
          const t = c.t, g = c.g; MUM.softLiving(c, 'evening', 0.42, 12);
          TILES.forEach(([kind, v, tt], i) => { const st = FILM.pop(t, tt, 0.34); const x = 470 + (i % 3) * 490, y = 330 + Math.floor(i / 3) * 420; GFX.at(g, x, y + Math.sin(t * 1.2 + i) * 6, Object.assign({}, st, { rot: ((i * 37) % 7 - 3) * 0.02 }), q => {
            GFX.rr(q, -215, -170, 430, 340, 28); q.fillStyle = 'rgba(70,32,16,0.2)'; q.translate(10, 12); q.fill(); q.translate(-10, -12); GFX.rr(q, -215, -170, 430, 340, 28); GFX.inked(q, '#FFFFFF', 6);
            if (kind === 'img') MUM.image(q, v, -195, -150, 390, 300, { t, text: 1 });
            else if (kind === 'voice') { q.beginPath(); q.ellipse(-120, 0, 50, 50, 0, 0, Math.PI * 2); GFX.inked(q, '#3A8594', 5); q.beginPath(); q.moveTo(-136, -26); q.lineTo(-96, 0); q.lineTo(-136, 26); q.closePath(); q.fillStyle = '#FFFFFF'; q.fill(); MUM.wave(q, -50, 0, 160, 80, 10, 0, 4); GFX.text(q, v, 130, 0, { size: 64, weight: 900 }); }
            else GFX.text(q, v, 0, 4, { size: 92, weight: 900, color: v === 'Call me' ? '#D9443B' : '#1c1c1c' }); }); });
        } },
      { at: T.and, name: '"you would not trade a single one": you hug the phone', in: 'cut', push: { from: 1.0, to: 1.08, x: 860, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 860, y: 470, zoom: 1.7 }); MUM.sofa(c, { tod: 'evening' }, { expr: t > T.trade ? 'serene' : 'sweet', hold: 'phone_heart', turn: 0.05, look: [0, 0] }); } },
      { at: T.now, name: '"what is the funniest message your mum has ever sent you? Drop it below": the comment jar, a sample comment, cards dropping in', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; MUM.softLiving(c, 'evening', 0.45, 12); MUM.card(c, 'commentJar', { x: 960, y: 560, scale: 1.0, n: 3 + 4 * seg(t, T.drop, T.see), comment: 'My mum signs every message "Love, Mum"', name: 'a viewer', label: "MUM'S\nMESSAGES", k: seg(t, T.now, T.now + 0.45), time: t }); } },
      { at: T.see, name: '"See you in the next one": a wave', in: 'cut', push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 560, zoom: 1.1 }); c.set('living', { tod: 'evening', table: false }); MUM.you(c, { x: 880, y: 990, s: 1, face: 1, pose: 'wave', expr: 'happy', turn: 0.05, look: [0, 0], tint: ART.tintFor(c, 'living') }); } },
    ],
  });
})();
