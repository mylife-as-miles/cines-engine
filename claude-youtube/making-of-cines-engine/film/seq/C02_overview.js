/* C02 · WHAT YOU'LL GET ("First, the engine" to "worth copying.")
   The chapter card, then the video's chapter list on a long board, each chapter with its real start time (read from the
   sequences themselves, so a re-timed narration re-times the list). You stand beside it and react, a different beat for each
   group. Each group lights as it is named and the camera travels down to it: the engine (3-4), The Weight of Heaven (5-10),
   the D-Word (11-16), the two other kinds of film (B01, G01), then the checks, the limits and the cost (17-20). Where the board runs past the frame, its rows fade
   into the paper. On "Each step ends" the chapter rows fade, the long board closes into one card, and the five group headers
   gather on it into one readable stack (56 px); on "worth copying" the orange
   Copy-this star (the one that ends those chapters) lands beside each header, one star for each of its chapters that really
   ends on a Copy-this card (read from the sequences' own code, so a chapter without one gets no star). */
(function () {
  'use strict';
  const { W } = FILM.from(FILM.W('First the engine'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    first: W('First the engine'), engine: W('engine'), recipe: W('a recipe'),
    live: W('Then the live -action'), cartoon: W('Then the cartoon'), sound: W('Then the sound'),
    each: W('Each step ends'), worth: W('worth copying'), falls: W('falls short'),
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
  // the groups: named, not the narration's words; each with your beat while it is lit (pose, expression, where you look)
  const GROUPS = [
    { name: 'THE ENGINE', color: '#3A8594', ids: ['C03', 'C04'], at: T.engine, hero: { pose: 'point', expr: 'neutral', look: [1, -0.15] } },
    { name: 'THE WEIGHT OF HEAVEN', color: '#5B7A99', ids: ['C05', 'C06', 'C07', 'C08', 'C09', 'C10'], at: T.live, hero: { pose: 'explain', expr: 'neutral', look: [1, -0.05] } },
    { name: 'THE D-WORD', color: '#B23A30', ids: ['C11', 'C12', 'C13', 'C14', 'C15', 'C16'], at: T.cartoon, hero: { pose: 'finger_up', expr: 'smug', look: [1, 0] } },
    { name: 'ALSO MADE HERE', color: '#E89A3A', ids: ['B01', 'G01'], at: T.two, hero: { pose: 'hand_mouth', expr: 'surprised', look: [1, -0.05] } },
    { name: 'CHECKS, LIMITS, COST', color: '#6E5893', ids: ['C17', 'C18', 'C19', 'C20'], at: T.sound, hero: { pose: 'think', expr: 'neutral', look: [1, -0.1] } },
  ];
  // a chapter earns a star only if its sequence really ends on the Copy-this card (MK.copyCard in one of its shots)
  const hasCard = id => { const q = FILM.lib[id]; return !!(q && q.shots && q.shots.some(s => /copyCard/.test(String(s.draw)))); };
  const G_SOUND = 4, G_TWO = 3;
  // the board's rows in world space: a group header, then its chapters (laid out on the first draw)
  const TOP = 380, RH = 76, BX = 150, BW = 1380;
  let L = null;
  function layout() {
    if (L) return L; const rows = [];
    GROUPS.forEach((gp, gi) => { const chs = gp.ids.map(id => Object.assign({ id, card: hasCard(id) }, chapterOf(id) || {})).filter(ch => ch.title); if (!chs.length) return; gp.stars = chs.filter(ch => ch.card).length; rows.push({ head: gi }); chs.forEach(ch => rows.push({ ch, gi })); });
    rows.forEach((r, i) => { r.y = TOP + i * RH; r.i = i; });
    return (L = { rows, H: TOP + rows.length * RH + 80 });
  }
  const groupY = gi => { const rs = layout().rows.filter(r => r.gi === gi || r.head === gi); if (!rs.length) return gi > 0 ? groupY(gi - 1) : 540; return (rs[0].y + rs[rs.length - 1].y + RH) / 2; };
  const fmt = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  function board(c, o) {
    o = o || {}; const g = c.g, t = c.t;
    g.fillStyle = MKA.C.WALL; g.fillRect(-4000, -4000, 12000, 12000);
    const { rows, H } = layout();
    MKA.shadow(g, BX - 40, 60, BW + 80, H, 26, 0.18); MKA.rr(g, BX - 40, 60, BW + 80, H, 26); MKA.fs(g, '#FFFDF6', 5);
    const lit = GROUPS.reduce((a, gp, i) => (t >= gp.at ? i : a), -1);
    const fade = o.fade || 0;
    rows.forEach((r) => {
      const gi = r.head != null ? r.head : r.gi, gp = GROUPS[gi], on = gi === lit, k = seg(t, gp.at, gp.at + 0.35) * (on ? 1 : 0);
      if (r.head != null && o.noHeads) return;
      g.save(); g.globalAlpha *= (on ? 0.4 + 0.6 * k : (gi < lit ? 0.55 : 0.3)) * (r.head != null ? 1 : 1 - fade);
      if (r.head != null) { MK.chip(g, gp.name, BX + 10, r.y + RH / 2 + 4, { px: 48, color: gp.color, align: 'left' }); }
      else {
        if (on) { MKA.rr(g, BX - 10, r.y + 6, BW + 20, RH - 10, 14); g.fillStyle = 'rgba(255,227,184,' + (0.85 * k) + ')'; g.fill(); }
        g.fillStyle = gp.color; g.fillRect(BX + 10, r.y + 10, 10, RH - 20);
        if (r.ch.t != null) MKA.text(g, fmt(r.ch.t), BX + 50, r.y + RH / 2 + 2, { px: 50, mono: true, w: 700, color: '#6A7180' });
        MKA.text(g, r.ch.title, BX + 250, r.y + RH / 2 + 2, { px: 54, w: on ? 900 : 800, color: on ? MKA.C.INK : '#4A5160', maxW: BW - 380 });
      }
      g.restore();
    });
  }
  // where the board runs past the top or bottom of the frame, its rows fade into the paper (screen space, after c.reset()):
  // nothing is sliced by the frame's edge. cy, z: the shot's camera
  function edgeFade(c, cy, z) {
    const g = c.g, { H } = layout(), band = 120, sx0 = 960 + (BX - 40 - 960) * z + 6, sx1 = 960 + (BX + BW + 40 - 960) * z - 6;
    const top = 540 + (60 - cy) * z, bot = 540 + (60 + H - cy) * z, P = a => 'rgba(255,253,246,' + a + ')';
    g.save();
    if (top < band) { const y0 = Math.max(0, top + 6), gr = g.createLinearGradient(0, 0, 0, band); gr.addColorStop(0, P(1)); gr.addColorStop(0.35, P(0.85)); gr.addColorStop(1, P(0)); g.fillStyle = gr; g.fillRect(sx0, y0, sx1 - sx0, band - y0); }
    if (bot > 1080 - band) { const y1 = Math.min(1080, bot - 6), gr = g.createLinearGradient(0, 1080 - band, 0, 1080); gr.addColorStop(0, P(0)); gr.addColorStop(0.65, P(0.85)); gr.addColorStop(1, P(1)); g.fillStyle = gr; g.fillRect(sx0, 1080 - band, sx1 - sx0, y1 - (1080 - band)); }
    g.restore();
  }
  // you, beside the board: the lit group's beat (o overrides)
  const hero = (c, gi, o) => c.fig('hero', Object.assign({ x: 1720, y: 1012, s: 0.72, face: -1, pose: 'stand', expr: 'neutral', turn: 0.45, look: [1, -0.1] }, gi >= 0 ? GROUPS[gi].hero : {}, o || {}));
  FILM.seq({
    id: 'C02', title: "What you'll get", chapter: "What you'll get", from: T.first,
    sound(S) {
      S.cue('card_land_1', T.first + 0.05, { x: 960 });
      GROUPS.forEach(gp => S.cue('click', gp.at + 0.05, { x: 700 }));
      S.cue('stage_1', T.worth, { x: 1400 });
    },
    shots: [
      { at: T.first, name: 'the chapter card over the top of the board; the camera tilts down on "First"; the engine\'s two chapters light on "engine"', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, u = MKA.eio(seg(t, T.first + 0.1, T.engine + 0.3));
          const cy = lerp(300, groupY(0) + 60, u), z = 1.02 + 0.02 * seg(t, T.first, T.live);
          c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          hero(c, t > T.engine ? 0 : -1, { blinks: [T.first + 2.4], look: t > T.engine ? [1, -0.15] : [1, -0.45] });
          STAGE.chapterCard(c, T.first, T.first + 1.8, "What you'll get");
        } },
      { at: T.live, name: 'The Weight of Heaven\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(1) + 30 * seg(t, T.live, T.cartoon), z = 1.0 + 0.04 * seg(t, T.live, T.cartoon); c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          hero(c, 1, { blinks: [T.live + 1.6], nod: FILM.nod(t, [T.live + 1.2]) * 0.4 });
        } },
      { at: T.cartoon, name: 'the D-Word\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(2) + 30 * seg(t, T.cartoon, T.two), z = 1.0 + 0.04 * seg(t, T.cartoon, T.two); c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          hero(c, 2, { blinks: [T.cartoon + 1.2] });
        } },
      { at: T.two, name: 'also made here: the Blender documentary and the game trailer light, with their times', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(G_TWO) + 20 * seg(t, T.two, T.sound), z = 1.04; c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          hero(c, 3, { blinks: [T.two + 1.6], expr: t > T.two + 1.4 ? 'proud' : 'surprised', pose: t > T.two + 1.4 ? 'point' : 'hand_mouth' });
        } },
      { at: T.sound, name: 'the checks, the limits and the cost light; you wince on "falls short"', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(G_SOUND) + 20 * seg(t, T.sound, T.each), z = 1.04; c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          const wince = t > T.falls;
          hero(c, 4, { blinks: [T.sound + 1.4], pose: wince ? 'shrug' : 'think', expr: wince ? 'worried' : 'neutral' });
        } },
      { at: T.each, name: 'the rows fade and the five headers gather; on "worth copying" a star for each chapter that ends on a Copy-this card', in: { type: 'cut' },
        draw(c) {
          const t = c.t, g = c.g, u = MKA.eio(seg(t, T.each, T.each + 1.1)), camY = groupY(G_SOUND);
          c.camera({ x: 960, y: camY, zoom: 1.0, free: true });
          board(c, { fade: seg(t, T.each, T.each + 0.6), noHeads: true }); c.reset(); edgeFade(c, camY, 1);
          // the long board closes into one card that holds the stack: its ends come into the frame as the rows go
          const u2 = seg(t, T.each + 0.4, T.each + 1.1);
          if (u2 > 0) { g.save(); g.globalAlpha *= u2; g.fillStyle = MKA.C.WALL; g.fillRect(0, 0, 1920, 1080); MKA.shadow(g, BX - 40, 110, BW + 80, 860, 26, 0.18); MKA.rr(g, BX - 40, 110, BW + 80, 860, 26); MKA.fs(g, '#FFFDF6', 5); g.restore(); }
          // the headers, from their places on the board to a stack (screen space under the shot's push)
          const heads = layout().rows.filter(r => r.head != null), n = heads.length, gap = 150, y0 = 540 - gap * (n - 1) / 2 - 20;
          heads.forEach((r, j) => {
            const gp = GROUPS[r.head], y = lerp(r.y + RH / 2 + 4 - camY + 540, y0 + j * gap, u), px = lerp(48, 56, u);
            const ch = MK.chip(g, gp.name, BX + 10, y, { px, color: gp.color, align: 'left' });
            for (let s = 0; s < (gp.stars || 0); s++) {
              const st = seg(t, T.worth + j * 0.12 + s * 0.06, T.worth + j * 0.12 + s * 0.06 + 0.3);
              if (st > 0) MKA.star(g, ch.x + ch.w + 60 + s * 86, y, 36 * (0.4 + 0.6 * MKA.eo(st)), { rot: (1 - st) * 0.8 });
            }
          });
          hero(c, -1, { pose: t > T.worth ? 'thumbs_up' : 'stand', expr: t > T.worth ? 'happy' : 'neutral', look: [1, -0.1], blinks: [T.each + 0.5] });
        } },
    ],
  });
})();
