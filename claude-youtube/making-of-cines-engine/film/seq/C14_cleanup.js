/* C14 · THE FREE CLEAN-UP ("Every take came back with faults" to "what free can't do")
   The film's tools folder in a terminal, three shell commands and what they print (36 tools, the 13 fix scripts, 9,417
   lines), with the chapter card; take 9's top-left corner at 3x: the CapCut mark ringed, then the fill's smudge on the
   collar, then the sum that un-blends it and the clean collar; the raw take against the cel pass (T01, on the monitor) under
   the author's words; four held pairs of drawings bracketed, then one face close up, raw and inked crossing twice, and its
   lines alone; toon_shade.py run in Claude Code beside a cream print of a face (drawn here: no frame was kept) breaking into
   patches, its eye whites going blue, the try dropped; Stan's model sheet, where the flat look belongs; the faults, each
   named and enlarged before and after (Stan cheering with the others, Karen twice, the Stan-Gary mix; the counter counting
   up and "Stanni" together, one above the other; Karen dissolving); take 8 checked cut by cut, against
   the sheets and by Whisper, and what the first check missed; the paid redraws of take 3's wides (on the monitor) and the
   ledger, after the author's go; every pair shrinks into a grid under the Copy-this card. */
(function () {
  'use strict';
  const DW = '../../ai-film/d-word/';
  const M = { c_wm_mark: 'c_wm_mark.jpg', c_wm_fill: 'c_wm_fill.jpg', c_wm_clean: 'c_wm_clean.jpg', c_t01: 'c_t01.jpg', c_ink_raw: 'c_ink_raw.jpg', c_ink_cel: 'c_ink_cel.jpg', c_ink_lines: 'c_ink_lines.jpg',
    c_k04a: 'c_k04a.jpg', c_k04b: 'c_k04b.jpg', c_k03a: 'c_k03a.jpg', c_k03b: 'c_k03b.jpg', c_k03ca: 'c_k03ca.jpg', c_k03cb: 'c_k03cb.jpg', c_k11a: 'c_k11a.jpg', c_k11b: 'c_k11b.jpg',
    c_k08a: 'c_k08a.jpg', c_k08b: 'c_k08b.jpg', c_k10a: 'c_k10a.jpg', c_k10b: 'c_k10b.jpg', c_magi1: 'c_magi1.jpg', c_magi2: 'c_magi2.jpg' };
  for (let i = 1; i <= 8; i++) M['c_tw' + i] = 'c_tw' + i + '.jpg';
  for (let i = 1; i <= 7; i++) { M['c_cnta' + i] = 'c_cnta' + i + '.jpg'; M['c_cntb' + i] = 'c_cntb' + i + '.jpg'; }
  for (let i = 1; i <= 4; i++) { M['c_k08r' + i] = 'c_k08r' + i + '.jpg'; M['c_k08f' + i] = 'c_k08f' + i + '.jpg'; }
  Object.keys(M).forEach(k => { M[k] = 'out/media/c/' + M[k]; });
  M.c_c01 = DW + 'refs/C01_stan_sheet.png'; M.c_c05 = DW + 'refs/C05_karen_sheet.png';
  MK.add(M);
  MK.addClips({ c_t01: { src: DW + 'out/tests/T01_compare_side_by_side.mp4' }, c_magi1: { src: DW + 'out/takes/K03_magi_wide1.mp4' }, c_magi2: { src: DW + 'out/takes/K03_magi_wide2.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('every take came back'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    every: W('every take came back'), faultsW: W('with faults'), free: W('fixed for free'), code: W('in code'), first: W('first the watermark'), corner: W('in the corner'),
    filling: W('filling it in'), smeared: W('smeared nearby lines'), so: W('so claude worked out'), blended: W('was blended'), took: W('took it back out'),
    cel: W('then the cel pass'), asked: W('osita asked for it'), hand: W('hand drawn'), each: W('each drawing is held'), two: W('two frames'), inked: W('every line is inked'),
    flat: W('flattening the shading'), broke: W('broke faces'), blue: W('eye whites blue'), look: W('the flat look has to be'), given: W('the model is given'),
    faults: W('then the faults'), script: W('with a fix script'), twice: W('a character drawn twice'), gary: W('stan mixed with gary'), countdown: W('a countdown counting up'),
    name: W('stans name typed wrong'), karen: W('karen dissolving'), checked: W('each take was checked'), sheet: W('against its sheet'), whisper: W('by whisper'),
    only: W('only where code'), pay: W('did claude pay'), go: W('osita said go'), copy: W('copy this'), pay2: W('pay only for'),
  };
  T.next = FILM.W('for the intro');
  const C = MKC.C, MINT = '#CFE3DA', MINT2 = '#DDEBE4', DARK = '#2B2F36';
  const FIX_SCRIPTS = ['fix_counter.py', 'fix_k01_chatter.py', 'fix_k04.py', 'fix_k05.py', 'fix_k06.py', 'fix_k07.py', 'fix_k07_v2.py', 'fix_k08.py', 'fix_k08_v2.py', 'fix_k09.py', 'fix_k10.py', 'fix_k11.py', 'fix_k12.py'];
  const FREE = 'Fixed in code · $0', PAID = 'Redrawn · paid';
  // the before / after pairs: [before, after] stills, and for the grid
  const PAIRS = { k04: ['c_k04a', 'c_k04b'], k03: ['c_k03a', 'c_k03b'], cnt: ['c_k03ca', 'c_k03cb'], k11: ['c_k11a', 'c_k11b'], k08: ['c_k08a', 'c_k08b'], k10: ['c_k10a', 'c_k10b'] };

  // a fault, before and after, enlarged: o.title (the fault in plain words), o.a / o.b (stills, or functions of the time giving
  // one), o.view {zoom, fx, fy} (the crop of both), o.ring [u, v, rx, ry] (in the panel's 0..1), tAfter (the after's arrival),
  // o.tag (fixed in code or paid), o.w, o.h (the panels), o.arrows (counting up / down)
  function faultPair(c, t0, tAfter, o) {
    const g = c.g, t = c.t, w = o.w || 820, h = o.h || 461, gap = 90, x0 = (1920 - 2 * w - gap) / 2, y = o.y || 240;
    const v = o.view || {}, A = typeof o.a === 'function' ? o.a(t) : o.a, B = typeof o.b === 'function' ? o.b(t) : o.b;
    const ti = MKC.slideIn(t, t0, 0.35);
    g.save(); g.globalAlpha *= ti; MK.chip(g, o.title, 960, 140 - (1 - ti) * 30, { px: 60, color: '#B5483F' }); g.restore();
    MKC.still(g, A, x0, y, w, h, Object.assign({ frame: 'photo', label: 'Before', labelColor: '#B5483F', labelPx: 48 }, v));
    const ring = (x, col, k) => { if (!o.ring) return; const [u, vv, rx, ry] = o.ring; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MKC.ring(g, x + u * w, y + vv * h, rx * w, ry * h, k, { color: col, lw: 12 }); g.restore(); };
    ring(x0, '#FF6B5A', seg(t, t0 + 0.25, t0 + 0.75));
    const k = seg(t, tAfter, tAfter + 0.35);
    if (k > 0) { MKC.still(g, B, x0 + w + gap, y + (1 - MKC.slideIn(t, tAfter, 0.35)) * 40, w, h, Object.assign({ frame: 'photo', label: 'After', labelColor: '#2F8F4E', labelPx: 48, alpha: Math.min(1, k * 2) }, v));
      ring(x0 + w + gap, '#6BD08A', seg(t, tAfter + 0.25, tAfter + 0.6)); }
    if (o.arrows) { MKC.arrow(g, x0 + w - 60, y + h - 40, x0 + w - 60, y + 50, seg(t, t0 + 0.3, t0 + 0.9), { color: '#FF6B5A', bend: 0 });
      if (k > 0) MKC.arrow(g, x0 + 2 * w + gap - 60, y + 50, x0 + 2 * w + gap - 60, y + h - 40, seg(t, tAfter + 0.2, tAfter + 0.8), { color: '#6BD08A', bend: 0 }); }
    const tg = seg(t, tAfter + 0.2, tAfter + 0.5); if (tg > 0) { g.save(); g.globalAlpha *= tg; MK.chip(g, o.tag, 960, y + h + 160, { px: 48, color: o.tag === PAID ? '#B07A2A' : '#2F8F4E' }); g.restore(); }
  }
  // a face drawn in the kit for the flat-shading failure: o.patch 0..1, o.blue 0..1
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
  const step = (key, n, t, t0, dt) => key + (1 + clamp(Math.floor((t - t0) / dt), 0, n - 1));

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
      { at: T.every, name: 'the film\'s tools folder: three shell commands and their answers (36 tools, the 13 fix scripts, 9,417 lines); the chapter card', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 700, y: 560 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const c1 = T.every + 0.5, o1 = T.free - 0.35, c2 = T.free - 0.1, o2 = T.free + 0.15, c3 = T.code - 0.4, o3 = T.code + 0.05;
          const L = [];
          if (t > c1) L.push({ who: 'shell', text: 'ls tools/*.py | wc -l' });
          if (t > o1) L.push({ who: 'out', text: '36', lit: t < c2 + 0.2 });
          if (t > c2) L.push({ who: 'shell', text: 'ls tools/fix_*.py' });
          for (let i = 0; i < 7; i++) if (t > o2 + i * 0.08) { const row = (FIX_SCRIPTS[2 * i] || '').padEnd(19) + (FIX_SCRIPTS[2 * i + 1] || ''); L.push(i ? { text: '    ' + row, color: MK.TERM.out } : { who: 'out', text: row }); }
          if (t > c3) L.push({ who: 'shell', text: 'cat tools/*.py | wc -l' });
          if (t > o3) L.push({ who: 'out', text: '9417', lit: true });
          MK.term(g, 110, 290, 1180, 720, { title: 'ai-film/d-word', px: 44, lines: L.slice(-9), cursor: t < o3 });   // the window scrolls: the last nine rows
          const a = MKC.slideIn(t, o1, 0.4), b = MKC.slideIn(t, o2 + 0.3, 0.4), d = MKC.slideIn(t, o3, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= a; MK.chip(g, '36 tools', 1580, 450, { px: 60, color: C.DARK }); g.restore(); }
          if (b > 0) { g.save(); g.globalAlpha *= b; MK.chip(g, '13 fix scripts', 1580, 600, { px: 60, color: '#B07A2A' }); g.restore(); }
          if (d > 0) { g.save(); g.globalAlpha *= d; MK.chip(g, '9,417 lines', 1580, 750, { px: 60, color: '#3A8594' }); g.restore(); }
          STAGE.chapterCard(c, T.every + 0.05, T.every + 2.1, 'The free clean-up');
        } },
      { at: T.first, name: 'take 9\'s top-left corner at 3x: the CapCut mark ringed', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 760, y: 330 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.still(g, 'c_wm_mark', 384, 120, 1152, 648, { frame: 'photo', label: 'take 9 · top-left corner, 3×', labelPx: 48 });
          MKC.ring(g, 384 + 0.205 * 1152, 120 + 0.14 * 648, 230, 70, seg(t, T.corner, T.corner + 0.5), { color: '#FF6B5A', lw: 12 });
        } },
      { at: T.filling, name: 'filled in: the smudge across the collar and the tie knot', in: { type: 'cut' }, push: { from: 1.02, to: 1.06, x: 760, y: 330 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.still(g, 'c_wm_fill', 384, 120, 1152, 648, { frame: 'photo', label: 'Filled in: a smear', labelColor: '#B5483F', labelPx: 48 });
          MKC.ring(g, 384 + 0.27 * 1152, 120 + 0.33 * 648, 320, 110, seg(t, T.smeared, T.smeared + 0.5), { color: '#FF6B5A', lw: 12 });
        } },
      { at: T.so, name: 'the sum that un-blends the see-through mark; then the clean collar', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const parts = [['seen', '#FFFFFF'], [' = ', '#C9D1DC'], ['picture', '#FFD98A'], [' × (1 − a) + ', '#C9D1DC'], ['white', '#FFFFFF'], [' × a', '#C9D1DC']];
          g.save(); MKC.rr(g, 150, 80, 1620, 170, 24); MKC.fs(g, '#2B2F36', 4.6); g.restore();
          g.save(); g.font = '700 64px ' + "'DejaVu Sans Mono', monospace"; const tot = parts.reduce((s, [p]) => s + g.measureText(p).width, 0); g.restore();
          let x = 960 - tot / 2; const k = seg(t, T.so + 0.2, T.blended + 0.3);
          parts.forEach(([p, col], i) => { if (k * parts.length < i) return; x += MKC.text(g, p, x, 168, { px: 64, mono: true, weight: 700, color: col }); });
          MKC.still(g, 'c_wm_mark', 130, 380, 760, 428, { frame: 'photo', label: 'Seen', labelPx: 48 });
          const b = MKC.slideIn(t, T.took, 0.45);
          MKC.arrow(g, 920, 594, 1010, 594, seg(t, T.took - 0.3, T.took), { color: '#FFD04A', bend: 0 });
          if (b > 0) MKC.still(g, 'c_wm_clean', 1030, 380 + (1 - b) * 50, 760, 428, { frame: 'photo', alpha: Math.min(1, b * 2), label: 'The mark taken out', labelColor: '#2F8F4E', labelPx: 48 });
        } },
      { at: T.cel, name: 'the raw take against the cel pass (T01, on the monitor, picture only), under the author\'s words', in: { type: 'cut' },
        clips: [{ name: 'c_t01', rect: [150, 420, 1620, 456], srcIn: 0.0, audio: false }],
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          const a = MKC.slideIn(t, T.asked - 0.2, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= Math.min(1, a * 2); MK.term(g, 250, 60 - (1 - a) * 40, 1420, 260, { title: 'Claude Code', px: 48, typed: (t - T.asked + 0.1) * 40, lines: [{ who: 'author', text: 'try to make T01 more hand\ndrawing like cel…' }] }); g.restore(); }
          MKC.clip(c, { bezel: 'monitor' });
          MK.chip(g, 'Raw take', 555, 965, { px: 52, color: '#5A6472' }); MK.chip(g, 'Cel pass', 1365, 965, { px: 52, color: C.PLUM });
        } },
      { at: T.each, name: 'eight frames, four drawings each held two frames, bracketed; then one face close up, raw and inked crossing, and its lines alone', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const up = FILM.ease.inOutCubic(seg(t, T.inked - 0.4, T.inked + 0.2));
          const y0 = lerp(300, 70, up), sc = lerp(1.02, 0.6, up), tw = 200 * sc, th = 225 * sc, gx = 12 * sc, x0 = 960 - (8 * tw + 7 * gx + 3 * 24 * sc) / 2;
          for (let i = 0; i < 8; i++) { const x = x0 + i * (tw + gx) + Math.floor(i / 2) * 24 * sc; MKC.still(g, 'c_tw' + (i + 1), x, y0, tw, th, { frame: 'none' }); }
          for (let p = 0; p < 4; p++) { const k = seg(t, T.two - 0.4 + p * 0.25, T.two - 0.1 + p * 0.25); if (k <= 0) continue; const x = x0 + p * 2 * (tw + gx) + p * 24 * sc, w = 2 * tw + gx, yb = y0 + th + 24 * sc;
            g.save(); g.globalAlpha *= k; g.beginPath(); g.moveTo(x + 4, yb - 8 * sc); g.lineTo(x + 4, yb + 18 * sc); g.lineTo(x + w - 4, yb + 18 * sc); g.lineTo(x + w - 4, yb - 8 * sc); g.lineWidth = 8 * sc + 2; g.strokeStyle = '#D14A44'; g.lineJoin = 'round'; g.stroke();
            if (up < 0.5) MKC.text(g, 'drawing ' + (p + 1), x + w / 2, yb + 62 * sc, { px: 48, weight: 900, color: '#B5483F', align: 'center' }); g.restore(); }
          if (up < 0.5) { const a = MKC.slideIn(t, T.two + 0.8, 0.4); if (a > 0) { g.save(); g.globalAlpha *= a * (1 - up * 2); MK.chip(g, '12 drawings a second', 960, 870, { px: 52, color: C.DARK }); g.restore(); } }
          if (up > 0) {   // the face at about 3x: a wipe crosses it, raw to inked, back, and inked again; beside it, the inked lines alone
            const S = 600, X = 270, Y = 330, z = 1.35, v = { zoom: z, fx: 0.55, fy: 0.55 };
            g.save(); g.globalAlpha *= up;
            const w1 = seg(t, T.inked + 0.1, T.inked + 0.6), w2 = seg(t, T.inked + 0.8, T.inked + 1.3), w3 = seg(t, T.inked + 1.5, T.inked + 2.0);
            const pos = w2 > 0 && w3 <= 0 ? 1 - w2 : (w3 > 0 ? w3 : w1);   // where the inked side reaches, 0..1 from the left
            MKC.still(g, 'c_ink_raw', X, Y, S, S, Object.assign({ frame: 'photo' }, v));
            g.save(); g.beginPath(); g.rect(X, Y, S * pos, S); g.clip(); MKC.still(g, 'c_ink_cel', X, Y, S, S, Object.assign({ frame: 'none' }, v)); g.restore();
            if (pos > 0.01 && pos < 0.99) { g.beginPath(); g.moveTo(X + S * pos, Y - 16); g.lineTo(X + S * pos, Y + S + 16); g.lineWidth = 8; g.strokeStyle = '#FFFFFF'; g.stroke(); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke(); }
            MK.chip(g, 'Raw', X + 80, Y + 50, { px: 48, color: '#5A6472' }); MK.chip(g, 'Inked', X + S - 100, Y + 50, { px: 48, color: C.PLUM });
            const li = seg(t, T.inked + 0.4, T.inked + 0.9);
            if (li > 0) { g.globalAlpha *= li; MKC.still(g, 'c_ink_lines', 1050, Y, S, S, Object.assign({ frame: 'photo' }, v)); MK.chip(g, 'The lines, inked again', 1050 + S / 2, Y + S + 60, { px: 48, color: C.PLUM }); }
            g.restore(); }
        } },
      { at: T.flat, name: 'Claude Code runs toon_shade.py; beside it a cream print of a face breaks into flat patches, its eye whites go blue; the try dropped; you wince', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 760, y: 520 },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          const patch = seg(t, T.broke - 0.3, T.broke + 1.0), blue = seg(t, T.blue + 0.1, T.blue + 0.7);
          // the print: cream frame, white paper, the face drawn on it (no frame of the try was kept)
          const P = [170, 110, 700, 760];
          g.save(); g.fillStyle = 'rgba(28,28,28,0.2)'; MKC.rr(g, P[0] - 2, P[1] + 2, P[2] + 28, P[3] + 28, 6); g.fill(); MKC.rr(g, P[0] - 14, P[1] - 14, P[2] + 28, P[3] + 28, 6); MKC.fs(g, '#F3E3C8', 4.6);
          g.fillStyle = '#FBF6EE'; g.fillRect(P[0], P[1], P[2], P[3]); g.beginPath(); g.rect(P[0], P[1], P[2], P[3]); g.lineWidth = 2.6; g.strokeStyle = C.INK; g.stroke(); g.restore();
          face(g, P[0] + P[2] / 2, P[1] + P[3] / 2 + 10, 1.12 + 0.03 * patch, { patch, blue });
          MK.chip(g, 'Flat shading, tried afterwards', P[0] + P[2] / 2, 960, { px: 48, color: '#5A6472' });
          const L = [{ who: 'shell', text: 'python tools/toon_shade.py' }];
          if (t > T.broke - 0.2) L.push({ who: 'out', text: 'faces: flat patches', lit: t < T.blue });
          if (t > T.blue - 0.1) L.push({ who: 'out', text: 'eye whites: blue', lit: t < T.look });
          if (t > T.blue + 0.5) L.push({ who: 'claude', text: 'Not used.' });
          MK.term(g, 990, 110, 850, 430, { title: 'Claude Code', px: 44, lines: L, cursor: true });
          STAGE.stamp(c, P[0] + P[2] / 2, 520, T.blue + 0.25, 'DROPPED', { size: 80, color: '#D14A44', rot: -0.12 });
          MKC.hero(c, { x: 1560, y: 1012, s: 0.56, face: -1, pose: t > T.broke + 0.3 ? 'hand_mouth' : 'stand', mood: t > T.broke + 0.3 ? 'wince' : 'keen', look: [1, -0.05], turn: 0.55 });
        } },
      { at: T.look, name: 'Stan\'s model sheet: the flat look has to be in the drawing the model is given; you point', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 800, y: 480 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          const R = [110, 110, 1210, 806];
          MKC.still(g, 'c_c01', R[0], R[1], R[2], R[3], { frame: 'photo', label: 'C01 · Stan · the model sheet', labelColor: C.PLUM, labelPx: 48 });
          g.save(); g.beginPath(); g.rect(R[0], R[1], R[2], R[3]); g.clip(); MKC.ring(g, R[0] + 0.85 * R[2], R[1] + 0.5 * R[3], 150, 370, seg(t, T.given - 0.6, T.given), { color: '#FFD04A', lw: 12 }); g.restore();
          MKC.hero(c, { x: 1660, y: 1020, s: 0.62, face: -1, pose: t > T.given - 0.5 ? 'point' : 'stand', mood: 'keen', look: [1, -0.25], turn: 0.4 });
        } },
      { at: T.faults, name: 'the first fault, enlarged before and after: Stan cheers with the others, then types (take 4, fixed in code)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT2); faultPair(c, T.faults, T.script + 0.1, { title: 'Stan cheers with the others', a: 'c_k04a', b: 'c_k04b', view: { zoom: 2.2, fx: 0.25, fy: 0.56 }, ring: [0.58, 0.56, 0.28, 0.42], tag: FREE }); } },
      { at: T.twice, name: 'take 3, enlarged before and after: Karen twice, then the Stan-Gary mix, both redrawn (paid)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT); const t = c.t;
          if (t < T.gary - 0.05) faultPair(c, T.twice, T.twice + 0.95, { title: 'Karen, drawn twice', a: 'c_k03a', b: 'c_k03b', view: { zoom: 2.3, fx: 0.57, fy: 0.52 }, tag: PAID,
            ringsAt: null });
          else faultPair(c, T.gary - 0.05, T.gary + 0.6, { title: 'Stan mixed with Gary', a: 'c_k03a', b: 'c_k03b', view: { zoom: 2.5, fx: 0.18, fy: 0.76 }, ring: [0.47, 0.5, 0.36, 0.42], tag: PAID });
          if (t < T.gary - 0.05) { const g = c.g, w = 820, h = 461, x0 = (1920 - 2 * w - 90) / 2, y = 240, o = { zoom: 2.3, fx: 0.57, fy: 0.52 };
            [[0.49, 0.45], [0.64, 0.6]].forEach(([u, v], i) => { const p = MKC.at('c_k03a', x0, y, w, h, o, u, v); MKC.ring(g, p[0], p[1], 90, 150, seg(t, T.twice + 0.25 + i * 0.25, T.twice + 0.65 + i * 0.25), { color: '#FF6B5A', lw: 12 }); }); } } },
      { at: T.countdown, name: 'two faults in one frame, before and after side by side: the SOUL INTAKE counter counting up then rolling down; "Stanni" then "Stan" (both fixed in code)', in: { type: 'cut' },
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t, w = 700, h = 315, xa = 190, xb = 1030;
          const row = (y, title, t0, tA, A, B, v, o) => {
            const ti = MKC.slideIn(t, t0, 0.35); if (ti <= 0) return;
            g.save(); g.globalAlpha *= ti; MK.chip(g, title, 960, y - 52, { px: 52, color: '#B5483F' });
            MKC.still(g, typeof A === 'function' ? A(t) : A, xa, y, w, h, Object.assign({ frame: 'photo' }, v)); MK.chip(g, 'Before', xa + 100, y + 44, { px: 44, color: '#B5483F' });
            const k = seg(t, tA, tA + 0.35);
            if (k > 0) { g.save(); g.globalAlpha *= Math.min(1, k * 2); MKC.still(g, typeof B === 'function' ? B(t) : B, xb, y, w, h, Object.assign({ frame: 'photo' }, v)); MK.chip(g, 'After', xb + 90, y + 44, { px: 44, color: '#2F8F4E' }); g.restore(); }
            MKC.arrow(g, xa + w + 30, y + h / 2, xb - 30, y + h / 2, seg(t, tA - 0.2, tA + 0.2), { color: '#FFD04A', bend: 0, head: 26 });
            if (o && o.arrows) { MKC.arrow(g, xa + w - 50, y + h - 40, xa + w - 50, y + 50, seg(t, t0 + 0.3, t0 + 0.9), { color: '#FF6B5A', bend: 0 });
              if (k > 0) MKC.arrow(g, xb + w - 50, y + 50, xb + w - 50, y + h - 40, seg(t, tA + 0.2, tA + 0.8), { color: '#6BD08A', bend: 0 }); }
            if (o && o.ring) { const [u, vv, rx, ry] = o.ring; [[xa, '#FF6B5A', seg(t, t0 + 0.25, t0 + 0.75)], [xb, '#6BD08A', seg(t, tA + 0.25, tA + 0.6)]].forEach(([x, col, kk]) => { if (x === xb && k <= 0) return;
              g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MKC.ring(g, x + u * w, y + vv * h, rx * w, ry * h, kk, { color: col, lw: 12 }); g.restore(); }); }
            g.restore(); };
          row(150, 'A countdown counting up', T.countdown, T.countdown + 0.75, q => step('c_cnta', 7, q, T.countdown + 0.1, 0.17), q => step('c_cntb', 7, q, T.countdown + 0.75, 0.17), {}, { arrows: true });
          row(600, 'Stan\'s name typed wrong', T.name, T.name + 0.95, 'c_k11a', 'c_k11b', { zoom: 3, fx: 0.44, fy: 0.515 }, { ring: [0.54, 0.5, 0.2, 0.2] });
          const tg = seg(t, T.name + 1.2, T.name + 1.5); if (tg > 0) { g.save(); g.globalAlpha *= tg; MK.chip(g, FREE, 960, 985, { px: 48, color: '#2F8F4E' }); g.restore(); }
        } },
      { at: T.karen, name: 'Karen at the doorway, drawing by drawing: dissolving in the take, whole after the fix (take 8, fixed in code)', in: { type: 'cut' },
        draw(c) { MKC.bg(c, MINT2); const t = c.t;
          const loop = (key, t0) => q => key + (1 + (Math.max(0, Math.floor((q - t0) / 0.25)) % 4));   // drawings 680, 682, 684, 686, over and over
          faultPair(c, T.karen, T.karen + 0.9, { title: 'Karen dissolving as she goes', a: loop('c_k08r', T.karen + 0.1), b: loop('c_k08f', T.karen + 0.9), w: 440, h: 563, y: 220, ring: [0.48, 0.62, 0.3, 0.36], tag: FREE }); } },
      { at: T.checked, name: 'take 8 checked cut by cut: against the sheets, every line by Whisper, and what the first check missed', in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 500 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          MKC.still(g, 'c_k08b', 110, 120, 780, 439, { frame: 'photo', label: 'take 8 · cut by cut', labelPx: 48 });
          for (let i = 0; i < 6; i++) { const k = seg(t, T.checked + 0.6 + i * 0.3, T.checked + 0.8 + i * 0.3), x = 170 + i * 120, y = 700;
            MKC.rr(g, x - 46, y - 40, 92, 80, 14); MKC.fs(g, k > 0.5 ? '#5BAE6A' : '#FFFDF8', 4); MKC.text(g, String(i + 1), x, y + 2, { px: 48, weight: 900, color: k > 0.5 ? '#FFFFFF' : C.DARK, align: 'center' }); }
          const s1 = MKC.slideIn(t, T.sheet - 0.2, 0.4);
          if (s1 > 0) { MKC.still(g, 'c_c05', 110, 800 + (1 - s1) * 60, 370, 200, { frame: 'photo', alpha: s1 }); MKC.still(g, 'c_c01', 520, 800 + (1 - s1) * 60, 370, 200, { frame: 'photo', alpha: s1 }); }
          // the rows are there, dimmed, from the start; each lights on its word
          const dimC = '#B4BAC2';
          MKC.page(g, 990, 110, 840, 860, { title: 'Take 8 · second check', titleColor: C.PLUM, rowGap: 18, rows: [
            { t: 'every character against its sheet', done: seg(t, T.sheet + 0.2, T.sheet + 0.5), color: t < T.sheet - 0.1 ? dimC : null },
            { t: 'Whisper: the eight lines, as logged', done: seg(t, T.whisper + 0.2, T.whisper + 0.5), color: t < T.whisper - 0.3 ? dimC : null },
            { t: 'Missed by the first check:', kind: 'h', gap: 6, color: t < T.whisper + 0.5 ? dimC : null },
            { t: 'a pink heel over a chair back, a shoe with no leg, 0.25 s', lit: seg(t, T.whisper + 0.7, T.whisper + 1.0), color: t < T.whisper + 0.5 ? dimC : null }] });
        } },
      { at: T.only, name: 'the paid redraws of take 3\'s wides (on the monitor, picture only) and the ledger, after the author\'s go', in: { type: 'cut' },
        clips: [{ name: 'c_magi1', rect: [110, 240, 980, 551], srcIn: 0.0, to: 2.5, audio: false }, { name: 'c_magi2', rect: [110, 240, 980, 551], srcIn: 0.0, from: 2.5, audio: false }],
        draw(c) {
          MKC.bg(c, MINT2); const g = c.g, t = c.t;
          MKC.clip(c, { bezel: 'monitor', label: 'take 3 · the wides, redrawn', labelPx: 48 });
          MKC.page(g, 1180, 90, 660, 520, { title: 'Paid, after the go', titleColor: '#B07A2A', rows: [] });
          [['take 2 redraws', '45', T.pay], ['take 3 wides', '31.5', T.pay + 0.4]].forEach(([lab, n, t0], i) => { const y = 260 + i * 170, k = seg(t, t0, t0 + 0.3);
            MKC.text(g, lab, 1220, y, { px: 48, weight: 800, color: k > 0.5 ? '#2D3340' : '#9AA0AA' });
            g.save(); g.globalAlpha *= 0.35 + 0.65 * k; MKC.text(g, n, 1800, y - 4, { px: 72, weight: 900, color: C.INK, align: 'right' }); MKC.text(g, 'credits', 1800, y + 58, { px: 48, weight: 800, color: '#8A6F7E', align: 'right' }); g.restore(); });
          const a = MKC.slideIn(t, T.go - 0.15, 0.4);
          if (a > 0) { g.save(); g.globalAlpha *= Math.min(1, a * 2); MK.term(g, 1180, 680 + (1 - a) * 50, 660, 250, { title: 'Claude Code', px: 48, lines: [{ who: 'author', text: 'Redraw both\nwides: 31.5' }] }); g.restore(); }
        } },
      { at: T.copy, name: 'every before / after pair shrinks into a grid; Copy this', push: { from: 1.0, to: 1.02, x: 960, y: 400 },
        draw(c) {
          MKC.bg(c, MINT); const g = c.g, t = c.t;
          ['k04', 'k03', 'cnt', 'k11', 'k08', 'k10'].forEach((key, i) => { const [a, b] = PAIRS[key]; const k = MKC.slideIn(t, T.copy + i * 0.12, 0.45); if (k <= 0) return;
            const cx = 380 + (i % 3) * 580, cy = 200 + Math.floor(i / 3) * 300 + (1 - k) * 60, w = 240, h = 135;
            g.save(); g.globalAlpha *= Math.min(1, k * 2);
            MKC.still(g, a, cx - w - 10, cy - h / 2, w, h, { frame: 'photo' }); MKC.still(g, b, cx + 10, cy - h / 2, w, h, { frame: 'photo' });
            MKC.icon(g, 'cross', cx - w - 10 + 30, cy - h / 2 + 30, 0.7); MKC.icon(g, 'check', cx + 10 + 30, cy - h / 2 + 30, 0.7);
            MK.chip(g, key === 'k03' ? 'Paid' : 'Free', cx, cy + h / 2 + 46, { px: 48, color: key === 'k03' ? '#B07A2A' : '#2F8F4E' }); g.restore(); });
          MK.copyCard(c, 'Free first. Pay only for what free can\'t do.', T.copy, T.next);
        } },
    ],
  });
})();
