/* V01 · TEACH CLAUDE A STYLE FROM A VIDEO (chapter 27: "Can you hand Claude a video" to "Next, how it listens."; design/SCRIPT_C27.md)
   How a look is learnt from a video without one frame of it reaching the picture. Back at chapter 1's desk a grey video file
   (no picture) goes into the laptop, and the camera comes close on Claude Code: "make it look like this". The file goes into a
   cloud session; a YouTube link bounces off it. The file splits into its frames, its sound and its colours. The handbook's
   contact_sheet.py makes a page of sixteen blank frames, each stamped with the time the script prints. The measures, real numbers
   from one of the Blender documentary's two references (unnamed, nothing of it shown): 334 shots, median shot 2.4 s, 163 words a
   minute (the other: 198, 1.8 s, 157); the swatches fill as an eyedropper passes. A study page (My Name Is Oren's environment
   study, its three claims) pinned to frames of the films it studied, frosted. Seven Days of No: from the empty chair, the twelve
   stills and the 45 s animatic, frosted; the animatic as sixteen blank frames with the times contact_sheet.py prints for 45 s;
   the kit's real lines (kit/pov.js 31, 35, 620) and its teal into the hoodie of a frame drawn by that kit (tools/media/j.sh). The
   references as a target: the frosted card and the frame redrawn, outline then colour. A frame of another film is stopped at the
   repository and at an image generator, and goes into a drawer kept outside git. The miss (lesson 72): the study's light kept,
   the films' signatures struck from the prompt; a soft golden painting came back; the cursor taps the chair and the request goes
   again. The numbers dim; "why?" is empty; the chair's tick. The handbook's research page: its rows tick, the frames slide off the
   page. Copy this. Back at the desk: the contact sheet glows, and the glow passes to the earshot headphones (chapter 17 follows).
   The author is never drawn (the chair, the cursor). No reference still, no frame of the animatic and no frame of another film is
   ever shown: blank frames, frosted cards, numbers, code and Osita's own film drawn by its own code. Cuts inside the chapter (the
   orange wipe only into its card). Facts: research/09_style_from_video.md, read again on origin. */
