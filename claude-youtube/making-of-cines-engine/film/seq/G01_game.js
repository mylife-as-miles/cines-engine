/* G01 · A GAME TRAILER IN CODE ("The same engine also makes films for games" to "never to a time."; script: design/SCRIPT_C23.md)
   It opens inside a game: a game drawn in the kit's style (MKF.gameScene: a castle at dusk, a health bar, a minimap; it
   stands for "a game", never the Crownfall village, whose picture is private), and a viewfinder closes on it at "films for
   games". Then the opening film's title arriving (a real clip, picture only). Two ways to get a game's picture: a
   viewfinder round a game window, a pen nib over a canvas. Way one, shot inside the game: on a monitor, the drawn game
   running, a film camera lowered into it on a hook; that film's own title layer (rendered from its code) as an inset; 900
   frames, 30 fps, 30 s; the hook's loop (clock, pose, the game draws, take the frame) and the two quick-look commands. The
   one true trailer: an empty slate, a fast clock, 75 s; the small machine with no graphics card, 174 MB to load, 1.5 frames
   a second, about 1,800 frames; a stills trailer behind a frosted pane and a padlock (none of it is in the repository, so
   nothing of it is shown or re-created); in the studio, the author's note for moving footage rises from the author's chair
   and goes to the laptop; the Claude Game folder list with no trailer in it. Way two, drawn in code: the opening film
   moving (the First-Born scene, picture only), 4:01. Then its steps on a rail: the script as data (script.json, L01, L09's
   "say"); Kokoro's takes and the cut tightened from 5:07 to 3:49; build_timeline.js laying every take on a ruler (real
   placements); the kit, and a scene the film draws from it (Scene 3's tapestry) filling a web canvas; one file a scene and
   K.cue('L19') threaded to line L19 and its picture; George's take of L19 sent with its neighbours; the rebuild that slides
   every block to 4:01; the mix lanes with
   the author's two tracks dipping under the voice; thirty-three effects that crowd the lane until the author's verdict (a
   note from the author's chair: fewer, quieter) lands and they fall away, leaving the eight written in code; the windowless
   render, 5,794 frames. Copy this: the line slides, the picture follows.
   No frame of the game's village, of the House Ealdholt trailer, of the painted world map or of the map traced from it;
   Crownfall's music is never heard (its two tracks are named; its clips are picture only). The author is never drawn: their
   acts land on their chair; the hero only watches, points and reacts. Cuts inside the chapter (the orange wipe only into
   its card). Standards (film/mk.js): the one studio, the chair, '$' for a shell command, moving clips on the monitor, stills
   as cream prints. Facts: research/06_crownfall_game.md. */
