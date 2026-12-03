/* C14 · THE FREE CLEAN-UP ("Every take came back with faults" to "what free can't do")
   The film's tools folder in the terminal (36 tools, the 13 fix scripts lit, 9,417 lines) with the chapter card; take 9's
   top-left corner at 3x: the CapCut mark over Stan's collar, the fill's smudge, the sum that un-blends it and the clean
   collar; the raw take against the cel pass (T01, picture only) under the author's note; four held pairs of drawings
   bracketed, and the line inked again; a face drawn in the kit breaking into patches, its eye whites going blue (no frame
   was kept); Stan's model sheet, where the flat look belongs; the faults before and after at the same instant (Stan
   cheering, Karen twice and the Stan-Gary mix, the counter counting up, "Stanni", Karen dissolving); take 8 checked
   against the sheets and by Whisper, and what the first check missed; the paid redraws of take 3's wides (picture only)
   and the ledger, after the author's go; every pair shrinks into a grid under the Copy-this card. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  const M = { c_wm_mark: 'c_wm_mark.jpg', c_wm_fill: 'c_wm_fill.jpg', c_wm_clean: 'c_wm_clean.jpg', c_t01: 'c_t01.jpg', c_ink_raw: 'c_ink_raw.jpg', c_ink_cel: 'c_ink_cel.jpg',
    c_k04a: 'c_k04a.jpg', c_k04b: 'c_k04b.jpg', c_k03a: 'c_k03a.jpg', c_k03b: 'c_k03b.jpg', c_k03ca: 'c_k03ca.jpg', c_k03cb: 'c_k03cb.jpg', c_k11a: 'c_k11a.jpg', c_k11b: 'c_k11b.jpg',
    c_k08a: 'c_k08a.jpg', c_k08b: 'c_k08b.jpg', c_k10a: 'c_k10a.jpg', c_k10b: 'c_k10b.jpg', c_magi1: 'c_magi1.jpg', c_magi2: 'c_magi2.jpg' };
  for (let i = 1; i <= 8; i++) M['c_tw' + i] = 'c_tw' + i + '.jpg';
  Object.keys(M).forEach(k => { M[k] = 'out/media/c/' + M[k]; });
  M.c_c01 = DW + 'refs/C01_stan_sheet.png'; M.c_c05 = DW + 'refs/C05_karen_sheet.png';
  MK.add(M);
  MK.addClips({ c_t01: { src: DW + 'out/tests/T01_compare_side_by_side.mp4' }, c_magi1: { src: DW + 'out/takes/K03_magi_wide1.mp4' }, c_magi2: { src: DW + 'out/takes/K03_magi_wide2.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('every take came back'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    every: W('every take came back'), free: W('fixed for free'), code: W('in code'), first: W('first the watermark'), corner: W('in the corner'),
    filling: W('filling it in'), smeared: W('smeared nearby lines'), so: W('so claude worked out'), blended: W('was blended'), took: W('took it back out'),
    cel: W('then the cel pass'), asked: W('osita asked for it'), hand: W('hand drawn'), each: W('each drawing is held'), two: W('two frames'), inked: W('every line is inked'),
    flat: W('flattening the shading'), broke: W('broke faces'), blue: W('eye whites blue'), look: W('the flat look has to be'), given: W('the model is given'),
    faults: W('then the faults'), script: W('with a fix script'), twice: W('a character drawn twice'), gary: W('stan mixed with gary'), countdown: W('a countdown counting up'),
    name: W('stans name typed wrong'), karen: W('karen dissolving'), checked: W('each take was checked'), sheet: W('against its sheet'), whisper: W('by whisper'),
    only: W('only where code'), pay: W('did claude pay'), go: W('osita said go'), copy: W('copy this'), pay2: W('pay only for'),
  };
  T.next = FILM.W('for the intro');
  const C = MKC.C, MINT = '#CFE3DA', MINT2 = '#DDEBE4', DARK = '#2B2F36';
  const TOOLS = ['assemble_film.py', 'cel_look.py', 'clean_mark.py', 'fix_counter.py', 'fix_k01_chatter.py', 'fix_k04.py', 'fix_k05.py', 'fix_k06.py', 'fix_k07.py', 'fix_k07_v2.py',
    'fix_k08.py', 'fix_k08_v2.py', 'fix_k09.py', 'fix_k10.py', 'fix_k11.py', 'fix_k12.py', 'pa_voice.py', 'remove_watermark.py', 'shape_bed.py', 'toon_shade.py'];
  // the before / after pairs, with the fault's place in the frame (u, v, rx, ry in the frame's own 0..1)
  const PAIRS = {
    k04: ['c_k04a', 'c_k04b', [[0.18, 0.6, 0.11, 0.22]]], k03: ['c_k03a', 'c_k03b', [[0.5, 0.45, 0.05, 0.1], [0.65, 0.56, 0.05, 0.14], [0.17, 0.72, 0.09, 0.18]]],
    cnt: ['c_k03ca', 'c_k03cb', [[0.75, 0.28, 0.1, 0.06]]], k11: ['c_k11a', 'c_k11b', [[0.45, 0.53, 0.1, 0.07]]], k08: ['c_k08a', 'c_k08b', [[0.18, 0.4, 0.07, 0.14]]], k10: ['c_k10a', 'c_k10b', []],
  };
  // a before / after pair at full width with its rings; o.k: the after's arrival; o.tag: the fix script's name
  function pairShot(c, key, t0, tAfter, o) {
    o = o || {}; const g = c.g, t = c.t, [a, b, rings] = PAIRS[key], w = 840, h = 472, gap = 80, x0 = (1920 - 2 * w - gap) / 2, y = 230;
    MKC.still(g, a, x0, y, w, h, { frame: 'photo', label: 'BEFORE', labelColor: '#B5483F' });
    rings.forEach(([u, v, rx, ry], i) => MKC.ring(g, x0 + u * w, y + v * h, rx * w, ry * h, seg(t, t0 + 0.3 + i * 0.3, t0 + 0.8 + i * 0.3), { color: '#FF6B5A' }));
    const k = seg(t, tAfter, tAfter + 0.4);
    if (k > 0) { MKC.still(g, b, x0 + w + gap, y + (1 - MKC.slideIn(t, tAfter, 0.4)) * 40, w, h, { frame: 'photo', label: 'AFTER', labelColor: '#2F8F4E', alpha: Math.min(1, k * 2) });
      rings.forEach(([u, v, rx, ry], i) => MKC.ring(g, x0 + w + gap + u * w, y + v * h, rx * w, ry * h, seg(t, tAfter + 0.3 + i * 0.2, tAfter + 0.7 + i * 0.2), { color: '#6BD08A' })); }
    if (o.title) { const a2 = MKC.slideIn(t, t0, 0.35); g.save(); g.globalAlpha *= a2; MK.chip(g, o.title, 960, 110, { px: 56, color: C.DARK }); g.restore(); }
    if (o.tag) MK.chip(g, o.tag, 960, 880, { px: 44, color: '#3A8594' });
  }
  // a face drawn in the kit for the flat-shading failure (no frame of it was kept): o.patch 0..1, o.blue 0..1
  function face(g, x, y, s, o) {
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round';
    const skin = '#E9B48C';
    g.beginPath(); g.ellipse(0, 0, 200, 250, 0, 0, 7); MKC.fs(g, skin, 6);
    if (o.patch > 0) {   // flat shading islands: seeded patches in clashing tones, clipped to the face
      g.save(); g.beginPath(); g.ellipse(0, 0, 200, 250, 0, 0, 7); g.clip(); const R = FILM.rng('toon'); const cols = ['#D08F6A', '#F3C9A4', '#C98A73', '#E7A47A', '#B9785C'];
      for (let i = 0; i < 26; i++) { const k = clamp(o.patch * 26 - i, 0, 1); if (k <= 0) break; const px = (R() - 0.5) * 380, py = (R() - 0.5) * 480, pr = 40 + R() * 70;
        g.globalAlpha = 0.85 * k; g.beginPath(); for (let j = 0; j < 7; j++) { const a = j / 7 * Math.PI * 2 + R() * 0.6, rr2 = pr * (0.6 + R() * 0.6); g.lineTo(px + Math.cos(a) * rr2, py + Math.sin(a) * rr2); } g.closePath(); g.fillStyle = cols[i % cols.length]; g.fill(); }
      g.restore(); g.beginPath(); g.ellipse(0, 0, 200, 250, 0, 0, 7); g.lineWidth = 6; g.strokeStyle = C.INK; g.stroke();
    }
    const white = o.blue > 0 ? `rgb(${Math.round(255 - 120 * o.blue)},${Math.round(255 - 60 * o.blue)},255)` : '#FFFFFF';
    [-80, 80].forEach(ex => { g.beginPath(); g.ellipse(ex, -40, 52, 36, 0, 0, 7); MKC.fs(g, white, 5); g.beginPath(); g.arc(ex + 6, -38, 18, 0, 7); MKC.fs(g, '#3B2A22'); });
    [-80, 80].forEach(ex => { g.beginPath(); g.moveTo(ex - 50, -100); g.quadraticCurveTo(ex, -125, ex + 50, -102); g.lineWidth = 12; g.lineCap = 'round'; g.strokeStyle = '#4A3022'; g.stroke(); });
    g.beginPath(); g.moveTo(0, -10); g.quadraticCurveTo(-22, 50, 6, 60); g.lineWidth = 6; g.strokeStyle = C.INK; g.stroke();
    g.beginPath(); g.moveTo(-70, 120); g.quadraticCurveTo(0, 165, 70, 120); g.lineWidth = 8; g.stroke();
    g.restore();
  }

  FILM.seq({
    id: 'C14', title: 'The free clean-up', chapter: 'The free clean-up', from: T.every,
    sound(S) {
      S.cue('typing', T.every + 0.4, { x: 600 });
      S.cue('chalk_stroke', T.corner, { x: 760 }); S.cue('wrong', T.smeared + 0.1, { x: 760 });
      S.cue('chalk', T.blended - 0.3, { x: 960 }); S.cue('found', T.took + 0.2, { x: 1300 });
      S.cue('flip', T.two, { x: 960 });
      S.cue('glitch', T.broke, { x: 960 }); S.cue('sad_note', T.blue + 0.4, { x: 960 });
      S.cue('chalk_stroke', T.faults + 0.3, { x: 500 }); S.cue('ding', T.script + 0.4, { x: 1400 });
      S.cue('chalk_stroke', T.twice + 0.3, { x: 500 }); S.cue('ding', T.gary + 0.6, { x: 1400 });
      S.cue('ding', T.countdown + 1.2, { x: 1400 }); S.cue('ding', T.name + 1.1, { x: 1400 }); S.cue('ding', T.karen + 1.1, { x: 1400 });
      S.cue('toggle_on', T.sheet + 0.3, { x: 700 }); S.cue('toggle_on', T.whisper + 0.3, { x: 1300 });
      S.cue('coin_drop', T.go + 0.2, { x: 1400 });
      S.cue('card_land_2', T.copy + 0.3, { x: 960 });
    },
    shots: [
      { at: T.every, name: 'the film\'s tools folder: 36 tools, the 13 fix scripts lit, 9,417 lines; the chapter card', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 700, y: 560 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const n = Math.floor(seg(t, T.every + 0.4, T.free) * TOOLS.length + 1e-6);
          MK.term(g, 80, 290, 1080, 730, { title: 'ai-film/d-word/tools', px: 36, lines: [{ text: '> ls tools/', color: '#F2C37A' }].concat(TOOLS.slice(0, n).map(f => ({ text: f, color: /^fix_/.test(f) ? '#FFD98A' : '#9AA4B2' }))) });
          const a = MKC.slideIn(t, T.free - 0.2, 0.4), b = MKC.slideIn(t, T.free + 0.3, 0.4), d = MKC.slideIn(t, T.code, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, '36 TOOLS', 1510, 420, { px: 56, color: C.DARK }); g.restore(); }
          if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, '13 FIX SCRIPTS', 1510, 560, { px: 56, color: '#B07A2A' }); g.restore(); }
          if (d > 0) { g.save(); g.globalAlpha *= d; MK.chip(g, '9,417 LINES', 1510, 700, { px: 56, color: '#3A8594' }); g.restore(); }
          STAGE.chapterCard(c, T.every + 0.05, T.every + 2.1, 'The free clean-up', { x: 960, y: 150, scale: 0.6 });
        } },
      { at: T.first, name: 'take 9\'s top-left corner at 3x: the CapCut mark over Stan\'s collar', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 760, y: 330 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.still(g, 'c_wm_mark', 384, 120, 1152, 648, { frame: 'photo', label: 'TAKE 9 · TOP-LEFT CORNER, 3×' });
          MKC.ring(g, 384 + 0.27 * 1152, 120 + 0.31 * 648, 330, 90, seg(t, T.corner, T.corner + 0.5), { color: '#FF6B5A' });
        } },
      { at: T.filling, name: 'filled in: the smudge across the collar and the tie knot', in: { type: 'cut' }, push: { from: 1.02, to: 1.07, x: 760, y: 330 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.still(g, 'c_wm_fill', 384, 120, 1152, 648, { frame: 'photo', label: 'FILLED IN · remove_watermark.py' });
          MKC.ring(g, 384 + 0.27 * 1152, 120 + 0.33 * 648, 320, 110, seg(t, T.smeared, T.smeared + 0.5), { color: '#FF6B5A' });
        } },
      { at: T.so, name: 'the sum that un-blends the see-through mark; then the clean collar', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const parts = [['seen', '#FFFFFF'], [' = ', '#C9D1DC'], ['picture', '#FFD98A'], [' × (1 − a) + ', '#C9D1DC'], ['white', '#FFFFFF'], [' × a', '#C9D1DC']];
          g.save(); MKC.rr(g, 150, 80, 1620, 170, 24); MKC.fs(g, '#2B2F36', 4.6); g.restore();
          g.save(); g.font = '700 64px ' + "'DejaVu Sans Mono', monospace"; const tot = parts.reduce((s, [p]) => s + g.measureText(p).width, 0); g.restore();
          let x = 960 - tot / 2; const k = seg(t, T.so + 0.2, T.blended + 0.3);
          parts.forEach(([p, col], i) => { if (k * parts.length < i) return; x += MKC.text(g, p, x, 168, { px: 64, mono: true, weight: 700, color: col }); });
          MKC.still(g, 'c_wm_mark', 130, 380, 760, 428, { frame: 'photo', label: 'SEEN' });
          const b = MKC.slideIn(t, T.took, 0.45);
          MKC.arrow(g, 920, 594, 1010, 594, seg(t, T.took - 0.3, T.took), { color: '#FFD04A', bend: 0 });
          if (b > 0) MKC.still(g, 'c_wm_clean', 1030, 380 + (1 - b) * 50, 760, 428, { frame: 'photo', alpha: Math.min(1, b * 2), label: 'PICTURE · clean_mark.py', labelColor: '#2F8F4E' });
        } },
      { at: T.cel, name: 'the raw take against the cel pass (T01, picture only), under the author\'s note', in: { type: 'cut' },
        clips: [{ name: 'c_t01', rect: [60, 400, 1800, 506], srcIn: 0.0, audio: false }],
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.asked - 0.2, 0.4);
          if (a > 0) MKC.note(g, 300, 60 + (1 - a) * -60, 1320, '"try to make T01 more hand drawing like cel"', { head: 'OSITA', headPx: 40, px: 56, color: '#FFF1C9' });
          MKC.clip(c, { bezel: 'frame' });
          MK.chip(g, 'RAW TAKE', 510, 975, { px: 48, color: '#5A6472' }); MK.chip(g, 'CEL PASS', 1410, 975, { px: 48, color: C.PLUM });
        } },
      { at: T.each, name: 'eight frames, four drawings each held two frames, bracketed; then the line inked again', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const up = FILM.ease.inOutCubic(seg(t, T.inked - 0.3, T.inked + 0.4));
          const y0 = lerp(220, 70, up), sc = lerp(1, 0.62, up), tw = 200 * sc, th = 225 * sc, gx = 12 * sc, x0 = 960 - (8 * tw + 7 * gx + 3 * 24 * sc) / 2;
          for (let i = 0; i < 8; i++) { const x = x0 + i * (tw + gx) + Math.floor(i / 2) * 24 * sc; MKC.still(g, 'c_tw' + (i + 1), x, y0, tw, th, { frame: 'none' }); }
          for (let p = 0; p < 4; p++) { const k = seg(t, T.two - 0.4 + p * 0.25, T.two - 0.1 + p * 0.25); if (k <= 0) continue; const x = x0 + p * 2 * (tw + gx) + p * 24 * sc, w = 2 * tw + gx, yb = y0 + th + 24 * sc;
            g.save(); g.globalAlpha *= k; g.beginPath(); g.moveTo(x + 4, yb - 8 * sc); g.lineTo(x + 4, yb + 18 * sc); g.lineTo(x + w - 4, yb + 18 * sc); g.lineTo(x + w - 4, yb - 8 * sc); g.lineWidth = 8 * sc + 2; g.strokeStyle = '#D14A44'; g.lineJoin = 'round'; g.stroke();
            MKC.text(g, 'drawing ' + (p + 1), x + w / 2, yb + 62 * sc, { px: Math.max(40, 48 * sc), weight: 900, color: '#B5483F', align: 'center' }); g.restore(); }
          if (up < 0.5) { const a = MKC.slideIn(t, T.two + 0.8, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a * (1 - up * 2); MK.chip(g, '12 DRAWINGS A SECOND', 960, 860, { px: 52, color: C.DARK }); g.restore(); } }
          if (up > 0) { const k = up; g.save(); g.globalAlpha *= k;
            MKC.still(g, 'c_ink_raw', 330, 380 + (1 - k) * 80, 560, 560, { frame: 'photo', label: 'RAW', labelColor: '#5A6472' });
            MKC.still(g, 'c_ink_cel', 1030, 380 + (1 - k) * 80, 560, 560, { frame: 'photo', label: 'INKED AGAIN', labelColor: C.PLUM }); g.restore(); }
        } },
      { at: T.flat, name: 'a face drawn in the kit breaks into flat patches; its eye whites go blue; the tool dropped', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 960, y: 480 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          const patch = seg(t, T.broke - 0.3, T.broke + 1.0), blue = seg(t, T.blue + 0.1, T.blue + 0.7);
          face(g, 760, 520, 1.25 + 0.1 * patch, { patch, blue });
          MK.chip(g, 'toon_shade.py', 1450, 330, { px: 50, color: '#5A6472' });
          if (blue > 0.4) STAGE.stamp(c, 1450, 520, T.blue + 0.8, 'DROPPED', { size: 80, color: '#D14A44', rot: -0.12 });
          MKC.text(g, 'drawn here: no frame was kept', 760, 1000, { px: 44, weight: 800, color: '#5A7068', align: 'center' });
        } },
      { at: T.look, name: 'Stan\'s model sheet: the flat look has to be in the drawing the model is given; you point', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 800, y: 480 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const R = [90, 110, 1230, 820];
          MKC.still(g, 'c_c01', R[0], R[1], R[2], R[3], { frame: 'photo', label: 'C01 · STAN · THE MODEL SHEET', labelColor: C.PLUM });
          MKC.ring(g, R[0] + 0.85 * R[2], R[1] + 0.5 * R[3], 150, 400, seg(t, T.given - 0.6, T.given), { color: '#FFD04A' });
          MKC.hero(c, { x: 1640, y: 1020, s: 0.62, face: -1, pose: 'point', expr: 'happy', look: [1, -0.25], turn: 0.4 });
        } },
      { at: T.faults, name: 'before / after at the same instant: Stan cheering in the wide, then typing (take 4, fix_k04.py)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT2); pairShot(c, 'k04', T.faults, T.script + 0.2, { title: 'TAKE 4 · 2.0 s', tag: 'fix_k04.py' }); } },
      { at: T.twice, name: 'take 3 at 18.0 s: Karen twice and the Stan-Gary mix, then the redraw', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT); pairShot(c, 'k03', T.twice, T.gary + 0.4, { title: 'TAKE 3 · 18.0 s', tag: 'REDRAWN ON MAGI-2 · PAID' }); } },
      { at: T.countdown, name: 'the SOUL INTAKE counter counting up, then redrawn rolling down (fix_counter.py)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT2); pairShot(c, 'cnt', T.countdown, T.countdown + 1.0, { title: 'TAKE 3 · THE COUNTER', tag: 'fix_counter.py' }); } },
      { at: T.name, name: '"Stanni" then "Stan" (take 11 at 15.65 s, fix_k11.py)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT); pairShot(c, 'k11', T.name, T.name + 0.9, { title: 'TAKE 11 · 15.65 s', tag: 'fix_k11.py' }); } },
      { at: T.karen, name: 'Karen dissolving legs first (take 8, frame 684), then whole as she leaves', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT2); pairShot(c, 'k08', T.karen, T.karen + 0.9, { title: 'TAKE 8 · FRAME 684', tag: 'fix_k08.py' }); } },
      { at: T.checked, name: 'take 8 checked: against the sheets, every line by Whisper, and what the first check missed', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          MKC.still(g, 'c_k08b', 70, 120, 820, 461, { frame: 'photo', label: 'TAKE 8 · CUT BY CUT' });
          const s1 = MKC.slideIn(t, T.sheet - 0.4, 0.4);
          if (s1 > 0) { MKC.still(g, 'c_c05', 70, 690 + (1 - s1) * 60, 390, 260, { frame: 'photo', alpha: s1 }); MKC.still(g, 'c_c01', 500, 690 + (1 - s1) * 60, 390, 260, { frame: 'photo', alpha: s1 });
            const k = seg(t, T.sheet + 0.2, T.sheet + 0.5); if (k > 0) { MKC.icon(g, 'check', 430, 700, 1.1, { alpha: k }); MKC.icon(g, 'check', 860, 700, 1.1, { alpha: k }); } }
          MKC.page(g, 980, 110, 870, 860, { title: 'TAKE 8 · SECOND CHECK', titleColor: C.PLUM, rowGap: 18, rows: [
            { t: 'Whisper: the eight lines, as logged', done: seg(t, T.whisper + 0.2, T.whisper + 0.5) }, { t: 'cuts, twos, colour, loudness, sync', done: seg(t, T.whisper + 0.4, T.whisper + 0.7) },
            { t: 'Missed by the first check:', kind: 'h', gap: 6 }, { t: 'a pink heel over a chair back, a shoe with no leg, 0.25 s', lit: seg(t, T.whisper + 0.8, T.whisper + 1.1) }] });
        } },
      { at: T.only, name: 'the paid redraws of take 3\'s wides (MAGI-2, picture only) and the ledger, after the author\'s go', in: { type: 'cut' },
        clips: [{ name: 'c_magi1', rect: [70, 260, 1000, 563], srcIn: 0.0, to: 2.5, audio: false }, { name: 'c_magi2', rect: [70, 260, 1000, 563], srcIn: 0.0, from: 2.5, audio: false }],
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'frame', label: 'TAKE 3 · THE WIDES, REDRAWN' });
          MKC.page(g, 1150, 110, 700, 560, { title: 'PAID, AFTER THE GO', titleColor: '#B07A2A', rowGap: 24, rows: [
            { t: 'take 2 redraws', sub: '45 credits', dim: t < T.pay }, { t: 'take 3 wides', sub: '31.5 credits', dim: t < T.pay + 0.4 }] });
          const a = MKC.slideIn(t, T.go - 0.1, 0.4);
          if (a > 0) MKC.note(g, 1150, 720 + (1 - a) * 60, 700, '"Redraw both wides: 31.5"', { head: 'OSITA', headPx: 40, px: 54, color: '#FFF1C9', rot: -1.5 });
        } },
      { at: T.copy, name: 'every before / after pair shrinks into a grid; Copy this', push: { from: 1.0, to: 1.02, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          ['k04', 'k03', 'cnt', 'k11', 'k08', 'k10'].forEach((key, i) => { const [a, b] = PAIRS[key]; const k = MKC.slideIn(t, T.copy + i * 0.12, 0.45); if (k <= 0) return;
            const cx = 340 + (i % 3) * 620, cy = 210 + Math.floor(i / 3) * 300 + (1 - k) * 60, w = 260, h = 146;
            g.save(); g.globalAlpha *= Math.min(1, k * 2);
            MKC.still(g, a, cx - w - 10, cy - h / 2, w, h, { frame: 'photo' }); MKC.still(g, b, cx + 10, cy - h / 2, w, h, { frame: 'photo' });
            MKC.icon(g, 'cross', cx - w - 10 + 30, cy - h / 2 + 30, 0.7); MKC.icon(g, 'check', cx + 10 + 30, cy - h / 2 + 30, 0.7);
            MK.chip(g, key === 'k03' ? 'PAID' : 'FREE', cx, cy + h / 2 + 40, { px: 40, color: key === 'k03' ? '#B07A2A' : '#2F8F4E' }); g.restore(); });
          MK.copyCard(c, 'Free first. Pay only for what free can\'t do.', T.copy, T.next);
        } },
    ],
  });
})();
