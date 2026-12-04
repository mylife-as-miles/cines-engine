/* C19 · WHERE IT FALLS SHORT ("So where does it fall short?" to "And that film is on hold.")
   The studio dims; the headphones sit on the author's chair, where chapter 17 left them. You laugh at the D-Word's finger on the
   monitor (the cold open's gag, picture only); the laptop gets what chapter 1 showed Claude gets: the contact sheet's twelve
   stills and a flat waveform, with numbers. The recaps come back in their owners' own drawing, smaller and on the dimmed set, so
   each is recognised at once: chapter 16's two bars (42 of 42 words, speaker match 0.86 to 0.90) beside the author's chair with
   the headphones and a NO on its back; chapter 6's toy wide, the model on its table with its ticks (a toy key turns in its side,
   the one new joke); chapter 5's two refused rounds of Q08 on their monitors, the ≈ $10.67 tag and the REFUSED stamp; chapter
   9's fal meter and terminal, and the Gemini key's HTTP 429. The handbook on four branches, each book at the end of its own
   branch line, its thickness drawn from its line count (exaggerated so the drift shows). The Weight of Heaven's 274 lessons
   scroll past outside the book. The film can on the shelf, paused. Round 3: only the chapter's first shot comes in by the
   orange wipe, the rest by cuts; the chapter card at the standard size; REFUSED lands on the author's chair as the NO does,
   and the price tag hangs from the round-1 monitor; the last shot is a cut to the shelf whole, the laptop out of shot. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C19'));
  const { seg, clamp, lerp } = FILM;
  // Media reused from their owners (registered in their own sequences, loaded before this one): A's contact sheet of the D-Word
  // (a_sheet, C01) and the cold open's finger (a_c00_finger, clip a_dw_final, C00/C01); B's Q15 wide (b_q15a, C06), the two
  // Q08 rounds (clips b_q08a_t1, b_q08b_t2 and their stills, C05). Mine: the D-Word final's waveform.
  MK.add({ d_wf_dw_final: 'out/media/d/d_wf_dw_final.png' });
  const T = {
    a: MKD.chapter('C19'), short: W('fall short'),
    cant: W("Claude can't watch"), way: W('the way you do'), measures: W('It measures'),
    voices: W('The new voices'), better: W('measured better'), worse: W('sounded worse'),
    toy: W('The toy wide'), passed: W('passed every number'), number: W('number'),
    paid: W('Paid takes'), wrong: W('went wrong'), two: W('rounds of one scene'), refused: W('both refused'),
    money: W('The money ran out'), film: Wend('money ran out'), gemini: W('Gemini key'), cap: W('monthly cap'),
    drifted: W('The handbook has drifted'), branches: W('across branches'),
    lessons: W('lessons from The Weight'), yet: W("aren't in it yet"),
    hold: W('And that film is on hold'),
  };
  T.toyW = W('toy', { after: T.toy });
  T.betterW = W('better', { after: T.better });
  T.worseW = W('worse', { after: T.worse });
  T.ten = W('about', { after: T.two });   // "about $10" (the number itself may be spelt either way)
  T.refusedW = W('refused', { after: T.refused });
  T.outW = W('out', { after: T.money });
  T.monthly = W('monthly', { after: T.gemini });
  T.heaven = W('Heaven', { after: T.lessons });
  T.holdW = W('on hold', { after: T.hold });
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#F4C98E', DIM = '#C8B49C', VEIL = 'rgba(200,180,156,0.22)';
  // the hero, open-eyed: o.mood takes a face from MKC.MOODS (wry, wince, oops, doubt, smile, keen); drawn after any dim
  const hero = (c, o) => { const { mood, ...rest } = o; const s = rest.s || 0.6;
    return c.fig('hero', Object.assign({ s, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 4) * s * 1.4 }, mood ? MKC.MOODS[mood] : {}, rest)); };
  const veil = (g, x, y, w, h) => { g.save(); g.fillStyle = VEIL; MKD.rr(g, x, y, w, h, 18); g.fill(); g.restore(); };   // a recap sits back

  // chapter 16's two meters (its own layout, MKC's page and meter), drawn at scale s from (x, y); w1, w2 0..1 fill them
  function voiceBars(g, x, y, s, w1, w2) {
    const MC = MKC.C; g.save(); g.translate(x, y); g.scale(s, s); g.translate(-110, -110);
    MKC.page(g, 110, 110, 1340, 340, { title: 'words read back (Whisper)', titleColor: '#3A8594', titlePx: 64, rows: [] });
    MKC.meter(g, 170, 300, 800, w1, { h: 80, color: '#5BAE6A' });
    MKC.text(g, Math.round(42 * w1) + ' of 42', 1190, 340, { px: 72, weight: 900, color: MC.INK, align: 'center' });
    MKC.page(g, 110, 560, 1340, 340, { title: 'speaker match, median', titleColor: MC.PLUM, titlePx: 64, rows: [] });
    MKC.meter(g, 170, 750, 800, lerp(0.86, 0.9, w2), { h: 80, color: '#A564C9' });
    g.save(); g.setLineDash([12, 10]); g.lineWidth = 5; g.strokeStyle = MC.INK; g.beginPath(); g.moveTo(170 + 800 * 0.86, 730); g.lineTo(170 + 800 * 0.86, 850); g.stroke(); g.restore();
    MKC.text(g, w2 > 0 ? '0.86 → ' + lerp(0.86, 0.9, w2).toFixed(2) : '0.86', 1190, 790, { px: 64, weight: 900, color: MC.INK, align: 'center' });
    if (w1 >= 1) MKC.icon(g, 'check', 1390, 160, 0.9); if (w2 >= 1) MKC.icon(g, 'check', 1390, 610, 0.9);
    g.restore();
  }

  FILM.seq({
    id: 'C19', title: 'Where it falls short', chapter: 'Where it falls short', from: T.a, bg: DIM,
    sound(S) {
      S.cue('dim', T.a + 0.1, { x: 960 });
      S.cue('meter_3', T.better - 0.1, { x: 600 }); S.cue('stamp', T.worseW - 0.05, { x: 1470 });
      S.cue('key_turn', T.toyW + 0.05, { x: 1100 });
      S.cue('stamp', T.refusedW, { x: 1250 });
      S.cue('power_down', T.outW, { x: 500 });
      S.cue('page_flip', T.lessons, { x: 900 });
    },
    shots: [
      // ---------------------------------------------------------------- the studio dims
      { at: T.a, name: 'the studio dims; the headphones on the author\'s chair; you, wry', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 1012 },
        draw(c) {
          const t = c.t; const d = seg(t, T.a + 0.2, T.short + 0.6, 'inOutSine');
          MKD.studio(c, { book: 9, laptopScreen: (q, sx, sy, sw, sh) => MKD.miniTerm(q, sx, sy, sw, sh, []),
            onChair: (q, ch) => MKD.headphones(q, ch.seat[0], ch.seat[1] - 150 * 0.52, 0.52, {}) });
          MKD.dim(c, 0.42 * d);   // the room dims; the hero, drawn after, keeps his colour
          hero(c, { x: 1670, y: 1012, s: 0.66, face: -1, pose: t > T.short + 0.15 ? 'shrug' : 'stand', mood: d > 0.5 ? 'wry' : null, look: [1, 0.1], turn: 0.3 });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.85, 'Where it falls short');
        } },
      // ---------------------------------------------------------------- you watch; Claude measures (chapter 1's sheet and wave)
      { at: T.cant, name: 'you laugh at the D-Word\'s finger on the monitor (picture only); the laptop gets the contact sheet and a flat waveform', in: 'cut',
        clips: [{ name: 'a_dw_final', rect: [110, 150, 880, 495], srcIn: 82.9, audio: false }],   // the finger drops at 83.9 s (C00)
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          const [cx, cy, cw, ch] = c.shot.clips[0].rect;
          MK.screen(g, 'a_c00_finger', cx, cy, cw, ch, { stand: true });   // the still under the clip (the video lands on top)
          // what Claude gets: the film turns into chapter 1's twelve stills and a flat waveform (its whatClaudeGets, at laptop size)
          const k = seg(t, T.cant + 0.15, T.cant + 0.95), wv = seg(t, T.way - 0.1, T.way + 0.5);
          MKD.laptop(g, 1500, 960, 560, 350, { screen: (q, sx, sy, sw, sh) => {
            if (k < 1) MK.drawImg(q, MK.img.a_c00_finger, sx, sy, sw, sh, 'cover');
            q.fillStyle = `rgba(17,20,26,${k})`; q.fillRect(sx, sy, sw, sh);
            MKA.sheet(q, sx, sy, sw, { tiles: 12 * k, bare: true, ground: k });
            if (wv > 0) MKD.wave(q, 'd_wf_dw_final', sx + sw * 0.03, sy + sh * 0.8, sw * 0.94, sh * 0.16, { color: '#8D97A8', reveal: wv });
          } });
          MKD.slideIn(g, t, T.measures - 0.1, 0, 24, () => MK.chip(g, '12 stills', 1500, 330, { px: 48, color: C.TEAL_D }));
          MKD.slideIn(g, t, T.measures + 0.35, 0, 24, () => MK.chip(g, '−15.3 LUFS · LRA 13.9', 1500, 440, { px: 48, color: C.TEAL_D }));
          const laugh = t > T.cant + 1.1 && t < T.measures - 0.2, turned = t > T.measures - 0.2;
          hero(c, { x: 1080, y: 1000, s: 0.56, face: turned ? 1 : -1, pose: laugh ? 'hand_mouth' : 'stand', expr: laugh ? 'happy' : 'neutral', mood: laugh ? null : (turned ? 'wry' : 'smile'), look: turned ? [1, -0.6] : [1, -0.4], turn: 0.3 });
        } },
      // ---------------------------------------------------------------- measured better, sounded worse (chapter 16's two bars)
      { at: T.voices, name: 'the voice experiment, as chapter 16 drew it: both bars fill (42 of 42, 0.86 to 0.90); the author\'s chair with the headphones gets a NO', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          voiceBars(g, 110, 200, 0.75, seg(t, T.better - 0.25, T.betterW + 0.1, 'inOutCubic'), seg(t, T.better + 0.05, T.betterW + 0.4, 'inOutCubic'));
          veil(g, 110, 200, 1005, 255); veil(g, 110, 537.5, 1005, 255);
          const ch = MK.chair(g, 1470, 1000, 0.85, { stamp: { text: 'NO', k: seg(t, T.worseW - 0.15, T.worseW + 0.25) } });
          MKD.headphones(g, ch.seat[0], ch.seat[1] - 150 * 0.52, 0.52, {});
          const st = t > T.worseW - 0.1;
          hero(c, { x: 1760, y: 1000, s: 0.52, face: -1, pose: st && t < T.worseW + 1.0 ? 'hand_mouth' : 'stand', mood: st ? (t < T.worseW + 0.8 ? 'wince' : 'wry') : 'keen', look: st ? [1, 0.2] : [1, -0.5], turn: 0.3 });
        } },
      // ---------------------------------------------------------------- the toy wide (chapter 6's model on its table)
      { at: T.toy, name: 'the toy wide, as chapter 6 drew it: the Q15 print on its table like a model, its ticks slide in; a toy key turns in its side', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 620 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          // the table (chapter 6's), its legs standing on the floor line
          g.save(); g.fillStyle = '#8B5E3C'; MKB.rr(g, 300, 860, 960, 56, 10); MKB.ink(g, '#9A6B43', 4.6);
          [[360, 916], [1160, 916]].forEach(([lx, ly]) => { MKB.rr(g, lx, ly, 40, 84, 6); MKB.ink(g, '#8B5E3C', 4); }); g.restore();
          const x = 400, w = 760, h = Math.round(w * 506 / 1180), y = 860 - h - 46;
          g.save(); g.beginPath(); g.moveTo(x - 20, y + h + 20); g.lineTo(x + w + 20, y + h + 20); g.lineTo(x + w + 60, y + h + 40); g.lineTo(x - 60, y + h + 40); g.closePath(); MKB.ink(g, '#B9A58A', 4); g.restore();
          MKB.photo(g, 'b_q15a', x, y, w, h, { border: 12, frame: '#F3E3C8', grey: 0.25 });
          // the toy key in its side, on "toy": it winds
          const kk = seg(t, T.toyW - 0.05, T.toyW + 0.3, 'outBack'), rot = (t - T.toyW) * 3;
          if (kk > 0) { g.save(); g.globalAlpha *= clamp(kk * 2, 0, 1); g.translate(x + w + 14, y + h / 2); g.scale(kk, kk); MKD.rr(g, 0, -14, 70, 28, 8); MKD.fs(g, '#C9A26B', 4);
            g.translate(80, 0); g.scale(Math.cos(rot) * 0.9 + 0.1 * Math.sign(Math.cos(rot) || 1), 1); g.beginPath(); g.ellipse(0, -52, 34, 46, 0, 0, 7); g.ellipse(0, 52, 34, 46, 0, 0, 7); MKD.fs(g, '#C9A26B', 4.6); g.restore(); }
          // chapter 6's measurements, all ticked, on "passed every number"
          MKB.ticks(g, 1320, 230, [{ text: 'camera still', t0: T.passed }, { text: 'prop steady', t0: T.passed + 0.34 }, { text: 'actions on time', t0: T.number - 0.1 }], t, { px: 48 });
          const late = t > T.number + 0.4;
          hero(c, { x: 1640, y: 1000, s: 0.55, face: -1, pose: late ? 'shrug' : 'think', mood: late ? 'wry' : 'doubt', look: [1, 0.35], turn: 0.4 });
        } },
      // ---------------------------------------------------------------- paid takes refused (chapter 5's two monitors and stamp)
      { at: T.paid, name: 'Q08, as chapter 5 drew it: two refused rounds on their monitors (picture only), the ≈ $10.67 tag; REFUSED; they freeze and dim; REFUSED lands on the author\'s chair', in: 'cut',
        clips: [{ name: 'b_q08a_t1', rect: [160, 150, 720, 314], srcIn: 1.0, to: T.refusedW - T.paid, audio: false },
          { name: 'b_q08b_t2', rect: [1040, 150, 720, 314], srcIn: 0.2, to: T.refusedW - T.paid, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          const off = seg(t, T.refusedW, T.refusedW + 0.5);
          [['b_q08a_in', 'ROUND 1'], ['b_q08b', 'ROUND 2']].forEach(([still, label], i) => {
            const cl = c.shot.clips[i]; MKB.monitor(c, cl, still, { label });
            if (off > 0) { const [x, y, w, h] = cl.rect; g.save(); g.fillStyle = `rgba(12,14,20,${0.6 * off})`; g.fillRect(x, y, w, h); g.restore(); }   // stopped, dimmed
          });
          // the price tag hangs on a string from a hook under the round-1 monitor (it drops in on "about $10")
          const tg = MKB.slide(t, T.ten + 0.1, 0.45, -120), hx = 236, hy = 150 + 314 + 20;
          g.save(); g.beginPath(); g.arc(hx, hy + 6, 9, 0, 7); MKD.fs(g, '#8A8F99', 3.4); g.restore();
          if (tg.on) { const tx = 600, ty = 760 + tg.d; g.save(); g.globalAlpha *= tg.a; g.beginPath(); g.moveTo(hx, hy + 12); g.quadraticCurveTo(hx + 30, ty - 210, tx - 270, ty - 135); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore();
            MKB.tag(g, tx, ty, 0.9, '≈ $10.67', 'two rounds', { a: tg.a, rot: 0 }); }
          // the refusal is the author's: REFUSED lands on the back of their chair (dimmed, as the recaps are), as the NO did
          const ch = MK.chair(g, 1250, 1000, 0.74, { dim: 0.3 });
          MKD.chairStamp(g, ch, 'REFUSED', seg(t, T.refusedW - 0.15, T.refusedW + 0.25));
          const wr = t > T.wrong - 0.1, rf = t > T.refusedW;
          hero(c, { x: 1660, y: 1000, s: 0.52, face: -1, pose: rf && t < T.refusedW + 1.0 ? 'hand_mouth' : 'stand', mood: rf ? (t < T.refusedW + 0.9 ? 'wince' : 'wry') : (wr ? 'oops' : 'keen'), look: [1, -0.6], turn: 0.3 });
        } },
      // ---------------------------------------------------------------- the money and the cap (chapter 9's meter and terminal)
      { at: T.money, name: 'the money ran out, as chapter 9 drew it: the fal meter stops at ≈ $91.56, "Exhausted balance."; the Gemini key answers HTTP 429', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DIM);
          MKB.meter(g, 120, 150, 760, '≈ $91.56', { label: 'fal · the 25 takes', stopped: t > T.outW, px: 90 });   // $102.45 on fal in all, less $10.89 of reference stills (C09)
          MK.term(g, 960, 150, 860, 300, { title: 'fal · 29 Nov', px: 40, typed: (t - T.money + 0.05) * 100,
            lines: [{ text: 'HTTP 403', color: '#E5675C' }, { text: 'User is locked. Reason:', color: '#E8ECF2' }, { text: 'Exhausted balance.', color: '#E5675C', lit: t > T.outW + 0.1 }] });
          veil(g, 120, 150, 760, 210); veil(g, 960, 150, 860, 300);
          if (t > T.gemini - 0.15) MKD.slideIn(g, t, T.gemini - 0.15, 0, 40, () =>
            MK.term(g, 960, 520, 860, 240, { title: 'Gemini · 28 Nov', px: 40, typed: clamp((t - T.gemini + 0.05) * 40, 0, 14) + Math.max(0, (t - T.monthly + 0.1) * 60),
              lines: [{ text: 'HTTP 429', color: '#E5675C', lit: t > T.monthly + 0.6 }, '● the key hit its monthly cap'] }));   // research/03: HTTP 429 on 28 Nov, the key's monthly cap
          const out = t > T.outW, cap = t > T.monthly + 0.3;
          hero(c, { x: 480, y: 1000, s: 0.56, face: 1, pose: cap ? 'shrug' : 'stand', mood: cap ? 'wry' : (out ? 'oops' : 'keen'), look: t > T.gemini ? [1, -0.2] : [1, -0.7], turn: 0.3 });
        } },
      // ---------------------------------------------------------------- the handbook on four branches
      { at: T.drifted, name: 'the handbook on four branches, four thicknesses (lines of the skill on each), each book at the end of its branch', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#C9D3CF');
          // research/04 §2.2: main 4,224 lines; the AI-film branch 4,213; Oren's 4,898; the branch of The Prize That Became a Prison
          // (the Dawn Hunt documentary, ccr-1ecbd2a4) 4,065, plus the Tripo skill. Each row: the branch's name on a chip, its line
          // count under it, its book (thickness by lines) in the right column.
          const B = [['main', 4224, C.TEAL], ['the AI films', 4213, C.ORANGE], ['MY NAME IS OREN', 4898, '#7D6BA8'], ['The Prize That Became a Prison', 4065, '#C2584F']];
          const gx = 130, gy = 520, ex = 560, bs = 0.38;
          line(g, gx, gy, gx + 180, gy, 12, INK); line(g, gx, gy, gx + 180, gy, 6, '#6A7180'); g.beginPath(); g.arc(gx, gy, 20, 0, 7); MKD.fs(g, '#FFFFFF', 4.6);
          B.forEach(([n, lines, col], i) => {
            const k = seg(t, T.drifted + 0.15 + i * 0.25, T.drifted + 0.75 + i * 0.25, 'outCubic'); if (k <= 0) return;
            const by = 170 + i * 225;
            g.beginPath(); g.moveTo(gx + 180, gy); g.bezierCurveTo(gx + 340, gy, gx + 300, by, lerp(gx + 180, ex, k), by); g.lineWidth = 12; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = col; g.stroke();
            if (k > 0.6) { g.save(); g.globalAlpha *= seg(k, 0.6, 1);
              // the book at the line's end: its page block from its line count, the difference from main made 20 times larger so
              // the drift shows (main 9 pages, as on the shelf; Oren's the thickest, the Dawn Hunt branch's the thinnest)
              const pages = Math.max(1, 9 + (lines - 4224) / 20), b = MK.book(g, ex + 150 * bs, by + 208 * bs - 6, bs, { base: true, pages, color: col });
              MK.chip(g, n, b.right + 36, by - 34, { px: 48, color: col, align: 'left', upper: i >= 2 });   // a production's name in capitals; the branch and the group as written
              MKD.text(g, lines.toLocaleString('en-GB') + ' lines', b.right + 48, by + 46, { px: 48, weight: 900 });
              g.restore(); }
          });
        } },
      // ---------------------------------------------------------------- 274 lessons outside the book
      { at: T.lessons, name: 'The Weight of Heaven\'s 274 lessons scroll past, counted by "Heaven"; the way into the book is crossed on "aren\'t"', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#C9D3CF');
          const u = seg(t, T.lessons, T.heaven, 'inOutSine'), n = MKD.lessons.length, rowH = 62, x = 90, y = 90, w = 1120, h = 900;
          MKD.card(g, x, y, w, h, { title: 'LESSONS · The Weight of Heaven', band: '#5A5F6B', bandH: 84, titlePx: 48 });
          g.save(); MKD.rr(g, x + 8, y + 92, w - 16, h - 100, 14); g.clip();
          const top = u * (n * rowH - (h - 120));
          const i0 = Math.max(0, Math.floor(top / rowH) - 1), i1 = Math.min(n, i0 + Math.ceil(h / rowH) + 2);
          // the rows are a blur while they run (the count is what is read); they settle on the last ones
          for (let i = i0; i < i1; i++) { const ry = y + 130 + i * rowH - top; MKD.text(g, String(i + 1), x + 90, ry, { px: 40, weight: 900, align: 'right', color: C.TEAL_D }); MKD.text(g, MKD.lessons[i], x + 120, ry, { px: 40, weight: 800, maxW: w - 160 }); }
          g.restore();
          const count = Math.min(n, Math.max(1, Math.round(u * n)));
          MKD.text(g, String(count), 1560, 260, { px: 170, weight: 900, align: 'center', color: '#FFFFFF', outline: 18 });
          MKD.text(g, 'lessons', 1560, 370, { px: 56, weight: 900, align: 'center' });
          // the book, closed, beside them; the way in, dashed, crossed on "aren't"
          MK.book(g, 1600, 960, 0.75, { base: true, pages: 9 });
          const ak = seg(t, T.heaven - 0.2, T.heaven + 0.3);
          if (ak > 0) { g.save(); g.globalAlpha *= ak; g.setLineDash([22, 16]); g.beginPath(); g.moveTo(1240, 560); g.quadraticCurveTo(1360, 560, lerp(1240, 1440, ak), lerp(560, 720, ak)); g.lineWidth = 10; g.strokeStyle = '#6A7180'; g.lineCap = 'round'; g.stroke(); g.setLineDash([]); g.restore(); }
          MKD.popAt(g, t, T.yet, 1360, 610, () => MKD.cross(g, 1360, 610, 44));
        } },
      // ---------------------------------------------------------------- on hold
      { at: T.hold, name: 'the film can on the shelf, The Weight of Heaven, paused', in: 'cut', push: { from: 1.0, to: 1.04, x: 1100, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; c.camera({ x: 470, y: 257, zoom: 2.1 });   // the shelf close, the first poster about 150 px clear of the left edge after the push; the laptop out of shot
          const S = MKD.studio(c, { book: 9, laptop: false });
          MKD.dim(c, 0.42);
          // the can (on the shelf since chapter 10) lit in the dim room, the pause over it
          const cn = S.can, cx = cn.x, cy = cn.y;
          g.save(); const gr = g.createRadialGradient(cx, cy, 10, cx, cy, 190); gr.addColorStop(0, 'rgba(255,236,200,0.55)'); gr.addColorStop(1, 'rgba(255,236,200,0)'); g.fillStyle = gr; g.fillRect(cx - 220, cy - 220, 440, 440); g.restore();
          MK.filmCan(g, cx, cy, cn.s); MKD.slideIn(g, t, T.hold + 0.3, 0, 14, () => MK.nameChip(g, 'The Weight of Heaven', cx - 10, S.shelf.y + 62, { px: 28, color: '#5A5F6B' }));
          MKD.popAt(g, t, T.holdW, cx + 30, cy - 62, () => MKD.pause(g, cx + 30, cy - 62, 24));
        } },
    ],
  });
})();