(function () {
  'use strict';
  const START = FILM.W('Can you hand Claude a video');
  const { W, Wend } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const C = MKJ.C, INK = C.INK, text = MK.text, rr = MK.rr, fs = MK.fs, line = MK.line, slideIn = MKJ.slideIn;
  MK.add({ j_7d_photo: 'out/media/j/j_7d_photo.jpg', j_7d_photo_ink: 'out/media/j/j_7d_photo_ink.jpg' });

  const T = {
    a: START, video: W('video'), say: W('say'), make: W('make it look'), this: W('like this'), thisEnd: Wend('like this'),
    send: W('Send the file'), itself: W('itself'), cloud: W('cloud'), youtube: W('YouTube'), fails: W('fails'),
    takes: W('Claude takes'), apart: W('apart'), measures: W('measures'),
    first: W('First'), page: W('page of frames'), frames: W('frames'), stamped: W('stamped'), time: W('its time'),
    then: W('Then it counts'), cuts: W('cuts'), times: W('times the words'), words: W('words'), samples: W('samples'), colours: W('colours'),
    next: W('Next the style'), written: W('written down'), claim: W('each claim'), pinned: W('pinned'), aFrame: W('to a frame'),
    forSeven: W('For Seven Days'), seven: W('Seven Days'), sent: W('sent'), twelve: W('twelve stills'), animatic: W('animatic'),
    became: W('The animatic became'), sixteen: W('sixteen'), frames16: W('frames', { after: W('sixteen') }),
    its: W('Its colours'), sampled: W('sampled'), look: W('look rebuilt'), rebuilt: W('rebuilt'), code: W('in code'),
    refs: W('The references are'), targets: W('targets'), nothing: W('Nothing from them'), picture: W('the picture'),
    others: W('Frames from other'), stay: W('stay out'), repo: W('repository'), never: W('never go'), generator: W('generator'),
    miss: W('It can miss'), once: W('Once Claude kept'), light: W('light but'), dropped: W('dropped'), special: W('special'),
    came: W('It came back'), pleasant: W('pleasant'), painting: W('painting'), asked: W('asked again'), again: W('again'),
    numbers: W('Numbers say'), notWhy: W('not why'), why: W('why'), decides: W('decides'),
    own: W('To make your own'), copy: W('Copy this'), watches: W("That's how Claude watches"), watchesW: W('watches'),
    listens: W('how it listens'), listensW: W('listens'),
  };
  T.sendF = W('send the file', { after: T.own }); T.measure = W('measure it', { after: T.own }); T.write = W('write the style', { after: T.own });
  T.build = W('build', { after: T.own }); T.neverF = W('never to the frames', { after: T.own });
  T.end = MKD.chapter('C17');

  const BG = { cool: '#E4ECF1', sky: '#CFE3EE', paper: '#F3E6CF', mint: '#DCEBE2' };
  const GREY = C.GREY;
  // the kit's palette (Seven Days of No's kit/pov.js: sampled from its references), for the swatches
  const PALETTE = ['#3A8594', '#FCEBCB', '#F5A454', '#B5714A', '#FCC374', '#D14A44'];
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.42, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  const eio = MKA.eio, eo = MKJ.eo;

  // ---------------------------------------------------------------- chapter 1's laptop, close: Claude Code with the file and the words
  // (world units on the 370 x 208 screen; under the camera they are 2.6 times bigger: 22 px here is 57 px in the frame)
  function lapScreen(q, r, t) {
    q.fillStyle = '#1F232B'; q.fillRect(r.x, r.y, r.w, r.h);
    const bh = 30; q.fillStyle = '#343A45'; q.fillRect(r.x, r.y, r.w, bh);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { q.beginPath(); q.arc(r.x + 16 + i * 15, r.y + bh / 2, 4.6, 0, 7); q.fillStyle = cc; q.fill(); });
    text(q, 'Claude Code', r.x + r.w / 2 + 22, r.y + bh / 2 + 1, { px: 19, w: 800, align: 'center', color: '#C9D1DC' });
    const fk = seg(t, T.video + 0.75, T.video + 1.0);   // the file, attached
    if (fk > 0) { q.save(); q.globalAlpha *= fk; MKJ.fileCard(q, r.x + 38, r.y + 64, 0.15); text(q, 'video.mp4', r.x + 72, r.y + 65, { px: 22, mono: true, w: 700, color: '#B9C3D0' }); q.restore(); }
    const s = '> make it look like this', n = Math.floor((t - T.make) * 22);
    if (n > 0) {
      const w = text(q, s.slice(0, n), r.x + 14, r.y + 112, { px: 22, mono: true, w: 700, color: '#F2C37A' });
      if (Math.floor(t * 2.4) % 2 === 0) { q.fillStyle = '#F2C37A'; q.fillRect(r.x + 16 + w, r.y + 100, 11, 24); }
    }
  }
  // a frosted stack of stills (the withheld card with two backs behind it)
  function stills(g, x, y, w, h, label, o) {
    o = o || {};
    for (let i = 2; i >= 1; i--) { rr(g, x + i * 16, y - i * 14, w, h, 16); fs(g, i === 2 ? '#CBD3DC' : '#D8DFE7', 4); }
    MK.withheld(g, x, y, w, h, { label, lockS: o.lockS || 0.62 });
  }
  // the image generator's face: a picture with a sparkle (drawn; no product)
  function genIcon(g, cx, cy) {
    g.save(); g.translate(cx, cy); g.beginPath(); g.arc(0, 0, 76, 0, 7); fs(g, '#FFFDF6', 5);
    rr(g, -44, -30, 88, 64, 8); fs(g, '#CFE3EE', 4);
    g.beginPath(); g.moveTo(-40, 30); g.lineTo(-14, 2); g.lineTo(4, 18); g.lineTo(18, 6); g.lineTo(40, 30); g.closePath(); fs(g, '#7BAA7A', 3);
    const sp = (x, y, r) => { g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, rad = i % 2 ? r * 0.3 : r; g.lineTo(x + rad * Math.cos(a), y + rad * Math.sin(a)); } g.closePath(); fs(g, C.GOLD, 3); };
    sp(36, -34, 24); sp(-30, -44, 13);
    g.restore();
  }

  // the stamps contact_sheet.py prints, --n 16, for a video of 13 min 32 s (it fits the 334 shots, median 2.4 s, measured next)
  const SHEET_TIMES = ['0:25.38', '1:16.12', '2:06.88', '2:57.62', '3:48.38', '4:39.12', '5:29.88', '6:20.62', '7:11.38', '8:02.12', '8:52.88', '9:43.62', '10:34.38', '11:25.12', '12:15.88', '13:06.62'];

  FILM.seq({
    id: 'V01', title: 'Teach Claude a style from a video', chapter: 'Teach Claude a style from a video', from: T.a, bg: BG.cool,
    sound(S) {
      S.cue('whoosh', T.video + 0.3, { x: 1200 });
      S.cue('typing', T.make, { x: 1300 });
      S.cue('wrong', T.fails, { x: 600 });
      S.cue('click', T.sent, { x: 420 });
      S.cue('feature_chime', T.rebuilt + 0.55, { x: 1240 });
      S.cue('pop', T.targets, { x: 990 });
      S.cue('drawer_close', T.miss - 0.25, { x: 300 });
      S.cue('send', T.asked + 0.25, { x: 1300 });
      S.cue('ding', T.decides + 0.05, { x: 1450 });
      S.cue('page_flip', T.own + 0.3, { x: 900 });
      S.cue('fade_shimmer', T.listens - 0.2, { x: 1040 });
    },
    shots: [
      // ---------------------------------------------------------------- 1. chapter 1's desk; the file goes in; close on the laptop
      // the camera ends on C01's framing of the laptop (MKJ.lapCam: its screen on 960 x 540 at 650, 244) and you stand in front of
      // it in frame space, where C01 put you
      { at: T.a, name: 'chapter 1\'s desk: a grey video file goes into the laptop; close on Claude Code, "make it look like this"', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t, D = MKA.DESK, L = MKJ.lapCam();
          const u = eio(seg(t, T.say - 0.05, T.make + 0.3));
          c.camera({ x: lerp(960, L.x, u), y: lerp(540, L.y, u), zoom: Math.exp(lerp(0, Math.log(L.zoom), u)) });
          MKA.deskScene(c, { hero: false, sheet: 1, phones: 1, book: 1, screen: (q, r) => lapScreen(q, r, t) });
          // the file: a grey card with a play disc (no picture), in on "video", into the laptop
          if (t > T.video - 0.05) {
            const inK = seg(t, T.video - 0.05, T.video + 0.3, 'outCubic'), fly = seg(t, T.video + 0.35, T.video + 0.8, 'inOutCubic');
            const x = lerp(lerp(700, 1000, inK), L.rect.x + L.rect.w / 2, fly), y = lerp(430, L.rect.y + L.rect.h / 2, fly) - Math.sin(fly * Math.PI) * 60;
            MKJ.fileCard(g, x, y, lerp(0.75, 0.2, fly), { a: clamp(inK * 2, 0, 1) * (1 - seg(fly, 0.85, 1)), rot: (1 - inK) * -0.12 });
          }
          c.reset();
          const a = { x: D.hero.x, y: 1012, s: D.hero.s }, b = { x: 330, y: 1062, s: 0.9 };
          c.fig('hero', { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), s: lerp(a.s, b.s, u), face: 1, dy: -FILM.breath(t, 2),
            pose: t > T.thisEnd ? 'think' : 'stand', expr: t > T.video + 0.2 && t < T.make ? 'surprised' : 'neutral',
            turn: lerp(0.4, 0.55, u), look: [1, lerp(0.15, 0.05, u)], blinks: [T.a + 1.3, T.thisEnd + 0.4] });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.75, 'Teach Claude a style from a video');
        } },
      // ---------------------------------------------------------------- 2. the file itself into a cloud session; a YouTube link bounces off
      { at: T.send, name: 'the file itself lands in a cloud session; a YouTube link bounces off the cloud', in: 'cut', push: { from: 1.0, to: 1.02, x: 1050, y: 460 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.sky);
          MKJ.cloud(g, 1050, 430, 860, 500);
          MK.term(g, 750, 250, 600, 340, { title: 'Claude Code', titlePx: 48, lines: [] });
          slideIn(g, t, T.cloud - 0.05, 0, 30, () => MK.chip(g, 'a cloud session', 1050, 850, { px: 48, color: C.TEAL }));
          // the file flies in and lands in the window
          const k = seg(t, T.send + 0.05, T.itself + 0.25, 'inOutCubic'), land = T.itself + 0.25;
          const fx = lerp(-200, 1050, k), fy = lerp(300, 430, k) - Math.sin(k * Math.PI) * 110, fsc = lerp(0.9, 0.62, k);
          MKJ.fileCard(g, fx, fy, fsc, { rot: (1 - k) * -0.2 });
          if (k < 1) text(g, 'video.mp4', fx, fy + 100 * fsc + 44, { px: 52, mono: true, w: 700, align: 'center', color: INK });
          else { text(g, 'video.mp4', 1050, 548, { px: 48, mono: true, w: 700, align: 'center', color: '#E8ECF2' }); MKA.tick(g, 1175, 360, 1.1, seg(t, land, land + 0.4)); }
          // the link: comes up from the lower left, hits the cloud's edge on "fails" and falls away
          if (t > T.cloud + 0.1) {
            const inK = seg(t, T.cloud + 0.1, T.cloud + 0.5, 'outCubic'), fly = seg(t, T.youtube, T.fails, 'inCubic'), bo = seg(t, T.fails, T.fails + 0.9, 'outCubic');
            let x = 330, y = lerp(1150, 820, inK), rot = 0;
            if (fly > 0) { x = lerp(330, 372, fly); y = lerp(820, 520, fly); }
            if (bo > 0) { x = lerp(372, 300, bo); y = 520 + bo * 330 - Math.sin(bo * Math.PI) * 90; rot = -0.45 * bo; }
            g.save(); g.translate(x, y); g.rotate(rot); MKJ.linkChip(g, 0, 0, 'YouTube link', { px: 48 }); g.restore();
          }
          const p = FILM.pop(t, T.fails, 0.35);
          if (p.on) { g.save(); g.globalAlpha *= p.a; g.translate(600, 470); g.scale(p.s, p.s); g.beginPath(); g.arc(0, 0, 46, 0, 7); fs(g, C.RED, 4.6);
            for (const d of [-1, 1]) line(g, -18, -18 * d, 18, 18 * d, 9, '#FFFFFF'); g.restore(); }
          hero(c, { x: 1760, y: 1040, s: 0.42, look: [1, -0.25], turn: 0.3, expr: t > T.fails + 0.1 ? 'surprised' : 'neutral', pose: t > T.fails + 0.35 ? 'shrug' : 'stand', blinks: [T.send + 1.2] });
        } },
      // ---------------------------------------------------------------- 3. taken apart: its frames, its sound, its colours; measured
      { at: T.takes, name: 'taken apart: the file splits into its frames, its sound and its colours; a measure sweeps across', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          const k = seg(t, T.apart - 0.1, T.apart + 0.5, 'outCubic');
          if (k < 1) MKJ.fileCard(g, 960, 520, 1.6 * (1 + 0.12 * k), { a: 1 - k });
          const band = (i, cy, fn) => { if (k <= 0) return; const e = clamp(k * 1.25 - i * 0.12, 0, 1); g.save(); g.globalAlpha *= clamp(e * 2, 0, 1);
            g.translate(0, (1 - e) * (520 - cy)); g.translate(960, cy); g.scale(lerp(0.5, 1, e), lerp(0.5, 1, e)); g.translate(-960, -cy); fn(); g.restore(); };
          band(0, 280, () => { MKJ.strip(g, 380, 170, 1200, 220, 6); MK.chip(g, 'pictures', 220, 280, { px: 48, color: '#44506A' }); });
          band(1, 540, () => { MKJ.wave(g, 380, 540, 1200, 170, { seed: 3 }); MK.chip(g, 'sound', 220, 540, { px: 48, color: '#44506A' }); });
          band(2, 800, () => { PALETTE.forEach((col, i) => MKJ.swatch(g, 480 + i * 200, 800, 60, col, 0)); MK.chip(g, 'colour', 220, 800, { px: 48, color: '#44506A' }); });
          // the measure: a ruler line sweeps across all three
          const sw = seg(t, T.measures - 0.05, T.measures + 0.9, 'inOutSine'), out = 1 - seg(t, T.measures + 0.95, T.measures + 1.25);
          if (sw > 0 && out > 0) { const x = lerp(380, 1580, sw); g.save(); g.globalAlpha *= out; line(g, x, 140, x, 880, 12, INK); line(g, x, 140, x, 880, 6, C.ORANGE);
            g.beginPath(); g.moveTo(x - 26, 112); g.lineTo(x + 26, 112); g.lineTo(x, 146); g.closePath(); fs(g, C.ORANGE, 4); g.restore(); }
        } },
      // ---------------------------------------------------------------- 4. the page of frames: contact_sheet.py and sixteen blank frames
      { at: T.first, name: 'a page of frames: the handbook\'s contact_sheet.py; sixteen blank frames build, each stamped with its time', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 660 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          const typed = t < T.page + 0.35 ? (t - T.first) * 64 : 1e9;
          MK.term(g, 120, 70, 1500, 236, { title: 'Claude Code', titlePx: 48, px: 40, typed, cursor: t < T.page + 0.35,
            lines: ['$ python3 contact_sheet.py video.mp4 sheet.jpg --n 16', { who: 'out', text: '16 frames -> sheet.jpg (1920x1080)' }] });
          MKJ.sheet(g, 385, 345, 1150, { n: 16 * seg(t, T.page - 0.05, T.frames + 0.7), stamps: 16 * seg(t, T.stamped - 0.1, T.time + 0.5), px: 48, times: SHEET_TIMES });
          hero(c, { x: 1760, y: 1040, s: 0.42, look: [1, -0.15], turn: 0.3, pose: t > T.stamped + 0.1 ? 'point' : 'stand', expr: t > T.time ? 'happy' : 'neutral', blinks: [T.first + 1.6] });
        } },
      // ---------------------------------------------------------------- 5. the measures (one of the Blender documentary's references)
      { at: T.then, name: 'the measures: 334 shots, median shot 2.4 s, 163 words a minute (the other film 198, 1.8 s, 157); the colours sampled', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          MKJ.strip(g, 120, 130, 800, 200, 5, { cuts: seg(t, T.cuts - 0.25, T.cuts + 0.5) });
          MKJ.wave(g, 120, 500, 800, 160, { seed: 3, ticks: seg(t, T.times - 0.1, T.words + 0.45) });
          // the eyedropper passes along the frames; each swatch fills as it passes
          const dk = seg(t, T.samples - 0.15, T.colours + 0.55, 'inOutSine'), dx = lerp(200, 880, dk);
          PALETTE.forEach((col, i) => MKJ.swatch(g, 170 + i * 140, 820, 52, col, clamp((dx - (215 + i * 115)) / 60, 0, 1)));
          if (t > T.samples - 0.4 && t < T.colours + 1.2) { const a = seg(t, T.samples - 0.4, T.samples - 0.15) * (1 - seg(t, T.colours + 0.8, T.colours + 1.2));
            const cur = PALETTE[clamp(Math.floor((dx - 215) / 115), 0, 5)]; g.save(); g.globalAlpha *= a; MKJ.dropper(g, dx, 250, 0.8, { rot: -0.6, drop: dk > 0.02 ? cur : null }); g.restore(); }
          // the numbers
          MKA.counter(g, 1010, 190, { value: 334, k: seg(t, T.cuts, T.cuts + 0.8), label: 'shots', sub: 'median shot 2.4 s', px: 96 });
          slideIn(g, t, T.cuts + 0.6, 0, 20, () => text(g, 'other film: 198 shots · 1.8 s', 1010, 330, { px: 48, w: 800, color: GREY }));
          MKA.counter(g, 1010, 540, { value: 163, k: seg(t, T.times + 0.1, T.times + 0.9), label: 'words a minute', px: 96 });
          slideIn(g, t, T.words + 0.3, 0, 20, () => text(g, 'other film: 157', 1010, 640, { px: 48, w: 800, color: GREY }));
          hero(c, { x: 1660, y: 1040, s: 0.4, look: [1, 0.1], turn: 0.35, expr: t > T.colours ? 'happy' : 'neutral', blinks: [T.then + 1.1, T.samples + 0.9] });
        } },
      // ---------------------------------------------------------------- 6. written down, each claim pinned to a frame (frosted)
      // My Name Is Oren's environment study: its three claims and the frames each is pinned to (frames of the films it studied:
      // never shown, so frosted cards with a padlock)
      { at: T.next, name: 'the style written down: a study page, three claims, each pinned to a frame of the films it studied (frosted)', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.paper);
          const R = [['Light is a shape.', 'A01'], ['Shadows have colour.', 'X06'], ['Two temperatures and one accent.', 'I03']];
          const rows = MKJ.page(g, 100, 130, 1180, 600, { title: 'STYLE STUDY', rowH: 140, px: 54,
            rows: R.map(([s, tag], i) => ({ text: s, k: seg(t, T.written - 0.1 + i * 0.35, T.written + 0.3 + i * 0.35), tag, tagK: seg(t, T.pinned - 0.1 + i * 0.25, T.pinned + 0.2 + i * 0.25) })) });
          const cardY = [250, 470, 690];
          cardY.forEach((cy, i) => slideIn(g, t, T.claim - 0.2 + i * 0.12, 200, 0, () => MKJ.frameCard(g, 1610, cy, 290, 180)));
          rows.forEach((r, i) => { if (r.tag) MKJ.thread(g, r.tag.rx + 4, r.tag.cy, 1462, cardY[i], seg(t, T.pinned + i * 0.25, T.pinned + 0.45 + i * 0.25), { sag: 30 }); });
          hero(c, { x: 240, y: 1040, s: 0.36, face: 1, look: [1, -0.4], turn: 0.3, pose: t > T.pinned + 0.3 ? 'point' : 'stand', blinks: [T.next + 1.5, T.aFrame] });
        } },
      // ---------------------------------------------------------------- 7. Seven Days of No: the stills and the animatic, from the chair
      { at: T.forSeven, name: 'Seven Days of No: from the empty chair, the twelve stills and the 45 s animatic, frosted', in: 'cut', push: { from: 1.0, to: 1.025, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const ch = MK.chair(g, 330, 1012, 0.85, {});
          slideIn(g, t, T.forSeven + 0.05, 0, -40, () => MK.nameChip(g, 'Seven Days of No', 1170, 130, { px: 56, color: C.ORANGE }));
          MK.cursorTap(g, ch.back[0] + 70, ch.back[1] + 10, t, T.sent, { hold: 1.0 });
          // each card comes up out of the chair to its place, and settles
          const card = (t0, x, y, w, h, fn) => {
            if (t < t0) return; const k = seg(t, t0, t0 + 0.55, 'inOutCubic'), p = FILM.pop(t, t0 + 0.5, 0.3), s = lerp(0.2, 1, k) * (k >= 1 ? p.s : 1);
            const cx = lerp(ch.card[0], x + w / 2, k), cy = lerp(ch.card[1], y + h / 2, k) - Math.sin(k * Math.PI) * 80;
            g.save(); g.globalAlpha *= clamp(k * 4, 0, 1); g.translate(cx, cy); g.scale(s, s); g.translate(-w / 2, -h / 2); fn(0, 0, w, h); g.restore();
          };
          card(T.sent + 0.15, 620, 230, 520, 250, (x, y, w, h) => stills(g, x, y, w, h, '12 stills'));
          card(T.animatic - 0.55, 1240, 230, 600, 250, (x, y, w, h) => MK.withheld(g, x, y, w, h, { label: '45 s animatic', lockS: 0.62 }));
          hero(c, { x: 1700, y: 1012, s: 0.55, look: [1, -0.45], turn: 0.3, expr: t > T.sent + 0.3 ? 'happy' : 'neutral', blinks: [T.forSeven + 1.4, T.animatic + 0.6] });
        } },
      // ---------------------------------------------------------------- 8. the animatic became sixteen frames (blank: the shape of the sheet)
      { at: T.became, name: 'the animatic became a page of sixteen frames: blank, stamped with the times contact_sheet.py prints for 45 s', in: 'cut', push: { from: 1.0, to: 1.02, x: 1340, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          MK.nameChip(g, 'Seven Days of No', 400, 290, { px: 48, color: C.ORANGE });
          MK.withheld(g, 100, 360, 600, 250, { label: '45 s animatic', lockS: 0.62 });
          MKA.arrow(g, 730, 485, 845, 485, seg(t, T.became + 0.2, T.became + 0.6));
          MKJ.sheet(g, 870, 230, 950, { n: 16 * seg(t, T.became + 0.35, T.sixteen + 0.35), stamps: 16 * seg(t, T.sixteen - 0.2, T.frames16 + 0.6), px: 46 });
          hero(c, { x: 330, y: 1040, s: 0.38, face: 1, look: [1, -0.3], turn: 0.35, expr: t > T.frames16 ? 'happy' : 'neutral', blinks: [T.became + 1.2] });
        } },
      // ---------------------------------------------------------------- 9. the colours sampled; the look rebuilt in code
      // Seven Days of No's kit/pov.js, lines 31, 35 and 620 as committed; the teal goes into the hoodie of a frame its own code draws
      // (Q06 at "photo", rendered by tools/media/j.sh)
      { at: T.its, name: 'the colours sampled (kit/pov.js lines 31, 35, 620); the teal goes into the hoodie of a frame drawn by that code', in: 'cut', push: { from: 1.0, to: 1.02, x: 1300, y: 700 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          MKA.code(g, 80, 70, 1760, 300, { title: 'kit/pov.js', titlePx: 48, px: 34, lines: [
            { text: '31   // ==== palette (sampled from design/refs) and line widths', color: '#9AA6B6' },
            { text: "35       hoodie: '#3A8594', hoodieSh: '#2F7280',", px: 48, w: 800, lit: t > T.sampled + 0.2, color: '#E8ECF2' },
            { text: "620  // a run: long strides, a flight phase, … (the reference animatic's 0:26)", color: '#9AA6B6' }] });
          // the references, frosted; the eyedropper dips into them and carries the teal to a swatch
          MK.withheld(g, 100, 470, 330, 200, {});
          const sw = { x: 640, y: 590 }, dip = seg(t, T.its + 0.1, T.sampled - 0.15, 'inOutSine'), carry = seg(t, T.sampled - 0.05, T.sampled + 0.4, 'inOutCubic');
          const swK = seg(t, T.sampled + 0.3, T.sampled + 0.65), fly = seg(t, T.rebuilt + 0.05, T.rebuilt + 0.55, 'inOutCubic');
          if (carry < 1 || t < T.sampled + 0.9) {
            const dx = carry > 0 ? lerp(265, sw.x - 10, carry) : lerp(360, 265, dip), dy = carry > 0 ? lerp(560, sw.y - 40, carry) - Math.sin(carry * Math.PI) * 90 : lerp(420, 560, dip);
            g.save(); g.globalAlpha *= 1 - seg(t, T.sampled + 0.6, T.sampled + 0.9); MKJ.dropper(g, dx, dy, 0.8, { rot: 0.9, drop: t > T.sampled - 0.2 && swK < 1 ? C.TEAL : null }); g.restore();
          }
          MKJ.swatch(g, sw.x, sw.y, 70, C.TEAL, swK);   // the swatch keeps its colour; a copy of it flies
          if (swK > 0) text(g, '#3A8594', sw.x, 705, { px: 48, mono: true, w: 700, align: 'center', color: INK });
          // the frame drawn by that code, and the teal flying into its hoodie
          const P = { x: 880, y: 440, w: 900, h: 506 }, hood = [P.x + 0.398 * P.w, P.y + 0.507 * P.h];
          slideIn(g, t, T.look - 0.1, 160, 0, () => MK.screen(g, 'j_7d_photo', P.x, P.y, P.w, P.h, { style: 'print' }), 0.5);
          if (fly > 0 && fly < 1) { const x = lerp(sw.x, hood[0], fly), y = lerp(sw.y, hood[1], fly) - Math.sin(fly * Math.PI) * 160, r = lerp(70, 28, fly);
            rr(g, x - r, y - r, 2 * r, 2 * r, r * 0.3); fs(g, C.TEAL, 4.6); }
          const p = FILM.pop(t, T.rebuilt + 0.55, 0.4);
          if (p.on && t < T.rebuilt + 1.4) { const a = 1 - seg(t, T.rebuilt + 0.9, T.rebuilt + 1.4); g.save(); g.globalAlpha *= a; g.beginPath(); g.arc(hood[0], hood[1], 40 + 60 * p.s, 0, 7); g.lineWidth = 9; g.strokeStyle = C.GOLD; g.stroke(); g.restore(); }
          slideIn(g, t, T.code - 0.1, 0, 30, () => MK.chip(g, 'drawn in code', 420, 880, { px: 48, color: C.TEAL }));
        } },
      // ---------------------------------------------------------------- 10. the references are a target; the frame is redrawn
      { at: T.refs, name: 'the references are a target: the frosted card, a dotted line marked target, the frame redrawn (outline, then colour)', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.paper);
          MK.withheld(g, 100, 330, 780, 340, { label: '12 stills · 1 animatic', lockS: 0.7 });
          const PR = { x: 1100, y: 300, w: 720, h: 405 }, pin = seg(t, T.refs + 0.1, T.refs + 0.5, 'outCubic');
          g.save(); g.globalAlpha *= pin; g.translate((1 - pin) * 120, 0);
          rr(g, PR.x - 14, PR.y - 14, PR.w + 28, PR.h + 28, 8); fs(g, '#F3E3C8', 4.6); g.fillStyle = '#FFFFFF'; g.fillRect(PR.x, PR.y, PR.w, PR.h);
          const ink = seg(t, T.refs + 0.4, T.targets + 0.3, 'inOutSine'), col = seg(t, T.nothing - 0.1, T.picture + 0.2, 'inOutSine');
          if (ink > 0) { g.save(); g.beginPath(); g.rect(PR.x, PR.y, PR.w, PR.h * ink); g.clip(); MK.drawImg(g, MK.img.j_7d_photo_ink, PR.x, PR.y, PR.w, PR.h, 'cover'); g.restore(); }
          if (col > 0) { g.save(); g.beginPath(); g.rect(PR.x, PR.y, PR.w * col, PR.h); g.clip(); MK.drawImg(g, MK.img.j_7d_photo, PR.x, PR.y, PR.w, PR.h, 'cover'); g.restore();
            if (col < 1) line(g, PR.x + PR.w * col, PR.y, PR.x + PR.w * col, PR.y + PR.h, 6, C.ORANGE); }
          g.lineWidth = 2.6; g.strokeStyle = INK; g.strokeRect(PR.x, PR.y, PR.w, PR.h); g.restore();
          if (t > T.refs + 0.4) MK.chip(g, t < T.nothing - 0.1 ? 'outline' : 'colour', PR.x + PR.w / 2, 790, { px: 48, color: C.TEAL });
          // the dotted line from the drawing to what it aims at
          const dk = seg(t, T.targets - 0.35, T.targets + 0.05);
          if (dk > 0) { const x0 = PR.x - 28, x1 = lerp(x0, 900, dk); g.save(); g.setLineDash([16, 14]); line(g, x0, 500, x1, 500, 7, INK); g.restore();
            if (dk >= 1) { g.beginPath(); g.moveTo(896, 500); g.lineTo(926, 480); g.lineTo(926, 520); g.closePath(); fs(g, INK, 0); } }
          const p = FILM.pop(t, T.targets, 0.35);
          if (p.on) { g.save(); g.globalAlpha *= p.a; g.translate(990, 430); g.scale(p.s, p.s); MK.chip(g, 'target', 0, 0, { px: 48, color: C.ORANGE }); g.restore(); }
          hero(c, { x: 990, y: 1040, s: 0.42, face: 1, look: [1, -0.35], turn: 0.3, expr: t > T.nothing + 0.3 ? 'happy' : 'neutral', blinks: [T.refs + 1.6, T.picture] });
        } },
      // ---------------------------------------------------------------- 11. frames of other films: stopped at the repository and at a generator
      { at: T.others, name: 'a frame of another film (frosted) is stopped at the repository and at an image generator, and goes into a drawer kept outside git', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.cool);
          const bar1 = seg(t, T.stay + 0.2, T.repo + 0.05), bar2 = seg(t, T.never + 0.4, T.generator + 0.15);
          MKJ.box(g, 760, 330, 360, 300, { icon: (q, x, y) => MKA.icon(q, 'branch', x, y, 1.15), label: 'the repository', bar: bar1 });
          MKJ.box(g, 1380, 330, 360, 300, { icon: genIcon, label: 'image generator', bar: bar2, color: '#7E7096', face: '#6A5D82' });
          const op = seg(t, T.generator + 0.15, T.generator + 0.45) * (1 - seg(t, T.miss - 0.3, T.miss - 0.12));
          const dr = MKJ.drawer(g, 150, 700, 300, 200, { open: op, label: 'kept outside git' });
          // the card's path: to the repository and back, over to the generator and back, into the drawer
          const k1 = seg(t, T.stay - 0.15, T.stay + 0.4, 'inOutCubic'), b1 = seg(t, T.repo - 0.05, T.repo + 0.4, 'outCubic');
          const k2 = seg(t, T.never - 0.1, T.generator, 'inOutCubic'), b2 = seg(t, T.generator + 0.02, T.generator + 0.3, 'outCubic');
          const k3 = seg(t, T.generator + 0.32, T.miss - 0.3, 'inOutCubic');
          let x = 330, y = 480, s = 1;
          if (k1 > 0) x = lerp(330, 590, k1);
          if (b1 > 0) x = lerp(590, 440, b1);
          if (k2 > 0) { x = lerp(440, 1210, k2); y = 480 - Math.sin(k2 * Math.PI) * 330; }
          if (b2 > 0) { x = lerp(1210, 1120, b2); y = 480 + 50 * b2; }
          if (k3 > 0) { x = lerp(1120, dr.slot[0], k3); y = lerp(530, dr.slot[1] + 20, k3) - Math.sin(k3 * Math.PI) * 120; s = lerp(1, 0.35, k3); }
          slideIn(g, t, T.others, -200, 0, () => MKJ.frameCard(g, x, y, 300 * s, 190 * s, { rot: (k2 > 0 && k2 < 1 ? Math.sin(k2 * Math.PI) * -0.15 : 0), a: 1 - seg(k3, 0.85, 1) }));
          hero(c, { x: 1720, y: 1040, s: 0.4, look: [1, -0.2], turn: 0.3, pose: t > T.generator + 0.3 ? 'thumbs_up' : 'stand', expr: t > T.generator + 0.3 ? 'happy' : 'neutral', blinks: [T.others + 1.2] });
        } },
      // ---------------------------------------------------------------- 12. the miss: the study's light kept, its films' signatures struck
      // lesson 72 of My Name Is Oren: v2 kept the study's light plan but banned the films' signatures (saturated colour, teal against
      // orange, flat colour-shapes of light)
      { at: T.miss, name: 'the miss: the study\'s light kept in the prompt (v2), the films\' signatures struck from it', in: 'cut', push: { from: 1.0, to: 1.02, x: 1200, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG.mint);
          slideIn(g, t, T.miss - 0.05, -120, 0, () => MKJ.page(g, 90, 170, 780, 470, { title: 'STYLE STUDY', rowH: 110, px: 52,
            rows: [{ text: 'Light is a shape.', lit: t > T.light - 0.05 }, { text: 'Shadows have colour.' }, { text: '…' }] }));
          MKA.arrow(g, 890, 400, 985, 400, seg(t, T.once, T.once + 0.4));
          slideIn(g, t, T.once - 0.05, 0, -30, () => MK.nameChip(g, 'AI Film', 1425, 108, { px: 48, color: C.AIFILM }));
          const rk = i => seg(t, T.once + 0.1 + i * 0.22, T.once + 0.45 + i * 0.22);
          if (t > T.once - 0.1) slideIn(g, t, T.once - 0.1, 120, 0, () => MKJ.page(g, 1010, 170, 830, 586, { title: 'PROMPT v2', band: C.AIFILM, rowH: 110, px: 52, rows: [
            { text: "the study's light plan", k: rk(0), tick: seg(t, T.light, T.light + 0.4), lit: t > T.light },
            { text: 'saturated colour', k: rk(1), strike: seg(t, T.dropped, T.dropped + 0.35) },
            { text: 'teal against orange', k: rk(2), strike: seg(t, T.dropped + 0.3, T.dropped + 0.65) },
            { text: 'flat shapes of light', k: rk(3), strike: seg(t, T.dropped + 0.6, T.dropped + 0.95) }] }));
          slideIn(g, t, T.special - 0.1, 0, 30, () => MK.chip(g, 'their signatures', 1425, 820, { px: 48, color: C.RED }));
          hero(c, { x: 470, y: 1040, s: 0.42, face: 1, look: [1, -0.35], turn: 0.35, pose: t > T.dropped + 0.4 ? 'think' : 'stand', expr: t > T.dropped + 0.2 ? 'worried' : 'neutral', blinks: [T.miss + 1.2, T.special + 0.5] });
        } },
      // ---------------------------------------------------------------- 13. it came back a soft golden painting; asked again from the chair
      // the painting is drawn here (soft, warm, no hard shapes): it stands for what came back, it is not the generated picture
      { at: T.came, name: 'a soft golden painting came back (drawn here, not the generated picture); the cursor taps the chair and the request goes again', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const P = { x: 300, y: 140, w: 820, h: 461 }, dim = seg(t, T.again + 0.2, T.again + 0.8);
          slideIn(g, t, T.came - 0.05, 0, -40, () => { MKJ.painting(g, P.x, P.y, P.w, P.h); if (dim > 0) { g.save(); g.globalAlpha *= 0.45 * dim; g.fillStyle = C.WALL; g.fillRect(P.x - 16, P.y - 16, P.w + 32, P.h + 32); g.restore(); } }, 0.5);
          slideIn(g, t, T.came + 0.3, 0, 20, () => MK.chip(g, 'v2 · what came back', P.x + P.w / 2, 690, { px: 48, color: dim > 0.5 ? GREY : C.AIFILM }));
          const ch = MK.chair(g, 1450, 1012, 0.8, {});
          MK.cursorTap(g, ch.back[0] + 60, ch.back[1] + 10, t, T.asked, { hold: 1.0 });
          // the request, again: a note goes from the chair back to the work
          const k = seg(t, T.asked + 0.15, T.again + 0.45, 'inOutCubic');
          if (k > 0) {
            const x = lerp(ch.card[0], P.x + P.w - 40, k), y = lerp(ch.card[1], P.y + P.h - 30, k) - Math.sin(k * Math.PI) * 140;
            g.save(); g.translate(x, y); g.rotate(lerp(0.1, -0.08, k)); g.globalAlpha *= clamp(k * 4, 0, 1);
            rr(g, -130 + 10, -80 + 12, 260, 160, 12); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, -130, -80, 260, 160, 12); fs(g, '#FFF1B8', 4.6);
            g.beginPath(); g.arc(-62, 0, 34, -2.4, 2.0); g.lineWidth = 11; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = C.ORANGE; g.stroke();
            g.beginPath(); g.moveTo(-62 + 34 * Math.cos(2.0) - 14, 34 * Math.sin(2.0) - 4); g.lineTo(-62 + 34 * Math.cos(2.0) + 8, 34 * Math.sin(2.0) - 14); g.lineTo(-62 + 34 * Math.cos(2.0) + 6, 34 * Math.sin(2.0) + 12); g.closePath(); fs(g, C.ORANGE, 3);
            for (let i = 0; i < 3; i++) line(g, -6, -36 + i * 34, 96 - (i === 2 ? 40 : 0), -36 + i * 34, 7, 'rgba(28,28,28,0.55)');
            g.restore();
          }
          hero(c, { x: 1760, y: 1012, s: 0.5, look: [1, -0.3], turn: 0.3, expr: t > T.pleasant ? 'confused' : 'neutral', blinks: [T.came + 1.4, T.again + 0.5] });
        } },
      // ---------------------------------------------------------------- 14. numbers say what, not why; the chair decides
      { at: T.numbers, name: 'the numbers say what a style does: they dim on "not why", the why row is empty; the chair\'s tick', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const X = 100, Y = 140, Wd = 1060, Hd = 620, dim = seg(t, T.notWhy - 0.05, T.notWhy + 0.35);
          slideIn(g, t, T.numbers - 0.05, -100, 0, () => {
            MKJ.shadow(g, X, Y, Wd, Hd, 24, 0.16); rr(g, X, Y, Wd, Hd, 24); fs(g, '#FFFDF6', 4.6);
            MKA.counter(g, X + 60, Y + 110, { value: 334, k: 1, label: 'shots', px: 96 });
            MKA.counter(g, X + 60, Y + 250, { value: 2.4, k: 1, fmt: v => v.toFixed(1) + ' s', label: 'median shot', px: 96 });
            MKA.counter(g, X + 60, Y + 390, { value: 163, k: 1, label: 'words a minute', px: 96 });
            if (dim > 0) { g.save(); g.globalAlpha *= 0.62 * dim; g.fillStyle = '#FFFDF6'; g.fillRect(X + 20, Y + 40, Wd - 40, 420); g.restore(); }
          });
          slideIn(g, t, T.why - 0.05, 0, 24, () => { g.save(); g.setLineDash([16, 12]); rr(g, X + 40, Y + 480, Wd - 80, 100, 16); g.lineWidth = 4.6; g.strokeStyle = '#9AA3B2'; g.stroke(); g.restore();
            text(g, 'why?', X + 80, Y + 530, { px: 56, w: 900, color: GREY }); });
          MK.chair(g, 1450, 1012, 0.8, { tick: seg(t, T.decides, T.decides + 0.4) });
          hero(c, { x: 1760, y: 1012, s: 0.5, look: [1, t > T.decides - 0.3 ? 0 : -0.3], turn: 0.3, pose: t > T.decides + 0.3 ? 'thumbs_up' : 'stand', expr: t > T.decides + 0.2 ? 'happy' : 'neutral', blinks: [T.numbers + 1.3] });
        } },
      // ---------------------------------------------------------------- 15. to make your own: the handbook's research page; Copy this
      // the handbook (9 pages at this point of the film) opens on its research page: "Grammar, not content." (its line 46) and a
      // page of frames that slides off on "never to the frames"; the rows tick as the voice names them. The Copy card is an action the
      // voice does not say
      { at: T.own, name: 'the handbook\'s research page: the rows tick (the file, a page of frames, the counts, the style in words, build in code); Copy this', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const op = seg(t, T.own + 0.05, T.own + 0.75, 'inOutCubic'), off = seg(t, T.neverF - 0.05, T.neverF + 0.5, 'inCubic');
          const ROWS = [['the file', T.sendF], ['a page of frames', T.measure], ['the counts', T.measure + 0.45], ['the style, in words', T.write], ['build in code', T.build]];
          MK.book(g, 900, 430, 1.15, { open: op, pages: 9,
            left: (q, x, y, w, h) => {
              text(q, 'research', x + 44, y + 58, { px: 48, w: 900, color: C.TEAL_D });
              text(q, 'Grammar, not content.', x + 44, y + 128, { px: 44, w: 800, color: INK, maxW: w - 70 });
              if (off < 1) { q.save(); q.globalAlpha *= 1 - off; q.translate(-420 * off, 0); MKJ.sheet(q, x + 44, y + 196, 300, { stamps: 0 }); q.restore(); }
            },
            right: (q, x, y, w, h) => {
              ROWS.forEach(([s, t0], i) => { const ry = y + 70 + i * 66, lit = i === 4 && t > t0;
                if (lit) { rr(q, x + 22, ry - 30, w - 44, 60, 10); q.fillStyle = '#FFE3B8'; q.fill(); q.lineWidth = 3; q.strokeStyle = C.ORANGE; q.stroke(); }
                text(q, s, x + 44, ry, { px: 42, w: lit ? 900 : 800, color: '#2D3340' });
                MKA.tick(q, x + w - 64, ry, 0.85, seg(t, t0 + 0.05, t0 + 0.4)); });
            } });
          MK.copyCard(c, 'Borrow the method, never the frame.', T.copy, T.watches);
          c.reset();
          hero(c, { x: 1750, y: 1012, s: 0.5, look: [1, -0.15], turn: 0.3, pose: t > T.build && t < T.copy ? 'point' : 'stand', expr: t > T.copy ? 'happy' : 'neutral', blinks: [T.own + 1.5, T.write + 0.5, T.copy + 1.6] });
        } },
      // ---------------------------------------------------------------- 16. back at the desk: the sheet glows; the glow goes to the headphones
      // chapter 17 opens next on the studio with the earshot headphones (its wipe), so the last thing lit here is them
      { at: T.watches, name: 'back at chapter 1\'s desk: the contact sheet glows on "watches", the glow passes to the earshot headphones on "listens"', in: 'cut', push: { from: 1.0, to: 1.05, x: 1040, y: 690 },
        draw(c) {
          const g = c.g, t = c.t, D = MKA.DESK;
          const glow = seg(t, T.watchesW - 0.15, T.watchesW + 0.4) * (1 - seg(t, T.listens - 0.1, T.listensW + 0.2)), ph = seg(t, T.listensW - 0.15, T.listensW + 0.4);
          const lookPh = seg(t, T.listens - 0.2, T.listensW);
          MKA.deskScene(c, { sheet: 1, phones: 1, book: 1, hero: { expr: 'happy', look: [1, lerp(0.25, 0.1, lookPh)], turn: lerp(0.35, 0.5, lookPh), blinks: [T.watches + 1.2] } });
          const sh = MKA.sheet && MK.img.a_sheet ? D.sheet.w * MK.img.a_sheet.height / MK.img.a_sheet.width : D.sheet.w * 810 / 1920, m = D.sheet.w * 0.04;
          MKJ.glow(g, D.sheet.x - m, D.sheet.y - m, D.sheet.w + 2 * m, sh + 2 * m, glow, { r: 60 });
          // the light travels from the sheet to the headphones
          const tr = seg(t, T.listens - 0.25, T.listensW + 0.1, 'inOutSine');
          if (tr > 0 && tr < 1) { const x = lerp(D.sheet.x + D.sheet.w / 2, D.phones.x, tr), y = lerp(D.sheet.y + sh / 2, D.phones.y - 30, tr) - Math.sin(tr * Math.PI) * 150; MKJ.halo(g, x, y, 90, 1); }
          MKJ.halo(g, D.phones.x, D.phones.y - 20, 240, ph);
        } },
    ],
  });
})();
