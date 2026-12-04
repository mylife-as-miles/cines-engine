/* C02 · WHAT YOU'LL GET ("First, the engine" to "worth copying.")
   The chapter card, then the video's chapter list on a long board, each chapter with its real start time (read from the
   sequences themselves, so a re-timed narration re-times the list). Each group lights as its line names it and the camera travels
   down to it: the engine (3-4), The Weight of Heaven (5-10), the D-Word (11-16), the four other kinds of film (the Blender
   documentary, the game trailer, the shorts drawn in code, the story series), the graphics and the style (motion graphics, a style
   taught from a video), then the checks, the limits and the cost (17-20). In the two groups added on 3 and 4 December each chapter
   lights on its own word. Beside the board, a print of what each group is lands on its word: the handbook for the engine, the
   fleet over the plain (The Weight of Heaven), Stan at his desk (the D-Word); then a pile of four prints, one on each named film
   (the documentary's two-shot, the trailer's living chess board, One Too Many's party, You've Changed's thumbnail); the
   documentary's route map on "motion graphics" and Seven Days of No's living room on "teach", five of its colours dropping out of
   it on "style"; the earshot headphones for the checks. You stand under the prints, look up at each as it lands, then back to the
   board. Where the board runs past the frame, its rows fade into the paper. On "Each step ends" a straight cut to the contents on
   one card, in two columns (48 px, the group colours down their left), and on "one thing" a small Copy-this mark (a miniature of
   the card's orange tile and star) lands beside each chapter that really ends on a Copy-this card (read from the sequences' own
   code, so a chapter without one, or not built yet, gets none); "copy this" names the mark on "copying". One mark a chapter:
   never rows of stars. Media: tools/media/a.sh (c02_*: bash tools/media/a.sh c02). */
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
  // the two lines re-voiced on 4 December for the six chapters added on 3 and 4 December (C02_03b, C02_03c)
  T.more = W('Then more kinds'); T.doc = W('documentary', { after: T.more }); T.game = W('game trailer', { after: T.more });
  T.shorts = W('shorts drawn', { after: T.more }); T.series = W('story series', { after: T.more });
  T.mg = W('Then motion graphics'); T.motion = W('motion graphics', { after: T.mg }); T.teach = W('teach Claude', { after: T.mg });
  T.style = W('style', { after: T.teach });
  T.one = W('one thing', { after: T.each }); T.copying = W('copying', { after: T.each });
  // the chapters: each sequence's own chapter title and start (read when the board is first drawn, so a re-titled or re-timed
  // chapter shows as it plays); the script's title and the narration's first words stand in for a sequence not built yet
  const CH = {
    C03: ['What cines-engine is', "Cine's engine is one"], C04: ['Build your own', 'Want your own'],
    C05: ['The Weight of Heaven: the story', 'Now the first film'], C06: ['Look and camera', "Osita's bible sets"], C07: ['References', "Osita's order references"],
    C08: ['The auteur prompt', 'Every take is driven'], C09: ['Generating the takes', 'Nothing is generated before'], C10: ['Edit, grade and sound', 'Every cut is a script'],
    C11: ['The D-Word: the story', 'The second film The'], C12: ['A 2D look, and the references', 'This film is drawn'], C13: ['Takes in CapCut', 'Who pressed the button'],
    C14: ['The free clean-up', 'Every take came back'], C15: ['Sound for the D-Word', 'For the intro Osita'], C16: ['The voice experiment', 'Each cap -cut take'],
    B01: ['A documentary built in Blender', 'Those were two films'], G01: ['A game trailer in code', 'The same engine also makes'],
    F01: ['Animated shorts made in code', "Three of Osita's short films"], Y01: ['A narrated story series', 'Osita also makes a narrated'],
    M01: ['Motion graphics', 'The last of the six studios'], V01: ['Teach Claude a style from a video', 'Can you hand Claude a video'],
    C17: ['How Claude listens and makes sound', 'Mostly Claude listens'], C18: ['Skills, agents and reviews', 'The handbook has changed'], C19: ['Where it falls short', 'So where does it fall'],
    C20: ['Cost, and what we\'d keep', 'What did it all cost'],
  };
  function chapterOf(id) {
    const q = FILM.lib[id]; if (q && typeof q.from === 'number' && (q.chapter || q.title)) return { title: q.chapter || q.title, t: q.from };
    const fb = CH[id]; if (!fb) return null; if (fb[1] == null) return { title: fb[0], t: null }; const t = MKA.findW(fb[1], T.end - 1); return t == null ? null : { title: fb[0], t };
  }
  // the groups: named, not the narration's words; each with your beat while it is lit (pose, expression, where you look).
  // A chapter in ROW_AT lights on its own word inside its lit group (the chapters added on 3 and 4 December, named one by one)
  const GROUPS = [
    { name: 'THE ENGINE', color: '#3A8594', ids: ['C03', 'C04'], at: T.engine, hero: { pose: 'point', expr: 'neutral', look: [1, -0.15] } },
    { name: 'THE WEIGHT OF HEAVEN', color: '#5B7A99', ids: ['C05', 'C06', 'C07', 'C08', 'C09', 'C10'], at: T.live, hero: { pose: 'explain', expr: 'neutral', look: [1, -0.05] } },
    { name: 'THE D-WORD', color: '#B23A30', ids: ['C11', 'C12', 'C13', 'C14', 'C15', 'C16'], at: T.cartoon, hero: { pose: 'finger_up', expr: 'smug', look: [1, 0] } },
    { name: 'ALSO MADE HERE', color: '#E89A3A', ids: ['B01', 'G01', 'F01', 'Y01'], at: T.more, hero: { pose: 'hand_mouth', expr: 'surprised', look: [1, -0.05] } },
    // V01 (teach Claude a style from a video) sits with M01, not with the films and not with the checks: the voice names the two in
    // one line (C02_03c), so they light together; V01 is a method for any studio's look, not another kind of film; and it plays
    // between M01 and C17, which it hands over to ("That's how Claude watches. Next, how it listens"), so its group sits right
    // above the checks
    { name: 'GRAPHICS AND STYLE', color: '#3F8F52', ids: ['M01', 'V01'], at: T.mg, hero: { pose: 'explain', expr: 'happy', look: [1, -0.1] } },
    { name: 'CHECKS, LIMITS, COST', color: '#6E5893', ids: ['C17', 'C18', 'C19', 'C20'], at: T.sound, hero: { pose: 'think', expr: 'neutral', look: [1, -0.1] } },
  ];
  const ROW_AT = { B01: T.doc, G01: T.game, F01: T.shorts, Y01: T.series, M01: T.motion, V01: T.teach };
  // a chapter earns a star only if its sequence really ends on the Copy-this card (MK.copyCard in one of its shots)
  const hasCard = id => { const q = FILM.lib[id]; return !!(q && q.shots && q.shots.some(s => /copyCard/.test(String(s.draw)))); };
  const G_MORE = 3, G_GS = 4, G_SOUND = 5;
  // the board's rows in world space: a group header, then its chapters (laid out on the first draw); the board keeps the left of
  // the frame (its card x 100 to 1280), the prints the right
  const TOP = 380, RH = 76, BX = 140, BW = 1100;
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
      const gi = r.head != null ? r.head : r.gi, gp = GROUPS[gi], on = gi === lit, at = (r.ch && ROW_AT[r.ch.id]) || gp.at, k = seg(t, at, at + 0.35) * (on ? 1 : 0);
      if (r.head != null && o.noHeads) return;
      g.save(); g.globalAlpha *= (on ? 0.4 + 0.6 * (r.head != null ? seg(t, gp.at, gp.at + 0.35) : k) : (gi < lit ? 0.55 : 0.3)) * (r.head != null ? 1 : 1 - fade);
      if (r.head != null) { MK.chip(g, gp.name, BX + 10, r.y + RH / 2 + 4, { px: 48, color: gp.color, align: 'left' }); }
      else {
        if (on && k > 0) { MKA.rr(g, BX - 10, r.y + 6, BW + 20, RH - 10, 14); g.fillStyle = 'rgba(255,227,184,' + (0.85 * k) + ')'; g.fill(); }
        g.fillStyle = gp.color; g.fillRect(BX + 10, r.y + 10, 10, RH - 20);
        if (r.ch.t != null) MKA.text(g, fmt(r.ch.t), BX + 40, r.y + RH / 2 + 2, { px: 48, mono: true, w: 700, color: '#6A7180' });
        MKA.text(g, r.ch.title, BX + 210, r.y + RH / 2 + 2, { px: 48, w: on && k > 0.5 ? 900 : 800, color: on && k > 0 ? MKA.C.INK : '#4A5160', maxW: BW - 230 });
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
  // you, beside the board under the print: the lit group's beat (o overrides); for 1.2 s after a print lands (t0, or the latest of
  // a list of landings already passed) you look up at it
  const hero = (c, gi, o, t0) => { if (Array.isArray(t0)) t0 = t0.filter(x => x <= c.t).pop(); const up = t0 != null && c.t > t0 + 0.15 && c.t < t0 + 1.35;
    return c.fig('hero', Object.assign({ x: 1600, y: 1012, s: 0.56, face: -1, pose: 'stand', expr: 'neutral', turn: 0.45, look: [1, -0.1] }, gi >= 0 ? GROUPS[gi].hero : {}, o || {}, up ? { look: [-0.15, -1] } : {})); };
  // the prints beside the board (screen space): what each group is, landing on its word (a short rise and settle). The new prints
  // are made by tools/media/a.sh (c02_*); the documentary's and the trailer's are their own chapters' stills (e.sh, f.sh)
  MK.add({
    a_c02_doc: 'out/media/e/e_two_shot.jpg', a_c02_game: 'out/media/f/f_chess.jpg',
    a_c02_shorts: 'out/media/a/c02_shorts.jpg', a_c02_series: 'out/media/a/c02_series.jpg', a_c02_route: 'out/media/a/c02_route.jpg', a_c02_look: 'out/media/a/c02_look.jpg',
  });
  // five of the living room's own flat colours, sampled by tools/media/a.sh (the lamp shade, a cushion, the sofa, a leaf, the pot)
  const SWATCHES = ['#FFE293', '#DA9855', '#A9684C', '#5F7357', '#8085A7'];
  function print(g, im, x, y, w, h, rot) {
    g.save(); g.translate(x + w / 2, y + h / 2); g.rotate(rot || 0); g.translate(-x - w / 2, -y - h / 2);
    MKA.shadow(g, x - 14, y - 14, w + 28, h + 28, 10, 0.2); MKA.rr(g, x - 14, y - 14, w + 28, h + 28, 10); MKA.fs(g, '#F3E3C8', 4.6);
    MK.drawImg(g, MK.img[im], x, y, w, h, 'cover'); g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.4; g.strokeStyle = MKA.C.INK; g.stroke(); g.restore();
  }
  const land = (g, t, t0, fn) => { const u = seg(t, t0, t0 + 0.4); if (u <= 0) return; g.save(); g.globalAlpha *= Math.min(1, u * 2.5); g.translate(0, -(1 - MKA.eo(u)) * 50); fn(); g.restore(); };
  // the colours drop out of the living room's print, one after another, and settle in a row along its lower edge
  function swatches(g, t, t0, x, y) {
    SWATCHES.forEach((col, i) => {
      const u = seg(t, t0 + i * 0.08, t0 + i * 0.08 + 0.4); if (u <= 0) return; const e = MKA.eo(u), sx = x + i * 74;
      g.save(); g.globalAlpha *= Math.min(1, u * 3); g.translate(sx, y - (1 - e) * 90);
      MKA.shadow(g, -29, -29, 58, 58, 12, 0.22); MKA.rr(g, -29, -29, 58, 58, 12); MKA.fs(g, col, 3.6); g.restore();
    });
  }
  // the four films (ALSO MADE HERE) land as a pile, each on its word, the newest on top; the graphics and the style as a pair
  const PILE = () => [[T.doc, 'a_c02_doc', 1300, 92, 400, 225, -0.035], [T.game, 'a_c02_game', 1430, 152, 400, 225, 0.03],
    [T.shorts, 'a_c02_shorts', 1306, 226, 400, 216, -0.02], [T.series, 'a_c02_series', 1428, 296, 400, 225, 0.035]];
  function picture(c, gi) {
    const g = c.g, t = c.t;
    if (gi === 0) land(g, t, T.engine, () => MK.book(g, 1580, 300, 0.9, {}));
    if (gi === 1) land(g, t, T.live, () => print(g, 'a_c00_fleet', 1330, 190, 500, 218));
    if (gi === 2) land(g, t, T.cartoon, () => print(g, 'a_stan_typing', 1330, 150, 500, 281));
    if (gi === G_MORE) PILE().forEach(p => land(g, t, p[0], () => print(g, p[1], p[2], p[3], p[4], p[5], p[6])));
    if (gi === G_GS) {
      land(g, t, T.motion, () => print(g, 'a_c02_route', 1296, 100, 440, 248, -0.03));
      land(g, t, T.teach, () => { print(g, 'a_c02_look', 1420, 282, 400, 225, 0.03); swatches(g, t, T.style, 1472, 506); });
    }
    if (gi === G_SOUND) land(g, t, T.sound, () => MK.headphones(g, 1580, 230, 0.95, { anchor: 'top', label: 'earshot', labelAt: 'above', labelPx: 52 }));
  }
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
          picture(c, 0); hero(c, t > T.engine ? 0 : -1, { blinks: [T.first + 2.4], look: t > T.engine ? [1, -0.15] : [1, -0.45] }, T.engine);
          STAGE.chapterCard(c, T.first, T.first + 1.8, "What you'll get");
        } },
      { at: T.live, name: 'The Weight of Heaven\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(1) + 30 * seg(t, T.live, T.cartoon), z = 1.0 + 0.04 * seg(t, T.live, T.cartoon); c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          picture(c, 1); hero(c, 1, { blinks: [T.live + 1.6], nod: FILM.nod(t, [T.live + 1.2]) * 0.4 }, T.live);
        } },
      { at: T.cartoon, name: 'the D-Word\'s six chapters light', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(2) + 30 * seg(t, T.cartoon, T.more), z = 1.0 + 0.04 * seg(t, T.cartoon, T.more); c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          picture(c, 2); hero(c, 2, { blinks: [T.cartoon + 1.2] }, T.cartoon);
        } },
      { at: T.more, name: 'also made here: the documentary, the game trailer, the shorts and the series light one by one, a print landing on each', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(G_MORE) + 24 * seg(t, T.more, T.mg), z = 1.03 + 0.02 * seg(t, T.more, T.mg); c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          const wow = t > T.doc + 1.0;
          picture(c, G_MORE); hero(c, G_MORE, { blinks: [T.more + 1.6, T.shorts + 0.9], expr: wow ? 'proud' : 'surprised', pose: wow ? 'point' : 'hand_mouth' }, PILE().map(p => p[0]));
        } },
      { at: T.mg, name: 'graphics and style: motion graphics lights with the route map; teaching a style lights with the living room, its colours drop out on "style"', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(G_GS) + 20 * seg(t, T.mg, T.sound), z = 1.04; c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          const joy = t > T.style + 0.5;
          picture(c, G_GS); hero(c, G_GS, { blinks: [T.mg + 1.5], pose: joy ? 'hands_clasped' : 'explain', expr: 'happy' }, [T.motion, T.teach]);
        } },
      { at: T.sound, name: 'the checks, the limits and the cost light; you wince on "falls short"', in: { type: 'cut' },
        draw(c) {
          const t = c.t, cy = groupY(G_SOUND) + 20 * seg(t, T.sound, T.each), z = 1.04; c.camera({ x: 960, y: cy, zoom: z, free: true });
          board(c); c.reset(); edgeFade(c, cy, z);
          const wince = t > T.falls;
          picture(c, G_SOUND); hero(c, G_SOUND, { blinks: [T.sound + 1.4], pose: wince ? 'shrug' : 'think', expr: wince ? 'worried' : 'neutral' }, T.sound);
        } },
      { at: T.each, name: 'the contents on one card, in two columns; on "one thing" a small Copy-this mark lands beside each chapter that ends on one', in: { type: 'cut' }, push: { from: 1.0, to: 1.01, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const CX = 68, CY = 70, CW = 1784, CH = 940, PX = 48, MARK = 48, tx0 = 84, PAD = 44, GAP = 36;
          MKA.shadow(g, CX, CY, CW, CH, 26, 0.18); MKA.rr(g, CX, CY, CW, CH, 26); MKA.fs(g, '#FFFDF6', 5);
          // the chapters in the board's order, in two columns, never under 48 px: a title longer than the wrap width takes two lines.
          // The columns break where they come out most even, counting the "copy this" key at the foot of the first; the second
          // column starts just after the first column's longest title, so both fit inside the card (44 px clear of its edge); if they
          // do not, the wrap width steps down. The pitch is the largest that fits the card (68 px for today's 24 chapters)
          const m = s => MKA.measure(g, s, PX, 800), rows = layout().rows.filter(r => r.ch);
          let plan = null;
          for (let wrap = 800; wrap >= 520 && !plan; wrap -= 20) {
            const chs = rows.map(r => {
              const it = { ch: r.ch, gp: GROUPS[r.gi], lines: [r.ch.title] }, words = r.ch.title.split(' ');
              if (m(r.ch.title) > wrap && words.length > 1) { let best = null; for (let k = 1; k < words.length; k++) { const a = words.slice(0, k).join(' '), b = words.slice(k).join(' '), w = Math.max(m(a), m(b)); if (!best || w < best.w) best = { a, b, w }; } it.lines = [best.a, best.b]; }
              it.w = Math.max(...it.lines.map(m)); return it;
            });
            const pre = [0]; chs.forEach(it => pre.push(pre[pre.length - 1] + it.lines.length)); const n = chs.length;
            let half = Math.ceil(n / 2), worst = Infinity;
            for (let s = 1; s < n; s++) { const w = Math.max(pre[s] + 1, pre[n] - pre[s]); if (w < worst) { worst = w; half = s; } }
            const x0a = CX + 20, w0 = Math.max(m('copy this'), ...chs.slice(0, half).map(it => it.w)), x0b = x0a + tx0 + w0 + GAP, w1 = Math.max(...chs.slice(half).map(it => it.w));
            if (x0b + tx0 + w1 <= CX + CW - PAD || wrap <= 520) plan = { chs, half, worst, slots1: pre[half], xs: [x0a, x0b] };
          }
          const { chs, half, worst, slots1, xs } = plan;
          const PITCH = Math.min(72, Math.floor((CH - 56) / worst)), TOP0 = CY + (CH - worst * PITCH) / 2;
          let slot = 0, marks = 0;
          chs.forEach((it, i) => {
            if (i === half) slot = 0;
            const col = i < half ? 0 : 1, x0 = xs[col], lines = it.lines;
            const y = TOP0 + slot * PITCH, h = lines.length * PITCH; slot += lines.length;
            const u = seg(t, T.each + 0.05 + i * 0.03, T.each + 0.35 + i * 0.03); if (u <= 0) return;
            g.save(); g.globalAlpha *= u; g.translate(-(1 - MKA.eo(u)) * 24, 0);
            g.fillStyle = it.gp.color; g.fillRect(x0, y + 10, 12, h - 20);
            lines.forEach((ln, j) => MKA.text(g, ln, x0 + tx0, y + PITCH / 2 + 2 + j * PITCH * 0.8 + (lines.length > 1 ? PITCH * 0.1 : 0), { px: PX, w: 800, color: '#2D3340' }));
            g.restore();
            if (it.ch.card) { const t0 = T.one + marks * 0.05; marks++; MKA.copyMark(g, x0 + 46, y + h / 2, MARK, seg(t, t0, t0 + 0.35)); }
          });
          // what the mark is: named on "copying", at the foot of the first column
          const lk = seg(t, T.copying, T.copying + 0.35);
          if (lk > 0) { g.save(); g.globalAlpha *= Math.min(1, lk * 2); const lx = xs[0], ly = TOP0 + slots1 * PITCH + PITCH / 2 + 4; MKA.copyMark(g, lx + 46, ly, MARK, 1);
            MKA.text(g, 'copy this', lx + tx0, ly + 2, { px: PX, w: 900, color: MKA.C.ORANGE }); g.restore(); }
        } },
    ],
  });
})();
