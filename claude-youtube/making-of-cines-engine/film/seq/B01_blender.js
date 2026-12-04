/* B01 · A DOCUMENTARY BUILT IN BLENDER ("Those were two films." to "before you polish a still."; design/SCRIPT_C22.md)
   How The Prize That Became a Prison is made: a true-story documentary, not finished, not merged. Outside the building of
   chapter 3 the AI Film door closes on the two posters, Claude YouTube and Claude Blender light, and you walk in: a dark room,
   one screen, the film's check-in hall (a real 1920x1080 frame), its airport contact sheet; the progress strip stops short
   (animatic v3.7 · 14:49 · 186 shots) and the branch (47a49e82, 30 Nov) has not joined main. Then the recipe, a step number
   on the clipboard for each: 1 Blender as a Python package, no window (the real commands); 2 a scene is a script (the head of
   the corridor's module beside the frame it makes; a .blend drops out); 3 the people (the ten statues' line-up, person(...);
   a caption tag flicked away; a street of blank signs); 4 props from Tripo (prompt 9, the settings, 30 credits, "Proceed";
   the three handbags; 26 props, 830 reference credits; a desk that came back as loose parts: 22 good, 2 usable with care,
   2 misses); 5 rooms in code (one set through four of its cameras; a camera as one line of data); 6 Cycles on four cores
   (the frame clears from noise, then the grade as a wipe from the raw frame); 7 three agents and three mailboxes, a fresh
   critic with eight scores, and the scores under the bar (best 7.0, then 5.75); 8 the author's verdict (still plates with
   2D pushes, rejected; the director's chair turns away); 9 the two references, measured (14 of 16); 10 the statues stay
   posed and the camera moves (the path over the real set; five animated moments as icons); 11 rented graphics cards (three
   runs, 496.62 Higgsfield credits, tests included; the author's ceiling, 300 to 500). Copy this: a ruler on the reference,
   a moving minute in front of the stack of sets.
   No real person's name, photograph or archive picture is shown; no stage list, no real call from people.py; the two
   reference films and their maker are never named or shown. Every picture is the film's own Blender frame, read from its
   branch by tools/media/e.sh. Facts: research/05_prize_blender.md and the files it names, read again on the branch. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('Those were two films'));
  const { seg, clamp, lerp } = FILM;
  MK.add({
    e_checkin_wide: 'out/media/e/e_checkin_wide.jpg', e_sheet_airport: 'out/media/e/e_sheet_airport.jpg', e_corridor: 'out/media/e/e_corridor.jpg',
    e_corridor_raw: 'out/media/e/e_corridor_raw.png', e_lineup: 'out/media/e/e_lineup.jpg', e_two_shot: 'out/media/e/e_two_shot.jpg', e_street: 'out/media/e/e_street.jpg',
    e_handbags: 'out/media/e/e_handbags.jpg', e_board_checkin: 'out/media/e/e_board_checkin.jpg',
    e_arrest_1: 'out/media/e/e_arrest_1.jpg', e_arrest_2: 'out/media/e/e_arrest_2.jpg', e_arrest_3: 'out/media/e/e_arrest_3.jpg', e_arrest_4: 'out/media/e/e_arrest_4.jpg',
  });
  const T = {
    a: W('Those were two films'), same: W('The same engine makes'), kinds: W('other kinds'),
    prize: W('The Prize That Became'), doc: W('documentary'), builtIn: W('built in Blender'), isnt: W("It isn't finished"), heres: W("Here's how you make"),
    installs: W('Blender installs'), pkg: W('Python package'), runs: W('and runs with no'), noWin: W('no window'),
    every: W('Every scene is'), script: W('Python script'),
    people: W('The people are free'), bodies: W('bodies'), finished: W('finished as'),
    chose: W('Osita chose'), so: W('so the picture reads'), recon: W('reconstruction'), without: W('without a label'), label: W('label'),
    props: W('Props come from'), turns: W('which turns text'), text: W('text into'), models: W('models'), after: W('after', { after: W('which turns text') }), go: Wend('go', { after: W('which turns text') }),
    single: W('Single objects work'), work: Wend('objects work'), cameBack: W('came back as loose'), loose: W('loose parts'),
    rooms: W('So rooms are built'), code: W('in code'), module: W('one module per set'), cameras: W('cameras included'),
    cycles: W("Blender's Cycles engine"), renders: W('renders a still'), minutes: W('minutes'), cores: W("on Claude's four cores"), four: W('four cores'),
    claude: W('Claude and Codex'), codex: W('Codex'), openai: W("OpenAI's coding agent"), fresh: W('A fresh agent'), scored: W('scored each one'),
    nineteen: W('Nineteen sets'), seventy: W('seventy saved critiques'), notOne: W('Not one passed'), passed: W('passed'),
    day: W('On day three'), said: W('Osita said'), dont: W("I don't want"), still: W('still pictures'),
    picked: W('Osita had picked'), twoRef: W('two reference films'), asked: W('and asked Claude'), watch: W('watch them'), measured: W('Claude measured both'), both: Wend('measured both'),
    inOne: W('In one'), stays: W('stays still'), fourteen: W('fourteen of sixteen'), sixteen: W('sixteen'), sampled: W('sampled'), only: W('Only the camera moves'),
    so2: W('So the statues stay posed'), posed: W('posed'), few: W('only a few moments'), animated: W('animated'),
    those: W('Those shots rendered'), rented: W('rented graphics cards'), just: W('just under'), tests: W('tests included'),
    copy: W('Copy this'), measure: W('measure your reference'), show: W('Show a moving minute'), before: W('before you polish'),
  };
  T.built = W('built', { after: T.openai });                    // "built [the] sets"
  T.camMoves = W('the camera moves', { after: T.so2 });
  T.bags = T.go + 0.2;                                          // the cut to what came back, a beat after "go"
  T.desk = T.work + 0.35;                                       // "A check-in desk ...": the breath after "Single objects work."

  T.next = FILM.W('The same engine also makes');
  const C = MKE.C, INK = C.INK, WALL = C.WALL, WARM = C.WARM, DARK = '#252A33';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.5, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));

  // the recipe's eleven steps: the number on the small clipboard, top left
  const STEPS = [[1, T.installs, T.every], [2, T.every, T.people], [3, T.people, T.props], [4, T.props, T.rooms], [5, T.rooms, T.cycles], [6, T.cycles, T.claude],
    [7, T.claude, T.day], [8, T.day, T.picked], [9, T.picked, T.so2], [10, T.so2, T.those], [11, T.those, T.copy]];
  const step = c => { const s = STEPS.find(q => c.t >= q[1] && c.t < q[2]); if (s) MKE.step(c, s[0], s[1], s[2]); };

  // ---- shot 1: the building of chapter 3 (the same place and size)
  const BS = 0.88, BX = 70, BY = 1040, G = MKA.buildingGeom(BX, BY, BS), D5 = G.doors[5], D4 = G.doors[4];
  const posters = (g, d) => {   // inside the AI Film door: the two films' posters
    g.fillStyle = '#3B2F2A'; g.fillRect(d.x, d.y, d.w, d.h); const pw = d.w - 22, ph = pw * 9 / 16;
    [['a_poster_woh', 20], ['a_poster_dw', 20 + ph + 16]].forEach(([im, dy]) => { MK.drawImg(g, MK.img[im], d.x + 11, d.y + dy, pw, ph, 'cover'); g.lineWidth = 2; g.strokeStyle = INK; g.strokeRect(d.x + 11, d.y + dy, pw, ph); });
  };
  const darkRoom = (g, d) => {   // inside the other two doors: the dark room, a screen's glow
    g.fillStyle = DARK; g.fillRect(d.x, d.y, d.w, d.h); const gr = g.createRadialGradient(d.cx, d.y + d.h * 0.4, 4, d.cx, d.y + d.h * 0.4, d.w * 0.7); gr.addColorStop(0, 'rgba(150,175,215,0.35)'); gr.addColorStop(1, 'rgba(150,175,215,0)'); g.fillStyle = gr; g.fillRect(d.x, d.y, d.w, d.h);
  };

  // ---- the render command (the form in the film's HANDOFF.md), the corridor module's head (wrapped), the Tripo prompt
  const CMD = '~/bpyenv/bin/python -I scenes/shoot.py -- checkin_hall wide out/stages/checkin_hall/wide.png --res 960x540 --spp 24';
  const HEAD = ['"""Stage: the detention corridor at', 'night and the visitation room off it', '...', 'A long corridor in a detention centre', 'after lights-out: painted block walls',
    'with a satin dado, a dark stripe and', 'a kick plate, caged fluorescent', 'fittings down the soffit ...', '', 'Cameras: corridor (one-point down the', 'corridor), door (controlled close-up',
    "on a cell door's barred window ...),", 'chair ..., envelope ...', '"""', 'EXPOSURE = -1.5', 'CAMERAS = { ... }'];
  const PROMPT9 = 'An airport luggage trolley, chrome-grey tubular steel frame, a flat wire-mesh base platform low to the ground, an upright back frame, a push handle with a brake bar, four small black wheels, empty, realistic.';
  const HEADER = '### 2026-11-27 03:10 UTC · REQUEST C3 · to CLAUDE · critique';
  const SCORES = ['composition', 'lighting', 'materials', 'set dressing', 'grounding and scale', 'cast', 'story read', 'technical'];
  // the mean of the eight scores at each saved critique, set by set, in the order they were saved (research/05 §2.10, from the
  // JSON files on the branch); the best-scored set first. Unlabelled on screen.
  const MEANS = [[4.8, 5.9, 6.62, 7.0, 5.75], [6.75], [5.4, 6.31, 6.69, 5.5, 5.38, 5.81], [4.6, 5.1, 5.1, 5.12, 5.75, 5.62, 6.0, 6.12, 6.38], [5.2, 6.25, 5.75, 5.75, 5.75, 6.38],
    [4.4, 5.4, 5.3, 5.31, 5.94, 6.06, 6.12, 6.25], [5.1, 5.9, 6.0, 6.25, 5.5, 5.75, 5.75, 5.75, 5.62, 5.5, 5.62], [5.2, 6.25, 5.44], [5.1, 4.8, 5.9, 5.81, 6.19, 5.94, 6.06, 5.5, 5.56, 5.62],
    [5.1, 5.9, 6.12], [5.0, 6.12], [4.81, 6.0], [5.69, 5.88], [5.0, 5.0, 5.88, 5.88, 5.25, 5.31], [5.25, 5.5, 5.75], [5.0, 5.62, 5.75], [5.69, 5.69], [5.69, 5.5, 5.0, 5.38], [4.75, 5.19, 5.44, 5.56]];
  // the camera's path past the posed figure: the same curve in the diagram and over the real set
  const PATH = [360, 900, 960, 1050, 1560, 900];

  FILM.seq({
    id: 'B01', title: 'A documentary built in Blender', chapter: 'A documentary built in Blender', from: T.a, bg: WALL,
    sound(S) {
      S.cue('door', T.a + 0.9, { x: D4.cx }); S.cue('door', T.same + 0.1, { x: D5.cx }); S.cue('footsteps', T.same + 0.45, { n: 4, x: 1200 }); S.cue('whoosh', T.prize - 0.45, { x: 1300 });
      S.cue('card_land_1', T.doc - 0.1, { x: 1500 }); S.cue('card_land_2', T.heres + 0.2, { x: 900 });
      STEPS.forEach(s => S.cue('silent_click', s[2] - 0.4, { x: 120 }));
      S.cue('typing', T.installs + 0.15, { x: 700 }); S.cue('typing', T.runs, { x: 900 }); S.cue('found', T.noWin + 0.5, { x: 1400 });
      S.cue('thud', T.script + 0.55, { x: 1250 });
      S.cue('whoosh_2', T.recon + 0.15, { x: 500 });
      S.cue('stamp', T.after + 0.32, { x: 700 });
      S.cue('thud', T.desk + 0.45, { x: 700 }); S.cue('pile_topple', T.loose - 0.2, { x: 700 });
      S.cue('page_flip', T.built + 0.5, { x: 1000 });
      S.cue('sad_note', T.notOne + 0.25, { x: 1100 });
      S.cue('power_down', T.dont + 0.6, { x: 900 }); S.cue('chairs', T.still + 0.05, { x: 1620 });
      S.cue('unroll', T.twoRef - 0.05, { x: 900 }); S.cue('ding', T.fourteen + 0.15, { x: 700 });
      S.cue('vault_clunk', T.rented + 0.8, { x: 400 }); S.cue('receipt', T.just, { x: 1140 });
      S.cue('card_land_3', T.show + 0.3, { x: 1390 });
    },
    shots: [
      // ---------------------------------------------------------------- outside the building: other doors
      { at: T.a, name: 'outside the building: the AI Film door closes on the two posters; Claude YouTube and Claude Blender light; you walk in', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t;
          const zu = seg(t, T.same + 0.3, T.prize, 'inCubic'), cu = seg(t, T.same + 0.3, T.prize - 0.45, 'inOutCubic');
          // the push ends inside the Blender doorway (past the door's leaf, which hangs at its left edge): the dark fills the frame
          c.camera({ x: lerp(960, D5.x + D5.w * 0.57, cu), y: lerp(430, D5.y + D5.h * 0.5, cu), zoom: 0.86 * Math.pow(21, zu), free: true });
          MKA.sky(g);
          const o4 = 1 - seg(t, T.a + 0.8, T.a + 1.3), on = t > T.same, o25 = seg(t, T.same + 0.05, T.same + 0.5);
          MKA.building(g, BX, BY, BS, { open: { 4: o4, 2: o25, 5: o25 }, lit: on ? [2, 5] : [4], inside: { 4: posters, 2: darkRoom, 5: darkRoom },
            window: (gg, r) => { const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k); MKA.deskScene(c, { sheet: 1, phones: 1, book: 1, hero: false }); gg.restore(); } });
          // you, on the pavement: a look at the closing door, then through the lit one
          const wk = FILM.walk(t, T.same + 0.35, T.kinds + 0.55, 1196, D5.cx, { s: 0.25 }), inside = seg(t, T.kinds + 0.4, T.kinds + 0.65);
          if (inside < 1) c.fig('hero', { x: wk.x, y: BY + 14, s: 0.25, face: on ? 1 : -1, pose: wk.moving ? 'walk' : 'stand', walk: wk.walk, expr: on ? 'happy' : 'neutral', look: [1, -0.15], turn: 0.3, alpha: 1 - inside, blinks: [T.a + 1.4] });
          c.reset(); STAGE.chapterCard(c, T.a + 0.05, T.a + 1.9, 'A documentary built in Blender', { x: 960, y: 118, scale: 0.5 });
        } },
      // ---------------------------------------------------------------- the dark room: the film on the screen; it is not finished
      { at: T.prize, name: 'the screening room: the check-in hall on the big screen, the film\'s name under it; the airport contact sheet; then the progress strip stops short and the branch has not joined main',
        in: { type: 'fade', dur: 0.35 }, push: { from: 1.0, to: 1.05, x: 760, y: 420 },
        draw(c) {
          const g = c.g, t = c.t, SX = 90, SY = 70, SW = 1180, SH = 664, nf = seg(t, T.isnt - 0.12, T.isnt + 0.2);
          MKE.room(c, { color: DARK, glow: [SX, SY, SW, SH] });
          MKE.frame(g, 'e_checkin_wide', SX, SY, SW, SH, { bezel: '#3A404B', b: 20, zoom: 1 + 0.1 * seg(t, T.prize, T.heres, 'inOutSine'), fx: 0.7, fy: 0.64 });
          // under the screen: the film's name, then the progress strip that stops short of its end
          if (nf < 1) MKE.slideIn(g, t, T.prize + 0.35, 0, 30, () => { g.globalAlpha *= 1 - nf; MK.chip(g, 'THE PRIZE THAT BECAME A PRISON', SX + SW / 2, 814, { px: 48, color: '#44506A' }); });
          if (nf > 0) {
            g.save(); g.globalAlpha *= nf; const k = 0.86 * seg(t, T.isnt, T.isnt + 0.9, 'outCubic');
            MKE.rr(g, SX - 4, 776, SW + 8, 44, 22); MKE.fs(g, '#14171C', 4.6);
            g.save(); MKE.rr(g, SX, 780, SW, 36, 18); g.clip(); g.fillStyle = C.TEAL; g.fillRect(SX, 780, SW * k, 36);
            for (let x = SX + SW * 0.86 + 10; x < SX + SW; x += 26) { g.fillStyle = 'rgba(232,236,242,0.22)'; g.fillRect(x, 780, 12, 36); } g.restore();
            MKE.line(g, SX + SW * k, 768, SX + SW * k, 828, 7, C.GOLD);
            MKE.text(g, 'animatic v3.7 · 14:49 · 186 shots', SX, 880, { px: 50, weight: 900, color: '#E8ECF2' });
            g.restore();
          }
          // beside it: the airport contact sheet; then the film's branch, which has not joined main
          const out = seg(t, T.isnt - 0.2, T.isnt + 0.1);
          if (out < 1) MKE.slideIn(g, t, T.doc - 0.25, 560, 0, () => { g.globalAlpha *= 1 - out; g.save(); g.translate(1595, 268); g.rotate(0.025); MKE.frame(g, 'e_sheet_airport', -255, -146, 510, 292, { bezel: C.PAPER, b: 12 }); g.restore(); MK.chip(g, 'the airport: every camera', 1595, 478, { px: 40, color: '#44506A' }); }, 0.5);
          if (out < 1) MKE.slideIn(g, t, T.builtIn + 0.1, 0, 30, () => { g.globalAlpha *= 1 - out; MK.chip(g, 'Blender 5.3', 1595, 566, { px: 52, color: C.ORANGE }); });
          if (t > T.isnt) {
            const k = seg(t, T.isnt + 0.1, T.isnt + 0.7);
            MKA.git(g, { lanes: [{ y: 440, x0: 1340, x1: 1850, color: C.TEAL }], links: [{ x0: 1390, y0: 440, x1: 1500, y1: 220, k: seg(t, T.isnt, T.isnt + 0.4), color: '#E89A3A' }] });
            MKA.git(g, { lanes: [{ y: 220, x0: 1500, x1: 1730, color: '#E89A3A', k }], commits: [{ x: 1390, y: 440 }, { x: 1590, y: 220, color: '#FFE08A', k: seg(t, T.isnt + 0.3, T.isnt + 0.5) },
              { x: 1730, y: 220, big: true, color: '#FFE08A', k: seg(t, T.isnt + 0.5, T.isnt + 0.8), label: '47a49e82', sub: '30 Nov', below: true, px: 40, subPx: 44, labelColor: '#E8ECF2', subColor: '#F2C37A' }] });
            MKE.slideIn(g, t, T.isnt + 0.75, 0, 20, () => { g.save(); g.setLineDash([14, 12]); g.beginPath(); g.moveTo(1770, 232); g.quadraticCurveTo(1838, 280, 1836, 392); g.lineWidth = 7; g.strokeStyle = '#9AA3AE'; g.stroke(); g.restore(); MK.chip(g, 'not merged', 1700, 540, { px: 46, color: C.RED }); });
            MK.chip(g, 'main', 1420, 512, { px: 42, color: C.TEAL });
          }
          const sad = t > T.isnt + 0.3;
          hero(c, { x: 1640, y: 1046, s: 0.46, pose: sad ? 'think' : 'stand', expr: 'neutral', look: sad ? [1, 0.1] : t > T.doc ? [0.3, -0.8] : [1, -0.35], turn: 0.35, blinks: [T.prize + 1.7, T.isnt + 0.6] });
        } },
      // ---------------------------------------------------------------- here's how: the recipe's clipboard
      { at: T.heres, name: 'here\'s how you make one: a clipboard of eleven numbered lines, no titles (chapter 4\'s recipe board)', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKA.studio(c);
          const d = MKA.drop(t, T.heres + 0.1, 0.5, 900); if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a; MKA.clipboard(g, 520, 70, 760, 940, { items: new Array(11).fill({}), done: 0 }); g.restore(); }
          c.fig('hero', { x: 1540, y: 1040, s: 0.74, face: -1, pose: t > T.heres + 0.5 ? 'point' : 'stand', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.heres + 1.1] });
        } },
      // ---------------------------------------------------------------- 1 · Blender as a Python package, no window
      { at: T.installs, name: 'step 1: pip install bpy==5.3.0, then the render command (the form in the film\'s handoff); no window opens, the frame appears', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 1300, y: 640 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          MKD.term(g, 230, 50, 1630, 300, { t, px: 40, rows: [{ cmd: 'pip install bpy==5.3.0', at: T.installs + 0.15, cps: 30 }, { cmd: CMD, at: T.runs, cps: 115 }] });
          MKE.slideIn(g, t, T.pkg + 0.1, -60, 0, () => MK.chip(g, 'Blender 5.3', 560, 428, { px: 48, color: C.ORANGE }));
          MKE.slideIn(g, t, T.pkg + 0.35, -60, 0, () => MK.chip(g, 'about 300 MB', 560, 510, { px: 46, color: C.TEAL }));
          MKE.ghostWindow(g, 310, 574, 500, 300, seg(t, T.noWin - 0.3, T.noWin + 0.3));
          const fk = seg(t, T.noWin + 0.45, T.noWin + 0.7);
          if (fk > 0) { MKE.frame(g, 'e_checkin_wide', 900, 384, 960, 540, { a: fk }); g.save(); g.globalAlpha *= fk; MK.chip(g, 'wide.png · 960 × 540', 1380, 978, { px: 44, color: '#44506A' }); g.restore(); }
          else { g.save(); g.setLineDash([18, 14]); g.lineWidth = 5; g.strokeStyle = 'rgba(28,28,28,0.25)'; g.strokeRect(900, 384, 960, 540); g.restore(); }
          hero(c, { x: 160, y: 1046, s: 0.46, face: 1, pose: fk > 0.5 ? 'point' : 'think', expr: fk > 0.5 ? 'happy' : 'neutral', look: fk > 0 ? [1, -0.1] : t > T.noWin - 0.3 ? [1, 0.2] : [1, -0.8], turn: 0.35, blinks: [T.installs + 1.3, T.noWin] });
          step(c);
        } },
      // ---------------------------------------------------------------- 2 · every scene is a Python script
      { at: T.every, name: 'step 2: the head of the corridor\'s module (what the place is, what each camera shows, build(cast=True)) beside the frame it makes; a .blend drops out; 64 files, 47,906 lines', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          const lines = HEAD.map(s => ({ text: s, color: s.startsWith('EXPOSURE') || s.startsWith('CAMERAS') ? '#E8ECF2' : '#9FE0A8' })).concat([{ text: 'def build(cast=True):', lit: true, px: 44, w: 800, color: '#FFE08A' }]);
          MKA.code(g, 230, 50, 790, 760, { title: 'stages/detention_corridor.py', px: 31, lines, scroll: -185 * seg(t, T.every, T.script + 0.5, 'inOutSine') });
          MKE.frame(g, 'e_corridor', 1076, 96, 784, 441, { zoom: 1 + 0.04 * seg(t, T.every, T.people) });
          MKA.arrow(g, 1010, 316, 1066, 316, 1, { color: C.ORANGE });
          const d = MKA.drop(t, T.script + 0.3, 0.4, 420); if (d.on) { g.save(); g.globalAlpha *= d.a; MKE.fileIcon(g, 1260, 710 + d.dy, 0.95, '.blend'); g.restore(); MKE.slideIn(g, t, T.script + 0.6, 40, 0, () => MK.chip(g, 'only an output', 1590, 710, { px: 46, color: '#6A7180' })); }
          MKE.slideIn(g, t, T.every + 0.4, 0, 30, () => MK.chip(g, '64 Python files · 47,906 lines', 960, 910, { px: 52, color: C.TEAL_D }));
          step(c);
        } },
      // ---------------------------------------------------------------- 3 · the people: statues
      { at: T.people, name: 'step 3: the ten statues in a row (the cast line-up at its own size, a slow pan); person(name, gender, height_cm, age, hair)', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t; MKE.room(c, { color: DARK, floorY: 1200 });
          const pan = 600 * seg(t, T.people + 0.1, T.chose, 'inOutSine');
          MKE.frame(g, 'e_lineup', 60, 216, 1800, 560, { src: [pan, 130, 1800, 560], bezel: '#3A404B', b: 16 });
          MKE.slideIn(g, t, T.people + 0.6, 0, -30, () => MK.chip(g, 'MakeHuman · free (CC0)', 700, 120, { px: 48, color: C.TEAL }));
          MKE.slideIn(g, t, T.finished + 0.1, 0, -30, () => MK.chip(g, 'one matte stone finish', 1420, 120, { px: 48, color: '#7C8695' }));
          MKE.slideIn(g, t, T.bodies - 0.1, 0, 40, () => MKE.codeChip(g, 'person(name, gender, height_cm, age, hair)', 800, 910, { px: 46 }));
          hero(c, { x: 1700, y: 1050, s: 0.32, look: [1, -0.7], turn: 0.4, expr: 'happy', blinks: [T.people + 1.9] });
          step(c);
        } },
      { at: T.chose, name: 'three statues at a steel table: a caption tag drifts toward the frame and is flicked away; then a wet street where every sign is a blank panel', in: 'cut', push: { from: 1.0, to: 1.04, x: 890, y: 470 },
        draw(c) {
          const g = c.g, t = c.t; MKE.room(c, { color: DARK, floorY: 1200 });
          const FX = 250, FY = 100, sw = seg(t, T.without - 0.05, T.without + 0.4, 'inOutCubic');
          MKE.frame(g, 'e_two_shot', FX, FY, 1280, 720, { bezel: '#3A404B', b: 16, zoom: 1 + 0.03 * seg(t, T.chose, T.without), over: gg => { if (sw > 0) MK.drawImg(gg, MK.img.e_street, FX + 1280 * (1 - sw), FY, 1280, 720, 'cover'); } });
          // the tag the film never wears: in from the left, toward the frame's lower corner, and off again
          const fl = seg(t, T.recon + 0.12, T.recon + 0.6, 'inCubic'), dr = seg(t, T.chose + 0.6, T.recon, 'outCubic');
          if (t > T.chose + 0.6 && fl < 1) { const x = lerp(-320, 560, dr) - fl * 1100, y = lerp(930, 760, dr) + fl * 420 - Math.sin(fl * Math.PI) * 260; MKE.tag(g, x, y, 1, 'RECONSTRUCTION', { rot: -0.06 * dr - fl * 4.2 }); }
          if (fl > 0 && fl < 0.5) { g.save(); g.globalAlpha *= 1 - fl * 2; for (const a of [-0.5, 0, 0.5]) MKE.line(g, 700 + fl * 80, 760 + a * 70, 780 + fl * 200, 760 + a * 110, 7, '#FFE08A'); g.restore(); }
          MKE.slideIn(g, t, T.label - 0.15, 0, 30, () => MK.chip(g, 'every sign is left blank', FX + 640, 900, { px: 50, color: C.TEAL }));
          const no = t > T.so && t < T.without;
          hero(c, { x: 1715, y: 1046, s: 0.56, pose: no ? 'no' : t > T.without + 0.3 ? 'point' : 'stand', expr: no ? 'firm' : 'happy', look: no ? [1, 0.35] : [1, -0.25], turn: 0.4, blinks: [T.chose + 1.2, T.without + 0.5] });
          step(c);
        } },
      // ---------------------------------------------------------------- 4 · props from Tripo, after the author's go
      { at: T.props, name: 'step 4: the Tripo props package, cropped to four things: prompt 9 (the luggage trolley), the settings, 30 credits, the author\'s "Proceed"', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 800, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          MKD.card(g, 230, 50, 1150, 950, { title: 'Tripo props package', band: C.TEAL_D });
          MKE.text(g, 'prompt 9 · luggage-trolley', 280, 196, { px: 42, mono: true, weight: 700, color: '#6A7180' });
          const lines = MKE.wrap(g, PROMPT9, 44, 1050, { weight: 700 }); let left = Math.floor((t - T.props - 0.25) * 120);
          lines.forEach((ln, i) => { if (left > 0) MKE.text(g, ln.slice(0, left), 280, 268 + i * 62, { px: 44, weight: 700, color: '#2D3340' }); left -= ln.length + 1; });
          MKE.line(g, 270, 268 + lines.length * 62 - 6, 1340, 268 + lines.length * 62 - 6, 3, 'rgba(28,28,28,0.18)');
          let cx = 280; ['hd', 'v3.1', 'PBR', 'delight on', '20,000 faces'].forEach((s, i) => { const t0 = T.text + 0.45 + i * 0.09; if (t < t0) { g.save(); g.font = '800 44px ' + MKD.FONT; cx += g.measureText(s).width + 44 * 1.1 + 16; g.restore(); return; }
            g.save(); g.globalAlpha *= seg(t, t0, t0 + 0.2); const r = MK.chip(g, s, cx, 640, { px: 44, color: '#2D3340', align: 'left' }); g.restore(); cx += r.w + 16; });
          MKE.slideIn(g, t, T.models + 0.15, 0, 30, () => { MKE.text(g, 'reference cost', 280, 756, { px: 44, weight: 700, color: '#6A7180' }); MKE.text(g, '30 credits', 620, 754, { px: 64, weight: 900 }); });
          if (t > T.after) { MKE.text(g, 'the author:', 280, 890, { px: 44, weight: 700, color: '#6A7180' });
            MKD.popAt(g, t, T.after + 0.3, 760, 884, () => { g.save(); g.translate(760, 884); g.rotate(-0.05); MKE.rr(g, -210, -62, 420, 124, 18); MKE.fs(g, '#E3F2E1', 0); g.lineWidth = 8; g.strokeStyle = C.GREEN; g.stroke(); MKE.text(g, '"Proceed"', 0, 4, { px: 72, weight: 900, color: C.GREEN, align: 'center' }); g.restore(); }); }
          // text into a 3D model: the trolley, drawn, on a turntable
          MKE.slideIn(g, t, T.text + 0.25, 60, 0, () => { MKE.trolley(g, 1640, 300, 1.05, { turn: Math.sin((t - T.text) * 1.6) }); MK.chip(g, '3D model', 1640, 470, { px: 48, color: C.ORANGE }); });
          const ok = t > T.after + 0.45;
          hero(c, { x: 1640, y: 1046, s: 0.52, pose: ok ? 'thumbs_up' : 'think', expr: ok ? 'happy' : 'neutral', look: ok ? [1, 0.1] : t > T.text ? [0.2, -0.8] : [1, -0.3], turn: 0.4, blinks: [T.props + 1.4, T.models + 0.4] });
          step(c);
        } },
      { at: T.bags, name: 'what came back, lit by the film: the three handbags (the frame\'s only colour); 26 props, 830 reference credits (a price list, not a bill); 22 good', in: { type: 'fade', dur: 0.3 }, push: { from: 1.0, to: 1.06, x: 960, y: 620 },
        draw(c) {
          const g = c.g, t = c.t; c.set('plain', { color: '#111318', vignette: 0 });
          MK.drawImg(g, MK.img.e_handbags, 0, 0, 1920, 1080, 'cover');
          MKE.slideIn(g, t, T.bags + 0.3, -60, 0, () => MK.chip(g, '26 props', 90, 880, { px: 58, color: C.ORANGE, align: 'left' }));
          MKE.slideIn(g, t, T.bags + 0.55, -60, 0, () => MK.chip(g, '830 reference credits · a price list, not a bill', 90, 968, { px: 44, color: '#2D3340', align: 'left' }));
          MKE.slideIn(g, t, T.single + 0.3, 60, 0, () => MK.chip(g, '22 good', 1700, 110, { px: 58, color: C.GREEN }));
          step(c);
        } },
      { at: T.desk, name: 'a check-in desk drops in and falls into loose parts (a box, a belt, a scale plate, a post); a queue post with no belt; 22 good · 2 usable with care · 2 misses', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 800, y: 700 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WARM); g.fillStyle = 'rgba(120,70,30,0.16)'; g.fillRect(-200, 880, 2400, 300); MKE.line(g, -200, 880, 2200, 880, 4.6);
          const d = MKA.drop(t, T.desk + 0.1, 0.42, 760), k = seg(t, T.loose - 0.3, T.loose + 0.35);
          if (d.on) { g.save(); g.translate(0, d.dy); g.globalAlpha *= d.a; MKE.checkDesk(g, 590, 880, 1.15, k); g.restore(); }
          MKE.slideIn(g, t, T.cameBack - 0.1, 0, -60, () => MKE.queuePost(g, 1500, 880, 1.1, { missing: seg(t, T.loose + 0.3, T.loose + 0.6) }));
          MK.chip(g, '22 good', 400, 120, { px: 50, color: C.GREEN }); MK.chip(g, '2 usable with care', 830, 120, { px: 50, color: '#C98A2B' });
          const m = seg(t, T.loose - 0.1, T.loose + 0.2); g.save(); if (m > 0) { g.translate(1290, 120); g.scale(1 + 0.12 * Math.sin(m * Math.PI), 1 + 0.12 * Math.sin(m * Math.PI)); g.translate(-1290, -120); } MK.chip(g, '2 misses', 1290, 120, { px: 50, color: m > 0 ? C.RED : '#B98A86' }); g.restore();
          const oh = t > T.loose;
          hero(c, { x: 1770, y: 1046, s: 0.5, pose: oh ? 'hand_mouth' : 'stand', expr: oh ? 'surprised' : 'neutral', look: [1, 0.25], turn: 0.4, blinks: [T.desk + 1.0] });
          step(c);
        } },
      // ---------------------------------------------------------------- 5 · rooms in code, cameras included
      { at: T.rooms, name: 'step 5: one set through four of its cameras (the check-in hall board; the desk rebuilt in code); one module per set; a camera as one line of data (the corridor\'s)', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 900, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          const lit = t > T.cameras - 0.1;
          for (let i = 0; i < 4; i++) { const x = 230 + (i % 2) * 594, y = 56 + Math.floor(i / 2) * 342, t0 = T.rooms + 0.12 + i * 0.14;
            MKE.slideIn(g, t, t0, 0, 50, () => { MKE.frame(g, 'e_board_checkin', x, y, 576, 324, { src: [i * 480, 0, 480, 270], b: 10, zoom: 1 + 0.04 * seg(t, t0, T.cycles) });
              g.beginPath(); g.arc(x + 54, y + 52, 40, 0, 7); MKE.fs(g, lit ? '#FFE08A' : '#FFFDF6', 4); MKE.cam(g, x + 50, y + 54, 0.52, 0, { top: true }); MKE.text(g, String(i + 1), x + 112, y + 54, { px: 46, weight: 900, color: '#FFFFFF', outline: 8 }); }); }
          // the desk that came back in parts, rebuilt in code, in its set (camera 4, the wide)
          MKE.slideIn(g, t, T.code - 0.1, 0, 20, () => { g.beginPath(); g.ellipse(824 + 576 * 0.685, 398 + 324 * 0.6, 92, 70, 0, 0, 7); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5; g.strokeStyle = C.ORANGE; g.stroke(); MK.chip(g, 'the desk, rebuilt in code', 1090, 440, { px: 40, color: C.ORANGE }); });
          MKE.slideIn(g, t, T.module - 0.1, 60, 0, () => { MKE.fileIcon(g, 1650, 170, 0.9, '.py', { color: '#7FB6C4', fold: '#CFE8EE' }); MKE.codeChip(g, 'stages/<set>.py', 1650, 318, { px: 36 }); });
          MKE.slideIn(g, t, T.module + 0.5, 60, 0, () => MKE.codeChip(g, 'build(cast=True)', 1650, 420, { px: 36 }));
          MKE.slideIn(g, t, T.module + 0.75, 60, 0, () => MKE.codeChip(g, 'CAMERAS = { … }', 1650, 522, { px: 36, color: lit ? '#6A4A12' : '#23272F' }));
          MKE.slideIn(g, t, T.code + 0.35, 0, 120, () => MKA.code(g, 230, 752, 1630, 262, { title: 'stages/detention_corridor.py · one camera, one line of data', px: 34, cursor: t < T.cameras + 0.6, typed: MKA.typed(t, T.code + 0.7, 30) > 11 ? 20 + MKA.typed(t, T.cameras - 0.3, 150) : MKA.typed(t, T.code + 0.7, 30), lines: [
            { text: 'CAMERAS = {' }, { text: '  "corridor": dict(loc=(0.0, -2.6, 1.36), aim=(0.0, 13.0, 1.36),', lit: t > T.cameras + 0.3, color: '#FFE08A' }, { text: '                   lens=28, focus="fx_corridor", fstop=8.0, ...),', lit: t > T.cameras + 0.6, color: '#FFE08A' }] }), 0.45);
          step(c);
        } },
      // ---------------------------------------------------------------- 6 · Cycles on four cores, then the grade
      { at: T.cycles, name: 'step 6: chapter 4\'s small machine (four cores, an empty graphics slot); the raw corridor frame clears from noise while the clock runs; Cycles · CPU · 1280×720 · 64 samples; then the grade as a wipe', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          const FX = 580, FY = 56, rk = seg(t, T.cycles + 0.25, T.minutes + 0.3), wipe = seg(t, T.cores + 0.2, T.four + 1.05, 'inOutCubic'), gx = FX + 1280 * wipe;
          MKE.frame(g, 'e_corridor_raw', FX, FY, 1280, 720, { over: gg => { if (wipe > 0) { gg.save(); gg.beginPath(); gg.rect(FX, FY, gx - FX, 720); gg.clip(); MK.drawImg(gg, MK.img.e_corridor, FX, FY, 1280, 720, 'cover'); gg.restore(); } } });
          MKE.noise(c, FX, FY, 1280, 720, 0.95 * Math.pow(1 - rk, 1.6));
          g.fillStyle = 'rgba(13,15,19,0.7)'; g.fillRect(FX, FY + 706, 1280, 14); g.fillStyle = C.GOLD; g.fillRect(FX, FY + 706, 1280 * rk, 14);     // samples, filling
          if (wipe > 0 && wipe < 1) { MKE.line(g, gx, FY - 6, gx, FY + 726, 9, INK); MKE.line(g, gx, FY - 6, gx, FY + 726, 4.5, '#FFE08A'); }
          if (wipe > 0.12) MK.chip(g, 'graded', FX + 110, FY + 54, { px: 44, color: '#44506A' });
          if (wipe > 0 && wipe < 0.88) MK.chip(g, 'raw', FX + 1280 - 80, FY + 54, { px: 44, color: '#8A5A2B' });
          MKE.stopwatch(g, FX + 122, FY + 598, 86, { min: 2 * rk });
          MKE.slideIn(g, t, T.cycles + 0.5, 0, 30, () => MK.chip(g, 'Cycles · CPU · 1280×720 · 64 samples', FX + 640, 852, { px: 46, color: C.TEAL_D }));
          MKE.slideIn(g, t, T.cores + 0.25, 0, 30, () => MK.chip(g, 'the grade: one ffmpeg filter, after the render', FX + 640, 944, { px: 42, color: '#44506A' }));
          const pul = seg(t, T.four, T.four + 0.3) * (0.75 + 0.25 * Math.sin((t - T.four) * 8)) * (1 - seg(t, T.four + 1.0, T.four + 1.3));
          MKA.machine(g, 300, 410, 0.62, { t, busy: rk < 1, hlCores: pul });
          hero(c, { x: 300, y: 1046, s: 0.5, face: 1, pose: wipe > 0.1 ? 'point' : 'think', expr: wipe > 0.5 ? 'happy' : 'neutral', look: [1, -0.35], turn: 0.4, blinks: [T.cycles + 1.4, T.cores + 0.5] });
          step(c);
        } },
      // ---------------------------------------------------------------- 7 · three agents, three mailboxes; a fresh critic
      { at: T.claude, name: 'step 7: three desks, two Claude Code terminals and one titled Codex; three mailbox files between them; a real header crosses: REQUEST C3 · to CLAUDE · critique', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 1040, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WARM);
          const NAMES = ['Claude Code', 'Codex', 'Claude Code'], BOX = ['lead.md', 'codex.md', 'claude.md'], T0 = [T.claude + 0.05, T.codex - 0.15, T.claude + 0.25];
          const got = seg(t, T.built + 1.5, T.built + 1.8);
          for (let i = 0; i < 3; i++) { const x = 230 + i * 545, R = FILM.rng(31 + i * 7);
            MKE.slideIn(g, t, T0[i], 0, -60, () => {
              MKE.rr(g, x - 12, 424, 544, 30, 8); MKE.fs(g, '#B9814E', 4.6); MKE.rr(g, x + 30, 454, 30, 70, 5); MKE.fs(g, '#8E5E37', 4); MKE.rr(g, x + 460, 454, 30, 70, 5); MKE.fs(g, '#8E5E37', 4);
              MK.term(g, x, 76, 520, 342, { title: NAMES[i], lines: [] });
              if (i === 2 && got > 0) { g.save(); g.globalAlpha *= got; MKE.rr(g, x, 76, 520, 342, 20); g.lineWidth = 10; g.strokeStyle = '#FFE08A'; g.stroke(); g.restore(); }
              const ph = (t - T0[i]) * 2.2 + i * 1.3, rows = 1 + Math.floor(ph % 5); for (let r = 0; r < 5; r++) { const wd = (0.35 + 0.5 * R()) * 440; if (r > rows) continue; g.fillStyle = r === 0 ? '#F2C37A' : '#5D6675'; MKE.rr(g, x + 36, 172 + r * 44, r === rows ? wd * (ph % 1) : wd, 22, 6); g.fill(); }
            }); }
          MKE.slideIn(g, t, T.openai + 0.1, 0, 20, () => MK.chip(g, "OpenAI's coding agent", 230 + 545 + 260, 378, { px: 42, color: '#6E5893' }));
          for (let i = 0; i < 3; i++) MKE.slideIn(g, t, T.built - 0.2 + i * 0.12, 0, 40, () => MKE.mailbox(g, 270 + i * 545, 566, 440, 140, BOX[i], { px: 54, lit: i === 1 && t > T.built + 0.4 && got < 1 }));
          MKE.slideIn(g, t, T.built + 0.25, 0, 30, () => MK.chip(g, 'three mailboxes · append only', 1045, 766, { px: 44, color: '#8A5A2B' }));
          // the header, out of codex.md's mailbox
          const sk = seg(t, T.built + 0.5, T.built + 0.95, 'outCubic');
          if (sk > 0) { const cx = lerp(1035, 1045, sk), cy = lerp(640, 898, sk), s = lerp(0.25, 1, sk); g.save(); g.globalAlpha *= clamp(sk * 2.5, 0, 1); g.translate(cx, cy); g.scale(s, s); g.rotate(-0.012);
            MKE.rr(g, -790 + 10, -62 + 12, 1580, 124, 12); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); MKE.rr(g, -790, -62, 1580, 124, 12); MKE.fs(g, '#FFFDF6', 4.6);
            g.font = '700 40px ' + MKD.MONO; const lead = '### 2026-11-27 03:10 UTC · REQUEST C3 · ', wA = g.measureText(lead).width, wB = g.measureText('to CLAUDE').width, x0 = -g.measureText(HEADER).width / 2;
            if (got > 0) { g.save(); g.globalAlpha *= got; MKE.rr(g, x0 + wA - 10, -34, wB + 20, 68, 10); g.fillStyle = '#FFE08A'; g.fill(); g.restore(); }
            MKE.text(g, HEADER, x0, 2, { px: 40, mono: true, weight: 700, color: '#2D3340' }); g.restore(); }
          step(c);
        } },
      { at: T.fresh, name: 'a fresh agent, the critic, with its card of eight scores (composition ... technical); the bar: a mean of 7.5, nothing under 6', in: 'cut', push: { from: 1.0, to: 1.04, x: 1000, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WARM);
          c.fig('coworker', { x: 400, y: 1046, s: 0.7, face: 1, pose: 'hold_clipboard', expr: 'firm', look: [1, -0.15], turn: 0.3, dy: -FILM.breath(t, 5), blinks: [T.fresh + 1.3] });
          MKE.slideIn(g, t, T.fresh + 0.3, 0, -30, () => MK.chip(g, 'did not make the frames', 400, 330, { px: 42, color: '#6E5893' }));
          MKD.card(g, 760, 50, 800, 800, { title: 'the critic · scores of 1 to 10', band: '#6E5893' });
          SCORES.forEach((s, i) => { const t0 = T.fresh + 0.15 + i * 0.11; if (t < t0) return; const y = 190 + i * 84, a = seg(t, t0, t0 + 0.2); g.save(); g.globalAlpha *= a; g.translate((1 - a) * 30, 0);
            MKE.text(g, s, 810, y, { px: 50, weight: 800, color: '#2D3340' }); MKE.rr(g, 1420, y - 28, 96, 56, 12); MKE.fs(g, '#F1F0F6', 3.4); g.restore(); if (i < 7) MKE.line(g, 800, y + 42, 1520, y + 42, 2.5, 'rgba(28,28,28,0.12)'); });
          MKE.slideIn(g, t, T.scored + 0.15, 0, 30, () => MK.chip(g, 'the bar: 7.5 on average', 960, 920, { px: 48, color: C.RED }));
          MKE.slideIn(g, t, T.scored + 0.45, 0, 30, () => MK.chip(g, 'nothing under 6', 1560, 920, { px: 48, color: '#2D3340' }));
          step(c);
        } },
      { at: T.nineteen, name: 'the scores: one unlabelled line per set climbs, then flattens under the dashed bar at 7.5; the highest point lights, 7.0 (27 Nov), and falls to 5.75 on its next critique (28 Nov)', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 860, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          MKD.card(g, 230, 50, 1250, 950, { title: 'one line per set · the mean of its eight scores', band: C.TEAL_D, titlePx: 44 });
          const pk = seg(t, T.seventy + 0.9, T.seventy + 1.2), fall = seg(t, T.notOne, T.notOne + 0.55, 'inCubic'), pul = seg(t, T.passed, T.passed + 0.25) * (1 - seg(t, T.passed + 0.7, T.passed + 1.0));
          const ch = MKE.chart(g, 230, 150, 1250, 830, { series: MEANS, k: seg(t, T.nineteen + 0.2, T.seventy + 0.9, 'inOutSine'), fall, barPulse: pul });
          MK.chip(g, 'the bar: 7.5', ch.R - 150, ch.Y(7.5) - 50, { px: 46, color: C.RED });
          if (pk > 0) { g.save(); g.globalAlpha *= pk; g.beginPath(); g.arc(ch.peak[0], ch.peak[1], 26 + 8 * Math.sin(t * 6), 0, 7); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.lineWidth = 4; g.strokeStyle = '#FFE08A'; g.stroke();
            MKE.text(g, '7.0', ch.peak[0] + 40, ch.peak[1] - 30, { px: 76, weight: 900, color: '#FFFFFF', outline: 14 }); MKE.text(g, '27 Nov', ch.peak[0] - 36, ch.peak[1] - 34, { px: 40, weight: 800, color: '#6A7180', align: 'right' }); g.restore(); }
          if (fall >= 1) { g.beginPath(); g.arc(ch.last[0], ch.last[1], 12, 0, 7); MKE.fs(g, C.RED, 4); MKE.slideIn(g, t, T.notOne + 0.55, 0, -20, () => { MKE.text(g, '5.75', ch.last[0] + 34, ch.last[1] + 6, { px: 76, weight: 900, color: '#FFFFFF', outline: 14 }); MKE.text(g, '28 Nov', ch.last[0] + 40, ch.last[1] + 70, { px: 40, weight: 800, color: '#6A7180' }); }, 0.25); }
          const no = t > T.notOne + 0.3;
          hero(c, { x: 1700, y: 1046, s: 0.58, pose: no ? 'shrug' : 'think', expr: no ? 'sad' : 'neutral', look: [1, -0.3], turn: 0.4, blinks: [T.nineteen + 1.5, T.notOne + 0.9] });
          step(c);
        } },
      // ---------------------------------------------------------------- 8 · the author's verdict
      { at: T.day, name: 'step 8: stills in a row, each with the same slow push (the arrest sheet cut into frames); DECISIONS.md, 28 November: "The author rejects still plates with 2D pushes"; the pushes stop; the director\'s chair turns away', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 1000, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKE.room(c, { color: DARK, floorY: 1030 });
          const stop = T.dont + 0.6, z = 1 + 0.05 * (Math.min(t, stop) - T.day), dead = seg(t, stop, stop + 0.3);
          for (let i = 0; i < 3; i++) { const x = 250 + i * 540, y = 70; MKE.frame(g, 'e_arrest_' + (i + 1), x, y, 520, 292, { bezel: '#3A404B', b: 10, zoom: z, dim: 0.5 * dead }); if (dead > 0) { g.save(); g.globalAlpha *= dead; MKD.pause(g, x + 260, y + 146, 56); g.restore(); } }
          MKE.slideIn(g, t, T.day + 0.25, 0, 30, () => MK.chip(g, 'day three · 28 Nov', 470, 438, { px: 46, color: '#44506A' }));
          MKE.slideIn(g, t, T.said - 0.1, -80, 0, () => { MKD.card(g, 290, 510, 1100, 320, { title: 'DECISIONS.md', band: '#B23A30' });
            const lit = seg(t, T.dont, T.dont + 0.3); if (lit > 0) { MKE.rr(g, 314, 700, 1052, 104, 14); g.fillStyle = 'rgba(255,227,184,' + lit + ')'; g.fill(); g.lineWidth = 3.4; g.strokeStyle = C.ORANGE; g.stroke(); }
            MKE.text(g, '28 November 2026', 340, 656, { px: 44, weight: 800, color: '#6A7180' }); MKE.text(g, 'The author rejects still plates with 2D pushes', 340, 752, { px: 48, weight: 900, color: INK, maxW: 1000 }); });
          // the author's chair, facing the screen; then it turns its back
          const turn = seg(t, T.still, T.still + 0.7, 'inOutCubic');
          MKE.chairSide(g, 1640 + 50 * turn, 1020, 1.05, lerp(1, -1, turn));
          const sad = t > T.dont;
          hero(c, { x: 150, y: 1046, s: 0.46, face: 1, pose: sad ? 'hand_mouth' : 'stand', expr: sad ? 'worried' : 'neutral', look: turn > 0.2 ? [1, 0.1] : [1, -0.7], turn: 0.35, blinks: [T.day + 1.3, T.still + 0.8] });
          step(c);
        } },
      // ---------------------------------------------------------------- 9 · the two references, measured
      { at: T.picked, name: 'step 9: two blank grey film strips (the references, never named or shown); the author\'s question as typed, one line of REFERENCE_DECISION.md; a ruler along each strip', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 1000, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          [0, 1].forEach(i => { const y = 70 + i * 232, t0 = T.twoRef - 0.15 + i * 0.25, k = seg(t, t0, t0 + 0.7, 'outCubic');
            MKE.filmStrip(g, 560, y, 1300, 156, { n: 8, k }); if (t > t0) { g.save(); g.globalAlpha *= seg(t, t0, t0 + 0.25); MK.chip(g, 'reference ' + (i + 1), 392, y + 78, { px: 44, color: '#5B626D' }); g.restore(); }
            MKE.ruler(g, 560, y + 156, 1300, 42, seg(t, T.measured + i * 0.22, T.measured + 0.75 + i * 0.22, 'inOutCubic'), { step: 32 }); });
          MKE.slideIn(g, t, T.asked - 0.1, 0, 60, () => { MKD.card(g, 230, 600, 1240, 340, { title: 'REFERENCE_DECISION.md', band: C.TEAL_D, titlePx: 44 });
            MKE.text(g, 'The author asked: "Pls watch those my reference', 270, 766, { px: 50, weight: 800, color: '#2D3340', maxW: 1160 }); MKE.text(g, 'videos and give me a decision."', 270, 848, { px: 50, weight: 800, color: '#2D3340' }); });
          const ask = t > T.asked && t < T.measured;
          hero(c, { x: 1690, y: 1046, s: 0.5, pose: ask ? 'point' : t > T.measured ? 'think' : 'stand', expr: 'happy', look: t > T.measured ? [1, -0.8] : ask ? [1, 0.1] : [1, -0.6], turn: 0.4, blinks: [T.picked + 1.4, T.measured + 0.4] });
          step(c);
        } },
      { at: T.inOne, name: 'one strip opens into sixteen numbered grey placeholders, no picture in them; fourteen tick: the figure does not move', in: 'cut', push: { from: 1.0, to: 1.04, x: 1000, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          const op = seg(t, T.inOne, T.inOne + 0.55, 'outCubic'), dt = (T.fourteen + 0.45 - T.stays) / 14;
          for (let i = 0; i < 16; i++) { const col = i % 8, row = Math.floor(i / 8), x = 254 + col * 201, y = lerp(92, 100 + row * 196, op), w = 183, h = lerp(118, 166, op), tk = T.stays + i * dt, on = i < 14 && t > tk;
            MKE.rr(g, x + 7, y + 9, w, h, 12); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill(); MKE.rr(g, x, y, w, h, 12); MKE.fs(g, on ? '#DDEFE0' : '#A7ADB6', 4.6);
            MKE.text(g, String(i + 1), x + 16, y + 34, { px: 44, weight: 900, color: on ? '#3D6E48' : '#5B626D' });
            if (on) MKD.tick(g, x + w / 2 + 14, y + h / 2 + 18, 34 * seg(t, tk, tk + 0.16, 'outBack'));
            else if (i >= 14 && t > T.sixteen + 0.3) { g.save(); g.globalAlpha *= seg(t, T.sixteen + 0.3, T.sixteen + 0.6); for (const dx of [-26, 0, 26]) { g.beginPath(); g.arc(x + w / 2 + dx + 8 * Math.sin(t * 7 + dx), y + h / 2 + 22, 26, -0.9, 0.9); g.lineWidth = 6; g.strokeStyle = '#5B626D'; g.stroke(); } g.restore(); } }
          const n = clamp(Math.floor((t - T.stays) / dt) + 1, 0, 14);
          if (t > T.stays) { MK.bigText(g, n + ' of 16', 640, 690, { px: 170, color: n >= 14 ? '#FFE08A' : '#FFFFFF' }); MKE.slideIn(g, t, T.stays + 0.2, 0, 30, () => MK.chip(g, 'the figure does not move', 640, 800, { px: 52, color: C.TEAL_D })); }
          MKE.slideIn(g, t, T.sampled, 0, 30, () => MK.chip(g, 'sampled 3D shots of one reference', 640, 900, { px: 44, color: '#6A7180' }));
          const wow = n >= 14;
          hero(c, { x: 1640, y: 1046, s: 0.56, pose: wow ? 'hand_mouth' : 'think', expr: wow ? 'surprised' : 'neutral', look: wow ? [1, 0.05] : [1, -0.7], turn: 0.4, nod: FILM.nod(t, [T.stays + 3 * dt, T.stays + 7 * dt, T.stays + 11 * dt]) * 0.3, blinks: [T.inOne + 1.0, T.fourteen + 0.9] });
          step(c);
        } },
      { at: T.only, name: 'seen from above: the posed figure stays still; the camera slides along a dotted path past it', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          MKE.rr(g, 250, 90, 1420, 930, 44); MKE.fs(g, '#EEF2F6', 4.6);
          for (let x = 250 + 142; x < 1670; x += 142) MKE.line(g, x, 96, x, 1014, 2, 'rgba(28,28,28,0.07)'); for (let y = 90 + 133; y < 1020; y += 133) MKE.line(g, 256, y, 1664, y, 2, 'rgba(28,28,28,0.07)');
          const u = lerp(0.08, 0.42, seg(t, T.only - 0.1, T.so2 + 0.2)), p = MKE.qpt(PATH, u), F = [960, 470];
          MKE.topFigure(g, F[0], F[1], 1.5, Math.PI);
          MKE.dots(g, PATH, 1);
          MKE.cam(g, p.x, p.y, 1.6, Math.atan2(F[1] - p.y, F[0] - p.x), { top: true, cone: 250 });
          step(c);
        } },
      // ---------------------------------------------------------------- 10 · the statues stay posed, the camera moves
      { at: T.so2, name: 'step 10: the same dotted path laid over a real set (the check-in hall at full size; a slow push stands in for the move); one camera key per frame', in: { type: 'fade', dur: 0.4 }, push: { from: 1.0, to: 1.07, x: 1250, y: 700 },
        draw(c) {
          const g = c.g, t = c.t; c.set('plain', { color: '#111318', vignette: 0 });
          MK.drawImg(g, MK.img.e_checkin_wide, 0, 0, 1920, 1080, 'cover');
          const u = lerp(0.42, 0.9, seg(t, T.so2 - 0.2, T.few + 0.1)), p = MKE.qpt(PATH, u), F = [1270, 720];
          MKE.dots(g, PATH, 1);
          MKE.cam(g, p.x, p.y, 1.6, Math.atan2(F[1] - p.y, F[0] - p.x), { top: true, cone: 120, coneA: 0.2 });
          c.screen();
          MKE.slideIn(g, t, T.camMoves - 0.1, 0, -30, () => { MKE.codeChip(g, 'one camera key per frame', 1040, 110, { px: 50 });
            const n = clamp(Math.floor((t - T.camMoves) * 24), 0, 24); for (let i = 0; i < 24; i++) { const x = 696 + i * 30, y = 196; g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillStyle = INK; g.fillRect(-11, -11, 22, 22); g.fillStyle = i < n ? '#FFE08A' : '#5D6675'; g.fillRect(-7, -7, 14, 14); g.restore(); } });
          step(c);
        } },
      { at: T.few, name: 'only a few moments are animated, as icons on a strip of film, no words: hands typing, rain, dust in a corridor, bags on a belt, a door shutting', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          MKE.rr(g, -60 + 12, 300 + 14, 2040, 500, 10); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); MKE.rr(g, -60, 300, 2040, 500, 10); MKE.fs(g, '#23262D', 4.6);     // a strip of film across the frame
          for (let i = 0; i < 30; i++) { const hx = -40 + i * 68 + ((t - T.few) * 22) % 68; g.fillStyle = '#E8ECF2'; MKE.rr(g, hx, 322, 34, 26, 5); g.fill(); MKE.rr(g, hx, 752, 34, 26, 5); g.fill(); }
          ['typing', 'rain', 'dust', 'belt', 'door'].forEach((n, i) => { const t0 = T.few + 0.1 + i * 0.16; MKE.slideIn(g, t, t0, 0, 70, () => MKE.beat(g, n, 276 + i * 342, 550, 158, t - t0)); });
          step(c);
        } },
      // ---------------------------------------------------------------- 11 · rented graphics cards
      { at: T.those, name: 'step 11: a rented card slides into the small machine\'s empty slot from outside the building; three runs: 120.41 + 257.52 + 118.69 = 496.62 Higgsfield credits, tests included; the author\'s ceiling, 300 to 500', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 900, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, WALL);
          g.save(); g.beginPath(); g.rect(1740, -200, 600, 1500); g.clip(); MKA.sky(g); g.restore();     // outside the building
          g.fillStyle = '#E2C49B'; g.fillRect(1690, -200, 56, 1500); MKE.line(g, 1690, -200, 1690, 1300, 4.6); MKE.line(g, 1746, -200, 1746, 1300, 4.6);
          const ck = seg(t, T.rented - 0.5, T.rented + 0.75, 'inOutCubic'), docked = ck >= 1, MS = 0.98, MX = 400, MY = 590;
          MKA.machine(g, MX, MY, MS, { t, busy: docked, hlSlot: docked ? 0 : 0.6 + 0.4 * Math.sin(t * 7) });
          const cx = lerp(1960, MX - 250 * MS, ck), cy = MY + 74 * MS;
          MKE.gpu(g, cx, cy, 500 * MS, 100 * MS, { t, spin: docked ? 11 : 2 });
          MK.chip(g, 'rented', docked ? MX : cx + 245, docked ? MY + 318 : cy - 52, { px: 48, color: C.ORANGE });
          // the three runs, and the sum
          const rk = seg(t, T.just - 0.15, T.just + 1.7), tl = t > T.tests;
          MKD.receipt(g, 1195, 84, 830, [{ l: 'setup + 3 test shots', r: '120.41', color: tl ? '#B5651D' : null, b: tl }, { l: '16 shots · 2,500 frames', r: '257.52' }, { l: '17 shots · 2,726 frames', r: '118.69' }, { rule: true }, { l: 'Higgsfield credits', r: '496.62', b: true }], { k: rk, rh: 86, px: 50 });
          // the author's ceiling: a band from 300 to 500 on a bar of credits; the three runs fill it to just under its end
          MKE.slideIn(g, t, T.just + 1.2, 0, 40, () => {
            const X0 = 790, XW = 800, X = v => X0 + XW * v / 540, v = 120.41 * seg(t, T.just + 1.3, T.just + 1.6) + 257.52 * seg(t, T.just + 1.6, T.just + 1.9) + 118.69 * seg(t, T.just + 1.9, T.just + 2.2);
            MKE.text(g, "the author's ceiling: 300 to 500 credits", X0, 742, { px: 48, weight: 900, color: '#2D3340', maxW: XW + 40 });
            MKE.rr(g, X0 - 4, 800, XW + 8, 68, 16); MKE.fs(g, '#FFFDF6', 4.6);
            g.save(); MKE.rr(g, X0, 804, XW, 60, 12); g.clip(); g.fillStyle = 'rgba(78,154,91,0.38)'; g.fillRect(X(300), 804, X(500) - X(300), 60); g.fillStyle = C.ORANGE; g.fillRect(X0, 818, X(v) - X0, 32); g.restore();
            for (const m of [300, 500]) { MKE.line(g, X(m), 792, X(m), 876, 5); MKE.text(g, String(m), X(m), 916, { px: 48, weight: 900, align: 'center', color: '#2D3340' }); }
          });
          step(c);
        } },
      // ---------------------------------------------------------------- copy this
      { at: T.copy, name: 'Copy this: on the desk, a ruler lying along the strip of blank placeholders; a one-minute strip of film with a play mark set down in front of the stack of sets', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 420 },
        draw(c) {
          const g = c.g, t = c.t; MKA.studio(c);
          const right = t > T.show - 0.15;
          c.fig('hero', { x: 960, y: 950, s: 0.8, face: right ? 1 : -1, pose: t > T.measure ? 'point' : 'stand', expr: 'happy', turn: 0.45, look: [1, 0.45], dy: -FILM.breath(t, 2), blinks: [T.copy + 1.2, T.show + 0.9] });
          MKA.desk(g, 150, 640, 1620, 905);
          const a = MKA.drop(t, T.measure - 0.1, 0.45, 600); if (a.on) { g.save(); g.translate(0, a.dy); g.globalAlpha *= a.a; MKE.filmStrip(g, 210, 466, 600, 134, { n: 6, numbers: true }); MKE.ruler(g, 196, 596, 650, 46, seg(t, T.measure + 0.3, T.measure + 0.9, 'inOutCubic'), { step: 30 }); g.restore(); }
          MKE.slideIn(g, t, T.copy + 0.15, 60, 0, () => MKE.prints(g, ['e_arrest_1', 'e_street', 'e_two_shot', 'e_corridor'], 1210, 356, 450, 253));
          const b = MKA.drop(t, T.show - 0.05, 0.45, 600); if (b.on) { g.save(); g.translate(0, b.dy); g.globalAlpha *= b.a; MKE.filmStrip(g, 1110, 510, 600, 134, { n: 5, play: true, frame: '#B9C0C9' }); MK.chip(g, '1 min', 1640, 462, { px: 48, color: C.RED }); g.restore(); }
          MK.copyCard(c, 'Measure your reference. Show a moving minute before polishing a still.', T.copy + 0.3, T.next);
        } },
    ],
  });
})();
