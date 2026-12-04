/* C18 · SKILLS, AGENTS AND REVIEWS ("The handbook has changed twenty times" to "what's still short.")
   The handbook's real history (the 20 commits that touched .claude/skills/cines-engine, 19 Nov to 1 Dec, on every branch) scrolls
   while the book thickens: the count lands on 20 by "times" and the first commit lights on "born". A team of agents (the film's
   one cast) round a table, each with its own job and its own files; the orchestrator (a Claude Code window docked top left)
   passes messages, saves the two real snapshot commits and runs the reviews. A fresh reviewer (one of MK.REVIEWERS, not the
   hero's teal) walks in with a blank card at chest height, sees a contact sheet of Seven Days of No with the sound off, scores
   the fixed rubric (that film's first round: the real scores) and fills five slots for fixes. Two reviewers' cards on one ruler,
   the 7.5 pass line across both: the lower one counts. Seven Days of No's three rounds (7.2, 7.0, 7.4) under the 7.5 bar; its
   thumbnail goes up on the shelf beside the gaps said plainly, and the director's chair takes the sign-off. A notebook of short
   notes (marks, no words), then the screenplay with a line struck out. Copy this: two flat rounds, stop, a note to the chair.
   Round 2: layouts inside x 120..1800, y 90..1000 after pushes of 1.02; no `git log` line (it would not print these rows on
   this branch: the window is titled instead). */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(MKD.chapter('C18'));
  const { seg, clamp, lerp } = FILM;
  MK.add({ d_thumb_sdon: 'out/media/d/d_thumb_seven-days-of-no.jpg', d_thumb_fb: 'out/media/d/d_thumb_firstborn.jpg', d_thumb_yc: 'out/media/d/d_thumb_youve-changed.jpg', d_thumb_told: 'out/media/d/d_thumb_i-told-one-person.jpg', d_sdon_contact: 'out/media/d/d_sdon_contact.jpg' });
  const T = {
    a: MKD.chapter('C18'), twenty: W('twenty'), times: W('times', { after: W('twenty') }), born: W('born'),
    big: W('Big jobs'), team: W('team of agents'), owning: W('owning its own'), files: W('files'),
    orch: W('One orchestrator'), passes: W('passes messages'), saves: W('saves snapshots'), runs: W('runs the reviews'),
    reviewers: W('Reviewers are fresh'), never: W('never seen'),
    they: W('They see the picture'), alone: W('alone first'), score: W('score a fixed'), five: W('fixes at most'),
    lower: W('The lower score'), counts: W('counts'),
    seven: W('Seven Days'), failed: W('failed'), rounds: Wend('rounds'),
    shipped: W('It shipped'), gaps: W('gaps said plainly'), signed: W('signed it off'),
    between: W('Between sessions'), notes: W('short notes'), like: W('like'), screenplay: W('the screenplay is not law'), law: W('law'),
    copy: W('Copy this'), two: W('rounds stop improving'), tell: W('tell the author'), shortEnd: Wend("what's still short"),
    end: MKD.chapter('C19'),
  };
  T.stop = W('stop', { after: W('improving', { after: T.copy }) });   // the second "stop"
  const C = MKD.C, INK = C.INK, line = MKD.line, GREY = '#6A7180';
  const BG = '#BFD9D6';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.62, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 3) }, o));
  const [REV1, REV2] = MK.REVIEWERS;   // the film's one cast of reviewers (no teal hoodie: that is the hero, "you")
  // git log --all --format='%h %ad %s' --date=format:'%d %b' -- .claude/skills/cines-engine (the subjects shortened)
  const LOG = [
    ['678fd0e4', '1 Dec', 'Lyria lesson in the handbook'], ['4739ed3e', '1 Dec', '2D cel-animation prompt language'],
    ['44ad09fb', '1 Dec', "You've Changed and I Told One Person"], ['d44ff144', '29 Nov', 'How MAGI-2 is used here'],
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
  // the table at its full size, with the band above it free for the orchestrator's window
  const SEATS = [[330, 620], [640, 470], [1280, 470], [1590, 620], [1300, 840], [620, 840]];
  const teamTable = (c, o) => {
    const g = c.g, t = c.t;
    g.beginPath(); g.ellipse(960 + 10, 724, 470, 165, 0, 0, 7); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    g.beginPath(); g.ellipse(960, 710, 470, 165, 0, 0, 7); MKD.fs(g, C.WOOD, 4.6);
    g.beginPath(); g.ellipse(960, 702, 440, 146, 0, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.25)'; g.stroke();
    // the team note, pinned to the table
    g.save(); g.translate(960, 700); g.rotate(-0.04); MKD.card(g, -170, -100, 340, 210, { title: 'TEAM NOTE', band: C.ORANGE, bandH: 66, titlePx: 44, titleAlign: 'center' });
    for (let i = 0; i < 3; i++) line(g, -130, 0 + i * 34, 130 - (i === 2 ? 70 : 0), 0 + i * 34, 6, 'rgba(28,28,28,0.5)');
    g.beginPath(); g.arc(0, -108, 14, 0, 7); MKD.fs(g, C.RED, 3.4); g.restore();
    TEAM.forEach(([who, role], i) => {
      const [x, y] = SEATS[i], tin = (o.t0 || -1e9) + i * 0.16; if (t < tin) return;
      const k = seg(t, tin, tin + 0.35, 'outCubic');
      g.save(); g.globalAlpha *= k; g.translate(0, (1 - k) * 40);
      if (o.files && t > o.files + i * 0.1) { const fx = x + (x < 960 ? 120 : -120), fy = y + 50; MKD.rr(g, fx - 46, fy - 30, 92, 70, 8); MKD.fs(g, '#F6D58E', 3.4); MKD.rr(g, fx - 46, fy - 42, 40, 16, 5); MKD.fs(g, '#F6D58E', 3); }
      const look = o.lookAt ? [(o.lookAt[0] - x) / 600, (o.lookAt[1] - y) / 600] : [(960 - x) / 600, (700 - y) / 400];
      MK.agent(c, who, x, y, 92, role, { px: 44, look, expr: o.expr || 'neutral' });
      g.restore();
    });
  };
  // a reviewer's card: a ten-step ruler with a level on it (no numbers: the rule, not a recorded pair), the pass line at 7.5
  const scoreCard = (g, x, y, v, col, o) => {
    o = o || {}; const w = 260, h = 330; g.save(); g.translate(x, y); g.rotate(o.rot || 0);
    MKD.card(g, -w / 2, -h / 2, w, h, { r: 16 });
    const y0 = h / 2 - 30, y1 = -h / 2 + 30, Y = u => lerp(y0, y1, u);
    for (let i = 0; i <= 10; i++) line(g, -w / 2 + 26, Y(i / 10), -w / 2 + (i % 5 === 0 ? 70 : 54), Y(i / 10), i % 5 === 0 ? 5 : 3.4, '#4A4F59');
    line(g, -w / 2 + 26, Y(0), -w / 2 + 26, Y(1), 4.6, '#4A4F59');
    const top = Y(v * (o.k == null ? 1 : o.k)); MKD.rr(g, -20, top, 110, y0 - top, 10); MKD.fs(g, col, 3.4);
    if (o.veil > 0) { g.globalAlpha *= o.veil; MKD.rr(g, -w / 2, -h / 2, w, h, 16); g.fillStyle = o.veilColor || '#BFD9D6'; g.fill(); }
    g.restore();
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
      { at: T.a, name: 'the handbook\'s history: its 20 changes (19 Nov to 1 Dec) scroll, the count lands on 20 by "times", the first lights on "born"; the book thickens', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 900, y: 640 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const t0 = T.a + 0.35, per = (T.times - t0) / LOG.length, shown = clamp(Math.floor((t - t0) / per) + 1, 0, LOG.length), lit = t > T.born - 0.05;
          MKD.slideIn(g, t, T.a, 0, 60, () => MKD.term(g, 120, 300, 1320, 690, { t, title: "the handbook's changes", px: 36, rows: LOG.slice(0, shown).map(([h, d, s], i) => ({ text: h + ' ' + d.padEnd(7) + s, color: i === LOG.length - 1 ? C.GOLD : '#E8ECF2', lit: i === LOG.length - 1 && lit })) }), 0.35);
          // the book (the film's one handbook), thicker with each commit: from nothing to its thickness at the end of chapter 4
          const pg = 9 * shown / LOG.length, bump = shown > 0 && shown < LOG.length ? Math.sin(clamp(((t - t0) / per) % 1, 0, 1) * Math.PI) * 0.03 : 0;
          MK.book(g, 1640, 960, 0.8 * (1 + bump), { base: true, pages: pg });
          const settle = shown === LOG.length ? FILM.pop(t, T.times, 0.35) : null;
          if (shown > 0) { g.save(); if (settle && settle.on) { g.translate(1640, 470); g.scale(settle.sx, settle.sy); g.translate(-1640, -470); }
            MKD.text(g, String(shown), 1640, 470, { px: 150, weight: 900, align: 'center', color: shown === LOG.length ? C.GOLD : '#FFFFFF', outline: 16 }); g.restore();
            MKD.text(g, shown === 1 ? 'change' : 'changes', 1640, 575, { px: 56, weight: 900, align: 'center' }); }
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.8, 'Skills, agents and reviews', { x: 960, y: 170, scale: 0.5 });
        } },
      // ---------------------------------------------------------------- the team
      { at: T.big, name: 'a team of agents round a table, each with its job and its own files; the team note pinned', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          teamTable(c, { t0: T.big + 0.1, files: T.owning });
        } },
      { at: T.orch, name: 'the orchestrator (a Claude Code window docked top left) passes messages, saves the snapshots, runs the reviews', in: 'cut', push: { from: 1.02, to: 1.03, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          teamTable(c, { files: -1e9, lookAt: [560, 220] });
          MKD.slideIn(g, t, T.orch, -80, 0, () => MKD.term(g, 120, 90, 1200, 260, { t, title: 'Claude Code · orchestrator', px: 36, rows: [
            { text: '9d9d2ea9 Seven days of no: work in progress', at: T.saves + 0.1, color: C.GOLD, lit: t > T.saves + 0.1 },
            { text: '233c8497 Firstborn: work in progress', at: T.saves + 0.55, color: C.GOLD, lit: t > T.saves + 0.55 } ] }), 0.35);
          // messages: envelopes between the window and the agents
          if (t > T.passes - 0.1 && t < T.saves + 0.4) for (let i = 0; i < 6; i++) {
            const u = ((t - T.passes + i * 0.27) % 1.1) / 1.1; if (u < 0 || (t - T.passes + i * 0.27) < 0) continue;
            const [ax, ay] = SEATS[i], out = i % 2 === 0, wx = 610, wy = 360;
            const x = out ? lerp(wx, ax, u) : lerp(ax, wx, u), y = out ? lerp(wy, ay - 60, u) : lerp(ay - 60, wy, u);
            g.save(); g.translate(x, y); g.rotate(0.1 * Math.sin(u * 6)); MKD.rr(g, -36, -24, 72, 48, 6); MKD.fs(g, '#FFFFFF', 3.4); g.beginPath(); g.moveTo(-36, -24); g.lineTo(0, 4); g.lineTo(36, -24); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); g.restore();
          }
          // the reviews: a clipboard lands beside the window
          MKD.slideIn(g, t, T.runs + 0.1, 0, -60, () => { MKD.rr(g, 1450, 100, 180, 240, 14); MKD.fs(g, '#C9A26B', 4.6); MKD.rr(g, 1470, 130, 140, 196, 6); MKD.fs(g, '#FFFFFF', 3); MKD.rr(g, 1505, 88, 70, 30, 8); MKD.fs(g, '#8E949E', 3.4); for (let i = 0; i < 4; i++) { MKD.tick(g, 1498, 162 + i * 42, 12); line(g, 1520, 162 + i * 42, 1590, 162 + i * 42, 5, 'rgba(28,28,28,0.5)'); } });
        } },
      // ---------------------------------------------------------------- a fresh reviewer
      { at: T.reviewers, name: 'a fresh reviewer walks in with a blank card held at the chest; you wave them in', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          const wk = FILM.walk(t, T.reviewers + 0.05, T.never + 0.3, 2150, 1400, { s: 0.7 });
          const R = c.fig(REV1, { x: wk.x, y: 1000, s: 0.7, face: -1, pose: wk.moving ? 'walk' : 'hold_card', walk: wk.walk, expr: 'neutral', look: wk.moving ? [1, 0] : [0.5, 0.15], turn: wk.moving ? 0 : 0.3 });
          // the blank card, held at the chest under the chin
          const hd = ART.head(REV1, R), cy = hd.y + hd.r + (wk.moving ? 110 : 90);
          g.save(); g.translate(wk.x - (wk.moving ? 70 : 20), cy); g.rotate(wk.moving ? 0.06 : -0.04); MKD.rr(g, -100, -70, 200, 140, 12); MKD.fs(g, '#FFFFFF', 4.6); g.restore();
          const waving = t > T.reviewers + 0.6 && t < T.never;   // eyes shut only in the wave; open to read the blank card
          hero(c, Object.assign({ x: 500, y: 1000, s: 0.7, pose: waving ? 'wave' : 'stand', phase: t * 1.6, look: [1, 0], turn: 0.5, blinks: [T.never + 0.4] }, waving ? { expr: 'happy' } : MKC.MOODS.smile));
          // the work, under a cloth: they have never seen it
          MKD.card(g, 760, 260, 380, 300, { fill: '#2E323A' }); g.beginPath(); g.moveTo(740, 270); g.quadraticCurveTo(950, 210, 1160, 270); g.lineTo(1180, 600); g.quadraticCurveTo(950, 640, 720, 600); g.closePath(); MKD.fs(g, '#C9B8E0', 4.6);
          MKD.slideIn(g, t, T.never, 0, 30, () => MKD.text(g, '?', 950, 440, { px: 150, weight: 900, color: '#FFFFFF', align: 'center', outline: 16 }));
        } },
      // ---------------------------------------------------------------- picture alone, the fixed list, five fixes
      { at: T.they, name: 'the picture alone first (a contact sheet of Seven Days of No, sound off), its fixed rubric (round one), five slots for fixes', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the picture alone: a contact sheet of the film the scores are for, no sound
          const ck = seg(t, T.score - 0.2, T.score + 0.3, 'inOutCubic');
          g.save(); g.translate(lerp(40, 0, ck), 0); MKD.card(g, 120, 140, 960, 520, { r: 12 }); MK.drawImg(g, MK.img.d_sdon_contact, 136, 156, 928, 488, 'cover');
          MK.nameChip(g, 'Seven Days of No', 600, 140, { px: 48, color: C.TEAL_D }); g.restore();
          MKD.slideIn(g, t, T.alone, 0, 30, () => { g.beginPath(); g.arc(1000, 640, 70, 0, 7); MKD.fs(g, '#FFFFFF', 4.6); MKD.speaker(g, 988, 640, 0.6, { waves: 0 }); MKD.cross(g, 1030, 640, 22); });
          // the fixed rubric (claude-youtube/seven-days-of-no/design/REVIEW_preview2.md, the first review: mean 7.2); 6 is not under 6
          const RUB = [['Hook', 6], ['Clarity', 8], ['Staging', 7], ['Acting', 7], ['Motion', 7], ['Look fidelity', 9], ['Text legibility', 8], ['Sound', 7], ['Ending', 6]];
          MKD.slideIn(g, t, T.score - 0.1, 120, 0, () => {
            MKD.card(g, 1130, 90, 670, 900, { title: 'the fixed list', band: C.TEAL, bandH: 84, titlePx: 48 });
            RUB.forEach(([n, v], i) => { const ry = 214 + i * 74, on = t > T.score + 0.15 + i * 0.09;
              MKD.text(g, n, 1170, ry, { px: 48, weight: 800 }); if (on) MKD.text(g, String(v), 1760, ry, { px: 54, weight: 900, align: 'right' }); });
            line(g, 1160, 870, 1770, 870, 3.4);
            MKD.text(g, 'pass: 7.5 · none under 6', 1170, 928, { px: 48, weight: 900, color: C.TEAL_D, maxW: 600 });
          });
          // five fixes at most: five numbered slots, filling with marks
          MKD.slideIn(g, t, T.five - 0.15, 0, 120, () => {
            MKD.card(g, 120, 720, 960, 270, { title: 'fixes · five at most', band: C.ORANGE, bandH: 76, titlePx: 46 });
            for (let i = 0; i < 5; i++) { const x = 190 + i * 180; g.beginPath(); g.arc(x, 852, 32, 0, 7); MKD.fs(g, C.CREAM, 3.4); MKD.text(g, String(i + 1), x, 854, { px: 44, weight: 900, align: 'center' });
              const k = seg(t, T.five + 0.1 + i * 0.18, T.five + 0.4 + i * 0.18); if (k > 0) line(g, x - 40, 932, x - 40 + 120 * k, 932, 8, 'rgba(28,28,28,0.6)'); }
          });
        } },
      // ---------------------------------------------------------------- the lower score counts
      { at: T.lower, name: 'two reviewers hold up their cards on one ruler; the pass line crosses both; the lower one counts', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the rule, not a recorded pair of scores: the levels carry no numbers; the 7.5 line from the next shot crosses both
          const R = [[REV1, 420, 0.86, C.GREEN], [REV2, 1500, 0.5, C.ORANGE]], CY = 560, cards = [];
          const cnt = seg(t, T.counts - 0.1, T.counts + 0.3);
          R.forEach(([who, x, v, col], i) => {
            const up = seg(t, T.lower + 0.1 + i * 0.2, T.lower + 0.45 + i * 0.2, 'outBack');
            c.fig(who, { x, y: 1000, s: 0.78, face: i ? -1 : 1, pose: 'hold_card', look: [i ? -0.4 : 0.4, 0.1], turn: 0.25, expr: i ? (t > T.counts ? 'firm' : 'neutral') : 'happy' });
            const cx = x + (i ? -260 : 260);
            if (up <= 0) return;
            g.save(); g.globalAlpha *= clamp(up * 2, 0, 1);
            g.translate(cx, CY); const sc = 1.12 * (0.6 + 0.4 * up) * (i === 1 ? 1 + 0.06 * cnt : 1); g.scale(sc, sc); g.translate(-cx, -CY);
            scoreCard(g, cx, CY, v, col, { k: up, rot: i ? 0.04 : -0.04, veil: i === 0 ? 0.6 * cnt : 0 }); g.restore();
            cards.push(cx);
          });
          // the pass line, across both cards: the ruler's 7.5 of 10 (0.75 up the card's scale)
          const pk = seg(t, T.lower + 0.7, T.lower + 1.1, 'inOutCubic');
          if (pk > 0 && cards.length === 2) { const ly = CY + 1.12 * (135 - 0.75 * 270); g.setLineDash([22, 14]); line(g, 545, ly, lerp(545, 1400, pk), ly, 7, C.GREEN); g.setLineDash([]);
            if (pk >= 1) MKD.text(g, 'pass', 960, ly - 46, { px: 52, weight: 900, color: C.GREEN, align: 'center' }); }
        } },
      // ---------------------------------------------------------------- Seven Days of No: three rounds under the bar
      { at: T.seven, name: 'Seven Days of No: its thumbnail; three rounds, 7.2, 7.0, 7.4, under the 7.5 bar', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.02, x: 1200, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          MK.screen(g, 'd_thumb_sdon', 140, 160, 620, 349, { bezel: 'frame' });
          MK.nameChip(g, 'Seven Days of No', 450, 600, { px: 48, color: C.TEAL });   // a film's name: upper case
          // the chart: 6 to 8, the bar at 7.5
          const X0 = 880, Y0 = 900, Hs = 640, yv = v => Y0 - (v - 6) / 2 * Hs;
          line(g, X0, Y0, 1790, Y0, 4.6); line(g, X0, Y0, X0, yv(8.1), 4.6);
          [6, 7, 8].forEach(v => MKD.text(g, String(v), X0 - 20, yv(v), { px: 48, weight: 800, align: 'right', color: GREY }));
          g.setLineDash([22, 14]); line(g, X0, yv(7.5), 1790, yv(7.5), 7, C.GREEN); g.setLineDash([]);
          MKD.text(g, 'pass 7.5', X0 + 20, yv(7.5) - 42, { px: 48, weight: 900, color: C.GREEN });
          [7.2, 7.0, 7.4].forEach((v, i) => {
            const x = 970 + i * 280, k = seg(t, T.seven + 0.6 + i * 0.5, T.seven + 1.1 + i * 0.5, 'outCubic'); if (k <= 0) return;
            const top = lerp(Y0, yv(v), k); MKD.rr(g, x, top, 190, Y0 - top, 10); MKD.fs(g, '#E9A496', 4.6);
            // the value sits inside the bar's top, clear of the dashed line
            MKD.text(g, v.toFixed(1), x + 95, top + 46, { px: 56, weight: 900, align: 'center', color: '#FFFFFF', outline: 9 });
            MKD.text(g, 'round ' + (i + 1), x + 95, Y0 + 44, { px: 48, weight: 800, align: 'center', color: '#4A4F59' });
            if (t > T.failed + i * 0.2) MKD.cross(g, x + 95, top + 150, 30);
          });
        } },
      // ---------------------------------------------------------------- shipped, gaps said plainly, signed off
      { at: T.shipped, name: 'its thumbnail goes up on the shelf, beside the gaps said plainly; the director\'s chair takes the sign-off', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the shelf of finished explainers
          MK.shelf(g, 120, 420, 1060);
          const up = seg(t, T.shipped + 0.1, T.shipped + 0.8, 'outBack');
          MK.screen(g, 'd_thumb_sdon', 160, 420 - 210 - 20 + (1 - up) * 500, 360, 202, { bezel: 'frame' });
          [['d_thumb_fb', 545], ['d_thumb_yc', 870]].forEach(([n, x]) => { g.save(); g.globalAlpha *= 0.5; MK.screen(g, n, x, 222, 300, 169, { bezel: 'frame' }); g.restore(); });
          // what was still short, said plainly (the third review's fixes, REVIEW_preview2.md)
          MKD.slideIn(g, t, T.gaps - 0.1, 0, 60, () => MK.doc(g, 120, 510, 1040, 470, { title: 'still short', titleColor: C.ORANGE, rows: ['day cards too brief', 'two frozen holds', 'phone screens too small', 'a busy end screen'], rowH: 80 }));
          // the author's chair: the sign-off
          MK.chair(g, 1440, 1000, 0.95, { tick: seg(t, T.signed + 0.1, T.signed + 0.42) });   // the author's sign-off lands on their chair
          hero(c, { x: 1730, y: 1000, s: 0.6, face: -1, pose: t > T.signed + 0.3 ? 'clap' : 'stand', t, look: [1, 0.2], turn: 0.3, expr: t > T.signed ? 'happy' : 'neutral', blinks: [T.shipped + 1.0] });
        } },
      // ---------------------------------------------------------------- notes between sessions; the screenplay is not law
      { at: T.between, name: 'short notes fill a big notebook (marks only); it slides aside for the screenplay, a line struck out', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F4C98E');
          // the desk top
          g.fillStyle = C.WOOD; g.fillRect(-50, 700, 2020, 500); line(g, -50, 700, 1970, 700, 4.6); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(-50, 710, 2020, 8);
          const sk = seg(t, T.like - 0.4, T.like + 0.25, 'inOutCubic');
          MKD.notebook(g, lerp(960, 620, sk), 590, lerp(1.4, 1.2, sk), { k: seg(t, T.between + 0.25, T.like - 0.2), t, pen: 1.7 });
          // the screenplay, one line struck out
          if (sk > 0) { g.save(); g.translate(lerp(2000, 1400, sk), 520); g.rotate(0.05);
            MKD.card(g, -250, -380, 500, 700, { r: 6 }); MKD.text(g, 'SCREENPLAY', 0, -320, { px: 52, weight: 900, align: 'center' });
            for (let i = 0; i < 9; i++) { const ly = -230 + i * 56, w = 360 - ((i * 53) % 140); line(g, -200 + (i % 3 === 1 ? 60 : 0), ly, -200 + w, ly, 9, 'rgba(28,28,28,0.45)'); }
            const st = seg(t, T.screenplay + 0.3, T.law + 0.3); if (st > 0) line(g, -220, -230 + 4 * 56, -220 + 440 * st, -230 + 4 * 56, 13, C.RED);
            g.restore(); }
        } },
      // ---------------------------------------------------------------- copy this
      { at: T.copy, name: 'Copy this: two flat rounds on a chart; stop; a note card goes to the director\'s chair', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 450 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          // the chart: rounds along, the score up; two rounds that stop improving
          const X0 = 190, Y0 = 690, X = i => X0 + 120 + i * 240, Y = v => Y0 - v * 480;
          MKD.card(g, 120, 100, 1040, 690, {});
          line(g, X0, Y0, 1110, Y0, 4.6); line(g, X0, Y0, X0, 160, 4.6);
          g.setLineDash([22, 14]); line(g, X0, Y(0.85), 1110, Y(0.85), 6, C.GREEN); g.setLineDash([]);
          const P = [0.42, 0.66, 0.7, 0.7];
          const k = seg(t, T.copy + 0.2, T.two + 1.1);
          g.beginPath(); P.forEach((v, i) => { const u = clamp(k * 3 - i + 1, 0, 1); if (i === 0) g.moveTo(X(0), Y(v)); else if (u > 0) g.lineTo(lerp(X(i - 1), X(i), u), lerp(Y(P[i - 1]), Y(v), u)); }); g.lineWidth = 10; g.strokeStyle = C.TEAL_D; g.lineJoin = 'round'; g.stroke();
          P.forEach((v, i) => { if (k * 3 - i + 1 > 0.95 || i === 0) { g.beginPath(); g.arc(X(i), Y(v), 18, 0, 7); MKD.fs(g, i >= 2 ? C.ORANGE : C.TEAL, 4); MKD.text(g, 'round ' + (i + 1), X(i), Y0 + 46, { px: 44, weight: 800, align: 'center', color: '#4A4F59' }); } });
          if (t > T.two + 0.8) { MKD.rr(g, X(2) - 50, Y(0.7) - 60, X(3) - X(2) + 100, 120, 30); g.lineWidth = 7; g.strokeStyle = C.RED; g.stroke(); }
          // stop
          MKD.popAt(g, t, T.stop, 1010, 250, () => { g.save(); g.translate(1010, 250); g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(Math.cos(a) * 100, Math.sin(a) * 100); } g.closePath(); MKD.fs(g, C.RED, 5); MKD.text(g, 'STOP', 0, 4, { px: 52, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore(); });
          // the note to the author's chair
          const ch = MK.chair(g, 1610, 790, 0.85, {});
          const nk = seg(t, T.tell, T.tell + 0.8, 'inOutCubic');
          if (nk > 0) MKD.note(g, lerp(1040, ch.seat[0], nk), lerp(420, ch.seat[1] - 40, nk) - Math.sin(nk * Math.PI) * 140, 0.8, { rot: lerp(-0.4, 0.05, nk) });
          const toChair = t > T.tell - 0.2;
          hero(c, { x: 1300, y: 790, s: 0.5, face: toChair ? 1 : -1, pose: t > T.stop && t < T.tell ? 'no' : toChair ? 'point' : 'stand', look: toChair ? [1, 0.3] : [1, -0.2], turn: 0.35, expr: t > T.stop - 0.1 && t < T.tell ? 'firm' : 'neutral', blinks: [T.copy + 1.0, T.two + 0.9] });
          MK.copyCard(c, "Two flat rounds? Stop. Say what's short.", T.copy, T.end - 0.05);
        } },
    ],
  });
})();
