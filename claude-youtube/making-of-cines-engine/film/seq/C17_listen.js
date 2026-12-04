/* C17 · HOW CLAUDE LISTENS AND MAKES SOUND ("Mostly, Claude listens with earshot" to "The author's ears decide.")
   The studio: the headphones marked earshot plug into the laptop, and the real sound work is shown on its real data. earshot's
   verdict on Autopilot's Stable Audio car door (strong, z +4.1); a rank of four voice takes (V10c 6.7 first); a window found in a
   long take (One Too Many M06b, 11.0 s for 25.5 s, z +4.9); House Ealdholt's six bells, five heard as a doorbell, the sixth (a
   deeper prompt) passing. Stable Audio on the CPU, its real command and prompt; texture, source and space lit in the prompt; the
   "no music" it does not hear; a CC0 latch from One Too Many's drawer instead of a click it could not make. Lyria's request and
   its take (T2, about $0.08); the take came back in C major and moves up 3 semitones into the series key, E-flat. The three
   voices: this narration (Gemini, Leda: its own loudness, live), Kokoro, ElevenLabs. Demucs splits take 5 of the D-Word into
   voice and background; Whisper's word times for this very narration run on the clock. Two loudness meters (-14 YouTube, -18
   film). Its limits: "robotic" in a forced choice; a quiet piano lost under a loud bed. The headphones go to the director's chair. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C17'));
  const { seg, clamp, lerp, ease } = FILM;
  MK.add({
    d_wf_cardoor: 'out/media/d/d_wf_cardoor.png', d_wf_v10c: 'out/media/d/d_wf_v10c.png', d_wf_m06b: 'out/media/d/d_wf_m06b.png',
    d_wf_bell: 'out/media/d/d_wf_bell.png', d_wf_latch2: 'out/media/d/d_wf_latch2.png', d_wf_lyria_t2: 'out/media/d/d_wf_lyria_t2.png',
    d_wf_kokoro: 'out/media/d/d_wf_kokoro.png', d_wf_eleven: 'out/media/d/d_wf_eleven.png',
    d_wf_k05_mix: 'out/media/d/d_wf_k05_mix.png', d_wf_k05_voice: 'out/media/d/d_wf_k05_voice.png', d_wf_k05_bg: 'out/media/d/d_wf_k05_bg.png',
    d_wf_bed_loud: 'out/media/d/d_wf_bed_loud.png', d_wf_piano_quiet: 'out/media/d/d_wf_piano_quiet.png',
  });
  const T = {
    a: MKD.chapter('C17'), earshot: Wend('listens with'), free: W('free ear models'), cpu: W('ordinary processor'),
    ask: W('Ask it if'), car: W('car door closing'), verdict: W('verdict'), verdictEnd: Wend('verdict'),
    ranks: W('It ranks'), several: W('several takes'), finds: W('finds the best'), window: W('window in a'),
    bells: W('Bells for a'), doorbell: W('doorbell'), deeper: W('deeper prompt'), passed: W('passed'),
    effects: W('Effects come from'), stable: W('Stable Audio'), locally: W('locally'), forFree: W('for free'),
    describe: W('Describe the texture'), texture: W('texture'), source: W('source and'), space: W('the space'),
    never: W('Never ask it'), noMusic: W('no music'), hear: W('hear the no'), theNo: Wend('hear the no'),
    tiny: W('Tiny clicks'), latches: W('latches'), recordings: W('free recordings'),
    score: W('Score and songs'), lyria: W('come from', { after: FILM.W('Score and songs', { after: MKD.chapter('C17') }) }), cents: W('cents a cue'),
    key: W('comes back in any key'), anyKey: W('any key'), measures: W('measures it and'), shifts: W('shifts it'),
    voices: W('Voices come from'), gemini: W('Gemini'), reading: W('reading this'),
    separator: W('A separator'), splits: W('splits voice'), music: W('from music'), whisper: W('Whisper'), every: W('every word'),
    mix: W('And every mix'), louder: W('louder for YouTube'), quieter: W('quieter for film'),
    limits: W('Its limits'), robotic: W('robotic'), misses: W('misses quiet'), loud: W('loud sound'),
    rule: W("So the handbook's"), plain: W('plain'), claudeM: W('Claude measures', { after: W("So the handbook's") }), ears: W("author's ears"), decide: W('decide'), decideEnd: Wend('decide'),
  };
  T.kokoro = W('or', { after: T.reading });   // "or Kokoro" (the names themselves are spelt two ways by Whisper)
  T.eleven = W('or', { after: T.kokoro + 0.1 });   // "or ElevenLabs"
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.62, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  const PROMPT = 'a family car door closing with a solid thunk, outdoors on a quiet driveway, close perspective, no music';
  // word indices in PROMPT: a(0) family(1) car(2) door(3) closing(4) with(5) a(6) solid(7) thunk,(8) outdoors(9) on(10) a(11)
  // quiet(12) driveway,(13) close(14) perspective,(15) no(16) music(17)
  const SP = { source: [0, 3], texture: [6, 8], space: [9, 13], no: [16, 17] };
  const promptCard = (c, x, y, w, h, spans, o) => {
    const g = c.g; MKD.card(g, x, y, w, h, { title: 'the prompt · seed 7 · 3 s', band: C.TEAL_D });
    MKD.prose(g, PROMPT, x + 60, y + 200, w - 120, Object.assign({ px: 74, lh: 168, spans }, o || {}));
  };
  const SA_CMD = 'audiocpp_cli --task gen --family stable_audio --backend cpu --threads 2 --text "' + PROMPT + '" --duration-seconds 3 --seed 7 --out car_door_close.wav';

  FILM.seq({
    id: 'C17', title: 'How Claude listens and makes sound', chapter: 'How Claude listens and makes sound', from: T.a, bg: BG,
    sound(S) {
      S.cue('click', T.earshot + 0.35, { x: 950 });
      S.cue('ding', T.verdict + 0.1, { x: 1300 });
      S.cue('wrong', T.doorbell + 0.1, { x: 700 });
      S.cue('found', T.passed + 0.05, { x: 1500 });
      S.cue('drawer_open', T.recordings - 0.2, { x: 1300 });
      S.cue('feature_chime', T.shifts + 0.12, { x: 620 });
    },
    shots: [
      // ---------------------------------------------------------------- the studio: the headphones plug into the laptop
      { at: T.a, name: 'the studio: the earshot headphones plug into the laptop; the command, free, on the CPU', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.06, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t;
          const plug = seg(t, T.earshot + 0.05, T.earshot + 0.4, 'inOutCubic');
          const lis = seg(t, T.earshot + 0.4, T.earshot + 0.8);
          MKD.studio(c, { color: BG, chairOpts: { name: 'OSITA MILES' }, laptopScreen: (q, sx, sy, sw, sh) => { MKD.miniTerm(q, sx, sy, sw, sh, [], {}); if (lis > 0) { q.save(); q.globalAlpha *= lis; MKD.ear(q, sx + 120, sy + 200, 0.95, {}); MKD.envWave(q, t - 3, t + 0.4, sx + 210, sy + 120, sw - 250, 160, { now: t, color: C.TEAL, step: 12 }); q.restore(); } },
            desk: q => MKD.headphones(q, 1010, 770 - 112, 0.52, { label: 'earshot', cable: [lerp(1040, 900, plug), lerp(790, 740, plug)] }) });
          hero(c, { x: 1730, y: 1012, s: 0.64, look: [1, 0.25], turn: 0.25, blinks: [T.a + 2.6, T.cpu + 0.3] });
          // the terminal: the real check that earshot's ears load (sound.md §1)
          MKD.slideIn(g, t, T.earshot + 0.2, 0, -60, () => MKD.term(g, 960, 60, 880, 220, { t, px: 40, rows: [{ cmd: 'earshot doctor --load', at: T.earshot + 0.45, cps: 22 }] }));
          MKD.slideIn(g, t, T.free + 0.1, 60, 0, () => MK.chip(g, 'free · MIT licence', 1170, 370, { px: 44, color: C.ORANGE }));
          MKD.slideIn(g, t, T.cpu + 0.05, 60, 0, () => MK.chip(g, 'runs on the CPU', 1590, 370, { px: 44, color: C.TEAL }));
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'How Claude listens and makes sound', { x: 1225, y: 190, scale: 0.45 });   // clear of the studio shelf
        } },
      // ---------------------------------------------------------------- match: the car door's verdict
      { at: T.ask, name: 'earshot match: the Stable Audio car door, verdict strong (z +4.1)', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MKD.term(g, 100, 70, 1420, 270, { t, px: 38, rows: [
            { cmd: 'earshot match car_door_close.wav "a car door closing"', at: T.ask + 0.15, cps: 34 },
            { out: 'strong (z +4.1; would rank #1 among 322)', at: T.verdict, color: C.GOLD, lit: t > T.verdict } ] });
          MKD.card(g, 100, 470, 1060, 420, { title: 'a car door · a Stable Audio take', band: C.TEAL });
          MKD.wave(g, 'd_wf_cardoor', 140, 600, 980, 250, { reveal: seg(t, T.ask + 0.2, T.car + 0.6), playhead: t > T.car ? seg(t, T.car, T.verdict + 0.6) : null });
          // the verdict
          MKD.popAt(g, t, T.verdict, 1350, 620, () => { MKD.card(g, 1210, 520, 300, 200, { fill: C.GREEN, r: 26 }); MKD.text(g, 'strong', 1360, 600, { px: 66, weight: 900, color: '#FFFFFF', align: 'center', outline: 9 }); MKD.text(g, 'z +4.1', 1360, 668, { px: 48, weight: 900, color: '#FFFFFF', align: 'center' }); });
          hero(c, { x: 1730, y: 1040, s: 0.6, pose: t > T.verdict + 0.3 ? 'thumbs_up' : 'stand', expr: t > T.verdict + 0.2 ? 'happy' : 'neutral', look: [1, -0.25], turn: 0.3, blinks: [T.ask + 1.4] });
        } },
      // ---------------------------------------------------------------- rank and find
      { at: T.ranks, name: 'earshot rank: four takes of one line (V10c 6.7 first); earshot find: a window in a long take', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // rank: Autopilot's refrain, re-voiced, ranked against one description (audio/vo/refrain_v2.json)
          MKD.card(g, 80, 80, 860, 860, { title: 'rank', band: C.TEAL });
          MKD.text(g, '"a frightened man speaking', 120, 240, { px: 44, weight: 800, color: '#4A4F59' }); MKD.text(g, 'fast and out of breath, gasping"', 120, 296, { px: 44, weight: 800, color: '#4A4F59' });
          const RK = [['V10c', 6.7], ['V10d', 5.7], ['V10b', 3.9], ['V10 · old', 3.4]];
          RK.forEach(([n, v], i) => {
            const ry = 400 + i * 128, k = seg(t, T.ranks + 0.15 + i * 0.12, T.ranks + 0.75 + i * 0.12, 'outCubic');
            if (i === 0 && t > T.several) { MKD.rr(g, 104, ry - 52, 812, 108, 16); g.fillStyle = 'rgba(242,195,122,0.45)'; g.fill(); }
            MKD.text(g, n, 130, ry, { px: 48, weight: 900 });
            MKD.rr(g, 430, ry - 26, 380 * (v / 7) * k, 52, 12); MKD.fs(g, i === 0 ? C.GREEN : '#9AA3AE', 3.4);
            MKD.text(g, v.toFixed(1), 900, ry, { px: 48, weight: 900, align: 'right' });
          });
          // find: One Too Many's Lyria take M06b (62 s); earshot finds its best window at 11.0 s, 25.5 s long (score/windows.json)
          MKD.slideIn(g, t, T.finds - 0.15, 80, 0, () => {
            MKD.card(g, 990, 80, 860, 860, { title: 'find', band: C.ORANGE });
            MKD.text(g, '"a slightly lopsided electric', 1030, 240, { px: 44, weight: 800, color: '#4A4F59' }); MKD.text(g, 'piano trio groove"', 1030, 296, { px: 44, weight: 800, color: '#4A4F59' });
            const u = seg(t, T.finds + 0.2, T.window + 0.5, 'inOutCubic'), a = lerp(0.62, 11.0 / 62, u), b = a + 25.5 / 62;
            MKD.wave(g, 'd_wf_m06b', 1030, 430, 780, 200, { window: [a, Math.min(1, b)] });
            MKD.text(g, '0 s', 1030, 690, { px: 40, weight: 800, color: '#6A7180' }); MKD.text(g, '62 s', 1810, 690, { px: 40, weight: 800, color: '#6A7180', align: 'right' });
            if (u >= 1) { MK.chip(g, '11.0 s → 36.5 s', 1420, 790, { px: 48, color: C.ORANGE }); MKD.text(g, 'z +4.9', 1420, 880, { px: 48, weight: 900, align: 'center' }); }
          });
        } },
      // ---------------------------------------------------------------- the bells: five doorbells, then a deeper prompt
      { at: T.bells, name: 'House Ealdholt: six bell takes; five heard as a doorbell; the sixth, a deeper prompt, passes', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.035, x: 1500, y: 700 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#D9C6E8');
          MK.chip(g, 'HOUSE EALDHOLT · the opening', 960, 110, { px: 46, color: '#6A4E93' });
          // claude-game/crownfall-ealdholt-opening/audio/sfx_sa/check.json, L10_bell: the forced choice against "a doorbell"
          const P = ['100%', '100%', '94%', '91%', '84%'], SEED = [520, 1520, 2520, 3520, 4520, 5520];
          for (let i = 0; i < 6; i++) {
            const cx = 120 + (i % 3) * 580, cy = 200 + Math.floor(i / 3) * 420, w = 520, h = 370;
            const tin = T.bells + 0.1 + i * 0.12; if (t < tin) continue;
            const flip = i < 5 ? seg(t, T.doorbell + i * 0.14, T.doorbell + 0.25 + i * 0.14) : 0;
            const pass = i === 5 ? seg(t, T.passed, T.passed + 0.3) : 0, deep = i === 5 ? seg(t, T.deeper, T.deeper + 0.3) : 0;
            g.save(); g.globalAlpha *= seg(t, tin, tin + 0.25);
            MKD.card(g, cx, cy, w, h, { fill: pass > 0 ? '#E3F2E1' : flip > 0.5 ? '#FBE3E0' : '#FFFFFF' });
            MKD.text(g, 'take ' + (i + 1), cx + 30, cy + 52, { px: 48, weight: 900 }); MKD.text(g, 'seed ' + SEED[i], cx + w - 30, cy + 52, { px: 40, weight: 800, color: '#6A7180', align: 'right' });
            if (i < 5) {
              if (flip < 0.5) MKD.bell(g, cx + w / 2, cy + 200, 1.1, {});
              else { MKD.doorbell(g, cx + 150, cy + 200, 1.0); MKD.text(g, 'a doorbell', cx + 220, cy + 180, { px: 48, weight: 900, color: C.RED }); MKD.text(g, P[i], cx + 220, cy + 238, { px: 48, weight: 900, color: C.RED }); }
            } else {
              if (deep <= 0) MKD.bell(g, cx + w / 2, cy + 200, 1.1, {});
              else { g.globalAlpha *= 1; MKD.text(g, '"a big low cathedral bell', cx + 30, cy + 128, { px: 40, weight: 800, color: '#4A4F59', maxW: w - 60 }); MKD.text(g, 'toll, deep loud bong …"', cx + 30, cy + 178, { px: 40, weight: 800, color: '#4A4F59', maxW: w - 60 });
                MKD.wave(g, 'd_wf_bell', cx + 30, cy + 220, w - 60, 90, { reveal: seg(t, T.deeper + 0.1, T.passed), color: C.TEAL_D }); }
              if (pass > 0) { MKD.text(g, 'a church bell', cx + 30, cy + 334, { px: 48, weight: 900, color: C.GREEN }); MKD.tick(g, cx + w - 60, cy + 326, 26); }
            }
            g.restore();
          }
        } },
      // ---------------------------------------------------------------- Stable Audio on the processor
      { at: T.effects, name: 'Stable Audio on the CPU: the real command and prompt typed; the take draws in', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 760, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MKD.term(g, 90, 70, 1380, 460, { t, px: 38, rows: [{ cmd: SA_CMD, at: T.effects + 0.15, cps: 74 }] });
          const done = T.effects + 0.15 + SA_CMD.length / 74;
          MKD.card(g, 90, 600, 1380, 400, { title: 'car_door_close.wav', band: C.TEAL, bandH: 80, titlePx: 44 });
          MKD.wave(g, 'd_wf_cardoor', 130, 700, 1300, 270, { reveal: seg(t, done, done + 0.7), color: C.TEAL_D });
          MKD.slideIn(g, t, T.locally, 60, 0, () => MK.chip(g, 'on the CPU', 1700, 220, { px: 48, color: C.TEAL }));
          MKD.slideIn(g, t, T.forFree, 60, 0, () => MK.chip(g, 'free', 1700, 320, { px: 54, color: C.ORANGE }));
          hero(c, { x: 1700, y: 1050, s: 0.6, pose: t > T.forFree + 0.2 ? 'thumbs_up' : 'think', expr: t > T.forFree + 0.2 ? 'happy' : 'neutral', look: [1, -0.15], turn: 0.3, blinks: [T.effects + 1.1, T.locally + 0.4] });
        } },
      // ---------------------------------------------------------------- texture, source, space
      { at: T.describe, name: 'the prompt: texture, source and space light in turn', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 900, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          promptCard(c, 110, 110, 1700, 620, [
            { from: SP.texture[0], to: SP.texture[1], k: seg(t, T.texture, T.texture + 0.35), color: C.ORANGE, label: 'texture', chip: C.ORANGE },
            { from: SP.source[0], to: SP.source[1], k: seg(t, T.source, T.source + 0.35), color: '#7FC3CF', label: 'source', chip: C.TEAL },
            { from: SP.space[0], to: SP.space[1], k: seg(t, T.space, T.space + 0.4), color: '#A9D49A', label: 'space', chip: C.GREEN },
          ]);
          hero(c, { x: 1740, y: 1000, s: 0.36, pose: 'point', look: [1, -0.6], turn: 0.4, blinks: [T.describe + 1.2] });
        } },
      // ---------------------------------------------------------------- the no it does not hear
      { at: T.never, name: '"no music": the no is struck out (the encoder ignores it); a music note sneaks into the take', in: 'cut', push: { from: 1.03, to: 1.08, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const k = seg(t, T.noMusic, T.noMusic + 0.4), gone = seg(t, T.hear, T.theNo + 0.2);
          promptCard(c, 110, 110, 1700, 620, [{ from: SP.no[0], to: SP.no[1], k, color: '#F4A39B' }, { from: SP.no[0], to: SP.no[0], k: 0.001, fadeK: gone, strike: gone }]);
          // the take, with a note slipping into it
          MKD.card(g, 110, 780, 1300, 230, {});
          MKD.wave(g, 'd_wf_cardoor', 150, 800, 1220, 190, { color: C.TEAL_D });
          const nk = seg(t, T.hear - 0.1, T.theNo + 0.5, 'inOutCubic');
          if (nk > 0) { const nx = lerp(1500, 1000, nk), ny = lerp(650, 900, nk) - 40 * Math.sin(nk * Math.PI); g.save(); g.globalAlpha *= clamp(nk * 3, 0, 1); MKD.musicNote(g, nx, ny, 0.9 + 0.1 * Math.sin(t * 8), { color: C.ORANGE }); g.restore(); }
          hero(c, { x: 1660, y: 1000, s: 0.4, pose: t > T.hear ? 'shrug' : 'stand', expr: t > T.hear ? 'confused' : 'neutral', look: [1, -0.4], turn: 0.4, blinks: [T.never + 0.9] });
        } },
      // ---------------------------------------------------------------- tiny foley: CC0 recordings
      { at: T.tiny, name: 'a click Stable Audio could not make (no match); a drawer of CC0 recordings: the latch', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 1300, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // Autopilot's cable_click: the generated click heard as no match (z -0.5); One Too Many's CC0 latch2 replaced it (gen/picks.json)
          MKD.card(g, 80, 110, 760, 560, { title: 'a small plastic click', band: '#6A7180' });
          MKD.text(g, 'Stable Audio take', 120, 270, { px: 46, weight: 800, color: '#4A4F59' });
          MKD.slideIn(g, t, T.tiny + 0.5, 0, 30, () => { MKD.cross(g, 300, 430, 60); MKD.text(g, 'no match', 400, 410, { px: 52, weight: 900, color: C.RED }); MKD.text(g, 'z −0.5', 400, 470, { px: 46, weight: 900, color: C.RED }); });
          const dk = seg(t, T.recordings - 0.3, T.recordings + 0.4, 'outCubic');
          MKD.drawer(g, 1000, 760, 800, 190, { k: dk, label: 'CC0 recordings', files: ['latch1', 'latch2', 'knock1', 'tap1', 'clink3', 'creak', 'cork', 'tick1'].map(n => ({ name: n, lit: n === 'latch2' && t > T.recordings + 0.4 })) });
          // the latch lifts out of the drawer with its waveform
          const up = seg(t, T.recordings + 0.45, T.recordings + 1.0, 'outCubic');
          if (up > 0) { g.save(); g.globalAlpha *= clamp(up * 2, 0, 1); MKD.card(g, 1040, 110 + (1 - up) * 160, 720, 300, { title: 'latch2 · CC0', band: C.GREEN }); MKD.wave(g, 'd_wf_latch2', 1080, 230 + (1 - up) * 160, 640, 160, { color: C.TEAL_D }); g.restore(); }
          hero(c, { x: 640, y: 1050, s: 0.42, face: 1, pose: t > T.recordings + 0.4 ? 'point' : 'stand', look: [1, -0.2], turn: 0.4, blinks: [T.tiny + 1.0] });
        } },
      // ---------------------------------------------------------------- Lyria
      { at: T.score, name: 'Lyria: the real request typed (the series bed T2); its take comes back; about $0.08 a cue', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 800, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          MKD.term(g, 90, 70, 1440, 560, { t, px: 36, rows: [
            { cmd: 'POST v1beta/interactions  {"model": "lyria-3.5", "input": "Instrumental background music for a cheeky, comic narrated video … about 90 seconds … Purely instrumental: no vocals … In E-flat major, in tune at A = 440."}', at: T.score + 0.1, cps: 62 } ] });
          const back = T.lyria + 1.2;
          MKD.card(g, 90, 690, 1440, 300, { title: 'the take · 90 s', band: C.ORANGE, bandH: 80, titlePx: 44 });
          MKD.wave(g, 'd_wf_lyria_t2', 130, 790, 1360, 180, { reveal: seg(t, back, back + 0.9), color: C.TEAL_D });
          MKD.slideIn(g, t, T.cents, 0, 50, () => { MKD.card(g, 1590, 160, 270, 200, { fill: '#FFF3C4' }); MKD.text(g, '$0.08', 1725, 230, { px: 72, weight: 900, align: 'center' }); MKD.text(g, 'a cue', 1725, 305, { px: 48, weight: 800, align: 'center', color: '#4A4F59' }); });
          hero(c, { x: 1720, y: 1060, s: 0.5, pose: 'think', look: [1, -0.3], turn: 0.3, blinks: [T.score + 1.3, T.lyria + 0.9] });
        } },
      // ---------------------------------------------------------------- the key
      { at: T.key, name: 'the key dial: asked E-flat, T2 came back in C major; measured, then shifted +3 into E-flat (all five beds listed)', in: 'cut', push: { from: 1.0, to: 1.04, x: 700, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          // audio/score_plan_series.json: asked E-flat; T1 E-flat, T2 C major, T3 and T5 G major, T4 D major; moved 0, +3, -4, +1, -4
          const meas = seg(t, T.measures - 0.2, T.measures + 0.3, 'outBack'), sh = seg(t, T.shifts, T.shifts + 0.55, 'inOutCubic');
          const at = sh > 0 ? lerp(0, 3, sh) : lerp(7.5, 0, meas);
          MKD.keyDial(g, 560, 560, 380, { at, lit: sh >= 1 ? 3 : null, from: t > T.measures ? 0 : null });
          const lab = sh >= 1 ? ['E♭ major · the series key', C.ORANGE] : sh > 0 ? ['+3 semitones', C.RED] : t > T.measures ? ['came back in C major', '#6A7180'] : ['any key', '#6A7180'];
          MK.chip(g, lab[0], 560, 1010, { px: 48, color: lab[1] });
          // the five Lyria beds and the shift each took
          MKD.card(g, 1160, 140, 680, 760, { title: 'five beds → E♭', band: C.TEAL });
          [['T1', 'E♭', '0'], ['T2', 'C', '+3'], ['T3', 'G', '−4'], ['T4', 'D', '+1'], ['T5', 'G', '−4']].forEach(([n, k, d], i) => {
            const ry = 300 + i * 120; if (i === 1) { MKD.rr(g, 1184, ry - 50, 632, 100, 14); g.fillStyle = 'rgba(242,195,122,0.5)'; g.fill(); }
            MKD.text(g, n, 1210, ry, { px: 50, weight: 900 }); MKD.text(g, k, 1420, ry, { px: 50, weight: 900, align: 'center' }); MKD.text(g, d, 1780, ry, { px: 50, weight: 900, align: 'right', color: d === '0' ? '#6A7180' : C.RED });
          });
        } },
      // ---------------------------------------------------------------- the voices
      { at: T.voices, name: 'three voices: this narration (Gemini, Leda, its own loudness, live), Kokoro, ElevenLabs', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 1100, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const lanes = [['Gemini · Leda', T.gemini, '#FFFFFF'], ['Kokoro · am_michael', T.kokoro, '#FFFFFF'], ['ElevenLabs · George', T.eleven, '#FFFFFF']];
          lanes.forEach(([name, tl], i) => {
            const y = 110 + i * 310, on = t > tl - 0.1, x = 520, w = 1330, h = 260;
            g.save(); g.globalAlpha *= on ? 1 : 0.5; MKD.card(g, x, y, w, h, { fill: on ? '#FFFFFF' : '#EEF3F2' });
            MKD.text(g, name, x + 40, y + 56, { px: 52, weight: 900, color: on ? INK : '#6A7180' });
            if (i === 0) { MKD.envWave(g, t - 5.5, t + 1.2, x + 40, y + 100, w - 80, 130, { now: t, color: C.TEAL }); if (t > T.reading) MK.chip(g, 'now', x + w - 40 - (w - 80) * 1.2 / 6.7, y + 56, { px: 40, color: C.RED }); }
            else MKD.wave(g, i === 1 ? 'd_wf_kokoro' : 'd_wf_eleven', x + 40, y + 100, w - 80, 130, { color: on ? C.TEAL_D : '#9AA3AE', reveal: on ? seg(t, tl - 0.1, tl + 0.6) : 1 });
            g.restore();
          });
          const look = t > T.eleven ? [1, 0.55] : t > T.kokoro ? [1, 0.15] : [1, -0.3];
          hero(c, { x: 270, y: 1040, s: 0.6, face: 1, pose: t > T.reading && t < T.kokoro ? 'point' : 'stand', expr: t > T.reading && t < T.kokoro ? 'happy' : 'neutral', look, turn: 0.35, blinks: [T.voices + 1.2, T.kokoro + 0.5] });
        } },
      // ---------------------------------------------------------------- separator and Whisper
      { at: T.separator, name: 'Demucs splits take 5 into voice and background; Whisper\'s word times for this narration run on the clock', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const sp = seg(t, T.splits, T.splits + 0.6, 'inOutCubic'), wk = seg(t, T.whisper - 0.15, T.whisper + 0.3, 'outCubic');
          const top = lerp(140, 70, wk);
          MKD.text(g, 'the take', 110, top + 70, { px: 48, weight: 900 });
          MKD.wave(g, 'd_wf_k05_mix', 420, top, 1400, 140, { color: INK });
          const vy = top + lerp(0, 190, sp), by = top + lerp(0, 360, sp) * (1 - 0.18 * wk);
          if (sp > 0) {
            g.save(); g.globalAlpha *= sp; MKD.text(g, 'voice', 110, vy + 70, { px: 48, weight: 900, color: C.TEAL_D }); MKD.text(g, 'background', 110, by + 70, { px: 48, weight: 900, color: C.ORANGE }); g.restore();
            MKD.wave(g, 'd_wf_k05_voice', 420, vy, 1400, 140, { color: C.TEAL_D }); MKD.wave(g, 'd_wf_k05_bg', 420, by, 1400, 140, { color: C.ORANGE });
          }
          // Whisper: this narration's own words on the clock (audio/vo/words.json)
          if (wk > 0) {
            g.save(); g.globalAlpha *= wk; const y0 = lerp(1080, 700, wk);
            MKD.card(g, 60, y0, 1800, 330, { title: 'Whisper · every word on the clock', band: C.TEAL_D, bandH: 76, titlePx: 42 });
            const a = t - 2.6, b = t + 1.0, X = x => 100 + 1720 * (x - a) / (b - a);
            for (let s = Math.ceil(a); s <= b; s++) { line(g, X(s), y0 + 270, X(s), y0 + 300, 3, '#6A7180'); MKD.text(g, s + ' s', X(s), y0 + 316 - 0, { px: 32, weight: 800, align: 'center', color: '#6A7180' }); }
            for (const w of FILM.wordsIn(a, b)) { const x0 = Math.max(100, X(w.t0)), x1 = Math.min(1820, X(Math.max(w.t0 + 0.12, FILM.spokenEnd(w)))); if (x1 - x0 < 14) continue; const said = w.t0 <= t;
              MKD.rr(g, x0, y0 + 110, x1 - x0 - 6, 140, 12); MKD.fs(g, said ? '#FFE3B8' : '#F1F4F6', 3); if (x1 - x0 > 60) MKD.text(g, w.w.replace(/[.,:;?!]+$/, ''), x0 + 10, y0 + 180, { px: 44, weight: 900, color: said ? INK : '#9AA3AE', maxW: x1 - x0 - 24 }); }
            line(g, X(t), y0 + 96, X(t), y0 + 264, 5, C.RED);
            g.restore();
          }
        } },
      // ---------------------------------------------------------------- loudness
      { at: T.mix, name: 'two loudness meters: -14 LUFS for YouTube, -18 LUFS for film', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const M = [['YouTube', -14, T.louder, C.RED], ['film', -18, T.quieter, C.TEAL_D]];
          M.forEach(([name, v, tl, col], i) => {
            const x = 520 + i * 880, y = 660, r = 360, rise = seg(t, T.mix + 0.3 + i * 0.2, tl + 0.3, 'outBack');
            const val = lerp(-36, v, rise) + (rise >= 1 ? 0.35 * Math.sin(t * 7 + i) : 0);
            MKD.meter(g, x, y, r, { min: -36, max: -6, value: val, target: v, targetColor: C.ORANGE, ticks: [{ v: -30, label: '−30' }, { v: -24, label: '−24' }, { v: -18, label: '−18' }, { v: -12, label: '−12' }, { v: -6, label: '−6' }], color: col });
            MKD.text(g, name, x, y + 110, { px: 64, weight: 900, align: 'center' });
            if (t > tl) MKD.slideIn(g, t, tl, 0, 30, () => MKD.text(g, (v < 0 ? '−' : '') + Math.abs(v) + ' LUFS', x, y + 200, { px: 64, weight: 900, align: 'center', color: col }));
          });
        } },
      // ---------------------------------------------------------------- the limits
      { at: T.limits, name: 'its limits: a forced choice rates a synthetic voice "robotic"', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E3D3C3');
          // One Too Many's dispatcher (audio/README.md): every voice tried rated nearer "a robotic text-to-speech voice"
          MKD.card(g, 100, 110, 1300, 560, { title: 'forced choice · a synthetic voice', band: '#6A7180' });
          MKD.speaker(g, 230, 400, 1.3, {});
          // no numbers were recorded, only that every voice tried came out nearer the robotic description
          [['a woman speaking calmly'], ['a robotic text-to-speech voice']].forEach(([s], i) => {
            const ry = 300 + i * 190, win = i === 1 && t > T.robotic;
            MKD.rr(g, 380, ry - 60, 990, 130, 16); g.fillStyle = win ? 'rgba(217,68,59,0.16)' : 'rgba(28,28,28,0.05)'; g.fill(); if (win) { g.lineWidth = 4; g.strokeStyle = C.RED; g.stroke(); }
            MKD.text(g, s, 420, ry + 4, { px: 52, weight: 900, color: win ? C.RED : t > T.robotic ? '#9AA3AE' : INK });
          });
          const ak = seg(t, T.robotic - 0.25, T.robotic + 0.1, 'outCubic');
          if (ak > 0) { g.save(); g.globalAlpha *= ak; MKD.arrow(g, 190, 520, lerp(200, 378, ak), 496, { bend: -40, color: C.RED, lw: 12, head: 40 }); g.restore(); }
          hero(c, { x: 1680, y: 1050, s: 0.6, pose: t > T.robotic ? 'hand_mouth' : 'stand', expr: t > T.robotic ? 'surprised' : 'neutral', look: [1, -0.3], turn: 0.35, blinks: [T.limits + 0.8] });
        } },
      { at: T.misses, name: 'a quiet piano under a loud bed: the ear model misses it', in: 'cut', push: { from: 1.02, to: 1.08, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E3D3C3');
          MKD.card(g, 100, 200, 1400, 600, {});
          MKD.wave(g, 'd_wf_bed_loud', 140, 300, 1320, 400, { color: '#9AA3AE' });
          MKD.wave(g, 'd_wf_piano_quiet', 140, 300, 1320, 400, { color: C.ORANGE, reveal: seg(t, T.misses + 0.1, T.loud + 0.4) });
          MK.chip(g, 'a loud bed', 420, 260, { px: 44, color: '#6A7180' });
          MKD.slideIn(g, t, T.misses + 0.3, 0, 30, () => { MKD.musicNote(g, 1180, 230, 0.55, { color: C.ORANGE }); MK.chip(g, 'quiet piano', 1300, 300, { px: 40, color: C.ORANGE }); });
          // the ear model: a question mark
          MKD.slideIn(g, t, T.loud, 40, 0, () => { g.beginPath(); g.arc(1700, 470, 140, 0, 7); MKD.fs(g, '#FFFFFF', 4.6); MKD.ear(g, 1660, 480, 1.1, {}); MKD.text(g, '?', 1760, 440, { px: 120, weight: 900, color: C.RED, align: 'center', outline: 12 }); });
          MK.chip(g, 'earshot', 1700, 660, { px: 40, color: C.TEAL });
        } },
      // ---------------------------------------------------------------- the rule
      { at: T.rule, name: 'the rule: the laptop measures; the headphones go from the laptop to the empty director\'s chair', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 1000, y: 620 },
        draw(c) {
          const g = c.g, t = c.t;
          const fly = seg(t, T.ears - 0.55, T.decide + 0.1, 'inOutCubic');
          const hx = lerp(1010, 1330, fly), hy = lerp(658, 1012 - 300 - 150 * 0.52, fly) - Math.sin(fly * Math.PI) * 260;
          MKD.studio(c, { color: BG,
            laptopScreen: (q, sx, sy, sw, sh) => { MKD.miniTerm(q, sx, sy, sw, sh, []); if (t > T.claudeM - 0.1) { MKD.text(q, '−18.9 LUFS', sx + sw / 2, sy + 150, { px: 64, weight: 900, color: '#E8ECF2', align: 'center', mono: true }); MKD.text(q, '−2.1 dBTP', sx + sw / 2, sy + 240, { px: 56, weight: 900, color: C.GOLD, align: 'center', mono: true }); MKD.text(q, 'LRA 12.3 LU', sx + sw / 2, sy + 316, { px: 44, weight: 800, color: '#B9C3D0', align: 'center', mono: true }); } },
            desk: q => { if (fly <= 0) MKD.headphones(q, 1010, 658, 0.52, { label: 'earshot', cable: [900, 740] }); } });
          if (fly > 0) MKD.headphones(g, hx, hy, 0.52, { rot: -0.2 * Math.sin(fly * Math.PI), label: fly >= 1 ? 'earshot' : null });
          const lookAtChair = t > T.ears - 0.6;
          hero(c, { x: 1730, y: 1012, s: 0.66, look: lookAtChair ? [1, 0.35] : [1, 0.1], turn: 0.3, nod: FILM.nod(t, [T.decide + 0.15]) * 0.5, expr: t > T.decide ? 'happy' : 'neutral', blinks: [T.rule + 1.6, T.plain + 0.5] });
        } },
    ],
  });
})();
