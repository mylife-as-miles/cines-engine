/* C18 · SKILLS, AGENTS AND REVIEWS ("The handbook has changed twenty times" to "what's still short.")
   The handbook's real history (git log of .claude/skills/cines-engine: 20 commits, 19 Nov to 1 Dec) scrolls while the book
   thickens. A team of agents (kit faces) round a table, each with its own job and its own files; the orchestrator (a Claude Code
   window) passes messages, saves the two real snapshot commits and runs the reviews. A fresh reviewer walks in with a blank card,
   sees a contact sheet with the sound off, scores the fixed rubric (Seven Days of No, first round: the real scores) and fills five
   slots for fixes. Two reviewers' cards: the lower one is circled. Seven Days of No's three rounds (7.2, 7.0, 7.4) under the 7.5
   bar; its thumbnail goes up on the shelf beside the gaps said plainly, and the director's chair takes the sign-off. A notebook of
   short notes (marks, no words); the screenplay with a line struck out. Copy this: two flat rounds, stop, a note to the chair. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C18'));
  const { seg, clamp, lerp } = FILM;
  MK.add({ d_thumb_sdon: 'out/media/d/d_thumb_seven-days-of-no.jpg', d_thumb_fb: 'out/media/d/d_thumb_firstborn.jpg', d_thumb_yc: 'out/media/d/d_thumb_youve-changed.jpg', d_thumb_told: 'out/media/d/d_thumb_i-told-one-person.jpg', d_dw_contact: 'out/media/d/d_dw_contact.jpg' });
  const T = {
    a: MKD.chapter('C18'), born: W('born'),
    big: W('Big jobs'), team: W('team of agents'), owning: W('owning its own'), files: W('files'),
    orch: W('One orchestrator'), passes: W('passes messages'), saves: W('saves snapshots'), runs: W('runs the reviews'),
    reviewers: W('Reviewers are fresh'), never: W('never seen'),
    they: W('They see the picture'), alone: W('alone first'), score: W('score a fixed'), five: W('fixes at most'),
    lower: W('The lower score'), counts: W('counts'),
    seven: W('Days of No'), failed: W('failed'), rounds: Wend('rounds'),
    shipped: W('It shipped'), gaps: W('gaps said plainly'), signed: W('signed it off'),
    between: W('Between sessions'), notes: W('short notes'), like: W('like'), screenplay: W('the screenplay is not law'), law: W('law'),
    copy: W('Copy this'), two: W('rounds stop improving'), tell: W('tell the author'), shortEnd: Wend("what's still short"),
    end: MKD.chapter('C19'),
  };
  T.stop = W('stop', { after: W('improving', { after: T.copy }) });   // the second "stop"
  const C = MKD.C, INK = C.INK, line = MKD.line;
  const BG = '#BFD9D6';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.62, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 3) }, o));
  // git log --format='%h %ad %s' --date=format:'%d %b' -- .claude/skills/cines-engine (all branches; the subjects shortened)
  const LOG = [
    ['678fd0e4', '1 Dec', 'Lyria lesson in the handbook'], ['4739ed3e', '1 Dec', '2D cel-animation prompt language'],
    ['44ad09fb', '1 Dec', "What You've Changed and I Told One Person taught"], ['d44ff144', '29 Nov', 'How MAGI-2 is used here'],
    ['ad7c474c', '29 Nov', 'Oren v11: MAGI-2 on Higgsfield'], ['f1449592', '29 Nov', 'Composition: a skill reference'],
    ['ff28a26c', '29 Nov', 'What Firstborn taught'], ['cf8ede1a', '29 Nov', 'What Seven Days of No taught'],
    ['89b94b8d', '27 Nov', 'What Long Distance taught'], ['372d4eaa', '25 Nov', 'Oren: movie-standard subtitles'],
    ['c1c0225f', '25 Nov', "Oren v8: on-screen words in code"], ['6cc542be', '25 Nov', 'Oren v7: paint-outs, face QA'],
    ['7c0813e3', '25 Nov', 'Oren v7: the mistakes pass'], ['844ce0f5', '25 Nov', 'Editing reference for the skill'],
    ['01318663', '25 Nov', 'Colour reference for the skill'], ['d941c2ea', '24 Nov', 'Film-scoring craft and Foley'],
    ['b3ec2da3', '24 Nov', 'Sound bibles'], ['32eb9148', '19 Nov', 'AI Film lessons in progress'],
    ['b2f384dc', '19 Nov', 'One branch per production'], ['ddc72309', '19 Nov', 'Six studios and the cines-engine skill'],
  ];
  // the team: Seven Days of No's agents (its README): characters, sets, engine, sound, packaging, thumbnails (the film's one cast, MK.agentFaces)
  const TEAM = MK.agentFaces.map(a => [a.who, a.role]);
  const SEATS = [[330, 600], [640, 430], [1280, 430], [1590, 600], [1450, 860], [470, 860]];
  const teamTable = (c, o) => {
    const g = c.g, t = c.t;
    g.beginPath(); g.ellipse(960 + 10, 700 + 14, 470, 170, 0, 0, 7); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    g.beginPath(); g.ellipse(960, 700, 470, 170, 0, 0, 7); MKD.fs(g, C.WOOD, 4.6);
    g.beginPath(); g.ellipse(960, 692, 440, 150, 0, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.25)'; g.stroke();
    // the team note, pinned to the table
    g.save(); g.translate(960, 690); g.rotate(-0.04); MKD.card(g, -170, -110, 340, 220, { title: 'TEAM NOTE', band: C.ORANGE, bandH: 64, titlePx: 36, titleAlign: 'center' });
    for (let i = 0; i < 3; i++) line(g, -130, -10 + i * 36, 130 - (i === 2 ? 70 : 0), -10 + i * 36, 6, 'rgba(28,28,28,0.5)');
    g.beginPath(); g.arc(0, -118, 14, 0, 7); MKD.fs(g, C.RED, 3.4); g.restore();
    TEAM.forEach(([who, role], i) => {
      const [x, y] = SEATS[i], tin = (o.t0 || -1e9) + i * 0.16; if (t < tin) return;
      const k = seg(t, tin, tin + 0.35, 'outCubic');
      g.save(); g.globalAlpha *= k; g.translate(0, (1 - k) * 40);
      if (o.files && t > o.files + i * 0.1) { const fx = x + (x < 960 ? 120 : -120), fy = y + 70; MKD.rr(g, fx - 46, fy - 30, 92, 70, 8); MKD.fs(g, '#F6D58E', 3.4); MKD.rr(g, fx - 46, fy - 42, 40, 16, 5); MKD.fs(g, '#F6D58E', 3); }
      const look = o.lookAt ? [(o.lookAt[0] - x) / 600, (o.lookAt[1] - y) / 600] : [(960 - x) / 600, (690 - y) / 400];
      MK.agent(c, who, x, y, 92, role, { px: 44, look, expr: o.expr || 'neutral' });
      g.restore();
    });
  };

  FILM.seq({
    id: 'C18', title: 'Skills, agents and reviews', chapter: 'Skills, agents and reviews', from: T.a, bg: BG,
    sound(S) {
      S.cue('page_flip', T.born, { x: 1500 });
      S.cue('send', T.passes + 0.2, { x: 960 });
      S.cue('camera_shutter', T.saves + 0.15, { x: 960 });
      S.cue('footsteps', T.reviewers + 0.1, { x: 1500, n: 3 });
      S.cue('wrong', T.failed + 0.3, { x: 960 });
      S.cue('stamp_yes', T.signed + 0.1, { x: 1500 });
      S.cue('whoosh', T.tell + 0.1, { x: 1300 });
    },
    shots: [
      // ---------------------------------------------------------------- the handbook's history
      { at: T.a, name: 'the handbook\'s history: git log of the skill (20 commits, 19 Nov to 1 Dec) scrolls; the book thickens', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 700, y: 640 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const t0 = T.a + 1.7, per = Math.max(0.08, (T.born + 0.2 - (t0 + 0.9)) / LOG.length), shown = clamp(Math.floor((t - (t0 + 0.9)) / per) + 1, 0, LOG.length);
          MKD.slideIn(g, t, t0 - 0.3, 0, 60, () => MKD.term(g, 70, 300, 1240, 720, { t, px: 34, rows: [{ cmd: 'git log --oneline -- .claude/skills/cines-engine', at: t0, cps: 52 }].concat(LOG.slice(0, shown).map(([h, d, s], i) => ({ text: h + '  ' + d.padEnd(7) + s, color: i === LOG.length - 1 ? C.GOLD : '#E8ECF2', lit: i === LOG.length - 1 && shown === LOG.length }))) }));
          // the book (the film's one handbook), thicker with each commit: from nothing to its thickness at the end of chapter 4
          const pg = 9 * shown / LOG.length, bump = shown > 0 && shown < LOG.length ? Math.sin(clamp(((t - (t0 + 0.9)) / per) % 1, 0, 1) * Math.PI) * 0.03 : 0;
          MK.book(g, 1640, 960, 0.8 * (1 + bump), { base: true, pages: pg });
          if (shown > 0) MKD.text(g, String(shown), 1640, 450, { px: 140, weight: 900, align: 'center', color: '#FFFFFF', outline: 16 });
          if (shown > 0) MKD.text(g, shown === 1 ? 'change' : 'changes', 1640, 550, { px: 52, weight: 900, align: 'center' });
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.8, 'Skills, agents and reviews', { x: 960, y: 170, scale: 0.5 });
        } },
      // ---------------------------------------------------------------- the team
      { at: T.big, name: 'a team of agents round a table, each with its job and its own files; the team note pinned', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04 },
        draw(c) {
          const g = c.g, t = c.t; c.camera({ x: 960, y: 660, zoom: 1.12 }); MKD.bg(c, '#F6D7B0');
          teamTable(c, { t0: T.big + 0.1, files: T.owning });
        } },
      { at: T.orch, name: 'the orchestrator (a Claude Code window) passes messages, saves the snapshots, runs the reviews', in: 'cut', push: { from: 1.0, to: 1.03 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          g.save(); g.translate(960, 600); g.scale(0.78, 0.78); g.translate(-960, -600); teamTable(c, { lookAt: [960, 180] }); g.restore();
          MKD.term(g, 560, 40, 800, 300, { t, title: 'Claude Code · orchestrator', px: 34, rows: [
            { text: '9d9d2ea9 Seven days of no: work', at: T.saves + 0.1, color: C.GOLD }, { text: '  in progress from the team', at: T.saves + 0.1, color: C.GOLD },
            { text: '233c8497 Firstborn: work in progress', at: T.saves + 0.55, color: C.GOLD }, { text: '  from the engine and sound agents', at: T.saves + 0.55, color: C.GOLD } ] });
          // messages: envelopes between the window and the agents
          if (t > T.passes - 0.1 && t < T.saves + 0.4) for (let i = 0; i < 6; i++) {
            const u = ((t - T.passes + i * 0.27) % 1.1) / 1.1; if (u < 0 || (t - T.passes + i * 0.27) < 0) continue;
            const [sx, sy] = SEATS[i], ax = 960 + (sx - 960) * 0.78, ay = 600 + (sy - 600) * 0.78, out = i % 2 === 0;
            const x = out ? lerp(960, ax, u) : lerp(ax, 960, u), y = out ? lerp(330, ay - 60, u) : lerp(ay - 60, 330, u);
            g.save(); g.translate(x, y); g.rotate(0.1 * Math.sin(u * 6)); MKD.rr(g, -36, -24, 72, 48, 6); MKD.fs(g, '#FFFFFF', 3.4); g.beginPath(); g.moveTo(-36, -24); g.lineTo(0, 4); g.lineTo(36, -24); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); g.restore();
          }
          // the reviews: a clipboard lands by the window
          MKD.slideIn(g, t, T.runs + 0.1, 0, -60, () => { MKD.rr(g, 1430, 90, 180, 240, 14); MKD.fs(g, '#C9A26B', 4.6); MKD.rr(g, 1450, 120, 140, 196, 6); MKD.fs(g, '#FFFFFF', 3); MKD.rr(g, 1485, 78, 70, 30, 8); MKD.fs(g, '#8E949E', 3.4); for (let i = 0; i < 4; i++) { MKD.tick(g, 1478, 152 + i * 42, 12); line(g, 1500, 152 + i * 42, 1570, 152 + i * 42, 5, 'rgba(28,28,28,0.5)'); } });
        } },
      // ---------------------------------------------------------------- a fresh reviewer
      { at: T.reviewers, name: 'a fresh reviewer walks in with a blank card; you wave them in', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 1100, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const wk = FILM.walk(t, T.reviewers + 0.05, T.never + 0.3, 2150, 1280, { s: 0.7 });
          const R = c.fig('heroine', { x: wk.x, y: 1010, s: 0.7, face: wk.moving ? -1 : -1, pose: wk.moving ? 'walk' : 'hold_card', walk: wk.walk, expr: 'neutral', look: wk.moving ? [1, 0] : [0.4, 0.1], turn: wk.moving ? 0 : 0.3 });
          if (!wk.moving) { const hx = wk.x - 30, hy = 1010 - 0.7 * 470; g.save(); g.translate(hx, hy); g.rotate(-0.04); MKD.rr(g, -110, -140, 220, 160, 12); MKD.fs(g, '#FFFFFF', 4.6); g.restore(); }
          else { g.save(); g.translate(wk.x - 60, 1010 - 0.7 * 430); MKD.rr(g, -90, -60, 180, 120, 10); MKD.fs(g, '#FFFFFF', 4.6); g.restore(); }
          hero(c, { x: 520, y: 1010, s: 0.7, pose: t > T.reviewers + 0.6 && t < T.never ? 'wave' : 'stand', phase: t * 1.6, look: [1, 0], turn: 0.5, expr: 'happy', blinks: [T.never + 0.4] });
          // the work, under a cloth: they have never seen it
          MKD.card(g, 760, 260, 380, 300, { fill: '#2E323A' }); g.beginPath(); g.moveTo(740, 270); g.quadraticCurveTo(950, 210, 1160, 270); g.lineTo(1180, 600); g.quadraticCurveTo(950, 640, 720, 600); g.closePath(); MKD.fs(g, '#C9B8E0', 4.6);
          MKD.slideIn(g, t, T.never, 0, 30, () => MKD.text(g, '?', 950, 440, { px: 150, weight: 900, color: '#FFFFFF', align: 'center', outline: 16 }));
        } },
      // ---------------------------------------------------------------- picture alone, the fixed list, five fixes
      { at: T.they, name: 'the picture alone first (a contact sheet, sound off), the fixed rubric (Seven Days of No, round one), five slots for fixes', in: 'cut', push: { from: 1.0, to: 1.03, x: 800, y: 520 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the picture alone: a contact sheet, no sound
          const ck = seg(t, T.score - 0.2, T.score + 0.3, 'inOutCubic');
          g.save(); g.translate(lerp(0, -40, ck), 0); MKD.card(g, 80, 120, 980, 560, { r: 12 }); MK.drawImg(g, MK.img.d_dw_contact, 100, 140, 940, 520, 'cover'); g.restore();
          MKD.slideIn(g, t, T.alone, 0, 30, () => { g.beginPath(); g.arc(960, 650, 70, 0, 7); MKD.fs(g, '#FFFFFF', 4.6); MKD.speaker(g, 948, 650, 0.6, { waves: 0 }); MKD.cross(g, 990, 650, 22); });
          // the fixed rubric (claude-youtube/seven-days-of-no/design/REVIEW_preview2.md, the first review: mean 7.2)
          const RUB = [['Hook', 6], ['Clarity', 8], ['Staging', 7], ['Acting', 7], ['Motion', 7], ['Look fidelity', 9], ['Text legibility', 8], ['Sound', 7], ['Ending', 6]];
          MKD.slideIn(g, t, T.score - 0.1, 120, 0, () => {
            MKD.card(g, 1110, 40, 720, 1000, { title: 'the fixed list', band: C.TEAL, bandH: 84, titlePx: 46 });
            RUB.forEach(([n, v], i) => { const ry = 170 + i * 82, on = t > T.score + 0.15 + i * 0.09;
              MKD.text(g, n, 1150, ry, { px: 46, weight: 800 }); if (on) MKD.text(g, String(v), 1790, ry, { px: 52, weight: 900, align: 'right', color: v < 7 ? C.RED : INK }); });
            line(g, 1140, 900, 1800, 900, 3.4);
            MKD.text(g, 'pass: 7.5 · none under 6', 1150, 960, { px: 44, weight: 900, color: C.TEAL_D, maxW: 650 });
          });
          // five fixes at most: five numbered slots, filling with marks
          MKD.slideIn(g, t, T.five - 0.15, 0, 120, () => {
            MKD.card(g, 120, 720, 900, 300, { title: 'fixes · five at most', band: C.ORANGE, bandH: 76, titlePx: 42 });
            for (let i = 0; i < 5; i++) { const x = 170 + i * 168; g.beginPath(); g.arc(x, 880, 30, 0, 7); MKD.fs(g, C.CREAM, 3.4); MKD.text(g, String(i + 1), x, 882, { px: 40, weight: 900, align: 'center' });
              const k = seg(t, T.five + 0.1 + i * 0.18, T.five + 0.4 + i * 0.18); if (k > 0) line(g, x - 40, 950, x - 40 + 110 * k, 950, 7, 'rgba(28,28,28,0.6)'); }
          });
        } },
      // ---------------------------------------------------------------- the lower score counts
      { at: T.lower, name: 'two reviewers hold up their cards; the lower one is circled', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 960, y: 480 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the rule, not a recorded pair of scores: the bars carry no numbers
          const R = [['heroine', 560, 0.82], ['fb_uncle2', 1360, 0.5]]; let low = null;
          R.forEach(([who, x, v], i) => {
            const up = t > T.lower + 0.1 + i * 0.25 ? seg(t, T.lower + 0.1 + i * 0.25, T.lower + 0.4 + i * 0.25, 'outBack') : 0;
            const F = c.fig(who, { x, y: 1030, s: 0.62, face: i ? -1 : 1, pose: up > 0 ? 'arms_up' : 'stand', look: [0.1, -0.6], turn: 0.2, expr: i ? 'neutral' : 'happy' });
            if (up <= 0) return; const hd = ART.head(who, F), cx = hd.x, cy = hd.y - hd.r - 140 + (1 - up) * 60;
            MKD.card(g, cx - 150, cy - 140, 300, 280, { r: 16 }); const bh = 220 * v; MKD.rr(g, cx - 55, cy + 110 - bh, 110, bh, 10); MKD.fs(g, i ? C.ORANGE : C.GREEN, 3.4);
            if (i === 1) low = [cx, cy];
          });
          const k = seg(t, T.counts - 0.1, T.counts + 0.35);
          if (k > 0 && low) { const [cx, cy] = low; g.beginPath(); for (let j = 0; j <= 60 * k; j++) { const a = -1.2 + j / 60 * Math.PI * 2.15, r = 190 + 8 * Math.sin(j * 0.4); g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.92); } g.lineWidth = 14; g.strokeStyle = C.RED; g.lineCap = 'round'; g.stroke(); }
        } },
      // ---------------------------------------------------------------- Seven Days of No: three rounds under the bar
      { at: T.seven, name: 'Seven Days of No: its thumbnail; three rounds, 7.2, 7.0, 7.4, under the 7.5 bar', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.04, x: 1200, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          MK.screen(g, 'd_thumb_sdon', 90, 150, 640, 360, { bezel: 'frame' });
          MK.nameChip(g, 'Seven Days of No', 410, 600, { px: 48, color: C.TEAL });   // a film's name: upper case
          // the chart: 6 to 8, the bar at 7.5
          const X0 = 860, Y0 = 940, Hs = 700, yv = v => Y0 - (v - 6) / 2 * Hs;
          line(g, X0, Y0, 1840, Y0, 4.6); line(g, X0, Y0, X0, yv(8.1), 4.6);
          [6, 7, 8].forEach(v => MKD.text(g, String(v), X0 - 20, yv(v), { px: 44, weight: 800, align: 'right', color: '#6A7180' }));
          g.setLineDash([22, 14]); line(g, X0, yv(7.5), 1840, yv(7.5), 7, C.GREEN); g.setLineDash([]);
          MKD.text(g, 'pass 7.5', X0 + 20, yv(7.5) - 40, { px: 46, weight: 900, color: C.GREEN });
          [7.2, 7.0, 7.4].forEach((v, i) => {
            const x = 960 + i * 290, k = seg(t, T.seven + 0.6 + i * 0.55, T.seven + 1.1 + i * 0.55, 'outCubic'); if (k <= 0) return;
            const top = lerp(Y0, yv(v), k); MKD.rr(g, x, top, 190, Y0 - top, 10); MKD.fs(g, '#E9A496', 4.6);
            MKD.text(g, v.toFixed(1), x + 95, top - 44, { px: 56, weight: 900, align: 'center' });
            MKD.text(g, 'round ' + (i + 1), x + 95, Y0 + 50, { px: 40, weight: 800, align: 'center', color: '#4A4F59' });
            if (t > T.failed + i * 0.2) MKD.cross(g, x + 95, top + 70, 30);
          });
        } },
      // ---------------------------------------------------------------- shipped, gaps said plainly, signed off
      { at: T.shipped, name: 'its thumbnail goes up on the shelf, beside the gaps said plainly; the director\'s chair takes the sign-off', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 900, y: 500 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the shelf of finished explainers
          MK.shelf(g, 90, 420, 1080);
          const up = seg(t, T.shipped + 0.1, T.shipped + 0.8, 'outBack');
          MK.screen(g, 'd_thumb_sdon', 130, 420 - 210 - 20 + (1 - up) * 500, 360, 202, { bezel: 'frame' });
          [['d_thumb_fb', 520], ['d_thumb_yc', 870]].forEach(([n, x]) => { g.save(); g.globalAlpha *= 0.5; MK.screen(g, n, x, 190, 300, 169, { bezel: 'frame' }); g.restore(); });
          // what was still short, said plainly (the third review's fixes, REVIEW_preview2.md)
          MKD.slideIn(g, t, T.gaps - 0.1, 0, 60, () => MK.doc(g, 110, 520, 1020, 500, { title: 'still short', titleColor: C.ORANGE, rows: ['day cards too brief', 'two frozen holds', 'phone screens too small', 'a busy end screen'], rowH: 84 }));
          // the author's chair: the sign-off
          MK.chair(g, 1440, 1012, 1.0, { tick: seg(t, T.signed + 0.1, T.signed + 0.42) });   // the author's sign-off lands on their chair
          hero(c, { x: 1750, y: 1030, s: 0.56, face: -1, pose: t > T.signed + 0.3 ? 'clap' : 'stand', t, look: [1, 0.2], turn: 0.3, expr: t > T.signed ? 'happy' : 'neutral' });
        } },
      // ---------------------------------------------------------------- notes between sessions; the screenplay is not law
      { at: T.between, name: 'short notes in a notebook (marks only); the screenplay with a line struck out', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.05, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          // the desk top
          g.fillStyle = C.WOOD; g.fillRect(-50, 640, 2020, 500); line(g, -50, 640, 1970, 640, 4.6); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(-50, 650, 2020, 8);
          MKD.notebook(g, 560, 700, 1.2, { k: seg(t, T.notes - 0.2, T.like + 0.3), t });
          // the screenplay, one line struck out
          const sk = seg(t, T.like - 0.3, T.like + 0.2, 'outCubic');
          if (sk > 0) { g.save(); g.translate(lerp(1900, 1310, sk), 520); g.rotate(0.05);
            MKD.card(g, -260, -380, 520, 700, { r: 6 }); MKD.text(g, 'SCREENPLAY', 0, -320, { px: 48, weight: 900, align: 'center' });
            for (let i = 0; i < 9; i++) { const ly = -230 + i * 56, w = 360 - ((i * 53) % 140); line(g, -200 + (i % 3 === 1 ? 60 : 0), ly, -200 + w, ly, 8, 'rgba(28,28,28,0.45)'); }
            const st = seg(t, T.screenplay + 0.3, T.law + 0.3); if (st > 0) line(g, -220, -230 + 4 * 56, -220 + 460 * st, -230 + 4 * 56, 12, C.RED);
            g.restore(); }
        } },
      // ---------------------------------------------------------------- copy this
      { at: T.copy, name: 'Copy this: two flat rounds on a chart; stop; a note card goes to the director\'s chair', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 400 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          // the chart: rounds along, the score up; two rounds that stop improving
          const X0 = 160, Y0 = 680, X = i => X0 + 120 + i * 260, Y = v => Y0 - v * 480;
          MKD.card(g, 90, 80, 1150, 680, {});
          line(g, X0, Y0, 1180, Y0, 4.6); line(g, X0, Y0, X0, 130, 4.6);
          g.setLineDash([22, 14]); line(g, X0, Y(0.85), 1180, Y(0.85), 6, C.GREEN); g.setLineDash([]);
          const P = [0.42, 0.66, 0.7, 0.7];
          const k = seg(t, T.copy + 0.2, T.two + 1.1);
          g.beginPath(); P.forEach((v, i) => { const u = clamp(k * 3 - i + 1, 0, 1); if (i === 0) g.moveTo(X(0), Y(v)); else if (u > 0) g.lineTo(lerp(X(i - 1), X(i), u), lerp(Y(P[i - 1]), Y(v), u)); }); g.lineWidth = 10; g.strokeStyle = C.TEAL_D; g.lineJoin = 'round'; g.stroke();
          P.forEach((v, i) => { if (k * 3 - i + 1 > 0.95 || i === 0) { g.beginPath(); g.arc(X(i), Y(v), 18, 0, 7); MKD.fs(g, i >= 2 ? C.ORANGE : C.TEAL, 4); MKD.text(g, 'round ' + (i + 1), X(i), Y0 + 44, { px: 38, weight: 800, align: 'center', color: '#4A4F59' }); } });
          if (t > T.two + 0.8) { MKD.rr(g, X(2) - 50, Y(0.7) - 60, X(3) - X(2) + 100, 120, 30); g.lineWidth = 7; g.strokeStyle = C.RED; g.stroke(); }
          // stop
          MKD.popAt(g, t, T.stop, 1100, 180, () => { g.save(); g.translate(1100, 180); g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(Math.cos(a) * 110, Math.sin(a) * 110); } g.closePath(); MKD.fs(g, C.RED, 5); MKD.text(g, 'STOP', 0, 4, { px: 54, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore(); });
          // the note to the author's chair
          const ch = MK.chair(g, 1600, 760, 0.9, {});
          const nk = seg(t, T.tell, T.tell + 0.8, 'inOutCubic');
          if (nk > 0) MKD.note(g, lerp(1120, ch.seat[0], nk), lerp(420, ch.seat[1] - 40, nk) - Math.sin(nk * Math.PI) * 140, 0.8, { rot: lerp(-0.4, 0.05, nk) });
          const toChair = t > T.tell - 0.2;
          hero(c, { x: 1360, y: 790, s: 0.44, face: toChair ? 1 : -1, pose: t > T.stop && t < T.tell ? 'no' : toChair ? 'point' : 'stand', look: toChair ? [1, 0.3] : [1, -0.2], turn: 0.35, expr: t > T.stop - 0.1 && t < T.tell ? 'firm' : 'neutral', blinks: [T.copy + 1.0, T.two + 0.9] });
          MK.copyCard(c, "Two flat rounds? Stop. Say what's short.", T.copy, T.end - 0.05);
        } },
    ],
  });
})();
