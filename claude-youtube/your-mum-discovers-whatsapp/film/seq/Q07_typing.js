/* Q07 · MESSAGE FIVE: TYPING ("Message five" to "But now")
   MESSAGE 5: "typing…" appears at the top of Mum's thread. "It says typing for four minutes": the typing phone beside a timer counting
   to 4:00. "You wait. You sit up.": you on the sofa, sitting up straighter. "it is going to be big": you lean in, a big typing bubble
   pulsing beside you. "And finally, it arrives. One word. Okay.": the phone; the dots race, then a single bubble: OK. "Four minutes.
   For two letters.": you, flattened into the sofa. "Mum, what did you type and delete?": Mum's own screen, a long loving paragraph
   deleting itself letter by letter, then OK sent. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('message five'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    msg: W('message five'), msg0: W('message', 1) - 0.35, typing: W('mum is typing'), says: W('it says typing'), four: W('four minutes'), wait: W('you wait'), sit: W('you sit up'), whatever: W('whatever'), going: W('going to be'), big: W('big'),
    finally: W('and finally'), arrives: W('arrives'), one: W('one word'), okay: W('okay'), four2: W('four minutes', 2), two: W('for two letters'), letters: W('letters'), mumWhat: W('mum what did'), lettersCut: W('letters') + 0.2, del: W('delete'), delEnd: Wend('delete'), next: FILM.W('but now'),
  };
  // a big typing bubble (three dots pulsing), world (x, y), s scale, speed
  function dots(g, x, y, s, t, speed) { g.save(); g.translate(x, y); g.scale(s, s); GFX.rr(g, -170, -90, 340, 180, 90); GFX.inked(g, '#FFFFFF', 7);
    for (let i = 0; i < 3; i++) { const p = 0.5 + 0.5 * Math.sin(t * (speed || 7) - i * 0.9); g.beginPath(); g.ellipse(-80 + i * 80, -14 * p, 26 + 5 * p, 26 + 5 * p, 0, 0, Math.PI * 2); g.fillStyle = `rgba(58,133,148,${0.4 + 0.6 * p})`; g.fill(); } g.restore(); }

  // Mum's own screen: the paragraph held whole, then rubbed out with pauses on "I miss your voice." and "My darling, I am so proud of
  // you.", then OK typed in. The screen pushes in until the text fills the frame. Shared with Q08 (it runs on under "But now").
  const PARA = 'My darling, I am so proud of you. I miss your voice. I love you very much.';
  const L = PARA.length, KEEP2 = PARA.indexOf(' I love you'), KEEP1 = PARA.indexOf(' I miss');
  MUM.deleteShot = function (c, Td) {
    const t = c.t, del0 = Td.del0, rem = FILM.key(t, [[del0, L], [del0 + 0.4, KEEP2, 'linear'], [del0 + 0.8, KEEP2], [del0 + 1.2, KEEP1, 'linear'], [del0 + 1.6, KEEP1], [del0 + 2.1, 0, 'linear']]);
    const typed = seg(t, Td.ok, Td.ok + 0.3), z = lerp(1.05, 1.5, ease.inOutCubic(seg(t, Td.cut, Td.cut + 0.7)));
    YC.ground(c, 'lilac');
    MUM.phone(c, 'deleting', { x: 960, y: 540 + 66 * z * (z - 1) / 0.75, scale: z, bg: false, contact: 'My Son', avatar: 'son', t, text: PARA, del: 1 - rem / L, sent: t > Td.ok ? 'OK' : null, sentK: typed });
  };

  MUM.DEL = { cut: T.lettersCut, del0: T.lettersCut + 1.25, ok: FILM.W('but now') + 0.35 };
  FILM.seq({
    id: 'Q07', title: 'Message five: typing', chapter: 'Message five: typing', from: T.msg0,
    sound(S) {
      S.bed('music_comedy_a', T.msg, T.next, { mood: 'the comedy bed thinned to suspense while she types; it drops out on "Okay"' });
      S.cue('msg_card', T.msg0 + 0.08, { x: 600 }); S.cue('typing_blip', T.typing, { x: 1400 });
      S.bed('clock_tick_loop', T.four, T.wait + 0.3, { level: -22 }); S.cue('timer_ding', T.wait + 0.2, { x: 1400 });
      S.cue('cushion_creak', T.sit + 0.1, { x: 840 }); S.cue('suspense_riser', T.whatever, { x: 960 });
      S.cue('drum_roll', T.finally, { x: 960, until: T.okay }); S.cue('msg_in', T.okay, { x: 960 }); S.duck(T.one, T.okay + 0.6, -10);
      S.cue('deflate', T.four2, { x: 840 }); S.cue('sad_trombone', T.letters, { x: 840 });
      const D = MUM.DEL; S.cue('whoosh_soft', D.cut, { x: 960 }); [[0, 0.4], [0.8, 1.2], [1.6, 2.1]].forEach(([a, b]) => S.cue('keyboard_delete', D.del0 + a, { x: 960, until: D.del0 + b })); S.cue('key_tap', D.ok, { x: 960 }); S.cue('key_tap', D.ok + 0.15, { x: 960 });
    },
    shots: [
      { at: T.msg0, name: 'MESSAGE 5: "typing…" appears at the top of Mum\'s thread', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { MUM.msgShot(c, 5, { arrive: T.typing, clock: '21:40' }); } },
      { at: T.says, name: '"It says typing for four minutes": you on the sofa reading the dots, a stopwatch counting to 4:00 beside you', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 700, y: 420 },
        draw(c) {
          const t = c.t; c.camera({ x: 1000, y: 480, zoom: 1.45 }); MUM.sofa(c, { tod: 'evening' }, Object.assign(MUM.read('puzzled'), { blinks: [T.says + 0.9, T.four + 0.8] }));
          c.reset(); const sec = 240 * ease.inOutSine(seg(t, T.four, T.wait + 0.2)), st = FILM.pop(t, T.four - 0.25, 0.3); GFX.at(c.g, 1500, 380, st, g => GFX.timer(g, 0, 0, 2.2, sec, { color: '#F5A454' }));
        } },
      { at: T.wait, name: '"You wait. You sit up.": you on the sofa, sitting up straighter', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 840, y: 380 },
        draw(c) { const t = c.t, up = ease.outBack(seg(t, T.sit, T.sit + 0.35), 2); c.camera({ x: 840, y: 470, zoom: 1.65 }); MUM.sofa(c, { tod: 'evening' }, { expr: t > T.sit ? 'surprised' : 'neutral', hold: 'phone_front', dy: -26 * up, turn: 0.05, look: [0.2, 0.6], phoneGlow: 1, blinks: [T.wait + 0.3] }); } },
      { at: T.whatever, name: '"it is going to be big": you lean in, a big typing bubble pulsing beside you', in: 'cut', push: { from: 1.0, to: 1.12, x: 860, y: 360 },
        draw(c) { const t = c.t; c.camera({ x: 900, y: 450, zoom: 1.85 }); const f = MUM.sofa(c, { tod: 'evening' }, { expr: 'surprised', lean: ease.inOutCubic(seg(t, T.whatever, T.big)), turn: 0.1, look: [0.3, 0.7], phoneGlow: 1, faceOver: { eyes: { r: 1.15, pupil: 0.8 } } }); c.reset(); const hd = MUM.head(f), sx = (hd.x - 900) * 1.85 + 960, sy = (hd.y - 450) * 1.85 + 540, rr = hd.r * 1.85; const st = FILM.pop(t, T.whatever + 0.15, 0.36); GFX.at(c.g, Math.min(1560, sx + rr + 300), Math.max(250, sy - rr - 40), st, g => dots(g, 0, 0, 1.25 + 0.25 * seg(t, T.going, T.big + 0.3), t, 7 + 8 * seg(t, T.whatever, T.big))); } },
      { at: T.finally, name: '"And finally, it arrives. One word. OK.": over your shoulder, the dots race, then a single bubble: OK', in: { type: 'wipe', dir: 'up' }, push: { from: 1.0, to: 1.05, x: 1100, y: 600 },
        draw(c) {
          const t = c.t, ok = t > T.okay; MUM.softLiving(c, 'evening', 0.15, 6);
          MUM.phone(c, ok ? 'thread' : 'typing', { x: 1180, y: 560, scale: 1, bg: false, contact: 'Mum', time: '21:44', t: ok ? t : t * 2.2, messages: MUM.thread(4).concat(ok ? [{ who: 'mum', text: 'OK', k: seg(t, T.okay, T.okay + 0.35) }] : []) });
          // your head and shoulder from behind, at the left, your hand holding the phone's edge
          const g = c.g; MUM.you(c, { x: 500, y: 1800, s: 1.55, face: 1, pose: 'stand', view: 'back', turn: 1, shadow: false, nod: 0.15 * Math.sin(t * 0.7) });
          g.save(); g.translate(860, 1010); g.rotate(-0.5); GFX.rr(g, -70, 0, 150, 260, 60); GFX.inked(g, '#3A8594', 6); GFX.rr(g, -14, -76, 112, 118, 48); GFX.inked(g, '#FCEBCB', 6); g.restore();
        } },
      { at: T.four2, name: '"Four minutes. For two letters.": you, flattened into the sofa', in: 'cut',
        draw(c) {
          const t = c.t, g = c.g, sq = ease.outBack(seg(t, T.four2, T.letters + 0.3), 1.5); c.camera({ x: 840, y: 520, zoom: 1.5 }); c.set('living', { tod: 'evening' });
          const a = c.anchor('living', 'sofa_seat_r'); g.save(); g.translate(a.x, a.y + 30); g.scale(1 + 0.16 * sq, 1 - 0.34 * sq); g.translate(-a.x, -(a.y + 30));
          MUM.fig(c, 'you', { x: a.x, y: 990, s: a.s, seatAt: { x: a.x, y: a.y }, face: 1, pose: 'sit_sofa', expr: t > T.two ? 'tired' : 'deadpan', hold: 'phone_front', tint: ART.tintFor(c, 'living'), look: [0, 0.4] });
          g.restore(); c.setFront('living', { tod: 'evening' });
        } },
      { at: T.lettersCut, name: 'Mum\'s own screen: her long loving paragraph, held whole, pushes in to fill the frame; then it rubs itself out', in: { type: 'wipe', dir: 'right' },
        draw(c) { MUM.deleteShot(c, MUM.DEL); } },
    ],
  });
})();
