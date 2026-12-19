/* F01 · ANIMATED SHORTS MADE IN CODE ("Three of Osita's short films" to "before you build a single scene."; design/SCRIPT_C24.md)
   How the Claude Films One Too Many, Autopilot and Long Distance were made, and how to make your own. Chapter 3's six doors as a
   strip: the Claude Film door opens on three prints (each film's own frame). The screenplay goes in word for word: a drawn page
   (bars, never its words) and the parser in a Claude Code window, its ids lighting S01 to L002 on the page's margin; Claude's
   window holds still while the author's cut (a cursor from the empty chair) strikes a row. One Too Many's three looks on the
   same three moments (the real board), three judge windows, the scores 125.5 · 107 · 113 under the columns, Negative Space
   lifted, the chair's tick. Autopilot's Through Glass: the counter behind its pane, then the rear-view mirror, each traced.
   Voices early: Long Distance's first five takes as blocks, the subtitles and beats snapped to their ends. The audition, five
   reels a role (reel 3 chosen for both, by a cursor from the chair). One Too Many's moving type (a few seconds of the film,
   silent), the dispatcher's nine phone takes as one strip. Autopilot's father and radio voiced, a child's lines kept as type
   (an empty slot, a calm hold). No narrator. The subtitle hold (take + 0.35 s) on one real take, the mouth on the same take at
   twelve steps a second (the film's own envelope). Three cuts reviewed, "not ready to lock"; the fixes, the lock; the mix with
   no music; three days later the two score cues cut from one take. The handbook's page ticks the method; Copy this.
   The author is never drawn (decisions land on the chair or come from its cursor); Claude, judges and reviewers are Claude Code
   windows. Autopilot's beats stay quiet. Nothing shows Long Distance's prose or what the girlfriend is; no One Too Many frame 09
   to 12; no Autopilot door. Media: tools/media/g.sh (out/media/g/). Facts: research/07_claude_film.md, checked on origin/main. */
