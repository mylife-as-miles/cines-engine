/* Q02 · MESSAGE ONE: THE ROSE ("Message one" to "Message two")
   MESSAGE 1 (the running gag: the card at the left, Mum's thread at the right gaining the rose). Six in the morning: the bedroom at
   dawn, the clock at 6:00, you asleep; the phone buzzes on the bedside table and you peel an eye open. The picture fills the phone:
   a sparkling pink rose, glitter falling past the phone's edges; then the 1998 word-art lands across the middle. Mum's phone: she sent
   it to you (SENT TO: My son, a tick), to the family group (it pings, the replies pop), and to a number she is not sure about.
   "That man is now very blessed": the stranger on the street beaming at his phone, glitter falling on him. "Tomorrow it comes again":
   the same bedroom at 6:00, the buzz, and a waving cat. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('message one'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    msg: W('message one'), msg0: W('message', 1) - 0.35, six: W('six'), morning: W('morning'), phone: W('your phone'), buzzes: W('buzzes'), picture: W('it is a picture'), sparkling: W('sparkling'), rose: W('rose'),
    glitter: W('glitter'), sky: W('sky'), fromSky: W('from the sky'), across: W('across'), font: W('font'), y1998: W('1998'), y1998End: W('1998') + 0.75, good: W('good morning'), have: W('have a blessed'), day: Wend('day'),
    she: W('she sent it to you'), you: W('you', { after: W('she sent it to you') + 0.4 }), sent2: W('she sent it to the family'), group: W('family group'), sent3: W('and she sent'), number: W('number'), notSure: W('not sure'),
    man: W('that man'), very: W('very'), blessed2: W('blessed', 2), tomorrow: W('tomorrow'), comes: W('comes again'), withA: W('with a waving'), cat: W('cat'), next: FILM.W('message two'),
  };
  const SO = { tod: 'dawn', clock: '6:00' };
  // the bedroom at dawn: you asleep on the pillow, the phone on the bedside table (buzz from tb), an eye peeled open at te
  function bedroom(c, tb, te) {
    const t = c.t; MUM.bedroom(c, SO);
    const a = c.anchor('bedroom', 'lie', [880, 672, 0.9]), ph = c.anchor('bedroom', 'phone', [300, 478, 1]);
    const g = c.g; g.save(); g.beginPath(); g.rect(-2000, -2000, 6000, a.y + 40 + 2000); g.clip();
    const awake = te != null && t > te;
    MUM.you(c, { x: a.x, y: a.y, s: a.s || 0.9, face: -1, pose: 'lie', expr: awake ? 'tired' : 'asleep', blink: awake ? 0 : 1, shadow: false, look: awake ? [-0.6, -0.4] : [0, 0], tremble: awake && t < te + 0.4 ? 2 : 0 });
    g.restore(); MUM.bedroomFront(c, SO);
    const bz = tb != null && t > tb ? 1 : 0;
    if (!awake && window.POV && POV.zzz) POV.zzz(g, a.x - 330, a.y - 170, t, { s: 0.9, dir: -1 });
    if (bz) { const jx = Math.sin(t * 90) * 3; c.prop('phoneFlat', { x: ph.x + jx, y: ph.y - 4, s: 0.9, glow: 1 }); c.prop('buzz', { x: ph.x, y: ph.y - 10, rx: 70, t }); }
  }

  // the rose's word-art: GOOD MORNING lands on "font from 1998", HAVE A BLESSED DAY on its words
  function wordart(c) { const t = c.t; MUM.picFull(c, 'rose', { t, text: 0.5 * seg(t, T.font, T.y1998 + 0.5) + 0.5 * seg(t, T.have, T.day + 0.2) }); c.g.save(); c.g.globalAlpha = 0.8; MUM.glitter(c.g, 0, -40, 1920, 1120, t + 3, 70); c.g.restore(); }
  // you in bed at dawn, one eye open on the phone's pink glare, glitter drifting over you
  function glare(c, cam, expr) {
    const t = c.t; c.camera(cam); MUM.bedroom(c, SO);
    const a = c.anchor('bedroom', 'lie', [880, 672, 0.9]), ph = c.anchor('bedroom', 'phone', [300, 478, 1]), g = c.g;
    g.save(); g.beginPath(); g.rect(-2000, -2000, 6000, a.y + 40 + 2000); g.clip();
    MUM.you(c, { x: a.x, y: a.y, s: a.s || 0.9, face: -1, pose: 'lie', expr, faceOver: { eyeR: { lid: 0.92 } }, look: [-0.8, -0.3], shadow: false, blinks: [c.shot.at + 0.8] });
    g.restore(); MUM.bedroomFront(c, SO); c.prop('phoneFlat', { x: ph.x, y: ph.y - 4, s: 0.9, glow: 1 });
    g.save(); g.globalCompositeOperation = 'screen'; const pul = 0.9 + 0.1 * Math.sin(t * 7), gr = g.createRadialGradient(ph.x, ph.y - 30, 10, ph.x, ph.y - 30, 460); gr.addColorStop(0, `rgba(255,150,210,${0.6 * pul})`); gr.addColorStop(1, 'rgba(255,150,210,0)'); g.fillStyle = gr; g.fillRect(ph.x - 520, ph.y - 520, 1040, 1040); g.restore();
    MUM.glitter(g, 200, 300, 700, 500, t, 40);
  }

  FILM.seq({
    id: 'Q02', title: 'Message one: the rose', chapter: 'Message one: the rose', from: T.msg0,
    sound(S) {
      S.bed('music_comedy_a', T.msg, T.next, { mood: 'the comedy bed, lighter for dawn; a sparkle on the rose' }); S.duck(T.six, T.picture, -6);
      S.cue('msg_card', T.msg0 + 0.08, { x: 600 }); S.cue('msg_in', T.msg + 0.9, { x: 1400 });
      S.bed('dawn_birds', T.six, T.picture, { level: -26 }); S.cue('clock_tick', T.six, { x: 1260 });
      S.cue('buzz', T.buzzes, { x: 300 }); S.cue('groan', T.buzzes + 0.5, { x: 620 });
      S.cue('sparkle', T.sparkling + 0.1, { x: 960 }); S.cue('glitter_fall', T.glitter, { x: 960 }); S.cue('wordart_pop', T.font, { x: 960 }); S.cue('squint_groan', T.y1998End + 0.2, { x: 620 }); S.cue('wordart_pop', T.have, { x: 960 });
      S.cue('tick', T.you, { x: 560 }); S.cue('group_ping', T.group, { x: 1400 }); S.cue('group_ping', T.group + 0.5, { x: 1400 }); S.cue('question', T.notSure, { x: 560 });
      S.cue('glitter_fall', T.man, { x: 990 }); S.cue('angelic_chord', T.blessed2, { x: 990 });
      S.cue('clock_tick', T.tomorrow, { x: 1260 }); S.cue('buzz', T.comes, { x: 300 }); S.cue('meow', T.cat, { x: 960 });
    },
    shots: [
      { at: T.msg0, name: 'MESSAGE 1: the card pops in; the rose arrives in Mum\'s thread', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { MUM.msgShot(c, 1, { clock: '6:00', messages: MUM.thread(1, seg(c.t, T.msg + 0.9, T.msg + 1.3), { noCat: true }) }); } },
      { at: T.six, name: 'six in the morning: the bedroom at dawn, the clock at 6:00, you asleep; the phone buzzes, an eye peels open', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, z = FILM.key(t, [[T.six, 1.18], [T.phone, 1.22], [T.buzzes + 0.4, 1.55, 'inOutSine']]), cx = FILM.key(t, [[T.phone, 900], [T.buzzes + 0.4, 560, 'inOutSine']]), cy = FILM.key(t, [[T.phone, 470], [T.buzzes + 0.4, 520, 'inOutSine']]);
          c.camera({ x: cx, y: cy, zoom: z }); bedroom(c, T.buzzes, T.buzzes + 0.5);
        } },
      { at: T.picture, name: 'the picture fills the frame: a sparkling pink rose; glitter falling from the sky', in: { type: 'wipe', dir: 'up' }, push: { from: 1.0, to: 1.08, x: 960, y: 420 },
        draw(c) {
          const t = c.t; MUM.picFull(c, 'rose', { t, text: 0 });
          const gk = seg(t, T.glitter - 0.3, T.glitter + 0.5); if (gk > 0) { c.g.save(); c.g.globalAlpha = gk; MUM.glitter(c.g, 0, -40, 1920, 1120, t, 120); c.g.restore(); }
          if (t > T.sparkling) GFX.sparkles(c.g, 960, 380, 330, t, 9, '#FFFFFF');
        } },
      { at: T.fromSky, name: 'you in bed, one eye open on the glowing phone, glitter drifting over you', in: 'cut', push: { from: 1.0, to: 1.06, x: 700, y: 520 },
        draw(c) { glare(c, { x: 700, y: 520, zoom: 1.45 }, 'tired'); } },
      { at: T.across, name: 'across the middle, in a font from 1998: GOOD MORNING lands letter by letter', in: 'cut', push: { from: 1.02, to: 1.08, x: 960, y: 560 },
        draw(c) { wordart(c); } },
      { at: T.y1998End, name: 'you in bed squinting at the glare of the screen, one eye open', in: 'cut', push: { from: 1.0, to: 1.05, x: 620, y: 520 },
        draw(c) { glare(c, { x: 640, y: 540, zoom: 1.75 }, 'squint'); } },
      { at: T.good, name: 'back to the rose: HAVE A BLESSED DAY lands under it', in: 'cut', push: { from: 1.04, to: 1.09, x: 960, y: 620 },
        draw(c) { wordart(c); } },
      { at: T.she, name: 'Mum in her kitchen sends it: SENT TO My son (a tick)', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 700, y: 480 },
        draw(c) {
          const t = c.t; c.camera({ x: 900, y: 500, zoom: 1.3 }); MUM.kitchen(c, {});
          const peck = t < T.you + 0.2 ? (t * 1.6) % 1 : 0.5;
          MUM.fig(c, 'mum', { x: 640, y: 985, s: 1, face: 1, pose: 'stand', hold: 'one_finger_type', phase: peck, expr: t > T.you + 0.2 ? 'delighted' : 'concentrate', phoneScreen: (g, w, h) => { const P = SETS.mumPic; g.fillStyle = '#F7A6C5'; g.fillRect(0, 0, w, h); if (P) { try { P(g, 'rose', 0, h * 0.1, w, w, { t, top: ' ', bottom: ' ', glitter: false }); } catch (e) { } } } });
          MUM.kitchenFront(c, {}); c.reset();
          MUM.sentList(c.g, 1380, 500, 0.95, [{ label: 'My son' }, { label: 'Family group' }, { label: '+44 7700 900461', q: true, size: 50 }], [seg(t, T.she, T.you + 0.3), 0, 0]);
        } },
      { at: T.sent2, name: 'to the family group: the rose lands and the group pings with replies', in: 'cut',
        draw(c) {
          const t = c.t; MUM.softKitchen(c, 0.35, 10);
          MUM.phone(c, 'group', { x: 1340, y: 540, scale: 1, bg: false, group: 'Family', time: '6:00', t, messages: [{ who: 'me', img: 'rose', k: seg(t, T.sent2 + 0.1, T.sent2 + 0.5) }, { who: 'Aunt', text: 'Amen!', k: seg(t, T.group + 0.1, T.group + 0.4) }, { who: 'Dad', text: 'Blessed!', k: seg(t, T.group + 0.6, T.group + 0.9) }] });
          MUM.sentList(c.g, 560, 520, 1, [{ label: 'My son' }, { label: 'Family group' }, { label: '+44 7700 900461', q: true, size: 50 }], [1, seg(t, T.sent2 + 0.3, T.group + 0.4), 0]);
        } },
      { at: T.sent3, name: 'and to a number she is not sure about: Mum squints at it, puzzled', in: 'cut', push: { from: 1.0, to: 1.05, x: 700, y: 400 },
        draw(c) {
          const t = c.t; c.camera({ x: 900, y: 500, zoom: 1.3 }); MUM.kitchen(c, {});
          MUM.fig(c, 'mum', { x: 640, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_far', expr: t > T.number + 0.2 ? 'confused' : 'squint', nod: FILM.nod(t, [T.notSure]) * 0.3 });
          MUM.kitchenFront(c, {}); c.reset();
          MUM.sentList(c.g, 1380, 500, 0.95, [{ label: 'My son' }, { label: 'Family group' }, { label: '+44 7700 900461', q: true, size: 50 }], [1, 1, seg(t, T.number, T.notSure + 0.3)]);
        } },
      { at: T.man, name: '"That man is now very blessed": the stranger on the street beaming at his phone, glitter falling on him', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.07, x: 990, y: 420 },
        draw(c) {
          const t = c.t; c.camera({ x: 1010, y: 480, zoom: 1.3 }); c.set('street', {});
          const bk = seg(t, T.very - 0.2, T.blessed2 + 0.3);
          if (bk > 0) { const g = c.g; g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = bk; const gr = g.createLinearGradient(990, 0, 990, 960); gr.addColorStop(0, 'rgba(255,236,170,0.75)'); gr.addColorStop(1, 'rgba(255,236,170,0.1)'); g.fillStyle = gr; g.beginPath(); g.moveTo(860, -100); g.lineTo(1120, -100); g.lineTo(1260, 970); g.lineTo(720, 970); g.closePath(); g.fill(); g.restore(); }
          const s = MUM.fig(c, 'stranger', { x: 990, y: 962, s: 1, face: -1, pose: 'stand', hold: 'phone_front', expr: t > T.very ? 'delighted' : 'happy', turn: 0.1, look: [0.6, 0.7], phoneGlow: 1, nod: FILM.nod(t, [T.blessed2]) * 0.4 });
          c.g.save(); c.g.beginPath(); c.g.rect(700, -200, 580, 1180); c.g.clip(); MUM.glitter(c.g, 700, -60, 580, 1000, t, 70); c.g.restore();
          if (t > T.blessed2) GFX.sparkles(c.g, 990, 260, 220, t, 8, '#FFFFFF');
        } },
      { at: T.tomorrow, name: '"And tomorrow it comes again": the same bedroom, 6:00 again, the buzz', in: { type: 'wipe', dir: 'right' },
        draw(c) { const t = c.t; c.camera({ x: lerp(900, 640, seg(t, T.comes, T.withA, 'inOutSine')), y: 470, zoom: lerp(1.18, 1.4, seg(t, T.comes, T.withA, 'inOutSine')) }); bedroom(c, T.comes, T.comes + 0.4); } },
      { at: T.withA, name: '"with a waving cat": the waving cat fills the frame', in: { type: 'wipe', dir: 'up' }, push: { from: 1.0, to: 1.06 },
        draw(c) { const t = c.t; MUM.picFull(c, 'cat', { t, text: seg(t, T.withA + 0.3, T.cat + 0.8) }); } },
    ],
  });
})();
