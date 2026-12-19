/* C17 · HOW CLAUDE LISTENS AND MAKES SOUND ("Mostly, Claude listens with earshot" to "The author's ears decide.")
   The studio: the headphones marked earshot plug into the laptop, and the real sound work is shown on its real data. earshot's
   verdict on Autopilot's Stable Audio car door (strong, z +4.1); a rank of four voice takes (V10c 6.7 first); a window found in a
   long take (One Too Many M06b, 11.0 s for 25.5 s); House Ealdholt's six bells, five heard as a doorbell, the sixth (a deeper
   prompt) passing. Stable Audio on the CPU, its real command and prompt; texture, source and space lit in the prompt; the
   "no music" it does not hear; a CC0 latch from One Too Many's drawer instead of a click it could not make. Lyria's request and
   its take (T2, about $0.08); the take came back in C major and moves up 3 semitones into the series key, E-flat. The three
   voices: this narration (Gemini, Leda: its own loudness, live), Kokoro, ElevenLabs. Demucs splits take 5 of the D-Word into
   voice and background; Whisper's word times for this very narration run on the clock. Two loudness meters (-14 YouTube, -18
   film). Its limits: "robotic" in a forced choice; a quiet piano lost under a loud bed. The headphones go to the director's chair,
   and the chapter's Copy this: Claude measures, your ears decide.
   Round 2: every layout inside x 120..1800, y 90..1000 after its push (pushes 1.02 to 1.03); rank and find are two shots; the
   prompt's tags are 52 px and "no music" has its own close-up; two commands (Stable Audio, Lyria) appear whole, as results.
   Round 3: the chapter card at the series size; the only wipe is into it (every other shot cuts or slides); rank and find are one
   split frame from "It ranks" to "Bells" (the rank stays up while the window is found); "no music" never touches the car door's
   real take (it passed): a dashed ghost take, drawn by hand and labelled "what can come back", shows the music the struck "no"
   can let in; the five-bed table fills on "measures" and lights T2's +3 on "shifts", and the key shot holds to "Gemini"; you react
   with meaning (a thumbs up at eight cents a cue, headphones on for the three voices, hands over your ears at "louder for
   YouTube"); the Copy card is an action the voice does not say ("Measure with earshot. Decide by ear."), on "The author's ears". */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C17'));
  const { seg, clamp, lerp } = FILM;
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
    ranks: W('It ranks'), several: W('several takes'), takes: W('takes', { after: W('several takes') }), finds: W('finds the best'), window: W('window in a'), long: W('long one'),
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
  T.end = MKD.chapter('C18');
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  // hands over the ears (the loudness meters, "louder for YouTube"): both hands flat at the sides of the head
  const EARS = { armL: { hik: [-108, 70], bend: -1, ul: 0.9, hand: 'flat', flip: 1, hang: Math.PI }, armR: { hik: [108, 70], bend: 1, ul: 0.9, hand: 'flat', flip: -1, hang: Math.PI } };
  const PROMPT = 'a family car door closing with a solid thunk, outdoors on a quiet driveway, close perspective, no music';
  // word indices in PROMPT: a(0) family(1) car(2) door(3) closing(4) with(5) a(6) solid(7) thunk,(8) outdoors(9) on(10) a(11)
  // quiet(12) driveway,(13) close(14) perspective,(15) no(16) music(17)
  const SP = { source: [0, 3], texture: [6, 8], space: [9, 13] };
  const SA_CMD = 'audiocpp_cli --task gen --family stable_audio --backend cpu --threads 2 --text "' + PROMPT + '" --duration-seconds 3 --seed 7 --out car_door_close.wav';
  const GREY = '#6A7180';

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
      // the push holds the floor line (y 1012) and the desk's left end still, so nothing drifts to an edge
      { at: T.a, name: 'the studio: the earshot headphones plug into the laptop; the command, free, on the CPU', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.025, x: 700, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          const plug = seg(t, T.earshot + 0.05, T.earshot + 0.4, 'inOutCubic');
          const lis = seg(t, T.earshot + 0.4, T.earshot + 0.8);
          MKD.studio(c, { color: BG, chairOpts: { name: 'OSITA MILES' }, laptopScreen: (q, sx, sy, sw, sh) => { MKD.miniTerm(q, sx, sy, sw, sh, [], {}); if (lis > 0) { q.save(); q.globalAlpha *= lis; MKD.ear(q, sx + 120, sy + 200, 0.95, {}); MKD.envWave(q, t - 3, t + 0.4, sx + 210, sy + 120, sw - 250, 160, { now: t, color: C.TEAL, step: 12 }); q.restore(); } },
            desk: q => MKD.headphones(q, 1010, 770 - 112, 0.52, { label: 'earshot', cable: [lerp(1040, 900, plug), lerp(790, 740, plug)] }) });
          hero(c, { x: 1730, y: 1012, s: 0.64, look: [1, 0.25], turn: 0.25, blinks: [T.a + 2.6, T.cpu + 0.3] });
          // the terminal: the real check that earshot's ears load (sound.md §1)
          MKD.slideIn(g, t, T.earshot + 0.2, 0, -60, () => MKD.term(g, 900, 100, 880, 210, { t, px: 42, rows: [{ who: 'shell', text: 'earshot doctor --load', at: T.earshot + 0.45, cps: 22 }] }));
          MKD.slideIn(g, t, T.free + 0.05, 60, 0, () => MK.chip(g, 'free · MIT licence', 1120, 385, { px: 48, color: C.ORANGE }));
          MKD.slideIn(g, t, T.cpu + 0.05, 60, 0, () => MK.chip(g, 'runs on the CPU', 1570, 385, { px: 48, color: C.TEAL }));
          // the chapter card at the series size (STAGE.chapterCard's default, as in every chapter); it is gone before the terminal
          // slides in on "earshot"
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.75, 'How Claude listens and makes sound');
        } },
      // ---------------------------------------------------------------- match: the car door's verdict
      { at: T.ask, name: 'earshot match: the Stable Audio car door, verdict strong (z +4.1)', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MKD.term(g, 120, 100, 1440, 300, { t, px: 38, rows: [
            { who: 'shell', text: 'earshot match car_door_close.wav "a car door closing"', at: T.ask + 0.1, cps: 38 },
            { out: 'strong (z +4.1; would rank #1 among 322)', at: T.verdict, color: C.GOLD, lit: t > T.verdict } ] });
          MKD.card(g, 120, 480, 1040, 420, { title: 'a car door · a Stable Audio take', band: C.TEAL });
          MKD.wave(g, 'd_wf_cardoor', 160, 610, 960, 250, { reveal: seg(t, T.ask + 0.2, T.car + 0.6), playhead: t > T.car ? seg(t, T.car, T.verdict + 0.6) : null });
          // the verdict
          MKD.popAt(g, t, T.verdict, 1360, 620, () => { MKD.card(g, 1210, 520, 300, 200, { fill: C.GREEN, r: 26 }); MKD.text(g, 'strong', 1360, 600, { px: 66, weight: 900, color: '#FFFFFF', align: 'center', outline: 9 }); MKD.text(g, 'z +4.1', 1360, 668, { px: 48, weight: 900, color: '#FFFFFF', align: 'center' }); });
          hero(c, { x: 1700, y: 1000, pose: t > T.verdict + 0.3 ? 'thumbs_up' : 'stand', expr: t > T.verdict + 0.2 ? 'happy' : 'neutral', look: [1, -0.25], turn: 0.3, blinks: [T.ask + 1.4] });
        } },
      // ---------------------------------------------------------------- rank and find: one split frame
      // round 3: the rank stays up while the window is found (it was a 1.5 s shot). The rank card enters centred; on "finds" it moves
      // to the left half and the find card slides in on the right, so both stay up to "Bells"
      { at: T.ranks, name: 'rank and find, one split frame: four takes of one line ranked (V10c 6.7 first); on "finds" the best window in a long take (One Too Many M06b, 11.0 s to 36.5 s of 62 s) slides in beside it', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const RW = 820, FW = 820, mv = seg(t, T.finds - 0.1, T.finds + 0.45, 'inOutCubic'), RX = lerp(550, 120, mv);
          // rank: Autopilot's refrain, re-voiced, ranked against one description (audio/vo/refrain_v2.json)
          MKD.card(g, RX, 100, RW, 880, { title: 'rank · four takes of a line', band: C.TEAL });
          MKD.text(g, '"a frightened man …"', RX + 40, 262, { px: 52, weight: 800, color: '#4A4F59', maxW: RW - 80 });
          const RK = [['V10c', 6.7], ['V10d', 5.7], ['V10b', 3.9], ['V10 · old', 3.4]], lose = seg(t, T.takes, T.takes + 0.3);
          RK.forEach(([n, v], i) => {
            const ry = 420 + i * 140, k = seg(t, T.ranks + 0.1 + i * 0.1, T.ranks + 0.6 + i * 0.1, 'outCubic');
            g.save(); if (i > 0) g.globalAlpha *= 1 - 0.6 * lose;
            if (i === 0 && t > T.several) { MKD.rr(g, RX + 20, ry - 60, RW - 40, 120, 18); g.fillStyle = 'rgba(242,195,122,0.5)'; g.fill(); }
            MKD.text(g, n, RX + 40, ry, { px: 56, weight: 900 });
            MKD.rr(g, RX + 370, ry - 30, 300 * (v / 7) * k, 60, 14); MKD.fs(g, i === 0 ? C.GREEN : '#9AA3AE', 3.4);
            MKD.text(g, v.toFixed(1), RX + RW - 36, ry, { px: 56, weight: 900, align: 'right' });
            g.restore();
          });
          // find: One Too Many's Lyria take M06b (62 s); earshot finds its best window at 11.0 s, 25.5 s long (score/windows.json)
          MKD.slideIn(g, t, T.finds - 0.1, 220, 0, () => {
            const FX = 980, WX = FX + 40, WW = FW - 80;
            MKD.card(g, FX, 100, FW, 880, { title: 'find · the best window', band: C.ORANGE });
            MKD.text(g, '"a lopsided piano groove"', FX + 40, 262, { px: 52, weight: 800, color: '#4A4F59', maxW: FW - 80 });
            const u = seg(t, T.finds + 0.35, T.window + 0.5, 'inOutCubic'), a = lerp(0.58, 11.0 / 62, u), b = a + 25.5 / 62;
            MKD.wave(g, 'd_wf_m06b', WX, 390, WW, 300, { window: [a, Math.min(1, b)] });
            MKD.text(g, '0 s', WX, 760, { px: 48, weight: 800, color: GREY }); MKD.text(g, '62 s', WX + WW, 760, { px: 48, weight: 800, color: GREY, align: 'right' });
            MKD.slideIn(g, t, T.window + 0.5, 0, 30, () => MK.chip(g, '11.0 s → 36.5 s', WX + WW * (11.0 + 12.75) / 62, 870, { px: 56, color: C.ORANGE }));
          }, 0.5);
        } },
      // ---------------------------------------------------------------- the bells: five doorbells, then a deeper prompt
      { at: T.bells, name: 'House Ealdholt: six bell takes; five heard as a doorbell; the sixth, a deeper prompt, passes', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 580 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#D9C6E8');
          MK.chip(g, 'HOUSE EALDHOLT · the opening', 960, 130, { px: 48, color: '#6A4E93' });
          // claude-game/crownfall-ealdholt-opening/audio/sfx_sa/check.json, L10_bell: the forced choice against "a doorbell"
          const P = ['100%', '100%', '94%', '91%', '84%'];
          for (let i = 0; i < 6; i++) {
            const cx = 140 + (i % 3) * 560, cy = 210 + Math.floor(i / 3) * 400, w = 520, h = 370;
            const tin = T.bells + 0.1 + i * 0.12; if (t < tin) continue;
            const flip = i < 5 ? seg(t, T.doorbell + i * 0.14, T.doorbell + 0.25 + i * 0.14) : 0;
            const pass = i === 5 ? seg(t, T.passed, T.passed + 0.3) : 0, deep = i === 5 ? seg(t, T.deeper, T.deeper + 0.3) : 0;
            g.save(); g.globalAlpha *= seg(t, tin, tin + 0.25);
            MKD.card(g, cx, cy, w, h, { fill: pass > 0 ? '#E3F2E1' : flip > 0.5 ? '#FBE3E0' : '#FFFFFF' });
            MKD.text(g, 'take ' + (i + 1), cx + 30, cy + 54, { px: 52, weight: 900 });
            if (i < 5) {
              if (flip < 0.5) MKD.bell(g, cx + w / 2, cy + 210, 1.15, {});
              else { MKD.doorbell(g, cx + 130, cy + 215, 1.05); MKD.text(g, 'a doorbell', cx + 210, cy + 190, { px: 52, weight: 900, color: C.RED }); MKD.text(g, P[i], cx + 210, cy + 254, { px: 52, weight: 900, color: C.RED }); }
            } else {
              if (deep <= 0) MKD.bell(g, cx + w / 2, cy + 210, 1.15, {});
              else { MKD.text(g, '"a big low cathedral', cx + 30, cy + 122, { px: 48, weight: 800, color: '#4A4F59', maxW: w - 60 }); MKD.text(g, 'bell toll …"', cx + 30, cy + 176, { px: 48, weight: 800, color: '#4A4F59', maxW: w - 60 });
                MKD.wave(g, 'd_wf_bell', cx + 30, cy + 214, w - 60, 80, { reveal: seg(t, T.deeper + 0.1, T.passed), color: C.TEAL_D }); }
              if (pass > 0) { MKD.text(g, 'a church bell', cx + 30, cy + 332, { px: 52, weight: 900, color: C.GREEN }); MKD.tick(g, cx + w - 60, cy + 326, 28); }
            }
            g.restore();
          }
        } },
      // ---------------------------------------------------------------- Stable Audio on the processor
      { at: T.effects, name: 'Stable Audio on the CPU: the real command, whole; the take draws in', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 800, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the command appears whole on "Stable Audio" (a result, not typing: the prompt is read in the next shot)
          MKD.term(g, 120, 100, 1320, 430, { t, px: 36, rows: [{ who: 'shell', text: SA_CMD, at: T.stable - 0.1, cps: 4000 }] });
          MKD.card(g, 120, 590, 1320, 380, { title: 'car_door_close.wav', band: C.TEAL, bandH: 80, titlePx: 48 });
          MKD.wave(g, 'd_wf_cardoor', 160, 690, 1240, 250, { reveal: seg(t, T.stable + 0.3, T.locally + 0.4), color: C.TEAL_D });
          MKD.slideIn(g, t, T.locally, 60, 0, () => MK.chip(g, 'on the CPU', 1630, 220, { px: 52, color: C.TEAL }));
          MKD.slideIn(g, t, T.forFree, 60, 0, () => MK.chip(g, 'free', 1630, 330, { px: 60, color: C.ORANGE }));
          hero(c, { x: 1660, y: 1000, s: 0.58, pose: t > T.forFree + 0.2 ? 'thumbs_up' : 'think', expr: t > T.forFree + 0.2 ? 'happy' : 'neutral', look: [1, -0.15], turn: 0.3, blinks: [T.effects + 1.1, T.locally + 0.4] });
        } },
      // ---------------------------------------------------------------- texture, source, space
      { at: T.describe, name: 'the prompt: texture, source and space light in turn, each with its tag', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          MKD.card(g, 120, 110, 1680, 800, { title: 'the prompt · seed 7 · 3 s', band: C.TEAL_D });
          MKD.prose(g, PROMPT, 190, 330, 1540, { px: 70, lh: 215, spans: [
            { from: SP.texture[0], to: SP.texture[1], k: seg(t, T.texture, T.texture + 0.35), color: C.ORANGE, label: 'texture', chip: C.ORANGE, labelPx: 52 },
            { from: SP.source[0], to: SP.source[1], k: seg(t, T.source, T.source + 0.35), color: '#7FC3CF', label: 'source', chip: C.TEAL, labelPx: 52 },
            { from: SP.space[0], to: SP.space[1], k: seg(t, T.space, T.space + 0.4), color: '#A9D49A', label: 'space', chip: C.GREEN, labelPx: 52 },
          ] });
        } },
      // ---------------------------------------------------------------- the no it does not hear
      // round 3 (honesty): the car door's real take passed, so the stray music is never drawn into it. Under the prompt's real last
      // words a dashed ghost take, drawn by hand and labelled "what can come back", shows what the struck "no" can bring in
      { at: T.never, name: '"no music", close: the no is struck out (the encoder does not hear it); a dashed ghost take, not the real one, shows what can come back: the thunk with music under it', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const k = seg(t, T.noMusic, T.noMusic + 0.4), gone = seg(t, T.hear, T.theNo + 0.2);
          MKD.card(g, 120, 110, 1380, 360, { title: 'the prompt, its last words', band: C.TEAL_D });
          MKD.prose(g, '… close perspective, no music', 180, 330, 1280, { px: 84, spans: [{ from: 3, to: 4, k, color: '#F4A39B' }, { from: 3, to: 3, k: 0.001, fadeK: gone, strike: gone }] });
          // the ghost take: a dashed outline and a hand-drawn wave (a thunk, then the music the "no" let in)
          const gk = seg(t, T.noMusic + 0.2, T.noMusic + 0.6), mk = seg(t, T.hear - 0.1, T.theNo + 0.5, 'inOutCubic');
          if (gk > 0) {
            g.save(); g.globalAlpha *= gk;
            MKD.rr(g, 120, 560, 1380, 400, 26); g.fillStyle = 'rgba(255,255,255,0.42)'; g.fill();
            g.setLineDash([26, 18]); g.lineWidth = 5; g.strokeStyle = GREY; g.stroke(); g.setLineDash([]);
            MKD.text(g, 'what can come back', 170, 630, { px: 52, weight: 900, color: GREY });
            const N = 84, x0 = 180, dx = 15, cy = 810;
            for (let i = 0; i < N; i++) {
              const x = x0 + i * dx, thunk = 0.95 * Math.exp(-i / 5) + 0.05;
              const mus = i > 6 ? mk * clamp((i - 6) / 8, 0, 1) * (0.42 + 0.22 * Math.sin(i * 0.85) + 0.12 * Math.sin(i * 2.3 + t * 3)) : 0;
              const hT = 220 * thunk, hM = 220 * mus;
              if (hM > hT) line(g, x, cy - hM / 2, x, cy + hM / 2, 9, C.ORANGE);
              line(g, x, cy - hT / 2, x, cy + hT / 2, 9, '#7C8594');
            }
            if (mk > 0) { const nx = lerp(1560, 1180, mk), ny = lerp(560, 730, mk) - 50 * Math.sin(mk * Math.PI); g.save(); g.globalAlpha *= clamp(mk * 3, 0, 1); MKD.musicNote(g, nx, ny, 0.9 + 0.08 * Math.sin(t * 8), { color: C.ORANGE }); g.restore(); }
            g.restore();
          }
          hero(c, { x: 1680, y: 1000, s: 0.58, pose: t > T.hear ? 'shrug' : 'stand', expr: t > T.hear ? 'confused' : 'neutral', look: [1, -0.4], turn: 0.4, blinks: [T.never + 0.9] });
        } },
      // ---------------------------------------------------------------- tiny foley: CC0 recordings
      { at: T.tiny, name: 'a click Stable Audio could not make (no match); a drawer of CC0 recordings: the latch', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // Autopilot's cable_click: the generated click heard as no match (z -0.5); One Too Many's CC0 latch2 replaced it (gen/picks.json)
          MKD.card(g, 120, 100, 740, 470, { title: 'a small plastic click', band: GREY });
          MKD.text(g, 'a Stable Audio take', 160, 250, { px: 48, weight: 800, color: '#4A4F59' });
          MKD.slideIn(g, t, T.tiny + 0.5, 0, 30, () => { MKD.cross(g, 260, 420, 64); MKD.text(g, 'no match', 370, 395, { px: 56, weight: 900, color: C.RED }); MKD.text(g, 'z −0.5', 370, 460, { px: 48, weight: 900, color: C.RED }); });
          const dk = seg(t, T.recordings - 0.3, T.recordings + 0.4, 'outCubic');
          MKD.drawer(g, 1010, 730, 760, 190, { k: dk, label: 'CC0 recordings', files: ['latch1', 'latch2', 'knock1', 'tap1', 'clink3', 'creak', 'cork', 'tick1'].map(n => ({ name: n, lit: n === 'latch2' && t > T.recordings + 0.4 })) });
          // the latch lifts out of the drawer with its waveform
          const up = seg(t, T.recordings + 0.45, T.recordings + 1.0, 'outCubic');
          if (up > 0) { g.save(); g.globalAlpha *= clamp(up * 2, 0, 1); MKD.card(g, 1030, 100 + (1 - up) * 160, 720, 300, { title: 'latch2 · CC0', band: C.GREEN }); MKD.wave(g, 'd_wf_latch2', 1070, 220 + (1 - up) * 160, 640, 160, { color: C.TEAL_D }); g.restore(); }
          hero(c, { x: 520, y: 1000, s: 0.5, face: 1, pose: t > T.recordings + 0.4 ? 'point' : 'stand', look: [1, -0.2], turn: 0.4, blinks: [T.tiny + 1.0] });
        } },
      // ---------------------------------------------------------------- Lyria
      { at: T.score, name: 'Lyria: the real request (the series bed T2), whole; its take comes back; about $0.08 a cue', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          MKD.term(g, 120, 100, 1320, 500, { t, px: 38, rows: [
            { who: 'claude', text: 'POST v1beta/interactions  {"model": "lyria-3.5",', at: T.score + 0.05, cps: 4000, lit: t > T.lyria + 0.5 },
            { text: '  "input": "Instrumental background music for a cheeky, comic narrated video … about 90 seconds … Purely instrumental: no vocals … In E-flat major, in tune at A = 440."}', at: T.score + 0.2 } ] });
          const back = T.lyria + 1.0;
          MKD.card(g, 120, 650, 1320, 320, { title: 'the take · 90 s', band: C.ORANGE, bandH: 80, titlePx: 48 });
          MKD.wave(g, 'd_wf_lyria_t2', 160, 750, 1240, 190, { reveal: seg(t, back, back + 0.9), color: C.TEAL_D });
          MKD.slideIn(g, t, T.cents, 0, 50, () => { MKD.card(g, 1510, 150, 270, 200, { fill: '#FFF3C4' }); MKD.text(g, '$0.08', 1645, 220, { px: 72, weight: 900, align: 'center' }); MKD.text(g, 'a cue', 1645, 295, { px: 48, weight: 800, align: 'center', color: '#4A4F59' }); });
          // you, on "eight cents a cue": a keen look up at the price and a thumbs up
          const cheap = t > T.cents + 0.15;
          hero(c, Object.assign({ x: 1660, y: 1000, s: 0.56, pose: cheap ? 'thumbs_up' : 'think', look: cheap ? [0.2, -0.9] : [1, -0.3], turn: 0.3, blinks: [T.score + 1.3, T.lyria + 0.9] }, cheap ? MKC.MOODS.keen : {}));
        } },
      // ---------------------------------------------------------------- the key
      { at: T.key, name: 'the key dial: asked E-flat, T2 came back in C major; measured, then shifted +3 into E-flat (all five beds listed)', in: 'cut', push: { from: 1.0, to: 1.02, x: 760, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          // audio/score_plan_series.json: asked E-flat; T1 E-flat, T2 C major, T3 and T5 G major, T4 D major; moved 0, +3, -4, +1, -4
          const meas = seg(t, T.measures - 0.2, T.measures + 0.3, 'outBack'), sh = seg(t, T.shifts, T.shifts + 0.55, 'inOutCubic');
          const at = sh > 0 ? lerp(0, 3, sh) : lerp(7.5, 0, meas);
          MKD.keyDial(g, 560, 500, 360, { at, lit: sh >= 1 ? 3 : null, from: t > T.measures ? 0 : null });
          const lab = sh >= 1 ? ['E♭ major · the series key', C.ORANGE] : sh > 0 ? ['+3 semitones', C.RED] : t > T.measures ? ['came back in C major', GREY] : ['any key', GREY];
          MK.chip(g, lab[0], 560, 935, { px: 52, color: lab[1] });
          // the five Lyria beds: (round 3) each key appears on "measures", the shift each took on "shifts", T2's +3 lit last
          MKD.card(g, 1110, 130, 650, 790, { title: 'five Lyria beds', band: C.TEAL });
          MKD.text(g, 'bed', 1160, 272, { px: 48, weight: 800, color: GREY }); MKD.text(g, 'key', 1390, 272, { px: 48, weight: 800, color: GREY, align: 'center' }); MKD.text(g, 'shift', 1700, 272, { px: 48, weight: 800, color: GREY, align: 'right' });
          [['T1', 'E♭', '0'], ['T2', 'C', '+3'], ['T3', 'G', '−4'], ['T4', 'D', '+1'], ['T5', 'G', '−4']].forEach(([n, k, d], i) => {
            const ry = 378 + i * 108, rk = seg(t, T.measures - 0.1 + i * 0.08, T.measures + 0.2 + i * 0.08), dk = seg(t, T.shifts + i * 0.08, T.shifts + 0.3 + i * 0.08);
            if (i === 1 && dk > 0) { g.save(); g.globalAlpha *= dk; MKD.rr(g, 1134, ry - 50, 602, 100, 14); g.fillStyle = 'rgba(242,195,122,0.5)'; g.fill(); g.restore(); }
            MKD.text(g, n, 1160, ry, { px: 52, weight: 900, color: rk > 0 ? INK : '#9AA3AE' });
            if (rk > 0) { g.save(); g.globalAlpha *= rk; MKD.text(g, k, 1390, ry, { px: 52, weight: 900, align: 'center' }); g.restore(); }
            if (dk > 0) { g.save(); g.globalAlpha *= dk; MKD.text(g, d, 1700, ry, { px: 52, weight: 900, align: 'right', color: d === '0' ? GREY : C.RED }); g.restore(); }
          });
        } },
      // ---------------------------------------------------------------- the voices
      { at: T.gemini - 0.45, name: 'three voices: this narration (Gemini, Leda, its own loudness, live), Kokoro, ElevenLabs; you listen in headphones', in: 'cut', push: { from: 1.0, to: 1.02, x: 1100, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const lanes = [['Gemini · Leda', T.gemini], ['Kokoro · am_michael', T.kokoro], ['ElevenLabs · George', T.eleven]];
          lanes.forEach(([name, tl], i) => {
            const y = 110 + i * 300, on = t > tl - 0.1, x = 500, w = 1300, h = 260;
            g.save(); g.globalAlpha *= on ? 1 : 0.5; MKD.card(g, x, y, w, h, { fill: on ? '#FFFFFF' : '#EEF3F2' });
            MKD.text(g, name, x + 40, y + 56, { px: 52, weight: 900, color: on ? INK : GREY });
            if (i === 0) { MKD.envWave(g, t - 5.5, t + 1.2, x + 40, y + 100, w - 80, 130, { now: t, color: C.TEAL }); if (t > T.reading) MK.chip(g, 'now', x + w - 40 - (w - 80) * 1.2 / 6.7, y + 56, { px: 48, color: C.RED }); }
            else MKD.wave(g, i === 1 ? 'd_wf_kokoro' : 'd_wf_eleven', x + 40, y + 100, w - 80, 130, { color: on ? C.TEAL_D : '#9AA3AE', reveal: on ? seg(t, tl - 0.1, tl + 0.6) : 1 });
            g.restore();
          });
          const look = t > T.eleven ? [1, 0.55] : t > T.kokoro ? [1, 0.15] : [1, -0.3];
          const fig = hero(c, { x: 270, y: 1000, s: 0.58, face: 1, pose: t > T.reading && t < T.kokoro ? 'point' : 'stand', ...(t > T.reading && t < T.kokoro ? MKC.MOODS.smile : {}), look, turn: 0.35, blinks: [T.gemini + 0.6, T.kokoro + 0.5] });
          // you listen: a pair of headphones drops onto your head as the first voice plays (round 3, a reaction that means something)
          const hk = seg(t, T.gemini - 0.3, T.gemini + 0.1, 'outCubic');
          if (fig && fig.A && fig.A.head && hk > 0) { const R = fig.A.headR, sH = R / 140 / 0.84 * 1.08; g.save(); g.globalAlpha *= clamp(hk * 2, 0, 1);
            MKD.headphones(g, fig.A.head[0], fig.A.head[1] - 169 * sH * 0.84 - (1 - hk) * 160, sH, {}); g.restore(); }
        } },
      // ---------------------------------------------------------------- separator and Whisper
      { at: T.separator, name: 'Demucs splits take 5 into voice and background (large, centred); Whisper\'s word times for this narration run on the clock', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#BFD9D6');
          const sp = seg(t, T.splits, T.splits + 0.6, 'inOutCubic'), wk = seg(t, T.whisper - 0.4, T.whisper + 0.2, 'inOutCubic');
          // three rows, large and centred; as the Whisper strip arrives they tighten upward
          const rh = lerp(190, 120, wk), gap = lerp(210, 140, wk), top = lerp(220 + (1 - sp) * 200, 100, wk);
          const rows = [['the take', 'd_wf_k05_mix', INK, 0], ['voice', 'd_wf_k05_voice', C.TEAL_D, 1], ['background', 'd_wf_k05_bg', C.ORANGE, 2]];
          rows.forEach(([name, img, col, i]) => {
            const y = top + gap * i * (i === 0 ? 1 : sp); if (i > 0 && sp <= 0) return;
            g.save(); if (i > 0) g.globalAlpha *= clamp(sp * 1.6, 0, 1);
            MKD.text(g, name, 130, y + rh / 2, { px: lerp(56, 48, wk), weight: 900, color: col === INK ? INK : col });
            MKD.wave(g, img, 480, y, 1320, rh, { color: col });
            g.restore();
          });
          // Whisper: this narration's own words on the clock (audio/vo/words.json)
          if (wk > 0) {
            g.save(); g.globalAlpha *= wk; const y0 = lerp(1080, 560, wk);
            MKD.card(g, 120, y0, 1680, 380, { title: 'Whisper · every word on the clock', band: C.TEAL_D, bandH: 80, titlePx: 48 });
            const a = t - 2.4, b = t + 1.0, X = x => 160 + 1600 * (x - a) / (b - a);
            for (let s = Math.ceil(a); s <= b; s++) { line(g, X(s), y0 + 300, X(s), y0 + 326, 3, GREY); MKD.text(g, s + ' s', X(s), y0 + 348, { px: 34, weight: 800, align: 'center', color: GREY }); }
            for (const w of FILM.wordsIn(a, b)) { const x0 = Math.max(160, X(w.t0)), x1 = Math.min(1760, X(Math.max(w.t0 + 0.12, FILM.spokenEnd(w)))); if (x1 - x0 < 14) continue; const said = w.t0 <= t;
              MKD.rr(g, x0, y0 + 120, x1 - x0 - 6, 150, 12); MKD.fs(g, said ? '#FFE3B8' : '#F1F4F6', 3); if (x1 - x0 > 60) MKD.text(g, w.w.replace(/[.,:;?!]+$/, ''), x0 + 10, y0 + 195, { px: 50, weight: 900, color: said ? INK : '#9AA3AE', maxW: x1 - x0 - 24 }); }
            line(g, X(t), y0 + 104, X(t), y0 + 284, 5, C.RED);
            g.restore();
          }
        } },
      // ---------------------------------------------------------------- loudness
      { at: T.mix, name: 'two loudness meters: -14 LUFS for YouTube, -18 LUFS for film; you cover your ears at "louder", and smile at "quieter"', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 860, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const M = [['YouTube', -14, T.louder, C.RED], ['film', -18, T.quieter, C.TEAL_D]];
          M.forEach(([name, v, tl, col], i) => {
            const x = 450 + i * 720, y = 640, r = 310, rise = seg(t, T.mix + 0.3 + i * 0.2, tl + 0.3, 'outBack');
            const val = lerp(-36, v, rise) + (rise >= 1 ? 0.35 * Math.sin(t * 7 + i) : 0);
            MKD.meter(g, x, y, r, { min: -36, max: -6, value: val, target: v, targetColor: C.ORANGE, ticks: [{ v: -30, label: '−30' }, { v: -24, label: '−24' }, { v: -18, label: '−18' }, { v: -12, label: '−12' }, { v: -6, label: '−6' }], color: col });
            MKD.text(g, name, x, y + 110, { px: 64, weight: 900, align: 'center' });
            if (t > tl) MKD.slideIn(g, t, tl, 0, 30, () => MKD.text(g, (v < 0 ? '−' : '') + Math.abs(v) + ' LUFS', x, y + 200, { px: 64, weight: 900, align: 'center', color: col }));
          });
          // you: hands over the ears on "louder for YouTube", a smile on "quieter for film" (round 3, a reaction that means something)
          const loud = t > T.louder + 0.05 && t < T.quieter - 0.05, calm = t > T.quieter + 0.15;
          hero(c, Object.assign({ x: 1690, y: 1000, s: 0.6, look: loud ? [0, 0] : [1, -0.1], turn: loud ? 0.1 : 0.35, blinks: [T.mix + 0.9] },
            loud ? Object.assign({ override: EARS }, MKC.MOODS.wince) : calm ? MKC.MOODS.smile : {}));
        } },
      // ---------------------------------------------------------------- the limits
      { at: T.limits, name: 'its limits: a forced choice rates a synthetic voice "robotic"', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E3D3C3');
          // One Too Many's dispatcher (audio/README.md): every voice tried rated nearer "a robotic text-to-speech voice"
          MKD.card(g, 120, 120, 1300, 560, { title: 'forced choice · a synthetic voice', band: GREY });
          MKD.speaker(g, 250, 410, 1.3, {});
          // no numbers were recorded, only that every voice tried came out nearer the robotic description
          [['a woman speaking calmly'], ['a robotic text-to-speech voice']].forEach(([s], i) => {
            const ry = 310 + i * 190, win = i === 1 && t > T.robotic;
            MKD.rr(g, 400, ry - 60, 990, 130, 16); g.fillStyle = win ? 'rgba(217,68,59,0.16)' : 'rgba(28,28,28,0.05)'; g.fill(); if (win) { g.lineWidth = 4; g.strokeStyle = C.RED; g.stroke(); }
            MKD.text(g, s, 440, ry + 4, { px: 52, weight: 900, color: win ? C.RED : t > T.robotic ? '#9AA3AE' : INK });
          });
          const ak = seg(t, T.robotic - 0.25, T.robotic + 0.1, 'outCubic');
          if (ak > 0) { g.save(); g.globalAlpha *= ak; MKD.arrow(g, 210, 530, lerp(220, 398, ak), 506, { bend: -40, color: C.RED, lw: 12, head: 40 }); g.restore(); }
          hero(c, { x: 1660, y: 1000, pose: t > T.robotic ? 'hand_mouth' : 'stand', expr: t > T.robotic ? 'surprised' : 'neutral', look: [1, -0.3], turn: 0.35, blinks: [T.limits + 0.8] });
        } },
      { at: T.misses, name: 'a quiet piano under a loud bed: the ear model misses it', in: 'cut', push: { from: 1.01, to: 1.03, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E3D3C3');
          MKD.card(g, 120, 200, 1300, 600, {});
          MKD.wave(g, 'd_wf_bed_loud', 160, 300, 1220, 400, { color: '#9AA3AE' });
          MKD.wave(g, 'd_wf_piano_quiet', 160, 300, 1220, 400, { color: C.ORANGE, reveal: seg(t, T.misses + 0.1, T.loud + 0.4) });
          MK.chip(g, 'a loud bed', 420, 250, { px: 48, color: GREY });
          MKD.slideIn(g, t, T.misses + 0.3, 0, 30, () => { MKD.musicNote(g, 1010, 180, 0.55, { color: C.ORANGE }); MK.chip(g, 'quiet piano', 1180, 250, { px: 48, color: C.ORANGE }); });
          // the ear model: a question mark
          MKD.slideIn(g, t, T.loud, 40, 0, () => { g.beginPath(); g.arc(1610, 480, 130, 0, 7); MKD.fs(g, '#FFFFFF', 4.6); MKD.ear(g, 1570, 490, 1.05, {}); MKD.text(g, '?', 1665, 450, { px: 116, weight: 900, color: C.RED, align: 'center', outline: 12 }); });
          MK.chip(g, 'earshot', 1610, 665, { px: 48, color: C.TEAL });
        } },
      // ---------------------------------------------------------------- the rule
      { at: T.rule, name: 'the rule: the laptop measures; the headphones leave their tag on the desk and go to the empty director\'s chair; Copy this', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 1012 },
        draw(c) {
          const g = c.g, t = c.t;
          const fly = seg(t, T.ears - 0.55, T.decide + 0.1, 'inOutCubic'), tag = 1 - seg(t, T.ears - 0.55, T.ears - 0.2);
          const hx = lerp(1010, 1330, fly), hy = lerp(658, 1012 - 300 - 150 * 0.52, fly) - Math.sin(fly * Math.PI) * 260;
          MKD.studio(c, { color: BG,
            laptopScreen: (q, sx, sy, sw, sh) => { MKD.miniTerm(q, sx, sy, sw, sh, []); if (t > T.claudeM - 0.1) { MKD.text(q, '−18.9 LUFS', sx + sw / 2, sy + 150, { px: 64, weight: 900, color: '#E8ECF2', align: 'center', mono: true }); MKD.text(q, '−2.1 dBTP', sx + sw / 2, sy + 240, { px: 56, weight: 900, color: C.GOLD, align: 'center', mono: true }); MKD.text(q, 'LRA 12.3 LU', sx + sw / 2, sy + 316, { px: 44, weight: 800, color: '#B9C3D0', align: 'center', mono: true }); } },
            desk: q => { if (fly <= 0) MKD.headphones(q, 1010, 658, 0.52, { label: 'earshot', cable: [900, 740] }); } });
          // the tag is earshot's, so it fades as the headphones lift: on the author's chair they are the author's ears
          if (fly > 0) { const rot = -0.2 * Math.sin(fly * Math.PI); MKD.headphones(g, hx, hy, 0.52, { rot });
            if (tag > 0) { g.save(); g.globalAlpha *= tag; MKD.headphones(g, hx, hy, 0.52, { rot, label: 'earshot' }); g.restore(); } }
          const lookAtChair = t > T.ears - 0.6;
          hero(c, { x: 1730, y: 1012, s: 0.66, look: lookAtChair ? [1, 0.35] : [1, 0.1], turn: 0.3, nod: FILM.nod(t, [T.decide + 0.15]) * 0.5, ...(t > T.decide ? MKC.MOODS.smile : {}), blinks: [T.rule + 1.6, T.plain + 0.5] });
          // the chapter's one thing worth copying, worded as an action (round 3: not the narration's line), on "The author's ears"
          MK.copyCard(c, 'Measure with earshot. Decide by ear.', T.ears - 0.1, T.end + 0.02);
        } },
    ],
  });
})();
