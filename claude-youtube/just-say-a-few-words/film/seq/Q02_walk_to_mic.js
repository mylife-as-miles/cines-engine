/* Q02 · THE WALK TO THE MIC ("Three minutes." to "The brain has left the building.")
   THE CLOCK swings in at 3:00 and runs; you rise from your chair (it scrapes). Your legs wobble like jelly, at your own table. Everyone claps; giant
   clapping hands fill the front of the frame, sound rings, you flinch. A close-up: the child at the front table, unblinking, a spoon
   in a fist. The aisle stretches away (the room pulls back, the mic stand shrinks). A desert road: you trudge with a water bottle,
   the camera pulls back to the sign, MIC 40 KM. THE CLOCK at 2:30: you at the mic, both hands on it (it howls). Inside your head: the
   brain, calm, says "don't worry, I have an opening" (his mouth moves) and holds up his card. You at the mic: "Good evening." (your
   mouth moves). The card is blank; the room in silence, a tumbleweed rolls across the dance floor, a cricket on your table. The brain
   walks out through the EXIT door with his mug; it swings shut. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('three minutes', { after: FILM.W('the rest of your life') }));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    three: W('three minutes'), minutes: W('minutes'), stand: W('you stand up'), up: W('up'), legs: W('your legs'), forget: W('forget'), claps: W('everyone claps'),
    why1: W('why is clapping'), loud: W('loud'), child: W('why is a child'), staring: W('staring'), mic: W('why is the microphone'), far: W('far away'),
    walk: W('you walk'), forty: W('40'), km: W('kilometers'), two: W('two minutes'), thirty: W('30'), holding: W('you are holding'), micW: W('microphone', { after: W('you are holding') }),
    brain: W('your brain says'), dont: W('dont worry'), opening: W('opening'), andThen: W('and then it says'), good: W('good evening'),
    nothing: W('and then nothing'), nothingW: W('nothing'), silence: W('silence'), left: W('the brain has left'), building: W('building'), next: FILM.W('mistake 1'),
  };
  const BRAIN_LINE = FILM.span('dont worry', 'opening', T.brain), YOU_LINE = FILM.span('good evening', null, T.andThen);
  const FACE = FW.FACE.table;
  const DOOR = FW.HEAD.door;
  // the clock runs on from Q01's "now" (2:50 as it swings in, 2:49 a second later), over the wall as there
  const NOW = FW.clockNow(), CLK = FW.CLOCK_WALL, TICK1 = NOW + Math.ceil(T.three - NOW);
  // standing up, you step out in front of your own table (the guests view, between the near tables), so your legs can be seen wobbling
  const OUT = { x: 1036, y: 783, s: 0.69 }, OUT_FACE = [1036, 310];
  const standOut = (c, o) => FW.you(c, Object.assign({ x: OUT.x, y: OUT.y, s: OUT.s, face: 1 }, o));

  FILM.seq({
    id: 'Q02', title: 'The walk to the mic', chapter: 'The walk to the mic', from: T.three,
    sound(S) {
      FW.clockCues(S, { t0: T.three, run: [[TICK1, T.stand + 0.35]], out: T.stand + 0.3, x: CLK.x, what: '2:50, still running from "now"' });
      S.cue('chair_scrape', T.up, { x: 620, what: 'you rise; the chair scrapes' });
      S.cue('wobble', T.forget, { x: OUT.x, what: 'your legs wobble like jelly, in front of your table' });
      S.cue('clap_crowd', T.claps + 0.2, { x: 960, what: 'everyone claps' });
      S.cue('clap_crowd', T.why1 + 0.1, { x: 960, what: 'the giant hands clap, the sound rings: too loud' });
      S.cue('stare_sting', T.staring, { x: 760, what: 'the child, unblinking' });
      S.cue('whoosh', T.mic + 0.3, { x: 960, what: 'the aisle stretches, the mic stand shrinks away' });
      S.bed('footsteps', T.walk, T.two - 0.1, { what: 'the long trudge' });
      S.cue('whoosh', T.forty - 0.1, { x: 1500, what: 'the camera pulls back to the sign: MIC 40 KM' });
      FW.clockCues(S, { t0: T.two, run: [[T.thirty, T.brain - 0.6]], out: T.brain - 0.85, what: '2:30' });
      S.cue('mic_feedback', T.micW, { x: 960, what: 'you grab the mic: it howls' });
      S.cue('pop', T.opening, { x: 1000, what: 'the brain holds up his card' });
      S.cue('card_flip', T.nothingW, { x: 1000, what: 'the brain\'s card flips: blank' });
      S.silence(T.silence - 0.26, T.next - 0.16);
      S.cue('tumbleweed', T.silence + 0.05, { x: 960, what: 'a tumbleweed rolls across the dance floor' });
      S.cue('cricket', T.silence + 0.5, { x: 1100, what: 'a cricket on your table' });
      S.cue('door_shut', T.building + 0.45, { x: DOOR.x, what: 'the EXIT door swings shut behind the brain' });
    },
    shots: [
      { at: T.three, name: '"Three minutes. You stand up.": THE CLOCK swings in over the wall, still running (2:50); you rise from your chair', in: FW.WIPE,
        draw(c) {
          const t = c.t, rise = seg(t, T.up - 0.15, T.up + 0.45, 'inOutSine');
          FW.atTable(c, { cam: FW.CAM_WALL, lookAt: FACE, all: { expr: 'surprised' }, you: { rise, expr: 'scared', sweat: 0.6, tremble: 1, look: [0.5, -0.1] } });
          FW.clock(c, { t0: T.three, out: T.stand + 0.3, secs: FW.clockSecs(t, [[NOW, 180, 'run']]), x: CLK.x, y: CLK.y, scale: CLK.scale, minText: CLK.minText });
        } },
      { at: T.legs, name: '"Your legs forget how to be legs.": you, just up, in front of your own table (your empty chair, your plate), your legs wobbling like jelly',
        draw(c) {
          const t = c.t, wob = seg(t, T.legs, T.forget + 0.2);
          c.camera({ x: 1000, y: 530, zoom: lerp(1.5, 1.6, seg(t, T.legs, T.claps)) });
          FW.guests(c, { you: false, all: { expr: 'surprised' }, lookAt: OUT_FACE, who: { child: { expr: 'stare', spoon: true } },
            between: row => { if (row === 'mid') standOut(c, { pose: 'jelly', wob, t, expr: 'scared', sweat: 0.8, look: [0.1, 0.4] }); } });
        } },
      { at: T.claps, name: '"Everyone claps, why is clapping so loud?": the room claps; giant hands clap in front of you, sound rings, you flinch', in: 'cut',
        draw(c) {
          const t = c.t, big = seg(t, T.why1 - 0.15, T.why1 + 0.25, 'outBack'), z = lerp(1.0, 1.35, seg(t, T.why1 - 0.2, T.why1 + 0.4, 'inOutSine'));
          c.camera({ x: 960, y: 470, zoom: z });
          FW.guests(c, { all: { pose: 'clap', expr: 'delighted', t }, who: { child: { pose: 'clap', expr: 'stare' } }, you: false,
            between: row => { if (row === 'mid') standOut(c, { pose: 'stand', expr: t > T.why1 ? 'scared' : 'worried', tremble: big > 0 ? 3 : 1, look: [0, 0.2] }); } });
          if (big > 0) { c.screen(); const k = 0.5 + 0.5 * Math.cos(t * 14);
            FW.rings(c.g, 960, 380, 120, t, big); FW.bigHand(c.g, 960, 1080 - 230 * big, 1.25, -1, k); FW.bigHand(c.g, 960, 1080 - 230 * big, 1.25, 1, k); c.reset(); }
        } },
      { at: T.child, name: '"Why is a child staring at you?": close on the child at the front table, unblinking, a spoon in a fist',
        draw(c) {
          const t = c.t, z = lerp(2.5, 2.85, seg(t, T.child, T.mic, 'inOutSine'));
          c.camera({ x: 560, y: 470, zoom: z });
          FW.guests(c, { all: { pose: 'clap', expr: 'happy', t }, who: { child: { pose: 'sit', expr: 'stare', spoon: true, look: [0.35, -0.05], nod: 0.08 * seg(t, T.staring, T.staring + 0.4) } }, you: false });
        } },
      { at: T.mic, name: '"Why is the microphone so far away?": the aisle stretches; the mic stand shrinks into the distance', in: 'cut',
        draw(c) {
          const t = c.t, k = seg(t, T.mic + 0.2, T.far + 0.5, 'inOutCubic');
          FW.aisleShot(c, k, { you: { sweat: 0.7 }, front: { all: { expr: 'surprised' } } });
        } },
      { at: T.walk, name: '"You walk, it feels like 40 kilometers.": a desert road; you trudge with a water bottle; the camera pulls back to the sign, MIC 40 KM', in: FW.WIPE,
        draw(c) {
          const t = c.t, out = seg(t, T.forty - 0.2, T.forty + 0.6, 'inOutCubic');
          c.camera({ x: lerp(700, 960, out), y: lerp(690, 540, out), zoom: lerp(1.55, 1.0, out) });
          FW.desert(c, { time: t });
          const P = FW.roadAt(lerp(-420, -300, seg(t, T.walk, T.two)), 1.5);
          FW.you(c, { x: P.x, y: P.y, s: P.s * 1.05, face: 1, pose: 'trudge', walk: t * 0.9, expr: 'tired', sweat: 1, look: [0.4, 0] });
        } },
      { at: T.two, name: '"Two minutes 30, you are holding the microphone.": THE CLOCK, 2:30; you at the mic, both hands on it', in: FW.WIPE,
        draw(c) {
          const t = c.t, grab = t > T.holding;
          FW.atMic(c, { cam: { x: 1220, y: 460, zoom: 2.0 }, you: { pose: 'hold_mic', micStand: true, expr: 'scared', sweat: 1, tremble: grab ? 2 : 1, look: [0.2, 0] } });
          // shake lines round your grip on the mic (screen px, under the couple's faces, travelling only a little way out)
          if (grab) { c.screen(); FW.rings(c.g, 978, 425, 105, t, 1 - seg(t, T.micW + 0.6, T.micW + 1.1), { spread: 0.3 }); c.reset(); }
          FW.clock(c, { t0: T.two, out: T.brain - 0.85, secs: FW.clockSecs(t, [[0, 150, 'stop'], [T.thirty, 150, 'run']]) });
        } },
      { at: T.brain, name: '"Your brain says, don\'t worry, I have an opening.": inside your head, the brain, calm, holds up his card', in: FW.WIPE,
        draw(c) {
          const t = c.t, card = t > T.opening - 0.1;
          c.camera({ x: 900, y: 560, zoom: lerp(1.0, 1.08, seg(t, T.brain, T.andThen)) });
          FW.headRoom(c, {});
          const B = FW.HEAD.brain;
          // the mug in his left hand from the start ('mugL'), so it stays there when the card comes up in his right (no jump)
          FW.brain(c, { x: B.x, y: B.y, s: B.s, face: 1, pose: card ? 'hold_card' : undefined, hold: 'mugL', card: card ? { label: 'OPENING' } : null, expr: 'calm', talk: BRAIN_LINE, phase: t, look: [0.3, -0.1] });
        } },
      { at: T.andThen, name: '"And then it says, good evening.": you at the mic: "Good evening." (your mouth moves)', in: 'cut',
        draw(c) {
          const t = c.t;
          FW.atMic(c, { cam: { x: 1150, y: 420, zoom: lerp(2.5, 2.7, seg(t, T.andThen, T.nothing)) }, you: { pose: 'hold_mic', talk: YOU_LINE, expr: t > YOU_LINE[1] ? 'worried' : 'polite', sweat: 0.8, look: [0, 0.1] } });
        } },
      { at: T.nothing, name: '"And then nothing,": the brain\'s card flips over: blank', in: 'cut',
        draw(c) {
          const t = c.t;
          c.camera({ x: 900, y: 560, zoom: 1.12 });
          FW.headRoom(c, {});
          const B = FW.HEAD.brain;
          FW.brain(c, { x: B.x, y: B.y, s: B.s, face: 1, pose: 'hold_card', hold: 'mugL', card: { label: 'OPENING', blank: seg(t, T.nothingW, T.nothingW + 0.25) }, expr: t > T.nothingW + 0.2 ? 'confused' : 'calm', look: [-0.3, -0.3] });
        } },
      { at: T.silence, name: '"Silence.": the whole room silent and staring; a tumbleweed rolls across the dance floor; a cricket on your table', in: 'cut',
        draw(c) {
          const t = c.t, u = seg(t, T.silence, T.left + 0.3);
          c.camera({ x: 960, y: 540, zoom: 1.0 });
          FW.guests(c, { all: { expr: 'flat', look: [0, 0.1] }, you: false, speaker: { pose: 'hold_mic', tremble: 1 }, plate: { steam: 0.85 },
            between: (row) => { if (row === 'mid') FW.prop(c.g, 'cricket', 1010, 498, 0.5, { t, time: t }); } });
          FW.card(c, 'tumbleweed', { roll: u, y: 930, scale: 0.9, k: 1, time: t });
        } },
      { at: T.left, name: '"The brain has left the building.": the brain walks out through the EXIT door with his mug; it swings shut', in: 'cut',
        draw(c) {
          const t = c.t, B = FW.HEAD.brain, w = seg(t, T.left, T.building + 0.1, 'inOutSine'), gone = seg(t, T.building + 0.05, T.building + 0.35);
          const open = seg(t, T.building - 0.45, T.building - 0.1) * (1 - seg(t, T.building + 0.35, T.building + 0.55, 'inCubic'));
          c.camera({ x: 900, y: 560, zoom: 1.0 });
          const H = FW.headRoom(c, { door: open, slam: seg(t, T.building + 0.5, T.building + 1.2) }), dw = H.doorway;
          // he walks back to the door (smaller as he goes), then through it: past the left jamb he is clipped to the doorway's light
          if (gone < 1) { const g = c.g; g.save(); g.globalAlpha *= 1 - gone;
            if (w > 0.55) { g.beginPath(); g.rect(dw.x, 0, 1920, dw.y + dw.h); g.clip(); }
            FW.brain(c, { x: lerp(B.x, DOOR.x, w), y: lerp(B.y, DOOR.y, w), s: B.s * lerp(1, 0.78, w) * (1 - 0.1 * gone), face: -1, pose: 'walk_out', hold: 'mug', walk: t * 2.2, expr: 'calm' }); g.restore(); }
          c.impact(T.building + 0.5, 0.3, 8);
        } },
    ],
  });
})();
