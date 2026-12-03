/* C02 · WHAT YOU'LL GET ("First, the engine" to "worth copying.")
   The chapter card, then the video's chapter list on a long board, each chapter with its real start time (worked out here from
   the narration's own words, so a re-timed narration re-times the list). You stand beside it and point. Each group lights as
   it is named and the camera travels down to it: the engine (3-4), The Weight of Heaven (5-10), the D-Word (11-16), then
   sound, reviews and where it falls short (17-20). On "worth copying" the board pulls back and the orange Copy-this star (the
   one that ends most chapters) lands beside every chapter. */
(function () {
  'use strict';
  const { W } = FILM.from(FILM.W('First the engine'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    first: W('First the engine'), engine: W('the engine'), recipe: W('a recipe'),
    live: W('Then the live -action'), cartoon: W('Then the cartoon'), sound: W('Then the sound'),
    each: W('Each step ends'), worth: W('worth copying'),
    end: FILM.W("Cine's engine is one"),
  };
  // the chapters (titles from the script) and the first words each one opens with: its start on the narration clock
  const CH = [
    ['What cines-engine is', "Cine's engine is one"], ['Build your own', 'Want your own'],
    ['The Weight of Heaven: the story', 'Now the first film'], ['Look and camera', "Osita's bible sets"], ['References', "Osita's order references"],
    ['The auteur prompt', 'Every take is driven'], ['Generating the takes', 'Nothing is generated before'], ['Edit, grade and sound', 'Every cut is a script'],
    ['The D-Word: the story', 'The second film The'], ['A 2D look, and the references', 'This film is drawn'], ['Takes in CapCut', 'Who pressed the button'],
    ['The free clean-up', 'Every take came back'], ['Sound for the D-Word', 'For the intro Osita'], ['The voice experiment', 'Each cap -cut take'],
    ['How Claude listens and makes sound', 'Mostly Claude listens'], ['Skills, agents and reviews', 'The handbook has changed'], ['Where it falls short', 'So where does it fall'],
    ['Cost, and what we\'d keep', 'What did it all cost'],
  ].map(([title, phrase]) => { const t = FILM.W(phrase, { after: T.end - 1 }); return { title, t, time: Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0') }; });
  const GROUPS = [
    { name: 'THE ENGINE', color: '#3A8594', from: 0, to: 2, at: T.first + 1.7 },
    { name: 'THE WEIGHT OF HEAVEN', color: '#5B7A99', from: 2, to: 8, at: T.live },
    { name: 'THE D-WORD', color: '#B23A30', from: 8, to: 14, at: T.cartoon },
    { name: 'SOUND, REVIEWS, WHERE IT FALLS SHORT', color: '#6E5893', from: 14, to: 18, at: T.sound },
  ];
  // the board's rows in world space: a group header, then its chapters
  const TOP = 380, RH = 76, BX = 110, BW = 1420;
  const ROWS = []; GROUPS.forEach((gp, gi) => { ROWS.push({ head: gi }); for (let i = gp.from; i < gp.to; i++) ROWS.push({ ch: i, gi }); });
  ROWS.forEach((r, i) => { r.y = TOP + i * RH; });
  const groupY = gi => { const rs = ROWS.filter(r => r.gi === gi || r.head === gi); return (rs[0].y + rs[rs.length - 1].y + RH) / 2; };
  const H_ALL = TOP + ROWS.length * RH + 80;
  function board(c) {
    const g = c.g, t = c.t;
    g.fillStyle = MKA.C.WALL; g.fillRect(-1200, -1200, 4320, 4400);
    MKA.shadow(g, BX - 40, 60, BW + 80, H_ALL, 26, 0.18); MKA.rr(g, BX - 40, 60, BW + 80, H_ALL, 26); MKA.fs(g, '#FFFDF6', 5);
    const lit = GROUPS.reduce((a, gp, i) => (t >= gp.at ? i : a), -1);
    const all = t >= T.each;
    ROWS.forEach((r, i) => {
      const gi = r.head != null ? r.head : r.gi, gp = GROUPS[gi], on = all || gi === lit, k = all ? 1 : seg(t, gp.at, gp.at + 0.35) * (gi === lit ? 1 : 0);
      g.save(); g.globalAlpha *= on ? 0.4 + 0.6 * k : (gi < lit ? 0.55 : 0.3);
      if (r.head != null) { MK.chip(g, gp.name, BX + 10, r.y + RH / 2 + 4, { px: 44, color: gp.color, align: 'left' }); }
      else {
        if (on && !all) { MKA.rr(g, BX - 10, r.y + 6, BW + 20, RH - 10, 14); g.fillStyle = 'rgba(255,227,184,' + (0.85 * k) + ')'; g.fill(); }
        g.fillStyle = gp.color; g.fillRect(BX + 10, r.y + 10, 10, RH - 20);
        MKA.text(g, CH[r.ch].time, BX + 50, r.y + RH / 2 + 2, { px: 50, mono: true, w: 700, color: '#6A7180' });
        MKA.text(g, CH[r.ch].title, BX + 250, r.y + RH / 2 + 2, { px: 54, w: on ? 900 : 800, color: on ? MKA.C.INK : '#4A5160', maxW: BW - 380 });
        // the Copy-this star, chapter after chapter, on "worth copying"
        const st = seg(t, T.worth + r.ch * 0.06, T.worth + r.ch * 0.06 + 0.3);
        if (st > 0) MKA.star(g, BX + BW - 70, r.y + RH / 2, 46 * (0.4 + 0.6 * MKA.eo(st)), { rot: (1 - st) * 0.8 });
      }
      g.restore();
    });
  }
  FILM.seq({
    id: 'C02', title: "What you'll get", chapter: "What you'll get", from: T.first,
    sound(S) {
      S.cue('card_land_1', T.first + 0.05, { x: 960 });
      GROUPS.forEach(gp => S.cue('click', gp.at + 0.05, { x: 700 }));
      S.cue('stage_1', T.worth, { x: 1400 });
    },
    shots: [
      { at: T.first, name: 'the chapter card over the top of the board, then the engine\'s two chapters light', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, u = MKA.eio(seg(t, GROUPS[0].at - 0.6, GROUPS[0].at + 0.3));
          c.camera({ x: 960, y: lerp(300, groupY(0) + 60, u), zoom: 1.02 + 0.03 * seg(t, T.first, T.live), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: t > GROUPS[0].at ? 'point' : 'stand', expr: 'happy', turn: 0.45, look: [1, t > GROUPS[0].at ? -0.1 : -0.3], blinks: [T.first + 2.4] });
          STAGE.chapterCard(c, T.first, T.first + 1.8, "What you'll get");
        } },
      { at: T.live, name: 'The Weight of Heaven\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: groupY(1) + 30 * seg(t, T.live, T.cartoon), zoom: 1.0 + 0.04 * seg(t, T.live, T.cartoon), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'point', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.live + 1.6] });
        } },
      { at: T.cartoon, name: 'the D-Word\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: groupY(2) + 30 * seg(t, T.cartoon, T.sound), zoom: 1.0 + 0.04 * seg(t, T.cartoon, T.sound), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'explain', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.cartoon + 1.2] });
        } },
      { at: T.sound, name: 'sound, reviews and where it falls short light', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: groupY(3) + 20 * seg(t, T.sound, T.each), zoom: 1.04, free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'point', expr: 'happy', turn: 0.45, look: [1, -0.1], blinks: [T.sound + 1.4] });
        } },
      { at: T.each, name: 'the board pulls back; the Copy-this star lands beside every chapter', in: { type: 'cut' },
        draw(c) {
          const t = c.t, u = MKA.eio(seg(t, T.each, T.each + 1.3)), zEnd = 1080 / (H_ALL + 60);
          c.camera({ x: lerp(960, 1180, u), y: lerp(groupY(3), 60 + H_ALL / 2, u), zoom: lerp(1.0, zEnd, u) * (1 + 0.03 * seg(t, T.each + 1.3, T.end)), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1700, y: 1060, s: 0.8, face: -1, pose: t > T.worth ? 'arms_up' : 'stand', expr: 'happy', turn: 0.4, look: [1, -0.2], blinks: [T.each + 0.5] });
        } },
    ],
  });
})();
