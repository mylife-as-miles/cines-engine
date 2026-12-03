/* C16 · THE VOICE EXPERIMENT ("Each CapCut take invents its own voices" to "before you pay for the rest")
   Stan in take 1 and in take 2, each with his line's waveform, not the same voice, with the chapter card; the Higgsfield
   balance and the author's "Go, 20 credits"; the seven reference voices, one per character, each from its take; take 5's
   sound split into voice and room, and the 42 re-spoken lines lighting up among the 57; two meters fill: 42 of 42 words
   read back, speaker match 0.86 to 0.90; the new voice of one line, with its own sound, in the pause; the meters hold,
   the headphones untouched; the author's answer, and you turn the new voice down; final v4 with its own voices (picture
   only) and the picture fixes kept; the old voice of the same line, with its own sound, in the pause; one test line, old
   beside new, and a go button waiting, under the Copy-this card. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  MK.add({ c_st1: 'out/media/c/c_st1.jpg', c_st2: 'out/media/c/c_st2.jpg', c_v4end: 'out/media/c/c_v4end.jpg', c_vnew: 'out/media/c/c_vnew.jpg', c_vold: 'out/media/c/c_vold.jpg',
    c_face_stan: 'out/media/c/c_face_stan.jpg', c_face_karen: 'out/media/c/c_face_karen.jpg', c_face_gary: 'out/media/c/c_face_gary.jpg',
    c_face_chaz: 'out/media/c/c_face_chaz.jpg', c_face_piper: 'out/media/c/c_face_piper.jpg', c_face_ron: 'out/media/c/c_face_ron.jpg' });
  const REEL = DW + 'out/cuts/D-WORD_voices_before_after.mp4';
  MK.addClips({ c_v4end: { src: DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4' }, c_vnew: { src: REEL }, c_vold: { src: REEL } });
  const { W, Wend } = FILM.from(FILM.W('each cap cut take'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    each: W('each cap cut take'), voices: W('its own voices'), stan: W('so stan could sound'), scene: W('from scene to scene'),
    asked: W('osita asked to fix it'), seed: W('seed audio'), twenty: W('approved twenty credits'), picked: W('osita picked one'), character: W('per character'),
    split: W('claude split each take'), room: W('into voice and room'), fortytwo: W('forty-two lines'), spoken: W('spoken again'),
    every: W('every measurement said'), word: W('every word right'), closer: W('every voice closer'), refEnd: Wend('closer to its reference'),
    nobody: W('nobody had listened'), did: W('osita did'), bad: W('were bad'), preferred: W('they preferred the old'),
    back: W('the film went back'), kept: W('kept every picture fix'), fixEnd: Wend('every picture fix'),
    copy: W('copy this'), test: W('send one test line'), beside: W('beside the old one'), pay: W('before you pay'),
  };
  T.next = FILM.W('mostly', { after: T.copy });
  T.newBeat = T.refEnd + 0.05;   // the new (v3) voice of L41, in the pause before "Nobody had listened."
  T.oldBeat = T.fixEnd + 0.05;   // the old (v2) voice of the same line, in the pause before "Copy this"
  const C = MKC.C, D = MKC.DATA, SKY = '#D6E3EE', SKY2 = '#E3ECF3', DARK = '#2B2F36';
  // the reference voice per character and its take (audio/voices/VOICES.md)
  const REFS = [['STAN', 'stan', 1], ['KAREN', 'karen', 4], ['CHAZ', 'chaz', 5], ['RON', 'ron', 5], ['PIPER', 'piper', 6], ['GARY', 'gary', 7], ['ANNOUNCER', null, 3]];
  // the 57 spoken lines (L05-L62 without L22) and the 15 kept in their reference take (edit/voice/LINES.md)
  const KEPT = [5, 14, 15, 16, 19, 20, 23, 25, 27, 29, 31, 33, 35, 36, 38], NUMS = []; for (let n = 5; n <= 62; n++) if (n !== 22) NUMS.push(n);

  // the two meters (words read back, speaker match); o.hold dims the scene for "Nobody had listened"
  function meters(c, o) {
    const g = c.g, t = c.t, w1 = seg(t, T.word - 0.1, T.word + 0.9), w2 = seg(t, T.closer - 0.1, T.closer + 0.9);
    MKC.page(g, 110, 110, 1700, 340, { title: 'WORDS READ BACK (WHISPER)', titleColor: '#3A8594', rows: [] });
    MKC.meter(g, 170, 300, 1040, w1, { h: 80, color: '#5BAE6A' });
    MKC.text(g, Math.round(42 * w1) + ' of 42', 1480, 340, { px: 72, weight: 900, color: C.INK, align: 'center' });
    MKC.page(g, 110, 560, 1700, 340, { title: 'SPEAKER MATCH, MEDIAN', titleColor: C.PLUM, rows: [] });
    MKC.meter(g, 170, 750, 1040, lerp(0.86, 0.9, w2), { h: 80, color: '#A564C9' });
    g.save(); g.setLineDash([12, 10]); g.lineWidth = 5; g.strokeStyle = C.INK; g.beginPath(); g.moveTo(170 + 1040 * 0.86, 730); g.lineTo(170 + 1040 * 0.86, 850); g.stroke(); g.restore();
    MKC.text(g, (w2 > 0 ? '0.86 → ' + lerp(0.86, 0.9, w2).toFixed(2) : '0.86'), 1480, 790, { px: 68, weight: 900, color: C.INK, align: 'center' });
    if (w1 >= 1) MKC.icon(g, 'check', 1745, 340, 1.0); if (w2 >= 1) MKC.icon(g, 'check', 1745, 790, 1.0);
    if (o && o.hold) { g.save(); g.fillStyle = 'rgba(30,34,44,' + (0.62 * o.hold) + ')'; g.fillRect(0, 0, 1920, 1080); g.restore();
      MKC.icon(g, 'headphones', 960, 520, 1.6, { color: '#9AA4B2' }); MK.chip(g, 'NOT PLAYED', 960, 760, { px: 52, color: '#B5483F' }); }
  }

  FILM.seq({
    id: 'C16', title: 'The voice experiment', chapter: 'The voice experiment', from: T.each,
    sound(S) {
      S.cue('card_land_1', T.voices, { x: 560 }); S.cue('card_land_2', T.stan, { x: 1360 });
      S.cue('ka_ching', T.twenty + 0.3, { x: 1300 });
      S.cue('page_flip', T.picked + 0.2, { x: 960 });
      S.cue('whoosh', T.room, { x: 960 }); S.cue('notif_flood', T.fortytwo + 0.1, { x: 960 });
      S.cue('meter_3', T.word, { x: 760 }); S.cue('ding', T.word + 0.9, { x: 1600 }); S.cue('meter_1', T.closer, { x: 760 }); S.cue('ding', T.closer + 0.9, { x: 1600 });
      S.silence(T.nobody - 0.05, T.did);
      S.cue('wrong', T.bad + 0.3, { x: 1200 });
      S.cue('toggle_on', T.kept + 0.4, { x: 1500 });
    },
    shots: [
      { at: T.each, name: 'Stan in take 1 and in take 2, each line\'s waveform under him: not the same voice; the chapter card', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          MKC.bg(c, SKY); const g = c.g, t = c.t;
          [['c_st1', D.stan1.e, 'TAKE 1', 120, T.voices], ['c_st2', D.stan2.e, 'TAKE 2', 1020, T.stan]].forEach(([k, e, lab, x, t0]) => {
            const a = MKC.slideIn(t, t0 - 0.2, 0.45); if (a <= 0) return;
            g.save(); g.globalAlpha *= Math.min(1, a * 2);
            MKC.still(g, k, x, 300 + (1 - a) * 60, 780, 439, { frame: 'photo', label: lab, labelColor: C.PLUM });
            MKC.rr(g, x, 860, 780, 150, 18); MKC.fs(g, '#FFFDF8', 4); MKC.wave(g, e, x + 30, 935, 720, 120, { color: '#5B8DEF', k: seg(t, t0 + 0.3, t0 + 1.6), floor: 0.2, bar: 5 });
            g.restore(); });
          const n = FILM.pop(t, T.scene + 0.2, 0.4); if (n.on) GFX.at(g, 960, 520, n, q => { q.save(); q.lineCap = 'round'; [[-26, 0], [26, 0]].forEach(([dy]) => { q.beginPath(); q.moveTo(-44, dy); q.lineTo(44, dy); q.lineWidth = 34; q.strokeStyle = MKC.C.INK; q.stroke(); q.lineWidth = 20; q.strokeStyle = '#D14A44'; q.stroke(); });
            q.beginPath(); q.moveTo(28, -66); q.lineTo(-28, 66); q.lineWidth = 34; q.strokeStyle = MKC.C.INK; q.stroke(); q.lineWidth = 20; q.strokeStyle = '#D14A44'; q.stroke(); q.restore(); });
          STAGE.chapterCard(c, T.each + 0.05, T.each + 2.1, 'The voice experiment', { x: 960, y: 150, scale: 0.6 });
        } },
      { at: T.asked, name: 'the Higgsfield balance, 858.84 credits; Seed Audio; the author\'s "Go, 20 credits"', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          MKC.page(g, 160, 110, 900, 420, { title: 'HIGGSFIELD · BALANCE', titleColor: C.DARK, rows: [] });
          MKC.text(g, '858.84', 610, 360, { px: 150, weight: 900, color: C.INK, align: 'center' }); MKC.text(g, 'credits', 610, 470, { px: 52, weight: 800, color: '#5A6472', align: 'center' });
          const a = MKC.slideIn(t, T.seed - 0.2, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'SEED AUDIO 1.5', 1450, 300, { px: 56, color: '#3A8594' }); g.restore(); }
          MKC.note(g, 900, 600, 760, '"Go, 20 credits"', { head: 'OSITA', headPx: 40, px: 72, color: '#FFF1C9', rot: -2, k: seg(t, T.twenty, T.twenty + 0.35) });
          MKC.hero(c, { x: 400, y: 1040, s: 0.46, face: 1, pose: t > T.twenty ? 'thumbs_up' : 'stand', expr: t > T.twenty ? 'happy' : 'neutral', look: [1, -0.3], turn: 0.4 });
        } },
      { at: T.picked, name: 'the seven reference voices, one per character, each tagged with its take', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, SKY); const g = c.g, t = c.t;
          REFS.forEach(([name, face, take], i) => { const t0 = T.picked + 0.1 + i * 0.22, a = MKC.slideIn(t, t0, 0.35); if (a <= 0) return;
            const y = 70 + i * 134, x = 90 + (1 - a) * -200; g.save(); g.globalAlpha *= Math.min(1, a * 2);
            if (face) MKC.still(g, 'c_face_' + face, x, y, 112, 112, { frame: 'none' }); else { MKC.rr(g, x, y, 112, 112, 12); MKC.fs(g, '#F3E3C8', 4); MKC.icon(g, 'speaker', x + 60, y + 56, 0.5); }
            MKC.text(g, name, x + 140, y + 56, { px: 46, weight: 900, color: C.INK });
            MKC.rr(g, 560, y + 6, 1000, 100, 14); MKC.fs(g, '#FFFDF8', 3.4); MKC.wave(g, D.refs[name], 580, y + 56, 960, 86, { color: '#5B8DEF', to: Math.min(D.refs[name].length, 260), k: seg(t, t0 + 0.2, t0 + 1.0), floor: 0.25, bar: 3 });
            MK.chip(g, 'TAKE ' + take, 1700, y + 56, { px: 44, color: C.PLUM }); g.restore(); });
        } },
      { at: T.split, name: 'take 5\'s sound splits into voice and room; the 42 re-spoken lines light up among the 57', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          const s = FILM.ease.inOutCubic(seg(t, T.room - 0.1, T.room + 0.6)), up = FILM.ease.inOutCubic(seg(t, T.fortytwo - 0.5, T.fortytwo + 0.2));
          const y0 = lerp(540, 170, up), sc = lerp(1, 0.62, up);
          const lane = (e, label, col, y, a) => { g.save(); g.globalAlpha *= a; MKC.rr(g, 100, y - 90 * sc, 1720, 180 * sc, 18); MKC.fs(g, '#FFFDF8', 4); MKC.wave(g, e, 400, y, 1390, 160 * sc, { color: col, floor: 0.2, bar: 3 }); MKC.text(g, label, 130, y, { px: Math.max(40, 46 * sc), weight: 900, color: C.DARK }); g.restore(); };
          if (s < 1) lane(D.k5.take, 'TAKE 5', '#5A6472', y0, 1 - s);
          if (s > 0) { lane(D.k5.voice, 'VOICE', '#5B8DEF', y0 - 115 * s * sc, s); lane(D.k5.bg, 'ROOM', '#E0884A', y0 + 115 * s * sc, s); }
          if (up > 0) { const lit = seg(t, T.fortytwo + 0.1, T.spoken + 0.6);
            NUMS.forEach((n, i) => { const x = 110 + (i % 19) * 90, y = 520 + Math.floor(i / 19) * 150, kept = KEPT.includes(n), on = !kept && lit * 42 > NUMS.filter((m, j) => j < i && !KEPT.includes(m)).length;
              g.save(); g.globalAlpha *= up; MKC.rr(g, x, y, 78, 112, 10); MKC.fs(g, on ? '#FFE08A' : (kept ? '#E8E4EA' : '#FFFFFF'), 3);
              MKC.text(g, String(n), x + 39, y + 56, { px: 34, weight: 900, color: kept ? '#9AA0AA' : C.INK, align: 'center' }); g.restore(); });
            const a = seg(t, T.spoken, T.spoken + 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, '42 RE-SPOKEN · 15 KEPT', 960, 1000, { px: 48, color: '#B07A2A' }); g.restore(); } }
        } },
      { at: T.every, name: 'two meters fill: 42 of 42 words read back; speaker match 0.86 to 0.90', in: { type: 'cut' },
        draw(c) { MKC.bg(c, SKY); meters(c); } },
      { at: T.newBeat, name: 'the new voice (v3) of "Anything that needs doing?", with its own sound, in the pause', in: { type: 'cut' },
        clips: [{ name: 'c_vnew', rect: [240, 60, 1440, 810], srcIn: 12.70, audio: true, gain: -2 }],
        draw(c) { MKC.bg(c, DARK); MKC.clip(c, { bezel: 'frame' }); MK.chip(c.g, 'THE NEW VOICE', 960, 960, { px: 56, color: '#B5483F' }); } },
      { at: T.nobody, name: 'the meters hold; the headphones were never played; silence', in: { type: 'cut' },
        draw(c) { MKC.bg(c, SKY); meters(c, { hold: seg(c.t, T.nobody, T.nobody + 0.5) }); } },
      { at: T.did, name: 'the author\'s answer; you turn the new voice down; the old one is kept', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          MKC.note(g, 120, 90, 1000, '"This new voices are bad... Pls I prefer the old"', { head: 'OSITA', headPx: 40, px: 64, color: '#FFF1C9', rot: -1.5, k: seg(t, T.did, T.did + 0.35) });
          const a = MKC.slideIn(t, T.bad - 0.3, 0.45);
          if (a > 0) { g.save(); g.globalAlpha *= a;
            [['OLD', 'c_vold', 160, '#2F8F4E'], ['NEW', 'c_vnew', 640, '#B5483F']].forEach(([n, k, x, col]) => { MKC.still(g, k, x, 560, 420, 236, { frame: 'photo' }); MKC.icon(g, 'speaker', x + 210, 678, 0.55, { on: 1 }); MK.chip(g, n + ' VOICE', x + 210, 860, { px: 44, color: col }); });
            const x1 = seg(t, T.bad + 0.2, T.bad + 0.5), ok = seg(t, T.preferred + 0.2, T.preferred + 0.5);
            if (x1 > 0) MKC.icon(g, 'cross', 1040, 580, 1.2 * MKC.pop(x1)); if (ok > 0) MKC.icon(g, 'check', 560, 580, 1.2 * MKC.pop(ok)); g.restore(); }
          const no = t > T.bad;
          MKC.hero(c, { x: 1540, y: 1030, s: 0.66, face: -1, pose: no ? 'no' : 'stand', expr: no ? 'firm' : 'neutral', look: [1, 0.2], turn: 0.45 });
        } },
      { at: T.back, name: 'final v4, its own voices: "Has anyone ever retired from here?" (picture only); the picture fixes kept', in: { type: 'cut' },
        clips: [{ name: 'c_v4end', rect: [60, 150, 1120, 630], srcIn: 433.3, audio: false }],
        draw(c) {
          MKC.bg(c, SKY); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'frame', label: 'FINAL V4 · ITS OWN VOICES' });
          const fixes = [['take 1', 'cel v2'], ['take 4', 'cel v3'], ['take 6', 'cel v3'], ['take 7', 'cel v2'], ['take 8', 'cel v2'], ['take 9', 'cel v3'], ['take 12', 'cel']];
          MKC.page(g, 1240, 90, 620, 900, { title: 'FIXED TAKES: KEPT', titlePx: 44, titleColor: '#2F8F4E', rowGap: 10, rows: fixes.map(([f, v], i) => ({ t: f, sub: v, px: 48, done: seg(t, T.kept + i * 0.12, T.kept + 0.3 + i * 0.12) })) });
        } },
      { at: T.oldBeat, name: 'the old voice (v2) of the same line, with its own sound, in the pause', in: { type: 'cut' },
        clips: [{ name: 'c_vold', rect: [240, 60, 1440, 810], srcIn: 10.62, audio: true, gain: -2 }],
        draw(c) { MKC.bg(c, DARK); MKC.clip(c, { bezel: 'frame' }); MK.chip(c.g, 'THE OLD VOICE', 960, 960, { px: 56, color: '#2F8F4E' }); } },
      { at: T.copy, name: 'one test line, old beside new, and a go button waiting; Copy this', push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          MKC.lineCard(g, 700, 160, { n: 'L41', who: 'STAN', line: '"Anything that needs doing?"', w: 1000, h: 200, px: 54, lineY: 120, k: seg(t, T.test, T.test + 0.35) });
          const a = MKC.slideIn(t, T.beside - 0.2, 0.45);
          if (a > 0) [['OLD', 400, '#2F8F4E'], ['NEW', 780, '#B5483F']].forEach(([n, x, col]) => { g.save(); g.globalAlpha *= a; MKC.rr(g, x - 150, 330 + (1 - a) * 50, 300, 300, 30); MKC.fs(g, '#FFFDF8', 4.6);
            MKC.icon(g, 'speaker', x, 450 + (1 - a) * 50, 0.9, { on: 0.5 + 0.5 * Math.sin((t - T.beside) * 4 + (n === 'NEW' ? 1.6 : 0)) }); MK.chip(g, n, x, 590 + (1 - a) * 50, { px: 44, color: col }); g.restore(); });
          const b = MKC.slideIn(t, T.pay - 0.3, 0.4);
          if (b > 0) { g.save(); g.globalAlpha *= b; MKC.icon(g, 'button', 1240, 560, 1.2, { press: 0 }); MK.chip(g, 'GO ?', 1240, 680, { px: 52, color: '#B07A2A' }); g.restore(); }
          MKC.hero(c, { x: 1730, y: 1010, s: 0.5, face: -1, pose: 'think', expr: 'neutral', look: [1, 0.1], turn: 0.4 });
          MK.copyCard(c, 'Send one test line, beside the old one, before you pay.', T.copy, T.next);
        } },
    ],
  });
})();
