/* C16 · THE VOICE EXPERIMENT ("Each CapCut take invents its own voices" to "before you pay for the rest")
   Stan in take 1 and in take 2, each with his line's waveform, not the same voice, with the chapter card; the Higgsfield
   balance and the author's "Go, 20 credits"; the seven reference voices, one per character, each from its take; take 5's
   sound split into voice and room, and the 42 re-spoken lines lighting up among the 57; two meters fill: 42 of 42 words
   read back, speaker match 0.86 to 0.90; the new voice of one line, with its own sound, in the pause; the meters hold,
   the headphones untouched; the author's answer, and you turn the new voice down; final v4 with its own voices (picture
   only) and the picture fixes kept, running on into Stan's L62 "I don't know." with its own voice, in the pause; one test
   line, old beside new, and a go button waiting, under the Copy-this card.
   Round 3: the pair's chips stay neutral until the author's answer lands on the chair (a note on "did", an OLD stamp on
   "preferred"); the third replay of the reel's L41 is gone: final v4's own L62 plays instead. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  MK.add({ c_st1: 'out/media/c/c_st1.jpg', c_st2: 'out/media/c/c_st2.jpg', c_v4end: 'out/media/c/c_v4end.jpg', c_vnew: 'out/media/c/c_vnew.jpg', c_vold: 'out/media/c/c_vold.jpg',
    c_l62: 'out/media/c/c_l62.jpg', c_l62_end: 'out/media/c/c_l62_end.jpg',
    c_face_stan: 'out/media/c/c_face_stan.jpg', c_face_karen: 'out/media/c/c_face_karen.jpg', c_face_gary: 'out/media/c/c_face_gary.jpg',
    c_face_chaz: 'out/media/c/c_face_chaz.jpg', c_face_piper: 'out/media/c/c_face_piper.jpg', c_face_ron: 'out/media/c/c_face_ron.jpg' });
  const REEL = DW + 'out/cuts/D-WORD_voices_before_after.mp4';
  MK.addClips({ c_v4end: { src: DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4' }, c_l62: { src: DW + 'out/cuts/D-WORD_final_v4_old-voices.mp4' }, c_vnew: { src: REEL }, c_vold: { src: REEL } });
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
  // the pair in the pause after "reference." (measured quiet 889.05-891.60): the new (v3) voice of L41 (reel 12.65-13.78), then
  // the old (v2) voice of the same line straight after it (reel 10.58-11.53); 1.15 + 0.97 s leave about 0.2 s of air each side
  T.newBeat = T.refEnd + 0.38;
  T.pairOld = T.newBeat + 1.18;
  // final v4's own L62, Stan's "I don't know." (final 440.53-440.98), in the pause after "fix." (measured quiet 902.68-903.80;
  // "fix."'s end anchor runs into "Copy", so it is placed back from "Copy"); the picture runs on into it from T.back
  T.l62 = T.copy - 0.93; T.l62End = T.l62 + 0.62;
  const L62 = 440.45;
  const C = MKC.C, D = MKC.DATA, SKY = '#D6E3EE', SKY2 = '#E3ECF3', DARK = '#2B2F36';
  // the reference voice per character and its take (audio/voices/VOICES.md)
  const REFS = [['STAN', 'stan', 1], ['KAREN', 'karen', 4], ['CHAZ', 'chaz', 5], ['RON', 'ron', 5], ['PIPER', 'piper', 6], ['GARY', 'gary', 7], ['ANNOUNCER', null, 3]];
  // the 57 spoken lines (L05-L62 without L22) and the 15 kept in their reference take (edit/voice/LINES.md)
  const KEPT = [5, 14, 15, 16, 19, 20, 23, 25, 27, 29, 31, 33, 35, 36, 38], NUMS = []; for (let n = 5; n <= 62; n++) if (n !== 22) NUMS.push(n);

  // the two meters (words read back, speaker match); o.hold dims the scene for "Nobody had listened"
  function meters(c, o) {
    const g = c.g, t = c.t, w1 = seg(t, T.word - 0.1, T.word + 0.9), w2 = seg(t, T.closer - 0.1, T.closer + 0.9);
    MKC.page(g, 110, 110, 1340, 340, { title: 'Words read back (Whisper)', titleColor: '#3A8594', rows: [] });
    MKC.meter(g, 170, 300, 800, w1, { h: 80, color: '#5BAE6A' });
    MKC.text(g, Math.round(42 * w1) + ' of 42', 1190, 340, { px: 72, weight: 900, color: C.INK, align: 'center' });
    MKC.page(g, 110, 560, 1340, 340, { title: 'Speaker match, median', titleColor: C.PLUM, rows: [] });
    MKC.meter(g, 170, 750, 800, lerp(0.86, 0.9, w2), { h: 80, color: '#A564C9' });
    g.save(); g.setLineDash([12, 10]); g.lineWidth = 5; g.strokeStyle = C.INK; g.beginPath(); g.moveTo(170 + 800 * 0.86, 730); g.lineTo(170 + 800 * 0.86, 850); g.stroke(); g.restore();
    MKC.text(g, (w2 > 0 ? '0.86 → ' + lerp(0.86, 0.9, w2).toFixed(2) : '0.86'), 1190, 790, { px: 64, weight: 900, color: C.INK, align: 'center' });
    if (w1 >= 1) MKC.icon(g, 'check', 1390, 160, 0.9); if (w2 >= 1) MKC.icon(g, 'check', 1390, 610, 0.9);
    if (o && o.hold) { g.save(); g.fillStyle = 'rgba(30,34,44,' + (0.55 * o.hold) + ')'; g.fillRect(0, 0, 1920, 1080); g.restore();
      g.save(); g.globalAlpha *= o.hold; MKC.icon(g, 'headphones', 1660, 470, 1.25, { color: '#9AA4B2' }); MK.chip(g, 'Not played', 1660, 680, { px: 52, color: '#B5483F' }); g.restore(); }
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
          [['c_st1', D.stan1.e, 'take 1', 130, T.each + 0.2, T.voices], ['c_st2', D.stan2.e, 'take 2', 1010, T.stan - 0.2, T.stan]].forEach(([k, e, lab, x, t0, tw]) => {
            const a = MKC.slideIn(t, t0, 0.45); if (a <= 0) return;
            g.save(); g.globalAlpha *= Math.min(1, a * 2);
            MKC.still(g, k, x, 330 + (1 - a) * 60, 780, 439, { frame: 'photo', label: lab, labelColor: C.PLUM, labelPx: 48 });
            MKC.rr(g, x, 850, 780, 150, 18); MKC.fs(g, '#FFFDF8', 4); MKC.wave(g, e, x + 30, 925, 720, 120, { color: '#5B8DEF', k: seg(t, tw + 0.2, tw + 1.5), floor: 0.2, n: 48 });
            g.restore(); });
          const n = FILM.pop(t, T.scene + 0.2, 0.4); if (n.on) GFX.at(g, 960, 520, n, q => { q.save(); q.lineCap = 'round'; [[-26, 0], [26, 0]].forEach(([dy]) => { q.beginPath(); q.moveTo(-44, dy); q.lineTo(44, dy); q.lineWidth = 34; q.strokeStyle = MKC.C.INK; q.stroke(); q.lineWidth = 20; q.strokeStyle = '#D14A44'; q.stroke(); });
            q.beginPath(); q.moveTo(28, -66); q.lineTo(-28, 66); q.lineWidth = 34; q.strokeStyle = MKC.C.INK; q.stroke(); q.lineWidth = 20; q.strokeStyle = '#D14A44'; q.stroke(); q.restore(); });
          STAGE.chapterCard(c, T.each + 0.05, T.each + 2.1, 'The voice experiment');
        } },
      { at: T.asked, name: 'the Higgsfield balance, 858.84 credits; Seed Audio; the author\'s "Go, 20 credits"', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 480 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          MKC.page(g, 160, 110, 900, 420, { title: 'Higgsfield · balance', titleColor: C.DARK, rows: [] });
          MKC.text(g, '858.84', 610, 360, { px: 150, weight: 900, color: C.INK, align: 'center' }); MKC.text(g, 'credits', 610, 470, { px: 52, weight: 800, color: '#5A6472', align: 'center' });
          const a = MKC.slideIn(t, T.seed - 0.2, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, 'Seed Audio 1.5', 1450, 300, { px: 56, color: '#3A8594' }); g.restore(); }
          const k0 = MKC.slideIn(t, T.twenty - 0.25, 0.4); if (k0 > 0) { g.save(); g.globalAlpha *= Math.min(1, k0 * 2); MK.term(g, 160, 620 - (1 - k0) * 40, 900, 230, { title: 'Claude Code', px: 52, lines: [{ who: 'author', text: 'Go, 20 credits' }] }); g.restore(); }
          MKC.authorChair(c, 1330, 1012, 0.78, { tick: seg(t, T.twenty + 0.1, T.twenty + 0.45) });
          MKC.hero(c, { x: 1730, y: 1012, s: 0.6, face: -1, pose: 'stand', mood: t > T.twenty + 0.4 ? 'keen' : 'sober', look: t > T.twenty - 0.2 ? [1, 0.2] : [1, -0.4], turn: 0.4 });
        } },
      { at: T.picked, name: 'the seven reference voices, one per character, each tagged with its take', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, SKY); const g = c.g, t = c.t;
          REFS.forEach(([name, face, take], i) => { const t0 = T.picked + 0.1 + i * 0.22, a = MKC.slideIn(t, t0, 0.35); if (a <= 0) return;
            const y = 70 + i * 134, x = 90 + (1 - a) * -200; g.save(); g.globalAlpha *= Math.min(1, a * 2);
            if (face) MKC.still(g, 'c_face_' + face, x, y, 112, 112, { frame: 'none' }); else { MKC.rr(g, x, y, 112, 112, 12); MKC.fs(g, '#F3E3C8', 4); MKC.icon(g, 'speaker', x + 60, y + 56, 0.5); }
            MKC.text(g, name, x + 140, y + 56, { px: 48, weight: 900, color: C.INK });
            MKC.rr(g, 560, y + 6, 1000, 100, 14); MKC.fs(g, '#FFFDF8', 3.4); MKC.wave(g, D.refs[name], 580, y + 56, 960, 86, { color: '#5B8DEF', to: Math.min(D.refs[name].length, 260), k: seg(t, t0 + 0.2, t0 + 1.0), floor: 0.25, n: 90 });
            MK.chip(g, 'take ' + take, 1700, y + 56, { px: 48, color: C.PLUM }); g.restore(); });
        } },
      { at: T.split, name: 'take 5\'s sound splits into voice and room; the 42 re-spoken lines light up among the 57', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          const s = FILM.ease.inOutCubic(seg(t, T.room - 0.1, T.room + 0.6)), up = FILM.ease.inOutCubic(seg(t, T.fortytwo - 0.5, T.fortytwo + 0.2));
          const y0 = lerp(540, 196, up), sc = lerp(1, 0.62, up);
          const lane = (e, label, col, y, a) => { g.save(); g.globalAlpha *= a; MKC.rr(g, 100, y - 90 * sc, 1720, 180 * sc, 18); MKC.fs(g, '#FFFDF8', 4); MKC.wave(g, e, 400, y, 1390, 160 * sc, { color: col, floor: 0.2, bar: 3 }); MKC.text(g, label, 130, y, { px: 48, weight: 900, color: C.DARK }); g.restore(); };
          if (s < 1) lane(D.k5.take, 'TAKE 5', '#5A6472', y0, 1 - s);
          if (s > 0) { lane(D.k5.voice, 'VOICE', '#5B8DEF', y0 - 115 * s * sc, s); lane(D.k5.bg, 'ROOM', '#E0884A', y0 + 115 * s * sc, s); }
          if (up > 0) { const lit = seg(t, T.fortytwo + 0.1, T.spoken + 0.6);
            NUMS.forEach((n, i) => { const x = 110 + (i % 19) * 90, y = 470 + Math.floor(i / 19) * 145, kept = KEPT.includes(n), on = !kept && lit * 42 > NUMS.filter((m, j) => j < i && !KEPT.includes(m)).length;
              g.save(); g.globalAlpha *= up; MKC.rr(g, x, y, 78, 112, 10); MKC.fs(g, on ? '#FFE08A' : (kept ? '#E8E4EA' : '#FFFFFF'), 3);
              MKC.text(g, String(n), x + 39, y + 58, { px: 44, weight: 900, color: kept ? '#9AA0AA' : C.INK, align: 'center' }); g.restore(); });
            const a = seg(t, T.spoken, T.spoken + 0.4); if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, '42 re-spoken · 15 kept', 960, 960, { px: 52, color: '#B07A2A' }); g.restore(); } }
        } },
      { at: T.every, name: 'two meters fill: 42 of 42 words read back; speaker match 0.86 to 0.90', in: { type: 'cut' },
        draw(c) { MKC.bg(c, SKY); meters(c); } },
      { at: T.newBeat, name: 'the new voice (v3) of "Anything that needs doing?", with its own sound, in the pause', in: { type: 'cut' },
        clips: [{ name: 'c_vnew', rect: [320, 80, 1280, 720], srcIn: 12.64, to: 1.15, audio: true, gain: -2, fade: [0.03, 0.06] }],
        draw(c) { MKC.bg(c, SKY); MKC.clip(c, { bezel: 'monitor' }); MKC.litChip(c.g, c.t, 'The new voice · L41', 990, 930, T.newBeat, T.newBeat + 1.15, { px: 56, color: '#5A6472' }); } },
      { at: T.pairOld, name: 'straight after it, the old voice (v2) of the same line, in the same frame: the pair back to back', in: { type: 'cut' },
        clips: [{ name: 'c_vold', rect: [320, 80, 1280, 720], srcIn: 10.57, to: 0.97, audio: true, gain: -2, fade: [0.03, 0.06] }],
        draw(c) { MKC.bg(c, SKY); MKC.clip(c, { bezel: 'monitor' }); MKC.litChip(c.g, c.t, 'The old voice · L41', 990, 930, T.pairOld, T.pairOld + 0.97, { px: 56, color: '#5A6472' }); } },
      { at: T.nobody, name: 'the meters hold; the headphones were never played; silence', in: { type: 'cut' },
        draw(c) { MKC.bg(c, SKY); meters(c, { hold: seg(c.t, T.nobody, T.nobody + 0.5) }); } },
      { at: T.did, name: 'the author\'s answer, as a note on the chair; the new voice crossed, the old ticked and stamped on the chair; you wince', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          MKC.bg(c, SKY2); const g = c.g, t = c.t;
          const k0 = MKC.slideIn(t, T.did, 0.4); if (k0 > 0) { g.save(); g.globalAlpha *= Math.min(1, k0 * 2); MK.term(g, 120, 90 - (1 - k0) * 40, 1080, 330, { title: 'Claude Code', px: 52, typed: (t - T.did) * 32, cursor: true, lines: [{ who: 'author', text: 'This new voices are bad...\nPls I prefer the old' }] }); g.restore(); }
          // the two voices stay neutral until the author's words judge them: NEW red on "bad", OLD green on "preferred"
          const a = MKC.slideIn(t, T.did - 0.2, 0.45), x1 = seg(t, T.bad + 0.2, T.bad + 0.5), ok = seg(t, T.preferred + 0.2, T.preferred + 0.5);
          if (a > 0) { g.save(); g.globalAlpha *= a;
            [['Old voice', 'c_vold', 140, '#2F8F4E', ok], ['New voice', 'c_vnew', 620, '#B5483F', x1]].forEach(([n, k, x, col, v]) => { MKC.still(g, k, x, 520, 420, 236, { frame: 'photo' }); MKC.icon(g, 'speaker', x + 370, 562, 0.36, { on: 1 });
              MK.chip(g, n, x + 210, 840, { px: 48, color: v > 0.5 ? col : '#5A6472' }); });
            if (x1 > 0) MKC.icon(g, 'cross', 1010, 530, 1.2 * MKC.pop(x1)); if (ok > 0) MKC.icon(g, 'check', 530, 530, 1.2 * MKC.pop(ok)); g.restore(); }
          // the author's answer lands on the chair: a note on "did", the OLD stamp on "preferred"
          MKC.authorChair(c, 1340, 1012, 0.72, { note: seg(t, T.did + 0.1, T.did + 0.5), stamp: { text: 'OLD', k: seg(t, T.preferred + 0.15, T.preferred + 0.45), color: '#2F8F4E' } });
          const bad = t > T.bad + 0.25;
          MKC.hero(c, { x: 1700, y: 1020, s: 0.62, face: -1, pose: bad ? 'hand_mouth' : 'stand', mood: bad ? 'wince' : 'keen', look: bad ? [1, 0.35] : [1, -0.3], turn: bad ? 0.55 : 0.4 });
        } },
      { at: T.back, name: 'final v4, its own voices (picture only): Karen, then Stan; the picture fixes kept; in the pause, Stan\'s L62 "I don\'t know." with its own voice', in: { type: 'cut' },
        clips: [{ name: 'c_v4end', rect: [110, 160, 1060, 596], srcIn: L62 - (T.l62 - T.back), to: T.l62 - T.back, audio: false },
          { name: 'c_l62', rect: [110, 160, 1060, 596], srcIn: L62, from: T.l62 - T.back, to: T.l62End - T.back, audio: true, gain: -1, fade: [0.03, 0.08], hold: 'c_l62_end' }],
        draw(c) {
          MKC.bg(c, SKY); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor', label: 'final v4 · its own voices', labelPx: 48 });
          const fixes = ['take 1', 'take 4', 'take 6', 'take 7', 'take 8', 'take 9', 'take 12'];
          MKC.page(g, 1240, 90, 600, 880, { title: 'Picture fixes: kept', titlePx: 48, titleColor: '#2F8F4E', rowGap: 10, rows: fixes.map((f, i) => ({ t: f, px: 48, done: seg(t, T.kept + i * 0.12, T.kept + 0.3 + i * 0.12) })) });
          if (t >= T.l62) MKC.litChip(g, t, '"I don\'t know." · L62', 640, 940, T.l62, T.l62End, { px: 52, color: '#3A8594' });
        } },
      { at: T.copy, name: 'the studio: one test line, the old voice beside the new on the desk, a go button waiting by the author\'s chair; Copy this', push: { from: 1.0, to: 1.02, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t;
          MKC.studio(c, { shelf: true, book: true, shelfCan: true, desk: { x: 80, y: 760, w: 1200, floor: 975 }, chair: { x: 1480, y: 1012, s: 0.8, name: 'OSITA MILES' } });
          MKC.lineCard(g, 760, 400, { n: 'L41', who: 'STAN', line: '"Anything that needs doing?"', w: 1000, h: 200, px: 54, lineY: 120, k: seg(t, T.copy + 0.2, T.copy + 0.55) });
          const a = MKC.slideIn(t, T.beside - 0.2, 0.45);
          if (a > 0) [['OLD', 400, '#2F8F4E'], ['NEW', 760, '#B5483F']].forEach(([n, x, col]) => { g.save(); g.globalAlpha *= Math.min(1, a * 2); MKC.rr(g, x - 140, 540 + (1 - a) * 50, 280, 220, 26); MKC.fs(g, '#FFFDF8', 4.6);
            MKC.icon(g, 'speaker', x - 10, 630 + (1 - a) * 50, 0.75, { on: 0.5 + 0.5 * Math.sin((t - T.beside) * 4 + (n === 'NEW' ? 1.6 : 0)) }); MK.chip(g, n, x, 720 + (1 - a) * 50, { px: 44, color: col }); g.restore(); });
          const b = MKC.slideIn(t, T.pay - 0.3, 0.4);
          if (b > 0) { g.save(); g.globalAlpha *= b; MKC.icon(g, 'button', 1110, 760 - 90 * 1.1, 1.1, { press: 0 }); MK.chip(g, 'GO ?', 1110, 560, { px: 52, color: '#B07A2A' }); g.restore(); }
          MKC.hero(c, { x: 1770, y: 1012, s: 0.6, face: -1, pose: 'stand', mood: t > T.pay ? 'sober' : 'keen', look: t > T.pay - 0.2 ? [1, 0.25] : [1, -0.2], turn: 0.4 });
          MK.copyCard(c, 'Send one test line, beside the old one, before you pay.', T.copy, T.next);
        } },
    ],
  });
})();
