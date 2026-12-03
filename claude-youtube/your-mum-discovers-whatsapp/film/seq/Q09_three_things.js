/* Q09 · THREE SMALL THINGS ("So, here is what to do" to "So your mum discovered WhatsApp"). The tender part: slower cuts, softer light.
   Three step cards over the softened living room. ONE: your phone, your finger taps a heart onto the rose. "she will tell the whole
   family": Mum shows her phone proudly to Dad, Sis, Aunt and Cousin round her kitchen island. TWO: "call me" pops on your phone; you call
   her first (the phone ringing out); the split call, you asking, Mum touched. "You might be surprised": Mum, surprised, then moved.
   THREE: you record a short voice note; the phone's record screen. "It just has to be you": Mum listening, the phone to her heart. "one
   day you might go looking for that 9-minute voice note. Keep one.": you alone at dusk, scrolling back to her voice note and starring it. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('so here is'));
  const { seg, ease, lerp, clamp } = FILM;
  const two = W('two when'), three = W('3 send');
  const T = {
    so: W('so here is'), threeSmall: W('three small things'), one: W('one reply'), reply: W('reply'), rose: W('the rose'), just: W('just a heart'), heart: W('heart'), takes: W('it takes one'), tell: W('she will tell'), family: W('whole family'),
    two, call: W('call me', { after: two }), callHer: W('call her first'), ask: W('ask what'), needs: W('needs'), needsEnd: Wend('needs'), you: W('you might be'), surprised: W('surprised'),
    three, voice: W('voice note', { after: three }), back: W('back'), it: W('it does not'), nine: W('9 minutes'), just2: W('it just has'), beYou: Wend('you', { after: W('it just has') }),
    because: W('because one day'), looking: W('looking'), that9: W('that 9'), keep: W('keep one'), keepEnd: Wend('one', { after: W('keep one') }), next: FILM.W('so your mum'),
  };
  // the step number, a round badge in the top-left corner (the same for each step)
  function badge(c, n, t0) { const st = FILM.pop(c.t, t0, 0.32); GFX.at(c.g, 170, 160, st, g => { GFX.rr(g, -80, -80, 160, 160, 80); GFX.inked(g, ['#E37F78', '#3A8594', '#F4BF54'][n - 1], 7); GFX.text(g, String(n), 0, 6, { size: 110, weight: 900, color: '#FFFFFF' }); }); }
  const ALL = () => MUM.thread(5);

  FILM.seq({
    id: 'Q09', title: 'Three small things', chapter: 'Three small things', from: T.so,
    sound(S) {
      S.bed('music_tender', T.so, T.next, { mood: 'tender: warm acoustic guitar, soft kalimba, slower' });
      [0, 1, 2].forEach(i => S.cue('card_land', T.threeSmall + i * 0.28, { x: 560 + i * 400 }));
      S.cue('tap', T.heart, { x: 1010 }); S.cue('heart_pop', T.heart + 0.05, { x: 1010 });
      S.cue('family_aww', T.tell + 0.3, { x: 960 }); S.cue('msg_in', T.call, { x: 1150 });
      S.cue('dial', T.callHer + 0.1, { x: 960 }); S.cue('ringback', T.callHer + 0.4, { x: 960 }); S.cue('pickup', T.ask, { x: 1440 });
      S.cue('soft_gasp', T.surprised, { x: 960 });
      S.cue('record_start', T.voice + 0.1, { x: 960 }); S.cue('record_stop', T.it, { x: 960 });
      S.cue('heartbeat_soft', T.just2, { x: 960 });
      S.cue('scroll', T.looking, { x: 960 }); S.cue('star_ting', T.keep + 0.1, { x: 1200 }); S.duck(T.keep, T.next, -4);
    },
    shots: [
      { at: T.so, name: 'three step cards over the softened living room', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; MUM.softLiving(c, 'morning', 0.4, 12); [['SEND A HEART', 'heart'], ['CALL FIRST', 'phone'], ['ONE VOICE NOTE', 'mic']].forEach(([title, icon], i) => MUM.card(c, 'stepCard', { x: 520 + i * 440, y: 560, scale: 0.5, n: i + 1, title, icon, rot: (i - 1) * 0.04, k: seg(t, T.threeSmall + i * 0.28, T.threeSmall + i * 0.28 + 0.45), time: t })); } },
      { at: T.one, name: 'ONE: your finger taps a heart onto the rose', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03 },
        draw(c) {
          const t = c.t; YC.ground(c, 'cream'); const hk = seg(t, T.heart, T.heart + 0.35);
          const r = MUM.phone(c, 'thread', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '7:02', t, messages: [{ who: 'mum', img: 'rose', text: 'Good morning!', heart: hk }] });
          const b = r && r.bubbles && r.bubbles[0], tx = b ? b.x + b.w - 70 : 1150, ty = b ? b.y + b.h - 30 : 760;
          const press = seg(t, T.heart - 0.1, T.heart) * (1 - seg(t, T.heart + 0.1, T.heart + 0.3)); MUM.finger(c.g, tx + 40, ty + 60, seg(t, T.just - 0.2, T.heart - 0.15) * (1 - seg(t, T.takes - 0.3, T.takes)), press, 0.9); badge(c, 1, T.one);
        } },
      { at: T.takes, name: '"she will tell the whole family": Mum shows her phone proudly to Dad, Sis, Aunt and Cousin round her kitchen island', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 960, y: 420 },
        draw(c) {
          const t = c.t, react = t > T.family; c.camera({ x: 960, y: 500, zoom: 1.12 }); MUM.kitchen(c, {});
          const look = (x, tx) => ({ face: tx > x ? 1 : -1, turn: 0.4, look: [1, 0.3] });
          MUM.fig(c, 'aunt', Object.assign({ x: 560, y: 985, s: 0.98, pose: 'stand', expr: react ? 'delighted' : 'happy' }, look(560, 960)));
          MUM.fig(c, 'cousin', Object.assign({ x: 1380, y: 985, s: 1, pose: 'stand', expr: react ? 'happy' : 'neutral' }, look(1380, 960)));
          MUM.fig(c, 'dad', Object.assign({ x: 720, y: 985, s: 1.02, pose: 'stand', expr: react ? 'proud' : 'happy', arms: 'folded' }, look(720, 960)));
          MUM.fig(c, 'sis', Object.assign({ x: 1200, y: 985, s: 0.96, pose: 'stand', expr: react ? 'delighted' : 'happy' }, look(1200, 960)));
          MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'stand', hold: 'phone_show', expr: 'proud_mum', turn: 0.1, look: [0, 0], nod: FILM.nod(t, [T.tell, T.family]) * 0.4 });
          MUM.kitchenFront(c, {});
          const st = FILM.pop(t, T.takes + 0.3, 0.3); GFX.at(c.g, 960, 150, st, g => { GFX.rr(g, -60, -60, 120, 120, 60); GFX.inked(g, '#FFFFFF', 6); GFX.heart(g, 0, 2, 0.9, '#E5534B'); });
        } },
      { at: T.two, name: 'TWO: "call me" pops on your phone on the sofa', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 860, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 900, y: 470, zoom: 1.6 }); MUM.sofa(c, { tod: 'morning' }, { expr: t > T.call ? 'neutral' : 'happy', hold: 'phone_front', turn: 0.05, look: [0.2, 0.6], phoneGlow: 1 }); c.reset(); const st = FILM.pop(t, T.call, 0.3); GFX.at(c.g, 1420, 330, st, g => MUM.word(g, 0, 0, 1.5, 'Call me', [-380, 200])); badge(c, 2, T.two); } },
      { at: T.callHer, name: '"call her first": your phone ringing out to Mum', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; YC.ground(c, 'mint'); MUM.phone(c, 'call', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', status: 'calling…', t, buzz: 0.6 }); const g = c.g; g.save(); g.lineCap = 'round'; for (let i = 0; i < 3; i++) { const u = ((t - T.callHer) * 1.4 + i / 3) % 1; g.globalAlpha = (1 - u) * 0.9; for (const sd of [-1, 1]) { g.beginPath(); g.arc(960, 540, 360 + u * 200, sd > 0 ? -0.5 : Math.PI - 0.5, sd > 0 ? 0.5 : Math.PI + 0.5); g.lineWidth = 10; g.strokeStyle = '#3A8594'; g.stroke(); } } g.restore(); } },
      { at: T.ask, name: '"and ask what she needs": the split call, you asking gently, Mum touched', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t;
          STAGE.call(c, (cc, r) => { STAGE.fit(cc, r, { x: 860, y: 470, zoom: 1.5 }); MUM.sofa(cc, { tod: 'morning' }, { expr: 'sweet', hold: 'phone_ear', turn: 0.4, look: [1, 0], talk: [T.ask, T.needsEnd] }); },
            (cc, r) => { STAGE.fit(cc, r, { x: 980, y: 480, zoom: 1.5 }); MUM.kitchen(cc, {}); MUM.fig(cc, 'mum', { x: 1000, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_ear', expr: t > T.needs ? 'touched' : 'surprised', turn: 0.4, look: [1, 0] }); MUM.kitchenFront(cc, {}); }, { k: seg(t, T.ask, T.ask + 0.45) });
        } },
      { at: T.you, name: '"You might be surprised": Mum, surprised, then moved', in: 'cut', push: { from: 1.0, to: 1.07, x: 960, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 980, y: 470, zoom: 1.8 }); MUM.kitchen(c, {}); MUM.fig(c, 'mum', { x: 980, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_ear', expr: t > T.surprised + 0.35 ? 'happy_cry' : 'surprised', turn: 0.2, look: [0.4, 0], blinks: [T.surprised + 0.3] }); MUM.kitchenFront(c, {}); } },
      { at: T.three, name: 'THREE: you record a short voice note, the phone to your mouth', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 860, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 880, y: 470, zoom: 1.7 }); const f = MUM.sofa(c, { tod: 'evening' }, { expr: 'sweet', hold: 'phone_front', turn: 0.05, look: [0.3, 0.5] }); c.reset(); badge(c, 3, T.three); } },
      { at: T.voice, name: '"one voice note back": the record screen, 0:12 and counting', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { const t = c.t; YC.ground(c, 'peach'); MUM.phone(c, 'record', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '20:15', t, messages: [{ who: 'mum', voice: '9:00' }], secs: 12 * seg(t, T.voice, T.it), k: seg(t, T.voice, T.voice + 0.25) }); } },
      { at: T.it, name: '"It just has to be you": Mum listening, the phone held to her heart', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.08, x: 960, y: 400 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 470, zoom: 1.7 }); MUM.kitchen(c, { night: 0.35, lamp: { x: 960, y: 360 } }); MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'stand', hold: t > T.nine ? 'phone_heart' : 'phone_ear', expr: t > T.nine ? 'serene' : 'sweet', turn: 0.05, look: [0, 0.2] }); MUM.kitchenFront(c, { night: 0.35, lamp: { x: 960, y: 360 } }); } },
      { at: T.because, name: 'quiet: you alone on the sofa at dusk, the phone glowing', in: { type: 'wipe', dir: 'left', color: '#C9B8DD' }, push: { from: 1.0, to: 1.06, x: 860, y: 400 },
        draw(c) { const t = c.t; c.camera({ x: 840, y: 480, zoom: 1.5 }); MUM.sofa(c, { tod: 'dusk' }, { expr: 'sweet', hold: 'phone_front', turn: 0.05, look: [0.2, 0.7], phoneGlow: 1, nod: 0.15 }); } },
      { at: T.looking, name: 'scrolling back to her nine-minute voice note; "Keep one.": a star', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) {
          const t = c.t; YC.ground(c, 'lilac'); const sc = ease.inOutCubic(seg(t, T.looking, T.keep - 0.2));
          const msgs = ALL().concat([{ who: 'me', text: 'Love you, Mum' }]); msgs.forEach(m => { if (m.voice) { m.star = seg(t, T.keep, T.keep + 0.35); m.lit = 0; } });
          MUM.phone(c, 'thread', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '19:58', t, messages: msgs, scrollN: 2.99 * sc });
          if (t > T.keep) { const g = c.g, k = seg(t, T.keep, T.keep + 1.2); g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(960, 540, 60, 960, 540, 700); gr.addColorStop(0, `rgba(255,236,180,${0.35 * k})`); gr.addColorStop(1, 'rgba(255,236,180,0)'); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); g.restore(); }
        } },
    ],
  });
})();
