/* C15 · SOUND FOR THE D-WORD ("For the intro" to "never lose a word")
   The intro song's lyric sheet with the chapter card; the author's "Go with these lyrics", one request, about eight cents,
   and the intro plays (picture only); the sheet's "(group shout)" and the song's waveform with that bar cut out, then
   "The D-Word!" with its own sound in the pause; the wah-wah sting as a line of Python and a piano roll, played through a
   free synthesizer; Stan's line and the sting on two lanes, the sting after the last word; the silence and the clock
   (picture only), no sting; TWELVE's method; the score's notes as code and its three free sampled instruments; the hook as
   sung and as scored; "That's depressing." and cue A entering on solo piano (picture only); final v1's lanes, the takes'
   sound tall, and the author's note; the takes' lane dipping 14 dB between lines, the music up; the announcer (picture
   only) and his line's real spectrum narrowing to the speaker's band; the lanes settle under the Copy-this card.
   Three narration pauses play the film's own sound (round 3): P1 after "never on it." take 5's "Fuck you both.", the laugh and
   the muted-trumpet sting, the two lanes' playhead in step; P2 after "No swells." cue A's hook on solo piano, the CUE A lane and
   the four notes lit as they sound; P3 after "for free." the announcer's L15 through the small speaker, the spectrum alive. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  MK.add({ c_intro: 'out/media/c/c_intro.jpg', c_shout: 'out/media/c/c_shout.jpg', c_silence: 'out/media/c/c_silence.jpg', c_depress: 'out/media/c/c_depress.jpg', c_pa: 'out/media/c/c_pa.jpg', c_x01: DW + 'refs/X01_title-art.png',
    c_k05sting: 'out/media/c/c_k05sting.jpg', c_k05sting_end: 'out/media/c/c_k05sting_end.jpg', c_cuea: 'out/media/c/c_cuea.jpg', c_pa_l15: 'out/media/c/c_pa_l15.jpg', c_pa_end: 'out/media/c/c_pa_end.jpg' });
  const FINAL = DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4';
  MK.addClips({ c_intro: { src: FINAL }, c_shout: { src: FINAL }, c_silence: { src: FINAL }, c_depress: { src: FINAL }, c_pa: { src: FINAL }, c_k05sting: { src: FINAL }, c_cuea: { src: FINAL } });
  const { W, Wend } = FILM.from(FILM.W('for the intro'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    intro: W('for the intro'), lyria: W('googles lyria'), after: W('after osita approved'), request: W('one request'), cents: W('about eight cents'), swing: W('big band swing'),
    singer: W('the singer also sang'), direction: W('stage direction'), shout: W('group shout'), bar: W('that bar was cut'), cutEnd: Wend('that bar was cut'),
    stings: W('the stings after each joke'), python: W('notes in python'), synth: W('free synthesizer'), starts: W('a sting starts after'), last: W('the last word'), never: W('never on it'),
    some: W('some jokes get none'), silence: W('the silence is the joke'), score: W('the score uses'), method: W('the method'), twelve: W('twelve'), notes: W('notes are written in code'), sampled: W('free sampled instruments'),
    tune: W('the tune is the songs hook'), slowed: W('slowed right down'), minor: W('minor key'), enters: W('it enters when stan'), piano: W('solo piano'), swells: W('no swells'),
    mix: W('on the first final mix'), said: W('osita said the effects'), buried: W('buried the music'), lowered: W('so claude lowered'), between: W('between lines'), full: W('kept every line full'), lead: W('let the music lead'),
    announcer: W('the announcer was made'), speakers: W('office speakers'), copy: W('copy this'),
  };
  T.next = FILM.W('each cap cut take');
  T.beat = T.cutEnd + 0.08;   // "The D-Word!" with its own sound, in the pause after "That bar was cut."
  // the three pauses for the film's own sound (measured quiet: 809.32-814.98, 833.20-838.22, 851.86-856.54), each clip wholly inside, ~0.25 s of air
  T.p1 = Wend('never on it') + 0.37; T.p1End = T.some - 0.25;              // K05 "Fuck you both." (final 175.58-176.43), the laugh, the sting (178.36-)
  T.p2 = Wend('no swells') + 0.35;                                         // cue A's hook on solo piano, final 274.25-278.59, to T.mix
  T.p3 = Wend('office speakers for free') + 0.42; T.p3End = T.p3 + 3.72;   // the announcer's L15 (final 116.44-119.99), src 116.34-120.06
  const P1 = { src: 175.52, take: 175.52 - 150.15 }, P2 = { src: 274.25, hook: 274.36, beat: 0.9375 }, P3 = { src: 116.34 };
  const C = MKC.C, D = MKC.DATA, SAND = '#F3DDB6', SAND2 = '#F7E6C8', DARK = '#2B2F36';
  const LYRICS = ['Ron\'s on the phone,', 'Chaz is laughing on his own,', 'Stan\'s the boss with a heart of stone,', 'Karen\'s on the case,', 'Gary pulls a face,', 'Piper strikes a pose,', 'Nine to five forever,', 'that\'s how eternity goes!', '(group shout) The D-Word!'];
  // the hook (tools/score_compose.py: A1 then A2), beats at the given tempo
  const HOOK = [[0, 1, 'Ab4'], [1, 1, 'Bb4'], [2, 2, 'F5'], [4, 3.5, 'Eb5'], [8, 1, 'G4'], [9, 0.5, 'C5'], [9.5, 0.5, 'D5'], [10, 1, 'Eb5'], [11, 1, 'D5'], [12, 3, 'C5']];
  const WAH = [[0, 0.85, 'Bb3'], [1, 0.85, 'A3'], [2, 0.85, 'Ab3'], [3, 2.4, 'G3']];

  // the mix as lanes over the lonely stretch (film seconds 255-395): DIALOGUE, and below it the music (a filled purple band) with the
  // takes' own sound drawn over it in orange. In final v1 the takes' sound stands above the music everywhere (the author's "outshadowed");
  // o.after (0..1) shapes it (14 dB down between lines), o.music (0..1) brings the music up (+4 dB); o.k reveals; o.windows the lines
  function lanes(c, x, y, w, o) {
    o = o || {}; const g = c.g, L = D.lonely, lh = o.lh || 190, gap = 30, X = x + 450, WW = w - 480, N = 130;
    const after = o.after || 0, mus = o.music || 0;
    // dialogue
    MKC.rr(g, x, y, w, lh, 18); MKC.fs(g, '#FFFDF8', 4); MKC.text(g, 'DIALOGUE', x + 28, y + lh / 2, { px: 48, weight: 900, color: '#3B67C9' });
    MKC.wave(g, L.voice, X, y + lh / 2, WW, lh - 20, { color: '#5B8DEF', k: o.k, floor: 0.18, n: N });
    // the music and the takes' own sound, one lane
    const y2 = y + lh + gap, h2 = lh * 1.5;
    MKC.rr(g, x, y2, w, h2, 18); MKC.fs(g, '#FFFDF8', 4);
    MKC.text(g, 'MUSIC', x + 28, y2 + h2 / 2 - 38, { px: 48, weight: 900, color: '#7E3FA0' }); MKC.text(g, 'TAKES\' SOUND', x + 28, y2 + h2 / 2 + 38, { px: 48, weight: 900, color: '#C0652A' });
    MKC.wave(g, L.music, X, y2 + h2 / 2, WW, (h2 - 20) * (0.55 + 0.45 * mus), { color: '#A564C9', k: o.k, floor: 0.18, n: N });
    g.save(); g.globalAlpha *= 0.82; MKC.wave(g, L.bg, X, y2 + h2 / 2, WW, (h2 - 20) * (1 - 0.15 * after), { color: '#E0884A', e2: L.bgAfter, k2: after, k: o.k, floor: 0.04, n: N, line: false }); g.restore();
    // the lines' windows, where the takes' sound stays full
    if (o.windows) L.lines.forEach(([a, b]) => { const x0 = X + (a - L.t0) / (L.t1 - L.t0) * WW, x1 = X + (b - L.t0) / (L.t1 - L.t0) * WW;
      g.save(); g.globalAlpha *= o.windows; g.fillStyle = 'rgba(91,141,239,0.16)'; g.fillRect(x0, y - 10, x1 - x0, lh + gap + h2 + 20); g.restore(); });
    return { y2, h2 };
  }

  // take 5's last seconds on two lanes (take time 25-31 s): STAN's voice stem (the line in blue, the laugh after it paler) and the
  // muted-trumpet sting at 28.20 s. o.upTo (take s) reveals left to right; o.head (take s) is a playhead: what has played is lit,
  // the rest dim. Returns xs (take s -> x).
  function stingLanes(g, o) {
    const X0 = 330, WW = 1480, a0 = 25, span = 6, xs = s => X0 + (s - a0) / span * WW, V = D.k5voice, S = D.sting, lh = o.lh, hh = lh - 50;
    const vi = s => Math.round((s - V.t0) * V.hz), iL = vi(26.3);
    [['STAN', o.y1], ['STING', o.y2]].forEach(([n, y]) => { MKC.rr(g, 90, y - lh / 2, 1740, lh, 20); MKC.fs(g, '#FFFDF8', 4); MKC.text(g, n, 130, y, { px: 48, weight: 900, color: DARK }); });
    const draw = (aLine, aRest, aSting) => {
      g.save(); g.globalAlpha *= aLine; MKC.wave(g, V.e, xs(25), o.y1, xs(26.3) - xs(25), hh, { from: vi(25), to: iL, color: '#5B8DEF', floor: 0.25, bar: 6, line: false }); g.restore();
      g.save(); g.globalAlpha *= aRest; MKC.wave(g, V.e, xs(26.3), o.y1, xs(30) - xs(26.3), hh, { from: iL, to: V.e.length, color: '#8FA9E0', floor: 0.25, bar: 6, line: false }); g.restore();
      g.save(); g.globalAlpha *= aSting; MKC.wave(g, S.e, xs(S.at), o.y2, S.e.length / S.hz / span * WW, hh, { color: '#A564C9', floor: 0.25, bar: 6, line: false }); g.restore();
    };
    const clipX = (x1, fn) => { g.save(); g.beginPath(); g.rect(0, 0, x1, 1080); g.clip(); fn(); g.restore(); };
    if (o.head == null) clipX(xs(o.upTo == null ? 31 : o.upTo), () => draw(1, 0.3, 1));
    else { draw(0.22, 0.16, 0.22); clipX(xs(o.head), () => draw(1, 0.75, 1));
      if (o.head < 31.05) { g.save(); g.lineWidth = 6; g.strokeStyle = '#D14A44'; g.beginPath(); g.moveTo(xs(o.head), o.y1 - lh / 2 - 14); g.lineTo(xs(o.head), o.y2 + lh / 2 + 14); g.stroke(); g.restore(); } }
    return xs;
  }
  // a folder: its tab (with a path) and its body
  function folder(g, x, y, w, h, tab, col) {
    g.save(); g.font = '800 44px ' + "'Nunito', sans-serif"; const tw = g.measureText(tab).width + 60; g.restore();
    MKC.rr(g, x, y - 70, tw, 100, 18); MKC.fs(g, col, 4.6); MKC.text(g, tab, x + 30, y - 22, { px: 44, weight: 800, color: DARK });
    MKC.rr(g, x, y, w, h, 24); MKC.fs(g, col, 4.6);
  }

  FILM.seq({
    id: 'C15', title: 'Sound for the D-Word', chapter: 'Sound for the D-Word', from: T.intro,
    sound(S) {
      S.cue('page_flip', T.intro + 0.3, { x: 500 });
      S.cue('stamp_yes', T.after + 0.3, { x: 500 }); S.cue('coin_drop', T.cents + 0.1, { x: 500 });
      S.cue('chalk_stroke', T.shout - 0.1, { x: 700 }); S.cue('paper_tear', T.bar + 0.1, { x: 1200 });
      S.cue('typing', T.stings + 0.2, { x: 600 });
      S.cue('click', T.never, { x: 1200 });
      S.cue('chalk_stroke', T.twelve, { x: 960 });
      S.cue('card_land_1', T.sampled + 0.1, { x: 1500 }); S.cue('card_land_2', T.sampled + 0.3, { x: 1500 }); S.cue('card_land_3', T.sampled + 0.5, { x: 1500 });
      S.cue('meter_2', T.lowered + 0.5, { x: 960 });
    },
    shots: [
      { at: T.intro, name: 'the studio: the author\'s ask on Claude\'s laptop, a new song from Lyria; the chapter card; you read it', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t;
          const A = MKC.studio(c, { shelf: true, book: true, shelfCan: true, desk: true, chair: {}, laptop: { screen: (q, r) =>
            MK.term(q, r.x - 4, r.y - 4, r.w + 8, r.h + 8, { title: 'Claude Code', px: 48, typed: (t - T.intro - 0.6) * 30, cursor: true, lines: [{ who: 'author', text: 'Generate new\nsong with\ngemini lyria' }] }) } });
          const b = MKC.slideIn(t, T.lyria, 0.4); if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, 'Gemini Lyria: a new song', 1180, 420, { px: 52, color: '#3A8594' }); g.restore(); }
          MKC.hero(c, { x: A.hero ? A.hero.x : 1730, y: 1012, s: 0.66, face: -1, pose: 'stand', mood: t > T.lyria ? 'smile' : 'keen', look: [1, 0.15], turn: 0.4 });
          STAGE.chapterCard(c, T.intro + 0.05, T.intro + 2.1, 'Sound for the D-Word');
        } },
      { at: T.after, name: 'the author\'s "Go with these lyrics", one request, about $0.08; the intro plays (picture only)', in: { type: 'cut' },
        clips: [{ name: 'c_intro', rect: [780, 220, 1020, 574], srcIn: 0.0, audio: false }],
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          const k0 = MKC.slideIn(t, T.after + 0.1, 0.4); if (k0 > 0) { g.save(); g.globalAlpha *= Math.min(1, k0 * 2); MK.term(g, 110, 130 - (1 - k0) * 40, 600, 270, { title: 'Claude Code', px: 48, lines: [{ who: 'author', text: 'Go with these\nlyrics' }] }); g.restore(); }
          const r = MKC.slideIn(t, T.request, 0.4); if (r > 0) { g.save(); g.globalAlpha *= r; MK.chip(g, '1 request', 400, 540, { px: 56, color: C.DARK }); g.restore(); }
          const k = MKC.slideIn(t, T.cents, 0.4); if (k > 0) MKC.icon(g, 'coin', 400, 750 + (1 - k) * 60, 1.35, { text: '$0.08', textPx: 42, alpha: Math.min(1, k * 2) });
          MKC.clip(c, { bezel: 'monitor', label: 'The intro · big-band swing', labelPx: 48 });
        } },
      { at: T.singer, name: 'the sheet\'s stage direction "(group shout)" was sung; that bar is cut out of the song\'s waveform and the gap closes', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          MKC.page(g, 110, 60, 1700, 330, { title: 'The lyrics, as sent', titleColor: C.PLUM, rows: [{ t: 'that\'s how eternity goes!', kind: 'b', px: 50, dim: true }, { t: '(group shout) The D-Word!', kind: 'b', px: 56, lit: seg(t, T.direction, T.direction + 0.4) }] });
          // the song's waveform 14-30 s, the bar 20.903-22.900 lifted out on "cut", then the right half slides left and the gap closes
          const e = D.theme.e, hz = D.theme.hz, a0 = 14, a1 = 30, X0 = 110, WW = 1700, Y = 720, xs = s => X0 + (s - a0) / (a1 - a0) * WW;
          const [c0, c1] = D.theme.cut, out = FILM.ease.inOutCubic(seg(t, T.bar + 0.05, T.bar + 0.3)), close = FILM.ease.inOutCubic(seg(t, T.bar + 0.3, T.cutEnd - 0.02));
          const shift = close * (xs(c1) - xs(c0));
          MKC.rr(g, X0 - 20, Y - 190, WW + 40, 380, 22); MKC.fs(g, '#FFFDF8', 4);
          g.save(); g.beginPath(); g.rect(X0, Y - 200, xs(c0) - X0, 400); g.clip(); MKC.wave(g, e, X0, Y, WW, 300, { from: a0 * hz, to: a1 * hz, color: '#5B8DEF', floor: 0.3 }); g.restore();
          g.save(); g.translate(-shift, 0); g.beginPath(); g.rect(xs(c1), Y - 200, X0 + WW - xs(c1), 400); g.clip(); MKC.wave(g, e, X0, Y, WW, 300, { from: a0 * hz, to: a1 * hz, color: '#5B8DEF', floor: 0.3 }); g.restore();
          if (out < 1) { g.save(); g.globalAlpha *= 1 - out; g.translate(0, -out * 160); g.beginPath(); g.rect(xs(c0), Y - 200, xs(c1) - xs(c0), 400); g.clip(); MKC.wave(g, e, X0, Y, WW, 300, { from: a0 * hz, to: a1 * hz, color: '#D14A44', floor: 0.3 }); g.restore();
            const k = seg(t, T.shout - 0.2, T.shout + 0.2); if (k > 0 && out === 0) { g.save(); g.globalAlpha *= k; g.setLineDash([16, 10]); g.lineWidth = 5; g.strokeStyle = '#D14A44'; g.strokeRect(xs(c0), Y - 170, xs(c1) - xs(c0), 340); g.restore(); MK.chip(g, '"(group shout)"', (xs(c0) + xs(c1)) / 2, Y - 230, { px: 48, color: '#D14A44' }); } }
          if (t > T.bar - 0.35 && t < T.bar + 0.2) MKC.icon(g, 'scissors', xs(c0) + (xs(c1) - xs(c0)) * seg(t, T.bar - 0.35, T.bar + 0.05), Y - 200, 1.0, { rot: 0.4 });
          if (close > 0.98) { const j = xs(c0); g.save(); g.globalAlpha *= seg(t, T.cutEnd - 0.05, T.cutEnd); g.setLineDash([10, 8]); g.lineWidth = 4; g.strokeStyle = '#D14A44'; g.beginPath(); g.moveTo(j, Y - 170); g.lineTo(j, Y + 170); g.stroke(); g.restore(); }
          MKC.text(g, 'the song as sung', X0, Y + 230, { px: 48, weight: 800, color: '#5A6472' });
        } },
      { at: T.beat, name: '"The D-Word!" as the title lands, with its own sound, in the pause', in: { type: 'cut' },
        clips: [{ name: 'c_shout', rect: [240, 90, 1440, 810], srcIn: 20.8, audio: true, gain: -4, fade: [0.08, 0.3] }],
        draw(c) { MKC.bg(c, SAND2); MKC.clip(c, { bezel: 'monitor' }); } },
      { at: T.stings, name: 'the wah-wah sting as a few lines of Python, its notes on a piano roll; a free synthesizer plays it', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 700, y: 560 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t, CODE = MK.TERM.plain, lit = seg(t, T.python - 0.2, T.python + 0.3);
          MK.term(g, 80, 70, 1000, 440, { title: 'make_stings_midi.py', px: 44, typed: (t - T.stings) * 90, lines: [{ text: 'def wahwah():', color: '#9AA4B2' },
            { text: "    notes = [('Bb3', 0.0, 0.85),", color: CODE, lit }, { text: "             ('A3', 1.0, 0.85),", color: CODE, lit }, { text: "             ('Ab3', 2.0, 0.85),", color: CODE, lit }, { text: "             ('G3', 3.0, 2.4)]", color: CODE, lit }] });
          const k = seg(t, T.python - 0.1, T.python + 1.2);
          MKC.roll(g, WAH, 80, 570, 1000, 420, { lo: 53, hi: 60, beats: 6, k, names: true, color: '#E0884A', head: t > T.synth ? 6 * seg(t, T.synth, T.starts) : null });
          MK.chip(g, 'wah-wah · take 7', 1480, 900, { px: 48, color: C.PLUM });
          const a = MKC.slideIn(t, T.synth - 0.2, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= a; MKC.icon(g, 'speaker', 1480, 400, 1.1, { on: seg(t, T.synth, T.synth + 0.9) }); MK.chip(g, 'FluidSynth · free', 1480, 640, { px: 52, color: '#3A8594' }); g.restore(); }
        } },
      { at: T.starts, name: 'Stan\'s line and the muted-trumpet sting on two lanes: the sting starts after the last word', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t, k = seg(t, T.starts - 0.6, T.never + 0.2);
          const xs = stingLanes(g, { y1: 330, y2: 650, lh: 250, upTo: 25 + 6 * k });
          const a = MKC.slideIn(t, T.starts + 0.4, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, '"Fuck you both."', xs(25.85), 150, { px: 56, color: '#5B8DEF' }); g.restore(); }
          const b = seg(t, T.last, T.last + 0.5); if (b > 0) { g.save(); g.globalAlpha *= b; g.setLineDash([14, 10]); g.lineWidth = 6; g.strokeStyle = '#D14A44'; [26.27, D.sting.at].forEach(s => { g.beginPath(); g.moveTo(xs(s), 200); g.lineTo(xs(s), 780); g.stroke(); }); g.restore();
            MKC.arrow(g, xs(26.3), 490, xs(D.sting.at) - 6, 490, b, { color: '#FFD04A', bend: 0 }); }
          [25, 27, 29, 31].forEach(s => MKC.text(g, s + ' s', xs(s), 850, { px: 48, weight: 800, color: '#5A6472', align: 'center' }));
          MK.chip(g, 'take 5', 960, 960, { px: 48, color: C.PLUM });
        } },
      { at: T.p1, name: 'the pause: take 5 plays its own sound, "Fuck you both.", the laugh, then the sting; the lanes\' playhead in step', in: { type: 'cut' },
        clips: [{ name: 'c_k05sting', rect: [110, 70, 768, 432], srcIn: P1.src, to: T.p1End - T.p1, audio: true, gain: -1, fade: [0.03, 0.35], hold: 'c_k05sting_end' }],
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t, at = s => T.p1 + (s - P1.src);   // the source's second -> global
          MKC.clip(c, { bezel: 'monitor' });
          MK.chip(g, 'take 5, its own sound', 1390, 110, { px: 48, color: '#3A8594' });
          MKC.litChip(g, t, '"Fuck you both."', 1390, 230, at(175.58), at(176.43), { color: '#5B8DEF', px: 56 });
          MKC.litChip(g, t, 'the laugh', 1390, 350, at(176.75), at(178.3), { color: '#7A8AA8' });
          MKC.litChip(g, t, 'the muted-trumpet sting', 1390, 470, at(178.36), T.p1End, { color: '#8E4FB3' });
          stingLanes(g, { y1: 660, y2: 875, lh: 190, head: P1.take + (t - T.p1) });
        } },
      { at: T.some, name: 'the silence, Stan\'s eyes closed, then the clock (picture only); no sting here', in: { type: 'cut' },
        clips: [{ name: 'c_silence', rect: [110, 170, 1160, 653], srcIn: 145.2, audio: false }],
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor', label: 'take 4', labelPx: 48 });
          g.save(); g.translate(1580, 470); MKC.rr(g, -190, -190, 380, 380, 40); MKC.fs(g, '#FFFDF8', 4.6);
          g.beginPath(); g.ellipse(-30, 60, 46, 34, -0.4, 0, 7); MKC.fs(g, '#A564C9', 4); g.beginPath(); g.moveTo(10, 50); g.lineTo(10, -90); g.lineTo(80, -60); g.lineWidth = 12; g.strokeStyle = C.INK; g.stroke();
          const x = seg(t, T.silence, T.silence + 0.4); if (x > 0) MKC.icon(g, 'cross', 110, 110, 1.4, { alpha: x }); g.restore();
          MK.chip(g, 'No sting', 1580, 760, { px: 52, color: '#B5483F' });
        } },
      { at: T.score, name: 'TWELVE\'s score tool, score_render.py, moves from its folder into the D-Word\'s', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          // the D-Word's folder (its title art inside) from the start; TWELVE's on "the method", lettered on "Twelve"; the file moves on "Twelve"
          folder(g, 1090, 300, 680, 470, 'd-word/tools', '#F2C14E');
          MKC.still(g, 'c_x01', 1170, 360, 520, 293, { frame: 'photo' });
          const f = MKC.slideIn(t, T.method - 0.1, 0.45);
          if (f > 0) { g.save(); g.globalAlpha *= f; g.translate(-(1 - f) * 120, 0); folder(g, 150, 300, 680, 470, 'twelve/tools', '#E8C9A0');
            const n = MKC.slideIn(t, T.twelve - 0.05, 0.3); if (n > 0) { g.save(); g.globalAlpha *= n; MKC.text(g, 'TWELVE', 490, 440, { px: 120, weight: 900, color: '#1E1B24', align: 'center' }); g.restore(); }
            MKC.text(g, 'Osita\'s earlier film', 490, 570, { px: 48, weight: 800, color: '#5A4A3A', align: 'center' }); g.restore(); }
          const m = FILM.ease.inOutCubic(seg(t, T.twelve + 0.1, T.twelve + 0.9));
          if (f > 0.5) { const x = lerp(490, 1430, m), y = 712 - Math.sin(Math.PI * m) * 120;
            MKC.arrow(g, 850, 500, 1070, 500, seg(t, T.twelve, T.twelve + 0.5), { color: '#FFD04A', bend: -0.12 });
            g.save(); MKC.rr(g, x - 250, y - 62, 500, 124, 16); MKC.fs(g, '#FFFFFF', 4.6); MKC.text(g, 'score_render.py', x, y + 2, { px: 48, weight: 700, mono: true, color: DARK, align: 'center' }); g.restore();
            if (m > 0.95) MKC.icon(g, 'check', x + 290, y, 1.0, { alpha: seg(t, T.twelve + 0.85, T.twelve + 1.05) }); }
        } },
      { at: T.notes, name: 'the score\'s notes as code (the hook lit); Salamander piano, VSCO-2-CE cellos, VSO2 contrabass', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 700, y: 500 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t, CODE = MK.TERM.plain;
          MK.term(g, 70, 80, 1180, 430, { title: 'score_compose.py', px: 44, typed: (t - T.notes) * 110, lines: [{ text: "A1 = [(0, 1, 'Ab4'), (1, 1, 'Bb4'),", color: CODE, lit: true }, { text: "      (2, 2, 'F5'), (4, 3.5, 'Eb5')]", color: CODE, lit: true }, { text: "A2 = [(0, 1, 'G4'), (1, .5, 'C5'),", color: '#9AA4B2' }, { text: "      (1.5, .5, 'D5'), (2, 1, 'Eb5'),", color: '#9AA4B2' }] });
          [['SALAMANDER', 'piano', '#E8DCC8'], ['VSCO-2-CE', 'cellos', '#E0B48A'], ['VSO2', 'contrabass', '#C9A27A']].forEach(([n, kind, col], i) => { const k = MKC.slideIn(t, T.notes + 1.0 + i * 0.25, 0.4); if (k <= 0) return;
            g.save(); g.globalAlpha *= k; const x = 1310 + (1 - k) * 300; MKC.rr(g, x, 90 + i * 230, 540, 190, 20); MKC.fs(g, col, 4.6);
            MKC.text(g, n, x + 270, 155 + i * 230, { px: 52, weight: 900, color: C.INK, align: 'center' }); MKC.text(g, kind, x + 270, 220 + i * 230, { px: 48, weight: 800, color: '#4A3B30', align: 'center' }); g.restore(); });
          MKC.roll(g, HOOK.slice(0, 4), 70, 580, 1180, 400, { lo: 66, hi: 78, beats: 8, k: seg(t, T.notes + 0.6, T.sampled + 0.6), names: true, color: '#E8C26A' });
        } },
      { at: T.tune, name: 'the hook as sung at 120 BPM, and as scored in C minor at 64 BPM, on one clock', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const secs = 15, k = seg(t, T.tune, T.enters);
          // as sung: a beat is 0.5 s; as scored: 0.9375 s. Both drawn over 15 s
          const sung = HOOK.map(([b, d, n]) => [b * 0.5, d * 0.5, n]), scored = HOOK.map(([b, d, n]) => [b * 0.9375, d * 0.9375, n]);
          MKC.roll(g, sung, 80, 90, 1760, 330, { lo: 66, hi: 78, beats: secs, k: Math.min(1, k * 2.2), color: '#5B8DEF', keys: 0 });
          MKC.text(g, 'As sung · 120 BPM', 110, 470, { px: 48, weight: 900, color: '#3B67C9' });
          MKC.text(g, '"Ron\'s on the phone, Chaz is laughing…"', 1840, 470, { px: 48, weight: 800, color: '#4A5260', align: 'right' });
          const s2 = seg(t, T.slowed - 0.2, T.minor + 0.1);
          MKC.roll(g, scored, 80, 540, 1760, 330, { lo: 66, hi: 78, beats: secs, k: s2, color: '#A564C9', keys: 0 });
          MKC.text(g, 'The score · C minor · 64 BPM', 110, 920, { px: 48, weight: 900, color: '#7E3FA0' });
        } },
      { at: T.enters, name: '"That\'s depressing." (picture only); in the pause, cue A\'s hook on solo piano with its own sound, its lane and notes lit', in: { type: 'cut' },
        clips: [{ name: 'c_depress', rect: [110, 100, 1060, 596], srcIn: 263.6, to: T.p2 - T.enters, audio: false },
          { name: 'c_cuea', rect: [110, 100, 1060, 596], srcIn: P2.src, from: T.p2 - T.enters, audio: true, gain: -2, fade: [0.05, 0.4] }],
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t, play = t >= T.p2;
          MKC.clip(c, { bezel: 'monitor', label: play ? 'take 9' : 'take 8', labelPx: 48 });
          // cue A's first 20 s on one lane: it fills to where the pause starts, then a playhead runs in step with the clip
          const L = D.lonely, win = 20, cue0 = P2.src - L.cueA, now = play ? cue0 + (t - T.p2) : cue0 * seg(t, T.enters + 0.6, T.p2);
          const X = 300, WW = 1520, i0 = Math.round((L.cueA - L.t0) * L.hz), i1 = i0 + win * L.hz;
          MKC.rr(g, 70, 840, 1780, 170, 20); MKC.fs(g, play ? '#F3E8F8' : '#FFFDF8', play ? 6 : 4); MK.nameChip(g, 'cue A', 175, 925, { px: 48, color: '#7E3FA0' });
          g.save(); g.beginPath(); g.rect(X, 840, (now / win) * WW, 170); g.clip(); MKC.wave(g, L.music, X, 925, WW, 140, { from: i0, to: i1, color: '#A564C9', floor: 0.18, bar: 10 }); g.restore();
          if (play) { const hx = X + now / win * WW; g.save(); g.lineWidth = 6; g.strokeStyle = '#D14A44'; g.beginPath(); g.moveTo(hx, 850); g.lineTo(hx, 1000); g.stroke(); g.restore(); }
          const a = MKC.slideIn(t, T.piano, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'Solo piano', 1540, 170, { px: 52, color: '#7E3FA0' }); g.restore(); }
          const b = seg(t, T.swells - 0.1, T.swells + 0.4); if (b > 0) { g.save(); g.globalAlpha *= b; g.setLineDash([18, 12]); g.lineWidth = 6; g.strokeStyle = '#B5483F'; g.beginPath(); g.moveTo(X, 925 - 52); g.lineTo(X + WW * b, 925 - 52); g.moveTo(X, 925 + 52); g.lineTo(X + WW * b, 925 + 52); g.stroke(); g.restore();
            g.save(); g.globalAlpha *= Math.min(1, b * 2); MK.chip(g, 'No swells', 1540, 290, { px: 52, color: '#B5483F' }); g.restore(); }
          // the hook's four notes (score_compose.py's A1, 64 BPM) light as the piano plays them
          if (play) { const beat = (P2.src + (t - T.p2) - P2.hook) / P2.beat, e = MKC.slideIn(t, T.p2, 0.3);
            g.save(); g.globalAlpha *= e; MKC.text(g, 'the hook, on piano', 1540, 420, { px: 48, weight: 900, color: '#7E3FA0', align: 'center' });
            MKC.roll(g, HOOK.slice(0, 4), 1240, 470, 600, 300, { lo: 66, hi: 78, beats: 8, k: clamp(beat / 8, 0, 1), names: true, color: '#C99BE0', head: clamp(beat, 0, 8) }); g.restore(); }
        } },
      { at: T.mix, name: 'final v1\'s lanes over the lonely stretch: the takes\' own sound tall; the author\'s note', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          const L = lanes(c, 110, 360, 1700, { k: seg(t, T.mix, T.mix + 1.2) });
          MK.chip(g, 'final v1', 250, 300, { px: 48, color: C.DARK });
          const k0 = MKC.slideIn(t, T.said - 0.1, 0.4); if (k0 > 0) { g.save(); g.globalAlpha *= Math.min(1, k0 * 2); MK.term(g, 470, 60 - (1 - k0) * 40, 1340, 260, { title: 'Claude Code', px: 48, lines: [{ who: 'author', text: 'the background voice or effect\noutshadowed the music…' }] }); g.restore(); }
          const b = seg(t, T.buried, T.buried + 0.5); g.save(); g.beginPath(); g.rect(80, L.y2 - 40, 1760, L.h2 + 80); g.clip(); MKC.ring(g, 1180, L.y2 + L.h2 / 2, 680, L.h2 * 0.62, b, { color: '#FF6B5A', lw: 12 }); g.restore();
        } },
      { at: T.lowered, name: 'shape_bed.py: the takes\' lane dips 14 dB between lines; every line stays full; the music up', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          const after = FILM.ease.inOutCubic(seg(t, T.lowered + 0.3, T.between + 0.6)), win = seg(t, T.full - 0.2, T.full + 0.3), up = FILM.ease.inOutCubic(seg(t, T.lead - 0.2, T.lead + 0.6));
          lanes(c, 110, 350, 1700, { after, windows: win, music: up });
          MK.chip(g, 'In code · $0', 330, 190, { px: 52, color: '#3A8594' });
          if (after > 0.5) MK.chip(g, 'Takes\' sound −14 dB between lines', 1180, 190, { px: 52, color: '#C0652A' });
          if (up > 0.3) MK.chip(g, 'Music +4 dB', 1560, 970, { px: 48, color: '#A564C9' });
        } },
      { at: T.announcer, name: 'the announcer (picture only); his line\'s spectrum narrows to a small speaker\'s band (pa_voice.py); in the pause his L15 plays through it', in: { type: 'cut' },
        clips: [{ name: 'c_pa', rect: [110, 120, 820, 461], srcIn: P3.src - (T.p3 - T.announcer), to: T.p3 - T.announcer, audio: false },
          { name: 'c_pa', poster: 'c_pa_l15', rect: [110, 120, 820, 461], srcIn: P3.src, from: T.p3 - T.announcer, to: T.p3End - T.announcer, audio: true, gain: -1, fade: [0.05, 0.15], hold: 'c_pa_end' }],
        draw(c) {
          MKC.bg(c, SAND); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor', label: 'take 3 · the PA', labelPx: 48 });
          const P = D.pa, n = P.before.length, X0 = 1010, WW = 800, Y0 = 760, HH = 520, k = FILM.ease.inOutCubic(seg(t, T.speakers - 0.4, T.speakers + 0.6));
          const play = t >= T.p3 && t < T.p3End, lv = play ? MKC.envAt(P.l15, Math.floor((t - T.p3) * P.hz)) : 1;
          MKC.rr(g, X0 - 30, Y0 - HH - 40, WW + 60, HH + 70, 20); MKC.fs(g, '#FFFDF8', play ? 6 : 4);
          const bw = WW / n;
          for (let i = 0; i < n; i++) { const v = lerp(P.before[i], P.after[i], k), h = clamp((v + 45) / 45, 0, 1) * HH * (play ? 0.3 + 0.7 * lv : 1), inBand = P.edges[i + 1] > 380 && P.edges[i] < 3600;
            MKC.rr(g, X0 + i * bw + 3, Y0 - h, bw - 6, Math.max(4, h), 4); MKC.fs(g, inBand ? '#E0884A' : '#B9AFA4', 2.4); }
          const lg = f => X0 + Math.log(f / P.edges[0]) / Math.log(P.edges[n] / P.edges[0]) * WW;
          if (k > 0.5) { g.save(); g.globalAlpha *= (k - 0.5) * 2; g.setLineDash([12, 10]); g.lineWidth = 5; g.strokeStyle = '#D14A44'; [380, 3600].forEach(f => { g.beginPath(); g.moveTo(lg(f), Y0 - HH - 20); g.lineTo(lg(f), Y0); g.stroke(); }); g.restore();
            MK.chip(g, '380 Hz', lg(380), Y0 + 80, { px: 48, color: '#D14A44' }); MK.chip(g, '3.6 kHz', lg(3600), Y0 + 80, { px: 48, color: '#D14A44' }); }
          MK.chip(g, 'A small speaker, in code · $0', 520, 910, { px: 48, color: '#3A8594' });
          if (t >= T.p3 - 0.05) MKC.litChip(g, t, 'L15 · the announcer', 560, 770, T.p3, T.p3End, { color: '#C0652A', px: 52 });
        } },
      { at: T.copy, name: 'the lanes settle, the music leading under the lonely stretch; Copy this', push: { from: 1.0, to: 1.02, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, SAND2); const g = c.g, t = c.t;
          lanes(c, 110, 90, 1700, { after: 1, windows: 1, music: 1, lh: 200 });
          MK.copyCard(c, 'Let the music lead the feeling, never lose a word.', T.copy, T.next);
        } },
    ],
  });
})();
