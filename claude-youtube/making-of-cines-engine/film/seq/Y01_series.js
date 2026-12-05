/* Y01 · A NARRATED STORY SERIES ("Osita also makes a narrated" to "check every old drawing still matches."; design/SCRIPT_C25.md)
   How the narrated cartoon series the author calls Beyond the Ordinary is made. Outside the building of chapter 3 the Claude
   YouTube door lights and opens, and the camera goes in; the series' name as its title; the four videos land in a row, one
   frame of each drawn by its own engine, with its length. A recording drops into a Claude Code window and opens as the first
   video's whole take (its waveform: never heard here, and nothing says whose voice it is); a padlock closes on it, a clock
   rides it. Whisper's command; four seconds of it open, and its words come out on their own ticks. The real code pins a shot
   to "Monday" and a sound to "walks"; the take is cut, and the shot and the sound slide with their words. The references stay
   behind the frosted card ("12 stills · 1 animatic"); a style frame drawn in code; "later" (chapter 27 shows how). The
   engine's first line names the three short films it came from; four copies, 346 lines each, two lines differ (title,
   length). Four kit cabinets, each copied from the last, taller, their counts rising. The first style frame drawn by the
   first video's kit and by the fourth's, laid over each other: the difference is black, 0 pixels changed (measured by
   tools/media/h.sh). The commits of each video on one ruler of hours: the first's run sixteen hours (its last is the next
   morning's), the others under two and a half. Pull back from that series' frame on the laptop to this explainer's studio
   and its hero, the same kit. The handbook opens on the YouTube page; its rows tick, a style frame gets its tick from the
   author's chair, then the packing list. Copy this: the four cabinets.
   The author is never drawn (the tick lands on their chair); the hero ("you") watches, points, reacts. No reference still
   of Seven Days of No is shown (they carry Google generative-AI credentials); the recording is a waveform only. Cuts inside
   the chapter (the orange wipe only into its card). Facts: research/08_youtube_series.md and origin/main, read again. */
