/* Q01 · THE MC SAYS YOUR NAME ("You are at a wedding." to "...for the rest of your life.")
   The reception hall, wide: the flower arch, the couple at the head table, the cake, the guests. You at your round table with a
   steaming plate of rice, a happy bite, content, chewing. "Then the MC says your name": the MC lifts his mic; a spotlight swings onto
   you mid-chew. "Please come and say a few words" (the MC's mouth moves); every head at the tables snaps round to you. "You have three
   minutes": THE CLOCK swings in on its cable, 3:00, and starts on "starts". "Stay with me": you swallow. "the panic": a PANIC label
   slapped beside your face. "the three mistakes": three red MISTAKE cards fan out. "a rescue plan": a life ring drops in. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(0);
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    wedding: W('you are at a wedding'), eating: W('you are eating'), minding: W('you are minding'), then: W('then the mc'), mc: W('mc'), name: W('name'),
    please: W('please come'), few: W('few words'), youHave: W('you have three'), starts: W('starts'), now: W('now', { after: W('starts') }), stay: W('stay with me'), me: W('me'),
    youWill: W('you will see'), panic: W('panic'), three: W('the three mistakes'), mistakes: W('mistakes'), andA: W('and a rescue'), rescue: W('rescue plan'),
    event: W('any event'), life: W('life'), next: FILM.W('three minutes', { after: FILM.W('the rest of your life') }),
  };
  const MC_LINE = FILM.span('please come', 'few words');
  const FACE = FW.FACE.table;
  // eating: the fork from the plate to the mouth and back every 1.5 s; the mouth chews after each bite
  const eat = (t, t0, per) => { const u = (((t - t0) / (per || 1.5)) % 1 + 1) % 1; const bite = u < 0.4 ? ease.inOutSine(u / 0.4) : u < 0.55 ? 1 : 1 - ease.inOutSine((u - 0.55) / 0.45);
    return { bite, mouth: u > 0.55 ? 0.12 + 0.12 * Math.abs(Math.sin((u - 0.55) * 22)) : 0 }; };
  // the clock starts on "now" and runs on from there, offscreen too: Q02 picks it up at 2:50 (FW.clockNow)
  const CLOCK = t => FW.clockSecs(t, [[0, 180, 'stop'], [T.now, 180, 'run']]);
  // over the empty wall above the heads (review 1: never over Uncle or you), the same place in Q02's first shot
  const CLK = FW.CLOCK_WALL;

  FILM.seq({
    id: 'Q01', title: 'The MC says your name', chapter: 'The MC says your name', from: 0,
    sound(S) {
      S.bed('music', 0, FILM.total, { mood: 'the score composed in code (audio/score/SCORE.md), played whole: the warm wedding groove, then the panic' });
      S.cue('spotlight', T.name + 0.08, { x: 960, what: 'a spotlight swings onto you mid-chew' });
      S.cue('whoosh', T.few + 0.12, { x: 960, what: 'every head in the room snaps round to you' });
      FW.clockCues(S, { t0: T.youHave, run: [[T.now, T.youWill - 0.3]], out: T.youWill - 0.75, x: CLK.x, what: '3:00, it starts on "now"' });
      S.cue('gulp', T.me, { x: 700, what: 'you swallow' });
      S.cue('stamp', T.panic, { x: 960, what: 'the PANIC label slapped on over your head' });
      S.cue('pop', T.three + 0.14, { x: 960, what: 'a stack of MISTAKE cards' });
      S.cue('whoosh', T.mistakes, { x: 960, what: 'the three cards fan out' });
      S.cue('ding', T.rescue + 0.28, { x: 1240, what: 'the life ring lands' });
    },
    shots: [
      { at: 0, name: '"You are at a wedding.": the reception hall, wide: the arch, the couple, the cake, the MC, the guests', push: 1.07,
        draw(c) {
          const t = c.t, e = eat(t, 0.3, 1.6);
          FW.front(c, { set: { cakeFace: false }, you: { pose: 'sit_eat', bite: e.bite, mouth: e.mouth, expr: 'happy' }, mc: { pose: 'stand', expr: 'happy', look: [-0.3, 0.1] },
            who: { uncle: { expr: 'happy', look: [0.2, 0] } } });
        } },
      { at: T.eating, name: '"You are eating rice.": you at your table, a steaming plate, a happy bite',
        draw(c) {
          const t = c.t, e = eat(t, T.eating - 0.35, 1.5), z = lerp(2.2, 2.45, seg(t, T.eating, T.minding, 'inOutSine'));
          FW.atTable(c, { cam: { x: 960, y: 470, zoom: z }, you: { pose: 'sit_eat', bite: e.bite, mouth: e.mouth, expr: e.bite > 0.6 ? 'calm_closed' : 'happy' },
            who: { friend: { expr: 'happy', look: [0.3, 0] }, aunt: { expr: 'happy', look: [-0.3, 0] } } });
        } },
      { at: T.minding, name: '"minding your own business": closer, content, chewing',
        draw(c) {
          const t = c.t, e = eat(t, T.minding - 0.2, 1.7), z = lerp(3.0, 3.25, seg(t, T.minding, T.then, 'inOutSine'));
          FW.atTable(c, { cam: { x: 955, y: 400, zoom: z }, you: { pose: 'sit_eat', bite: e.bite, mouth: e.mouth, expr: 'calm_closed', nod: 0.15 * Math.sin(t * 3) } });
        } },
      { at: T.then, name: '"Then the MC says your name.": the MC at the front lifts his mic', in: 'cut',
        draw(c) {
          const t = c.t, up = seg(t, T.mc - 0.1, T.mc + 0.35);
          c.camera({ x: 1220, y: 440, zoom: lerp(2.0, 2.2, seg(t, T.then, T.name)) });
          FW.front(c, { youAt: false, mc: { pose: up > 0.5 ? 'mic_talk' : 'stand', expr: 'happy', look: [-0.4, 0.1], phase: t * 0.8 }, all: { expr: 'happy' } });
        } },
      { at: T.name, name: '"name.": the spotlight swings onto you mid-chew; you freeze, the fork at your mouth',
        draw(c) {
          const t = c.t, sw = seg(t, T.name, T.name + 0.4, 'outCubic');
          FW.atTable(c, { cam: { x: 960, y: 450, zoom: 2.2 }, you: { pose: 'sit_eat', bite: 1, mouth: 0.25, expr: t > T.name + 0.25 ? 'surprised' : 'calm_closed', noBlink: true } });
          FW.spot(c, lerp(1500, FACE[0], sw), 640, 1, { dark: 0.45 * sw, w0: 70, w1: 210, top: 0 });
        } },
      { at: T.please, name: '"Please come and say a few words.": the MC speaks into his mic, his free hand toward you',
        draw(c) {
          const t = c.t;
          c.camera({ x: 1270, y: 430, zoom: lerp(2.3, 2.5, seg(t, T.please, T.few)) });
          FW.front(c, { youAt: false, mc: { pose: 'mic_talk', talk: MC_LINE, expr: 'happy', look: [-0.5, 0.15], phase: t }, all: { expr: 'happy' } });
        } },
      { at: T.few, name: '"few words": every head in the room snaps round to you in the spotlight',
        draw(c) {
          const t = c.t, turned = t > T.few + 0.12;
          FW.atTable(c, { cam: { x: 960, y: 480, zoom: lerp(1.45, 1.6, seg(t, T.few, T.youHave)) }, you: { pose: 'sit_eat', bite: 1, mouth: 0.25, expr: 'scared', noBlink: true },
            all: { expr: turned ? 'surprised' : 'happy' }, lookAt: turned ? FACE : null });
          FW.spot(c, FACE[0], 640, 1, { dark: 0.42, w0: 70, w1: 210, top: 0 });
        } },
      { at: T.youHave, name: '"You have three minutes.": THE CLOCK swings in over the wall, 3:00; "now": it runs; "Stay with me": you swallow',
        draw(c) {
          const t = c.t, gulp = Math.sin(Math.PI * seg(t, T.me, T.me + 0.35));
          FW.atTable(c, { cam: FW.CAM_WALL, plate: { steam: 1 }, lookAt: FACE, all: { expr: 'surprised' },
            you: { pose: 'sit', expr: t > T.stay ? 'worried' : 'scared', sweat: seg(t, T.starts, T.starts + 1), dy: -10 * gulp, tremble: 1.2, look: [0.5, -0.2] } });
          FW.spot(c, FACE[0], 640, 1, { dark: 0.42, w0: 70, w1: 210, top: 0 });
          FW.clock(c, { t0: T.youHave, out: T.youWill - 0.75, secs: CLOCK(t), x: CLK.x, y: CLK.y, scale: CLK.scale, minText: CLK.minText });
        } },
      { at: T.youWill, name: '"You will see the panic,": close on you, your table-mates staring, shocked; a PANIC label slapped on beside your face', in: 'cut',
        draw(c) {
          const t = c.t, st = FILM.stamp(t, T.panic, { from: 2.2, amp: 12 });
          FW.atTable(c, { cam: { x: 955, y: 380, zoom: lerp(3.3, 3.5, seg(t, T.youWill, T.three)) }, you: { pose: 'sit', expr: 'scared', sweat: 1, tremble: 2.5, look: [0.1, -0.1] }, lookAt: FACE, all: { expr: 'shocked', noBlink: true } });
          // the PANIC label goes over your head, clear of every face
          if (st.on) { c.screen(); c.g.save(); c.g.globalAlpha = st.a; FW.card(c, 'panicLabel', { x: 960 + st.dx, y: 128 + st.dy, scale: 0.78 * st.s, rot: 0.06, k: 1 }); c.g.restore(); c.reset(); }
          c.impact(T.panic, 0.3, 10);
        } },
      { at: T.three, name: '"the three mistakes everyone makes": a stack of red MISTAKE cards fans out, 1, 2, 3', in: FW.WIPE,
        draw(c) {
          const t = c.t, f = seg(t, T.mistakes, T.mistakes + 0.5, 'outBack');
          FW.softHall(c, 0.4, 14);
          // a staircase: the stack splits into three cards stepping down from the top left
          for (let i = 2; i >= 0; i--) {
            const x = lerp(960, 640 + i * 320, f), y = lerp(540, 290 + i * 250, f) + 6 * Math.sin(t * 1.8 + i), rot = lerp(0, (i - 1) * 0.05, f);
            FW.card(c, 'mistakeCard', { n: i + 1, x, y, rot, scale: 0.56, k: seg(t, T.three + 0.14, T.three + 0.5) });
          }
        } },
      { at: T.andA, name: '"and a rescue plan you can use at any event": a life ring drops in; you, small, brighten and give a thumbs up', in: FW.WIPE,
        draw(c) {
          const t = c.t, drop = FILM.slide(t, T.rescue, -700, 0.5, 'outBack'), ok = t > T.life - 0.1;
          YC.ground(c, 'sky');
          FW.card(c, 'lifeRing', { x: 1240, y: 470 + drop + 10 * Math.sin(t * 1.5), scale: 0.95, k: t >= T.rescue ? 1 : 0, time: t });
          FW.you(c, { x: 470, y: 1000, s: 0.9, face: 1, pose: ok ? 'thumbs_up' : t > T.event ? 'point' : 'stand', expr: ok ? 'happy' : t > T.rescue + 0.2 ? 'hopeful' : 'worried', look: [0.6, -0.2], turn: 0.2, phase: t });
        } },
    ],
  });
})();
