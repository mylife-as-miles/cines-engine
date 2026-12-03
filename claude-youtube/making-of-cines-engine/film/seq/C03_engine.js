/* C03 · WHAT CINES-ENGINE IS ("Cine's engine is one repository" to "finished, accepted work.")
   The chapter card in the sky; the camera tilts down onto the repository drawn as a building, and its commits, day by day
   (1,803 from 5 Nov to 3 Dec 2026, git log --all), climb its side. The six studio doors light. The Claude Film door opens on One
   Too Many, the AI Film door on the D-Word. A production's folder and the starter command. The D-Word's DECISIONS file, its
   "Stan is the boss" entry lit with the author's reason. A production's branch; merges into main; after each merge, the skill
   commit that writes down what the film taught, feeding the book. The book opens on its contents (SKILL.md, 73 lines on main);
   its description line lit. The author asks for a film in Claude Code; Claude restates and asks one question. The book goes
   back on the shelf among the merged films' thumbnails. Facts: research/03 §1, §2, §2.7; research/04 §2.1-2.3;
   ai-film/d-word/design/DECISIONS.md. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W("Cine's engine is one"));
  const { seg, clamp, lerp } = FILM;
  MK.add({ a_otm_cast: 'out/media/a/c03_otm_cast.jpg', a_dw_058: 'out/media/a/c01_dw_058.jpg',
    a_th_ld: 'out/media/a/c03_thumb_long-distance.jpg', a_th_7d: 'out/media/a/c03_thumb_seven-days-of-no.jpg', a_th_fb: 'out/media/a/c03_thumb_firstborn.jpg',
    a_th_yc: 'out/media/a/c03_thumb_youve-changed.jpg', a_th_tp: 'out/media/a/c03_thumb_i-told-one-person.jpg' });
  const T = {
    start: W("Cine's engine is one"), repo: W('repository'), folder1: W('single folder'), git: W('kept in git'), holds: W('holds every film'),
    inside: W('Inside are six studios'), six: W('six studios'), each: W('one for each kind'),
    drawn: W('Films drawn in code'), door1: W('one door'), made: W('Films made with video'), another: W('behind another'),
    prod: W('Each production gets'), own: W('its own folder'), same: W('built the same way'),
    dec: W('A decisions file'), choice: W('every choice'), reason: W('with its reason'), later: W('later sessions'),
    branch: W('Each production also lives'), ownBranch: W('own branch'),
    when: W('When the author says'), finished: W("it's finished"), merges: W('merges into'), mainLine: W('main line'),
    then: W('Then comes the step'), engine: W('an engine'), writes: W('Claude writes down'), taught: W('that film taught'),
    skill: W('The handbook is a Claude Code skill'), skillW: W('skill', { after: W('The handbook is a Claude Code skill') }),
    loads: W('Claude loads it'), evenIf: W('even if nobody'), name: W('its name'),
    use: W('To use it'), asks: W('Osita simply asks'), film: W('for a film'),
    restates: W('Claude restates the brief'), starts: W('starts the branch'), folder: W('and folder'), asksOnly: W('asks only'), decide: Wend("can't decide"),
    copy: W('Copy this'), accepted: W('accepted work'),
    end: FILM.W('Want your own'),
  };
  // commits a day across all refs, 5 Nov to 3 Dec 2026 (git log --all, to the research snapshot: 1,803 in all)
  const COUNTS = { 5: 37, 6: 12, 7: 4, 8: 29, 9: 18, 13: 3, 19: 34, 21: 15, 23: 28, 24: 98, 25: 57, 26: 99, 27: 571, 28: 387, 29: 96, 30: 137, 31: 108, 32: 57, 33: 13 };
  const DAYS = []; for (let d = 5; d <= 33; d++) DAYS.push({ n: COUNTS[d] || 0 });
  const BS = 0.88, BX = 70, BY = 1040, G = MKA.buildingGeom(BX, BY, BS);
  const commitsUpTo = k => { let n = 0; DAYS.forEach((d, i) => { n += d.n * clamp(k * DAYS.length - i, 0, 1); }); return Math.round(n); };
  // the building and its street, with the commit strip's labels
  function street(c, o) {
    const g = c.g, t = c.t; o = o || {}; MKA.sky(g);
    MKA.building(g, BX, BY, BS, Object.assign({ days: DAYS, window: (gg, r) => {   // the studio upstairs, as chapter 1 left it
      const k = r.w / 1920; gg.save(); gg.translate(r.x, r.y - 340 * k); gg.scale(k, k);
      MKA.deskScene(c, { sheet: 1, phones: 1, book: 1, hero: { expr: 'happy', turn: 0.5, look: [1, 0.2] } }); gg.restore(); } }, o));
    if (o.strip > 0) {
      const st = G.strip, a = clamp(o.strip * 4, 0, 1), n = commitsUpTo(o.strip);
      g.save(); g.globalAlpha *= a;
      MK.chip(g, '5 Nov', st.x + st.w + 12, st.y + st.h - 30, { px: 44, color: MKA.C.TEAL_D, align: 'left' });
      if (o.strip > 0.97) MK.chip(g, '3 Dec', st.x + st.w + 12, st.y + 30, { px: 44, color: MKA.C.TEAL_D, align: 'left' });
      MK.bigText(g, n.toLocaleString('en-GB'), st.x + st.w / 2, st.y - 110, { px: 84, color: '#FFE08A' });
      MKA.text(g, 'commits', st.x + st.w / 2, st.y - 50, { px: 48, w: 900, align: 'center', color: MKA.C.INK });
      g.restore();
    }
  }
  // a framed picture growing out of a doorway (u 0..1) toward a target rect, with its name under it
  function outOfDoor(g, d, img, tr, u, name) {
    if (u <= 0) return; const e = MKA.eo(u); const x = lerp(d.x, tr[0], e), y = lerp(d.y, tr[1], e), w = lerp(d.w, tr[2], e), h = lerp(d.h, tr[3], e);
    g.save(); MKA.shadow(g, x - 16, y - 16, w + 32, h + 32, 12, 0.25); MKA.rr(g, x - 16, y - 16, w + 32, h + 32, 12); MKA.fs(g, '#2E323A', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[img], x, y, w, h, 'cover', 1 + 0.04 * u); g.restore();
    if (u > 0.85) { g.globalAlpha *= (u - 0.85) / 0.15; MK.chip(g, name, x + w / 2, y + h + 60, { px: 48, color: MKA.C.DARK }); }
    g.restore();
  }
  // the D-Word's DECISIONS entries, as written (bold headings, in order)
  const DEC = ['The film (1 December 2026).', 'References cleaned, free.', 'Proposed, waiting on the author:', 'Route, accent, language (1 December).',
    'Animation reference libraries kept', '2D terms only (1 December).', 'References on Google Drive (1 December).', 'Stan is the boss (the author, 1 December).', "Stan's Corner (the author, 1 December)."];
  function decisions(g, t, x, y, w, h, litK) {
    MKA.card(g, x, y, w, h, { title: 'THE D-WORD · DECISIONS.md', color: '#B23A30' }, (gg, bx, by, bw) => {
      const n = 9 * seg(t, T.dec + 0.1, T.dec + 1.4);
      MKA.rows(gg, bx, by + 14, bw, DEC.map((s, i) => ({ text: s, lit: i === 7 && litK > 0, icon: null })), { rh: 76, px: 48, n });
    });
  }
  // the git graph of the merges (shot "merges into the main line")
  const MERGES = [{ mx: 560, hash: '730a3bf6', film: 'Long Distance', t: () => T.finished }, { mx: 1080, hash: 'e2109e9f', film: 'Seven Days of No', t: () => T.merges }, { mx: 1600, hash: '2bbf429d', film: 'Firstborn', t: () => T.mainLine }];
  // the skill commits, one after each merge (shot "what that film taught")
  const SKILLS = [{ m: '730a3bf6', mn: 'Long Distance', s: '89b94b8d', sn: 'what Long Distance taught' }, { m: 'e2109e9f', mn: 'Seven Days of No', s: 'cf8ede1a', sn: 'what Seven Days of No taught' }, { m: '2bbf429d', mn: 'Firstborn', s: 'ff28a26c', sn: 'what Firstborn … taught' }];
  const THUMBS = ['a_th_ld', 'a_th_7d', 'a_th_fb', 'a_th_yc', 'a_th_tp'];

  FILM.seq({
    id: 'C03', title: 'What cines-engine is', chapter: 'What cines-engine is', from: T.start,
    sound(S) {
      S.cue('whoosh', T.repo - 0.3, { x: 960 }); S.cue('meter_1', T.git + 0.1, { x: 1650 });
      S.cue('door', T.drawn + 0.15, { x: 240 }); S.cue('door', T.made + 0.15, { x: 1170 });
      S.cue('typing', T.prod + 0.6, { x: 1300 });
      S.cue('page_flip', T.dec, { x: 900 }); S.cue('ding', T.reason + 0.1, { x: 1200 });
      S.cue('click', T.finished + 0.1, { x: 470 }); S.cue('click', T.merges + 0.1, { x: 1010 }); S.cue('click', T.mainLine + 0.1, { x: 1550 });
      S.cue('page_flip', T.writes, { x: 1600 }); S.cue('page_flip', T.taught, { x: 1600 });
      S.cue('page_flip', T.skill + 0.2, { x: 960 });
      S.cue('typing', T.asks - 0.1, { x: 700 }); S.cue('notify', T.asksOnly + 0.1, { x: 1400 }); S.cue('click', T.decide, { x: 1400 });
      S.cue('thud', T.copy + 0.3, { x: 700 });
    },
    shots: [
      { at: T.start, name: 'the chapter card in the sky; the camera tilts down onto the repository, a building', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          const t = c.t, u = MKA.eio(seg(t, T.repo - 0.3, T.repo + 1.2));
          c.camera({ x: 960, y: lerp(-260, 560, u), zoom: 1.0 + 0.03 * seg(t, T.repo, T.inside), free: true });
          street(c, { strip: seg(t, T.git, T.git + 1.8) });
          c.reset(); STAGE.chapterCard(c, T.start, T.start + 1.8, 'What cines-engine is', { y: 400 });
        } },
      { at: T.inside, name: 'six studios: the door plates light one by one', in: { type: 'cut' },
        draw(c) {
          const t = c.t; c.camera({ x: lerp(800, 820, seg(t, T.inside, T.drawn)), y: 800, zoom: 1.32 + 0.04 * seg(t, T.inside, T.drawn), free: true });
          street(c, { strip: 1, plates: 6 * seg(t, T.six - 0.1, T.each + 0.9), lit: Math.floor(6 * seg(t, T.six - 0.1, T.each + 0.9) - 0.01) });
        } },
      { at: T.drawn, name: 'Films drawn in code: the Claude Film door opens on One Too Many; the AI Film door on the D-Word', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g, o1 = seg(t, T.drawn + 0.1, T.drawn + 0.6), o2 = seg(t, T.made + 0.1, T.made + 0.6);
          street(c, { strip: 1, open: { 0: o1, 4: o2 }, lit: [0, 4].filter((_, i) => (i ? o2 : o1) > 0), inside: { 0: (gg, d) => MK.drawImg(gg, MK.img.a_otm_cast, d.x, d.y, d.w, d.h, 'cover'), 4: (gg, d) => MK.drawImg(gg, MK.img.a_dw_058, d.x, d.y, d.w, d.h, 'cover') } });
          outOfDoor(g, G.doors[0], 'a_otm_cast', [110, 110, 760, 428], seg(t, T.drawn + 0.4, T.drawn + 1.1), 'ONE TOO MANY');
          outOfDoor(g, G.doors[4], 'a_dw_058', [1000, 110, 760, 428], seg(t, T.made + 0.4, T.made + 1.1), 'THE D-WORD');
        } },
      { at: T.prod, name: 'a production\'s folder, built the same way every time; the starter command', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          const n = 5 * seg(t, T.own - 0.1, T.same + 0.6);
          MKA.card(g, 90, 110, 760, 640, { title: 'ai-film/d-word/', titleMono: true, k: seg(t, T.prod, T.prod + 0.35) }, (gg, x, y, w) => {
            MKA.rows(gg, x, y + 18, w, [{ text: 'README.md', icon: 'file', mono: true }, { text: 'design/DECISIONS.md', icon: 'file', mono: true }, { text: 'tools/', icon: 'folder', mono: true },
              { text: 'audio/', icon: 'folder', mono: true }, { text: 'out/', icon: 'folder', mono: true, grey: true, sub: 'not in git' }], { rh: 96, px: 46, n });
          });
          MKA.code(g, 930, 120, 920, 420, { title: 'a new production', px: 36, typed: MKA.typed(t, T.prod + 0.5, 34), cursor: true, lines: [
            { text: '$ python3 .claude/skills/' }, { text: '    cines-engine/scripts/' }, { text: '    new_production.py \\' }, { text: '    <studio> <slug> "<Title>"', color: '#9FE0A8' }] });
          c.fig('hero', { x: 1420, y: 1060, s: 0.62, face: -1, pose: t > T.same ? 'point' : 'think', expr: 'happy', turn: 0.45, look: t > T.same ? [1, -0.1] : [-0.6, -0.8], blinks: [T.prod + 1.1] });
        } },
      { at: T.dec, name: 'the D-Word\'s DECISIONS file: every choice, one entry each; "Stan is the boss" lit', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.05, x: 760, y: 640 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#F3D3C8' });
          decisions(g, t, 110, 50, 1260, 900, seg(t, T.choice, T.choice + 0.4));
          c.fig('hero', { x: 1640, y: 1060, s: 0.72, face: -1, pose: t > T.choice ? 'point' : 'stand', expr: 'happy', turn: 0.5, look: [1, t > T.choice ? 0.25 : -0.2], blinks: [T.dec + 1.5] });
        } },
      { at: T.reason, name: 'with its reason: the author\'s words open under the entry; a later session starts from the file', in: { type: 'cut' }, push: { from: 1.02, to: 1.06, x: 960, y: 500 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#F3D3C8' });
          MKA.card(g, 90, 80, 1080, 640, { title: 'Stan is the boss (the author, 1 December).', color: '#B23A30', titlePx: 44, k: seg(t, T.reason - 0.1, T.reason + 0.25) }, (gg, x, y, w) => {
            MKA.text(gg, '"Yes, Stan is supposed to be the boss.', x + 40, y + 70, { px: 46, w: 800, color: '#2D3340' });
            MKA.text(gg, 'I mistakenly positioned Karen above him."', x + 40, y + 130, { px: 46, w: 800, color: '#2D3340' });
            MKA.rr(gg, x + 30, y + 210, w - 60, 110, 16); MKA.fs(gg, '#FFE3B8', 3.4); MKA.text(gg, 'Stan, Level 9-B Manager', x + 70, y + 266, { px: 56, w: 900, color: '#B23A30' });
            MKA.text(gg, '"But he has no life."', x + 40, y + 400, { px: 46, w: 800, color: '#6A7180' });
          });
          const k = seg(t, T.later - 0.1, T.later + 0.3);
          if (k > 0) { g.save(); g.globalAlpha *= k; g.translate(0, (1 - MKA.eo(k)) * 60); MKA.term(g, 1000, 560, 840, 380, { title: 'Claude Code · the next session', px: 36, typed: MKA.typed(t, T.later + 0.2, 40), lines: ['> read design/DECISIONS.md', 'Stan is the boss.', 'Karen keeps her office.'] }); g.restore(); }
        } },
      { at: T.branch, name: 'each production on its own branch: the-weight-of-heaven, twelve and d-word ride ccr-0244e8fe off main', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#DCEBE4' });
          const k = seg(t, T.branch + 0.2, T.ownBranch + 0.6);
          MKA.git(g, { lanes: [{ y: 780, x0: 80, x1: 1840, color: '#3A8594', name: 'main', px: 44 }],
            links: [{ x0: 260, y0: 780, x1: 520, y1: 440, k: seg(t, T.branch + 0.1, T.branch + 0.6), color: '#E89A3A' }] });
          MKA.git(g, { lanes: [{ y: 440, x0: 520, x1: 1840, color: '#E89A3A', name: 'ccr-0244e8fe-7z8rbw', px: 40, k }],
            commits: [{ x: 260, y: 780 }, { x: 720, y: 780 }, { x: 1180, y: 780 }, { x: 1640, y: 780 },
              ...[['the-weight-of-heaven', 760], ['twelve', 1210], ['d-word', 1600]].map(([nm, x], i) => ({ x, y: 440, color: '#FFE08A', big: true, k: seg(t, T.branch + 0.9 + i * 0.5, T.branch + 1.3 + i * 0.5), sub: nm, below: true, subPx: 48, subColor: '#8A4E12', label: '' }))] });
          c.fig('hero', { x: 1700, y: 1110, s: 0.5, face: -1, pose: 'stand', expr: 'happy', turn: 0.4, look: [1, -0.6], blinks: [T.branch + 1.3] });
        } },
      { at: T.when, name: 'finished films merge into main: Long Distance, Seven Days of No, Firstborn', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#DCEBE4' });
          const lanes = [{ y: 720, x0: 60, x1: 1860, color: '#3A8594', name: 'main', px: 44, nameDx: 1630 }];
          const links = [], commits = [{ x: 90, y: 720 }];
          MERGES.forEach((m, i) => {
            lanes.push({ y: 420, x0: m.mx - 330, x1: m.mx - 150, color: '#8C6BC2' }); links.push({ x0: m.mx - 450, y0: 720, x1: m.mx - 330, y1: 420, color: '#8C6BC2' });
            commits.push({ x: m.mx - 330, y: 420, color: '#E8DDF7' }, { x: m.mx - 200, y: 420, color: '#E8DDF7' });
            const k = seg(t, m.t() - 0.25, m.t() + 0.25); links.push({ x0: m.mx - 150, y0: 420, x1: m.mx, y1: 720, k, color: '#8C6BC2' });
            commits.push({ x: m.mx, y: 720, big: true, color: '#FFE08A', k: seg(t, m.t() + 0.1, m.t() + 0.45), label: m.hash, below: true, sub: m.film, subPx: 46, subMax: 520, px: 40 });
          });
          MKA.git(g, { lanes, links, commits });
        } },
      { at: T.then, name: 'after each merge, the skill commit that writes down what the film taught, into the book', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 1100, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#E6E0F2' });
          const t0s = [T.then + 0.4, T.writes - 0.2, T.taught - 0.3];
          SKILLS.forEach((r, i) => {
            const y = 150 + i * 280, k = seg(t, t0s[i], t0s[i] + 0.35), k2 = seg(t, t0s[i] + 0.5, t0s[i] + 0.85), k3 = seg(t, t0s[i] + 0.9, t0s[i] + 1.3);
            MKA.card(g, 70, y, 420, 190, { k, fill: '#FFFDF6' }, (gg, x, yy) => { MKA.text(gg, r.m, x + 32, yy + 58, { px: 42, mono: true, w: 700, color: '#6A7180' }); MKA.text(gg, r.mn, x + 32, yy + 128, { px: 48, w: 900, maxW: 360 }); });
            MKA.arrow(g, 505, y + 95, 600, y + 95, k2, { color: MKA.C.TEAL });
            MKA.card(g, 620, y, 760, 190, { k: k2, fill: '#FFF3E2' }, (gg, x, yy) => { MKA.text(gg, r.s, x + 32, yy + 58, { px: 42, mono: true, w: 700, color: '#B26A1E' }); MKA.text(gg, 'Skill: ' + r.sn, x + 32, yy + 128, { px: 46, w: 900, maxW: 700 }); });
            MKA.arrow(g, 1395, y + 95, 1520, lerp(y + 95, 540, 0.6), k3, { color: MKA.C.ORANGE });
          });
          const pages = SKILLS.reduce((a, _, i) => a + seg(t, t0s[i] + 1.2, t0s[i] + 1.5), 0);
          MKA.book(g, 1690, 560, 0.95 * (1 + 0.04 * Math.sin(Math.min(1, pages % 1) * Math.PI)), { pages: Math.round(pages * 2) });
        } },
      { at: T.skill, name: 'the handbook is a Claude Code skill: the book opens on its contents', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#CFE3E8' });
          MKA.book(g, 960, 560, 1.4, { open: seg(t, T.skill + 0.1, T.skill + 0.8), pages: 6,
            left: (gg, x, y, w, h) => {
              MKA.text(gg, 'SKILL.md', x + w / 2, y + 120, { px: 64, w: 900, align: 'center', color: MKA.C.TEAL_D });
              MKA.text(gg, '73 lines', x + w / 2, y + 190, { px: 40, w: 800, align: 'center', color: '#6A7180' });
              MKA.text(gg, '.claude/skills/', x + w / 2, y + 290, { px: 34, mono: true, align: 'center', color: '#2D3340' });
              MKA.text(gg, 'cines-engine/', x + w / 2, y + 336, { px: 34, mono: true, align: 'center', color: '#2D3340' });
            },
            right: (gg, x, y, w) => MKA.rows(gg, x + 6, y + 26, w - 10, [{ text: 'references/', icon: 'folder', mono: true }, { text: '  one per studio', px: 32 }, { text: '  sound.md · environment.md', px: 30, mono: true }, { text: '  research.md · external.md', px: 30, mono: true }, { text: 'scripts/', icon: 'folder', mono: true }, { text: 'assets/ai-film/', icon: 'folder', mono: true }], { rh: 56, px: 34, n: 6 * seg(t, T.skill + 0.8, T.loads - 0.2) }) });
        } },
      { at: T.loads, name: 'SKILL.md\'s description: for any video job, "even if \'skill\' or \'cines-engine\' is never said"', in: { type: 'cut' }, push: { from: 1.0, to: 1.05, x: 900, y: 600 },
        draw(c) {
          const t = c.t, g = c.g; c.set('plain', { color: '#CFE3E8' }); const lit = t > T.evenIf - 0.1;
          MKA.code(g, 90, 90, 1460, 900, { title: 'SKILL.md', px: 40, lines: [
            { text: '---', color: '#7E8796' }, { text: 'name: cines-engine', color: '#9FE0A8' },
            { text: 'description: Production handbook for the' }, { text: '  cines-engine studios — films, trailers and' }, { text: '  videos made with Claude. Use it for any' },
            { text: '  video job in this repo or for Osita Miles,', lit: t > T.loads + 1.3 && !lit }, { text: '  even if "skill" or "cines-engine" is never', lit, px: lit ? 46 : 40, color: lit ? '#FFE08A' : null, w: lit ? 800 : 600 },
            { text: '  said — an animated short made in code ...', lit, px: lit ? 46 : 40, color: lit ? '#FFE08A' : null, w: lit ? 800 : 600 }, { text: '---', color: '#7E8796' }] });
          MKA.book(g, 1730, 760, 0.62, { pages: 6 });
        } },
      { at: T.use, name: 'to use it, the author asks for a film in Claude Code', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 760, y: 420 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.term(g, 80, 150, 1380, 560, { title: 'Claude Code', px: 58, typed: MKA.typed(t, T.asks - 0.2, 36), cursor: true, lines: ['> We will be working on', '  D Word: Employee', '  of Eternity'] });
          MKA.book(g, 1660, 340, 0.7, { pages: 6 });
          const gl = seg(t, T.film, T.film + 0.4) * (1 - seg(t, T.film + 1.2, T.film + 1.8)); if (gl > 0) { g.save(); g.globalAlpha *= gl; g.beginPath(); g.arc(1660, 340, 210, 0, 7); g.fillStyle = 'rgba(255,224,138,0.45)'; g.fill(); g.restore(); MKA.book(g, 1660, 340, 0.7, { pages: 6 }); }
        } },
      { at: T.restates, name: 'Claude restates the brief, makes the folder, and asks the one thing it can\'t decide', in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c);
          MKA.term(g, 70, 70, 1100, 720, { title: 'Claude Code', px: 38, typed: 999 + MKA.typed(t, T.restates + 0.1, 46), lines: [
            '> We will be working on D Word:', '  Employee of Eternity', { text: 'The brief: THE D-WORD, an AI film.', color: '#E8ECF2' }, { text: 'TWELVE parked; The Weight of Heaven', color: '#E8ECF2' },
            { text: 'waits until after this film.', color: '#E8ECF2' }, { text: 'New folder: ai-film/d-word/', color: '#9FE0A8' }, { text: 'One question for you:', color: '#F2C37A' }] });
          const qk = seg(t, T.asksOnly - 0.1, T.asksOnly + 0.3);
          if (qk > 0) { g.save(); const s = 0.6 + 0.4 * MKA.eo(qk); g.globalAlpha *= Math.min(1, qk * 3); g.translate(1520, 520); g.scale(s, s); g.translate(-1520, -520);
            MKA.question(g, 1190, 300, 640, { q: 'The voices\' accent?', options: [{ text: 'American (provisional)' }, { text: 'Mixed' }], pick: t > T.decide ? 1 : null, tap: seg(t, T.decide, T.decide + 0.5) }); g.restore(); }
        } },
      { at: T.copy, name: 'Copy this: the book goes back on the shelf among the merged films', in: { type: 'wipe', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 960, y: 420 },
        draw(c) {
          const t = c.t, g = c.g; MKA.studio(c); MKA.shelf(g, 160, 560, 1600);
          THUMBS.forEach((im, i) => { const x = 210 + i * 300 + (i >= 2 ? 190 : 0), u = seg(t, T.copy + 0.1 + i * 0.12, T.copy + 0.5 + i * 0.12);
            g.save(); g.globalAlpha *= Math.min(1, u * 3); g.translate(0, (1 - MKA.eo(u)) * -40); MKA.rr(g, x - 8, 400, 266, 160, 6); MKA.fs(g, '#FFFFFF', 3.4); MK.drawImg(g, MK.img[im], x, 408, 250, 144, 'cover'); g.restore(); });
          const bu = seg(t, T.copy + 0.2, T.copy + 0.8); MKA.book(g, 870, 560 - 200 * 0.66 - 8 - (1 - MKA.eo(bu)) * 120, 0.66, { pages: 6 });
          c.fig('hero', { x: 1730, y: 1060, s: 0.55, face: -1, pose: t > T.accepted ? 'explain' : 'stand', expr: 'happy', turn: 0.45, look: [1, -0.5], blinks: [T.copy + 1.1] });
          MK.copyCard(c, 'Write down only finished, accepted work.', T.copy + 0.6, T.end);
        } },
    ],
  });
})();