(function () {
  'use strict';
  const START = FILM.W('Osita also makes a narrated');
  const { W, Wend } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const C = MKH.C, text = MKH.text, rr = MKH.rr, fs = MKH.fs, line = MKH.line, slideIn = MKH.slideIn;
  MK.add({
    h_7d_war: 'out/media/h/h_7d_war.jpg', h_7d_war_full: 'out/media/h/h_7d_war_full.jpg', h_fb_promoted: 'out/media/h/h_fb_promoted.jpg',
    h_yc_offline: 'out/media/h/h_yc_offline.jpg', h_it_tracking: 'out/media/h/h_it_tracking.jpg', h_7d_monday: 'out/media/h/h_7d_monday.jpg',
    h_wf_7d_full: 'out/media/h/h_wf_7d_full.png', h_wf_7d_monday: 'out/media/h/h_wf_7d_monday.png',
    h_sf1_kit1: 'out/media/h/h_sf1_kit1.png', h_sf1_kit4: 'out/media/h/h_sf1_kit4.png', h_sf2_living: 'out/media/h/h_sf2_living.jpg', h_sf3_street: 'out/media/h/h_sf3_street.jpg',
    h_it_thumb_a: 'out/media/h/h_it_thumb_a.jpg', h_it_thumb_b: 'out/media/h/h_it_thumb_b.jpg', h_it_thumb_c: 'out/media/h/h_it_thumb_c.jpg',
  });

  const T = {
    a: START, also: W('also makes'), calls: W('calls it'), beyond: W('Beyond the Ordinary'),
    four: W('Four videos so far'), t7d: W('Seven Days of No'), tfb: W('first born in an'), tyc: W('youve changed'), tit: W('I told one person'),
    each: W('Each starts from'), recording: W('narration recording'), sends: W('Osita sends'), real: W('a real voice'), notgen: W('not a generated'),
    final: W('It is final'), sets: W('sets every timing'),
    whisper: W('Whisper a free'), runs: W('runs locally'), gives: W('gives every word'), its: W('its time'),
    every: W('Every shot and every sound'), sound: W('every sound'), pinned: W('pinned to a word'), so: W('so a recut'), itself: W('times itself'),
    look: W('The look was rebuilt'), code: W('in code from'), refs: W('references Osita sent'), back: W('come back to how'),
    engine: W('The engine came from'), short: W('short films'), between: W('Between videos'), title: W('title and length'), length: W('length changed'),
    copies: W('Each video copies'), last: W('the last ones kits'), adds: W('adds to them'),
    old: W('Old drawings must'), render: W('render the same'), pixel: W('pixel for pixel'),
    first: W('The first videos commits'), sixteen: W('sixteen hours'), later: W('Each later one'), under: W('under two and a half'),
    this: W('This explainer runs'), series: W('that series engine'), kits: W('kits copied'),
    make: W('To make your own'), record: W('record the narration'), time: W('time every word'),
    build: W('Build the look'), kit: W('as a kit'), check: W('check a style frame'), before: W('before going on'),
    pin: W('Pin every shot'), word: W('to a word', { after: W('Pin every shot') }),
    copy: W('Copy this'), copyKit: W('copy the kit'), add: W('add to it'), checkOld: W('check every old drawing'), matches: W('still matches'),
  };
  T.end = FILM.W('The last of the six studios', { after: START });
  T.lastWord = Wend('still matches');

  const WARM = '#F4C98E', LAV = '#D9C6E8', MINT = '#BFD9D6', DARK = '#262A31', SLATE = '#2E323A', SAND = '#EADCC8';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.42, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));

  // ---------------------------------------------------------------- the four videos (README.md of each; research/08 §1.2)
  const VIDS = [
    { img: 'h_7d_war', name: ['Seven Days', 'of No'], len: '3:45', t: () => T.t7d, short: 'Seven Days of No' },
    { img: 'h_fb_promoted', name: ['Firstborn in an', 'African Home'], len: '6:50', t: () => T.tfb, short: 'Firstborn' },
    { img: 'h_yc_offline', name: ["You've Changed"], len: '4:39', t: () => T.tyc, short: "You've Changed" },
    { img: 'h_it_tracking', name: ['I Told', 'One Person'], len: '3:35', t: () => T.tit, short: 'I Told One Person' },
  ];
  // ---------------------------------------------------------------- the first video's words around "Monday" (its audio/vo/words.json,
  // seconds in the recording) and the window its waveform picture covers (tools/media/h.sh: 24.0 s for 3.6 s)
  const WIN = [24.0, 27.6];
  const WORDS = [['Monday', 24.28, 'B'], ['five', 25.0, 'A'], ['thirty', 25.38, 'A'], ['Your', 26.32, 'B'], ['boss', 26.46, 'A'], ['walks', 26.72, 'B'], ['over', 26.98, 'A']];
  const CUT = [24.95, 26.30];          // the re-cut: "five-thirty" taken out
  const NUDGE = { five: -18, thirty: 18, Your: -24, walks: 24 };   // close neighbours' labels lean apart (their ticks stay on their words)
  // the waveform's place in the recording shots
  const WX = 160, WW = 1440, WY = 520, WH = 180;
  const wx = s => WX + (s - WIN[0]) / (WIN[1] - WIN[0]) * WW;

  // ---------------------------------------------------------------- the engine: I Told One Person's film/engine.js, line lengths
  // (346 lines; lines 1 and 8 are the only ones that differ between the four videos' copies: the title comment and TOTAL)
  const ENGINE = [180,125,124,127,126,20,15,102,155,0,75,57,44,35,25,49,272,75,6,3,16,141,125,146,137,45,4,55,70,104,142,23,105,65,107,3,26,77,106,205,27,3,119,51,52,171,212,82,195,137,101,108,0,103,127,121,70,44,23,119,41,111,14,57,52,110,84,5,16,3,220,43,87,136,43,3,126,125,25,75,167,38,3,29,132,54,75,56,125,87,119,118,150,76,117,154,0,106,128,122,40,75,34,96,72,47,224,86,74,4,135,24,27,50,69,100,36,3,126,143,122,133,47,104,42,97,148,216,122,4,105,120,34,78,93,106,84,4,181,52,239,121,36,132,102,95,204,4,48,128,50,276,68,154,40,88,70,170,82,76,180,101,96,0,82,138,29,128,70,60,4,130,28,85,126,99,160,122,19,50,128,153,19,5,67,99,83,61,4,160,209,90,0,84,136,126,31,37,37,13,133,79,102,130,89,7,5,63,3,54,0,117,29,71,91,92,133,79,3,36,43,187,51,124,102,15,47,115,119,122,23,129,124,132,86,6,142,78,83,225,128,58,68,56,60,70,11,13,3,33,0,129,33,129,92,37,152,133,56,103,26,3,29,120,96,0,81,138,88,200,31,40,34,51,29,87,54,83,29,46,159,165,163,145,27,62,57,162,77,103,37,142,101,123,216,244,34,160,158,133,34,18,3,0,21,37,35,93,124,10,22,70,106,53,38,295,13,4,0,124,19,0,116,133,132,31,38,63,145,122,97,29,4,120,31,35,148,281,4,96,156,0,92,204,75,11];

  // ---------------------------------------------------------------- the kits (research/08 §3.5: EXPR, POSES, set functions)
  const KIT = [[15, 18, 29], [23, 31, 56], [28, 42, 89], [32, 45, 108]];
  const KIT_H = KIT.map(k => { const n = k[0] + k[1] + k[2]; return 330 + (n - 62) / (185 - 62) * 300; });   // taller as the kit grows

  // ---------------------------------------------------------------- the commits (git log origin/main -- each folder, UTC): hours
  // from each folder's first commit. The first video's last is the next morning's "what it taught" commit.
  const COMMITS = [
    [0, 0.05, 0.183, 0.317, 0.583, 0.6, 0.717, 0.85, 0.85, 0.883, 1.05, 1.05, 1.117, 1.117, 1.217, 1.233, 1.267, 1.35, 1.383, 1.583, 1.6, 1.617, 1.7, 1.833, 1.933, 1.933, 1.95, 2.033, 2.083, 2.133, 2.167, 2.283, 2.417, 16.283],
    [0, 0.683, 0.7, 0.733, 0.733, 0.85, 0.85, 1.0, 1.1, 1.2, 1.217, 1.333, 1.383, 1.483, 1.483, 1.533, 1.567, 1.567, 1.567, 1.6, 1.65, 1.733, 1.867, 2.133, 2.15, 2.217, 2.233, 2.233, 2.417, 2.483],
    [0, 0.167, 0.5, 0.5, 0.75, 0.9, 0.917, 0.95, 0.967, 1.033, 1.15, 1.283, 1.317, 1.333, 1.35, 1.5, 1.833, 1.983, 2.033, 2.1, 2.1, 2.25],
    [0, 0.183, 0.733, 0.983, 1.017, 1.083, 1.1, 1.117, 1.2, 1.283, 1.533, 1.567, 1.617, 1.617, 1.733, 1.8, 1.817, 1.867, 2.117, 2.233, 2.3, 2.3, 2.433],
  ];
  const SPANS = ['16 h 17 min', '2 h 29 min', '2 h 15 min', '2 h 26 min'];

  // ---- shot 1: the building of chapter 3 (the same place and size); door 2 is Claude YouTube
  const BS = 0.88, BX = 70, BY = 1040, G = MKA.buildingGeom(BX, BY, BS), D2 = G.doors[2];
  const OPEN_Z = 1.36, OPEN_X = 756, OPEN_Y = 702;   // F01's framing of the same building: all six signs inside the margins
  const inside = (g, d) => {   // inside the Claude YouTube door: a warm glow, the colour of the title card that follows
    g.fillStyle = WARM; g.fillRect(d.x, d.y, d.w, d.h);
    const gr = g.createRadialGradient(d.cx, d.y + d.h * 0.45, 4, d.cx, d.y + d.h * 0.45, d.w * 0.8); gr.addColorStop(0, 'rgba(255,248,230,0.9)'); gr.addColorStop(1, 'rgba(255,248,230,0)'); g.fillStyle = gr; g.fillRect(d.x, d.y, d.w, d.h);
  };

  // ---- the recording shots (C25_03 to C25_06): the terminal, the waveform card, the hero
  const TERM = [110, 60, 1180, 310];
  function waveCard(g, x, y, w, h, o) {
    o = o || {}; rr(g, x + 10, y + 12, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, x, y, w, h, 18); fs(g, o.fill || C.PAPER, 4.6);
  }
  // the ruler under the whole take: 0:00 to 3:42 (voice_2.mp3 is 222.6 s)
  function ruler(g, x, y, w, a) {
    if (a <= 0) return; g.save(); g.globalAlpha *= a; line(g, x, y, x + w, y, 4, C.INK);
    for (let s = 0; s <= 222.6; s += 30) { const px = x + w * s / 222.6; line(g, px, y, px, y + 16, 4, C.INK); }
    text(g, '0:00', x, y + 52, { px: 48, weight: 800, align: 'left', color: '#3D424C' }); text(g, '3:42', x + w, y + 52, { px: 48, weight: 800, align: 'right', color: '#3D424C' });
    g.restore();
  }
  // the zoomed four seconds: the waveform picture, the cut (CUT) taken out and the rest slid left by slide 0..1, the piece falling
  function zoomWave(g, t, o) {
    const im = MK.img.h_wf_7d_monday; if (!im) return; const cutK = o.cut || 0, slide = o.slide || 0;
    const tint = FILM.cache('y01_wave|' + C.TEAL_D, (cg, cv) => { cg.drawImage(im, 0, 0, cv.width, cv.height); cg.globalCompositeOperation = 'source-in'; cg.fillStyle = C.TEAL_D; cg.fillRect(0, 0, cv.width, cv.height); }, im.width, im.height);
    const ax = wx(CUT[0]), bx = wx(CUT[1]), dx = (bx - ax) * slide, y0 = WY, h = WH;
    const part = (u0, u1, ox, oy, a) => {   // the picture between u0 and u1 (fractions of the window), drawn offset
      if (a <= 0) return; g.save(); g.globalAlpha *= a; const sx = im.width * u0, sw = im.width * (u1 - u0);
      g.drawImage(tint, sx, 0, sw, im.height, WX + WW * u0 + ox, y0 + oy, WW * (u1 - u0), h); g.restore();
    };
    const ua = (CUT[0] - WIN[0]) / (WIN[1] - WIN[0]), ub = (CUT[1] - WIN[0]) / (WIN[1] - WIN[0]);
    if (cutK <= 0) { part(0, 1, 0, 0, 1); return; }
    part(0, ua, 0, 0, 1);
    const fall = seg(t, o.fallAt, o.fallAt + 0.5, 'inCubic');
    part(ua, ub, 0, fall * 360, 1 - fall);
    part(ub, 1, -dx, 0, 1);
    if (cutK > 0 && fall < 1) { g.save(); g.globalAlpha *= (1 - fall) * clamp(cutK * 3, 0, 1); g.setLineDash([12, 10]); for (const x of [ax, bx]) line(g, x, y0 - 24, x, y0 + h + 24, 5, C.RED); g.restore(); }
  }
  // the word tags and what hangs from them, slid with their words (u: the slide 0..1), falling with the cut piece
  function wordTags(g, t, o) {
    const ax = wx(CUT[0]), bx = wx(CUT[1]), dx = (bx - ax) * (o.slide || 0), fall = o.fallAt != null ? seg(t, o.fallAt, o.fallAt + 0.5, 'inCubic') : 0;
    WORDS.forEach(([w, s, row], i) => {
      const at = o.at0 + i * o.gap; if (t < at) return;
      const inCut = s >= CUT[0] && s < CUT[1], x = wx(s) - (s >= CUT[1] ? dx : 0), up = row === 'A';
      const k = seg(t, at, at + 0.35, 'outBack'), y = up ? WY - 92 : WY + WH + 92, yy = y + (1 - k) * (up ? 40 : -40);
      g.save(); g.globalAlpha *= clamp(k * 2, 0, 1) * (inCut ? 1 - fall : 1); if (inCut) g.translate(0, fall * 360);
      const lit = (w === 'Monday' || w === 'walks') && o.lit;
      MKH.tag(g, w, x + (NUDGE[w] || 0), yy, { tickX: x, tickY: up ? WY + 6 : WY + WH - 6, fill: lit ? '#FFE3B8' : C.PAPER, tickColor: lit ? C.ORANGE : C.INK });
      g.restore();
    });
    return { dx };
  }

  // ---- the kit cabinets: four in a row on floorY (s scales them), the frame of each video above its cabinet
  function cabinets(g, t, o) {
    const s = o.s || 1, pitch = o.pitch || 420, x0 = o.x0 || 150, w = 330 * s, fy = o.floorY;
    for (let i = 0; i < 4; i++) {
      const st = o.state(i); if (!st) continue;
      const x = lerp(x0 + (i - 1) * pitch, x0 + i * pitch, st.move == null ? 1 : st.move), h = lerp(i ? KIT_H[i - 1] : KIT_H[0], KIT_H[i], st.grow == null ? 1 : st.grow) * s;
      const n = KIT[i].map((v, j) => lerp(i ? KIT[i - 1][j] : v, v, st.count == null ? 1 : st.count));
      g.save(); g.globalAlpha *= st.a == null ? 1 : st.a;
      const cb = MKH.cabinet(g, x, fy, w, h, { n, glow: st.glow || 0, pull: st.pull, px: 64 * Math.max(0.85, s) });
      const pw = 220 * s, ph = pw * 9 / 16, py = cb.top - 30 * s - ph, pd = st.frame == null ? 1 : st.frame;
      if (pd > 0) MKH.print(g, VIDS[i].img, x + w / 2 - pw / 2, py - (1 - pd) * 80, pw, ph, { b: 10 * s, a: clamp(pd * 2, 0, 1) });
      if (st.tick > 0) { g.save(); g.globalAlpha *= clamp(st.tick * 3, 0, 1); MK.tickMark(g, x + w / 2 + pw / 2 - 6, py + 10, 34 * (0.7 + 0.3 * st.tick)); g.restore(); }
      g.restore();
    }
  }

  FILM.seq({
    id: 'Y01', title: 'A narrated story series', chapter: 'A narrated story series', from: T.a, bg: WARM,
    sound(S) {
      S.cue('door', T.a + 1.0, { x: D2.cx }); S.cue('card_land_1', T.beyond + 0.05, { x: 960 });
      S.cue('thud', T.sends + 0.2, { x: 640 }); S.cue('lock', T.final + 0.35, { x: 200 }); S.cue('clock_tick', T.sets + 0.05, { x: 600 });
      S.cue('typing', T.whisper + 0.35, { x: 640 }); S.cue('paper_tear', T.so + 0.35, { x: 800 });
      S.cue('drawer_open', T.copies + 0.2, { x: 800 }); S.cue('drawer_close', T.adds + 0.3, { x: 1500 });
      S.cue('ding', T.pixel + 0.25, { x: 960 });
      S.cue('whoosh', T.this + 0.1, { x: 960 }); S.cue('page_flip', T.make + 0.3, { x: 800 }); S.cue('silent_click', T.before + 0.1, { x: 1700 });
      S.cue('thud', T.copy + 0.3, { x: 700 });
    },
    shots: [
      // ---------------------------------------------------------------- C25_01 the Claude YouTube door
      { at: T.a, name: 'outside the building: the Claude YouTube door lights and opens on a warm glow; the camera goes in', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t;
          const zu = seg(t, T.calls - 0.5, T.beyond, 'inCubic'), cu = seg(t, T.calls - 0.5, T.beyond - 0.25, 'inOutCubic');
          c.camera({ x: lerp(OPEN_X, D2.cx, cu), y: lerp(OPEN_Y, D2.y + D2.h * 0.5, cu), zoom: OPEN_Z * Math.pow(16 / OPEN_Z, zu) + 0.02 * seg(t, T.a, T.calls), free: true });
          MKA.sky(g);
          const op = seg(t, T.a + 0.9, T.a + 1.5, 'outCubic');
          MKA.building(g, BX, BY, BS, { open: { 2: op }, lit: t > T.a + 0.45 ? 2 : null, inside: { 2: inside },
            window: (gg, r) => { const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k); MK.room(c); gg.restore(); } });
          // you, on the pavement: looking up at the door as it lights
          const lit = t > T.a + 0.45;
          c.fig('hero', { x: 768, y: BY + 14, s: 0.27, face: -1, pose: lit && t > T.also + 0.3 ? 'point' : 'stand', expr: lit ? 'happy' : 'neutral', look: [1, -0.5], turn: 0.3, blinks: [T.a + 1.6] });
          c.reset(); STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'A narrated story series');
        } },
      // ---------------------------------------------------------------- C25_01/02 the series' name; the four videos land
      { at: T.beyond - 0.06, name: 'the series\' name, Beyond the Ordinary; the four videos land in a row as each is named (a frame of each from its own engine, its length)', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WARM);
          // the name: lands big, then rises to make room for the row
          const up = seg(t, T.four - 0.2, T.four + 0.4, 'inOutCubic'), p = FILM.pop(t, T.beyond, 0.4);
          g.save(); g.globalAlpha *= p.a; g.translate(960, lerp(470, 150, up)); g.scale(p.sx * lerp(1.25, 1, up), p.sy * lerp(1.25, 1, up));
          MK.bigText(g, 'BEYOND THE ORDINARY', 0, 34, { px: 96, color: '#FFFFFF' }); g.restore();
          const FW = 392, FH = 221, GAP = 40,   // (the row stays 60 px inside the frame under the 1.03 push)
          X0 = (1920 - (4 * FW + 3 * GAP)) / 2, FY = 330;
          let cur = -1;
          VIDS.forEach((v, i) => {
            const t0 = v.t() - 0.1; if (t < t0) return; cur = i;
            const k = seg(t, t0, t0 + 0.4, 'outBack'), x = X0 + i * (FW + GAP);
            g.save(); g.globalAlpha *= clamp(k * 2.5, 0, 1); g.translate(0, (1 - k) * -70);
            MKH.print(g, v.img, x, FY, FW, FH, { zoom: 1 + 0.03 * seg(t, t0, T.each) });
            MKH.badge(g, v.len, x + FW - 10, FY + FH - 10);
            v.name.forEach((ln, j) => text(g, ln, x + FW / 2, FY + FH + 62 + j * 58, { px: 48, weight: 900, align: 'center', color: '#FFFFFF', outline: 9 }));
            g.restore();
          });
          // you, below the row: following each as it lands
          const lx = cur < 0 ? 0 : [-0.9, -0.35, 0.35, 0.9][cur];
          hero(c, { x: 960, y: 1046, s: 0.4, face: lx < 0 ? -1 : 1, look: [Math.abs(lx) + 0.2, -0.75], turn: 0.25, expr: cur >= 0 ? 'happy' : 'neutral', blinks: [T.four + 0.4, T.tyc + 0.5] });
        } },
      // ---------------------------------------------------------------- C25_03/04 the recording: dropped in, opened, locked, the clock
      { at: T.each, name: 'a recording drops into the Claude Code window and opens as the first video\'s whole take (a waveform only); a padlock closes; a clock rides it', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          // the window: the file lands in it, then Claude reads it
          MKD.term(g, TERM[0], TERM[1], TERM[2], TERM[3], { t, px: 46, rows: [{ who: 'claude', text: 'a recording: 222.6 s, 24 kHz mono', at: T.sends + 0.7, cps: 40 }] });
          const drop = seg(t, T.sends - 0.5, T.sends + 0.2, 'outBack'), fileGone = seg(t, T.real - 0.1, T.real + 0.3);
          if (drop > 0 && fileGone < 1) { g.save(); g.globalAlpha *= 1 - fileGone; MKH.audioFile(g, lerp(1500, 1010, drop), lerp(-120, 260, drop), 0.9 * (1 - 0.3 * fileGone), { rot: lerp(0.4, 0.05, drop) }); g.restore(); }
          MK.cursorTap(g, 1010 + 40, 260 + 60, t, T.sends + 0.15, { lead: 0.7, hold: 0.6, dx: 420, dy: -300 });
          // the whole take opens out of it, the full width of the card
          const open = seg(t, T.real - 0.2, T.real + 0.4, 'outCubic');
          if (open > 0) {
            g.save(); g.globalAlpha *= clamp(open * 2, 0, 1);
            const cx = 880, w = lerp(200, WW + 80, open), x = cx - w / 2;
            waveCard(g, x, WY - 40, w, WH + 80, { fill: t > T.final + 0.4 ? '#FFF6E0' : C.PAPER });
            g.save(); g.beginPath(); g.rect(x + 20, WY - 30, w - 40, WH + 60); g.clip(); MKD.wave(g, 'h_wf_7d_full', WX, WY, WW, WH, { color: C.TEAL_D, reveal: open }); g.restore();
            g.restore();
          }
          ruler(g, WX, WY + WH + 60, WW, seg(t, T.real + 0.3, T.real + 0.6));
          // (no provenance chip under the take: the voice says it, and the author's videos carry no such tags)
          // final: a padlock closes on it; every timing: a clock rides along it
          if (t > T.final) { const k = seg(t, T.final, T.final + 0.35, 'outBack'); g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); MK.padlock(g, WX - 20, WY - 46, 0.62, seg(t, T.final + 0.15, T.final + 0.45, 'outCubic')); g.restore(); }
          if (t > T.sets - 0.1) {
            const u = seg(t, T.sets - 0.1, T.whisper - 0.15, 'inOutSine'), px = WX + WW * u;
            line(g, px, WY - 30, px, WY + WH + 30, 6, C.RED); MKH.clock(g, px, WY - 78, 44, u * Math.PI * 2 * 3.7);
          }
          hero(c, { x: 1778, y: 1046, s: 0.42, face: -1, look: t < T.real ? [1, -0.6] : [1, -0.1], turn: 0.4, pose: t > T.final + 0.4 && t < T.sets + 1.2 ? 'point' : 'stand', expr: t > T.real ? 'happy' : 'neutral', blinks: [T.each + 1.1, T.final - 0.3] });
        } },
      // ---------------------------------------------------------------- C25_05 Whisper: four seconds open, the words on their ticks
      { at: T.whisper, name: 'Whisper\'s command; four seconds of the take open across the card; its words come out on their own ticks', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          MKD.term(g, TERM[0], TERM[1], TERM[2], TERM[3], { t, px: 46, rows: [
            { who: 'claude', text: 'a recording: 222.6 s, 24 kHz mono' },
            { who: 'shell', text: 'python3 tools/whisper_words.py', at: T.whisper + 0.3, cps: 30, lit: true },
            { out: '554 words → words.json', at: T.gives + 0.2 }] });
          waveCard(g, WX - 40, WY - 40, WW + 80, WH + 80);
          // the window over the whole take, then it opens to fill the card
          const z = seg(t, T.runs - 0.3, T.runs + 0.5, 'inOutCubic'), a0 = 24.0 / 222.6, a1 = 27.6 / 222.6;
          if (z < 1) { g.save(); g.globalAlpha *= 1 - z; MKD.wave(g, 'h_wf_7d_full', WX, WY, WW, WH, { color: C.TEAL_D, window: [a0, a1] }); g.restore(); }
          if (z > 0) { const x = lerp(WX + WW * a0, WX, z), w = lerp(WW * (a1 - a0), WW, z); g.save(); g.globalAlpha *= clamp(z * 2, 0, 1); MKD.wave(g, 'h_wf_7d_monday', x, WY, w, WH, { color: C.TEAL_D }); g.restore(); }
          // seconds on the ruler under it
          if (z > 0.6) { g.save(); g.globalAlpha *= seg(t, T.runs + 0.3, T.runs + 0.6); line(g, WX, 880, WX + WW, 880, 4, C.INK);
            for (let s = 24; s <= 27.6; s += 1) { const x = wx(s); line(g, x, 880, x, 896, 4, C.INK); text(g, s.toFixed(0) + ' s', x, 935, { px: 48, weight: 800, align: 'center', color: '#3D424C' }); } g.restore(); }
          wordTags(g, t, { at0: T.gives - 0.2, gap: 0.22 });
          hero(c, { x: 1760, y: 1046, s: 0.4, face: -1, look: [1, -0.2], turn: 0.4, expr: t > T.gives ? 'happy' : 'neutral', blinks: [T.whisper + 1.4] });
        } },
      // ---------------------------------------------------------------- C25_06 pinned to words; the re-cut slides them along
      { at: T.every, name: 'the real code pins a shot to "Monday" and a sound to "walks"; the take is cut and the shot and the sound slide with their words', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          // I Told One Person's film/FILM.md (lines 24 and 25): the two anchors lit
          const CODE = ["const T = { card: W('Monday'), ... };", "S.cue('footsteps', W('walks'), { n: 4 });"];
          MK.term(g, TERM[0], TERM[1], 1240, 250, { title: 'FILM.md', px: 40, lines: CODE.map(s => ({ text: s, color: '#E8ECF2' })) });
          g.save(); g.font = '600 40px ' + MKH.MONO; const cw = g.measureText('M').width; g.restore();
          [['Monday', 0, "W('Monday')", T.every + 0.4], ['walks', 1, "W('walks')", T.sound + 0.2]].forEach(([w, row, s, at]) => {
            const k = seg(t, at, at + 0.3); if (k <= 0) return; const i0 = CODE[row].indexOf(s), x = TERM[0] + 36 + i0 * cw - 6, y = TERM[1] + 96 + row * 58 - 6;
            g.save(); g.globalAlpha *= k; rr(g, x, y, s.length * cw + 12, 54, 8); g.fillStyle = 'rgba(236,149,71,0.3)'; g.fill(); g.lineWidth = 3.4; g.strokeStyle = C.ORANGE; g.stroke(); g.restore();
          });
          // the take: cut at "so a re-cut", the piece falls, the rest slides back
          const cutK = seg(t, T.so, T.so + 0.4), fallAt = T.so + 0.45, slide = seg(t, T.so + 0.75, T.itself + 0.45, 'inOutCubic');
          waveCard(g, WX - 40, WY - 40, WW + 80 - (wx(CUT[1]) - wx(CUT[0])) * slide, WH + 80);
          zoomWave(g, t, { cut: cutK, fallAt, slide });
          if (cutK > 0 && t < fallAt + 0.3) { const sk = seg(t, T.so, T.so + 0.35); for (const s of CUT) MKH.scissors(g, wx(s), WY + WH / 2 + 30, 0.55, sk); }
          const { dx } = wordTags(g, t, { at0: -1e9, gap: 0, slide, fallAt, lit: true });
          // what hangs from the two words: the shot (Q02's day card, a frame of the first video) and the footsteps
          const mx = wx(WORDS[0][1]), kx = wx(WORDS[5][1]) - dx, ty = WY + WH + 92;
          const hk = seg(t, T.every + 0.5, T.every + 0.95, 'outBack'), sk = seg(t, T.sound + 0.2, T.sound + 0.65, 'outBack');
          if (hk > 0) { g.save(); g.globalAlpha *= clamp(hk * 2, 0, 1); line(g, mx, ty + 34, mx, 846, 4, C.ORANGE); MKH.print(g, 'h_7d_monday', mx - 110, 856 - (1 - hk) * 40, 272, 153, { b: 10 }); g.restore(); }
          if (sk > 0) { g.save(); g.globalAlpha *= clamp(sk * 2, 0, 1); line(g, kx, ty + 34, kx, 870, 4, C.ORANGE); MKH.speaker(g, kx, 926 - (1 - sk) * 40, 0.85); g.restore(); }
          hero(c, { x: 1760, y: 1046, s: 0.4, face: -1, look: t > T.so ? [1, 0.1] : [1, -0.6], turn: 0.4, pose: t > T.itself ? 'thumbs_up' : 'stand', expr: t > T.so + 0.8 ? 'happy' : 'neutral', blinks: [T.every + 1.3] });
        } },
      // ---------------------------------------------------------------- C25_07 the look: references withheld, a style frame in code
      { at: T.look, name: 'the references stay behind the frosted card (12 stills · 1 animatic); a style frame drawn in code; more later', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 440 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          slideIn(g, t, T.look + 0.1, -80, 0, () => MK.withheld(g, 110, 250, 820, 300, { label: '12 stills · 1 animatic', lockS: 0.8 }));
          const ak = seg(t, T.code - 0.1, T.code + 0.4, 'outCubic');
          if (ak > 0) { const x0 = 952, x1 = lerp(952, 1024, ak); line(g, x0, 400, x1, 400, 12, C.INK); line(g, x0, 400, x1, 400, 6, C.ORANGE);
            g.beginPath(); g.moveTo(x1 + 18, 400); g.lineTo(x1 - 10, 382); g.lineTo(x1 - 10, 418); g.closePath(); fs(g, C.ORANGE, 3.4); }
          slideIn(g, t, T.code + 0.2, 80, 0, () => {
            MKH.print(g, 'h_sf2_living', 1060, 190, 740, 416, { zoom: 1 + 0.04 * seg(t, T.code, T.engine) });
            MK.chip(g, 'style frame · drawn in code', 1430, 690, { px: 48, color: C.TEAL_D });
          });
          // how: later (chapter 27)
          slideIn(g, t, T.back - 0.1, 0, 30, () => {
            const x = 300, y = 690; MK.chip(g, 'how: later', x + 40, y, { px: 48, color: C.ORANGE });
            for (let i = 0; i < 2; i++) { const tx = x + 210 + i * 34; g.beginPath(); g.moveTo(tx, y - 22); g.lineTo(tx + 34, y); g.lineTo(tx, y + 22); g.closePath(); fs(g, C.ORANGE, 3.4); }
          });
          hero(c, { x: 960, y: 1046, s: 0.4, face: t > T.code ? 1 : -1, look: [1, -0.6], turn: 0.3, pose: t > T.code + 0.3 && t < T.back ? 'point' : 'stand', expr: t > T.code + 0.3 ? 'happy' : 'neutral', blinks: [T.look + 1.2, T.back + 0.4] });
        } },
      // ---------------------------------------------------------------- C25_08 the engine: its first line; four copies, two lines differ
      { at: T.engine, name: 'the engine\'s first line names the three shorts it came from; four copies of it, 346 lines each; two lines differ (title, length)', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DARK);
          const lk = t > T.short - 0.1 && t < T.title - 0.05, lt = t > T.title - 0.05;   // the shorts it came from; then its title line
          slideIn(g, t, T.engine, 0, -40, () => MK.term(g, 110, 60, 1700, 286, { title: 'engine.js', px: 40, lines: [
            { text: '/* I TOLD ONE PERSON — film engine (...', color: lt ? '#FFFFFF' : '#9AA3AE', lit: lt },
            { text: "   ported from Long Distance's, itself from", color: lk ? '#FFFFFF' : '#C9D1DC', lit: lk },
            { text: "   Autopilot's and One Too Many's).", color: lk ? '#FFFFFF' : '#C9D1DC', lit: lk }] }));
          const MW = 290, MH = 330, GAP = 70, X0 = 1920 - 120 - (4 * MW + 3 * GAP), MY = 590, TOP = { n: 12, h: 96 };   // a loupe on the first 12 lines
          const lit1 = seg(t, T.title - 0.05, T.title + 0.25), lit8 = seg(t, T.length - 0.05, T.length + 0.25);
          for (let i = 0; i < 4; i++) {
            const at = i ? T.between + 0.05 + i * 0.22 : T.engine + 0.5, k = seg(t, at, at + 0.45, 'outCubic'); if (k <= 0) continue;
            const x = lerp(X0, X0 + i * (MW + GAP), i ? k : 1);
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1);
            const lit = {}; if (lit1 > 0) lit[1] = `rgba(236,149,71,${lit1})`; if (lit8 > 0) lit[8] = `rgba(242,195,122,${lit8})`;
            MKH.codeMap(g, x, MY, MW, MH, ENGINE, { lit, top: TOP, k: i ? 1 : seg(t, at, at + 0.5) });
            MKH.print(g, VIDS[i].img, x + MW / 2 - 110, MY - 30 - 124 - 18, 220, 124, { b: 9 });
            g.restore();
          }
          // what differs: the title (line 1) and the length (line 8), named at the left of the first copy
          const lyOf = ln => ln <= TOP.n ? MY + (ln - 0.5) * TOP.h / TOP.n : MY + TOP.h + (ln - TOP.n - 0.5) * (MH - TOP.h) / (ENGINE.length - TOP.n);
          [['title', 1, lit1, 500], ['length', 8, lit8, 640]].forEach(([s, ln, k, y]) => { if (k <= 0) return; g.save(); g.globalAlpha *= k;
            const ly = lyOf(ln); line(g, X0 - 30, ly, X0 - 90, y, 5, C.ORANGE); g.beginPath(); g.arc(X0 - 30, ly, 7, 0, 7); fs(g, C.ORANGE);
            text(g, s, X0 - 104, y, { px: 48, weight: 900, align: 'right', color: '#FFFFFF' }); g.restore(); });
          slideIn(g, t, T.between + 0.9, 0, 30, () => MK.chip(g, '346 lines each', X0 + (4 * MW + 3 * GAP) / 2, 980, { px: 48, color: C.TEAL }));
        } },
      // ---------------------------------------------------------------- C25_09 the kits: each copied from the last, taller
      { at: T.copies, name: 'the kit cabinets: each video copies the last one\'s and adds to it (expressions, poses, set drawings), taller each time', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const TC = [T.copies - 0.25, T.copies + 0.55, T.last + 0.4, T.adds - 0.05];
          cabinets(g, t, { floorY: 905, state: i => {
            const t0 = TC[i]; if (t < t0) return null;
            if (i === 0) return { a: seg(t, t0, t0 + 0.3), frame: seg(t, t0 + 0.1, t0 + 0.4) };
            const mv = seg(t, t0, t0 + 0.45, 'inOutCubic');
            return { move: mv, grow: seg(t, t0 + 0.2, t0 + 0.6, 'outBack'), count: seg(t, t0 + 0.35, t0 + 0.85), glow: seg(t, t0 + 0.35, t0 + 0.6) * (1 - seg(t, t0 + 1.0, t0 + 1.4)), frame: seg(t, t0 + 0.4, t0 + 0.75) };
          } });
          slideIn(g, t, T.copies + 0.3, 0, 30, () => {
            const items = [['face', 'expressions'], ['pose', 'poses'], ['set', 'set drawings']]; let x = 330;
            items.forEach(([k, s]) => { MKH.icon(g, k, x, 985, 0.8); const w = text(g, s, x + 40, 990, { px: 48, weight: 800, color: '#4A3A2C' }); x += w + 130; });
          });
        } },
      // ---------------------------------------------------------------- C25_10 old drawings: the same, pixel for pixel
      { at: T.old, name: 'the first style frame drawn by the first video\'s kit and by the fourth\'s; laid over each other, their difference is black: 0 pixels changed', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SLATE);
          const PW = 760, PH = 428, PY = 190, mv = seg(t, T.render - 0.1, T.pixel - 0.15, 'inOutCubic');
          const xl = lerp(120, 580, mv), xr = lerp(1040, 580, mv);
          const la = 1 - seg(t, T.render - 0.1, T.render + 0.3);
          slideIn(g, t, T.old, -60, 0, () => MKH.print(g, 'h_sf1_kit1', xl, PY, PW, PH));
          slideIn(g, t, T.old + 0.25, 60, 0, () => MKH.print(g, 'h_sf1_kit4', xr, PY, PW, PH, { shadow: mv < 0.95 }));
          if (la > 0) { g.save(); g.globalAlpha *= la; slideIn(g, t, T.old + 0.3, 0, 20, () => { MK.chip(g, "SEVEN DAYS' KIT", 500, 712, { px: 48, color: C.TEAL_D }); MK.chip(g, "I TOLD ONE PERSON'S KIT", 1420, 712, { px: 48, color: C.TEAL_D }); }); g.restore(); }
          // the difference: a wipe across the frame, the fourth kit's drawing subtracted from the first's (the canvas does it)
          const wk = seg(t, T.pixel - 0.1, T.pixel + 0.5, 'inOutSine');
          if (wk > 0 && MK.img.h_sf1_kit1 && MK.img.h_sf1_kit4) {
            // the difference taken at the pictures' own size, pixel for pixel, then shown (scaling first would blur the edges apart)
            const A = MK.img.h_sf1_kit1, B = MK.img.h_sf1_kit4;
            const diff = FILM.cache('y01_sf1_diff', (cg) => { cg.drawImage(A, 0, 0); cg.globalCompositeOperation = 'difference'; cg.drawImage(B, 0, 0); }, A.width, A.height);
            g.save(); g.beginPath(); g.rect(580, PY, PW * wk, PH); g.clip(); MK.drawImg(g, diff, 580, PY, PW, PH, 'cover'); g.restore(); if (wk < 1) line(g, 580 + PW * wk, PY - 10, 580 + PW * wk, PY + PH + 10, 6, C.ORANGE);
          }
          if (t > T.pixel + 0.45) { const p = FILM.pop(t, T.pixel + 0.45, 0.35); g.save(); g.globalAlpha *= p.a; g.translate(960, 760); g.scale(p.sx, p.sy); MK.chip(g, '0 pixels changed', 0, 0, { px: 64, color: '#4E9A5B' }); g.restore(); }
        } },
      // ---------------------------------------------------------------- C25_11 the commits on one ruler of hours
      { at: T.first, name: 'each video\'s commits on one ruler of hours: the first runs sixteen hours (its last commit the next morning), the other three under two and a half', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SAND);
          const X0 = 610, X1 = 1790, PXH = (X1 - X0) / 17, RY = [240, 400, 560, 720], AX = 850;
          const hx = h => X0 + h * PXH;
          // the ruler of hours
          const rk = seg(t, T.first, T.first + 0.4);
          g.save(); g.globalAlpha *= rk; line(g, X0, AX, X1, AX, 5, C.INK);
          for (let h = 0; h <= 16; h += 2) { line(g, hx(h), AX, hx(h), AX + (h % 4 ? 12 : 20), 4, C.INK); if (h % 4 === 0) text(g, h + ' h', hx(h), AX + 60, { px: 48, weight: 800, align: 'center', color: '#3D424C' }); }
          g.restore();
          // under two and a half: a gold line through all four
          const uk = seg(t, T.under + 0.1, T.under + 0.5);
          if (uk > 0) { g.save(); g.globalAlpha *= uk; g.setLineDash([16, 12]); line(g, hx(2.5), 170, hx(2.5), AX, 6, '#C98A1E'); g.restore(); g.save(); g.globalAlpha *= uk; MK.chip(g, '2.5 h', hx(2.5), 150, { px: 48, color: '#C98A1E' }); g.restore(); }
          VIDS.forEach((v, i) => {
            const at = i === 0 ? T.first + 0.3 : T.later + 0.05 + (i - 1) * 0.2, y = RY[i]; if (t < at - 0.3) return;
            const na = seg(t, at - 0.3, at); g.save(); g.globalAlpha *= na;
            text(g, v.short, 100, y, { px: 48, weight: 900, color: C.INK });
            const span = COMMITS[i][COMMITS[i].length - 1], dur = i === 0 ? T.sixteen - at + 0.2 : 0.6, u = seg(t, at, at + dur, 'inOutSine') * span;
            const work = i === 0 ? 2.417 : span;   // the first's production commits end at 2 h 25; its last, the skill commit, comes at 16 h 17
            rr(g, X0 - 14, y - 22, (Math.min(u, work)) * PXH + 28, 44, 22); fs(g, '#BFE0EA', 3.4);
            if (i === 0 && u > work) { g.save(); g.setLineDash([10, 12]); line(g, hx(work) + 14, y, hx(Math.min(u, span)), y, 5, '#6E7686'); g.restore(); }
            COMMITS[i].forEach(h => { if (h > u) return; g.beginPath(); g.arc(hx(h), y, 9, 0, 7); fs(g, C.ORANGE, 3); });
            g.restore();
            const ck = seg(t, (i === 0 ? T.sixteen : at + 0.5), (i === 0 ? T.sixteen : at + 0.5) + 0.35);
            if (ck > 0) { g.save(); g.globalAlpha *= ck; if (i === 0) MK.chip(g, SPANS[0], 1840, y - 72, { px: 48, color: C.TEAL_D, align: 'right' }); else MK.chip(g, SPANS[i], hx(span) + 44, y, { px: 48, color: C.TEAL_D, align: 'left' }); g.restore(); }
          });
        } },
      // ---------------------------------------------------------------- C25_12 this explainer: the same kit
      { at: T.this, name: 'pull back from a frame of the series on the laptop to this explainer\'s studio and its hero: the same kit, copied', in: 'cut',
        draw(c) {
          const g = c.g, t = c.t, L = MK.STUDIO.laptop, deskY = MK.STUDIO.desk.y;
          // the laptop's screen (MK.laptop: sw 600, sh 375; 16:9 inside is fit): its centre, for the pull back
          const scx = L.cx, scy = deskY - Math.max(18, L.sw * 0.05) - (L.sh + 2 * Math.max(12, L.sw * 0.035)) + 4 + Math.max(12, L.sw * 0.035) + L.sh / 2;
          const pb = seg(t, T.this + 0.15, T.series + 0.4, 'inOutCubic'), z0 = 1920 / L.sw;
          c.camera({ x: lerp(scx, 960, pb), y: lerp(scy, 540, pb), zoom: lerp(z0, 1, pb), free: true });
          MK.studio(c, { shelf: true, book: true, shelfCan: true, desk: true, chair: true,
            laptop: { screen: (gg, r) => { gg.fillStyle = '#11141A'; gg.fillRect(r.x, r.y, r.w, r.h); const h = r.w * 9 / 16; MK.drawImg(gg, MK.img.h_7d_war_full, r.x, r.y + (r.h - h) / 2, r.w, h, 'cover'); } } });
          const A = MK.STUDIO.hero;
          c.fig('hero', { x: A.x, y: A.y, s: A.s, face: -1, pose: t > T.kits + 0.2 ? 'point' : 'stand', expr: t > T.kits ? 'happy' : 'neutral', look: [1, -0.25], turn: 0.4, dy: -FILM.breath(t, 2), blinks: [T.series + 0.3] });
          c.screen();
          MK.cursorTap(g, 1610, 150, t, T.kits - 0.15, { lead: 0.6, hold: 0.9 });
          slideIn(g, t, T.kits - 0.05, 30, 0, () => MK.chip(g, 'kits copied from I Told One Person', 1580, 150, { px: 48, color: C.TEAL_D, align: 'right' }));
        } },
      // ---------------------------------------------------------------- C25_13 to C25_15 the handbook's YouTube page
      { at: T.make, name: 'the handbook opens at its YouTube page: record, time every word, the kit, a style frame (ticked from the author\'s chair), W(\'word\'); then what each video ships with', in: 'cut', push: { from: 1.0, to: 1.02, x: 800, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const op = seg(t, T.make + 0.15, T.make + 0.75, 'inOutCubic');
          const STEPS = [['the recording first', T.record + 0.3], ['word timings', T.time + 0.3], ['a kit for the look', T.kit + 0.2], ['a style frame, checked', T.before + 0.1], ["W('word')", T.word + 0.1]];
          const SHIP = [['captions · chapters'], ['titles · description'], ['pinned comment']];
          const sweep = seg(t, T.word + 0.35, T.copy - 0.05);
          const tick = (g2, x, y, k) => { if (k <= 0) return; g2.save(); g2.globalAlpha *= clamp(k * 3, 0, 1); MK.tickMark(g2, x, y, 22 * (0.7 + 0.3 * k)); g2.restore(); };
          MK.desk(g, 190, 770, 1200, 905);
          MK.book(g, 790, 770, 1.15, { base: true, open: op,
            right: (gg, x, y, w, h) => {
              text(gg, 'Claude YouTube', x + 40, y + 50, { px: 48, weight: 900, color: C.TEAL_D });
              STEPS.forEach(([s, at], i) => { const ry = y + 118 + i * 58, k = seg(t, at, at + 0.3), on = t > at - 0.6;
                if (k > 0 && k < 1.01 && t < at + 1.2) { rr(gg, x + 24, ry - 26, w - 48, 52, 10); gg.fillStyle = `rgba(255,227,184,${0.9 * (1 - seg(t, at + 0.8, at + 1.2))})`; gg.fill(); }
                text(gg, s, x + 40, ry, { px: 42, weight: on ? 900 : 700, color: on ? C.INK : '#9AA0A8', mono: s.startsWith('W(') });
                tick(gg, x + w - 52, ry, k); });
            },
            left: (gg, x, y, w, h) => {
              text(gg, 'each one ships with', x + 40, y + 50, { px: 42, weight: 900, color: C.TEAL_D });
              SHIP.forEach(([s], i) => { const ry = y + 118 + i * 58, k = clamp(sweep * 4 - i, 0, 1); text(gg, s, x + 40, ry, { px: 42, weight: 800, color: k > 0 ? C.INK : '#9AA0A8' }); tick(gg, x + w - 52, ry, k); });
              const ty = y + 118 + 3 * 58 - 26, tw = 140, th = tw * 9 / 16, k = clamp(sweep * 4 - 3, 0, 1);
              ['h_it_thumb_a', 'h_it_thumb_b', 'h_it_thumb_c'].forEach((n, i) => { const tx = x + 40 + i * (tw + 16); rr(gg, tx - 4, ty - 4, tw + 8, th + 8, 4); fs(gg, '#FFFFFF', 2.4); MK.drawImg(gg, MK.img[n], tx, ty, tw, th, 'cover'); });
              tick(gg, x + w - 52, ty + th / 2, k);
            } });
          // the style frame, and the author's tick from their chair
          slideIn(g, t, T.check + 0.15, 60, 0, () => MKH.print(g, 'h_sf3_street', 1550, 400, 290, 163, { rot: 0.02 }));
          MK.chair(g, 1695, 1000, 0.55, { tick: seg(t, T.before + 0.1, T.before + 0.45) });
          if (t > T.before + 0.1) { const k = seg(t, T.before + 0.3, T.before + 0.6); g.save(); g.globalAlpha *= k; MK.tickMark(g, 1810, 420, 30 * FILM.pop(t, T.before + 0.3, 0.3).s); g.restore(); }
        } },
      // ---------------------------------------------------------------- C25_16 Copy this: over the four cabinets
      { at: T.copy, name: 'Copy this: the four kit cabinets glow in turn; the newest adds; a tick on each frame (the old drawings still match)', in: 'cut', push: { from: 1.0, to: 1.03, x: 860, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c, { floorY: 760 });
          cabinets(g, t, { floorY: 760, s: 0.78, pitch: 350, x0: 170, state: i => {
            const gk = T.copyKit + 0.1 + i * 0.22, ka = T.checkOld + 0.25 + i * 0.25;
            return { glow: seg(t, gk, gk + 0.2) * (1 - seg(t, gk + 0.5, gk + 0.8)), pull: i === 3 ? [0, 0, Math.sin(Math.PI * seg(t, T.add, T.add + 0.9))] : null, tick: seg(t, ka, ka + 0.3), tickAt: ka };
          } });
          hero(c, { x: 1730, y: 1012, s: 0.56, face: -1, pose: t > T.matches ? 'thumbs_up' : t > T.copyKit ? 'point' : 'stand', expr: 'happy', look: [1, -0.4], turn: 0.4, blinks: [T.copy + 1.0, T.checkOld - 0.4] });
          MK.copyCard(c, 'Copy the kit. Add. Re-check old sheets.', T.copy, T.end + 0.6);
        } },
    ],
  });
})();