(function () {
  'use strict';
  const START = FILM.W('The same engine also makes');
  const { W, Wend } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const C = MKF.C, text = MKD.text, rr = MKD.rr, fs = MKD.fs, line = MKD.line, slideIn = MKD.slideIn;
  MK.add((() => {
    const m = { f_title: 'out/media/f/f_title.jpg', f_title_in: 'out/media/f/f_title_in.jpg', f_title_hold: 'out/media/f/f_title_hold.jpg', f_firstborn_in: 'out/media/f/f_firstborn_in.jpg', f_triptych: 'out/media/f/f_triptych.jpg',
      f_chess: 'out/media/f/f_chess.jpg', f_burn: 'out/media/f/f_burn.jpg', f_kit: 'out/media/f/f_kit.jpg', f_tapestry: 'out/media/f/f_tapestry.jpg', f_s6_strip: 'out/media/f/f_s6_strip.jpg',
      f_shipped: 'out/media/f/f_shipped_roundels.jpg', f_wf_L19: 'out/media/f/f_wf_L19.png' };
    ['25.6', '26.8', '27.4', '28.2'].forEach(n => { m['f_etitle_' + n] = 'out/media/f/f_etitle_' + n + '.jpg'; });
    for (let i = 1; i <= 33; i++) { const n = 'f_wf_E' + String(i).padStart(2, '0'); m[n] = 'out/media/f/' + n + '.png'; }
    ['pen', 'tear', 'crack', 'shatter', 'boom', 'wind', 'fire', 'swell'].forEach(n => { m['f_wf_code_' + n] = 'out/media/f/f_wf_code_' + n + '.png'; });
    return m;
  })());
  // two silent clips rendered from the opening film's own code on origin/main (tools/media/f.sh): 228-232 s and 88-94 s
  MK.addClips({ f_title_v: { src: 'out/media/f/f_title.mp4' }, f_firstborn_v: { src: 'out/media/f/f_firstborn.mp4' } });

  const T = {
    a: START, also: W('also makes'), films: W('films for games'),
    osita: W('is Ositas game'),          // "Crownfall" is heard as two words (WORDS_DIFF.md): the anchor is the next plain word
    its: W('Its films get'), two: W('two ways'),
    one: W('One film is shot'), shot: W('shot inside'), inside: W('inside the game'),
    hook: W('A hook sets'), camera: W('the camera and'), clock: W('the clock and'), draws: W('game draws'), every: W('every frame'),
    true1: W('The one true'), fast: W('wanted fast'),
    nocard: W('With no graphics'), machine: W('machine drew'), half: W('one and a half'), second: W('frames a second'),
    shipped: W('So what shipped'), shippedW: W('shipped was'), stills: W('made of stills'),
    asked: W('Osita then asked'), moving: W('real moving footage'),
    neither: W('Neither trailer'), repo: W('our repository'), wont: W('you wont see'),
    other: W('The other way'), incode: W('picture in code'), opening: W('opening film'),
    first: W('First write the script'), data: W('as data'), numbered: W('every line numbered'),
    kokoro: W('Voice it with'), free: W('a free local'), local: W('local voice'), tighten: W('Tighten the words'), nothing: W('costs nothing'),
    tool: W('A tool reads'), each: W('each takes length'), writes: W('writes the timeline'), noline: W('No lines time'), typed: W('typed by hand'),
    canvas: W('Claude draws on'), web: W('web canvas'), file: W('one file per scene'), beat: W('every beat tied'), line: W('narration line'),
    next: W('Next a paid'), paid: W('paid'), george: W('called George'), reads: W('reads the final'),
    rebuild: W('Rebuild the timeline'), whole: W('the whole film'),
    music: W('The music is'), own: W('own from'), soundtrack: W('soundtrack'),
    made: W('Claude made'), effects: W('sound effects'), found: W('found them'), many: W('too many'), loud: W('too loud'),
    ships: W('The game ships'), earlier: W('earlier cut'), eight: W('eight sounds'), written: W('written in code'),
    last: W('Last a browser'), browser: W('a browser with'), nowin: W('no window'), renders: W('renders every frame'),
    copy: W('Copy this'), voice: W('voice first'), tie: W('Tie every picture'), spoken: W('spoken line'), never: W('never to a time'),
  };
  T.itself = W('itself', { after: T.rebuild });
  T.title = T.osita - 0.3;                                   // the cut onto the title clip, as the line starts
  T.end = FILM.W('Mostly Claude listens', { after: START });
  T.lastWord = Wend('never to a time');                     // the chapter's last word: the Copy-this card ends with it

  const BG = '#F4C98E', LAV = '#D9C6E8', MINT = '#BFD9D6', SAND = '#E3D3C3', DARK = '#262A31';
  // the studio's monitor for the title clip (16:9), and a stand from it to the floor
  const TITLE_R = [110, 64, 1328, 747], FB_R = [100, 96, 1232, 693];   // and the opening film's First-Born clip
  function monitorStand(g, R, floorY) {
    const cx = R[0] + R[2] / 2, y0 = R[1] + R[3] + 20;
    MKD.poly(g, [cx - 44, y0, cx + 44, y0, cx + 60, floorY - 14, cx - 60, floorY - 14]); fs(g, '#4A4F59', 3.4);
    rr(g, cx - 170, floorY - 22, 340, 26, 10); fs(g, '#3D414A', 3.4);
  }
  // a monitor round the screen R, on a short stand to footY (the game runs on it)
  function monitorFrame(g, R, footY) {
    const [x, y, w, h] = R, b = 22, cx = x + w / 2;
    MKD.poly(g, [cx - 50, y + h + b - 4, cx + 50, y + h + b - 4, cx + 66, footY - 16, cx - 66, footY - 16]); fs(g, '#4A4F59', 3.4);
    rr(g, cx - 190, footY - 24, 380, 28, 10); fs(g, '#3D414A', 3.4);
    rr(g, x - b + 10, y - b + 12, w + 2 * b, h + 2 * b, 24); g.fillStyle = 'rgba(0,0,0,0.35)'; g.fill();
    rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 24); fs(g, '#1F232B', 4.6);
  }
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  // the author's chair (the author is never drawn): the film's one chair (film/mk.js); its name is lettered only at C05 and C17
  const authorChair = (g, x, y, s) => MK.chair(g, x, y, s, {});
  const chipIn = (g, t, t0, s, x, y, o) => slideIn(g, t, t0, (o && o.dx) || 0, (o && o.dy) == null ? 30 : o.dy, () => MK.chip(g, s, x, y, Object.assign({ px: 48 }, o || {})));

  // ---------------------------------------------------------------- the two ways' panels (no words)
  const PL = [110, 470, 700, 480], PR = [1110, 470, 700, 480];
  function panel(g, R, k, fill, body) {
    if (k <= 0) return; const [x, y, w, h] = R, ww = w * k, x0 = x + (w - ww) / 2;
    g.save(); rr(g, x0 + 12, y + 14, ww, h, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x0, y, ww, h, 22); fs(g, fill, 4.6); g.save(); rr(g, x0, y, ww, h, 22); g.clip(); body(x, y, w, h); g.restore(); rr(g, x0, y, ww, h, 22); fs(g, null, 4.6); g.restore();
  }
  // a viewfinder round a small game window (a game drawn in the kit's style, never Crownfall's own picture)
  const panelCam = (g, R, k, t) => panel(g, R, k, '#3A3F48', (x, y, w, h) => {
    MKF.gameWindow(g, x + w * 0.2, y + h * 0.2, w * 0.6, h * 0.6, { shift: t * 14 });
    MKF.brackets(g, x + w * 0.09, y + h * 0.1, w * 0.82, h * 0.8, { rec: Math.floor(t * 2) % 2, len: Math.min(70, w * 0.1) });
  });
  // a pen nib over a canvas, drawing (sk 0..1 of the stroke)
  const panelPen = (g, R, k, sk) => panel(g, R, k, '#F3E3C8', (x, y, w, h) => {
    rr(g, x + w * 0.08, y + h * 0.11, w * 0.84, h * 0.78, 8); fs(g, '#FFFDF6', 4);
    const p = MKF.inkStroke(g, x + w * 0.17, y + h * 0.58, w * 0.56, h * 0.13, sk, { lw: Math.max(8, h * 0.03) });
    MKF.nib(g, p[0], p[1], h / 620, 0.62);
  });

  // ---------------------------------------------------------------- the script as data (narration/script.json, as committed)
  const SCRIPT = [
    ['L01', 1, 'Every kingdom remembers the Hollow King.'], ['L02', 1, 'Some call him the last true sovereign.'],
    ['L03', 1, 'Every chronicle speaks of his disappearance.', '"cut": true'], ['L04', 1, 'No tomb was found. No successor was acknowledged.'],
    ['L05', 1, 'In his silence, men began to claim what had been his.', '"pause": 0.9'], ['L06', 2, 'Thirty-three years ago, the Sovereign Crown shattered.'],
    ['L07', 2, 'The world was divided by ash, ambition and the shards of a broken power.'], ['L08', 2, 'The Scavenger Wars followed.'],
    ['L09', 2, 'Four great powers endured. Korvenia. Solforiz. Kwind-09.', '"say": "Four great powers endured. Korvenia. Solforiz. Kwind Oh-Nine."'],
    ['L10', 2, 'And Aethelgard.', '"say": "And Ethelgard."'],
  ];
  // the file's lines, soft-wrapped at the editor's width (a hanging indent marks a wrapped line)
  const JSON_LINES = (() => {
    const out = [], COLS = 53, wrap = (s, col, tag) => { const words = s.split(' '); let cur = '  '; const rows = [];
      for (const wd of words) { const tr = cur.trim() ? cur + ' ' + wd : cur + wd; if (tr.length > COLS && cur.trim()) { rows.push(cur); cur = '      ' + wd; } else cur = tr; } rows.push(cur);
      rows.forEach(r => out.push({ text: r, color: col, tag })); };
    SCRIPT.forEach(([id, sc, tx, extra]) => {
      out.push({ text: '{', color: '#8A93A3' }); out.push({ text: '  "id": "' + id + '",', color: '#F2C37A', w: 700, tag: 'id' + id });
      out.push({ text: '  "scene": ' + sc + ',', color: '#B9C3D0' }); wrap('"text": "' + tx + '"' + (extra ? ',' : ''), '#E8ECF2', 'text' + id);
      if (extra) wrap(extra, id === 'L09' ? '#FFFFFF' : '#B9C3D0', 'extra' + id); out.push({ text: '},', color: '#8A93A3' });
    });
    return out;
  })();
  const SAY_AT = JSON_LINES.findIndex(l => l.tag === 'extraL09'), SAY_N = JSON_LINES.filter(l => l.tag === 'extraL09').length;

  // the first takes of the working voice, as narration/working/lines.json holds them (seconds)
  const TAKES = [['L01', 2.505], ['L02', 2.142], ['L04', 3.13], ['L05', 3.088], ['L06', 2.94]];
  const FOLDERS = ['crownfall-intro', 'crownfall-prologue', 'crownfall-arena-skies', 'crownfall-credits', 'crownfall-ealdholt-opening'];   // claude-game/README.md, in its order
  const CODE8 = ['pen', 'tear', 'crack', 'shatter', 'boom', 'wind', 'fire', 'swell'];
  const NEIGH = { L17: 'But each believed the others unworthy of ruling it.', L18: 'Long before the fortresses, the First-Born haunted these lands.',
    L19: 'Whole settlements vanished beneath their wings.', L20: 'Then one Great House proclaimed it could master them.' };
  // a line of text cut short with an ellipsis at maxW (a neighbour line shown as context)
  function clipText(g, s, x, y, maxW, o) {
    g.save(); g.font = (o.weight || 800) + ' ' + o.px + 'px ' + MKD.FONT; let out = s; if (g.measureText(s).width > maxW) { while (out.length > 4 && g.measureText(out + '…').width > maxW) out = out.slice(0, -1); out = out.replace(/[ ,.]+$/, '') + '…'; } g.restore();
    text(g, out, x, y, o);
  }

  // the lanes of the mix: where they sit in the three shots that show them
  const LX = 330, LW = 1290;
  function laneLabel(g, s, y, col) { text(g, s, 80, y, { px: 48, weight: 900, color: col || C.INK }); }

  FILM.seq({
    id: 'G01', title: 'A game trailer in code', chapter: 'A game trailer in code', from: T.a, bg: BG,
    sound(S) {
      S.cue('camera_shutter', T.films + 0.35, { x: 960 }); S.cue('click', T.shot + 0.5, { x: 960 });
      S.cue('clap', T.true1 + 0.34, { x: 620 }); S.cue('clock_spin', T.fast - 0.2, { x: 1420 });
      S.cue('power_down', T.nocard + 0.3, { x: 420 }); S.cue('wrong', T.half + 0.15, { x: 940 });
      S.cue('page_flip', T.asked + 0.3, { x: 1330 }); S.cue('typing', T.kokoro + 0.1, { x: 700 });
      S.cue('page_flip', T.found + 0.05, { x: 1250 });
      S.cue('whoosh_2', T.whole + 0.45, { x: 960 }); S.cue('pile_topple', T.loud + 0.5, { x: 960 });
      S.cue('ding', T.eight + 0.1, { x: 900 }); S.cue('found', T.copy - 0.45, { x: 1600 }); S.cue('thud', T.copy + 0.3, { x: 700 });
    },
    shots: [
      // ---------------------------------------------------------------- C23_01 a game, running; a viewfinder closes on it
      { at: T.a, name: 'a game, running (drawn in the kit\'s style: a castle at dusk, a health bar, a minimap); the in-game camera drifts in; at "films for games" a viewfinder closes on it and records', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t;
          MKF.gameScene(g, 0, 0, 1920, 1080, { pan: (t - T.a) * 46, t, zoom: 1 + 0.1 * seg(t, T.a, T.title, 'inOutCubic'), pad: 0.13, r: 0 });
          c.screen();
          const k = seg(t, T.films - 0.05, T.films + 0.35, 'outCubic');
          if (k > 0) { const m = lerp(-60, 70, k); g.save(); g.globalAlpha *= clamp(k * 3, 0, 1);
            MKF.brackets(g, m, m, 1920 - 2 * m, 1080 - 2 * m, { cross: false, len: 120, lw: 10, rec: t > T.films + 0.35 ? (Math.floor((t - T.films - 0.35) * 2.5) % 2 ? 0 : 1) : null }); g.restore(); }
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'A game trailer in code');
        } },
      // ---------------------------------------------------------------- C23_02 the title arriving (a real clip, picture only)
      { at: T.title, name: 'inside, in the studio: the opening film\'s title arrives on the monitor (clip, picture only)', in: { type: 'cut' },
        clips: [{ name: 'f_title_v', rect: TITLE_R, srcIn: 1.2, audio: false }],          // from CROWN building to the whole title
        draw(c) {
          const g = c.g; MK.room(c); monitorStand(g, TITLE_R, MK.ROOM.floorY);
          MKA.clipStill(c, c.shot.clips[0], 'f_title_in', { bezel: 'monitor' });
          MK.chip(g, 'CROWNFALL · the opening film', TITLE_R[0] + TITLE_R[2] / 2, 985, { px: 48, color: C.VIOLET });
          hero(c, { x: 1730, y: 1012, s: 0.66, look: [1, -0.45], turn: 0.4, expr: 'happy', blinks: [T.title + 1.1] });
        } },
      { at: T.its, name: 'the title holds, small; two panels open: a viewfinder round a game window, a pen nib over a canvas', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 640 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          // the studio fades to the plain wall while the monitor's last frame (the whole title, f_title_hold) shrinks to the top
          const u = seg(t, T.its, T.its + 0.5, 'inOutCubic'); if (u < 1) { g.save(); g.globalAlpha *= 1 - u; MK.room(c); monitorStand(g, TITLE_R, MK.ROOM.floorY); g.restore(); }
          // the fork from the title to the two ways
          const fk = seg(t, T.its + 0.45, T.two + 0.1);
          if (fk > 0) for (const tx of [460, 1460]) { for (const [lw, col] of [[14, C.INK], [7, C.VIOLET]]) { g.beginPath(); g.moveTo(960, 404); const ex = lerp(960, tx, fk), ey = lerp(404, 470, fk); g.bezierCurveTo(960, 404 + 60 * fk, ex, ey - 70 * fk, ex, ey); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); } }
          MK.screen(g, 'f_title_hold', lerp(TITLE_R[0], 690, u), lerp(TITLE_R[1], 76, u), lerp(TITLE_R[2], 540, u), lerp(TITLE_R[3], 304, u), { style: 'monitor' });
          panelCam(g, PL, seg(t, T.two - 0.35, T.two + 0.05, 'outCubic'), t);
          panelPen(g, PR, seg(t, T.two - 0.1, T.two + 0.3, 'outCubic'), seg(t, T.two + 0.2, T.one - 0.1));
          const right = t > T.two + 0.3;
          hero(c, { x: 960, y: 1044, s: 0.5, face: right ? 1 : -1, look: t < T.two - 0.3 ? [0, -0.8] : [1, -0.1], turn: t < T.two - 0.3 ? 0 : 0.55, pose: 'think', blinks: [T.its + 0.7] });
        } },
      // ---------------------------------------------------------------- C23_03 way one: shot inside the game
      { at: T.one, name: 'shot inside the game: on a monitor, the game running (drawn, never Crownfall\'s private village); at "shot" a film camera is lowered into it on a hook and records; that film\'s own title layer as an inset; 900 frames, 30 fps, 30 s', in: { type: 'iris', x: 460, y: 710, dur: 0.45 }, push: { from: 1.0, to: 1.02, x: 700, y: 430 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DARK);
          const R = [100, 104, 1150, 647];
          monitorFrame(g, R, 880);
          MKF.gameScene(g, R[0], R[1], R[2], R[3], { pan: 120 + (t - T.one) * 36, t, pad: 0.07 });
          rr(g, R[0], R[1], R[2], R[3], 6); fs(g, null, 3.4);
          // the camera goes in: a cable from above, through the monitor's top into the game; a hook; the camera on a sling
          const drop = seg(t, T.shot - 0.05, T.shot + 0.5, 'outBack'), sw = 9 * Math.sin((t - T.shot) * 2.8) * (1 - seg(t, T.shot + 0.5, T.hook));
          if (drop > 0) {
            const cs = 0.95, cy = lerp(-160, 372, drop), hx = 968 + sw, hs = 1.15, hy = cy - 112 * cs - 58 * hs, lowX = hx - 16 * hs, lowY = hy + 50 * hs, cx = lowX;
            line(g, 968, -20, hx, hy - 10 * hs, 13, C.INK); line(g, 968, -20, hx, hy - 10 * hs, 6, '#8A909C');
            for (const sx of [-74, 70]) { line(g, lowX, lowY, cx + sx * cs, cy - 36 * cs, 9, C.INK); line(g, lowX, lowY, cx + sx * cs, cy - 36 * cs, 4, '#8A909C'); }
            MKF.hook(g, hx, hy, hs, { rot: 0 });
            MKF.movieCam(g, cx, cy, cs, { face: -1, rec: t > T.shot + 0.5 ? (Math.floor((t - T.shot - 0.5) * 2.5) % 2 ? 0 : 1) : 0 });
          }
          // that film's own title layer, laid over what the camera took: an inset, four moments of it, in order
          const t0 = T.inside + 0.3, FR = [['f_etitle_25.6', t0], ['f_etitle_26.8', t0 + 0.35], ['f_etitle_27.4', t0 + 0.7], ['f_etitle_28.2', t0 + 1.05]];
          slideIn(g, t, t0 - 0.05, 60, 40, () => {
            const x = 1090, y = 604, w = 512, h = 288; rr(g, x + 12, y + 14, w, h, 10); g.fillStyle = 'rgba(0,0,0,0.4)'; g.fill(); rr(g, x - 10, y - 10, w + 20, h + 20, 10); fs(g, '#F3E3C8', 4.6);
            g.fillStyle = '#0E100F'; g.fillRect(x, y, w, h);
            FR.forEach(([n, at]) => { const a = seg(t, at, at + 0.3); if (a > 0) { g.save(); g.globalAlpha *= a; MK.drawImg(g, MK.img[n], x, y, w, h, 'cover'); g.restore(); } });
            g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = C.INK; g.stroke();
            MK.chip(g, 'its title layer', x + w / 2, 952, { px: 48, color: C.VIOLET });
          });
          // the counters
          [['900', 'frames', T.one + 0.5], ['30', 'fps', T.one + 0.8], ['30', 's', T.one + 1.1]].forEach(([n, unit, at], i) => slideIn(g, t, at, 80, 0, () => {
            const y = 96 + i * 166; MKD.card(g, 1400, y, 430, 146, {});
            const v = i === 0 ? String(Math.round(900 * seg(t, at, at + 0.6, 'outCubic'))) : n;
            const w = text(g, v, 1430, y + 76, { px: 100, weight: 900, color: C.VIOLET_D }); text(g, unit, 1430 + (i === 0 ? 178 : w) + 18, y + 88, { px: 50, weight: 800, color: '#4A4F59' });
          }));
          hero(c, { x: 1730, y: 1044, s: 0.42, look: [1, -0.5], turn: 0.4, expr: t > T.shot + 0.5 ? 'happy' : 'neutral', blinks: [T.one + 1.3] });
        } },
      // ---------------------------------------------------------------- C23_04 the hook's loop
      { at: T.hook, name: 'the hook: clock( ), pose( ), the game draws, take the frame, 1 to 900; the quick-look commands typed', in: 'cut', push: { from: 1.0, to: 1.03, x: 760, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          const BW = 400, BH = 124, B = [[110, 170, 'clock( )', true], [1010, 170, 'pose( )', true], [1010, 420, 'the game draws', false], [110, 420, 'take the frame', false]];
          const run = seg(t, T.every + 0.5, T.true1 - 0.3), frame = run <= 0 ? 1 : Math.max(1, Math.round(900 * Math.pow(run, 2.4)));
          // the voice names them first (the camera is pose, then the clock, the game draws, every frame); then the loop runs
          let lit = t >= T.every ? 3 : t >= T.draws ? 2 : t >= T.clock ? 0 : t >= T.camera ? 1 : -1;
          if (run > 0 && run < 1) lit = Math.floor(70 * Math.pow(run, 1.6)) % 4; else if (run >= 1) lit = 3;
          line(g, 130, 130, 1390, 130, 5, C.INK); line(g, 130, 130, 130, 156, 5, C.INK); line(g, 1390, 130, 1390, 156, 5, C.INK);
          MK.chip(g, 'THE HOOK', 760, 122, { px: 48, color: C.VIOLET });
          const AR = [[520, 232, 1000, 232], [1210, 302, 1210, 412], [1000, 482, 520, 482], [310, 412, 310, 302]];
          AR.forEach(([x0, y0, x1, y1], i) => MKD.arrow(g, x0, y0, x1, y1, { color: lit === i ? C.ORANGE : C.VIOLET, lw: 9, head: 30 }));
          B.forEach(([x, y, s, mono], i) => MKF.box(g, x, y, BW, BH, s, { lit: lit === i ? 1 : 0, mono, px: mono ? 52 : 48 }));
          text(g, 'frame', 760, 298, { px: 48, weight: 800, color: '#5E4692', align: 'center' });
          text(g, frame.toLocaleString('en-GB'), 760, 368, { px: 104, weight: 900, color: C.INK, align: 'center' });
          text(g, 'of 900', 760, 436, { px: 48, weight: 800, color: '#5E4692', align: 'center' });
          // a quick look first: every fifth frame, then a contact sheet of them (the --step 5 row lit once it is typed)
          chipIn(g, t, T.clock + 0.05, 'a quick look first: every fifth frame', 80, 604, { color: C.SLATE, align: 'left', dy: 20 });
          MKD.term(g, 80, 652, 1480, 330, { t, px: 44, rows: [
            { who: 'shell', text: 'node tools/shoot.mjs --out out/look --step 5', at: T.clock + 0.25, cps: 58, lit: t > T.clock + 1.15 },
            { who: 'shell', text: 'node tools/sheet.mjs out/look out/look.jpg', at: T.draws + 0.35, cps: 70 },
            { text: '\u00a0\u00a0--cols 8 --w 320', at: T.draws + 0.35 + 44 / 70, color: '#E8ECF2' } ] });
          hero(c, { x: 1730, y: 1044, s: 0.58, look: t > T.draws + 0.3 ? [1, 0.25] : [1, -0.55], turn: 0.4, pose: t > T.every ? 'point' : 'stand', blinks: [T.hook + 1.2, T.draws + 0.2] });
        } },
      // ---------------------------------------------------------------- C23_05 the one true trailer, wanted fast
      { at: T.true1, name: 'an empty trailer slate, 75 s; a clock with fast hands', in: 'cut', push: { from: 1.0, to: 1.04, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const r = MKF.slate(g, 130, 270, 1000, 650, { clap: (1 - seg(t, T.true1 + 0.22, T.true1 + 0.36, 'inCubic')) * 0.5, fields: ['TRAILER', '75 s'] }); MKF.emptyScreen(g, r);
          MKF.clockFace(g, 1400, 440, 190, { a: (t - T.true1) * 1.5 + 0.1, fast: seg(t, T.true1 + 0.3, T.fast) });
          hero(c, { x: 1740, y: 1044, s: 0.56, look: [1, -0.75], turn: 0.35, pose: 'think', expr: t > T.fast ? 'surprised' : 'neutral', blinks: [T.true1 + 0.9] });
        } },
      // ---------------------------------------------------------------- C23_06 no graphics card: 1.5 frames a second
      { at: T.nocard, name: 'the small machine, its graphics slot empty: 174 MB to load, 1.5 frames a second, a screenshot timing out, about 1,800 frames for 75 s; the flags', in: 'cut', push: { from: 1.0, to: 1.02, x: 1000, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          const pul = 0.5 + 0.5 * Math.sin((t - T.nocard) * 8);
          MKA.machine(g, 420, 370, 0.85, { t, busy: t > T.machine, hlSlot: t < T.machine + 0.3 ? pul : 0.35 });
          chipIn(g, t, T.nocard + 0.2, 'no graphics card', 418, 476, { color: C.RED });            // on the empty slot
          // the browser's launch flags: draw on the processor (swiftshader), lit once all three are in
          chipIn(g, t, T.nocard + 0.35, 'launch flags', 80, 650, { color: C.SLATE, align: 'left', dy: 20 });
          MKD.term(g, 80, 692, 790, 300, { t, px: 44, rows: [{ text: '--use-angle=swiftshader', at: T.nocard + 0.5, color: '#E8ECF2', lit: t > T.nocard + 1.2 }, { text: '--enable-unsafe-swiftshader', at: T.nocard + 0.75, color: '#E8ECF2' }, { text: '--ignore-gpu-blocklist', at: T.nocard + 1.0, color: '#E8ECF2' }] });
          // loading
          MKD.card(g, 890, 120, 950, 176, {});
          text(g, '174 MB to load', 920, 172, { px: 52, weight: 900 }); text(g, 'about 3 min', 1810, 172, { px: 48, weight: 800, color: '#4A4F59', align: 'right' });
          const lk = seg(t, T.nocard + 0.3, T.machine + 0.2); rr(g, 920, 220, 890, 44, 22); fs(g, '#E7ECEF', 3.4); if (lk > 0.03) { rr(g, 920, 220, 890 * lk, 44, 22); fs(g, C.TEAL, 3.4); }
          // the crawl: one frame every two thirds of a second, in real time
          const nF = t < T.machine ? 0 : Math.floor((t - T.machine) * 1.5) + 1;
          for (let i = 0; i < 6; i++) { const x = 890 + i * 160, y = 350; if (i < nF) { MKF.gameScene(g, x, y, 144, 86, { pan: 40 + i * 70, hud: false, r: 8 }); rr(g, x, y, 144, 86, 8); fs(g, null, 3.4); } else { g.save(); g.setLineDash([12, 10]); rr(g, x, y, 144, 86, 8); g.lineWidth = 4; g.strokeStyle = 'rgba(28,28,28,0.4)'; g.stroke(); g.restore(); } }
          slideIn(g, t, T.machine + 0.1, 0, 30, () => { const w = MK.bigText(g, '1.5', 1000, 590, { px: 132, color: '#FFE08A' }); text(g, 'frames a second', 1130, 552, { px: 56, weight: 900 }); });
          slideIn(g, t, T.half + 0.1, 40, 0, () => { MKF.camIcon(g, 950, 712, 0.8, { cross: seg(t, T.half + 0.3, T.half + 0.5) }); text(g, 'screenshot timed out', 1040, 716, { px: 48, weight: 900, color: C.RED }); });
          slideIn(g, t, T.second, 0, 30, () => { MKD.card(g, 890, 820, 950, 124, { fill: '#FFF3C4' }); text(g, 'about 1,800 frames for 75 s', 1365, 884, { px: 54, weight: 900, align: 'center' }); });
        } },
      // ---------------------------------------------------------------- C23_07 what shipped: a trailer made of stills (blank cards only)
      { at: T.shipped, name: 'the slate fills with pale blank frames drifting in slow zooms and crossfading, under a frosted pane and a padlock: a stills trailer that is not shown', in: { type: 'slide', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 700, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const r = MKF.slate(g, 130, 270, 1000, 650, { clap: 0, fields: ['TRAILER', '75 s'] }); MKF.emptyScreen(g, r);
          MKF.blankCards(g, r, t, { t0: T.shipped + 0.15, every: 1.0, fade: 0.6 });
          chipIn(g, t, T.shippedW, 'shipped in time', 1490, 330, { color: C.GREEN, dx: 60, dy: 0 });
          chipIn(g, t, T.stills - 0.5, 'slow zooms', 1490, 440, { color: C.TEAL, dx: 60, dy: 0 });
          chipIn(g, t, T.stills, '0.6 s crossfades', 1490, 550, { color: C.TEAL, dx: 60, dy: 0 });
          hero(c, { x: 1560, y: 1044, s: 0.5, look: [1, -0.2], turn: 0.4, pose: t > T.stills + 0.2 ? 'shrug' : 'stand', blinks: [T.shipped + 1.0] });
        } },
      // ---------------------------------------------------------------- C23_08 the author asks for moving footage
      { at: T.asked, name: 'the studio: the author\'s ask, a note with a strip of film running on it, rises from the author\'s chair and goes to the laptop', in: 'cut', push: { from: 1.0, to: 1.05, x: 1000, y: 620 },
        draw(c) {
          const g = c.g, t = c.t;
          // the film's one studio: on the laptop, the stills trailer that shipped (not shown: its padlock card); the author's chair
          const A = MK.studio(c, { shelf: true, book: true, shelfCan: true, desk: true, chair: true,
            laptop: { screen: (q, r) => MKF.blankCards(q, { x: r.x + 40, y: r.y + 34, w: r.w - 80, h: r.h - 68 }, t, { t0: T.shipped + 0.15, every: 1.0, fade: 0.6, ls: 0.5 }) } });
          // the author's ask: a note with a strip of moving film rises from the chair and goes to the laptop (to Claude)
          const up = seg(t, T.asked + 0.15, T.asked + 0.65, 'outCubic'), go = seg(t, T.moving - 0.25, T.moving + 0.6, 'inOutCubic');
          if (up > 0) {
            const [cx, cy] = A.chair.back, L = A.laptop, x = lerp(cx, L.x + L.w - 170, go), y = lerp(lerp(cy, 290, up), L.y + 150, go) - Math.sin(go * Math.PI) * 120;
            g.save(); g.globalAlpha *= clamp(up * 2.5, 0, 1);
            if (go < 0.15) { MKD.poly(g, [x - 44, y + 100, x + 44, y + 100, cx, A.chair.top[1] + 14]); fs(g, '#FFF1B8', 4.6); }   // a tail to the chair: the author's ask
            MKF.filmNote(g, x, y, lerp(0.78, 0.56, go), t, { rot: -0.05 + 0.1 * go }); g.restore();
          }
          hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, look: go > 0.5 ? [1, 0.1] : [1, -0.35], turn: 0.4, expr: 'neutral', blinks: [T.asked + 0.9] });
        } },
      { at: T.neither, name: 'the Claude Game folder list as it stands on main: five productions, no trailer among them; two empty slots', in: 'cut', push: { from: 1.0, to: 1.035, x: 700, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SAND);
          MKA.card(g, 100, 110, 1120, 830, { title: 'claude-game/', titleMono: true, color: C.VIOLET, titlePx: 50 }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 22, w, FOLDERS.map(n => ({ text: n + '/', icon: 'folder', mono: true })), { rh: 108, px: 48, n: 5 * seg(t, T.neither + 0.1, T.repo - 0.1) });
            const a = seg(t, T.repo + 0.1, T.repo + 0.4); if (a > 0) { gg.save(); gg.globalAlpha *= a; gg.setLineDash([16, 12]); rr(gg, x + 24, y + 22 + 5 * 108 + 10, w - 48, 92, 14); gg.lineWidth = 4.6; gg.strokeStyle = C.RED; gg.stroke(); gg.setLineDash([]);
              MKD.cross(gg, x + 74, y + 22 + 5 * 108 + 56, 22); text(gg, 'no trailer folder', x + 126, y + 22 + 5 * 108 + 58, { px: 50, weight: 900, color: C.RED }); gg.restore(); }
          });
          [['STILLS TRAILER', T.neither + 0.2, 120], ['MOVING FOOTAGE', T.neither + 0.45, 390]].forEach(([s, at, y]) => slideIn(g, t, at, 60, 0, () => {
            g.save(); g.setLineDash([20, 14]); rr(g, 1290, y, 550, 226, 16); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fill(); g.lineWidth = 5; g.strokeStyle = 'rgba(28,28,28,0.55)'; g.stroke(); g.restore();
            text(g, s, 1565, y + 78, { px: 50, weight: 900, color: '#4A4F59', align: 'center' }); text(g, 'not here', 1565, y + 152, { px: 48, weight: 800, color: C.RED, align: 'center' });
          }));
          const sh = t > T.wont - 0.1;
          hero(c, { x: 1565, y: 1050, s: 0.5, face: sh ? 1 : -1, look: sh ? [0, 0] : [1, -0.1], turn: sh ? 0 : 0.5, pose: sh ? 'shrug' : 'stand', expr: sh ? 'confused' : 'neutral', blinks: [T.neither + 1.3] });
        } },
      // ---------------------------------------------------------------- C23_09 way two: drawn in code. The opening film, moving
      { at: T.other, name: 'the pen\'s panel opens onto the opening film, moving (the First-Born scene; clip, picture only); two more frames; 4:01', in: { type: 'cut' },
        clips: [{ name: 'f_firstborn_v', rect: FB_R, srcIn: 0.2, audio: false, from: 0.55 }],
        draw(c) {
          const g = c.g, t = c.t, cl = c.shot.clips[0]; MKD.bg(c, LAV);
          // the pen's panel grows into the monitor the clip plays on (the bezel darkens as it grows), then the clip runs
          const u = seg(t, T.other, T.other + 0.45, 'inOutCubic');
          if (u < 1) { const R = FB_R.map((v, i) => lerp(PR[i], v, u)); panelPen(g, R, 1, 1);
            const b = 20 * u; g.save(); g.globalAlpha *= u; rr(g, R[0] - b, R[1] - b, R[2] + 2 * b, R[3] + 2 * b, 24); fs(g, '#2E323A', 4.6); g.restore();
            const a = seg(t, T.other + 0.22, T.other + 0.45); if (a > 0) { g.save(); g.globalAlpha *= a; MK.drawImg(g, MK.img.f_firstborn_in, R[0], R[1], R[2], R[3], 'cover'); g.restore(); } }
          else MKA.clipStill(c, cl, 'f_firstborn_in', { bezel: 'monitor' });
          chipIn(g, t, T.incode - 0.1, 'drawn in code', FB_R[0], 868, { color: C.VIOLET, align: 'left' });
          slideIn(g, t, T.opening - 1.0, 90, 0, () => MKF.pic(g, 'f_triptych', 1400, 96, 440, 248, { zoom: 1 + 0.05 * seg(t, T.opening - 1, T.first) }));
          slideIn(g, t, T.opening - 0.7, 90, 0, () => MKF.pic(g, 'f_chess', 1400, 392, 440, 248, { zoom: 1 + 0.05 * seg(t, T.opening - 1, T.first) }));
          // the film's length: a bar that fills, and its running time
          slideIn(g, t, T.opening - 0.75, 0, 30, () => {
            const k = seg(t, T.opening - 0.7, T.opening + 0.5, 'outCubic'), bx = FB_R[0]; rr(g, bx, 940, 1040, 46, 23); fs(g, '#3A3F48', 3.4); rr(g, bx, 940, Math.max(46, 1040 * k), 46, 23); fs(g, C.VIOLET, 3.4);
            for (let m = 1; m <= 4; m++) line(g, bx + 1040 * m * 60 / 241.398, 944, bx + 1040 * m * 60 / 241.398, 982, 3, 'rgba(255,255,255,0.5)');
            MK.bigText(g, MKF.fmt(241.398 * k), bx + 1070, 990, { px: 84, color: '#FFE08A', align: 'left' });
          });
          hero(c, { x: 1640, y: 1044, s: 0.45, look: [1, -0.4], turn: 0.4, expr: t > T.incode ? 'happy' : 'surprised', blinks: [T.other + 1.6, T.opening] });
        } },
      // ---------------------------------------------------------------- C23_10 the script as data
      { at: T.first, name: 'narration/script.json: 50 lines, each with an id; L09\'s "say" respells a name for the voice', in: 'cut', push: { from: 1.0, to: 1.03, x: 700, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SAND);
          const lh = 57, sc = seg(t, T.numbered - 0.35, T.numbered + 0.75, 'inOutCubic'), scroll = -sc * (SAY_AT - 7) * lh;
          const lit = t > T.numbered + 0.75;
          MKA.code(g, 80, 160, 1300, 850, { title: 'narration/script.json', px: 38, scroll, lines: JSON_LINES.map((l, i) => Object.assign({}, l, { lit: lit && l.tag === 'extraL09' && i === SAY_AT + SAY_N - 1 })) });
          slideIn(g, t, T.data - 0.1, 60, 0, () => { MKD.card(g, 1420, 170, 430, 180, {}); const w = text(g, '50', 1450, 262, { px: 110, weight: 900, color: C.ORANGE, outline: 0 }); text(g, 'lines', 1450 + w + 16, 278, { px: 56, weight: 900 }); });
          // the "say" field: the name as written, and as the voice is told to say it
          slideIn(g, t, T.numbered + 0.7, 60, 0, () => {
            MKD.card(g, 1420, 376, 430, 280, { title: 'L09 · "say"', band: C.VIOLET, bandH: 80, titlePx: 48 });
            text(g, 'Kwind-09', 1635, 500, { px: 52, weight: 800, color: '#6A7180', align: 'center' });
            MKD.arrow(g, 1635, 530, 1635, 568, { color: C.ORANGE, lw: 7, head: 20 });
            MKD.speaker(g, 1462, 610, 0.34, { color: C.ORANGE, waves: 1 }); text(g, 'Kwind Oh-Nine', 1662, 612, { px: 50, weight: 900, color: C.INK, align: 'center', maxW: 340 });
          });
          hero(c, { x: 1660, y: 1052, s: 0.47, look: lit ? [1, -0.6] : [1, -0.2], turn: 0.4, pose: t > T.data && !lit ? 'point' : 'stand', blinks: [T.first + 1.5] });
          MKF.rail(c, 0, T.first);
        } },
      // ---------------------------------------------------------------- C23_11 the free working voice; tighten while it is free
      { at: T.kokoro, name: 'Kokoro, free and local: the command; the takes land, one per line, each with its length', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 700, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          const kt = T.kokoro + 0.1, k2 = kt + 50 / 90;
          MKD.term(g, 80, 164, 1500, 300, { t, px: 44, rows: [{ who: 'shell', text: 'python tools/narrate_kokoro.py <kokoro-v1.0.onnx>', at: kt, cps: 90 },
            { text: '\u00a0\u00a0<voices-v1.0.bin>', at: k2, color: '#E8ECF2' }, { text: '\u00a0\u00a0--voice bm_lewis --speed 1.1 --set working', at: k2 + 0.12, color: '#E8ECF2', lit: t > T.kokoro + 1.0 }] });
          TAKES.forEach(([id, dur], i) => slideIn(g, t, T.kokoro + 1.15 + i * 0.3, -90, 0, () => MKF.take(g, 80, 510 + i * 100, id, dur, { pps: 190, durText: dur.toFixed(3) + ' s' })));
          chipIn(g, t, T.kokoro + 0.6, 'Kokoro · bm_lewis', 1370, 520, { color: C.TEAL_D, dx: 60, dy: 0 });
          chipIn(g, t, T.free + 0.2, 'free', 1250, 630, { color: C.ORANGE, px: 56, dx: 60, dy: 0 });
          chipIn(g, t, T.local, 'local', 1450, 630, { color: C.TEAL, px: 56, dx: 60, dy: 0 });
          hero(c, { x: 1730, y: 1044, s: 0.56, look: [1, 0.05], turn: 0.4, expr: t > T.free ? 'happy' : 'neutral', blinks: [T.kokoro + 1.4] });
          MKF.rail(c, 1, T.kokoro);
        } },
      { at: T.tighten, name: 'tighten while it is free: lines L03 and L39 struck out; the film\'s length shrinks from 5:07 to 3:49 (cut lines, a quicker read, shorter gaps)', in: { type: 'cut' }, push: { from: 1.0, to: 1.035, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          [['L03', 'Every chronicle speaks of his disappearance.', 0.45], ['L39', 'A contest of law instead of the slaughter of armies.', 0.75]].forEach(([id, s, d], i) => {
            const y = 170 + i * 136, k = seg(t, T.tighten + d, T.tighten + d + 0.35);
            MKD.card(g, 80, y, 1500, 112, { fill: k > 0.5 ? '#F1E4E1' : '#FFFFFF' }); MK.chip(g, id, 104, y + 56, { px: 48, color: C.SLATE, align: 'left' });
            const w = text(g, s, 256, y + 58, { px: 48, weight: 800, color: k > 0.5 ? '#8A8088' : C.INK }); if (k > 0) line(g, 248, y + 60, 248 + (w + 16) * k, y + 60, 9, C.RED);
          });
          // the length: the full text read at speed 1.0 (5:07) down to the working cut (3:49)
          const u = seg(t, T.tighten + 0.9, T.nothing, 'inOutCubic'), FULL = 307.402, CUT = 229.387, w0 = 1500, w = w0 * lerp(FULL, CUT, u) / FULL;
          g.save(); g.setLineDash([18, 14]); rr(g, 80, 470, w0, 116, 20); g.lineWidth = 4.6; g.strokeStyle = 'rgba(28,28,28,0.45)'; g.stroke(); g.restore();
          if (u > 0.9) text(g, '5:07', 80 + w0 - 30, 530, { px: 60, weight: 900, color: 'rgba(28,28,28,0.42)', align: 'right' });
          rr(g, 80 + 8, 470 + 10, w, 116, 20); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, 80, 470, w, 116, 20); fs(g, C.TEAL, 4.6);
          text(g, MKF.fmt(lerp(FULL, CUT, u) + 0.02), 80 + w - 34, 530, { px: 78, weight: 900, color: '#FFFFFF', align: 'right', outline: 9 });
          chipIn(g, t, T.tighten + 0.9, 'lines cut and tightened', 80, 690, { color: C.RED, align: 'left' });
          chipIn(g, t, T.tighten + 1.3, 'speed 1.0 → 1.1', 760, 690, { color: C.TEAL_D, align: 'left' });
          chipIn(g, t, T.tighten + 1.7, 'shorter gaps', 1230, 690, { color: C.TEAL_D, align: 'left' });
          chipIn(g, t, T.nothing, 'the working voice: free', 80, 810, { color: C.ORANGE, align: 'left', px: 54 });
          hero(c, { x: 1740, y: 1044, s: 0.56, look: [1, -0.25], turn: 0.4, pose: t > T.nothing ? 'thumbs_up' : 'think', expr: t > T.nothing ? 'happy' : 'neutral', blinks: [T.tighten + 1.1] });
          MKF.rail(c, 1);
        } },
      // ---------------------------------------------------------------- C23_12 the timeline is built from the takes
      { at: T.tool, name: 'build_timeline.js reads each take\'s length and lays it on the ruler: the studio card, seven scenes, YEAR 33, the title; three files come out; L19\'s times are computed', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG); const WK = MKF.DATA.working;
          MKD.term(g, 80, 170, 1040, 180, { t, px: 40, rows: [{ who: 'shell', text: 'node tools/build_timeline.js working', at: T.tool + 0.1, cps: 60 }] });
          const a = T.each - 0.1, n = FILM.key(t, [[a, 0], [a + 1.3, 3, 'linear'], [T.writes + 0.3, 48, 'inQuad']]);
          const R = MKF.ruler(g, 80, 640, 1760, { k: 0, n, scenes: seg(t, T.writes, T.writes + 1.1), cards: seg(t, T.writes + 0.8, T.writes + 1.1), total: t > T.writes + 0.9, lit: t > T.noline + 0.4 ? 19 : null });
          // the take being read: its id, its bar, its length
          if (t > a - 0.3 && n < 47.5) {
            const i = Math.min(47, Math.floor(n)), l = WK.lines[i], id = 'L' + String(l[0]).padStart(2, '0'), d = MKF.DATA.takes[i][1];   // the take's measured length
            g.save(); g.globalAlpha *= seg(t, a - 0.3, a); MKF.take(g, 80, 412, id, d, { pps: 150, durText: d.toFixed(3) + ' s' });
            const bx = 80 + 150, bw = d * 150; line(g, bx, 512, bx + bw, 512, 5, C.INK); line(g, bx, 500, bx, 524, 5, C.INK); line(g, bx + bw, 500, bx + bw, 524, 5, C.INK);
            const [x0, x1] = R.lineX(l[0]); MKD.arrow(g, bx + bw / 2, 532, (x0 + x1) / 2, 618, { color: C.ORANGE, lw: 8, head: 26, bend: 30 }); g.restore();
          }
          // the three files the tool writes
          ['timeline.js', 'cues.vtt', 'placement.json'].reduce((x, name, i) => { let w = 0; slideIn(g, t, T.writes + 0.9 + i * 0.22, 0, -40, () => { w = MKF.file(g, x, 420, name).w; }); g.save(); g.font = '700 44px ' + MKD.MONO; w = g.measureText(name).width + 110; g.restore(); return x + w + 30; }, 80);
          // one line's times, worked out by the tool
          slideIn(g, t, T.noline + 0.4, 0, 30, () => {
            const [x0, x1] = R.lineX(19), cx = (x0 + x1) / 2; line(g, cx, 640 + R.H + 12, cx, 900, 5, C.ORANGE);
            MKD.card(g, cx - 300, 900, 600, 112, { fill: '#FFF3C4' }); MK.chip(g, 'L19', cx - 276, 956, { px: 48, color: C.ORANGE, align: 'left' });
            text(g, 'starts at 85.3 s', cx - 116, 958, { px: 56, weight: 900 });
          });
          // nothing typed by hand
          slideIn(g, t, T.noline + 0.1, 60, 0, () => MKF.keyboard(g, 1560, 290, 1.15, { cross: seg(t, T.typed - 0.1, T.typed + 0.25) }));
          MKF.rail(c, 2, T.tool);
        } },
      // ---------------------------------------------------------------- C23_13 drawn on a canvas: the kit, a scene drawn from it; one file a scene; the cue
      { at: T.canvas, name: 'drawn on a web canvas: the kit\'s figures and shields (its own demo sheet), and at "web canvas" a browser\'s canvas fills, left to right under a pen nib, with the scene the film draws from them (Scene 3, the tapestry)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 960, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SAND);
          MKF.pic(g, 'f_kit', 90, 170, 680, 606, { zoom: 1 + 0.03 * seg(t, T.canvas, T.file), label: 'THE KIT', labelColor: C.VIOLET });
          slideIn(g, t, T.web - 0.3, 0, 20, () => MKD.arrow(g, 806, 470, 930, 470, { color: C.ORANGE, lw: 9, head: 30 }));
          // a browser (no page name: only its canvas matters), and on its canvas a scene made of those pieces
          slideIn(g, t, T.canvas + 0.3, 100, 0, () => {
            const BX = 960, BY = 180, BW = 880, cx = BX + 16, cy = BY + 60, cw = BW - 32, ch = cw * 9 / 16, BH = 60 + ch + 16;
            rr(g, BX + 10, BY + 12, BW, BH, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, BX, BY, BW, BH, 18); fs(g, '#E7ECEF', 4.6);
            ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { g.beginPath(); g.arc(BX + 34 + i * 32, BY + 30, 10, 0, 7); fs(g, cc, 2.4); });
            rr(g, BX + 150, BY + 13, BW - 180, 34, 17); fs(g, '#FFFFFF', 3);
            g.fillStyle = '#FFFDF6'; g.fillRect(cx, cy, cw, ch);
            const k = seg(t, T.web - 0.05, T.web + 0.85, 'inOutCubic');
            if (k > 0) { g.save(); g.beginPath(); g.rect(cx, cy, cw * k, ch); g.clip(); MK.drawImg(g, MK.img.f_tapestry, cx, cy, cw, ch, 'cover', 1 + 0.03 * seg(t, T.web, T.file)); g.restore(); }
            g.beginPath(); g.rect(cx, cy, cw, ch); g.lineWidth = 3; g.strokeStyle = C.INK; g.stroke();
            if (k > 0 && k < 1) MKF.nib(g, cx + cw * k, cy + ch * (0.55 + 0.12 * Math.sin(k * 9)), 0.62, 0.5);
            MK.chip(g, '<canvas>', BX + BW / 2, 836, { px: 48, color: C.SLATE });
          });
          MKF.rail(c, 3, T.canvas);
        } },
      { at: T.file, name: 'one file per scene (s1.js to s7.js); in s4.js, K.cue(\'L19\') lights and a thread runs to line L19 on the ruler and on to its picture', in: { type: 'cut' }, push: { from: 1.0, to: 1.025, x: 800, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, SAND);
          const s4 = seg(t, T.file + 0.75, T.file + 1.05);
          for (let i = 0; i < 7; i++) slideIn(g, t, T.file + i * 0.1, 0, 40, () => { const x = 80 + i * 172, on = i === 3 && s4 > 0; rr(g, x, 170, 160, on ? 84 : 76, 14); fs(g, on ? '#1F232B' : '#C9CED6', 4.6); text(g, 's' + (i + 1) + '.js', x + 80, 210, { px: 44, weight: 800, mono: true, color: on ? '#F2C37A' : '#4A4F59', align: 'center' }); });
          // film/scenes/s4.js, two of its lines (the strike, the second shot of line L19)
          const LN = "  const lt = t - sh.a, d = sh.b - sh.a, L19 = K.cue('L19');", TOK = "K.cue('L19')";
          if (s4 > 0) {
            g.save(); g.globalAlpha *= s4; MKA.code(g, 80, 246, 1284, 170, { px: 34, lines: [{ text: 'function shotStrike(x, t, sh) {', color: '#B9C3D0' }, { text: LN }] });
            g.font = '600 34px ' + MKD.MONO; const px0 = 80 + 36 + g.measureText(LN.slice(0, LN.indexOf(TOK))).width, tw = g.measureText(TOK).width, lk = seg(t, T.beat, T.beat + 0.3);
            if (lk > 0) { rr(g, px0 - 8, 246 + 30 + 51 + 2, tw + 16, 48, 10); g.fillStyle = 'rgba(236,149,71,' + 0.32 * lk + ')'; g.fill(); g.lineWidth = 4; g.strokeStyle = C.ORANGE; g.stroke(); }
            g.restore();
            // the call, enlarged
            slideIn(g, t, T.beat + 0.1, 0, -30, () => { line(g, px0 + tw / 2, 246 + 30 + 51 + 52, 420, 470, 5, C.ORANGE); rr(g, 130 + 8, 470 + 10, 580, 110, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, 130, 470, 580, 110, 18); fs(g, '#1F232B', 4.6); rr(g, 130, 470, 580, 110, 18); g.lineWidth = 5; g.strokeStyle = C.ORANGE; g.stroke();
              text(g, TOK, 420, 528, { px: 64, weight: 700, mono: true, color: '#F2C37A', align: 'center' }); });
          }
          const R = MKF.ruler(g, 80, 720, 1440, { k: 0, lit: t > T.beat + 0.5 ? 19 : null, hs: 50, h: 84 });
          const [x0, x1] = R.lineX(19), bx = (x0 + x1) / 2;
          slideIn(g, t, T.beat + 0.6, 0, 20, () => { line(g, bx, 720 + R.H + 12, bx, 902, 5, C.ORANGE); MK.chip(g, 'line L19', bx, 930, { px: 48, color: C.ORANGE }); });
          // the picture that line carries, and the thread that ties them
          const pk = seg(t, T.line - 0.1, T.line + 0.3);
          MKF.thread(g, [[600, 584], [bx - 30, 650], [bx, 708]], seg(t, T.beat + 0.35, T.beat + 0.8), { color: C.RED });
          MKF.thread(g, [[bx, 708], [bx + 250, 600], [1180, 520], [1412, 430]], seg(t, T.line - 0.3, T.line + 0.35), { color: C.RED });
          if (pk > 0) MKF.pic(g, 'f_burn', 1402, 252, 410, 231, { a: pk, zoom: 1 + 0.04 * seg(t, T.line, T.next) });
          hero(c, { x: 1745, y: 1044, s: 0.5, look: t > T.line - 0.2 ? [1, -0.75] : [1, -0.35], turn: 0.4, pose: t > T.beat + 0.2 ? 'point' : 'stand', blinks: [T.file + 1.2] });   // on the floor, right of the ruler
          MKF.rail(c, 3);
        } },
      // ---------------------------------------------------------------- C23_14 the final voice, paid: George
      { at: T.next, name: 'the final voice: the command; line L19 goes out with its neighbours clipped to it (previous_text, next_text); George\'s take comes back; the keys stay outside', in: 'cut', push: { from: 1.0, to: 1.03, x: 760, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          g.save(); g.beginPath(); g.rect(1590, -40, 400, 1200); g.clip(); MKA.sky(g); g.restore(); line(g, 1590, -40, 1590, 1120, 7, C.INK);   // outside the building: the locked box of chapter 4
          MKA.lockbox(g, 1745, 930, 0.72); MK.chip(g, 'keys', 1745, 740, { px: 48, color: '#6E5893' });
          MKD.term(g, 80, 160, 1420, 236, { t, px: 44, rows: [{ who: 'shell', text: 'python tools/narrate_elevenlabs.py <voice_id>', at: T.next + 0.1, cps: 80, lit: t > T.next + 0.95 },
            { text: '\u00a0\u00a0--model eleven_v4 --tempo 1.06', at: T.next + 0.1 + 47 / 80, color: '#E8ECF2' }] });
          // the bundle: the two lines before, the line, the one after, held by a paperclip on its left edge
          slideIn(g, t, T.next + 0.5, -80, 0, () => {
            const X = 80, Wd = 1330, strip = (id, y, label) => { rr(g, X + 40, y, Wd - 80, 80, 12); fs(g, '#E7ECEF', 4); MK.chip(g, id, X + 70, y + 40, { px: 44, color: '#8A909C', align: 'left' });
              clipText(g, NEIGH[id], X + 218, y + 42, 690, { px: 46, weight: 800, color: '#6A7180' }); MK.chip(g, label, X + Wd - 60, y + 40, { px: 40, color: C.SLATE, align: 'right', weight: 700 }); };
            strip('L17', 412, 'previous_text'); strip('L18', 500, 'previous_text'); strip('L20', 726, 'next_text');
            rr(g, X + 10, 588 + 12, Wd, 124, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, X, 588, Wd, 124, 18); fs(g, '#FFFFFF', 4.6); rr(g, X, 588, Wd, 124, 18); g.lineWidth = 6; g.strokeStyle = C.ORANGE; g.stroke();
            MK.chip(g, 'L19', X + 70, 650, { px: 48, color: C.ORANGE, align: 'left' }); text(g, NEIGH.L19, X + 232, 652, { px: 50, weight: 900, maxW: Wd - 256 });
            g.save(); g.translate(X + 8, 470); g.beginPath(); g.moveTo(0, 150); g.lineTo(0, -40); g.arc(18, -40, 18, Math.PI, 0); g.lineTo(36, 190); g.arc(12, 190, 24, 0, Math.PI); g.lineTo(-12, 10);
            g.lineWidth = 13; g.strokeStyle = C.INK; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#C9CED6'; g.stroke(); g.restore();
          });
          chipIn(g, t, T.paid + 0.2, 'ElevenLabs · George', 80, 878, { color: C.SLATE, align: 'left', dy: 30 });
          chipIn(g, t, T.paid + 0.45, 'paid', 80, 972, { color: C.RED, align: 'left', dy: 30 });
          // George's take of the line comes back
          const back = seg(t, T.reads - 0.1, T.reads + 0.9);
          slideIn(g, t, T.george + 0.1, 60, 0, () => { MKD.arrow(g, 640, 924, 730, 924, { color: C.ORANGE, lw: 9, head: 30 }); MKD.card(g, 750, 840, 660, 180, {}); MK.chip(g, 'L19', 774, 886, { px: 48, color: C.ORANGE, align: 'left' });
            MKD.wave(g, 'f_wf_L19', 910, 858, 470, 144, { reveal: back, color: C.TEAL_D }); });
          hero(c, { x: 1500, y: 1044, s: 0.46, look: t > T.george ? [1, 0.25] : [1, -0.2], turn: 0.4, expr: t > T.reads + 0.6 ? 'happy' : 'neutral', blinks: [T.next + 1.7] });
          MKF.rail(c, 4, T.next);
        } },
      // ---------------------------------------------------------------- C23_15 rebuild: the whole film re-times itself
      { at: T.rebuild, name: 'build_timeline.js final: every block slides to its new place at once, 3:49 becomes 4:01; L19 and its picture move together (85.3 s to 90.7 s)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 620 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          MKD.term(g, 80, 170, 980, 180, { t, px: 40, rows: [{ who: 'shell', text: 'node tools/build_timeline.js final', at: T.rebuild + 0.1, cps: 46 }] });
          const k = seg(t, T.whole + 0.3, T.itself + 0.25, 'inOutCubic');
          const R = MKF.ruler(g, 80, 660, 1760, { k, lit: 19, scenes: 1, cards: 1, total: true, totalPx: 72 });
          const [x0, x1] = R.lineX(19), bx = (x0 + x1) / 2, lag = seg(t - 0.12, T.whole + 0.3, T.itself + 0.25, 'inOutCubic'), px = lerp(MKF.DATA.working.lines[17][1], MKF.DATA.final.lines[17][1], lag) * R.pps + 80 + (x1 - x0) / 2;
          MKF.thread(g, [[px, 566], [(px + bx) / 2 - 6, 610], [bx, 648]], 1, { color: C.RED });
          MKF.pic(g, 'f_burn', px - 170, 366, 340, 191, { b: 10 });
          MK.chip(g, 'L19 · ' + MKF.lineAt(19, k).toFixed(1) + ' s', px + 200, 462, { px: 50, color: C.ORANGE, align: 'left' });
          MK.chip(g, k < 0.5 ? 'working voice · Kokoro' : 'final voice · George', 80, 440, { px: 48, color: k < 0.5 ? C.TEAL_D : C.SLATE, align: 'left' });
          hero(c, { x: 1500, y: 648, s: 0.36, look: [1, 0.35], turn: 0.45, pose: k >= 1 ? 'arms_up' : 'stand', expr: k > 0.2 ? 'surprised' : 'neutral', blinks: [T.rebuild + 1.4] });
          MKF.rail(c, 5, T.rebuild);
        } },
      // ---------------------------------------------------------------- C23_16 the music: the author's own two tracks, under the voice
      { at: T.music, name: 'the mix lanes: the voice on top, the music under it dipping under each spoken stretch; the two tracks named; -16 LUFS', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV); const pps = LW / MKF.DATA.final.total;
          laneLabel(g, 'VOICE', 205); MKF.laneVoice(g, LX, 160, LW, 90, { n: 48 * seg(t, T.music, T.music + 0.7) });
          laneLabel(g, 'MUSIC', 355, C.VIOLET_D); MKF.laneMusic(g, LX, 275, LW, 160, { k: seg(t, T.music + 0.3, T.own) });
          slideIn(g, t, T.own - 0.2, 0, 20, () => text(g, 'Cyning Slieht', LX + 4, 474, { px: 48, weight: 900, color: '#8A63B8' }));
          slideIn(g, t, T.own + 0.35, 0, 20, () => { const x = LX + MKF.DATA.LF * pps; line(g, x, 437, x, 452, 4, C.INK); text(g, 'La Fêlure Demeure', x + 4, 474, { px: 48, weight: 900, color: C.VIOLET_D }); });
          laneLabel(g, 'EFFECTS', 590, '#4A4F59'); rr(g, LX, 530, LW, 120, 12); fs(g, '#FFFDF6', 4); MKF.laneCode(g, LX, 530, LW, 120, { a: 0.55, amp: 0.6, minW: 40 });
          chipIn(g, t, T.own, 'down 19 dB under each spoken line', 80, 740, { color: C.VIOLET_D, align: 'left' });
          chipIn(g, t, T.own + 0.6, 'lines closer than 1.4 s share one dip', 80, 836, { color: C.TEAL_D, align: 'left' });
          // the loudness the whole mix is levelled to
          slideIn(g, t, T.soundtrack - 0.2, 0, 40, () => { const v = lerp(-36, -16, seg(t, T.soundtrack - 0.1, T.soundtrack + 0.6, 'outBack')) + 0.3 * Math.sin(t * 7);
            MKD.meter(g, 1330, 960, 170, { min: -36, max: -6, value: v, target: -16, targetColor: C.ORANGE, ticks: [{ v: -30 }, { v: -24 }, { v: -18 }, { v: -12 }, { v: -6 }], color: C.RED }); text(g, '−16 LUFS', 1530, 930, { px: 56, weight: 900, color: C.INK }); });
          hero(c, { x: 1780, y: 780, s: 0.5, look: [1, -0.3], turn: 0.4, expr: 'happy', blinks: [T.music + 1.3] });
          MKF.rail(c, 6, T.music);
        } },
      // ---------------------------------------------------------------- C23_17 thirty-three effects: too many, too loud
      { at: T.made, name: 'thirty-three designed effects crowd the lane at their real places and levels (-13 to -4 dB; the title boom at +2, over the voice); 32 of 33 passed the listening check; the author\'s verdict rises from the author\'s chair and lands; they fall away', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t, land = T.loud + 0.5; c.impact(land, 0.35, 9); MKD.bg(c, LAV);
          laneLabel(g, 'VOICE', 200); MKF.laneVoice(g, LX, 160, LW, 80, {});
          laneLabel(g, 'MUSIC', 300, C.VIOLET_D); MKF.laneMusic(g, LX, 255, LW, 90, {});
          laneLabel(g, 'EFFECTS', 420, '#4A4F59');
          const n = 33 * seg(t, T.made + 0.25, T.effects + 0.45), fall = seg(t, T.loud + 0.55, T.ships - 0.02);
          const EH = 340; rr(g, LX, 365, LW, EH, 12); fs(g, '#FFFDF6', 4);
          MKF.laneCode(g, LX, 365, LW, EH, { a: 0.45, amp: 0.22, minW: 40 });
          const V = 110, cy = 365 + EH / 2; g.save(); g.setLineDash([14, 12]); line(g, LX + 8, cy - V, LX + LW - 8, cy - V, 3.4, 'rgba(40,96,108,0.8)'); line(g, LX + 8, cy + V, LX + LW - 8, cy + V, 3.4, 'rgba(40,96,108,0.8)'); g.restore();
          text(g, 'as loud as the voice', LX + 18, cy - V - 30, { px: 48, weight: 800, color: C.TEAL_D });
          const hot = t > T.loud ? 0.5 + 0.5 * Math.sin((t - T.loud) * 14) : 0;
          const L = MKF.lane33(g, LX, 365, LW, EH, { n, fall, V });
          if (L.top && fall < 0.3) { if (hot > 0) { g.save(); g.globalAlpha *= hot * 0.5; rr(g, L.top.x - 44, L.top.y - 14, 88, L.top.amp * 2 + 28, 12); g.fillStyle = C.RED; g.fill(); g.restore(); }
            slideIn(g, t, T.found - 0.3, 0, -20, () => { MK.chip(g, '+2 dB', L.top.x - 30, 345, { px: 48, color: C.RED, align: 'right' }); }); }
          // the count
          const cnt = Math.round(clamp(n, 0, 33)); const pz = t > T.many ? 1 + 0.12 * FILM.nod(t, [T.many + 0.05], 0.4) : 1;
          if (fall < 1) { g.save(); g.globalAlpha *= 1 - fall; MKD.around(g, 190, 540, pz, () => MK.bigText(g, String(cnt), 190, 590, { px: 150, color: t > T.many ? '#FF9E94' : '#FFE08A' })); g.restore(); }
          chipIn(g, t, T.effects + 0.3, '−13 to −4 dB against the voice', 80, 850, { color: C.TEAL_D, align: 'left' });
          chipIn(g, t, T.effects + 0.8, '32 of 33 passed the listening check', 80, 946, { color: C.GREEN, align: 'left' });
          // the author's verdict comes from the author's chair: a note (fewer, quieter) rises from it and lands on the lane; the
          // effects fall away. The hero only watches.
          const CH = [1250, 1046], up = seg(t, T.found - 0.1, T.found + 0.35, 'outCubic'), fly = seg(t, T.loud + 0.08, land, 'inCubic');
          authorChair(g, CH[0], CH[1], 0.55);
          if (up > 0 && t < T.ships) {
            const hx = lerp(CH[0] + 70, 1530, up), hy = lerp(CH[1] - 270, 890, up), nx = lerp(hx, 980, fly), ny = lerp(hy, 535, fly) - Math.sin(fly * Math.PI) * 90;
            g.save(); g.globalAlpha *= clamp(up * 2.5, 0, 1) * (1 - seg(t, land + 0.15, land + 0.6));
            if (fly < 0.1) { MKD.poly(g, [nx - 120, ny - 28, nx - 120, ny + 28, CH[0] + 94, CH[1] - 282]); fs(g, '#FFF1B8', 4.6); }   // a tail to the chair: the author's verdict
            MKF.verdictNote(g, nx, ny, lerp(0.62, 0.8, fly), { rot: -0.04 + 0.08 * fly, lit1: seg(t, T.many - 0.2, T.many + 0.1), lit2: seg(t, T.loud - 0.2, T.loud + 0.1) }); g.restore();
          }
          const watch = t > T.found - 0.2 && t < T.loud + 0.1;
          hero(c, { x: 1780, y: 1044, s: 0.5, look: watch ? [1, 0.2] : [1, -0.35], turn: 0.4, pose: 'stand', expr: t > land ? 'surprised' : 'neutral', blinks: [T.made + 1.6] });
          MKF.rail(c, 7, T.made);
        } },
      // ---------------------------------------------------------------- C23_18 the game ships the earlier cut: eight sounds written in code
      { at: T.ships, name: 'the lane that was already there: eight sounds written in code (numpy, seed 3311), in the cut the game ships (its Scene 2, four roundels drawn in code)', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 900, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV);
          laneLabel(g, 'VOICE', 200); MKF.laneVoice(g, LX, 160, LW, 80, {});
          laneLabel(g, 'MUSIC', 300, C.VIOLET_D); MKF.laneMusic(g, LX, 255, LW, 90, {});
          laneLabel(g, 'EFFECTS', 440, '#4A4F59'); rr(g, LX, 365, LW, 150, 12); fs(g, '#FFFDF6', 4);
          const lit = seg(t, T.eight - 0.2, T.eight + 0.2), P = MKF.laneCode(g, LX, 365, LW, 150, { a: 1, amp: 0.62, minW: 44, lit });
          // their names, each tied to where it plays (the boom plays twice)
          const xs = []; { g.save(); g.font = '800 48px ' + MKD.FONT; let x = 0; CODE8.forEach(n => { const w = g.measureText(n).width + 53; xs.push([n, x, w]); x += w + 14; }); g.restore(); const x0 = Math.max(80, LX + LW / 2 - (x - 14) / 2); xs.forEach(e => { e[1] += x0; }); }
          const nk = 8 * seg(t, T.eight - 0.1, T.written);
          xs.forEach(([n, x, w], i) => { const a = clamp(nk - i, 0, 1); if (a <= 0) return; g.save(); g.globalAlpha *= a; P.filter(p => p.name === n).forEach(p => line(g, p.x, p.y + 6, x + w / 2, 572, 3.4, 'rgba(40,96,108,0.75)')); MK.chip(g, n, x, 606, { px: 48, color: C.TEAL_D, align: 'left' }); g.restore(); });
          MKF.pic(g, 'f_shipped', 80, 730, 440, 248, { zoom: 1 + 0.04 * seg(t, T.ships, T.last) }); MK.chip(g, 'in the game', 300, 722, { px: 48, color: C.VIOLET });
          slideIn(g, t, T.written - 0.5, 0, 40, () => MKA.code(g, 580, 716, 1000, 280, { title: 'tools/sfx.py', px: 38, lines: [{ text: 'rng = np.random.default_rng(3311)', lit: t > T.written + 0.3 }, { text: '…', color: '#8A93A3' }, { text: 'def pen(d=3.9):', color: '#B9C3D0' }] }));
          hero(c, { x: 1780, y: 1044, s: 0.5, look: [1, -0.45], turn: 0.4, pose: t > T.eight + 0.3 ? 'point' : 'stand', expr: 'happy', blinks: [T.ships + 1.5] });   // the hero points; the choice of cut was the author's
          MKF.rail(c, 7);
        } },
      // ---------------------------------------------------------------- C23_19 the render: a browser with no window
      { at: T.last, name: 'look first (a frame, a contact sheet of Scene 6), then export.js: a windowless browser draws every frame, four workers, ffmpeg joins 5,794 frames; the title lands', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT);
          const tx = T.browser + 0.25, p = seg(t, T.nowin + 0.25, T.copy - 0.55), done = p >= 1;
          MKD.term(g, 80, 150, 1360, 360, { t, px: 44, rows: [{ who: 'shell', text: 'node tools/frame.js 147 out/a.png', at: T.last + 0.05, cps: 120 }, { who: 'shell', text: 'node tools/strip.js 140 185 3 out/s6.png 4 --scene 6', at: T.last + 0.45, cps: 130 },
            { who: 'shell', text: 'node tools/export.js out/crownfall-intro.mp4 --workers 4', at: tx, cps: 90, lit: t > tx + 0.7 }] });
          slideIn(g, t, T.last + 0.95, 80, 0, () => MKF.pic(g, 'f_s6_strip', 1464, 186, 350, 197, { b: 10, rot: 0.02 }));
          // the windowless browser: only its canvas is real
          const IM = ['f_triptych', 'f_burn', 'f_chess', 'f_title'], fi = Math.floor(p * 23.99);
          MKF.ghost(g, 80, 540, 500, 330, { t, content: (q, r) => { if (p > 0) MK.drawImg(q, MK.img[done ? 'f_title' : IM[fi % 4]], r.x, r.y, r.w, r.h, 'cover'); } });
          MK.chip(g, 'headless browser', 330, 920, { px: 48, color: C.SLATE });
          // frames stream to the four workers' encoders
          if (p > 0 && !done) for (let i = 0; i < 3; i++) { const u = ((t * 2.2 + i / 3) % 1), x = lerp(590, 668, u); g.save(); g.globalAlpha *= Math.sin(u * Math.PI); rr(g, x - 26, 689 + (i - 1) * 8, 52, 32, 5); fs(g, '#FFF6E6', 3); g.restore(); }
          MKD.card(g, 700, 540, 560, 330, { title: 'four workers', band: C.TEAL_D, bandH: 76, titlePx: 48 });
          // four bars, one a worker, each filling with its share of the frames (export.js splits the film in four)
          const per = [1449, 1449, 1449, 1447]; let sum = 0;
          per.forEach((nf, i) => { const pi = clamp(p * (1.08 - i * 0.025), 0, 1), y = 632 + i * 58; sum += Math.round(nf * pi); rr(g, 730, y, 500, 40, 20); fs(g, '#E7ECEF', 3.4); if (pi > 0.04) { rr(g, 730, y, 500 * pi, 40, 20); fs(g, C.ORANGE, 3.4); } });
          MKD.arrow(g, 1274, 705, 1344, 705, { color: C.ORANGE, lw: 9, head: 30 }); MK.chip(g, 'ffmpeg', 1440, 600, { px: 48, color: C.SLATE });
          // the film that comes out
          if (done) MKF.pic(g, 'f_title', 1364, 660, 450, 253, { b: 12, a: seg(t, T.copy - 0.55, T.copy - 0.3) }); else { g.save(); g.setLineDash([18, 14]); rr(g, 1364, 660, 450, 253, 10); g.lineWidth = 5; g.strokeStyle = 'rgba(28,28,28,0.5)'; g.stroke(); g.restore(); }
          slideIn(g, t, T.nowin + 0.25, 0, 30, () => { const s = (done ? 5794 : sum).toLocaleString('en-GB'); const w = MKD.text(g, s, 700, 954, { px: 84, weight: 900, color: C.INK }); text(g, 'frames', 700 + w + 20, 962, { px: 56, weight: 900, color: '#4A4F59' }); });
          MKF.rail(c, 8, T.last);
        } },
      // ---------------------------------------------------------------- C23_20 copy this: the line slides, the picture follows
      { at: T.copy, name: 'Copy this: a spoken line and its picture, tied by the thread; the line slides along the ruler and the picture follows; the clock time is left behind', in: 'cut',
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const TX = 80, TW = 1480, TY = 610, u = seg(t, T.tie + 0.35, T.spoken + 0.5, 'inOutCubic'), ul = seg(t - 0.16, T.tie + 0.35, T.spoken + 0.5, 'inOutCubic');
          // a plain ruler: marks, no numbers
          rr(g, TX - 12, TY - 12, TW + 24, 124, 14); fs(g, '#FFFDF6', 4.6); for (let i = 1; i < 24; i++) line(g, TX + i * TW / 24, TY + 100 - (i % 4 ? 22 : 44), TX + i * TW / 24, TY + 100, i % 4 ? 3 : 5, 'rgba(28,28,28,0.45)');
          // a time, pinned to the ruler: it stays where it was
          const pinX = TX + 330;
          slideIn(g, t, T.voice + 0.9, 0, -40, () => { line(g, pinX, TY - 12, pinX, TY - 96, 6, C.INK); MKF.clockFace(g, pinX, TY - 140, 46, { a: 0.18, color: C.RED }); const k = seg(t, T.never + 0.15, T.never + 0.45); if (k > 0) MKD.cross(g, pinX, TY - 140, 44 * k); });
          // the spoken line: a real take's shape in a block
          const bx = lerp(TX + 180, TX + 880, u), bw = 300, px = lerp(TX + 180, TX + 880, ul) + bw / 2;
          slideIn(g, t, T.copy + 0.5, 0, 50, () => { rr(g, bx + 6, TY + 8, bw, 84, 12); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, bx, TY, bw, 84, 12); fs(g, '#BFE3EA', 4.6); MKD.wave(g, 'f_wf_L19', bx + 14, TY + 8, bw - 28, 68, { color: C.TEAL_D }); });
          const pk = seg(t, T.voice + 0.7, T.voice + 1.1, 'outCubic');
          if (pk > 0) { MKF.thread(g, [[px, 448 - (1 - pk) * 60], [(px + bx + bw / 2) / 2, 530], [bx + bw / 2, TY - 2]], seg(t, T.voice + 1.0, T.voice + 1.4), { color: C.RED }); MKF.pic(g, 'f_burn', px - 240, 166 - (1 - pk) * 60, 480, 270, { a: pk, b: 12 }); }
          hero(c, { x: 1740, y: 1044, s: 0.56, look: [1, u > 0.1 ? -0.3 : -0.1], turn: 0.4, pose: t > T.never ? 'thumbs_up' : t > T.tie ? 'point' : 'stand', expr: 'happy', blinks: [T.copy + 1.2, T.spoken] });
          MK.copyCard(c, 'Voice first. Tie every picture to a spoken line, never to a time.', T.copy, T.end + 0.6);   // held into the wipe to chapter 17
        } },
    ],
  });
})();