(function () {
  'use strict';
  const START = FILM.W("Three of Osita's short films");
  const { W, Wend } = FILM.from(START);
  const { seg, clamp, lerp } = FILM;
  const M = n => 'out/media/g/' + n;
  MK.add({
    g_otm_board: M('g_otm_board.jpg'), g_otm_hands: M('g_otm_hands.jpg'), g_otm_type_in: M('g_otm_type_in.jpg'),
    g_ap_counter: M('g_ap_counter.jpg'), g_ap_mirror: M('g_ap_mirror.jpg'), g_ld_pillow: M('g_ld_pillow.jpg'),
    g_wf_dispatcher: M('g_wf_dispatcher.png'), g_wf_ap_father: M('g_wf_ap_father.png'), g_wf_ap_radio: M('g_wf_ap_radio.png'),
    g_wf_ld_L007: M('g_wf_ld_L007.png'), g_wf_ld_T2: M('g_wf_ld_T2.png'),
  });
  for (const r of ['him', 'her']) for (let i = 1; i <= 5; i++) MK.add({ ['g_wf_' + r + '_' + i]: M('g_wf_' + r + '_' + i + '.png') });
  for (let i = 1; i <= 5; i++) MK.add({ ['g_wf_ld_L00' + i]: M('g_wf_ld_L00' + i + '.png') });
  MK.addClips({ g_otm_type_v: { src: M('g_otm_type.mp4') } });

  const T = {
    a: START, drawn: W('drawn'), code: W('code'), otm: W('One Too Many'), ap: W('Autopilot'), ld: W('Long Distance'),
    each: W('Each starts'), goes: W('goes in'), wfw: W('word for word'), numbers: W('numbers'), every: W('every line'),
    claude: W('Claude never'), cut: W('A cut'), call: W("Osita's call"),
    then: W('Then three rival'), rival: W('rival'), same: W('same three moments'),
    forOTM: W('For One Too Many'), judges: W('independent judges'), scored: W('scored them'), neg: W('Negative Space'), won: W('won'),
    forAP: W('For Autopilot'), tg: W('Through Glass'), everyShot: W('every shot'), framed: W('framed'), pane: W('pane'),
    voices: W('Voices come early'), length: W("take's length"), sets: W('sets the timing'),
    forLD: W('For Long Distance'), five: W('five voices'), audition: W('auditioned'), cast: W('cast both'), byEar: W('by ear'),
    inOTM: W('In One Too Many'), moving: W('moving type'), only: W('Only the dispatcher'), aloud: W('aloud'),
    apVoices: W('Autopilot voices'), father: W('father'), radio: W('radio'), small: W("A small child's"), stay: W('stay as type'),
    generated: W('A generated'), wrong: W('wrong'),
    ldVoices: W('Long Distance voices'), everyone: W('everyone'), noNarr: W('no narrator'),
    subtitle: W('A spoken subtitle'), plus: W('plus about'),
    inLD: W('In Long Distance'), mouths: W('mouths'), twelve: W('twelve'),
    indep: W('Independent reviewers'), threeCuts: W('three rough cuts'), notReady: W('not ready to lock'),
    oneMore: W('One more round'), fixes: W('fixes'), locked: W('locked'),
    mixed: W('It was mixed'), noMusic: W('no music'), later: W('Three days later'), sparse: W('sparse piano'),
    toMake: W('To make your own'), numbered: W('numbered'), three2: W('Three looks of'), looks2: W('looks of the same'),
    voices2: W('Voices early'), subs2: W('subtitles on'), review: W('Review with fresh'), lock2: W('lock the picture'), mix: W('mix the sound'),
    copy: W('Copy this'), compare: W('compare looks'), same3: W('same moments', { after: W('compare looks') }), next: W('Osita also makes'),
  };
  T.osita = W('Osita', { after: T.won });                 // "and Osita chose it": the chair's tick
  T.both = W('both', { after: T.cast });
  T.wfw2 = W('word for word', { after: T.toMake });
  T.osChose = W('Osita chose', { after: T.later });
  T.end = Wend('scene', { after: T.copy });

  const C = MKG.C, INK = C.INK, WALL = '#F5E2C2';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.5, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  const rise = (g, t, t0, fn, dy, d) => MKD.slideIn(g, t, t0, 0, dy == null ? 40 : dy, fn, d);
  const fromL = (g, t, t0, fn, dx) => MKD.slideIn(g, t, t0, dx == null ? -60 : dx, 0, fn);
  // the author's chair (no lettering here: BUILD.md keeps the name for C05 and C17); its cursor comes from its back
  const chair = (g, x, y, s, o) => MK.chair(g, x, y, s, o || {});

  // ---- the building of chapter 3, as a strip of its six doors
  const BS = 0.88, BX = 70, BY = 1040, G = MKA.buildingGeom(BX, BY, BS), D0 = G.doors[0], Z0 = 1.36, CX0 = 756, CY0 = 702;
  const doorInside = (g, d) => {   // inside the Claude Film door: a dark room, the three films' own frames small on its far wall
    g.fillStyle = '#3B3338'; g.fillRect(d.x, d.y, d.w, d.h);
    const gr = g.createRadialGradient(d.cx, d.y + d.h * 0.42, 2, d.cx, d.y + d.h * 0.42, d.w * 0.8); gr.addColorStop(0, 'rgba(255,214,170,0.45)'); gr.addColorStop(1, 'rgba(255,214,170,0)');
    g.fillStyle = gr; g.fillRect(d.x, d.y, d.w, d.h);
    const pw = d.w * 0.25, ph = pw * 0.56; for (let i = 0; i < 3; i++) { const px = d.x + d.w * (0.08 + i * 0.31), py = d.y + d.h * 0.36; g.fillStyle = '#F3E3C8'; g.fillRect(px - 1.5, py - 1.5, pw + 3, ph + 3); const im = MK.img[['g_otm_hands', 'g_ap_counter', 'g_ld_pillow'][i]]; if (im) MK.drawImg(g, im, px, py, pw, ph, 'cover'); else { g.fillStyle = '#463A33'; g.fillRect(px, py, pw, ph); } }
    g.fillStyle = '#5A4036'; g.fillRect(d.x, d.y + d.h * 0.8, d.w, d.h * 0.2);
  };

  // ---- the three films, each with one of its own frames
  const FILMS = [['ONE TOO MANY', 'g_otm_hands', T.otm - 0.3, -0.012], ['AUTOPILOT', 'g_ap_counter', T.ap, 0.01], ['LONG DISTANCE', 'g_ld_pillow', T.ld, -0.008]];

  // ---- the screenplay page and the parser's window (shots 3 and 4)
  const PG = [110, 120, 760, 820], TM = [960, 120, 880, 560], IDS = MKG.PAGE_ROWS.map(r => r.id);
  const KIND = { S: 'scene', A: 'action', L: 'dialogue' };
  const idAt = i => T.numbers + 0.05 + i * 0.27;

  // ---- One Too Many's board (2400 x 1560): its three looks' columns and three moments' rows, in the image's pixels
  const BCOL = [[152, 872], [889, 1609], [1626, 2346]], BROW = [[282, 684], [702, 1104], [1124, 1526]], BHEAD = 204;
  const SCORES = [125.5, 107, 113];   // A Negative Space, B Recount, C One Rod Too Many (README: 125.5 to 113, and 107)
  const board = (g, x, y, w, o) => { o = o || {}; const k = w / 2400, h = 1560 * k; MKG.print(g, 'g_otm_board', x, y, w, h, o); return { k, h, X: px => x + px * k, Y: py => y + py * k }; };
  const outline = (g, x0, y0, x1, y1, a, col) => { if (!(a > 0)) return; g.save(); g.globalAlpha *= clamp(a, 0, 1); MK.rr(g, x0 - 8, y0 - 8, x1 - x0 + 16, y1 - y0 + 16, 12); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = col; g.stroke(); g.restore(); };

  // ---- Long Distance's first five takes (s), for the voice-first timeline (their lengths, never their words)
  const TAKES = [1.230, 1.047, 2.996, 2.293, 2.152], HOLD = 0.35;
  // the audition rows (shots 10 and 15)
  const AUD = { x0: 400, w: 272, gap: 20, h: 170, rows: [['HIM', 180, C.TEAL], ['HER', 470, C.CORAL]] };
  const tileX = i => AUD.x0 + i * (AUD.w + AUD.gap), T3X = tileX(2) + AUD.w / 2;
  const audition = (g, t, o) => {
    AUD.rows.forEach(([lab, y, col], r) => {
      const t0 = o.appear ? o.appear[r] : -1e9; if (t < t0) return;
      fromL(g, t, t0, () => MK.chip(g, lab, 70, y + AUD.h / 2, { px: 52, color: col, align: 'left' }));
      for (let i = 0; i < 5; i++) rise(g, t, t0 + 0.08 * (i + 1), () => MKG.reel(g, 'g_wf_' + lab.toLowerCase() + '_' + (i + 1), tileX(i), y, AUD.w, AUD.h,
        { n: i + 1, lit: i === 2 ? o.lit[r] : 0, tint: i === 4 ? 'rgba(107,88,160,0.14)' : null, numFill: i === 4 ? C.VIOLET : '#5D6878' }), 30);
      rise(g, t, o.appear ? o.chips[r] : -1e9, () => MK.chip(g, '4 Gemini · 1 ElevenLabs', T3X, y + AUD.h + 52, { px: 48, color: C.SLATE }), 20);
    });
  };
  // Long Distance's take L007 (his line; its words are never on screen): 2.549 s; the film's own mouth steps for it, 12 a second (audio/voice_env.js)
  const L007 = 2.549, ENV = [1, 1, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 1, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0];
  // Long Distance's score: take T2 (72.72 s), its two cues (score_plan.json), the film 8 min 37 s
  const T2 = 72.725, FILM_S = 517, CUES = [['M01', 1.0, 197.5, 225.5], ['M02', 46.22, 477.0, 503.5]];
  // the handbook's Claude Film page, as six rows to tick
  const BOOK_ROWS = [['screenplay → ids', 'numbered'], ['three looks', 'looks2'], ['voices first', 'voices2'], ['fresh review', 'review'], ['picture lock', 'lock2'], ['mix last', 'mix']];

  FILM.seq({
    id: 'F01', title: 'Animated shorts made in code', chapter: 'Animated shorts made in code', from: T.a, bg: WALL,
    sound(S) {
      S.cue('door', T.drawn, { x: 300 }); S.cue('whoosh', T.code + 0.1, { x: 400 });
      FILMS.forEach((f, i) => S.cue('card_land_' + (i + 1), f[2] + 0.12, { x: 330 + i * 630 }));
      S.cue('page_flip', T.each + 0.15, { x: 500 }); S.cue('typing', T.wfw - 0.05, { x: 1400 }); S.cue('click', T.cut + 0.1, { x: 500 });
      S.cue('ding', T.won + 0.12, { x: 400 });
      S.cue('click', T.cast, { x: 1100 }); S.cue('click', T.both, { x: 1100 });
      S.cue('stamp', T.notReady + 0.05, { x: 1300 }); S.cue('lock', T.locked - 0.05, { x: 960 });
      S.cue('page_flip', T.later + 0.1, { x: 1400 }); S.cue('page_flip', T.toMake + 0.3, { x: 700 });
      S.cue('card_land_3', T.copy + 0.3, { x: 960 });
    },
    shots: [
      // ---------------------------------------------------------------- the six doors; Claude Film opens
      { at: T.a, name: 'the building\'s six doors as a strip; on "drawn" the Claude Film door lights and opens; the camera goes in through it', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t;
          const zu = seg(t, T.code - 0.25, T.otm - 0.45, 'inCubic'), cu = seg(t, T.code - 0.25, T.otm - 0.6, 'inOutCubic');
          c.camera({ x: lerp(CX0, D0.cx, cu), y: lerp(CY0, D0.y + D0.h * 0.5, cu), zoom: Z0 * Math.pow(16 / Z0, zu), free: true });
          MKA.sky(g);
          const op = seg(t, T.drawn - 0.05, T.drawn + 0.5), on = t > T.drawn - 0.05;
          MKA.building(g, BX, BY, BS, { open: { 0: op }, lit: on ? [0] : [], inside: { 0: doorInside },
            window: (gg, r) => { const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k); MKA.studio(c); gg.restore(); } });
          // you, on the pavement beside the door, turn to it as it opens
          // you point as the door opens, then walk in through it before the camera follows (no arm across the doorway in the push)
          const wk = FILM.walk(t, T.drawn + 0.55, T.code - 0.3, 300, D0.cx + 18, { s: 0.27 }), inn = seg(t, T.code - 0.55, T.code - 0.3);
          if (inn < 1) hero(c, { x: wk.x, y: BY + 12, s: 0.27, face: -1, pose: wk.moving ? 'walk' : (on ? 'point' : 'stand'), walk: wk.walk, expr: on ? 'happy' : 'neutral', look: [-1, -0.2], turn: 0.3, alpha: 1 - inn, blinks: [T.a + 1.2] });
          c.reset(); STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'Animated shorts made in code');
        } },
      // ---------------------------------------------------------------- the three films
      { at: T.otm - 0.45, name: 'inside: three prints drop in on their names (One Too Many\'s card table, Autopilot\'s counter, Long Distance\'s pillow), each named', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 470 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c, { wall: '#3B3338', floor: '#5A4036' });
          MK.nameChip(g, 'Claude Film', 960, 150, { px: 56, color: C.CORAL });
          FILMS.forEach(([name, im, t0, rot], i) => {
            if (t < t0 - 0.05) return; const k = seg(t, t0 - 0.05, t0 + 0.4, 'outCubic'), x = 80 + i * 590;
            g.save(); g.globalAlpha *= clamp(k * 2.2, 0, 1); g.translate(0, (1 - k) * -90);
            MKG.print(g, im, x, 290, 550, 309, { rot });
            g.restore();
            rise(g, t, t0 + 0.15, () => MK.nameChip(g, name, x + 275, 770, { px: 52, color: C.TEAL }), 30);
          });
        } },
      // ---------------------------------------------------------------- the screenplay goes in; the parser numbers it; the author's cut
      { at: T.each, name: 'a screenplay page (bars, FADE IN:) beside a Claude Code window; it goes in, python3 tools/parse_script.py; the ids light S01 to L002 on the page\'s margin; Claude\'s window holds still while a cursor from the chair strikes A002',
        in: 'cut', push: { from: 1.0, to: 1.025, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F3DCC8');
          const pk = seg(t, T.each + 0.05, T.each + 0.5, 'outCubic');
          const cutK = seg(t, T.cut + 0.1, T.cut + 0.45);
          let P = null;
          g.save(); g.globalAlpha *= clamp(pk * 2, 0, 1); g.translate((1 - pk) * -120, 0);
          P = MKG.page(g, PG[0], PG[1], PG[2], PG[3], {
            tag: id => seg(t, idAt(IDS.indexOf(id)), idAt(IDS.indexOf(id)) + 0.25),
            lit: id => { const a = idAt(IDS.indexOf(id)); return seg(t, a, a + 0.12) * (1 - seg(t, a + 0.35, a + 0.6)); },
            strike: { id: 'A002', k: cutK } });
          g.restore();
          // the page goes in: a copy of it flies into the window
          const fk = seg(t, T.goes - 0.05, T.goes + 0.55, 'inOutCubic');
          if (fk > 0 && fk < 1) {
            const x = lerp(PG[0] + PG[2] / 2, TM[0] + 300, fk), y = lerp(PG[1] + PG[3] / 2, TM[1] + 200, fk) - Math.sin(fk * Math.PI) * 120, s = lerp(0.42, 0.12, fk);
            g.save(); g.globalAlpha *= 1 - seg(t, T.goes + 0.4, T.goes + 0.55); g.translate(x, y); g.scale(s, s); MKG.page(g, -PG[2] / 2, -PG[3] / 2, PG[2], PG[3], {}); g.restore();
          }
          // the parser in Claude's window: the command (lit once typed), then the ids, each lighting in turn
          const rows = [{ who: 'shell', text: 'python3 tools/parse_script.py', at: T.wfw - 0.05, cps: 24, lit: t > T.wfw + 1.25 && t < T.numbers + 0.05 }];
          IDS.forEach((id, i) => { const a = idAt(i); rows.push({ out: (id + '      ').slice(0, 6) + KIND[id[0]], at: a, lit: t >= a && t < a + 0.45, color: '#E8ECF2' }); });
          MKD.slideIn(g, t, T.each + 0.3, 80, 0, () => MKD.term(g, TM[0], TM[1], TM[2], TM[3], { t, px: 40, rows }));
          // the author's cut: a cursor from the chair taps the row; the page row is struck (Claude's window does not change)
          const C0 = chair(g, 1720, 1015, 0.5, {});
          if (P) { const R = P.rows.find(q => q.id === 'A002'); MK.cursorTap(g, P.x0 + 30, R.cy, t, T.cut + 0.1, { dx: C0.top[0] - P.x0 - 30, dy: C0.top[1] - R.cy, lead: 1.0, hold: 1.3, color: C.RED }); }
          const ex = t > T.numbers + 0.4;
          hero(c, { x: 1240, y: 1040, s: 0.36, face: -1, pose: ex && t < T.claude ? 'point' : 'stand', expr: t > T.cut + 0.2 ? 'surprised' : ex ? 'happy' : 'neutral', look: t > T.claude ? [-1, -0.3] : [0, -1], turn: 0.35, blinks: [T.each + 1.6, T.claude + 0.4] });
        } },
      // ---------------------------------------------------------------- three rival looks, the same three moments
      { at: T.then, name: 'One Too Many\'s look board: the three looks\' columns outline in turn on "rival looks", then the three moments\' rows', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#2B2A30');
          const B = board(g, 270, 92, 1380);
          BCOL.forEach(([a, b], i) => outline(g, B.X(a), B.Y(BHEAD), B.X(b), B.Y(1526), seg(t, T.rival + i * 0.22, T.rival + i * 0.22 + 0.2) * (1 - seg(t, T.same - 0.35, T.same - 0.05)), C.ORANGE));
          BROW.forEach(([a, b], i) => outline(g, B.X(152), B.Y(a), B.X(2346), B.Y(b), seg(t, T.same + i * 0.3, T.same + i * 0.3 + 0.2), C.YELLOW));
          hero(c, { x: 1790, y: 1040, s: 0.4, face: -1, pose: t > T.same ? 'point' : 'stand', expr: 'happy', look: [-1, -0.5], turn: 0.3, blinks: [T.then + 1.4] });
        } },
      // ---------------------------------------------------------------- the judges; Negative Space won; the author chose it
      { at: T.forOTM, name: 'three judge windows (story, buildability, craft); the scores roll under the columns, 125.5 · 107 · 113; Negative Space lifts with a star; the chair ticks', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#ECE4D6');
          const B = board(g, 90, 70, 1100);   // (x 90: the 1.02 push keeps it 60 px from the edge)
          // the judges: fresh Claude windows, each with its brief on a chip
          ['story', 'buildability', 'craft'].forEach((role, i) => {
            const y = 150 + i * 270, t0 = T.judges + i * 0.15;
            MKD.slideIn(g, t, t0, 80, 0, () => MK.reviewer(g, MK.REVIEWERS[i], 1480, y, 0.95, { role, px: 48, work: seg(t, t0 + 0.2, T.scored) }));
          });
          // the scores under the columns, rolling up
          const wonK = seg(t, T.won - 0.1, T.won + 0.35, 'outCubic');
          BCOL.forEach(([a, b], i) => {
            const cx = B.X((a + b) / 2), t0 = T.scored + i * 0.12, k = seg(t, t0 + 0.1, t0 + 0.95, 'outCubic'), v = SCORES[i] * k;
            rise(g, t, t0, () => MK.chip(g, k >= 1 ? String(SCORES[i]) : String(Math.round(v)), cx, 850, { px: 64, color: i === 0 && wonK > 0.5 ? C.GREEN : C.SLATE }), 50);
          });
          // the winner lifts out of the board
          if (wonK > 0) {
            const [a, b] = BCOL[0], x0 = B.X(a), y0 = B.Y(BHEAD), w = B.X(b) - x0, h = B.Y(1526) - y0, s = 1 + 0.05 * wonK;
            g.save(); g.translate(x0 + w / 2, y0 + h / 2 - 14 * wonK); g.scale(s, s);
            MKG.print(g, 'g_otm_board', -w / 2, -h / 2, w, h, { src: [a - 10, BHEAD - 10, b - a + 20, 1526 - BHEAD + 20], b: 10, a: clamp(wonK * 3, 0, 1) });
            g.restore();
            const p = FILM.pop(t, T.won + 0.05, 0.4); if (p.on) { g.save(); g.globalAlpha *= p.a; g.translate(B.X(a) + 10, 850); g.scale(p.sx, p.sy); MK.star(g, 0, 0, 42); g.restore(); }
          }
          rise(g, t, T.neg - 0.05, () => MK.nameChip(g, 'Negative Space', 322, 952, { px: 48, color: C.CORAL }), 20);
          chair(g, 1765, 1015, 0.46, { tick: seg(t, T.osita + 0.15, T.osita + 0.5) });
        } },
      // ---------------------------------------------------------------- Autopilot: Through Glass
      { at: T.forAP, name: 'Autopilot\'s counter behind its window fills the frame; THROUGH GLASS; a line traces the pane; it becomes a print beside the rear-view mirror, whose edge is traced', in: 'cut',
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#DDE4EA');
          const sk = seg(t, T.everyShot - 0.1, T.everyShot + 0.5, 'inOutCubic'), z = 1 + 0.05 * seg(t, T.forAP, T.everyShot, 'inOutSine');
          // the counter: full frame (a slow push about the phone and kettle), then a print at the left
          const full = [900 - 900 * z, 420 - 420 * z, 1920 * z, 1080 * z], pr = [90, 250, 840, 472.5], R = full.map((v, i) => lerp(v, pr[i], sk));
          g.save(); g.translate(R[0], R[1]); g.scale(R[2] / 1920, R[3] / 1080);
          if (sk > 0) { g.save(); g.globalAlpha *= sk; MK.rr(g, -14 * 1920 / R[2], -14 * 1080 / R[3], 1920 + 28 * 1920 / R[2], 1080 + 28 * 1080 / R[3], 8); MK.fs(g, '#F3E3C8', 0); g.restore(); }
          MKG.img(g, 'g_ap_counter', 0, 0, 1920, 1080);
          MKG.trace(g, MKG.rrPts(130, 80, 1660, 575, 24), seg(t, T.tg + 0.25, T.tg + 1.25, 'inOutSine'), { lw: 7 * 1920 / R[2], edge: 4 * 1920 / R[2] });
          g.restore();
          // the mirror (the film's own render, no subtitle on it), its edge traced on "framed through a pane"
          const mk = seg(t, T.everyShot + 0.2, T.everyShot + 0.7, 'outCubic');
          if (mk > 0) {
            g.save(); g.globalAlpha *= clamp(mk * 2, 0, 1); g.translate((1 - mk) * 200, 0);
            MKG.print(g, 'g_ap_mirror', 990, 250, 840, 472.5, {});
            const k = 840 / 1920; g.translate(990, 250); g.scale(k, k);
            MKG.trace(g, MKG.rrPts(410, 220, 1078, 412, 200), seg(t, T.framed - 0.1, T.pane + 0.35, 'inOutSine'), { lw: 7 / k, edge: 4 / k });
            g.restore();
          }
          fromL(g, t, T.forAP + 0.3, () => MK.nameChip(g, 'Autopilot', 130, 860, { px: 52, color: '#5D6E82', align: 'left' }));
          fromL(g, t, T.tg, () => MK.nameChip(g, 'Through Glass', 130, 956, { px: 52, color: C.TEAL_D, align: 'left' }));
        } },
      // ---------------------------------------------------------------- voices early: the takes set the timing
      { at: T.voices, name: 'a timeline: five takes drop in as waveform blocks of their own lengths; the subtitle bars and the beats snap to their ends', in: 'cut', push: { from: 1.0, to: 1.02, x: 1100, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#DCEBDD');
          const X0 = 440, X1 = 1580, total = TAKES.reduce((a, b) => a + b, 0) + HOLD * (TAKES.length - 1), pps = (X1 - X0) / total;
          [['VOICES', 290], ['SUBTITLES', 530], ['BEATS', 680]].forEach(([lab, y], i) => { rise(g, t, T.voices + 0.05 + i * 0.1, () => { MK.text(g, lab, 100, y, { px: 48, w: 900, color: C.SLATE }); MK.line(g, X0, y, X1, y, 3, 'rgba(68,80,106,0.3)'); }, 20); });
          let x = X0;
          TAKES.forEach((d, i) => {
            const w = d * pps, t0 = T.voices + 0.2 + i * 0.3, xe = x + w, xi = x;
            rise(g, t, t0, () => MKG.reel(g, 'g_wf_ld_L00' + (i + 1), xi, 190, w, 200, { color: C.TEAL_D }), -50);
            const sk = seg(t, T.length + i * 0.08, T.length + i * 0.08 + 0.3, 'outCubic');
            if (sk > 0) { MK.rr(g, xi, 500, (w + HOLD * pps) * sk, 60, 12); MK.fs(g, C.YELLOW, 3.4); }
            const bk = seg(t, T.sets + i * 0.08, T.sets + i * 0.08 + 0.25);
            if (bk > 0) {
              g.save(); g.globalAlpha *= bk; g.setLineDash([10, 10]); MK.line(g, xe, 405, xe, 655, 3, C.ORANGE); g.setLineDash([]);
              g.translate(xe, 680); g.rotate(Math.PI / 4); MK.rr(g, -18, -18, 36, 36, 4); MK.fs(g, C.ORANGE, 3.4); g.restore();
            }
            x = xe + HOLD * pps;
          });
          hero(c, { x: 1745, y: 1040, s: 0.55, face: -1, pose: t > T.length - 0.2 ? 'point' : 'stand', expr: t > T.sets ? 'happy' : 'neutral', look: [-1, -0.6], turn: 0.3, blinks: [T.voices + 1.1] });
        } },
      // ---------------------------------------------------------------- Long Distance's audition
      { at: T.forLD, name: 'Long Distance\'s audition: five reels for him, five for her (4 Gemini · 1 ElevenLabs); a cursor from the chair lights reel 3 in both rows; the chair ticks', in: 'cut', push: { from: 1.0, to: 1.02, x: 1000, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6DCC6');
          rise(g, t, T.forLD + 0.05, () => MK.nameChip(g, 'Long Distance', 960, 105, { px: 52, color: C.SLATE }), 20);
          audition(g, t, { appear: [T.five - 0.1, T.audition - 0.1], chips: [T.audition + 0.4, T.audition + 0.55], lit: [seg(t, T.cast, T.cast + 0.2), seg(t, T.both, T.both + 0.2)] });
          const C0 = chair(g, 1720, 1015, 0.42, { tick: seg(t, T.byEar + 0.1, T.byEar + 0.45) });
          const y1 = AUD.rows[0][1] + AUD.h / 2, y2 = AUD.rows[1][1] + AUD.h / 2;
          if (t < T.both - 0.05) MK.cursorTap(g, T3X, y1, t, T.cast, { dx: C0.top[0] - T3X, dy: C0.top[1] - y1, lead: 0.8, hold: 0 });
          else MK.cursorTap(g, T3X, y2, t, T.both, { dx: 0, dy: y1 - y2, lead: 0.3, hold: 1.2 });
        } },
      // ---------------------------------------------------------------- One Too Many: moving type (the film itself, silent)
      { at: T.inOTM, name: 'One Too Many\'s Seven Hands plays on a monitor (picture only): \'What?\', then "Who\'s that for?" as moving type; you watch', in: 'cut',
        clips: [{ name: 'g_otm_type_v', rect: [120, 70, 1424, 801], srcIn: 0, audio: false }],
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          MKA.clipStill(c, c.shot.clips[0], 'g_otm_type_in', { bezel: 'monitor' });
          MK.nameChip(g, 'One Too Many', 832, 962, { px: 52, color: C.CORAL });
          hero(c, { x: 1745, y: 1040, s: 0.55, face: -1, pose: 'stand', expr: t > T.moving ? 'happy' : 'neutral', look: [-1, -0.25], turn: 0.3, blinks: [T.inOTM + 1.3] });
        } },
      // ---------------------------------------------------------------- only the dispatcher speaks aloud
      { at: T.only, name: 'the friends\' lines as type, each with a muted speaker; under them the dispatcher\'s nine phone takes as one waveform on a call strip', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#2B2A30');
          [['What?', '#7DB3E8', 160, 600], ["Who's that for?", '#E8574C', 820, 940]].forEach(([s, col, x, w], i) => rise(g, t, T.only + 0.05 + i * 0.15, () => {
            MK.rr(g, x + 10, 162, w, 190, 22); g.fillStyle = 'rgba(0,0,0,0.35)'; g.fill(); MK.rr(g, x, 150, w, 190, 22); MK.fs(g, '#1A1A1F', 4.6);
            MK.text(g, s, x + 44, 245, { px: 84, w: 900, color: col }); MKG.muted(g, x + w - 84, 245, 1.0);
          }, 30));
          const sk = seg(t, T.only + 0.35, T.only + 0.7, 'outCubic');
          if (sk > 0) {
            g.save(); g.globalAlpha *= clamp(sk * 2, 0, 1); g.translate(0, (1 - sk) * 40);
            MK.rr(g, 160, 470, 1600, 240, 120); MK.fs(g, '#1F3A3A', 4.6);
            g.beginPath(); g.arc(280, 590, 84, 0, 7); MK.fs(g, C.TEAL, 4); MKG.handset(g, 280, 596, 0.72);
            MKD.wave(g, 'g_wf_dispatcher', 400, 500, 1300, 180, { color: '#8FE0C8', reveal: seg(t, T.only + 0.5, T.aloud + 0.8) });
            g.restore();
          }
          rise(g, t, T.only + 0.45, () => MK.nameChip(g, 'Dispatcher', 160, 810, { px: 52, color: C.TEAL, align: 'left' }), 20);
          rise(g, t, T.aloud, () => MK.chip(g, '9 lines', 1760, 810, { px: 52, color: C.ORANGE, align: 'right' }), 20);
        } },
      // ---------------------------------------------------------------- Autopilot: a father and a radio voiced; a child's lines as type
      { at: T.apVoices, name: 'Autopilot\'s voices, quiet: a father\'s take and the radio\'s as waveforms; a line of type with an empty slot where a voice would be; the camera settles on it and the slot fades', in: 'cut',
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#DDE4EA');
          // the camera settles on the line of type as the voiced rows wash out (a calm hold, nothing from the film's ending)
          const ck = seg(t, T.generated - 0.1, T.generated + 1.6, 'inOutSine');
          c.camera({ x: lerp(960, 900, ck), y: lerp(540, 640, ck), zoom: lerp(1, 1.15, ck) });
          const dim = 1 - 0.68 * ck;
          if (dim > 0) {
            fromL(g, t, T.apVoices + 0.1, () => { g.globalAlpha *= Math.max(0, 1 - 1.6 * ck); MK.nameChip(g, 'Autopilot', 100, 110, { px: 52, color: '#5D6E82', align: 'left' }); });
            rise(g, t, T.father - 0.15, () => { g.globalAlpha *= dim; MKG.father(g, 230, 310, 1.05); MKG.reel(g, 'g_wf_ap_father', 380, 220, 1160, 160, { color: '#4F6478' }); }, 30);
            rise(g, t, T.radio - 0.15, () => { g.globalAlpha *= dim; MKG.radio(g, 230, 520, 1.05); MKG.reel(g, 'g_wf_ap_radio', 380, 430, 1160, 160, { color: '#4F6478' }); }, 30);
          }
          rise(g, t, T.small - 0.05, () => {
            MKG.typeIcon(g, 230, 692, 1.05);
            MK.rr(g, 380, 656, 560, 76, 14); MK.fs(g, C.YELLOW, 3.4); MK.text(g, '…', 660, 686, { px: 64, w: 900, align: 'center', color: INK });
          }, 30);
          const ek = seg(t, T.stay, T.stay + 0.4) * (1 - seg(t, T.wrong, T.wrong + 1.4, 'inOutSine'));
          if (ek > 0) { g.save(); g.globalAlpha *= ek; g.setLineDash([16, 14]); MK.rr(g, 380, 780, 1160, 130, 16); g.lineWidth = 4.6; g.strokeStyle = '#8D9AA8'; g.stroke(); g.restore(); }
        } },
      // ---------------------------------------------------------------- Long Distance: everyone voiced, no narrator
      { at: T.ldVoices, name: 'Long Distance\'s rows again with the chosen reels lit; a narrator row below stays empty and is crossed', in: 'cut', push: { from: 1.0, to: 1.02, x: 1000, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6DCC6');
          MK.nameChip(g, 'Long Distance', 960, 105, { px: 52, color: C.SLATE });
          audition(g, t, { lit: [1, 1] });
          rise(g, t, T.everyone + 0.2, () => {
            MK.chip(g, 'NARRATOR', 70, 855, { px: 48, color: '#9AA1AC', align: 'left' });
            g.save(); g.setLineDash([16, 14]); MK.rr(g, AUD.x0, 795, tileX(4) + AUD.w - AUD.x0, 120, 16); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fill(); g.lineWidth = 4.6; g.strokeStyle = '#9AA1AC'; g.stroke(); g.restore();
          }, 30);
          MKD.popAt(g, t, T.noNarr + 0.1, T3X, 855, () => MKD.cross(g, T3X, 855, 52, { color: C.RED }), 0.35);
        } },
      // ---------------------------------------------------------------- the subtitle hold: the take, plus a third of a second
      { at: T.subtitle, name: 'one take (his "I love this one.") as a block; its subtitle bar grows under the playhead to the take\'s end, then a little further: take + 0.35 s', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#EFE3CC');
          const X0 = 200, Wt = 1300, ext = HOLD / L007 * Wt, tp = T.subtitle + 0.15, u = (t - tp) / L007, ue = (t - tp - L007) / HOLD;
          rise(g, t, T.subtitle, () => MKG.reel(g, 'g_wf_ld_L007', X0, 200, Wt, 230, { color: C.TEAL_D }), 30);
          MK.text(g, 'LONG DISTANCE', X0, 140, { px: 48, w: 900, color: C.SLATE });
          if (u > 0) {
            const w = Wt * clamp(u, 0, 1) + ext * clamp(ue, 0, 1);
            MK.rr(g, X0, 510, Math.max(28, w), 96, 14); MK.fs(g, C.YELLOW, 3.4);
            if (ue > 0) { g.save(); MK.rr(g, X0, 510, w, 96, 14); g.clip(); g.fillStyle = 'rgba(236,149,71,0.55)'; g.fillRect(X0 + Wt, 510, ext, 96); g.restore(); MK.rr(g, X0, 510, w, 96, 14); MK.fs(g, null, 3.4); }
            g.save(); MK.rr(g, X0, 510, Math.max(28, w), 96, 14); g.clip(); MK.text(g, '…', X0 + 36, 559, { px: 60, w: 800, color: INK });   // (its words stay off screen: only the take's length) g.restore();
            const ph = X0 + w; if (u < 1 || ue < 1) { MK.line(g, ph, 180, ph, 626, 6, C.RED); g.beginPath(); g.arc(ph, 180, 11, 0, 7); MK.fs(g, C.RED, 3); }
          }
          // the brackets: the take, and the hold after it
          rise(g, t, tp + L007 - 0.1, () => {
            const by = 672; MK.line(g, X0, by, X0 + Wt, by, 6, C.SLATE); MK.line(g, X0, by - 16, X0, by + 4, 6, C.SLATE); MK.line(g, X0 + Wt, by - 16, X0 + Wt, by + 4, 6, C.SLATE);
            MK.line(g, X0 + Wt + 8, by, X0 + Wt + ext, by, 8, C.ORANGE); MK.line(g, X0 + Wt + ext, by - 16, X0 + Wt + ext, by + 4, 6, C.ORANGE);
          }, 10);
          rise(g, t, T.plus + 0.1, () => MK.chip(g, 'take + 0.35 s', X0 + Wt + ext / 2 - 40, 770, { px: 56, color: C.ORANGE }), 30);
          hero(c, { x: 1040, y: 1040, s: 0.42, face: 1, pose: t > T.plus ? 'point' : 'stand', expr: t > T.plus + 0.3 ? 'happy' : 'neutral', look: [1, -0.5], turn: 0.3, blinks: [T.subtitle + 1.2] });
        } },
      // ---------------------------------------------------------------- the mouths follow each take, twelve times a second
      { at: T.inLD, name: 'a cartoon mouth (no face) opens and closes on the same take\'s twelve steps a second (the film\'s own envelope): a row of dots over its waveform, a playhead', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F3DCC8');
          MK.nameChip(g, 'Long Distance', 100, 110, { px: 52, color: C.SLATE, align: 'left' });
          const tp = T.mouths, u = (t - tp) / L007, i = Math.floor((t - tp) * 12), v = i >= 0 && i < ENV.length ? ENV[i] : 0;
          MK.rr(g, 112, 226, 560, 480, 30); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill(); MK.rr(g, 100, 210, 560, 480, 30); MK.fs(g, '#FFF1E2', 4.6);
          MKG.mouth(g, 380, 430, 1.75, v);
          const X0 = 740, Wd = 1100, step = Wd / (L007 * 12);
          ENV.forEach((e, j) => { const x = X0 + (j + 0.5) * step, on = t >= tp + j / 12; g.beginPath(); g.arc(x, 260, 8 + e * 4.5, 0, 7); MK.fs(g, on && u <= 1.05 ? C.ORANGE : on ? '#E9B27E' : '#C9C2B8', 2.4); });
          MKD.wave(g, 'g_wf_ld_L007', X0, 330, Wd, 250, { color: C.TEAL_D, playhead: u > 0 && u < 1 ? u : null });
          MKD.slideIn(g, t, T.twelve, 0, 30, () => MK.chip(g, '12 a second', X0 + Wd / 2, 680, { px: 56, color: C.ORANGE }));
          hero(c, { x: 1740, y: 1040, s: 0.42, face: -1, pose: 'stand', expr: t > T.twelve ? 'happy' : 'neutral', look: [-1, -0.55], turn: 0.3, blinks: [T.inLD + 0.9, T.twelve + 0.6] });
        } },
      // ---------------------------------------------------------------- three rough cuts reviewed; not ready to lock
      { at: T.indep, name: 'two reviewer windows over each of three film cans (CUT 1 · 9:08, CUT 2 · 8:45, CUT 3 · 8:43); a stamp on the third: NOT READY TO LOCK; you react', in: 'cut', push: { from: 1.0, to: 1.02, x: 820, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#EDE3F0');
          const CUTS = [['CUT 1 · 9:08', 300], ['CUT 2 · 8:45', 810], ['CUT 3 · 8:43', 1320]];
          CUTS.forEach(([lab, x], i) => {
            [-108, 108].forEach((dx, j) => { const t0 = T.indep + (i * 2 + j) * 0.1; rise(g, t, t0, () => MK.reviewer(g, MK.REVIEWERS[(i + j) % 3], x + dx, 400, 0.9, { work: seg(t, t0 + 0.2, T.threeCuts + 0.6) }), 30); });
            rise(g, t, T.threeCuts + i * 0.2, () => { MK.filmCan(g, x, 790, 0.78, { base: true, label: null }); MK.chip(g, lab, x, 875, { px: 52, color: C.SLATE }); }, 40);
          });
          MKG.stamp(g, 1320, 640, 'NOT READY TO LOCK', seg(t, T.notReady - 0.05, T.notReady + 0.3), { px: 52, rot: -0.1 });
          const hit = t > T.notReady + 0.1;
          hero(c, { x: 1790, y: 1040, s: 0.44, face: -1, pose: hit ? 'shrug' : 'stand', expr: hit ? 'surprised' : 'neutral', look: [-1, -0.4], turn: 0.3, blinks: [T.indep + 1.5] });
        } },
      // ---------------------------------------------------------------- one more round of fixes; the picture locks
      { at: T.oneMore, name: 'the last fixes tick (Q09, Q10, Q11); a padlock closes on a strip of film: 24 Nov', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#DCEBDD');
          ['Q09', 'Q10', 'Q11'].forEach((q, i) => rise(g, t, T.oneMore + 0.15 + i * 0.25, () => {
            const x = 660 + i * 300; MK.chip(g, q, x - 30, 240, { px: 60, color: C.SLATE }); g.save(); g.globalAlpha *= seg(t, T.oneMore + 0.3 + i * 0.25, T.oneMore + 0.5 + i * 0.25); MK.tickMark(g, x + 92, 234, 32); g.restore();
          }, 30));
          MKG.strip(g, 160, 440, 1600, 280, { n: 7, fills: ['#5B6B7E', '#C98E6A', '#4D5A6C', '#D8B48A'] });
          const lk = seg(t, T.locked - 0.35, T.locked + 0.05);
          MKD.popAt(g, t, T.locked - 0.55, 960, 610, () => MK.padlock(g, 960, 610, 1.7, lk), 0.4);
          MKD.slideIn(g, t, T.locked + 0.1, 0, 30, () => MK.chip(g, '24 Nov', 960, 870, { px: 56, color: C.TEAL }));
        } },
      // ---------------------------------------------------------------- mixed with no music; three days later
      { at: T.mixed, name: 'a mixing desk: voices and effects up, the music fader slides to zero; "No music."; a calendar page flips from 24 to 27 Nov', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          const mk = seg(t, T.noMusic - 0.2, T.noMusic + 0.35, 'inOutCubic');
          MKG.mixer(g, 140, 170, 780, 700, [{ name: 'VOICES', level: 0.74, color: '#9FD6C9' }, { name: 'EFFECTS', level: 0.52, color: '#C9D0D8' }, { name: 'MUSIC', level: 0.45 * (1 - mk), color: '#F29A8E' }]);
          rise(g, t, T.noMusic + 0.25, () => { MKD.card(g, 1080, 200, 620, 150, {}); MK.text(g, 'No music.', 1390, 276, { px: 64, w: 900, align: 'center', color: INK }); }, 30);
          rise(g, t, T.later - 0.35, () => MKG.calendar(g, 1390, 690, 1.0, 24, 27, seg(t, T.later + 0.1, T.later + 0.6, 'inOutCubic')), 40);
        } },
      // ---------------------------------------------------------------- the sparse piano score: two cues from one take
      { at: T.osChose, name: 'one score take (T2) with its two cue windows, M01 and M02; they slide down onto Long Distance\'s timeline at 197.5 s and 477 s; the chair ticks', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#E6EEF4');
          const X0 = 160, Wd = 1600, k = seg(t, T.sparse - 0.05, T.sparse + 0.6, 'inOutCubic');
          MKG.reel(g, 'g_wf_ld_T2', X0, 190, Wd, 170, { color: '#5D6E82' });
          // the film's timeline
          MK.rr(g, X0, 650, Wd, 50, 25); MK.fs(g, '#C9D3DC', 4); MK.nameChip(g, 'Long Distance', X0, 785, { px: 48, color: C.SLATE, align: 'left' });
          CUES.forEach(([id, from, s0, s1], i) => {
            const d = s1 - s0, ax = X0 + Wd * from / T2, aw = Wd * d / T2, bx = X0 + Wd * s0 / FILM_S, bw = Wd * d / FILM_S;
            const x = lerp(ax, bx, k), w = lerp(aw, bw, k), y = lerp(180, 640, k), h = lerp(190, 70, k);
            const a = seg(t, T.osChose + 0.15 + i * 0.12, T.osChose + 0.4 + i * 0.12); if (a <= 0) return;
            g.save(); g.globalAlpha *= a; MK.rr(g, x, y, w, h, 12); g.fillStyle = 'rgba(236,149,71,0.35)'; g.fill(); g.lineWidth = 6; g.strokeStyle = C.ORANGE; g.stroke();
            MK.chip(g, id, x + w / 2, y - 50, { px: 48, color: C.ORANGE }); g.restore();
          });
          chair(g, 1720, 1015, 0.4, { tick: seg(t, T.osChose + 0.3, T.osChose + 0.65) });
        } },
      // ---------------------------------------------------------------- to make your own: the handbook's Claude Film page
      { at: T.toMake, name: 'the handbook opens on its Claude Film page; its six rows tick as they are named; beside it the board, a voice-first timeline, then the score plan\'s cues', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F3E6CF');
          const ok = seg(t, T.toMake + 0.25, T.toMake + 0.85, 'inOutCubic');
          MK.book(g, 960, 330, 1.2, {
            open: ok,
            left: (q, x, y, w, h) => {
              MK.text(q, 'Claude Film', x + w / 2, y + 90, { px: 64, w: 900, align: 'center', color: C.CORAL });
              MKG.strip(q, x + 70, y + 170, w - 140, 120, { n: 4, fills: ['#5B6B7E', '#C98E6A', '#4D5A6C', '#D8B48A'] });
              MK.star(q, x + w / 2, y + 340, 34);
            },
            right: (q, x, y, w, h) => {
              BOOK_ROWS.forEach(([s, key], i) => {
                const ry = y + 62 + i * 58, tk = seg(t, T[key] + 0.05, T[key] + 0.3);
                MK.rr(q, x + 34, ry - 18, 36, 36, 7); MK.fs(q, '#FFFFFF', 3);
                MK.text(q, s, x + 96, ry, { px: 48, w: 800, color: tk > 0 ? INK : '#6A7180' });
                if (tk > 0) { q.save(); q.globalAlpha *= tk; MK.tickMark(q, x + 54, ry - 2, 22); q.restore(); }
              });
            },
          });
          // under the page: the board on "three looks", the voice-first timeline on "voices early", the score plan's cues on "review"
          const B1 = clamp(seg(t, T.three2 - 0.1, T.three2 + 0.3) * (1 - seg(t, T.voices2 - 0.4, T.voices2 - 0.1)), 0, 1);
          if (B1 > 0) { g.save(); g.globalAlpha *= B1; g.translate(0, (1 - B1) * 40); board(g, 600, 650, 540, { rot: 0.012 }); g.restore(); }
          const B2 = clamp(seg(t, T.voices2 - 0.1, T.voices2 + 0.3) * (1 - seg(t, T.review - 0.4, T.review - 0.1)), 0, 1);
          if (B2 > 0) {
            g.save(); g.globalAlpha *= B2; g.translate(0, (1 - B2) * 40); MKD.card(g, 520, 650, 700, 330, {});
            let x = 560; const pps = 620 / 4.6;
            [1.23, 1.05, 2.0].forEach((d, i) => {
              const w = d * pps; MKG.reel(g, 'g_wf_ld_L00' + (i + 1), x, 690, w, 130, { color: C.TEAL_D });
              if (t > T.subs2 + i * 0.1) { MK.rr(g, x, 860, w + HOLD * pps, 52, 10); MK.fs(g, C.YELLOW, 3.4); }
              x += w + HOLD * pps;
            });
            g.restore();
          }
          const B3 = seg(t, T.review - 0.1, T.review + 0.3);
          if (B3 > 0) {
            g.save(); g.globalAlpha *= B3; g.translate(0, (1 - B3) * 40);
            MK.term(g, 470, 655, 860, 320, { title: 'score_plan.json', px: 34, lines: [{ text: '{ "id": "M01",', color: '#FFE08A', lit: true }, { text: '  "start_s": 197.5, "end_s": 225.5 },', color: '#9FE0A8' },
              { text: '{ "id": "M02",', color: '#FFE08A' }, { text: '  "start_s": 477.0, "end_s": 503.5 }', color: '#9FE0A8' }] });
            g.restore();
          }
          hero(c, { x: 1700, y: 1040, s: 0.44, face: -1, pose: t > T.numbered && t < T.numbered + 1.4 ? 'point' : 'stand', expr: 'happy', look: [-1, -0.6], turn: 0.3, blinks: [T.toMake + 1.4, T.voices2 + 0.5, T.lock2 + 0.3] });
        } },
      // ---------------------------------------------------------------- Copy this
      { at: T.copy, name: 'Copy this: the board, small, its looks outlined in turn on "compare", then a moment\'s row; you, thumbs up', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#ECE4D6');
          const B = board(g, 560, 120, 800, { rot: -0.01 });
          BCOL.forEach(([a, b], i) => outline(g, B.X(a), B.Y(BHEAD), B.X(b), B.Y(1526), seg(t, T.compare + i * 0.18, T.compare + i * 0.18 + 0.2) * (1 - seg(t, T.same3 - 0.3, T.same3)), C.ORANGE));
          outline(g, B.X(152), B.Y(BROW[1][0]), B.X(2346), B.Y(BROW[1][1]), seg(t, T.same3, T.same3 + 0.25), C.YELLOW);
          hero(c, { x: 1700, y: 1040, s: 0.5, face: -1, pose: t > T.copy + 0.5 ? 'thumbs_up' : 'stand', expr: 'happy', look: [-1, -0.3], turn: 0.3, blinks: [T.copy + 1.6] });
          MK.copyCard(c, 'Same three moments, three looks', T.copy + 0.25, T.next + 0.3);
        } },
    ],
  });
})();
