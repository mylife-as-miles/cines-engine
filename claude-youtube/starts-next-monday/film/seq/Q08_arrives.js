/* Q08 · MONDAY YOU ARRIVES ("Now, Monday you, he arrives at last" to "whoever started first")
   The board drops in over the arrivals hall and flips: ARRIVED TUE, MON struck through; it rises away as the doors slide open and Monday
   you walks in along the carpet with a suitcase. "He looks at Tuesday you, who already did ten minutes": you in your teal hoodie, the
   timer done, your one sentence. "and he says one word. Finally,": Monday you, warm, mouth moving. "Monday you was never the hero": his
   gold glow fades; he steps aside, smiling. "The hero was whoever started first": the spotlight swings onto you; a small HERO badge.
   Warm, held. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('now monday you'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    now: W('now monday you'), arrives: W('he arrives at last'), last: W('last'), looks: W('he looks at tuesday'), tuesday: W('tuesday'), who: W('who already did'),
    ten: W('ten minutes'), says: W('and he says one word'), word: W('word'), finally: W('finally'), because: W('because the truth'), never: W('monday you was never'),
    heroWord: W('hero'), heroAt: W('the hero was'), whoever: W('whoever'), first: W('first'), next: FILM.W('now tell me'),
  };
  const FIN = FILM.span('finally', 'finally', T.says);
  const SENT = 'It was a Tuesday.';
  const ahS = y => MON.ahS(y);
  // the two of them near the front of the carpet: Monday you at the left, you at the right
  const MX = 700, YX = 1260, FY = 995;

  FILM.seq({
    id: 'Q08', title: 'Monday you arrives', chapter: 'Monday you arrives', from: T.now,
    sound(S) {
      S.bed('music_sincere', T.now, T.next, { mood: 'the sincere theme, now warm and full: the arrival, then held for the hero' });
      MON.boardCues(S, { t0: T.now, tFlip: T.arrives + 0.1, state: 'arrived' }); S.cue('marker_squeak', T.last, { x: 760, what: 'MON struck through' });
      S.cue('doors_slide', T.last + 0.3, { x: 960 }); S.bed('suitcase_wheels', T.last + 0.5, T.looks, { x: 960, what: 'a suitcase rolling along the carpet' });
      S.cue('ding', T.ten + 0.2, { x: 1600, what: 'the timer: done' });
      S.duck(T.finally - 0.3, T.because, -6); S.cue('shimmer', T.never + 0.2, { x: 700, what: 'his gold glow fading' });
      S.cue('spotlight', T.heroAt + 0.1, { x: 1260, what: 'the spotlight swings onto you' }); S.cue('ding', T.first, { x: 1300, what: 'the HERO badge' });
    },
    shots: [
      { at: T.now, name: '"Now, Monday you, he arrives at last": the board flips ARRIVED TUE, MON struck; it rises; the doors open, Monday you walks in with a suitcase', in: MON.WIPE,
        draw(c) {
          const t = c.t, out = T.last + 0.25, doors = seg(t, out, out + 0.6);
          const wk = seg(t, out + 0.3, T.looks + 0.2), y = lerp(712, 900, ease.inOutSine(wk));
          MON.boardShot(c, { t0: T.now, state: 'arrived', prev: 'never', tFlip: T.arrives + 0.1, tStrike: T.last, out, hall: { doors, board: false },
            below: cc => { if (doors > 0.4) MON.monday(cc, { x: 960, y, s: ahS(y), face: -1, pose: wk > 0 && wk < 1 ? 'walk' : 'stand', walk: wk * 3, hold: 'suitcase', expr: 'warm', glow: 1 }); } });
        } },
      { at: T.looks, name: '"He looks at Tuesday you, who already did ten minutes": you in your teal hoodie; the timer done; your one sentence', in: 'cut', push: { from: 1.0, to: 1.05, x: 980, y: 520 },
        draw(c) {
          const t = c.t; MON.hall(c, { carpet: 1, doors: 1, board: { rows: MON.boardRows('arrived') } });
          MON.monday(c, { x: MX, y: FY, s: ahS(FY) * 0.95, face: 1, pose: 'stand', hold: 'suitcase', expr: t > T.says ? 'touched' : 'warm', look: [0.7, 0.1], turn: 0.35, glow: 1 });
          // you hold your notebook open at the one sentence (a card here would cover a face); the timer, done, beside you
          const nbk = ease.outBack(seg(t, T.ten + 0.2, T.ten + 0.55), 1.4);
          const fy = MON.you(c, { x: YX, y: FY, s: ahS(FY) * 0.95, face: -1, pose: nbk > 0 ? 'hold_card' : 'hands_clasped', expr: t > T.ten ? 'proud' : 'hopeful', look: [-0.7, 0], turn: 0.3 });
          if (nbk > 0 && fy && fy.A && fy.A.handL && fy.A.handR && MON.has('notebookProp')) {
            const hx = (fy.A.handL[0] + fy.A.handR[0]) / 2, hy = (fy.A.handL[1] + fy.A.handR[1]) / 2;
            SETS.notebookProp(c.g, hx, hy - 30, 0.85 * nbk, { kind: 'new', open: true, text: SENT, time: t }); }
          MON.hallFront(c, {});
          MON.card(c, 'timer', { x: 1590, y: 600, scale: 0.38, k: seg(t, T.who + 0.1, T.who + 0.45), secs: 0, done: seg(t, T.ten, T.ten + 0.4), time: t });
        } },
      { at: T.finally - 0.3, name: '"Finally,": Monday you, warm, says it (his mouth moves)', in: 'cut', push: { from: 1.0, to: 1.05, x: 760, y: 360 },
        draw(c) {
          const t = c.t; c.camera({ x: MX + 140, y: 420, zoom: 2.1 });
          MON.hall(c, { carpet: 1, doors: 1, board: false });   // no board cut by the top of the close-up
          MON.monday(c, { x: MX, y: FY, s: ahS(FY) * 0.95, face: 1, pose: 'stand', hold: 'suitcase', expr: 'warm', talk: FIN, look: [0.6, 0], turn: 0.3, glow: 1, nod: FILM.nod(t, [FIN[1] + 0.2]) * 0.3 });
          MON.hallFront(c, {});
        } },
      { at: T.never, name: '"Monday you was never the hero": his gold glow fades; he steps aside, smiling', in: 'cut',
        draw(c) {
          const t = c.t; MON.hall(c, { carpet: 1, doors: 1, board: { rows: MON.boardRows('arrived') } });
          const wk = FILM.walk(t, T.never + 0.6, T.heroAt - 0.2, MX, 420, { s: ahS(FY) });
          MON.monday(c, { x: wk.x, y: FY, s: ahS(FY) * 0.95, face: wk.moving ? -1 : 1, pose: wk.moving ? 'walk' : 'stand', walk: wk.walk, hold: 'suitcase', expr: 'warm', look: [0.7, 0], turn: 0.3, glow: 1 - seg(t, T.never, T.never + 1.4) });
          MON.you(c, { x: YX, y: FY, s: ahS(FY) * 0.95, face: -1, pose: 'stand', expr: 'touched', look: [-0.8, 0], turn: 0.3 });
          MON.hallFront(c, {});
        } },
      { at: T.heroAt, name: '"The hero was whoever started first": the spotlight swings onto you; a small HERO badge. Held', in: 'cut', push: { from: 1.0, to: 1.06, x: 1200, y: 480 },
        draw(c) {
          const t = c.t, sw = ease.inOutSine(seg(t, T.heroAt, T.whoever + 0.3));
          MON.hall(c, { carpet: 1, doors: 1, board: { rows: MON.boardRows('arrived') }, dim: 0.75, spot: { x: lerp(420, YX, sw), y: FY, k: 1, r: 260 } });
          MON.monday(c, { x: 420, y: FY, s: ahS(FY) * 0.95, face: 1, pose: t > T.first ? 'clap' : 'stand', hold: t > T.first ? null : 'suitcase', expr: 'warm', look: [0.8, 0], turn: 0.3, glow: 0, tint: '#BDB2A8' });
          MON.you(c, { x: YX, y: FY, s: ahS(FY) * 0.95, face: -1, pose: 'stand', expr: t > T.first ? 'touched' : 'surprised', look: [-0.3, -0.2], turn: 0.15 });
          MON.hallFront(c, {});
          MON.card(c, 'heroBadge', { x: YX + 260, y: 420, scale: 0.6, k: seg(t, T.first - 0.1, T.first + 0.3), time: t });
        } },
    ],
  });
})();
