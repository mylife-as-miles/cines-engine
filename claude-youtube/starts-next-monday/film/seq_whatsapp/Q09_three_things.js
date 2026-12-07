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
    two, call: W('call me', { after: two }), callHer: W('call her first'), first: W('first', { after: W('call her first') }), ask: W('ask what'), needs: W('needs'), needsEnd: Wend('needs'), you: W('you might be'), surprised: W('surprised'),
    three, voice: W('voice note', { after: three }), back: W('back'), it: W('it does not'), nine: W('9 minutes'), just2: W('it just has'), beYou: Wend('you', { after: W('it just has') }),
    because: W('because one day'), looking: W('looking'), that9: W('that 9'), keep: W('keep one'), keepEnd: Wend('one', { after: W('keep one') }), next: FILM.W('so your mum'),
  };
  // the step number, a round badge in the top-left corner (the same for each step)
  function badge(c, n, t0) { const st = FILM.pop(c.t, t0, 0.32); GFX.at(c.g, 170, 160, st, g => { GFX.rr(g, -80, -80, 160, 160, 80); GFX.inked(g, ['#E37F78', '#3A8594', '#F4BF54'][n - 1], 7); GFX.text(g, String(n), 0, 6, { size: 110, weight: 900, color: '#FFFFFF' }); }); }
  const ALL = () => MUM.thread(5);
  // the thread scrolls back to her 9:00 note as the camera pushes in until it is about half the frame wide; the star lands on "Keep",
  // three times the kit's, with a soft glow. Q10 holds the end of it to "discovered".
  const KEEP = { looking: T.looking, keep: T.keep, star: W('note', { after: T.looking }) };
  MUM.keepOne = function (c, K) {
    const t = c.t, msgs = ALL().concat([{ who: 'me', text: 'Love you, Mum' }]), vi = msgs.findIndex(m => m.voice), sc = 400 * ease.inOutCubic(seg(t, K.looking, K.star - 0.2));
    YC.ground(c, 'lilac');
    // where the note sits at scale 1 (phone centred), measured in a scratch pass
    const S = MUM._scratch || (MUM._scratch = FILM.makeCanvas(1920, 1080)), sg = S.getContext('2d'); sg.setTransform(1, 0, 0, 1, 0, 0);
    const fake = { g: sg, t, screen() { sg.setTransform(1, 0, 0, 1, 0, 0); }, reset() { } };
    const r0 = MUM.phone(fake, 'thread', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '19:58', t, messages: msgs, scroll: sc });
    const b0 = r0 && r0.bubbles && r0.bubbles[vi]; const bx = b0 ? b0.cx : 960, by = b0 ? b0.cy : 760;
    const pu = ease.inOutCubic(seg(t, K.looking + 0.4, K.star + 0.5)), z = lerp(1, 1.8, pu), tx = lerp(bx, 900, pu), ty = lerp(by, 560, pu);
    const r = MUM.phone(c, 'thread', { x: tx - z * (bx - 960), y: ty - z * (by - 540), scale: z, bg: false, contact: 'Mum', time: '19:58', t, messages: msgs, scroll: sc });
    const b = r && r.bubbles && r.bubbles[vi], sk = seg(t, K.star, K.star + 0.4), g = c.g;
    if (b && sk > 0) { const sx = b.x + b.w - 10, sy = b.y + 6, e = ease.outBack(sk, 2.2);
      g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(sx, sy, 10, sx, sy, 260); gr.addColorStop(0, `rgba(255,226,140,${0.75 * sk})`); gr.addColorStop(1, 'rgba(255,226,140,0)'); g.fillStyle = gr; g.fillRect(sx - 300, sy - 300, 600, 600); g.restore();
      g.save(); g.translate(sx, sy); g.rotate(0.15 * Math.sin(t * 1.5)); g.scale(e, e); MUM.starShape(g, 0, 0, 92); GFX.inked(g, '#F4BF54', 7); MUM.starShape(g, -8, -10, 36); g.fillStyle = 'rgba(255,255,255,0.45)'; g.fill(); g.restore(); }
  };
  MUM.KEEP = KEEP;
  // "Keep one.": your face, quiet and touched over the phone, a slow push in (Q10 holds it to "discovered")
  MUM.keepFace = function (c, K) {
    const t = c.t, z = lerp(1.75, 1.95, ease.inOutSine(seg(t, K.keep, K.keep + 2.4)));
    c.camera({ x: 845, y: 440, zoom: z }); MUM.sofa(c, { tod: 'dusk' }, MUM.read('touched', { breath: 0.004, blinks: [K.keep + 1.3] }));
  };

  FILM.seq({
    id: 'Q09', title: 'Three small things', chapter: 'Three small things', from: T.so,
    sound(S) {
      S.bed('music_tender', T.so, T.next, { mood: 'tender: warm acoustic guitar, soft kalimba, slower' });
      [0, 1, 2].forEach(i => S.cue('card_land', T.threeSmall + i * 0.28, { x: 560 + i * 400 }));
      S.cue('tap', T.heart, { x: 1010 }); S.cue('heart_pop', T.heart + 0.05, { x: 1010 });
      S.cue('family_aww', T.tell + 0.3, { x: 960 }); S.cue('msg_in', T.call, { x: 1150 });
      S.cue('tap', T.callHer + 0.45 * (T.first + 0.07 - T.callHer) - 0.05, { x: 960 }); S.cue('dial', T.first, { x: 960 }); S.cue('ringback', T.callHer + 0.4, { x: 960 }); S.cue('pickup', T.ask, { x: 1440 });
      S.cue('soft_gasp', T.surprised, { x: 960 });
      S.cue('record_start', T.voice + 0.1, { x: 960 }); S.cue('record_stop', T.it, { x: 960 });
      S.cue('heartbeat_soft', T.just2, { x: 960 });
      S.cue('scroll', T.looking, { x: 960 }); S.cue('star_ting', KEEP.star + 0.05, { x: 1200 }); S.duck(T.keep, T.next, -4);
    },
    shots: [
      { at: T.so, name: 'three step cards dealt face down on "So", flipped one by one on "Three small things"', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04 },
        draw(c) {
          const t = c.t, g = c.g; c.camera({ x: 1240, y: 520, zoom: 1.3 }); MUM.sofa(c, { tod: 'morning' }, { hold: 'phone_front', expr: t > T.threeSmall ? 'happy' : 'neutral', turn: 0.35, look: [1, -0.2] }); c.reset();
          [['SEND A HEART', 'heart'], ['CALL FIRST', 'phone'], ['ONE VOICE NOTE', 'mic']].forEach(([title, icon], i) => {
            const x = 990 + i * 335, din = ease.outCubic(seg(t, T.so + 0.1 + i * 0.15, T.so + 0.55 + i * 0.15)), y = 560 + (1 - din) * 700, fk = seg(t, T.threeSmall + i * 0.25, T.threeSmall + i * 0.25 + 0.3), sx = Math.max(0.03, Math.abs(Math.cos(fk * Math.PI)));
            if (din <= 0) return; g.save(); g.translate(x, y); g.rotate((i - 1) * 0.04); g.scale(sx, 1);
            if (fk < 0.5) { GFX.rr(g, -150 + 8, -215 + 10, 300, 430, 28); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill(); GFX.rr(g, -150, -215, 300, 430, 28); GFX.inked(g, ['#E37F78', '#3A8594', '#F4BF54'][i], 7); GFX.rr(g, -120, -185, 240, 370, 20); g.lineWidth = 5; g.strokeStyle = 'rgba(255,255,255,0.7)'; g.stroke(); GFX.heart(g, 0, 0, 1.1, '#FFFFFF'); }
            else MUM.card(c, 'stepCard', { x: 0, y: 0, scale: 0.5, minText: 30, n: i + 1, title, icon, rot: 0, k: 1, time: t });
            g.restore(); });
        } },
      { at: T.one, name: 'ONE: your finger taps a heart onto the rose', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03 },
        draw(c) {
          const t = c.t; MUM.softLiving(c, 'morning', 0.15, 6); const hk = seg(t, T.heart, T.heart + 0.35);
          MUM.you(c, { x: 500, y: 1800, s: 1.55, face: 1, pose: 'stand', view: 'back', turn: 1, shadow: false, nod: 0.15 * Math.sin(t * 0.7) });
          const r = MUM.phone(c, 'thread', { x: 1180, y: 540, scale: 1, bg: false, contact: 'Mum', time: '7:02', t, messages: [{ who: 'mum', img: 'rose', text: 'Good morning!', heart: hk }] });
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
        draw(c) { const t = c.t; c.camera({ x: 900, y: 470, zoom: 1.6 }); MUM.sofa(c, { tod: 'morning' }, MUM.read(t > T.call ? 'puzzled' : 'amused')); c.reset(); const st = FILM.pop(t, T.call, 0.3); GFX.at(c.g, 1420, 330, st, g => MUM.word(g, 0, 0, 1.5, 'Call me', [-380, 200])); badge(c, 2, T.two); } },
      { at: T.callHer, name: '"call her first": her contact screen, your finger taps the soft-blue call key', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t, tap = T.callHer + 0.22, press = seg(t, tap - 0.06, tap) * (1 - seg(t, tap + 0.12, tap + 0.3));
          YC.ground(c, 'peach'); const kit = MUM.phoneHas('contact');
          const r = MUM.phone(c, 'contact', kit ? { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', who: 'mum', time: '7:31', pressT: seg(t, T.callHer - 0.05, T.first + 0.02) } : { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', who: 'mum', time: '7:31', t, press: t > tap ? Math.max(press, 0.6) : press });
          if (!kit) { const s0 = r && r.screen, kx = s0 ? s0.x + s0.w / 2 : 960, ky = s0 ? s0.y + 760 * s0.h / 1006 : 800; MUM.finger(c.g, kx + 34, ky + 70, seg(t, T.callHer - 0.05, tap - 0.08), press, 0.85); } } },
      { at: T.first, name: 'your outgoing call: Calling Mum…', in: 'cut', push: { from: 1.0, to: 1.04 },
        draw(c) { const t = c.t; YC.ground(c, 'peach'); MUM.phone(c, 'call', { x: 960, y: 540, scale: 1, bg: false, dir: 'out', contact: 'Mum', who: 'mum', status: 'Calling…', t }); } },
      { at: T.ask, name: '"and ask what she needs": the split call, you asking gently, Mum touched', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t;
          STAGE.call(c, (cc, r) => { STAGE.fit(cc, r, { x: 860, y: 470, zoom: 1.5 }); MUM.sofa(cc, { tod: 'morning' }, { expr: 'sweet', hold: 'phone_ear', turn: 0.4, look: [1, 0], talk: [T.ask, T.needsEnd] }); },
            (cc, r) => { STAGE.fit(cc, r, { x: 980, y: 480, zoom: 1.5 }); MUM.kitchen(cc, {}); MUM.fig(cc, 'mum', { x: 1000, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_ear', expr: t > T.needs ? 'touched' : 'surprised', turn: 0.4, look: [1, 0] }); MUM.kitchenFront(cc, {}); }, { k: seg(t, T.ask, T.ask + 0.45) });
        } },
      { at: T.you, name: '"You might be surprised": Mum, surprised, then moved', in: 'cut', push: { from: 1.0, to: 1.07, x: 960, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 980, y: 420, zoom: 1.8 }); MUM.kitchen(c, {}); MUM.fig(c, 'mum', { x: 980, y: 985, s: 1, face: -1, pose: 'stand', hold: 'phone_ear', expr: t > T.surprised + 0.35 ? 'happy_cry' : 'surprised', turn: 0.2, look: [0.4, 0], blinks: [T.surprised + 0.3] }); MUM.kitchenFront(c, {}); } },
      { at: T.three, name: 'THREE: you record a short voice note, the phone to your mouth', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 860, y: 380 },
        draw(c) { const t = c.t; c.camera({ x: 880, y: 470, zoom: 1.7 }); const f = MUM.sofa(c, { tod: 'evening' }, { expr: 'sweet', hold: 'phone_sandwich', turn: 0.05, look: [0.2, 0.4], talk: [T.three + 0.3, T.back + 0.5] }); c.reset(); badge(c, 3, T.three); } },
      { at: T.voice, name: '"one voice note back": the record screen, 0:12 and counting', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) { const t = c.t; YC.ground(c, 'peach'); MUM.phone(c, 'record', { x: 960, y: 540, scale: 1, bg: false, contact: 'Mum', time: '20:15', t, messages: [{ who: 'mum', voice: '9:00' }], secs: 12 * seg(t, T.voice, T.it), k: seg(t, T.voice, T.voice + 0.25) }); } },
      { at: T.it, name: '"It just has to be you": Mum listening, the phone held to her heart', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.08, x: 960, y: 400 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 470, zoom: 1.7 }); MUM.kitchen(c, { night: 0.35, lamp: { x: 960, y: 360 } }); MUM.fig(c, 'mum', { x: 960, y: 985, s: 1, face: 1, pose: 'stand', hold: t > T.nine ? 'phone_heart' : 'phone_ear', expr: t > T.nine ? 'serene' : 'sweet', turn: 0.05, look: [0, 0.2] }); MUM.kitchenFront(c, { night: 0.35, lamp: { x: 960, y: 360 } }); } },
      { at: T.because, name: 'quiet: you alone on the sofa at dusk, reading, still and touched', in: { type: 'wipe', dir: 'left', color: '#C9B8DD' }, push: { from: 1.0, to: 1.08, x: 860, y: 420 },
        draw(c) { const t = c.t; c.camera({ x: 840, y: 480, zoom: 1.5 }); MUM.sofa(c, { tod: 'dusk' }, MUM.read('touched', { breath: 0.004, blinks: [T.because + 0.9] })); } },
      { at: T.looking, name: 'scrolling back to her nine-minute voice note, the camera pushing in on it; a big gold star lands on it', in: 'cut',
        draw(c) { MUM.keepOne(c, KEEP); } },
      { at: T.keep, name: '"Keep one.": your face, quiet and touched over the phone, a slow push in', in: 'cut',
        draw(c) { MUM.keepFace(c, KEEP); } },
    ],
  });
})();
