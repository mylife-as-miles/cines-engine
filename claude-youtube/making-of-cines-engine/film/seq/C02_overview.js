/* C02 · WHAT YOU'LL GET ("First, the engine" to "worth copying.")
   The chapter card, then the video's chapter list on a long board, each chapter with its real start time (worked out here from
   the narration's own words, so a re-timed narration re-times the list). You stand beside it and point. Each group lights as
   it is named and the camera travels down to it: the engine (3-4), The Weight of Heaven (5-10), the D-Word (11-16), the two
   more kinds of film (B01, G01: their rows appear once those sequences exist), then sound, reviews and where it falls short
   (17-20). The rows are the sequences' own chapter titles and starts. On "worth copying" the board pulls back and the orange Copy-this star (the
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
  // the line added for the two new chapters (B01, a Blender documentary; G01, a game trailer)
  T.two = W('two more kinds');
  // the chapters: each sequence's own chapter title and start (read when the board is first drawn, so a re-titled or re-timed
  // chapter shows as it plays); the script's title and first words stand in for a sequence not built yet
  const CH = {
    C03: ['What cines-engine is', "Cine's engine is one"], C04: ['Build your own', 'Want your own'],
    C05: ['The Weight of Heaven: the story', 'Now the first film'], C06: ['Look and camera', "Osita's bible sets"], C07: ['References', "Osita's order references"],
    C08: ['The auteur prompt', 'Every take is driven'], C09: ['Generating the takes', 'Nothing is generated before'], C10: ['Edit, grade and sound', 'Every cut is a script'],
    C11: ['The D-Word: the story', 'The second film The'], C12: ['A 2D look, and the references', 'This film is drawn'], C13: ['Takes in CapCut', 'Who pressed the button'],
    C14: ['The free clean-up', 'Every take came back'], C15: ['Sound for the D-Word', 'For the intro Osita'], C16: ['The voice experiment', 'Each cap -cut take'],
    C17: ['How Claude listens and makes sound', 'Mostly Claude listens'], C18: ['Skills, agents and reviews', 'The handbook has changed'], C19: ['Where it falls short', 'So where does it fall'],
    C20: ['Cost, and what we\'d keep', 'What did it all cost'],
    B01: ['A documentary built in Blender', null], G01: ['A game trailer', null],   // the narration's own words, until those sequences exist
  };
  function chapterOf(id) {
    const q = FILM.lib[id]; if (q && typeof q.from === 'number' && (q.chapter || q.title)) return { title: q.chapter || q.title, t: q.from };
    const fb = CH[id]; if (!fb) return null; if (fb[1] == null) return { title: fb[0], t: null }; const t = MKA.findW(fb[1], T.end - 1); return t == null ? null : { title: fb[0], t };
  }
  const GROUPS = [
    { name: 'THE ENGINE', color: '#3A8594', ids: ['C03', 'C04'], at: T.first + 1.7 },
    { name: 'THE WEIGHT OF HEAVEN', color: '#5B7A99', ids: ['C05', 'C06', 'C07', 'C08', 'C09', 'C10'], at: T.live },
    { name: 'THE D-WORD', color: '#B23A30', ids: ['C11', 'C12', 'C13', 'C14', 'C15', 'C16'], at: T.cartoon },
    { name: 'TWO MORE KINDS OF FILM', color: '#E89A3A', ids: ['B01', 'G01'], at: T.two },
    { name: 'SOUND, REVIEWS, WHERE IT FALLS SHORT', color: '#6E5893', ids: ['C17', 'C18', 'C19', 'C20'], at: T.sound },
  ];
  const G_SOUND = 4, G_TWO = 3;
  // the board's rows in world space: a group header, then its chapters (laid out on the first draw)
  const TOP = 380, RH = 76, BX = 110, BW = 1420;
  let L = null;
  function layout() {
    if (L) return L; const rows = [];
    GROUPS.forEach((gp, gi) => { const chs = gp.ids.map(chapterOf).filter(Boolean); if (!chs.length) return; rows.push({ head: gi }); chs.forEach(ch => rows.push({ ch, gi })); });
    rows.forEach((r, i) => { r.y = TOP + i * RH; r.i = i; });
    return (L = { rows, H: TOP + rows.length * RH + 80 });
  }
  const groupY = gi => { const rs = layout().rows.filter(r => r.gi === gi || r.head === gi); if (!rs.length) return gi > 0 ? groupY(gi - 1) : 540; return (rs[0].y + rs[rs.length - 1].y + RH) / 2; };
  const fmt = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  function board(c) {
    const g = c.g, t = c.t;
    g.fillStyle = MKA.C.WALL; g.fillRect(-4000, -4000, 12000, 12000);
    const { rows, H } = layout();
    MKA.shadow(g, BX - 40, 60, BW + 80, H, 26, 0.18); MKA.rr(g, BX - 40, 60, BW + 80, H, 26); MKA.fs(g, '#FFFDF6', 5);
    const lit = GROUPS.reduce((a, gp, i) => (t >= gp.at ? i : a), -1);
    const all = t >= T.each;
    rows.forEach((r, i) => {
      const gi = r.head != null ? r.head : r.gi, gp = GROUPS[gi], on = all || gi === lit, k = all ? 1 : seg(t, gp.at, gp.at + 0.35) * (gi === lit ? 1 : 0);
      g.save(); g.globalAlpha *= on ? 0.4 + 0.6 * k : (gi < lit ? 0.55 : 0.3);
      if (r.head != null) { MK.chip(g, gp.name, BX + 10, r.y + RH / 2 + 4, { px: 48, color: gp.color, align: 'left' }); }
      else {
        if (on && !all) { MKA.rr(g, BX - 10, r.y + 6, BW + 20, RH - 10, 14); g.fillStyle = 'rgba(255,227,184,' + (0.85 * k) + ')'; g.fill(); }
        g.fillStyle = gp.color; g.fillRect(BX + 10, r.y + 10, 10, RH - 20);
        if (r.ch.t != null) MKA.text(g, fmt(r.ch.t), BX + 50, r.y + RH / 2 + 2, { px: 50, mono: true, w: 700, color: '#6A7180' });
        MKA.text(g, r.ch.title, BX + 250, r.y + RH / 2 + 2, { px: 54, w: on ? 900 : 800, color: on ? MKA.C.INK : '#4A5160', maxW: BW - 380 });
        // the Copy-this star, chapter after chapter, on "worth copying"
        const st = seg(t, T.worth + r.i * 0.055, T.worth + r.i * 0.055 + 0.3);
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
          const t = c.t; const t1 = T.two; c.camera({ x: 960, y: groupY(2) + 30 * seg(t, T.cartoon, t1), zoom: 1.0 + 0.04 * seg(t, T.cartoon, t1), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'explain', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.cartoon + 1.2] });
        } },
      { at: T.two, name: 'two more kinds of film light: the Blender documentary, the game trailer (B01, G01)', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: groupY(G_TWO) + 20 * seg(t, T.two, T.sound), zoom: 1.06, free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'point', expr: 'happy', turn: 0.45, look: [1, 0], blinks: [T.two + 1.1] });
        } },
      { at: T.sound, name: 'sound, reviews and where it falls short light', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: groupY(G_SOUND) + 20 * seg(t, T.sound, T.each), zoom: 1.04, free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1720, y: 1060, s: 0.72, face: -1, pose: 'point', expr: 'happy', turn: 0.45, look: [1, -0.1], blinks: [T.sound + 1.4] });
        } },
      { at: T.each, name: 'the board pulls back; the Copy-this star lands beside every chapter', in: { type: 'cut' },
        draw(c) {
          const t = c.t, u = MKA.eio(seg(t, T.each, T.each + 1.3)), H_ALL = layout().H, zEnd = 1080 / (H_ALL + 60);
          c.camera({ x: lerp(960, 1180, u), y: lerp(groupY(G_SOUND), 60 + H_ALL / 2, u), zoom: lerp(1.0, zEnd, u) * (1 + 0.03 * seg(t, T.each + 1.3, T.end)), free: true });
          board(c); c.reset();
          c.fig('hero', { x: 1700, y: 1060, s: 0.8, face: -1, pose: t > T.worth ? 'arms_up' : 'stand', expr: 'happy', turn: 0.4, look: [1, -0.2], blinks: [T.each + 0.5] });
        } },
    ],
  });
})();
